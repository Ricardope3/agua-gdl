"""Hospicio Cabañas. Ejes: x hacia el fondo (oriente) desde el paño de la fachada, y al norte, z desde la plaza; el módulo se gira GIRO.
Planta de Overture; lo demás, medido en fotos de dron de Commons con sus cámaras resueltas."""
from math import atan2, cos, hypot, pi, radians, sin
import numpy as np
from kit import circulo, rect
CENTRO, GIRO = (1087.6, 772.75), 1.85
EJE, TE = -.66, 7.17   # el eje de pórtico, capilla y tambor; la altura de las azoteas
def _r(p): a = radians(GIRO); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
def _v(ojo, mira, f=67.25, giro=0, tam=(1920, 1080)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=0)
VISTAS = {
    'd02': _v((-1.53, .72, 24.43), (57.38, .23, 13.09)), 'd15': _v((-43.64, .55, 10.85), (16.29, -2.17, 10.05), giro=.09), 'd05': _v((-59.56, -1.59, 41.62), (-3.88, -2.5, 19.28), giro=.21),
    'd12': _v((-38.59, -19.48, 25.97), (17.41, -4.68, 10.35), giro=-.49), 'd06': _v((-36.71, -128.63, 44.45), (1.8, -86.26, 26.51), giro=-.7), 'd08': _v((31.36, -17.57, 26.69), (82.1, 14.09, 21.91), giro=.95),
    'atras': _v((230, 90, 80), (80, 0, 5), 50), 'cenital': _v((60, -1, 230), (82, 0, 0), 45), 'calle': _v((-55, 40, 9), (10, -4, 7), 60)}
CA, OR, DO, LI, BL = (1., .72, .42), (1., .8, .5), (1., .86, .6), (.62, .5, 1.), (.9, .93, 1.)
_L = [((-9, y, .6), (0, y * .97, 5.5), LI, 3600, 110) for y in (-62, -48, -34, -20, 20, 34, 48, 62)] + [((-6.5, y, .5), (0, y * .7, 8.5), OR, 5200, 100) for y in (-6, 0, 5)] + [((2.8, y, 5.6), (3.4, y, 0), BL, 900, 150) for y in (-5, -.7, 4)]
_L += [((60 + 9.2 * cos(t), EJE + 9.2 * sin(t), 16.9), (60 + 4.6 * cos(t), EJE + 4.6 * sin(t), 21.5), LI, 2600, 105) for t in np.arange(8) * pi / 4 + .39] + [((60 + 6. * cos(t), EJE + 6. * sin(t), 25.6), (60, EJE, 29.5), OR, 1200, 120) for t in np.arange(4) * pi / 2 + .6]
_L += [((44, y, 8.3), (55, y * .9, 13), OR, 3600, 110) for y in (-20, -11, 10, 19)] + [((36, y, 1.2), (43.8, y, 6), DO, 2900, 110) for y in (-8, -.7, 7)] + [((22, y, 1.2), (17, y, 5), DO, 1600, 120) for y in (-8, 7)] + [((x, y, 1.2), (x, y * 1.4, 4), DO, 3000, 120) for x in (87, 99, 111) for y in (-14, 13)]
LUCES = [(_r(a), _r(b), *c) for a, b, *c in _L]
# patios: x0, x1, y0, y1; por lado (poniente, norte, oriente, sur) cuántos arcos y cuántas ventanas; árboles (x, y, alto)
PATIOS = [
    (11.2, 26., -61.7, -47.7, (3, 3, 3, 3), [(15.2, -56.2, 8.8), (21.6, -52.6, 9.2)], 1), (7.8, 20., -36.6, -25., (0, 1, 1, 0), [], 0), (30.9, 39.3, -36.7, -28.3, (0, 1, 1, 0), [], 0), (30.7, 43.6, -61.4, -48.2, (2, 3, 3, 0), [], 2),
    (45.4, 58., -37., -28.6, (0, 2, 2, 0), [(50.8, -32.4, 11.4)], 0), (54.9, 65., -61.9, -48.4, (3, 2, 3, 2), [(57.8, -57.4, 6.2), (61.6, -51.4, 5.4)], 1), (62.7, 74.7, -37.1, -28.7, (0, 2, 2, 0), [(66.4, -33.4, 13.6), (71.4, -31.8, 12.8)], 0),
    (86., 102.3, -60.1, -43.4, (4, 4, 4, 0), [(91.6, -51.2, 11.4), (98.4, -54.8, 9.4)], 0), (113.5, 124.8, -60.1, -42.9, (4, 2, 4, 2), [], 0), (138., 157.1, -64.6, -33., (0, 0, 0, 0), [(152.6, -58, 4.2), (153.4, -48.6, 3.8), (153, -39, 4.)], 0),
    (10.5, 25.1, 45.9, 61.4, (3, 3, 3, 3), [(15.4, 50.8, 9.6), (20.6, 56.6, 9.2)], 0), (7., 19.5, 23.7, 35.4, (0, 0, 1, 1), [(12.6, 31.4, 12.6), (15.2, 28.2, 9.4)], 0), (30.3, 39., 26.5, 35.8, (0, 1, 0, 1), [], 0), (29.7, 43.4, 46.1, 61.1, (3, 3, 3, 3), [], 0),
    (45.3, 58.1, 26.8, 35.3, (0, 2, 0, 2), [(51.4, 31., 11.6)], 0), (54.5, 64.9, 46., 61., (3, 2, 3, 2), [(59, 55.6, 8.2)], 0), (62.7, 74.5, 26.6, 35.2, (0, 2, 0, 2), [], 0), (84., 102.7, 42.5, 59.7, (4, 4, 4, 4), [(90, 49.6, 12.8), (96.6, 53.4, 13.4)], 0),
    (113.2, 124.8, 42.4, 59.6, (4, 2, 4, 2), [], 0), (137.8, 154.3, 36.7, 61.6, (0, 0, 0, 0), [(144, 44, 7.4), (148.6, 54.6, 8.2)], 0), (138., 157.3, -22.7, 23.2, (0, 0, 0, 0), [(144.4, 14, 8.6), (149, -13.4, 8.2), (150.6, 3.6, 6.4)], 0)]
PRI, GRA = (16., 44., -13.9, 12.8), (76.2, 121.5, -23.4, 22.1)   # el primer patio y el grande, con corredores
CAP = [(47, -5.9), (54.9, -5.9), (54.9, -24.2), (65.1, -24.2), (65.1, -5.9), (72.7, -5.9), (72.7, 5.9), (65.1, 5.9), (65.1, 24.2), (54.9, 24.2), (54.9, 5.9), (47, 5.9)]   # la capilla, con y desde su eje

def materiales(mt):
    from materiales import srgb
    mt.piedra('sillar_h', '#b3a998', '#9b9284', '#cdc5b6', .34, .68, .016, .3, .3, .6, .16, .3, '#aa9c84', mota='#b3a17d', cuanta=.1); mt.piedra('muro_h', '#beaf97', '#70685d', '#c4b79f', .32, .4, .05, .3, .3, .6, .2, .4, tipo=2, mota='#8e6f4c', cuanta=.15)
    mt.piedra('bloque_h', '#978d7f', '#81786c', '#b5ac9b', .38, .84, .014, .34, .36, .6, .18, .35, '#a3947a', mota='#6c645a', cuanta=.08); mt.piedra('arcada_h', '#ab9f89', '#8f8473', '#beb29d', .32, .42, .03, .4, .34, .7, .18, .35, '#9d8d70', tipo=2, mota='#7c705d', cuanta=.12)
    mt.piedra('timpano_h', '#b4a797', '#978c7e', '#b0a596', .4, .54, .022, .28, .2, .5, .16, .35, tipo=2, mota='#ac9b78', cuanta=.08); mt.piedra('domo_h', '#6b6f6b', '#626662', '#5a5e5b', .8, 1.5, .02, .22, .25, .3, .1, .15); mt.liso('tarima_h', '#a89d8b', '#8b8071', mancha=.35, sucio=.5); mt.losas('plaza_h', '#a4967f', '#93866f', '#7c705d', .95, .5, .02, .28); mt.liso('raya_h', '#4b453c', '#3d3831', mancha=.2); mt.liso('suelta_h', '#bdb09a', '#ae9f88'); mt.liso('fosa_h', '#5a666e', '#39434a', mancha=.4); mt.losas('andador_h', '#b6b3ab', '#acaaa3', '#8d8b85', 3., 3., .03, .2)
    mt.pasto('tierra_h', '#a3917a', '#8f7c64'); mt.pasto('seco_h', '#9c9160', '#87824e'); mt.liso('arena_h', '#c9c0ae', '#bcb29f', mancha=.2); mt.liso('parda_h', '#8c7058', '#7d634c', mancha=.2); mt.piedra('tambor_h', '#c2b7a6', '#a2978a', '#8d8374', .62, 2.6, .014, .3, .3, .55, .14, .2, mota='#b5a37f', cuanta=.07)
    mt.piedra('rustico_h', '#736a5c', '#5a5348', '#7b7263', .26, .34, .03, .45, .4, .8, .2, .45, tipo=2, mota='#8a7c5a', cuanta=.09); mt.losas('azotea_h', '#97705f', '#886152', '#775245', .3, .15, .012, .62)
    mt.losas('piso_h', '#77716a', '#68625b', '#565048', .8, .5, .012, .35); mt.losas('piso2_h', '#b5aea0', '#a79f90', '#968e80', .9, .9, .012, .3)
    mt.liso('cal_h', '#eceff2', '#dcdedd', mancha=.12, sucio=.35, veta=.14); mt.liso('cal2_h', '#e2e2de', '#aba89f', mancha=.5, sucio=.8, veta=.5, costra=.3); mt.liso('moldura_h', '#a59b8a', '#857b6b', mancha=.5, sucio=.8, veta=.45, costra=.3); mt.liso('cornisa_h', '#a0968a', '#756c60', mancha=.5, sucio=.8, veta=.5, costra=.32); mt.liso('marco_h', '#aa9d87', '#8d8069', mancha=.35, sucio=.6, veta=.4)
    mt.liso('fuste_h', '#b8ab96', '#998d7a', mancha=.4, sucio=.6, veta=.35); mt.liso('balaustre_h', '#b0a08a', '#867a68', mancha=.45, sucio=.8, veta=.4, costra=.3); mt.liso('zocalo_h', '#c9b39b', '#a59280', mancha=.4, sucio=.7, veta=.4); mt.hojas('copa_h', '#28351b', '#465727', '#5d6c33'); mt.hojas('copa2_h', '#36461f', '#5b6e2f', '#75813f'); mt.liso('oscuro_h', '#5d564b', '#464037', mancha=.5, sucio=.7, veta=.4); mt.liso('lamina_h', '#6c7370', '#59605d', mancha=.3, sucio=.5, veta=.3)
    mt.vidrio('cristal_h', '#33424b', '#8f78ff', .7); mt.liso('puerta_h', '#6b4634', '#54362a', mancha=.25, sucio=.4, veta=.3, bump=.2); mt.liso('amarillo_h', '#d3b06c', '#bd984f', mancha=.3, sucio=.5, veta=.3); mt.liso('rojiza_h', '#b98a7a', '#a37465', mancha=.35, sucio=.4, veta=.3)
    mt.vidrio('vidrio_h', '#2a3134', '#8f78ff', .7, .05, '#1d1d1c', .42); mt.liso('campana_h', '#3d463f', '#2f3631', mancha=.4); mt.liso('cedro_h', '#4a372b', '#382a21', mancha=.3)

