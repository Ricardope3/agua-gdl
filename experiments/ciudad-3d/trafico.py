"""La red por la que circulan los coches de /guadalajara-3d: calles con sentido y carriles, cruces, vueltas permitidas, semáforos y altos.
python3 trafico.py [CARPETA] [SALIDA]     CARPETA: ~/Movies/agua-gdl/ciudad-3d/osm-trafico (consultas en trafico_baja.sh); SALIDA: web/capas-3d/trafico. No baja nada. Unos tres minutos.

De OpenStreetMap salen el trazo, el sentido, los carriles, las vueltas prohibidas y los semáforos. Lo nuestro: agrupar en un solo cruce las esquinas que se tocan, dónde se para cada quien, las fases
y quién hace alto: la calle menor, o «uno y uno» entre iguales. Dos avenidas que se cruzan sin semáforo en OpenStreetMap llevan uno puesto por nosotros.

t{i}-{j}.gz, varint; metros por ocho desde la esquina de la losa. Primero los cruces: x, y, tipo (1 semáforo, 2 glorieta, 4 el semáforo es nuestro), brazos; por brazo: a qué distancia se para (m por 4), control * 8 + fase,
qué salidas tiene (bits). Luego los nombres de calle (bytes y texto, uno por renglón) y las calles: cruce donde empieza (diferencia con la anterior), cruce donde acaba (menos el de inicio; el número de cruce es corrido en toda la ciudad, y el indice dice con cuál empieza cada losa),
brazo de inicio + 16 * brazo de fin, banderas (clase - 5; + 8 un sentido, 16 enlace, 32 glorieta, 64 privada; + 128 * nivel, 0 túnel, 1 suelo, 2 puente; + 512 y 1024 si trae flechas de ida y de vuelta; + 2048 si va un nivel más abajo o más arriba: un túnel bajo otro, un puente sobre otro), carriles de ida + 8 * de vuelta, ancho de carril (cm / 5), velocidad (km/h / 5), nombre,
flechas (3 bits por carril de izquierda a derecha: 4 izquierda, 2 derecho, 1 derecha) y los puntos (dx, dy). Al final, las vueltas que rodean algo: cruce, brazo de entrada + 16 * de salida, y sus puntos."""
import collections, gzip, hashlib, json, math, re, sys, time
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
AQUI = Path(__file__).resolve().parent; REPO = AQUI.parents[1]; sys.path[:0] = [str(AQUI), str(REPO / 'experiments/animacion/terreno-pintado'), str(AQUI / 'desnivel')]
from calles import utm
from eje import corre_lo_que_estorba, pintadas
from separa import separa
import anchos
a = sys.argv[1:]; ORI = Path(a[0] if a else '~/Movies/agua-gdl/ciudad-3d/osm-trafico').expanduser(); SAL = Path(a[1]) if len(a) > 1 else REPO / 'web/capas-3d/trafico'
IDX = json.load(open(REPO / 'web/ciudad/indice.json')); O = np.array(IDX['origen']); T0 = time.time()
di = lambda *x: print(f'{time.time() - T0:5.0f} s', *x, flush=True)
CL = {'living_street': 5, 'residential': 6, 'unclassified': 6, 'road': 6, 'tertiary': 7, 'secondary': 8, 'primary': 9, 'trunk': 10, 'motorway': 11}
MEDIO = {5: 2, 6: 4.4, 7: 3.6, 8: 5.25, 9: 5.4, 10: 5.55, 11: 5.7}   # medio ancho con que el visor pinta la calle («ANCHO»)
LIBRE, ALTO, UNO, SEMAFORO, CEDE = 0, 1, 2, 3, 4   # control de cada brazo
LADO, X0, Y1 = 2000, 645000 - O[0], 2303000 - O[1]

# ---- lectura ----
W = {}
for f in sorted(ORI.glob('red_*.json')):
    for w in json.load(open(f))['elements']: W[w['id']] = w
nid, lat, lon = {}, [], []
for w in W.values():
    for n, g in zip(w['nodes'], w['geometry']):
        if n not in nid and g: nid[n] = len(lat); lat.append(g['lat']); lon.append(g['lon'])
P = np.asarray(utm(np.array(lat), np.array(lon))) - O; di(len(W), 'vías', len(P), 'puntos')
ent = lambda s: int(s) if s and s.isdigit() else 0
class Tramo:
    __slots__ = 'n cl uno f b lig niv ring priv wa wb tf tb par vivo nom vel'.split()
def giros(s): return [sum(k for q, k in (('left', 4), ('through', 2), ('right', 1)) if q in t.replace('merge_to_left', '').replace('merge_to_right', '')) for t in s.split('|')] if s else None
T, senal, cuenta = [], set(), collections.Counter()
nodos = json.load(open(ORI / 'nodos.json'))['elements']
for q in nodos:
    t = q['tags']
    if (t.get('highway') == 'traffic_signals' or t.get('crossing') == 'traffic_signals') and q['id'] in nid: senal.add(nid[q['id']])
