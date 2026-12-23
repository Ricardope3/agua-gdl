"""Escultura con volúmenes: cada forma es una distancia con signo sobre una rejilla, se unen suaves y openvdb saca la malla (corre dentro de Blender).
Las arrugas se trazan en los pixeles de una foto de referencia y se proyectan a la superficie con la cámara resuelta de esa foto: de la foto solo salen medidas."""
import bpy
import numpy as np
f4 = np.float32
def smin(a, b, k): h = np.clip(1 - np.abs(a - b) / max(k, 1e-6), 0, None); return np.minimum(a, b) - h * h * k * .25
def suave(P, n=6):   # curva que pasa por los puntos (Catmull-Rom); sirve para cualquier número de columnas
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.arange(n) / n: r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(r + [P[-1]])
def interpola(Z, zs, v): return np.interp(np.asarray(Z).ravel(), zs, v).reshape(np.shape(Z)).astype(f4)

def poligono(P):   # distancia con signo a un polígono
    P = np.array(P, float); Q = np.roll(P, -1, 0)
    def f(x, y):
        d, dentro = 1e9, np.zeros(np.broadcast(x, y).shape, bool)
        for a, b in zip(P, Q): e = b - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1])); c = ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-12) + a[0]); dentro ^= c
        return np.where(dentro, -d, d).astype(f4)
    return f

class Camara:   # la de una foto; caja: el recorte (fracciones) donde se leyeron los pixeles, a `ancho` de ancho
    def __init__(s, ojo, mira, f, giro, tam, caja, ancho=1000):
        s.o = np.array(ojo, float); d = np.array(mira) - s.o; d /= np.linalg.norm(d); g = np.radians(giro); r = np.array([d[1], -d[0], 0]) / np.hypot(d[0], d[1]); u = np.cross(r, d)
        s.r, s.u, s.d = r * np.cos(g) + u * np.sin(g), u * np.cos(g) - r * np.sin(g), d; s.F = tam[0] / 2 / np.tan(np.radians(f / 2)); s.t, s.c, s.e = tam, caja, caja[2] * tam[0] / ancho
    def rayo(s, u, v): p = ((s.c[0] * s.t[0] + u * s.e - s.t[0] / 2) / s.F, (s.t[1] / 2 - s.c[1] * s.t[1] - v * s.e) / s.F); d = s.r * p[0] + s.u * p[1] + s.d; return d / np.linalg.norm(d)

