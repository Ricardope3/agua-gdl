"""Lo que comparten las casonas de la avenida Vallarta: los materiales que dibuja el visor, y piezas de cantera, madera, fierro y teja.
Encima de kit.py: metros; en una fachada, x va a lo largo, z arriba y lo que sobresale lleva y negativa. Blender solo pone la luz: aquí cada material es un color, un dibujo que se repite (CAPAS) y cuánto relieve tiene; web/guadalajara-3d-casonas.js los pinta."""
import bpy
from math import tan
from kit import *
from estudio import lee
import materiales as mt, casona_herreria as he, casona_papel as pa
CAPAS = ('liso', 'veta', 'sillar', 'mampuesto', 'teja', 'cuadro', 'ladrillo', 'petatillo', 'tabla', 'persiana', 'escama', 'pasto', 'grava', 'surcos', 'seto', 'laja')   # el orden de guadalajara-3d-casonas.js
RECORTES = (*he.DIBUJOS, *pa.FOLLAJE)   # las capas de lo calado, en este orden
CLASES = ('piedra', 'azulejo', 'ventana', 'fierro', 'hoja', 'agua', 'lampara'); MATS = {}
def mat(n, c, c2=None, cj=None, capa='liso', paso=1., rel=.4, clase='piedra', **k):
    """c y c2: los dos tonos del dibujo; cj: la junta; paso: metros que mide el dibujo; rel: relieve."""
    MATS[n] = dict(c=c, c2=c2 or c, cj=cj or c2 or c, capa=capa, paso=paso if isinstance(paso, tuple) else (paso, paso), rel=rel, clase=clase, **k)
def calado(n, dibujo, c, **k): mat(n, c, clase='fierro', capa=dibujo, **k)   # fierro o madera calada: UV en repeticiones del dibujo
def follaje(n, dibujo, c, c2, cj=None): mat(n, c, c2, cj or c2, clase='hoja', capa=dibujo)
def pintado(n, dibujo): mat(n, *('#d9cfb8',) * 3, clase='azulejo', capa=dibujo, paso=(he.AZULEJOS[dibujo][1], he.AZULEJOS[dibujo][1] * (1.5 if dibujo == 'florero' else 1.)))
mat('cantera', '#cfc2ab', '#beb098', '#8f806c', 'veta', 1.6, .25); mat('cantera_o', '#ab9b84', '#978770', '#75664f', 'veta', 1.6, .25); mat('sillar', '#cfc2ab', '#beb098', '#8f806c', 'sillar', (1.6, 1.68), .8)
mat('encalado', '#f5ecdb', '#ece0c9', capa='liso', paso=3., rel=.15); mat('madera', '#8a4f2c', '#74411f', '#4a2815', 'tabla', .8, .6); mat('madera_o', '#5b3a28', '#4a2e1f', '#33200f', 'tabla', .8, .6); mat('madera_c', '#b5682f', '#9d5725', '#6d3a16', 'tabla', .8, .6)
mat('piso_barro', '#c07050', '#aa5e42', '#83493a', 'cuadro', 1.2, .5); mat('ladrillo_piso', '#bd6b4f', '#a85a41', '#8a4a38', 'petatillo', 1.2, .5); mat('barro', '#c8724c', '#b4623f', rel=.1); mat('teja', '#cf6d47', '#b0533a', '#7a3527', 'teja', (.96, 1.36), 1.)
mat('fierro_a', '#a9bdc2', rel=.1); mat('fierro_n', '#30363a', rel=.1); mat('fierro_v', '#2f5a4a', rel=.1); mat('oro', '#dba844', rel=.1); mat('cuero', '#a85c34', rel=.1); mat('lampara', '#fbeecb', clase='lampara'); mat('agua', '#7fb9bd', '#a9d3d0', clase='agua', paso=2.); mat('sombra', '#3b2a22', rel=0.)
mat('pasto', '#7aa54b', '#8fb85a', '#5c8a3b', 'pasto', 2.4, .6); mat('seto', '#5f9140', '#7fae50', '#2f5a2c', 'seto', 1.2, 1.); mat('grava', '#e0d0b1', '#cdb995', '#a8926d', 'grava', 1.5, .5); mat('laja', '#d8c8ae', '#c3b195', '#9b8a6f', 'laja', 3., .6); mat('tierra', '#7a5a3f', '#694b33', rel=.2); mat('tronco', '#8b7156', '#755d45', '#5a4633', 'veta', .7, 1.)
pintado('talavera', 'talavera'); pintado('talavera_v', 'talavera_v'); pintado('zigzag', 'zigzag'); pintado('estrella', 'estrella'); pintado('florero', 'florero')
follaje('f_ramita', 'ramita', '#3b7434', '#93c25c'); follaje('f_bugambilia', 'florida', '#3f7a36', '#86b552', '#dc2482'); follaje('f_hiedra', 'hiedra', '#336b33', '#83b455'); follaje('f_geranio', 'rosal', '#3b7434', '#86b552', '#e2503c'); follaje('f_mechon', 'mechon', '#3b7434', '#8fbd58', '#7f6fd0')

