"""Planta potabilizadora 1, Miravalle: ocho clarificadores octagonales en cuatro pares, filtros en galeras largas y tres estanques rectangulares.
La ampliación en obra va aparte, en miravalle_obra.py.
Medido: centros, radio y giro de los octágonos y las huellas (Overture), y la cámara de la foto de dron 'dron' (12 puntos, 1.9 px de error). De un dibujo del
gobierno (planintegraldelagua.jalisco.gob.mx/pdf/an-0017.pdf, unos 3.5 m de error): los filtros y el lugar de los estanques. Supuesto: lo que dice «supuesto» abajo."""
from math import pi, sin, cos, radians, degrees, atan2, hypot
from pathlib import Path
import json
import numpy as np
import kit; from kit import rect
CX, CY = 662., -5778.; ESCALA = 2; PLANO = (-.0215, -.0068)   # lo que baja el terreno por metro hacia el oriente y hacia el norte: cada pieza se asienta a nivel a la altura de su centro
def desnivel(dx, dy): return PLANO[0] * dx + PLANO[1] * dy
def sobre(h, x, y, g=0): return h.en(x, y, desnivel(x, y), g)
def inclina(s, c, dz, mat, huecos=(), llano=False): c, *hs = [[(x, y, dz + (0 if llano else desnivel(x, y))) for x, y in q] for q in (c, *huecos)]; s.plano(c, mat, hs)
def orden(c): return list(c) if sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c))) > 0 else list(c)[::-1]
D = json.load(open(Path(__file__).with_suffix('.json')))
def loc(p): return [(x - CX, y - CY) for x, y in p]
HU = [loc(q) for q in D['huellas']]
R, AP = 20.2, 20.2 * cos(pi / 8)
# centro de cada octágono (ajustado a su huella) y rumbo de sus dos puentes; los de A y B se ven en la foto, los de C y D son supuestos
OCT = dict(A1=(594.21, -5634.38), A2=(578.24, -5672.43), B1=(651.16, -5658.07), B2=(635.6, -5695.88), C1=(754.54, -5702.01), C2=(737.75, -5738.5), D1=(670.4, -5904.), D2=(705.51, -5919.76))
def _v(ojo, mira, f, tam=(1280, 720), **k): return dict(ojo=(ojo[0] - CX, ojo[1] - CY, ojo[2]), mira=(mira[0] - CX, mira[1] - CY, mira[2]), f=f, tam=tam, **k)
VISTAS = {'casas': _v((585, -5835, 9), (640, -5770, 3), 62), 'dron': _v((523.3, -5705.4, 58.9), (569.5, -5685.2, 26.4), 52., (900, 900), giro=1.2), 'todo': _v((480, -6010, 190), (662, -5775, 0), 62), 'estanques': _v((668, -5776, 21), (730, -5850, 3), 62), 'cerca': _v((556, -5699, 9), (580, -5672, 1), 58)}
def prado(m, nombre):
    """Pasto de dos verdes, amarillento a trechos y ralo donde asoma la tierra: se deshacen uno en otro, sin orillas. El reparto es dibujo."""
    lin = m.lin; r = m.Red(nombre); p = r.pos(); fino = r.ruido(p, 1.6, 5., .7)
    c = r.mezcla(r.rango(r.ruido(p, .035, 6., .62), .42, .58, 0., 1.), lin('#667642'), lin('#8a8f55'))
    c = r.mezcla(r.rango(r.ruido(r.escala(p, (-1., 1., 1.)), .075, 7., .68), .54, .68, 0., .9), c, r.mezcla(fino, lin('#a3955f'), lin('#b8a874')))
    c = r.mezcla(r.rango(r.ruido(r.escala(p, (1., -1., 1.)), .11, 7., .7), .61, .70, 0., .85), c, r.mezcla(fino, lin('#a08a68'), lin('#b8a27d')))
    return r.fin(r.por(c, r.rango(r.ruido(p, 6., 4.), .3, .7, .80, 1.18)))
