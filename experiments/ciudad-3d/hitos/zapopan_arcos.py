"""Los Arcos de Zapopan, con su fuente de ocho lados y la balaustrada que la abraza. x a la derecha de quien los ve desde el andador (sur), y hacia la fuente (oriente), z desde el piso del centro; el módulo se gira GIRO.
Medidas de dos fotos de Commons, una por cara, con sus cámaras resueltas contra la planta de OpenStreetMap; las tazas de la fuente salen de la misma cámara. Las dos caras son iguales menos los relieves: se hace una y se le da media vuelta."""
from math import acos, atan2, ceil, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path
import numpy as np
import escultura as es
import zapopan_figuras as figuras
import zapopan_talla as talla
from kit import arco, circulo, rect
CENTRO, GIRO = (-4131.4, 5534.6), -120.8
def _r(p): a = radians(GIRO); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
def _v(ojo, mira, f, giro=0, tam=(1920, 1280)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=0)
VISTAS = {'oeste': _v((.8, -35.6, 1.6), (-1.2, 22.9, 14.5), 40.6, 1., (1280, 1009)), 'este': _v((7.5, 21.8, 1.6), (-7.7, -33., 20.9), 65.7, -1., (1280, 960)), 'frente': _v((-1.2, 33, 1.7), (0, 0, 8.6), 46, 0, (1280, 960)), 'copete': _v((4.4, 15, 1.7), (.2, 0, 16.2), 30, 0, (1200, 900)), 'medio': _v((0, 14, 1.7), (0, 0, 10.9), 32, 0, (1200, 800)), 'pilon': _v((6.9, 12.5, 1.7), (6.6, 0, 6.6), 58, 0, (900, 1200)), 'ala': _v((9.6, 9.5, 1.7), (9.9, 0, 3.9), 58, 0, (1200, 1000)), 'fuente': _v((6.5, 35, 2.1), (-1.2, 19.1, 1.2), 46, 0, (1400, 900)), 'taza': _v((2.6, 26.4, 1.7), (-1.2, 19.1, 1.5), 34, 0, (1200, 900)), 'aire': _v((20, 40, 26), (-1, 8, 5), 42, 0, (1500, 1000)), 'calle': _v((-1.5, -16, 1.6), (0, 0, 8.4), 62, 0, (1200, 1200))}
CA, DO = (1., .72, .42), (1., .86, .6)
_L = [((q * 6.7, s * 4.6, .3), (q * 6.7, 0, 8.4), CA, 1500, 80) for q in (-1, 1) for s in (-1, 1)] + [((0, s * 9.5, .2), (0, 0, 9.6), DO, 2300, 74) for s in (-1, 1)] + [((q * 9.8, s * 3.2, .3), (q * 9.8, 0, 3.4), CA, 420, 96) for q in (-1, 1) for s in (-1, 1)] + [((q * 3.4, s * 1.5, 13.5), (q * 1.2, 0, 17.4), DO, 210, 110) for q in (-1, 1) for s in (-1, 1)] + [((q * 2.6, 0, .4), (q * 2.6, 0, 9.), DO, 480, 90) for q in (-1, 1)]
LUCES = [(_r(a), _r(b), *c) for a, b, *c in _L]
RELLENO = [(_r((.25, -1., -.55)), 1.1, (.93, .95, 1.))]
XA, ZA, RA, RB, FA = 2.6, 7.8, 2.1, 2.82, (-1.2, 19.1)   # eje, arranque y radios de los arcos; el centro de la fuente

# ---- dibujos ----
def escamas(n=48):   # la piña: escamas redondas encimadas; dos hiladas de una escama de ancho
    X, Y = np.meshgrid((np.arange(n) + .5) / n, (np.arange(2 * n) + .5) / n); A = np.zeros(X.shape)
    for z, x in [(z, x) for z in (3, 2, 1, 0, -1) for x in (-.5, 0, .5, 1, 1.5)]:   # de arriba abajo no: la de arriba tapa a la de abajo
        if (z % 2 == 0) == (x in (-.5, .5, 1.5)): d = np.hypot((X - x) * 1.05, (Y - z - .55) * .8); A = np.where(d < .56, .35 + .65 * np.clip((.55 + z - Y + .5) / 1.1, 0, 1) - .35 * np.clip((d - .47) / .09, 0, 1), A)
    c = (.62 + .38 * A)[..., None] * np.array([.74, .62, .52]); return c.astype(np.float32), A.astype(np.float32)
def trigo(k=150):   # una espiga labrada del brocal: tallo curvo, granos a los dos lados
    w, a = 8.08 * sin(pi / 8) / 6, .76; X, Z = np.meshgrid((np.arange(int(w * k)) + .5) / k - w / 2, (np.arange(int(a * k)) + .5) / k); A = np.zeros(X.shape); eje = lambda z: .10 * np.sin((z - .06) * 2.1) - .055
    A = np.maximum(A, np.where((Z > .05) & (Z < .70), np.clip(1 - np.abs(X - eje(Z)) / .017, 0, 1) * .55, 0))
    for i in range(9):
        for q in (-1, 1):
            z = .22 + .053 * i + .02 * (q > 0); x = eje(z) + q * .043; c, s = cos(q * .62), sin(q * .62); u, v = (X - x) * c - (Z - z) * s, (X - x) * s + (Z - z) * c; A = np.maximum(A, np.sqrt(np.clip(1 - (u / .026) ** 2 - (v / .046) ** 2, 0, 1)))
    c = (.86 + .2 * A - .16 * (A < .03))[..., None] * np.array([.70, .655, .585]); return c.astype(np.float32), A.astype(np.float32), w, a
def petalos(k=190):   # la corona de hojas de loto del tambor
    w, a = 2 * pi * 1.05 / 30, .5; X, Z = np.meshgrid((np.arange(int(w * k)) + .5) / k - w / 2, (np.arange(int(a * k)) + .5) / k); A = np.zeros(X.shape)
    for x, t, g in ((-w / 2, .47, .35), (w / 2, .47, .35), (0, .42, 1.)):
        r = .092 * np.clip(1 - np.clip((Z - .2) / (t - .2), 0, 1) ** 2.2, 0, 1); d = np.abs(X - x) / np.maximum(r, 1e-3); A = np.where((d < 1) & (Z < t), g * (.55 + .45 * np.sqrt(np.clip(1 - d * d, 0, 1)) - .28 * (np.abs(X - x) < .009) - .3 * (np.abs(d - .72) < .1)), A)
    c = (.7 + .42 * A)[..., None] * np.array([.56, .565, .56]); return c.astype(np.float32), A.astype(np.float32), w, a
