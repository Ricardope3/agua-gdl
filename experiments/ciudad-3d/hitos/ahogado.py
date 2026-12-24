"""Planta de tratamiento de aguas residuales El Ahogado: clarificadores redondos con su puente, reactores con espuma, digestores, primarios cubiertos y la ampliación de 2024.
Medido: los primarios (OpenStreetMap), los clarificadores (satélite del 7 dic 2026, unos 3 m), los digestores y las casas (huellas de Overture) y dos cámaras de dron (fotos de El Informador,
29 oct 2024): 'dron' y 'reactores'. De un plano de la licitación (D-GDLAH-C2-500-01, 2010, archivado en web.archive.org): los reactores. De una sola foto, unos 5 m: la cúpula, el cárcamo y los silos.
Supuesto: lo que dice «supuesto» abajo, y todas las alturas salvo las de los digestores, la cúpula y los silos, que salen de las fotos."""
from math import pi, sin, cos, radians, degrees, atan2, ceil, hypot, sqrt
from pathlib import Path
import json, sys
import numpy as np
import kit, miravalle as M; from kit import rect, circulo
CX, CY = 9790., -17850.; ESCALA = 2; PLANO = (-.0023, -.0046)
def desnivel(dx, dy): return PLANO[0] * dx + PLANO[1] * dy
def en(h, x, y, z=0, g=0, e=1): return h.en(x - CX, y - CY, desnivel(x - CX, y - CY) + z, g, e)
def loc(p): return [(x - CX, y - CY) for x, y in p]
D = json.load(open(Path(__file__).with_suffix('.json'))); HU = [loc(q) for q in D['huellas']]
GIRO = 16.7   # el de toda la planta, del plano
R = 26.
# centro, rumbo del puente (de las fotos: los del oriente, de la 'reactores', unos 3 grados; los del poniente, de la 'dron', unos 8) y agua. Los dos nuevos no tienen puente en la foto, sólo una caja al centro
CLARIF = [((9700.6, -17807.7), 83, 'agua1_a'), ((9765.2, -17791.8), 108, 'agua2_a'), ((9722.3, -17877.6), 156, 'agua1_a'), ((9785.8, -17855.3), 70, 'agua2_a'), ((9768., -17979.), None, 'clara_a'), ((9700., -17998.), None, 'clara_a')]
PRIM = [(9901.6, -17763.9), (9944.4, -17751.4), (9916.6, -17808.2), (9958.8, -17796.1)]; RP = 20.6
NUEVO = (9959., -17925.)
DIG = [(9741., -17737.), (9746., -17708.), (9766., -17728.)]; DOMO = (9753., -17757.); CUPULA = (9645., -17827.)
def _v(ojo, rumbo, incl, f, tam, **k):
    a, b = radians(rumbo), radians(incl); return dict(ojo=(ojo[0] - CX, ojo[1] - CY, ojo[2]), mira=(ojo[0] - CX + 100 * sin(a) * cos(b), ojo[1] - CY + 100 * cos(a) * cos(b), ojo[2] - 100 * sin(b)), f=f, tam=tam, **k)