def corta(a, b, d=30.):   # un tramo largo en pedazos, para que ninguna carta del atlas pase de d metros
    L = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(np.ceil(L / d))); return [((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n), L * i / n, L * (i + 1) / n) for i in range(n)]
def pared(h, a, b, z0, z1, mat, V=(), d=17.):   # un muro largo en tramos: se corta a media distancia entre dos vanos, o donde caiga si no hay
    L = hypot(b[0] - a[0], b[1] - a[1]); V = sorted((v for v in V if v['w'] / 2 + .2 < v['u'] < L - v['w'] / 2 - .2), key=lambda q: q['u']); B = [0.] + [v['u'] + s * (v['w'] / 2 + .3) for v in V for s in (-1, 1)] + [L]; cor, ult = [0.], 0.
    for i in range(0, len(B), 2):   # lo ciego: de B[i] a B[i + 1]
        x0, x1 = B[i], B[i + 1]; sig = B[i + 3] if i + 3 < len(B) else L
        while x1 - max(x0, ult) > d * 1.2 or (sig - ult > d and .5 < x1 - x0 and x0 > ult and i + 2 < len(B)):
            c = max(x0, ult) + d if x1 - max(x0, ult) > d * 1.2 else (x0 + x1) / 2; cor.append(c); ult = c
    for u0, u1 in zip(cor, cor[1:] + [L]):
        t = lambda u: (a[0] + (b[0] - a[0]) * u / L, a[1] + (b[1] - a[1]) * u / L); h.muro(t(u0), t(u1), z0, z1, mat, [dict(v, u=v['u'] - u0) for v in V if u0 < v['u'] < u1])
def adentro(C, d):   # el mismo contorno de esquinas rectas (contra el reloj), d metros hacia adentro
    n = len(C); o = []
    for i in range(n):
        (px, py), (x, y), (qx, qy) = C[i - 1], C[i], C[(i + 1) % n]; a, b = (px - x, py - y), (qx - x, qy - y); la, lb = hypot(*a), hypot(*b); a, b = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
        s = 1 if (x - px) * (qy - y) - (y - py) * (qx - x) > 0 else -1; o.append((x + d * s * (a[0] + b[0]), y + d * s * (a[1] + b[1])))
    return o
def jaula(h, w, a, sale=.2, n=7, m=4, e=.045):   # reja volada de una ventana: x al centro, z desde abajo, el muro en y 0
    B = lambda x0, x1, z0, z1, y0=-sale, y1=-sale + e: h.caja(x0, y0, z0, x1, y1, z1, 'hierro', base='hierro')
    for i in range(n): x = -w / 2 + w * i / (n - 1); B(x - e / 2, x + e / 2, 0, a)
    for j in range(m): z = (a - e) * j / (m - 1); B(-w / 2 - e / 2, w / 2 + e / 2, z, z + e, -sale - .01, -sale + e); [B(x - e / 2, x + e / 2, z, z + e, -sale, 0) for x in (-w / 2, w / 2)] if j in (0, m - 1) else None
def gargola(h, sale=1.25): h.tubo([(0, .1, 0), (0, -sale, -.2)], [.075, .06], 'moldura_h', 5)
def ventana(u, w=1.76, a=2.3, z=2.3, marco='marco_h', tipo='rect', prof=.34, an=.23): return dict(tipo=tipo, u=u, z=z, w=w, h=a, prof=prof, fondo='vidrio_h', marco=(an, .05, marco), cerrado=True)
def puerta(u, w=1.7, z=1.05, a=3.15): return dict(tipo='rect', u=u, z=z, w=w, h=a, prof=.42, fondo='puerta_h', marco=(.27, .06, 'marco_h'))

COR = [(0, 7.05), (.06, 7.09), (.06, 7.2), (.16, 7.25), (.3, 7.36), (.36, 7.4), (.36, 7.5), (.1, 7.56), (.03, 7.6), (.03, 8.2), (.1, 8.24), (.1, 8.34), (-.62, 8.36), (-.62, TE)]
ESQ = [(0, -72.3), (165.3, -72.2), (165.2, 72.1), (0, 72.1)]
def _vecino(p): return next((dict(antes=ESQ[i - 1], luego=ESQ[(i + 1) % 4]) for i, e in enumerate(ESQ) if e == p), {})
def orilla(h, p, q, perfil, mat): h.barrido([p, q], perfil, mat, cerrado=False, antes=_vecino(p).get('antes'), luego=_vecino(q).get('luego'))   # en las cuatro esquinas se junta con el otro costado
def fachada(h):
    """El poniente: sillería, once vanos por lado con sus rejas, zócalo, cornisa y pretil."""
    V = [11.74, 17.42, 23.1, 28.8, 34.4, 45.9, 51.6, 57.3, 63.]; PU = [40.1, 68.7]; M = 'sillar_h'
    for s, a, b in ((1, 72.1, 8.05), (-1, -9.45, -72.3)):   # de norte a sur
        pared(h, (0, a), (0, b), -.4, 7.05, M, [ventana(a - (EJE + s * v)) for v in V] + [puerta(a - (EJE + s * v)) for v in PU])
        for p, q, *_ in corta((0, a), (0, b), 33): orilla(h, p, q, COR, 'moldura_h')
        P = sorted([a] + [EJE + s * v + k * 1.12 for v in PU for k in (1, -1)] + [b], reverse=True)   # zócalo: se corta en las puertas
        for y0, y1 in zip(P[::2], P[1::2]):
            for p, q, *_ in corta((0, y0), (0, y1), 30): orilla(h, p, q, [(0, -.4), (.07, -.4), (.07, .68), (.02, .78), (-.01, .78)], 'rustico_h')
    for s in (1, -1):
        with h.en(0, 0, 0, -90):
            h.repite(lambda: jaula(h, 1.82, 2.36), [(-(EJE + s * v), 0, 2.27) for v in V]); h.repite(lambda: gargola(h), [(-(EJE + s * (12.6 + 5.72 * k)), 0, 7.32) for k in range(10)])
            for v in PU:
                with h.en(-(EJE + s * v), 0, 0):
                    with h.en(0, .42, 1.05): h.porton(1.7, 3.15, 'puerta_h', False, 2, 4)
                    h.losa(rect(-1.1, 4.5, 1.1, 5.5), -.05, 0, 'marco_h', atras=False); h.losa(rect(-.72, 4.72, .72, 5.28), -.1, -.05, 'moldura_h', atras=False)
                    h.gradas([(-.9, .4), (-.9, -.5), (.9, -.5), (.9, .4)], 1.02, 4, .255, .3, 'fuste_h')
                    for x in (-1.35, 1.35): h.tubo([(x, -.1, 1.9), (x, -.6, 1.9), (x, -1.75, .95), (x, -1.75, 0)], .03, 'hierro', 4); h.tubo([(x, -.6, 1.9), (x, -.6, .4)], .03, 'hierro', 4)

