"""El Andador Independencia, en el centro de Tlaquepaque: las casas de los dos lados, de la calle que lo cruza a la esquina del jardín, con sus balcones, toldos, tiendas, macetas y azoteas.
Ejes del mapa desde (3802, -3358): x al oriente, y al norte. Cada casa se hace de frente, vista desde la calle: x a la derecha y -y hacia la calle (NORTE y SUR la ponen en su acera).
Las medidas salen de fotos de Commons con su cámara resuelta (Andador-indepedencia, 2019; Tlaquepaque-Jalisco-I-01 y 02, 2025), del satélite y, a ojo, de videos de 2026. Los letreros de verdad no se copian: llevan un dibujo.
Los paraguas se dibujan en web/guadalajara-3d-tlaquepaque.js; aquí solo dan sombra (`paraguas` repite su cuenta y andador_prueba.mjs las compara)."""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
import numpy as np
from kit import arco, rect, vano
CENTRO = (3802, -3358)
NORTE = lambda h, y=0: h.en(0, 4.4 + y)
SUR = lambda h, y=0: h.en(0, -4.4 - y, 0, 180)
_p = lambda x, y, z: (x - CENTRO[0], y - CENTRO[1], z)
VISTAS = {
    # las cámaras resueltas de las fotos; las de los videos (v…), a ojo
    'a': dict(ojo=_p(3844.06, -3359.57, 1.86), mira=_p(3844.06 - 9.89, -3359.57 + 1.44, 1.52), f=66.8, tam=(1600, 1200), giro=-3.65),
    'c': dict(ojo=_p(3850.44, -3358.12, 1.97), mira=_p(3850.44 - 9.46, -3358.12 - .29, 5.21), f=74, tam=(1600, 1200), giro=1.35),
    'v1': dict(ojo=_p(3833, -3358.6, 1.7), mira=_p(3815, -3357.2, 3.4), f=88, tam=(1600, 914)), 'v2': dict(ojo=_p(3822, -3358.4, 1.7), mira=_p(3803, -3356.6, 3.2), f=88, tam=(1600, 914)), 'v3': dict(ojo=_p(3841, -3358.4, 1.7), mira=_p(3823, -3357.2, 3.6), f=88, tam=(1600, 914)),
    'v4': dict(ojo=_p(3853, -3360.5, 1.7), mira=_p(3838, -3351.2, 4.6), f=84, tam=(1600, 914)), 'v5': dict(ojo=_p(3858, -3360, 1.8), mira=_p(3844, -3350.5, 6.2), f=84, tam=(1600, 914)), 'v6': dict(ojo=_p(3827.5, -3355.4, 1.6), mira=_p(3821.5, -3362.4, 2.9), f=92, tam=(1600, 914)),
    'n5': dict(ojo=_p(3822, -3372, 6), mira=_p(3822, -3353, 5), f=92, tam=(1800, 700)), 's5': dict(ojo=_p(3826, -3343, 6), mira=_p(3826, -3362, 5), f=92, tam=(1800, 700)),
    'aire': dict(ojo=_p(3800, -3396, 34), mira=_p(3822, -3355, 3), f=52, tam=(1500, 950)), 'aire2': dict(ojo=_p(3806, -3318, 34), mira=_p(3822, -3362, 3), f=52, tam=(1500, 950)),
    'o55': dict(ojo=_p(3759.6, -3358, 16.3), mira=_p(3812, -3358, 3), f=66, tam=(1600, 900)), 'p55': dict(ojo=_p(3848, -3358, 16.3), mira=_p(3795, -3358, 3), f=66, tam=(1600, 900))}
CA, OR, DO, BL = (1., .72, .42), (1., .8, .5), (1., .86, .6), (.96, .97, 1.)
RELLENO = [((-.35, -.9, -.45), .75, (.95, .95, 1.))]   # el cielo claro que le da a la acera sur, que ve al norte

# ---- materiales ----
TELAS = dict(rosa='#d64f8c', rojo='#b8392f', amar='#e9be4a', turq='#2f938e', azul='#3b65a8', mora='#7d5a9b', verde='#5c9150', naran='#e08a35', crema='#efe2c6', cafe='#8a5a36')
def materiales(mt):
    L = mt.liso
    L('naranja_tq', '#e59a42', '#da8a37', mancha=.1, sucio=.28, veta=.14, bump=.05, grano=.05); L('naranja2_tq', '#c96a31', '#bb5e2c', mancha=.14, sucio=.35, veta=.12, bump=.05, grano=.06); L('blanco_tq', '#ece6da', '#dcd4c5', mancha=.12, sucio=.3, veta=.16, bump=.05, grano=.06); L('cielo_tq', '#f1ebdf', '#e8e0d1', mancha=.06, sucio=.25, veta=0, bump=0, grano=.03)
    L('negra_tq', '#74747a', '#5f5f66', mancha=.3, sucio=.45, veta=.3, bump=.3, grano=.2); L('fierro_tq', '#2b2b2f', '#232327', bump=0, sucio=.12, mancha=.1, grano=.05); L('carpin_tq', '#34353a', '#2b2c30', bump=0, sucio=.2, grano=.05); L('madera_tq', '#8a5a38', '#75492c', mancha=.25, bump=.15, sucio=.4, veta=.35); L('tabla_tq', '#7b3a26', '#692f1f', mancha=.22, bump=.15, sucio=.4, veta=.35); L('duela_tq', '#8d7566', '#7a6456', mancha=.2, bump=.15, sucio=.35, veta=.3)
    L('hueso_tq', '#efe8d9', '#e2d9c6', mancha=.16, sucio=.36, veta=.2, bump=.07, grano=.06); L('pizarra_tq', '#54566a', '#474959', mancha=.2, sucio=.35, veta=.24, bump=.12, grano=.1); L('lila_tq', '#e6dfe0', '#d6cdd0', mancha=.16, sucio=.36, veta=.22, bump=.07, grano=.06); L('zoclo_tq', '#5a4f50', '#4a4142', mancha=.25, sucio=.4, veta=.2, bump=.12); L('labrada_tq', '#8b8683', '#75706e', mancha=.3, sucio=.5, veta=.3, bump=.3, grano=.2)
    L('toldo_tq', '#f0e3c8', '#e5d6b7', mancha=.1, sucio=.2, veta=.08, bump=0, grano=.03); L('ribete_tq', '#b98a56', bump=0, sucio=.1); L('petroleo_tq', '#2e7480', '#286672', mancha=.1, sucio=.2, bump=0); L('noche_tq', '#2a2a30', '#232329', mancha=.1, sucio=.2, bump=0); L('concreto_tq', '#c4b8a6', '#ada18f', mancha=.3, sucio=.45, veta=.3, bump=.15); L('barro_tq', '#bd6a42', '#a95a37', mancha=.2, sucio=.35, veta=.2, bump=.05); L('cal_tq', '#efeae0', '#e2dbcd', mancha=.2, sucio=.3)
    L('palma_tq', '#a9764a', '#8f5f3a', mancha=.25, sucio=.4, bump=0); L('palma2_tq', '#c9a273', '#b48a5c', mancha=.2, sucio=.35, bump=0); L('verde_h_tq', '#5f8a3e', '#7ba04c', mancha=.25, sucio=.35, bump=0); L('verde_o_tq', '#3f6b38', '#568245', mancha=.25, sucio=.35, bump=0); L('lana_tq', '#f1ebdd', '#e3dac7', mancha=.12, sucio=.3, bump=.4, grano=.2)
    L('azotea_tq', '#b9674c', '#a5583f', mancha=.3, sucio=.3, bump=.05); L('losa_tq', '#cfc6b8', '#bdb3a3', mancha=.25, sucio=.3); L('lamina_tq', '#a9c4bd', '#93b0aa', mancha=.2, sucio=.3, veta=.1); L('panel_tq', '#33456b', '#2b3b5c', mancha=.15, sucio=.1, bump=0); L('tinaco_tq', '#2c2c30', '#35353a', sucio=.2, bump=0); L('adentro_tq', '#e4d3b4', '#d6c3a1', mancha=.1, sucio=.35, bump=0); L('piso_t_tq', '#b88f70', '#a97f61', mancha=.15, sucio=.3, bump=0); L('amarilla_tq', '#e8bd3f', '#dcaf35', mancha=.1, sucio=.3, bump=0)
    L('muro_v_tq', '#d9c6a6', sucio=0, mancha=.1, bump=0); L('andador_tq', '#b7a294', '#a99387', sucio=.2, mancha=.15, bump=0)
    for k, c in TELAS.items(): L(f'{k}_tq', c, mancha=.1, sucio=.25, veta=0, bump=0, grano=.06)
    mt.vidrio('cristal_tq', '#43545f', '#ffc074', .75); mt.vidrio('oscuro_tq', '#2a2523', '#ffb45a', .16); mt.vidrio('aparador_tq', '#6b7a80', '#ffe0b0', 1.1); mt.vidrio('foco_tq', '#f2ead6', '#ffd08a', 5.); mt.vidrio('caratula_tq', '#eef2f2', '#e8f2ff', .9)
    mt.piedra('teja_tq', '#c0714c', '#aa5d3c', '#7d4330', .42, .24, .035, .3, .2, .4, .2, .3, mota='#d08a62', cuanta=.12)
    mt.hojas('ficus_tq', '#3f6a2c', '#5d8a38', '#7fa648'); mt.hojas('ficus2_tq', '#335a28', '#4d7a33', '#6d9640'); mt.hojas('bugam_tq', '#a83268', '#c94a83', '#dd76a4')
    # el color de un paraguas pasa al muro: parte de la luz lo atraviesa teñida
    for i, c in enumerate(PARAGUAS):
        r = mt.Red(f'tela{i}_tq'); q = tuple(v ** 2.2 for v in c) + (1.,); a = r.n('BsdfDiffuse', {'Color': q}); b = r.n('BsdfTransparent', {'Color': tuple(min(1., v * 1.15 + .05) for v in q[:3]) + (1.,)}); r.t.links.new(r.n('MixShader', {0: .42, 1: a.outputs[0], 2: b.outputs[0]}).outputs[0], r.n('OutputMaterial').inputs[0])

