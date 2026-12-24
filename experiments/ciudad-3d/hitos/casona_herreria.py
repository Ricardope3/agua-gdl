"""La herrería de las casonas, dibujada con curvas: cada celda guarda la distancia a la orilla del fierro, así el visor la recorta nítida de cerca. También los azulejos pintados.
Sin Blender: python3 casona_herreria.py SALIDA.png [azulejos] para verlos."""
import numpy as np
from math import pi, sin, cos, radians
ALCANCE = .05; LADO = 1024   # metros que caben de cada lado de la orilla; pixeles de ancho de la hoja

def rizo(x, y, l, g=0., v=1.1, s=1, abre=.55, cola=0.):
    """Un rizo de forja: curva que se cierra en espiral en las puntas. l: metros de lado a lado; g: rumbo en grados; v: qué tanto se enrosca; s: 1 en C, -1 en S; cola: parte de una punta que se queda abierta."""
    gira = lambda p, q: np.c_[p[:, 0] * q[0] - p[:, 1] * q[1], p[:, 0] * q[1] + p[:, 1] * q[0]]
    t = np.linspace(-1 + cola, 1, 700); k = (abre + np.abs(t) ** 3 * v * 25.) * (np.sign(t) if s < 0 else 1); d = t[1] - t[0]; m = np.argmin(np.abs(t)); a = np.cumsum(k) * d; p = np.cumsum(np.c_[np.cos(a), np.sin(a)], 0) * d; q = p[-1] - p[0]; q /= np.hypot(*q); p = gira(p - p[m], (q[0], -q[1])); e = l / np.ptp(p[:, 0]); p[:, 0] -= (p[:, 0].max() + p[:, 0].min()) / 2; p = gira(p * e, (cos(radians(g)), sin(radians(g))))
    w = np.r_[0, np.cumsum(np.maximum(np.abs(np.diff(a)) / .3, np.hypot(*np.diff(p, axis=0).T) / .05))]; return p[np.r_[np.searchsorted(w, np.arange(0, w[-1], 1.)), len(p) - 1]] + [x, y]
def aro(x, y, r, ry=None, n=24): t = np.linspace(0, 2 * pi, n + 1); return np.c_[x + r * np.cos(t), y + (ry or r) * np.sin(t)]
def recta(*p): return np.array(p, float)
def espejo(c, x): return [q * [-1, 1] + [2 * x, 0] for q in c]
def hoja(x, y, l, g, w=.3): t = np.linspace(0, 1, 9); f = np.sin(pi * t) * w * l; c, s = cos(radians(g)), sin(radians(g)); q = np.r_[np.c_[t * l, f], np.c_[t[::-1] * l, -f[::-1]]]; return q @ np.array([[c, s], [-s, c]]) + [x, y]

def corazon():   # barandal del portal de la casa Zuno: corazones de rizos entre barrotes, con una cenefa arriba
    w, h = .56, .92; m = [(rizo(.135, .385, .54, -104, 1.15), .0065), (rizo(.215, .43, .27, -100, 1.1), .005), (rizo(.125, .115, .20, 196, 1.05), .005)]; c = [(recta((x, 0), (x, h)), .009) for x in (0, w)] + m + [(q, e) for q, (_, e) in zip(espejo([q for q, _ in m], w / 2), m)]
    return w, h, c + [(aro(w / 2, .66, .033), .006), (aro(w / 2, .245, .024), .008), (recta((0, .72), (w, .72)), .008), (recta((0, .05), (w, .05)), .008), (recta((0, .895), (w, .895)), .012)] + [(rizo(x, .805, .165, 8, 1.1, -1), .005) for x in (.093, .28, .467)], []
def ovalos():   # el balcón del segundo cuerpo
    w, h = .34, .95; t = np.linspace(0, 1, 30); o = lambda f: np.c_[w * (.5 + .5 * np.sin(2 * pi * t + f)), .10 + .74 * t]; c = [(o(0), .0065), (o(pi), .0065), (recta((0, .05), (w, .05)), .009), (recta((0, .90), (w, .90)), .012)]
    return w, h, c + [(aro(w / 2, z, .024, n=12), .008) for z in (.285, .655)] + [(rizo(w / 2 + s * .062, z, .17, -90 * s, 1.05), .0045) for z in (.285, .655) for s in (-1, 1)], []