def portico(h):
    """Seis columnas en el paño de la fachada, con su frontón, sus gradas y el zaguán que da al primer patio. x al sur, y hacia adentro."""
    with h.en(0, EJE, 0, -90):
        A = lambda x, s: [(s * x + .3 * cos(t), .3 * sin(t) - .42) for t in (np.linspace(pi, 1.5 * pi, 4) if s < 0 else np.linspace(1.5 * pi, 2 * pi, 4))]
        h.gradas([(-8.3, 0)] + A(8., -1) + A(8., 1) + [(8.3, 0)], 1.06, 7, .151, .33, 'fuste_h', tapa=False); h.tapa(rect(-8.3, -.72, 8.3, 6.2), 1.06, 'piso_h')
        XC = [s * x for s in (-1, 1) for x in (1.445, 4.335, 7.225)]
        def col():
            h.caja(-.43, -.43, 0, .43, .43, .45, 'fuste_h'); h.columna(0, 0, .45, 5.14, .315, 'tambor_h', n=14, plinto=False)
            for z in (1.35, 2.3, 3.2, 4.05): r = .315 - .012 * z; h.torno([(r + .001, z), (r - .02, z + .016), (r - .003, z + .032)], 'moldura_h', n=14)
        h.repite(col, [(x, 0, 1.06) for x in XC])
        for s in (-1, 1):
            with h.en(s * 8.43, 0): h.prisma(rect(-.39, -.4, .39, .42), -.3, 6.2, 'sillar_h', False); h.barrido(rect(-.39, -.4, .39, .42), [(0, 5.74), (.05, 5.78), (.05, 5.9), (.13, 6.02), (.13, 6.2), (0, 6.2)], 'fuste_h'); h.barrido(rect(-.39, -.4, .39, .42), [(0, 1.06), (.09, 1.06), (.09, 1.42), (.03, 1.52), (0, 1.54)], 'fuste_h')
        E = [(-8.82, .42), (-8.82, -.4), (8.82, -.4), (8.82, .42)]; h.tapa(rect(-8.82, -.4, 8.82, .42), 6.2, 'fuste_h', abajo=True); h.plano([(8.05, .42, 6.2), (-8.05, .42, 6.2), (-8.05, .42, 7.), (8.05, .42, 7.)], 'marco_h')
        h.barrido(E, [(0, 6.2), (.0, 6.36), (.03, 6.38), (.03, 6.5), (.09, 6.53), (.09, 6.62), (0, 6.64), (0, 7.02), (.05, 7.05), (.05, 7.1)], 'fuste_h', cerrado=False); h.repite(lambda: h.caja(-.09, -.27, 0, .09, 0, .1, 'fuste_h', base='fuste_h'), [(x, -.42, 7.1) for x in np.linspace(-8.7, 8.7, 41)])
        h.barrido(E, [(.04, 7.1), (.06, 7.2), (.4, 7.22), (.48, 7.32), (.48, 7.4), (0, 7.44)], 'moldura_h', cerrado=False); h.repite(lambda: h.torno([(.06, 0), (.03, .11)], 'fuste_h', n=5), [(x, -.47, 6.4) for x in np.linspace(-8.6, 8.6, 47)])
        # frontón: tímpano, cornisas inclinadas con sus canecillos, y el muro que lo sostiene por atrás
        z0, al = 7.42, 3.42; h.fronton((-8.95, -.36), (8.95, -.36), z0, al, 'moldura_h', 1.15, .44, 'timpano_h', .4); q = atan2(al, 8.95); h.plano([(8.95, .7, z0), (-8.95, .7, z0), (0, .7, z0 + al)], 'cal2_h'); h.plano([(-8.95, .7, TE), (-8.95, .7, z0), (8.95, .7, z0), (8.95, .7, TE)][::-1], 'cal2_h')
        def can(s):   # canecillos bajo la cornisa inclinada
            P = lambda u, w, y: (s * (8.95 - u * cos(q) + w * sin(q)), y, u * sin(q) + w * cos(q)); K = [P(0, -.1, 0), P(.2, -.1, 0), P(.2, .02, 0), P(0, .02, 0)]
            f = [(x, -.62, z) for x, _, z in K]; a = [(x, -.36, z) for x, _, z in K]; f, a = (f[::-1], a[::-1]) if s > 0 else (f, a); h.plano(f, 'fuste_h'); [h.plano([a[i], a[(i + 1) % 4], f[(i + 1) % 4], f[i]], 'fuste_h') for i in range(4)]
        for s in (-1, 1): h.repite(lambda: can(s), [(-s * t * cos(q), 0, z0 + t * sin(q)) for t in np.arange(.35, 9.1, .52)])
        for s in (-1, 1):   # pedestales con bola
            with h.en(s * 8.2, .55): h.prisma(rect(-.4, -.4, .4, .4), 7.4, 9.05, 'sillar_h', False); h.barrido(rect(-.4, -.4, .4, .4), [(0, 8.0), (.08, 8.03), (.08, 8.2), (0, 8.26), (0, 8.95), (.1, 9.0), (.13, 9.12), (0, 9.16)], 'moldura_h'); h.tapa(rect(-.4, -.4, .4, .4), 9.16, 'moldura_h'); h.torno([(.34, 0), (.34, .1), (.2, .2), (.15, .34), (.22, .42), (.38, .6), (.43, .82), (.36, 1.05), (.18, 1.2), (0, 1.24)], 'moldura_h', 0, 0, 9.16, n=12)
        h.caja(-.35, .75, TE, .35, 1.4, 8.6, 'cal2_h'); h.tubo([(0, 1.1, 8.6), (0, 1.1, 18.5)], [.07, .045], 'claro', 6)
        # el zaguán: muro blanco del fondo con su puerta y dos ventanas de cedro
        with h.fino(.8):
            h.muro((-8.82, 6.2), (8.82, 6.2), 1.06, 6.3, 'cal_h', [dict(tipo='rect', u=8.82, z=1.06, w=3.5, h=4.75, prof=1., marco=(.34, .07, 'marco_h')), *(dict(tipo='rect', u=8.82 + s * 4.7, z=2.0, w=1.5, h=3.3, prof=.3, fondo='cedro_h', marco=(.14, .08, 'cedro_h')) for s in (-1, 1))]); h.barrido([(-8.82, 6.2), (-1.76, 6.2)], [(0, 1.06), (.02, 1.06), (.02, 2.05), (0, 2.05)], 'oscuro_h', cerrado=False); h.barrido([(1.76, 6.2), (8.82, 6.2)], [(0, 1.06), (.02, 1.06), (.02, 2.05), (0, 2.05)], 'oscuro_h', cerrado=False)
            h.muro((-8.82, 0), (-8.82, 6.2), 1.06, 6.3, 'cal_h'); h.muro((8.82, 6.2), (8.82, 0), 1.06, 6.3, 'cal_h'); h.tapa(rect(-8.82, .4, 8.82, 6.2), 6.25, 'cedro_h', abajo=True)
            h.muro((-1.75, 7.2), (-1.75, 12.45), 1.06, 5.81, 'cal_h'); h.muro((1.75, 12.45), (1.75, 7.2), 1.06, 5.81, 'cal_h'); h.tapa(rect(-1.75, 7.2, 1.75, 12.45), 5.81, 'cedro_h', abajo=True); h.tapa(rect(-1.75, 6.2, 1.75, 12.45), 1.05, 'piso_h')
        for s in (-1, 1):   # reja abierta
            for u in np.linspace(.1, 1.5, 8): h.tubo([(s * 1.7, 7. + u, 1.1), (s * 1.7, 7. + u, 5.3)], .025, 'hierro', 4)
            h.torno([(.02, .5), (.17, .4), (.17, .34), (.13, .3), (.16, 0), (.05, -.08)], 'hierro', s * 2.7, 3.2, 4.9, n=6, suave=False); h.torno([(.12, .02), (.1, .3)], 'farol', s * 2.7, 3.2, 4.9, n=6); h.tubo([(s * 2.7, 3.2, 5.3), (s * 2.7, 3.2, 6.25)], .02, 'hierro', 4)

