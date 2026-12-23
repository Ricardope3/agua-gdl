"""Puente Matute Remus: dos pilones de lámina doblada, inclinados hacia afuera, cien tirantes y dos tableros paralelos con su viaducto.
Adentro se trabaja en el marco del puente: x por el eje hacia el oriente (el medio del claro en x = U), y hacia el norte, z = 0 en el pavimento del claro. Pilones, anclas y tableros: resueltos de ocho fotos (pose_pte.py) y de una desde abajo (pte_abajo2.py)."""
from math import pi, sin, cos, radians, degrees, hypot, atan, tan
from pathlib import Path
import json
import numpy as np
import kit; from kit import rect, circulo
CENTRO, GIRO, U, PISO = (-4677.4, -618.4), -29.2, 177.125, 6.45
ESCALA = 2   # cm por unidad: el viaducto se sale de los 320 m que caben en enteros de 16 bits
def _r(p): a = radians(GIRO); x, y = p[0] - U, p[1]; return (x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), p[2] + PISO)
def _c(ojo, yaw, pitch, giro, f, tam):   # una cámara resuelta: f en anchos de la foto
    y, p = radians(yaw), radians(pitch); q = (ojo[0] - 40 * cos(y) * cos(p), ojo[1] - 40 * sin(y) * cos(p), ojo[2] + 40 * sin(p)); return dict(ojo=_r(ojo), mira=_r(q), f=degrees(2 * atan(.5 / f)), tam=tam, giro=giro, sube=0.)
def _v(ojo, mira, f, tam=(1280, 720)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam)
VISTAS = {
    'g8': _c((290.35, 4.58, 1.52), .09, 14.12, -.7, 14 / 17.3, (960, 721)), 'g9': _c((270.41, 4.13, 1.04), .86, 17.54, -.22, 16 / 17.3, (960, 721)), 'g3': _c((238.65, 4.67, 1.22), 2.39, 10.95, -2.2, 16 / 17.3, (960, 721)), 'g4': _c((198.2, 4.87, 1.03), 3.12, 14.04, -3.04, 32 / 17.3, (960, 721)),
    'ga': _c((338.81, -37.55, -5.51), -21.99, 9.39, -1.58, 54 / 36, (960, 720)), 'g0': _c((262.66, 35.21, -5.97), 31.91, 15.23, -.46, 18 / 22.3, (960, 640)), 'g1': _c((268.17, -39.01, -4.88), -31.81, 14.35, 17.53, 18 / 22.2, (960, 640)), 'gb': _c((415.15, -.24, -1.35), -.62, 6.02, -.46, 3.138, (960, 720)),
    'gd': _c((322.85, -.21, -5.1), .12, 34.11, .39, .892, (960, 1417)),
    'lado': _v((150, -150, 28), (177, 0, 10), 50), 'arriba': _v((330, -120, 95), (190, 0, 5), 50), 'todo': _v((60, -560, 230), (60, 0, 0), 62), 'abajo': _v((285, -30, -4.8), (240, 0, 0), 55),
}
CI, VI, BL = (.1, .62, 1.), (.4, .34, 1.), (.92, .96, 1.)
def tierra(x): return -PISO - .0117 * (x - U)   # el suelo de la página: un plano que baja hacia el oriente
def suelo(s): s.plano([(*_r((x, y, 0))[:2], tierra(x) + PISO) for x, y in ((-520, -320), (620, -320), (620, 320), (-520, 320))], 'plaza')
def desnivel(dx, dy): return tierra(U + dx * cos(radians(GIRO)) + dy * sin(radians(GIRO))) + PISO   # para «parche.py», que pinta el suelo plano
def suelo_puente(e):
    """El parque lineal: andador de concreto en medio, grava bajo los tableros, pasto y flores a los lados."""
    s, (px, py), osm = e['s'], e['centro'], json.load(open(Path(__file__).with_name('osm-suelo.json')))['puente']; por = {o.get('id'): [(x - px, y - py) for x, y in o['p']] for o in osm}
    p = por[623839145]; p = p[:-1] if p[0] == p[-1] else p; s.tapa(p if sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) > 0 else p[::-1], .02, 'pasto')
    with s.en(CENTRO[0] - px, CENTRO[1] - py, 0, GIRO), s.en(-U, 0, 0):
        tramos = [(-436, -262), (-203, -128), (-112, -64), (-20, 60), (60, 153), (195, 291), (346, 362), (392, 414)]
        for a, b in tramos:
            s.tapa(kit.rect(a, -11.6, b, 11.6), .026, 'grava_p'); s.tapa(kit.rect(a, -5.6, b, 5.4), .034, 'concreto'); n = max(1, round((b - a) / 27))
            for i in range(n):
                u0, u1 = a + (b - a) * (i + .12) / n, a + (b - a) * (i + .88) / n
                for y0, y1, m in ((13., 14.3, 'flor_morada'), (-14.3, -13., 'flor_morada'), (-.5, .5, 'jardin')):
                    if m == 'jardin' or i % 2: s.tapa(kit.rect(u0, y0, u1, y1), .042, m)
        s.tapa(kit.rect(364.6, -12.6, 390, 9.8), .115, 'claro_piso'); [s.tapa(kit.rect(x, y, x + l, y + w), .13, 'concreto') for x, y, l, w in ((366.5, -10.5, 5, 19), (377, -4, 6.5, 2.2), (377, 3.5, 6.5, .7), (385.6, -10.5, 3.4, 19))]
    pista = [(x, y) for x, y in por[1380345769]]; e['tira'](pista, 2.6, .045, 'pista_p')
