"""El Andador Independencia, en el centro de Tlaquepaque: las casas de los dos lados, de la calle que lo cruza a la esquina del jardín, con sus balcones, toldos, tiendas, macetas y azoteas.
Ejes del mapa desde (3802, -3358): x al oriente, y al norte. Cada casa se hace de frente, vista desde la calle: x a la derecha y -y hacia la calle (NORTE y SUR la ponen en su acera).
Las medidas salen de fotos de Commons con su cámara resuelta (Andador-indepedencia, 2019; Tlaquepaque-Jalisco-I-01 y 02, 2025), del satélite y, a ojo, de videos de 2026. Los letreros de verdad no se copian: llevan un dibujo.
Los paraguas se dibujan en web/guadalajara-3d-tlaquepaque.js; aquí solo dan sombra (`paraguas` repite su cuenta y andador_prueba.mjs las compara)."""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
import numpy as np
from kit import arco, rect, vano
CENTRO = (3802, -3358)
ESCALA = .5   # la malla se guarda al medio centímetro: los adornos van a uno o dos de su tabla
NORTE = lambda h, y=0: h.en(0, 4.4 + y)
SUR = lambda h, y=0: h.en(0, -4.4 - y, 0, 180)
_p = lambda x, y, z: (x - CENTRO[0], y - CENTRO[1], z)
VISTAS = {
    # las cámaras resueltas de las fotos; las de los videos (v…), a ojo
    'a': dict(ojo=_p(3844.06, -3359.57, 1.86), mira=_p(3844.06 - 9.89, -3359.57 + 1.44, 1.52), f=66.8, tam=(1600, 1200), giro=-3.65),
    'c': dict(ojo=_p(3850.44, -3358.12, 1.97), mira=_p(3850.44 - 9.46, -3358.12 - .29, 5.21), f=74, tam=(1600, 1200), giro=1.35),
    'v1': dict(ojo=_p(3833, -3358.6, 1.7), mira=_p(3815, -3357.2, 3.4), f=88, tam=(1600, 914)), 'v2': dict(ojo=_p(3822, -3358.4, 1.7), mira=_p(3803, -3356.6, 3.2), f=88, tam=(1600, 914)), 'v3': dict(ojo=_p(3841, -3358.4, 1.7), mira=_p(3823, -3357.2, 3.6), f=88, tam=(1600, 914)),
    'v4': dict(ojo=_p(3853, -3360.5, 1.7), mira=_p(3838, -3351.2, 4.6), f=84, tam=(1600, 914)), 'v5': dict(ojo=_p(3858, -3360, 1.8), mira=_p(3844, -3350.5, 6.2), f=84, tam=(1600, 914)), 'v6': dict(ojo=_p(3827.5, -3355.4, 1.6), mira=_p(3821.5, -3362.4, 2.9), f=92, tam=(1600, 914)),
    'n5': dict(ojo=_p(3822, -3372, 6), mira=_p(3822, -3353, 5), f=92, tam=(1800, 700)), **{k: dict(ojo=_p(x, -3354.3, 3.4), mira=_p(x, -3363, 3.9), f=104, tam=(1500, 960)) for k, x in (('s1', 3767), ('s2', 3782), ('s5', 3816), ('s6', 3835), ('s7', 3852))}, **{k: dict(ojo=_p(x, -3361.6, 3.4), mira=_p(x, -3353, 3.9), f=104, tam=(1500, 960)) for k, x in (('n1', 3766), ('n2', 3777), ('n3', 3789))},
    'w1': dict(ojo=_p(3807, -3358.8, 1.7), mira=_p(3790, -3355.2, 3.2), f=84, tam=(1600, 914)), 'w2': dict(ojo=_p(3794, -3358.2, 1.7), mira=_p(3776, -3358, 2.8), f=84, tam=(1600, 914)), 'w3': dict(ojo=_p(3782, -3358.6, 1.7), mira=_p(3766, -3354.6, 3), f=84, tam=(1600, 914)), 'w4': dict(ojo=_p(3776, -3356.6, 1.7), mira=_p(3759, -3361.2, 3.2), f=84, tam=(1600, 914)), 'e1': dict(ojo=_p(3792, -3358.6, 1.7), mira=_p(3810, -3356.4, 3.6), f=84, tam=(1600, 914)),
    'aire': dict(ojo=_p(3800, -3396, 34), mira=_p(3822, -3355, 3), f=52, tam=(1500, 950)), 'aire2': dict(ojo=_p(3806, -3318, 34), mira=_p(3822, -3362, 3), f=52, tam=(1500, 950)),
    'o55': dict(ojo=_p(3759.6, -3358, 16.3), mira=_p(3812, -3358, 3), f=66, tam=(1600, 900)), 'p55': dict(ojo=_p(3848, -3358, 16.3), mira=_p(3795, -3358, 3), f=66, tam=(1600, 900))}
CA, OR, DO, BL = (1., .72, .42), (1., .8, .5), (1., .86, .6), (.96, .97, 1.)
RELLENO = [((-.25, -.68, -.69), 2.5, (1., .985, .945))]   # el cielo claro que le da a la acera sur, que ve al norte

# ---- materiales ----
TELAS = dict(rosa='#d64f8c', rojo='#b8392f', amar='#e9be4a', turq='#2f938e', azul='#3b65a8', mora='#93588f', verde='#5c9150', naran='#e08a35', crema='#efe2c6', cafe='#8a5a36')
def materiales(mt):
    L = mt.liso
    L('naranja_tq', '#e59a42', '#dd9039', mancha=.06, sucio=.24, veta=.08, bump=.05, grano=.03); L('naranja2_tq', '#c96a31', '#bb5e2c', mancha=.09, sucio=.35, veta=.08, bump=.04, grano=.035); L('blanco_tq', '#f1ebdf', '#e7dfd1', mancha=.06, sucio=.26, veta=.08, bump=.05, grano=.03); L('cielo_tq', '#f1ebdf', '#e8e0d1', mancha=.06, sucio=.25, veta=0, bump=0, grano=.03)
    L('negra_tq', '#7c736b', '#686059', mancha=.11, sucio=.45, veta=.08, bump=.1, grano=.05); L('fierro_tq', '#2f2b29', '#272322', bump=0, sucio=.12, mancha=.1, grano=.05); L('carpin_tq', '#3d3733', '#332e2b', bump=0, sucio=.2, grano=.05); L('madera_tq', '#8a5a38', '#75492c', mancha=.25, bump=.15, sucio=.4, veta=.35); L('tabla_tq', '#7b3a26', '#692f1f', mancha=.22, bump=.15, sucio=.4, veta=.35); L('duela_tq', '#8d7566', '#7a6456', mancha=.2, bump=.15, sucio=.35, veta=.3)
    L('hueso_tq', '#f6f1e8', '#eee7db', mancha=.06, sucio=.26, veta=.08, bump=.07, grano=.03); L('pizarra_tq', '#69615c', '#5a534f', mancha=.1, sucio=.3, veta=.12, bump=.12, grano=.05); L('lila_tq', '#f0e8e1', '#e5dbd2', mancha=.06, sucio=.28, veta=.1, bump=.07, grano=.03); L('zoclo_tq', '#64564f', '#544842', mancha=.11, sucio=.4, veta=.08, bump=.1, grano=.05); L('labrada_tq', '#958b80', '#7f766c', mancha=.11, sucio=.42, veta=.08, bump=.1, grano=.05)
    L('toldo_tq', '#f0e3c8', '#e5d6b7', mancha=.1, sucio=.2, veta=.08, bump=0, grano=.03); L('ribete_tq', '#b98a56', bump=0, sucio=.1); L('petroleo_tq', '#2e7480', '#286672', mancha=.1, sucio=.2, bump=0); L('noche_tq', '#332d2b', '#2a2523', mancha=.1, sucio=.2, bump=0); L('concreto_tq', '#c4b8a6', '#ada18f', mancha=.11, sucio=.45, veta=.08, bump=.1, grano=.05); L('barro_tq', '#bd6a42', '#a95a37', mancha=.2, sucio=.35, veta=.2, bump=.05); L('cal_tq', '#f3eee4', '#e8e1d4', mancha=.08, sucio=.28)
    L('palma_tq', '#a9764a', '#8f5f3a', mancha=.25, sucio=.4, bump=0); L('palma2_tq', '#c9a273', '#b48a5c', mancha=.2, sucio=.35, bump=0); L('abanico_tq', '#e6bb72', '#d8a85c', mancha=.1, sucio=.26, veta=0, bump=0, grano=.05); L('abanico2_tq', '#f7ead0', '#eddcb8', mancha=.08, sucio=.22, veta=0, bump=0, grano=.05); L('verde_h_tq', '#79a24a', '#93b85a', mancha=.12, sucio=.32, bump=0); L('verde_o_tq', '#5a8646', '#6f9b52', mancha=.12, sucio=.32, bump=0); L('lana_tq', '#f1ebdd', '#e3dac7', mancha=.12, sucio=.3, bump=.4, grano=.2)
    L('rama_tq', '#a8927b', '#8d7863', mancha=.14, sucio=.35, veta=.2, bump=0); L('azotea_tq', '#b07864', '#9c6a57', mancha=.14, sucio=.3, bump=.05, grano=.05); L('losa_tq', '#cfc6b8', '#bdb3a3', mancha=.12, sucio=.3, grano=.05, veta=.05); L('lamina_tq', '#c9cdbf', '#b8bdad', mancha=.2, sucio=.3, veta=.1); L('panel_tq', '#2c2f32', '#26292c', mancha=.15, sucio=.1, bump=0); L('tinaco_tq', '#322d2b', '#3b3532', sucio=.2, bump=0); L('adentro_tq', '#e4d3b4', '#d6c3a1', mancha=.1, sucio=.35, bump=0, luz='#ffdca6', brillo=1.); mt.NOCHE.pop()[0].inputs['Strength'].default_value = .26; L('piso_t_tq', '#b88f70', '#a97f61', mancha=.15, sucio=.3, bump=0); L('amarilla_tq', '#e8bd3f', '#dcaf35', mancha=.1, sucio=.3, bump=0)
    L('muro_v_tq', '#d9c6a6', sucio=0, mancha=.1, bump=0); L('andador_tq', '#c4b3a4', '#b8a798', sucio=.2, mancha=.15, bump=0)
    L('crema_m_tq', '#f1e3c1', '#e8d8b3', mancha=.06, sucio=.28, veta=.08, bump=.03, grano=.025); L('trigo_tq', '#efe3c9', '#e5d7bb', mancha=.06, sucio=.28, veta=.08, bump=.03, grano=.025); L('oxido_tq', '#a24c38', '#8d3f2e', mancha=.09, sucio=.35, veta=.08, bump=.04, grano=.035); L('cantera_tq', '#b59b7b', '#9c8265', mancha=.15, sucio=.5, veta=.1, bump=.12, grano=.07); L('azul_c_tq', '#3a86d4', '#3178c4', mancha=.08, sucio=.2, veta=.1, bump=0); L('azul_p_tq', '#a8c2dd', '#98b4d2', mancha=.1, sucio=.32, veta=.1, bump=.08, grano=.05); L('marfil_tq', '#f4eddd', '#eae1cf', mancha=.06, sucio=.28, veta=.08, bump=.03, grano=.025); L('oro_tq', '#cfa455', '#b88c40', mancha=.2, sucio=.3, bump=0)
    L('vino_tq', '#a2412f', '#8f3626', mancha=.09, sucio=.32, veta=.08, bump=.04, grano=.035); L('calido_tq', '#f3e9d7', '#e9ddc8', mancha=.06, sucio=.28, veta=.08, bump=.03, grano=.025); L('parda_tq', '#7a5747', '#66473a', mancha=.15, sucio=.5, veta=.1, bump=.12, grano=.07); L('yeso_tq', '#e8dfd0', '#dbd0bf', mancha=.06, sucio=.28, veta=.08, bump=.03, grano=.025); L('postigo_tq', '#8f3f2e', '#7c3425', mancha=.2, sucio=.35, veta=.3, bump=.1); L('arena_tq', '#d2b88d', '#c4a97e', mancha=.12, sucio=.22, bump=0); L('gris_t_tq', '#9a9189', '#8c837b', mancha=.1, sucio=.2, bump=0); L('bronce_tq', '#7a5a3a', '#5f452c', mancha=.35, sucio=.4, bump=0); L('marino_tq', '#24427f', '#1f3a70', mancha=.1, sucio=.2, bump=0); L('pulpo_tq', '#7d2740', '#a03a44', mancha=.35, sucio=.3, bump=0); L('lienzo_tq', '#7fa3b2', '#7197a6', mancha=.1, sucio=.2, bump=0)
    L('arena_p_tq', '#cdb48f', '#bda37d', mancha=.15, sucio=.4, veta=.1, bump=.12, grano=.07); L('tabla_c_tq', '#8a4e2c', '#784224', mancha=.22, bump=.15, sucio=.35, veta=.35)
    mt.piedra('laja_tq', '#c4a67e', '#b0926b', '#8a7253', .34, .62, .025, .3, .25, .45, .16, .3); mt.piedra('ladrillo_tq', '#bb6a4c', '#a4573c', '#dcc7a8', .21, .085, .014, .25, .2, .35, .16, .25)
    for k, c in TELAS.items(): L(f'{k}_tq', c, mancha=.1, sucio=.25, veta=0, bump=0, grano=.06)
    mt.vidrio('cristal_tq', '#3a3e41', '#ffc074', .62); mt.vidrio('cristal0_tq', '#3a3e41', '#ffc074', .05); mt.vidrio('oscuro_tq', '#2a2523', '#ffb45a', .16); mt.vidrio('aparador_tq', '#6b7a80', '#ffe0b0', .3); mt.vidrio('foco_tq', '#f2ead6', '#ffd08a', 5.); mt.vidrio('caratula_tq', '#eef2f2', '#e8f2ff', .9)
    mt.piedra('teja_tq', '#c0714c', '#aa5d3c', '#7d4330', .42, .24, .035, .3, .2, .4, .2, .3, mota='#d08a62', cuanta=.12)
    for k, c, d in (('ficus_o', '#54743a', '#48652f'), ('hoja', '#7d9f49', '#93b257'), ('bugam', '#cf4f88', '#dd6d9f'), ('bugam_c', '#e889b2', '#f0a5c4')): L(f'{k}_tq', c, d, mancha=.12, sucio=.3, veta=0, bump=0, grano=.1)
    # el color de un paraguas pasa al muro: parte de la luz lo atraviesa teñida
    for i, c in enumerate(PARAGUAS):
        r = mt.Red(f'tela{i}_tq'); q = tuple(v ** 2.2 for v in c) + (1.,); a = r.n('BsdfDiffuse', {'Color': q}); b = r.n('BsdfTransparent', {'Color': tuple(min(1., v * 1.15 + .05) for v in q[:3]) + (1.,)}); r.t.links.new(r.n('MixShader', {0: .42, 1: a.outputs[0], 2: b.outputs[0]}).outputs[0], r.n('OutputMaterial').inputs[0])

# ---- piezas sueltas ----
def suave(P, k=3):   # curva por los puntos (Catmull-Rom)
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; f = lambda a, b, c, d, t: .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); return [tuple(f(*Q[i:i + 4], j / k)) for i in range(len(P) - 1) for j in range(k)] + [tuple(P[-1])]
def fina(k):   # a qué densidad de textura se hornea una pieza: la hojarasca, los interiores y los toldos piden poca
    def g(f):
        def q(h, *a, **b):
            with h.fino(k): return f(h, *a, **b)
        return q
    return g
def luz(h, x, y, z, a=(0, 0, -1), c=OR, w=300, g=150):
    """Una lámpara de noche en el marco de la pieza: dónde está, hacia dónde mira, color, fuerza y apertura."""
    T = h.T; p = lambda u, v, q: (T[4] + T[0] * u + T[1] * v, T[5] + T[2] * u + T[3] * v, T[6] + T[7] * q); LUCES.append((p(x, y, z), p(x + a[0], y + a[1], z + a[2]), c, w, g))
def copia(h, clave, hace, x=0, y=0, z=0, g=0, e=1.):
    """La primera vez hace la pieza; las demás la copian en su lugar, girada, con la misma textura y la misma luz."""
    M = h.__dict__.setdefault('moldes', {})
    with h.en(x, y, z, g, e):
        T = h.T; clave = clave, round(h.den, 3), getattr(h, 'lado', ''); N = h.__dict__.setdefault('matas', [])
        if clave not in M: v, f, m = len(h.P), len(h.F), len(N); hace(); M[clave] = v, len(h.P), f, len(h.F), T, m, len(N); return
        v, w, f, k, S, m, o = M[clave]; r = T[7] / S[7]; D = S[0] * S[3] - S[1] * S[2]; a, b, c, d = (T[0] * S[3] - T[1] * S[2]) / D, (T[1] * S[0] - T[0] * S[1]) / D, (T[2] * S[3] - T[3] * S[2]) / D, (T[3] * S[0] - T[2] * S[1]) / D; n = len(h.P) - v
        h.P += [(T[4] + a * (p[0] - S[4]) + b * (p[1] - S[5]), T[5] + c * (p[0] - S[4]) + d * (p[1] - S[5]), T[6] + r * (p[2] - S[6])) for p in h.P[v:w]]; h.N += [((a * q[0] + b * q[1]) / r, (c * q[0] + d * q[1]) / r, q[2]) for q in h.N[v:w]]
        for L in (h.C, h.M, h.K): L += L[v:w]
        h.F += [tuple(i + n for i in q) for q in h.F[f:k]]; h.FM += h.FM[f:k]; h.FR += [True] * (k - f)
        N += [(T[4] + a * (q[0] - S[4]) + b * (q[1] - S[5]), T[5] + c * (q[0] - S[4]) + d * (q[1] - S[5]), T[6] + r * (q[2] - S[6]), q[3] * r, q[4] * r, q[5] * r, (a * q[6] + b * q[7]) / r, (c * q[6] + d * q[7]) / r) for q in N[m:o]]
def igual(h, M, clave, hace):
    """La pieza toma la textura de la primera de su clave: otra forma, el mismo papel. Las dos llevan los mismos vértices."""
    v, f, k = len(h.P), len(h.F), len(h.cartas); hace()
    if clave in M: b = M[clave]; n = len(h.P) - v; h.K[v:] = h.K[b:b + n]; h.C[v:] = h.C[b:b + n]; del h.cartas[k:]; h.FR[f:] = [True] * (len(h.F) - f)
    else: M[clave] = v
def viga(h, x0, x1, y0, y1, z0, z1, mat, atras=True): h.malla([[(x0, y, z), (x1, y, z)] for y, z in [(y1, z0), (y0, z0), (y0, z1), (y1, z1)] + [(y1, z0)] * atras], mat, suave=False)   # tabla o travesaño, de una sola pieza de papel
def P2(h, c, y, mat): h.plano([(x, y, z) for x, z in c], mat)   # figura plana de frente, contra el reloj
def vuelta(x0, x1, y=0, d=.05): return [(x0, y + d), (x0, y), (x1, y), (x1, y + d)]   # el camino de una moldura que remata en los dos lados
def redondo(x, z, r, n=20, a0=0): return [(x + r * cos(a0 + 2 * pi * i / n), z + r * sin(a0 + 2 * pi * i / n)) for i in range(n)]
def barra(h, a, b, r=.012, mat='fierro_tq', n=4): h.tubo([a, b], r, mat, n, False)
def moldura(h, x0, x1, z, alto, vuelo, mat, y=0, pasos=3):   # guardapolvo o cornisa: escalones que salen cada vez más
    p = [(0, 0)]
    for i in range(pasos): e = vuelo * (i + 1) / pasos; p += [(e, alto * (i + .15) / pasos), (e, alto * (i + 1) / pasos)]
    h.barrido(vuelta(x0, x1, y), p + [(0, alto + .02)], mat, False, z)
_C = [(.02, .02), (.2, .05), (.38, .17), (.43, .33), (.3, .46), (.14, .4), (.13, .28), (.24, .25), (.27, .33)]
def rizo(h, w, H, panza=0., r=.011, mat='fierro_tq', fino=1):
    """Un paño de herrería: un corazón de roleos que sale de abajo y otro, volteado, de arriba. panza: cuánto se bota hacia la calle."""
    y = lambda v: -panza * sin(pi * min(1., v * 1.2)) ** 1.3 if panza else 0.; K = _C if fino else _C[::2]
    for q in (-1, 1): [h.tubo([(q * u * w, y(v), .07 + v * (H - .1)) for u, v in P], r * 1.15, mat, 3, False) for P in (K, [(u, 1 - v) for u, v in K])]
@fina(0.7)
def barandal(h, C, z, H=1., paso=.8, panza=0., tipo='rizo', r=.011, mat='fierro_tq', fino=1):
    """Por un camino (x, y) con el afuera a la derecha: pasamanos, solera, postes y paños de roleos o de barrotes."""
    for d, e in ((.06, .014), (H, .024)): h.barrido(C, [(-e, d - e), (e, d - e), (e, d + e), (-e, d + e), (-e, d - e)], mat, False, z, tapas=False)
    for a, b in zip(C, C[1:]):
        l = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(l / paso)); w = l / n
        with h.en(a[0], a[1], z, degrees(atan2(b[1] - a[1], b[0] - a[0]))):
            h.repite(lambda: h.caja(-.017, -.017, 0, .017, .017, H + .05, mat), [(w * i, 0, 0) for i in range(n + 1)])
            if tipo == 'rizo': h.repite(lambda: rizo(h, w, H, panza, r, mat, fino), [(w * (i + .5), 0, 0) for i in range(n)])
            else: m = max(2, round(l / .115)); h.repite(lambda: h.tubo([(0, 0, .06), (0, 0, H)], .011, mat, 3, False), [(l * i / m, 0, 0) for i in range(1, m)]); h.repite(lambda: h.torno([(.011, H * .46), (.028, H * .5), (.011, H * .54)], mat, n=4), [(l * i / m, 0, 0) for i in range(1, m, 2)])
def balcon(h, x0, x1, z, v, H=1., g=.2, losa='negra_tq', bajo='cielo_tq', y=0, mens=(), **k):
    """Losa moldurada con su barandal; z es el piso. mens: dónde van las vigas que la cargan."""
    h.barrido([(x0, y), (x0, y - v), (x1, y - v), (x1, y)], [(-.09, 0), (-.07, g * .3), (-.02, g * .42), (-.02, g * .55), (0, g * .62), (0, g)], losa, False, z - g, tapas=False); h.tapa(rect(x0, y - v, x1, y), z, losa); h.tapa(rect(x0 + .09, y - v + .09, x1 - .09, y), z - g, bajo, abajo=True)
    for x in mens: h.caja(x - .09, y - v * .86, z - g - .16, x + .09, y, z - g, 'naranja2_tq', base='naranja2_tq')
    barandal(h, [(x0 + .05, y), (x0 + .05, y - v + .05), (x1 - .05, y - v + .05), (x1 - .05, y)], z, H, **k)
