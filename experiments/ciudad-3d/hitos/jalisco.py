"""Estadio Jalisco: el anillo de concreto con sus cuarenta y ocho marcos, las costillas de la grada alta, las escaleras en zigzag, el techo de lámina y la cancha hundida.
Ejes: y hacia la cabecera norte (rumbo 25°), x hacia el oriente, z desde el pasto, que queda dos metros y medio abajo de la calle. Todo se dice con «j», el marco (48; el 0 y el 47 abrazan el eje sur, el 11 y el 12 el oriente, el 23 y el 24 el norte), y «w», metros hacia afuera del pretil blanco de la cancha.
Medido en cuatro fotos de Commons desde las gradas, dos tomas de la calle de KartaView y la planta de OpenStreetMap; ninguna altura es oficial."""
from math import atan2, cos, degrees, hypot, pi, radians, sin
import numpy as np
from akron import _az, _h
CENTRO, GIRO, HONDO = (2112.64, 3899.31), -25.15, 2.5
_c, _s = cos(radians(GIRO)), sin(radians(GIRO))
def _r(p): return (p[0] * _c - p[1] * _s, p[0] * _s + p[1] * _c, p[2] - HONDO)

# ---- la planta: el pretil es una superelipse; todo lo demás son curvas paralelas a ella ----
_A = np.linspace(0, 2 * pi, 7201)
def _base(a, b, n, x0, y0):
    c, s = np.cos(_A), np.sin(_A); r = (np.abs(c / a) ** n + np.abs(s / b) ** n) ** (-1 / n); C = np.stack([x0 + r * c, y0 + r * s], -1); D = np.gradient(C, axis=0); D[0] = D[-1] = (D[1] + D[-2]) / 2; D /= np.linalg.norm(D, axis=1)[:, None]; return C, np.stack([D[:, 1], -D[:, 0]], -1)
_C0, _N0 = _base(50.75, 67.49, 3.04, .8, -.63)
_T = [2.51, 11.06, 17.6, 23.54, 29.02, 34.41, 40.04, 46.33, 53.22, 61.22, 71.57, 83.83]   # grados desde el eje de la cabecera
_F = np.radians([-90 + t for t in _T] + [90 - t for t in _T[::-1]] + [90 + t for t in _T] + [270 - t for t in _T[::-1]]); _F = np.r_[_F[-1] - 2 * pi, _F, _F[0] + 2 * pi]
def ang(j): j = np.asarray(j, float); q = np.floor(j / 48); return np.interp(j - 48 * q, np.arange(-1, 49), _F) + 2 * pi * q
def _en0(f, A): f = np.mod(f, 2 * pi); return np.stack([np.interp(f, _A, A[:, 0]), np.interp(f, _A, A[:, 1])], -1)
def XY(j, w): f = ang(j); return _en0(f, _C0) + np.asarray(w, float)[..., None] * _en0(f, _N0)
def P(j, w, z=0.): x, y = XY(j, np.float64(w)); return (float(x), float(y), float(z))
def gr(j): n = _en0(ang(j), _N0); return degrees(atan2(n[1], n[0]))   # hacia dónde mira la calle
def largo(j, w, dj=1.): return float(np.linalg.norm(XY(j + dj / 2, np.float64(w)) - XY(j - dj / 2, np.float64(w))))
def J(q, k): return {'SE': k - 1, 'NE': 24 - k, 'NW': 23 + k, 'SW': 48 - k}[q]   # k: marcos desde el eje de la cabecera
def desnivel(dx, dy): return .0102 * dx - .0068 * dy
def piso(x, y): X, Y, _ = _r((x, y, 0)); return HONDO + desnivel(X, Y)   # el suelo de afuera, contado desde el pasto
def pisoj(j, w): return piso(*XY(j, np.float64(w)))

# ---- barridos ----
# ---- el hueco del techo: recto en las cabeceras, sesgado en las esquinas y casi a plomo del pretil en los costados; entre marco y marco, una recta ----
_LB = [10.6, 10.4, 10.1, 9.7, 7.6, 4.6, 1.9, .4, 0., .1, .4, .6]; _LB = _LB + _LB[::-1] + _LB + _LB[::-1] + _LB[:1]
def lb(j): return float(np.interp(np.mod(j, 48), range(49), _LB))
def lz(j): t = radians(gr(j)); return 35.35 - .35 * sin(t) - .3 * cos(2 * t)   # la orilla de abajo de la cinta
def _largos(w, n=4): J_ = np.arange(0, 48 + 1e-9, 1 / n); p = XY(J_, np.full(len(J_), w)); return J_, np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
_J, _S = _largos(23.5); MEDIA = _S[-1] / 2
def corrido(u, j): a = float(np.interp(np.mod(j - u, 48), _J, _S)); return float(np.interp(j - u, _J, _S) if j - u >= 0 else 0) - MEDIA * np.floor(a / MEDIA) + float(np.interp(j, _J, _S) - np.interp(j - u, _J, _S))   # metros a lo largo del antepecho, seguidos dentro de cada pieza
def trozos(a, b, lim): c = [a] + [lim * k for k in range(int(np.floor(a / lim)) - 1, int(np.ceil(b / lim)) + 2) if a + 1e-6 < lim * k < b - 1e-6] + [b]; return list(zip(c, c[1:]))
def manta(h, j0, j1, perfil, mat, n=2, m=None, lim=3., filo=False):
    """Barre el perfil [(w, z)…] del marco j0 al j1; w y z pueden ser funciones de j. De abajo arriba ve a la calle; de arriba abajo, a la cancha; hacia adentro, al cielo; hacia afuera, al suelo."""
    va = lambda v, J: np.array([v(j) for j in J], float) if callable(v) else np.full(len(J), float(v))
    for a, b in trozos(j0, j1, lim):
        J_ = np.linspace(a, b, max(2, round((b - a) * n) + 1)); f = ang(J_); C, N = _en0(f, _C0), _en0(f, _N0); W, Z = np.array([va(q, J_) for q, _ in perfil]), np.array([va(q, J_) for _, q in perfil])
        t = np.stack([np.diff(W, axis=0), np.diff(Z, axis=0)], -1); t /= np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-9); T = np.concatenate([t[:1], t[:-1] + t[1:], t[-1:]]); V = np.r_[0, np.cumsum(np.hypot(np.diff(W, axis=0), np.diff(Z, axis=0)).max(1))]
        for i0, i1, q in ([(i, i + 2, t[[i, i]]) for i in range(len(perfil) - 1)] if filo else [(0, len(perfil), T)]):
            n_ = np.concatenate([N[None] * q[..., 1:2], -q[..., 0:1]], -1); n_ /= np.maximum(np.linalg.norm(n_, axis=-1, keepdims=True), 1e-9); h.malla(np.dstack([C[None] + W[i0:i1, :, None] * N[None], Z[i0:i1]]), mat, normales=n_, m=(lambda i, j, p, i0=i0: m(J_[j] - a, V[i + i0], J_[j])) if m else None)
def viga(h, j0, j1, w0, w1, z0, z1, mat, n=2, lados='aifb'):   # una barra de sección rectangular a lo largo del anillo: afuera, interior, fondo, arriba
    if 'a' in lados: manta(h, j0, j1, [(w1, z0), (w1, z1)], mat, n)
    if 'b' in lados: manta(h, j0, j1, [(w1, z1), (w0, z1)], mat, n)
    if 'i' in lados: manta(h, j0, j1, [(w0, z1), (w0, z0)], mat, n)
    if 'f' in lados: manta(h, j0, j1, [(w0, z0), (w1, z0)], mat, n)
def radial(h, j, w=0., z=0.): return h.en(*P(j, w, z), gr(j))   # x hacia afuera, y a lo largo, contra el reloj
def adentro(h, j, w, z): return h.en(*P(j, w, z), gr(j) - 90)    # lo que ve a la cancha
def afuera(h, j, w, z): return h.en(*P(j, w, z), gr(j) + 90)     # lo que ve a la calle

# ---- los niveles, en (w, z) ----
B1, B2_, B3_ = [(9.4, 3.84), (.9, .6)], [(20.9, 8.2), (12.4, 4.65)], [(28., 10.4), (24., 8.75)]   # grada baja, de arriba abajo
A1, A2 = [(31.62, 23.65), (24.14, 18.26)], [(41.66, 30.62), (35.31, 26.19)]                       # grada alta
T2, T3, T4 = (9.52, 10.70), (15.40, 16.83), (27.70, 29.00)                                       # las tres trabes que amarran las columnas
WC, WF = (41.55, 42.65), 46.75                                                                    # columna, cara de fuera de la aleta
def _en(L, w): (a, z), (b, y) = L; return z + (y - z) * (w - a) / (b - a)

