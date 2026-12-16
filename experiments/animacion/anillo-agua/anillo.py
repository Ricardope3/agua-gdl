#!/usr/bin/env python3
"""A ring of water: particles parked as a crescent on a thin ring pour in, fill a disc with a hole, and drain again.

  python3 anillo.py still <outdir> <frame> [<frame> …]   # PNG stills
  python3 anillo.py video <out.mp4> [--procs 4]          # all frames, piped to ffmpeg

Every frame is a function of its number alone. Needs numpy, scipy and ffmpeg. README.md has the reference's
numbers and how each one maps to a constant here.
"""
import subprocess
import sys

import numpy as np
from scipy import ndimage as ndi

W, H, FPS, FRAMES = 720, 900, 30, 1304
CX, CY, R = 360.0, 450.0, 226.0
N = 650_000
SPREAD = 1.45  # the water starts wider than the ring, so the warp never uncovers the wall
TAU = 2 * np.pi

# beats, in frames (README, «Beats»)
FILL = (38, 80)        # the crescent pours into the ring
OPEN = (44, 300)       # the hole closes to its resting size
PUSH = (505, 727)      # the camera pushes in
SNAP = (728, 752)      # and snaps back with the colours split
DRAIN_HOLE = (1090, 1215)
DRAIN = (1150, 1292)

RAMP_L = np.array([0, 25, 60, 105, 160, 223, 255], np.float32)
RAMP = np.array([(0, 0, 0), (17, 22, 51), (39, 61, 126), (67, 103, 194), (101, 156, 237), (231, 238, 247), (255, 255, 255)], np.float32)

rng = np.random.default_rng(7)
U = rng.random(N).astype(np.float32)
TH = (rng.random(N) * TAU).astype(np.float32)
G1 = rng.standard_normal(N).astype(np.float32)
G3 = rng.standard_normal(N).astype(np.float32)
G2 = np.abs(rng.standard_normal(N)).astype(np.float32)
E1 = rng.random(N).astype(np.float32)
E2 = rng.random(N).astype(np.float32)
P0 = (SPREAD * np.stack([np.sqrt(U) * np.cos(TH), np.sqrt(U) * np.sin(TH)])).astype(np.float32)


def waves(seed, n, freq):
    r = np.random.default_rng(seed)
    a = r.random(n) * TAU
    k = freq * (0.7 + 0.6 * r.random(n))
    return (k * np.cos(a)).astype(np.float32), (k * np.sin(a)).astype(np.float32), (r.random(n) * TAU).astype(np.float32), \
        ((0.5 + r.random(n)) * r.choice([-1, 1], n)).astype(np.float32), (1 / k / np.sqrt(n)).astype(np.float32)


# (waves, displacement in ring radii, speed in rad/s, kind)
FIELDS = [
    (waves(1, 5, 1.6), 0.40, 0.20, "curl"),
    (waves(2, 6, 3.4), 0.20, 0.30, "curl"),
    (waves(3, 6, 4.2), 0.17, 0.37, "grad"),
    (waves(4, 7, 9.0), 0.055, 0.52, "grad"),
]
SMOKE = [(waves(5, 6, 2.6), 1.0, 0.14), (waves(6, 7, 6.0), 0.55, 0.26)]


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def span(f, a, b):
    return np.clip((f - a) / (b - a), 0, 1)


def fluid(t):
    """Where each particle sits in the full disc, in ring radii."""
    x, y = P0[0].copy(), P0[1].copy()
    for (kx, ky, ph, sp, amp), disp, speed, kind in FIELDS:
        dx = np.zeros_like(x)
        dy = np.zeros_like(y)
        for j in range(len(kx)):
            c = np.cos(kx[j] * x + ky[j] * y + ph[j] + sp[j] * speed * t) * amp[j]
            if kind == "curl":
                dx += c * ky[j]
                dy -= c * kx[j]
            else:
                dx += c * kx[j]
                dy += c * ky[j]
        x += disp * dx
        y += disp * dy
        if kind == "curl":
            cx, cy = x.copy(), y.copy()
    return x + 0.012 * G1, y + 0.012 * G3, smoke(cx, cy, t)


def smoke(x, y, t):
    """How much each particle shines: a cloud texture carried by the swirl, 0.04 in the voids to 1 in the wisps."""
    v = np.zeros_like(x)
    for (kx, ky, ph, sp, _), gain, speed in SMOKE:
        for j in range(len(kx)):
            v += gain * np.sin(kx[j] * x + ky[j] * y + ph[j] + sp[j] * speed * t) / np.sqrt(len(kx))
    wisps = np.clip(1 - np.abs(v) * 1.5, 0, 1) ** 4       # ribbons along the texture's zero lines
    return 0.03 + 0.55 * smooth(0.5 + 0.55 * v) ** 2 + 2.0 * wisps * smooth(0.75 + 0.5 * np.sin(0.9 * x - 1.3 * y + 0.2 * t))


