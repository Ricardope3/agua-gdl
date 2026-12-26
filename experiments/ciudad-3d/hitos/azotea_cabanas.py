"""Tres negros en la azotea del Cabañas, corregidos en la malla publicada sin volver a hornear.
  python3 azotea_cabanas.py      (sin Blender) corrige web/hitos/cabanas.gz y cabanas-m.gz y pone la versión nueva en hitos.json; pasarlo otra vez no cambia nada
Las tapas de los pretiles bajos: kit.barrido las cierra mirando hacia adentro del muro, al hornear no les llegó luz y se veían como muescas. Cada una toma ahora el pedazo de textura del costado de pretil más cercano que mira hacia su mismo lado.
Las rayas entre los rectángulos del techo: estaban a tres alturas, con 2 y 4 cm sin cerrar entre uno y otro. Quedan a la misma.
Los dos huecos a los lados de la portada de la capilla: su losa está un metro arriba del techo, no tenía costados y le faltaban 20 cm para llegar a la capilla. Se alarga y se le ponen, con la textura del mismo modo que las tapas.
cabanas.py ya modela las tres cosas bien, para la próxima vez que se hornee; una malla hecha así ya no necesita esto."""
import gzip, hashlib, json, struct
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[3] / 'web/hitos'; ABAJO, ARRIBA, ANCHO, TECHO, G = 7.07, 7.59, .36, 7.17, np.radians(1.85)   # TE - .1, TE + .42, el grueso, TE y GIRO, los de cabanas.py
LOSA = [((44., -6.76), (47., -6.76)), ((47., 5.44), (44., 5.44))]; TIPOS = ('<i2',) * 3 + ('<u2',) * 2 + ('<i2',) * 2 + ('u1',)

def corrige(f):
    b = gzip.decompress(f.read_bytes()); nv, ni = struct.unpack_from('<II', b); o = 8; C = []
    for t in TIPOS + ('<i4',): a = np.frombuffer(b, t, ni if t == '<i4' else nv, o); o += a.nbytes; C.append(np.cumsum(a.astype(np.int64)).astype(t))
    assert o == len(b); I = C.pop().reshape(-1, 3); P = np.stack(C[:3], 1) * .01; U = np.stack(C[3:5], 1); N = U.copy(); veces = np.bincount(I.ravel(), minlength=nv); tapas, lados, puestos = [], [], 0
    n3 = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); T = P[I]; z0, z1 = T[..., 2].min(1), T[..., 2].max(1); techo = np.unique(I[(n3[:, 2] > .99 * np.linalg.norm(n3, axis=1) + 1e-9) & (n3[:, 2] > .3) & (z0 > TECHO - .02) & (z1 < TECHO + .05)])
    subidas = int((C[2][techo] != 717).sum()); C[2] = C[2].copy(); C[2][techo] = 717
    for i in range(len(I) - 1):
        V = np.union1d(I[i], I[i + 1])
        if len(V) != 4: continue
        p = P[V]; n = n3[i, :2]; l = np.hypot(*np.ptp(p[:, :2], axis=0)); q = p[:, 2].min(), p[:, 2].max()
        if abs(q[0] - TECHO + .1) < .02 and abs(q[1] - 8.2) < .02 and abs(l - 3) < .02: puestos += 1
        if abs(q[0] - ABAJO) > .02 or abs(q[1] - ARRIBA) > .02 or np.hypot(*n) < 1e-3 or l < .3: continue
        if abs(l - ANCHO) > .03: lados.append((V, n / np.hypot(*n), l))
        elif veces[V].sum() == 6: tapas.append((V, -n / np.hypot(*n)))   # suelta: dos triángulos que nada más usan esos cuatro vértices. Hacia dónde mira vista desde afuera
    lados = [q for q in lados if q[2] > 4]
    def viste(p, n, media):   # las coordenadas de textura de un cuadro vertical, del costado más cercano que mira igual
        c = p[:, :2].mean(0); mejor = None
        for L, m, _ in lados:
            if m @ n < .97: continue
            d = np.array([-m[1], m[0]]); s = P[L, :2] @ d; t = np.clip(c @ d, s.min() + media, s.max() - media); x = P[L, :2].mean(0); x = x + d * (t - x @ d); q = np.hypot(*(x - c))
            if mejor is None or q < mejor[0]: mejor = q, L, d, t
        _, L, d, t = mejor; M, *_ = np.linalg.lstsq(np.c_[P[L, :2] @ d, P[L, 2], np.ones(4)], U[L].astype(float), rcond=None); z = p[:, 2]
        return np.round(np.c_[(p[:, :2] - c) @ d + t, ABAJO + (z - z.min()) * (ARRIBA - ABAJO) / np.ptp(z), np.ones(4)] @ M)
    for V, n in tapas: N[V] = viste(P[V], n, .4)
    C[3], C[4] = N[:, 0], N[:, 1]; F = []
    if not puestos:
        for a, b in LOSA:
            g = lambda q: (q[0] * np.cos(G) - q[1] * np.sin(G), q[0] * np.sin(G) + q[1] * np.cos(G)); a, b = g(a), g(b); l = np.hypot(b[0] - a[0], b[1] - a[1]); p = np.array([(*a, TECHO - .1), (*b, TECHO - .1), (*b, 8.2), (*a, 8.2)]); u = viste(p, np.array([(b[1] - a[1]) / l, (a[0] - b[0]) / l]), 1.8); k = len(C[0])
            F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; X = [*np.round(p * 100).T, *u.T, np.zeros(4), np.zeros(4), np.zeros(4)]; C = [np.r_[c, np.asarray(x).astype(c.dtype)] for c, x in zip(C, X)]
        x = P[:, 0] * np.cos(G) + P[:, 1] * np.sin(G); y = P[:, 1] * np.cos(G) - P[:, 0] * np.sin(G); k = np.where((np.abs(x - 46.8) < .02) & (np.abs(np.abs(y + .66) - 6.1) < .02) & (np.abs(P[:, 2] - 8.2) < .006))[0]; assert len(k) == 2, k
        C[0][k] += 20; C[1][k] += 1   # 20 cm al oriente, con el giro
        I = np.r_[np.array(F, I.dtype), I]   # al principio de la lista, para que también se dibujen de lejos
    d = lambda c, t: np.diff(c.astype(np.int64), prepend=0).astype(t).tobytes()
    f.write_bytes(gzip.compress(struct.pack('<II', len(C[0]), I.size) + b''.join(d(c, t) for c, t in zip(C, TIPOS)) + d(I.ravel(), '<i4'), 9, mtime=0))
    print(f.name, len(tapas), 'tapas,', len(lados), 'costados,', len(techo), 'vértices de techo,', subidas, 'bajados,', len(F) // 2, 'costados de losa nuevos'); assert len(tapas) == 64 and len(techo) > 400 and puestos in (0, 2); return len(C[0]), int(I.size), 3 * len(F)

m = corrige(W / 'cabanas-m.gz')[2]; v, i, _ = corrige(W / 'cabanas.gz'); j = json.load(open(W / 'hitos.json')); h = j['hitos']['cabanas']; h['v'], h['i'] = v, i; h['cortesm'] = [q + m for q in h['cortesm']]
j['version'] = hashlib.sha1(b''.join(f.read_bytes() for f in sorted(W.iterdir()) if f.name != 'hitos.json')).hexdigest()[:8]; json.dump(j, open(W / 'hitos.json', 'w'), separators=(',', ':'))
