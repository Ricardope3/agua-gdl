"""La Basílica de Zapopan con su convento, el atrio y el quiosco de la Plaza de las Américas.
Planta: Overture Maps y OpenStreetMap. Alturas y detalles: medidos en fotos de Wikimedia Commons con la cámara resuelta (pose_bas2.py): aproximados; no encontramos una altura publicada.
Marco: x al norte a lo largo de la fachada (la derecha, vista de frente), y hacia adentro desde el paño de las alas, z medida en las fotos (el piso queda en .3)."""
from math import pi, sin, cos, radians, sqrt, hypot, atan2
import numpy as np
from kit import circulo, rect, regular, bisel, arco, vano
CENTRO, GIRO = (-4566.8, 5628.5), 80.3
PISO = .3
def firme(x): return .4896 + .0077433 * (x - 12.4)   # el piso del portal norte: ahí el terreno sube hacia el norte y tapaba el de .34; va tres centímetros arriba de él junto al muro, y al frente queda el escalón de diez que se ve en la foto
def _r(p): a = radians(GIRO); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2] - PISO)
def _v(ojo, mira, f, giro=0, sube=0, tam=(960, 540)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=sube / 960)
VISTAS = {
    # foto1, foto7, foto8, foto0 y atrio: desde donde se tomaron las fotos (pose_bas2.py, atrio.py)
    'foto1': _v((.84, -28.05, 1.23), (1.74, 25.88, 27.51), 77., -.79, 0, (960, 720)),
    'foto7': _v((44.09, -28.52, 1.47), (-3.3, 6.53, 12.68), 53.2, -.4, 163.6, (960, 961)),
    'foto8': _v((78.51, -84.94, 10.3), (35.61, -43.15, 13.92), 65.8, -1.75, 0, (960, 720)),
    'foto0': _v((1.04, -25.24, 1.54), (44.94, 14.79, 9.87), 64.3, -.55, 0, (960, 443)),
    'atrio': _v((.3, -73.5, 2.6), (11.6, -15.8, 14.5), 48.4, -.7, 0, (960, 720)),
    'plaza': _v((-34, -104, 24), (2, 2, 13), 46, tam=(1280, 720)),
    'arriba': _v((70, -95, 75), (2, 22, 6), 50, tam=(1280, 720)),
    'atras': _v((-85, 150, 62), (0, 30, 9), 50, tam=(1280, 720)),
    'cupula': _v((52, -8, 32), (0, 32, 22), 40, tam=(900, 800)),
    'pinon': _v((-6, -30, 20), (0, 0, 20), 34, tam=(900, 800)),
}
RELLENO = [(_r((-.25, 1., -.55 + PISO)), 1.1, (.93, .95, 1.))]   # la fachada ve al oriente y en la tarde queda en sombra: un poco del cielo claro que le da de frente
CA, OR, DO = (1., .72, .42), (1., .8, .5), (1., .86, .6)
_L = [((x, -13, .6), (x * .8, 0, 13), CA, 5800, 95) for x in (-9, 0, 9)] + [((x, -9, .6), (x, 0, 7), CA, 2100, 100) for x in (-46, -36, -26, 26, 36, 46)]
for _s in (-1, 1): _L += [((_s * 7.64, -7, 15.), (_s * 7.64, 3.7, 30), OR, 8500, 60), ((_s * 17.5, 1, 13.2), (_s * 7.64, 3.7, 28), OR, 6200, 70), ((_s * 7.64, 14, 16.2), (_s * 7.64, 3.7, 30), OR, 6200, 70), ((_s * 7.64, 3.72, 17.4), (_s * 7.64, 3.72, 22), DO, 700, 120), ((_s * 7.64, 3.72, 28.7), (_s * 7.64, 3.72, 32), DO, 450, 120), ((_s * 21, -23, .7), (_s * 7.64, 2, 33), OR, 80000, 25), ((_s * 27, 27, 12.6), (_s * 7.64, 3.7, 33), OR, 34000, 30)]
_L += [((11, 21, 16.4), (0, 32, 22), DO, 4600, 80), ((-11, 21, 16.4), (0, 32, 22), DO, 4600, 80), ((0, 46, 16.4), (0, 32, 22), DO, 4600, 80), ((0, -45, 1.), (0, -36.6, 6), CA, 1700, 90)]
LUCES = [(_r(a), _r(b), *c) for a, b, *c in _L]

# ---- dibujos ----
def _follaje(w, h, n, px=72, filas=1, borde=0., semilla=3):
    """Roleos de hojas en relieve, 0 a 1: n espirales por fila que giran al revés una de otra."""
    H, W = int(h * px), int(w * px); y, x = np.mgrid[0:H, 0:W] / px; a = np.zeros((H, W)); d = w / n; k = h / filas; az = np.random.default_rng(semilla)
    for j in range(filas):
        for i in range(-1, n + 1):
            s = 1 if (i + j) % 2 else -1; cx, cy = (i + .5) * d, (j + .5) * k + s * k * .07; u, v = x - cx, y - cy; r, t = np.hypot(u, v), np.arctan2(v, u) * s; R = min(d, k) * .56
            e = .5 + .5 * np.cos(2 * pi * r / R * 1.7 - t); l = .5 + .5 * np.cos(9 * t - 7 * r / R); q = (e ** .7) * (.72 + .28 * l) * np.clip((R - r) / (R * .14), 0, 1); a = np.maximum(a, q)
    for _ in range(int(w * h * 26)):   # hojitas en los huecos
        cx, cy, g, l = az.random() * w, az.random() * h, az.random() * pi, .05 + .05 * az.random(); u, v = x - cx, y - cy; p, q = u * cos(g) + v * sin(g), -u * sin(g) + v * cos(g); a = np.maximum(a, .72 * np.clip(1.3 - (p / l) ** 2 - (q / l * 2.4) ** 2, 0, 1))
    if borde: a = np.where((x < borde) | (x > w - borde) | (y < borde) | (y > h - borde), .9, a)
    return a
def _tono(a, claro, oscuro):
    from materiales import srgb
    return srgb(oscuro) + (srgb(claro) - srgb(oscuro)) * np.clip(a, 0, 1)[..., None] ** .8

def materiales(mt):
    from materiales import srgb
    mt.piedra('sillar_b', '#d7beab', '#b79e8b', '#e3d0c0', .36, .62, .02, .3, .3, .5, .16, .3, '#ceaf9b', mota='#9f8374', cuanta=.07); mt.piedra('cantera_b', '#d4c2b3', '#b5a495', '#dbcabb', .46, .8, .015, .3, .34, .55, .16, .3, '#cdb29f', mota='#9a8573', cuanta=.07); mt.piedra('franja_b', '#c6ad99', '#a38b78', '#e9d7c9', .3, .42, .045, .3, .3, .5, .16, .35, '#bea089', tipo=2)
    mt.piedra('torre_b', '#c8b3a4', '#ab9789', '#9c8a7d', .36, .62, .011, .38, .4, .6, .18, .35, '#b89e8d', mota='#8f7c6f', cuanta=.05); mt.piedra('ala_b', '#b09c85', '#8f7b66', '#c4b59f', .36, .56, .016, .3, .3, .5, .2, .35, '#a28a6e', mota='#75635a', cuanta=.06); mt.piedra('arcada_b', '#b5a189', '#937f69', '#c6b7a1', .38, .62, .016, .3, .3, .55, .2, .35, '#a78f72', mota='#7a695c', cuanta=.06)
    mt.piedra('muro_b', '#967c6d', '#7e6556', '#a89283', .3, .52, .016, .35, .4, .55, .2, .35, '#897062', mota='#665145', cuanta=.05); mt.losas('losa_b', '#c2b4a9', '#b1a39a', '#978a80', 1.5, .75, .02, .22); mt.losas('plaza_b', '#877a77', '#7a6d6b', '#6b605e', .5, .25, .02, .2); mt.losas('cinta_b', '#c9c1bb', '#bdb4ad', '#aaa199', 1.2, .5, .015, .15); mt.piedra('atrio_b', '#b8ada0', '#a0958a', '#857b70', .5, .9, .014, .3, .0, .4)
    mt.liso('moldura_b', '#ae9a8b', '#7f6e62', mancha=.35, sucio=.6, veta=.4); mt.liso('fuste_b', '#ccb7a6', '#ab9685', mancha=.35, sucio=.7, veta=.3); mt.liso('remate_b', '#b8a392', '#8e7c6e', mancha=.35, sucio=.6, veta=.35); mt.liso('estatua_b', '#c3bfb2', '#98947f', mancha=.35, sucio=.8, veta=.3, cerca=.4)
    mt.liso('caseta_b', '#cdb98f', '#b39d74', mancha=.35, sucio=.4, veta=.4); mt.liso('cal_b', '#f2eee7', '#e6dfd4', mancha=.08, sucio=.3, veta=.08); mt.liso('cal2_b', '#e4ddd1', '#cdc3b4', mancha=.2, sucio=.5, veta=.25); mt.liso('tambor_b', '#eee5d7', '#dcd0bf', mancha=.14, sucio=.5, veta=.16); mt.liso('dado_b', '#7a322c', '#662722', mancha=.2); mt.liso('juanpablo_b', '#6b4338', '#4f2e27', mancha=.3); mt.vidrio('abanico_b', '#456a6c', '#bfe6e0', .5); mt.liso('puerta_b', '#7d4b30', '#5f3823', mancha=.3, sucio=.5); mt.liso('domo_b', '#ddd5c5', '#b3a898', mancha=.35, sucio=.7, veta=.4); mt.liso('campana_b', '#5f7168', '#48554e', mancha=.4, veta=.3); mt.liso('techo_b', '#a87b68', '#946b5e', mancha=.2, sucio=.45, veta=.0, bump=.05)
    mt.liso('rojo_b', '#b9423b', '#9a322d', mancha=.25, veta=.3); mt.liso('rojizo_b', '#a8695b', '#87544a', mancha=.4, veta=.3); mt.liso('yugo_b', '#c39f7b', '#a67d5a', mancha=.4, veta=.3); mt.liso('postigo_b', '#8d8276', '#73695f', mancha=.3); mt.liso('placa_b', '#574c40', '#453c33', mancha=.3); mt.liso('lamina_b', '#6d5f52', '#54483d', mancha=.3, veta=.4, sucio=.3)
    a = _follaje(1.6, .8, 5, filas=2, px=160); mt.pintado('talla_b', _tono(a, '#c2b4a0', '#978a7a'), 1.6, .8, sucio=.45, bump=.7, alto=a); a = _follaje(.8, 1.2, 3, filas=4, px=160, semilla=8); mt.pintado('talla2_b', _tono(a, '#c4b6a2', '#998c7b'), .8, 1.2, sucio=.45, bump=.7, alto=a)
    y, x = np.mgrid[0:96, 0:96] / 96.; u, v = x + y, x - y; d = np.minimum(abs(u - np.round(u)), abs(v - np.round(v))); f = np.hypot((x + .5) % 1 - .5, (y) % 1 - .5); f2 = np.hypot(x % 1 - .5, (y + .5) % 1 - .5); a = np.clip(1.25 - d / .11, 0, 1); a = np.maximum(a, .85 * np.clip(1.3 - np.minimum(f, f2) / .16, 0, 1)); mt.pintado('rombos_b', _tono(a, '#c3b5a1', '#998c7b'), .26, .3, sucio=.4, bump=.6, alto=a)
    y, x = np.mgrid[0:128, 0:128] / 128.; a = .5 + .5 * np.cos(2 * pi * (x * 4 + .3 * np.sin(2 * pi * y))); mt.pintado('ondas_b', _tono(a ** .7, '#c3b5a1', '#998c7a'), .52, .5, sucio=.45, bump=.5, alto=a)
    # cúpula grande: tableros con greca ocre. x: la octava parte de la vuelta; y: el alto del casco
    H, W = 384, 384; y, x = np.mgrid[0:H, 0:W]; x = x / W; y = y / H; c1, c2 = srgb('#f0ddbf'), srgb('#bd9a68'); L = np.zeros((H, W), bool); g = .016
    for k in range(5):   # la greca ancha: rayas que van y vienen
        y0 = .04 + k * .19; t = (x - .06) / .56; b = (y - y0) / .19
        for q, i, j in ((.08, 0, .86), (.36, .14, 1.), (.64, 0, .86)): L |= (abs(b - q) < g * 3.4) & (t > i) & (t < j)
        L |= (abs(t - .86) < .02) & (b > .08) & (b < .2) | (abs(t - .14) < .02) & (b > .36) & (b < .5) | (abs(t - 0) < .02) & (b > .08) & (b < .92) & (k % 2 == 0) | (abs(t - 1.) < .02) & (b > .2) & (b < .8)
    for k in range(8):   # la angosta: llaves entre dos rayas
        y0 = .02 + k * .12; t = (x - .72) / .2; b = (y - y0) / .12
        L |= (abs(b - .15) < .05) & (t > .1) & (t < .7) | (abs(b - .5) < .05) & (t > .35) & (t < .95) | (abs(b - .85) < .05) & (t > .1) & (t < .7) | (abs(t - .1) < .05) & (b > .15) & (b < .85)
    L |= (abs(x - .67) < .007) | (abs(x - .97) < .007) | (abs(x - .015) < .006); mt.pintado('greca_b', np.where(L[..., None], c2, c1), 1., 1., sucio=.2, mancha=.15)
    # el reloj turquesa
    y, x = np.mgrid[0:256, 0:256] / 128. - 1; R, A = np.hypot(x, y), np.arctan2(x, y); a = np.where((R < .95)[..., None], srgb('#c4e6e6'), srgb('#5d5247')); h = abs((A * 12 / 2 / pi + .5) % 1 - .5) * 2 * pi / 12 * R; a = np.where(((R > .62) & (R < .9) & (h < .07))[..., None], srgb('#2a3b3b'), a); a = np.where(((R > .3) & (R < .34))[..., None], srgb('#7fb9b6'), a)
    for g, l, w in ((radians(338), .5, .06), (radians(8), .78, .045)): p, d = x * sin(g) + y * cos(g), abs(x * cos(g) - y * sin(g)); a = np.where(((p > -.14) & (p < l) & (d < w))[..., None], srgb('#1d2827'), a)
    mt.pintado('reloj_b', a, 1.24, 1.24, sucio=.1, luz='#d8fff4', brillo=.7)
    # el vitral: la Virgen de Zapopan entre dos figuras, sobre azul
    H, W = 384, 260; y, x = np.mgrid[0:H, 0:W]; x = (x / W - .5) * 1.74; y = y / H * 2.56; az = srgb('#1f58b8'); a = np.ones((H, W, 3), np.float32) * srgb('#8fc3e6'); w = np.sin(5 * x + 3 * np.sin(2.6 * y)) > .25; a[w] = srgb('#dcecf4'); w = np.sin(7 * x - 4 * y) > .7; a[w] = srgb('#2f77cf'); o = (x / .74) ** 2 + ((y - 1.36) / 1.12) ** 2; a[o < 1] = az; a[(o < .78) & (y > 1.2)] = srgb('#2a3fa6')
    for s in (-1, 1): a[((x - s * .33) / .3) ** 2 + ((y - 1.42) / .62) ** 2 < 1] = srgb('#e9edf2'); a[np.hypot(x - s * .27, y - 2.02) < .13] = srgb('#e8c6ab'); a[(np.hypot(x - s * .27, y - 2.05) < .17) & (np.hypot(x - s * .27, y - 2.02) >= .13)] = srgb('#e2dfe6')
    v = (y > .42) & (y < 1.12) & (abs(x) < .12 + (1.12 - y) * .82); a[v] = srgb('#efe3bd'); a[v & (abs(x) < .1)] = srgb('#f7f4ea'); a[(np.hypot(x, y - 1.3) < .2)] = srgb('#d9a94a'); a[(np.hypot(x, y - 1.27) < .1)] = srgb('#e8c6ab'); a[(abs(x) < .035) & (y > .55) & (y < 1.05)] = srgb('#3f86cf'); a[(abs(x) < .05) & (y > 2.05) & (y < 2.4)] = srgb('#d8433a')
    e = np.minimum(abs(((x + .4 * y) * 3.3) % 1 - .5), abs(((x * .7 - y) * 2.7) % 1 - .5)) < .022; a[e] *= .35; mt.pintado('vitral_b', a, 1.74, 2.56, repite=False, sucio=.05, mancha=.05, luz='#ffffff', brillo=.6)