def poros(nombre, hondo=.55):   # los hoyitos de esta cantera
    import bpy
    t = bpy.data.materials[nombre].node_tree; d = next(q for q in t.nodes if q.type == 'BSDF_DIFFUSE').inputs['Color']; de = d.links[0].from_socket; n = lambda k, **p: [q := t.nodes.new('ShaderNode' + k), [setattr(q, a, b) for a, b in p.items()]][0]
    v = n('TexVoronoi'); v.inputs['Scale'].default_value = 6.4; e = n('Mapping'); e.inputs['Scale'].default_value = (1., 1., 1.7); t.links.new(n('NewGeometry').outputs['Position'], e.inputs[0]); t.links.new(e.outputs[0], v.inputs['Vector']); c = n('SeparateColor'); t.links.new(v.outputs['Color'], c.inputs[0]); r = n('Math', operation='POWER'); t.links.new(c.outputs[0], r.inputs[0]); r.inputs[1].default_value = 3.2
    m = n('MapRange', clamp=True); t.links.new(v.outputs['Distance'], m.inputs['Value']); q = n('Math', operation='MULTIPLY'); t.links.new(r.outputs[0], q.inputs[0]); q.inputs[1].default_value = .30; t.links.new(q.outputs[0], m.inputs['From Max']); m.inputs['From Min'].default_value = 0.; m.inputs['To Min'].default_value = 1 - hondo; m.inputs['To Max'].default_value = 1.
    e = n('VectorMath', operation='SCALE'); t.links.new(de, e.inputs[0]); t.links.new(m.outputs[0], e.inputs['Scale']); t.links.new(e.outputs[0], d)
def materiales(mt):
    mt.piedra('sillar_z', '#dcd8cf', '#cfc0a6', '#b3a792', .33, .58, .010, .26, .24, .45, .14, .3, mota='#cdb796', cuanta=.16); mt.piedra('dovela_z', '#dedad1', '#d0c1a6', '#aa9d88', .72, .62, .012, .22, .18, .42, .14, .3, mota='#d2bd9c', cuanta=.12); mt.piedra('tambor_z', '#dedad2', '#cfbd9e', '#aa9d88', 1.6, .64, .012, .22, .2, .42, .14, .3)
    mt.liso('moldura_z', '#d3cab9', '#c4b59b', mancha=.24, sucio=.5, veta=.22, bump=.2, grano=.14, costra=.34); mt.liso('cornisa_z', '#b1a797', '#857a69', mancha=.46, sucio=.7, veta=.46, bump=.25, grano=.18, costra=.78); mt.liso('talla_z', '#d2c4a9', '#c2ae90', mancha=.25, sucio=.6, veta=.2, bump=.16, grano=.12, costra=.25)
    mt.liso('clave_z', '#d3c7b0', '#c6b59a', mancha=.2, sucio=.42, veta=.18, bump=.2, grano=.14)
    for n in ('clave_z', 'sillar_z', 'dovela_z', 'tambor_z', 'moldura_z'): poros(n)
    I, A = escamas(); mt.pintado('escama_z', I, .17, .30, sucio=.45, mancha=.2, bump=1., alto=A, dist=.05); I, A, w, a = trigo(); mt.pintado('trigo_z', I, w, a, sucio=.4, mancha=.25, bump=1., alto=A, dist=.045); I, A, w, a = petalos(); mt.pintado('petalo_z', I, w, a, sucio=.4, mancha=.3, bump=1., alto=A, dist=.04)
    talla.materiales(mt); mt.liso('bulto_z', '#cbb298', '#ddcdb6', mancha=.36, sucio=.42, veta=.2, bump=.2, grano=.14, costra=.2)
    mt.liso('aguila_z', '#ab967f', '#8d7b68', mancha=.4, sucio=.5, veta=.25, bump=.2, grano=.16, costra=.35)
    mt.liso('taza_z', '#a29e92', '#7f8382', mancha=.4, sucio=.55, veta=.5, bump=.3, grano=.18); mt.liso('borde_z', '#a89c89', '#958a78', mancha=.3, sucio=.3, bump=.2, grano=.16); mt.liso('azul_z', '#3f9fd8', '#2f8ccb', mancha=.12, sucio=.2, grano=.05); mt.agua('agua_z', '#2f7c9c', '#5da3b8'); mt.brisa('cortina_z', 241); mt.brisa('penacho_z', 242)

# ---- herramienta ----
def mitades(h, fn):
    for e in (False, True):
        with h.en(espejo=e): fn()
def caras(h, fn):
    for g in (0, 180):
        with h.en(g=g): fn()
def placa(h, c, y0, y1, mat, huecos=()):   # de pie, con canto: contorno (x, z) contra el reloj visto de frente; y0 al frente
    h.plano([(x, y0, z) for x, z in c], mat, [[(x, y0, z) for x, z in q] for q in huecos]); q = c[::-1] + c[-1:]; h._faja([(x, y0, z) for x, z in q], [(x, y1, z) for x, z in q], mat)
def suave(P, k=3):   # curva que pasa por los puntos (Catmull-Rom); los extremos se quedan
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; f = lambda a, b, c, d, t: .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); return [tuple(float(v) for v in f(*Q[i:i + 4], j / k)) for i in range(len(P) - 1) for j in range(k)] + [tuple(float(v) for v in P[-1])]
def tira(h, c, z0, z1, mat='sillar_z'): h.barrido(c, [(0, z0), (0, z1)], mat, cerrado=False, tapas=False)
def mol(h, c, perfil, mat='moldura_z', cerrada=False, y=0.): h.moldura([(x, y, z) for x, z in c], (0, -1, 0), perfil, mat, cerrada=cerrada)
def lomo(h, c, perfil, mat):
    """Moldura que monta sobre el canto de un muro: camino (x, z) que sube hacia la izquierda; perfil (hacia afuera, y) de adelante hacia atrás."""
    P = [np.array(p, float) for p in c]; T = [(b - a) / np.linalg.norm(b - a) for a, b in zip(P, P[1:])]; N = [np.array([t[1], -t[0]]) for t in T]; M = [N[0]] + [(a + b) / max(.3, 1 + a @ b) for a, b in zip(N, N[1:])] + [N[-1]]
    L = lambda d, y: [(p[0] + n[0] * d, y, p[1] + n[1] * d) for p, n in zip(P, M)]
    for a, b in zip(perfil, perfil[1:]): h._faja(L(*b), L(*a), mat)
