#!/usr/bin/env python3
"""Free water in the corners whose currents turn the way glyph curls do. No outline, no container: only particles.

  python3 corrientes.py still <outdir> <frame> [<frame> …] [--scale 0.5]
  python3 corrientes.py video <out.mp4> [--scale 0.5] [--procs 4]

Ricardo's choices (15 Dec 2026): the motif lives «in the currents», «barely hinted»; «corner clouds»; «calm drift
only». Each particle rides a steady flow of scroll eddies for one loop (8 s) and is reborn where it started, fading
in and out, with the births spread over the loop; so the water always travels and frame 240 is frame 0. How bright
a particle is comes from a cloud texture carried by the same flow, which the eddies wind into arms.
Needs numpy, scipy and ffmpeg.
"""
import subprocess
import sys

import numpy as np
from scipy import ndimage as ndi

W, H, FPS, FRAMES = 1080, 1920, 30, 240
T = FRAMES / FPS
N = 700_000
STEPS = 48
TAU = 2 * np.pi

RAMP_L = np.array([0, 25, 60, 105, 160, 223, 255], np.float32)
RAMP = np.array([(0, 0, 0), (17, 22, 51), (39, 61, 126), (67, 103, 194), (101, 156, 237), (231, 238, 247), (255, 255, 255)], np.float32)

# eddies: centre, radius of fastest water (px), speed there (px/s; + turns clockwise on screen), pull toward the centre
EDDIES = [
    (840, 330, 300, 58, 0.22),      # a scroll in the top right corner
    (470, 150, 170, -30, 0.15),     # its smaller twin turning the other way: together, a lying S
    (240, 1590, 320, -58, 0.22),    # a scroll in the bottom left
    (640, 1800, 180, 30, 0.15),
    (1000, 760, 95, 26, 0.10),      # two small whirlpools, like beads
    (95, 1150, 95, -26, 0.10),
]
# where the water is: soft clouds (centre, radii, weight)
CLOUDS = [(860, 280, 400, 360, 1.0), (230, 1640, 400, 360, 1.0), (1020, 760, 130, 170, 0.5), (70, 1150, 130, 170, 0.5)]


def velocity(x, y):
    vx = np.zeros_like(x)
    vy = np.zeros_like(y)
    for cx, cy, r0, v0, pull in EDDIES:
        dx, dy = x - cx, y - cy
        r = np.hypot(dx, dy) + 1e-3
        v = v0 * (r / r0) * np.exp(1 - r / r0)             # fastest at r0, still at the centre and far away
        vx += v * (-dy / r) - pull * abs(v) * dx / r
        vy += v * (dx / r) - pull * abs(v) * dy / r
    # a slow meander so no path is a perfect circle
    vx += 7 * np.sin(y / 210 + 1.3) + 4 * np.sin(x / 95 + y / 140)
    vy += 7 * np.sin(x / 240 + 0.4) + 4 * np.cos(x / 120 - y / 105 + 2.0)
    return vx, vy


def cloud(x, y):
    e = np.zeros_like(x)
    for cx, cy, rx, ry, w in CLOUDS:
        e = np.maximum(e, w * np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 1.5))
    return e


def texture(x, y):
    """Broad tendrils: bright along the zero lines of a few long waves."""
    r = np.random.default_rng(21)
    v = np.zeros_like(x)
    for wavelength, gain, n in ((430, 1.0, 5), (190, 0.6, 6), (85, 0.25, 7)):
        for _ in range(n):
            a = r.random() * TAU
            k = TAU / (wavelength * (0.7 + 0.6 * r.random()))
            v += gain * np.sin(k * np.cos(a) * x + k * np.sin(a) * y + r.random() * TAU) / np.sqrt(n)
    return 0.03 + 0.22 * np.clip(0.5 + 0.5 * v, 0, 1) ** 2 + 1.5 * np.clip(1 - np.abs(v) * 1.15, 0, 1) ** 2.2


