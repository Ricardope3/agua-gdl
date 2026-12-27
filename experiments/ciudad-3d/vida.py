"""Lo que se mueve y lo que se lee en las calles de /guadalajara-3d: coches, gente, nombres de avenidas, restaurantes, camellones y puentes peatonales.
python3 vida.py [CARPETA] [SALIDA]     CARPETA: ~/Movies/agua-gdl/ciudad-3d/osm-vida (consultas en vida_baja.sh); SALIDA: web/capas-3d. No baja nada, pero ocupa node y web/ciudad/ (eje.py). Minuto y medio.
--lista deja en SALIDA/corridas.json lo que se movió al eje pintado (eje.py). --rutas cambia nada más los recorridos: las franjas de calles.gz se quedan como están publicadas, cada una con su número y sus plantas. --nombres cambia nada más cómo se leen los restaurantes, en un segundo.

calles.gz, varint, metros por diez: 1) recorridos de coches: clase, un sentido (1), carriles, gente, avenida + 1, nombre, puntos y (dx, dy); si trae alturas, los decímetros sobre el suelo;
los cruces, (cuántos decímetros después del anterior * 2 + turno del semáforo). 2) franjas: tipo, puntos y (dx, dy, medio ancho). Tipos en TIPOS.
vida.json: avenidas de la leyenda, nombres de las calles, restaurantes y farmacias. modelos.gz: los coches, la banca y el arbusto de KayKit (Kay Lousberg, CC0).
Después corre camellones.mjs como dice el README (con --incorpora, --angosta y --deja, dos veces): quita de calles.gz los camellones que quedarían encima de un carril."""
import collections, gzip, hashlib, json, math, multiprocessing, re, struct, subprocess, sys, types
from pathlib import Path
import duckdb, numpy as np
from scipy.spatial import cKDTree
AQUI = Path(__file__).resolve().parent; REPO = AQUI.parents[1]; sys.path[:0] = [str(AQUI), str(AQUI / 'hitos'), str(REPO / 'experiments/animacion/terreno-pintado')]
from calles import CLASE, partes, utm
from eje import corre_al_eje
from nombres import restaurante
RUTAS = '--rutas' in sys.argv; a = [q for q in sys.argv[1:] if q not in ('--rutas', '--lista', '--nombres')]; ORI = Path(a[0] if a else '~/Movies/agua-gdl/ciudad-3d/osm-vida').expanduser(); SAL = Path(a[1]) if len(a) > 1 else REPO / 'web/capas-3d'; MAPA = Path('~/Movies/agua-gdl/mapa-pintado/ciudad').expanduser()
IDX = json.load(open(REPO / 'web/ciudad/indice.json')); O = np.array(IDX['origen']); d = IDX['denso']; X0, X1, Y0, Y1 = d['x'] + 40, d['x'] + d['w'] * d['c'] - 40, d['y'] - d['h'] * d['c'] + 40, d['y'] - 40
MEDIO = {'motorway': 5.7, 'trunk': 5.55, 'primary': 5.4, 'secondary': 5.25, 'tertiary': 3.6}   # medio ancho con que el visor pinta la calle («ANCHO»)
def pts(lon, lat): return np.asarray(utm(np.asarray(lat, float), np.asarray(lon, float))) - O
osm = lambda n: json.load(open(ORI / f'{n}.json'))['elements']
def uno(q): c = q.get('center') or q.get('bounds') and {'lat': (q['bounds']['minlat'] + q['bounds']['maxlat']) / 2, 'lon': (q['bounds']['minlon'] + q['bounds']['maxlon']) / 2} or q; return pts([c['lon']], [c['lat']])[0]
def linea(q): g = q['geometry']; return pts([p['lon'] for p in g], [p['lat'] for p in g])
largo = lambda p: float(np.hypot(*np.diff(p, axis=0).T).sum())
dentro = lambda p: (p[..., 0] > X0) & (p[..., 0] < X1) & (p[..., 1] > Y0) & (p[..., 1] < Y1)
def densa(p, paso):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], max(2, int(s[-1] / paso) + 1)); return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
def simple(p, tol):
    if len(p) < 3: return p
    u = p[-1] - p[0]; L = np.hypot(*u); q = p - p[0]; e = np.abs(q[:, 0] * u[1] - q[:, 1] * u[0]) / L if L > .1 else np.hypot(*q.T); i = int(e.argmax())
    return np.r_[simple(p[:i + 1], tol)[:-1], simple(p[i:], tol)] if e[i] > tol else np.r_[p[:1], p[-1:]]