def rollo(h, x, z, r, y, mat='moldura_z', vueltas=2.4, g=200, s=1, y1=None, hondo=.05, n=20):
    """Voluta: un cilindro que atraviesa el muro, con la espiral rehundida en la punta (y en la otra si y1 es None)."""
    T = [2 * pi * i / 28 for i in range(29)]; at = -y if y1 is None else y1; h.malla([[(x + r * cos(t), q, z + r * sin(t)) for t in T] for q in (at, y)], mat, cerrada=True, m=lambda i, j, p: (T[j] * r, p[1])); p = r * .86 / vueltas; w = .30 * p; N = int(vueltas * n)
    F = [[], [], [], [], []]
    for k in range(N + 1):
        t = 2 * pi * k / n; a = radians(g) + s * t; e = w * min(1, k / 4); c = r - p * (.62 + t / 2 / pi); o = r if k <= n else r - p * (.62 + t / 2 / pi - 1) - w / 2; e = min(e, c * .9)
        for f, (q, d) in zip(F, ((min(r, o), 0), (c + e / 2, 0), (c + e / 2, hondo * min(1, k / 4)), (c - e / 2, hondo * min(1, k / 4)), (c - e / 2, 0))): f.append((x + max(q, 0) * cos(a), d, z + max(q, 0) * sin(a)))
    for yy, u in ((y, 1),) + (((at, -1),) if y1 is None else ()):
        G = [[(a, yy + u * d, c) for a, d, c in f] for f in F]; G = G if (u * s > 0) else G[::-1]; h.malla(G, mat, suave=False)
        with h.en(x, yy + u * .01, z, 0 if u > 0 else 180): h.malla([[(.24 * r * cos(b) * cos(t), -.24 * r * sin(b) * .5, .24 * r * cos(b) * sin(t)) for t in [2 * pi * j / 10 for j in range(11)]] for b in (0, pi / 5, pi / 2.6, pi / 2)], mat, cerrada=True)
def gajos(h, perfil, mat, n, x=0, y=0, z=0, m=4, filo=False):
    """Torno con gajos: perfil (radio, z, hondura de los gajos) de abajo arriba; m caras por gajo."""
    N = n * m; h.malla([[(x + r * (1 - q * (1 - abs(sin(pi * j / m)))) * cos(2 * pi * j / N), y + r * (1 - q * (1 - abs(sin(pi * j / m)))) * sin(2 * pi * j / N), z + zz) for j in range(N + 1)] for r, zz, q in perfil], mat, cerrada=True)
def pina(h, x, y, z, r, alto=1.12, n=14, m=8):   # bola de escamas; z: su centro
    vueltas = max(6, round(2 * pi * r / .17)); h.malla([[(x + r * cos(b) * cos(2 * pi * j / n), y + r * cos(b) * sin(2 * pi * j / n), z + r * alto * sin(b)) for j in range(n + 1)] for b in [-pi / 2 + pi * i / m for i in range(m + 1)]], 'escama_z', cerrada=True, m=lambda i, j, p: (.17 * vueltas * j / n, .30 * round(pi * r * alto / .30 * 2) / 2 * i / m))
def cap_col(h, r, a, M='talla_z'):   # capitel: campana, dos coronas de hojas, volutas y ábaco
    C = lambda t, q, z: (q * cos(t), q * sin(t), z); R = [(1., 0), (1., .2), (1.05, .45), (1.18, .68), (1.36, .86)]; h.malla([[C(2 * pi * i / 12, r * q, z * a) for i in range(13)] for q, z in R], M)
    for z0, z1, d, k in ((.03, .4, 0, 1.), (.3, .68, .5, 1.06)):
        def hoja(): h.malla([[(x * an * r / .42, -(r * k + (sale - .03 * abs(x)) * r / .42), (z0 + (z1 - z0) * u) * a) for x in (-1, 0, 1)] for u, sale, an in ((0, .02, .17), (.55, .07, .19), (.9, .14, .15), (1., .25, .1), (.86, .3, .05))], M)
        for i in range(8):
            with h.en(0, 0, 0, 45 * (i + d)): hoja()
    for i in range(4):
        with h.en(0, 0, 0, 90 * i + 45): rollo(h, 0, a * .74, r * .30, -r * 1.82, M, 1.6, y1=-r * 1.05, hondo=.02, n=10)
    c = [p for i in range(4) for p in (lambda s, k: [(k * cos(s - .12) * 1.9, k * sin(s - .12) * 1.9), (k * cos(s + .12) * 1.9, k * sin(s + .12) * 1.9), (k * cos(s + pi / 4) * 1.32, k * sin(s + pi / 4) * 1.32)])(pi / 4 + pi / 2 * i, r)]; h.prisma(c, a * .87, a, M, base=M)
def urna(h, x, y, z, e, pie=.24):   # de la peana al remate de piña; e: el radio de la panza
    with h.en(x, y, z, 0, e):
        h.torno([(.72, 0), (.72, .14), (.5, .25), (.34, .45), (.34, .6), (.5, .66), (.5, .78), (.36, .84), (.36, .95), (.46, 1.02), (.42, 1.1)], 'moldura_z', n=16, filo=50); gajos(h, [(.42, 1.1, .02), (.66, 1.35, .16), (.84, 1.75, .17), (.92, 2.2, .15), (.94, 2.5, .02)], 'moldura_z', 16)
        h.torno([(.92, 2.5), (.96, 2.55), (1.05, 2.66), (1.08, 2.78), (1.02, 2.86), (.82, 2.92), (.6, 3.08), (.4, 3.28), (.3, 3.42), (.26, 3.56), (.35, 3.6), (.35, 3.7), (.26, 3.74)], 'cornisa_z', n=20, filo=50); pina(h, 0, 0, 4.06, .31, 1.2, 10, 6)