# ---- piezas ----
def quiebra(xs, w, y0, y1, xa, xb, ya=None):
    """Camino de una cornisa que sale de y0 a y1 sobre cada columna de xs, con w de ancho."""
    c = [(xa, y0 if ya is None else ya)] + ([(xa, y0)] if ya is not None else [])
    for x in xs: c += [(x - w / 2, y0), (x - w / 2, y1), (x + w / 2, y1), (x + w / 2, y0)]
    return c + ([(xb, y0)] if ya is not None else []) + [(xb, y0 if ya is None else ya)]
def faja(h, c, perfil, mat, tapa=None):   # una franja que sigue el camino, con su tapa arriba
    h.barrido(c, perfil, mat, cerrado=False); z = perfil[-1][1]
    if tapa: h.tapa(c, z, tapa)
PED = lambda a, b, p=.09: [(p, a), (p, a + .34), (p * .5, a + .4), (-.02, a + .46), (-.02, b - .3), (p * .5, b - .22), (p, b - .14), (p * 1.3, b - .1), (p * 1.3, b)]
ENT = lambda z0, z1, v=.42: [(0, z0), (.03, z0), (.03, z0 + .16), (.07, z0 + .18), (.07, z0 + .34), (.12, z0 + .37), (.12, z0 + .44), (.0, z0 + .46), (.0, z1 - .42), (.08, z1 - .36), (.12, z1 - .28), (v * .8, z1 - .17), (v, z1 - .12), (v, z1 - .02), (v * .92, z1)]
def columna(h, x, y, z0, z1, r, onda=False, talla='talla2_b', g=0):
    """Columna corintia de la portada: el tercio de abajo labrado y arriba canales, derechos o en zigzag."""
    with h.en(x, y, z0, g):
        H = z1 - z0; hc = 2.05 * r; zt = .5 * r + H * .3
        h.caja(-1.36 * r, -1.36 * r, 0, 1.36 * r, 1.36 * r, .22 * r, 'moldura_b'); h.torno([(1.33 * r, .22 * r), (1.36 * r, .36 * r), (1.16 * r, .46 * r), (1.2 * r, .6 * r), (1.04 * r, .68 * r), (1.04 * r, .72 * r)], 'moldura_b', n=14)
        h.torno([(1.07 * r, .72 * r), (1.1 * r, zt * .5), (1.05 * r, zt - .05)], talla, n=14); h.torno([(1.05 * r, zt - .05), (1.17 * r, zt - .02), (1.17 * r, zt + .04), (1.0 * r, zt + .07)], 'moldura_b', n=14); L = H - hc - zt; A = np.linspace(radians(-205), radians(25), 33 if onda else 45); F = []
        for q in np.linspace(0, 1, max(3, int(L / .13)) if onda else 2):
            d = .34 * sin(2 * pi * q * L / .62) if onda else 0.; ra = r * (1. - .1 * q); F.append([(ra * (1.02 - .11 * (.5 + .5 * cos((8 if onda else 14) * (t + d)))) * cos(t), ra * (1.02 - .11 * (.5 + .5 * cos((8 if onda else 14) * (t + d)))) * sin(t), zt + .07 + (L - .07) * q) for t in A])
        h.malla(F, 'fuste_b'); h.torno([(.93 * r, H - hc - .06), (1.04 * r, H - hc - .03), (.93 * r, H - hc)], 'moldura_b', n=12)
        with h.en(0, 0, H - hc): h.capitel(r * .92, hc, 'fuste_b', 16)
def concha(h, x, z, r, y=0., n=7, alto=.12, mat='fuste_b', a0=8, a1=172):   # gajos de una concha sobre un muro
    a0, a1 = radians(a0), radians(a1)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n; w = r * (a1 - a0) / n * .5; F = []
        for u in (.12, .5, .86, 1.): e = w * (.2 + .8 * u) * (1 if u < 1 else .55); F.append([(x + r * u * cos(a) - e * q * sin(a), y - alto * (1 - q * q) * (1 if u < 1 else .5) - .01, z + r * u * sin(a) + e * q * cos(a)) for q in (-1, -.5, 0, .5, 1)])
        h.malla(F[::-1] if False else [f[::-1] for f in F], mat)
def espiral(h, x, z, r, y=0., g=0., s=1, vueltas=1.6, mat='moldura_b', grueso=.09, n=20):
    """Una voluta: cinta gruesa que se enrosca sobre el muro."""
    P = []
    for i in range(n + 1): u = i / n; t = radians(g) + s * u * vueltas * 2 * pi; q = r * (1 - .86 * u); P.append((x + q * cos(t), y - .02 - .07 * u, z + q * sin(t)))
    h.tubo(P, [grueso * r / .5 * (1 - .45 * i / n) for i in range(n + 1)], mat, 5)
def hojarasca(h, x, z, w, a, y, n, mat='moldura_b', semilla=1, r=.13):
    """Follaje de cantera: hojas largas que se enroscan, regadas parejo en una elipse, cada una abombada."""
    az = np.random.default_rng(semilla); n = round(n * 1.75); r *= .86
    for i in range(n):
        t, q = 2.39996 * (i + .4 * az.random()), ((i + .5) / n) ** .5; g = t + (1.1 if i % 2 else -1.1) * (.4 + .8 * az.random()); L = r * (1.7 + 1.1 * az.random()); c = (1 if i % 2 else -1) * (1. + 1.2 * az.random()); W = r * (.42 + .2 * az.random()); px, pz = x + w * q * cos(t) - L * .35 * cos(g), z + a * q * sin(t) - L * .35 * sin(g); F = []
        for j in range(5):
            u = j / 4; e = W * (.45 + 1.1 * u) * (1 - u ** 3) + .008; k = g + c * u; out = y - .02 - r * (.7 + .3 * (i % 3)) * sin(pi * (.12 + .78 * u)); F.append([(px - e * sin(k), y + .015, pz + e * cos(k)), (px, out, pz), (px + e * sin(k), y + .015, pz - e * cos(k))]); px += L / 4 * cos(k); pz += L / 4 * sin(k)
        h.malla(F, mat)
def gajos(h, perfil, mat, x, y, z, n=7, hondo=.16, m=2, g=0.):
    """Torno con la orilla en gajos: jarrones y ramilletes. perfil: (radio, z, qué tan hondos los gajos ahí)."""
    A = [2 * pi * k / (n * m) for k in range(n * m + 1)]
    with h.en(x, y, z, g): h.malla([[(r * (1 - hondo * q * (1 - abs(sin(n * t / 2)))) * cos(t), r * (1 - hondo * q * (1 - abs(sin(n * t / 2)))) * sin(t), c) for t in A] for r, c, q in perfil], mat, cerrada=True)
def urna(h, x, y, z, a, mat='remate_b', n=7):
    """Jarrón de cantera con hojas y un ramillete encima."""
    e = a / 1.75; h.caja(x - .28 * e, y - .28 * e, z, x + .28 * e, y + .28 * e, z + .2 * e, mat); gajos(h, [(.2 * e, .2 * e, 0), (.1 * e, .29 * e, 0), (.11 * e, .36 * e, 0), (.27 * e, .47 * e, 1), (.35 * e, .62 * e, 1.2), (.36 * e, .74 * e, .6), (.24 * e, .82 * e, 0), (.17 * e, .88 * e, 0), (.25 * e, .97 * e, 1.8), (.3 * e, 1.1 * e, 2), (.2 * e, 1.22 * e, 2), (.24 * e, 1.34 * e, 2), (.15 * e, 1.55 * e, 1.6), (0, 1.75 * e, 0)], mat, x, y, z, n)
def jarra(h, x, y, z, mat='remate_b'):
    """El jarrón de dos cuerpos de los nichos de las torres, con su copete de hojas."""
    h.caja(x - .24, y - .24, z, x + .24, y + .24, z + .14, mat); gajos(h, [(.19, .14, 0), (.1, .24, 0), (.1, .34, 0), (.17, .4, 0), (.27, .52, 1), (.3, .66, 1.2), (.22, .78, .5), (.12, .86, 0), (.13, .93, 0), (.24, 1.02, 1.6), (.29, 1.16, 2), (.21, 1.3, 1.8), (.13, 1.36, 0), (.2, 1.44, 2), (.21, 1.56, 2), (.1, 1.7, 1), (0, 1.76, 0)], mat, x, y, z, 6)
def virgen(h, x, y, z, H, mat='estatua_b'):
    """La Virgen de Zapopan: vestido de campana con pliegues, manto, manos juntas y corona alta."""
    A = [2 * pi * k / 42 for k in range(43)]; B = A[::3]
    with h.en(x, y, z, 0, H):
        h.malla([[(r * (1 + a * cos(14 * t)) * cos(t), .72 * r * (1 + a * cos(14 * t)) * sin(t), c) for t in A] for c, r, a in ((0, .222, .05), (.03, .226, .05), (.2, .205, .045), (.4, .172, .035), (.52, .142, .02), (.6, .13, .01), (.66, .128, 0), (.71, .1, 0), (.745, .05, 0))], mat, cerrada=True)
        h.malla([[(r * cos(t) * (1 if sin(t) > -.55 else .82), .85 * r * sin(t) + .02, c) for t in A] for c, r in ((.28, .215), (.45, .185), (.6, .158), (.69, .125), (.76, .08), (.83, .064), (.885, .05), (.9, 0))], mat, cerrada=True); h.malla([[(r * cos(t), r * sin(t) - .02, c) for t in B] for c, r in ((.745, .03), (.775, .043), (.81, .047), (.85, .04), (.88, .02))], mat, cerrada=True)
        h.bulto(0, -.115, .62, .026, .03, .05, mat, 8, 4); h.malla([[(r * (1 + .1 * cos(6 * t) * (c > .97)) * cos(t), r * (1 + .1 * cos(6 * t) * (c > .97)) * sin(t), c) for t in B] for c, r in ((.87, .05), (.895, .055), (.92, .048), (.95, .058), (.985, .05), (1., .02), (1.01, 0))], mat, cerrada=True)
def estria(h, P, y0, y1, n, mat, a=.05):
    """Banda acanalada que sigue el perfil P (de abajo a arriba, con lo de afuera a la derecha)."""
    F = []
    for i, (x, z) in enumerate(P):
        p, q = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; dx, dz = q[0] - p[0], q[1] - p[1]; l = hypot(dx, dz) or 1.; F.append([(x + dz / l * a * abs(sin(pi * k / 4)) ** .6, y0 + (y1 - y0) * k / (4 * n), z - dx / l * a * abs(sin(pi * k / 4)) ** .6) for k in range(4 * n + 1)])
    h.malla(F, mat)

def nicho(h, x, z0, z1, w, prof=.42, mat='cantera_b'):   # el hueco lo abre el muro; aquí el marco y la concha
    c = z1 - w / 2; h.moldura([(x + a, 0, b) for a, b in vano('arco', 0, z0, w, z1 - z0, 12)[1:]] + [(x - w / 2, 0, z0)], (0, -1, 0), [(0, 0), (0, .07), (.07, .1), (.13, .06), (.13, 0)], 'moldura_b')
    with h.en(x, 0): concha(h, 0, c - .02, w / 2 * .95, prof - .02, 7, .16)