TIPOS = ['camellón', 'Chapultepec', 'Chapalita', 'López Mateos', 'puente peatonal', 'andador de piedra']
# las avenidas de la leyenda: cómo se leen y qué nombres de OpenStreetMap las forman
AVENIDAS = [('Vías rápidas', [('Periférico', r'^Anillo Periférico'), ('Lázaro Cárdenas', r'^Calzada Lázaro Cárdenas'), ('López Mateos', r'López Mateos (Sur|Norte)'), ('González Gallo', r'González Gallo'), ('Carretera a Tepic', r'^Carretera Guadalajara - Tepic'), ('Carretera a Chapala', r'^Carretera Guadalajara - Entronque Jocotepec|^Carretera a Chapala|^Carretera Guadalajara - Chapala')]),
    ('Centro y poniente', [('Vallarta', r'Ignacio L\. Vallarta'), ('Hidalgo', r'^Avenida Hidalgo$'), ('Juárez', r'^Avenida Juárez$'), ('Alcalde', r'Fray Antonio Alcalde|Paseo Fray Alcalde'), ('16 de Septiembre', r'^Avenida 16 de Septiembre$'), ('Chapultepec', r'^Avenida Chapultepec$'), ('México', r'^Avenida México$'), ('Américas', r'^Avenida de las Américas$'), ('Enrique Díaz de León', r'Enrique Díaz de León'), ('Federalismo', r'Federalismo'), ('Niños Héroes', r'^Avenida Niños Héroes'), ('Guadalupe', r'^Avenida Guadalupe$'), ('Tepeyac', r'^Avenida Tepeyac$'), ('Mariano Otero', r'^Avenida Mariano Otero'), ('Patria', r'^Avenida (de la )?Patria'), ('Acueducto', r'^Avenida Acueducto'), ('Ávila Camacho', r'^Avenida Manuel Ávila Camacho'), ('Laureles', r'Laureles$'), ('Unión', r'^Avenida Unión$')]),
    ('Oriente y sur', [('Calzada Independencia', r'^Calzada Independencia'), ('Javier Mina', r'^Avenida Francisco Javier Mina$'), ('Revolución', r'^Avenida Revolución$'), ('Circunvalación', r'^(Avenida )?Circunvalaci[oó]n'), ('8 de Julio', r'8 de Julio$'), ('Cruz del Sur', r'Cruz del Sur$'), ('Colón', r'^Avenida Cristóbal Colón$'), ('Río Nilo', r'^Avenida Río Nilo$'), ('Tonalá', r'^Avenida Tonalá$'), ('Tonaltecas', r'Tonaltecas'), ('Plutarco Elías Calles', r'Plutarco Elías Calles')])]
PLANAS = [(n, re.compile(q)) for _, l in AVENIDAS for n, q in l]
cual = lambda n: next((i + 1 for i, (_, q) in enumerate(PLANAS) if q.search(n)), 0)
def letrero(n):   # como lo pondría un mapa
    n = re.sub(r'^Anillo Periférico (\w+) Manuel Gómez Morín$', r'Periférico \1', n)
    for a, b in (('Avenida Adolfo ', 'Av. '), ('Avenida ', 'Av. '), ('Calzada ', 'Calz. '), ('Boulevard ', 'Blvd. '), ('Prolongación ', 'Prol. '), ('Carretera ', 'Carr. '), ('Gobernador ', ''), ('Doctor ', 'Dr. '), ('Autopista ', 'Aut. '), ('Calle ', '')): n = n.replace(a, b)
    return n

