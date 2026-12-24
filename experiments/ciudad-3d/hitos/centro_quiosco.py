"""El quiosco de la Plaza de Armas de Guadalajara: base de cantera con dos escaleras, ocho mujeres de fierro que hacen de columna, barandal y friso de roleos, crestería, domo de escamas y linternilla.
Medido en fotos de Wikimedia Commons con la cámara resuelta: «Quiosco de la Plaza de Armas de Guadalajara» (2012; 31 puntos, 0.12 % del ancho de error medio) y «Guadalajara, Jalisco, Mexico, 2021 - 171» (13 puntos), para el domo y las escaleras.
El modelo se dibuja en el marco de la primera foto: la cara de enfrente mira a −y y las escaleras quedan a −135° y a 45°; GIRO lo lleva al norte (las escaleras, al poniente y al oriente)."""
from math import cos, sin, tan, pi, radians, hypot
import numpy as np
from kit import circulo, rect, regular
CENTRO, GIRO = (189.8, 692.9), -42.7
def _r(p): q, w = cos(radians(GIRO)), sin(radians(GIRO)); return (p[0] * q - p[1] * w, p[0] * w + p[1] * q, p[2])
def _v(ojo, rumbo, sube, f, giro, tam): a, b = radians(rumbo), radians(sube); return dict(ojo=_r(ojo), mira=_r((ojo[0] + 30 * sin(a) * cos(b), ojo[1] + 30 * cos(a) * cos(b), ojo[2] + 30 * sin(b))), f=f, giro=giro, tam=tam)
VISTAS = dict(foto1=_v((.44, -24.28, 1.64), 1.64, 9.86, 59.4, -.18, (1280, 719)), aerea=_v((-11.09, -85.77, 27.21), 6.72, -14.58, 12.48, -.71, (960, 1280)), cerca=_v((3.4, -9.4, 1.65), -8, 21, 62, 0, (1100, 1000)), lado=_v((14., -6., 1.65), -66, 12, 58, 0, (1100, 900)), noche=_v((1.13, -16.98, 1.58), -12.26, 13.14, 55.12, -.39, (1280, 939)))
def _p(r, a, z): return _r((r * cos(radians(a)), r * sin(radians(a)), z))
_C, _E = range(-90, 270, 45), [-67.5 + 45 * k for k in range(8)]   # rumbos de los lados y de las esquinas
LUCES = [(_p(3.70, a, 6.20), _p(1.3, a, 9.), (1., .79, .50), 210, 168) for a in _C] + [(_p(4.12, a, 6.30), _p(4.9, a, 7.5), (1., .80, .50), 60, 165) for a in _C] + [(_p(3.95, a, 6.10), _p(3.5, a, 1.6), (1., .82, .56), 190, 150) for a in _C] + [((0, 0, 5.1), (0, 0, 1.6), (1., .82, .54), 240, 168), ((0, 0, 5.5), (0, 0, 9.), (1., .79, .50), 110, 165)] + [(_p(5.20, a, .05), _p(4.60, a, 1.05), (1., .76, .34), 17, 96, .04) for a in _E] + [(_p(4.6, a, 4.4), _p(4.2, a + 14, 4.9), (1., .84, .58), 26, 120) for a in _E]

RC, AC, NC = 4.208, 3.888, 1.61   # radio y apotema de las columnas; nivel del piso
TA = tan(pi / 8); LADO = range(8); ESCALERA = (3, 7)

def fierro(mt, nombre, c, c2, brilla, cuanto=.6, filo=0., cerca=.25, sucio=.55):
    """Fierro pintado casi negro. El horno no guarda brillos, así que van pintados donde los vería quien está parado enfrente (a medio camino entre el sol y la mirada, por tres rumbos) y, más flojos, en lo que mira al cielo; los rincones se oscurecen."""
    from estudio import SOL
    r = mt.Red(nombre); p = r.pos(); g = r.n('NewGeometry'); n = g.outputs['Normal']; col = r.mezcla(r.rango(r.ruido(p, 1.4, 4.), .4, .6, 0., 1.), mt.lin(c), mt.lin(c2)); a = np.arctan2(SOL[1], SOL[0]); q = None
    for d, f in ((0, 1.), (radians(52), .8), (radians(-52), .8)):
        o = np.array((cos(a + 2 * d), sin(a + 2 * d), -.12)); m = np.array([float(v) for v in SOL]) + o / np.linalg.norm(o); m /= np.linalg.norm(m); v = r.op('MULTIPLY', r.op('POWER', r.op('MAXIMUM', r.n('VectorMath', {0: n, 1: tuple(m)}, operation='DOT_PRODUCT').outputs['Value'], 0.), 16.), f); q = v if q is None else r.op('MAXIMUM', q, v)
    q = r.op('MAXIMUM', r.op('MULTIPLY', q, cuanto), r.op('MULTIPLY', r.rango(r.n('SeparateXYZ', {0: n}).outputs[2], .55, 1., 0., 1.), cuanto * .30))
    if filo: q = r.op('MAXIMUM', q, r.op('MULTIPLY', r.rango(g.outputs['Pointiness'], .53, .62, 0., 1.), filo))
    r.fin(r.por(r.mezcla(r.op('MULTIPLY', q, r.rango(r.ruido(p, 7., 3.), .35, .65, .6, 1.)), col, mt.lin(brilla)), r.ao(cerca, .2, .92, 1 - sucio)), r.ruido(p, 26., 4.), .10, .01)