# ---- piezas sueltas ----
def suave(P, k=3):   # curva por los puntos (Catmull-Rom)
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; f = lambda a, b, c, d, t: .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); return [tuple(f(*Q[i:i + 4], j / k)) for i in range(len(P) - 1) for j in range(k)] + [tuple(P[-1])]
def P2(h, c, y, mat): h.plano([(x, y, z) for x, z in c], mat)   # figura plana de frente, contra el reloj
def vuelta(x0, x1, y=0, d=.05): return [(x0, y + d), (x0, y), (x1, y), (x1, y + d)]   # el camino de una moldura que remata en los dos lados
def redondo(x, z, r, n=20, a0=0): return [(x + r * cos(a0 + 2 * pi * i / n), z + r * sin(a0 + 2 * pi * i / n)) for i in range(n)]
def barra(h, a, b, r=.012, mat='fierro_tq', n=4): h.tubo([a, b], r, mat, n, False)
def moldura(h, x0, x1, z, alto, vuelo, mat, y=0, pasos=3):   # guardapolvo o cornisa: escalones que salen cada vez más
    p = [(0, 0)]
    for i in range(pasos): e = vuelo * (i + 1) / pasos; p += [(e, alto * (i + .15) / pasos), (e, alto * (i + 1) / pasos)]
    h.barrido(vuelta(x0, x1, y), p + [(0, alto + .02)], mat, False, z)
_C = [(.19, .34), (.23, .30), (.262, .35), (.215, .41), (.13, .375), (.085, .245), (.15, .11), (.28, .075), (.385, .18), (.405, .43), (.35, .67), (.235, .83), (.11, .80), (.075, .68), (.135, .60), (.205, .645), (.185, .71)]
def rizo(h, w, H, panza=0., r=.011, mat='fierro_tq', fino=1):
    """Un paño de herrería: dos roleos encontrados y un aro al centro. panza: cuánto se bota hacia la calle."""
    y = lambda v: -panza * sin(pi * min(1., v * 1.2)) ** 1.3 if panza else 0.; K = _C if fino else _C[1::2]
    for q in (-1, 1): h.tubo([(q * u * w, y(v), .07 + v * (H - .1)) for u, v in K], r, mat, 4 if fino else 3, False)
    h.tubo([(.075 * w * cos(2 * pi * i / 8), y(.47), .07 + .47 * (H - .1) + .075 * w * sin(2 * pi * i / 8)) for i in range(9)], r, mat, 3, False)
def barandal(h, C, z, H=1., paso=.8, panza=0., tipo='rizo', r=.011, mat='fierro_tq', fino=1):
    """Por un camino (x, y) con el afuera a la derecha: pasamanos, solera, postes y paños de roleos o de barrotes."""
    for d, e in ((.06, .014), (H, .024)): h.barrido(C, [(-e, d - e), (e, d - e), (e, d + e), (-e, d + e), (-e, d - e)], mat, False, z, tapas=False)
    for a, b in zip(C, C[1:]):
        l = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(l / paso)); w = l / n
        with h.en(a[0], a[1], z, degrees(atan2(b[1] - a[1], b[0] - a[0]))):
            h.repite(lambda: h.caja(-.017, -.017, 0, .017, .017, H + .05, mat), [(w * i, 0, 0) for i in range(n + 1)])
            if tipo == 'rizo': h.repite(lambda: rizo(h, w, H, panza, r, mat, fino), [(w * (i + .5), 0, 0) for i in range(n)])
            else: m = max(2, round(l / .115)); h.repite(lambda: h.tubo([(0, 0, .06), (0, 0, H)], .009, mat, 4, False), [(l * i / m, 0, 0) for i in range(1, m)]); h.repite(lambda: h.bulto(0, 0, H * .5, .022, .022, .035, mat, 5, 3), [(l * i / m, 0, 0) for i in range(1, m, 2)])
def balcon(h, x0, x1, z, v, H=1., g=.2, losa='negra_tq', bajo='cielo_tq', y=0, mens=(), **k):
    """Losa moldurada con su barandal; z es el piso. mens: dónde van las vigas que la cargan."""
    h.barrido([(x0, y), (x0, y - v), (x1, y - v), (x1, y)], [(-.09, 0), (-.07, g * .3), (-.02, g * .42), (-.02, g * .55), (0, g * .62), (0, g)], losa, False, z - g, tapas=False); h.tapa(rect(x0, y - v, x1, y), z, losa); h.tapa(rect(x0 + .09, y - v + .09, x1 - .09, y), z - g, bajo, abajo=True)
    for x in mens: h.caja(x - .09, y - v * .86, z - g - .16, x + .09, y, z - g, 'naranja2_tq', base='naranja2_tq')
    barandal(h, [(x0 + .05, y), (x0 + .05, y - v + .05), (x1 - .05, y - v + .05), (x1 - .05, y)], z, H, **k)
def hoja(h, x, y, z, w, H, g=0, nx=2, nz=3, mat='carpin_tq', vid='cristal_tq', e=.055):
    """Una hoja de ventana con sus vidrios, abierta g grados; el gozne en x."""
    with h.en(x, y, z, g):
        a, b = (w - e) / nx, (H - e) / nz; q = [rect(e + a * i, e + b * j, a * (i + 1), b * (j + 1))[::1] for i in range(nx) for j in range(nz)]; h.losa(rect(0, 0, w, H), -.02, .02, mat, huecos=q); h.plano([(e, 0, e), (w - e, 0, e), (w - e, 0, H - e), (e, 0, H - e)], vid)
def puas(h, x0, x1, z, y=0): n = int((x1 - x0) / .13); h.repite(lambda: h.tubo([(0, 0, 0), (0, -.03, .17)], [.008, .002], 'fierro_tq', 3, False), [(x0 + (x1 - x0) * i / n, y, z) for i in range(n + 1)])
def reja(h, x0, x1, z0, z1, y=0, paso=.12, mat='fierro_tq', trav=(.06, .5, .94), r=.012): n = max(1, round((x1 - x0) / paso)); h.repite(lambda: h.tubo([(0, 0, z0), (0, 0, z1)], r, mat, 4, False), [(x0 + (x1 - x0) * i / n, y, 0) for i in range(n + 1)]); [h.caja(x0, y - .012, z0 + (z1 - z0) * t - .015, x1, y + .012, z0 + (z1 - z0) * t + .015, mat, base=mat) for t in trav]
def toldo(h, x0, x1, z, v, cae, mat='toldo_tq', y=0, falda=.26, onda=.26, orla='ribete_tq', lados=True, brazos=True, rayas=None):
    """Toldo con la falda en ondas. rayas: el otro color, a franjas."""
    zb = z - cae; n = max(3, round((x1 - x0) / onda)); w = (x1 - x0) / n
    def tira(a, b, m): h.plano([(a, y - v, zb), (b, y - v, zb), (b, y, z), (a, y, z)], m); h.plano([(a, y, z - .025), (b, y, z - .025), (b, y - v, zb - .025), (a, y - v, zb - .025)], m)
    def ondas(a, k, m):   # k ondas desde a
        c = [(a + w * (i + j / 4), zb - falda * .62 - falda * .38 * sin(pi * j / 4)) for i in range(k) for j in range(5 if i == k - 1 else 4)]; c = c + [(a + w * k, zb + .004), (a, zb + .004)]; h.plano([(x, y - v - .012, q) for x, q in c], m); h.plano([(x, y - v + .004, q) for x, q in c[::-1]], m)
    if rayas: [(tira(x0 + w * i, x0 + w * (i + 1), (mat, rayas)[i % 2]), ondas(x0 + w * i, 1, (mat, rayas)[i % 2])) for i in range(n)]
    else: tira(x0, x1, mat); ondas(x0, n, mat)
    if orla: h.tubo([(x0 + w * (i + j / 4), y - v - .016, zb - falda * .62 - falda * .38 * sin(pi * j / 4)) for i in range(n) for j in range(4)] + [(x1, y - v - .016, zb - falda * .62)], .011, orla, 3, False)
    if lados: [h.plano(c if s else c[::-1], mat) for s, x in ((0, x0), (1, x1)) for c in ([(x, y - v, zb), (x, y, zb + cae * .08), (x, y, z)],)]
    if brazos: [barra(h, (x, y, zb - .02), (x, y - v + .03, zb - .02), .012) for x in (x0 + .04, x1 - .04)]
def sombrilla(h, x, y, z, r, H, mat='toldo_tq', n=8, falda=.16, g=0, palo='madera_tq'):
    c = lambda q, zz: [(q * cos(2 * pi * i / n), q * sin(2 * pi * i / n), zz) for i in range(n + 1)]; k = H - r * .34
    with h.en(x, y, z, g):
        h.malla([c(r, k - falda), c(r, k), c(.03, H)], mat, cerrada=True, suave=False); h.malla([c(.03, H - .03), c(r - .02, k - .02), c(r - .02, k - falda)], mat, cerrada=True, suave=False); barra(h, (0, 0, 0), (0, 0, H + .06), .024, palo, 6)
        for i in range(n): a = 2 * pi * i / n; barra(h, (r * .97 * cos(a), r * .97 * sin(a), k - .035), (.03 * cos(a), .03 * sin(a), H - .06), .011, palo, 3)
        h.torno([(.26, 0), (.26, .06), (.05, .1)], 'fierro_tq', n=10)