def hole(f, t):
    """Centre and radius of the hole, in ring radii."""
    rest = 0.24 + 0.05 * np.sin(0.21 * t + 1.0)
    rest -= 0.13 * smooth(span(f, 700, 800)) * (1 - smooth(span(f, 930, 1060)))
    r = 0.97 + (rest - 0.97) * (1 - (1 - span(f, *OPEN)) ** 3)
    r += (0.97 - r) * smooth(span(f, *DRAIN_HOLE))
    hx = -0.04 + 0.07 * np.sin(0.17 * t + 2.0)
    hy = -0.06 + 0.06 * np.sin(0.13 * t + 0.3)
    return hx, hy, r


def positions(f):
    t = f / FPS
    x, y, shine = fluid(t)
    spin = -1.3 * (1 - span(f, FILL[0], 125)) ** 2 + 3.0 * smooth(span(f, DRAIN_HOLE[0], DRAIN[1])) ** 1.5
    spin += 0.12 * np.sin(1.1 * t) * (span(f, DRAIN_HOLE[0], DRAIN[1]) + (1 - span(f, FILL[0], 160)))
    cs, sn = np.cos(spin), np.sin(spin)
    x, y = x * cs - y * sn, x * sn + y * cs
    member = np.hypot(x, y) < 0.985
    shine = shine * (0.42 / max(float(shine[member].mean()), 1e-6))   # the same amount of light whatever the texture does
    hx, hy, rh = hole(f, t)
    dx, dy = x - hx, y - hy
    a = np.arctan2(dy, dx)
    wob = 1 + 0.16 * np.sin(2 * a + 0.5 * t) + 0.10 * np.sin(3 * a - 0.37 * t + 1.3) + 0.05 * np.sin(5 * a + 0.9 * t)
    r = np.hypot(dx, dy) + 1e-6
    r2 = np.sqrt(r * r + (rh * wob) ** 2)
    x, y = hx + dx * r2 / r, hy + dy * r2 / r
    # the wall: everything beyond 0.8 radii piles up under the rim
    r = np.hypot(x, y) + 1e-6
    inside = 1 - smooth((r - 0.97) / 0.05)
    limb = E2 < 0.030           # a thin bright limb under the glass
    halo = (E2 >= 0.030) & (E2 < 0.075)
    pushed = member & (r > 0.97)     # water the hole pressed against the glass stays under it, as a bright band
    rc = np.where(limb, 1 - 0.022 * G2, np.where(halo, 0.97 + 0.16 * G2 * E1, np.where(pushed, 0.985 - 0.05 * E1 * E1, np.minimum(r, 1.0))))
    shine = np.where(limb, 0.75, np.where(halo, 0.28, np.where(pushed, np.maximum(shine, 0.8), shine * inside)))
    x, y = x * rc / r, y * rc / r

    # parked: a crescent outside the ring, thick in the middle, a hairline at its tips
    drain = smooth(span(f, *DRAIN))
    centre = -0.55 + 1.10 * span(f, 600, 700) + 0.32 * np.sin(1.9 * t) + 0.12 * np.sin(3.1 * t + 1)
    half = 1.95 - 0.35 * span(f, 600, 700)
    off = (2 * E1 - 1)
    ang = centre + half * off
    thick = (0.30 + 0.09 * np.sin(2.3 * t)) * (1 - off * off) ** 1.6
    pr = 1 + thick * (0.25 * G2 + 0.75 * U ** 0.7) + 0.004 * G1
    px, py = pr * np.cos(ang), pr * np.sin(ang)

    # how far each particle is from parked (0) to loose (1): the far tip lets go first
    order = 0.5 + 0.5 * off
    s_in = smooth(span(f, *FILL) * 1.9 - order * 0.9)
    s_out = smooth(span(f, *DRAIN) * 1.9 - (1 - order) * 0.9)
    s = s_in * (1 - s_out)
    # along the ring, not across it: interpolate in polar coordinates
    fa = np.arctan2(y, x)
    fr = np.hypot(x, y)
    da = (fa - ang + np.pi) % TAU - np.pi
    aa = ang + da * s
    rr = pr + (fr - pr) * s
    return rr * np.cos(aa), rr * np.sin(aa), s, drain, shine, thick * (0.25 * G2 + 0.75 * U ** 0.7)


