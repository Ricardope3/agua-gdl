"""Casona francesa: cantera rosada con la junta corrida abajo y tableros de ladrillo arriba, pabellón de mansarda de pizarra, logia de columnas pareadas, escalera doble bajo una marquesina de vidrio y torre redonda con mirador.
No copia una casa: se inspira en frentes de Guadalajara vistos en fotos. La escalera doble y sus balaustres, en una casa blanca de la colonia Americana; las columnas y la cornisa de canes, en otra de dos pisos de esa colonia; la junta corrida, el zócalo oscuro y los balcones de fierro con panza, en la Casa López Rosales; los óvalos con festones y las coronas de las claves, en la esquina junto a la torre de rectoría; las copas del pretil, en la Escuela de Conservación; los tableros de ladrillo entre cantera, en una casa de terraza con balaustres (KartaView 10269961/99). Son dibujo la mansarda, la torre con mirador, la marquesina de vidrio, los azulejos, las lámparas y todo el jardín. El frente mira hacia -y y z = 0 es más o menos el terreno."""
from math import degrees
from casona_kit import *
import casona_jardin as J

mat('rosa', '#dcc8bd', '#d0b9ad', '#8f766a', 'surcos', (1.6, 1.68), 1.)
mat('rosa_l', '#dcc8bd', '#cfb8ac', '#9b8074', 'veta', 1.6, .25)
mat('ladrillo_f', '#a96f60', '#b98071', '#dccbbf', 'ladrillo', (1., .7), .6)
mat('blanca', '#e2e5e7', '#d4d8db', '#a7adb2', 'veta', 1.6, .2)
mat('basa', '#8f8b89', '#7e7a78', '#575351', 'sillar', (1.6, 1.68), .9)
mat('escalon', '#bdb6ae', '#aea69e', '#7f7770', 'veta', 1.6, .3)
mat('pizarra', '#5c7a74', '#739388', '#3a5150', 'escama', 2., 1.)
mat('pizarra_c', '#869d99', '#9aafa8', '#5f7672', 'escama', 2., 1.)
mat('persiana_f', '#5f8a7d', '#527b6f', '#36564c', 'persiana', .8, 1.)
mat('florero_c', *('#d9cfb8',) * 3, clase='azulejo', capa='florero', paso=(.80, 1.20))
mat('piso_f', '#e6dfd4', '#c8a597', '#99857a', 'cuadro', 2.4, .5)
mat('grava_f', '#e4d8c6', '#d3c5b1', '#b8a994', 'grava', 1.5, .5); mat('grava_c', '#d6c6af', '#bba78d', '#8f7d67', 'grava', 1.1, .9); mat('huella_f', '#b9a88f', '#a8967d', '#87765f', 'grava', 2.4, .3); mat('borde_f', '#8a7d6e', '#786c5e', '#574e43', 'veta', 1.2, .3)
mat('vino', '#7d2b35', '#712530', rel=.05); mat('crema_c', '#efe4cf', '#e6d9c2', rel=.05); mat('cromo', '#c7cccd', '#aeb5b8', rel=.05); mat('llanta', '#2d2c30', '#242327', rel=.1); mat('vidrio_c', '#3a4a52', '#2f3e46', rel=.05); mat('faro_c', '#f6efdc', rel=.05)
follaje('f_glicina', 'florida', '#4c7a42', '#8fb566', '#9a86d8')
mat('plomo', '#9ba7ac', '#8a969c', rel=.1)
mat('vidrio_v', '#a9d2cd', '#8dbdb8', rel=.1)
calado('h_latigo', 'latigo', '#2b5247'); calado('h_claro', 'latigo', '#e4e2da'); calado('cresta', 'verja_f', '#2b5247'); calado('v_f', 'verja_f', '#2f5a4a')
pon_madera('ventana_f', '#b9cabd', c2='#f3ead8')

RO, LI, LA, BL, BA, ES, EC, FE = 'rosa', 'rosa_l', 'ladrillo_f', 'blanca', 'basa', 'pizarra', 'pizarra_c', 'fierro_v'
P, Z1, Z2, ZC, ZF = 1.2, 5.7, 9.9, 10.65, 9.28   # piso de abajo, piso de arriba, pie y filo de la cornisa, friso (múltiplo del azulejo de 32 cm)
V = lambda c=2, f=4, **k: dict(mat='ventana_f', cols=c, filas=f, **k)
MARCO = lambda an: [(0, -.02), (0, .05), (an * .42, .05), (an * .50, .02), (an * .80, .08), (an, .08), (an, 0)]

# ---- piezas ----
def balaustre(h, a, r, mat=BL, n=5): h.torno([(r * .92, 0), (r * .5, a * .13), (r, a * .37), (r * .42, a * .78), (r * .88, a)], mat, n=n, filo=80)
def copa(h, x, y, z, a, mat=BL, n=8, flor=False):
    """Copa de cantera: con su tapa en punta en el pretil, o abierta y con geranios."""
    h.torno([(.17 * a, 0), (.17 * a, .07 * a), (.07 * a, .15 * a), (.25 * a, .42 * a), (.25 * a, .60 * a), (.33 * a, .72 * a), (.25 * a, .73 * a), (0, .66 * a)] if flor else [(.16 * a, 0), (.16 * a, .07 * a), (.07 * a, .14 * a), (.27 * a, .40 * a), (.28 * a, .52 * a), (.15 * a, .63 * a), (.20 * a, .68 * a), (0, a)], mat, x, y, z, n=n, filo=50)
    if flor: J.ramo(h, x, y, z + a * .92, a * .46, 'f_geranio', 9)