def cancha(k=4):   # franjas anchas a lo ancho, el desgaste de las áreas y la tierra pelada detrás de la portería sur
    U, V = 96., 136.; W, H = round(U * k), round(V * k); x, y = (np.arange(W) + .5) / k - U / 2, (np.arange(H) + .5)[:, None] / k - V / 2; dentro = 1 / (1 + np.exp((np.maximum(abs(x) - 36.5, abs(y) - 55.) + 0 * y) * 2)); c = np.sign(np.sin(pi * (y + 52.5) / 5.25)) * dentro; q = np.clip(.5 + .20 * c + .10 * _az(H, W, k, 1.5, 2., 5) + .08 * _az(H, W, k, .3, .3, 6), 0, 1)[..., None]
    C = _h('#587c38') * (1 - q) + _h('#7c9f4c') * q; g = np.exp(-(x / 5.) ** 2 - ((abs(y) - 49.5) / 3.) ** 2) * .5 + np.exp(-(x / 2.) ** 2 - ((abs(y) - 41.5) / 1.2) ** 2) * .4; g = g + np.exp(-((x - 10) / 17.) ** 2 - ((y + 60.5) / 4.) ** 2) * .85 + np.exp(-((x - 36.6) / 1.7) ** 2 - ((y + 34) / 17.) ** 2) * .5 + (1 - dentro) * .12; g = np.clip(g * (1 + .7 * _az(H, W, k, .8, .8, 7)), 0, .82)[..., None]; return (C * (1 - g) + _h('#94826a') * g).astype(np.float32)
def pantalla(k=12):   # el tablero apagado casi del todo: fondo oscuro, un campo rojo y uno verde, sin anuncios
    W, H = round(9.8 * k), round(5.2 * k); I = np.ones((H, W, 3)) * _h('#17181c'); x, y = (np.arange(W) + .5) / k, (np.arange(H) + .5)[:, None] / k; a = (x > .2) & (x < 9.6) & (y > .2) & (y < 5.); p = np.clip((y - .2) / 4.8, 0, 1) + 0 * x; I[a] = np.where((p < .42)[..., None], _h('#3c6b34') * (.8 + .3 * p[..., None]), _h('#7e2028') * (1.25 - .5 * p[..., None]))[a]; I[a & (p > .4) & (p < .44)] = _h('#cfc9bb'); return I.astype(np.float32)

def tablas(k=14):   # el antepecho de la grada alta: tableros lisos de colores, sin una sola letra
    W, H = round(MEDIA * k), round(1.4 * k); I = np.zeros((H, W, 3)); az = np.random.default_rng(11); x = 0.; cs = ['#23262a', '#dfe2e0', '#5c9fcd', '#d99b7e', '#3f9a58', '#23262a', '#e0c24a', '#b9bcba', '#7c2f38', '#2f5f9c', '#dfe2e0', '#8c9093']; i = 0
    while x < MEDIA:
        l = az.uniform(6, 14); l = MEDIA - x if MEDIA - x - l < 5 else l; I[:, round(x * k):round((x + l) * k)] = _h(cs[i % len(cs)]) * az.uniform(.92, 1.04); I[:, round(x * k):round(x * k) + 2] *= .45; x += l; i += az.integers(1, 5)
    I[:2] *= .6; I[-2:] *= .8; return np.clip(I, 0, 1).astype(np.float32)
def tablas(k=14):   # el antepecho de la grada alta: tableros lisos de colores, sin una sola letra
    W, H = round(MEDIA * k), round(1.4 * k); I = np.zeros((H, W, 3)); az = np.random.default_rng(11); x = 0.; cs = ['#2a2d31', '#eef1f2', '#6bb0dd', '#e2a98d', '#48a765', '#2a2d31', '#ead05a', '#c9ccca', '#8c3843', '#3b6cad', '#eef1f2', '#9a9ea1']; i = 0
    while x < MEDIA:
        l = az.uniform(6, 14); l = MEDIA - x if MEDIA - x - l < 5 else l; I[:, round(x * k):round((x + l) * k)] = _h(cs[i % len(cs)]) * az.uniform(.94, 1.03); I[:, round(x * k):round(x * k) + 2] *= .45; x += l; i += az.integers(1, 5)
    I[:2] *= .6; I[-2:] *= .8; return np.clip(I, 0, 1).astype(np.float32)
def materiales(mt):
    mt.liso('concreto_j', '#cdc6bb', '#bfb8ad', grano=.06, mancha=.14, sucio=.32, veta=.20, bump=.15); mt.liso('concretob_j', '#c2bbb0', '#b3aca1', grano=.06, mancha=.16, sucio=.40, veta=.24, bump=.15); mt.liso('sombra_j', '#5a5651', '#66625d', bump=0, sucio=.2); mt.liso('trabe_j', '#d8d2c8', '#cbc5ba', grano=.05, mancha=.12, sucio=.28, veta=.22, bump=.15); mt.liso('huella_j', '#b3b1ab', '#a5a39d', bump=0, sucio=.3, mancha=.2)
    mt.piedra('piedra_j', '#47464a', '#58565b', '#a9a59c', .34, .42, .045, .2, .1, .3, .1, .2, tipo=2); mt.piedra('piedrag_j', '#66645f', '#7b7871', '#c9c3b6', .34, .42, .05, .2, .1, .3, .1, .2, tipo=2); mt.piedra('ladrillo_j', '#bd7a5c', '#ad6c50', '#c4a48e', .2, .42, .02, .2, .08, .3, .06, .1, tipo=0)
    mt.piedra('butaca_j', '#ea6072', '#d64e60', '#6d3a40', .91, .56, .12, .12, .03, .1, .05, .1, tipo=3); mt.piedra('naranja_j', '#ee8440', '#dd7433', '#9a5a3a', .91, .56, .12, .12, .03, .1, .05, .1, tipo=3); mt.piedra('tapada_j', '#5c2a35', '#4c202b', '#b8998f', .91, 40., .22, .2, .05, .2, .06, 0, tipo=3); mt.piedra('gris_j', '#e6ebf2', '#d5dbe3', '#747980', .91, 40., .2, .16, .05, .2, .06, 0, tipo=3)
    mt.piedra('morada_j', '#b0808b', '#9d6e79', '#5b383f', .922, 40., .19, .26, .06, .25, .08, 0, tipo=3); mt.piedra('verde_j', '#c0c9ce', '#adb7bd', '#69757a', .922, 40., .19, .24, .06, .25, .08, 0, tipo=3); mt.piedra('pasillo_j', '#cda95e', '#b99448', '#918b82', .455, 9., .16, .14, .03, .2, .06, 0, tipo=3)
    mt.piedra('lamina_j', '#4f4741', '#453e38', '#302a26', 80., .9, .24, .12, .05, .1, .04, 0, tipo=3); mt.piedra('techo_j', '#c3c4c1', '#b6b7b4', '#94958f', 80., 1.1, .13, .2, .05, .3, .05, 0, tipo=3); mt.liso('labio_j', '#c6ced6', '#b7bfc7', bump=0, sucio=.2, mancha=.16, veta=.3); mt.liso('orilla_j', '#77787a', '#6b6c6e', bump=0, sucio=.2)
    mt.liso('blanco_j', '#f3f6fb', '#e7eaef', grano=.05, mancha=.10, sucio=.2, veta=.12, bump=0); mt.liso('amarillo_j', '#e6ad38', '#d99f2d', bump=0, sucio=.22, mancha=.12); mt.liso('guinda_j', '#8d3640', '#7c2e37', bump=0, sucio=.2); mt.liso('azul_j', '#2d4ba6', '#27429a', bump=0, sucio=.2, mancha=.12); mt.liso('zocalo_j', '#41609f', '#385592', bump=0, sucio=.25, mancha=.2); mt.liso('lona_j', '#5295e6', '#4688da', bump=0, sucio=.12); mt.liso('alfombra_j', '#2c5cc0', '#2752b2', bump=0, sucio=.15); mt.liso('negro_j', '#26282a', '#323436', bump=0, sucio=.2); mt.liso('caja_j', '#5c6065', '#50545a', bump=0, sucio=.22, mancha=.2); mt.liso('cajac_j', '#646166', '#58555a', bump=0, sucio=.22, mancha=.2); mt.liso('grisl_j', '#b4b8bc', '#a5a9ad', bump=0, sucio=.28, mancha=.2); mt.liso('panel_j', '#c8c9ce', '#b9babf', bump=0, sucio=.28, mancha=.2); mt.liso('tubo_j', '#2f8268', '#28745c', bump=0, sucio=.2)
    mt.liso('linea_j', '#f0f2ec', bump=0, sucio=0); mt.pintado('cancha_j', cancha(), 96., 136., sucio=.1, mancha=.08, repite=False); mt.liso('tierra_j', '#a08e7c', '#8f7d6c', bump=0, mancha=.3); mt.pintado('tablas_j', tablas(), MEDIA, 1.4, sucio=.2, mancha=.06)
    mt.vidrio('vidrio_j', '#30363b', '#ffd9a0', .5, .07, '#8d8f8e', 1.5); mt.vidrio('puertas_j', '#3a4148', '#ffdca8', .45, .55, '#b4b3ad', 2.6); mt.pintado('pantalla_j', pantalla(), 9.8, 5.2, sucio=0, mancha=0, repite=False, luz='#ffffff', brillo=.8); mt.liso('foco_j', '#f6f6f2', bump=0, sucio=0, luz='#f4f7ff', brillo=5.); mt.liso('lampara_j', '#f1eee4', bump=0, sucio=.1, luz='#ffe2ae', brillo=2.4); mt.liso('marcador_j', '#a89c8e', '#988c7e', bump=0, sucio=.2); mt.liso('explanada_j', '#a9a59c', '#9b978e', grano=.1, mancha=.3, bump=0, sucio=.25)