def racimos(h, x, y, z, rx, ry, rz, k, mat='ficus_tq', sem=1, gordo=.42, abajo=-.5):
    """Follaje: bultos disparejos repartidos en un elipsoide."""
    az = np.random.default_rng(sem); n, m = 7, 4
    for i in range(k):
        u = 1 - (1 - abajo) * (i + .5) / k; a = 2.4 * i + az.random() * .8; q = sqrt(max(0, 1 - u * u)) * (.62 + .18 * az.random()); e = gordo * (.8 + .4 * az.random()); X, Y, Z = x + rx * q * cos(a), y + ry * q * sin(a), z + rz * u * (.62 + .16 * az.random()); b = az.random() * 6.3; D = .78 + .44 * az.random((m + 1, n)); F = []
        for j in range(m + 1): t = -pi / 2 + pi * j / m; F.append([(X + rx * e * d * cos(t) * cos(b + 2 * pi * s / n), Y + ry * e * d * cos(t) * sin(b + 2 * pi * s / n), Z + rz * e * 1.05 * d * sin(t)) for s in range(n + 1) for d in ((D[j][s % n] if 0 < j < m else 1.),)])
        h.malla(F, mat, cerrada=True)
def penca(h, x, y, z, L, n, an, mat='verde_h_tq', sem=1, sube=.9, cae=.5):
    """Plantas de hojas largas: yuca, helecho, palmita."""
    az = np.random.default_rng(sem)
    for i in range(n):
        a = 2.4 * i + az.random() * .5; l = L * (.7 + .4 * az.random()); s = sube * (.55 + .6 * az.random()); c, q = cos(a), sin(a); F = []
        for t, w in ((0, .5), (.35, 1.), (.7, .75), (1., .06)): d = l * t * .8 * (1.05 - s * .5); F.append([(x + c * d - q * an * w * k, y + q * d + c * an * w * k, z + l * (s * t - cae * t * t)) for k in (-.5, .5)])
        h.malla(F, mat)
def maceta(h, x, y, z=0, r=.2, alto=.34, mat='barro_tq', planta='yuca', sem=1):
    h.torno([(r * .68, 0), (r * .92, alto * .8), (r * 1.06, alto * .82), (r * 1.06, alto), (r * .86, alto), (r * .84, alto * .9)], mat, x, y, z, n=10, filo=30); q = z + alto * .92
    if planta == 'yuca': penca(h, x, y, q, r * 3.4, 15, r * .3, sem=sem, sube=1.05, cae=.3)
    elif planta == 'helecho': penca(h, x, y, q, r * 3., 16, r * .42, 'verde_o_tq', sem, .75, .85)
    elif planta == 'flor': racimos(h, x, y, q + r * .5, r * 1.3, r * 1.3, r, 5, 'ficus_tq', sem, .5, -.2); racimos(h, x, y, q + r * .75, r * 1.25, r * 1.25, r, 6, 'bugam_tq', sem + 3, .26, .1)
    elif planta == 'mata': racimos(h, x, y, q + r * .8, r * 1.5, r * 1.5, r * 1.5, 7, 'ficus_tq', sem, .5, -.3)
def arriate(h, x, y, l=1.6, g=0, alto=.62, ancho=.7, arbol=2.9, sem=1, mat='ficus_tq'):
    """Jardinera de concreto con un ficus podado en bola y helechos al pie."""
    with h.en(x, y, 0, g):
        l /= 2; a = ancho / 2; h.prisma(rect(-l, -a, l, a), 0, alto, 'concreto_tq', tapa=False); h.prisma(rect(-l + .08, -a + .08, l - .08, a - .08)[::-1], alto - .07, alto, 'concreto_tq', tapa=False); h.tapa(rect(-l, -a, l, a), alto, 'concreto_tq', [rect(-l + .08, -a + .08, l - .08, a - .08)]); h.tapa(rect(-l + .08, -a + .08, l - .08, a - .08), alto - .07, 'tierra')
        if arbol: r = arbol * .27; h.tubo(suave([(.05, 0, alto - .08), (.1, .02, alto + .5), (0, -.03, arbol - r * 1.6), (.03, 0, arbol - r)], 2), [.045, .042, .04, .036, .034, .03, .03], 'tronco', 6, False); racimos(h, 0, 0, arbol - r, r, r, r * .92, 15, mat, sem, .46, -.85)
        for i, q in enumerate((-.62, .55)): penca(h, l * q, .02, alto - .06, .5, 11, .07, ('verde_o_tq', 'verde_h_tq')[i], sem + i, .8, .7)

# ---- letreros: tablas con un dibujo en lugar del nombre ----
def dibujo(h, cual, x, z, e, y, c1='rojo_tq', c2='amar_tq', c3='verde_h_tq'):
    q = lambda P, m, d=0: P2(h, [(x + e * u, z + e * v) for u, v in P], y - d, m); per = lambda P: P + [(-u, v) for u, v in P[::-1]]   # contorno simétrico: la mitad derecha, de abajo a arriba
    if cual == 'sol': [q([(.30 * cos(t - .2), .30 * sin(t - .2)), (.5 * cos(t), .5 * sin(t)), (.30 * cos(t + .2), .30 * sin(t + .2))], c1) for t in (2 * pi * i / 10 for i in range(10))]; q(redondo(0, 0, .29, 16), c2, .006)
    elif cual == 'jarro': q(per([(.14, -.45), (.33, -.2), (.34, .05), (.2, .24), (.17, .36), (.24, .46)]), c1); q(per([(.32, -.12), (.33, .0)]), c2, .006); [q([(-.31, .1), (-.46, .2), (-.42, .38), (-.18, .34), (-.2, .28), (-.36, .3), (-.38, .2), (-.27, .14)], c1)]
    elif cual == 'flor': [q([(.12 * cos(t - .55), .12 * sin(t - .55)), (.4 * cos(t - .28), .4 * sin(t - .28)), (.47 * cos(t), .47 * sin(t)), (.4 * cos(t + .28), .4 * sin(t + .28)), (.12 * cos(t + .55), .12 * sin(t + .55))], c1) for t in (2 * pi * i / 6 + .5 for i in range(6))]; q(redondo(0, 0, .15, 12), c2, .006)
    elif cual == 'agave': [q([(u * .06 - .045 * cos(t), -.4 - .045 * sin(t) * 0), (u * .06 + .045 * cos(t), -.4), (.62 * sin(t) + .05 * cos(t), -.4 + .5 * cos(t)), (.95 * sin(t) * .62, -.4 + .9 * cos(t) * .95), (.62 * sin(t) - .05 * cos(t), -.4 + .5 * cos(t))], c1, .002 * i) for i, (t, u) in enumerate((radians(g), g / 30) for g in (-66, 66, -40, 40, -17, 17, 0))]
    elif cual == 'ave': q([(-.5, .05), (-.3, -.06), (.0, -.2), (.22, -.16), (.36, .06), (.5, .12), (.37, .18), (.27, .26), (.14, .2), (.08, .06), (-.06, .1), (-.16, .42), (-.24, .12)], c1); q(redondo(.27, .16, .028, 6), c2, .006)
    elif cual == 'corazon': q(per([(0, -.42), (.38, -.02), (.44, .2), (.32, .36), (.14, .36), (0, .22)])[:-1], c1); q(per([(0, -.2), (.18, .02), (.16, .16), (0, .08)])[:-1], c2, .006)
    elif cual == 'paletas': [(q([(u - .1, -.2), (u + .1, -.2), (u + .1, .28), (u + .06, .38), (u - .06, .38), (u - .1, .28)], m), q([(u - .025, -.42), (u + .025, -.42), (u + .025, -.2), (u - .025, -.2)], c2)) for u, m in ((-.3, c1), (0, c3), (.3, 'rosa_tq'))]
def tablero(h, x, z, w, a, cuales, fondo='cal_tq', marco='azul_tq', y=0, sal=.05, colores=('rojo_tq', 'amar_tq', 'verde_h_tq'), orla=.05):
    h.losa(rect(x - w / 2, z - a / 2, x + w / 2, z + a / 2), y - sal, y, marco, atras=False); P2(h, rect(x - w / 2 + orla, z - a / 2 + orla, x + w / 2 - orla, z + a / 2 - orla), y - sal - .006, fondo); n = len(cuales); [dibujo(h, k, x + (i - (n - 1) / 2) * w / n * .92, z, min(a - 2 * orla, w / n) * .78, y - sal - .014, *colores) for i, k in enumerate(cuales)]
def rotulo(h, x, z, w, a, k=5, y=0, mat='tabla_tq', sem=1):   # un renglón de adornos donde irían las letras
    az = np.random.default_rng(sem)
    for i in range(k): u = x + (i - (k - 1) / 2) * w / k; e = w / k * .36; P2(h, [(u - e, z), (u, z - a / 2), (u + e, z), (u, z + a / 2)] if i % 2 else redondo(u, z, min(e, a / 2) * .8, 10), y - .012, mat)
def arbotante(h, x, z, v, y=0, r=.014, mat='fierro_tq'):   # la ménsula de roleos que carga un letrero: sale v hacia la calle
    barra(h, (x, y, z), (x, y - v, z), r); [h.tubo([(x, y - a, z - b) for a, b in suave(c, 2)], r * .8, mat, 4, False) for c in ([(.02, v * .52), (v * .16, v * .42), (v * .3, v * .24), (v * .26, v * .1), (v * .15, v * .12), (v * .16, v * .22), (v * .24, v * .2)], [(v * .34, .02), (v * .5, v * .2), (v * .66, v * .16), (v * .64, v * .06), (v * .56, v * .08)], [(v * .72, .02), (v * .84, v * .13), (v * .94, v * .08), (v * .9, .03)])]
