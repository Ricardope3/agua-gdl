"""Teatro Degollado. Ejes: x a la derecha de quien ve la fachada (sur), y hacia el fondo (oriente) desde el eje de las columnas, z desde la plaza; el módulo se gira GIRO.
Planta y alturas, medidas en fotos de Commons con sus cámaras resueltas y en la planta de Overture; el frontón se talla en «fronton_d.py» y el Friso de los Fundadores en «friso_d.py»."""
from functools import lru_cache
from math import atan2, ceil, cos, hypot, pi, radians, sin
import numpy as np
from cabanas import corta, pared
from kit import circulo, rect, vano
from relieve import pon
import friso_d, fronton_d
CENTRO, GIRO, PISO = (398.31, 781.8), -87.63, .3   # las alturas se midieron desde el piso del pórtico; la plaza está PISO más abajo
def _r(p): a = radians(2.37); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2] + PISO)   # de los ejes de las cámaras (oriente, norte) al mapa
def _v(ojo, mira, f, giro=0, tam=(1920, 1280)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=0)
VISTAS = {
    'k1': _v((-38.7, 1.11, 1.71), (20.44, -.27, 11.73), 45.8, -.03), 'k2': _v((-21.82, 33., 1.39), (25.39, -2.64, 11.46), 60.33, -.73), 'j12': _v((-19.35, 24.96, 1.62), (27.81, -9.53, 15.3), 60.58, 1.02, (1920, 1277)),
    'j10': _v((-19.34, -43.67, 1.55), (23.75, -4.49, 15.98), 62.11, -1.39, (1920, 1277)), 'fri': _v((117.46, -.96, -.72), (59.11, .92, 13.16), 62.75, -.79, (1920, 1231)), 'cat': _v((-319, 19.8, 76.4), (-229., 14.6, 33.2), 74.4, 0, (3840, 2160)),
    'aire': _v((-62, -48, 42), (22, -2, 8), 42), 'atras': _v((150, 52, 34), (62, 0, 6), 42), 'cenital': _v((44, 0, 190), (45, 0, 0), 40)}
CA, OR, DO, BL = (1., .72, .42), (1., .8, .5), (1., .86, .6), (.96, .97, 1.)
XL, YF, YR, MU = 18.5, 8.22, 87.4, .28   # paños de las pilastras de los lados, del frente y de la espalda; el muro, MU más adentro
PASO, EJES = 3.35, [9.27 + 3.35 * i for i in range(24)]; EJR = [-17.5 + 35 / 11 * i for i in range(12)]; EJF = [11.42, 14.51, 17.6]
COLS = [q * v for v in (11.385, 8.131, 4.879, 1.626) for q in (-1, 1)]
VANOS = [EJES[i] + PASO / 2 for i in range(1, 23, 2)]   # hay ventanas en un entre-eje sí y otro no
_L = [((-1.05, y, 12.), (-.4, y * .8, 14.2), BL, 300, 150) for y in (9.24, 5.29, 0, -5.08, -9.2)] + [((-15, y, .4), (0, y * .7, 12.5), BL, 5200, 60) for y in (-9, 0, 9)] + [((-4.5, y, .3), (0, y, 8.5), OR, 2100, 70) for y in (-9.8, -3.25, 3.25, 9.8)] + [((5, y, 9.2), (6, y, 0), BL, 700, 150) for y in (-6.5, 0, 6.5)]
_L += [((x, q * 20.6, 9.2), (x, q * 18.4, 3.), CA, 1000, 150) for q in (-1, 1) for x in np.arange(12.6, 87, 6.7)] + [((x, q * 20.9, 12.1), (x, q * 18.2, 16.), CA, 1500, 140) for q in (-1, 1) for x in np.arange(12.6, 87, 8.4)]
_L += [((89.8, y, 9.2), (87.6, y, 3.), CA, 620, 150) for y in np.arange(-14.3, 15, 5.72)] + [((89.9, y, 12.1), (87, y, 16.), CA, 900, 140) for y in (-13.5, -4.5, 4.5, 13.5)] + [((6.2, y, 12.), (9, y, 16.), CA, 800, 140) for y in (-15.5, 15.5)] + [((5.9, y, 9.2), (8.2, y, 3), CA, 600, 140) for y in (-14.8, 14.8)] + [((91.5, y, -1.2), (88, y, 2), DO, 420, 140) for y in (-8, 0, 8)]
LUCES = [(_r(a), _r(b), *c) for a, b, *c in _L]
RELLENO = [((-.94, -.04, -.35), .9, (.93, .95, 1.))]   # en la tarde el friso de los fundadores queda en sombra: un poco de cielo por el oriente