# ---- por fuera: marcos, trabes, costillas y galerías ----
DOBLES = {J('NE', 5), J('NW', 5), J('SW', 8), J('SE', 8)}   # donde el edificio se parte: dos columnas pegadas
def marcos(h):
    for j in range(48):
        z0 = pisoj(j, 42.) - .9; d = .95 if j in DOBLES else 0.; b = .42 if d else .5
        for y in ((-d / 2, d / 2) if d else (0.,)):
            with radial(h, j):
                with h.fino(1.15): h.losa([(WC[0], z0), (WC[1], z0), (WC[1], 27.5), (WF, 31.1), (WF, 34.38), (46.2, 34.38), (45.55, 32.5), (45.2, 30.9), (41.55, 28.4)], y - b, y + b, 'concreto_j')
                with h.fino(.8): h.losa([(41.56, 25.9), (41.56, 28.3), (30.2, 19.9), (30.2, 17.3)], y - b * .72, y + b * .72, 'concretob_j')      # el puntal que baja hacia adentro, pegado a las costillas
                with h.fino(.5): h.caja(WC[0] - .02, y - b - .02, z0, WC[1] + .02, y + b + .02, z0 + 2.2, 'zocalo_j', tapa=False)
    with h.fino(.4): h.repite(lambda: h.tubo([(0, 0, 0), (0, 0, 2.2)], .035, 'grisl_j', n=3, tapas=False), [P(j + k / 7, 45.2, 32.3) for j in range(48) for k in range(1, 7)])   # los tubos delgados entre el antepecho y la lámina
def trabes(h):
    with h.fino(.9):
        for z in (T2, T3): viga(h, 0, 48, 41.85, 42.4, *z, 'trabe_j')
        viga(h, 0, 48, 41.7, 42.45, *T4, 'trabe_j', lados='aif')
def costillas(h):
    """La panza de la grada alta: un escalón por fila, visto por abajo."""
    esc = lambda w0, z0, dw, dz, n: [p for i in range(n) for p in ((w0 + dw * i, z0 + dz * i), (w0 + dw * i, z0 + dz * (i + 1)))] + [(w0 + dw * n, z0 + dz * n)]
    for perfil, k in ((esc(35.3, 24.1, .9, .52, 7), .62), (esc(42.3, 29., .75, .5, 4)[:-1] + [(45.3, 31.), (45.3, 32.35)], .8)):
        with h.fino(k):
            for a, b in trozos(0, 48, 2.): _escalera(h, a, b, perfil)
    with h.fino(.5): manta(h, 0, 48, [(45.3, 32.35), (45.08, 32.35), (45.08, 31.95)], 'concreto_j', 2, filo=True)
    with h.fino(.7):   # el muro del pasillo, por bloques: unos cuelgan más que otros
        for j in range(48):
            for a, b, z0, z1, w in ((0, .3, 21.6, 24.12, 35.62), (.3, .7, 22.35, 24.12, 35.3), (.7, 1., 21.6, 24.12, 35.62)):
                manta(h, j + a, j + b, [(w - .5, z0), (w, z0), (w, z1)], 'concretob_j', 3, filo=True)
            for a, w in ((.3, 1), (.7, -1)): q = [P(j + a, x, z) for x, z in ((35.3, 22.35), (35.62, 22.35), (35.62, 24.12), (35.3, 24.12))]; h.plano(q if w > 0 else q[::-1], 'concretob_j')
        manta(h, 0, 48, [(35.2, 24.1), (35.64, 24.1)], 'concretob_j', 2)
def _escalera(h, a, b, perfil):   # un barrido de escalones en una sola hoja, con sus aristas vivas
    J_ = np.linspace(a, b, max(2, round((b - a) * 2) + 1)); h.malla([[P(j, w, z) for j in J_] for w, z in perfil], 'concretob_j', suave=False)
def galerias(h):
    with h.fino(.8):
        for j in range(48):   # el muro de piedra volcánica, con su puerta ancha en medio de algunos claros
            z = lambda q: pisoj(q, 37.) - .9
            if j % 4 == 1: L = largo(j + .5, 37.); d = 2.1 / L; manta(h, j, j + .5 - d, [(37.2, z), (37.2, 7.6)], 'piedra_j', 3); manta(h, j + .5 + d, j + 1, [(37.2, z), (37.2, 7.6)], 'piedra_j', 3); manta(h, j + .5 - d, j + .5 + d, [(37.2, lambda q: pisoj(q, 37.) + 3.), (37.2, 7.6)], 'concretob_j', 2); manta(h, j + .5 - d, j + .5 + d, [(35.9, z), (35.9, 7.)], 'negro_j', 2)
            else: manta(h, j, j + 1, [(37.2, z), (37.2, 7.6)], 'piedra_j', 2)
            for a, b in (((j, j + .5 - d), (j + .5 + d, j + 1)) if j % 4 == 1 else ((j, j + 1),)):
                with h.fino(.6): manta(h, a, b, [(37.24, z), (37.24, lambda q: pisoj(q, 37.) + 1.25), (37.2, lambda q: pisoj(q, 37.) + 1.26)], 'zocalo_j', 2)
    with h.fino(.75):
        for z in (7.6, 13.9): viga(h, 0, 48, 37.3, 37.52, z, z + 1.4, 'concreto_j', lados='aib'); manta(h, 0, 48, [(34.6, z), (37.52, z)], 'concretob_j', 1)
        manta(h, 0, 48, [(36.2, 10.9), (37.35, 10.9), (37.35, 11.25), (36.2, 11.25)], 'concreto_j', 2, filo=True)
    with h.fino(.6):
        az = np.random.default_rng(5); hoja = lambda u, v, j: (u * 14., v)
        manta(h, 0, 48, [(34.6, 7.9), (34.6, 10.9)], 'puertas_j', 2, hoja); manta(h, 0, 48, [(34.6, 14.2), (34.6, 17.2)], 'puertas_j', 2, hoja)
        for i in range(96):   # el piso de en medio, por medios claros: vidrio, muro claro con su ventana apaisada, o abierto
            q = az.random(); a = i / 2; manta(h, a, a + .5, [(36.25, 11.2), (36.25, 13.9)], 'vidrio_j' if q < .5 else 'panel_j' if q < .86 else 'sombra_j', 2, hoja)
            if .5 <= q < .86:
                with afuera(h, a + .25, 36.32, 12.25): h.plano([(-1.35, 0, 0), (1.35, 0, 0), (1.35, 0, .95), (-1.35, 0, .95)], 'negro_j')
        manta(h, 0, 48, [(34.3, 17.0), (37.52, 17.0)], 'concretob_j', 1); manta(h, 0, 48, [(37.52, 17.0), (37.52, 17.3)], 'concreto_j', 2); manta(h, 0, 48, [(37.52, 17.3), (34.3, 17.3)], 'concretob_j', 1); manta(h, 0, 48, [(37.5, 7.95), (34.6, 7.95)], 'concretob_j', 1); manta(h, 0, 48, [(37.5, 14.2), (34.6, 14.2)], 'concretob_j', 1)
        manta(h, 0, 48, [(33.4, 17.3), (33.4, 22.6)], 'sombra_j', 1)
        for j in range(48):
            for a, b in ((.06, .30), (.42, .66)) if j % 2 else ((.12, .46), (.72, .9)): manta(h, j + a, j + b, [(34.2, 17.3), (34.2, 19.9)], 'ladrillo_j', 3); manta(h, j + a, j + b, [(34.2, 19.9), (33.4, 19.9)], 'ladrillo_j', 1)
    with h.fino(.7):
        for i in range(96):   # los pilares cuadrados de las galerías
            with radial(h, i / 2 + (.02 if i % 2 else 0), 37.85): h.caja(-.24, -.24, pisoj(i / 2, 37.8) - .9, .24, .24, 17.0, 'concreto_j', tapa=False)
    with radial(h, 19.5, 44.), h.fino(.5):   # la torre abierta del elevador, del lado de la avenida
        z0 = pisoj(19.5, 44.) - .4; e = 1.1; c = [(-e, -e), (e, -e), (e, e), (-e, e)]
        for x, y in c: h.tubo([(x, y, z0), (x, y, 19.7)], .09, 'grisl_j', n=4, tapas=False)
        for z in [z0 + .5 + 2.75 * i for i in range(7)]: h.tubo([(x, y, z) for x, y in c + c[:1]], .06, 'grisl_j', n=4, tapas=False)

