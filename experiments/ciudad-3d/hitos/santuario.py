"""El Santuario del Sagrado Corazón de Jesús, en la Plaza Cihualpilli de Tonalá.
Planta: OpenStreetMap y satélite. La fachada se midió en dos fotos de Commons con sus cámaras resueltas (la base mide unos 12 m en el satélite: de ahí sale la escala). De los costados y la espalda no hay foto: van lisos.
Marco: x a la derecha de quien ve la fachada (norte), y hacia adentro (poniente) desde su paño, z desde el atrio."""
from math import cos, hypot, pi, radians, sin, sqrt
from math import atan2
import numpy as np
import casas_t as ct
from kit import circulo, rect, vano, bisel
CENTRO, GIRO = (11105.2, -4952.0), 75.5
def _r(p): a = radians(GIRO); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
def _v(ojo, mira, f, tam=(1000, 1504), giro=0): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=0)
VISTAS = {'foto1': _v((.7, -17.4, 1.6), (-2.5, 39.4, 20.8), 45.2, giro=1.4), 'foto2': _v((.6, -17.2, 1.6), (-2.1, 39.6, 20.5), 45.3, giro=1.3), 'nicho': _v((-3.3, -5, 1.7), (-3.8, 0, 2.6), 42, (900, 1100)), 'nicho2': _v((3.3, -5, 1.7), (3.8, 0, 2.6), 42, (900, 1100)), 'torres': _v((.7, -17.4, 1.6), (0, 1, 13.6), 30, (1200, 800)), 'portal': _v((.5, -13, 2.6), (0, 0, 3.4), 50, (1200, 1100)),
    'aire': _v((-32, -40, 34), (0, 14, 5), 46, (1300, 900)), 'atras': _v((36, 66, 30), (0, 20, 6), 50, (1300, 900)), 'lado': _v((-24, -16, 2), (-2, 4, 7), 52, (1200, 1000))}
LUCES = [((x, -7.5, .5), (x * .9, 0, 6.5), (1., .8, .52), 1500, 84) for x in (-5.2, 5.2)] + [((0, -8.5, .5), (0, 0, 5), (1., .84, .6), 1500, 80)] + [((x, -1.6, 9.2), (x, .8, 14.5), (.96, .95, 1.), 420, 100) for x in (-3.8, 0, 3.8)] + [((x, 1.1, 9.6), (x, 1.1, 13), (1., .74, .45), 60, 130) for x in (-3.8, 0, 3.8)]
LUCES = [(_r(a), _r(b), *c) for a, b, *c in LUCES]
LUCES += [(_r((x, y, 6.5)), _r((x, y, 0)), (1., .76, .45), 900, 130) for x, y in ((0, -7), (-7, -12), (8, -14))]   # el charco de luz del atrio
LUCES += [(_r((-10.6, 17.6, .4)), _r((-6.2, 17.6, 4.)), (1., .78, .48), 260, 95), (_r((-10.5, 8, .3)), _r((-6.2, 8, 5.)), (1., .8, .52), 160, 80)] + [(_r((x, -1.5, .9)), _r((x, .2, 2.6)), (1., .8, .52), 90, 70) for x in (-3.9, 3.9)] + [(_r((0, -3.4, 5.6)), _r((0, -4.4, 0)), (1., .74, .42), 420, 120)]
RELLENO = [(_r((-.35, 1., -.45)), 1.5, (1., .97, .92))]   # la fachada ve al oriente y el sol del mapa está al surponiente
XT = 3.8   # el eje de las torres de los lados

def materiales(mt):
    mt.liso('amarillo_sc', '#f3da9c', '#ecd08c', mancha=.1, sucio=.3, veta=.1, bump=.05, grano=.05); mt.liso('blanco_sc', '#eef0f1', '#e4e6e7', mancha=.08, sucio=.34, veta=.09, bump=.06, grano=.05); mt.piedra('zocalo_sc', '#948a80', '#7f766d', '#6b635b', .5, .86, .014, .32, .3, .5, .2, .35, '#a5907c', mota='#6e665f', cuanta=.14)
    mt.liso('cantera_sc', '#8b7d72', '#73665c', mancha=.35, sucio=.5, veta=.3, bump=.25); mt.piedra('fuste_sc', '#a0948a', '#83786e', '#6a5f56', .62, 4., .012, .3, .2, .4, .2, .3, mota='#5d534b', cuanta=.45); mt.liso('santo_sc', '#d8c6b2', '#bfa993', mancha=.35, sucio=.8, veta=.25, bump=.1)
    mt.piedra('puerta_sc', '#6d2f26', '#632920', '#421a14', 4., .16, .012, .2, .2, .4, .1, .2); mt.liso('hueco_sc', '#17110f', '#0f0c0b', luz='#ffb866', brillo=.35); mt.vidrio('vitral_sc', '#26282c', '#ffb45a', .9, .022, '#121314', .28); mt.liso('fierro_sc', '#1d1c1c', '#282625', bump=0, sucio=.2); mt.liso('letra_sc', '#e9ecee', bump=0, sucio=.1); mt.liso('campana_sc', '#a98a4c', '#8a6d38', mancha=.3, bump=.05)
    mt.liso('techo_sc', '#bb7a63', '#a4634e', mancha=.45, sucio=.5, veta=0, bump=.05); mt.liso('sombra_sc', '#6a6c70', '#5c5e62', sucio=.5); mt.liso('yugo_sc', '#8a7152', '#6d563c', mancha=.4, veta=.5, bump=.2); mt.liso('oro_sc', '#b8923f', bump=0)

def oj(a, sube): return dict(w=2 * a, f=(sube * sube + a * a) / (2 * a) / (2 * a))   # ojiva de medio ancho a que sube tanto desde el arranque
def ojiva(a, z0, sube, z1, n=16, u=0): return vano('ojival', u, z0, 2 * a, z1 - z0, n, oj(a, sube)['f'])
def anillo(h, fuera, dentro, y0, y1, mat, canto=None):   # placa con hueco; los dos contornos bajan hasta el mismo piso
    d = [(x, max(z, fuera[0][1] + .002)) for x, z in dentro]; h.plano([(x, y0, z) for x, z in fuera], mat, [[(x, y0, z) for x, z in d]]); q = d + d[:1]; h._faja([(x, y0, z) for x, z in q[1:]], [(x, y1, z) for x, z in q[1:]], canto or mat)
def marco(h, x, a, z0, sube, z1, an, sale, mat='blanco_sc', y=0, n=16): c = ojiva(a, z0, sube, z1, n, x); h.moldura([(u, y, z) for u, z in c[1:] + c[:1]], (0, -1, 0), [(0, 0), (0, sale), (an * .55, sale), (an * .6, sale * .55), (an, sale * .5), (an, 0)], mat)