def azoteas(h):
    """El techo, partido en rectángulos entre los huecos; los pretiles de los patios y los muros bajos que lo cruzan."""
    H = [p[:4] for p in PATIOS] + [PRI, GRA, (47., 72.7, EJE - 5.9, EJE + 5.9), (54.9, 65.1, EJE - 24.2, EJE + 24.2), (44., 47., EJE - 6.1, EJE + 6.1), (0, .7, -9.7, 8.3)]
    X = sorted({0., .6, 32., 80., 110., 134., 164.7} | {v for q in H for v in q[:2]}); Y = sorted({-71.7, -40., 0., 40., 71.5} | {v for q in H for v in q[2:]}); X, Y = [x for x in X if .59 <= x <= 164.71], [y for y in Y if -71.71 <= y <= 71.51]
    G = [[not any(q[0] - .01 < (X[i] + X[i + 1]) / 2 < q[1] + .01 and q[2] - .01 < (Y[j] + Y[j + 1]) / 2 < q[3] + .01 for q in H) for j in range(len(Y) - 1)] for i in range(len(X) - 1)]
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            if not G[i][j]: continue
            k = j
            while k + 1 < len(Y) - 1 and G[i][k + 1] and Y[k + 2] - Y[j] < 40: k += 1
            m = i
            while m + 1 < len(X) - 1 and all(G[m + 1][j:k + 1]) and X[m + 2] - X[i] < 40: m += 1
            for a in range(i, m + 1):
                for b in range(j, k + 1): G[a][b] = False
            h.tapa(rect(X[i], Y[j], X[m + 1], Y[k + 1]), TE, 'azotea_h')   # todos a la misma altura: con unos centímetros de diferencia se veía una raya negra entre uno y otro
    def B(a, b, al=.42, an=.36, mat='cal2_h'):   # las tapas de kit.py miran hacia adentro y se hornean negras: van aparte, hacia afuera
        f = [(0, TE - .1), (0, TE + al), (-an, TE + al), (-an, TE - .1)]; h.barrido([a, b], f, mat, cerrado=False, tapas=False); l = hypot(b[0] - a[0], b[1] - a[1]); ox, oy = (b[1] - a[1]) / l, (a[0] - b[0]) / l
        for (x, y), r in ((a, 1), (b, -1)): h.plano([(x + ox * u, y + oy * u, z) for u, z in f][::r], mat)
    aro = lambda x0, x1, y0, y1, al=.42, an=.36: h.barrido(rect(x0, y0, x1, y1), [(0, TE - .1), (0, TE + al), (-an, TE + al), (-an, TE - .1)], 'cal2_h')
    # el corredor del primer patio va un escalón arriba: un muro bajo lo rodea; en el poniente se remete para el frontón
    for a, b in (((12.7, -18.), (43.6, -18.)), ((43.6, 17.2), (12.7, 17.2)), ((12.7, 17.2), (12.7, 8.4)), ((12.7, -9.8), (12.7, -18.)), ((8.4, 8.4), (8.4, -9.8)), ((12.7, 8.4), (8.4, 8.4)), ((8.4, -9.8), (12.7, -9.8)), ((8.4, 46.7), (8.4, 9.)), ((66.6, -40.6), (8.6, -43.4)), ((66.6, 40.), (8.6, 42.2)), ((26.2, 23.6), (26.2, 44.6)), ((25.8, -44.), (25.8, -25.)), ((80.4, -66.), (80.4, -40.4)), ((107.6, -40.), (107.6, -66.)), ((80.2, 40.), (80.2, 66.)), ((108., 66.), (108., 40.)), ((133.4, -69.), (133.4, -27.6)), ((133.2, 27.4), (133.2, 69.)), ((44., -44.6), (44., -66.)), ((66.8, 45.), (66.8, 66.)), ((53.9, -11.2), (47.6, -11.2)), ((53.9, -17.2), (47.6, -17.2)), ((47.6, -6.9), (47.6, -23.8)), ((47.6, -23.8), (54.6, -24.4)), ((46.6, 20.6), (46.6, 6.3))):
        for p, q, *_ in corta(a, b, 30): B(p, q)
    aro(72.6, 125.1, -27., 25.7)
    for x, y in ((25.5, -47.7), (65., -48.1)):   # arquitos blancos parados en la azotea
        with h.en(x, y, TE): h.losa([(-.75, 0), (-.42, 0), (-.42, .95)] + [(.42 * -cos(t), .95 + .42 * sin(t)) for t in np.linspace(.3, pi - .3, 6)] + [(.42, .95), (.42, 0), (.75, 0), (.75, 1.15)] + [(.75 * cos(t), 1.15 + .75 * sin(t)) for t in np.linspace(.3, pi - .3, 7)] + [(-.75, 1.15)], -.22, .22, 'cal_h')
    for x0, y0, x1, y1, a in ((67.2, -71.2, 74., -65.6, 2.5), (50.6, 19.1, 54.85, 24.9, 2.4)): h.caja(x0, y0, TE, x1, y1, TE + a, 'cal_h', 'azotea_h'); h.barrido(rect(x0, y0, x1, y1), [(0, TE + a - .1), (.08, TE + a - .06), (.08, TE + a + .1), (-.25, TE + a + .12), (-.25, TE + a - .1)], 'cal2_h')

def patios(h):
    """Los patios chicos: muros blancos, arcos de piedra, piso, pretil manchado y sus árboles."""
    for i, (x0, x1, y0, y1, arcos, arb, tipo) in enumerate(PATIOS):
        blanco = 'cal_h'; m = 'arcada_h' if tipo == 2 else 'marco_h'; lados = [((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0))]
        for (a, b), k in zip(lados, arcos):
            L = hypot(b[0] - a[0], b[1] - a[1]); V = []
            if k: w = min(2.9, L / k - .75) if k > 1 else 2.; V = [dict(tipo='arco', u=L / 2 + (j - (k - 1) / 2) * min(L / k, 4.4), z=.12, w=w, h=min(4.9, 3.1 + w * .55), n=8, prof=1.5, fondo='oscuro_h', jamba=blanco, marco=(.34, .05, m)) for j in range(k)]
            if k < 2:
                for u in ([L * .22, L * .78] if L < 16 else np.arange(3., L - 1, 4.6)): V.append(dict(tipo='rect', u=u, z=1.9 if k == 0 and (int(u) + i) % 3 else .12, w=1.1, h=1.7 if k == 0 and (int(u) + i) % 3 else 2.9, prof=.25, fondo='puerta_h', marco=(.2, .04, m)))
            pared(h, a, b, .0, TE, blanco, V, 22)
        h.barrido([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], [(0, TE - .3), (0, TE + .5), (-.38, TE + .53), (-.38, TE - .1)], 'cal2_h'); h.tapa(rect(x0, y0, x1, y1), .1, 'piso_h' if tipo else 'piso2_h')
        [h.sembrado(x, y, a, ('copa_h', 'copa2_h', 'copa_h')[(i + j) % 3], 7 * i + j, .42) for j, (x, y, a) in enumerate(arb)]
        if arb: h.repite(lambda: h.bulto(0, 0, .5, .8, .7, .7, 'copa2_h', 7, 4), [(x0 + 1.3 + (x1 - x0 - 2.6) * f, y0 + 1.3 + (y1 - y0 - 2.6) * g, .1) for f, g in ((0, 0), (1, .1), (.1, 1), (.9, .95))])

def corredores(h):
    """El primer patio y el grande: arcadas de piedra con su corredor, el muro del fondo y las puertas."""
    for (x0, x1, y0, y1), n, zp, fino, al, top, alto in ((PRI, (6, 7, 0, 7), .75, 1.2, 5.45, 8.15, 'arcada_h'), (GRA, (11, 11, 11, 11), .3, .7, 4.75, TE, 'cal_h')):
        d = 3.7; lados = [((x0, y0), (x0, y1), (1, 0)), ((x0, y1), (x1, y1), (0, -1)), ((x1, y1), (x1, y0), (-1, 0)), ((x1, y0), (x0, y0), (0, 1))]
        with h.fino(fino):
            for (a, b, (nx, ny)), k in zip(lados, n):
                L = hypot(b[0] - a[0], b[1] - a[1]); p = L / k if k else 0; V = [dict(tipo='arco', u=(j + .5) * p, z=zp, w=p - .62, h=al, n=10, prof=.6, marco=(.26, .05, 'marco_h')) for j in range(k)]
                if not k:   # el oriente del primer patio: dos arcos por lado y en medio la portada de la capilla
                    q = lambda y: y1 - y; V = [dict(tipo='arco', u=q((s + t) / 2), z=zp, w=s - t, h=al, n=10, prof=.6, marco=(.26, .05, 'marco_h')) for s, t in ((12.55, 9.3), (8.7, 5.5), (-6.9, -10.2), (-10.8, -13.8))]; V.append(dict(tipo='rect', u=q(-.72), z=zp, w=11.9, h=5.55, prof=.3))
                pared(h, a, b, zp - .1, top if alto == 'arcada_h' else 5.35, 'arcada_h', V, 16)
                if alto == 'cal_h': [h.muro(s0, s1, 5.35, TE, 'cal_h') for s0, s1, *_ in corta(a, b, 25)]; h.barrido([a, b], [(0, 5.3), (.08, 5.34), (.08, 5.46), (0, 5.5)], 'moldura_h', cerrado=False)
                imp = [(0, zp + al - (p - .62 if k else 3.2) / 2 - .16), (.07, zp + al - (p - .62 if k else 3.2) / 2 - .12), (.07, zp + al - (p - .62 if k else 3.2) / 2 + .02), (0, zp + al - (p - .62 if k else 3.2) / 2 + .04)]
                for j in range(1, k): u = j * p; e = .31; P = lambda t: (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L); h.barrido([P(u - e), P(u + e)], imp, 'marco_h', cerrado=False)
                # el muro del fondo del corredor y su techo
                o = lambda q, t: (q[0] - nx * t, q[1] - ny * t); A, B = o(a, d), o(b, d); V = [dict(tipo='rect', u=(j + .5) * 4.1, z=zp, w=1.5, h=3.4, prof=.25, fondo='puerta_h', marco=(.22, .05, 'marco_h')) for j in range(int(L / 4.1)) if j % 2 == 0 and not (x0 == PRI[0] and a[0] == b[0] == x0 and abs(a[1] + (j + .5) * 4.1 - EJE) < 3)]
                if (x0, a[0], b[0]) == (PRI[0], x0, x0): V.append(dict(tipo='rect', u=EJE - a[1], z=1.05, w=3.5, h=4.75, prof=.1))   # por aquí entra el zaguán
                if k or x0 != PRI[0]: pared(h, A, B, zp - .1, 6., 'cal_h', V, 24)
                q = [a, b, B, A]; h.tapa(q, zp, 'piso2_h'); h.tapa([a, b, B, A], 5.95, 'cedro_h', abajo=True)
        if alto == 'arcada_h': h.barrido([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], [(-.01, top - .2), (.05, top - .16), (.05, top), (-.42, top + .04), (-.42, TE - .1)], 'cal2_h')
        else: h.barrido([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], [(0, TE - .3), (0, TE + .62), (-.4, TE + .65), (-.4, TE - .1)], 'cal2_h')
        h.tapa(rect(x0, y0, x1, y1), zp - .06, 'piso_h' if alto == 'arcada_h' else 'piso2_h')
    x0, x1, y0, y1 = PRI; c = (x0 + x1) / 2
    h.barrido(rect(x0 + .02, y0 + .02, x1 - .02, y1 - .02)[::-1], [(0, .69), (.55, .69), (.55, .75), (0, .75)], 'marco_h')
    for x, y, a, m in ((20.4, 8.2, 11.6, 'copa_h'), (39.6, 7.4, 5., 'copa2_h'), (39.8, -8.8, 4.6, 'copa2_h')): h.sembrado(x, y, a, m, 5, .42); h.torno([(.9, .69), (.9, 1.05), (.7, 1.05)], 'marco_h', x, y, n=10)
    x0, x1, y0, y1 = GRA; g = 3.2   # franjas claras en rombos
    for k in range(-14, 15):
        for s in (1, -1):
            u0, u1 = max(x0, (x0 + x1) / 2 + k * g - (y1 - y0) / 2), min(x1, (x0 + x1) / 2 + k * g + (y1 - y0) / 2)
            if u1 - u0 < 1: continue
            m = (x0 + x1) / 2 + k * g; Y = lambda x: (y0 + y1) / 2 + s * (x - m); w = .16; P = [(u0, Y(u0) - w), (u1, Y(u1) - w), (u1, Y(u1) + w), (u0, Y(u0) + w)]; h.tapa(P, .262, 'cal2_h') if k % 2 == 0 else None