@fina(0.62)
def hoja(h, x, y, z, w, H, g=0, nx=2, nz=3, mat='carpin_tq', vid='cristal0_tq', e=.055):
    """Una hoja de ventana con sus vidrios, abierta g grados; el gozne en x."""
    def hace():
        a, b = (w - e) / nx, (H - e) / nz; q = [rect(e + a * i, e + b * j, a * (i + 1), b * (j + 1))[::1] for i in range(nx) for j in range(nz)]; h.losa(rect(0, 0, w, H), -.02, .02, mat, huecos=q); h.plano([(e, 0, e), (w - e, 0, e), (w - e, 0, H - e), (e, 0, H - e)], vid)
    copia(h, ('hoja', round(w, 2), round(H, 2), nx, nz, mat, vid, g > 0), hace, x, y, z, g)
def puas(h, x0, x1, z, y=0): n = int((x1 - x0) / .17); h.repite(lambda: h.tubo([(0, 0, 0), (0, -.03, .17)], [.008, .002], 'fierro_tq', 3, False), [(x0 + (x1 - x0) * i / n, y, z) for i in range(n + 1)])
@fina(0.7)
def reja(h, x0, x1, z0, z1, y=0, paso=.12, mat='fierro_tq', trav=(.06, .5, .94), r=.012): n = max(1, round((x1 - x0) / paso)); h.repite(lambda: h.tubo([(0, 0, z0), (0, 0, z1)], r * 1.1, mat, 3, False), [(x0 + (x1 - x0) * i / n, y, 0) for i in range(n + 1)]); [viga(h, x0, x1, y - .012, y + .012, z0 + (z1 - z0) * t - .015, z0 + (z1 - z0) * t + .015, mat) for t in trav]
@fina(0.6)
def toldo(h, x0, x1, z, v, cae, mat='toldo_tq', y=0, falda=.26, onda=.26, orla='ribete_tq', lados=True, brazos=True, rayas=None):
    """Toldo con la falda en ondas. rayas: el otro color, a franjas."""
    zb = z - cae; n = max(3, round((x1 - x0) / onda)); w = (x1 - x0) / n
    def tira(a, b, m): h.plano([(a, y - v, zb), (b, y - v, zb), (b, y, z), (a, y, z)], m); h.den *= .5; h.plano([(a, y, z - .025), (b, y, z - .025), (b, y - v, zb - .025), (a, y - v, zb - .025)], m); h.den *= 2
    def ondas(a, k, m):   # k ondas desde a
        c = [(a + w * (i + j / 4), zb - falda * .62 - falda * .38 * sin(pi * j / 4)) for i in range(k) for j in range(5 if i == k - 1 else 4)]; c = c + [(a + w * k, zb + .004), (a, zb + .004)]; h.plano([(x, y - v - .012, q) for x, q in c], m); h.plano([(x, y - v + .004, q) for x, q in c[::-1]], m)
    if rayas: [(tira(x0 + w * i, x0 + w * (i + 1), (mat, rayas)[i % 2]), ondas(x0 + w * i, 1, (mat, rayas)[i % 2])) for i in range(n)]
    else: tira(x0, x1, mat); ondas(x0, n, mat)
    if orla: h.tubo([(x0 + w * (i + j / 4), y - v - .016, zb - falda * .62 - falda * .38 * sin(pi * j / 4)) for i in range(n) for j in range(4)] + [(x1, y - v - .016, zb - falda * .62)], .011, orla, 3, False)
    if lados: [h.plano(c if s else c[::-1], mat) for s, x in ((0, x0), (1, x1)) for c in ([(x, y - v, zb), (x, y, zb + cae * .08), (x, y, z)],)]
    if brazos: [barra(h, (x, y, zb - .02), (x, y - v + .03, zb - .02), .012) for x in (x0 + .04, x1 - .04)]
@fina(0.6)
def sombrilla(h, x, y, z, r, H, mat='toldo_tq', n=8, falda=.16, g=0, palo='madera_tq'):
    c = lambda q, zz: [(q * cos(2 * pi * i / n), q * sin(2 * pi * i / n), zz) for i in range(n + 1)]; k = H - r * .34
    with h.en(x, y, z, g):
        h.malla([c(r, k - falda), c(r, k), c(.03, H)], mat, cerrada=True, suave=False); h.malla([c(.03, H - .03), c(r - .02, k - .02), c(r - .02, k - falda)], mat, cerrada=True, suave=False); barra(h, (0, 0, 0), (0, 0, H + .06), .024, palo, 6)
        for i in range(n): a = 2 * pi * i / n; barra(h, (r * .97 * cos(a), r * .97 * sin(a), k - .035), (.03 * cos(a), .03 * sin(a), H - .06), .011, palo, 3)
        h.torno([(.26, 0), (.26, .06), (.05, .1)], 'fierro_tq', n=10)
CLARA = dict(bugam_tq='bugam_c_tq', rojo_tq='rosa_tq', amar_tq='crema_tq', naran_tq='amar_tq', crema_tq='hueso_tq')   # el segundo tono de cada flor
def petalos(h, o, W, n, abre, l, a, mat, g=0.):
    """Una corona de n pétalos doblados alrededor del eje W: cuánto se abren, su largo y su ancho."""
    o, W = np.array(o, float), np.array(W, float); W /= np.linalg.norm(W); E = np.cross((0, 0, 1.) if abs(W[2]) < .9 else (0, 1., 0), W); E /= np.linalg.norm(E); K = np.cross(W, E)
    for j in range(n): b = 2 * pi * j / n + g; u, v = E * cos(b) + K * sin(b), K * cos(b) - E * sin(b); d, m = W * cos(abre) + u * sin(abre), W * sin(abre) - u * cos(abre); p = o + d * l * .56 + m * l * .17; h.malla([[o, p - v * a * l], [p + v * a * l, o + d * l]], mat)
def _bugam(h, mat, W):   # siete flores de tres brácteas
    E = np.array((1., 0, 0)); K = np.cross(W, E)
    for i in range(7): a = 1.047 * i; q = .85 if i < 6 else 0.; w = W * cos(q) + (E * cos(a) + K * sin(a)) * sin(q); petalos(h, w * .062, w, 3, 1.02, .046, .4, (mat, CLARA[mat])[i % 3 == 1], 1.3 * i)
def _cempa(h, mat, W): [petalos(h, (0, 0, 0), W, n, q, l, .3, m, q) for n, q, l, m in ((9, 1.4, .098, mat), (8, .95, .086, mat), (5, .4, .062, CLARA[mat]))]   # tres coronas
def _rosa(h, mat, W): [petalos(h, (0, 0, 0), W, n, q, l, .42, m, q) for n, q, l, m in ((6, 1.25, .075, mat), (4, .6, .055, CLARA[mat]))]
def brota(h, cual, mat, p, w, e=1.):
    """Una flor en p viendo hacia w. Las que ven al mismo rumbo comparten el papel y la luz."""
    k = min(2, int(max(0., degrees(atan2(w[2], hypot(w[0], w[1])))) / 28 + .5)); g = degrees(atan2(w[0], -w[1])); copia(h, (cual.__name__, mat, k, round(g / 60) % 6), lambda: cual(h, mat, np.array((0., -cos(.52 * k), sin(.52 * k)))), *p, g, e)
def flores(h, x, y, z, rx, ry, rz, mat, sem, abajo=-.5):
    """Ramos de papel sobre una mata, por donde da a la calle: uno por cada seis centésimas de metro cuadrado."""
    az = np.random.default_rng(sem); q = 1.6; n = max(4, int(2 * pi * (((rx * ry) ** q + (rx * rz) ** q + (ry * rz) ** q) / 3) ** (1 / q) / .062))
    for i in range(n): u = 1 - (1 - abajo) * (i + .3 + .5 * az.random()) / n; t = 2.39996 * i + az.random(); k = sqrt(max(0, 1 - u * u)); d = np.array((k * cos(t), -abs(k * sin(t)), u)); w = d / (rx, ry, rz); w /= np.linalg.norm(w); brota(h, _bugam, mat, (x + rx * d[0] * 1.03, y + ry * d[1] * 1.08, z + rz * d[2] * 1.03), w, .8 + .5 * az.random())
def racimos(h, x, y, z, rx, ry, rz, mat='hoja_tq', sem=1, abajo=-.5, hojas=True):
    """Una mata. Aquí van su bulto oscuro de adentro, que es lo que se ve de lejos, y sus flores de papel; las hojas las pone la página, con las de sus árboles, según la nota que queda en h.matas (matas.py). hojas=False: puras flores, sobre otra mata."""
    T = h.T; k = T[7]
    if hojas:
        with h.fino(.34): h.bulto(x, y, z, rx * .74, ry * .74, rz * .74, 'ficus_o_tq', *((6, 3) if rx * ry * rz < .027 else (9, 5)))
        h.__dict__.setdefault('matas', []).append((T[4] + T[0] * x + T[1] * y, T[5] + T[2] * x + T[3] * y, T[6] + k * z, rx * k, ry * k, rz * k, T[0] / k, T[2] / k))
    if mat in CLARA: flores(h, x, y, z, rx, ry, rz, mat, sem, abajo)
@fina(0.5)
def penca(h, x, y, z, L, n, an, mat='verde_h_tq', sem=1, sube=.9, cae=.5):
    """Plantas de hojas largas: yuca, helecho, palmita."""
    az = np.random.default_rng(sem); R = {}
    for i in range(n):
        a = 2.4 * i + az.random() * .5; l = L * (.7 + .4 * az.random()); s = sube * (.55 + .6 * az.random()); c, q = cos(a), sin(a); F = []
        for t, w in ((0, .5), (.35, 1.), (.7, .75), (1., .06)): d = l * t * .8 * (1.05 - s * .5); F.append([(x + c * d - q * an * w * k, y + q * d + c * an * w * k, z + l * (s * t - cae * t * t)) for k in (-.5, .5)])
        igual(h, R, int((a % 6.2832) / 1.5708), lambda: h.malla(F, mat))
def maceta(h, x, y, z=0, r=.2, alto=.34, mat='barro_tq', planta='yuca', sem=1): copia(h, ('maceta', mat, planta, sem % 2), lambda: _maceta(h, 0, 0, 0, .22, .38 + .05 * (sem % 2), mat, planta, sem % 2 + 5), x, y, z, (sem * 37 % 5 - 2) * 13, r / .22)
def _maceta(h, x, y, z, r, alto, mat, planta, sem):
    h.torno([(r * .68, 0), (r * .92, alto * .8), (r * 1.06, alto * .82), (r * 1.06, alto), (r * .86, alto), (r * .84, alto * .9)], mat, x, y, z, n=8, filo=30); q = z + alto * .92
    if planta == 'yuca': penca(h, x, y, q, r * 3.4, 15, r * .3, sem=sem, sube=1.05, cae=.3)
    elif planta == 'helecho': penca(h, x, y, q, r * 3., 16, r * .42, 'verde_o_tq', sem, .75, .85)
    elif planta == 'flor': racimos(h, x, y, q + r * .5, r * 1.3, r * 1.3, r, 'hoja_tq', sem, -.2); racimos(h, x, y, q + r * .75, r * 1.25, r * 1.25, r, 'bugam_tq', sem + 3, .1, False)
    elif planta == 'mata': racimos(h, x, y, q + r * .8, r * 1.5, r * 1.5, r * 1.5, 'hoja_tq', sem, -.3)
def arriate(h, x, y, l=1.45, g=0, alto=.6, ancho=.62, arbol=2.9, sem=1): copia(h, ('arriate', sem % 3, l < 1.35), lambda: _arriate(h, 0, 0, 1.45 if l >= 1.35 else 1.2, 0, .6, .62, (2.65, 2.95, 2.8)[sem % 3], sem % 3 + 300), x, y, 0, g)
def _arriate(h, x, y, l, g, alto, ancho, arbol, sem):
    """Jardinera de concreto con un ficus podado en bola y helechos al pie."""
    with h.en(x, y, 0, g):
        l /= 2; a = ancho / 2; h.prisma(rect(-l, -a, l, a), 0, alto, 'concreto_tq', tapa=False); h.prisma(rect(-l + .08, -a + .08, l - .08, a - .08)[::-1], alto - .07, alto, 'concreto_tq', tapa=False); h.tapa(rect(-l, -a, l, a), alto, 'concreto_tq', [rect(-l + .08, -a + .08, l - .08, a - .08)]); h.tapa(rect(-l + .08, -a + .08, l - .08, a - .08), alto - .07, 'tierra')
        if arbol: r = arbol * .27; h.tubo(suave([(.05, 0, alto - .08), (.1, .02, alto + .5), (0, -.03, arbol - r * 1.6), (.03, 0, arbol - r)], 2), [.045, .042, .04, .036, .034, .03, .03], 'tronco', 6, False); racimos(h, 0, 0, arbol - r, r, r, r * .92, abajo=-.85)
        for i, q in enumerate((-.62, .55)): penca(h, l * q, .02, alto - .06, .5, 11, .07, ('verde_o_tq', 'verde_h_tq')[i], sem + i, .8, .7)

# ---- letreros: tablas con un dibujo en lugar del nombre ----
@fina(0.5)
def dibujo(h, cual, x, z, e, y, c1='rojo_tq', c2='amar_tq', c3='verde_h_tq'):
    q = lambda P, m, d=0: P2(h, [(x + e * u, z + e * v) for u, v in P], y - d, m); per = lambda P: P + [(-u, v) for u, v in P[::-1]]   # contorno simétrico: la mitad derecha, de abajo a arriba
    if cual == 'sol': [q([(.30 * cos(t - .2), .30 * sin(t - .2)), (.5 * cos(t), .5 * sin(t)), (.30 * cos(t + .2), .30 * sin(t + .2))], c1) for t in (2 * pi * i / 10 for i in range(10))]; q(redondo(0, 0, .29, 16), c2, .012)
    elif cual == 'jarro': q(per([(.14, -.45), (.33, -.2), (.34, .05), (.2, .24), (.17, .36), (.24, .46)]), c1); q(per([(.32, -.12), (.33, .0)]), c2, .012); [q([(-.31, .1), (-.46, .2), (-.42, .38), (-.18, .34), (-.2, .28), (-.36, .3), (-.38, .2), (-.27, .14)], c1)]
    elif cual == 'flor': [q([(.12 * cos(t - .55), .12 * sin(t - .55)), (.4 * cos(t - .28), .4 * sin(t - .28)), (.47 * cos(t), .47 * sin(t)), (.4 * cos(t + .28), .4 * sin(t + .28)), (.12 * cos(t + .55), .12 * sin(t + .55))], c1) for t in (2 * pi * i / 6 + .5 for i in range(6))]; q(redondo(0, 0, .15, 12), c2, .012)
    elif cual == 'agave': [q([(u * .06 - .045 * cos(t), -.4), (u * .06 + .045 * cos(t), -.4), (.62 * sin(t) + .05 * cos(t), -.4 + .5 * cos(t)), (.95 * sin(t) * .62, -.4 + .9 * cos(t) * .95), (.62 * sin(t) - .05 * cos(t), -.4 + .5 * cos(t))], c1, .006 * i) for i, (t, u) in enumerate((radians(g), g / 30) for g in (-66, 66, -40, 40, -17, 17, 0))]
    elif cual == 'ave': q([(-.5, .05), (-.3, -.06), (.0, -.2), (.22, -.16), (.36, .06), (.5, .12), (.37, .18), (.27, .26), (.14, .2), (.08, .06), (-.06, .1), (-.16, .42), (-.24, .12)], c1); q(redondo(.27, .16, .028, 6), c2, .012)
    elif cual == 'corazon': q(per([(0, -.42), (.38, -.02), (.44, .2), (.32, .36), (.14, .36), (0, .22)])[:-1], c1); q(per([(0, -.2), (.18, .02), (.16, .16), (0, .08)])[:-1], c2, .012)
    elif cual == 'paletas': [(q([(u - .1, -.2), (u + .1, -.2), (u + .1, .28), (u + .06, .38), (u - .06, .38), (u - .1, .28)], m), q([(u - .025, -.42), (u + .025, -.42), (u + .025, -.2), (u - .025, -.2)], c2)) for u, m in ((-.3, c1), (0, c3), (.3, 'rosa_tq'))]
def tablero(h, x, z, w, a, cuales, fondo='cal_tq', marco='azul_tq', y=0, sal=.05, colores=('rojo_tq', 'amar_tq', 'verde_h_tq'), orla=.05):
    h.losa(rect(x - w / 2, z - a / 2, x + w / 2, z + a / 2), y - sal, y, marco, atras=False); P2(h, rect(x - w / 2 + orla, z - a / 2 + orla, x + w / 2 - orla, z + a / 2 - orla), y - sal - .012, fondo); n = len(cuales); [dibujo(h, k, x + (i - (n - 1) / 2) * w / n * .92, z, min(a - 2 * orla, w / n) * .78, y - sal - .024, *colores) for i, k in enumerate(cuales)]
def rotulo(h, x, z, w, a, k=5, y=0, mat='tabla_tq', sem=1):   # un renglón de adornos donde irían las letras
    az = np.random.default_rng(sem)
    for i in range(k): u = x + (i - (k - 1) / 2) * w / k; e = w / k * .36; P2(h, [(u - e, z), (u, z - a / 2), (u + e, z), (u, z + a / 2)] if i % 2 else redondo(u, z, min(e, a / 2) * .8, 10), y - .012, mat)
def arbotante(h, x, z, v, y=0, r=.014, mat='fierro_tq'):   # la ménsula de roleos que carga un letrero: sale v hacia la calle
    barra(h, (x, y, z), (x, y - v, z), r); [h.tubo([(x, y - a, z - b) for a, b in suave(c, 2)], r * .9, mat, 3, False) for c in ([(.02, v * .52), (v * .16, v * .42), (v * .3, v * .24), (v * .26, v * .1), (v * .15, v * .12), (v * .16, v * .22), (v * .24, v * .2)], [(v * .34, .02), (v * .5, v * .2), (v * .66, v * .16), (v * .64, v * .06), (v * .56, v * .08)], [(v * .72, .02), (v * .84, v * .13), (v * .94, v * .08), (v * .9, .03)])]
def colgado(h, x, z, w, a, v, cuales, y=0, redonda=False, fondo='tabla_tq', **k):   # letrero que cuelga de su arbotante, atravesado a la calle
    arbotante(h, x, z + a / 2 + .12, v, y)
    with h.en(x, y - v * .55, 0, 90):
        for s in (-1, 1): barra(h, (s * w * .36, 0, z + a / 2 - (.12 if redonda else 0)), (s * w * .36, 0, z + a / 2 + .12), .006)
        for g in (0, 180):
            with h.en(0, 0, 0, g):
                if redonda: h.disco(0, -.03, z, a / 2, fondo, 20); h.tubo([(a / 2 * cos(2 * pi * i / 18), -.02, z + a / 2 * sin(2 * pi * i / 18)) for i in range(19)], .02, 'fierro_tq', 4, False); [dibujo(h, c, 0, z, a * .62, -.045, **k) for c in cuales]
                else: h.losa(rect(-w / 2, z - a / 2, w / 2, z + a / 2), -.025, 0, fondo, atras=False); n = len(cuales); [dibujo(h, c, (i - (n - 1) / 2) * w / n * .9, z, min(a, w / n) * .74, -.038, **k) for i, c in enumerate(cuales)]
def linterna(h, x, y, z, e=1., brazo=0.): luz(h, x, y - .16 * e, z - .06, (0, .35, -1), CA, 26 * e * e, 165); copia(h, ('linterna', round(brazo / e, 2)), lambda: _linterna(h, 0, 0, 0, 1., brazo / e), x, y, z, 0, e)
def _linterna(h, x, y, z, e, brazo):   # farolito de cuatro caras; brazo: a qué distancia del muro cuelga
    if brazo: h.tubo([(x, y + brazo, z + .42 * e), (x, y + brazo * .5, z + .52 * e), (x, y, z + .4 * e)], .012, 'fierro_tq', 4, False)
    h.torno([(.055 * e, 0), (.1 * e, .28 * e)], 'foco_tq', x, y, z, n=4, suave=False, g=45); h.torno([(.03 * e, -.05 * e), (.065 * e, -.005 * e), (.06 * e, .0)], 'fierro_tq', x, y, z, n=4, suave=False, g=45); h.torno([(.135 * e, .28 * e), (.12 * e, .31 * e), (.03 * e, .4 * e), (.012 * e, .46 * e)], 'fierro_tq', x, y, z, n=4, suave=False, g=45)
    for i in range(4): a = radians(45 + 90 * i); barra(h, (x + .058 * e * cos(a) * 1.42 * .72, y + .058 * e * sin(a) * 1.42 * .72, z), (x + .104 * e * cos(a) * 1.42 * .72, y + .104 * e * sin(a) * 1.42 * .72, z + .28 * e), .008 * e)
def poste(h, x, y, alto=4.1):   # el farol de la calle, de fuste acanalado
    luz(h, x, y - .3, alto - .2, (0, -.25, -1), OR, 420, 170); h.torno([(.2, 0), (.2, .12), (.13, .2), (.13, .62), (.155, .66), (.155, .74), (.075, .86), (.062, alto - .5), (.085, alto - .47), (.085, alto - .42), (.04, alto - .36), (.05, alto - .12)], 'fierro_tq', x, y, n=10, filo=30); linterna(h, x, y, alto - .1, 1.9)

# ---- lo que hay en las tiendas ----
@fina(0.5)
def cuarto(h, x0, x1, y0, y1, z0, z1, muro='adentro_tq', piso='piso_t_tq', techo='cielo_tq', abierto=''):
    with h.fino(.45):
        h.plano([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], muro); abierto == 'I' or h.plano([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], muro); abierto == 'D' or h.plano([(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)], muro); h.tapa(rect(x0, y0, x1, y1), z0, piso); h.tapa(rect(x0, y0, x1, y1), z1, techo, abajo=True)
def blusa(h, a, b, vuelo=1.):   # un huipil en su gancho, con el bordado del pecho y la orilla
    c = [(-.2 * vuelo, -.62), (.2 * vuelo, -.62), (.16, -.2), (.3, -.27), (.34, -.12), (.12, .02), (.05, -.03), (-.05, -.03), (-.12, .02), (-.34, -.12), (-.3, -.27), (-.16, -.2)]; h.plano([(x, 0, z) for x, z in c], a); h.plano([(x, .03, z) for x, z in c[::-1]], a); P2(h, [(-.12, -.24), (.12, -.24), (.13, -.06), (.05, -.07), (-.05, -.07), (-.13, -.06)], -.014, b); P2(h, [(-.195 * vuelo, -.57), (.195 * vuelo, -.57), (.19 * vuelo, -.5), (-.19 * vuelo, -.5)], -.014, b); barra(h, (0, .015, -.02), (0, .015, .12), .006)