def materiales(mt):
    fierro(mt, 'fierro_q', '#2b3633', '#222b29', '#8b9794', .55); fierro(mt, 'fierro_luz_q', '#2f3b37', '#25302d', '#a3adaa', .62, 0., .16, .6); fierro(mt, 'bronce_q', '#2c3431', '#222a28', '#c3c6c3', .78, .16, .14, .7)
    mt.piedra('cantera_q', '#8f887e', '#7b746b', '#625a52', alto=.74, largo=1.08, j=.008, mancha=.62, veta=.85, sucio=.75, mota='#6a625a', cuanta=.18, bump=.35); mt.liso('losa_q', '#9b9389', '#827a71', grano=.14, mancha=.55, sucio=.6, veta=.5, costra=.45)
    mt.losas('piso_q', '#6f6c68', '#625f5b', '#4b4844', lado=.60, j=.010, mancha=.25); mt.piedra('escama_q', '#62716b', '#57655f', '#4d5b56', alto=.085, largo=.10, j=.008, mancha=.34, veta=.40, sucio=.35, bump=.12, mota='#71817a', cuanta=.12)
    fierro(mt, 'domo_q', '#4a5853', '#3e4a46', '#8d9995', .5); mt.piedra('duela_q', '#472c20', '#392219', '#1e120d', alto=.13, largo=3., j=.008, mancha=.18, veta=.1, sucio=.35); mt.piedra('alero_q', '#7a4d2c', '#5a3822', '#25160d', alto=.115, largo=6., j=.008, mancha=.16, veta=.05, sucio=.35, mota='#925f38', cuanta=.25)
    fierro(mt, 'cobre_q', '#453a33', '#363230', '#b58a68', .62, .10); fierro(mt, 'laton_q', '#443f31', '#363328', '#b3a477', .62, .10); mt.liso('boton_q', '#a9aeac', '#969c9a', mancha=.1, sucio=.2)
    mt.liso('foco_q', '#f4eddc', '#ece3cd', grano=.03, mancha=.03, bump=0, sucio=.1, luz='#ffd596', brillo=3.4); mt.liso('piso_foco_q', '#d9d3c4', luz='#ffd08a', brillo=5.)

