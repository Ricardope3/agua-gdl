#!/usr/bin/env python3
"""Glyph motifs filled with living water, at the frame's edges: 8 s loops on black, 1080 x 1920, 30 fps.

  python3 glifos.py still <outdir> <layout> <frame> [<frame> …]
  python3 glifos.py video <out.mp4> <layout> [--procs 4]
  python3 glifos.py list

A layout is a set of bodies (cartouche bands, scroll feet, bars, dots, rings, a lying S), each a signed distance
field. Particles live inside the bodies, are carried by fields that repeat every loop, and are pressed back under
the outline whenever they leave; each body breathes on its own phase: the water recedes to its outline and floods
back. Every frame is a function of its number alone, and frame 240 equals frame 0. Needs numpy, scipy and ffmpeg.
README.md says which numbers come from the reference ring and which are choices.
"""
import subprocess
import sys

import numpy as np
from scipy import ndimage as ndi

W, H, FPS, FRAMES = 1080, 1920, 30, 240
T = FRAMES / FPS
S = 2                       # the fields are worked at half size
GW, GH = W // S, H // S
N = 1_800_000
TAU = 2 * np.pi
FAR = 1e3

RAMP_L = np.array([0, 25, 60, 105, 160, 223, 255], np.float32)
RAMP = np.array([(0, 0, 0), (17, 22, 51), (39, 61, 126), (67, 103, 194), (101, 156, 237), (231, 238, 247), (255, 255, 255)], np.float32)

YY, XX = np.mgrid[0:GH, 0:GW].astype(np.float32)
XX *= S
YY *= S


# ---- bodies: signed distance in stage pixels, negative inside -------------------------------------------------

def rbox(cx, cy, hw, hh, rad):
    qx, qy = np.abs(XX - cx) - hw + rad, np.abs(YY - cy) - hh + rad
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rad


def circle(cx, cy, r):
    return np.hypot(XX - cx, YY - cy) - r


def stroke(pts, w):
    """A line through pts with round ends; w is its half-width, one number or one per point (a brush that thins)."""
    pts = np.asarray(pts, np.float32)
    ws = np.broadcast_to(np.asarray(w, np.float32), (len(pts),))
    d = np.full(XX.shape, FAR, np.float32)
    pad = ws.max() + 90
    x0, x1, y0, y1 = pts[:, 0].min() - pad, pts[:, 0].max() + pad, pts[:, 1].min() - pad, pts[:, 1].max() + pad
    m = (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)
    px, py = XX[m], YY[m]
    best = np.full(px.shape, FAR, np.float32)
    for (ax, ay), (bx, by), wa, wb in zip(pts[:-1], pts[1:], ws[:-1], ws[1:]):
        vx, vy = bx - ax, by - ay
        h = np.clip(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(px - ax - h * vx, py - ay - h * vy) - (wa + (wb - wa) * h))
    d[m] = best
    return d


def bar(ax, ay, bx, by, w):
    n = 24                      # a bar swells a little in the middle, like a brush stroke or a pebble
    k = np.linspace(0, 1, n)
    return stroke(np.stack([ax + (bx - ax) * k, ay + (by - ay) * k], 1), w * (0.86 + 0.14 * np.sin(np.pi * k)))


def band(d, w):
    """The channel of width 2w along a body's outline: the double line of a cartouche."""
    return np.abs(d + w) - w


def scroll(cx, cy, r, turn=1, start=0.0, laps=1.35, w=None, stem=0.0):
    """A scroll foot: a spiral that winds in from radius r, thinning as it goes and ending in a drop."""
    w = w or r * 0.2
    a = np.linspace(0, laps * TAU, 160)
    rr = r * (1 - 0.72 * a / a[-1])
    pts = [(cx + q * np.cos(start + turn * b), cy + q * np.sin(start + turn * b)) for q, b in zip(rr, a)]
    ws = list(w * (1 - 0.5 * (a / a[-1]) ** 1.5))
    if stem:
        tx, ty = np.sin(start) * turn, -np.cos(start) * turn
        pts = [(pts[0][0] + tx * stem, pts[0][1] + ty * stem)] + pts
        ws = [w * 1.15] + ws
    return np.minimum(stroke(pts, ws), circle(pts[-1][0], pts[-1][1], w * 0.82))


