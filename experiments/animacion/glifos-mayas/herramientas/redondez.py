#!/usr/bin/env python3
"""How round are the blocks? For every closed form in a picture: its corner radius as a share of half its short side
(rho: 0 is a square corner, 1 a full round one, as on a circle or a pill) and how much of its bounding box it fills
(1 a rectangle, 0.785 an ellipse). Written on 5 Dec 2026, after Ricardo said the walls and pots were «too squared off»:
his sign drawings' outlines read rho 0.60-0.71 and fill 0.86-0.90, the old blocks' squares rho 0.45-0.51 and fill
0.92-0.94 (README, «Rounder», with the commands and what the tool cannot tell apart).

  python3 herramientas/redondez.py linea <image> [--caja x0,y0,x1,y1] [--min 60]   # dark outlines on a light ground
  python3 herramientas/redondez.py claro <image> [--caja …] [--cierra 4]            # light forms on a dark ground

linea takes what each outline encloses (drawings, a pot's painted blocks); claro takes each light patch, first closing
gaps up to --cierra px wide so the lines cut inside a block don't split it (blocks reserved from a painted ground, a
relief under side light). Forms touching the picture's edge or narrower than --min px are skipped. --umbral sets the
grey level that separates dark from light (default: Otsu's). Prints one line per form and the medians.
Needs ffmpeg, numpy and scipy.
"""
import subprocess
import sys

import numpy as np
from scipy import ndimage as ndi


def gris(ruta, caja):
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", ruta],
                                   capture_output=True, text=True, check=True).stdout.strip().split(",")[:2])
    vf = "format=gray"
    if caja:
        x0, y0, x1, y1 = caja
        vf = f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0}," + vf
        w, h = x1 - x0, y1 - y0
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-vf", vf, "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w).astype(np.float32)


def otsu(g):
    hist = np.bincount(g.astype(np.uint8).ravel(), minlength=256).astype(np.float64)
    p = hist / hist.sum()
    w0 = np.cumsum(p)
    m = np.cumsum(p * np.arange(256))
    with np.errstate(divide="ignore", invalid="ignore"):
        var = (m[-1] * w0 - m) ** 2 / (w0 * (1 - w0))
    return int(np.nanargmax(var))


def formas(mask, minimo):
    """(w, h, fill, rho, x, y) for every form of the mask that clears the edge."""
    lab, n = ndi.label(mask)
    H, W = mask.shape
    out = []
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        ys, xs = sl
        w, h = xs.stop - xs.start, ys.stop - ys.start
        if w < minimo or h < minimo * .5 or xs.start == 0 or ys.start == 0 or xs.stop == W or ys.stop == H:
            continue
        m = lab[sl] == k
        m = ndi.binary_fill_holes(m)
        corto = min(w, h)
        rhos = []
        for (cx, sx), (cy, sy) in [((0, 1), (0, 1)), ((w - 1, -1), (0, 1)), ((0, 1), (h - 1, -1)), ((w - 1, -1), (h - 1, -1))]:
            t = 0
            while t < corto // 2 and not m[cy + sy * t, cx + sx * t]:
                t += 1
            rhos.append(t * 2 ** .5 / (2 ** .5 - 1) / (corto / 2))   # the radius of the round corner that leaves this gap
        out.append((w, h, m.sum() / (w * h), float(np.mean(rhos)), xs.start, ys.start))
    return sorted(out, key=lambda f: -f[0] * f[1])


def main(a):
    modo, ruta = a[0], a[1]
    op = {a[i]: a[i + 1] for i in range(2, len(a) - 1, 2)}
    caja = [int(v) for v in op["--caja"].split(",")] if "--caja" in op else None
    minimo, cierra = int(op.get("--min", 60)), int(op.get("--cierra", 4))
    g = gris(ruta, caja)
    um = int(op["--umbral"]) if "--umbral" in op else otsu(g)
    if modo == "linea":
        linea = g < um
        fuera, n = ndi.label(~linea)
        borde = set(fuera[0]) | set(fuera[-1]) | set(fuera[:, 0]) | set(fuera[:, -1])
        mask = ~np.isin(fuera, [b for b in borde if b])            # the outlines and everything they enclose
    elif modo == "claro":
        mask = g > um
        if cierra:
            y, x = np.ogrid[-cierra:cierra + 1, -cierra:cierra + 1]
            disco = x * x + y * y <= cierra * cierra
            mask = ndi.binary_opening(ndi.binary_closing(mask, disco), disco)
    else:
        sys.exit(__doc__)
    fs = formas(mask, minimo)
    print(f"{ruta.split('/')[-1]}  {modo}  umbral {um}  formas {len(fs)}")
    for w, h, fill, rho, x, y in fs[:int(op.get('--ver', 12))]:
        print(f"  {w:4d} x {h:4d} at {x:4d},{y:4d}   fill {fill:.3f}   rho {rho:.2f}")
    if fs:
        print(f"  median rho {np.median([f[3] for f in fs]):.2f}   median fill {np.median([f[2] for f in fs]):.3f}   (n = {len(fs)})")
    return fs


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1:])