vias = []
for w in W.values():
    t = w['tags']; h = t['highway']; cl = CL.get(h.replace('_link', ''))
    if not cl or t.get('area') == 'yes' or t.get('motor_vehicle') == 'no' or t.get('access') == 'no' and t.get('motor_vehicle') not in ('yes', 'designated'): continue
    q = Tramo(); q.n = [nid[n] for n in w['nodes'] if n in nid]; q.cl = cl; q.lig = h.endswith('_link'); q.ring = t.get('junction') in ('roundabout', 'circular'); q.vivo = True
    if len(q.n) < 2: continue
    o = t.get('oneway'); q.uno = o in ('yes', '1', 'true', '-1', 'reversible') or q.ring or (h == 'motorway' and o != 'no'); q.priv = t.get('access') in ('private', 'permit', 'customers') or t.get('motor_vehicle') == 'private'
    q.niv = 1 if t.get('bridge', 'no') != 'no' else -1 if t.get('tunnel', 'no') not in ('no', 'culvert') else 0; q.niv *= 2 if re.fullmatch(r'-?[2-5]', t.get('layer', '')) and (t['layer'][0] == '-') == (q.niv < 0) else 1; q.wa = q.wb = w['id']; q.nom = [(0, t.get('name', ''))]; v = t.get('maxspeed', ''); q.vel = [(0, int(v) if v.isdigit() else 0)]
    n, f, b = ent(t.get('lanes')), ent(t.get('lanes:forward')), ent(t.get('lanes:backward')); q.tf, q.tb = giros(t.get('turn:lanes:forward') or t.get('turn:lanes')), giros(t.get('turn:lanes:backward'))
    if q.uno: q.f, q.b = n, 0
    else: q.tf = giros(t.get('turn:lanes:forward')); q.f, q.b = (f or (n - b if n and b else (n + 1) // 2)), (b or (n - f if n and f else n // 2)); q.f, q.b = max(q.f, 0), max(q.b, 0)
    if o == '-1': q.n.reverse(); q.tf, q.tb = q.tb, q.tf
    vias.append(q)
for q in vias:
    for i, n in enumerate(q.n): cuenta[n] += 1 if i in (0, len(q.n) - 1) else 2
largo = lambda ns: float(np.hypot(*np.diff(P[ns], axis=0).T).sum())
def copia(q, ns, a, b):
    r = Tramo(); [setattr(r, k, getattr(q, k)) for k in Tramo.__slots__ if k not in ('n', 'par')]; r.n = ns; l = largo(ns); r.par = [(l, q.f, q.b)]; r.nom = [(l, q.nom[0][1])]; r.vel = [(l, q.vel[0][1])]
    if not b: r.tf = None
    if not a: r.tb = None
    return r
for q in vias:
    i = 0
    for j in range(1, len(q.n)):
        if j == len(q.n) - 1 or cuenta[q.n[j]] != 2: T.append(copia(q, q.n[i:j + 1], i == 0, j == len(q.n) - 1)); i = j
T = [t for t in T if largo(t.n) > .05]; di(len(vias), 'vías que sirven', len(T), 'tramos')

# ---- une los tramos seguidos e iguales ----
def une(T):
    en = collections.defaultdict(list)
    for t in T:
        if t.vivo: en[t.n[0]].append(t); en[t.n[-1]].append(t)
    def voltea(t): t.n = t.n[::-1]; t.f, t.b = t.b, t.f; t.wa, t.wb = t.wb, t.wa; t.tf, t.tb = t.tb, t.tf; t.par = [(l, b, f) for l, f, b in t.par[::-1]]
    for n in list(en):
        l = en[n]
        if len(l) != 2 or l[0] is l[1]: continue
        s, t = l
        if (s.cl, s.uno, s.niv, s.ring, s.priv) != (t.cl, t.uno, t.niv, t.ring, t.priv): continue
        if s.uno:
            if s.n[0] == n and t.n[-1] == n: s, t = t, s
            if s.n[-1] != n or t.n[0] != n: continue
        else:
            if s.n[-1] != n: voltea(s)
            if t.n[0] != n: voltea(t)
        if s.n[0] == t.n[-1] and len(s.n) + len(t.n) < 5: continue
        s.n = s.n + t.n[1:]; s.wb = t.wb; s.tf = t.tf; s.par += t.par; s.nom += t.nom; s.vel += t.vel; s.lig = s.lig and t.lig; t.vivo = False; m = en[t.n[-1]]; m[m.index(t)] = s; en[n] = []
    return [t for t in T if t.vivo]
T = une(T); di('unidos', len(T))

# ---- calles sin salida: fuera (quien entra no podría salir sin dar la vuelta en el mismo lugar) ----
def poda(T):
    sal, arcos = collections.defaultdict(list), []   # sentidos: 2i de ida, 2i + 1 de vuelta
    for i, t in enumerate(T):
        sal[t.n[0]].append(2 * i)
        if not t.uno: sal[t.n[-1]].append(2 * i + 1)
    for i, t in enumerate(T):
        arcos += [(2 * i, k) for k in sal[t.n[-1]] if k != 2 * i + 1]
        if not t.uno: arcos += [(2 * i + 1, k) for k in sal[t.n[0]] if k != 2 * i]
    A = np.array(arcos); n = 2 * len(T); _, c = connected_components(coo_matrix((np.ones(len(A)), A.T), (n, n)), True, 'strong'); g = np.bincount(c).argmax(); q = []
    for i, t in enumerate(T):
        ida, vuelta = c[2 * i] == g, not t.uno and c[2 * i + 1] == g
        if ida or vuelta: q.append(t)
    return q
for _ in range(6):
    n = len(T); T = une(poda(T))
    if len(T) == n: break
di('con salida', len(T), collections.Counter(t.cl for t in T), 'km', round(sum(largo(t.n) for t in T) / 1000), 'privadas', sum(t.priv for t in T))

# ---- al eje pintado: el visor dibuja las calles de Overture y ésta es una copia más nueva de OpenStreetMap; donde una avenida cambió de trazo (el Periférico, casi 6 metros) los coches iban por el pasto ----
P0 = P.copy()
for t, p in corre_lo_que_estorba(P, T, di): q = P[t.n]; di('  ', t.nom[0][1] if t.nom else '(sin nombre)', t.cl, np.round(q[len(q) // 2]).astype(int).tolist(), 'se corre', round(float(np.hypot(*(q - p).T).max()), 1), 'm')

# el túnel de Avenida Hidalgo: OpenStreetMap lo dobla en puntos sueltos; aquí la vuelta se reparte en unos cincuenta metros, igual que desnivel/forma.py su raya y sus muros
_c = [nid[n] for k in (43990253, 284770138, 43990256) for n in W[k]['nodes']]; _c = [n for i, n in enumerate(_c) if not i or n != _c[i - 1]]; _s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[_c], axis=0).T))]; _t = np.linspace(0, _s[-1], int(_s[-1] / 2) + 1); _q = np.c_[np.interp(_t, _s, P[_c, 0]), np.interp(_t, _s, P[_c, 1])]
def _suave(u): r = np.minimum(28, np.minimum(u, _s[-1] - u)) + 1e-6; w = np.maximum(0, 1 - abs(u[:, None] - _t) / r[:, None]); w[w.sum(1) == 0, 0] = 1; return np.einsum('ij,jk', w, _q) / w.sum(1)[:, None]
_n = _suave(_s); _n[[0, -1]] = P[[_c[0], _c[-1]]]; di('Hidalgo sin quinas, se corre a lo más', np.hypot(*(_n - P[_c]).T).max().round(2), 'm'); P[_c] = P0[_c] = _n; _hechos = 0
for t in T:
    o = []
    for n, m in zip(t.n, t.n[1:]):
        o.append(n); i = next((i for i in range(len(_c) - 1) if (n, m) == (_c[i], _c[i + 1])), None)
        if i is None: continue
        _hechos += 1; u = np.arange(_s[i] + 2, _s[i + 1] - 1, 2.)
        if len(u): m = _suave(u); o += range(len(P), len(P) + len(u)); P = np.r_[P, m]; P0 = np.r_[P0, m]
    t.n = [int(n) for n in o] + [t.n[-1]]
assert _hechos == len(_c) - 1, 'el túnel de Hidalgo ya no es una sola línea'

# lo que se corrió junto a los pasos a desnivel marcados «pintado» en listos.json, por punto de OpenStreetMap: desnivel/forma.py corre igual su rampa o su zanja
def corrido():
    cerca = cKDTree([v[:2] for v in json.load(open(AQUI / 'desnivel/listos.json')).values() if v[2:] == ['pintado']]).query(P0)[0] < 400; m = np.hypot(*(P - P0).T); quien = {n for t in T if m[t.n].max() > 1 and cerca[t.n].any() for n in t.n}; Q = P.copy()
    for i in corridas:   # y si separa.py la hizo a un lado (la entrada de la lateral, junto al tercer carril), también
        for n in T[i].n[1:-1]:
            if n not in quien: continue
            q, d = PT[i][:-1], np.diff(PT[i], axis=0); t = np.clip(((P[n] - q) * d).sum(1) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1)[:, None]; k = q + t * d; Q[n] = k[np.hypot(*(k - P[n]).T).argmin()]
    m = np.hypot(*(Q - P0).T)
    (AQUI / 'desnivel/corrido.json').write_text(json.dumps({str(k): np.round(Q[n] - P0[n], 2).tolist() for k, n in sorted(nid.items()) if n in quien and m[n] > .02}, separators=(',', ':')) + '\n'); di('puntos corridos junto a un paso a desnivel', len(quien))

# ---- carriles: cuántos y de qué ancho, sin pasarse de lo pintado ni invadir la calle de junto ----
def densa(p, paso):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], max(2, int(s[-1] / paso) + 1)); q = np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]; k = np.searchsorted(s, t, 'right').clip(1, len(s) - 1); d = p[k] - p[k - 1]; return q, d / np.hypot(*d.T)[:, None], t
gr = [i for i, t in enumerate(T) if t.cl > 6]; M = [densa(P[T[i].n], 12) for i in gr]; Mp, Md = np.concatenate([m[0] for m in M]), np.concatenate([m[1] for m in M]); Mi = np.repeat(gr, [len(m[0]) for m in M]); arbol = cKDTree(Mp); H = np.array([MEDIO[t.cl] for t in T])
corto = np.full((2, len(Mp)), 99.); vec = arbol.query_ball_point(Mp, 11.2)
for i, l in enumerate(vec):
    l = [j for j in l if Mi[j] != Mi[i]]
    if l: l = np.array(l); v = Mp[l] - Mp[i]; k = abs(v @ Md[i]) < 7; l, v = l[k], v[k]; o = abs(v @ np.array([-Md[i][1], Md[i][0]])); k = abs(Md[l] @ Md[i]) > .94; corto[1, i] = o[k].min() if k.any() else 99; k &= o >= 1.3; corto[0, i] = o[k].min() if k.any() else 99   # a menos de 1.3 m no es la calle de junto: es la misma, que sigue, o la que pasa por arriba
