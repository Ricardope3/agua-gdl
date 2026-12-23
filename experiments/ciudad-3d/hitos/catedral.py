"""La Catedral de Guadalajara con el Sagrario Metropolitano y la Rotonda.
Planta: Overture Maps y OpenStreetMap. Torres: 65.91 m la norte y 65.55 m la sur (texto al pie de la torre, campaners.com). Lo demás, a proporción de fotos aéreas de Wikimedia Commons («Catedral metropolitana de Guadalajara 01» a «11»): aproximado.
Marco: x' hacia adentro del templo desde el paño de la fachada, y' al norte."""
from math import pi, sin, cos, radians, sqrt, hypot, atan2
import numpy as np
from kit import circulo, rect, regular, bisel, arco, vano
CENTRO, GIRO = (143.9, 791.), 2.7
def _r(p): a = radians(GIRO); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
def _v(ojo, mira, f, giro=0, sube=0, tam=(960, 540)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=sube / 960)
VISTAS = {
    # fotoN: desde donde se tomó «Catedral metropolitana de Guadalajara N» (pose_cat.py)
    'foto1': _v((-99.1, -1.7, 38.5), (-39.6, -3.9, 31.3), 72.3, -.4, 43.),
    'foto2': _v((-92.6, -1.5, 80.1), (-34.7, -4.1, 64.4), 67.4, .2, -110.1),
    'foto6': _v((37.9, 117.6, 60.4), (35.8, 58.3, 51.8), 68.8, -.5, -42.6),
    'foto11': _v((-93.2, -49., 41.4), (-38., -26.4, 35.2), 73.5, -.7, 17.9),
    'foto3': _v((66.8, 2.6, 78.7), (15.6, .7, 47.5), 73.6, .4, 35.7),
    'plaza': dict(ojo=(-95, -40, 22), mira=(-30, -4, 6), f=52, tam=(1280, 720)),
    'frente': dict(ojo=(-98, -9.5, 38.6), mira=(0, -5, 32.2), f=73.7, tam=(1600, 900)),   # como la foto 01
    'arriba': dict(ojo=(-95, -2, 78), mira=(22, -3, 14), f=52, tam=(1280, 720)),
    'norte': dict(ojo=(38, 150, 62), mira=(33, 0, 21), f=48, tam=(1280, 720)),
    'sagrario': dict(ojo=(-75, -78, 40), mira=(14, -38, 17), f=40, tam=(1000, 1000)),
    'este': dict(ojo=(150, -120, 40), mira=(45, -22, 14), f=42, tam=(1280, 720)),
    'cupula': dict(ojo=(112, 45, 48), mira=(66, 0, 28), f=34, tam=(900, 900)),
    'portada': dict(ojo=(-42, -9, 9), mira=(0, -1, 11), f=46, tam=(1280, 860)),
    'torre': dict(ojo=(-52, -40, 45), mira=(5, -21, 45), f=44, tam=(700, 1000)),
}
CA, OR, DO = (1., .72, .42), (1., .8, .5), (1., .86, .6)
LUCES = [((-14, y, .5), (0, y * .8, 24), CA, 9000, 95) for y in (-20, -10, 0, 10, 20)] + [l for s in (-1, 1) for l in (((-3.5, s * 30, 23), (8, s * 20.65, 43), OR, 8400, 80), ((-4, s * 13.5, 23), (8, s * 20.65, 47), OR, 8400, 75), ((17, s * 19.6, 25), (8, s * 20.65, 45), OR, 7200, 80))] + [((x, y, 21.5), (27.8, -38.6, 31), (1., .7, .5), 5200, 90) for x, y in ((13, -46), (43, -46), (28, -27))] + [((-9, -38, .5), (3, -38, 10), (1., .74, .45), 3500, 100), ((56.5, 8, 23), (67.5, 0, 30), DO, 4400, 90), ((56.5, -8, 23), (67.5, 0, 30), DO, 4400, 90), ((82, 0, 18), (67.5, 0, 30), DO, 5200, 90), ((28, -68, .5), (28, -52, 10), (1., .74, .45), 3500, 110)]

def materiales(mt):
    from materiales import srgb
    mt.piedra('cantera', '#cbc0ac', '#a79c8b', '#968c80', .3, .56, .012, .28, .34, .55, .14, .3, '#a89d8a', mota='#8a7e6e', cuanta=.03); mt.piedra('cantera2', '#bcab8a', '#8f8169', '#80745f', .3, .5, .012, .36, .4, .6, mota='#6d614e', cuanta=.05); mt.piedra('sillar', '#d2c7b3', '#b5aa98', '#9a9082', .3, .7, .012, .24, .36, .55, .12, .3, '#b9ab93'); mt.piedra('arco', '#8d7e6a', '#64594c', '#574d42', .34, .66, .014, .34, .35, .6, .2, .35, mota='#a39480', cuanta=.08)
    mt.liso('moldura', '#b3a899', '#8d8478', mancha=.4, sucio=.75, veta=.5); mt.liso('remate', '#8d8274', '#665d53', mancha=.4, sucio=.55, veta=.35); mt.liso('gotico', '#6f635a', '#483f39', mancha=.4, sucio=.6, veta=.3, bump=.25, cerca=.6); mt.piedra('tezontle', '#54413a', '#8a7264', '#cbb79d', .34, .4, .07, .25, .1, .4, .2, .4, tipo=2); mt.piedra('ladrillo', '#a87c6a', '#8f6656', '#b9aa9b', .09, .24, .014, .2, .1)
    mt.azulejo('amarillo', '#e2bd1b', '#d3a911', '#b8982b', .2, '#8d6420', .11, .3); mt.piedra('piso', '#dab6a4', '#bf9886', '#aa9080', .15, .3, .014, .32, .0, .35, .12, .15); mt.liso('marmol', '#c9bfb7', '#968c85', mancha=.3, sucio=.75, bump=.2, cerca=.45); mt.liso('rosa', '#cfb5a9', '#ad9488', mancha=.35, sucio=.6, veta=.35); mt.liso('crema', '#e3d8bb', '#d6caa8', mancha=.2, veta=.3); mt.liso('cal', '#d6d2cc', '#a7a29b', mancha=.5, sucio=.85, veta=.6); mt.liso('tapiado', '#8d7c68', '#6b5d50', mancha=.5, sucio=.6, veta=.5); mt.liso('lila', '#bda9ae', '#a59298', mancha=.3, veta=.4); mt.liso('barro', '#c4937c', '#b28069', mancha=.2, sucio=.5); mt.azulejo('amarillo_s', '#dcae35', '#c99a2c', '#a98a3a', .2, '#9a5626', .42, .35); mt.liso('portal', '#40322a', '#2e241e', mancha=.25, bump=.2, sucio=.5, veta=.3); mt.liso('ocre', '#cf9a63', '#b98150', mancha=.4, sucio=.4, veta=.45); mt.liso('loza', '#dfe0e2', '#d0d2d6', mancha=.15, sucio=.3, veta=.15)
    y, x = np.mgrid[0:64, 0:64] / 64.; az, bl = srgb('#2a2750'), srgb('#dcdce0'); w = abs((x * 2) % 1 - .5) * 2; a = az * (1 - .3 * ((abs(y - .4) < .02) | (abs(x - .5) < .02)))[..., None]; a = np.where((y > .93 - .2 * (1 - w))[..., None], bl, a); a = np.where((y > .985)[..., None], srgb('#17183a'), a); mt.pintado('cinta', a, 1., .5, sucio=.2)
    # tracería de los pedestales: dos arquillos góticos
    y, x = np.mgrid[0:160, 0:64]; x = x / 64 * 1.3; y = y / 160 * 3.2; g = np.zeros(x.shape, bool)
    for c in (.36, .94):
        u = abs(x - c); al = np.where(y < 2.2, u, np.hypot(u + .22, y - 2.2) - .22 * 1.); g |= (abs(np.where(y < 2.2, u, np.maximum(np.hypot(u + .3, (y - 2.2)) - .3, 0)) - .21) < .035) & (y > .3) & (y < 2.75); g |= (abs(u) < .025) & (y > .3) & (y < 2.2); g |= (abs(np.hypot(u, y - 2.32) - .09) < .025)
    g |= (y < .16) | (y > 3.02) | (x < .06) | (x > 1.24); mt.pintado('traceria', np.where(g[..., None], srgb('#a79d90'), srgb('#6d655c')), 1.3, 3.2, sucio=.4, bump=.4)
    # pánel rosado de las torres: marcos de cantera clara con mampostería adentro
    r = np.random.default_rng(3); y, x = np.mgrid[0:192, 0:128]; g = np.kron(r.random((24, 16)), np.ones((8, 8))); a = srgb('#b9a496') * (1 - .3 * g[..., None]); u, w = (x / 128 * 2) % 1, (y / 192 * 3) % 1; marco = (u < .13) | (u > .87) | (w < .11) | (w > .89); a = np.where(marco[..., None], srgb('#e2d2c6'), a); a = np.where(((abs(u - .5) < .16) & (abs(w - .5) < .15) & ~marco)[..., None], srgb('#d3bfb2'), a); 
    y, x = np.mgrid[0:32, 0:32] / 32.; e = .5 + .5 * np.cos(2 * pi * x); mt.pintado('estrias', srgb('#bdb3a1') * (.6 + .5 * e ** .6)[..., None], .16, 1., sucio=.45)
    # cúpula del oriente: franjas, greca y triángulos escalonados. x: la vuelta entera; y: metros desde el arranque / 9.4
    H, W, n = 752, 2048, 20; v, u = np.mgrid[0:H, 0:W]; m = v / 80.; s = u / W * n; q = s % 1; am, bl = srgb('#d79a22'), srgb('#dfe4da'); on = np.zeros((H, W), bool)
    for a, b in ((4.05, 4.75), (5.3, 5.95), (6.5, 7.1), (7.6, 8.15)): on |= (m > a) & (m < b)
    z = (m - 1.45) / 2.25; K = np.array([[1, 1, 1, 1, 1, 1, 1, 0], [1, 0, 0, 0, 0, 0, 1, 0], [1, 0, 1, 1, 1, 0, 1, 0], [1, 0, 1, 0, 1, 0, 1, 0], [1, 0, 0, 0, 1, 0, 1, 0], [1, 1, 1, 1, 1, 0, 1, 1]][::-1]); en = (z >= 0) & (z < 1); on |= en & (K[np.clip((z * 6).astype(int), 0, 5), np.clip((q * 8).astype(int), 0, 7)] > 0)
    t = abs((u / W * 16) % 1 - .5) * 2; on |= (m < 1.15) & (np.floor(m / .19) * .19 / 1.15 < 1 - t); on |= (m > 8.55) & (m < 9.2) & (1 - np.floor((m - 8.55) / .16) * .16 / .65 > t) & (np.floor(u / W * 16) % 1 == 0); a = np.where(on[..., None], am, bl); a = a * (1 - .10 * (((u % 9) == 0) | ((v % 9) == 0)))[..., None]; mt.pintado('greca', a, 1., 1., sucio=.25)
    # cúpula del Sagrario: petatillo en zigzag, un gajo por vuelta de la x
    y, x = np.mgrid[0:96, 0:256]; q = abs((x / 256 * 1.5 + .25) % 1 - .5) * 2; k = (y / 96 + q * 1.25) % 1; c = np.stack([srgb(h) for h in ('#dba27c', '#c08463', '#e8c39d', '#cd9370')]); mt.pintado('zigzag', c[(k * 4).astype(int) % 4], 1., .92, sucio=.3)
    # carátula del reloj
    y, x = np.mgrid[0:256, 0:256] / 128. - 1; R, A = np.hypot(x, y), np.arctan2(x, y); a = np.where((R < .97)[..., None], srgb('#ece8de'), srgb('#3a342c')); h = abs((A * 12 / 2 / pi + .5) % 1 - .5) * 2 * pi / 12 * R; a = np.where(((R > .62) & (R < .9) & (h < .055))[..., None], srgb('#22201d'), a); mn = abs((A * 60 / 2 / pi + .5) % 1 - .5) * 2 * pi / 60 * R; a = np.where(((R > .91) & (R < .95) & (mn < .02))[..., None], srgb('#22201d'), a)
    for g, l, w in ((radians(306), .5, .05), (radians(48), .8, .035)): p, d = x * sin(g) + y * cos(g), abs(x * cos(g) - y * sin(g)); a = np.where(((p > -.12) & (p < l) & (d < w))[..., None], srgb('#1c1a18'), a)
    mt.pintado('reloj', a, 1.4, 1.4, sucio=.1, luz='#fff0c8', brillo=.9); y, x = np.mgrid[0:64, 0:64] / 64.; mt.pintado('solar', np.where(((x % .5 < .03) | (y % .25 < .03))[..., None], srgb('#9aa3ad'), srgb('#26364d')), 1.7, 3.4, sucio=.1)
    mt.vidrio('celosia', '#2a2b28', '#ffb765', .7, .07, '#a89a80', .3); mt.vidrio('vitral', '#25272a', '#ffcf80', 1.1, .04, '#5d5b57', .62)

