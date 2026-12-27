"""Los arcos del portal de la Basílica de Zapopan, corregidos en la malla publicada sin volver a hornear: python3 basilica_arcos.py. Pasarlo otra vez no cambia nada.
1. La moldura de cada arco terminaba en diagonal, 4 cm arriba de la repisa a medio pilar, y por la cuña se veía el muro de atrás, horneado en negro: la punta baja a asentarse en la repisa.
2. La repisa son tres cajas con el frente en el mismo plano; la de en medio se metía 8 cm en las de los lados y su costado, negro, se asomaba como una raya: ahora termina justo donde empiezan ellas, y el frente de las de los lados, negro donde se encimaban, toma la textura limpia del de en medio.
3. El piso de losa del portal norte quedaba entre 12 y 40 cm debajo del terreno, que ahí sube hacia el norte, y en su lugar se veía pasto: sube tres centímetros arriba de él, con su escalón al frente, como en la foto («Basilica of Our Lady of Zapopan 2», de Wikimedia Commons).
basilica.py ya hace las tres cosas, para la próxima vez que se hornee."""
import gzip, hashlib, json, struct
from pathlib import Path
import numpy as np
from tapas_negras import imagen
W = Path(__file__).resolve().parents[3] / 'web/hitos'; TIPOS = ('<i2',) * 3 + ('<u2',) * 2 + ('<i2',) * 2 + ('u1',); A = np.radians(80.3); PISO = .3; X = [s * (16.4 + 4 * k) for s in (-1, 1) for k in range(9)]; C = [s * (14.4 + 4 * k) for s in (-1, 1) for k in range(9)]