def materiales(m):
    m.liso('concreto_v', '#cdc6b6', '#b9b1a0', sucio=.35, costra=.25); m.liso('muro_v', '#dce3e8', '#b9c6d0', sucio=.5, veta=.45, mancha=.25); m.liso('canal_v', '#b5b9ac', '#9ca294', sucio=.35); m.liso('blanco_v', '#f0efe9', '#e2e0d6', sucio=.25)
    m.liso('pozo_v', '#8b887c', '#767366', sucio=.35); m.liso('amarillo_v', '#dba52a', '#c98f20', bump=0, sucio=.2); m.liso('rojo_v', '#b0564b', '#a04a41', sucio=.15); m.liso('orilla_v', '#e6e3da', '#d3cfc4', sucio=.3); prado(m, 'pasto_v'); m.losas('piso_v', '#c9b3a6', '#bda698', '#a8958a', 1.2, .6); m.liso('motor_v', '#3d4a9a', '#343f86', bump=0); m.liso('silo_v', '#dfe2e4', '#cfd4d8', sucio=.15)
    m.liso('algas_v', '#93a552', '#a9b662', grano=.25, bump=0, sucio=.15); m.liso('tabla_v', '#6f604c', '#574a3a', sucio=.45); m.liso('lamina_v', '#aba9a2', '#98958d', sucio=.2, mancha=.25); m.liso('filtro_v', '#c39a90', '#b0857b', mancha=.3, sucio=.3); m.liso('filtro2_v', '#d6c3b8', '#c7b1a6', mancha=.25); m.liso('tanque_v', '#2a3150', '#353d5f', sucio=.15); m.liso('casa_v', '#e3ddd0', '#d6cfc0', sucio=.3); m.liso('azul_v', '#4f86b8', '#4579a8', sucio=.2); m.liso('ladrillo_v', '#8d5a4a', '#7b4d3f')
    m.viva('agua1_v', 239), m.viva('agua2_v', 239), m.viva('agua3_v', 239), m.viva('claro_v', 239), m.viva('agua4_v', 238), m.viva('sale_v', 238)
    for k, a, b in (('1', '#46534a', '#566558'), ('2', '#4a5649', '#5d6a56'), ('3', '#505a45', '#656d50'), ('4', '#68664d', '#7e7858')): m.agua('agua%s_v' % k, a, b)
    m.liso('junta_v', '#7f8482', '#6f7472', bump=0); m.liso('coche_v', '#8f3a34', '#7d322d', bump=0); m.pasto('arena_v', '#c9b78f', '#b8a67f'); m.agua('claro_v', '#5b6a62', '#6f7d74'); m.agua('sale_v', '#6a756d', '#828c83'); m.agua('celda_v', '#33453f', '#435a51')
    m.liso('acero_v', '#b4bcbf', '#9fa8ab', bump=0, sucio=.25); m.pasto('gastado_v', '#9a8a69', '#ab9977'); m.liso('malla_v', '#7d8a86', '#6f7c78', bump=0, sucio=.1); m.liso('luz_v', '#f3efe2', '#ece6d4', bump=0, sucio=.1, luz='#ffd9a0', brillo=1.5); m.liso('oscuro_v', '#33363a', '#26282b', bump=0); m.liso('naranja_v', '#ef6a1f', bump=0); m.liso('piel_v', '#a8734f', bump=0); m.liso('mezclilla_v', '#38486a', bump=0); m.vidrio('vidrio_v', '#39454d'); m.losas('asfalto_v', '#8d8a84', '#827f79', '#88857f', 40, 40, 0, .16); m.pasto('orilla_c', '#c2bdb0', '#aea99c'); m.pasto('grava_v', '#a39c8d', '#8a8374'); m.pasto('seco_v', '#a89a5e', '#8f8a52'); m.pasto('tierra_v', '#8a7453', '#9e8763'); m.pasto('humedo_v', '#56603a', '#5f5a40'); m.liso('tapa_v', '#5a5a57', '#6a6964', bump=0); m.liso('raya_v', '#e6e2d6', '#d6d1c4', bump=0)
def octo(r, x=0, y=0, g=-1.): return [(x + r * cos(radians(45 * i + g)), y + r * sin(radians(45 * i + g))) for i in range(8)]
def barra(h, a, b, w, z0, z1, mat):
    d = hypot(b[0] - a[0], b[1] - a[1])
    with h.en(a[0], a[1], 0, degrees(atan2(b[1] - a[1], b[0] - a[0]))): h.caja(0, -w / 2, z0, d, w / 2, z1, mat)
def baranda(h, a, b, z, alto=1.05, paso=2.9):
    n = max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / paso)); p = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    with h.fino(.4):
        for k in (.55, 1.): h.tubo([(*a, z + alto * k), (*b, z + alto * k)], .045, 'amarillo_v', n=3)
        for q in p: h.tubo([(*q, z), (*q, z + alto)], .04, 'amarillo_v', n=3, tapas=False)
def puente(h, rumbo, r0, r1, z=1.75, w=1.5):
    with h.en(0, 0, 0, rumbo):
        h.caja(r0, -w / 2, z - .12, r1, w / 2, z, 'blanco_v'); n = round((r1 - r0) / 2.8)
        with h.fino(.5):   # la armadura de acero bajo el piso, con sus diagonales
            for y in (-w / 2, w / 2):
                h.caja(r0, y - .05, z - .95, r1, y + .05, z - .83, 'acero_v')
                for i in range(n): a, b = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n; h.tubo([(a, y, z - .9), ((a + b) / 2, y, z - .1), (b, y, z - .9)], .05, 'acero_v', n=3, tapas=False)
        baranda(h, (r0, -w / 2), (r1, -w / 2), z); baranda(h, (r0, w / 2), (r1, w / 2), z); escalera(h, r1, z)
def escalera(h, x, z, w=1.1):
    n = round((z + .3) / .3)
    for i in range(n): h.caja(x + i * .34, -w / 2, z - .3 * (i + 1) - .06, x + (i + 1) * .34, w / 2, z - .3 * (i + 1), 'acero_v')
    with h.fino(.4): [h.tubo([(x, y, z + 1.05), (x + n * .34, y, z + 1.05 - n * .3)], .045, 'amarillo_v', n=3) for y in (-w / 2, w / 2)]