def corre(h, pts, perfil, mat):
    """Un perfil (a la derecha, alto) que corre por una línea que sube o da vuelta; alto None: hasta el suelo."""
    q = np.array(pts, float); d = np.gradient(q[:, :2], axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
    h.malla([[(p[0] + t[1] * s, p[1] - t[0] * s, -1.2 if z is None else p[2] + z) for p, t in zip(q, d)] for s, z in perfil], mat, suave=False)
def baranda(h, pts, alto=.9, cada=.26, r=.072, mat=BL, muro=None, ini=.2, fin=.2, n=5):
    """Balaustrada sobre una línea curva o inclinada (x, y y el piso); muro: el material de la zanca, si baja hasta el suelo."""
    q = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; k = max(1, int((l[-1] - ini - fin) / cada)); t = ini + (l[-1] - ini - fin) * (np.arange(k) + .5) / k; b = None if muro else 0.
    corre(h, pts, [(.12, b), (.12, .13), (-.12, .13), (-.12, b)], muro or mat)
    with h.nivel(2): corre(h, pts, [(.12, alto - .14), (.12, alto - .03), (.06, alto), (-.06, alto), (-.12, alto - .03), (-.12, alto - .14), (.12, alto - .14)], mat)
    h.repite(lambda: balaustre(h, alto - .27, r, mat, n), [(float(np.interp(v, l, q[:, 0])), float(np.interp(v, l, q[:, 1])), float(np.interp(v, l, q[:, 2])) + .13) for v in t])
def cornisa(h, c, z, alto=.75, vuelo=.5, cerrado=False, cada=.5, d=.15):
    """Cornisa de canes: arquitrabe, friso, un can de cantera cada medio metro y la corona."""
    v, a = vuelo, alto; h.barrido(c, [(0, 0), (.14 * v, .02), (.14 * v, .20 * a), (.04 * v, .25 * a), (.04 * v, .55 * a), (.20 * v, .62 * a), (.20 * v, .73 * a), (.86 * v, .74 * a), (.86 * v, .87 * a), (v, .97 * a), (v, a), (0, a + .02)], BL, cerrado, z); w, y0, y1, t, b0, b1 = d / 2, -.04 * v, -.76 * v, .735 * a, .46 * a, .63 * a
    def can(): h.plano([(-w, y1, b1), (w, y1, b1), (w, y1, t), (-w, y1, t)], BL); h.plano([(-w, y0, b0), (w, y0, b0), (w, y1, b1), (-w, y1, b1)], BL); h.plano([(w, y0, b0), (w, y0, t), (w, y1, t), (w, y1, b1)], BL); h.plano([(-w, y1, b1), (-w, y1, t), (-w, y0, t), (-w, y0, b0)], BL)
    for p, q in zip(c, [*c[1:], *c[:cerrado]]):
        L = hypot(q[0] - p[0], q[1] - p[1]); k = int(L / cada + .35)
        if k:
            with h.en(p[0], p[1], z, degrees(atan2(q[1] - p[1], q[0] - p[0]))), h.nivel(2): h.repite(can, [((j + .5) * L / k, 0, 0) for j in range(k)])
def columna(h, x, y, z0, z1, r, mat=BL, n=10):
    """Columna con basa, éntasis y un capitel de hojas con volutas en las esquinas."""
    H = z1 - z0; k = 2.1 * r; zc = H - k; h.torno([(1.42 * r, 0), (1.42 * r, .36 * r), (1.14 * r, .56 * r), (1.22 * r, .78 * r), (r, 1.06 * r), (.98 * r, zc * .42), (.84 * r, zc - .08 * r), (.98 * r, zc), (.84 * r, zc + .03 * r)], mat, x, y, z0, n=n, filo=40)
    with h.en(x, y, z0 + zc), h.nivel(2):
        A = [2 * pi * i / 12 for i in range(13)]; h.malla([[(r * (R + a * cos(6 * t + q)) * cos(t), r * (R + a * cos(6 * t + q)) * sin(t), f * k) for t in A] for f, R, a, q in ((0, .86, 0, 0), (.22, 1.08, .10, 0), (.36, 1.24, .20, 0), (.38, 1.0, .02, 0), (.60, 1.20, .12, pi), (.72, 1.34, .20, pi), (.75, 1.08, 0, 0), (.86, 1.24, 0, 0))], mat, cerrada=True, suave=False)
        q = 1.42 * r; h.prisma(rect(-q, -q, q, q), .86 * k, k, mat, base=mat)
        for i in range(4):
            a = pi / 4 + i * pi / 2
            with h.en(1.46 * r * cos(a), 1.46 * r * sin(a), k * .74, degrees(a)): h.tubo([(0, -.13 * r, 0), (0, .13 * r, 0)], .19 * r, mat, 6)
def fuste(h, x, y, z0, z1, r, mat=BL, n=7): H = z1 - z0; h.torno([(1.36 * r, 0), (1.36 * r, .45 * r), (r, 1.1 * r), (.84 * r, H - 1.6 * r), (1.0 * r, H - 1.4 * r), (1.36 * r, H - .5 * r), (1.36 * r, H)], mat, x, y, z0, n=n, filo=40)
def boton(h, x, z, rx, rz, alto, mat=BL, y=0., n=9):
    """Media almendra pegada al muro."""
    A = [2 * pi * i / n for i in range(n + 1)]; h.malla([[(x + rx * k * cos(t), y - alto * a, z + rz * k * sin(t)) for t in A] for k, a in ((1, 0), (.74, .72), (0, 1))], mat, cerrada=True)
def voluta(h, x, z, l, g, lado=1, an=.06, alto=.05, y=0., mat=BL, v=.62, m=15): p = he.rizo(x, z, l, g, v, lado); h.cinta(p[np.round(np.linspace(0, len(p) - 1, m)).astype(int)], an, alto, mat, y)
def cartela(h, x, z, w, y=0., mat=BL, rizos=True):
    """Óvalo entre rizos, con su hoja arriba y su gota abajo."""
    with h.nivel(3):
        boton(h, x, z, w * .25, w * .34, .12, mat, y); h.cinta([(x + w * .35 * cos(t), z + w * .45 * sin(t)) for t in np.linspace(0, 2 * pi, 13)], w * .13, .07, mat, y)
        for e in (-1, 1):
            if rizos: voluta(h, x + e * w * .27, z - w * .43, w * .64, 90 - e * 66, e, w * .11, .06, y, mat); voluta(h, x + e * w * .31, z + w * .37, w * .46, 90 - e * 40, -e, w * .09, .05, y, mat, m=13)
            h.hoja(x + e * w * .06, z + w * .42, w * .38, w * .22, 90 - e * 42, mat, y, .06)
        h.hoja(x, z + w * .42, w * .48, w * .30, 90, mat, y, .09); h.hoja(x, z - w * .44, w * .42, w * .24, -90, mat, y, .06)
def feston(h, x0, x1, z, cuelga, y=0., an=.13, alto=.08):
    """Festón de flores entre dos botones, con sus cintas."""
    with h.nivel(3):
        h.guirnalda(x0, x1, z, cuelga, BL, y, an, alto, False)
        for x, e in ((x0, -1), (x1, 1)): boton(h, x, z, an * .52, an * .52, alto, BL, y, 7); h.cinta([(x + e * .02, z - .05), (x + e * .06, z - .16), (x + e * .01, z - .16 - .12 * abs(x1 - x0))], [.06, .08, .03], .03, BL, y)
def clave(h, u, z, an, corona=True, y=0.):
    """Piedra clave con su hoja; corona: un aro de laurel que la abraza."""
    w, a = an * 1.35, an + .18; h.clave(u, z, w, a, BL, .13, y, hoja=False); h.hoja(u, z + a * .95, a * .9, w * .74, -90, BL, y - .13, .06)
    if corona: h.cinta([(u + w * .86 * cos(t), z + a * .46 + w * .86 * sin(t)) for t in np.linspace(0, 2 * pi, 10)], .075, .10, BL, y - .05)
def gala(h, u, z, a=1.5, w=.8, y=0.):
    cartela(h, u, z, w, y)
    for e in (-1, 1): feston(h, *sorted((u + e * w * .62, u + e * a)), z + .10, .26, y)
def cresta(h, c, z, alto=.7, cerrado=True):
    """Crestería de fierro: la parte de arriba de la verja."""
    with h.nivel(2):
        for a, b in zip(c, [*c[1:], *c[:cerrado]]):
            l = hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(l * .78 / alto))
            with h.cara(a, b, z): h.lamina([(0, 0, 0), (l, 0, 0), (l, 0, alto), (0, 0, alto)], 'cresta', [(0, .62), (k, .62), (k, .995), (0, .995)])
def aguja(h, x, y, z, a=1.6, mat='oro'): h.torno([(.12, 0), (.05, a * .10), (.04, a * .46), (.10, a * .55), (.03, a * .63), (0, a)], mat, x, y, z, n=6)
def lucarna(h, y1=1.5, n=10):
    """Buhardilla de arco con volutas a los lados y una venera arriba. De pie en el origen, mira hacia -y."""
    W, H = 1.0, 1.95; o = vano('arco', 0, .30, W, H, n); h.losa(vano('arco', 0, 0, 1.72, 2.52, n), 0, y1, BL, atras=False, huecos=[o], canto='plomo'); h.cristal('arco', 0, .30, W, H, .26, 0., n, **V(2, 3))
    h.moldura([(x, 0, z) for x, z in o[1:] + o[:1]], (0, -1, 0), [(0, -.02), (0, .07), (.06, .04), (.15, .04), (.17, .09), (.19, .09), (.19, 0)], BL); h.repisa(-.80, .80, .30, BL, .14, .12)
    h.moldura([(x, 0, z) for x, z in arco(0, 1.66, .86, 0, pi, n)], (0, -1, 0), [(-.12, 0), (-.10, .12), (-.04, .22), (.08, .27), (.12, .20), (.12, -.05)], BL)
    for e in (1, -1):
        with h.en(espejo=e < 0): h.losa([(.86, 0), (1.62, 0), (1.62, .20), (1.52, .36), (1.32, .44), (1.14, .64), (1.03, .98), (.96, 1.36), (.86, 1.60)], .04, .36, BL); voluta(h, 1.20, .74, .62, -72, 1, .08, .05, .04, v=.8); copa(h, 1.42, .20, .40, .62, n=6)
    h.concha(0, 2.46, .40, BL, -.06, 6, .12); copa(h, 0, .25, 2.52, .74)
def oculo(h, y, z, w=.70, a=.96, f=1., rizos=True):
    """Ojo de buey con marco de cantera, en el techo."""
    o = vano('ovalo', 0, z, w, a, 10); h.losa(vano('ovalo', 0, z, w + .30, a + .30, 10), y, y + f, BL, atras=False, huecos=[o], canto='plomo'); h.cristal('rect', 0, z - a / 2, w, a, y + .13, 0., 4, **V(2, 2)); h.moldura([(x, y, q) for x, q in o], (0, -1, 0), [(0, -.02), (.03, .09), (.13, .07), (.15, -.02)], BL, True); h.hoja(0, z + a / 2 + .10, .38, .30, 90, BL, y - .02, .08)
    for e in (-1, 1):
        if rizos: voluta(h, e * .18, z + a / 2 + .12, .40, 90 - e * 58, -e, .07, .06, y - .02, m=12)
def poste(h, x, y, z0, z1, a=.21, mat=BL, urna=.64):
    """Pedestal con su copa de geranios."""
    c = rect(x - a, y - a, x + a, y + a); h.barrido(c, [(.05, z0), (.05, z1 - .82), (0, z1 - .78), (0, z1 - .12), (.07, z1 - .06), (.07, z1)], mat); h.tapa(rect(x - a - .07, y - a - .07, x + a + .07, y + a + .07), z1, mat)
    if urna: copa(h, x, y, z1, urna, mat, 8, True)
