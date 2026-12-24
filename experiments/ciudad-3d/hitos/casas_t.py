"""Casas de Tonalá: zócalo, muro con vanos hondos y enmarcados, rejas, balcones, toldos, cornisa, pretil, faroles y barro en la puerta. No hay foto de cada una: los lotes salen del satélite y las fachadas son dibujo."""
from math import atan2, cos, degrees, hypot, pi, radians, sin
import numpy as np
from kit import circulo, rect
def desnivel(dx, dy): return .01373 * dx - .00693 * dy   # el terreno de la plaza sube hacia el oriente: el plano que «hornea.py» le pone al pedazo «tonala»
def inclina(h): h.P = [(x, y, z + desnivel(x, y)) for x, y, z in h.P]   # lo que va pegado al piso sube con él
def ladera(s, mat, r=130): s.plano([(x, y, desnivel(x, y)) for x, y in ((-r, -r), (r, -r), (r, r), (-r, r))], mat)
def materiales(mt, s):   # los que comparten todas; s: el sufijo
    mt.liso('marco' + s, '#e9dfcb', '#dccfb6', mancha=.2, sucio=.4, veta=.2, bump=.08); mt.liso('piedra' + s, '#a39582', '#8c7f6e', mancha=.3, sucio=.5, veta=.3, bump=.15); mt.vidrio('vid' + s, '#2b3136', '#ffc27a', .75, .035, '#7a5a3c', .5); mt.liso('mad' + s, '#7d4f2e', '#6a4126', mancha=.2, veta=.45, bump=.12); mt.liso('fie' + s, '#262321', '#332e2a', bump=0, sucio=.2); mt.piedra('cor' + s, '#a9aba6', '#9c9e99', '#6f716e', .11, 6., .012, .15, .2, .5, .05, .1)
    mt.liso('far' + s, '#f3ead2', luz='#ffd592', brillo=5.); mt.liso('barro' + s, '#b8603c', '#a24e2f', mancha=.3, bump=.05, sucio=.3); mt.liso('barro2' + s, '#d9a878', '#c98f60', mancha=.3, bump=.05, sucio=.3); mt.hojas('mata' + s, '#3f6b34', '#6c9444', '#8fae55'); mt.liso('flor' + s, '#c8357d', '#e0689f', grano=.4, bump=0); mt.liso('azo' + s, '#b77258', '#a5624a', mancha=.4, sucio=.5); mt.liso('hondo' + s, '#2a231d', '#1e1915', luz='#ffc981', brillo=.45); mt.piedra('teja' + s, '#bb6444', '#a65236', '#7c3d29', .3, .22, .03, .3, .2, .4, .2, .3)
def olla(h, x, y, z, r, a, m, t=0, n=7):
    P = ([(.55, 0), (.95, .35), (.92, .68), (.55, .9), (.62, 1.), (.4, .97)], [(.5, 0), (.8, .75), (.98, .95), (.98, 1.), (.8, .97)], [(.45, 0), (.97, .35), (.4, .8), (.45, 1.), (.28, .97)])[t % 3]; n = min(n, 7) if r < .35 else n; h.torno([(p * r, q * a) for p, q in P], m, x, y, z, n=n)
def planta(h, x, y, z, r, m, az, flor=None):
    for _ in range(3): h.bulto(x + az.uniform(-.4, .4) * r, y + az.uniform(-.3, .3) * r, z + r * az.uniform(.5, 1.1), r * az.uniform(.6, .9), r * az.uniform(.6, .9), r * az.uniform(.6, .9), m, 7, 4)
    if flor: [h.bulto(x + r * az.uniform(-1, 1), y - r * az.uniform(.2, .8), z + r * az.uniform(.7, 1.6), .06, .06, .05, flor, 5, 3) for _ in range(6)]
def farol(h, z, s):
    h.tubo([(0, 0, z - .35), (0, -.18, z - .3), (0, -.42, z), (0, -.5, z + .02)], .018, 'fie' + s, 4)
    with h.en(0, -.5, z - .48): h.torno([(.03, 0), (.09, .06), (.14, .34)], 'far' + s, n=6, suave=False); h.torno([(.18, .34), (.14, .39), (.02, .52)], 'fie' + s, n=6, suave=False)
