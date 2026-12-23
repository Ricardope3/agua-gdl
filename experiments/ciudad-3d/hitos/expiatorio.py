"""El Templo Expiatorio del Santísimo Sacramento.
Planta: Overture Maps. Alturas: resueltas con las cámaras de cuatro fotos aéreas de Wikimedia Commons sobre esa planta (al pie de las cruces, unos 54 m la torre del reloj y 62 m la aguja calada): aproximadas.
Marco: x al oriente desde el eje de la nave, y hacia adentro desde el paño de la fachada (que ve al sur)."""
from math import pi, sin, cos, tan, radians, sqrt, hypot, atan2
import numpy as np
from kit import circulo, rect, regular, bisel, arco, vano
CENTRO, GIRO = (-1048.1, 374.2), 1.4
def _r(p): a = radians(GIRO); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
def _v(ojo, mira, f, tam, giro=0, sube=0): return dict(ojo=_r((*ojo[:2], ojo[2] + .78)), mira=_r((*mira[:2], mira[2] + .78)), f=f, tam=tam, giro=giro, sube=sube)
VISTAS = {   # fotoN: desde donde se tomó la foto expb-N (pose_exp45.py)
    'foto0': _v((-1.7, -77.5, 27.7), (-2.5, -17.8, 21.4), 36.3, (960, 1707), .2), 'foto3': _v((-16.8, -28.4, 41.8), (-16.9, 31.6, 45.0), 38.4, (960, 1707), .5), 'foto4': _v((-50.2, 123.7, 112.9), (-35.2, 81.1, 73.3), 71.6, (960, 540), -.3),
    'foto5': _v((41.7, -79.3, 65.1), (19.1, -26.5, 47.7), 74.4, (960, 540), -.2), 'foto6': _v((-68.4, -84.8, 50.7), (-40.7, -33.3, 37.3), 73, (960, 540)), 'foto8': _v((26.2, 77.4, 1.1), (-4.6, 27.5, 13.8), 45.7, (960, 1706), .8, 118 / 960),
    'foto4z': _v((-50.2, 123.7, 112.9), (-14, 36, 14), 21., (1300, 1000)), 'foto5z': _v((41.7, -79.3, 65.1), (3, 16, 22), 24., (1300, 1000)), 'aguja': _v((-.6, 1., 52), (0, 34.1, 45), 44, (960, 1707)), 'noroeste': _v((-78, 118, 78), (-12, 22, 16), 40, (1280, 860)), 'portadas': _v((0, -34, 9), (0, 0, 11), 50, (1280, 900)), 'calle': _v((-52, -52, 3), (-9, 8, 26), 62, (1000, 1300))}
LUCES = [((x, -13, .6), (x, 2, 17), (1., .74, .46), 5200, 80) for x in (-17, -8.7, 0, 8.7)] + [((-17, -11, 1), (-17, 0, 40), (1., .78, .5), 25000, 34), ((-34, 2, 11.5), (-18, 3.4, 38), (1., .78, .5), 15000, 40), ((-8.5, 20, 18.5), (-16, 5, 40), (1., .78, .5), 10000, 60)] + [((sx * 11, y, 18.5), (0, 34.1, 42), (1., .8, .52), 12000, 60) for sx in (-1, 1) for y in (26, 47)] + [((0, 34.1, 27.8), (0, 34.1, 50), (1., .82, .55), 9000, 70), ((-7.5, 25.5, 27.6), (-1.5, 33, 52), (1., .82, .56), 15000, 46), ((7.5, 25.5, 27.6), (1.5, 33, 52), (1., .82, .56), 15000, 46), ((0, 45.5, 28), (0, 35.5, 52), (1., .82, .56), 15000, 46), ((-9.5, 10, 26.5), (-15.6, 1.4, 47), (1., .8, .54), 13000, 50), ((23, 12, .6), (13, 14, 14), (1., .74, .46), 4200, 95), ((23, 36, .6), (8, 38, 18), (1., .74, .46), 4200, 95), ((6, 62, .6), (0, 42, 20), (1., .74, .46), 5200, 85), ((-42, -6, .6), (-34, 9, 7), (1., .74, .46), 2600, 100)]