ANT = [(0, 18.1), (.16, 18.2), (.16, 18.45), (.1, 18.5), (.1, 18.75), (.36, 18.9), (.42, 19.12), (.05, 19.2), (.05, 20.2), (.22, 20.32), (.26, 20.5), (.72, 20.62), (.74, 20.85), (.9, 21.05), (.9, 21.2), (0, 21.3)]   # entablamento de la fachada
def estira(h, i, *z):
    """Lleva las alturas dibujadas a las medidas en las fotos (pares: dibujada, medida), desde el vértice i."""
    a, b = zip(*z); h.P[i:] = [(p[0], p[1], float(np.interp(p[2], a, b))) for p in h.P[i:]]
def mueve(h, i, xs, ys):
    """Lo mismo para la planta, en el marco del módulo."""
    a, b, c, d, tx, ty = h.T[:6]; D = a * d - b * c; f = lambda v, m: float(np.interp(v, *zip(*m)))
    for k in range(i, len(h.P)):
        X, Y, z = h.P[k]; X -= tx; Y -= ty; x, y = f((d * X - b * Y) / D, xs), f((a * Y - c * X) / D, ys); h.P[k] = (tx + a * x + b * y, ty + c * x + d * y, z)
XT, YT = 8., 20.65   # eje de las torres
XB = XT + 5.6        # espalda del cuerpo bajo de las torres
def cuarto(c, a, lados):   # medio octágono pegado a un paño: c su centro, lados: hacia dónde sale
    b = a * .4142; (x, y), d = c, lados
    return {'o': [(x, y + a), (x - b, y + a), (x - a, y + b), (x - a, y - b), (x - b, y - a), (x, y - a)], 'n': [(x + a, y), (x + a, y + b), (x + b, y + a), (x - b, y + a), (x - a, y + b), (x - a, y)], 's': [(x - a, y), (x - a, y - b), (x - b, y - a), (x + b, y - a), (x + a, y - b), (x + a, y)]}[d]

def escalinata(h, w, n=3, alto=.16, huella=.36):
    for i in range(n): r = (n - i - 1) * huella; c = [(w / 2 + r, .2), (-w / 2 - r, .2)] + [(-(w / 2 + r) * cos(pi * j / 14), -(1.35 + r) * sin(pi * j / 14)) for j in range(15)]; h.prisma(c, i * alto - (.5 if not i else 0), (i + 1) * alto, 'moldura')
def bolarremate(h, x, y, z, e=1., mat='remate'):   # pedestal con bola
    h.caja(x - .36 * e, y - .36 * e, z, x + .36 * e, y + .36 * e, z + .75 * e, mat); h.prisma(rect(x - .46 * e, y - .46 * e, x + .46 * e, y + .46 * e), z + .75 * e, z + .9 * e, mat, base=mat); h.torno([(.14 * e, 0), (.18 * e, .1 * e)], mat, x, y, z + .9 * e, n=8); h.bola(x, y, z + .95 * e, .36 * e, mat); h.torno([(.1 * e, 0), (.07 * e, .16 * e), (0, .3 * e)], mat, x, y, z + 1.64 * e, n=6)
def portada_lateral(h):
    escalinata(h, 4.6)
    for s in (-1, 1):
        x = s * 2.62
        for a, b, z0, z1 in ((.62, 1.12, 0, .35), (.52, 1.0, .35, 2.1), (.62, 1.12, 2.1, 2.42)): h.caja(x - a, -b, z0, x + a, .2, z1, 'moldura')
        h.columna(x, -.52, 2.42, 8.35, .335, 'moldura', n=16); h.torno([(.345, 0), (.33, 2.2), (.292, 4.55)], 'estrias', x, -.52, 3.0, n=18); h.caja(x - .5, -.95, 8.35, x + .5, .1, 8.75, 'moldura', base='moldura')
        h.plano([(x - .3, -1.004, .55), (x + .3, -1.004, .55), (x + .3, -1.004, 1.9), (x - .3, -1.004, 1.9)], 'remate')
    h.barrido([(-3.15, .1), (-3.15, -.8), (3.15, -.8), (3.15, .1)], [(0, 8.7), (.05, 8.7), (.05, 9.35), (.18, 9.45), (.42, 9.6), (.48, 9.95), (0, 9.98)], 'moldura', cerrado=False); h.tapa([(-3.15, -.8), (3.15, -.8), (3.15, .1), (-3.15, .1)], 8.72, 'moldura', abajo=True); h.tapa([(-3.5, -1.2), (3.5, -1.2), (3.5, .1), (-3.5, .1)], 9.97, 'remate')
    with h.en(0, -.72, 0): h.fronton((-3.25, 0), (3.25, 0), 9.95, 1.35, 'moldura', vuelo=.72, sale=.42, grueso=.42)
    bolarremate(h, 0, -.5, 11.45, .92); bolarremate(h, -2.9, -.45, 10.5, .85); bolarremate(h, 2.9, -.45, 10.5, .85)
    h.losa([(-.28, 6.6), (.28, 6.6), (.4, 8.4), (-.4, 8.4)], -.42, 0, 'moldura', atras=False)
def portada_central(h):
    escalinata(h, 4.4)
    for s in (-1, 1):
        h.caja(s * 3.25 - 1.32, -1.3, 0, s * 3.25 + 1.32, .2, .4, 'moldura'); h.caja(s * 3.25 - 1.42, -1.4, 2.5, s * 3.25 + 1.42, .2, 2.82, 'moldura', base='moldura')
        for x in (s * 2.62, s * 3.88): h.caja(x - .5, -1.2, .4, x + .5, .2, 2.5, 'moldura'); h.plano([(x - .32, -1.204, .7), (x + .32, -1.204, .7), (x + .32, -1.204, 2.2), (x - .32, -1.204, 2.2)], 'remate'); h.columna(x, -.7, 2.82, 9.3, .32, 'moldura', 'corintio', n=16); h.torno([(.33, 0), (.315, 2.4), (.28, 5.05)], 'estrias', x, -.7, 3.4, n=18)
        h.caja(s * 3.25 - 1.1, -1.1, 9.3, s * 3.25 + 1.1, .1, 10.05, 'moldura', base='moldura')
    h.barrido([(-4.4, .1), (-4.4, -.45), (4.4, -.45), (4.4, .1)], [(0, 9.3), (.06, 9.35), (.06, 10.05)], 'moldura', cerrado=False); h.barrido([(-4.4, .1), (-4.4, -1.1), (4.4, -1.1), (4.4, .1)], [(0, 10.05), (.12, 10.15), (.38, 10.3), (.42, 10.62), (0, 10.66)], 'moldura', cerrado=False); h.tapa([(-4.4, -1.1), (4.4, -1.1), (4.4, .1), (-4.4, .1)], 10.65, 'remate'); h.tapa([(-4.4, -1.1), (4.4, -1.1), (4.4, .1), (-4.4, .1)], 10.06, 'moldura', abajo=True); h.losa([(-.3, 7.45), (.3, 7.45), (.45, 9.35), (-.45, 9.35)], -.5, 0, 'moldura', atras=False)
    # segundo cuerpo: tres nichos con santos
    for x in (-2.4, -.8, .8, 2.4): h.caja(x - .42, -.95, 10.65, x + .42, .1, 12.1, 'moldura'); h.columna(x, -.55, 12.35, 15.75, .19, 'moldura', 'corintio', n=10)
    h.caja(-2.95, -1., 12.1, 2.95, .1, 12.35, 'moldura', base='moldura')
    for x in (-1.6, 0, 1.6): h.figura(x, -.34, 12.35, 2.5, 'marmol', tocado='aureola' if x else 'velo')
    h.barrido([(-2.75, .1), (-2.75, -.72), (2.75, -.72), (2.75, .1)], [(0, 15.75), (.05, 15.8), (.05, 16.1), (.3, 16.25), (.34, 16.45), (0, 16.5)], 'moldura', cerrado=False); h.tapa([(-2.75, -.72), (2.75, -.72), (2.75, .1), (-2.75, .1)], 15.76, 'moldura', abajo=True); h.tapa([(-2.75, -.72), (2.75, -.72), (2.75, .1), (-2.75, .1)], 16.47, 'remate')
    h.losa([(-1.5, 16.45), (1.5, 16.45), (1.35, 16.75), (.85, 16.85), (.75, 18.0), (0, 18.45), (-.75, 18.0), (-.85, 16.85), (-1.35, 16.75)], -.28, 0, 'moldura', atras=False, huecos=[]); h.moldura([(x, -.28, z) for x, z in vano('ovalo', 0, 17.25, .82, 1.25)], (0, -1, 0), [(0, 0), (0, .14), (.17, .14), (.17, 0)], 'moldura', cerrada=True); h.plano([(x, -.285, z) for x, z in vano('ovalo', 0, 17.25, .82, 1.25)], 'negro')
    for x in (-2.35, 2.35): h.jarron(x, -.35, 16.45, 1.5, 'remate')
    for x in (-3.88, 3.88): bolarremate(h, x, -.55, 10.65, 1.1)

def abanico(h, x, z, r0, r1, a0, a1, n, alto, mat, y=0., curva=0., m=6, ancho=.62, arriba=1.):
    """Concha o nube labrada en una fachada: n gajos abombados de r0 a r1, entre los ángulos a0 y a1 (grados), con la panza hacia afuera."""
    a0, a1, curva = radians(a0), radians(a1), radians(curva)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n; an = abs(a1 - a0) / n * (r0 + r1) * ancho; F = []
        for u in np.linspace(0, 1, m):
            t, r = a + curva * (u - .3), r0 + (r1 - r0) * u; e = sqrt(max(0., 1 - (2 * u - 1) ** 2 * .97)); w = an / 2 * (.45 + .9 * u) * e; F.append([(x + r * cos(t) - w * cos(q) * sin(t), y - alto * e * (.55 + .6 * u) * sin(q), z + (r * sin(t) + w * cos(q) * cos(t)) * (arriba if sin(t) > 0 else 1.)) for q in (0, .7, pi / 2, pi - .7, pi)])
        h.malla(F, mat)
def remate_goticos(h, X, an):   # los pináculos del arco, ligados por curvas con canto claro
    P = [(.3, 0), (.3, .5), (.36, .78), (.53, .98), (.53, 1.1), (.4, 1.22), (.2, 1.95), (.28, 2.02), (.28, 2.12), (.13, 2.22), (.16, 2.4), (.07, 2.55), (0, 3.05)]
    for s in (-1, 1):
        h.repite(lambda: h.torno(P, 'gotico', 0, .3, 0, n=4, suave=False, g=45), [(s * x, 0, an(x) - .14) for x in X])
        for a, b in zip([1.9] + X, X):
            if a < 3: a = 3.5
            T = np.linspace(0, 1, 9); U = [(a + (b - a) * t, an(a + (b - a) * t) + .12 + .82 * abs(2 * t - .9) ** 3.2) for t in T]; c = [(s * x, z) for x, z in U] + [(s * (a + (b - a) * t), an(a + (b - a) * t) - .1) for t in (1, .5, 0)]
            h.losa(c[::-s], .14, .46, 'remate'); h.tubo([(s * x, .16, z) for x, z in U], [.055] * 9, 'cal', n=4)