# ---- los arcos ----
PILON = [(5.1, -1.3), (8.3, -1.3), (8.3, -.95), (12.6, -.95), (12.6, .95), (8.3, .95), (8.3, 1.3), (5.1, 1.3)]
MARCO = rect(6.08, 1.93, 7.4, 11.33)   # el tablero de los relieves
ALA = [(11.62, 2.98), (11.6, 3.14), (11.52, 3.37), (11.44, 3.61), (11.36, 3.84), (11.24, 4.11), (11.12, 4.32), (10.97, 4.52), (10.71, 4.74), (10.45, 4.92), (10.19, 5.04), (9.85, 5.18), (9.56, 5.36), (9.33, 5.6), (9.2, 5.91), (9.12, 6.26), (9.1, 6.5)]
IMP = [(0, 6.62), (.10, 6.64), (.24, 6.72), (.35, 6.86), (.39, 6.99), (.44, 7.0), (.44, 7.06), (.40, 7.07), (.40, 7.12), (.51, 7.14), (.51, 7.2), (.47, 7.21), (.53, 7.3), (.62, 7.37), (.69, 7.38), (.69, 7.45), (.65, 7.46), (.70, 7.55), (.78, 7.62), (.83, 7.63), (.83, 7.71)]   # vuelo y altura de las impostas y de la ménsula colgada
CLAVE = [(-.29, 9.62), (.29, 9.62), (.32, 9.95), (.37, 10.3), (.44, 10.7), (.42, 10.78), (-.42, 10.78), (-.44, 10.7), (-.37, 10.3), (-.32, 9.95)]
def pilon(h):   # guarnición, zócalo, cantos, impostas y el ala, que dan la vuelta
    h.barrido(PILON, [(0, -1.6), (0, .25), (-.05, .3)], 'sillar_z'); h.tapa([(5.15, -1.25), (8.25, -1.25), (8.25, -.9), (12.55, -.9), (12.55, .9), (8.25, .9), (8.25, 1.25), (5.15, 1.25)], .3, 'borde_z')
    h.barrido(rect(5.25, -.95, 8.15, .95), [(0, .2), (0, 1.1), (.045, 1.12), (.045, 1.19), (-.05, 1.27), (-.15, 1.32)], 'sillar_z'); tira(h, [(5.4, .8), (5.4, -.8)], 1.3, 11.6); tira(h, [(8, -.8), (8, .8)], 1.3, 11.6)
    h.barrido([(5.45, .05), (5.4, .05), (5.4, -.05), (5.45, -.05)], IMP, 'moldura_z', cerrado=False, tapas=False); h.tapa(rect(4.57, -.88, 5.45, .88), 7.71, 'cornisa_z')
    c = [(8, -.5), (9.2, -.5), (9.2, .5), (8, .5)]; h.barrido(c, [(0, 6.95), (.1, 6.97), (.14, 7.05), (.19, 7.07), (.19, 7.13), (.02, 7.16)], 'cornisa_z', cerrado=False, tapas=False); h.barrido(c, [(.02, 7.14), (.02, 7.55)], 'sillar_z', cerrado=False, tapas=False); h.barrido(c, [(.02, 7.53), (.1, 7.56), (.13, 7.63), (.24, 7.67), (.24, 7.77), (0, 7.8)], 'cornisa_z', cerrado=False, tapas=False); h.tapa(rect(7.9, -.5, 9.2, .5), 7.8, 'cornisa_z')
    for i, a in enumerate((.42, .32)): h.prisma(rect(8.55 - a, -a, 8.55 + a, a), 7.78 + .1 * i, 7.88 + .1 * i, 'moldura_z')
    urna(h, 8.55, 0, 7.96, .385)
    lomo(h, suave(ALA, 2), [(-.2, -.5), (-.2, -.53), (-.145, -.53), (-.14, -.56), (-.09, -.56), (-.085, -.59), (-.03, -.59), (-.02, -.62), (.05, -.62), (.05, .62), (-.02, .62), (-.03, .59), (-.085, .59), (-.09, .56), (-.14, .56), (-.145, .53), (-.2, .53), (-.2, .5)], 'cornisa_z'); rollo(h, 9.34, 6.62, .31, -.66, 'moldura_z', g=195, s=-1)
    tira(h, [(12.1, -.5), (12.1, .5)], .2, 2.86); c = [(11.45, -.5), (12.1, -.5), (12.1, .5), (11.45, .5)]; h.barrido(c, [(0, 2.78), (.08, 2.82), (.12, 2.88), (.2, 2.9), (.2, 2.99), (0, 3.02)], 'cornisa_z', cerrado=False); h.tapa(rect(11.45, -.5, 12.1, .5), 3.02, 'cornisa_z')
    for i, a in enumerate((.46, .37, .28)): h.prisma(rect(11.66 - a, -a, 11.66 + a, a), 3.0 + .09 * i, 3.1 + .09 * i, 'moldura_z')
    urna(h, 11.66, 0, 3.24, .335)
    N = arco(9.8, 3.25, .85, 0, pi, 14); h._faja([(x, -.5, z) for x, z in [(10.65, .3)] + N + [(8.95, .3)]], [(x, .5, z) for x, z in [(10.65, .3)] + N + [(8.95, .3)]], 'sillar_z')
    # el nicho calado: peana redonda y un balaustre a cada lado, con su pasamanos
    h.torno([(.46, .3), (.46, .4), (.42, .44), (.41, 1.16), (.47, 1.2)], 'sillar_z', 9.8, 0, n=20, filo=25); h.prisma(rect(8.95, -.17, 10.65, .17), .3, .42, 'moldura_z'); h.prisma(rect(8.95, -.2, 10.65, .2), 1.18, 1.32, 'moldura_z', base='moldura_z'); h.torno([(.47, 1.19), (.52, 1.22), (.52, 1.33), (.0, 1.34)], 'moldura_z', 9.8, 0, n=20, filo=30); h.repite(lambda: h.balaustre(.77, .11, 'moldura_z', 10), [(9.17, 0, .42), (10.43, 0, .42)])
def cara_pilon(h, tablero):
    h.plano([(x, -.8, z) for x, z in rect(5.4, 1.3, 8, 11.6)], 'sillar_z', [[(x, -.8, z) for x, z in MARCO]]); mol(h, MARCO, [(0, -.16), (0, 0), (.035, 0), (.035, .035), (.075, .035), (.075, .07), (.115, .07), (.115, .035), (.155, .035), (.155, 0)], 'moldura_z', True, -.8); tablero(h)
def cara_ala(h):   # el muro del ala, con su nicho y la guirnalda
    c = [(8, .2), (12.1, .2), (12.1, 2.9), (11.6, 2.9)] + suave(ALA, 2)[1:] + [(9.1, 7.), (8, 7.)]; N = [(8.95, .3), (10.65, .3)] + arco(9.8, 3.25, .85, 0, pi, 14); h.plano([(x, -.5, z) for x, z in c], 'sillar_z', [[(x, -.5, z) for x, z in N]])