# ---- escaleras ----
def cinta(h, A, B, mat): h.malla([A, B], mat, suave=False)
def rampa(h, a, s_, pts, w0, w1, mat='concreto_j', alto=1.12, losa=.38, g=.17, cierra=(1, 1)):
    """Un tramo con pretiles macizos a los dos lados: pts = [(s, z)…], s en claros desde el marco a hacia s_ (+1 o −1); entre w0 y w1."""
    q = sorted((a + s_ * s, z) for s, z in pts); f = lambda w, dz: [P(j, w, z + dz) for j, z in q]
    cinta(h, f(w1, -losa), f(w1, alto), mat); cinta(h, f(w1 - g, alto), f(w1 - g, 0), mat); cinta(h, f(w1, alto), f(w1 - g, alto), mat); cinta(h, f(w0, alto), f(w0, -losa), mat); cinta(h, f(w0 + g, 0), f(w0 + g, alto), mat); cinta(h, f(w0 + g, alto), f(w0, alto), mat); cinta(h, f(w0, -losa), f(w1, -losa), 'concretob_j'); cinta(h, f(w1 - g, 0), f(w0 + g, 0), 'huella_j')
    for k, (j, z) in enumerate((q[0], q[-1])):
        if not cierra[k if s_ > 0 else 1 - k]: continue
        c = [(w0, z - losa), (w1, z - losa), (w1, z + alto), (w0, z + alto)]; h.plano([P(j, w, y) for w, y in (c if k == 0 else c[::-1])], mat); h.plano([P(j + (.012 if k == 0 else -.012), w, y) for w, y in (c[::-1] if k == 0 else c)], mat)
GRANDES = [(J(q, a), 1 if q in ('SE', 'NW') else -1, b) for q, L in (('NE', ((3, 2), (7, 6), (11, 10))), ('NW', ((3, 2), (7, 6), (11, 10))), ('SE', ((2, 3), (6, 7), (10, 11))), ('SW', ((2, 3), (6, 7), (10, 11)))) for a, b_ in L for b in ((1 if b_ > a else -1),)]
def escaleras(h):
    with h.fino(1.):
        for a, e, b in GRANDES:
            s_ = e * b   # hacia dónde sube el último tramo: siempre al norte
            z0 = pisoj(a + .5 * s_, 40.)
            rampa(h, a, s_, [(-.24, 16.3), (.07, 16.3), (.29, 18.5), (.69, 18.5), (.955, 21.9), (1.14, 21.9)], 42.75, 45.6)
            rampa(h, a, s_, [(-.24, 16.29), (.07, 16.29), (.41, 13.9), (.80, 13.9), (1.13, 10.3), (1.25, 10.3)], 42.76, 45.59)
            rampa(h, a, s_, [(.06, z0 - .3), (.3, 6.2), (.68, 6.2), (1.0, 9.6), (1.25, 9.6)], 38.5, 41.3, cierra=(0, 1))
            for j, z in ((a, 16.3), (a + s_, 21.9)):   # el puente hacia el pasillo y las ménsulas que cargan los descansos
                with radial(h, j): h.caja(36., -1.3, z - .38, 42.8, 1.3, z, 'concretob_j', base='concretob_j'); h.caja(36., -1.3, z, 42.8, -1.14, z + 1.1, 'concreto_j'); h.caja(36., 1.14, z, 42.8, 1.3, z + 1.1, 'concreto_j')
            with radial(h, a): h.losa([(42.6, 14.6), (45.5, 15.3), (45.5, 15.92), (42.6, 15.92)], -.35, .35, 'concreto_j')
            with radial(h, a + s_): h.losa([(42.6, 20.2), (45.5, 20.9), (45.5, 21.52), (42.6, 21.52)], -.35, .35, 'concreto_j'); h.caja(42.6, -.3, 9.4, 45.4, .3, 9.92, 'concreto_j', base='concreto_j')
PALCOS = [J(q, 8.5) for q in ('NE', 'NW', 'SE', 'SW')]
def palcos(h):
    """La escalera de los palcos: en cada piso, un descanso que sale de la fachada y dos tramos que regresan a la galería."""
    with h.fino(1.):
        for j in PALCOS:
            z0 = pisoj(j, 42.)
            with radial(h, j):
                for i in range(5):
                    z = z0 + 1.6 + 2.93 * i; mat = 'concreto_j'
                    h.caja(43.7, -1.95, z - .35, 46.1, 1.95, z, mat, base='concretob_j'); h.caja(45.93, -1.95, z, 46.1, 1.95, z + 1.12, mat); h.caja(43.7, -1.95, z, 45.93, -1.78, z + 1.12, mat); h.caja(43.7, 1.78, z, 45.93, 1.95, z + 1.12, mat)
                    for y0, y1, z1 in ((-1.95, -.1, z - 1.46), (.1, 1.95, z + 1.46)):   # tramo de abajo, tramo de arriba
                        if i == 0 and z1 < z: z1 = z0 - .1
                        c = [(38.6, z1 - .35), (39.6, z1 - .35), (43.75, z - .35), (43.75, z + 1.12), (39.6, z1 + 1.12), (38.6, z1 + 1.12)]; y = y0 if y0 < 0 else y1 - .17; h.losa(c, y, y + .17, mat)
                        k = [(38.6, z1 - .35), (39.6, z1 - .35), (43.75, z - .35), (43.75, z), (39.6, z1), (38.6, z1)]; h.losa(k, y0 + (.17 if y0 < 0 else 0), y1 - (0 if y0 < 0 else .17), 'concretob_j')
                for y in (-2.25, 2.25): h.caja(43.2, y - .22, z0 - .9, 43.75, y + .22, 17.4, 'concreto_j')

# ---- gradas ----

def capucha(h, j, w, z, an=5.4, alto=2.4, fondo=1.15, lado=.95, mat='amarillo_j'):   # la entrada a la grada: un frente amarillo macizo, ancho y bajo, de dos aguas, con el paso por los lados
    with adentro(h, j, w, z):
        a = an / 2; m = min(a * .22, .8); c = [(-a, 0), (a, 0), (a, alto * .44), (m, alto), (-m, alto), (-a, alto * .44)]; h.losa(c, -fondo, -fondo + .16, mat); t = c[2:][::-1]
        h.malla([[(x, -fondo + .1, y) for x, y in t], [(x, 0, y) for x, y in t]], mat, suave=False)
        for e in (-1, 1): q = [(e * (a + .02), -fondo + .16, 0), (e * (a + .02), 0, 0), (e * (a + .02), 0, alto * .42), (e * (a + .02), -fondo + .16, alto * .42)]; h.plano(q if e > 0 else q[::-1], 'negro_j'); x0, x1 = sorted((e * a, e * (a + lado))); h.caja(x0, -.3, 0, x1, 0, alto * .8, 'negro_j')