def anillo(h, r0, r1, z, mat): a, b = octo(r0), octo(r1); [h.tapa([a[i - 1], b[i - 1], b[i], a[i]], z, mat) for i in range(8)]
def clarificador(h, eje, otros, verde, agua):
    """eje: rumbo de la plataforma y de su puente; otros: los demás puentes; verde: el canal con algas, que en la foto solo tiene A2."""
    h.prisma(octo(R), -1.4, .95, 'concreto_v', tapa='orilla_v', huecos=[octo(R - .55)]); anillo(h, 5.75, 13.2, .42, agua); anillo(h, 13.2, R - .5, .42, 'claro_v')   # más clara hacia los canales de salida: es dibujo
    h.prisma(octo(5.9), .2, .8, 'canal_v', huecos=[octo(5.6)]); h.tapa(octo(5.65), .5, 'pozo_v')
    for i in range(8):
        a = radians(45 * i - 1); barra(h, (5.8 * cos(a), 5.8 * sin(a)), ((R - .5) * cos(a), (R - .5) * sin(a)), .38, .4, .86, 'canal_v')
    for r in np.linspace(8., 18.4, 6): h.prisma(octo(r + .22), .4, .7, 'canal_v', huecos=[octo(r - .22)])
    if verde is not None:
        with h.en(0, 0, 0, verde):
            h.prisma(rect(5.6, -1.25, R - .4, 1.25), .4, .8, 'canal_v', huecos=[rect(5.8, -1.05, R - .6, 1.05)]); h.tapa(rect(5.8, -1.05, R - .6, 1.05), .62, agua)
            z = np.random.default_rng(9)
            for i in range(15):   # manchas de orilla dispareja, con agua entre ellas: se ven en la foto de noviembre; que sean algas lo suponemos
                x, y, a, b = 6.6 + i * .86, z.uniform(-.35, .35), z.uniform(.45, .8), z.uniform(.4, .68); h.tapa([(x + a * q * cos(t), max(-1.04, min(1.04, y + b * q * sin(t)))) for t, q in zip(np.arange(11) * 2 * pi / 11, z.uniform(.65, 1.2, 11))], .64 + .003 * i, 'algas_v')
    with h.en(0, 0, 0, eje):   # la plataforma del motor
        h.caja(-4.6, -1.8, 1.5, 5.4, 1.8, 1.85, 'blanco_v'); [h.caja(x - .2, y - .2, .3, x + .2, y + .2, 1.5, 'concreto_v') for x in (-4, 4.6) for y in (-1.4, 1.4)]
        for a, b in (((-4.6, -1.8), (5.4, -1.8)), ((-4.6, 1.8), (5.4, 1.8)), ((-4.6, -1.8), (-4.6, 1.8))): baranda(h, a, b, 1.85)
        h.caja(-.7, -.6, 1.85, .7, .6, 2.9, 'motor_v'); h.torno([(.3, 0), (.3, .45), (0, .5)], 'motor_v', 0, 0, 2.9, n=10)
    puente(h, eje, 5.2, R + 1.2); [puente(h, o, 1.8, R + 1.2) for o in otros]
def silo(h, x, y, r, alto):
    h.torno([(r, .5), (r, alto - 1.1), (r * .55, alto - .2), (0, alto)], 'silo_v', x, y, n=20); [h.torno([(r + .06, 0), (r + .06, .18)], 'canal_v', x, y, z, n=20) for z in (alto * .33, alto * .62)]
def sobre_silo(h, x, y, r, alto):
    with sobre(h, x, y): silo(h, 0, 0, r, alto)
def galera(h, c, alto, mat='lamina_v', col=True):
    """Techo plano sobre columnas; abajo, la tapa de los filtros."""
    c = c if sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c))) > 0 else c[::-1]; h.prisma(c, alto - .35, alto, 'concreto_v', tapa=mat, base='concreto_v'); m = np.mean(c, 0)
    # juntas de la lámina, a lo ancho del lado más largo, y la canaleta en la orilla
    q = np.array(c, float); L = np.roll(q, -1, 0) - q; u = L[np.argmax(np.hypot(*L.T))]; u = u / np.hypot(*u); v = np.array((-u[1], u[0])); U, V = (q - m) @ u, (q - m) @ v
    for x in np.arange(U.min() + 2.2, U.max() - 1, 2.6):
        y = sorted(V[i - 1] + (V[i] - V[i - 1]) * (x - U[i - 1]) / (U[i] - U[i - 1]) for i in range(len(c)) if (U[i] > x) != (U[i - 1] > x))
        for y0, y1 in zip(y[::2], y[1::2]): h.plano([(*(m + u * (x + e) + v * f), alto + .03) for e, f in ((-.09, y0), (.09, y0), (.09, y1), (-.09, y1))], 'junta_v')
    for i in range(len(c)):
        a, b = q[i - 1], q[i]; n = (b - a) / max(1e-6, np.hypot(*(b - a))); n = np.array((n[1], -n[0])) * .28
        h.plano([(*(a + n), alto - .45), (*(b + n), alto - .45), (*(b + n), alto + .06), (*(a + n), alto + .06)], 'acero_v'); h.plano([(*(a + n), alto + .06), (*(b + n), alto + .06), (*b, alto + .06), (*a, alto + .06)], 'junta_v')
    for i in range(len(c)):
        a, b = np.array(c[i - 1]), np.array(c[i]); n = max(1, round(float(np.hypot(*(b - a))) / 6.))
        for k in range(n): p = a + (b - a) * k / n; p = p + (m - p) / max(1., np.hypot(*(m - p))) * .6; h.caja(p[0] - .2, p[1] - .2, -1, p[0] + .2, p[1] + .2, alto - .35, 'concreto_v')
def filtros(h, c, filas, cols, alto=2.6):
    """Bloque de celdas del dibujo an-0017 (a, b: lado corto; b, c: lado largo): muro, celdas y pasillos. Las tiras rosadas se ven en la foto sobre la unidad 4; en las 3 y 5 son supuestas."""
    a, b, d = np.array(c[0]), np.array(c[1]), np.array(c[3]); u, v = b - a, d - a; L, M = np.hypot(*u), np.hypot(*v); u, v = u / L, v / M; g = degrees(atan2(u[1], u[0]))
    with h.en(a[0], a[1], desnivel(*np.mean(c, 0)), g):
        hu = [rect(L * i / cols + .45, -M * (j + 1) / filas + .3, L * (i + 1) / cols - .45, -M * j / filas - .3) for i in range(cols) for j in range(filas)]; h.prisma(rect(0, -M, L, 0), -1.4, alto, 'muro_v', tapa='concreto_v', huecos=[q for q in hu])
        for k, q in enumerate(hu):
            (x0, y0), _, (x1, y1), _ = q; h.tapa(q, alto - .5, 'celda_v')
            for i in range(4): x = x0 + (x1 - x0) * (i + .12) / 4; h.caja(x, y0 + .2, alto - .5, x + (x1 - x0) * .19, y1 - .2, alto + .12, 'filtro_v' if (k + i) % 5 else 'filtro2_v')
        baranda(h, (L / 2, -M + .5), (L / 2, -.5), alto, paso=4.)