def arcada(h):   # la cara de los dos arcos: muro, roscas, claves y su moldura
    t0, t1 = acos(-XA / RB), acos(2.8 / RB); W = arco(XA, ZA, RB, t0, t1, 20); c = W + [(5.4, 11.62), (-5.4, 11.62)] + [(-x, z) for x, z in W[::-1]][:-1]; h.plano([(x, -.57, z) for x, z in c], 'sillar_z')
    def media():
        A = [pi - pi * i / 30 for i in range(31)]; R = lambda t: min(RB, XA / -cos(t) if cos(t) < -1e-6 else 9, 2.8 / cos(t) if cos(t) > 1e-6 else 9)
        h.malla([[(XA + r(t) * cos(t), -.63, ZA + r(t) * sin(t)) for t in A] for r in (lambda t: RA, R)], 'dovela_z', suave=False, m=lambda i, j, p: ((pi - atan2(p[2] - ZA, p[0] - XA)) * 2.46, hypot(p[0] - XA, p[2] - ZA) - RA + .008))
        for a, b in ((0, .5), (4.7, 5.4)): h.plano([(a, -.63, 7.69), (b, -.63, 7.69), (b, -.63, ZA), (a, -.63, ZA)], 'dovela_z', org=(0, 7.08))
        mol(h, arco(XA, ZA, RB, t1, t0, 22), [(-.05, .06), (-.05, .1), (-.02, .135), (.03, .135), (.06, .1), (.06, .07), (.095, .07), (.095, 0)], y=-.57)
        with h.en(XA): placa(h, CLAVE, -.76, 0, 'clave_z'); placa(h, [(-.26, 10.79), (.26, 10.79), (.26, 11.12), (-.26, 11.12)], -.66, -.5, 'clave_z'); h.prisma(rect(-.13, -.8, .13, -.64), 10.86, 10.9, 'moldura_z', base='moldura_z'); h.malla([[(q, -.72 + .05 * cos(t), 10.95 + .05 * sin(t)) for q in (-.12, .12)] for t in [pi * 2 * i / 8 for i in range(9)]], 'moldura_z'); [h.plano([(q * .12, -.72 + .05 * cos(q * t), 10.95 + .05 * sin(q * t)) for t in [2 * pi * i / 8 for i in range(8)]], 'moldura_z') for q in (-1, 1)]
    mitades(h, media); h.bola(0, -.66, 8.62, .062, 'moldura_z', 10, 6); h.torno([(.03, 0), (.075, .05), (.075, .1), (.03, .14)], 'moldura_z', 0, -.66, 8.74, n=8)
def colgante(h):   # el intradós de los arcos y la ménsula de en medio, que no llega al piso
    def media(): c = [(4.7, 7.69)] + arco(XA, ZA, RA, 0, pi, 26) + [(.5, 7.69)]; h._faja([(x, -.63, z) for x, z in c], [(x, .63, z) for x, z in c], 'dovela_z')
    mitades(h, media); h.barrido(rect(-.02, -.05, .02, .05), [(a * .93, b) for a, b in IMP], 'moldura_z'); h.tapa(rect(-.79, -.82, .79, .82), 7.71, 'cornisa_z'); h.torno([(.0, 6.36), (.05, 6.38), (.085, 6.44), (.085, 6.48), (.05, 6.53), (.075, 6.56), (.13, 6.64)], 'moldura_z', n=12, filo=60)
_F = [(-8, -.8), (-2.17, -.8), (-2.17, -1.02), (-1.15, -1.02), (-1.15, -.8), (1.15, -.8), (1.15, -1.02), (2.17, -1.02), (2.17, -.8), (8, -.8)]; FRISO = _F + [(-x, -y) for x, y in _F]
OJIVA = [(1.15, 11.56), (.98, 11.56), (.8, 11.53), (.62, 11.42), (.48, 11.24), (.4, 11.08), (.33, 10.98)]
def entablamento(h):
    h.barrido(FRISO, [(0, 11.6), (0, 11.91)], 'sillar_z'); h.barrido(FRISO, [(0, 11.9), (.045, 11.915), (.08, 11.955), (.085, 11.99), (.08, 12.03), (.045, 12.065), (0, 12.08)], 'moldura_z'); h.barrido(FRISO, [(0, 12.07), (0, 12.44)], 'sillar_z')
    h.barrido(FRISO, [(0, 12.42), (.07, 12.45), (.07, 12.52), (.13, 12.57), (.2, 12.66), (.34, 12.69), (.34, 12.73), (.5, 12.74), (.53, 12.9), (.47, 12.95), (.02, 13.0)], 'cornisa_z'); c = [(x - .06 * (x > 0) + .06 * (x < 0), y - .06 * (y > 0) + .06 * (y < 0)) for x, y in FRISO]; h.barrido(c, [(0, 12.96), (0, 13.34)], 'sillar_z'); h.tapa(c, 13.34, 'cornisa_z')
    def cara():
        h.tapa(rect(-5.4, -.8, 5.4, -.55), 11.6, 'sillar_z', abajo=True); O = suave(OJIVA, 2); c = [(-x, z) for x, z in O[:-1]] + [(-.3, 10.94), (.3, 10.94)] + O[::-1][1:] + [(1.15, 11.6), (-1.15, 11.6)]; placa(h, c, -.8, -.56, 'clave_z')
        mitades(h, lambda: h._faja([(x, -.86, z - .02) for x, z in O], [(x, -.57, z - .02) for x, z in O], 'moldura_z')); mitades(h, lambda: h._faja([(x, -.86, z + .06) for x, z in O], [(x, -.86, z - .02) for x, z in O], 'moldura_z')); mitades(h, lambda: h._faja([(x, -.79, z + .1) for x, z in O], [(x, -.86, z + .06) for x, z in O], 'moldura_z'))
        h.barrido([(-.27, -.5), (-.27, -.8), (.27, -.8), (.27, -.5)], [(0, 10.8), (.03, 10.82), (.1, 10.9), (.1, 10.97), (.04, 11.0)], 'moldura_z', cerrado=False); h.tapa(rect(-.27, -.8, .27, -.5), 10.8, 'moldura_z', abajo=True)
        h.torno([(.11, 10.56), (.16, 10.58), (.16, 10.63), (.12, 10.65), (.17, 10.7), (.27, 10.81)], 'moldura_z', 0, -.76, n=16, filo=50); pina(h, 0, -.78, 10.28, .29, 1.0, 16, 9)
        def men():
            for a, y, z0, z1 in ((.51, -1.02, 11.5, 11.61), (.35, -.97, 11.36, 11.5)): h.barrido([(1.66 - a, -.5), (1.66 - a, y), (1.66 + a, y), (1.66 + a, -.5)], [(-.02, z0), (0, z0 + .02), (0, z1)], 'moldura_z', cerrado=False, tapas=False); h.tapa(rect(1.68 - a, y + .02, 1.64 + a, -.5), z0, 'moldura_z', abajo=True)
            h.torno([(.12, 11.18), (.175, 11.2), (.175, 11.25), (.14, 11.27), (.2, 11.37)], 'moldura_z', 1.66, -.74, n=14, filo=50); pina(h, 1.66, -.75, 10.98, .215, 1.1, 14, 8)
        mitades(h, men)
    caras(h, cara)