suelo_puente.quita = (142721796, 732729801, 732729802, 805802346, 897541629, 897541630, 1245661863, 1245661864)
def copia(h, clave, fn):
    """La primera pieza de cada clave se hornea; las demás, aunque cambien de tamaño o de inclinación, usan su luz."""
    v0, c0, f0 = len(h.P), len(h.cartas), len(h.F); fn(); n = len(h.P) - v0; r = h.vistas.setdefault((clave, n), v0)
    if r != v0: h.K[v0:] = h.K[r:r + n]; h.C[v0:] = h.C[r:r + n]; h.FR[f0:] = [True] * (len(h.F) - f0); del h.cartas[c0:]
# ---- el trazo: altura del pavimento y eje de cada tablero ----
_X = np.arange(-470., 561.)
def _suave(x, y, k=31): v = np.interp(_X, x, y); w = np.ones(k) / k; return [v := np.convolve(np.pad(v, k // 2, 'edge'), w, 'valid') for _ in range(2)][-1]
_Z = _suave((-470, -430, -330, -290, -240, -185, -100, 0, 80, 140, 290, 345, 391, 415, 470, 516, 560), (tierra(-470) + .1, tierra(-430) + .1, 4.2, 5.1, 5.0, 4.3, 3.0, 1.5, .4, 0, 0, -.5, -1.9, -3., -6.9, tierra(516) + .1, tierra(560) + .1))
_Y = {1: _suave((-430, -308, 60, 110, 300, 391, 525), (9.6, 9.3, 6.9, 6.65, 6.65, 6.4, 5.6)), -1: _suave((-430, -308, 60, 110, 300, 391, 525), (6.5, 6.55, 6.6, 6.65, 6.65, 8.4, 9.2))}
def zp(x): return float(np.interp(x, _X, _Z))
def yc(s, x): return s * float(np.interp(x, _X, _Y[s]))
VIA = np.linspace(-308, 391, 14); TODO = np.r_[np.linspace(-430, -308, 4), VIA[1:], np.linspace(391, 525, 4)[1:]]
# ---- pilones (marco del pilón: x hacia afuera del claro, y a los lados) ----
X1, X2 = 213.2, 141.05
A, C, N, J, K = (18.49, 0, 34.41), (17.84, 0, 31.06), (16.04, 0, 28.96), (16.2, 2.27, 26.76), (8.8, 14.66, 11.41)
def eje(z): return .448 * (z + 6.85)
def _m(p): return (2 * eje(p[2]) - p[0], p[1], p[2])   # la cara de atrás es el espejo de la de enfrente
def _baja(p, q, z=-7.7): t = (z - p[2]) / (q[2] - p[2]); return tuple(p[i] + (q[i] - p[i]) * t for i in range(3))   # las patas entran al suelo
P1, P2, P3, P4 = _baja(_m(J), (-1.56, 18.99, -6.85)), _baja(J, (4.18, 17.8, -6.85)), _baja(K, (2.65, 21.34, -6.85)), _baja(_m(K), (-6.02, 20.13, -6.85))
ADENTRO = [(16.95, 1.75, 29.7), (16.62, 2.25, 28.9), (16.23, 2.73, 27.75), (15.58, 2.98, 24.9)]
AFUERA = [(15.85, 3.43, 27.1), (15.47, 3.98, 26.14), (15.10, 4.50, 25.2), (14.72, 5.05, 24.2), (14.32, 5.6, 23.2), (13.92, 6.2, 22.2), (13.55, 6.7, 21.2), (12.58, 8.04, 18.7)]
YT = 12.3; TUBO = 92., 262.25   # los tubos de los tirantes: dos en las orillas y uno en medio
def de(p, s2, q): X, s = (X1, 1) if p == 1 else (X2, -1); return (X + s * q[0], s2 * q[1], q[2])
def cara(h, pts, hacia, mat):
    P = [np.array(p, float) for p in pts]; n = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)); n = n if n @ np.array(hacia) > 0 else -n; g = hypot(n[0], n[1]) or 1.; h.plano([tuple(p) for p in (P if n @ np.cross(P[1] - P[0], P[2] - P[0]) > 0 else P[::-1])], mat, org=((P[0][1] * n[0] - P[0][0] * n[1]) / g, 0) if mat == 'tabla_p' else None)
def _en(l, z):   # el punto a la altura z de una línea quebrada que baja
    i = max([k for k in range(len(l) - 1) if l[k][2] >= z] or [0]); a, b = l[i], l[i + 1]; u = (z - a[2]) / (b[2] - a[2]); return tuple(a[k] + (b[k] - a[k]) * u for k in range(3))
def faja(h, filas, hacia, mat):
    G = np.array(filas, float); n = sum(np.cross(G[i, -1] - G[i, 0], G[i + 1, 0] - G[i, 0]) for i in range(1, len(G) - 1)); h.malla(G if n @ np.array(hacia, float) > 0 else G[:, ::-1], mat, suave=False)
def pilon(h, p):
    s = 1 if p == 1 else -1
    for s2 in (1, -1):
        t = lambda q: de(p, s2, q); m = 'acero_p'; zs = (34.41, 31.06, 28.96, 26.76, 22, 17, 11.41, 6, 0, -7.7); at = lambda *l: [_en(l, z) for z in zs]
        FI, FQ, FO = at(A, C, J, P2), at(A, K, P2), at(A, K, P3); BI, BQ, BO = at(A, _m(C), _m(J), P1), at(A, _m(K), P1), at(A, _m(K), P4)
        with h.fino(1.45):   # tiras a lo largo de la pierna: la cara de enfrente (con su doblez abajo), la de atrás, el canto de afuera y el de adentro
            for tira, d in ((zip(FI, FQ, FO), (s, 0, -.2)), (zip(BI, BQ, BO), (-s, 0, .2)), (zip(FO, BO), (-.4 * s, s2, .5)), (list(zip(FI, BI))[3:], (.3 * s, -s2, -.6))): faja(h, [[t(q) for q in r] for r in tira], d, m)
            for ps, d in (((N, J, _m(J)), (.3 * s, -s2, -.6)), ((C, N, J), (s, -s2, -.5)), ((_m(C), N, _m(J)), (-s, -s2, -.5))): cara(h, [t(q) for q in ps], d, m)
    x, y, z = de(p, 1, A)   # las luces rojas para los aviones
    with h.fino(.8):
        h.caja(x - .5, -.06, z - .35, x + .5, .06, z + .22, 'gris_p'); [h.tubo([(x + d, 0, z + .2), (x + d, 0, z + .62)], .13, 'faro_p', n=6) for d in (-.42, .42)]
def u3(a, b): d = np.array(b, float) - np.array(a, float); return d / np.linalg.norm(d)
def viga(h, a, b, w, l, mat, tapa=True):   # prisma recto de a a b, w de ancho a los lados y l en el otro sentido
    a, b = np.array(a, float), np.array(b, float); d = u3(a, b); e = np.cross((0, 0, 1.), d) if abs(d[2]) < .995 else np.array((1., 0, 0)); e /= np.linalg.norm(e); f = np.cross(d, e); q = [(-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2)]; B = [a + e * i + f * j for i, j in q]; T = [b + e * i + f * j for i, j in q]
    for i in range(4): o = B[i] + B[(i + 1) % 4] - 2 * a; cara(h, [B[i], B[(i + 1) % 4], T[(i + 1) % 4], T[i]], o, mat)
    if tapa: cara(h, T, d, mat)
def tirante(h, s, b, grueso):
    """Del ancla en el tablero al casquillo en el pilón: bloque, tubo, collar, cable y casquillo."""
    s, b = np.array(s, float), np.array(b, float); d = u3(b, s); en = lambda z: b + d * ((z - b[2]) / d[2]); zb, zt, r, rc = (1.4, 2.95, .15, .095) if grueso else (.95, 1.95, .125, .062)
    with h.fino(.7): viga(h, en(-.8), en(zb), .7, .78, 'blanco_p')
    with h.fino(.45):
        a = en(zt); h.tubo([en(zb - .05), a], r, 'blanco_p', n=8, tapas=False); h.tubo([a - d * .06, a, a + d * .38, a + d * .85], [r, r * 1.55, r * 1.55, rc + .01], 'blanco_p', n=8, tapas=False)
        for g in (0, pi / 2, pi, 3 * pi / 2):   # las cartelas del pie
            e = np.cross((0, 0, 1.), d); e /= np.linalg.norm(e); f = np.cross(d, e); w = e * cos(g) + f * sin(g); q = np.cross(d, w) * .012; o = en(zb); [cara(h, [o + w * r + v, o + w * .33 + v, o + w * r + d * .42 + v], v, 'blanco_p') for v in (q, -q)]
        h.tubo([s - d * .5, s + d * -.05, s + d * .9], [r * 1.25] * 3, 'blanco_p', n=8); h.tubo([s - d * .62, s - d * .5], [r * 1.65] * 2, 'blanco_p', n=8)
    with h.fino(.12):
        v = len(h.P); h.tubo([a + d * .8, s - d * .55], rc, 'cable_p', n=4, tapas=False); h.cables.append((v, len(h.P), int(grueso)))
def tirantes(h):
    h.cables = []; h.cable = 'cable_p'; af = [258, 254, 250, 246, 242, 238, 234, 230.3]; fa = [194.3, 198.4, 202.4, 206.5, 210.5, 214.6, 218.8, 222.7]; ad = [258, 253.5, 246.9, 243.4, 235.3, 233.4, 224.8, 223]; da = [179.9, 185.1, 190.4, 194.7, 203.2, 206.6, 215.5, 218.9]   # medidas en dos fotos: van por pares
    for p in (1, 2):
        w = lambda x: x if p == 1 else X1 + X2 - x
        for s2 in (1, -1):
            pon = lambda lado, q, b, g: copia(h, ('t', p, s2, lado, g), lambda: tirante(h, de(p, s2, q), b, g))
            for q, x, y in zip(AFUERA, af, fa): pon(0, q, (w(x), s2 * YT, 0), False); pon(1, _m(q), (w(y), s2 * YT, 0), False)
            pon(2, (eje(12.2), 9.35, 12.2), (w(226.5), s2 * YT, 0), False)
            for i, q in enumerate(ADENTRO): k = 2 * i + (s2 < 0); pon(0, q, (w(ad[k]), 0, 0), True); pon(1, _m(q), (w(da[k]), 0, 0), True)
# ---- tableros ----
def barre(h, s, perfil, mat, xs, m=None):
    """Lleva un perfil (v hacia afuera desde el eje del tablero, z desde el pavimento), contra el reloj con v a la derecha, por las estaciones xs."""
    xs = np.array(xs, float); Y = np.array([yc(s, x) for x in xs]); Z = np.array([zp(x) for x in xs])
    for (v0, z0), (v1, z1) in zip(perfil, perfil[1:]):
        f = lambda v, z: np.c_[xs, Y + s * v, Z + z]; G = np.array([f(v0, z0), f(v1, z1)]); n = np.cross(G[0, 1] - G[0, 0], G[1, 0] - G[0, 0]); d = np.array((0, s * (z1 - z0), -(v1 - v0)))
        h.malla(G if n @ d > 0 else G[:, ::-1], mat, m=m)
def pasos(a, b, d=11.): return np.linspace(a, b, max(2, int(round((b - a) / d)) + 1))
def baranda(h, s, v, a, b):   # tres tubos corridos sobre placas inclinadas
    xs = pasos(a, b)
    for z, r in ((.74, .068), (.45, .068), (.16, .1)): h.tubo([(x, yc(s, x) + s * v, zp(x) + z) for x in xs], r, 'blanco_p', n=5, tapas=False)
def placa(h, d):   # la placa que sostiene los tubos, por afuera de ellos; d: hacia dónde queda afuera
    q = [(.02 * d, .04), (.3 * d, .04), (.06 * d, .8), (.02 * d, .8)]
    for x, n in ((-.035, -1), (.035, 1)): cara(h, [(x, y, z) for y, z in q], (n, 0, 0), 'blanco_p')
    cara(h, [(-.035, .3 * d, .04), (.035, .3 * d, .04), (.035, .06 * d, .8), (-.035, .06 * d, .8)], (0, d, .3), 'blanco_p'); cara(h, [(-.035, .02 * d, .8), (.035, .02 * d, .8), (.035, .06 * d, .8), (-.035, .06 * d, .8)], (0, 0, 1), 'blanco_p')
W0 = 5.05
def tableros(h):
    for s in (1, -1):
        for a, b in zip(TODO, TODO[1:]):
            xs = pasos(a, b); via = a > -308.5 and b < 391.5
            with h.fino(.42): barre(h, s, [(W0 - .32, 0), (-W0 + .32, 0)], 'asfalto_p', xs)
            with h.fino(.3): barre(h, s, [(W0, -.34), (W0, .1), (W0 - .32, .1), (W0 - .32, 0)], 'concreto_p', xs); barre(h, s, [(-W0 + .32, 0), (-W0 + .32, .1), (-W0, .1), (-W0, -.34)], 'concreto_p', xs)
            with h.fino(.22):
                for v in (-W0 + .3, W0 - .3): baranda(h, s, v, a, b)
            with h.fino(.25): barre(h, s, [(-4.08, .015), (-4.24, .015)], 'amarilla_p', xs); barre(h, s, [(4.3, .015), (4.16, .015)], 'raya_p', xs)
            if via:
                with h.fino(.42): barre(h, s, [(-4.45, -.42), (-4.3, -.78), (-4.15, -1.3), (-1.4, -1.3), (-1.25, -.4)], 'blanco_p', xs)   # la caja, cargada hacia el camellón
                with h.fino(.3): barre(h, s, [(-W0, -.34), (-4.45, -.42)], 'concreto_p', xs); barre(h, s, [(-1.25, -.34), (2.78, -.34)], 'sombra_p', xs)
                with h.fino(.42): barre(h, s, [(2.78, -.34), (2.86, -1.2), (4.86, -1.26), (5., -.5), (W0, -.34)], 'blanco_p', xs)   # la caja de la orilla
            else:   # rampa de tierra entre muros
                with h.fino(.3):
                    for v, d in ((-W0, -1), (W0, 1)):
                        lo = [(x, yc(s, x) + s * v, min(tierra(x) - .4, zp(x) - .4)) for x in xs]; hi = [(x, yc(s, x) + s * v, zp(x) - .3) for x in xs]; n = np.cross(np.subtract(lo[1], lo[0]), np.subtract(hi[0], lo[0])); G = [lo, hi] if n[1] * s * d > 0 else [lo[::-1], hi[::-1]]; h.malla(G, 'muro_p', m=lambda i, j, p: ((p[0] + U) % 300., p[2]))
        with h.fino(.3):
            for x in np.arange(-426, 520, 8.9):
                for v in (-1.28, 1.52): copia(h, ('r', s, v), lambda: barre(h, s, [(v + .07, .015), (v - .07, .015)], 'raya_p', (x, x + 4.3)))
        with h.fino(.35):
            for v, d in ((-W0 + .3, -s), (W0 - .3, s)): h.repite(lambda: placa(h, d), [(x, yc(s, x) + s * v, zp(x)) for x in np.arange(-428, 524, 1.0125)])
            def costilla():   # de la caja a la viga de la orilla
                q = [(-1.38, -1.26), (2.86, -1.14), (2.79, -.36), (-1.26, -.36)]
                for x, n in ((-.05, -1), (.05, 1)): cara(h, [(x, s * v, z) for v, z in q], (n, 0, 0), 'blanco_p')
                cara(h, [(x, s * v, z - .02) for (v, z), x in zip((q[0], q[1], q[1], q[0]), (-.14, -.14, .14, .14))], (0, 0, -1), 'blanco_p')
            h.repite(costilla, [(x, yc(s, x), zp(x)) for x in np.arange(-304.3, 389, 4.05)])
        for x, d in ((-308, -1), (391, 1)):   # estribos
            with h.fino(.5), h.en(x, 0, 0): y = yc(s, x); h.caja(-(.9 if d > 0 else 0), min(y - s * W0, y + s * W0), tierra(x) - .4, (0 if d > 0 else .9), max(y - s * W0, y + s * W0), zp(x) - .36, 'muro_p', tapa='concreto_p')
def claro(h):   # los tubos de los tirantes y las vigas que los juntan con los tableros
    a, b = TUBO
    with h.fino(.4):
        for y, r in ((0, .43), (YT, .4), (-YT, .4)):
            for p, q in zip(np.linspace(a, b, 5), np.linspace(a, b, 5)[1:]): h.tubo([(p, y, -.58), (q, y, -.58)], r, 'blanco_p', n=12, tapas=False)
            for x, d in ((a, -1), (b, 1)): h.tubo([(x, y, -.58), (x + .06 * d, y, -.58), (x + .3 * d, y, -.58), (x + .46 * d, y, -.58), (x + .52 * d, y, -.58)], [r * 1.12, r * 1.12, r * .98, r * .6, .02], 'blanco_p', n=12, tapas=False)
        for x, d in ((a, 1), (b, -1)): h.caja(x + d * .3 - .25, -2.6, -1.2, x + d * .3 + .25, 2.6, -.34, 'concreto_p', base='concreto_p'); h.caja(x - .9, -1.7, -.34, x + .9, 1.7, -.02, 'concreto_p', base='concreto_p')
    def cruz():
        q = [(.4, -.86), (2.42, -1.1), (2.24, -.5), (.4, -.36)]
        for s in (1, -1):
            for x, n in ((-.05, -1), (.05, 1)): cara(h, [(x, s * y, z) for y, z in q], (n, 0, 0), 'blanco_p')
            cara(h, [(x, s * y, z) for (y, z), x in zip((q[0], q[1], q[1], q[0]), (-.13, -.13, .13, .13))], (0, 0, -1), 'blanco_p'); cara(h, [(x, s * y, z) for (y, z), x in zip((q[3], q[2], q[2], q[3]), (-.13, -.13, .13, .13))], (0, 0, 1), 'blanco_p')
    with h.fino(.35):
        h.repite(cruz, [(x, 0, 0) for x in np.arange(a + 2.2, b - 1, 4.05)])
        for s in (1, -1): h.repite(lambda: h.caja(-.09, min(s * 11.65, s * 12.), -.9, .09, max(s * 11.65, s * 12.), -.2, 'blanco_p', base='blanco_p'), [(x, 0, 0) for x in np.arange(a + 2.2, b - 1, 4.05)])
PILAS = [252. + 55 * i for i in range(3)] + [102. - 55 * i for i in range(8)]
def rombo(h, x, y0, a0, z0, y1, a1, z1, mat, tapa=False):   # tramo de sección en rombo, con una esquina hacia cada rumbo
    B, T = ([(x + dx * a, y + dy * a, z) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))] for y, a, z in ((y0, a0, z0), (y1, a1, z1)))
    for i, d in enumerate(((1, 1, 0), (-1, 1, 0), (-1, -1, 0), (1, -1, 0))): cara(h, [B[i], B[(i + 1) % 4], T[(i + 1) % 4], T[i]], d, mat)
    if tapa: h.plano(T, mat); h.plano(B[::-1], mat)
