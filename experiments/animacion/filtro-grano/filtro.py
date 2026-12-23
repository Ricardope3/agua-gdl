#!/usr/bin/env python3
"""Film-poster grain and colour for any picture. See README.md."""
import argparse, json, subprocess, tempfile, warnings
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*matmul")
LUM = np.array([.299, .587, .114], np.float32)
# The palettes live in paletas.js, which the Taller page reads too.
PALETAS = json.loads(Path(__file__).with_name("paletas.js").read_text(encoding="utf-8").split("const PALETAS =", 1)[1].strip().rstrip(";"))


def leer(ruta, lado):
    with tempfile.TemporaryDirectory() as t:
        if Path(ruta).suffix.lower() in (".heic", ".heif"):
            subprocess.run(["sips", "-s", "format", "png", ruta, "--out", t + "/a.png"], check=True, capture_output=True)
            ruta = t + "/a.png"
        vf = f"scale=w='if(gte(iw,ih),{lado},-1)':h='if(gte(iw,ih),-1,{lado})':flags=lanczos"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ruta, "-vf", vf, "-frames:v", "1", "-pix_fmt", "rgb24", t + "/a.ppm"], check=True)
        b = Path(t, "a.ppm").read_bytes()
    _, wh, _, px = b.split(b"\n", 3)
    w, h = map(int, wh.split())
    return np.frombuffer(px, np.uint8).reshape(h, w, 3).astype(np.float32) / 255


def guardar(a, ruta):
    h, w, _ = a.shape
    b = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8).tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-",
                    "-frames:v", "1", "-q:v", "1", "-pix_fmt", "yuvj444p" if ruta.lower().endswith(("jpg", "jpeg")) else "rgb24", ruta], input=b, check=True)


def filtrar(a, respuesta):
    H, W = a.shape[:2]
    f = np.hypot(np.fft.fftfreq(H)[:, None], np.fft.rfftfreq(W)[None])
    return np.fft.irfft2(np.fft.rfft2(a) * respuesta(f), s=(H, W)).astype(np.float32)


def suave(a, s):
    return np.dstack([filtrar(a[..., c], lambda f: np.exp(-2 * (np.pi * s * f) ** 2)) for c in range(3)])


def trama(H, W, ruido, F0, BW, semilla):
    """Halftone screen at 30 degrees, period 6.72 px, roughened by band-passed noise."""
    y, x = np.mgrid[:H, :W].astype(np.float32)
    s = np.cos(2 * np.pi * (.129 * x + .0745 * y)) + np.cos(2 * np.pi * (.0745 * x - .129 * y))
    n = np.random.default_rng(semilla).standard_normal((H, W))
    n = filtrar(n, lambda f: np.exp(-((f - F0) / BW) ** 2 / 2))
    return (s + ruido * n / n.std()).astype(np.float32)


def motas(H, W):
    """Fine colour flecks, a little different in each channel."""
    return suave(np.random.default_rng(3).standard_normal((H, W, 3)), .5) * 1.8


def logit(a):
    a = np.clip(a, .004, .996)
    return np.log(a / (1 - a))


def granular(a, fuerza=1.65, ruido=1.35, suavidad=.97, F0=.133, BW=.11, luces=2.2, sombras=.64, semilla=7):
    """Dark dots grow as the picture darkens: specks in the lights, gaps in the darks."""
    g = trama(*a.shape[:2], ruido, F0, BW, semilla)
    L = logit(a @ LUM)
    claro = 1 / (1 + np.exp(-np.where(L > 0, L * luces, L * sombras)))  # share left without ink
    claro = np.clip(claro, .004, .985)  # stray specks survive in pure white
    q = np.linspace(0, 1, 257)
    corte = np.interp(claro, q, np.quantile(g[::3, ::3], q))
    tinta = 1 / (1 + np.exp(-(g - corte) / suavidad))
    return 1 / (1 + np.exp(-(logit(a) + fuerza * ((1 - claro) - tinta)[..., None])))


def aplicar(a, tono="azul", mezcla=None, contraste=1.2, brillo=-.7, color=.018, **k):
    pal = PALETAS[tono]
    if mezcla is None:
        mezcla = pal["pinta"]
    a = suave(a, .7)
    lo, hi = np.percentile(a @ LUM, [1, 99])
    a = np.clip((a - lo) / max(hi - lo, .2), 0, 1)
    a = 1 / (1 + np.exp(-np.minimum(logit(a) * contraste + brillo, 2.5)))  # leave room for specks in white
    a = granular(a, **k)  # before the colour, so specks take the tone's own hue
    piso, techo = np.array([10, 11, 12]) / 255, np.array([228, 236, 238]) / 255
    natural = piso + a * (techo - piso)
    if not pal["luz"]:
        return natural + color * motas(*a.shape[:2])
    luz, t = np.array(pal["luz"], np.float32) / 255, np.array(pal["color"], np.float32) / 255
    mapa = np.dstack([np.interp(a @ LUM, luz, t[:, c]) for c in range(3)])
    return natural * (1 - mezcla) + mapa * mezcla + color * motas(*a.shape[:2])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("entrada"); p.add_argument("salida")
    p.add_argument("--tono", default="azul", choices=list(PALETAS))
    p.add_argument("--fuerza", type=float, default=1.65)
    p.add_argument("--lado", type=int, default=2048)
    o = p.parse_args()
    guardar(aplicar(leer(o.entrada, o.lado), o.tono, fuerza=o.fuerza), o.salida)