# ---- el copete ----
BORDE = suave([(5.02, 13.36), (4.72, 13.55), (4.48, 13.8), (4.32, 14.05), (4.3, 14.2)], 2) + [(4.08, 14.21), (4.07, 14.54)] + suave([(3.86, 14.6), (3.58, 14.88), (3.17, 15.05)], 3) + [(3.16, 15.38)] + suave([(2.86, 15.5), (2.56, 15.86), (2.44, 16.2), (2.4, 16.75)], 3)
_G = [(-2.02, -.92), (-1.18, -.92), (-1.18, -.47), (1.18, -.47), (1.18, -.92), (2.02, -.92)]; ATICO = _G + [(-x, -y) for x, y in _G]
def copete(h):
    def cara():
        N = [(-1., 13.4), (1., 13.4)] + arco(0, 15.69, .97, 0, pi, 16); c = [(5.02, 13.3)] + BORDE + [(2.4, 16.9), (2.0, 17.14)]; c = [(-5.02, 13.3)] + c + [(-x, z) for x, z in c[::-1][:-1]]; h.plano([(x, -.42, z) for x, z in c], 'sillar_z', [[(x, -.42, z) for x, z in N]])
        P = [(1., 13.4), (1., 15.69)] + arco(0, 15.69, 1., 0, pi, 16) + [(-1., 13.4)]; mol(h, P, [(-.03, 0), (-.03, .03), (.27, .03), (.27, 0)], 'dovela_z', y=-.42)
        h.barrido([(-1.1, -.42), (1.1, -.42)], [(0, 17.1), (.05, 17.12), (.09, 17.17), (.05, 17.22), (.03, 17.3), (.03, 17.42), (.07, 17.45), (.07, 17.5), (0, 17.52)], 'moldura_z', cerrado=False, tapas=False)
        def col():
            with h.en(1.6, -.5): h.prisma(rect(-.5, -.43, .5, .2), 13.3, 13.52, 'sillar_z'); h.torno([(.46, 13.5), (.47, 13.58), (.42, 13.66), (.37, 13.68), (.40, 13.74), (.40, 13.8), (.345, 13.84)], 'moldura_z', n=20, filo=40); h.torno([(.345, 13.82), (.34, 14.8), (.325, 15.7), (.305, 16.5)], 'tambor_z', n=20, filo=60, m=lambda t, r, z: (z - 13.82, .3 + .2 * (int(z * 1.56) % 3))); h.torno([(.305, 16.48), (.35, 16.5), (.36, 16.54), (.35, 16.58), (.31, 16.6)], 'moldura_z', n=20, filo=50)
            with h.en(1.6, -.5, 16.58): cap_col(h, .31, .56)
        mitades(h, col)
    caras(h, cara); N = [(1., 13.38), (1., 15.69)] + arco(0, 15.69, 1., 0, pi, 16) + [(-1., 13.38)]; h._faja([(x, -.45, z) for x, z in N], [(x, .45, z) for x, z in N], 'dovela_z'); h.prisma(rect(-1.02, -.44, 1.02, .44), 13.3, 13.42, 'moldura_z')
    h.barrido(ATICO, [(0, 17.12), (.0, 17.26), (.04, 17.28), (.04, 17.33), (0, 17.35), (0, 17.5), (.05, 17.53), (.05, 17.58), (.12, 17.63), (.16, 17.7), (.27, 17.72), (.3, 17.86), (.26, 17.92), (0, 17.96)], 'cornisa_z'); h.tapa(ATICO, 17.96, 'cornisa_z'); h.tapa(ATICO, 17.12, 'sillar_z', abajo=True)
    def lado():
        lomo(h, BORDE, [(-.22, -.42), (-.22, -.45), (-.17, -.46), (-.16, -.5), (-.10, -.5), (-.09, -.54), (-.05, -.565), (.0, -.57), (.05, -.55), (.09, -.5), (.09, .5), (.05, .55), (.0, .57), (-.05, .565), (-.09, .54), (-.10, .5), (-.16, .5), (-.17, .46), (-.22, .45), (-.22, .42)], 'cornisa_z')
        rollo(h, 2.68, 16.92, .36, -.98, 'moldura_z', g=200, s=-1); rollo(h, 5.14, 13.72, .38, -.72, 'moldura_z', g=250, s=-1)
        h.torno([(.36, 17.94), (.36, 18.02), (.30, 18.06), (.305, 18.2), (.27, 18.38), (.19, 18.52), (.11, 18.6), (.09, 18.66), (.13, 18.69), (.13, 18.73), (.09, 18.76), (.09, 18.8)], 'moldura_z', 1.6, 0, n=16, filo=40); pina(h, 1.6, 0, 18.93, .125, 1.2, 8, 5)
        for a, z0, z1 in ((1.16, 13.32, 13.47), (1.0, 13.45, 13.6), (.82, 13.58, 13.74), (.5, 13.72, 14.08)): h.prisma(rect(6.7 - a, -min(a, .74), 6.7 + a, min(a, .74)), z0, z1, 'moldura_z', tapa='cornisa_z')
        urna(h, 6.7, 0, 14.06, .44)
    mitades(h, lado)

