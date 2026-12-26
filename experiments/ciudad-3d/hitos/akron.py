"""Estadio Akron: el cono de pasto, el techo blanco sobre dieciséis columnas, las gradas y la cancha hundida.
Ejes: x al oriente del estadio, y al norte, z desde el suelo de su centro. Dos medidas lo dicen todo: «d», metros hacia adentro de la orilla del techo (negativa afuera), y «j», la junta: sesenta y cuatro repartidas a distancias iguales, la 0 al sur, la 16 al oriente, la 32 al norte y la 48 al poniente; las columnas van en las juntas 2, 6, 10…
Medido en cinco fotos de Commons con sus cámaras resueltas, contra la planta de OpenStreetMap y las alturas de Google; ninguna altura es oficial."""
from math import atan2, cos, degrees, hypot, pi, radians, sin, tan
import numpy as np
CENTRO, GIRO = (-11876.5, 1188.5), 9.
_c, _s = cos(radians(GIRO)), sin(radians(GIRO))
def _r(p): return (p[0] * _c - p[1] * _s, p[0] * _s + p[1] * _c, p[2])

# ---- la planta: un óvalo de tres arcos; todo lo demás son curvas paralelas a él ----
class Ovalo:
    def __init__(s, a, b, R2, f1, f2):   # f1, f2: ángulos de la normal donde acaban la cabecera y el costado
        A = np.array([[np.cos(f1), 1 - np.cos(f2)], [np.sin(f1) - 1, -np.sin(f2)]]); B = np.array([a + R2 * (np.cos(f1) - np.cos(f2)), -b + R2 * (np.sin(f1) - np.sin(f2))]); s.R1, s.R3 = np.linalg.solve(A, B); s.a, s.b, s.R2, s.f1, s.f2 = a, b, R2, f1, f2
        s.C1 = np.array([0, b - s.R1]); s.C3 = np.array([a - s.R3, 0]); s.C2 = s.C1 + (s.R1 - R2) * np.array([np.cos(f1), np.sin(f1)])
    def punto(s, f, d=0.):   # f: ángulo de la normal; d: metros hacia adentro
        f = np.asarray(f, float); c, k = np.cos(f), np.sin(f); g = np.arctan2(np.abs(k), np.abs(c)); sx, sy = np.where(c < 0, -1, 1), np.where(k < 0, -1, 1)
        C = np.where((g >= s.f1)[..., None], s.C1, np.where((g <= s.f2)[..., None], s.C3, s.C2)); R = np.where(g >= s.f1, s.R1, np.where(g <= s.f2, s.R3, s.R2)) - d
        return np.stack([sx * (C[..., 0] + R * np.cos(g)), sy * (C[..., 1] + R * np.sin(g))], -1)
    def reparte(s, N, d, desde=-np.pi / 2):   # ángulos de la normal de N puntos a igual distancia sobre la paralela d
        f = np.linspace(desde, desde + 2 * np.pi, 14401); P = s.punto(f, d); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return np.interp(np.arange(N) / N * L[-1], L, f), L[-1]
OV = Ovalo(116.3, 133.6, 83.8, np.radians(76.1), np.radians(10.1))
_F = OV.reparte(64, 24.5)[0]; _F = np.r_[_F, _F[0] + 2 * pi]
def ang(j): j = np.asarray(j, float); return np.interp(j - 64 * np.floor(j / 64), np.arange(65), _F) + 2 * pi * np.floor(j / 64)
def P(j, d, z=0.): x, y = OV.punto(ang(j), d); return (float(x), float(y), float(z))
def Pt(j, d, z, u=0.): f = float(ang(j)); x, y, _ = P(j, d); return (x - sin(f) * u, y + cos(f) * u, z)   # u: metros sobre la curva, contra el reloj
def gr(j): return degrees(float(ang(j)))

# ---- el suelo de alrededor: el plano del terreno y la explanada de la entrada, que está más alta ----
ALZA = (-138.4 + 20 * cos(radians(68.7)), 80.95 + 20 * sin(radians(68.7)), 100, 70, 68.7, -5.9, 100)   # la misma cuenta que DESNIVELES en sitios.py, desde el centro
def desnivel(dx, dy):
    cx, cy, l, w, g, baja, orilla = ALZA; c, s = cos(radians(g)), sin(radians(g)); x, y = dx - cx, dy - cy; k = max(0., min(1., 1 - hypot(max(abs(x * c + y * s) - l / 2, 0), max(abs(y * c - x * s) - w / 2, 0)) / orilla)); return .0015 * dx - .0187 * dy - baja * k * k * (3 - 2 * k)
def piso(x, y): X, Y, _ = _r((x, y, 0)); return desnivel(X, Y)

# ---- el talud ----
BORDE, FACHADA, HALL = (13., 26.8), (37.9, 43.3), (28.4, 33.4)
_T = lambda j: float(np.interp(j % 64, [0, 4, 8, 12, 16, 48, 51, 54, 59, 64], [.93, .93, .90, .84, .84, .84, .92, 1.07, 1.0, .93]))   # qué tan parado está el pasto: más donde la calle pasa cerca
_N = lambda j: float(np.interp(j % 64, [25.6, 26.8, 37.9, 38], [0, 1, 1, 0]))   # al norte tiene un descanso y luego una loma suave
def talud(j, d):
    p = BORDE[1] - _T(j) * (BORDE[0] - d); n = _N(j)
    if n and d < -8: p = (1 - n) * p + n * (9.2 if d > -9.6 else 9.2 - .45 * (-9.6 - d))
    return p
def pie(j):   # hasta dónde llega: donde encuentra el suelo
    a, b = -8., -60.
    for _ in range(30):
        m = (a + b) / 2; x, y, _z = P(j, m)
        if talud(j, m) > piso(x, y): a = m
        else: b = m
    return a

# ---- barridos por la orilla ----
def trozos(a, b, lim): c = [a] + [lim * k for k in range(int(np.floor(a / lim)) - 1, int(np.ceil(b / lim)) + 2) if a + 1e-6 < lim * k < b - 1e-6] + [b]; return list(zip(c, c[1:]))
def manta(h, j0, j1, perfil, mat, n=2, m=None, lim=4., filo=False, tope=False):
    """Barre el perfil [(d, z)…] de la junta j0 a la j1; d y z pueden ser funciones de la junta. El afuera queda a la derecha del perfil visto en el sentido del reloj: de abajo arriba, hacia la calle; de arriba abajo y hacia adentro, hacia la cancha."""
    va = lambda v, J: np.array([v(j) for j in J], float) if callable(v) else np.full(len(J), float(v))
    for a, b in trozos(j0, j1, lim):
        J = np.linspace(a, b, max(2, round((b - a) * n) + 1)); f = ang(J); D, Z = np.array([va(q, J) for q, _ in perfil]), np.array([va(q, J) for _, q in perfil]); XY = OV.punto(np.broadcast_to(f, D.shape), D)
        t = np.stack([np.diff(D, axis=0), np.diff(Z, axis=0)], -1); t /= np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-9); T = np.concatenate([t[:1], t[:-1] + t[1:], t[-1:]]); W = np.r_[0, np.cumsum(np.hypot(np.diff(D, axis=0), np.diff(Z, axis=0)).max(1))]; W = W - W[-1] if tope else W
        for i0, i1, q in ([(i, i + 2, t[[i, i]]) for i in range(len(perfil) - 1)] if filo else [(0, len(perfil), T)]):
            N = np.stack([np.cos(f) * q[..., 1], np.sin(f) * q[..., 1], q[..., 0]], -1); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); h.malla(np.dstack([XY[i0:i1], Z[i0:i1]]), mat, normales=N, m=(lambda i, j, p, i0=i0: m(J[j] - a, W[i + i0], J[j])) if m else None)
