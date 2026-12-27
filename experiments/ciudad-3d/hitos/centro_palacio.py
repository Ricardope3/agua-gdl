"""El Palacio de Gobierno de Jalisco, en la Plaza de Armas. x: de norte a sur, desde el eje de la portada; y: hacia adentro; z: desde la banqueta.
Los vanos, las alturas y la portada se midieron en dos fotos de Wikimedia Commons (Palacio_de_Gobierno_Jalisco.jpg y Guadalajara,_Jalisco,_Mexico_(2021)_-_165.jpg) sobre el contorno de OpenStreetMap; el labrado sale de Palacio_de_Gobierno_de_Jalisco_1 a _4. Los costados, los patios y la azotea son dibujo."""
from casona_kit import *
import casona_jardin as J
mat('muro_p', '#d0cbbd', '#b0ac9e', '#8a8272', 'sillar', (1.9, 1.76), .9); mat('cantera_p', '#d8d4c7', '#c0bcaf', '#8c8474', 'veta', 1.6, .25); mat('patina', '#7b786e', '#68655c', '#4a4740', 'veta', 1.4, .3); mat('zocalo_p', '#b3afa3', '#9d998d', '#6f6a5e', 'sillar', (2.2, 2.2), .9); mat('acanalado', '#d6d2c5', '#c3beb0', '#857d6d', 'tabla', .8, 1.7)
mat('azotea', '#bcb2b0', '#aca4a3', '#8f8583', 'cuadro', 2.4, .3); mat('vidriera', '#e2ecf8', '#d8e4f2', '#b4c6d8', 'tabla', 3.2, .3); mat('blanco_p', '#f1ece0', '#e6dfd0', rel=.1); mat('puerta_p', '#5a3322', '#4a2a1c', '#2c170e', 'tabla', .8, .5); mat('hueco', '#1d1713', rel=0.); mat('escurrido', '#a19c8e', '#918c7e', '#7c7769', 'veta', 1.1, .15); mat('cuarto', '#e0c193', rel=0.); mat('caratula', '#f6f3ea', rel=0.); mat('tinta', '#22262c', rel=0.); mat('azul_r', '#2f5f93', rel=0.)
mat('verde_b', '#1f6b4a', rel=0.); mat('rojo_b', '#b5303a', rel=0.); mat('blanco_b', '#f7f4ec', rel=0.); mat('bronce', '#86826f', '#6f6b59', rel=.1)
calado('baranda_p', 'corazon', '#2a2f33'); calado('reja_p', 'latigo', '#2a2f33'); pon_madera('ventana_p', '#6a3126', c2='#efe8da'); pon_madera('ventana_r', '#6a3126', c2='#7d3430')
CORTINA = {-27.85: 1, -22.5: 2, -16.8: 1, -5.9: 0, 5.9: 1, 11.05: 2, 16.8: 1, 27.85: 0}   # las cortinas de los balcones: 0, sin; 1, de encaje, abiertas; 2, vino, casi cerradas
M, C, Z, F = 'muro_p', 'cantera_p', 'zocalo_p', 'fierro_n'
MED, PAB, SAL, LAD, FON = 38.4, 5.9, 2.5, 36.1, 71.0   # medio frente, ancho del pabellón, lo que sale, paño de los costados y fondo
Z1, ZV, ZF, ZC, AZ = 6.95, 10.6, 12.95, 13.87, 13.3    # piso de arriba, dintel, friso, cornisa y azotea
VANOS = ((5.9, 0), (11.05, 0), (16.8, 1), (22.5, 0), (27.85, 0)); CANON = (8.5, 13.6, 20.1, 25.25, 31.3)
CORNISA = [(0, -.92), (.07, -.92), (.07, -.78), (.14, -.72), (.14, -.64), (.40, -.52), (.44, -.36), (.60, -.26), (.66, -.12), (.66, 0), (-.34, .04), (-.34, -.57)]
ZOCLO = [(.26, -1.4), (.26, .74), (.33, .80), (.36, .92), (.33, 1.03), (.20, 1.10), (0, 1.14)]

def estria(s, x, w, z0, z1, sale, n=3, m=C, y=0., hondo=.05):
    """Pilastra o friso acanalado."""
    r = w / (2 * n + 1); p = [(x - w / 2, y), (x - w / 2, y - sale)]
    for i in range(n): a = x - w / 2 + r * (2 * i + 1); p += [(a, y - sale), (a + .22 * r, y - sale + hondo), (a + .78 * r, y - sale + hondo), (a + r, y - sale)]
    p += [(x + w / 2, y - sale), (x + w / 2, y)]; s.malla([[(a, b, z0) for a, b in p], [(a, b, z1) for a, b in p]], m, suave=False)
def friso(s, x, w, z0, z1, sale=.13, y=0.): s.placa([(x - w / 2, z0), (x + w / 2, z0), (x + w / 2, z1), (x - w / 2, z1)], sale, 'acanalado', y)
def rueda(s, x, z, r, sale, m=C, y=0., lado=1, n=12):
    """Rollo de cantera: un caracol de tres vueltas que sale hacia el centro."""
    N = 3 * n; g = lambda i: max(.05, 1 - .95 * i / N); h = lambda i: sale * (.70 + .30 * i / N); F = [[], [], []]
    for i in range(N + 1)[::lado]:
        t = lado * 2 * pi * i / n - pi / 2; a, b = cos(t), sin(t); q, w = r * g(i), r * g(min(N, i + n)) * 1.02
        for L, u, v in zip(F, (q, q * .985, w), (0 if i <= n else h(i - n) * .90, h(i), h(i) * .90)): L.append((x + u * a, y - v, z + u * b))
    with s.nivel(2): s.malla(F, m, suave=False)
def dovela(s, p, sale, m=C, y=0., k=.72):
    """Sillar almohadillado: la losa y su tablero realzado."""
    with s.nivel(2): s.placa(p, sale, m, y)
    a, b = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
    with s.nivel(3): s.placa([(a + (u - a) * k, b + (v - b) * k) for u, v in p], .07, m, y - sale)
def dovelas(s, w, z0, h, f, n, jambas, largo, sale, m=C, y=0.):
    """Las dovelas de un vano rebajado, en abanico, y sus jambas de sillares largos y cortos."""
    r = (w * w / 4 + f * f) / 2 / f; c = z0 + h - r; t = atan2(z0 + h - f - c, w / 2); A = np.linspace(t, pi - t, n + 1); zs = z0 + h - f
    for i in range(n): a, b = A[i] + .012, A[i + 1] - .012; q = r + .02; e = r + largo * (1. if i % 2 == 0 else .8); dovela(s, [(q * cos(a), c + q * sin(a)), (e * cos(a), c + e * sin(a)), (e * cos(b), c + e * sin(b)), (q * cos(b), c + q * sin(b))], sale + .05 * (i % 2 == 0), m, y)
    k = (zs - jambas) / max(1, round((zs - jambas) / .78))
    for i in range(round((zs - jambas) / k)):
        a = jambas + i * k; l = largo * (1. if i % 2 == 0 else .74)
        for e in (-1, 1): dovela(s, [(e * w / 2, a + .02), (e * (w / 2 + l), a + .02), (e * (w / 2 + l), a + k - .02), (e * w / 2, a + k - .02)][::e], sale, m, y)
def escurre(s, x0, x1, z, largo, semilla, y=-.014):
    """Lo negro que deja el agua bajo una cornisa o una gárgola: una orilla de gotas disparejas."""
    az = np.random.default_rng(semilla); n = max(2, round((x1 - x0) / .17)); X = np.linspace(x0, x1, n + 1); p = [(x0, z - .06)]
    for i in range(n): l = largo * (.25 + .75 * az.random() ** 2.2); a, b = X[i], X[i + 1]; p += [(a + (b - a) * .3, z - l), (a + (b - a) * .66, z - l * .97), (b, z - .1 - .1 * az.random())]
    with s.nivel(2): s.plano([(x, y, q) for x, q in p] + [(x1, y, z), (x0, y, z)], 'escurrido')
