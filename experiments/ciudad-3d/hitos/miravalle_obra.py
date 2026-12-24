"""La ampliación de la planta Miravalle, en obra: 20 cimentaciones, el espesador, máquinas y gente.
Lugar y tamaño: el plano y el avance por contrato del informe de la SIOP (anexo 08; ver fotos/plantas.md en las notas), puestos sobre la mancha de tierra
del Sentinel-2 del 7 de diciembre de 2026. Las máquinas, la malla naranja y las varillas se ven en fotos de prensa de noviembre; dónde está cada una es dibujo."""
from math import pi, sin, cos, radians, degrees, atan2, hypot
import numpy as np
import kit; from kit import rect
import miravalle as M_; from miravalle import inclina, orden, persona, ruedas
OX, OY = 900., -5628.; ESCALA = 1; PLANO = M_.PLANO
def desnivel(dx, dy): return PLANO[0] * dx + PLANO[1] * dy
def sobre(h, x, y, g=0): return h.en(x, y, desnivel(x, y), g)
def materiales(m):
    if 'concreto_v' not in m.bpy.data.materials: M_.materiales(m)
    m.liso('obra_o', '#a08a6c', '#8f7a5e', mancha=.3); m.pasto('piso_o', '#a39175', '#b8a688'); m.pasto('oscura_o', '#7f6d57', '#8f7b62'); m.pasto('clara_o', '#beb092', '#c9bca1'); m.agua('charco_o', '#7d7a6a', '#96917d'); m.liso('varilla_o', '#6b4a38', '#7d5640', bump=0); m.liso('red_o', '#e0592a', '#d24c20', bump=0); m.liso('verde_o', '#7fb32e', '#6d9c26', bump=0); m.pasto('huella_o', '#776651', '#87745c')
def _v(ojo, mira, f, tam=(1280, 720)): return dict(ojo=(ojo[0] - OX, ojo[1] - OY, ojo[2]), mira=(mira[0] - OX, mira[1] - OY, mira[2]), f=f, tam=tam)
VISTAS = {'aire': _v((790, -5740, 60), (905, -5640, 0), 58), 'piso': _v((893, -5684, 5), (960, -5630, 2), 60)}
# el plano, en pixeles de su imagen
EX, EY, PPM = 1013.0, -5558.0, 3.3   # la esquina de arriba a la derecha del lote en el plano (908, 283 px)
def pl(x, y): return EX - (908 - x) / PPM - OX, EY - (y - 283) / PPM - OY
LOTE = [(137, 345), (888, 283), (908, 487), (886, 723), (555, 708), (450, 660), (270, 653), (250, 628), (228, 548), (180, 563)]
# caja en el plano y avance físico que dice el informe; los muros se levantan en esa proporción (donde la obra civil va en contrato aparte, el suyo; si no, el promedio): es una manera de mostrarlo, no una medida
OBRAS = [(712, 339, 829, 400, .62), (712, 415, 829, 475, .42), (712, 518, 829, 579, .48), (712, 597, 829, 657, .45), (832, 346, 876, 395, .62), (832, 422, 876, 468, .42), (832, 525, 876, 572, .48), (832, 604, 876, 650, .45), (206, 365, 362, 453, .06), (397, 365, 428, 453, .26), (442, 365, 598, 453, .27), (606, 345, 640, 468, .33), (647, 365, 676, 418, .33), (333, 520, 437, 618, .12), (482, 520, 545, 602, .26), (576, 547, 634, 590, .25), (644, 520, 666, 636, .35), (232, 517, 302, 556, .24), (482, 617, 545, 676, .14), (627, 641, 672, 697, .03)]
def varillas(h, a, b, z, alto):
    d = hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(d / 1.9)); h.repite(lambda: h.tubo([(0, 0, 0), (0, 0, alto)], .045, 'varilla_o', n=3, tapas=False), [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, z) for i in range(n + 1)])
def obra(h):
    for x0, y0, x1, y1, av in OBRAS:
        (a, d), (b, e) = pl(x0, y1), pl(x1, y0); t = 5.2 * av; piezas(h, a, d, b, e, av, t)