# ---- la fuente: en su marco, con z = 0 en el borde de la pila ----
OCHO = lambda r: circulo(0, 0, r, 8, -pi / 2)
def fuente(h):
    with h.en(*FA):
        h.barrido(OCHO(9.2), [(0, -1.6), (0, -.12), (.07, -.1), (.1, -.05), (.07, 0), (-.4, 0)], 'borde_z'); h.barrido(OCHO(8.8)[::-1], [(0, -.4), (0, 0)], 'azul_z')
        with h.fino(.5): h.tapa(OCHO(8.8), -.12, 'agua_z', [OCHO(3.97)])
        h.barrido(OCHO(4.06), [(0, -.5), (0, -.3)], 'azul_z')
        with h.fino(1.6), h.en(0, 0, -.32): h.barrido(OCHO(4.04), [(0, 0), (-.16, .74)], 'trigo_z')
        h.barrido(OCHO(3.9), [(-.04, .40), (.08, .41), (.16, .45), (.17, .52), (.12, .56), (0, .57), (-.45, .57)], 'borde_z'); h.barrido(OCHO(3.45)[::-1], [(0, .2), (0, .57)], 'azul_z'); h.tapa(OCHO(3.45), .42, 'agua_z')
        with h.fino(1.6): h.torno([(1.05, .2), (1.05, .7)], 'petalo_z', n=40, m=lambda t, r, z: (t * 1.05, z - .2))
        h.torno([(1.05, .69), (1.1, .7), (1.14, .74), (1.14, .8), (1.0, .82), (0, .82)], 'taza_z', n=32, filo=40); h.prisma(OCHO(.6), .8, 1.42, 'taza_z')
        h.torno([(.55, 1.4), (1.12, 1.4), (1.2, 1.44), (1.2, 1.5), (1.13, 1.53), (1.13, 1.56), (1.3, 1.62), (1.42, 1.72), (1.5, 1.82), (1.58, 1.88), (1.6, 1.92), (1.67, 1.94), (1.69, 2.0), (1.66, 2.05), (1.5, 2.05), (1.46, 1.96)], 'taza_z', n=40, filo=30); h.tapa(circulo(0, 0, 1.49, 32), 1.99, 'agua_z')
        for i in range(28):
            with h.en(0, 0, 0, 360 * i / 28 - 90, 1): h.malla([[(1.33 + s, w * r * cos(t), 1.665 + e + v * r * sin(t)) for t in [2 * pi * j / 7 for j in range(8)]] for s, r, w, v, e in ((0, .075, 1, 1, .0), (.09, .08, 1, 1.05, .0), (.16, .062, 1, 1., -.012), (.2, .05, 1.1, .9, -.02), (.19, .02, 1, 1, -.02))], 'taza_z', cerrada=True)
        h.torno([(.36, 1.95), (.36, 2.06), (.3, 2.1), (.27, 2.2), (.265, 2.5), (.3, 2.56), (.31, 2.6)], 'taza_z', n=20, filo=40)
        for i in range(18): a = 2 * pi * i / 18; h.bulto(.32 * cos(a), .32 * sin(a), 2.18 + .025 * sin(i * 2.3), .062, .062, .055 + .012 * (i % 3), 'taza_z', 6, 4)
        h.torno([(.3, 2.56), (.42, 2.64), (.58, 2.78), (.68, 2.92), (.74, 2.95), (.76, 3.0), (.74, 3.05), (.66, 3.05), (.62, 2.98)], 'taza_z', n=32, filo=35); h.tapa(circulo(0, 0, .65, 24), 3.0, 'agua_z'); h.torno([(.1, 2.98), (.1, 3.08), (.07, 3.1)], 'taza_z', n=10); pina(h, 0, 0, 3.27, .13, 1.45, 12, 8)
        for i in range(7): a = 2 * pi * i / 7; h.malla([[((.05 + .1 * u * u) * cos(a) - q * .03 * (1 - u) * sin(a), (.05 + .1 * u * u) * sin(a) + q * .03 * (1 - u) * cos(a), 3.44 + .16 * u - .05 * u ** 3) for q in (1, -1)] for u in (0, .5, 1.)], 'taza_z')
        agua(h)
def agua(h):   # la brisa: velos de las tazas, arcos del brocal y el penacho
    polar = lambda q, t: (q * cos(t), q * sin(t))
    with h.fino(.02):
        for r, z0, z1, n in ((1.68, 1.98, .46, 40), (.75, 2.98, 2.02, 24)): t = [2 * pi * i / n for i in range(n + 1)]; V = (.02, .16, .34, .5); H = (0, .12, .5, 1.); h.malla([[(*polar(r + .16 * sqrt(q), b), z0 + (z1 - z0) * q) for b in t] for q in H[::-1]], 'cortina_z', m=lambda i, j, p: (r * t[j] * 1.6, V[::-1][i]))
        for r0, r1, z in ((1.7, 2.3, .45), (4.3, 5.1, -.09)): t = [2 * pi * i / 32 for i in range(33)]; h.malla([[(*polar(q, b), z) for b in t] for q in (r1, r0)], 'cortina_z', m=lambda i, j, p: (r0 * t[j], .7 * (1 - i)))
        for k in range(16):   # chorros del brocal hacia la pila
            a = 2 * pi * (k + .5) / 16; e = np.array([cos(a), sin(a), 0]); o = np.array([-sin(a), cos(a), 0]); S = np.linspace(0, 1, 9); C = [e * (3.8 + 2.7 * s) + np.array([0, 0, .55 + 4 * 1.05 * s * (1 - s) - .62 * s]) for s in S]
            for b in (o * .22, np.array([0, 0, .22])): h.malla([[tuple(p + b * d) for d in (-1, 0, 1)] for p in C], 'penacho_z', m=lambda i, j, p: ((j - 1) * .75, S[i] * .85))
        for k in range(3): a = pi * k / 3; h.malla([[(d * .42 * cos(a), d * .42 * sin(a), 3.5 + .32 * i) for d in (-1, 0, 1)] for i in range(5)], 'penacho_z', m=lambda i, j, p: ((j - 1) * .85, i / 4))

# ---- la balaustrada: arco alrededor de la fuente, del remate de cada ala hacia afuera ----
def ZP(x, y):   # el terreno, en el marco del módulo (metros sobre el piso del centro)
    X, Y, Z = _ZP; i = min(max(int(np.searchsorted(X, x)) - 1, 0), len(X) - 2); j = min(max(int(np.searchsorted(Y, y)) - 1, 0), len(Y) - 2); u, w = np.clip((x - X[i]) / (X[i + 1] - X[i]), 0, 1), np.clip((y - Y[j]) / (Y[j + 1] - Y[j]), 0, 1); return float((Z[j][i] * (1 - u) + Z[j][i + 1] * u) * (1 - w) + (Z[j + 1][i] * (1 - u) + Z[j + 1][i + 1] * u) * w)
