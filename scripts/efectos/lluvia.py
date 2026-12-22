"""Hace llover sobre un video de sol, solo con código (NumPy + Pillow + ffmpeg).

Cada gota es una función del tiempo, así los cuadros se calculan en paralelo.
A los INICIO segundos se nubla, sube el viento y empieza la lluvia. El sonido también es sintético.

Uso: python lluvia.py entrada.mp4 salida.mp4 [--desde 0] [--dura 8] [--inicio 2] [--centro 0.5]
"""
import argparse, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

W, H, FPS, SR = 1080, 1920, 30, 48000
CAPAS = [  # cantidad, velocidad px/s, largo, ancho, opacidad, desenfoque
    (2600, 1900, 40, 1, 105, 0),
    (900, 2700, 85, 2, 120, .6),
    (110, 3900, 210, 4, 105, 2.6),
]


def suave(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def fuerza(t, ini): return suave((t - ini) / 1.4)                      # 0 = sol, 1 = tormenta
def viento(t): return .20 + .10 * np.sin(t * 1.7) + .07 * np.sin(t * 3.1 + 1)


def lluvia(t, f):
    """Opacidad de la lluvia en el instante t, con fuerza f."""
    total = np.zeros((H, W), np.float32)
    inc = float(viento(t)); s = np.linspace(0, t, 60); corr = float(np.trapezoid(viento(s), s))   # desplazamiento acumulado del viento
    for k, (n, vel, largo, ancho, alfa, bl) in enumerate(CAPAS):
        g = np.random.default_rng(k + 5); n = int(n * f)
        x0, y0, v, a = g.uniform(0, W + 900, n), g.uniform(0, H + 400, n), vel * g.uniform(.85, 1.15, n), alfa * g.uniform(.4, 1, n)
        y = (y0 + v * t) % (H + 400) - 200; x = (x0 - v * corr) % (W + 900) - 300
        im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); L = largo * v / vel
        for xi, yi, li, ai in zip(x.tolist(), y.tolist(), L.tolist(), a.tolist()):
            d.line([(xi, yi), (xi + li * inc, yi - li)], fill=int(ai), width=ancho)
        if bl: im = im.filter(ImageFilter.GaussianBlur(bl))
        total = np.maximum(total, np.asarray(im, np.float32) / 255)
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); q = int(t * FPS)         # salpicaduras: viven 4 cuadros
    for edad in range(4):
        g = np.random.default_rng(9000 + q - edad); m = int(34 * f)
        for x, y in zip(g.uniform(0, W, m), H * (.70 + .30 * g.uniform(0, 1, m) ** .7)):
            r = (2 + edad * 3) * (y / H) ** 2; d.ellipse([x - r * 2, y - r * .6, x + r * 2, y + r * .6], outline=int(130 * (1 - edad / 4)), width=2)
    return np.maximum(total, np.asarray(im, np.float32) / 255)


def cuadro(a):
    ent, sal, i, ini = a; t = i / FPS; f = float(fuerza(t, ini))
    x = np.asarray(Image.open(ent).convert("RGB"), np.float32) / 255
    if f > 0:
        gris = x.mean(2, keepdims=True); yy = np.linspace(1, 0, H, dtype=np.float32)[:, None, None]
        n = (gris + (x - gris) * (1 - .62 * f)) * (1 - .40 * f) * (1 + f * np.array([-.08, 0, .10], np.float32))   # menos color, más oscuro y frío
        n = n * (1 - .20 * f * yy) + .20 * f * yy * np.array([.50, .55, .60], np.float32)                          # bruma arriba
        for t0 in (ini + 2.6,): n = n * (1 + 1.1 * np.exp(-abs(t - t0) * 9) * (t >= t0 - .05))                      # un relámpago
        al = lluvia(t, f)[..., None]; x = n * (1 - al) + al * np.array([.80, .86, .92], np.float32)
    Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save(sal, quality=95)


def sonido(dura, ini, f):
    """Lluvia = siseo suave + miles de gotas sueltas; viento con ráfagas; trueno = chasquido + retumbos con eco."""
    n = int(dura * SR); t = np.arange(n) / SR; g = np.random.default_rng(3); e = fuerza(t, ini)
    b = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
    u = lambda x: x / (np.std(x) + 1e-9)
    raf = .75 + .35 * np.sin(t * 2.3) * np.sin(t * .9 + 1) + .12 * np.sin(t * 5.1)                    # la lluvia va y viene
    y = np.zeros((n, 2))
    for c in (0, 1):
        sis = u(b(g.normal(size=n), 1200, 7000)) * .16 * raf
        got = np.zeros(n)
        for cant, lo, hi, dur_g, vol in ((500, 3000, 9000, .0025, .6), (160, 1200, 5000, .005, 1.0), (30, 500, 2400, .010, 1.3)):   # finas, medias y gordas
            m = int(cant * dura); pos = g.integers(0, n - 9000, m); amp = g.lognormal(0, .9, m) * vol; k = np.arange(int(dur_g * 7 * SR)) / SR
            formas = [u(b(g.normal(size=len(k) + 400), lo, hi)[400:]) * np.exp(-k / dur_g) for _ in range(24)]                       # golpecitos de ruido, ninguno con nota
            for q, a, z in zip(pos, amp, g.integers(0, 24, m)): got[q:q + len(k)] += a * formas[z]
        vie = u(b(g.normal(size=n), 90, 420)) * .22 * np.clip(viento(t) * 3.2, 0, 1.4) ** 2
        y[:, c] = (sis + u(got) * .30 * raf + vie) * e
    k = int((ini + 2.72) * SR); m = n - k
    if m > 0:
        x = np.arange(m) / SR; tr = np.zeros((m, 2))
        for d, a, lo, hi, cae in ((0, 1.5, 700, 5000, .05), (.05, 1.1, 300, 2500, .10), (.13, .9, 500, 3500, .06), (.02, 2.2, 32, 190, .9), (.55, 1.6, 28, 130, .8), (1.2, 1.2, 26, 100, 1.1)):
            for c in (0, 1):
                xx = x - d - c * .012; ru = u(b(g.normal(size=m), lo, hi)); tr[:, c] += a * ru * np.where(xx > 0, np.minimum(1, xx / .004) * np.exp(-np.maximum(xx, 0) / cae), 0)
        y[k:] += tr * .42
    y *= np.minimum(1, (dura - t) / .35)[:, None]; y = np.tanh(y / abs(y).max() * 1.6); wavfile.write(f, SR, (y * .85).astype(np.float32))


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("entrada"); p.add_argument("salida")
    for o, v in (("desde", 0), ("dura", 8), ("inicio", 2), ("centro", .5)): p.add_argument("--" + o, type=float, default=v)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.desde), "-t", str(a.dura), "-i", a.entrada, "-vf", f"fps={FPS},scale=-2:{H}:flags=lanczos,crop={W}:{H}:(iw-{W})*{a.centro}:0", "-q:v", "2", str(d / "e%04d.jpg")], check=True)
        E = sorted(d.glob("e*.jpg"))
        with ProcessPoolExecutor(8) as ex: list(ex.map(cuadro, [(e, d / f"s{i:04d}.jpg", i, a.inicio) for i, e in enumerate(E)], chunksize=4))
        sonido(len(E) / FPS, a.inicio, d / "a.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(d / "s%04d.jpg"), "-i", str(d / "a.wav"), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.salida], check=True)
    print(a.salida, len(E), "cuadros")
