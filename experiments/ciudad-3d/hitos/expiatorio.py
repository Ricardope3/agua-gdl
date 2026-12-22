"""El Templo Expiatorio del Santísimo Sacramento.
Planta: Overture Maps. Alturas: resueltas con las cámaras de cuatro fotos aéreas de Wikimedia Commons sobre esa planta (al pie de las cruces, unos 54 m la torre del reloj y 62 m la aguja calada): aproximadas.
Marco: x al oriente desde el eje de la nave, y hacia adentro desde el paño de la fachada (que ve al sur)."""
from math import pi, sin, cos, tan, radians, sqrt, hypot, atan2
import numpy as np
from kit import circulo, rect, regular, bisel, arco, vano
CENTRO, GIRO = (-1048.1, 374.2), 1.4
def _r(p): a = radians(GIRO); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
def _v(ojo, mira, f, tam): return dict(ojo=_r((*ojo[:2], ojo[2] + .78)), mira=_r((*mira[:2], mira[2] + .78)), f=f, tam=tam)
VISTAS = {   # las primeras, desde donde se tomaron las fotos
    'foto0': _v((-1., -60.4, 24.1), (-2.8, -.6, 19.4), 45.5, (900, 1600)), 'foto5': _v((46.5, -82., 58.8), (21.7, -29.1, 45.5), 73.8, (1600, 900)), 'foto6': _v((-66.6, -86.4, 46.1), (-39.8, -33.9, 35.), 73.7, (1600, 900)), 'foto3': _v((-15.7, -22.8, 39.8), (-18.6, 36.6, 47.8), 45.8, (900, 1600)),
    'foto4': _v((-50.1, 126.3, 127.), (-36.4, 85.8, 84.9), 67., (1600, 900)), 'foto4z': _v((-50.1, 126.3, 127.), (-16.5, 27., 23.8), 18.8, (1500, 1250)), 'atras': _v((30.6, 77.6, .8), (-2.9, 30.6, 17.2), 45.6, (900, 1600)),
    'noroeste': _v((-78, 118, 78), (-12, 22, 16), 40, (1280, 860)), 'portadas': _v((0, -34, 9), (0, 0, 11), 50, (1280, 900)), 'aguja': _v((0, 5.5, 47.5), (0, 33.5, 44.4), 48, (900, 1600)), 'calle': _v((-52, -52, 3), (-9, 8, 26), 62, (1000, 1300))}
LUCES = [((x, -13, .6), (x, 2, 17), (1., .74, .46), 5200, 80) for x in (-17, -8.7, 0, 8.7)] + [((-17, -11, 1), (-17, 0, 40), (1., .78, .5), 15000, 34), ((-34, 2, 11.5), (-18, 3.4, 38), (1., .78, .5), 9000, 40), ((-8.5, 20, 18.5), (-16, 5, 40), (1., .78, .5), 6000, 60)] + [((sx * 9.5, y, 18.8), (0, 33.5, 42), (1., .8, .52), 8000, 60) for sx in (-1, 1) for y in (24, 41)] + [((0, 33.5, 27), (0, 33.5, 50), (1., .82, .55), 5000, 70), ((23, 12, .6), (13, 14, 14), (1., .74, .46), 4200, 95), ((23, 36, .6), (8, 38, 18), (1., .74, .46), 4200, 95), ((6, 62, .6), (0, 42, 20), (1., .74, .46), 5200, 85), ((-42, -6, .6), (-34, 9, 7), (1., .74, .46), 2600, 100)]

