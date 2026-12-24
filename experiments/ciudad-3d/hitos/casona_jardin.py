"""Los jardines de las casonas: banqueta propia, verja con su portón, bardas, andadores, setos, cuadros de flores, fuentes, bancas y faroles.
Todo sigue el terreno (Casona.suelto): el visor le suma a cada punto la altura del suelo. En cada lote la calle queda hacia -y."""
from casona_kit import *
from math import floor
mat('hilada', '#cfc2ab', '#beb098', '#a39479', 'surcos', 1.6, .35); mat('losa', '#cfc3ad', '#bdb099', '#8b7f6c', 'cuadro', 2.4, .6); mat('piedra_b', '#b9a78c', '#96836b', '#6f604d', 'mampuesto', 1.3, .7); mat('teja_b', '#cf6d47', '#b0533a', '#7a3527', 'teja', (.96, 1.36), 1.); mat('maguey', '#86aa9b', '#a7c4b0', rel=.1); mat('hierba', '#6f9c45', '#88b356', '#4f7d35', 'pasto', 1.5, .8)
follaje('f_rosa', 'rosal', '#35692f', '#7fae50', '#f0849c'); follaje('f_blanca', 'rosal', '#35692f', '#7fae50', '#fbf3e4'); follaje('f_amarilla', 'florida', '#35692f', '#86b552', '#f6c22f'); follaje('f_zacate', 'mechon', '#5d8f3c', '#b2cc6a', '#e9d9a4'); follaje('f_helecho', 'palma', '#3f7f3a', '#8fbf57')
azar_ = lambda *q: np.random.default_rng(int(abs(sum(v * k for v, k in zip(q, (91.7, 53.3, 17.9, 7.1)))) * 100) % 2 ** 31)

# ---- suelo ----
def recorta(c, eje, v, lado):
    """La parte de un polígono de un lado de la recta x = v (eje 0) o y = v (eje 1)."""
    r = []
    for a, b in zip([*c[-1:], *c[:-1]], c):
        p, q = (a[eje] - v) * lado, (b[eje] - v) * lado
        if (p >= 0) != (q >= 0): t = p / (p - q); r.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        if q >= 0: r.append(b)
    return r
def manto(h, c, mat, z=.03, paso=4., den=.45, g=0., nivel=1):
    """Una superficie que sigue el terreno: pasto, andador, losas. g: el giro del dibujo."""
    X, Y = [p[0] for p in c], [p[1] for p in c]; k, q = cos(radians(g)), sin(radians(g))
    with h.nivel(nivel), h.suelto(), h.fino(den):
        im = h._m(mat); ca = h.carta()
        for i in range(floor(min(X) / paso), ceil(max(X) / paso)):
            f = recorta(recorta(c, 0, i * paso, 1), 0, (i + 1) * paso, -1)
            for j in range(floor(min(Y) / paso), ceil(max(Y) / paso)):
                t = recorta(recorta(f, 1, j * paso, 1), 1, (j + 1) * paso, -1) if len(f) > 2 else []; t = [p for a, p in enumerate(t) if hypot(p[0] - t[a - 1][0], p[1] - t[a - 1][1]) > 1e-4]
                if len(t) < 3 or abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(t, t[1:] + t[:1]))) < 2e-3: continue
                ix = [h.v((x, y, z), (0, 0, 1), (x, y), (x * k + y * q, y * k - x * q), ca) for x, y in t]
                for a, b, d in tessellate_polygon([[Vector((*p, 0)) for p in t]]): s = (t[b][0] - t[a][0]) * (t[d][1] - t[a][1]) - (t[b][1] - t[a][1]) * (t[d][0] - t[a][0]); abs(s) > 1e-6 and h.f((ix[a], ix[b], ix[d]) if s > 0 else (ix[a], ix[d], ix[b]), im)