def cancel():   # la reja del zaguán: barrotes y rombos de rizos abajo, abanico arriba
    w, h, z = 2.4, 3.5, 2.05; c = [(recta((x, .34), (x, z)), .008) for x in np.linspace(.12, w - .12, 21)] + [(recta((0, q), (w, q)), .013) for q in (.02, .34, 1.02, z - .16, z)] + [(recta((x, 0), (x, z)), .016) for x in (.03, .32, w / 2 - .018, w / 2 + .018, w - .32, w - .03)]
    for x0 in (.42, 1.22):
        for i in range(2):
            x = x0 + .19 + i * .38
            for s in (-1, 1): c += [(rizo(x + s * .10, 1.44, .46, 90 * s, 1.15), .009), (rizo(x + s * .10, .68, .42, 90 * s, 1.15), .009)]
            c += [(aro(x, 1.44, .035), .009), (aro(x, .68, .035), .009)]
        c += [(aro(x0 + .38, .18, .1), .010)] + [(rizo(x0 + .38 + s * .25, .18, .26, 0, 1.1, s), .008) for s in (-1, 1)]
    for s in (0, 1):
        x = .175 if not s else w - .175
        for i in range(5): c.append((rizo(x, .52 + i * .335, .32, 80 if s else 100, 1.1, -1), .008))
    for r, e in ((.17, .012), (.90, .012), (1.18, .014)): t = np.linspace(0, pi, 40); c.append((np.c_[w / 2 + r * np.cos(t), z + r * np.sin(t)], e))
    for i in range(21): a = pi * i / 20; c.append((recta((w / 2 + .17 * cos(a), z + .17 * sin(a)), (w / 2 + .90 * cos(a), z + .90 * sin(a))), .007 if i % 2 else .009))
    for i in range(13): a = pi * (i + .5) / 13; c.append((rizo(w / 2 + 1.04 * cos(a), z + 1.04 * sin(a), .27, a * 180 / pi + 100, 1.1, -1), .008))
    for i in range(7): a = pi * (i + .5) / 7; [c.append((rizo(w / 2 + .66 * cos(a) - s * .055 * sin(a), z + .66 * sin(a) + s * .055 * cos(a), .32, a * 180 / pi + (180 if s > 0 else 0), 1.1), .008)) for s in (-1, 1)]
    return w, h, c, []
def latigo():   # tallos de art nouveau que nacen abajo y se enroscan
    w, h = 1.3, .95; m = [(rizo(.34, .47, .80, 62, .9, -1, .25, .12), .011), (rizo(.50, .70, .42, 20, 1.1, 1), .008), (rizo(.13, .36, .46, 100, 1., 1), .008), (rizo(.47, .24, .40, -14, 1., -1), .008)]
    return w, h, [(recta((0, .05), (w, .05)), .01), (recta((0, .92), (w, .92)), .013)] + m + [(q, e) for q, (_, e) in zip(espejo([q for q, _ in m], w / 2), m)] + [(aro(w / 2, .56, .06, .11), .009), (recta((w / 2, .05), (w / 2, .45)), .009)], [hoja(w / 2, .47, .19, 90, .25), hoja(.10, .62, .16, 60), hoja(w - .10, .62, .16, 120), hoja(.30, .12, .12, 30), hoja(w - .30, .12, .12, 150)]
def lazo():   # estrellas de ocho puntas trenzadas
    w, h = .9, .9; c = []; r = .30
    for i, j in ((.5, .5),):
        for g in (0, pi / 4): c.append((np.array([(w * i + r * 1.08 * cos(g + pi / 4 + k * pi / 2), h * j + r * 1.08 * sin(g + pi / 4 + k * pi / 2)) for k in range(5)]), .011))
        c.append((aro(w * i, h * j, .10, n=8), .008))
    for k in range(8): a = k * pi / 4; f = .45 / max(abs(cos(a)), abs(sin(a))); c.append((recta((w / 2 + .32 * cos(a), h / 2 + .32 * sin(a)), (w / 2 + f * cos(a), h / 2 + f * sin(a))), .009))
    for x in (0, w):
        for y in (0, h): c.append((aro(x, y, .13, n=8), .010))
    return w, h, c, []
