"""Las zonas del tandeo y las colonias de la leyenda «Cortes» de /guadalajara-3d.  python3 cortes.py [--check]
Escribe web/capas-3d/cortes.gz (zonas y buscador), cortes-colonias.gz (contornos, se bajan al elegir una colonia) y cortes.json (versión).
Solo biblioteca estándar; no baja nada. Los días NO van aquí: la página los lee de /zones.json.

Sale de web/colonias_siapa.topo.json (el mapa del SIAPA) y de api/data/colonias_mapa.json: las mismas colonias, zonas y partes
de área que las páginas /colonia. Metros de la escena: UTM 13N menos el origen de web/ciudad/indice.json."""
import gzip, hashlib, heapq, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; SAL = REPO / 'web/capas-3d'; sys.path.insert(0, str(REPO / 'pipelines'))
import colonia_pages as cp, mapa_colonias as mc
OX, OY = json.load(open(REPO / 'web/ciudad/indice.json'))['origen']

def escena(lon, lat):
    a, f, k = 6378137., 1 / 298.257222101, .9996; e = f * (2 - f); q = e / (1 - e); p = math.radians(lat); l = math.radians(lon + 105)
    N = a / math.sqrt(1 - e * math.sin(p) ** 2); T = math.tan(p) ** 2; C = q * math.cos(p) ** 2; A = l * math.cos(p)
    M = a * ((1 - e / 4 - 3 * e**2 / 64 - 5 * e**3 / 256) * p - (3 * e / 8 + 3 * e**2 / 32 + 45 * e**3 / 1024) * math.sin(2 * p) + (15 * e**2 / 256 + 45 * e**3 / 1024) * math.sin(4 * p) - 35 * e**3 / 3072 * math.sin(6 * p))
    return (round(k * N * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * q) * A**5 / 120) + 500000 - OX),
            round(k * (M + N * math.tan(p) * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A**4 / 24 + (61 - 58 * T + T * T + 600 * C - 330 * q) * A**6 / 720)) - OY))

topo = json.loads(mc.SRC.read_bytes()); ARCOS = [[escena(*p) for p in a] for a in mc.decode_arcs(topo)]
polis = lambda g: [g['arcs']] if g['type'] == 'Polygon' else g['arcs']
def aro(idx):
    o = []
    for i in idx:
        a = ARCOS[i] if i >= 0 else ARCOS[~i][::-1]; o += a[1:] if o else a
    o = o[:-1] if o[0] == o[-1] else o
    return [p for i, p in enumerate(o) if p != o[i - 1]]
area = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2

def orejas(r):
    """Triángulos de un aro simple, como índices en él."""
    cruz = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    ix = list(range(len(r))); ix = ix if area(r) > 0 else ix[::-1]; t = []
    while len(ix) > 3:
        for k in range(len(ix)):
            i, j, l = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]; a, b, c = r[i], r[j], r[l]; v = cruz(a, b, c)
            if v < 0 or v and any(cruz(a, b, r[m]) >= 0 and cruz(b, c, r[m]) >= 0 and cruz(c, a, r[m]) >= 0 for m in ix if r[m] not in (a, b, c)): continue
            if v: t += [i, j, l]
            del ix[k]; break
        else: sys.exit('cortes.py: un contorno se cruza consigo mismo')
    return t + ix

def orilla(p, aros):
    """Distancia a la orilla: positiva adentro."""
    x, y = p; d = 1e18; si = False
    for r in aros:
        for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: si = not si
            ux, uy = bx - ax, by - ay; k = max(0, min(1, ((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy or 1))); d = min(d, (ax + k * ux - x) ** 2 + (ay + k * uy - y) ** 2)
    return math.sqrt(d) * (1 if si else -1)
def hondo(aros, fino):
    """El punto de adentro más lejos de la orilla, y a cuánto queda."""
    xs, ys = zip(*aros[0]); x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys); s = max(20., min(x1 - x0, y1 - y0) / 2); mejor = (-1e9, 0, 0); cola = []
    def mete(x, y, h):
        nonlocal mejor
        d = orilla((x, y), aros); mejor = max(mejor, (d, x, y)); heapq.heappush(cola, (-d - h * 1.4143, x, y, h, d))
    x = x0 + s / 2
    while x < x1 + s / 2:
        y = y0 + s / 2
        while y < y1 + s / 2: mete(x, y, s / 2); y += s
        x += s
    while cola:
        c, x, y, h, _ = heapq.heappop(cola)
        if -c - mejor[0] <= fino: break
        for i in (-1, 1):
            for j in (-1, 1): mete(x + i * h / 2, y + j * h / 2, h / 2)
    return [round(v) for v in (mejor[1], mejor[2], mejor[0])]