def fachada(h):
    N = cuarto((8.3, 26.5), 1.45, 'n'); esq = [(.95, 26.5), (.95, 26.85), (-.71, 26.85), (-1.72, 25.84), (-1.72, 24.4), (-.71, 23.4), (0, 23.4)]; izq = [(XB, 26.5)] + N + esq + cuarto((0, 16.8), 1.6, 'o'); pil = [(0, 6.55), (-.55, 6.55), (-.55, 4.7), (0, 4.7)]; esp = lambda c: [(x, -y) for x, y in c[::-1]]; camino = izq + pil + esp(pil) + esp(izq)
    van = {}   # vanos por tramo, con la clave de su punto de partida
    van[(0, 23.4)] = [dict(tipo='ovalo', u=2.9, z=12.9, w=1.5, h=1.15, prof=.7, fondo='negro', marco=(.3, .14, 'moldura')), dict(tipo='rect', u=2.85, z=6.85, w=1.65, h=2.2, prof=.8, fondo='ventana', marco=(.38, .12, 'moldura'), cerrado=1)]
    van[(0, 15.2)] = [dict(tipo='arco', u=4.85, z=.48, w=3.3, h=6.55, prof=1.2, fondo='portal', hojas=2, filas=3, marco=(.5, .2, 'moldura')), dict(tipo='circulo', u=4.6, z=14.35, w=2.5, prof=.6, fondo='celosia', marco=(.5, .22, 'moldura'), n=16)]
    van[(0, 4.7)] = [dict(tipo='arco', u=4.7, z=.48, w=3.65, h=7.15, prof=1.2, fondo='portal', hojas=2, filas=4, marco=(.55, .22, 'moldura'))]
    van[(0, -6.55)] = [dict(tipo='arco', u=3.85, z=.48, w=3.3, h=6.55, prof=1.2, fondo='portal', hojas=2, filas=3, marco=(.5, .2, 'moldura')), dict(tipo='circulo', u=3.75, z=14.35, w=2.5, prof=.6, fondo='celosia', marco=(.5, .22, 'moldura'), n=16)]
    van[(0, -18.4)] = [dict(tipo='rect', u=1.5, z=13.8, w=1.3, h=2.1, prof=.35, fondo='cantera', marco=(.3, .1, 'moldura'), cerrado=1)]
    for a, b in zip(camino, camino[1:]):
        k = (round(a[0], 2), round(a[1], 2)); v = van.get(k if k[0] or k[1] else k, []) if abs(a[0]) < .01 and abs(b[0]) < .01 else []; h.muro(a, b, -2, 18.2, 'cantera' if v or (abs(a[0]) < .01 and abs(b[0]) < .01) else 'sillar', v)
    h.barrido(camino, ANT, 'moldura', cerrado=False)
    zoc = [(.3, -2), (.3, 1.15), (.12, 1.5), (0, 1.6)]; q = [i for i, p in enumerate(camino)]; ix = lambda p: min(q, key=lambda i: hypot(camino[i][0] - p[0], camino[i][1] - p[1]))   # el zócalo se corta en las puertas
    h.barrido(camino[:ix((0, 15.2)) + 1] + [(0, 13.6)], zoc, 'moldura', cerrado=False); h.barrido([(0, 7.2)] + camino[ix((0, 6.55)):ix((0, 4.7)) + 1], zoc, 'moldura', cerrado=False); h.barrido(camino[ix((0, -4.7)):ix((0, -6.55)) + 1] + [(0, -7.2)], zoc, 'moldura', cerrado=False); h.barrido([(0, -13.6)] + camino[ix((0, -15.2)):], zoc, 'moldura', cerrado=False)
    for c in (izq, esp(izq)):   # junquillos en las aristas de los contrafuertes
        h.repite(lambda: h.torno([(.1, 0), (.1, 16.5)], 'moldura', n=6), [(x, y, 1.6) for x, y in c if x < -.1 or abs(y) > 26.6])
    h.tapa(izq + [(XB, 15.2)], 21.28, 'remate'); h.tapa([(XB, -15.2)] + esp(izq), 21.28, 'remate')
    for y in (10.4, 0, -10.4):
        with h.frente((0, y + 5), (0, y - 5)): (portada_central if not y else portada_lateral)(h)
    for s in (1, -1):   # espalda de las torres
        a, b = ((XB, 15.3), (XB, 26.5)) if s > 0 else ((XB, -26.5), (XB, -15.2)); h.muro(a, b, -2, 21.3, 'cantera', [dict(tipo='rect', u=8.2 if s > 0 else 3., z=13., w=1.2, h=1.5, prof=.6, fondo='negro', marco=(.25, .1, 'moldura'), cerrado=1)]); h.barrido([a, b], [(0, 20.5), (.4, 20.8), (.45, 21.2), (0, 21.3)], 'moldura', cerrado=False, tapas=False)
    # frontón curvo, relieve y reloj
    with h.frente((0, 14.8), (0, -14.8)):
        r, cz, t = 19.68, 8.22, atan2(21.2 - 8.22, 14.75); A = arco(0, cz, r, t, pi - t, 44); ri = r - 1.; ti = atan2(21.2 - cz, sqrt(ri * ri - (21.2 - cz) ** 2)); I = arco(0, cz, ri, ti, pi - ti, 40)
        h.plano([(x, .35, z) for x, z in I], 'cantera'); h.plano([(x, 1.7, z) for x, z in A[::-1]], 'ocre'); h.moldura([(x, 1.7, z) for x, z in arco(0, cz, r - 1.9, ti + .06, pi - ti - .06, 30)[::-1]], (0, 1, 0), [(0, 0), (0, .25), (.22, .25), (.22, 0)], 'ocre'); h.caja(-13., 1.7, 22, 13., 2.05, 23.6, 'ocre'); h.caja(-3.4, 1.7, 22, 3.4, 2.2, 27., 'ocre'); h.caja(-3.3, 2.2, 22, 3.3, 5.6, 24.5, 'ocre'); h.plano([(3.7, 6.1, 24.3), (-3.7, 6.1, 24.3), (-3.7, 2.2, 25.9), (3.7, 2.2, 25.9)], 'piso'); h.caja(-3.7, 2.2, 24.2, 3.7, 6.1, 24.32, 'barro', base='barro'); h.moldura([(x, 0, z) for x, z in I], (0, -1, 0), [(0, -.4), (0, .5), (.22, .62), (.22, .78), (.62, .82), (.62, .95), (1., .95), (1., -1.75)], 'arco'); h.tubo([(x, -.52, z + .05) for x, z in I], [.055] * len(I), 'cal', n=4)
        h.caja(-14.9, -.5, 21.2, 14.9, .4, 21.34, 'moldura')
        an = lambda x: cz + sqrt(r * r - x * x)
        remate_goticos(h, [3.9, 5.35, 6.8, 8.2, 9.6, 10.95, 12.25, 13.5], an); h.repite(lambda: h.bola(0, 0, 0, .085, 'claro', 6, 4), [(s * x, -.12, an(x) - .12) for x in (.7, 2.1, 3.5, 4.9, 6.3, 7.7, 9., 10.3, 11.6, 12.8, 13.9) for s in (-1, 1)])
        relieve(h); reloj(h)
    for s in (-1, 1):   # pedestales mochos sobre los contrafuertes
        for y in (25.1, 16.6): h.torno([(1.9, 0), (1.85, .45), (1.25, 1.55), (1.3, 1.75), (1.3, 2.3)], 'moldura', 1.35, s * y, 21.25, n=4, suave=False, g=45); h.prisma([(-1.2, s * y - .9 ), (1.2, s * y - .9), (1.2, s * y + .9), (-1.2, s * y + .9)], 21.25, 21.75, 'remate')
        h.torno([(1.5, 0), (1.05, 1.5), (1.1, 2.2)], 'moldura', 8.3, s * 26.3, 21.25, n=8, suave=False, g=22.5)

def relieve(h):
    m = 'marmol'; h.caja(-4.85, -.42, 21.2, 4.85, .5, 21.62, m); [h.bulto(s * 3.95, -.05, 21.62, .95, .4, .24, m, 10, 4) for s in (-1, 1)]
    for a, y, z0, z1 in ((1.74, .74, 21.62, 21.84), (1.52, .55, 21.84, 22.02), (1.4, .46, 22.02, 22.34), (1.56, .58, 22.34, 22.46), (1.78, .74, 22.46, 22.7)): h.caja(-a, -y, z0, a, .5, z1, m, base=m)
    with h.fino(1.6):
        for s, d in ((-1, 0.), (1, .08)):   # un lado y su par
            A = lambda x, z, r0, r1, a0, a1, n, al, y=0., c=0., **k: abanico(h, -s * x + d, z, r0, r1, *((a0, a1) if s < 0 else (180 - a0, 180 - a1)), n, al, m, y, -c * s, **k)
            [h.bulto(-s * x + d, .42, z, a, b, c, m, 12, 5) for x, z, a, b, c in ((-3., 23.9, 1.3, .3, 1.4), (-1.7, 24.6, .8, .34, .75))]
            A(-2.95, 23.9, .5, 1.98, 74, 264, 14, .4, .12, 22, ancho=.42, arriba=.62); A(-1.75, 24.6, .16, 1.0, 28, 262, 11, .4, .0, -26, ancho=.46, arriba=.8); A(-2.75, 23.8, .08, .8, 60, 262, 9, .36, -.1, 30, ancho=.46); A(-.95, 25.05, .1, .55, 0, 235, 6, .32, -.12, 25)
            h.figura(s * 2.32 + d, -.42, 21.62, 1.95, m, tocado='velo'); h.bulto(s * 2.66 + d, -.12, 22.1, .4, .36, .5, m, 8, 4)
        h.bulto(.05, .4, 23.6, 1.1, .4, .95, m, 12, 5); abanico(h, .05, 23.75, .3, 1.42, 170, 370, 12, .36, m, -.16); abanico(h, .05, 24.2, .15, .72, 10, 170, 7, .3, m, -.12); h.figura(.05, -.42, 23.4, 1.75, m, tocado='velo')
        for x, z in ((-.62, 24.75), (.7, 24.8), (-.35, 25.35), (.45, 25.4), (1.15, 25.15), (-1.2, 25.35)): h.bulto(x, -.3, z, .19, .2, .22, m, 7, 4)

def reloj(h):   # cuerpo gótico oscuro sobre la clave del arco
    z = 27.35; m = 'gotico'; h.caja(-3.6, -.35, z - .9, 3.6, 1.5, z + .12, m)
    h.losa([(-1.4, z), (1.4, z), (1.4, z + 4.3), (-1.4, z + 4.3)], .05, 1.3, m)
    with h.fino(2.4): h.disco(0, .03, z + 1.65, .68, 'reloj')
    h.moldura([(.68 * cos(2 * pi * i / 24), .05, z + 1.65 + .68 * sin(2 * pi * i / 24)) for i in range(24)], (0, -1, 0), [(0, 0), (0, .14), (.1, .16), (.16, 0)], m, cerrada=True)
    for x in (-.5, 0, .5): h.plano([(x + a, .045, b) for a, b in vano('ojival', 0, z + 2.55, .24, .62)], 'negro'); h.moldura([(x + a, .05, b) for a, b in vano('ojival', 0, z + 2.55, .24, .62)], (0, -1, 0), [(0, 0), (0, .06), (.07, .06), (.07, 0)], 'remate', cerrada=True)
    h.repite(lambda: h.losa([(-.045, 0), (.045, 0), (.08, .42), (-.08, .42)], -.16, .05, 'remate', atras=False), [(-.93 + .186 * i, 0, z + 3.32) for i in range(11)]); h.barrido([(-1.02, .1), (-1.02, -.2), (1.02, -.2), (1.02, .1)], [(0, z + 3.72), (.06, z + 3.78), (.06, z + 3.94), (.16, z + 4.), (.16, z + 4.12), (0, z + 4.16)], 'remate', cerrado=False)
    with h.fino(1.4):   # corona labrada
        h.losa([(-1.02, z + 4.1), (1.02, z + 4.1), (1.12, z + 4.9), (.95, z + 5.5), (.5, z + 5.85), (0, z + 5.95), (-.5, z + 5.85), (-.95, z + 5.5), (-1.12, z + 4.9)], .05, .9, m); abanico(h, 0, z + 4.25, .35, 1.5, 18, 162, 9, .3, 'remate', .03, 0); abanico(h, -.45, z + 4.75, .1, .5, 30, 330, 7, .22, m, -.16, 25); abanico(h, .45, z + 4.75, .1, .5, 150, -150, 7, .22, m, -.16, -25); h.bulto(0, -.12, z + 4.75, .2, .22, .36, 'remate', 8, 5)
    for s in (-1, 1):
        h.losa([(s * 1.4, z), (s * 3., z), (s * 3., z + 4.25), (s * 1.4, z + 4.25)][::s], .1, 1.2, m, huecos=[vano('ojival', s * 1.93, z + .12, .62, 3.5)][::1]); h.caja(s * 2.25 - .95, 0, z + 4.25, s * 2.25 + .95, 1.3, z + 4.42, m, base=m); h.losa([(s * 3., z), (s * 3.62, z), (s * 3.62, z + 3.9), (s * 3., z + 4.15)][::s], .5, 1.4, m)
        for x, w, a in ((1.24, .46, 5.4), (2.66, .52, 4.25)):   # pilastras labradas
            h.caja(s * x - w / 2, -.22, z, s * x + w / 2, .1, z + a, m); [h.caja(s * x - w / 2 - .07, -.3, z + b, s * x + w / 2 + .07, .1, z + b + .13, 'remate', base='remate') for b in (.05, 1.95, a - .1)]
            with h.fino(2.4): h.malla([[(s * x - w / 2 + .04, -.23, z + .25), (s * x + w / 2 - .04, -.23, z + .25)], [(s * x - w / 2 + .04, -.23, z + a - .15), (s * x + w / 2 - .04, -.23, z + a - .15)]], 'traceria', suave=False, m=lambda i, j, _: (j * .65, i * 3.2))
        h.pinaculo(s * 1.24, -.05, z + 5.4, .36, 1.1, m); h.pinaculo(s * 2.1, .3, z + 4.42, .3, .9, m); h.pinaculo(s * 3.32, .85, z + 3.7, .55, 2.9, m, fuste=.42)
    h.torno([(1.42, 0), (1.45, .07), (.2, .3), (0, .31)], 'hierro', .25, 2.2, z + 6.35, n=8, suave=False); [h.torno([(.045, 0), (.045, 6.4)], 'hierro', .25 + 1.2 * cos(a * pi / 2 + .6), 2.2 + 1.2 * sin(a * pi / 2 + .6), z, n=4) for a in range(4)]; h.caja(-.75, 1.6, z + 4.6, 1.2, 2.8, z + 5.5, 'hierro', base='hierro'); h.torno([(.06, 0), (.035, 7.2)], 'cal', .15, 1.7, z + 2.6, n=5)