# ---- fierro vaciado y solera ----
def cinta(h, P, w, mat='fierro_q', y=0., g=.014, doble=False, pasa=None, fino=.35):
    """Solera en el plano (x, z), de ancho w (número o lista, a lo largo); pasa(x, z) → (x, y, z) la lleva a otro lado. La normal se abre hacia las orillas para que se vea redonda. Con una cara basta: el visor dibuja las dos."""
    P = np.array(P, float); n = len(P); w = np.full(n, w, float) if np.isscalar(w) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w); t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); q = np.c_[-t[:, 1], t[:, 0]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; im = h._m(mat); pasa = pasa or (lambda x, z: (x, 0., z))
    with h.fino(fino):
        for s in ((-1, 1) if doble else (-1,)):
            k = h.carta(); ix = []; X = [[np.array(pasa(*(P[i] + q[i] * e * w[i] / 2))) for e in (1, -1)] for i in range(n)]; vuelta = 1 if np.cross(X[0][1] - X[0][0], X[1][0] - X[0][0])[1] * s > 0 else -1
            for i in range(n):
                f = []
                for e in (1, -1): p = X[i][(1 - e) // 2]; o = X[i][0] - X[i][1]; m = o / max(np.linalg.norm(o), 1e-9) * e * .62 + (0, s, 0); m /= np.linalg.norm(m); f.append(h.v((p[0], p[1] + y + s * g / 2, p[2]), tuple(m), (L[i], e * w[i] / 2), (L[i], e * w[i] / 2), k))
                ix.append(f)
            for a, b in zip(ix, ix[1:]): h.f((a[0], a[1], b[1], b[0])[::vuelta], im)
def roleo(x, z, alto, giro=0., vueltas=.78, n=12, ce=False, esp=1, ancho=None):
    """Una S (o una C) que se enrolla en las dos puntas: la curvatura crece parejo desde el medio. alto: de punta a punta de la figura; giro en grados."""
    A = 2 * pi * vueltas; s = np.linspace(-1, 1, 241); th = A * s * (np.abs(s) if ce else s); P = np.cumsum(np.c_[np.sin(th) * esp, np.cos(th)], 0); u = np.linspace(-1, 1, n + 1); i = np.clip(np.round((np.sign(u) * np.abs(u) ** .56 + 1) * 120).astype(int), 0, 240); g = radians(giro); c, r = (P.max(0) + P.min(0)) / 2, P.max(0) - P.min(0); P = (P - c) * (alto / r[1]) * ((ancho * r[1] / r[0] / alto if ancho else 1), 1)
    return (P @ np.array([[cos(g), sin(g)], [-sin(g), cos(g)]]) + (x, z))[i]
def voluta(x, z, r0, r1, a0, a1, n=16): t = np.linspace(0, 1, n + 1); a = np.radians(a0 + (a1 - a0) * t); r = r0 + (r1 - r0) * t ** .8; return np.c_[x + r * np.cos(a), z + r * np.sin(a)]
def ovalo(x, z, rx, rz, a0=0, a1=360, n=16): a = np.radians(np.linspace(a0, a1, n + 1)); return np.c_[x + rx * np.cos(a), z + rz * np.sin(a)]
def curva(P, n=4):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.arange(n) / n: r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(r + [P[-1]])
def barra(h, a, b, w, mat='fierro_q', pasa=None, y=0., g=.03): cinta(h, [a, b], w, mat, y, g, pasa=pasa)
def fuste(h, secc, mat, fino=1.):
    """Poste de planta cuadrada con las esquinas cortadas; secc: (medio ancho, corte, z) de abajo arriba."""
    im = h._m(mat); C = [[(-w + b, -w), (w - b, -w), (w, -w + b), (w, w - b), (w - b, w), (-w + b, w), (-w, w - b), (-w, -w + b)] for w, b, z in secc]
    with h.fino(fino):
        for j in range(8):
            k = h.carta(); L = 0; e = (j + 1) % 8
            for i in range(len(secc) - 1):
                a, b, c, d = (*C[i][j], secc[i][2]), (*C[i][e], secc[i][2]), (*C[i + 1][e], secc[i + 1][2]), (*C[i + 1][j], secc[i + 1][2]); n = np.cross(np.subtract(c, a), np.subtract(d, b)); l = np.linalg.norm(n); H = np.linalg.norm(np.subtract(d, a))
                if l < 1e-9: continue
                W0, W1 = np.linalg.norm(np.subtract(b, a)) / 2, np.linalg.norm(np.subtract(c, d)) / 2; h.f([h.v(p, tuple(n / l), (x, y), (x, p[2]), k) for p, x, y in ((a, -W0, L), (b, W0, L), (c, W1, L + H), (d, -W1, L + H))], im); L += H

# ---- la base y las escaleras ----
def contorno(d):   # la planta de la base, con un bloque salido en cada esquina, crecida d metros
    A0 = 4.10; m = A0 * TA; c = []
    for j in LADO:
        g = radians(-90 + 45 * j); n, t = np.array([cos(g), sin(g)]), np.array([-sin(g), cos(g)]); b = A0 + .07 + d; q = m - .03 - d
        for x, a in ((-b * TA, b), (-q, b), (-q, A0 + d), (q, A0 + d), (q, b)): c.append(tuple(t * x + n * a))
    return c
def base(h):
    c = contorno(0); h.barrido(c, [(.276, -.4), (.276, .285), (.262, .292), (.276, .30), (.276, .405), (.262, .445), (.232, .485), (.212, .54), (.206, .60), (.232, .632), (.244, .665), (.236, .70), (.204, .735), (.075, 1.225), (.10, 1.235), (.104, 1.285), (.135, 1.30), (.150, 1.335), (.192, 1.365), (.205, 1.40), (.205, 1.425)], 'cantera_q'); h.barrido(c, [(.205, 1.425), (.262, 1.43), (.27, 1.445), (.27, 1.585), (.25, NC)], 'losa_q'); h.tapa(contorno(.25), NC, 'piso_q')
def escalera(h):   # en el marco de su cara: y = −distancia al centro
    P, TR = NC / 10, .335; S = lambda k: 3.85 + TR * (k - 1); C0, T0 = 5.90, 1.40
    for k in range(1, 11):
        z1 = NC - P * (k - 1); s = S(k); z0 = -.3 if k == 10 else NC - P * (k + 1)
        if k <= 7: h.caja(-.88, -s, z0, .88, -3.6 if k == 1 else -(S(k - 1) - .02), z1, 'losa_q') if k > 1 else h.caja(-.88, -s, z0, .88, -3.7, z1 - .002, 'losa_q')
        else: r = s - C0; c = [(-T0 + r * cos(a), -C0 + r * sin(a)) for a in np.linspace(pi / 2, 3 * pi / 2, 9)] + [(T0 + r * cos(a), -C0 + r * sin(a)) for a in np.linspace(-pi / 2, pi / 2, 9)]; h.barrido(c, [(0, z0 if k < 10 else -.3), (0, z1 - .035), (.02, z1 - .03), (.02, z1)], 'losa_q'); h.tapa([(x * 1.004, y * 1.001) for x, y in c], z1, 'losa_q')
    for q in (-1, 1):   # las alfardas, que bajan en curva hasta un bloque
        a, b = sorted((q * .86, q * 1.22)); Q = curva([(4.0, 1.61), (4.35, 1.60), (4.62, 1.53), (5.0, 1.36), (5.35, 1.12), (5.58, .985)], 3); im = 'losa_q'
        for (s0, z0), (s1, z1) in zip(Q, Q[1:]): n = np.array([0, -(z0 - z1), s1 - s0]); h.plano([(a, -s1, z1), (b, -s1, z1), (b, -s0, z0), (a, -s0, z0)], im)
        lado = [(-5.58, -.3), (-4.0, -.3)] + [(-s, z) for s, z in Q]; h.plano([(b, y, z) for y, z in lado], 'cantera_q'); h.plano([(a, y, z) for y, z in lado[::-1]], 'cantera_q')
        d = [((a + b) / 2 + .25 * cos(t), -5.72 + .25 * sin(t)) for t in np.linspace(0, 2 * pi, 13)[:-1]]; h.barrido(d, [(0, -.3), (0, .86), (.022, .875), (.022, .95), (.0, .975)], 'losa_q'); h.tapa(d, .975, 'losa_q')

# ---- barandal ----
def cenefa(C, x0, x1, z, paso=.19):   # la tira de ochos y florecitas
    n = max(1, round((x1 - x0) / paso)); p = (x1 - x0) / n
    for i in range(n):
        x = x0 + p * (i + .28); [C(ovalo(x, z + s * .031, .030, .031, 90 * s, 90 * s + 300, 6), .014, fino=.2) for s in (-1, 1)]; x = x0 + p * (i + .78); [C([(x - s * .044, z - .044), (x, z), (x + s * .044, z + .044)], (.004, .030, .004), fino=.2) for s in (-1, 1)]
def palmeta(C, x, z, e, plumas=7):   # plumas con su botón en la punta
    for i in range(plumas):
        k = i - (plumas - 1) / 2; a = k * 23; R = .205 * e * (1 - .075 * abs(k)); g = radians(90 - a); s = np.sign(k); u, w = cos(g), sin(g); P = curva([(x, z), (x + R * .55 * u - s * .012 * e, z + R * .55 * w), (x + R * u, z + R * w), (x + R * u + s * .036 * e, z + R * w - .016 * e)] if k else [(x, z), (x, z + R * .5), (x, z + R * .8), (x, z + R * 1.08)], 2); C(P, (.010, .022 * e, .034 * e, .010), fino=.25)
def mesa(C, x, z, w):   # la mesita, con dos roleos por patas
    C([(x - w / 2, z), (x + w / 2, z)], .022); C([(x - w * .36, z + .022), (x + w * .36, z + .022)], .014); [C(roleo(x + q * w * .62, z - .108, .185, 0, .74, 11, ce=True, esp=-q), (.013, .022, .013)) for q in (-1, 1)]; C(curva([(x - w * .30, z - .19), (x - w * .16, z - .09), (x, z - .05), (x + w * .16, z - .09), (x + w * .30, z - .19)], 2), .014)
def voluta_doble(C, x, z, q, e=1.):   # la S de dos caracoles: el chico arriba, el grande abajo y afuera
    a, b = (x - q * .050 * e, z + .165 * e), (x + q * .050 * e, z - .130 * e); C(voluta(*a, .135 * e, .030 * e, 270 - q * 60, 270 - q * 60 + q * 600, 20), (.026, .020, .014)); C(voluta(*b, .180 * e, .036 * e, 90 - q * 78, 90 - q * 78 - q * 640, 25), (.028, .022, .014)); C(curva([(a[0] - q * .018 * e, a[1] + .02 * e), (a[0] + q * .030 * e, a[1] - .012 * e), (a[0] + q * .060 * e, a[1] + .022 * e)], 2), (.008, .040 * e, .008), fino=.25); C(curva([(b[0] - q * .030 * e, b[1] - .04 * e), (b[0] + q * .004 * e, b[1] + .03 * e), (b[0] + q * .055 * e, b[1] + .028 * e)], 2), (.008, .046 * e, .008), fino=.25)
RIELES = ((2.715, .036), (2.572, .018), (2.497, .016), (1.872, .018), (1.722, .022))
def tablero(h, L):
    """El tramo entre dos pedestales, de −L a L: cenefas arriba y abajo, y en medio óvalos con palmeta, caracoles y mesitas."""
    C = lambda P, w, **k: cinta(h, P, w, **k); V = lambda x, z0, z1, w=.016: C([(x, z0), (x, z1)], w); O = 1.115
    for z, w in RIELES: C([(-L, z), (L, z)], w)
    cenefa(C, -L, L, 2.644); cenefa(C, -L, L, 1.797); n = round(2 * L / .24); [C(ovalo(-L + (i + .5) * 2 * L / n, 1.655, .10, .055, 0, 180, 5), .014, fino=.2) for i in range(n)]
    for q in (-1, 1):
        C(ovalo(q * O, 2.285, .222, .198, -58, 238, 17), .024); palmeta(C, q * O, 2.135, 1.02, 5); mesa(C, q * O, 2.085, .24); voluta_doble(C, q * .515, 2.195, q)
        for x in (L - .008, .865, .765): V(q * x, 1.722, 2.572)
        for x in (L - .052, .873, .757): C(ovalo(q * x, 2.515, .046, .054, 0, 360, 9), .016)
        C(curva([(q * .045, 1.900), (q * .16, 1.925), (q * .28, 1.985), (q * .37, 2.035)], 2), (.012, .044, .036, .010), fino=.3)
    C(ovalo(0, 2.310, .270, .240, -52, 232, 21), .028); C(ovalo(0, 2.310, .232, .205, -48, 228, 15), .013); palmeta(C, 0, 2.140, 1.38, 9); mesa(C, 0, 2.080, .27); C(ovalo(0, 2.015, .045, .050, 0, 360, 9), (.034, .034))
def barandales(h):
    for j in LADO:
        with h.en(0, 0, 0, 45 * j):
            if j not in ESCALERA:
                with h.en(0, -AC): tablero(h, 1.425)
            else:
                for q in (-1, 1):
                    with h.en(q * 1.17, -AC): corto(h, .255)
                    with h.en(q * 1.04, 0, 0, 90): rampa(h, q)
def corto(h, L):   # el tramo angosto junto a la escalera
    C = lambda P, w, **k: cinta(h, P, w, **k)
    for z, w in RIELES: C([(-L, z), (L, z)], w)
    for x in (-L, L): C([(x, NC), (x, 2.715)], .026)
    cenefa(C, -L + .01, L - .01, 2.644, .17); cenefa(C, -L + .01, L - .01, 1.797, .17); C(ovalo(0, 2.285, .205, .198, -58, 238, 17), .024); palmeta(C, 0, 2.135, 1.0, 5); mesa(C, 0, 2.085, .23)
def rampa(h, q):   # el pasamanos que baja con la alfarda; en el marco girado, x = distancia hacia afuera con signo cambiado
    s0, s1 = 3.93, 5.66; Q = curva([(s0, 1.62), (4.35, 1.62), (4.62, 1.55), (5.0, 1.38), (5.35, 1.14), (s1, .985)], 5); f = lambda s: float(np.interp(s, Q[:, 0], Q[:, 1])); C = lambda P, w, **k: cinta(h, P, w, pasa=lambda x, z: (-x, 0., f(x) + z), **k)
    for z, w in ((1.095, .038), (.955, .016), (.885, .014), (.255, .016), (.085, .020)): C([(s, z) for s in np.linspace(s0, s1, 9)], w, g=.02)
    cenefa(C, s0 + .02, s1 - .02, 1.025, .18); cenefa(C, s0 + .02, s1 - .02, .170, .18)
    for i in range(3):
        s = s0 + .30 + i * .565; voluta_doble(C, s, .575, 1 if i % 2 else -1, .92); C(curva([(s - .20, .285), (s - .06, .315), (s + .10, .36), (s + .22, .30)], 2), (.010, .036, .010), fino=.3)
        if i: C([(s - .283, .255), (s - .283, .955)], .018); C(ovalo(s - .283, .905, .040, .046, 0, 360, 6), .014)
    with h.en(-5.70, 0, .975): h.torno([(.070, 0), (.075, .045), (.045, .075), (.055, .11), (.034, .15), (.030, .52), (.052, .56), (.032, .61), (.030, 1.03), (.060, 1.11), (.030, 1.18), (.068, 1.255), (.022, 1.325), (0, 1.38)], 'fierro_q', n=7)

# ---- columnas ----
def columna(h, q, figura, espejo):
    b = lambda w, z, c=.30: (w, w * c, z)
    fuste(h, [b(.188, 1.55), b(.188, 1.74), b(.176, 1.76), b(.170, 1.88), b(.155, 1.94), b(.150, 1.985), b(.124, 2.02), b(.118, 2.09), b(.124, 2.88), b(.128, 2.93), b(.152, 2.955), b(.178, 3.00), b(.182, 3.05), b(.160, 3.075), b(.142, 3.12), b(.108, 3.165), b(.084, 3.20), b(.084, 3.235), b(.112, 3.64), b(.136, 4.06), b(.120, 4.12), b(.070, 4.16)], 'fierro_q', 1.1)
    for g in range(4):   # el tablero hundido de cada cara: un marco que sale
        with h.en(0, 0, 0, 90 * g):
            for z0, z1, w0, w1, c0, c1 in ((2.17, 2.80, .074, .076, .1195, .1235), (3.32, 4.06, .036, .062, .0905, .1355)): [cinta(h, [(a[0], a[1]), (b_[0], b_[1])], .013, 'fierro_luz_q', pasa=lambda x, z, c0=c0, c1=c1, z0=z0, z1=z1: (x, -(c0 + (c1 - c0) * (z - z0) / (z1 - z0)) - .005, z), g=0) for a, b_ in (((-w0, z0), (w0, z0)), ((w0, z0), (w1, z1)), ((w1, z1), (-w1, z1)), ((-w1, z1), (-w0, z0)))]
    from escultura import mete
    P, T, N = figura; s = -1 if espejo else 1
    with h.en(0, 0, 4.05), h.fino(1.5): mete(h, P * (s, 1, 1), T[:, ::s], N * (s, 1, 1), 'bronce_q', .40)
    h.torno([(.055, 5.60), (.085, 5.635), (.120, 5.65), (.100, 5.685), (.165, 5.72), (.205, 5.755), (.208, 5.81), (.180, 5.845), (.110, 5.86), (.085, 5.89), (.068, 5.90)], 'fierro_q', n=14)
    fuste(h, [b(.060, 5.88), b(.057, 6.20), b(.078, 6.22), b(.078, 6.27), b(.057, 6.29), b(.057, 6.90)], 'fierro_q')
def hoja(h, P, w, mat='fierro_luz_q', x=0., giro=0.):
    """Hoja vaciada que sigue la curva P (radio, z) hacia afuera de la columna: tres hilos, el de en medio más alto."""
    P = np.array(P, float); n = len(P); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w); t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); q = np.c_[-t[:, 1], t[:, 0]]; c, s = cos(radians(giro)), sin(radians(giro)); A = []
    for i in range(n): f = []; [f.append(((x + e * w[i]) * c - (P[i, 0] + q[i, 0] * k * w[i]) * s, -(P[i, 0] + q[i, 0] * k * w[i]) * c - (x + e * w[i]) * s, P[i, 1] + q[i, 1] * k * w[i])) for e, k in ((-1, -.25), (0, .35), (1, -.25))]; A.append(f)
    with h.fino(.8): h.malla(A, mat)