def cuarto(s, x, w, h):
    """Un balcón abierto: el cuarto, sus dos puertas y la luz de adentro."""
    a, b, c, d = x - w / 2, x + w / 2, .30, 2.6; z0, z1 = Z1, Z1 + h; s.plano([(a, d, z0), (b, d, z0), (b, d, z1), (a, d, z1)], 'cuarto'); s.plano([(a, c, z0), (a, d, z0), (a, d, z1), (a, c, z1)], 'cuarto'); s.plano([(b, d, z0), (b, c, z0), (b, c, z1), (b, d, z1)], 'cuarto'); s.plano([(a, c, z1), (a, d, z1), (b, d, z1), (b, c, z1)], 'cuarto'); s.plano([(a, c, z0), (b, c, z0), (b, d, z0), (a, d, z0)], 'cuarto'); s.foco(x, 1.7, z1 - .5, None, .7)
    for e in (-1, 1):
        with s.nivel(2), s.en(x + e * w / 2, .34, z0, 90 - e * 22): s.caja(0, -.03, .02, w / 2 - .02, .03, h - .02, 'puerta_p'); [s.placa([(u, v), (w / 2 - .02 - u, v), (w / 2 - .02 - u, t), (u, t)], .02, m, k) for u, v, t, m, k in ((.13, 1.0, h - .16, 'blanco_p', -.03), (.13, .16, .84, 'puerta_p', -.03))]
def canon(s, x, z=12.3, y=0., ruedas=True):
    """Gárgola en forma de cañón, sobre su cureña."""
    s.nivel_(2, lambda: s.plano([(x + u, -.016, w) for u, w in ((-.20, z - .5), (-.16, z - 1.7), (-.09, z - 3.1), (-.05, z - 2.2), (.02, z - 2.5), (.06, z - 4.2), (.11, z - 2.4), (.18, z - 1.5), (.21, z - .5))], 'escurrido'))
    with s.nivel(2):
        s.tubo([(x, y + .1, z), (x, y - .55, z - .04), (x, y - .6, z - .04), (x, y - 1.12, z - .10)], [.25, .21, .27, .23], C, 8); s.disco(x, y - 1.135, z - .10, .15, 'hueco', 8)
        for e in (-1, 1) if ruedas else (): s.tubo([(x + e * .25, y - .34, z - .16), (x + e * .36, y - .34, z - .16)], .33, C, 9)
        s.corte(x - .26, x + .26, z - .74, [(.05, 0), (.22, .16), (.34, .24), (.34, .34), (.1, .4)], C)
def guerrero(s, x, y, z, e=1., lejos=False):
    """Los bustos con casco del pretil: pedestal, faldón de hojas, coraza, escudo y casco."""
    if lejos:
        with s.en(x, y, z, 0, e): s.caja(-.36, -.32, 0, .36, .32, .42, C, base=None)
        with s.nivel(2), s.en(x, y, z, 0, e): s.torno([(.44, .42), (.30, .55), (.40, .78), (.25, 1.02), (.38, 1.40), (.15, 1.66), (.20, 1.86), (.10, 2.10), (.0, 2.22)], C, n=6, ex=1.2)
        return
    with s.en(x, y, z, 0, e):
        s.caja(-.36, -.32, 0, .36, .32, .42, C, base=None)
        with s.nivel(2): s.torno([(.50, .42), (.54, .50), (.40, .56)], C, n=4, suave=False, g=45); s.torno([(.30, .55), (.40, .72), (.25, 1.0), (.36, 1.32), (.37, 1.48), (.12, 1.68)], C, n=8, ex=1.25); s.bulto(0, -.02, 1.86, .17, .19, .21, C, 7, 4)
        with s.nivel(2): s.bulto(0, .03, 2.08, .06, .22, .14, C, 5, 4); s.torno([(.24, 0), (.25, .05), (.17, .08)], C, 0, -.02, 1.88, n=7); s.tubo([(.36, 0, 1.42), (.47, -.10, 1.18), (.24, -.33, 1.10)], [.10, .09, .07], C, 5); s.bulto(-.33, -.24, 1.12, .19, .07, .26, C, 6, 4)
def balcon(s, x, an, ancho=False):
    """La losa en gradas, la baranda y su medallón."""
    s.caja(x - an, -1.0, Z1 - .20, x + an, .02, Z1 - .02, C)
    with s.nivel(2): b = an - .66; s.corte(x - b, x + b, Z1 - .92, [(.04, 0), (.14, .05), (.14, .2), (.30, .28), (.34, .40), (.60, .50), (.66, .62), (.66, .72)], C)
    s.barandal([(x - an + .08, -.04), (x - an + .08, -.92), (x + an - .08, -.92), (x + an - .08, -.04)], Z1 - .02, 1.04, 'baranda_p', F, poste=False)
    with s.nivel(3): s.roseta(x, Z1 + .53, .30, F, -.94, 6, .05)
def vano_bajo(s, x, m=1):
    """Marco de una ventana de abajo: repisón doble, pilastras acanaladas, dintel, cornisa y friso."""
    with s.nivel(2): s.corte(x - 1.38, x + 1.38, 1.88, [(.03, 0), (.10, .04), (.24, .15), (.36, .22), (.36, .34), (.06, .40)], C); s.corte(x - 1.26, x + 1.26, 1.40, [(.02, 0), (.14, .10), (.20, .18), (.20, .27), (.04, .31)], C)
    with s.nivel(2):
        for e in (-1, 1): estria(s, x + e * 1.10, .50, 2.28, 4.88, .13); s.corte(x + e * 1.10 - .25, x + e * 1.10 + .25, 4.86, [(.13, 0), (.19, .05), (.19, .12), (.24, .18), (.24, .24), (.13, .25)], C)
        s.placa([(x - 1.37, 5.10), (x + 1.37, 5.10), (x + 1.37, 5.34), (x - 1.37, 5.34)], .15, C); s.corte(x - 1.37, x + 1.37, 5.34, [(.15, 0), (.20, .05), (.34, .12), (.34, .20), (.13, .24)], C); friso(s, x, 2.62, 5.56, 6.06)
def vano_alto(s, x, an=1.65, z1=ZV, dobles=False):
    """Marco de una ventana de arriba, hasta la cornisa."""
    with s.nivel(2):
        q = [an / 2 + .29] + ([an / 2 + 1.02] if dobles else []); B = q[-1] + .27
        for e in (-1, 1):
            for d in q: estria(s, x + e * d, .5, Z1, z1 - .06, .13); s.corte(x + e * d - .25, x + e * d + .25, z1 - .08, [(.13, 0), (.19, .05), (.19, .12), (.24, .18), (.24, .26), (.13, .27)], C)
        s.placa([(x - B, z1 + .17), (x + B, z1 + .17), (x + B, z1 + .46), (x - B, z1 + .46)], .15, C); s.placa([(x - .34, z1 + .02), (x + .34, z1 + .02), (x + .34, z1 + .40), (x - .34, z1 + .40)], .22, C); s.roseta(x, z1 + .21, .20, C, -.22, 6, .07)
        s.corte(x - B, x + B, z1 + .46, [(.15, 0), (.20, .05), (.40, .14), (.40, .24), (.13, .29)], C); friso(s, x, 2 * B - .1, z1 + .72, ZF + .06)
