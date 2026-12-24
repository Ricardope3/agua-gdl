"""La parroquia de Santiago Apóstol, en Tonalá: fachada y torre medidas en cuatro fotos de Wikimedia Commons (la escala, por la gente que pasa); la planta, el techo de bóvedas y el patio, del satélite.
Es dibujo el costado de la calle, el fondo y el patio, que ninguna foto muestra; y la altura del atrio sobre la calle, contada en escalones.
Marco: x a la derecha de quien ve la fachada, desde la esquina de la torre; y hacia el altar; z desde el piso del atrio."""
from math import cos, degrees, atan2, hypot, pi, radians, sin
import numpy as np
from kit import circulo, rect, regular, vano
import casas_t as ct
GIRO = -103.97; ESQ = (11278.0, -4999.5); E = .95; ZA = 1.35; _a = radians(GIRO); D = (17., 6.)
def _w(x, y): x, y = x * E, y * E; return (ESQ[0] + x * cos(_a) - y * sin(_a), ESQ[1] + x * sin(_a) + y * cos(_a))
CENTRO = tuple(round(v, 1) for v in _w(*D)); _r = lambda p: (_w(p[0], p[1])[0] - CENTRO[0], _w(p[0], p[1])[1] - CENTRO[1], p[2] * E + ZA)
def _v(ojo, mira, f, tam=(1200, 800), sube=0): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=0, sube=sube)
VISTAS = {'foto3': _v((17.6, -40.2, 1.6), (13.2, 0, 8.9), 55.4, (1200, 798)), 'puerta': _v((11, -13, 1.6), (15.4, 0, 4.4), 66), 'torre': _v((-14, -20, 1.6), (3.4, 3, 13.5), 62, (900, 1100)), 'escalera': _v((8, -46, .3), (13.6, 0, 7.5), 60), 'aire': _v((-22, -52, 40), (18, 14, 2), 52), 'costado': _v((-14, 34, 1.), (5, 14, 5.5), 66)}
LUCES = [(_r(a), _r(b), *c) for a, b, *c in [((x, -6.5, .4), (x, 0, 6.5), (1., .8, .52), 1300, 88) for x in (3, 14.3, 26)] + [((14.6, -2.2, 4.4), (14.6, -4.5, 0), (1., .76, .45), 500, 135), ((14.6, .9, 4.2), (14.6, .4, 0), (1., .74, .42), 90, 150)]
    + [((3.4, -1.6, 9.9), (3.4, .4, 15), (1., .84, .62), 620, 90), ((8.6, 3.4, 10.2), (6.5, 3.4, 15), (1., .84, .62), 520, 90), ((3.4, -.2, 16.), (3.4, 1.4, 21), (.96, .95, 1.), 420, 100), ((3.4, 3.4, 10.4), (3.4, 3.4, 13), (1., .72, .42), 120, 150)]
    + [((x, y, 4.3), (x, y, 0), (1., .78, .47), 420, 155) for x, y in ((3, -18), (24.5, -18), (5, -7.5), (23, -7.5))] + [((13.6, -33.5, .2), (13.6, -28.4, 5), (1., .86, .64), 700, 60)]]
RELLENO = [(_r((-.35, -1.4, .4)), 1.1, (1., .97, .92))]; RELLENO = [((-.9, .25, .4), 1.1, (1., .97, .92))]   # la fachada ve al poniente
CR, RO, CA, PO = 'crema_pa', 'rojo_pa', 'cantera_pa', 'portada_pa'
def materiales(mt):
    ct.materiales(mt, '_pa'); mt.liso(CR, '#efdfae', '#e6d39c', mancha=.16, sucio=.5, veta=.16, bump=.05, grano=.05); mt.liso(RO, '#b4513b', '#a34631', mancha=.2, sucio=.45, veta=.2, bump=.05); mt.piedra(CA, '#968878', '#7f7265', '#5d534a', .44, .8, .014, .34, .4, .7, .2, .3, mota='#5f554b', cuanta=.24); mt.liso('molde_pa', '#8f8172', '#776a5d', mancha=.4, sucio=.7, veta=.4, bump=.2)
    mt.piedra(PO, '#a48779', '#93766a', '#6d574d', .52, .9, .012, .26, .3, .5, .2, .2, mota='#7d665a', cuanta=.18); mt.liso('labrada_pa', '#a08a7c', '#8a7568', mancha=.3, sucio=.6, veta=.2, bump=.25); mt.piedra('negra_pa', '#6c6a68', '#585654', '#a39a8c', .3, .42, .025, .3, .2, .4, tipo=2); mt.liso('cal_pa', '#eeeae0', '#ddd8cb', mancha=.25, sucio=.6, veta=.35, bump=.06)
    mt.piedra('bov_pa', '#c07a52', '#ae6a44', '#8a5236', .09, .24, .012, .4, .3, .6, .1, .1); mt.piedra('laja_pa', '#8f8d89', '#7b7976', '#d2ccbf', .5, .75, .035, .2, .1, .3, tipo=2); mt.piedra('tab_pa', '#a8604a', '#96523e', '#77402f', .12, .25, .012, .3, .2, .4); mt.liso('hueco_pa', '#1c1512', '#120e0c', luz='#ffb866', brillo=.5); mt.vidrio('vitral_pa', '#2a3036', '#ffc070', .9, .3, '#8a6a34', .34)
    mt.liso('puerta_pa', '#8a3a2a', '#6f2d20', veta=.4, bump=.1); mt.liso('campana_pa', '#6f7f72', '#56655a', mancha=.3, bump=.05); mt.liso('negro_pa', '#23211f', '#2d2a27', bump=0, sucio=.2); mt.liso('caratula_pa', '#f4f3ee', '#e9e7df', bump=0, sucio=.2); mt.liso('cielo_pa', '#a9cbe0', '#8fbad6', bump=0); mt.liso('oro_pa', '#e4b04e', '#d59f3f', mancha=.2, sucio=.4, veta=.2); mt.liso('santo_pa', '#dcd6c8', '#c4bcab', mancha=.3, sucio=.7, bump=.1)
    mt.hojas('tuya_pa', '#2f5b2c', '#4c8236', '#7ba544'); mt.hojas('seto_pa', '#33602c', '#4c7f38', '#6b9a46'); mt.liso('tronco_sc', '#8f7d69', '#776552', mancha=.3, veta=.4, bump=.15); mt.hojas('palma_sc', '#48702f', '#6b913f', '#8bab52'); mt.hojas('palma2_sc', '#3d6229', '#5b8237', '#7b9d48'); mt.liso('barro2_sc', '#c99a55', '#b18444', bump=.05)
