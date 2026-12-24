"""Follaje de papel para las casonas: ramas, hiedra, palmas y flores recortadas. Cada celda guarda dos planos: la distancia a la orilla, para cortar nítido, y el tono de cada hoja, doblada por su nervio.
Con la herrería (casona_herreria.py) arma la hoja de recortes que carga el visor. Sin Blender: python3 casona_papel.py SALIDA.png para verla."""
import numpy as np
from math import pi, sin, cos, radians
import casona_herreria as he
class Papel:
    """Un pliego de w x h metros. Lo que se pega después queda encima y le hace una sombrita a lo de abajo."""
    def __init__(s, w, h, res=256, gira=False): s.w, s.h, s.res = w, h, res; s.x, s.y = np.meshgrid((np.arange(res) + .5) / res * w, (np.arange(res) + .5) / res * h); s.D = np.full((res, res), 9., np.float32); s.T = np.full((res, res), .35, np.float32); s.vuelta = gira
    def pega(s, x, y, forma, tono):
        for dx in ((-s.w, 0, s.w) if s.vuelta else (0,)):
            for dy in ((-s.h, 0, s.h) if s.vuelta else (0,)):
                X, Y = s.x - x - dx, s.y - y - dy; d, t = forma(X, Y); k = d < 0; borde = (d > 0) & (d < .007) & (s.D < 0); s.T[borde] -= .11 * (1 - d[borde] / .007); s.T[k] = (tono + t)[k] if isinstance(t, np.ndarray) else tono + t; s.D = np.minimum(s.D, d)
    def hoja(s, x, y, l, g, a=.4, tono=.4, punta=1.25, doblez=.09):
        """Hoja entera de largo l que sale de (x, y) con rumbo g."""
        c, q = cos(radians(g)), sin(radians(g))
        def f(X, Y): u, v = (X * c + Y * q) / l, -X * q + Y * c; k = np.clip(u, 0, 1); W = a * l * .5 * np.sin(pi * k ** (1 / punta)) ** .8; e = np.where((u > 0) & (u < 1), (np.abs(v) - W) * .86, np.hypot(np.where(u > 0, u - 1, u) * l, v)); return e, np.where(v > 0, doblez, -doblez) - .05 * (np.abs(v) < .0022)
        s.pega(x, y, f, tono)
    def flor(s, x, y, r, n=3, g=0., tono=.9, hondo=.34, centro=None):
        """Flor de n pétalos, también de tono parejo por pétalo."""
        def f(X, Y): A, R = np.arctan2(Y, X) - radians(g), np.hypot(X, Y); return (R - r * (1 - hondo + hondo * np.abs(np.cos(n * A / 2)) ** .7)) * .85, .05 * np.sign(np.sin(n * A)) - .05 * (R < r * .3)
        s.pega(x, y, f, tono)
        if centro: s.pega(x, y, lambda X, Y: (np.hypot(X, Y) - r * .22, 0.), centro)
def ramita(res=256):
    """Racimo apretado de hojas chicas; con él se hacen copas, setos y macetas."""
    p = Papel(.7, .7, res); z = np.random.default_rng(3); c = .35
    for n, r, l, t in ((38, .222, .078, .10), (34, .187, .082, .18), (29, .151, .084, .26), (23, .115, .084, .34), (17, .079, .084, .42), (11, .043, .082, .49), (5, .010, .074, .55)):
        o = z.random() * 360
        for i in range(n): g = o + 360 * i / n + z.normal() * 6; q = radians(g); e = r * (1 + .07 * z.normal()); p.hoja(c + e * cos(q), c + e * sin(q), l * (.8 + .4 * z.random()), g + z.normal() * 26, .62, min(.62, t + z.normal() * .055))
    return p
