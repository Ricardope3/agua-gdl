"""La cuadra de la calle Benito Juárez frente a la Plaza Cihualpilli, acera sur, y la esquina de Hidalgo. Los lotes y el paño, del satélite; las fachadas son dibujo: no hay foto de cada casa.
Marco: el de la plaza (tonala.py), con su mismo giro."""
from math import cos, radians, sin
from kit import rect
import casas_t as ct
from tonala import CENTRO as CP, GIRO
_a = radians(GIRO); D = (12., -46.); CENTRO = (CP[0] + D[0] * cos(_a) - D[1] * sin(_a), CP[1] + D[0] * sin(_a) + D[1] * cos(_a))
def _r(p): x, y = p[0] - D[0], p[1] - D[1]; return (x * cos(_a) - y * sin(_a), x * sin(_a) + y * cos(_a), p[2])
def _v(ojo, mira, f, tam=(1400, 800)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=0, sube=0)
VISTAS = {'frente': _v((-14, -20, 1.6), (14, -36, 3.6), 66), 'frente2': _v((44, -21, 1.6), (14, -36, 3.8), 66), 'coche': _v((-40, -29, 1.3), (20, -30.5, 3.), 60), 'aire': _v((14, -2, 26), (14, -44, 2), 60)}
LUCES = [(_r((x, -32., 1.6)), _r((x, -35.3, 4)), (1., .78, .48), 260, 120) for x in (-34, -10, 1, 11, 21, 30, 40)]
Y0 = -35.3; S = '_jz'
def materiales(mt):
    ct.materiales(mt, S); L = lambda n, a, b: mt.liso(n + S, a, b, mancha=.2, sucio=.42, veta=.2, bump=.06)
    L('terra', '#d9825c', '#c97049'); L('blanca', '#f1e8d6', '#e6dac3'); L('ocre', '#e8b95f', '#d9a748'); L('rosa', '#dd8f86', '#cf7c73'); L('verde', '#a3bb8c', '#93ad7c'); L('azul', '#3f6f9c', '#356089'); L('vino', '#8c3b30', '#7b3128'); L('tol1', '#c8483a', '#b63d30'); L('tol2', '#5b9a4e', '#4e8a43'); L('tol3', '#e3a63a', '#d2952c')
M = lambda muro, zoc, **k: dict(muro=muro + S, zoc=zoc + S, toldos=['tol1' + S, 'tol2' + S, 'tol3' + S], **k)
def modela(h):
    with h.en(0, 0, 0, GIRO):
        with h.en(-D[0], -D[1]):
            c = lambda x0, x1, y=Y0, f=-55: rect(x0, f, x1, y); casa = lambda *a, **k: ct.casa(h, *a[:3], S, **k)   # rect: orillas sur, oriente, norte, poniente
            casa(c(-45, -25.6), [None, 'vpv', 'vcpcv', None], M('blanca', 'vino'), alto=4.9, corona='ondas', semilla=3)
            casa(c(-16.4, -5.1), [None, None, 'cpc', 'vpvcv'], M('terra', 'vino'), alto=4.8, corona='jarrones', semilla=5)
            casa(c(-5.1, 6.), [None, None, 'cpc/bbb', None], M('blanca', 'azul'), pisos=2, alto=4.1, corona='teja', semilla=8)
            casa(c(6., 16.3), [None, None, 'vPv', None], M('ocre', 'vino', piedra=1), alto=5.2, corona='ondas', semilla=13)
            casa(c(16.3, 25.), [None, None, 'cpc/bvb', None], M('rosa', 'piedra'), pisos=2, alto=4., corona='jarrones', semilla=21)
            casa(c(25., 33.6), [None, None, 'vpc', None], M('verde', 'blanca'), alto=4.9, corona='teja', semilla=34)
            casa(c(33.6, 45.2), [None, 'vaav/vbbbv', 'aaa/bbb', None], M('ocre', 'terra', piedra=1), pisos=2, alto=4.3, alto2=3.9, corona='jarrones', semilla=55)
            with h.fino(.4):   # lo de atrás de los lotes
                for x0, x1, y0, y1, z, m in ((-5.1, 6, -63, -55, 3.6, 'blanca'), (6., 20.8, -73, -55, 3.3, 'ocre'), (20.8, 32, -72, -55, 4.2, 'rosa'), (32, 45.2, -71, -55, 4.4, 'ocre')): q = rect(x0, y0, x1, y1); h.barrido(q, [(0, -2), (0, z), (.12, z + .04), (.12, z + .2), (-.2, z + .2)], m + S); h.tapa(q, z + .05, 'azo' + S)
    ct.inclina(h)
desnivel = ct.desnivel
def suelo(s): ct.ladera(s, 'plaza_jz', 110)
_m = materiales
def materiales(mt): _m(mt); mt.losas('plaza' + S, '#c4b49c', '#b7a68e', '#93846f', .6, .6, .02, .1, giro=radians(GIRO))
def lejos(h):
    with h.en(0, 0, 0, GIRO):
        with h.en(-D[0], -D[1]):
            for x0, x1, z, m in ((-45, -25.6, 5.7, 'blanca'), (-16.4, -5.1, 5.6, 'terra'), (-5.1, 6, 8.4, 'blanca'), (6, 16.3, 6., 'ocre'), (16.3, 25, 8.4, 'rosa'), (25, 33.6, 5.6, 'verde'), (33.6, 45.2, 9., 'ocre')): h.caja(x0, -55, -1, x1, Y0, z, m + S, 'azo' + S)
CUADRO = 2.5