def reja(h, w, z0, z1, s):   # jaula de ventana, con su repisa y su remate
    m = 'fie' + s; k = max(4, round(w / .17)); h.caja(-w / 2 - .06, -.3, z0 - .14, w / 2 + .06, 0, z0 - .02, 'piedra' + s, base='piedra' + s); h.caja(-w / 2 - .06, -.28, z1 + .02, w / 2 + .06, 0, z1 + .1, 'piedra' + s, base='piedra' + s)
    for j in range(k + 1): x = -w / 2 + w * j / k; h.caja(x - .01, -.24, z0 - .02, x + .01, -.22, z1 + .02, m)
    for z in (z0 + .08, (z0 + z1) / 2, z1 - .12): h.caja(-w / 2, -.245, z, w / 2, -.215, z + .025, m, base=m); [h.caja(x - .01, -.22, z, x + .01, 0, z + .025, m) for x in (-w / 2, w / 2)]
def balcon(h, w, z, s, sale=.7):
    m = 'fie' + s; h.barrido([(-w / 2, .02), (-w / 2, -sale), (w / 2, -sale), (w / 2, .02)], [(-.45, z - .36), (-.2, z - .32), (-.12, z - .2), (0, z - .14), (.03, z - .12), (.03, z - .02), (0, z)], 'piedra' + s, cerrado=False); h.tapa(rect(-w / 2, -sale, w / 2, 0), z, 'piedra' + s); q = [(-w / 2 + .03, 0), (-w / 2 + .03, -sale + .04), (w / 2 - .03, -sale + .04), (w / 2 - .03, 0)]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = hypot(x1 - x0, y1 - y0); k = max(3, round(L / .13))
        with h.en(x0, y0, z, degrees(atan2(y1 - y0, x1 - x0))): [h.caja(0, -.014, a, L, .014, a + .03, m, base=m) for a in (.08, .5, .98)]; h.repite(lambda: h.caja(-.008, -.008, .08, .008, .008, 1., m), [((j + .5) * L / k, 0, 0) for j in range(k)])
def toldo(h, w, z, mat, s, sale=1.25, cae=.55, filo=None):
    n = max(6, round(w / .32)); xs = [-w / 2 + w * j / n for j in range(n + 1)]; a = [[(x, -sale, z - cae) for x in xs], [(x, 0, z) for x in xs]]; h.malla(a, mat, suave=False); h.malla([[(x, y, q - .015) for x, y, q in f] for f in a[::-1]], mat, suave=False)
    for j in range(n):   # la orilla en ondas
        x0, x1 = xs[j], xs[j + 1]; c = [(x0, z - cae)] + [(x0 + (x1 - x0) * (.5 - .5 * cos(pi * k / 4)), z - cae - .12 - .11 * sin(pi * k / 4)) for k in range(5)] + [(x1, z - cae)]; m = filo if filo and j % 2 else mat; h.plano([(x, -sale, q) for x, q in c], m); h.plano([(x, -sale + .012, q) for x, q in c[::-1]], m)
    for e in (-1, 1): h.plano([(e * w / 2, -sale, z - cae), (e * w / 2, 0, z), (e * w / 2, 0, z - cae)][::-e], mat); h.tubo([(e * w / 2, 0, z - cae), (e * w / 2, -sale, z - cae)], .014, 'fie' + s, 4)