# ---- restaurantes y farmacias ----
def puntos(l): l = sorted({(n, *np.round(p).astype(int).tolist()) for n, p in l}); return [c for c in l if dentro(np.array(c[1:]))]
# «Carera 1» y «Carera 2», en el CUCEA, van fuera: OpenStreetMap los escribe así y no se pudo confirmar
comida = puntos((re.sub(r'\s+', ' ', q['tags']['name']).strip(), uno(q)) for q in osm('comida')); comida = [c for c in comida if len(c[0]) < 34 and not c[0].startswith('Carera ')]; Tc = cKDTree(np.array([c[1:] for c in comida]))
# lo que se lee: escritos parejo, sin claves de sucursal y sin el mismo dos veces en la misma puerta
letras = []
for n, x, y in comida:
    n = restaurante(n)
    if not re.search(r'\bsuc\b.*\d', n, re.I) and n.lower() not in ('restaurante', 'fonda', 'taquería', 'cenaduría', 'dulcería') and not any(m.lower() == n.lower() and math.hypot(x - u, y - v) < 25 for m, u, v in letras): letras.append((n, x, y))
if '--nombres' in sys.argv:
    J = json.loads((SAL / 'vida.json').read_text()); J['comida'] = letras; J['version'] = hashlib.sha1(json.dumps(J).encode()).hexdigest()[:10]
    (SAL / 'vida.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':'))); print('restaurantes', len(letras), 'versión', J['version']); sys.exit()
simis = json.loads((SAL / 'vida.json').read_text())['simis']   # los pone simis.py, que se corre después de hornear la ciudad

# ---- recorridos: los tramos seguidos de la misma avenida se unen, para que los coches no aparezcan ni se borren en cada esquina ----
vias = collections.defaultdict(list); ejes, redondas = [], []
def carriles(t, c, un):
    m = re.match(r'\d+', t.get('lanes', '')); return max(1, min(4, int(m[0]) if m else {'motorway': 3, 'trunk': 3, 'primary': 3, 'secondary': 2}.get(c, 1) * (1 if un else 2)))
for w in osm('avenidas'):
    t = w['tags']; c = t['highway']; p = linea(w); un = t.get('oneway') == 'yes' or c == 'motorway' or t.get('junction') == 'roundabout'
    if t.get('oneway') == '-1': p, un = p[::-1], True
    if t.get('tunnel') in ('yes', 'building_passage') or not dentro(p).all(): continue
    k = carriles(t, c, un); vias[(c, un, t['name'])].append((p, k)); ejes.append((c, un, t['name'], k, p)); redondas.append(t.get('junction') in ('roundabout', 'circular'))
def une(ps):
    ini = collections.defaultdict(list); k = lambda q: (round(q[0], 1), round(q[1], 1))
    for i, (p, _) in enumerate(ps): ini[k(p[0])].append(i)
    fines = {k(p[-1]) for p, _ in ps}; usado = set(); r = []
    for i in sorted(range(len(ps)), key=lambda i: k(ps[i][0][0]) in fines):
        if i in usado: continue
        usado.add(i); s = [ps[i]]
        while True:
            p = s[-1][0]; u = p[-1] - p[-2]; s2 = [(float(np.dot(u, ps[j][0][1] - ps[j][0][0]) / (np.hypot(*u) * np.hypot(*(ps[j][0][1] - ps[j][0][0])) + 1e-9)), j) for j in ini[k(p[-1])] if j not in usado]
            if not s2 or max(s2)[0] < .2: break
            j = max(s2)[1]; usado.add(j); s.append(ps[j])
        r.append((np.concatenate([s[0][0]] + [q[1:] for q, _ in s[1:]]), round(float(np.average([c for _, c in s], weights=[largo(q) + .1 for q, _ in s])))))
    return r
for m in ('mathutils', 'mathutils.geometry'): sys.modules.setdefault(m, type(sys)(m))   # el modelo del puente se importa solo por sus medidas, sin Blender
sys.modules['mathutils'].Vector = sys.modules['mathutils.geometry'].tessellate_polygon = tuple
from puente import tierra, zp, U, GIRO, CENTRO   # el tablero del Puente Matute Remus va arriba del suelo
GR = math.radians(GIRO)
def tablero(p):
    q = p - np.array(CENTRO); x, y = q[:, 0] * math.cos(GR) + q[:, 1] * math.sin(GR) + U, -q[:, 0] * math.sin(GR) + q[:, 1] * math.cos(GR)
    return np.where((abs(y) < 14) & (x > -430) & (x < 516), [max(0, zp(v) - tierra(v)) for v in x], 0.)
rec, enteros = [], []   # clase, un sentido, carriles, gente, avenida, puntos, alturas; y los puntos sin simplificar
for (c, un, n), ps in sorted(vias.items(), key=lambda q: q[0]):
    for p, k in une(ps):
        if largo(p) < 60: continue
        alto = None; enteros.append(p)
        if n == 'Calzada Lázaro Cárdenas' and c == 'motorway' and tablero(q := densa(p, 12)).any(): p, alto = q, tablero(q)
        else: p = simple(p, .35)
        gente = 0 if c in ('motorway', 'trunk') else min(9, round(float(np.mean([len(v) for v in Tc.query_ball_point(densa(p, 60), 90)])) * 2.2))
        rec.append((CLASE[c], int(un), k, gente, cual(n), np.round(p, 1), alto, n))

# hay varias «Avenida Juárez» o «Avenida Hidalgo» en la zona: para la leyenda queda el tramo seguido más largo
for k in range(1, len(PLANAS) + 1):
    mis = [r for r in rec if r[4] == k]; Q = [cKDTree(densa(r[5], 60)) for r in mis]; grupo = list(range(len(mis)))
    for i in range(len(mis)):
        for j in range(i):
            if grupo[i] != grupo[j] and Q[i].count_neighbors(Q[j], 420): a, b = grupo[i], grupo[j]; grupo = [b if g == a else g for g in grupo]
    peso = collections.Counter()
    for g, r in zip(grupo, mis): peso[g] += largo(r[5])
    for g, r in zip(grupo, mis):
        if g != peso.most_common(1)[0][0]: rec[next(i for i, q in enumerate(rec) if q is r)] = (*r[:4], 0, *r[5:])

# ---- al eje pintado: cada vía de OpenStreetMap se acomoda sola, sobre la calle de su sentido, y luego se corren los recorridos ya unidos (eje.py) ----
LEJOS, SIN, QUIEBRES = [], [], []
def al_eje():
    llave = lambda q: (round(float(q[0]), 2), round(float(q[1]), 2)); num, X, V = {}, [], []
    for (c, un, n, k, p), red in zip(ejes, redondas):
        v = types.SimpleNamespace(n=[num.setdefault(llave(q), len(num)) for q in p], cl=CLASE[c], uno=un, ring=red, nom=n, niv=int(n == 'Calzada Lázaro Cárdenas' and c == 'motorway' and tablero(densa(p, 12)).any()))
        V.append(v)
    X = np.array(list(num)); D, sin = corre_al_eje(X, V, sentido=True); SIN.extend((v.nom, v.cl, *q) for v, *q in sin)
    for i, (r, p) in enumerate(zip(rec, enteros)):
        d = np.array([D.get(num[llave(q)], (0, 0)) for q in p])
        if r[6] is not None or not d.any(): continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], int(s[-1] / 8) + 2); en = lambda t, d: np.c_[np.interp(t, s, d[:, 0]), np.interp(t, s, d[:, 1])]; o = en(t, d); brinca = lambda: np.hypot(*np.diff(o, axis=0).T) > 1; antes = int(brinca().sum())
        for _ in range(40):   # donde dos vías se juntan torcidas, el quiebre se reparte en unos 60 metros
            b = np.flatnonzero(brinca())
            if not len(b): break
            z = np.zeros(len(t), bool)
            for j in b: z[max(1, j - 3):min(len(t) - 1, j + 5)] = True
            m = np.pad(o, ((1, 1), (0, 0)), 'edge'); o[z] = ((m[:-2] + 2 * m[1:-1] + m[2:]) / 4)[z]
        if antes: QUIEBRES.append((i, r[7], antes, int(brinca().sum()))); u = np.unique(np.r_[s, t]); q = en(u, p) + np.c_[np.interp(u, t, o[:, 0]), np.interp(u, t, o[:, 1])]
        else: q = p + d
        h = np.hypot(*o.T); j = int(h.argmax()); LEJOS.append((round(float(h[j]), 1), i, r[7], r[0], r[1], round(float((h > .5).mean() * s[-1])), en(t[j:j + 1], p)[0].round().astype(int).tolist())); rec[i] = (*r[:5], np.round(simple(q, .35), 1), *r[6:])
