"""Hace llover en la foto de una calle seca: NumPy + OpenCV + un mapa de profundidad (Depth Anything V2, gratis).

La profundidad ordena todo: cada gota tiene su distancia y pasa por detrás de lo que está más cerca, la bruma tapa lo
lejano, y el plano del piso dice dónde mojar, reflejar y salpicar. A los `inicio` segundos se nubla y empieza a llover.
El sonido también es sintético. Conviene una imagen sin personas, con luz pareja y el piso en el centro de abajo.

Uso: python lluvia.py calle.png salida.mp4 [--dura 8] [--inicio 2] [--x 745] [--cuadros 90 150]
     --x es el borde izquierdo del recorte vertical; --cuadros saca solo esos cuadros, para probar rápido.
Para otra imagen hay que ajustar FOCAL, ALTURA, FX y FAROL. La primera vez baja el modelo (99 MB).
"""
import argparse, subprocess, tempfile, urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
cv2.setNumThreads(1)
W, H, FPS, SR = 1080, 1920, 30, 48000
MODELO = Path(__file__).resolve().parent / "da2.onnx"
URL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx"
FOCAL, ALTURA, FX = 2300., 1.45, .497        # focal en píxeles, altura de la cámara (m) y punto de fuga: salen de la puerta y el piso
FAROL = (548, 462)                            # dónde está el farol en el cuadro
G = {}; CALIDO = np.array([.24, .62, 1.0], np.float32)          # BGR