def estanque(h, w, l, alto=4.4):
    """Un tren como los de la foto de Crónica: mamparas de floculación y luego sedimentación con canaletas. Medidas supuestas."""
    f = l * .5; h.prisma(rect(0, -l, w, 0), -1.2, alto, 'muro_v', tapa='concreto_v', huecos=[rect(.5, -f + .4, w - .5, -.5), rect(.5, -l + .5, w - .5, -f - .4)])
    h.tapa(rect(.5, -f + .4, w - .5, -.5), alto - 1.6, 'agua4_v'); h.tapa(rect(.5, -l + .5, w - .5, -f - .4), alto - .55, 'sale_v'); n, m = 8, 11
    for i in range(1, n): y = -f * i / n; h.caja(1.2, y - .13, alto - 1.6, w - 1.2, y + .13, alto + .02, 'tabla_v')
    for i in range(n):
        for j in range(1, m): x = 1.2 + (w - 2.4) * j / m; y = -f * (i + .5) / n; h.caja(x - .07, y - f / n * .32, alto - 1.6, x + .07, y + f / n * .32, alto - .15, 'concreto_v')
    for i in range(1, 7): y = -f - (l - f) * i / 7; h.caja(.5, y - .28, alto - .6, w - .5, y + .28, alto - .12, 'blanco_v')
    baranda(h, (.3, -l), (.3, 0), alto, paso=4.); baranda(h, (w - .3, -l), (w - .3, 0), alto, paso=4.); baranda(h, (0, -f), (w, -f), alto, paso=4.)
def ventana(h):
    h.plano([(-.8, -.05, 0), (.8, -.05, 0), (.8, -.05, 1.3), (-.8, -.05, 1.3)], 'orilla_v'); [h.plano([(x, -.06, .1), (x + .64, -.06, .1), (x + .64, -.06, 1.2), (x, -.06, 1.2)], 'vidrio_v') for x in (-.7, .06)]; h.plano([(-.9, -.16, -.1), (.9, -.16, -.1), (.9, -.16, 0), (-.9, -.16, 0)], 'concreto_v'); h.plano([(-.9, -.16, 0), (.9, -.16, 0), (.9, 0, 0), (-.9, 0, 0)], 'concreto_v')
def entrada(h, w=1.1):
    """Puerta con marco, su techo y dos escalones; el de abajo llega al suelo aunque el terreno baje."""
    h.losa(rect(-w / 2 - .12, 0, w / 2 + .12, 2.3), -.05, 0, 'acero_v', atras=False); h.plano([(-w / 2, -.06, 0), (w / 2, -.06, 0), (w / 2, -.06, 2.15), (-w / 2, -.06, 2.15)], 'azul_v'); h.caja(-w / 2 - .5, -1.3, 2.5, w / 2 + .5, 0, 2.62, 'concreto_v'); h.caja(-w / 2 - .4, -1.2, -1., w / 2 + .4, 0, .0, 'concreto_v'); h.caja(-w / 2 - .4, -1.6, -1., w / 2 + .4, -1.2, -.18, 'concreto_v')
def casa(h, c, alto, mat='casa_v', techo='lamina_v', franja=True, puerta=None):
    c = orden(c); m = np.mean(c, 0); L = [float(np.hypot(*(np.array(c[i]) - c[i - 1]))) for i in range(len(c))]; A = abs(sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c)))) / 2; k = int(np.argmax(L)) if puerta is None else puerta
    with h.en(0, 0, desnivel(*m)):
        h.prisma(c, -1., alto, mat, tapa=techo); dentro = [tuple(m + (np.array(p) - m) * (1 - .6 / max(1., np.hypot(*(np.array(p) - m))))) for p in c]
        if len(c) < 9: h.prisma(c, alto, alto + .45, mat, tapa='orilla_v', huecos=[dentro])   # antepecho de la azotea
        for i, l in enumerate(L):
            with h.frente(c[i - 1], c[i]):
                if i == k: entrada(h)
                n = int((l - 1.6) / 3.4)
                if franja and n > 0: h.repite(lambda: ventana(h), [((q - (n - 1) / 2) * 3.4, 0, z) for z in np.arange(1.2, alto - 1.5, 3.2) for q in range(n) if not (i == k and z < 2 and abs((q - (n - 1) / 2) * 3.4) < 1.9)])
        if A > 150: h.repite(lambda: (h.caja(-.9, -.6, .1, .9, .6, 1.1, 'acero_v'), h.torno([(.42, 1.1), (.42, 1.2), (0, 1.2)], 'oscuro_v', n=10)), [(m[0] + x, m[1] + y, alto) for x, y in ((0, 0), (2.6, .4))])
        elif len(c) < 7: h.torno([(.55, .1), (.55, 1.1), (.3, 1.35), (.3, 1.45), (0, 1.45)], 'oscuro_v', *m, alto, n=12)   # el tinaco
def poste(h):
    h.tubo([(0, 0, -.8), (0, 0, 7.), (.5, 0, 7.5), (1.5, 0, 7.6)], [.09, .07, .05, .05], 'acero_v', n=5); h.caja(1.2, -.14, 7.5, 1.9, .14, 7.62, 'acero_v'); h.caja(1.25, -.11, 7.46, 1.85, .11, 7.5, 'luz_v')