def lampara(s, x, y, z, h=1.15):
    s.farolillo(x, y, z, h, F, 0, 6, 1.6)
    with s.nivel(2): s.tubo([(x, y, z + h * 1.03), (x, y, z + h * 1.25), (x, y + .5, z + h * 1.42), (x, 0, z + h * 1.36)], .028, F, 4, False); s.tubo([(x, 0, z + h * .8), (x, y + .62, z + h * 1.0), (x, y + .42, z + h * 1.4)], .02, F, 4, False)
def puerta(s, x, z0, w, h, y=.42):
    """Puerta de madera de dos hojas con sus tableros."""
    for e in (-1, 1):
        a, b = sorted((x + e * .015, x + e * w / 2)); T = [(a + .13, z0 + h * u, b - .13, z0 + h * v) for u, v in ((.05, .27), (.31, .50), (.54, .95))]; s.plano([(a, y, z0), (b, y, z0), (b, y, z0 + h), (a, y, z0 + h)], 'puerta_p', [[(c, y, d), (f, y, d), (f, y, g), (c, y, g)] for c, d, f, g in T])
        for t in T: s.tablero(*t, 'puerta_p', y, .05, .07)
def cornisa(s, a, b, quiebros):
    """La cornisa entre dos puntos, saliendo sobre cada vano."""
    s.barrido([(a, 0), (b, 0)], CORNISA, 'patina', False, ZC)
    with s.nivel(2): [s.barrido([(x - m, .3), (x - m, -.15), (x + m, -.15), (x + m, .3)], CORNISA[:10], 'patina', False, ZC + .004) for x, m in quiebros]
def zoclo(s, a, b, quiebros):
    q = ZOCLO; s.barrido([(a, 0), (b, 0)], q, Z, False)
    with s.nivel(2): [s.barrido([(x - m, .1), (x - m, -.12), (x + m, -.12), (x + m, .1)], q, Z, False, .004) for x, m in quiebros]

def pano(s, e):
    """El paño entre la portada y un pabellón: e = -1, al norte."""
    a, b = (-MED + PAB, -4.15) if e < 0 else (4.15, MED - PAB); q = [(e * x, w) for x, w in VANOS][::e]; B = [(x, 2.5 if w else 1.5) for x, w in q]; hs = []
    for x, w in q:
        ho = dict(mat='ventana_p', hojas=2, cols=1, marco=.12); ab = round(x, 2) in (-11.05, 22.5); hs.append(dict(tipo='rect', u=x - a, z=Z1, w=2.15 if w else 1.65, h=(11.4 if w else ZV) - Z1, prof=.30 if ab else .42, hoja=None if ab else dict(ho, mat='ventana_r' if CORTINA[round(x, 2)] == 2 else 'ventana_p', filas=4, zoclo=.75, cortina=CORTINA[round(x, 2)])))
        if ab: cuarto(s, x, 1.65, ZV - Z1)
        hs.append(dict(tipo='rect', u=x - a, z=.45, w=2.4, h=3.65, prof=.46, hoja=None) if w else dict(tipo='rect', u=x - a, z=2.45, w=1.7, h=2.42, prof=.42, hoja=dict(ho, filas=3, zoclo=.0, cortina=3)))
    X = sorted(x for x, w in q); G = sorted(e * x for x in CANON); [escurre(s, g - d, g + d, 12.97, .85, 31 + i + 9 * (e > 0)) for i, (g, d) in enumerate(zip(G, (1.0, .95, .98, .95, .6)[::e]))]
    s.muro_((a, 0), (b, 0), -1.2, ZF, M, hs, marco=None); cornisa(s, a, b, B); zoclo(s, a, b, [(x, 2.75 if w else 1.45) for x, w in q])
    for x, w in q:
        if w: s.cristal('rect', x, 3.22, 2.4, .88, .42, mat='ventana_p', hojas=1, cols=3, filas=1, luz=1); [lampara(s, x + g * 3.05, -.95, 3.0, .95) for g in (-1, 1)]

def bahia(s):
    """Un vano del frente: ventana con reja abajo, balcón arriba."""
    vano_bajo(s, 0); vano_alto(s, 0); balcon(s, 0, 1.95); s.reja(-.82, .82, 2.47, 4.85, .16, 'reja_p', 2)
def bahia_ancha(s):
    """El vano ancho: puerta de madera abajo y balcón doble arriba."""
    vano_alto(s, 0, 2.15, 11.4, True); balcon(s, 0, 3.05, True); puerta(s, 0, .45, 2.4, 2.75)
    with s.nivel(2):
        s.gradas(rect(-1.7, -.75, 1.7, .3), 0, 3, .15, .3, C); s.caja(-1.2, 0, .3, 1.2, .46, .45, C)
        for g in (-1, 1):
            for d in (1.50, 2.24): estria(s, g * d, .5, 1.1, 4.10, .15); s.corte(g * d - .25, g * d + .25, 4.08, [(.15, 0), (.21, .05), (.21, .12), (.26, .18), (.26, .26), (.15, .27)], C)
        s.placa([(-2.5, 4.34), (2.5, 4.34), (2.5, 4.62), (-2.5, 4.62)], .17, C); s.corte(-2.5, 2.5, 4.62, [(.17, 0), (.24, .06), (.44, .16), (.44, .27), (.15, .32)], C); friso(s, 0, 4.8, 4.92, 5.5, .15); s.corte(-2.42, 2.42, 5.5, [(.15, 0), (.22, .05), (.30, .14), (.30, .22), (.12, .26)], C)
def frente(s):
    pano(s, -1); pano(s, 1); X = sorted(e * x for x, w in VANOS if not w for e in (-1, 1)); G = sorted(e * x for x in CANON for e in (-1, 1))
    with s.fino(1.5): s.repite(lambda: bahia(s), [(x, 0, 0) for x in X]); s.repite(lambda: bahia_ancha(s), [(-16.8, 0, 0), (16.8, 0, 0)]); s.repite(lambda: canon(s, 0), [(x, 0, 0) for x in G]); s.repite(lambda: guerrero(s, 0, 0, 0, .92), [*((x, .12, ZC) for x in G), *((e * x, y, ZC) for e in (-1, 1) for x, y in ((MED - .1, .1 - SAL), (MED - PAB + .1, .1 - SAL), (MED - .1, 3.2)))])

def estipite(s, x, y, z0, z1, w, labra=True):
    """Estípite: pirámide invertida, cubo, vaso y capitel, uno sobre otro."""
    H = z1 - z0; k = w / 2 / cos(pi / 4); s.torno([(k * a, H * b) for a, b in ((1.05, 0), (1.05, .045), (.74, .065), (.52, .10), (.95, .355), (1.08, .37), (1.08, .405), (.66, .425), (.66, .45), (1.02, .475), (1.02, .60), (.68, .62), (.56, .65), (.90, .755), (.98, .79), (.62, .815), (.66, .85), (1.02, .895), (1.22, .945), (1.22, 1.))], C, x, y, z0, n=4, suave=False, g=45)
    if not labra: return
    for g in (0, 90, -90):
        with s.en(x, y, z0, g): s.roseta(0, H * .537, w * .40, C, -w * .51, 8, .10); s.hoja(0, H * .345, H * .20, w * .62, -90, C, -w * .40, .13); s.hoja(0, H * .745, H * .085, w * .60, -90, C, -w * .43, .10); [s.hoja(q * w * .27, H * .345, H * .13, w * .34, -90 + 14 * q, C, -w * .42, .08) for q in (-1, 1)]