def torre(h, s):
    """Una torre desde los 21 m; s: 1 la norte, -1 la sur. Origen en su eje."""
    am = 'amarillo' if s > 0 else 'amarillo_s'; e = 5.62; c = rect(-e, -e, e, e); lados = [(c[i], c[(i + 1) % 4]) for i in range(4)]
    for i, (a, b) in enumerate(lados):
        with h.frente(a, b): h.losa([(-e, 21.2), (e, 21.2), (e, 23.3), (-e, 23.3)], 0, .5, 'crema' if s > 0 else 'ladrillo', atras=False); X = np.linspace(0, 1, 9); Q = [(-1.15, 21.2), (-1.12, 21.55), (-.86, 22.), (-.52, 22.45), (-.3, 22.9), (-.26, 23.2)]; [(h.malla([[(x0, y, z), (x1, y, z)] for y, z in Q], 'moldura'), [h.plano([(x, y, z) for y, z in Q] + [(x, .1, 23.2), (x, .1, 21.2)], 'moldura') if d < 0 else h.plano(([(x, y, z) for y, z in Q] + [(x, .1, 23.2), (x, .1, 21.2)])[::-1], 'moldura') for x, d in ((x0, -1), (x1, 1))]) for x0, x1 in ((-e - .02, -e + 1.95), (e - 1.95, e + .02))]
    h.barrido(c, [(0, 23.1), (.28, 23.25), (.32, 23.5), (0, 23.52)], 'moldura'); e = 5.42; c = rect(-e, -e, e, e); h.tapa(c, 23.51, 'barro')
    # campanario: dos arcos por lado, paneles rosados y mampostería oscura
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        with h.frente(a, b):
            v = [vano('arco', x, 23.5, 2.2, 5.0, 14) for x in (-2.18, 2.18)]; h.losa([(-e, 23.5), (e, 23.5), (e, 30.3), (-e, 30.3)], 0, .95, 'tezontle', huecos=[q[:] for q in v], canto='cantera2')
            for x in (-2.18, 2.18): h.moldura([(x + a, 0, b) for a, b in vano('arco', 0, 23.5, 2.2, 5., 14)[2:]], (0, -1, 0), [(0, 0), (0, .16), (.12, .2), (.36, .14), (.44, .2), (.52, .16), (.52, 0)], 'rosa'); [h.caja(x + d * 1.36 - .34, -.24, 27.1, x + d * 1.36 + .34, 0, 27.42, 'rosa', base='rosa') for d in (-1, 1)]; [h.caja(x + d * 1.19 - .1, -.13, 23.5, x + d * 1.19 + .1, 0, 27.1, 'rosa') for d in (-1, 1)]
            for x0, x1 in ((-e, -3.28), (-1.08, 1.08), (3.28, e)):
                x0 += .02 if x0 < -5 else .2; x1 -= .02 if x1 > 5 else .2; n = 4; k = (27.02 - 23.5 - .15) / n; h.losa([(x0, 23.5), (x1, 23.5), (x1, 27.02), (x0, 27.02)], -.15, 0, 'rosa', atras=False, huecos=[rect(x0 + .3, 23.65 + k * q, x1 - .3, 23.5 + k * (q + 1)) for q in range(n)])
            for x in (-e + .44, 0, e - .44): h.caja(x - .43, -.12, 27.1, x + .43, 0, 29.2, 'rosa'); h.caja(x - .5, -.2, 29.2, x + .5, 0, 29.5, 'rosa', base='rosa')
            h.repite(lambda: h.caja(-.075, -.52, 0, .075, 0, .13, 'rosa', base='rosa'), [(-e + .15 + .262 * q, 0, 30.86) for q in range(41)])
            for x in (-2.18, 2.18):   # baranda y campana
                h.caja(x - 1.1, .1, 24.35, x + 1.1, .16, 24.42, 'hierro'); h.repite(lambda: h.caja(-.02, 0, 0, .02, .04, .85, 'hierro'), [(x - .95 + .19 * k, .11, 23.5) for k in range(11)]); h.torno([(.6, 0), (.55, .1), (.41, .4), (.34, .85), (.25, 1.05), (.08, 1.16), (0, 1.17)], 'bronce', x, 1.1, 26.05, n=14); h.caja(x - 1.1, 1.02, 27.2, x + 1.1, 1.18, 27.4, 'tronco')
    h.tapa(rect(-4.5, -4.5, 4.5, 4.5), 30.1, 'negro', abajo=True)
    h.barrido(c, [(0, 29.55), (.12, 29.6), (.12, 29.95), (.06, 30.), (.06, 30.65), (.3, 30.8), (.34, 30.95), (.85, 31.1), (.88, 31.3), (1.02, 31.45), (1.02, 31.55), (.42, 31.62)], 'moldura'); h.barrido(c, [(.42, 31.62), (.42, 32.5), (.52, 32.58), (.52, 32.78), (-.1, 32.8)], 'arco'); h.tapa(rect(-5.35, -5.35, 5.35, 5.35), 32.79, 'remate')
    # segundo cuerpo: octágono de lados desiguales con óvalos pareados y ménsulas en las esquinas
    e, k = 4.72, 2.62; o = [(-k, -e), (k, -e), (e, -k), (e, k), (k, e), (-k, e), (-e, k), (-e, -k)]
    for i in range(8):
        a, b = o[i], o[(i + 1) % 8]
        with h.frente(a, b) as L:
            if i % 2 == 0:
                v = [vano('ovalo', x, 35.75, 1.42, 2.85, 16) for x in (-1.2, 1.2)]; h.losa([(-L / 2, 32.7), (L / 2, 32.7), (L / 2, 38.6), (-L / 2, 38.6)], 0, .8, 'cantera2', huecos=v)
                for q in v: h.moldura([(x, 0, z) for x, z in q], (0, -1, 0), [(0, 0), (0, .2), (.12, .28), (.2, .14), (.32, .24), (.4, .12), (.5, .2), (.56, 0)], 'moldura', cerrada=True)
                abanico(h, 0, 36.35, .1, 1.35, 38, 142, 7, .2, 'moldura', 0); abanico(h, 0, 35.3, .1, 1.1, 238, 302, 4, .18, 'moldura', 0); h.bulto(0, -.05, 37.75, .3, .22, .22, 'moldura', 8, 4)
                for x in (-L / 2 + .16, L / 2 - .16): h.caja(x - .16, -.16, 32.8, x + .16, 0, 38.5, 'moldura')
            else:
                h.muro((-L / 2, 0), (L / 2, 0), 32.7, 38.6, 'cantera2')   # ménsula: rollo arriba, garganta y panza con tres estrías
                S = [(0, 33.2), (-.95, 33.25), (-1.3, 33.6), (-1.38, 34.1), (-1.2, 34.7), (-.86, 35.3), (-.6, 35.9), (-.48, 36.6), (-.55, 37.1), (-.8, 37.35), (-.92, 37.7), (-.8, 38.02), (0, 38.05)]; X = np.linspace(-.66, .66, 13)
                h.malla([[(x, y * (1 - .11 * (1 - abs(sin(pi * (x / .66 + 1) * 1.5)) ** .6)), z) for x in X] for y, z in S], 'moldura')
                for x, d in ((-.66, 1), (.66, -1)): h.plano([(x, y * .9, z) for y, z in S][::d], 'moldura')
                h.caja(-.8, -1.5, 32.7, .8, 0, 33.2, 'moldura')
    h.barrido(o, [(0, 38.05), (.1, 38.1), (.1, 38.4), (.35, 38.55), (.4, 38.7), (.55, 38.75), (.55, 38.95), (0, 39.02)], 'moldura'); h.tapa(o, 39., 'remate'); h.tapa(rect(-3.9, -3.9, 3.9, 3.9), 38.3, 'negro', abajo=True)
    # aguja de azulejo: ocho caras con cintas azul y blanco en las aristas
    r0, r1, z0, z1 = 5.15, 1.12, 39., 63.4 if s > 0 else 63.; h.torno([(r0, z0), (r1, z1)], am, n=8, suave=False, g=22.5); L = hypot(z1 - z0, r0 - r1)
    for i in range(8):
        t = radians(22.5 + 45 * i); d, w = (cos(t), sin(t)), (-sin(t), cos(t)); P = lambda f, a, b: ((r0 + (r1 - r0) * f + b) * d[0] + a * w[0], (r0 + (r1 - r0) * f + b) * d[1] + a * w[1], z0 + (z1 - z0) * f + b * .16); g = lambda f: 1.62 - .6 * f; R = np.linspace(0, 1, 5)
        with h.fino(2.4): h.malla([[P(f, .2 * g(f) * -cos(pi * q / 5), .02 + .2 * g(f) * sin(pi * q / 5)) for q in range(6)] for f in R], 'cinta', m=lambda i, j, p, L=L: (j * .2, i / 4 * L))
        for e in (-1, 1): h.malla([[P(f, u * g(f), v) for u, v in ((-.4 * e, -.17), (-.38 * e, .03), (-.19 * e, .06))][::e] for f in R], 'loza', suave=False)
    h.torno([(1.3, z1 - .1), (1.34, z1 + .06), (1.1, z1 + .16), (.24, z1 + 1.05), (.12, z1 + 1.15)], 'loza', n=8, suave=False, g=22.5); h.cruz(0, 0, z1 + 1.05, 2.5, 'hierro', g=90, e=.05, abre=.5); h.torno([(.035, 0), (.02, 2.)], 'hierro', z=z1 + 3.5, n=4); [h.tubo([(0, 0, z1 + 2.42), (0, 1.05 * cos(a), z1 + 2.42 + 1.05 * sin(a))], [.035, .012], 'hierro', n=3) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4, pi / 8, 3 * pi / 8, 5 * pi / 8, 7 * pi / 8, 9 * pi / 8, 11 * pi / 8, 13 * pi / 8, 15 * pi / 8)]
    for i in range(4):   # cartelas de cantera al pie de cada cara y pináculos en las esquinas
        with h.en(0, 0, 0, 90 * i):
            h.losa([(-.8, 39.), (.8, 39.), (.82, 39.7), (.98, 40.7), (1.16, 41.6), (-1.16, 41.6), (-.98, 40.7), (-.82, 39.7)], -5.0, -3.6, 'moldura'); h.caja(-1.34, -5.2, 41.6, 1.34, -3.6, 41.78, 'remate', base='remate'); h.caja(-1.24, -5.1, 41.78, 1.24, -3.6, 41.98, 'moldura'); h.losa([(-1.02, 41.98), (1.02, 41.98), (.96, 42.22), (.62, 42.3), (.5, 42.58), (.2, 42.62), (0, 42.76), (-.2, 42.62), (-.5, 42.58), (-.62, 42.3), (-.96, 42.22)], -4.9, -3.6, 'moldura')
            h.moldura([(.66 * cos(2 * pi * j / 14), -5., 40.2 + .46 * sin(2 * pi * j / 14)) for j in range(14)], (0, -1, 0), [(0, 0), (0, .12), (.1, .16), (.17, 0)], 'moldura', cerrada=True); h.bulto(0, -4.98, 40.2, .62, .3, .42, 'gotico', 10, 5)
        x, y = [(1, 1), (-1, 1), (-1, -1), (1, -1)][i]; x *= 3.72; y *= 3.72
        h.torno([(1., 0), (1., .3), (.92, .4), (.92, 3.5), (1.06, 3.6), (1.06, 3.85), (.95, 3.9)], 'moldura', x, y, 39., n=4, suave=False)
        for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            q, p = .66, .655; c = [(x + a * q - b * -1 * p * s_ if a else x + s_ * p * (-b), y + b * q if b else y + s_ * p * a, z_) for s_, z_ in ((-1, 39.42), (1, 39.42), (1, 42.45), (-1, 42.45))]
            with h.en(x + a * q, y + b * q, 39.42, atan2(a, -b) * 180 / pi), h.fino(2.): h.malla([[(-p, 0, 0), (p, 0, 0)], [(-p, 0, 3.05), (p, 0, 3.05)]], 'traceria', suave=False, m=lambda i, j, _: (j * 1.3, i * 3.2))
        h.torno([(.92, 0), (.07, 7.9)], am, x, y, 42.85, n=8, suave=False)
        for j in range(8):
            t = 2 * pi * j / 8; F = lambda f, a, k: (x + (.93 * (1 - f) + .07) * cos(t + a * (1 + f)) * k, y + (.93 * (1 - f) + .07) * sin(t + a * (1 + f)) * k, 42.85 + 7.95 * f)
            h.malla([[F(f, a, k) for a, k in ((-.23, .99), (0, 1.1), (.23, .99))] for f in (0, .5, 1)], 'loza', suave=False); h.malla([[F(f, a, 1.115) for a in (-.05, .05)] for f in (0, .5, .9)], 'negro', suave=False)