def colgado(h, x, z, w, a, v, cuales, y=0, redonda=False, fondo='tabla_tq', **k):   # letrero que cuelga de su arbotante, atravesado a la calle
    arbotante(h, x, z + a / 2 + .12, v, y)
    with h.en(x, y - v * .55, 0, 90):
        for s in (-1, 1): barra(h, (s * w * .36, 0, z + a / 2 - (.12 if redonda else 0)), (s * w * .36, 0, z + a / 2 + .12), .006)
        for g in (0, 180):
            with h.en(0, 0, 0, g):
                if redonda: h.disco(0, -.03, z, a / 2, fondo, 20); h.tubo([(a / 2 * cos(2 * pi * i / 18), -.02, z + a / 2 * sin(2 * pi * i / 18)) for i in range(19)], .02, 'fierro_tq', 4, False); [dibujo(h, c, 0, z, a * .62, -.04, **k) for c in cuales]
                else: h.losa(rect(-w / 2, z - a / 2, w / 2, z + a / 2), -.025, 0, fondo, atras=False); n = len(cuales); [dibujo(h, c, (i - (n - 1) / 2) * w / n * .9, z, min(a, w / n) * .74, -.034, **k) for i, c in enumerate(cuales)]
def linterna(h, x, y, z, e=1., brazo=0.):   # farolito de cuatro caras; brazo: a qué distancia del muro cuelga
    if brazo: h.tubo([(x, y + brazo, z + .42 * e), (x, y + brazo * .5, z + .52 * e), (x, y, z + .4 * e)], .012, 'fierro_tq', 4, False)
    h.torno([(.055 * e, 0), (.1 * e, .28 * e)], 'foco_tq', x, y, z, n=4, suave=False, g=45); h.torno([(.03 * e, -.05 * e), (.065 * e, -.005 * e), (.06 * e, .0)], 'fierro_tq', x, y, z, n=4, suave=False, g=45); h.torno([(.135 * e, .28 * e), (.12 * e, .31 * e), (.03 * e, .4 * e), (.012 * e, .46 * e)], 'fierro_tq', x, y, z, n=4, suave=False, g=45)
    for i in range(4): a = radians(45 + 90 * i) + pi / 4 * 0; barra(h, (x + .058 * e * cos(a) * 1.42 * .72, y + .058 * e * sin(a) * 1.42 * .72, z), (x + .104 * e * cos(a) * 1.42 * .72, y + .104 * e * sin(a) * 1.42 * .72, z + .28 * e), .008 * e)
def poste(h, x, y, alto=4.1):   # el farol de la calle, de fuste acanalado
    h.torno([(.2, 0), (.2, .12), (.13, .2), (.13, .62), (.155, .66), (.155, .74), (.075, .86), (.062, alto - .5), (.085, alto - .47), (.085, alto - .42), (.04, alto - .36), (.05, alto - .12)], 'fierro_tq', x, y, n=10, filo=30); linterna(h, x, y, alto - .1, 1.9)

# ---- lo que hay en las tiendas ----
def cuarto(h, x0, x1, y0, y1, z0, z1, muro='adentro_tq', piso='piso_t_tq', techo='cielo_tq'):
    with h.fino(.45):
        h.plano([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], muro); h.plano([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], muro); h.plano([(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)], muro); h.tapa(rect(x0, y0, x1, y1), z0, piso); h.tapa(rect(x0, y0, x1, y1), z1, techo, abajo=True)
def blusa(h, a, b, vuelo=1.):   # un huipil en su gancho, con el bordado del pecho y la orilla
    c = [(-.2 * vuelo, -.62), (.2 * vuelo, -.62), (.16, -.2), (.3, -.27), (.34, -.12), (.12, .02), (.05, -.03), (-.05, -.03), (-.12, .02), (-.34, -.12), (-.3, -.27), (-.16, -.2)]; h.plano([(x, 0, z) for x, z in c], a); h.plano([(x, .03, z) for x, z in c[::-1]], a); P2(h, [(-.12, -.24), (.12, -.24), (.13, -.06), (.05, -.07), (-.05, -.07), (-.13, -.06)], -.008, b); P2(h, [(-.195 * vuelo, -.57), (.195 * vuelo, -.57), (.19 * vuelo, -.5), (-.19 * vuelo, -.5)], -.008, b); barra(h, (0, .015, -.02), (0, .015, .12), .006)
def rebozo(h, a, b, w=.42, l=1.1): [P2(h, rect(-w / 2, -l + l * i / 7, w / 2, -l + l * (i + 1) / 7), 0, (a, b)[i % 2]) for i in range(7)]; h.plano([(w / 2, .02, -l), (-w / 2, .02, -l), (-w / 2, .02, 0), (w / 2, .02, 0)], a)
def sombrero(h, mat='palma2_tq', cinta='rojo_tq'): h.torno([(.24, .05), (.17, .0), (.1, .015), (.095, .05), (.088, .13), (.05, .15), (0, .145)], mat, n=10, filo=40); h.torno([(.1, .02), (.097, .05)], cinta, n=10)
def jarro(h, mat, b='crema_tq', e=1.): h.torno([(.05 * e, 0), (.1 * e, .08 * e), (.1 * e, .15 * e), (.055 * e, .22 * e), (.07 * e, .27 * e)], mat, n=7, filo=60); h.torno([(.101 * e, .1 * e), (.102 * e, .135 * e)], b, n=7)
def repisa(h, x0, x1, y, z, f=.3, mat='madera_tq'): h.caja(x0, y - f, z - .03, x1, y, z, mat, base=mat)
_T = ['rosa_tq', 'turq_tq', 'amar_tq', 'azul_tq', 'rojo_tq', 'mora_tq', 'verde_tq', 'naran_tq', 'crema_tq']
def fila(h, hace, x0, x1, y, z, paso, sem, k=3):   # una hilera de cosas de k colores, salteadas
    n = max(1, int((x1 - x0) / paso)); az = np.random.default_rng(sem); c = [_T[i] for i in az.permutation(len(_T))[:k]]; d = [i % k for i in range(n)]
    for j in range(k): h.repite(lambda: hace(c[j], c[(j + 1) % k]), [(x0 + (x1 - x0) * (i + .5) / n, y, z) for i in range(n) if d[i] == j])
def tienda(h, x0, x1, tipo, sem, y=.92, z=.12, z1=2.72, hondo=2.3):
    """Un local por dentro: el cuarto y su mercancía. y: donde empieza."""
    m = (x0 + x1) / 2; w = x1 - x0; Y = y + hondo; cuarto(h, x0, x1, y, Y, z, z1 + .7)
    if tipo == 'ropa': [fila(h, lambda a, b: blusa(h, a, b), x0 + .15, x1 - .15, Y - .12 - .5 * (i == 0), z + q, .5, sem + i) for i, q in enumerate((1.35, 2.35))]; [fila(h, lambda a, b: rebozo(h, a, b), x0 + .1, x0 + w * .34, y + .55, z + 2.4, .44, sem + 5, 2)]
    elif tipo == 'sombreros':
        for q in (.7, 1.25, 1.8, 2.3): repisa(h, x0 + .08, x1 - .08, Y, z + q); fila(h, lambda a, b: sombrero(h, 'palma2_tq' if a in ('amar_tq', 'crema_tq', 'naran_tq') else 'crema_tq', b), x0 + .25, x1 - .25, Y - .22, z + q, .5, sem + int(q * 9))
        fila(h, lambda a, b: rebozo(h, a, b, .36, .8), x0 + .1, x1 - .1, y + .3, z1 + .45, .5, sem + 7)
    elif tipo in ('barro', 'platos'):
        for q in (.55, 1.05, 1.55, 2.05): repisa(h, x0 + .08, x1 - .08, Y, z + q); fila(h, lambda a, b: jarro(h, a, b, 1.15), x0 + .15, x1 - .15, Y - .16, z + q, .3, sem + int(q * 9))
        if tipo == 'platos': [fila(h, lambda a, b: (h.disco(0, 0, 0, .16, a, 12), h.disco(0, -.012, 0, .1, b, 12), h.disco(0, -.02, 0, .045, 'crema_tq', 8)), x0 + .1, x1 - .1, Y - .02, z + q, .42, sem + 3 + int(q)) for q in (2.45, 2.85)]
        h.caja(x0 + .3, y + .5, z, x1 - .5, y + .95, z + .5, 'madera_tq'); fila(h, lambda a, b: jarro(h, a, b, 1.7), x0 + .35, x1 - .55, y + .72, z + .5, .42, sem + 9)
    elif tipo == 'paletas': h.caja(x0 + .25, y + .35, z, x1 - .4, y + 1.0, z + .95, 'cal_tq'); P2(h, rect(x0 + .35, z + .5, x1 - .5, z + .85), y + .342, 'aparador_tq'); fila(h, lambda a, b: h.caja(-.1, -.16, 0, .1, .16, .06, a), x0 + .35, x1 - .5, y + .66, z + .95, .25, sem, 5); tablero(h, m, z + 2.1, w * .8, .9, ('paletas', 'paletas', 'paletas'), 'cal_tq', 'rosa_tq', Y)
    elif tipo == 'panes': h.caja(x0 + .2, y + .45, z, x1 - .3, y + 1.05, z + 1.25, 'cal_tq'); P2(h, rect(x0 + .28, z + .25, x1 - .38, z + 1.15), y + .442, 'aparador_tq'); [fila(h, lambda a, b: h.bulto(0, 0, .05, .11, .09, .07, 'ribete_tq' if a in _T[:5] else 'madera_tq', 7, 3), x0 + .3, x1 - .4, y + .43, z + q, .24, sem) for q in (.32, .72)]; tablero(h, m, z + 2.2, w * .55, .6, ('corazon',), 'rojo_tq', 'crema_tq', Y, colores=('crema_tq', 'amar_tq', 'crema_tq'))
    elif tipo == 'plata': h.caja(x0 + .25, y + .6, z, x1 - .25, y + 1.1, z + .92, 'tabla_tq'); P2(h, rect(x0 + .3, z + .45, x1 - .3, z + .88), y + .592, 'aparador_tq'); [(repisa(h, x0 + .3, x1 - .3, Y, z + q, .28, 'cal_tq'), P2(h, rect(x0 + .3, z + q + .05, x1 - .3, z + q + .42), Y - .02, 'aparador_tq'), fila(h, lambda a, b: h.caja(-.05, -.05, 0, .05, .05, .15, a), x0 + .35, x1 - .35, Y - .17, z + q, .2, sem + int(q * 7))) for q in (1.1, 1.6, 2.1)]
    elif tipo == 'huaraches': [(repisa(h, x0 + .06, x1 - .06, Y, z + q), fila(h, lambda a, b: h.caja(-.05, -.13, 0, .05, .13, .07, a), x0 + .1, x1 - .1, Y - .17, z + q, .17, sem + int(q * 9), 4)) for q in (.35, .75, 1.15, 1.55, 1.95, 2.35)]