def mensula(h):   # de la columna al alero: una rama de acanto que sale, se dobla y sube; hacia afuera es −y
    c = curva([(.05, 5.94), (.17, 6.00), (.34, 6.12), (.49, 6.27), (.565, 6.42), (.62, 6.60), (.76, 6.78), (.92, 6.94), (1.02, 7.06)], 2); p = lambda r, z, x=0.: (x, -r, z); h.tubo([p(*q) for q in c], [.036, .050, .066, .082, .096, .108, .114, .106, .090, .076, .070, .068, .066, .062, .056, .050, .044], 'fierro_luz_q', n=6)
    V = voluta(.275, 6.475, .185, .030, -78, 400, 16); h.tubo([p(*q) for q in V[::2]], list(np.linspace(.040, .016, 9)), 'fierro_q', n=4); h.tubo([p(.05, 6.80), p(.22, 6.74), p(.46, 6.74), p(.70, 6.84), p(.98, 7.00)], [.028, .026, .024, .022, .020], 'fierro_q', n=4)
    h.bulto(0, -.585, 6.355, .070, .100, .075, 'fierro_luz_q', n=8, m=5, g=-20); [h.bulto(q * .052, -.655, 6.375, .030, .034, .030, 'fierro_luz_q', n=6, m=4) for q in (-1, 1)]; h.bulto(0, -.275, 6.475, .045, .050, .050, 'fierro_luz_q', n=6, m=4)
    for P, w, x in (([(.10, 5.96), (.24, 5.95), (.38, 6.02), (.46, 6.13), (.45, 6.20)], (.03, .100, .115, .07, .010), 0), ([(.47, 6.24), (.60, 6.20), (.71, 6.25), (.75, 6.35), (.71, 6.41)], (.04, .105, .115, .07, .010), 0), ([(.58, 6.46), (.72, 6.46), (.82, 6.54), (.84, 6.65), (.79, 6.69)], (.04, .100, .105, .06, .010), 0), ([(.72, 6.72), (.86, 6.72), (.97, 6.80), (1.00, 6.91), (.95, 6.95)], (.04, .095, .095, .05, .010), 0)): hoja(h, curva(P, 2), w, x=x)
    for q in (-1, 1): hoja(h, curva([(.30, 6.13), (.44, 6.24), (.50, 6.38), (.46, 6.50)], 2), (.02, .055, .05, .006), x=q * .055); hoja(h, curva([(.60, 6.56), (.70, 6.72), (.80, 6.82), (.80, 6.93)], 2), (.02, .050, .045, .006), x=q * .050)
