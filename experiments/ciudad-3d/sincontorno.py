"""Los edificios que Google ve (alturas de junio de 2023) y de los que ningún mapa abierto trae el contorno: naves enteras y manzanas de casas.
Uso: python3 sincontorno.py TRABAJO MAPA [x0 y0 x1 y1]   (las cuatro, en metros del visor, para probar un pedazo; sin ellas, toda la ciudad)
Lee las alturas (alt25.u16), lo que ya tiene contorno (suelo.u8, edificios.bin), las calles (trazos.bin, calles.parquet), las plazas (uso.parquet) y lo que va aparte (quita.txt, pon.txt, libres.txt); escribe TRABAJO/sincontorno.bin, con la misma forma que edificios.bin.
Cada mancha se gira al rumbo de su cuadra y ahí se corta en rectángulos que no se enciman: un techo parejo queda de una pieza; lo demás se parte en lotes de 7 a 12 m de frente, cada uno con la altura de en medio de sus celdas."""
import json, struct, sys, zlib
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
T, M = Path(sys.argv[1]), Path(sys.argv[2]); OX, OY, X0, Y1, C, W, H = 672000, 2286500, 645000, 2303000, 2.5, 19600, 19200
MEDIO = np.array([1.1, .9, 1.2, 2.5, 1.8, 2, 4.4, 3.6, 5.25, 5.4, 5.55, 5.7, 3.5, 5.]); MIN = 24   # medio arroyo por clase; la mancha más chica, en celdas (150 m²)
ORILLA = np.array([0, 0, 0, 1, 1, 2, 2.5, 3, 3, 3, 3, 3, 2., 3.])   # lo que se deja libre del arroyo a la fachada
TRES = np.ones((3, 3), bool)

def indice():
    """Por contorno de edificios.bin: dónde empiezan sus puntos, cuántos son y su recuadro."""
    b = np.memmap(T / 'edificios.bin', np.uint8, 'r'); u, f, o, of, nn = memoryview(b), struct.Struct('<fII').unpack_from, 0, [], []
    while o < len(b): n = f(u, o)[2]; of.append(o + 12); nn.append(n); o += 12 + 16 * n
    of, nn = np.array(of, np.int64), np.array(nn, np.int32); q = np.zeros((len(of), 4))
    for a in range(0, len(of), 20000):
        s, k = of[a:a + 20000], nn[a:a + 20000]; t = np.cumsum(16 * k); p = np.frombuffer(b[s[0] - 12:s[-1] + 16 * k[-1]].tobytes(), np.uint8)[np.repeat(s - s[0] + 12 - np.concatenate([[0], t[:-1]]), 16 * k) + np.arange(t[-1])].view('<f8').reshape(-1, 2); i = np.concatenate([[0], np.cumsum(k)[:-1]])
        q[a:a + 20000] = np.concatenate([np.minimum.reduceat(p, i), np.maximum.reduceat(p, i)], 1)
    np.savez(T / 'indice-edificios.npz', of=of, n=nn, q=q)