def piezas(h, a, d, b, e, av, t):
    # el piso queda arriba del terreno también del lado alto
    with h.en(0, 0, desnivel((a + b) / 2, (d + e) / 2) + abs(PLANO[0]) * (b - a) / 2 + abs(PLANO[1]) * (e - d) / 2):
        h.caja(a, d, -1.6, b, e, .25, 'concreto_v')
        if av < .1: varillas(h, (a + .4, d + .4), (b - .4, d + .4), .25, .9); return
        q = rect(a, d, b, e); h.prisma(q, .25, .25 + t, 'concreto_v', huecos=[rect(a + .4, d + .4, b - .4, e - .4)])
        with h.fino(.4): [varillas(h, q[i - 1], q[i], .25 + t, 1.6) for i in range(4)]
        for k in range(1, max(1, int((b - a) / 9))): x = a + (b - a) * k / max(1, int((b - a) / 9)); h.caja(x - .15, d + .4, .25, x + .15, e - .4, .25 + t * .8, 'concreto_v')
def cerca(h):
    (a, d), r = pl(585, 664), 34 / PPM
    with sobre(h, a, d): h.prisma(kit.circulo(0, 0, r, 32), -.8, .55, 'concreto_v')   # el espesador: 3 %, solo su base
    c = np.mean([pl(*p) for p in LOTE], 0); q = [tuple(np.array(pl(*p)) + (c - pl(*p)) * .03) for p in LOTE][::-1]
    for a, b in zip(q, q[1:] + q[:1]):   # malla naranja a media altura, como en las fotos
        A, B = (*a, desnivel(*a)), (*b, desnivel(*b)); o = [(A[0], A[1], A[2] + .1), (B[0], B[1], B[2] + .1), (B[0], B[1], B[2] + 1.1), (A[0], A[1], A[2] + 1.1)]; h.plano(o, 'red_o'); h.plano(o[::-1], 'red_o'); n = max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / 4)); h.repite(lambda: h.tubo([(0, 0, -.3), (0, 0, 1.25)], .04, 'varilla_o', n=3, tapas=False), [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, A[2] + (B[2] - A[2]) * i / n) for i in range(n)])
def excavadora(h):
    [h.caja(-2, y - .3, 0, 2, y + .3, .9, 'oscuro_v') for y in (-1.2, 1.2)]; h.caja(-2, -1.3, 1., 1.5, 1.3, 2.3, 'oscuro_v'); h.caja(.1, .3, 2.3, 1.5, 1.3, 3.1, 'vidrio_v')
    h.tubo([(1.3, -.3, 1.8), (3.6, -.3, 5.), (6.2, -.3, 5.4)], [.32, .38, .26], 'verde_o', n=4); h.tubo([(5.9, -.3, 5.7), (7.6, -.3, 2.6)], [.28, .2], 'verde_o', n=4); h.caja(6.9, -.9, 1.5, 8.1, .3, 2.5, 'oscuro_v')
def volteo(h): ruedas(h, (-2.4, -1.2, 2.4), 2.4); h.caja(-3.4, -1.2, .95, 1.2, 1.2, 2.5, 'casa_v', tapa='obra_o'); h.caja(1.5, -1.15, .7, 3.3, 1.15, 2.7, 'blanco_v'); h.caja(3.25, -1., 1.7, 3.34, 1., 2.5, 'vidrio_v')
def revolvedora(h): ruedas(h, (-2.4, -1.2, 2.6), 2.4); h.caja(-3.2, -.9, .8, 3.4, .9, 1.1, 'oscuro_v'); h.tubo([(-3.2, 0, 2.7), (-2, 0, 2.4), (0, 0, 2.1), (1.4, 0, 1.9)], [.6, 1.2, 1.25, .5], 'blanco_v', n=12); h.caja(1.7, -1.1, .8, 3.5, 1.1, 2.7, 'blanco_v'); h.caja(3.45, -1., 1.7, 3.54, 1., 2.5, 'vidrio_v')
def bomba(h): ruedas(h, (-3, -1.8, 3), 2.4); h.caja(-4, -1.1, .8, 2.2, 1.1, 1.6, 'blanco_v'); h.caja(2.4, -1.15, .7, 4.2, 1.15, 2.8, 'blanco_v'); h.tubo([(1.6, 0, 1.6), (0, 0, 13), (-13, 0, 17.5), (-23, 0, 11), (-24, 0, 3)], [.3, .26, .22, .16, .12], 'acero_v', n=5)
def gente(h):
    for x, y, g, f in ((735, 497, 200, excavadora), (690, 440, 15, volteo), (690, 560, -80, revolvedora), (560, 487, 170, bomba), (300, 487, 30, excavadora), (250, 487, 180, volteo)):
        with sobre(h, *pl(x, y), g): f(h)
    h.repite(lambda: persona(h), [(*pl(x, y), desnivel(*pl(x, y))) for x, y in ((720, 505), (724, 509), (715, 493), (640, 495), (560, 500), (566, 503), (470, 490), (380, 480), (690, 575), (450, 640))])