def pila(h, x, s):
    z, g = zp(x), tierra(x) - .4; y0 = yc(s, x) - s * 6.65   # el tablero se abre hacia el poniente
    for pie, cab, techo in ((5.8, 3.85, -1.3), (9.6, 10.6, -1.23)):
        yb, yt = y0 + s * pie, y0 + s * cab
        with h.fino(.75): rombo(h, x, yb, 1.12, g, yt, .74, z - 4.13, 'tabla_p')
        with h.fino(.5):
            rombo(h, x, yt, .76, z - 4.15, yt, .84, z - 3.65, 'blanco_p', True)
            for dx, dy in ((1.13, 0), (-1.13, 0), (0, 1.18), (0, -1.18)): h.tubo([(x + dx * .3, yt + dy * .3, z - 3.75), (x + dx, yt + dy, z - 1.86), (x + dx, yt + dy, z + techo + .05)], .2, 'blanco_p', n=8, tapas=False); h.tubo([(x + dx, yt + dy, z - 1.9), (x + dx, yt + dy, z - 1.78)], .25, 'blanco_p', n=8)
    ya, yb = y0 + s * 4.5, y0 + s * 9.95
    with h.fino(.4): h.tubo([(x, ya, z - 3.9), (x, ya + s * .5, z - 3.9), (x, yb - s * .5, z - 3.9), (x, yb, z - 3.9)], [.04, .12, .12, .04], 'blanco_p', n=8, tapas=False)