def columna_red(s, x, y, z0, z1, r, n=16):
    """Columna de red abajo y zigzag arriba."""
    H = z1 - z0; b = z0 + H * .52; s.caja(x - 1.5 * r, y - 1.5 * r, z0 - 1.05, x + 1.5 * r, y + 1.5 * r, z0, C); s.barrido(rect(x - 1.5 * r, y - 1.5 * r, x + 1.5 * r, y + 1.5 * r), [(0, -.20), (.06, -.15), (.13, -.06), (.13, 0), (0, .02)], C, z=z0)
    s.torno([(1.36 * r, 0), (1.40 * r, .10), (1.18 * r, .18), (1.24 * r, .27), (1.06 * r, .34)], C, x, y, z0, n=16); k = 13; f = [[(x + (r * (1.07 if (i + j) % 2 else .93)) * cos(2 * pi * i / n), y + (r * (1.07 if (i + j) % 2 else .93)) * sin(2 * pi * i / n), z0 + .34 + (b - z0 - .34) * j / k) for i in range(n + 1)] for j in range(k + 1)]; s.malla(f, C, cerrada=True, suave=False)
    s.torno([(1.0 * r, -.06), (1.16 * r, -.02), (1.16 * r, .06), (1.0 * r, .10)], C, x, y, b, n=16); k = 13; f = [[(x + r * (1.05 if j % 2 else .90) * cos(2 * pi * i / n), y + r * (1.05 if j % 2 else .90) * sin(2 * pi * i / n), b + .1 + (z1 - b - .1) * min(1, max(0, (j + (.55 if i % 2 else -.1) * (0 < j < k)) / k))) for i in range(n + 1)] for j in range(k + 1)]; s.malla(f, C, cerrada=True, suave=False)

