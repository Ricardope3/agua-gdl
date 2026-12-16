#!/usr/bin/env python3
"""Numbers of a ring video, the same for the reference and for ours, so the two can be set side by side.

  python3 medir.py <video> [--csv motion.csv]

Per second: mean and largest luma change between frames (at 180 x 225), mean luma, share of lit pixels (luma > 24),
half-width of the lit area. Then, on five calm frames at full size: luma mean and spread inside the disc, grain
(spread of luma minus its 2 px blur), how alike two frames 10 apart are, and the colour of each luma band.
Needs numpy, scipy and ffmpeg.
"""
import subprocess
import sys

import numpy as np
from scipy import ndimage as ndi

L = np.array([.2126, .7152, .0722], np.float32)


def read(path, w, h, sel=None):
    vf = f"scale={w}:{h}" if not sel else f"select='{sel}',scale={w}:{h}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.float32)


def main():
    path = sys.argv[1]
    a = read(path, 180, 225)
    n = len(a)
    y = a @ L
    d = np.abs(np.diff(y, axis=0)).mean(axis=(1, 2))
    lum = y.mean(axis=(1, 2))
    lit = (y > 24).mean(axis=(1, 2))
    xx = np.arange(180)[None, :]
    rx = []
    for i in range(n):
        cols = np.where((y[i] > 24).any(axis=0))[0]
        rx.append((cols.max() - cols.min() + 1) / 2 / 180 if len(cols) else 0)
    rx = np.array(rx)
    if "--csv" in sys.argv:
        with open(sys.argv[sys.argv.index("--csv") + 1], "w") as f:
            f.write("frame,diff,luma,lit,halfwidth\n")
            for i in range(n):
                f.write(f"{i},{d[i - 1] if i else 0:.3f},{lum[i]:.2f},{lit[i]:.3f},{rx[i]:.3f}\n")
    print(f"{path}: {n} frames")
    print(" s  diff  max   luma  lit  halfw")
    for s in range(0, n, 30):
        dd = d[max(s - 1, 0):s + 29]
        print(f"{s // 30:2d} {dd.mean():5.2f} {dd.max():5.2f} {lum[s:s + 30].mean():6.1f} {lit[s:s + 30].mean():.2f} {rx[s:s + 30].mean():.3f}")
    print("frames whose change is over 3 x the median + 1:", (np.where(d > 3 * np.median(d) + 1)[0] + 1).tolist())
    print("calm stretches, median change: frames 90-500 %.2f, 780-1120 %.2f" % (np.median(d[90:500]), np.median(d[780:1120])))
    print("\nframe  inside mean  sd   grain  alike(+10)  share of disc and rgb per luma band 10-40, 40-80, 80-130, 130-190, 190+")
    for f in (150, 300, 450, 900, 1050):
        fr = read(path, 720, 900, f"eq(n,{f})+eq(n,{f + 10})")
        yy = fr @ L
        m = yy[0] > 20
        gy, gx = np.mgrid[0:900, 0:720]
        cx, cy = gx[m].mean(), gy[m].mean()
        r = np.hypot(gx - cx, gy - cy)
        ins = (r > 90) & (r < 200)
        hp = yy[0] - ndi.gaussian_filter(yy[0], 2)
        p, q = yy[0][r < 230] - yy[0][r < 230].mean(), yy[1][r < 230] - yy[1][r < 230].mean()
        bands = []
        for lo, hi in ((10, 40), (40, 80), (80, 130), (130, 190), (190, 256)):
            mm = (yy[0] >= lo) & (yy[0] < hi) & (r < 240)
            bands.append(f"{mm.sum() / (r < 240).sum() * 100:4.1f}% " + ("(%3d,%3d,%3d)" % tuple(fr[0][mm].mean(0).round()) if mm.sum() else "(  -  )"))
        print(f"{f:5d}  {yy[0][ins].mean():6.1f} {yy[0][ins].std():6.1f} {hp[ins].std():6.1f}   {(p * q).sum() / np.sqrt((p * p).sum() * (q * q).sum()):.2f}     " + "  ".join(bands))


if __name__ == "__main__":
    main()