def camioneta(h):
    ruedas(h, (-1.5, 1.45), 1.85, .36); h.caja(-2.6, -.92, .42, 2.5, .92, 1.05, 'blanco_v'); h.prisma(rect(-2.6, -.88, 1.35, .88), 1.05, 1.98, 'blanco_v'); h.plano([(1.35, -.86, 1.92), (1.95, -.86, 1.05), (1.95, .86, 1.05), (1.35, .86, 1.92)], 'vidrio_v'); [h.plano(q, 'vidrio_v') for q in ([(.35, -.9, 1.15), (1.3, -.9, 1.15), (1.3, -.9, 1.8), (.35, -.9, 1.8)], [(1.3, .9, 1.15), (.35, .9, 1.15), (.35, .9, 1.8), (1.3, .9, 1.8)], [(-2.62, .7, 1.2), (-2.62, -.7, 1.2), (-2.62, -.7, 1.8), (-2.62, .7, 1.8)])]; h.caja(2.42, -.92, .42, 2.56, .92, .66, 'oscuro_v')
def coche(h, mat): ruedas(h, (-1.3, 1.3), 1.7, .32); h.caja(-2.1, -.85, .35, 2.1, .85, .9, mat); h.prisma(rect(-1.3, -.75, .8, .75), .9, 1.42, 'vidrio_v', tapa=mat)
def tubos(h, pts, r, mat, valvulas=()):
    """Tubo a la vista, pegado al terreno, con sus apoyos y válvulas de volante rojo."""
    h.tubo([(x, y, desnivel(x, y) + r + .25) for x, y in pts], r, mat, n=10); [h.caja(x - .2, y - .2, desnivel(x, y) - .6, x + .2, y + .2, desnivel(x, y) + .3, 'concreto_v') for x, y in pts]
    for x, y in valvulas:
        with h.en(x, y, desnivel(x, y) + r + .25): h.torno([(r * 1.5, -r * .9), (r * 1.5, r * .9), (0, r * .9)], mat, n=10); h.tubo([(0, 0, r), (0, 0, r + .7)], .05, 'acero_v', n=5); h.torno([(.34, 0), (.34, .06), (0, .06)], 'rojo_v', 0, 0, r + .65, n=12)
PUERTAS = [(578.32, -5832.76, 7.), (776.21, -5601.41, 6.)]   # donde una calle cruza el contorno (OpenStreetMap); la reja y sus hojas son supuestas
def reja(h):
    q = orden(loc(D['predio'][:-1])); P = [(x - CX, y - CY, w / 2) for x, y, w in PUERTAS]; postes = []
    for a, b in zip(q, q[1:] + q[:1]):
        a, b = np.array(a), np.array(b); l = float(np.hypot(*(b - a))); u = (b - a) / l; cortes = [0., l]
        for x, y, w in P:
            t = float((np.array((x, y)) - a) @ u)
            if 0 < t < l and np.hypot(*(a + u * t - (x, y))) < 1.5:
                cortes += [t - w, t + w]
                for e, g in ((t - w, 65), (t + w, 115)):   # dos hojas abiertas hacia adentro
                    p = a + u * e
                    with h.en(*p, desnivel(*p), degrees(atan2(u[1], u[0])) + g), h.fino(.5): [h.tubo([(0, 0, z), (w - .3, 0, z)], .05, 'oscuro_v', n=4) for z in (.2, 1.2, 2.2)]; [h.tubo([((w - .3) * i / 8, 0, .2), ((w - .3) * i / 8, 0, 2.2)], .03, 'oscuro_v', n=3, tapas=False) for i in range(9)]
                    with h.en(*p, desnivel(*p)): h.caja(-.3, -.3, -.8, .3, .3, 2.7, 'casa_v')
        cortes.sort()
        for e, f in zip(cortes[::2], cortes[1::2]):
            c, d = a + u * e, a + u * f; n = max(1, round((f - e) / 4.)); A, B = [(*p, desnivel(*p)) for p in (c, d)]
            with h.fino(.4):
                for z in (.9, 2.1): h.tubo([(A[0], A[1], A[2] + z), (B[0], B[1], B[2] + z)], .035, 'malla_v', n=3)
            k = np.array((-u[1], u[0])) * .1; z = -.6; o = [(*(c - k), A[2]), (*(d - k), B[2]), (*(d + k), B[2]), (*(c + k), A[2])]
            for i in range(4): p, r = o[i], o[(i + 1) % 4]; h.plano([(p[0], p[1], p[2] - .6), (r[0], r[1], r[2] - .6), (r[0], r[1], r[2] + .45), (p[0], p[1], p[2] + .45)], 'concreto_v')
            h.plano([(p[0], p[1], p[2] + .45) for p in o], 'orilla_v'); postes += [(*(c + (d - c) * i / n), desnivel(*(c + (d - c) * i / n))) for i in range(n + 1)]
    h.repite(lambda: h.tubo([(0, 0, .3), (0, 0, 2.2)], .05, 'malla_v', n=3, tapas=False), postes)
POSTES = [(600, -5700, 60), (560, -5655, -30), (633, -5722, 90), (668, -5676, 160), (668, -5638, 160), (728, -5690, 160), (735, -5760, 20), (650, -5775, -20), (640, -5800, 70), (690, -5815, 0), (598, -5812, 60), (664, -5880, 100), (725, -5905, 180), (778, -5800, 180)]   # supuestos
def _orilla(x, y):
    mejor = None
    for c in D['calles'][21:46]:
        for a, b in zip(c, c[1:]):
            a, b = np.array(a), np.array(b); u = b - a; t = min(1., max(0., float((np.array((x, y)) - a) @ u / (u @ u)))); p = a + u * t; d = float(np.hypot(*(np.array((x, y)) - p)))
            if mejor is None or d < mejor[0]: mejor = d, p, u / np.hypot(*u)
    d, p, u = mejor; n = np.array((-u[1], u[0])); n = n if (np.array((x, y)) - p) @ n > 0 else -n; q = p + n * 4.1; return float(q[0]), float(q[1]), degrees(atan2(-n[1], -n[0]))
