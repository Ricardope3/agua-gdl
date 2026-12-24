"""Caras encimadas (el mismo plano, mirando al mismo lado) en un modelo ya empacado: el horno las deja negras y en la página parpadean.
python3 casona_dobles.py [ARCHIVO.gz …]   sin archivos revisa las casonas y el palacio; sale con error si alguno junta más de 60 m². Mide sobre rejilla de 6 cm o más: es aproximado"""
import gzip, json, struct, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

def lee(ruta):
    b = gzip.open(ruta).read(); n = struct.unpack('<I', b[:4])[0]; cab = json.loads(b[4:4 + n]); nv, ni = cab['nv'], cab['ni']; o = 4 + n; col = []
    for t in (2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1):   # x y z, x y del dibujo, x y del atlas, normal, color, ventana y luz
        if t == 2: d = np.frombuffer(b, np.uint8, 2 * nv, o); z = d[:nv].astype(np.int64) | d[nv:].astype(np.int64) << 8; v = (np.cumsum((z >> 1) ^ -(z & 1)) + 32768) % 65536 - 32768
        else: v = np.cumsum(np.frombuffer(b, np.uint8, nv, o).astype(np.int64)) % 256
        o += t * nv; col.append(v)
    d = np.frombuffer(b, np.uint8, 3 * ni, o).astype(np.int64); z = d[:ni] | d[ni:2 * ni] << 8 | d[2 * ni:] << 16; return cab, col, np.cumsum((z >> 1) ^ -(z & 1)).reshape(-1, 3)

def dobles(ruta, minimo=.25):
    cab, col, T = lee(ruta); P = np.stack(col[:3], 1) / 256; q = P[T[:cab['cortes'][2] // 3]]; N = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); L = np.linalg.norm(N, axis=1); k = L > .12; q, n = q[k], N[k] / L[k, None]
    grupos = defaultdict(list); sale = []
    for i, c in enumerate(np.column_stack([np.round(n * 50), np.round((n * q[:, 0]).sum(1) / .012)]).astype(int).tolist()): grupos[tuple(c)].append(i)
    for c, g in grupos.items():
        if len(g) < 2: continue
        m = np.array(c[:3]) / 50; e = int(np.argmax(np.abs(m))); ej = [j for j in range(3) if j != e]; Q = q[g][:, :, ej]; lo, hi = Q.min((0, 1)), Q.max((0, 1)); paso = max(.06, float((hi - lo).max()) / 900); R = np.zeros(np.ceil((hi - lo) / paso).astype(int) + 1, np.uint8)
        for a, b, d in Q:
            u, v = np.floor((np.minimum(np.minimum(a, b), d) - lo) / paso).astype(int), np.ceil((np.maximum(np.maximum(a, b), d) - lo) / paso).astype(int) + 1; det = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
            if abs(det) < 1e-9: continue
            X, Y = np.meshgrid((np.arange(u[0], v[0]) + .5) * paso + lo[0] - a[0], (np.arange(u[1], v[1]) + .5) * paso + lo[1] - a[1], indexing='ij'); w1 = (X * (d[1] - a[1]) - Y * (d[0] - a[0])) / det; w2 = ((b[0] - a[0]) * Y - (b[1] - a[1]) * X) / det
            r = R[u[0]:v[0], u[1]:v[1]]; r += ((w1 > .001) & (w2 > .001) & (w1 + w2 < .999))[:r.shape[0], :r.shape[1]].astype(np.uint8)
        area = float((R > 1).sum()) * paso * paso / abs(m[e])
        if area > minimo: i, j = np.where(R > 1); sale.append((round(area, 1), [round(float(x), 2) for x in m], *(f"{'xyz'[ej[s]]} {lo[s] + w.min() * paso:.1f} a {lo[s] + w.max() * paso:.1f}" for s, w in ((0, i), (1, j))), f"{'xyz'[e]} {np.sign(m[e]) * c[3] * .012:.2f}" if abs(m[e]) > .99 else 'inclinado'))
    return sorted(sale, reverse=True)

if __name__ == '__main__':
    W = Path(__file__).resolve().parents[3] / 'web/capas-3d'; mal = 0
    for f in sys.argv[1:] or [W / 'casonas/neocolonial.gz', W / 'casonas/francesa.gz', W / 'centro/palacio.gz']:
        d = dobles(f); total = sum(x[0] for x in d); mal += total > 60; print(Path(f).stem, len(d), 'planos,', round(total, 1), 'm²'); [print('  ', *x) for x in d[:8]]
    sys.exit(1 if mal else 0)