def _filo(h, p, q, y0=-.14, y1=.42, g=.2, m=RO): h.losa([p, q, (q[0], q[1] + g), (p[0], p[1] + g)], y0, y1, m)   # la hilada roja que corona los muros
def _gargola(h, x, z):
    with h.en(x, 0, z): h.caja(-.24, -.1, -.24, .24, 0, .24, 'molde_pa'); h.bulto(0, -.36, .0, .2, .34, .19, 'molde_pa', 8, 5); h.bulto(0, -.64, -.05, .13, .15, .11, 'molde_pa', 7, 4); [h.bulto(s * .17, -.3, .14, .09, .12, .1, 'molde_pa', 6, 4) for s in (-1, 1)]
def _roseta(h): [h.bulto(.085 * cos(a), -.015, .085 * sin(a), .058, .04, .058, 'labrada_pa', 6, 4) for a in np.arange(0, 6.2, 1.2567)]; h.bulto(0, -.03, 0, .04, .035, .04, 'labrada_pa', 6, 4)
def fachada(h):
    X1 = 22.85
    v = [dict(tipo='arco', u=14.66, z=0, w=2.69, h=4.91, n=20, prof=1.05, fondo='hueco_pa', jamba=RO), dict(tipo='rect', u=14.28, z=6.42, w=.93, h=1.86, prof=.4, fondo='vitral_pa', jamba=RO, marco=(.42, .07, RO)), dict(tipo='rect', u=2.99, z=6.86, w=.74, h=.92, prof=.42, fondo='vitral_pa', jamba=RO, marco=(.37, .05, RO)),
         dict(tipo='rect', u=2.74, z=.32, w=1.08, h=2.62, prof=.4, fondo='mad_pa', jamba=RO, hojas=2, filas=3, marco=(.27, .1, RO)), dict(tipo='arco', u=14.22, z=10.72, w=.57, h=1.02, prof=.34, fondo=RO, jamba=RO, marco=(.09, .05, RO))]
    h.muro((0, 0), (X1, 0), -2, 0, CR, v, contorno=[(0, -3), (X1, -3), (X1, 9.7), (19.8, 9.7), (14.34, 12.5), (8.4, 9.7), (0, 9.7)])
    for p, q in (((6.4, 9.68), (8.45, 9.68)), ((8.36, 9.66), (14.34, 12.46)), ((14.34, 12.46), (19.84, 9.66)), ((19.76, 9.68), (X1 + .1, 9.68))): _filo(h, p, q)
    h.plano([(8.4, .42, 9.7), (14.34, .42, 12.5), (19.8, .42, 9.7)], CR); h.caja(13.98, -.2, 12.5, 14.7, .5, 12.86, RO); h.caja(14.1, -.1, 12.86, 14.58, .4, 13.06, RO); h.cruz(14.34, .14, 13.06, 1.75, 'negro_pa')
    # la portada: arco de cantera entre pilastras, con su entablamento
    a = vano('arco', 14.66, 0, 2.69, 4.91, 24); h.moldura([(x, 0, z) for x, z in a[1:] + a[:1]], (0, -1, 0), [(0, 0), (0, .16), (.09, .2), (.36, .2), (.42, .24), (.52, .24), (.52, 0)], PO)
    for x in (12.98, 16.34): h.caja(x - .36, -.3, 3.08, x + .36, .0, 3.3, PO, base=PO)
    for k in range(13): t = pi * (k + .5) / 13; c, s = cos(t), sin(t); h.tubo([(14.66 + 1.37 * c, -.215, 3.565 + 1.37 * s), (14.66 + 1.84 * c, -.215, 3.565 + 1.84 * s)], .012, 'negro_pa', 3)
    for x in (11.41, 16.42):
        h.pilastra((x, 0), (x + .74, 0), 0, 5.42, .34, PO, .75, .42, .08); [h.caja(x + .1 + .2 * j, -.37, 1., x + .2 + .2 * j, -.34, 4.85, PO, base=PO) for j in range(3)]
    h.caja(11.3, -.36, 5.42, 17.26, 0, 5.86, PO, base=PO); [h.caja(x, -.46, 5.42, x + .92, 0, 5.98, PO, base=PO) for x in (11.32, 16.33)]; h.cornisa([(11.2, 0), (11.2, -.38), (17.36, -.38), (17.36, 0)], 5.8, .56, .36, 'molde_pa', False); h.tapa([(10.9, -.74), (17.66, -.74), (17.66, 0), (10.9, 0)], 6.36, 'molde_pa')
    # dentro del arco: cancel, vidriera y las dos hojas abiertas
    h.caja(13.33, .5, 3.22, 15.99, .66, 3.4, 'mad_pa', base='mad_pa'); c = [(14.66 + 1.33 * cos(pi * k / 16), 3.55 + 1.3 * sin(pi * k / 16)) for k in range(17)]; h.plano([(x, .58, z) for x, z in [(13.33, 3.4), (15.99, 3.4)] + c], 'vitral_pa')
    for r in (.42, .8): h.tubo([(14.66 + r * cos(pi * k / 12), .55, 3.5 + r * sin(pi * k / 12)) for k in range(13)], .025, 'oro_pa', 4)
    for k in range(1, 6): t = pi * k / 6; h.tubo([(14.66 + .42 * cos(t), .55, 3.5 + .42 * sin(t)), (14.66 + 1.3 * cos(t), .55, 3.52 + 1.3 * sin(t))], .022, 'oro_pa', 4)
    for x0, x1 in ((13.34, 13.42), (15.9, 15.98)):
        h.caja(x0, -.1, .04, x1, .86, 3.2, 'puerta_pa'); s = 1 if x0 < 14 else -1; xs = x1 if s > 0 else x0
        for j in range(4): h.caja(min(xs, xs + s * .03), .0, .2 + .75 * j, max(xs, xs + s * .03), .74, .8 + .75 * j, 'puerta_pa', base='puerta_pa')
    # el paño labrado de arriba, con la ventana del coro
    for x0, z0, x1, z1 in ((12.8, 6.36, 13.38, 8.74), (15.18, 6.36, 15.76, 8.74), (12.8, 8.74, 15.76, 10.12)): h.caja(x0, -.12, z0, x1, 0, z1, 'labrada_pa')
    h.repite(lambda: _roseta(h), [(x, -.12, z) for x in (13.09, 15.47) for z in np.arange(6.62, 8.7, .3)] + [(x, -.12, 9.05) for x in np.arange(13.08, 15.6, .3)] + [(x, -.12, 9.85) for x in np.arange(13.08, 15.6, .3)]); h.caja(13., -.17, 9.28, 15.56, 0, 9.62, 'labrada_pa', base='labrada_pa'); [h.caja(x, -.15, 6.36, x + .05, 0, 8.74, 'labrada_pa') for x in (12.8, 13.33, 15.18, 15.71)]
    h.barrido([(12.66, 0), (12.66, -.16), (15.9, -.16), (15.9, 0)], [(0, 10.1), (.08, 10.14), (.1, 10.24), (.24, 10.34), (.24, 10.5), (0, 10.54)], RO, cerrado=False); h.tapa([(12.42, -.4), (16.14, -.4), (16.14, 0), (12.42, 0)], 10.52, RO); h.caja(13.84, -.16, 10.54, 14.6, 0, 10.72, RO)
    # los dos cubos rojos con capirote
    for x in (9.78, 18.41):
        a = (180, 360); q = lambda P, m, **k: h.torno(P, m, x, 0, 0, n=22, a=a, **k)
        q([(.98, -1.), (.98, 1.86)], RO); q([(.98, 1.86), (1.1, 1.92), (1.12, 2.06), (1.02, 2.12), (1.0, 2.36), (.88, 2.44)], 'molde_pa'); q([(.88, 2.4), (.86, 6.0)], RO); q([(.86, 5.2), (.9, 5.22), (.9, 5.28), (.86, 5.3)], 'molde_pa'); q([(.88, 6.), (1.0, 6.06), (1.1, 6.2), (1.1, 6.34), (.9, 6.38)], 'molde_pa'); q([(.94, 6.36), (.06, 7.86)], RO); h.bola(x, -.04, 7.8, .1, RO)
        with h.en(x, -.84, 5.72): h.caja(-.36, -.06, -.42, .36, .2, .42, 'labrada_pa', base='labrada_pa'); h.bulto(0, -.08, .02, .2, .07, .26, 'labrada_pa', 9, 6); [h.bulto(s * .22, -.07, -.26, .07, .04, .07, 'labrada_pa', 6, 4) for s in (-1, 1)]; h.caja(-.03, -.17, -.12, .03, -.1, .3, 'labrada_pa', base='labrada_pa'); h.caja(-.12, -.17, .1, .12, -.1, .16, 'labrada_pa', base='labrada_pa')
    # la puerta chica, con su cornisa y dos copas; el cordón de piedra; las bancas de piedra negra
    h.barrido([(1.75, 0), (1.75, -.12), (3.73, -.12), (3.73, 0)], [(0, 3.2), (.1, 3.24), (.12, 3.32), (.24, 3.38), (.24, 3.5), (0, 3.53)], 'molde_pa', cerrado=False); h.tapa([(1.51, -.36), (3.97, -.36), (3.97, 0), (1.51, 0)], 3.51, 'molde_pa'); [h.jarron(x, -.17, 3.5, .95, 'molde_pa') for x in (1.95, 3.53)]; h.caja(1.9, -.6, -.6, 3.6, 0, .16, 'negra_pa'); h.caja(1.9, -.3, .16, 3.6, 0, .32, 'negra_pa')
    h.caja(5.62, -.045, 0, 6.06, 0, 4.2, 'molde_pa'); [h.caja(-.02, -.05, z, .5 + .22 * (k % 2), 0, z + .5, 'molde_pa') for k, z in enumerate(np.arange(.0, 5.2, .56))]
    for x0, x1, hx in ((4.3, 8.72, 6.3), (19.5, 30.4, 22.4)): h.barrido([(x0, 0), (x0, -.55), (x1, -.55), (x1, 0)], [(0, -1), (0, .62), (.04, .64), (.04, .74), (-.1, .76)], 'negra_pa', cerrado=False); h.tapa(rect(x0, -.55, x1, 0), .75, 'negra_pa'); h.losa([(hx + 1.3 * cos(pi * k / 14), .7 + 1.0 * sin(pi * k / 14)) for k in range(15)], -.16, 0, 'negra_pa', atras=False)
    # el cuadro de azulejo de la derecha: la misma parroquia
    with h.en(21.82, 0): h.caja(-.56, -.09, 1.86, .56, 0, 3.72, 'mad_pa', base='mad_pa'); y = -.1; P = lambda c, m, d=0: h.plano([(x, y - d, z) for x, z in c], m); P(rect(-.47, 1.95, .47, 3.62), 'cielo_pa'); P(rect(-.47, 1.95, .47, 2.35), 'caratula_pa', .004); P([(-.3, 2.35), (.4, 2.35), (.4, 2.78), (.1, 2.95), (-.12, 2.8), (-.3, 2.8)], 'oro_pa', .006); P(rect(-.36, 2.35, -.14, 3.15), 'molde_pa', .01); P([(-.36, 3.15), (-.14, 3.15), (-.18, 3.3), (-.32, 3.3)], 'caratula_pa', .01); P(rect(.02, 2.35, .16, 2.62), RO, .01); P(rect(-.4, 3.4, .4, 3.54), 'caratula_pa', .01)
    for x, z in ((7.35, 9.2), (24.6, 6.7)): _gargola(h, x, z)
    # el ala de la derecha, más baja
    w = [dict(tipo='rect', u=2.02, z=1.42, w=1.3, h=2.3, prof=.42, fondo='vitral_pa', jamba=RO, marco=(.3, .07, RO)), dict(tipo='arco', u=2.6, z=5.2, w=.9, h=1.35, prof=.35, fondo='vitral_pa', jamba=RO, marco=(.17, .06, RO))] + [dict(tipo='rect', u=u, z=1.42, w=1.2, h=2.2, prof=.42, fondo='vitral_pa', jamba=RO, marco=(.28, .07, RO)) for u in (6.2, 14.6)] + [dict(tipo='arco', u=10.5, z=.05, w=1.7, h=3.2, prof=.45, fondo='mad_pa', jamba=RO, hojas=2, filas=3, marco=(.3, .1, PO))] + [dict(tipo='circulo', u=u, z=5.7, w=.9, prof=.3, fondo='vitral_pa', jamba=RO, marco=(.16, .06, RO)) for u in (6.2, 10.5, 14.6)]
    h.muro((X1, 0), (41, 0), -3, 7.3, CR, w); _filo(h, (X1 - .02, 7.28), (41.1, 7.28))
    for u in (2.02, 6.2, 14.6):
        x = X1 + u; h.caja(x - .95, -.24, 1.02, x + .95, 0, 1.14, 'molde_pa', base='molde_pa'); [h.caja(x - .6 + .2 * j - .012, -.1, 1.4, x - .6 + .2 * j + .012, -.076, 3.7, 'fie_pa') for j in range(7)]; [h.caja(x - .66, -.11, z, x + .66, -.07, z + .03, 'fie_pa', base='fie_pa') for z in (1.7, 2.5, 3.3)]
    h.barrido([(30.4, 0), (41, 0)], [(.07, -3), (.07, .7), (.02, .76), (0, .78)], RO, cerrado=False)