Pc = {}; k = 0; dicho = [(t.par, t.tf, t.tb) for t in T]
for i, m in zip(gr, M): c = corto[:, k:k + len(m[0])]; k += len(m[0]); q = (m[2] > 14) & (m[2] < m[2][-1] - 14); c = c[:, q] if q.sum() > 2 else c; Pc[i] = np.quantile(c, .15, axis=1)
def reparte(i, d):
    """Los carriles de la calle i si la de junto pasa a d metros."""
    t = T[i]; v = collections.Counter(); par, t.tf, t.tb = dicho[i]
    for l, f, b in par: v[f, b] += l * (1 if f else .01)
    (f, b), h = v.most_common(1)[0][0], MEDIO[t.cl]
    if t.cl < 7: t.f, t.b, t.par = 1, 0 if t.uno else 1, 1.95 if t.cl == 5 else 2.05; return
    h = min(h, max(2.6, d / 2 - .1)) if d < 2 * h + .3 else h
    if t.uno:
        f = min(f or (1 if t.lig else {7: 2, 8: 2}.get(t.cl, 3)), int(2 * h / 2.55)); t.f, t.b = max(1, f), 0
    else:
        k = max(2, int(2 * h / 2.55)); f, b = max(1, f), max(1, b)
        while f + b > k: f, b = (f - 1, b) if f >= b and f > 1 else (f, b - 1)
        t.f, t.b = f, b
    t.par = min(3.5, 2 * h / (t.f + t.b)); t.tf = t.tf if t.tf and len(t.tf) == t.f else None; t.tb = t.tb if t.tb and len(t.tb) == t.b else None