def fachada(h):
    XP = 4.32; col, alt = (-3.72, -2.16, 2.16, 3.72), (-3.72, -2.16, 2.16, 3.72)
    # paños: el del centro sale diez centímetros
    for s in (-1, 1):
        a, b = sorted((s * XP, s * 9.95)); u = abs(s * 7.82 - a)
        with h.en(0, .1): h.muro((a, 0), (b, 0), 0, 7.5, 'cantera_b', [dict(tipo='rect', u=u, z=2.12, w=1.96, h=2.22, prof=.02)]); h.muro((a, 0), (b, 0), 7.5, 8.8, 'franja_b'); h.muro((a, 0), (b, 0), 8.8, 13.9, 'sillar_b', [dict(tipo='circulo', u=u, z=10.6, w=1.24, h=0, n=16, prof=.05)])
        with h.en(s * 7.82, .1):   # ventana de abajo: derrame hondo y vidrio chico; óculo arriba
            q0, q1 = rect(-.98, 2.12, .98, 4.34), rect(-.34, 2.86, .34, 3.72)
            for i in range(4): j = (i + 1) % 4; h.plano([(q0[i][0], 0, q0[i][1]), (q0[j][0], 0, q0[j][1]), (q1[j][0], .62, q1[j][1]), (q1[i][0], .62, q1[i][1])], 'cantera_b')
            h.plano([(x, .62, z) for x, z in q1], 'ventana'); h.moldura([(x, 0, z) for x, z in q0], (0, -1, 0), [(0, 0), (0, .05), (.2, .05), (.2, 0)], 'cantera_b', cerrada=True); [h.caja(x - .012, .5, 2.86, x + .012, .53, 3.72, 'hierro') for x in (-.17, 0, .17)]
            P = lambda r, y: [(r * cos(t), y, 10.6 + r * sin(t)) for t in [2 * pi * k / 28 for k in range(29)]]; h.malla([P(.62, 0), P(.4, .42)][::-1], 'moldura_b', cerrada=True); h.disco(0, .42, 10.6, .4, 'ventana'); h.moldura(P(.62, 0)[:-1], (0, -1, 0), [(0, 0), (0, .07), (.12, .09), (.18, .04), (.18, 0)], 'moldura_b', cerrada=True)
        c = [(a, .1), (b, .1)]; faja(h, c, [(.12, 0), (.12, 1.62), (.0, 1.76)], 'torre_b'); faja(h, c, [(0, 7.05), (.06, 7.1), (.1, 7.2), (.34, 7.34), (.36, 7.42), (.36, 7.5), (0, 7.56)], 'moldura_b'); faja(h, c, [(0, 8.74), (.1, 8.78), (.13, 8.92), (0, 8.98)], 'moldura_b')
        faja(h, c, [(0, 12.95), (.05, 13.), (.05, 13.12), (0, 13.14), (0, 13.44), (.08, 13.5), (.12, 13.6), (.36, 13.72), (.38, 13.86), (0, 13.92)], 'moldura_b')
    h.muro((-XP, 0), (XP, 0), 0, 7.5, 'cantera_b', [dict(tipo='arco', u=XP, z=.4, w=2.7, h=4.9, prof=.55, fondo='puerta_b', n=20, hojas=2, filas=4)]); ni = [dict(tipo='arco', u=XP + s * 2.94, z=9.25, w=.74, h=2.1, prof=.42, fondo='cantera_b', n=12) for s in (-1, 1)]
    h.muro((-XP, 0), (XP, 0), 7.5, 13.9, 'sillar_b', [dict(tipo='rect', u=XP, z=9.18, w=1.74, h=2.56, prof=.5), *ni]); [h.barrido([(s * XP, 0), (s * XP, .12)][::s], [(0, 0), (0, 13.9)], 'cantera_b', cerrado=False, tapas=False) for s in (-1, 1)]
    # puerta: arquivolta labrada entre dos filetes, impostas, clave y las enjutas de follaje
    A = lambda r, n=20: [(r * cos(pi * k / n), 0, 3.95 + r * sin(pi * k / n)) for k in range(n + 1)]; h.moldura(A(1.35), (0, -1, 0), [(0, 0), (0, .1), (.09, .13), (.12, .08), (.12, 0)], 'moldura_b'); h.moldura(A(1.47), (0, -1, 0), [(0, .06), (.28, .06)], 'talla_b'); h.moldura(A(1.75), (0, -1, 0), [(0, 0), (0, .14), (.07, .17), (.12, .1), (.12, 0)], 'moldura_b')
    for s in (-1, 1): h.caja(*sorted((s * 1.36, s * 1.76))[:1], -.1, .4, max(s * 1.36, s * 1.76), 0, 3.76, 'fuste_b'); a, b = sorted((s * 1.3, s * 1.86)); faja(h, [(a, 0), (a, -.1), (b, -.1), (b, 0)], [(0, 3.72), (.05, 3.76), (.05, 3.86), (.13, 3.94), (.13, 4.02), (0, 4.04)], 'moldura_b'); q = [(1.88 * cos(t) * s, -.05, 3.95 + 1.88 * sin(t)) for t in np.linspace(.08, pi / 2, 10)] + [(0, -.05, 5.98), (s * 1.88, -.05, 5.98)]; h.plano(q[::s][::-1], 'talla_b')
    h.caja(-.16, -.3, 5.2, .16, 0, 5.98, 'moldura_b', base='moldura_b'); h.caja(-1.05, -.09, 5.86, 1.05, 0, 6.03, 'fuste_b', base='fuste_b')
    # las columnas y sus cuerpos
    c = quiebra(col, .84, -.08, -.6, -XP - .06, XP + .06, 0.); d = min(range(len(c)), key=lambda i: hypot(c[i][0] + 1.74, c[i][1] + .08)); pi_, pd = c[:d + 1] + [(-1.74, 0)], [(1.74, 0)] + c[d + 1:]
    for q in (pi_, pd): faja(h, q, PED(.0, 2.03), 'cantera_b', 'moldura_b')
    c = quiebra(col, .66, -.06, -.52, -XP, XP, 0.); faja(h, c, ENT(6.0, 7.58, .3), 'moldura_b', 'moldura_b'); c2 = quiebra(alt, .72, -.08, -.53, -XP, XP, 0.); faja(h, c2, PED(7.56, 8.97, .06), 'sillar_b', 'moldura_b')
    c = quiebra(alt, .6, -.06, -.45, -XP, XP, 0.); faja(h, c, ENT(12.36, 13.9, .34), 'moldura_b', 'moldura_b')
    for x in col: columna(h, x, -.24, 2.03, 6.02, .26); columna(h, x, -.2, 8.97, 12.38, .225, True, 'rombos_b'); h.losa(rect(x - .28, .62, x + .28, 1.62), -.63, -.55, 'cantera_b', atras=False); h.losa(rect(x - .2, 7.98, x + .2, 8.56), -.56, -.45, 'talla2_b', atras=False); h.losa(rect(x - .28, 6.5, x + .28, 7.1), -.55, -.45, 'talla_b', atras=False); h.losa(rect(x - .25, 12.86, x + .25, 13.42), -.48, -.4, 'talla_b', atras=False)
    h.losa(rect(-1.66, 7.86, 1.66, 8.62), -.12, -.05, 'talla_b', atras=False); h.losa(rect(-1.8, 6.52, 1.8, 7.1), -.1, -.05, 'talla_b', atras=False); h.losa(rect(-1.8, 12.86, 1.8, 13.4), -.1, -.05, 'talla_b', atras=False)
    # ventana del centro: marco de celosía entre dos molduras, con su remate
    v = [(-.87, 0, 9.18), (.87, 0, 9.18), (.87, 0, 11.74), (-.87, 0, 11.74)]; h.moldura(v, (0, -1, 0), [(0, 0), (0, .12), (.13, .16), (.18, .08), (.18, .0)], 'moldura_b', cerrada=True); g = lambda e: [(-e, 0, 9.0), (e, 0, 9.0), (e, 0, 11.74 + e - .87), (-e, 0, 11.74 + e - .87)]; h.moldura([(1.05, 0, 9.), (1.05, 0, 11.92), (-1.05, 0, 11.92), (-1.05, 0, 9.)], (0, -1, 0), [(0, .07), (.36, .07)], 'rombos_b'); h.moldura([(1.41, 0, 9.), (1.41, 0, 12.28), (-1.41, 0, 12.28), (-1.41, 0, 9.)], (0, -1, 0), [(0, 0), (0, .12), (.07, .15), (.12, .08), (.12, 0)], 'moldura_b')
    h.bulto(0, -.14, 12.06, .2, .16, .34, 'moldura_b', 8, 5); hojarasca(h, 0, 12.1, .3, .3, -.1, 7, semilla=2, r=.09); h.repite(lambda: h.caja(-.01, -.01, 0, .01, .01, .75, 'hierro'), [(x, .02, 9.2) for x in np.linspace(-.8, .8, 13)]); h.caja(-.85, .0, 9.93, .85, .03, 9.97, 'hierro')
    h.plano([(-.87, .4, 9.18), (.87, .4, 9.18), (.87, .4, 11.74), (-.87, .4, 11.74)], 'vitral_b', org=(-.87, 9.18))
    # santos en sus nichos
    for s, t in ((-1, 'velo'), (1, None)):
        nicho(h, s * 2.94, 9.25, 11.35, .74); h.figura(s * 2.94, .02, 9.5, 1.6, 'estatua_b', tocado=t, n=16); faja(h, [(s * 2.94 - .36, 0), (s * 2.94 - .36, -.3), (s * 2.94 + .36, -.3), (s * 2.94 + .36, 0)], [(-.12, 8.98), (-.04, 9.1), (.05, 9.24), (.05, 9.36), (-.06, 9.4), (-.06, 9.5)], 'moldura_b', 'moldura_b')
        [espiral(h, s * 2.94 + k * .19, 11.58, .13, -.06, 90 - k * 90, -k, 1.1, grueso=.13, n=9) for k in (-1, 1)]; h.bulto(s * 2.94, -.1, 11.72, .1, .08, .13, 'moldura_b', 7, 4); h.torno([(.02, 8.1), (.12, 8.2), (.17, 8.45), (.17, 8.62)], 'moldura_b', s * 2.94, -.1, n=8)
    h.losa(rect(5.0, 2.0, 5.72, 2.72), .05, .1, 'placa_b', atras=False)
    # lo liso de arriba, donde se paran las torres, y las cuatro urnas
    h.muro((-10.95, .16), (10.95, .16), 13.8, 16.6, 'sillar_b'); [h.muro(a, b, 11., 16.6, 'cal2_b') for a, b in (((10.95, .16), (10.95, 7.6)), ((10.95, 7.6), (-10.95, 7.6)), ((-10.95, 7.6), (-10.95, .16)))]; h.tapa(rect(-10.95, .16, 10.95, 7.6), 16.6, 'techo_b'); h.barrido([(10.95, .16), (10.95, 7.6), (-10.95, 7.6), (-10.95, .16)], [(0, 16.36), (.12, 16.42), (.12, 16.58), (-.3, 16.64)], 'moldura_b', cerrado=False); h.barrido([(-10.95, .16), (10.95, .16)], [(0, 16.4), (.06, 16.44), (.1, 16.6), (-.4, 16.66)], 'moldura_b', cerrado=False)
    for x in (-3.8, -2.3, 2.3, 3.8): a, b = x - .36, x + .36; faja(h, [(a, .16), (a, -.5), (b, -.5), (b, .16)], [(0, 13.9), (0, 14.32), (-.06, 14.36), (-.06, 14.6), (.05, 14.7), (.05, 14.78)], 'moldura_b', 'moldura_b'); urna(h, x, -.16, 14.76, 1.75); h.losa(rect(x - .2, 13.98, x + .2, 14.3), -.54, -.46, 'talla2_b', atras=False)

def _camino_pilar(k=1., f=.36):
    """La planta del cuerpo de cada extremo: medio octágono con un resalte por columna."""
    n, t = (-.45, -.893), (.893, -.45); c = (-1.6, -.27); w = .4 * k; f = f * k; p = lambda a, b: (c[0] + n[0] * a + t[0] * b, c[1] + n[1] * a + t[1] * b); i = [(-2.02, .12), p(-.02, -w - .02), p(f, -w), p(f, w), p(-.04, w + .02), (-.71 - w, -.66), (-.71 - w, -.7 - f), (-.71 + w, -.7 - f), (-.71 + w, -.68)]
    return i + [(-x, y) for x, y in i[::-1]]
