"""Captura index.html cuadro por cuadro con Playwright y arma el mp4 (sin sonido).

Uso: python render.py salida.mp4 [segundos] ["palabras=HOLA,ANA,CÓDIGO,*&llega=1,3,5,7"]
Necesita: pip install playwright && playwright install chromium, y ffmpeg.
"""
import subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from urllib.parse import quote

FPS, PARTES = 30, 4


def tramo(a):
    from playwright.sync_api import sync_playwright
    url, d, cuadros = a; errores = []
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920})
        g.on("pageerror", lambda e: errores.append(str(e)))
        g.goto(url)
        try: g.wait_for_function("window.listo", timeout=20000)
        except Exception: raise SystemExit(f"la página no cargó: {errores}")
        for f in cuadros:
            g.evaluate("t => window.ir(t)", f / FPS); g.screenshot(path=f"{d}/{f:04d}.jpg", type="jpeg", quality=96)
        b.close()


if __name__ == "__main__":
    salida = sys.argv[1]; n = round(float(sys.argv[2] if len(sys.argv) > 2 else 9) * FPS)
    extra = quote(sys.argv[3] if len(sys.argv) > 3 else "llega=1,3,5,7", safe="=&,*")
    url = Path(__file__).with_name("index.html").as_uri() + "?cap&" + extra
    with tempfile.TemporaryDirectory() as d:
        with ProcessPoolExecutor(PARTES) as ex: list(ex.map(tramo, [(url, d, range(k * n // PARTES, (k + 1) * n // PARTES)) for k in range(PARTES)]))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", f"{d}/%04d.jpg", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "17", "-movflags", "+faststart", salida], check=True)
    print(salida, n, "cuadros")