for i in range(len(T)): reparte(i, Pc[i][0] if i in Pc else 99)
di('carriles', collections.Counter((t.cl, t.f, t.b) for t in T if t.cl > 6).most_common(14))

# ---- cruces: las esquinas que quedan tan juntas que entre ellas no cabe un coche son un solo cruce ----
pa = {}
def quien(x):
    while pa.get(x, x) != x: pa[x] = pa.get(pa[x], pa[x]); x = pa[x]
    return x
def junta(x, y):
    x, y = quien(x), quien(y)
    if x != y: pa[max(x, y)] = min(x, y)
L = np.array([largo(t.n) for t in T]); PT = [P[t.n] for t in T]; SC = [np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] for p in PT]
def en(i, punta, s):   # puntos y rumbos a s metros de una punta, hacia afuera
    p, c = PT[i], SC[i]; u = s if punta == 0 else c[-1] - s; q = np.c_[np.interp(u, c, p[:, 0]), np.interp(u, c, p[:, 1])]; k = np.searchsorted(c, u, 'right').clip(1, len(c) - 1); d = p[k] - p[k - 1]; d = d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]; return q, d if punta == 0 else -d
def cachos(i, punta, m):   # los segmentos de un brazo en sus primeros m metros
    q, _ = en(i, punta, np.r_[0, np.unique(np.clip((SC[i] if punta == 0 else SC[i][-1] - SC[i][::-1])[1:], 0, m))]); return q[:-1], q[1:]
MS = np.arange(0, 34.1, .5); banda = np.array([t.par * (t.f + t.b) / 2 if t.cl > 6 else 2. for t in T])
semaf = set()
def masde(l):
    c = collections.Counter()
    for m, v in l: c[v] += m
    return max(c, key=lambda v: (bool(v), c[v]))
def retiros(br, den, sem):
    """A qué distancia de su esquina se para cada brazo: donde ya no estorba a ninguna de las calles que cruza, con lugar para el paso de peatones."""
    r = {}; ot = [(i, k, *cachos(i, k, 46)) for i, k in br] + [(i, -1, PT[i][:-1], PT[i][1:]) for i in den]; nom = lambda i: masde(T[i].nom)
    for i, k in br:
        ms = MS[MS <= max(2, L[i] * .5)]; p, d = en(i, k, ms); mal = np.zeros(len(ms), bool); t = T[i]; sale = t.uno and k == 0
        for j, kj, A, B in ot:
            if j == i and kj == k: continue
            if kj < 0 and T[i].cl > 6 and nom(j) and nom(j) == nom(i): continue
            q = T[j]; e = B - A; l2 = np.maximum((e ** 2).sum(1), 1e-9); u = (((p[:, None] - A) * e).sum(2) / l2).clip(0, 1); z = p[:, None] - A - u[..., None] * e; D = np.hypot(z[..., 0], z[..., 1]); m = D.argmin(1); D = D.min(1); f = e[m] / np.sqrt(l2[m])[:, None]; co = (d * f).sum(1); si = abs(d[:, 0] * f[:, 1] - d[:, 1] * f[:, 0])
            paso = 5.7 if (q.cl > 6 or sem) and not (q.ring or t.ring) else 1.7
            mal |= np.where(si > .5, D < MEDIO[q.cl] + banda[i] * abs(co) * .8 + paso, (D < banda[i] + banda[j] + .15) & (kj >= 0) & (co > 0) & (ms < 26) & (len(br) + len(den) > 2))
        b = np.flatnonzero(mal); s = ms[b[-1]] + .5 if len(b) else 0; r[i, k] = max(3. if len(br) > 2 else 5., float(min(s, 30, L[i] * .48)))
    return r
# semáforos: en la esquina misma o en la calle, poco antes de llegar
cerca = {}
for i, t in enumerate(T):
    for q in t.n:
        if q in senal: cerca.setdefault(i, []).append(float(SC[i][t.n.index(q)]))
def arma(nodos, viejos=None):
    B, D = collections.defaultdict(list), collections.defaultdict(list)
    for i, t in enumerate(T):
        x, y = quien(t.n[0]), quien(t.n[-1])
        if x == y and i in dentro: D[x].append(i)
        else: B[x].append((i, 0)); B[y].append((i, 1))
    return B, D
dentro, R, sucios = set(), {}, None
for vuelta in range(8):
    B, D = arma(None); nuevos = 0
    for c, br in B.items():
        if sucios is not None and c not in sucios: continue
        if any(T[i].n[-k] in senal or any((s if k == 0 else L[i] - s) < 38 for s in cerca.get(i, [])) for i, k in br) or any(n in senal for i in D[c] for n in T[i].n): semaf.add(c)
        R.update(retiros(br, D[c], c in semaf))
    sucios = set()
    for i, t in enumerate(T):
        if i in dentro: continue
        x, y = quien(t.n[0]), quien(t.n[-1])
        if x == y and L[i] > 40: continue
        if L[i] - R[i, 0] - R[i, 1] < 7.5 and L[i] < 62: junta(x, y); dentro.add(i); nuevos += 1; sucios.add(quien(x))
    # lo que quedó con las dos puntas en el mismo cruce y es corto también es de adentro
    for i, t in enumerate(T):
        if i not in dentro and L[i] < 40 and quien(t.n[0]) == quien(t.n[-1]): dentro.add(i); sucios.add(quien(t.n[0])); nuevos += 1
    di('vuelta', vuelta, 'calles que quedan dentro de un cruce', len(dentro))
    if not nuevos: break
    semaf = {quien(c) for c in semaf}