def rebozo(h, a, b, w=.42, l=1.1): [P2(h, rect(-w / 2, -l + l * i / 7, w / 2, -l + l * (i + 1) / 7), 0, (a, b)[i % 2]) for i in range(7)]; h.plano([(w / 2, .02, -l), (-w / 2, .02, -l), (-w / 2, .02, 0), (w / 2, .02, 0)], a)
def sombrero(h, mat='palma2_tq', cinta='rojo_tq'): h.torno([(.24, .05), (.1, .01), (.09, .13), (0, .15)], mat, n=8, filo=80); h.torno([(.101, .02), (.098, .05)], cinta, n=8)
def jarro(h, mat, b='crema_tq', e=1.): h.torno([(.05 * e, 0), (.1 * e, .11 * e), (.055 * e, .22 * e), (.07 * e, .27 * e)], mat, n=6, filo=80); h.torno([(.1 * e, .095 * e), (.1 * e, .135 * e)], b, n=6)
@fina(0.7)
def repisa(h, x0, x1, y, z, f=.3, mat='madera_tq'): viga(h, x0, x1, y - f, y, z - .03, z, mat, False)
_T = ['rosa_tq', 'turq_tq', 'amar_tq', 'azul_tq', 'rojo_tq', 'mora_tq', 'verde_tq', 'naran_tq', 'crema_tq']
_PAR = dict(zip(_T, ['amar_tq', 'crema_tq', 'rojo_tq', 'crema_tq', 'amar_tq', 'turq_tq', 'rosa_tq', 'azul_tq', 'rojo_tq']))
def fila(h, hace, x0, x1, y, z, paso, sem, k=3):   # una hilera de cosas de k colores, salteadas; cada cosa, con su color, se hornea una vez por acera y por pared
    n = max(1, int((x1 - x0) / paso)); az = np.random.default_rng(sem); q = [_T[i] for i in az.permutation(len(_T))[:k]]
    for i in range(n): a = q[i % k]; copia(h, (hace.__code__, a, abs(h.T[0]) > abs(h.T[1])), lambda: hace(a, _PAR[a]), x0 + (x1 - x0) * (i + .5) / n, y, z)
@fina(0.72)
def surtido(h, l, tipo, sem, z):
    """La mercancía de una pared de l metros, con el muro en y = 0."""
    R = lambda Q, hace, paso, k=3, d=.17, f=.3, m=0.: [(repisa(h, .05, l - .05, 0, z + q, f), fila(h, hace, .1 + m, l - .1 - m, -d, z + q, paso, sem + int(q * 9), k)) for q in Q]
    if tipo == 'ropa': [fila(h, lambda a, b: blusa(h, a, b), .1, l - .1, -.08 - .12 * i, z + q, .56, sem + i) for i, q in enumerate((1.3, 2.35))]
    elif tipo == 'sombreros': R((.75, 1.3, 1.85, 2.4), lambda a, b: sombrero(h, 'palma2_tq' if a in ('amar_tq', 'crema_tq', 'naran_tq') else 'crema_tq', b), .54, d=.24)
    elif tipo in ('barro', 'platos'): R((.55, 1.05, 1.55, 2.05), lambda a, b: jarro(h, a, b, 1.25), .36); [fila(h, lambda a, b: (h.disco(0, 0, 0, .17, a, 10), h.disco(0, -.012, 0, .1, b, 8)), .1, l - .1, -.02, z + q, .42, sem + int(q)) for q in ((2.45, 2.88) if tipo == 'platos' else (2.55,))]
    elif tipo == 'paletas': tablero(h, l / 2, z + 1.75, min(l * .86, 2.6), 1.1, ('paletas', 'paletas', 'paletas'), 'cal_tq', 'rosa_tq')
    elif tipo == 'panes': R((.5, .95, 1.4), lambda a, b: h.bulto(0, 0, .07, .13, .11, .08, 'ribete_tq' if a in _T[:5] else 'madera_tq', 6, 3), .3); tablero(h, l / 2, z + 2.3, min(l * .7, 1.5), .6, ('corazon',), 'rojo_tq', 'crema_tq', colores=('crema_tq', 'amar_tq', 'crema_tq'))
    elif tipo == 'plata': R((1.0, 1.5, 2.0, 2.45), lambda a, b: h.caja(-.07, -.05, 0, .07, .05, .2, a), .26); P2(h, rect(.05, z + .1, l - .05, z + .9), -.02, 'aparador_tq')
    elif tipo == 'huaraches': R((.35, .8, 1.25, 1.7, 2.15), lambda a, b: h.caja(-.055, -.13, 0, .055, .13, .08, a), .2, 4)
def tienda(h, x0, x1, tipo, sem, y=.92, z=.12, z1=2.72, hondo=2.3, esquina=0.):
    """Un local: el cuarto, mercancía en las tres paredes (desde la calle se ven más las de los lados), focos y algo a la puerta. y: donde empieza."""
    w = x1 - x0; Y = y + hondo; m = (x0 + x1) / 2; cuarto(h, x0 - esquina, x1, y, Y, z, z1 + .7, abierto='I' if esquina else '')
    with h.en(x0, Y): surtido(h, w, tipo, sem, z)
    if not esquina:
        with h.en(x0, y + .1, 0, 90): surtido(h, hondo - .4, tipo, sem + 1, z)
    with h.en(x1, Y - .3, 0, -90): surtido(h, hondo - .4, tipo, sem + 2, z)
    focos(h, [(m, y + hondo * k, z1 + .1) for k in (.25, .7)], .1, .55); luz(h, m, y + hondo * .42, z1 + .45, (0, .12, -1), BL if tipo in ('paletas', 'plata') else CA, 66 + 16 * w, 168); r = lambda a, b: rebozo(h, a, b, .3, .62)
    if tipo in ('ropa', 'sombreros', 'huaraches', 'plata'): barra(h, (x0, y + .12, z1 + .02), (x1, y + .12, z1 + .02)); fila(h, r if tipo != 'sombreros' else lambda a, b: sombrero(h, 'palma2_tq', a), x0 + .1, x1 - .1, y + .12, z1 if tipo != 'sombreros' else z1 - .2, .42, sem + 3, 4)
    if tipo in ('barro', 'platos'): fila(h, lambda a, b: (jarro(h, a, b, 1.0), h.tubo([(0, 0, .26), (0, 0, .5)], .005, 'fierro_tq', 3, False)), x0 + .15, x1 - .15, y + .1, z1 - .5, .4, sem + 3); h.caja(x0 + .12, y + .15, z, x0 + .12 + w * .34, y + .75, z + .52, 'madera_tq'); fila(h, lambda a, b: jarro(h, a, b, 1.9), x0 + .15, x0 + .1 + w * .34, y + .42, z + .52, .46, sem + 9)
    if tipo in ('paletas', 'panes', 'plata'): h.caja(x0 + .2, y + .5, z, x1 - .3 - w * .25, y + 1.05, z + .95, 'cal_tq' if tipo != 'plata' else 'tabla_tq'); P2(h, rect(x0 + .3, z + .42, x1 - .4 - w * .25, z + .87), y + .492, 'aparador_tq'); fila(h, lambda a, b: h.caja(-.1, -.15, 0, .1, .15, .07, a), x0 + .28, x1 - .36 - w * .25, y + .77, z + .95, .27, sem, 5)
def caballete(h, x, y, g, fondo, a=1.25, w=.68):   # el anuncio de dos hojas en la banqueta
    with h.en(x, y, 0, g):
        for s in (0, 180):
            with h.en(0, 0, 0, s): h.plano([(-w / 2, -.24, .04), (w / 2, -.24, .04), (w / 2, -.03, a), (-w / 2, -.03, a)], 'madera_tq'); F = lambda u, v, d=.014: (u, -.24 + .21 * (v - .04) / (a - .04) - d, v); h.plano([F(-w / 2 + .05, .12), F(w / 2 - .05, .12), F(w / 2 - .05, a - .06), F(-w / 2 + .05, a - .06)], fondo); [h.plano([F(u + .11 * cos(t), v + .11 * sin(t), .028) for t in (2 * pi * i / 8 for i in range(8))], c) for u, v, c in ((-.13, .95, 'rosa_tq'), (.13, .95, 'amar_tq'), (-.13, .65, 'verde_tq'), (.13, .65, 'rojo_tq'), (0, .35, 'naran_tq'))]
def bici(h, x, y, g, mat='cal_tq'):
    with h.en(x, y, 0, g):
        for u in (-.52, .52): h.tubo([(u + .33 * cos(2 * pi * i / 16), 0, .34 + .33 * sin(2 * pi * i / 16)) for i in range(17)], .017, 'fierro_tq', 4, False); [barra(h, (u + .3 * cos(t), 0, .34 + .3 * sin(t)), (u - .3 * cos(t), 0, .34 - .3 * sin(t)), .004, 'concreto_tq', 3) for t in (0, .8, 1.6, 2.4)]
        for a, b in (((-.52, .34), (-.1, .32)), ((-.1, .32), (-.22, .86)), ((-.52, .34), (-.2, .74)), ((-.1, .32), (.38, .72)), ((-.2, .72), (.36, .78)), ((.52, .34), (.36, .98))): barra(h, (a[0], 0, a[1]), (b[0], 0, b[1]), .017, mat)
        h.bulto(-.24, 0, .9, .13, .07, .035, 'tabla_tq', 7, 3); h.tubo([(.42, -.24, .98), (.34, -.12, 1.03), (.34, .12, 1.03), (.42, .24, .98)], .012, 'fierro_tq', 4, False); h.torno([(.1, 0), (.15, .2)], 'palma2_tq', .56, 0, .74, n=8); racimos(h, .56, 0, .98, .17, .15, .1, 'bugam_tq', 4, 0)
def llama(h, x, y, g):   # la llama blanca de la puerta, con su sarape
    with h.en(x, y, 0, g):
        h.bulto(0, 0, .72, .4, .2, .23, 'lana_tq', 9, 5); [h.tubo([(u, v, .62), (u, v, 0)], [.07, .045], 'lana_tq', 6, False) for u in (-.24, .24) for v in (-.1, .1)]; h.tubo([(.28, 0, .78), (.4, 0, 1.05), (.42, 0, 1.38)], [.13, .1, .085], 'lana_tq', 7); h.bulto(.5, 0, 1.42, .15, .085, .085, 'lana_tq', 7, 4); [h.tubo([(.4, v, 1.46), (.39, v * 1.3, 1.62)], [.03, .008], 'lana_tq', 4, False) for v in (-.05, .05)]
        for i, m in enumerate(('rojo_tq', 'amar_tq', 'rojo_tq', 'turq_tq', 'rojo_tq')): u = -.24 + .1 * i; h.malla([[(u, -.235 * s, z), (u + .1, -.235 * s, z)] for s, z in ((1.02, .55), (1.06, .74), (.75, .91), (0, .975), (-.75, .91), (-1.06, .74), (-1.02, .55))][::-1], m)
@fina(0.6)
def abanicos(h, x, y):
    """El arco de palmas secas con flores, en su pileta de concreto: abanicos plisados que se enciman y ven hacia afuera del arco."""
    az = np.random.default_rng(11); h.prisma(rect(x - 1.25, y - .4, x + 1.25, y + .4), 0, .48, 'concreto_tq'); C = np.array(suave([(-.95, 0, .4), (-1.05, 0, 1.6), (-.85, 0, 2.9), (-.2, 0, 3.75), (.55, 0, 3.6), (.95, 0, 2.7), (1.0, 0, 1.5), (.9, 0, .4)], 6)); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    h.tubo([tuple(p + (x, y, 0)) for p in C[::3]], [.13] * len(C[::3]), 'abanico_tq', 5, False)
    for i, p in enumerate(C):
        a, b = np.array((0., -1., 0.)), np.cross(T[i], (0., -1., 0.))   # hacia la calle y hacia un lado
        for g in ((0,), (-1.15, 1.15), (.3, 2.5))[i % 3]:
            g += .5 * (az.random() - .5); n = a * cos(g) + b * sin(g) + (0, 0, .25); n /= np.linalg.norm(n); o = np.array((0, 0, 1.)) - n * n[2]; o /= np.linalg.norm(o); l = np.cross(o, n); G = 1.2 * (az.random() - .5); u, v = l * cos(G) + o * sin(G), o * cos(G) - l * sin(G); r, k = .36 + .16 * az.random(), 14; q = p + (x, y, 0) + n * (.15 + .05 * az.random()); w = -2.45, 4.9 / k
            h.malla([[q + (u * sin(w[0] + w[1] * j) + v * cos(w[0] + w[1] * j)) * r * (t if j % 2 or t < .5 else .83) + n * ((.07 if j % 2 else 0) - .02) * t for j in range(k + 1)] for t in (.06, 1.)], 'abanico2_tq' if az.random() < (.8 if p[2] > 2.6 else .3) else 'abanico_tq', suave=False)
        if i % 5 == 2: [brota(h, _bugam, 'bugam_tq', (x + p[0] + .11 * c, y - .4, p[2] + .11 * d), (c, -1.5, .4), 1.1) for c, d in ((0, 1), (.9, -.4), (-.9, -.5))]
        if i % 7 == 4: penca(h, x + p[0], y - .3, p[2], .55, 8, .06, 'verde_h_tq', i, .5, .9)
    maceta(h, x + .75, y - .62, 0, .24, .4, 'cal_tq', 'mata', 5); maceta(h, x + 1.45, y - .5, 0, .2, .42, 'barro_tq', 'yuca', 6); maceta(h, x - 1.0, y - .55, 0, .2, .3, 'barro_tq', 'helecho', 7)