def caballete(h, x, y, g, fondo, a=1.25, w=.68):   # el anuncio de dos hojas en la banqueta
    with h.en(x, y, 0, g):
        for s in (0, 180):
            with h.en(0, 0, 0, s): h.plano([(-w / 2, -.24, .04), (w / 2, -.24, .04), (w / 2, -.03, a), (-w / 2, -.03, a)], 'madera_tq'); F = lambda u, v, d=.012: (u, -.24 + .21 * (v - .04) / (a - .04) - d, v); h.plano([F(-w / 2 + .05, .12), F(w / 2 - .05, .12), F(w / 2 - .05, a - .06), F(-w / 2 + .05, a - .06)], fondo); [h.plano([F(u + .11 * cos(t), v + .11 * sin(t), .02) for t in (2 * pi * i / 8 for i in range(8))], c) for u, v, c in ((-.13, .95, 'rosa_tq'), (.13, .95, 'amar_tq'), (-.13, .65, 'verde_tq'), (.13, .65, 'rojo_tq'), (0, .35, 'naran_tq'))]
def bici(h, x, y, g, mat='cal_tq'):
    with h.en(x, y, 0, g):
        for u in (-.52, .52): h.tubo([(u + .33 * cos(2 * pi * i / 16), 0, .34 + .33 * sin(2 * pi * i / 16)) for i in range(17)], .017, 'fierro_tq', 4, False); [barra(h, (u + .3 * cos(t), 0, .34 + .3 * sin(t)), (u - .3 * cos(t), 0, .34 - .3 * sin(t)), .004, 'concreto_tq', 3) for t in (0, .8, 1.6, 2.4)]
        for a, b in (((-.52, .34), (-.1, .32)), ((-.1, .32), (-.22, .86)), ((-.52, .34), (-.2, .74)), ((-.1, .32), (.38, .72)), ((-.2, .72), (.36, .78)), ((.52, .34), (.36, .98))): barra(h, (a[0], 0, a[1]), (b[0], 0, b[1]), .017, mat)
        h.bulto(-.24, 0, .9, .13, .07, .035, 'tabla_tq', 7, 3); h.tubo([(.42, -.24, .98), (.34, -.12, 1.03), (.34, .12, 1.03), (.42, .24, .98)], .012, 'fierro_tq', 4, False); h.torno([(.1, 0), (.15, .2)], 'palma2_tq', .56, 0, .74, n=8); racimos(h, .56, 0, .98, .17, .15, .1, 6, 'bugam_tq', 4, .5, 0)
def llama(h, x, y, g):   # la llama blanca de la puerta, con su sarape
    with h.en(x, y, 0, g):
        h.bulto(0, 0, .72, .4, .2, .23, 'lana_tq', 9, 5); [h.tubo([(u, v, .62), (u, v, 0)], [.07, .045], 'lana_tq', 6, False) for u in (-.24, .24) for v in (-.1, .1)]; h.tubo([(.28, 0, .78), (.4, 0, 1.05), (.42, 0, 1.38)], [.13, .1, .085], 'lana_tq', 7); h.bulto(.5, 0, 1.42, .15, .085, .085, 'lana_tq', 7, 4); [h.tubo([(.4, v, 1.46), (.39, v * 1.3, 1.62)], [.03, .008], 'lana_tq', 4, False) for v in (-.05, .05)]
        for i, m in enumerate(('rojo_tq', 'amar_tq', 'rojo_tq', 'turq_tq', 'rojo_tq')): u = -.24 + .1 * i; h.malla([[(u, -.235 * s, z), (u + .1, -.235 * s, z)] for s, z in ((1.02, .55), (1.06, .74), (.75, .91), (0, .975), (-.75, .91), (-1.06, .74), (-1.02, .55))][::-1], m)
def abanicos(h, x, y):
    """El arco de palmas secas con flores, en su pileta de concreto."""
    az = np.random.default_rng(11); h.prisma(rect(x - 1.25, y - .4, x + 1.25, y + .4), 0, .48, 'concreto_tq'); C = suave([(-.95, 0, .4), (-1.05, 0, 1.6), (-.85, 0, 2.9), (-.2, 0, 3.75), (.55, 0, 3.6), (.95, 0, 2.7), (1.0, 0, 1.5), (.9, 0, .4)], 6)
    for i, (u, v, z) in enumerate(C):
        for s in range(2 if i % 3 else 1):
            r = .34 + .2 * az.random(); a = az.random() * 6.28; k = 9; o = az.random() * 1.4 - .7; gx = 150 * az.random() - 75 + (0, 180)[s]
            with h.en(x + u + .1 * o, y + .22 * (1 - 2 * s) * -1, z, gx):   # un abanico plisado
                c, q = cos(a), sin(a); F = [[(r * t * cos(p) * c - r * t * sin(p) * q, -.03 - (.05 if j % 2 else 0) * t - .1 * t, r * t * cos(p) * q + r * t * sin(p) * c) for j in range(k + 1) for p in (-1.35 + 2.7 * j / k,)] for t in (.08, 1.)]; h.malla(F if (F[0][0][0] * 0 + 1) else F, ('palma_tq', 'palma2_tq')[az.random() < .35], suave=False)
        if i % 5 == 2: racimos(h, x + u, y - .28, z, .17, .13, .15, 4, 'bugam_tq', i, .55, -.3)
        if i % 7 == 4: penca(h, x + u, y - .22, z, .55, 8, .06, 'verde_h_tq', i, .5, .9)
    maceta(h, x + .75, y - .62, 0, .24, .4, 'cal_tq', 'mata', 5); maceta(h, x + 1.45, y - .5, 0, .2, .42, 'barro_tq', 'yuca', 6); maceta(h, x - 1.0, y - .55, 0, .2, .3, 'barro_tq', 'helecho', 7)
def banca(h, x, y, g=0, l=1.6):
    with h.en(x, y, 0, g): [h.caja(-l / 2, -.42 + .13 * i, .42, l / 2, -.33 + .13 * i, .45, 'tabla_tq', base='tabla_tq') for i in range(3)]; [h.caja(-l / 2, -.03, .56 + .14 * i, l / 2, 0, .66 + .14 * i, 'tabla_tq', base='tabla_tq') for i in range(3)]; [(h.caja(u - .025, -.42, 0, u + .025, 0, .42, 'fierro_tq'), h.caja(u - .025, -.02, .42, u + .025, .03, .98, 'fierro_tq')) for u in (-l / 2 + .12, l / 2 - .12)]
def bote(h, x, y): h.torno([(.2, .04), (.23, .1), (.23, .78), (.25, .8), (.25, .84), (.2, .95), (0, 1.0)], 'fierro_tq', x, y, n=10, filo=30)