def materiales(mt):
    from materiales import srgb
    mt.piedra('sillar_e', '#ddd3c4', '#9d9488', '#a39b8f', .42, .82, .016, .24, .3, .45, .15, .35, '#b3a08b'); mt.piedra('sillar_b', '#dcc6af', '#a28876', '#94826f', .44, .86, .016, .26, .28, .5, .15, .35, '#a07c6a'); mt.piedra('rosa_e', '#cbb1ab', '#b59994', '#a9908b', .3, .6, .014, .22, .2, .5, .14, .3, '#8d7470'); mt.piedra('muro_e', '#d3c6b3', '#a3958a', '#978b7e', .36, .72, .015, .26, .32, .5)
    mt.piedra('portal_e', '#86625d', '#583d3a', '#8a6f69', .3, .74, .014, .3, .25, .5, .22, .45, '#8d6c66'); mt.piedra('rosa_l', '#bfa8a2', '#9a827c', '#77605b', 1.4, .3, .014, .2, .1, .4); mt.piedra('puerta_e', '#6a4327', '#54331e', '#3a2314', 2.2, .22, .012, .2, .2, .5); mt.liso('rosa_c', '#d6c3be', '#c0a9a4', mancha=.25, sucio=.5, veta=.25)
    mt.liso('mold_e', '#c9c0b1', '#a59b8e', mancha=.3, sucio=.5, veta=.3); mt.liso('mold_r', '#b09a93', '#957e78', mancha=.3, sucio=.55, veta=.2); mt.liso('rojiza', '#74524e', '#563c3a', mancha=.3, sucio=.6, veta=.2); mt.liso('rem_e', '#b0a596', '#8a8075', mancha=.35, sucio=.4, veta=.3); mt.liso('calada', '#c4bfb5', '#a19b91', mancha=.3, sucio=.45, veta=.25); mt.liso('hueco_e', '#4b4138', '#3b332c', sucio=.6)
    mt.liso('techo_n', '#bd8479', '#a2645c', mancha=.4, sucio=.4, veta=.0, bump=.05); mt.liso('techo_r', '#9c5351', '#7d3b3c', mancha=.4, sucio=.4, veta=.0, bump=.05); mt.liso('techo_s', '#ad7f74', '#8f635b', mancha=.4, sucio=.35, veta=.0, bump=.05); mt.piedra('sillar_c', '#d8c5a6', '#b39d7f', '#a08d72', .4, .8, .016, .26, .28, .45, .15, .35, '#a08a70'); mt.liso('mold_c', '#c9b596', '#a8957b', mancha=.3, sucio=.5, veta=.3); mt.piedra('claro_e', '#d8d0c2', '#c0b8aa', '#9b9488', .13, 2.6, .01, .2, .1, .4, .1, .1); mt.liso('marmol_e', '#f1f3f6', '#e2e4e6', mancha=.12, sucio=.5, veta=.12, cerca=.4); mt.vidrio('vitral_e', '#2a3035', '#ffbf6e', 1.15, .035, '#4a4741', .42); mt.liso('hierro_e', '#3a3a3c', '#4a4846', bump=0, sucio=.2)
    mt.liso('lamina_e', '#b9bcb8', '#8f9390', mancha=.3, sucio=.4, bump=0); mt.liso('toldo_e', '#7fa79a', '#6b8f86', mancha=.2, sucio=.3, bump=0); mt.hojas('hoja_e', '#6f8c2c', '#9db53a', '#c3cf55')
    y, x = np.mgrid[0:64, 0:64] / 64.; mt.pintado('solar_e', np.where(((x % .5 < .03) | (y % .25 < .03))[..., None], srgb('#9aa3ad'), srgb('#26364d')), 1.7, 3.4, sucio=.1)
    # carátula del reloj: 2.6 x 4 m, con el centro a 1.35 m del borde de abajo
    H, W = 640, 416; y, x = np.mgrid[0:H, 0:W] / 160.; u, v = x - 1.3, y - 1.35; R, A = np.hypot(u, v), np.arctan2(u, v); a = np.ones((H, W, 3), np.float32) * srgb('#1a49b4'); oro = srgb('#e0b566')
    a = np.where(((R > .74) & (R < 1.2))[..., None], srgb('#14130f'), a); a = np.where((((abs(R - .74) < .022) | (abs(R - 1.2) < .025)))[..., None], oro, a); k = (np.round(A / (pi / 6)) % 12).astype(int); d = A - np.round(A / (pi / 6)) * pi / 6; s = d * R
    trazos = [4, 1, 2, 3, 3, 2, 3, 4, 4, 3, 2, 3]   # palotes de los números romanos
    for j in range(12): m = trazos[j]; t = np.zeros(R.shape, bool); [np.logical_or(t, abs(s - (i - (m - 1) / 2) * .068) < .017, out=t) for i in range(m)]; a = np.where(((k == j) & t & (R > .84) & (R < 1.1))[..., None], oro, a)
    for g, l, w in ((radians(182), 1.02, .03), (radians(171), .66, .045)): p, q = u * sin(g) + v * cos(g), abs(u * cos(g) - v * sin(g)); a = np.where(((p > -.2) & (p < l) & (q < w * (1.6 - p / l)))[..., None], oro, a)
    a = np.where((R < .07)[..., None], oro, a)
    for sx in (-1, 1): q = np.hypot(u - sx * 1.02, v + 1.05); an = np.arctan2(u - sx * 1.02, v + 1.05); a = np.where((q < .1 + .07 * abs(np.cos(4 * an)))[..., None], oro, a)
    mt.pintado('reloj_e', a, 2.6, 4., sucio=.15, mancha=.05, repite=False, luz='#a9c4ff', brillo=.8)
    # mosaicos dorados de los hastiales
    az = np.random.default_rng(5); N = 110
    def cuadro(w, h, cx, cy):
        H, W = int(h * N), int(w * N); y, x = np.mgrid[0:H, 0:W] / float(N); x = x - w / 2; te = np.kron(az.random((H // 4 + 1, W // 4 + 1)), np.ones((4, 4)))[:H, :W]; b = srgb('#dcb35f') * (.88 + .22 * te[..., None]); r, a = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx); m = abs(np.sin(7 * a + 1.5 * np.sin(3.2 * r + 3 * np.sin(2 * a)))) < .17; return x, y, np.where((m & (r > .5))[..., None], srgb('#cf7a3c') * (.88 + .22 * te[..., None]), b).astype(np.float32), te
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

# ---- piezas góticas ----
def gancho(h, r, mat): h.torno([(0, -r * .5), (r, r * .25), (0, r * 1.35)], mat, n=4, suave=False)
def flor(h, x, y, z, r, mat): h.torno([(r * .32, 0), (r * .36, r * .5), (r, r * .85), (r * .92, r * 1.2), (r * .32, r * 1.4), (r * .56, r * 2.), (0, r * 2.8)], mat, x, y, z, n=8, filo=50)
def aguja(h, x, y, z, a, alto, mat, n=8, niveles=7, r=.1, piedra=None):
    """Pirámide de n lados con ganchos en las aristas y florón; a: apotema abajo."""
    R = a / cos(pi / n); h.torno([(R, 0), (.1 * R, alto * .9)], piedra or mat, x, y, z, n=n, suave=False, g=180 / n); P = []
    for j in range(niveles):
        t = (j + .35) / niveles; q = R * (1 - .9 * t) + r * .15; P += [(x + q * cos(pi / n + 2 * pi * i / n), y + q * sin(pi / n + 2 * pi * i / n), z + alto * .9 * t) for i in range(n)]
    h.repite(lambda: gancho(h, r, mat), P); f = max(.12 * R + r * .9, r * 1.5); flor(h, x, y, z + alto - f * 2.8, f, mat)
def gabletes(h, x, y, z, a, alto, mat, n=8, sale=.08):
    w = a * tan(pi / n) + sale * .4
    for i in range(n):
        with h.en(x, y, z, 360 / n * i): h.losa([(-w, 0), (w, 0), (0, alto)], -a - sale, -a * .25, mat, atras=False)
def pinaculo(h, w, fuste, alto, mat='rem_e', r=.06, n=4, niveles=6):
    """Fuste cuadrado con gabletes y su aguja, en el origen."""
    q = w / 2; h.prisma(rect(-q, -q, q, q), 0, fuste, mat, tapa=False); h.barrido(rect(-q, -q, q, q), [(0, 0), (.08 * w, .02), (.08 * w, .12 * w), (0, .2 * w)], mat, z=fuste - .25 * w); gabletes(h, 0, 0, fuste, q, w * 1.05, mat, 4, .03); aguja(h, 0, 0, fuste + .12 * w, q * .74, alto - fuste - .12 * w, mat, n, niveles, r * 1.25)
def anillo(a, z, e=.13): return [(a, z - .3), (a + e, z - .14), (a + e, z + .02), (a - .02, z + .2)]
def pilar(h, x, y, a, z1, anillos, mat='sillar_e', bajo='sillar_b', corte=11.1, n=8):
    """Contrafuerte de ocho lados, con basa, anillos de moldura y un nicho ciego al frente."""
    c = cos(pi / n); z0 = -2.; p = [(a + .34, -2), (a + .34, 1.0), (a + .17, 1.35)]; m = lambda q: [(r / c, z) for r, z in q]; h.torno(m(p[:2]), 'rojiza', x, y, n=n, suave=False, g=180 / n); h.torno(m(p[1:]), 'mold_r', x, y, n=n, suave=False, g=180 / n); z0, q = 1.35, a + .17
    for z in list(anillos) + [z1]:
        h.torno(m([(q, z0), (q, z - .3)]), bajo if z <= corte + .1 else mat, x, y, n=n, suave=False, g=180 / n); h.torno(m(anillo(q, z)), 'mold_r' if z <= corte + .1 else 'mold_e', x, y, n=n, suave=False, g=180 / n); z0, q = z + .2, max(q - .06, a)
    return q
def nicho(h, w, alto, mat, y0, y1=.0): h.losa([(-w / 2, 0), (w / 2, 0), (w / 2, alto * .7), (0, alto), (-w / 2, alto * .7)], y0, y1, mat, atras=False, huecos=[vano('ojival', 0, .08, w * .62, alto * .78, 6)])
def banda(w1, h1, w2, h2, n=12, k=1.): a, b = vano('ojival', 0, 0, w1, h1, n, k), vano('ojival', 0, 0, w2, h2, n, k); return [b[0], a[0]][::-1] + b[:1] + b[:1:-1] + [b[1], a[1]] + a[2:]
def red(w, zs, b, r=.062, p=.14):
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
        h.tubo([(x, y0 - .02, zz) for x, zz in q], .045, mat, 4, False)
    b = [xs[0] - an[0] / 2 + .05] + [(x + w / 2) for x, w in zip(xs[:-1], an[:-1])] + [xs[-1] + an[-1] / 2 - .05]; h.repite(lambda: h.torno([(.1, 0), (.1, .1), (.055, .16), (.055, alto * .56), (.1, alto * .62), (.1, alto * .68)], mat, n=6), [(x, y0 - .03, z + .05) for x in b])
    if ganchos: h.repite(lambda: gancho(h, .1, mat), [(x, (y0 + y1) / 2, z + alto + w * pico + .06) for x, w in zip(xs, an)]); h.repite(lambda: gancho(h, .06, mat), [(x + s * w * .27, y0 - .02, z + alto + w * pico * .52) for x, w in zip(xs, an) for s in (-1, 1)])
def hastial(h, w, z, alto, y, g, mat, r=.15, paso=.42, an=.3, remate=.34, dos=False):
    """Albardilla y ganchos de un gablete de w metros; g: su grueso hacia atrás."""
    h.moldura([(w / 2, y, z), (0, y, z + alto), (-w / 2, y, z)], (0, -1, 0), [(0, 0), (0, .12), (an * .3, .2), (an, .2), (an, -g)], mat); l = hypot(w / 2, alto); k = int(l / paso); up = an / (w / 2 / l)
    if r: h.repite(lambda: gancho(h, r, mat), [(s * w / 2 * (1 - (i + .5) / k), y - .05, z + alto * (i + .5) / k + up + r * .2) for s in (-1, 1) for i in range(k)])
    if dos: a = 1 - .62 / (w / 2 / l) / (w / 2) * .5; h.repite(lambda: gancho(h, r * .62, mat), [(s * w / 2 * (1 - (i + .5) / k) * a, y - .1, z + alto * a * (i + .5) / k + .06) for s in (-1, 1) for i in range(k)])
    if remate: flor(h, 0, y - .02, z + alto + up * .85, remate, mat)
def cruz_(h, x, y, z, alto, g=0):   # cruz de fierro calada, con remates de trébol
    with h.en(x, y, z, g):
        a, d, w, zc = .045, .1, alto * .29, alto * .6; m = 'hierro_e'; [h.caja(s * d - a / 2, -a, 0, s * d + a / 2, a, alto, m) for s in (-1, 1)]; [h.caja(-w, -a, zc + s * d - a / 2, w, a, zc + s * d + a / 2, m, base=m) for s in (-1, 1)]; h.torno([(.2, 0), (.2, .06), (.07, .2), (.05, .3)], m, n=8)
        for u, v in ((-w, zc), (w, zc), (0, alto)): [h.bola(u + p * .13 + .1 * (u > 0) * (p == 0) - .1 * (u < 0) * (p == 0), 0, v - .08 + q * .13, .085, m, 6, 4) for p, q in ((0, 0), (0 if u else 1, 1 if u else 0), (0 if u else -1, -1 if u else 0))]
        h.torno([(.03, alto), (0, alto * 1.14)], m, n=4)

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
    J, zt, ht = (2.45, zp + .85, 1.8) if central else (1.95, zp + .75, 1.45); zg = zt + .55; y0 = -.85; d = gab - zg; D = dentado([(J, zg), (J * .8, zg + d * .4), (J * .52, zg + d * .7), (.4, zg + d * .92)]) + [(.4, gab)]; tim = vano('ojival', 0, zt, w, ht, 14, .74); arc = lambda q: vano('ojival', 0, zt, w + 2 * q, ht + q, 14, .74)
    c = [(w / 2, 0), (J, 0), (J, zg - .02)] + D + [(-x, z) for x, z in D[::-1]] + [(-J, zg - .02), (-J, 0), (-w / 2, 0), (-w / 2, zp - .38), (-w / 2 + .26, zp - .12), (-w / 2 + .26, zp), (w / 2 - .26, zp), (w / 2 - .26, zp - .12), (w / 2, zp - .38)]; h.losa(c, y0, -.02, 'portal_e', atras=False, huecos=[tim])
    for q, s, e, m in ((.02, .1, .17, 'mold_r'), (.24, .16, .2, 'rojiza'), (.5, .07, .12, 'mold_r')): p = arc(q); h.moldura([(x, y0, z) for x, z in p[1:] + p[:1]], (0, -1, 0), [(0, 0), (0, s), (e * .5, s + .03), (e, s), (e, 0)], m)
    h.caja(-w / 2 - .5, y0 - .09, zp + .02, w / 2 + .5, y0 + .1, zt - .05, 'rosa_l', base='rosa_l'); h.caja(-w / 2 - .58, y0 - .16, zt - .12, w / 2 + .58, y0 + .1, zt + .03, 'mold_r', base='mold_r')   # dintel
    with h.fino(2.2):   # el relieve blanco del tímpano
        h.plano([(x, y0 + .34, z) for x, z in arc(.03)], 'marmol_e'); A = ((0, .86, 1), (-.52, .56, 0), (.52, .56, 0), (-.27, .66, 0), (.27, .66, 0)) if central else ((0, .74, 1), (-.42, .5, 0), (.42, .5, 0))
        for u, a, k in A: h.figura(u * w * .62, y0 + .26, zt + .03, ht * a, 'marmol_e', n=10, brazo=bool(k), tocado='aureola' if k and not central else None, pliegues=5)
        if central: h.caja(-.05, y0 + .2, zt + .2, .05, y0 + .32, zt + ht * .97, 'marmol_e'); h.caja(-.5, y0 + .2, zt + ht * .74, .5, y0 + .32, zt + ht * .81, 'marmol_e', base='marmol_e')
    h.plano([(-w / 2 - .05, .35, 0), (w / 2 + .05, .35, 0), (w / 2 + .05, .35, zp), (-w / 2 - .05, .35, zp)], 'negro')
    if central:
        with h.fino(1.6), h.en(0, .3): h.porton(w - .04, zp - .06, 'puerta_e', filas=2); [h.moldura([(x, -.12, z) for x, z in (lambda p: p[1:] + p[:1])(vano('ojival', s * w / 4, zp * .52, w * .36, zp * .36, 10))], (0, -1, 0), [(0, 0), (0, .05), (.07, .05), (.07, 0)], 'puerta_e') for s in (-1, 1)]; [h.plano([(x, -.125, z) for x, z in vano('ojival', s * w / 4, zp * .54, w * .3, zp * .32, 10)], 'vitral_e') for s in (-1, 1)]
    h.disco(0, y0 - .05, zg + d * .54, .4 if central else .001, 'marmol_e', 18) if central else None; h.moldura([(.42 * cos(2 * pi * i / 18), y0, zg + d * .54 + .42 * sin(2 * pi * i / 18)) for i in range(18)], (0, -1, 0), [(0, 0), (0, .1), (.13, .1), (.13, 0)], 'mold_r', cerrada=True) if central else None
    h.repite(lambda: gancho(h, .13, 'rojiza'), [(s * x, y0 + .1, z + .08) for x, z in D[2::4] for s in (-1, 1)]); flor(h, 0, y0 + .4, gab - .1, .3, 'rojiza')
    for s in (-1, 1):   # pilares con su nicho, y santos en la portada central
        a, z1 = (.44, 9.3) if central else (.25, 8.5); x = s * (J + a + (.02 if central else .1)); h.caja(x - a, -.95, 0, x + a, .1, z1, 'portal_e'); h.barrido(rect(x - a, -.95, x + a, .1), [(0, -.1), (.09, 0), (.09, .12), (0, .2)], 'rojiza', z=z1 - .1)
        if central: h.caja(x - .4, -1.45, 6.25, x + .4, -.9, 6.55, 'rojiza', base='rojiza'); h.figura(x, -1.22, 6.6, 1.7, 'marmol_e', n=16, tocado='velo' if s < 0 else None); h.losa([(x - .42, 8.5), (x + .42, 8.5), (x + .42, 8.72), (x, 9.2), (x - .42, 8.72)], -1.45, -.9, 'rojiza', atras=False)
        else: h.figura(x, -1.02, 7.05, .72, 'marmol_e', n=8, brazo=False)
        for q in ((-.2, .2) if central else (0,)):
            with h.en(x + q, -.6, z1): pinaculo(h, .34 if central else .42, .55, 1.6 if central else 1.9, 'rojiza', .05, 4, 5)
def pin(h, z, w, alto, mat):
    with h.en(0, 0, z): pinaculo(h, w, alto * .42, alto, mat, .05, 4, 5)

def roseton(h, z):
    """Pánel blanco de 5.4 m con el rosetón de doce pétalos."""
    q = 2.7; c = z + q; h.losa(rect(-q, z, q, z + 2 * q), -.2, 0, 'marmol_e', atras=False, huecos=[circulo(0, c, 1.98, 36)])
    h.moldura([(x, -.2, y) for x, y in ((-q, z), (q, z), (q, z + 2 * q), (-q, z + 2 * q))], (0, -1, 0), [(-.26, 0), (-.26, .05), (-.14, .1), (0, .1), (.05, -.2)], 'marmol_e', cerrada=True)
    for r, e, s in ((2.0, .12, .12), (2.36, .07, .08)): h.moldura([(r * cos(2 * pi * i / 40), -.2, c + r * sin(2 * pi * i / 40)) for i in range(40)], (0, -1, 0), [(0, 0), (0, s), (e, s), (e, 0)], 'marmol_e', cerrada=True)
    P = [circulo(0, c, .27, 12)]; k = 1.19
    for i in range(12):
        a = 2 * pi * i / 12; g = lambda r, t: (k * r * cos(a + t), c + k * r * sin(a + t)); P.append([g(.38, -.12), g(1.08, -.218), g(1.26, -.205), g(1.4, -.13), g(1.46, 0), g(1.4, .13), g(1.26, .205), g(1.08, .218), g(.38, .12)]); b = a + pi / 12; P.append([(k * 1.57 * cos(b + e), c + k * 1.57 * sin(b + e)) for e in (-.09, .09)] + [(k * 1.4 * cos(b), c + k * 1.4 * sin(b))])
    h.losa(circulo(0, c, 2.0, 36), -.15, -.03, 'marmol_e', atras=False, huecos=P, fondo='vitral_e'); h.repite(lambda: h.disco(0, 0, 0, .05, 'hueco_e', 6), [(2.24 * cos(2 * pi * i / 40), -.205, c + 2.24 * sin(2 * pi * i / 40)) for i in range(40)])
    for sx in (-1, 1):
        for sz in (-1, 1): h.bulto(sx * 2.22, -.2, c + sz * 2.22, .15, .08, .2, 'marmol_e', 7, 4); h.bulto(sx * 2.02, -.2, c + sz * 2.38, .15, .06, .07, 'marmol_e', 6, 4); h.bulto(sx * 2.38, -.2, c + sz * 2.02, .07, .06, .15, 'marmol_e', 6, 4)

def fachada(h):
    # calle central
    w = 7.52; Z = 22.6; AP = 29.3; h.muro((-w / 2, 0), (w / 2, 0), 11.1, Z, 'rosa_e', contorno=[(0, 11.1), (w, 11.1), (w, Z), (w / 2, AP), (0, Z)]); h.muro((-w / 2, 0), (w / 2, 0), -2, 11.1, 'sillar_b', [dict(tipo='rect', u=w / 2, z=-1.9, w=3., h=8.6, prof=.5)])
    portada(h, 2.5, 4.7, 11.0, True); b = lambda z, p: h.barrido([(-w / 2, 0), (w / 2, 0)], [(0, -.25), (p, -.1), (p, .1), (0, .22)], 'mold_r', cerrado=False, z=z, tapas=False); b(11.1, .2); b(14.0, .14); b(19.75, .16); b(22.5, .18)
    xs, an = [-3.05, -2.2, -1.35, 0, 1.35, 2.2, 3.05], [.85, .85, .85, 1.55, .85, .85, .85]; arqueria(h, xs, an, 11.35, 1.75, -.22, 0, 'mold_r'); arqueria(h, xs, an, 20., 1.7, -.22, 0, 'mold_r'); roseton(h, 14.15)
    for s in (-1, 1):   # lancetas ciegas a los lados del rosetón
        for z in (14.4, 17.1):
            with h.en(s * 3.22, 0, z): nicho(h, .78, 2.3, 'mold_r', -.18)
    with h.fino(3.5): t = [(-1.55, 23.35), (1.55, 23.35), (0, 26.3)]; h.plano([(x, -.03, z) for x, z in t], 'mosaico3', org=(-1.7, 23.3)); h.moldura([(x, -.02, z) for x, z in t], (0, -1, 0), [(0, 0), (0, .14), (.12, .2), (.28, .2), (.34, .08), (.62, .06), (.62, 0)], 'mold_r', cerrada=True)
    hastial(h, w, Z, AP - Z, 0, .7, 'mold_r', .19, .4, .34, 0, True); h.plano([(w / 2, .7, Z), (-w / 2, .7, Z), (0, .7, AP)], 'muro_e'); h.torno([(.3, 0), (.3, .5), (.16, .7), (.34, .95), (.12, 1.2)], 'mold_r', 0, .2, AP + .5, n=8); cruz_(h, 0, .2, AP + 1.6, 1.75)
    # dentículos bajo la albardilla
    for s in (-1, 1):
        l = hypot(w / 2, AP - Z); k = 26; h.repite(lambda: h.caja(-.07, -.16, -.09, .07, 0, .09, 'mold_r', base='mold_r'), [(s * (w / 2 - .5) * (1 - (i + .5) / k), 0, Z + .18 + (AP - Z - 1.05) * (i + .5) / k) for i in range(k)])
    # calles laterales
    for s in (-1, 1):
        with h.en(s * 8.72, 0):
            w = 5.6; Z, AP = 18.0, 22.6; h.muro((-w / 2, .1), (w / 2, .1), 11.1, Z, 'rosa_e', contorno=[(0, 11.1), (w, 11.1), (w, Z), (w / 2, AP), (0, Z)]); h.muro((-w / 2, .1), (w / 2, .1), -2, 11.1, 'sillar_b', [dict(tipo='rect', u=w / 2, z=-1.9, w=2.6, h=8., prof=.5)])
            with h.en(0, .1):
                portada(h, 2.1, 4.3, 9.6, False); b = lambda z, p: h.barrido([(-w / 2, 0), (w / 2, 0)], [(0, -.25), (p, -.1), (p, .1), (0, .22)], 'mold_r', cerrado=False, z=z, tapas=False); b(11.1, .2); b(14.0, .16); arqueria(h, [-2.05, -1.05, 0, 1.05, 2.05], [.95, .98, .98, .98, .95], 11.35, 1.75, -.22, 0, 'mold_r', (1, 2, 3))
                with h.fino(3.5): m = [(-1.5, 14.85), (1.5, 14.85), (1.5, 17.2), (0, 19.75), (-1.5, 17.2)]; h.plano([(x, -.03, z) for x, z in m], 'mosaico1' if s < 0 else 'mosaico2', org=(-1.6, 14.9)); h.moldura([(x, -.02, z) for x, z in m], (0, -1, 0), [(0, 0), (0, .12), (.1, .18), (.26, .18), (.34, .06), (.6, .05), (.6, 0)], 'mold_r', cerrada=True); h.repite(lambda: h.caja(-.05, -.1, -.05, .05, 0, .05, 'mold_r', base='mold_r'), [(x, 0, z) for a, c in zip(m, m[1:] + m[:1]) for x, z in [(a[0] * 1.29 * (1 - t) + c[0] * 1.29 * t, 17 + (a[1] - 17) * 1.16 * (1 - t) + (c[1] - 17) * 1.16 * t) for t in np.linspace(.03, .97, 14)]])
                hastial(h, w, Z, AP - Z, 0, .6, 'mold_r', .19, .4, .32, .4, True); h.plano([(w / 2, .6, 17.2), (-w / 2, .6, 17.2), (-w / 2, .6, Z), (0, .6, AP), (w / 2, .6, Z)], 'muro_e')
    # contrafuertes
    for s in (-1, 1):
        q = pilar(h, s * 4.82, .35, 1.0, 25.4, (5.1, 11.1, 14.0, 19.75)); gabletes(h, s * 4.82, .35, 25.55, q, 1.35, 'rem_e'); aguja(h, s * 4.82, .35, 25.5, .82, 5.5, 'rem_e', 8, 8, .11)
        for z, al in ((11.4, 2.3), (16.6, 2.3), (21.4, 2.7)):
            with h.en(s * 4.82, .35 - q - .02, z): nicho(h, .66, al, 'mold_e', -.14, .05)
        x = 13.05; q = pilar(h, s * x + (.45 if s < 0 else 0), .95, 1.42, 20.4, (5.1, 11.1, 14.0)); x = s * x + (.45 if s < 0 else 0); gabletes(h, x, .95, 20.55, q, 1.65, 'rem_e'); aguja(h, x, .95, 20.6, .8, 5., 'rem_e', 8, 7, .11); h.tapa(regular(x, .95, q), 20.6, 'rem_e')
        with h.en(x, .95 - q - .02, 11.4): nicho(h, .8, 2.3, 'mold_e', -.14, .05)
        for a in (45, 135, 225, 315):
            with h.en(x + 1.15 * cos(radians(a)), .95 + 1.15 * sin(radians(a)), 20.5): pinaculo(h, .42, 1.1, 3.7, 'rem_e', .05, 4, 5)

# ---- la torre del reloj ----
def contorno(a, b, c, f):
    """Planta de la torre: pilares en las esquinas de medio lado a a b y paños a f del centro, con chaflán c."""
    e = [(b, -f), (b, -a), (a - c, -a), (a, -a + c), (a, -b), (f, -b)]; o = []
    for i in range(4): t = pi / 2 * i; o += [(x * cos(t) - y * sin(t), x * sin(t) + y * cos(t)) for x, y in e]
    return o
def torre(h):
    A, B, C, F = 4.02, 1.95, .42, 3.6; con = contorno(A, B, C, F); m = len(con)
    for z0, z1, mat in ((1.3, 11.1, 'sillar_b'), (11.1, 35., 'sillar_e')):
        for i in range(4): h.barrido(con[6 * i:6 * i + 6], [(0, z0), (0, z1)], mat, cerrado=False, tapas=False)
    h.barrido(con, [(.34, -2), (.34, .95), (.1, 1.3), (0, 1.35)], 'rojiza')
    for z, mat in ((5.1, 'mold_r'), (11.1, 'mold_r'), (17.2, 'mold_e'), (25.5, 'mold_e'), (35., 'mold_e'), (35.7, 'mold_e')): h.barrido(con, [(0, -.28), (.16, -.12), (.16, .05), (0, .24)], mat, z=z)
    h.tapa(con, 35.2, 'rem_e')
    for g in range(4):
        with h.en(0, 0, 0, 90 * g):
            w = 2 * B; sur, oeste = g == 0, g == 3; v = [dict(tipo='ojival', u=w / 2, z=1.6, w=.95, h=2.3, prof=.5, fondo='vitral_e', n=8, marco=(.22, .1, 'mold_r'))] if sur else []; v += [dict(tipo='ojival', u=w / 2, z=6.8, w=.8, h=2.5, prof=.5, fondo='negro', n=8, marco=(.2, .12, 'mold_r'))]
            h.muro((-B, -F), (B, -F), -2, 11.1, 'sillar_b', v); h.muro((-B, -F), (B, -F), 11.1, 25.5, 'sillar_e', [dict(tipo='ojival', u=w / 2, z=18., w=1.65, h=3.9, prof=.6, n=12)]); h.muro((-B, -F), (B, -F), 25.5, 35., 'sillar_e', [dict(tipo='ojival', u=w / 2, z=26.5, w=2.35, h=5.5, prof=.6, n=14)])
            with h.en(0, -F):
                with h.en(0, 0, 18.): traceria(h, 1.65, 3.9, 2, 'mold_e', .22, .42, 'hueco_e'); marco_ventana(h, 1.65, 3.9, 1.6)
                with h.en(0, 0, 26.5):   # el campanario: ventana abierta de tres luces
                    traceria(h, 2.35, 5.5, 3, 'mold_e', .25, .5); c = vano('ojival', 0, 0, 2.9, 6.05, 16)[1:] + [(-1.45, 0)]; h.moldura([(x, 0, z) for x, z in c], (0, -1, 0), [(0, 0), (0, .16), (.12, .22), (.3, .22), (.36, 0)], 'mold_e'); h.repite(lambda: gancho(h, .13, 'mold_e'), [(x * 1.27, -.16, z + (.18 if abs(x) < .1 else .05)) for x, z in vano('ojival', 0, 0, 2.9, 6.1, 18)[3:-1]]); flor(h, 0, -.15, 6.35, .26, 'mold_e'); [h.torno([(.17, 0), (.17, .2), (.1, .3), (.1, 2.9), (.18, 3.1), (.18, 3.25)], 'mold_e', s * 1.3, -.08, n=6) for s in (-1, 1)]
                    h.losa([(-1.62, -1.02), (1.62, -1.02), (1.62, -.05), (-1.62, -.05)], -.22, 0, 'mold_e', atras=False, huecos=[circulo(-1.2 + .6 * i, -.53, .21, 8) for i in range(5)], fondo='hueco_e'); h.plano([(-1.2, 1.6, 0), (1.2, 1.6, 0), (1.2, 1.6, 5.6), (-1.2, 1.6, 5.6)], 'negro')
                # el reloj y su gablete
                h.muro((-B, 0), (B, 0), 35.2, 40.4, 'sillar_e', contorno=[(0, 35.2), (w, 35.2), (w, 39.2), (w / 2, 43.6), (0, 39.2)]); hastial(h, w - .2, 39.2, 4.2, 0, .8, 'mold_e', .24, .46, .34, .46); p = [(-1.25, 36.7), (1.25, 36.7), (1.25, 38.65), (0, 40.6), (-1.25, 38.65)]; h.plano([(w / 2, .8, 39.2), (-w / 2, .8, 39.2), (0, .8, 43.6)], 'sillar_e')
                with h.fino(4.5): h.plano([(x, -.05, z) for x, z in p], 'reloj_e', org=(-1.3, 36.7))
                h.moldura([(x, -.02, z) for x, z in p], (0, -1, 0), [(0, 0), (0, .2), (.12, .26), (.3, .2), (.42, .08), (.55, 0)], 'mold_e', cerrada=True)
                if sur:   # balcón
                    arqueria(h, [-1.3, 0, 1.3], [1.3] * 3, 11.7, 2., -.5, 0, 'mold_e', ganchos=False, claro='sillar_e'); h.barrido(rect(-2.05, -1.25, 2.05, .1)[0:1] + [(2.05, -1.25)], [(0, 0)], 'mold_e', cerrado=False) if False else None
                    for i, (e, z) in enumerate(((.55, 14.1), (.85, 14.4), (1.2, 14.7))): h.caja(-2.1 - .1 * i, -e, z, 2.1 + .1 * i, .1, z + .3, 'mold_e', base='mold_e')
                    h.caja(-2.3, -1.2, 15., 2.3, -1.05, 15.75, 'mold_r', base='mold_r'); [h.caja(s * 2.3 - .15 * (s > 0), -1.2, 15., s * 2.3 + .15 * (s < 0), .1, 15.75, 'mold_r') for s in (-1, 1)]
                else: arqueria(h, [-1.3, 0, 1.3], [1.3] * 3, 11.7, 2.2, -.22, 0, 'mold_e', claro='sillar_e')
    # torrecillas de las esquinas y la aguja
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 3.0, sy * 3.0; a = 1.02; c = cos(pi / 8); h.torno([(a / c, 35.2), (a / c, 38.), (a / c + .1, 38.1), (a / c + .1, 38.25), (a / c, 38.35), (a / c, 40.6)], 'sillar_e', x, y, n=8, suave=False, g=22.5); gabletes(h, x, y, 40.4, a, 1.35, 'rem_e'); aguja(h, x, y, 40.5, .6, 6.3, 'rem_e', 8, 8, .13)
            with h.en(sx * 2.0, sy * 3.55, 40.): pinaculo(h, .5, 1.2, 4.6, 'rem_e', .06, 4, 6)
            with h.en(sx * 3.55, sy * 2.0, 40.): pinaculo(h, .5, 1.2, 4.6, 'rem_e', .06, 4, 6)
    a, z0, z1 = 2.75, 38.8, 53.2; c = cos(pi / 8); h.torno([(a / c, z0), (.36, z1)], 'sillar_e', 0, 0, n=8, suave=False, g=22.5); P = []
    for i in range(8):
        t = radians(22.5 + 45 * i); h.tubo([(a / c * cos(t), a / c * sin(t), z0), (.38 * cos(t), .38 * sin(t), z1)], [.2, .11], 'mold_e', 5, False); P += [((a / c + (.36 - a / c) * s + .14) * cos(t), (a / c + (.36 - a / c) * s + .14) * sin(t), z0 + (z1 - z0) * s) for s in np.linspace(.12, .97, 15)]
    h.repite(lambda: gancho(h, .24, 'mold_e'), P); h.torno([(.36, 0), (.42, .15), (.3, .3), (.72, .62), (.62, .85), (.34, .95), (.3, 1.2), (.16, 1.35)], 'rem_e', 0, 0, z1 - .2, n=8); h.repite(lambda: h.bulto(0, 0, 0, .2, .2, .17, 'rem_e', 6, 4), [(.62 * cos(pi / 4 * i), .62 * sin(pi / 4 * i), z1 + .48) for i in range(8)]); cruz_(h, 0, 0, z1 + 1.1, 2.7)
def marco_ventana(h, w, H, gab, mat='mold_e'):
    """Columnillas, arco y gablete con ganchos alrededor de una ventana."""
    c = vano('ojival', 0, 0, w + .1, H + .08, 12); h.moldura([(x, 0, z) for x, z in c[1:] + c[:1]], (0, -1, 0), [(0, 0), (0, .14), (.2, .14), (.24, 0)], mat); W = w + 1.1; z0 = H - w * .75; q = [p for p in vano('ojival', 0, 0, w + .5, H + .35, 12) if p[1] > z0 + .02]; h.losa([(-W / 2, z0), (-(w + .5) / 2, z0)] + q[::-1] + [((w + .5) / 2, z0), (W / 2, z0), (0, H + gab)], -.24, 0, mat, atras=False); hastial(h, W, z0, H + gab - z0, -.24, .24, mat, .1, .42, .14, .22)
    for s in (-1, 1): h.caja(s * (W / 2 - .12) - .1, -.26, z0 - .5, s * (W / 2 - .12) + .1, 0, z0, mat, base=mat); h.torno([(.1, 0), (.1, z0 - .5)], mat, s * (w / 2 + .3), -.06, n=6)

# ---- la nave, el ábside y la aguja calada ----
def antepecho(h, camino, z, mat='mold_e', alto=.95, cerrado=False, e=.22):
    """Pretil calado con tréboles."""
    n = len(camino)
    for i in range(n if cerrado else n - 1):
        a, b = camino[i], camino[(i + 1) % n]
        if hypot(a[0] - b[0], a[1] - b[1]) < .9: continue
        with h.frente(a, b, z) as L: k = max(1, int(L / 1.02)); q = alto / .95; h.losa(rect(-L / 2, 0, L / 2, alto), -e / 2, e / 2, mat, huecos=[circulo((j + .5 - k / 2) * L / k + u * q, alto * .5 + v * q, .175 * q, 7) for j in range(k) for u, v in ((-.2, -.13), (.2, -.13), (0, .2))])
def placa(h, c, y0, y1, mat, **k):
    """Losa con el contorno (x, z) en cualquier sentido."""
    h.losa(c if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) > 0 else c[::-1], y0, y1, mat, **k)
def arbotante(h, s, y, x0, z0, x1, z1):
    """Puntal recto del muro alto (x1, z1) al estribo (x0, z0), con lomo rojo, y la riostra que baja de su mitad al pie del muro."""
    xm, zm = x1 + (x0 - x1) * .52, z1 + (z0 - z1) * .52
    with h.en(0, y): placa(h, [(s * x1, z1 - .5), (s * x0, z0 - .5), (s * x0, z0), (s * x1, z1)], -.2, .2, 'rem_e'); placa(h, [(s * x1, z1), (s * x0, z0), (s * x0, z0 + .13), (s * x1, z1 + .13)], -.27, .27, 'techo_r'); placa(h, [(s * x1, 17.7), (s * (x1 + .4), 17.7), (s * xm, zm - .5), (s * (xm - .4), zm - .24)], -.11, .11, 'rem_e'); placa(h, [(s * x1, z1 - 1.3), (s * (x1 + .75), z1 - 1.), (s * (x1 + .75), z1 - .35), (s * x1, z1 + .35)], -.36, .36, 'mold_e')
def boveda(h, x0, y0, x1, y1, z, alto, ribs=8, mat='techo_r'):
    """Un tramo del techo: el lomo de la bóveda pintado de rojo, con nervios que salen de la clave."""
    cx, cy, mx, my = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; B = [(cx + a * mx, cy + b * my, z + (alto * .3 if b == 0 else 0)) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]; c = (cx, cy, z + alto)
    for i, p in enumerate(B): h.plano([c, p, B[(i + 1) % 8]], mat)
    for i, p in enumerate(B):
        if ribs > 4 or i % 2 == 0: h.tubo([(cx, cy, c[2] + .06)] + [tuple(c[k] + (p[k] - c[k]) * .46 + (.04 if k == 2 else 0) for k in range(3))], [.2, .07], mat, 4, False)
    h.torno([(.42, 0), (.34, .2), (.14, .4), (0, .42)], mat, cx, cy, c[2] - .02, n=8, suave=False)
def rosa_alta(h, w, H, mat, y0, y1, vid):
    """Ventana alta: un arco casi del ancho del tramo, lleno de una red de círculos alrededor de una rosa."""
    b = .1 * w; zs = H - .866 * w; cz = zs + .2 * w; R = .335 * w; L = [circulo(0, cz, .085 * w, 10)]; k = 8
    for j in range(k): t = 2 * pi * (j + .5) / k; L.append(circulo(.215 * w * cos(t), cz + .215 * w * sin(t), .067 * w, 9))
    def libre(x, z, r): return z - r > .05 * w and hypot(abs(x) + w / 2, max(0, z - zs)) + r < w - .045 * w and all(hypot(x - sum(p[0] for p in q) / len(q), z - sum(p[1] for p in q) / len(q)) > r + hypot(q[0][0] - sum(p[0] for p in q) / len(q), q[0][1] - sum(p[1] for p in q) / len(q)) + .017 * w for q in L)
    for r in (.075 * w, .05 * w, .033 * w):
        for z in np.arange(.05 * w + r, H, .03 * w):
            for x in np.arange(0, w / 2, .03 * w):
                x = 0. if x < .01 else x
                if libre(x, z, r) and (x == 0 or x > r + .009 * w): L.append(circulo(x, z, r, 7)); (L.append(circulo(-x, z, r, 7)) if x else None)
    h.losa(vano('ojival', 0, 0, w, H, 16), y0, y1, mat, atras=False, huecos=L, fondo=vid); h.moldura([(R * cos(2 * pi * i / 24), y0, cz + R * sin(2 * pi * i / 24)) for i in range(24)], (0, -1, 0), [(-.03, 0), (-.03, .07), (.05, .07), (.05, 0)], mat, cerrada=True)
NY, LY, YN = 5, 7.1, 1.9   # cinco tramos, medidos en la foto aérea del norte: la linterna queda sobre el quinto
CY, AY, AB = 33.5, 40.3, 5.7   # centro de la linterna y del ábside, y la apotema de éste
YF = YN + NY * LY
def nave(h):
    XN, XA, y0, yf = 5.35, 12.6, 1.2, YF; ZN, ZA = 25.4, 17.6; tr = [YN + LY * (i + .5) for i in range(NY)]; ej = [YN + LY * i for i in range(NY + 1)]; VW, VH, VZ = 4.3, 5.3, 18.9
    for s in (-1, 1):
        a, b = ((XN, y0), (XN, yf)) if s > 0 else ((-XN, yf), (-XN, y0)); us = [t - y0 if s > 0 else yf - t for t in tr]; h.muro(a, b, 16.8, ZN, 'muro_e', [dict(tipo='ojival', u=u, z=VZ, w=VW, h=VH, prof=.5, n=16, marco=(.34, .18, 'mold_e')) for u in us]); h.barrido([a, b], [(0, -.2), (.22, 0), (.22, .22), (0, .3)], 'mold_e', cerrado=False, z=ZN - .2, tapas=False); antepecho(h, [a, b], ZN + .1); h.muro((b[0] - s * .4, b[1]), (a[0] - s * .4, a[1]), 24., ZN + .1, 'muro_e'); h.tapa(rect(min(s * XN, s * (XN - .4)), y0, max(s * XN, s * (XN - .4)), yf), ZN + .09, 'mold_e')
        for t in tr:
            with h.en(s * XN, t, VZ, 90 * s): rosa_alta(h, VW, VH, 'mold_e', .18, .34, 'vitral_e')
        h.repite(lambda: pinaculo(h, .5, 1.4, 3.6, 'rem_e', .06, 4, 6), [(s * XN, y, ZN + .1) for y in ej[1:4]])
        for y in ej[1:4]:   # los contrafuertes rojos detrás del pretil
            with h.en(0, y): placa(h, [(s * (XN - .1), 24.2), (s * (XN - 1.7), 24.2), (s * (XN - 1.7), 24.7), (s * (XN - .1), 26.)], -.2, .2, 'techo_r')
        # nave lateral
        a, b = ((XA, y0 + 1.), (XA, yf)) if s > 0 else ((-XA, yf), (-XA, y0 + 1.)); us = [t - y0 - 1. if s > 0 else yf - t for t in tr]; h.muro(a, b, -2, ZA, 'sillar_e', [dict(tipo='ojival', u=u, z=6.6, w=2.4, h=7.8, prof=.5, n=12, marco=(.3, .16, 'mold_e')) for u in us]); h.barrido([a, b], [(.3, -2), (.3, 1.1), (0, 1.5)], 'rojiza', cerrado=False, tapas=False); h.barrido([a, b], [(0, -.2), (.22, 0), (.22, .22), (0, .3)], 'mold_e', cerrado=False, z=ZA - .3, tapas=False); antepecho(h, [a, b], ZA)
        for t in tr:
            with h.en(s * XA, t, 6.6, 90 * s): traceria(h, 2.4, 7.8, 2, 'mold_e', .2, .36, 'vitral_e')
        for y in ej[1:]:   # estribos con pináculo y puntal
            x0, x1 = sorted((s * XA, s * 14.45)); c = rect(x0, y - .62, x1, y + .62); h.prisma(c, -2, 12.6, 'sillar_e', tapa=False); h.barrido(c, [(.25, -2), (.25, 1.1), (0, 1.5)], 'rojiza'); xm = 13.9; h.plano([(s * 14.45, y - .62 * s, 12.6), (s * 14.45, y + .62 * s, 12.6), (s * xm, y + .62 * s, 13.5), (s * xm, y - .62 * s, 13.5)], 'mold_e'); [h.plano([(s * xm, y + e * .62, 12.6), (s * 14.45, y + e * .62, 12.6), (s * xm, y + e * .62, 13.5)][::-s * e], 'sillar_e') for e in (-1, 1)]; x0, x1 = sorted((s * (XA - .4), s * xm)); h.prisma(rect(x0, y - .55, x1, y + .55), 12.6, 18.6, 'sillar_e', 'rem_e'); arbotante(h, s, y, XA - .3, 18.7, XN, 23.4)
        h.repite(lambda: pinaculo(h, .8, 1.7, 5.2, 'rem_e', .08, 4, 6), [(s * 13.2, y, 18.6) for y in ej[1:]]); x0, x1 = sorted((s * XN, s * XA)); h.tapa(rect(x0, y0 - .4, x1, YN), ZA - .1, 'techo_r')
        for t in tr: boveda(h, x0, t - LY / 2, x1, t + LY / 2, ZA - .1, .75, 4)
    h.tapa(rect(-XN, .7, XN, YN), 24.3, 'techo_n')
    for t in tr[:3]: boveda(h, -XN, t - LY / 2, XN, t + LY / 2, 24.3, 1.1, 8, 'techo_n')
    h.tapa(rect(-XN, ej[3], XN, CY - 5.4), 24.3, 'techo_n')

def fuera(g, r, y=0.): return (r * sin(radians(g)) + y * cos(radians(g)), AY + r * cos(radians(g)) - y * sin(radians(g)))   # g: grados desde el norte, r desde el centro del ábside
def abside(h):
    Z = 25.4; c = regular(0, AY, AB); L = 2 * AB * tan(pi / 8)
    for i in (0, 1, 2):   # los tres paños del norte
        p, q = c[i], c[i + 1]; h.muro(p, q, -2, Z, 'sillar_e', [dict(tipo='ojival', u=L / 2, z=8.1, w=2.1, h=14.2, prof=.7, n=14, fondo='vitral_e', marco=(.5, .2, 'mold_e'))])
    for s in (-1, 1):   # los costados, encima de las capillas
        p, q = ((AB, YF), c[0]) if s > 0 else (c[3], (-AB, YF)); u = AY - YF if s > 0 else c[3][1] - AY; h.muro(p, q, 16.8, Z, 'sillar_e', [dict(tipo='ojival', u=u, z=18.7, w=1.5, h=4.4, prof=.5, n=10, fondo='vitral_e', marco=(.28, .16, 'mold_e'))])
    camino = [(AB, YF), *c[:4], (-AB, YF)]; h.barrido(camino, [(0, -.25), (.28, 0), (.28, .25), (0, .35)], 'mold_e', cerrado=False, z=Z - .3); antepecho(h, camino, Z + .05); m = (0, 39.4, 26.1)
    for p, q in zip(camino, camino[1:]): h.plano([m, (*p, 25.1), (*q, 25.1)], 'techo_r'); h.tubo([(m[0], m[1], m[2] + .05), (q[0] * .9, m[1] + (q[1] - m[1]) * .9, 25.25)], [.18, .1], 'techo_r', 4, False)
    for g in (-67.5, 67.5):   # contrafuertes de las esquinas de los costados
        with h.en(*fuera(g, AB / cos(pi / 8)), 0, 180 - g): h.prisma(rect(-.5, -.55, .5, .5), 17, 26.6, 'sillar_e', 'rem_e')
    h.repite(lambda: pinaculo(h, .66, 1.4, 4.2, 'rem_e', .07, 4, 6), [(*fuera(g, AB / cos(pi / 8)), 26.5) for g in (-67.5, 67.5)])
    for g in (-22.5, 22.5):   # los dos estribos exentos, con doble arbotante
        with h.en(0, AY, 0, 180 - g):
            h.prisma(rect(-.5, -AB / cos(pi / 8) - .35, .5, -AB), -2, 24.9, 'sillar_e', 'mold_e'); r = 7.9; E = [(10.9, -2., 19.8, .73), (9.5, 19.8, 25.6, .62), (9.15, 25.6, 30.2, .56)]
            for k, (q, z0, z1, w) in enumerate(E):
                c1 = rect(-w, -q, w, -r); h.prisma(c1, z0, z1, 'sillar_e', tapa=False); u, v = (E[k + 1][0], E[k + 1][3]) if k < 2 else (0, 0)
                if k < 2: h.plano([(-w, -q, z1), (w, -q, z1), (v, -u, z1 + 1.2), (-v, -u, z1 + 1.2)], 'mold_e'); h.tapa(rect(-w, -u - .02, w, -r), z1, 'mold_e'); h.barrido(c1, [(0, -.3), (.12, -.15), (.12, .02), (0, .1)], 'mold_e', z=z1 - .1); [h.plano([(sx * w, -q, z1), (sx * v, -u, z1), (sx * v, -u, z1 + 1.2)][::sx], 'sillar_e') for sx in (-1, 1)]
                else: h.tapa(c1, z1, 'rem_e'); h.barrido(c1, [(0, -.3), (.14, -.1), (.14, .1), (0, .25)], 'mold_e', z=z1 - .1)
            h.barrido(rect(-.73, -10.9, .73, -r), [(.25, -2), (.25, 1.1), (0, 1.5)], 'rojiza')
            with h.en(0, -8.5, 30.2): pinaculo(h, .98, 1.7, 5.4, 'rem_e', .1, 4, 7)
            for sx in (-1, 1):
                with h.en(sx * .42, -9.02, 30.2): pinaculo(h, .24, .7, 2., 'rem_e', .05, 4, 4)
            for z in (13.5, 20.4):
                with h.en(0, 0, 0, 90): f = [(-r - .05 + (r - 5.9) * t, z - .9 + 1.15 * sin(pi * t / 2)) for t in np.linspace(0, 1, 7)]; placa(h, f + [(-5.9, z + 1.5), (-r - .05, z + .35)], -.3, .3, 'muro_e'); placa(h, [(-5.9, z + 1.5), (-r - .05, z + .35), (-r - .05, z + .5), (-5.9, z + 1.65)], -.4, .4, 'mold_e')
    # la terraza baja al pie de los ventanales, con arcos y pretil de orilla roja
    T = [(7.2, 45.2), (3.7, 47.7), (-3.7, 47.7), (-7.2, 45.2)]; Zt = 7.
    for a, b in zip(T, T[1:]): L = hypot(b[0] - a[0], b[1] - a[1]); h.muro(a, b, -2, Zt, 'sillar_b', [dict(tipo='ojival', u=L / 2, z=.3, w=2.2 if L < 5 else 2.8, h=5.2, prof=.5, n=10, fondo='negro', marco=(.26, .12, 'mold_r'))])
    h.barrido(T, [(.2, -2), (.2, .9), (0, 1.2)], 'rojiza', cerrado=False, tapas=False); h.barrido(T, [(0, -.25), (.2, 0), (.2, .2), (0, .3)], 'mold_r', cerrado=False, z=Zt - .3, tapas=False); h.tapa([(7.2, 43)] + T + [(-7.2, 43)], Zt - .05, 'rem_e'); baranda(h, T, Zt)
def baranda(h, T, z, cerrado=False): antepecho(h, T, z, 'mold_r', .85, cerrado, .2); h.barrido(T, [(-.16, .85), (.16, .85), (.16, 1.0), (-.16, 1.0), (-.16, .85)], 'techo_r', cerrado, z=z)
def linterna(h):
    a, z0 = 5., 24.2; c = cos(pi / 8); w = a * tan(pi / 8); ZV, WV, HV, ZG, AG = 27.4, 2.95, 6.3, 34., 38.4
    # el cuadro del crucero: cuatro esquinas de sillar sobre los muros de la nave
    q = 5.3; h.prisma(rect(-q, CY - q, q, CY + q), z0, 26.7, 'muro_e', 'rem_e', huecos=()); h.barrido(rect(-q, CY - q, q, CY + q), [(0, -.2), (.14, -.05), (.14, .12), (0, .2)], 'mold_e', z=26.55)
    h.repite(lambda: pinaculo(h, .62, 1.6, 4.4, 'rem_e', .07, 4, 6), [(sx * (q - .1), CY + sy * (q - .1), 26.6) for sx in (-1, 1) for sy in (-1, 1)])
    for k in range(6): h.caja(-4.1, CY - q - .42 * (6 - k), 24.2, -2.7, CY - q - .42 * (5 - k), 24.75 + .32 * k, 'techo_r')
    for i in range(8):
        with h.en(0, CY, 0, 45 * i):
            h.muro((-w, -a), (w, -a), 26.6, 37.4, 'sillar_e', [dict(tipo='ojival', u=w, z=ZV, w=WV, h=HV, prof=.6, n=14)], contorno=[(0, 26.6), (2 * w, 26.6), (2 * w, ZG), (w, AG), (0, ZG)]); h.barrido([(-w, -a), (w, -a)], [(0, -.2), (.2, -.08), (.2, .04), (0, .22)], 'mold_e', cerrado=False, z=ZV - .15, tapas=False)
            with h.en(0, -a, ZV): traceria(h, WV, HV, 3, 'mold_e', .25, .42, 'vitral_e', fina=True); q = vano('ojival', 0, 0, WV + .1, HV + .1, 14); h.moldura([(x, 0, z) for x, z in q[1:] + q[:1]], (0, -1, 0), [(0, 0), (0, .16), (.14, .22), (.3, .2), (.36, 0)], 'mold_e')
            g = [(-1.15, ZV + HV + .75), (1.15, ZV + HV + .75), (0, AG - 1.35)]; h.losa(g, -a - .1, -a - .01, 'mold_e', atras=False, huecos=[circulo(u, ZV + HV + 1.1 + v, r, 8) for u, v, r in ((-.52, 0, .2), (0, -.02, .2), (.52, 0, .2), (-.24, .5, .19), (.24, .5, .19), (0, .98, .17))]); h.plano([(x, -a - .015, z) for x, z in g], 'hueco_e')
            hastial(h, 2 * w - .1, ZG, AG - ZG, -a, 1.1, 'mold_e', .13, .5, .28, .17); h.plano([(w, -a + 1.1, ZG), (-w, -a + 1.1, ZG), (0, -a + 1.1, AG)], 'sillar_e')
        t = radians(22.5 + 45 * i); r = a / c + .12
        with h.en(r * cos(t), CY + r * sin(t), 25.9, 22.5 + 45 * i + 90): h.prisma(rect(-.4, -.5, .4, .5), 0, 10.6, 'sillar_e', 'rem_e'); h.barrido(rect(-.4, -.5, .4, .5), [(0, -.15), (.12, 0), (.12, .16), (0, .28)], 'mold_e', z=6.4); gabletes(h, 0, -.02, 10.6, .42, .95, 'rem_e', 4)
    h.repite(lambda: aguja(h, 0, 0, 0, .36, 5.4, 'rem_e', 4, 7, .09), [((a / c + .12) * cos(radians(22.5 + 45 * i)), CY + (a / c + .12) * sin(radians(22.5 + 45 * i)), 36.6) for i in range(8)])
    # la aguja: ocho caras caladas
    a0, a1, zb, zt = 4.72, .34, 36.2, 61.; S = hypot(a0 - a1, zt - zb); no = ((zt - zb) / S, (a0 - a1) / S); wd = lambda s: (a0 + (a1 - a0) * s / S) * tan(pi / 8); filas = [2.1]
    while filas[-1] < S - 1.2: filas.append(filas[-1] + max(.62, 1.62 * wd(filas[-1]) * 1.12))
    filas = filas[:-1] + [S - .5] if S - filas[-2] < 1.3 else filas
    for i in range(8):
        with h.en(0, CY, 0, 45 * i):
            p = lambda u, s, d=0.: (u, -(a0 + (a1 - a0) * s / S) + no[0] * d, zb + (zt - zb) * s / S - no[1] * d * -1 * -1); hs = []
            for nf, (s0, s1) in enumerate(zip(filas, filas[1:])):
                cs = (s0 + s1) / 2; hh = (s1 - s0) / 2 - .09; ww = wd(s1) - .18; d = min(hh, ww)
                if d < .1: continue
                k = lambda r, t, cs=cs: (r * cos(t), cs + r * sin(t))
                if d < .34: hs.append([k(d * .85, 2 * pi * j / 6) for j in range(6)]); continue
                m = 12 if nf < 2 else (8, 4, 6)[nf % 3] if d > .5 else 6; hs.append([k(d * (.17 if m > 4 else .13), 2 * pi * j / 6) for j in range(6)])
                for j in range(m):   # rosas de doce pétalos abajo; más arriba se alternan ruedas, cuadrifolios y círculos
                    t = 2 * pi * (j + .5) / m; e = pi / m
                    if m == 6: hs.append([(d * .6 * cos(t) + d * .27 * cos(q), cs + d * .6 * sin(t) + d * .27 * sin(q)) for q in [2 * pi * i_ / 8 for i_ in range(8)]])
                    else: a_, b_ = (.3, .86) if m > 4 else (.22, .88); u = .74 if m > 4 else .5; hs.append([k(d * a_, t - e * .3), k(d * (b_ - .16), t - e * u), k(d * b_, t - e * u * .5), k(d * b_, t + e * u * .5), k(d * (b_ - .16), t + e * u), k(d * a_, t + e * .3)])
                if d > .62:
                    for sx in (-1, 1):
                        for sz in (-1, 1): q = [(sx * ww * .95, cs + sz * hh * .95), (sx * ww * .95, cs + sz * hh * .72), (sx * ww * .72, cs + sz * hh * .95)]; hs.append(q if sx * sz < 0 else q[::-1])
            g = [(-wd(0), 0), (wd(0), 0), (wd(S), S), (-wd(S), S)]; h.plano([p(*q) for q in g], 'calada', [[p(*q) for q in o] for o in hs]); e = .24
            with h.fino(.4):
                h.plano([p(*q, e) for q in g][::-1], 'calada', [[p(*q, e) for q in o] for o in hs])
                for o in hs: q = o + o[:1]; h._faja([p(*t) for t in q], [p(*t, e) for t in q], 'calada')
            for s in filas[:-1]: b = wd(s); h.tubo([p(-b, s, -.03), p(b, s, -.03)], .07, 'mold_e', 4, False)
        t = radians(22.5 + 45 * i); h.tubo([(a0 / c * cos(t), CY + a0 / c * sin(t), zb), (a1 / c * cos(t), CY + a1 / c * sin(t), zt)], [.3, .12], 'calada', 5, False)
    h.repite(lambda: gancho(h, .19, 'calada'), [((a0 + (a1 - a0) * s) / c * cos(t) + .16 * cos(t), CY + (a0 + (a1 - a0) * s) / c * sin(t) + .16 * sin(t), zb + (zt - zb) * s) for t in [radians(22.5 + 45 * i) for i in range(8)] for s in np.linspace(.05, .97, 25)])
    h.torno([(.4, 0), (.3, .3), (.62, .55), (.55, .75), (.26, .9), (.2, 1.4)], 'rem_e', 0, CY, zt - .1, n=8); cruz_(h, 0, CY, zt + 1.3, 3.1)
SACRISTIA = [(12.7, 31.), (17.7, 31.), (17.7, 47.2), (14.4, 52.3), (5.8, 52.3), (5.8, 45.6)]
def cabecera(h):
    """Lo que rodea al ábside: las capillas en que acaban las naves laterales y la sacristía baja, solo al oriente."""
    for s in (-1, 1):
        c = [(s * x, y) for x, y in ((12.6, YF), (13.5, 40.3), (10.7, 43.), (7., 44.2), (AB, 42.7))][::s]; Z = 17.6; esq = [(s * 14., 40.7, 48), (s * 10.95, 43.5, 28), (s * 7.05, 44.7, 10)]
        for a, b in zip(c, c[1:]): L = hypot(b[0] - a[0], b[1] - a[1]); h.muro(a, b, -2, Z, 'sillar_e', [dict(tipo='ojival', u=L / 2, z=6.9, w=1.35, h=4.4, prof=.5, fondo='vitral_e', n=10, marco=(.42, .14, 'mold_e'))] if L > 3.4 else [])
        h.barrido(c, [(0, -.2), (.22, 0), (.22, .22), (0, .3)], 'mold_e', cerrado=False, z=Z - .3, tapas=False); h.barrido(c, [(0, -.2), (.16, 0), (.16, .16), (0, .25)], 'mold_r', cerrado=False, z=6.1, tapas=False); h.barrido(c, [(.3, -2), (.3, 1.1), (0, 1.5)], 'rojiza', cerrado=False, tapas=False); antepecho(h, c, Z); h.tapa(([(s * AB, YF)] + c if s > 0 else c + [(s * AB, YF)]), Z - .1, 'techo_r'); h.bulto(s * 9.3, 40., Z - .15, 2.5, 2.3, 1.15, 'techo_r', 12, 6)
        for x, y, g in esq:
            with h.en(x, y, 0, 180 - s * g):
                c1 = rect(-.62, -.95, .62, .5); h.prisma(c1, -2, 18.1, 'sillar_e', 'rem_e'); h.barrido(c1, [(.22, -2), (.22, 1.1), (0, 1.5)], 'rojiza'); [h.barrido(c1, [(0, -.2), (.14, -.05), (.14, .1), (0, .2)], 'mold_e', z=z) for z in (16.9, 17.9)]
                for u in (-.26, .26): h.disco(u, -.96, 17.5, .17, 'hueco_e', 8)
        h.repite(lambda: pinaculo(h, .7, 1.4, 4.1, 'rem_e', .07, 4, 6), [(x, y, 18.1) for x, y, g in esq])
    c = SACRISTIA; Z = 3.7
    for a, b in zip(c, c[1:]):
        L = hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(L / 4.4)); h.muro(a, b, -2, Z, 'sillar_b', [dict(tipo='ojival', u=L * (j + .5) / k, z=.6, w=.8, h=1.75, prof=.35, fondo='ventana', n=8, marco=(.24, .1, 'mold_r')) for j in range(k)])
        with h.frente(a, b, 0, 0):   # pilastras delgadas con su pináculo
            for j in range(1, k + 1): h.caja(L * j / k - .16, -.2, -2, L * j / k + .16, .1, Z + 1.05, 'mold_r'); pin_ = L * j / k; h.torno([(.2, 0), (.2, .12), (.12, .2), (.12, .4), (.18, .45), (0, 1.2)], 'mold_r', pin_, -.05, Z + 1.05, n=4, suave=False, g=45)
    h.barrido(c, [(.2, -2), (.2, .1), (0, .3)], 'rojiza', cerrado=False, tapas=False); h.barrido(c, [(0, -.2), (.2, 0), (.2, .2), (0, .3)], 'mold_r', cerrado=False, z=Z - .15, tapas=False); h.tapa(c, Z + .05, 'techo_r'); baranda(h, c, Z + .1)

# ---- el claustro del poniente ----
CLAUSTRO = [(-48.5, 7.8), (-20.9, 7.8), (-20.9, 15.5), (-37.5, 15.5), (-37.5, 43.5), (-20.1, 43.5), (-20.1, 51.), (-48.5, 51.)]
def galeria(h, a, b, u0, u1, k):
    """Piso alto calado: un pretil de círculos y k arcos apuntados, entre u0 y u1 del paño a-b."""
    LL = u1 - u0
    with h.frente(a, b, 5., u0): h.losa(rect(0, 0, LL, .95), -.12, .1, 'mold_c', huecos=[circulo((j + .5) * LL / (k + 1), .48, .24, 8) for j in range(k + 1)], fondo='hueco_e'); w = LL / k; h.losa(rect(0, .95, LL, 4.35), -.05, .3, 'mold_e', atras=False, huecos=[vano('ojival', (j + .5) * w, 1.02, w - .2, 3.0, 8) for j in range(k)]); h.plano([(0, 1.6, .9), (LL, 1.6, .9), (LL, 1.6, 4.4), (0, 1.6, 4.4)], 'negro'); h.plano([(0, 0, .02), (LL, 0, .02), (LL, 1.6, .02), (0, 1.6, .02)], 'negro')
def claustro(h):
    P = CLAUSTRO; Z = 11.4; n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = hypot(b[0] - a[0], b[1] - a[1]); v = []
        if i in (0, 2):   # al sur y hacia el patio: arcos abajo y galería calada arriba
            u0, u1, us, k = (12.6, L - .2, (14.6, 19.4, 24.2), 16) if i == 0 else (.4, L - .4, (2.6, 6.6, 10.6, 14.4), 18); h.muro(a, b, -2, 5., 'sillar_c', [dict(tipo='ojival', u=u, z=.15, w=3.2, h=4.4, prof=.7, fondo='negro', n=12, marco=(.35, .12, 'mold_c')) for u in us]); h.muro(a, b, 9.3, Z, 'sillar_c'); galeria(h, a, b, u0, u1, k); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            for p, q in ((0, u0), (u1, L)): h.muro((a[0] + d[0] * p, a[1] + d[1] * p), (a[0] + d[0] * q, a[1] + d[1] * q), 5., 9.3, 'sillar_c')
            continue
        if i == n - 1: v = [dict(tipo='rebajado', u=L * (j + .5) / 11, z=1.6, w=1.35, h=7.4, prof=.45, fondo='hueco_e', n=6, marco=(.2, .08, 'mold_c')) for j in range(11)]
        if i == n - 2: v = [dict(tipo='rect', u=u, z=z, w=1.1, h=1.3, prof=.35, fondo='ventana') for u, z in ((4., 6.6), (9.5, 6.6), (15.5, 7.), (21., 6.6), (25.5, 2.4))]
        if i == 3: v = [dict(tipo='ojival', u=2.4 + 4.1 * j, z=.1, w=2.6, h=4.2, prof=.6, fondo='negro', n=10, marco=(.25, .1, 'mold_c')) for j in range(3)]
        h.muro(a, b, -2, Z, 'claro_e' if i == 3 else 'sillar_c', v)
    h.barrido(P, [(0, -.3), (.3, 0), (.3, .3), (0, .36), (-.35, .36), (-.35, -.35)], 'mold_c', z=Z); h.tapa(P, Z - .15, 'techo_s'); h.barrido(P, [(.2, -2), (.2, .9), (0, 1.2)], 'rojiza')
    # el cuerpo alto junto a la iglesia, con su rosetón al patio y el muro liso al norte
    a, b, c, d, ZH = -33.4, 30.3, -14.4, 39.3, 15.8; R = rect(a, b, c, d); A, B = R[0], R[1]; L = c - a; tramo = L / 3; v = [dict(tipo='circulo', u=tramo * 2.45, z=10.2, w=2.6, prof=.45, n=12, fondo='vitral_e', marco=(.3, .18, 'mold_e'))]
    for j in (0, 1): v += [dict(tipo='ojival', u=tramo * (j + .5), z=1.2, w=2., h=3.6, prof=.5, n=10, fondo='vitral_e', marco=(.28, .15, 'mold_e'))]
    h.muro(A, B, -2, ZH, 'sillar_e', v); h.muro(R[2], R[3], -2, ZH, 'claro_e'); h.muro(R[3], R[0], -2, ZH, 'sillar_e'); h.muro(R[1], R[2], -2, ZH, 'sillar_e')
    with h.frente(A, B, 0, tramo * 2.45):   # los rayos del rosetón
        for j in range(10): t = 2 * pi * j / 10; h.tubo([(.3 * cos(t), .25, 10.2 + .3 * sin(t)), (1.28 * cos(t), .25, 10.2 + 1.28 * sin(t))], .07, 'mold_e', 4, False)
    for j in range(3):
        with h.frente(A, B, 0, max(.5, tramo * j)): h.caja(-.5, -.75, -2, .5, .2, 15., 'sillar_e', 'mold_e')
        if j < 2:
            with h.frente(A, B, 7.4, tramo * (j + .5)): nicho(h, .8, 2.8, 'mold_e', -.2)
    h.barrido(R, [(0, -.3), (.35, 0), (.35, .3), (0, .36)], 'mold_e', z=ZH); h.tapa(R, ZH - .5, 'techo_s'); h.barrido(R, [(0, .3), (0, 1.0), (-.35, 1.0), (-.35, -.5)], 'sillar_e', z=ZH); h.repite(lambda: pinaculo(h, .5, .9, 2.4, 'rem_e', .05, 4, 5), [(max(a + .4, a + tramo * j), y, ZH + .9) for j in range(3) for y in (b + .1, d - .1)])
    h.caja(-20.9, 15.4, 0, -16.2, 19.4, 5.2, 'claro_e', 'techo_r')
    # cubiertas menores entre el cuerpo alto y las alas
    h.caja(-37.4, 39.4, 6, -33.6, 43.4, 12.2, 'claro_e', 'lamina_e'); h.repite(lambda: h.caja(-.12, -2, 0, .12, 2, .14, 'lamina_e'), [(-37 + .62 * j, 41.4, 12.2) for j in range(6)]); h.caja(-33.5, 39.4, 0, -14.4, 43.4, 9., 'sillar_c', 'techo_s'); h.caja(-31.5, 40., 9, -27.8, 43.2, 11.9, 'claro_e', 'toldo_e'); h.caja(-26.5, 45.6, Z - .3, -22.4, 49.8, Z + 1.7, 'claro_e', 'techo_s'); h.caja(-45, 9., Z - .3, -38.4, 9.35, Z + .5, 'techo_s'); h.torno([(.62, 0), (.62, 1.1), (.3, 1.4), (0, 1.42)], 'negro', -36.2, 14.4, Z, n=12); h.torno([(.62, 0), (.62, 1.1), (.3, 1.4), (0, 1.42)], 'negro', -34.6, 14.2, Z, n=12)
    for j in range(6):   # paneles solares del ala poniente
        with h.en(-43.6, 30.3 + j * 3.4, Z - .15): h.plano([(-3.1, -1.05, .3), (3.1, -1.05, .3), (3.1, 1.05, 1.), (-3.1, 1.05, 1.)], 'solar_e'); h.plano([(3.1, -1.05, .25), (-3.1, -1.05, .25), (-3.1, 1.05, .95), (3.1, 1.05, .95)], 'hierro')

ZB = .78   # la iglesia queda sobre seis escalones
def escalinata(h):
    h.caja(-29.5, -4.6, -1, 17.2, 9., ZB, 'gris_e')
    for i in range(5):
        for k in range(11): x = -29.5 + 4.25 * k; h.caja(x, -4.6 - .42 * (5 - i), -1, min(x + 4.25, 17.2), -4.1 - .42 * (4 - i) - .5, .13 * (i + 1), 'claro_e' if k % 2 else 'gris_e')
# arriates de la plaza: los árboles de OpenStreetMap, en ejes del mapa
ARRIATES = [(-39.3, -79.4), (-31.2, -79.1), (-23.0, -78.9), (-15.1, -78.6), (-7.7, -78.3), (0.5, -78.1), (8.8, -77.8), (15.3, -78.2), (-31.6, -70.3), (-23.3, -70.0), (-15.5, -69.6), (-8.0, -69.3), (0.1, -69.0), (8.5, -68.6), (14.7, -69.0), (-31.9, -60.9), (-23.7, -60.6), (-15.9, -60.3), (-8.3, -60.0), (13.4, -60.5), (-0.2, -59.8), (8.1, -59.5), (-32.3, -52.0), (-24.0, -51.6), (-16.3, -51.3), (-8.6, -51.0), (13.4, -51.7), (-32.6, -42.2), (-24.4, -41.9), (-16.7, -41.6), (-9.0, -41.3), (13.7, -41.5), (-32.9, -34.1), (-24.7, -33.8), (-17.1, -33.6), (-9.2, -33.3), (-1.3, -33.1), (7.2, -32.8), (13.1, -32.4), (-41.6, -24.6), (-33.3, -24.4), (-25.1, -24.2), (-17.5, -24.1), (-9.5, -23.9), (-1.7, -23.7), (6.9, -23.5), (13.7, -23.5), (-42.0, -15.7), (-33.6, -15.5), (-25.4, -15.2), (-17.9, -15.0), (-9.8, -14.8), (-2.1, -14.5), (6.6, -14.3), (14.1, -14.1)]
def plaza(h):
    az = np.random.default_rng(8)
    for i, (x, y) in enumerate(ARRIATES):
        q = round((y + 80) / 9) % 2
        if q: h.torno([(1.5, -1), (1.5, .3), (1.12, .3), (1.05, .4), (1.05, .72), (1.16, .8), (.98, .8)], 'gris_o', x, y, n=12, suave=False)
        else: h.torno([(1.72, -1), (1.72, .3), (1.3, .3), (1.24, .4), (1.24, .74), (1.36, .82), (1.15, .82)], 'gris_o', x, y, n=4, suave=False, g=45)
        h.bulto(x, y, .8, .98, .98, .34, 'hoja_e', 8, 4); a = 3.3 + az.random() * 1.; r = a * .3; h.tubo([(x, y, .6), (x + .05, y, a * .5)], [.07, .05], 'tronco', 5, False)
        for k in range(5): t = 2 * pi * k / 4 + az.random() * .8; e = r * (.62 + .2 * az.random()); w = r * .5 * (k < 4); h.bulto(x + w * cos(t), y + w * sin(t), a * (.68 + .1 * az.random()) + (a * .13 if k == 4 else 0), e, e, e * .85, 'hoja_e', 7, 5, az.random() * 90)
    for x, y in ((-26, -10.5), (18, -10.5), (-26, -40), (18, -40), (-4, -58)): h.farola(x, y, 7.5, 4)

def modela(h):
    with h.en(0, 0, 0, GIRO):
        with h.en(0, 0, ZB):
            fachada(h)
            with h.en(-17.1, 3.5): torre(h)
            nave(h); abside(h); linterna(h); cabecera(h)
        claustro(h)
        with h.fino(.7): escalinata(h)
    with h.fino(.7): plaza(h)
def suelo(s): s.tapa(rect(-300, -300, 300, 300), 0, 'plaza')

def lejos(h):
    """Volúmenes sencillos para la vista de lejos."""
    with h.en(0, 0, 0, GIRO):
        h.caja(-12.6, 1, 0, 12.6, YF, 17.6, 'v'); h.caja(-5.4, 1, 17.6, 5.4, YF, 26.2, 'v'); h.prisma(regular(0, AY, AB), 0, 26.2, 'v'); h.torno([(5.6, 26.2), (5.6, 36.6), (4.6, 37.6), (.3, 62.)], 'v', 0, CY, n=8, suave=False, g=22.5)
        for s in (-1, 1): h.prisma([(s * x, y) for x, y in ((AB, YF), (12.6, YF), (13.5, 40.3), (10.7, 43.), (7., 44.2), (AB, 42.7))][::s], 0, 18.2, 'v'); h.torno([(1.4, 0), (1.3, 25), (.95, 30), (.05, 35.5)], 'v', *fuera(s * 22.5, 9.2), n=4, suave=False, g=45)
        for w, x, a, b in ((7.6, 0, 22.6, 29.6), (5.6, -8.72, 18, 22.8), (5.6, 8.72, 18, 22.8)): h.losa([(x - w / 2, 0), (x + w / 2, 0), (x + w / 2, a), (x, b), (x - w / 2, a)], 0, 1., 'v')
        for x, a, z, t in ((-4.82, 1.05, 25.4, 31), (4.82, 1.05, 25.4, 31), (13.05, 1.5, 20.4, 25.4), (-12.6, 1.5, 20.4, 25.4)): h.torno([(a, 0), (a, z), (.05, t)], 'v', x, .7, n=6, suave=False)
        with h.en(-17.1, 3.5):
            h.caja(-4, -4, 0, 4, 4, 40, 'v'); h.torno([(2.9, 40), (.3, 53.5)], 'v', n=8, suave=False, g=22.5)
            for sx in (-1, 1):
                for sy in (-1, 1): h.torno([(1., 40), (.05, 46.2)], 'v', sx * 3, sy * 3, n=4, suave=False, g=45)
        for s in (-1, 1): [h.caja(min(s * 12.6, s * 14.4), y - .6, 0, max(s * 12.6, s * 14.4), y + .6, 19.5, 'v') for y in [YN + LY * i for i in range(1, 6)]]
        h.prisma(CLAUSTRO, 0, 11.7, 'v'); h.caja(-33.4, 30.3, 0, -14.4, 39.3, 16.8, 'v'); h.caja(-37.4, 39.4, 0, -14.4, 43.4, 9., 'v'); h.prisma(SACRISTIA, 0, 5.5, 'v'); h.prisma([(7.2, 43.), (7.2, 45.2), (3.7, 47.7), (-3.7, 47.7), (-7.2, 45.2), (-7.2, 43.)], 0, 8.7, 'v')