def banca(h, x, y, g=0, l=1.5): copia(h, 'banca', lambda: ([viga(h, -.75, .75, -.42 + .13 * i, -.33 + .13 * i, .42, .45, 'tabla_tq') for i in range(3)], [viga(h, -.75, .75, -.03, 0, .56 + .14 * i, .66 + .14 * i, 'tabla_tq') for i in range(3)], h.repite(lambda: (h.tubo([(0, -.4, 0), (0, -.36, .42), (0, .02, .42)], .024, 'fierro_tq', 4, False), h.tubo([(0, .1, 0), (0, .02, .42), (0, .04, .98)], .024, 'fierro_tq', 4, False)), [(-.63, 0, 0), (0, 0, 0), (.63, 0, 0)])), x, y, 0, g, l / 1.5)
def bote(h, x, y): copia(h, 'bote', lambda: _bote(h, 0, 0), x, y)
def _bote(h, x, y): h.torno([(.2, .04), (.23, .1), (.23, .78), (.25, .8), (.25, .84), (.2, .95), (0, 1.0)], 'fierro_tq', x, y, n=10, filo=30)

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
        h.moldura([(b, 0, 4.17), (b, 0, 6.52), (a, 0, 6.52), (a, 0, 4.17)], (0, -1, 0), K, 'negra_tq'); moldura(h, a - .36, b + .36, 6.82, .42, .34, 'negra_tq'); puas(h, a - .3, b + .3, 7.26, -.12); w = (b - a) / 2; hoja(h, a + .02, -.02, 4.2, w * .92, 2.28, -86 + 9 * i if i else -124, 2, 5)
        with h.en(b - .02, -.02, 4.2, 0, 1, True): hoja(h, 0, 0, 0, w * .92, 2.28, -96 + 11 * i if i else -150, 2, 5)
        if negra: balcon(h, c, d, 4.16, .95, .98, .24, mens=(c + .35, d - .35), panza=.1)
        else: h.caja(c, -.95, 3.66, d, 0, 4.16, m, base='cielo_tq'); moldura(h, c, d, 4.02, .14, .05, m, -.95, 1); barandal(h, [(c + .06, 0), (c + .06, -.89), (d - .06, -.89), (d - .06, 0)], 4.16, .98, panza=.12)
    # macetas y enredaderas de los balcones
    for x, s, q in ((3.2, 1, 'mata'), (4.1, 2, 'helecho'), (5.0, 3, 'mata'), (8.5, 4, 'flor'), (17.95, 5, 'helecho'), (20.4, 6, 'flor'), (23.1, 7, 'mata'), (26.15, 8, 'yuca'), (36.1, 9, 'yuca'), (38.6, 10, 'yuca')): maceta(h, x, -.6, 4.16, .2, .36, planta=q, sem=s)
    racimos(h, 3.6, -.92, 4.75, .95, .28, .8, 'hoja_tq', 21, -1.); racimos(h, 4.6, -.98, 4.3, .5, .2, .75, 'hoja_tq', 22, -1.)
    [h.tubo([(x, -.45, 4.5), (x + .1, -.5, 5.6), (x - .06, -.52, 6.5)], [.05, .04, .035], 'tronco', 5, False) or penca(h, x - .06, -.52, 6.5, .75, 16, .07, 'verde_h_tq', 30 + i, .8, .7) for i, x in enumerate((36.15, 38.62))]
    # la cornisa blanca, los ganchos de donde cuelgan los cables y el pretil
    h.barrido([(X0, 14), (X0, 0), (X1, 0), (X1, .8)], [(0, 0), (.05, .03), (.05, .16), (.13, .2), (.13, .27), (.2, .33), (.2, .5), (.24, .54), (.24, .63), (-.25, .66)], 'blanco_tq', False, C); h.repite(lambda: h.tubo([(0, 0, 0), (0, -.13, 0), (0, -.17, .06), (0, -.13, .1)], .014, 'fierro_tq', 4, False), [(X0 + .9 + 2.72 * i, 0, 7.98) for i in range(15)])
    h.repite(lambda: h.tubo([(.0, -.03, 7.72), (0, -.03, 7.8)], .02, 'foco_tq', 4), [(X0 + .6 + 1.3 * i, 0, 0) for i in range(30)]); barra(h, (X0, -.03, 7.82), (X1, -.03, 7.82), .008)
    # toldos de crema sobre los balcones y las ventanas del oriente
    for a, b in ((17.5, 20.9), (22.7, 26.6), (28.0, 31.2), (32.2, 35.25)): toldo(h, a, b, 7.62 if a < 27 else 7.2, 1.15, .72, falda=.3)
    toldo(h, 34.4, 36.95, 3.38, 1.35, .62, 'petroleo_tq', .5, .2, .3, None)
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
        else: tienda(h, a, b, 'barro' if t == 'reja' else t, 40 + i, Y + .1, .1, hondo=2.3 if i else 3.1, esquina=0. if i else .15)
        # el travesaño y el medio punto de roleos sobre crema
        if t != 'cafe': h.caja(a, Y - .02, alto, b, Y + .05, alto + .07, 'fierro_tq', base='fierro_tq'); P2(h, rect(a, alto + .07, b, Z), Y + .03, 'cielo_tq'); n = max(2, round((b - a) / .95)); w = (b - a) / n; h.repite(lambda: rizo(h, w, Z - alto - .04, 0, .013), [(a + w * (j + .5), Y - .01, alto + .04) for j in range(n)])
        # las rejas de la puerta, abiertas de lado a lado
        if t == 'reja': reja(h, a, b, .1, alto, Y, .11, trav=(.02, .36, .4, .98)); n = 3; w = (b - a) / n; h.repite(lambda: rizo(h, w, .8, 0, .011), [(a + w * (j + .5), Y - .02, 1.12) for j in range(n)])
        elif t in ('platos', 'paletas', 'ropa', 'huaraches'):
            for s, x, g in ((False, a + .03, -89), (True, b - .03, -89)):
                with h.en(x, Y, 0, 0, 1, s):
                    with h.en(0, 0, 0, g): w = .58; reja(h, 0, w, .14, alto - .05, 0, .115, trav=(.0, .4, 1.)); rizo_ = h.en(w / 2, 0, 1.2); rizo_.__enter__(); rizo(h, w, .75, 0, .01); rizo_.__exit__(None, None, None)
    # el lienzo de la puerta roja y la ventana enrejada
    A, B = PI[-1] + .23, X1; h.muro((A, Y), (B, Y), 0, Z, m, [dict(tipo='rect', u=1.05, z=.06, w=1.55, h=2.55, prof=.2, fondo='tabla_tq', hojas=2, filas=5, jamba='negra_tq'), dict(tipo='rect', u=4.05, z=.85, w=1.25, h=1.95, prof=.26, fondo='cristal_tq', jamba='negra_tq')])
    h.moldura([(A + 1.825, Y, .0), (A + 1.825, Y, 2.61), (A + .275, Y, 2.61), (A + .275, Y, 0)], (0, -1, 0), K, 'negra_tq'); h.moldura([(A + 3.425, Y, .85), (A + 4.675, Y, .85), (A + 4.675, Y, 2.8), (A + 3.425, Y, 2.8)], (0, -1, 0), K, 'negra_tq', cerrada=True); reja(h, A + 3.42, A + 4.68, .85, 2.8, Y - .1, .125, trav=(.0, .33, .66, 1.))
    h.barrido([(A, Y), (B, Y)], [(0, 0), (.03, 0), (.03, .42), (0, .44)], 'naranja2_tq', False)
    # el costado de la calle que cruza: ventana con marco, el paño amarillo y su cornisa
    with h.en(X0, 14, 0, -90), h.fino(.72):   # x crece hacia el sur
        h.muro((0, 0), (14, 0), 0, C + .02, m, [dict(tipo='rect', u=12.2, z=5.05, w=1.5, h=1.35, prof=.3, fondo='oscuro_tq', jamba='negra_tq'), dict(tipo='rect', u=8.6, z=5.05, w=1.2, h=1.35, prof=.3, fondo='oscuro_tq', jamba='negra_tq'), dict(tipo='rect', u=11.6, z=.12, w=3.2, h=2.6, prof=.3, jamba='negra_tq'), dict(tipo='rect', u=7.4, z=.1, w=1.3, h=2.5, prof=.22, fondo='tabla_tq', hojas=2, jamba='negra_tq'), dict(tipo='rect', u=4.2, z=.9, w=1.4, h=1.8, prof=.22, fondo='cristal_tq', jamba='negra_tq')])
        for u, z, w, k in ((12.2, 5.05, 1.5, 1.35), (8.6, 5.05, 1.2, 1.35), (4.2, .9, 1.4, 1.8)): h.moldura([(u - w / 2, 0, z), (u + w / 2, 0, z), (u + w / 2, 0, z + k), (u - w / 2, 0, z + k)], (0, -1, 0), K, 'negra_tq', cerrada=True); hoja(h, u - w / 2 + .02, .0, z + .03, w * .45, k - .06, -40)
        h.moldura([(8.05, 0, .1), (8.05, 0, 2.6), (6.75, 0, 2.6), (6.75, 0, .1)], (0, -1, 0), K, 'negra_tq'); viga(h, 10.25, 12.3, .42, .95, .58, .64, 'madera_tq'); h.repite(lambda: h.caja(-.03, -.03, .1, .03, .03, .58, 'madera_tq'), [(u, v, 0) for u in (10.32, 12.23) for v in (.5, .88)]); fila(h, lambda a, b: jarro(h, a, b, 1.7), 10.3, 12.25, .68, .64, .42, 71); viga(h, 10.0, 13.2, .3, .36, 2.52, 2.58, 'madera_tq'); fila(h, lambda a, b: (jarro(h, a, b, 1.15), h.tubo([(0, 0, .3), (0, 0, .62)], .005, 'fierro_tq', 3, False)), 10.1, 13.1, .33, 1.92, .4, 73); tablero(h, 10.2, 5.7, .75, 1.3, ('flor',), 'cal_tq', 'azul_tq', colores=('azul_tq', 'amar_tq', 'verde_h_tq')); tablero(h, 13.5, 3.35, .62, .4, (), 'azul_tq', 'cal_tq', orla=.03); rotulo(h, 13.5, 3.35, .5, .1, 5, -.057, 'cal_tq'); toldo(h, 9.6, 13.05, 3.35, 1.2, .55); maceta(h, 11.0, -.3, 4.4, .16, .28, planta='flor', sem=15); h.barrido([(0, 0), (14, 0)], [(0, 0), (.03, 0), (.03, .5), (0, .52)], 'naranja2_tq', False)
    # la azotea: el pretil de herrería con plantas, la pérgola negra y las sombrillas
    F = 8.62; h.den = .4; h.tapa([(X0 + .1, .1), (22.4, .1), (22.4, 7), (X0 + .1, 7)], F, 'losa_tq'); h.den = 1.; barandal(h, [(X0 + .12, 7), (X0 + .12, .1), (X1 - .1, .1)], F + .2, .82, .95, r=.013, fino=0); az = np.random.default_rng(5)
    for i in range(17): x = X0 + 1.1 + 2.25 * i + az.random(); h.caja(x - .55, .22, F, x + .55, .48, F + .34, 'barro_tq'); racimos(h, x, .3, F + .5, .52, .38, .34 + .2 * az.random())
    for i in (0, 3, 4, 8, 12, 15): x = X0 + 1.6 + 2.25 * i; racimos(h, x, -.12, F - .22, .55, .16, .5, ('hoja_tq', 'bugam_tq')[i % 4 == 0], 80 + i, -1.)
    for x in (2.2, 8.2, 14.2, 20.2):
        for y in (.75, 6.4): h.caja(x - .05, y - .05, F, x + .05, y + .05, 11.35, 'fierro_tq')
        h.caja(x - .05, .3, 11.25, x + .05, 6.8, 11.4, 'fierro_tq', base='fierro_tq')
    for y in (.75, 6.4): h.caja(1.6, y - .05, 11.28, 20.8, y + .05, 11.4, 'fierro_tq', base='fierro_tq')
    h.repite(lambda: h.caja(-.03, .4, 11.4, .03, 6.7, 11.46, 'fierro_tq', base='fierro_tq'), [(2.2 + .75 * i, 0, 0) for i in range(25)]); toldo(h, 2.2, 20.2, 11.35, 2.35, .95, 'toldo_tq', .9, .3, .36, brazos=False, lados=False)
    for x in (2.25, 8.25, 14.25): h.malla([[(x + .12 * (j % 2) + .08 * j, .8 + (.04 if j % 2 else 0), z) for j in range(6)] for z in (F, 11.2)], 'cal_tq', suave=False)
    for x, y, r in ((5.2, 2.4, 1.25), (11.2, 2.2, 1.25), (17.2, 2.6, 1.25)): h.torno([(.42, .72), (.42, .76), (.04, .76)], 'madera_tq', x, y, F, n=10, filo=30); barra(h, (x, y, F), (x, y, F + .74), .03)
    for i, x in enumerate((24.0, 26.9, 29.6, 32.3, 35.0, 37.8)): sombrilla(h, x, 1.5 + .3 * (i % 2), F, 1.35, 2.5 + .12 * (i % 3), g=11 * i)
    h.plano([(X1, 0, Z), (X1, .8, Z), (X1, .8, C), (X1, 0, C)], m)
    # atrás: la lámina verde pálido, tinacos y paneles; y los muros que no dan a la calle
    h.den = .3
    h.tapa([(22.4, .1), (X1, .1), (X1, 3), (22.4, 3)], F, 'losa_tq'); h.prisma(rect(22.4, 3, 36.2, 13.6), 7.5, 9.6, 'blanco_tq', tapa=False); h.repite(lambda: h.plano([(0, 2.8, 9.62), (.46, 2.8, 9.62), (.46, 13.8, 10.05), (0, 13.8, 10.05)], 'lamina_tq'), [(22.2 + .5 * i, 0, .03 * (i % 2)) for i in range(28)]); h.tapa(rect(22.2, 2.8, 36.4, 13.8), 9.58, 'lamina_tq')
    h.plano([(X1, .8, 0), (X1, 14.4, 0), (X1, 14.4, C), (X1, .8, C)], m); h.plano([(22.4, 14.4, 0), (22.4, 7, 0), (22.4, 7, C), (22.4, 14.4, C)], m); h.plano([(22.4, 7, 0), (X0, 7, 0), (X0, 7, C), (22.4, 7, C)], m); h.plano([(X1, 14.4, 0), (22.4, 14.4, 0), (22.4, 14.4, C), (X1, 14.4, C)], m); h.tapa(rect(36.4, 3, X1, 14.4), C + .1, 'azotea_tq')
    [h.torno([(.55, 0), (.55, 1.1), (.3, 1.35), (.28, 1.45), (0, 1.45)], 'tinaco_tq', x, y, C + .3, n=12, filo=30) for x, y in ((38.2, 11.8), (38.4, 10.2))]; h.den = 1.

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
        h.caja(x0, -.1, .06, x0 + 1.2, -.02, 3.2, 'duela_tq'); [barra(h, (x0 + max(0, d - 3.1), -.105, .1 + min(3.05, d)), (x0 + min(1.2, d), -.105, .1 + max(0., d - 1.2)), .009, 'tabla_tq', 3) for d in [.3 * i for i in range(1, 14)]]
        x = l - .95 if junto < 0 else .95; colgado(h, x, 6.15, 1., 1., 1.25, ('agave',), 0, True, 'noche_tq', c1='crema_tq'); tablero(h, x, 2.85, .8, .4, (), 'azul_tq', 'cal_tq', orla=.03); rotulo(h, x, 2.85, .62, .1, 6, -.057, 'cal_tq')
    with h.en(X0, Y): cara(X1 - X0, 2.7, -1); P2(h, vano('arco', 5.25, 7.5, .56, .95, 8), -.03, 'cal_tq'); P2(h, vano('arco', 5.25, 7.6, .38, .75, 8), -.04, 'azul_tq'); h.figura(5.25, -.1, 7.62, .55, 'crema_tq', n=8, brazo=False, tocado='velo')
    with h.en(X1, Y, 0, 90), h.fino(.8): cara(W, 3.1, 1)
    h.barrido([(X0, Y + W), (X0, Y), (X1, Y), (X1, Y + W)], [(0, 0), (.06, .04), (.06, .2), (.16, .26), (.16, .36), (.26, .44), (.26, .58), (-.2, .6)], 'blanco_tq', False, Z); h.den = .3; h.plano([(X0, Y + W, 7), (X0, Y, 7), (X0, Y, Z), (X0, Y + W, Z)], m); h.plano([(X1, Y + W, 0), (X0, Y + W, 0), (X0, Y + W, Z), (X1, Y + W, Z)], m); h.tapa(rect(X0, Y, X1, Y + W), Z + .3, 'losa_tq')
    # los paneles del techo y el ala baja que sigue hacia el norte
    [h.plano([(41.0 + 1.9 * i, Y + 1.2 + 2.2 * j, 10.35), (42.75 + 1.9 * i, Y + 1.2 + 2.2 * j, 10.35), (42.75 + 1.9 * i, Y + 3.1 + 2.2 * j, 11.15), (41.0 + 1.9 * i, Y + 3.1 + 2.2 * j, 11.15)], 'panel_tq') for i in range(2) for j in range(2)]; h.den = 1.
    K = [(-.02, 0), (-.02, .07), (.1, .07), (.1, .12), (.3, .12), (.3, 0)]
    with h.en(X1 - .4, Y + W, 0, 90), h.fino(.62):
        h.muro((0, 0), (7.8, 0), 0, 7.2, m, [dict(tipo='rect', u=1.9, z=4.1, w=1.3, h=2.1, prof=.3, fondo='cristal_tq', jamba='negra_tq'), dict(tipo='rect', u=5.6, z=4.1, w=1.3, h=2.1, prof=.3, fondo='cristal_tq', jamba='negra_tq'), dict(tipo='rect', u=1.9, z=.08, w=1.5, h=2.6, prof=.24, fondo='tabla_tq', hojas=2, jamba='negra_tq'), dict(tipo='rect', u=5.6, z=.08, w=1.7, h=2.6, prof=.24, fondo='cristal_tq', jamba='negra_tq')])
        for u, z, w, k in ((1.9, 4.1, 1.3, 2.1), (5.6, 4.1, 1.3, 2.1), (1.9, .0, 1.5, 2.68), (5.6, .0, 1.7, 2.68)): h.moldura([(u + w / 2, 0, z), (u + w / 2, 0, z + k), (u - w / 2, 0, z + k), (u - w / 2, 0, z)], (0, -1, 0), K, 'negra_tq'); z > 1 and (moldura(h, u - w / 2 - .34, u + w / 2 + .34, z + k + .3, .32, .28, 'negra_tq'), balcon(h, u - w / 2 - .4, u + w / 2 + .4, z, .6, .95, .18))
        h.barrido([(0, 0), (7.8, 0), (7.8, 6)], [(0, 0), (.08, .04), (.08, .2), (.18, .28), (.18, .42), (-.15, .44)], 'blanco_tq', False, 7.2); toldo(h, 4.5, 6.7, 3.2, 1.2, .5)
    h.den = .3; h.plano([(X1 - .4, 14.5, 0), (X0, 14.5, 0), (X0, 14.5, 7.2), (X1 - .4, 14.5, 7.2)], m); h.tapa(rect(X0, Y + W, X1 - .4, 14.5), 7.3, 'azotea_tq'); h.torno([(.16, 0), (.16, 1.6), (.22, 1.65), (.22, 1.8), (.1, 2.1)], 'naranja2_tq', 44.6, 12.6, 7.3, n=10, filo=30); h.den = 1.

# ---- piezas de las otras casas ----
def V(x, z, w, H, tipo='rect', **k): return dict(tipo=tipo, u=x, z=z, w=w, h=H, **k)
def pano(h, x0, x1, z0, z1, mat, vanos=(), y=0, perfil=None): h.muro((x0, y), (x1, y), z0, z1, mat, [dict(q, u=q['u'] - x0) for q in vanos], [(u - x0, z) for u, z in perfil] if perfil else None)
def marco(h, x, z, w, H, mat, y=0, an=.3, sal=.12, cerrado=False):   # marco de piedra de dos escalones
    a, b = x - w / 2, x + w / 2; C = [(a, y, z), (b, y, z), (b, y, z + H), (a, y, z + H)]; h.moldura(C if cerrado else C[1:] + C[:1], (0, -1, 0), [(-.02, 0), (-.02, sal * .55), (an * .36, sal * .55), (an * .36, sal), (an, sal), (an, 0)], mat, cerrada=cerrado)
def zoclo(h, x0, x1, H, mat, y=0, sal=.06, puertas=()):   # el rodapié, cortado en las puertas (x, ancho)
    c = x0
    for x, w in sorted(puertas) + [(x1, 0)]:
        if x - w / 2 > c + .02: h.barrido([(c, y), (x - w / 2, y)], [(0, 0), (sal, 0), (sal, H - .07), (0, H)], mat, False)
        c = x + w / 2
@fina(0.62)
def ventana(h, x, z, w, H, y, nx=2, nz=3, mat='carpin_tq', e=.05):   # la carpintería, delante de un vidrio ya puesto en y
    a, b = (w - e) / nx, (H - e) / nz; h.losa(rect(x - w / 2, z, x + w / 2, z + H), y - .05, y - .005, mat, atras=False, huecos=[rect(x - w / 2 + e + a * i, z + e + b * j, x - w / 2 + a * (i + 1), z + b * (j + 1)) for i in range(nx) for j in range(nz)])
@fina(0.6)
def cajon(h, x0, x1, z, v, cae, falda, mat, y=0):   # toldo de cajón: tapa inclinada, faldón recto y costados
    b, f = z - cae, z - cae - falda; h.plano([(x0, y - v, b), (x1, y - v, b), (x1, y, z), (x0, y, z)], mat); h.plano([(x0, y - v, f), (x1, y - v, f), (x1, y - v, b), (x0, y - v, b)], mat); h.plano([(x0, y, f), (x0, y - v, f), (x0, y - v, b), (x0, y, z)], mat); h.plano([(x1, y - v, f), (x1, y, f), (x1, y, z), (x1, y - v, b)], mat); h.plano([(x0, y, f + .04), (x1, y, f + .04), (x1, y - v, f + .04), (x0, y - v, f + .04)], mat)
def tallada(h, x, y, z, w, H, mat='madera_tq', claro='ribete_tq', nz=4, alto=.55, flor=True):
    """Puerta de dos hojas con tableros, un rosetón en cada uno y montante de barrotes torneados."""
    g = H - alto; h.caja(x - w / 2, y - .1, z + g, x + w / 2, y, z + g + .1, mat, base=mat); h.repite(lambda: h.torno([(.02, 0), (.034, alto * .2), (.02, alto * .4), (.034, alto * .6), (.02, alto - .1)], mat, n=5, filo=80), [(x - w / 2 + w * (i + .5) / 9, y - .05, z + g + .1) for i in range(9)])
    for s in (-1, 1):
        c = x + s * w / 4; a = w / 4; h.losa(rect(c - a + .015, z, c + a - .015, z + g), y - .06, y, mat, atras=False); b = (g - .1) / nz; q = [(c, y - .06, z + .08 + b * (j + .5)) for j in range(nz)]
        h.repite(lambda: h.losa(rect(-a + .1, -b / 2 + .05, a - .1, b / 2 - .05), -.05, 0, mat, atras=False), q)
        if flor: h.repite(lambda: dibujo(h, 'flor', 0, 0, min(a * 1.5, b * .74), -.064, claro, mat), q)
        h.bola(x + s * .07, y - .1, z + g * .46, .035, 'oro_tq', 6, 4)
@fina(0.66)
def cornisa(h, C, z, H, v, mat, pasos=3, atras=.2):   # moldura corrida por un camino, con el tejadillo de atrás
    p = [(0, 0)]
    for i in range(pasos): e = v * (i + 1) / pasos; p += [(e - v * .12, H * (i + .12) / pasos), (e, H * (i + .45) / pasos), (e, H * (i + 1) / pasos)]
    h.barrido(C, p + [(-atras, H + .05)], mat, False, z)
@fina(0.5)
def yerba(h, a, b, z, alto=.16, sem=1):   # las matitas que salen solas en las cornisas: tres a cinco hojas, unas ya secas
    az = np.random.default_rng(sem); l = hypot(b[0] - a[0], b[1] - a[1]); t = .4 * az.random()
    while t < l: k = int(3 * az.random()); m = ('verde_o_tq', 'verde_h_tq', 'palma2_tq')[int(2.6 * az.random())]; copia(h, ('yerba', m, k), lambda: [h.malla([[(-.04 * cos(q), -.04 * sin(q), 0), (.04 * cos(q), .04 * sin(q), 0)], [(-.3 * sin(q) * c - .01, .3 * cos(q) * c, e), (-.3 * sin(q) * c + .01, .3 * cos(q) * c, e)]], m) for q, c, e in ((0, 1., .7), (1.9, .5, 1.), (3.6, 1.1, .8), (5.1, .7, .6), (2.8, .2, 1.1))[:3 + k]], a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l, z, 360 * az.random(), alto * (.5 + .7 * az.random())); t += .22 + 1.5 * az.random() ** 2
@fina(0.8)
def tejado(h, x0, y0, x1, y1, z, alto, mat='teja_tq', vuelo=.25):   # cuatro aguas
    x0 -= vuelo; y0 -= vuelo; x1 += vuelo; y1 += vuelo; w, d = x1 - x0, y1 - y0; q = min(w, d) / 2; A, B = ((x0 + q, (y0 + y1) / 2), (x1 - q, (y0 + y1) / 2)) if w >= d else (((x0 + x1) / 2, y0 + q), ((x0 + x1) / 2, y1 - q)); A, B = (*A, z + alto), (*B, z + alto); a, b, c, e = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
    for t in (((a, b, B, A), (b, c, B), (c, e, A, B), (e, a, A)) if w >= d else ((a, b, A), (b, c, B, A), (c, e, B), (e, a, A, B))): h.plano(list(t), mat)
    h.tapa(rect(x0, y0, x1, y1), z - .02, 'madera_tq', abajo=True)
@fina(0.6)
def tinaco(h, x, y, z, e=1.): h.torno([(.55 * e, 0), (.55 * e, 1.1 * e), (.3 * e, 1.35 * e), (.28 * e, 1.45 * e), (0, 1.45 * e)], 'tinaco_tq', x, y, z, n=10, filo=30)
def macetero(h, x, y, r=.34, alto=.7, mat='cal_tq', planta='palma', sem=1): copia(h, ('macetero', mat, planta, sem % 2), lambda: _macetero(h, 0, 0, .34, .74, mat, planta, sem % 2 + 3), x, y, 0, (sem * 37 % 5 - 2) * 13, r / .34)
def _macetero(h, x, y, r, alto, mat, planta, sem):
    """Maceta alta y ahusada con una palma de abanico o una mata."""
    h.torno([(r * .68, 0), (r, alto * .96), (r, alto), (r * .84, alto), (r * .82, alto * .93)], mat, x, y, n=10, filo=40)
    if planta == 'palma': [h.tubo([(x + a, y + b, alto * .9), (x + a * 2.2, y + b * 2.2, alto + .5)], [.05, .035], 'palma_tq', 5, False) for a, b in ((.05, .02), (-.05, .03))]; penca(h, x, y, alto + .42, 1.25, 20, .16, 'verde_h_tq', sem, 1.0, .75); penca(h, x, y, alto + .3, 1.0, 9, .13, 'palma2_tq', sem + 1, .45, .75)
    else: racimos(h, x, y, alto + r * .9, r * 1.5, r * 1.5, r * 1.4, 'hoja_tq', sem, -.4)
def lados(h, X0, X1, Y0, Y1, z, mat, cuales='IDA', z0=0.):   # los muros que no dan a la calle: izquierda, derecha y atrás
    h.den *= .3
    if 'I' in cuales: h.plano([(X0, Y1, z0), (X0, Y0, z0), (X0, Y0, z), (X0, Y1, z)], mat)
    if 'D' in cuales: h.plano([(X1, Y0, z0), (X1, Y1, z0), (X1, Y1, z), (X1, Y0, z)], mat)
    if 'A' in cuales: h.plano([(X1, Y1, z0), (X0, Y1, z0), (X0, Y1, z), (X1, Y1, z)], mat)
    h.den /= .3
def frentecito(h, l, z1, muro, piedra, puerta='tabla_tq', sem=1, toldo_=None, borde=None):
    """Una casa sencilla de un piso para las calles de los lados: l metros vistos de frente desde x = 0, con zoclo, vanos enmarcados, rejas y cornisa."""
    az = np.random.default_rng(sem); n = max(2, round(l / 3.6)); w = l / n; d = int(az.integers(0, n)); X = [w * (i + .5) for i in range(n)]; A = min(2.0, w * .42); t = z1 - 1.35
    pano(h, 0, l, 0, z1, muro, [V(x, .1, 1.35, 2.75, prof=.3, fondo=puerta, hojas=2, filas=4, jamba=piedra) if i == d else V(x, 1., A * .72, min(1.9, t - 1.), prof=.28, fondo='cristal_tq', jamba=piedra) for i, x in enumerate(X)])
    for i, x in enumerate(X):
        if i == d: marco(h, x, .1, 1.35, 2.75, piedra, an=.22, sal=.09); moldura(h, x - .95, x + .95, 3.15, .2, .22, piedra); linterna(h, x + 1.15, -.16, 2.3, .9, .16)
        else:
            H = min(1.9, t - 1.); marco(h, x, 1., A * .72, H, piedra, an=.18, sal=.08, cerrado=True); reja(h, x - A * .36, x + A * .36, .98, 1.02 + H, -.1, .15, trav=(.0, .5, 1.))
            if toldo_ and i % 2: toldo(h, x - A * .55, x + A * .55, 1.35 + H, .9, .42, toldo_, falda=.2, lados=False)
            elif i % 3 == sem % 3: maceta(h, x, -.05, 1.0 - .3, .13, .22, planta='flor', sem=sem + i)
    zoclo(h, 0, l, .7, piedra, puertas=[(X[d], 1.8)]); cornisa(h, [(0, 0), (l, 0)], z1 - .1, .34, .24, borde or piedra, 2)

