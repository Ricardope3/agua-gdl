"""Lee los edificios y árboles que el visor dibuja (web/ciudad) cerca de un punto, para que den sombra en los suelos pintados."""
import gzip
from math import pi, floor
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[3] / 'web/ciudad'
def cerca(x0, y0, x1, y1):
    """cajas [(x, y, largo, ancho, ángulo, alto)], contornos [([(x, y)...], alto)] y árboles [(x, y, alto)] dentro del recuadro, en metros del visor."""
    cajas, cont, arb = [], [], []; si = lambda x, y: x0 < x < x1 and y0 < y < y1
    for j in range(floor((16500 - y1) / 2000), floor((16500 - y0) / 2000) + 1):
        for i in range(floor((x0 + 27000) / 2000), floor((x1 + 27000) / 2000) + 1):
            f = W / f'e{i}-{j}.gz'
            if not f.exists(): continue
            b = gzip.decompress(f.read_bytes()); X, Y = -27000 + 2000 * i, 16500 - 2000 * j; nc, npo, nv, na = np.frombuffer(b, '<u4', 4); o = 16
            def t(tipo, n): nonlocal o; r = np.frombuffer(b, tipo, int(n), o); o += r.nbytes; return r
            cx, cy, l, w = (t('<u2', nc).astype(float) for _ in range(4)); an, h, _ = (t('u1', nc).astype(float) for _ in range(3)); o += o & 1
            for k in range(int(nc)):
                x, y = X + cx[k] / 32, Y - cy[k] / 32
                if si(x, y): cajas.append((x, y, l[k] / 10, w[k] / 10, an[k] * pi / 256, h[k] ** 2 / 256))
            if npo:
                pn = t('<u2', npo); ph = t('u1', npo).astype(float); t('u1', npo); xy = t('<i2', 2 * nv).reshape(-1, 2).astype(float); s = 0
                for e in range(int(npo)):
                    p = xy[s:s + pn[e]]; s += int(pn[e]); q = [(X + 1000 + a / 16, Y - 1000 - c / 16) for a, c in p]
                    if si(*np.mean(q, 0)): cont.append((q, ph[e] ** 2 / 256))
            if na:
                a = t('u1', 3 * na).reshape(-1, 3).astype(int); x = X + a[:, 0] * 10 + ((a[:, 2] & 3) + .5) * 2.5; y = Y - (a[:, 1] * 10 + ((a[:, 2] >> 2 & 3) + .5) * 2.5); arb += [(p, q, r) for p, q, r in zip(x, y, 5 + (a[:, 2] >> 4) * 2.) if si(p, q)]
    return cajas, cont, arb
if __name__ == '__main__':
    from sitios import PARCHES
    for n, (x, y, l, w, g) in PARCHES.items(): r = max(l, w) / 2; print(n, *map(len, cerca(x - r, y - r, x + r, y + r)))