class Vol:
    def __init__(s, a, b, paso): s.a, s.h = np.array(a, float), paso; s.n = np.ceil((np.array(b, float) - s.a) / paso).astype(int) + 1; s.D = np.full(s.n, .4, f4); s.e = [(s.a[i] + paso * np.arange(s.n[i])).astype(f4) for i in range(3)]
    def otro(s): v = Vol.__new__(Vol); v.a, v.h, v.n, v.e = s.a, s.h, s.n, s.e; v.D = np.full(s.n, .4, f4); return v   # vacío, en la misma rejilla
    def pon(s, f, lo, hi, k=.03, signo=1):
        """Une (signo 1) o quita (-1) la forma f(X, Y, Z), que vive en la caja lo-hi, con una transición de k metros."""
        m = k + 2 * s.h; i = np.clip(np.floor((np.array(lo) - m - s.a) / s.h).astype(int), 0, s.n); j = np.clip(np.ceil((np.array(hi) + m - s.a) / s.h).astype(int) + 1, 0, s.n)
        if (j <= i).any(): return
        q = tuple(slice(*p) for p in zip(i, j)); d = f(s.e[0][q[0]][:, None, None], s.e[1][q[1]][None, :, None], s.e[2][q[2]][None, None, :]); s.D[q] = smin(s.D[q], d, k) if signo > 0 else -smin(-s.D[q], d, k)
    def bola(s, c, r, k=.03, signo=1, g=0.):   # elipsoide de radios r, girado g grados
        r = np.array([r] * 3 if np.isscalar(r) else r, float); q, w = np.cos(np.radians(g)), np.sin(np.radians(g))
        def f(X, Y, Z): x, y, z = X - f4(c[0]), Y - f4(c[1]), Z - f4(c[2]); x, y = x * f4(q) + y * f4(w), y * f4(q) - x * f4(w); a = np.sqrt((x / f4(r[0])) ** 2 + (y / f4(r[1])) ** 2 + (z / f4(r[2])) ** 2); b = np.sqrt((x / f4(r[0] ** 2)) ** 2 + (y / f4(r[1] ** 2)) ** 2 + (z / f4(r[2] ** 2)) ** 2); return a * (a - 1) / np.maximum(b, 1e-6)
        s.pon(f, np.array(c) - r.max(), np.array(c) + r.max(), k, signo)
    def tubo(s, P, R, k=.03, signo=1, n=None, chato=1.):   # línea de puntos con radio; con n, aplastada `chato` veces en esa dirección
        P = np.array(P, float); R = np.full(len(P), R, float) if np.isscalar(R) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R); m = R.max(); n = None if n is None else np.array(n, float) / np.linalg.norm(n)
        def f(X, Y, Z):
            m = None
            for a, b, ra, rb in zip(P, P[1:], R, R[1:]):
                v = b - a; L = max(float(v @ v), 1e-9); x, y, z = X - f4(a[0]), Y - f4(a[1]), Z - f4(a[2]); t = np.clip((x * f4(v[0]) + y * f4(v[1]) + z * f4(v[2])) / f4(L), 0, 1); x, y, z = x - t * f4(v[0]), y - t * f4(v[1]), z - t * f4(v[2]); q = x * x + y * y + z * z
                if n is not None: h = x * f4(n[0]) + y * f4(n[1]) + z * f4(n[2]); q = q + h * h * f4(chato * chato - 1)
                q = np.sqrt(q) - (f4(ra) + t * f4(rb - ra)); m = q if m is None else np.minimum(m, q)
            return m
        s.pon(f, P.min(0) - m, P.max(0) + m, k, signo)
    def lienzo(s, T, r=.03, k=.012):   # tela plana doblada: triángulos con grueso, de orillas vivas
        for t in T:
            a, b, c = (np.array(p, float) for p in t); n = np.cross(b - a, c - a); n /= np.linalg.norm(n); lados = [(p, q - p, np.cross(n, q - p)) for p, q in ((a, b), (b, c), (c, a))]
            def f(X, Y, Z):
                x = [X - f4(a[0]), Y - f4(a[1]), Z - f4(a[2])]; h = np.abs(x[0] * f4(n[0]) + x[1] * f4(n[1]) + x[2] * f4(n[2])); m = None; dentro = None
                for p, v, w in lados:
                    y = [X - f4(p[0]), Y - f4(p[1]), Z - f4(p[2])]; g = y[0] * f4(w[0]) + y[1] * f4(w[1]) + y[2] * f4(w[2]) >= 0; dentro = g if dentro is None else dentro & g; u = np.clip((y[0] * f4(v[0]) + y[1] * f4(v[1]) + y[2] * f4(v[2])) / f4(v @ v), 0, 1); q = sum((y[i] - u * f4(v[i])) ** 2 for i in range(3)); m = q if m is None else np.minimum(m, q)
                return np.where(dentro, h, np.sqrt(m)) - f4(r)
            P = np.array(t, float); s.pon(f, P.min(0) - r, P.max(0) + r, k)
    def cortina(s, zs, P, Q, R, k=.1):   # a cada altura, un trazo grueso de P a Q: dos piernas y la tela entre ellas
        zs, P, Q, R = np.array(zs, float), np.array(P, float), np.array(Q, float), np.array(R, float)
        def f(X, Y, Z): i = lambda v: interpola(Z, zs, v); px, py, dx, dy, r = i(P[0]), i(P[1]), i(Q[0] - P[0]), i(Q[1] - P[1]), i(R); t = np.clip(((X - px) * dx + (Y - py) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1); d = np.hypot(X - px - t * dx, Y - py - t * dy) - r; return np.maximum(d * f4(.95), np.maximum(f4(zs[0]) - Z, Z - f4(zs[-1])))
        T = np.hstack([P, Q]); m = R.max(); s.pon(f, (T[0].min() - m, T[1].min() - m, zs[0]), (T[0].max() + m, T[1].max() + m, zs[-1]), k)
    def pliega(s, cx, cy, S, lo, hi):
        """Pliegues de una tela que rodea un eje (cx, cy según la altura). S: por cada surco, sus alturas, su rumbo en grados, su hondo y su medio ancho en metros; un hondo negativo hace lomo."""
        i = np.clip(np.floor((np.array(lo) - s.a) / s.h).astype(int), 0, s.n); j = np.clip(np.ceil((np.array(hi) - s.a) / s.h).astype(int) + 1, 0, s.n); q = tuple(slice(*p) for p in zip(i, j))
        X, Y, z = s.e[0][q[0]][:, None, None], s.e[1][q[1]][None, :, None], s.e[2][q[2]]; X = X - f4(np.interp(z, *cx))[None, None]; Y = Y - f4(np.interp(z, *cy))[None, None]; r = np.hypot(X, Y); a = np.degrees(np.arctan2(Y, X)); hondo, lomo = np.zeros_like(r), np.zeros_like(r)
        for zs, g, d, w in S:
            n = len(zs); o = np.argsort(zs); k = lambda v: f4(np.interp(z, np.array(zs, float)[o], (np.full(n, v, float) if np.isscalar(v) else np.array(v, float))[o]))[None, None]; e = np.abs((a - k(g) + 180) % 360 - 180) * f4(np.pi / 180) * r; h = np.clip(1 - e / k(w), 0, 1); p = k(d)
            if np.max(d) > 0: hondo = np.maximum(hondo, p * h ** f4(1.7))
            else: lomo = np.maximum(lomo, -p * np.sqrt(np.clip(1 - (1 - h) ** 2, 0, 1)))
        s.D[q] += (hondo - lomo).astype(f4)
    def aplica(s, cam, uv, alto, lo, hi, plano, w=.02):
        """Una capa de tela sobre lo esculpido: donde el recorte de la foto cae dentro del polígono uv, la superficie sube `alto` metros; w: lo ancho de su orilla. plano (nx, ny, c): solo lo que queda de ese lado."""
        i = np.clip(np.floor((np.array(lo) - s.a) / s.h).astype(int), 0, s.n); j = np.clip(np.ceil((np.array(hi) - s.a) / s.h).astype(int) + 1, 0, s.n); q = tuple(slice(*p) for p in zip(i, j))
        X, Y, Z = s.e[0][q[0]][:, None, None], s.e[1][q[1]][None, :, None], s.e[2][q[2]][None, None, :]; de = lambda v: (X - f4(cam.o[0])) * f4(v[0]) + (Y - f4(cam.o[1])) * f4(v[1]) + (Z - f4(cam.o[2])) * f4(v[2]); k = de(cam.d); u = (de(cam.r) / k * f4(cam.F) + f4(cam.t[0] / 2 - cam.c[0] * cam.t[0])) / f4(cam.e); v = (f4(cam.t[1] / 2 - cam.c[1] * cam.t[1]) - de(cam.u) / k * f4(cam.F)) / f4(cam.e)
        m = np.clip(-poligono(uv)(u, v) * k * f4(cam.e / cam.F / w) + f4(.5), 0, 1); m = m * m * (3 - 2 * m) * np.clip((X * f4(plano[0]) + Y * f4(plano[1]) - f4(plano[2])) / f4(.1), 0, 1); s.D[q] -= f4(alto) * m
    def contorno(s, x, y, z, n=60, a=0., b=360., lejos=1.4):   # la orilla de lo esculpido a la altura z, por rumbos desde (x, y)
        r = np.arange(lejos, .05, -s.h / 2); P = []
        for g in np.radians(np.linspace(a, b, n)):
            p = np.c_[x + r * np.cos(g), y + r * np.sin(g), np.full(len(r), z)]; w = np.flatnonzero(s.valor(p) < 0); P.append(p[w[0]] if len(w) else (x, y, z))
        return np.array(P)
    def valor(s, p):   # la distancia en puntos sueltos
        q = np.clip((np.asarray(p, float) - s.a) / s.h, 0, s.n - 1.001); i = q.astype(int); t = q - i; r = 0
        for c in np.ndindex(2, 2, 2): r = r + s.D[tuple((i + c).T)] * np.prod(np.where(c, t, 1 - t), 1)
        return r
    def toca(s, cam, uv, lejos=8.):   # donde el rayo de cada pixel entra al volumen; None si no lo toca
        r = []; c = s.a + s.h * (s.n - 1) / 2
        for u, v in uv:
            d = cam.rayo(u, v); L = float((c - cam.o) @ d); t = np.arange(L - lejos / 2, L + lejos / 2, s.h * .5); P = cam.o + d * t[:, None]; ok = ((P > s.a) & (P < s.a + s.h * (s.n - 1))).all(1); P = P[ok]
            if not len(P): r.append(None); continue
            w = s.valor(P); i = np.flatnonzero(w < 0); r.append(P[i[0]] if len(i) else None)
        return r
    def traza(s, cam, uv, r, k=.025, hondo=.4, signo=1, n=4, chato=1., sobre=None):
        """Un pliegue (o un surco) dibujado sobre la foto: se posa en lo que ya está esculpido. hondo: cuánto se hunde, en radios; sobre: otro volumen donde posarse."""
        P = [p for p in (sobre or s).toca(cam, suave(uv, n)) if p is not None]
        if len(P) < 2: print('  · traza sin superficie', uv[0]); return
        P = np.array(P); e = np.array([cam.rayo(*uv[0])]);
        for _ in range(2): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        s.tubo(P + e * np.max(r) * hondo, r, k, signo, e[0] if chato != 1 else None, chato)
    def malla(s, n, sin=(), hasta=None):
        """Puntos, triángulos (n, más o menos) y normales. sin: otros volúmenes; lo que queda dentro de ellos no se hace."""
        import openvdb as vdb
        g = vdb.FloatGrid(1.); g.copyFromArray(s.D); P, T, Q = g.convertToPolygons(isovalue=0., adaptivity=0.); P = P * s.h + s.a; me = bpy.data.meshes.new('v'); F = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]], T.reshape(-1, 3)]).astype(int); q = P[F]; c = q.mean(1)
        me.from_pydata(P.tolist(), [], np.vstack([Q]).tolist() if not len(T) else F.tolist()); o = bpy.data.objects.new('v', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1., n / len(F)); d.use_collapse_triangulate = True
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); P = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', P); P = P.reshape(-1, 3); T = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        E = np.eye(3) * s.h * .9; N = np.stack([s.valor(P + E[i]) - s.valor(P - E[i]) for i in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); q = P[T]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); mal = (c * N[T].mean(1)).sum(1) < 0
        if mal.mean() > .5: T = T[:, ::-1]
        m = P[T].mean(1); ok = np.ones(len(T), bool)
        for v in sin: d = ((m > v.a) & (m < v.a + v.h * (v.n - 1))).all(1); ok[d] &= v.valor(m[d]) > -.02
        T = T[ok]; us, T = np.unique(T, return_inverse=True); return P[us], T.reshape(-1, 3), N[us]