def torre(h):
    B = rect(.2, .28, 6.5, 6.58); W = 6.3; h.muro((0, 6.5), (0, 0), -3, 9.7, CR, [dict(tipo='rect', u=3.2, z=6.4, w=.74, h=.92, prof=.4, fondo='vitral_pa', jamba=RO, marco=(.37, .05, RO))]); [h.caja(-.05, -.02, z, 0, .5 + .22 * (k % 2), z + .5, 'molde_pa') for k, z in enumerate(np.arange(.0, 5.2, .56))]
    c = rect(0, 0, 6.6, 6.6); h.barrido(c, [(0, 9.6), (.1, 9.66), (.14, 9.78), (.38, 9.9), (.42, 10.02), (.42, 10.12), (0, 10.2)], 'molde_pa'); h.tapa(c, 10.17, 'molde_pa')
    # primer cuerpo: dos arcos por lado, con sus campanas
    A = lambda u: dict(tipo='arco', u=u, z=10.5, w=1.12, h=3.25, prof=.85, jamba=CA, marco=(.24, .07, 'molde_pa'), n=14); h.fino
    for i in range(4):
        a, b = B[i], B[(i + 1) % 4]; h.muro(a, b, 10.1, 15.3, CA, [A(1.78), A(4.52)])
        with h.frente(a, b, u=0):
            with h.fino(.4): h.losa(rect(.85, 10.1, W - .85, 15.3), .85, .86, CA, atras=True, huecos=[vano('arco', u, 10.5, 1.12, 3.25, 14) for u in (1.78, 4.52)])
            for x0, x1 in ((0, .62), (2.72, 3.58), (W - .62, W)): h.caja(x0, -.1, 10.15, x1, 0, 15.2, CA); h.barrido([(x0, 0), (x0, -.1), (x1, -.1), (x1, 0)], [(0, 12.6), (.07, 12.66), (.1, 12.74), (.1, 12.84), (0, 12.88)], 'molde_pa', cerrado=False)
            for u in (1.78, 4.52):
                h.losa([(u - .16, 13.62), (u + .16, 13.62), (u + .22, 14.12), (u - .22, 14.12)], -.17, 0, 'molde_pa'); h.torno([(.42, 0), (.4, .06), (.27, .22), (.24, .5), (.16, .62), (.05, .66), (.05, .9)], 'campana_pa', u, .5, 12.05, n=12); h.caja(u - .56, .43, 12.92, u + .56, .57, 13.05, 'mad_pa', base='mad_pa')
                for z in (10.62, 11.42): h.caja(u - .62, -.13, z, u + .62, -.1, z + .03, 'fie_pa', base='fie_pa')
                h.repite(lambda: h.caja(-.009, -.125, 10.5, .009, -.105, 11.44, 'fie_pa'), [(u - .56 + .14 * k, 0, 0) for k in range(9)])
            h.bulto(3.15, -.12, 14.62, .34, .12, .42, 'labrada_pa', 12, 7); h.caja(2.72, -.14, 14.1, 3.58, 0, 15.12, 'labrada_pa'); h.tubo([(2.92, -.24, 14.36), (3.38, -.24, 14.88)], .04, 'labrada_pa', 5); h.tubo([(3.38, -.24, 14.36), (2.92, -.24, 14.88)], .04, 'labrada_pa', 5)
    with h.en(3.35, .28):   # el reloj de la fachada
        h.caja(-.66, -.34, 11.72, .66, -.1, 13.04, 'negro_pa', base='negro_pa'); h.plano([(x, -.35, z) for x, z in rect(-.6, 11.78, .6, 12.98)], 'caratula_pa')
        for k in range(12): t = 2 * pi * k / 12; r = .5 / max(abs(cos(t)), abs(sin(t))) * .92; x, z = r * sin(t), 12.38 + r * cos(t); q = .055 if k % 3 == 0 else .034; h.plano([(x - q, -.355, z - q * 1.3), (x + q, -.355, z - q * 1.3), (x + q, -.355, z + q * 1.3), (x - q, -.355, z + q * 1.3)], 'negro_pa')
        for t, l, w in ((.12, .44, .02), (2.2, .3, .03)): u, v = sin(t), cos(t); h.plano([(-u * .08 + v * w, -.36, 12.38 - v * .08 - u * w), (u * l + v * w * .4, -.36, 12.38 + v * l - u * w * .4), (u * l - v * w * .4, -.36, 12.38 + v * l + u * w * .4), (-u * .08 - v * w, -.36, 12.38 - v * .08 + u * w)][::-1], 'negro_pa')
    h.cornisa(B, 15.12, .78, .6, 'molde_pa', True, .16); h.tapa(rect(-.4, -.32, 7.1, 7.18), 15.9, 'molde_pa')
    # segundo cuerpo, de ocho lados
    X, Y = 3.35, 3.43; o = regular(X, Y, 2.42, 8); h.barrido(regular(X, Y, 2.5, 8), [(.12, 15.88), (.12, 16.2), (0, 16.3)], 'molde_pa')
    for i in range(8):
        a, b = o[i], o[(i + 1) % 8]; L = hypot(b[0] - a[0], b[1] - a[1]); h.muro(a, b, 15.9, 19.6, CA, [dict(tipo='arco', u=L / 2, z=16.5, w=.76, h=2.55, prof=.5, jamba=CA, marco=(.2, .07, 'molde_pa'), n=12)])
        with h.frente(a, b, u=0):
            h.losa(rect(.2, 15.9, L - .2, 19.6), .5, .51, CA, huecos=[vano('arco', L / 2, 16.5, .76, 2.55, 12)]); h.losa([(L / 2 - .12, 18.98), (L / 2 + .12, 18.98), (L / 2 + .17, 19.36), (L / 2 - .17, 19.36)], -.15, 0, 'molde_pa'); [h.caja(x0, -.12, 16.2, x0 + .3, 0, 19.5, CA) for x0 in (.02, L - .32)]; [h.caja(x0 - .04, -.19, z, x0 + .34, 0, z + .16, 'molde_pa', base='molde_pa') for x0 in (.02, L - .32) for z in (18.1, 19.34)]
            h.jarron(0, .02, 20.62, .85, 'molde_pa', 8)
    h.cornisa(regular(X, Y, 2.46, 8), 19.5, .95, .56, 'molde_pa', True, .13); h.tapa(regular(X, Y, 3., 8), 20.46, 'molde_pa'); h.barrido(regular(X, Y, 2.5, 8), [(0, 20.4), (0, 20.62), (-.1, 20.66)], 'molde_pa'); h.tapa(regular(X, Y, 2.42, 8), 20.65, 'molde_pa')
    h.torno([(2.42, 20.6), (2.42, 20.8), (2.3, 20.86)], 'molde_pa', X, Y, n=28); h.torno([(2.28 * cos(t), 20.84 + 2.42 * sin(t)) for t in np.linspace(0, 1.36, 11)], 'cal_pa', X, Y, n=28)
    h.torno([(.66, 23.1), (.66, 23.3), (.52, 23.36), (.5, 24.3), (.64, 24.38), (.66, 24.5), (.5, 24.56), (.36, 24.82), (.12, 24.98), (.09, 25.1)], 'cal_pa', X, Y, n=14)
    for k in range(6): t = pi * k / 3; h.en; h.plano([(X + .53 * cos(t + s * .16) , Y + .53 * sin(t + s * .16), z) for s, z in ((-1, 23.5), (1, 23.5), (1, 24.2), (-1, 24.2))], 'hueco_pa')
    h.cruz(X, Y, 25.05, 1.75, 'negro_pa', e=.022)