def parte(c, cerrado=False, paso=4.):
    """La misma línea con puntos cada tanto, para que siga el terreno."""
    r = []
    for a, b in zip(c, [*c[1:], *(c[:1] if cerrado else ())]): n = max(1, ceil(hypot(b[0] - a[0], b[1] - a[1]) / paso)); r += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return r if cerrado else r + [c[-1]]
def orilla(h, c, mat='cantera', an=.14, alto=.09, cerrado=True):
    """Guarnición de un andador o de un cuadro."""
    with h.suelto(): h.barrido(parte(c, cerrado), [(an / 2, -.05), (an / 2, alto - .02), (an / 2 - .02, alto), (.02 - an / 2, alto), (-an / 2, alto - .02), (-an / 2, -.05)], mat, cerrado)
def ruta(pts, an):
    """El contorno de un andador de ancho an a lo largo de una línea."""
    p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]; n = np.c_[-d[:, 1], d[:, 0]] * an / 2; return [tuple(q) for q in p - n] + [tuple(q) for q in (p + n)[::-1]]

# ---- verde ----
def flecos(h, lugares, mat='f_ramita', e=.30, nivel=3):
    """Ramitas sueltas que le quitan lo cuadrado a un seto. lugares: (x, y, z, hacia dónde mira y, si acaso, qué tan hacia arriba)."""
    with h.nivel(nivel):
        for x, y, z, g, *sube in lugares:
            az = azar_(x, y, z); a = radians(g + az.normal() * 25); i = radians((sube[0] if sube else 38) + az.normal() * 14); n = Vector((cos(a) * cos(i), sin(a) * cos(i), sin(i))); u = Vector((-sin(a), cos(a), 0)); w = n.cross(u); r = az.random() * 6.3; k = e * (.8 + .45 * az.random()) * .707; O = Vector((x, y, z)) + n * (.02 + .05 * az.random()); h.lamina([O + (u * cos(r + t * pi / 2) + w * sin(r + t * pi / 2)) * k for t in range(4)], mat, [(0, 0), (1, 0), (1, 1), (0, 1)], .3)
def seto(h, c, alto=.6, mat='seto', fleco='f_ramita', cada=.25, z=0., e=.25):
    """Seto recortado sobre un contorno (contra el reloj)."""
    c = parte(c, True, 3.2)
    with h.suelto():
        h.barrido(c, [(0, z - .05), (.02, z + alto * .5), (0, z + alto - .06), (-.05, z + alto)], mat); h.tapa([(x, y) for x, y in _mete(c, .05)], z + alto, mat)
        if fleco:
            q = []
            for a, b in zip(c, c[1:] + c[:1]):
                L = hypot(b[0] - a[0], b[1] - a[1]); g = atan2(a[0] - b[0], b[1] - a[1]) * 180 / pi
                for cu, zz, inc in ((cada, alto - .075, 30), (cada * 1.7, alto * .62, 14), (cada * 2.1, alto * .30, 8)):
                    n = max(1, round(L / cu)); az = azar_(a[0], a[1], zz); q += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z + zz + az.normal() * .03, g, inc) for t in [(i + .5 + az.normal() * .18) / n for i in range(n)]]
            flecos(h, q, fleco, e)
def _mete(c, d):
    r = []
    for i in range(len(c)): a, b, e = Vector(c[i - 1]), Vector(c[i]), Vector(c[(i + 1) % len(c)]); u, w = (b - a).normalized(), (e - b).normalized(); n, m = Vector((-u.y, u.x)), Vector((-w.y, w.x)); r.append(tuple(b + (n + m) * d / max(.3, 1 + n.dot(m))))
    return r