# ---- la casa naranja (N5): dos pisos, el de arriba volado sobre las tiendas, y el torreón de la esquina del jardín ----
def casa_naranja(h):
    X0, X1, Z, C = 1.2, 40.2, 3.55, 8.17; m = 'naranja_tq'; v = []
    # arriba: ventanas (x0, x1), puertas con balcón (x0, x1, balcón, losa)
    VE = [(1.75, 3.7), (10.9, 13.1), (14.55, 16.6), (28.45, 30.75), (32.6, 34.85)]; PU = [(6.0, 8.0, 2.75, 8.9, 0), (18.35, 20.0, 17.55, 20.85, 0), (23.75, 25.6, 22.7, 26.6, 0), (36.55, 38.15, 35.75, 39.1, 1)]
    for a, b in VE: v.append(dict(tipo='rect', u=(a + b) / 2 - X0, z=5.05, w=b - a, h=1.3, prof=.34, fondo='oscuro_tq', jamba='negra_tq'))
    for a, b, *_ in PU: v.append(dict(tipo='rect', u=(a + b) / 2 - X0, z=4.17, w=b - a, h=2.35, prof=.36, fondo='oscuro_tq', jamba='negra_tq'))
    h.muro((X0, 0), (X1, 0), Z, C + .02, m, v); K = [(-.02, 0), (-.02, .07), (.1, .07), (.1, .12), (.3, .12), (.3, 0)]
    for a, b in VE:   # marco de piedra negra con repisón, dos hojas abiertas hacia afuera y púas arriba
        h.moldura([(a, 0, 5.05), (b, 0, 5.05), (b, 0, 6.35), (a, 0, 6.35)], (0, -1, 0), K, 'negra_tq', cerrada=True); w = (b - a) / 2; hoja(h, a + .03, -.03, 5.08, w * .8, 1.24, -62 - 5 * (a % 3));
        with h.en(b - .03, -.03, 5.08, 0, 1, True): hoja(h, 0, 0, 0, w * .8, 1.24, -48 - 6 * (b % 3))
        barra(h, ((a + b) / 2, .1, 5.05), ((a + b) / 2, .1, 6.35), .02, 'carpin_tq'); puas(h, a - .28, b + .28, 6.65, -.05)
    for i, (a, b, c, d, negra) in enumerate(PU):   # puertas de dos hojas, con guardapolvo
        h.moldura([(b, 0, 4.17), (b, 0, 6.52), (a, 0, 6.52), (a, 0, 4.17)], (0, -1, 0), K, 'negra_tq'); moldura(h, a - .36, b + .36, 6.82, .42, .34, 'negra_tq'); puas(h, a - .3, b + .3, 7.26, -.12); w = (b - a) / 2; hoja(h, a + .02, -.02, 4.2, w * .92, 2.28, -86 + 9 * i, 2, 5)
        with h.en(b - .02, -.02, 4.2, 0, 1, True): hoja(h, 0, 0, 0, w * .92, 2.28, -96 + 11 * i, 2, 5)
        if negra: balcon(h, c, d, 4.16, .95, .98, .24, mens=(c + .35, d - .35), panza=.1)
        else: h.caja(c, -.95, 3.66, d, 0, 4.16, m, base='cielo_tq'); moldura(h, c, d, 4.02, .14, .05, m, -.95, 1); barandal(h, [(c + .06, 0), (c + .06, -.89), (d - .06, -.89), (d - .06, 0)], 4.16, .98, panza=.12)
    # macetas y enredaderas de los balcones
    for x, s, q in ((3.2, 1, 'mata'), (4.1, 2, 'helecho'), (5.0, 3, 'mata'), (8.5, 4, 'flor'), (17.95, 5, 'helecho'), (20.4, 6, 'flor'), (23.1, 7, 'mata'), (26.15, 8, 'yuca'), (36.1, 9, 'yuca'), (38.6, 10, 'yuca')): maceta(h, x, -.6, 4.16, .2, .36, planta=q, sem=s)
    racimos(h, 3.6, -.92, 4.75, .95, .28, .8, 12, 'ficus_tq', 21, .4, -1.); racimos(h, 4.6, -.98, 4.3, .5, .2, .75, 8, 'ficus2_tq', 22, .4, -1.)
    [h.tubo([(x, -.45, 4.5), (x + .1, -.5, 5.6), (x - .06, -.52, 6.5)], [.05, .04, .035], 'tronco', 5, False) or penca(h, x - .06, -.52, 6.5, .75, 16, .07, 'verde_h_tq', 30 + i, .8, .7) for i, x in enumerate((36.15, 38.62))]
    # la cornisa blanca, los ganchos de donde cuelgan los cables y el pretil
    h.barrido([(X0, 14), (X0, 0), (X1, 0), (X1, .8)], [(0, 0), (.05, .03), (.05, .16), (.13, .2), (.13, .27), (.2, .33), (.2, .5), (.24, .54), (.24, .63), (-.25, .66)], 'blanco_tq', False, C); h.repite(lambda: h.tubo([(0, 0, 0), (0, -.13, 0), (0, -.17, .06), (0, -.13, .1)], .014, 'fierro_tq', 4, False), [(X0 + .9 + 2.72 * i, 0, 7.98) for i in range(15)])
    h.repite(lambda: h.tubo([(.0, -.03, 7.72), (0, -.03, 7.8)], .02, 'foco_tq', 4), [(X0 + .6 + 1.3 * i, 0, 0) for i in range(30)]); barra(h, (X0, -.03, 7.82), (X1, -.03, 7.82), .008)
    # toldos de crema sobre los balcones y las ventanas del oriente
    for a, b in ((17.5, 20.9), (22.7, 26.6), (28.0, 31.2), (32.2, 35.25)): toldo(h, a, b, 7.62 if a < 27 else 7.2, 1.15, .72, falda=.3)
    toldo(h, 33.1, 36.7, 3.38, 1.35, .62, 'petroleo_tq', .5, .2, .3, None)
    # letreros
    tablero(h, 11.95, 4.28, 1.75, .56, ('flor', 'sol', 'flor'), 'cal_tq', 'azul_tq', colores=('azul_tq', 'azul_tq', 'verde_h_tq')); tablero(h, 14.0, 4.45, .95, .86, ('corazon',), 'rojo_tq', 'cal_tq', colores=('crema_tq', 'rosa_tq', 'crema_tq')); P2(h, [(15.55 + .62 * cos(t) * (1 + .07 * cos(8 * t)), 4.3 + .2 * sin(t) * (1 + .12 * cos(8 * t))) for t in (2 * pi * i / 32 for i in range(32))], -.03, 'cal_tq'); rotulo(h, 15.55, 4.3, .84, .16, 5, -.035, 'azul_tq')
    tablero(h, 24.6, 3.92, 1.7, .4, ('paletas', 'flor', 'paletas'), 'cal_tq', 'verde_tq', -.95); tablero(h, 29.6, 4.14, 2.95, .72, ('sol', 'ave', 'jarro', 'sol'), 'cal_tq', 'crema_tq', colores=('rojo_tq', 'amar_tq', 'verde_h_tq')); tablero(h, 33.75, 4.14, 2.5, .72, ('flor', 'agave', 'flor'), 'cal_tq', 'turq_tq', colores=('azul_tq', 'amar_tq', 'verde_h_tq'), orla=.1)
    h.disco(39.42, -.06, 4.55, .56, 'cal_tq', 28); h._faja([(39.42 + .56 * cos(2 * pi * i / 28), -.06, 4.55 - .56 * sin(2 * pi * i / 28)) for i in range(29)], [(39.42 + .56 * cos(2 * pi * i / 28), 0, 4.55 - .56 * sin(2 * pi * i / 28)) for i in range(29)], 'cal_tq'); dibujo(h, 'agave', 39.42, 4.6, .78, -.075, 'azul_tq')
    colgado(h, 21.75, 5.55, 1.15, .42, 1.5, ('sol', 'sol', 'sol'), c1='amar_tq', c2='tabla_tq'); colgado(h, 27.45, 3.05, .7, .7, 1.05, ('paletas',), .3, True, 'crema_tq'); colgado(h, 31.95, 4.9, .7, .7, .95, ('ave',), 0, True, 'amarilla_tq', c1='azul_tq')
    h.tubo([(31.6, 0, 6.55), (31.6, -.35, 6.75), (31.6, -.72, 6.6), (31.6, -.75, 6.2)], .025, 'fierro_tq', 5, False); h.torno([(.2, 0), (.17, .13), (.05, .24), (.04, .34)], 'fierro_tq', 31.6, -.75, 5.86, n=10, filo=30); h.bola(31.6, -.75, 5.76, .1, 'foco_tq', 8, 5)
    # abajo: el paño remetido, sus pilastras y las tiendas
    Y = .82; h.tapa([(X0, 0), (X1, 0), (X1, Y + .1), (X0, Y + .1)], Z, 'cielo_tq', abajo=True); PI = [1.42, 5.72, 8.32, 12.72, 16.5, 18.42, 21.6, 25.2, 28.5, 32.1, 34.6]
    for x in PI: h.prisma(rect(x - .23, .22, x + .23, Y + .1), 0, Z, 'naranja2_tq', tapa=False); h.barrido(vuelta(x - .23, x + .23, .22, .7), [(0, 0), (.03, 0), (.03, .3), (0, .33)], 'naranja2_tq', False); h.barrido(vuelta(x - .23, x + .23, .22, .7), [(0, 0), (.05, .06), (.05, .16), (0, .16)], 'naranja2_tq', False, Z - .16)
    T = ['platos', 'reja', 'plata', 'panes', 'paso', 'cafe', 'paletas', 'ropa', 'sombreros', 'huaraches']
    for i, t in enumerate(T):
        a, b = PI[i] + .23, PI[i + 1] - .23; c = (a + b) / 2; h.caja(a, .3, 0, b, Y + .1, .1, 'piso_t_tq'); alto = 2.72 if t not in ('paso', 'cafe') else 3.0
        if t in ('paso', 'cafe'):   # el pasillo amarillo y la entrada blanca de los altos
            q = 'amarilla_tq' if t == 'paso' else 'cal_tq'; cuarto(h, a, b, Y, Y + 3.2, .1, Z, q, 'piso_t_tq');
            if t == 'cafe': h.muro((a, Y + 1.1), (b, Y + 1.1), .1, Z, 'cal_tq', [dict(tipo='rect', u=(b - a) * .32, z=.1, w=1.05, h=2.3, prof=.12, fondo='madera_tq', hojas=2, filas=3, marco=(.12, .04, 'tabla_tq'))]); tablero(h, b - .85, 1.7, .85, 1.35, ('flor',), 'cal_tq', 'madera_tq', Y + 1.1); rotulo(h, c, 3.05, 1.9, .26, 7, Y + 1.0, 'tabla_tq')
            linterna(h, a + .28 if t == 'paso' else b - .3, Y + .5, 2.3, 1.1, -.0)
        else: tienda(h, a, b, 'barro' if t == 'reja' else t, 40 + i, Y + .1, .1)
        # el travesaño y el medio punto de roleos sobre crema
        if t != 'cafe': h.caja(a, Y - .02, alto, b, Y + .05, alto + .07, 'fierro_tq', base='fierro_tq'); P2(h, rect(a, alto + .07, b, Z), Y + .03, 'cielo_tq'); n = max(2, round((b - a) / .95)); w = (b - a) / n; h.repite(lambda: rizo(h, w, Z - alto - .04, 0, .013), [(a + w * (j + .5), Y - .01, alto + .04) for j in range(n)])
        # las rejas de la puerta, abiertas de lado a lado
        if t == 'reja': reja(h, a, b, .1, alto, Y, .11, trav=(.02, .36, .4, .98)); n = 3; w = (b - a) / n; h.repite(lambda: rizo(h, w, .8, 0, .011), [(a + w * (j + .5), Y - .02, 1.12) for j in range(n)])
        elif t != 'cafe':
            for s, x, g in ((False, a + .02, -78), (True, b - .02, -70)):
                with h.en(x, Y, 0, 0, 1, s):
                    with h.en(0, 0, 0, g): w = min(.85, (b - a) * .28); reja(h, 0, w, .14, alto - .05, 0, .105, trav=(.0, .4, 1.)); rizo_ = h.en(w / 2, 0, 1.2); rizo_.__enter__(); rizo(h, w, .75, 0, .01); rizo_.__exit__(None, None, None)
    # el lienzo de la puerta roja y la ventana enrejada
    A, B = PI[-1] + .23, X1; h.muro((A, Y), (B, Y), 0, Z, m, [dict(tipo='rect', u=1.05 - .0, z=.06, w=1.55, h=2.55, prof=.2, fondo='tabla_tq', hojas=2, filas=5, jamba='negra_tq'), dict(tipo='rect', u=4.05, z=.85, w=1.25, h=1.95, prof=.26, fondo='cristal_tq', jamba='negra_tq')])
    h.moldura([(A + 1.825, Y, .0), (A + 1.825, Y, 2.61), (A + .275, Y, 2.61), (A + .275, Y, 0)], (0, -1, 0), K, 'negra_tq'); h.moldura([(A + 3.425, Y, .85), (A + 4.675, Y, .85), (A + 4.675, Y, 2.8), (A + 3.425, Y, 2.8)], (0, -1, 0), K, 'negra_tq', cerrada=True); reja(h, A + 3.42, A + 4.68, .85, 2.8, Y - .1, .125, trav=(.0, .33, .66, 1.))
    h.barrido([(A, Y), (B, Y)], [(0, 0), (.03, 0), (.03, .42), (0, .44)], 'naranja2_tq', False)
    # el costado de la calle que cruza: ventana con marco, el paño amarillo y su cornisa
    with h.en(X0, 14, 0, -90):   # x crece hacia el sur
        h.muro((0, 0), (14, 0), 0, C + .02, m, [dict(tipo='rect', u=12.2, z=5.05, w=1.5, h=1.35, prof=.3, fondo='oscuro_tq', jamba='negra_tq'), dict(tipo='rect', u=8.6, z=5.05, w=1.2, h=1.35, prof=.3, fondo='oscuro_tq', jamba='negra_tq'), dict(tipo='rect', u=11.6, z=.12, w=3.2, h=2.6, prof=.3, jamba='negra_tq'), dict(tipo='rect', u=7.4, z=.1, w=1.3, h=2.5, prof=.22, fondo='tabla_tq', hojas=2, jamba='negra_tq'), dict(tipo='rect', u=4.2, z=.9, w=1.4, h=1.8, prof=.22, fondo='cristal_tq', jamba='negra_tq')])
        for u, z, w, k in ((12.2, 5.05, 1.5, 1.35), (8.6, 5.05, 1.2, 1.35), (4.2, .9, 1.4, 1.8)): h.moldura([(u - w / 2, 0, z), (u + w / 2, 0, z), (u + w / 2, 0, z + k), (u - w / 2, 0, z + k)], (0, -1, 0), K, 'negra_tq', cerrada=True); hoja(h, u - w / 2 + .02, .0, z + .03, w * .45, k - .06, -40)
        h.moldura([(8.05, 0, .1), (8.05, 0, 2.6), (6.75, 0, 2.6), (6.75, 0, .1)], (0, -1, 0), K, 'negra_tq'); tienda(h, 10.0, 13.15, 'barro', 71, .3, .1, 2.7, 1.2); tablero(h, 10.2, 5.7, .75, 1.3, ('flor',), 'cal_tq', 'azul_tq', colores=('azul_tq', 'amar_tq', 'verde_h_tq')); tablero(h, 13.35, 3.35, .62, .4, (), 'azul_tq', 'cal_tq', orla=.03); rotulo(h, 13.35, 3.35, .5, .1, 5, -.057, 'cal_tq'); toldo(h, 9.6, 13.4, 3.35, 1.2, .55); maceta(h, 11.0, -.3, 4.4, .16, .28, planta='flor', sem=15); h.barrido([(0, 0), (14, 0)], [(0, 0), (.03, 0), (.03, .5), (0, .52)], 'naranja2_tq', False)
    # la azotea: el pretil de herrería con plantas, la pérgola negra y las sombrillas
    F = 8.62; h.tapa([(X0 + .1, .1), (22.4, .1), (22.4, 7), (X0 + .1, 7)], F, 'losa_tq'); barandal(h, [(X0 + .12, 7), (X0 + .12, .1), (X1 - .1, .1)], F + .2, .82, .95, r=.013, fino=0); az = np.random.default_rng(5)
    for i in range(17): x = X0 + 1.1 + 2.25 * i + az.random(); h.caja(x - .55, .22, F, x + .55, .48, F + .34, 'barro_tq'); racimos(h, x, .28, F + .5, .62, .3, .34 + .2 * az.random(), 6, ('ficus_tq', 'ficus2_tq')[i % 2], 60 + i, .5, -.4)
    for i in (0, 3, 4, 8, 12, 15): x = X0 + 1.6 + 2.25 * i; racimos(h, x, -.12, F - .22, .55, .16, .5, 7, ('ficus_tq', 'bugam_tq')[i % 4 == 0], 80 + i, .45, -1.)
    for x in (2.2, 8.2, 14.2, 20.2):
        for y in (.75, 6.4): h.caja(x - .05, y - .05, F, x + .05, y + .05, 11.35, 'fierro_tq')
        h.caja(x - .05, .3, 11.25, x + .05, 6.8, 11.4, 'fierro_tq', base='fierro_tq')
    for y in (.75, 6.4): h.caja(1.6, y - .05, 11.28, 20.8, y + .05, 11.4, 'fierro_tq', base='fierro_tq')
    h.repite(lambda: h.caja(-.03, .4, 11.4, .03, 6.7, 11.46, 'fierro_tq', base='fierro_tq'), [(2.2 + .75 * i, 0, 0) for i in range(25)]); toldo(h, 2.2, 20.2, 11.35, 2.35, .95, 'toldo_tq', .9, .3, .36, brazos=False, lados=False)
    for x in (2.25, 8.25, 14.25): h.malla([[(x + .12 * (j % 2) + .08 * j, .8 + (.04 if j % 2 else 0), z) for j in range(6)] for z in (F, 11.2)], 'cal_tq', suave=False)
    for x, y, r in ((5.2, 2.4, 1.25), (11.2, 2.2, 1.25), (17.2, 2.6, 1.25)): h.torno([(.42, .72), (.42, .76), (.04, .76)], 'madera_tq', x, y, F, n=10, filo=30); barra(h, (x, y, F), (x, y, F + .74), .03)
    for i, x in enumerate((24.0, 26.9, 29.6, 32.3, 35.0, 37.8)): sombrilla(h, x, 1.5 + .3 * (i % 2), F, 1.35, 2.5 + .12 * (i % 3), g=11 * i)
    # atrás: la lámina verde pálido, tinacos y paneles; y los muros que no dan a la calle
    h.tapa([(22.4, .1), (X1, .1), (X1, 3), (22.4, 3)], F, 'losa_tq'); h.prisma(rect(22.4, 3, 36.2, 13.6), 7.5, 9.6, 'blanco_tq', tapa=False); h.repite(lambda: h.plano([(0, 2.8, 9.62), (.46, 2.8, 9.62), (.46, 13.8, 10.05), (0, 13.8, 10.05)], 'lamina_tq'), [(22.2 + .5 * i, 0, .03 * (i % 2)) for i in range(28)]); h.tapa(rect(22.2, 2.8, 36.4, 13.8), 9.58, 'lamina_tq')
    h.plano([(X1, .8, 0), (X1, 14.4, 0), (X1, 14.4, C), (X1, .8, C)], m); h.plano([(22.4, 14.4, 0), (22.4, 7, 0), (22.4, 7, C), (22.4, 14.4, C)], m); h.plano([(22.4, 7, 0), (X0, 7, 0), (X0, 7, C), (22.4, 7, C)], m); h.plano([(X1, 14.4, 0), (22.4, 14.4, 0), (22.4, 14.4, C), (X1, 14.4, C)], m); h.tapa(rect(36.4, 3, X1, 14.4), C + .1, 'azotea_tq')
    [h.torno([(.55, 0), (.55, 1.1), (.3, 1.35), (.28, 1.45), (0, 1.45)], 'tinaco_tq', x, y, C + .3, n=12, filo=30) for x, y in ((38.2, 11.8), (38.4, 10.2))]

