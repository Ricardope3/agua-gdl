# campo_girado.py <image> <angle|a0:a1> <y1> <nu> <nv> [x0,y0,x1,y1 to leave out]: the colour field above the line y1
# (fraction of the height) of a sheet of parallel beams, sampled in the beams' own axes so a coarse grid keeps them sharp:
#   u = x·sin(a) + yy·cos(a) across the beams, v = -x·cos(a) + yy·sin(a) along them, x in widths, yy = (y - y1·H)/W.
# With a0:a1 it first picks the angle (0.5° steps) whose profile across u varies most. Each cell is the median of its
# pixels (stars and small type drop out); an empty cell takes the nearest filled one along v. Prints the angle, the u and v
# ranges and nv rows of nu hex colours, top (far end of the beams) first: paste them into campo(us, vs, rows).
import subprocess, sys
import numpy as np

img, ang, y1, nu, nv = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
fuera = [float(v) for v in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", img],
                               capture_output=True, text=True).stdout.strip().split(","))
W = 720; H = round(W * h / w)
d = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", img, "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                   capture_output=True).stdout
a = np.frombuffer(d, np.uint8).reshape(H, W, 3).astype(np.float32)
ys, xs = np.mgrid[0:H, 0:W]
x = (xs + .5) / W; yy = (ys + .5 - y1 * H) / W
ok = yy < 0
if fuera: ok &= ~((x > fuera[0]) & (x < fuera[2]) & (ys / H > fuera[1]) & (ys / H < fuera[3]))


def ejes(g):
    r = np.radians(g); return x * np.sin(r) + yy * np.cos(r), -x * np.cos(r) + yy * np.sin(r)


if ":" in ang:
    a0, a1 = map(float, ang.split(":")); mejor = None
    for g in np.arange(a0, a1 + .01, .5):
        u, _ = ejes(g); b = np.clip(((u[ok] - u[ok].min()) / (np.ptp(u[ok]) + 1e-9) * 300).astype(int), 0, 299)
        luma = a[ok] @ np.array([.299, .587, .114], np.float32)
        p = np.bincount(b, luma, 300) / np.maximum(1, np.bincount(b, minlength=300))
        s = float(np.abs(np.diff(p)).sum())
        if not mejor or s > mejor[0]: mejor = (s, g)
    ang = mejor[1]
ang = float(ang); u, v = ejes(ang)
u0, u1, v0, v1 = float(u[ok].min()), float(u[ok].max()), float(v[ok].min()), float(v[ok].max())
iu = np.clip(((u - u0) / (u1 - u0) * nu).astype(int), 0, nu - 1); iv = np.clip(((v - v0) / (v1 - v0) * nv).astype(int), 0, nv - 1)
g = np.full((nv, nu, 3), np.nan, np.float32)
for j in range(nv):
    for i in range(nu):
        m = ok & (iu == i) & (iv == j)
        if m.sum() >= 6: g[j, i] = np.median(a[m], 0)
for i in range(nu):
    lleno = [j for j in range(nv) if not np.isnan(g[j, i, 0])]
    for j in range(nv):
        if np.isnan(g[j, i, 0]): g[j, i] = g[min(lleno, key=lambda k: abs(k - j)), i] if lleno else 0
print(f"angle {ang}  u {u0:.4f} {u1:.4f}  v {v0:.4f} {v1:.4f}  (cell centres: u0 + (i + .5)·(u1 - u0)/nu)")
for r in g: print(" ".join("%02x%02x%02x" % tuple(int(round(c)) for c in px) for px in r))