def zonas():
    de = defaultdict(list); Z = []
    for g in topo['objects']['zonas']['geometries']:
        z = g['properties']['z']; v, t, num = [], [], []
        for p in polis(g):
            aros = [aro(r) for r in p]
            for a, r in zip(p, aros):
                b = len(v); v += r; t += [b + i for i in orejas(r)]
                for i in a: de[i if i >= 0 else ~i].append(z)
            num.append(hondo(aros, 40))
        n = sum(area(aro(r)) and abs(area(aro(r))) * (1 if k == 0 else -1) for p in polis(g) for k, r in enumerate(p)); s = [abs(area([v[i] for i in t[k:k + 3]])) for k in range(0, len(t), 3)]
        assert abs(sum(s) - n - 2 * sum(abs(area(aro(r))) for p in polis(g) for r in p[1:])) < 2, z
        L = []
        for p in polis(g):
            for r in p: L.append(len(aro(r)))
        Z.append({'z': z, 'v': [c for p in v for c in p], 'a': L, 't': t, 'num': sorted((q for q in num if q[2] > 250), key=lambda q: -q[2]), 'km2': round(n / 1e6, 1)})
    # cada orilla una vez, con la zona o las dos zonas que separa
    return Z, [[(q + [0])[0], (q + [0])[1], *(c for p in ARCOS[i] for c in p)] for i, q in sorted(de.items())]

def cubre(aros, zs):
    """Qué parte de la colonia, de 0 a 100, queda dentro de los contornos de sus zonas: en el mapa del SIAPA no siempre es toda."""
    dentro = lambda R, x, y: sum((ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax for r in R for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1])) % 2
    xs, ys = zip(*(p for r in aros for p in r)); x0, y0, w, h = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys); n = si = 0
    R = [r for z in zs for r, (a, b, c, d) in AROS[z] if a < x0 + w and c > x0 and b < y0 + h and d > y0]
    for i in range(20):
        for j in range(20):
            x, y = x0 + w * (i + .5) / 20, y0 + h * (j + .5) / 20
            if dentro(aros, x, y): n += 1; si += dentro(R, x, y)
    return round(100 * si / n) if n else 100

AROS = {g['properties']['z']: [(r, (min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r))) for q in polis(g) for r in map(aro, q)] for g in topo['objects']['zonas']['geometries']}

def colonias():
    de, area_, listada = defaultdict(list), cp.shares(), {(mc.fold(c['name']), mc.fold(c['municipio']).removeprefix('SAN PEDRO ')): c['zones'] for c in json.loads(cp.LIST.read_bytes())}
    for g in topo['objects']['colonias']['geometries']: p = g['properties']; de[p['n'], p['m'], p.get('cp', '')] += [[aro(r) for r in q] for q in polis(g)]
    filas = json.loads(cp.COLONIAS.read_bytes()); dire = cp.slugs(filas); muni = sorted({f[1] for f in filas}); C, F = [], []
    for n, m, c, zs in filas:
        P = [[r for r in q if len(r) > 2] for q in de[n, m, c]]; P = [q for q in P if q]; g = max(P, key=lambda q: abs(area(q[0]))); x, y, _ = hondo(g, 12)
        R = round(max(math.hypot(a - x, b - y) for q in P for a, b in q[0])); s = area_[n, m, c]; T = sum(s.values()) or 1; zs = [int(z) for z in zs.split(',') if z]
        lz = listada.get((mc.fold(n), mc.fold(m).removeprefix('SAN PEDRO '))); otra = lz if lz is not None and sorted(lz) != sorted(zs) else 0
        C.append([n, muni.index(m), c, x, y, R, [[z, round(100 * s.get(z, 0) / T)] for z in zs], dire[n, m, c], cubre([r for q in P for r in q], zs) if zs else 0, *([otra] if otra != 0 else [])]); F.append([r for q in P for r in q])
    return muni, C, F

def varint(F):
    b = bytearray()
    def u(n):
        while n > 127: b.append(n & 127 | 128); n >>= 7
        b.append(n)
    zz = lambda n: u(n * 2 if n >= 0 else -n * 2 - 1)
    u(len(F))
    for f in F:
        u(len(f)); x = y = 0
        for r in f:
            u(len(r))
            for a, c in r: zz(a - x); zz(c - y); x, y = a, c
    return bytes(b)

if __name__ == '__main__':
    Z, B = zonas(); muni, C, F = colonias(); pon = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    uno, dos = pon({'zonas': Z, 'bordes': B, 'municipios': muni, 'colonias': C}).encode(), varint(F); v = hashlib.sha256(uno + dos).hexdigest()[:10]
    if '--check' in sys.argv:
        viejo = {n: gzip.decompress((SAL / n).read_bytes()) for n in ('cortes.gz', 'cortes-colonias.gz')}
        if viejo['cortes.gz'] != uno or viejo['cortes-colonias.gz'] != dos or json.load(open(SAL / 'cortes.json'))['version'] != v: sys.exit('web/capas-3d/cortes*: viejo; corre python3 experiments/ciudad-3d/cortes.py')
    else:
        for n, b in (('cortes.gz', uno), ('cortes-colonias.gz', dos)): (SAL / n).write_bytes(gzip.compress(b, 9, mtime=0))
        (SAL / 'cortes.json').write_text(pon({'version': v}) + '\n')
    print(f'{len(Z)} zonas, {len(B)} orillas, {len(C)} colonias, {sum(1 for c in C if not c[6])} sin zona; ' + ', '.join(f'{n} {(SAL / n).stat().st_size / 1000:.0f} KB' for n in ('cortes.gz', 'cortes-colonias.gz')))
    if '--check' not in sys.argv:
        for q in Z: print(q['z'], q['km2'], 'km2', len(q['t']) // 3, 'triángulos', q['num'][:4])