def torreon(h):
    """El cuerpo alto de la esquina del jardín: dos portadas de piedra negra, una a cada calle, bajo un renglón de respiraderos."""
    X0, X1, Y, W, Z = 40.2, 46.3, .8, 5.9, 9.75; m = 'naranja_tq'
    def cara(l, u, junto):   # una cara de l metros con la portada centrada en u; junto: de qué lado abre el portón de duelas
        a, b = u - 1.05, u + 1.05; h.muro((0, 0), (l, 0), 0, Z, m, [dict(tipo='rect', u=u, z=.06, w=2.1, h=7.0, prof=.45, jamba='negra_tq')] + [dict(tipo='rect', u=l * (i + .5) / 4, z=8.95, w=.34, h=.34, prof=.12, fondo='negra_tq', jamba='naranja2_tq') for i in range(4)])
        for s, x in ((-1, a), (1, b)): c = [(x - .5, 0), (x, 0)] if s < 0 else [(x, 0), (x + .5, 0)]; h.pilastra(c[0], c[1], 0, 7.05, .14, 'negra_tq', .5, .34, .06); h.caja(c[0][0] + .13, -.17, .75, c[1][0] - .13, -.13, 6.5, 'negra_tq')
        h.losa(rect(a - .5, 7.05, b + .5, 7.5), -.14, 0, 'negra_tq', atras=False); moldura(h, a - .62, b + .62, 7.5, .55, .5, 'negra_tq', 0, 4); puas(h, a - .55, b + .55, 8.06, -.2)
        cuarto(h, a, b, .45, 3.4, .06, 3.3, 'adentro_tq', 'piso_t_tq'); h.caja(a, .02, 3.3, b, .5, 3.95, 'cal_tq', base='cal_tq'); h.caja(a + .1, .7, .06, b - .5, 1.15, 1.12, 'noche_tq'); h.caja(a + .05, .62, 1.12, b - .45, 1.2, 1.17, 'cal_tq'); [h.torno([(.03, 0), (.045, .12), (.045, .2), (.015, .26), (.015, .32)], c, a + .3 + .22 * i, .95, 1.17, n=6) for i, c in enumerate(('verde_h_tq', 'tabla_tq', 'amar_tq', 'verde_h_tq', 'rojo_tq'))]
        P2(h, rect(a, 3.95, b, 7.06), .43, 'cristal_tq'); [h.caja(a + 2.1 * t - .04, .36, 3.95, a + 2.1 * t + .04, .43, 7.06, 'carpin_tq') for t in (.02, .5, .98)]; [h.caja(a, .36, z - .04, b, .43, z + .04, 'carpin_tq', base='carpin_tq') for z in (4.0, 6.2, 7.02)]; barandal(h, [(a, .1), (b, .1)], 3.95, 1., .7, 0.)
        x0 = a - 1.72 if junto < 0 else b + .52   # el portón de duelas en diagonal, abierto contra el muro
        h.caja(x0, -.1, .06, x0 + 1.2, -.02, 3.2, 'duela_tq'); [barra(h, (x0 + max(0, d - 3.1), -.105, .1 + min(3.05, d) if junto < 0 else .1 + max(0, d - 1.2) * 0 + min(3.05, d)), (x0 + min(1.2, d), -.105, .1 + max(0., d - 1.2)), .009, 'tabla_tq', 3) for d in [.3 * i for i in range(1, 14)]]
        x = l - .95 if junto < 0 else .95; colgado(h, x, 6.15, 1., 1., 1.25, ('agave',), 0, True, 'noche_tq', c1='crema_tq'); tablero(h, x, 2.85, .8, .4, (), 'azul_tq', 'cal_tq', orla=.03); rotulo(h, x, 2.85, .62, .1, 6, -.057, 'cal_tq')
    with h.en(X0, Y): cara(X1 - X0, 2.7, -1); h.muro((5.1, -.02), (5.6, -.02), 7.55, 8.45, 'cal_tq', [dict(tipo='arco', u=.25, z=7.65, w=.34, h=.66, prof=.0, fondo='azul_tq')]) if 0 else None; P2(h, vano('arco', 5.25, 7.5, .56, .95, 8), -.03, 'cal_tq'); P2(h, vano('arco', 5.25, 7.6, .38, .75, 8), -.04, 'azul_tq'); h.figura(5.25, -.1, 7.62, .55, 'crema_tq', n=8, brazo=False, tocado='velo')
    with h.en(X1, Y, 0, 90): cara(W, 3.1, 1)
    h.barrido([(X0, Y + W), (X0, Y), (X1, Y), (X1, Y + W)], [(0, 0), (.06, .04), (.06, .2), (.16, .26), (.16, .36), (.26, .44), (.26, .58), (-.2, .6)], 'blanco_tq', False, Z); h.plano([(X0, Y + W, 7), (X0, Y, 7), (X0, Y, Z), (X0, Y + W, Z)], m); h.plano([(X1, Y + W, 0), (X0, Y + W, 0), (X0, Y + W, Z), (X1, Y + W, Z)], m); h.tapa(rect(X0, Y, X1, Y + W), Z + .3, 'losa_tq')
    # los paneles del techo y el ala baja que sigue hacia el norte
    [h.plano([(41.0 + 1.9 * i, Y + 1.2 + 2.2 * j, 10.35), (42.75 + 1.9 * i, Y + 1.2 + 2.2 * j, 10.35), (42.75 + 1.9 * i, Y + 3.1 + 2.2 * j, 11.15), (41.0 + 1.9 * i, Y + 3.1 + 2.2 * j, 11.15)], 'panel_tq') for i in range(2) for j in range(2)]
    K = [(-.02, 0), (-.02, .07), (.1, .07), (.1, .12), (.3, .12), (.3, 0)]
    with h.en(X1 - .4, Y + W, 0, 90):
        h.muro((0, 0), (7.8, 0), 0, 7.2, m, [dict(tipo='rect', u=1.9, z=4.1, w=1.3, h=2.1, prof=.3, fondo='cristal_tq', jamba='negra_tq'), dict(tipo='rect', u=5.6, z=4.1, w=1.3, h=2.1, prof=.3, fondo='cristal_tq', jamba='negra_tq'), dict(tipo='rect', u=1.9, z=.08, w=1.5, h=2.6, prof=.24, fondo='tabla_tq', hojas=2, jamba='negra_tq'), dict(tipo='rect', u=5.6, z=.08, w=1.7, h=2.6, prof=.24, fondo='cristal_tq', jamba='negra_tq')])
        for u, z, w, k in ((1.9, 4.1, 1.3, 2.1), (5.6, 4.1, 1.3, 2.1), (1.9, .0, 1.5, 2.68), (5.6, .0, 1.7, 2.68)): h.moldura([(u + w / 2, 0, z), (u + w / 2, 0, z + k), (u - w / 2, 0, z + k), (u - w / 2, 0, z)], (0, -1, 0), K, 'negra_tq'); z > 1 and (moldura(h, u - w / 2 - .34, u + w / 2 + .34, z + k + .3, .32, .28, 'negra_tq'), balcon(h, u - w / 2 - .4, u + w / 2 + .4, z, .6, .95, .18))
        h.barrido([(0, 0), (7.8, 0), (7.8, 6)], [(0, 0), (.08, .04), (.08, .2), (.18, .28), (.18, .42), (-.15, .44)], 'blanco_tq', False, 7.2); toldo(h, 4.5, 6.7, 3.2, 1.2, .5)
    h.plano([(X1 - .4, 14.5, 0), (X0, 14.5, 0), (X0, 14.5, 7.2), (X1 - .4, 14.5, 7.2)], m); h.tapa(rect(X0, Y + W, X1 - .4, 14.5), 7.3, 'azotea_tq'); h.torno([(.16, 0), (.16, 1.6), (.22, 1.65), (.22, 1.8), (.1, 2.1)], 'naranja2_tq', 44.6, 12.6, 7.3, n=10, filo=30)