def ventana(h, u, z, w, a, marco=.28, dintel=True, fondo='ventana', mat='moldura', balcon=False):   # ya dentro de «frente»: solo lo sobrepuesto
    h.plano([(u - w / 2, -.02, z), (u + w / 2, -.02, z), (u + w / 2, -.02, z + a), (u - w / 2, -.02, z + a)], fondo, org=(u, z)); h.moldura([(u - w / 2, 0, z), (u + w / 2, 0, z), (u + w / 2, 0, z + a), (u - w / 2, 0, z + a)], (0, -1, 0), [(0, 0), (0, .16), (marco, .16), (marco, 0)], mat, cerrada=True)
    if dintel: h.caja(u - w / 2 - marco - .15, -.42, z + a + marco + .25, u + w / 2 + marco + .15, 0, z + a + marco + .45, mat, base=mat); h.caja(u - w / 2 - marco, -.1, z + a + marco, u + w / 2 + marco, 0, z + a + marco + .25, mat)
    if balcon: h.caja(u - w / 2 - .5, -.75, z - .2, u + w / 2 + .5, 0, z, mat, base=mat); h.caja(u - w / 2 - .45, -.72, z + .95, u + w / 2 + .45, -.68, z + 1., 'hierro'); h.repite(lambda: h.caja(-.02, -.02, 0, .02, .02, .98, 'hierro'), [(u - w / 2 - .45 + (w + .9) * k / 12, -.7, z) for k in range(13)])

def bovedas(h, x0, x1, y0, y1, nx, ny, z, f, mat='piso', paso=1.6):
    """Azotea de bóvedas: lomas bajas, una por tramo."""
    X, Y = np.linspace(x0, x1, int((x1 - x0) / paso) + 1), np.linspace(y0, y1, int((y1 - y0) / paso) + 1); b = lambda t, n: np.abs(np.sin(np.pi * t * n)) ** .8; F = [[(x, y, z + f(j / (len(X) - 1) * nx, i / (len(Y) - 1) * ny) * b(j / (len(X) - 1), nx) * b(i / (len(Y) - 1), ny)) for j, x in enumerate(X)] for i, y in enumerate(Y)]; h.malla(F, mat)

def nave(h):
    i0 = len(h.P)
    X = [23.2, 32.9, 42.6, 52.3, 61.7]; bay = [13.5] + X
    for s in (1, -1):
        Y = 15.8 if s > 0 else -15.5; a, b = ((62.5, Y), (XB, Y)) if s > 0 else ((XB, Y), (62.5, Y)); u = lambda x: 62.5 - x if s > 0 else x - XB; v = []
        for p, q in zip(bay, bay[1:]): m = (p + q) / 2 + (.8 if p < 14 else 0); v += [dict(tipo='rect', u=u(m), z=16.9, w=1.7, h=1.95, prof=.6, fondo='ventana', marco=(.25, .08, 'moldura'), cerrado=1)] + ([dict(tipo='circulo', u=u(m + d), z=17.6, w=1.15, prof=.5, fondo='negro', marco=(.22, .08, 'moldura'), n=8) for d in (-2.75, 2.75)] if p > 14 else [])
        if s > 0: v.append(dict(tipo='arco', u=u(37.7), z=.3, w=3.2, h=6.2, prof=1.2, fondo='portal', hojas=2, marco=(.55, .25, 'moldura')))
        with h.fino(.8): h.muro(a, b, -2, 21.6, 'cantera', v)
        n = 'n' if s > 0 else 's'; h.barrido([a, b], [(0, 21.3), (.15, 21.4), (.2, 21.6), (.5, 21.75), (.55, 22.05), (0, 22.1)], 'moldura', cerrado=False)
        for x in X:
            c = rect(x - .95, Y - (.1 if s > 0 else 1.55), x + .95, Y + (1.55 if s > 0 else .1)); h.prisma(c, -2, 21.4, 'cantera', tapa='remate'); h.barrido(c, [(0, 11.6), (.16, 11.75), (.16, 12.05), (0, 12.2)], 'moldura'); h.barrido(c, [(0, 21.2), (.2, 21.4), (.45, 21.6), (.45, 21.95), (0, 22.)], 'moldura'); h.tapa(c, 21.98, 'remate')
            y = Y + s * .75; h.caja(x - .85, y - .85, 21.98, x + .85, y + .85, 23.4, 'moldura'); h.torno([(1.15, 0), (1.15, .2), (.8, .35)], 'moldura', x, y, 23.4, n=4, suave=False, g=45); h.torno([(r * .8, z * .78) for r, z in ((.62, 0), (.68, .25), (.55, .5), (.25, .75), (.4, .9), (.28, 1.1), (.3, 1.3), (.16, 1.5), (.2, 1.7), (.1, 2.1), (.12, 2.25), (0, 2.9))], 'remate', x, y, 23.7, n=8, filo=50)
        for p, q in zip([17.6] + [x + .95 for x in X], [x - .95 for x in X]): h.balaustrada([(p, Y + s * .1), (q, Y + s * .1)], 22.05, 'moldura', 1.35, .5, 9, .4, r=.13, n=5)
    bovedas(h, 1.5, 62.6, -15.4, 15.7, 6, 3, 22.0, lambda i, j: 1.75 if 1 < j < 2 else 1.15); h.caja(61.6, -15.4, 22, 62.5, 15.7, 22.5, 'cal')
    for y in (-5., 5.): h.malla([[(20, y - .5, 23.3), (45, y - .5, 23.3)], [(20, y + .5, 23.55), (45, y + .5, 23.55)]], 'solar', suave=False, m=lambda i, j, p: (j * 25., i * 1.7)); h.malla([[(45, y - .5, 23.27), (20, y - .5, 23.27)], [(45, y + .5, 23.52), (20, y + .5, 23.52)]], 'hierro', suave=False); h.repite(lambda: h.caja(-.04, -.04, 0, .04, .04, 1.2, 'cal'), [(20.5 + 3. * k, y + d, 22.3) for k in range(9) for d in (-.35, .35)])
    h.repite(lambda: (h.caja(-.22, -.22, 0, .22, .22, .55, 'piso'), h.caja(-.3, -.3, .55, .3, .3, .66, 'remate')), [(6.6 + 10.18 * i, y, 23.) for i in range(6) for y in (-10.2, .1, 10.4)])
    with h.en(0, 0, 0):   # torrecilla de rejas entre los páneles
        for x in (43, 45.4): [h.torno([(.05, 0), (.05, 4.2)], 'hierro', x, y, 23.3, n=4) for y in (-1.2, 1.2)]
        for z in (24.8, 26.2, 27.5): h.barrido(rect(43, -1.2, 45.4, 1.2), [(.04, z), (.04, z + .08)], 'hierro')
    estira(h, i0, (-2, -2), (0, 0), (6.5, 7.9), (12.2, 12.6), (16.9, 15.6), (18.85, 17.6), (21.3, 19.45), (22.05, 20.25), (23.4, 21.55), (30, 28.15))
    for s in (1, -1):   # torreones de las escaleras
        t = 16.7 if s > 0 else -16.4; h.torno([(1.78, -2), (1.78, 25.3), (2., 25.45), (2., 25.75), (1.75, 25.85), (1.7, 26.1), (1.45, 26.8), (.85, 27.35), (.2, 27.55)], 'cantera', 15.5, t, 0, n=20); h.bola(15.5, t, 27.5, .34, 'remate', 8, 5)
        for z in (8, 14, 20): h.caja(15.5 - .15, t + s * 1.7 - .1, z, 15.5 + .15, t + s * 1.7 + .1, z + .9, 'negro')

