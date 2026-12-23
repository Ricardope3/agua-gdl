"""Tracería gótica pintada: paños de aguja, redes de ventana, rosetones y pretiles, dibujados con numpy como campos de distancia (negativo dentro del hueco).
Modelarla hoyo por hoyo se comería los triángulos; pintada, el horno le pone la luz. Metros; x al centro del lienzo, y desde abajo."""
from math import pi, sin, cos, sqrt, hypot
import numpy as np
srgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)

class Lienzo:
    def __init__(s, w, h, px=48.): H, W = int(round(h * px)), int(round(w * px)); s.y, s.x = np.mgrid[0:H, 0:W].astype(np.float32) / px + .5 / px; s.x -= w / 2; s.w, s.h, s.px = w, h, px; s.d = np.full((H, W), 9., np.float32); s.r = s.d.copy(); s.v = s.d.copy()   # d: huecos; r: nervios de relieve; v: de los huecos, los que llevan vidrio
    # ---- formas ----
    def _uv(s, cx, cy, g=0.): c, q = cos(g), sin(g); x, y = s.x - cx, s.y - cy; return x * c + y * q, y * c - x * q
    def circ(s, cx, cy, r): return np.hypot(s.x - cx, s.y - cy) - r
    def elip(s, cx, cy, a, b, g=0.): u, v = s._uv(cx, cy, g); k = np.hypot(u / a, v / b); return k * (k - 1) / np.maximum(np.hypot(u / a / a, v / b / b), 1e-4)
    def hoja(s, cx, cy, l, w, g=0.): u, v = s._uv(cx, cy, g); R = (l * l + w * w) / 2 / w; return np.maximum(np.hypot(u, v - (R - w)), np.hypot(u, v + (R - w))) - R   # l, w: medio largo y medio ancho
    def lob(s, cx, cy, r, n, g=pi / 2, k=None): k = k or {3: .5, 4: .44, 5: .37, 6: .33}.get(n, .3); return np.minimum.reduce([s.circ(cx + r * (1 - k) * cos(g + 2 * pi * i / n), cy + r * (1 - k) * sin(g + 2 * pi * i / n), r * k) for i in range(n)])
    def petalo(s, cx, cy, r0, r1, g, w0, w1): u, v = s._uv(cx, cy, g); f = r1 - w1; hw = w0 + (w1 - w0) * np.clip((u - r0) / max(f - r0, 1e-3), 0, 1); return np.where(u < f, np.maximum(abs(v) - hw, r0 - u), np.hypot(u - f, v) - w1)   # del centro hacia afuera, redondo en la punta; w: medios anchos
    def ojiva(s, cx, y0, w, h, f=1.):
        R = f * w; e = R - w / 2; ys = y0 + h - sqrt(R * R - e * e); return np.where(s.y > ys, np.maximum(np.hypot(s.x - cx + e, s.y - ys), np.hypot(s.x - cx - e, s.y - ys)) - R, np.maximum(abs(s.x - cx) - w / 2, y0 - s.y))
    def marco(s, x0, y0, x1, y1): return np.maximum(np.maximum(x0 - s.x, s.x - x1), np.maximum(y0 - s.y, s.y - y1))
    def tri(s, P):   # polígono convexo contra el reloj
        return np.maximum.reduce([((y1 - y0) * (s.x - x0) - (x1 - x0) * (s.y - y0)) / hypot(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1])])
    # ---- poner ----
    def abre(s, *D, en=None, vidrio=False):
        for d in D:
            d = d if en is None else np.maximum(d, en); s.d = np.minimum(s.d, d)
            if vidrio: s.v = np.minimum(s.v, d)
    def nervio(s, *D):   # contornos en relieve, sin abrir
        for d in D: s.r = np.minimum(s.r, abs(d))
    # ---- pintar ----
    def pinta(s, piedra, hueco='#2c2e30', claro=1.13, surco=.62, borde=.04, plomo=None, cplomo='#8d8c86', grueso=.03, varia=.05, semilla=1):
        """Devuelve (imagen, altura para el relieve, máscara del vidrio)."""
        az = np.random.default_rng(semilla); H, W = s.d.shape; paso = max(4, int(s.px * .16)); ru = np.kron(az.random((H // paso + 1, W // paso + 1)), np.ones((paso, paso)))[:H, :W] - .5; d = s.d; f = np.ones((H, W), np.float32) * (1 + varia * ru * 2)
        f = np.where((d >= 0) & (d < borde), f * claro, f); f = np.where((d >= borde) & (d < borde * 1.8), f * surco, f); f = np.where((s.r < borde * .55) & (d > borde), claro, f); f = np.where((s.r >= borde * .55) & (s.r < borde * 1.25) & (d > borde), f * surco, f); im = srgb(piedra) * f[..., None]; h = srgb(hueco) * (1 + .3 * ru[..., None])
        if plomo is not None: h = np.where((plomo < grueso / 2)[..., None], srgb(cplomo), h)
        a = np.clip(-d * s.px + .5, 0, 1)[..., None]; im = im * (1 - a) + h * a; m = np.clip(-s.v * s.px + .5, 0, 1)
        if plomo is not None: m = m * (plomo >= grueso / 2)
        return im.astype(np.float32), np.clip(d / borde / 2, 0, 1).astype(np.float32), m.astype(np.float32)
    def cuadros(s, a, b, x0=0., y0=0.): u, v = (s.x - x0) / a, (s.y - y0) / b; return np.minimum(abs(u - np.round(u)) * a, abs(v - np.round(v)) * b)   # distancia a una cuadrícula
    def pedazos(s, t, semilla=3, estira=1.):
        """Distancia a los plomos de un vitral de pedazos irregulares de unos t metros (celdas de Voronoi)."""
        az = np.random.default_rng(semilla); nx, ny = int(s.w / t) + 3, int(s.h / t / estira) + 3; gx = (np.arange(nx) - nx / 2)[None, :] * t + az.random((ny, nx)) * t; gy = (np.arange(ny) - 1)[:, None] * t * estira + az.random((ny, nx)) * t * estira; P = np.c_[gx.ravel(), gy.ravel()]; d1 = np.full(s.x.shape, 9., np.float32); d2 = d1.copy()
        for px, py in P:
            q = np.hypot(s.x - px, (s.y - py) / estira); d2 = np.where(q < d1, d1, np.minimum(d2, q)); d1 = np.minimum(d1, q)
        return (d2 - d1) / 2

# ---- dibujos ----
def trebol(L, x, y, r, g=pi / 2, aro=True, **k): L.abre(L.lob(x, y, r * .8, 3, g), **k); L.nervio(L.circ(x, y, r)) if aro else None
def cuadri(L, x, y, r, g=0., aro=True, **k): L.abre(L.lob(x, y, r * .84, 4, g), **k); L.nervio(L.circ(x, y, r)) if aro else None
def roseta(L, x, y, r, n, nucleo=.2, **k):   # pétalos alrededor de un ojo
    w1 = r * sin(pi / n) * .78; [L.abre(L.petalo(x, y, r * (nucleo + .13), r * .97, 2 * pi * i / n + pi / 2, r * (nucleo + .13) * sin(pi / n) * .5, w1), **k) for i in range(n)]; L.abre(L.circ(x, y, r * nucleo * .72), **k); L.nervio(L.circ(x, y, r * nucleo * 1.15), L.circ(x, y, r * 1.04))
def filas_de(S, w0, w1, parte=.395, razon=.97, barra=.12, minimo=.3):
    """Los tableros de una cara de aguja de S metros, casi cuadrados: [(abajo, arriba, medio ancho del hueco)]. parte: qué tanto de la cara ocupa medio hueco."""
    w = lambda t: (w0 + (w1 - w0) * t / S) * parte; o = []; t = barra
    while w(t) * 2 > minimo:
        a = 2 * w(t) * razon
        for _ in range(6): a = 2 * w(t + a / 2) * razon
        if t + a > S - .4: break
        o.append((t, t + a, w(t + a / 2))); t += a + barra * (1 if t < S * .6 else .7)
    return o
def paño(L, filas, diag):
    """Los dibujos de cada tablero, de abajo arriba, como en las fotos: los de las caras de los puntos cardinales y los de las diagonales."""
    for i, (a, b, q) in enumerate(filas):
        c = (a + b) / 2; m = L.marco(-q, a, q, b); L.nervio(m); u = min(q, (b - a) / 2); esq = lambda k, r, f=trebol, ss=(-1, 1): [f(L, sx * (q - k * u), c + sy * ((b - a) / 2 - k * u), r * u, en=m) for sx in (-1, 1) for sy in ss]
        if not diag:
            if i in (0, 1, 5):
                r = (.97, .84, .9)[(0, 1, 5).index(i)] * u; y = c - (.0, .1 * u, 0)[(0, 1, 5).index(i)]; roseta(L, 0, y, r * (.74 if i == 0 else .97), 12, .2 if i else .22, en=m)
                if i == 0: [L.abre(L.hoja(r * .9 * cos(t), y + r * .9 * sin(t), r * .185, r * .055, t + pi / 2), en=m) for t in [2 * pi * (j + .5) / 12 for j in range(12)]]; L.nervio(L.circ(0, y, r)); esq(.17, .15)
                elif i == 1: esq(.2, .19, cuadri, (1,)); esq(.17, .15, trebol, (-1,)); L.abre(L.hoja(0, b - .1 * u, .22 * u, .045 * u), en=m)
                else: esq(.16, .13)
            elif i == 2: L.abre(L.circ(0, c, .17 * u)); L.nervio(L.circ(0, c, .27 * u), L.circ(0, c, .97 * u)); [(L.abre(*[L.circ(.66 * u * cos(t) + .12 * u * cos(e + t), c + .66 * u * sin(t) + .12 * u * sin(e + t), .075 * u) for e in (0, 2.1, 4.2)]), L.nervio(L.circ(.66 * u * cos(t), c + .66 * u * sin(t), .245 * u))) for t in [2 * pi * j / 8 for j in range(8)]]; esq(.13, .1)
            elif i == 3: [(L.abre(L.hoja(.56 * u * sx, c + .56 * u * sy, .42 * u, .17 * u, sx * sy * pi / 4), en=m), L.nervio(L.hoja(.54 * u * sx, c + .54 * u * sy, .6 * u, .27 * u, sx * sy * pi / 4))) for sx in (-1, 1) for sy in (-1, 1)]; [trebol(L, .72 * u * cos(t), c + .72 * u * sin(t), .17 * u, t) for t in (0, pi / 2, pi, 3 * pi / 2)]
            elif i in (4, 6): [trebol(L, .5 * u * cos(t), c + .5 * u * sin(t), .36 * u, t) for t in [pi / 2 * j for j in range(4)]]; L.nervio(L.circ(0, c, .95 * u)); esq(.13, .1); L.abre(*[L.circ(.74 * u * cos(t), c + .74 * u * sin(t), .07 * u) for t in [pi / 4 + pi / 2 * j for j in range(4)]])
            elif i == 7: cuadri(L, 0, c, .42 * u); [(L.abre(L.hoja(.7 * u * sx, c + .7 * u * sy, .26 * u, .1 * u, -sx * sy * pi / 4), en=m)) for sx in (-1, 1) for sy in (-1, 1)]; L.nervio(L.circ(0, c, .92 * u))
            elif i == 8: roseta(L, 0, c, .86 * u, 6, .2, en=m); esq(.12, .09)
            else: cuadri(L, 0, c, .8 * u, pi / 4 if i % 2 else 0, en=m)
        else:
            H = (b - a) / 2
            if i == 0: L.abre(L.elip(-.42 * u, c - .42 * H, .42 * u, .2 * u, .1), L.elip(-.28 * u, c + .28 * H, .2 * u, .33 * u, -.5), L.elip(.45 * u, c + .3 * H, .17 * u, .5 * H, .12), en=m); L.nervio(L.elip(-.42 * u, c - .42 * H, .5 * u, .28 * u, .1), L.elip(-.28 * u, c + .28 * H, .27 * u, .42 * u, -.5), L.elip(.45 * u, c + .3 * H, .25 * u, .58 * H, .12)); trebol(L, .5 * u, c - .55 * H, .24 * u); trebol(L, .02 * u, c - .78 * H, .15 * u); trebol(L, -.72 * u, c + .78 * H, .16 * u); trebol(L, .06 * u, c + .82 * H, .13 * u); trebol(L, .82 * u, c - .84 * H, .11 * u)
            elif i in (1, 5): [(L.abre(L.elip(x * u, c + y * H, .21 * u, .29 * u, g), en=m), L.nervio(L.elip(x * u, c + y * H, .28 * u, .37 * u, g))) for x, y, g in ((0, .52, 0), (-.36, -.02, .35), (.36, -.02, -.35))]; [(L.abre(L.ojiva(x * u, a + .08 * u, .5 * u, .62 * u), en=m), L.nervio(L.ojiva(x * u, a + .02 * u, .64 * u, .76 * u))) for x in (-.5, .5)]; [L.abre(L.tri([(sx * .9 * u, b - .1 * u), (sx * .42 * u, b - .1 * u), (sx * .86 * u, b - .55 * u)][::sx]), en=m) for sx in (-1, 1)]
            elif i == 2: cuadri(L, 0, c + .34 * H, .5 * u); [(L.abre(L.ojiva(x * u, a + .06 * u, .56 * u, .86 * u), en=m), L.nervio(L.ojiva(x * u, a, .72 * u, 1.02 * u))) for x in (-.46, .46)]; esq(.16, .13, trebol, (1,))
            elif i == 3: [cuadri(L, sx * .47 * u, c + sy * .47 * H, .44 * u, pi / 4 * (sx * sy < 0)) for sx in (-1, 1) for sy in (-1, 1)]; L.abre(L.circ(0, c, .09 * u))
            elif i == 4: [(L.abre(L.elip(x * u, c + y * H, .19 * u, .27 * u, g), en=m), L.nervio(L.elip(x * u, c + y * H, .26 * u, .35 * u, g))) for x, y, g in ((-.3, .5, .5), (.3, .5, -.5), (0, .02, 0))]; [L.abre(L.ojiva(x * u, a + .06 * u, .5 * u, .6 * u), en=m) for x in (-.48, .48)]; [L.abre(L.circ(sx * .74 * u, c - .02 * H, .09 * u)) for sx in (-1, 1)]
            elif i == 6: cuadri(L, 0, c, .78 * u); esq(.12, .09)
            elif i == 7: cuadri(L, 0, c - .22 * H, .56 * u); [trebol(L, sx * .52 * u, c + .62 * H, .27 * u) for sx in (-1, 1)]
            else: trebol(L, 0, c, .8 * u, en=m)
def red_ventana(L, w, h, luces=0, r=.2, y0=0., f=1., sep=2.12):
    """Una ventana apuntada: lancetas abajo (si hay luces) y arriba una red de cuadrifolios y tréboles hasta la orilla. La red es toda la ventana si luces = 0."""
    A = L.ojiva(0, y0, w, h, f); ys = y0
    if luces:
        q = (w - .11 * (luces + 1)) / luces; ys = y0 + h - .866 * w; D = [L.ojiva(-w / 2 + .11 + q / 2 + i * (q + .11), y0 + .04, q, ys - y0 + (.38 * w if i == (luces - 1) / 2 and luces > 1 else .24 * w) - .04 - (.12 * w if luces > 2 and 0 < i < luces - 1 else 0)) for i in range(luces)]; L.abre(*D, vidrio=True); lib = np.minimum.reduce(D); L.nervio(*[np.where(L.y > ys - .4, d - .07, 9.) for d in D])
    else: lib = np.full(A.shape, 9., np.float32)
    libre = lambda x, y, q: (lambda i, j: A[j, i] < -q * 1.05 and lib[j, i] > q * .92)(min(max(int((x + L.w / 2) * L.px), 0), A.shape[1] - 1), min(max(int(y * L.px), 0), A.shape[0] - 1)); dy = r * sep * .866; k = 0; y = (ys if luces else y0) + r * .7
    while y < y0 + h:
        n = int(w / r / sep) + 2; [((cuadri if (i + k) % 2 else trebol)(L, x, y, r * 1.02, pi / 2 * (1 if k % 2 else -1) if not (i + k) % 2 else pi / 4 * (k % 2), vidrio=True)) for i in range(-n, n + 1) for x in [(i + .5 * (k % 2)) * r * sep] if libre(x, y, r)]; y += dy; k += 1
    return A