def florida(res=256, n=34, petalos=3, r=.056):
    """Rama cargada de flor: bugambilia, jacaranda."""
    p = Papel(.7, .7, res); z = np.random.default_rng(8); c = .35
    for i in range(22): g = 360 * i / 22 + z.normal() * 10; q = radians(g); p.hoja(c + .23 * cos(q), c + .23 * sin(q), .092, g + z.normal() * 22, .52, .20 + z.random() * .32)
    for i in range(n): a = i * 2.39996; R = .262 * ((i + .6) / n) ** .5; p.flor(c + R * cos(a) + z.normal() * .01, c + R * sin(a) + z.normal() * .01, r * (.85 + .35 * z.random()), petalos, z.random() * 360, .84 + .13 * z.random())
    return p
def hiedra(res=256):
    """Enredadera que se repite por los cuatro lados."""
    p = Papel(1., 1., res, True); z = np.random.default_rng(5); lug = []
    while len(lug) < 74:
        q = z.random(2)
        if all(np.hypot(*((q - o + .5) % 1 - .5)) > .072 for o in lug): lug.append(q)
    for x, y in lug: g = -90 + z.normal() * 45; t = .15 + .5 * z.random(); q = radians(g); [p.hoja(x - .02 * cos(q), y - .02 * sin(q), l, g + d, .62, t) for d, l in ((52, .085), (-52, .085), (0, .115))]
    return p
def palma(res=256):
    """Hoja de palmera, de su base (abajo) a la punta."""
    p = Papel(1.1, 3.0, res); z = np.random.default_rng(2); n = 30
    for i in range(n):
        t = (i + .5) / n; y = .06 + 2.62 * t; l = .56 * sin(pi * (.14 + .80 * t)) ** .7
        for s in (-1, 1): p.hoja(.55, y, l, 90 - s * (66 - 34 * t), .17, .30 + .28 * (i % 2) + z.normal() * .05, 1.1, .05)
    p.hoja(.55, 2.62, .36, 90, .16, .5); p.pega(.55, 1.36, lambda X, Y: (np.maximum(np.abs(X) - .014 * (1.3 - Y / 2.7), np.abs(Y) - 1.34), 0.), .66); return p