if __name__ == '__main__': al_eje()

# ---- cruces: en el dibujo todo va al ras, así que cada cruce lleva semáforo, menos arriba del Puente Matute Remus ----
def dir_(p): u = np.gradient(p, axis=0); return u / (np.hypot(*u.T)[:, None] + 1e-9)
D = [densa(r[5], 4) for r in rec]; DS = np.concatenate([np.linspace(0, largo(r[5]), len(p)) for r, p in zip(rec, D)]); DE = np.concatenate([np.full(len(p), i) for i, p in enumerate(D)]); DU = np.concatenate([dir_(p) for p in D]); DP = np.concatenate(D)
pares = cKDTree(DP).query_pairs(4, output_type='ndarray'); pares = pares[DE[pares[:, 0]] != DE[pares[:, 1]]]; co = abs((DU[pares[:, 0]] * DU[pares[:, 1]]).sum(1)); pares = pares[co < math.cos(math.radians(28))]; pares = pares[np.argsort(np.hypot(*(DP[pares[:, 0]] - DP[pares[:, 1]]).T))]
alt = np.concatenate([np.zeros(len(p)) if r[6] is None else np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r[6])), r[6]) for r, p in zip(rec, D)]); cruces = [[] for _ in rec]; LR = [largo(r[5]) for r in rec]
for i, j in pares:   # primero los más pegados: un cruce por cada par de recorridos y lugar. El que va más de norte a sur pasa en el turno 0
    if alt[i] > 2 or alt[j] > 2: continue
    ns = abs(DU[i, 1]) > abs(DU[j, 1])
    for k, t in ((i, 0 if ns else 1), (j, 1 if ns else 0)):
        c = cruces[DE[k]]; q = DS[k]
        if 14 < q < LR[DE[k]] - 3 and not any(abs(q - x) < 9 for x, _ in c): c.append((round(float(q), 1), t))