POSTES = [_orilla(x, y) for x, y, g in POSTES]
CAJONES = [(596.5 + 2.75 * i * cos(radians(-53.6)), -5757 + 2.75 * i * sin(radians(-53.6)), 36.4) for i in range(11)]   # el callejón corto que trae OpenStreetMap, dibujado como estacionamiento
ACOPIO = (708., -5768.)   # materiales junto a los filtros: dibujo
def equipo(h):
    for i in (0, 1, 3, 4, 7, 9):
        x, y, g = CAJONES[i]
        with sobre(h, x - CX, y - CY, g + 180 * (i % 2)): coche(h, ('blanco_v', 'acero_v', 'coche_v')[i % 3])
    with sobre(h, ACOPIO[0] - CX, ACOPIO[1] - CY, -20):
        h.bulto(-6, 0, 0, 3.2, 2.6, 1.5, 'arena_v', 9, 4, 1); h.bulto(-.5, 1.5, 0, 2.6, 2.4, 1.2, 'grava_v', 9, 4, 2); [h.tubo([(4, -2.5 + y, z), (10, -2.5 + y, z)], .3, 'azul_v', n=7) for y, z in ((0, .35), (.65, .35), (1.3, .35), (.32, .9), (.97, .9))]
    for x, y, g in POSTES:
        with sobre(h, x - CX, y - CY, g): poste(h)
    for x, y, g in ((606, -5817, 65), (603.4, -5815.8, 65)):
        with sobre(h, x - CX, y - CY, g): camioneta(h)
    f = lambda *q: [(x - CX, y - CY) for x, y in q]
    tubos(h, f((582, -5700), (596, -5706), (612, -5712)), .22, 'azul_v', f((589, -5703), (604, -5709))); tubos(h, f((603, -5647), (612, -5668)), .3, 'azul_v', f((607.5, -5657.5))); tubos(h, f((671, -5663), (676, -5653)), .3, 'azul_v', f((673.5, -5658))); tubos(h, f((700, -5880), (697, -5864)), .3, 'azul_v', f((698.5, -5872)))
    a = OCT['A2']; g = radians(20); x, y = a[0] - CX, a[1] - CY; persona_en = [(x + 12 * cos(g), y + 12 * sin(g), desnivel(x, y) + 1.75), (x - 14, y - 20, desnivel(x - 14, y - 20)), (583 - CX, -5825.5 - CY, desnivel(583 - CX, -5825.5 - CY))]; h.repite(lambda: persona(h, 'blanco_v'), persona_en)
LUCES = [((x - CX + 1.5 * cos(radians(g)), y - CY + 1.5 * sin(radians(g)), desnivel(x - CX, y - CY) + 7.3), (x - CX + 2.2 * cos(radians(g)), y - CY + 2.2 * sin(radians(g)), desnivel(x - CX, y - CY)), (1., .82, .58), 1500, 140) for x, y, g in POSTES]
SILOS = ((580.5, -5699.6, 2.2, 12.3), (584.4, -5696.9, 2.1, 12.3), (617., -5705.2, 1.8, 9.), (618.5, -5708.6, 1.8, 9.), (617.9, -5713.4, 1.9, 11.))
CASAS = ((6, 7.5), (7, 7.), (9, 13.), (11, 4.), (14, 4.), (18, 4.), (33, 4.), (30, 4.), (16, 4.5), (19, 4.), (20, 4.), (21, 4.), (22, 4.), (24, 4.), (25, 4.), (26, 3.5), (27, 3.5), (29, 5.), (31, 4.), (34, 3.5), (35, 3.5), (36, 3.5), (37, 3.5), (40, 3.5))
FILTROS = [[(679.0, -5650.9), (701.0, -5659.4), (673.7, -5741.3), (651.1, -5730.7)], [(784.4, -5693.0), (808.2, -5703.2), (785.6, -5787.8), (760.8, -5778.8)], [(529.9, -5684.), (556., -5700.5), (538.4, -5738.), (508.2, -5723.4)]]
ROJO = [(603.2, -5676.8), (619.2, -5682.6), (627.6, -5658.6), (611.6, -5652.8)]
AMARRE = [(698.6, -5802.2), (769.2, -5827.0)]
def modela(h):
    for k, eje, otros, verde, a in (('A2', 20, (108,), -157, 1), ('A1', -62, (-156,), None, 2), ('B1', -67, (-156, 22), None, 2), ('B2', 20, (108,), None, 1), ('C1', -67, (-156, 22), None, 3), ('C2', 20, (108,), None, 2), ('D1', -62, (-156,), None, 4), ('D2', 20, (108,), None, 3)):
        with sobre(h, OCT[k][0] - CX, OCT[k][1] - CY), h.en(0, 0, .3): clarificador(h, eje, otros, verde, 'agua%d_v' % a)
    # el edificio de techo rojo: 7.1 m, medidos en la foto
    e = loc(ROJO); m = np.mean(e, 0); casa(h, e, 6.7, 'muro_v', 'rojo_v'); dz = desnivel(*m); h.prisma([tuple(m + (np.array(p) - m) * 1.07) for p in e], dz + 6.7, dz + 7.2, 'muro_v', tapa='rojo_v', base='muro_v')
    for x, y, r, z in SILOS: sobre_silo(h, x - CX, y - CY, r, z)
    with sobre(h, 582.2 - CX, -5698.6 - CY): h.caja(-5.8, -4, -.6, 5.8, 4, .5, 'ladrillo_v')
    for q, f, k in zip(FILTROS, (16, 16, 8), (2, 2, 4)): filtros(h, loc(q), f, k)
    a, b = (np.array(p) - (CX, CY) for p in AMARRE); g = degrees(atan2(b[1] - a[1], b[0] - a[0])); t = float(np.hypot(*(b - a)))
    with h.en(a[0], a[1], desnivel(730 - CX, -5848 - CY), g):
        h.repite(lambda: estanque(h, 23.4, 50.), [(i * (t - 23.4) / 2, 0, 0) for i in range(3)])
        with h.en(-.1, -25., 0, 180): escalera(h, 0, 4.4)
        for y in (-6., -14., -36., -44.): h.tubo([(-.55, y, -.8), (-.55, y, 3.4), (.3, y, 3.4)], .18, 'azul_v', n=8)
        h.tubo([(-.6, -48., .5), (-.6, -3., .5)], .24, 'azul_v', n=8)
    for i in (8, 10, 17):
        with h.en(0, 0, desnivel(*np.mean(HU[i], 0))): galera(h, HU[i], 7.2)   # supuesto: los techos del fondo en la foto de Crónica
    with sobre(h, *np.mean(HU[39], 0)): h.torno([(4.6, -.6), (4.6, 8.6), (0, 9.5)], 'tanque_v', n=28)
    reja(h); equipo(h)
    for i, z in CASAS: casa(h, HU[i], z, franja=i not in (33, 36, 40))   # supuesto: las alturas, las ventanas y las puertas