def oriente(h):
    i0 = len(h.P)
    # crucero que carga la cúpula, terrazas de dos pisos y su azulejo
    c = [(62.4, -8.9), (76.7, -8.9), (76.7, 8.9), (62.4, 8.9)]
    for a, b in zip(c, c[1:]):
        L = hypot(b[0] - a[0], b[1] - a[1]); norte = a[1] != b[1]; v = [dict(tipo='rebajado', u=L / 2, z=15.1 if not norte else 9., w=6.4, h=4.6 if not norte else 8., f=2.6, prof=.6, fondo='celosia', marco=(.45, .15, 'moldura'))]; h.muro(a, b, -2, 21.6, 'lila' if not norte else 'cantera', v)
    h.muro((62.5, -15.5), (62.5, -8.9), 9, 21.6, 'cantera'); h.muro((62.5, 8.9), (62.5, 15.8), 9, 21.6, 'cantera'); [h.barrido(q, [(0, 21.3), (.2, 21.6), (.5, 21.75), (.55, 22.05), (0, 22.1)], 'moldura', cerrado=False, tapas=False) for q in ([(62.5, -15.5), (62.5, -8.9)], [(62.5, 8.9), (62.5, 15.8)])]
    h.cornisa(c, 20.6, 1.2, .7, 'moldura'); h.tapa(c, 21.79, 'remate'); h.repite(lambda: (h.caja(-1., -1., 0, 1., 1., .8, 'moldura'), h.piramide(0, 0, .8, 1.9, 3.6, 'remate')), [(x, y, 21.75) for x in (63.9, 75.5) for y in (-7.7, 7.7)]); h.repite(lambda: h.caja(-.8, -.8, 0, .8, .8, 23.7, 'cantera'), [(x, y, -2) for x in (76.4,) for y in (-8.7, 8.7)])
    cx, cy = 69.55, 0.; o = regular(cx, cy, 6.55, 8)
    for i in range(8):
        a, b = o[i], o[(i + 1) % 8]
        with h.frente(a, b) as L:
            w = L / 2; f = [(-w, 21.7), (w, 21.7), (w, 24.6)] + arco(0, 24.35, w * .96, .1, pi - .1, 14) + [(-w, 24.6)]; h.losa(f, 0, 1.6, 'remate', huecos=[vano('circulo', 0, 24.1, 2.55, n=12)], atras=False); h.moldura([(x, 0, z) for x, z in vano('circulo', 0, 24.1, 2.55, n=12)], (0, -1, 0), [(0, 0), (0, .22), (.42, .22), (.42, 0)], 'moldura', cerrada=True); h.plano([(x, .7, z) for x, z in vano('circulo', 0, 24.1, 2.55, n=12)], 'vitral', org=(0, 24.1)); h.moldura([(x, 0, z) for x, z in arco(0, 24.35, w * .96, .1, pi - .1, 14)], (0, -1, 0), [(-.3, 0), (-.3, .3), (.12, .38), (.12, -1.2)], 'moldura')
        with h.en(*a, 0, 180 / pi * atan2(a[1] - cy, a[0] - cx) + 90):   # voluta, pedestal y jarrón en cada arista
            h.caja(-.5, -.75, 21.7, .5, .6, 24.7, 'moldura'); h.caja(-.62, -.87, 24.7, .62, .7, 25., 'moldura', base='moldura'); h.bulto(0, -1.0, 22.5, .3, .55, .8, 'moldura', 8, 5)
        d = hypot(a[0] - cx, a[1] - cy); h.jarron(cx + (a[0] - cx) * (d + .1) / d, cy + (a[1] - cy) * (d + .1) / d, 25., 3., 'remate')
    R, a0 = 6.25, 24.9; per = []; largo = 0; T = np.linspace(0, 1, 17); per = [(1.38 + (R - 1.38) * cos(t * pi / 2) ** .86, a0 + 7.75 * sin(t * pi / 2) ** 1.02) for t in T]; ac = np.r_[0, np.cumsum([hypot(per[i + 1][0] - per[i][0], per[i + 1][1] - per[i][1]) for i in range(16)])]; fz = lambda z: np.interp(z, [p[1] for p in per], ac)
    with h.fino(1.6): h.torno(per, 'greca', cx, cy, 0, n=48, m=lambda t, r, z: (t / 2 / pi, fz(z) / 9.4))
    linterna(h, cx, cy, 32.55, 1.3, 8, 'cal', 'tapiado', 1., 4.1, 'remate')
    estira(h, i0, (-2, -2), (0, 0), (15.1, 14.3), (19.7, 18.9), (20.6, 19.7), (21.8, 20.8), (24.1, 23.3), (24.9, 24.1), (32.65, 31.95), (80, 79.3)); i0 = len(h.P)
    for s in (1, -1):   # terrazas
        y0, y1 = (8.9, 17.2) if s > 0 else (-26., -8.9); c = [(77.2, y0), (77.2, y1), (62.4, y1), (62.4, y0)] if s > 0 else [(62.4, y0), (77.2, y0), (77.2, y1)]
        if s > 0:
            for a, b in zip(c, c[1:]): h.muro(a, b, -2, 12.4, 'cantera')
            with h.frente(c[1], c[2]):
                for x, z, w, a in ((-3.6, 2.4, 1.5, 2.6), (3.4, 5.2, 1.4, 1.9), (3.4, 1.8, 1.3, 1.2), (-3.6, 8.4, 1.6, 2.2), (3.4, 8.6, 1.4, 1.8)): ventana(h, x, z, w, a, dintel=z > 8)
                for x in (-7.1, 0, 7.1): h.caja(x - .5, -.35, -2, x + .5, 0, 12.2, 'cantera')
            with h.frente(c[0], c[1]): ventana(h, 0, 2.4, 1.6, 3.); ventana(h, 0, 8.4, 1.6, 2.4)
            cc = [(77.2, 8.9), (77.2, 17.2), (62.4, 17.2), (62.4, 15.8)]; h.barrido(cc, [(0, 6.9), (.2, 7.), (.24, 7.3), (0, 7.4)], 'moldura', cerrado=False); h.barrido(cc, [(0, 11.7), (.15, 11.8), (.2, 12.1), (.6, 12.25), (.6, 12.6), (0, 12.65)], 'moldura', cerrado=False); h.tapa(rect(62.4, 8.9, 77.2, 17.2), 12.6, 'piso'); h.balaustrada([(77., 9.2), (77., 17.), (62.6, 17.)], 12.62, 'moldura', 1.35, .5, 7.2, .4, r=.13, n=5, remate=lambda z: h.jarron(0, 0, z, 1.9, 'remate', 8))
        else:
            h.muro((77.2, -26), (77.2, -8.9), -2, 12.4, 'cantera'); h.muro((62.4, -26), (77.2, -26), 9, 12.4, 'cantera'); h.tapa(rect(62.4, -26, 77.2, -8.9), 12.6, 'piso'); h.barrido([(62.4, -15.5), (62.4, -26), (77.2, -26), (77.2, -8.9)], [(0, 11.7), (.15, 11.8), (.2, 12.1), (.6, 12.25), (.6, 12.6), (0, 12.65)], 'moldura', cerrado=False); h.balaustrada([(62.6, -25.8), (77., -25.8), (77., -9.2)], 12.62, 'moldura', 1.35, .5, 5.6, .4, r=.13, n=5, remate=lambda z: h.jarron(0, 0, z, 1.9, 'remate', 8)); h.muro((62.4, -15.5), (62.4, -26), 8, 12.6, 'cantera2')
            with h.frente((77.2, -26), (77.2, -8.9)):
                for x in (-5.6, 0, 5.6): ventana(h, x, 2.4, 1.6, 3.); ventana(h, x, 8.2, 1.6, 2.5)
    estira(h, i0, (-2, -2), (0, 0), (2.4, 2.6), (5.4, 5.6), (6.9, 8.5), (7.4, 9.), (8.2, 10.), (10.7, 12.3), (11.7, 13.7), (12.65, 14.9), (13.97, 16.6), (15.9, 18.6), (60, 62.7))

def linterna(h, x, y, z, r, n, mat, vidrio, e=1., alto=3.4, tejado=None):
    h.torno([(r * 1.35, 0), (r * 1.35, .3), (r * 1.12, .45), (r * 1.12, .8), (r * 1.25, .85), (r * 1.25, 1.)], mat, x, y, z, n=24); z += 1.; h.torno([(r * .82, 0), (r * .82, alto)], vidrio, x, y, z, n=16)
    for i in range(n):
        t = 2 * pi * (i + .5) / n; h.torno([(.17, 0), (.17, .15), (.12, .22), (.11, alto - .3), (.17, alto - .2), (.17, alto)], mat, x + r * cos(t), y + r * sin(t), z, n=8); a = 2 * pi * i / n
        with h.en(x + r * .93 * cos(a), y + r * .93 * sin(a), z, a * 180 / pi + 90): w = r * sin(pi / n) * .98; h.losa([(-w, 0), (-w * .62, 0), (-w * .62, alto - .8)] + arco(0, alto - .8, w * .62, pi, 0, 8)[1:-1] + [(w * .62, alto - .8), (w * .62, 0), (w, 0), (w, alto), (-w, alto)], -.05, .12, mat, atras=False)
    z += alto; h.torno([(r * 1.02, 0), (r * 1.12, .1), (r * 1.12, .3), (r * 1.35, .45), (r * 1.38, .65), (r * 1.05, .72), (r * 1., 1.05), (r * .88, 1.5), (r * .55, 1.95), (r * .3, 2.1), (r * .34, 2.3), (r * .2, 2.5), (r * .2, 3.)], tejado or mat, x, y, z, n=24); h.bola(x, y, z + 2.95, .36 * e, mat, 10, 6)
    for i in range(n): a = 2 * pi * i / n; h.jarron(x + r * 1.22 * cos(a), y + r * 1.22 * sin(a), z + .66, .8, mat, 6)
    h.cruz(x, y, z + 3.6, 2.4, 'hierro', g=90, e=.022, abre=.26)