def junta(c):   # los cruces pegados (dos calzadas) son una sola parada
    o = []
    for s, t in sorted(c):
        if not o or s - o[-1][0] > 34: o.append((s, t))
    return o
cruces = [junta(c) for c in cruces]

# ---- camellones: entre dos calzadas paralelas, lejos de lo que cruza ----
medio = lambda c, k: min(MEDIO[c], k * 1.6 + .35)
EJ = [(n, medio(c, k), densa(p, 3)) for c, un, n, k, p in ejes if un and (c != 'tertiary' or cual(n))]
PT = np.concatenate([p for *_, p in EJ]); PW = np.concatenate([np.full(len(p), w) for _, w, p in EJ]); PE = np.concatenate([np.full(len(p), i) for i, (*_, p) in enumerate(EJ)])
PD = np.concatenate([dir_(p) for *_, p in EJ]); TT = cKDTree(PT)
otras = []
for c, gg in duckdb.connect().execute(f"select class, g from '{MAPA}/calles.parquet'").fetchall():
    if CLASE.get(c, 0) < 6: continue
    t, ps = partes(bytes(gg)); otras += [densa(pts(l[:, 0], l[:, 1]), 3) for l in ps if t == 2 and len(l) > 1]
OT = np.concatenate(otras); OD = np.concatenate([dir_(p) for p in otras]); TO = cKDTree(OT)
def camellon(e):
    n, w, p = EJ[e]; u = dir_(p); iz = np.c_[-u[:, 1], u[:, 0]]; fila, sal = [], []
    for i in range(len(p)):
        m = h = None; J = np.array(TT.query_ball_point(p[i], 42), int); J = J[PE[J] != e]
        if len(J):
            v = PT[J] - p[i]; f = v @ iz[i]; d = PD[J] @ u[i]; si = (abs(v @ u[i]) < 2.2) & (f > 1) & (abs(d) > .93); J, f = J[si], f[si]
            if len(J):
                k = int(f.argmin()); an = (f[k] - w - PW[J[k]]) / 2
                if an > .6: m = p[i] + iz[i] * (w + an)
        if m is not None:
            J = np.array(TO.query_ball_point(m, an + 9), int); cruza = abs(OD[J] @ u[i]) < .8
            if not (cruza & (np.hypot(*(OT[J] - m).T) < an + 6)).any(): h = (*m, min(an, 13))
        if h: fila.append(h)
        if (h is None or i == len(p) - 1) and fila:
            if len(fila) > 4: sal.append((n, np.array(fila)))
            fila = []
    return sal