def materiales(mt):
    from materiales import srgb
    mt.piedra('sillar_e', '#d7d0c8', '#b0a8a0', '#a49d95', .34, .78, .014, .24, .14, .35, .15, .35, '#b6a286', mota='#8c8277', cuanta=.08); mt.piedra('sillar_b', '#ddcdc0', '#b9a599', '#b0a293', .36, .8, .014, .24, .16, .38, .15, .35, '#b0896f', mota='#97806f', cuanta=.07); mt.piedra('rosa_e', '#dcc3c0', '#bda3a1', '#ab9592', .3, .6, .014, .12, .1, .2, .14, .3, '#a98f8a'); mt.piedra('muro_e', '#d2c8ba', '#aca298', '#9f968c', .32, .68, .014, .24, .12, .38, .15, .35, '#b39f80', mota='#8d806f', cuanta=.08)
    mt.piedra('portal_e', '#a07d78', '#6e5350', '#b09a96', .3, .74, .014, .2, .12, .3, .22, .45, '#a5837c'); mt.piedra('rosa_l', '#dac3c0', '#bda5a2', '#9c8683', 1.4, .3, .014, .15, .08, .2); mt.piedra('basa_e', '#8a6f69', '#65504c', '#b3a49c', .32, .62, .014, .2, .1, .3); mt.liso('puerta_e', '#6a4327', '#54331e', grano=.12, mancha=.25, sucio=.5); mt.liso('rosa_c', '#e8d7d4', '#d6c2bf', mancha=.18, sucio=.25, veta=.1)
    mt.liso('mold_e', '#cfc6b8', '#afa597', mancha=.25, sucio=.45, veta=.2, costra=.45); mt.liso('mold_r', '#c2aaa6', '#a58d8a', mancha=.2, sucio=.25, veta=.1); mt.liso('rojiza', '#7a5a58', '#5d4444', mancha=.3, sucio=.6, veta=.2); mt.liso('osc_e', '#8f877c', '#6d665e', mancha=.3, sucio=.4, veta=.2, costra=.35); mt.liso('rem_e', '#b9ae9f', '#93897c', mancha=.3, sucio=.45, veta=.2, costra=.4); mt.liso('ocre_e', '#94835f', '#786b55', mancha=.6, sucio=.5, veta=.3); mt.liso('zocalo_e', '#7d726a', '#5c534d', mancha=.4, sucio=.6, veta=.25); mt.liso('aplanado_e', '#c6b59c', '#a9967d', mancha=.45, sucio=.55, veta=.3); mt.piedra('aguja_e', '#bdb0a0', '#9a8c7d', '#7a6f63', .32, .62, .016, .26, .2, .4, .18, .4, '#a48c66', mota='#7d6a54', cuanta=.13); mt.liso('calada', '#bdb9b1', '#9b968e', mancha=.3, sucio=.45, veta=.25); mt.liso('hueco_e', '#4b4138', '#3b332c', sucio=.6)
    mt.liso('techo_r', '#b37169', '#975d57', mancha=.4, sucio=.4, veta=.0, bump=.05); mt.liso('techo_s', '#a4706e', '#8c5e5d', mancha=.4, sucio=.3, veta=.0, bump=.05); mt.piedra('sillar_c', '#d3c7b4', '#a99d8c', '#a89d8d', .4, .8, .016, .2, .12, .35, .15, .35, '#b09c7d', mota='#90836f', cuanta=.07); mt.liso('mold_c', '#c4b8a6', '#a59a8a', mancha=.25, sucio=.45, veta=.2, costra=.4); mt.piedra('claro_e', '#d8d0c2', '#c0b8aa', '#9b9488', .13, 2.6, .01, .2, .1, .4, .1, .1); mt.liso('marmol_e', '#f1f3f6', '#e2e4e6', mancha=.12, sucio=.5, veta=.12, cerca=.4); mt.vidrio('vitral_e', '#20262b', '#ffbf6e', 1.15, .035, '#4a4741', .42); mt.liso('hierro_e', '#3a3a3c', '#4a4846', bump=0, sucio=.2)
    mt.hojas('hoja_e', '#5d6c1d', '#87962d', '#b4bb4b'); mt.hojas('arbusto_e', '#85881f', '#b0b232', '#d2cd58'); mt.losas('piso_e', '#93908f', '#7d7a7a', '#aaa7a4', 1.5, .75, .014, .14); mt.losas('piso_r', '#a4705f', '#8c5a4c', '#6b4a40', .8, .4, .012, .2)
    y, x = np.mgrid[0:64, 0:64] / 64.; mt.pintado('solar_e', np.where(((x % .5 < .03) | (y % .25 < .03))[..., None], srgb('#9aa3ad'), srgb('#26364d')), 1.7, 3.4, sucio=.1)
    # carátula del reloj: 2.6 x 4 m, con el centro a 1.35 m del borde de abajo
    H, W = 640, 416; y, x = np.mgrid[0:H, 0:W] / 160.; u, v = x - 1.3, y - 1.35; R, A = np.hypot(u, v), np.arctan2(u, v); a = np.ones((H, W, 3), np.float32) * srgb('#1a49b4'); oro = srgb('#e0b566')
    a = np.where(((R > .74) & (R < 1.2))[..., None], srgb('#14130f'), a); a = np.where((((abs(R - .74) < .012) | (abs(R - 1.2) < .013)))[..., None], oro, a); k = (np.round(A / (pi / 6)) % 12).astype(int); d = A - np.round(A / (pi / 6)) * pi / 6; s = d * R
    d = np.minimum(np.minimum(1.25 - abs(u), y), ((1.25 - abs(u)) * 1.95 + (1.95 - y) * 1.25) / 2.316); a = np.where(((d < .09) & (R > 1.2))[..., None], srgb('#15140f'), a)
    for j, n in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):   # números romanos
        G = {'I': .06, 'V': .13, 'X': .13}; o = -sum(G[c] for c in n) / 2; T = (R - .85) / .24; t = np.zeros(R.shape, bool)
        for c in n: m = o + G[c] / 2; o += G[c]; t |= abs(s - m) < .017 if c == 'I' else abs(abs(s - m) - .05 * T) < .016 if c == 'V' else abs(abs(s - m) - .05 * abs(2 * T - 1)) < .016
        a = np.where(((k == j) & t & (T > 0) & (T < 1))[..., None], oro, a)
    for g, l, w in ((radians(182), 1.02, .03), (radians(171), .66, .045)): p, q = u * sin(g) + v * cos(g), abs(u * cos(g) - v * sin(g)); a = np.where(((p > -.2) & (p < l) & (q < w * (1.6 - p / l)))[..., None], oro, a)
    a = np.where((R < .07)[..., None], oro, a)
    for sx in (-1, 1): q = np.hypot(u - sx * 1.02, v + 1.05); an = np.arctan2(u - sx * 1.02, v + 1.05); a = np.where((q < .07 + .07 * abs(np.cos(4 * an)))[..., None], srgb('#b9bcc0'), a)
    mt.pintado('reloj_e', a, 2.6, 4., sucio=.15, mancha=.05, repite=False, luz='#a9c4ff', brillo=.8)
    # mosaicos dorados de los hastiales
    az = np.random.default_rng(5); N = 110
    def cuadro(w, h, cx, cy):
        H, W = int(h * N), int(w * N); y, x = np.mgrid[0:H, 0:W] / float(N); x = x - w / 2; te = np.kron(az.random((H // 4 + 1, W // 4 + 1)), np.ones((4, 4)))[:H, :W]; b = srgb('#ccad72') * (.88 + .22 * te[..., None]); r, a = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx); m = abs(np.sin(7 * a + 1.5 * np.sin(3.2 * r + 3 * np.sin(2 * a)))) < .12; return x, y, np.where((m & (r > .5))[..., None], srgb('#bf8a55') * (.88 + .22 * te[..., None]), b).astype(np.float32), te
    def pol(x, y, P):
        d = np.zeros(x.shape, bool)
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            if y0 != y1: d ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        return d
    el = lambda x, y, cx, cy, a, b: ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 < 1
    def pinta(q, forma, c): x, y, b, te = q; m = forma if isinstance(forma, np.ndarray) else pol(x, y, forma); b[m] = (srgb(c) * (.9 + .17 * te[..., None]))[m]
    def halo(q, cx, cy, r): x, y = q[:2]; pinta(q, el(x, y, cx, cy, r, r), '#c98a35'); pinta(q, el(x, y, cx, cy, r * .86, r * .86), '#f6e3a4')
    def cara(q, cx, cy, r, pelo): x, y = q[:2]; pinta(q, el(x, y, cx, cy + r * .28, r * 1.02, r * 1.05), pelo); pinta(q, el(x, y, cx, cy, r * .82, r), '#c99a7c')
    def pliegues(q, xs, y0, y1, c): [pinta(q, (abs(q[0] - a - (q[1] - y0) * e) < .014) & (q[1] > y0) & (q[1] < y1), c) for a, e in xs]
    q = cuadro(3.2, 4.8, 0, 3.); x, y = q[:2]   # un pontífice de blanco con dos niños de rodillas
    pinta(q, [(-1.4, .52), (1.4, .52), (1.05, .86), (-1.05, .86)], '#a83a30'); pinta(q, el(x, y, 0, .3, .5, .13), '#f0e8d6'); pinta(q, el(x, y, 0, .33, .3, .07), '#c98a35'); halo(q, 0, 3.02, .4)
    pinta(q, [(-.62, .78), (.62, .78), (.5, 1.5), (.4, 2.1), (.44, 2.56), (.2, 2.72), (-.2, 2.72), (-.44, 2.56), (-.4, 2.1), (-.5, 1.5)], '#efece4'); pliegues(q, [(-.4, .06), (-.22, .03), (.22, -.03), (.4, -.06)], .8, 1.9, '#b9b4aa'); pinta(q, [(-.2, 1.15), (.2, 1.15), (.36, 2.2), (.3, 2.6), (-.3, 2.6), (-.36, 2.2)], '#6f6a45'); pinta(q, [(-.05, 1.2), (.05, 1.2), (.05, 2.6), (-.05, 2.6)], '#d9b45a'); pinta(q, [(-.36, 2.5), (-.1, 2.12), (.12, 2.12), (.36, 2.5), (.24, 2.02), (0, 1.9), (-.24, 2.02)], '#f4f1ea'); pinta(q, el(x, y, 0, 2.2, .09, .1), '#c99a7c'); cara(q, 0, 2.96, .18, '#e9e4d8'); pinta(q, [(-.17, 3.08), (.17, 3.08), (.12, 3.24), (-.12, 3.24)], '#f4f1ea')
    pinta(q, [(-1.42, .8), (-.78, .8), (-.8, .98), (-1.02, 1.06), (-.98, 1.5), (-1.1, 1.62), (-1.3, 1.52), (-1.34, 1.1)], '#6d7f93'); pinta(q, [(-1.04, 1.42), (-.76, 1.58), (-.74, 1.5), (-1., 1.28)], '#c99a7c'); cara(q, -1.12, 1.76, .13, '#4a3528')
    pinta(q, [(1.5, .8), (.76, .8), (.8, 1.), (1., 1.1), (.98, 1.5), (1.1, 1.62), (1.3, 1.5), (1.4, 1.1)], '#eeeae2'); pinta(q, [(1.04, 1.42), (.76, 1.58), (.74, 1.5), (1., 1.28)], '#eeeae2'); pinta(q, [(1.02, 1.62), (1.3, 1.5), (1.34, 1.8), (1.14, 1.95), (.99, 1.86)], '#f6f3ec'); cara(q, 1.08, 1.75, .115, '#f6f3ec'); mt.pintado('mosaico1', q[2], 3.2, 4.8, sucio=.2, mancha=.06, repite=False)
    q = cuadro(3.2, 4.8, 0, 3.); x, y = q[:2]   # un joven de túnica blanca, con los brazos al pecho
    for i in range(46): u, v = az.uniform(-1.3, 1.3), az.uniform(.35, .95); pinta(q, el(x, y, u, v * (1 - .25 * abs(u)), .17, .1), ('#8d9670', '#b9b79f', '#6f7f5e', '#d3d0c0')[i % 4])
    halo(q, 0, 3.06, .4); [pinta(q, [(s * .2 - .08, .95), (s * .2 + .08, .95), (s * .16 + .1, 1.8), (s * .16 - .1, 1.8)], '#c99a7c') for s in (-1, 1)]; [pinta(q, [(s * .2 - .11, .82), (s * .2 + .13, .82), (s * .2 + .09, 1.0), (s * .2 - .09, 1.)], '#6b4630') for s in (-1, 1)]
    pinta(q, [(-.44, 1.62), (.44, 1.62), (.36, 2.1), (.4, 2.62), (.2, 2.76), (-.2, 2.76), (-.4, 2.62), (-.36, 2.1)], '#f1eee7'); pliegues(q, [(-.28, .05), (-.1, .02), (.1, -.02), (.28, -.05)], 1.64, 2.08, '#b9b4aa'); pinta(q, (abs(x) < .37) & (abs(y - 2.1) < .035), '#c98a35'); pinta(q, [(-.42, 2.55), (-.34, 2.2), (.22, 2.5), (.16, 2.6), (-.26, 2.4)], '#e2ddd2'); pinta(q, [(.42, 2.55), (.34, 2.2), (-.22, 2.5), (-.16, 2.6), (.26, 2.4)], '#d8d3c8'); cara(q, 0, 3.0, .18, '#5a3a28'); mt.pintado('mosaico2', q[2], 3.2, 4.8, sucio=.2, mancha=.06, repite=False)
    q = cuadro(3.4, 3., .42, 1.5); x, y = q[:2]   # el cordero con el estandarte
    pinta(q, abs(y - .34) < .13, '#a83a30'); halo(q, .42, 1.46, .32); pinta(q, el(x, y, -.05, 1.05, .52, .27), '#efece4'); pinta(q, [(.2, 1.1), (.5, 1.2), (.56, 1.5), (.36, 1.58), (.2, 1.4)], '#efece4'); pinta(q, [(.38, 1.4), (.72, 1.36), (.7, 1.5), (.44, 1.62)], '#e4dfd4'); pinta(q, el(x, y, .5, 1.51, .025, .025), '#3a2f28')
    for a, e in ((-.42, -.05), (-.26, .03), (.16, -.03), (.32, .06)): pinta(q, [(a + e - .045, .46), (a + e + .045, .46), (a + .06, .95), (a - .06, .95)], '#ddd7ca')
    pinta(q, (abs(x + .12) < .025) & (y > .5) & (y < 2.1), '#8f3d2e'); pinta(q, (abs(y - 1.86) < .025) & (abs(x + .12) < .19), '#8f3d2e'); pinta(q, [(-.12, 1.8), (-.62, 1.72), (-.5, 1.6), (-.64, 1.46), (-.12, 1.5)], '#f0ece2'); mt.pintado('mosaico3', q[2], 3.4, 3., sucio=.2, mancha=.06, repite=False)
    # lo de atrás: techos, láminas, vidrios y la tracería pintada
    mt.liso('techo_o', '#7c494d', '#643b3f', mancha=.4, sucio=.4, veta=.0, bump=.05); mt.liso('lamina', '#a9abaa', '#8b8e8d', sucio=.4); mt.liso('lam_a', '#86aabd', '#6690a8', mancha=.3); mt.liso('lam_b', '#d3d6d2', '#b2b8b8', mancha=.3); mt.liso('toldo_e', '#cdbf9f', '#b9aa8a', mancha=.2); mt.liso('puerta_r', '#8a3a2c', '#6e2b22', mancha=.3, veta=.3); mt.vidrio('vid_a', '#23282c', '#ffb45a', .9, .02, '#97948c', .667); mt.vidrio('reja_a', '#1e2022', '#ffb45a', .35, .05, '#2f2b29', .3)
    from calados import Lienzo, red_ventana, roseta, cuadri, filas_de, paño
    def calado(nombre, L, piedra='#a8a297', px=None, luz='#ffc27a', rueda=False, **k):
        im, al, m = L.pinta(piedra, **k)
        if px: im = np.where(((abs(L.y % px - px / 2) < .016) & (m > .5))[..., None], srgb('#a9a69e'), im).astype(np.float32)
        if rueda: im, al, m = (np.roll(q, (q.shape[0] // 2, q.shape[1] // 2), (0, 1)) for q in (im, al, m))
        mt.pintado(nombre, im, L.w, L.h, sucio=.35, mancha=.12, repite=rueda, bump=.5, luz=luz, brillo=.9, masc=m, alto=al)
    def aros(L, y, w, H, f, r, n):   # una rosa de ocho y a su alrededor aros de lazos alargados que crecen hasta el arco
        A = L.ojiva(0, 0, w, H, f) + .07; roseta(L, 0, y, r, 8, .2, en=A, vidrio=True); a = r + .1
        for j, (m, b) in enumerate(n):
            g = pi / m; [L.abre(L.petalo(0, y, a, b, 2 * g * i + g * (j % 2) + pi / 2, max(a * sin(g) - .075, .04), b * .88 * sin(g) - .065), en=A, vidrio=True) for i in range(m)]; a = b + .07
        L.nervio(A)
    L = Lienzo(4.3, 4.5); aros(L, 1.85, 4.3, 4.5, 1., .92, ((16, 1.72), (22, 2.65))); calado('red_n', L, '#bdb4a4', hueco='#2e3235', borde=.035)
    L = Lienzo(5.4, 4.82); aros(L, 1.95, 5.4, 4.82, .9, .98, ((16, 1.8), (24, 2.75), (32, 3.6))); calado('red_c', L, '#bdb4a4', hueco='#2e3235', borde=.035)
    for n, c in (('red_l', 0), ('red_m', 1)):   # las de la linterna: tres luces y encima una rosa entre tréboles, o tres rosas
        L = Lienzo(2.72, 6.9, 64); A = L.ojiva(0, 0, 2.72, 6.9, 1.095) + .06; D = [L.ojiva(x, .06, .76, 4.62 + .16 * (x == 0), 1.) for x in (-.885, 0, .885)]; L.abre(*D, vidrio=True); lib = np.minimum.reduce(D); L.nervio(A, *[np.where(L.y > 3.9, d - .06, 9.) for d in D]); en = np.maximum(A, .05 - lib)
        if c: [roseta(L, x, y, r, 7, .2, en=en, vidrio=True) for x, y, r in ((-.63, 5.12, .5), (.63, 5.12, .5), (0, 6.02, .5))]; [L.abre(L.lob(x, y, .15, 3, g), en=en, vidrio=True) for x, y, g in ((0, 5.35, pi / 2), (-1.17, 5.02, pi / 2), (1.17, 5.02, pi / 2), (0, 4.98, -pi / 2), (-.55, 5.78, 0), (.55, 5.78, pi))]
        else: roseta(L, 0, 5.62, .62, 8, .2, en=en, vidrio=True); [L.abre(L.lob(x, y, .2, 4, pi / 4), en=en, vidrio=True) for x, y in ((-.86, 5.25), (.86, 5.25), (-.46, 5.02), (.46, 5.02), (0, 6.48), (-.62, 5.98), (.62, 5.98))]; [L.abre(L.lob(x, y, .13, 3), en=en, vidrio=True) for x, y in ((-1.18, 4.98), (1.18, 4.98), (0, 4.93))]
        calado(n, L, '#c0b6a7', .8, hueco='#24282b', borde=.035, plomo=L.pedazos(.2, 3, 1.25) if c else None, grueso=.016, cplomo='#5c5b58')
    L = Lienzo(1.7, 1.64, 72); L.nervio(L.tri([(-.72, .1), (.72, .1), (0, 1.55)])); [L.abre(L.circ(x, y, r)) for x, y, r in ((-.42, .3, .15), (0, .3, .16), (.42, .3, .15), (-.21, .66, .15), (.21, .66, .15), (0, 1.0, .13))]; calado('tri_l', L, '#b5a99b', luz=None, hueco='#3a3632', borde=.025)
    for n, r, k in (('rueda', 1.15, 12), ('rueda_c', .75, 8)): L = Lienzo(2 * r, 2 * r, 64); roseta(L, 0, r, r * .93, k, .22, vidrio=True); calado(n, L, '#a59b8d', hueco='#2e3235', borde=.035, rueda=True)
    S, w0, w1 = ZA1 - ZA0, 2 * A0 * tan(pi / 8), 2 * A1 * tan(pi / 8); F = filas_de(S, w0, w1)
    for n, d in (('calada_a', 0), ('calada_b', 1)): L = Lienzo(w0, S, 64); paño(L, F, d); calado(n, L, '#a3a39e', luz=None, hueco='#403f3d', borde=.035)

# ---- piezas góticas ----
def gancho(h, r, mat): h.torno([(0, -r * .55), (r * .82, -r * .05), (r, r * .42), (r * .5, r * .95), (0, r * 1.02)] if r >= .12 else [(0, -r * .5), (r, r * .25), (0, r * 1.15)], mat, n=5 if r >= .12 else 4, filo=180)
def hoja(h, r, mat): h.tubo([(-.3 * r, 0, -.3 * r), (.4 * r, 0, -.1 * r), (.95 * r, 0, .3 * r), (.92 * r, 0, .82 * r), (.5 * r, 0, .92 * r)], [.24 * r, .3 * r, .34 * r, .3 * r, .14 * r], mat, 5)   # gancho grande: una hoja que se enrosca hacia +x
def flor(h, x, y, z, r, mat, alto=None):
    """Florón: tallo, una corona gruesa de hojas, otra menor girada y un botón."""
    F = [(.34, .34, 0), (.2, .2, .24), (.98, .74, .36), (.9, .68, .5), (.26, .26, .56), (.62, .8, .68), (.5, .66, .78), (.2, .2, .84), (.24, .24, .92), (.02, .02, 1.)]; F = F if r >= .15 else [F[i] for i in (0, 1, 2, 4, 6, 9)]; H = alto or 2.8 * r
    h.malla([[(x + r * (b if k % 2 else a) * cos(pi * k / 4), y + r * (b if k % 2 else a) * sin(pi * k / 4), z + H * q) for k in range(9)] for a, b, q in F], mat, cerrada=True)
    if r >= .4: h.repite(lambda: gancho(h, r * .4, mat), [(x + r * .8 * cos(pi * k / 4), y + r * .8 * sin(pi * k / 4), z + H * .43) for k in range(8)])
def aguja(h, x, y, z, a, alto, mat, n=8, niveles=7, r=.1, piedra=None, cuello=.9, punta=None):
    """Pirámide de n lados con ganchos en las aristas y florón; a: apotema abajo; cuello: a qué parte de su alto empieza el florón."""
    R = a / cos(pi / n); c = alto * cuello; h.torno([(R, 0), (.12 * R, c)], piedra or mat, x, y, z, n=n, suave=False, g=180 / n); P = []
    for j in range(niveles):
        t = (j + .35) / niveles; q = R * (1 - .88 * t) + r * .15; P += [(x + q * cos(pi / n + 2 * pi * i / n), y + q * sin(pi / n + 2 * pi * i / n), z + c * t, 1.1 - .35 * t) for i in range(n)]
    h.repite(lambda: gancho(h, r, mat), P); f = punta or max(.12 * R + r * .9, r * 1.5); flor(h, x, y, z + c - .02, f, mat, max(alto - c, f * 2.2))
def gabletes(h, x, y, z, a, alto, mat, n=8, sale=.08):
    w = a * tan(pi / n) + sale * .4
    for i in range(n):
        with h.en(x, y, z, 360 / n * i): h.losa([(-w, 0), (w, 0), (0, alto)], -a - sale, -a * .25, mat, atras=False)
def pinaculo(h, w, fuste, alto, mat='rem_e', r=.06, n=4, niveles=6):
    """Fuste cuadrado con gabletes y su aguja, en el origen."""
    q = w / 2; h.prisma(rect(-q, -q, q, q), 0, fuste, mat, tapa=False); h.barrido(rect(-q, -q, q, q), [(0, 0), (.08 * w, .02), (.08 * w, .12 * w), (0, .2 * w)], mat, z=fuste - .25 * w); gabletes(h, 0, 0, fuste, q, w * 1.05, mat, 4, .03); aguja(h, 0, 0, fuste + .12 * w, q * .74, alto - fuste - .12 * w, mat, n, niveles, r * 1.25)
def pilar(h, x, y, a, z1, anillos, mat='sillar_e', bajo='sillar_b', corte=11.7, n=8):
    """Contrafuerte de ocho lados con basa y cordones; los de anillos con signo menos van de dos en dos."""
    c = cos(pi / n); T = lambda p, m: h.torno([(r / c, z) for r, z in p], m, x, y, n=n, suave=False, g=180 / n); T([(a + .34, -2), (a + .34, .86)], 'basa_e'); T([(a + .34, .86), (a + .41, .92), (a + .41, 1.0), (a + .27, 1.08), (a + .27, 1.14), (a + .14, 1.25)], 'rojiza'); z0, q = 1.25, a + .14
    for z in list(anillos) + [z1]:
        d, z = z < 0, abs(z); b = z <= corte; T([(q, z0), (q, z - .16)], bajo if b else mat)
        T([(q, z - .16), (q + .1, z - .08), (q + .1, z), (q, z + .08)] + ([(q, z + .36), (q + .09, z + .43), (q + .09, z + .5), (q - .03, z + .6)] if d else [(q - .03, z + .12)]), 'mold_e'); z0, q = z + (.6 if d else .12), max(q - .03, a)
    return q
def corona(h, x, y, z, a, alto, mat='rem_e', an=1., gz=.95, q=.45, r=.11, niveles=8, cuello=.78, pines=1.95, medalla=0., arcos=False, lados=(0, 1, 2, 3)):
    """Remate de un pilar de ocho lados: un gablete ancho en cada cara principal y uno angosto en cada diagonal, con un pináculo delgado detrás, un tambor y la aguja. alto: de la cornisa a la punta."""
    c = cos(pi / 8); h.torno([(a / c, 0), (a / c, .3)], 'sillar_e', x, y, z - .3, n=8, suave=False, g=22.5); h.tapa(regular(x, y, a, 8), z, 'mold_e')
    for i in range(8):
        if i % 2 == 0 and i // 2 not in lados: continue
        w, k = (an / 2, gz) if i % 2 == 0 else (an * .29, gz * .6)
        with h.en(x, y, z, 45 * i):
            h.losa([(-w, -.06), (w, -.06), (w, .06), (0, k), (-w, .06)], -a - .07, -a + .2, mat); h.tubo([(-w - .03, -a - .08, .05), (0, -a - .08, k + .04), (w + .03, -a - .08, .05)], .05, mat, 4, False)
            if i % 2 == 0 and medalla: h.moldura([(p, -a - .07, v) for p, v in circulo(0, medalla * .55, medalla, 12)], (0, -1, 0), [(-.12, 0), (-.12, .05), (-.02, .05), (0, .1), (.07, .1), (.07, 0)], 'mold_e', cerrada=True); h.disco(0, -a - .1, medalla * .55, medalla * .62, 'mold_e', 10)
            if i % 2 == 0 and arcos: h.losa(rect(-w * .9, -.72, w * .9, -.1), -a - .05, -a, mat, atras=False, huecos=[vano('ojival', w * u, -.66, w * .3, .46, 5) for u in (-.63, -.21, .21, .63)], fondo='hueco_e'); flor(h, 0, -a - .06, k, .1, mat)
    d = a * .97; h.repite(lambda: pinaculo(h, .24, .5, pines, mat, .05, 4, 5), [(x + d * cos(pi / 4 + pi / 2 * i), y + d * sin(pi / 4 + pi / 2 * i), z) for i in range(4)])
    h.torno([(a * .74 / c, 0), (a * .74 / c, gz * .7), (q * 1.12 / c, gz)], mat, x, y, z, n=8, suave=False, g=22.5); aguja(h, x, y, z + gz * .96, q, alto - gz * .96, mat, 8, niveles, r, cuello=cuello)
def nicho(h, w, alto, mat, y0, y1=.0): h.losa([(-w / 2, 0), (w / 2, 0), (w / 2, alto * .7), (0, alto), (-w / 2, alto * .7)], y0, y1, mat, atras=False, huecos=[vano('ojival', 0, .08, w * .62, alto * .78, 6)])
def banda(w1, h1, w2, h2, n=12, k=1.): a, b = vano('ojival', 0, 0, w1, h1, n, k), vano('ojival', 0, 0, w2, h2, n, k); return [b[0], a[0]][::-1] + b[:1] + b[:1:-1] + [b[1], a[1]] + a[2:]
def red(w, zs, b, r=.058, p=.148):
    """Red de círculos en la punta de una ventana de tres luces."""
    o = []
    for j in range(7):
        for i in range(-4, 5):
            x, z = (i + .5 * (j % 2)) * p * w, (.235 + j * p * .87) * w; dentro = hypot(abs(x) + w / 2, z) < w - r * w - b * 1.1; libre = z - r * w > (.17 if abs(x) < .16 * w else .12) * w + (.0 if j else .02) * w
            if dentro and libre: o.append(circulo(x, zs + z, r * w, 6))
    return o
def traceria(h, w, H, luces, mat, y0, y1, vid=None, n=8, fina=False):
    """Placa calada de una ventana apuntada: lancetas y círculos."""
    b = .035 * w + .05; q = (w - b * (luces + 1)) / luces; zs = H - .866 * w; L = []
    if luces == 1: L = [vano('ojival', 0, b, w - 2 * b, H - 2.4 * b, n)]
    for i in range(luces if luces > 1 else 0): u = -w / 2 + b + q / 2 + i * (q + b); L.append(vano('ojival', u, b, q, zs - b + w * (.26 if luces == 2 else .15 if i == 1 else .1), n))
    L += [circulo(0, zs + .49 * w, .2 * w, 10)] if luces == 2 else red(w, zs, b) if fina else [circulo(s * .19 * w, zs + .36 * w, .125 * w, 9) for s in (-1, 1)] + [circulo(0, zs + .6 * w, .105 * w, 9)] + [circulo(s * .37 * w, zs + .27 * w, .045 * w, 6) for s in (-1, 1)] if luces == 3 else []
    h.losa(vano('ojival', 0, 0, w, H, 14), y0, y1, mat, atras=vid is None, huecos=L, fondo=vid)
def arqueria(h, xs, an, z, alto, y0, y1, mat, vid=(), pico=.62, ganchos=True, claro='rosa_c'):
    """Arquería ciega con un gablete sobre cada arco: una placa calada pegada al muro. vid: los arcos abiertos."""
    c = [(xs[0] - an[0] / 2, z), (xs[-1] + an[-1] / 2, z)]; H = [vano('ojival', x, z + .06, w * .76, alto - .1, 10, .72) for x, w in zip(xs, an)]
    for x, w in reversed(list(zip(xs, an))): c += [(x + w / 2, z + alto), (x, z + alto + w * pico)]
    c.append((xs[0] - an[0] / 2, z + alto)); h.losa(c, y0, y1, mat, atras=False, huecos=H); w0 = min(an)
    for i, p in enumerate(H):
        h.plano([(x, y1 - .015, q) for x, q in p], 'vitral_e' if i in vid else claro); q = [(xs[i] - an[i] / 2 + .03, z + alto + .04), (xs[i], z + alto + an[i] * pico + .02), (xs[i] + an[i] / 2 - .03, z + alto + .04)]
        h.tubo([(x, y0 - .02, zz) for x, zz in q], .045, mat, 4)
    b = [xs[0] - an[0] / 2 + .05] + [(x + w / 2) for x, w in zip(xs[:-1], an[:-1])] + [xs[-1] + an[-1] / 2 - .05]; h.repite(lambda: h.torno([(.1, 0), (.1, .1), (.055, .16), (.055, alto * .56), (.1, alto * .62), (.1, alto * .68)], mat, n=6), [(x, y0 - .03, z + .05) for x in b])
    if ganchos: h.repite(lambda: gancho(h, .1, mat), [(x, (y0 + y1) / 2, z + alto + w * pico + .06) for x, w in zip(xs, an)]); h.repite(lambda: gancho(h, .06, mat), [(x + s * w * .27, y0 - .02, z + alto + w * pico * .52) for x, w in zip(xs, an) for s in (-1, 1)])
def hastial(h, w, z, alto, y, g, mat, r=.15, paso=.42, an=.3, remate=.34, dos=False):
    """Albardilla y ganchos de un gablete de w metros; g: su grueso hacia atrás."""
    h.moldura([(w / 2, y, z), (0, y, z + alto), (-w / 2, y, z)], (0, -1, 0), [(0, 0), (0, .12), (an * .3, .2), (an, .2), (an, -g)], mat); l = hypot(w / 2, alto); k = int(l / paso); up = an / (w / 2 / l)
    if r: h.repite(lambda: gancho(h, r, mat), [(s * w / 2 * (1 - (i + .5) / k), y - .05, z + alto * (i + .5) / k + up + r * .2) for s in (-1, 1) for i in range(k)])
    if dos: a = 1 - .62 / (w / 2 / l) / (w / 2) * .5; h.repite(lambda: gancho(h, r * .62, mat), [(s * w / 2 * (1 - (i + .5) / k) * a, y - .1, z + alto * a * (i + .5) / k + .06) for s in (-1, 1) for i in range(k)])
    if remate: flor(h, 0, y - .02, z + alto + up * .85, remate, mat)
def cruz_(h, x, y, z, alto, brazo=.8, zc=.69, g=0, e=1.):
    """Cruz de fierro de dos barras, con puntas de trébol, un aro en el cruce y su pararrayos."""
    m = 'hierro_e'; zc *= alto; d, a = .075 * e, .022 * e; pu = [(-.17, .02), (-.1, -.07), (.1, -.07), (.17, .02), (.07, .06), (0, .2), (-.07, .06)]
    with h.en(x, y, z, g):
        for s in (-1, 1): h.caja(s * d - a, -a * 1.5, 0, s * d + a, a * 1.5, alto - .12, m); h.caja(-brazo + .12, -a * 1.5, zc + s * d - a, brazo - .12, a * 1.5, zc + s * d + a, m, base=m); h.tubo([(s * .16 * e, 0, zc + .16 * e), (s * .36 * e, 0, zc + .36 * e)], [.04, .015], m, 4, False); h.tubo([(s * .16 * e, 0, zc - .16 * e), (s * .36 * e, 0, zc - .36 * e)], [.04, .015], m, 4, False)
        for u, v, c, s in ((0, alto - .16, 1, 0), (brazo - .16, zc, 0, 1), (-brazo + .16, zc, 0, -1), (0, .12, 1, 0)): h.losa([(u + p * e * c + q * e * s, v + q * e * c - p * e * s) for p, q in pu], -.05, .05, m)
        h.moldura([(.17 * e * cos(pi * i / 6), -.03, zc + .17 * e * sin(pi * i / 6)) for i in range(12)], (0, -1, 0), [(0, -.06), (0, .02), (.05, .02), (.05, -.06)], m, cerrada=True); h.torno([(.2, 0), (.2, .06), (.07, .2), (.05, .3)], m, n=8); h.torno([(.025, alto), (.004, alto * 1.24)], m, n=4)
# ---- la fachada ----
def dentado(P, sale=.12, paso=.36):
    """Orilla de un gablete con los bloques salidos, de abajo a la derecha a la punta."""
    o = []
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        L = hypot(x1 - x0, z1 - z0); k = max(1, int(L / paso)); nx, nz = (z1 - z0) / L * sale, -(x1 - x0) / L * sale
        for i in range(k): a, b = i / k, (i + .58) / k; o += [(x0 + (x1 - x0) * a, z0 + (z1 - z0) * a), (x0 + (x1 - x0) * a + nx, z0 + (z1 - z0) * a + nz), (x0 + (x1 - x0) * b + nx, z0 + (z1 - z0) * b + nz), (x0 + (x1 - x0) * b, z0 + (z1 - z0) * b)]
    return o + [P[-1]]
def portada(h, w, zp, gab, central):
    """w: ancho de la puerta; zp: su alto; gab: la punta del gablete."""
    J, zt, ht, pie = (2., 6., 1.85, 7.3) if central else (1.75, 5.4, 1.5, 7.); y0 = -.85; d = gab - pie; D = dentado([(J, pie), (J * .8, pie + d * .36), (J * .52, pie + d * .68), (.36, pie + d * .93)], .1, .34) + [(.36, gab)]; F = .74; tim = vano('ojival', 0, zt, w, ht, 14, F); arc = lambda q: vano('ojival', 0, zt, w + 2 * q, ht + q, 14, F)
    c = [(w / 2, 0), (J, 0), (J, pie - .02)] + D + [(-x, z) for x, z in D[::-1]] + [(-J, pie - .02), (-J, 0), (-w / 2, 0), (-w / 2, zp - .38), (-w / 2 + .26, zp - .12), (-w / 2 + .26, zp), (w / 2 - .26, zp), (w / 2 - .26, zp - .12), (w / 2, zp - .38)]; h.losa(c, y0, -.02, 'portal_e', atras=False, huecos=[tim])
    for q, s, e, m in ((.0, .06, .12, 'mold_r'), (.13, .16, .26, 'rojiza'), (.42, .24, .14, 'mold_r')): p = arc(q); h.moldura([(x, y0, z) for x, z in p[1:] + p[:1]], (0, -1, 0), [(0, -.12), (0, s), (e * .5, s + .04), (e, s), (e, 0)], m)
    zd = zp + .16
    with h.en(0, 0, zd): h.losa(rect(-w / 2 - .12, 0, w / 2 + .12, zt - .14 - zd), y0 - .08, y0 + .1, 'portal_e' if central else 'rosa_l', atras=False)
    h.caja(-w / 2 - .3, y0 - .13, zt - .14, w / 2 + .3, y0 + .1, zt, 'rosa_l', base='rosa_l'); h.barrido([(-w / 2 - .02, y0), (w / 2 + .02, y0)], [(0, zp - .02), (.09, zp + .02), (.09, zp + .14), (0, zp + .18)], 'mold_r', cerrado=False)
    with h.fino(2.2):   # el relieve blanco del tímpano, casi al ras
        h.plano([(x, y0 + .1, z) for x, z in arc(.03)], 'marmol_e'); A = ((-.5, .6, 0), (.5, .6, 0), (-.17, .3, 0)) if central else ((0, .74, 1), (-.42, .5, 0), (.42, .5, 0))
        for u, a, k in A: h.figura(u * w * .56, y0 + .08, zt + .03, ht * a, 'marmol_e', n=10, brazo=bool(k), tocado='aureola' if k and not central else None, pliegues=5, an=.72)
        if central: h.figura(0, y0 + .06, zt + ht * .26, ht * .66, 'marmol_e', n=10, brazo=False, tocado='aureola', pliegues=3, an=.7); h.caja(-.05, y0 + .04, zt + .2, .05, y0 + .14, zt + ht * .97, 'marmol_e'); h.caja(-.58, y0 + .0, zt + ht * .72, .58, y0 + .12, zt + ht * .79, 'marmol_e', base='marmol_e')
        else: h.caja(-w * .36, y0 - .04, zt, w * .36, y0 + .1, zt + .1, 'marmol_e')
    h.plano([(-w / 2 - .05, .35, 0), (w / 2 + .05, .35, 0), (w / 2 + .05, .35, zp), (-w / 2 - .05, .35, zp)], 'negro')
    if central:
        with h.fino(1.6), h.en(0, .3): h.porton(w - .04, zp - .06, 'puerta_e', filas=2); [h.moldura([(x, -.12, z) for x, z in (lambda p: p[1:] + p[:1])(vano('ojival', s * w / 4, zp * .52, w * .36, zp * .36, 10))], (0, -1, 0), [(0, 0), (0, .05), (.07, .05), (.07, 0)], 'puerta_e') for s in (-1, 1)]; [h.plano([(x, -.125, z) for x, z in vano('ojival', s * w / 4, zp * .54, w * .3, zp * .32, 10)], 'vitral_e') for s in (-1, 1)]
        h.disco(0, y0 - .05, 9.45, .34, 'marmol_e', 18); h.bulto(0, y0 - .06, 9.4, .17, .06, .22, 'marmol_e', 7, 4); h.moldura([(.35 * cos(2 * pi * i / 18), y0, 9.45 + .35 * sin(2 * pi * i / 18)) for i in range(18)], (0, -1, 0), [(0, 0), (0, .1), (.13, .1), (.13, 0)], 'mold_r', cerrada=True)
    h.repite(lambda: gancho(h, .15, 'rojiza'), [(s * x, y0 + .1, z + .06) for x, z in D[2::4] for s in (-1, 1)]); h.caja(-.36, y0 - .04, gab - .02, .36, y0 + .5, gab + .16, 'rojiza', base='rojiza')
    for s in (-1, 1):   # pilares a los lados: los del centro llevan un santo en su repisa; los otros, un pináculo con su nicho
        if central:
            x = s * 2.52; h.caja(x - .56, -1.05, 0, x + .56, .1, 9.75, 'portal_e'); h.caja(x - .62, -1.11, 0, x + .62, .1, 1.02, 'basa_e'); h.barrido(rect(x - .62, -1.11, x + .62, .1), [(0, 0), (.05, .05), (.05, .11), (-.06, .22)], 'rojiza', z=1.02); [h.barrido(rect(x - .56, -1.05, x + .56, .1), [(0, -.1), (.09, 0), (.09, .1), (0, .18)], 'rojiza', z=z) for z in (5.1, 9.7)]; h.torno([(.12, 5.75), (.34, 6.25), (.42, 6.4), (.42, 6.85), (0, 6.9)], 'rojiza', x, -1.12, n=8); h.figura(x, -1.22, 6.88, 1.58, 'marmol_e', n=16, tocado='velo' if s < 0 else None, an=.7); h.losa([(x - .4, 8.62), (x + .4, 8.62), (x + .4, 8.8), (x, 9.5), (x - .4, 8.8)], -1.5, -1., 'rojiza', atras=False)
            for q in (-.38, .38): h.torno([(.1, 0), (.1, 2.9)], 'rojiza', x + q, -1.12, 6.8, n=5); gancho_ = [(x + q, -1.12, 9.8)]; h.repite(lambda: flor(h, 0, 0, 0, .11, 'rojiza'), gancho_)
        else:
            x = s * 1.98; h.caja(x - .24, -1., 0, x + .24, .1, 8.2, 'portal_e'); h.caja(x - .3, -1.06, 0, x + .3, .1, 1.02, 'basa_e'); h.barrido(rect(x - .3, -1.06, x + .3, .1), [(0, 0), (.04, .05), (.04, .11), (-.06, .2)], 'rojiza', z=1.02); h.barrido(rect(x - .24, -1., x + .24, .1), [(0, -.1), (.09, 0), (.09, .12), (0, .2)], 'rojiza', z=6.2); h.figura(x, -1.06, 6.95, .8, 'marmol_e', n=8, brazo=False, an=.7)
            with h.en(x, -.72, 8.15): pinaculo(h, .42, .35, 1.4, 'rojiza', .05, 4, 4)
def pin(h, z, w, alto, mat):
    with h.en(0, 0, z): pinaculo(h, w, alto * .42, alto, mat, .05, 4, 5)

def roseton(h, z):
    """Pánel blanco de 5.4 m con el rosetón de dieciséis pétalos."""
    q = 2.7; c = z + q; cir = lambda r, n: [(r * cos(2 * pi * i / n), c + r * sin(2 * pi * i / n)) for i in range(n)]; h.losa(rect(-q, z, q, z + 2 * q), -.2, 0, 'marmol_e', atras=False, huecos=[cir(1.72, 32)])
    h.moldura([(x, -.2, y) for x, y in ((-q, z), (q, z), (q, z + 2 * q), (-q, z + 2 * q))], (0, -1, 0), [(-.32, 0), (-.32, .05), (-.24, .05), (-.16, .1), (0, .1), (.05, -.2)], 'marmol_e', cerrada=True)
    for r, e, s, p in ((1.72, .2, .11, -.05), (2.2, .12, .07, 0), (2.36, .1, .12, 0)): h.moldura([(x, -.2, y) for x, y in cir(r, 40)], (0, -1, 0), [(0, p), (0, s), (e * .6, s), (e, 0)], 'marmol_e', cerrada=True)
    P = [[((.32 + .03 * (i % 2)) * cos(pi * i / 16), c + (.32 + .03 * (i % 2)) * sin(pi * i / 16)) for i in range(32)]]; an = [pi / 16 + pi / 8 * i for i in range(16)]
    for a in an:
        g = lambda r, t: (r * cos(a + t / r), c + r * sin(a + t / r)); P.append([g(.54, -.035), g(1.27, -.155), g(1.36, -.13), g(1.4, 0), g(1.36, .13), g(1.27, .155), g(.54, .035)]); P.append([(1.49 * cos(a) + .075 * cos(2 * pi * i / 7), c + 1.49 * sin(a) + .075 * sin(2 * pi * i / 7)) for i in range(7)]); b = a + pi / 16; P.append([(1.7 * cos(b + e), c + 1.7 * sin(b + e)) for e in (-.115, 0, .115)] + [(1.5 * cos(b), c + 1.5 * sin(b))])
    h.losa(cir(1.76, 32), -.15, -.03, 'marmol_e', atras=False, huecos=P, fondo='vitral_e'); h.moldura([(x, -.15, y) for x, y in cir(.36, 16)], (0, -1, 0), [(0, 0), (0, .05), (.1, .05), (.12, 0)], 'marmol_e', cerrada=True)
    h.repite(lambda: h.moldura([(.2 * cos(t), -.15, .2 * sin(t)) for t in np.linspace(0, 2 * pi, 13)[:-1]], (0, -1, 0), [(0, 0), (0, .03), (.05, .03), (.06, 0)], 'marmol_e', cerrada=True), [(1.47 * cos(a), 0, c + 1.47 * sin(a)) for a in an]); h.repite(lambda: h.disco(0, 0, 0, .05, 'hueco_e', 6), [(2.05 * cos(pi / 16 * i + .1), -.205, c + 2.05 * sin(pi / 16 * i + .1)) for i in range(32)])
    for sx in (-1, 1):
        for sz in (-1, 1): h.moldura([(sx * 2.08 + p, -.2, c + sz * 2.12 + v) for p, v in circulo(0, 0, .17, 10)], (0, -1, 0), [(-.06, 0), (-.03, .05), (.03, .05), (.06, 0)], 'marmol_e', cerrada=True); h.bulto(sx * 2.08, -.2, c + sz * 2.12, .09, .06, .13, 'marmol_e', 6, 4); h.bulto(sx * 1.72, -.2, c + sz * 2.24, .17, .05, .06, 'marmol_e', 6, 4); h.bulto(sx * 2.22, -.2, c + sz * 1.72, .06, .05, .17, 'marmol_e', 6, 4)
def fachada(h):
    # calle central
    w = 7.52; Z = 22.6; AP = 29.1; h.muro((-w / 2, 0), (w / 2, 0), 11.1, Z, 'rosa_e', contorno=[(0, 11.1), (w, 11.1), (w, Z), (w / 2, AP), (0, Z)]); h.muro((-w / 2, 0), (w / 2, 0), -2, 11.1, 'sillar_b', [dict(tipo='rect', u=w / 2, z=-1.9, w=3., h=8.6, prof=.5)])
    portada(h, 2.6, 4.65, 11.65, True); b = lambda z, p: h.barrido([(-w / 2, 0), (w / 2, 0)], [(0, -.25), (p, -.1), (p, .1), (0, .22)], 'mold_r', cerrado=False, z=z, tapas=False); b(11.4, .2); b(14.1, .1); b(19.98, .14); b(22.95, .2)
    xs, an = [-2.8625, -1.9375, -1.0125, 0, 1.0125, 1.9375, 2.8625], [.925] * 3 + [1.1] + [.925] * 3; arqueria(h, xs, an, 11.62, 1.7, -.22, 0, 'mold_r'); arqueria(h, xs, an, 20.2, 1.75, -.22, 0, 'mold_r'); roseton(h, 14.38)
    for s in (-1, 1):   # lancetas ciegas a los lados del rosetón
        for z in (14.55, 17.25):
            with h.en(s * 3.22, 0, z): nicho(h, .78, 2.3, 'mold_r', -.18)
    with h.fino(3.5): t = [(-1.3, 23.95), (1.3, 23.95), (0, 26.3)]; h.plano([(x, -.03, z) for x, z in t], 'mosaico3', org=(-1.42, 23.92))
    h.moldura([(x, -.02, z) for x, z in t], (0, -1, 0), [(0, 0), (0, .12), (.1, .18), (.24, .18), (.3, .06)], 'mold_r', cerrada=True); h.plano([(x, -.02, z) for x, z in ((-2.75, 23.25), (2.75, 23.25), (0, 28.05))], 'rosa_l', [[(x, -.02, z) for x, z in t]]); h.moldura([(x, -.02, z) for x, z in ((-2.75, 23.25), (2.75, 23.25), (0, 28.05))], (0, -1, 0), [(0, 0), (0, .08), (.1, .12), (.18, 0)], 'mold_r', cerrada=True)
    hastial(h, w, Z, AP - Z, 0, .7, 'mold_r', .19, .4, .3, 0, True); h.plano([(w / 2, .7, Z), (-w / 2, .7, Z), (0, .7, AP)], 'muro_e'); h.torno([(.3, 0), (.24, .3), (.16, .5), (.3, .68), (.13, .85)], 'mold_r', 0, .2, AP + .35, n=8)
    with h.en(0, .2, 30.15): K = lambda e: [(p * e, q) for p, q in ((.13, 0), (.13, .95), (.3, 1.0), (.42, .93), (.6, 1.08), (.6, 1.26), (.42, 1.41), (.3, 1.34), (.13, 1.39), (.13, 1.6), (.2, 1.72), (.08, 1.95))]; h.losa(K(1) + [(-x, z) for x, z in K(1)[::-1]], -.12, .12, 'mold_r')   # la cruz, de piedra rosa
    # dentículos bajo la albardilla
    for s in (-1, 1):
        l = hypot(w / 2, AP - Z); k = 26; h.repite(lambda: h.caja(-.07, -.16, -.09, .07, 0, .09, 'mold_r', base='mold_r'), [(s * (w / 2 - .3) * (1 - (i + .5) / k), 0, Z + .2 + (AP - Z - .7) * (i + .5) / k) for i in range(k)])
    # calles laterales
    for s in (-1, 1):
        with h.en(s * 8.72, 0):
            w = 5.6; Z, AP = 17.7, 22.4; h.muro((-w / 2, .1), (w / 2, .1), 11.1, Z, 'rosa_e', contorno=[(0, 11.1), (w, 11.1), (w, Z), (w / 2, AP), (0, Z)]); h.muro((-w / 2, .1), (w / 2, .1), -2, 11.1, 'sillar_b', [dict(tipo='rect', u=w / 2, z=-1.9, w=2.6, h=8., prof=.5)])
            with h.en(0, .1):
                portada(h, 2.2, 4.3, 9.75, False); b = lambda z, p: h.barrido([(-w / 2, 0), (w / 2, 0)], [(0, -.25), (p, -.1), (p, .1), (0, .22)], 'mold_r', cerrado=False, z=z, tapas=False); b(11.4, .2); b(14.5, .16); arqueria(h, [-2.05, -1.05, 0, 1.05, 2.05], [.95, .98, .98, .98, .95], 11.62, 1.7, -.22, 0, 'mold_r', (1, 2, 3))
                with h.fino(3.5): m = [(-1.5, 15.3), (1.5, 15.3), (1.5, 17.6), (0, 19.9), (-1.5, 17.6)]; h.plano([(x, -.03, z) for x, z in m], 'mosaico1' if s < 0 else 'mosaico2', org=(-1.6, 15.2)); h.moldura([(x, -.02, z) for x, z in m], (0, -1, 0), [(0, 0), (0, .12), (.1, .18), (.26, .18), (.34, .06), (.6, .05), (.6, 0)], 'mold_r', cerrada=True); h.repite(lambda: h.caja(-.05, -.1, -.05, .05, 0, .05, 'mold_r', base='mold_r'), [(x, 0, z) for a, c in zip(m, m[1:] + m[:1]) for x, z in [(a[0] * 1.29 * (1 - t) + c[0] * 1.29 * t, 17.4 + (a[1] - 17.4) * 1.16 * (1 - t) + (c[1] - 17.4) * 1.16 * t) for t in np.linspace(.03, .97, 14)]])
                hastial(h, w, Z, AP - Z, 0, .6, 'mold_r', .19, .4, .3, 0, True); flor(h, 0, .2, AP + .3, .34, 'mold_r', 1.9); h.plano([(w / 2, .6, Z), (-w / 2, .6, Z), (0, .6, AP)], 'muro_e')
    # contrafuertes
    A = (5.1, -11.05, -14.3, 17.4, -19.72, 22.95)
    for s in (-1, 1):
        x = s * 4.82; q = pilar(h, x, .35, 1.0, 24.85, A); corona(h, x, .35, 25.25, q, 5.65, 'rem_e', 1.02, 1.05, .5, .125, 8, .82, 1.95, arcos=True)
        for z, al in ((11.95, 1.75), (20.6, 1.75)):
            with h.en(x, .35 - q - .02, z): nicho(h, .66, al, 'mold_e', -.14, .05)
        for g in (0, 90, -90):   # el rombo bajo la corona
            with h.en(x, .35, 23.95, g): h.losa([(0, -.56), (.27, 0), (0, .56), (-.27, 0)], -q - .1, -q + .02, 'mold_e', atras=False, huecos=[[(0, -.34), (.15, 0), (0, .34), (-.15, 0)]], fondo='rem_e'); h.bulto(0, -q - .04, 0, .07, .06, .16, 'mold_e', 6, 4)
    for x, y, a, l in ((-12.6, .75, 1.3, (0, 1, 2, 3)), (12.62, .1, 1.15, (0, 2, 3)), (13.72, 1.4, .92, (0, 1, 2))):   # el del poniente es uno; el del oriente, dos pegados
        q = pilar(h, x, y, a, 20.2, A[:4]); corona(h, x, y, 20.5, q, 5.2, 'rem_e', 1.2 if a > 1 else 1., 1.3 if a > 1 else 1.1, .42, .115, 8, .84, 2.6, .31 if a > 1 else 0, lados=l)
        if y < 1:
            with h.en(x, y - q - .02, 11.95): nicho(h, .7, 1.75, 'mold_e', -.14, .05)

# ---- la torre del reloj ----
def contorno(a, b, c, f):
    """Planta de la torre: pilares en las esquinas de medio lado a a b y paños a f del centro, con chaflán c."""
    e = [(b, -f), (b, -a), (a - c, -a), (a, -a + c), (a, -b), (f, -b)]; o = []
    for i in range(4): t = pi / 2 * i; o += [(x * cos(t) - y * sin(t), x * sin(t) + y * cos(t)) for x, y in e]
    return o
def campanario(h):
    """Una cara del campanario, desde su umbral: tres lancetas, tres rosetas y una capucha de hojas."""
    f = 1.335; h.losa(vano('ojival', 0, 0, 2.4, 5.8, 14, f), .2, .44, 'mold_e', huecos=[vano('ojival', u, .06, .6, q, 7) for u, q in ((-.74, 4.), (0, 4.25), (.74, 4.))] + [lob(x, z, r, 8, 2) for x, z, r in ((-.4, 4.6, .3), (.4, 4.6, .3), (0, 5.2, .27))])
    h.repite(lambda: h.torno([(.11, 0), (.11, .12), (.065, .2), (.065, 3.), (.12, 3.14), (.12, 3.26)], 'mold_e', n=6), [(x, .18, .04) for x in (-1.12, -.37, .37, 1.12)])
    A = lambda w, z, q, k: (lambda p: p[1:] + p[:1])(vano('ojival', 0, z, w, q, 14, k)); a, m, b = A(3.2, 2.95, 3.18, 1.2), A(3.7, 2.95, 3.36, 1.06), A(4.3, 2.95, 3.56, .93); c = A(2.5, 0, 5.88, f); h.moldura([(x, 0, z) for x, z in c], (0, -1, 0), [(0, 0), (0, .06), (.09, .1), (.16, .04), (.16, 0)], 'mold_e')
    h.losa(b + a[::-1], -.2, 0, 'rem_e', atras=False); h.moldura([(x, -.2, z) for x, z in a], (0, -1, 0), [(0, 0), (0, .07), (.1, .07), (.12, 0)], 'mold_e'); L = [hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(m, m[1:])]; T = sum(L)
    def corre(P, k):   # k puntos repartidos sobre la curva
        S = np.concatenate([[0], np.cumsum([hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(P, P[1:])])]); t = (np.arange(k) + .5) / k * S[-1]; return list(zip(np.interp(t, S, [p[0] for p in P]), np.interp(t, S, [p[1] for p in P])))
    h.repite(lambda: gancho(h, .1, 'osc_e'), [(x, -.23, z) for x, z in corre(m, 28)]); h.repite(lambda: gancho(h, .115, 'osc_e'), [(x, -.1, z) for x, z in corre(b, 28)]); flor(h, 0, -.1, 6.45, .27, 'rem_e', .8); [h.torno([(.02, 0), (.2, .16), (.24, .3), (0, .32)], 'mold_e', s * 1.87, -.06, 2.66, n=6) for s in (-1, 1)]
    h.losa(rect(-1.1, -.86, 1.1, -.2), -.05, 0, 'mold_e', atras=False, huecos=[lob(x, -.54, .21, 4, 2) for x in (-.7, 0, .7)], fondo='hueco_e'); h.caja(-1.3, -.14, -.1, 1.3, .3, .03, 'mold_e', base='mold_e')
def torre(h):
    A, B, C, F = 4.08, 2.15, .5, 3.6; con = contorno(A, B, C, F)
    for z0, z1, mat in ((1.3, 11.1, 'sillar_b'), (11.1, 35.3, 'sillar_e')):
        for i in range(4): h.barrido(con[6 * i:6 * i + 6], [(0, z0), (0, z1)], mat, cerrado=False, tapas=False)
    h.barrido(con, [(.34, -2), (.34, .86)], 'basa_e'); h.barrido(con, [(.34, .86), (.41, .92), (.41, 1.), (.27, 1.08), (.27, 1.14), (.12, 1.25), (0, 1.35)], 'rojiza')
    for z in (4.95, 5.35, 10.9, 11.35, 17.1, 25.55, 26.25): h.barrido(con, [(0, -.14), (.1, -.07), (.1, .0), (.02, .07), (0, .12)], 'mold_e', z=z)
    h.barrido(con, [(0, -.3), (.11, -.24), (.11, -.17), (.035, -.14), (.035, .2), (0, .22)], 'ocre_e', z=34.7)
    h.tapa(con, 35.3, 'rem_e')
    for g in range(4):
        with h.en(0, 0, 0, 90 * g):
            w = 2 * B; sur = g == 0; v = [dict(tipo='ojival', u=w / 2, z=.95, w=1., h=2.2, prof=.5, fondo='vitral_e', n=8, marco=(.18, .08, 'mold_r'))] if sur else []; v += [dict(tipo='ojival', u=w / 2, z=6.6, w=.78, h=2.1, prof=.5, fondo='negro', n=8, marco=(.16, .1, 'mold_r'))]
            h.muro((-B, -F), (B, -F), -2, 11.1, 'sillar_b', v); h.muro((-B, -F), (B, -F), 11.1, 25.4, 'sillar_e', [dict(tipo='ojival', u=w / 2, z=18.4, w=1.5, h=3.2, prof=.6, n=12)]); h.muro((-B, -F), (B, -F), 25.4, 35.3, 'sillar_e', [dict(tipo='ojival', u=w / 2, z=26.5, w=2.4, h=5.8, prof=.6, n=14, f=1.335)])
            q = [(x, -3., z) for x, z in rect(-3., 26.3, 3., 34.5)]; h.plano(q[::-1], 'sillar_c', [[(x, -3., z) for x, z in vano('ojival', 0, 26.5, 2.4, 5.8, 14, 1.335)][::-1]])   # por dentro
            with h.en(0, -F):
                h.moldura([(.86, 0, 7.6)] + [(.86 * cos(t), 0, 8.1 + .86 * sin(t)) for t in np.linspace(0, pi, 11)] + [(-.86, 0, 7.6)], (0, -1, 0), [(0, 0), (0, .16), (.16, .2), (.2, 0)], 'mold_e')
                with h.en(0, 0, 18.4): traceria(h, 1.5, 3.2, 2, 'mold_e', .22, .42, 'hueco_e'); marco_ventana(h, 1.5, 3.2, 1.75); h.repite(lambda: pinaculo(h, .24, .75, 2.5, 'mold_e', .04, 4, 4), [(s * 1.32, -.13, 2.1) for s in (-1, 1)]); h.losa(rect(-.95, -.72, .95, -.12), -.08, 0, 'mold_e', atras=False, huecos=[lob(x, -.42, .21, 4, 2) for x in (-.45, .45)], fondo='hueco_e'); h.caja(-1.05, -.16, -.12, 1.05, 0, .02, 'mold_e', base='mold_e')
                with h.en(0, 0, 26.5): campanario(h)
                h.repite(lambda: h.losa([(0, -.23), (.2, 0), (0, .23), (-.2, 0)], -.08, .02, 'rem_e', atras=False), [(-1.86 + .531 * i, 0, 35.1) for i in range(8)])
                # el reloj: la carátula hundida en un marco de escalones, bajo su gablete
                [h.barrido([(-B, 0), (B, 0)], [(0, -.12), (.09, -.06), (.09, 0), (0, .08)], 'mold_e', cerrado=False, z=z, tapas=False) for z in (35.45, 35.72)]; W = [(-B, 35.2), (B, 35.2), (B, 38.9), (0, 41.85), (-B, 38.9)]; M = [(-1.88, 36.05), (1.88, 36.05), (1.88, 38.62), (0, 41.3), (-1.88, 38.62)]; p = [(-1.25, 36.6), (1.25, 36.6), (1.25, 38.55), (0, 40.5), (-1.25, 38.55)]
                h.plano([(x, 0, z) for x, z in W], 'sillar_e', [[(x, 0, z) for x, z in M]]); h.plano([(x, .34, z) for x, z in M], 'sillar_e'); h.moldura([(x, .34, z) for x, z in M], (0, -1, 0), [(-.24, 0), (-.24, .1), (-.14, .14), (-.14, .26), (-.03, .3), (-.03, .4), (.07, .4), (.1, .34)], 'mold_e', cerrada=True); h.plano([(B, .8, 38.9), (-B, .8, 38.9), (0, .8, 41.85)], 'sillar_e')
                with h.fino(4.5): h.plano([(x, .3, z) for x, z in p], 'reloj_e', org=(-1.3, 36.6))
                h.moldura([(x, .34, z) for x, z in p], (0, -1, 0), [(0, 0), (0, .1), (.08, .13), (.13, 0)], 'mold_e', cerrada=True); hastial(h, 2 * B, 38.9, 2.95, 0, .8, 'mold_e', 0, an=.2, remate=0)
                for s in (0, 180):   # hojas grandes que se enroscan sobre la albardilla
                    with h.en(0, .1, 0, s): h.repite(lambda: hoja(h, .22, 'rem_e'), [(B * (1 - t) + .13, 0, 38.9 + 2.95 * t + .17) for t in np.linspace(.03, .92, 9)])
                h.torno([(.2, 0), (.13, .2), (.12, .55), (.19, .65), (.19, .75), (.1, .85)], 'rem_e', 0, .1, 41.95, n=8); flor(h, 0, .1, 42.75, .43, 'rem_e', 1.65)
                # cuatro arcos ciegos con gablete; al sur salen más y cargan el balcón
                arqueria(h, [-1.5, -.5, .5, 1.5], [1.] * 4, 12., 1.85, -.62 if sur else -.3, 0, 'mold_e', claro='sillar_e')
                if sur: h.caja(-2.05, -1.5, 14.92, 2.05, .1, 15.08, 'techo_o', base='mold_r'); [h.caja(x - .27, -1.35, 15.12, x + .27, -.95, 16.15, 'blanco') for x in (-1.1, 1.75)]
    h.tapa(rect(-3., -3., 3., 3.), 26.3, 'techo_o'); h.tapa(rect(-3., -3., 3., 3.), 34.5, 'sillar_c', abajo=True); h.caja(-3., -.1, 30.4, 3., .1, 30.62, 'rojiza', base='rojiza'); h.repite(lambda: h.torno([(.62, 0), (.56, .1), (.43, .45), (.36, .8), (.2, .98), (.05, 1.02), (.05, 1.3)], 'bronce', n=14), [(x, 0, 29.1) for x in (-1., 1.)])
    # pilares de las esquinas, ya de ocho lados, y la aguja: una pirámide cuadrada con las esquinas cortadas
    c = cos(pi / 8)
    for sx in (-1, 1):
        for sy in (-1, 1): h.torno([(r / c, z) for r, z in ((.96, 35.3), (.96, 35.45), (1.08, 35.55), (1.08, 35.68), (.96, 35.8), (.96, 37.85), (1.06, 37.95), (1.06, 38.08), (.96, 38.2), (.96, 39.0))], 'sillar_e', sx * 3.12, sy * 3.12, n=8, suave=False, g=22.5); corona(h, sx * 3.12, sy * 3.12, 39.15, .96, 6.45, 'rem_e', .98, .88, .48, .105, 8, .8, 1.95)
    a = lambda z: 2. - .1655 * (z - 41.9) if z < 51.6 else .39; Z = (38.6, 51.6, 52.3); N = (39.3, 40.6, 41.9, 43.15, 44.4, 45.5, 46.6, 47.85, 48.75, 49.55, 50.3, 51., 51.95)
    for i in range(4):
        with h.en(0, 0, 0, 90 * i): [h.plano([(-.735 * a(p), -a(p), p), (.735 * a(p), -a(p), p), (.735 * a(q), -a(q), q), (-.735 * a(q), -a(q), q)], 'aguja_e') for p, q in zip(Z, Z[1:])]
        with h.en(0, 0, 0, 90 * i + 45): [h.plano([(-.1874 * a(p), -1.2268 * a(p), p), (.1874 * a(p), -1.2268 * a(p), p), (.1874 * a(q), -1.2268 * a(q), q), (-.1874 * a(q), -1.2268 * a(q), q)], 'aguja_e') for p, q in zip(Z, Z[1:])]
        for e in (-1, 1):   # en cada arista, un haz de tres varas con un capitel de hojas en cada tramo
            with h.en(0, 0, 0, 90 * i + e * 36.3): [h.tubo([(1.241 * a(z) + (.05 if d == 0 else 0), d * (.09 + .035 * a(z)), z) for z in Z], [.075, .045, .04], 'rem_e', 4, False) for d in (-1, 0, 1)]; h.repite(lambda: (h.torno([(.1, -.42), (.12, -.12), (.23, .02), (.25, .09), (.1, .13)], 'rem_e', .02, n=6, filo=50), gancho(h, .15, 'rem_e')), [(1.241 * a(z) + .05, 0, z, .72 + .17 * a(z)) for z in N])
    flor(h, 0, 0, 51.9, .64, 'osc_e', 1.65); cruz_(h, 0, 0, 53.45, 2.5, .8, .69)
def marco_ventana(h, w, H, gab, mat='mold_e'):
    """Columnillas, arco y gablete con ganchos alrededor de una ventana."""
    c = vano('ojival', 0, 0, w + .1, H + .08, 12); h.moldura([(x, 0, z) for x, z in c[1:] + c[:1]], (0, -1, 0), [(0, 0), (0, .14), (.2, .14), (.24, 0)], mat); W = w + 1.1; z0 = H - w * .75; q = [p for p in vano('ojival', 0, 0, w + .5, H + .35, 12) if p[1] > z0 + .02]; h.losa([(-W / 2, z0), (-(w + .5) / 2, z0)] + q[::-1] + [((w + .5) / 2, z0), (W / 2, z0), (0, H + gab)], -.24, 0, mat, atras=False); hastial(h, W, z0, H + gab - z0, -.24, .24, mat, .1, .42, .14, .22)
    for s in (-1, 1): h.caja(s * (W / 2 - .12) - .1, -.26, z0 - .5, s * (W / 2 - .12) + .1, 0, z0, mat, base=mat); h.torno([(.1, 0), (.1, z0 - .5)], mat, s * (w / 2 + .3), -.06, n=6)

# ---- lo de atrás: la nave, el crucero, la linterna con su aguja, el ábside y sus capillas ----
XN, XA, LY, YC, YA, ZP = 5.4, 12.9, 7.1, 34.1, 40.4, 27.2   # paños de la nave y de las laterales, largo de los tramos, centros del crucero y del ábside, lo alto del pretil
EJ, TR = [7.5, 14.6, 21.7, 28.8], [4., 11.05, 18.15, 25.25]
CAP = [(14.7, 39.4), (14.1, 43.2), (11.2, 46.), (7.1, 46.3)]   # esquinas de las capillas, desde el crucero hacia el norte
AB = [(XN, 43.06), (2.36, 46.1), (-2.36, 46.1), (-XN, 43.06)]   # el ábside
ZB = .78   # la iglesia queda sobre seis escalones
A0, A1, ZA0, ZA1 = 3.88, .32, 37.2, 57.6   # la aguja: apotemas y alturas
def lado(s, x, y0, y1): return ((x, y0), (x, y1)) if s > 0 else ((-x, y1), (-x, y0))
def ojo(w, H, f, d): R = w * f; e = R - w / 2; zc = H - sqrt(R * R - e * e); return w + 2 * d, zc + sqrt((R + d) ** 2 - e * e), (R + d) / (w + 2 * d)   # el vano apuntado, corrido d hacia afuera
def ventanon(h, w, H, f, d, vid, k=.55, mat='mold_e', n=14, res=2.4, copete=True):
    """Ventana honda en el marco de la pared, desde su umbral: el vidrio a k metros y un derrame de molduras de d metros hasta el paño."""
    c = vano('ojival', 0, 0, w, H, n, f); W = w / 2 + d
    with h.fino(res): h.plano([(x, k, z) for x, z in c], vid, org=(-w / 2, 0))
    with h.fino(.8): h.moldura([(x, k, z) for x, z in c[1:] + c[:1]], (0, -1, 0), [(0, 0), (0, .1 * k), (.2 * d, .16 * k), (.2 * d, .42 * k), (.42 * d, .5 * k), (.42 * d, .74 * k), (.68 * d, .8 * k), (.68 * d, k), (d, k)] + ([(d, k + .1), (d + .16, k + .1), (d + .2, k)] if copete else []), mat)
    h.plano([(-W, 0, 0), (W, 0, 0), (W, k, 0), (-W, k, 0)], mat)
def pared(h, a, b, z0, z1, mat, vs=(), contorno=None):
    """Muro con ventanas hondas ya con su hueco. vs: (u, z, w, H, f, d)."""
    L = hypot(b[0] - a[0], b[1] - a[1]); P = lambda u, z: (a[0] + (b[0] - a[0]) * u / L, a[1] + (b[1] - a[1]) * u / L, z); hs = []
    for u, z, w, H, f, d in vs: W, Q, F = ojo(w, H, f, d); hs.append([P(*p) for p in vano('ojival', u, z, W, Q, 14, F)])
    h.plano([P(*p) for p in (contorno or rect(0, z0, L, z1))], mat, hs)
def crece(P, d):   # el contorno P corrido d hacia afuera
    o = []
    for i, b in enumerate(P): a, c = P[i - 1], P[(i + 1) % len(P)]; u, v = hypot(b[0] - a[0], b[1] - a[1]), hypot(c[0] - b[0], c[1] - b[1]); n, m = ((b[1] - a[1]) / u, (a[0] - b[0]) / u), ((c[1] - b[1]) / v, (b[0] - c[0]) / v); k = d / (1 + n[0] * m[0] + n[1] * m[1]); o.append((b[0] + (n[0] + m[0]) * k, b[1] + (n[1] + m[1]) * k))
    return o
def lob(x, z, r, k=4, n=3):   # contorno de k lóbulos
    s = {3: .5, 4: .45, 6: .36, 8: .285}[k] * r; d, b = r - s, pi / k; t = d * cos(b) + sqrt(max(0, s * s - (d * sin(b)) ** 2)); a = atan2(t * sin(b), t * cos(b) - d); return [(x + d * cos(p) + s * cos(p + q), z + d * sin(p) + s * sin(p + q)) for p in (pi / 2 + 2 * pi * j / k for j in range(k)) for q in np.linspace(-a, a, n + 2)[:-1]]
def tre(x, z, r, n=3):   # contorno de un trébol
    o = []
    for t in (pi / 2, pi / 2 + 2 * pi / 3, pi / 2 + 4 * pi / 3): o += [(x + .5 * r * cos(t) + .5 * r * cos(t + a), z + .5 * r * sin(t) + .5 * r * sin(t + a)) for a in np.linspace(-1.95, 1.95, n + 2)]
    return o
def pretil(h, camino, z, alto=1.4, r=.34, paso=1., mat='mold_e', cop='mold_e', e=.22, cerrado=False, aro=True, fin=.12):
    """Pretil de tréboles calados entre dos cordones."""
    n = len(camino)
    for i in range(n if cerrado else n - 1):
        a, b = camino[i], camino[(i + 1) % n]
        if hypot(a[0] - b[0], a[1] - b[1]) < .8: continue
        with h.frente(a, b, z) as L:
            k = max(1, int((L - .1) / paso)); g = (L - .1) / k; t = alto * .84; zc = t * .47; X = [(j + .5 - k / 2) * g for j in range(k)]; h.losa(rect(-L / 2, 0, L / 2, t), -e / 2, e / 2, mat, huecos=[tre(x, zc, r) for x in X]); h.caja(-L / 2, -e / 2 - fin * .6, t, L / 2, e / 2 + fin * .4, alto, cop, base=cop); h.caja(-L / 2, -e / 2 - fin * .6, -.1, L / 2, 0, .06, cop, base=cop)
            if aro: h.repite(lambda: h.moldura([(x, -e / 2, q) for x, q in circulo(0, 0, r * 1.12, 12)], (0, -1, 0), [(0, 0), (0, .05), (.07, .05), (.07, 0)], mat, cerrada=True), [(x, 0, zc) for x in X])
def vent(h, x, y, z): h.torno([(.1, 0), (.1, .75), (.2, .78), (.2, .86), (.06, 1.)], 'lamina', x, y, z, n=8, filo=40)
def cabo(h, x, y, z, w, alto, mat='sillar_e', e=.1):   # remate de un estribo chico: bloque con su cornisa y una punta baja
    c = rect(x - w / 2, y - w / 2, x + w / 2, y + w / 2); h.prisma(c, z, z + alto, mat, tapa=False); h.barrido(c, [(0, -.12), (e, 0), (e, .14), (0, .2)], 'mold_e', z=z + alto); h.piramide(x, y, z + alto + .16, w, w * .32, 'mold_e', 4, 45)
def arbotante(h, s):
    """Una banda delgada y recta de la nave al pretil de la lateral: albardilla roja, un renglón de claros y, junto al muro, una tornapunta hasta su pie."""
    x1, z0, m = 12.55, 22.3, .69; Z = lambda x, d=0: z0 - m * (x - XN) + d; p = lambda *q: [(s * x, z) for x, z in q][::s]; n = 15; g = (x1 - XN - .5) / n
    h.losa(p((XN, Z(XN, -.36)), (x1, Z(x1, -.36)), (x1, Z(x1)), (XN, Z(XN))), -.17, .17, 'osc_e'); h.losa(p((XN, Z(XN)), (x1, Z(x1)), (x1, Z(x1, .15)), (XN, Z(XN, .15))), -.25, .25, 'techo_o')
    for sy in (-1, 1): h.repite(lambda: h.losa([(-.13, .13 * m - .2), (.13, -.13 * m - .2), (.13, -.13 * m), (-.13, .13 * m)][::1], sy * .17 - .04, sy * .17 + .04, 'mold_e') if s > 0 else h.losa([(-.13, -.13 * m - .2), (.13, .13 * m - .2), (.13, .13 * m), (-.13, -.13 * m)], sy * .17 - .04, sy * .17 + .04, 'mold_e'), [(s * (XN + .5 + g * (i + .5)), 0, Z(XN + .5 + g * (i + .5), -.24)) for i in range(n)])
    h.losa(p((XN, Z(XN, -1.0)), (XN + .5, Z(XN + .5, -.62)), (XN + 1.2, Z(XN + 1.2, -.36)), (XN, Z(XN, -.36))), -.17, .17, 'osc_e'); h.losa(p((XN, 17.95), (XN + .4, 17.95), (7.75, Z(7.75, -.3)), (7.35, Z(7.35, -.3))), -.16, .16, 'osc_e')
def rombo(h, z, q, w, l, mat='rem_e'):   # un rombo realzado en cada cara de un bloque de medio lado q
    for g in range(4):
        with h.en(0, 0, z, 90 * g): h.losa([(0, -l), (w, 0), (0, l), (-w, 0)], -q - .07, -q + .02, mat, atras=False)
def estribo(h, s, y, alto):
    """Estribo de la nave lateral. Los de las orillas acaban en un bloque con rombos y un pináculo; los de en medio, en cuatro gabletes con medallón, cuatro pináculos chicos y una aguja."""
    zc = 17.9 if alto else 17.8
    for w, x, z0, z1 in ((.8, 15., -2, 12.4), (.7, 14.85, 12.4, zc)):
        c = rect(*sorted((s * (XA - .2), s * x))[:1], y - w, sorted((s * (XA - .2), s * x))[1], y + w); h.prisma(c, z0, z1, 'sillar_e', 'mold_e')
        if z0 < 0: h.barrido(c, [(.28, -2), (.28, 1.1), (.1, 1.35), (0, 1.5)], 'zocalo_e')
        h.barrido(c, [(0, -.24), (.13, -.1), (.13, .06), (0, .24), (-.3, .3)], 'mold_e', z=z1 if z0 < 0 else z1 - .1)
    with h.en(s * 14.05, y, 0):
        q = .86 if alto else .64; c = rect(-q, -q, q, q); zt = 20.7 if alto else 19.1; h.prisma(c, zc, zt, 'sillar_e', tapa=False); h.barrido(c, [(0, -.2), (.14, -.06), (.14, .08), (0, .2)], 'mold_e', z=zt); h.tapa(c, zt + .2, 'mold_e')
        if not alto:
            rombo(h, 18.45, q, .24, .42)
            with h.en(0, 0, zt + .1): pinaculo(h, .42, .55, 2.15, 'rem_e', .06, 4, 5)
            return
        for i in range(4):
            with h.en(0, 0, 0, 90 * i): h.losa([(-q * .92, zt), (q * .92, zt), (0, zt + 1.55)], -q - .06, -q + .3, 'sillar_e'); hastial(h, q * 1.84, zt + .02, 1.55, -q - .06, .34, 'rem_e', .075, .28, .13, .17); h.moldura([(p, -q - .06, v) for p, v in circulo(0, zt + .52, .3, 12)], (0, -1, 0), [(-.1, 0), (-.1, .05), (0, .09), (.07, .09), (.07, 0)], 'mold_e', cerrada=True); h.disco(0, -q - .09, zt + .52, .2, 'hueco_e', 10)
        h.repite(lambda: pinaculo(h, .27, .6, 2.1, 'rem_e', .045, 4, 5), [(sx * (q - .02), sy * (q - .02), zt + .1) for sx in (-1, 1) for sy in (-1, 1)]); h.torno([(.82, 0), (.82, .8), (.95, .95)], 'rem_e', 0, 0, zt + .1, n=8, suave=False, g=22.5); aguja(h, 0, 0, zt + 1.05, .56, 3.75, 'rem_e', 8, 7, .115, cuello=.86)
def estrella(h, x, y, z, mat='techo_o'):   # respiradero de la azotea: una estrella baja de cuatro puntas con sus botones y dos ventilas blancas
    h.repite(lambda: ([h.plano([(2.3 * cos(a), 2.3 * sin(a), 0), (.95 * cos(b), .95 * sin(b), .04), (0, 0, .6)][::-k], mat) for j in range(4) for k in (-1, 1) for a, b in [(pi / 2 * j, pi / 2 * j - k * pi / 4)]], [h.caja(2.2 * cos(a) - .13, 2.2 * sin(a) - .13, -.2, 2.2 * cos(a) + .13, 2.2 * sin(a) + .13, .2, mat) for a in (0, pi / 2, pi, 3 * pi / 2)], vent(h, .12, .1, .35), h.caja(-.38, -.3, .2, -.02, 0, .75, 'blanco')), [(x, q, z) for q in y])
def nave(h):
    y0, y1 = .9, AB[0][1]; h.muro((-XN, y0), (XN, y0), 17.4, 25.1, 'muro_e'); zu = 18.65; vn, vc, vl = (4.3, 4.5, 1., .75), (5.4, 4.82, .9, .75), (1.05, 5.2, 3.2, .42)
    for s in (-1, 1):
        a, b = lado(s, XN, y0, y1); U = lambda y: y - y0 if s > 0 else y1 - y; pared(h, a, b, 17.4, 26.2, 'muro_e', [(U(t), zu, *vn) for t in TR] + [(U(YC), zu, *vc), (U(41.4), 18.9, *vl)])
        with h.en(s * XN, 0, 0, 90 * s):
            h.repite(lambda: ventanon(h, *vn, 'red_n'), [(s * t, 0, zu) for t in TR])
            with h.en(s * YC, 0, zu): ventanon(h, *vc, 'red_c')
            with h.en(s * 41.4, 0, 18.9): ventanon(h, *vl, 'vid_a')
            h.repite(lambda: h.caja(-.1, -1., 0, .1, .1, .2, 'osc_e', base='osc_e'), [(s * y, 0, 23.75) for y in (7.9, 15., 22.1, 29.2)])   # gárgolas
            h.repite(lambda: (h.caja(-.27, -.36, -1.15, .27, .1, .1, 'rem_e'), h.torno([(.02, -1.75), (.36, -1.15)], 'rem_e', 0, -.05, n=4, suave=False, g=45)), [(s * y, 0, ZP - .3) for y in (1.4, *EJ[:3])])   # peanas de los pináculos
        # pretil: imposta, una franja oscura labrada y su albardilla clara
        h.barrido([a, b], [(.42, 18.05), (0, 18.6)], 'muro_e', cerrado=False, tapas=False); h.barrido([a, b], [(0, -1.2), (.11, -1.08), (.11, -.94), (.02, -.88)], 'mold_e', cerrado=False, z=ZP, tapas=False); h.barrido([a, b], [(.02, -.88), (.02, -.2)], 'osc_e', cerrado=False, z=ZP, tapas=False); h.barrido([a, b], [(.02, -.22), (.13, -.16), (.13, 0), (-.42, .04), (-.42, -2.2)], 'mold_e', cerrado=False, z=ZP)
        h.repite(lambda: pinaculo(h, .54, 1.05, 2.95, 'rem_e', .055, 4, 5), [(s * (XN - .08), y, ZP - .25) for y in (1.4, *EJ[:3])]); h.repite(lambda: arbotante(h, s), [(0, y, 0) for y in EJ + [38.8]])
        # nave lateral: muro, estribos y azotea
        zt = lambda x: 18.1 - .05 * (abs(x) - XN)
        for i, t in enumerate(TR):
            g0, g1 = max(EJ[i] - LY, y0), EJ[i]; p, q = lado(s, XA, g0, g1); u = t - g0 if s > 0 else g1 - t
            if i == 2 and s > 0:   # la portada del costado, honda y oscura bajo su gablete
                h.muro(p, q, -2, 17.9, 'sillar_e', [dict(tipo='ojival', u=u, z=0, w=3.1, h=6.3, prof=1.3, fondo='puerta', n=14, f=1.1)])
                with h.frente(p, q, 0, u): c = vano('ojival', 0, 0, 3.1, 6.3, 14, 1.1); h.moldura([(x, 0, z) for x, z in c[1:] + c[:1]], (0, -1, 0), [(0, -1.2), (0, -.3), (.18, -.2), (.18, .1), (.4, .2), (.4, .8), (.75, .85), (.75, 0)], 'portal_e'); h.losa([(-2.7, 5.4), (-2.2, 5.4), (0, 9.2), (2.2, 5.4), (2.7, 5.4), (0, 10.2)], -.8, 0, 'mold_r', atras=False); h.losa([(-2.3, 5.2)] + [t for t in vano('ojival', 0, 0, *ojo(3.1, 6.3, 1.1, .75)[:2], 14, ojo(3.1, 6.3, 1.1, .75)[2])[2:] if t[1] > 5.2][::-1] + [(2.3, 5.2), (0, 9.4)], -.35, 0, 'portal_e', atras=False); h.figura(0, -.6, 6.5, 1.7, 'marmol_e', tocado='aureola')
            else:
                pared(h, p, q, -2, 17.9, 'sillar_e', [(u, 6.6, 1.7, 7.4, 1.3, .42)])
                with h.frente(p, q, 6.6, u): ventanon(h, 1.7, 7.4, 1.3, .42, 'vitral_e', res=1.2)
        p, q = lado(s, XA, y0, EJ[3]); h.barrido([p, q], [(.28, -2), (.28, 1.1), (.1, 1.35), (0, 1.5)], 'zocalo_e', cerrado=False, tapas=False); h.barrido([p, q], [(0, -.75), (.14, -.6), (.14, -.42), (0, -.3), (0, 0), (.08, .02), (.08, .16), (-.4, .18), (-.4, -.75)], 'mold_e', cerrado=False, z=18.4)
        [estribo(h, s, y, y in EJ[1:3]) for y in EJ]; c = [(s * x, y) for x, y in [(XN, y0), (XA - .1, y0), (XA - .1, EJ[3]), (14.6, EJ[3])] + CAP + [AB[0]]][::s]; h.plano([(x, y, zt(x)) for x, y in c], 'techo_o'); estrella(h, s * 8.9, TR + [YC + .3], 17.93)
    # azotea de la nave: una estrella baja en cada tramo, con nervios a las esquinas y barras cortas hacia los lados
    ys = [y0] + EJ[:3] + [YC - 5.6]; c0 = 25.05
    for i, (p, q) in enumerate(zip(ys, ys[1:])):
        m = (p + q) / 2; K = [(-4.95, p), (4.95, p), (4.95, q), (-4.95, q)]; [h.plano([(*K[j], c0), (*K[(j + 1) % 4], c0), (0, m, c0 + .45)], 'techo_r') for j in range(4)]
        for x, y in K: h.tubo([(x * t, m + (y - m) * t, c0 + .45 * (1 - t) + .03) for t in (.05, .93)], [.13, .1], 'techo_r', 4, False)
        for j in range(4):
            with h.en(0, m, c0, 90 * j): h.caja(-.11, -2.2, -.05, .11, -.25, .43, 'techo_r')
        vent(h, 0, m, c0 + .4); h.caja(-.45, m - .3, c0 + .2, -.1, m, c0 + .8, 'blanco')
    for y in (8.4, 15.7, 22.2): [h.caja(-4.98, y + .34 * j, c0 - .1, -4.2, y + .34 * (j + 1), c0 + .34 * (j + 1), 'techo_r') for j in range(5)]
    h.caja(-3.5, 25.2, c0 - .1, -2.1, 26.4, 25.85, 'techo_r'); [h.caja(-3.5, 26.4 + .3 * j, c0 - .1, -2.1, 26.7 + .3 * j, 25.85 + .19 * (j + 1), 'techo_r') for j in range(7)]; [h.caja(-2.1 + .3 * j, 25.2, c0 - .1, -1.8 + .3 * j, 26.4, 25.65 - .19 * j, 'techo_r') for j in range(3)]   # la escalera al crucero
    h.torno([(1.35, 0), (1.35, .1), (1.15, .32), (.7, .56), (0, .68)], 'techo_o', -9.6, 42.4, 17.8, n=20, filo=40); h.torno([(1.6, 0), (.08, 1.9)], 'lamina', -XN, 41.4, 17.95, n=10, suave=False, a=(90, 270))
def linterna(h):
    a = 5.05; w, k, r0, B = a * tan(pi / 8), 1 / cos(pi / 8), 5.45, 5.6; R = rect(-B, YC - B, B, YC + B); vl = (2.72, 6.9, 1.095, .27); zu, zg, zc = 27.6, 32.95, 35.75; W, Q, F = ojo(*vl); o = lambda P, m: h.torno([(r * k, z) for r, z in P], m, 0, YC, n=8, suave=False, g=22.5)
    h.barrido(R, [(0, 24.6), (0, 27.)], 'sillar_e', tapas=False); h.barrido(R, [(0, -.25), (.17, -.12), (.17, .05), (0, .12)], 'mold_e', z=27.08); h.tapa(R, 27.18, 'mold_e', [regular(0, YC, a - .1)]); o([(a + .75, 27.18), (a + .75, 27.34), (a, 27.5)], 'mold_e')
    h.repite(lambda: (h.caja(-.27, -.27, 0, .27, .27, 1.05, 'sillar_e'), h.piramide(0, 0, 1.05, .66, .62, 'mold_e', 4, 45)), [(sx * 5.2, YC + sy * 5.2, 27.15) for sx in (-1, 1) for sy in (-1, 1)])
    arco_ = [p for p in vano('ojival', 0, zu, W, Q, 14, F)[2:] if p[1] > zg][::-1]; t3 = [(-.72, 35.05), (.72, 35.05), (0, 36.5)]
    for i in range(8):
        with h.en(0, YC, 0, 45 * i):
            pared(h, (-w, -a), (w, -a), 27.2, zc, 'sillar_e', [(w, zu, *vl)])
            with h.en(0, -a, zu): ventanon(h, *vl, 'red_m' if i % 2 else 'red_l', .5, res=3.2)
            u = w - .3; h.losa([(-u, zg), (-W / 2, zg)] + arco_ + [(W / 2, zg), (u, zg), (0, 37.2)], -a - .13, -a + .25, 'sillar_e'); hastial(h, 2 * u, zg, 4.2, -a - .13, .42, 'rem_e', 0, an=.24, remate=.2)
            with h.fino(3): h.plano([(x, -a - .15, z) for x, z in t3], 'tri_l', org=(-.85, 34.95))
        t = radians(22.5 + 45 * i)
        with h.en(r0 * cos(t), YC + r0 * sin(t), 0, 22.5 + 45 * i + 90): h.prisma(rect(-.3, -.5, .3, .5), 27.2, 38.1, 'sillar_e', 'rem_e'); h.barrido(rect(-.3, -.5, .3, .5), [(0, -.1), (.07, 0), (.07, .1), (0, .18)], 'mold_e', z=zg - .1); gabletes(h, 0, 0, 38., .38, 1.15, 'rem_e', 4, .06)
    h.repite(lambda: aguja(h, 0, 0, 0, .31, 3.3, 'osc_e', 4, 7, .085), [(r0 * cos(radians(22.5 + 45 * i)), YC + r0 * sin(radians(22.5 + 45 * i)), 38.2) for i in range(8)])
    o([(a - .02, zc - .06), (a + .12, zc), (a + .12, zc + .13), (4.2, zc + .2)], 'mold_e'); o([(4.12, zc + .1), (4.12, ZA0 - .25), (A0 + .16, ZA0 - .1), (A0, ZA0)], 'sillar_e')
    # la aguja: el calado va pintado en cada cara; aristas, cordones y nudos son de bulto
    S = ZA1 - ZA0; w0, w1 = 2 * A0 * tan(pi / 8), 2 * A1 * tan(pi / 8); q = lambda z: A0 + (A1 - A0) * (z - ZA0) / S; from calados import filas_de; F = filas_de(S, w0, w1); zs = [f[0] - .06 for f in F] + [F[-1][1] + .06]
    for i in range(8):
        with h.en(0, YC, 0, 45 * i):
            with h.fino(3.4): h.plano([(-w0 / 2, -A0, ZA0), (w0 / 2, -A0, ZA0), (w1 / 2, -A1, ZA1), (-w1 / 2, -A1, ZA1)], 'calada_b' if i % 2 else 'calada_a', org=(-w0 / 2, ZA0))
            for z in zs: r = q(ZA0 + z); u = r * tan(pi / 8) - .02; h.tubo([(-u, -r - .03, ZA0 + z), (u, -r - .03, ZA0 + z)], .075 - .03 * z / S, 'calada', 4, False)
            for e in (-1, 1): h.tubo([(e * (q(z) * tan(pi / 8) - .24 * (1 - .75 * (z - ZA0) / S)), -q(z) - .04, z) for z in (ZA0, ZA1)], [.085, .035], 'calada', 4, False)
        t = radians(22.5 + 45 * i); h.tubo([(q(z) * k * cos(t), YC + q(z) * k * sin(t), z) for z in (ZA0, ZA1)], [.2, .09], 'calada', 6, False)
    h.repite(lambda: gancho(h, .19, 'osc_e'), [((q(z) * k + .16) * cos(t), YC + (q(z) * k + .16) * sin(t), z, 1.08 - .25 * (z - ZA0) / S) for t in [radians(22.5 + 45 * i) for i in range(8)] for z in np.linspace(ZA0 + .7, ZA1 - .45, 25)])
    flor(h, 0, YC, ZA1 - .15, .48, 'osc_e', 1.55); cruz_(h, 0, YC, 58.9, 2.4, .58, .68, 0, .95)
def abside(h):
    v = (2., 16.2, 4., .52); Z = 26.4; c = AB
    for i, (p, q) in enumerate(zip(c, c[1:])):
        L = hypot(q[0] - p[0], q[1] - p[1]); pared(h, p, q, -2, Z, 'sillar_e', [(L / 2, 8., *v)])
        with h.frente(p, q, 8.): ventanon(h, *v, 'vid_a', .62)
    h.barrido(c, [(0, -.35), (.14, -.2), (.14, .02), (0, .1)], 'mold_e', cerrado=False, z=Z, tapas=False); e = [(x * .985, y - .1) for x, y in c]; pretil(h, e, Z + .06, 1.36, .33, .98)
    for i, (x, y) in enumerate(c):   # dados del pretil en las esquinas; los de los extremos llevan pináculo
        with h.en(x, y - .1, 0, atan2(y - YA, x) * 180 / pi + 90): h.prisma(rect(-.42, -.32, .42, .3), Z - .1, 27.96, 'sillar_e', 'mold_e'); h.barrido(rect(-.42, -.32, .42, .3), [(0, 0), (.1, .08), (.1, .2), (0, .26)], 'mold_e', z=27.7); h.prisma(rect(-.5, -.3, .5, .4), -2, Z - .4, 'sillar_e', 'mold_e') if i in (1, 2) else None
    h.repite(lambda: pinaculo(h, .5, 1.1, 3.1, 'rem_e', .06, 4, 6), [(x, y - .1, 27.9) for x, y in (c[0], c[3])])
    T = [(XN - .3, YC + 5.6)] + e + [(-XN + .3, YC + 5.6)]; top = (0, 41.6, 27.2); [h.plano([(*p, 26.35), (*q, 26.35), top], 'techo_o') for p, q in zip(T, T[1:])]; [h.tubo([(p[0] * t, top[1] + (p[1] - top[1]) * t, 26.35 + .85 * (1 - t) + .04) for t in (.22, .8)], [.06, .17], 'techo_o', 4, False) for p in T]; vent(h, .4, 41.8, 27.); h.caja(-.9, 40.6, 26.5, -.3, 41., 27.1, 'techo_o')
    # los dos estribos exentos: fuste angosto y hondo que se recoge dos veces, gabletes, pináculo y dos enlaces toscos con el muro
    az = np.random.default_rng(4)
    for g in (160, 200):
        with h.en(0, YA, 0, g):
            r0, r1, r2, r3 = 8.3, 9.5, 10.35, 11.35; C = lambda w, r: rect(-w, -r, w, -r0); h.prisma(C(.54, r3), -2, 20.4, 'sillar_e', tapa=False); h.barrido(C(.54, r3), [(.3, -2), (.3, 1.1), (.12, 1.4), (0, 1.55)], 'zocalo_e'); h.losa([(-.54, 20.4), (.54, 20.4), (.54, 20.75), (-.54, 20.75)], -r3 - .16, -r3 + .2, 'mold_e'); h.plano([(-.54, -r3 - .16, 20.75), (.54, -r3 - .16, 20.75), (.54, -r2, 21.7), (-.54, -r2, 21.7)], 'mold_e'); [h.plano([(s * .54, -r3 + .2, 20.4), (s * .54, -r2, 20.4), (s * .54, -r2, 21.7), (s * .54, -r3 - .16, 20.75)][::s], 'sillar_e') for s in (-1, 1)]
            h.caja(-.16, -r3 - .75, 19.95, .16, -r3, 20.3, 'rem_e', base='rem_e'); h.prisma(C(.5, r2), 20.4, 26.1, 'sillar_e', 'mold_e'); h.prisma(C(.46, r1), 26.1, 30.3, 'sillar_e', 'mold_e'); h.losa([(-.54, 25.9), (.54, 25.9), (0, 27.4)], -r2 - .06, -r1 + .1, 'mold_e')
            with h.en(0, -(r0 + r1) / 2): gabletes(h, 0, 0, 30.1, .6, 1.6, 'rem_e', 4, .06)
            with h.en(0, -(r0 + r1) / 2, 30.9): pinaculo(h, .6, .7, 4.7, 'rem_e', .09, 4, 8)
            with h.en(0, 0, 0, 90):   # x hacia afuera desde el centro
                for z in (22.4, 14.6):
                    q = [(-r0 - .1 + (r0 - 6.) * t, z - 1.8 + 1.5 * sin(pi * t / 2)) for t in np.linspace(0, 1, 6)]; h.losa([(x, zz) for x, zz in q] + [(-6., z + 1.3), (-r0 - .1, z)], -.27, .27, 'sillar_e'); h.losa([(-r0 - .1, z), (-6., z + 1.3), (-6., z + 1.48), (-r0 - .1, z + .18)], -.36, .36, 'osc_e')
                    for _ in range(7): t = az.uniform(.1, .9); x, y, zz = -r0 + (r0 - 6.) * t, az.choice([-1, 1]) * .3, z - 1. + 1.4 * t + az.uniform(-.35, .5); h.caja(x - .24, y - .14, zz - .15, x + .24, y + .14, zz + .15, 'mold_e', base='mold_e')
    # la terraza baja: losa roja, barandal de tréboles y una ventana con reja en cada cara
    K = [(7., 46.2), (4.5, 51.1), (-4.5, 51.1), (-7., 46.2)]; M = [(x * .97, y - .22) for x, y in K]; f = .8
    for p, q in zip(M, M[1:]):
        L = hypot(q[0] - p[0], q[1] - p[1]); pared(h, p, q, -2, 8., 'aplanado_e', [(L / 2, 2.6, 2.6, 4.4, f, .3)])
        with h.frente(p, q, 2.6): ventanon(h, 2.6, 4.4, f, .3, 'reja_a', .45, 'mold_r')
    h.barrido(M, [(.25, -2), (.25, 1.1), (.1, 1.35), (0, 1.5)], 'zocalo_e', cerrado=False, tapas=False); h.barrido(K, [(-.4, 7.95), (.15, 7.95), (.2, 8.05), (.2, 8.3), (.1, 8.36), (-.4, 8.36)], 'techo_o', cerrado=False); pretil(h, [(x * .985, y - .1) for x, y in K], 8.36, .86, .19, .56, 'mold_e', 'mold_e', .16, aro=False, fin=.1); h.tapa(K + [(-XN, 43.), (-2.3, 46.), (2.3, 46.), (XN, 43.)], 7.98, 'techo_o')

def capillas(h):
    """Los remates de las naves laterales a los lados del ábside."""
    for s in (-1, 1):
        N = 'SDCBAX'; K = [(14.6, EJ[3])] + CAP + [(XN, 44.7)]; c = [(s * x, y) for x, y in K][::s]; N = N[::s]; Z = 18.35
        for i, (p, q) in enumerate(zip(c, c[1:])):
            L = hypot(q[0] - p[0], q[1] - p[1]); n = {N[i], N[i + 1]}; lan = n in ({'B', 'A'}, {'C', 'B'}); cru = n == {'S', 'D'} and s > 0
            h.muro(p, q, -2, 7.5, 'sillar_e'); v = [(L / 2, 9.1, 1.2, 4., 1.7, .32)] if lan else [(L * .45, 8.3, .75, 2.5, 1.2, .24)] if cru else []; pared(h, p, q, 7.5, Z, 'sillar_e', v)
            for u, z, *d in v:
                with h.frente(p, q, z, u): ventanon(h, *d, 'vitral_e', .5, res=1.4)
            if lan:
                with h.frente(p, q, 0) as W: h.barrido([(-W / 2, 0), (W / 2, 0)], [(0, 8.4), (.2, 8.5), (.2, 8.66), (0, 8.85)], 'osc_e', cerrado=False, tapas=False); h.repite(lambda: h.caja(-.11, -.12, 0, .11, .02, 2., 'mold_e'), [((j - 3) * .46, 0, 6.45) for j in range(7)])
        h.barrido(c, [(.28, -2), (.28, 1.1), (.1, 1.35), (0, 1.5)], 'zocalo_e', cerrado=False, tapas=False); [h.barrido(c, P, 'mold_e', cerrado=False, z=z, tapas=False) for P, z in (([(0, -.35), (.2, -.12), (.2, .04), (.1, .2), (.1, .4), (0, .7)], 5.7), ([(0, -.2), (.12, -.06), (.12, .08), (0, .26), (-.36, .26), (-.36, -1.2)], Z))]
        [h.caja(min(x, x + s * 1.2), y - .08, Z - .55, max(x, x + s * 1.2), y + .08, Z - .38, 'osc_e', base='osc_e') for x, y in ((s * 14.6, 31.6), (s * 14.65, 36.6))]   # gárgolas
        e = [(x - s * .1, y - .1) for x, y in c]; pretil(h, e if s < 0 else e, Z + .1, 1.34, .36, 1.02); pr = []
        for m, (x, y) in zip(N, c):
            if m in 'SX': continue
            t = atan2(y - 40.1, x - s * 8.6)
            with h.en(x, y, 0, t * 180 / pi + 90): q = rect(-.62, -.42, .62, .6); h.prisma(q, -2, Z, 'sillar_e', tapa=False); h.barrido(q, [(.28, -2), (.28, 1.1), (.1, 1.35), (0, 1.5)], 'zocalo_e'); h.barrido(q, [(0, -.35), (.2, -.12), (.2, .04), (.1, .2), (.1, .4), (0, .7)], 'mold_e', z=5.7); h.barrido(q, [(0, -.2), (.14, -.06), (.14, .1), (.04, .2), (.04, 1.34), (.16, 1.44), (.16, 1.6), (0, 1.66)], 'mold_e', z=Z); h.tapa(q, Z + 1.64, 'mold_e'); h.losa([(-.5, Z + .5), (.5, Z + .5), (0, Z + 1.95)], -.56, -.38, 'rem_e')
            pr.append((x - .1 * cos(t), y - .1 * sin(t), Z + 1.62))
        h.repite(lambda: pinaculo(h, .5, .8, 3.3, 'rem_e', .075, 4, 7), pr)

def sacristia(h):
    """El cuerpo bajo del nororiente: ventanas de arco con reja, pilastras dobles rojizas y barandal de tréboles."""
    c = [(14.5, 29.9), (17.8, 30.1), (18., 48.3), (16., 51.3), (6.4, 51.35)]; Z = 5.; D = [(1,), (2, 5), (1, 3), (2, 6)]; w = dict(tipo='arco', z=1.9, w=.95, h=2.1, prof=.4, fondo='ventana', n=8, marco=(.22, .12, 'mold_r'))
    for i, (p, q) in enumerate(zip(c, c[1:])):
        L = hypot(q[0] - p[0], q[1] - p[1]); k = {0: 0, 1: 4, 2: 1, 3: 3}[i]; v = [dict(w, u=L * (j + .5) / k) for j in range(k)] if i else [dict(tipo='rebajado', u=L / 2, z=-.6, w=1.5, h=2.7, f=.4, prof=.35, fondo='puerta_r', n=8, marco=(.16, .1, 'mold_r')), dict(tipo='circulo', u=L / 2, z=3.35, w=1.5, prof=.3, fondo='rueda_c', n=10, marco=(.2, .1, 'mold_e'))]
        h.muro(p, q, -2, Z, 'sillar_c', v); us = [L * j / k for j in range(k + 1)] if k else []
        with h.frente(p, q, 0, 0):
            for u in us: [h.torno([(.2, -1.), (.2, .9), (.13, 1.), (.12, 4.5), (.18, 4.7), (.18, 5.)], 'mold_r', min(max(u + d, .2), L - .2), -.08, n=6) for d in (-.17, .17)]; h.caja(min(max(u, .3), L - .3) - .24, -.2, Z, min(max(u, .3), L - .3) + .24, .16, Z + 1.05, 'mold_r')
            h.repite(lambda: pinaculo(h, .3, .65, 1.75, 'rem_e', .035, 4, 5), [(min(max(u, .3), L - .3), 0, Z + 1.05) for u in us]) if us else None
    h.muro((6.4, 51.35), (6.4, 45.6), -2, Z, 'sillar_c'); h.barrido(c, [(.22, -2), (.22, .1), (.08, .22), (0, .3)], 'zocalo_e', cerrado=False, tapas=False); h.barrido(c, [(0, -.22), (.18, -.05), (.18, .1), (0, .14)], 'mold_r', cerrado=False, z=Z, tapas=False); pretil(h, [(x - .12, y - .12) for x, y in c], Z + .1, .92, .2, .58, 'mold_e', 'techo_o', .16, aro=False, fin=.16); h.tapa(c + [(6.4, 47.2), (7.1, 46.3), (11.2, 46.), (14.1, 43.2), (14.7, 39.4)], Z + .06, 'techo_o')
    [h.caja(x, y, Z + .15, x + 1., y + .45, Z + .95, 'blanco') for x, y in ((15.4, 32.), (15.2, 33.6))]   # los climas

# ---- la casa del poniente ----
def claustro(h):
    P = [(-48.5, 7.8), (-21.1, 7.8), (-21.1, 14.5), (-37.2, 14.5), (-37.2, 40.5), (-20.1, 40.5), (-20.1, 51.), (-48.5, 51.)]; Z = 9.6; n = len(P)
    def galeria(a, b, x0, x1, arcos):   # dos pisos: arcos abajo, una banda de círculos y arriba la arquería de arcos cruzados
        L = hypot(b[0] - a[0], b[1] - a[1]); h.muro(a, b, -2, 4.6, 'sillar_c', [dict(tipo='ojival', u=u, z=-.6, w=3.3, h=4.7, prof=.7, fondo='negro', n=12, f=.8, marco=(.35, .12, 'mold_c')) for u in arcos]); h.muro(a, b, 8.9, Z, 'sillar_c'); [h.muro((a[0] + (b[0] - a[0]) * u / L, a[1]), (a[0] + (b[0] - a[0]) * v / L, a[1]), 4.6, 8.9, 'sillar_c') for u, v in ((0, x0), (x1, L)) if v - u > .2]
        with h.frente(a, b, 0, x0):
            W = x1 - x0; k = round(W / 1.22); w = W / k; m = round(W / .82); h.losa(rect(0, 4.6, W, 5.55), -.1, .1, 'mold_c', atras=False, huecos=[circulo((j + .5) * W / m, 5.1, .27, 10) for j in range(m)], fondo='hueco_e'); h.losa(rect(0, 5.55, W, 8.9), -.03, .25, 'mold_c', atras=False, huecos=[vano('ojival', (j + .5) * w, 5.62, w - .2, 2.7, 8, 1.) for j in range(k)]); h.plano([(0, 1.7, 5.5), (W, 1.7, 5.5), (W, 1.7, 8.95), (0, 1.7, 8.95)], 'negro'); h.plano([(0, 0, 5.56), (W, 0, 5.56), (W, 1.7, 5.56), (0, 1.7, 5.56)], 'hueco_e')
            for j in range(-1, k): q = [p for p in arco((j + 1) * w, 7.05, w, 0, pi, 12) if 0 <= p[0] <= W]; h.tubo([(x, -.07, z) for x, z in q], .07, 'mold_c', 4, False) if len(q) > 2 else None
            h.repite(lambda: h.torno([(.13, 0), (.13, .12), (.075, .2), (.075, 1.2), (.14, 1.36), (.14, 1.5)], 'mold_c', n=6), [(j * w, -.06, 5.56) for j in range(k + 1)])
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = hypot(b[0] - a[0], b[1] - a[1]); v = []
        if i == 0: galeria(a, b, 11.5, L - .4, (L - 2.6, L - 7.6, L - 12.6)); continue
        if i == 2: galeria(a, b, .3, L - .3, (2.6, 7.6, 12.6)); continue
        if i == n - 1: v = [dict(tipo='ojival', u=L * (j + .5) / 10, z=.9, w=1.5, h=6.9, prof=.45, fondo='vitral_e', n=10, f=1.3, marco=(.22, .08, 'mold_c')) for j in range(10)]
        if i == n - 2: v = [dict(tipo='rebajado', u=L * (j + .5) / 6, z=5.4, w=1.1, h=1.3, prof=.35, fondo='ventana', n=8, marco=(.14, .06, 'mold_c')) for j in range(6)]
        if i == 3: v = [dict(tipo='ojival', u=2.6 + 4.6 * j, z=z, w=2.2, h=3.4, prof=.6, fondo='negro', n=10, marco=(.2, .08, 'mold_c')) for j in range(3) for z in (-.4, 4.6)]
        h.muro(a, b, -2, Z, 'sillar_c', v)
    h.barrido(P, [(0, -.24), (.14, -.12), (.14, .06), (-.42, .08), (-.42, -.7)], 'mold_c', z=Z); h.tapa(P, Z - .6, 'techo_s'); h.barrido(P, [(.2, -2), (.2, .3), (0, .5)], 'zocalo_e')
    h.torno([(.42, -1), (.42, .5), (.27, .7), (.27, 5.9), (.42, 6.1), (.42, 6.4), (.3, 6.5), (.42, 7.), (.24, 7.4), (.06, 8.6)], 'rosa_l', -48.6, 7.7, n=8, suave=False, g=22.5)
    # la sala alta junto a la iglesia
    a, b, c, d, Q = -32.9, 30., -16.3, 40.5, 15.3; R = rect(a, b, c, d)
    for i, k in ((0, 3), (1, 1), (2, 3), (3, 2)):
        p, q = R[i], R[(i + 1) % 4]; L = hypot(q[0] - p[0], q[1] - p[1]); v = [dict(tipo='ojival', u=L * (j + .5) / k, z=1.6, w=1.3, h=2.9, prof=.4, fondo='vitral_e', n=10, marco=(.24, .1, 'mold_e')) for j in range(k)] + [dict(tipo='circulo', u=L * 2.5 / k, z=9.7, w=2.3, prof=.35, fondo='rueda', n=14, marco=(.3, .14, 'mold_e'))] if i == 0 else []; h.muro(p, q, -2, Q, 'sillar_e', v)
        for t in range(k + 1):
            with h.frente(p, q, 0, min(max(L * t / k, .45), L - .45)): h.caja(-.42, -.45, -2, .42, .1, 14.7, 'sillar_e', 'mold_e'); cabo(h, 0, .05, Q + .1, .62, .85, 'mold_r', .07)
        if i == 0:
            for t in (.5, 1.5):
                with h.frente(p, q, 0, L * t / k): h.caja(-.35, -.4, 7.2, .35, 0, 7.5, 'mold_e', base='mold_e'); h.figura(0, -.2, 7.5, 1.9, 'claro_e'); h.losa([(-.5, 9.7), (.5, 9.7), (0, 11.)], -.45, 0, 'mold_e', atras=False)
        if i == 2: h.plano([(p[0] - .1, p[1] + .04, 9.), (q[0] + 5.6, q[1] + .04, 9.), (q[0] + 5.6, q[1] + .04, 13.4), (p[0] - .1, p[1] + .04, 13.4)], 'blanco')
    h.barrido(R, [(0, -.28), (.2, -.1), (.2, .1), (0, .14)], 'mold_r', z=Q - .1); pretil(h, R, Q, .95, .2, .6, 'mold_r', 'techo_o', .18, True, False, .1); h.tapa(R, Q - .25, 'techo_s')
    h.repite(lambda: pin(h, 0, .32, 1.9, 'rem_e'), [(x, y, Q + 1.) for x in (a + .1, c - .1) for y in (b + .1, d - .1)] + [(a + (c - a) * t / 3, b, Q + 1.) for t in (1, 2)])
    # azoteas: el muro blanco, los paneles solares, las láminas, el toldo, los cuartos y los tinacos
    z = Z - .6; h.caja(-37.8, 15.2, z, -37.2, 38., 11.6, 'blanco'); h.caja(-37.2, 30., -2, -32.9, 40.5, 10.8, 'sillar_c', 'techo_s'); [h.plano([(-36.5 + .82 * j, 34.6, 11.5), (-35.68 + .82 * j, 34.6, 11.5), (-35.68 + .82 * j, 37.1, 11.9), (-36.5 + .82 * j, 37.1, 11.9)], 'lam_a') for j in range(4)]; h.caja(-36.6, 34.5, 10.8, -33.1, 37.2, 11.42, 'sillar_c')
    for i in range(7): h.plano([(-37.1 + .76 * i, 40.7, 11.5 + .16 * (i % 2)), (-36.34 + .76 * i, 40.7, 11.66 - .16 * (i % 2)), (-36.34 + .76 * i, 45.6, 11.96 - .16 * (i % 2)), (-37.1 + .76 * i, 45.6, 11.8 + .16 * (i % 2))], 'lam_b')
    h.caja(-31.3, 42., 10.9, -28.1, 45.2, 11., 'toldo_e', base='toldo_e'); h.caja(-25.8, 46.5, z, -22.5, 50.6, 11., 'blanco', 'techo_o'); h.caja(-44.1, 12.6, z, -37.9, 15.7, 11.4, 'blanco', 'techo_s'); [h.torno([(.62, 0), (.62, 1.2), (.3, 1.5), (.3, 1.62), (0, 1.66)], 'hierro_e', x, 11.9, z, n=14) for x in (-36.9, -35.5)]; h.caja(-30.6, 40.6, z, -20.2, 40.9, 9.9, 'sillar_c')
    for i, y in enumerate((29.7, 33.4, 37.3, 41.3, 45.4, 49.3)):
        with h.en(-43., y, z):
            x0 = -3.4 if i else .6; h.plano([(x0, -.95, .7), (3.4, -.95, .7), (3.4, .95, 1.55), (x0, .95, 1.55)], 'solar_e'); h.plano([(3.4, -.95, .66), (x0, -.95, .66), (x0, .95, 1.51), (3.4, .95, 1.51)], 'hierro'); [h.caja(x - .04, v - .04, 0, x + .04, v + .04, w, 'lamina') for x in (-3.2, 0, 3.2) for v, w in ((-.8, .75), (.8, 1.45))]
    with h.frente((-20.1, 45.6), (-15.2, 45.6), 0) as L: h.losa([(-L / 2, -1), (L / 2, -1), (L / 2, 4.4), (0, 6.9), (-L / 2, 4.4)][::1], 0, .4, 'sillar_b', huecos=[vano('ojival', x, -.2, 1.25, 3.6, 8, 1.1) for x in (-1.5, 0, 1.5)]); h.losa([(-L / 2, 4.4), (0, 6.9), (L / 2, 4.4), (L / 2, 4.75), (0, 7.3), (-L / 2, 4.75)], -.15, .55, 'techo_o')

def escalinata(h):
    h.caja(-29.5, -4.6, -1, 17.2, 9., ZB, 'piso_e')
    for i in range(5):
        for k in range(11): x = -29.5 + 4.25 * k; h.caja(x, -4.6 - .42 * (5 - i), -1, min(x + 4.25, 17.2), -4.1 - .42 * (4 - i) - .5, .13 * (i + 1), 'claro_e' if k % 2 else 'gris_e')
# arriates de la plaza: los árboles de OpenStreetMap, en ejes del mapa
ARRIATES = [(-39.3, -79.4), (-31.2, -79.1), (-23.0, -78.9), (-15.1, -78.6), (-7.7, -78.3), (0.5, -78.1), (8.8, -77.8), (15.3, -78.2), (-31.6, -70.3), (-23.3, -70.0), (-15.5, -69.6), (-8.0, -69.3), (0.1, -69.0), (8.5, -68.6), (14.7, -69.0), (-31.9, -60.9), (-23.7, -60.6), (-15.9, -60.3), (-8.3, -60.0), (13.4, -60.5), (-0.2, -59.8), (8.1, -59.5), (-32.3, -52.0), (-24.0, -51.6), (-16.3, -51.3), (-8.6, -51.0), (13.4, -51.7), (-32.6, -42.2), (-24.4, -41.9), (-16.7, -41.6), (-9.0, -41.3), (13.7, -41.5), (-32.9, -34.1), (-24.7, -33.8), (-17.1, -33.6), (-9.2, -33.3), (-1.3, -33.1), (7.2, -32.8), (13.1, -32.4), (-41.6, -24.6), (-33.3, -24.4), (-25.1, -24.2), (-17.5, -24.1), (-9.5, -23.9), (-1.7, -23.7), (6.9, -23.5), (13.7, -23.5), (-42.0, -15.7), (-33.6, -15.5), (-25.4, -15.2), (-17.9, -15.0), (-9.8, -14.8), (-2.1, -14.5), (6.6, -14.3), (14.1, -14.1)]
def plaza(h):
    az = np.random.default_rng(8)
    for i, (x, y) in enumerate(ARRIATES):
        q = round((y + 80) / 9) % 2
        if q: h.torno([(1.5, -1), (1.5, .3), (1.12, .3), (1.05, .4), (1.05, .72), (1.16, .8), (.98, .8), (0, .74)], 'gris_o', x, y, n=12, suave=False)
        else: h.torno([(1.72, -1), (1.72, .3), (1.3, .3), (1.24, .4), (1.24, .74), (1.36, .82), (1.15, .82), (0, .74)], 'gris_o', x, y, n=4, suave=False, g=45)
        h.bulto(x, y, .8, .98, .98, .34, 'arbusto_e', 6, 3); a = 3.3 + az.random() * 1.; r = a * .3; h.tubo([(x, y, .6), (x + .05, y, a * .5)], [.07, .05], 'tronco', 5, False)
        for k in range(4): t = 2 * pi * k / 3 + az.random() * .8; e = r * (.74 + .2 * az.random()); w = r * .55 * (k < 3); h.bulto(x + w * cos(t), y + w * sin(t), a * (.66 + .1 * az.random()) + (a * .14 if k == 3 else 0), e, e, e * .8, 'hoja_e', 6, 4, az.random() * 90)
    for x, y in ((-26, -10.5), (18, -10.5), (-26, -40), (18, -40), (-4, -58)): h.farola(x, y, 7.5, 4)

def modela(h):
    with h.en(0, 0, 0, GIRO):
        with h.en(0, 0, ZB):
            fachada(h)
            with h.en(-17., 3.5): torre(h)
            nave(h); linterna(h); abside(h); capillas(h); sacristia(h); claustro(h)
        with h.fino(.7): escalinata(h)
    with h.fino(.7): plaza(h)
def suelo(s): s.tapa(rect(-300, -300, 300, 300), 0, 'piso_e')
def suelo_expiatorio(e):
    """El piso de la plaza y del atrio: losa gris oscura, bandas claras frente a los escalones y tapetes rojos al oriente."""
    s, (PX, PY) = e['s'], e['centro']
    with s.en(CENTRO[0] - PX, CENTRO[1] - PY, 0, GIRO):
        s.tapa([(-48., -92.), (21., -92.), (21., 0.), (-48., 0.)], .034, 'piso_e'); s.tapa([(17., -8.), (27., -8.), (27., 62.), (17., 62.)], .035, 'piso_e'); s.tapa([(-50.5, 2.), (-20.5, 2.), (-20.5, 8.5), (-50.5, 8.5)], .036, 'piso_e')
        for y in np.arange(4., 60., 7.): s.tapa(rect(20.2, y, 25.4, y + 3.6), .04, 'piso_r')
        for y in (-22., -46.): s.tapa(rect(-46., y - .3, 20., y + .3), .04, 'claro_piso')

def lejos(h):
    """Volúmenes sencillos para la vista de lejos."""
    o = lambda a, y, z0, z1, a1=None: h.torno([(a / cos(pi / 8), z0), ((a1 or a) / cos(pi / 8), z1)], 'v', 0, y, n=8, suave=False, g=22.5)
    with h.en(0, 0, ZB, GIRO):
        b = -ZB - .5; h.prisma([(-XA, .9), (XA, .9), (XA, EJ[3])] + [(14.6, EJ[3])] + CAP + [(-x, y) for x, y in CAP[::-1]] + [(-14.6, EJ[3]), (-XA, EJ[3])], b, 18.7, 'v'); h.prisma([(-XN, .9), (XN, .9)] + AB, 18., 26.6, 'v'); h.caja(-5.6, YC - 5.6, 24., 5.6, YC + 5.6, 27.1, 'v'); o(5.1, YC, 27., 35.8); o(4.1, YC, 35.8, 37.2); o(A0, YC, 37.2, ZA1, A1); [h.torno([(.42, 27.), (.42, 38.6), (.04, 41.5)], 'v', 5.45 * cos(pi / 8 + pi / 4 * i), YC + 5.45 * sin(pi / 8 + pi / 4 * i), n=4, suave=False) for i in range(8)]; h.torno([(.5, 0), (.06, 3.4)], 'v', 0, YC, ZA1, n=4)
        for w, x, a, t in ((7.52, 0, 22.6, 29.4), (5.6, -8.72, 17.7, 22.7), (5.6, 8.72, 17.7, 22.7)): h.losa([(x - w / 2, b), (x + w / 2, b), (x + w / 2, a), (x, t), (x - w / 2, a)], 0, 1., 'v')
        for x, y, a, z, t in ((-4.82, .35, 1.05, 25.4, 30.8), (4.82, .35, 1.05, 25.4, 30.8), (13., .7, 1.4, 20.6, 25.7), (-12.6, .75, 1.35, 20.6, 25.7)): h.torno([(a, b), (a, z), (.05, t)], 'v', x, y, n=6, suave=False)
        with h.en(-17., 3.5):
            h.caja(-4., -4., b, 4., 4., 40.2, 'v'); h.torno([(3. * sqrt(2), 39.2), (.6, 50.), (.12, 56.)], 'v', n=4, suave=False, g=45)
            for sx in (-1, 1):
                for sy in (-1, 1): h.torno([(1., 39.), (.05, 45.4)], 'v', sx * 3.12, sy * 3.12, n=4, suave=False, g=45)
        for s in (-1, 1):
            [h.caja(min(s * 12.7, s * 14.9), y - .75, b, max(s * 12.7, s * 14.9), y + .75, 20.9 if i in (1, 2) else 19.2, 'v') for i, y in enumerate(EJ)]; [h.torno([(.8, 20.9), (.05, 25.2)], 'v', s * 14.05, y, n=4, suave=False, g=45) for y in EJ[1:3]]
            with h.en(0, YA, 0, 180 + 20 * s): h.caja(-.55, -11.35, b, .55, -8.3, 20.6, 'v'); h.caja(-.5, -10.3, 20.6, .5, -8.3, 26.1, 'v'); h.caja(-.46, -9.5, 26.1, .46, -8.3, 30.4, 'v'); h.torno([(.6, 30.4), (.05, 35.8)], 'v', 0, -8.9, n=4, suave=False, g=45)
        P = [(-48.5, 7.8), (-21.1, 7.8), (-21.1, 14.5), (-37.2, 14.5), (-37.2, 40.5), (-20.1, 40.5), (-20.1, 51.), (-48.5, 51.)]; h.prisma(P, b, 9.6, 'v'); h.prisma(rect(-32.9, 30., -16.3, 40.5), b, 16., 'v'); h.prisma([(14.5, 29.9), (17.8, 30.1), (18., 48.3), (16., 51.3), (6.4, 51.35), (6.4, 46.)], b, 5.9, 'v'); h.prisma([(-7., 46.), (7., 46.), (4.5, 51.1), (-4.5, 51.1)], b, 8.8, 'v')