def chimenea(h, x, y, z, a, w=1.5, d=.7):
    c = rect(x - w / 2, y - d / 2, x + w / 2, y + d / 2); h.prisma(c, z - .5, z + a, LA, False); h.barrido(c, [(0, 0), (.06, .04), (.06, .16), (.16, .22), (.16, .34), (0, .40)], BL, True, z + a - .38); h.tapa(c, z + a + .02, 'sombra')
    for k in (-.42, 0, .42): h.torno([(.13, 0), (.16, .45), (.12, .5)], 'barro', x + k, y, z + a, n=7)
def marquesina(h, u, z, R=1.75, S=1.6, n=8, y=0., sube=.42, brazo=1.42, pie=0.):
    """Abanico de fierro y vidrio sobre una puerta: gajos, costillas, orilla calada, su viga y dos ménsulas de rizo."""
    A = np.linspace(pi, 2 * pi, n + 1); C = np.array((u, y, z + sube)); r = [np.array((u + R * cos(a), y + S * sin(a), z)) for a in A]; m = [(C + p) / 2 + (0, 0, .09) for p in r]; b = np.array((0, 0, .03)); T = lambda *q: [tuple(p) for p in q]
    for i in range(n):
        p, q, s, t = r[i], r[i + 1], m[i + 1], m[i]; l = hypot(*(q - p)[:2]); h.plano(T(p, q, s, t), 'vidrio_v'); h.plano(T(t, s, C), 'vidrio_v'); h.plano(T(q - b, p - b, t - b, s - b), 'vidrio_v'); h.plano(T(s - b, t - b, C - b), 'vidrio_v')
        with h.cara(tuple(p[:2]), tuple(q[:2]), z - .30), h.nivel(2): h.lamina([(0, 0, 0), (l, 0, 0), (l, 0, .30), (0, 0, .30)], 'h_latigo', [(i * .5, 0), (i * .5 + .5, 0), (i * .5 + .5, 1), (i * .5, 1)])
    for p, q in zip(r, m): h.tubo(T(C, q, p), .024, FE, 3, False)
    h.tubo(T(*r), .04, FE, 4); h.tubo(T(r[0], r[-1]), .05, FE, 4)
    for e in (-1, 1):
        k = u + e * brazo; h.tubo([(k, y + pie - .02, z - 1.05), (k, y + pie * .6 - .08, z - .62), (k, y - S * .27, z - .24), (k, y - S * .60, z + .02)], .032, FE, 4, False); h.tubo([(k, y - .22 + .15 * cos(t), z - .30 + .15 * sin(t)) for t in np.linspace(0, 2 * pi, 8)], .02, FE, 3, False)
def zocalo(h, c, cerrado=False): h.barrido(c, [(.16, -1.2), (.16, .05), (.10, .08), (.10, .12), (.16, .15), (.16, .47), (.10, .50), (.10, .54), (.16, .57), (.16, P - .34), (.08, P - .26), (.08, P - .10), (0, P - .02)], BA, cerrado, tapas=False)
def friso(h, c, cerrado=False):
    """Una hilada de azulejo entre dos filetes, bajo la cornisa."""
    h.barrido(c, [(0, -.10), (.06, -.08), (.06, -.01), (.02, 0)], BL, cerrado, ZF, tapas=False); h.barrido(c, [(.02, 0), (.02, .32)], 'talavera', cerrado, ZF, tapas=False); h.barrido(c, [(.02, .32), (.07, .33), (.07, .40), (.03, .42), (.03, Z2 - ZF)], BL, cerrado, ZF, tapas=False)
def cadenas(h, a, b, z0, z1, lados=(-1, 1), an=.62):
    L = hypot(b[0] - a[0], b[1] - a[1])
    with h.cara(a, b):
        for e in lados: h.cadena(*((0, an) if e < 0 else (L - an, L)), z0, z1, BL, .05, .42, .24, 0, e)
def persianas(h, u, z0, z1, w, an, l=.56):
    """Dos hojas de persiana abiertas contra el muro."""
    for e in (-1, 1): x = u + e * (w / 2 + an + .04 + l / 2); h.losa(rect(x - l / 2, z0, x + l / 2, z1), -.075, -.015, 'persiana_f', atras=False)
def faja(h, c, cerrado=False): h.barrido(c, [(0, 0), (.05, .03), (.05, .12), (.12, .18), (.12, .28), (0, .34)], BL, cerrado, Z1 - .17, tapas=False)
def balcon(h, a, b, u, w=3.5, s=.95):
    """Balcón de fierro con panza sobre dos ménsulas largas; abajo, el antepecho de la ventana y el festón."""
    with h.cara(a, b):
        z = Z1 - .15; c = [(u - w / 2, 0), (u - w / 2, -s), (u + w / 2, -s), (u + w / 2, 0)]
        for e in (-1, 1): h.mensula(u + e * 1.38, 3.20, .42, z - 3.20, .82, BL); feston(h, *sorted((u + e * .42, u + e * 1.12)), 5.32, .16, 0, .10, .07)
        h.barrido(c, [(-.17, 0), (-.06, .04), (-.06, .12), (.03, .17), (.03, .27), (-.01, .32)], BL, False, z); h.tapa(c, z + .32, 'piso_f'); h.tapa([(u + (x - u) * .90, y * .84) for x, y in c], z, BL, abajo=True)
        h.barandal([(u - w / 2 + .20, -.02), (u - w / 2 + .20, .20 - s), (u + w / 2 - .20, .20 - s), (u + w / 2 - .20, -.02)], z + .32, .98, 'h_latigo', FE, panza=.17)
        for e in (-1, 1): fuste(h, u + e * 1.16, -.05, Z1 + .17, 8.28, .10); h.corte(u + e * 1.16 - .17, u + e * 1.16 + .17, 8.28, [(0, 0), (.05, .06), (.05, .20)], BL, .12)
        h.balaustrada([(u - .95, -.15), (u + .95, -.15)], P + .06, BL, .82, .24, 9, .18, r=.062, n=5)
        for e in (-1, 1): feston(h, *sorted((u + e * .80, u + e * 1.86)), 9.06, .24, 0, .12, .08)
        for t, k in ((P + .90 + 2.85, 1.65), (Z1 + .17 + 3.12, 1.55)): h.reja(u - k / 2, u + k / 2, t - .73 * k, t, .36, 'h_claro', 1); clave(h, u, t - .03, .22)

# ---- la casa ----
def pabellon(h):
    """El pabellón de la izquierda y su mansarda."""
    W, D = 6.6, 6.9; c = [(1.6, D), (.28, D), (0, D - .28), (0, .28), (.28, 0), (W - .28, 0), (W, .28), (W, 3.7)]
    va = lambda u: [dict(tipo='arco', u=u, z=P + .90, w=1.65, h=2.85, prof=.45, an=.23, perfil=MARCO(.23), repisa=False, n=10, hoja=V(2, 4)), dict(tipo='arco', u=u, z=Z1 + .17, w=1.55, h=3.12, prof=.45, an=.21, perfil=MARCO(.21), repisa=False, n=10, hoja=V(2, 4, zoclo=.5))]
    for i, u in ((2, (D - .56) / 2), (4, (W - .56) / 2)):
        abajo, arriba = va(u); h.muro_(c[i], c[i + 1], P - .05, Z1, RO, [abajo], marco=BL); h.muro_(c[i], c[i + 1], Z1, Z2, LA, [arriba], marco=BL); balcon(h, c[i], c[i + 1], u); cadenas(h, c[i], c[i + 1], P, Z1 - .17); cadenas(h, c[i], c[i + 1], Z1 + .17, ZF - .10)
    for i in (0, 1, 3, 5): h.muro(c[i], c[i + 1], P - .05, Z1, BL if i else RO); h.muro(c[i], c[i + 1], Z1, Z2, BL if i else LA)
    h.muro(c[6], c[7], P - .05, Z1, RO); h.muro_(c[6], c[7], Z1, Z2, LA, [dict(tipo='rebajado', u=2.2, z=Z1 + .10, w=1.0, h=2.55, f=.16, prof=.38, an=.18, perfil=MARCO(.18), n=6, repisa=False, hoja=V(2, 4, zoclo=.5))], marco=BL); cadenas(h, c[6], c[7], Z1 + .17, ZF - .10, (-1,))
    zocalo(h, c); faja(h, c); friso(h, c); cornisa(h, c, Z2); h.tapa(bisel(0, 0, W, D, .28), ZC + .05, 'plomo')
    e = .20; t = rect(e, e, W - e, D - e); h.barrido(t, [(0, 0), (0, .30), (.05, .34), (.05, .44), (-.03, .48)], BL, True, ZC + .02); z = ZC + .48; pf = [(-.03, 0), (-.62, 1.15), (-1.02, 2.30), (-1.15, 2.72), (-1.50, 4.2)]
    for i, m in enumerate((ES, ES, EC, ES)): h.barrido(t, pf[i:i + 2], m, True, z)
    for sx, sy, x, y in ((-1, -1, e, e), (1, -1, W - e, e), (1, 1, W - e, D - e), (-1, 1, e, D - e)): h.tubo([(x + sx * p, y + sy * p, z + q) for p, q in pf], .10, 'plomo', 5, False)
    T = rect(e + 1.5, e + 1.5, W - e - 1.5, D - e - 1.5); zt = z + 4.2; h.barrido(T, [(-.06, -.06), (.12, .02), (.12, .20), (.26, .28), (.26, .40), (.02, .46)], BL, True, zt); h.tapa(T, zt + .46, 'plomo'); cresta(h, T, zt + .46, .72)
    for x, y in T: aguja(h, x, y, zt + .44, 1.7)
    with h.en(W / 2, -.02, ZC + .02): lucarna(h)
    with h.en(-.02, D / 2, ZC + .02, -90): lucarna(h)