def balaustre(h, a=.82, r=.16): h.torno([(r * .8, 0), (r * .8, a * .07), (r * .45, a * .12), (r * .86, a * .26), (r, a * .42), (r * .8, a * .58), (r * .4, a * .76), (r * .76, a * .88), (r * .76, a)], 'balaustre_h', n=7, filo=70)
def urna(h, z=0.):   # macetón ancho con guirnaldas
    h.torno([(.2, 0), (.2, .06), (.1, .16), (.11, .26), (.3, .4), (.39, .58), (.41, .74), (.3, .82), (.2, .88), (.24, .96), (.33, 1.), (.3, 1.06), (.14, 1.12), (.12, 1.22), (.07, 1.32), (0, 1.36)], 'balaustre_h', 0, 0, z, n=10)
    for k in range(6): t = 2 * pi * k / 6; h.bulto(.39 * cos(t), .39 * sin(t), z + .7, .1, .1, .08, 'balaustre_h', 5, 3)
def capilla(h):
    """La cruz: muros de mampostería con ventanas y contrafuertes, frente de sillares, cornisa, balaustrada con macetones y techos de lámina."""
    with h.en(0, EJE):
        with h.fino(1.15):
            n = len(CAP); W = lambda u: dict(tipo='rebajado', u=u, z=9.58, w=1.33, h=2.44, n=6, f=.2, prof=.4, fondo='vidrio_h', marco=(.34, .05, 'bloque_h'), cerrado=True)
            for i in range(n):
                a, b = CAP[i], CAP[(i + 1) % n]; L = hypot(b[0] - a[0], b[1] - a[1]); frente = min(a[0], b[0]) < 54.5 and i in (0, n - 1, n - 2); brazo = L > 15; V = []
                if brazo: V = [W(abs(a[1]) - v if abs(a[1]) > abs(b[1]) else v - abs(a[1])) for v in (8.7, 14.4, 20.1)]
                elif L > 9: V = [dict(tipo='rect', u=L / 2, z=9.5, w=1.6, h=2.6, prof=.4, fondo='vidrio_h', marco=(.3, .05, 'marco_h'), cerrado=True)] if a[0] > 50 and i != n - 1 else [dict(tipo='arco', u=L / 2, z=11.6, w=1.05, h=2.3, prof=.4, fondo='vidrio_h', marco=(.24, .05, 'marco_h'))]
                h.muro(a, b, 7., 13.95, 'bloque_h' if frente else 'muro_h', V)
                t = lambda u: (a[0] + (b[0] - a[0]) * u / L, a[1] + (b[1] - a[1]) * u / L); nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
                if brazo:   # contrafuertes, con el talud blanco entre ellos
                    U = [abs(a[1]) - v if abs(a[1]) > abs(b[1]) else v - abs(a[1]) for v in (11.6, 17.3)]
                    for u in U:
                        p = t(u)
                        with h.en(*p, 0, atan2(b[1] - a[1], b[0] - a[0]) * 180 / pi): h.malla([[(-.43, -.95, 7.), (.43, -.95, 7.)], [(-.43, -.62, 10.3), (.43, -.62, 10.3)], [(-.4, 0, 11.3), (.4, 0, 11.3)]], 'bloque_h', suave=False); [h.plano([(s * .43, -.95, 7.), (s * .43, 0, 7.), (s * .4, 0, 11.3), (s * .43, -.62, 10.3)][::s], 'bloque_h') for s in (1, -1)]
                    h.barrido([a, b], [(.62, 7.), (.6, 7.35), (.02, 8.95), (0, 8.97)], 'cal2_h', cerrado=False)
                elif L > 9 and not frente: h.barrido([a, b], [(.62, 7.), (.6, 7.35), (.02, 8.95), (0, 8.97)], 'cal2_h', cerrado=False)
                if brazo or L > 9:   # esquinas de sillares
                    for u0, u1 in ((0, .9), (L - .9, L)):
                        if (u0 == 0 and hypot(*np.subtract(CAP[i - 1], a)) and (CAP[i - 1][0] - a[0]) * nx + (CAP[i - 1][1] - a[1]) * ny > .1) or (u1 == L and (CAP[(i + 2) % n][0] - b[0]) * nx + (CAP[(i + 2) % n][1] - b[1]) * ny > .1): continue
                        h.barrido([t(u0), t(u1)], [(.035, 7.), (.035, 13.95)], 'bloque_h', cerrado=False)
            for y0, y1 in ((5.9, 4.6), (3.05, 2.55), (-2.55, -3.05), (-4.6, -5.9)): h.pilastra((47, y0), (47, y1), 7.2, 13.95, .13, 'bloque_h', 1.45, 0, .1)
        with h.fino(1.2):
            for i in range(n):
                pass
            h.barrido(CAP, [(0, 13.92), (.08, 13.96), (.08, 14.06), (.2, 14.12), (.4, 14.26), (.46, 14.3), (.46, 14.4), (.05, 14.47), (0, 14.47), (0, 14.6)], 'cornisa_h'); h.barrido(CAP, [(0, 14.58), (0, 15.27)], 'rustico_h', tapas=False); C = adentro(CAP, .2)
            B = [(x, y) for x, y in C]; zo, zt = 15.25, 16.55; m = len(B)
            h.barrido(CAP, [(-.01, zo - .02), (.04, zo), (.04, zo + .14), (-.42, zo + .16), (-.42, 14.6)], 'cornisa_h'); h.barrido(adentro(CAP, .04), [(0, zt - .24), (.05, zt - .2), (.05, zt - .05), (0, zt), (-.34, zt), (-.34, zt - .24), (0, zt - .24)], 'cornisa_h')
            bal, pos = [], []
            for i in range(m):
                a, b = B[i], B[(i + 1) % m]; L = hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(L / 5.6)); pos.append((*a, zo)); pos += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k, zo) for j in range(1, k)]
                for j in range(k):
                    l = L / k - .7; q = max(2, int(l / .36)); bal += [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, zo + .16) for u in [((j + .5) * L / k - l / 2 + (t + .5) * l / q) / L for t in range(q)]]
            h.repite(lambda: balaustre(h, .9), bal)
            def poste(): h.caja(-.27, -.27, .1, .27, .27, 1.3, 'bloque_h', False); h.prisma(rect(-.31, -.31, .31, .31), 1.28, 1.42, 'cornisa_h', base='cornisa_h'); urna(h, 1.42)
            h.repite(poste, pos)
        with h.fino(.8):   # techos de lámina a dos aguas, con costillas
            def agua(x0, x1, y0, y1, z0, z1, eje):
                c = (x0 + x1) / 2 if eje == 'y' else (y0 + y1) / 2
                if eje == 'y': h.plano([(x0, y1, z0), (x0, y0, z0), (c, y0, z1), (c, y1, z1)], 'lamina_h'); h.plano([(x1, y0, z0), (x1, y1, z0), (c, y1, z1), (c, y0, z1)], 'lamina_h'); [h.plano([(x0, y, z0), (x1, y, z0), (c, y, z1)][::s], 'lamina_h') for y, s in ((y0, 1), (y1, -1))]
                else: h.plano([(x0, y0, z0), (x1, y0, z0), (x1, c, z1), (x0, c, z1)], 'lamina_h'); h.plano([(x1, y1, z0), (x0, y1, z0), (x0, c, z1), (x1, c, z1)], 'lamina_h'); [h.plano([(x, y0, z0), (x, y1, z0), (x, c, z1)][::s], 'lamina_h') for x, s in ((x0, -1), (x1, 1))]
                w = (x1 - x0) / 2 if eje == 'y' else (y1 - y0) / 2; e = .035
                for s in (-1, 1):
                    def cost():
                        A, Bb = (s * w, 0), (0, 0); f = lambda t, al: (t, z0 + (z1 - z0) * (1 - abs(t) / w) + al); P = [f(s * w, 0), f(0, 0), f(0, .06), f(s * w, .06)]
                        with (h.en(0, 0, 0, 0) if eje == 'y' else h.en(0, 0, 0, 90)): h.losa(P if s < 0 else P[::-1], -e, e, 'lamina_h')
                    largo = (y0, y1) if eje == 'y' else (x0, x1); N = np.arange(largo[0] + .4, largo[1] - .1, .75); h.repite(cost, [((c, t, 0) if eje == 'y' else (t, c, 0)) for t in N])
            for y0, y1 in ((-23.7, -5.4), (5.4, 23.7)): agua(55.4, 64.6, y0, y1, 14.75, 15.95, 'y')
            agua(64.6, 72.2, -5.4, 5.4, 14.75, 15.95, 'x'); agua(47.5, 55.4, -5.4, 5.4, 14.75, 15.7, 'x'); h.tapa(rect(55.3, -5.5, 64.7, 5.5), 15.2, 'lamina_h')