def lanza():   # reja de ventana: barrotes con nudos y una cenefa de rizos
    w, h = .48, 1.; c = [(recta((x, 0), (x, h)), .009) for x in (.0, .12, .24, .36, .48)] + [(recta((0, q), (w, q)), .010) for q in (.02, .40, .60, .98)] + [(aro(x, .5, .055, .085, 16), .006) for x in (.06, .18, .30, .42)]; return w, h, c, []
def celosia():   # enrejado de madera en diagonal
    w = h = .24; return w, h, [(recta((0, 0), (w, h)), .012), (recta((0, h), (w, 0)), .012), (recta((0, 0), (w, 0)), .004), (recta((0, 0), (0, h)), .004)], []
def verja_z():   # la barda de la casa Zuno: rizos entre lanzas
    w, h = 1.0, 1.75; m = []
    for i in range(3):
        x = w * (i + .5) / 3
        for s in (-1, 1): m += [(rizo(x + s * .072, .47, .62, 90 * s, 1.15), .0085), (rizo(x + s * .068, 1.02, .34, 90 * s, 1.1), .0075)]
        m += [(aro(x, .47, .030), .009), (aro(x, 1.02, .022, n=12), .008)]
    return w, h, [(recta((x, .0), (x, 1.52)), .0105) for x in np.linspace(0, w, 4)] + [(recta((x, 1.24), (x, 1.44)), .008) for x in np.linspace(0, w, 7)[1::2]] + [(recta((0, z), (w, z)), .012) for z in (.07, .84, 1.24)] + m, [lanzon(x, 1.47, .28, .040) for x in np.linspace(0, w, 4)] + [lanzon(x, 1.40, .20, .030) for x in np.linspace(0, w, 7)[1::2]]