def logia(h):
    """La logia de abajo con sus tres puertas, la terraza de arriba y la cornisa."""
    a, b, F = -6.8, 7.3, 2.3; xs = (-4.15, 0, 4.15); me = lambda x: (1.95, 3.45) if x == 0 else (1.5, 3.05)
    h.barrido([(a, 0), (b, 0)], [(.12, -1.2), (.12, P - .34), (.06, P - .26), (.06, P - .14), (.16, P - .10), (.16, P)], BA, False, tapas=False); h.tapa(rect(a, -.16, b, F), P, 'piso_f')
    h.muro_((a, F), (b, F), P, Z1, LI, [dict(tipo='arco', u=x - a, z=P + .02, w=me(x)[0], h=me(x)[1], prof=.42, an=.24, perfil=MARCO(.24), n=10, repisa=False, hoja=V(3 if x == 0 else 2, 5, zoclo=.9, luz=1)) for x in xs], marco=BL)
    h.repite(lambda: columna(h, 0, 0, 0, 3.84, .175), [(s * x, .22, P) for s in (-1, 1) for x in (1.75, 2.19, 4.96, 5.40)]); zv = P + 3.84
    cornisa(h, [(a, -.04), (b, -.04)], zv, .68, .42, cada=.42, d=.12); h.tapa(rect(a, -.04, b, .48), zv, BL, abajo=True); h.muro((b, .48), (a, .48), zv, 5.44, BL); h.tapa(rect(a, .48, b, F), 5.44, 'encalado', abajo=True)
    with h.cara((a, F), (b, F)):   # un lambrín de azulejo entre las puertas, como en los portales de aquí
        t = [0, *(v for x in xs for v in (x - a - me(x)[0] / 2 - .25, x - a + me(x)[0] / 2 + .25)), b - a]
        for p, q in zip(t[::2], t[1::2]): h.plano([(p, -.02, P), (q, -.02, P), (q, -.02, P + .96), (p, -.02, P + .96)], 'talavera', org=(p, P)); h.corte(p, q, P + .96, [(0, 0), (.04, .02), (.04, .08), (0, .10)], BL, v0=.02)
    for x in xs: h.farolillo(x, 1.25, 4.45, .58, FE); h.tubo([(x, 1.25, 5.0), (x, 1.25, 5.44)], .012, FE, 3, False)
    for p, q in ((a + .14, -5.70), (-4.66, -2.49), (2.49, 4.66), (5.70, 6.95)): h.balaustrada([(p, .22), (q, .22)], P, BL, .82, .26, 9, .2, r=.068, n=5)
    h.tapa(rect(a, -.04, b, F), 5.74, 'piso_f'); h.balaustrada([(a + .16, .14), (6.95, .14)], 5.74, BL, .95, .30, 3.45, .26, r=.084, n=5, remate=lambda z: copa(h, 0, 0, z, .62, flor=True))
    h.muro_((a, F), (b, F), 5.74, Z2, LA, [dict(tipo='rebajado', u=x - a, z=5.80, w=1.35, h=2.65, f=.2, prof=.40, an=.21, perfil=MARCO(.21), n=8, repisa=False, guarda=True, sube=.30, hoja=V(2, 4, zoclo=.5)) for x in xs], marco=BL)
    with h.cara((a, F), (b, F)):
        for x in xs:
            w, t = me(x); u = x - a; h.reja(u - w / 2, u + w / 2, P + .02 + t - .73 * w, P + .02 + t, .36, 'h_claro', 1); clave(h, u, P + t - .01, .24); cartela(h, u, 8.82, .46, -.03, rizos=False); persianas(h, u, 5.80, 8.30, 1.35, .21)
            for e in (-1, 1): h.mensula(u + e * .80, 8.56, .15, .40, .20, BL)
    for x in (-6.16, -2.08, 2.08, 6.16): h.pilastra((x - .24, F), (x + .24, F), 5.74, Z2, .09, BL, .5, .42, .07)
    friso(h, [(a, F), (b, F)]); cornisa(h, [(a, F), (b, F)], Z2); h.balaustrada([(a - .1, F + .12), (b, F + .12)], ZC + .02, BL, .82, .34, 3.5, .26, r=.088, n=4)
    marquesina(h, 0, 4.72, 2.02, 2.05, 10, -.10, .34, 1.75, .14); h.foco(0, -1.2, 4.35, None, .5)
def escalera(h):
    """La escalera doble: dos brazos en cuarto de vuelta que se juntan en el descanso; en medio, una fuente de venera."""
    yc, r0, r1, q = -3.35, 1.25, 2.75, .17; y1 = yc + r0 - .13; h.prisma(rect(-2, yc + r0, 2, -.16), -1.2, P, LI, 'piso_f')
    for s in (1, -1):
        with h.en(espejo=s < 0):
            pt = lambda r, a: (2 + r * cos(radians(a)), yc + r * sin(radians(a))); al = lambda a: P - q * (90 - a) / 9; A = np.linspace(90, 0, 10)
            for k in range(10): a0, a1 = 90 - 9 * k, 81 - 9 * k; h.prisma([pt(r0, a1), pt(r1, a1), pt(r1, a0), pt(r0, a0)], -1.3, P - q * (k + 1), 'escalon', 'escalon')
            baranda(h, [(*pt(r1 + .13, a), al(a)) for a in A], muro=LI, fin=.3); baranda(h, [(0, y1, P), (1, y1, P), (1.7, y1, P)] + [(*pt(r0 - .13, a), al(a)) for a in A], muro=LI, ini=0., fin=.3)
            for r in (r0 - .13, r1 + .13): poste(h, *pt(r, -3), -1.3, al(0) + 1.12)
            poste(h, 2.0, y1, -1.2, P + 1.0); poste(h, 2.0, -.37, -1.2, P + 1.0, urna=0)
    with h.en(0, y1 - .12):
        h.torno([(1.02, -1.2), (1.02, -.02), (1.12, .04), (1.12, .16), (.88, .16), (.86, -.2)], BL, n=14, a=(180, 360)); h.tapa([(.87 * cos(t), .87 * sin(t)) for t in np.linspace(pi, 2 * pi, 13)], .07, 'agua')
        h.concha(0, .46, .46, BL, 0, 8, .16); cartela(h, 0, 1.10, .34, rizos=False); J.chorros(h, [(x, -.17, .50, x * 2.2, -.42, .07) for x in (-.14, 0, .14)], .02)
        for e in (-1, 1): feston(h, *sorted((e * .58, e * 1.72)), 1.08, .26)
