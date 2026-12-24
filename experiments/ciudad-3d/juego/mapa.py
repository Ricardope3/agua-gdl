"""Lo que va debajo de las calles en los mapas del juego de /guadalajara-3d, y su buscador.  python3 mapa.py  (con --check sólo compara)
Lee lo que la página ya publica: web/ciudad (parques y agua), web/capas-3d/trafico (nombres de calles) y web/colonias_siapa.topo.json (colonias, con su zona en el calendario del SIAPA).
Escribe web/juego/mapa.gz y web/juego/calles.gz. Números en varint; los que llevan signo, en zigzag; metros del mapa entre 2.
mapa.gz: anillos por clase (0 parque, 1 panteón o campo de golf, 2 agua): cuántos y, por anillo, puntos y diferencias; el exterior y sus huecos giran al revés (relleno «nonzero»). Líneas de agua (0 canal, 1 río), igual.
  Colonias: largo del texto y nombres, uno por renglón; por colonia x, y (diferencias), radio / 10 m y sus zonas como bits (bit 0: zona 1).
  Los nombres de las colonias vienen sin acentos y en mayúsculas: aquí se escriben con los acentos que esas palabras llevan en los nombres de las calles.
calles.gz: largo del texto y nombres; por nombre, cuántos lugares y, por lugar, colonia + 1 (0: ninguna) y x, y en metros entre 8, contados desde esa colonia."""
import collections, gzip, json, math, re, struct, sys, unicodedata
from array import array
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]; WEB = RAIZ / 'web'; X0, Y1, LS = 645000 - 672000, 2303000 - 2286500, 2000
CORTO = [('Avenida Adolfo ', 'Av. '), ('Avenida ', 'Av. '), ('Calzada ', 'Calz. '), ('Boulevard ', 'Blvd. '), ('Prolongación ', 'Prol. '), ('Carretera ', 'Carr. '), ('Gobernador ', ''), ('Doctor ', 'Dr. '), ('Autopista ', 'Aut. '), ('Calle ', '')]   # como en vida.py y ruta.js

class Sale(bytearray):
    def v(self, n):
        n = int(n)
        while n > 127: self.append(n & 127 | 128); n >>= 7
        self.append(n)
    def z(self, n): n = int(n); self.v(2 * n if n >= 0 else -2 * n - 1)
    def texto(self, t): b = '\n'.join(t).encode(); self.v(len(b)); self += b
def abre(p): return gzip.decompress(p.read_bytes())
def simple(p, tol, fijo=()):
    n = len(p); q = [False] * n; q[0] = q[-1] = True
    for i in fijo: q[i] = True
    f = [i for i in range(n) if q[i]]; pila = list(zip(f, f[1:]))
    while pila:
        a, b = pila.pop()
        if b - a < 2: continue
        (ax, ay), (bx, by) = p[a], p[b]; L = math.hypot(bx - ax, by - ay); m, k = tol, -1
        for i in range(a + 1, b):
            x, y = p[i]; h = abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / L if L > .01 else math.hypot(x - ax, y - ay)
            if h > m: m, k = h, i
        if k > 0: q[k] = True; pila += [(a, k), (k, b)]
    return [p[i] for i in range(n) if q[i]]
def area(r): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2

def trazos(p):
    """Líneas de agua y anillos de una losa, en metros desde su centro (el formato está en calles.py)."""
    b = abre(p); nl, np, nr, nq = struct.unpack_from('<4I', b); o = 16; cl, us = b[o:o + nl], b[o + nl:o + nl + nr]; o += nl + nr; m = nl + nr; cu = [b[o + i] | b[o + m + i] << 8 for i in range(m)]; o += 2 * m
    def col(o, n):
        t = array('h', bytes(x for i in range(n) for x in (b[o + i], b[o + n + i]))); s, r = 0, []
        for d in t: s = (s + d + 32768) % 65536 - 32768; r.append(s / 16)
        return r
    x, y = col(o, np), col(o + 2 * np, np); o += 4 * np; X, Y = col(o, nq), col(o + 2 * nq, nq); L, R, a = [], [], 0
    for c, n in zip(cl, cu[:nl]):
        if c > 13: L.append((c, list(zip(x[a:a + n], y[a:a + n]))))
        a += n
    a = 0
    for u, n in zip(us, cu[nl:]): R.append((u, list(zip(X[a:a + n], Y[a:a + n])))); a += n
    return L, R