def portada(s):
    """La portada: gran puerta de dovelas, balcón curvo, columnas de red, estípites, frontón roto, reloj, campana y asta."""
    a, b = -4.15, 4.15; s.muro_((a, 0), (b, 0), -1.2, ZC - .2, M, [dict(tipo='rebajado', u=-a, z=0, w=3.2, h=4.75, f=.95, prof=1.1, hoja=None, jamba=C), dict(tipo='rebajado', u=-a, z=Z1, w=2.4, h=4.3, f=.75, prof=.5, hoja=dict(mat='ventana_p', hojas=2, cols=1, filas=4, zoclo=.8, cortina=3, marco=.10, luz=1), jamba=C)], marco=None)
    dovelas(s, 3.2, 0, 4.75, .95, 9, .0, .92, .20); dovelas(s, 2.4, Z1, 4.3, .75, 9, Z1, .84, .18)
    # el zaguán: una hoja cerrada, la otra abierta y luz al fondo
    s.muro((-1.9, 7.5), (-1.9, 1.1), -.1, 5.4, 'encalado'); s.muro((1.9, 1.1), (1.9, 7.5), -.1, 5.4, 'encalado'); s.tapa(rect(-1.9, 1.1, 1.9, 7.5), 5.4, 'encalado', abajo=True); s.tapa(rect(-1.9, 0, 1.9, 7.5), .02, 'laja'); s.muro((-1.9, 7.5), (1.9, 7.5), -.1, 5.4, 'encalado', [dict(tipo='arco', u=1.9, z=0, w=2.3, h=4.1, prof=.6, fondo='hueco')])
    c = vano('rebajado', 0, 0, 3.2, 4.75, 12, .95); izq = [(x, z) for x, z in c if x < -.01] + [(-.01, 4.75), (-.01, 0)]; izq = [(-1.6, 0), (-.01, 0), (-.01, 4.74), *[(x, z) for x, z in c if x < -.01 and z > 3.6]]; T = [(-1.42, .22, -.18, 1.15), (-1.42, 1.38, -.18, 2.2), (-1.42, 2.42, -.18, 3.55)]
    s.plano([(x, .9, z) for x, z in izq], 'puerta_p', [[(p, .9, q), (u, .9, q), (u, .9, v), (p, .9, v)] for p, q, u, v in T]); [s.tablero(*t, 'puerta_p', .9, .06, .09) for t in T]; s.caja(1.50, 1.1, 0, 1.60, 2.6, 4.3, 'puerta_p')
    # columnas, con su entablamento, y estípites de arriba
    for e in (-1, 1):
        x = e * 3.45
        with s.nivel(2): columna_red(s, x, -.72, 1.1, 5.0, .43)
        with s.nivel(2), s.en(x, -.72, 5.0): s.capitel(.44, .85, C, 16)
        with s.nivel(2): s.corte(x - .52, x + .52, 5.85, [(0, 0), (.05, .02), (.05, .30), (.14, .38), (.14, .72), (.24, .84), (.36, .96), (.40, 1.12), (.40, 1.26), (.30, 1.34)], C, v0=1.22, cerca=0.); estria(s, x, .94, 6.24, 6.55, 1.42, 4, hondo=.06)
        with s.nivel(2): estipite(s, x, -.62, 7.19, 12.55, .92); s.corte(x - .50, x + .50, 12.55, [(0, 0), (.06, .03), (.06, .42), (.16, .50), (.30, .74), (.42, .86), (.46, 1.02), (.46, 1.24), (.34, 1.32)], C, v0=1.10, cerca=.4)
        with s.nivel(2): estipite(s, x, -.32, 13.87, 19.45, .86); s.corte(x - .46, x + .46, 19.45, [(0, 0), (.05, .03), (.05, .26), (.18, .36), (.34, .50), (.38, .64), (.38, .82), (.28, .88)], C, v0=.76, cerca=1.); s.torno([(.42, 0), (.42, .22), (.26, .28)], C, x, -.1, 20.33, n=4, suave=False, g=45); s.jarron(x, -.1, 20.6, 1.35, C, 8)
        # frontón roto: dos roleos que bajan al balcón
        p = [(e * 2.92, 7.12), (e * 2.80, 6.72), (e * 2.52, 6.34), (e * 2.16, 6.06), (e * 1.86, 5.92)]; s.cinta(p[::1 if e > 0 else 1], [.34, .36, .36, .32, .26], .46, C, -.16); rueda(s, e * 2.50, 5.98, .40, .62, C, 0, e); rueda(s, e * 2.02, 6.86, .36, .72, C, 0, -e)
        lampara(s, e * 3.45, -2.05, 3.05, 1.25)
        # alerón que baja del frontis al pretil
        q = [(3.95, 13.6), (7.05, 13.6), (7.05, 14.12), (6.62, 14.28), (6.10, 14.32), (5.55, 14.62), (5.12, 15.15), (4.86, 15.80), (4.66, 16.30), (4.30, 16.72), (3.95, 16.86)]; q = [(e * x, z) for x, z in q][::e]; s.losa(q, -.02, .62, M); w = [(e * x, z) for x, z in ((7.05, 14.12), (6.62, 14.28), (6.10, 14.32), (5.55, 14.62), (5.12, 15.15), (4.86, 15.80), (4.66, 16.30), (4.30, 16.72), (3.95, 16.86))]; s.nivel_(2, lambda: s.albardilla(w[::-1] if e > 0 else w, -.02, .62, C, .16, .14)); rueda(s, e * 6.62, 14.02, .30, .22, C, -.02, e); rueda(s, e * 4.52, 16.02, .34, .22, C, -.02, -e)
    cornisa(s, a, b, []); zoclo(s, -4.15, -2.6, []); zoclo(s, 2.6, 4.15, [])
    # balcón curvo
    A = np.linspace(-pi / 2, pi / 2, 13); arc = lambda u, v: [(u * sin(t), -.12 - v * cos(t)) for t in A]
    with s.nivel(2): s.barrido(arc(1.9, 1.38), [(-.92, 0), (-.82, .10), (-.62, .16), (-.62, .30), (-.36, .42), (-.32, .56), (-.06, .66), (0, .72), (0, .86), (-.05, .91)], C, False, Z1 - .92); s.tapa(arc(1.85, 1.33), Z1 - .01, C); s.tapa(arc(.98, .46), Z1 - .92, C, abajo=True); s.barandal(arc(1.80, 1.28), Z1 - .02, 1.06, 'baranda_p', F, poste=False); s.roseta(0, Z1 + .54, .30, F, -1.43, 8, .05)
    with s.nivel(3): s.repite(lambda: s.caja(-.07, -.10, 0, .07, .06, .20, C), [(1.36 * sin(t), -.12 - .86 * cos(t), Z1 - .84) for t in np.linspace(-1.35, 1.35, 13)])
    # guardapolvo curvo sobre el balcón
    R = 4.25; g = lambda r, z0: [(r * sin(t), z0 - 4.25 + r * cos(t)) for t in np.linspace(-.80, .80, 11)]
    for r, y0, gr, vu in ((4.10, -.40, .16, .05), (4.28, -.66, .20, .08), (4.50, -.98, .24, .10)):
        with s.nivel(2): s.albardilla(g(r, 13.42), y0, .1, C if r < 4.4 else 'patina', gr, vu)
    # el frontis del reloj
    zc = 17.05; y = -.42; top = [(2.62 * sin(t) / sin(.62), 18.95 + 3.6 * (cos(t) - cos(.62))) for t in np.linspace(.62, -.62, 9)]; s.losa([(-2.62, 13.5), (2.62, 13.5), *top], y, 3., M); s.nivel_(2, lambda: s.albardilla(top[::-1], y, .8, C, .22, .16)); s.nivel_(2, lambda: s.albardilla([(x * 1.05, z + .22) for x, z in top[::-1]], y - .22, .8, 'patina', .26, .24))
    for k in range(16):
        t = 2 * pi * k / 16 + pi / 16; d = pi / 16 - .03; r1 = 1.78 if k % 2 else 1.58; dovela(s, [(1.04 * cos(t - d), zc + 1.04 * sin(t - d)), (r1 * cos(t - d), zc + r1 * sin(t - d)), (r1 * cos(t + d), zc + r1 * sin(t + d)), (1.04 * cos(t + d), zc + 1.04 * sin(t + d))], .16 + .07 * (k % 2), C, y, .66)
    c = lambda r, h, n=28: [(r * cos(2 * pi * k / n), y - h, zc + r * sin(2 * pi * k / n)) for k in range(n + 1)]; s.nivel_(2, lambda: s.malla([c(1.04, 0), c(1.04, .30), c(.93, .34), c(.86, .22)], C, cerrada=True, suave=False)); s.malla([c(.87, .23), c(.56, .23)], 'caratula', cerrada=True, suave=False); s.malla([c(.56, .235), c(.50, .235)], 'azul_r', cerrada=True, suave=False); s.disco(0, y - .23, zc, .51, 'caratula', 28)
    for k in range(12): t = pi * k / 6; u, v = sin(t), cos(t); s.placa_([(.60 * u + .035 * v, zc + .60 * v - .035 * u), (.60 * u - .035 * v, zc + .60 * v + .035 * u), (.80 * u - .035 * v, zc + .80 * v + .035 * u), (.80 * u + .035 * v, zc + .80 * v - .035 * u)], .02, 'tinta', y - .23)
    for t, l, w in ((-pi / 3 + .09, .40, .05), (pi / 3, .62, .035)): u, v = sin(t), cos(t); s.placa_([(-.1 * u + w * v, zc - .1 * v - w * u), (-.1 * u - w * v, zc - .1 * v + w * u), (l * u - .3 * w * v, zc + l * v + .3 * w * u), (l * u + .3 * w * v, zc + l * v - .3 * w * u)], .035, 'tinta', y - .24)
    for e in (-1, 1):
        rueda(s, e * 2.12, 14.02, .50, .40, C, y, e, 14); rueda(s, e * 1.50, 14.84, .42, .44, C, y, -e, 14); s.roseta(e * 2.28, 18.72, .20, C, y, 6, .10)
        for i, (w, l) in enumerate(((.40, .86), (.34, .74), (.27, .62), (.19, .52))): zt = 18.62 - .62 * i; [s.hoja(e * 2.28, zt, l, w * .72, -90 + 26 * g, C, y - .02 * abs(g), .10) for g in (-1, 1)]; s.hoja(e * 2.28, zt - .06, l * .9, w * .62, -90, C, y - .06, .11)
    s.concha(0, 14.24, .86, C, y, 9, .26); t = np.linspace(0, pi, 17); s.nivel_(2, lambda: [s.cinta([(.97 * cos(a), 14.24 + .97 * sin(a)) for a in t], .16, .30, C, y), *[s.cinta([(e * .97, 14.24), (e * .97, 13.8)][::e], .16, .30, C, y) for e in (-1, 1)]])
    with s.nivel(2): s.torno([(.35, 0), (.37, .04), (.30, .14), (.22, .37), (.18, .49), (.07, .56), (.05, .70)], 'bronce', 0, -1.18, 14.39, n=14); s.bola(0, -1.18, 14.26, .07, 'bronce', 6, 4)
    with s.nivel(2): s.tubo([(0, y, 15.62), (0, -1.0, 15.42), (0, -1.18, 15.18), (0, -1.18, 15.06)], .05, F, 5); s.tubo([(0, y, 14.95), (0, -.85, 15.3)], .035, F, 4)
    # remate, asta y bandera
    s.caja(-.72, -.55, 20.0, .72, .75, 20.95, C); s.barrido(rect(-.72, -.55, .72, .75), [(0, -.24), (.08, -.18), (.22, -.06), (.22, .06), (0, .1)], C, z=20.95); s.tubo([(0, .1, 21.0), (0, .1, 30.6)], [.07, .045], 'fierro_a', 5)
    with s.nivel(2): s.torno([(.42, 0), (.46, .10), (.26, .22), (.18, .42), (.34, .62), (.30, .84), (.10, .98), (.07, 1.1)], C, 0, .1, 21.03, n=10); s.bola(0, .1, 30.56, .11, 'oro', 7, 4)
    for i, m in enumerate(('verde_b', 'blanco_b', 'rojo_b')):
        X = np.linspace(.07 + 1.25 * i, .07 + 1.25 * (i + 1), 6); w = lambda x: .10 + .20 * sin(x * 2.1) * min(1, x / 1.2); d = lambda x: -.05 * x * x * .55
        for lado in (1, -1): s.malla([[(x, w(x) - .008 * lado, 28.1 + d(x)) for x in X[::lado]], [(x, w(x) - .008 * lado, 30.3 + d(x)) for x in X[::lado]]], m, suave=True)
        if i == 1:
            with s.nivel(2): s.bulto(1.95, w(1.95), 29.2 + d(1.95), .26, .03, .30, 'bronce', 8, 4)
    # el cuerpo de cantera que queda detrás del reloj
    s.muro((-4.1, 14.5), (-4.1, .6), AZ - .2, 19.0, M); s.muro((4.1, .6), (4.1, 14.5), AZ - .2, 19.0, M); s.muro((4.1, 14.5), (-4.1, 14.5), AZ - .2, 19.0, M); s.plano([(-4.1, .62, 13.6), (4.1, .62, 13.6), (4.1, .62, 19.0), (-4.1, .62, 19.0)], M); s.tapa(rect(-4.1, .6, 4.1, 14.5), 19.0, 'azotea'); s.nivel_(2, lambda: s.barrido([(4.1, .8), (4.1, 14.5), (-4.1, 14.5), (-4.1, .8)], [(0, -.5), (.10, -.42), (.10, -.26), (.30, -.12), (.30, .06), (-.25, .1)], C, False, 19.0))