def _lin(h): return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1.,)
def _mezcla(q): a, b, c = (np.array(_lin(q[k])) for k in ('c', 'c2', 'cj')); return tuple(.42 * a + .42 * b + .16 * c)
def arma(nombres):
    """Los materiales de Blender: parejos, con su color medio. Lo calado deja pasar la luz por sus huecos."""
    for n in nombres:
        if n in bpy.data.materials: continue
        q = MATS[n]; m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); d = t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = _mezcla(q); sale = d
        if q['clase'] in ('ventana', 'agua'): d.inputs[0].default_value = (.05, .06, .07, 1)
        if q['clase'] in ('ventana', 'lampara'): e = t.nodes.new('ShaderNodeEmission'); e.name = 'de_noche'; e.inputs[0].default_value = (1, 1, 1, 1); e.inputs[1].default_value = 0; sale = t.nodes.new('ShaderNodeAddShader'); t.links.new(d.outputs[0], sale.inputs[0]); t.links.new(e.outputs[0], sale.inputs[1])
        if q['clase'] in ('fierro', 'hoja'):
            if q['capa'] not in bpy.data.images: w, D = (lambda z: (z[0], z[2]))(he.celda(q['capa'])) if q['capa'] in he.DIBUJOS else (lambda p: (p.w, p.D))(pa.pliego(q['capa'])); k = D.shape[0]; I = bpy.data.images.new(q['capa'], k, k, alpha=True); v = np.ones((k, k, 4), np.float32); v[..., 3] = np.clip(.5 - D / (w / k) * .8, 0, 1); I.alpha_mode = 'CHANNEL_PACKED'; I.pixels.foreach_set(v.ravel()); I.pack()
            u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'm'; x = t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images[q['capa']]; x.extension = 'REPEAT'; t.links.new(u.outputs[0], x.inputs[0]); r = t.nodes.new('ShaderNodeLightPath'); g = t.nodes.new('ShaderNodeMath'); g.operation = 'MAXIMUM'; t.links.new(x.outputs[1], g.inputs[0]); t.links.new(r.outputs['Is Camera Ray'], g.inputs[1]); sale = t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs[0] if '--vista' not in __import__('sys').argv else x.outputs[1], sale.inputs[0]); t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0], sale.inputs[1]); t.links.new(d.outputs[0], sale.inputs[2])
        t.links.new(sale.outputs[0], o.inputs[0])

def _en_nivel(n):
    def d(f):
        def g(s, *a, **k):
            with s.nivel(n): return f(s, *a, **k)
        g.__doc__ = f.__doc__; g.__name__ = f.__name__; return g
    return d