def capitel(h):   # el de cantera de las pilastras: hojas, volutas, tramo liso y la corona que se abre
    b = lambda w, s: [(-w, 0), (-w, -s), (w, -s), (w, 0)]; C = 'cantera_sc'
    h.barrido(b(.36, .3), [(0, 7.15), (.05, 7.17), (.05, 7.23), (.01, 7.25), (.04, 7.5), (.1, 7.66), (.13, 7.7), (.13, 7.8), (0, 7.81)], C, cerrado=False)
    with h.fino(1.2):
        h.repite(lambda: h.malla([[(-.07, 0, 0), (0, -.045, 0), (.07, 0, 0)], [(-.08, -.03, .13), (0, -.085, .14), (.08, -.03, .13)], [(-.05, -.09, .23), (0, -.15, .24), (.05, -.09, .23)], [(-.02, -.12, .18), (0, -.15, .17), (.02, -.12, .18)]], C), [(x, -.34, 7.26) for x in (-.29, -.1, .1, .29)])
        for s in (-1, 1): h.repite(lambda: voluta(h, C), [(s * .31, -.44, 7.6)])
    h.barrido(b(.29, .24), [(0, 7.8), (0, 7.98), (.05, 8.), (.05, 8.06), (0, 8.09), (0, 8.3)], C, cerrado=False)
    h.barrido(b(.33, .28), [(0, 8.3), (.04, 8.34), (.04, 8.4), (.1, 8.46), (.12, 8.6), (.2, 8.62), (.2, 8.7), (.3, 8.82), (.42, 8.98), (.47, 9.), (.47, 9.13), (0, 9.15)], C, cerrado=False)
def voluta(h, C):
    F = [[(r * cos(t), e, r * sin(t)) for t in [2 * pi * k / 10 for k in range(11)]] for r, e in ((.13, .12), (.13, 0), (.095, -.01), (.09, .025), (.05, .025), (.045, -.02), (0, -.03))]; h.malla(F, C, cerrada=True)

def guia(h, m, g):   # la guía apretada y dispareja que sube por las dos orillas del frontón; el centro queda liso
    az = np.random.default_rng(3 + g)
    for s in (-1, 1):
        z = 14.92
        while z < 16.6:
            u = (16.92 - z) / 2.07 * .72; libre = u - (.26 if z < 15.62 else .0)
            for d in ((.055, .15) if libre > .17 else (.05,)) if libre > .08 else ():
                if az.random() < .1: continue
                x, zz = s * (u - d - az.uniform(0, .035)), z + az.uniform(-.03, .03); a = atan2(2.07, -.72 * s) + s * (az.uniform(.5, 1.2) if az.random() < .55 else -az.uniform(.2, .8)); l = az.uniform(.09, .15) * (1 if d < .1 else .8); w = l * az.uniform(.24, .36); e = az.uniform(.014, .03); c, q = cos(a), sin(a); cu = az.uniform(-.5, .5)
                pt = lambda t, k, sal: (x + l * (c * (t - .5) - q * (k * w + cu * w * (2 * t - 1) ** 2)), .058 - sal, zz + l * (q * (t - .5)) + c * (k * w + cu * w * (2 * t - 1) ** 2))
                F = [[pt(t, -k, .0), pt(t, 0, e * v), pt(t, k, .0)] for t, k, v in ((0, .15, .4), (.35, 1., 1.), (.7, .7, .8), (1., .05, .2))]; h.malla(F, m)
                if az.random() < .3: h.bulto(x + s * -.05, .045, zz + .02, .026, .018, .026, m, 5, 3)
            z += az.uniform(.05, .085)
def torre(h, medio):
    B = 'blanco_sc'; w = 1.03; p = 1.15   # medio ancho y fondo
    a, z0, z1 = .5, 9.0, 13.2; cont = rect(-w, z0, w, z1); hu = ojiva(a, z0 + .001, 1.05, 12.72)
    for y, e in ((0, 0), (p, 1)):
        with h.en(0, y, 0, 180 * e): h.plano([(x, 0, z) for x, z in cont], B, [[(x, 0, z) for x, z in hu]]); [h.pilastra((s * .85 - .18, 0), (s * .85 + .18, 0), z0, 13.02, .07, B, 0, 0) for s in (-1, 1)]; marco(h, 0, a, z0, 1.05, 12.72, .1, .04)
    q = hu[1:] + hu[:1]; h._faja([(x, 0, z) for x, z in q], [(x, p, z) for x, z in q], B); [h.plano(c, B) for c in ([(w, 0, z0), (w, p, z0), (w, p, z1), (w, 0, z1)], [(-w, p, z0), (-w, 0, z0), (-w, 0, z1), (-w, p, z1)])]
    c = rect(-w, 0, w, p); h.barrido(c, [(0, 13.0), (.1, 13.04), (.1, 13.12), (.13, 13.14), (.13, 13.22), (.0, 13.24)], B); h.barrido(c, [(0, 13.24), (.03, 13.5), (.1, 13.8), (.2, 14.0), (.27, 14.03), (.27, 14.17), (0, 14.2)], B)
    # la banda de hojas con sus tres huecos
    for g, L, y in ((0, w, 0), (180, w, p)):
        with h.en(0, y, 0, g):
            for x in (-.52, 0, .52): h.malla([[(x + r * cos(t), -.075 - .09 * (sin(t) * r / .25 + .3) + d, 13.6 + 1.45 * r * sin(t)) for t in [2 * pi * k / 12 for k in range(13)]] for r, d in ((.17, .0), (.13, -.015), (.12, .02))], B, cerrada=True); h.plano([(x + .125 * cos(2 * pi * k / 12), -.075 - .09 * (sin(2 * pi * k / 12) * .5 + .3) - .004, 13.6 + .185 * sin(2 * pi * k / 12)) for k in range(12)], 'sombra_sc')
            def hoja():   # acanto: dos hojas que suben y se abren en voluta
                f = lambda z: -.02 - .3 * max(0, z - .1) ** 1.6
                for e in (-1, 1):
                    F = []
                    for k in range(7): t = k / 6; x = e * (.03 + .035 * sin(pi * t) + .075 * t ** 3); z = .68 * t; w = .062 * sin(pi * (.2 + .72 * t)) * (1.25 if k % 2 else .85); y = f(z); F.append([(x - w, y, z - .02), (x - e * w * .1, y - .05, z), (x + w, y - .008, z - .045)])
                    h.malla(F, B); h.bulto(e * .115, f(.66) - .035, .655, .05, .045, .045, B, 7, 4)
                h.bulto(0, f(.6) - .03, .64, .045, .04, .05, B, 6, 4); h.bulto(0, -.03, .05, .06, .035, .07, B, 6, 4)
            h.repite(hoja, [(x, -.01, 13.28) for x in (-.86, -.26, .26, .86)])
    h.prisma(rect(-w - .02, -.02, w + .02, p + .02), 14.18, 14.52, B); h.barrido(rect(-w - .02, -.02, w + .02, p + .02), [(0, 14.52), (.05, 14.55), (.05, 14.66), (-.04, 14.7)], B); h.tapa(rect(-w, 0, w, p), 14.69, B)
    # el frontón: triángulo con orilla, relieve de hojas y su ventanita
    t = [(-1., 14.69), (1., 14.69), (.09, 17.22), (-.09, 17.22)]; v = ojiva(.2, 14.9, .5, 15.75, 10); ti = [(-.72, 14.85), (.72, 14.85), (.0, 16.92)]; y0, y1 = .28, .87
    for y, g in ((y0, 0), (y1, 180)):
        with h.en(0, y, 0, g): h.plano([(x, 0, z) for x, z in t], B, [[(x, 0, z) for x, z in ti]]); q = ti + ti[:1]; h._faja([(x, 0, z) for x, z in q], [(x, .06, z) for x, z in q], B); h.plano([(x, .06, z) for x, z in ti], B, [[(x, .06, z) for x, z in v]]); guia(h, B, g)
    q = v + v[:1]; h._faja([(x, y0 + .06, z) for x, z in q], [(x, y1 - .06, z) for x, z in q], B); q = t[1:] + t[:1]; h._faja([(x, y0, z) for x, z in q[::-1]], [(x, y1, z) for x, z in q[::-1]], B)
    y = (y0 + y1) / 2; h.torno([(.13, 0), (.1, .07), (.12, .2), (.2, .33), (.17, .36), (.05, .42), (0, .43)], B, 0, y, 17.2, n=8, filo=30)
    # la cruz de varilla con sus rayos
    with h.en(0, y, 18.66):
        F = 'fierro_sc'; h.tubo([(0, 0, -.95), (0, 0, 0)], .022, F, 5, False); h.tubo([(0, 0, .6), (0, 0, 1.35 if medio else .82)], .012, F, 4, False)
        for k in range(4):
            a = pi / 2 * k; r = lambda u, v: (u * cos(a) - v * sin(a), 0, u * sin(a) + v * cos(a)); h.tubo([r(.1, .03), r(.6, .17), r(.63, 0), r(.6, -.17), r(.1, -.03)], .017, F, 5, False); [h.tubo([r(.1, s * .012), r(.61, s * .07)], .008, F, 3, False) for s in (-1, 1)]
            for d in (.35, .8, 1.2): h.tubo([(.1 * cos(a + d), 0, .1 * sin(a + d)), (.27 * cos(a + d), 0, .27 * sin(a + d))], .008, F, 3, False)
        h.malla([[(r * cos(t), e, r * sin(t)) for t in [2 * pi * k / 10 for k in range(11)]] for r, e in ((.1, .02), (.1, -.03), (.06, -.04), (.055, -.01), (0, -.02))], F, cerrada=True)
    # la campana en su viga
    zc = 10.78 if medio else 11.
    h.torno([(.3, 0), (.31, .03), (.25, .1), (.2, .22), (.17, .36), (.13, .43), (.05, .46), (.04, .5), (0, .51)], 'campana_sc', 0, p / 2, zc, n=14, filo=30); h.tapa(circulo(0, p / 2, .29, 14), zc + .05, 'hueco_sc', abajo=True); h.bola(0, p / 2, zc - .12, .055, 'fierro_sc', 6, 4)
    if medio: h.losa([(-.28, 11.08), (.28, 11.08), (.3, 11.4), (.24, 11.56), (.17, 11.6), (.1, 11.72), (-.1, 11.72), (-.17, 11.6), (-.24, 11.56), (-.3, 11.4)], p / 2 - .09, p / 2 + .09, 'yugo_sc'); [h.caja(s * .42 - .04, p / 2 - .05, 9., s * .42 + .04, p / 2 + .05, 11.2, 'fierro_sc') for s in (-1, 1)]; h.caja(-.42, p / 2 - .04, 11.12, .42, p / 2 + .04, 11.2, 'fierro_sc', base='fierro_sc')
    else: h.caja(-.46, p / 2 - .05, 11.85, .46, p / 2 + .05, 11.98, 'fierro_sc', base='fierro_sc'); h.tubo([(0, p / 2, zc + .5), (0, p / 2, 11.87)], .025, 'fierro_sc', 5, False)
    if medio:
        for s in (-1, 1): x = s * 1.24; c = rect(x - .2, .15, x + .2, p - .15); h.prisma(c, z0, 11.9, B); h.barrido(c, [(0, 11.84), (.05, 11.88), (.05, 11.96), (0, 11.98)], B); h.tapa(c, 11.97, B); h.plano([(x - .2, .15, 11.97), (x + .2, .15, 11.97), (x, p / 2, 13.4)], B); h.plano([(x + .2, p - .15, 11.97), (x - .2, p - .15, 11.97), (x, p / 2, 13.4)], B); h.plano([(x + .2, .15, 11.97), (x + .2, p - .15, 11.97), (x, p / 2, 13.4)], B); h.plano([(x - .2, p - .15, 11.97), (x - .2, .15, 11.97), (x, p / 2, 13.4)], B)

