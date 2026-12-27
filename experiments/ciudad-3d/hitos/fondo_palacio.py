"""La cornisa y el zócalo del Palacio de Gobierno, que se cortaban a ras en las dos esquinas de atrás, dan la vuelta por la calle Maestranza; en la malla publicada, sin volver a hornear.
  python3 fondo_palacio.py      (sin Blender) corrige web/capas-3d/centro/palacio.gz; pasarlo otra vez no cambia nada
Que el zócalo da la vuelta se ve en «Centro histórico de Guadalajara (Jalisco).jpg», de Juan Carlos Fonseca Mata (Wikimedia Commons, CC BY-SA 4.0): Maestranza con Pedro Moreno. La cornisa no sale en la foto: se supone que sigue igual, como en las esquinas del frente.
La foto enseña también una columna en la esquina, ventanas y balcones; el muro de atrás sigue liso hasta que se vuelva a hornear. Las molduras nuevas toman la luz de las del costado de Pedro Moreno.
centro_palacio.py ya las lleva alrededor."""
import gzip, json, struct
from pathlib import Path
import numpy as np
F = Path(__file__).resolve().parents[3] / 'web/capas-3d/centro/palacio.gz'; LAD, Y0, FON, ZC = 36.1, 3.4, 71., 13.87   # los de centro_palacio.py
PER = [((0, -.92), (.07, -.92), (.07, -.78), (.14, -.72), (.14, -.64), (.40, -.52), (.44, -.36), (.60, -.26), (.66, -.12), (.66, 0), (-.34, .04), (-.34, -.57)), ((.26, -1.4), (.26, .74), (.33, .80), (.36, .92), (.33, 1.03), (.20, 1.10), (0, 1.14))]
b = gzip.decompress(F.read_bytes()); n = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + n]); nv, ni = j['nv'], j['ni']; o = 4 + n; C = []
def lee(m, k):
    global o
    z = sum(np.frombuffer(b, 'u1', m, o + m * i).astype(np.int64) << 8 * i for i in range(k)); o += m * k; return np.cumsum((z >> 1) ^ -(z & 1))
for t in ('i2',) * 5 + ('u2',) * 2: v = lee(nv, 2).astype(t); C.append(v.astype(np.int64))
for t in ('i1',) * 2 + ('u1',) * 3: C.append(np.cumsum(np.frombuffer(b, t, nv, o).astype(np.int64)).astype(t).astype(np.int64)); o += nv
I = lee(ni, 3).reshape(-1, 3); assert o == len(b) and I.max() == nv - 1
P = np.stack(C[:3], 1) / 256; r = np.abs(P[:, 0]) - LAD; punta = np.abs(P[:, 1] - FON) < .01; base = np.abs(P[:, 1] - Y0) < .01; en = np.zeros(nv, bool)
for q, z in zip(PER, (ZC, 0)):
    for a, c in q: en |= (np.abs(r - a) < .006) & (np.abs(P[:, 2] - z - c) < .006)
T = I[:j['cortes'][0] // 3]; largo = np.ptp(P[T][..., 1], axis=1) > 60; mol = T[largo & en[T].all(1) & (punta | base)[T].all(1)]; der = mol[P[mol][..., 0].min(1) > 0]; izq = mol[P[mol][..., 0].max(1) < 0]
if len(mol) < 8: print('ya da la vuelta'); raise SystemExit   # quedan las caras que tocan el muro, que no se mueven
assert len(der) == len(izq) == 2 * (11 + 6), (len(der), len(izq))
nuevo = [c.copy() for c in C]; V = np.unique(der); L = FON - Y0; q0 = {}
def a_lo_largo(v):   # cuánto cambian las coordenadas del dibujo por metro, de la cara a la que pertenece
    t = mol[(mol == v).any(1)][0]; w = t[np.argmax(np.abs(P[t, 1] - P[v, 1]))]; return [(C[i][w] - C[i][v]) / (P[w, 1] - P[v, 1]) for i in (3, 4)]
D = {v: a_lo_largo(v) for v in np.unique(mol)}
octa = lambda n: (lambda q: np.where(n[:, 2:] < 0, (1 - np.abs(q[:, ::-1])) * np.where(q >= 0, 1, -1), q))(n[:, :2] / np.abs(n).sum(1, keepdims=True))
e = np.stack(C[7:9], 1)[V] / 127; z = 1 - np.abs(e).sum(1); e = np.where(z[:, None] < 0, (1 - np.abs(e[:, ::-1])) * np.where(e >= 0, 1, -1), e); N = octa(np.c_[-e[:, 1], e[:, 0], z]); fin = punta[V]; R = r[V]   # la misma cara, un cuarto de vuelta después
x = np.where(fin, -LAD - R, LAD + R); avanza = np.where(fin, 2 * LAD + R - L, -R); atras = [np.round(x * 256), np.round((FON + R) * 256), C[2][V], *(C[i][V] + np.round([D[v][i - 3] * a for v, a in zip(V, avanza)]) for i in (3, 4)), C[5][V], C[6][V], *np.round(N * 127).T, *(C[i][V] for i in (9, 10, 11))]
for v in np.unique(mol):   # y los costados salen hasta el inglete
    if punta[v]:
        nuevo[1][v] = round((FON + r[v]) * 256)
        for i in (3, 4): nuevo[i][v] += round(D[v][i - 3] * r[v])
C = [np.r_[c, a.astype(np.int64)] for c, a in zip(nuevo, atras)]; k = {v: nv + i for i, v in enumerate(V)}; F2 = np.array([[k[v] for v in t] for t in der]); c = j['cortes'][0] // 3; I = np.r_[I[:c], F2, I[c:]]
assert max(np.abs(c).max() for c in C[:5]) < 32768; j['nv'], j['ni'], j['cortes'] = len(C[0]), I.size, [q + F2.size for q in j['cortes']]; j['caja'][4] = round(float(C[1].max() / 256), 2)
def planos(d, t, k): z = ((d << 1) ^ (d >> (8 * t.itemsize - 1))).astype(f'<u{t.itemsize}').view('u1').reshape(len(d), -1); return b''.join(z[:, i].tobytes() for i in range(k))
s = b''.join(planos(np.diff(c, prepend=0).astype('<i2'), np.dtype('<i2'), 2) if i < 7 else np.diff(c, prepend=0).astype('u1').tobytes() for i, c in enumerate(C)) + planos(np.diff(I.ravel(), prepend=0).astype('<i4'), np.dtype('<i4'), 3)
h = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); h += b' ' * (-len(h) % 4); F.write_bytes(gzip.compress(struct.pack('<I', len(h)) + h + s, 9, mtime=0)); print(len(F2), 'triángulos nuevos;', len(V), 'vértices')