def lanzon(x, z, l, a): return np.array([(x - a * .5, z), (x + a * .5, z), (x + a * .32, z + l * .14), (x + a, z + l * .36), (x, z + l), (x - a, z + l * .36), (x - a * .32, z + l * .14)])
def verja_f():   # a la francesa: barrotes finos, cenefa de aros y puntas de flor de lis
    w, h = 1.0, 2.05; n = 8; xs = np.linspace(0, w, n + 1); c = [(recta((x, 0), (x, 1.80 if i % 2 == 0 else 1.62)), .0095) for i, x in enumerate(xs)] + [(recta((0, z), (w, z)), .012) for z in (.06, .34, 1.28, 1.52)]
    for i in range(n): x = w * (i + .5) / n; c += [(aro(x, 1.40, .046, .092, 18), .0065), (aro(x, .20, .046, .11, 18), .0065)]
    for i in range(n // 2): x = w * (i + .5) / (n / 2); c += [(rizo(x + s * .058, .60, .42, 90 * s, 1.1), .0065) for s in (-1, 1)] + [(aro(x, .60, .02, n=10), .008)]
    p = []
    for i, x in enumerate(xs): z = 1.78 if i % 2 == 0 else 1.60; k = 1. if i % 2 == 0 else .72; p += [np.array([(x - .014 * k, z), (x + .014 * k, z), (x + .036 * k, z + .11 * k), (x, z + .25 * k), (x - .036 * k, z + .11 * k)])] + [np.array([(x + s * .010 * k, z + .03 * k), (x + s * .052 * k, z + .06 * k), (x + s * .070 * k, z + .13 * k), (x + s * .042 * k, z + .115 * k)]) for s in (-1, 1)]
    return w, h, c, p
def verja_m():   # morisca: arcos lobulados sobre estrellas
    w, h = 1.0, 1.90; c = [(recta((x, 0), (x, 1.66)), .011) for x in (0, .5, 1.)] + [(recta((0, z), (w, z)), .012) for z in (.06, .62, 1.62)]
    for x in (.25, .75):
        for g in (0, pi / 4): c.append((np.array([(x + .205 * cos(g + pi / 4 + k * pi / 2), .34 + .205 * sin(g + pi / 4 + k * pi / 2)) for k in range(5)]), .0085))
        c.append((aro(x, .34, .062, n=8), .007)); t = np.linspace(0, pi, 90); r = 1 - .21 * (1 - np.abs(np.sin(5 * t)) ** .8); c.append((np.c_[x + .215 * r * np.cos(t), 1.22 + .33 * r * np.sin(t)], .0095))
        c += [(recta((x + s * .170, .62), (x + s * .170, 1.22)), .009) for s in (-1, 1)] + [(recta((x + s * .085, .62), (x + s * .085, 1.44)), .0075) for s in (-1, 1)] + [(recta((x, .62), (x, 1.50)), .0075), (aro(x, .98, .045, n=8), .0075)]
    return w, h, c, [lanzon(x, 1.62, .27, .048) for x in (0, .5, 1.)] + [lanzon(x, 1.62, .18, .036) for x in (.25, .75)]
def verja_t():   # la de la casa Clavigero: barrotes derechos y puntas de lanza
    w, h = 1.0, 1.70; xs = np.linspace(0, w, 8); return w, h, [(recta((x, 0), (x, 1.46)), .0105) for x in xs] + [(recta((0, z), (w, z)), .013) for z in (.10, .72, 1.30)] + [(aro((a + b) / 2, .72 + .072, .058, n=16), .0055) for a, b in zip(xs, xs[1:])], [lanzon(x, 1.43, .25, .034) for x in xs]
def traceria():   # ventana morisca: estrellas de ocho en madera
    w = h = .44; c = []
    for g in (0, pi / 4): c.append((np.array([(w / 2 + .172 * cos(g + pi / 4 + k * pi / 2), h / 2 + .172 * sin(g + pi / 4 + k * pi / 2)) for k in range(5)]), .010))
    c += [(aro(w / 2, h / 2, .060, n=8), .009)] + [(recta((w / 2 + .172 * cos(k * pi / 4), h / 2 + .172 * sin(k * pi / 4)), (w / 2 + .22 / max(abs(cos(k * pi / 4)), abs(sin(k * pi / 4))) * cos(k * pi / 4), h / 2 + .22 / max(abs(cos(k * pi / 4)), abs(sin(k * pi / 4))) * sin(k * pi / 4))), .009) for k in range(8)]
    return w, h, c, []
# nombre: (dibujo, columna, renglón y celdas de 256 en la hoja)
DIBUJOS = {'cancel': (cancel, 0, 0, 2), 'corazon': (corazon, 2, 0, 1), 'ovalos': (ovalos, 3, 0, 1), 'latigo': (latigo, 2, 1, 1), 'lazo': (lazo, 3, 1, 1), 'lanza': (lanza, 0, 2, 1), 'celosia': (celosia, 1, 2, 1), 'verja_z': (verja_z, 2, 2, 1), 'verja_f': (verja_f, 3, 2, 1), 'verja_m': (verja_m, 0, 3, 1), 'verja_t': (verja_t, 1, 3, 1), 'traceria': (traceria, 2, 3, 1)}

def distancia(w, h, curvas, llenos, res):
    x, y = np.meshgrid((np.arange(res) + .5) / res * w, (np.arange(res) + .5) / res * h); D = np.full((res, res), 9., np.float32)
    for c, e in curvas:
        for dx in (-w, 0, w):
            q = c + [dx, 0]
            if q[:, 0].max() < -.1 or q[:, 0].min() > w + .1: continue
            for a, b in zip(q[:-1], q[1:]):
                d = b - a; l = d @ d
                if l < 1e-12: continue
                t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / l, 0, 1); D = np.minimum(D, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]) - e)
    for p in llenos:
        s = np.full((res, res), 9., np.float32); den = np.zeros((res, res), bool)
        for a, b in zip(p, np.roll(p, -1, 0)):
            d = b - a; l = d @ d
            if l < 1e-12: continue
            t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / l, 0, 1); s = np.minimum(s, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])); den ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / np.where(b[1] == a[1], 1e-9, b[1] - a[1]) + a[0])
        D = np.minimum(D, np.where(den, -s, s))
    return D