def pinaculo(h, w, alto):   # sobre las pilastras: fuste, faldón ondulado y aguja
    B = 'blanco_sc'; c = rect(-w, -w, w, w); h.prisma(c, 0, 1.12, B, tapa=False); n = 40; F = []
    for f, z, o in ((1., 1.08, .0), (1.2, 1.1, 1.), (1.24, 1.2, 1.), (1.0, 1.42, .3), (.84, 1.5, 0)):
        f_ = []
        for k in range(n + 1): t = k % n / (n / 4); i = int(t); u = 2 * (t - i) - 1; X, Y = ((u, -1), (1, u), (-u, 1), (-1, -u))[i]; f_.append((X * w * f, Y * w * f, z + o * .05 * abs(sin(u * pi * 1.5)) - (.05 if o == 1. else 0)))
        F.append(f_)
    h.malla(F, B, suave=False); h.piramide(0, 0, 1.48, w * 1.7, alto - 1.6, B, punta=.035); h.bola(0, 0, alto - .17, .08, B, 6, 4)

def lateral(h, s):   # la calle de cada lado: nicho con su santo entre columnas, repisa y ventana
    B, A = 'blanco_sc', 'amarillo_sc'; xc = s * 3.8
    # columnas de piedra
    for x in (xc - .82, xc + .82):
        with h.en(x, -.36, 1.05): h.torno([(.25, 0), (.25, .08), (.21, .1), (.24, .16), (.2, .22), (.175, .26), (.175, 1.4), (.155, 2.42), (.18, 2.45), (.18, 2.49), (.155, 2.51), (.155, 2.7), (.18, 2.86), (.25, 2.9), (.25, 2.99), (0, 2.99)], 'fuste_sc', n=14, filo=30); h.caja(-.25, -.25, -.01, .25, .25, .05, 'fuste_sc')
        def hojas():
            for z, r, n, o in ((0, .155, 10, 0), (.16, .165, 10, .5)):
                for k in range(n):
                    a = 2 * pi * (k + o) / n; p = lambda u, d, zz: ((r + d) * cos(a) - u * sin(a), (r + d) * sin(a) + u * cos(a), z + zz); h.malla([[p(-.04, 0, 0), p(0, .015, 0), p(.04, 0, 0)], [p(-.045, .015, .12), p(0, .035, .13), p(.045, .015, .12)], [p(-.02, .06, .19), p(0, .07, .18), p(.02, .06, .19)]], 'fuste_sc')
        with h.fino(1.3): h.repite(hojas, [(x, -.36, 3.55)])
        h.pilastra((x - .2, 0), (x + .2, 0), 1.05, 4.04, .1, B, .18, .22, .05)
    # entablamento, tablero amarillo con sus dos bloques y la repisa de la ventana
    x0, x1 = xc - 1.29, xc + 1.29; c = [(x0, 0), (x0, -.5), (x1, -.5), (x1, 0)]
    h.barrido(c, [(-.5, 4.04), (0, 4.04), (0, 4.12), (.05, 4.16), (.05, 4.25), (.1, 4.28), (.1, 4.35), (-.1, 4.37)], B, cerrado=False); q = [(x0, 0), (x0, -.3), (x1, -.3), (x1, 0)]; h.barrido(q, [(0, 4.34), (0, 4.67)], A, cerrado=False, tapas=False); [h.caja(x - .17, -.42, 4.34, x + .17, -.28, 4.68, B) for x in (xc - .82, xc + .82)]; h.barrido(q, [(0, 4.64), (.08, 4.67), (.08, 4.73), (.17, 4.78), (.17, 4.88), (-.3, 4.91)], B, cerrado=False)
    # el nicho y la ventana ya vienen huecos en el muro
    marco(h, xc, .4, 1.06, .72, 3.62, .15, .07, n=12); marco(h, xc, .44, 4.9, .84, 6.93, .44, .12, n=18)
    with h.en(xc, -.3, 1.05):
        h.barrido(rect(-.33, -.2, .33, .26), [(0, 0), (0, .15), (-.05, .17)], 'santo_sc'); h.torno([(.26, .15), (.31, .2), (.34, .28), (.33, .36), (.29, .42), (.29, .46)], 'cantera_sc', 0, .02, 0, n=16, filo=40); h.barrido(rect(-.36, -.24, .36, .3), [(0, .44), (.06, .5), (.07, .54), (.07, .63), (0, .64)], 'santo_sc'); h.tapa(rect(-.4, -.28, .4, .34), .635, 'santo_sc')
    with h.en(xc, -.28, 1.685, 0, 1.6): santo(h, s)