def bocas(h, j, w, z, an=2.3, prof=2.6, L=None):   # una boca abierta en la grada: sus muros grises y, al fondo, la puerta oscura que asoma sobre las filas
    t = (L[0][1] - L[1][1]) / (L[0][0] - L[1][0])
    with adentro(h, j, w, z):
        for x0, x1 in ((-an / 2 - .22, -an / 2), (an / 2, an / 2 + .22)): c = [(-prof, -prof * t - .1), (0, -.1), (0, 1.9), (-prof, .95 - prof * t * .55)]; h.plano([(x0, a, b) for a, b in c[::-1]], 'caja_j'); h.plano([(x1, a, b) for a, b in c], 'caja_j'); h.plano([(x0, -prof, .95 - prof * t * .55), (x1, -prof, .95 - prof * t * .55), (x1, 0, 1.9), (x0, 0, 1.9)], 'grisl_j'); h.plano([(x0, -prof, -prof * t - .1), (x1, -prof, -prof * t - .1), (x1, -prof, .95 - prof * t * .55), (x0, -prof, .95 - prof * t * .55)], 'caja_j')
        h.plano([(-an / 2, -prof, -prof * t + .05), (an / 2, -prof, -prof * t + .05), (an / 2, -.05, .05), (-an / 2, -.05, .05)], 'sombra_j'); h.caja(-an / 2 - .24, -.02, -.2, an / 2 + .24, 1.1, 2.15, 'grisl_j'); h.plano([(-an / 2, -.05, 0), (an / 2, -.05, 0), (an / 2, -.05, 1.95), (-an / 2, -.05, 1.95)], 'negro_j')