_hechas = {}
def celda(n, res=None):
    """(ancho, alto, distancias de abajo arriba)"""
    f, _, _, k = DIBUJOS[n]; res = res or 256 * k
    if (n, res) not in _hechas: w, h, c, p = f(); _hechas[n, res] = w, h, distancia(w, h, c, p, res)
    return _hechas[n, res]
def hoja_herrajes():
    im = np.full((LADO, LADO), 255, np.uint8); datos = {}
    for n, (_, i, j, k) in DIBUJOS.items(): w, h, D = celda(n); r = 256 * k; im[j * 256:j * 256 + r, i * 256:i * 256 + r] = np.clip((.5 + D / (2 * ALCANCE)) * 255 + .5, 0, 255).astype(np.uint8)[::-1]; datos[n] = dict(w=w, h=h, x=i * 256 / LADO, y=j * 256 / LADO, l=r / LADO, lleno=round(float((D < 0).mean()), 3))
    return im, datos

# ---- azulejos pintados: cuadros que se repiten, filas de abajo arriba, sRGB 0-1 ----
def _hex(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
COB, CRE, AMA, VER, BAR, TUR = map(_hex, ('#23479c', '#f3ecd9', '#e9b23c', '#3f8a63', '#b5502f', '#4f9fa8'))
def _mascara(d, px): return np.clip(.5 - d / px, 0, 1)[..., None]
def talavera(res=256, fondo=CRE, tinta=COB, centro=AMA, hojas=COB, junta=_hex('#c9bfa6')):
    """Cuatro piezas que arman una flor y, entre ellas, un rombo."""
    x, y = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res); px = 1.6 / res; im = np.ones((res, res, 3), np.float32) * fondo; pon = lambda d, c: np.copyto(im, im + (c - im) * _mascara(d, px))
    X, Y = x - .5, y - .5; a, r = np.arctan2(Y, X), np.hypot(X, Y); pon(r - (.25 + .13 * np.cos(4 * a)), tinta); pon(r - (.155 + .085 * np.cos(4 * a)), fondo); b = a + pi / 4; pon(np.maximum(r - (.20 + .17 * np.cos(4 * b)), .0 * r), hojas); pon(r - .115, fondo); pon(r - .085, centro); pon(r - .03, tinta)
    for cx in (0, 1):
        for cy in (0, 1): q = np.abs(x - cx) + np.abs(y - cy); pon(q - .23, tinta); pon(q - .165, centro); pon(q - .09, fondo)
    g = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); g = np.minimum(g, np.minimum(np.abs(x - .5), np.abs(y - .5))); pon(g - .006, junta); return im
def zigzag(res=256, colores=(COB, CRE, AMA, CRE), junta=_hex('#c9bfa6')):
    x, y = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res); n = 8; i, j = np.floor(x * n).astype(int), np.floor(y * n).astype(int); z = np.abs((i % 8) - 3.5).astype(int); k = (j + z) % len(colores); im = np.array(colores, np.float32)[k]; g = np.minimum(np.abs(x * n - np.round(x * n)), np.abs(y * n - np.round(y * n))); return im + (junta - im) * _mascara(g - .035, .05)
def estrella(res=256):
    x, y = np.meshgrid((np.arange(res) + .5) / res - .5, (np.arange(res) + .5) / res - .5); px = 1.6 / res; im = np.ones((res, res, 3), np.float32) * CRE; pon = lambda d, c: np.copyto(im, im + (c - im) * _mascara(d, px)); cua = lambda x, y: np.maximum(np.abs(x), np.abs(y)); rom = lambda x, y: (np.abs(x) + np.abs(y)) * .7071
    e = np.minimum(cua(x, y), rom(x, y)); pon(e - .30, COB); pon(e - .262, CRE); pon(e - .225, VER); pon(np.maximum(cua(x, y), rom(x, y)) - .155, CRE); pon(np.minimum(cua(x, y), rom(x, y)) - .085, BAR)
    for cx in (-.5, .5):
        for cy in (-.5, .5): e = np.minimum(cua(x - cx, y - cy), rom(x - cx, y - cy)); pon(e - .165, COB); pon(e - .13, AMA); pon(e - .06, CRE)
    for a, b in ((.5, 0), (0, .5), (-.5, 0), (0, -.5)): pon(cua(x - a, y - b) - .10, BAR); pon(rom(x - a, y - b) - .06, CRE)
    return im