def sagrario(h):
    i0 = len(h.P); XS, YS = [(-50, -52.4), (0, -2.4), (3.2, -.4), (20.6, 20.1), (36, 35.6), (47.8, 47.8), (90, 90)], [(-90, -87.8), (-54.8, -52.6), (-46.6, -45.1), (-31, -31), (0, 0)]; ZP = (-2, -2), (0, 0), (1.7, 2.2), (9.75, 10.95), (11.85, 13.7), (15.4, 16.9), (17.3, 18.6), (18.9, 20.5), (20.95, 21.8), (60, 60.9)
    Z = 17.3; cor = [(0, Z - 1.5), (.12, Z - 1.4), (.12, Z - .75), (.3, Z - .6), (.36, Z - .4), (.75, Z - .25), (.78, Z + .1), (0, Z + .18)]; ej = -38.75
    # nave y crucero altos; cuartos bajos en las esquinas del sur
    alto = [(3.2, -46.6), (20.6, -46.6), (20.6, -54.6), (36., -54.6), (36., -46.6), (47.8, -46.6), (47.8, -31.), (3.2, -31.)]
    for a, b in zip(alto, alto[1:] + alto[:1]): h.muro(a, b, -2, Z - 1.4, 'cantera')
    h.barrido(alto, cor, 'moldura'); h.tapa(alto, Z + .15, 'piso')
    q = [(3.4, -46.4), (20.8, -46.4), (20.8, -54.4), (35.8, -54.4), (35.8, -46.4), (47.6, -46.4), (47.6, -31.2), (3.4, -31.2)]; h.balaustrada(q, Z + .15, 'moldura', 1.45, .48, 5.2, .42, cerrada=True, r=.14, n=5); h.repite(lambda: (h.caja(-.62, -.62, 0, .62, .62, 1.75, 'moldura'), h.jarron(0, 0, 1.75, 1.75, 'remate', 10)), [(x, y, Z + .15) for x, y in q] + [(4.6, -46.4, Z + .15), (3.4, -45.2, Z + .15), (22, -54.4, Z + .15), (34.6, -54.4, Z + .15), (20.8, -53.2, Z + .15), (35.8, -53.2, Z + .15)])
    for a, b in (((3.2, -31.), (3.2, -46.6)), ((20.6, -46.6), (20.6, -54.6)), ((36., -54.6), (36., -46.6)), ((47.8, -46.6), (47.8, -31.))):
        with h.frente(a, b) as L: [h.caja(x - .55, -.3, 11.5, x + .55, 0, Z - 1.45, 'cantera') for x in (-L / 2 + .55, L / 2 - .55)]; ventana(h, 0, 13., 1.7, 2.1) if L < 10 else None
    estira(h, i0, *ZP); mueve(h, i0, XS, YS); i0 = len(h.P)
    # pórtico: pilares, dos columnas, entablamento y frontón con tres estatuas
    with h.frente((-3.5, -30.2), (-3.5, -45.8)):
        for x in (-7.0, 7.0): c = rect(x - .82, -.0, x + .82, 1.7); h.prisma(c, -2, 9.7, 'cantera'); h.barrido(c, [(.3, -2), (.3, 1.7), (.1, 1.95), (0, 2.)], 'moldura'); h.barrido(c, [(0, 9.), (.1, 9.05), (.1, 9.3), (.25, 9.5), (.25, 9.75), (0, 9.8)], 'moldura')
        for x in (-2.75, 2.75): h.caja(x - 1.15, -.15, -2, x + 1.15, 1.95, 1.7, 'moldura'); h.columna(x, .9, 1.7, 9.75, .78, 'cantera', n=20)
        c = [(-7.85, 3.3), (-7.85, -.1), (7.85, -.1), (7.85, 3.3)]; h.barrido(c, [(0, 9.75), (.08, 9.8), (.08, 10.35), (.16, 10.4), (.16, 10.5), (.02, 10.55), (.02, 11.2), (.3, 11.3), (.4, 11.45), (.75, 11.55), (.8, 11.85), (0, 11.9)], 'moldura', cerrado=False); h.tapa(rect(-7.85, -.1, 7.85, 3.3), 9.76, 'moldura', abajo=True); h.fronton((-8.1, -.1), (8.1, -.1), 11.85, 3.35, 'moldura', vuelo=.9, sale=.7, fondo='cantera', grueso=.7)
        for s in (-1, 1): h.plano([(0, .7, 15.9), (s * 8.9, .7, 12.2), (s * 8.9, 3.3, 12.2), (0, 3.3, 15.9)][::s], 'piso')
        for x, z, a in ((0, 15.6, 1.75), (-6.6, 12.6, 2.2), (6.6, 12.6, 2.2)): h.caja(x - .75, .8, z - 1.2, x + .75, 2.3, z + 1.2, 'moldura'); h.caja(x - .9, .65, z + 1.2, x + .9, 2.45, z + 1.4, 'moldura', base='moldura'); h.figura(x, 1.5, z + 1.4, a, 'marmol')
        # la puerta, los nichos y la reja
        with h.en(0, 3.2): h.porton(3.4, 6.6, filas=5); h.moldura([(-1.7, 0, .4), (-1.7, 0, 6.6), (1.7, 0, 6.6), (1.7, 0, .4)][::-1], (0, -1, 0), [(0, 0), (0, .2), (.5, .2), (.5, 0)], 'moldura'); h.caja(-2.6, -.5, 7.1, 2.6, 0, 7.5, 'moldura', base='moldura'); [(h.plano([(x + a, -.02, b) for a, b in vano('arco', 0, 2.6, 1.7, 3.9)], 'remate'), h.moldura([(x + a, 0, b) for a, b in vano('arco', 0, 2.6, 1.7, 3.9)], (0, -1, 0), [(0, 0), (0, .2), (.25, .2), (.25, 0)], 'moldura', cerrada=True), h.caja(x - .6, -.8, .4, x + .6, 0, 2.6, 'moldura'), h.figura(x, -.4, 2.6, 2.6, 'marmol')) for x in (-4.9, 4.9)]
        for x0, x1 in ((-6.1, -3.6), (3.6, 6.1)): h.caja(x0, .85, 2.3, x1, .93, 2.38, 'hierro'); h.repite(lambda: h.caja(-.025, 0, 0, .025, .05, 2.5, 'hierro'), [(x0 + .2 * k, .87, 0) for k in range(13)])
        h.tapa(rect(-7.8, -.4, 7.8, 3.2), .4, 'moldura'); h.gradas([(3.9, -.4), (-3.9, -.4)][::-1], .4, 2, .2, .4, 'moldura', tapa=False)
    estira(h, i0, *ZP); i0 = len(h.P)
    # la liga con la torre
    h.muro((3., -26.6), (3., -31.), -2, 9.6, 'cantera'); h.barrido([(3., -26.6), (3., -31.)], [(0, 9.), (.3, 9.4), (.3, 9.7), (0, 9.8)], 'moldura', cerrado=False, tapas=False); h.balaustrada([(3.2, -26.8), (3.2, -30.9)], 9.7, 'moldura', 1.3, .48, 9, .4, r=.13, n=5); h.tapa(rect(3., -31., 28.2, -15.5), 9.7, 'piso')
    with h.frente((3., -26.6), (3., -31.)): ventana(h, 0, 3.2, 1.4, 2.5)
    mueve(h, i0, XS, YS); i0 = len(h.P)
    # cuerpos bajos de dos pisos
    for c, lados in (([(20.6, -46.6), (0, -46.6), (0, -54.8), (20.6, -54.8)], 2), ([(36., -54.8), (47.8, -54.8), (47.8, -46.6)], 2)):
        for a, b in zip(c, c[1:]): h.muro(a, b, -2, 11., 'cantera')
        h.barrido(c, [(0, 5.9), (.22, 6.), (.26, 6.35), (.4, 6.5), (.4, 6.7), (0, 6.75)], 'moldura', cerrado=False, tapas=False); h.barrido(c, [(0, 10.3), (.12, 10.4), (.12, 11.), (.3, 11.15), (.7, 11.3), (.74, 11.65), (0, 11.72)], 'moldura', cerrado=False, tapas=False); h.barrido(c, [(.25, -2), (.25, .9), (0, 1.1)], 'moldura', cerrado=False, tapas=False)
    h.tapa(rect(0, -54.8, 20.6, -46.6), 11.7, 'piso'); h.tapa(rect(36., -54.8, 47.8, -46.6), 11.7, 'piso'); h.balaustrada([(.25, -46.9), (.25, -54.5), (20.4, -54.5)], 11.7, 'moldura', 1.4, .48, 6.7, .42, r=.14, n=5, remate=lambda z: h.jarron(0, 0, z, 1.7, 'remate', 9)); h.balaustrada([(36.2, -54.5), (47.5, -54.5), (47.5, -46.9)], 11.7, 'moldura', 1.4, .48, 5.6, .42, r=.14, n=5, remate=lambda z: h.jarron(0, 0, z, 1.7, 'remate', 9))
    for a, b, xs in (((0, -46.6), (0, -54.8), (-.6,)), ((0, -54.8), (20.6, -54.8), (-6.8, 0, 6.8)), ((36., -54.8), (47.8, -54.8), (-2.8, 2.8))):
        with h.frente(a, b) as L:
            for x in xs: ventana(h, x, 2.6, 1.5, 2.); ventana(h, x, 7.6, 1.4, 1.7)
            for x in [-L / 2 + .5, L / 2 - .5] + ([-3.4, 3.4] if L > 20 else []): h.caja(x - .5, -.28, -2, x + .5, 0, 5.95, 'cantera'); h.caja(x - .5, -.28, 6.6, x + .5, 0, 10.35, 'cantera')
    estira(h, i0, (-2, -2), (0, 0), (1.1, 1.5), (2.6, 3.1), (4.6, 5.8), (6., 7.9), (6.7, 8.6), (7.6, 9.9), (9.3, 12.), (10.35, 12.7), (11.72, 14.1), (13.12, 15.6), (14.8, 18.2), (60, 63.4)); mueve(h, i0, XS, YS); i0 = len(h.P)
    # frente sur del crucero, con frontón
    with h.frente((20.6, -54.6), (36., -54.6)):
        for x in (-6.9, -3.3, 3.3, 6.9): h.caja(x - .62, -.6, -2, x + .62, 0, 9.7, 'cantera'); h.barrido([(x - .62, 0), (x - .62, -.6), (x + .62, -.6), (x + .62, 0)], [(0, 9.), (.14, 9.1), (.14, 9.4), (.28, 9.7), (0, 9.75)], 'moldura', cerrado=False, tapas=False)
        c = [(-7.7, 0), (-7.7, -.65), (7.7, -.65), (7.7, 0)]; h.barrido(c, [(0, 9.7), (.08, 9.75), (.08, 10.35), (.02, 10.45), (.02, 11.1), (.35, 11.3), (.7, 11.45), (.75, 11.75), (0, 11.8)], 'moldura', cerrado=False); h.tapa(rect(-7.7, -.65, 7.7, 0), 9.72, 'moldura', abajo=True); h.fronton((-7.9, -.65), (7.9, -.65), 11.75, 3.2, 'moldura', vuelo=.65, sale=.65, fondo='cantera', grueso=.65); [h.plano([(0, -.1, 15.55), (s * 8.6, -.1, 12.05), (s * 8.6, 0, 12.05), (0, 0, 15.55)][::-s], 'moldura') for s in (-1, 1)]
        h.porton(3.2, 6.2, filas=5); h.moldura([(1.6, 0, .3), (1.6, 0, 6.2), (-1.6, 0, 6.2), (-1.6, 0, .3)], (0, -1, 0), [(0, 0), (0, .3), (.5, .3), (.5, 0)], 'moldura'); h.caja(-2.6, -.6, 6.7, 2.6, 0, 7.05, 'moldura', base='moldura'); [ventana(h, x, 2.8, 1.4, 2.4) for x in (-5.1, 5.1)]; h.caja(-2.6, -1.4, 0, 2.6, 0, .3, 'moldura')
    estira(h, i0, *ZP); mueve(h, i0, XS, YS); cupula_sagrario(h, 27.8, -38.6, 18.2)
    # páneles solares y tinacos
    for x, y, z in ((8.2, -38.4, 18.85), (27.9, -49., 18.85), (11., -49., 14.15)): h.malla([[(x - 4, y - 1.4, z + .5), (x + 4, y - 1.4, z + .5)], [(x - 4, y + 1.4, z + 1.5), (x + 4, y + 1.4, z + 1.5)]], 'solar', suave=False, m=lambda i, j, p: (j * 8.5, i * 3.4)); h.malla([[(x + 4, y - 1.4, z + .48), (x - 4, y - 1.4, z + .48)], [(x + 4, y + 1.4, z + 1.48), (x - 4, y + 1.4, z + 1.48)]], 'hierro', suave=False)
    h.repite(lambda: h.torno([(.6, 0), (.6, 1.3), (.5, 1.5), (.2, 1.6), (0, 1.6)], 'blanco', n=12), [(2.6 + 1.4 * i, -46.6, 14.12) for i in range(3)])

def cupula_sagrario(h, x, y, z):
    n = 12
    with h.en(x, y, z):
        h.torno([(8.4, 0), (8.4, .5), (8., .62), (8., .9)], 'moldura', n=48); h.torno([(6.85, .9), (6.85, 9.)], 'rosa', n=48); T = [2 * pi * i / n for i in range(n)]
        for t in T:
            g = t * 180 / pi + 90
            with h.en(7.1 * cos(t), 7.1 * sin(t), 0, g):   # vitral entre pares de columnas
                h.losa([(-1.12, .9), (1.12, .9), (1.12, 8.9), (-1.12, 8.9)], -.12, .4, 'rosa', atras=False, huecos=[vano('rebajado', 0, 3.1, 1.6, 5., 10, .5)]); h.plano([(a, .12, b) for a, b in vano('rebajado', 0, 3.1, 1.6, 5., 10, .5)], 'vitral', org=(0, 3.1)); h.moldura([(a, -.12, b) for a, b in vano('rebajado', 0, 3.1, 1.6, 5., 10, .5)], (0, -1, 0), [(0, 0), (0, .1), (.16, .1), (.16, 0)], 'rosa', cerrada=True); h.plano([(-.75, -.13, 1.3), (.75, -.13, 1.3), (.75, -.13, 2.2), (-.75, -.13, 2.2)], 'negro', org=(0, 1.3))
            t += pi / n; g += 180 / n
            with h.en(7.35 * cos(t), 7.35 * sin(t), 0, g):
                h.caja(-.95, -.62, .9, .95, .5, 2.5, 'rosa'); h.caja(-1.05, -.72, 2.5, 1.05, .5, 2.72, 'rosa', base='rosa'); [h.columna(a, -.2, 2.72, 8.0, .27, 'rosa', 'corintio', n=10) for a in (-.52, .52)]; h.caja(-.95, -.55, 8., .95, .3, 9.05, 'rosa', base='rosa')
        h.torno([(7.25, 8.), (7.3, 8.05), (7.3, 8.5), (7.35, 8.55), (7.35, 9.), (7.9, 9.15), (8., 9.4), (8., 9.55), (6.6, 9.62)], 'rosa', n=48)
        h.balaustrada(circulo(0, 0, 7.55, 24), 9.58, 'rosa', 1.15, .42, 9, .34, cerrada=True, r=.11, n=5); h.repite(lambda: (h.caja(-.36, -.36, 0, .36, .36, 1.4, 'rosa'), h.jarron(0, 0, 1.4, 1.5, 'rosa', 8)), [(7.55 * cos(t + pi / n + d), 7.55 * sin(t + pi / n + d), 9.58) for t in T for d in (-.075, .075)])
        P = [(1.9 + 4.85 * cos(a) ** .92, 9.6 + 7.2 * sin(a)) for a in np.linspace(0, pi / 2, 13)]; ac = np.r_[0, np.cumsum([hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(12)])]; fz = lambda q: np.interp(q, [p[1] for p in P], ac)
        with h.fino(1.3): h.torno(P, 'zigzag', n=48, g=180 / n, m=lambda t, r, q: ((t / 2 / pi) * n, fz(q)))
        for t in T:   # costillas pareadas
            for d in (-.068, .068):
                a = t + pi / n + d * 1.; c, s = cos(a), sin(a); h.malla([[((r + e) * c - w * s, (r + e) * s + w * c, q + e * .45) for w, e in ((-.17, -.06), (-.14, .2), (.14, .2), (.17, -.06))] for r, q in P[::1]], 'rosa', suave=False)
        h.torno([(2.75, 16.45), (2.75, 16.75), (2.35, 16.9), (2.3, 17.3), (2.05, 17.45)], 'rosa', n=32); [h.bola(2.55 * cos(2 * pi * i / 24), 2.55 * sin(2 * pi * i / 24), 16.6, .2, 'rosa', 6, 4) for i in range(24)]
        linterna(h, 0, 0, 17.2, 1.75, 10, 'rosa', 'vitral', 1., 3.3)