def torre(h):
    """La torre redonda de la esquina: dos pisos de ventanas, balcón corrido, mirador de columnas pareadas y cúpula de escama."""
    with h.en(9.8, 1.3):
        n0 = len(h.P); O = regular(0, 0, 3., 16); OO = regular(0, 0, 3.055, 32); l = hypot(O[1][0] - O[0][0], O[1][1] - O[0][1]); po = lambda r, g, *z: (r * cos(radians(g)), r * sin(radians(g)), *z)
        for i in range(16):
            g = 22.5 * (i + 1)
            if 40 < g < 160: continue
            vs = [dict(tipo='arco', u=l / 2, z=P + .95, w=.80, h=2.65, prof=.40, an=.15, perfil=MARCO(.15), n=8, hoja=V(2, 4)), dict(tipo='rebajado', u=l / 2, z=Z1 + .17, w=.80, h=2.70, f=.14, prof=.40, an=.15, perfil=MARCO(.15), n=6, repisa=False, guarda=True, sube=.10, hoja=V(2, 4, zoclo=.5))] if g in (225, 270, 315, 360) else []
            p, q = O[i], O[(i + 1) % 16]; h.muro_(p, q, P - .05, Z1, RO, vs[:1], marco=BL); h.muro_(p, q, Z1, Z2, LA, vs[1:], marco=BL)
            with h.cara(p, q):
                if vs: clave(h, l / 2, P + 3.57, .17, g in (270, 315))
                elif g in (202.5, 247.5, 292.5, 337.5, 382.5):   # entre ventana y ventana: abajo, un óvalo con festón; arriba, un florero de azulejo
                    cartela(h, l / 2, 4.02, .50); feston(h, .16, l - .16, 3.30, .30, 0, .11, .07); z = 6.62; m = l / 2; h.plano([(m - .40, -.02, z), (m + .40, -.02, z), (m + .40, -.02, z + 1.2), (m - .40, -.02, z + 1.2)], 'florero_c', org=(m - .40, z)); h.moldura([(x, 0, v) for x, v in ((m + .40, z), (m + .40, z + 1.2), (m - .40, z + 1.2), (m - .40, z))], (0, -1, 0), [(0, 0), (0, .06), (.05, .08), (.10, .06), (.10, 0)], BL, cerrada=True); h.repisa(m - .46, m + .46, z - .24, BL, .13, .12); feston(h, .14, l - .14, 8.72, .30, 0, .11, .07)
        for i in range(n0, len(h.P)):   # las caras del muro se sombrean como una sola vuelta
            x, y = h.P[i][0] - 9.8, h.P[i][1] - 1.3; r = hypot(x, y)
            if abs(r - 3.03) < .04 and h.N[i][0] * x + h.N[i][1] * y > .96 * r: h.N[i] = (x / r, y / r, 0.)
        h.repite(lambda: fuste(h, 0, 0, 0, ZF - .10 - Z1 - .17, .085, n=6), [po(3.075, 11.25 + 22.5 * k, Z1 + .17) for k in range(8, 18)])
        zocalo(h, OO, True); faja(h, OO, True); friso(h, OO, True); cornisa(h, OO, Z2, cerrado=True, cada=.6)
        G = np.linspace(205, 384, 22); q = [po(3.72, g) for g in G]; z = Z1 + .04; h.barrido(q, [(-.74, -.72), (-.62, -.50), (-.14, -.24), (.04, -.09), (.04, .05), (0, .10)], BL, False, z); h.tapa(q + [po(2.95, g) for g in G[::-1]], z + .10, 'piso_f'); h.barandal([po(3.56, g) for g in G], z + .10, .98, 'h_latigo', FE, poste=False, panza=.16)
        z = ZC + .02; h.barrido(regular(0, 0, 2.70, 32), [(0, 0), (0, .42), (.06, .46), (.06, .56), (-.04, .60)], BL, True, z); h.tapa(OO, z + .03, 'plomo'); h.tapa(regular(0, 0, 2.67, 32), z + .60, 'piso_f')
        h.repite(lambda: fuste(h, 0, 0, 0, 2.42, .14), [po(2.46, 22.5 + 45 * k + d, z + .58) for k in range(8) for d in (-5.2, 5.2)])
        for k in range(8): baranda(h, [po(2.46, g, z + .58) for g in np.linspace(31.5 + 45 * k, 58.5 + 45 * k, 4)], .72, .28, .07, ini=.05, fin=.05, n=4)
        z += 3.0; E = regular(0, 0, 2.62, 24); h.tapa(E, z, 'estrella', abajo=True); h.farolillo(0, 0, z - 1.15, .72, FE, n=8); h.tubo([(0, 0, z - .42), (0, 0, z)], .014, FE, 3, False); cornisa(h, E, z, .62, .42, True, .6, .13); z += .64
        h.barrido(regular(0, 0, 2.55, 24), [(0, 0), (0, .28), (.07, .34), (.07, .42), (-.05, .46)], BL, True, z); z += .44; pf = [(2.52, 0), (2.50, .45), (2.32, 1.10), (2.10, 1.52), (1.42, 2.30), (.80, 2.68), (.40, 2.82)]
        for i, j, m in ((0, 3, ES), (2, 4, EC), (3, 7, ES)): h.torno(pf[i:j], m, 0, 0, z, n=24, filo=180)
        for k in range(8): h.tubo([po(p * 1.012, 22.5 + 45 * k, z + b) for p, b in pf], .075, BL, 4, False)
        for g in (225, 270, 315, 360):
            with h.en(0, 0, z + .72, g + 90): oculo(h, -2.56, 0, .64, .88)
        h.torno([(.46, 0), (.56, .06), (.56, .16), (.34, .26), (.30, .66), (.44, .78), (.24, .98), (.17, 1.30), (.28, 1.46), (.10, 1.70), (.06, 2.2)], BL, 0, 0, z + 2.74, n=8, filo=30); h.bola(0, 0, z + 4.90, .14, 'oro', 8, 5); aguja(h, 0, 0, z + 5.1, 1.3); h.foco(0, 0, ZC + 1.6, None, 1.4); [h.foco(*po(2.96, g, z - .32), po(1.7, g, z + 1.7), .55, 116) for g in (195, 232, 270, 308, 345)]
def cuerpo(h):
    """El cuerpo de atrás: costados, fondo, mansarda con óculos, chimeneas y la puerta del coche con su marquesina."""
    x0, x1, y0, y1 = -11.8, 12.2, 2.3, 14.2; S = dict(llana=True, n=6); us = (2.1, 5.6, 9.1); f5 = (2.6, 7.2, 12, 16.8, 21.4); M = dict(perfil=MARCO(.18), n=8)
    ba = lambda us, **k: [dict(tipo='rebajado', u=u, z=P + .85, w=1.2, h=2.7, f=.2, prof=.36, an=.19, hoja=V(2, 4), **k) for u in us]; ta = lambda us, **k: [dict(tipo='rebajado', u=u, z=Z1 + .42, w=1.15, h=2.45, f=.2, prof=.36, an=.18, hoja=V(2, 4), **k) for u in us]
    a, b = (x1, 3.0), (x1, y1); h.muro_(a, b, Z1, Z2, LA, ta(us, guarda=True, sube=.10, **M), marco=BL); h.muro_(a, b, -1.2, Z1, RO, ba((2.1, 9.1), **M) + [dict(tipo='arco', u=5.6, z=-.62, w=1.5, h=2.95, prof=.5, an=.2, perfil=MARCO(.2), n=10, repisa=False, hoja=V(2, 3, zoclo=1.0, luz=1))], marco=BL)
    with h.cara(a, b):
        for u in us: h.corte(u - .84, u + .84, Z1 + .16, [(0, 0), (.38, .04), (.42, .14), (0, .16)], BL); h.barandal([(u - .78, 0), (u - .74, -.36), (u + .74, -.36), (u + .78, 0)], Z1 + .32, .92, 'h_latigo', FE, poste=False, panza=.12)
        for u in us: persianas(h, u, Z1 + .42, Z1 + 2.65, 1.15, .18)
        for u in (2.1, 9.1): clave(h, u, P + 3.53, .19, False); persianas(h, u, P + .85, P + 3.32, 1.2, .19)
        marquesina(h, 5.6, 2.72)
    for p, q, vu in (((x1, y1), (x0, y1), f5), ((x0, y1), (x0, 5.6), (2.3, 6.1))):
        h.muro_(p, q, P - .05, Z1, RO, ba(vu, **S), marco=BL); h.muro_(p, q, Z1, Z2, LA, ta(vu, **S), marco=BL)
        with h.cara(p, q): [persianas(h, u, z, z + k, w, .16) for u in vu for z, k, w in ((P + .85, 2.47, 1.2), (Z1 + .42, 2.23, 1.15))]
    cadenas(h, a, b, Z1 + .17, ZF - .10, (1,)); cadenas(h, (x1, y1), (x0, y1), Z1 + .17, ZF - .10); cadenas(h, (x0, y1), (x0, 5.6), Z1 + .17, ZF - .10, (-1,))
    for q in ([(x1, 3.0), (x1, 7.65)], [(x1, 9.55), (x1, y1), (x0, y1), (x0, 5.6)]): zocalo(h, q)
    q = [(x1, 3.0), (x1, y1), (x0, y1), (x0, 5.6)]; faja(h, q); friso(h, q); cornisa(h, q, Z2, cada=.6); h.tapa(rect(x0, y0, x1, y1), ZC + .02, 'plomo'); h.balaustrada([(x1 - .12, 3.6), (x1 - .12, y1 - .12)], ZC + .02, BL, .82, .36, 3.5, .26, r=.088, n=4)
    e = .34; t = rect(x0 + e, y0 + e, x1 - e, y1 - e); h.barrido(t, [(0, 0), (0, .24), (.05, .28), (.05, .38), (-.03, .42)], BL, True, ZC + .02); z = ZC + .42; pf = [(-.03, 0), (-.50, .95), (-.84, 1.85), (-.98, 2.25), (-1.24, 3.2)]
    for i, m in enumerate((ES, ES, EC, ES)): h.barrido(t, pf[i:i + 2], m, True, z)
    for sx, x in ((1, x1 - e), (-1, x0 + e)): h.tubo([(x + sx * p, y1 - e + p, z + k) for p, k in pf], .09, 'plomo', 4, False)
    T = rect(x0 + e + 1.24, y0 + e + 1.24, x1 - e - 1.24, y1 - e - 1.24); zt = z + 3.2; h.barrido(T, [(-.05, -.05), (.10, .02), (.10, .16), (.22, .24), (.22, .34), (.02, .40)], BL, True, zt); h.tapa(T, zt + .40, 'plomo'); cresta(h, T, zt + .40, .62)
    for x in (-4.15, 4.15):
        with h.en(x, y0 + e, z + 1.55): oculo(h, 0, 0, .78, 1.06)
    with h.en(0, y0 + e - .10, z): lucarna(h, 1.9)
    for y in (7.0, 10.6):
        with h.en(x1 - e, y, z + 1.55, 90): oculo(h, 0, 0, rizos=False)
    for x, y, k in ((-3.4, 9.6, 2.6), (5.4, 10.4, 2.4)): chimenea(h, x, y, zt + .3, k)