def abanico(res=256):
    """Hoja de palma de abanico; nace al centro, abajo."""
    p = Papel(1.5, 1.25, res); n = 21
    for i in list(range(0, n, 2)) + list(range(1, n, 2)): g = 90 + (i - n // 2) * 10.4; p.hoja(.75, .32, .90 - .20 * abs(i - n // 2) / (n // 2), g, .155, .22 + .34 * (i % 2), 1.6, .07)
    return p
def rosal(res=256):
    p = Papel(.6, .6, res); z = np.random.default_rng(12); c = .3
    for n, r, l, t in ((32, .178, .074, .10), (28, .145, .078, .18), (24, .111, .080, .27), (18, .077, .080, .36), (12, .043, .078, .44), (5, .012, .068, .50)):
        for i in range(n): g = 360 * i / n + z.normal() * 8 + r * 100; q = radians(g); e = r * (1 + .07 * z.normal()); p.hoja(c + e * cos(q), c + e * sin(q), l * (.8 + .4 * z.random()), g + z.normal() * 24, .60, min(.60, t + z.normal() * .05))
    for x, y, r in ((.17, .37, .044), (.29, .45, .046), (.42, .39, .043), (.46, .25, .042), (.34, .14, .045), (.19, .20, .043), (.31, .31, .048), (.12, .28, .036), (.40, .31, .036), (.25, .27, .034)):
        for k, (e, t) in enumerate(((1, .86), (.72, .95), (.45, .84), (.2, .97))): p.flor(x, y, r * e, 5, 37 * k + x * 900, t, .16)
    return p
def mechon(res=256):
    """Mata de hojas largas: agapandos, lirios, zacate alto."""
    p = Papel(1.0, .72, res); z = np.random.default_rng(6)
    for i in range(27):
        x0 = .5 + z.normal() * .06; g = 90 + (i - 13) * 5.6 + z.normal() * 3; l = .50 + .14 * z.random() - abs(i - 13) * .008; q = radians(g); t = .15 + .5 * z.random(); k = sin(radians(g - 90)) * .55
        def f(X, Y, q=q, l=l, k=k): u = np.clip(Y / l, 0, 1.2); X = X - (cos(q) * u + -k * .25 * u * u) * l; W = .017 * np.sin(pi * np.clip(u, .08, 1) ** .7) ** .6; return np.where(u < 1, np.maximum(np.abs(X) - W, -Y), np.hypot(X, Y - l)) * .9, np.where(X > 0, .07, -.07)
        p.pega(x0, .01, f, t)
    for i in range(7): x = .5 + (i - 3) * .115 + z.normal() * .015; y = .56 + z.random() * .08 - abs(i - 3) * .03; [p.flor(x + .026 * cos(a), y + .026 * sin(a), .022, 5, a * 60, .84 + .02 * (k % 6)) for k, a in enumerate(np.linspace(0, 2 * pi, 8)[:-1])]
    return p
# nombre: (dibujo, columna y renglón de la distancia; el tono va a la mitad de tamaño)
FOLLAJE = {'ramita': (ramita, 3, 3), 'florida': (florida, 0, 4), 'hiedra': (hiedra, 1, 4), 'palma': (palma, 2, 4), 'abanico': (abanico, 3, 4), 'rosal': (rosal, 0, 5), 'mechon': (mechon, 1, 5)}
ALTO = 1536; _hechos = {}
def pliego(n):
    if n not in _hechos: _hechos[n] = FOLLAJE[n][0]()
    return _hechos[n]
def hoja_recortes():
    """Todo en grises: herrería, follaje y, abajo a la derecha, los tonos de las hojas a media escala."""
    im = np.full((ALTO, he.LADO), 255, np.uint8); a, datos = he.hoja_herrajes(); im[:1024] = a; k = 256 / he.LADO; g = lambda D: np.clip((.5 + D / (2 * he.ALCANCE)) * 255 + .5, 0, 255).astype(np.uint8)[::-1]
    for i, (n, (_, c, r)) in enumerate(FOLLAJE.items()):
        p = pliego(n); im[r * 256:r * 256 + 256, c * 256:c * 256 + 256] = g(p.D); t = np.clip(p.T, 0, 1).reshape(128, 2, 128, 2).mean((1, 3)); x, y = 512 + 128 * (i % 4), 1280 + 128 * (i // 4); im[y:y + 128, x:x + 128] = (t[::-1] * 255 + .5).astype(np.uint8); datos[n] = dict(w=p.w, h=p.h, x=c * 256, y=r * 256, l=256, tx=x, ty=y)
    for n, (_, i, j, q) in he.DIBUJOS.items(): datos[n].update(x=i * 256, y=j * 256, l=256 * q)
    return im, datos
if __name__ == '__main__':
    import sys, zlib, struct
    V, C, F = (np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for h in ('#33632f', '#8fbf57', '#d9418a')); W = np.array([.95, .92, .86]); im = []
    for n in FOLLAJE: p = pliego(n); t = np.clip(p.T, 0, 1)[..., None]; c = np.where(t > .76, F * (.75 + 1.4 * (t - .76)), V + (C - V) * np.clip(t / .7, 0, 1)); m = np.clip(.5 - p.D / (p.w / p.res), 0, 1)[..., None]; im.append((W + (c - W) * m)[::-1])
    for n in ('verja_z', 'verja_f', 'verja_m', 'verja_t', 'traceria'): w, h, D = he.celda(n); m = np.clip(.5 - D / (w / 256), 0, 1)[..., None]; im.append((W + (np.array([.2, .24, .26]) - W) * m)[::-1])
    im = (np.concatenate([np.concatenate(im[i:i + 6], 1) for i in (0, 6)], 0) * 255).astype(np.uint8); h, w = im.shape[:2]; ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b)); open(sys.argv[1], 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(b''.join(b'\0' + r.tobytes() for r in im), 6)) + ch(b'IEND', b''))