def colonias():
    J = json.loads((WEB / 'colonias_siapa.topo.json').read_text()); (sx, sy), (tx, ty) = J['transform']['scale'], J['transform']['translate']; arcos = []
    for a in J['arcs']:
        x = y = 0; r = []
        for dx, dy in a: x += dx; y += dy; r.append(utm(ty + y * sy, tx + x * sx))
        arcos.append(r)
    anillo = lambda q: [p for i in q for p in (arcos[i] if i >= 0 else arcos[~i][::-1])[:-1]]; s = []
    for g in J['objects']['colonias']['geometries']:
        P = g['properties']; ps = [g['arcs']] if g['type'] == 'Polygon' else g['arcs']; rs = [[anillo(q) for q in p] for p in ps]; mayor = max(rs, key=lambda p: abs(area(p[0]))); A = abs(area(mayor[0]))
        s.append((P['n'].strip(), P.get('z') or '', rs, centro(mayor), math.sqrt(A / math.pi)))
    return s
def utm(la, lo):
    a, f, k0 = 6378137., 1 / 298.257223563, .9996; e = f * (2 - f); q = e / (1 - e); p, l = math.radians(la), math.radians(lo + 105); s, c = math.sin(p), math.cos(p); N = a / math.sqrt(1 - e * s * s); T, C, A = (s / c) ** 2, q * c * c, c * l
    M = a * ((1 - e / 4 - 3 * e * e / 64 - 5 * e ** 3 / 256) * p - (3 * e / 8 + 3 * e * e / 32 + 45 * e ** 3 / 1024) * math.sin(2 * p) + (15 * e * e / 256 + 45 * e ** 3 / 1024) * math.sin(4 * p) - 35 * e ** 3 / 3072 * math.sin(6 * p))
    return (k0 * N * (A + (1 - T + C) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * q) * A ** 5 / 120) + 500000 - 672000, k0 * (M + N * math.tan(p) * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A ** 4 / 24 + (61 - 58 * T + T * T + 600 * C - 330 * q) * A ** 6 / 720)) - 2286500)
def dentro(x, y, rs):
    s = False
    for p in rs:
        for r in p:
            j = len(r) - 1
            for i in range(len(r)):
                (ax, ay), (bx, by) = r[i], r[j]
                if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: s = not s
                j = i
    return s
def orilla(x, y, p): return min(math.hypot(x - a[0] - (b[0] - a[0]) * k, y - a[1] - (b[1] - a[1]) * k) for r in p for a, b in zip(r, r[1:] + r[:1]) for k in [max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 or 1)))])
def centro(p):
    """El punto de la colonia más lejos de su orilla, para que su nombre caiga dentro."""
    xs, ys = [q[0] for q in p[0]], [q[1] for q in p[0]]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); m = (-1, (x0 + x1) / 2, (y0 + y1) / 2); w, h = (x1 - x0) / 2, (y1 - y0) / 2
    for paso in range(3):
        c = m[1:]
        for i in range(-3, 4):
            for j in range(-3, 4):
                x, y = c[0] + w * i / 3.5, c[1] + h * j / 3.5
                if dentro(x, y, [p]): d = orilla(x, y, p); m = max(m, (d, x, y))
        w /= 3.5; h /= 3.5
    return m[1:]