def mapas():
    global alt, sue, eof, en, eq, eb, sg, scl, fuera
    alt = np.memmap(M / 'ciudad/alt25.u16', np.uint16, 'r', shape=(H, W)); sue = np.memmap(M / 'ciudad/suelo.u8', np.uint8, 'r', shape=(H, W))
    d = np.load(T / 'indice-edificios.npz'); eof, en, eq = d['of'], d['n'], d['q']; eb = np.memmap(T / 'edificios.bin', np.uint8, 'r')
    b = (T / 'trazos.bin').read_bytes(); o, s, c = 0, [], []
    while o < len(b):
        cl, n, bajo = struct.unpack_from('<iii', b, o); p = np.frombuffer(b, '<f8', 2 * n, o + 12).reshape(-1, 2); o += 12 + 16 * n
        if not bajo and n > 1: s.append(np.concatenate([p[:-1], p[1:]], 1)); c.append(np.full(n - 1, cl))
    fuera = []
    import duckdb
    from calles import partes, utm
    q = duckdb.connect()
    for k, g in q.execute(f"select class, g from '{M}/ciudad/calles.parquet' where class in ('pedestrian', 'standard_gauge', 'light_rail')").fetchall():
        for p in partes(bytes(g))[1]: p = np.stack(utm(p[:, 1], p[:, 0]), 1) if isinstance(utm(p[:, 1], p[:, 0]), tuple) else utm(p[:, 1], p[:, 0]); s.append(np.concatenate([p[:-1], p[1:]], 1)); c.append(np.full(len(p) - 1, 3 if k == 'pedestrian' else 12))
    for g, in q.execute(f"select g from '{M}/ciudad/uso.parquet' where class in ('plaza', 'pedestrian', 'cemetery', 'swimming_pool')").fetchall():
        t, ps = partes(bytes(g))
        if t == 3:
            for r in ps: p = utm(r[0][:, 1], r[0][:, 0]); fuera.append((np.stack(p, 1) if isinstance(p, tuple) else p, 1.))
    # el tren elevado y sus estaciones; los pedazos de suelo que van pintados a detalle (sitios.py)
    v = json.load(open(Path(__file__).resolve().parents[2] / 'web/capas-3d/tren.json'))
    for l in v['eje']: p = np.array(l, float); k = (p[:-1, 2] > 2) | (p[1:, 2] > 2); s.append(np.concatenate([p[:-1, :2], p[1:, :2]], 1)[k] + [OX, OY, OX, OY]); c.append(np.full(k.sum(), 13))
    def caja(x, y, g, a, b, d, e): g = np.radians(g); return np.array([(x + OX + u * np.cos(g) - w * np.sin(g), y + OY + u * np.sin(g) + w * np.cos(g)) for u, w in ((a, d), (b, d), (b, e), (a, e))])
    for _, x, y, _, g, a, b, d, e in v['estaciones']: fuera.append((caja(x, y, g, a, b, d, e), 3.))
    from hitos.sitios import PARCHES
    for x, y, l, w, g in PARCHES.values(): fuera.append((caja(x, y, g, -l / 2, l / 2, -w / 2, w / 2), 1.))
    sg, scl = np.concatenate(s), np.concatenate(c)
    for f in ('quita.txt', 'pon.txt', 'libres.txt'):
        if not (T / f).exists(): continue
        for l in open(T / f):
            v = l.split()
            if not v: continue
            a = 2 if f == 'pon.txt' else 1; k = int(v[a - 1]); fuera.append((np.array(v[a:a + 2 * k], float).reshape(-1, 2), 1. if f == 'pon.txt' else 3.))

def dentro(p, x, y):
    """¿Qué puntos caen dentro del contorno p?"""
    r = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(p, np.roll(p, -1, 0)):
        if ay != by: k = (ay > y) != (by > y); r ^= k & (x < ax + (y - ay) / (by - ay) * (bx - ax))
    return r
def orilla(s, x, y):
    """Distancia de cada punto a un tramo."""
    a, b = s[2] - s[0], s[3] - s[1]; L = a * a + b * b; k = np.clip(((x - s[0]) * a + (y - s[1]) * b) / L, 0, 1) if L > 0 else 0; return np.hypot(x - s[0] - k * a, y - s[1] - k * b)
def contorno(j): return np.frombuffer(eb[eof[j]:eof[j] + 16 * en[j]].tobytes(), '<f8').reshape(-1, 2)