if __name__ == '__main__':
    with multiprocessing.get_context('fork').Pool(8) as P: cam = [q for l in P.map(camellon, range(0 if RUTAS else len(EJ)), 32) for q in l]
    # cada camellón sale dos veces, una por calzada: queda el primero
    franjas, T = [], None
    for n, f in sorted(cam, key=lambda q: -len(q[1])):
        if T is not None:
            f = f[T.query(f[:, :2])[0] > 4]
            if len(f) < 5 or np.hypot(*np.diff(f[:, :2], axis=0).T).max() > 9: continue
        tipo = 1 if n == 'Avenida Chapultepec' else 3 if 'López Mateos' in n else 2 if -6700 < f[0, 0] < -4500 and -1300 < f[0, 1] < 500 and re.search('Guadalupe|Tepeyac|San Ignacio|Niños', n) else 0
        an = np.convolve(np.pad(f[:, 2], 2, 'edge'), np.ones(5) / 5, 'valid'); f[:, 2] = np.minimum(an, f[:, 2]); q = simple(f[:, :2], .3); k = cKDTree(f[:, :2]).query(q)[1]
        franjas.append((tipo, np.c_[q, f[k, 2]])); viejos = f[:, :2] if T is None else np.r_[viejos, f[:, :2]]; T = cKDTree(viejos)
    # lo peatonal del centro: el Paseo Alcalde es un polígono, se le saca el eje; las demás calles traen su línea
    for q in osm('peatonal'):
        t = q['tags']; n = t.get('name', '')
        if t.get('highway') == 'footway' and t.get('bridge'):
            p = linea(q)
            if 14 < largo(p) < 260 and dentro(p).all(): franjas.append((4, np.c_[p, np.full(len(p), 1.3)]))
        elif t.get('highway') == 'pedestrian' and re.search('Alcalde|16 de Septiembre|Morelos|Calle Colón', n):
            p = linea(q)
            if t.get('area') == 'yes':
                o = []; A, B = p, np.roll(p, -1, 0)
                for y in np.arange(p[:, 1].min() + 60, p[:, 1].max() - 4, 12):
                    c = (A[:, 1] <= y) != (B[:, 1] <= y); x = np.sort(A[c, 0] + (y - A[c, 1]) / (B[c, 1] - A[c, 1]) * (B[c, 0] - A[c, 0])).reshape(-1, 2); x = x[np.ptp(x, 1) > 3]
                    if len(x): m = x.mean(1); i = int(abs(m - (o[-1][0] if o else m[0])).argmin()); o.append((m[i], y, min(8, np.ptp(x[i]) / 2)))
                franjas.append((5, np.array(o)))
            else: franjas.append((5, np.c_[p, np.full(len(p), 6. if 'Sept' in n or 'Alc' in n else 4.)]))

    # ---- nombres, tal como se leen en el mapa ----
    nombres = sorted({letrero(r[7]) for r in rec}); DE = {n: i for i, n in enumerate(nombres)}
    # ---- leyenda: dónde se para la cámara para ver la avenida completa ----
    ley, k = [], 0
    for grupo, l in AVENIDAS:
        fila = []
        for n, _ in l:
            k += 1; p = np.concatenate([densa(r[5], 30) for r in rec if r[4] == k] or [np.zeros((0, 2))])
            if len(p) < 2: print('sin tramos:', n); continue
            lo, hi = p.min(0), p.max(0); m = (lo + hi) / 2; e = np.linalg.eigh(np.cov((p - m).T)); u = e[1][:, 1]; fila.append([n, k, *np.round(m).astype(int).tolist(), round(float(np.ptp((p * u).sum(1)))), round(math.degrees(math.atan2(u[0], u[1])) % 180)])
        ley.append([grupo, fila])

    # ---- a los archivos ----
    o = bytearray()
    def v(n):
        while n > 127: o.append(n & 127 | 128); n >>= 7
        o.append(n)
    zz = lambda n: v(2 * n if n >= 0 else -2 * n - 1)
    def camino(p, *mas):
        p = np.round(p * 10).astype(int).tolist(); v(len(p)); a = b = 0
        for i, (x, y) in enumerate(p):
            zz(x - a); zz(y - b); a, b = x, y
            for m in mas: v(round(m[i]))
    v(len(rec))
    for (c, un, k, gente, av, p, alto, n), cr in zip(rec, cruces):
        v(c); v(un | (alto is not None) << 1); v(k); v(gente); v(av); v(DE[letrero(n)]); camino(p, *([] if alto is None else [alto * 10])); v(len(cr)); a = 0
        for s, t in cr: s = round(s * 10); v((s - a) * 2 + t); a = s
    J = dict(avisos=[[n, c, m, q] for n, c, m, q in SIN], quiebres=QUIEBRES, lejos=sorted((q for q in LEJOS if q[0] >= .1), reverse=True)); (SAL / 'corridas.json').write_text(json.dumps(J, ensure_ascii=False)) if '--lista' in sys.argv else None
    print('corridos al eje', sum(q[0] >= .5 for q in LEJOS), 'recorridos medio metro o más,', round(sum(q[5] for q in LEJOS) / 1000, 1), 'km; sin línea de su sentido', len(SIN), '; con quiebres', len(QUIEBRES), 'y quedan', sum(q[3] for q in QUIEBRES))
    if RUTAS:   # las franjas, tal cual están
        assert nombres == json.loads((SAL / 'vida.json').read_text())['nombres'], 'cambiaron los nombres de las avenidas: córrelo entero, sin --rutas'
        b = gzip.decompress((SAL / 'calles.gz').read_bytes()); i = 0
        def lee():
            global i; n, m = 0, 1
            while True:
                q = b[i]; i += 1; n += (q & 127) * m; m *= 128
                if q < 128: return n
        for _ in range(lee()):
            lee(); f = lee(); [lee() for _ in range(4)]; [lee() for _ in range(lee() * (3 if f & 2 else 2))]; [lee() for _ in range(lee())]
        z = gzip.compress(bytes(o) + b[i:], 9, mtime=0); (SAL / 'calles.gz').write_bytes(z); J = json.loads((SAL / 'vida.json').read_text()); J['version'] = hashlib.sha1(z).hexdigest()[:10]; (SAL / 'vida.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':'))); print('sólo los recorridos;', len(z), 'bytes, versión', J['version']); sys.exit()
    v(len(franjas))
    for t, f in franjas: v(t); camino(f[:, :2], f[:, 2] * 10)
    (SAL / 'calles.gz').write_bytes(gzip.compress(bytes(o), 9, mtime=0))

    # modelos: vértices en milímetros, color, y si es la pintura del coche (para que cada uno salga de otro color)
    M = ORI / 'kaykit/m'; px = lambda: subprocess.run(['ffmpeg', '-v', 'error', '-i', str(M / 'citybits_texture.png'), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    tex = np.frombuffer(px(), np.uint8).reshape(1024, 1024, 3); b = bytearray(); mods = []
    for n, esc in (('car_sedan', 4.75), ('car_hatchback', 4.75), ('car_stationwagon', 4.75), ('car_taxi', 4.75), ('bench', 4.6), ('bush', 3.4)):
        G = json.load(open(M / f'{n}.gltf')); B = (M / G['buffers'][0]['uri']).read_bytes()
        def acc(i, c): A = G['accessors'][i]; V = G['bufferViews'][A['bufferView']]; return np.frombuffer(B, {5126: '<f4', 5123: '<u2', 5125: '<u4'}[A['componentType']], A['count'] * c, V.get('byteOffset', 0) + A.get('byteOffset', 0)).reshape(-1, c)
        vs, tri = {}, []
        for N in G['nodes']:
            if 'mesh' not in N: continue
            for q in G['meshes'][N['mesh']]['primitives']:
                P0 = acc(q['attributes']['POSITION'], 3) + np.array(N.get('translation', (0, 0, 0))); uv = acc(q['attributes']['TEXCOORD_0'], 2); C = tex[np.clip((uv[:, 1] * 1024).astype(int), 0, 1023), np.clip((uv[:, 0] * 1024).astype(int), 0, 1023)].astype(int)
                piso = -.066 if n.startswith('car') else 0
                q3 = np.round(np.c_[P0[:, 2], P0[:, 0], P0[:, 1] - piso] * esc * 1000).astype(int)   # x al frente, y a la izquierda, z arriba
                for t in acc(q['indices'], 1).reshape(-1, 3):
                    fila = []
                    for i in t:
                        c = C[i]; pinta = int(n.startswith('car') and 'wheel' not in N['name'] and np.ptp(c) > 34 and q3[i][2] > 250); k = (*q3[i].tolist(), *(c // 8 * 8).tolist(), pinta); fila.append(vs.setdefault(k, len(vs)))
                    if len(set(fila)) == 3: tri.append(fila)
        mods.append([n, len(vs), len(tri)]); b += np.array([k[:3] for k in vs], '<i2').tobytes() + np.array([k[3:6] + (k[6] * 255,) for k in vs], 'u1').tobytes() + np.array(tri, '<u2').tobytes()
        if len(tri) % 2: b += b'\0\0'
    (SAL / 'modelos.gz').write_bytes(gzip.compress(bytes(b), 9, mtime=0))
    # la orilla del techo del Akron, por juntas: x, y y hacia dónde queda la cancha, para sentar a la afición
    import akron as K
    orilla = [K._r(K.P(j, 0)) for j in range(64)]; dentro_ = [K._r(K.P(j, 10)) for j in range(64)]; akron = [[round(p[0] + K.CENTRO[0], 1), round(p[1] + K.CENTRO[1], 1), round((q[0] - p[0]) / 10, 3), round((q[1] - p[1]) / 10, 3)] for p, q in zip(orilla, dentro_)]
    J = dict(avenidas=ley, nombres=nombres, comida=letras, simis=simis, akron=akron, modelos=mods); J['version'] = hashlib.sha1((SAL / 'calles.gz').read_bytes() + (SAL / 'modelos.gz').read_bytes() + json.dumps(J).encode()).hexdigest()[:10]
    (SAL / 'vida.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')))
    print('recorridos', len(rec), 'km', round(sum(largo(r[5]) for r in rec) / 1000), 'con altura', sum(r[6] is not None for r in rec), 'cruces', sum(map(len, cruces)))
    print('franjas', {TIPOS[t]: (n, round(sum(largo(f[:, :2]) for a, f in franjas if a == t) / 1000, 1)) for t, n in sorted(collections.Counter(t for t, _ in franjas).items())})
    print('nombres', len(nombres), 'restaurantes', len(letras), 'simis', len(simis), 'modelos', mods); print([(n, m) for _, l in ley for n, _, _, _, m, _ in l])
    print({f: (SAL / f).stat().st_size for f in ('calles.gz', 'modelos.gz', 'vida.json')})