_ZP = [-26, -22, -18, -15, -12.5, -8, -4, 0, 4, 8, 12.5, 15, 18, 22, 26], [-12, -8, -4, -1.3, 0, 1.3, 4, 8, 10, 14, 19, 24, 28, 34], [[.18, .21, .25, .31, .37, .46, .52, .57, .60, .62, .62, .61, .59, .76, .94], [-.08, -.07, -.02, .07, .13, .23, .31, .36, .40, .43, .44, .44, .53, .71, .89], [-.16, -.26, -.24, -.15, -.08, .03, .11, .17, .22, .26, .28, .34, .48, .66, .85], [-.21, -.29, -.29, -.28, -.22, -.10, -.02, .05, .11, .15, .20, .31, .45, .63, .81], [-.23, -.29, -.30, -.29, -.28, -.16, -.07, .00, .06, .10, .18, .30, .43, .62, .80], [-.25, -.30, -.31, -.30, -.29, -.22, -.13, -.05, .01, .05, .17, .28, .42, .60, .78], [-.28, -.31, -.33, -.33, -.33, -.30, -.24, -.16, -.09, -.04, .14, .25, .39, .57, .75], [-.31, -.35, -.38, -.39, -.39, -.37, -.34, -.29, -.23, -.12, .09, .20, .34, .52, .71], [-.34, -.38, -.41, -.42, -.42, -.41, -.39, -.34, -.29, -.14, .07, .18, .32, .50, .68], [-.39, -.44, -.48, -.50, -.51, -.51, -.49, -.45, -.37, -.19, .02, .14, .27, .46, .64], [-.48, -.55, -.59, -.62, -.63, -.64, -.64, -.61, -.46, -.29, -.08, .05, .20, .40, .58], [-.60, -.67, -.73, -.76, -.78, -.81, -.81, -.71, -.57, -.41, -.21, -.09, .06, .27, .50], [-.73, -.79, -.86, -.90, -.92, -.95, -.92, -.80, -.67, -.52, -.33, -.22, -.08, .13, .35], [-1.00, -1.05, -1.09, -1.13, -1.16, -1.18, -1.09, -.98, -.86, -.72, -.55, -.44, -.31, -.12, .09]]
def balaustradas(h):
    R = 22.2; TR = [(-121.8, -153.8, 5), (-54.6, -29.0, 4)]
    for a0, a1, n in TR:
        P = [(FA[0] + R * cos(radians(a0 + (a1 - a0) * i / n)), FA[1] + R * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        for a, b in zip(P, P[1:]):
            z = max(ZP(*a), ZP(*b)) + .42; L = hypot(b[0] - a[0], b[1] - a[1])
            with h.en(*a, z, degrees(atan2(b[1] - a[1], b[0] - a[0]))):
                h.barrido(rect(0, -.24, L, .24), [(0, -1.5), (0, -.1), (.03, -.08), (.03, -.02), (0, 0)], 'sillar_z'); h.tapa(rect(0, -.24, L, .24), 0, 'moldura_z'); h.barrido(rect(0, -.17, L, .17), [(0, .62), (.04, .64), (.05, .7), (.02, .76), (0, .77)], 'cornisa_z'); h.tapa(rect(0, -.17, L, .17), .77, 'cornisa_z'); h.tapa(rect(0, -.17, L, .17), .62, 'moldura_z', abajo=True)
                k = max(3, round((L - .5) / .3)); h.repite(lambda: h.balaustre(.62, .1, 'moldura_z', 8), [(.25 + (L - .5) * (j + .5) / k, 0, 0) for j in range(k)])
        for a in P[1:]:
            with h.en(*a, ZP(*a), degrees(atan2(a[1] - FA[1], a[0] - FA[0]))): h.barrido(rect(-.27, -.27, .27, .27), [(0, -1.), (0, 1.22), (.05, 1.25), (.07, 1.32), (.02, 1.36)], 'sillar_z'); h.tapa(rect(-.28, -.28, .28, .28), 1.36, 'cornisa_z')

def estatuas(h):   # ven a la fuente; la del copete y el águila también
    r = figuras.piezas(Path('~/Movies/agua-gdl/ciudad-3d/hitos').expanduser())
    for n, x, z, k in (('guerrero', 9.8, 1.33, 2.1), ('maiz', -9.8, 1.33, 2.1), ('cazadora', 0, 13.57, 1.5), ('aguila', 0, 18.16, 1.5)):
        with h.en(x, 0, z, 180, 1.1 if n == 'aguila' else 1), h.fino(k): es.mete(h, *r[n], 'aguila_z' if n == 'aguila' else 'bulto_z')
    h.prisma(rect(-.46, -.38, .46, .38), 13.41, 13.58, 'moldura_z'); h.prisma(rect(-.74, -.50, .74, .50), 17.94, 18.2, 'cornisa_z')
    for i in range(8):
        a = radians(45 * i + 22.5)
        with h.en(*FA), h.en(.8 * cos(a), .8 * sin(a), .8, degrees(a) + 90, .9), h.fino(1.3): es.mete(h, *r['hincado'], 'taza_z')
def nada(h): pass   # los relieves no van en espejo: se ponen aparte
RELIEVES = {0: ('on', 'os'), 180: ('es', 'en')}   # de cada cara: el de la izquierda y el de la derecha de quien la mira
def suelo(s):
    X, Y = [-400] + _ZP[0] + [400], [-400] + _ZP[1] + [400]
    with s.en(0, 0, 0, GIRO): s.malla([[(x, y, ZP(x, y) + .04) for x in X] for y in Y], 'banqueta')
def modela(h):
    with h.en(0, 0, 0, GIRO):
        for e in (False, True):
            with h.en(espejo=e): pilon(h)
        for g in (0, 180):
            with h.en(g=g):
                arcada(h)
                for e in (False, True):
                    with h.en(espejo=e): cara_pilon(h, nada); cara_ala(h)
                for x, n in zip((-7.4, 6.08), RELIEVES[g]): talla.pone(h, n, x, -.68, 11.33)
        colgante(h); entablamento(h); copete(h); estatuas(h); fuente(h); balaustradas(h)
def lejos(h):
    m = 'v'
    with h.en(0, 0, 0, GIRO):
        for q in (-1, 1):
            a, b = sorted((q * 5.4, q * 8)); h.caja(a, -.8, -1, b, .8, 12, m); a, b = sorted((q * 8, q * 12.1)); h.caja(a, -.5, -1, b, .5, 4.4, m); a, b = sorted((q * 8, q * 9.3)); h.caja(a, -.5, 4.4, b, .5, 7.8, m); h.torno([(.2, 13.4), (.5, 15.2), (.1, 15.6), (0, 15.9)], m, q * 6.7, 0, n=6)
        c = [(-5.4, ZA)] + arco(-XA, ZA, RA, pi, 0, 8) + arco(XA, ZA, RA, pi, 0, 8) + [(5.4, ZA), (5.4, 12), (-5.4, 12)]; h.losa(c, -.6, .6, m); h.caja(-8.5, -1.3, 12, 8.5, 1.3, 13.3, m, base=m); c = [(-5.2, 13.3), (5.2, 13.3), (4., 14.6), (2.9, 15.4), (2.4, 17), (2.4, 18), (.5, 18), (.6, 20.2), (-.6, 20.2), (-.5, 18), (-2.4, 18), (-2.4, 17), (-2.9, 15.4), (-4., 14.6)]; h.losa(c, -.5, .5, m)
        with h.en(*FA): h.prisma(OCHO(9.25), -1.2, 0, m); h.prisma(OCHO(4), 0, .55, m); h.torno([(1, .5), (1, 1.4), (1.68, 2.), (.3, 2.1), (.3, 2.6), (.75, 3.), (.1, 3.1), (0, 3.5)], m, n=10)