def arregla(f):
    b = gzip.decompress(f.read_bytes()); nv, ni = struct.unpack_from('<II', b); o = 8; Q = []
    for t in TIPOS + ('<i4',): a = np.frombuffer(b, t, ni if t == '<i4' else nv, o); o += a.nbytes; Q.append(np.cumsum(a.astype(np.int64)).astype(t))
    assert o == len(b); I = Q[8].reshape(-1, 3); P = np.stack(Q[:3], 1) * .01; x, y, z = P[:, 0] * np.cos(A) + P[:, 1] * np.sin(A), -P[:, 0] * np.sin(A) + P[:, 1] * np.cos(A), P[:, 2] + PISO; cerca = lambda v, *q: np.min([np.abs(v - c) for c in q], axis=0) < .0125
    puntas, repisas, lims, N = [], [], [], []; tex = [imagen(W / f'basilica-{k}2.webp').astype(float).mean(2) for k in 'dn']
    for c in C:
        for d in (-2, 2):
            k = cerca(x, c + d) & cerca(y, 0, -.04) & (z > 3.2125) & (z < 3.25); puntas.append(int(k.sum())); Q[2][k] = round((3.2 - PISO) * 100)
    for c in X:
        s = x - c; de = cerca(np.abs(s), .4) & cerca(y, 0, -.07) & cerca(z, 2.98, 3.2); T = I[de[I].all(1)]; repisas.append(len(T))
        if not len(T): continue
        F = np.unique(T[(y[T] < -.035).all(1)]); G = {i: np.linalg.lstsq(np.c_[s[F], z[F], np.ones(len(F))], Q[i][F].astype(float), rcond=None)[0] for i in range(3, 7)}   # dónde cae en la textura cada punto del frente
        en = lambda i, a, b: G[i][0] * a + G[i][1] * b + G[i][2]; luz = lambda a: min(min(A2[int(en(4, a, b) / 65535 * len(A2)), int(en(3, a, b) / 65535 * len(A2))] / max(1, A2[int(en(4, np.sign(a) * .16, b) / 65535 * len(A2)), int(en(3, np.sign(a) * .16, b) / 65535 * len(A2))]) for b in (3.04, 3.09, 3.14)) for A2 in tex)
        for g in (-1, 1):
            m = np.unique(I[(cerca(s, g * .32, g * .44) & cerca(y, -.07) & cerca(z, 2.98, 3.2))[I].all(1)]); assert len(m) == 4, (c, g, len(m)); lim = next((q for q in (.32, .3, .28, .26, .24, .22, .2) if min(luz(g * q), luz(g * (q + .05))) > .8), .2); lims.append(lim); nuevo = {}
            for v in np.unique(T):
                if s[v] * g < 0: continue
                k = m[cerca(s[m], g * .32) & (np.abs(z[m] - z[v]) < .02)][0]; ps = [int(q[k]) for q in Q[:3]]; w = [u for t in T if v in t for u in t if s[u] * g < 0 and abs(y[u] - y[v]) < .02 and abs(z[u] - z[v]) < .02 and u != v]
                if y[v] > -.035: ps[:2] = [round(ps[0] - .07 * np.sin(A) * 100), round(ps[1] + .07 * np.cos(A) * 100)]
                nuevo[v] = ps, {i: float(Q[i][v]) + (float(Q[i][w[0]]) - float(Q[i][v])) * (.4 - (lim if v in F else .32)) / .8 for i in range(3, 7)} if w else {}
            for v in m: nuevo[v] = [int(q[v]) for q in Q[:3]], {i: en(i, g * (lim - (abs(s[v]) - .32)), z[v]) for i in (3, 4)}   # la esquina toma, en espejo, lo que le sigue en el frente: la suya salió negra donde se encimaban
            for v, (ps, k) in nuevo.items(): N.append((v, ps, k))
    for v, ps, k in N:
        for i in range(3): Q[i][v] = ps[i]
        for i, q in k.items(): Q[i][v] = round(q)
    firme = lambda v: .4896 + .0077433 * (v - 12.4); losa = np.where(cerca(x, 12.4, 49.1) & cerca(y, 0, 4.6) & cerca(z, .34))[0]; assert len(losa) in (0, 4), len(losa)
    if len(losa):
        for v in losa: Q[2][v] = round((firme(x[v]) - PISO) * 100)
        G = {i: np.linalg.lstsq(np.c_[x[losa], y[losa], np.ones(4)], Q[i][losa].astype(float), rcond=None)[0] for i in range(3, 7)}; M = [[] for _ in range(8)]   # el escalón toma la textura de la losa que tiene junto
        for c in C[9:]:
            for a, e in ((c - 1.62, 0), (c + 1.62, 0), (c + 1.62, 1), (c - 1.62, 1)):
                q = firme(a) if e else PISO; M[0].append(round(a * np.cos(A) * 100)); M[1].append(round(a * np.sin(A) * 100)); M[2].append(round((q - PISO) * 100)); [M[i].append(round(float(G[i] @ (a, firme(a) - q, 1)))) for i in range(3, 7)]; M[7].append(Q[7][losa[0]])
        n = np.arange(9)[:, None] * 4 + nv; Q = [np.r_[q, np.array(m, q.dtype)] for q, m in zip(Q, M)] + [np.r_[Q[8], np.hstack([n, n + 1, n + 2, n, n + 2, n + 3]).ravel().astype('<i4')]]; nv += 36; ni += 54
    d = lambda c, t: np.diff(c.astype(np.int64), prepend=0).astype(t).tobytes(); print(' ', f.name, len(losa), 'esquinas del piso norte;', len(puntas), 'puntas de arco,', [puntas.count(k) for k in (0, 4, 8)], 'con 0, 4 y 8 vértices;', len(repisas), 'repisas,', [repisas.count(k) for k in (0, 12)], 'con 0 y 12 triángulos; la textura limpia llega a', sorted(set(lims)))
    f.write_bytes(gzip.compress(struct.pack('<II', nv, ni) + b''.join(d(c, t) for c, t in zip(Q, TIPOS + ('<i4',))), 9, mtime=0)); return nv, ni

j = json.load(open(W / 'hitos.json')); j['hitos']['basilica']['v'], j['hitos']['basilica']['i'] = arregla(W / 'basilica.gz')
j['version'] = hashlib.sha1(b''.join(f.read_bytes() for f in sorted(W.iterdir()) if f.name != 'hitos.json')).hexdigest()[:8]; json.dump(j, open(W / 'hitos.json', 'w'), separators=(',', ':'))
