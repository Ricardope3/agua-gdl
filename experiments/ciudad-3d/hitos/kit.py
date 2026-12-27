"""Piezas para modelar los monumentos de /guadalajara-3d con código: muros con vanos, molduras a inglete, tornos, columnas, balaustradas.
Corre dentro de Blender (usa mathutils). Metros; x al este, y al norte, z arriba. Los contornos van contra el reloj y el afuera queda a la derecha del camino.
Cada superficie es una «carta» plana en metros; «empaca» las acomoda en el atlas. Las copias de «repite» comparten la carta de la primera."""
import contextlib
from math import pi, sin, cos, sqrt, atan2, hypot, radians, ceil
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

def circulo(x, y, r, n=32, g=0): return [(x + r * cos(g + 2 * pi * i / n), y + r * sin(g + 2 * pi * i / n)) for i in range(n)]
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def regular(x, y, ap, n=8, g=None): r = ap / cos(pi / n); return circulo(x, y, r, n, pi / n if g is None else g)   # por su apotema
def bisel(x0, y0, x1, y1, b): return [(x0 + b, y0), (x1 - b, y0), (x1, y0 + b), (x1, y1 - b), (x1 - b, y1), (x0 + b, y1), (x0, y1 - b), (x0, y0 + b)]
def arco(u, z, r, a0, a1, n): return [(u + r * cos(a0 + (a1 - a0) * i / n), z + r * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def vano(tipo, u, z, w, h=0, n=12, f=0):
    """Contorno de un vano en el plano del muro (u a lo largo, z arriba), contra el reloj desde abajo a la izquierda. z: el umbral; en círculo y óvalo, el centro."""
    a, b = u - w / 2, u + w / 2
    if tipo == 'rect': return [(a, z), (b, z), (b, z + h), (a, z + h)]
    if tipo == 'arco': c = z + h - w / 2; return [(a, z), (b, z)] + arco(u, c, w / 2, 0, pi, n)
    if tipo == 'rebajado': f = f or w * .2; r = (w * w / 4 + f * f) / 2 / f; c = z + h - r; t = atan2(z + h - f - c, w / 2); return [(a, z), (b, z)] + arco(u, c, r, t, pi - t, n)
    if tipo == 'ojival': k = f or 1.; r = w * k; c = z + h - sqrt(r * r - (r - w / 2) ** 2); t = atan2(z + h - c, r - w / 2); return [(a, z), (b, z)] + arco(b - r, c, r, 0, t, n // 2) + arco(a + r, c, r, pi - t, pi, n // 2)[1:]
    if tipo == 'circulo': return [(u + w / 2 * cos(2 * pi * i / (2 * n) - pi / 2), z + w / 2 * sin(2 * pi * i / (2 * n) - pi / 2)) for i in range(2 * n)]
    if tipo == 'ovalo': return [(u + w / 2 * cos(pi * i / n - pi / 2), z + h / 2 * sin(pi * i / n - pi / 2)) for i in range(2 * n)]
    raise ValueError(tipo)

class Hito:
    def __init__(s): s.P, s.N, s.C, s.M, s.K = [], [], [], [], []; s.F, s.FM, s.FR = [], [], []; s.cartas, s.mats = [], []; s.T = (1, 0, 0, 1, 0, 0, 0, 1); s.rep = False; s.den = 1.; s.luces = []

    # ---- dónde y qué tan fino ----
    @contextlib.contextmanager
    def en(s, x=0, y=0, z=0, g=0, e=1, espejo=False):
        """Todo lo que se haga adentro va corrido, girado g grados, a escala e; espejo voltea la x."""
        v = s.T; a, b, c, d, tx, ty, tz, k = v; q, w = cos(radians(g)) * e, sin(radians(g)) * e; m = -1 if espejo else 1
        s.T = (a * q * m + b * w * m, -a * w + b * q, c * q * m + d * w * m, -c * w + d * q, tx + a * x + b * y, ty + c * x + d * y, tz + k * z, k * e)
        try: yield s
        finally: s.T = v
    @contextlib.contextmanager
    def fino(s, k):
        v = s.den; s.den = v * k
        try: yield s
        finally: s.den = v
    def _m(s, nombre):
        if nombre not in s.mats: s.mats.append(nombre)
        return s.mats.index(nombre)
    def carta(s): s.cartas.append([1e9, 1e9, -1e9, -1e9, s.den * s.T[7]]); return len(s.cartas) - 1
    def v(s, p, n, c, m, k):
        a, b, d, e, tx, ty, tz, q = s.T; s.P.append((tx + a * p[0] + b * p[1], ty + d * p[0] + e * p[1], tz + q * p[2])); x, y, z = (a * n[0] + b * n[1]) / q, (d * n[0] + e * n[1]) / q, n[2]
        s.N.append((x, y, z)); s.C.append(c); s.M.append(m); s.K.append(k); r = s.cartas[k]; r[0] = min(r[0], c[0]); r[1] = min(r[1], c[1]); r[2] = max(r[2], c[0]); r[3] = max(r[3], c[1]); return len(s.P) - 1
    def f(s, ix, mat): s.F.append(tuple(ix) if s.T[0] * s.T[3] - s.T[1] * s.T[2] > 0 else tuple(reversed(ix))); s.FM.append(mat); s.FR.append(s.rep)
    def repite(s, fn, donde):
        """fn() hace la pieza en el origen; se copia en cada (x, y, z[, escala]). La luz horneada es la de la pieza del medio de la lista."""
        donde = [tuple(q) + (0, 1)[len(q) - 2:] if len(q) < 4 else tuple(q) for q in donde]
        if not donde: return
        i = len(donde) // 2; donde[0], donde[i] = donde[i], donde[0]; x, y, z, e = donde[0]; v0, f0 = len(s.P), len(s.F)
        with s.en(x, y, z, 0, e): fn()
        v1, f1 = len(s.P), len(s.F); a, b, c, d, tx, ty, tz, k = s.T; O = (tx + a * x + b * y, ty + c * x + d * y, tz + k * z); viejo = s.rep; P0 = s.P[v0:v1]
        for x, y, z, q in donde[1:]:
            o = (tx + a * x + b * y, ty + c * x + d * y, tz + k * z); r = q / e; base = len(s.P) - v0; s.P += [(o[0] + (p[0] - O[0]) * r, o[1] + (p[1] - O[1]) * r, o[2] + (p[2] - O[2]) * r) for p in P0]
            for L in (s.N, s.C, s.M, s.K): L += L[v0:v1]
            s.F += [tuple(j + base for j in t) for t in s.F[f0:f1]]; s.FM += s.FM[f0:f1]; s.FR += [True] * (f1 - f0)

    # ---- superficies ----
    def plano(s, pts, mat, huecos=(), org=None):
        """Polígono plano en 3D, contra el reloj visto desde afuera, con huecos."""
        mat = s._m(mat); P = [Vector(p) for p in pts]; n = Vector((0, 0, 0))
        for i, p in enumerate(P): q = P[i - 1]; n += Vector(((q.y - p.y) * (q.z + p.z), (q.z - p.z) * (q.x + p.x), (q.x - p.x) * (q.y + p.y)))
        if n.length < 1e-9: return
        n.normalize(); u = Vector((1, 0, 0)) if abs(n.z) > .97 else Vector((-n.y, n.x, 0)).normalized(); w = n.cross(u); k = s.carta(); H = [[Vector(p) for p in h] for h in huecos]; todo = P + [p for h in H for p in h]
        o = org or (0, 0); vertical = abs(n.z) < .3; ix = [s.v(p, n, (p.dot(u), p.dot(w)), (p.dot(u) - o[0], (p.z if vertical else p.dot(w)) - o[1]), k) for p in todo]
        if len(todo) == 4 and not H: s.f(ix, mat); return
        for a, b, c in tessellate_polygon([P] + H):
            g = (todo[b] - todo[a]).cross(todo[c] - todo[a])
            if g.length > 1e-9: s.f((ix[a], ix[b], ix[c]) if g.dot(n) > 0 else (ix[a], ix[c], ix[b]), mat)
    def tapa(s, c, z, mat, huecos=(), abajo=False): c = [(x, y, z) for x, y in c]; h = [[(x, y, z) for x, y in q] for q in huecos]; s.plano(c[::-1] if abajo else c, mat, h)
    def malla(s, filas, mat, cerrada=False, suave=True, m=None, normales=None):
        """Rejilla de puntos 3D: filas de abajo arriba, cada una con el afuera a la derecha del avance."""
        mat = s._m(mat); k = s.carta(); G = np.array(filas, float); R, C = G.shape[:2]; du = np.linalg.norm(np.diff(G, axis=1), axis=2).max(0); dv = np.linalg.norm(np.diff(G, axis=0), axis=2).max(1); U, W = np.r_[0, np.cumsum(du)], np.r_[0, np.cumsum(dv)]
        if suave and normales is None:
            a = np.gradient(G, axis=1) if C > 2 else np.repeat(np.diff(G, axis=1), 2, 1); b = np.gradient(G, axis=0) if R > 2 else np.repeat(np.diff(G, axis=0), 2, 0)
            if cerrada: a[:, 0] = a[:, -1] = G[:, 1] - G[:, -2]
            normales = np.cross(a, b); L = np.linalg.norm(normales, axis=2, keepdims=True); normales = np.where(L > 1e-9, normales / np.maximum(L, 1e-9), [0, 0, 1])
        mm = m or (lambda i, j, p: (U[j], W[i]))
        if suave:
            ix = [[s.v(G[i, j], normales[i, j], (U[j], W[i]), mm(i, j, G[i, j]), k) for j in range(C)] for i in range(R)]
            for i in range(R - 1):
                for j in range(C - 1): s._cuad(ix[i][j], ix[i][j + 1], ix[i + 1][j + 1], ix[i + 1][j], mat)
        else:
            for i in range(R - 1):
                for j in range(C - 1):
                    q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; n = np.cross(G[i + 1, j + 1] - G[i, j], G[i + 1, j] - G[i, j + 1]); l = np.linalg.norm(n)
                    if l > 1e-9: s._cuad(*[s.v(G[t], n / l, (U[t[1]], W[t[0]]), mm(t[0], t[1], G[t]), k) for t in q], mat)
    def _cuad(s, a, b, c, d, mat):
        p = s.P; ig = lambda i, j: abs(p[i][0] - p[j][0]) + abs(p[i][1] - p[j][1]) + abs(p[i][2] - p[j][2]) < 1e-6
        if ig(a, b): s.f((a, c, d), mat)
        elif ig(c, d): s.f((a, b, c), mat)
        elif ig(b, c): s.f((a, b, d), mat)
        elif ig(d, a): s.f((a, b, c), mat)
        else: s.f((a, b, c, d), mat)

    # ---- cuerpos ----
    def muro(s, a, b, z0, z1, mat, vanos=(), contorno=None):
        """Muro de a a b con el afuera a la derecha. vanos: dicts con tipo, u, z, w, h, n, f (como «vano»), prof, fondo, marco=(ancho, saliente[, material]), jamba. contorno: puntos (u, z) si no es un rectángulo."""
        L = hypot(b[0] - a[0], b[1] - a[1]); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = dy, -dx; p3 = lambda u, z, d=0: (a[0] + dx * u + nx * d, a[1] + dy * u + ny * d, z); hs = []
        for q in vanos:
            c = vano(q['tipo'], q['u'], q['z'], q['w'], q.get('h', 0), q.get('n', 12), q.get('f', 0)); hs.append([p3(*t) for t in c]); pr = q.get('prof', .4); redondo = q['tipo'] in ('circulo', 'ovalo'); fi = [[p3(u, z, -pr) for u, z in c + c[:1]], [p3(u, z) for u, z in c + c[:1]]]
            s._faja(fi[1], fi[0], q.get('jamba', mat))
            if q.get('fondo'): s.plano([p3(u, z, -pr) for u, z in c], q['fondo'], org=(q['u'] + a[0] * dx + a[1] * dy, q['z']))
            if q.get('hojas'):
                with s.en(*p3(q['u'], q['z'], -pr), atan2(dy, dx) * 180 / pi): s.porton(q['w'], q['h'], q['fondo'], q['tipo'] != 'rect', q['hojas'], q.get('filas', 4), q.get('clavos'))
            if q.get('marco'): an, sa, *m = q['marco']; s.moldura([p3(u, z) for u, z in (c if redondo or q.get('cerrado') else c[1:] + c[:1])], (nx, ny, 0), [(0, 0), (0, sa), (an, sa), (an, 0)], m[0] if m else mat, cerrada=redondo or bool(q.get('cerrado')))
        s.plano([p3(u, z) for u, z in (contorno or [(0, z0), (L, z0), (L, z1), (0, z1)])], mat, hs)
    def porton(s, w, h, mat='puerta', arco=False, hojas=2, filas=4, clavos=None, r=.0):
        """Puerta de madera de hojas con tableros realzados; x al centro, z desde el umbral, frente hacia -y. Va sobre un fondo ya puesto."""
        alto = h - (w / 2 if arco else 0); an = w / hojas
        for i in range(hojas):
            x0 = -w / 2 + i * an; e = min(.16, an * .1); s.losa(rect(x0 + .02, .02, x0 + an - .02, alto - .02), -.07, 0, mat, atras=False)
            for j in range(filas):
                a, b = .1 + (alto - .1) * j / filas, .1 + (alto - .1) * (j + 1) / filas - e; q = rect(x0 + e, a + e * .4, x0 + an - e, b); s.losa(q, -.13, -.07, mat, atras=False); q = rect(x0 + e * 1.9, a + e * 1.3, x0 + an - e * 1.9, b - e * .9); s.losa(q, -.17, -.13, mat, atras=False)
                if clavos: s.repite(lambda: s.bola(0, 0, 0, .035, clavos, 5, 3), [(x, -.1, a - e * .3) for x in np.linspace(x0 + .1, x0 + an - .1, 6)])
        if arco:
            R = w / 2 - .03; s.losa(rect(-w / 2, alto - .09, w / 2, alto + .09), -.14, 0, mat, atras=False)
            for k in range(6): a, b = pi * k / 6 + .05, pi * (k + 1) / 6 - .05; q = [(R * .34 * cos(b), alto + .12 + R * .34 * sin(b)), (R * .34 * cos(a), alto + .12 + R * .34 * sin(a)), (R * .93 * cos(a), alto + .05 + R * .93 * sin(a)), (R * .95 * cos((a + b) / 2), alto + .05 + R * .95 * sin((a + b) / 2)), (R * .93 * cos(b), alto + .05 + R * .93 * sin(b))]; s.losa(q, -.1, 0, mat, atras=False)
    def _faja(s, A, B, mat, lado=1):
        """Tira entre dos líneas de puntos (A al frente, B atrás), lisa en las curvas."""
        mat = s._m(mat); A, B = [Vector(p) for p in A], [Vector(p) for p in B]; k = s.carta(); u = 0; ns = []
        for i in range(len(A) - 1): ns.append((A[i + 1] - A[i]).cross(B[i] - A[i]).normalized() if (A[i + 1] - A[i]).length > 1e-6 else Vector((0, 0, 1)))
        for i in range(len(A) - 1):
            l = (A[i + 1] - A[i]).length
            if l < 1e-6: continue
            q = []
            for j, z in ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1)):
                n = ns[i]; o = ns[j - 1] if j == i and i else ns[j] if j > i and j < len(ns) else n; n = (n + o).normalized() if n.dot(o) > .8 else n; p = (B if z else A)[j]; w = (B[j] - A[j]).length * z; x = u + l * (j > i); q.append(s.v(p, n, (x, w), (x, w), k))
            s.f(q, mat); u += l
    def moldura(s, camino, normal, perfil, mat, cerrada=False, adentro=None):
        """Marco sobre un muro: camino 3D contra el reloj alrededor del vano; perfil (hacia afuera del vano, hacia el frente)."""
        mat = s._m(mat); P = [Vector(p) for p in camino]; n = Vector(normal).normalized(); m = len(P); B = []
        for i in range(m):
            t = [(P[(i + 1) % m] - P[i]) if cerrada or i < m - 1 else None, (P[i] - P[i - 1]) if cerrada or i else None]; t = [q.normalized() for q in t if q is not None and q.length > 1e-6]; o = [q.cross(n) for q in t]
            if len(o) == 2: c = o[0] + o[1]; B.append(c / max(.3, 1 + o[0].dot(o[1])))
            else: B.append(o[0])
        L = len(perfil); k = s.carta(); u = 0; vs = np.r_[0, np.cumsum([hypot(perfil[i + 1][0] - perfil[i][0], perfil[i + 1][1] - perfil[i][1]) for i in range(L - 1)])]; pt = lambda i, j: P[i] + B[i] * perfil[j][0] + n * perfil[j][1]
        for i in range(m if cerrada else m - 1):
            e = (i + 1) % m; l = (P[e] - P[i]).length
            if l < 1e-6: continue
            for j in range(L - 1):
                a, b, c, d = pt(i, j), pt(i, j + 1), pt(e, j + 1), pt(e, j); g = (c - a).cross(d - b)
                if g.length < 1e-9: continue
                g.normalize(); s.f([s.v(p, g, (u + l * x, vs[j + y]), (u + l * x, vs[j + y]), k) for p, x, y in ((a, 0, 0), (b, 0, 1), (c, 1, 1), (d, 1, 0))], mat)
            u += l
        if not cerrada:
            for i, r in ((0, 1), (m - 1, -1)): s.plano([pt(i, j) for j in range(L)][::r], s.mats[mat])
    def barrido(s, camino, perfil, mat, cerrado=True, z=0, tapas=True, filo=True, antes=None, luego=None):
        """Moldura a lo largo de un camino horizontal, con esquinas a inglete. perfil: (saliente, z) de abajo arriba. antes, luego: el punto por donde sigue el costado vecino; esa punta se corta a inglete con él y no lleva tapa."""
        im = s._m(mat); m = len(camino); D = []; Q = [Vector((x, y)) for x, y in camino]
        for i in range(m):
            t = [(Q[(i + 1) % m] - Q[i]) if cerrado or i < m - 1 else luego and Vector(luego) - Q[i], (Q[i] - Q[i - 1]) if cerrado or i else antes and Q[i] - Vector(antes)]; o = [Vector((q.y, -q.x)).normalized() for q in t if q is not None]; D.append((o[0] + o[1]) / max(.25, 1 + o[0].dot(o[1])) if len(o) == 2 else o[0])
        L = len(perfil); vs = np.r_[0, np.cumsum([hypot(perfil[j + 1][0] - perfil[j][0], perfil[j + 1][1] - perfil[j][1]) for j in range(L - 1)])]; pt = lambda i, j: (Q[i].x + D[i].x * perfil[j][0], Q[i].y + D[i].y * perfil[j][0], z + perfil[j][1])
        for i in range(m if cerrado else m - 1):
            e = (i + 1) % m; t = Q[e] - Q[i]; l = t.length
            if l < 1e-6: continue
            t /= l; k = s.carta(); o = Vector((t.y, -t.x)); mu = Q[i].dot(t)
            for j in range(L - 1):
                dr, dz = perfil[j + 1][0] - perfil[j][0], perfil[j + 1][1] - perfil[j][1]; h = hypot(dr, dz)
                if h < 1e-6: continue
                n = (o.x * dz / h, o.y * dz / h, -dr / h); q = []
                for a, b in ((i, j), (e, j), (e, j + 1), (i, j + 1)): p = pt(a, b); x = p[0] * t.x + p[1] * t.y; q.append(s.v(p, n, (x, vs[b]), (x, p[2] if abs(dz) > abs(dr) * .3 else vs[b]), k))
                s.f(q, im)
        if not cerrado and tapas:
            for i, r in ((0, 1), (m - 1, -1)):
                if (antes, luego)[i > 0]: continue
                c = [pt(i, j) for j in range(L)]; x, y = Q[i]
                if abs(perfil[-1][0]) > 1e-6: c.append((x, y, z + perfil[-1][1]))
                if abs(perfil[0][0]) > 1e-6: c.append((x, y, z + perfil[0][1]))
                s.plano(c[::r], mat)
    def prisma(s, c, z0, z1, mat, tapa=None, base=None, huecos=()):
        s.barrido(c, [(0, z0), (0, z1)], mat)
        for h in huecos: s.barrido(h[::-1], [(0, z0), (0, z1)], mat)
        if tapa is not False: s.tapa(c, z1, tapa or mat, huecos)
        if base: s.tapa(c, z0, base, huecos, abajo=True)
    def caja(s, x0, y0, z0, x1, y1, z1, mat, tapa=None, base=None): s.prisma(rect(x0, y0, x1, y1), z0, z1, mat, tapa, base)
    def torno(s, perfil, mat, x=0, y=0, z=0, n=24, suave=True, filo=35, g=0, a=None, ex=1, m=None):
        """Sólido de revolución. perfil: (radio, z) de abajo arriba. suave=False: caras planas (prisma de n lados). a: (desde, hasta) en grados si no da la vuelta."""
        im = s._m(mat); a0, a1 = (radians(a[0]), radians(a[1])) if a else (radians(g), radians(g) + 2 * pi); an = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; tr = [(q, r) for q, r in zip(perfil, perfil[1:]) if hypot(r[0] - q[0], r[1] - q[1]) > 1e-6]; nn = [(r[1] - q[1], q[0] - r[0]) for q, r in tr]; nn = [(p / hypot(p, q), q / hypot(p, q)) for p, q in nn]
        grupos = []   # una carta por tramo de radio parecido
        for i, (q, r) in enumerate(tr):
            R = max(q[0], r[0]);
            if grupos and R < 1.8 * grupos[-1][1] and grupos[-1][1] < 1.8 * R: grupos[-1][0].append(i); grupos[-1][1] = max(grupos[-1][1], R)
            else: grupos.append([[i], R])
        cf = cos(radians(filo)); largo = 0
        for ids, R in grupos:
            k = s.carta(); R = max(R, .05)
            for i in ids:
                (r0, z0), (r1, z1) = tr[i]; h = hypot(r1 - r0, z1 - z0); na = nb = nn[i]
                if i and nn[i][0] * nn[i - 1][0] + nn[i][1] * nn[i - 1][1] > cf: na = ((nn[i][0] + nn[i - 1][0]) / 2, (nn[i][1] + nn[i - 1][1]) / 2)
                if i < len(tr) - 1 and nn[i][0] * nn[i + 1][0] + nn[i][1] * nn[i + 1][1] > cf: nb = ((nn[i][0] + nn[i + 1][0]) / 2, (nn[i][1] + nn[i + 1][1]) / 2)
                fila = []
                for r, zz, q, w in ((r0, z0, na, largo), (r1, z1, nb, largo + h)):
                    l = hypot(*q); fila.append([])
                    for j, t in enumerate(an):
                        if suave: fila[-1].append(s.v((x + r * cos(t) * ex, y + r * sin(t), z + zz), (cos(t) * q[0] / l, sin(t) * q[0] / l, q[1] / l), ((t - a0) * R, w), (t * R, z + zz) if not m else m(t, r, zz), k))
                        else:
                            for lado in (-1, 1):
                                if 0 <= j + (lado - 1) // 2 < n: tm = (an[j] + an[j + lado]) / 2; q0 = nn[i]; fila[-1].append(s.v((x + r * cos(t) * ex, y + r * sin(t), z + zz), (cos(tm) * q0[0], sin(tm) * q0[0], q0[1]), ((t - a0) * R, w), (t * R, z + zz) if not m else m(t, r, zz), k))
                A, B = fila
                for j in range(n): a_, b_ = (j, j + 1) if suave else (2 * j, 2 * j + 1); s._cuad(A[a_], A[b_], B[b_], B[a_], im)
                largo += h

    # ---- piezas ----
    def columna(s, x, y, z0, z1, r, mat, orden='toscano', n=16, plinto=True, basa=True, capitel=None):
        """r: radio abajo. El capitel corintio es un cáliz con hojas insinuadas."""
        H = z1 - z0; z = 0; c = capitel or mat
        with s.en(x, y, z0):
            if plinto: s.caja(-1.38 * r, -1.38 * r, 0, 1.38 * r, 1.38 * r, .42 * r, mat); z = .42 * r
            p = [(1.36 * r, z), (1.36 * r, z + .2 * r), (1.22 * r, z + .3 * r), (1.14 * r, z + .42 * r), (1.2 * r, z + .55 * r), (1.02 * r, z + .7 * r)] if basa else [(1. * r, z)]
            hc = {'toscano': .95, 'jonico': .95, 'corintio': 2.3}[orden] * r; zc = H - hc; ab = .3 * r; p += [(1. * r, z + (.85 * r if basa else 0)), (.985 * r, z + (zc - z) * .35), (.92 * r, z + (zc - z) * .72), (.85 * r, zc - .12 * r), (.93 * r, zc - .1 * r), (.93 * r, zc), (.85 * r, zc + .02 * r)]
            s.torno(p, mat, n=n)
            if orden == 'corintio':
                with s.en(0, 0, zc): s.capitel(r * .98, hc, c, 32 if n > 11 else 16)
            else:
                s.torno([(.85 * r, zc), (.88 * r, zc + .3 * hc), (.98 * r, zc + .36 * hc), (1.22 * r, zc + hc - ab)], mat, n=n, filo=20); q = 1.3 * r; s.caja(-q, -q, H - ab, q, q, H, mat, base=mat)
    def pilastra(s, a, b, z0, z1, sale, mat, basa=.5, capitel=.5, vuelo=.1):
        """Resalte entre a y b sobre un muro (afuera a la derecha), con basa y capitel."""
        L = hypot(b[0] - a[0], b[1] - a[1]); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = dy, -dx; c = [(a[0], a[1]), (a[0] + nx * sale, a[1] + ny * sale), (b[0] + nx * sale, b[1] + ny * sale), (b[0], b[1])]
        s.barrido(c, [(0, z0), (0, z1)], mat, cerrado=False, tapas=False); s.tapa(c, z1, mat)
        if basa: s.barrido(c, [(0, z0), (vuelo * 1.3, z0), (vuelo * 1.3, z0 + basa * .55), (vuelo * .5, z0 + basa * .7), (vuelo * .5, z0 + basa * .85), (0, z0 + basa)], mat, cerrado=False)
        if capitel: s.barrido(c, [(0, z1 - capitel), (vuelo * .5, z1 - capitel * .85), (vuelo * .5, z1 - capitel * .6), (vuelo, z1 - capitel * .45), (vuelo * 1.5, z1 - capitel * .2), (vuelo * 1.5, z1), (0, z1)], mat, cerrado=False)
    def cornisa(s, camino, z, h, vuelo, mat, cerrado=True, denticulos=0):
        """Arquitrabe corto, friso y cornisa volada."""
        p = [(0, 0), (.12 * vuelo, 0), (.12 * vuelo, .18 * h), (.2 * vuelo, .2 * h), (.2 * vuelo, .26 * h), (.06 * vuelo, .28 * h), (.06 * vuelo, .58 * h), (.25 * vuelo, .64 * h), (.3 * vuelo, .72 * h), (.85 * vuelo, .74 * h), (.85 * vuelo, .86 * h), (vuelo, .95 * h), (vuelo, h), (0, h + .04 * vuelo)]
        s.barrido(camino, p, mat, cerrado, z)
        if denticulos:
            m = len(camino); d = denticulos
            for i in range(m if cerrado else m - 1):
                a, b = camino[i], camino[(i + 1) % m]; L = hypot(b[0] - a[0], b[1] - a[1]); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; g = atan2(dy, dx) * 180 / pi; k = int(L / (2 * d))
                if k > 0:
                    with s.en(a[0], a[1], z, g): s.repite(lambda: s.caja(-d / 2, -.62 * vuelo, 0, d / 2, -.2 * vuelo, .1 * h, mat, base=mat), [((j + .5) * L / k, 0, .635 * h) for j in range(k)])
    def imposta(s, camino, z, h, vuelo, mat, cerrado=True): s.barrido(camino, [(0, 0), (vuelo * .5, .1 * h), (vuelo * .6, .4 * h), (vuelo, .55 * h), (vuelo, h), (0, h * 1.02)], mat, cerrado, z)
    def balaustre(s, h, r, mat, n=6): s.torno([(r * .95, 0), (r * .95, h * .08), (r * .5, h * .14), (r, h * .36), (r * .42, h * .74), (r * .85, h * .9), (r * .85, h)], mat, n=n, filo=70)
    def balaustrada(s, camino, z, mat, h=1.1, paso=.42, poste=4.2, an=.34, cerrada=False, r=.105, remate=None, n=6):
        """Zócalo, balaustres, pasamanos y postes sobre una línea; el eje de la balaustrada es el camino."""
        zo, pa = .22 * h, .16 * h; m = len(camino); dos = lambda q: [(-q / 2, 0), (-q / 2, 1), (q / 2, 1), (q / 2, 0)]; bal, pos = [], []
        for i in range(m if cerrada else m - 1):
            a, b = camino[i], camino[(i + 1) % m]; L = hypot(b[0] - a[0], b[1] - a[1])
            if L < .1: continue
            dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; k = max(1, round(L / poste)); g = atan2(dy, dx) * 180 / pi
            with s.en(a[0], a[1], z, g):
                for z0, z1, w in ((0, zo, an * .8), (h - pa, h, an)): s.barrido(rect(0, -w / 2, L, w / 2), [(0, z0), (0, z1)], mat); s.tapa(rect(0, -w / 2, L, w / 2), z1, mat); s.tapa(rect(0, -w / 2, L, w / 2), z0, mat, abajo=True) if z0 else None
            for j in range(k + (not cerrada and i == m - 2)): pos.append((a[0] + dx * L * j / k, a[1] + dy * L * j / k, z))
            for j in range(k):
                l = L / k - an * 1.3; q = max(1, int(l / paso))
                for t in range(q): u = L * j / k + an * .65 + (t + .5) * l / q; bal.append((a[0] + dx * u, a[1] + dy * u, z + zo))
        s.repite(lambda: s.balaustre(h - zo - pa, r, mat, n), bal); w = an * .62; g = atan2(camino[1][1] - camino[0][1], camino[1][0] - camino[0][0]) * 180 / pi
        def poste_():
            with s.en(0, 0, 0, g): s.caja(-w, -w, 0, w, w, h * 1.04, mat); s.prisma(rect(-w * 1.15, -w * 1.15, w * 1.15, w * 1.15), h * 1.04, h * 1.14, mat, base=mat)
            if remate: remate(h * 1.14)
        s.repite(poste_, pos)
    def jarron(s, x, y, z, h, mat, n=10): s.torno([(.2 * h, 0), (.2 * h, .08 * h), (.09 * h, .14 * h), (.1 * h, .2 * h), (.27 * h, .38 * h), (.3 * h, .52 * h), (.2 * h, .66 * h), (.12 * h, .7 * h), (.17 * h, .76 * h), (.09 * h, .84 * h), (.07 * h, .92 * h), (0, h)], mat, x, y, z, n=n, filo=50)
    def bola(s, x, y, z, r, mat, n=12, m=6): s.torno([(r * sin(pi * i / m), r - r * cos(pi * i / m)) for i in range(m + 1)], mat, x, y, z, n=n, filo=180)
    def piramide(s, x, y, z, w, h, mat, n=4, g=None, punta=0): s.torno([(w / 2 / cos(pi / n), 0), (punta, h)], mat, x, y, z, n=n, suave=False, g=(180 / n if g is None else g))
    def pinaculo(s, x, y, z, w, h, mat, punta=None, fuste=.42, n=4):
        """Fuste, molduritas y aguja: el remate gótico."""
        f = h * fuste; c = rect(x - w / 2, y - w / 2, x + w / 2, y + w / 2); s.prisma(c, z, z + f, mat); s.barrido(c, [(0, f), (w * .16, f + w * .1), (w * .16, f + w * .24), (0, f + w * .34)], mat, z=z); s.tapa(c, z + f + w * .3, mat)
        s.piramide(x, y, z + f + w * .28, w * .92, h - f - w * .28, punta or mat, n=n); s.bola(x, y, z + h - w * .16, w * .15, punta or mat, 6, 4)
    def cruz(s, x, y, z, h, mat='hierro', g=0, e=.035, abre=.3):
        with s.en(x, y, z, g): a = h * e; s.caja(-a, -a, 0, a, a, h, mat); s.caja(-h * abre, -a, h * .58, h * abre, a, h * .58 + 2 * a, mat, base=mat)
        # las puntas ensanchadas de las cruces de las torres
        with s.en(x, y, z, g):
            for u, w, du, dw in ((h * abre, h * .58 + a, 1, 0), (-h * abre, h * .58 + a, -1, 0), (0, h, 0, 1)): b = 2.1 * a; s.caja(u - (b if dw else a), -a * .9, w - (a if dw else b), u + (b if dw else a), a * .9, w + (a if dw else b), mat, base=mat)
    def fronton(s, a, b, z, alto, mat, vuelo=.5, sale=.4, fondo=None, grueso=.5):
        """Frontón triangular sobre a-b: tímpano al paño y cornisas inclinadas que vuelan «sale» metros."""
        L = hypot(b[0] - a[0], b[1] - a[1]); g = atan2(b[1] - a[1], b[0] - a[0]) * 180 / pi
        with s.en(a[0], a[1], z, g):
            s.plano([(0, 0, 0), (L, 0, 0), (L / 2, 0, alto)], fondo or mat); q = atan2(alto, L / 2); d = Vector((cos(q), 0, sin(q))); up = Vector((-sin(q), 0, cos(q)))
            for esp in (0, 1):
                with (s.en(L, 0, 0, espejo=True) if esp else contextlib.nullcontext()):
                    P = [(0, 0), (sale * .45, 0), (sale * .5, grueso * .4), (sale, grueso * .5), (sale, grueso), (-vuelo, grueso * 1.02)]; A = Vector((-sale, 0, -sale * alto / (L / 2))); l = Vector((L / 2, 0, alto)) - A
                    fi = [[tuple(A + up * p[1] + Vector((0, -p[0], 0))), tuple(Vector((L / 2, 0, alto)) + Vector((0, 0, p[1] / cos(q))) + Vector((0, -p[0], 0)))] for p in P]
                    s.malla(fi, mat, suave=False); s.plano([f[0] for f in fi] + [tuple(A + Vector((0, vuelo, 0)))], mat)
    @contextlib.contextmanager
    def frente(s, a, b, z=0, u=None):
        """Marco de una fachada: x a lo largo de a-b (cero en el centro, o a u metros de a), y hacia adentro, z arriba; lo que sobresale va con y negativa."""
        L = hypot(b[0] - a[0], b[1] - a[1]); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; u = L / 2 if u is None else u
        with s.en(a[0] + dx * u, a[1] + dy * u, z, atan2(dy, dx) * 180 / pi): yield L
    def losa(s, c, y0, y1, mat, atras=True, huecos=(), canto=None, fondo=None):
        """Placa de pie: contorno (x, z) contra el reloj visto de frente, de y0 (frente) a y1 (atrás)."""
        s.plano([(x, y0, z) for x, z in c], mat, [[(x, y0, z) for x, z in h] for h in huecos])
        if atras: s.plano([(x, y1, z) for x, z in c[::-1]], mat, [[(x, y1, z) for x, z in h] for h in huecos])
        q = c[::-1] + c[-1:]; s._faja([(x, y0, z) for x, z in q], [(x, y1, z) for x, z in q], canto or mat)
        for h in huecos: q = h + h[:1]; s._faja([(x, y0, z) for x, z in q], [(x, y1, z) for x, z in q], canto or mat)
        if fondo: [s.plano([(x, (y0 + y1) / 2, z) for x, z in h], fondo) for h in huecos]
    def disco(s, x, y, z, r, mat, n=28): s.plano([(x + r * cos(2 * pi * i / n), y, z + r * sin(2 * pi * i / n)) for i in range(n)], mat, org=(x - r, z - r))
    def bulto(s, x, y, z, rx, ry, rz, mat, n=9, m=5, g=0):
        """Elipsoide: nubes, copas, bultos de relieve."""
        c, w = cos(radians(g)), sin(radians(g)); F = []
        for i in range(m + 1):
            a = -pi / 2 + pi * i / m; F.append([(x + rx * cos(a) * cos(2 * pi * j / n) * c - ry * cos(a) * sin(2 * pi * j / n) * w, y + rx * cos(a) * cos(2 * pi * j / n) * w + ry * cos(a) * sin(2 * pi * j / n) * c, z + rz * sin(a)) for j in range(n + 1)])
        s.malla(F, mat, cerrada=True)
    def gradas(s, c, z, n, alto, huella, mat, cerrado=False, tapa=True):
        """Escalones hacia afuera de un contorno; el de arriba queda al ras de z."""
        p = []
        for i in range(n, 0, -1): p += [(i * huella, z - i * alto), (i * huella, z - (i - 1) * alto)]
        s.barrido(c, p + [(0, z)], mat, cerrado)
        if tapa: s.tapa(c, z, mat)
    def tubo(s, pts, rs, mat, n=6, tapas=True):
        """Tubo por una línea de puntos 3D, con radio en cada uno: brazos, cables gruesos, ramas."""
        P = [Vector(p) for p in pts]; F = []; w = None
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); q = w if w is not None else (Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))); u = d.cross(q).normalized(); w = u.cross(d).normalized(); r = rs[i] if hasattr(rs, '__len__') else rs
            F.append([tuple(p + (u * cos(2 * pi * k / n) - w * sin(2 * pi * k / n)) * -r) for k in range(n + 1)])
        s.malla(F, mat, cerrada=True)
        if tapas: s.plano(F[-1][:-1], mat); s.plano(F[0][:-1][::-1], mat)
    def figura(s, x, y, z, h, mat, g=0, n=20, brazo=True, tocado=None, pliegues=7, an=1.):
        """Una estatua con túnica de pliegues, hombros, cabeza y los brazos recogidos al pecho; mira hacia -y y h es su altura. tocado: 'mitra', 'velo', 'aureola' o 'casco'; an: qué tan ancha."""
        with s.en(x, y, z, g, h):
            A = [2 * pi * k / n for k in range(n + 1)]; p = [(z, a * (an if z < .84 else 1), b * (an + 1) / 2, c) for z, a, b, c in [(0, .165, .14, .16), (.03, .16, .135, .17), (.2, .14, .12, .15), (.38, .128, .108, .12), (.52, .122, .1, .08), (.63, .108, .088, .05), (.72, .128, .092, .035), (.785, .142, .086, .02), (.82, .118, .072, 0), (.845, .062, .055, 0), (.875, .04, .042, 0)]]
            s.malla([[(rx * (1 + a * cos(pliegues * t + zz * 2.4)) * cos(t) + .012 * sin(zz * 5), ry * (1 + a * cos(pliegues * t + zz * 2.4)) * sin(t) - .02 * (.5 < zz < .8), zz) for t in A] for zz, rx, ry, a in p], mat, cerrada=True)
            B = [2 * pi * k / 10 for k in range(11)]; s.malla([[(r * .92 * cos(t), r * 1.08 * sin(t) - .012, zz) for t in B] for zz, r in ((.862, .03), (.88, .046), (.905, .056), (.94, .058), (.968, .046), (.985, .026), (.99, 0))], mat, cerrada=True)
            if brazo:
                for q in (-1, 1): s.tubo([(q * .118 * an, .0, .79), (q * .172 * an, -.012, .7), (q * .176 * an, -.05, .615), (q * .11 * an, -.125, .64), (q * .028, -.142, .68 + .02 * q)], [.045, .043, .046, .036, .024], mat, n=6)
            if tocado == 'mitra': s.malla([[(r * cos(t), r * 1.1 * sin(t) - .012, zz) for t in B] for zz, r in ((.955, .055), (1., .062), (1.05, .045), (1.095, 0))], mat, cerrada=True)
            if tocado == 'velo': s.malla([[(rx * cos(t), ry * sin(t) + .012, zz) for t in B] for zz, rx, ry in ((.72, .15, .09), (.8, .135, .085), (.88, .072, .068), (.95, .07, .07), (.995, .045, .045), (1.01, 0, 0))], mat, cerrada=True)
            if tocado == 'aureola': s.disco(0, .05, .93, .11, mat, 14)
    def capitel(s, r, h, mat, n=32):
        """Capitel corintio: dos coronas de hojas que se enroscan y volutas en las esquinas."""
        A = [2 * pi * k / n for k in range(n + 1)]; f = [(0, .84, 0, 0), (.06, .93, .03, 0), (.2, 1.04, .1, 0), (.31, 1.2, .16, 0), (.34, 1.02, .04, 0), (.4, 1., .05, 1), (.52, 1.12, .12, 1), (.64, 1.34, .18, 1), (.67, 1.08, .03, 1), (.76, 1.16, 0, 0)]
        s.malla([[(r * (R + a * cos(8 * t + pi * q)) * cos(t), r * (R + a * cos(8 * t + pi * q)) * sin(t), z * h) for t in A] for z, R, a, q in f] + [[(r * (R + a * -cos(4 * t)) * cos(t), r * (R + a * -cos(4 * t)) * sin(t), z * h) for t in A] for z, R, a in ((.8, 1.24, .1), (.87, 1.36, .22))], mat, cerrada=True)
        q = 1.42 * r; ab = .13 * h; s.prisma(bisel(-q, -q, q, q, .28 * r), h - ab, h, mat, base=mat)
        for i in range(4):
            a = pi / 4 + i * pi / 2
            with s.en(1.52 * r * cos(a), 1.52 * r * sin(a), h * .74, a * 180 / pi): s.malla([[(.2 * r * cos(t), e, .2 * r * sin(t)) for t in [2 * pi * k / 8 for k in range(9)]] for e in (.14 * r, -.14 * r)], mat, cerrada=True); s.plano([(.2 * r * cos(2 * pi * k / 8), -.14 * r, .2 * r * sin(2 * pi * k / 8)) for k in range(8)], mat); s.plano([(.2 * r * cos(2 * pi * k / 8), .14 * r, .2 * r * sin(2 * pi * k / 8)) for k in range(8)][::-1], mat)

    # ---- plaza ----
    def farola(s, x, y, h=4.6, brazos=2, mat='hierro', luz='farol'):
        """Farola de fierro colado con globos."""
        with s.en(x, y):
            s.torno([(.24, 0), (.24, .25), (.15, .4), (.13, .9), (.08, 1.05), (.06, h * .8), (.09, h * .83), (.04, h * .86), (.04, h)], mat, n=8)
            if brazos < 2: s.torno([(.05, h), (.2, h + .14), (.24, h + .34), (.15, h + .52), (0, h + .58)], luz, n=8)
            for k in range(brazos if brazos > 1 else 0): a = 2 * pi * k / brazos; s.tubo([(0, 0, h * .84), (.35 * cos(a), .35 * sin(a), h * .8), (.62 * cos(a), .62 * sin(a), h * .88)], .03, mat, 4, False); s.torno([(.05, 0), (.17, .12), (.2, .28), (.13, .44), (0, .5)], luz, .62 * cos(a), .62 * sin(a), h * .88, n=8)
    def fuente(s, x, y, r, z=0, h=.55, mat='cantera_f', n=36, gradas=0, tazas=(), agua='agua'):
        """Pila redonda con sus gradas; tazas: (radio, altura) de cada plato."""
        with s.en(x, y, z):
            p = [];
            for i in range(gradas, 0, -1): p += [(r + .5 + i * .45, (gradas - i) * .15), (r + .5 + i * .45, (gradas - i + 1) * .15)]
            b = gradas * .15; s.torno(p + [(r + .42, b), (r + .42, b + .1), (r + .3, b + .16), (r + .3, b + h * .8), (r + .4, b + h * .86), (r + .4, b + h), (r, b + h), (r, b + h * .5)], mat, n=n, filo=20); s.tapa(circulo(0, 0, r, n), b + h * .62, agua); z0 = b
            for q, zz in tazas: s.torno([(q * .22, z0), (q * .16, z0 + .3), (q * .14, zz - .5), (q * .3, zz - .32), (q * .9, zz - .08), (q, zz), (q * .92, zz + .02), (q * .85, zz - .06)], mat, n=20, filo=40); s.tapa(circulo(0, 0, q * .87, 20), zz - .05, agua); z0 = zz
    def jardinera(s, x, y, r=1.1, h=.7, mat='cantera_f', planta='flores', arbol=0):
        s.torno([(r * .8, 0), (r * .86, h * .3), (r, h * .8), (r * 1.06, h * .86), (r * 1.06, h), (r * .88, h)], mat, x, y, n=14, filo=30); s.bulto(x, y, h * .92, r * .92, r * .92, .34, planta, 10, 4)
        if arbol: s.arbolito(x, y, arbol)
    def sembrado(s, x, y, h, mat='follaje', semilla=1, copa=.34):
        """Un árbol que no se hornea: queda anotado en s.siembra (en metros del modelo) y lo pone la página, con los suyos (arboles_fuera.py)."""
        T = s.T; s.__dict__.setdefault('siembra', []).append((T[4] + T[0] * x + T[1] * y, T[5] + T[2] * x + T[3] * y, T[6], h * T[7], copa, mat))
    def arbolito(s, x, y, h, mat='follaje', semilla=1, copa=.34):
        """Árbol de cerca: tronco con ramas y copa de bultos desiguales."""
        az = np.random.default_rng(semilla + int(abs(x) * 13 + abs(y) * 7)); r = h * copa; s.tubo([(x, y, 0), (x + .06, y, h * .25), (x, y + .08, h * .5)], [h * .028, h * .022, h * .015], 'tronco', 6, False)
        for k in range(15):   # racimos repartidos en la copa, cada uno con la orilla mordida
            u = 1 - 1.55 * (k + .5) / 15; a = 2.4 * k + az.random() * .7; q = sqrt(1 - u * u) * r * (.56 + .2 * az.random()); e = r * (.34 + .17 * az.random()); X, Y, Z = x + q * cos(a), y + q * sin(a), h * (.66 + .2 * u + .04 * az.random()); b = az.random() * 6.3; n, m = 8, 5; D = .74 + .5 * az.random((m + 1, n)); F = []
            for i in range(m + 1): t = -pi / 2 + pi * i / m; F.append([(X + e * d * cos(t) * cos(b + 2 * pi * j / n), Y + e * d * cos(t) * sin(b + 2 * pi * j / n), Z + e * .8 * d * sin(t)) for j in range(n + 1) for d in ((D[i][j % n] if 0 < i < m else 1.),)])
            s.malla(F, mat, cerrada=True)

    # ---- atlas ----
    def empaca(s, res, orilla=2):
        """Acomoda las cartas por renglones en res x res pixeles y devuelve la UV de cada vértice y los pixeles por metro."""
        c = np.array(s.cartas, float); usadas = c[:, 2] > -1e8; W, H, d = np.maximum(c[:, 2] - c[:, 0], 0) * c[:, 4], np.maximum(c[:, 3] - c[:, 1], 0) * c[:, 4], c[:, 4]; gira = H > W; a, b = np.where(gira, H, W), np.where(gira, W, H); ids = np.where(usadas)[0]; ids = ids[np.lexsort((-a[ids], -b[ids]))]
        def prueba(k, pon=None):
            x = y = alto = 0
            for i in ids:
                w, h = ceil(a[i] * k) + 1 + 2 * orilla, ceil(b[i] * k) + 1 + 2 * orilla
                if w > res: return False
                if x + w > res: x = 0; y += alto; alto = 0
                if y + h > res: return False
                if pon is not None: pon[i] = (x + orilla, y + orilla)
                x += w; alto = max(alto, h)
            return True
        lo, hi = 0., 400.
        for _ in range(24): m = (lo + hi) / 2; lo, hi = (m, hi) if prueba(m) else (lo, m)
        pon = {}; prueba(lo, pon); K = np.array(s.K); C = np.array(s.C, float); q = (C - c[K, :2]) * d[K, None] * lo; g = gira[K]; q = np.where(g[:, None], q[:, ::-1], q); XY = np.zeros((len(c), 2))
        for i, p in pon.items(): XY[i] = p
        return (XY[K] + q + .5) / res, lo
