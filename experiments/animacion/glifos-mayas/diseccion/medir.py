#!/usr/bin/env python3
"""Measures a photo of a carved glyph wall: groove trace, line directions, block sizes, density and split of each block.

  python3 diseccion/medir.py <photo> <cajas.txt> <outdir>

<photo> is any image ffmpeg reads, scaled here to 1280x720 (the size cajas.txt was drawn on).
cajas.txt holds one block per line, `name x y w h`, set by hand: neither gradient energy nor brightness profiles
found the gaps between blocks, because the mortar is as textured as the carving (4 Dec 2026).
Writes <outdir>/trazo.png (grooves as ink), cuadricula.png (the boxes on the photo) and bloques/<name>.png (3x crops).
Needs numpy and ffmpeg (this ffmpeg build has drawbox but no drawtext, so the boxes carry no labels).
"""
import pathlib
import subprocess
import sys

import numpy as np

W, H = 1280, 720


def gauss(a, s):
    r = int(3 * s)
    x = np.arange(-r, r + 1)
    k = np.exp(-x * x / (2 * s * s))
    k /= k.sum()
    for ax in (1, 0):
        a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, mode="valid"), ax, a)
    return a


def main():
    foto, cajas, out = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    (out / "bloques").mkdir(parents=True, exist_ok=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", foto, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], check=True, capture_output=True).stdout
    g = np.frombuffer(raw, dtype=np.uint8).reshape(H, W).astype(float)

    # A groove is darker than its surroundings: fine detail minus a wide local mean.
    d = gauss(g, 1.2) - gauss(g, 14)
    ink = np.clip(255 + (d + 6) * 14, 0, 255)
    ink[d > -6] = 255
    pgm = out / "trazo.pgm"
    pgm.write_bytes(b"P5 %d %d 255\n" % (W, H) + ink.astype(np.uint8).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pgm), str(out / "trazo.png")], check=True)
    pgm.unlink()
    print("groove pixels, whole photo: %.1f%%" % (100 * (d < -6).mean()))

    # Directions of the strong edges (0 = a horizontal line, 90 = a vertical one).
    gy, gx = np.gradient(gauss(g, 2.0))
    mag = np.hypot(gx, gy)
    strong = mag > np.percentile(mag, 80)
    ang = (np.degrees(np.arctan2(gy, gx)) + 90) % 180
    h, _ = np.histogram(ang[strong], bins=12, range=(0, 180), weights=mag[strong])
    h = h / h.sum() * 100
    print("line directions, 15-degree bins, % of edge weight:", " ".join("%d-%d:%.1f" % (i * 15, i * 15 + 15, v) for i, v in enumerate(h)))
    print("even would be %.1f each; largest/smallest %.2f" % (100 / 12, h.max() / h.min()))

    b = [l.split() for l in cajas.read_text().splitlines() if l.strip()]
    w = np.array([int(x[3]) for x in b])
    hh = np.array([int(x[4]) for x in b])
    print("blocks: %d; width min/mean/max %d/%d/%d; height %d/%d/%d; mean width/height %.2f" % (len(b), w.min(), round(w.mean()), w.max(), hh.min(), round(hh.mean()), hh.max(), (w / hh).mean()))
    boxes = []
    for n, x, y, ww, h2 in b:
        x, y, ww, h2 = map(int, (x, y, ww, h2))
        blk = d[y + 10:y + h2 - 10, x + 8:x + ww - 8]
        col = np.convolve((blk < -6).mean(0), np.ones(5) / 5, mode="same")
        lo, hi = int(len(col) * .2), int(len(col) * .8)
        sx = lo + int(np.argmax(col[lo:hi]))  # the deepest vertical groove between 20% and 80% of the width
        print("%s grooves %.0f%% of the block; deepest vertical groove at %.0f%% of its width" % (n, (blk < -6).mean() * 100, 100 * sx / len(col)))
        boxes.append(f"drawbox=x={x}:y={y}:w={ww}:h={h2}:color=red@0.9:t=2")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", foto, "-vf", f"scale={W}:{H},crop={ww}:{h2}:{x}:{y},scale=iw*3:ih*3:flags=lanczos", "-frames:v", "1", "-update", "1", str(out / "bloques" / f"{n}.png")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", foto, "-vf", f"scale={W}:{H}," + ",".join(boxes), "-frames:v", "1", "-update", "1", str(out / "cuadricula.png")], check=True)


if __name__ == "__main__":
    main()
