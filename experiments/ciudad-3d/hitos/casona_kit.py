"""Lo que comparten las casonas de la avenida Vallarta: ventanas hondas con su madera y su vidrio, barandales, cornisas cortas, relieves de cantera, tejas, faroles y enredaderas.
Encima de kit.py: metros; en una fachada, x va a lo largo, z arriba y lo que sobresale lleva y negativa."""
import bpy
from kit import *
import materiales as mt, casona_herreria as he
CALADOS = {}   # material -> dibujo de la herrería (o celosía) que el visor recorta

def calado(nombre, dibujo, color):
    """Fierro o madera calada: una lámina con el dibujo recortado; deja pasar el sol entre sus rizos."""
    w, h, D = he.celda(dibujo); n = D.shape[0]; I = bpy.data.images.new(nombre, n, n, alpha=True); q = np.ones((n, n, 4), np.float32); q[..., 3] = np.clip(.5 - D / (w / n) * .8, 0, 1); I.alpha_mode = 'CHANNEL_PACKED'; I.pixels.foreach_set(q.ravel()); I.pack()
    r = mt.Red(nombre); t = r.n('TexImage', {'Vector': r.uv()}, image=I, interpolation='Linear', extension='REPEAT'); r.t.links.new(r.n('MixShader', {0: t.outputs[1], 1: r.n('BsdfTransparent').outputs[0], 2: r.n('BsdfDiffuse', {'Color': mt.lin(color)}).outputs[0]}).outputs[0], r.n('OutputMaterial').inputs[0]); CALADOS[nombre] = (dibujo, color)
def cristales(nombre='cristal', vidrio='#2a3840', cortina='#e9dcc0', luz='#ffb861', brillo=1.1):
    """Vidrio con cortinas recogidas; UV «m»: de lado a lado y de abajo arriba, 0-1, más dos por cada ventana."""
    r = mt.Red(nombre); q = r.n('SeparateXYZ', {0: r.uv()}); u, v = r.op('FLOORED_MODULO', q.outputs[0], 2.), q.outputs[1]; x = r.op('ABSOLUTE', r.op('SUBTRACT', r.op('MULTIPLY', u, 2.), 1.)); b = r.op('SUBTRACT', .86, r.op('MULTIPLY', .52, r.op('POWER', r.op('ABSOLUTE', r.op('SUBTRACT', v, .30)), 1.5))); tela = r.rango(r.op('SUBTRACT', x, b), -.01, .01, 0., 1.)
    p = r.rango(r.op('SINE', r.op('MULTIPLY', x, 60.)), -.2, .2, .84, 1.); c = r.mezcla(tela, r.mezcla(v, mt.lin(vidrio), tuple(1.7 * k for k in mt.lin(vidrio)[:3]) + (1.,)), r.por(mt.lin(cortina)[:3], p)); return r.fin(c, luz=r.por(mt.lin(luz)[:3], r.op('SUBTRACT', 1., r.op('MULTIPLY', tela, .45))), brillo=brillo)
def comunes(m=mt):
    """Colores parejos, como de papel: nada de grano; solo escurridos leves y la mugre de los rincones."""
    for n, a, b in (('cantera', '#cfc0a6', '#c2b196'), ('cantera_o', '#a99a82', '#9b8b73'), ('madera', '#8a4f2c', '#7a4425'), ('madera_o', '#5b3a28', '#4d3022'), ('encalado', '#f2e9d6', '#eadfc9'), ('piso_barro', '#b9674a', '#a95a40'), ('barro', '#c06a45', '#b25f3d'), ('fierro_a', '#a9bdc2', '#9fb4ba'), ('fierro_n', '#2f3335', '#2a2d2f'), ('fierro_v', '#2f5a4a', '#294f41'), ('oro', '#d9a441', '#c9943a')): m.liso(n, a, b, grano=.02, mancha=.06, sucio=.42, bump=0, veta=.07, cerca=.45)
    m.liso('lampara', '#f6e6bd', '#f6e6bd', grano=0, mancha=0, sucio=0, bump=0, veta=0, luz='#ffc978', brillo=2.2); cristales(); m.hojas('mata', '#4f7f3c', '#6d9a45', '#86ab52'); m.liso('bugambilia', '#d8417f', '#c42f74', grano=.05, bump=0); m.liso('geranio', '#d9402f', '#c8352b', grano=.05, bump=0)
    m.piedra('teja', '#c4623f', '#a94d33', '#7a3527', .34, .24, .02, .12, .1, .4, .03, 0, mota='#d98a5c', cuanta=.14); m.piedra('ladrillo_piso', '#b9654a', '#a8573f', '#8d4a37', .15, .30, .012, .08, 0, .35, .02, 0)
    for n, (f, l) in he.AZULEJOS.items(): m.pintado(n, f(), l, l, sucio=.25, mancha=.04)