def calles(cols):
    """Cada nombre de calle con sus lugares: tramos a menos de 400 m se cuentan como la misma calle."""
    I = json.loads((WEB / 'capas-3d/trafico/indice.json').read_text()); T = collections.defaultdict(list)
    for i, j, _ in I['losas']:
        b = abre(WEB / f'capas-3d/trafico/t{i}-{j}.gz'); p = 0
        def v():
            nonlocal p; n = k = 0
            while True:
                c = b[p]; p += 1; n |= (c & 127) << k; k += 7
                if c < 128: return n
        def z(): n = v(); return -(n + 1) // 2 if n & 1 else n // 2
        for _ in range(v()):
            z(); z(); v()
            for _ in range(v()): v(); v(); v()
        n = v(); noms = b[p:p + n].decode().split('\n'); p += n; ox, oy = I['x0'] + i * LS, I['y1'] - (j + 1) * LS
        for _ in range(v()):
            v(); z(); v(); f = v(); v(); v(); v(); nom = noms[v()]; [v() for k in (0, 1) if f & 512 << k]; x = y = 0; P = []
            for _ in range(v()): x += z(); y += z(); P.append((ox + x / 8, oy + y / 8))
            if nom: T[nom].append(((f & 7) + 5, sum(math.dist(a, c) for a, c in zip(P, P[1:])), P[len(P) // 2] if len(P) > 2 else ((P[0][0] + P[-1][0]) / 2, (P[0][1] + P[-1][1]) / 2)))
    reja = collections.defaultdict(list)
    for k, c in enumerate(cols):
        xs, ys = [q[0] for p in c[2] for q in p[0]], [q[1] for p in c[2] for q in p[0]]
        for a in range(int(min(xs) // 500), int(max(xs) // 500) + 1):
            for d in range(int(min(ys) // 500), int(max(ys) // 500) + 1): reja[a, d].append(k)
    F = collections.defaultdict(list)
    for nom, ts in T.items():
        for a, b in CORTO: nom = nom.replace(a, b)
        F[nom] += ts
    s = []
    for nom, ts in sorted(F.items()):
        gr = []; ts = sorted(ts, key=lambda t: t[2])
        for t in ts:   # une los tramos cercanos
            j = [g for g in gr if any(math.dist(t[2], u[2]) < 400 + (t[1] + u[1]) / 2 for u in g)]; g = [t]
            for q in j: g += q; gr.remove(q)
            gr.append(g)
        ls = []
        for g in sorted(gr, key=lambda g: -sum(t[1] for t in g)):
            L = sum(t[1] for t in g); mx, my = sum(t[2][0] * t[1] for t in g) / L, sum(t[2][1] * t[1] for t in g) / L; t = min(g, key=lambda t: math.dist(t[2], (mx, my))); x, y = t[2]
            ls.append((x, y, max(t[0] for t in g), next((k + 1 for k in reja[int(x // 500), int(y // 500)] if dentro(x, y, cols[k][2])), 0), L))
        s.append((nom, ls))
    return s

MENORES = set('a al con de del e el en la las los o y'.split()); SIGLAS = set('CTM CNOP CROC CTC IMSS INFONAVIT ISSSTE FOVISSSTE SUTAJ UDG FM CFE STASE STUAG'.split()); ABREVIA = {'lic': 'Lic.', 'fracc': 'Fracc.', 'secc': 'Sección', 'pblo': 'Pueblo', 'gral': 'Gral.', 'ing': 'Ing.', 'prof': 'Prof.', 'dr': 'Dr.', 'no': 'No.', 'cd': 'Ciudad', 'col': 'Col.', 'unid': 'Unidad', 'hab': 'Habitacional'}
llano = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t.lower().replace('ñ', '\1')) if not unicodedata.combining(c)).replace('\1', 'ñ')
def acentos(nombres):
    """Cómo se escribe cada palabra: la forma más frecuente en los nombres de las calles."""
    C = collections.defaultdict(collections.Counter)
    for n in nombres:
        for p in re.findall(r"[^\W\d_]+", n): C[llano(p)][p.lower()] += 1
    return {k: c.most_common(1)[0][0] for k, c in C.items()}
def escribe(n, A):
    s = []
    for i, p in enumerate(re.findall(r"[^\W\d_]+|\d+(?:era|er|da|ra|ta|ro|a|o)?\b|\s+|.", re.sub(r'\(\s+', '(', n.strip()), flags=re.I)):
        q = llano(p); antes = ''.join(s).rstrip(); inicio = not antes or antes[-1] == '('
        if re.fullmatch(r'\d+(era|er|da|ra|ta|a)', q): s.append(re.match(r'\d+', q)[0] + '.ª')
        elif re.fullmatch(r'\d+(ro|o)', q): s.append(re.match(r'\d+', q)[0] + '.º')
        elif not q[:1].isalpha(): s.append(p)
        elif len(q) == 1 and n.strip()[sum(map(len, s)) + 1:][:1].isdigit(): s.append(p.upper())
        elif p.upper() in SIGLAS or re.fullmatch(r'[ivx]+', q) and not inicio: s.append(p.upper())
        elif q in ABREVIA and not (q == 'no' and inicio): s.append(ABREVIA[q])
        elif q in MENORES and not inicio: s.append(q)
        else: r = A.get(q) or re.sub('([cs])ion$', r'\1ión', {'juridico': 'jurídico'}.get(q, p.lower())); s.append(r[:1].upper() + r[1:])
    return ''.join(s)

def main():
    cols = sorted(colonias(), key=lambda c: (c[0], c[3])); cs = calles(cols); A = acentos([c[0] for c in cs]); AN, LI = {0: [], 1: [], 2: []}, {0: [], 1: []}; idx = json.loads((WEB / 'ciudad/indice.json').read_text())
    for f in sorted((WEB / 'ciudad').glob('c*.gz')):
        i, j = map(int, f.name[1:-3].split('-')); cx, cy = X0 + i * LS + 1000, Y1 - j * LS - 1000; L, R = trazos(f)
        for u, r in R:
            k = {1: 1, 2: 0, 8: 2}.get(u)
            if k is None or abs(area(r)) < (2500 if k == 2 else 6000): continue
            q = r + r[:1]; o = [n for n, (x, y) in enumerate(q) if max(abs(x), abs(y)) > 999.9]; q = simple(q, 5, o or [len(q) // 2])[:-1]
            if len(q) > 2: AN[k].append([(round((x + cx) / 2), round((y + cy) / 2)) for x, y in q])
        for c, p in L:
            if len(p) > 1: LI[c - 14].append([(round((x + cx) / 2), round((y + cy) / 2)) for x, y in simple(p, 6)])
    s = Sale(); x = y = 0
    def camino(p):
        nonlocal x, y; s.v(len(p))
        for a, b in p: s.z(a - x); s.z(b - y); x, y = a, b
    for g in (AN, LI):
        for k in sorted(g):
            s.v(len(g[k]))
            for p in sorted(g[k]): camino(p)
    s.v(len(cols)); s.texto([escribe(c[0], A) for c in cols]); x = y = 0
    for _, z, _, (cx, cy), r in cols: a, b = round(cx / 2), round(cy / 2); s.z(a - x); s.z(b - y); x, y = a, b; s.v(min(99, round(r / 10))); s.v(sum(1 << int(q) - 1 for q in z.split(',') if q))
    t = Sale(); t.v(len(cs)); t.texto([c[0] for c in cs])
    for _, ls in cs:
        t.v(len(ls))
        for a, b, _, k, _ in ls: ox, oy = (2 * round(v / 2) for v in cols[k - 1][3]) if k else (0, 0); t.v(k); t.z(round((a - ox) / 8)); t.z(round((b - oy) / 8))
    print({k: (len(v), sum(map(len, v))) for k, v in AN.items()}, {k: (len(v), sum(map(len, v))) for k, v in LI.items()}, len(cols), 'colonias,', len(cs), 'nombres de calle en', sum(len(l) for _, l in cs), 'lugares')
    mal = 0
    for n, b in (('mapa.gz', s), ('calles.gz', t)):
        p = WEB / 'juego' / n; z = gzip.compress(bytes(b), 9, mtime=0)
        if '--check' in sys.argv: ok = p.exists() and gzip.decompress(p.read_bytes()) == bytes(b); mal += not ok; print(n, 'al día' if ok else 'NO corresponde: corre mapa.py')
        else: p.write_bytes(z); print(n, len(z) // 1000, 'KB')
    sys.exit(mal)
if __name__ == '__main__': main()