def espadana(h):
    """El campanario de pared: dos arcos con campanas entre volutas, nicho con balcón y frontón curvo. x al sur desde el eje, y hacia adentro."""
    with h.en(43.6, EJE, 0, -90), h.fino(1.5):
        R = lambda cx, cz, r, a0, a1, n: [(cx + r * cos(radians(a0 + (a1 - a0) * k / n)), cz + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
        L = [(4.2, 8.2), (4.2, 8.62)] + R(3.45, 9.0, .75, -20, 120, 8) + R(3.0, 10.25, .72, -75, -170, 6) + [(2.2, 10.5), (2.2, 11.2)]; C = L + [(-x, z) for x, z in L[::-1]]
        hs = [[(u - .585, 8.35), (u + .585, 8.35)] + [(u + .585 * cos(pi * k / 10), 10.185 + .585 * sin(pi * k / 10)) for k in range(11)] for u in (-.93, .93)]; h.losa(C, 0, .85, 'bloque_h', huecos=hs)
        for u in (-.93, .93):
            h.moldura([(u + .585, 0, 8.4)] + [(u + .585 * cos(pi * k / 10), 0, 10.185 + .585 * sin(pi * k / 10)) for k in range(11)] + [(u - .585, 0, 8.4)], (0, -1, 0), [(0, 0), (0, .07), (.16, .07), (.16, 0)], 'marco_h'); h.torno([(.0, .95), (.16, .92), (.22, .8), (.25, .45), (.36, .1), (.4, 0), (.3, 0)], 'campana_h', u, .42, 9.55 - .3, n=12); h.tubo([(u - .55, .42, 10.2), (u + .55, .42, 10.2)], .045, 'cedro_h', 5)
        for s in (-1, 1): h.moldura([(s * (3.45 + r * cos(t)), 0, 9.0 + r * sin(t)) for t, r in zip(np.linspace(-.4, 5.6, 22)[::s], np.linspace(.68, .1, 22)[::s])], (0, -1, 0), [(-.07, 0), (-.05, .1), (.05, .1), (.07, 0)], 'marco_h'); h.pilastra((s * 1.98 - .2, 0), (s * 1.98 + .2, 0), 8.62, 11.2, .1, 'marco_h', .3, .3, .06)
        h.pilastra((-.2, 0), (.2, 0), 8.35, 11.2, .1, 'marco_h', .3, .3, .06); h.barrido([(-2.35, .85), (-2.35, 0), (2.35, 0), (2.35, .85)], [(0, 11.12), (.08, 11.16), (.2, 11.24), (.24, 11.36), (0, 11.42)], 'moldura_h', cerrado=False); h.tapa(rect(-2.35, 0, 2.35, .85), 11.42, 'moldura_h')
        N = [(-1.3, 11.4), (1.3, 11.4), (1.3, 14.1), (-1.3, 14.1)]; hn = [(-.585, 11.55), (.585, 11.55)] + [(.585 * cos(pi * k / 10), 13.385 + .585 * sin(pi * k / 10)) for k in range(11)]; h.losa(N, .02, .8, 'bloque_h', huecos=[hn], fondo='vidrio_h'); h.moldura([(x, .02, z) for x, z in hn[1:] + hn[:1]], (0, -1, 0), [(0, 0), (0, .07), (.17, .07), (.17, 0)], 'marco_h')
        for s in (-1, 1): h.pilastra((s * 1.08 - .17, .02), (s * 1.08 + .17, .02), 11.42, 14.1, .1, 'marco_h', .25, .28, .06); h.losa([(s * 1.3, 11.42), (s * 2.1, 11.42), (s * 1.75, 11.85), (s * 1.5, 12.5), (s * 1.3, 13.1)][::s], .1, .7, 'bloque_h')
        F = [(1.6, 14.1), (1.6, 14.48)] + [(1.6 * cos(t), 14.48 + .95 * sin(t)) for t in np.linspace(.12, pi - .12, 13)] + [(-1.6, 14.48), (-1.6, 14.1)]; h.losa(F, -.12, .8, 'bloque_h'); h.moldura([(x, -.12, z) for x, z in F[1:-1]], (0, -1, 0), [(-.02, 0), (-.02, .16), (.16, .2), (.16, 0)], 'moldura_h'); h.barrido([(-1.6, .8), (-1.6, -.12), (1.6, -.12), (1.6, .8)], [(0, 14.08), (.12, 14.16), (.16, 14.3), (0, 14.36)], 'moldura_h', cerrado=False)
        for z0, w, y in ((11.45, 1.1, -.55), (8.25, 1.95, -.5)):   # balcones de hierro
            h.caja(-w, y, z0 - .1, w, .02, z0, 'moldura_h', base='moldura_h')
            for z in (z0 + .12, z0 + .95): h.tubo([(-w, 0, z), (-w, y, z), (w, y, z), (w, 0, z)], .03, 'hierro', 4)
            h.repite(lambda: h.tubo([(0, 0, 0), (0, 0, .85)], .02, 'hierro', 3, False), [(x, y, z0 + .1) for x in np.linspace(-w, w, int(w * 2 / .16))])
        for s in (-1, 1): h.torno([(.42, 0), (.42, .12), (.22, .22), (.2, .34), (.34, .5), (.45, .78), (.38, 1.05), (.16, 1.2), (0, 1.23)], 'balaustre_h', s * 5.6, .1, 8.19, n=12)

def portada(h):
    """Bajo la espadaña: cuatro columnas toscanas, tres arcos, entablamento y ático."""
    with h.en(43.4, EJE, 0, -90), h.fino(1.4):
        h.gradas([(-6.6, .6), (-6.6, -.55), (6.6, -.55), (6.6, .6)], 1.36, 4, .165, .32, 'fuste_h'); XC = (-5.73, -1.9, 1.9, 5.73)
        h.repite(lambda: (h.caja(-.38, -.38, 0, .38, .38, .4, 'fuste_h'), h.columna(0, 0, .4, 5.02, .28, 'tambor_h', n=14, plinto=False)), [(x, 0, 1.36) for x in XC])
        h.muro((-6.3, .55), (6.3, .55), 1.2, 6.4, 'arcada_h', [dict(tipo='arco', u=6.3 + x, z=1.36, w=2.48, h=4.74, n=12, prof=.6, marco=(.24, .05, 'marco_h')) for x in (-3.78, 0, 3.78)])
        h.muro((-6.3, 4.), (6.3, 4.), 1.2, 6.4, 'cal_h', [dict(tipo='arco', u=6.3, z=1.36, w=2.4, h=4.5, prof=.6, fondo='negro', marco=(.3, .06, 'marco_h'))] + [dict(tipo='rect', u=6.3 + x, z=2.3, w=1.3, h=2.2, prof=.25, fondo='puerta_h', marco=(.2, .04, 'marco_h')) for x in (-3.9, 3.9)]); h.tapa(rect(-6.3, .55, 6.3, 4.), 1.36, 'piso2_h'); h.tapa(rect(-6.3, .55, 6.3, 4.), 6.38, 'cedro_h', abajo=True)
        E = [(-6.12, .6), (-6.12, -.33), (6.12, -.33), (6.12, .6)]; h.tapa(rect(-6.12, -.33, 6.12, .6), 6.38, 'fuste_h', abajo=True); h.barrido(E, [(0, 6.38), (0, 6.6), (.04, 6.62), (.04, 6.8), (.1, 6.86), (0, 6.9), (0, 7.36)], 'fuste_h', cerrado=False); h.barrido(E, [(0, 7.34), (.06, 7.38), (.06, 7.46), (.24, 7.54), (.34, 7.62), (.34, 7.72), (.02, 7.78), (.02, 8.15), (.08, 8.19), (-.6, 8.22)], 'moldura_h', cerrado=False)
        h.tapa(rect(-6.1, .2, 6.1, 3.6), 8.2, 'cal2_h'); [h.plano([(x, a, TE - .1), (x, b, TE - .1), (x, b, 8.2), (x, a, 8.2)], 'cal2_h') for x, a, b in ((-6.1, 3.6, .6), (6.1, .6, 3.6))]; h.repite(lambda: h.torno([(.06, 0), (.03, .11)], 'fuste_h', n=5), [(x, -.38, 6.68) for x in np.linspace(-5.9, 5.9, 33)]); h.repite(lambda: h.caja(-.08, -.2, 0, .08, 0, .1, 'fuste_h', base='fuste_h'), [(x, -.39, 7.42) for x in np.linspace(-6., 6., 31)])

def tambor(h):
    """Tambor de dieciséis columnas, con su balaustrada de remates, cúpula lisa y linterna. En el eje (60, 0)."""
    with h.en(60, EJE):
        T = [radians(11.25 + 22.5 * k) for k in range(16)]; P = lambda r, t, z=0: (r * cos(t), r * sin(t), z)
        with h.fino(1.2):
            for k in range(2): h.torno([(7.1, 14.8), (7.1, 16.5), (7.24, 16.55), (7.24, 16.95), (6.72, 17.)], 'rustico_h', n=24, filo=20, a=(180 * k, 180 * (k + 1)))
            h.torno([(6.72, 17.), (6.72, 17.35), (6.42, 17.4), (6.42, 17.52), (6.35, 17.55), (6.35, 18.3), (6.44, 18.33), (6.44, 18.42), (5.3, 18.44)], 'zocalo_h', n=48, filo=20)
            for t in T:   # pedestales
                with h.en(*P(6.1, t), t * 180 / pi): h.prisma(rect(-.3, -.32, .37, .32), 17.38, 18.44, 'zocalo_h')
        with h.fino(1.6):
            for i, t in enumerate(T):
                h.columna(*P(6., t)[:2], 18.43, 22.17, .235, 'tambor_h', n=10); u = t + radians(11.25); a, b = P(5.42, T[i]), P(5.42, T[(i + 1) % 16]); L = hypot(b[0] - a[0], b[1] - a[1])
                h.muro(a[:2], b[:2], 18.42, 22.2, 'oscuro_h', [dict(tipo='rect', u=L / 2, z=18.62, w=L - .46, h=3.3, prof=.22, fondo='cristal_h', marco=(.07, .03, 'bloque_h'))])
                with h.en(*P(5.42 * cos(radians(11.25)), u), u * 180 / pi + 90):
                    w = L - .46
                    for x in np.linspace(-w / 2, w / 2, 7)[1:-1]: h.caja(x - .015, .04, 18.62, x + .015, .07, 21.92, 'hierro', False)
                    for z in np.linspace(18.62, 21.92, 9)[1:-1]: h.caja(-w / 2, .035, z - .015, w / 2, .065, z + .015, 'hierro', base='hierro')
        with h.fino(1.3):
            h.torno([(5.4, 22.16), (6.22, 22.17), (6.22, 22.42), (6.27, 22.44), (6.27, 22.56), (6.2, 22.6), (6.2, 22.9), (6.3, 22.95)], 'fuste_h', n=48, filo=18); h.torno([(6.3, 22.95), (6.34, 23.06), (6.62, 23.16), (6.72, 23.22), (6.72, 23.36), (6.28, 23.44)], 'cornisa_h', n=48, filo=18)
            h.torno([(6.28, 23.44), (6.22, 23.5), (6.22, 24.2), (6.32, 24.24), (6.32, 24.32), (5.8, 24.36), (4.85, 24.36)], 'bloque_h', n=48, filo=18)
            for t in np.arange(96) * pi / 48:   # canecillos bajo la cornisa
                with h.en(*P(6.2, t, 22.97), t * 180 / pi): h.caja(0, -.07, 0, .2, .07, .08, 'fuste_h', False, 'fuste_h')
            h.repite(lambda: balaustre(h, .8, .12), [(*P(6.14, t + radians(22.5 * (j + .5 + .55 / 6) / 6.1 + 1.1))[:2], 24.34) for t in T for j in range(6)]); h.torno([(6.3, 25.12), (6.34, 25.16), (6.34, 25.36), (6.28, 25.42), (5.98, 25.42), (5.98, 25.12)], 'cornisa_h', n=32, filo=20); h.torno([(5.98, 25.12), (6.3, 25.12)], 'cornisa_h', n=32)
            for t in T:
                with h.en(*P(6.15, t), t * 180 / pi): h.prisma(rect(-.22, -.24, .22, .24), 24.3, 25.5, 'bloque_h')
            h.repite(lambda: h.torno([(.24, 0), (.24, .26), (.14, .32), (.12, .43), (.17, .5), (.26, .8), (.3, 1.1), (.3, 1.28), (.22, 1.36), (.15, 1.4), (.15, 1.46), (.19, 1.5), (.17, 1.58), (.06, 2.36), (0, 2.46)], 'balaustre_h', n=9), [(*P(6.15, t)[:2], 25.45) for t in T])
        with h.fino(1.):
            A = np.linspace(9, 73.4, 12); F = [(5. * cos(radians(a)), 23.5 + 5. * sin(radians(a))) for a in A]; [h.torno(F, 'domo_h', n=24, a=(180 * k, 180 * (k + 1)), filo=60) for k in range(2)]
        with h.fino(1.8):
            h.torno([(1.5, 28.2), (1.56, 28.32), (1.5, 28.46), (1.34, 28.5)], 'cornisa_h', n=22, filo=40); h.torno([(1.34, 28.5), (1.3, 28.62), (1.24, 28.68), (1.14, 28.74), (.99, 29.), (.91, 29.28), (.9, 29.47)], 'fuste_h', n=20, filo=40); h.torno([(.72, 29.4), (.72, 30.9)], 'oscuro_h', n=14)
            h.repite(lambda: h.torno([(.145, 0), (.14, 1.42)], 'fuste_h', n=6), [(*P(.745, 2 * pi * k / 16)[:2], 29.46) for k in range(16)])
            h.torno([(.9, 30.86), (.9, 30.95), (1.02, 31.), (1.06, 31.06), (1.06, 31.15), (.8, 31.18), (.77, 31.4), (.6, 31.44), (.57, 31.78), (.42, 31.84), (.4, 32.03), (.33, 32.08), (.33, 32.2), (.19, 32.24), (.19, 32.32), (.3, 32.46), (.35, 32.68), (.28, 32.76), (.18, 32.8), (.18, 32.93), (.31, 32.97), (.26, 33.35), (.05, 34.5), (.02, 34.55), (.02, 35.6)], 'moldura_h', n=14, filo=30)

def amarilla(h):
    """La cúpula amarilla del fondo, con dos bóvedas bajas a los lados."""
    with h.en(128.6, EJE), h.fino(.8):
        for x0, y0, x1, y1, z in ((-5.4, -16.4, 6., 10.8, 9.2), (-5.9, -5.9, 5.9, 5.9, 10.2)): h.caja(x0, y0, TE, x1, y1, z, 'cal_h', 'rojiza_h'); h.barrido(rect(x0, y0, x1, y1), [(0, z - .1), (.1, z - .06), (.1, z + .1), (-.2, z + .12), (-.2, z - .1)], 'cal2_h')
        h.torno([(5.3, 10.2), (5.3, 10.75), (5.05, 10.8), (4.95, 11.)] + [(4.95 * cos(radians(a)), 11. + 2.7 * sin(radians(a))) for a in np.linspace(5, 78, 9)], 'amarillo_h', n=32, filo=40)
        h.torno([(1.1, 13.55), (1.1, 13.75), (.82, 13.8), (.82, 14.9), (1., 14.95), (1., 15.1), (.86, 15.2), (.7, 15.6), (.4, 16.), (.12, 16.3), (.1, 16.7), (.04, 17.3)], 'amarillo_h', n=12, filo=30); [h.plano([(.83 * cos(t - .3), .83 * sin(t - .3), 13.95), (.83 * cos(t + .3), .83 * sin(t + .3), 13.95), (.83 * cos(t + .3), .83 * sin(t + .3), 14.75), (.83 * cos(t - .3), .83 * sin(t - .3), 14.75)], 'vidrio_h') for t in np.arange(4) * pi / 2]
        for y in (-12.6, 8.4): h.torno([(3.1 if y < 0 else 2.3, 0)] + [((3.1 if y < 0 else 2.3) * cos(radians(a)), 1.1 * sin(radians(a))) for a in np.linspace(12, 90, 7)], 'rojiza_h', 0, y, 9.2, n=20)

def afuera(h):
    """Los otros tres costados: cantera en la esquina, luego aplanado blanco con puertas y ventanas enmarcadas."""
    P = ESQ
    for i, piedra in ((0, (0, 7.4)), (1, None), (2, None)):
        a, b = P[i], P[i + 1]; L = hypot(b[0] - a[0], b[1] - a[1]); V = []
        if i == 0: V = [ventana(3.63, 1.5, 2.1, 1.7), *(ventana(u, 1.25, 2.5, 1.1, an=.26, prof=.25) for u in (25.6, 47.4, 101.7, 118.)), *(dict(tipo='rect', u=u, z=.15, w=1.7, h=3.3, prof=.3, fondo='puerta_h', marco=(.3, .06, 'marco_h')) for u in (66.6, 73., 136.))]
        else: V = [ventana(u, 1.25, 2.5, 1.1, an=.26, prof=.25) if k % 3 else dict(tipo='rect', u=u, z=.15, w=1.7, h=3.3, prof=.3, fondo='puerta_h', marco=(.3, .06, 'marco_h')) for k, u in enumerate(np.arange(9.5, L - 6, 11.8))]
        C = [0, 7.4, 36., 60., 84., 110., 140., L] if i == 0 else [L * k / 6 for k in range(7)]; t = lambda u: a if u == 0 else b if u == L else (a[0] + (b[0] - a[0]) * u / L, a[1] + (b[1] - a[1]) * u / L); e = 7.4 if i == 0 else 0
        with h.fino(.6):
            if e: h.muro(a, t(e), -.4, 7.05, 'sillar_h', [v for v in V if v['u'] < e])
            pared(h, t(e), b, -.4, 7.05, 'cal_h', [dict(v, u=v['u'] - e) for v in V if v['u'] > e], 26)
            for u0, u1 in zip(C, C[1:]):
                orilla(h, t(u0), t(u1), COR, 'moldura_h'); orilla(h, t(u0), t(u1), [(0, -.4), (.06, -.4), (.06, .62), (.02, .7), (-.01, .7)], 'rustico_h')
        with h.en(*a, 0, atan2(b[1] - a[1], b[0] - a[0]) * 180 / pi): h.repite(lambda: gargola(h, 1.1), [(u, 0, 7.32) for u in np.arange(6, L - 2, 5.8)])
    with h.en(3.63, -72.3, 1.7): jaula(h, 1.56, 2.16)

def plaza(h):
    """Lo que se levanta en la plaza: las astas, las dos tarimas redondas, los bolardos y los barandales de las escaleras al estacionamiento."""
    def asta(): h.torno([(.13, 0), (.13, .5), (.1, .55), (.05, 12.6), (0, 12.7)], 'negro', n=5); h.caja(-.55, -.03, 4.6, .55, .03, 4.66, 'negro', base='negro')
    h.repite(asta, [(x + (.9 if k % 2 else 0), y, 0, .95 + .1 * (i * 7 % 5) / 4) for y0 in (-71.4, 50.4) for k, y in enumerate((y0, y0 + 3.4, y0 + 6.6)) for i, x in enumerate(np.linspace(-38.4, -10.6, 11))])
    for s, (x, y) in enumerate(((-27.3, -27.9), (-27.3, 29.6))):
        h.torno([(5.7, 0), (5.7, .16), (5.1, .17), (5.1, .33), (4.5, .34), (4.5, .5), (0, .5)], 'tarima_h', x, y, n=36, filo=20)
        with h.en(x, y, .5, 40 + 170 * s): h.caja(-.8, -.35, 0, .8, .35, .5, 'bronce'); h.torno([(.32, .5), (.26, 1.1), (.34, 1.6), (.16, 1.9), (.2, 2.15), (0, 2.4)], 'bronce', n=8); h.barrido([(-1.6, 1.4), (-1.9, 2.2), (-1.2, 2.6), (-.7, 1.9)], [(0, 0), (.0, .5), (-.3, .55)], 'bronce')
        h.repite(lambda: h.torno([(.17, 0), (.17, .5), (.12, .58), (0, .62)], 'tarima_h', n=8), [(x + 7.2 * cos(t), y + 7.2 * sin(t), 0) for t in np.arange(12) * pi / 6])
    for y0, y1 in ((28.2, 36.8), (-42.7, -32.7)):
        c = [(-6.4, y0), (-3.7, y0), (-3.7, y1), (-6.4, y1)]; h.barrido(c, [(0, 0), (0, .16), (-.16, .16), (-.16, 0)], 'tarima_h'); q = [(x, y) for x, y in ((-6.3, y1 - .1), (-6.3, y0 + .1), (-3.8, y0 + .1), (-3.8, y1 - .1))]
        for z in (.55, .95): h.tubo([(x, y, z) for x, y in q], [.03] * 4, 'hierro', 5)
        h.repite(lambda: h.tubo([(0, 0, .1), (0, 0, .97)], [.03, .03], 'hierro', 5), [(x, y, 0) for x in (-6.3, -3.8) for y in np.linspace(y0 + .1, y1 - .1, 6)])
    h.repite(lambda: h.farola(0, 0, 5.2, 1, 'negro', 'farol'), [(x, y, 0) for x, y in ((10.4, -86.), (21., -89.), (42., -96.8), (52.4, -96.9), (68.7, -96.7), (61.3, -88.3), (29.8, -76.), (44.2, -75.4), (19.6, -75.), (101.8, -92.5), (103., -83.5), (-8., -56.), (-8., 47.), (-44., -8.), (-44., 14.))])

def suelo_cabanas(e):
    """La plaza de losas de cantera con su raya oscura y el jardín del sur, como estaban en las fotos de dron."""
    s, (PX, PY) = e['s'], e['centro']; az = np.random.default_rng(8)
    with s.en(CENTRO[0] - PX, CENTRO[1] - PY, 0, GIRO):
        s.tapa(rect(-56, -83, -.1, 76), .09, 'plaza_h'); s.tapa(rect(-16.95, -83, -16.15, 58), .096, 'raya_h')
        for _ in range(330): x, y = -55 + 37 * az.random(), -62 + 110 * az.random(); a, b = .5 + .35 * az.random(), .3; s.tapa(rect(x - a, y - b, x + a, y + b), .095, 'suelta_h')
        for x, y in ((-27.3, -27.9), (-27.3, 29.6)): s.tapa(circulo(x, y, 8.3, 48), .098, 'raya_h'); s.tapa(circulo(x, y, 8., 48), .1, 'plaza_h')
        for y0, y1 in ((28.2, 36.8), (-42.7, -32.7)): s.tapa(rect(-6.2, y0 + .2, -3.9, y1 - .2), .1, 'fosa_h')
        s.tapa([(0, -72.4), (0, -110), (128, -110), (128, -72.4)], .11, 'andador_h')
        A = [(8.1, -77.3), (8., -82.2), (16.4, -92.5), (23.5, -101.8), (48.2, -91.4), (55.5, -85.8), (54., -77.2)]; B = [(77.9, -76.8), (66.8, -81.2), (60.3, -87.7), (68.9, -97.4), (75.2, -105.5), (110.4, -98.), (119.1, -77.3)]; C = [(38., -112), (45., -103.8), (55., -93.8), (62.6, -101.5), (66., -112.)]
        for q in (A, B, C): q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]; s.tapa(q, .118, 'tierra_h'); e['orilla'](q, .2, .1, .15, 'guarnicion')
        s.tapa(rect(12.2, -82.9, 30.6, -78.1), .124, 'arena_h'); s.tapa([(69.2, -84.6), (76.5, -86.), (86., -79.6), (74., -77.8)], .124, 'arena_h'); s.tapa([(10.6, -85.4), (12.6, -87.9), (36., -87.4), (36., -85.)], .122, 'parda_h')
        for _ in range(70): q = (A, B)[_ % 2]; x, y = (9 + 44 * az.random(), -78 - 16 * az.random()) if _ % 2 == 0 else (66 + 46 * az.random(), -79 - 14 * az.random()); r = .7 + 1.6 * az.random(); s.tapa([(x + r * cos(t) * (1 + .4 * az.random()), y + .7 * r * sin(t) * (1 + .4 * az.random())) for t in np.arange(11) * 2 * pi / 11], .1195, 'seco_h') if y > (-82 - (x - 8) * .9 if _ % 2 == 0 and x < 24 else -92) else None
suelo_cabanas.quita = (740129736, 1153506472)

def modela(h):
    with h.en(0, 0, 0, GIRO):
        plaza(h)
        with h.fino(1.15): fachada(h)
        with h.fino(1.3): portico(h)
        with h.fino(.42): azoteas(h)
        with h.fino(.62): patios(h)
        corredores(h); capilla(h); espadana(h); portada(h); tambor(h); amarilla(h); afuera(h)

def suelo(s): s.tapa(rect(-300, -300, 400, 300), 0, 'plaza')
def lejos(h):
    with h.en(0, 0, 0, GIRO):
        F = rect(0, -72.3, 165.2, 72.1); h.prisma(F, 0, 8.2, 'v', False); J = [rect(*[p[k] for k in (0, 2, 1, 3)]) for p in PATIOS] + [rect(PRI[0], PRI[2], PRI[1], PRI[3]), rect(GRA[0], GRA[2], GRA[1], GRA[3])]
        H = [p[:4] for p in PATIOS] + [PRI, GRA]; X = sorted({0., 165.2} | {v for q in H for v in q[:2]}); Y = sorted({-72.3, 72.1} | {v for q in H for v in q[2:]})
        for x0, x1 in zip(X, X[1:]):
            y = Y[0]
            for a, b in zip(Y, Y[1:]):
                if any(q[0] < (x0 + x1) / 2 < q[1] and q[2] < (a + b) / 2 < q[3] for q in H):
                    if a > y: h.tapa(rect(x0, y, x1, a), 7.5, 'v')
                    y = b
            if Y[-1] > y: h.tapa(rect(x0, y, x1, Y[-1]), 7.5, 'v')
        for q in H: r = rect(q[0], q[2], q[1], q[3]); h.barrido(r[::-1], [(0, .2), (0, 7.6)], 'v'); h.tapa(r, .2, 'v')
        for q in PATIOS: [h.torno([(a * .16, a * .4), (a * .36, a * .58), (a * .36, a * .76), (a * .14, a * .92)], 'v', x, y, 0, n=7) for x, y, a in q[5] if a > 7]
        with h.en(0, EJE):
            h.prisma(CAP, 7, 16.3, 'v', False); h.tapa(CAP, 15.4, 'v'); h.plano([(-.4, 9.4, 7.4), (-.4, -9.4, 7.4), (-.4, 0, 11.2)], 'v'); h.plano([(.8, -9.4, 7.4), (.8, 9.4, 7.4), (.8, 0, 11.2)], 'v'); [h.plano([(-.4, s * 9.4, 7.4), (.8, s * 9.4, 7.4), (.8, 0, 11.2), (-.4, 0, 11.2)][::s], 'v') for s in (1, -1)]
            h.prisma(rect(43.4, -4.2, 44.3, 4.2), 7, 11, 'v'); h.prisma(rect(43.6, -1.4, 44.3, 1.4), 11, 15.2, 'v')
            h.torno([(7.1, 15), (7.1, 17), (6.35, 17.2), (6.35, 18.4), (5.7, 18.5), (5.7, 22.1), (6.5, 22.3), (6.6, 23.4), (6.2, 23.6), (6.2, 25.5), (5., 25.5), (4.5, 26.1), (3., 27.8), (1.4, 28.4), (1., 29.4), (.95, 31.2), (.4, 32.1), (.05, 34)], 'v', 60, 0, n=16); h.prisma(rect(123, -16, 134.6, 10.8), 7, 9.4, 'v'); h.torno([(5.2, 9.4), (5.2, 10.8), (4.4, 12.4), (2.4, 13.5), (.9, 13.9), (.8, 15.2), (.05, 17)], 'v', 128.6, 0, n=12)