def friso(h):   # en el marco de la cara: viga, cenefa, roleos de las esquinas, arco y su hilera de focos
    with h.en(0, -AC):
        X = 1.50
        for z, w in ((6.80, .030), (6.625, .024)): barra(h, (-X, z), (X, z), w, g=.03)
        n = 13; p = 2 * .92 / n
        for i in range(n): x = -.92 + p * (i + .5); cinta(h, roleo(x, 6.712, .150, 0, .64, 8, esp=1 if i % 2 else -1, ancho=p * .86), .018, doble=False, fino=.25)
        arc = curva([(-1.535, 5.86), (-1.470, 5.98), (-1.375, 6.10), (-1.205, 6.275), (-1.050, 6.41), (-.880, 6.515), (-.60, 6.560), (0, 6.575)], 2); arc = np.vstack([arc, (arc * (-1, 1))[::-1][1:]]); cinta(h, arc, .034, g=.034)
        for q in (-1, 1):
            cinta(h, voluta(q * 1.235, 6.610, .185, .020, 90 - q * 20, 90 - q * 20 + q * 690, 24), (.030, .024, .016), g=.03); cinta(h, voluta(q * 1.445, 6.205, .085, .015, -60 if q > 0 else 240, (-60 - 420) if q > 0 else 240 + 420, 12), (.018, .012)); cinta(h, voluta(q * .965, 6.590, .050, .012, 0, 380 * q, 9), .012, doble=False); cinta(h, curva([(q * 1.50, 6.36), (q * 1.44, 6.50), (q * 1.46, 6.68), (q * 1.50, 6.78)], 2), .020)
def tulipan(h): h.torno([(.014, .080), (.040, .040), (.038, -.020), (.050, -.050), (.064, -.066)], 'foco_q', n=8); h.torno([(.022, .070), (0, .115)], 'fierro_q', n=4)
FOCOS = [(-1.070, 6.125), (-.895, 6.265), (-.690, 6.385), (-.475, 6.435), (-.255, 6.425), (-.040, 6.420), (.185, 6.420), (.41, 6.425), (.64, 6.395), (.86, 6.285), (1.04, 6.145)]
def focos(h):
    d = []
    for j in LADO:
        g = radians(45 * j)
        with h.en(0, 0, 0, 45 * j):
            for x, z in FOCOS: u = 1 if x > 0 else -1; h.tubo([(x - u * .05, -AC, z + .19), (x, -AC - .09, z + .185), (x + u * .01, -AC - .14, z + .10)], .008, 'fierro_q', n=3, tapas=False)
        d += [((x + u_) * cos(g) + (AC + .14) * sin(g), (x + u_) * sin(g) - (AC + .14) * cos(g), z) for x, z in FOCOS for u_ in (.01 if x > 0 else -.01,)]
    for k in LADO:
        t = radians(-67.5 + 45 * k); q = lambda x, y, z: (RC * cos(t) - x * sin(t) + y * cos(t), RC * sin(t) + x * cos(t) + y * sin(t), z); h.tubo([q(.05, .08, 5.90), q(.09, .16, 6.10), q(.17, .22, 6.22), q(.235, .24, 6.19)], [.016, .013, .011, .009], 'fierro_q', n=4, tapas=False); d.append(q(.245, .24, 6.09))
    h.repite(lambda: tulipan(h), d)