def consola(h):
    """El roleo doble que remata cada extremo: sube en diagonal hacia la torre, con el canto acanalado."""
    R = lambda cx, cz, r, a0, a1, n: [(cx + r * cos(radians(a0 + (a1 - a0) * k / n)), cz + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    A = R(1.12, 14.9, .66, -72, 118, 14) + [(.62, 15.52), (.63, 15.78), (.44, 15.9), (.28, 16.18), (.19, 16.52), (.17, 16.86)] + R(-.14, 17.2, .36, -35, 200, 12); B = R(-.02, 14.76, .54, -60, 112, 11) + [(-.1, 15.32), (-.09, 15.56), (-.24, 15.72), (-.35, 16.02), (-.41, 16.38)] + R(-.62, 16.72, .27, -25, 190, 9)
    h.losa([(-1.7, 14.25)] + [(1.32, 14.25)] + A[1:] + [(-.56, 16.75), (-1.7, 16.62)], -.5, .5, 'remate_b'); estria(h, A, -.46, .46, 5, 'remate_b', .06)
    for s in (-1, 1):
        a, b = sorted((s * .5, s * .95)); h.losa([(-1.7, 14.25), (.25, 14.25)] + B[1:] + [(-.92, 16.5), (-1.7, 16.45)], a, b, 'remate_b'); estria(h, B, a + .03, b - .03, 2, 'remate_b', .05)
        with h.en(0, s * .95, 0, 0 if s < 0 else 180):
            m = -s; q = lambda x, z, r, v, d, t=1.5, g=.1: espiral(h, m * x, z, r, 0., v if m > 0 else 180 - v, d * m, t, 'moldura_b', g, 16); q(-.02, 14.8, .47, 150, -1); q(-.62, 16.72, .23, -60, 1, 1.4, .12); [h.caja(m * u - .035, -.05, 15.1 + .1 * k, m * u + .035, 0, 16.1 + .12 * k, 'moldura_b') for k, u in enumerate((-.62, -.8, -.98, -1.16, -1.34))]; hojarasca(h, m * .02, 14.8, .22, .2, -.02, 7, 'remate_b', 81, .1)
        with h.en(0, s * .5, 0, 0 if s < 0 else 180): m = -s; q = lambda x, z, r, v, d, t=1.5, g=.1: espiral(h, m * x, z, r, 0., v if m > 0 else 180 - v, d * m, t, 'moldura_b', g, 16); q(1.12, 14.92, .58, 120, -1); q(-.14, 17.2, .31, -60, 1, 1.5, .12); hojarasca(h, m * 1.12, 14.92, .3, .28, -.02, 9, 'remate_b', 82, .11); hojarasca(h, m * .3, 15.75, .2, .3, -.0, 7, 'remate_b', 83, .1)

def pilar(h, s):
    with h.en(s * 11.4, 0, 0, 0, 1, s < 0):
        P = [(-2.02, .12), (-.76, -.58), (.76, -.58), (2.02, .12), (2.02, 7.6), (-2.02, 7.6)]; h.prisma(P, 0, 7.6, 'cantera_b', False); h.prisma(P, 7.5, 8.9, 'franja_b', False); h.prisma(P, 8.8, 14.28, 'sillar_b', 'techo_b'); faja(h, _camino_pilar(1.02), PED(0., 2.05), 'cantera_b', 'moldura_b'); faja(h, _camino_pilar(.84), ENT(6.02, 7.6, .3), 'moldura_b', 'moldura_b'); faja(h, _camino_pilar(.9), PED(7.58, 9., .06), 'sillar_b', 'moldura_b'); faja(h, _camino_pilar(.78, .4), ENT(12.42, 14.3, .36), 'moldura_b', 'moldura_b')
        for x, y, g in ((-1.6, -.27, -26.7), (-.71, -.7, 0), (.71, -.7, 0), (1.6, -.27, 26.7)):
            columna(h, x, y, 2.05, 6.04, .25, False, 'talla2_b', g); columna(h, x, y, 9., 12.44, .22, True, 'rombos_b', g)
            with h.en(x, y, 0, g): h.losa(rect(-.26, .62, .26, 1.62), -.41, -.33, 'cantera_b', atras=False); h.losa(rect(-.2, 8., .2, 8.58), -.37, -.28, 'talla2_b', atras=False); h.losa(rect(-.25, 6.52, .25, 7.1), -.34, -.26, 'talla_b', atras=False); h.losa(rect(-.23, 12.92, .23, 13.78), -.35, -.26, 'talla_b', atras=False)
        with h.en(0, -.2, 0, -45): consola(h)

def pinon(h):
    """El remate del centro: nicho de la Virgen, arco con escudo, reloj entre roleos, la mascarita y el monograma de fierro."""
    m = 'torre_b'; R = [(2.4, 19.1), (2.34, 19.6), (2.3, 20.3), (2.22, 21.), (2.05, 21.4), (1.9, 21.75), (1.66, 22.2), (1.45, 22.5), (1.2, 22.75), (1.02, 23.05), (.86, 23.45), (.72, 23.8), (.54, 24.1), (.5, 24.35), (.5, 24.9)]; C = [(-2.4, 13.9), (2.4, 13.9)] + R + [(-x, z) for x, z in R[::-1]]
    with h.en(0, .16): h.losa(C, 0, .95, m); h.moldura([(x, 0, z) for x, z in R[3:]], (0, -1, 0), [(-.14, 0), (-.14, .1), (0, .13), (.05, .1), (.05, 0)], 'moldura_b'); h.moldura([(-x, 0, z) for x, z in R[3:][::-1]], (0, -1, 0), [(-.14, 0), (-.14, .1), (0, .13), (.05, .1), (.05, 0)], 'moldura_b')
    # arco rebajado con su tímpano claro, sobre dos pilastras
    c, r0 = 17.96, 2.2; A = lambda r, a0=27.5, n=20: [(r * cos(radians(a0 + (180 - 2 * a0) * k / n)), .16, c + r * sin(radians(a0 + (180 - 2 * a0) * k / n))) for k in range(n + 1)]
    h.plano([(-1.95, .13, 13.9), (1.95, .13, 13.9)] + [(x, .13, z) for x, _, z in A(2.24, 29.8)], 'sillar_b'); h.moldura(A(r0), (0, -1, 0), [(0, 0), (0, .16), (.09, .2), (.14, .16), (.26, .26), (.38, .33), (.46, .33), (.47, 0)], 'moldura_b')
    for s in (-1, 1):
        a, b = sorted((s * 1.9, s * 2.42)); h.caja(a, -.1, 13.9, b, .16, 18.78, 'sillar_b'); h.losa(rect(a + .06, 17.55, b - .06, 18.7), -.15, -.08, 'talla2_b', atras=False); faja(h, [(a, .16), (a, -.1), (b, -.1), (b, .16)], [(0, 18.7), (.06, 18.75), (.06, 18.84), (.02, 18.88), (.02, 18.96), (.12, 19.02), (.12, 19.12), (0, 19.14)], 'moldura_b', 'moldura_b')
        # pilastras del nicho y sus pedestales
        a, b = sorted((s * .76, s * 1.12)); h.caja(a, -.2, 14.95, b, .13, 17.4, 'fuste_b'); h.losa(rect(a + .03, 15., b - .03, 17.36), -.25, -.18, 'talla2_b', atras=False); faja(h, [(a, .13), (a, -.2), (b, -.2), (b, .13)], [(0, 17.32), (.07, 17.38), (.07, 17.48), (0, 17.52)], 'moldura_b'); faja(h, [(a - .06, .13), (a - .06, -.32), (b + .06, -.32), (b + .06, .13)], [(.05, 13.9), (.05, 14.1), (0, 14.16), (0, 14.7), (.07, 14.8), (.07, 14.94)], 'moldura_b', 'moldura_b'); h.losa(rect(a, 14.2, b, 14.68), -.36, -.3, 'talla2_b', atras=False)
        # roleos de los hombros
        g = lambda cx, cz, r, a0, a1, n: [(cx + r * cos(radians(a0 + (a1 - a0) * k / n)), cz + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]; Q = [(2.36, 16.6), (3.6, 16.6)] + g(3.34, 17.04, .44, -50, 135, 9) + [(2.86, 17.42), (2.74, 17.62), (2.76, 17.8)] + g(2.96, 18.1, .35, -120, 125, 10) + [(2.5, 18.5), (2.36, 18.5)]
        h.losa(Q if s > 0 else [(-x, z) for x, z in Q[::-1]], .05, .62, 'remate_b')
        with h.en(0, .05): espiral(h, s * 3.34, 17.04, .38, 0, 90, -s, 1.6, grueso=.11); espiral(h, s * 2.96, 18.1, .31, 0, -90, s, 1.6, grueso=.12); hojarasca(h, s * 3.34, 17.04, .2, .18, -.03, 6, 'remate_b', 91, .1); hojarasca(h, s * 2.62, 17.25, .12, .4, -.0, 5, 'remate_b', 92, .1)
        with h.en(0, .16):   # follaje, querubines y roleos de la orilla: rompen la silueta
            hojarasca(h, s * 2.2, 20.05, .16, .8, -.1, 12, 'remate_b', 93, .15); h.bola(s * 2.2, -.12, 20.9, .16, 'estatua_b', 10, 6); [h.bulto(s * (2.2 - .16 * k), -.08, 21.3 + .12 * k, .13, .1, .26, 'remate_b', 7, 4) for k in range(3)]; espiral(h, s * 1.82, 20.5, .3, -.02, 90, -s, 1.6, grueso=.12); hojarasca(h, s * 1.82, 20.5, .12, .12, -.05, 5, 'remate_b', 94, .09)
            for x, z, r, d in ((1.5, 22.5, .3, 1), (1.18, 23.0, .24, 1), (.96, 23.42, .21, 1), (.79, 23.82, .18, 1)): h.torno([(r * .98, 0), (r * .98, .5)], 'remate_b', n=12) if False else h.losa([(s * x + r * cos(q), z + r * sin(q)) for q in [2 * pi * k / 12 for k in range(12)]], -.06, .5, 'remate_b'); espiral(h, s * x, z, r * .92, -.06, 90, -s * d, 1.6, grueso=.13, n=14)
            # los roleos alrededor del reloj y la cinta en A que sube a la mascarita
            espiral(h, s * .44, 21.07, .25, -.02, 90, s, 1.5, grueso=.14); h.tubo([(s * .02, -.05, 20.78), (s * .2, -.07, 20.92), (s * .36, -.05, 21.3)], .05, 'moldura_b', 5); espiral(h, s * .8, 22.64, .19, -.02, -90, -s, 1.5, grueso=.14); h.tubo([(s * .66, -.05, 21.3), (s * .98, -.07, 21.45), (s * 1.12, -.07, 21.75), (s * 1.0, -.07, 22.1), (s * .94, -.05, 22.4)], .055, 'moldura_b', 5); h.tubo([(s * .22, -.1, 24.35), (s * .4, -.1, 23.85), (s * .72, -.1, 23.3), (s * 1.08, -.08, 22.9)], .065, 'moldura_b', 5); espiral(h, s * .26, 24.68, .23, -.3, 90, -s, 1.4, 'moldura_b', .16, 14)
    h.caja(-.76, -.02, 13.9, .76, .13, 17.5, 'sillar_b')
    with h.en(0, -.02): h.moldura([(a, 0, b) for a, b in vano('arco', 0, 14.95, .92, 2.05, 14)[1:]] + [(-.46, 0, 14.95)], (0, -1, 0), [(0, 0), (0, .12), (.08, .15), (.14, .08), (.2, .1), (.2, 0)], 'moldura_b'); h.plano([(a, -.012, b) for a, b in vano('arco', 0, 14.95, .92, 2.05, 14)], 'placa_b'); concha(h, 0, 16.5, .44, -.01, 7, .12)
    virgen(h, 0, -.24, 14.98, 1.9); h.torno([(.03, 14.1), (.2, 14.25), (.36, 14.6), (.45, 14.8), (.45, 14.98)], 'moldura_b', 0, -.18, n=14); h.tapa(circulo(0, -.18, .45, 14), 14.98, 'moldura_b')
    faja(h, [(-1.2, .13), (-1.2, -.22), (-.7, -.22), (-.7, -.1), (.7, -.1), (.7, -.22), (1.2, -.22), (1.2, .13)], [(0, 17.45), (.05, 17.5), (.05, 17.62), (.0, 17.64), (0, 17.8), (.1, 17.88), (.24, 18.), (.26, 18.18), (0, 18.22)], 'moldura_b', 'moldura_b')
    # escudo con corona
    with h.en(0, .13): h.bulto(0, -.03, 18.95, .5, .16, .6, 'remate_b', 14, 6); h.losa([(-.27, 18.75), (0, 18.5), (.27, 18.75), (.27, 19.24), (-.27, 19.24)], -.24, -.08, 'fuste_b', atras=False); h.caja(-.045, -.29, 18.64, .045, -.23, 19.18, 'moldura_b'); h.caja(-.18, -.29, 18.92, .18, -.23, 19.01, 'moldura_b'); hojarasca(h, 0, 18.95, .56, .6, -.05, 15, 'remate_b', 9, .13); [espiral(h, s * .5, 19.2, .15, -.08, 90, -s, 1.4, grueso=.16, n=10) for s in (-1, 1)]; h.torno([(.24, 19.42), (.3, 19.5), (.27, 19.58), (.36, 19.8), (.3, 19.86)], 'remate_b', 0, -.05, n=14, a=(pi, 2 * pi)); [h.bulto(x, -.24 + abs(x) * .5, 19.93, .075, .07, .12, 'remate_b', 7, 4) for x in (-.3, -.15, 0, .15, .3)]
    with h.en(0, .16):
        with h.fino(1.8): h.disco(0, -.1, 22.18, .56, 'reloj_b')
        h.moldura([(.55 * cos(t), 0, 22.18 + .55 * sin(t)) for t in [2 * pi * k / 28 for k in range(28)]], (0, -1, 0), [(0, .08), (0, .17), (.07, .2), (.12, .1), (.12, 0)], 'moldura_b', cerrada=True); h.repite(lambda: h.bulto(0, -.08, 0, .065, .08, .065, 'moldura_b', 6, 3), [(.74 * cos(t), 0, 22.18 + .74 * sin(t)) for t in [2 * pi * k / 18 for k in range(18)]]); h.bulto(0, -.06, 23.1, .3, .12, .16, 'remate_b', 10, 4); hojarasca(h, 0, 23.42, .24, .2, -.06, 9, 'remate_b', 95, .11); h.bulto(0, -.06, 23.7, .08, .08, .14, 'remate_b', 6, 4)
        h.bulto(0, .3, 24.66, .6, .62, .56, 'remate_b', 16, 8); h.torno([(.46, 24.95), (.44, 25.12), (.33, 25.32), (.16, 25.44), (0, 25.47)], 'moldura_b', 0, .3, n=16)
        h.caja(-1.15, .95, 19., 1.15, 2.2, 23.2, 'caseta_b', 'techo_b')   # la caseta del reloj, atrás
    h.tubo([(0, .46, 25.4), (0, .46, 25.95)], .025, 'hierro', 5); E = [(.62 * cos(t), .46, 26.3 + .42 * sin(t)) for t in [2 * pi * k / 24 for k in range(25)]]; h.tubo(E, .018, 'hierro', 4, False); [h.tubo(p, .02, 'hierro', 4) for p in ([(-.34, .46, 26.1), (-.2, .46, 26.52), (0, .46, 26.14), (.2, .46, 26.52), (.34, .46, 26.1)], [(-.16, .46, 26.08), (0, .46, 26.62), (.16, .46, 26.08)])]; h.repite(lambda: h.bola(0, 0, -.05, .05, 'hierro', 5, 3), [(.78 * cos(t), .46, 26.3 + .55 * sin(t)) for t in [2 * pi * k / 12 for k in range(12)]])

def _octo(a, b): return [(-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b)]
def esquinas(o, u, v, d):
    """Camino del octágono con un resalte de d en cada esquina: u metros sobre los lados del frente y v sobre los chaflanes."""
    n = len(o); L = []
    for i in range(n):
        a, b = o[i], o[(i + 1) % n]; l = hypot(b[0] - a[0], b[1] - a[1]); L.append(((b[0] - a[0]) / l, (b[1] - a[1]) / l, l))
    c = []
    for i in range(n):
        (tx, ty, _), (sx, sy, _) = L[i - 1], L[i]; x, y = o[i]; w0, w1 = (u, v) if i % 2 else (v, u); n0, n1 = (ty, -tx), (sy, -sx); e = d / (1 + n0[0] * n1[0] + n0[1] * n1[1])
        c += [(x - tx * w0, y - ty * w0), (x - tx * w0 + n0[0] * d, y - ty * w0 + n0[1] * d), (x + (n0[0] + n1[0]) * e, y + (n0[1] + n1[1]) * e), (x + sx * w1 + n1[0] * d, y + sy * w1 + n1[1] * d), (x + sx * w1, y + sy * w1)]
    return c
def COR(z, v, k=1.): return [(0, z), (.04, z + .02), (.04, z + .09), (.09, z + .11), (.09, z + .17 * k), (.14, z + .2 * k), (.18, z + .27 * k), (v * .6, z + .33 * k), (v * .64, z + .4 * k), (v * .92, z + .43 * k), (v * .92, z + .5 * k), (v, z + .53 * k), (v, z + .61 * k), (0, z + .68 * k)]
def cartela(h, x, z, y, semilla):
    """Cartela de hojas con una cruz, en los chaflanes de las torres."""
    h.bulto(x, y - .03, z, .27, .13, .34, 'remate_b', 12, 5); h.caja(x - .035, y - .2, z - .2, x + .035, y - .1, z + .2, 'fuste_b'); h.caja(x - .14, y - .2, z - .01, x + .14, y - .1, z + .06, 'fuste_b'); hojarasca(h, x, z, .52, .68, y, 17, 'remate_b', semilla, .17); hojarasca(h, x, z + .1, .34, .45, y - .05, 9, 'remate_b', semilla + 1, .12)
def torre(h, s):
    """Los tres cuerpos de una torre; el origen, en su eje."""
    # primero: arcos con campana en los lados del frente, urnas en nicho en los chaflanes
    a, b = 3.18, 1.94; o = _octo(a, b); z0, z1 = 16.6, 22.2
    for i in range(8):
        with h.frente(o[i], o[(i + 1) % 8]) as L:
            q = L / 2
            if i % 2 == 0:
                v = vano('arco', 0, 17.12, 1.56, 3.22, 14); h.losa([(-q, z0), (q, z0), (q, z1), (-q, z1)], 0, .8, 'torre_b', huecos=[v], canto='torre_b'); ar = [(.78 * cos(t), 0, 19.56 + .78 * sin(t)) for t in np.linspace(0, pi, 15)]; h.moldura(ar, (0, -1, 0), [(0, 0), (0, .1), (.1, .14), (.14, .07), (.26, .1), (.3, 0)], 'moldura_b')
                for d in (-1, 1):
                    x0, x1 = sorted((d * (q - .06), d * (q - .72))); h.caja(x0, -.15, z0, x1, 0, z1, 'cantera_b'); faja(h, [(x0, 0), (x0, -.15), (x1, -.15), (x1, 0)], [(0, 19.94), (.05, 19.98), (.05, 20.08), (.14, 20.2), (.16, 20.34), (0, 20.38)], 'moldura_b')
                    hojarasca(h, d * .82, 20.72, .34, .42, .0, 11, 'moldura_b', i + 11 + 3 * d, .17); hojarasca(h, d * .4, 21.25, .28, .26, .0, 7, 'moldura_b', i + 71 + 3 * d, .14); hojarasca(h, d * .6, 21.9, .5, .12, .0, 6, 'moldura_b', i + 91 + 3 * d, .1)
                h.caja(-.15, -.3, 20.32, .15, 0, 21.6, 'moldura_b', base='moldura_b'); faja(h, [(-q + .72, 0), (q - .72, 0)], [(0, 21.62), (.04, 21.65), (.04, 21.72), (0, 21.75)], 'moldura_b')
                # campana con su yugo de madera pintada
                h.torno([(.46, 0), (.42, .08), (.31, .34), (.26, .66), (.18, .82), (.05, .9), (0, .91)], 'campana_b', 0, 1.0, 17.75, n=14); Y = [(.56, 18.62), (.56, 18.8), (.42, 18.88), (.52, 19.0), (.5, 19.14), (.36, 19.2), (.36, 19.34), (.25, 19.4), (.27, 19.54), (.15, 19.62), (.1, 19.76), (0, 19.8)]; h.losa(Y + [(-u, w) for u, w in Y[-2::-1]], .88, 1.12, 'yugo_b'); [h.caja(-u, .86, w, u, 1.14, w + .05, 'hierro', base='hierro') for u, w in ((.44, 18.74), (.42, 19.05), (.28, 19.32))]; h.caja(-.95, .95, 18.92, .95, 1.05, 19.04, 'hierro', base='hierro')
            else:
                w = .84; v = vano('arco', 0, 18.0, w, 1.95, 12); h.losa([(-q, z0), (q, z0), (q, z1), (-q, z1)], 0, .5, 'torre_b', huecos=[v], canto='torre_b', atras=False); h.plano([(x, .46, z) for x, z in v], 'torre_b'); nicho(h, 0, 18., 19.95, w, .44); faja(h, [(-.3, .3), (-.3, -.22), (.3, -.22), (.3, .3)], [(-.2, 17.0), (-.12, 17.15), (.0, 17.45), (.05, 17.6), (.05, 17.78), (-.02, 17.86)], 'moldura_b', 'moldura_b'); jarra(h, 0, -.02, 17.84)
                [h.caja(min(d * q, d * (q - .22)), -.08, z0, max(d * q, d * (q - .22)), 0, 20.1, 'cantera_b') for d in (-1, 1)]; cartela(h, 0, 20.95, 0, i + 21); faja(h, [(-q, 0), (q, 0)], [(0, 21.84), (.04, 21.87), (.04, 21.94), (0, 21.97)], 'moldura_b')
    h.tapa(_octo(a - .5, b - .3), 17.1, 'negro'); h.tapa(_octo(a - .5, b - .3), 22.1, 'negro', abajo=True); h.barrido(esquinas(o, .78, .26, .1), COR(22.2, .46), 'moldura_b'); h.tapa([(x * 1.06, y * 1.06) for x, y in o], 22.82, 'moldura_b')
    # segundo: pilastras de ondas junto a cada arco y dos delgadas en los chaflanes
    a, b = 2.86, 1.62; o = _octo(a, b); z0, z1 = 22.8, 27.74
    for i in range(8):
        with h.frente(o[i], o[(i + 1) % 8]) as L:
            q = L / 2
            if i % 2 == 0:
                v = vano('arco', 0, 22.95, 1.16, 3.5, 14); h.losa([(-q, z0), (q, z0), (q, z1), (-q, z1)], 0, .7, 'torre_b', huecos=[v], canto='torre_b'); ar = [(.58 * cos(t), 0, 25.87 + .58 * sin(t)) for t in np.linspace(0, pi, 13)]; h.moldura(ar, (0, -1, 0), [(0, 0), (0, .08), (.08, .12), (.13, .05), (.24, .08), (.27, 0)], 'moldura_b'); X = (-1.2, 1.2); w = .23
                for d in (-1, 1): h.caja(*sorted((d * .58, d * .9))[:1], -.06, 22.8, max(d * .58, d * .9), 0, 25.6, 'cantera_b'); x0, x1 = sorted((d * .56, d * .94)); faja(h, [(x0, 0), (x0, -.06), (x1, -.06), (x1, 0)], [(0, 25.6), (.08, 25.68), (.08, 25.8), (0, 25.84)], 'moldura_b')
                [hojarasca(h, d * .42, 26.72, .32, .2, 0., 8, semilla=i + 31 + d, r=.13) for d in (-1, 1)]; h.bulto(0, -.06, 26.72, .12, .14, .26, 'moldura_b', 7, 4); h.caja(-.58, .3, 25.7, .58, .42, 25.82, 'tronco', base='tronco')
            else: h.losa([(-q, z0), (q, z0), (q, z1), (-q, z1)], 0, .5, 'torre_b', atras=False); X = (-.45, .45); w = .16; faja(h, [(-.72, 0), (-.72, -.12), (.72, -.12), (.72, 0)], PED(22.8, 23.95, .05), 'torre_b', 'moldura_b'); h.losa(rect(-.32, 23.24, .32, 23.72), -.16, -.1, 'talla_b', atras=False)
            for x in X:
                if i % 2 == 0: faja(h, [(x - w - .05, 0), (x - w - .05, -.18), (x + w + .05, -.18), (x + w + .05, 0)], PED(22.8, 23.95, .05), 'torre_b', 'moldura_b'); h.losa(rect(x - .15, 23.26, x + .15, 23.7), -.22, -.15, 'talla2_b', atras=False)
                h.caja(x - w - .03, -.17, 23.95, x + w + .03, 0, 24.1, 'moldura_b'); h.caja(x - w, -.13, 24.1, x + w, 0, 25.05, 'rombos_b'); h.caja(x - w - .02, -.15, 25.05, x + w + .02, 0, 25.13, 'moldura_b', base='moldura_b'); h.caja(x - w, -.12, 25.13, x + w, 0, 26.75, 'ondas_b'); h.caja(x - w - .02, -.16, 26.75, x + w + .02, 0, 27.1, 'talla2_b', base='talla2_b'); h.caja(x - w - .06, -.2, 27.1, x + w + .06, 0, 27.2, 'moldura_b', base='moldura_b')
            faja(h, [(-q, 0), (q, 0)], [(0, 27.22), (.05, 27.25), (.05, 27.33), (0, 27.36)], 'moldura_b'); hojarasca(h, 0, 27.53, q * .7, .1, .0, 7, semilla=i + 36, r=.09)
    h.tapa(_octo(a - .4, b - .25), 27.6, 'negro', abajo=True); h.barrido(esquinas(o, .74, .24, .1), COR(27.72, .38), 'moldura_b'); h.tapa([(x * 1.06, y * 1.06) for x, y in o], 28.36, 'moldura_b')
    # tercero: ocho arcos con columnillas en las esquinas
    a, b = 2.66, 1.2; o = _octo(a, b); z0, z1 = 28.35, 32.85
    for i in range(8):
        with h.frente(o[i], o[(i + 1) % 8]) as L:
            q = L / 2; v = vano('arco', 0, 28.8, .86, 2.5, 12); h.losa([(-q, z0), (q, z0), (q, z1), (-q, z1)], 0, .55, 'torre_b', huecos=[v], canto='torre_b'); ar = [(.43 * cos(t), 0, 30.87 + .43 * sin(t)) for t in np.linspace(0, pi, 11)]; h.moldura(ar, (0, -1, 0), [(0, 0), (0, .07), (.07, .1), (.13, .06), (.13, 0)], 'moldura_b'); [h.caja(min(d * .43, d * .66), -.06, 28.8, max(d * .43, d * .66), 0, 30.72, 'cantera_b') for d in (-1, 1)]; [h.caja(min(d * .4, d * .7), -.1, 30.72, max(d * .4, d * .7), 0, 30.86, 'moldura_b', base='moldura_b') for d in (-1, 1)]
            hojarasca(h, 0, 31.72, .62, .2, 0., 12, semilla=i + 41, r=.14); faja(h, [(-q, 0), (q, 0)], [(0, 32.02), (.05, 32.05), (.05, 32.13), (0, 32.16)], 'moldura_b'); hojarasca(h, 0, 32.45, .68, .14, 0., 11, semilla=i + 45, r=.12)
    for i, (x, y) in enumerate(o):
        g = atan2(y, x) * 180 / pi + 90
        with h.en(x, y, 0, g): h.caja(-.24, -.24, 28.35, .24, .2, 28.8, 'moldura_b'); h.caja(-.19, -.2, 28.8, .19, .2, 29.75, 'torre_b'); h.caja(-.25, -.27, 29.75, .25, .2, 29.93, 'moldura_b', base='moldura_b'); h.torno([(.16, 29.93), (.16, 30.02), (.115, 30.08), (.13, 30.5), (.115, 30.56), (.105, 31.6), (.13, 31.66), (.17, 31.95)], 'fuste_b', 0, -.09, n=8); h.caja(-.2, -.28, 31.95, .2, .2, 32.1, 'moldura_b', base='moldura_b'); h.caja(-.15, -.2, 32.1, .15, .2, 32.75, 'fuste_b')
    h.tapa(_octo(a - .4, b - .2), 28.8, 'moldura_b'); h.tapa(_octo(a - .4, b - .2), 32.4, 'negro', abajo=True); h.barrido(esquinas(o, .36, .36, .1), COR(32.78, .38, .95), 'moldura_b'); h.tapa([(x * 1.06, y * 1.06) for x, y in o], 33.4, 'moldura_b')
    # banda de arquillos, cresta de hojas, urnas y la media naranja de gajos
    a, b = 2.46, 1.05; o = _octo(a, b); h.barrido(o, [(0, 33.35), (.05, 33.42), (.05, 33.5), (0, 33.54), (0, 34.1), (.08, 34.16), (.14, 34.3), (.14, 34.38), (-.3, 34.42)], 'torre_b')
    for i in range(8):
        with h.frente(o[i], o[(i + 1) % 8]) as L:
            n = 4 if L > 2 else 3; h.repite(lambda: h.moldura([(.17 * cos(t), 0, .17 * sin(t)) for t in np.linspace(pi, 2 * pi, 7)], (0, -1, 0), [(0, 0), (0, .05), (.05, .05), (.05, 0)], 'moldura_b'), [((k - (n - 1) / 2) * L / n, 0, 33.98) for k in range(n)]); hojarasca(h, 0, 34.72, L / 2 - .12, .3, .2, 13, 'remate_b', semilla=i + 51, r=.19)
        urna(h, o[i][0] * .99, o[i][1] * .99, 34.36, 1.15, 'remate_b', 6)
    n = 20; A = [2 * pi * k / (6 * n) for k in range(6 * n + 1)]; F = []
    for r, z in ((2.36, 34.4), (2.47, 35.1), (2.48, 35.7), (2.38, 36.25), (2.14, 36.8), (1.78, 37.28), (1.34, 37.65), (.92, 37.88), (.55, 38.)): F.append([(r * (.93 + .07 * abs(sin(n * t / 2)) ** .55) * cos(t), r * (.93 + .07 * abs(sin(n * t / 2)) ** .55) * sin(t), z) for t in A])
    h.malla(F, 'domo_b', cerrada=True); h.torno([(.62, 37.92), (.62, 38.04), (.5, 38.1), (.46, 38.16), (.46, 39.0), (.5, 39.06), (.62, 39.16), (.64, 39.26), (.5, 39.3), (.46, 39.45), (.3, 39.68), (.1, 39.8), (.08, 39.86)], 'moldura_b', n=16); h.repite(lambda: h.torno([(.055, 0), (.055, .84)], 'fuste_b', n=6), [(.5 * cos(t), .5 * sin(t), 38.16) for t in [2 * pi * (k + .5) / 8 for k in range(8)]]); h.bola(0, 0, 39.82, .15, 'hierro', 10, 6); h.cruz(0, 0, 40.1, 2.12, 'hierro', 0, .018, .26)
    [h.tubo([(d * .3, 0, 41.14), (d * .16, 0, 41.36), (0, 0, 41.52)], .02, 'hierro', 4) for d in (-1, 1)]; [h.tubo([(d * .3, 0, 41.4), (d * .16, 0, 41.2), (0, 0, 41.04)], .02, 'hierro', 4) for d in (-1, 1)]
def balcon(h):
    """El balcón volado del frente de cada torre: losa delgada sobre una ménsula de hojas y barandal panzón de fierro."""
    P = [(1.86 * sin(t), -.05 - 1.12 * cos(t) ** .7) for t in np.linspace(-pi / 2 + .001, pi / 2 - .001, 21)]; Q = [(x * .56, y * .72) for x, y in P]
    with h.en(0, -3.5):
        h.barrido(P, [(-.5, 16.72), (-.3, 16.76), (-.22, 16.84), (-.06, 16.88), (0, 16.95), (0, 17.05), (-.05, 17.1)], 'moldura_b', cerrado=False, tapas=False); h.tapa(P, 17.1, 'moldura_b'); h.barrido(Q, [(-.72, 15.62), (-.6, 15.75), (-.42, 15.95), (-.36, 16.2), (-.12, 16.4), (0, 16.62), (0, 16.78)], 'remate_b', cerrado=False, tapas=False); hojarasca(h, 0, 16.32, .8, .32, -.62, 12, 'remate_b', 61, .22); hojarasca(h, 0, 15.95, .4, .22, -.3, 7, 'remate_b', 62, .16)
        for s in (-1, 1): h.losa([(s * 1.42 + .24 * cos(k * pi / 6), 16.5 + .24 * sin(k * pi / 6)) for k in range(12)], -.42, .1, 'remate_b'); espiral(h, s * 1.42, 16.5, .23, -.42, 90, -s, 1.6, grueso=.16, n=12); hojarasca(h, s * 1.08, 16.42, .2, .2, -.2, 5, 'remate_b', 63, .14)
        B = lambda t, k: (1.84 * sin(t) * k, -.05 - 1.1 * cos(t) ** .7 * k); [h.tubo([(*B(t, 1.), 17.12 + z) for t in np.linspace(-1.53, 1.53, 17)], .024, 'hierro', 4) for z in (.1, .98)]; h.repite(lambda: h.tubo([(0, 0, 0), (0, -.13, .3), (0, -.1, .55), (0, 0, .86)], .013, 'hierro', 3, False), [(*B(t, 1.), 17.22) for t in np.linspace(-1.5, 1.5, 21)])
        for t in np.linspace(-1.25, 1.25, 6): x, y = B(t, 1.07); a = atan2(1.1 * sin(t), 1.84 * cos(t)); h.tubo([(x + r * cos(w) * cos(a), y + r * cos(w) * sin(a), 17.6 + r * sin(w)) for r, w in ((.17, 0), (.19, 1.2), (.18, 2.4), (.16, 3.6), (.12, 4.8), (.07, 6.))], .013, 'hierro', 3, False)
def nave(h):
    """El templo detrás de la fachada: muros de piedra café, bóvedas, el tambor blanco con su cúpula de greca y el cupulín rojo."""
    m = 'muro_b'; CR = lambda z: [(0, z - .55), (.1, z - .45), (.16, z - .3), (.42, z - .12), (.44, z), (-.4, z + .05)]
    h.prisma(rect(-7.4, 7.4, 7.4, 13.2), 9, 15.5, m, 'techo_b'); P = [(-15, 13.2), (15, 13.2), (15, 34.6), (7.6, 34.6), (7.6, 56.3), (-7.6, 56.3), (-7.6, 34.6), (-15, 34.6)]; h.prisma(P, 9, 15.6, m, 'techo_b'); h.barrido(P, CR(15.75), 'moldura_b')
    for y in (18.6, 24., 29.4): [h.caja(*sorted((s * 14.9, s * 15.5))[:1], y - .5, 9, max(s * 14.9, s * 15.5), y + .5, 14.6, m) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (39.5, 45., 50.5):
            with h.en(s * 7.6, y, 0, 90 * s): h.plano([(-.75, -.02, 11.6), (.75, -.02, 11.6), (.75, -.02, 13.9), (-.75, -.02, 13.9)], 'ventana'); h.moldura([(-.75, 0, 11.6), (.75, 0, 11.6), (.75, 0, 13.9), (-.75, 0, 13.9)], (0, -1, 0), [(0, 0), (0, .12), (.22, .12), (.22, 0)], 'moldura_b', cerrada=True)
    for x, y, r, a in ((11.3, 25.9, 2.9, .8), (-11.3, 25.9, 2.9, .8), (0, 18.6, 3.6, .9), (0, 45.5, 3.6, .9), (11.3, 17.2, 2.2, .6), (-11.3, 17.2, 2.2, .6)): h.torno([(r, 0), (r * .96, a * .3), (r * .75, a * .68), (r * .4, a * .93), (0, a)], 'cal2_b', x, y, 15.66, n=24)
    # tambor octagonal
    with h.en(0, 32., 0):
        a = 5.55; o = regular(0, 0, a, 8); h.prisma(regular(0, 0, a + .25, 8), 15.6, 17.0, 'tambor_b', 'tambor_b')
        for i in range(8):
            with h.frente(o[i], o[(i + 1) % 8]) as L:
                q = L / 2; c = bisel(-.56, 17.55, .56, 19.6, .26); h.losa([(-q, 16.6), (q, 16.6), (q, 21.2), (-q, 21.2)], 0, .5, 'tambor_b', huecos=[c], atras=False); h.plano([(x, .42, z) for x, z in c], 'ventana'); h.moldura([(x, 0, z) for x, z in c], (0, -1, 0), [(0, 0), (0, .06), (.3, .06), (.36, .0)], 'cal_b', cerrada=True); h.caja(-.03, .3, 17.55, .03, .36, 19.6, 'hierro')
                for d in (-1, 1): x0, x1 = sorted((d * (q - .02), d * (q - .62))); h.caja(x0, -.16, 16.6, x1, 0, 20.9, 'tambor_b'); h.caja(x0 - .03, -.22, 17., x1 + .03, 0, 17.5, 'tambor_b'); h.caja(x0 - .04, -.24, 20.5, x1 + .04, 0, 20.72, 'tambor_b', base='tambor_b')
        h.barrido(o, [(0, 20.75), (.2, 20.85), (.22, 21.05), (.34, 21.15), (.36, 21.3), (.62, 21.4), (.62, 21.55), (.1, 21.62)], 'tambor_b'); h.tapa(regular(0, 0, a + .1, 8), 21.6, 'remate_b')
        p = [(5.02, 21.6), (4.98, 22.), (4.78, 22.7), (4.4, 23.4), (3.85, 24.1), (3.1, 24.75), (2.2, 25.3), (1.5, 25.6)]; l = [0]
        for (r0, a0), (r1, a1) in zip(p, p[1:]): l.append(l[-1] + hypot(r1 - r0, a1 - a0))
        fz = lambda z: float(np.interp(z, [q[1] for q in p], l)) / l[-1]
        with h.fino(1.5): h.torno(p, 'greca_b', n=48, m=lambda t, r, z: (t / 2 / pi * 8, fz(z)))
        h.torno([(1.66, 25.5), (1.66, 26.35), (1.78, 26.42), (1.78, 26.6), (1.46, 26.66)], 'fuste_b', n=16); h.torno([(1.05, 26.6), (1.05, 29.2)], 'ventana', n=16)
        for i in range(8):
            t = 2 * pi * i / 8
            with h.en(1.12 * cos(t), 1.12 * sin(t), 0, t * 180 / pi + 90): h.losa([(-.52, 26.6), (-.26, 26.6), (-.26, 28.3)] + arco(0, 28.3, .26, pi, 0, 8)[1:-1] + [(.26, 28.3), (.26, 26.6), (.52, 26.6), (.52, 29.3), (-.52, 29.3)], -.12, .14, 'tambor_b', atras=False)
            t += pi / 8; h.torno([(.17, 26.6), (.17, 26.8), (.12, 26.86), (.11, 28.85), (.17, 28.95), (.17, 29.2)], 'tambor_b', 1.27 * cos(t), 1.27 * sin(t), n=7)
        h.torno([(1.42, 29.1), (1.46, 29.25), (1.6, 29.5), (1.66, 29.62), (1.66, 29.74), (1.3, 29.84), (1.36, 30.), (1.36, 30.3), (1.24, 30.8), (.96, 31.2), (.52, 31.45), (.34, 31.5), (.34, 32.5), (.42, 32.6), (.3, 32.78), (.08, 32.86)], 'tambor_b', n=20); h.cruz(0, 0, 32.8, 1.75, 'hierro', 0, .022, .28)
    # el cupulín rojo con su espadaña
    with h.en(12., 30.6): h.torno([(2.5, 15.65), (1.15, 16.5)], 'rojizo_b', n=8, suave=False); h.torno([(.95, 16.4), (.95, 17.85), (1.25, 17.95), (1.25, 18.1), (1., 18.14)], 'remate_b', n=8, suave=False); [h.plano([(1.0 * cos(t) - .2 * u * sin(t), 1. * sin(t) + .2 * u * cos(t), z) for u, z in ((-1, 16.8), (1, 16.8), (1, 17.6), (-1, 17.6))], 'negro') for t in [2 * pi * (k + .5) / 8 for k in range(8)]]; h.torno([(1.02, 18.12), (.98, 18.45), (.76, 18.8), (.4, 19.05), (.1, 19.12), (.08, 19.3), (0, 19.45)], 'rojo_b', n=16)
    with h.en(12.4, 26.2): v = vano('arco', 0, 16.4, .8, 1.5, 10); h.losa([(-.85, 15.6), (.85, 15.6), (.85, 17.7)] + arco(0, 17.7, .85, 0, pi, 12)[1:-1] + [(-.85, 17.7)], 0, .6, 'muro_b', huecos=[v]); h.torno([(.28, 0), (.24, .1), (.16, .4), (.03, .52)], 'bronce', 0, .3, 16.95, n=10)

def ala(h, s):
    """Una de las alas: nueve arcos abajo, ventanas entre pilastras arriba, pretil con remates de punta."""
    with h.en(0, 0, 0, 0, 1, s < 0):
        x0, x1 = 12.4, 49.1; ar = [vano('arco', 14.4 + 4 * k, .3, 3.24, 4.52, 18) for k in range(9)]; h.losa([(x0, 0), (x1, 0), (x1, 5.62), (x0, 5.62)], 0, .82, 'arcada_b', huecos=[q[:] for q in ar], canto='arcada_b')
        for k in range(9): c = 14.4 + 4 * k; h.moldura([(c + 1.62, 0, 3.19), *((c + 1.62 * cos(t), 0, 3.2 + 1.62 * sin(t)) for t in np.linspace(0, pi, 17)), (c - 1.62, 0, 3.19)], (0, -1, 0), [(0, 0), (0, .04), (.38, .04), (.38, 0)], 'arcada_b')   # baja derecha y entra un centímetro en la repisa
        for k in range(9): x = 16.4 + 4 * k; faja(h, [(x - .38, .82), (x - .38, 0), (x + .38, 0), (x + .38, .82)][1:3], [(0, 0), (.08, 0), (.08, .62), (0, .7)], 'arcada_b'); [h.caja(x + d * .38 - .06, -.07, 2.98, x + d * .38 + .06, .86, 3.2, 'arcada_b', base='arcada_b') for d in (-1, 1)]; h.caja(x - .32, -.07, 2.98, x + .32, 0, 3.2, 'arcada_b', base='arcada_b')   # entre las dos de los lados, sin encimarse
        h.barrido([(x0, 0), (x1, 0)], [(0, 5.56), (.1, 5.6), (.14, 5.7), (.14, 5.8), (0, 5.84)], 'moldura_b', cerrado=False)
        # adentro del portal
        h.plano([(x0, 4.6, 1.75), (x1, 4.6, 1.75), (x1, 4.6, 5.5), (x0, 4.6, 5.5)], 'cal_b'); h.plano([(x0, 4.58, 0), (x1, 4.58, 0), (x1, 4.58, 1.75), (x0, 4.58, 1.75)], 'dado_b'); h.tapa(rect(x0, .8, x1, 4.6), 5.45, 'cal_b', abajo=True); h.tapa(rect(x0, .0, x1, 4.6), .34, 'atrio_b') if s < 0 else [h.plano(q, 'atrio_b') for q in [[(x0, 0, firme(x0)), (x1, 0, firme(x1)), (x1, 4.6, firme(x1)), (x0, 4.6, firme(x0))]] + [[(a, 0, .3), (b, 0, .3), (b, 0, firme(b)), (a, 0, firme(a))] for a, b in ((c - 1.62, c + 1.62) for c in np.arange(9) * 4 + 14.4)]]
        for k in range(9):
            x = 14.4 + 4 * k
            if k % 2 == 0: h.caja(x - .72, 4.42, .34, x + .72, 4.6, 3.15, 'ala_b'); h.caja(x - .5, 4.38, .34, x + .5, 4.44, 2.9, 'puerta_b')
            else: h.caja(x - .75, 4.42, 1.2, x + .75, 4.6, 3.2, 'ala_b', base='ala_b'); h.plano([(x - .5, 4.4, 1.45), (x + .5, 4.4, 1.45), (x + .5, 4.4, 2.95), (x - .5, 4.4, 2.95)], 'ventana')
        # piso alto: tableros blancos, pilastras de piedra y ventanas
        v = [rect(14.4 + 4 * k - .5, 7.27, 14.4 + 4 * k + .5, 9.34) for k in range(9)]; h.losa([(x0, 5.7), (x1, 5.7), (x1, 11.3), (x0, 11.3)], .06, .4, 'cal_b', huecos=v, canto='ala_b', atras=False); az = np.random.default_rng(5 if s > 0 else 9)
        for k in range(9):
            x = 14.4 + 4 * k; h.plano([(x - .5, .32, 7.27), (x + .5, .32, 7.27), (x + .5, .32, 9.34), (x - .5, .32, 9.34)], 'ventana'); [h.caja(min(x + d * .03, x + d * .47), .25, 7.31, max(x + d * .03, x + d * .47), .3, 9.3, 'postigo_b') for d in (-1, 1)]; h.losa(rect(x - .89, 6.85, x + .89, 10.42), .03, .06, 'ala_b', atras=False, huecos=[rect(x - .5, 7.27, x + .5, 9.34)])
            if s > 0 and az.random() < .6: q = az.random() < .5; h.losa(rect(x - .88, 9.36, x - .1, 9.86) if q else rect(x - .88, 7.5, x - .5, 8.1), .022, .03, 'rojizo_b', atras=False)
        for k in range(9):
            x = 16.4 + 4 * k; h.caja(x - .33, 0, 5.8, x + .33, .06, 11.3, 'ala_b')
            if s > 0:
                for z in np.arange(5.95, 10.7, .58):
                    if az.random() < .34: h.losa(rect(x - .325, z, x + .325, z + .54), -.008, 0, 'rojizo_b', atras=False)
            h.tubo([(x, .2, 11.72), (x, -.55, 11.66), (x, -.95, 11.6)], [.13, .12, .09], 'ala_b', 6)   # gárgola
            h.caja(x - .28, .12, 12.45, x + .28, .68, 12.62, 'ala_b'); h.caja(x - .21, .19, 12.62, x + .21, .61, 13.38, 'ala_b'); h.caja(x - .3, .1, 13.38, x + .3, .7, 13.5, 'ala_b', base='ala_b'); h.piramide(x, .4, 13.5, .48, .62, 'ala_b')
        h.barrido([(x0, 0), (x1, 0)], [(0, 11.2), (.05, 11.24), (.05, 11.36), (0, 11.4), (0, 12.28), (.07, 12.32), (.07, 12.47), (-.42, 12.5)], 'ala_b', cerrado=False); h.barrido([(x1, .42), (x0, .42)], [(0, 11.9), (0, 12.5)], 'ala_b', cerrado=False)
def tablero(h, x, x0, x1):
    """Un tramo del piso alto: tablero blanco con su ventana de piedra; de x0 a x1, ventana en x."""
    h.losa(rect(x0, 5.7, x1, 11.3), .06, .4, 'cal_b', huecos=[rect(x - .5, 7.27, x + .5, 9.34)], canto='ala_b', atras=False); h.plano([(x - .5, .32, 7.27), (x + .5, .32, 7.27), (x + .5, .32, 9.34), (x - .5, .32, 9.34)], 'ventana'); [h.caja(min(x + d * .03, x + d * .47), .25, 7.31, max(x + d * .03, x + d * .47), .3, 9.3, 'postigo_b') for d in (-1, 1)]; h.losa(rect(x - .89, 6.85, x + .89, 10.42), .03, .06, 'ala_b', atras=False, huecos=[rect(x - .5, 7.27, x + .5, 9.34)])
def abanico_vidrio(h, w, z0, z1, y=.3):
    """Lo que tapa los arcos de la terraza: guardapolvo rojo, muro blanco y medio punto de vidrio con sus varillas."""
    r = w / 2; h.plano([(-r, y, z0), (r, y, z0), (r, y, 1.75), (-r, y, 1.75)], 'dado_b'); h.plano([(-r, y, 1.75), (r, y, 1.75), (r, y, z1), (-r, y, z1)], 'cal_b'); h.plano([(r * cos(t), y, z1 + r * sin(t)) for t in np.linspace(0, pi, 17)], 'abanico_b'); h.caja(-r, y - .06, z1 - .04, r, y, z1 + .04, 'hierro', base='hierro')
    [h.tubo([(r * .06 * cos(t), y - .03, z1 + r * .06 * sin(t)), (r * cos(t), y - .03, z1 + r * sin(t))], .018, 'hierro', 4, False) for t in np.linspace(0, pi, 10)[1:-1]]; h.tubo([(r * .5 * cos(t), y - .03, z1 + r * .5 * sin(t)) for t in np.linspace(0, pi, 11)], .016, 'hierro', 4, False)
def terraza(h, s):
    """El cuarto con azotea en la punta de cada ala: arcos tapados con abanicos de vidrio y balaustrada; arriba, el último tablero del ala."""
    with h.en(0, 0, 0, 0, 1, s < 0):
        x0, x1, y0 = 49.05, 55.5 if s > 0 else 55.1, -3.25; m = 'arcada_b'
        for a, b, w, H in (((x0, 0.), (x0, y0), 2.2, 4.3), ((x0, y0), (x1, y0), 2.7, 4.55), ((x1, y0), (x1, .4), 2.0, 4.2)):
            L = hypot(b[0] - a[0], b[1] - a[1]); h.muro(a, b, 0, 5.4, m, [dict(tipo='arco', u=L / 2, z=.35, w=w, h=H, prof=.34, marco=(.36, .05, m))])
            with h.frente(a, b): abanico_vidrio(h, w, .35, .35 + H - w / 2)
        tablero(h, 51.75, x0, x1); h.caja(x1 - .66, 0, 5.6, x1, .06, 11.3, 'ala_b'); q = x1 - .33; h.caja(q - .28, .12, 12.45, q + .28, .68, 12.62, 'ala_b'); h.caja(q - .21, .19, 12.62, q + .21, .61, 13.38, 'ala_b'); h.caja(q - .3, .1, 13.38, q + .3, .7, 13.5, 'ala_b', base='ala_b'); h.piramide(q, .4, 13.5, .48, .62, 'ala_b'); h.tubo([(q, .2, 11.72), (q, -.55, 11.66), (q, -.95, 11.6)], [.13, .12, .09], 'ala_b', 6)
        with h.frente((x1, 0), (x1, 6), u=0): [h.losa(rect(0, z, .62 if j % 2 else .36, z + .5), -.02, .0, 'ala_b', atras=False) for j, z in enumerate(np.arange(5.62, 11., .52))]
        c = [(x0, 0), (x0, y0), (x1, y0), (x1, 0)]; faja(h, c, [(0, 5.2), (.08, 5.24), (.12, 5.36), (.3, 5.46), (.3, 5.58), (0, 5.62)], 'moldura_b'); h.tapa(rect(x0, y0, x1, 0), 5.6, 'techo_b'); h.balaustrada([(x0 + .12, 0), (x0 + .12, y0 + .12), (x1 - .12, y0 + .12), (x1 - .12, 0)], 5.62, 'ala_b', h=1.2, paso=.4, poste=3.2, an=.4)
        h.barrido([(x0, 0), (x1, 0), (x1, .5)], [(0, 11.2), (.05, 11.24), (.05, 11.36), (0, 11.4), (0, 12.28), (.07, 12.32), (.07, 12.47), (-.42, 12.5)], 'ala_b', cerrado=False)
def convento(h):
    """Los cuerpos de atrás, con sus patios (planta de Overture)."""
    F = [(-55.1, .4), (-10.9, .4), (-10.9, 7.6), (-7.4, 7.6), (-7.4, 13.2), (-15, 13.2), (-15, 34.6), (-7.6, 34.6), (-7.6, 56.3), (7.6, 56.3), (7.6, 34.6), (15, 34.6), (15, 13.2), (7.4, 13.2), (7.4, 7.6), (10.9, 7.6), (10.9, .4), (55.5, .4), (55.4, 72.9), (-14.6, 72.8), (-14.7, 113.3), (-22.8, 113.3), (-22.7, 87.2), (-55.2, 87.2)]
    J = [[(-39.6, 13.4), (-19.4, 13.5), (-19.5, 39.2), (-39.8, 39.)], [(22.8, 14.), (45.1, 14.1), (45, 37.4), (22.6, 37.2)], [(28.7, 50.3), (45.1, 50.5), (45, 60.8), (28.5, 60.6)], [(-45.3, 49.4), (-19.8, 49.5), (-19.9, 59.2), (-45.4, 59.)], [(-47.3, 65), (-26.9, 65), (-26.9, 75.5), (-47.3, 75.5)], [(7.62, 58.3), (17.4, 58.3), (17.4, 61.2), (-9.8, 61.3), (-9.8, 56.32), (7.6, 56.32)]]
    h.tapa(F, 11.7, 'techo_b', J); n = len(F)
    for i in list(range(18, n)) + [n]:   # fachadas de afuera
        a, b = F[(i - 1) % n], F[i % n]; L = hypot(b[0] - a[0], b[1] - a[1]); k = max(0, int((L - 2) / 4)); u0 = (L - (k - 1) * 4) / 2; h.muro(a, b, 0, 12.4, 'cal2_b', [dict(tipo='rect', u=u0 + 4 * j, z=z, w=1.05, h=1.9, prof=.18, fondo='ventana', marco=(.26, .04, 'ala_b')) for j in range(k) for z in (1.5, 7.2)] if L > 8 else [])
    c = F[17:] + F[:1]; h.barrido(c, [(0, 11.2), (.06, 11.25), (.06, 11.4), (0, 11.44), (0, 12.3), (.08, 12.34), (.08, 12.48), (-.36, 12.5), (-.36, 11.7)], 'ala_b', cerrado=False)
    for j, q in enumerate(J):   # patios con arcos
        for i in range(len(q)):
            a, b = q[(i + 1) % len(q)], q[i]; L = hypot(b[0] - a[0], b[1] - a[1]); k = int(L / 3.7)
            h.muro(a, b, 0, 11.75, 'cal2_b', [dict(tipo='arco', u=(m + .5) * L / k, z=.05, w=2.5, h=4.3, n=8, prof=.5, fondo='negro', marco=(.3, .05, 'arcada_b')) for m in range(k)] + [dict(tipo='rect', u=(m + .5) * L / k, z=7., w=1.1, h=2.1, prof=.18, fondo='ventana', marco=(.25, .04, 'ala_b')) for m in range(k)] if L > 6 and j < 5 else [])
        h.barrido(q[::-1], [(0, 11.7), (0, 12.2), (-.3, 12.22), (-.3, 11.7)], 'ala_b')
    for x, y, a, b, z in ((-50.5, 30, 5, 9, 14.2), (-30, 44, 7, 4, 13.6), (32, 44, 8, 3.5, 13.4), (50, 60, 4, 6, 13.6)): h.prisma(rect(x - a / 2, y - b / 2, x + a / 2, y + b / 2), 11.6, z, 'cal2_b', 'techo_b')
    h.repite(lambda: h.torno([(.55, 0), (.55, .3), (.5, .55), (.3, .8), (0, .9)], 'claro', n=10), [(s * x, y, 11.7) for s in (-1, 1) for x in np.arange(16.4, 48, 4.) for y in (5.6,)])

def atrio(h):
    """El atrio hacia la plaza: portada con dos columnas jónicas, barda baja con rejas y postes con urnas (contorno: OpenStreetMap)."""
    m = 'arcada_b'; Z = .3
    with h.en(-.2, -36.6, Z):
        for s in (-1, 1):
            a, b = sorted((s * 1.5, s * 2.92)); h.muro((a, 0), (b, 0), 0, 5.95, m); h.muro((b, 0), (b, 1.7), 0, 5.95, m); h.muro((b, 1.7), (a, 1.7), 0, 5.95, m); h.muro((a, 1.7), (a, 0), 0, 5.95, m); h.barrido(rect(a, 0, b, 1.7), [(0, 0), (.1, 0), (.1, .85), (0, .95)], m)
            for y in (-.42, 2.12): h.caja(s * 2.24 - .42, y - .42, 0, s * 2.24 + .42, y + .42, .95, m); h.columna(s * 2.24, y, .95, 5.95, .29, m, 'jonico', 16); [h.torno([(.17, -.34), (.17, .34)], 'moldura_b', s * 2.24 + d * .33, y, 5.55, n=8) if False else h.bulto(s * 2.24 + d * .33, y, 5.62, .15, .36, .15, 'moldura_b', 8, 4) for d in (-1, 1)]
            a, b = sorted((s * 1.12, s * 1.5)); h.caja(a, .25, 0, b, 1.45, 4.25, 'cantera_b')
        h.caja(-1.5, .25, 4.25, 1.5, 1.45, 5.95, 'cantera_b', base='cantera_b'); h.barrido([(-1.12, .25), (1.12, .25)], [(0, 4.25), (.1, 4.3), (.16, 4.5), (.16, 4.62), (0, 4.66)], 'moldura_b', cerrado=False); c = [(-2.92, 0), (-2.7, 0), (-2.7, -.74), (-1.78, -.74), (-1.78, 0), (1.78, 0), (1.78, -.74), (2.7, -.74), (2.7, 0), (2.92, 0)]; c = c + [(x, 1.7 - y) for x, y in c[::-1]]; P = [(0, 5.95), (.04, 5.97), (.04, 6.18), (.08, 6.2), (.08, 6.38), (.02, 6.42), (.02, 6.72), (.12, 6.78), (.2, 6.88), (.4, 7.), (.42, 7.12), (0, 7.16)]
        h.barrido(c, P, 'moldura_b'); h.tapa(c, 7.14, 'moldura_b'); h.tapa(c, 5.95, 'moldura_b', abajo=True)
        # remate de curvas con concha, urnas y escudo
        for y, g in ((-.05, 0), (1.75, 180)):
            with h.en(0, y, 0, g): C = [(-1.85, 7.14), (1.85, 7.14), (1.8, 7.36), (1.45, 7.42), (1.05, 7.62), (.72, 7.95), (.5, 8.16), (-.5, 8.16), (-.72, 7.95), (-1.05, 7.62), (-1.45, 7.42), (-1.8, 7.36)]; h.losa(C, 0, .85, 'moldura_b'); [espiral(h, s * 1.58, 7.36, .2, 0, 90, -s, 1.4, grueso=.12, n=10) for s in (-1, 1)]; concha(h, 0, 7.72, .42, 0, 7, .1, 'moldura_b', -10, 190); h.bulto(0, -.12, 6.7, .4, .2, .5, 'moldura_b', 12, 6); hojarasca(h, 0, 6.7, .42, .5, -.12, 11, semilla=71, r=.11)
        for x in (-2.24, 2.24): [urna(h, x, y, 7.14, 1.6, 'remate_b') for y in (-.3, 2.)]
        for s in (-1, 1):   # las hojas de reja, abiertas, y el farol
            with h.en(s * 1.1, .85, 0, 78 if s > 0 else 102): h.caja(-.02, 0, .1, 1.08, .03, .16, 'hierro'); h.caja(-.02, 0, 2.5, 1.08, .03, 2.56, 'hierro'); h.repite(lambda: h.caja(-.012, 0, 0, .012, .025, 2.9, 'hierro'), [(.1 * k, 0, .12) for k in range(11)])
        h.tubo([(0, .3, 5.3), (0, -.3, 5.4), (0, -.45, 5.2)], .025, 'hierro', 4); h.torno([(.05, 0), (.17, .1), (.2, .55), (.05, .72), (0, .8)], 'farol', 0, -.45, 4.4, n=6, suave=False)
    # barda, postes y rejas que suben en curva
    V = [(-49.0, -3.4), (-49.1, -28.3), (-43.3, -36.4), (43.1, -36.4), (49.2, -28.7), (49.1, -3.25)]; T = []
    for i in range(5):
        a, b = V[i], V[i + 1]
        if i == 2: X = [-43.3, -41.6, -34.7, -27.8, -20.9, -14., -7.1]; T += [((x0, -36.4), (x1, -36.4)) for x0, x1 in zip(X, X[1:])] + [((-7.1, -36.4), (-3.1, -36.4)), ((2.7, -36.4), (6.8, -36.4))]; X = [6.8, 13.7, 20.6, 27.5, 34.4, 41.3, 43.1]; T += [((x0, -36.4), (x1, -36.4)) for x0, x1 in zip(X, X[1:])]
        else: L = hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(L / 6.4)); q = [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k + 1)]; T += list(zip(q, q[1:]))
    po = sorted({(round(x, 1), round(y, 1)) for t in T for x, y in t if not (-3.2 < x < 2.8 and y < -30)} - {(-49., -3.4), (49.1, -3.2)})
    for a, b in T:
        L = hypot(b[0] - a[0], b[1] - a[1]); n = max(4, int(L / .3))
        with h.frente(a, b, Z): h.caja(-L / 2, -.24, 0, L / 2, .24, 1.1, 'arcada_b'); h.caja(-L / 2, -.3, 1.1, L / 2, .3, 1.24, 'moldura_b', base='moldura_b'); f = lambda x: 3.35 + .62 * (1 - (2 * x / L) ** 2); X = np.linspace(-L / 2 + .3, L / 2 - .3, 9); h.tubo([(x, 0, f(x)) for x in X], .022, 'hierro', 4, False); h.caja(-L / 2, -.02, 1.5, L / 2, .02, 1.55, 'hierro'); [h.caja(x - .013, -.013, 1.24, x + .013, .013, f(x) + .16, 'hierro') for x in np.linspace(-L / 2 + .3, L / 2 - .3, n)]
    def poste():
        h.caja(-.36, -.36, 0, .36, .36, 1.3, 'arcada_b'); h.caja(-.3, -.3, 1.3, .3, .3, 3.3, 'arcada_b'); h.barrido(rect(-.3, -.3, .3, .3), [(0, 3.2), (.05, 3.26), (.12, 3.4), (.12, 3.5), (0, 3.54)], 'moldura_b'); h.torno([(.42, 3.52), (.24, 3.95)], 'moldura_b', n=4, suave=False, g=45); urna(h, 0, 0, 3.9, 1.5, 'remate_b', 8)
    h.repite(poste, [(x, y, Z) for x, y in po])
    # naranjos del atrio y la plataforma frente a la puerta
    for i, x in enumerate((-44, -37.5, -31, -24.5, -18, 18, 24.5, 31, 37.5, 44)): h.sembrado(x, -32.2 + .8 * (i % 2), .3 + 3.9 + .5 * (i % 3), ('follaje', 'follaje2', 'follaje')[i % 3], i + 3, .42)
    P = [(-13.6, .1), (-13.4, -2.6), (-12.2, -4.2), (-10., -4.9), (10., -4.9), (12.2, -4.2), (13.4, -2.6), (13.6, .1)]; h.gradas(P, .42, 1, .13, .3, 'atrio_b')
    h.repite(lambda: h.farola(0, 0, 4.4, 1), [(x, -44.8, Z - .02) for x in (-46, -30, -15, 15, 30, 46)] + [(s * 13.2, y, Z - .02) for s in (-1, 1) for y in (-60, -78, -96)])

def quiosco(h):
    """El quiosco de la Plaza de las Américas: media naranja de lámina sobre columnas delgadas, con su gallo (lugar: OpenStreetMap; tamaño: foto bz7)."""
    with h.en(18.6, -99.9, .3), h.fino(.5):
        h.prisma(circulo(0, 0, 4.2, 24), 0, 1.35, 'cantera_b', 'atrio_b'); h.barrido(circulo(0, 0, 4.2, 24), [(0, 1.18), (.1, 1.24), (.1, 1.36), (-.1, 1.38)], 'moldura_b'); n = 10
        for k in range(n): t = 2 * pi * (k + .5) / n; h.torno([(.14, 1.35), (.14, 1.7), (.075, 1.8), (.065, 4.6), (.13, 4.8), (.13, 5.)], 'hierro', 3.85 * cos(t), 3.85 * sin(t), n=8)
        h.torno([(3.9, 2.25), (3.9, 2.32)], 'hierro', n=24); h.repite(lambda: h.caja(-.012, -.012, 0, .012, .012, .9, 'hierro'), [(3.9 * cos(t), 3.9 * sin(t), 1.38) for t in [2 * pi * k / 60 for k in range(60)]])
        h.torno([(3.95, 4.95), (4.25, 4.95), (4.32, 5.02), (4.32, 5.2), (4.24, 5.3), (4.05, 5.85), (3.66, 6.42), (3.05, 6.98), (2.25, 7.42), (1.3, 7.7), (.35, 7.8), (.28, 7.95), (.28, 8.25), (.07, 8.35), (.035, 9.5)], 'lamina_b', n=36); h.tapa(circulo(0, 0, 4., 36), 4.96, 'lamina_b', abajo=True); h.caja(-.55, -.012, 8.8, .55, .012, 8.83, 'hierro'); h.caja(-.012, -.55, 8.8, .012, .55, 8.83, 'hierro'); h.bulto(.06, 0, 9.62, .3, .05, .2, 'hierro', 8, 4); h.bulto(-.26, 0, 9.78, .16, .04, .22, 'hierro', 6, 4)
def juan_pablo(h):
    """La estatua de Juan Pablo II en el atrio, con un niño de sombrero charro; mira al eje del atrio."""
    m = 'juanpablo_b'
    with h.en(29.7, -16.6, .3, -90):
        h.caja(-1.05, -1.05, 0, 1.05, 1.05, .18, 'cantera_b'); h.caja(-.95, -.95, .18, .95, .95, .32, 'cantera_b'); h.caja(-.8, -.8, .32, .8, .8, 1.82, 'arcada_b'); h.barrido(rect(-.8, -.8, .8, .8), [(0, 1.74), (.06, 1.78), (.09, 1.86), (.09, 1.93), (-.2, 1.95)], 'moldura_b'); h.tapa(rect(-.75, -.75, .75, .75), 1.945, 'moldura_b'); h.losa(rect(-.45, .98, .45, 1.5), -.85, -.78, 'placa_b', atras=False)
        with h.fino(1.6): h.figura(.12, 0, 1.94, 2.42, m, brazo=True, pliegues=9, an=1.15); h.tubo([(.62, -.3, 1.95), (.6, -.3, 4.2)], .025, m, 5); h.caja(.49, -.32, 4.05, .71, -.28, 4.1, m, base=m); h.figura(-.5, -.12, 1.94, 1.3, m, brazo=False, pliegues=4); h.torno([(.24, 0), (.25, .03), (.1, .07), (.08, .2), (0, .22)], m, -.74, -.24, 2.3, n=12)
def suelo_basilica(e):
    """El atrio de losa clara y la plaza de adoquín con sus rayas, la estrella de la entrada y los medallones."""
    s, (PX, PY) = e['s'], e['centro']; cl, os = 'claro_piso', 'gris_piso'
    with s.en(CENTRO[0] - PX, CENTRO[1] - PY, 0, GIRO):
        s.tapa([(-48.9, .5), (-48.9, -28.3), (-43.2, -36.2), (43., -36.2), (49., -28.5), (49., .5)], .032, 'losa_b')
        for x in np.arange(-42, 43, 6.): s.tapa(rect(x - .16, -36., x + .16, -5.), .034, os)
        for y in (-12., -20., -28.): s.tapa(rect(-46.5, y - .16, 46.5, y + .16), .035, os)
        s.tapa(rect(-9.6, -138., 9.4, -37.), .033, 'plaza_b')
        def tira(a, b, w, m='cinta_b', z=.036): L = hypot(b[0] - a[0], b[1] - a[1]); u, v = (b[0] - a[0]) / L * w / 2, (b[1] - a[1]) / L * w / 2; s.tapa([(a[0] + v, a[1] - u), (b[0] + v, b[1] - u), (b[0] - v, b[1] + u), (a[0] - v, a[1] + u)], z, m)
        for x in (-9.2, 9.0): tira((x, -137), (x, -52), .5)
        for y in (-56, -72, -88, -104, -120, -136): tira((-9.2, y), (-4.6, y), .45); tira((4.4, y), (9., y), .45); tira((-4.6, y), (-1.8, y + 3.4), .45); tira((4.4, y), (1.6, y + 3.4), .45)
        for r, m in ((4.3, 'cinta_b'), (3.9, 'plaza_b'), (3.5, 'cinta_b'), (3.1, 'plaza_b')): [s.tapa([(x + r * cos(t) * 1.35, y + r * sin(t)) for t in [2 * pi * k / 40 for k in range(40)]], .037 + (4.3 - r) * .002, m) for x, y in ((-.1, -64), (-.1, -96))]
        for y in (-64, -96):
            for k in range(8): t = 2 * pi * k / 8; s.tapa([(-.1 + 1.6 * cos(t) + .8 * cos(q), y + 1.3 * sin(t) + .62 * sin(q)) for q in [2 * pi * j / 14 for j in range(14)]], .045, 'cinta_b'); s.tapa([(-.1 + 1.6 * cos(t) + .5 * cos(q), y + 1.3 * sin(t) + .36 * sin(q)) for q in [2 * pi * j / 14 for j in range(14)]], .046, 'plaza_b')
        for k in range(16):   # la estrella de la entrada: ocho puntas largas partidas en claro y oscuro
            t = pi / 2 + 2 * pi * (k // 2) / 8; R, d = (6.9 if k // 2 % 2 == 0 else 5.2), (1 if k % 2 else -1); q = [(0, 0), (R * cos(t), R * sin(t)), (1.5 * cos(t + d * pi / 8), 1.5 * sin(t + d * pi / 8))]; q = q if d > 0 else [q[0], q[2], q[1]]; s.tapa([(-.35 + x * 1.0, -45.4 + y * 1.) for x, y in q], .042, 'cinta_b' if d > 0 else os)

def modela(h):
    with h.en(0, 0, -PISO, GIRO):
        with h.fino(1.5): fachada(h); pinon(h)
        for s in (-1, 1):
            with h.fino(1.4): pilar(h, s)
            ala(h, s); terraza(h, s)
            with h.en(s * 7.64, 3.72), h.fino(1.4): torre(h, s); balcon(h)
        with h.fino(.7): nave(h)
        with h.fino(.32): convento(h)
        atrio(h)
        with h.fino(.8): quiosco(h); juan_pablo(h)

def lejos(h):
    """Volúmenes sencillos para la vista de lejos."""
    m = 'v'
    with h.en(0, 0, -PISO, GIRO):
        h.prisma([(-13.2, -.3), (13.2, -.3), (13.2, 7.6), (-13.2, 7.6)], -1, 14.2, m); h.prisma(rect(-10.9, .16, 10.9, 7.6), 14., 16.6, m); h.losa([(-2.45, 16.5), (2.45, 16.5), (2.5, 20.3), (1.85, 22.45), (.6, 25.), (-.6, 25.), (-1.85, 22.45), (-2.5, 20.3)], .16, 1.1, m)
        for s in (-1, 1):
            with h.en(s * 7.64, 3.72): [h.prisma(_octo(a, b), z0, z1, m) for a, b, z0, z1 in ((3.3, 2., 16.6, 22.6), (2.95, 1.7, 22.6, 28.1), (2.75, 1.25, 28.1, 33.2), (2.46, 1.05, 33.2, 34.6))]; h.torno([(2.4, 34.6), (2.3, 36.3), (1.7, 37.3), (.6, 38), (.5, 39.6), (0, 40.3)], m, n=12); h.caja(-.05, -.05, 40, .05, .05, 42.2, m); h.caja(-.55, -.05, 41.2, .55, .05, 41.3, m)
            a, b = sorted((s * 13.2, s * 49.1)); h.prisma(rect(a, 0, b, 13), -1, 12.4, m); a, b = sorted((s * 49.1, s * 55.6)); h.prisma(rect(a, -3.2, b, 0), -1, 5.8, m); h.prisma(rect(a, 0, b, 72), -1, 12.4, m)
            h.losa([(s * 11.4 - 1.6, 14.2), (s * 11.4 + 1.6, 14.2), (s * 11.4 + s * .9, 16.2), (s * 11.4 - s * .9, 17.5)][::1 if s > 0 else 1], .2, 1.2, m)
        h.prisma([(-7.4, 7.6), (7.4, 7.6), (7.4, 13.2), (15, 13.2), (15, 34.6), (7.6, 34.6), (7.6, 56.3), (-7.6, 56.3), (-7.6, 34.6), (-15, 34.6), (-15, 13.2), (-7.4, 13.2)], -1, 15.8, m); h.torno([(6.1, 15.6), (6.1, 21.5), (5.1, 21.6), (4.8, 22.7), (3.85, 24.1), (2.2, 25.3), (1.5, 25.6), (1.5, 29.7), (1.2, 30.9), (.3, 31.6), (.3, 32.8), (0, 33.)], m, 0, 32, n=16, suave=False)
        J = [[(-39.6, 13.4), (-19.4, 13.5), (-19.5, 39.2), (-39.8, 39.)], [(22.8, 14.), (45.1, 14.1), (45, 37.4), (22.6, 37.2)], [(28.7, 50.3), (45.1, 50.5), (45, 60.8), (28.5, 60.6)], [(-45.3, 49.4), (-19.8, 49.5), (-19.9, 59.2), (-45.4, 59.)], [(-47.3, 65), (-26.9, 65), (-26.9, 75.5), (-47.3, 75.5)]]
        h.prisma([(-55.1, 0), (55.5, 0), (55.4, 72.9), (-14.6, 72.8), (-14.7, 113.3), (-22.8, 113.3), (-22.7, 87.2), (-55.2, 87.2)], -1, 11.9, m, huecos=J)
        with h.en(-.2, -36.6, .3): h.caja(-2.95, -.7, -1, -1.5, 2.4, 6, m); h.caja(1.5, -.7, -1, 2.95, 2.4, 6, m); h.caja(-3.2, -.9, 5.9, 3.2, 2.6, 7.1, m, base=m); h.losa([(-1.8, 7.1), (1.8, 7.1), (.6, 8.1), (-.6, 8.1)], .3, 1.4, m)
        V = [(-49.0, -3.4), (-49.1, -28.3), (-43.3, -36.4), (43.1, -36.4), (49.2, -28.7), (49.1, -3.25)]
        for i in range(5):
            for p, q in (((V[i], V[i + 1]),) if i != 2 else ((V[2], (-3.1, -36.4)), ((2.7, -36.4), V[3]))):
                with h.frente(p, q, .3) as L: h.caja(-L / 2, -.25, -1, L / 2, .25, 1.25, m)
        with h.en(33., -99.7, .3): h.prisma(circulo(0, 0, 5.4, 14), -1, 1.15, m); h.torno([(6.6, 4.6), (6.4, 5.1), (5.3, 6.5), (3., 7.75), (0, 8.2)], m, n=16); h.tapa(circulo(0, 0, 6.5, 16), 4.65, m, abajo=True)
