"""python3 simis.py [--ve]: lee las farmacias (osm-vida/calle.json) y las paredes de web/ciudad, y escribe la lista simis de web/capas-3d/vida.json. Va otra vez después de cada hornada.
Son los frentes de farmacia de /guadalajara-3d y el lugar del Dr. Simi delante de cada uno.
Las farmacias son de OpenStreetMap (~/Movies/agua-gdl/ciudad-3d/osm-vida/calle.json). El frente va en una pared a la calle, de las que dibuja la página (web/ciudad): de las que quedan a menos de 30 m del punto, la que mejor cumple en cercanía, ancho, altura y banqueta.
Escribe la lista simis de web/capas-3d/vida.json (vida.py la conserva): [x, y, rumbo, ancho, alto de la casa, lado del Simi, qué tan lejos de la pared baila (0: la banqueta es angosta y no hay Simi), forma, semilla, ancho de la banqueta] por farmacia; x, y es el centro del frente al pie de la pared y el rumbo, hacia donde mira. Sin una pared que sirva a menos de 30 m de su punto, no hay ni frente ni Simi. --ve cuenta sin escribir."""
import gzip, json, math, struct, sys
from pathlib import Path
import numpy as np
K = Path(__file__).resolve().parent; REPO = K.parents[1]; W = REPO / 'web/ciudad'; sys.path.insert(0, str(K.parent / 'animacion/terreno-pintado'))
_v = sys.argv; sys.argv = _v[:1] + ['.']
from capas import utm
sys.argv = _v
I = json.loads((W / 'indice.json').read_text()); OX, OY = I['origen']; LADO = 2000
ANCHO = [1.1, .9, 1.2, 2.5, 1.8, 2, 4.4, 3.6, 5.25, 5.4, 5.55, 5.7]   # medio ancho de cada clase de calle, el de guadalajara-3d.js
esquina = lambda i, j: (645000 + i * LADO - OX, 2303000 - j * LADO - OY)   # la noroeste de la losa
lee = lambda f: gzip.decompress(f.read_bytes()) if f.exists() else None