def montones(h):
    for x, y, r, z in ((205, 500, 6, 2.6), (222, 515, 4.5, 1.9), (330, 475, 4, 1.7), (287, 588, 6.5, 2.8), (270, 617, 4.5, 2.), (860, 500, 5, 2.2), (690, 330, 3.6, 1.5)):
        with sobre(h, *pl(x, y)): h.bulto(0, 0, 0, r, r * .75, z, 'obra_o', 11, 5, x)
def modela(h): obra(h); cerca(h); montones(h); gente(h)
MANCHAS = [(180, 420, 14, 'oscura_o'), (300, 600, 12, 'clara_o'), (400, 485, 13, 'oscura_o'), (560, 630, 11, 'clara_o'), (690, 480, 12, 'clara_o'), (780, 497, 13, 'oscura_o'), (690, 690, 12, 'oscura_o'), (860, 690, 10, 'clara_o'), (660, 340, 9, 'oscura_o'), (380, 345, 9, 'clara_o'), (320, 500, 3.4, 'charco_o'), (610, 500, 2.8, 'charco_o'), (700, 585, 3.6, 'charco_o'), (300, 640, 2.6, 'charco_o')]
RODADAS = [[(150, 487), (330, 490), (470, 492), (700, 497), (880, 500)], [(735, 497), (700, 560), (690, 690)], [(560, 490), (560, 640)], [(690, 497), (695, 440), (690, 360)]]
def terreno(s, dx=0, dy=0, llano=False):
    m = lambda q: [(x + dx, y + dy) for x, y in q]; dz = lambda x, y: 0 if llano else desnivel(x, y); pon = lambda q, z, mat: s.plano([(x + dx, y + dy, z + dz(x, y)) for x, y in q], mat)
    pon(orden([pl(*p) for p in LOTE]), .12, 'piso_o')
    for i, (x, y, r, t) in enumerate(MANCHAS): X, Y = pl(x, y); pon(M_.mancha(X, Y, r, i), .121 + .0005 * i, t)
    for i, r in enumerate(RODADAS):
        for a, b in zip(r, r[1:]):
            a, b = np.array(pl(*a)), np.array(pl(*b)); d = (b - a) / np.hypot(*(b - a)); n = np.array((-d[1], d[0]))
            for l in (-1.6, -.2, .9, 2.4): pon([tuple(q) for q in (a + n * (l - .22), b + n * (l - .22), b + n * (l + .22), a + n * (l + .22))], .13 + .002 * i, 'huella_o')
def suelo(s): s.plano([(x, y, desnivel(x, y) - .05) for x, y in rect(-300, -300, 300, 300)], 'banqueta'); terreno(s)
CUADRO = 9.
def lejos(h):
    for x0, y0, x1, y1, av in OBRAS:
        (a, d), (b, e) = pl(x0, y1), pl(x1, y0)
        with h.en(0, 0, desnivel((a + b) / 2, (d + e) / 2)): h.caja(a, d, -1.6, b, e, .3 + 5.2 * av * .5, 'v')
    with sobre(h, *pl(585, 664)): h.prisma(kit.circulo(0, 0, 34 / PPM, 12), -.8, .3, 'v')