def santo(h, s):   # de cantera: túnica y manto con pliegues hondos, pelo largo; el de la izquierda lleva un libro, el otro barba y su vara
    M = 'santo_sc'; A = [2 * pi * k / 44 for k in range(45)]; F = []
    for z, rx, ry, a in ((0, .19, .14, .17), (.03, .185, .135, .19), (.15, .165, .125, .19), (.3, .15, .115, .16), (.44, .14, .108, .12), (.55, .132, .1, .09), (.65, .128, .092, .07), (.74, .135, .088, .05), (.79, .128, .08, .03), (.825, .095, .062, .01), (.85, .045, .045, 0), (.885, .036, .04, 0)):
        cad = .022 * s * sin(pi * min(z, .8) / .8); F.append([((rx * (1 + a * (abs(sin(3.5 * t + 1.7 * z * s)) * 1.5 - .9))) * cos(t) + cad, ry * (1 + a * (abs(sin(3.5 * t + 1.7 * z * s)) * 1.5 - .9)) * sin(t), z) for t in A])
    h.malla(F, M, cerrada=True)
    # el manto, que cruza del hombro a la cadera y cae de un lado
    h.malla([[(x + s * o, y - d, z) for x, y, z, d in q] for o, q in ((0, [(-s * .15, -.04, .56, 0), (-s * .1, -.105, .6, .02), (0, -.12, .68, .02), (s * .1, -.09, .76, .015), (s * .14, -.01, .8, 0)]), (.004, [(-s * .165, -.05, .47, .01), (-s * .11, -.125, .5, .035), (0, -.135, .585, .035), (s * .115, -.1, .68, .03), (s * .165, -.01, .72, .01)]), (.008, [(-s * .175, -.045, .42, 0), (-s * .1, -.12, .43, .01), (0, -.125, .5, .015), (s * .125, -.095, .6, .02), (s * .175, -.01, .64, .0)]), (.01, [(-s * .16, -.03, .4, 0), (-s * .1, -.1, .41, 0), (0, -.1, .48, 0), (s * .12, -.08, .57, 0), (s * .16, 0, .6, 0)]))][:: 1 if s > 0 else -1], M)
    for x, w in ((s * .13, .05), (s * .175, .045)): h.malla([[(x + w * cos(t), .0 - .055 * sin(t) - .02, z) for t in [2 * pi * k / 8 for k in range(9)]][::-1] for z in (.02, .3, .62)] + [[(x * .9, -.02, .7)] * 9], M, cerrada=True)
    for q in (-1, 1):   # brazos con manga ancha que cuelga
        h.tubo([(q * .115, .0, .785), (q * .16, -.02, .7), (q * .155, -.065, .61), (q * .1, -.13, .625), (q * .04, -.16, .645)], [.048, .05, .055, .045, .024], M, n=8); h.malla([[(q * .13 + a * .045, -.085 + b * .05, z) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, 0))] for z in (.46, .53, .62)] , M, cerrada=True); h.bulto(q * .03, -.168, .65, .024, .02, .02, M, 6, 4)
    # la cabeza
    h.bulto(0, -.018, .93, .043, .05, .06, M, 14, 9); h.bulto(0, .008, .945, .056, .054, .055, M, 12, 7); h.malla([[(0, -.066, .955), (0, -.066, .955), (0, -.066, .955)], [(-.009, -.064, .925), (0, -.08, .922), (.009, -.064, .925)], [(-.006, -.064, .918), (0, -.066, .915), (.006, -.064, .918)]], M)
    for q in (-1, 1): h.tubo([(q * .035, -.01, .975), (q * .053, -.005, .93), (q * .055, .005, .88), (q * .045, .01, .835)], [.018, .022, .022, .012], M, n=6); h.bulto(q * .019, -.059, .945, .012, .008, .005, M, 6, 4)
    if s > 0: h.bulto(0, -.05, .885, .03, .026, .04, M, 9, 6); h.tubo([(.09, -.17, .3), (.09, -.17, .84), (.12, -.17, .9), (.155, -.17, .88), (.155, -.17, .84)], .008, 'fierro_sc', 6)
    else: h.caja(-.075, -.235, .655, .075, -.13, .685, M, base=M); h.tubo([(0, -.17, .6), (0, -.16, .45)], [.02, .012], M, n=6)