def camera(f):
    z = 1 + 1.30 * (1 - (1 - span(f, *PUSH)) ** 2.2)
    cx, cy = 0.0, 0.0
    p = smooth(span(f, PUSH[0], PUSH[0] + 110))
    cx, cy = -0.42 * p, 0.22 * p
    if f >= SNAP[0]:
        k = span(f, SNAP[0], SNAP[0] + 12)
        back = 1 - (1 - k) ** 3
        z = 2.30 + (1 - 2.30) * back + (0.07 * np.exp(-(f - 737) / 5.0) * np.cos((f - 737) * 0.9) if f >= 737 else 0.0)
        cx, cy = -0.42 * (1 - back), 0.22 * (1 - back)
    return z, cx, cy


def split(f, loose):
    """How far the red and blue pictures are scaled apart."""
    c = 0.014 * (1 - loose)
    if SNAP[0] <= f <= SNAP[1]:
        c += 0.075 * np.sin(np.pi * span(f, SNAP[0], SNAP[0] + 12)) * (1 - span(f, SNAP[0] + 6, SNAP[1])) + 0.02 * np.sin(np.pi * span(f, SNAP[0] + 10, SNAP[1])) ** 2
    return c


def render(f):
    x, y, s, drain, shine, out = positions(f)
    z, cx, cy = camera(f)
    sx = CX + (x - cx) * R * z
    sy = CY + (y - cy) * R * z
    ix = np.rint(sx).astype(np.int32)
    iy = np.rint(sy).astype(np.int32)
    ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
    idx = iy[ok] * W + ix[ok]
    sk = s[ok]
    hot = (out[ok] < 0.035)
    loose = np.bincount(idx, weights=sk * (0.25 * (1 - sk) + sk * shine[ok]) * 3.0, minlength=W * H).reshape(H, W).astype(np.float32)
    haze = np.bincount(idx, weights=(1 - sk) * ~hot, minlength=W * H).reshape(H, W).astype(np.float32)
    tips = np.bincount(idx, weights=(1 - sk) * hot, minlength=W * H).reshape(H, W).astype(np.float32)
    parked = 0.12 * ndi.gaussian_filter(haze, 9.0) + 0.6 * ndi.gaussian_filter(tips, 1.6)
    soft = min(0.25 + 0.5 * (z - 1), 0.9)        # closer in, each grain is a soft blot, not a pixel
    loose = (1 - soft) * loose + soft * ndi.gaussian_filter(loose, 0.8 * z)
    grain = np.random.default_rng(1000 + f).random((H, W)).astype(np.float32)
    f_ = float(f)
    swell = 0.8 + 0.45 * smooth(span(f_, 90, 520)) - 0.45 * smooth(span(f_, 900, 1130))
    dens = loose * swell * z ** 1.7 + parked * (0.55 + 0.9 * grain) * 1.5
    dens *= 500_000 / N
    lum = 255 * (1 - np.exp(-dens * 0.105))

    # the hairline ring, seen only while the water is parked
    mean_s = float(s.mean())
    line = (1 - smooth(mean_s * 2.2))
    if line > 0.01:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ax, ay = (xx - CX) / (R * z) + cx, (yy - CY) / (R * z) + cy
        a = np.arctan2(ay, ax)
        t = f / FPS
        rl = 1 + 0.004 * np.sin(5 * a + 2 * t) * (0.3 + drain) + 0.003 * np.sin(9 * a - 3 * t) * drain
        d = np.abs(np.hypot(ax, ay) - rl) * R * z
        lum = np.maximum(lum, 215 * line * np.exp(-(d / 0.9) ** 2))

    rgb = np.stack([np.interp(lum, RAMP_L, RAMP[:, c]) for c in range(3)], axis=-1).astype(np.float32)
    c = split(f, smooth(mean_s * 1.5))
    if c > 0.002:
        for ch, k in ((0, 1 + c), (2, 1 - c)):
            m = [[1 / k, 0], [0, 1 / k]]
            o = [CY - CY / k, CX - CX / k]
            rgb[..., ch] = ndi.affine_transform(rgb[..., ch], m, offset=o, order=1)
        # the split leaves green between the red and blue edges
    return np.clip(rgb, 0, 255).astype(np.uint8)


def png(path, a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", "-", "-frames:v", "1", path],
                   input=a.tobytes(), check=True)


def _bytes(f):
    return render(f).tobytes()


def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "still":
        for f in map(int, sys.argv[3:]):
            png(f"{sys.argv[2]}/f{f:04d}.png", render(f))
    elif len(sys.argv) >= 3 and sys.argv[1] == "video":
        from multiprocessing import Pool
        procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 4
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
        with Pool(procs) as pool:
            for b in pool.imap(_bytes, range(FRAMES), chunksize=4):
                enc.stdin.write(b)
        enc.stdin.close()
        enc.wait()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