def suave(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rampa(x, a, b): return suave((x - a) / (b - a))
def lum(c): return c @ np.array([.0722, .7152, .2126], np.float32)
def bl(x, s): return cv2.GaussianBlur(x, (0, 0), s)


def fbm(x, y, semilla, oct=4):
    """Ruido suave en coordenadas del piso."""
    r = np.random.default_rng(semilla); T = r.random((256, 256), np.float32); T = cv2.resize(np.tile(T, (1, 1)), (1024, 1024), interpolation=cv2.INTER_CUBIC); o = 0; a = .5
    for k in range(oct):
        o = o + a * cv2.remap(T, ((x * 4 * 2 ** k + 37 * k) % 1020).astype(np.float32), ((y * 4 * 2 ** k + 91 * k) % 1020).astype(np.float32), cv2.INTER_LINEAR); a /= 2
    return o / (1 - a * 2)


def profundidad(placa):
    import onnxruntime as ort
    if not MODELO.exists(): urllib.request.urlretrieve(URL, MODELO)
    s = ort.InferenceSession(str(MODELO), providers=["CPUExecutionProvider"]); w, h = 14 * 98, 14 * 56
    x = cv2.resize(placa, (w, h), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    return cv2.resize(s.run(None, {s.get_inputs()[0].name: x})[0].squeeze(), placa.shape[1::-1], interpolation=cv2.INTER_CUBIC)


def preparar(placa, D):
    """Todo lo que no cambia: distancias, piso, reflejo, charcos y luz pareja."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); P = (placa.astype(np.float32) / 255) ** 2.2
    F = np.arange(int(H * .80), H - 8); a, b = np.polyfit(F, np.median(D[F][:, int(W * .4):int(W * .6)], axis=1), 1)      # plano del piso: disparidad = a*y + b (lo más lejano de cada fila)
    for _ in range(6): m = (abs(D - a * yy - b) < .12) & (yy > H * .66); a, b = np.polyfit(yy[m][::31], D[m][::31], 1)
    print("horizonte", round(-b / a), "piso", round(float(m.mean()), 3)); hor = -b / a; Dp = a * yy + b; Z = np.clip(FOCAL * ALTURA * a / np.maximum(D, 1e-3), 1, 120)
    piso = np.clip(1 - abs(D - Dp) / (.05 + .07 * np.maximum(Dp, 0)), 0, 1) * (yy > hor + 14); piso = bl(rampa(piso, .05, .5), 1.2)
    X = (xx - W * FX) / FOCAL * Z                                                         # metros sobre el piso
    # reflejo: cada punto de lo que no es piso se espeja respecto de donde esa cosa toca el piso
    MY = np.full((H * 2, W), -1, np.float32); MD = np.full((H * 2, W), -1, np.float32); np_ = piso < .4
    for y in range(H):
        c = np.where(np_[y])[0]; ym = np.round(2 * (np.maximum(D[y, c], .12) - b) / a - y).astype(int); ok = (ym >= 0) & (ym < 2 * H) & (ym > y); c, ym = c[ok], ym[ok]; g = D[y, c] > MD[ym, c]; c, ym = c[g], ym[g]
        MD[ym, c] = D[y, c]; MY[ym, c] = y
    MY = MY[:H]; q = (MY < 0).astype(np.uint8)
    for x in range(W):
        v = np.where(q[:, x] == 0)[0]
        if len(v) > 1: MY[:, x] = np.interp(np.arange(H), v, MY[v, x])
    MY = cv2.medianBlur(np.maximum(MY, 0), 5)
    ch = fbm(X * .55 + 9, Z * .30 + 4, 5); lo, hi = np.percentile(ch[piso > .5], [34, 56]); le = rampa(Z, 7, 17); charco = rampa(ch, lo, hi) * (1 - le) + .62 * le            # lejos no se distinguen charcos sueltos
    L = lum(P); Lg = bl(L * piso, 26) / (bl(piso, 26) + 1e-3); base = np.median(L[(piso > .8)]); sol = piso * np.clip(Lg / base - 1, 0, 9)    # manchas de sol en el piso
    lejos = cv2.dilate((rampa(L, .55, .8) * (D < .5) * (yy < H * .58) > .5).astype(np.uint8), np.ones((13, 13))) * (yy < H * .58); satu = 1 - P.min(2) / (P.max(2) + 1e-3); cielo = bl(rampa(L, .20, .62) * lejos * (D < 1.1) * (1 - rampa(satu, .30, .60)), .8)
    fa = (1 - piso) * (1 - cielo); Lc = np.minimum(L, .30); Lf = bl(Lc * fa, 60) / (bl(fa, 60) + 1e-3)
    borde = np.clip(cv2.Sobel(bl(D, 1.2), cv2.CV_32F, 0, 1, ksize=5), 0, None); borde = np.clip(borde / 9, 0, 1) * (1 - piso) * (D > .9)        # cantos de arriba: ahí salpica
    dx, dy = xx - FAROL[0], yy - FAROL[1]; zf = Z[FAROL[1] - 30, FAROL[0] + 60]; d3 = np.sqrt((dx / FOCAL * Z) ** 2 + (dy / FOCAL * Z) ** 2 + ((Z - 11) * .55) ** 2)
    halo = 5.2 / (1 + (d3 / 1.15) ** 2) * (1 - cielo); foco = 5 * np.exp(-((dx / 15) ** 2 + ((dy) / 19) ** 2) ** 1.5); aura = np.exp(-np.hypot(dx, dy) / 95)
    return dict(D=D, Z=Z, piso=piso, X=X, MY=MY, charco=charco, sol=sol, Lg=Lg, base=base, cielo=cielo, Lf=Lf, borde=borde, ru1=fbm(X * 3, Z * 1.2, 3) - .5, ru2=fbm(X * 3, Z * 1.2, 4) - .5, hor=hor, halo=halo, foco=foco, aura=aura, yy=yy, xx=xx, nube=fbm(xx / 700, yy / 420, 8))


def ondas(t, f):
    """Anillos de las gotas en los charcos: pendiente vertical y horizontal del agua, en coordenadas del piso."""
    sx = np.zeros((H, W), np.float32); sy = sx.copy(); y0 = int(G["hor"]) + 10; X, Z = G["X"][y0:], G["Z"][y0:]
    for k, cel in enumerate((.16, .23, .31)):
        u, v = X / cel + 7.3 * k, Z / cel + 3.1 * k; i, j = np.floor(u), np.floor(v); h = lambda s: np.modf(abs(np.sin(i * 127.1 + j * 311.7 + s * 74.7 + k * 9) * 43758.5453))[0].astype(np.float32)
        per = .45 + .5 * h(1); e = t / per + h(2); n = np.floor(e); e = e - n; cx = .5 + .28 * np.sin(n * 2.4 + h(3) * 6.3); cy = .5 + .28 * np.cos(n * 3.7 + h(4) * 6.3)
        dx, dy = (u - i - cx) * cel, (v - j - cy) * cel; r = np.hypot(dx, dy) + 1e-5; R = e * per * .24; w = np.exp(-((r - R) / .011) ** 2) * np.cos((r - R) * 330) * (1 - e) ** 1.5 * (h(5) < .85 * f) * (r < cel * .5)
        sx[y0:] += w * dx / r; sy[y0:] += w * dy / r
    lej = np.clip(7 / G["Z"], 0, 1); return sx * lej, sy * lej


def gotas(t, f, fondo):
    """Gotas en 3D: tamaño, largo y desenfoque salen de su distancia; se ven como agua que toma la luz de alrededor."""
    luz = np.zeros((H, W), np.float32); inc = .055 + .035 * np.sin(t * 1.1) + .02 * np.sin(t * 2.7 + 1)
    for k, (z0, z1, n) in enumerate(((1.3, 2.4, 26), (2.4, 4.5, 170), (4.5, 8, 620), (8, 14, 1900), (14, 26, 3600))):
        g = np.random.default_rng(40 + k); n = int(n * f); z = np.exp(g.uniform(np.log(z0), np.log(z1), n)); esc = FOCAL / z; dia = g.uniform(.0011, .0026, n); vel = 5.2 + 1500 * dia
        alto = H + 500; y = (g.uniform(0, alto, n) + vel * esc * t) % alto - 250; vuelta = np.floor(vel * esc * t / alto); x = (g.uniform(0, W + 600, n) - inc * vel * esc * t * .12 + vuelta * 391) % (W + 600) - 300
        lar = vel * esc / 75; anc = dia * esc; foco = 5.2 * abs(1 / z - 1 / 5.5) * 6.2                    # obturador 1/75 s
        cap = np.zeros((H, W), np.float32); s = 16
        for xi, yi, li, ai, zi, br in zip(x, y, lar, anc, z, g.uniform(.45, 1, n)):
            xm, ym = int(xi), int(yi)
            if 0 <= xm < W and 0 <= ym < H and G["Z"][min(ym, H - 1), xm] < zi: continue                  # algo la tapa
            gr = max(1, int(round(ai))); op = br * min(1, ai / gr) * (.62 if k < 2 else .85)
            cv2.line(cap, (int(xi * s), int(yi * s)), (int((xi + li * inc) * s), int((yi - li) * s)), float(op), gr, cv2.LINE_AA, 4)
        sg = (3.4, 1.35, .6, .5, .6)[k]; cap = cv2.GaussianBlur(cap, (0, 0), sg); luz = 1 - (1 - luz) * (1 - np.clip(cap * (1.35, 1.25, 1.05, .85, .62)[k], 0, 1))
    return luz


def salpica(t, f):
    """Coronitas en el piso y sobre los cantos: puñados de gotitas que saltan y caen; duran 5 cuadros."""
    cap = np.zeros((H, W), np.float32); q = int(round(t * FPS)); s = 16
    for edad in range(5):
        g = np.random.default_rng(7000 + q - edad); n = int(210 * f); Z = np.exp(g.uniform(np.log(2.4), np.log(17), n)); X = g.uniform(-.5, .75, n) * Z * W / FOCAL
        px = X * FOCAL / Z + W * FX; py = G["hor"] + FOCAL * ALTURA / Z
        for i in range(n):
            x, y = int(px[i]), int(py[i])
            if not (0 <= x < W and 0 <= y < H) or G["piso"][y, x] < .6: continue
            e = FOCAL / Z[i]; tt = (edad + .5) / FPS; m = 7 if Z[i] < 7 else 4; an = g.uniform(0, 6.3, m); vr = g.uniform(.10, .26, m); vz = g.uniform(.35, .85, m); oa = float(min(1, 6 / Z[i]) * .30 * (1 - edad / 5)); ro = (.006 + .010 * edad) * e; cv2.ellipse(cap, (int(px[i] * s), int(py[i] * s)), (int(ro * s), int(ro * ALTURA / Z[i] * s)), 0, 0, 360, oa, 1, cv2.LINE_AA, 4)
            for a, r, v in zip(an, vr, vz):
                hx = v * tt - 4.9 * tt * tt
                if hx < 0: continue
                gx, gy = px[i] + np.cos(a) * r * tt * e, py[i] + np.sin(a) * r * tt * e * ALTURA / Z[i] - hx * e; ra = max(.4, .0008 * e)
                cv2.circle(cap, (int(gx * s), int(gy * s)), int(ra * s), float(min(1, .0008 * e / .4) * .50 * (1 - edad / 6)), -1, cv2.LINE_AA, 4)
    g = np.random.default_rng(q // 2); r = cv2.resize(g.random((H // 5, W // 5), np.float32), (W, H), interpolation=cv2.INTER_LINEAR); br = G["borde"] * rampa(r, .62, .98)
    return bl(cap, .95) * 1.15, bl(np.roll(br, -4, 0), 2.0) * f


def cuadro(a):
    ent, sal, t, ini = a; x = cv2.imread(str(ent)).astype(np.float32) / 255; x = x + (suave(np.clip(x * 1.12, 0, 1)) * .55 + x * .45 - x) * .5; x = np.clip(x, 0, 1) ** .80 * np.array([.97, 1, 1.03], np.float32); f = float(rampa(t, ini, ini + 1.5)); moj = float(rampa(t, ini + .35, ini + 2.6)); ll = float(rampa(t, ini + .25, ini + 1.9))
    if f > 0:
        c = x ** 2.2; L = lum(c); 
        # 1. se va el sol: luces parejas, sin manchas en el piso ni brillos en las fachadas
        k = 1 + (np.clip(G["base"] / np.maximum(G["Lg"], G["base"]), 0, 1) ** .93 - 1) * f * G["piso"]; n = c * k[..., None]
        Ls = lum(n); tope = np.maximum(G["Lf"] * 1.25, .07); ex = np.clip(Ls - tope, 0, None); alt = Ls - f * (ex - ex / (1 + ex * 9)) * (1 - G["piso"]); alt = alt / (1 + f * 1.2 * np.clip(alt - .10, 0, None)); n = n * (alt / (Ls + 1e-4))[..., None]
        n = n + (lum(n)[..., None] - n) * .40 * f; n = n * (1 + f * (np.array([1.10, 1.0, .90], np.float32) - 1)) * (1 - .30 * f)
        gris = np.array([.272, .262, .243], np.float32); ci = (G["nube"][..., None] * .55 + .62) * gris * 1.12; q = G["cielo"][..., None] * f; n = n * (1 - q) + ci * q
        en = float(rampa(t, ini + .55, ini + .75)) * (1 - .55 * float(rampa(t, ini + .80, ini + .84)) * (1 - float(rampa(t, ini + .92, ini + .98))))          # el farol se enciende titilando
        n = n * (1 + en * G['halo'][..., None] * CALIDO) + en * G['foco'][..., None] * CALIDO
        # 2. bruma según la distancia
        T = np.exp(-G["Z"] / 85)[..., None]; seco = n
        n = n * (1 - f * (1 - T)) + gris * .78 * f * (1 - T)
        # 3. piso mojado: más oscuro, y refleja lo que tiene detrás
        if moj > 0:
            sx, sy = ondas(t, ll); ch = G["charco"] * rampa(moj, .15, 1); e = FOCAL / G["Z"]
            my = G["MY"] + sy * 46 * ch + G["ru1"] * 30 * (1 - ch); mx = G["xx"] + sx * 40 * ch + G["ru2"] * 14 * (1 - ch)
            esp = cv2.remap(bl(n, 1.2), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            ale = rampa(G["MY"], 0, 40)[..., None]; esp = esp * ale + ci * (1 - ale)
            difu = cv2.GaussianBlur(esp, (0, 0), sigmaX=5, sigmaY=34); esp = difu * (1 - ch[..., None]) + cv2.GaussianBlur(esp, (0, 0), 1.3) * ch[..., None]
            cos = ALTURA / np.sqrt(ALTURA ** 2 + G["Z"] ** 2); fr = .04 + .96 * (1 - cos) ** 4.2; R = (np.clip(fr * 1.35, 0, .92) * (.42 + .58 * ch))[..., None]
            osc = n * (1 - moj * (.50 + .22 * ch))[..., None]; mo = osc * (1 - R) + esp * 1.30 * R
            mo = mo + (np.clip(-sy, 0, 1) * ch * .16)[..., None] * gris * 2
            w = (G["piso"] * rampa(moj * 1.25 - .25 * (1 - G["charco"]), 0, 1))[..., None]; n = n * (1 - w) + mo * w
            n = n * (1 - .22 * moj * (1 - G["piso"][..., None]) * (1 - G["cielo"][..., None]) * T)                 # lo demás también se moja: baja un poco
        n = n + en * G['aura'][..., None] * CALIDO * .10
        # 4. lluvia, salpicaduras y bruma a ras del piso
        if ll > 0:
            ag = gotas(t, ll, n)[..., None]; env = cv2.resize(cv2.blur(cv2.resize(n, (54, 96), interpolation=cv2.INTER_AREA), (15, 25)), (W, H)) * .75 + gris * .55
            n = n * (1 - ag * .72) + env * 1.25 * ag * .72
            sp, bo = salpica(t, ll); n = n + (sp * .55 + bo * .30)[..., None] * gris * 1.7
            hz = np.exp(-((G["yy"] - G["hor"] - 40) / 120) ** 2) * (.13 + .05 * np.sin(t * 1.3 + G["xx"] / 300)) * ll * np.clip(G["Z"] / 16, 0, 1); n = n * (1 - hz[..., None]) + gris * hz[..., None]
        re = .55 * np.exp(-max(t - ini - 2.6, 0) * 7) * (t >= ini + 2.6) + .35 * np.exp(-max(t - ini - 2.8, 0) * 5) * (t >= ini + 2.8); n = n * (1 + re * (1 + .8 * G["cielo"][..., None]))    # relámpago doble
        n = n * (1 + .14 * f); x = np.clip(n, 0, 1) ** (1 / 2.2); cu = suave(np.clip((x - .02) / .86, 0, 1)); x = x + (cu - x) * .62 * f        # contraste de día gris
        x = x * (1 - .20 * f * (((G["xx"] / W - .5) ** 2 + (G["yy"] / H - .5) ** 2) * 2))[..., None]
    zo = 1 + .075 * suave(t / 9) ; x = cv2.warpAffine(x, np.float32([[zo, 0, (1 - zo) * W * FX], [0, zo, (1 - zo) * G['hor']]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    x = x + np.random.default_rng(int(t * 1000)).normal(0, .006, (H, W, 1)).astype(np.float32); cv2.imwrite(str(sal), (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])


def carga(f): G.update(np.load(f)); [G.__setitem__(k, G[k].astype(np.float32)) for k in G]


def viento(t): return .20 + .10 * np.sin(t * 1.7) + .07 * np.sin(t * 3.1 + 1)


def sonido(dura, ini, f):
    """Lluvia = siseo suave + miles de gotas sueltas; viento con ráfagas; trueno = chasquido + retumbos con eco."""
    n = int(dura * SR); t = np.arange(n) / SR; g = np.random.default_rng(3); e = rampa(t, ini, ini + 1.4)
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
    p = argparse.ArgumentParser(); p.add_argument("entrada"); p.add_argument("salida"); p.add_argument("--cuadros", type=int, nargs="*")
    for o, v in (("dura", 8), ("inicio", 2), ("x", 745)): p.add_argument("--" + o, type=float, default=v)
    a = p.parse_args(); d = Path(tempfile.mkdtemp()); N = round(a.dura * FPS)
    placa = cv2.imread(a.entrada); D = profundidad(placa); x0, an = int(a.x), round(placa.shape[0] * W / H)
    rec = lambda i, m=cv2.INTER_LANCZOS4: cv2.resize(i[:, x0:x0 + an], (W, H), interpolation=m)
    np.savez(d / "g.npz", **preparar(rec(placa), rec(D, cv2.INTER_CUBIC)))
    Q = a.cuadros or range(N); e = rec(placa).astype(np.float32); cv2.imwrite(str(d / "e.png"), np.clip(e + .45 * (e - bl(e, 1.6)), 0, 255).astype(np.uint8))
    sal = Path(a.salida).with_suffix(""); sal.mkdir(exist_ok=True)
    with ProcessPoolExecutor(8, initializer=carga, initargs=(d / "g.npz",)) as ex: list(ex.map(cuadro, [(d / "e.png", sal / f"{i:04d}.jpg", i / FPS, a.inicio) for i in Q]))
    if not a.cuadros:
        sonido(a.dura, a.inicio, d / "a.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(sal / "%04d.jpg"), "-i", str(d / "a.wav"), "-map", "0:v", "-map", "1:a", "-shortest", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.salida], check=True)
    print(a.salida, len(Q), "cuadros")