# ---- el jardín ----
def quiosco(h, x, y):
    """Quiosco de fierro con cúpula de escama, para leer entre los rosales."""
    with h.suelto(x, y), h.en(x, y):
        h.gradas(circulo(0, 0, 1.80, 16), .34, 2, .17, .30, 'escalon', True); p = [(1.55 * cos(radians(22.5 + 45 * k)), 1.55 * sin(radians(22.5 + 45 * k))) for k in range(9)]
        for k in range(8):
            a, b = p[k], p[k + 1]; l = hypot(b[0] - a[0], b[1] - a[1]); h.tubo([(*a, .34), (*a, 2.70)], .045, FE, 5, False)
            with h.cara(a, b), h.nivel(2):
                for z, t in ((2.22, .46), *(((.42, .78),) if k != 7 else ())): h.lamina([(0, 0, z), (l, 0, z), (l, 0, z + t), (0, 0, z + t)], 'h_latigo', [(0, 0), (1, 0), (1, 1), (0, 1)])
        h.barrido(circulo(0, 0, 1.62, 16), [(-.06, 0), (.08, .02), (.08, .12), (-.02, .16)], FE, True, 2.66); h.tapa(circulo(0, 0, 1.56, 16), 2.72, 'encalado', abajo=True); d = [(1.62, 0), (1.56, .30), (1.32, .70), (.86, 1.02), (.30, 1.18)]; h.torno(d, ES, 0, 0, 2.80, n=16, filo=180)
        for k in range(8): h.tubo([(r * 1.01 * cos(radians(22.5 + 45 * k)), r * 1.01 * sin(radians(22.5 + 45 * k)), 2.80 + z) for r, z in d], .03, 'plomo', 4, False)
        h.torno([(.34, 0), (.38, .05), (.20, .16), (.10, .40), (.18, .50), (.05, .64), (0, 1.05)], 'oro', 0, 0, 3.96, n=8); h.farolillo(0, 0, 1.92, .5, FE); h.tubo([(0, 0, 2.42), (0, 0, 2.72)], .012, FE, 3, False)
        with h.en(0, 0, .34): J.banca(h, -.78, 0, 90, 1.5)
def cajon(h, x, y, e=2.6, a=.45):
    """Naranjo en su cajón blanco."""
    with h.suelto(x, y):
        h.barrido(rect(x - a, y - a, x + a, y + a), [(0, .05), (0, .74), (.05, .77), (.05, .84), (-.06, .84), (-.06, .76)], BL); h.tapa(rect(x - a + .06, y - a + .06, x + a - .06, y + a - .06), .78, 'tierra')
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): h.bola(x + i * a, y + j * a, .93, .085, BL, 7, 4)
        h.planta('naranjo', x, y, .78, e)
def coche(h):
    """Un sedán de los años cuarenta, sin marca: salpicaderas redondas, techo crema, cara blanca en las llantas. La trompa ve hacia -y."""
    def lomo(filas, mat, base):   # secciones de lado a lado por arriba, de la trompa a la cola: (y, medio ancho, alto)
        p = ((1., 0), (1.03, .38), (.99, .74), (.84, .94), (.45, 1.), (0, 1.02)); G = [[(sx * w * a, y, base + (z - base) * b) for sx, a, b in [(-1, *q) for q in p] + [(1, *q) for q in p[-2::-1]]] for y, w, z in filas]; h.malla(G, mat); return G
    with h.nivel(1):
        G = lomo([(-2.28, .44, .74), (-2.16, .53, .90), (-1.8, .60, .97), (-1.2, .67, 1.02), (-.62, .74, 1.06), (.1, .80, 1.05), (.9, .80, 1.04), (1.45, .75, .99), (1.9, .66, .87), (2.2, .56, .70), (2.32, .46, .52)], 'vino', .28); h.plano(G[0][::-1], 'vino'); h.plano(G[-1], 'vino')
        lomo([(-.70, .70, 1.03), (-.34, .68, 1.43), (-.12, .66, 1.54), (.4, .66, 1.59), (.9, .64, 1.55), (1.3, .60, 1.38), (1.74, .52, 1.0)], 'crema_c', .98)
        for sx in (-1, 1):
            for y, l, a in ((-1.42, .80, .90), (1.42, .74, .86)):   # salpicaderas: media gota encima de cada llanta
                h.malla([[(sx * .73 + .21 * cos(t) * cos(e), y + l * sin(t) * cos(e) * (1. if sin(t) < 0 else 1.12), .40 + (a - .40) * sin(e)) for t in np.linspace(0, 2 * pi, 15)] for e in np.linspace(0, pi / 2, 5)], 'vino', cerrada=True)
            h.caja(*sorted((sx * .70, sx * .92))[:1], -.72, .27, max(sx * .70, sx * .92), .80, .33, 'llanta')
    with h.nivel(2):
        for sx in (-1, 1):
            for y in (-1.42, 1.42):
                with h.en(sx * .79, y, .335, 90 * sx):
                    o = lambda r, n=18: [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n)) for i in range(n)]; h.losa(o(.335), -.09, .09, 'llanta'); h.disco(0, -.096, 0, .245, 'faro_c', 18); h.disco(0, -.102, 0, .175, 'vino', 18); h.bulto(0, -.10, 0, .10, .045, .10, 'cromo', 10, 4)
            q = lambda y, z, w=0: (sx * (.012 + np.interp(y, (-.70, -.34, -.12, .4, .9, 1.3, 1.74), (.70, .68, .66, .66, .64, .60, .52)) * np.interp((z - .98) / (np.interp(y, (-.70, -.34, -.12, .4, .9, 1.3, 1.74), (1.03, 1.43, 1.54, 1.59, 1.55, 1.38, 1.0)) - .98), (0, .38, .74, .94, 1.), (1., 1.03, .99, .84, .45))), y, z)   # las ventanas van pegadas al techo
            for c in (((-.44, 1.09, .712), (.24, 1.09, .712), (.24, 1.45, .683), (-.22, 1.45, .690)), ((.32, 1.09, .712), (.95, 1.09, .700), (.92, 1.42, .665), (.32, 1.45, .683))): h.plano([q(*t) for t in (c if sx > 0 else c[::-1])], 'vidrio_c')
            h.tubo([(sx * .73, -2.10, .74), (sx * .73, -2.24, .74)], (.13, .115), 'cromo', 10); h.disco(sx * .73, -2.245, .74, .098, 'faro_c', 12); h.tubo([(sx * .815, y, .86) for y in (-.52, .86)], .012, 'cromo', 4); h.tubo([(sx * .835, .06, .93), (sx * .835, .20, .93)], .016, 'cromo', 4)
        h.plano([(-.56, -.683, 1.10), (.56, -.683, 1.10), (.50, -.385, 1.40), (-.50, -.385, 1.40)], 'vidrio_c'); h.tubo([(0, -.70, 1.09), (0, -.38, 1.42)], .014, 'cromo', 4); h.plano([(.36, 1.62, 1.13), (-.36, 1.62, 1.13), (-.34, 1.36, 1.36), (.34, 1.36, 1.36)], 'vidrio_c')
        for i in range(6): z = .40 + .075 * i; w = .40 - .012 * abs(i - 2); h.tubo([(-w, -2.24, z), (0, -2.36, z), (w, -2.24, z)], .017, 'cromo', 4)
        for y, k in ((-2.42, -1), (2.42, 1)): h.tubo([(-.86, y - k * .22, .42), (-.66, y - k * .03, .42), (0, y + k * .03, .42), (.66, y - k * .03, .42), (.86, y - k * .22, .42)], .052, 'cromo', 6)
        h.tubo([(0, -2.20, .925), (0, -1.6, 1.02), (0, -.74, 1.075)], .014, 'cromo', 4); h.plano([(.2, 2.475, .50), (-.2, 2.475, .50), (-.2, 2.475, .62), (.2, 2.475, .62)], 'faro_c')
        for sx in (-1, 1): h.bulto(sx * .60, 2.20, .66, .05, .06, .07, 'vino', 8, 4)