def lazy_s(cx, cy, r, w, rot=0.0):
    """Two spirals joined: the lying S."""
    a = np.linspace(0, 1.25 * TAU, 140)
    rr = r * (1 - 0.7 * a / a[-1])
    wide = list(w * (1 - 0.5 * (a / a[-1]) ** 1.5))
    one = [(-r + q * np.cos(b), -q * np.sin(b)) for q, b in zip(rr, a)][::-1]
    two = [(r - q * np.cos(b), q * np.sin(b)) for q, b in zip(rr, a)]
    c, s = np.cos(rot), np.sin(rot)
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in one + two]
    return np.minimum(np.minimum(stroke(pts, wide[::-1] + wide), circle(*pts[0], w * 0.82)), circle(*pts[-1], w * 0.82))


def cartouche(cx, cy, size, feet=True, inner="ring"):
    hw = size / 2
    out = rbox(cx, cy, hw, hw * 0.94, size * 0.30)
    bodies = [band(out, size * 0.045), np.maximum(rbox(cx, cy, hw * 0.66, hw * 0.60, size * 0.20), -circle(cx, cy, size * 0.13))]
    if inner == "ring":
        bodies.append(circle(cx, cy, size * 0.075))
    if feet:
        y = cy + hw * 0.94 + size * 0.17
        for k, turn in ((-1, 1), (0, 1), (1, -1)):
            bodies.append(scroll(cx + k * size * 0.33, y, size * 0.135, turn=turn, start=-np.pi / 2, w=size * 0.03))
    return bodies


def layout(name):
    # few bodies, each wide enough to hold smoke: the reference is one fat volume, not a drawing
    if name == "cartucho":
        out = rbox(1130, -120, 760, 720, 430)
        top = [band(out, 85), np.maximum(rbox(1130, -120, 500, 460, 290), -circle(1010, 40, 120))]
        return top + [scroll(330, 1700, 400, turn=1, start=-np.pi / 2, w=105, laps=1.2), bar(-120, 1990, 1200, 1990, 70)]
    if name == "numeral":
        left = [bar(-10, 380, -10, 1250, 95), circle(215, 520, 105), circle(215, 815, 105), circle(215, 1110, 105)]
        right = [bar(1090, 980, 1090, 1800, 95), circle(872, 1130, 100), circle(872, 1400, 100), circle(872, 1670, 100)]
        return left + right
    if name == "volutas":
        feet = [scroll(215, 1640, 400, turn=1, start=np.pi / 2, w=105, stem=320, laps=1.2), scroll(865, 1640, 400, turn=-1, start=np.pi / 2, w=105, stem=320, laps=1.2)]
        beads = [circle(160 + k * 380, 110, 165) for k in range(3)]
        return feet + beads
    if name == "nube":
        s = [lazy_s(420, 1700, 330, 105, rot=-0.16)]
        rings = [band(circle(1060, 60, 600), 95), np.maximum(circle(1060, 60, 330), -circle(960, 150, 95))]
        return s + rings + [circle(150, 1180, 70), circle(880, 1330, 62)]
    sys.exit("layouts: " + " ".join(LAYOUTS))


LAYOUTS = ["cartucho", "numeral", "volutas", "nube"]


# ---- the water ------------------------------------------------------------------------------------------------

def waves(seed, n, wavelength, laps):
    """n plane waves about `wavelength` px long, each repeating a whole number of times (up to `laps`) per loop."""
    r = np.random.default_rng(seed)
    a = r.random(n) * TAU
    k = TAU / (wavelength * (0.7 + 0.6 * r.random(n)))
    m = r.integers(1, laps + 1, n) * r.choice([-1, 1], n)
    return (k * np.cos(a)).astype(np.float32), (k * np.sin(a)).astype(np.float32), (r.random(n) * TAU).astype(np.float32), \
        (m * TAU / T).astype(np.float32), (1 / k / np.sqrt(n)).astype(np.float32)