def pabellon(s, e):
    """Pabellón de esquina: pilastras, tablero ciego con dos bocas de cañón, balcón corrido y cornisa."""
    x0, x1 = (-MED, -MED + PAB) if e < 0 else (MED - PAB, MED); y0, y1 = -SAL, 3.4; lados = [((x0, y0), (x1, y0), PAB, 1)] + ([((x1, y0), (x1, .0), SAL, 0), ((x0, y1), (x0, y0), y1 - y0, 1), ((x1, y1), (x0, y1), PAB, 2)] if e < 0 else [((x0, 0), (x0, y0), SAL, 0), ((x1, y0), (x1, y1), y1 - y0, 1), ((x1, y1), (x0, y1), PAB, 2)])
    for a, b, an, t in lados:
        if t == 2: s.muro(a, b, 11, ZF, M); continue
        m = an / 2; w = 1.3 if t else .7; s.muro_(a, b, -1.2, ZF, M, [dict(tipo='rect', u=m if t else m, z=Z1, w=w, h=3.1, prof=.42, hoja=dict(mat='ventana_p', hojas=2 if t else 1, cols=1, filas=4, zoclo=.75, cortina=3))], marco=None)
        with s.cara(a, b):
            with s.nivel(2):
                for u in ((.38, an - .38) if t else (an - .38,)): estria(s, u, .62, 1.12, 5.36, .13, 3); estria(s, u, .62, Z1, ZF - 1.75, .13, 3); s.corte(u - .31, u + .31, ZF - 1.77, [(.13, 0), (.2, .06), (.2, .14), (.26, .2), (.26, .28), (.13, .3)], C)
                for g in (-1, 1): estria(s, m + g * (w / 2 + .24), .40, Z1, Z1 + 3.06, .12); s.corte(m + g * (w / 2 + .24) - .2, m + g * (w / 2 + .24) + .2, Z1 + 3.04, [(.12, 0), (.18, .05), (.18, .12), (.23, .18), (.23, .25), (.12, .26)], C)
                s.placa([(m - w / 2 - .44, Z1 + 3.28), (m + w / 2 + .44, Z1 + 3.28), (m + w / 2 + .44, Z1 + 3.54), (m - w / 2 - .44, Z1 + 3.54)], .14, C)
                s.corte(.06, an - .06, 11.42, [(.13, 0), (.2, .06), (.36, .16), (.36, .26), (.12, .31)], C); estria(s, m, an - 1.5 if t else an - .9, 11.76, ZF + .06, .12, 11 if t else 3)
                if t: s.barrido([(1.0, 0), (1.0, -.001), (an - 1.0, -.001), (an - 1.0, 0)], [(0, 5.02), (.10, 5.06), (.10, 5.16), (0, 5.2)], C, False); s.moldura([(1.0, 0, 2.9), (an - 1.0, 0, 2.9), (an - 1.0, 0, 4.9), (1.0, 0, 4.9)], (0, -1, 0), [(0, 0), (0, .07), (.12, .07), (.12, 0)], C, True); s.corte(1.0, an - 1.0, 1.5, [(.03, 0), (.12, .06), (.26, .18), (.26, .30), (.05, .36)], C); [s.tubo([(m + g * .72, .05, 2.42), (m + g * .72, -.22, 2.42)], [.17, .2], C, 10) for g in (-1, 1)]; [s.disco(m + g * .72, -.225, 2.42, .12, 'hueco', 10) for g in (-1, 1)]
    per = [(x1, .0), (x1, y0), (x0, y0), (x0, y1)][::-1] if e < 0 else [(x0, 0), (x0, y0), (x1, y0), (x1, y1)]; s.barrido(per, CORNISA, 'patina', False, ZC); s.barrido(per, [(.26, -1.4), (.26, .74), (.33, .80), (.36, .92), (.33, 1.03), (.20, 1.10), (0, 1.14)], Z, False)
    with s.nivel(2): s.barrido(per, [(0, 5.34), (.08, 5.38), (.08, 5.52), (.22, 5.62), (.22, 5.74), (.05, 5.80), (.05, 6.2), (.16, 6.28), (.20, 6.42), (.46, 6.52), (.52, 6.66), (.82, 6.74), (.82, 6.88), (.78, Z1), (0, Z1)], C, False)
    o = .76; q = [(x1 + o, 0), (x1 + o, y0 - o), (x0 - o, y0 - o), (x0 - o, y1)][::-1] if e < 0 else [(x0 - o, 0), (x0 - o, y0 - o), (x1 + o, y0 - o), (x1 + o, y1)]; s.barandal(q, Z1 - .01, 1.04, 'baranda_p', F); s.roseta((x0 + x1) / 2, Z1 + .53, .30, F, y0 - o - .02, 8, .05); s.tapa(rect(x0, y0, x1, y1), AZ, 'azotea')

def sencillo(s, x):
    """El vano de los costados: los mismos marcos, lisos."""
    s.caja(x - 1.6, -.85, Z1 - .20, x + 1.6, .02, Z1 - .02, C); s.barandal([(x - 1.52, -.04), (x - 1.52, -.77), (x + 1.52, -.77), (x + 1.52, -.04)], Z1 - .02, 1.04, 'baranda_p', F, poste=False)
    with s.nivel(2):
        s.corte(x - 1.3, x + 1.3, Z1 - .62, [(.04, 0), (.14, .06), (.30, .18), (.50, .32), (.50, .42)], C); s.corte(x - 1.3, x + 1.3, 1.95, [(.06, 0), (.24, .14), (.32, .22), (.32, .32), (.06, .36)], C)
        for z0, z1 in ((2.31, 4.90), (Z1, ZV)):
            for e in (-1, 1): friso(s, x + e * 1.08, .42, z0, z1, .11)
            s.placa([(x - 1.34, z1), (x + 1.34, z1), (x + 1.34, z1 + .34), (x - 1.34, z1 + .34)], .14, C); s.corte(x - 1.34, x + 1.34, z1 + .34, [(.14, 0), (.34, .14), (.34, .24), (.10, .28)], C)
# La calle Maestranza, de norte a sur, en metros desde la esquina de Morelos. Medido con perspectiva en cinco fotos de calle de KartaView (recorrido 1222693, 2 de junio de 2018), entre las dos esquinas del contorno de OpenStreetMap: con medio metro de duda
TRAS = (7.27, 15.67, 21.49, 26.6, 33.04, 44.41, 48.74, 53.54, 57.29, 61.04, 66.4); PUERTA = 38.3 - LAD; OVALO = (29.95, 5.95)
def vano_atras(s):
    """Un vano de Maestranza: abajo, reja y repisón doble; arriba, ventana de arco rebajado con su balcón. De los balcones se ven los del sur, el de junto al óvalo y el de la puerta; los otros cuatro del norte se suponen iguales."""
    s.caja(-1.6, -.85, Z1 - .20, 1.6, .02, Z1 - .02, C); s.barandal([(-1.52, -.04), (-1.52, -.77), (1.52, -.77), (1.52, -.04)], Z1 - .02, 1.04, 'baranda_p', F, poste=False)
    with s.nivel(2):
        s.corte(-1.3, 1.3, Z1 - .72, [(.04, 0), (.14, .06), (.14, .16), (.30, .26), (.50, .42), (.50, .52)], C)
        s.corte(-1.38, 1.38, 1.94, [(.03, 0), (.24, .11), (.36, .18), (.36, .30), (.06, .34)], C); s.corte(-1.26, 1.26, 1.44, [(.02, 0), (.20, .16), (.20, .27), (.04, .31)], C)
        for e in (-1, 1): friso(s, e * 1.08, .46, 2.28, 4.90, .13); friso(s, e * 1.04, .44, Z1, 9.95, .13)
        s.placa([(-1.34, 4.90), (1.34, 4.90), (1.34, 5.24), (-1.34, 5.24)], .15, C); s.corte(-1.34, 1.34, 5.24, [(.15, 0), (.34, .14), (.34, .24), (.10, .28)], C)
        s.placa([(-1.30, 9.95), (1.30, 9.95), (1.30, 10.30), (-1.30, 10.30)], .15, C); s.corte(-1.34, 1.34, 10.30, [(.15, 0), (.22, .08), (.46, .22), (.46, .36), (.10, .42)], C)
    s.reja(-.82, .82, 2.47, 4.85, .14, 'reja_p', 2)