def portal(h):
    B, A = 'blanco_sc', 'amarillo_sc'; y1, y2, y3 = .16, .5, .8
    a1 = ojiva(1.94, 0, 2.95, 6.36, 24); a2 = ojiva(1.86, 0, 2.85, 6.22, 24); a3 = ojiva(1.56, 0, 2.45, 5.76, 24); a4 = ojiva(1.48, 0, 2.36, 5.62, 24); a5 = ojiva(1.09, 0, 1.48, 4.57, 20)
    anillo(h, a1, a2, y1, y1 + .02, A); anillo(h, a2, a3, y1 - .06, y2, B, canto=A); anillo(h, a3, a4, y2, y2 + .02, A); anillo(h, a4, a5, y2 - .05, y3 + .1, B)
    # impostas y bases de piedra de cada escalón
    for s in (-1, 1):
        for x0, x1, y in ((1.56, 1.86, y1 - .06), (1.09, 1.48, y2 - .05)):
            a, b = sorted((s * x0, s * x1)); h.barrido([(a, y + .05), (a, y), (b, y), (b, y + .05)], [(0, 3.26), (.05, 3.3), (.05, 3.4), (.09, 3.42), (.09, 3.48), (0, 3.5)], B, cerrado=False); h.barrido([(a, y + .3), (a, y - .02), (b, y - .02), (b, y + .3)], [(.05, 0), (.05, .1), (.02, .16), (.02, .5), (.0, .52), (0, 1.02), (-.02, 1.02)], 'zocalo_sc', cerrado=False)
        a, b = sorted((s * 1.09, s * 1.02)); h.caja(a, y2 - .04, 0, b, y3, 1.9, 'zocalo_sc')
    # la moldura de afuera, que remata en conopio
    n = 14; fuera = [(1.94 + .27, 3.4)]
    for k in range(1, n + 1): t = k / n; e = ojiva(2.21, 0, 2.95, 6.36, 2 * n); fuera.append(e[2 + int(round(t * .80 * n))] if t < .999 else fuera[-1])
    fuera = [q for i, q in enumerate(fuera) if i == 0 or q != fuera[i - 1]]; x, z = fuera[-1]; fuera += [(x * (1 - k / 7) ** 1.55 + .05 * (k / 7), z + (7.4 - z) * (k / 7) ** 1.35) for k in range(1, 8)]; co = [(-x, z) for x, z in fuera[::-1]]; dentro = [q for q in ojiva(1.94, 0, 2.95, 6.36, 24) if q[1] >= 3.39]; dentro = [(1.94, 3.4)] + dentro[0:] + [(-1.94, 3.4)]
    d2 = []; [d2.append(q) for q in dentro if not d2 or hypot(q[0] - d2[-1][0], q[1] - d2[-1][1]) > .01]; cont = fuera + co[1:] + d2[::-1]
    h.plano([(x, -.32, z) for x, z in cont], B); [h._faja([(x, -.32, z) for x, z in q], [(x, y, z) for x, z in q], B) for q, y in ((fuera[::-1], 0), (co[::-1], 0), (d2, y1))]
    h.torno([(.05, 0), (.07, .08), (.03, .18), (0, .22)], B, 0, -.2, 7.36, n=6); h.bulto(0, -.33, 6.78, .1, .05, .13, B, 8, 5); [h.bulto(s * .1, -.33, 6.68, .09, .05, .07, B, 8, 5, 0) for s in (-1, 1)]
    for s in (-1, 1):   # contrafuertes con su tracería y su aguja sobre la pilastra
        with h.en(s * 2.17, -.32):
            q = [(-.23, .3), (-.23, -.06), (.23, -.06), (.23, .3)]; h.barrido(q, [(0, 1.02), (0, 3.3)], B, cerrado=False, tapas=False); h.barrido(q, [(0, 3.28), (.05, 3.32), (.05, 3.42), (.09, 3.44), (.09, 3.52), (0, 3.55)], B, cerrado=False); h.barrido(q, [(.08, 0), (.08, .12), (.04, .2), (.04, .52), (.0, .55), (0, 1.02)], 'zocalo_sc', cerrado=False)
            c = [(-.2, 3.5), (.2, 3.5), (.2, 5.35), (.0, 5.72), (-.2, 5.35)]; v = [ojiva(.05, 3.66, .1, 4.95, 6, x) for x in (-.09, .09)]; h.losa(c, -.04, .3, B, atras=False, huecos=v); [h.plano([(x, .0, z) for x, z in q], B) for q in v]; h.repite(lambda: h.bulto(0, 0, 0, .05, .04, .07, B, 6, 4), [(-.09, -.05, 5.1), (.09, -.05, 5.1), (0, -.05, 5.3), (0, -.05, 4.4), (0, -.05, 3.9)])
            h.plano([(-.1, .0, 5.6), (.1, .0, 5.6), (.0, .0, 6.75)], B); h.plano([(-.1, .0, 5.6), (0, 0, 6.75), (0, .06, 6.75), (-.1, .06, 5.6)], B); h.plano([(.1, .06, 5.6), (0, .06, 6.75), (0, 0, 6.75), (.1, 0, 5.6)], B)
    # la puerta, con el postigo doble abierto
    P = 'puerta_sc'; p0 = ojiva(1.09, 0, 1.48, 4.57, 20); po = [(-.72, .03), (.72, .03), (.72, 1.75)] + [(.72 - .72 * (k / 5) ** 1.5, 1.75 + .85 * (k / 5) ** .75) for k in range(1, 5)]
    a = [(.37 + .35 * cos(t), 1.75 + .95 * sin(t)) for t in [pi * k / 10 for k in range(1, 10)]]; po = [(-.72, .03), (.72, .03), (.72, 1.75)] + a + [(.02, 1.62), (-.02, 1.62)] + [(-x, z) for x, z in a[::-1]] + [(-.72, 1.75)]
    h.plano([(x, y3, z) for x, z in p0], P, [[(x, y3, z) for x, z in po]]); q = po + po[:1]; h._faja([(x, y3, z) for x, z in q], [(x, y3 + .1, z) for x, z in q], P); h.plano([(x, y3 + 1.4, z) for x, z in rect(-1.2, 0, 1.2, 3.)], 'hueco_sc'); h.plano([(-.8, y3 + .1, .0), (-.8, y3 + .1, 3.), (-.8, y3 + 1.4, 3.), (-.8, y3 + 1.4, 0)], 'hueco_sc'); h.plano([(.8, y3 + 1.4, 0), (.8, y3 + 1.4, 3.), (.8, y3 + .1, 3.), (.8, y3 + .1, 0)], 'hueco_sc'); h.plano([(-.8, y3 + .1, .01), (.8, y3 + .1, .01), (.8, y3 + 1.4, .01), (-.8, y3 + 1.4, .01)], 'hueco_sc')
    h.moldura([(x, y3, z) for x, z in po[2:]], (0, -1, 0), [(0, 0), (0, .04), (.06, .04), (.06, 0)], P); h.bulto(0, y3 - .01, 3.72, .13, .04, .15, P, 8, 5); h.caja(-.02, y3 - .03, 2.6, .02, y3, 4.5, P); h.bola(-.95, y3 - .06, 2.25, .06, 'fierro_sc', 8, 4)
    # relieve sobre la puerta: una cabecita con guirnalda
    h.bulto(0, y2 - .06, 5.2, .1, .05, .12, B, 8, 5); h.repite(lambda: h.bulto(0, 0, 0, .09, .04, .05, B, 7, 4), [(s * (.14 + .1 * k), y2 - .05, 5.12 - .035 * k * k * .7) for s in (-1, 1) for k in range(4)])
    # 1900 1901, de lámina, sobre el arco
    def numero(t, x, z, al=.44, w=.15):
        g = .045
        for c in t:
            if c == '1': h.losa(rect(x + .02, z, x + .02 + g, z + al), 0, .03, 'letra_sc'); h.losa([(x - .03, z + al - .07), (x + .02, z + al - .05), (x + .02, z + al)], 0, .03, 'letra_sc'); x += .1; continue
            o = lambda a, b, zc: [(x + w / 2 + a * cos(2 * pi * k / 14) , zc + b * sin(2 * pi * k / 14)) for k in range(14)]
            if c == '0': h.losa(o(w / 2, al / 2, z + al / 2), 0, .03, 'letra_sc', huecos=[o(w / 2 - g * .85, al / 2 - .06, z + al / 2)])
            else: h.losa(o(w / 2, al * .3, z + al * .7), 0, .03, 'letra_sc', huecos=[o(w / 2 - g * .85, al * .3 - .05, z + al * .7)]); h.losa([(x + w - g, z + .1), (x + w, z + .1), (x + w, z + al * .7), (x + w - g, z + al * .7)], 0, .03, 'letra_sc'); h.losa([(x, z), (x + w - .02, z), (x + w, z + .1), (x + w - g, z + .1), (x + w - g - .03, z + .05), (x, z + .06)], 0, .03, 'letra_sc')
            x += w + .035
    with h.en(0, -.42): numero('1900', -1.32, 5.5); numero('1901', .28, 5.5)

