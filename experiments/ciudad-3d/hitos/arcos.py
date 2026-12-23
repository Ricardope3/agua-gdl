"""Los Arcos Vallarta. Ejes: x a la derecha de quien ve la cara poniente (sur), y hacia el oriente desde el paño de los arcos, z desde la calle; el módulo se gira GIRO.
Todo está en «metros de foto» (medido en fotos de Commons con sus cámaras resueltas); ESC los hace metros de verdad, contra la planta de OpenStreetMap. Las dos caras son iguales: se hace una y se le da media vuelta."""
from math import acos, asin, cos, hypot, pi, radians, sin, sqrt
import numpy as np
from kit import arco, rect
CENTRO, GIRO, ESC, EJE = (-3758.79, 454.42), -89.565, .937, 3.10
def _r(p): a = radians(GIRO); x, y = ESC * p[0], ESC * (p[1] - EJE); return (x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), ESC * p[2])   # de los metros de foto al mapa
def _v(ojo, mira, f, giro=0, tam=(1920, 1280)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=0)
VISTAS = {
    'b': _v((-13.03, -87.02, 1.48), (-10.67, -27.45, 8.26), 42.11, .29, (1920, 1017)), 'uno': _v((21.83, -32.38, 2.16), (-5.68, 18.77, 17.23), 48.73, -.22, (1920, 1393)), 'p': _v((18.04, -30.02, 2.32), (-7.43, 22.1, 17.66), 61.73, .84),
    'frente': _v((0, -62, 6), (0, 0, 10.5), 38), 'oriente': _v((-9, 58, 5), (0, 6, 10.5), 42), 'aire': _v((34, -44, 40), (0, 3, 8), 38), 'punta': _v((52, -14, 7), (12, 3, 10), 32), 'cerca': _v((6, -17, 3), (5, 0, 11), 72)}
CA, DO, BL, MO = (1., .72, .42), (1., .86, .6), (.96, .97, 1.), (.66, .42, 1.)
_L = [((q * 5.13, y, 1.1), (q * 5.13, 3.1, 12.5), MO, 1500, 120) for q in (-1, 1) for y in (1.3, 4.9)]
for _y in (0, 1):   # las dos caras: desde la calle, desde los balcones y a los nichos
    _k = lambda x, y, z: (x, 6.2 * _y + (1 - 2 * _y) * y, z)
    _L += [(_k(x, -17, .5), _k(x * .8, 0, 12.5), DO, 5200, 84) for x in (-11, 0, 11)] + [(_k(q * 13.7, -4.6, .4), _k(q * 13.7, 0, 5.6), CA, 1150, 112) for q in (-1, 1)] + [(_k(q * 10.8, -1.25, 14.6), _k(q * 10.8, 0, 19.5), CA, 520, 110) for q in (-1, 1)] + [(_k(x, -.95, 15.9), _k(x, .1, 20.4), CA, 260, 130) for x in (-7.95, -5.3, -2.65, 0, 2.65, 5.3, 7.95)]
_L += [((q * 27, 3.1, .5), (q * 17, 3.1, 11), DO, 2600, 70) for q in (-1, 1)]
LUCES = [(_r(a), _r(b), *c) for a, b, *c in _L]
XA, ZA, RA, CX = 5.13, 8.25, 4.25, 13.70   # el eje, el arranque y el radio de los arcos; el eje de los nichos
F, B, P = -.33, -.22, -.10   # paños de abajo: la pilastra, su respaldo y el entrepaño

# ---- dibujos ----
def talavera(k=300):   # un azulejo de los tableros de los entrepaños: azul, con sus pétalos claros en las esquinas y su punto
    L = .14; X, Z = np.meshgrid((np.arange(int(L * k)) + .5) / k / L - .5, (np.arange(int(L * k)) + .5) / k / L - .5); d = np.hypot(np.abs(X) - .5, np.abs(Z) - .5); r = np.hypot(X, Z); I = np.ones(X.shape + (3,)) * [.36, .41, .63]; I[d < .3] = (.71, .74, .85); I[d < .12] = (.30, .35, .57); I[r < .16] = (.24, .28, .48); return I.astype(np.float32)
def rombos(k=110):   # la cadena de rombos blancos de la orilla del nicho
    w, a = .26, .17; X, Z = np.meshgrid((np.arange(int(w * k)) + .5) / k, (np.arange(int(a * k)) + .5) / k); I = np.ones(X.shape + (3,)) * [.13, .15, .23]; I[np.abs(X - w / 2) / .115 + np.abs(Z - a / 2) / .078 < 1] = (.90, .90, .86); return I.astype(np.float32)
def materiales(mt):
    mt.liso('muro_a', '#e7edf4', '#dce4ec', mancha=.07, sucio=.2, veta=.07, bump=.03, grano=.05); mt.liso('moldura_a', '#e9eff5', '#dee5ec', mancha=.07, sucio=.24, veta=.07, bump=.03, grano=.05, costra=.04); mt.liso('coronas_a', '#e0e5e9', '#cbd0d2', mancha=.22, sucio=.3, veta=.2, bump=.05, grano=.08, costra=.16); mt.liso('capitel_a', '#b9b7b3', '#97958f', mancha=.3, sucio=.6, veta=.3)
    mt.piedra('plinto_a', '#b3a9a2', '#a69b94', '#8f857e', .52, .95, .014, .3, .3, .45, .2, .3, mota='#9c918a', cuanta=.07); mt.piedra('rosa_a', '#b9b0aa', '#aba19a', '#948a83', .46, .7, .012, .3, .3, .4, .2, .3, mota='#a5978e', cuanta=.06); mt.liso('gris_a', '#827c75', '#6a655f', mancha=.4, sucio=.5, veta=.4)
    mt.azulejo('amarillo_a', '#eec466', '#e5b652', '#ecd39a', .118, '#f3cf7c', .25, .25, .1); mt.azulejo('naranja_a', '#cf8f5a', '#c4804b', '#b5835c', .118, '#d99c66', .25, .3, .14); mt.azulejo('azul_a', '#36406f', '#2f3862', '#5f6893', .2, '#404b7d', .25, .25, .1); mt.pintado('talavera_a', talavera(), .14, .14, sucio=.2, mancha=.12)
    mt.liso('banda_a', '#2b3348', '#252c3f', mancha=.2, sucio=.2); mt.pintado('rombos_a', rombos(), .26, .17, sucio=.2, mancha=.08); mt.liso('letra_a', '#8ea6c6', '#829bbd', mancha=.1, sucio=.08); mt.liso('reja_a', '#24282d', '#1b1f23', mancha=.2, sucio=.3); mt.vidrio('vidrio_a', '#33353d', '#ffb45a', .5); mt.vidrio('hueco_a', '#232426', '#ffb45a', .1); mt.vidrio('farol_a', '#76889c', '#ffd59a', 2.6)
    mt.liso('azotea_a', '#a9a7a1', '#94928c', mancha=.4, sucio=.4); mt.liso('puerta_a', '#5b4a3c', '#4c3d31', mancha=.3, sucio=.5); mt.liso('placa_a', '#2b2723', '#201d1a', mancha=.2); mt.liso('oro_a', '#c9a548', '#b8953c', mancha=.1, sucio=.1); mt.hojas('seto_a', '#33491f', '#4a6529', '#638036'); mt.agua('agua_a', '#46605c', '#6d8a84')