def portada_atras(s):
    """La puerta de Maestranza: hojas de madera, dos pilastras con capiteles en dos cuerpos y el balcón encima."""
    s.plano([(-1.2, .57, -.44), (1.2, .57, -.44), (1.2, .57, 3.85), (-1.2, .57, 3.85)], 'hueco'); puerta(s, 0, -.44, 2.3, 4.24, .5); s.caja(-1.16, -.30, -1.2, 1.16, .52, -.44, C)
    for e in (-1, 1):
        x = e * 1.62
        with s.nivel(2):
            s.caja(e * 1.16, -.265, -1.2, e * 2.0, .02, 1.0, C); s.caja(x - .46, -.36, -1.2, x + .46, -.26, 1.0, C); s.corte(x - .46, x + .46, .86, [(.36, 0), (.42, .05), (.42, .12), (.33, .16)], C)
            estria(s, x, .84, 1.0, 3.56, .30); estria(s, x, .76, 4.16, 5.16, .26)
            for z, q in ((3.54, 1.), (5.14, .9)): s.corte(x - .42 * q, x + .42 * q, z, [(.30, 0), (.36, .05), (.32, .12), (.42, .22), (.36, .30), (.50, .42), (.54, .50), (.54, .60), (.28, .64)], C)
            s.placa([(x - .40, 5.74), (x + .40, 5.74), (x + .40, 6.02), (x - .40, 6.02)], .34, C)
    with s.nivel(2):
        s.placa([(-1.2, 3.80), (1.2, 3.80), (1.2, 4.10), (-1.2, 4.10)], .12, C); s.placa([(-1.0, 4.30), (1.0, 4.30), (1.0, 5.02), (-1.0, 5.02)], .08, C); s.corte(-1.2, 1.2, 5.16, [(.10, 0), (.16, .06), (.24, .20), (.24, .30), (.08, .36)], C)
        s.corte(-2.0, 2.0, 5.98, [(.34, 0), (.40, .06), (.40, .18), (.54, .30), (.66, .50), (.80, .62), (.80, .78)], C)
    s.caja(-2.55, -1.05, Z1 - .20, 2.55, .02, Z1 - .02, C); s.barandal([(-2.47, -.04), (-2.47, -.97), (2.47, -.97), (2.47, -.04)], Z1 - .02, 1.04, 'baranda_p', F, poste=False)
    with s.nivel(2):
        for e in (-1, 1): friso(s, e * 1.14, .5, Z1, 10.05, .15)
        s.placa([(-1.46, 10.05), (1.46, 10.05), (1.46, 10.42), (-1.46, 10.42)], .17, C); s.corte(-1.5, 1.5, 10.42, [(.17, 0), (.24, .08), (.48, .22), (.48, .36), (.10, .42)], C)
def maestranza(s):
    """El muro de atrás. La columna de la esquina con Pedro Moreno, de «Centro histórico de Guadalajara (Jalisco).jpg», de Juan Carlos Fonseca Mata (Wikimedia Commons, CC BY-SA 4.0); lo demás, de KartaView."""
    a, b = (LAD, FON), (-LAD, FON); U = [2 * LAD - q for q in TRAS]; P = LAD - PUERTA; ho = dict(mat='ventana_p', hojas=2, cols=1, marco=.12); hs = []
    for i, u in enumerate(U): hs += [dict(tipo='rebajado', u=u, z=Z1, w=1.6, h=2.95, f=.34, prof=.4, hoja=dict(ho, mat='ventana_r' if i % 4 == 2 else 'ventana_p', filas=4, zoclo=.75, cortina=(1, 0, 2, 1)[i % 4])), dict(tipo='rect', u=u, z=2.45, w=1.7, h=2.42, prof=.4, hoja=dict(ho, filas=3, cortina=3))]
    hs += [dict(tipo='rebajado', u=P, z=Z1, w=1.75, h=3.05, f=.36, prof=.4, hoja=dict(ho, filas=4, zoclo=.75, cortina=1)), dict(tipo='rect', u=P, z=-.44, w=2.3, h=4.24, prof=.52, hoja=None, jamba=C)]
    s.muro_(a, b, -1.2, ZC, M, hs, marco=None)
    with s.cara(a, b):
        s.repite(lambda: vano_atras(s), [(u, 0, 0) for u in U])
        with s.en(P, 0, 0), s.fino(1.8): portada_atras(s)
        V = sorted(U + [P]); s.repite(lambda: canon(s, 0, ruedas=False), [((p + q) / 2, 0, 0) for p, q in zip(V, V[1:])])
        x, z = 2 * LAD - OVALO[0], OVALO[1]; A = np.linspace(2 * pi, 0, 21); e = lambda d, h: [(x + (.50 + d) * cos(t), -h, z + (.68 + d) * sin(t)) for t in A]
        with s.nivel(2), s.fino(2.4): s.malla([e(0, .03), e(.03, .11), e(.13, .14), e(.20, .10), e(.22, 0)], C, suave=False); s.plano(e(.01, .03)[:0:-1], C)
    # el pilar de la esquina con Morelos y la columna de la esquina con Pedro Moreno
    with s.fino(1.6): per = [(-LAD + 1.2, FON), (-LAD, FON), (-LAD, FON - .7)]; s.barrido(per, [(.13, 1.05), (.13, 2.62), (.20, 2.70), (.20, 2.80), (.32, 2.94), (.32, 3.06), (0, 3.12)], C, False)
    with s.fino(1.6):
        x, y = LAD - .14, FON - .14; r = .46; s.caja(x - r, y - r, 1.0, x + r, y + r, 2.62, C, tapa=False)
        s.barrido(rect(x - r, y - r, x + r, y + r), [(0, 2.60), (.07, 2.68), (.07, 2.78), (.17, 2.90), (.17, 3.0), (-.14, 3.06)], C)
        s.torno([(.36, 3.02), (.38, 3.12), (.30, 3.20), (.33, 3.28), (.27, 3.36), (.25, 6.30), (.30, 6.36), (.30, 6.44), (.26, 6.50)], C, x, y, n=14); q = .34
        s.barrido(rect(x - q, y - q, x + q, y + q), [(-.1, 6.46), (0, 6.52), (.05, 6.66), (.17, 6.82), (.17, 6.96), (-.1, 7.02)], C)
        s.torno([(.36, 0), (.38, .10), (.30, .18), (.33, .28), (.27, .36), (.24, 4.62), (.30, 4.68), (.30, 4.78), (.25, 4.84), (.26, 5.08), (.36, 5.24), (.44, 5.44), (.44, 5.60), (.52, 5.72), (.52, 5.93)], C, x, y, 7.0, n=14)
