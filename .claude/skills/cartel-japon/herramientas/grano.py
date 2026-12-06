# grano.py <ours> <reference> <x,y> [<x,y> …]: the grain of a render against its reference in a 96-px box of the
# reference whose top-left corner is at x,y (fractions), ours scaled to the reference's width first. Pick flats and
# falloffs without type. Per box, for each image: luma mean · sd = grain after taking a 7x7 mean out, in levels of 255 ·
# grueso = sd of the 2x2-averaged grain over sd (0.5 = one-pixel static, towards 1 = soft clumps bigger than a pixel)
# · color = sd of the chroma grain (R-B) over the luma grain (0 = luma only).
import subprocess, sys
import numpy as np


def carga(p, w=None):
    if not w:
        w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(","))
    d = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", p, "-vf", f"scale={w}:-2:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(d, np.uint8).reshape(-1, w, 3).astype(np.float32), w


def media(a, n):
    k = n // 2; b = np.pad(a, ((k, k), (k, k)), mode="edge")
    return sum(b[i:i + a.shape[0], j:j + a.shape[1]] for i in range(n) for j in range(n)) / n / n


def mide(a, x, y):
    h, w = a.shape[:2]; y0, x0 = min(int(y * h), h - 96), min(int(x * w), w - 96); c = a[y0:y0 + 96, x0:x0 + 96]
    l = c @ np.array([.299, .587, .114], np.float32); g = l - media(l, 7); g2 = g[:96 // 2 * 2, :96 // 2 * 2].reshape(48, 2, 48, 2).mean((1, 3))
    q = c[..., 0] - c[..., 2]; q = q - media(q, 7)
    return f"luma {l.mean():5.1f}  sd {g.std():4.2f}  grueso {g2.std() / max(g.std(), 1e-6):.2f}  color {q.std() / max(g.std(), 1e-6):.2f}"


ref, w = carga(sys.argv[2]); our, _ = carga(sys.argv[1], w)
for p in sys.argv[3:]:
    x, y = map(float, p.split(","))
    print(f"{p:9s} nuestro    {mide(our, x, y)}\n{'':9s} referencia {mide(ref, x, y)}")