def ruedas(h, xs, w, r=.5): [h.tubo([(x, y - .16, r), (x, y + .16, r)], r, 'oscuro_v', n=8) for x in xs for y in (-w / 2 + .15, w / 2 - .15)]
def persona(h, casco='rojo_v'):
    with h.fino(1.5): h.caja(-.16, -.11, 0, .16, .11, .82, 'mezclilla_v'); h.caja(-.23, -.13, .82, .23, .13, 1.42, 'naranja_v'); h.bola(0, 0, 1.44, .12, 'piel_v', n=8, m=5); h.torno([(.17, 0), (.15, .1), (0, .17)], casco, 0, 0, 1.6, n=10)
def tira(s, p, w, z, mat, llano=False):
    for j, (a, b) in enumerate(zip(p, p[1:])):
        d = np.array(b) - np.array(a); l = np.hypot(*d); n = np.array((-d[1], d[0])) / l * w / 2; e = d / l * w * .3; dz = z + .003 * (j % 3); inclina(s, [tuple(q) for q in (a - n - e, b - n + e, b + n + e, a + n - e)], dz, mat, llano=llano)
def mancha(x, y, r, k): a = np.random.default_rng(k).random(14) * .7 + .55; return [(x + r * a[i] * cos(pi * i / 7), y + r * a[i] * sin(pi * i / 7) * .7) for i in range(14)]
VEREDAS = [[(604, -5664), (596, -5676), (596, -5700), (606, -5716)], [(596, -5700), (582, -5706)], [(628, -5666), (634, -5674)], [(660, -5722), (668, -5744), (676, -5770)], [(700, -5780), (718, -5796), (730, -5800)], [(690, -5868), (690, -5886), (678, -5890)], [(640, -5800), (628, -5806)], [(746, -5722), (742, -5700)]]
def terreno(s, dx=0, dy=0, llano=False):
    """Pasto gastado, veredas, banquetas de los tanques y las calles de OpenStreetMap. El pasto y sus manchas son dibujo."""
    m = lambda q: [(x + dx, y + dy) for x, y in q]; k = lambda q, dz, mat, hu=(): inclina(s, m(q), dz, mat, [m(z) for z in hu], llano)
    k(orden(loc(D['predio'][:-1])), .03, 'pasto_v')
    for i, (x, y, r) in enumerate(((600, -5735, 9), (650, -5812, 7), (725, -5780, 6), (655, -5930, 8), (565, -5745, 7), (770, -5900, 9), (690, -5620, 8), (640, -5865, 7), (735, -5610, 6), (560, -5690, 5), (795, -5740, 7))): k(mancha(x - CX, y - CY, r, i), .04 + .001 * i, 'gastado_v')
    for i, q in enumerate(VEREDAS): tira(s, m(loc(q)), 2.1, .055 + .001 * i, 'gastado_v', llano)
    if llano: detalles(k, lambda q, w, z, mat: tira(s, m(loc(q)), w, z, mat, True))
    for i, c in enumerate(D['calles']): tira(s, m(loc(c)), 6.5, .07 + .01 * (i % 9), 'asfalto_v', llano)
    for i in OCT: k(octo(R + 2.4, OCT[i][0] - CX, OCT[i][1] - CY), .17, 'piso_v')
    for i in (6, 7, 9, 11, 13, 16, 20): c = orden(HU[i]); o = np.mean(c, 0); k([tuple(o + (np.array(p) - o) * (1 + 1.6 / max(3., np.hypot(*(np.array(p) - o))))) for p in c], .09, 'piso_v')
    k(rect(598 - CX, -5822 - CY, 611 - CX, -5811 - CY), .165, 'asfalto_v')