def radio(h, j, perfil, an, mat, sube=.06, u=0.):
    """Una banda de ancho fijo que sigue el perfil en la junta j: pasillos, costuras."""
    q = np.array(perfil, float); t = np.diff(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; T = np.vstack([t[:1], t[:-1] + t[1:], t[-1:]]); T /= np.linalg.norm(T, axis=1)[:, None]; f = float(ang(j)); F, N = [], []
    for (d, z), (td, tz) in zip(q, T): n = (cos(f) * tz, sin(f) * tz, td); p = P(j, d, z); F.append([tuple(p[k] + n[k] * sube + (-sin(f), cos(f), 0)[k] * (u + e * an / 2) for k in range(3)) for e in (-1, 1)]); N.append([n, n])
    h.malla(F, mat, normales=np.array(N))
def afuera(h, j, d, z, u=0.): return h.en(*Pt(j, d, z, u), gr(j) + 90)   # lo que ve a la calle
def adentro(h, j, d, z, u=0.): return h.en(*Pt(j, d, z, u), gr(j) - 90)   # lo que ve a la cancha
def caja(h, x0, x1, y0, y1, z0, z1, mat, **k): h.caja(x0, y0, z0, x1, y1, z1, mat, **k)

# ---- dibujos ----
def _az(H, W, k, su, sv, semilla):   # ruido parejo que se repite: manchas de su × sv metros
    r = np.fft.fft2(np.random.default_rng(semilla).standard_normal((H, W))); fx, fy = np.fft.fftfreq(W) * k, np.fft.fftfreq(H)[:, None] * k; r = np.fft.ifft2(r * np.exp(-2 * pi ** 2 * ((fx * su) ** 2 + (fy * sv) ** 2))).real; return r / r.std()
def _h(x): return np.array([int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def cesped(k=8, U=24., V=40.):   # el pasto del talud: chorreado de arriba abajo, con algún hueco
    W, H = round(U * k), round(V * k); t = .6 * _az(H, W, k, .22, 2.6, 1) + .45 * _az(H, W, k, 1.1, 1.6, 2) + .35 * _az(H, W, k, .13, .2, 3); q = np.clip(.5 + .24 * t, 0, 1)[..., None]; C = _h('#4d6a35') * (1 - q) + _h('#748b4f') * q
    b = np.clip((_az(H, W, k, .5, .9, 4) - 2.0) / .8, 0, 1)[..., None] * .55; return (C * (1 - b) + _h('#8d8250') * b).astype(np.float32)
def cancha(k=4):   # el corte en cuadros y el desgaste de las áreas
    U, V = 74., 111.; W, H = round(U * k), round(V * k); x, y = (np.arange(W) + .5) / k - U / 2, (np.arange(H) + .5)[:, None] / k - V / 2; c = np.sign(np.sin(pi * (x + 34) / 5.667)) * .35 + np.sign(np.sin(pi * (y + 52.5) / 5.25)) * .65; q = np.clip(.5 + .26 * c + .10 * _az(H, W, k, 1.5, 2., 5) + .08 * _az(H, W, k, .3, .3, 6), 0, 1)[..., None]
    C = _h('#4a7238') * (1 - q) + _h('#698d4b') * q; g = np.exp(-(x / 5.) ** 2 - ((abs(y) - 49.5) / 3.) ** 2) * .5 + np.exp(-(x / 2.) ** 2 - ((abs(y) - 41.5) / 1.2) ** 2) * .4; g = np.clip(g * (1 + .5 * _az(H, W, k, .8, .8, 7)), 0, .7)[..., None]; return (C * (1 - g) + _h('#8f8a55') * g).astype(np.float32)
def riel(k=24):   # el antepecho: vidrio oscuro entre postes claros, y el pasamanos blanco
    W, H = round(.95 * k), round(.6 * k); I = np.ones((H, W, 3)) * _h('#c9c6bb'); I[:, 4:-1] = _h('#7f898c'); I[-3:] = _h('#ecebe6'); return I.astype(np.float32)
def pantalla(k=12):   # dos tableros: una toma de la cancha y un campo rojo, sin anuncios
    W, H = round(26.4 * k), round(7. * k); I = np.ones((H, W, 3)) * _h('#14171c'); x, y = (np.arange(W) + .5) / k, (np.arange(H) + .5)[:, None] / k; a = (x > .3) & (x < 13.1) & (y > .3) & (y < 6.7); b = (x > 13.4) & (x < 26.1) & (y > .3) & (y < 6.7); p = np.clip((y - .3) / 6.4, 0, 1) + 0 * x
    I[a] = np.where((p < .62)[..., None], _h('#4d8a3d') * (.8 + .3 * p[..., None]), _h('#a7242c') * (1.3 - .5 * p[..., None]))[a]; I[a & (p > .6) & (p < .65)] = _h('#e8e4da'); I[b] = _h('#b3202c'); r = np.hypot(x - 21.5, y - 3.5); I[b & (r < 2.1) & (r > 1.8)] = _h('#f2ece4'); I[b & (abs(y - 3.9) < .45) & (x > 14.6) & (x < 18.6)] = _h('#f2ece4'); return I.astype(np.float32)

def materiales(mt):
    mt.pintado('cesped_k', cesped(), 24., 40., sucio=.35, mancha=.18, bump=.5, dist=.12); mt.pasto('loma_k', '#5b7540', '#7f9156'); mt.liso('lona_k', '#e3e3ec', '#dbdbe4', grano=.03, mancha=.06, sucio=.08, veta=.03, bump=0); mt.liso('costilla_k', '#d3d7dc', '#c8ccd2', bump=0, sucio=.3, mancha=.1); mt.liso('cojin_k', '#fafbff', '#f2f4fa', grano=.02, mancha=.06, sucio=.08, veta=.03, bump=0); mt.liso('costura_k', '#45433e', '#57544d', bump=0, sucio=.1)
    mt.piedra('techo_k', '#e6e6e2', '#dcdcd7', '#b7b9b7', 90., 3., .16, .12, .05, .1, .04, 0, tipo=3); mt.liso('orilla_k', '#8f908e', '#7f807e', bump=0); mt.liso('acero_k', '#dfe3e6', '#ccd2d7', grano=.05, mancha=.1, veta=.2, sucio=.12, bump=0); mt.liso('losa_k', '#eeebe2', '#e4e1d7', grano=.04, mancha=.10, sucio=.12, veta=.08); mt.liso('junta_k', '#b5b0a3', bump=0, sucio=0); mt.liso('tablero_k', '#5f707c', '#566673', grano=.04, mancha=.12, bump=0); mt.liso('rojop_k', '#c4262d', '#b52029', bump=0, sucio=.2); mt.liso('madera_k', '#a08a68', '#927d5d', bump=0, sucio=.2); mt.pintado('riel_k', riel(), .95, .6, sucio=.1, mancha=.05); mt.liso('collar_k', '#4a4b4c', '#3c3d3e', bump=0)
    mt.liso('concreto_k', '#c4bfb4', '#b3ada1', mancha=.22, sucio=.4, veta=.2); mt.liso('blanco_k', '#f2f3f3', '#e8e9e8', grano=.04, mancha=.1, sucio=.2, veta=.1); mt.piedra('panel_k', '#eceae3', '#e3e0d8', '#a9a69e', 60., 1.35, .03, .12, .08, .3, .05, 0, tipo=3)
    mt.piedra('butaca_k', '#d43a42', '#bd2c35', '#6e3536', .95, .56, .15, .10, .03, .1, .05, .1, tipo=3); mt.piedra('butacab_k', '#f0f1f1', '#e2e4e5', '#96999c', .95, .56, .15, .08, .03, .1, .05, .1, tipo=3); mt.piedra('pasillo_k', '#b3a698', '#a89b8d', '#776d62', .475, 9., .09, .1, .03, .2, .06, 0, tipo=3)
    mt.liso('sombra_k', '#3f3a37', '#4a4440', bump=0, sucio=.2); mt.liso('circuito_k', '#c3c0b9', '#b6b3ab', bump=0, sucio=.2, mancha=.2); mt.losas('explanada_k', '#d9d7d1', '#cfcdc6', '#a9a69e', lado=4.5); mt.liso('placa_k', '#e6e8f2', '#dadde9', bump=0, sucio=.15); mt.liso('cortinilla_k', '#d3d6d8', '#c5c9cb', bump=0, sucio=.2); mt.liso('negro_k', '#232527', '#2f3133', bump=0, sucio=.2); mt.pintado('cancha_k', cancha(), 74., 111., sucio=.1, mancha=.06, repite=False); mt.liso('linea_k', '#f1f1ea', bump=0, sucio=0); mt.liso('tapete_k', '#6a7f4e', '#778c56', grano=.08, mancha=.2, sucio=.2, bump=0)
    mt.hojas('seto_k', '#2f5326', '#456f30', '#5c8439'); mt.liso('rojo_k', '#e3232b', '#d61f28', bump=0, sucio=.1, luz='#ff3a35', brillo=.55); mt.liso('azul_k', '#2c39c9', '#2733bb', bump=0, sucio=.1, luz='#4a63ff', brillo=.6); mt.liso('verde_k', '#2f6a45', bump=0); mt.pintado('pantalla_k', pantalla(), 26.4, 7., sucio=0, mancha=0, repite=False, luz='#ffffff', brillo=.8)
    mt.liso('foco_k', '#f6f6f2', bump=0, sucio=0, luz='#f4f7ff', brillo=5.); mt.liso('lamparita_k', '#e9e6dc', bump=0, sucio=.1, luz='#ffe2ae', brillo=2.); mt.vidrio('vidrio_k', '#353e44', '#ffd9a0', .55, .07, '#a4a8aa', 1.35); mt.liso('gris_k', '#9ea2a4', '#8b8f91', bump=0, sucio=.3); mt.liso('poste_k', '#8e9294', '#7c8082', bump=0, sucio=.1)

# ---- techo ----
ARRIBA = [(2.7, 43.5), (6, 44.2), (10, 44.95), (14, 45.6), (18, 46.25), (22, 46.85), (27, 47.5), (32, 48.0), (38, 48.1), (44, 47.6), (50, 46.8), (55, 45.7), (57.8, 44.6), (58.9, 43.8), (59.15, 43.2)]
PANZA = [(1.8, 39.5), (6, 38.6), (10, 37.85), (14, 37.2), (18, 36.65), (22, 36.2), (26, 35.95), (30, 35.9), (36, 36.2), (42, 36.8), (48, 37.5), (54, 38.2), (58.4, 38.75)]
def cojines(h, j0, j1, abajo, arriba, jala, mat, n=6):
    """Un cojín entre costilla y costilla: el lomo se mete junto a cada una."""
    for lado in (abajo, arriba):
        s = np.array([-1, -.94, -.8, -.45, 0, .45, .8, .94, 1.]) if n == 8 else np.linspace(-1, 1, n + 1); J = (j0 + j1) / 2 + (j1 - j0) / 2 * s; t = np.abs(s) ** (3. if n == 8 else 2.6); f = ang(J); F = []
        for (d, z), q in zip(lado, jala[0] if lado is abajo else jala[1]): F.append([(*OV.punto(a, d + q[0] * k), z + q[1] * k) for a, k in zip(f, t)])
        h.malla(F, mat)
def techo(h):
    with h.fino(.34): manta(h, 0, 64, ARRIBA, 'techo_k', 4, lambda u, w, j: (u * 6., w))
    with h.fino(.28): manta(h, 0, 64, PANZA[::-1], 'lona_k', 3)
    with h.fino(.5): manta(h, 0, 64, [(1.75, 43.62), (2.2, 43.42), (2.7, 43.5)], 'orilla_k', 4)
    r = lambda D, Z, a0, a1, n: [(D[0] + D[1] * cos(radians(a0 + (a1 - a0) * i / n)), Z[0] + Z[1] * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    A = [(1.75, 39.5), (1.16, 40.12), (.56, 40.75), (0, 41.35)]; B = [(0, 41.35), (.03, 42.05), (.3, 42.75), (.88, 43.3), (1.75, 43.65)]; JA = [(.05, .08), (.2, .2), (.3, .22), (.38, .06)]; JB = [(.38, .06), (.4, -.02), (.34, -.14), (.18, -.24), (.05, -.06)]   # panza parda y lomo blanco, con un doblez entre los dos
    C, D = r((60.7, 2.5), (41.25, 2.55), 0, -118, 5)[::-1], r((60.7, 2.5), (41.25, 2.55), 128, 0, 5)[::-1]; C, D = [(d, z) for d, z in C], [(d, z) for d, z in D]   # el tubo de la boca
    for i in range(128):
        with h.fino(.62): cojines(h, i / 2, i / 2 + .5, A, B, (JA, JB), 'cojin_k', 8)
        with h.fino(.4): radio(h, i / 2, [(d + .2, z) for d, z in A + B[1:]], .15, 'costilla_k', .08)
        with h.fino(.42): cojines(h, i / 2 + .5, i / 2, C, D, ([(-.16 * cos(radians(118 - 23.6 * k)), .16 * sin(radians(118 - 23.6 * k))) for k in range(6)], [(-.16 * cos(radians(25.6 * k)), -.16 * sin(radians(25.6 * k))) for k in range(6)]), 'cojin_k', 4)
    with h.fino(.3):
        manta(h, 0, 64, [(2.3, 39.42), (1.72, 39.3), (1.6, 39.42), (1.75, 39.5)], 'cojin_k', 3)
        for j in range(64): radio(h, j, PANZA[::-1], .30, 'costura_k', .05)
        manta(h, 0, 64, [(59.9, 38.75), (58.6, 38.35), (56.6, 38.15), (56.5, 38.5)], 'negro_k', 2)   # la armadura negra bajo la boca
    for j, (a, b) in ((j, (j + .2, j + 3.8)) for j in range(-2, 62, 4)):
        c = j + 2; largo = 8 <= c % 32 <= 24; k = 22 if largo else 12
        for i in range(k):   # focos
            q = c - (1.5 if largo else .75) + (3. if largo else 1.5) * i / (k - 1)
            with adentro(h, q, 57.6, 37.75): h.plano([(-.33, .22, -.3), (.33, .22, -.3), (.33, -.16, .24), (-.33, -.16, .24)], 'foco_k')
        with adentro(h, c, 55.6, 0): h.tubo([(0, 0, 37.9), (0, -.1, 37.2), (0, .15, 36.4), (0, .6, 35.8), (0, 1.15, 35.45)], [.24, .42, .44, .4, .3], 'blanco_k', n=6)   # bocinas
def columnas(h):
    def una():
        h.torno([(1.42, 26.9), (1.42, 27.25), (1.3, 27.3), (1.3, 35.0), (1.36, 35.05), (1.36, 36.6)], 'acero_k', n=20, filo=30); h.torno([(1.3, 35.55), (1.85, 35.6), (1.85, 35.85), (1.3, 35.9)], 'collar_k', n=20, filo=20)
        for i in range(8):
            with h.en(0, 0, 0, 45 * i + 22.5): h.caja(-.07, -2.15, 35.45, .07, -1.25, 36.15, 'collar_k', base='collar_k')
    with h.fino(.8): h.repite(una, [P(j, 22.) for j in range(2, 66, 4)])
    with adentro(h, 38, 20.5, 0): [h.caja(x - .04, -.05, 27.1, x + .04, .05, 36, 'gris_k') for x in (-.25, .25)]; [h.caja(-.25, -.03, z, .25, .03, z + .05, 'gris_k') for z in np.arange(27.5, 36, .45)]

# ---- talud, orilla y barandal ----
def cono(h):
    fr = [BORDE[0] - .25, 9.6, 5.8, 2., -1.6, -5., -8.]; norte = fr + [-9.6]
    def filas(q, hall=False):
        F = [(d, (lambda j, d=d: talud(j, d) - (.12 if d > 12 else 0))) for d in q]
        if hall: return F + [(-9.8, lambda j: 9.1), (-13.7, lambda j: 4.4), (-19., lambda j: 4.3)] + [(lambda j, k=k: -19 + k * (pie(j) + 19), lambda j, k=k: 4.3 + k * (piso(*P(j, pie(j))[:2]) - 4.3)) for k in (.5, 1.)] + [(lambda j: pie(j) - 2.5, lambda j: piso(*P(j, pie(j) - 2.5)[:2]) - 1.6)]
        ds = [(lambda j, k=k: q[-1] + k * (pie(j) - q[-1])) for k in (.33, .67, 1.)] if pie(30) < q[-1] else []
        return F + [(d, (lambda j, d=d: talud(j, d(j)))) for d in ds] + [(lambda j: min(pie(j), q[-1]) - 2., lambda j: piso(*P(j, min(pie(j), q[-1]) - 2.)[:2]) - 1.6)]
    pat = lambda u, w, j: ((j - u) * 12 % 24 + u * 12, w)   # sigue sin costuras de una pieza a otra, medido desde el borde de arriba
    with h.fino(.42):
        for a, b, q, ha in ((0, 25.6, fr, 0), (25.6, HALL[0], norte, 0), (*HALL, norte, 1), (HALL[1], FACHADA[0], norte, 0), (FACHADA[1], 64, fr, 0)): manta(h, a, b, filas(q, ha)[::-1], 'cesped_k', 3, pat, lim=4., tope=True)
        manta(h, *FACHADA, [(d, (lambda j, d=d: talud(j, d) - (.12 if d > 12 else 0))) for d in fr[:-2] + [-4.6]] [::-1], 'cesped_k', 3, pat, lim=4., tope=True); manta(h, *FACHADA, [(-6.05, 10.17), (-5.3, 10.75), (-4.6, lambda j: talud(j, -4.6))], 'cesped_k', 3, lambda u, w, j: (pat(u, w, j)[0], -21.3 - 2 + w))
    with h.fino(.45): manta(h, 0, 64, [(12.75, 26.35), (12.62, 26.75), (12.68, 27.32), (12.95, 27.4), (13.35, 27.38), (13.4, 27.12)], 'blanco_k', 3); manta(h, 0, 64, [(13.4, 27.12), (20.55, 27.12)], 'concreto_k', 2)
    h.cable = 'poste_k'
    for i in range(256):   # barandal: postes que nunca bajan de un pixel, y dos rieles
        v = len(h.P); h.tubo([P(i / 4, 13.55, 27.12), P(i / 4, 13.55, 29.0)], .03, 'poste_k', n=4, tapas=False); h.cables.append((v, len(h.P), 0))
    with h.fino(.3):
        manta(h, 0, 64, [(13.5, 28.98), (13.6, 29.04), (13.66, 28.98)], 'gris_k', 2)
    for i in range(64):
        with afuera(h, i + .5, 15.2, 27.12): h.caja(-.05, -.05, 0, .05, .05, 2.5, 'collar_k', tapa=False); h.caja(-.42, -.3, 2.5, .42, .3, 2.62, 'lamparita_k', base='lamparita_k')

# ---- gradas ----
BAJA, ALTA, FRENTE = [(46.4, 7.1), (65.3, -3.1)], [(20.55, 27.4), (38.2, 15.6)], 39.8   # la alta baja más en la cabecera sur, hasta un andador con barandal
CORTE, CORTEB, LOSA, PALCO = 10.9, 9.5, 23.7, (45.4, 50.75)   # juntas: dónde se cortan los dos niveles blancos, hasta dónde los tapa una losa al oriente, el palco del poniente
TUNEL = ((21.3, 22.8), (53.3, 54.8))
def _en(L, d): (a, z), (b, w) = L; return z + (w - z) * (d - a) / (b - a)
def _sube(j): t = max(0., min(1., (j % 64 - 45.4) / .62, (50.75 - j % 64) / .7)); return t * t * (3 - 2 * t)   # 1 donde la banda se levanta sobre el palco
def gradas(h):
    so = [(TUNEL[1][1] - 64, TUNEL[0][0]), (TUNEL[0][1], TUNEL[1][0])]; sur, n2, n1 = (-CORTE, CORTE), (CORTE, 64 - CORTE), (CORTEB, 64 - CORTEB); con = lambda d, z: (lambda j: d - 6.2 * _sube(j), lambda j: z + 4.1 * _sube(j)); orilla = (con(38.2, 0)[0], lambda j: _en(ALTA, 38.2 - 6.2 * _sube(j)))
    with h.fino(.5):
        for a, b in so: manta(h, a, b, BAJA, 'butaca_k', 3)
        for a, b in TUNEL: manta(h, a, b, [BAJA[0], (57., _en(BAJA, 57.))], 'butaca_k', 3)
        for a, b in ((CORTE, PALCO[0]), (PALCO[1], 64 - CORTE)): manta(h, a, b, ALTA, 'butaca_k', 3)
        manta(h, *PALCO, [ALTA[0], (32., _en(ALTA, 32.))], 'butaca_k', 3); manta(h, *sur, [ALTA[0], (FRENTE, _en(ALTA, FRENTE))], 'butaca_k', 3)
        for a, b in ((PALCO[0], PALCO[0] + .62), (PALCO[1] - .7, PALCO[1])): manta(h, a, b, [(32., _en(ALTA, 32.)), orilla], 'butaca_k', 12)
        for a, b in ((CORTE, PALCO[0] - .05), (PALCO[1] + .05, 64 - CORTE)): manta(h, a, b, [(36.9, 13.5), (40.9, 11.8)], 'butacab_k', 3)
        manta(h, *n1, [(39.9, 10.3), (43.6, 8.6)], 'butacab_k', 3)
    with h.fino(.45):   # las bandas, sus pisos y lo oscuro de atrás
        banda = lambda d, z1, z0: [(d - .5, z1 - .1), (d - .32, z1), (d - .02, z1 - .04), (d + .06, z1 - .25), (d + .1, z0 + .14), (d, z0), (d - .9, z0 - .05)]
        manta(h, *n1, banda(44.1, 9.3, 8.15), 'blanco_k', 3); manta(h, *n2, banda(41.4, 12.4, 11.3), 'blanco_k', 3)
        for a, b in ((CORTE, PALCO[0]), (PALCO[1], 64 - CORTE)): manta(h, a, b, [(36.9, 15.3), (36.9, 13.5)], 'vidrio_k', 2)
        manta(h, *n1, [(39.9, 11.4), (39.9, 10.3)], 'vidrio_k', 2)
        manta(h, 0, 64, [(41.5, 8.2), (41.5, 6.4)], 'sombra_k', 1); manta(h, 0, 64, [(41.5, 6.45), (46.5, 6.45)], 'concreto_k', 2); manta(h, *n1, [(43.3, 8.12), (41.4, 8.12)], 'sombra_k', 1)
        ante = [(37.9, 16.05), (38.42, 16.05), (38.52, 15.95), (38.62, 15.32), (38.5, 15.2), (37.2, 15.25)]
        for a, b in ((CORTE, PALCO[0]), (PALCO[1], 64 - CORTE)): manta(h, a, b, ante, 'losa_k', 3); manta(h, a, b, [(38.3, 16.65), (38.3, 16.05)], 'riel_k', 3, lambda u, w, j: (u * 7.9, .6 - w))
        manta(h, *PALCO, [con(*p) for p in ante], 'losa_k', 12); manta(h, *PALCO, [con(38.3, 16.65), con(38.3, 16.05)], 'riel_k', 12, lambda u, w, j: (u * 7.9, .6 - w))
        manta(h, *sur, [(FRENTE, 13.8), (41.1, 13.75)], 'pasillo_k', 2); manta(h, *sur, [(40.8, 14.45), (41.15, 14.45), (41.28, 14.3), (41.32, 12.95), (41.1, 12.75), (39.2, 12.8)], 'losa_k', 3); manta(h, *sur, [(41.05, 15.05), (41.05, 14.45)], 'riel_k', 3, lambda u, w, j: (u * 7.7, .6 - w)); manta(h, *sur, [(39.6, 12.8), (39.6, 6.4)], 'sombra_k', 1)
        for z, d, a in ((15.62, 38.55, CORTE), (11.78, 41.45, CORTEB)):   # las losas del oriente
            manta(h, a, LOSA, [(d, z), (d + 3.05, z - .5), (d + 3.25, z - .62), (d + 3.22, z - .87), (d + 2.9, z - .9), (d, z - .5)], 'losa_k', 3)
            for j in np.arange(np.ceil(a * 2) / 2, LOSA - .1, .5): radio(h, j, [(d + .05, z), (d + 3.05, z - .5)], .07, 'junta_k', .025)
            for j, e in ((a, 1), (LOSA, -1)): c = [(d - .3, z - .5), (d + 2.9, z - .9), (d + 3.25, z - .62), (d, z)]; q = [P(j - e * .003, *p) for p in c]; h.plano(q[::-1] if e > 0 else q, 'losa_k')
        for s in (1, -1):   # donde se cortan los niveles
            for j, c in ((CORTE, [(38.5, 11.3), (41.5, 11.3), (41.42, 12.4), (38.55, 16.0), (37.5, 16.0), (37.5, 11.3)]), (CORTEB, [(39.6, 6.4), (43.2, 6.4), (43.3, 8.1), (44.2, 8.15), (44.1, 9.3), (41.6, 11.4), (39.6, 11.4)])):
                q = [P(s * j, *p) for p in c]; w = [P(s * (j + .06), *p) for p in c]; h.plano(q if s > 0 else q[::-1], 'losa_k'); h.plano(w[::-1] if s > 0 else w, 'losa_k')
            manta(h, *((CORTEB, CORTE) if s > 0 else (-CORTE, -CORTEB)), [(38.5, 11.42), (41.45, 11.42)], 'losa_k', 3)
    piso_ = lambda d: 11.9 + .5 * (41. - d); hondo = lambda j: 38.2 - 7.8 * _sube(j)   # el palco: gajos rojos a los lados, sillones blancos y un fondo rojo en medio
    with h.fino(.25):   # lo que cierra el palco por atrás y por abajo, para que no se vea el terreno
        manta(h, PALCO[0] - .15, PALCO[1] + .15, [(lambda j: min(hondo(j), 37.2 - 6.2 * _sube(j)) - .3, lambda j: 15.9 + 3.5 * _sube(j)), (lambda j: min(hondo(j), 37.2 - 6.2 * _sube(j)) - .3, 11.6)], 'sombra_k', 12)
        manta(h, PALCO[0] - .4, PALCO[1] + .4, [(lambda j: hondo(j) - .4, lambda j: piso_(hondo(j)) - .4), (41.2, 11.4)], 'sombra_k', 10)
    with h.fino(.6):
        for a, b, mat in ((45.42, 46.62, 'butaca_k'), (46.62, 49.5, 'pasillo_k'), (49.5, 50.73, 'butaca_k')): manta(h, a, b, [(hondo, lambda j: piso_(hondo(j))), (41., 11.9)], mat, 10)
        manta(h, *PALCO, [(lambda j: 38.4 - 5.4 * _sube(j), lambda j: 15.25 + 3.7 * _sube(j)), (lambda j: hondo(j) - .1, lambda j: 15.3 + 3.65 * _sube(j))], 'concreto_k', 10); manta(h, 45.95, 50.1, [(30.45, 18.95), (30.45, 17.1)], 'vidrio_k', 3); manta(h, 49.45, 50.02, [(30.7, 18.6), (30.7, 17.0)], 'madera_k', 3); manta(h, 47.45, 48.65, [(33.3, 17.7), (33.3, 15.6)], 'rojop_k', 3)
        for d in (39.7, 38.1, 36.5, 34.9, 33.3, 31.9):
            for a, b in ((46.78, 47.38), (47.52, 48.58), (48.74, 49.36)):
                if b - a > 1 and d < 34: continue
                with adentro(h, (a + b) / 2, d, piso_(d)): L = (b - a) * 3.9; h.caja(-L, -.5, -.3, L, .35, .75, 'blanco_k')
    with h.fino(.6):   # pasillos y las bocas de arriba
        t = -(ALTA[1][1] - ALTA[0][1]) / (ALTA[1][0] - ALTA[0][0]); z = lambda d: _en(ALTA, d)
        for i in range(48):
            j = i * 4 / 3; jj = j - 64 if j > 56 else j; fin = orilla[0](j) if abs(jj) > CORTE else FRENTE; b0 = 26.4 if fin < 34 else (31.0 if fin < 39 else 33.2)
            if not any(a - .1 < j < b + .1 for a, b in TUNEL): radio(h, j, BAJA, 1.05, 'pasillo_k')
            radio(h, j, [ALTA[0], (b0 + .1, z(b0 + .1))], 1.1, 'pasillo_k'); radio(h, j, [(b0 + 3., z(b0 + 3.)), (fin, z(fin))], 1.1, 'pasillo_k')
            if 46.6 > j > PALCO[0] or PALCO[1] > j > 49.5: radio(h, j, [(31.2, piso_(31.2)), (41., 11.9)], 1.1, 'pasillo_k')
            radio(h, j, [(b0 + .3, z(b0 + .3)), (b0 + 3., z(b0 + 3.))], 1.9, 'sombra_k', .1)
            with adentro(h, j, b0 + 3., z(b0 + 3.)):   # el muro en U
                for x0, x1 in ((-1.18, -.95), (.95, 1.18)): c = [(0, -.5), (0, .95), (2.9, .95 + 2.9 * t), (2.9, 2.9 * t - .5)]; h.plano([(x1, a, b) for a, b in c[::-1]], 'concreto_k'); h.plano([(x0, a, b) for a, b in c], 'concreto_k'); h.plano([(x0, 0, .95), (x1, 0, .95), (x1, 2.9, .95 + 2.9 * t), (x0, 2.9, .95 + 2.9 * t)], 'concreto_k'); h.plano([(x0, 0, -.5), (x1, 0, -.5), (x1, 0, .95), (x0, 0, .95)], 'concreto_k')
                h.plano([(-.95, 2.75, 1.9), (.95, 2.75, 1.9), (.95, 2.75, 2.9), (-.95, 2.75, 2.9)], 'concreto_k'); h.plano([(-.95, 2.74, .6), (.95, 2.74, .6), (.95, 2.74, 2.0), (-.95, 2.74, 2.0)], 'sombra_k')
    with h.fino(.7):
        for a, b in so: manta(h, a, b, [(65.3, -3.1), (65.35, -2.95), (65.8, -2.95), (65.85, -3.2), (65.85, -4.65)], 'blanco_k', 3)
        for k, (a, b) in enumerate(TUNEL):   # los túneles de las esquinas, con su toldo
            for j, e in ((a, 1), (b, -1)): c = [(57., -4.6), (65.85, -4.6), (65.85, -2.9), (65.3, -2.6), (57., _en(BAJA, 57.) + .5)]; q = [P(j, d, z) for d, z in c]; h.plano(q[::-1] if e > 0 else q, 'concreto_k'); q = [P(j - e * .05, d, z) for d, z in c]; h.plano(q if e > 0 else q[::-1], 'concreto_k')
            manta(h, a, b, [(57., _en(BAJA, 57.)), (57., -4.6)], 'sombra_k', 3); manta(h, a + .06, b - .06, [(57.2, 1.9), (61.5, .2), (63.6, -1.1)], 'negro_k', 3)

# ---- la cancha ----
CX, CY, ZC = -.42, -1.24, -4.6
def raya(h, pts, w=.13, z=ZC + .07, cerrada=False, mat='linea_k'):
    q = np.array(pts, float); q = np.vstack([q, q[:1]]) if cerrada else q; d = np.diff(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); T = np.vstack([n[:1] + (n[-1:] if cerrada else n[:1]), n[:-1] + n[1:], n[-1:] + (n[:1] if cerrada else n[-1:])]); T /= np.maximum(np.linalg.norm(T, axis=1)[:, None] ** 2 / 2, 1e-6)
    h.malla([[(CX + p[0] + e * t[0] * w / 2, CY + p[1] + e * t[1] * w / 2, z) for p, t in zip(q, T)] for e in (-1, 1)], mat, normales=np.tile([0., 0., 1.], (2, len(q), 1)))
def campo(h):
    ar = lambda x, y, r, a0, a1, n: [(x + r * cos(radians(a0 + (a1 - a0) * i / n)), y + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    fuera = [tuple(p) for p in OV.punto(np.linspace(-pi / 2, 3 * pi / 2, 97)[:-1], 65.9)]; q = [(CX - 37, CY - 55.5), (CX + 37, CY - 55.5), (CX + 37, CY + 55.5), (CX - 37, CY + 55.5)]
    with h.fino(.3): h.tapa(fuera, ZC, 'tapete_k', [q])
    with h.fino(.34): h.malla([[(CX - 37 + 74 * i / 4, CY - 55.5 + 111 * j / 6, ZC + .02) for i in range(5)] for j in range(7)], 'cancha_k', m=lambda i, j, p: (74 * j / 4, 111 * i / 6))
    with h.fino(.5):
        raya(h, [(-34, -52.5), (34, -52.5), (34, 52.5), (-34, 52.5)], cerrada=True); raya(h, [(-34, 0), (34, 0)]); raya(h, ar(0, 0, 9.15, 0, 360, 40)[:-1], cerrada=True); raya(h, [(-.2, 0), (.2, 0)], .4)
        for e in (-1, 1):
            raya(h, [(-20.16, e * 52.5), (-20.16, e * 36), (20.16, e * 36), (20.16, e * 52.5)]); raya(h, [(-9.16, e * 52.5), (-9.16, e * 47), (9.16, e * 47), (9.16, e * 52.5)]); raya(h, ar(0, e * 41.5, 9.15, *((217, 323) if e > 0 else (37, 143)), 12)); raya(h, [(-.18, e * 41.5), (.18, e * 41.5)], .36)
            h.tubo([(CX - 3.66, CY + e * 52.5, ZC), (CX - 3.66, CY + e * 52.5, ZC + 2.44), (CX + 3.66, CY + e * 52.5, ZC + 2.44), (CX + 3.66, CY + e * 52.5, ZC)], .09, 'linea_k', n=6, tapas=False)
            for x in (-3.66, 3.66): h.tubo([(CX + x, CY + e * 52.5, ZC + 2.4), (CX + x, CY + e * 54.3, ZC + 2.1), (CX + x, CY + e * 55., ZC)], .05, 'linea_k', n=4, tapas=False)
        c = [(-30, -57.6), (30, -57.6), (39.2, -52), (39.2, 50)]   # las vallas negras de los anuncios, sin ellos
        for a, b in zip(c, c[1:]):
            L = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 6)); g = degrees(atan2(b[1] - a[1], b[0] - a[0]))
            for i in range(n):
                with h.en(CX + a[0] + (b[0] - a[0]) * (i + .5) / n, CY + a[1] + (b[1] - a[1]) * (i + .5) / n, ZC, g): h.caja(-L / n / 2 + .05, -.12, 0, L / n / 2 - .05, .12, .95, 'negro_k')
    for a, b in ((8.6, 21.0), (23.2, 28.6), (35.4, 40.5), (43.5, 53.0)):   # el seto que tapa el muro
        J = np.linspace(a, b, max(2, round((b - a) * 3) + 1)); az = np.random.default_rng(int(a * 10)); w = lambda s: 1 + s * (az.random(len(J)) - .5); pr = [(66., 0), (66.75, .1), (67.0, .75), (66.85, 1.35), (66.3, 1.62), (65.95, 1.6)]
        with h.fino(.5): h.malla([[(*OV.punto(ang(j), 66 + (d - 66) * k), ZC + z * q) for j, k, q in zip(J, w(.35), w(.2))] for d, z in pr][::-1], 'seto_k')
    for y0, y1 in ((15.2, 27.2), (-9.8, .6), (-18.2, -10.6), (-26.8, -19.2)):   # bancas techadas
        with h.en(-42., (y0 + y1) / 2, ZC, 90): L = (y1 - y0) / 2; pr = [(1.0, 0), (1.05, 1.0), (.75, 1.75), (.1, 2.15), (-.7, 2.05)]; h.malla([[(x, y, z) for x in np.linspace(L, -L, 5)] for y, z in pr], 'blanco_k'); h.malla([[(x, y - .06, z - .05) for x in np.linspace(-L, L, 5)] for y, z in pr], 'gris_k'); h.caja(-L + .2, .1, 0, L - .2, .6, .85, 'negro_k')
    for y in (13., 4.5, -10.4, -14.6): h.caja(-49.9, y - 1.5, ZC, -47.6, y + 1.5, ZC + 1.05, 'blanco_k')

# ---- pantallas ----
def pantallas(h):
    with adentro(h, .2, 15.4, 27.2):   # la del sur se ve sobre todo por atrás: una caja de láminas gris azul con tres puntales
        k = h.carta(); C = [(-11.4, .25), (11.4, .25), (11.4, 6.45), (-11.4, 6.45)]; h.f([h.v((x, -.02, z), (0, -1, 0), (x, z), ((x + 11.4) * 26.4 / 22.8, z), k) for x, z in C], h._m('pantalla_k')); h.caja(-11.7, .0, 0, 11.7, 1.6, 6.7, 'tablero_k', base='tablero_k')
        for x in np.linspace(-11.7, 11.7, 7): h.caja(x - .05, 1.58, 0, x + .05, 1.66, 6.7, 'negro_k')
        for z in (1.7, 3.35, 5.): h.caja(-11.7, 1.58, z - .04, 11.7, 1.65, z + .04, 'negro_k')
        for x in (-7., 0., 7.): h.tubo([(x, 4.2, 0), (x + .2, 1.7, 3.6)], .2, 'gris_k', n=6); h.tubo([(x - .7, 1.75, 0), (x - .1, 1.75, 3.6)], .12, 'gris_k', n=5)
    for j in (32.7,):
        with adentro(h, j, 15.6, 27.9):
            k = h.carta(); C = [(-13.2, 0), (13.2, 0), (13.2, 7), (-13.2, 7)]; h.f([h.v((x, -.02, z), (0, -1, 0), (x, z), (x + 13.2, z), k) for x, z in C], h._m('pantalla_k'))
            h.caja(-13.4, .02, -.25, 13.4, 1.5, 7.25, 'tablero_k', base='tablero_k')
            for x in (-12.6, -6.5, 0, 6.5, 12.6): h.caja(x - .15, 1.5, -.8, x + .15, 1.9, 7.1, 'gris_k')
            for x in (-11, -4, 4, 11): h.caja(x - .2, .4, -.85, x + .2, .9, 0, 'gris_k')

# ---- la entrada ----
def trazo(pts, w):   # contorno de un trazo de ancho w
    q = np.array(pts, float); d = np.diff(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); T = np.vstack([n[:1], (n[:-1] + n[1:]) / np.maximum(1 + (n[:-1] * n[1:]).sum(1), .35)[:, None], n[-1:]]); return [tuple(p) for p in q - T * w / 2] + [tuple(p) for p in (q + T * w / 2)[::-1]]
_el = lambda x, y, a, b, n=20: [(x + a * cos(2 * pi * i / n), y + b * sin(2 * pi * i / n)) for i in range(n)]
_W = .138
LETRERO = {   # cada letra: contornos con sus huecos, en alturas de mayúscula
    'E': (.80, [([(0, 0), (.80, 0), (.80, .135), (.145, .135), (.145, .44), (.74, .44), (.74, .57), (.145, .57), (.145, .865), (.80, .865), (.80, 1), (0, 1)], [])]),
    's': (.69, [(trazo([(.05, .17), (.17, .095), (.34, .07), (.52, .095), (.61, .18), (.59, .27), (.47, .335), (.25, .39), (.12, .46), (.09, .555), (.17, .65), (.34, .69), (.50, .67), (.61, .59)], _W), [])]),
    't': (.57, [(trazo([(.26, .96), (.26, .24), (.31, .125), (.42, .075), (.56, .09)], _W), []), ([(0, .65), (.57, .65), (.57, .775), (0, .775)], [])]),
    'a': (.70, [(trazo([(.07, .56), (.16, .66), (.34, .69), (.53, .65), (.625, .53), (.625, 0)], _W), []), (trazo([(.62, .43), (.34, .40), (.13, .33), (.08, .20), (.17, .09), (.36, .07), (.53, .12), (.62, .24)], _W), [])]),
    'd': (.85, [(_el(.38, .37, .38, .385), [_el(.385, .37, .24, .25, 16)[::-1]]), ([(.70, 0), (.85, 0), (.85, 1.03), (.70, 1.03)], [])]),
    'i': (.17, [([(0, 0), (.17, 0), (.17, .745), (0, .745)], []), ([(0, .87), (.17, .87), (.17, 1.03), (0, 1.03)], [])]),
    'o': (.86, [(_el(.43, .37, .43, .385), [_el(.43, .37, .285, .25, 16)[::-1]])]),
    'A': (1.32, [([(.78, 0), (1.18, 0), (1.32, 1), (.92, 1)], []), ([(0, 0), (.27, 0), (.50, .26), (.25, .26)], []), ([(.38, .44), (.66, .44), (1.0, .82), (1.0, 1), (.88, 1)], [])]),
    'K': (.98, [([(0, 0), (.31, 0), (.45, 1), (.14, 1)], []), ([(.36, .48), (.86, 1), (1.02, 1), (1.02, .96), (.66, .54), (.96, 0), (.62, 0)], [])]),
    'R': (.92, [([(0, 0), (.30, 0), (.44, 1), (.14, 1)], []), ([(.30, .74), (.62, .77), (.66, .64), (.58, .55), (.27, .55), (.25, .36), (.62, .36), (.86, .48), (.95, .70), (.86, .93), (.68, 1), (.34, 1)], []), ([(.38, .42), (.68, .42), (.86, 0), (.53, 0)], [])]),
    'O': (.96, [(_el(.48, .5, .48, .52, 24), [_el(.48, .5, .19, .27, 16)[::-1]])]),
    'N': (.98, [([(0, 0), (.27, 0), (.41, 1), (.14, 1)], []), ([(.60, 0), (.87, 0), (1.01, 1), (.74, 1)], []), ([(.17, 1), (.44, 1), (.84, 0), (.57, 0)], [])])}
PICO = [([(-.02, .36), (.83, .34), (.80, .12), (.60, .26)], [])]   # la punta roja de la A
_gira = lambda c, s=1: c if s * sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:] + c[:1])) > 0 else c[::-1]   # contorno contrario al reloj: al revés, el horneado lo deja negro
def entrada(h):
    a, b = FACHADA; ar = 11.95   # metros de curva por junta, sobre el dosel
    pan = lambda u, w, j: (u * ar, w)
    with h.fino(1.2):
        manta(h, a + .1, b - .1, [(-3.0, 8.0), (-6.58, 9.2), (-6.64, 9.28), (-6.12, 10.2), (-5.95, 10.2)], 'panel_k', 4, pan, filo=True)   # medido en la panorámica: plafón inclinado, doblez vivo y cara blanca
    with h.fino(.4): manta(h, a, b, [(-3.0, 8.05), (9., 8.05)][::-1], 'sombra_k', 2); manta(h, a, b, [(7., 8.05), (7., 3.)][::-1], 'vidrio_k', 2); manta(h, a, b, [(7., 4.3), (-3., lambda j: 1.7 + .6 * piso(*P(j, -3.)[:2])), (-7., lambda j: piso(*P(j, -7.)[:2]) + .05), (-11., lambda j: piso(*P(j, -11.)[:2]) - .6)][::-1], 'concreto_k', 2)
    with h.fino(.8):
        for j in (38.75, 40.0, 41.6, 42.85): h.torno([(.62, 2.5), (.62, 8.6)], 'acero_k', *P(j, -3.6)[:2], n=16)
        for j in (38.7, 40.45, 42.2): h.torno([(.9, 2.5), (.9, 8.2)], 'sombra_k', *P(j, 2.)[:2], n=10)
        for j, e in ((a, -1), (b, 1)):   # a los dos lados la banda blanca baja en un muro inclinado que sigue al pasto
            f0 = pie(j) - .5; c = [(9., 2.4), (9., 8.2), (-3., 8.), (-4.4, talud(j, -4.4) + .25), (-6.45, talud(j, -6.45) + .35), (f0, talud(j, f0) + .35), (f0, 2.4)]; k = .85 / 11.9
            q = [P(j - e * .02, d, z) for d, z in c]; w = [P(j + e * k, d, z) for d, z in c]; h.plano(q if e < 0 else q[::-1], 'blanco_k'); h.plano(w[::-1] if e < 0 else w, 'blanco_k'); h._faja(*((q + q[:1], w + w[:1]) if e > 0 else (w + w[:1], q + q[:1])), 'blanco_k')
        for j in (38.9, 40.7, 42.4):   # rojo que se alcanza a ver por la sala
            with afuera(h, j, 6.9, 0): h.caja(-5, -.05, 6.4, 5, 0, 7.4, 'butaca_k')
    j0, total = 39.752, 31.98; lj = total / (41.768 - 39.752)   # «Estadio AKRON», treinta y dos metros sobre la orilla del dosel; cada letra con su ancho y su alto
    fila = []; u = 0.
    for c in 'Estadio': fila.append((c, u, 2.78, 2.95, 'rojo_k')); u += LETRERO[c][0] * 2.78 + .21
    u += .73 - .21; fila.append(('A', u, 3.24, 3.4, 'azul_k')); fila.append(('^', u, 3.24, 3.4, 'rojo_k')); u += 1.32 * 3.24 + .1; s2 = (total - u - sum(LETRERO[c][0] for c in 'KRON') * 3.2) / 3
    for c in 'KRON': fila.append((c, u, 3.2, 2.48, 'azul_k')); u += LETRERO[c][0] * 3.2 + s2
    with h.fino(1.3):
        for c, u, e, eh, mat in fila:
            an, D = LETRERO[c] if c != '^' else (1.32, PICO); j = j0 + (u + an * e / 2) / lj
            with afuera(h, j, -5.6, 11.55):
                for i, (con, hu) in enumerate(D):   # cada trazo un pelo adelante del otro: encimados en el mismo plano se manchan
                    g = _gira([((p[0] - an / 2) * e, p[1] * eh) for p in con]); k = [_gira([((p[0] - an / 2) * e, p[1] * eh) for p in q], -1) for q in hu]; f = -.12 if c == '^' else 0; h.losa(g, f - .35 - .03 * i, f, mat, False, k)
                    h.losa(_gira(_crece(g, .27)), f + .03 * i, f + .6, 'placa_k', True)
    with h.fino(.5):
        for i in range(9):
            with afuera(h, j0 + .04 + 1.94 * i / 8, -5.35, 0): [h.caja(x - .06, .1, 9.9, x + .06, .22, 12.4, 'verde_k') for x in (-.45, .45)]; h.tubo([(-.45, .16, 10.7), (.45, .16, 11.5)], .04, 'verde_k', n=4)
def _crece(c, r):   # el contorno, r metros más grande
    q = np.array(c, float); q = q if (np.cross(q, np.roll(q, -1, 0))).sum() > 0 else q[::-1]; d = np.roll(q, -1, 0) - q; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); a = np.roll(n, 1, 0); t = (a + n) / np.maximum(1 + (a * n).sum(1), .5)[:, None]; return [tuple(p) for p in q + t * r]

# ---- lo que asoma del talud: sala del norte, respiraderos, túneles; y las casetas de la explanada ----
def respiradero(h, j, d, r, asoma=.55, lam=7):
    e = .4; x, y, z = P(j, d, talud(j, d)); q = P(j, d - e, talud(j, d - e)); w = P(j, d + e, talud(j, d + e)); v = np.subtract(w, q); v /= np.linalg.norm(v); f = float(ang(j)); t = np.array([-sin(f), cos(f), 0]); n = np.cross(t, v); c = np.array([x, y, z]); N = 36
    aro = lambda R, a: [tuple(c + (t * cos(2 * pi * i / N) + v * sin(2 * pi * i / N)) * R + n * a) for i in range(N + 1)]
    h.malla([aro(r + .55, -.6), aro(r + .45, asoma * .75), aro(r + .3, asoma), aro(r + .02, asoma), aro(r - .08, asoma * .7), aro(r - .1, -1.5)], 'blanco_k', cerrada=True); h.plano(aro(r, -1.3)[:-1], 'sombra_k')
    for i in range(lam): a = (2 * (i + .5) / lam - 1) * r * .97; l = (max(r * r - a * a, .01)) ** .5; o = c + v * a - n * .25; h.plano([tuple(o - t * l - n * .28 - v * .05), tuple(o + t * l - n * .28 - v * .05), tuple(o + t * l + n * .12 + v * .16), tuple(o - t * l + n * .12 + v * .16)], 'gris_k')
def norte(h):
    a, b = HALL
    with h.fino(1.):
        manta(h, a, b, [(-9.4, 9.2), (-14.6, 9.25), (-14.75, 9.1), (-14.7, 8.55), (-9.4, 8.5)][::-1], 'blanco_k', 3, filo=True); manta(h, a + .1, b - .1, [(-13.6, 4.2), (-13.6, 8.6)], 'vidrio_k', 3)
        for i in range(14):
            with afuera(h, a + .1 + (b - a - .2) * i / 13, -13.75, 4.3): h.caja(-.12, -.1, 0, .12, .1, 4.3, 'blanco_k')
        for j, e in ((a, 1), (b, -1)):   # los costados, inclinados
            c = [(-7.6, 9.6), (-15.4, 9.6), (-23.5, 1.2), (-7.6, 1.2)]; q = [P(j, d, z) for d, z in c]; w = [P(j - e * .055, d, z) for d, z in c]; h.plano(q if e > 0 else q[::-1], 'blanco_k'); h.plano(w[::-1] if e > 0 else w, 'blanco_k'); h._faja(*((q + q[:1], w + w[:1]) if e < 0 else (w + w[:1], q + q[:1])), 'blanco_k')
        manta(h, a, b, [(-19., 4.42), (-9.8, 4.45)], 'concreto_k', 2); respiradero(h, 27.2, -12.6, 2.5); respiradero(h, 26.9, -17.9, 2.05, .5, 5); respiradero(h, 24., -11.9, 4.7, .7, 11)
        for j in (50.35, 5.95, 10.67, 18.05, 60.39, 62.51):   # los túneles de servicio: un marco blanco acostado en el pasto
            d0 = pie(j) - .2; z0 = piso(*P(j, d0)[:2]); T = np.linspace(-14, 2, 161); z1 = z0 + 5.8; d1 = float(T[np.argmin([abs(talud(j, t) - z1) for t in T])]); s = lambda d, a: talud(j, d) + a; dm = d0 + .58 * (d1 - d0)
            with afuera(h, j, 0, 0):
                c = [(d0 - .15, z0 - .8), (d0 - .15, s(d0 - .15, .6)), (d1 + .1, s(d1 + .1, .6)), (d1 + 1., s(d1 + 1., -.6)), (d0 + 1.2, z0 - .8)]
                for x0, x1 in ((-3.8, -3.05), (3.05, 3.8)): h.plano([(x0, *p) for p in c[::-1]], 'losa_k'); h.plano([(x1, *p) for p in c], 'losa_k'); h.plano([(x0, *c[0]), (x1, *c[0]), (x1, *c[1]), (x0, *c[1])], 'losa_k'); h.plano([(x0, *c[1]), (x1, *c[1]), (x1, *c[2]), (x0, *c[2])], 'losa_k'); h.plano([(x0, *c[2]), (x1, *c[2]), (x1, *c[3]), (x0, *c[3])], 'losa_k')
                e0, e1 = d1 - .75, d1 + .1; h.plano([(-3.05, e0, s(e0, .1)), (3.05, e0, s(e0, .1)), (3.05, e0, s(e0, .6)), (-3.05, e0, s(e0, .6))], 'losa_k'); h.plano([(-3.05, e0, s(e0, .6)), (3.05, e0, s(e0, .6)), (3.05, e1, s(e1, .6)), (-3.05, e1, s(e1, .6))], 'losa_k'); h.plano([(-3.05, *c[2]), (3.05, *c[2]), (3.05, *c[3]), (-3.05, *c[3])], 'losa_k')
                h.plano([(-3.05, d0, z0 - .3), (3.05, d0, z0 - .3), (3.05, d0, s(d0, .12)), (-3.05, d0, s(d0, .12))], 'cortinilla_k')   # la cortina blanca abajo y la sombra arriba
                for p, q, mat in ((d0, dm, 'cortinilla_k'), (dm, e0, 'sombra_k')): h.plano([(-3.05, p, s(p, .12)), (3.05, p, s(p, .12)), (3.05, q, s(q, .12)), (-3.05, q, s(q, .12))], mat)
CASETAS = ([(-168.9, 63.2), (-168.1, 59.7), (-156.2, 62.4), (-157, 65.9)], [(-163.1, 80.3), (-162.3, 76.8), (-150.4, 79.5), (-151.2, 83)], [(-156.6, 98.4), (-155.8, 94.9), (-143.9, 97.6), (-144.7, 101.1)], [(-150.4, 115.5), (-149.6, 112), (-137.6, 114.7), (-138.4, 118.2)])   # de OpenStreetMap, desde el centro del pedazo de suelo (-11876, 1187)
def _loc(X, Y): X, Y = X + .5, Y - 1.5; return X * _c + Y * _s, -X * _s + Y * _c
def casetas(h):
    for C in CASETAS:
        q = np.array([_loc(*p) for p in C]); m = q.mean(0); v = q[2] - q[1]; L = np.linalg.norm(v); g = degrees(atan2(v[1], v[0])); z = piso(*m)
        with h.en(*m, z, g + 180), h.fino(.9):
            for x, e in ((-L / 2, 1), (L / 2 - 3.6, 1)): c = [(x, -.6), (x + 3.4, -.6), (x + 2.7, 4.2), (x - .7, 4.2)]; h.losa(c, -1.9, 1.9, 'blanco_k')
            h.caja(-L / 2 + 2.6, -1.7, 3.6, L / 2 - 4., 1.7, 4.0, 'blanco_k', base='gris_k')
            for i in range(4): h.caja(-1.9 + i * 1.05, -.7, 0, -1.6 + i * 1.05, .7, 1.1, 'gris_k')
            h.caja(-2.2, 1.2, 0, 2.4, 1.3, 3.6, 'sombra_k')

def modela(h):
    h.cables = []
    with h.en(0, 0, 0, GIRO):
        for f in (techo, columnas, cono, gradas, campo, pantallas, entrada, norte, casetas): f(h)
CUADRO = 8.   # metros por cuadro en la versión de lejos: es mucho más grande que los demás
def lejos(h):
    with h.en(0, 0, 0, GIRO):
        manta(h, 0, 64, [(2.7, 43.5), (32, 47.9), (60, 43.4)], 'v', .5); manta(h, 0, 64, [(1.8, 39.5), (0, 41.6), (2.7, 43.5)], 'v', .5); manta(h, 0, 64, [(60, 39), (26, 35.9), (1.8, 39.5)], 'v', .5); manta(h, 0, 64, [(lambda j: -20., lambda j: piso(*P(j, -20.)[:2]) - 1), (13., 26.8)], 'v', .5); manta(h, 0, 64, [(20.5, 27.3), (38.4, 15.6), (46, 7.2), (65.6, -3.2), (65.7, -4.6)], 'v', .5); manta(h, 0, 64, [(13, 27.1), (20.5, 27.1)], 'v', .5)
        q = OV.punto(np.linspace(-pi / 2, 3 * pi / 2, 33), 65.6); y = np.linspace(-68, 68, 9); w = lambda t: float(np.interp(abs(t), q[8:17, 1], q[8:17, 0]))
        for a, b in zip(y, y[1:]): h.plano([(-w(a), a, ZC), (w(a), a, ZC), (w(b), b, ZC), (-w(b), b, ZC)], 'v')
def suelo(s):   # el suelo sencillo de las pruebas y del horneado: un anillo, para no tapar la cancha; va un metro abajo para que la orilla enterrada del talud no salga negra
    with s.en(0, 0, 0, GIRO):
        for d0, d1, mat in ((-22, -4, 'loma_k'), (-200, -22, 'explanada_k')): manta(s, 0, 64, [(d, (lambda j, d=d: piso(*P(j, d)[:2]) - 1.)) for d in np.linspace(d0, d1, 5 if d1 > -10 else 4)], mat, 1)

def suelo_akron(e):
    """El piso de alrededor: concreto claro en la explanada y gris en el circuito; los jardines son los de OpenStreetMap, que llegan hasta debajo del talud."""
    import json, os
    s, (PX, PY) = e['s'], e['centro']; O = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'osm-suelo.json')))['akron']
    s.tapa([(-260, -260), (260, -260), (260, 260), (-260, 260)], .008, 'circuito_k')
    q = next([(x - PX, y - PY) for x, y in o['p']] for o in O if o.get('rel') == 15835036 and o.get('rol') == 'outer'); q = q[:-1] if q[0] == q[-1] else q; a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1])); s.tapa(q if a > 0 else q[::-1], .045, 'explanada_k')
    with s.en(CENTRO[0] - PX, CENTRO[1] - PY, 0, GIRO):
        manta(s, *FACHADA, [(-16., .046), (-2., .046)], 'explanada_k', 3)      # de la explanada a la puerta
        manta(s, 25.2, 26.6, [(-24., .104), (-2., .104)], 'pasto', 2)          # aquí OpenStreetMap trae un camino que en la foto no está