def esquina(r): return [(14.55 + r * cos(k * pi / 16), 1.75 + r * sin(k * pi / 16)) for k in range(9)]   # el pasto redondea su esquina: ahí dan vuelta las ruedas
def entrada(h, X, F, G='grava_c'):
    """La entrada del coche: grava con su guarnición oscura, las dos huellas a ras de la grava y el coche junto a la puerta de servicio."""
    J.orilla(h, [(18.55, F + .5), *esquina(4.), (12.5, 5.75)], 'borde_f', .16, .12, cerrado=False); J.orilla(h, [(12.5, 11.45), (23.95, 11.45), (23.95, F + .5)], 'borde_f', .16, .12, cerrado=False)
    t = np.linspace(0, 1, 23)[:, None]; a, b, c, d = (np.array(p) for p in ((X, F + .2), (X + .1, F + 11.), (X - .3, 4.6), (16.9, 8.5))); p = np.r_[(1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * d, d + np.outer(np.arange(1, 9) * .75, (-.66, .75))]; v = np.gradient(p, axis=0); v /= np.hypot(*v.T)[:, None]; n = np.c_[-v[:, 1], v[:, 0]]
    def topa(q, y=11.4): k = int(np.argmax(q[:, 1] > y)); (a, b), (c, d) = q[k - 1], q[k]; return [tuple(map(float, e)) for e in q[:k]] + [(float(a + (c - a) * (y - b) / (d - b)), y)]
    A, B, C, D = (topa(p + n * e) for e in (.91, .57, -.57, -.91))   # orillas de las huellas, de la calle a la guarnición del fondo: la grava se corta en ellas, no pasa por debajo
    for m, c in ((G, [(18.6, F + .2), *A, (12.3, 11.4), (12.3, 5.8), *esquina(4.05)[::-1]]), (G, B + C[::-1]), (G, [(18.6, F), (23.9, F), (23.9, 11.4), *D[::-1], C[0], B[0], A[0], (18.6, F + .2)]), ('huella_f', A + B[::-1]), ('huella_f', C + D[::-1])): J.manto(h, c, m, .04, den=.3)
    with h.suelto(16.9, 8.5), h.en(16.9, 8.5, .05, 38): coche(h)
    J.seto(h, rect(13.4, 11.75, 23.6, 12.35), .85); J.cono(h, 12.9, 12.05, .42, 1.75)
def jardin(h):
    """El jardín: portón entre copas, andador a la fuente, cuadros de flor junto a la calle y de boj recortado junto a la casa, el quiosco entre rosales y la entrada del coche."""
    X0, X1, F, B = -28.6, 28.3, -12.15, 19.3; YF = -7.75; G = 'grava_f'
    # suelo
    J.manto(h, [(X0, F - 2.9), (X1 + 2.4, F - 2.9), (X1 + 2.4, B), (X1, B), (X1, F), (X0, F)], 'losa', .035, den=.35)
    for c in ([(X0, F), (18.6, F), *esquina(4.05), (X0, 5.8)], rect(X0, 5.8, -11.8, B), rect(-11.8, 14.2, X1, B), rect(23.9, F, X1, 14.2), rect(12.2, 11.4, 23.9, 14.2)): J.manto(h, c, 'pasto', .02, den=.3)
    entrada(h, 21.275, F)
    J.manto(h, rect(-6.6, -4.35, 6.6, -.1), G, .045, den=.35); J.manto(h, rect(-16.6, -4.35, -6.6, -2.75), G, .045, den=.35); J.manto(h, rect(6.6, -4.35, 18.6, -2.95), G, .045, den=.35); J.manto(h, rect(-14.2, -8.55, 14.2, -7.0), G, .045, den=.35)
    J.manto(h, circulo(0, YF, 3.35, 28), G, .055, den=.35); J.manto(h, rect(-1.55, F, 1.55, YF - 2.2), 'piso_f', .07); J.manto(h, rect(-1.55, YF + 2.2, 1.55, -3.3), 'piso_f', .07); J.manto(h, rect(-2.0, F - .32, 2.0, F + .32), BL, .085, den=.6)
    for e in (-1, 1): J.orilla(h, [(e * 1.63, F + .3), (e * 1.63, YF - 2.95)], BL, .16, cerrado=False); J.orilla(h, [(e * 1.63, YF + 2.95), (e * 1.63, -3.5)], BL, .16, cerrado=False)
    # la fuente
    with h.suelto(0, YF):
        h.fuente(0, YF, 1.75, 0, .54, BL, 28, 1, ((.80, 1.34), (.40, 2.08)), 'agua_12'); u = lambda n, d=0.: [(cos(2 * pi * (i + d) / n), sin(2 * pi * (i + d) / n)) for i in range(n)]
        J.chorros(h, [(.80 * c, YF + .80 * s, 1.33, 1.16 * c, YF + 1.16 * s, .47) for c, s in u(12, .5)] + [(.40 * c, YF + .40 * s, 2.07, .60 * c, YF + .60 * s, 1.40) for c, s in u(8, .5)]); J.chorros(h, [(.02 * c, YF + .02 * s, 2.25, .26 * c, YF + .26 * s, 2.12) for c, s in u(5)], .42, .022)
        copa(h, 0, YF, 2.02, .34)
    # cuadros: flor del lado de la calle; boj en rizos, sobre grava, del lado de la casa
    for s in (-1, 1):
        q = lambda x0, y0, x1, y1: rect(*sorted((s * x0, s * x1))[:1], y0, max(s * x0, s * x1), y1)
        J.cuadro(h, [(s * x, y) for x, y in ((2.6, F + .75), (13.6, F + .75), (13.6, -8.75), (3.75, -8.75), (2.6, -10.15))][::s], ['f_rosa', 'f_mechon', 'f_blanca'] if s < 0 else ['f_blanca', 'f_mechon', 'f_rosa'], .34, .28, paso=.60, w=.68, semilla=3 + s)
        c = q(3.6, -6.80, 13.6, -4.55); J.manto(h, c, G, .05, den=.3); [J.seto(h, t, .40, cada=.34) for t in (q(3.62, -6.80, 13.58, -6.52), q(3.62, -4.83, 13.58, -4.55), q(13.30, -6.52, 13.58, -4.83), q(3.62, -6.52, 3.90, -4.83))]
        for x, k in ((6.35, 1), (10.85, -1)): J.lineal([tuple(t) for t in he.rizo(s * x, -5.68, 3.1, 0, .72, -1, .55, .0)[::2]], .20, .32, h, fleco=None)
        J.cono(h, s * 4.55, -5.68, .42, 1.75); J.cono(h, s * 12.65, -5.68, .42, 1.75); J.bola(h, s * 8.6, -5.68, .52); cajon(h, s * 5.95, -1.45); J.farol(h, s * 2.35, YF - 3.35, 2.8, FE); J.farol(h, s * 2.35, YF + 3.30, 2.8, FE)
    # al pie de la casa
    J.cuadro(h, rect(-13.2, -2.60, -7.1, -1.60), ['f_blanca', 'f_mechon', 'f_blanca'], .26, .22, paso=.52, w=.62, semilla=5); J.cuadro(h, rect(-14.7, -1.2, -13.65, 5.4), ['f_rosa', 'f_blanca'], .26, .22, paso=.52, w=.62, semilla=6)
    T = lambda r, a, b, n: [(9.8 + r * cos(radians(g)), 1.3 + r * sin(radians(g))) for g in np.linspace(a, b, n)]; J.cuadro(h, T(4.15, 228, 352, 12) + T(3.32, 352, 228, 12), ['f_rosa', 'f_blanca', 'f_mechon'], .26, .20, paso=.50, w=.60, semilla=8)
    J.follaje_en(h, (3.0, -.16), (7.3, -.16), [(4.0, .5, .5), (3.95, 1.5, .5), (4.0, 2.6, .55), (3.9, 3.7, .6), (3.9, 4.8, .75), (3.1, 5.15, .6), (2.3, 5.3, .5), (1.5, 5.2, .42), (4.0, 5.9, .55)], 'f_glicina', semilla=21)
    J.follaje_en(h, (-11.8, 14.2), (-11.8, 5.6), [(1.0, .9, .9), (1.2, 2.2, .9), (4.3, 1.0, .9), (4.4, 2.4, 1.0), (4.6, 3.9, 1.0), (4.0, 5.2, 1.0), (4.8, 6.6, .9), (8.0, 1.0, .8), (8.1, 2.4, .8)], 'f_hiedra', semilla=22)
    # el quiosco entre rosales
    qx, qy = -21.6, -4.4; J.manto(h, circulo(qx, qy, 3.1, 28), G, .05, den=.35); J.manto(h, [(qx + 2.6, qy - .95), (-16.5, -4.35), (-16.5, -2.75), (qx + 2.6, qy + .75)], G, .045, den=.35); quiosco(h, qx, qy)
    for a, b in ((25, 100), (118, 192), (210, 285), (303, 340)): J.cuadro(h, [(qx + 4.55 * cos(radians(g)), qy + 4.55 * sin(radians(g))) for g in np.linspace(a, b, 8)] + [(qx + 3.25 * cos(radians(g)), qy + 3.25 * sin(radians(g))) for g in np.linspace(b, a, 8)], ['f_rosa', 'f_geranio', 'f_blanca'], .30, .24, paso=.58, w=.70, semilla=a)
    J.seto(h, rect(X0 + .55, F + .50, -14.9, F + 1.05), .95); J.seto(h, rect(14.7, F + .50, 18.0, F + 1.05), .95); J.seto(h, rect(24.6, F + .50, X1 - .5, F + 1.05), .95); J.banca(h, 15.9, -5.4, 180); J.banca(h, -16.0, 1.2, 90)
    for x, y in ((-26.6, 2.2), (-17.8, 3.4), (26.3, -8.6), (26.3, -2.4), (17.6, -1.4)): J.bola(h, x, y, .62)
    for y in np.arange(-5.8, 5.6, 1.9): J.bola(h, 24.45, y, .40)
    # verja, portones y bardas
    pil = lambda x, y, i: J.pilar(h, x, y, 2.40, .52, BL, 'bola', dado=RO); K = dict(base=.55, alto=1.78, mat=BA, coronas=BL); N = 'v_f'
    J.verja(h, (X0, F), (-2.93, F), 6, N, FE, pil, (True, False), **K); J.verja(h, (2.93, F), (18.55, F), 4, N, FE, pil, (False, False), **K); J.verja(h, (24.0, F), (X1, F), 1, N, FE, pil, (False, True), **K); J.verja(h, (X1, F), (X1, 6.2), 5, N, FE, pil, (False, True), **K)
    for e in (-1, 1):
        J.pilar(h, e * 2.45, F, 3.75, .92, BL, 'copa', dado=RO)
        with h.suelto(e * 2.45, F): h.farolillo(e * 2.45, F - .72, 2.35, .60, FE, brazo=.22, fuerza=1.6)
    J.hojas(h, 0, F, 3.96, 2.85, N, FE, 76); J.copete(h, 0, F, 3.96, 3.36, 1.15, FE)
    with h.suelto(0, F), h.nivel(2):   # A y G, de agua y Guadalajara: no son las iniciales de nadie
        z = 3.46; [h.tubo(p, .024, 'oro', 4) for p in ([(-.31, F - .04, z), (-.06, F - .04, z + .62), (.19, F - .04, z)], [(-.21, F - .04, z + .22), (.09, F - .04, z + .22)], [(.08 + .27 * cos(t), F - .07, z + .31 + .30 * sin(t)) for t in np.linspace(.75, 2 * pi - .35, 11)] + [(.33, F - .07, z + .29), (.12, F - .07, z + .29)])]
    for x in (18.9, 23.65): J.pilar(h, x, F, 2.75, .70, BL, 'farol', dado=RO, farol=FE)
    J.hojas(h, 21.275, F, 4.05, 2.25, N, FE, 84, arco_=.25)
    J.barda(h, [(X0, B), (X0, F)], 2.5, LI, BL); J.barda(h, [(X1, B), (X0, B)], 2.5, LI, BL); J.barda(h, [(X1, 6.2), (X1, B)], 2.5, LI, BL)
    J.follaje_en(h, (X0 + .15, F), (X0 + .15, B), [(x, 1.5 + .45 * (i % 3), 1.0) for i, x in enumerate(np.arange(3, 31, 1.9))], 'f_hiedra', semilla=24, nivel=3); J.follaje_en(h, (X0, B), (X1, B), [(x, 1.5 + .5 * (i % 3), 1.0) for i, x in enumerate(np.arange(2, 56, 2.6))], 'f_hiedra', semilla=25, nivel=3)
    # luces: al pie de la torre, del pabellón y de la escalera; la fuente, desde el agua
    for x, y, z, m, w, g in (
            (7.4, -3.9, .7, (8.8, -1.6, 5), 2.4, 104), (12.8, -3.4, .7, (11.1, -1.4, 5), 2.4, 104), (8.8, -4.3, .7, (9.3, -1.7, 9.6), 8, 44), (12.6, -3.7, .7, (11.2, -1.3, 9.6), 8, 44), (15.4, -.4, .7, (12.6, .4, 7), 5, 90),   # la torre: anchas para el pie, cerradas para lo alto
            (-15.5, -3.7, .7, (-15.1, -1.3, 5), 2.2, 104), (-11.2, -3.7, .7, (-11.6, -1.3, 5), 2.2, 104), (-14.8, -4.2, .7, (-14.4, -1.3, 9.4), 7, 44), (-12.0, -4.2, .7, (-12.4, -1.3, 9.4), 7, 44), (-19.0, 2.1, .7, (-16.6, 2.1, 6), 5, 104),   # el pabellón
            (-15.0, -1.9, 10.95, (-14.8, -.3, 13.2), .7, 116), (-11.8, -1.9, 10.95, (-12.0, -.3, 13.2), .7, 116), (-4.6, 1.5, 10.95, (-4.6, 3.2, 13.2), .9, 120), (0, 1.5, 10.95, (0, 3.2, 13.2), .9, 120), (4.6, 1.5, 10.95, (4.6, 3.2, 13.2), .9, 120),   # la pizarra
            (-3.1, .75, 5.95, (-3.1, 2.3, 8.6), 1.3, 120), (3.1, .75, 5.95, (3.1, 2.3, 8.6), 1.3, 120), (0, -2.8, .12, (0, -2.2, 1.6), .35, 90), (16.6, 8.6, .7, (12.2, 8.6, 6), 4, 104)): h.foco(x, y, z, m, w, g)
    for a in range(4): h.foco(1.15 * cos(a * pi / 2 + .8), YF + 1.15 * sin(a * pi / 2 + .8), .62, None, .22)
    # árboles: las palmas en las dos esquinas, para que ningún tronco cruce la torre ni el pabellón
    for t in (('datilera', -26.6, -9.4, 0, 8.8), ('datilera', 26.1, -5.6, 0, 8.4), ('jacaranda', -23.6, 7.6, 0, 10.5), ('laurel', -25.2, 15.8, 0, 8.5), ('rosamorada', 26.0, 3.4, 0, 8.0), ('laurel', 25.6, 15.6, 0, 8.5), ('laurel', 4.0, 17.2, 0, 7.5), ('naranjo', -17.0, 9.5, 0, 3.8), ('naranjo', 17.6, 13.2, 0, 3.6)): h.planta(*t[:4], t[4])

def modela(h):
    h.balaustre = lambda a, r, mat, n=5: balaustre(h, a, r, mat, n)
    with h.en(-13.4, -1.3): pabellon(h)
    logia(h); escalera(h); torre(h); cuerpo(h)

def suelo(s): s.tapa(rect(-60, -40, 60, 60), 0, 'pasto')

VISTAS = dict(
    frente=dict(ojo=(0, -30, 2.), mira=(0, 0, 8.2), f=58, tam=(1500, 1000)),
    esquina=dict(ojo=(-21, -13, 1.7), mira=(-9.5, 1, 8.2), f=52, tam=(960, 1200)),
    torre=dict(ojo=(20, -14, 1.7), mira=(8, 1, 8.6), f=60, tam=(1100, 1100)),
    escalera=dict(ojo=(-4.5, -11.5, 1.6), mira=(0, -1, 2.4), f=60, tam=(1300, 900)),
    puerta=dict(ojo=(0, -9, 1.5), mira=(0, 1, 3.2), f=55, tam=(960, 1100)), coche=dict(ojo=(22.4, 2.6, 2.1), mira=(16.9, 8.6, .75), f=42, tam=(1100, 800)), entrada=dict(ojo=(22.5, -19, 4.5), mira=(18.8, 2, 1.2), f=58, tam=(1100, 800)),
    aire=dict(ojo=(20, -40, 30), mira=(0, 1, 4), f=46, tam=(1300, 1000)),
    jardin=dict(ojo=(-10.5, -11.2, 1.75), mira=(3.5, -1, 4.4), f=66, tam=(1300, 900)),
    quiosco=dict(ojo=(-12.8, -8.6, 1.7), mira=(-21.6, -4.4, 1.9), f=60, tam=(1300, 900)),
    porton=dict(ojo=(-3.4, -20.5, 1.65), mira=(0, -6, 4.2), f=62, tam=(1100, 1100)),
    atras=dict(ojo=(-24, 34, 20), mira=(0, 8, 6), f=42, tam=(1300, 900)))