def lineal(pts, an, alto, h, **k): seto(h, ruta(pts, an), alto, **k)
def ramo(h, x, y, z, r, mat, n=14, alto=1.):
    """La copa de una maceta: racimos sobre media bola, con lo verde por dentro."""
    with h.nivel(2): h.torno([(r * .34, z - r * .12), (r * .80, z + r * .22 * alto), (r * .60, z + r * .72 * alto), (0, z + r * .90 * alto)], 'seto', x, y, 0, n=8, filo=180)
    flecos(h, [(x + r * .82 * cos(a) * cos(t), y + r * .82 * sin(a) * cos(t), z + r * .80 * alto * sin(t) + .02, a * 180 / pi, t * 180 / pi) for i in range(n) for a, t in ((i * 2.4, radians(4 + 78 * (i + .5) / n)),)], mat, r * 1.05, 2)
def bola(h, x, y, r, z=0., mat='seto'):
    with h.suelto(x, y):
        with h.nivel(1): h.torno([(r * sin(pi * (i + .6) / 7.2), z + r - r * cos(pi * (i + .6) / 7.2)) for i in range(7)] + [(0, z + 2 * r)], mat, x, y, 0, n=12, filo=180)
        flecos(h, [(x + r * cos(a) * cos(t), y + r * sin(a) * cos(t), z + r + r * sin(t), a * 180 / pi) for i in range(26) for a, t in ((i * 2.4, -.5 + 1.7 * (i + .5) / 26),)], e=r * .55)
def cono(h, x, y, r, alto, z=0., mat='seto'):
    with h.suelto(x, y): h.torno([(r * .82, z), (r, z + .10), (r * .97, z + alto * .16), (r * .10, z + alto * .97), (0, z + alto)], mat, x, y, 0, n=12, filo=50); flecos(h, [(x + r * (1 - t) * cos(i * 2.4), y + r * (1 - t) * sin(i * 2.4), z + .1 + alto * .92 * t, i * 137.5) for i in range(22) for t in ((i + .4) / 24,)], e=.24)
def dentro(p, c):
    r = False
    for a, b in zip(c, c[1:] + c[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: r = not r
    return r
def flores(h, c, mats, paso=.55, w=.62, alto=None, z=.04, semilla=1, orden=False):
    """Llena un contorno de matas; mats: una o varias, repartidas en manchones."""
    mats = [mats] if isinstance(mats, str) else mats; az = np.random.default_rng(semilla); X, Y = [p[0] for p in c], [p[1] for p in c]; k = 0
    for j in range(int((max(Y) - min(Y)) / paso) + 1):
        for i in range(int((max(X) - min(X)) / paso) + 2):
            x = min(X) + (i + .5 * (j % 2)) * paso + (0 if orden else az.normal() * paso * .14); y = min(Y) + (j + .5) * paso + (0 if orden else az.normal() * paso * .14)
            if not dentro((x, y), c): continue
            m = mats[int((sin(x * .9 + semilla) + sin(y * 1.1 + semilla * 2.) + 2) / 4 * len(mats) * .999)] if not orden else mats[(i + j) % len(mats)]; q = w * (.82 + .36 * az.random())
            with h.suelto(round(x / 1.5) * 1.5, round(y / 1.5) * 1.5): h.mata(x, y, z, q, m, 2, (alto or w) * (.85 + .3 * az.random()))
            k += 1
    return k
def cuadro(h, c, mats, seto_=.32, an=.30, **k):
    """Cuadro de flores con su orilla de boj."""
    manto(h, c, 'tierra', .05, den=.3)
    if seto_:
        d = _mete(c, an); im = parte(c, True, 3.2); de = _mete(im, an)
        with h.suelto(): h.barrido(im, [(0, -.05), (0, seto_ - .05), (-.04, seto_), (.04 - an, seto_), (-an, seto_ - .05), (-an, .02)], 'seto')
        q = []
        for a, b in zip(im, im[1:] + im[:1]): L = hypot(b[0] - a[0], b[1] - a[1]); n = round(L / .36); g = atan2(a[0] - b[0], b[1] - a[1]) * 180 / pi; q += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, seto_ - .03, g) for t in [(i + .5) / n for i in range(n)]]
        with h.suelto(): flecos(h, q, e=.22)
        c = _mete(c, an + .12)
    return flores(h, c, mats, **k)