def cruz_atrio(h):
    with h.en(.08, -6.9):
        A = 'amarillo_sc'; h.torno([(.74, 0), (.74, .1), (.66, .12), (.7, .2), (.66, .28), (.52, .3), (.55, .38), (.5, .44), (.45, .5), (.44, 1.1)], A, n=24, filo=30)
        F = []
        for z, r, o in ((1.08, .56, .1), (1.12, .57, .1), (1.2, .47, .1), (1.35, .3, .1), (1.5, .19, .1), (1.68, .11, .06), (1.82, .06, 0), (1.84, 0, 0)): F.append([(r * (1 + o * abs(cos(8 * t)) - o) * cos(t), r * (1 + o * abs(cos(8 * t)) - o) * sin(t), z) for t in [2 * pi * k / 64 for k in range(65)]])
        h.malla(F, 'blanco_sc', cerrada=True); f = 'fierro_sc'; h.tubo([(0, 0, 1.75), (0, 0, 2.4)], .045, f, 8, False); h.tubo([(0, 0, 2.3), (0, 0, 4.66)], .033, f, 8); h.tubo([(-.72, 0, 3.93), (.72, 0, 3.93)], .033, f, 8); [h.bola(x, 0, z - .045, .05, f, 8, 5) for x, z in ((0, 4.68), (-.74, 3.93), (.74, 3.93))]; h.torno([(.055, 0), (.055, .16)], f, 0, 0, 3.85, n=8)
        q = .86
        for g in range(4):
            with h.en(0, 0, 0, 90 * g):
                [h.caja(-q, -q - .015, z, q, -q + .015, z + .03, f, base=f) for z in (.14, 1.1)]; h.caja(-q - .025, -q - .025, 0, -q + .025, -q + .025, 1.22, f)
                def barra(): h.caja(-.008, -.008, .05, .008, .008, 1.2, f)
                h.repite(barra, [(-q + 2 * q * k / 9, -q, 0) for k in range(1, 9)]); h.repite(lambda: h.bola(0, 0, 0, .025, 'oro_sc', 6, 4), [(-q + 2 * q * k / 9, -q, .45 + .22 * (k % 2)) for k in range(1, 9)])

def nave(h, W):   # es dibujo: de los costados no hay foto
    A, B, Z = 'amarillo_sc', 'blanco_sc', 'zocalo2_sc'; z = 8.7; MM = dict(muro=A, zoc='zocalo_sc', corona=B, toldos=['blanco_sc'], pretil=.35); az = np.random.default_rng(29)
    paso = 5.3; v = lambda u: dict(tipo='ojival', u=u, z=3.1, w=1.05, h=3.5, n=12, f=oj(.525, .95)['f'], prof=.3, fondo='vitral_sc', marco=(.2, .08, B), jamba=B)
    puerta = lambda u: dict(tipo='ojival', u=u, z=.3, w=1.9, h=3.5, n=14, f=oj(.95, 1.35)['f'], prof=.45, fondo='puerta_sc', marco=(.34, .13, 'cantera_sc'), jamba='cantera_sc'); ojo_ = lambda u: dict(tipo='circulo', u=u, z=6.6, w=1.2, n=14, prof=.3, fondo='vitral_sc', marco=(.18, .09, B), jamba=B)
    for a, b, k_p in (((-W, 51), (-W, .02), 6), ((W, 13.5), (W, 51), 2)):
        L = abs(b[1] - a[1]); us = [3.4 + paso * k for k in range(int((L - 3.4) / paso) + 1) if 3.4 + paso * k < L - 1.6]; up = us[k_p]; ciega = us[(k_p + 3) % len(us)]
        with h.fino(.7): h.muro(a, b, -2, z, A, [q for u in us if u != ciega for q in ((puerta(u), ojo_(u)) if u == up else (v(u),))])
        with h.en(a[0], a[1], 0, 90 if b[1] > a[1] else -90):
            for x0, x1 in ((0, up - 1.32), (up + 1.32, L)): h.barrido([(x0, 0), (x1, 0)], [(.12, -2), (.12, 1.02), (.06, 1.1), (0, 1.12)], Z, cerrado=False)
            for k, (w, f) in enumerate(((1.9, .55), (1.6, .28))): h.caja(up - w, -f - .1, -1, up + w, .02, .15 * (k + 1), 'zocalo_sc', base='zocalo_sc')
            for d in (-1.75, 1.75):
                with h.en(up + d, 0, 0): ct.farol(h, 3.1, '_sc')
            # la crucecita y el resalte sobre la puerta
            h.caja(up - .05, -.1, 4.55, up + .05, 0, 5.25, B); h.caja(up - .22, -.09, 4.95, up + .22, 0, 5.05, B)
            # la crujía ciega: un nicho de azulejo con la fecha en blanco
            x = ciega; h.plano([(x - .62, -.012, 3.3), (x + .62, -.012, 3.3), (x + .62, -.012, 5.1), (x - .62, -.012, 5.1)], 'azul_sc'); [h.caja(x + a0, -.08, z0, x + a1, 0, z1, B) for a0, a1, z0, z1 in ((-.78, -.62, 3.14, 5.26), (.62, .78, 3.14, 5.26), (-.78, .78, 3.14, 3.3), (-.78, .78, 5.1, 5.26))]; h.caja(x - .9, -.2, 5.26, x + .9, 0, 5.36, B)
            # escurrimientos bajo la cornisa y remiendos
            for u in us:
                for d in (-1, 1):
                    x = u + d * paso / 2 - d * az.uniform(.62, 1.05)
                    if 0.6 < x < L - .6: w = az.uniform(.1, .22); l = az.uniform(1.4, 3.6); h.plano([(x + w * q, -.006, 8.16 - l * t) for q, t in ((-1, 0), (-.8, .35), (-.5, .7), (0, 1), (.55, .66), (.75, .3), (1, 0))][::1], 'escurre_sc')
                if u != up and u != ciega:   # bajo el pretil de cada ventana
                    for d in (-.5, .42): w = az.uniform(.05, .1); l = az.uniform(.7, 1.5); h.plano([(u + d - w, -.006, 2.98), (u + d - w * .4, -.006, 2.98 - l * .7), (u + d, -.006, 2.98 - l), (u + d + w * .5, -.006, 2.98 - l * .6), (u + d + w, -.006, 2.98)], 'escurre_sc')
                if az.random() < .55: x = u + az.choice([-1, 1]) * az.uniform(1.1, 1.5); y = az.uniform(1.5, 2.6); q = [(x + az.uniform(.35, .62) * cos(t), -.005, y + az.uniform(.25, .5) * sin(t)) for t in [2 * pi * i / 9 for i in range(9)]]; h.plano(q, 'remiendo_sc' if az.random() < .55 else 'tabique_sc')
            def contra():   # contrafuerte con su chaflán, su gárgola y su aguja
                c = rect(-.36, -.62, .36, .1); h.barrido(c, [(.08, -2), (.08, 1.08), (0, 1.16)], Z, tapas=False); h.barrido(c, [(0, 1.1), (0, 3.4), (.05, 3.44), (.05, 3.54), (0, 3.58), (0, 5.2), (.07, 5.24), (.07, 5.36), (0, 5.4)], B, tapas=False); h.plano([(-.36, -.62, 5.38), (.36, -.62, 5.38), (.3, -.02, 7.5), (-.3, -.02, 7.5)], B); h.plano([(-.36, .1, 5.38), (-.36, -.62, 5.38), (-.3, -.02, 7.5)], B); h.plano([(.36, -.62, 5.38), (.36, .1, 5.38), (.3, -.02, 7.5)], B)
                h.prisma([(-.09, -.62), (.09, -.62), (.12, .0), (-.12, .0)], 7.86, 8.06, 'cantera_sc'); h.prisma(rect(-.24, .02, .24, .5), 8.98, 9.75, B); h.barrido(rect(-.24, .02, .24, .5), [(0, 9.62), (.06, 9.66), (.06, 9.78), (0, 9.8)], B); h.piramide(0, .26, 9.78, .5, 1.25, B, punta=.02)
            h.repite(contra, [(u - paso / 2, 0, 0) for u in us] + [(us[-1] + paso / 2, 0, 0)])
    with h.fino(.6): h.muro((W, 51), (-W, 51), -2, z, A, [v(2.7), v(2 * W - 2.7), dict(tipo='circulo', u=W, z=5.6, w=2.2, n=14, prof=.35, fondo='vitral_sc', marco=(.26, .1, B), jamba=B)]); h.losa([(W, z), (-W, z), (-W, z + .5), (-2.4, z + 1.1), (-1.7, z + 2.3), (0, z + 3.1), (1.7, z + 2.3), (2.4, z + 1.1), (W, z + .5)][::-1], 50.7, 51.02, A)
    with h.en(W, 51, 0, 180): h.barrido([(0, 0), (2 * W, 0)], [(.12, -2), (.12, 1.02), (.06, 1.1), (0, 1.12)], Z, cerrado=False)
    c = [(W, .02), (W, 51), (-W, 51), (-W, .02)]; h.barrido(c, [(0, z - .55), (.06, z - .5), (.06, z - .34), (.14, z - .26), (.14, z - .16), (.24, z - .08), (.24, z + .02), (0, z + .05)], B, False, tapas=False); h.barrido(c, [(0, z + .03), (0, z + .3), (-.2, z + .3), (-.2, z - .05)], B, False, tapas=False)
    # la azotea: bóvedas de ladrillo, su arco de piedra entre una y otra, y el canal a los lados
    h.tapa([(-W, .02), (W, .02), (W, 51), (-W, 51)], z + .05, 'canal_sc'); n = 9; l = 48.2 / n; X = 5.45; F = lambda x: z + .1 + .95 * (1 - (x / X) ** 2)
    for k in range(n): y0 = 2.5 + l * k; h.malla([[(X * (2 * i / 10 - 1), y0 + (l - .4) * j / 4, F(X * (2 * i / 10 - 1)) + .22 * sin(pi * j / 4)) for i in range(11)] for j in range(5)], 'boveda_sc')
    for k in range(n + 1):
        y = 2.5 + l * k - .4; f = [(X * 1.02 * (2 * i / 10 - 1), F(X * (2 * i / 10 - 1)) + .16) for i in range(11)]; h.malla([[(x, y, zz - .5) for x, zz in f], [(x, y, zz) for x, zz in f], [(x, y + .4, zz) for x, zz in f], [(x, y + .4, zz - .5) for x, zz in f]], 'cantera_sc', suave=False)
    ct.casa(h, [(W, .7), (16.2, .7), (16.2, 6.4), (W, 6.4)], ['pvp', 'v', None, None], MM, '_sc', alto=6.1, corona='liso', azotea=False, semilla=4); ct.casa(h, [(W, 6.4), (12.5, 6.4), (12.5, 13.5), (W, 13.5)], [None, 'vv', 'p', None], MM, '_sc', alto=7.1, corona='liso', azotea=False, semilla=5)