def nave(h):
    x0, x1, L = 6.5, 22.85, 41.; r = 'bov_pa'
    v = [dict(tipo='arco', u=L - y, z=5.4, w=1.1, h=2.2, prof=.6, fondo='vitral_pa', jamba=RO, marco=(.22, .07, RO)) for y in (10, 15.6, 21.2, 26.8, 32.4)] + [dict(tipo='arco', u=L - 18.4, z=.1, w=1.7, h=3.5, prof=.55, fondo='puerta_pa', hojas=2, jamba=PO, marco=(.34, .14, PO))]
    h.muro((x0, L), (x0, 6.5), -3, 9.7, CR, v)
    with h.en(x0, 0, 0, -90):   # el costado: contrafuertes, guardapolvo y la puerta de la calle
        for y in (7.4, 12.8, 24., 29.6, 35.2, 40.4): h.losa([(-y - .55, -3), (-y + .55, -3), (-y + .55, 7.6), (-y - .55, 7.6)], -.95, 0, CR); h.malla([[(-y - .62, -1.05, 7.5), (-y + .62, -1.05, 7.5)], [(-y - .62, 0, 8.5), (-y + .62, 0, 8.5)]], RO, suave=False); [h.plano([(-y + s * .55, -.95, 7.6), (-y + s * .55, 0, 7.6), (-y + s * .55, 0, 8.4)][::s], CR) for s in (-1, 1)]; h.caja(-y - .62, -1.02, -3, -y + .62, 0, 1.1, RO)
        h.caja(-20., -.34, 4., -16.8, 0, 4.3, PO, base=PO); [h.jarron(x, -.14, 4.3, .8, 'molde_pa') for x in (-19.7, -17.1)]; h.caja(-20, -1., -3, -16.8, 0, .08, 'negra_pa'); [_gargola(h, -y, 9.1) for y in (15.6, 26.8, 38)]
        for a, b in ((-40.9, -20.1), (-16.7, -6.6)): h.barrido([(a, 0), (b, 0)], [(.06, -3), (.06, 1.1), (.0, 1.16)], RO, cerrado=False)
        _filo(h, (-L, 9.68), (-6.5, 9.68))
    h.muro((x1, 0), (x1, L), 7, 9.7, CR); h.muro((x1, L), (x0, L), -3, 9.7, CR)
    with h.en(x1, 0, 0, 90): _filo(h, (0, 9.68), (L, 9.68))
    with h.en(x1, L, 0, 180): _filo(h, (0, 9.68), (x1 - x0, 9.68))
    h.tapa(rect(x0, .4, x1, L), 9.05, 'azo_pa'); w, l = (x1 - x0) / 3, 34. / 7; P = [(2.32 * cos(t), 1.3 * sin(t)) for t in np.linspace(0, pi / 2, 7)]; h.repite(lambda: h.torno(P[:-1] + [(0, 1.3)], r, n=20, ey=1) if 0 else h.torno(P[:-1] + [(0, 1.3)], r, n=20), [(x0 + w * (i + .5), 6.9 + l * (j - .5) if j else 6.9 - l * .5, 9.) for j in range(7) for i in range(3) if not (j == 0 and i == 0)])
    # el presbiterio, con su cúpula grande y linterna
    c = rect(9.2, 34.5, 20.2, 46.); h.barrido(c, [(0, -3), (0, 11.4), (.16, 11.5), (.16, 11.8), (-.3, 11.8), (-.3, 11.4)], CR); h.tapa(c, 11.45, 'azo_pa'); x, y = 14.7, 40.2; h.barrido(regular(x, y, 4.5, 8), [(0, 11.4), (0, 12.6), (.2, 12.7), (.2, 12.95), (0, 13.)], RO); h.torno([(4.55 * cos(t), 12.9 + 3.7 * sin(t)) for t in np.linspace(0, 1.42, 10)], r, x, y, n=32); h.torno([(.8, 16.4), (.8, 16.7), (.62, 16.75), (.6, 17.7), (.8, 17.8), (.8, 17.95), (.4, 18.4), (.05, 18.6)], 'cal_pa', x, y, n=12); h.cruz(x, y, 18.5, 1.2, 'negro_pa')