def florero(res=256):
    """Tablero de 6 por 9 piezas: un jarrón con su ramo y su cenefa."""
    n, m = 6, 9; W, H = res, res * m // n; x, y = np.meshgrid((np.arange(W) + .5) / W - .5, (np.arange(H) + .5) / W); px = 1.6 / W; im = np.ones((H, W, 3), np.float32) * CRE; pon = lambda d, c: np.copyto(im, im + (c - im) * _mascara(d, px)); L = m / n
    b = np.minimum(np.minimum(x + .5, .5 - x), np.minimum(y, L - y)); pon(b - .085, COB); pon(b - .07, AMA); pon(b - .055, COB); r = np.where(y < .46, .135 * np.sqrt(np.clip(1 - ((y - .33) / .17) ** 2, 0, 1)), .06 + .35 * np.clip(y - .5, 0, 1)); pon(np.where((y > .17) & (y < .56), np.abs(x) - r, 1.), COB); pon(np.where((y > .26) & (y < .40), np.abs(x) - r + .022, 1.), CRE); pon(np.hypot(x, y - .33) - .045, AMA); pon(np.maximum(np.abs(x) - .10, np.abs(y - .165) - .012), COB)
    for a, l in ((0, .50), (24, .46), (-24, .46), (48, .40), (-48, .40), (72, .32), (-72, .32), (12, .33), (-12, .33), (36, .28), (-36, .28)):
        q = radians(a); X, Y = l * sin(q), .55 + l * cos(q); d = np.abs((x) * cos(q) - (y - .55) * sin(q)); s = x * sin(q) + (y - .55) * cos(q); pon(np.where((s > 0) & (s < l), d - .007, 1.), VER); k = [COB, BAR, AMA, TUR][abs(a) // 12 % 4]; A, R = np.arctan2(y - Y, x - X), np.hypot(x - X, y - Y); pon(R - (.052 + .016 * np.cos(6 * A)), k); pon(R - .02, CRE if k is AMA else AMA)
        for e in (-1, 1): u, v = l * .62 * sin(q) + e * .035 * cos(q), .55 + l * .62 * cos(q) - e * .035 * sin(q); w = q + e * .8; a1, b1 = (x - u) * sin(w) + (y - v) * cos(w), (x - u) * cos(w) - (y - v) * sin(w); pon(np.hypot(a1 / 2.4, b1) - .014, VER)
    g = np.minimum(np.abs((x + .5) * n - np.round((x + .5) * n)), np.abs(y * n - np.round(y * n))) / n; pon(g - .0035, _hex('#c9bfa6')); return im
AZULEJOS = {'talavera': (talavera, .32), 'zigzag': (zigzag, 1.12), 'estrella': (estrella, .46), 'talavera_v': (lambda r=256: talavera(r, CRE, VER, AMA, BAR), .32), 'florero': (florero, 1.24)}

if __name__ == '__main__':
    import sys, zlib, struct
    if len(sys.argv) > 2: im = np.concatenate([np.concatenate([f()[::-1]] * 2, 1) for n, (f, _) in AZULEJOS.items() if n != 'florero'], 0); f = florero()[::-1]; im = np.concatenate([im, np.pad(f, ((0, len(im) - len(f)), (0, 0), (0, 0)), constant_values=1)], 1); im = (np.clip(im, 0, 1) * 255).astype(np.uint8)
    else: q, d = hoja_herrajes(); print(d); im = np.where(q[..., None] < 128, [40, 60, 80], [240, 236, 226]).astype(np.uint8)
    h, w = im.shape[:2]; ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b)); open(sys.argv[1], 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(b''.join(b'\0' + r.tobytes() for r in im), 6)) + ch(b'IEND', b''))
