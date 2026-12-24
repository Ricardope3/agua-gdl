"""La acera oriente de Juan García Parga, frente a la Plaza Cihualpilli, y su vuelta a Benito Juárez. Los lotes y el paño, del satélite; las fachadas son dibujo: no hay foto de cada casa.
Marco: el paño de la calle (x hacia el fondo de los lotes, y a lo largo, hacia el norte)."""
from math import cos, degrees, radians, sin
from kit import rect
import casas_t as ct
from tonala import CENTRO as CP
_o = (11191.5, -4983.2); GIRO = -10.2; _a = radians(GIRO); D = (12., 34.); CENTRO = (_o[0] + D[0] * cos(_a) - D[1] * sin(_a), _o[1] + D[0] * sin(_a) + D[1] * cos(_a))
def _r(p): x, y = p[0] - D[0], p[1] - D[1]; return (x * cos(_a) - y * sin(_a), x * sin(_a) + y * cos(_a), p[2])
def _v(ojo, mira, f, tam=(1400, 800)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=0, sube=0)
VISTAS = {'frente': _v((-13, 6, 1.6), (0, 26, 3.6), 70), 'frente2': _v((-12, 66, 1.6), (0, 40, 3.8), 70), 'esquina': _v((-10, -12, 1.6), (6, 4, 3.6), 66), 'aire': _v((-34, 20, 32), (10, 36, 2), 60)}
LUCES = [(_r((-3.2, y, 1.6)), _r((0, y, 4)), (1., .78, .48), 260, 120) for y in (3, 12, 21.5, 27.5, 35, 43, 53, 68)] + [(_r((x, -3.2, 1.6)), _r((x, 0, 4)), (1., .78, .48), 260, 120) for x in (7, 37)]
S = '_pg'
def materiales(mt):
    ct.materiales(mt, S); L = lambda n, a, b: mt.liso(n + S, a, b, mancha=.2, sucio=.42, veta=.2, bump=.06)
    L('crema', '#f0e2c0', '#e6d5ae'); L('coral', '#d8745a', '#c9654c'); L('mostaza', '#e2ab4c', '#d39b3d'); L('blanca', '#f3ecdf', '#e8dfce'); L('rosa', '#e3a49a', '#d79389'); L('durazno', '#ecb989', '#e0a974'); L('vino', '#8c3b30', '#7b3128'); L('azul', '#3b6a99', '#315d88')
    L('tol1', '#c8483a', '#b63d30'); L('tol2', '#6b9a4a', '#5d8a3f'); L('tol3', '#e3a63a', '#d2952c'); L('lamina', '#d9d6cc', '#c8c4b8'); mt.liso('tronco' + S, '#6b4c35', '#5a3f2b', veta=.4)
M = lambda muro, zoc, *t, **k: dict(muro=muro + S, zoc=zoc + S, toldos=[q + S for q in t or ('tol1', 'tol3')], **k)
LOTES = [   # y0, y1, fondo, por la calle, por el sur, por el norte, colores, pisos, alto, corona
    (0., 6.3, 15.1, 'cc/bb', 'ccvc/bvbv', None, M('coral', 'piedra', 'tol3', piedra=1), 2, 4.0, 'jarrones', 4),
    (6.3, 18., 24., 'vpPv', None, None, M('blanca', 'vino', piedra=1), 1, 5.6, 'ondas', 9),
    (18., 25., 22., 'cpc/vbv', None, None, M('mostaza', 'vino', 'tol1'), 2, 3.9, 'teja', 15),
    (25., 30.2, 20., 'cc', None, None, M('rosa', 'azul', 'tol2'), 1, 4.7, 'jarrones', 22),
    (30.2, 39.8, 17., 'aaa/bbb', None, None, M('crema', 'coral', piedra=1), 2, 4.1, 'jarrones', 31),
    (39.8, 46.5, 21., 'cpc', None, None, M('durazno', 'vino', 'tol1', 'tol2'), 1, 5., 'ondas', 40),
    (46.5, 59.4, 14., 'cvpcc/bvbvb', None, None, M('blanca', 'azul', 'tol3', 'tol1'), 2, 4.1, 'teja', 52),
    (59.4, 74.4, 28., 'cvcpc', None, 'cvcPcvcc', M('coral', 'vino', 'tol2', 'tol3', piedra=1), 1, 5.4, 'jarrones', 63)]