def cartas(P, T, N, lim=.45):
    """Reparte los triángulos en cartas que se ven de frente en una dirección (sin doblarse) y devuelve a cuál va cada uno y los dos ejes de cada carta."""
    q = P[T]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); A = np.linalg.norm(c, axis=1); c = c / np.maximum(A, 1e-12)[:, None]; A = A / 2; L = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); quien = np.tile(np.arange(len(T)), 3); o = np.lexsort((L[:, 1], L[:, 0])); L, quien = L[o], quien[o]; ig = np.flatnonzero((L[1:] == L[:-1]).all(1)); V = [[] for _ in T]
    for i in ig: a, b = int(quien[i]), int(quien[i + 1]); V[a].append(b); V[b].append(a)
    D = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float); D /= np.linalg.norm(D, axis=1, keepdims=True); W = c @ D.T; K = W.argmax(1)   # la dirección que más le conviene, y luego se alisan las orillas
    for _ in range(12):
        S = W * 1.0
        for t, v in enumerate(V):
            for b in v: S[t, K[b]] += .22
        S[W < lim] = -9; K = S.argmax(1)
    g = np.full(len(T), -1); n = 0; ejes = []
    def crece(i, n):
        g[i] = n; pila = [i]; m = [i]
        while pila:
            for b in V[pila.pop()]:
                if g[b] < 0 and K[b] == K[i]: g[b] = n; pila.append(b); m.append(b)
        return m
    M = []
    for i in range(len(T)):
        if g[i] < 0: M.append(crece(i, n)); n += 1
    area = np.array([A[m].sum() for m in M]); d = np.array([K[m[0]] for m in M])
    for j in np.argsort(area):   # las chiquitas se pegan a una vecina, si se ven de frente desde ahí
        if area[j] > .02: break
        ve = {}
        for t in M[j]:
            for b in V[t]:
                if g[b] != j: ve[g[b]] = ve.get(g[b], 0) + 1
        for v in sorted(ve, key=lambda v: -ve[v]):
            if (W[M[j], d[v]] > .12).all(): M[v] += M[j]; g[M[j]] = v; area[v] += area[j]; M[j] = []; break
    for j, m in enumerate(M):
        if m: w = D[d[j]]; u = np.cross((0, 0, 1) if abs(w[2]) < .9 else (0, 1, 0), w); u /= np.linalg.norm(u); ejes.append((np.array(m), u, np.cross(w, u)))
    return ejes
def mete(h, P, T, N, mat, lim=.45):
    """La malla al monumento: una carta del atlas por cada parte que se ve de frente."""
    im = h._m(mat); E = cartas(P, T, N, lim)
    for m, u, w in E:
        k = h.carta(); us, t = np.unique(T[m], return_inverse=True); a, b = P[us] @ u, P[us] @ w; ix = [h.v(p, n, (x, y), (x, y), k) for p, n, x, y in zip(P[us].tolist(), N[us].tolist(), a.tolist(), b.tolist())]
        for f in t.reshape(-1, 3): h.f([ix[i] for i in f], im)
    return len(E)