# ---- la casa blanca de pilastras azules (S5): un piso, con su portón tallado y la vuelta a la calle que cruza ----
def casa_blanca(h):
    A, B, m, p = -30., -6., 'hueso_tq', 'pizarra_tq'; VE = [-27.6, -13.2, -8.4]; D1, D2 = -22.8, -18.
    pano(h, A, B, 0, 5.45, m, [V(x, .95, 1.9, 2.75, prof=.34, fondo='cristal_tq', jamba=p) for x in VE] + [V(D1, .12, 1.9, 3.4, prof=.4, fondo='oscuro_tq', jamba=p), V(D2, .1, 1.7, 3.1, prof=.45, jamba=p)])
    def vano_(x, z=.95, w=1.9, H=2.75): marco(h, x, z, w, H, p, an=.2, sal=.09, cerrado=True); ventana(h, x, z, w, H, .34, 2, 3); reja(h, x - w / 2 - .02, x + w / 2 + .02, z - .03, z + H + .03, -.12, .135, trav=(.0, .34, .67, 1.)); moldura(h, x - w / 2 - .28, x + w / 2 + .28, z - .3, .1, .2, p, 0, 2); moldura(h, x - w / 2 - .3, x + w / 2 + .3, z + H + .5, .26, .3, p)
    [vano_(x) for x in VE]
    marco(h, D1, .12, 1.9, 3.4, p, an=.26, sal=.12); tallada(h, D1, .4, .12, 1.9, 3.4, nz=4, alto=.75); moldura(h, D1 - 1.35, D1 + 1.35, 4.2, .26, .34, p); h.caja(D1 - 1.25, -.34, 0, D1 + 1.25, .4, .12, 'labrada_tq')
    marco(h, D2, .1, 1.7, 3.1, p, an=.24, sal=.1); tienda(h, D2 - 1.5, D2 + 1.5, 'platos', 90, .45, .1, 2.8, 1.5); cajon(h, D2 - 1.3, D2 + 1.3, 4.25, 1.25, .5, .42, 'noche_tq'); rotulo(h, D2, 3.55, 1.7, .2, 7, -1.255, 'crema_tq'); [linterna(h, D1 + s * 1.62, -.2, 2.55, 1.15, .2) for s in (-1, 1)]
    for x in (-29.76, -25.2, -20.4, -15.6, -10.8, -6.24): h.pilastra((x - .23, 0), (x + .23, 0), 0, 4.62, .11, p, .92, .3, .05)
    c = [A] + [-25.2, -20.4, -15.6, -10.8] + [B]; [zoclo(h, a + .2, b - .2, .84, p, puertas=[(D1, 2.44), (D2, 2.2)] if a < D1 < b else [(D2, 2.2)] if a < D2 < b else ()) for a, b in zip(c, c[1:])]
    L = 27.6; E = [(A, 0), (B, 0), (B, L)]; h.barrido(E, [(0, 0), (.1, .02), (.1, .2), (.15, .24), (.15, .3), (0, .34)], p, False, 4.62); cornisa(h, E, 5.4, .74, .36, p); h.barrido(E, [(-.1, 0), (-.06, 0), (-.06, .22), (-.3, .24)], m, False, 6.12); yerba(h, (A + .3, -.24), (B, -.24), 6.12, .2, 3); yerba(h, (B - .1, .12), (-29, .12), 6.34, .2, 4)
    # la vuelta: el aparador con su toldo gris y las ventanas que siguen
    with h.en(B, 0, 0, 90), h.fino(.72):
        U = [7.2, 11.8, 21., 25.4]; pano(h, 0, L, 0, 5.45, m, [V(2.55, 1., 2.7, 1.95, prof=.5, jamba=p), V(16.4, .1, 1.7, 3.1, prof=.4, fondo='tabla_tq', hojas=2, filas=5, jamba=p)] + [V(x, .95, 1.6, 2.6, prof=.3, fondo='cristal_tq', jamba=p) for x in U]); [vano_(x, .95, 1.6, 2.6) for x in U]; marco(h, 16.4, .1, 1.7, 3.1, p, an=.24, sal=.1); moldura(h, 15.2, 17.6, 3.85, .26, .3, p)
        with h.fino(.6): cuarto(h, 1.2, 3.9, .5, 2.2, 1., 2.95, 'cal_tq')
        fila(h, lambda a, b: (dibujo(h, 'corazon', 0, 0, .3, 0, a, b), barra(h, (0, .01, .1), (0, .01, .7), .004)), 1.45, 3.75, .75, 2.35, .32, 8, 5); fila(h, lambda a, b: h.plano([(-.13, 0, -.16), (.13, 0, -.16), (.13, 0, .16), (-.13, 0, .16)], 'naran_tq'), 1.5, 3.6, .7, 1.78, .55, 9, 1); fila(h, lambda a, b: jarro(h, a, b, 1.1), 1.4, 3.8, .85, 1.0, .3, 12); marco(h, 2.55, 1., 2.7, 1.95, p, an=.14, sal=.08, cerrado=True); reja(h, 1.18, 3.92, .98, 2.97, -.07, .17, trav=(.0, .5, 1.)); cajon(h, 1.0, 4.1, 4.2, 1.1, .32, .58, 'gris_t_tq'); rotulo(h, 2.55, 3.56, 2.0, .24, 7, -1.105, 'cal_tq')
        for x in (.24, 4.85, 9.5, 14.1, 18.7, 23.2, L - .24): h.pilastra((x - .23, 0), (x + .23, 0), 0, 4.62, .11, p, .92, .3, .05)
        c = [.2, 4.85, 9.5, 14.1, 18.7, 23.2, L - .2]; [zoclo(h, a + .2, b - .2, .84, p, puertas=[(16.4, 2.2)] if a < 16.4 < b else ()) for a, b in zip(c, c[1:])]
    # techos de teja alrededor del patio, con su fuente y su árbol
    h.den = .35; tejado(h, A + .3, .5, B - .3, 13.6, 5.7, 1.9); tejado(h, A + .3, 21.2, B - .3, L - .1, 5.7, 1.2); tejado(h, -12.6, 10., B - .3, 24.5, 5.7, 1.25); tejado(h, A + .3, 10., -23., 24.5, 5.7, 1.35); h.prisma(rect(-22.7, 14., -12.9, 20.8)[::-1], .06, 5.7, m, tapa=False); h.tapa(rect(-22.7, 14., -12.9, 20.8), .06, 'barro_tq'); h.den = 1.; lados(h, A, B, 0, L, 5.9, m, 'IA'); h.fuente(-17.8, 17.4, 1.1, .06, .5, 'labrada_tq', 14)

# ---- la casa lila del reloj (S6): dos pisos bajo un frontón ----
def casa_reloj(h):
    X0, X1, Y, C, m, p = -43., -30., .8, -36.2, 'lila_tq', 'zoclo_tq'
    with h.en(0, Y):
        G = [(X0, 0), (X1, 0), (X1, 8.6), (C, 10.4), (X0, 8.6)]; W = [(-41.3, .78, 1.75, 2.8), (-34.6, .62, 1.55, 2.9)]; D, O = -38.45, -36.65; P = [(-38.75, 5.92), (-33.65, 5.92)]
        pano(h, X0, X1, 0, 0, m, [V(x, z, w, H, prof=.34, fondo='cristal_tq', jamba=p) for x, z, w, H in W] + [V(D, .12, 1.5, 3.2, prof=.36, fondo='oscuro_tq', jamba=p), V(O, .12, 1.35, 3.3, prof=.4, fondo='tabla_tq', hojas=2, filas=4, jamba=p), V(C, 5.95, 1.05, 1.85, prof=.32, fondo='cristal_tq', jamba=p)] + [V(x, z, 1.35, 2.45, prof=.34, fondo='madera_tq', hojas=2, filas=4, jamba=p) for x, z in P], perfil=G)
        for (x, z, w, H), c in zip(W, ('crema_tq', 'naran_tq')): marco(h, x, z, w, H, p, an=.3, sal=.14, cerrado=True); ventana(h, x, z, w, H, .34, 2, 3); [h.malla([[(x + s * (w * .47 - .07 * i), .29 + (.03 if i % 2 else 0), q) for i in range(5)][::-s] for q in (z + .06, z + H - .06)], c, suave=False) for s in (-1, 1)]
        marco(h, D, .12, 1.5, 3.2, p, an=.3, sal=.15); tallada(h, D, .36, .12, 1.5, 3.2, 'madera_tq', 'palma2_tq', 5, .5); moldura(h, D - 1.2, D + 1.2, 4.25, .26, .42, p); h.losa(rect(D - .42, 3.8, D + .42, 4.02), -.05, 0, 'palma2_tq', atras=False); h.caja(D - .95, -.3, 0, D + .95, .36, .12, p); marco(h, O, .12, 1.35, 3.3, p, an=.24, sal=.12); moldura(h, O - .95, O + .95, 3.85, .22, .26, p)
        marco(h, C, 5.95, 1.05, 1.85, p, an=.24, sal=.12); moldura(h, C - .92, C + .92, 8.0, .22, .3, p); ventana(h, C, 5.95, 1.05, 1.85, .32, 2, 3)
        for x, z in P: marco(h, x, z, 1.35, 2.45, p, an=.22, sal=.12); h.barrido([(x - 1.6, 0), (x - 1.6, -.82), (x + 1.6, -.82), (x + 1.6, 0)], [(-.34, 0), (-.3, .1), (-.18, .13), (-.14, .26), (-.03, .3), (0, .34), (0, .48)], p, False, z - .48, tapas=False); h.tapa(rect(x - 1.6, -.82, x + 1.6, 0), z, p); h.tapa(rect(x - 1.26, -.48, x + 1.26, 0), z - .48, p, abajo=True); barandal(h, [(x - 1.55, 0), (x - 1.55, -.77), (x + 1.55, -.77), (x + 1.55, 0)], z, 1., tipo='barras'); [maceta(h, x + s * 1.2, -.5, z, .17, .3, planta=q, sem=int(9 - x)) for s, q in ((-1, 'helecho'), (1, 'flor'))]
        # la media luna de hierro bajo la ventana del centro
        F = [2 * pi * (i / 24 + .5) for i in range(13)]; R = 1.0; h.malla([[(C + R * cos(t), R * sin(t), 5.62) for t in F], [(C, -.01, 5.12)] * 13][::-1], 'fierro_tq', suave=False); h.plano([(C + R * cos(t), R * sin(t), 5.64) for t in F], 'fierro_tq'); h.tubo([(C + R * cos(t), R * sin(t), 5.64) for t in F], .035, 'fierro_tq', 4, False); [barra(h, (C + R * cos(t), R * sin(t), 5.61), (C, -.02, 5.1), .018) for t in F[1:-1:2]]; h.tubo([(C, 0, 4.55), (C, -.3, 4.62), (C, -.62, 4.95), (C, -.55, 5.3), (C, -.38, 5.2)], .02, 'fierro_tq', 4, False); [maceta(h, C + a, b, 5.64, .15, .24, k, q, 60 + i) for i, (a, b, k, q) in enumerate(((-.5, -.35, 'oro_tq', 'flor'), (.05, -.6, 'barro_tq', 'mata'), (.55, -.33, 'oro_tq', 'yuca')))]
        # el reloj
        e = lambda r, y, n=28: [(C + .72 * r * cos(2 * pi * i / n), y, 9.05 + .86 * r * sin(2 * pi * i / n)) for i in range(n)]; h.moldura(e(.86, 0), (0, -1, 0), [(-.03, 0), (-.03, .07), (.05, .1), (.05, .16), (.14, .16), (.17, .1), (.17, 0)], p, cerrada=True); h.plano(e(.86, -.04), 'caratula_tq')
        for i in range(12): t = pi * i / 6; a, b = .6 * (.72 if i % 3 else .66), .6 * .84; P2(h, [(C + 1.03 * (r * sin(t) + s * .022 * cos(t)), 9.05 + 1.23 * (r * cos(t) - s * .022 * sin(t))) for r, s in ((a, 1), (b, 1), (b, -1), (a, -1))][::-1], -.05, 'fierro_tq')
        for t, r, w in ((radians(312), .3, .035), (radians(60), .44, .024)): P2(h, [(C - w * cos(t), 9.05 + w * sin(t)), (C - .12 * r * sin(t), 9.05 - .12 * r * cos(t)), (C + w * cos(t), 9.05 - w * sin(t)), (C + r * sin(t), 9.05 + r * 1.1 * cos(t))], -.06, 'fierro_tq')
        h.moldura([(X1 + .1, 0, 8.57), (C, 0, 10.43), (X0 - .1, 0, 8.57)], (0, -1, 0), [(-.12, 0), (-.12, .1), (.04, .14), (.04, .24), (.18, .3), (.18, .44), (.3, .44), (.34, -.4)], p); h.pilastra((X1 - .42, 0), (X1 + .02, 0), 0, 4.7, .1, p, .8, .3, .05); arbotante(h, X1 - .5, 5.5, 1.15); zoclo(h, X0, X1 - .4, .78, p, puertas=[(D, 2.1), (O, 1.84)]); h.den = .5
        h.den = 1.; dibujo(h, 'agave', -37.5, 2.45, .42, -.03, 'rojo_tq')
        lados(h, X0, X1, 0, 20.6, 8.4, m, 'IDA'); h.den = .35; h.tapa(rect(X0, 0, X1, 20.6), 8.25, 'azotea_tq'); tejado(h, -40.6, 7., -32.2, 15.8, 10.4, 1.2, 'cal_tq', .1); h.den = 1.; [barra(h, (x, y, 8.25), (x, y, 10.45), .05, 'cal_tq') for x in (-40.5, -32.3) for y in (7.1, 15.7)]; [tinaco(h, x, 18.6, 8.25) for x in (-41.4, -39.9)]

