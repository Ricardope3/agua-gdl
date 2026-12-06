# comparar.py <ours> <reference> [x0,y0,x1,y1]: numbers of a render against its reference, both scaled to 360x509
# (or the box, in fractions of each sheet). Prints one row per image and the difference between them:
#   luma p2 p25 p50 p75 p98 · chroma (max-min of RGB) mean and p90 · vivid = share of pixels with chroma > 110
#   dark = share with luma < 40 · borde = mean gradient of luma after a 3x3 box (print grain out), of 255 per px
#   celdas = mean |ours - reference| per channel on a 36x51 grid of cell means, of 255 (composition and colour)
#   filas / columnas = the same on row means and on column means (the vertical and the horizontal ramp)
# Type differs between the two sheets by design; use a box that leaves it out to judge the figure alone.
import subprocess, sys
import numpy as np

W, H = 360, 509


def carga(p, box):
    vf = f"scale={W}:{H}:flags=area"
    if box:
        x0, y0, x1, y1 = box
        vf = f"crop=iw*{x1 - x0}:ih*{y1 - y0}:iw*{x0}:ih*{y0}," + vf
    d = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", p, "-vf", vf, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                       capture_output=True).stdout
    return np.frombuffer(d, np.uint8).reshape(H, W, 3).astype(np.float32)


def caja(a):
    b = np.pad(a, 1, mode="edge")
    return sum(b[i:i + a.shape[0], j:j + a.shape[1]] for i in range(3) for j in range(3)) / 9


def fila(a):
    y = a @ np.array([.299, .587, .114], np.float32)
    c = a.max(2) - a.min(2)
    s = caja(y)
    g = (np.abs(np.diff(s, axis=0)).mean() + np.abs(np.diff(s, axis=1)).mean()) / 2
    p = np.percentile(y, [2, 25, 50, 75, 98])
    return {"luma": [round(float(v)) for v in p], "croma": round(float(c.mean()), 1), "croma90": round(float(np.percentile(c, 90))),
            "vivo": round(float((c > 110).mean()) * 100, 1), "oscuro": round(float((y < 40).mean()) * 100, 1), "borde": round(float(g), 2)}


def celdas(a, n=10):
    h, w = a.shape[0] // n, a.shape[1] // n
    return a[:h * n, :w * n].reshape(h, n, w, n, 3).mean((1, 3))


box = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
a, b = carga(sys.argv[1], box), carga(sys.argv[2], box)
fa, fb = fila(a), fila(b)
for nombre, f in (("nuestro", fa), ("referencia", fb)):
    print(f"{nombre:10s} luma {f['luma']}  croma {f['croma']} p90 {f['croma90']}  vivo {f['vivo']} %  oscuro {f['oscuro']} %  borde {f['borde']}")
d = np.abs(celdas(a) - celdas(b))
print(f"diferencia  celdas {d.mean():.1f} (peor {d.mean(2).max():.0f})  filas {np.abs(a.mean(1) - b.mean(1)).mean():.1f}"
      f"  columnas {np.abs(a.mean(0) - b.mean(0)).mean():.1f}  borde {fa['borde'] / max(fb['borde'], 1e-6):.2f}x"
      f"  croma {fa['croma'] / max(fb['croma'], 1e-6):.2f}x")