class Water:
    def __init__(self):
        rng = np.random.default_rng(3)
        xs, ys = [], []
        while sum(len(a) for a in xs) < N:                   # seeds drawn where the clouds are
            x = rng.random(N).astype(np.float32) * (W + 300) - 150
            y = rng.random(N).astype(np.float32) * (H + 300) - 150
            keep = rng.random(N) < cloud(x, y)
            xs.append(x[keep])
            ys.append(y[keep])
        x, y = np.concatenate(xs)[:N], np.concatenate(ys)[:N]
        dt = T / STEPS
        path = [(x.copy(), y.copy())]
        for _ in range(STEPS):                               # midpoint steps along the steady flow
            vx, vy = velocity(x, y)
            mx, my = velocity(x + vx * dt / 2, y + vy * dt / 2)
            x, y = x + mx * dt, y + my * dt
            path.append((x.copy(), y.copy()))
        self.px = np.stack([p[0] for p in path])
        self.py = np.stack([p[1] for p in path])
        self.born = rng.random(N).astype(np.float32) * FRAMES   # each particle's age at frame 0
        self.jx = rng.standard_normal(N).astype(np.float32)
        self.jy = rng.standard_normal(N).astype(np.float32)
        # the texture rides the flow: read it where the particle stood at frame 0
        bx, by = self.at(self.born)
        self.shine = texture(bx, by).astype(np.float32)
        self.shine *= 0.4 / self.shine.mean()

    def at(self, age):
        s = age / FRAMES * STEPS
        i = np.minimum(s.astype(np.int32), STEPS - 1)
        k = (s - i).astype(np.float32)
        j = np.arange(N)
        return self.px[i, j] * (1 - k) + self.px[i + 1, j] * k, self.py[i, j] * (1 - k) + self.py[i + 1, j] * k

    def render(self, f, scale=1.0):
        age = (self.born + f) % FRAMES
        x, y = self.at(age)
        life = np.sin(np.pi * age / FRAMES) ** 2
        w = self.shine * life * 2.0 * np.clip(cloud(x, y) * 1.6, 0, 1)
        for cx, cy, r0, _, _ in EDDIES:                       # a dark eye in each eddy, as in the reference's disc
            w *= 1 - np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (0.22 * r0) ** 2))
        ww, hh = int(W * scale), int(H * scale)
        ix = np.rint((x + 1.3 * self.jx) * scale).astype(np.int32)
        iy = np.rint((y + 1.3 * self.jy) * scale).astype(np.int32)
        ok = (ix >= 0) & (ix < ww) & (iy >= 0) & (iy < hh)
        dens = np.bincount(iy[ok] * ww + ix[ok], weights=w[ok], minlength=ww * hh).reshape(hh, ww).astype(np.float32)
        dens *= 2_000_000 / N / (scale * scale) * 0.05
        core = 0.5 * dens + 0.5 * ndi.gaussian_filter(dens, 1.1 * max(scale, 0.6))
        glow = 0.5 * ndi.gaussian_filter(dens, 9 * scale) + 0.5 * ndi.gaussian_filter(dens, 34 * scale)
        lum = 255 * (1 - np.exp(-(core * 0.55 + glow * 0.30)))
        lum *= 0.9 + 0.2 * np.random.default_rng(700 + f % FRAMES).random((hh, ww)).astype(np.float32)
        rgb = np.stack([np.interp(lum, RAMP_L, RAMP[:, c]) for c in range(3)], axis=-1)
        return np.clip(rgb, 0, 255).astype(np.uint8)


_w = None
_scale = 1.0


def _start(scale):
    global _w, _scale
    _w, _scale = Water(), scale


def _bytes(f):
    return _w.render(f, _scale).tobytes()


def main():
    a = sys.argv
    scale = float(a[a.index("--scale") + 1]) if "--scale" in a else 1.0
    ww, hh = int(W * scale), int(H * scale)
    if len(a) >= 4 and a[1] == "still":
        w = Water()
        for f in [int(v) for v in a[3:] if v.isdigit()]:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ww}x{hh}", "-i", "-", "-frames:v", "1",
                            f"{a[2]}/corrientes-f{f:03d}.png"], input=w.render(f, scale).tobytes(), check=True)
    elif len(a) >= 3 and a[1] == "video":
        from multiprocessing import Pool
        procs = int(a[a.index("--procs") + 1]) if "--procs" in a else 4
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ww}x{hh}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a[2]], stdin=subprocess.PIPE)
        with Pool(procs, initializer=_start, initargs=(scale,)) as pool:
            for b in pool.imap(_bytes, range(FRAMES), chunksize=2):
                enc.stdin.write(b)
        enc.stdin.close()
        enc.wait()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