def costados(s):
    """Los costados de Morelos y Pedro Moreno: el mismo orden, más sencillo."""
    n = 10; L = FON - 3.4; U = [L * (i + .5) / n for i in range(n)]
    for a, b in (((-LAD, FON), (-LAD, 3.4)), ((LAD, 3.4), (LAD, FON))):
        ho = dict(mat='ventana_p', hojas=2, cols=1, marco=.12); s.muro_(a, b, -1.2, ZF, M, [q for i, u in enumerate(U) for q in (dict(tipo='rect', u=u, z=Z1, w=1.65, h=ZV - Z1, prof=.4, hoja=dict(ho, mat='ventana_r' if i % 3 == 1 else 'ventana_p', filas=4, zoclo=.75, cortina=(1, 2, 0)[i % 3])), dict(tipo='rect', u=u, z=2.45, w=1.7, h=2.42, prof=.4, hoja=dict(ho, filas=3, cortina=3)))], marco=None)
        with s.cara(a, b):
            s.repite(lambda: sencillo(s, 0), [(u, 0, 0) for u in U]); s.repite(lambda: canon(s, 0, ruedas=False), [(u + L / n / 2, 0, 0) for u in U[:-1]]); s.repite(lambda: guerrero(s, 0, 0, 0, .92, True), [(u + L / n / 2, .12, ZC) for u in U[:-1]])
    maestranza(s); v = [(LAD, 3.4), (LAD, FON), (-LAD, FON), (-LAD, 3.4)]; s.barrido(v, CORNISA, 'patina', False, ZC); s.barrido(v[:2] + [(PUERTA + 2.05, FON)], ZOCLO, Z, False); s.barrido([(PUERTA - 2.05, FON)] + v[2:], ZOCLO, Z, False)   # el zócalo se corta en la puerta; dan la vuelta por Maestranza

def azotea(s):
    """Azoteas, el patio de arcos y el patio techado de vidrio."""
    p1, p2 = (-27.5, 10., -6.5, 35.), (6.4, 11.4, 20.4, 28.8); s.tapa([(-LAD, 3.4), (-MED + PAB, 3.4), (-MED + PAB, 0), (MED - PAB, 0), (MED - PAB, 3.4), (LAD, 3.4), (LAD, FON), (-LAD, FON)], AZ, 'azotea', [rect(*p1), rect(*p2)])
    x0, y0, x1, y1 = p1; c = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    for i in range(4):   # el patio de naranjos: dos pisos de arcos
        a, b = c[i], c[(i + 1) % 4]; l = hypot(b[0] - a[0], b[1] - a[1]); k = round(l / 4.2); nx, ny = (b[1] - a[1]) / l * .62, -(b[0] - a[0]) / l * .62; s.muro((a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), 0, AZ, M)
        with s.nivel(2): s.muro(a, b, 0, AZ + .5, M, [dict(tipo='arco', u=l * (j + .5) / k, z=z, w=l / k - 1.0, h=h, n=4, prof=.6, fondo='hueco') for j in range(k) for z, h in ((.05, 5.2), (Z1, 4.6))])
        with s.cara(a, b): s.barrido([(0, 0), (l, 0)], [(0, 6.1), (.18, 6.2), (.18, 6.4), (0, 6.5)], C, False); s.barrido([(0, 0), (l, 0)], [(0, AZ - .2), (.24, AZ), (.24, AZ + .3), (-.3, AZ + .5), (-.3, AZ)], C, False)
    s.tapa(rect(*p1), .05, 'laja'); m = (x0 + x1) / 2, (y0 + y1) / 2; s.torno([(2.4, .05), (2.4, .7), (2.15, .75), (2.05, .45)], C, *m, 0, n=8, suave=False); s.tapa([(m[0] + 2.05 * cos(pi * i / 4), m[1] + 2.05 * sin(pi * i / 4)) for i in range(8)], .5, 'agua')
    for u, v in ((-6, -7), (6, -7), (-6, 7), (6, 7)): s.planta('naranjo', m[0] + u, m[1] + v, 0, 5.2)
    x0, y0, x1, y1 = p2[0] - .6, p2[1] - .6, p2[2] + .6, p2[3] + .6; q = rect(x0, y0, x1, y1); s.prisma(q, AZ - .1, 16.6, 'blanco_p'); v = .5; m = ((x0 + x1) / 2, (y0 + y1) / 2, 20.6); w = [(x0 - v, y0 - v, 16.5), (x1 + v, y0 - v, 16.5), (x1 + v, y1 + v, 16.5), (x0 - v, y1 + v, 16.5)]; [s.plano([w[i], w[(i + 1) % 4], m], 'vidriera') for i in range(4)]; s.tapa([t[:2] for t in w], 16.49, 'blanco_p', abajo=True)
    for a, b, c, d, z in ((-26, 40, -4, 60, 19.5), (-2, 38, 22, 52, 17.2), (24, 40, 33, 66, 16.0)): s.prisma(rect(a, b, c, d), AZ - .1, z, 'blanco_p', False); s.nivel_(2, lambda: s.barrido(rect(a, b, c, d), [(0, -.3), (.16, -.2), (.16, .1), (-.2, .3), (-.2, 0)], C, z=z)); s.tapa(rect(a, b, c, d), z, 'azotea')

def modela(s):
    with s.fino(1.5): portada(s)
    frente(s)
    with s.fino(1.1): pabellon(s, -1); pabellon(s, 1)
    with s.fino(.45): costados(s)
    with s.fino(.3): azotea(s)
    for x in (-30, -25, -14, -8.4, 8.4, 14, 25, 30): s.foco(x, -1.5, .3, (x, .3, 11), 6, 70)
    for e in (-1, 1): s.foco(e * 2.4, -3.2, .3, (e * 1.6, 0, 9), 9, 60); s.foco(e * 35.4, -4.6, .3, (e * 35.4, -2.4, 9), 6, 70); s.foco(e * 1.6, -2.0, 14.3, (e * .8, 0, 18), 2.2, 100)
    s.foco(0, 3.5, 4.4, None, .9)

VISTAS = dict(
    f165=dict(ojo=(42.85, -105.07, 22.97), mira=(-6.02, -21.69, -2.69), f=70.75, tam=(1920, 1440)),
    frente=dict(ojo=(0, -62, 16), mira=(0, 0, 7.5), f=52, tam=(1800, 900)),
    portada=dict(ojo=(-9, -17, 1.7), mira=(.5, 0, 9.6), f=66, tam=(1100, 1300)),
    esquina=dict(ojo=(-16, -9, 1.7), mira=(4, 0, 7.2), f=68, tam=(1280, 960)),
    copete=dict(ojo=(-9.5, -13.5, 1.7), mira=(.3, 0, 15.2), f=49, tam=(1280, 960)),
    aire=dict(ojo=(-60, -70, 60), mira=(0, 25, 4), f=46, tam=(1300, 1000)),
    kv67=dict(ojo=(-43.28, 89.98, 1.35), mira=(-41.64, 80.20, 0.10), f=67.84, tam=(1920, 1080), giro=-1.05),
    kv68=dict(ojo=(-38.17, 79.79, 1.29), mira=(-32.45, 71.70, -0.04), f=67.84, tam=(1920, 1080), giro=-1.32),
    kv69=dict(ojo=(-28.94, 75.15, 1.40), mira=(-19.20, 73.30, 0.07), f=67.84, tam=(1920, 1080), giro=-0.12),
    kv71=dict(ojo=(-11.86, 75.27, 1.32), mira=(-1.97, 76.05, 0.06), f=67.84, tam=(1920, 1080), giro=1.14),
    kv72=dict(ojo=(3.37, 75.16, 1.12), mira=(13.26, 75.97, -0.13), f=67.84, tam=(1920, 1080), giro=0.51),
    maestranza=dict(ojo=(0, 122, 9), mira=(0, 71, 6.8), f=74, tam=(2000, 620)),
    puerta_atras=dict(ojo=(-9, 84, 1.7), mira=(1.5, 71, 5.8), f=70, tam=(1100, 1200)),
    pedro_moreno=dict(ojo=(44, 82, 1.7), mira=(33, 70, 6.2), f=74, tam=(1100, 1300)))