def palma(h, x, y, alto, r, az):   # palma de plumas: tronco con anillos, hojas que cuelgan y sus coquitos
    c = 'tronco_sc'; q = [(.24, 0), (.19, .35)] + [(.15 - .02 * k / 12 + (.012 if k % 2 else 0), .5 + (alto - .9) * k / 12) for k in range(13)] + [(.2, alto - .15), (.12, alto + .35)]; h.torno(q, c, x, y, 0, n=9)
    for k in range(19):
        a = 2 * pi * (k * .382 + az.uniform(-.03, .03)); sube = (1.2, .75, .25)[k % 3] + az.uniform(-.12, .12); L = r * az.uniform(.88, 1.1); m = ('palma_sc', 'palma2_sc')[k % 2]; u, v = cos(a), sin(a); P = []
        for i in range(8): t = i / 7; d = L * (sin(sube) * 0 + cos(sube) * t + .18 * t * t * sin(sube)); P.append((x + u * d, y + v * d, alto + .25 + L * (sin(sube) * t - (.62 + .3 * sin(sube)) * t ** 2.1)))
        h.tubo(P, [.035 - .028 * i / 7 for i in range(8)], m, 3, False)
        for i in range(17):
            t = .12 + .88 * i / 16; f = t * 7; i0 = min(6, int(f)); f -= i0; p = [P[i0][j] * (1 - f) + P[i0 + 1][j] * f for j in range(3)]; l = r * .3 * sin(pi * (.16 + .8 * t)) * az.uniform(.85, 1.15); w = .042
            for e in (-1, 1): q = (p[0] - e * v * l * .72 + u * l * .5, p[1] + e * u * l * .72 + v * l * .5, p[2] - l * .62); T = [(p[0] - u * w, p[1] - v * w, p[2]), (p[0] + u * w, p[1] + v * w, p[2]), q]; h.plano(T, m); h.plano(T[::-1], m)
    for k in range(3): a = 2.1 * k + .4; h.tubo([(x, y, alto), (x + .35 * cos(a), y + .35 * sin(a), alto - .1), (x + .5 * cos(a), y + .5 * sin(a), alto - .7)], [.03, .06, .02], 'barro2_sc', 5)
def palmas(h):
    az = np.random.default_rng(17)
    for x, y, a, r in ((-5.6, -9.6, 8.7, 3.5), (5.9, -11.3, 9.9, 3.7), (8.6, -4.6, 7.6, 3.2)): h.barrido(circulo(x, y, .95, 12), [(0, -1), (0, .32), (-.18, .34), (-.18, .2)], 'zocalo_sc'); h.tapa(circulo(x, y, .8, 12), .26, 'mata_sc'); palma(h, x, y, a, r, az)