def _arbol(h, x, y, z, r, s):
    h.tubo([(x, y, 0), (x + .1, y, z * .5), (x, y + .1, z)], .16, 'tronco' + S, 6)
    for a, b, c, q in ((0, 0, .5, 1.), (.7, .2, .1, .7), (-.6, .4, .2, .75), (.1, -.7, .1, .7)): h.bulto(x + a * r, y + b * r, z + c * r, q * r, q * r, q * r * .8, 'mata' + S, 9, 6)
def modela(h):
    with h.en(0, 0, 0, GIRO):
        with h.en(-D[0], -D[1]):
            for y0, y1, f, calle, sur, norte, m, p, alto, corona, k in LOTES: ct.casa(h, rect(0, y0, f, y1), [sur, None, norte, calle], m, S, pisos=p, alto=alto, corona=corona, semilla=k)
            # la vuelta por Benito Juárez: la barda del patio y las dos casas de teja
            ct.casa(h, rect(15.1, .3, 28.4, 1.2), ['vPv', None, None, None], M('crema', 'vino', piedra=1), S, alto=3.3, corona='ondas', azotea=False, semilla=71)
            ct.casa(h, rect(28.4, 0, 37., 6.6), ['cpc', None, None, None], M('mostaza', 'azul', 'tol1'), S, alto=4.3, corona='teja', semilla=74); ct.casa(h, rect(37., 0, 46.4, 6.6), ['vcvc', 'v', None, None], M('rosa', 'vino', 'tol2', 'tol3'), S, alto=4.5, corona='teja', semilla=77)
            _arbol(h, 21., 5., 4.2, 1.9, 1)
            with h.fino(.4):   # lo de atrás de los lotes: bodegas de lámina y azoteas, con sus tragaluces
                for x0, x1, y0, y1, z, m, t in ((15.1, 37.2, 9.3, 18., 5.2, 'blanca', 'lamina'), (22, 37.2, 18, 30.2, 4.4, 'crema', 'azo'), (17., 26., 30.2, 39.8, 3.6, 'rosa', 'azo'), (21, 32., 39.8, 48., 3.9, 'blanca', 'lamina'), (14, 26, 48., 59.4, 3.4, 'durazno', 'azo')):
                    q = rect(x0, y0, x1, y1); h.barrido(q, [(0, -2), (0, z), (.12, z + .04), (.12, z + .24), (-.2, z + .24), (-.2, z)], m + S); h.tapa(q, z + .05, t + S); w = min(x1 - x0, 14.) / 3
                    for j in range(2): X = x0 + (x1 - x0) * (.3 + .4 * j); Y = (y0 + y1) / 2; h.prisma(rect(X - w / 2, Y - 1.3, X + w / 2, Y + 1.3), z, z + .4, 'lamina' + S)
    ct.inclina(h)
desnivel = ct.desnivel
def suelo(s): ct.ladera(s, 'plaza' + S, 110)
_m = materiales
def materiales(mt): _m(mt); mt.losas('plaza' + S, '#c4b49c', '#b7a68e', '#93846f', .6, .6, .02, .1, giro=radians(GIRO))
def lejos(h):
    with h.en(0, 0, 0, GIRO):
        with h.en(-D[0], -D[1]):
            for y0, y1, f, c, s, n, m, p, alto, *_ in LOTES: h.caja(0, y0, -1, f, y1, alto + (3.6 if p > 1 else 0) + .85, m['muro'], 'azo' + S)
            for x0, y0, x1, y1, z, m in ((15.1, 9.3, 37.2, 18, 5.4, 'blanca'), (22, 18, 37.2, 30.2, 4.6, 'crema'), (21, 39.8, 32, 48, 4., 'blanca'), (28.4, 0, 37, 6.6, 5.1, 'mostaza'), (37, 0, 46.4, 6.6, 5.3, 'rosa')): h.caja(x0, y0, -1, x1, y1, z, m + S, 'azo' + S)
CUADRO = 2.5