def detalles(k, t):
    """Lo que se pisa: tierra pelona, veredas anchas, guarnición, grava, humedad junto a los tubos, registros y cajones. En la foto del dron se ven caminos de tierra, orillas claras y coches; el lugar de cada cosa es dibujo."""
    z = np.random.default_rng(11); en = lambda x, y, r, i, dz, mat: k(mancha(x - CX, y - CY, r, i), dz, mat)
    for i in range(46):   # pasto ralo y tierra, en manchas de tres tamaños
        x, y = 520 + z.random() * 300, -5950 + z.random() * 330; en(x, y, 2.2 + 5 * z.random() ** 2, 40 + i, .0405 + .0002 * i, ('gastado_v', 'tierra_v', 'seco_v')[i % 3])
    for i, (q, w) in enumerate((([(596, -5676), (560, -5655), (545, -5668)], 1.8), ([(606, -5716), (590, -5732), (575, -5745)], 1.6), ([(634, -5674), (668, -5676), (680, -5650)], 1.4), ([(680, -5758), (708, -5768), (735, -5760), (752, -5742)], 2.2), ([(708, -5768), (712, -5800)], 2.), ([(648, -5852), (670, -5880), (690, -5886), (704, -5900)], 2.), ([(690, -5886), (740, -5900), (765, -5880)], 1.5), ([(716, -5644), (740, -5660), (752, -5680)], 1.6), ([(630, -5796), (660, -5815), (698, -5815)], 2.), ([(568, -5760), (548, -5762), (535, -5745)], 1.6))): t(q, w + .9, .05 + .0004 * i, 'gastado_v'); t(q, w * .55, .054 + .0004 * i, 'tierra_v')
    for i, c in enumerate(D['calles'][21:46]): t(c, 7.3, .058 + .0001 * i, 'orilla_c')
    for i in OCT: k(octo(R + 3.7, OCT[i][0] - CX, OCT[i][1] - CY), .15, 'grava_v'); en(OCT[i][0] + 24, OCT[i][1] - 8, 3.4, 90 + ord(i[0]) + ord(i[1]), .151, 'humedo_v')
    for i, (x, y, r) in enumerate(((589, -5705, 3), (604, -5712, 2.6), (607, -5657, 2.6), (674, -5659, 2.4), (698, -5873, 3), (694, -5806, 4), (700, -5850, 3.5), (662, -5744, 3), (770, -5792, 3.4))): en(x, y, r, 120 + i, .06 + .0002 * i, 'humedo_v')
    for i, (x, y) in enumerate(((625, -5690), (648, -5678), (600, -5655), (566, -5700), (608, -5727), (640, -5745), (664, -5768), (676, -5738), (700, -5700), (719, -5676), (730, -5718), (752, -5722), (690, -5790), (654, -5812), (651, -5836), (680, -5882), (692, -5912), (727, -5890), (618, -5812), (588, -5748))): q = rect(x - CX - .75, y - CY - .75, x - CX + .75, y - CY + .75); k(q, .19, 'orilla_v'); k(kit.circulo(x - CX, y - CY, .48, 14), .191, 'tapa_v')
    (x0, y0, g), (x1, y1, _) = CAJONES[0], CAJONES[-1]; u = np.array((cos(radians(g)), sin(radians(g)))); v = np.array((u[1], -u[0])); a, b = np.array((x0, y0)) - v * 1.6, np.array((x1, y1)) + v * 1.6; at = lambda p: tuple(np.array(p) - (CX, CY)); k(orden([at(a - u * 2.8), at(b - u * 2.8), at(b + u * 2.8), at(a + u * 2.8)]), .162, 'asfalto_v')
    for i in range(12): p = np.array((x0, y0)) + v * 2.75 * (i - .5); k(orden([at(p - u * 2.5 - v * .07), at(p - u * 2.5 + v * .07), at(p + u * 2.5 + v * .07), at(p + u * 2.5 - v * .07)]), .165, 'raya_v')
    x, y = ACOPIO; en(x, y, 11, 77, .056, 'tierra_v')
def suelo(s): inclina(s, rect(-330, -330, 330, 330), -.05, 'banqueta'); terreno(s)
def suelo_miravalle(e):
    import miravalle_obra as O; x, y = e['centro']; terreno(e['s'], CX - x, CY - y, True); O.terreno(e['s'], O.OX - x, O.OY - y, True)
suelo_miravalle.lamparas = [(x + 1.5 * cos(radians(g)) - 760, y + 1.5 * sin(radians(g)) + 5765) for x, y, g in POSTES]
CUADRO = 7.
def lejos(h):
    for x, y in OCT.values():
        with sobre(h, x - CX, y - CY):
            c = [octo(r) for r in (R, 13.2, 5.8)]
            for i in range(8):
                j = (i + 1) % 8; h.plano([(*c[0][i], -.6), (*c[0][j], -.6), (*c[0][j], 1.25), (*c[0][i], 1.25)], 'v'); [h.plano([(*p[i], 1.1), (*p[j], 1.1), (*q[j], 1.1), (*q[i], 1.1)], 'v') for p, q in zip(c, c[1:])]
            h.tapa(c[2], 2.1, 'v')
    def bloque(c, alto):
        c = orden(c)
        with h.en(0, 0, desnivel(*np.mean(c, 0))):
            for i in range(len(c)): a, b = c[i - 1], c[i]; h.plano([(*a, -1), (*b, -1), (*b, alto), (*a, alto)], 'v')
            h.tapa(c, alto, 'v')
    for q in FILTROS: bloque(loc(q), 2.6)
    bloque(loc([(698.6, -5802.2), (769.2, -5827.), (754.8, -5896.4), (682.8, -5865.)]), 4.4); bloque(loc(ROJO), 7.2)
    for i in (8, 10, 17): bloque(HU[i], 7.2)
    for i, z in CASAS: bloque(HU[i], z)
    for x, y, r, z in SILOS:
        with sobre(h, x - CX, y - CY): h.torno([(r, 0), (r, z - 1.), (0, z)], 'v', n=8)
    with sobre(h, *np.mean(HU[39], 0)): h.torno([(4.6, 0), (4.6, 8.6), (0, 9.5)], 'v', n=12)