def modela(h):
    B, A, Z = 'blanco_sc', 'amarillo_sc', 'zocalo_sc'
    with h.en(0, 0, 0, GIRO):
        W = 6.2; hu = [ojiva(1.94, -.5, 2.95, 6.36, 24)] + [ojiva(.4, 1.06, .72, 3.62, 12, s * XT) for s in (-1, 1)] + [ojiva(.44, 4.92, .84, 6.93, 18, s * XT) for s in (-1, 1)]
        h.plano([(x, 0, z) for x, z in rect(-W, -2, W, 9.)], A, [[(x, 0, z) for x, z in c] for c in hu]); q = hu[0][1:] + hu[0][:1]; h._faja([(x, 0, z) for x, z in q], [(x, .18, z) for x, z in q], A)
        for c in hu[1:3]: q = c + c[:1]; h._faja([(x, 0, z) for x, z in q], [(x, .28, z) for x, z in q], B); h.plano([(x, .28, z) for x, z in c], A)
        for c in hu[3:]: q = c + c[:1]; h._faja([(x, 0, z) for x, z in q], [(x, .3, z) for x, z in q], B); h.plano([(x, .3, z) for x, z in c], 'vitral_sc', org=(c[0][0], c[0][1]))
        for s in (-1, 1):
            # zócalo de piedra con resaltes
            a, b = sorted((s * 2.42, s * (W + .02))); c = [(a, 0), (a, -.5), (b, -.5), (b, .5 if s > 0 else 0)] if s > 0 else [(a, .5), (a, -.5), (b, -.5), (b, 0)]; h.barrido(c, [(.06, -2), (.06, .3), (.02, .34), (0, .36), (0, .9), (.05, .93), (.05, 1.02), (0, 1.05)], Z, cerrado=False, tapas=False); h.tapa(rect(a, -.5, b, 0), 1.05, Z)
            for x in (XT - .82, XT + .82): h.barrido([(s * x - .27, -.5), (s * x - .27, -.62), (s * x + .27, -.62), (s * x + .27, -.5)], [(.05, -2), (.05, .3), (0, .36), (0, .92), (.04, .95), (.04, 1.03), (0, 1.055)], Z, cerrado=False)
            for x in (2.17, 5.45): h.pilastra((s * x - .35, 0), (s * x + .35, 0), 1.05, 7.16, .3, B, .42, 0, .1)
            for x in (2.17, 5.45):
                with h.en(s * x, 0): capitel(h)
            lateral(h, s)
        # cornisas blancas entre las pilastras
        for x0, x1 in ((-5.1, -2.52), (-1.82, 1.82), (2.52, 5.1)):
            c = [(x0, 0), (x1, 0)]; h.barrido(c, [(0, 7.62), (.05, 7.63), (.05, 7.76), (.09, 7.78), (.09, 7.9), (.15, 7.96), (.15, 8.05), (0, 8.09)], B, cerrado=False); h.barrido(c, [(0, 8.4), (.05, 8.41), (.05, 8.52), (.1, 8.54), (.1, 8.68), (.2, 8.72), (.2, 8.8), (.33, 8.86), (.4, 8.92), (.4, 9.), (0, 9.02)], B, cerrado=False); k = int((x1 - x0) / .17); h.repite(lambda: h.caja(-.035, -.17, 0, .035, -.08, .1, B, base=B), [(x0 + (j + .5) * (x1 - x0) / k, 0, 8.56) for j in range(k)])
        h.tapa(rect(-W - .02, -.02, W + .02, 2.2), 9.01, B); [h.barrido([(s * (W - (0 if s > 0 else .35)), 0), (s * (W - (.35 if s > 0 else 0)), 0)][::1 if s < 0 else -1], [(0, 8.7), (.2, 8.86), (.4, 8.95), (.4, 9.05), (0, 9.06)], B, cerrado=False) for s in (-1, 1)]
        portal(h)
        for x in (-XT, 0, XT):
            with h.en(x, .45): torre(h, x == 0)
        for x, w, al in ((-5.5, .4, 3.5), (5.5, .4, 3.5), (-2.2, .36, 3.76), (2.2, .36, 3.76)):
            with h.en(x, .3, 9.02): pinaculo(h, w, al)
        for x0, x1 in ((-5.08, -2.58), (-1.82, 1.82), (2.58, 5.08)):   # barandal
            [h.caja(x0, -.015, z, x1, .015, z + .03, B, base=B) for z in (9.12, 10.04)]; k = round((x1 - x0) / .135); h.repite(lambda: h.caja(-.009, -.009, 0, .009, .009, .95, B), [(x0 + (j + .5) * (x1 - x0) / k, 0, 9.1) for j in range(k)])
        # la nave y lo que tiene pegado, según el satélite

        nave(h, W); n0 = len(h.P); palmas(h)
        cruz_atrio(h)
        h.P[n0:] = [(x, y, z + desnivel(x, y)) for x, y, z in h.P[n0:]]   # la iglesia va a nivel; el atrio, con el terreno

desnivel = ct.desnivel
def suelo(s): ct.ladera(s, 'gris_piso_sc', 90)
def materiales_suelo(mt): mt.piedra('gris2_sc', '#978b7f', '#83786c', '#5d554d', .36, .5, .03, .3, .1, .2, tipo=2); mt.piedra('gris_piso_sc', '#857b71', '#6f665e', '#4c453f', .36, .5, .03, .2, .1, .2, tipo=2)
_m = materiales
def materiales(mt): _m(mt); materiales_suelo(mt); ct.materiales(mt, '_sc'); mt.piedra('zocalo2_sc', '#6f655c', '#5d544c', '#443d37', .42, .74, .016, .35, .4, .6, .2, .4); mt.liso('escurre_sc', '#d2b06a', '#bf9d5b', mancha=.5, veta=.6, sucio=.2, bump=0); mt.liso('remiendo_sc', '#f7e8bd', '#efdca6', mancha=.2, sucio=.1, bump=.05); mt.piedra('tabique_sc', '#b0674a', '#95543c', '#c9b59a', .1, .26, .016, .2, .1, .3); mt.losas('boveda_sc', '#bd7a5c', '#a5634a', '#8c5744', .3, .3, .02, .35, giro=radians(GIRO)); mt.liso('canal_sc', '#a8998a', '#8c7d70', mancha=.45, sucio=.5, bump=.05); mt.azulejo('azul_sc', '#e9e4d2', '#3d64a0', '#cfc8b4', .155); mt.liso('palma_sc', '#5e8a3c', '#477330', mancha=.3, sucio=.3, bump=0); mt.liso('palma2_sc', '#7c9c44', '#5f8a3a', mancha=.3, sucio=.3, bump=0); mt.liso('tronco_sc', '#a3968a', '#86796c', mancha=.3, veta=.1, bump=.15)
def lejos(h):
    with h.en(0, 0, 0, GIRO):
        for x0, y0, x1, y1, z in ((-6.3, -.35, 6.3, 2.1, 9.1), (-6.2, 2.1, 6.2, 51, 8.9), (6.2, .7, 16.2, 6.4, 6.6), (6.2, 6.4, 12.5, 13.5, 7.6)): h.caja(x0, y0, -1, x1, y1, z, 'blanco_sc')
        for x in (-XT, 0, XT): h.caja(x - 1.05, .45, 9.1, x + 1.05, 1.6, 14.5, 'blanco_sc'); h.piramide(x, 1.02, 14.5, 1.9, 2.7, 'blanco_sc')
        for x in (-5.5, -2.2, 2.2, 5.5): h.caja(x - .4, 0, 9.1, x + .4, .7, 10.5, 'blanco_sc'); h.piramide(x, .3, 10.5, .8, 2, 'blanco_sc')
CUADRO = 2.5