def campana(h):   # la lámpara colgada en medio de cada cara, con su corona de hojas
    h.tubo([(0, 0, .72), (0, 0, 1.75)], .010, 'fierro_q', n=4, tapas=False); h.torno([(.112, .37), (.096, .46), (.092, .58), (.135, .665)], 'cobre_q', n=14); h.torno([(.150, .660), (.152, .690), (.070, .775), (.034, .81), (.050, .855), (.014, .92)], 'cobre_q', n=14); h.torno([(.150, .165), (.262, .178), (.266, .210), (.165, .262), (.112, .37)], 'laton_q', n=12); h.bola(0, 0, -.115, .150, 'foco_q', n=16, m=9)
    for i in range(12): a = 2 * pi * i / 12; c, s = cos(a), sin(a); k = h.carta(); im = h._m('laton_q'); V = lambda r, d, z: h.v((r * c - d * s, r * s + d * c, z), (c, s, .2), (d, z), (0, 0), k); h.f((V(.248, -.052, .195), V(.248, .052, .195), V(.246, .040, .262), V(.236, 0, .320), V(.246, -.040, .262)), im)
def candil(h):
    h.tubo([(0, 0, 5.75), (0, 0, 7.05)], .014, 'laton_q', n=5, tapas=False); h.torno([(.05, 4.86), (.12, 4.92), (.06, 5.0), (.035, 5.12), (.09, 5.30), (.05, 5.42), (.03, 5.60), (.06, 5.66), (.02, 5.76)], 'laton_q', n=10); h.torno([(.46, 5.20), (.50, 5.185), (.505, 5.235), (.47, 5.25), (.46, 5.20)], 'laton_q', n=16); h.torno([(.17, 4.93), (.20, 4.92), (.20, 4.965), (.17, 4.97), (.17, 4.93)], 'laton_q', n=10); h.bola(0, 0, 4.60, .115, 'foco_q', n=10, m=6)
    for i in range(6): a = pi * i / 3 + .3; c, s = cos(a), sin(a); h.tubo([(.04 * c, .04 * s, 5.62), (.17 * c, .17 * s, 5.50), (.33 * c, .33 * s, 5.30), (.47 * c, .47 * s, 5.23)], .013, 'laton_q', n=4, tapas=False)
    d = [(.555 * cos(a), .555 * sin(a), 5.17) for a in np.linspace(0, 2 * pi, 11)[:-1]] + [(.235 * cos(a), .235 * sin(a), 4.88) for a in np.linspace(.3, 2 * pi + .3, 7)[:-1]]; h.repite(lambda: tulipan(h), d); [h.tubo([(.49 * cos(a), .49 * sin(a), 5.22), (.545 * cos(a), .545 * sin(a), 5.31), (.56 * cos(a), .56 * sin(a), 5.26)], .008, 'laton_q', n=3, tapas=False) for a in np.linspace(0, 2 * pi, 11)[:-1]]

# ---- alero, crestería, domo y linternilla ----
AE = 4.80
TECHO = [(.04, 9.24), (.70, 9.19), (1.45, 9.03), (2.20, 8.76), (2.82, 8.43), (3.30, 8.05), (3.60, 7.62), (3.74, 7.13)]   # el domo por dentro: (apotema, altura)
def alero(h):
    a = regular(0, 0, AC + .07); b = regular(0, 0, AC - .07)[::-1]; h.barrido(a, [(0, 6.83), (0, 6.955), (.022, 6.960), (.022, 6.985), (.036, 6.990), (.036, 7.085), (.085, 7.100), (.085, 7.130)], 'fierro_q'); h.barrido(b, [(0, 6.83), (0, 6.955), (.022, 6.960), (.022, 6.990), (.05, 7.0), (.05, 7.13), (.07, 7.15)], 'fierro_q'); h.tapa(a, 6.83, 'fierro_q', [b[::-1]], abajo=True)
    h.barrido(regular(0, 0, .02), [(r - .02, z) for r, z in TECHO], 'duela_q')
    r = 1 / cos(pi / 8)
    for k in range(8): t = radians(-67.5 + 45 * k); c, s = cos(t), sin(t); h.tubo([((q * r - .02) * c, (q * r - .02) * s, z - .02) for q, z in TECHO], .062, 'fierro_q', n=4, tapas=False)
    h.torno([(0, 9.12), (.16, 9.14), (.20, 9.19), (.20, 9.24)], 'fierro_q', n=10)
    for k in LADO:   # las tablas del alero corren hacia afuera
        with h.en(0, 0, 0, 45 * k): A, B = AC + .04, AE - .01; h.malla([[(x * A * TA, -A, 7.125) for x in (-1, 1)], [(x * B * TA, -B, 7.315) for x in (-1, 1)]][::-1], 'alero_q', m=lambda i, j, p: (-p[1], p[0]), suave=False)
    h.barrido(regular(0, 0, AE), [(-.03, 7.30), (.035, 7.305), (.035, 7.345), (.065, 7.365), (.065, 7.395), (.10, 7.425), (.105, 7.455), (.07, 7.475), (-.08, 7.475)], 'fierro_luz_q')
def concha(h, x, Y, p):   # una venera boca abajo, con sus gajos y el botón
    im = h._m('fierro_luz_q'); c = np.array((x, -Y - .040, 7.285)); n = 8; k = h.carta(); R = []
    for m in range(2 * n + 1):
        a = pi + pi * m / (2 * n); f = 1. if m % 2 else .90; R.append(np.array((x + p * .485 * f * cos(a), -Y - (.034 if m % 2 else .004), 7.285 + .265 * f * sin(a))))
    V = lambda q, u: h.v(tuple(q), tuple(np.array(u) / np.linalg.norm(u)), (q[0] - x, q[2] - 7.285), (0, 0), k); o = V(c, (0, -1, -.2)); ix = [V(q, ((q[0] - x) * 2.2, -.8, (q[2] - 7.285) * 1.6)) for q in R]; [h.f((o, a, b), im) for a, b in zip(ix, ix[1:])]; h.disco(x, -Y - .062, 7.232, .030, 'boton_q', 6)