def modela(h):
    with NORTE(h): casa_naranja(h); torreon(h)

def paraguas():
    """La misma cuenta que window.__paraguas: x, y, z, tamaño, rumbo, dos inclinaciones, color, hilera."""
    s = 2019; L = []; bolsa = [0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 3, 3, 3, 4, 4, 5, 5, 6, 6, 7, 8, 8, 9]
    def r(): nonlocal s; s = s * 16807 % 2147483647; return s / 2147483647
    for i in range(35):
        for j in range(6):
            x = 3809.9 + i * 1.06 + (r() - .5) * .34; u = (j + .5 + (.22 if i % 2 else -.22) + (r() - .5) * .24) / 6; y = -3355.05 - 6.95 * u; v = (-3353.6 - y) / 8.8; z = 7.3 - 1.15 * v - 2 * v * (1 - v) + (r() - .5) * .16; c = 0
            for _ in range(6):
                c = bolsa[int(r() * 24)]
                if not any(p[7] == c and hypot(p[0] - x, p[1] - y) < 1.75 for p in L): break
            L.append((x, y, z, .98 + r() * .16, r() * 6.2832, (r() - .5) * .3, (r() - .5) * .3, c, i))
    return L
PARAGUAS = [(.87, .24, .50), (.91, .52, .64), (.97, .82, .36), (.94, .60, .20), (.20, .54, .53), (.62, .79, .85), (.23, .42, .68), (.52, .36, .62), (.44, .66, .36), (.84, .28, .24)]
def suelo(s): s.tapa(rect(-400, -400, 400, 400), 0, 'andador_tq')
def vecinos(v):
    for x, y, z, e, a, b, c, k, _ in paraguas():
        def p(q): X, Y, Z = (t * e for t in q); X, Y = X * cos(a) - Y * sin(a), X * sin(a) + Y * cos(a); Y, Z = Y * cos(b) - Z * sin(b), Y * sin(b) + Z * cos(b); X, Z = X * cos(c) + Z * sin(c), Z * cos(c) - X * sin(c); return (x - CENTRO[0] + X, y - CENTRO[1] + Y, z + Z)
        for i in range(8): t, u = i * pi / 4, (i + 1) * pi / 4; A, B, C, D = (.29 * cos(t), .29 * sin(t), -.072), (.29 * cos(u), .29 * sin(u), -.072), (.5 * cos(u), .5 * sin(u), -.262), (.5 * cos(t), .5 * sin(t), -.262); v.plano([p((0, 0, 0)), p(A), p(B)], f'tela{k}_tq'); v.plano([p(A), p(D), p(C), p(B)], f'tela{k}_tq')
    v.prisma(rect(3.5, 11.4, 16.5, 60), 0, 14, 'muro_v_tq'); v.prisma(rect(-70, -20, -45, -5), 0, 6, 'muro_v_tq'); v.prisma(rect(-70, 5, -45, 20), 0, 6, 'muro_v_tq')
LUCES = []