B, D = arma(None); C = sorted(B); di('cruces', len(C), collections.Counter(min(len(B[c]), 9) for c in C), 'con semáforo', sum(c in semaf for c in C))

# ---- los carriles que llegan o salen pegados a los de otra calle ----

# si con esa cuenta la orilla de un carril se sale de lo pintado (la calle ya venía corrida, o da vuelta muy cerrada) o el carril roza un camellón, la calle se queda con la cuenta que daba hasta la que le pasa a menos de 1.3 m
g, d, l = pintadas(); n = (l // 1).astype(int) + 1; x = np.repeat(np.arange(len(g)), n); k = (np.arange(len(x)) - np.repeat(np.cumsum(n) - n, n) + .5) / n[x]; pinta = cKDTree(g[x, :2] + d[x] * k[:, None]), np.array([MEDIO[int(c)] for c in g[:, 4]])[x]
def simple(p, tol):
    if len(p) < 3: return p
    u = p[-1] - p[0]; l = np.hypot(*u); q = p - p[0]; e = np.abs(q[:, 0] * u[1] - q[:, 1] * u[0]) / l if l > .1 else np.hypot(*q.T); i = int(e.argmax())
    return np.r_[simple(p[:i + 1], tol)[:-1], simple(p[i:], tol)] if e[i] > tol else np.r_[p[:1], p[-1:]]
def dibujada(i):
    """La calle i como la dibuja la página: con los puntos que se guardan y las esquinas que redondea traza(), de guadalajara-3d-flujo.js; un punto por metro, de raya a raya, y su normal."""
    p = np.round(simple(PT[i], .22) * 8) / 8; Q = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = np.hypot(*(b - a)), np.hypot(*(c - b))
        if u < .05 or v < .05: continue
        g = abs((math.atan2(*(c - b)[::-1]) - math.atan2(*(b - a)[::-1]) + math.pi) % (2 * math.pi) - math.pi)
        if g < .12: Q.append(b); continue
        r = min(u * .48, v * .48, 3 + g * 4); x, y = b + (a - b) * r / u, b + (c - b) * r / v; m = 6 if g > .5 else 3; Q += [x * (1 - t) ** 2 + 2 * b * (1 - t) * t + y * t * t for t in np.arange(m + 1) / m]
    Q = np.array(Q + [p[-1]]); q, d, s = densa(Q[np.r_[True, np.hypot(*np.diff(Q, axis=0).T) > 1e-6]], 1); k = (s >= R.get((i, 0), 0)) & (s <= s[-1] - R.get((i, 1), 0)); q, d = (q[k], d[k]) if k.any() else (q, d); return q, np.c_[-d[:, 1], d[:, 0]]
def franjas():
    """Los camellones levantados (calles.gz, tipos 0 a 3), un punto por metro: x, y, rumbo y medio ancho."""
    b = gzip.decompress((REPO / 'web/capas-3d/calles.gz').read_bytes()); o = 0; sale = []
    def r():
        nonlocal o; n = m = 0
        while True:
            c = b[o]; o += 1; n |= (c & 127) << m; m += 7
            if c < 128: return n
    def camino(mas):
        l, x, y = [], 0, 0
        for _ in range(r()): u, v = r(), r(); x += u // 2 if u % 2 == 0 else -(u + 1) // 2; y += v // 2 if v % 2 == 0 else -(v + 1) // 2; l.append((x / 10, y / 10, r() / 10 if mas else 0))
        return np.array(l).reshape(-1, 3)
    for _ in range(r()):
        r(); f = r(); [r() for _ in range(4)]; camino(f & 2); [r() for _ in range(r())]
    for _ in range(r()):
        k, l = r(), camino(1)
        if k < 4 and len(l) > 1 and np.ptp(l[:, :2], axis=0).max() > 0: q, d, t = densa(l[np.r_[True, np.hypot(*np.diff(l[:, :2], axis=0).T) > 0]][:, :2], 1); u = np.r_[0, np.cumsum(np.hypot(*np.diff(l[:, :2], axis=0).T))]; sale.append(np.c_[q, d, np.interp(t, u, l[:, 2])])
    assert o == len(b), 'calles.gz no acaba donde debe'; return np.concatenate(sale)
camellon = franjas(); cerca_ = cKDTree(camellon[:, :2])
def roza(i):
    """Cuánto le falta al centro de algún carril de la calle i para pasar a 1.3 m de un camellón levantado, lo mismo que pide camellones.mjs."""
    t = T[i]
    if t.niv: return 0.
    q, N = dibujada(i); n = t.f + t.b; q = np.concatenate([q + N * (j - (n - 1) / 2) * t.par for j in range(n)])
    l, k = cerca_.query(q, distance_upper_bound=16); q, k = q[k < len(camellon)], k[k < len(camellon)]
    if not len(k): return 0.
    m = camellon[k]; v = q - m[:, :2]; a = abs((v * m[:, 2:4]).sum(1)); return float(np.where(a < .7, 1.3 + m[:, 4] - abs(v[:, 0] * m[:, 3] - v[:, 1] * m[:, 2]), 0).max().clip(0))
def rebasa(i):
    """Cuánto se sale de lo pintado la orilla de los carriles de la calle i, de raya a raya; en un puente o un túnel, del ancho que le da desnivel/anchos.py."""
    if T[i].niv: t = T[i]; v = collections.Counter(); [v.update({f + b: l}) for l, f, b in dicho[i][0]]; return (t.f + t.b) / 2 * t.par - anchos.medio({'lanes': str(v.most_common(1)[0][0]), 'highway': '_link' * t.lig, 'oneway': 'yes' if t.uno else 'no'}, MEDIO[t.cl])
    q, N = dibujada(i); t = T[i]; N = N * (t.f + t.b) / 2 * t.par; ar, h = pinta
    l, k = ar.query(np.r_[q + N, q - N], 24, distance_upper_bound=20); return float((l - np.r_[h, 0][k]).min(1).max())
PT0, quedo = list(PT), {}; NO_SE_VE = [('Avenida Doctor Roberto Michel', 0, (310, -617)), ('Calzada Lázaro Cárdenas', -1, (-6917, 648)), ('Avenida de las Américas', -2, (-2574, 2867))]   # donde ninguna foto aérea deja ver el carril de más (nombre, nivel, lugar): se queda como estaba
for vez in range(5):   # la que se queda con menos carriles ya no empuja a la de junto: se vuelven a separar todas
    PT[:] = PT0; corridas, _ = separa(T, PT, B, R, MEDIO, di if not vez else lambda *x: 0, json.load(open(AQUI / 'desnivel/orillas.json'))); gana, mal = sum(q[2] > q[3] for q in quedo.values()), {}
    for i in Pc:
        t = T[i]; w = (t.f + t.b) * t.par
        if i in dentro or i in quedo or Pc[i][1] >= Pc[i][0]: continue
        a_ = t.f + t.b, rebasa(i), roza(i); reparte(i, Pc[i][1]); b_ = t.f + t.b, rebasa(i), roza(i)
        if (t.f + t.b) * t.par > w - .05: reparte(i, Pc[i][0]); continue
        gana += a_[0] > b_[0]
        if a_[1] > max(.1, b_[1] + .05) or a_[2] > b_[2] + .1 or any(n == masde(t.nom) and v == t.niv and np.hypot(*(dibujada(i)[0] - q).T).min() < 9 for n, v, q in NO_SE_VE): mal[i] = (round(a_[1], 2), round(a_[2], 2), a_[0], b_[0], t.niv, masde(t.nom), *PT[i][len(PT[i]) // 2].round().astype(int).tolist(), round(float(L[i])))
        else: reparte(i, Pc[i][0])
    quedo.update(mal); di('calles a las que les tocan más carriles porque la de junto era la misma', gana, 'y de ellas se quedan como estaban, porque no caben en lo pintado o se suben a un camellón', sum(q[2] > q[3] for q in quedo.values()), '; con las que nada más se ensanchaban', len(quedo), 'de', round(sum(L[i] for i in quedo)), 'm')
    if not mal: break
assert 0 < sum(q[2] > q[3] for q in quedo.values()) < gana / 3, 'se quedaron como estaban muy pocas calles, o demasiadas'
for q in sorted(quedo.values())[::-1]: di('  ', *q)
SC = [np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] for p in PT]; L = np.array([c[-1] for c in SC]); di('calles que se corren de lado', len(corridas), 'la que más', round(max((float(abs(v).max()) for v in corridas.values()), default=0), 1), 'm')
if len(a) < 2: corrido()

# ---- vueltas: a qué brazos se puede salir desde cada uno, por las calles de adentro y sin las prohibidas ----
no, solo, noV = collections.defaultdict(set), {}, set()
for q in json.load(open(ORI / 'vueltas.json'))['elements']:
    t = q['tags']; r = t.get('restriction', ''); m = collections.defaultdict(list); [m[x['role']].append((x['type'], x['ref'])) for x in q['members']]
    if len(m['from']) != 1 or len(m['to']) != 1 or len(m['via']) != 1 or not r: continue
    f, z, (tv, v) = m['from'][0][1], m['to'][0][1], m['via'][0]
    if tv == 'way':
        if r.startswith('no'): noV.add((f, v, z))
    elif v in nid:
        if r.startswith('no'): no[f, nid[v]].add(z)
        elif r.startswith('only'): solo[f, nid[v]] = z
def salidas(c):
    br, den = B[c], D[c]; num = {b: j for j, b in enumerate(br)}; por = collections.defaultdict(list)
    for i, k in br:
        if k == 0 or not T[i].uno: por[T[i].n[-k]].append((i, k, True))
    for i in den:
        por[T[i].n[0]].append((i, 0, False))
        if not T[i].uno: por[T[i].n[-1]].append((i, 1, False))
    sale = {}
    for i, k in br:
        if T[i].uno and k == 0: continue
        for libre in (False, True):   # si las prohibidas dejan a una calle sin salida, no se les hace caso
            n0 = T[i].n[-k]; w0 = T[i].wa if k == 0 else T[i].wb; pila = [(0., n0, w0, (i,), ())]; mejor = {}; pasos = 0
            while pila and pasos < 400:
                pila.sort(key=lambda q: -q[0]); l, n, w, us, ca = pila.pop(); pasos += 1
                for j, kj, fuera in por[n]:
                    if j in us: continue
                    t = T[j]; wj = t.wa if kj == 0 else t.wb
                    if not libre and (wj in no.get((w, n), ()) or solo.get((w, n), wj) != wj and w != wj): continue
                    if not libre and ca and (ca[-1][2], w, wj) in noV: continue
                    if fuera:
                        if (j, kj) != (i, k) and num[j, kj] not in mejor: mejor[num[j, kj]] = (l, ca)
                    elif l + L[j] < 170: pila.append((l + L[j], t.n[-1 if kj == 0 else 0], t.wb if kj == 0 else t.wa, us + (j,), ca + ((j, kj, w),)))
            if mejor: break
        sale[num[i, k]] = mejor
    return sale
rumbo = {}
def rum(i, k):   # hacia afuera, a unos 12 m de donde se para
    if (i, k) not in rumbo: q, _ = en(i, k, np.array([R[i, k], min(L[i], R[i, k] + 12)])); d = q[1] - q[0]; rumbo[i, k] = math.atan2(d[1], d[0])
    return rumbo[i, k]
gir = lambda a, b: (b - a + math.pi) % (2 * math.pi) - math.pi
X = {}; menos = collections.Counter()
for c in C:
    s = salidas(c); br = B[c]
    for j, m in s.items():
        a = rum(*br[j]) + math.pi; g = {o: gir(a, rum(*br[o])) for o in m}
        # sin vuelta en U, salvo que no haya otra
        q = {o for o in m if abs(g[o]) < 2.75}; s[j] = {o: m[o] for o in (q or m)}
        if not m: menos['sin salida'] += 1
    X[c] = s
# a una calle de la que ya no se puede salir no se entra
brz = {(i, k): (c, j) for c in C for j, (i, k) in enumerate(B[c])}; quitadas = 0
while True:
    malas = {(i, 1 - k) for c in C for j, m in X[c].items() if not m for i, k in [B[c][j]]}; n = 0
    for i, k in malas:   # se entra a la calle i por su punta k
        if (i, k) in brz:
            c, o = brz[i, k]
            for m in X[c].values(): n += m.pop(o, None) is not None
    quitadas += n
    if not n: break
menos['entradas quitadas'] = quitadas
di('vueltas', sum(len(m) for s in X.values() for m in s.values()), dict(menos))

# ---- quién hace alto y las fases ----
def control(c):
    br, s = B[c], X[c]; ent = sorted(s); ctl, fase, tipo = {}, {}, 0; ring = any(T[i].ring for i, _ in br) or any(T[i].ring for i in D[c]); rango = lambda j: T[br[j][0]].cl - (.5 if T[br[j][0]].lig else 0)
    sal = {o for m in s.values() for o in m}; pies = len({j for j in range(len(br))})
    cruza = any(abs(math.sin(rum(*br[a]) - rum(*br[b]))) > .6 for a in ent for b in ent if a < b)
    if ring: tipo |= 2
    gr = [j for j in ent if T[br[j][0]].cl > 7]
    if c in semaf and (cruza or len(br) == 2) and not ring or ring and c in semaf and len(ent) > 1: tipo |= 1
    elif not ring and len(gr) > 1 and any(abs(math.sin(rum(*br[a]) - rum(*br[b]))) > .7 for a in gr for b in gr if a < b) and not any(T[i].cl > 9 and T[i].niv for i, _ in br): tipo |= 5
    if tipo & 1:
        # un eje por fase: primero el más norte-sur. Donde se cruzan dos avenidas de doble sentido, cada lado tiene su tiempo
        ejes = []
        if ring:   # en una glorieta con semáforos: un tiempo para los de adentro y otro para los que entran
            for j in ent: ctl[j], fase[j] = SEMAFORO, 0 if T[br[j][0]].ring else 1
            return tipo, ctl, fase
        for j in sorted(ent, key=lambda j: -rango(j)):
            a = rum(*br[j]) % math.pi
            for e in ejes:
                if abs(math.sin(a - e[0])) < .5: e[1].append(j); break
            else: ejes.append([a, [j]])
        ejes.sort(key=lambda e: -abs(math.sin(e[0]))); g = [e[1] for e in ejes]
        if len(g) == 2 and all(len(e) == 2 and all(T[br[j][0]].cl > 7 for j in e) for e in g) and len(br) > 5: g = [[g[0][0]], [g[1][0]], [g[0][1]], [g[1][1]]]
        for f, e in enumerate(g[:4]):
            for j in e: ctl[j], fase[j] = SEMAFORO, f
        for e in g[4:]:
            for j in e: ctl[j], fase[j] = SEMAFORO, 3
        return tipo, ctl, fase
    for j in ent: fase[j] = 0
    if ring:
        for j in ent: ctl[j] = LIBRE if T[br[j][0]].ring else CEDE
        return tipo, ctl, fase
    if len(ent) < 2 or len(sal) < 1: return tipo, {j: LIBRE for j in ent}, fase
    top = max(rango(j) for j in ent); arr = [j for j in ent if rango(j) == top]
    ejes = lambda l: all(abs(math.sin(rum(*br[a]) - rum(*br[b]))) < .5 for a in l for b in l)
    if ejes(arr):
        for j in ent: ctl[j] = LIBRE if j in arr else CEDE if T[br[j][0]].lig or not any(abs(math.sin(rum(*br[j]) - rum(*br[a]))) > .5 for a in arr) else ALTO
    else:
        # calles iguales: en una T manda la que sigue derecho; si se cruzan, uno y uno
        rec = [j for j in arr if any(abs(gir(rum(*br[j]) + math.pi, rum(*br[o]))) < .5 for o in s[j])]
        if rec and len(rec) < len(arr) and ejes(rec):
            for j in ent: ctl[j] = LIBRE if j in rec else ALTO
        else:
            for j in ent: ctl[j] = UNO
    return tipo, ctl, fase
Y = {c: control(c) for c in C}; di('control', collections.Counter(v for t, k, f in Y.values() for v in k.values()), 'semáforos', sum(t & 1 for t, _, _ in Y.values()), 'nuestros', sum(t & 4 > 0 for t, _, _ in Y.values()), 'fases', collections.Counter(max(f.values(), default=0) + 1 for t, _, f in Y.values() if t & 1))

# ---- salida, por losas de 2 km ----
cen = {}
for c in C:
    q = [P[T[i].n[-k]] for i, k in B[c]] + [P[n] for i in D[c] for n in T[i].n]; cen[c] = np.mean(q, 0)
losa = lambda p: (int((p[0] - X0) // LADO), int((Y1 - p[1]) // LADO)); por = collections.defaultdict(list)
for c in C: por[losa(cen[c])].append(c)
orden = sorted(por, key=lambda q: (q[1], q[0])); gid, base, n = {}, {}, 0
for q in orden:
    base[q] = n
    for c in sorted(por[q], key=lambda c: (cen[c][0] // 250, cen[c][1])): gid[c] = n; n += 1
calles = collections.defaultdict(list); brazo = {(i, k): j for c in C for j, (i, k) in enumerate(B[c])}
for i, t in enumerate(T):
    if i not in dentro: calles[losa(cen[quien(t.n[0])])].append(i)
VEL = {5: 20, 6: 30, 7: 40, 8: 50, 9: 60, 10: 70, 11: 80}; vel = lambda t: masde(t.vel) or (40 if t.lig and t.cl > 7 else VEL[t.cl])   # km/h: lo que dice OpenStreetMap o, si no dice, lo usual de esa clase
class Sale:
    def __init__(s): s.b = bytearray()
    def v(s, n):
        n = int(n); assert n >= 0, n
        while n > 127: s.b.append(n & 127 | 128); n >>= 7
        s.b.append(n)
    def z(s, n): n = int(n); s.v(2 * n if n >= 0 else -2 * n - 1)
SAL.mkdir(parents=True, exist_ok=True); [f.unlink() for f in SAL.glob('t*.gz')]; tot, tam, rodeos, H1 = 0, [], 0, hashlib.sha1()
curva = lambda c, i, k: en(i, k, np.array([R[i, k]]))[0][0]
for q in orden:
    s = Sale(); ox, oy = X0 + q[0] * LADO, Y1 - q[1] * LADO - LADO; cs = sorted(por[q], key=lambda c: gid[c]); s.v(len(cs)); x = y = 0; via = []
    for c in cs:
        a, b = round((cen[c][0] - ox) * 8), round((cen[c][1] - oy) * 8); s.z(a - x); s.z(b - y); x, y = a, b; tipo, ctl, fase = Y[c]; s.v(tipo); s.v(len(B[c]))
        for j, (i, k) in enumerate(B[c]):
            s.v(round(R[i, k] * 4)); s.v(ctl.get(j, 7) * 8 + fase.get(j, 0)); s.v(sum(1 << o for o in X[c].get(j, {})))
            # si el camino por las calles de adentro se aparta mucho de la línea directa, se guardan sus puntos
            for o, (l, ca) in X[c].get(j, {}).items():
                if not ca: continue
                pts = [curva(c, i, k)] + [r for j2, kj, _ in ca for r in (PT[j2] if kj == 0 else PT[j2][::-1])] + [curva(c, *B[c][o])]; p = np.array(pts); u = p[-1] - p[0]; l = np.hypot(*u); e = abs(u[0] * (p - p[0])[:, 1] - u[1] * (p - p[0])[:, 0]) / max(l, .1)
                giro = abs(gir(rum(i, k) + math.pi, rum(*B[c][o]))); anillo = any(T[j2].ring for j2, _, _ in ca)
                if anillo or giro < .8 and e.max() > 3.5 or l > 34 and giro > .8: via.append((gid[c] - base[q], j, o, simple(p[1:-1], .6)))
    noms = {n: k for k, (n, _) in enumerate(collections.Counter(masde(T[i].nom) for i in calles[q]).most_common())}; letra = '\n'.join(noms).encode(); s.v(len(letra)); s.b += letra
    s.v(len(calles[q])); u = 0
    for i in sorted(calles[q], key=lambda i: gid[quien(T[i].n[0])]):
        t = T[i]; ca, cb = quien(t.n[0]), quien(t.n[-1]); s.v(gid[ca] - base[q] - u); u = gid[ca] - base[q]; s.z(gid[cb] - gid[ca]); s.v(brazo[i, 0] + 16 * brazo[i, 1]); fl = t.tf is not None and any(t.tf); fb = t.tb is not None and any(t.tb)
        s.v(t.cl - 5 + 8 * t.uno + 16 * t.lig + 32 * t.ring + 64 * t.priv + 128 * (min(1, max(-1, t.niv)) + 1) + 512 * fl + 1024 * fb + 2048 * (abs(t.niv) > 1)); s.v(t.f + 8 * t.b); s.v(round(t.par * 20)); s.v(vel(t) // 5); s.v(noms[masde(t.nom)])
        for l in ([t.tf] if fl else []) + ([t.tb] if fb else []): s.v(sum(v << 3 * j for j, v in enumerate(l)))
        p = np.round((simple(PT[i], .22) - [ox, oy]) * 8).astype(int); s.v(len(p)); a = b = 0
        for g, h in p: s.z(g - a); s.z(h - b); a, b = g, h
    s.v(len(via)); u = 0
    for c, j, o, p in via:
        s.v(c - u); u = c; s.v(j + 16 * o); p = np.round((p - [ox, oy]) * 8).astype(int); s.v(len(p)); a, b = p[0]; s.z(a); s.z(b); rodeos += 1
        for g, h in p[1:]: s.z(g - a); s.z(h - b); a, b = g, h
    z = gzip.compress(bytes(s.b), 9, mtime=0); (SAL / f't{q[0]}-{q[1]}.gz').write_bytes(z); H1.update(z); tam.append(len(z))
idx = {'version': H1.hexdigest()[:8], 'x0': round(float(X0), 2), 'y1': round(float(Y1), 2), 'lado': LADO, 'losas': [[*q, base[q]] for q in orden], 'cruces': len(C)}; (SAL / 'indice.json').write_text(json.dumps(idx, separators=(',', ':')))
di('losas', len(orden), 'KB', sum(tam) // 1024, 'la mayor', max(tam) // 1024, 'rodeos', rodeos, 'brazos de más', sum(len(B[c]) > 15 for c in C))