FIELDS = [(waves(1, 5, 520, 1), 0.42, "curl"), (waves(2, 6, 240, 2), 0.22, "curl"), (waves(3, 6, 230, 2), 0.13, "grad"), (waves(4, 7, 110, 3), 0.04, "grad")]
SMOKE = [(waves(5, 6, 520, 1), 1.0), (waves(6, 7, 230, 2), 0.55), (waves(7, 8, 95, 3), 0.22)]


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Scene:
    def __init__(self, name):
        bodies = layout(name)
        stack = np.stack(bodies)
        self.d = stack.min(axis=0)
        self.group = stack.argmin(axis=0)
        self.ng = len(bodies)
        gy, gx = np.gradient(ndi.gaussian_filter(self.d, 2.5), S)
        n = np.hypot(gx, gy) + 1e-6
        self.gx, self.gy = gx / n, gy / n
        rng = np.random.default_rng(11)
        inside = np.flatnonzero(self.d.ravel() < 0)
        pick = rng.choice(inside, N)
        self.x0 = (pick % GW * S + rng.random(N) * S).astype(np.float32)
        self.y0 = (pick // GW * S + rng.random(N) * S).astype(np.float32)
        self.g = self.group.ravel()[pick]
        self.e1 = rng.random(N).astype(np.float32)
        self.e2 = rng.random(N).astype(np.float32)
        self.n1 = rng.standard_normal(N).astype(np.float32)
        self.n2 = rng.standard_normal(N).astype(np.float32)
        self.phase = np.random.default_rng(5).random(self.ng).astype(np.float32)[self.g] * TAU
        self.depth0 = -self.at(self.d, self.x0, self.y0)
        # how deep each body is: the depth below which only a tenth of its water sits
        deep = np.ones(self.ng, np.float32)
        for k in range(self.ng):
            if (self.g == k).any():
                deep[k] = max(np.percentile(self.depth0[self.g == k], 98), 6)
        self.deep = deep[self.g]
        big = ndi.zoom(self.d, S, order=1)
        self.group_big = np.repeat(np.repeat(self.group, S, axis=0), S, axis=1)
        self.phase_g = np.random.default_rng(5).random(self.ng).astype(np.float32) * TAU
        self.line = 30 * np.exp(-(big / 1.2) ** 2) + 9 * np.exp(-(np.maximum(big, 0) / 9) ** 2) * (big > 0)

    def at(self, field, x, y):
        return ndi.map_coordinates(field, [y / S, x / S], order=1, mode="nearest")

    def smoke(self, x, y, t):
        """How much each place shines: a cloud texture read where the particle ends up, so no seam follows the water."""
        w1, w2 = TAU / T, 2 * TAU / T
        sx = x + 120 * np.sin(y / 190 + w1 * t) + 45 * np.sin(x / 83 - w2 * t + 1.7)
        sy = y + 120 * np.cos(x / 230 - w1 * t + 0.6) + 45 * np.sin(y / 97 + w2 * t + 4.1)
        v = np.zeros_like(x)
        for (kx, ky, ph, om, _), gain in SMOKE:
            for j in range(len(kx)):
                v += gain * np.sin(kx[j] * sx + ky[j] * sy + ph[j] + om[j] * t) / np.sqrt(len(kx))
        wisps = np.clip(1 - np.abs(v) * 1.15, 0, 1) ** 2.2     # broad tendrils with soft flanks
        shine = 0.05 + 0.45 * smooth(0.5 + 0.55 * v) ** 2 + 1.9 * wisps * smooth(0.6 + 0.8 * np.sin(sx / 310 - sy / 270 + w1 * t))
        return shine * (0.36 / float(shine.mean()))

    def positions(self, f):
        t = f / FPS
        x, y = self.x0.copy(), self.y0.copy()
        for (kx, ky, ph, om, amp), disp, kind in FIELDS:
            dx, dy = np.zeros_like(x), np.zeros_like(y)
            for j in range(len(kx)):
                c = np.cos(kx[j] * x + ky[j] * y + ph[j] + om[j] * t) * amp[j]
                if kind == "curl":
                    dx += c * ky[j]
                    dy -= c * kx[j]
                else:
                    dx += c * kx[j]
                    dy += c * ky[j]
            x += disp * dx
            y += disp * dy
        # a slosh along each outline: the water runs round its channel and back
        tx, ty = -self.at(self.gy, x, y), self.at(self.gx, x, y)
        run = 34 * np.sin(TAU * t / T + self.phase + self.depth0 / 30)
        x += tx * run
        y += ty * run

        # breathing: each body's water recedes to a band under its outline, then floods back
        level = 0.5 - 0.5 * np.cos(TAU * t / T + self.phase)
        level = smooth(level * 1.25)
        keep = self.deep * (0.10 + 0.90 * level)              # the deepest the water may sit, in px
        limb = self.e2 < 0.025
        halo = (self.e2 >= 0.025) & (self.e2 < 0.075)
        self.level = level
        want_max = np.where(limb, 3.0 * self.e1, keep * (0.25 + 0.75 * self.e1 ** 0.8))
        pressed = np.zeros(N, bool)
        for _ in range(4):
            dep = -self.at(self.d, x, y)
            gx, gy = self.at(self.gx, x, y), self.at(self.gy, x, y)
            over = dep > want_max                              # too deep: move out toward the outline
            out = dep < 0.5                                     # left the body: back under the outline
            step = np.where(over, dep - want_max, np.where(out, dep - (0.5 + 5 * self.e1 * self.e1), 0))
            pressed |= over | out
            x += gx * step
            y += gy * step
        shine = self.smoke(x, y, t)
        shine = np.where(limb, 0.30, np.where(pressed, 0.6 * shine + 0.22, shine))
        # a little water outside the glass, as a glow
        dep = -self.at(self.d, x, y)
        gx, gy = self.at(self.gx, x, y), self.at(self.gy, x, y)
        reach = np.where(halo, dep + 30 * np.abs(self.n1) * self.e1, 0)
        # emptied, a body's water waits outside it as a crescent of haze on one side, as the reference's does
        side = np.clip(gx * np.cos(self.phase + 0.4 * np.sin(TAU * t / T)) + gy * np.sin(self.phase + 0.4 * np.sin(TAU * t / T)), 0, 1) ** 1.5
        away = (1 - level) ** 2 * side * (self.e1 < 0.6) * ~limb * ~halo
        reach = reach + away * (dep + 95 * (0.25 * np.abs(self.n1) + 0.75 * self.e2 ** 0.7))
        x += gx * reach + 1.2 * self.n1 * ~halo
        y += gy * reach + 1.2 * self.n2 * ~halo
        shine = np.where(halo, 0.22, shine)
        return x, y, shine, away > 0.02

    def render(self, f):
        x, y, shine, hazy = self.positions(f % FRAMES)
        ix, iy = np.rint(x).astype(np.int32), np.rint(y).astype(np.int32)
        ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
        unit = (self.d < 0).sum() * S * S / N                   # one unit = one particle a pixel, whatever the layout
        idx = iy[ok] * W + ix[ok]
        dens = np.bincount(idx, weights=shine[ok] * ~hazy[ok], minlength=W * H).reshape(H, W).astype(np.float32) * unit
        haze = np.bincount(idx, weights=hazy[ok] * 0.5, minlength=W * H).reshape(H, W).astype(np.float32) * unit
        core = 0.45 * dens + 0.55 * ndi.gaussian_filter(dens, 1.1) + ndi.gaussian_filter(haze, 8.0)
        dens = dens + haze
        # light spilling out of the water: two soft glows, worked at a quarter of the size
        small = dens.reshape(H // 4, 4, W // 4, 4).mean(axis=(1, 3))
        glow = ndi.zoom(0.50 * ndi.gaussian_filter(small, 2.2) + 0.55 * ndi.gaussian_filter(small, 9.0), 4, order=1)
        lum = 255 * (1 - np.exp(-(core * 0.60 + glow * 0.34)))
        t = (f % FRAMES) / FPS
        lv = smooth((0.5 - 0.5 * np.cos(TAU * t / T + self.phase_g)) * 1.25)
        lum = np.maximum(lum, self.line * (1 - 0.85 * lv)[self.group_big])   # the outline shows only while its body is empty
        dust = np.random.default_rng(900 + f % FRAMES).random((H, W)).astype(np.float32)
        lum *= 0.88 + 0.24 * dust
        rgb = np.stack([np.interp(lum, RAMP_L, RAMP[:, c]) for c in range(3)], axis=-1).astype(np.float32)
        # the lens: red a touch larger and blue a touch smaller, so bright edges carry a thin coloured fringe
        for ch, k in ((0, 1.003), (2, 0.997)):
            rgb[..., ch] = ndi.affine_transform(rgb[..., ch], [[1 / k, 0], [0, 1 / k]], offset=[H / 2 - H / 2 / k, W / 2 - W / 2 / k], order=1, mode="nearest")
        return np.clip(rgb, 0, 255).astype(np.uint8)


def png(path, a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", "-", "-frames:v", "1", path],
                   input=a.tobytes(), check=True)


_scene = None


def _start(name):
    global _scene
    _scene = Scene(name)


def _bytes(f):
    return _scene.render(f).tobytes()


def main():
    a = sys.argv
    if len(a) >= 5 and a[1] == "still":
        sc = Scene(a[3])
        for f in map(int, a[4:]):
            png(f"{a[2]}/{a[3]}-f{f:03d}.png", sc.render(f))
    elif len(a) >= 4 and a[1] == "video":
        from multiprocessing import Pool
        procs = int(a[a.index("--procs") + 1]) if "--procs" in a else 4
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a[2]], stdin=subprocess.PIPE)
        with Pool(procs, initializer=_start, initargs=(a[3],)) as pool:
            for b in pool.imap(_bytes, range(FRAMES), chunksize=2):
                enc.stdin.write(b)
        enc.stdin.close()
        enc.wait()
    elif len(a) == 2 and a[1] == "list":
        print(" ".join(LAYOUTS))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
