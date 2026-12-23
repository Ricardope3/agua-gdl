"""Bajorrelieves modelados a mano. Una figura es un montón de miembros (tubos que se afinan), bultos y paños con pliegues; todo se junta en un campo de alturas, en metros.
De ahí salen la malla (gruesa) y lo que le falta (el relieve fino, para hornear). Las coordenadas se dan en la retícula en que se midió la foto: u a la derecha, v hacia abajo; «esc» puntos por metro."""
import numpy as np

def _borra(a, r):   # desenfoque de caja, tres pasadas
    r = int(r)
    for _ in range(3 if r else 0):
        for e in (0, 1):
            q = np.pad(a, [(r + 1, r) if k == e else (0, 0) for k in (0, 1)], 'edge').cumsum(e); n = a.shape[e]; a = (np.take(q, range(2 * r + 1, 2 * r + 1 + n), e) - np.take(q, range(0, n), e)) / (2 * r + 1)
    return a
def _curva(c, n=2):   # redondea las esquinas de un contorno
    c = np.array(c, float)
    for _ in range(n): d = np.roll(c, -1, 0); c = np.stack([c * .75 + d * .25, c * .25 + d * .75], 1).reshape(-1, 2)
    return c

class Relieve:
    def __init__(s, u0, v0, u1, v1, esc, paso=4, semilla=3):
        s.u0, s.v0, s.k, s.esc = u0, v0, paso, esc; s.A = np.zeros((int((v1 - v0) / paso) + 1, int((u1 - u0) / paso) + 1)); s.az = np.random.default_rng(semilla); s.T = np.zeros_like(s.A)   # T: dónde hay pelo
    def _w(s, u0, v0, u1, v1):
        n, m = s.A.shape[1], s.A.shape[0]; i0, i1 = max(0, int((u0 - s.u0) / s.k)), min(n, int((u1 - s.u0) / s.k) + 2); j0, j1 = max(0, int((v0 - s.v0) / s.k)), min(m, int((v1 - s.v0) / s.k) + 2)
        return (slice(j0, max(j0, j1)), slice(i0, max(i0, i1))), *np.meshgrid(s.u0 + s.k * np.arange(i0, max(i0, i1)), s.v0 + s.k * np.arange(j0, max(j0, j1)))
    def _mas(s, w, h): s.A[w] = np.maximum(s.A[w], h)
    def tubo(s, pts, r, base=0., chato=1.):
        """Un miembro: puntos, radio en cada uno y a qué altura va su eje."""
        n = len(pts); r = r if hasattr(r, '__len__') else [r] * n; b = base if hasattr(base, '__len__') else [base] * n
        for i in range(n - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]; R = max(r[i], r[i + 1]); w, U, V = s._w(min(x0, x1) - R, min(y0, y1) - R, max(x0, x1) + R, max(y0, y1) + R); L = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            t = np.clip(((U - x0) * (x1 - x0) + (V - y0) * (y1 - y0)) / L, 0, 1); q = r[i] + (r[i + 1] - r[i]) * t; d = np.hypot(U - x0 - (x1 - x0) * t, V - y0 - (y1 - y0) * t); s._mas(w, np.where(d < q, b[i] + (b[i + 1] - b[i]) * t + chato * np.sqrt(np.maximum(q * q - d * d, 0)), 0))
    def bulto(s, u, v, ru, rv, alto=None, base=0., g=0.):
        c, z = np.cos(np.radians(g)), np.sin(np.radians(g)); R = max(ru, rv); w, U, V = s._w(u - R, v - R, u + R, v + R); a, b = ((U - u) * c + (V - v) * z) / ru, ((V - v) * c - (U - u) * z) / rv; q = 1 - a * a - b * b; s._mas(w, np.where(q > 0, base + (min(ru, rv) if alto is None else alto) * np.sqrt(np.maximum(q, 0)), 0))
    def hunde(s, u, v, ru, rv, p, g=0.): c, z = np.cos(np.radians(g)), np.sin(np.radians(g)); R = 2 * max(ru, rv); w, U, V = s._w(u - R, v - R, u + R, v + R); a, b = ((U - u) * c + (V - v) * z) / ru, ((V - v) * c - (U - u) * z) / rv; s.A[w] = np.maximum(s.A[w] - p * np.exp(-2 * (a * a + b * b)), 0)
    def paño(s, c, alto, orilla=30, foco=None, n=0, amp=7., base=0., curva=0., redondo=2):
        """Tela o cuerpo: un contorno que sube en la orilla y se aplana adentro; los pliegues salen de «foco» (n en toda la vuelta)."""
        c = _curva(c, redondo) if redondo else np.array(c, float); w, U, V = s._w(*c.min(0), *c.max(0)); d = np.full(U.shape, 1e9); si = np.zeros(U.shape, bool)
        for (x0, y0), (x1, y1) in zip(c, np.roll(c, -1, 0)):
            L = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9; t = np.clip(((U - x0) * (x1 - x0) + (V - y0) * (y1 - y0)) / L, 0, 1); d = np.minimum(d, np.hypot(U - x0 - (x1 - x0) * t, V - y0 - (y1 - y0) * t)); si ^= ((y0 > V) != (y1 > V)) & (U < (x1 - x0) * (V - y0) / (y1 - y0 + 1e-12) + x0)
        q = np.minimum(d / orilla, 1); h = alto * np.sqrt(1 - (1 - q) ** 2)
        if foco: a, p = np.arctan2(U - foco[0], V - foco[1]), np.hypot(U - foco[0], V - foco[1]); f = a * n + curva * p / 100 + .9 * np.sin(a * n * .37 + 2) + .35 * np.sin(p / 31 + a * 5); h = h + amp * np.minimum(d / 9, 1) * np.clip(p / 90, .25, 1) * (1.5 * np.abs(np.cos(f / 2)) ** .7 - .95 + .3 * np.cos(f * 1.7 + 1))
        s._mas(w, np.where(si, base + np.maximum(h, .5), 0))
    def rizos(s, u, v, ru, rv, n, r, base):
        """Cabello, follaje: bolitas regadas en un óvalo."""
        for _ in range(n):
            t, q = s.az.random() * 6.283, s.az.random() ** .5; k = r * (.7 + .6 * s.az.random()); x, y = u + ru * q * np.cos(t), v + rv * q * np.sin(t); s.bulto(x, y, k, k, k, base); w, U, V = s._w(x - k, y - k, x + k, y + k); s.T[w] = np.where((U - x) ** 2 + (V - y) ** 2 < k * k, .6 + .4 * s.az.random(), s.T[w])
    def cabeza(s, u, v, r, mira=0, g=0., base=20., pelo=26):
        """mira: -1 de perfil a la izquierda, 1 a la derecha, 0 de frente; g inclina."""
        c, z = np.cos(np.radians(g)), np.sin(np.radians(g)); m = mira or 1; P = lambda a, b: (u + r * (a * m * c - b * z), v + r * (b * c + a * m * z)); B = lambda a, b, ra, rb, h, e=0.: s.bulto(*P(a, b), ra * r, rb * r, h * r, base + e * r, g * m)
        if mira:
            B(-.15, -.12, .8, .84, .82); B(.3, .22, .5, .66, .78); s.tubo([P(.62, -.14), P(.82, .2)], [.09 * r, .13 * r], base + .35 * r); B(.7, .5, .15, .1, .4, .25); B(.58, .82, .24, .2, .5, .15); s.hunde(*P(.52, .02), .17 * r, .1 * r, .3 * r)
            s.rizos(*P(-.34, -.26), .46 * r, .5 * r, pelo, .17 * r, base + .66 * r); s.rizos(*P(.1, -.7), .42 * r, .14 * r, pelo // 3, .15 * r, base + .5 * r); B(-.98, .12, .28, .3, .3, .2)
        else:
            B(0, .1, .66, .92, .86); s.tubo([P(0, -.12), P(0, .28)], [.09 * r, .15 * r], base + .82 * r); [s.hunde(*P(q * .29, -.04), .17 * r, .09 * r, .3 * r) for q in (-1, 1)]; s.hunde(*P(0, .53), .22 * r, .06 * r, .16 * r); B(0, .56, .16, .06, .2, .72)
            s.rizos(*P(0, -.66), .5 * r, .2 * r, pelo, .16 * r, base + .6 * r); [s.rizos(*P(q * .64, -.14), .08 * r, .4 * r, pelo // 3, .15 * r, base + .35 * r) for q in (-1, 1)]
    def ruedo(s, a, b, n, r=9., base=14., onda=6.):
        """El vuelo de una falda: n pliegues de la línea a (dos puntos) a la línea b, que se abren y terminan en ondas."""
        a, b = np.array(a, float), np.array(b, float)
        for i in range(n):
            t = (i + .5) / n; p, q = a[0] + (a[1] - a[0]) * t, b[0] + (b[1] - b[0]) * t; q = q + (0, onda * np.sin(i * 2.4)); m = (p + q) / 2 + (0, 0); k = 1 if i % 2 else .72; s.tubo([p, m, q - (0, r)], [r * .55, r * .85, r * 1.15], [base * .8, base, base * k]); s.bulto(q[0], q[1] - r, r * 1.2, r * .8, r, base * k)
    def angel(s, u, v, r, brazos, piernas, base=8.):
        """Un niño: cabeza de radio r, cuerpo redondo y los miembros que se le den."""
        s.bulto(u, v, r, r, r, base); s.rizos(u, v - .4 * r, .7 * r, .5 * r, 12, .28 * r, base + .6 * r); a, b = u + .15 * r, v + 2.45 * r; s.bulto(a, b, 1.02 * r, 1.65 * r, r, base)
        for q in brazos: s.tubo(q, [.44 * r] + [.36 * r] * (len(q) - 2) + [.24 * r], base + .3 * r)
        for q in piernas: s.tubo(q, [.62 * r] + [.46 * r] * (len(q) - 2) + [.28 * r], base + .25 * r)

    # ---- lo que sale ----
    def metros(s): return _borra(s.A, 1) / s.esc
    def gruesa(s, q):   # altura en una retícula de q pasos, y lo fino que le falta
        A = s.metros(); B = _borra(A, q // 2); G = B[::q, ::q]; return G, A - _borra(B, 1)
    def hueco(s, r=5, k=.05): A = s.metros(); return np.clip((_borra(A, r) - A) / k, 0, 1)   # qué tan metido está cada punto

def pon(h, s, q, mat, y, V0, dentro, hondo=1., fino=1., m=None, corte=None):
    """La malla de un relieve en el plano x-z que mira a -y, en metros: u / esc, V0 - v / esc. dentro(x, z, alto) dice qué cuadros van; corte: sólo lo más alto que eso, con la orilla recortada a la curva de nivel."""
    G, _ = s.gruesa(q); G = G * hondo; d = q * s.k / s.esc; gz, gx = np.gradient(G, d); im = h._m(mat)
    with h.fino(fino):
        k = h.carta(); X = (s.u0 + q * s.k * np.arange(G.shape[1])) / s.esc; Z = V0 - (s.v0 + q * s.k * np.arange(G.shape[0])) / s.esc; ix = {}
        def ver(j, i):
            if (j, i) not in ix: n = np.array([-gx[j, i], -1., gz[j, i]]); n /= np.linalg.norm(n); ix[j, i] = h.v((X[i], y - G[j, i], Z[j]), tuple(n), (X[i], Z[j]), (X[i] - X[0], Z[j] - (V0 - (s.v0 + s.k * (s.A.shape[0] - 1)) / s.esc)) if m is None else m(X[i], Z[j]), k)
            return ix[j, i]
        def cruce(a, b):   # donde la curva de nivel corta la orilla de un cuadro
            a, b = min(a, b), max(a, b)
            if (a, b) not in ix:
                t = (corte - G[a]) / (G[b] - G[a]); L = lambda f: f(*a) * (1 - t) + f(*b) * t; x, z = L(lambda j, i: X[i]), L(lambda j, i: Z[j]); n = np.array([-L(lambda j, i: gx[j, i]), -1., L(lambda j, i: gz[j, i])]); n /= np.linalg.norm(n)
                ix[a, b] = h.v((x, y - corte, z), tuple(n), (x, z), (x - X[0], z - (V0 - (s.v0 + s.k * (s.A.shape[0] - 1)) / s.esc)) if m is None else m(x, z), k)
            return ix[a, b]
        for j in range(G.shape[0] - 1):
            for i in range(G.shape[1] - 1):
                a = G[j:j + 2, i:i + 2]
                if dentro(X[i:i + 2], Z[j:j + 2], a):
                    if corte is not None and a.min() <= corte:
                        e = [(j + 1, i), (j + 1, i + 1), (j, i + 1), (j, i)]; p = []
                        for u, w in zip(e, e[1:] + e[:1]):
                            if G[u] > corte: p.append(ver(*u))
                            if (G[u] > corte) != (G[w] > corte): p.append(cruce(u, w))
                        [h.f((p[0], p[c], p[c + 1]), im) for c in range(1, len(p) - 1)]; continue
                    p = [ver(j + 1, i), ver(j + 1, i + 1), ver(j, i + 1), ver(j, i)]   # la diagonal, por donde menos quiebra
                    if a.max() - a.min() < 1e-4: h.f(p, im)
                    elif abs(a[1, 0] - a[0, 1]) < abs(a[1, 1] - a[0, 0]): h.f((p[0], p[1], p[2]), im); h.f((p[0], p[2], p[3]), im)
                    else: h.f((p[0], p[1], p[3]), im); h.f((p[1], p[2], p[3]), im)