def anexo(h):
    x0, x1, L = 22.85, 41., 38.; P = rect(27.6, 11.5, 38.4, 24.); h.muro((x1, 0), (x1, L), -3, 7.3, CR, [dict(tipo='rect', u=u, z=1.5, w=1.2, h=2.2, prof=.42, fondo='vitral_pa', jamba=RO, marco=(.28, .07, RO)) for u in np.arange(3.5, 36, 5.4)]); h.muro((x1, L), (x0, L), -3, 7.3, CR)
    with h.en(x1, 0, 0, 90): _filo(h, (0, 7.28), (L, 7.28)); h.barrido([(0, 0), (L, 0)], [(.06, -3), (.06, 1.1), (0, 1.16)], RO, cerrado=False)
    with h.en(x1, L, 0, 180): _filo(h, (0, 7.28), (x1 - x0, 7.28))
    h.tapa(rect(x0, .4, x1, L), 6.8, 'azo_pa', [P[::-1]]); h.tapa(P, .05, 'tab_pa')
    for i in range(4):   # el patio y sus arcos
        a, b = P[(i + 1) % 4], P[i]; W = hypot(b[0] - a[0], b[1] - a[1]); n = 4 if i % 2 else 3; h.muro(a, b, 0, 7.1, CR, [dict(tipo='arco', u=W * (k + .5) / n, z=.05, w=2.2, h=3.6, prof=1.4, fondo='hueco_pa', jamba=PO, marco=(.26, .1, PO)) for k in range(n)]); h.barrido([a, b], [(.0, 6.9), (.14, 6.98), (.14, 7.2), (0, 7.22)], RO, cerrado=False)
    h.barrido(circulo(33, 17.8, 1.5, 8), [(0, 0), (0, .55), (.1, .57), (.1, .68), (-.18, .68), (-.18, .3)], PO); h.tapa(circulo(33, 17.8, 1.4, 8), .5, 'cielo_pa'); h.torno([(.2, .5), (.14, .9), (.16, 1.2), (.62, 1.4), (.66, 1.5), (.1, 1.5), (.1, 1.9), (.05, 2.)], PO, 33, 17.8, n=12); [h.bulto(x, y, .7, .7, .7, .75, 'seto_pa', 9, 6) for x, y in ((29, 13), (37, 13), (29, 22.5), (37, 22.5))]
    for y in (3.2, 7.6): h.torno([(1.9 * cos(t), 6.8 + 1. * sin(t)) for t in np.linspace(0, 1.5, 7)], 'bov_pa', 25.2, y, n=20)
    h.torno([(.7, 6.8), (.7, 8.2), (.85, 8.3), (.85, 8.42), (.5, 8.9), (.05, 9.1)], 'cal_pa', 29.8, 4.2, n=12)