def casa(h):   # la casa crema junto a la torre norte y los cuartos detrás del Sagrario
    i = len(h.P); a, b = (35., 16.), (11.2, 26.2); h.muro(a, b, -2, 8.2, 'crema'); h.tapa([(11.2, 15.8), (35., 15.8), (11.2, 26.2)], 8.05, 'piso'); h.barrido([a, b], [(0, 7.7), (.25, 7.9), (.25, 8.3), (-.3, 8.32), (-.3, 8.05)], 'moldura', cerrado=False)
    with h.frente(a, b):
        for x in (-4.5, 0, 4.2, 8.4): ventana(h, x, 4.9, 1.2, 2.2, .18, True, balcon=x < 9); ventana(h, x, .9, 1.2, 2.5, .18)
    estira(h, i, (-2, -2), (0, 0), (.9, 1.5), (3.4, 4.6), (4.9, 6.8), (7.1, 9.6), (7.7, 10.3), (8.3, 11.), (60, 62.7))
    # tramo bajo entre la nave y el Sagrario
    h.tapa(rect(28.2, -31., 62.5, -15.5), 9.7, 'piso'); h.tapa(rect(47.8, -52.9, 58.2, -31.), 9.7, 'piso'); h.balaustrada([(28.4, -30.8), (47.6, -30.8)], 9.7, 'moldura', 1.2, .6, 9, .4, r=.13, n=5)
    # ala de la esquina, con su galería de ocho arcos al sur
    Y, X0, X1, Z = -53., 47.8, 77.2, 10.3; h.muro((X1, Y), (X1, -26), -2, Z, 'cantera'); h.tapa(rect(58., -53., 77.2, -26.), Z - .3, 'piso'); h.muro((58., -26), (58., -52.8), 9, Z, 'cantera2'); h.muro((58.02, -52.8), (58.02, -26), Z - .4, Z, 'cantera2')
    with h.frente((X0, Y), (X1, Y)) as L:
        w = L / 2; xs = [-w + 1.95 + 3.12 * i for i in range(8)]; v = [vano('arco', x, 6., 2.55, 3.05, 12) for x in xs]; h.losa([(-w, -2), (w, -2), (w, Z), (-w, Z)], 0, .55, 'cantera', huecos=v, atras=False)
        h.caja(-w, .5, 5.7, xs[-1] + 1.5, 3.2, 6., 'moldura'); h.plano([(-w, 3.1, 6.), (xs[-1] + 1.5, 3.1, 6.), (xs[-1] + 1.5, 3.1, 9.6), (-w, 3.1, 9.6)], 'cantera2'); h.tapa(rect(-w, .5, xs[-1] + 1.5, 3.2), 9.55, 'crema', abajo=True)
        for x in xs: h.moldura([(p, 0, q) for p, q in vano('arco', x, 6., 2.55, 3.05, 12)[2:]], (0, -1, 0), [(0, 0), (0, .14), (.24, .14), (.24, 0)], 'moldura'); h.caja(x - 1.28, .1, 6.95, x + 1.28, .16, 7.02, 'hierro'); h.plano([(x - .6, 3.08, 6.), (x + .6, 3.08, 6.), (x + .6, 3.08, 8.5), (x - .6, 3.08, 8.5)], 'portal')
        h.repite(lambda: h.caja(-.02, 0, 0, .02, .04, .98, 'hierro'), [(x - 1.2 + .24 * k, .11, 6.) for x in xs for k in range(11)]); h.repite(lambda: h.columna(0, .25, 6., 7.9, .2, 'moldura', n=10), [(x - 1.56, .0, 0) for x in xs] + [(xs[-1] + 1.56, 0, 0)])
        h.caja(-w, -.14, 5.6, w, 0, 5.95, 'moldura', base='moldura'); [ventana(h, x, 2.1, 1.5, 2.1, .25, False) for x in (-10.2, -3., 6.8)]; ventana(h, w - 2.3, 6.4, 1.4, 2.3, .22, True)
    h.barrido([(X0, Y), (X1, Y), (X1, -26.)], [(0, Z - .9), (.12, Z - .8), (.16, Z - .5), (.5, Z - .35), (.5, Z), (-.35, Z + .02), (-.35, Z - .3)], 'moldura', cerrado=False)
    for x, y in ((X1 - .5, Y + .5), (X1 - .5, -26.6), (X0 + .8, Y + .5)): h.caja(x - .55, y - .55, Z - .2, x + .55, y + .55, Z + .9, 'moldura'); h.jarron(x, y, Z + .9, 2.2, 'remate', 10)
    with h.frente((X1, Y), (X1, -26.)):
        for i in range(6): x = -12 + 4.8 * i; ventana(h, x, 5.9, 1.3, 2.6, .22, True, balcon=True); ventana(h, x, 1.6, 1.3, 2.2, .22, False)

def rotonda(h):   # la Rotonda de los Jaliscienses Ilustres: 17 columnas en círculo sobre su basamento
    R = 9.4
    h.torno([(R + 1.9, -1), (R + 1.9, .35), (R + 1.45, .35), (R + 1.45, .7), (R + 1., .7), (R + 1., 1.05)], 'moldura', n=56); h.torno([(R + 1., 1.05), (R - 1.1, 1.06), (R - 1.1, .5)], 'moldura', n=56); h.tapa(circulo(0, 0, R - 1.1, 40), .5, 'adoquin'); T = [2 * pi * i / 17 for i in range(17)]
    h.repite(lambda: h.columna(0, 0, 1.05, 7.6, .52, 'cantera2', n=14), [(R * cos(t), R * sin(t), 0) for t in T]); h.torno([(R - .55, 9.3), (R - .55, 7.6), (R + .55, 7.6), (R + .55, 8.1), (R + .62, 8.15), (R + .62, 8.3), (R + .5, 8.35), (R + .5, 8.8), (R + .95, 9.), (R + 1., 9.3), (R - .55, 9.32)], 'moldura', n=68)
    h.torno([(1.2, .5), (1.2, .9), (.9, 1.), (.8, 2.2), (1., 2.4)], 'moldura', n=8, suave=False)

def plaza(h):   # la fuente de la Plaza Guadalajara, sus jardineras y las farolas (posición de la fuente: OpenStreetMap)
    X, Y = 97.4 - CENTRO[0], 785.6 - CENTRO[1]; h.fuente(X, Y, 8.1, h=.6, n=44, gradas=3, tazas=()); h.torno([(1.5, .4), (1.5, 1.), (1.1, 1.2), (.5, 1.4), (.4, 2.4), (.75, 2.6), (.6, 2.75), (.2, 2.9), (.2, 3.6), (0, 3.7)], 'cantera_f', X, Y, n=16)
    for k in range(10): a = 2 * pi * (k + .5) / 10; h.jardinera(X + 14.6 * cos(a), Y + 14.6 * sin(a), 1.15, .7, planta='flor_roja' if k % 2 else 'flor_amarilla')
    for x, y in ((-24, -24), (-24, 0), (-24, 24), (24, -24), (24, 24), (24, 0), (0, -27), (0, 27)): h.farola(X + x * .92, Y + y * 1.05, 4.8, 3)
    for x, y in ((-11, 26), (-11, 18), (-9, -30), (-9, -46)): h.farola(x, y, 4.8, 3)
def suelo_centro(e):
    s, tira, (PX, PY) = e['s'], e['tira'], e['centro']; X, Y = 97.4 - PX, 785.6 - PY; g = 2.6
    with s.en(X, Y, 0, g):
        s.tapa(rect(-30, -39, 27, 34), .024, 'gris_piso')
        for k in range(-3, 4): s.tapa(rect(k * 9 - .45, -39, k * 9 + .45, 34), .027, 'claro_piso'); s.tapa(rect(-30, k * 9 - .45, 27, k * 9 + .45), .028, 'claro_piso') if k > -5 else None
        for r, m in ((13, 'claro_piso'), (12.2, 'gris_piso'), (10.9, 'claro_piso')): s.tapa(circulo(0, 0, r, 48), .03 + (13 - r) * .002, m)
    with s.en(CENTRO[0] - PX, CENTRO[1] - PY, 0, GIRO):   # el atrio
        s.tapa(rect(-13, -50, 0, 30), .032, 'cantera_piso'); [s.tapa(rect(-13, y - .35, 0, y + .35), .034, 'rojo_piso') for y in range(-48, 31, 6)]; s.tapa(rect(-13.4, -50, -13, 30), .036, 'rojo_piso')
    x, y = 176.5 - PX, 863.5 - PY; s.tapa(circulo(x, y, 19, 48), .03, 'cantera_piso'); s.tapa(circulo(x, y, 14.5, 48), .032, 'claro_piso'); s.tapa(circulo(x, y, 13.7, 48), .034, 'cantera_piso')
    az = np.random.default_rng(4)
    for x0, y0, x1, y1 in ((-111, 78, -84, 124), (-73, 78, -46, 124)):   # macizos de flores a la orilla de los prados de la Rotonda
        for k in range(34): u = az.random(); px, py = (x0 + (x1 - x0) * u, y0 + 1.4) if k % 2 else ((x0 if x0 < -90 else x1) + (1.3 if x0 < -90 else -1.3), y0 + (y1 - y0) * u); s.tapa(circulo(px, py, .5 + .4 * az.random(), 7), .13, ('flor_roja', 'flor_amarilla', 'flor_morada')[k % 3])

def modela(h):
    with h.en(0, 0, 0, GIRO):
        i = len(h.P); fachada(h); estira(h, i, (-2, -2), (0, 0), (2.6, 3.1), (8.5, 9.1), (10.65, 11.35), (14.35, 15.15), (16.5, 17.3), (18.1, 19.15), (21.3, 22.2), (60, 60.9)); i = len(h.P); nave(h); mueve(h, i, [(-50, -50), (13, 13), (23.2, 22.6), (61.7, 60.5), (62.6, 61.3), (120, 118.7)], [(-90, -90), (90, 90)]); i = len(h.P); oriente(h); mueve(h, i, [(-50, -50), (59.5, 59.), (62.5, 61.2), (69.55, 67.5), (77.2, 75.1), (120, 117.9)], [(-90, -90), (90, 90)]); sagrario(h); i = len(h.P); casa(h); mueve(h, i, [(-50, -50), (59.5, 59.), (62.5, 61.2), (69.55, 67.5), (77.2, 75.1), (120, 117.9)], [(-90, -90), (90, 90)])
        for s, y in ((1, YT), (-1, -YT)):
            with h.en(XT, y): i = len(h.P); torre(h, s); estira(h, i, (10, 10.9), (21.2, 22.1), (23.5, 24.5), (27.1, 28.3), (28.5, 29.65), (32.8, 33.65), (35.9, 36.8), (38.05, 39.1), (39, 40.6), (90, 91.6))
    with h.en(176.5 - CENTRO[0], 863.5 - CENTRO[1]), h.fino(.8): rotonda(h)
    with h.fino(.8): plaza(h)

def lejos(h):
    m = 'cantera'
    with h.en(0, 0, 0, GIRO):
        h.prisma(rect(0, -15.5, 13.5, 15.5), -2, 22.2, m); h.prisma(rect(13.5, -15.5, 61, 15.5), -2, 20.4, m, 'piso'); h.prisma(rect(61, -9, 74.6, 9), -2, 20.8, m, 'piso'); h.prisma(rect(61, 9, 75.1, 17.2), -2, 15.2, m, 'piso'); h.prisma(rect(61, -26, 75.1, -9), -2, 15.2, m, 'piso'); h.prisma(rect(47.8, -53, 75.1, -26), -2, 10.4, m, 'piso')
        h.prisma([(11.2, 15.5), (35, 15.5), (11.2, 26)], -2, 10.8, m, 'piso'); h.torno([(6.4, 20.8), (6.4, 25), (5.6, 27.6), (3.7, 30.6), (1.3, 32), (1.3, 36), (0, 38.5)], m, 67.5, 0, n=10, suave=False)
        A = [(0, -15.5 + 31 * i / 8, 22.2 + 6.4 * sin(pi * i / 8)) for i in range(9)]
        for p, q in zip(A[1:], A): h.plano([(0, p[1], 22.2), (0, q[1], 22.2), (0, q[1], q[2]), (0, p[1], p[2])], m); h.plano([(0, p[1], p[2]), (0, q[1], q[2]), (2.4, q[1], q[2]), (2.4, p[1], p[2])], 'piso')
        for y in (YT, -YT): h.prisma(rect(XT - 5.6, y - 5.6, XB, y + 5.6), -2, 33.6, m); h.torno([(4.9, 33.6), (4.9, 40.6), (5., 40.7), (1.1, 64.9), (.3, 66), (0, 68.5)], m, XT, y, n=8, suave=False); [h.piramide(XT + a * 3.75, y + b * 3.75, 40.6, 1.7, 11.6, m) for a in (-1, 1) for b in (-1, 1)]
        h.prisma([(3.2, -46.6), (20.6, -46.6), (20.6, -52.5), (36., -52.5), (36., -46.6), (47.8, -46.6), (47.8, -15.5), (3.2, -15.5)], -2, 18.6, m, 'piso'); h.torno([(6.6, 18.6), (6.6, 27.4), (5.9, 30), (3.9, 33.4), (1.3, 35.2), (1.3, 39), (0, 43)], m, 27.8, -38.6, n=12, suave=False); h.prisma(rect(-2.4, -46.5, 3.2, -30.2), -2, 13.6, m)
    with h.en(176.5 - CENTRO[0], 863.5 - CENTRO[1]): h.torno([(10.2, -1), (10.2, 1.2)], m, n=14, suave=False); h.torno([(9.9, 7.2), (9.9, 8.8), (8.6, 8.8)], m, n=14, suave=False); [h.caja(9.4 * cos(a) - .5, 9.4 * sin(a) - .5, 1.2, 9.4 * cos(a) + .5, 9.4 * sin(a) + .5, 7.2, m) for a in [2 * pi * i / 17 for i in range(17)]]