# ---- piezas ----
def placa(h, c, y0, y1, mat, huecos=()):   # de pie, con canto: contorno (x, z) contra el reloj visto de frente; y0 al frente
    h.plano([(x, y0, z) for x, z in c], mat, [[(x, y0, z) for x, z in q] for q in huecos]); q = c[::-1] + c[-1:]; h._faja([(x, y0, z) for x, z in q], [(x, y1, z) for x, z in q], mat)
def hundido(h, c, y0, y1, mat, fondo, org=None): q = c + c[:1]; h._faja([(x, y0, z) for x, z in q], [(x, y1, z) for x, z in q], mat); h.plano([(x, y1, z) for x, z in c], fondo, org=org)
def muesca(x0, z0, x1, z1, r, n=4, d=0): e = asin(d / (r + d)); return [p for x, z, a in ((x1, z0, pi), (x1, z1, 1.5 * pi), (x0, z1, 2 * pi), (x0, z0, .5 * pi)) for p in arco(x, z, r + d, a - e, a - pi / 2 + e, n)]   # tablero de esquinas mordidas; d: metido hacia adentro
def suave(P, k=3):   # curva que pasa por los puntos (Catmull-Rom); los extremos se quedan
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; f = lambda a, b, c, d, t: .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); return [tuple(f(*Q[i:i + 4], j / k)) for i in range(len(P) - 1) for j in range(k)] + [tuple(P[-1])]
def tira(h, c, z0, z1, mat='muro_a'): h.barrido(c, [(0, z0), (0, z1)], mat, cerrado=False, tapas=False)
def mol(h, c, perfil, mat='moldura_a', cerrada=False, y=0): h.moldura([(x, y, z) for x, z in c], (0, -1, 0), perfil, mat, cerrada=cerrada)
O = lambda x0, x1, a0=0, a1=360, z0=0, z1=1, n=10: [((x0 + x1) / 2 + (x1 - x0) / 2 * cos(radians(a0 + (a1 - a0) * i / n)), (z0 + z1) / 2 + (z1 - z0) / 2 * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
_P = [(.08, 0), (.08, 1), (.4, 1)] + O(.1, .7, 90, -90, .46, 1, 6) + [(.08, .46)]
LETRAS = {'A': (.85, [[(0, 0), (.43, 1), (.86, 0)], [(.17, .35), (.69, .35)]]), 'B': (.72, [[(.08, 0), (.08, 1), (.38, 1)] + O(.1, .64, 90, -90, .53, 1, 5) + [(.08, .53)], [(.4, .53)] + O(.1, .7, 90, -90, 0, .53, 5) + [(.08, 0)]]), 'C': (.85, [O(0, .95, 45, 315)]), 'D': (.85, [[(.08, 0), (.08, 1), (.35, 1)] + O(-.1, .85, 90, -90, 0, 1, 8) + [(.08, 0)]]), 'E': (.6, [[(.6, 1), (.08, 1), (.08, 0), (.62, 0)], [(.08, .52), (.5, .52)]]), 'F': (.58, [[(.58, 1), (.08, 1), (.08, 0)], [(.08, .52), (.48, .52)]]),
    'G': (.9, [O(0, .95, 45, 330), [(.6, .42), (.9, .42), (.9, .1)]]), 'H': (.82, [[(.08, 0), (.08, 1)], [(.74, 0), (.74, 1)], [(.08, .52), (.74, .52)]]), 'I': (.16, [[(.08, 0), (.08, 1)]]), 'J': (.4, [[(.32, 1), (.32, .1), (.2, -.12), (0, -.16)]]), 'L': (.58, [[(.08, 1), (.08, 0), (.58, 0)]]), 'M': (1., [[(.02, 0), (.12, 1), (.5, .15), (.88, 1), (.98, 0)]]), 'N': (.85, [[(.06, 0), (.06, 1), (.8, 0), (.8, 1)]]), 'O': (.95, [O(0, .95)]), 'P': (.7, [_P]), 'R': (.75, [_P, [(.35, .46), (.76, 0)]]),
    'S': (.6, [O(.04, .58, 40, 270, .48, 1, 7) + O(.0, .6, 90, -140, 0, .52, 7)]), 'T': (.76, [[(.38, 0), (.38, 1)], [(0, 1), (.76, 1)]]), 'U': (.8, [[(.05, 1), (.05, .35)] + O(.05, .75, 180, 360, 0, .7, 6) + [(.75, .35), (.75, 1)]]), 'V': (.82, [[(0, 1), (.41, 0), (.82, 1)]]), 'Y': (.8, [[(0, 1), (.4, .5), (.8, 1)], [(.4, .5), (.4, 0)]]), 'Z': (.72, [[(.04, 1), (.7, 1), (.02, 0), (.72, 0)]]), '·': (.2, [[(.05, .5), (.15, .5)]]), '.': (.2, [[(.05, .04), (.15, .04)]]),
    '0': (.64, [O(.02, .62)]), '1': (.4, [[(.06, .8), (.24, 1), (.24, 0)]]), '2': (.62, [O(.04, .58, 160, -30, .42, 1, 7) + [(.02, 0), (.62, 0)]]), '3': (.6, [O(.04, .56, 140, -90, .5, 1, 6), O(.02, .6, 90, -140, 0, .52, 7)]), '4': (.66, [[(.48, 0), (.48, 1), (0, .3), (.66, .3)]]), '5': (.6, [[(.54, 1), (.12, 1), (.08, .56)] + O(.0, .6, 110, -140, 0, .62, 8)]), '8': (.62, [O(.07, .55, 0, 360, .5, 1), O(.02, .6, 0, 360, 0, .54)]), '9': (.62, [O(.02, .6, 0, 360, .4, 1), [(.6, .7), (.5, .2), (.2, 0)]])}
def linea(h, t, x, z, E, y, mat, ancho=None, sep=.16, gordo=.13):
    """Un renglón centrado en x, a trazos; ancho: lo que mide todo el renglón (si no, con separación normal)."""
    an = [E * (.36 if c == ' ' else LETRAS[c][0]) for c in t]; ai = E * sep if ancho is None else (ancho - sum(an)) / (len(t) - 1); u = x - (sum(an) + ai * (len(t) - 1)) / 2; k, m, n = h.carta(), h._m(mat), (0, -1, 0)
    for c, w in zip(t, an):
        for tr in LETRAS[c][1] if c != ' ' else ():
            for (a, b), (d, e) in zip(tr, tr[1:]):
                l = hypot(d - a, e - b)
                if l < 1e-6: continue
                r = gordo * (.42 + .58 * abs(e - b) / l) / 2 if c not in '·.' else .07; p, q = -(e - b) / l * r, (d - a) / l * r; f = r * .5; ux, uz = (d - a) / l * f, (e - b) / l * f
                h.f([h.v((u + E * i, y, z + E * j), n, (u + E * i, z + E * j), (u + E * i, z + E * j), k) for i, j in ((a - ux - p, b - uz - q), (d + ux - p, e + uz - q), (d + ux + p, e + uz + q), (a - ux + p, b - uz + q))], m)
        u += w + ai
def cap_col(h, r, a):
    """Capitel corintio: campana, dos coronas de hojas que se doblan, volutas en las esquinas y el ábaco."""
    C = lambda t, q, z: (q * cos(t), q * sin(t), z); M = 'capitel_a'; R = [(1., 0), (1., .2), (1.05, .45), (1.18, .68), (1.36, .86)]; h.malla([[C(2 * pi * i / 12, r * q, z * a) for i in range(13)] for q, z in R], M)
    for z0, z1, d, k in ((.03, .4, 0, 1.), (.3, .68, .5, 1.06)):
        def hoja(): h.malla([[(x * an * r / .42, -(r * k + (sale - .03 * abs(x)) * r / .42), (z0 + (z1 - z0) * u) * a) for x in (-1, 0, 1)] for u, sale, an in ((0, .02, .17), (.55, .07, .19), (.9, .14, .15), (1., .25, .1), (.86, .3, .05))], M)
        for i in range(8):
            with h.en(0, 0, 0, 45 * (i + d)): hoja()
    for i in range(4):
        with h.en(0, 0, 0, 90 * i + 45): h.prisma([(-.12 * r, -r * 1.2), (-.12 * r, -r * 1.72), (.12 * r, -r * 1.72), (.12 * r, -r * 1.2)], a * .7, a * .87, M, base=M)
    c = [p for i in range(4) for p in (lambda s, k: [(k * cos(s - .12) * 1.9, k * sin(s - .12) * 1.9), (k * cos(s + .12) * 1.9, k * sin(s + .12) * 1.9), (k * cos(s + pi / 4) * 1.32, k * sin(s + pi / 4) * 1.32)])(pi / 4 + pi / 2 * i, r)]; h.prisma(c, a * .87, a, M, base=M)

# ---- los arcos ----
OND = lambda x: 14.835 + .135 * cos(2 * pi * (x - 1.95) / 1.355) + .2 * min(1, max(0, (x - 8.1) / .35)) ** 2   # la orilla ondulada de arriba del azulejo
FUERA = [(9.18, 11.93), (9.18, 13.35), (9.09, 13.48), (8.89, 13.71), (8.73, 13.95), (8.5, 14.13), (8.45, 14.31), (8.45, OND(8.45))]; ONDA = [(x, OND(x)) for x in np.linspace(8.32, 1.5, 58)]
DENTRO = [(1.35, 14.7), (1.25, 14.57), (1.26, 14.46)] + suave([(1.37, 14.23), (1.4, 14.07), (1.54, 13.83), (1.6, 13.55), (1.57, 13.29), (1.45, 13.02), (1.33, 12.78), (1.3, 12.54), (1.3, 12.155)], 2)
A0, A1 = acos((10 - XA) / 5.47), acos((1.3 - XA) / 5.47)
def arcada(h):   # la mitad derecha del paño de los arcos, de la calle a los balcones
    L = [(9.18, 11.93), (10, ZA + 5.47 * sin(A0))]; h.plano([(x, 0, z) for x, z in [(10, 15.4), (0, 15.4), (0, 14.68)] + (FUERA + ONDA + DENTRO[:1])[::-1] + L[1:]], 'muro_a')
    T = FUERA + ONDA + DENTRO; ar = arco(XA, ZA, 5.43, A1, acos((9.18 - XA) / 5.43), 20); h.plano([(x, .03, z) for x, z in ar + T[1:-1]], 'amarillo_a')
    mol(h, T, [(0, -.03), (0, .03), (.03, .055), (.085, .05), (.125, .025), (.14, .045), (.18, .04), (.2, 0)])
    fin = [(.28, 8.54), (.2, 8.66), (.1, 8.73), (0, 8.75)]; h.plano([(x, -.05, z) for x, z in [(.31, .9), (.47, .9)] + arco(XA, ZA, 4.66, pi, 0, 32) + [(9.79, .9), (10, .9)] + arco(XA, ZA, 5.47, A0, A1, 24) + DENTRO[:-1][::-1] + [(1.35, 14.72), (0, 14.72)] + fin[::-1] + [(.31, 8.4)]], 'muro_a')
    ar = arco(XA, ZA, 5.47, A1, A0, 24); h._faja([(x, -.05, z) for x, z in ar], [(x, .03, z) for x, z in ar], 'muro_a'); hundido(h, [(0, .9), (.31, .9), (.31, 8.4)] + fin, -.05, .0, 'muro_a', 'muro_a')
    with h.fino(1.2): mol(h, [(XA + RA, .9)] + arco(XA, ZA, RA, 0, pi, 32) + [(XA - RA, .9)], [(0, -.2), (0, -.01), (.012, .02), (.04, .035), (.068, .02), (.078, -.01), (.09, .015), (.112, .025), (.132, .01), (.14, -.02), (.41, -.02), (.41, .05)])
def casillas(a0, a1, n, r, m, medio=False):   # la retícula de los casetones: dónde va cada línea y en qué escalón
    w = (a1 - a0) / n; L = []
    for i in range(n): b = a0 + w * i; L += [(b, 0), (b + r, 0), (b + r, 1), (b + r + m, 1), (b + r + m, 2)] + [(b + w / 2, 2)] * medio + [(b + w - r - m, 2), (b + w - r - m, 1), (b + w - r, 1), (b + w - r, 0)]
    return L + [(a1, 0)]
MEDALLA = [(0, -1.2), (.15, -1.12), (.2, -.95), (.36, -.88), (.4, -.68), (.52, -.55), (.52, -.25), (.62, -.1)]; MEDALLA = MEDALLA + [(x, -z) for x, z in MEDALLA[::-1]]; MEDALLA = MEDALLA + [(-x, z) for x, z in MEDALLA[::-1][1:-1]]
def bovedas(h):
    D = (0, .1, .18)
    for q in (-1, 1):
        c = q * XA; Y = casillas(.2, 6., 5, .1, .13)[::-1]; T = casillas(0, pi, 10, .1 / RA, .13 / RA, True); G = [[(c + (RA + D[min(a, b)]) * cos(t), y, ZA + (RA + D[min(a, b)]) * sin(t)) for y, b in Y] for t, a in T]; h.malla(G, 'muro_a', suave=False)
        for s in (-1, 1):   # las jambas: tablero hundido con su medallón de azulejo
            with h.en(c + s * RA, EJE, 0, -90 * s):
                C = rect(-2.4, 1.5, 2.4, 7.95); h.plano([(x, 0, z) for x, z in rect(-2.9, .9, 2.9, ZA)], 'muro_a', [[(x, 0, z) for x, z in C]]); hundido(h, C, 0, .07, 'muro_a', 'muro_a'); m = [(x, 4.6 + z) for x, z in MEDALLA]; h.plano([(x, .03, z) for x, z in m], 'amarillo_a'); mol(h, m, [(0, -.03), (0, .06), (.04, .09), (.09, .07), (.12, .03), (.12, -.07)], cerrada=True, y=0)
                h.barrido([(-2.9, 0), (2.9, 0)], [(0, 8.0), (.04, 8.02), (.04, 8.12), (0, 8.15)], 'moldura_a', cerrado=False)
def plintos(h):   # la mitad derecha, con sus dos caras de fondo
    p = [(0, .9), (.1, .9), (.1, -.2)][::-1]; p = [(.11, 0), (.11, .86), (.08, .95), (0, 1.06)]
    for c in ([(0, -.05), (.88, -.05), (.88, EJE)], [(9.38, EJE), (9.38, -.05), (10, -.05), (10, B), (10.37, B), (10.37, F), (11.72, F), (11.72, B), (11.87, B), (11.87, P), (CX - 1.6, P)], [(CX + 1.6, P), (15.53, P), (15.53, B), (15.69, B), (15.69, F), (17.25, F), (17.25, 1.14), (17.14, 1.14), (17.14, 1.3), (17.03, 1.3), (17.03, 2.2)]): h.barrido(c, p, 'plinto_a', cerrado=False)

# ---- las torres, hasta la terraza ----
HOOD = lambda x: 7.66 - (2.1 - sqrt(2.1 ** 2 - min(1.69, abs(x)) ** 2))   # el lomo del nicho
def nicho(h):   # con el eje en x 0 y el entrepaño en y P
    an, al, yy, bj = (1.69, 1.555, 1.42, 1.285), (12.35, 12.04, 11.86, 11.68), (P, -.03, .04, .11, .18), lambda x: HOOD(x) - .14; X = np.linspace(-1.69, 1.69, 23); h._faja([(x, P, HOOD(x) - .06) for x in X], [(x, .18, HOOD(x) + .08) for x in X], 'muro_a')
    for i in range(4):
        a, t = an[i], al[i]; c = [(a, bj(a)), (a, t), (-a, t), (-a, bj(a))]; h._faja([(x, yy[i], z) for x, z in c], [(x, yy[i + 1], z) for x, z in c], 'muro_a')
        if i < 3: b, u = an[i + 1], al[i + 1]; h.plano([(x, yy[i + 1], z) for x, z in [(-a, bj(a)), (-b, bj(b)), (-b, u), (b, u), (b, bj(b)), (a, bj(a)), (a, t), (-a, t)]], 'muro_a')
    c = [(x, HOOD(x) + .08) for x in np.linspace(-1.285, 1.285, 17)] + [(1.285, 11.68), (-1.285, 11.68)]
    with h.fino(1.9): h.plano([(x, .18, z) for x, z in c], 'talavera_a')
    mol(h, c, [(-.2, .012), (0, .012)], 'azul_a', cerrada=True, y=.18)
    X = np.linspace(1.69, -1.69, 23); h.plano([(x, P, z) for x, z in [(-1.69, .1), (-1.6, .1)] + arco(0, 5.32, 1.6, pi, 0, 24) + [(1.6, .1), (1.69, .1)] + [(x, HOOD(x) - .06) for x in X]], 'muro_a')
    mol(h, [(1.18, 0)] + arco(0, 5.32, 1.18, 0, pi, 20) + [(-1.18, 0)], [(0, -.12), (0, .03), (.04, .07), (.33, .07), (.36, .1), (.41, .1), (.45, .06), (.46, 0)], 'rosa_a', y=P)
    with h.fino(1.4): mol(h, [(1.01, .3)] + arco(0, 5.32, 1.01, 0, pi, 20) + [(-1.01, .3)], [(0, 0), (.17, 0)], 'rombos_a', y=.02)
    c = lambda t, r=1.01, f=.85: (-r * cos(t), .02 + f * sin(t)); T = [pi * i / 18 for i in range(19)]; h.malla([[(*c(t), z) for t in T] for z in (.3, 1.7, 3.5, 5.32)] + [[(*c(t, 1.01 * cos(f), .85 * cos(f)), 5.32 + 1.01 * sin(f)) for t in T] for f in [pi / 2 * i / 7 for i in range(1, 8)]], 'naranja_a', m=lambda i, j, p: (.85 * T[j], p[2])); h.tapa([(1.18, P - .1), (1.18, .02)] + [c(t) for t in T[::-1]] + [(-1.18, .02), (-1.18, P - .1)], .3, 'rosa_a')
    h.caja(-.35, .74, 1.75, .35, .92, 4.8, 'banda_a'); h.moldura([(-.35, .74, 1.75), (.35, .74, 1.75), (.35, .74, 4.8), (-.35, .74, 4.8)], (0, -1, 0), [(-.05, .012), (0, .012), (0, -.1)], 'gris_a', cerrada=True)
    c = [(.13, .8), (.18, .72), (.33, .71), (.38, .58), (.5, .51), (.6, .35), (.68, .14), (.6, .04), (.5, .15), (.36, .16), (.27, 0)]; c = [(x, 4.9 + z) for x, z in c + [(-x, z) for x, z in c[::-1]]]; placa(h, c[::-1], .62, .95, 'gris_a')   # la concha de cantera, con sus gajos y el labio del chorro
    for t, r in ((14, .56), (40, .5), (66, .58), (90, .66), (114, .58), (140, .5), (166, .56)): t = radians(t); h.tubo([(.1 * cos(t), .5, 5.02 + .06 * sin(t)), (.6 * r * cos(t), .55, 5.02 + .6 * r * sin(t)), (r * cos(t), .62, 5.02 + r * sin(t))], [.03, .055, .06], 'gris_a', 6)
    h.bulto(0, .52, 4.96, .27, .16, .1, 'gris_a', 10, 5)
    h.torno([(0, .72), (.1, .74), (.15, .82), (.1, .92), (.16, 1.), (.32, 1.16), (.64, 1.36), (.9, 1.47), (.98, 1.5), (.98, 1.6), (.86, 1.6), (.6, 1.52), (0, 1.48)], 'gris_a', 0, .55, n=24)
    h.torno([(1.45, 0), (1.45, .26), (1.53, .3), (1.57, .37), (1.53, .44), (1.3, .44), (1.28, .1)], 'rosa_a', 0, -.12, n=20, a=(180, 360)); h.tapa([(1.29 * cos(t), -.12 + 1.29 * sin(t)) for t in [pi + pi * i / 16 for i in range(17)]], .34, 'agua_a')
def farol(h):   # el de fierro que cuelga frente al tablero azul
    M = 'reja_a'; y = -.95; h.tubo([(0, .18, 11.0), (0, y, 10.92)], .035, M, 5); h.tubo([(0, .18, 9.95), (0, -.14, 10.05), (0, -.52, 10.5), (0, y + .05, 10.9)], .03, M, 5); h.tubo([(0, .16, 9.85), (0, .16, 11.2)], .03, M, 5); h.tubo([(0, y, 10.92), (0, y, 10.1)], .022, M, 4)
    h.torno([(.26, 8.94), (.41, 9.72)], 'farol_a', 0, y, n=4, suave=False, g=45); h.torno([(0, 8.78), (.05, 8.82), (.1, 8.86), (.29, 8.9), (.29, 8.95), (0, 8.95)], M, 0, y, n=4, suave=False, g=45); h.torno([(.43, 9.71), (.46, 9.76), (.21, 9.92), (.06, 10.), (.06, 10.08), (.09, 10.12), (0, 10.18)], M, 0, y, n=4, suave=False, g=45)
    for i in range(4):
        a = radians(45 + 90 * i); h.tubo([(.27 * cos(a), y + .27 * sin(a), 8.94), (.425 * cos(a), y + .425 * sin(a), 9.72)], .02, M, 4); h.tubo([(.26 * cos(a), y + .26 * sin(a), 9.86), (.45 * cos(a), y + .45 * sin(a), 9.98), (.37 * cos(a), y + .37 * sin(a), 10.24), (.18 * cos(a), y + .18 * sin(a), 10.3), (.05 * cos(a), y + .05 * sin(a), 10.5)], .016, M, 4)
def pilastron(h, x0, x1, y=F):   # la cara de una pilastra: una raya hundida dibuja su tablero de esquinas mordidas
    q = (x0 + .26, 1.33, x1 - .26, 12.08, .15); c, d = muesca(*q), muesca(*q, d=.05); p = lambda c, y: [(x, y, z) for x, z in c]; r = lambda c, y: p(c + c[:1], y); h.plano(p(rect(x0, .9, x1, 12.4), y), 'muro_a', [p(c, y)]); h.malla([r(c, y), r(c, y + .05), r(d, y + .05), r(d, y)], 'muro_a', suave=False); h.plano(p(d, y), 'muro_a')
ENT = [(0, 12.3), (0, 12.48), (.03, 12.49), (.03, 12.68), (.06, 12.69), (.06, 12.83), (.1, 12.87), (.17, 12.94), (.17, 13.), (.02, 13.04), (.02, 13.72), (.07, 13.76), (.1, 13.84), (.2, 13.89), (.2, 13.95), (.3, 13.98), (.36, 14.05), (.86, 14.05), (.86, 14.2), (.9, 14.22), (.93, 14.3), (1.02, 14.38), (1.04, 14.45), (0, 14.55)]
def torre(h):   # la mitad derecha hasta el eje: pilastras, entrepaño, nicho y entablamento
    pilastron(h, 10.37, 11.72); pilastron(h, 15.69, 17.25); z = (.9, 12.4)
    for c in ([(10, .02), (10, B), (10.37, B), (10.37, F)], [(11.72, F), (11.72, B), (11.87, B), (11.87, P), (CX - 1.69, P)], [(CX + 1.69, P), (15.53, P), (15.53, B), (15.69, B), (15.69, F)], [(17.25, 1.14), (17.14, 1.14), (17.14, 1.3), (17.03, 1.3), (17.03, 1.45)]): tira(h, c, *z)
    with h.en(17.25, .405, 0, 90): pilastron(h, -.735, .735, 0)
    with h.en(CX): nicho(h); farol(h)
    with h.fino(1.15): h.barrido([(10, .02), (10, F), (11.72, F), (11.72, B), (11.87, B), (11.87, P), (15.53, P), (15.53, B), (15.69, B), (15.69, F), (17.25, F), (17.25, 1.14), (17.14, 1.14), (17.14, 1.3), (17.03, 1.3), (17.03, EJE)], ENT, 'moldura_a', cerrado=False, tapas=False)
def balaustres(h):   # la orilla de la terraza, media vuelta
    y, M = -.2, 'moldura_a'; ca = [(11.7, y), (17.1, y), (17.1, EJE)]; h.barrido(ca, [(0, 14.45), (0, 14.88), (.04, 14.92), (.04, 14.98), (-.36, 14.98), (-.36, 14.45)], M, cerrado=False); h.barrido(ca, [(-.32, 15.97), (0, 15.97), (.05, 16.03), (.07, 16.1), (.07, 16.2), (.02, 16.28), (-.34, 16.28), (-.39, 16.2), (-.39, 16.1), (-.32, 15.97)], M, cerrado=False)
    for a in (rect(11.7, y, 12.21, y + .32), rect(14.84, y, 15.7, y + .32), rect(16.78, 1.2, 17.1, 1.72)): h.prisma(a, 14.95, 16., 'muro_a')
    h.repite(lambda: h.torno([(.1, 0), (.1, .07), (.055, .1), (.05, .16), (.105, .3), (.115, .4), (.07, .58), (.045, .74), (.075, .8), (.05, .85), (.095, .92), (.095, 1.)], M, n=8), [(12.34 + 2.37 * i / 9, y + .16, 14.97) for i in range(10)]); h.repite(lambda: h.torno([(.1, 0), (.1, .07), (.055, .1), (.05, .16), (.105, .3), (.115, .4), (.07, .58), (.045, .74), (.075, .8), (.05, .85), (.095, .92), (.095, 1.)], M, n=8), [(16.94, 1.86 + .264 * i, 14.97) for i in range(5)])
    K = [(15.66, .1), (15.66, -.36), (17.28, -.36), (17.28, 1.26), (16.8, 1.26), (16.8, .1)]; Q = rect(15.66, -.36, 17.28, 1.26); h.barrido(Q, [(.05, 14.45), (.05, 14.98), (0, 15.02), (0, 15.98), (.05, 16.03), (.08, 16.12), (.08, 16.22), (0, 16.3), (-.1, 16.35), (-.1, 16.8), (-.06, 16.83), (-.06, 16.93), (-.2, 16.97)], M); h.tapa(rect(15.86, -.16, 17.08, 1.06), 16.97, 'coronas_a')
    n = 40; h.malla([[(16.47 + r * (1 + g * abs(cos(10 * t))) * cos(t), .45 + r * (1 + g * abs(cos(10 * t))) * sin(t), z) for t in [2 * pi * i / n for i in range(n + 1)]] for r, z, g in ((.5, 16.96, 0), (.56, 17.05, .05), (.52, 17.2, .07), (.38, 17.33, .07), (.2, 17.4, .04), (.02, 17.43, 0))], 'coronas_a')

# ---- la galería ----
CORN = [(0, 19.5), (0, 19.72), (.04, 19.73), (.04, 19.94), (.09, 19.98), (.17, 20.08), (.17, 20.15), (.02, 20.19), (.02, 20.84), (.07, 20.87), (.09, 20.93), (.18, 20.97), (.18, 21.02), (.28, 21.05), (.32, 21.1), (.78, 21.1), (.78, 21.22), (.82, 21.24), (.85, 21.31), (.92, 21.36), (.94, 21.42), (0, 21.5)]
COLG = [(0, 15.19), (.065, 15.203), (.12, 15.245), (.15, 15.31), (.16, 15.4), (.185, 15.46), (.2, 15.53), (.245, 15.575), (.3, 15.58), (.345, 15.55), (.36, 15.48), (.38, 15.42), (.425, 15.385), (.485, 15.38), (.54, 15.41), (.56, 15.47), (.575, 15.54), (.62, 15.58), (.67, 15.575), (.71, 15.53), (.72, 15.47), (.91, 15.47), (.91, 15.8)]   # el colgante de cada ventana: lóbulo hondo al centro, uno chico a cada lado y la punta cuadrada
def ventana(h):   # lo que rodea a cada una; el eje en x 0
    M = 'moldura_a'; ar = arco(0, 17.83, .735, 0, pi, 14); mol(h, ar, [(0, -.05), (0, .06), (.05, .09), (.2, .09), (.22, .06), (.3, .08), (.35, .12), (.385, .12), (.385, 0)])
    for q in (-1, 1):
        a, b = sorted((q * .76, q * 1.06)); h.barrido([(a, .02), (a, -.05), (a + .06, -.05), (a + .06, -.09), (b - .06, -.09), (b - .06, -.05), (b, -.05), (b, .02)], [(0, 16.02), (0, 17.72)], M, cerrado=False, tapas=False); h.barrido([(a, .02), (a, -.08), (b, -.08), (b, .02)], [(0, 17.68), (.02, 17.74), (.02, 17.79), (.06, 17.84), (.06, 17.92), (0, 17.95)], M, cerrado=False)
    h.barrido([(-.89, .02), (-.89, -.12), (.89, -.12), (.89, .02)], [(-.03, 15.71), (.02, 15.73), (.04, 15.79), (.13, 15.86), (.24, 15.9), (.26, 15.95), (.31, 15.95), (.31, 16.06), (-.14, 16.07)], M, cerrado=False); c = [(-x, z) for x, z in COLG[1:]][::-1] + COLG; placa(h, c, -.085, 0, 'muro_a'); h.caja(-.24, -.3, 16.07, .24, -.16, 16.17, 'coronas_a')
    R = 'reja_a'; y = .13   # la herrería
    for x in (-.3675, 0, .3675): h.caja(x - .015, y + .03, 16.14, x + .015, y + .05, 17.83, R)
    for z in (16.56, 16.98, 17.4, 17.83): h.caja(-.735, y + .03, z - .014, .735, y + .042, z + .014, R)
    for t in range(1, 6): t = pi * t / 6; h.tubo([(.24 * cos(t), y + .04, 17.83 + .24 * sin(t)), (.735 * cos(t), y + .04, 17.83 + .735 * sin(t))], .013, R, 4, tapas=False)
    mol(h, arco(0, 17.83, .24, 0, pi, 8), [(-.018, 0), (.018, 0)], R, y=y); mol(h, arco(0, 17.83, .69, 0, pi, 14), [(0, 0), (.05, 0)], R, y=y)
def salomonica(h):   # con el eje en el origen: dos hilos que suben de izquierda a derecha
    n = 28; Z = np.linspace(15.62, 19.0, 61); G = [[((.19 + .055 * abs(cos(t - pi * z / .345)) ** .75) * cos(t), (.19 + .055 * abs(cos(t - pi * z / .345)) ** .75) * sin(t), z) for t in [2 * pi * i / n for i in range(n + 1)]] for z in Z]; h.malla(G, 'moldura_a')
    h.torno([(.3, 15.46), (.3, 15.52), (.27, 15.57), (.24, 15.6), (.21, 15.64)], 'moldura_a', n=20); h.torno([(.21, 18.98), (.21, 19.04), (.25, 19.06), (.25, 19.1), (.21, 19.12)], 'moldura_a', n=20)
    with h.en(0, 0, 19.08): cap_col(h, .225, .45)
def esquina(h):   # la derecha: pedestal, columnas gemelas, lo de atrás
    M = 'moldura_a'; tira(h, [(9.64, .02), (9.64, -.06), (11.7, -.06), (11.7, .06), (11.87, .06), (11.87, 1.4), (11.7, 1.4), (11.7, 1.6)], 14.4, 19.6); C = [(10.04, 0), (10.04, -.74), (11.64, -.74), (11.64, .05)]; h.barrido(C, [(.07, 14.45), (.07, 14.62), (.02, 14.7), (0, 14.7), (0, 15.2), (.03, 15.24), (.07, 15.31), (.1, 15.38), (.1, 15.46), (0, 15.47)], M, cerrado=False); h.tapa([(10.04, -.74), (11.64, -.74), (11.64, .05), (10.04, .05)], 15.47, M)
    h.repite(lambda: salomonica(h), [(10.46, -.43, 0), (11.22, -.43, 0)])
def remates(h):   # entablamento de arriba, pretil, dado de la esquina y su voluta: la mitad derecha
    with h.fino(1.15): h.barrido([(0, -.05), (9.93, -.05), (9.93, -.55), (11.6, -.55), (11.6, .06), (11.87, .06), (11.87, 1.4), (11.7, 1.4), (11.7, EJE)], CORN, 'moldura_a', cerrado=False, tapas=False)
    h.tapa([(9.93, -.55), (11.6, -.55), (11.6, .05), (9.93, .05)], 19.5, 'moldura_a', abajo=True); p = [(0, 21.4), (0, 22.2), (.05, 22.24), (.08, 22.3), (.08, 22.4), (0, 22.47), (-.32, 22.47), (-.32, 21.4)]
    h.barrido([(0, -.02), (9.72, -.02)], p, 'coronas_a', cerrado=False); h.barrido([(11.62, 1.3), (11.62, EJE)], p, 'coronas_a', cerrado=False)
    K = [(9.72, -.42), (11.46, -.42), (11.46, -.14), (11.76, -.14), (11.76, 1.35), (9.72, 1.35)]; h.barrido(K, [(0, 21.4), (0, 22.6), (.05, 22.64), (.05, 22.74), (.14, 22.84), (.14, 22.95), (.07, 22.99), (.07, 23.1), (0, 23.15)], 'coronas_a'); h.tapa(K, 23.15, 'coronas_a')
    c = arco(9.36, 22.72, .3, 0, pi * 1.32, 16) + [(9.1, 22.46), (9.72, 22.46), (9.72, 22.72)]; h.losa(c, -.3, .2, 'coronas_a'); t = np.linspace(0, 4 * pi, 30); mol(h, [(9.36 + (.23 - .017 * a) * cos(a), 22.72 + (.23 - .017 * a) * sin(a)) for a in t], [(-.02, 0), (-.015, .04), (.015, .04), (.02, 0)], 'coronas_a', y=-.3)

# ---- el escudo: piezas puestas sobre la foto (444 puntos por metro; el centro en u 800) ----
_E = lambda q, L: [(q * x, z) for x, z in (L if q > 0 else L[::-1])]
LADO = [[(-.55, 14.39), (-.55, 14.3)], suave([(-.61, 14.17), (-.71, 14.06), (-.84, 14.02)]), suave([(-.84, 13.81), (-.97, 13.65), (-1.04, 13.42), (-1.03, 13.24), (-.96, 13.08), (-.82, 12.95)]), suave([(-.82, 12.72), (-.68, 12.65), (-.57, 12.5), (-.53, 12.38)])]
ORILLA = suave([(.45, 14.4), (.37, 14.53), (.22, 14.66), (0, 14.71), (-.22, 14.66), (-.37, 14.53), (-.45, 14.4)]) + [p for L in LADO for p in L] + suave([(-.37, 12.38), (-.31, 12.22), (-.17, 12.08), (0, 12.03), (.17, 12.08), (.31, 12.22), (.37, 12.38)]) + [p for L in LADO[::-1] for p in _E(-1, L)]
def armas(h):
    """El escudo de la ciudad: árbol, dos leones y siete cruces en su campo; arriba el yelmo con su banderola, y a los lados los lambrequines."""
    M = 'moldura_a'; X, Z = lambda u: (u - 800) / 444, lambda v: 14.83 + (15 - v) / 444; c = lambda L: [(X(u), Z(v)) for u, v in L[::-1]]
    def T(L, r, y=-.11, q=1, eje=797, k=2, n=5): R = suave([(u, v, w) for (u, v), w in zip(L, r)], k); h.tubo([(X(eje + q * (u - eje)), y, Z(v)) for u, v, w in R], [max(w, 2) / 444 for u, v, w in R], M, n)
    E = c([(612, 548), (984, 548), (988, 885), (960, 935), (890, 966), (838, 975), (810, 1012), (780, 975), (730, 966), (655, 935), (614, 885)]); I = c([(670, 614), (925, 614), (927, 868), (905, 905), (850, 910), (806, 926), (762, 912), (700, 905), (672, 868)])
    placa(h, E, -.16, -.05, M); mol(h, E, [(-.05, 0), (-.045, .035), (-.01, .05), (.018, .035), (.024, 0), (.024, -.1)], M, True, -.16); mol(h, I, [(-.024, 0), (-.016, .035), (.016, .035), (.024, 0)], M, True, -.16)
    for u, v in ((643, 583), (945, 577), (648, 743), (950, 738), (662, 905), (943, 903), (806, 950)): x, z = X(u), Z(v); h.caja(x - .038, -.182, z - .012, x + .038, -.16, z + .012, M); h.caja(x - .012, -.182, z - .038, x + .012, -.16, z + .038, M)
    for u, v, r in ((800, 652, 46), (766, 668, 32), (835, 666, 32), (800, 628, 32), (778, 640, 28), (824, 640, 28)): h.bulto(X(u), -.165, Z(v), r / 444, .06, r / 444, M, 8, 5)
    T([(800, 695), (800, 785), (802, 885)], [9, 7, 13], -.175)
    for q in (1, -1):
        t = lambda L, r, y=-.175: T(L, r, y, q, 801); t([(714, 838), (735, 806), (764, 782)], [13, 15, 17]); h.bulto(X(801 + q * -28), -.18, Z(766), .045, .045, .045, M, 7, 4); t([(756, 788), (794, 776)], [7, 5]); t([(748, 800), (786, 804)], [7, 5]); t([(718, 834), (732, 852), (718, 870)], [10, 7, 6]); t([(704, 836), (724, 860), (742, 866)], [9, 6, 6]); t([(712, 828), (696, 794), (708, 762), (722, 758)], [4, 4, 6, 3])
        t = lambda L, r, y=-.12: T(L, r, y, q)   # lambrequines
        t([(705, 525), (672, 450), (652, 398), (612, 384)], [18, 15, 13, 8]); t([(682, 505), (652, 425), (682, 355), (716, 366)], [15, 13, 13, 6], -.14); t([(692, 520), (632, 480), (588, 455)], [14, 13, 7]); t([(692, 532), (620, 505), (560, 518), (552, 492)], [14, 13, 11, 6]); t([(724, 526), (686, 486), (700, 452), (730, 468), (712, 488)], [15, 13, 11, 10, 7], -.16)
        t([(605, 545), (572, 540), (556, 566), (586, 572)], [13, 13, 11, 9]); t([(574, 590), (556, 640), (588, 700), (604, 765)], [10, 15, 15, 8]); t([(500, 672), (540, 690), (572, 660), (562, 604)], [11, 15, 13, 7]); t([(560, 762), (600, 742), (604, 690)], [10, 14, 8]); t([(580, 780), (588, 812), (608, 824)], [7, 13, 10]); [h.bulto(X(797 + q * a), -.12, Z(v), .045, .05, .045, M, 7, 4) for a, v in ((-198, 400), (-307, 646), (-245, 734))]; h.bulto(X(797 - q * 66), -.19, Z(412), .035, .04, .04, M, 7, 4)
    h.bulto(X(787), -.16, Z(385), .125, .11, .15, M, 12, 7); h.bulto(X(793), -.18, Z(452), .09, .1, .11, M, 10, 5); h.bulto(X(785), -.16, Z(314), .055, .06, .05, M, 8, 4); [h.caja(X(u) - .006, -.285, Z(420), X(u) + .006, -.2, Z(378), M) for u in (752, 770, 788, 806, 824)]
    placa(h, c([(724, 532), (752, 514), (800, 504), (850, 514), (870, 540), (840, 558), (828, 582), (796, 606), (764, 586), (746, 560)]), -.24, -.05, M); T([(783, 165), (783, 300)], [6, 7], -.13); T([(790, 185), (806, 218), (846, 236), (850, 262), (815, 284), (760, 290), (728, 318), (738, 352)], [9, 16, 15, 16, 18, 17, 15, 5], -.12)
    T([(806, 1105), (826, 1096), (838, 1118), (818, 1140), (784, 1132), (776, 1100), (800, 1072), (838, 1080), (856, 1116), (838, 1152)], [12, 10, 10, 10, 11, 11, 10, 10, 9, 5], -.1); T([(742, 1052), (762, 1115), (792, 1156)], [16, 15, 6], -.09); T([(900, 1056), (884, 1122), (840, 1160)], [16, 15, 6], -.09); T([(822, 1022), (858, 1060), (862, 1104)], [6, 16, 6], -.1); T([(772, 1040), (770, 1080), (790, 1100)], [12, 13, 5], -.1)
def escudo(h):
    p = [(-.23, 0), (-.225, .07), (-.17, .08), (-.165, .15), (-.115, .16), (-.105, .23), (-.05, .265), (0, .285), (.04, .27), (.065, .23), (.07, .15), (.115, .14), (.145, .09), (.155, 0)]
    with h.fino(1.3): mol(h, ORILLA, p, cerrada=True, y=-.05)
    with h.fino(1.8): armas(h)
def letreros(h, q):
    W = ['GUADALAJARA', 'CAPITAL·DEL·REINO', 'DE·LA', 'NUEVA·GALICIA', 'FUNDADA·EN', 'ESTE·LUGAR', 'EL·DIA·14', 'DE', 'FEBRERO', 'DE', '1542·'], ['ESCUDO·DE·ARMAS', 'CONCEDIDO·A·LA', 'CIUDAD·POR·EL', 'EMPERADOR', 'CARLOS·V', 'EL·DIA·8·DE', 'NOVBRE.', 'DE', '1539·']
    with h.fino(1.6):
        for i, t in enumerate(W[q]): linea(h, t, 0, 11.44 - .236 * i, .155, -.056, 'letra_a', gordo=.125)
        if q: linea(h, 'UNA·ESTANCIA·AGRADABLE·ES·GARANTIA·DE·REGRESO', 0, 20.32, .44, -.078, 'letra_a', 15.34)
        else: linea(h, 'GUADALAJARA·HOSPITALARIA', .04, 20.32, .46, -.078, 'letra_a', 9.92)
        if q:   # la placa de 1940
            h.caja(-.31, -.03, 2.1, .31, .01, 2.6, 'placa_a'); [linea(h, t, 0, 2.52 - .058 * i, .034, -.034, 'oro_a', .54, gordo=.2) for i, t in enumerate(('SIENDO GOBERNADOR', 'CONSTITUCIONAL', 'DEL ESTADO EL C.', 'LIC. SILVANO BARBA', 'GONZALEZ', 'SE CONSTRUYO ESTE', 'MONUMENTO 1940'))]
def cara(h, q):
    for s in (False, True):
        with h.en(espejo=s): arcada(h); plintos(h); torre(h); balaustres(h); esquina(h); remates(h)
    X = [2.65 * i for i in range(-3, 4)]; h.muro((-9.7, 0), (9.7, 0), 15.4, 19.6, 'muro_a', [dict(tipo='arco', u=9.7 + x, z=16.14, w=1.47, h=2.425, n=14, prof=.22, fondo='vidrio_a') for x in X]); h.repite(lambda: ventana(h), [(x, 0, 0) for x in X]); escudo(h); letreros(h, q)
    for s in (-1, 1):   # el seto de cada nicho
        c = [(s * CX + 3.4 * cos(t), -.6 + 2.9 * sin(t)) for t in [pi + pi * i / 14 for i in range(15)]]; d = [(s * CX + 2.6 * cos(t), -.6 + 2.1 * sin(t)) for t in [pi + pi * i / 14 for i in range(15)]]; h.prisma(c + d[::-1], 0, .62, 'seto_a')

# ---- las puntas y arriba ----
def puntas(h):
    for s in (-1, 1):
        with h.en(s * 17.03, EJE, 0, 90 * s):
            h.muro((-1.85, 0), (1.85, 0), 0, 12.4, 'muro_a', [dict(tipo='rect', u=1.85, z=.16, w=1.15, h=3.3, prof=.25, fondo='puerta_a', jamba='rosa_a'), dict(tipo='arco', u=1.85, z=7.8, w=.5, h=3.2, prof=.4, fondo='hueco_a')])
            mol(h, [(.575, .16), (.575, 3.46), (-.575, 3.46), (-.575, .16)], [(0, 0), (0, .08), (.24, .08), (.26, .04), (.26, 0)], 'rosa_a'); h.barrido([(-1.0, .02), (-1.0, -.1), (1.0, -.1), (1.0, .02)], [(0, 3.72), (0, 4.4), (.06, 4.45), (.1, 4.55), (.2, 4.62), (.2, 4.74), (0, 4.82)], 'rosa_a', cerrado=False)
            c = [(.25, 7.8), (.25, 10.75)] + arco(0, 10.75, .25, 0, pi, 8)[1:-1] + [(-.25, 10.75), (-.25, 7.8)]; mol(h, c, [(0, 0), (0, .06), (.05, .09), (.2, .09), (.22, .05), (.34, .05), (.36, 0)], cerrada=True); placa(h, muesca(-.75, 7.25, .75, 7.62, .1), -.08, 0, 'moldura_a')
        with h.en(s * 11.7, EJE, 0, 90 * s):
            h.muro((-1.75, 0), (1.75, 0), 14.4, 19.6, 'muro_a', [dict(tipo='arco', u=1.75, z=14.62, w=1.3, h=3.4, n=12, prof=.3, fondo='hueco_a')]); mol(h, [(.65, 14.62)] + arco(0, 17.37, .65, 0, pi, 12) + [(-.65, 14.62)], [(0, 0), (0, .07), (.2, .07), (.24, .03), (.26, 0)])
def azoteas(h):
    h.tapa(rect(-11.7, -.05, 11.7, 6.25), 21.47, 'azotea_a'); [h.tapa(rect(*sorted((s * 9.7, s * 17.0))[:1], 0, sorted((s * 9.7, s * 17.))[1], 6.2), 14.53, 'azotea_a') for s in (-1, 1)]; h.torno([(.16, 21.4), (.16, 21.9), (.07, 22.), (.045, 29.5), (.1, 29.55), (0, 29.7)], 'reja_a', 0, EJE, n=8)
def suelo(s): s.tapa(rect(-400, -400, 400, 400), 0, 'calle')
def modela(h):
    with h.en(0, 0, 0, GIRO), h.en(0, -ESC * EJE, 0, 0, ESC):
        for q in (0, 1):
            with h.en(0, 2 * EJE * q, 0, 180 * q): cara(h, q)
        bovedas(h); puntas(h); azoteas(h)
def lejos(h):
    m = 'v'
    with h.en(0, 0, 0, GIRO), h.en(0, -ESC * EJE, 0, 0, ESC):
        for s in (-1, 1):
            a, b = sorted((s * 9.38, s * 17.2)); h.caja(a, -.3, 0, b, 6.5, 13.9, m); a, b = sorted((s * 9., s * 18.2)); h.caja(a, -1.3, 13.9, b, 7.5, 14.5, m, base=m); a, b = sorted((s * 11.7, s * 17.2)); h.caja(a, -.2, 14.5, b, 6.4, 16.2, m)
        h.caja(-.88, -.05, 0, .88, 6.25, ZA, m, tapa=False)
        c = [(-9.38, ZA)] + arco(-XA, ZA, RA, pi, 0, 8)[1:] + arco(XA, ZA, RA, pi, 0, 8) + [(9.38, 15.4), (-9.38, 15.4)]; h.losa(c, -.05, 6.25, m); h.caja(-11.8, -.3, 14.5, 11.8, 6.5, 20.9, m); h.caja(-12.5, -1.1, 20.9, 12.5, 7.3, 21.45, m, base=m); h.caja(-11.7, -.1, 21.45, 11.7, 6.3, 22.4, m)