def maguey(h, x, y, r=.7, n=15, z=0., mat='maguey'):
    """Roseta de pencas gruesas."""
    with h.suelto(x, y), h.nivel(2):
        for i in range(n):
            a = i * 2.39996; t = (i + .5) / n; e = radians(12 + 70 * t); l = r * (1.05 - .30 * t); w = r * .15; c, s = cos(a), sin(a); F = []
            for u, q in ((0, .55), (.35, 1.), (.75, .7), (1., .02)): d = l * u * cos(e) * (1 - .12 * u); k = z + .04 + l * u * sin(e) - .10 * l * u * u * (1 - t); F.append([(x + c * d - s * w * q * m, y + s * d + c * w * q * m, k + abs(m) * w * q * .45) for m in (-1, 0, 1)])
            h.malla(F[::-1], mat, suave=False)
def follaje_en(h, a, b, pts, mat='f_bugambilia', **k):
    """Enredadera sobre el muro a-b; pts: (x, z, radio)."""
    with h.cara(a, b): h.enredadera(pts, mat, **k)

# ---- verjas, bardas y portones ----
def pilar(h, x, y, alto, w=.5, mat='cantera', remate='bola', base=True, dado=None, farol='fierro_n', tablero=True):
    with h.suelto(x, y):
        a = w / 2; r = rect(x - a, y - a, x + a, y + a); h.barrido(r, [(.05, -.6), (.05, .26), (0, .32), (0, alto - .30)], dado or ('hilada' if mat == 'cantera' and w > .4 else mat), tapas=False)
        h.barrido(r, [(0, alto - .30), (.03, alto - .28), (.03, alto - .22), (0, alto - .20), (0, alto - .10), (.04, alto - .08), (.09, alto - .02), (.09, alto + .05), (.02, alto + .08)], mat); h.tapa(r, alto + .08, mat)
        if tablero and w > .4:
            for p, q in zip(r, r[1:] + r[:1]):
                with h.cara(p, q): h.tablero(.09, .45, w - .09, alto - .40, mat if not dado else dado, 0, .025, .03)
        z = alto + .08
        if remate == 'bola': h.torno([(a * .62, 0), (a * .62, .04), (a * .34, .08), (a * .34, .11)], mat, x, y, z, n=8); h.bola(x, y, z + .10, a * .66, mat, 9, 5)
        elif remate == 'copa': h.jarron(x, y, z, .62, mat, 10); ramo(h, x, y, z + .56, .30, 'f_geranio', 10)
        elif remate == 'maceta': h.maceta(x, y, z, a * .85, .34, 'barro', 'f_geranio', 1.1)
        elif remate == 'piramide': h.remate(x, y, z, w * .72, .85, mat)
        elif remate == 'farol': h.torno([(a * .5, 0), (a * .5, .03), (.03, .08), (.025, .22)], farol, x, y, z, n=6); h.farolillo(x, y, z + .20, .58, farol, fuerza=1.3)
def tramo(h, a, b, dibujo, fierro, base=.55, alto=1.65, mat='piedra_b', coronas='cantera', doble=True):
    """Un claro de verja entre dos pilares: murete, dos soleras y la herrería."""
    L = hypot(b[0] - a[0], b[1] - a[1]); w, hh, _ = he.celda(MATS[dibujo]['capa']); k = max(1, round(L / w * hh / alto)); c = parte([a, b], False, 5.)
    with h.suelto():
        h.barrido(c, [(.17, -.6), (.17, base - .10)], mat, False, tapas=False); h.barrido(c[::-1], [(.17, -.6), (.17, base - .10)], mat, False, tapas=False); h.barrido(c, [(.17, base - .10), (.22, base - .07), (.22, base - .01), (.18, base + .02), (-.18, base + .02), (-.22, base - .01), (-.22, base - .07), (-.17, base - .10)], coronas, False)
        for p, q, t0, t1 in [(c[i], c[i + 1], i / (len(c) - 1), (i + 1) / (len(c) - 1)) for i in range(len(c) - 1)]:
            for y in ((-.012, .014) if doble else (0.,)):
                with h.cara(p, q), h.nivel(2 if y <= 0 else 3): l = hypot(q[0] - p[0], q[1] - p[1]); h.lamina([(0, y, base + .04), (l, y, base + .04), (l, y, base + alto), (0, y, base + alto)], dibujo, [(k * t0, 0), (k * t1, 0), (k * t1, 1), (k * t0, 1)])
        for z in (.12, .79): h.barrido(c, [(.022, 0), (.022, .035), (-.022, .035), (-.022, 0), (.022, 0)], fierro, False, base + alto * z, tapas=False)
