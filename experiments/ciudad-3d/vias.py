"""Lo que las avenidas le quitan a la ciudad, para losas.c: el asfalto donde no va un árbol y las casas que tapan una avenida.  python3 vias.py CARPETA
Lee web/capas-3d/calles.gz (vida.py) y CARPETA/edificios.bin (formas.py). Escribe CARPETA/vias.txt y CARPETA/encima.txt. Unos 10 s.
Las que tapan 40 m o más de avenida son casi todas estaciones del tren ligero: OpenStreetMap las dibuja como edificio, y las de las líneas 1, 2 y 3 en el centro van bajo tierra."""
import gzip, struct, sys
from pathlib import Path
import numpy as np
T, OX, OY = Path(sys.argv[1]).expanduser(), 672000, 2286500
b = gzip.open(Path(__file__).resolve().parents[2] / 'web/capas-3d/calles.gz').read(); o = 0
def r():
    global o; n, m = 0, 1
    while True:
        c = b[o]; o += 1; n += (c & 127) * m; m *= 128
        if c < 128: return n
zz = lambda n: -(n + 1) // 2 if n & 1 else n // 2
def camino(mas):
    n = r(); p, e = [], []; x = y = 0
    for _ in range(n): x += zz(r()); y += zz(r()); p.append((x / 10, y / 10)); mas and e.append(r() / 10)
    return np.array(p), e
MEDIO = {7: 3.6, 8: 5.25, 9: 5.4, 10: 5.55, 11: 5.7}; G = 20; Q, sal = [], []
for _ in range(r()):
    k, f, *_ = [r() for _ in range(6)]; p, h = camino(f & 2)
    for _ in range(r()): r()
    for j in range(len(p) - 1):
        if h and max(h[j], h[j + 1]) > .5: continue
        a, d = p[j], p[j + 1] - p[j]; n = max(1, int(np.hypot(*d) / 3)); Q.append(a + d * (np.arange(n) / n)[:, None]); sal.append((1, *a, *p[j + 1], MEDIO[k] + .6))
for _ in range(r()):
    t = r(); p, e = camino(1)
    if t < 4: sal += [(0, *p[j], *p[j + 1], (e[j] + e[j + 1]) / 2) for j in range(len(p) - 1)]
(T / 'vias.txt').write_text(''.join(f'{t} {x + OX:.1f} {y + OY:.1f} {u + OX:.1f} {v + OY:.1f} {w:.2f}\n' for t, x, y, u, v, w in sal))
Q = np.concatenate(Q); casilla = lambda x, y: (int(x // G) + 5000) * 10000 + int(y // G) + 5000
key = (np.floor(Q[:, 0] / G).astype(int) + 5000) * 10000 + np.floor(Q[:, 1] / G).astype(int) + 5000; od = np.argsort(key); key, Q = key[od], Q[od]; hay = set(key.tolist()); ALREDEDOR = [u * 10000 + v for u in range(-2, 3) for v in range(-2, 3)]
d = (T / 'edificios.bin').read_bytes(); i = 0; tapan = []
while i < len(d):
    _, s, n = struct.unpack_from('<fII', d, i); i += 12; x, y = struct.unpack_from('<2d', d, i); c = casilla(x - OX, y - OY)
    if n > 200 or any(c + u in hay for u in ALREDEDOR):
        p = np.frombuffer(d, '<f8', 2 * n, i).reshape(-1, 2) - (OX, OY); (x0, y0), (x1, y1) = p.min(0), p.max(0)
        q = Q[np.concatenate([np.arange(np.searchsorted(key, a), np.searchsorted(key, a + int(y1 // G) - int(y0 // G), 'right')) for a in range(casilla(x0, y0), casilla(x1, y0) + 1, 10000)])]; den = np.zeros(len(q), bool)
        for A, B in zip(p, p[1:]):
            if len(q) and A[1] != B[1]: den ^= ((A[1] > q[:, 1]) != (B[1] > q[:, 1])) & (q[:, 0] < A[0] + (q[:, 1] - A[1]) / (B[1] - A[1]) * (B[0] - A[0]))
        if den.sum() * 3 >= 40: tapan.append((s, x, y))
    i += 16 * n
(T / 'encima.txt').write_text(''.join(f'{s} {x:.2f} {y:.2f}\n' for s, x, y in tapan)); print(len(sal), 'tramos de vía;', len(tapan), 'edificios que tapan una avenida')