def columna(h, x):   # la del camellón, en el eje de cada pilón: carga el tubo de en medio
    B, T = ([(x + dx * a, dy * b, z) for dx, dy in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for a, b, z in ((.5, 1.05, tierra(x) - .4), (.62, 1.4, -1.62)))
    with h.fino(.6):
        for i, d in enumerate(((0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, 0, 0))): cara(h, [B[i], B[(i + 1) % 4], T[(i + 1) % 4], T[i]], d, 'tabla_p')
        h.plano(T, 'tabla_p')
    with h.fino(.4):
        h.torno([(.3, -1.64), (.62, -1.56), (.7, -1.4), (.58, -1.18), (.4, -.95)], 'blanco_p', x, 0, 0, n=12)
        for d in (.74, -.74):
            h.tubo([(x + d, -3.3, -1.82), (x + d, 3.3, -1.82)], .05, 'gris_p', n=6)
            for y in (-3.3, 3.3): h.caja(x + d - .16, y - .3, -1.9, x + d + .16, y + .3, -1.55, 'gris_p', base='gris_p')
def materiales(m):
    m.liso('acero_p', '#dde3ea', '#d6dce4', grano=.015, mancha=.02, sucio=.12, bump=.02, veta=.05)   # azuladito para que con el sol dorado quede blanco
    m.liso('blanco_p', '#e2e6ea', '#d6d9dc', grano=.03, mancha=.06, sucio=.25, bump=.04, veta=.08)
    m.liso('cable_p', '#dfe3e6', '#d6dadd', grano=.02, mancha=.05, sucio=.1, bump=0., veta=.05)
    m.liso('gris_p', '#8d8c8a', '#7f7e7c', grano=.05, mancha=.1, sucio=.3, bump=.04)
    m.liso('asfalto_p', '#7a7876', '#6c6a69', grano=.12, mancha=.22, sucio=.2, bump=.1, veta=.1)
    m.liso('concreto_p', '#aca69c', '#99938a', grano=.1, mancha=.2, sucio=.45, bump=.1)
    m.liso('grava_p', '#a79c8c', '#8f8577', grano=.3, mancha=.2, sucio=.2, bump=.2); m.liso('pista_p', '#a5654c', '#94573f', grano=.12, mancha=.15, sucio=.2, bump=.05)
    m.liso('sombra_p', '#a7a49d', '#97948d', grano=.06, mancha=.12, sucio=.3, bump=.05)
    m.piedra('muro_p', '#b0aaa0', '#a8a297', '#8d877d', alto=1.5, largo=3., j=.02, mancha=.2, veta=.2, sucio=.5, grano=.08, bump=.12, tipo=0, cuanta=0.)
    m.piedra('tabla_p', '#a39b8f', '#978f84', '#857d73', alto=.115, largo=2.44, j=.008, mancha=.2, veta=.2, sucio=.45, grano=.08, bump=.2, tipo=0, cuanta=0.)
    m.liso('raya_p', '#e8e6df', '#d3d1ca', grano=.08, mancha=.2, sucio=.2, bump=0.); m.liso('amarilla_p', '#d8a53a', '#c4932f', grano=.08, mancha=.2, sucio=.2, bump=0.); m.liso('faro_p', '#c2261c', '#a81f17', grano=.02, mancha=.05, sucio=.1, luz='#ff2a12', brillo=6.)
def modela(h):
    h.vistas = {}
    with h.en(0, 0, 0, GIRO), h.en(-U, 0, PISO):
        for p in (1, 2): pilon(h, p)
        tirantes(h); tableros(h); claro(h); [columna(h, x) for x in (X1, X2)]; [copia(h, ('p', s), lambda: pila(h, x, s)) for x in PILAS for s in (1, -1)]
RELLENO = [((-.83, .33, -.45), 1.2, (.95, .97, 1.))]   # en la tarde los pilones dan la espalda al sol por el oriente, que es por donde más se les ve
LUCES = []
for _p in (1, 2):
    for _s in (1, -1):
        w = lambda x, y, z: _r(de(_p, _s, (x, y, z)))
        LUCES += [(w(25, 17, -6.2), w(8, 12, 9), VI, 44000, 72), (w(-15, 16.5, -6.2), w(5, 12.5, 9), VI, 40000, 72), (w(6, 34, -6), w(7, 14, 8), VI, 24000, 80), (w(31, 5, 1.), w(15, 4, 25), CI, 50000, 58), (w(-4, 5, 1.), w(13, 4, 25), CI, 42000, 58)]
for _x in PILAS:   # reflectores blancos de la vía por debajo del puente
    for _s in (1, -1): LUCES += [(_r((_x + 4, _s * .6, tierra(_x) + .6)), _r((_x - 1.5, _s * 4.4, zp(_x) - 1.4)), BL, 2600, 105)]
for _x in range(-300, 391, 46):   # y los de las orillas
    for _s in (1, -1): LUCES += [(_r((_x, yc(_s, _x) + _s * 12, zp(_x) - 4.6)), _r((_x, yc(_s, _x) + _s * 4.6, zp(_x) - .6)), BL, 1100, 120)]
def lejos(h):
    m = 'v'
    with h.en(0, 0, 0, GIRO), h.en(-U, 0, PISO):
        for p in (1, 2):
            s = 1 if p == 1 else -1
            for s2 in (1, -1):
                t = lambda q: de(p, s2, q)
                for ps, d in (((A, J, P2, K), (s, 0, -.2)), ((K, P2, P3), (s, 0, -.2)), ((A, _m(J), P1, _m(K)), (-s, 0, .2)), ((_m(K), P1, P4), (-s, 0, .2)), ((A, K, _m(K)), (-.4 * s, s2, .5)), ((K, P3, P4, _m(K)), (-.4 * s, s2, .5)), ((J, _m(J), P1, P2), (.3 * s, -s2, -.6)), ((A, J, _m(J)), (.3 * s, -s2, -.6))): cara(h, [t(q) for q in ps], d, m)
        for s in (1, -1):
            for a, b in zip(TODO, TODO[1:]):
                via = a > -308.5 and b < 391.5; f = lambda x, v, z: (x, yc(s, x) + s * v, zp(x) + z); cara(h, [f(a, -W0, .1), f(b, -W0, .1), f(b, W0, .1), f(a, W0, .1)], (0, 0, 1), m)
                for v, d in ((-W0, -s), (W0, s)): q = [(x, yc(s, x) + s * v, (zp(x) - .95) if via else tierra(x) - .3) for x in (a, b)]; cara(h, [q[0], q[1], f(b, v, .6), f(a, v, .6)], (0, d, 0), m)
                if via: cara(h, [f(a, -4.2, -1.2), f(b, -4.2, -1.2), f(b, W0, -1.), f(a, W0, -1.)], (0, 0, -1), m)
            for x in PILAS:
                for pie, cab in ((5.8, 3.85), (9.6, 10.6)):
                    y0 = yc(s, x) - s * 6.65; B = [(x + i, y0 + s * pie + j, tierra(x) - .3) for i, j in ((-1.1, -1), (1.1, -1), (1.1, 1), (-1.1, 1))]; T = [(x + i, y0 + s * cab + j, zp(x) - 1.3) for i, j in ((-1.1, -1), (1.1, -1), (1.1, 1), (-1.1, 1))]
                    for i, d in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))): cara(h, [B[i], B[(i + 1) % 4], T[(i + 1) % 4], T[i]], d, m)