class Casona(Hito):
    def __init__(s): super().__init__(); s.vidrios = 0; s.lisas = {}
    def carta_lisa(s, color): k = s.carta(); s.lisas[k] = color; return k
    @contextlib.contextmanager
    def cara(s, a, b, z=0):
        """Entra a una fachada: x desde a hacia b, y hacia adentro."""
        with s.frente(a, b, z, 0) as L: yield L

    # ---- láminas ----
    def lamina(s, pts, mat, m, color):
        """Polígono sin horno: su color es parejo y el visor le dibuja lo demás. m: UV de cada punto."""
        im = s._m(mat); P = [Vector(p) for p in pts]; n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); k = s.carta_lisa(color); ix = [s.v(p, n, (0, 0), q, k) for p, q in zip(P, m)]
        if len(P) == 4: s.f(ix, im); return
        for a, b, c in tessellate_polygon([P]): g = (P[b] - P[a]).cross(P[c] - P[a]); s.f((ix[a], ix[b], ix[c]) if g.dot(n) > 0 else (ix[a], ix[c], ix[b]), im)
    def cristal(s, c, y, mat='cristal'):
        x0, x1, z0, z1 = min(p[0] for p in c), max(p[0] for p in c), min(p[1] for p in c), max(p[1] for p in c); i = s.vidrios; s.vidrios += 1; s.lamina([(x, y, z) for x, z in c], mat, [((x - x0) / (x1 - x0) + 2 * i, (z - z0) / (z1 - z0)) for x, z in c], '#2a3840')
    def reja(s, x0, x1, z0, z1, y, mat, veces=None, alto=None, doble=.014):
        """Lámina calada de pie; el dibujo se repite entero a lo largo. doble: grueso aparente."""
        d, col = CALADOS[mat]; w, h, _ = he.celda(d); k = veces or max(1, round((x1 - x0) / w * h / (z1 - z0) * (1 if alto is None else alto)))
        for q, r in ((y, 1), (y + doble, -1)) if doble else ((y, 1),): c = [(x0, q, z0), (x1, q, z0), (x1, q, z1), (x0, q, z1)][::r]; s.lamina(c, mat, [(0, 0), (k, 0), (k, 1), (0, 1)][::r], col)
    def barandal(s, camino, z, alto, mat, fierro, poste=True, panza=0., cerrado=False, paso=None):
        """Barandal de herrería sobre una línea (afuera a la derecha): pasamanos, solera de abajo, postes con bola y láminas caladas; panza: cuánto se abomba."""
        d, col = CALADOS[mat]; w, h, _ = he.celda(d); m = len(camino); s.barrido(camino, [(-.03, alto - .035), (.03, alto - .035), (.03, alto), (-.03, alto), (-.03, alto - .035)], fierro, cerrado, z); s.barrido(camino, [(-.018, .05), (.018, .05), (.018, .08), (-.018, .08), (-.018, .05)], fierro, cerrado, z)
        for i in range(m if cerrado else m - 1):
            a, b = camino[i], camino[(i + 1) % m]; L = hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(L / w * h / alto))
            with s.cara(a, b, z):
                if panza:
                    q = [(panza * sin(pi * min(1, t * 1.15)) ** 1.5, .06 + (alto - .09) * t) for t in np.linspace(0, 1, 6)]
                    for (y0, z0), (y1, z1) in zip(q, q[1:]): s.lamina([(0, -y0, z0), (L, -y0, z0), (L, -y1, z1), (0, -y1, z1)], mat, [(0, (z0 - .06) / (alto - .09)), (k, (z0 - .06) / (alto - .09)), (k, (z1 - .06) / (alto - .09)), (0, (z1 - .06) / (alto - .09))], col)
                else: s.reja(0, L, .06, alto - .03, -.007, mat, k)
        if poste:
            p = [(*q, z) for q in camino]; s.repite(lambda: (s.caja(-.022, -.022, 0, .022, .022, alto + .03, fierro), s.bola(0, 0, alto + .03, .038, fierro, 6, 4)), p)

    # ---- canterería ----
    def corte(s, x0, x1, z, perfil, mat, v0=0., cerca=.02):
        """Moldura corta que sale de un muro y dobla en sus puntas: repisas, guardapolvos, capiteles. perfil: (saliente, z) de abajo arriba."""
        c = [(x0, cerca), (x0, -v0), (x1, -v0), (x1, cerca)]; s.barrido(c, perfil, mat, False, z, tapas=False)
        for (d, h), abajo in ((perfil[0], True), (perfil[-1], False)):
            if d > -.8 * max(v0, .001): s.tapa([(x0 - d, cerca), (x0 - d, -v0 - d), (x1 + d, -v0 - d), (x1 + d, cerca)], z + h, mat, abajo=abajo)
    def repisa(s, x0, x1, z, mat, vuelo=.16, alto=.14): s.corte(x0, x1, z - alto, [(.02, 0), (vuelo * .45, .25 * alto), (vuelo * .5, .5 * alto), (vuelo, .62 * alto), (vuelo, alto)], mat)
    def guarda(s, x0, x1, z, mat, vuelo=.24, alto=.30): s.corte(x0, x1, z, [(.02, 0), (.05, 0), (.05, .22 * alto), (.02, .26 * alto), (.02, .5 * alto), (.35 * vuelo, .6 * alto), (.4 * vuelo, .72 * alto), (vuelo, .76 * alto), (vuelo, .94 * alto), (vuelo * .8, alto)], mat)
    def placa(s, c, sale, mat, y=0., huecos=()): s.losa(c, y - sale, y, mat, atras=False, huecos=huecos)
    def cinta(s, pts, an, alto, mat, y=0.):
        """Relieve con filo que sigue una curva del muro: rizos, tallos, orillas. an y alto pueden cambiar a lo largo."""
        p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; w = np.broadcast_to(an, len(p)) / 2; h = np.broadcast_to(alto, len(p)); s.malla([[(q[0] - m[0] * e, y, q[1] - m[1] * e) for q, m, e in zip(p, n, w)], [(q[0], y - k, q[1]) for q, k in zip(p, h)], [(q[0] + m[0] * e, y, q[1] + m[1] * e) for q, m, e in zip(p, n, w)]], mat, suave=False)
    def rizo(s, x, z, l, g, mat, v=1.1, lado=1, an=.05, alto=.04, y=0., cola=0.): p = he.rizo(x, z, l, g, v, lado, cola=cola); t = np.linspace(-1, 1, len(p)); s.cinta(p[::1 if len(p) < 36 else 2], an, alto, mat, y)
    def hoja(s, x, z, l, w, g, mat, y=0., alto=.04):
        """Hoja con nervio."""
        c, q = cos(radians(g)), sin(radians(g)); e = lambda u, v, h: (x + u * c - v * q, y - h, z + u * q + v * c); t = ((0, .12, .3), (.3, 1., 1.), (.68, .8, .85), (1., 0, .25)); s.malla([[e(l * a, -w / 2 * b, 0) for a, b, _ in t], [e(l * a, 0, alto * k) for a, _, k in t], [e(l * a, w / 2 * b, 0) for a, b, _ in t]], mat, suave=False)
    def roseta(s, x, z, r, mat, y=0., n=8, alto=.045, aro=True):
        A = [2 * pi * k / (2 * n) - pi / 2 for k in range(2 * n + 1)]; f = [[(x + r * (.98 if k % 2 == 0 else .66) * cos(a), y - .004, z + r * (.98 if k % 2 == 0 else .66) * sin(a)) for k, a in enumerate(A)], [(x + .55 * r * cos(a), y - alto * (1 if k % 2 == 0 else .35), z + .55 * r * sin(a)) for k, a in enumerate(A)], [(x + .24 * r * cos(a), y - alto * .4, z + .24 * r * sin(a)) for a in A], [(x, y - alto * 1.15, z) for a in A]]; s.malla(f, mat, suave=False)
    def punta(s, x, z, w, h, mat, y=0., alto=.05):
        c = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]; [s.plano([c[i], c[(i + 1) % 4], (x, y - alto, z)], mat) for i in range(4)]
    def concha(s, x, z, r, mat, y=0., n=7, alto=.09, g=0.):
        """Venera: gajos que se abren hacia arriba."""
        A = [pi * k / (2 * n) for k in range(2 * n + 1)]; A = [a + radians(g) for a in A]; s.malla([[(x + r * (1.02 if k % 2 else .92) * cos(a), y - .01, z + r * (1.02 if k % 2 else .92) * sin(a)) for k, a in enumerate(A)], [(x + .8 * r * cos(a), y - alto * (1 if k % 2 else .55), z + .8 * r * sin(a)) for k, a in enumerate(A)], [(x + .12 * r * cos(a), y - alto * .5, z + .12 * r * sin(a)) for a in A]], mat, suave=False); s.bulto(x, y, z, r * .16, alto * .8, r * .16, mat, 6, 4)
    def guirnalda(s, x0, x1, z, cuelga, mat, y=0., an=.13, alto=.08, nudos=True):
        t = np.linspace(-1, 1, 11); p = np.c_[(x0 + x1) / 2 + (x1 - x0) / 2 * t, z - cuelga * (1 - t * t)]; g = 1 - .55 * np.abs(t); f = 1 + .25 * (np.arange(11) % 2); s.cinta(p, an * g * f, alto * g * f, mat, y)
        if nudos: [(s.roseta(x, z, an * .62, mat, y, 6, alto * .7), s.cinta([(x + e * .02, z - .04), (x + e * .05, z - .3 * abs(x1 - x0) * .5), (x + e * .01, z - .3 * abs(x1 - x0) * .8)], [.06, .07, .02], .03, mat, y)) for x, e in ((x0, -1), (x1, 1))]
    def clave(s, x, z, w, h, mat, sale=.14, y=0., hoja=True):
        """Piedra clave: cuña con una hoja de acanto."""
        s.placa([(x - w * .36, z), (x + w * .36, z), (x + w / 2, z + h), (x - w / 2, z + h)], sale, mat, y); s.corte(x - w * .56, x + w * .56, z + h, [(0, 0), (.03, .02), (.03, .07), (0, .08)], mat, v0=sale - y)
        if hoja: s.hoja(x, z + h * .92, h * .86, w * .72, -90, mat, y - sale, .05); [s.rizo(x + e * w * .17, z + h * .8, w * .34, 90 * e, mat, .8, 1, .035, .03, y - sale) for e in (-1, 1)]
    def cadena(s, x0, x1, z0, z1, mat, sale=.05, alto=.42, corto=.28, y=0., lado=1):
        """Sillares de esquina, largo y corto; lado: hacia dónde queda la esquina (1, derecha)."""
        n = max(1, round((z1 - z0) / alto)); h = (z1 - z0) / n
        for i in range(n): w = (x1 - x0) if i % 2 == 0 else (x1 - x0) - corto; a, b = (x1 - w, x1) if lado > 0 else (x0, x0 + w); s.corte(a, b, z0 + i * h, [(-.012, .006), (0, .025), (0, h - .025), (-.012, h - .006)], mat, v0=sale - y, cerca=y)
    def tablero(s, x0, z0, x1, z1, mat, y=0., hondo=.03, an=.05, fondo=None):
        """Recuadro hundido con su filo."""
        a, b = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [(x0 + an, z0 + an), (x1 - an, z0 + an), (x1 - an, z1 - an), (x0 + an, z1 - an)]
        for i in range(4): j = (i + 1) % 4; s.plano([(a[i][0], y, a[i][1]), (a[j][0], y, a[j][1]), (b[j][0], y - hondo, b[j][1]), (b[i][0], y - hondo, b[i][1])], mat)
        s.plano([(x, y - hondo, z) for x, z in b], fondo or mat)
    def salomonica(s, x, y, z0, z1, r, mat, liso=.33, n=14, vueltas=.8, orden='toscano'):
        """Columna con el tercio bajo estriado y lo demás torcido, como las de la casa Zuno."""
        H = z1 - z0; p = .34 * r
        with s.en(x, y, z0):
            s.caja(-1.4 * r, -1.4 * r, 0, 1.4 * r, 1.4 * r, .4 * r, mat); s.torno([(1.36 * r, .4 * r), (1.38 * r, .55 * r), (1.2 * r, .72 * r), (1.12 * r, .8 * r), (1.22 * r, .95 * r), (1.04 * r, 1.12 * r)], mat, n=16); a, b, c = 1.12 * r, H * liso, H - 1.15 * r
            t = [pi * k / n for k in range(2 * n + 1)]; F = lambda z, e, g: [((e if k % 2 else e - .13 * r) * cos(q + g), (e if k % 2 else e - .13 * r) * sin(q + g), z) for k, q in enumerate(t)]
            s.malla([F(a, 1.02 * r, 0), F(b - .12 * r, r, 0)], mat, cerrada=True, suave=False); s.torno([(1.0 * r, b - .12 * r), (1.1 * r, b - .08 * r), (1.1 * r, b + .08 * r), (1.0 * r, b + .12 * r)], mat, n=16); m = 9; s.malla([F(b + .12 * r + (c - b - .12 * r) * i / m, r * (1 - .12 * i / m), 2 * pi * vueltas * i / m) for i in range(m + 1)], mat, cerrada=True, suave=False)
            s.torno([(.88 * r, c), (1.02 * r, c + .06 * r), (1.02 * r, c + .16 * r), (.88 * r, c + .22 * r), (.9 * r, c + .5 * r), (1.12 * r, c + .62 * r), (1.26 * r, c + .82 * r)], mat, n=16, filo=30); q = 1.34 * r; s.caja(-q, -q, H - .33 * r, q, q, H, mat, base=mat)
    def enredada(s, x, y, z0, z1, r, mat, n=10, vueltas=2.6, hojas=16):
        """Columna con una guía tallada que le sube, de racimos y hojas, y capitel de acanto."""
        H = z1 - z0
        with s.en(x, y, z0):
            s.caja(-1.45 * r, -1.45 * r, 0, 1.45 * r, 1.45 * r, .5 * r, mat); s.torno([(1.4 * r, .5 * r), (1.4 * r, .7 * r), (1.16 * r, .9 * r), (1.02 * r, 1.05 * r), (1. * r, H * .3), (.86 * r, H - 2.3 * r), (.98 * r, H - 2.24 * r), (.98 * r, H - 2.1 * r), (.86 * r, H - 2.04 * r)], mat, n=n); a, b = 1.3 * r, H - 2.5 * r; R = lambda t: r * (1.03 - .15 * t)
            P = [(R(t) * cos(2 * pi * vueltas * t), R(t) * sin(2 * pi * vueltas * t), a + (b - a) * t) for t in np.linspace(0, 1, int(vueltas * 9) + 1)]; s.tubo(P, .16 * r, mat, 4, False)
            for k in range(hojas):
                t = (k + .5) / hojas; g = 2 * pi * vueltas * t; e = .5 if k % 2 else -.5; z = a + (b - a) * t; q = R(t) + .02 * r; w = .5 * r; pt = lambda u, v, o: ((q + o) * cos(g + u), (q + o) * sin(g + u), z + v); s.malla([[pt(e * .3, -w * .1, .02 * r), pt(e * 1., -w * .55, .05 * r), pt(e * 1.9, w * .1, 0)][::1 if e > 0 else -1], [pt(e * .3, 0, .1 * r), pt(e * 1.1, w * .1, .26 * r), pt(e * 1.9, w * .15, .02 * r)][::1 if e > 0 else -1], [pt(e * .3, w * .2, .02 * r), pt(e * 1., w * .7, .05 * r), pt(e * 1.9, w * .2, 0)][::1 if e > 0 else -1]], mat, suave=False)
            with s.en(0, 0, H - 2.04 * r): s.capitel(.92 * r, 2.04 * r, mat, 16)

    def mensula(s, x, z, w, h, sale, mat, y=0., hoja=True):
        """Ménsula en ese: dos rollos y una hoja al frente. z: su pie."""
        t = np.linspace(0, 1, 7); q = [(y - sale * (.16 + .74 * k ** 1.9 + .10 * sin(2 * pi * k) * (k < .5)), z + h * k) for k in t]; L = [(y, z), *q, (y, z + h)]
        s.malla([[(x - w / 2, a, b), (x + w / 2, a, b)] for a, b in q], mat, suave=False); s.plano([(x + w / 2, a, b) for a, b in L][::1], mat); s.plano([(x - w / 2, a, b) for a, b in L][::-1], mat); s.plano([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, q[0][0], z), (x - w / 2, q[0][0], z)][::-1], mat)
        for a, b, r in ((q[0][0] - .02 * sale, z + .10 * h, .10 * h), (q[-1][0] + .10 * h, z + h - .13 * h, .13 * h)): s.tubo([(x - w * .56, a, b), (x + w * .56, a, b)], r, mat, 8)
        if hoja: s.malla([[(x + e * w * .30 * m, a - .012 * (1 + 2 * (e == 0)), b) for e in (-1, 0, 1)] for (a, b), m in zip(q[1:6], (.35, .9, 1., .8, .3))], mat, suave=False)
    def albardilla(s, pts, y0, y1, mat, grueso=.13, vuelo=.09):
        """Remate moldurado sobre la orilla (x, z) de un muro recortado, de izquierda a derecha; y0 es la cara de enfrente."""
        P = [Vector((x, 0, z)) for x, z in pts]; n = len(P); N = []
        for i in range(n):
            t = [(P[i + 1] - P[i]).normalized() if i < n - 1 else None, (P[i] - P[i - 1]).normalized() if i else None]; o = [Vector((-q.z, 0, q.x)) for q in t if q is not None]; N.append((o[0] + o[1]) / max(.35, 1 + o[0].dot(o[1])) if len(o) == 2 else o[0])
        v, g = vuelo, grueso; f = [(0, y0), (0, y0 - v * .5), (g * .3, y0 - v * .6), (g * .42, y0 - v), (g * .85, y0 - v), (g, y0 - v * .8), (g * 1.12, (y0 + y1) / 2), (g, y1 + v * .8), (g * .85, y1 + v), (g * .42, y1 + v), (g * .3, y1 + v * .6), (0, y1 + v * .5), (0, y1)]; F = [[tuple(p + m * o + Vector((0, y, 0))) for p, m in zip(P, N)] for o, y in f]
        s.malla(F, mat, suave=False); s.plano([r[0] for r in F][::-1], mat); s.plano([r[-1] for r in F], mat)
    def pretil(s, pts, z0, y0, y1, mat, piedra='cantera', **k):
        """Muro de remate de perfil mixtilíneo con su albardilla. pts: la orilla de arriba, de izquierda a derecha."""
        s.losa([(pts[0][0], z0), (pts[-1][0], z0), *pts[::-1]], y0, y1, mat); s.albardilla(pts, y0, y1, piedra, **k)
    def remate(s, x, y, z, w, h, mat, bola=True):
        """Pedestal con pirámide escalonada y bola."""
        a = h * .30; s.caja(x - w / 2, y - w / 2, z, x + w / 2, y + w / 2, z + a, mat, tapa=False); s.barrido(rect(x - w / 2, y - w / 2, x + w / 2, y + w / 2), [(0, 0), (.16 * w, .06 * w), (.2 * w, .16 * w), (0, .22 * w)], mat, z=z + a); s.torno([(w * .56, 0), (w * .56, h * .08), (w * .44, h * .08), (w * .44, h * .16), (w * .34, h * .16), (w * .13, h * .50), (w * .2, h * .53), (w * .1, h * .56)], mat, x, y, z + a + .2 * w, n=4, suave=False, g=45)
        if bola: s.bola(x, y, z + a + .2 * w + h * .54, w * .19, mat, 8, 5)

    # ---- ventanas y puertas ----
    def madera(s, tipo, u, z, w, h, y, mat='madera', hojas=2, cols=2, filas=3, zoclo=0., f=0., marco=.075, barra=.032, abanico=5, vidrio='cristal', n=12):
        """La madera de una ventana en el fondo del vano (y): marco, hojas con sus vidrios en cuadros y, si es de arco, un abanico. zoclo: tablero de abajo (puertas)."""
        c = vano(tipo, u, z, w, h, n, f); f = f or w * .2; zs = {'rect': z + h, 'arco': z + h - w / 2, 'rebajado': z + h - f}[tipo]; H = []; a = u - w / 2 + marco; an = (w - 2 * marco) / hojas; alto = (zs - marco if tipo == 'rect' else zs - .05)
        for i in range(hojas):
            x0, x1 = a + i * an + (.045 if i else 0), a + (i + 1) * an - (.045 if i < hojas - 1 else 0); b = z + (zoclo + .10 if zoclo else marco + .02)
            for p in range(cols):
                for q in range(filas): H.append(rect(x0 + (x1 - x0) * p / cols + barra / 2, b + (alto - b) * q / filas + barra / 2, x0 + (x1 - x0) * (p + 1) / cols - barra / 2, b + (alto - b) * (q + 1) / filas - barra / 2))
            if zoclo: s.tablero(x0 + .05, z + .10, x1 - .05, z + zoclo - .02, mat, y - .065, .03, .06)
        if tipo == 'arco':
            R = w / 2 - marco; r = R * .34; H += [[(u + q * cos(t), zs + .05 + (q * sin(t)) * (R - .05) / R) for q, t in [(r, a1), (r, (a0 + a1) / 2), (r, a0), (R, a0), (R, (2 * a0 + a1) / 3), (R, (a0 + 2 * a1) / 3), (R, a1)]] for a0, a1 in [(pi * k / abanico + .035, pi * (k + 1) / abanico - .035) for k in range(abanico)]]; H = [h if h[0] is not None else h for h in H]
        if tipo == 'rebajado' and f > .25: rr = (w * w / 4 + f * f) / 2 / f; H.append([(u - w / 2 + marco * 1.6, zs + .03), (u + w / 2 - marco * 1.6, zs + .03)] + [(u + x, z + h - rr + sqrt(max(0, rr * rr - x * x)) - marco) for x in np.linspace(w / 2 - marco * 1.6, -w / 2 + marco * 1.6, 7)])
        s.losa(c, y - .065, y, mat, atras=False, huecos=H); s.cristal(c, y - .004, vidrio)
        for i in range(1, hojas): s.caja(a + i * an - .022, y - .09, z + .05, a + i * an + .022, y - .06, alto, mat, base=mat)
        if hojas > 1: s.bola(a + an + .035, y - .1, z + h * .42, .022, 'oro', 5, 4)
    def ventana(s, a, b, q, mat_muro, marco='cantera'):
        """Un vano ya abierto en el muro a-b se viste: madera, marco de cantera con su perfil, repisa, guardapolvo y clave. q: el mismo dict del vano, con madera={...}, y opciones."""
        u, z, w, h, p = q['u'], q['z'], q['w'], q['h'], q.get('prof', .28); t = q['tipo']; k = q.get('marco_', marco); an = q.get('an', .2)
        with s.cara(a, b):
            if q.get('madera') is not False: s.madera(t, u, z, w, h, p, f=q.get('f', 0), **q.get('madera', {}))
            if k:
                c = vano(t, u, z, w, h, q.get('n', 12), q.get('f', 0)); c = c[1:] + c[:1]; s.moldura([(x, 0, zz) for x, zz in c], (0, -1, 0), [(0, -.02), (0, .05), (an * .28, .05), (an * .34, .03), (an * .72, .03), (an * .8, .075), (an, .075), (an, 0)], k)
                if q.get('repisa', True) and not q.get('madera', {}).get('zoclo') if q.get('madera') is not False else q.get('repisa'): s.repisa(u - w / 2 - an * 1.15, u + w / 2 + an * 1.15, z, k)
                if q.get('guarda'): s.guarda(u - w / 2 - an * 1.05, u + w / 2 + an * 1.05, z + h + an + q.get('sube', .06), k)
                if q.get('clave'): s.clave(u, z + h - .03, an * 1.35, an + .16, k, .13)
    def muro_(s, a, b, z0, z1, mat, vanos=(), contorno=None, marco='cantera'):
        """Muro con sus ventanas vestidas."""
        s.muro(a, b, z0, z1, mat, [dict(tipo=q['tipo'], u=q['u'], z=q['z'], w=q['w'], h=q['h'], n=q.get('n', 12), f=q.get('f', 0), prof=q.get('prof', .28), jamba=q.get('jamba', marco or mat)) for q in vanos], contorno)
        for q in vanos:
            if q.get('viste', True): s.ventana(a, b, q, mat, marco)
    def farolillo(s, x, y, z, h=.5, fierro='fierro_n', brazo=0., n=6):
        """Farol de vidrio y fierro; brazo: metros hasta el muro (hacia y positiva)."""
        r = h * .3
        with s.en(x, y, z): s.torno([(r * .3, 0), (r * .72, h * .06), (r * .72, h * .1)], fierro, n=n, suave=False); s.torno([(r * .66, h * .1), (r * .95, h * .62)], 'lampara', n=n, suave=False); s.torno([(r * 1.12, h * .62), (r * 1.12, h * .67), (r * .6, h * .84), (r * .22, h * .9), (r * .22, h * .97), (0, h * 1.05)], fierro, n=n, suave=False)
        if brazo: s.tubo([(x, y + brazo, z + h * .5), (x, y + brazo * .75, z + h * 1.25), (x, y + brazo * .2, z + h * 1.32), (x, y, z + h * 1.02)], .016, fierro, 4); s.caja(x - .05, y + brazo - .03, z + h * .3, x + .05, y + brazo, z + h * .75, fierro, base=fierro)

    # ---- tejas ----
    def tejado(s, a, b, c, d, mat='teja', paso=.24, alto=.075, caballete=False):
        """Agua de teja de barro: alero de a a b y cumbrera de d a c (3D, el afuera a la derecha de a-b). Canales y cobijas de verdad; el visor dibuja las hiladas."""
        a, b, c, d = (Vector(p) for p in (a, b, c, d)); L = (b - a).length; n = max(1, round(L / paso)); nn = (b - a).cross(d - a).normalized(); im = s._m(mat); k = s.carta(); u = (b - a).normalized(); arriba = nn.cross(u); pf = [(0., 0.), (.18, .15), (.32, .8), (.5, 1.), (.68, .8), (.82, .15), (1., 0.)]; W = L / n
        # el corte de cada columna con las limatesas: de dónde a dónde sube
        dl, dr = (d - a), (c - b); hl = max(dl.dot(arriba), 1e-6); il, ir = dl.dot(u) / hl, dr.dot(u) / hl
        def cima(x): h = hl; h = min(h, x / il) if il > 1e-6 else h; h = min(h, (x - L) / ir) if ir < -1e-6 else h; return max(h, 0.)
        def pie(x): h = 0.; h = max(h, x / il) if il < -1e-6 and x < 0 else h; h = max(h, (x - L) / ir) if ir > 1e-6 and x > L else h; return h
        xs = [i * W for i in range(int(np.floor(min(0, dl.dot(u)) / W)), int(np.ceil(max(L, L + dr.dot(u)) / W)))]
        for x in xs:
            f = []
            for t, h in pf:
                X = x + t * W; z0, z1 = pie(X), cima(X); f.append(((X, z0, h), (X, max(z1, z0), h)))
            if max(q[1][1] - q[0][1] for q in f) < .02: continue
            for i in range(6):
                p = [f[i][0], f[i + 1][0], f[i + 1][1], f[i][1]]; e = [a + u * q[0] + arriba * q[1] + nn * (alto * q[2]) for q in p]; g = (e[1] - e[0]).cross(e[3] - e[0]) + (e[2] - e[1]).cross(e[3] - e[2])
                if g.length < 1e-7: continue
                g.normalize(); s._cuad(*[s.v(q, g, (r[0], r[1]), (r[0], r[1]), k) for q, r in zip(e, p)], im)
            if f[1][0][1] < .01: o = [a + u * q[0][0] + nn * (alto * q[0][2]) for q in f]; j = [s.v(q, -arriba, (r[0][0], 0), (r[0][0], .1), k) for q, r in zip(o, f)]; [s.f((j[0], j[i], j[i + 1])[::-1], im) for i in range(1, 6)]
        if caballete: s.caballete(d, c, mat)
    def caballete(s, a, b, mat='teja', r=.11):
        """Tejas de lomo sobre una cumbrera o una limatesa."""
        a, b = Vector(a), Vector(b); L = (b - a).length; n = max(1, round(L / .36)); d = (b - a) / L; w = d.cross(Vector((0, 0, 1))).normalized(); u = w.cross(d)
        for i in range(n):
            p, q = a + d * (L * i / n), a + d * (L * (i + 1) / n + .02); s.malla([[tuple(o + w * (-e * cos(t)) + u * (e * sin(t) - .03)) for t in np.linspace(0, pi, 5)] for o, e in ((p, r * 1.08), (q, r * .9))][::-1], mat, suave=False)

    # ---- plantas ----
    def maceta(s, x, y, z, r=.16, h=.26, mat='barro', planta='mata', flor='geranio', semilla=0):
        az = np.random.default_rng(semilla + int(abs(x) * 31 + abs(y) * 17 + z * 5)); s.torno([(r * .68, 0), (r * .95, h * .82), (r * 1.1, h * .84), (r * 1.1, h), (r * .85, h)], mat, x, y, z, n=8, filo=30); s.mata(x, y, z + h * 1.35, r * 1.35, r * 1.1, 9, planta, az)
        if flor: s.mata(x, y, z + h * 1.5, r * 1.5, r * 1.25, 8, flor, az, .55)
    def mata(s, x, y, z, r, h, n, mat, az, talla=1.):
        """Racimo de hojas grandes, planas, de papel."""
        for _ in range(n):
            t, p = az.random() * 2 * pi, np.arccos(1 - 1.5 * az.random()); d = Vector((sin(p) * cos(t), sin(p) * sin(t), cos(p))); o = Vector((x, y, z)) + Vector((d.x * r, d.y * r, d.z * h)) * (.75 + .3 * az.random()); e = r * .62 * talla * (.7 + .6 * az.random()); u = d.cross(Vector((az.random() - .5, az.random() - .5, 1))).normalized(); w = d.cross(u); d2 = d * e * .35; s.plano([tuple(o - u * e - d2), tuple(o - w * e * .8), tuple(o + u * e - d2), tuple(o + w * e * .8)], mat)