VISTAS = {'dron': _v((9586.6, -17800.6, 66.7), 118.5, 29.2, 2 * degrees(atan2(385, 475)), (1155, 728)), 'reactores': _v((9774.7, -17901.6, 24.8), 11.2, 20., 2 * degrees(atan2(349, 459)), (1047, 699)), 'todo': _v((9640, -18140, 230), 27, 36, 60, (1280, 860))}
def espejo(k, v):
    """Sólo en las vistas: el cielo reflejado, para compararlas con la foto. En el horno no va, porque el reflejo cambia con la cámara: en el mapa lo hace el visor (agua 237)."""
    if '--vista' not in sys.argv or v != 237: return
    import bpy; t = bpy.data.materials[k].node_tree; o = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); a = o.inputs[0].links[0].from_socket; g, f, x = (t.nodes.new(q) for q in ('ShaderNodeBsdfGlossy', 'ShaderNodeFresnel', 'ShaderNodeMixShader')); g.inputs['Roughness'].default_value = .04; g.inputs['Color'].default_value = (1., 1., 1., 1.); f.inputs[0].default_value = 1.6; t.links.new(f.outputs[0], x.inputs[0]); t.links.new(a, x.inputs[1]); t.links.new(g.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
def licor(m):
    """El agua café de los reactores con su espuma: motas y vetas claras a lo largo de la pila, como en la foto 'reactores'; el dibujo de cada una es ruido."""
    lin = m.lin; r = m.Red('licor_a'); p = r.pos(); v = r.rango(r.ruido(r.escala(p, (.8, .5, 1.)), .3, 5., .6), .48, .57, 0., 1.); q = r.rango(r.ruido(r.escala(p, (1., .6, 1.)), .9, 4., .6), .56, .66, 0., .6); zona = r.rango(r.ruido(p, .07, 2.), .36, .58, .12, 1.)
    agua = r.mezcla(r.rango(r.ruido(p, .16, 3.), .35, .65, 0., 1.), lin('#5b5348'), lin('#756c5e')); r.fin(r.mezcla(r.op("MULTIPLY", r.op("MAXIMUM", v, q), zona), agua, lin('#cdc8bc'))); m.viva('licor_a', 238)
MUEVE = []   # el ruido del suelo va en coordenadas de la planta, para que los cuatro cuadros empaten
def campo(m, nombre, verde, gris):
    """Tierra, grava y pasto seco en un solo dibujo de ruido: cambia cuánto hay de cada uno, así una mancha se deshace en la otra. El reparto es dibujo; los tonos son de las fotos."""
    lin = m.lin; r = m.Red(nombre); q = r.n('Mapping', {'Vector': r.pos()}); MUEVE.append(q.inputs['Location']); p = q.outputs[0]; fino = r.ruido(p, 1.5, 5., .7)
    c = r.mezcla(r.rango(r.ruido(p, .05, 5., .6), .38, .62, 0., 1.), lin('#a8937a'), lin('#87735c'))
    c = r.mezcla(r.rango(r.ruido(r.escala(p, (1., 1., 3.)), .13, 6., .65), .60 - gris, .72 - gris, 0., .85), c, r.mezcla(fino, lin('#7b756d'), lin('#a19a8e')))
    c = r.mezcla(r.rango(r.ruido(r.escala(p, (-1., 1., 1.)), .10, 7., .68), .62 - verde, .74 - verde, 0., .9), c, r.mezcla(r.rango(fino, .35, .65, 0., 1.), lin('#7f7a4a'), lin('#a8986a')))
    return r.fin(r.por(c, r.rango(r.ruido(p, 5., 4.), .3, .7, .80, 1.18)))
def materiales(m):
    M.materiales(m); licor(m)
    m.liso('concreto_a', '#c4bfb2', '#aaa598', sucio=.4, veta=.3, mancha=.3); m.liso('digestor_a', '#d0ccc0', '#bab6a9', sucio=.4, veta=.45, mancha=.25); m.liso('ocre_a', '#d59a2c', '#bd8320', bump=0, sucio=.35, mancha=.25); m.liso('verde_a', '#2f8f4e', '#28804a', bump=0, sucio=.15)
    m.liso('turquesa_a', '#5fa39a', '#50918a', bump=0, sucio=.25); m.liso('tubo_a', '#3d6ea3', '#345f90', bump=0, sucio=.2); m.liso('domo_a', '#d9d5ca', '#c9c4b8', sucio=.3); m.liso('lona_a', '#6d7a72', '#87908a', sucio=.3, mancha=.5); m.liso('lona2_a', '#8d817b', '#a39892', sucio=.3, mancha=.5); m.liso('rojizo_a', '#9c4c3f', '#87402f', bump=0, sucio=.3, veta=.3); m.liso('arma_a', '#3f9f86', '#348a74', bump=0, sucio=.15); m.liso('arma2_a', '#b5aca6', '#a0968f', bump=0, sucio=.15)
    for k, a, b, v in (('agua1_a', '#252b2d', '#30383a', 237), ('agua2_a', '#2f2d28', '#3d3a33', 237), ('clara_a', '#6f8790', '#88a0a8', 237), ('verdosa_a', '#2e6b5e', '#3b7f70', 237)): m.agua(k, a, b); m.viva(k, v); espejo(k, v)
    m.liso('silo2_a', '#6b6a66', '#5c5b58', sucio=.3); m.pasto('huella_a', '#7d6b55', '#8f7b62'); campo(m, 'oscura_a', -.1, .5); campo(m, 'oscura1_a', 0., .16); campo(m, 'oscura2_a', 0., .08); m.liso('barda_a', '#cfc8b8', '#bbb3a2', sucio=.5, veta=.3); m.liso('luz_a', '#fff1d8', '#ffe9c6', bump=0, sucio=0, luz='#ffe2b0', brillo=1.4)
    campo(m, 'tierra_a', .02, 0.); campo(m, 'pasto_a', .22, 0.); campo(m, 'pasto1_a', .11, 0.); m.liso('grava_a', '#b3aca0', '#9b9489', sucio=.4)
def aro(h, r0, r1, z0, z1, mat, n=48, tapa=None): h.prisma(circulo(0, 0, r1, n), z0, z1, mat, tapa=tapa or mat, huecos=[circulo(0, 0, r0, n)])
def disco(h, r0, r1, z, mat, n=48):
    a, b = circulo(0, 0, r0, n), circulo(0, 0, r1, n); [h.tapa([a[i - 1], b[i - 1], b[i], a[i]], z, mat) for i in range(n)]
def clarificador(h, rumbo, agua, alto=1.5):
    """Muro bajo, canal de salida junto a la orilla, pozo al centro y un puente de lado a lado."""
    aro(h, R - .55, R, -1., alto, 'concreto_a', tapa='orilla_v'); aro(h, R - 2.5, R - 2.2, .4, 1.1, 'canal_v'); disco(h, R - 2.2, R - .55, .55, 'pozo_v'); disco(h, 0.01, R - 2.5, .8, agua)
    if rumbo is None: h.caja(-1.1, -1., .4, 1.1, 1., 2.3, 'oscuro_v'); return
    aro(h, 3., 3.25, .5, 1.25, 'canal_v', 20); h.torno([(.8, .4), (.8, 2.)], 'concreto_a', n=12)
    with h.en(0, 0, 0, rumbo):
        z = alto + .55; h.caja(-R - .8, -1., z - .15, R + .8, 1., z, 'canal_v')
        with h.fino(.4):
            for y in (-1., 1.):
                h.caja(-R - .8, y - .05, z + 1., R + .8, y + .05, z + 1.1, 'acero_v'); n = 18
                for i in range(n): a = -R + 2 * R * i / n; b = a + 2 * R / n; h.tubo([(a, y, z), ((a + b) / 2, y, z + 1.), (b, y, z)], .05, 'acero_v', n=3, tapas=False)
        h.caja(-1.1, -.8, z, 1.1, .8, z + .9, 'turquesa_a'); M.escalera(h, R + .8, z)
        for x in (-R * .55, R * .55): h.tubo([(x, 1., z), (x, 1., z + 4.2), (x, .2, z + 4.5)], .05, 'acero_v', n=4); h.caja(x - .3, -.25, z + 4.42, x + .3, .3, z + 4.54, 'luz_a')
def digestor(h, alto=20.):
    """Cilindro de concreto con ocho costillas, cono y corona con barandal; 10 m de radio, de su huella. Las costillas y la corona salen de la foto 'reactores'; su cuenta, contando las que se ven, unas ocho."""
    c = alto - 5.; h.torno([(10., -1.), (10., c)], 'digestor_a', n=36); h.torno([(10., c), (4., alto - .6)], 'digestor_a', n=36); aro(h, 3.6, 4., alto - .8, alto + 1.1, 'digestor_a', 24); disco(h, .01, 3.6, alto + .4, 'canal_v', 24)
    for i in range(8):
        with h.en(0, 0, 0, 45 * i + 11): h.caja(9.8, -.5, -1., 10.55, .5, c + .5, 'digestor_a')
        with h.en(0, 0, 0, 45 * i): h.caja(3.55, -.45, alto + 1.1, 4.05, .45, alto + 1.7, 'digestor_a')
    with h.en(0, 0, 0, 236):   # la escalera entre dos costillas, que sube por el cono
        for y in (-.85, .85):
            h.caja(9.8, y - .16, -1., 10.7, y + .16, c + .3, 'digestor_a'); h.plano([(10.3, y - .16, c + .3), (10.3, y + .16, c + .3), (4., y + .16, alto + .2), (4., y - .16, alto + .2)], 'digestor_a')
            for l in (-.16, .16): q = [(10.3, y + l, c - .4), (10.3, y + l, c + .3), (4., y + l, alto + .2), (4., y + l, alto - .9)]; h.plano(q if l < 0 else q[::-1], 'digestor_a')
        with h.fino(.4): [h.caja(10., -.7, z, 10.35, .7, z + .08, 'acero_v') for z in np.arange(.6, c, 1.5)]
    with h.fino(.4):
        q = [(3.8 * cos(k * pi / 6), 3.8 * sin(k * pi / 6)) for k in range(13)]; h.tubo([(x, y, alto + 2.6) for x, y in q], .05, 'acero_v', n=3, tapas=False); [h.tubo([(x, y, alto + 1.1), (x, y, alto + 2.6)], .05, 'acero_v', n=3, tapas=False) for x, y in q[:12]]
        h.tubo([(0, 0, alto), (0, 0, alto + 4.5)], .07, 'acero_v', n=4); h.torno([(.7, alto + .4), (.7, alto + 1.6), (0, alto + 1.8)], 'acero_v', n=10)
def reactor(h, w, l, alto, cruces, agua='licor_a', tubos=True):
    """Una pila: ancho w hacia el oriente de la planta, l hacia el sur; cruces: dónde van sus muros, del plano."""
    xs = [0, *cruces, w]; hu = [rect(a + .3, -l + .35, b - .3, -.35) for a, b in zip(xs, xs[1:])]; h.prisma(rect(0, -l, w, 0), -1., alto, 'concreto_a', tapa='orilla_v', huecos=hu)
    for k, q in enumerate(hu):
        (x0, y0), _, (x1, y1), _ = q; h.den *= 1.8; h.tapa(q, alto - .8, agua); h.den /= 1.8
    if tubos:
        for y in (-l * .5, ): h.tubo([(-1., y, alto + .9), (w * .62, y, alto + .9)], .3, 'tubo_a', n=8)
    M.baranda(h, (.2, -.2), (w - .2, -.2), alto, paso=4.); M.baranda(h, (.2, -l), (.2, 0), alto, paso=4.)
def cubierto(h, r, verde):
    """Primario con tapa: muro rojizo y armaduras paralelas encima, verdes en los dos del norte y grises en los del sur, como en las fotos de 2024. El satélite de 2026 los ve claros. Cuántas armaduras son es supuesto."""
    a, l = ('arma_a', 'lona_a') if verde else ('arma2_a', 'lona2_a'); aro(h, r - .4, r, -1., 3.4, 'rojizo_a', tapa='rojizo_a'); disco(h, .01, r - .4, 3., l, 36)
    with h.fino(.4), h.en(0, 0, 0, GIRO):
        for y in np.linspace(-r * .86, r * .86, 9):
            m = sqrt(r * r - y * y) - .3; n = max(3, round(2 * m / 3.4)); x = np.linspace(-m, m, n + 1); h.tubo([(-m, y, 4.7), (m, y, 4.7)], .13, a, n=4); h.caja(-m, y - .12, 3.3, m, y + .12, 3.5, a)
            for i in range(n): h.tubo([(x[i], y, 3.5 if i % 2 else 4.7), (x[i + 1], y, 4.7 if i % 2 else 3.5)], .09, a, n=3, tapas=False)
        for x in (-r * .5, 0., r * .5): h.tubo([(x, -r * .82, 4.7), (x, r * .82, 4.7)], .1, a, n=3)
def cupula(h):
    """El tanque con cúpula ocre; en la foto está en obra. No sabemos qué guarda. Aquí sin los andamios."""
    aro(h, 10.6, 11., -1., 11.5, 'digestor_a', 40); h.torno([(11., 11.5), (10.2, 12.2), (2.2, 16.2)], 'ocre_a', n=40); h.torno([(2.2, 16.2), (2.2, 16.9), (0, 17.1)], 'ocre_a', n=20)
    with h.fino(.4):
        for i in range(24): a = 2 * pi * i / 24; h.tubo([(11 * cos(a), 11 * sin(a), 11.6), (2.2 * cos(a), 2.2 * sin(a), 16.3)], .12, 'ocre_a', n=4)
def carcamo(h):
    """La pila honda con el tubo verde a lo largo y sus bombas; el orden y las medidas salen de la foto. Es más honda: aquí el agua va arriba del suelo para que el terreno no la tape."""
    a, b, c = np.array((9672., -17864.)), np.array((9634., -17872.)), np.array((9643., -17894.)); u = b - a; L = float(np.hypot(*u)); g = degrees(atan2(u[1], u[0])); w = 21.
    with en(h, *a, 0, g):
        h.prisma(rect(0, 0, L, w), -1., 2., 'concreto_a', tapa='orilla_v', huecos=[rect(.5, .5, L - .5, w * .55), rect(.5, w * .55 + .5, L - .5, w - .5)]); h.tapa(rect(.5, .5, L - .5, w * .55), .4, 'verdosa_a'); h.tapa(rect(.5, w * .55 + .5, L - .5, w - .5), 1.6, 'grava_a')
        h.tubo([(1., -1.7, 1.3), (L - 1., -1.7, 1.3)], .95, 'verde_a', n=14); [h.caja(x - .3, -2.6, -.5, x + .3, -.8, .6, 'concreto_a') for x in np.linspace(3, L - 3, 7)]
        h.repite(lambda: (h.torno([(.4, .4), (.4, 2.9), (.25, 3.4), (0, 3.4)], 'verde_a', n=10), h.tubo([(0, 0, 2.4), (0, -2.4, 2.1)], .28, 'verde_a', n=8)), [(x, .9, 0) for x in np.linspace(4, L - 4, 8)])
        M.baranda(h, (0, w), (L, w), 2., paso=3.5); M.baranda(h, (0, .2), (0, w), 2., paso=3.5)
# la huella 41 no va: en la foto de 2024 ahí está el cárcamo. Alturas supuestas; las que faltan son tanques, reactores o manchas que ya se modelan aparte
CASAS = {0: 8., 1: 5., 2: 4., 3: 4., 5: 3.5, 6: 3.5, 10: 6., 16: 5., 17: 4., 18: 5., 19: 4., 20: 7., 21: 4., 24: 4., 25: 4.5, 26: 5., 27: 5., 42: 4.5, 45: 3.5, 47: 6.}
def _nave(x, y, l, w, g=GIRO): c, q = cos(radians(g)), sin(radians(g)); return [(x + u * l / 2 * c - v * w / 2 * q, y + u * l / 2 * q + v * w / 2 * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
NUEVAS = ((_nave(9722.5, -17944., 14., 18.), 6.), (_nave(9631.3, -17905.5, 8., 20.), 4.5), (_nave(9660., -17970.5, 11., 13.), 4.))   # tres naves blancas, sólo de la foto
CAJAS = [(9694., -17933.7), (9680.6, -17937.), (9687., -17963.), (9701., -17959.)]; PLAZA = [(9676.8, -17898.), (9653.9, -17904.3), (9659., -17923.), (9684., -17918.)]
def modela(h):
    for (x, y), g, a in CLARIF:
        with en(h, x, y): clarificador(h, g, a, 1.5 if g is not None else 2.4)
    for i, (x, y) in enumerate(PRIM):
        with en(h, x, y): cubierto(h, RP, i < 2)
    with en(h, *NUEVO):   # el tanque del oriente: abierto y de agua clara en la foto y en el satélite
        aro(h, 24.4, 25., -1., 2., 'concreto_a', tapa='orilla_v'); disco(h, .01, 24.4, 1.2, 'clara_a')
        h.caja(-1.1, -1., 1., 1.1, 1., 2.8, 'oscuro_v')
    for x, y in DIG:
        with en(h, x, y): digestor(h)
    with en(h, *DOMO): h.torno([(8., -.5), (8., 2.)], 'concreto_a', n=30); h.torno([(8. * cos(t), 2. + 7. * sin(t)) for t in np.linspace(0, pi / 2, 9)], 'domo_a', n=30)
    with en(h, *CUPULA): cupula(h)
    with en(h, 9789.1, -17723.1, 0, GIRO):   # cuatro pilas, del plano; en medio, el pasillo de las tuberías
        for i, (y, l) in enumerate(((0, 44.), (-44., 44.), (-101., 44.), (-145., 44.))):
            with h.en(0, y): reactor(h, 70.3, l, 2.6, (42.6, 55.2))
        [h.tubo([(-3., y, 3.6), (68., y, 3.6)], .5, m, n=10) for y, m in ((-91., 'tubo_a'), (-94., 'tubo_a'), (-98., 'turquesa_a'))]; [h.caja(x - .2, -99., 0, x + .2, -90., 3., 'acero_v') for x in range(2, 68, 11)]
    with en(h, 9806., -17939., 0, GIRO):   # los reactores de 2024: lugar del satélite y la foto; las divisiones son supuestas
        for i in range(2):
            with h.en(0, -24. * i): reactor(h, 78., 24., 3., (26., 52.), 'clara_a' if i else 'licor_a', False)
    carcamo(h)
    for i, (x, y) in enumerate(((9748.5, -17935.6), (9750.3, -17941.9), (9739., -17934.8), (9742.9, -17943.))):   # cuatro silos, dos claros y dos oscuros
        with en(h, x, y): h.torno([(2.1, .8), (2.1, 12.6), (1.2, 13.8), (0, 14.)], 'silo2_a' if i % 2 == 0 else 'silo_v', n=18); [h.caja(1.5 * a - .15, 1.5 * b - .15, -.5, 1.5 * a + .15, 1.5 * b + .15, 1., 'acero_v') for a in (-1, 1) for b in (-1, 1)]
    # el tubo turquesa sobre postes que cruza entre los clarificadores
    t = [(9738., -17822.), (9775., -17823.5), (9812., -17812.)]; p = [(x - CX, y - CY, 3.4 + desnivel(x - CX, y - CY)) for x, y in t]; h.tubo(p, .6, 'turquesa_a', n=12)
    for (x0, y0, z0), (x1, y1, z1) in zip(p, p[1:]): [h.caja(x0 + (x1 - x0) * k - .2, y0 + (y1 - y0) * k - .2, -1, x0 + (x1 - x0) * k + .2, y0 + (y1 - y0) * k + .2, 2.9, 'acero_v') for k in (.1, .4, .7)]
    c = M.orden(loc(CAJAS)); m = np.mean(c, 0); u = lambda a, b: tuple(np.array(c[0]) + (np.array(c[1]) - c[0]) * a + (np.array(c[3]) - c[0]) * b)   # la fila de celdas de concreto junto a la nave
    h.prisma(c, -1., 1.4, 'concreto_a', tapa='orilla_v', huecos=[[u((i + .1) / 5, .06 + j * .48), u((i + .9) / 5, .06 + j * .48), u((i + .9) / 5, .46 + j * .48), u((i + .1) / 5, .46 + j * .48)] for i in range(5) for j in range(2)]); h.tapa(c, .4, 'pozo_v')
    h.prisma(M.orden(loc(PLAZA)), -.5, .5, 'concreto_a', tapa='orilla_v')
    for q, z in NUEVAS: M.casa(h, loc(q), z, mat='blanco_v', techo='lamina_v', franja=False)
    for i, z in CASAS.items(): M.casa(h, HU[i], z, techo='lamina_v', franja=z > 4)
    tuberias(h); alrededor(h)
def tubos(h, pts, d, mat, n=8): h.tubo([(x - CX, y - CY, z + desnivel(x - CX, y - CY)) for x, y, z in pts], d, mat, n=n)
def tuberias(h):
    """El tubo grueso de concreto que rodea los clarificadores y el nudo de tubos y válvulas entre ellos: lugar de la foto 'dron', unos 5 m; cada válvula es dibujo."""
    q = [(9742., -17790., 1.), (9739., -17803., 1.), (9739., -17826., 1.), (9727., -17846., 1.), (9708., -17849., 1.)]; tubos(h, q, .75, 'concreto_a', 10)
    with h.fino(1.2): [en_caja(h, x, y, .5, -.5, 1.9, 'concreto_a') for x, y, _ in q]
    with en(h, 9747., -17829., 0, 10, 1.25):
        for i in range(6):
            y = -4.5 + 1.8 * i; h.tubo([(-6., y, 1.1), (6., y, 1.1)], .32, 'turquesa_a' if i % 3 else 'tubo_a', n=7); x = -3. + 1.1 * i
            h.torno([(.5, .8), (.5, 1.5), (.12, 1.6), (.12, 2.2), (0, 2.2)], 'turquesa_a', x, y, n=8); h.torno([(.38, 2.2), (.38, 2.27), (0, 2.27)], 'rojo_v', x, y, n=8)
        for x in (-4., 4.): h.caja(x - .15, -5.4, 0, x + .15, 5.2, .75, 'acero_v'); h.caja(x - .15, -5.4, 2.7, x + .15, 5.2, 2.9, 'acero_v'); [h.caja(x - .1, y - .1, 0, x + .1, y + .1, 2.7, 'acero_v') for y in (-5.3, 5.1)]
    with en(h, 9756.6, -17844.8, 0, 20): h.caja(-1.6, -1., 0, 1.6, 1., 1.5, 'ocre_a')
    with en(h, 9694., -17905.5, 0, 12): h.caja(-2.2, -1.6, 0, 2.2, 1.6, 2.2, 'concreto_a')
def en_caja(h, x, y, m, z0, z1, mat):
    with en(h, x, y): h.caja(-m * .5, -m * 1.8, z0, m * .5, m * 1.8, z1, mat)
# la calle 2 de OpenStreetMap cruza lo que en la foto de 2024 ya es el cárcamo: ahí se corre unos 10 m al oriente, y se quita el tramo que en la foto es grava
CALLES = [c for i, c in enumerate(D['calles']) if i not in (2, 6, 7)]; CALLES += [[tuple(q) for q in D['calles'][2][:4]] + [(9677., -17857.), (9687., -17890.), (9689., -17914.)], [(9650., -17993.)] + [tuple(q) for q in D['calles'][2][11:]], [q for q in D['calles'][7] if q[0] > 9480]]
CAMINO = [(9606., -17835.), (9616., -17880.), (9640., -17965.), (9668., -18030.)]   # el camino negro de la foto
# la barda: al norte y al oriente, la orilla del predio en OpenStreetMap; al poniente va junto al camino negro, como en la foto. De qué es, su altura y los portones son supuestos
BARDA = [(9560., -17753.), (9943., -17559.), (10048., -18116.), (9999., -18134.), (9997., -18126.), (9722., -18234.), (9694., -18145.), (9659., -18034.), (9631., -17968.), (9607., -17882.), (9596., -17833.), (9560., -17753.)]
def cruce(a, b, c, d):
    r, q = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1]); k = r[0] * q[1] - r[1] * q[0]
    if abs(k) < 1e-9: return None
    t, u = ((c[0] - a[0]) * q[1] - (c[1] - a[1]) * q[0]) / k, ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / k; return t if 0 <= t <= 1 and 0 <= u <= 1 else None
def puntos(c, paso, lado, ini=12.):
    """Puntos cada tantos metros a un lado de un camino, con el rumbo que mira hacia él."""
    s_, q = ini, []
    for (a, b), (x, y) in zip(c, c[1:]):
        l = hypot(x - a, y - b)
        while s_ < l: k = s_ / l; u, v = (x - a) / l, (y - b) / l; q.append((a + k * (x - a) - v * lado, b + k * (y - b) + u * lado, degrees(atan2(u, -v)) + (180 if lado > 0 else 0))); s_ += paso
        s_ -= l
    return q
def libre(x, y, m=3.): return all(hypot(x - a, y - b) > R + m for (a, b), *_ in CLARIF) and all(hypot(x - a, y - b) > RP + m for a, b in PRIM) and hypot(x - NUEVO[0], y - NUEVO[1]) > 25 + m and all(hypot(x - a, y - b) > 10 + m for a, b in DIG) and hypot(x - CUPULA[0], y - CUPULA[1]) > 11 + m
# postes: los dos primeros se ven en la foto; los demás, cada 42 m junto a los caminos, así los dibujamos
POSTES = [(9670.9, -17976.5, 200.), (9712.9, -17961.9, 200.)] + [q for i, (c, l) in enumerate(((CAMINO, 5.6), (D['calles'][0][:14], -4.4), (CALLES[-3], 4.4), (CALLES[-2], 4.4), (D['calles'][8], 4.4))) for q in puntos(c, 42., l) if libre(*q[:2]) and 9570 < q[0] < 9990]
POSTES = [q for i, q in enumerate(POSTES) if all(hypot(q[0] - w[0], q[1] - w[1]) > 22 for w in POSTES[:i])]
def _luz(x, y, g, z=7.3): u, v = cos(radians(g)), sin(radians(g)); X, Y = x - CX, y - CY; k = desnivel(X, Y); return ((X + 1.5 * u, Y + 1.5 * v, k + z), (X + 2.2 * u, Y + 2.2 * v, k), (1., .86, .66), 1500, 140)
LUCES = [_luz(*q) for q in POSTES] + [((x - CX + d * R * .55 * cos(radians(g)), y - CY + d * R * .55 * sin(radians(g)), desnivel(x - CX, y - CY) + 6.3), (x - CX + d * R * .55 * cos(radians(g)), y - CY + d * R * .55 * sin(radians(g)), 0), (1., .86, .66), 700, 130) for (x, y), g, _ in CLARIF if g is not None for d in (-1, 1)]
GENTE = [(9664., -17909., 'blanco_v'), (9667., -17911.5, 'amarillo_v'), (9723., -17924., 'blanco_v'), (9791., -17826., 'amarillo_v'), (9637., -17905., 'blanco_v'), (9757., -17822., 'blanco_v')]
def alrededor(h):
    """Barda, portones, postes, una camioneta y seis trabajadores. La gente, los coches y los portones son dibujo."""
    for a, b in zip(BARDA, BARDA[1:]):
        L = hypot(b[0] - a[0], b[1] - a[1]); g = degrees(atan2(b[1] - a[1], b[0] - a[0])); cortes = sorted({round(t * L, 1) for c in CALLES for p, q in zip(c, c[1:]) for t in [cruce(a, b, p, q)] if t is not None}); lib, x = [], 0.
        for k in cortes: lib.append((x, k - 4.5)); x = k + 4.5
        lib.append((x, L)); at = lambda t: (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L)
        for u, v in lib:
            if v - u < .5: continue
            n = max(1, ceil((v - u) / 45.))
            for i in range(n):
                p, w = u + (v - u) * i / n, (v - u) / n
                with en(h, *at(p + w / 2), 0, g): h.caja(-w / 2, -.1, -1.4, w / 2, .1, 2.4, 'barda_a')
        for k in cortes:
            with en(h, *at(k), 0, g):
                [h.caja(x - .3, -.3, -1., x + .3, .3, 3., 'barda_a') for x in (-4.6, 4.6)]; h.caja(-4.3, .2, 2.0, 4.6, .28, 2.12, 'acero_v'); h.caja(-4.3, .2, .15, 4.6, .28, .27, 'acero_v')
                with h.fino(.4): [h.caja(x - .04, .2, .2, x + .04, .28, 2.1, 'acero_v') for x in np.linspace(-4.3, 4.6, 14)]
    for x, y, g in POSTES:
        with en(h, x, y, 0, g): M.poste(h)
    with en(h, 9627., -17890., 0, 254): M.camioneta(h)
    with en(h, 9704., -17742., 0, 28): M.coche(h, 'blanco_v')
    with en(h, 9709., -17739.5, 0, 28): M.coche(h, 'coche_v')
    for i, (x, y, c) in enumerate(GENTE):
        with en(h, x, y, .5 if i < 2 else 0, 70 * i): M.persona(h, c)
def terreno(s, dx=0, dy=0, llano=False):
    def via(c, w, z, mat):   # cada tramo a la altura del terreno, un poco más largo para cerrar las vueltas
        for i, ((a, b), (c_, d)) in enumerate(zip(c, c[1:])): l = hypot(c_ - a, d - b) or 1.; u, v = (c_ - a) / l, (d - b) / l; e = w * .3; k([(a - u * e + v * w / 2, b - v * e - u * w / 2), (c_ + u * e + v * w / 2, d + v * e - u * w / 2), (c_ + u * e - v * w / 2, d + v * e + u * w / 2), (a - u * e - v * w / 2, b - v * e + u * w / 2)], z + .0007 * i, mat)
    k = lambda q, z, mat: s.plano([(x + dx, y + dy, z + (0 if llano else desnivel(x, y))) for x, y in M.orden(q)], mat)
    z = np.random.default_rng(5); mz = lambda x, y, r, i, dz, mat: k(M.mancha(x - CX, y - CY, r, i), dz, mat)
    k(loc(BARDA[:-1]), .02, 'tierra_a')
    for i, q in enumerate(([(9680, -17770), (9782, -17745), (9835, -17905), (9700, -17915)], [(9875, -17715), (9950, -17715), (9985, -17880), (9920, -17880)], [(9790, -17650), (9880, -17610), (9890, -17695), (9790, -17715)])): o = np.mean(loc(q), 0); k([tuple(o + (np.array(w) - o) * 1.12) for w in loc(q)], .026 + .001 * i, 'pasto1_a'); k(loc(q), .03 + .001 * i, 'pasto_a')
    for i in range(70):   # pasto ralo y tierra: el reparto es dibujo
        x, y = 9600 + 390 * z.random(), -18060 + 440 * z.random(); mz(x, y, 3. + 8 * z.random() ** 2, 300 + i, .034 + .0002 * i, ('pasto1_a', 'tierra_a', 'oscura2_a', 'oscura1_a', 'pasto_a')[i % 5])
    for i, (x, y, t) in enumerate(((9655, -17885, 34), (9640, -17915, 24), (9625, -17860, 18), (9690, -17945, 20), (9668, -17945, 22))): [mz(x, y, t * f, 80 + i, .0475 + .0011 * j + .0002 * i, n) for j, (f, n) in enumerate(((1.3, 'oscura2_a'), (1.13, 'oscura1_a'), (1., 'oscura_a')))]   # grava gris de la foto
    ro = [[(9612, -17822), (9632, -17800), (9665, -17778), (9672, -17752)], [(9660, -17842), (9678, -17848), (9690, -17843), (9738, -17850), (9752, -17826), (9738, -17812)], [(9690, -17843), (9692, -17905), (9720, -17912), (9790, -17902)], [(9790, -17902), (9820, -17893), (9880, -17905), (9925, -17900)], [(9738, -17955), (9738, -17975), (9732, -18010), (9700, -18040)], [(9612, -17822), (9626, -17850), (9660, -17842)]]
    for i, c in enumerate(ro): via(loc(c), 5.2, .053 + .001 * i, 'tierra_a')
    for i, c in enumerate(ro):   # rodadas: por dónde se ven caminos de tierra en la foto; cada una es dibujo
        for j, d in enumerate((-.85, .85)): via([(x + d * .5, y + d) for x, y in loc(c)], .5, .061 + .0011 * i + .0002 * j, 'huella_a')
    for i, (x, y) in enumerate([c[0] for c in CLARIF] + PRIM + [NUEVO]): t = (R if i < 6 else RP if i < 10 else 25.) + 2.; k(circulo(x - CX, y - CY, t, 40), .07 + .001 * i, 'grava_a')
    for i, c in enumerate([CAMINO] + CALLES):
        w = 9. if i == 0 else 6.; c = loc(c); via(c, w + .5, .083 + .0004 * i, 'guarnicion'); via(c, w, .1 + .004 * i, 'asfalto_v')
        if i == 0:
            for x, y, g in puntos(c, 7., .001, 3.): u, v = sin(radians(g)), -cos(radians(g)); k([(x - u * 1.5 - v * .07, y - v * 1.5 + u * .07), (x + u * 1.5 - v * .07, y + v * 1.5 + u * .07), (x + u * 1.5 + v * .07, y + v * 1.5 - u * .07), (x - u * 1.5 + v * .07, y - v * 1.5 - u * .07)], .16, 'raya_v')
def suelo(s): s.plano([(x, y, desnivel(x, y) - .05) for x, y in rect(-420, -420, 420, 420)], 'banqueta'); terreno(s)
# los cinco árboles que se ven entre los tanques en las fotos (x, y, alto, especie); su alto es supuesto y los demás son los del mapa, del satélite
ARBOLES = D['arboles']
def vecinos(v):   # sólo en las vistas; en el mapa los siembra el visor
    for i, (x, y, a, e) in enumerate(ARBOLES):
        with en(v, x, y): v.arbolito(0, 0, a, ('follaje', 'follaje2', 'follaje3')[i % 3], i, .3 if e != 'cipres' else .16)
CUADROS = {f'ahogado_{n}': (9795. + 100 * a, -17845. + 100 * b) for n, a, b in (('no', -1, 1), ('ne', 1, 1), ('so', -1, -1), ('se', 1, -1))}
def _pinta(n):
    def f(e):
        x, y = e['centro']
        for q in MUEVE: q.default_value = (x - CX, y - CY, 0.)
        terreno(e['s'], CX - x, CY - y, True)
    x, y = CUADROS[n]; f.lamparas = [(a + 1.5 * cos(radians(g)) - x, b + 1.5 * sin(radians(g)) - y) for a, b, g in POSTES]; return f
for _n in CUADROS: globals()[f'suelo_{_n}'] = _pinta(_n)
CUADRO = 16.
def lejos(h):
    """De lejos: tanques, pilas, digestores y casas como volúmenes sencillos."""
    def tanque(r, alto, agua, n=16, anillo=0.):
        a, b = circulo(0, 0, r, n), circulo(0, 0, r - (anillo or 1.), n)
        for i in range(n): p, q = a[i - 1], a[i]; h.plano([(*p, -.8), (*q, -.8), (*q, alto), (*p, alto)], 'v'); h.plano([(*p, alto), (*q, alto), (*b[i], alto), (*b[i - 1], alto)], 'v')
        h.tapa(b, agua, 'v')
    def giro(perfil, n=12):
        for (r0, z0), (r1, z1) in zip(perfil, perfil[1:]):
            a, b = circulo(0, 0, r0, n), circulo(0, 0, max(r1, .3), n); [h.plano([(*a[i - 1], z0), (*a[i], z0), (*b[i], z1), (*b[i - 1], z1)], 'v') for i in range(n)]
    def bloque(c, alto, z=0.):
        c = M.orden(c)
        with h.en(0, 0, desnivel(*np.mean(c, 0)) + z): [h.plano([(*c[i - 1], -1), (*c[i], -1), (*c[i], alto), (*c[i - 1], alto)], 'v') for i in range(len(c))]; h.tapa(c, alto, 'v')
    for (x, y), g, _ in CLARIF:
        with en(h, x, y):
            tanque(R, 1.5 if g is not None else 2.4, .8, anillo=2.4)
            if g is not None:
                with h.en(0, 0, 0, g): h.caja(-R, -1., 1.9, R, 1., 2.1, 'v')
    for x, y in PRIM:
        with en(h, x, y): tanque(RP, 3.4, 3.4)
    with en(h, *NUEVO): tanque(25., 2., 1.2)
    for x, y in DIG:
        with en(h, x, y): giro([(10.2, -1.), (10.2, 15.), (4., 19.4), (4., 21.)]); h.tapa(circulo(0, 0, 4., 12), 21., 'v')
    with en(h, *DOMO): giro([(8., -.5), (8., 2.), (6.9, 5.5), (4., 8.), (0, 9.)], 12)
    with en(h, *CUPULA): giro([(11., -1.), (11., 11.5), (2.2, 16.5), (0, 17.)], 14)
    for x, y in ((9748.5, -17935.6), (9750.3, -17941.9), (9739., -17934.8), (9742.9, -17943.)):
        with en(h, x, y): giro([(2.1, .5), (2.1, 12.6), (0, 14.)], 6)
    def pila(w, l, alto, xs):
        q = [0, *xs, w]
        for a, b in (((0, -l), (w, -l)), ((w, -l), (w, 0)), ((w, 0), (0, 0)), ((0, 0), (0, -l))): h.plano([(*a, -1), (*b, -1), (*b, alto), (*a, alto)], 'v')
        for a, b in zip(q, q[1:]): h.tapa(rect(a, -l, b, 0), alto - .2, 'v')
    with en(h, 9789.1, -17723.1, 0, GIRO):
        for y in (0, -44., -101., -145.):
            with h.en(0, y): pila(70.3, 44., 2.6, (42.6, 55.2))
        for y in (-92.5, -98.): h.caja(-3., y - 1., 3., 68., y + 1., 4., 'v')
    with en(h, 9806., -17939., 0, GIRO):
        for y in (0, -24.):
            with h.en(0, y): pila(78., 24., 3., (26., 52.))
    bloque([(x - CX, y - CY) for x, y in ((9672., -17864.), (9634., -17872.), (9643., -17894.), (9676., -17883.))], 1.4); bloque(loc(CAJAS), 1.4); bloque(loc(PLAZA), .5)
    for q, z in NUEVAS: bloque(loc(q), z)
    for i, z in CASAS.items():
        if len(HU[i]) < 14: bloque(HU[i], z)