def verja(h, a, b, n, dibujo, fierro, pil, orillas=(True, True), **k):
    """n claros de verja de a hacia b (la calle a la derecha) con un pilar en cada junta; pil(x, y, i) lo pone."""
    d = np.array(b) - a
    for i in range(n): p, q = np.array(a) + d * i / n, np.array(a) + d * (i + 1) / n; tramo(h, tuple(p), tuple(q), dibujo, fierro, **k)
    for i in range(0 if orillas[0] else 1, n + (1 if orillas[1] else 0)): pil(*(np.array(a) + d * i / n), i)
def hojas(h, x, y, w, alto, dibujo, fierro, abre=72, g=0, z=.10, arco_=.35):
    """Portón de dos hojas abiertas hacia adentro; x: el centro del claro."""
    for e in (-1, 1):
        l = w / 2 - .06
        with h.suelto(x + e * w / 2, y), h.en(x + e * (w / 2 - .03), y, 0, abre if e < 0 else 180 - abre):
            n = 7; p = [(l * i / n, alto + arco_ * sin(pi / 2 * i / n) ** 1.4) for i in range(n + 1)]
            with h.nivel(2):
                for (u, a), (v, b) in zip(p, p[1:]): h.lamina([(u, 0, z), (v, 0, z), (v, 0, b), (u, 0, a)], dibujo, [(u / l * 1.5, 0), (v / l * 1.5, 0), (v / l * 1.5, 1), (u / l * 1.5, 1)])
                h.caja(-.03, -.03, 0, .03, .03, alto + .08, fierro); h.caja(l - .03, -.025, z, l + .02, .025, alto + arco_ + .05, fierro)
                for q in (z, z + .42, alto * .62): h.caja(0, -.02, q, l, .02, q + .045, fierro, base=fierro)
def copete(h, x, y, w, z, alto, fierro, oro='oro'):
    """Arco de rizos sobre un portón."""
    with h.suelto(x, y), h.nivel(2):
        a = [(x + w / 2 * -cos(t), y, z + alto * sin(t)) for t in np.linspace(0, pi, 15)]; h.tubo(a, .028, fierro, 5, False); h.tubo([(p[0] * .5 + x * .5 if False else x + (p[0] - x) * .82, y, z + (p[2] - z) * .66 + .02) for p in a], .02, fierro, 4, False)
        for e in (-1, 1):
            for u, l, g in ((.74, .30, 58), (.46, .30, 32), (.18, .24, 12)): h.rizo(x + e * w / 2 * u, z + alto * sqrt(max(0, 1 - u * u)) * .83, l, 90 + e * (90 - g), fierro, 1.05, e, .035, .02, y)
        h.rizo(x - .15, z + alto + .20, .42, 74, fierro, 1.15, 1, .04, .025, y); h.rizo(x + .15, z + alto + .20, .42, 106, fierro, 1.15, -1, .04, .025, y); h.torno([(.0, 0), (.05, .06), (.02, .14), (0, .34)], oro, x, y, z + alto + .36, n=6)