# ---- dibujos ----
@lru_cache(None)
def _talla(q): return (fronton_d, friso_d)[q].talla()
def dovelas(L, corre=.415, per=3.253):
    """Arquitrabe y friso, de punta a punta (L x 1.3 m): cada claro es un arco plano de dovelas en abanico, la clave parda, una cuña parda sobre cada columna y lo demás claro, con algún bloque ocre."""
    ES = 64; W, Hh = int(L * ES), int(1.3 * ES); X, Z = np.meshgrid((np.arange(W) + .5) / ES, (np.arange(Hh) + .5) / ES); a = np.random.default_rng(11); q = np.floor((X - corre) / per).astype(int); t = X - corre - (q + .5) * per; k = np.abs(t) / (1 + .25 * Z); B = np.array([.165, .475, .72, 1.03, 1.215]); n = np.searchsorted(B, k); lado = (t > 0).astype(int)
    CL, GR, OC, PA = np.array([.79, .745, .70]), np.array([.66, .62, .585]), np.array([.72, .645, .51]), np.array([.35, .305, .29]); I = np.zeros((Hh, W, 3)); arriba = Z > .72
    for v in range(q.min(), q.max() + 1):
        for s in (0, 1):
            for m in range(6):
                for ar in (False, True):
                    e = (q == v) & (lado == s) & (n == m) & (arriba == ar); c = [CL, GR, OC, CL][a.integers(4)]
                    if m == 0: c = PA
                    if m == 3 and ar and a.random() < .8: c = PA
                    if m == 4: c = OC if a.random() < .6 else CL
                    if m == 5: c = PA if (v + s) % 2 != ar else [CL, OC][a.integers(2)]
                    I[e] = c * (1 + .1 * (a.random() - .5))
    b = np.abs(k[..., None] - B).min(-1) < .011; I[b] *= .74; I *= (1 + .1 * (np.kron(a.random((Hh // 5 + 1, W // 5 + 1)), np.ones((5, 5)))[:Hh, :W] - .5))[..., None]
    for zz, d in ((.21, .6), (.43, .6), (.62, .42), (.69, .5)): I[np.abs(Z - zz) < .016] *= d
    return I.clip(0, 1).astype(np.float32)
def acanto(w=1.4, a=1.02, hojas=4):
    """Capitel corintio: dos coronas de hojas de puntas claras, caulículos y volutas, sobre un fondo casi negro."""
    ES = 90; W, Hh = int(w * ES), int(a * ES); X, Z = np.meshgrid((np.arange(W) + .5) / ES, (np.arange(Hh) + .5) / ES); I = np.full((Hh, W), .13); p = w / hojas
    for z0, z1, d in ((.06, .4, 0.), (.3, .68, .5)):
        t = ((X / p + d) % 1 - .5) * p; q = np.clip((Z - z0) / (z1 - z0), 0, 1); an = p * .46 * np.sqrt(np.clip(1 - (q - .45) ** 2 * 1.7, 0, 1)); en = (np.abs(t) < an) & (Z > z0) & (Z < z1); I[en] = (.17 + .1 * np.cos(t / an.clip(.01) * 9) ** 2 * (1 - q * .3))[en]; pu = (np.abs(t) < an * 1.02) & (np.abs(Z - z1 + .045 - .05 * (t / p) ** 2) < .035); I[pu] = .43
    for q in np.arange(hojas + 1) * p:
        for s in (-1, 1): d = np.hypot(X - q - s * .1, Z - .8); I[np.abs(d - .065) < .018] = .38; I[d < .022] = .38
    I[Z > a - .1] = .3; I[(Z > a - .13) & (Z < a - .1)] = .1; return (I[..., None] * np.array([1., .9, .82])).clip(0, 1).astype(np.float32)
def ventanal(w, a, marco, vid, abanico=True, reja=.25, esp=48):
    """Ventana de madera de dos hojas con abanico; el origen de la UV cae abajo, al centro."""
    W, Hh = int(w * esp), int(a * esp); x = (np.arange(W) + .5) / esp - w / 2; z = (np.arange(Hh) + .5) / esp; X, Z = np.meshgrid(x, z); r = w / 2; zc = a - r; I = np.ones((Hh, W, 3)) * vid; I *= (.92 + .16 * np.kron(np.random.default_rng(4).random((Hh // 9 + 1, W // 9 + 1)), np.ones((9, 9)))[:Hh, :W])[..., None]; m = (np.abs(X) < .07) & (Z < zc); m |= np.abs(np.abs(X) - r + .05) < .05
    for q in (-1, 1): m |= (np.abs(X - q * r / 2) < .022) & (Z < zc)
    for zz in np.arange(.75, zc, .56): m |= (np.abs(Z - zz) < .022)
    m |= np.abs(Z - zc) < .06
    if abanico:
        d, t = np.hypot(X, Z - zc), np.arctan2(Z - zc, X); m |= (Z > zc) & ((np.abs(d - r + .05) < .05) | (np.abs(d - r * .34) < .03)); m |= (Z > zc) & (np.abs((t / pi * 6 + .5) % 1 - .5) * d * pi / 6 < .02) & (d > r * .34)
    I[m] = marco
    for zz in (.35, .6, .85): I[np.abs(Z - zz * reja * 4) < .014] = (.13, .12, .12)
    return np.roll(I, W // 2, 1).clip(0, 1).astype(np.float32)
def materiales(mt):
    from materiales import srgb
    mt.piedra('sillar_d', '#a9a09a', '#978e89', '#b8afa8', .35, .58, .012, .34, .34, .55, .2, .35, '#9f958d', mota='#ada088', cuanta=.06); mt.piedra('tambor_d', '#b4aba3', '#a39a93', '#958c85', .5, 3.2, .011, .34, .3, .45, .22, .3, mota='#b1a28a', cuanta=.06); mt.piedra('calido_d', '#c4b9ae', '#b1a69c', '#cdc3b8', .38, .6, .012, .34, .36, .22, .2, .3, '#b8aa9b', mota='#c3b193', cuanta=.06)
    mt.piedra('denticulo_d', '#867c72', '#7a7067', '#2b2622', 3., .135, .036, .3, .3, .3, .1, .3); mt.piedra('arq_d', '#bab0a7', '#aba199', '#c1b7ae', 1.3, 1.1, .012, .4, .5, .22, .18, .3, '#a0968d', mota='#bdae93', cuanta=.05)
    mt.liso('cornisa_d', '#8f867e', '#686059', mancha=.5, sucio=.5, veta=.5, costra=.28); mt.liso('negro_d', '#524a44', '#36302c', mancha=.4, sucio=.6, veta=.4); mt.liso('marco_d', '#aba096', '#948a80', mancha=.35, sucio=.5, veta=.35); mt.liso('balaustre_d', '#b9afa4', '#9c9288', mancha=.4, sucio=.55, veta=.4, costra=.22); mt.pintado('acanto_d', acanto(), 1.4, 1.02, sucio=.35, mancha=.2, bump=.5, dist=.05)
    mt.liso('basa_d', '#978d83', '#7a7068', mancha=.45, sucio=.6, veta=.4); mt.liso('fuste_d', '#c3b9af', '#aca299', mancha=.4, sucio=.25, veta=.36); mt.liso('techo_d', '#5a2a22', '#4b231d', mancha=.3, sucio=.5); mt.liso('puerta_d', '#7d3a22', '#6a2f1c', mancha=.25, sucio=.4, veta=.3, bump=.2); mt.liso('oro_d', '#ecc866', '#d9b04c', mancha=.12, sucio=0.); mt.liso('foco_d', '#23231f', '#191916')
    mt.vidrio('vidrio_d', '#2b2724', '#ffb45a', 0., .045, '#6b4a38', .3); mt.vidrio('reja_d', '#141312', '#ffb45a', .12, .05, '#2b2a28', .19); mt.pintado('ventanal_d', ventanal(1.4, 3.08, (.64, .40, .24), (.40, .435, .49)), 1.4, 3.08, bump=.2); mt.pintado('roja_d', ventanal(1.6, 3.5, (.42, .13, .10), (.16, .16, .17), reja=.24), 1.6, 3.5, bump=.2)
    mt.pintado('dovela_d', np.roll(dovelas(23.6), int(.38 * 64), 0), 23.6, 1.3, sucio=.12, mancha=.25)   # la imagen se repite cada 1.3 m: que z = 9.48 caiga en su orilla
    mt.piedra('adentro_d', '#847a71', '#766d65', '#8f857b', .35, .58, .012, .34, .34, .8, .2, .35, '#7a7067', mota='#8b7d68', cuanta=.06); mt.vidrio('barandal_d', '#120d0c', '#ffb45a', 0., .035, '#4e2219', .13)
    s = _talla(0); A = s.metros(); fi = s.gruesa(4)[1]; a = np.random.default_rng(2); f = np.clip(A / .03, 0, 1)[..., None]; hu = (.5 * s.hueco(2, .022) * f[..., 0] + .06 * s.hueco(3, .05))[..., None]; ve = np.kron(a.random((A.shape[0] // 3 + 1, A.shape[1] // 2 + 1)), np.ones((3, 2)))[:A.shape[0], :A.shape[1], None]; I = srgb('#f5f2f0') * (1 - f) * (.92 + .1 * ve) + srgb('#f7f6f7') * f; I = I * (1 - hu) * (1 - .2 * s.T[..., None] * np.array([.8, 1., 1.25])); L = 4 * (A.shape[1] - 1) / s.esc, 4 * (A.shape[0] - 1) / s.esc
    mt.pintado('relieve_d', I[::-1].clip(0, 1).astype(np.float32), *L, sucio=.1, mancha=.08, repite=False, bump=1., alto=((fi + .06) / .12).clip(0, 1)[::-1].astype(np.float32), dist=.12)
    s = _talla(1); A = s.metros(); fi = s.gruesa(5)[1]; gv, gu = np.gradient(A, 4 / s.esc); up = np.clip(.16 + .95 * (gv + .25 * gu) / np.sqrt(1 + gv ** 2 + gu ** 2), 0, 1)[..., None]; I = srgb('#1d1f21') + (srgb('#8d999e') - srgb('#1d1f21')) * up ** 1.3   # el bronce, con el cielo reflejado en lo que ve hacia arriba
    H_, W_ = A.shape; V, U = np.mgrid[0:H_, 0:W_] * 4.; p = ((U > 1490) & (U < 1690) & (V > 262 + .32 * (U - 1490)) & (V < 306 + .32 * (U - 1490))); q = (U > 1800) & (U < 1960) & (np.abs(V - 356 + 1.35 * (U - 1800)) < 50); letra = np.random.default_rng(5).random((H_ // 3 + 1, W_ // 3 + 1)) > .45; letra = np.kron(letra, np.ones((3, 3), bool))[:H_, :W_]; I[(p | q) & letra & (A > .05)] = srgb('#c79f3e')
    L = 4 * (W_ - 1) / s.esc, 4 * (H_ - 1) / s.esc; mt.pintado('bronce_d', I[::-1].clip(0, 1).astype(np.float32), *L, sucio=.3, mancha=.1, repite=False, bump=1., alto=((fi + .06) / .12).clip(0, 1)[::-1].astype(np.float32), dist=.12)
    mt.liso('azotea_d', '#a79a8c', '#8f8376', mancha=.4, sucio=.4); mt.liso('blanca_d', '#f0f1f0', '#dcdedd', mancha=.16, sucio=.3, veta=.16); mt.liso('cono_d', '#a89c98', '#978b87', mancha=.3, sucio=.4); mt.vidrio('domo_d', '#3d4a47', '#ffd9a0', .35, .04, '#7a8581', .9); mt.liso('ducto_d', '#ccd0d2', '#aeb3b6', mancha=.25, sucio=.4); mt.liso('obscuro_d', '#57504a', '#443e39', mancha=.35, sucio=.5)
    mt.liso('escalon_d', '#6f6a64', '#5d5853', mancha=.35, sucio=.5, veta=.2); mt.losas('anden_d', '#77716a', '#6a645e', '#524d48', .6, .6, .012, .3); mt.liso('brocal_d', '#2b2a29', '#1e1d1c', mancha=.3, sucio=.4); mt.liso('talavera_d', '#2540a0', '#1d3488', mancha=.15, sucio=.3); mt.agua('agua_d', '#3d483d', '#5d6857'); mt.liso('repisa_d', '#8d8478', '#6e665b', mancha=.5, sucio=.6, veta=.5); mt.liso('banco_d', '#b9a184', '#a38c71', mancha=.3); mt.liso('blanco_d', '#e9e8e2', '#d6d4cc', mancha=.15, sucio=.3); mt.liso('chorro_d', '#eef4f6', '#dfe9ee', mancha=.1, sucio=.1); mt.hojas('copa_d', '#3a4c22', '#5d7030', '#7a8740')

# ---- piezas ----
def tira(h, c, z0, z1, mat): h.barrido(c, [(0, z0), (0, z1)], mat, cerrado=False, tapas=False)
def cap_pil(h, w, s, z, a, mat='acanto_d'):
    """Capitel de una pilastra de ancho w que sale s: cáliz, dos coronas de hojas, volutas y ábaco."""
    U = [(-w / 2, 0.), (-w / 2, -s)] + [(-w / 2 + w * i / 6, -s) for i in range(1, 6)] + [(w / 2, -s), (w / 2, 0.)]; F = []
    for t, e, k in ((0, .03, 0), (.07, .05, 0), (.09, .0, 0), (.3, .07, .05), (.37, .13, .07), (.4, .02, 0), (.62, .15, -.07), (.69, .2, -.08), (.72, .06, 0), (.86, .15, 0)):
        F.append([((abs(x) + e + (k * (i % 2 * 2 - 1) if i in (1, 7) else 0)) * (1 if x > 0 else -1) if i in (0, 1, 7, 8) else x * (1 + 2 * e / w), 0. if i in (0, 8) else -s - e - (k * ((i % 2) * 2 - 1) if 1 < i < 7 else 0), z + t * a) for i, (x, _) in enumerate(U)])
    T = (0, .07, .09, .3, .37, .4, .62, .69, .72, .86); h.malla(F[:2], 'marco_d'); h.malla(F[1:], mat, m=lambda i, j, p: (.7 + (j - 4) * .2, T[i + 1] * a)); mat = 'negro_d'; q = w / 2 + .17; h.prisma([(-q, 0), (-q, -s - .17), (-q * .5, -s - .1), (q * .5, -s - .1), (q, -s - .17), (q, 0)], z + a * .87, z + a, mat, base=mat)
    for x in (-1, 1):
        with h.en(x * (w / 2 + .1), -s - .1, z + a * .78, x * 45): h.malla([[(.13 * cos(t), y, .13 * sin(t)) for t in [2 * pi * k / 6 for k in range(7)]] for y in (.06, -.07)], mat, cerrada=True); h.plano([(.13 * cos(2 * pi * k / 6), -.07, .13 * sin(2 * pi * k / 6)) for k in range(6)], mat)
BASA = [(.2, .26), (.2, .4), (.17, .43), (.17, .5), (.08, .54), (.08, .6), (.12, .64), (.1, .7), (0, .72)]
def pilastra(h, w=1., s=MU):
    c = [(-w / 2, s), (-w / 2, 0), (w / 2, 0), (w / 2, s)]; h.barrido(c, BASA, 'basa_d', cerrado=False, tapas=False); tira(h, c, .72, 8.46, 'sillar_d')
    with h.en(0, s, 0): cap_pil(h, w, s, 8.46, 1.02)
def cap_col(h, r, a):
    """Capitel corintio de las columnas grandes: campana, dos coronas de hojas que se doblan, volutas en las esquinas, una flor por cara y el ábaco de lados curvos."""
    C = lambda t, q, z: (q * cos(t), q * sin(t), z)
    R = [(1., 0), (1., .2), (1.05, .45), (1.18, .68), (1.36, .86)]; n = 16; h.malla([[C(2 * pi * i / n, r * q, z * a) for i in range(n + 1)] for q, z in R], 'acanto_d', m=lambda i, j, p: (2.8 * j / n, .12 + .85 * R[i][1]))
    for z0, z1, d, k in ((.03, .4, 0, 1.), (.3, .68, .5, 1.06)):
        def hoja():
            F = []
            for u, sale, an in ((0, .02, .17), (.55, .07, .19), (.9, .14, .15), (1., .25, .1), (.86, .3, .05)): F.append([(x * an, -(r * k + sale - .03 * abs(x)), (z0 + (z1 - z0) * u) * a) for x in (-1, 0, 1)])
            h.malla(F, 'acanto_d', m=lambda i, j, p: (.175 + .16 * (j - 1), (.06, .2, .33, .37, .36)[i]))
        for i in range(8):
            with h.en(0, 0, 0, 45 * (i + d)): hoja()
    for i in range(4):
        with h.en(0, 0, 0, 90 * i + 45): h.prisma([(-.05, -r * 1.2), (-.05, -r * 1.72), (.05, -r * 1.72), (.05, -r * 1.2)], a * .7, a * .87, 'acanto_d', base='acanto_d')
        with h.en(0, 0, 0, 90 * i): h.bulto(0, -r * 1.34, a * .82, .19, .08, .11, 'cornisa_d', 6, 4)
    c = [p for i in range(4) for p in (lambda s, k: [(k * cos(s - .12) * 1.9, k * sin(s - .12) * 1.9), (k * cos(s + .12) * 1.9, k * sin(s + .12) * 1.9), (k * cos(s + pi / 4) * 1.32, k * sin(s + pi / 4) * 1.32)])(pi / 4 + pi / 2 * i, r)]; h.prisma(c, a * .87, a, 'negro_d', base='negro_d')
def columna(h, x, y, z0=.28, z1=9.5, mat='tambor_d', n=20):
    with h.en(x, y, 0):
        h.torno([(.6, z0), (.6, z0 + .14), (.62, z0 + .2), (.58, z0 + .28), (.51, z0 + .33), (.51, z0 + .39), (.55, z0 + .44), (.52, z0 + .52), (.47, z0 + .55)], 'basa_d', n=n); h.torno([(.47, z0 + .55), (.468, 3.4), (.45, 5.6), (.415, 8.4)], mat, n=n); h.torno([(.415, 8.4), (.46, 8.42), (.46, 8.48), (.4, 8.5)], 'basa_d', n=n)
        with h.en(0, 0, 8.5): cap_col(h, .415, z1 - 8.5)
def pedimento(h, w, z, a, sale, mat='marco_d'):   # frontoncito sobre ménsulas; el muro en y 0
    h.prisma(rect(-w / 2, -sale, w / 2, 0), z, z + .1, mat, base=mat); h.losa([(-w / 2, z + .1), (w / 2, z + .1), (0, z + a)], -sale * .55, 0, mat, atras=False)
    for q in (-1, 1): p = [(q * (w / 2 + .03), z + .1), (0, z + a + .02), (0, z + a - .12), (q * (w / 2 - .22), z + .1)]; h.losa(p if q > 0 else p[::-1], -sale, 0, mat, atras=False); h.caja(q * (w / 2 - .24) - .09, -sale * .75, z - .42, q * (w / 2 - .24) + .09, 0, z, mat, base=mat)
def puerta(h):   # las de las alas: roja, de dos hojas, con su marco y frontoncito
    for q in (-1, 1): h.caja(q * .8 - .19, -.07, .26, q * .8 + .19, .02, 2.98, 'marco_d')
    h.caja(-1., -.08, 2.8, 1., .02, 3.36, 'marco_d', base='marco_d'); pedimento(h, 2.14, 3.36, .51, .32)
def ventana_alta(h):   # lo que rodea a cada ventana de arriba; el muro en y 0 y el centro en x 0
    r = .69; A = [pi * k / 8 for k in range(9)]; zc = 15.38; M = 'marco_d'; c = [(r * cos(a), zc + r * sin(a)) for a in A]; c = [(r, 13.04)] + c + [(-r, 13.04)]; h.moldura([(x, 0, z) for x, z in c], (0, -1, 0), [(0, 0), (0, .07), (.1, .1), (.21, .1), (.21, 0)], M); h.caja(-.11, -.17, 16.02, .11, 0, 16.62, M, base=M)
    h.caja(-.95, -.2, 12.86, .95, 0, 13.04, M, base=M); h.caja(-.86, -.16, 12.02, .86, 0, 12.25, M); [h.torno([(.07, 12.25), (.045, 12.33), (.1, 12.5), (.05, 12.72), (.08, 12.86)], M, x, -.1, n=5, suave=True) for x in (-.6, -.3, 0, .3, .6)]
    [h.caja(q * .8 - .1, -.09, 15.2, q * .8 + .1, 0, 15.38, M, base=M) for q in (-1, 1)]
def grupo_alto(h, lados=(-1, 1)):   # media columna entre dos fajas; el eje de la columna en y 0, el muro en y .24
    x0, x1 = min(lados) * .74 if -1 in lados else -.3, max(lados) * .74 if 1 in lados else .3
    for q in lados:   # las fajas, con su propio capitel
        c = [(q * .5 - .2, .24), (q * .5 - .2, .08), (q * .5 + .2, .08), (q * .5 + .2, .24)]; tira(h, c, 13.08, 16.24, 'fuste_d'); G = [(q * .5 + x * (.2 + e), .24 if j in (0, 4) else .08 - e - (.03 if j == 2 else 0) * (1 if i % 2 else -1), z) for i, (z, e) in enumerate(((16.24, .02), (16.42, .05), (16.45, .0), (16.62, .08), (16.66, .03), (16.74, .08), (16.86, .08))) for j, x in enumerate((-1, -1, 0, 1, 1))]; h.malla([G[5 * i:5 * i + 5] for i in range(7)], 'acanto_d', m=lambda i, j, p: (.35 * (j - 2) * .5 + .35, 1.65 * (p[2] - 16.24)))
    h.caja(x0, -.26, 11.7, x1, .2, 12.94, 'fuste_d'); h.caja(x0 - .04, -.3, 12.94, x1 + .04, .2, 13.08, 'marco_d', base='marco_d'); a = (180, 360); h.torno([(.27, 13.08), (.27, 13.14), (.23, 13.18), (.25, 13.24), (.205, 13.28)], 'fuste_d', n=8, a=a); h.torno([(.205, 13.28), (.2, 14.5), (.182, 16.24)], 'fuste_d', n=8, a=a)
    F = [[((r + k * cos(8 * t)) * cos(t) * .18, (r + k * cos(8 * t)) * sin(t) * .18, 16.24 + z) for t in [pi + pi * i / 12 for i in range(13)]] for z, r, k in ((0, 1.1, 0), (.18, 1.2, .14), (.22, 1.02, 0), (.38, 1.4, -.16), (.42, 1.15, 0), (.5, 1.4, 0))]; h.malla(F, 'acanto_d', m=lambda i, j, p: (j * .058, 1.65 * (p[2] - 16.24))); h.prisma([(-.29, .1), (-.29, -.27), (-.15, -.22), (.15, -.22), (.29, -.27), (.29, .1)], 16.74, 16.86, 'negro_d', base='negro_d')
def remate(h):   # el dado con su obelisco, sobre cada eje
    M = 'balaustre_d'; h.caja(-.72, -.12, 17.86, .72, .2, 18.36, M); h.caja(-.78, -.18, 18.36, .78, .26, 18.5, M, base=M); h.caja(-.24, -.24, 17.86, .24, .24, 18.5, M); h.prisma(rect(-.32, -.32, .32, .32), 18.5, 18.64, M, base=M); h.torno([(.2, 18.64), (.15, 18.72), (.17, 18.76)], M, n=6); h.torno([(.2, 18.76), (.065, 19.46), (0, 19.54)], M, n=4, suave=False, g=45)
def baranda(h, w):   # entre dado y dado
    M = 'balaustre_d'; h.caja(-w / 2, -.13, 17.8, w / 2, .15, 17.92, M); h.caja(-w / 2, -.15, 18.33, w / 2, .17, 18.5, M, base=M); n = max(1, round(w / .28))
    for i in range(n): h.torno([(.08, 17.92), (.055, 17.98), (.105, 18.08), (.04, 18.25), (.08, 18.33)], M, -w / 2 + (i + .5) * w / n, .01, n=5)
ARQ = [(0, 9.48), (0, 9.7), (.05, 9.71), (.05, 9.92), (.1, 9.93), (.1, 10.1), (.17, 10.14), (.04, 10.18), (.04, 10.76)]
COR1, DEN, COR2 = [(.04, 10.76), (.1, 10.8), (.12, 10.88), (.12, 10.93)], [(.24, 10.93), (.24, 11.09)], [(.12, 10.93), (.23, 10.93)]
COR3 = [(.24, 11.09), (.36, 11.14), (.36, 11.3), (.8, 11.33), (.8, 11.48), (.86, 11.5), (.93, 11.6), (.93, 11.66), (-1.4, 11.76)]

# ---- las partes ----
CAM = [(-11.8, -.42), (11.8, -.42), (11.8, YF + .02), (XL - .02, YF + .02), (XL - .02, YR - .02), (-XL + .02, YR - .02), (-XL + .02, YF + .02), (-11.8, YF + .02)]   # por donde corre el entablamento
def lados(h, f):   # f(k, h) en cada lado: el paño de las pilastras en y 0, x a la derecha de quien lo ve. S: x = y del edificio; N: x = -y; R: x = -x
    for k, x, y, g in (('S', XL, 0, 90), ('N', -XL, 0, -90), ('R', 0, YR, 180)):
        with h.en(x, y, 0, g): f(k, h)
def cuerpo(h):
    hv = lambda u: [dict(tipo='rebajado', u=u, z=z, w=1.25, h=a, f=f, n=8, prof=.3, fondo='vidrio_d', marco=(.2, .07, 'marco_d')) for z, a, f in ((.73, 2.47, .31), (3.69, 2.38, .37), (6.68, 2.41, .38))]
    def lado(k, h):
        a, b, sg = {'S': (YF + MU, YR - MU, 1), 'N': (-YR + MU, -YF - MU, -1), 'R': (-XL + MU, XL - MU, 0)}[k]; V = [v for y in VANOS for v in hv(sg * y - a)] if sg else []
        with h.fino(1.1): pared(h, (a, MU), (b, MU), 0, 9.5, 'sillar_d', V, 15.)
        if sg:
            def sill(): [h.caja(-.93, -.12, z, .93, 0, z + .2, 'marco_d', base='marco_d') for z in (.5, 3.47, 6.46)]
            with h.en(0, MU, 0): h.repite(sill, [(sg * y, 0, 0) for y in VANOS])
        h.repite(lambda: pilastra(h), [(sg * y, 0, 0) for y in EJES] if sg else [(x, 0, 0) for x in EJR[6:] + EJR[:6]])   # las copias llevan la luz de la de en medio: atrás, una que el friso no tape
    lados(h, lado)
    with h.fino(.45): h.barrido([(-XL, YF + .5), (-XL, YR), (XL, YR), (XL, YF + .5)][::-1], [(.42, -2.9), (.42, .16), (.34, .26), (-.3, .28)], 'basa_d', cerrado=False)   # el banco corrido
    for s in (-1, 1):   # las alas del frente
        x0, x1 = sorted((s * (XL - MU), s * 7.8)); pu = [15.8, 12.76, 9.5]; V = [dict(tipo='rect', u=s * p - x0, z=.26, w=1.22, h=2.54, prof=.35, fondo='puerta_d', hojas=2, filas=4, marco=None) for p in pu] + [dict(tipo='rect', u=s * 9.3 - x0, z=7.9, w=.42, h=1.05, prof=.25, fondo='vidrio_d', marco=(.12, .05, 'marco_d'), cerrado=True)]
        with h.fino(1.2): pared(h, (x0, YF + MU), (x1, YF + MU), -.6, 10.7, 'sillar_d', V, 12.)
        with h.en(0, YF, 0): h.repite(lambda: pilastra(h, 1.03), [(s * x, 0, 0) for x in (17.48, 14.28, 11.2)])
        with h.en(0, YF + MU, 0): h.repite(lambda: puerta(h), [(s * p, 0, 0) for p in pu]); h.caja(s * 10.45 - .16, -.05, 1.7, s * 10.45 + .16, 0, 2.3, 'foco_d')
def entablamento(h):
    P = []
    for a, b in zip(CAM, CAM[1:] + CAM[:1]): P += [q[0] for q in corta(a, b, 26)]
    n = len(P); fr = [i for i in range(n) if abs(P[i][1] + .42) < .01 and abs(P[(i + 1) % n][1] + .42) < .01]
    h.barrido(P, ARQ, 'arq_d'); D = [(max(p, 0), z) for p, z in ARQ]
    for q in corta((-11.8, -.44), (11.8, -.44), 26): h.barrido([q[0], q[1]], D, 'dovela_d', cerrado=False)
    for q in (False, True):   # las dovelas dan la vuelta por los dos costados del pórtico
        with h.en(0, 0, 0, 0, 1, q): h.barrido([(11.82, -.42), (11.82, YF if q else 2.62)], D, 'dovela_d', cerrado=False)
    h.barrido(P, COR1, 'cornisa_d'); h.barrido(P, COR2, 'negro_d'); h.barrido(P, DEN, 'denticulo_d'); h.barrido(P, COR3, 'cornisa_d')
    for i, (a, b) in enumerate(zip(CAM, CAM[1:] + CAM[:1])):   # las ménsulas de la cornisa
        L = hypot(b[0] - a[0], b[1] - a[1]); g = atan2(b[1] - a[1], b[0] - a[0]) * 180 / pi; n = max(2, round(L / .62))
        with h.en(a[0], a[1], 0, g): h.repite(lambda: (h.caja(-.09, -.74, 11.18, .09, -.34, 11.33, 'cornisa_d', base='negro_d')), [((j + .5) * L / n, 0, 0) for j in range(n)])
def letrero(h):
    """Letras doradas del friso, a trazos."""
    O = lambda x0, x1, a0=0, a1=360, z0=0, z1=1, n=12: [((x0 + x1) / 2 + (x1 - x0) / 2 * cos(radians(a0 + (a1 - a0) * i / n)), (z0 + z1) / 2 + (z1 - z0) / 2 * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    G = {'Q': (.95, [O(0, .95), [(.5, .2), (.95, -.12)]]), 'U': (.8, [[(.05, 1), (.05, .35)] + O(.05, .75, 180, 360, 0, .7, 6) + [(.75, .35), (.75, 1)]]), 'E': (.6, [[(.6, 1), (.08, 1), (.08, 0), (.62, 0)], [(.08, .52), (.5, .52)]]), 'N': (.85, [[(.06, 0), (.06, 1), (.8, 0), (.8, 1)]]), 'C': (.85, [O(0, .95, 45, 315)]), 'A': (.85, [[(0, 0), (.43, 1), (.86, 0)], [(.17, .35), (.69, .35)]]),
         'L': (.58, [[(.08, 1), (.08, 0), (.58, 0)]]), 'G': (.9, [O(0, .95, 45, 330), [(.6, .42), (.9, .42), (.9, .1)]]), 'R': (.75, [[(.08, 0), (.08, 1), (.4, 1)] + O(.1, .7, 90, -90, .48, 1, 6) + [(.08, .48)], [(.35, .48), (.76, 0)]]), 'M': (1., [[(.02, 0), (.12, 1), (.5, .15), (.88, 1), (.98, 0)]]), 'O': (.95, [O(0, .95)]), 'D': (.85, [[(.08, 0), (.08, 1), (.35, 1)] + O(-.1, .85, 90, -90, 0, 1, 8) + [(.08, 0)]]), 'I': (.16, [[(.08, 0), (.08, 1)]]), 'S': (.6, [O(.04, .58, 40, 270, .48, 1, 7) + O(.0, .6, 90, -140, 0, .52, 7)])}
    k, m, E = h.carta(), h._m('oro_d'), .33; n = (0, -1, 0)
    for t, x0, x1 in (('QUE', -8.73, -7.65), ('NUNCA', -6.86, -4.93), ('LLEGUE', -4.16, -2.1), ('EL', -1.26, -.68), ('RUMOR', .16, 2.06), ('DE', 2.88, 3.51), ('LA', 4.27, 4.9), ('DISCORDIA', 5.64, 8.7)):
        an = [G[c][0] * E for c in t]; ai = (x1 - x0 - sum(an)) / (len(t) - 1); x = x0
        for c, w in zip(t, an):
            for tr in G[c][1]:
                for (a, b), (d, e) in zip(tr, tr[1:]):
                    l = hypot(d - a, e - b)
                    if l < 1e-6: continue
                    r = (.055 + .075 * abs(e - b) / l) / 2; p, q = -(e - b) / l * r, (d - a) / l * r; f = r * .5; ux, uz = (d - a) / l * f, (e - b) / l * f; ix = [h.v((x + E * u, -.49, 10.31 + E * z), n, (x + E * u, z * E), (x + E * u, z * E), k) for u, z in ((a - ux - p, b - uz - q), (d + ux - p, e + uz - q), (d + ux + p, e + uz + q), (a - ux + p, b - uz + q))]; h.f(ix, m)
            x += w + ai
def portico(h):
    z = .28; C = [(-19., YF + .4), (-19., 6.1), (-12.7, 6.1), (-12.7, -1.), (12.7, -1.), (12.7, 6.1), (19., 6.1), (19., YF + .4)]
    with h.fino(.6): h.gradas(C, z, 4, .145, .34, 'escalon_d', cerrado=False, tapa=False); h.tapa(C + [(7.8, YF + .4), (7.8, 9.6), (-7.8, 9.6), (-7.8, YF + .4)], z, 'anden_d'); h.plano([(-15.5, 4.1, -.3), (-13.9, 4.1, -.3), (-13.9, 6.4, .3), (-15.5, 6.4, .3)], 'escalon_d'); [h.plano(q if s > 0 else q[::-1], 'escalon_d') for s, x in ((1, -13.9), (-1, -15.5)) for q in [[(x, 4.1, -.3), (x, 6.4, -.3), (x, 6.4, .3)]]]
    with h.fino(1.5):
        for x in COLS: columna(h, x, 0)
        for s in (-1, 1): [columna(h, s * 11.385, y) for y in (3.1, 6.12)]; columna(h, s * 4.879, 3.1)
    for s, x0, x1 in ((-1, -7.8, -7.8), (1, 7.8, 7.8)): a, b = (x0, YF + MU), (x0, 9.6); h.muro(*((a, b) if s < 0 else (b, a)), z, 10.7, 'adentro_d')
    V = [dict(tipo='rebajado', u=7.8 + 3.25 * i, z=.4, w=2.3, h=3.45, f=.35, prof=.3, fondo='reja_d', marco=(.22, .07, 'marco_d')) for i in range(-2, 3)] + [dict(tipo='arco', u=7.8 + 3.25 * i, z=6.85, w=1.6, h=3.45, prof=.3, fondo='roja_d', marco=(.16, .08, 'marco_d')) for i in range(-2, 3)]
    with h.fino(1.2): pared(h, (-7.8, 9.6), (7.8, 9.6), z - .1, 10.72, 'adentro_d', V, 8.)
    h.barrido([(-7.8, 9.58), (7.8, 9.58)], [(0, 4.3), (.05, 4.3), (.08, 4.6), (.05, 4.64), (.05, 5.02), (.12, 5.08)], 'marco_d', cerrado=False); h.barrido([(-7.8, 9.58), (7.8, 9.58)], [(.2, 5.08), (.2, 5.22)], 'denticulo_d', cerrado=False, tapas=False); h.barrido([(-7.8, 9.58), (7.8, 9.58)], [(.2, 5.22), (.34, 5.28), (.36, 5.42), (0, 5.46)], 'marco_d', cerrado=False)
    for i in range(-2, 3): h.prisma(rect(3.25 * i - .95, 8.95, 3.25 * i + .95, 9.6), 6.66, 6.82, 'marco_d', base='marco_d'); tira(h, [(3.25 * i - .82, 9.6), (3.25 * i - .82, 9.02), (3.25 * i + .82, 9.02), (3.25 * i + .82, 9.6)], 6.82, 7.75, 'barandal_d')
    for x in (-4.87, -1.625, 1.625, 4.87): c = [(x - .3, 9.6), (x - .3, 9.45), (x + .3, 9.45), (x + .3, 9.6)]; tira(h, c, .28, 4.3, 'adentro_d'); tira(h, c, 5.46, 10.2, 'adentro_d'); h.barrido(c, [(0, 9.3), (.08, 9.4), (.08, 9.55), (0, 9.56)], 'marco_d', cerrado=False)
    D = [(-10.96, .42), (10.96, .42), (10.96, YF + MU), (-10.96, YF + MU)]; h.tapa([(-11.8, -.42), (11.8, -.42), (11.8, YF + .3), (-11.8, YF + .3)], 9.48, 'arq_d', [D], abajo=True)
    h.barrido([(7.8, YF + MU), D[2], D[1], D[0], D[3], (-7.8, YF + MU)], [(0, 9.48), (0, 9.9), (.06, 9.95), (.06, 10.7)], 'arq_d', cerrado=False, tapas=False); h.tapa([(-10.96, .42), (10.96, .42), (10.96, YF + MU), (7.8, YF + MU), (7.8, 9.6), (-7.8, 9.6), (-7.8, YF + MU), (-10.96, YF + MU)], 10.68, 'techo_d', abajo=True)
    for x in (-8.131, -4.879, -1.626, 1.626, 4.879, 8.131): h.prisma(rect(x - .32, .4, x + .32, 9.6 if abs(x) < 7.8 else YF + MU), 9.95 if abs(x) in (8.131, 1.626) else 9.48, 10.68, 'arq_d', base='arq_d')
    h.prisma(rect(-10.96, 2.8, 10.96, 3.4), 9.9, 10.67, 'arq_d', base='arq_d'); [h.prisma(rect(-10.96, y - .12, 10.96, y + .12), 10.35, 10.67, 'arq_d', base='arq_d') for y in (1.6, 4.9, 6.4)]
ZF, PF = lambda x: 16.26 - .416 * abs(x), .416
def fronton(h):
    s = _talla(0); pon(h, s, 4, 'relieve_d', -.35, fronton_d.V0, lambda X, Z, a: min(Z) < ZF(min(abs(X[0]), abs(X[1]))) + .1 and min(abs(X)) < 10.9, fino=2.6)
    X = [-12.72, -6.4, 0, 6.4, 12.72]; perf = lambda P, mat, m=None: h.malla([[(x, -.35 - q, ZF(x) + z) for x in X] for q, z in P], mat, suave=False, m=m)
    perf([(-.1, -.02), (.08, -.02), (.08, .06), (.03, .08), (.03, .15)], 'marco_d'); perf([(.03, .15), (.19, .15)], 'negro_d'); perf([(.19, .15), (.19, .36)], 'denticulo_d', lambda i, j, p: (p[0], .5 + .2 * i)); perf([(.19, .36), (.25, .38), (.25, .54), (.78, .56), (.78, .74), (.84, .77), (.95, .95), (.95, 1.0), (.7, 1.02), (.2, 1.02)], 'cornisa_d')
    def men(): h.caja(-.09, -.35 - .72, .38, .09, -.35 - .2, .56, 'cornisa_d', base='negro_d')
    h.repite(men, [(x, 0, ZF(x)) for x in np.arange(-10.45, 10.5, .55)])
    for q in (-1, 1):   # el techo a dos aguas y sus orillas
        A = [(0, -1.1, 17.28), (0, YF + .9, 17.28), (q * 12.72, YF + .9, ZF(12.72) + 1.02), (q * 12.72, -1.1, ZF(12.72) + 1.02)]; h.plano(A if q < 0 else A[::-1], 'azotea_d'); B = [(q * 12.72, -1.3, 11.6), (q * 12.72, YF + .5, 11.6), (q * 12.72, YF + .5, ZF(12.72) + 1.02), (q * 12.72, -1.3, ZF(12.72) + 1.02)]; h.plano(B if q > 0 else B[::-1], 'cornisa_d')
        h.caja(q * .5 - .5, YF - 1.6, 17.2, q * .5 + .5, YF + .8, 17.36, 'blanca_d')
    for x in (-9.24, -5.29, 5.08, 9.2): h.caja(x - .2, -1.2, 11.76, x + .2, -.95, 11.9, 'foco_d'); h.bola(x, -1.02, 11.86, .22, 'foco_d', 7, 5)
D_ = dict(F=.61, S=.4, N=.4, R=.5)   # cuánto se mete el eje de las columnas de arriba
def alto(h):
    W = lambda u, z0=13.04: dict(tipo='arco', u=u, z=z0, w=1.38, h=3.03, n=8, prof=.3, fondo='ventanal_d'); d = D_
    ESQ = (XL - d['S'] - .24, YF + d['F'] + .24, YR - d['R'] - .24)   # el muro de arriba
    def lado(k, h, ej, a, b, hueco, solo=()):
        V = [(p + q) / 2 for p, q in zip(ej, ej[1:]) if not (hueco and p < 0 < q)]; q = d[k]
        with h.fino(1.5): pared(h, (a, q + .24), (b, q + .24), 11.6, 16.9, 'calido_d', [W(v - a) for v in V], 13.)
        with h.en(0, q + .24, 0), h.fino(1.4): h.repite(lambda: ventana_alta(h), [(v, 0, 0) for v in V[1:] + V[:1]])   # enfrente, la de la luz no puede ser la que tapa el frontón
        with h.en(0, q, 0), h.fino(1.4):
            m = [e for e in ej if e not in (ej[0], ej[-1])]; h.repite(lambda: grupo_alto(h), [(e, 0, 0) for e in m[1:] + m[:1]])
            for e, s in ((ej[0], 1), (ej[-1], -1)):
                with h.en(e): grupo_alto(h, (s,))
            h.repite(lambda: remate(h), [(e, 0, 0) for e in ej])
            for w in {round(q_ - p, 3) for p, q_ in zip(ej, ej[1:]) if not (hueco and p < 0 < q_)}: h.repite(lambda: baranda(h, w - 1.44), [((p + q_) / 2, 0, 0) for p, q_ in zip(ej, ej[1:]) if abs(q_ - p - w) < .002])
            if hueco:
                n = 7; w = (ej[3] - ej[2]) / n; h.repite(lambda: baranda(h, w - .5), [(ej[2] + (i + .5) * w, 0, 0) for i in range(n)]); h.repite(lambda: (h.caja(-.26, -.16, 17.8, .26, .22, 18.42, 'balaustre_d'), h.caja(-.3, -.2, 18.42, .3, .26, 18.54, 'balaustre_d', base='balaustre_d')), [(ej[2] + i * w, 0, 0) for i in range(1, n)])
    with h.en(0, YF, 0): lado('F', h, [-x for x in EJF[::-1]] + EJF, -ESQ[0], ESQ[0], True)
    lados(h, lambda k, h: lado(k, h, EJES if k == 'S' else [-y for y in EJES[::-1]] if k == 'N' else EJR, *{'S': (ESQ[1], ESQ[2]), 'N': (-ESQ[2], -ESQ[1]), 'R': (-ESQ[0], ESQ[0])}[k], False))
    # el entablamento, que se adelanta sobre cada columna
    bas, sal, an = .1, -.2, .74; P = []
    def corre(ej, f, hueco=False):   # f(x, y) pasa del lado al edificio
        for i, e in enumerate(ej):
            if i: P.append(f(e - an, bas)); P.append(f(e - an, sal))
            if i < len(ej) - 1: P.append(f(e + an, sal)); P.append(f(e + an, bas))
    q = d['F']; corre([-x for x in EJF[::-1]] + EJF, lambda x, y: (x, YF + q + y)); P.append((XL - d['S'] - sal, YF + q + sal)); corre(EJES, lambda x, y: (XL - d['S'] - y, x)); P.append((XL - d['S'] - sal, YR - d['R'] - sal)); corre(EJR, lambda x, y: (-x, YR - d['R'] - y)); P.append((-XL + d['S'] + sal, YR - d['R'] - sal)); corre([-y for y in EJES[::-1]], lambda x, y: (-XL + d['N'] + y, -x)); P.append((-XL + d['N'] + sal, YF + q + sal))
    h.barrido(P, [(-.3, 16.86), (0, 16.86), (0, 17.0), (.03, 17.01), (.03, 17.24), (.08, 17.27), (.08, 17.32)], 'arq_d'); h.barrido(P, [(.08, 17.34), (.12, 17.34)], 'negro_d'); h.barrido(P, [(.12, 17.34), (.12, 17.46)], 'denticulo_d'); h.barrido(P, [(.12, 17.46), (.15, 17.5), (.15, 17.56), (.25, 17.58), (.25, 17.68), (.31, 17.8), (.31, 17.86), (-.5, 17.92)], 'cornisa_d')
def techos(h):
    T, d = 17.6, D_; x1, y0, y1 = XL - d['S'] - .1, YF + d['F'] + .1, YR - d['R'] - .1
    with h.fino(.35):
        for a, b in ((y0, 34), (34, 60), (60, y1)): h.tapa(rect(-x1, a, x1, b), T, 'azotea_d')
        P = [(-x1, y0), (x1, y0), (x1, y1), (-x1, y1)]; h.barrido([p for a, b in zip(P, P[1:] + P[:1]) for p in [q[0] for q in corta(a, b, 26)]][::-1], [(.02, T), (.02, 17.84)], 'balaustre_d')
    h.tapa(rect(-10.5, y0 + .2, 10.5, y0 + 1.6), T + .03, 'blanca_d')
    # el domo de cristal del vestíbulo
    c = (.3, 17.5); h.torno([(6.15, T), (6.15, 18.62), (5.9, 18.74)], 'blanca_d', *c, n=32); h.torno([(5.9, 18.72), (5.55, 19.28), (4.6, 19.78), (3., 20.1), (1.2, 20.23), (0, 20.25)], 'domo_d', *c, n=32, m=lambda t, r, z: (t * 6, r)); h.repite(lambda: h.caja(-.12, -.12, 17.95, .12, .12, 18.35, 'obscuro_d'), [(c[0] + 6.1 * cos(t), c[1] + 6.1 * sin(t), 0) for t in np.arange(20) * pi / 10]); [h.tubo([(c[0] + r * cos(t), c[1] + r * sin(t), z) for r, z in ((5.92, 18.72), (5.58, 19.3), (4.62, 19.81), (3., 20.13), (1.2, 20.26))], .045, 'blanca_d', 4, False) for t in np.arange(16) * pi / 8]
    # la sala: un cono tendido con su linterna y dos buhardas; el escenario, a dos aguas
    c = (0, 37.5); h.torno([(9.7, T), (9.7, 18.5), (7.2, 20.1), (4.4, 21.5), (1.7, 22.4)], 'cono_d', *c, n=20, suave=False); [h.tubo([(c[0] + r * cos(t), c[1] + r * sin(t), z + .03) for r, z in ((9.7, 18.5), (7.2, 20.1), (4.4, 21.5), (1.7, 22.4))], .07, 'blanca_d', 4, False) for t in np.arange(20) * pi / 10]
    h.caja(-1.3, 36.2, 22.2, 1.3, 38.8, 23.1, 'blanca_d'); h.piramide(0, 37.5, 23.1, 2.9, 1.1, 'blanca_d')
    for x in (-1.7, 2.8): h.caja(x - .6, 28.6, 18.7, x + .6, 31.5, 20.1, 'blanca_d'); h.plano([(x - .45, 28.58, 19.), (x + .45, 28.58, 19.), (x + .45, 28.58, 19.9), (x - .45, 28.58, 19.9)], 'obscuro_d')
    for y, s in ((55.5, 1), (80., -1)): h.plano([(-10.5, y, T), (11.2, y, T), (11.2, y, 22.1), (.35, y, 23.2), (-10.5, y, 22.1)][::s], 'blanca_d')
    for a, b in ((55.5, 68), (68, 80)): h.plano([(11.2, a, T), (11.2, b, T), (11.2, b, 22.1), (11.2, a, 22.1)], 'blanca_d'); h.plano([(-10.5, b, T), (-10.5, a, T), (-10.5, a, 22.1), (-10.5, b, 22.1)], 'blanca_d'); h.plano([(11.5, a - .2, 22.05), (11.5, b, 22.05), (.35, b, 23.28), (.35, a - .2, 23.28)], 'blanca_d'); h.plano([(-10.8, b, 22.05), (-10.8, a - .2, 22.05), (.35, a - .2, 23.28), (.35, b, 23.28)], 'blanca_d')
    h.caja(2.2, 55.42, T, 3.3, 55.6, 19.8, 'obscuro_d')
    for x, y, a, b, z in ((-14.2, 45, 1.3, 2.6, 1.5), (-13.6, 51, 1.1, 1.6, 1.2), (13.4, 41, 1.3, 2.2, 1.6), (14.2, 48, 1.1, 1.8, 1.3), (13.2, 53, 1.4, 1.4, 1.1), (-13.8, 66, 1.2, 3., 1.4), (14.4, 70, 1.1, 2.6, 1.3)): h.caja(x - a, y - b, T, x + a, y + b, T + z, 'ducto_d')
    az = np.random.default_rng(8)   # el aire acondicionado que llena la azotea por los dos lados
    for i in range(26):
        q, y = (-1, 1)[i % 2], 25 + 53 * az.random(); x, a, b, z = q * (11.9 + 3.6 * az.random()), .35 + .5 * az.random(), .4 + .9 * az.random(), .5 + .9 * az.random()
        if y < 47 and hypot(x, y - 37.5) < 11.2: x = q * 15.2
        h.caja(x - a, y - b, T, x + a, y + b, T + z, 'ducto_d' if i % 3 else 'blanca_d')
    for p in ([(-15, 28, 18.9), (-9.6, 28.2, 18.9), (-4, 27.6, 18.9)], [(-14.2, 47, 18.6), (-10.4, 46, 18.6)], [(13.4, 43, 18.8), (9.6, 44, 18.8)], [(14.2, 50, 18.4), (14.4, 67, 18.4)]): h.tubo(p, .22, 'blanca_d', 6)
    h.caja(-.5, y0 - .2, 17.8, .5, y0 + .7, 18.9, 'blanca_d'); h.tubo([(0, y0 + .2, 18.9), (0, y0 + .2, 25.6)], [.05, .03], 'blanca_d', 6)
def espalda(h):
    """La repisa, el Friso de los Fundadores y su espejo de agua."""
    with h.en(0, YR, 0, 180):
        s = _talla(1); u = friso_d.U0; Q = lambda x, z: (x - u, z - (friso_d.V0 - 4 * (s.A.shape[0] - 1) / s.esc))
        with h.en(u): pon(h, s, 4, 'bronce_d', -.06, friso_d.V0, lambda X, Z, a: a.max() > .05 and Z[1] > .1, 1.7, 2.2, corte=.05)
        h.barrido([(-17.9, .3), (-17.9, -3.), (18.6, -3.), (18.6, .3)], [(0, -2.9), (0, .1), (.06, .12), (.06, .24), (-.1, .26)], 'repisa_d', cerrado=False); h.tapa(rect(-18, -3.05, 18.7, .3), .255, 'repisa_d'); h.barrido([(-17.9, -3.), (18.6, -3.)], [(.03, -1.42), (.03, -1.24), (0, -1.22)], 'talavera_d', cerrado=False, tapas=False)
        A = [(-17.9, -15.45), (18.6, -15.45), (18.6, -3.), (-17.9, -3.)]; h.tapa(A, -1.42, 'agua_d'); B = [(-18.3, -3.), (-18.3, -15.85), (19., -15.85), (19., -3.)]; h.barrido(B, [(-.32, -2.9), (-.32, -1.95), (0, -1.95), (0, -1.61), (.05, -1.6), (.05, -1.45), (-.4, -1.44), (-.4, -1.6)], 'brocal_d', cerrado=False); h.gradas(B, -1.95, 1, .21, .45, 'escalon_d')
        for x in (-19.6, 20.3): h.torno([(1.1, -2.4), (1.1, -1.75), (.95, -1.6), (0, -1.58)], 'banco_d', x, -9.2, n=16, ex=.75)
        al = np.random.default_rng(6); h.cables = []; h.cable = 'chorro_d'   # los chorros se van como cintas delgadas, igual que los tirantes del puente
        with h.fino(.4):
            for x in np.arange(-17.2, 18, .42): x += .2 * al.random(); y = -3.5 - .6 * al.random(); v = len(h.P); h.tubo([(x, y, -1.42), (x + .1 * al.random(), y - .08, -.62 + .55 * al.random())], .04, 'chorro_d', n=4, tapas=False); h.cables.append((v, len(h.P), 0))
        h.caja(-.95, -16.6, -2.3, .95, -16.45, -1.45, 'blanca_d')
    with h.en(XL - MU, 84.64, 0, 90): h.caja(-.62, -.08, -1.9, .62, .05, .9, 'obscuro_d')   # la puerta de la sala de cámara, en el último claro del costado sur
def alrededor(h):
    p = lambda x, y: -PISO + tierra(x)   # el piso en cada lugar (x: hacia el fondo)
    def fuente():   # de piedra negra, cuadrada, con mascarones
        h.caja(-.95, -.95, -.6, .95, .95, .18, 'escalon_d'); h.prisma(rect(-.62, -.62, .62, .62), .18, .95, 'brocal_d'); h.prisma(rect(-.8, -.8, .8, .8), .95, 1.14, 'brocal_d', base='brocal_d'); h.torno([(.3, 1.14), (.42, 1.3), (.36, 1.42), (0, 1.44)], 'brocal_d', n=8)
    h.repite(fuente, [(q * 25.2, y, p(y, 0)) for y in (21.4, 31.4, 75.9, 85.9) for q in (1,)]); h.repite(fuente, [(-25.4, y, p(y, 0)) for y in (22.5, 48.)])
    B = [(x, -5.6, p(0, 0)) for x in np.arange(-34, 35, 2.45) if abs(x) < 24]; h.repite(lambda: h.torno([(.24, -.1), (.17, .82), (.13, .9), (0, .94)], 'blanco_d', n=8), B)
    for x, y, a, s in ((-24.8, 14.5, 4.6, 1), (-24.6, 18.8, 4.9, 2), (-24.8, 27, 4.7, 3), (-24.7, 34, 5., 4), (-24.9, 41, 4.6, 5), (-24.6, 55, 4.9, 6), (-24.8, 63, 4.7, 7), (-24.8, 72, 5., 8), (24.8, 14.8, 4.4, 9), (24.9, 26.5, 4.6, 10), (24.6, 37, 4.8, 11), (24.8, 46, 4.5, 12), (24.7, 55, 4.7, 13), (24.9, 65, 4.6, 14)): _arbol(h, x, y, p(y, 0), a, s)
    with h.en(33.7, 92, p(92, 0)): h.caja(-.9, -.9, -.5, .9, .9, 1.1, 'escalon_d'); h.figura(0, 0, 1.1, 2.6, 'brocal_d', 90, pliegues=9)
def _arbol(h, x, y, z, a, s):
    with h.en(x, y, z): h.arbolito(0, 0, a, 'copa_d', s, .36)

def _suave(t): t = min(1., max(0., t)); return t * t * (3 - 2 * t)
def tierra(y): return -.0102 * max(0., y) - .85 * _suave((y - 36) / 55)   # la plaza de atrás queda como dos metros más abajo
def desnivel(dx, dy): return tierra(dx * cos(radians(2.37)) + dy * sin(radians(2.37)))
def suelo(s):
    Y = [-300, 0] + list(np.arange(20, 101, 8.)) + [320]
    with s.en(0, 0, 0, GIRO):
        for a, b in zip(Y, Y[1:]): s.plano([(-300, a, tierra(a)), (300, a, tierra(a)), (300, b, tierra(b)), (-300, b, tierra(b))], 'plaza')
def suelo_degollado(e): pass
def modela(h):
    with h.en(0, 0, PISO, GIRO):
        for f in (cuerpo, entablamento, letrero, portico, fronton, alto, techos, espalda, alrededor): f(h)
def lejos(h):
    m = 'v'
    with h.en(0, 0, PISO, GIRO):
        h.prisma(rect(-18.6, 8.2, 18.6, 87.4), -3, 11.7, m); h.prisma(rect(-18.1, 8.8, 18.1, 87), 11.7, 18.3, m); h.prisma(rect(-11.8, -.4, 11.8, 8.2), 9.5, 11.7, m, base=m); [h.caja(x - .45, -.45, .2, x + .45, .45, 9.5, m) for x in COLS]; h.plano([(-12.7, -.5, 11.7), (12.7, -.5, 11.7), (0, -.5, 17.2)], m); h.plano([(-12.7, -1.2, 11.9), (0, -1.2, 17.2), (0, 9, 17.2), (-12.7, 9, 11.9)][::-1], m); h.plano([(12.7, -1.2, 11.9), (0, -1.2, 17.2), (0, 9, 17.2), (12.7, 9, 11.9)], m)
        h.torno([(6, 17.6), (5.6, 19.8), (3, 20.9), (0, 21)], m, .3, 17.5, n=12); h.torno([(9.7, 17.6), (9.7, 18.5), (4.4, 21.5), (1.5, 22.4), (0, 24)], m, 0, 37.5, n=12); h.plano([(-10.5, 55.5, 17.6), (11.2, 55.5, 17.6), (11.2, 55.5, 22.1), (.35, 55.5, 23.2), (-10.5, 55.5, 22.1)], m); h.plano([(11.2, 55.5, 22.1), (11.2, 80, 22.1), (.35, 80, 23.2), (.35, 55.5, 23.2)], m); h.plano([(-10.5, 80, 22.1), (-10.5, 55.5, 22.1), (.35, 55.5, 23.2), (.35, 80, 23.2)], m); h.plano([(11.2, 55.5, 17.6), (11.2, 80, 17.6), (11.2, 80, 22.1), (11.2, 55.5, 22.1)], m); h.plano([(-10.5, 80, 17.6), (-10.5, 55.5, 17.6), (-10.5, 55.5, 22.1), (-10.5, 80, 22.1)], m)