suelo_akron.quita = (288910181, 1171313981, 1171313982, 1171313983, 1171313984, 1171313985, 1171313986, 1171325747, 1171325748, 559976964, 559976965, 559976966, 559976967, 559976968)

# ---- cámaras de las fotos y luces de la noche ----
def _v(ojo, yaw, pitch, F, tam, giro=0., sube=0.): d = (sin(yaw) * cos(pitch), cos(yaw) * cos(pitch), sin(pitch)); return dict(ojo=_r(ojo), mira=_r([o + 100 * q for o, q in zip(ojo, d)]), f=degrees(2 * np.arctan(tam[0] / 2 / F)), tam=tam, giro=giro, sube=sube)
def _w(ojo, mira, f, tam=(1600, 1000)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=0, sube=0)
VISTAS = {'sena': _v((-127.63, 108.62, 4.86), 2.262, .2334, 1590., (1900, 544)), 'pierna': _w((-150, 95, 22), (-112, 62, 6), 38), 'pierna2': _w((-105, 150, 22), (-82, 98, 6), 38),
    'boca': _w((95, -160, 14), (77, -124, 8), 24), 'gua': _v((133.4, 284.2, -3.7), -2.674, .198, 1894.2, (1920, 1116), degrees(-.026)), 'b': _v((-192.2, 140.7, 2.9), 2.177, .169, 1150.7, (1440, 810), degrees(-.019)), 'chi': _v((50.2, -452.8, 7.5), -.097 - .0343, .188 - .0605, 3086, (1864, 1287), degrees(-.009)),
    'f': _v((-53.6, -102.1, 28.4), radians(31.66), radians(-12.64), 1357.4, (1920, 1083), -2.07), 'e': _v((57.01, -100.37, 28.33), -.50394, -.1911, 958.33, (2071, 1184), degrees(.02672)),
    'a': _w((-127.6, 108.6, 4.9), (-60, 60, 26), 96, (1600, 1000)), 'aire': _w((-230, -330, 260), (0, 5, 12), 44), 'aire2': _w((-300, 160, 130), (0, 0, 18), 46), 'alto': _w((0, -20, 420), (0, 0, 0), 46, (1400, 1500)), 'norte': _w((70, 215, 14), (30, 120, 8), 60)}
BL, CA, DO = (.94, .97, 1.), (1., .80, .55), (1., .88, .66)
LUCES = [(_r(P(j, 57.5, 37.)), _r(P(j + 32 + k, 70., -4.)), BL, 52000, 92) for j in range(0, 64, 4) for k in (0,)] + [(_r(P(j, 17., 28.)), _r(P(j, 24., 37.)), DO, 5200, 150) for j in range(0, 64, 4)] + [(_r(P(j, -21., piso(*P(j, -21.)[:2]) + .8)), _r(P(j, 0., 20.)), CA, 7000, 95) for j in (2, 8, 14, 20, 25, 45, 50, 56, 61)] + [(_r(P(j, -4.5, 7.7)), _r(P(j, -5.5, 3.)), DO, 1500, 150) for j in (38.6, 39.6, 40.6, 41.6, 42.6)]