def radio(h, j, perfil, an, mat, sube=.05):
    """Una banda de ancho fijo que sigue el perfil en el marco j, de afuera hacia adentro: los pasillos."""
    g = radians(gr(j)); n, t = (cos(g), sin(g)), (-sin(g), cos(g)); q = np.array(perfil, float); d = np.diff(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T = np.vstack([d[:1], d[:-1] + d[1:], d[-1:]]); T /= np.linalg.norm(T, axis=1)[:, None]; F, N = [], []
    for (w, z), (tw, tz) in zip(q, T): m = (n[0] * tz, n[1] * tz, -tw); p = P(j, w, z); F.append([tuple(p[k] + m[k] * sube + (t[0], t[1], 0)[k] * e * an / 2 for k in range(3)) for e in (-1, 1)]); N.append([m, m])
    h.malla(F, mat, normales=np.array(N))
def barandal(h, j, L, u=.62, alto=.95, mat='amarillo_j'):   # el pasamanos amarillo a un lado del pasillo
    g = radians(gr(j)); t = (-sin(g), cos(g)); q = [tuple(P(j, w, z + alto)[k] + (t[0] * u, t[1] * u, 0)[k] for k in range(3)) for w, z in L]; h.tubo(q, .05, mat, n=4, tapas=False)
    for f in (.02, .34, .67, .98): b = tuple(q[0][k] + (q[1][k] - q[0][k]) * f for k in range(3)); h.tubo([b[:2] + (b[2] - alto,), b], .045, mat, n=4, tapas=False)
CAPUCHAS, BOCAS = {1, 5, 8, 11, 14, 17, 21, 25, 29, 32, 35, 38, 41, 45}, {3, 7, 10, 13, 15, 19, 23, 27, 31, 34, 36, 39, 43, 47}   # pasillos con portal amarillo y pasillos con boca
CAPUCHAS, BOCAS = {1, 5, 8, 11, 14, 17, 21, 25, 29, 32, 35, 38, 41, 45}, {3, 7, 10, 13, 15, 19, 23, 27, 31, 34, 36, 39, 43, 47}   # pasillos con portal amarillo y pasillos con boca
def baja(h):
    with h.fino(.5):
        for a, b, mat in ((-3.5, 2.5, 'gris_j'), (2.5, 20.5, 'butaca_j'), (20.5, 26.5, 'gris_j'), (26.5, 44.5, 'butaca_j')):
            for L in (B1, B2_, B3_):
                if mat != 'butaca_j' or a > 20 or L is B3_: manta(h, a, b, L, mat, 3); continue
                if L is B1: manta(h, a, 8.75, L, mat, 3); manta(h, 8.75, 15.55, L, 'tapada_j', 3); manta(h, 15.55, b, L, mat, 3)
                else: c = (16.4, _en(B2_, 16.4)); manta(h, a, b, [c, B2_[1]], mat, 3); manta(h, a, 8.5, [B2_[0], c], mat, 3); manta(h, 8.5, 15.95, [B2_[0], c], 'naranja_j', 3); manta(h, 15.95, b, [B2_[0], c], mat, 3)   # el tramo naranja y los palcos tapados, los dos del lado oriente
    with h.fino(.6):
        for a, b, mat in ((-3.5, 8.5, 'caja_j'), (8.5, 44.5, 'blanco_j')): manta(h, a, b, [(.2, .6), (.2, 1.2)], mat, 3); manta(h, a, b, [(0, 1.2), (0, -.12)], mat, 3); manta(h, a, b, [(.2, 1.2), (0, 1.2)], 'blanco_j', 3)   # el pretil: blanco, y gris con su filo blanco en la cabecera sur
        manta(h, 0, 48, [(0, -.12), (0, -1.7)], 'sombra_j', 2); manta(h, 0, 48, [(.95, .6), (.2, .6)], 'huella_j', 2)
        for (w0, w1), z, zt in (((9.4, 12.4), 3.5, 4.65), ((20.9, 24.), 7.75, 8.75)):
            manta(h, 0, 48, [(w1, z), (w0, z)], 'huella_j', 2); manta(h, 0, 48, [(w1, zt), (w1, z + .62)], 'caja_j', 3); manta(h, 0, 48, [(w1, z + .62), (w1, z)], 'piedrag_j', 3); manta(h, 0, 48, [(w0 - .02, z), (w0 - .02, z + .35)], 'grisl_j', 2)
        manta(h, 0, 48, [(28.5, 11.3), (28.5, 10.4), (27.9, 10.4)], 'caja_j', 3, filo=True); manta(h, 0, 48, [(27., 11.3), (28.5, 11.3)], 'sombra_j', 2); manta(h, 0, 48, [(27., 12.8), (27., 11.3)], 'cajac_j', 3); manta(h, 0, 48, [(26.98, 13.6), (26.75, 13.6), (26.75, 12.8), (27., 12.8)], 'blanco_j', 3, filo=True)
        manta(h, 0, 48, [(26.62, 15.), (26.62, 13.6), (26.9, 13.6)], 'amarillo_j', 3, filo=True); manta(h, 0, 48, [(28., 16.2), (26.25, 16.2), (26.25, 15.), (26.7, 15.)], 'panel_j', 3, filo=True); manta(h, 0, 48, [(28., 17.04), (28., 16.2)], 'negro_j', 2)
    with h.fino(.7):
        for i in range(192):
            with adentro(h, i / 4, 27.02, 12.0): h.plano([(-.14, -.05, 0), (.14, -.05, 0), (.14, -.05, .16), (-.14, -.05, .16)], 'lampara_j')
        for i in range(48):   # pasillos a media distancia entre marcos; en cada andador, un portal, una boca o nada. En la cabecera sur son de concreto pelón
            j = i + .5; sur = i < 8 or i > 43
            for L in (B1, B2_, B3_): radio(h, j, L, .95, 'huella_j' if sur else 'pasillo_j')
            if i in (0, 2, 5, 44, 46): [barandal(h, j, L, .5, 1., 'negro_j') for L in (B1, B2_)]
            if i in CAPUCHAS: capucha(h, j, 12.38, 3.5, 4.3, 2.15, 1., .7); capucha(h, j, 23.98, 7.75, 4.3, 2.1, 1., .7)
            if i in BOCAS: bocas(h, j, 15., 5.4, L=B2_)
def alta(h):
    """La grada alta: bancas de concreto, moradas en los costados y grises en las cabeceras."""
    d0, d1 = J('SE', 8), J('NE', 5); S = [(-8., d0, 'verde_j'), (d0, d1, 'morada_j'), (d1, 28., 'verde_j'), (28., 40., 'morada_j')]
    with h.fino(.5):
        for a, b, mat in S:
            for L in (A1, A2): manta(h, a, b, L, mat, 3)
            manta(h, a, b, [(45.08, 32.), (41.66, 30.62)], mat, 2)
    with h.fino(.55):
        manta(h, 0, 48, [(24.14, 18.26), (23.72, 18.26), (23.3, 18.2)], 'caja_j', 3, filo=True); manta(h, 0, 48, [(23.3, 18.3), (24.05, 16.98)], 'tablas_j', 3, lambda u, v, j: (corrido(u, j), 1.4 - v * .92)); manta(h, 0, 48, [(24.05, 16.98), (28., 16.98)], 'sombra_j', 2)
        manta(h, 0, 48, [(35.31, 23.5), (31.6, 23.5)], 'huella_j', 2); manta(h, 0, 48, [(35.31, 26.19), (35.31, 23.5)], 'caja_j', 3); manta(h, 0, 48, [(24.6, 18.5), (24.6, 19.)], 'caja_j', 2); manta(h, 0, 48, [(24.6, 19.), (24.45, 19.), (24.45, 18.4)], 'caja_j', 2, filo=True)
    with h.fino(.7):
        for j in range(48):
            for L in (A1, A2): radio(h, j, L, .95, 'pasillo_j'); barandal(h, j, L, .52)
            if (j + 1) % 24 > 1: capucha(h, j, 35.28, 23.5)
            elif j % 24 == 23: capucha(h, j + .5, 35.28, 23.5, 11.4, 2.9, 1.5)
            L = largo(j + .5, 35.) - 5.4 - 1.9 - .7
            if j % 24 != 23 and L > 1.6:
                with adentro(h, j + .5, 35.3, 23.5): h.caja(-min(L, 6.4) / 2, -.7, 0, min(L, 6.4) / 2, 0, 2.05, 'cajac_j')
            with radial(h, j, 41.35): h.caja(-.17, -.17, 30.3, .17, .17, 34.45, 'amarillo_j' if j % 2 else 'guinda_j', tapa=False)

# ---- techo ----
def _pt(f, alto): return (lambda j: lb(j) + (47. - lb(j)) * f, lambda j: 34.4 + (lz(j) - 34.4) * (1 - f) ** 1.2) if not alto else (lambda j: lb(j) + (47. - lb(j)) * f, lambda j: 34.72 + (lz(j) + 1.3 - 34.72) * (1 - f))
ABAJO, ARRIBA = [_pt(f, 0) for f in (0., .36, .72, 1.)], [_pt(f, 1) for f in (1., .72, .36, 0.)]
def techo(h):
    pt = lambda u, v, j: (u * 15.4, v)
    with h.fino(.34): manta(h, 0, 48, ABAJO, 'lamina_j', 1, pt)
    with h.fino(.42): manta(h, 0, 48, ARRIBA, 'techo_j', 1, pt)
    with h.fino(.6):
        manta(h, 0, 48, [(47., 34.4), (47., 34.72)], 'orilla_j', 1)
        for a in range(0, 48, 3): q = range(a, a + 4); f = lambda dw, dz: [P(j, lb(j) + dw, lz(j) + dz) for j in q]; cinta(h, f(.3, 1.42), f(0, 1.42), 'labio_j'); cinta(h, f(0, 1.42), f(0, -.06), 'labio_j'); cinta(h, f(0, -.06), f(.35, -.06), 'labio_j')
    with h.fino(.5):
        for j in range(48): radio(h, j, [(w(j), z(j)) for w, z in ABAJO], .42, 'orilla_j', .16)   # las armaduras que cargan la lámina
        bajo = lambda j, w: ABAJO[0][1](j) + (34.4 - ABAJO[0][1](j)) * (w - lb(j)) / (47. - lb(j))
        for a, b in ((7.8, 9.6), (9.9, 10.6), (11.5, 14.2), (32.8, 35.5), (36.4, 37.1), (37.4, 39.2)):   # los reflectores que cuelgan de la lámina, en hileras
            for j in np.arange(a, b, .085):
                with adentro(h, float(j), 15.5, bajo(j, 15.5) - .62): h.losa([(-.24, 0), (.24, 0), (.24, .42), (-.24, .42)], -.12, .12, 'grisl_j'); h.plano([(-.21, -.14, .03), (.21, -.14, .03), (.21, -.14, .39), (-.21, -.14, .39)], 'foco_j')
        for a, b in ((7.5, 16.), (31., 39.5), (21.2, 22.4), (24.6, 25.8)):   # y los que van parados sobre el labio
            for j in np.arange(a, b, .1):
                k = int(j); t = j - k; p, q = P(k, lb(k), lz(k)), P(k + 1, lb(k + 1), lz(k + 1)); x, y, z = (p[i] + (q[i] - p[i]) * t for i in range(3)); g = degrees(atan2(q[1] - p[1], q[0] - p[0])) + 180
                with h.en(x, y, z + 1.42, g): h.losa([(-.36, 0), (.36, 0), (.36, .62), (-.36, .62)], .02, .26, 'grisl_j'); h.plano([(-.32, 0, .04), (.32, 0, .04), (.32, 0, .58), (-.32, 0, .58)], 'foco_j')
def tableros(h):
    with adentro(h, 23.5, 36.6, 28.2), h.fino(1.):
        k = h.carta(); C = [(-4.9, 0), (4.9, 0), (4.9, 5.2), (-4.9, 5.2)]; h.f([h.v((x, -.42, z), (0, -1, 0), (x, z), (x + 4.9, z), k) for x, z in C], h._m('pantalla_j')); h.caja(-5.1, -.4, -.2, 5.1, .5, 5.3, 'negro_j', base='negro_j')
    with h.en(.1, -2.2, 16.8), h.fino(.8):   # el marcador colgado sobre la cancha: cruce de dos fotos, .12 m entre los rayos
        c = [(2.02 * cos(radians(22.5 + 45 * i)), 2.02 * sin(radians(22.5 + 45 * i))) for i in range(8)]; h.prisma(c, 0, 1.72, 'marcador_j', None, 'grisl_j'); h.malla([[(x * 1.06, y * 1.06, 1.72) for x, y in c + c[:1]], [(x * .02, y * .02, 2.12) for x, y in c + c[:1]]], 'grisl_j', cerrada=True, suave=False)
        for i in range(8):
            with h.en(0, 0, 0, 45 * i): h.plano([(-.58, -1.9, .3), (.58, -1.9, .3), (.58, -1.9, 1.35), (-.58, -1.9, 1.35)], 'orilla_j')
        for j in (5.5, 17.5, 29.5, 41.5): p = P(j, lb(j), lz(j) + .3); a = atan2(p[1], p[0]); h.tubo([(.1 * cos(a), .1 * sin(a), 2.1), (p[0], p[1], p[2] - 16.8)], .022, 'grisl_j', n=3, tapas=False)

# ---- la cancha ----
def raya(h, pts, w=.13, z=.05, cerrada=False, mat='linea_j'):
    q = np.array(pts, float); q = np.vstack([q, q[:1]]) if cerrada else q; d = np.diff(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); T = np.vstack([n[:1] + (n[-1:] if cerrada else n[:1]), n[:-1] + n[1:], n[-1:] + (n[:1] if cerrada else n[-1:])]); T /= np.maximum(np.linalg.norm(T, axis=1)[:, None] ** 2 / 2, 1e-6)
    h.malla([[(p[0] + e * t[0] * w / 2, p[1] + e * t[1] * w / 2, z) for p, t in zip(q, T)] for e in (-1, 1)], mat, normales=np.tile([0., 0., 1.], (2, len(q), 1)))
def campo(h):
    ar = lambda x, y, r, a0, a1, n: [(x + r * cos(radians(a0 + (a1 - a0) * i / n)), y + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]; Y = 52.6; FO = -1.85   # el foso, de 1.85 m
    with h.fino(.34):
        N_ = np.arange(0, 48, 1.); q = [P(j, FO - .1)[:2] for j in N_]; k = h.carta(); K_ = h._m('cancha_j'); c = h.v((0, 0, 0), (0, 0, 1), (0, 0), (48., 68.), k); I = [h.v((x, y, 0), (0, 0, 1), (x, y), (x + 48., y + 68.), k) for x, y in q]; M_ = [h.v((x * .5, y * .5, 0), (0, 0, 1), (x * .5, y * .5), (x * .5 + 48., y * .5 + 68.), k) for x, y in q]
        for i in range(48): h.f([I[i], I[(i + 1) % 48], M_[(i + 1) % 48], M_[i]], K_); h.f([M_[i], M_[(i + 1) % 48], c], K_)
    with h.fino(.5):   # el foso, su muro de piedra con el tubo verde, y en la cabecera sur la malla con sus láminas
        manta(h, 0, 48, [(0, -1.65), (FO, -1.65)], 'sombra_j', 2); manta(h, 0, 48, [(FO, -1.7), (FO, .02)], 'piedrag_j', 3); manta(h, 0, 48, [(FO, .045), (FO - 1.1, .045)], 'tierra_j', 2)
        for a in range(0, 48, 12): h.tubo([P(j, FO - .02, .05) for j in np.arange(a, a + 12.01, .5)], .23, 'tubo_j', n=6, tapas=False)
        J_ = np.arange(-3.5, 8.51, 1 / 3)
        for a, b in ((-3.5, 2.5), (2.5, 8.5)): manta(h, a, b, [(FO - .12, .2), (FO - .12, 1.28)], 'grisl_j', 3); manta(h, a, b, [(FO - .14, 1.28), (FO - .14, .2)], 'grisl_j', 3); manta(h, a, b, [(FO - .06, 1.28), (FO - .06, 1.36), (FO - .2, 1.36), (FO - .2, 1.28)], 'panel_j', 3, filo=True); h.tubo([P(j, FO - .13, 2.53) for j in np.arange(a, b + .01, .5)], .035, 'grisl_j', n=4, tapas=False)
        for j in J_: h.tubo([P(j, FO - .13, 0.), P(j, FO - .13, 2.53)], .035, 'grisl_j', n=4, tapas=False)
        raya(h, [(-34, -Y), (34, -Y), (34, Y), (-34, Y)], cerrada=True); raya(h, [(-34, 0), (34, 0)]); raya(h, ar(0, 0, 9.15, 0, 360, 40)[:-1], cerrada=True); raya(h, [(-.2, 0), (.2, 0)], .4)
        for e in (-1, 1):
            raya(h, [(-20.16, e * Y), (-20.16, e * (Y - 16.5)), (20.16, e * (Y - 16.5)), (20.16, e * Y)]); raya(h, [(-9.16, e * Y), (-9.16, e * (Y - 5.5)), (9.16, e * (Y - 5.5)), (9.16, e * Y)]); raya(h, ar(0, e * (Y - 11), 9.15, *((217, 323) if e > 0 else (37, 143)), 12)); raya(h, [(-.18, e * (Y - 11)), (.18, e * (Y - 11))], .36)
            h.tubo([(-3.66, e * Y, 0), (-3.66, e * Y, 2.44), (3.66, e * Y, 2.44), (3.66, e * Y, 0)], .09, 'linea_j', n=6, tapas=False)
            for x in (-3.66, 3.66): h.tubo([(x, e * Y, 2.4), (x, e * (Y + 1.8), 2.1), (x, e * (Y + 2.5), 0)], .05, 'linea_j', n=4, tapas=False)
        for x0, y0, x1, y1, alto, mat in ((-40.1, -48, -37.3, 46.3, .9, 'negro_j'), (2.8, -58.5, 27.9, -56.6, .85, 'panel_j'), (-29.8, -56.7, 1.3, -58.7, 1.05, 'negro_j'), (38.6, -49.5, 39.2, -27.5, .9, 'blanco_j'), (-26., 57.2, 24.9, 57.8, .9, 'negro_j')):   # las vallas alrededor de la cancha, sin anuncios
            n = max(1, round(hypot(x1 - x0, y1 - y0) / 6))
            for i in range(n):
                with h.en(x0 + (x1 - x0) * (i + .5) / n, y0 + (y1 - y0) * (i + .5) / n, 0, degrees(atan2(y1 - y0, x1 - x0))): L = hypot(x1 - x0, y1 - y0) / n / 2 - .05; h.caja(-L, -.12, 0, L, .12, alto, mat); (h.plano([(-L, -2., .04), (L, -2., .04), (L, -.12, .04), (-L, -.12, .04)], 'tubo_j') if mat == 'negro_j' and abs(y0 + 56.7) < .1 else None)
        for j in np.arange(45.2, 48.2, .25):   # la fila de tablas claras junto a la malla
            (x0, y0, _), (x1, y1, _) = P(j, -4.2), P(j + .25, -4.2)
            with h.en((x0 + x1) / 2, (y0 + y1) / 2, 0, degrees(atan2(y1 - y0, x1 - x0))): L = hypot(x1 - x0, y1 - y0) / 2 - .04; h.caja(-L, -.05, 0, L, .05, 1., 'panel_j')
        h.tapa([(38.7, -30), (43.6, -29.5), (46.6, -10), (46.4, 6), (44.6, 26), (39.4, 26), (40.4, 8), (39.2, -12)], .06, 'alfombra_j')
        for x, y, L, g in ((43.2, 14.2, 5.2, -94), (45., -6.3, 4.3, -90), (43.2, -24.2, 4.6, -87)):   # las bancas con toldo azul del lado oriente
            with h.en(x, y, .06, g):
                for s, m_ in ((1, 'lona_j'), (-1, 'azul_j')): h.malla([[(u, v, z + (0 if s > 0 else -.06)) for u in np.linspace(L * s, -L * s, 4)] for v, z in ((1.75, 2.15), (0., 2.62), (-1.75, 2.3), (-1.8, 1.95))], m_)
                for u in np.linspace(-L + .1, L - .1, 4): h.tubo([(u, 1.6, 0), (u, 1.6, 2.15)], .05, 'grisl_j', n=4, tapas=False); h.tubo([(u, -1.6, 0), (u, -1.6, 2.3)], .05, 'grisl_j', n=4, tapas=False)
                h.caja(-L + .3, .7, 0, L - .3, 1.3, .9, 'negro_j'); h.caja(-L + .3, 1.3, 0, L - .3, 1.45, 1.35, 'negro_j')
        with h.en(-46.5, 0, 0, 90): h.malla([[(x, y, z) for x in (-1.9, 1.9)] for y, z in ((-5.2, 2.1), (-4., 2.75), (4.2, 2.75))], 'blanco_j', suave=False); h.malla([[(x, y, z) for x in (1.9, -1.9)] for y, z in ((-5.2, 2.05), (-4., 2.7), (4.2, 2.7))], 'grisl_j', suave=False); [h.tubo([(x, y, 0), (x, y, 2.6)], .06, 'grisl_j', n=5, tapas=False) for x in (-1.85, 1.85) for y in (-4, 0, 4)]
        for j in (.5, 5.9, 14.5, 20.5, 27.5, 32.5, 39.5, 43.5):   # los puentes blancos que cruzan el foso, con sus barandales
            with radial(h, j, -.9):
                h.caja(-1.25, -.95, .42, 1.15, .95, .6, 'blanco_j', base='blanco_j')
                for y in (-.92, .92): h.tubo([(-1.2, y, .6), (-1.2, y, 1.6), (1.1, y, 1.6), (1.1, y, .6)], .035, 'blanco_j', n=4, tapas=False)

# ---- la calle ----
_WR = {0: 46.2, 1: 46.2, 2: 46.5, 3: 46.8, 4: 50., 5: 53., 17: 53., 18: 53., 19: 48.6, 20: 46.3, 21: 46.2, 25: 46.2, 26: 46.8, 27: 50., 28: 53., 30: 54., 31: 53., 32: 50., 33: 49., 35: 49.8, 37: 49.7, 38: 50.2, 39: 52., 40: 54., 42: 54., 43: 47.2, 44: 46.3, 47: 46.2, 48: 46.2}
def wr(j): return float(np.interp(np.mod(j, 48), list(_WR), list(_WR.values())))   # la reja va por la orilla del predio: en las cabeceras, pegada a la fachada
def cerca(h, pts, barrotes=0., alto=2.45, cada=3.):
    """Reja azul entre los puntos (x, y): postes, tres largueros y, si se pide, barrotes cada tantos metros."""
    q = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; en = lambda d: (float(np.interp(d, s, q[:, 0])), float(np.interp(d, s, q[:, 1]))); n = max(1, round(s[-1] / cada)); D = np.linspace(0, s[-1], n + 1); Q = [en(d) for d in D]
    for x, y in Q: z = piso(x, y); h.tubo([(x, y, z - .5), (x, y, z + alto + .05)], .06, 'azul_j', n=4)
    for t in ((.3, alto - .1) if barrotes else (.3, 1.05, 1.75, alto - .1)):
        for i in range(0, n, 12): h.tubo([(x, y, piso(x, y) + t) for x, y in Q[i:i + 13]], .035 if t in (.3, alto - .1) else .022, 'azul_j', n=3, tapas=False)
    if barrotes: h.repite(lambda: h.tubo([(0, 0, 0), (0, 0, alto)], .03, 'azul_j', n=3, tapas=False), [en(d) + (piso(*en(d)) + .12,) for d in np.arange(barrotes / 2, s[-1], barrotes)])
def porton(h, j, an=4.2):   # dos postes altos, el letrero azul entre ellos y la puerta de barrotes
    z = pisoj(j, wr(j))
    with afuera(h, j, wr(j) + .1, z):
        for x in (-an / 2, an / 2): h.caja(x - .09, -.09, -.5, x + .09, .09, 4.7, 'azul_j')
        h.caja(-1.65, -.08, 3.55, 1.65, .08, 4.65, 'azul_j', base='azul_j'); h.caja(-1.35, -.1, 3.8, -1.0, -.07, 4.4, 'blanco_j'); h.caja(-.75, -.1, 3.95, 1.15, -.07, 4.2, 'blanco_j')
        for i in range(11): x = -an / 2 + an * (i + 1) / 12; h.tubo([(x, 0, .1), (x, 0, 2.6)], .03, 'azul_j', n=3, tapas=False)
        for t in (.15, 2.6): h.tubo([(-an / 2, 0, t), (an / 2, 0, t)], .04, 'azul_j', n=3, tapas=False)
def reja(h):
    """La reja azul que rodea el estadio por la orilla del predio, sus portones y las taquillas."""
    por = (4.5, 17., 21.5, 25.5, 29.5, 33.5, 37.5, 42.5, 46.5); ab = [(13.8, 17.)] + [(a, b) for a, b in zip((20.3,) + por[3:], por[3:] + (52.5,))] + [(52.5, 56.2)]; m = lambda a, b: [P(j, wr(j))[:2] for j in np.linspace(a, b, max(2, round((b - a) * 3)))]
    with h.fino(.5):
        for a, b in ab: d = 2.2 / largo((a + b) / 2, 50.); cerca(h, m(a + (d if a in por else 0), b - (d if b in por or b == 52.5 else 0)))
        for j in por: porton(h, j)
        cerca(h, [(94.5, 97.6), (76, 98.8), (59.5, 101.), P(20.3, wr(20.3))[:2]], .42)   # hacia la avenida, barrotes
        z = piso(98, 89.7)
        with h.en(100, 89.7, z, 90): h.caja(-3.7, 0, -.6, 3.7, 4.6, 3.55, 'blanco_j'); h.caja(-3.72, -.02, -.6, 3.72, 4.62, .55, 'zocalo_j', tapa=False); h.caja(-4., -.5, 3.55, 4., 4.9, 3.75, 'blanco_j', base='grisl_j'); h.plano([(-3.1, -.03, 0), (-1.9, -.03, 0), (-1.9, -.03, 2.4), (-3.1, -.03, 2.4)], 'negro_j'); [h.plano([(x - .5, -.03, 1.2), (x + .5, -.03, 1.2), (x + .5, -.03, 2.1), (x - .5, -.03, 2.1)], 'negro_j') for x in (.6, 2.4)]   # la taquilla blanca de la entrada
        for j, w in ((29., 50.), (42.2, 50.5)):   # las de concreto, con su losa inclinada
            z = pisoj(j, w)
            with afuera(h, j, w, z): h.caja(-3., 0, -.6, 3., 2.6, 2.6, 'concreto_j'); h.losa([(-3.4, 2.6), (3.4, 2.6), (3.4, 2.85), (-3.4, 3.35)], -.6, 3., 'concretob_j'); [h.plano([(x - .4, -.02, 1.1), (x + .4, -.02, 1.1), (x + .4, -.02, 1.8), (x - .4, -.02, 1.8)], 'negro_j') for x in (-2., -.7, .7, 2.)]

def modela(h):
    with h.en(0, 0, -HONDO, GIRO): marcos(h); trabes(h); costillas(h); galerias(h); escaleras(h); palcos(h); baja(h); alta(h); techo(h); tableros(h); campo(h); reja(h)

CUADRO = 8.
def lejos(h):
    with h.en(0, 0, -HONDO, GIRO):
        n = .5; manta(h, 0, 48, ARRIBA, 'v', n); manta(h, 0, 48, ABAJO, 'v', n); manta(h, 0, 48, [(47, 34.4), (47, 34.72)], 'v', n); manta(h, 0, 48, [(lb, lambda j: lz(j) + 1.42), (lb, lz)], 'v', n); manta(h, 0, 48, [(41., 30.4), (24.14, 18.26), (24.1, 17.), (27., 15.)], 'v', n); manta(h, 0, 48, [(27., 15.), (28., 10.4), (0, .3), (0, -.2)], 'v', n)
        manta(h, 0, 48, [(37.2, lambda j: pisoj(j, 37.) - 1), (37.2, 17.), (35.3, 22.), (42.4, 28.4), (45.3, 31.), (45.3, 32.35), (41., 30.4)], 'v', n)
        for j in range(48):
            with radial(h, j): h.caja(41.55, -.5, pisoj(j, 42.) - 1, 42.65, .5, 28., 'v', tapa=False)
        q = [P(j, 0.)[:2] for j in np.arange(0, 48, 2)]; h.tapa(q, 0, 'v')
def suelo(s):   # el suelo sencillo de las pruebas y del horneado: el plano de la calle, abierto en medio para no tapar la cancha
    with s.en(0, 0, -HONDO, GIRO):
        for w0, w1 in ((36., 60.), (60., 260.)): manta(s, 0, 48, [(w, (lambda j, w=w: pisoj(j, min(w, 60.)) - .05 - max(0., w - 60.) * .05)) for w in np.linspace(w1, w0, 4)], 'explanada_j', 1)   # más allá del anillo la calle baja: así las cámaras de la avenida quedan sobre el suelo
def suelo_jalisco(e):
    """Alrededor del anillo, banqueta de concreto hasta la reja, encima de las calles dibujadas de más; afuera, las calles, el estacionamiento y los jardines de OpenStreetMap."""
    s, (PX, PY) = e['s'], e['centro']; C = [P(j, wr(j) + 1.1)[:2] for j in np.arange(0, 48, .5)]
    with s.en(CENTRO[0] - PX, CENTRO[1] - PY, 0, GIRO): manta(s, 0, 48, [(56., .046), (46., .046)], 'explanada_j', 2); manta(s, 0, 48, [(lambda j: wr(j) + 1.1, .1), (30., .1)], 'explanada_j', 2); e['orilla'](C, .18, 0, .13, 'amarillo_j')

# ---- cámaras de las fotos y luces de la noche ----
def _v(ojo, yaw, pitch, F, tam, giro=0., sube=0.): d = (sin(yaw) * cos(pitch), cos(yaw) * cos(pitch), -sin(pitch)); return dict(ojo=_r(ojo), mira=_r([o + 100 * q for o, q in zip(ojo, d)]), f=degrees(2 * np.arctan(tam[0] / 2 / F)), tam=tam, giro=giro, sube=sube)
def _w(ojo, mira, f, tam=(1600, 1000)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=0, sube=0)
_g = radians
VISTAS = {'alt': _v((53.07, -90.67, 27.55), _g(-35.54), _g(13.), 1550, (1920, 1440), -1.52), 'sur': _v((1.65, -99.6, 25.83), _g(-2.97), _g(6.12), 880, (1920, 1440), -1.01), 'd': _v((44.53, -81.12, 19.62), _g(-31.95), _g(3.6), 845.5, (1920, 1440), -1.82), 'e': _v((46.65, -81.05, 19.27), _g(-36.32), _g(-8.99), 841, (1920, 1440), -2.79),
    'k38': _v((195.3, 106.2, .2), _g(-92.7), _g(1.9), 2901, (3840, 2160), -1.3), 'k40': _v((160.3, 107.3, 1.2), _g(-90.9), _g(3.6), 2901, (3840, 2160), .2),
    'aire': _w((-230, -300, 230), (0, 5, 10), 44), 'aire2': _w((270, 210, 150), (0, 0, 14), 44), 'alto': _w((0, -20, 420), (0, 0, 0), 46, (1400, 1500)), 'calle': _w((96, 176, 6), (50, 60, 20), 62), 'calle2': _w((-118, -128, 6), (-60, -60, 18), 66)}
BL, CA, DO = (.94, .97, 1.), (1., .80, .55), (1., .88, .66)
RELLENO = [(_r((0., 0., 1.)), 1.35, (.93, .95, 1.), 7.)]   # la sombra bajo el techo se ve clara en las fotos: luz pareja desde la cancha hacia arriba
LUCES = [(_r(P(j, lb(j) + .2, 36.)), _r(P(j + 24, -22., 0.)), BL, 190000, 124) for j in range(1, 48, 4)] + [(_r(P(j + .5, 49.5, pisoj(j, 50.) + .6)), _r(P(j + .5, 43., 24.)), CA, 7500, 112) for j in range(0, 48, 2)] + [(_r(P(j, 36.6, 20.8)), _r(P(j, 34.5, 17.4)), DO, 900, 150) for j in range(0, 48, 2)] + [(_r(P(j + .5, 17., 34.)), _r(P(j + .5, 30., 20.)), BL, 15000, 150) for j in range(0, 48, 3)]