def barda(h, c, alto=2.6, mat='encalado', corona='cantera', paso=4.4, pil=.42, dentro_=True):
    """Barda del lote con sus pilastras. c: la línea, con el jardín a la derecha."""
    p = parte(c, False, paso)
    with h.suelto():
        h.barrido(p, [(.13, -.6), (.13, alto)], mat, False, tapas=True); h.barrido(p[::-1], [(.13, -.6), (.13, alto)], mat, False, tapas=True)
        if corona == 'teja': [h.barrido(q, [(.13, alto), (.34, alto - .03), (.34, alto + .0), (0, alto + .20)], 'teja_b', False, tapas=False) for q in (p, p[::-1])]
        else: h.barrido(p, [(.13, alto - .02), (.19, alto + .02), (.21, alto + .06), (.21, alto + .11), (.06, alto + .17), (-.06, alto + .17), (-.21, alto + .11), (-.21, alto + .06), (-.19, alto + .02), (-.13, alto - .02)], corona, False)
    if pil:
        for x, y in p: pilar(h, x, y, alto + .16, pil, mat if corona == 'teja' else corona, 'bola' if corona != 'teja' else None, tablero=False)

# ---- muebles ----
def fuente8(h, x, y, r=1.35, alto=.52, azul='talavera', piedra='cantera', n=8):
    """Fuente de ocho lados forrada de azulejo, con su taza y sus chorros."""
    with h.suelto(x, y), h.en(x, y):
        O = regular(0, 0, r, n); h.barrido(O, [(.36, -.1), (.36, .10), (.02, .10), (.02, .10)], piedra); h.barrido(O, [(0, .10), (0, alto - .12)], azul); h.barrido(O, [(0, alto - .12), (.05, alto - .09), (.09, alto - .03), (.09, alto + .03), (.05, alto + .06), (-.20, alto + .06), (-.24, alto + .02), (-.24, alto - .30)], piedra); h.tapa(regular(0, 0, r - .22, n), alto - .10, 'agua_8')
        h.torno([(.30, alto - .2), (.30, alto), (.22, alto + .06), (.13, alto + .14), (.11, alto + .30), (.17, alto + .42), (.13, alto + .50), (.20, alto + .56), (.56, alto + .72), (.62, alto + .80), (.62, alto + .84), (.52, alto + .82), (.44, alto + .76)], piedra, n=16, filo=40); h.tapa(circulo(0, 0, .53, 16), alto + .80, 'agua'); h.torno([(.08, alto + .76), (.06, alto + .92), (.12, alto + 1.0), (.05, alto + 1.08), (0, alto + 1.12)], piedra, n=8)
        chorros(h, [(.61 * cos(a), .61 * sin(a), alto + .82, .80 * cos(a), .80 * sin(a), alto - .1) for a in [2 * pi * (i + .5) / 8 for i in range(8)]]); chorros(h, [(0, 0, alto + 1.10, .30 * cos(a), .30 * sin(a), alto + .80) for a in [2 * pi * i / 6 for i in range(6)]], sube=.22)
def chorros(h, q, sube=.0, an=.026):
    """Hilos de agua: (de dónde, a dónde). UV: el ancho, de -.5 a .5, y los metros que faltan para caer; el visor los mueve y los rompe en gotas al final."""
    with h.nivel(2):
        for x0, y0, z0, x1, y1, z1 in q:
            t = np.linspace(0, 1, 6 if sube else 5); d = Vector((x1 - x0, y1 - y0)); d = d.normalized() if d.length > 1e-6 else Vector((1, 0)); n = (-d.y * an / 2, d.x * an / 2); P = [(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, z0 + (z1 - z0) * k * k + sube * 4 * k * (1 - k)) for k in t]; l = [hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) for a, b in zip(P, P[1:])]; L = -sum(l)
            for a, b, k in zip(P, P[1:], l): h.lamina([(a[0] - n[0], a[1] - n[1], a[2]), (a[0] + n[0], a[1] + n[1], a[2]), (b[0] + n[0], b[1] + n[1], b[2]), (b[0] - n[0], b[1] - n[1], b[2])], 'chorro', [(-.5, L), (.5, L), (.5, L + k), (-.5, L + k)], .3); L += k