def pilar(h, tipo=0):   # los pilares de la reja: a rayas, con copa o con punta
    if tipo:
        h.barrido(rect(-.34, -.34, .34, .34), [(.08, -1.4), (.08, .3), (0, .34), (0, 2.3), (.09, 2.36), (.09, 2.5), (0, 2.54)], 'oro_pa'); h.piramide(0, 0, 2.5, .7, .95, 'oro_pa'); [h.caja(x * .18 - .1, -.36, .5 + .6 * j, x * .18 + .1, -.33, .9 + .6 * j, RO, base=RO) for j in range(3) for x in (0,)]
    else:
        for j in range(6): h.barrido(rect(-.31, -.31, .31, .31), [(0, .42 * j), (0, .42 * j + .42)], ('caratula_pa', RO)[j % 2])
        h.barrido(rect(-.31, -.31, .31, .31), [(.08, -1.4), (.08, .28), (0, .3)], RO); h.barrido(rect(-.31, -.31, .31, .31), [(0, 2.5), (.1, 2.56), (.1, 2.7), (-.1, 2.74)], 'oro_pa'); h.tapa(rect(-.31, -.31, .31, .31), 2.72, 'oro_pa'); h.jarron(0, 0, 2.7, .8, RO, 9)
def reja(h, a, b):
    L = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 3.4)); p = L / n
    with h.en(a[0], a[1], 0, degrees(atan2(b[1] - a[1], b[0] - a[0]))):
        for k in range(n):
            u0, u1 = k * p + .3, (k + 1) * p - .3; [h.caja(u0, -.02, z, u1, .02, z + .04, 'fie_pa', base='fie_pa') for z in (.55, 1.95)]
        m = round(p / .16); h.repite(lambda: h.caja(-.011, -.011, .35, .011, .011, 2.2, 'fie_pa'), [(k * p + .34 + (p - .68) * j / m, 0, 0) for k in range(n) for j in range(m + 1)]); h.barrido([(0, .17), (0, -.17), (L, -.17), (L, .17)], [(0, .0), (0, .32), (.04, .34), (.04, .42), (-.1, .43)], RO, cerrado=False); h.tapa(rect(0, -.17, L, .17), .42, RO)
    return [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
AT = (-1.2, -28.4, 34.5, 0.); ESC = ((6.6, 11.4), (15.8, 20.6)); MON = (13.6, -28.2)
def atrio(h):
    x0, y0, x1, y1 = AT; h.barrido([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], [(0, -4), (0, -.75)], CR, cerrado=False); h.barrido([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], [(0, -.75), (.06, -.72), (.06, -.42), (0, -.4)], RO, cerrado=False); h.barrido([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], [(0, -.4), (0, -.1), (.08, -.06), (.08, .02), (-.3, .02)], CR, cerrado=False)
    h.tapa(rect(x0, y0, x1, y1), 0, 'laja_pa'); C = (14.66, -.5)
    for k in range(9):   # las cintas de ladrillo salen de la puerta como rayos
        t = radians(180 + 14 + 19 * k); u, v = cos(t), sin(t); r = min(((x0 if u < 0 else x1) - C[0]) / u if abs(u) > .01 else 99, (y0 - C[1]) / v) - .5; w = .24; h.tapa([(C[0] + u * 2.6 + v * w, C[1] + v * 2.6 - u * w), (C[0] + u * r + v * w, C[1] + v * r - u * w), (C[0] + u * r - v * w, C[1] + v * r + u * w), (C[0] + u * 2.6 - v * w, C[1] + v * 2.6 + u * w)][::-1], .012, 'tab_pa')
    for R in (2.6, 11.5, 20.):
        T = [radians(a) for a in range(183, 358, 7)]; p = [(C[0] + R * cos(t), C[1] + R * sin(t)) for t in T]; q = [(C[0] + (R + .45) * cos(t), C[1] + (R + .45) * sin(t)) for t in T]
        for a, b, c, d in zip(q, q[1:], p[1:], p):
            if all(x0 + .3 < z[0] < x1 - .3 for z in (a, b, c, d)): h.tapa([a, b, c, d], .016, 'tab_pa')
    # las dos escalinatas y, en medio, el monumento
    for a, b in ESC:
        for k in range(10): z = -.15 * (k + 1); h.caja(a, y0 - .34 * (k + 1), -4, b, y0 - .34 * k, z + .0, 'molde_pa')
        for x in (a - .16, b + .16): h.losa([(-(y0 - 3.7), -4), (-(y0 + 0), -4), (-(y0 + 0), .1), (-(y0 - 3.7), -1.45)], 0, .01, CR) if 0 else h.malla([[(x - .14, y0 - 3.6, -1.35), (x + .14, y0 - 3.6, -1.35)], [(x - .14, y0, .1), (x + .14, y0, .1)]], RO, suave=False); [h.plano([(x + s * .14, y0, -4), (x + s * .14, y0 - 3.6, -4), (x + s * .14, y0 - 3.6, -1.35), (x + s * .14, y0, .1)][::-s], CR) for s in (-1, 1)]; h.plano([(x - .14, y0 - 3.6, -4), (x + .14, y0 - 3.6, -4), (x + .14, y0 - 3.6, -1.35), (x - .14, y0 - 3.6, -1.35)], CR)
        m = (a + b) / 2; h.tubo([(m, y0 - 3.4, -.55), (m, y0 - .1, .92)], .025, 'fie_pa', 6); [h.tubo([(m, y0 - d, -.15 * d / .34 - .1), (m, y0 - d, .95 - .445 * d)], .022, 'fie_pa', 5) for d in (.12, 1.7, 3.35)]
    with h.en(*MON):
        h.barrido(rect(-1.3, -1.3, 1.3, 1.3), [(.2, -4), (.2, -.2), (0, -.1), (0, .5), (-.14, .56)], CA); h.tapa(rect(-1.3, -1.3, 1.3, 1.3), .5, CA); q = rect(-.95, -.95, .95, .95); h.barrido(q, [(0, .5), (.08, .5), (.08, .8), (0, .9), (-.06, 3.3), (.06, 3.4), (.16, 3.56), (.16, 3.74), (-.2, 3.8)], CA); h.tapa(q, 3.78, CA); q = rect(-.62, -.62, .62, .62); h.barrido(q, [(0, 3.76), (0, 4.0), (-.06, 4.06), (-.12, 5.5), (0, 5.62), (.06, 5.76), (-.2, 5.82)], CA); h.tapa(q, 5.8, CA)
        for g in range(4):
            with h.en(0, 0, 0, 90 * g): h.losa(rect(-.55, 1.2, .55, 2.9), -.98, -.9, 'labrada_pa', atras=False); h.bulto(0, -.98, 2.1, .3, .07, .42, 'labrada_pa', 10, 6)
        h.figura(0, 0, 5.8, 1.95, 'santo_pa', 0)
    P = reja(h, (x0 + .3, -.6), (x0 + .3, y0 + .3)) + reja(h, (x0 + .3, y0 + .3), (6.2, y0 + .3)) + reja(h, (11.8, y0 + .3), (12.1, y0 + .3)) + reja(h, (15.1, y0 + .3), (15.4, y0 + .3)) + reja(h, (21., y0 + .3), (x1 - .3, y0 + .3)); vis = []
    for p in P:
        if all(hypot(p[0] - q[0], p[1] - q[1]) > .9 for q in vis): vis.append(p)
    h.repite(lambda: pilar(h, 0), [(x, y, 0) for i, (x, y) in enumerate(vis) if i % 2 == 0]); h.repite(lambda: pilar(h, 1), [(x, y, 0) for i, (x, y) in enumerate(vis) if i % 2])
    for x, y in ((3, -18), (24.5, -18), (5, -7.5), (23, -7.5)): h.torno([(.2, 0), (.2, .12), (.13, .22), (.12, .7), (.07, .84), (.05, 3.4), (.09, 3.5)], 'negro_pa', x, y, n=8, filo=50); h.torno([(.1, 3.5), (.2, 3.95)], 'far_pa', x, y, n=6, suave=False); h.torno([(.25, 3.95), (.07, 4.22), (.02, 4.3)], 'negro_pa', x, y, n=6, suave=False)
def tuya(h, az, H, R):
    h.torno([(.2, 0), (.14, .8)], 'tronco_sc', n=7)
    for k in range(9): z = .5 + (H - .9) * k / 9; r = R * (1 - k / 9.6) ** .8; h.bulto(az.uniform(-.1, .1), az.uniform(-.1, .1), z + r * .45, r * .78, r * .78, max(.5, r * .75), 'tuya_pa', 9, 5)
    for k in range(230):
        t = az.random() ** 1.2; z = .5 + (H - .7) * t; r = R * (1 - t) ** .8 * .8 + .08; a = 2.4 * k; u, v = cos(a), sin(a); l = az.uniform(.45, .8); g = l * .2; X, Y = u * r * .85, v * r * .85; q = [(X, Y, z), (X + u * l * .3 + v * g, Y + v * l * .3 - u * g, z + l * .45), (X + u * l * .42, Y + v * l * .42, z + l), (X + u * l * .3 - v * g, Y + v * l * .3 + u * g, z + l * .45)]; h.plano(q, 'tuya_pa'); h.plano(q[::-1], 'tuya_pa')
def verde(h):
    import santuario as sa
    az = np.random.default_rng(41)
    for x, y, r in ((2.2, -24.6, 1.3), (30.5, -4.2, 1.5), (31., -12.6, 1.5), (30.6, -21., 1.5), (24.6, -24.8, 1.2)): h.barrido(circulo(x, y, r, 14), [(0, 0), (0, .42), (.05, .44), (.05, .52), (-.2, .52), (-.2, .3)], 'negra_pa'); h.tapa(circulo(x, y, r - .1, 14), .4, 'seto_pa'); [h.bulto(x + (r - .5) * cos(t), y + (r - .5) * sin(t), .5, .34, .34, .3, 'seto_pa', 7, 4) for t in np.arange(0, 6.2, .9)]
    sa.palma(h, 2.2, -24.6, 9.4, 3.2, az); sa.palma(h, 31., -12.6, 12.5, 3.4, az); sa.palma(h, 24.6, -24.8, 7.6, 3., az)
    for x, y, H, R in ((30.5, -4.2, 7.4, 2.2), (30.6, -21., 6.2, 1.9)):
        with h.en(x, y, .3): tuya(h, az, H, R)
def modela(h):
    with h.en(ESQ[0] - CENTRO[0], ESQ[1] - CENTRO[1], ZA, GIRO, E): fachada(h); torre(h); nave(h); anexo(h); atrio(h); verde(h)
def suelo(s): s.plano([(x, y, ct.desnivel(x, y)) for x, y in ((-120, -120), (120, -120), (120, 120), (-120, 120))], 'tab_pa')
desnivel = ct.desnivel
def lejos(h):
    with h.en(ESQ[0] - CENTRO[0], ESQ[1] - CENTRO[1], ZA, GIRO, E):
        h.barrido([(0, 41), (0, 0), (22.85, 0), (22.85, 41)][1:3] + [(22.85, 41), (6.5, 41), (6.5, 6.5), (0, 6.5)], [(0, -3), (0, 9.9)], CR); h.tapa([(0, 0), (22.85, 0), (22.85, 41), (6.5, 41), (6.5, 6.5), (0, 6.5)], 9.5, 'azo_pa'); h.plano([(8.4, 0, 9.9), (19.8, 0, 9.9), (14.34, 0, 12.6)], CR); h.plano([(8.4, .3, 9.9), (14.34, .3, 12.6), (19.8, .3, 9.9)], CR); h.losa(rect(13.32, 0, 16.01, 4.6), -.05, 0, 'hueco_pa', atras=False)
        for x in (9.78, 18.41): h.torno([(.95, 0), (.95, 6.3), (.05, 7.8)], RO, x, 0, n=6)
        h.barrido(rect(.2, .28, 6.5, 6.58), [(0, 9.8), (0, 15.2), (.5, 15.6), (.5, 15.9)], CA); h.tapa(rect(-.3, -.2, 7, 7.1), 15.9, 'molde_pa'); X, Y = 3.35, 3.43; h.barrido(regular(X, Y, 2.45, 8), [(0, 15.9), (0, 19.8), (.45, 20.2), (.45, 20.5)], CA); h.tapa(regular(X, Y, 2.9, 8), 20.5, 'molde_pa'); h.torno([(2.35, 20.5), (2.1, 21.7), (1.3, 22.8), (.5, 23.3), (.5, 24.5), (.05, 25.2)], 'cal_pa', X, Y, n=10)
        for i in range(4):
            a, b = rect(.2, .28, 6.5, 6.58)[i], rect(.2, .28, 6.5, 6.58)[(i + 1) % 4]
            with h.frente(a, b, u=0): [h.plano([(x, -.03, z) for x, z in rect(u - .56, 10.5, u + .56, 13.6)], 'hueco_pa') for u in (1.78, 4.52)]
        h.barrido(rect(9.2, 34.5, 20.2, 46), [(0, -3), (0, 11.7)], CR); h.tapa(rect(9.2, 34.5, 20.2, 46), 11.7, 'azo_pa'); h.torno([(4.6, 11.7), (4.5, 13), (3.4, 15.4), (.8, 16.6), (.6, 18), (.05, 18.6)], 'bov_pa', 14.7, 40.2, n=12)
        P = rect(27.6, 11.5, 38.4, 24.); h.barrido([(22.85, 0), (41, 0), (41, 38), (22.85, 38)], [(0, -3), (0, 7.4)], CR); h.tapa(rect(22.85, 0, 41, 38), 7.1, 'azo_pa', [P[::-1]]); h.barrido(P[::-1], [(0, 0), (0, 7.1)], CR); h.tapa(P, .1, 'tab_pa')
        x0, y0, x1, y1 = AT; h.barrido([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], [(0, -4), (0, 0)], CR, cerrado=False); h.tapa(rect(x0, y0, x1, y1), 0, 'laja_pa'); h.caja(12.5, -29.4, -3, 14.7, -27.1, 3.6, CA); h.caja(13., -28.8, 3.6, 14.2, -27.6, 7.4, CA)
        for x, y, z, r in ((2.2, -24.6, 9.4, 2.6), (31., -12.6, 12.5, 2.8), (24.6, -24.8, 7.6, 2.4)): h.tubo([(x, y, 0), (x, y, z)], .16, 'tronco_sc', 4); h.bulto(x, y, z, r, r, .9, 'palma_sc', 8, 3)
        for x, y, H, R in ((30.5, -4.2, 7.4, 2.), (30.6, -21., 6.2, 1.8)): h.torno([(R * .6, .5), (R, 1.8), (.1, H)], 'tuya_pa', x, y, n=7)
CUADRO = 2.5