def crestas(h):
    Y = AE + .03; MX = 5.24 * sin(pi / 8) - .02
    for j in LADO:
        with h.en(0, 0, 0, 45 * j):
            n = 10; p = 2 * MX / n
            with h.fino(.8): h.plano([(-MX, -Y + .010, 7.175), (MX, -Y + .010, 7.175), (MX, -Y + .010, 7.31), (-MX, -Y + .010, 7.31)], 'fierro_q')
            for i in range(n): concha(h, -MX + p * (i + .5), Y, p)
            orilla = curva([(-MX, 7.84), (-1.90, 7.78), (-1.77, 7.70), (-1.60, 7.655), (-1.42, 7.67), (-1.24, 7.75), (-1.05, 7.90), (-.88, 8.05), (-.72, 8.13), (-.57, 8.115), (-.45, 8.03)], 2)
            silueta = [(-MX, 7.47), (-.16, 7.47), (-.17, 7.60), (-.30, 7.61), (-.45, 7.60), (-.62, 7.68), (-.70, 7.80), (-.66, 7.92), (-.52, 7.96)] + [tuple(q) for q in orilla[::-1][1::2]]
            for q in (-1, 1):
                c = [(q * x, z) for x, z in silueta][::-q]; h.losa(c, -Y - .022, -Y + .022, 'fierro_q'); T = lambda P, R, y, mat='fierro_luz_q', n=4: h.tubo([(q * x, -Y - y, z) for x, z in P], list(np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R)), mat, n=n, tapas=False)
                L = lambda P, w, y=.034, mat='fierro_luz_q', fino=.5: cinta(h, [(q * x, z) for x, z in P], w, mat, y=-Y - y, fino=fino)
                T(np.vstack([orilla[::2], voluta(-.565, 7.985, .125, .026, 20, -500, 10)]), (.040, .044, .046, .050, .044, .028, .018), .022); L([(x, z - .092) for x, z in orilla[1:15:2]], (.022, .030, .022), .028, 'fierro_q')
                T(np.vstack([[(-.63, 8.02), (-.745, 7.93), (-.765, 7.79), (-.69, 7.66)], voluta(-.555, 7.605, .068, .016, 165, 165 + 460, 7)]), (.022, .044, .044, .032, .018), .034); T(np.vstack([[(-.66, 7.72), (-.52, 7.715), (-.41, 7.665), (-.30, 7.655)], voluta(-.305, 7.735, .080, .018, -90, -90 + 480, 8)]), (.014, .038, .034, .018), .036)
                L(curva([(-1.02, 7.90), (-.90, 8.055), (-.74, 8.165), (-.58, 8.15), (-.47, 8.07)], 2), (.02, .10, .13, .10, .02), .060, fino=.6)
                for x, z, R in ((-1.895, 7.905, .066), (-1.21, 7.885, .056), (-1.880, 7.625, .050)): L(voluta(x, z, R, .012, -90, 300, 8), (.044, .034, .018), .030)
                # la palma: el tallo cruza la lira y abre sus hojas de hoz
                L(curva([(.12, 7.70), (-.06, 7.96), (-.26, 8.24), (-.44, 8.40), (-.62, 8.47)], 2), (.040, .050, .050, .040))
                for k, P in enumerate(([(-.58, 8.46), (-.79, 8.500), (-.95, 8.38), (-1.00, 8.17)], [(-.50, 8.43), (-.70, 8.44), (-.84, 8.32), (-.875, 8.12)], [(-.42, 8.38), (-.59, 8.38), (-.71, 8.26), (-.735, 8.09)], [(-.33, 8.31), (-.48, 8.31), (-.585, 8.20), (-.605, 8.06)], [(-.58, 8.46), (-.73, 8.54), (-.85, 8.66)], [(-.42, 8.40), (-.53, 8.52), (-.60, 8.68)], [(-.30, 8.29), (-.36, 8.44), (-.37, 8.62)])): L(curva(P, 2), (.026, .078, .066, .008), .036 + .003 * k)
                L(curva([(-.05, 7.70), (-.170, 7.80), (-.185, 7.95), (-.115, 8.10), (-.125, 8.24), (-.195, 8.32)], 2), (.036, .066, .058, .042, .046, .020), .046); L(voluta(-.175, 8.30, .046, .012, -40, 300, 6), (.036, .018), .048)
            for x in (-.055, 0, .055): cinta(h, [(x, 7.86), (x, 8.29)], .013, 'fierro_luz_q', y=-Y - .040, fino=.3)
            cinta(h, [(-.165, 8.285), (0, 8.305), (.165, 8.285)], .044, 'fierro_luz_q', y=-Y - .050, fino=.5); h.bulto(0, -Y - .045, 7.80, .092, .045, .100, 'fierro_luz_q', n=7, m=4); h.caja(-.165, -Y - .062, 7.47, .165, -Y + .02, 7.535, 'fierro_luz_q'); h.caja(-.115, -Y - .050, 7.535, .115, -Y + .015, 7.665, 'fierro_q'); h.caja(-.145, -Y - .060, 7.665, .145, -Y + .02, 7.70, 'fierro_luz_q')
        t = radians(-67.5 + 45 * j)
        with h.en(5.28 * cos(t), 5.28 * sin(t), 0, -67.5 + 45 * j + 90):   # el poste de la esquina, con su palmeta parada
            b = lambda w, z: (w, w * .3, z); fuste(h, [b(.02, 6.97), b(.06, 7.01), b(.044, 7.09), b(.044, 7.36), b(.070, 7.40), b(.070, 7.46), b(.048, 7.49), b(.048, 7.80), b(.074, 7.85), b(.034, 7.92), b(.02, 8.02)], 'fierro_q')
            for i, (a, R, w) in enumerate(((78, .17, .070), (-78, .17, .070), (48, .26, .088), (-48, .26, .088), (22, .34, .094), (-22, .34, .094), (0, .43, .100))): u, v = sin(radians(a)), cos(radians(a)); s = np.sign(a); cinta(h, curva([(.02 * u, 7.90 + .02 * v), (R * .5 * u - s * .012, 7.90 + R * .52 * v), (R * .84 * u, 7.90 + R * .86 * v), (R * u + s * .022, 7.90 + R * v - abs(s) * .012)], 2), (.024, w * .62, w, .020), 'fierro_luz_q', y=-.030 - .006 * i, fino=.7)
            h.bulto(0, -.055, 7.90, .040, .030, .040, 'fierro_luz_q', n=6, m=3)