mat('chorro', '#e4f1ee', '#bcdcdc', clase='agua', paso=2.); mat('agua_8', '#7fb9bd', '#a9d3d0', clase='agua', paso=(.80, 8)); mat('agua_12', '#7fb9bd', '#a9d3d0', clase='agua', paso=(1.16, 12))   # paso de estas dos: a qué distancia del centro caen los chorros y cuántos son
def banca(h, x, y, g=0, l=1.9, azul='talavera', piedra='cantera'):
    """Banca de cantera con respaldo de azulejo; mira hacia -y antes de girar."""
    with h.suelto(x, y), h.en(x, y, 0, g):
        a = l / 2; h.barrido(rect(-a, -.25, a, .30), [(-.10, .34), (-.02, .37), (0, .40), (0, .45), (-.025, .475)], piedra); h.tapa(rect(-a + .025, -.225, a - .025, .275), .475, piedra); q = a * .52
        for e in (-1, 1):
            with h.en(e * (a - .24), 0, 0, 90): h.losa([(-.20, -.1), (.24, -.1), (.25, .03), (.16, .09), (.13, .22), (.21, .35), (-.17, .35), (-.10, .22), (-.12, .09), (-.21, .03)], -.075, .075, piedra)
        t = [(-a, .80), (-a + .05, .89), (-a + .16, .92), (-q - .07, .92), (-q, .98), *[(-q * .90 * cos(k), .98 + .17 * sin(k)) for k in np.linspace(.12, pi - .12, 9)], (q, .98), (q + .07, .92), (a - .16, .92), (a - .05, .89), (a, .80)]; h.losa([(-a, -.1), (a, -.1), *t[::-1]], .28, .41, piedra)
        p = [(-a + .10, .54), (a - .10, .54), (a - .10, .81), (q, .85), *[(q * .84 * cos(k), .86 + .17 * sin(k)) for k in np.linspace(.12, pi - .12, 7)], (-q, .85), (-a + .10, .81)]; h.plano([(u, .272, z) for u, z in p], azul); h.plano([(u, .418, z) for u, z in p[::-1]], azul); h.albardilla(t, .28, .41, piedra, .05, .035)
def farol(h, x, y, alto=2.9, fierro='fierro_n'):
    with h.suelto(x, y): h.torno([(.17, -.05), (.17, .12), (.11, .20), (.09, .55), (.055, .66), (.045, alto - .35), (.08, alto - .30), (.035, alto - .22), (.035, alto)], fierro, x, y, 0, n=8); h.tubo([(x - .22, y, alto - .42), (x + .22, y, alto - .42)], .018, fierro, 5); h.farolillo(x, y, alto, .62, fierro, fuerza=1.6)
def maceton(h, x, y, r=.36, alto=.62, mat='barro', planta=None, flor=None, z=0.):
    with h.suelto(x, y):
        h.torno([(r * .62, z), (r * .70, z + .05), (r * .94, z + alto * .70), (r * 1.02, z + alto * .82), (r * 1.10, z + alto * .86), (r * 1.10, z + alto), (r * .92, z + alto), (r * .90, z + alto - .05), (0, z + alto - .05)], mat, x, y, 0, n=14, filo=35)
        if flor: ramo(h, x, y, z + alto, r * 1.25, flor)
        if planta: h.planta(planta[0], x, y, z + alto - .06, planta[1])
def olla(h, x, y, r=.45, alto=.95, mat='barro', echada=False):
    """Olla de barro de Tonalá, parada o echada."""
    p = [(r * .42, 0), (r * .75, alto * .14), (r, alto * .42), (r * .92, alto * .66), (r * .58, alto * .84), (r * .46, alto * .90), (r * .56, alto * .97), (r * .52, alto), (r * .40, alto * .96), (r * .34, alto * .86)]
    with h.suelto(x, y): h.torno(p, mat, x, y, 0, n=16, filo=50)