def rumbo(x, y, cerca, casas):
    """El rumbo de la cuadra: el que más se repite entre las calles y los muros de cerca, contados por lo que miden y lo cerca que quedan. Da el del lado que corre con la calle."""
    k = slice(None, None, max(1, len(x) // 1500)); arb = cKDTree(np.stack([x[k], y[k]], 1)); an, pe, es = [], [], []
    m = [e for e in (np.concatenate([p[:-1], p[1:]], 1) for p in map(contorno, casas)) if len(e)]; m = np.concatenate(m) if m else np.zeros((0, 4)); m = m[np.hypot(m[:, 2] - m[:, 0], m[:, 3] - m[:, 1]) > 4]
    for s, calle, lejos in ((sg[cerca], True, 45), (m, False, 14)):
        if not len(s): continue
        L = np.hypot(s[:, 2] - s[:, 0], s[:, 3] - s[:, 1]); n = np.maximum(1, np.ceil(L / 5)).astype(int); i = np.repeat(np.arange(len(s)), n); t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + .5) / n[i]
        d = arb.query(np.stack([s[i, 0] + t * (s[i, 2] - s[i, 0]), s[i, 1] + t * (s[i, 3] - s[i, 1])], 1), distance_upper_bound=lejos)[0]; q = np.isfinite(d) & (L[i] > 1)
        an.append(np.arctan2(s[:, 3] - s[:, 1], s[:, 2] - s[:, 0])[i][q] % np.pi); pe.append((L[i] / n[i])[q] / (5 + d[q]) ** 2); es.append(np.full(q.sum(), calle))
    if not an or not sum(map(len, an)): return None, None
    a, w, es = map(np.concatenate, (an, pe, es)); b = np.degrees(a) % 90; h = np.zeros(90); np.add.at(h, b.astype(int) % 90, w); h = nd.uniform_filter1d(h, 7, mode='wrap'); p = np.argmax(h) + .5
    e = (b - p + 45) % 90 - 45; q = np.abs(e) < 6; g = np.radians(p + (e[q] * w[q]).sum() / w[q].sum()); r = np.abs((a - g + np.pi / 2) % np.pi - np.pi / 2) < np.radians(20); c = np.abs(np.abs((a - g + np.pi / 2) % np.pi - np.pi / 2) - np.pi / 2) < np.radians(20)
    return g, g if (w * (r & es)).sum() >= (w * (c & es)).sum() else g + np.pi / 2

def rectangulos(m, tope, hondo=0):
    """Parte una mancha (rejilla de 1 m) en pocos rectángulos: cada vez, por el corte recto que menos aire deja."""
    if m.sum() < 60: return []
    def limites(q): k = np.nonzero(q >= np.median(q[q > 0]) * .5)[0]; return k[0], k[-1] + 1
    r0, r1 = limites(m.sum(1)); c0, c1 = limites(m.sum(0)); B = (r1 - r0) * (c1 - c0); lleno = m[r0:r1, c0:c1].mean(); solo = [(r0, r1, c0, c1)] if lleno > .62 else []
    if lleno >= tope or hondo > 4: return solo
    def caja(q):   # área del recuadro de lo que hay antes de cada corte
        n = len(q); y = q.any(1); s = np.zeros(n + 1); lo, hi, k0 = 1e9, -1, -1
        for i in range(n):
            if y[i]: w = np.nonzero(q[i])[0]; lo, hi = min(lo, w[0]), max(hi, w[-1]); k0 = i if k0 < 0 else k0
            s[i + 1] = 0 if k0 < 0 else (i + 1 - k0) * (hi - lo + 1)
        return s
    mejor = (1e18, 0, 0)
    for eje in (0, 1):
        q = m if eje == 0 else m.T; n = len(q); s = caja(q) + caja(q[::-1])[::-1]; s[:8] = 1e18; s[-8:] = 1e18
        if n > 16: i = int(np.argmin(s)); mejor = min(mejor, (s[i], eje, i))
    if mejor[0] > .96 * B: return solo
    _, eje, i = mejor
    if eje == 0: return rectangulos(m[:i], tope, hondo + 1) + [(a + i, b + i, c, d) for a, b, c, d in rectangulos(m[i:], tope, hondo + 1)]
    return rectangulos(m[:, :i], tope, hondo + 1) + [(a, b, c + i, d + i) for a, b, c, d in rectangulos(m[:, i:], tope, hondo + 1)]

def cortes(e, L, lo, hi):
    """Dónde partir L metros en pedazos de lo a hi, cada uno en el escalón de alturas más marcado que le quede cerca."""
    s = [0]
    while L - s[-1] > hi * 1.12:
        a = s[-1]; k0, k1 = a + lo, min(a + hi, L - lo)
        if k1 <= k0: s.append(int(a + (L - a) / 2)); break
        s.append(int(k0 + np.argmax(e[k0:k1 + 1])))
    return s + [L]

def encoge(q, mala, a, b, c, d):
    """Mete los lados que quedaron en el aire (q), en la calle o encima de un vecino (mala)."""
    for _ in range(600):
        if b - a < 4 or d - c < 4: return None
        Q, Z = q[a:b, c:d], mala[a:b, c:d]; e = [max(.5 - u.mean(), 0) + (v.mean() if v.mean() > .05 else 0) for u, v in ((Q[0], Z[0]), (Q[-1], Z[-1]), (Q[:, 0], Z[:, 0]), (Q[:, -1], Z[:, -1]))]; k = int(np.argmax(e))
        if e[k] > 0: a += k == 0; b -= k == 1; c += k == 2; d -= k == 3; continue
        if Z.mean() <= .015: return a, b, c, d
        r, s = np.nonzero(Z.any(1))[0], np.nonzero(Z.any(0))[0]; p = [(r[-1] + 1) * (d - c), (b - a - r[0]) * (d - c), (s[-1] + 1) * (b - a), (d - c - s[0]) * (b - a)]; k = int(np.argmin(p))   # algo malo en medio: el recorte que menos quita
        if k == 0: a += r[-1] + 1
        elif k == 1: b = a + r[0]
        elif k == 2: c += s[-1] + 1
        else: d = c + s[0]
    return None

def mancha(z, g, A, S, r0, c0, cerca, casas, grande):
    """Una mancha (celdas de z) a cajas: g numera los techos parejos, 0 es lo que va en lotes. Devuelve (x, y, largo, ancho, ángulo, alto, tipo, semilla); los pedazos de un mismo techo comparten semilla, que da el color."""
    rr, cc = np.nonzero(z); x, y = X0 + (cc + c0 + .5) * C, Y1 - (rr + r0 + .5) * C; mx, my = x.mean(), y.mean(); ang, eu = rumbo(x, y, cerca, casas)
    def recuadro(a, x, y): u, v = x * np.cos(a) + y * np.sin(a), y * np.cos(a) - x * np.sin(a); return (np.ptp(np.percentile(u, [1.5, 98.5])) + C) * (np.ptp(np.percentile(v, [1.5, 98.5])) + C)
    t = np.bincount(g[z]); t[0] = 0; gordo = int(t.argmax()) if len(t) > 1 else 0
    if ang is None or gordo and t[gordo] * 6.25 > 900:   # una nave grande puede ir a su propio rumbo
        r, c = np.nonzero(g == gordo) if gordo else (rr, cc); xx, yy = X0 + (c + c0 + .5) * C, Y1 - (r + r0 + .5) * C; a = np.radians(np.arange(0, 90, 1.)); q = np.array([recuadro(b, xx - mx, yy - my) for b in a]); b = a[np.argmin(q)]
        if ang is None or recuadro(ang, xx - mx, yy - my) > 1.12 * q.min(): ang = b; eu = b if eu is None or abs(np.cos(b - eu)) > .7 else b + np.pi / 2
    cu, su = np.cos(eu), np.sin(eu); u, v = (x - mx) * cu + (y - my) * su, (y - my) * cu - (x - mx) * su; u0, u1, v0, v1 = np.floor(u.min()) - 5, np.ceil(u.max()) + 5, np.floor(v.min()) - 5, np.ceil(v.max()) + 5
    U, V = np.meshgrid(np.arange(u0, u1) + .5, np.arange(v0, v1) + .5); X, Y = mx + U * cu - V * su, my + U * su + V * cu; fc, fr = (X - X0) / C - .5 - c0, (Y1 - Y) / C - .5 - r0
    ir, ic = np.clip(np.round(fr).astype(int), 0, z.shape[0] - 1), np.clip(np.round(fc).astype(int), 0, z.shape[1] - 1); en_ = lambda q: nd.map_coordinates(q, [fr, fc], order=1, mode='nearest'); h = en_(A); s_ = en_(S)
    vec = np.zeros(X.shape, bool); r = 1.5
    for j in casas:   # los vecinos que ya tienen contorno
        a, b, c, d = eq[j]
        if a > X.max() or c < X.min() or b > Y.max() or d < Y.min(): continue
        k = (X > a - r) & (X < c + r) & (Y > b - r) & (Y < d + r)
        if k.any(): vec[k] |= dentro(contorno(j)[:-1], X[k], Y[k])
    mala = vec | (s_ < -.3); m = nd.binary_dilation(z, TRES, 2)[ir, ic] & (h >= np.maximum(2.5, .5 * en_(nd.maximum_filter(A, 3)))) & ~mala
    ii = nd.distance_transform_edt(~z, return_distances=False, return_indices=True); gi = g[ii[0], ii[1]][ir, ic]; sal = []
    def pon(a, b, c, d, alto, tipo, sem=0): um, vm = u0 + (c + d) / 2, v0 + (a + b) / 2; x, y = mx + um * cu - vm * su, my + um * su + vm * cu; sal.append((x, y, d - c, b - a, eu, alto, tipo, sem or zlib.crc32(f'{x:.0f},{y:.0f}'.encode()))); mala[a:b, c:d] = True
    for j in np.argsort(-t)[:np.count_nonzero(t)]:   # primero los techos parejos, del más grande al más chico
        q = nd.binary_opening(nd.binary_closing(np.pad(m & (gi == j), 4), TRES, 2), np.ones((5, 5)))[4:-4, 4:-4]; et, n = nd.label(q)
        for k in range(1, n + 1):
            w = et == k; ll = nd.binary_fill_holes(w); w = ll if w.sum() > .8 * ll.sum() else w
            if w.sum() < 100: continue
            alto = float(np.median(h[w & m])) if (w & m).any() else 3.; alto = float(np.percentile(h[w & m], 75)) if alto > 18 else alto; sem = zlib.crc32(f'{mx:.0f},{my:.0f},{j},{k}'.encode()); pila = [(w, 0)]
            while pila:   # un techo que no es un rectángulo sale en varios, todos de la misma altura
                w, vez = pila.pop(); puso = False
                for a, b, c, d in rectangulos(w, .86):
                    e = encoge(w, mala, a, b, c, d)
                    if not e: continue
                    a, b, c, d = e; F = (b - a) * (d - c)
                    if F < (80 if not vez else 150) or min(b - a, d - c) < (5 if not vez else 8) or w[a:b, c:d].mean() < .66: continue
                    puso = True
                    if 640 < F < 920:   # ni casa ni nave: mejor dos
                        if d - c > b - a: k2 = (c + d) // 2; pon(a, b, c, k2, alto, 0, sem); pon(a, b, k2, d, alto, 0, sem)
                        else: k2 = (a + b) // 2; pon(a, k2, c, d, alto, 0, sem); pon(k2, b, c, d, alto, 0, sem)
                    else: pon(a, b, c, d, alto, 0, sem)
                if puso and vez < 4:
                    r_, nr = nd.label(nd.binary_opening(w & ~mala, np.ones((8, 8)))); tr = np.bincount(r_.ravel()); pila += [(r_ == i, vez + 1) for i in range(1, nr + 1) if tr[i] >= 150]
    lo, hi, p0_, p1_ = (7, 12, 11, 20) if grande < 260 else (8, 14, 14, 26) if grande < 800 else (12, 22, 16, 32)
    if gordo and t[gordo] * 6.25 > 900 and t[gordo] > .4 * z.sum(): lo, hi, p0_, p1_ = 12, 22, 16, 32   # lo que le sobra a una nave no son casas
    resto = nd.binary_opening(np.pad(nd.binary_closing(m & ~mala, TRES) & ~mala, 2), np.ones((4, 4)))[2:-2, 2:-2]; et, n = nd.label(resto)
    for k, (sr, sc) in enumerate(nd.find_objects(et), 1):
        q = np.zeros(resto.shape, bool); q[sr, sc] = et[sr, sc] == k
        if q.sum() < 45: continue
        q1 = q[sr, sc]; hh = np.where(q1, h[sr, sc], 0); L = q1.shape[1]; e = np.zeros(L + 1)
        if L > 3: e[2:-2] = np.abs(hh[:, 3:] - hh[:, :-3]).sum(0) / np.maximum(1, (q1[:, 3:] | q1[:, :-3]).sum(0))
        cu_ = cortes(e, L, lo, hi); tiras = []
        for a, b in zip(cu_[:-1], cu_[1:]):
            f = nd.binary_closing(np.pad(q1[:, a:b].mean(1) >= .5, 3), np.ones(3))[3:-3]; l, nn = nd.label(f); tiras.append([[s.start, s.stop] for (s,) in nd.find_objects(l) if s.stop - s.start >= 4])
        for i in range(1, len(tiras)):   # los frentes que casi se alinean, se alinean
            for t_ in tiras[i]:
                for lado in (0, 1):
                    v_ = [p[lado] for p in tiras[i - 1] if abs(p[lado] - t_[lado]) <= 2]
                    if v_: t_[lado] = v_[0]
        for (a, b), ts in zip(zip(cu_[:-1], cu_[1:]), tiras):
            for p0, p1 in ts:
                if p1 - p0 < 4: continue
                per = np.array([np.median(hh[i, a:b][q1[i, a:b]]) if q1[i, a:b].any() else 0 for i in range(p0, p1)]); G = np.zeros(p1 - p0 + 1)
                if p1 - p0 > 3: G[2:-2] = np.abs(per[3:] - per[:-3])
                o = cortes(G, p1 - p0, p0_, p1_) if p1 - p0 > p1_ * 1.12 else [0, p1 - p0]
                for c, d in zip(o[:-1], o[1:]):
                    w = encoge(q, mala, sr.start + p0 + c, sr.start + p0 + d, sc.start + a, sc.start + b)
                    if not w: continue
                    r_, s, t_, o_ = w; f = q[r_:s, t_:o_]
                    if (s - r_) * (o_ - t_) < 30 or min(s - r_, o_ - t_) < 4.5 or f.mean() < .6: continue
                    alto = max(3., float(np.median(h[r_:s, t_:o_][f])))
                    for lim in (4.5, 7.4):
                        if abs(alto - lim) < .3: alto = lim + (.35 if alto >= lim else -.35)
                    pon(r_, s, t_, o_, alto, 1)
    return sal

def torres(A, D, cand):
    """Lo de más de 14 m. Las alturas son una superficie suavizada, tomada de lado: lo que asoma junto a una torre que ya se dibuja (D) es su orilla recorrida, no otro edificio, y se quita de cand; igual la falda de cada torre. Devuelve las torres que sí faltan, numeradas."""
    V = np.where(cand, A, 0); salto = nd.maximum_filter(A, 3) - nd.minimum_filter(A, 3); tor = np.zeros(A.shape, np.int32); n = 0
    while True:
        r, c = np.unravel_index(int(V.argmax()), V.shape)
        if V[r, c] < 14: return tor
        s = np.s_[max(0, r - 60):r + 61, max(0, c - 60):c + 61]; a, k = A[s], cand[s]; r, c = r - s[0].start, c - s[1].start; l, _ = nd.label(a >= .62 * a[r, c]); R = l == l[r, c]; hm = a[R].max(); nuevo, ya = R & k, R & D[s]; sobra = False
        if ya.any(): sobra = (nuevo & (nd.distance_transform_edt(~ya) > 1 + hm / 24)).sum() < 19
        if sobra: k[nuevo] = False
        elif hm >= 20 and nuevo.sum() >= 13: n += 1; tor[s][nuevo] = n
        V[s][R] = 0
        if sobra or hm >= 20 and nuevo.sum() >= 13: falda = nd.binary_dilation(R, TRES, 4) & ~R & (salto[s] > .12 * hm) & (tor[s] == 0); k[falda] = False; V[s][falda] = 0

def ventana(q):
    """Los edificios que empiezan en un cuadro; mira 500 m más allá para no partir los de la orilla."""
    x0, y0, x1, y1 = q; mg = 200; c0, c1 = max(0, int((x0 - X0) / C) - mg), min(W, int((x1 - X0) / C) + mg); r0, r1 = max(0, int((Y1 - y1) / C) - mg), min(H, int((Y1 - y0) / C) + mg)
    A = np.array(alt[r0:r1, c0:c1]).astype(np.float32) / 100; G = np.array(sue[r0:r1, c0:c1]); bx = (X0 + c0 * C, Y1 - r1 * C, X0 + c1 * C, Y1 - r0 * C)
    if not ((A > 2.5) & (G < 16)).any(): return []
    k = np.nonzero((np.minimum(sg[:, 0], sg[:, 2]) < bx[2] + 20) & (np.maximum(sg[:, 0], sg[:, 2]) > bx[0] - 20) & (np.minimum(sg[:, 1], sg[:, 3]) < bx[3] + 20) & (np.maximum(sg[:, 1], sg[:, 3]) > bx[1] - 20))[0]
    S = np.full(A.shape, 9., np.float32)   # metros que faltan para la línea de fachada; negativo, en la calle
    for i in k:
        s = sg[i]; lim = MEDIO[scl[i]] + ORILLA[scl[i]]; R = lim + 9; a, b = max(0, int((min(s[0], s[2]) - R - bx[0]) / C)), min(A.shape[1], int((max(s[0], s[2]) + R - bx[0]) / C) + 2); c, d = max(0, int((bx[3] - max(s[1], s[3]) - R) / C)), min(A.shape[0], int((bx[3] - min(s[1], s[3]) + R) / C) + 2)
        if a >= b or c >= d: continue
        X, Y = bx[0] + (np.arange(a, b) + .5) * C, bx[3] - (np.arange(c, d) + .5) * C; S[c:d, a:b] = np.minimum(S[c:d, a:b], orilla(s, X[None], Y[:, None]) - lim)
    cand = (A > 2.5) & ~nd.binary_dilation(G >= 16, nd.generate_binary_structure(2, 1)) & (S > 0) & (G != 3) & (G != 5); S[(G == 3) | (G == 5)] = -1
    for p, m in fuera:
        a, b = p.min(0) - 6, p.max(0) + 6
        if a[0] > bx[2] or b[0] < bx[0] or a[1] > bx[3] or b[1] < bx[1]: continue
        i0, i1 = max(0, int((a[0] - bx[0]) / C)), min(A.shape[1], int((b[0] - bx[0]) / C) + 1); j0, j1 = max(0, int((bx[3] - b[1]) / C)), min(A.shape[0], int((bx[3] - a[1]) / C) + 1)
        if i0 >= i1 or j0 >= j1: continue
        X, Y = np.meshgrid(bx[0] + (np.arange(i0, i1) + .5) * C, bx[3] - (np.arange(j0, j1) + .5) * C); z = nd.binary_dilation(np.pad(dentro(p, X, Y), 2), TRES, 2 if m > 1.5 else 1)[2:-2, 2:-2]; cand[j0:j1, i0:i1] &= ~z; S[j0:j1, i0:i1][z] = -1
    tor = torres(A, G >= 16, cand); nucleo = nd.binary_dilation(nd.binary_opening(cand, TRES), TRES) & cand; et, n = nd.label(nucleo); sal = []
    if not n: return []
    jb = np.nonzero((eq[:, 0] < bx[2]) & (eq[:, 2] > bx[0]) & (eq[:, 1] < bx[3]) & (eq[:, 3] > bx[1]))[0]
    for i, sl in enumerate(nd.find_objects(et), 1):
        z = et[sl] == i
        if z.sum() < MIN: continue
        r, c = sl[0].start, sl[1].start + int(np.argmax(z[0])); px, py = bx[0] + (c + .5) * C, bx[3] - (r + .5) * C
        if not (x0 <= px < x1 and y0 <= py < y1): continue
        a, b, c, d = max(0, sl[0].start - 5), sl[0].stop + 5, max(0, sl[1].start - 5), sl[1].stop + 5; z = et[a:b, c:d] == i; Az, Sz = A[a:b, c:d], S[a:b, c:d]
        if (G[a:b, c:d][z] == 4).mean() > .6: continue   # una arboleda, no un techo
        q = (bx[0] + c * C, bx[3] - b * C, bx[0] + d * C, bx[3] - a * C); s = sg[k]; ce = k[(np.minimum(s[:, 0], s[:, 2]) < q[2] + 45) & (np.maximum(s[:, 0], s[:, 2]) > q[0] - 45) & (np.minimum(s[:, 1], s[:, 3]) < q[3] + 45) & (np.maximum(s[:, 1], s[:, 3]) > q[1] - 45)]
        e = eq[jb]; v = (e[:, 0] < q[2] + 60) & (e[:, 2] > q[0] - 60) & (e[:, 1] < q[3] + 60) & (e[:, 3] > q[1] - 60); ca = jb[v & (e[:, 0] < q[2] + 3) & (e[:, 2] > q[0] - 3) & (e[:, 1] < q[3] + 3) & (e[:, 3] > q[1] - 3)]
        ar = (e[v, 2] - e[v, 0]) * (e[v, 3] - e[v, 1]); ar = ar[ar > 60]; grande = float(np.median(ar)) if len(ar) > 3 else 1500.   # de qué tamaño son los edificios del rumbo
        # qué tan parejo es el techo: lo que se aparta cada celda del promedio de sus vecinas, sin contar la orilla
        ii = nd.distance_transform_edt(~z, return_distances=False, return_indices=True); F = Az[ii[0], ii[1]]; R = np.sqrt(nd.uniform_filter((F - nd.uniform_filter(F, 3)) ** 2, 5)); al = nd.gaussian_filter(F, 1.5); salto = nd.maximum_filter(F, 3) - nd.minimum_filter(F, 3)
        gr = nd.binary_opening(z & ((R < .2) | (al > 8.5) & (R < .34) | (al > 14) & (R < .9)) & (salto < 2.6), TRES); l, nl = nd.label(gr); g = np.zeros(z.shape, int)
        if nl:
            tam = np.bincount(l.ravel(), minlength=nl + 1); l[tam[l] < 12] = 0
            if l.any():
                med = np.zeros(nl + 1)
                for j in np.unique(l[l > 0]): med[j] = np.median(F[l == j])
                dd, jj = nd.distance_transform_edt(l == 0, return_indices=True); g2 = np.where(z & (dd <= 3), l[jj[0], jj[1]], 0); padre = list(range(nl + 1))   # lo que quedó entre dos techos es del más cercano; dos vecinos de la misma altura son uno
                def raiz(k):
                    while padre[k] != k: k = padre[k]
                    return k
                p = np.concatenate([np.stack([g2[:-1].ravel(), g2[1:].ravel()], 1), np.stack([g2[:, :-1].ravel(), g2[:, 1:].ravel()], 1)]); p = p[(p[:, 0] != p[:, 1]) & (p.min(1) > 0)]
                if len(p):
                    for (k1, k2), nn in zip(*np.unique(np.sort(p, 1), axis=0, return_counts=True)):
                        if nn >= 4 and abs(med[k1] - med[k2]) < 1.5: padre[raiz(k1)] = raiz(k2)
                g2 = np.array([raiz(j) for j in range(nl + 1)])[g2]
                for j in np.unique(g2[g2 > 0]):
                    w = g2 == j; k_ = nd.binary_erosion(w, TRES); k_ = k_ if k_.sum() > 8 else w; al_, r_ = np.median(F[k_]), np.median(R[k_])   # medido en la ciudad: las naves andan en .05 a .15; una hilera de casas, en .17 a .26
                    if w.sum() * 6.25 >= (400 if al_ < 8.5 else 150) and (r_ < .155 or al_ > 8.5 and r_ < .27 or al_ > 14): g[w] = j
        to = np.where(z, tor[a:b, c:d], 0); g[to > 0] = to[to > 0] + nl + 1
        sal += mancha(z, g, Az, Sz, r0 + a, c0 + c, ce, ca, grande)
    return sal

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent)); indice(); mapas(); a = sys.argv[3:7]
    if a: x0, y0, x1, y1 = map(float, a); r = ventana((x0 + OX, y0 + OY, x1 + OX, y1 + OY))
    else:
        with Pool(6, mapas) as p: r = [e for v in p.imap_unordered(ventana, [(X0 + i * 1000, Y1 - (j + 1) * 1000, X0 + (i + 1) * 1000, Y1 - j * 1000) for j in range(48) for i in range(49)], 6) for e in v]
        r.sort(key=lambda e: (e[1], e[0]))
    r = [e for e in r if e[5] < 20 or e[2] * e[3] >= 100 and min(e[2], e[3]) >= 6]  # una astilla de más de 20 m de alto es orilla de una torre
    with open(T / 'sincontorno.bin', 'wb') as f:
        for x, y, l, w, g, h, t, sem in r:
            c, s = np.cos(g), np.sin(g); p = np.array([(x + c * i * l / 2 - s * j * w / 2, y + s * i * l / 2 + c * j * w / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]); f.write(struct.pack('<fII', h, sem, 5)); f.write(p.astype('<f8').tobytes())
    R = np.array(r) if r else np.zeros((0, 8)); n = R[:, 6] == 0; print(f'{len(R)} edificios sin contorno en los mapas: {n.sum()} techos parejos ({(R[n, 2] * R[n, 3]).sum() / 1e6:.2f} km2) y {(~n).sum()} lotes ({(R[~n, 2] * R[~n, 3]).sum() / 1e6:.2f} km2)')