DOMO = [(3.80, 7.66), (3.72, 7.80), (3.56, 8.02), (3.32, 8.26), (3.02, 8.50), (2.62, 8.77), (2.14, 9.01), (1.60, 9.22), (1.08, 9.37), (.66, 9.46)]
def domo(h):
    h.barrido(regular(0, 0, 0.02), [(AE - .0, 7.50), (3.70, 7.62)], 'domo_q')
    for j in LADO:
        with h.en(0, 0, 0, 45 * j):
            L = np.r_[0, np.cumsum([hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(DOMO, DOMO[1:])])]; h.malla([[(x * a * TA, -a, z) for x in (-1, 1)] for a, z in DOMO], 'escama_q', m=lambda i, k, p: (p[0], L[i]))
        t = radians(-67.5 + 45 * j); r = 1 / cos(pi / 8); h.tubo([(a * r * cos(t), a * r * sin(t), z + .01) for a, z in DOMO], .042, 'domo_q', n=5, tapas=False)
def linternilla(h):
    O = lambda P, mat='fierro_q', **k: h.torno(P, mat, n=8, suave=False, g=22.5, **k); r = 1 / cos(pi / 8)
    O([(.72 * r, 9.38), (.72 * r, 9.46), (.64 * r, 9.50), (.62 * r, 9.76), (.68 * r, 9.80), (.68 * r, 9.86), (.0, 9.90)], 'domo_q')
    for k in range(8):
        t = radians(22.5 + 45 * k); c, s = cos(t), sin(t); p = lambda q, z: (q * c, q * s, z)
        h.tubo([p(q, z) for q, z in voluta(.80, 9.60, .13, .03, 250, 250 + 420, 10)], list(np.linspace(.038, .022, 11)), 'fierro_q', n=4, tapas=False); h.tubo([p(q, z) for q, z in curva([(.72, 9.86), (.70, 10.00), (.62, 10.10), (.66, 10.20)], 2)], [.030, .028, .024, .020, .018, .016, .014], 'fierro_q', n=4)
        with h.en(.50 * c, .50 * s): h.torno([(.055, 9.86), (.055, 9.93), (.036, 9.97), (.031, 10.92), (.050, 10.95), (.040, 10.99), (.070, 11.10)], 'fierro_q', n=6)
        with h.en(0, 0, 0, 45 * k):
            m = .50 * cos(pi / 8); w = m * TA; A = [(-w, 11.32), (-w, 11.06)] + [(-w + .03 + (w - .03) * (1 - cos(a)), 11.06 + .13 * sin(a)) for a in np.linspace(0, pi, 7)] + [(w, 11.06), (w, 11.32)]; h.losa(A, -m - .025, -m + .025, 'fierro_q')
        h.tubo([p(.66, 11.62), p(.74, 11.74), p(.80, 11.86), p(.90, 11.92), p(.94, 11.88)], [.060, .075, .058, .034, .008], 'fierro_luz_q', n=5); u = radians(45 * k); h.bola(.72 * cos(u), .72 * sin(u), 11.70, .068, 'foco_q', n=8, m=5); h.tubo([(.60 * cos(u), .60 * sin(u), 11.66), (.63 * cos(u), .63 * sin(u), 11.86), (.70 * cos(u), .70 * sin(u), 11.95), (.75 * cos(u), .75 * sin(u), 11.93)], [.05, .055, .035, .008], 'fierro_luz_q', n=4)
    O([(.50 * r, 11.28), (.56 * r, 11.31), (.70 * r, 11.46), (.74 * r, 11.50), (.74 * r, 11.57), (.68 * r, 11.61), (.68 * r, 11.655), (.58 * r, 11.68), (.58 * r, 11.72)]); h.tapa(regular(0, 0, .5), 11.29, 'fierro_q', abajo=True)
    K = [(.575, 11.70), (.585, 11.88), (.56, 12.10), (.50, 12.32), (.40, 12.50), (.26, 12.64), (.12, 12.70)]
    for j in LADO:
        with h.en(0, 0, 0, 45 * j): L = np.r_[0, np.cumsum([hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(K, K[1:])])]; h.malla([[(x * a * TA, -a, z) for x in (-1, 1)] for a, z in K], 'escama_q', m=lambda i, k, p: (p[0], L[i]))
        t = radians(22.5 + 45 * j); h.tubo([(a * r * cos(t), a * r * sin(t), z + .006) for a, z in K], .022, 'domo_q', n=4, tapas=False)
    h.torno([(.14, 12.68), (.12, 12.74), (.10, 12.76), (.10, 12.86), (.04, 12.90), (.03, 12.95), (.075, 12.975), (.098, 13.03), (.075, 13.09), (.02, 13.13), (.012, 13.5), (0, 14.0)], 'fierro_q', n=10)

def modela(h):
    from pathlib import Path
    import centro_figuras as F
    M = F.piezas(Path.home() / 'Movies/agua-gdl/ciudad-3d/hitos')
    with h.en(0, 0, 0, GIRO):
        base(h); barandales(h); alero(h); domo(h); crestas(h); linternilla(h); focos(h); candil(h)
        for j in ESCALERA:
            with h.en(0, 0, 0, 45 * j): escalera(h)
        for j in LADO:
            with h.en(0, 0, 0, 45 * j): friso(h)
            t = -67.5 + 45 * j
            with h.en(RC * cos(radians(t)), RC * sin(radians(t)), 0, t + 90): columna(h, j, M[('siringa', 'pandero', 'velo', 'cantaro', 'siringa', 'pandero', 'cantaro', 'velo')[j]], j >= 4); mensula(h)
        for a in _E: x, y = 5.20 * cos(radians(a)), 5.20 * sin(radians(a)); h.torno([(.15, -.02), (.15, .012), (.105, .014)], 'fierro_q', x, y, n=10); h.tapa(circulo(x, y, .105, 10), .014, 'piso_foco_q')   # los reflectores del piso
        h.repite(lambda: campana(h), [(AC * sin(radians(45 * j)), -AC * cos(radians(45 * j)), 5.10) for j in LADO])
def lejos(h):
    m = 'v'
    with h.en(0, 0, 0, GIRO):
        h.torno([(4.7, -.4), (4.7, 1.6)], m, n=8, suave=False, g=22.5); h.tapa(regular(0, 0, 4.3), 1.6, m)
        for j in LADO: t = radians(22.5 + 45 * j); c, s = RC * cos(t), RC * sin(t); h.caja(c - .14, s - .14, 1.6, c + .14, s + .14, 7.1, m)
        h.torno([(4.2, 7.0), (5.25, 7.1), (5.25, 7.9), (3.8, 7.8), (3.0, 8.5), (1.6, 9.2), (.7, 9.5), (.55, 11.3), (.8, 11.7), (.5, 12.4), (0, 13)], m, n=8, suave=False, g=22.5)
def suelo(s): s.tapa(rect(-300, -300, 300, 300), 0, 'plaza')