# ---- lo que sigue al oriente hasta el jardín: la tienda de portada blanca y la casa de laja con su orilla azul ----
def casa_azul(h):
    X0, X1, Y, M, p = -59.2, -43., .8, -47.4, 'labrada_tq'
    with h.en(0, Y):
        x = -45.2; pano(h, M, X1, 0, 6.6, 'crema_m_tq', [V(x, .12, 1.7, 2.9, prof=.4, fondo='tabla_tq', hojas=2, filas=4, jamba='cal_tq'), V(x, 4.35, 1.2, 1.5, prof=.25, fondo='cristal_tq', jamba='cal_tq')]); marco(h, x, .12, 1.7, 2.9, 'cal_tq', an=.36, sal=.16); marco(h, x, 4.35, 1.2, 1.5, 'cal_tq', an=.2, sal=.1, cerrado=True); ventana(h, x, 4.35, 1.2, 1.5, .25, 2, 2); moldura(h, x - 1.5, x + 1.5, 3.42, .3, .3, 'cal_tq'); h.caja(x - 1.2, -.3, 0, x + 1.2, .4, .12, p); toldo(h, x - 1.35, x + 1.35, 4.3, 1.1, .5, 'azul_tq', falda=.22, orla=None); cornisa(h, [(M, 0), (X1, 0)], 6.45, .4, .3, 'cal_tq'); [h.pilastra((q - .16, 0), (q + .16, 0), 0, 6.45, .09, 'cal_tq', .5, .3, .05) for q in (M + .17, X1 - .17)]; zoclo(h, M + .3, X1 - .3, .6, p, puertas=[(x, 2.45)])
        Q = [-57.4, -54.6, -51.8, -49.]; pano(h, X0, M, 0, 7.3, 'laja_tq', [V(q, .1, 1.9, 2.7, prof=.35, jamba=p) for q in (Q[0], Q[1], Q[3])] + [V(Q[2], .1, 1.5, 2.8, prof=.35, fondo='madera_tq', hojas=2, filas=4, jamba=p)] + [V(q, 4.35, 1.2, 1.9, prof=.28, fondo='cristal_tq', jamba=p) for q in Q])
        for i, q in enumerate(Q):
            marco(h, q, 4.35, 1.2, 1.9, p, an=.22, sal=.1, cerrado=True); ventana(h, q, 4.35, 1.2, 1.9, .28, 2, 3); balcon(h, q - .95, q + .95, 4.3, .55, .9, .16, p, p, tipo='barras') if i % 2 else (h.caja(q - .7, -.3, 4.02, q + .7, 0, 4.2, 'barro_tq', base='barro_tq'), racimos(h, q, -.17, 4.32, .75, .22, .24, ('bugam_tq', 'hoja_tq')[i // 2], 40 + i, -.3))
            if i == 2: marco(h, q, .1, 1.5, 2.8, p, an=.26, sal=.12)
            else: marco(h, q, .1, 1.9, 2.7, p, an=.2, sal=.1); tienda(h, q - 1.15, q + 1.15, ('ropa', 'huaraches', '', 'barro')[i], 110 + i, .35, .1, 2.6, 1.4); toldo(h, q - 1.25, q + 1.25, 3.55, 1.2, .5, falda=.24)
        cornisa(h, [(X0, 20), (X0, 0), (M, 0)], 7.2, .5, .4, 'marino_tq', 2); zoclo(h, X0, M, .7, p, puertas=[(q, 2.35 if i != 2 else 2.05) for i, q in enumerate(Q)])
        with h.en(X0, 20, 0, -90), h.fino(.66): pano(h, 0, 20, 0, 7.3, 'laja_tq', [V(q, .1, 1.6, 2.7, prof=.3, fondo='tabla_tq', hojas=2, jamba=p) for q in (4.2, 12.)] + [V(q, .95, 1.5, 1.8, prof=.28, fondo='cristal_tq', jamba=p) for q in (8., 16.6)] + [V(q, 4.35, 1.2, 1.9, prof=.28, fondo='cristal_tq', jamba=p) for q in (4.2, 8., 12., 16.6)]); [marco(h, q, .1, 1.6, 2.7, p, an=.24, sal=.1) for q in (4.2, 12.)]; [(marco(h, q, .95, 1.5, 1.8, p, an=.2, sal=.1, cerrado=True), reja(h, q - .76, q + .76, .94, 2.77, -.1, .15)) for q in (8., 16.6)]; [(marco(h, q, 4.35, 1.2, 1.9, p, an=.22, sal=.1, cerrado=True), ventana(h, q, 4.35, 1.2, 1.9, .28, 2, 3)) for q in (4.2, 8., 12., 16.6)]; toldo(h, 15.4, 17.8, 3.3, 1.1, .5, falda=.24); zoclo(h, 0, 20, .7, p, puertas=[(4.2, 2.1), (12., 2.1)])
        lados(h, X0, M, 0, 20, 7.3, 'laja_tq', 'DA'); lados(h, M, X1, 0, 20, 6.7, 'crema_m_tq', 'A'); h.den = .35; h.tapa(rect(X0, 0, M, 20), 7.35, 'azotea_tq'); h.tapa(rect(M, 0, X1, 20), 6.7, 'losa_tq'); tejado(h, -52.4, 7.5, -45.3, 14.7, 9.6, 1.1, 'cal_tq', .1); h.den = 1.; [barra(h, (x, y, 7.), (x, y, 9.65), .05, 'cal_tq') for x in (-52.3, -45.4) for y in (7.6, 14.6)]; [tinaco(h, -57.6 + 1.5 * i, 17.8, 7.35) for i in range(2)]

# ---- piezas de las casas de la otra cuadra ----
def plano_(h, x, z, w, H, mat, an=.32, sal=.06, cerrado=False, y=0):   # marco liso y ancho, pintado
    a, b = x - w / 2, x + w / 2; C = [(a, y, z), (b, y, z), (b, y, z + H), (a, y, z + H)]; h.moldura(C if cerrado else C[1:] + C[:1], (0, -1, 0), [(-.01, 0), (-.01, sal), (an, sal), (an, 0)], mat, cerrada=cerrado)
@fina(0.6)
def concha(h, x, z, w, v, H, mat, y=0, k=12):
    """Toldo de media cúpula pegado al muro, con su fleco de banderitas."""
    R = w / 2; f = lambda e, o=0.: [[(x - (R - e) * cos(pi * i / k), y - (v - e) * sin(pi * i / k) * cos(pi / 2 * j / 4), z + (H - e) * sin(pi * i / k) * sin(pi / 2 * j / 4) - o) for i in range(k + 1)] for j in range(5)]
    A, B = f(0), f(.03, .01); h.malla(A, mat); h.malla([q[::-1] for q in B], mat); q = A[0]; b = [(a, c, d - .16) for a, c, d in q]; h.malla([b, q], mat, suave=False); h.malla([b[::-1], q[::-1]], mat, suave=False)
    for i in range(k): (a, c, d), (e, g, _) = q[i], q[i + 1]; m = ((a + e) / 2, (c + g) / 2, d - .4); t = ('rojo_tq', 'cal_tq', 'verde_tq', 'amar_tq', 'azul_tq')[i % 5]; h.plano([(a, c - .012, d - .15), m, (e, g - .012, d - .15)], t); h.plano([(e, g - .008, d - .15), m, (a, c - .008, d - .15)], t)
def pizarron(h, x, z, w, a, y=0, sem=1, borde='madera_tq'):   # pizarrón de menú: renglones de gis y flores pintadas en el marco, sin letras
    az = np.random.default_rng(sem); h.losa(rect(x - w / 2, z - a / 2, x + w / 2, z + a / 2), y - .04, y, borde, atras=False); P2(h, rect(x - w / 2 + .07, z - a / 2 + .07, x + w / 2 - .07, z + a / 2 - .07), y - .052, 'noche_tq'); n = int((a - .3) / .13)
    for i in range(n):
        l = (w - .3) * (.45 + .5 * az.random()); q = z + a / 2 - .24 - i * .13; P2(h, rect(x - l / 2, q - .022, x + l / 2, q + .022), y - .064, ('crema_tq', 'amar_tq', 'crema_tq', 'turq_tq')[i % 4])
    [h.disco(x + s * (w / 2 - .035), y - .054, z + a / 2 - .035 - (a - .07) * j / 5, .045, ('rosa_tq', 'amar_tq', 'rojo_tq')[(j + (s > 0)) % 3], 7) for s in (-1, 1) for j in range(6)]
def silla(h, mat='fierro_tq'): viga(h, -.2, .2, -.2, .2, .42, .455, mat); h.repite(lambda: h.tubo([(0, 0, 0), (0, 0, .44)], .014, mat, 3, False), [(-.18, -.18, 0), (.18, -.18, 0)]); h.repite(lambda: h.tubo([(0, .18, 0), (0, .22, .9)], .014, mat, 3, False), [(-.18, 0, 0), (.18, 0, 0)]); viga(h, -.18, .18, .185, .215, .6, .88, mat)
def mesas(h, P, mat='madera_tq', s='fierro_tq', d=.62):   # mesas cuadradas con dos sillas cada una; P: [(x, y, z)]
    for i, (x, y, z) in enumerate(P):
        q = z > .05; copia(h, ('mesa', mat, q), lambda: (viga(h, -.35, .35, -.35, .35, .7, .75, mat), h.tubo([(0, 0, 0), (0, 0, .72)], .035, 'fierro_tq', 4, False), h.torno([(.2, 0), (.2, .03), (0, .04)], 'fierro_tq', n=8)), x, y, z)
        for g in (90, -90): e = (i * 7 + g // 90) % 5 - 2; copia(h, ('silla', s, q, g), lambda: silla(h, s), x - g / 90 * (d + .03 * e), y + .03 * e, z, g + e * 5)
def floreo(h, P, mat='barro_tq', planta='flor', r=.07, alto=.12):   # macetitas de mesa
    h.repite(lambda: (h.torno([(r * .8, 0), (r, alto), (0, alto)], mat, n=6, filo=60), h.bulto(0, 0, alto + r, r * 1.3, r * 1.3, r * 1.1, 'bugam_tq' if planta == 'flor' else 'hoja_tq', 6, 3)), P)
def focos(h, P, r=.09, cae=.6):   # focos colgados
    h.repite(lambda: (h.bola(0, 0, 0, r, 'foco_tq', 7, 4), h.tubo([(0, 0, r), (0, 0, cae)], .008, 'fierro_tq', 3, False), h.torno([(r * .5, r * .7), (r * .4, r * 1.7)], 'fierro_tq', n=6)), P)
def reflector(h, x, z, y=0):   # campanita que baña el muro
    luz(h, x, y - .62, z + .3, (0, .5, -1), CA, 120, 150); h.tubo([(x, y, z - .06), (x, y - .1, z + .1), (x, y - .26, z + .12), (x, y - .32, z + .06)], .013, 'fierro_tq', 4, False); h.torno([(.1, -.09), (.085, -.02), (.05, .04), (.02, .07)], 'fierro_tq', x, y - .32, z, n=9, filo=60); h.tapa(redondo(x, y - .32, .088, 9), z - .07, 'foco_tq', abajo=True)
def dovelas(h, x, w, zs, an, sal, mat, z0=0., y=0, k=18):   # el arco de ladrillo: anillo y jambas
    R = w / 2; I = [(x - R, z0)] + [(x - R * cos(pi * i / k), zs + R * sin(pi * i / k)) for i in range(k + 1)] + [(x + R, z0)]; O = [(x - R - an, z0)] + [(x - (R + an) * cos(pi * i / k), zs + (R + an) * sin(pi * i / k)) for i in range(k + 1)] + [(x + R + an, z0)]
    L = [0.]
    for i in range(1, len(I)): L.append(L[-1] + (hypot(I[i][0] - I[i - 1][0], I[i][1] - I[i - 1][1]) + hypot(O[i][0] - O[i - 1][0], O[i][1] - O[i - 1][1])) / 2)
    f = lambda P, yy: [(a, yy, b) for a, b in P]; h.malla([f(I, y - sal), f(O, y - sal)], mat, m=lambda i, j, p: (L[j], i * an)); h.malla([f(O, y - sal), f(O, y)], mat, m=lambda i, j, p: (L[j], i * sal)); h.malla([f(I, y + .02), f(I, y - sal)], mat, m=lambda i, j, p: (L[j], i * sal))
def farolitos(h, P): h.repite(lambda: (h.torno([(.05, -.2), (.15, -.12), (.18, 0), (.15, .12), (.05, .2)], 'rojo_tq', n=9, filo=70), h.torno([(.181, -.035), (.184, .035)], 'oro_tq', n=9), h.torno([(.055, -.24), (.055, -.2)], 'oro_tq', n=6), h.torno([(.055, .2), (.055, .24)], 'oro_tq', n=6), h.tubo([(0, 0, .22), (0, 0, .5)], .006, 'fierro_tq', 3, False)), P)
def listones(h, x0, x1, z, y, sem=1, largo=.42):   # la hilera de listones verde, blanco y rojo
    n = int((x1 - x0) / .11); az = np.random.default_rng(sem); barra(h, (x0, y, z), (x1, y, z), .008)
    for k, c in enumerate(('verde_tq', 'cal_tq', 'rojo_tq')): h.repite(lambda: (h.plano([(-.035, 0, -largo), (.02, -.02, -largo + .04), (.035, 0, 0), (-.035, 0, 0)], c), h.plano([(.035, .004, 0), (.02, -.016, -largo + .04), (-.035, .004, -largo), (-.035, .004, 0)][::-1], c)), [(x0 + .11 * (i + .5), y - .012, z - .05 * az.random()) for i in range(n) if i % 3 == k])
def maniqui(h, x, y, z, g, falda, blusa_, sombrero_=True, e=1.):   # el maniquí de la puerta, con falda larga y sombrero
    with h.en(x, y, z, g, e):
        h.torno([(.3, .04), (.27, .3), (.2, .78), (.13, 1.02)], falda, n=9, filo=70); h.torno([(.296, .1), (.284, .2)], 'crema_tq', n=9); h.torno([(.13, 1.0), (.15, 1.14), (.17, 1.32), (.1, 1.45), (.045, 1.49), (.045, 1.6)], blusa_, n=9, filo=70, ex=.8); h.bulto(0, 0, 1.68, .085, .095, .12, 'lana_tq', 8, 5); h.torno([(.2, 0), (.2, .025), (0, .04)], 'fierro_tq', n=8)
        [h.tubo([(s * .15, 0, 1.36), (s * .22, -.02, 1.12), (s * .17, -.1, .95)], [.045, .036, .028], blusa_, 5, False) for s in (-1, 1)]
        if sombrero_: h.repite(lambda: sombrero(h, 'palma2_tq', falda), [(0, 0, 1.74)])
def palmera(h, x, y, alto, sem, k=22, L=1.7):   # palma de abanico alta
    h.tubo([(x, y, 0), (x + .1, y, alto * .5), (x + .05, y + .05, alto)], [.17, .13, .12], 'palma_tq', 7, False); penca(h, x + .05, y + .05, alto, L, k, .2, 'verde_h_tq', sem, .9, .9); penca(h, x + .05, y + .05, alto - .25, L * .8, k // 2, .18, 'palma2_tq', sem + 1, .2, .9)

# ---- la casa blanca del frontis curvo (N3), con la vuelta a la calle que cruza ----
def casa_frontis(h):
    A, B, m, p = -19., -6., 'cal_tq', 'azul_c_tq'; Q = [(-16.7, 1.6, .1, 3.0), (-13.1, 2.0, .95, 2.15), (-9.2, 2.0, .95, 2.15)]
    pano(h, A, B, 0, 5.0, m, [V(x, z, w, H, prof=.42, jamba=p) for x, w, z, H in Q]); [plano_(h, x, z, w, H, p, .3, .06, z > .5) for x, w, z, H in Q]
    zoclo(h, A, B, .55, p, sal=.05, puertas=[(Q[0][0], 2.2)]); tablero(h, -12.9, 4.21, 3.7, .86, ('jarro', 'agave', 'sol', 'agave', 'jarro'), 'cal_tq', p, 0, .07); [pizarron(h, x, 1.85, .95, 1.5, 0, i, 'turq_tq') for i, x in enumerate((-14.93, -11.2))]
    for x in (-13.1, -9.2): h.caja(x - 1.02, -.1, .9, x + 1.02, .42, .96, 'madera_tq', base='madera_tq'); floreo(h, [(x - .7 + .35 * i, .05, .96) for i in range(5)], 'barro_tq', 'flor', .09, .15); toldo(h, x - 1.35, x + 1.35, 3.72, 1.15, .42, 'arena_tq', falda=.2, orla='madera_tq')
    colgado(h, -6.75, 4.25, 1.15, 1.0, 1.25, ('ave',), fondo='cal_tq', c1='azul_c_tq'); reflector(h, -10.8, 4.75); reflector(h, -15., 4.75); linterna(h, -18.0, -.2, 2.7, 1.1, .2)
    h.barrido([(A, 0), (B, 0)], [(0, 0), (.09, .03), (.09, .14), (.17, .16), (.17, .27), (-.25, .3)], m, False, 4.86)
    # el comedor, que se ve desde las dos calles
    G, D = -18.7, 9.4; h.den = .45; cuarto(h, G, -6.42, .42, D, .1, 3.5, 'adentro_tq', 'piso_t_tq', 'madera_tq', 'D'); h.den = 1.
    mesas(h, [(x, y, .1) for x, y in ((-15.2, 1.6), (-12.9, 1.7), (-10.4, 1.5), (-8.3, 1.9), (-8.0, 4.0), (-10.6, 4.1), (-8.1, 6.3), (-13.4, 4.2))], 'tabla_tq', 'madera_tq'); focos(h, [(x, y, 2.55) for x, y in ((-15.2, 1.6), (-12.9, 1.7), (-10.4, 1.5), (-8.3, 1.9), (-8., 4.), (-8.1, 6.3), (-10.6, 4.1))], .12, .95)
    h.caja(-17.6, 7.6, .1, -11., 8.2, 1.15, 'azul_c_tq'); h.caja(-17.7, 7.5, 1.15, -10.9, 8.3, 1.22, 'madera_tq'); [(repisa(h, -17.4, -11.2, D, 1.7 + .5 * i), fila(h, lambda a, b: h.torno([(.04, 0), (.04, .16), (.015, .22), (.015, .28)], a, n=5, filo=60), -17.3, -11.3, D - .15, 1.7 + .5 * i, .24, 31 + i, 4)) for i in range(3)]
    # la vuelta: el frontis con su óvalo, el dintel de piedra y las dos palmas
    with h.en(B, 0, 0, 90), h.fino(.8):
        L, c, W = 18.2, 5.0, 4.6; P = [(0, 0), (L, 0), (L, 4.75), (10., 4.75), (10., 5.55)] + [(c + d, z) for d, z in ((4.0, 5.55), (3.3, 5.62), (2.75, 5.82), (2.3, 6.12), (1.8, 6.42), (1.2, 6.62), (.6, 6.71), (0, 6.74), (-.6, 6.71), (-1.2, 6.62), (-1.8, 6.42), (-2.3, 6.12), (-2.75, 5.82), (-3.3, 5.62), (-4.0, 5.55))] + [(0, 5.55)]
        X = 13.3; pano(h, 0, L, 0, 0, m, [V(c, .85, W, 2.3, prof=.45, jamba='cantera_tq'), V(c, 5.35, 1.15, 1.5, 'ovalo', n=22, prof=.22, fondo='cristal_tq', jamba=p), V(X, .1, 1.9, 3.0, prof=.4, fondo='oscuro_tq', jamba=p), V(16.7, 1.0, 1.1, 1.9, prof=.3, fondo='cristal_tq', jamba=p)], perfil=P)
        h.moldura([(c + .575 * cos(2 * pi * i / 24), 0, 5.35 + .75 * sin(2 * pi * i / 24)) for i in range(24)], (0, -1, 0), [(-.02, 0), (-.02, .08), (.05, .11), (.13, .11), (.17, .05), (.17, 0)], p, cerrada=True)
        T = [(u, z) for u, z in P[3:]]; h.moldura([(u, 0, z) for u, z in [(10.06, 4.8)] + T[1:-1] + [(-.06, 5.55)]], (0, -1, 0), [(-.13, 0), (-.13, .07), (-.02, .07), (-.02, .13), (.09, .16), (.13, .16), (.16, -.4)], m); h.barrido([(10., 0), (L, 0)], [(0, 0), (.09, .03), (.09, .14), (.17, .16), (.17, .27), (-.25, .3)], m, False, 4.62)
        az = np.random.default_rng(5); u = c - W / 2 - .35   # las piedras del dintel, cada una a su paño
        while u < c + W / 2 + .3: w = min(.5 + .45 * az.random(), c + W / 2 + .35 - u); [h.caja(u + .012, -.05 - .06 * az.random(), z0, u + w - .012, .05, z1 - .02, ('cantera_tq', 'arena_p_tq')[az.random() < .45], tapa=None, base='cantera_tq') for z0, z1 in (((3.15, 3.62), (3.62, 4.05)) if az.random() < .6 else ((3.15, 4.05),))]; u += w
        cornisa(h, vuelta(c - W / 2 - .55, c + W / 2 + .55), 4.05, .3, .3, 'cantera_tq', 2); h.caja(c - W / 2, -.12, .8, c + W / 2, .45, .9, p, base=p); [h.caja(c + s * (W / 2 + .17) - .17, -.06, 0, c + s * (W / 2 + .17) + .17, .02, 3.15, 'cantera_tq') for s in (-1, 1)]; concha(h, c, 2.72, 3.5, 1.05, .98, 'arena_tq'); floreo(h, [(c - 1.9 + .42 * i, .12, .9) for i in range(10)], 'cal_tq', 'mata', .09, .14)
        [macetero(h, c + s * 3.35, -.62, .42, 1.25, 'cal_tq', 'palma', 12 + s) for s in (-1, 1)]; plano_(h, X, .1, 1.9, 3.0, p, .5, .07); ventana(h, X, .1, 1.9, 3.0, .38, 2, 3, 'azul_c_tq', .08); toldo(h, X - 1.35, X + 1.35, 3.5, 1.15, .5, 'arena_tq', falda=.22, orla='madera_tq'); marco(h, 16.7, 1.0, 1.1, 1.9, p, an=.18, sal=.07, cerrado=True); reja(h, 16.12, 17.28, .98, 2.92, -.08, .14); zoclo(h, 9.9, L, .55, p, sal=.05, puertas=[(X, 2.9)]); linterna(h, 10.7, -.2, 2.5, 1.1, .2); reflector(h, .9, 5.1)
    h.plano([(B - .42, -.002, 4.8), (B, -.002, 4.8), (B, -.002, 5.5), (B - .42, -.002, 5.5)], m); h.plano([(B + f, -.062, z) for f, z in ((-.4, 5.42), (.07, 5.42), (.07, 5.53), (.13, 5.53), (.16, 5.64), (.16, 5.68), (-.4, 5.71))], m)
    h.den = .35; h.tapa(rect(A, 0, B, 18.2), 4.7, 'losa_tq'); lados(h, A, B, 0, 18.2, 4.95, m, 'IA')
    with h.en(B - .42, 0, 0, 90): h.plano([(10., 0, 4.7), (0, 0, 4.7), (0, 0, 5.55)] + [(u, 0, z) for u, z in T[1:-1]][::-1] + [(10., 0, 5.55)], m)   # el revés del frontis
    h.caja(-15.2, 9., 4.7, -10.2, 13.3, 5.35, 'cal_tq', tapa=False); h.tapa(rect(-15.2, 9., -10.2, 13.3), 5.35, 'cristal_tq'); [barra(h, (-15.2 + 1.25 * i, 9., 5.38), (-15.2 + 1.25 * i, 13.3, 5.38), .03, 'cal_tq', 3) for i in range(5)]; h.den = 1.

# ---- la casa azul claro del portón tallado (N2) ----
def casa_celeste(h):
    A, B, m, p = -31.5, -19., 'azul_p_tq', 'marfil_tq'; D = -28.75; W = [(-25.2, 2.7), (-21.55, 2.3)]
    pano(h, A, B, 0, 4.4, m, [V(D, .16, 1.6, 3.05, prof=.5, fondo='oscuro_tq', jamba=p)] + [V(x, .62, w, 2.5, prof=.36, jamba=p) for x, w in W])
    plano_(h, D, .16, 1.6, 3.05, p, .44, .08); tallada(h, D, .5, .16, 1.6, 3.05, 'tabla_c_tq', 'oro_tq', 4, .72); [h.tubo([(D + s * .76, .04, .16 + 2.95 * i / 14 ) for i in range(15)], [(.05, .034)[i % 2] for i in range(15)], 'tabla_c_tq', 5, False) for s in (-1, 1)]; h.caja(D - 1.25, -.34, 0, D + 1.25, .5, .16, 'labrada_tq')
    for i, (x, w) in enumerate(W):
        plano_(h, x, .62, w, 2.5, p, .36, .07, True); h.caja(x - w / 2 - .42, -.13, .5, x + w / 2 + .42, 0, .6, p, base=p); ventana(h, x, .62, w, 2.5, .3, 1, 1, 'carpin_tq', .06)
        with h.fino(.7): cuarto(h, x - w / 2, x + w / 2, .36, 1.9, .62, 3.12, 'arena_tq', 'tabla_tq')
        if i: h.figura(x - .55, 1.1, 1.05, 1.5, 'oro_tq', 0, 12, True, 'aureola', 5); h.torno([(.24, 0), (.24, .43), (0, .43)], 'cal_tq', x - .55, 1.1, .62, n=8); h.moldura([(x + .55 + .36 * cos(2 * pi * j / 18), 1.86, 2.1 + .5 * sin(2 * pi * j / 18)) for j in range(18)], (0, -1, 0), [(-.02, 0), (.02, .07), (.1, .05), (.14, 0)], 'oro_tq', cerrada=True); h.plano([(x + .55 + .36 * cos(2 * pi * j / 18), 1.85, 2.1 + .5 * sin(2 * pi * j / 18)) for j in range(18)], 'azul_p_tq')
        else: h.caja(x - 1.0, .8, .62, x + 1.0, 1.5, 1.25, 'cal_tq'); [h.torno([(.1, 0), (.2, .12), (.16, .4), (.07, .5), (.11, .6)], c, x + a, 1.15, 1.25, n=9, filo=60) for a, c in ((-.7, 'azul_tq'), (.0, 'oro_tq'), (.7, 'turq_tq'))]; h.moldura([(x + .8 * a, 1.86, 2.35 + .38 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, -1, 0), [(-.02, 0), (.02, .07), (.12, .05), (.16, 0)], 'oro_tq', cerrada=True); P2(h, rect(x - .8, 1.97, x + .8, 2.73), 1.85, 'vino_tq')
    [h.pilastra((a, 0), (a + .74, 0), 0, 4.1, .08, p, .62, .26, .05) for a in (A + .02, B - .76)]; zoclo(h, A + .76, B - .76, .5, p, sal=.045, puertas=[(D, 2.56)])
    h.barrido(vuelta(A, B), [(0, 0), (.09, .02), (.09, .2), (.03, .22)], p, False, 4.08); h.barrido([(A, 0), (B, 0)], [(.03, 0), (.03, .3)], 'gris_t_tq', False, 4.3); cornisa(h, vuelta(A, B), 4.6, .52, .34, p, 3, .25); h.repite(lambda: (h.caja(-.09, -.62, 0, .09, 0, .06, 'cantera_tq', base='cantera_tq'), h.caja(-.09, -.62, .06, -.05, 0, .14, 'cantera_tq'), h.caja(.05, -.62, .06, .09, 0, .14, 'cantera_tq')), [(x, 0, 4.36) for x in (-27., -23.4, -20.3)]); [reflector(h, x, 4.0) for x in (-26.9, -23.3)]; dibujo(h, 'sol', -26.98, 3.35, .5, -.03, 'oro_tq', 'oro_tq')
    # el medallón dorado que cuelga en la junta con la casa roja
    arbotante(h, A + .3, 4.25, 1.5, 0, .02)
    with h.en(A + .3, -.85, 3.42, 90):
        for g in (0, 180):
            with h.en(0, 0, 0, g): e = [(.42 * cos(2 * pi * i / 20), .5 * sin(2 * pi * i / 20)) for i in range(20)]; h.plano([(u, -.05, v) for u, v in e], 'azul_p_tq'); h.moldura([(u, -.03, v) for u, v in e], (0, -1, 0), [(-.03, 0), (0, .06), (.07, .07), (.13, 0)], 'oro_tq', cerrada=True); dibujo(h, 'flor', 0, 0, .5, -.06, 'oro_tq', 'crema_tq')
        h.repite(lambda: h.bulto(0, 0, 0, .085, .07, .075, 'oro_tq', 6, 4), [(.55 * cos(2 * pi * i / 14), 0, .63 * sin(2 * pi * i / 14)) for i in range(14)]); [(h.bulto(s * .36, 0, .66, .1, .09, .13, 'oro_tq', 7, 5), h.bola(s * .3, 0, .84, .075, 'oro_tq', 7, 5), h.bulto(s * .52, 0, .72, .15, .03, .08, 'oro_tq', 6, 4)) for s in (-1, 1)]
    h.den = .35; h.tapa(rect(A, 0, B, 21.), 4.9, 'azotea_tq'); lados(h, A, B, 0, 21., 5.0, m, 'IDA'); h.torno([(1.05, 0), (1.0, .4), (.72, .85), (.3, 1.1), (0, 1.15)], 'azotea_tq', -23.3, 12.3, 4.9, n=12); [h.plano([(x, 1.7, 5.05), (x + 1.55, 1.7, 5.05), (x + 1.55, 4.6, 5.75), (x, 4.6, 5.75)], 'panel_tq') for x in (-25.6, -23.95, -22.3)]; tinaco(h, -29.6, 9., 4.9); h.den = 1.

# ---- la casa roja del balcón corrido (N1): dos pisos ----
def casa_vino(h):
    A, B, m, p, Z = -45., -31.5, 'vino_tq', 'marfil_tq', 4.18; X = [-43.0, -39.8, -36.4, -33.15]; w = [1.35, 1.95, 1.95, 1.35]
    pano(h, A, B, 0, 7.55, m, [V(x, .1, a, 2.75, prof=.42, fondo=None if i in (1, 2) else 'oscuro_tq', jamba=p) for i, (x, a) in enumerate(zip(X, w))] + [V(x, Z + .04, 1.2, 2.35, prof=.32, fondo='cristal_tq', jamba=p) for x in X])
    for i, (x, a) in enumerate(zip(X, w)):
        plano_(h, x, .1, a, 2.75, p, .3, .06); plano_(h, x, Z + .04, 1.2, 2.35, p, .24, .06); ventana(h, x, Z + .04, 1.2, 2.35, .3, 2, 3, 'carpin_tq'); toldo(h, x - .95, x + .95, Z + 3.05, .95, .5, 'lienzo_tq', falda=.24, onda=.27, orla=None, rayas='crema_tq')
        if i in (1, 2): tienda(h, x - a / 2 - .2, x + a / 2 + .2, ('', 'plata', 'huaraches')[i], 150 + i, .42, .1, 2.75, 1.9)
        else: reja(h, x - a / 2, x + a / 2, .1, 2.85, .2, .13, trav=(.02, .34, .67, .98))
    h.barrido([(A + .06, 0), (A + .06, -1.0), (B - .06, -1.0), (B - .06, 0)], [(-.16, 0), (-.1, .02), (-.1, .08), (0, .12), (0, .26)], p, False, Z - .26, tapas=False); h.tapa(rect(A + .06, -1., B - .06, 0), Z, 'losa_tq'); h.tapa(rect(A + .22, -.84, B - .22, 0), Z - .26, p, abajo=True); barandal(h, [(A + .12, 0), (A + .12, -.94), (B - .12, -.94), (B - .12, 0)], Z, 1.0, 1.65, fino=0)
    farolitos(h, [(x, -.55, 3.4) for x in X]); colgado(h, -38.1, 2.95, .8, .8, 1.1, ('agave',), redonda=True, fondo='azul_c_tq', c1='amar_tq', c2='crema_tq', c3='crema_tq'); cornisa(h, vuelta(A, B), 7.4, .55, .36, p, 3); h.barrido([(A, 0), (B, 0)], [(0, 0), (.07, .02), (.07, .16), (0, .18)], p, False, 6.95); zoclo(h, A, B, .5, p, sal=.045, puertas=[(x, a + .6) for x, a in zip(X, w)])
    [(maceta(h, x, -.62, Z, .17, .28, planta=q, sem=70 + i)) for i, (x, q) in enumerate(((-44.3, 'flor'), (-41.4, 'helecho'), (-38.1, 'flor'), (-34.8, 'yuca'), (-32.1, 'flor')))]; [linterna(h, x, -.18, 2.45, .95, .18) for x in (-41.75, -34.75)]
    h.den = .35; h.tapa(rect(A, 0, B, 20.5), 7.5, 'azotea_tq'); lados(h, A, B, 0, 20.5, 7.6, m, 'IDA', 0); h.tapa(rect(-39.3, 9.7, -36., 20.4), 7.53, 'losa_tq'); tinaco(h, -43.6, 16., 7.5); tinaco(h, -42.1, 16., 7.5); h.den = 1.

# ---- la casa crema de pilastras rojas de la esquina (S3) ----
def casa_esquina(h):
    A, B, m, p, q = 2., 12.5, 'trigo_tq', 'oxido_tq', 'cantera_tq'; D = [(4.75, 1.2, 3.0), (7.35, .95, 2.45)]
    def pil(a, ca=True): h.caja(a - .06, -.17, 0, a + .76, 0, 1.05, q); h.caja(a, -.12, 1.05, a + .7, 0, 3.72, p); h.barrido([(a, 0), (a, -.12), (a + .7, -.12), (a + .7, 0)], [(0, 0), (.05, .02), (.05, .09), (.02, .11), (.03, .3), (.1, .42), (.16, .46), (.16, .58), (0, .6)], q, False, 3.7); h.repite(lambda: (h.bulto(0, 0, 0, .075, .05, .15, q, 6, 4), h.bulto(0, -.03, .14, .05, .05, .05, q, 6, 4)), [(a + .1 + .167 * i, -.17, 3.95) for i in range(4)])
    pano(h, A, B, 0, 5.4, m, [V(x, .1, w, H, prof=.38, fondo='tabla_tq', hojas=2, filas=5, jamba=q) for x, w, H in D] + [V(10.7, 1.15, 1.2, 1.7, prof=.3, fondo='cristal_tq', jamba=q)]); marco(h, D[0][0], .1, 1.2, 3.0, q, an=.24, sal=.1); marco(h, D[1][0], .1, .95, 2.45, q, an=.16, sal=.06); moldura(h, 6.6, 8.1, 2.75, .22, .3, q); marco(h, 10.7, 1.15, 1.2, 1.7, q, an=.16, sal=.07, cerrado=True); reja(h, 10.08, 11.32, 1.12, 2.88, -.09, .13); moldura(h, 9.9, 11.5, 3.12, .22, .28, q); [pil(a) for a in (2.0, 8.35)]
    tablero(h, 4.9, 3.72, 2.1, .62, ('ave', 'flor', 'ave'), 'cal_tq', 'fierro_tq', 0, .09); P2(h, rect(6.25, 1.5, 6.62, 1.95), -.02, 'azul_tq'); zoclo(h, 2.75, B, .62, p, sal=.05, puertas=[(D[0][0], 1.7), (D[1][0], 1.3), (8.7, .84)]); L = 27.5; E = [(A, L), (A, 0), (B, 0)]; h.barrido(E, [(0, 0), (.06, .02), (.06, .26), (0, .28)], p, False, 4.32); cornisa(h, E, 4.72, .5, .42, q, 3); h.barrido(E, [(-.1, 0), (-.1, .42), (-.35, .44)], m, False, 5.24); yerba(h, (2.6, -.26), (B, -.26), 5.24, .14, 8)
    with h.en(A, L, 0, -90), h.fino(.72):
        pano(h, 0, L, 0, 5.4, m, [V(x, .92, 2.2, 2.2, prof=.36, fondo='cristal_tq', jamba=q) for x in (23.6, 16.6, 5.2)] + [V(10.6, .1, 1.4, 3.0, prof=.38, fondo='tabla_tq', hojas=2, filas=5, jamba=q)]); [pil(a) for a in (L - .7, 19.6, 12.9, 7.1, .1)]
        for x in (23.6, 16.6, 5.2): ventana(h, x, .92, 2.2, 2.2, .36, 2, 2); h.caja(x - 1.25, -.34, .82, x + 1.25, 0, .92, q, base=q); reja(h, x - 1.16, x + 1.16, .92, 3.2, -.3, .125, trav=(.0, .5, 1.)); [barra(h, (x + s * 1.16, -.3, z), (x + s * 1.16, 0, z)) for s in (-1, 1) for z in (.93, 2.06, 3.2)]; h.repite(lambda: h.tubo([(0, 0, .92), (0, 0, 3.2)], .013, 'fierro_tq', 3, False), [(x + s * 1.16, y, 0) for s in (-1, 1) for y in (-.2, -.1)])
        marco(h, 10.6, .1, 1.4, 3.0, q, an=.24, sal=.1); moldura(h, 9.6, 11.6, 3.62, .24, .3, q); zoclo(h, .8, L - .7, .62, p, sal=.05, puertas=[(10.6, 1.9), (20., .84), (13.3, .84), (7.5, .84)]); P2(h, rect(25.75, 2.05, 26.5, 2.4), -.02, 'azul_tq'); linterna(h, 14.4, -.2, 2.6, 1.1, .2)
    h.den = .35; h.tapa(rect(A, 0, B, L), 5.4, 'azotea_tq'); lados(h, A, B, 0, L, 5.5, m, 'DA'); h.caja(6.5, 8.6, 5.4, B, 20., 6.3, 'cal_tq'); tinaco(h, 3.7, 14., 5.4); h.den = 1.

# ---- la casa del arco de ladrillo y el pulpo (S2) ----
def sarta(h, x, y, z0, z1, sem=1):
    """Una sarta de chiles secos, colgada de su mecate."""
    az = np.random.default_rng(sem); barra(h, (x, y - .05, z0 + .1), (x, y - .05, z1 + .3), .012, 'palma2_tq', 3); n = int((z1 - z0) / .085)
    for i in range(n):
        for j in range(5):
            q = ('rojo_tq', 'pulpo_tq')[az.random() < .35]; copia(h, ('chile', q), lambda: h.tubo([(0, -.02, .02), (0, -.09, -.01), (0, -.135, -.09), (0, -.12, -.19)], [.012, .03, .024, .003], q, 4, False), x, y - .05, z0 + .2 + .085 * (i + .5 * az.random()), 72 * j + 30 * i + 20 * az.random(), .85 + .3 * az.random())
def sol_barro(h, x, z, r, y=0):
    """El sol de barro de la pared: rayos, cara redonda y sus facciones."""
    for i in range(16): a, k = 2 * pi * i / 16, (1., .8)[i % 2]; q = [(r * .62 * cos(a - .17), r * .62 * sin(a - .17)), (r * k * cos(a), r * k * sin(a)), (r * .62 * cos(a + .17), r * .62 * sin(a + .17))]; h.losa([(x + u, z + v) for u, v in q], y - .05, y, ('oro_tq', 'barro_tq')[i % 2], atras=False)
    c = lambda q, d: [(x + q * cos(2 * pi * i / 24), y - d, z + q * sin(2 * pi * i / 24)) for i in range(25)]; h.malla([c(r * .66, 0), c(r * .66, .08), c(r * .58, .13), c(r * .3, .19), c(.004, .205)], 'barro_tq', cerrada=True)
    for s in (-1, 1): h.bulto(x + s * r * .24, y - .175, z + r * .13, r * .1, .03, r * .055, 'cal_tq', 9, 4); h.bulto(x + s * r * .24, y - .2, z + r * .13, r * .045, .016, r * .05, 'fierro_tq', 7, 3); h.tubo([(x + s * r * .12, y - .19, z + r * .23), (x + s * r * .25, y - .185, z + r * .29), (x + s * r * .38, y - .165, z + r * .22)], r * .022, 'oro_tq', 4)
    h.tubo([(x, y - .19, z + r * .16), (x, y - .235, z - r * .06), (x, y - .2, z - r * .1)], [r * .03, r * .055, r * .03], 'barro_tq', 5); h.bulto(x, y - .185, z - r * .24, r * .15, .03, r * .05, 'rojo_tq', 9, 4)
def casa_arco(h):
    A, B, m, q = 12.5, 25., 'calido_tq', 'cantera_tq'; a, b, d = 15.35, 19.35, 22.85
    pano(h, A, B, 0, 5.2, m, [V(a, .02, 2.8, 3.72, 'arco', n=18, prof=.45, jamba='ladrillo_tq'), V(b, .02, 1.5, 2.75, 'arco', n=14, prof=.4, fondo='oscuro_tq', jamba='ladrillo_tq'), V(d, .06, 1.6, 2.6, prof=.4, jamba='tabla_tq')]); dovelas(h, a, 2.8, 2.34, .44, .07, 'ladrillo_tq', .0, k=18); dovelas(h, b, 1.5, 2.02, .34, .06, 'ladrillo_tq', .0, k=14)
    # el medio punto de hierro y sus dos hojas abiertas
    z = 2.34; [barra(h, (a, .25, z), (a + 1.38 * cos(pi * i / 10), .25, z + 1.38 * sin(pi * i / 10)), .014) for i in range(1, 10)]; [h.tubo([(a + r * cos(pi * i / 14), .25, z + r * sin(pi * i / 14)) for i in range(15)], .016, 'fierro_tq', 3, False) for r in (.5, .95, 1.36)]; barra(h, (a - 1.4, .25, z), (a + 1.4, .25, z), .026)
    for x, g, u in ((a - 1.36, -90, -1.25), (a + 1.36, 90, 0)):
        with h.en(x, .3, 0, g): reja(h, u, u + 1.25, .06, 2.3, 0, .125, trav=(.0, .36, 1.))
    tienda(h, a - 1.5, a + 1.5, 'ropa', 171, .45, .02, 3.5, 2.6); [maniqui(h, x, y, .02, g, f, c, s) for x, y, g, f, c, s in ((a - 1.05, -.22, -15, 'cal_tq', 'turq_tq', True), (a + 1.72, -.32, 20, 'cal_tq', 'rojo_tq', True), (a + .55, .9, 5, 'verde_tq', 'rojo_tq', True))]
    with h.en(b, .3, 0): reja(h, -.74, .74, .02, 2.0, 0, .12, trav=(.0, .45, 1.)); [barra(h, (0, 0, 2.02), (.74 * cos(pi * i / 6), 0, 2.02 + .74 * sin(pi * i / 6)), .012) for i in range(1, 6)]
    with h.fino(.5): cuarto(h, d - .8, d + .8, .4, 2.6, .06, 2.66, 'tabla_tq', 'tabla_tq', 'tabla_tq')
    focos(h, [(d, 1.2, 2.0)], .1, .6); fila(h, lambda c, e: jarro(h, c, e, 1.5), d - .6, d + .6, 2.35, 1.2, .36, 9); repisa(h, d - .75, d + .75, 2.6, 1.2); sarta(h, d - 1.06, 0, .75, 2.55, 3); sarta(h, d + 1.06, 0, .75, 2.55, 4); sol_barro(h, d, 3.62, .72); colgado(h, 17.6, 3.95, .95, .8, 1.3, ('corazon',), fondo='rosa_tq', c1='cal_tq', c2='amar_tq'); colgado(h, 20.95, 4.0, .8, .8, 1.15, ('flor',), redonda=True, fondo='azul_tq', c1='amar_tq', c2='naran_tq'); [reflector(h, x, 4.35) for x in (13.6, 19.4)]; dibujo(h, 'agave', a, 4.38, .5, -.02, 'azul_tq', 'azul_tq', 'azul_tq')
    [barra(h, (17.15 + .16 * i, -.02, 2.7), (17.15 + .16 * i, -.05, 2.35 - .12 * (i % 3)), .005) for i in range(5)]; h.repite(lambda: h.torno([(.015, .1), (.05, .06), (.075, 0)], 'oro_tq', n=6, filo=60), [(17.15 + .16 * i, -.05, 2.25 - .12 * (i % 3)) for i in range(5)]); zoclo(h, A, B, .3, 'labrada_tq', sal=.05, puertas=[(a, 3.7), (b, 2.2), (d, 2.2)])
    E = vuelta(A, B); h.barrido(E, [(0, 0), (.08, .03), (.08, .16), (0, .18)], q, False, 4.78); cornisa(h, E, 5.02, .5, .42, q, 3); h.repite(lambda: h.torno([(.02, -.13), (.05, -.07), (.03, 0)], q, n=5, filo=70), [(A + .25 + .34 * i, -.1, 4.8) for i in range(36)]); yerba(h, (A + .2, -.3), (B - .2, -.3), 5.52, .16, 12)
    h.den = .35; h.tapa(rect(A, 0, B, 27.5), 5.4, 'azotea_tq'); lados(h, A, B, 0, 27.5, 5.5, m, 'IDA'); h.caja(A, 8.6, 5.4, 19., 20., 6.3, 'cal_tq'); h.caja(19.4, 5.2, 5.4, 23.6, 15.5, 5.7, 'duela_tq'); tinaco(h, 23.4, 18., 5.4); h.den = 1.

# ---- la casa de cantera oscura con sus rejas y su enredadera (S1): dos pisos ----
def casa_cantera(h):
    A, B, q, y1 = 25., 45., 'parda_tq', 'yeso_tq'; X = [27.3, 30.6, 33.9, 37.2, 40.5, 43.4]; D = X[2]
    pano(h, A, B, 0, 4.35, 'arena_p_tq', [V(x, .55 if x != D else .1, 1.7, 2.95 if x != D else 3.35, prof=.45, fondo='cristal_tq' if x != D else None, jamba='postigo_tq') for x in X]); pano(h, A, B, 4.35, 7.7, y1, [V(x, 4.75, 1.15, 2.05, prof=.3, fondo='cristal_tq', jamba=q) for x in X])
    for i, x in enumerate(X):
        a = x - 1.65 if i < 5 else x - 1.45; h.pilastra((a - .3, 0), (a + .3, 0), 0, 3.75, .16, q, .7, .34, .07); cornisa(h, vuelta(a - .62, a + .62, 0, .1), 3.76, .5, .34, q, 3); marco(h, x, 4.75, 1.15, 2.05, q, an=.2, sal=.09, cerrado=True); ventana(h, x, 4.75, 1.15, 2.05, .3, 2, 3)
        if x != D: ventana(h, x, .55, 1.7, 2.95, .42, 2, 4, 'postigo_tq', .07); reja(h, x - .9, x + .9, .5, 3.55, -.08, .125, trav=(.0, .3, .72, 1.)); [h.torno([(.0, 0), (.03, .05), (0, .16)], 'fierro_tq', x - .9 + .225 * j, -.08, 3.55, n=4) for j in range(9)]
        listones(h, x - .95, x + .95, 3.42, -.2, 20 + i)
    a = B - .32; h.pilastra((a - .3, 0), (a + .3, 0), 0, 3.75, .16, q, .7, .34, .07); cornisa(h, vuelta(a - .62, a + .3, 0, .1), 3.76, .5, .34, q, 3); tienda(h, D - 1.1, D + 1.1, 'barro', 190, .45, .1, 3.3, 2.2); zoclo(h, A + .3, B - .3, .5, q, sal=.09, puertas=[(D, 1.9)] + [(x, .6) for x in [t - 1.65 for t in X[1:5]] + [X[5] - 1.45]])
    # el balcón con su bugambilia, el toldo grande y la corona café
    balcon(h, 25.7, 32.2, 4.7, .85, .95, .24, q, q, tipo='barras'); racimos(h, 29., -.82, 5.0, 3.1, .25, .42, 'hoja_tq', 81, -.9); racimos(h, 29., -.9, 4.8, 2.9, .3, .55, 'bugam_tq', 82, -1., False); racimos(h, 25.35, -.35, 6.2, .32, .28, 1.5, 'hoja_tq', 83, -.9); [racimos(h, 25.32 + .1 * s, -.52, 5.35 + .55 * i, .2, .12, .2, 'rojo_tq', 84 + i, -.7) for i, s in enumerate((1, -1, 1))]
    toldo(h, 33.0, 42.2, 4.45, 2.7, 1.05, 'noche_tq', falda=.3, orla=None, onda=.4, brazos=False); [barra(h, (x, -.05, 3.35), (x, -2.62, 3.36), .03, 'cal_tq') for x in (33.1, 36.1, 39.1, 42.1)]; barra(h, (33., -2.68, 3.39), (42.2, -2.68, 3.39), .035, 'cal_tq'); balcon(h, 36., 41.7, 4.7, .6, .9, .2, q, q, tipo='barras'); cornisa(h, vuelta(A, B), 7.55, .4, .3, q, 2); linterna(h, 25.45, -.32, 2.6, 1.3, .32); [linterna(h, x, -.3, 2.55, 1.1, .3) for x in (32.25, 35.55)]
    h.den = .35; h.tapa(rect(A, 0, B, 8.), 7.6, 'losa_tq'); lados(h, A, B, 0, 8., 7.7, y1, 'IDA'); h.caja(35., 8., 0, B, 24., 5.2, y1, tapa='losa_tq'); h.caja(A, 8., 0, 26.2, 24., 5.0, y1, tapa='losa_tq'); h.tapa(rect(26.2, 8., 35., 24.), .05, 'barro_tq'); [barra(h, (x, y, 7.6), (x, y, 9.7), .045, 'cal_tq') for x in (25.4, 33.4, 41.4) for y in (3.4, 7.6)]; h.caja(25.1, 3.1, 9.7, 41.7, 7.9, 9.76, 'cal_tq', base='cal_tq'); h.repite(lambda: h.plano([(0, 3.0, 9.78), (.48, 3.0, 9.78), (.48, 8.0, 9.78), (0, 8.0, 9.78)], 'lamina_tq'), [(25.05 + .52 * i, 0, .045 * (i % 2)) for i in range(32)]); h.torno([(4.1, 5.9), (2.2, 7.1), (.1, 7.6)], 'toldo_tq', 31., 17., n=14); barra(h, (31., 17., 0), (31., 17., 7.6), .07, 'cal_tq'); h.den = 1.

# ---- lo que hay en la calle: pegado a los muros, a no más de 1.4 m; el centro queda libre para caminar ----
def parasol(h, x, y, r=1.1, H=2.55, mat='toldo_tq', n=8, g=0, sillas_='fierro_tq', mesa='madera_tq'): copia(h, ('parasol', mat, n, r, sillas_), lambda: (sombrilla(h, 0, 0, 0, r, H, mat, n, .18, 45 if n == 4 else 0), mesas(h, [(0, 0, 0)], mesa, sillas_), floreo(h, [(.2, -.1, .75)], 'azul_tq', 'flor', .05, .1)), x, y, 0, g)
def seto(h, x0, x1, y, sem=1):   # filodendros en jardineras oscuras
    n = max(1, round((x1 - x0) / 1.35)); w = (x1 - x0) / n; h.repite(lambda: (h.prisma(rect(-w / 2 + .04, -.24, w / 2 - .04, .24), 0, .44, 'noche_tq', tapa='tierra'), h.barrido(rect(-w / 2 + .04, -.24, w / 2 - .04, .24), [(0, 0), (.025, 0), (.025, .05), (0, .05)], 'noche_tq', True, .4)), [(x0 + w * (i + .5), y, 0) for i in range(n)])
    for i in range(n * 2): u = x0 + w * (i + .5) / 2; penca(h, u, y, .42, .98, 9, .2, ('verde_h_tq', 'verde_o_tq')[i % 3 == 1], sem + i, 1.05, .62)
def perchero(h, x, y, g, sem=1, l=1.5):   # los vestidos de la puerta, en su tubo
    with h.en(x, y, 0, g): [barra(h, (s * l / 2, 0, 0), (s * l / 2, 0, 1.75), .018) for s in (-1, 1)]; barra(h, (-l / 2, 0, 1.75), (l / 2, 0, 1.75), .018); [barra(h, (s * l / 2, -.28, .02), (s * l / 2, .28, .02), .02) for s in (-1, 1)]; fila(h, lambda a, b: blusa(h, a, b), -l / 2 + .1, l / 2 - .1, 0, 1.0, .34, sem, 4)
def atril(h, x, y, g):   # el mueble blanco de la entrada y la carta en su marco
    with h.en(x, y, 0, g): h.caja(-.32, -.22, 0, .32, .22, 1.0, 'cal_tq', tapa=False); h.plano([(-.38, -.28, .98), (.38, -.28, .98), (.38, .28, 1.14), (-.38, .28, 1.14)], 'cal_tq'); h.plano([(-.28, -.18, 1.02), (.28, -.18, 1.02), (.28, .18, 1.125), (-.28, .18, 1.125)], 'noche_tq'); P2(h, rect(-.24, .14, .24, .86), -.232, 'azul_c_tq'); dibujo(h, 'flor', 0, .5, .42, -.244, 'cal_tq', 'amar_tq')
    with h.en(x + .95, y + .1, 0, g): [barra(h, (s * .3, 0, 0), (s * .3, 0, 1.75), .02, 'madera_tq') for s in (-1, 1)]; pizarron(h, 0, 1.18, .66, 1.05, 0, 4, 'madera_tq')
def arcangel(h, x, y, g=0):
    """El arcángel de bronce con su espada y su balanza, sobre un cubo de cantera en bruto."""
    m = 'bronce_tq'; az = np.random.default_rng(3)
    with h.en(x, y, 0, g):
        h.prisma([(-.56, -.5), (.02, -.56), (.58, -.48), (.55, .5), (-.54, .52)], 0, 1.08, 'cantera_tq'); h.prisma([(-.4, -.36), (.41, -.38), (.4, .37), (-.39, .36)], 1.08, 1.2, 'cantera_tq'); h.figura(0, 0, 1.2, 1.72, m, 0, 14, False, 'casco', 6, 1.05); h.tubo([(.2, 0, 2.56), (.42, -.12, 2.42), (.52, -.34, 2.5)], [.075, .06, .04], m, 6); h.tubo([(-.2, 0, 2.56), (-.44, -.04, 2.72), (-.5, -.14, 3.02)], [.075, .06, .04], m, 6)
        h.tubo([(-.5, -.14, 2.98), (-.54, -.2, 3.86)], [.028, .008], m, 4); barra(h, (-.66, -.15, 3.1), (-.36, -.15, 3.1), .02, m); barra(h, (.52, -.34, 2.5), (.52, -.34, 2.62), .012, m); barra(h, (.26, -.34, 2.62), (.78, -.34, 2.62), .014, m)
        for s in (-1, 1):
            u = .52 + s * .26; [barra(h, (u, -.34, 2.62), (u + .11 * cos(t), -.34 + .11 * sin(t), 2.22), .005, m, 3) for t in (0, 2.1, 4.2)]; h.torno([(0, 0), (.09, .02), (.13, .06)], m, u, -.34, 2.18, n=8)
            with h.en(s * .1, .13, 0, -s * 24):
                for i, (e, yy) in enumerate(((1., .07), (.8, .035), (.58, .0))): h.losa([(s * a, 2.62 + (b - 2.62) * e) for a, b in (((.0, 1.78), (.24 * e, 1.5), (.36 * e, 1.62), (.5 * e, 1.56), (.6 * e, 1.78), (.74 * e, 1.8), (.8 * e, 2.1), (.94 * e, 2.24), (.92 * e, 2.62), (1.0 * e, 2.86), (.8 * e, 3.3), (.5 * e, 3.18), (.2 * e, 2.86), (.0, 2.6)))[::s]], yy, yy + .03, m)
def musico(h, x, y, g=0):
    """La banca curva de piedra clara y el músico de bronce, sentado bajo su sombrero."""
    m = 'bronce_tq'; A = [radians(-52 + 104 * i / 10) for i in range(11)]
    with h.en(x, y, 0, g):
        f = lambda r: [(r * sin(a), 1.75 - r * cos(a)) for a in A]; h.prisma(f(1.75) + f(1.3)[::-1], .34, .46, 'losa_tq', base='losa_tq'); h.prisma(f(1.66) + f(1.38)[::-1], 0, .34, 'concreto_tq', tapa=False)
        with h.en(-.35, .24, .46, -10):
            h.torno([(.2, 0), (.19, .12), (.17, .32), (.2, .5), (.12, .6), (.06, .63), (.06, .68)], m, n=9, ex=.75); h.bulto(0, -.01, .78, .1, .11, .13, m, 9, 6); h.torno([(.46, .1), (.42, .04), (.2, .0), (.13, .05), (.1, .26), (.05, .31), (0, .32)], m, 0, 0, .84, n=14, filo=60)
            [h.tubo([(q * .1, -.06, .08), (q * .16, -.48, .1), (q * .17, -.5, -.4), (q * .17, -.62, -.43)], [.085, .07, .05, .05], m, 6) for q in (-1, 1)]; h.tubo([(-.19, 0, .52), (-.3, -.16, .3), (-.12, -.3, .22)], [.06, .05, .035], m, 6); h.tubo([(.19, 0, .52), (.36, -.18, .4), (.42, -.3, .42)], [.06, .05, .035], m, 6)
            with h.en(-.04, -.3, .22): h.tubo([(-.16, 0, -.02), (0, .0, .03), (.12, 0, .06)], [.17, .11, .15], m, 8); barra(h, (.1, -.02, .06), (.56, -.04, .24), .024, m); h.caja(.53, -.07, .22, .66, -.03, .3, m, base=m)
def arco_flores(h, x, w=2.62, H=4.3, sem=6):
    """El arco que cruza la entrada: varas secas retorcidas que suben de cada pie y se enciman arriba, con manojos de cempasúchil, bugambilia y flores crema por las dos caras. Los pies quedan fuera del paso."""
    az = np.random.default_rng(sem); t = np.linspace(0, pi, 240); c = np.cos(t); C = np.stack([0 * t + x, -w * np.sign(c) * abs(c) ** .5, H * np.sin(t) ** .5], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L /= L[-1]; X = np.array((1., 0, 0)); en = lambda s: np.array([np.interp(s, L, C[:, i]) for i in range(3)])
    def eje(s): d = en(min(1., s + .02)) - en(max(0., s - .02)); d /= np.linalg.norm(d); return en(s), d, np.array((0., -d[2], d[1]))   # punto, avance y afuera
    for i in range(22):   # la mitad de cada pie; las gruesas, por dentro
        g, v, r0, f = az.random() * 6.283, (3. + 4. * az.random()) * (1 if az.random() > .5 else -1), .1 + .3 * az.random() ** .7, .5 + .2 * az.random(); e = (1.1 if r0 < .24 else .7) * (.8 + .4 * az.random()); P = []
        for j in range(11): s = f * j / 10; p, d, n = eje(s if i % 2 else 1 - s); q = r0 * (1 + .25 * sin(2.6 * j + g)); P.append(tuple(p + n * q * cos(g + v * s) + X * q * sin(g + v * s)))
        h.tubo(P, [e * (.07 - .0048 * j) for j in range(11)], 'rama_tq', 5, False)
    for i in range(84):   # varitas que se salen del haz
        p, d, n = eje(.03 + .94 * az.random()); g = az.random() * 6.283; o = n * cos(g) + X * sin(g); l = .25 + .4 * az.random(); a = p + o * .2; b = a + (o + d * (az.random() - .5) * 2.2) * l * .55; h.tubo([tuple(a), tuple(b), tuple(b + (o * (.2 + az.random()) + d * (az.random() - .5) * 1.4) * l * .5)], [.02, .013, .005], 'rama_tq', 3, False)
    for i in range(52):   # los manojos, de un color cada uno
        s = .05 + .9 * (i + .6 * az.random()) / 52; p, d, n = eje(s); g = 1.9 * (az.random() - .5); u = X * (1 if i % 2 else -1) * cos(g) + n * sin(g); q = np.cross(u, d); m = ('amar_tq', 'bugam_tq', 'crema_tq', 'naran_tq', 'bugam_tq', 'amar_tq', 'bugam_tq', 'crema_tq', 'naran_tq')[(i * 5 // 2) % 9]; o = p + u * .4
        for k in range(6):
            if m == 'bugam_tq': a, b = .125 * (k - 2.5), .06 * (az.random() - .5) + .05 * sin(1.7 * k)
            else: a, b = (.13 * cos(1.257 * k), .13 * sin(1.257 * k)) if k < 5 else (0., 0.)
            v = u + (d * a + q * b) * 2.2 + (0, 0, .15); brota(h, {'bugam_tq': _bugam, 'crema_tq': _rosa}.get(m, _cempa), m, o + d * a + q * b + u * (.05 * az.random() + (.05 if k == 5 else 0)), v / np.linalg.norm(v), 1. + .4 * az.random())
        petalos(h, o - u * .04, u, 3, 1.25, .2, .27, 'hoja_tq', i)
def alada(h, x, y):   # la figura de bronce con alas, en su base negra de ocho lados
    c = lambda r, a0=pi / 8: [(x + r * cos(a0 + pi * i / 4), y + r * sin(a0 + pi * i / 4)) for i in range(8)]; h.prisma(c(.42), 0, .12, 'negra_tq'); h.prisma(c(.33), .12, .86, 'negra_tq'); h.prisma(c(.4), .86, .94, 'negra_tq', base='negra_tq'); h.figura(x, y, .94, 1.3, 'bronce_tq', 0, 12, True, None, 5); [h.losa([(x + s * a, .94 + b) for a, b in ((.04, .86), (.3, .5), (.5, .62), (.62, .9), (.56, 1.3), (.3, 1.42), (.04, 1.06))[::s]], y + .1, y + .13, 'bronce_tq') for s in (-1, 1)]
def alcorque(h, x, y, a=.62, b=.47): h.prisma(rect(x - a, y - a, x + a, y + a), 0, .1, 'labrada_tq', tapa=False); h.tapa(rect(x - a, y - a, x + a, y + a), .1, 'labrada_tq', [rect(x - b, y - b, x + b, y + b)]); h.prisma(rect(x - b, y - b, x + b, y + b)[::-1], .05, .1, 'labrada_tq', tapa=False); h.tapa(rect(x - b, y - b, x + b, y + b), .055, 'tierra')
def calle_norte(h):
    # frente a la casa naranja
    for i, (x, l, a) in enumerate(((3.3, 1.5, 2.9), (6.9, 1.4, 2.6), (15.75, 1.4, 2.75), (22.5, 1.5, 2.95), (29.9, 1.4, 2.7), (38.9, 1.5, 2.6))): arriate(h, x, -.72, l, 0, .6, .62, a, 300 + i)
    for i, (x, y, r, a, m, q) in enumerate(((1.5, -.2, .22, .4, 'barro_tq', 'yuca'), (5.5, .02, .24, .42, 'barro_tq', 'yuca'), (8.35, -.1, .22, .36, 'azul_tq', 'mata'), (12.7, -.1, .24, .44, 'barro_tq', 'yuca'), (12.35, -.5, .17, .28, 'barro_tq', 'helecho'), (16.95, -.35, .2, .34, 'cal_tq', 'flor'), (18.45, .0, .23, .42, 'barro_tq', 'yuca'), (21.55, -.1, .22, .4, 'barro_tq', 'helecho'), (25.3, -.0, .2, .36, 'turq_tq', 'flor'), (28.55, .02, .23, .42, 'barro_tq', 'yuca'), (34.75, .3, .24, .5, 'cal_tq', 'mata'), (37.45, .4, .24, .5, 'cal_tq', 'mata'))): maceta(h, x, y, 0, r, a, m, q, 320 + i)
    bici(h, 13.95, -.62, 6); sombrilla(h, 10.3, -1.0, 0, 1.2, 2.6, 'toldo_tq'); atril(h, 9.35, -.75, 0); caballete(h, 19.95, -.75, 14, 'cal_tq'); perchero(h, 26.5, -.55, 0, 5); llama(h, 28.0, -.95, 200); abanicos(h, 32.6, -.5); banca(h, 38.95, .72, 0, 1.5); macetero(h, 1.0, 6.4, .3, .62, 'barro_tq', 'mata', 41); macetero(h, .95, 9.6, .3, .62, 'cal_tq', 'palma', 42)
    # la esquina del jardín: mesas bajo sombrillas cuadradas, en las dos caras del torreón
    [parasol(h, x, y, 1.3, 2.6, 'cal_tq', 4, g, 'madera_tq', 'tabla_tq') for x, y, g in ((45.0, -.55, 0), (47.75, 1.3, 90), (47.75, 6.1, 92), (47.75, 9.6, 88))]; arriate(h, 41.0, .25, 1.1, 0, .6, .6, 2.5, 311); arriate(h, 47.3, 3.7, 1.2, 90, .6, .6, 2.6, 312); macetero(h, 46.95, 7.9, .32, .66, 'barro_tq', 'mata', 43)
    # la otra cuadra: las mesas de la casa del frontis, las esculturas y las macetas
    [parasol(h, x, -.98, 1.1, 2.5, 'toldo_tq', 8, g) for x, g in ((-14.55, 5), (-11.1, -6), (-7.95, 3))]; alada(h, -6.45, -.55); h.torno([(.17, 0), (.13, .3), (.14, 1.0), (.1, 1.5), (.12, 1.9), (0, 1.95)], 'tronco', -18.55, -.45, n=8); arcangel(h, -23.42, -.72); maceta(h, -27.35, -.35, 0, .26, .5, 'cal_tq', 'mata', 340); maceta(h, -30.2, -.3, 0, .26, .5, 'cal_tq', 'mata', 341); h.prisma(rect(-20.35, -1.25, -19.25, -.35), 0, .16, 'labrada_tq', tapa='tierra'); [racimos(h, x, y, .2, .15, .15, .13) for x, y in ((-20.1, -1.), (-19.45, -.62), (-19.5, -1.05))]; az = np.random.default_rng(7)
    for i in range(9): a = 2.4 * i; c = .45 + .3 * az.random(); h.tubo(suave([(-19.8, -.8, .1), (-19.8 + .1 * cos(a), -.8 + .1 * sin(a), .7), (-19.8 + c * .7 * cos(a), -.8 + c * .7 * sin(a), 1.25 + .3 * az.random()), (-19.8 + c * cos(a + .5), -.8 + c * sin(a + .5), 1.7 + .5 * az.random())], 2), [.035, .032, .028, .024, .02, .014, .006], 'palma2_tq', 4, False)
    [macetero(h, x, -.42, .3, .72, m, q, 44 + i) for i, (x, m, q) in enumerate(((-41.45, 'barro_tq', 'mata'), (-38.1, 'cal_tq', 'palma'), (-34.75, 'barro_tq', 'mata'), (-31.9, 'cal_tq', 'mata')))]; caballete(h, -42.0, -1.0, -20, 'crema_tq'); perchero(h, -36.0, -1.05, 0, 9, 1.3); banca(h, -44.2, -.08, 0, 1.2)
def calle_sur(h):
    # la casa blanca: el farol, la banca y las macetas; de -27 a -20 queda libre para los puestos
    poste(h, -29.4, -.95); banca(h, -28.45, -.12, 0, 1.6); poste(h, -11.0, -.95); [macetero(h, x, -.42, .34, .78, 'barro_tq', q, 60 + i) for i, (x, q) in enumerate(((-19.65, 'palma'), (-16.3, 'palma'), (-6.7, 'mata')))]; [maceta(h, x, -.36, 0, .26, .46, m, q, 350 + i) for i, (x, m, q) in enumerate(((-15.0, 'barro_tq', 'flor'), (-11.6, 'azul_tq', 'yuca'), (-10.2, 'barro_tq', 'flor')))]; banca(h, -13.2, -.12, 0, 1.5)
    # la casa del reloj: el músico, la escultura y los botes
    musico(h, -40.6, -1.15, 0); h.prisma(rect(-33.75, -.45, -33.05, .25), 0, .95, 'negra_tq'); h.tubo(suave([(-33.4, -.1, .95), (-33.6, -.1, 1.3), (-33.2, -.14, 1.6), (-33.55, -.06, 1.95), (-33.35, -.1, 2.15)], 3), .07, 'bronce_tq', 6); h.bola(-33.35, -.1, 2.24, .13, 'bronce_tq', 9, 6); [bote(h, x, .1) for x in (-31.3, -30.75)]; alcorque(h, -37., -.7); [maceta(h, x, .3, 0, .24, .44, 'barro_tq', q, 360 + i) for i, (x, q) in enumerate(((-39.65, 'yuca'), (-37.75, 'mata'), (-35.45, 'flor')))]
    # las del oriente, ya frente al jardín
    [macetero(h, x, -.4, .32, .7, m, q, 64 + i) for i, (x, m, q) in enumerate(((-43.5, 'azul_tq', 'mata'), (-46.9, 'azul_tq', 'mata'), (-51.6, 'barro_tq', 'palma'), (-55.0, 'barro_tq', 'palma')))]; [parasol(h, x, -.95, 1.15, 2.55, 'marino_tq', 8, g, 'madera_tq', 'tabla_tq') for x, g in ((-49.4, -4), (-57.2, 6))]; arriate(h, -53.3, -.6, 1.3, 0, .6, .6, 2.7, 313)
    # la otra cuadra
    bote(h, 8.0, -.4); poste(h, 9.55, -.95); banca(h, 10.75, -.12, 0, 1.4); maceta(h, 3.2, -.45, 0, .28, .5, 'barro_tq', 'yuca', 370); maceta(h, 6.2, -.35, 0, .24, .4, 'barro_tq', 'flor', 371); perchero(h, 13.0, -.75, 0, 13, 1.1); h.prisma([(19.4 + .55 * cos(pi * i / 5), -1.05 + .55 * sin(pi * i / 5)) for i in range(10)], 0, .5, 'concreto_tq', tapa='tierra'); maceta(h, 21.45, -.4, 0, .26, .46, 'turq_tq', 'flor', 372); maceta(h, 24.35, -.4, 0, .24, .44, 'barro_tq', 'yuca', 373)
    seto(h, 35.9, 42.3, -.62, 380); macetero(h, 32.35, -.5, .34, .74, 'noche_tq', 'palma', 70); macetero(h, 35.4, -.5, .34, .74, 'noche_tq', 'mata', 71); macetero(h, 26.0, -.45, .34, .74, 'noche_tq', 'mata', 72); caballete(h, 31.4, -1.0, 12, 'crema_tq'); macetero(h, 43.6, -.55, .36, .8, 'noche_tq', 'palma', 73)

PAPEL = dict(fierro=.3, negra=.5, noche=.5, carpin=.5, madera=.55, tabla=.6, cristal=.35, cristal0=.35, oscuro=.35, aparador=.35, foco=.4, bronce=.6, azotea=.7, losa=.8, toldo=.8, crema=.8, cal=.9, adentro=.8, barro=.7, pizarra=.85, labrada=.85, zoclo=.85, concreto=.7, tinaco=.5, lamina=.5)   # lo parejo y lo oscuro pide menos textura
def fondos(h):
    """Lo que hay detrás de las casas del sur: patios y cuartos bajos, para que la manzana no quede hueca."""
    h.den = .3
    for x0, y0, x1, y1, z, m, q in ((2.0, 27.5, 13., 50., 4.5, 'trigo_tq', 'losa_tq'), (13., 27.5, 25., 34., 5.0, 'calido_tq', 'azotea_tq'), (25., 24., 38.2, 33., 4.7, 'yeso_tq', 'losa_tq'), (13., 46., 38.2, 50., 4.2, 'marfil_tq', 'azotea_tq'), (31., 33., 38.2, 46., 4.6, 'trigo_tq', 'azotea_tq'), (38.2, 24., 45., 83., 4.9, 'calido_tq', 'losa_tq')):
        h.caja(x0, y0, 0, x1, y1, z, m, tapa=q); h.barrido([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(0, 0), (.05, .02), (.05, .3), (-.2, .3), (-.2, 0)], m, True, z)
    tinaco(h, 34.6, 40., 4.6); tinaco(h, 8., 44., 4.5); h.den = 1.
def ambiente(h):
    """La luz de la noche en la calle: las series de focos que cruzan entre las casas y lo que alumbran las de la otra cuadra."""
    for i in range(9):
        for s in (-1, 1): luz(h, 9 + 4.2 * i, 1.4 * s, 5.5, (0, 3. * s, -3.1), OR, 210, 128)
    for x in (-40., -33., -26., -18., -10.5):
        for s in (-1, 1): luz(h, x, .6 * s, 5.6, (0, 3.8 * s, -3.2), CA, 230, 125)
    for x, y, a in ((52., -1.5, (-4., 5., -.3)), (53., 6., (-5., 0, -.2)), (53., 14., (-5., 0, -.2)), (55., 1.5, (0, -5., -.3)), (64.5, -9., (-5., 0, -.3)), (47.5, 1., (0, -5., -.3))): luz(h, x, y, 4.6, a, CA, 620, 130)
def ventanas(h):
    """De noche, una ventana de cada tres está encendida; las demás apenas brillan."""
    if 'cristal0_tq' not in h.mats: h.mats.append('cristal0_tq')
    a, b = h.mats.index('cristal_tq'), h.mats.index('cristal0_tq'); h.FM[:] = [b if m == a and (h.K[f[0]] * 40503 >> 4) % 3 else m for f, m in zip(h.F, h.FM)]
def tapas(h):
    """Las tapas de una moldura abierta: kit.barrido y kit.moldura las ponen viendo hacia adentro y salen negras; aquí ven hacia afuera."""
    B, M = h.barrido, h.moldura
    def barrido(C, p, mat, cerrado=True, z=0, tapas=True, **k):
        B(C, p, mat, cerrado, z, False, **k); q = []
        if cerrado or not tapas: return
        for i, (u, v) in enumerate(p):   # el perfil, sin lo que se mete al muro
            if u >= 0: q.append((u, v))
            if i + 1 < len(p) and u * p[i + 1][0] < 0: q.append((0., v + (p[i + 1][1] - v) * u / (u - p[i + 1][0])))
        if len(q) < 3: q = list(p)   # todo del lado de adentro
        q += [(0., q[-1][1])] * (q[-1][0] > 1e-6) + [(0., q[0][1])] * (q[0][0] > 1e-6)
        for (x, y), (X, Y), r in ((C[0], C[1], 1), (C[-1], C[-2], -1)): l = r * hypot(X - x, Y - y); h.plano([(x + (Y - y) / l * u, y - (X - x) / l * u, z + v) for u, v in q][::r], mat)
    def moldura(*a, **k):
        n = len(h.F); M(*a, **k)
        if a[4] if len(a) > 4 else k.get('cerrada', False): return
        for i in range(n, len(h.F)):
            if h.K[h.F[i][0]] >= len(h.cartas) - 2: h.F[i] = h.F[i][::-1]   # las dos últimas cartas
    h.barrido, h.moldura = barrido, moldura
def modela(h):
    h.lado = 'n'; h.matas = []; LUCES.clear(); tapas(h)
    with NORTE(h): casa_naranja(h); torreon(h); casa_frontis(h); casa_celeste(h); casa_vino(h); calle_norte(h)
    h.lado = 's'
    with SUR(h): casa_blanca(h); casa_reloj(h); casa_azul(h); casa_esquina(h); casa_arco(h); casa_cantera(h); fondos(h); calle_sur(h)
    ambiente(h); arco_flores(h, 6.6); ventanas(h); d = [PAPEL.get(m[:-3], 1.) for m in h.mats]
    for k, m in {h.K[f[0]]: m for f, m in zip(h.F, h.FM)}.items(): h.cartas[k][4] *= d[m]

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
def lejos(h):
    v = 'v'
    with NORTE(h): [h.caja(a, y, 0, b, l, z, v) for a, y, b, l, z in ((1.2, 0, 40.2, 14.2, 8.8), (40.2, 0, 46.3, 14.2, 9.2), (-19., 0, -6., 18.2, 5.), (-6.42, 0, -6., 9.6, 6.2), (-31.5, 0, -19., 21., 5.1), (-45., 0, -31.5, 20.5, 7.7))]
    with SUR(h): [h.caja(a, y, 0, b, l, z, v) for a, y, b, l, z in ((-30., 0, -6., 24.6, 6.2), (-43., .8, -30., 20.6, 8.5), (-59.2, .8, -43., 20., 7.2), (2., 0, 12.5, 27.5, 5.5), (12.5, 0, 25., 27.5, 5.5), (25., 0, 45., 8., 7.7), (25., 8., 45., 24., 5.2), (2., 27.5, 13., 50., 4.6), (13., 27.5, 25., 34., 5.), (25., 24., 38.2, 33., 4.7), (13., 46., 38.2, 50., 4.2), (31., 33., 38.2, 46., 4.6), (38.2, 24., 45., 83., 4.9))]
def suelo(s): s.tapa(rect(-400, -400, 400, 400), 0, 'andador_tq')
def vecinos(v):
    for x, y, z, e, a, b, c, k, _ in paraguas():
        def p(q): X, Y, Z = (t * e for t in q); X, Y = X * cos(a) - Y * sin(a), X * sin(a) + Y * cos(a); Y, Z = Y * cos(b) - Z * sin(b), Y * sin(b) + Z * cos(b); X, Z = X * cos(c) + Z * sin(c), Z * cos(c) - X * sin(c); return (x - CENTRO[0] + X, y - CENTRO[1] + Y, z + Z)
        for i in range(8): t, u = i * pi / 4, (i + 1) * pi / 4; A, B, C, D = (.29 * cos(t), .29 * sin(t), -.072), (.29 * cos(u), .29 * sin(u), -.072), (.5 * cos(u), .5 * sin(u), -.262), (.5 * cos(t), .5 * sin(t), -.262); v.plano([p((0, 0, 0)), p(A), p(B)], f'tela{k}_tq'); v.plano([p(A), p(D), p(C), p(B)], f'tela{k}_tq')
    v.prisma(rect(3.5, 11.4, 16.5, 60), 0, 14, 'muro_v_tq'); v.prisma(rect(-70, -20, -45, -5), 0, 6, 'muro_v_tq'); v.prisma(rect(-70, 5, -45, 20), 0, 6, 'muro_v_tq')
LUCES = []