W = dict(v=1.1, b=1.05, p=1.25, P=2.3, c=2.5, a=1.9, o=.8, _=1.)
def muro(h, a, b, z0, z1, pisos, M, s, az):
    """Un lado: pisos = lista de (letras, z del piso, alto libre). v ventana con reja, b balcón, p puerta, P portón, c local con cortina y toldo, a arco hondo, o ojo, _ paño liso con su farol."""
    L = hypot(b[0] - a[0], b[1] - a[1]); van, hace = [], []; mk = 'marco' + s if not M.get('piedra') else 'piedra' + s; vid = 'vid' + s; mad = M.get('madera', 'mad' + s)
    for letras, z, al in pisos:
        T = [W[c] for c in letras]; hu = (L - sum(T)) / (len(T) + 1)
        if hu < .25: letras = letras[:max(1, int(L // 2.6))]; T = [W[c] for c in letras]; hu = (L - sum(T)) / (len(T) + 1)
        u = 0
        for c, w in zip(letras, T):
            u += hu + w / 2; k = u; q = dict(tipo='rect', u=k, w=w, prof=.24, jamba=mk, marco=(.17, .07, mk))
            if c == 'v': van.append({**q, 'z': z + .95, 'h': al * .52, 'fondo': vid}); hace.append((k, lambda z=z, w=w, al=al: reja(h, w, z + .95, z + .95 + al * .52, s)))
            elif c == 'b': van.append({**q, 'z': z + .02, 'h': min(2.35, al * .74), 'fondo': vid}); hace.append((k, lambda z=z, w=w, al=al: (balcon(h, w + .8, z, s), h.caja(-w / 2 - .3, -.14, z + min(2.35, al * .74) + .24, w / 2 + .3, 0, z + min(2.35, al * .74) + .36, mk, base=mk), planta(h, w * .5, -.5, z + .02, .2, 'mata' + s, az, 'flor' + s))))
            elif c in 'pP': van.append({**q, 'z': z + .02, 'h': min(2.75, al * .74), 'fondo': mad, 'hojas': 2 if c == 'p' else 4, 'filas': 3, 'marco': (.24, .1, 'piedra' + s)}); hace.append((k, lambda z=z, w=w, al=al: (h.cornisa([(-w / 2 - .34, 0), (w / 2 + .34, 0)], z + min(2.75, al * .74) + .26, .2, .2, 'piedra' + s, False), h.caja(-w / 2 - .3, -.32, -.6, w / 2 + .3, 0, z + .02, 'piedra' + s))))
            elif c == 'c': van.append({**q, 'z': z + .02, 'h': min(2.7, al * .72), 'fondo': 'hondo' + s if az.random() < .65 else 'cor' + s, 'prof': .35}); m = M['toldos'][int(az.integers(len(M['toldos'])))]; hace.append((k, lambda z=z, w=w, al=al, m=m: (toldo(h, w + .5, z + min(2.7, al * .72) + .5, m, s), barro(h, w, s, az))))
            elif c == 'a': van.append({**q, 'tipo': 'arco', 'z': z + .02, 'h': min(3.2, al * .85), 'fondo': 'hondo' + s, 'prof': .6, 'marco': (.22, .08, 'piedra' + s)})
            elif c == 'o': van.append({**q, 'tipo': 'circulo', 'z': z + al * .55, 'w': .8, 'h': .8, 'fondo': vid})
            else: hace.append((k, lambda z=z, al=al: farol(h, z + min(2.8, al * .8), s)))
            u += w / 2 + 0
    h.muro(a, b, z0, z1, M['muro'], van)
    with h.en(a[0], a[1], 0, degrees(atan2(b[1] - a[1], b[0] - a[0]))):
        for k, f in hace:
            with h.en(k, 0): f()
        g = [(x - q['w'] / 2 - .24, x + q['w'] / 2 + .24) for q in van if q['z'] < .5 and q['tipo'] != 'circulo' for x in (q['u'],)]; e = [0] + [t for p in sorted(g) for t in p] + [L]
        for x0, x1 in zip(e[::2], e[1::2]):   # guardapolvo pintado y zócalo de piedra
            if x1 - x0 < .1: continue
            h.barrido([(x0, 0), (x1, 0)], [(.07, z0), (.07, .42), (.03, .47), (.012, .48), (.012, 1.12), (0, 1.13)], M['zoc'], cerrado=False)
def barro(h, w, s, az):   # lo que se vende a la puerta: ollas, macetas y platos de barro
    for lado in (-1, 1):
        x = lado * (w / 2 - .1)
        for k in range(4): r = az.uniform(.14, .27); olla(h, x + az.uniform(-.35, .35), -.35 - .22 * k * az.uniform(.7, 1.1), 0, r, r * az.uniform(1.4, 2.3), ('barro', 'barro2')[int(az.integers(2))] + s, int(az.integers(3)), 8)
def remate(h, c, z, M, s, tipo, abiertos):
    mk = M.get('corona', 'marco' + s); P = [(0, z - .34), (.05, z - .32), (.05, z - .24), (.12, z - .16), (.2, z - .1), (.2, z + .02), (.0, z + .05)]; h.barrido(c, P, mk); a = M.get('pretil', .75)
    h.barrido(c, [(0, z), (0, z + a), (.05, z + a + .02), (.05, z + a + .12), (-.27, z + a + .12), (-.27, z + a), (-.22, z + a), (-.22, z)], M['muro']); h.barrido(c, [(.055, z + a + .02), (.055, z + a + .125), (-.275, z + a + .125)], mk)
    for i in abiertos:
        p, q = c[i], c[(i + 1) % len(c)]; L = hypot(q[0] - p[0], q[1] - p[1])
        with h.en(p[0], p[1], z, degrees(atan2(q[1] - p[1], q[0] - p[0]))):
            if tipo == 'jarrones': k = max(1, round(L / 3.4)); h.repite(lambda: (h.caja(-.2, -.07, 0, .2, .3, a + .2, mk), olla(h, 0, .11, a + .2, .17, .5, 'barro' + s, 0, 9)), [(.25 + (L - .5) * j / k, 0, 0) for j in range(k + 1)])
            elif tipo == 'ondas':
                n = 40; m = max(1, round(L / 3.6)); f = [(L * j / n, a + .12 + .42 * abs(sin(pi * m * j / n)) ** 1.3) for j in range(n + 1)]; h.losa([(0, a), (L, a)] + f[::-1], 0, .24, M['muro']); h.malla([[(x, -.05, t) for x, t in f], [(x, -.05, t + .07) for x, t in f], [(x, .29, t + .07) for x, t in f]], mk)
            elif tipo == 'teja': h.malla([[(0, -.5, -.02), (L, -.5, -.02)], [(0, .06, .42), (L, .06, .42)]], 'teja' + s, suave=False); h.caja(0, -.5, -.09, L, .02, -.03, 'mad' + s, base='mad' + s); k = round(L / .5); h.repite(lambda: h.caja(-.05, -.44, -.18, .05, 0, -.08, 'mad' + s, base='mad' + s), [((j + .5) * L / k, 0, 0) for j in range(k)])
def casa(h, c, lados, M, s, pisos=1, alto=4.6, alto2=3.6, corona='jarrones', azotea=True, semilla=1):
    """c: contorno (contra el reloj); lados: por orilla, 'abajo/arriba' con las letras de «muro», o None si es pared colindante."""
    az = np.random.default_rng(semilla); z = alto + (alto2 if pisos > 1 else 0); ab = [i for i, l in enumerate(lados) if l]
    for i, l in enumerate(lados):
        a, b = c[i], c[(i + 1) % len(c)]
        if not l:
            with h.fino(.4): h.muro(a, b, -2, z, M['muro'])
            continue
        q = l.split('/'); muro(h, a, b, -2, z, [(q[0], 0, alto)] + ([(q[1], alto, alto2)] if pisos > 1 else []), M, s, az)
        if pisos > 1:
            L = hypot(b[0] - a[0], b[1] - a[1])
            with h.en(a[0], a[1], alto, degrees(atan2(b[1] - a[1], b[0] - a[0]))): h.barrido([(0, 0), (L, 0)], [(0, -.22), (.07, -.2), (.07, -.1), (.11, -.06), (.11, 0), (0, .02)], M.get('corona', 'marco' + s), cerrado=False)
    remate(h, c, z, M, s, corona, ab)
    with h.fino(.45): h.tapa(c, z + .06, 'azo' + s)
    if azotea:   # tinaco, cuarto de la escalera y un tendedero de macetas
        x, y = np.mean(c, 0); x += az.uniform(-1.5, 1.5); y += az.uniform(-1, 1)
        with h.en(x, y, z, az.uniform(-4, 4)): h.caja(-1.3, -1.3, 0, 1.3, 1.3, 2.3, M['muro'], 'azo' + s); h.caja(-1.42, -1.42, 2.3, 1.42, 1.42, 2.44, 'marco' + s); h.caja(-.45, -1.33, .05, .45, -1.29, 2., 'mad' + s); h.torno([(.5, 0), (.52, .1), (.52, .85), (.4, 1.), (.16, 1.08), (.16, 1.16), (0, 1.18)], 'fie' + s, .3, .3, 2.44, n=12)