class Casona(Hito):
    """Además de lo de Hito, cada cara lleva su nivel (1: bulto; 2: marcos, barandales y herrería; 3: labrado) y cada punto, su suelo: 0, va con la casa; 1, sigue el terreno; 2 o más, una pieza a nivel apoyada en anclas[k]."""
    def __init__(s): super().__init__(); s.L, s.FL, s.piso, s.VA, s.anclas = 1, [], 0, [], [None, None]; s.w, s.VW, s.vent = 0, [], []; s.plantas, s.focos, s.topes, s.O = [], [], [], []
    def v(s, p, n, c, m, k): i = super().v(p, n, c, m, k); s.VA.append(s.piso); s.VW.append(s.w); s.O.append(i); return i
    def f(s, ix, mat): super().f(ix, mat); s.FL.append(s.L)
    @contextlib.contextmanager
    def nivel(s, n):
        v = s.L; s.L = max(v, n)
        try: yield s
        finally: s.L = v
    def nivel_(s, n, fn):
        with s.nivel(n): return fn()
    def placa_(s, *q, **k): return s.nivel_(2, lambda: s.placa(*q, **k))
    @contextlib.contextmanager
    def suelto(s, x=None, y=None):
        """Lo de adentro sigue el terreno; con (x, y), queda a nivel, apoyado en ese punto."""
        v = s.piso; T = s.T
        if x is None: s.piso = 1
        else:
            q = (T[4] + T[0] * x + T[1] * y, T[5] + T[2] * x + T[3] * y)
            if q not in s.anclas: s.anclas.append(q)
            s.piso = s.anclas.index(q)
        try: yield s
        finally: s.piso = v
    def repite(s, fn, donde):
        """fn() hace la pieza en el origen; se copia en cada (x, y, z[, escala]). La luz horneada es la de la pieza del medio."""
        donde = [tuple(q) + (0, 1)[len(q) - 2:] if len(q) < 4 else tuple(q) for q in donde]
        if not donde: return
        i = len(donde) // 2; donde[0], donde[i] = donde[i], donde[0]; x, y, z, e = donde[0]; v0, f0 = len(s.P), len(s.F)
        with s.en(x, y, z, 0, e): fn()
        v1, f1 = len(s.P), len(s.F); a, b, c, d, tx, ty, tz, k = s.T; o = np.array((tx + a * x + b * y, ty + c * x + d * y, tz + k * z)); P0 = np.array(s.P[v0:v1])
        for x, y, z, q in donde[1:]:
            base = len(s.P) - v0; s.P += [tuple(t) for t in (P0 - o) * (q / e) + o + np.round((np.array((tx + a * x + b * y, ty + c * x + d * y, tz + k * z)) - o) * 256) / 256]   # pasos enteros del archivo: las copias se comprimen mejor
            for L in (s.N, s.C, s.M, s.K, s.VA, s.VW, s.O): L += L[v0:v1]
            s.F += [tuple(j + base for j in t) for t in s.F[f0:f1]]; s.FM += s.FM[f0:f1]; s.FL += s.FL[f0:f1]; s.FR += [True] * (f1 - f0)
    @contextlib.contextmanager
    def cara(s, a, b, z=0):
        """Entra a una fachada: x desde a hacia b, y hacia adentro."""
        with s.frente(a, b, z, 0) as L: yield L
    def mundo(s, x, y, z=0): T = s.T; return T[4] + T[0] * x + T[1] * y, T[5] + T[2] * x + T[3] * y, T[6] + T[7] * z
    def planta(s, especie, x, y, z=0, e=1., g=None): s.plantas.append((especie, *s.mundo(x, y, z), e * s.T[7], g if g is not None else (len(s.plantas) * 137.5) % 360, s.piso))
    def foco(s, x, y, z, hacia=None, fuerza=1., ancho=80, r=.1): s.focos.append((s.mundo(x, y, z), s.mundo(*hacia) if hacia else None, fuerza, ancho, r))

    # lo chico va solo en el nivel 2: de lejos no se ve
    def torno(s, perfil, mat, *a, **k):
        with s.nivel(2 if max(q[0] for q in perfil) * s.T[7] < .45 else 1): super().torno(perfil, mat, *a, **k)
    def barrido(s, camino, perfil, mat, cerrado=True, z=0, tapas=True, filo=True):   # las tapas de kit.py miran hacia adentro
        with s.nivel(2 if max(q[1] for q in perfil) - min(q[1] for q in perfil) < .37 else 1):
            super().barrido(camino, perfil, mat, cerrado, z, False, filo)
            if cerrado or not tapas: return
            for (x, y), (i, j), r in ((camino[0], camino[:2], 1), (camino[-1], camino[-2:], -1)): l = hypot(j[0] - i[0], j[1] - i[1]); o = (j[1] - i[1]) / l, (i[0] - j[0]) / l; q = [(x + o[0] * u, y + o[1] * u, z + v) for u, v in [(0, perfil[0][1])] * (abs(perfil[0][0]) > 1e-6) + list(perfil) + [(0, perfil[-1][1])] * (abs(perfil[-1][0]) > 1e-6)]; s.plano(q[::r], mat)
    def moldura(s, *a, **k):
        with s.nivel(2): super().moldura(*a, **k)
    def tubo(s, pts, rs, *a, **k):
        with s.nivel(2 if (max(rs) if hasattr(rs, '__len__') else rs) < .14 else 1): super().tubo(pts, rs, *a, **k)
    def caja(s, x0, y0, z0, x1, y1, z1, *a, **k):
        with s.nivel(2 if sorted((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))[1] < .5 else 1): super().caja(x0, y0, z0, x1, y1, z1, *a, **k)

    # ---- láminas ----
    def lamina(s, pts, mat, m, den=.35):
        """Polígono con la UV del dibujo dada punto por punto: rejas, follaje, vidrios. den: qué tan fina es su luz."""
        im = s._m(mat); P = [Vector(p) for p in pts]; n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); u = (P[1] - P[0]).normalized(); w = n.cross(u)
        with s.fino(den): k = s.carta()
        ix = [s.v(p, n, ((p - P[0]).dot(u), (p - P[0]).dot(w)), q, k) for p, q in zip(P, m)]
        if len(P) == 4: s.f(ix, im); return
        for a, b, c in tessellate_polygon([P]): g = (P[b] - P[a]).cross(P[c] - P[a]); s.f((ix[a], ix[b], ix[c]) if g.dot(n) > 0 else (ix[a], ix[c], ix[b]), im)
    def reja(s, x0, x1, z0, z1, y, mat, veces=None):
        """Lámina calada de pie; el dibujo se repite entero a lo largo."""
        w, h, _ = he.celda(MATS[mat]['capa']); q = max(1, round((z1 - z0) / h)) if h < .5 else 1; k = veces or max(1, round((x1 - x0) / w * h * q / (z1 - z0)))
        with s.nivel(2): s.lamina([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat, [(0, 0), (k, 0), (k, q), (0, q)])
    def barandal(s, camino, z, alto, mat, fierro, poste=True, panza=0., cerrado=False):
        """Barandal de herrería sobre una línea (afuera a la derecha): pasamanos, solera, postes con bola y láminas caladas; panza: cuánto se abomba."""
        w, h, _ = he.celda(MATS[mat]['capa']); m = len(camino)
        with s.nivel(2):
            s.barrido(camino, [(.03, alto - .035), (.03, alto), (-.03, alto), (-.03, alto - .035), (.03, alto - .035)], fierro, cerrado, z, tapas=False)
            for i in range(m if cerrado else m - 1):
                a, b = camino[i], camino[(i + 1) % m]; L = hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(L / w * h / alto))
                with s.cara(a, b, z):
                    if panza:
                        q = [(panza * sin(pi * min(1, t * 1.15)) ** 1.5, .06 + (alto - .09) * t, t) for t in np.linspace(0, 1, 6)]
                        for (y0, z0, t0), (y1, z1, t1) in zip(q, q[1:]): s.lamina([(0, -y0, z0), (L, -y0, z0), (L, -y1, z1), (0, -y1, z1)], mat, [(0, t0), (k, t0), (k, t1), (0, t1)])
                    else: s.reja(0, L, .03, alto - .03, 0, mat, k)
            if poste: s.repite(lambda: (s.caja(-.02, -.02, 0, .02, .02, alto + .03, fierro, tapa=False), s.bola(0, 0, alto + .02, .036, fierro, 6, 3)), [(*q, z) for q in camino])

    # ---- canterería ----
    def corte(s, x0, x1, z, perfil, mat, v0=0., cerca=.02):
        """Moldura corta que sale de un muro y dobla en sus puntas: repisas, guardapolvos, capiteles. perfil: (saliente, z) de abajo arriba."""
        c = [(x0, cerca), (x0, -v0), (x1, -v0), (x1, cerca)]; s.barrido(c, perfil, mat, False, z, tapas=False)
        for (d, h), abajo in ((perfil[0], True), (perfil[-1], False)):
            if d > -.8 * max(v0, .001): s.tapa([(x0 - d, cerca), (x0 - d, -v0 - d), (x1 + d, -v0 - d), (x1 + d, cerca)], z + h, mat, abajo=abajo)
    @_en_nivel(2)
    def repisa(s, x0, x1, z, mat, vuelo=.16, alto=.14): s.corte(x0, x1, z - alto, [(.02, 0), (vuelo * .45, .25 * alto), (vuelo * .5, .5 * alto), (vuelo, .62 * alto), (vuelo, alto)], mat)
    @_en_nivel(2)
    def guarda(s, x0, x1, z, mat, vuelo=.24, alto=.30): s.corte(x0, x1, z, [(.02, 0), (.05, 0), (.05, .22 * alto), (.02, .26 * alto), (.02, .5 * alto), (.35 * vuelo, .6 * alto), (.4 * vuelo, .72 * alto), (vuelo, .76 * alto), (vuelo, .94 * alto), (vuelo * .8, alto)], mat)
    def placa(s, c, sale, mat, y=0., huecos=()): s.losa(c, y - sale, y, mat, atras=False, huecos=huecos)
    @_en_nivel(3)
    def cinta(s, pts, an, alto, mat, y=0.):
        """Relieve con filo que sigue una curva del muro: rizos, tallos, orillas. an y alto pueden cambiar a lo largo."""
        p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; w = np.broadcast_to(an, len(p)) / 2; h = np.broadcast_to(alto, len(p)); s.malla([[(q[0] - m[0] * e, y, q[1] - m[1] * e) for q, m, e in zip(p, n, w)], [(q[0], y - k, q[1]) for q, k in zip(p, h)], [(q[0] + m[0] * e, y, q[1] + m[1] * e) for q, m, e in zip(p, n, w)]], mat, suave=False)
    @_en_nivel(3)
    def rizo(s, x, z, l, g, mat, v=1.1, lado=1, an=.05, alto=.04, y=0., cola=0.): p = he.rizo(x, z, l, g, v, lado, cola=cola); t = np.linspace(-1, 1, len(p)); s.cinta(p[::1 if len(p) < 36 else 2], an, alto, mat, y)
    @_en_nivel(3)
    def hoja(s, x, z, l, w, g, mat, y=0., alto=.04):
        """Hoja con nervio."""
        c, q = cos(radians(g)), sin(radians(g)); e = lambda u, v, h: (x + u * c - v * q, y - h, z + u * q + v * c); t = ((0, .12, .3), (.3, 1., 1.), (.68, .8, .85), (1., 0, .25)); s.malla([[e(l * a, -w / 2 * b, 0) for a, b, _ in t], [e(l * a, 0, alto * k) for a, _, k in t], [e(l * a, w / 2 * b, 0) for a, b, _ in t]], mat, suave=False)
    @_en_nivel(3)
    def roseta(s, x, z, r, mat, y=0., n=8, alto=.045, aro=True):
        A = [2 * pi * k / (2 * n) - pi / 2 for k in range(2 * n + 1)]; f = [[(x + r * (.98 if k % 2 == 0 else .66) * cos(a), y - .004, z + r * (.98 if k % 2 == 0 else .66) * sin(a)) for k, a in enumerate(A)], [(x + .55 * r * cos(a), y - alto * (1 if k % 2 == 0 else .35), z + .55 * r * sin(a)) for k, a in enumerate(A)], [(x + .24 * r * cos(a), y - alto * .4, z + .24 * r * sin(a)) for a in A], [(x, y - alto * 1.15, z) for a in A]]; s.malla(f, mat, suave=False)
    @_en_nivel(3)
    def punta(s, x, z, w, h, mat, y=0., alto=.05):
        c = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]; [s.plano([c[i], c[(i + 1) % 4], (x, y - alto, z)], mat) for i in range(4)]
    @_en_nivel(3)
    def concha(s, x, z, r, mat, y=0., n=7, alto=.09, g=0.):
        """Venera: gajos que se abren hacia arriba."""
        A = [pi * k / (2 * n) for k in range(2 * n + 1)]; A = [a + radians(g) for a in A]; s.malla([[(x + r * (1.02 if k % 2 else .92) * cos(a), y - .01, z + r * (1.02 if k % 2 else .92) * sin(a)) for k, a in enumerate(A)], [(x + .8 * r * cos(a), y - alto * (1 if k % 2 else .55), z + .8 * r * sin(a)) for k, a in enumerate(A)], [(x + .12 * r * cos(a), y - alto * .5, z + .12 * r * sin(a)) for a in A]], mat, suave=False); s.bulto(x, y, z, r * .16, alto * .8, r * .16, mat, 6, 4)
    @_en_nivel(3)
    def guirnalda(s, x0, x1, z, cuelga, mat, y=0., an=.13, alto=.08, nudos=True):
        t = np.linspace(-1, 1, 11); p = np.c_[(x0 + x1) / 2 + (x1 - x0) / 2 * t, z - cuelga * (1 - t * t)]; g = 1 - .55 * np.abs(t); f = 1 + .25 * (np.arange(11) % 2); s.cinta(p, an * g * f, alto * g * f, mat, y)
        if nudos: [(s.roseta(x, z, an * .62, mat, y, 6, alto * .7), s.cinta([(x + e * .02, z - .04), (x + e * .05, z - .3 * abs(x1 - x0) * .5), (x + e * .01, z - .3 * abs(x1 - x0) * .8)], [.06, .07, .02], .03, mat, y)) for x, e in ((x0, -1), (x1, 1))]
    @_en_nivel(2)
    def clave(s, x, z, w, h, mat, sale=.14, y=0., hoja=True):
        """Piedra clave: cuña con una hoja de acanto."""
        s.placa([(x - w * .36, z), (x + w * .36, z), (x + w / 2, z + h), (x - w / 2, z + h)], sale, mat, y); s.corte(x - w * .56, x + w * .56, z + h, [(0, 0), (.03, .02), (.03, .07), (0, .08)], mat, v0=sale - y)
        if hoja: s.hoja(x, z + h * .92, h * .86, w * .72, -90, mat, y - sale, .05); [s.rizo(x + e * w * .17, z + h * .8, w * .34, 90 * e, mat, .8, 1, .035, .03, y - sale) for e in (-1, 1)]
    @_en_nivel(2)
    def cadena(s, x0, x1, z0, z1, mat, sale=.05, alto=.42, corto=.28, y=0., lado=1):
        """Sillares de esquina, largo y corto; lado: hacia dónde queda la esquina (1, derecha)."""
        n = max(1, round((z1 - z0) / alto)); h = (z1 - z0) / n
        for i in range(n): w = (x1 - x0) if i % 2 == 0 else (x1 - x0) - corto; a, b = (x1 - w, x1) if lado > 0 else (x0, x0 + w); s.corte(a, b, z0 + i * h, [(0, .012), (0, h - .012)], mat, v0=sale - y, cerca=y)
    @_en_nivel(2)
    def tablero(s, x0, z0, x1, z1, mat, y=0., hondo=.03, an=.05, fondo=None):
        """Recuadro hundido con su filo."""
        a, b = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [(x0 + an, z0 + an), (x1 - an, z0 + an), (x1 - an, z1 - an), (x0 + an, z1 - an)]
        for i in range(4): j = (i + 1) % 4; s.plano([(a[i][0], y, a[i][1]), (a[j][0], y, a[j][1]), (b[j][0], y - hondo, b[j][1]), (b[i][0], y - hondo, b[i][1])], mat)
        s.plano([(x, y - hondo, z) for x, z in b], fondo or mat)
    def salomonica(s, x, y, z0, z1, r, mat, liso=.33, n=14, vueltas=.8, m=9):
        """Columna con el tercio bajo estriado y lo demás torcido, como las de la casa Zuno."""
        H = z1 - z0; k = max(8, n)
        with s.en(x, y, z0):
            s.caja(-1.4 * r, -1.4 * r, 0, 1.4 * r, 1.4 * r, .4 * r, mat); s.torno([(1.36 * r, .4 * r), (1.38 * r, .55 * r), (1.2 * r, .72 * r), (1.12 * r, .8 * r), (1.22 * r, .95 * r), (1.04 * r, 1.12 * r)][::1 if n > 9 else 2] + ([] if n > 9 else [(1.04 * r, 1.12 * r)]), mat, n=k); a, b, c = 1.12 * r, H * liso, H - 1.15 * r
            t = [pi * k / n for k in range(2 * n + 1)]; F = lambda z, e, g: [((e if k % 2 else e - .13 * r) * cos(q + g), (e if k % 2 else e - .13 * r) * sin(q + g), z) for k, q in enumerate(t)]
            s.malla([F(a, 1.02 * r, 0), F(b - .12 * r, r, 0)], mat, cerrada=True, suave=False); s.torno([(1.0 * r, b - .12 * r), (1.1 * r, b - .08 * r), (1.1 * r, b + .08 * r), (1.0 * r, b + .12 * r)], mat, n=k); s.malla([F(b + .12 * r + (c - b - .12 * r) * i / m, r * (1 - .12 * i / m), 2 * pi * vueltas * i / m) for i in range(m + 1)], mat, cerrada=True, suave=False)
            s.torno([(.88 * r, c), (1.02 * r, c + .06 * r), (1.02 * r, c + .16 * r), (.88 * r, c + .22 * r), (.9 * r, c + .5 * r), (1.12 * r, c + .62 * r), (1.26 * r, c + .82 * r)][::1 if n > 9 else 2], mat, n=k, filo=30); q = 1.34 * r; s.caja(-q, -q, H - .33 * r, q, q, H, mat, base=mat)
    def enredada(s, x, y, z0, z1, r, mat, n=10, vueltas=2.6, hojas=16):
        """Columna con una guía tallada que le sube, de racimos y hojas, y capitel de acanto."""
        H = z1 - z0
        with s.en(x, y, z0):
            s.caja(-1.45 * r, -1.45 * r, 0, 1.45 * r, 1.45 * r, .5 * r, mat); s.torno([(1.4 * r, .5 * r), (1.4 * r, .7 * r), (1.16 * r, .9 * r), (1.02 * r, 1.05 * r), (1. * r, H * .3), (.86 * r, H - 2.3 * r), (.98 * r, H - 2.24 * r), (.98 * r, H - 2.1 * r), (.86 * r, H - 2.04 * r)], mat, n=n); a, b = 1.3 * r, H - 2.5 * r; R = lambda t: r * (1.03 - .15 * t)
            P = [(R(t) * cos(2 * pi * vueltas * t), R(t) * sin(2 * pi * vueltas * t), a + (b - a) * t) for t in np.linspace(0, 1, int(vueltas * 9) + 1)]; s.tubo(P, .16 * r, mat, 4, False)
            for k in range(hojas):
                t = (k + .5) / hojas; g = 2 * pi * vueltas * t; e = .5 if k % 2 else -.5; z = a + (b - a) * t; q = R(t) + .02 * r; w = .5 * r; pt = lambda u, v, o: ((q + o) * cos(g + u), (q + o) * sin(g + u), z + v); s.malla([[pt(e * .3, -w * .1, .02 * r), pt(e * 1., -w * .55, .05 * r), pt(e * 1.9, w * .1, 0)][::1 if e > 0 else -1], [pt(e * .3, 0, .1 * r), pt(e * 1.1, w * .1, .26 * r), pt(e * 1.9, w * .15, .02 * r)][::1 if e > 0 else -1], [pt(e * .3, w * .2, .02 * r), pt(e * 1., w * .7, .05 * r), pt(e * 1.9, w * .2, 0)][::1 if e > 0 else -1]], mat, suave=False)
            with s.en(0, 0, H - 2.04 * r): s.capitel(.92 * r, 2.04 * r, mat, 16)

    @_en_nivel(2)
    def mensula(s, x, z, w, h, sale, mat, y=0., hoja=True):
        """Ménsula en ese: dos rollos y una hoja al frente. z: su pie."""
        t = np.linspace(0, 1, 7); q = [(y - sale * (.16 + .74 * k ** 1.9 + .10 * sin(2 * pi * k) * (k < .5)), z + h * k) for k in t]; L = [(y, z), *q, (y, z + h)]
        s.malla([[(x - w / 2, a, b), (x + w / 2, a, b)] for a, b in q], mat, suave=False); s.plano([(x + w / 2, a, b) for a, b in L][::-1], mat); s.plano([(x - w / 2, a, b) for a, b in L], mat); s.plano([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, q[0][0], z), (x - w / 2, q[0][0], z)], mat)
        for a, b, r in ((q[0][0] - .02 * sale, z + .10 * h, .10 * h), (q[-1][0] + .10 * h, z + h - .13 * h, .13 * h)): s.tubo([(x - w * .56, a, b), (x + w * .56, a, b)], r, mat, 8)
        if hoja: s.malla([[(x + e * w * .30 * m, a - .012 * (1 + 2 * (e == 0)), b) for e in (-1, 0, 1)] for (a, b), m in zip(q[1:6], (.35, .9, 1., .8, .3))], mat, suave=False)
    def albardilla(s, pts, y0, y1, mat, grueso=.13, vuelo=.09):
        """Remate moldurado sobre la orilla (x, z) de un muro recortado, de izquierda a derecha; y0 es la cara de enfrente."""
        P = [Vector((x, 0, z)) for x, z in pts]; n = len(P); N = []
        for i in range(n):
            t = [(P[i + 1] - P[i]).normalized() if i < n - 1 else None, (P[i] - P[i - 1]).normalized() if i else None]; o = [Vector((-q.z, 0, q.x)) for q in t if q is not None]; N.append((o[0] + o[1]) / max(.35, 1 + o[0].dot(o[1])) if len(o) == 2 else o[0])
        v, g = vuelo, grueso; f = [(0, y0), (0, y0 - v * .5), (g * .3, y0 - v * .6), (g * .42, y0 - v), (g * .85, y0 - v), (g, y0 - v * .8), (g * 1.12, (y0 + y1) / 2), (g, y1 + v * .8), (g * .85, y1 + v), (g * .42, y1 + v), (g * .3, y1 + v * .6), (0, y1 + v * .5), (0, y1)]; F = [[tuple(p + m * o + Vector((0, y, 0))) for p, m in zip(P, N)] for o, y in f]
        s.malla(F, mat, suave=False); s.plano([r[0] for r in F], mat); s.plano([r[-1] for r in F][::-1], mat)
    def pretil(s, pts, z0, y0, y1, mat, piedra='cantera', **k):
        """Muro de remate de perfil mixtilíneo con su albardilla. pts: la orilla de arriba, de izquierda a derecha."""
        s.losa([(pts[0][0], z0), (pts[-1][0], z0), *pts[::-1]], y0, y1, mat); s.albardilla(pts, y0, y1, piedra, **k)
    def remate(s, x, y, z, w, h, mat, bola=True):
        """Pedestal con pirámide escalonada y bola."""
        a = h * .30; s.caja(x - w / 2, y - w / 2, z, x + w / 2, y + w / 2, z + a, mat, tapa=False); s.barrido(rect(x - w / 2, y - w / 2, x + w / 2, y + w / 2), [(0, 0), (.16 * w, .06 * w), (.2 * w, .16 * w), (0, .22 * w)], mat, z=z + a); s.torno([(w * .56, 0), (w * .56, h * .08), (w * .44, h * .08), (w * .44, h * .16), (w * .34, h * .16), (w * .13, h * .50), (w * .2, h * .53), (w * .1, h * .56)], mat, x, y, z + a + .2 * w, n=4, suave=False, g=45)
        if bola: s.bola(x, y, z + a + .2 * w + h * .54, w * .19, mat, 8, 5)

    # ---- ventanas ----
    def cristal(s, tipo, u, z, w, h, y, f=0., n=12, mat='ventana', hojas=2, cols=2, filas=3, zoclo=0., cortina=None, luz=None, marco=.075):
        """La ventana entera en una lámina al fondo del vano: madera, vidrios, cortinas y el cuarto de atrás los dibuja el visor con estos números. mat: el color de su madera. cortina: 0 nada, 1 recogida, 2 corrida, 3 visillo. luz: si alguien está en casa."""
        s.vent.append(None); i = len(s.vent); az = np.random.default_rng(int(abs(s.T[4] * 7 + s.T[5] * 13 + u * 31 + z * 17) * 10)); r = e = 0.; zs = zc = z + h
        if tipo == 'arco': r = w / 2; zs = zc = z + h - r
        if tipo == 'rebajado': f = f or w * .2; r = (w * w / 4 + f * f) / 2 / f; zc = z + h - r; zs = z + h - f
        if tipo == 'ojival': r = w * (f or 1.); e = r - w / 2; zs = zc = z + h - sqrt(r * r - e * e)
        s.vent[-1] = [w / 2, h, zs - z, zc - z, r, e, hojas, cols, filas, zoclo, marco, az.integers(0, 4) if cortina is None else cortina, float(az.random() < .62) if luz is None else float(luz), round(float(az.random()), 3)]
        c = vano(tipo, u, z, w, h, n, f); v = s.w; s.w = i; s.lamina([(x, y, q) for x, q in c], mat if s.vent[-1][12] else mat + '_', [(x - u, q - z) for x, q in c], .5); s.w = v
    def ventana(s, a, b, q, marco='cantera'):
        """Un vano ya abierto en el muro a-b se viste: ventana, marco de cantera con su perfil, repisa, guardapolvo y clave. q: el dict del vano, con sus opciones; llana: con un marco sencillo, para los fondos."""
        u, z, w, h, p, t, an, f = q['u'], q['z'], q['w'], q['h'], q.get('prof', .28), q['tipo'], q.get('an', .2), q.get('f', 0); k = q.get('marco_', marco)
        with s.cara(a, b):
            if q.get('hoja', {}) is not None: s.cristal(t, u, z, w, h, p, f, q.get('n', 12), **q.get('hoja', {}))
            if k:
                c = vano(t, u, z, w, h, q.get('n', 12), f); c = c[1:] + c[:1]
                with s.nivel(2): s.moldura([(x, 0, zz) for x, zz in c], (0, -1, 0), q.get('perfil') or ([(0, -.02), (0, .05), (an, .05), (an, 0)] if q.get('llana') else [(0, -.02), (0, .05), (an * .3, .05), (an * .36, .025), (an * .7, .025), (an * .8, .075), (an, .075), (an, 0)]), k)
                if q.get('repisa', not q.get('hoja', {}).get('zoclo')): s.repisa(u - w / 2 - an * 1.15, u + w / 2 + an * 1.15, z, k)
                if q.get('guarda'): s.guarda(u - w / 2 - an * 1.05, u + w / 2 + an * 1.05, z + h + an + q.get('sube', .06), k)
                if q.get('clave'): s.clave(u, z + h - .03, an * 1.35, an + .16, k, .13)
    def muro_(s, a, b, z0, z1, mat, vanos=(), contorno=None, marco='cantera'):
        """Muro con sus ventanas vestidas."""
        s.muro(a, b, z0, z1, mat, [dict(tipo=q['tipo'], u=q['u'], z=q['z'], w=q['w'], h=q['h'], n=q.get('n', 12), f=q.get('f', 0), prof=q.get('prof', .28), jamba=q.get('jamba', marco or mat)) for q in vanos], contorno)
        for q in vanos: s.ventana(a, b, q, marco)
    def farolillo(s, x, y, z, h=.5, fierro='fierro_n', brazo=0., n=6, fuerza=1.):
        """Farol de vidrio y fierro; brazo: metros hasta el muro (hacia y positiva)."""
        r = h * .3; s.foco(x, y - .02, z + h * .4, None, fuerza * .5)
        with s.nivel(2):
            with s.en(x, y, z): s.torno([(r * .3, 0), (r * .72, h * .06), (r * .72, h * .1)], fierro, n=n, suave=False); s.torno([(r * .66, h * .1), (r * .95, h * .62)], 'lampara', n=n, suave=False); s.torno([(r * 1.12, h * .62), (r * 1.12, h * .67), (r * .6, h * .84), (r * .22, h * .9), (r * .22, h * .97), (0, h * 1.05)], fierro, n=n, suave=False)
            if brazo: s.tubo([(x, y + brazo, z + h * .5), (x, y + brazo * .75, z + h * 1.25), (x, y + brazo * .2, z + h * 1.32), (x, y, z + h * 1.02)], .016, fierro, 4, False)

    # ---- tejas ----
    def agua(s, planta, e, pend, mat='teja', orla=3, paso=.24, alto=.075, liso=False):
        """Un agua de tejado: su planta (x, y) contra el reloj, con el alero en los dos primeros puntos; e: altura del alero; pend: lo que sube por metro. El visor dibuja las hiladas; de bulto solo va la orilla, en el nivel orla (0: ninguna)."""
        A, B = Vector(planta[0]), Vector(planta[1]); u = (B - A).normalized(); q = Vector((-u.y, u.x)); k = sqrt(1 + pend * pend); alza = lambda p: (p[0], p[1], e + pend * (Vector(p) - A).dot(q)); s.lamina([alza(p) for p in planta], mat, [((Vector(p) - A).dot(u), (Vector(p) - A).dot(q) * k) for p in planta], .8)
        if orla:
            u3 = Vector((u.x, u.y, 0)); w = Vector((q.x, q.y, pend)) / k; n = u3.cross(w); O = Vector((A.x, A.y, e)); L = (B - A).length
            with s.nivel(orla), s.fino(.6):
                im = s._m(mat); c = s.carta()
                for i in range(int(L / paso)):
                    F = [[O + u3 * (paso * (i + .5 - .46 * cos(t))) + n * (alto * sin(t) + .004) + w * y for t in np.linspace(0, pi, 4)] for y in (-.05, .34)]
                    for j in range(3): z = [F[0][j], F[0][j + 1], F[1][j + 1], F[1][j]]; g = (z[1] - z[0]).cross(z[3] - z[0]).normalized(); s.f([s.v(p, g, ((p - O).dot(u3), (p - O).dot(w)), ((p - O).dot(u3), (p - O).dot(w)), c) for p in z], im)
                    s.f([s.v(p, -w, ((p - O).dot(u3), 0), (.12, .06), c) for p in F[0][::-1]], im)
        return alza
    def cuatro_aguas(s, x0, y0, x1, y1, e, pend, vuelo=.42, mat='teja', orla=(3, 3, 3, 3), sofito='madera', alero='barro'):
        """Techo de cuatro aguas sobre un rectángulo, con su alero; orla: sur, este, norte y poniente."""
        a, b, c, d = x0 - vuelo, y0 - vuelo, x1 + vuelo, y1 + vuelo; m = min(c - a, d - b) / 2; p, q = ((a + m, (b + d) / 2), (c - m, (b + d) / 2)) if c - a > d - b else (((a + c) / 2, b + m), ((a + c) / 2, d - m)); ancho = c - a > d - b; f = [((a, b), (c, b), q if ancho else p, p), ((c, b), (c, d), q, q if ancho else p), ((c, d), (a, d), p if ancho else q, q), ((a, d), (a, b), p, p if ancho else q)]
        for i, t in enumerate(f): t = [v for k, v in enumerate(t) if v not in t[:k]]; z = s.agua(t, e, pend, mat, orla[i]); s.caballete((*t[0], e), z(t[-1]))
        if p != q: s.caballete((*p, e + pend * m), (*q, e + pend * m))
        if sofito: s.tapa([(a, b), (c, b), (c, d), (a, d)], e - .02, sofito, [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], abajo=True); s.barrido([(a, b), (c, b), (c, d), (a, d)], [(0, -.09), (.012, 0)], alero, True, e, tapas=False)
        return e + pend * m
    def caballete(s, a, b, mat='teja', r=.13):
        """Tejas de lomo sobre una cumbrera o una limatesa."""
        a, b = Vector(a), Vector(b); L = (b - a).length; n = max(1, round(L / .45)); d = (b - a) / L; w = d.cross(Vector((0, 0, 1))).normalized(); u = w.cross(d)
        with s.nivel(2), s.fino(.6):
            for i in range(n): p, q = a + d * (L * i / n), a + d * (L * (i + 1) / n + .02); s.malla([[tuple(o + w * (-e * cos(t)) + u * (e * sin(t) - .05)) for t in np.linspace(0, pi, 4)] for o, e in ((p, r * 1.1), (q, r * .9))], mat, suave=False, m=lambda f, j, _, k=i: (.12 + .24 * (k % 3) + .012 * (j - 1.5), .34 * (k * 7 % 4) + .05 + .20 * f))

    # ---- plantas de maceta y de muro ----
    def maceta(s, x, y, z, r=.16, h=.26, mat='barro', flor='f_geranio', e=1.):
        with s.nivel(2): s.torno([(r * .68, 0), (r * .95, h * .82), (r * 1.1, h * .84), (r * 1.1, h), (r * .85, h * .97), (0, h * .97)], mat, x, y, z, n=8, filo=30); s.mata(x, y, z + h * .8, r * 3.4 * e, flor)
    def mata(s, x, y, z, w, mat='f_geranio', n=3, alto=None):
        """Planta de láminas cruzadas, de ancho w."""
        k = alto or w; g0 = (x * 57 + y * 91) % 60
        with s.nivel(2):
            for i in range(n): a = radians(g0 + 180 * i / n); c, q = cos(a) * w / 2, sin(a) * w / 2; s.lamina([(x - c, y - q, z), (x + c, y + q, z), (x + c, y + q, z + k), (x - c, y - q, z + k)], mat, [(0, 0), (1, 0), (1, 1), (0, 1)], .3)
            if n > 2: s.lamina([(x - w * .42, y - w * .42, z + k * .55), (x + w * .42, y - w * .42, z + k * .55), (x + w * .42, y + w * .42, z + k * .55), (x - w * .42, y + w * .42, z + k * .55)], mat, [(0, 0), (1, 0), (1, 1), (0, 1)], .3)
    def enredadera(s, pts, mat='f_bugambilia', e=.8, y=0., semilla=1, nivel=2, capas=1.):
        """Bugambilia o hiedra que sube por una fachada, sobre los puntos (x, z, radio). La bugambilia lleva sus hojas pegadas al muro y, encima, racimos chicos que se abomban y cuelgan en la orilla."""
        az = np.random.default_rng(semilla)
        if MATS[mat]['capa'] == 'florida':
            def naipe(a, b, f, k, m, sx, sz): g = az.random() * 2 * pi; d = [(k * 1.41 * cos(g + i * pi / 2), k * 1.41 * sin(g + i * pi / 2)) for i in range(4)]; s.lamina([(a + i, y - max(.02, f + i * sx + j * sz), b + j) for i, j in d], m, [(0, 0), (1, 0), (1, 1), (0, 1)], .3)
            with s.nivel(nivel):
                for x, z, r in pts:
                    for _ in range(round(capas * 3. * (r / e) ** 2 + 1)): t, q = az.random() * 2 * pi, r * 1.12 * az.random() ** .5; naipe(x + q * cos(t), z + q * sin(t), .05 + .07 * az.random(), e * (.36 + .2 * az.random()), 'f_ramita', *az.normal(size=2) * .10)
                    for i in range(round(capas * 7 * (r / .5) ** 2)): t, q = i * 2.4 + az.normal() * .2, r * ((i + .5) / round(capas * 7 * (r / .5) ** 2)) ** .5; b = 1 - (q / r) ** 2; naipe(x + q * cos(t), z + q * sin(t) - .10 * (1 - b), .10 + b * (.12 + .22 * az.random()) + .05 * az.random(), .5 * (.32 + .22 * az.random()), mat, -cos(t) * .5 * (q / r) + az.normal() * .22, -sin(t) * .5 * (q / r) + az.normal() * .22)
            return
        with s.nivel(nivel):
            for x, z, r in pts:
                for _ in range(max(2, round(capas * 5.5 * (r / e) ** 2 + 1))): t, q = az.random() * 2 * pi, r * az.random() ** .6; a, b, g, k = x + q * cos(t), z + q * sin(t) * .9, az.random() * 2 * pi, e * (.38 + .3 * az.random()); f = .05 + .22 * az.random() * (1.2 - q / r); c = [(a + k * 1.41 * cos(g + pi / 4 + i * pi / 2), y - f - .16 * k * sin(g * 3 + i * 1.7), b + k * 1.41 * sin(g + pi / 4 + i * pi / 2)) for i in range(4)]; s.lamina(c, mat, [(0, 0), (1, 0), (1, 1), (0, 1)], .3)
def pon_madera(n, c, **k):   # el color de la madera de una ventana, con luz adentro y sin ella
    mat(n, c, k.get('c2', '#e9dcc0'), k.get('cj', '#22343d'), clase='ventana', enciende=True); mat(n + '_', c, k.get('c2', '#e9dcc0'), k.get('cj', '#22343d'), clase='ventana')
pon_madera('ventana', '#8a4f2c')