def edificios(i, j):
    """(polígono, altura, a la calle por lado) de cada edificio de la losa, como los dibuja la página."""
    b = lee(W / f'e{i}-{j}.gz')
    if not b: return []
    X, Y = esquina(i, j); nc, np_, nv, na = struct.unpack_from('<4I', b); o = 16; sal = []
    def col(t, n):
        nonlocal o
        r = np.frombuffer(b, t, n, o); o += r.nbytes; return r
    cx, cy, l, w = (col('<u2', nc).astype(float) for _ in range(4)); an, h, t = (col('u1', nc) for _ in range(3)); o += o & 1
    c, s = np.cos(an * math.pi / 256), np.sin(an * math.pi / 256)
    for k in range(nc):
        a, d = l[k] / 20, w[k] / 20; q = np.array([[-a, -d], [a, -d], [a, d], [-a, d]]) @ np.array([[c[k], s[k]], [-s[k], c[k]]]) + (X + cx[k] / 32, Y - cy[k] / 32); m = int(t[k])
        sal.append((q, float(h[k]) ** 2 / 256, [m >> 3 & 1, m & 1, m >> 2 & 1, m >> 1 & 1]))   # lados: -y, +x, +y, -x
    pn, ph, pt = col('<u2', np_), col('u1', np_), col('u1', np_); xy = col('<i2', 2 * nv).reshape(-1, 2); u = 0
    for k in range(np_):
        p = xy[u:u + pn[k]]; u += pn[k]; q = np.stack([X + 1000 + p[:, 0] / 16, Y - 1000 - p[:, 1] / 16], 1); f = (p[:, 0] & 1).tolist()
        if ((q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()) < 0: q = q[::-1]; f = f[:-1][::-1] + f[-1:]
        sal.append((q, float(ph[k]) ** 2 / 256, f))
    return sal

def calles(i, j):
    """Tramos de calle de la losa: x0, y0, x1, y1, medio ancho y clase."""
    b = lee(W / f'c{i}-{j}.gz')
    if not b: return np.zeros((0, 6))
    X, Y = esquina(i, j); nl, np_, nr, nq = struct.unpack_from('<4I', b); d = np.frombuffer(b, 'u1'); o = 16
    cl = d[o:o + nl]; o += nl + nr; m = nl + nr; cu = d[o:o + m].astype(int) | d[o + m:o + 2 * m].astype(int) << 8; o += 2 * m; P = []
    for q in (X + 1000, Y - 1000): v = (d[o:o + np_].astype(int) | d[o + np_:o + 2 * np_].astype(int) << 8).cumsum() & 65535; P.append(q + np.where(v > 32767, v - 65536, v) / 16); o += 2 * np_
    P = np.stack(P, 1); sal = []; p = 0
    for c, n in zip(cl, cu[:nl]):
        if 4 < c < 11: a = P[p:p + n]; sal.append(np.column_stack([a[:-1], a[1:], np.full(n - 1, ANCHO[c]), np.full(n - 1, c)]))
        p += n
    return np.concatenate(sal) if sal else np.zeros((0, 6))

FORMA = {96: 0}   # la de Santa Tere tiene el letrero en una losa volada (KartaView, 28 de abril de 2018)
CASAS, VIAS = {}, {}
def cerca(p, r):
    i0, i1 = (int((p[0] + s * r + OX - 645000) // LADO) for s in (-1, 1)); j0, j1 = (int((2303000 - OY - p[1] + s * r) // LADO) for s in (-1, 1)); E, S = [], []
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            if (i, j) not in CASAS: e = edificios(i, j); CASAS[i, j] = (e, np.array([[*q.min(0), *q.max(0)] for q, _, _ in e]).reshape(-1, 4)); VIAS[i, j] = calles(i, j)
            e, c = CASAS[i, j]; E += [e[k] for k in np.flatnonzero((c[:, 0] < p[0] + r) & (c[:, 2] > p[0] - r) & (c[:, 1] < p[1] + r) & (c[:, 3] > p[1] - r))]; v = VIAS[i, j]
            if len(v): S.append(v[(np.minimum(v[:, 0], v[:, 2]) < p[0] + r) & (np.maximum(v[:, 0], v[:, 2]) > p[0] - r) & (np.minimum(v[:, 1], v[:, 3]) < p[1] + r) & (np.maximum(v[:, 1], v[:, 3]) > p[1] - r)])
    return E, np.concatenate(S) if S else np.zeros((0, 6))
def dentro(P, q):   # cuáles puntos caen dentro del polígono
    a, b = q, np.roll(q, 1, 0); m = (a[:, 1] > P[:, None, 1]) != (b[:, 1] > P[:, None, 1])
    with np.errstate(divide='ignore', invalid='ignore'): return ((m & (P[:, None, 0] < (b[:, 0] - a[:, 0]) * (P[:, None, 1] - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0])).sum(1) & 1).astype(bool)
def orilla(P, S):   # metros de cada punto a la orilla del arroyo más cercano (negativo: va encima), y su clase
    a, d = S[:, :2], S[:, 2:4] - S[:, :2]; u = np.clip(((P[:, None] - a) * d).sum(2) / np.maximum((d ** 2).sum(1), 1e-6), 0, 1); e = np.hypot(*np.moveaxis(P[:, None] - a - d * u[..., None], 2, 0)) - S[:, 4]; k = e.argmin(1); return e[np.arange(len(P)), k], S[k, 5]

BAILA = 2.6   # metros de banqueta que pide el baile
TAPADOS = np.array([(5241.6, 2762.5), (5232.5, 2758.7), (-2313.1, -2160.4)])   # lugares vistos en la página con una reja o una barda delante del Simi
def frente(p, amplia=False):
    """La mejor pared para la farmacia del punto p, y dónde se para el Simi. Con amplia, solo donde quepa él: además del lugar más cercano al punto prueba a lo largo de cada pared, metro a metro, y con un frente más angosto."""
    E, S = cerca(p, 60); mejor = None
    if not len(S): return None
    for e, (q, h, f) in enumerate(E):
        for k in range(len(q)):
            a, b = q[k], q[(k + 1) % len(q)]; L = float(np.hypot(*(b - a)))
            if L < 4.6 or h < 2.4: continue
            t = (b - a) / L; m = np.array([t[1], -t[0]]); u = float((p - a) @ t)
            for w in sorted({min(L - .3, z) for z in ((8.6, 6.4, 5.4) if amplia else (8.6,))}, reverse=True):
                for x in [min(max(u, w / 2 + .15), L - w / 2 - .15), *(np.arange(w / 2 + .15, L - w / 2 - .14) if amplia else [])]:
                    c = a + t * x; d = float(np.hypot(*(p - c)))
                    if d > 30 or amplia and np.hypot(*(TAPADOS - c).T).min() < 9: continue
                    o = np.arange(-w / 2 + .3, w / 2 - .2, .7); acera = float(orilla(c + m * .05 + t * o[:, None], S)[0].min())
                    if acera < (BAILA if amplia else 1.7) or acera > 14: continue
                    # la calle queda enfrente, no a un costado: caminando hacia afuera se llega al arroyo
                    R = c + m * np.arange(.5, acera + 6, .5)[:, None]; fuera = orilla(R, S)[0]
                    if not (fuera < 0).any(): continue
                    llega = .5 + .5 * int((fuera < 0).argmax())
                    if llega > acera + 3: continue
                    Q = (c + m * np.arange(.4, min(llega, 7), .6)[:, None, None] + t * np.arange(-w / 2 + .1, w / 2, .6)[:, None]).reshape(-1, 2)
                    if any(dentro(Q, q2).any() for q2, _, _ in E): continue
                    v = d + 9 * (not f[k]) + 4 * max(0, 3 - acera) + .8 * max(0, acera - 6) + 3 * max(0, 5.4 - w) + 6 * (h < 3) + (.3 * (8.6 - w) + 8 * max(0, acera - 3.4) if amplia else 0)   # más adentro, guadalajara-3d-barrio.js pone jardines, rejas y coches entre la pared y la calle
                    if mejor is None or v < mejor[0]: mejor = (v, c, m, w, h, acera, d, bool(f[k]))
    return mejor

if __name__ == '__main__':
    osm = [e for e in json.loads(Path('~/Movies/agua-gdl/ciudad-3d/osm-vida/calle.json').expanduser().read_text())['elements'] if 'simi' in e.get('tags', {}).get('name', '').lower()]
    G = np.array([(e['lat'], e['lon']) if e['type'] == 'node' else np.mean([(q['lat'], q['lon']) for q in e['geometry'][:-1]], 0) for e in osm]); P = utm(*G.T) - (OX, OY); sal, sin, rep = [], [], 0
    F, solo = {}, []; choca = lambda c, n: any(np.hypot(*(c - r[1])) < 30 for k, r in F.items() if k != n)
    for n, p in enumerate(P):
        r = frente(p)
        if not r: solo.append(n)
        elif choca(r[1], n): rep += 1   # otro punto con su frente a menos de 30 m: casi siempre la misma farmacia dos veces en OpenStreetMap
        else: F[n] = r
    # a las de banqueta angosta y a las que no tuvieron pared se les busca otro lugar donde sí quepa el Simi; cada quien guarda su sitio en la lista y las nuevas van al final
    for n in [k for k in F if F[k][5] < BAILA] + solo:
        r = frente(P[n], True)
        if r and not choca(r[1], n): F[n] = r
        elif n in solo: sin.append(n)
    for n, (v, c, m, w, h, acera, d, da) in F.items():
        s = (n * 2654435761 >> 7) % 1000; lado = 1 if s & 1 else -1; lejos = min(max(acera - 3.6, 1.35), 2.3) if acera > 3.8 else 1.05 if acera >= BAILA else 0
        sal.append([*np.round(c, 2).tolist(), round(math.degrees(math.atan2(m[1], m[0])), 1), round(w, 1), round(h, 1), lado, round(lejos, 2), FORMA.get(n, s % 3), s, round(acera, 1), round(d, 1), int(da), n])
    A = np.array(sal, float); print(len(osm), 'farmacias;', len(sal), 'con frente;', len(sin), 'sin pared que sirva', sin, ';', rep, 'repetidas'); print('sin lugar para el Simi', int((A[:, 6] == 0).sum()), 'banqueta', np.percentile(A[:, 9], [0, 10, 50, 90, 100]).round(1), 'ancho', np.percentile(A[:, 3], [0, 10, 50, 90, 100]), 'casa', np.percentile(A[:, 4], [0, 10, 50, 90, 100]), 'del punto a su pared', np.percentile(A[:, 10], [0, 50, 90, 100]), 'a la calle', int(A[:, 11].sum()))
    # la página dice cuántos: si cambian, cambia también su texto
    n, b = len(sal), int((A[:, 6] > 0).sum()); H = (REPO / 'web/guadalajara-3d.html').read_text(); print('la página dice lo mismo' if f'{n} tienen aquí un frente' in H and f'en {b if b < n else "todos"} baila la botarga' in H else f'OJO: web/guadalajara-3d.html debe decir {n} frentes y {b if b < n else "todos"} con botarga')
    if '--ve' in sys.argv: Path(sys.argv[-1]).write_text(json.dumps(sal)) if sys.argv[-1].endswith('.json') else None
    else: f = REPO / 'web/capas-3d/vida.json'; J = json.loads(f.read_text()); J['simis'] = [q[:10] for q in sal]; f.write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')))
