"""La Minerva: la estatua (minerva_figura.py), su pedestal, el muro con letras, la pila y la glorieta con sus arriates.
Ejes: x a la derecha de quien la ve de frente, y hacia adentro, z desde la calle; x 0 es el eje del pedestal y y 0 su frente. Medido en doce fotos de Commons con sus cámaras resueltas y contra la planta de OpenStreetMap; los arriates, en una foto aérea de diciembre de 2024."""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from pathlib import Path
import numpy as np
from mathutils.geometry import tessellate_polygon
from kit import circulo, rect
from arcos import LETRAS
import escultura as es, minerva_figura as mf
CENTRO, GIRO, CP = (-4022.15, 452.1), -92.81, (.13, -3.7)   # CP: el centro de la pila
AG, RP = .40, 25.75   # el agua (18 cm más alta que en las fotos, para que tape el suelo pintado, que va en declive) y el radio de la pila por dentro
def _r(p): a = radians(GIRO); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
def _v(ojo, mira, f, giro=0, tam=(1920, 1080)): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=0)
def desnivel(dx, dy): return -.0107 * dx - .0038 * dy   # la calle baja hacia el oriente
def piso(x, y): p = _r((x, y, 0)); return desnivel(p[0], p[1])
VISTAS = {'frente': _v(*mf.FR), 't6': _v(*mf.T6), 'atras': _v(*mf.AT), 'perfil': _v(*mf.PE), 'l': _v(*mf.PL),
    'h': _v((26.75, -60.36, 1.82), (1.94, -5.92, 6.43), 23.78, .83, (1920, 1272)), 'b': _v((-7.69, -9.24, 11.26), (24.67, 39.17, -3.2), 70.03, -.58), 'c': _v((-8.16, -9.16, 11.32), (27.18, 38.4, 1.87), 43.51, .2, (1920, 3413)), 'd': _v((-21.69, -29.52, 13.16), (12., 18.7, 1.35), 70.19, -1.11), 'e': _v((-2.14, -111.29, 63.57), (-.59, -58.47, 35.15), 73.73, -1.91), 'f': _v((-3.41, -34.11, 26.17), (1.65, 17.64, -3.76), 70.59, .87),
    'uno': _v((-22, -34, 10), (0, 0, 5.5), 34), 'dos': _v((26, -26, 9), (0, 0, 5.5), 34), 'cara': _v((-3.5, -9, 9.6), (-.1, .8, 10.9), 16, 0, (1000, 1200)), 'torso': _v((-4.5, -14, 7), (-.05, 1, 9), 18, 0, (1000, 1200)), 'arriba': _v((0, -8, 90), (0, -2, 0), 52, 0, (1400, 1400))}
CA, DO, BL, RO, MO = (1., .72, .42), (1., .86, .6), (.96, .97, 1.), (1., .66, .58), (.55, .40, 1.)
_L = [((q * 9, -13, .6), (q * .3, .9, 8.6), DO, 5200, 46) for q in (-1, 1)] + [((q * 13, 13, .6), (0, 1.5, 8.6), DO, 3600, 46) for q in (-1, 1)] + [((q * x, -4.2, .5), (q * x, .4, 2.1), RO, 260, 128) for q in (-1, 1) for x in (2.6, 5.0, 7.4, 9.8, 12.2)] + [((0, -3.6, .5), (0, 0, 2.6), RO, 300, 90)] + [((q * x, 7., .5), (q * x, 2.5, 2.), RO, 260, 128) for q in (-1, 1) for x in (3, 7, 11)]
_L += [((CP[0] + 17.4 * cos(t), CP[1] + 17.4 * sin(t), .5), (CP[0] + 21 * cos(t), CP[1] + 21 * sin(t), 2.), MO, 420, 150) for t in np.radians(np.arange(8, 180, 20))] + [((q * 9, -20, 3.2), (q * 9, -20, 0), MO, 420, 150) for q in (-1, 1)]
LUCES = [(_r(a), _r(b), *c) for a, b, *c in _L]
yf = lambda z: .266 + (z - .639) * .1774   # las caras del muro van inclinadas: frente
yb = lambda z: 2.71 - (z - .639) * .1774   # y espalda

def lluvia(ancho, alto, k, semilla, vanos=(), base='#cfcbc2'):
    """El muro pintado de claro y escurrido: rayas negras que bajan de la orilla y de las letras, manchas junto a los vanos y juntas apenas marcadas. k: pixeles por metro."""
    az = np.random.default_rng(semilla); W, H = round(ancho * k), round(alto * k); x, z = (np.arange(W) + .5) / k, (np.arange(H) + .5) / k; I = np.ones((H, W)); b = lambda n, s: np.convolve(az.random(n + 2 * s), np.ones(2 * s + 1) / (2 * s + 1), 'valid')[:n]
    for i in range(round(ancho * 5)):   # rayas
        c, w, l, f = az.random() * ancho, .012 + .05 * az.random() ** 2, alto * (.25 + .75 * az.random()), .10 + .26 * az.random(); q = np.exp(-((x[None] - c - .02 * np.sin(z[:, None] * 5 + i)) / w) ** 2) * np.clip((z[:, None] - (alto - l)) / (.6 * l), 0, 1); I *= 1 - f * q
    I *= .95 + .1 * b(W, 6)[None]; I *= 1 - .22 * np.exp(-z[:, None] / .22) * (.6 + .8 * b(W, 9)[None]); I *= 1 - .20 * np.exp(-(alto - z[:, None]) / .05)
    for j in range(1, 5): I[abs(z - j * alto / 5) < .55 / k] *= .93
    for c in np.arange(.45, ancho, .9): I[:, abs(x - c) < .55 / k] *= .95
    C = I[..., None] * _c(base); pardo = _c('#6b5a41')
    for a, d, t in vanos:   # el agua que salpica a los lados de cada vano
        m = np.clip(1 - np.maximum(np.maximum(a - x[None], x[None] - d), 0) / (.95 * np.clip(1 - z[:, None] / 1.0, .08, 1) ** 2), 0, 1) * np.clip(1.25 - z[:, None] / (t + .1), 0, 1); C = C * (1 - .62 * m[..., None]) + pardo * I[..., None] * (.62 * m[..., None])
    return np.clip(C, 0, 1).astype(np.float32)
def _c(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def escurrido(k=70):   # el fondo de los vanos: concreto mojado con lama
    az = np.random.default_rng(5); W, H = round(4.05 * k), round(1.25 * k); x = (np.arange(W) + .5) / k; z = (np.arange(H) + .5) / k; r = np.zeros(W)
    for i in range(46): r += (az.random() - .45) * np.exp(-((x - az.random() * 4.05) / (.02 + .09 * az.random())) ** 2)
    f = np.clip(.5 + .55 * r[None] * (.7 + .3 * np.sin(z[:, None] * 3 + r[None] * 4)), 0, 1)[..., None]; return (_c('#3a3327') * (1 - f) + _c('#8f7c58') * f).astype(np.float32)
def bloques(k=100):   # la piedra del pedestal: bloques derechos, juntas alineadas
    az = np.random.default_rng(8); a, b = .4533, .60; W, H = round(6 * a * k), round(7 * b * k); I = np.ones((H, W, 3)) * _c('#a0a5a8'); X, Z = np.meshgrid((np.arange(W) + .5) / k, (np.arange(H) + .5) / k); i, j = (X / a).astype(int), (Z / b).astype(int); t = .90 + .2 * az.random((8, 7)); I *= t[np.minimum(j, 7), np.minimum(i, 6)][..., None]
    for c in range(50): u, l = az.random() * W / k, .4 + 1.6 * az.random(); I *= 1 - (.03 + .08 * az.random()) * (np.exp(-((X - u) / (.015 + .05 * az.random())) ** 2) * np.clip((Z % 4.2 - (4.2 - l)) / l, 0, 1))[..., None]
    q = np.minimum(np.minimum(X % a, a - X % a), np.minimum(Z % b, b - Z % b)) * k; I *= (.62 + .38 * np.clip(q / 1.1, 0, 1))[..., None]; return np.clip(I, 0, 1).astype(np.float32)
VANOS = ((-8.2, -4.25), (4.55, 8.55))
def materiales(mt):
    mt.liso('taco_m', '#b7c0bb', '#98a39d', grano=.25, mancha=.25, sucio=.45, bump=.3, veta=.3, cerca=.4, costra=-.2); mt.liso('bronce_m', '#acbcbc', '#8fa2a2', grano=.16, mancha=.22, sucio=.42, bump=.22, veta=.18, cerca=.42, costra=-.20); mt.liso('losa_m', '#8a9292', '#727a7a', grano=.25, mancha=.25, sucio=.5, bump=.3, veta=.2, cerca=.4, costra=-.25); mt.liso('firma_m', '#a5854a', mancha=.1)
    mt.pintado('muro_m', lluvia(24.25, 2.36, 64, 3, [(a + 11.9, b + 11.9, 1.22) for a, b in VANOS]), 24.25, 2.36, sucio=.3, mancha=.1, repite=False); mt.pintado('atras_m', lluvia(24.25, 2.36, 48, 9), 24.25, 2.36, sucio=.3, mancha=.12, repite=False); mt.liso('tapa_m', '#b9bab8', '#a3a5a4', grano=.12, mancha=.25, sucio=.3, costra=.12); mt.pintado('vano_m', escurrido(), 4.05, 1.25, sucio=.4, mancha=.1, repite=False); mt.liso('zoclo_m', '#7b7a73', '#5d5c56', mancha=.4, sucio=.5, veta=.3)
    mt.pintado('pedestal_m', bloques(), 2.72, 4.2, sucio=.3, mancha=.16); mt.liso('escalon_m', '#a0a5a7', '#878c8e', mancha=.3, sucio=.4, veta=.3); mt.liso('letra_m', '#5d5548', '#4c463c', mancha=.2, sucio=.2); mt.liso('nombre_m', '#b39a68', '#957e50', mancha=.2, sucio=.15); mt.brisa('cortina_m', 241); mt.brisa('penacho_m', 242)
    mt.agua('agua_m', '#1d2b30', '#33474b'); mt.liso('orilla_m', '#a3a19b', '#85837e', mancha=.35, sucio=.45, veta=.2, costra=.15); mt.pasto('pasto_m', '#53733a', '#728f4b'); mt.liso('andador_m', '#c9b3a8', '#bba497', grano=.1, mancha=.2, sucio=.2); mt.liso('tierra_m', '#96594c', '#83493f', grano=.3, mancha=.2, sucio=.3); mt.liso('nochebuena_m', '#a81c28', '#cf3040', grano=.45, mancha=.35, sucio=.6, bump=.4, cerca=.5); mt.hojas('mata_m', '#35532a', '#4d6e33', '#6b8a3e'); mt.hojas('dorada_m', '#7f8f2f', '#a9b43c', '#c6c84e'); mt.liso('agave_m', '#8fa99a', '#a9beac', mancha=.2, sucio=.45, cerca=.6); mt.liso('piedra_m', '#d9d5ca', '#c6c1b4', mancha=.25, sucio=.4); mt.liso('lampara_m', '#5e6163', '#474a4c', luz='#c9b8ff', brillo=1.2)

# ---- piezas ----
def cara(h, P, mat, uv=None):   # polígono plano, contra el reloj visto de afuera; uv: sus coordenadas de trama
    q = np.array(P, float); n = np.cross(q[1] - q[0], q[2] - q[1]); n /= np.linalg.norm(n); u = (q[1] - q[0]) / np.linalg.norm(q[1] - q[0]); w = np.cross(n, u); k = h.carta(); ix = [h.v(tuple(p), tuple(n), (float(p @ u), float(p @ w)), uv[i] if uv else (float(p @ u), float(p @ w)), k) for i, p in enumerate(q)]; h.f(ix, h._m(mat))
def renglon(h, t, x, z, E, plano, mat, ancho=None, sep=.16, gordo=.13):
    """Letras a trazos sobre plano(u, z) → (x, y, z), con el afuera hacia -y; x es su centro."""
    an = [E * (.36 if c == ' ' else LETRAS[c][0]) for c in t]; ai = E * sep if ancho is None else (ancho - sum(an)) / (len(t) - 1); u = x - (sum(an) + ai * (len(t) - 1)) / 2; k, m = h.carta(), h._m(mat)
    for c, w in zip(t, an):
        for tr in LETRAS[c][1] if c != ' ' else ():
            for (a, b), (d, e) in zip(tr, tr[1:]):
                l = hypot(d - a, e - b)
                if l < 1e-6: continue
                r = gordo * (.46 + .54 * abs(e - b) / l) / 2 if c != '·' else .075; p, q = -(e - b) / l * r, (d - a) / l * r; f = r * .5; ux, uz = (d - a) / l * f, (e - b) / l * f
                h.f([h.v(plano(u + E * i, z + E * j), (0, -.985, .17), (u + E * i, z + E * j), (u + E * i, z + E * j), k) for i, j in ((a - ux - p, b - uz - q), (d + ux - p, e + uz - q), (d + ux + p, e + uz + q), (a - ux + p, b - uz + q))], m)
        u += w + ai
def muro(h):
    X0, X1, Z0, Z1 = -11.90, 12.34, .639, 2.956; uv = lambda P: [(x + 11.9, z - Z0) for x, y, z in P]; f = lambda x, z, d=0: (x, yf(z) + d, z)
    for (a, b), (x0, x1) in zip(VANOS, ((X0, -1.2), (1.2, X1))):
        t = 1.86
        for p, q, z0 in ((x0, a, Z0), (b, x1, Z0), (a, b, t)): P = [f(p, z0), f(q, z0), f(q, Z1), f(p, Z1)]; cara(h, P, 'muro_m', uv(P))
        d = .30; P = [f(a, Z0, d), f(b, Z0, d), f(b, t, d), f(a, t, d)]; cara(h, P, 'vano_m', [(x - a, z - Z0) for x, y, z in P]); cara(h, [f(a, Z0), f(a, Z0, d), f(a, t, d), f(a, t)], 'vano_m', [(0, 0), (d, 0), (d, 1.2), (0, 1.2)]); cara(h, [f(b, Z0, d), f(b, Z0), f(b, t), f(b, t, d)], 'vano_m', [(0, 0), (d, 0), (d, 1.2), (0, 1.2)]); cara(h, [f(a, t, d), f(b, t, d), f(b, t), f(a, t)], 'zoclo_m')
        h.caja(a - .03, yf(t) - .06, t - .02, b + .03, yf(t) + .02, t + .035, 'tapa_m', base='zoclo_m')   # el labio por donde cae el agua
        for g in (x0, (x0 + x1) / 2): P = [(g + (x1 - x0) / 2, yb(Z0), Z0), (g, yb(Z0), Z0), (g, yb(Z1), Z1), (g + (x1 - x0) / 2, yb(Z1), Z1)]; cara(h, P, 'atras_m', uv(P)); cara(h, [(g, yf(Z1), Z1), (g + (x1 - x0) / 2, yf(Z1), Z1), (g + (x1 - x0) / 2, yb(Z1), Z1), (g, yb(Z1), Z1)], 'tapa_m')
    for x, s in ((X0, 1), (X1, -1)): P = [(x, yf(Z0), Z0), (x, yb(Z0), Z0), (x, yb(Z1), Z1), (x, yf(Z1), Z1)]; P = P[::-1] if s > 0 else P; cara(h, P, 'atras_m', [(y + 3, z - Z0) for x_, y, z in P])
    c = [(X0 - .02, .24), (X1 + .02, .24), (X1 + .02, 2.74), (X0 - .02, 2.74)]
    with h.fino(.5): h.barrido(c, [(.40, .1), (.36, .47), (.0, Z0)], 'zoclo_m')
    for x in (-10.6, 10.9): h.caja(x - .42, 1.22, Z1, x + .42, 1.80, Z1 + .05, 'losa_m'); h.caja(x - .36, 1.27, Z1 + .05, x + .36, 1.75, Z1 + .075, 'tapa_m')
    cu = lambda u, z: (u, yf(z) - .012, z)
    with h.fino(1.5): renglon(h, 'JUSTICIA·SABIDURIA·Y·FORTALEZA', -6.62, 2.40, .40, cu, 'letra_m', 10.0, gordo=.15); renglon(h, '·CUSTODIAN·A·ESTA·LEAL·CIUDAD·', 6.72, 2.40, .40, cu, 'letra_m', 10.6, gordo=.15)
NOMBRES = (('FRANCISCO·JAVIER·GAMBOA', 2.58), ('VALENTIN·GOMEZ·FARIAS', 2.52), ('·JOSE·JUSTO·CORRO·', 2.12), ('·MARIANO·OTERO·', 2.0), ('·IGNACIO·L·VALLARTA·', 2.36), ('·PEDRO·OGAZON·', 2.0), ('MATIAS·L·MOTA·PADILLA', 2.5), ('·ANDRES·CAVO·', 2.0), ('·LUIS·PEREZ·VERDIA·', 2.3))
def pedestal(h):
    b, t = 1.364, 1.327
    for P in ([(-b, 0, 0), (b, 0, 0), (t, .024, 4.2), (-t, .024, 4.2)], [(b, 0, 0), (b, 2.99, 0), (t, 2.966, 4.2), (t, .024, 4.2)], [(b, 2.99, 0), (-b, 2.99, 0), (-t, 2.966, 4.2), (t, 2.966, 4.2)], [(-b, 2.99, 0), (-b, 0, 0), (-t, .024, 4.2), (-t, 2.966, 4.2)]): w = hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]); cara(h, P, 'pedestal_m', [(0, 0), (w, 0), (w - .04, 4.2), (.04, 4.2)])
    h.tapa(rect(-t, .024, t, 2.966), 4.2, 'tapa_m'); h.prisma(rect(-1.238, .153, 1.238, 2.838), 4.2, 4.548, 'escalon_m')
    for i in range(1, 6): x = -1.238 + 2.476 * i / 6; [cara(h, [(x - .006, y, 4.2), (x + .006, y, 4.2), (x + .006, y, 4.548), (x - .006, y, 4.548)][::d], 'losa_m') for y, d in ((.149, 1), (2.842, -1))]; y = .153 + 2.685 * i / 6; [cara(h, [(u, y - .006, 4.2), (u, y + .006, 4.2), (u, y + .006, 4.548), (u, y - .006, 4.548)][::d], 'losa_m') for u, d in ((1.242, 1), (-1.242, -1))]
    with h.fino(1.8):
        for i, (n, w) in enumerate(NOMBRES): renglon(h, n, 0, 3.86 - i * .336, .15, lambda u, z: (u, .0057 * z - .006, z), 'nombre_m', w, gordo=.15)
def estatua(h):
    r = mf.piezas(Path('~/Movies/agua-gdl/ciudad-3d/hitos').expanduser())
    with h.fino(2.1): es.mete(h, *r['cuerpo'], 'bronce_m')
    with h.fino(2.7): es.mete(h, *r['cabeza'], 'bronce_m')
    c = es.suave([(-1.05, .33), (0, .28), (.88, .31), (1.03, .55), (1.06, 1.4), (1.02, 2.35), (.72, 2.80), (0, 2.90), (-.62, 2.86), (-1.05, 2.5), (-1.23, 1.9), (-1.22, .95), (-1.05, .33)], 3)[:-1].tolist(); h.barrido(c, [(0, 4.548), (.02, 4.58), (.02, 4.69), (-.02, 4.72)], 'losa_m'); h.tapa([(x, y) for x, y in c], 4.715, 'losa_m')
    with h.fino(1.7):
        L = np.array([(-.78, 1.02, 4.70), (-.905, .95, 7.2), (-1.01, .885, 9.4), (-1.128, .825, 11.80)]); h.tubo(es.suave(L, 3).tolist(), .043, 'bronce_m', 8, tapas=False)   # la lanza
        h.torno([(.043, 11.72), (.062, 11.745), (.070, 11.80), (.070, 11.84), (.062, 11.885), (.043, 11.91), (.038, 11.93), (.043, 12.06)], 'bronce_m', -1.13, .82, 0, 10)
        P = lambda z: np.array([-1.13 - .035 * (z - 11.84) / .84, .82 - .03 * (z - 11.84) / .84]); F = []
        for z, a, g in ((12.03, .05, .05), (12.055, .072, .078), (12.09, .072, .078), (12.35, .045, .05), (12.55, .02, .022), (12.68, .003, .003)): q = P(z); F.append([(q[0] + a * cos(t) if abs(cos(t)) > .5 else q[0], q[1] + g * sin(t) if abs(sin(t)) > .5 else q[1], z) for t in (-pi, -pi / 2, 0, pi / 2, pi)])
        h.malla(F, 'bronce_m', suave=False)
        C = (.90, 1.2, 6.45); A = [2 * pi * i / 56 for i in range(57)]; perfil = [(.02, .072), (.4, .066), (.8, .045), (1.1, .012), (1.19, -.008), (1.205, -.030), (1.200, -.052), (1.205, -.064), (1.235, -.070), (1.256, -.086), (1.264, -.112), (1.258, -.140), (1.235, -.158), (1.17, -.14), (.9, -.065), (.5, -.035), (.02, -.025)]
        for tr in (perfil[:6], perfil[5:14], perfil[13:]): h.malla([[(C[0] + x, C[1] + q * cos(t), C[2] - q * sin(t)) for t in A] for q, x in tr], 'bronce_m', cerrada=True)   # el escudo
        P, T, N = r['medusa']; e = .55; es.mete(h, P * (e, 1, 1) + (.962, 1.29, 6.352), T, (lambda n: n / np.linalg.norm(n, axis=1, keepdims=True))(N / (e, 1, 1)), 'bronce_m', .3)
        h.malla([[(.885 + x0, .40 + x0, z), (.895 + x0, 2.21 - x0, z), (.55 - x0, 2.22 - x0, z), (.54 - x0, .41 + x0, z), (.885 + x0, .40 + x0, z)] for z, x0 in ((4.71, .03), (4.95, .012), (5.145, 0), (5.16, -.012))], 'taco_m', suave=False); cara(h, [(.552, .398, 5.16), (.873, .388, 5.16), (.883, 2.222, 5.16), (.562, 2.232, 5.16)], 'taco_m')   # el taco del escudo
        for P in ('552 952 540 950 522 958 517 975 527 984 542 976 552 955 552 978 560 982', '568 960 574 958 574 980 582 982', '588 962 588 980 596 982', '587 951 589 953', '614 962 602 964 598 976 606 982 614 974 615 963 616 981 622 980', '632 958 630 968 638 976 632 986 620 984', '640 984 610 990 560 992 525 993 512 1003'):   # la firma de Joaquín Arias, leída en la foto
            q = list(map(float, P.split())); q = [(.42 + (u - 178) * .0036, 5.16 - (w - 930) * .0036) for u, w in zip(q[::2], q[1::2])]; h.tubo([(.899 + (5.16 - z) * .067, y, z) for y, z in (es.suave(q, 3).tolist() if len(q) > 2 else q)], .013, 'firma_m', 5)
    with h.fino(1.9): es.mete(h, *r['vibora'], 'bronce_m')
    with h.fino(2.4): es.mete(h, *r['hocico'], 'bronce_m')
def polar(r, t, c=CP): return c[0] + r * cos(t), c[1] + r * sin(t)
def pila(h):
    az = np.random.default_rng(4); n = 96
    with h.fino(.14): h.tapa(circulo(*CP, RP + .1, n), AG, 'agua_m')
    with h.fino(.5):
        for i in range(8): h.torno([(RP + .56, .5), (RP + .56, .74), (RP + .5, .78), (RP + .05, .78), (RP, .73), (RP - .02, .3)], 'orilla_m', *CP, 0, 12, a=(45 * i, 45 * i + 45))
        t = np.radians(np.arange(-2, 183, 5)); h.tubo([(*polar(18.8, a), AG + .03) for a in t[:19]], .06, 'lampara_m', 4); h.tubo([(*polar(18.8, a), AG + .03) for a in t[18:]], .06, 'lampara_m', 4)
    with h.fino(.02):
        t = np.radians(np.arange(-1.5, 182, 4.1)); V = (0, .35, 1)   # el medio círculo de chorros, atrás de ella
        for r, a, u in ((18.8, 3.5, 0.), (19.4, 2.9, 37.)): h.malla([[(*polar(r + .28 * v, b), AG + a * v) for b in t] for v in V], 'cortina_m', m=lambda i, j, p: (u + r * t[j], V[i]))
        for r in (17.6, 20.2): h.malla([[(*polar(q, b), AG + .04) for b in t] for q in (18.9, r)], 'cortina_m', m=lambda i, j, p: (18.9 * t[j], .72 * i))   # la espuma
        for a, b in VANOS: h.malla([[(a + (b - a) * i / 8, yf(1.86) - .07 - .42 * s ** .5, 1.86 - (1.86 - AG) * s) for i in range(9)] for s in (1, .6, .25, 0)], 'cortina_m', m=lambda i, j, p: (p[0], (.42, .3, .15, .02)[i]))   # el agua que cae de los vanos
        for q in (-1, 1):
            x, y = polar(18.8, 0 if q > 0 else pi); y -= .7   # los dos grandes de las puntas
            for g in (0, 60, 120): c, s = cos(radians(g)), sin(radians(g)); h.malla([[(x + d * c, y + d * s, AG + 6. * v) for d in (-1.7, 0, 1.7)] for v in (0, .25, .5, .75, 1)], 'penacho_m', m=lambda i, j, p: ((j - 1) * .85, i / 4))
            c = (q * 9. - .1, -20.4)   # las dos estrellas de enfrente
            for j in range(11):
                a = 2 * pi * (j + .3 * az.random()) / 11; L = 3.4 + 1.5 * az.random(); Z = 1.7 + .8 * az.random(); e = np.array([cos(a), sin(a), 0]); S = np.linspace(0, 1, 9); C = [np.array([c[0], c[1], AG]) + e * L * s + np.array([0, 0, 4 * Z * s * (1 - s)]) for s in S]
                for o in ((-sin(a), cos(a), 0), (0, 0, 1)): h.malla([[tuple(p + np.array(o) * d) for d in (-.6, 0, .6)] for p in C], 'penacho_m', m=lambda i, j, p: ((j - 1) * .75, S[i] * .9))
    with h.fino(.6):
        for x, y in [(-10. + 1.85 * i, -4.4) for i in range(10)] + [(x, -.75) for x in (-7.1, -6., -5., 5.2, 6.3, 7.4)]: h.caja(x - .13, y - .1, AG - .05, x + .13, y + .1, AG + .2, 'lampara_m')

# ---- la glorieta ----
R1, R2, CA2 = 34.1, 36.5, (0., -2.3)   # el pasto llega a R1 y el andador a R2, alrededor de CA2
def alto(x, y):   # el pasto sube de la calle a la orilla de la pila
    r, a = hypot(x - CP[0], y - CP[1]), atan2(y - CA2[1], x - CA2[0]); e = polar(R1, a, CA2); R = hypot(e[0] - CP[0], e[1] - CP[1]); t = min(1., max(0., (r - RP - .5) / (R - RP - .5))); return .74 * (1 - t) + (piso(*e) + .19) * t
def dentro(P): return [polar(min(max(hypot(x - CP[0], y - CP[1]), RP + .62), 99), atan2(y - CP[1], x - CP[0])) for x, y in P]
def Q(P): return dentro([(u / 20 - 46, 42 - v / 20 - .6) for u, v in P])   # de los pixeles de la vista aérea enderezada (20 por metro) a metros
def manto(h, c, sube, mat, lado=None, paso=2.2):
    """Una tapa que sigue al terreno, con su canto."""
    P = []
    for (a, b), (d, e) in zip(c, c[1:] + c[:1]): n = max(1, round(hypot(d - a, e - b) / paso)); P += [(a + (d - a) * i / n, b + (e - b) * i / n) for i in range(n)]
    if sum(a * e - d * b for (a, b), (d, e) in zip(P, P[1:] + P[:1])) < 0: P = P[::-1]
    k, m = h.carta(), h._m(mat); V = [(x, y, alto(x, y) + sube) for x, y in P]; ix = [h.v(p, (0, 0, 1), p[:2], p[:2], k) for p in V]
    for a, b, d in tessellate_polygon([[tuple(p[:2]) + (0,) for p in V]]): g = (V[b][0] - V[a][0]) * (V[d][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[d][0] - V[a][0]); h.f((ix[a], ix[b], ix[d]) if g > 0 else (ix[a], ix[d], ix[b]), m)
    q = V + V[:1]; h._faja([(x, y, z - sube - .1) for x, y, z in q], q, lado or mat); return P
def riega(P, paso, semilla, giro=0., corre=.25, orilla=.2):   # puntos en hileras dentro de un contorno
    g = np.radians(giro); az = np.random.default_rng(semilla); P = np.array(P); c = P.mean(0); r = np.ptp(P, 0).max(); q = [(i * paso[0] + (j % 2) * paso[0] / 2, j * paso[1]) for j in range(-int(r / paso[1]) - 1, int(r / paso[1]) + 2) for i in range(-int(r / paso[0]) - 1, int(r / paso[0]) + 2)]; q = np.array(q); q = c + np.c_[q[:, 0] * np.cos(g) - q[:, 1] * np.sin(g), q[:, 0] * np.sin(g) + q[:, 1] * np.cos(g)] + (az.random((len(q), 2)) - .5) * corre; f = es_dentro(P, q); d = np.min([np.linalg.norm(q - (a + np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a) + 1e-9), 0, 1)[:, None] * (b - a)), axis=1) for a, b in zip(P, np.roll(P, -1, 0))], 0); return q[f & (d > orilla)]
def es_dentro(P, q): r = np.zeros(len(q), bool); x, y = q.T; [np.logical_xor(r, ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-12) + a[0]), out=r) for a, b in zip(P, np.roll(P, -1, 0))]; return r
def agave(h):   # roseta de hojas puntiagudas
    for i in range(13):
        a = 2.39996 * i; L = .62 - .016 * i; w = .075; c, s = cos(a), sin(a); p = lambda t, u, z: (t * c - u * s, t * s + u * c, z); m = (L * sin(.35 + .1 * (12 - i)) * .95, L * cos(.35 + .1 * (12 - i)) * .95 + .05); h.malla([[p(m[0] * .1, -w * .6, .02), p(m[0] * .1, 0, -.01), p(m[0] * .1, w * .6, .02)], [p(m[0] * .5, -w, m[1] * .52 + .03), p(m[0] * .5, 0, m[1] * .52 - .02), p(m[0] * .5, w, m[1] * .52 + .03)], [p(m[0], -.004, m[1]), p(m[0], 0, m[1]), p(m[0], .004, m[1])]], 'agave_m', suave=False)
def mata(h, mat, r, z, n=6, semilla=0):   # un cojín de hojas
    az = np.random.default_rng(semilla); k, m = h.carta(), h._m(mat); c = h.v((0, 0, z), (0, 0, 1), (0, 0), (0, 0), k); V = [h.v((r * (.8 + .4 * az.random()) * cos(2 * pi * i / n), r * (.8 + .4 * az.random()) * sin(2 * pi * i / n), .0), (.75 * cos(2 * pi * i / n), .75 * sin(2 * pi * i / n), .66), (r * cos(2 * pi * i / n), r * sin(2 * pi * i / n)), (0, 0), k) for i in range(n)]
    for i in range(n): h.f((c, V[i], V[(i + 1) % n]), m)
AGAVES = ([(925, 195), (1010, 200), (1120, 240), (1230, 295), (1330, 365), (1408, 432), (1398, 465), (1330, 480), (1345, 540), (1290, 530), (1240, 490), (1190, 460), (1120, 420), (1060, 398), (1015, 385), (985, 325), (965, 290), (938, 285)], [(240, 945), (300, 965), (400, 1030), (430, 1085), (470, 1160), (520, 1240), (500, 1330), (475, 1390), (420, 1360), (340, 1280), (280, 1180), (250, 1070)], [(1230, 1325), (1345, 1238), (1490, 1270), (1475, 1310), (1380, 1400), (1280, 1470), (1190, 1508), (1180, 1480), (1215, 1400)])
ROJAS = ([(890, 215), (925, 210), (935, 285), (975, 310), (980, 345), (945, 340), (925, 300), (888, 300)], [(380, 585), (375, 560), (400, 490), (440, 430), (490, 370), (560, 330), (640, 285), (695, 255), (697, 275), (640, 305), (560, 350), (500, 385), (455, 440), (415, 500), (392, 585)], [(1332, 555), (1440, 595), (1535, 643), (1480, 690), (1420, 730), (1385, 650), (1360, 600)], [(1500, 685), (1540, 690), (1580, 740), (1592, 800), (1580, 860), (1588, 915), (1560, 958), (1545, 938), (1520, 955), (1500, 920), (1510, 860), (1525, 780), (1508, 720)], [(1495, 1015), (1590, 1005), (1585, 1060), (1565, 1115), (1530, 1070)], [(1088, 1420), (1145, 1372), (1215, 1342), (1215, 1395), (1190, 1432), (1100, 1445)], [(800, 1450), (850, 1432), (900, 1450), (960, 1440), (1060, 1460), (1115, 1490), (1105, 1525), (1000, 1530), (900, 1512), (830, 1490)], [(715, 1445), (790, 1410), (850, 1400), (850, 1412), (790, 1445), (720, 1467)], [(245, 895), (380, 868), (395, 960), (408, 1030), (320, 975), (245, 930)])
MATAS = (('dorada_m', .5, [(695, 195), (760, 182), (900, 177), (902, 205), (880, 238), (740, 248), (697, 235)]), ('mata_m', .3, [(400, 588), (432, 500), (480, 432), (530, 382), (600, 332), (650, 320), (560, 395), (510, 455), (500, 490), (440, 560)]), ('dorada_m', .35, [(342, 575), (372, 495), (396, 480), (372, 560), (375, 600), (350, 604)]), ('dorada_m', .35, [(1125, 1440), (1180, 1432), (1182, 1460), (1145, 1480)]), ('mata_m', .35, [(640, 1335), (700, 1372), (788, 1402), (720, 1440)]), ('mata_m', .3, [(820, 300), (860, 300), (900, 330), (905, 370), (860, 375), (815, 350)]))
def glorieta(h):
    with h.fino(.17):
        for i in range(12):
            a = np.radians(np.linspace(30 * i, 30 * i + 30, 7)); f = []
            for t in np.linspace(0, 1, 4): f.append([(lambda p, q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))(polar(RP + .5, b), polar(R1, atan2(polar(RP, b)[1] - CA2[1], polar(RP, b)[0] - CA2[0]), CA2)) for b in a])
            h.malla([[(x, y, alto(x, y)) for x, y in q] for q in f[::-1]], 'pasto_m')
            for r0, r1, m, z0, z1 in ((R1, R2, 'andador_m', .19, .19),): h.malla([[(*polar(r, b, CA2), piso(*polar(r, b, CA2)) + z) for b in a] for r, z in ((r1, z0), (r0, z1))], m)
            h.malla([[(*polar(R2, b, CA2), piso(*polar(R2, b, CA2)) + z) for b in a] for z in (-.3, .19)], 'orilla_m')
    with h.fino(.2):
        for P in AGAVES: manto(h, Q(P), .05, 'tierra_m')
        for P in ROJAS: manto(h, Q(P), .14, 'mata_m')
        for m, z, P in MATAS: manto(h, Q(P), z * .7, m)
    A = [p for i, P in enumerate(AGAVES) for p in riega(Q(P), (1.35, 1.15), i, (-55, 20, 35)[i], .2, .45)]; N = [p for i, P in enumerate(ROJAS) for p in riega(Q(P), (.62, .55), 20 + i, 15 * i, .25, .16)]
    with h.fino(.8): h.repite(lambda: agave(h), [(x, y, alto(x, y) + .05, .8 + .35 * ((i * 7) % 5) / 4) for i, (x, y) in enumerate(A)]); h.repite(lambda: mata(h, 'nochebuena_m', .40, .24), [(x, y, alto(x, y) + .11, .8 + .3 * ((i * 7) % 5) / 4) for i, (x, y) in enumerate(N) if i % 5]); h.repite(lambda: mata(h, 'mata_m', .42, .30, 6, 3), [(x, y, alto(x, y) + .11) for x, y in N[::5]])
    with h.fino(.8):
        for j, (m, z, P) in enumerate(MATAS): h.repite(lambda: mata(h, m, .55, .30, 7, j), [(x, y, alto(x, y) + z * .7 - .03) for x, y in riega(Q(P), (.7, .62), 40 + j, 20 * j, .25, .15)])
        T = Q([(795, 285), (870, 280), (935, 278), (1000, 272)])
        for x, y in T: h.torno([(.32, 0), (.22, .2), (.2, .95), (.34, 1.12), (.78, 1.18), (.80, 1.30), (.74, 1.33), (0, 1.33)], 'piedra_m', x, y, alto(x, y), 16)   # mesas redondas de piedra
        J = Q([(545, 478), (580, 462), (612, 440), (690, 392), (778, 372), (868, 362), (952, 356), (1240, 468), (1268, 488), (1442, 755), (1457, 845), (1452, 945), (388, 768), (380, 845), (393, 972), (1380, 1200), (1425, 475), (1282, 1310), (600, 330), (445, 490)])
        def jaula(): h.caja(-.24, -.24, 0, .24, .24, .72, 'piedra_m'); [h.caja(-.27, -.27, z, .27, .27, z + .06, 'piedra_m', base='piedra_m') for z in (.24, .45, .72)]
        h.repite(jaula, [(x, y, alto(x, y)) for x, y in J])

def suelo_minerva(e):
    """El arroyo de la glorieta, liso y del andador hacia afuera; lo demás, hasta los Arcos, es el de OpenStreetMap."""
    s, (PX, PY) = e['s'], e['centro']
    with s.en(CENTRO[0] - PX, CENTRO[1] - PY, 0, GIRO):
        s.tapa(circulo(*CA2, 58., 90), .0862, 'calle', [circulo(*CA2, 36.2, 72)])
        for r in (41.6, 46.2, 50.8):
            n = round(2 * pi * r / 7.)
            for i in range(n): a, d = 2 * pi * i / n, 1.1 / r; s.tapa([polar(r - .07, a - d, CA2), polar(r + .07, a - d, CA2), polar(r + .07, a + d, CA2), polar(r - .07, a + d, CA2)][::-1], .0875, 'raya')
suelo_minerva.quita = (179079017, 1467336987, 547123675, 317256452)
# Vallarta, López Mateos y Golfo de Cortés: OSM dice concreto (2015-2021), pero son asfalto en las fotos de Commons del 11 de diciembre de 2022, 1 de diciembre de 2024 y 14 de junio de 2025, y en la imagen de satélite de Esri
suelo_minerva.asfalto = (317256446, 382919221, 454313209, 824268945, 824368083, 894192722, 894192723, 938555440, 1238188116, 1238197632, 1238197633)
def suelo(s):
    c = [(a, b, desnivel(a, b)) for a, b in rect(-300, -300, 300, 300)]; s.plano(c, 'calle')
def modela(h):
    with h.en(0, 0, 0, GIRO):
        with h.fino(1.): muro(h); pedestal(h)
        estatua(h); pila(h); glorieta(h)
def lejos(h):
    with h.en(0, 0, 0, GIRO):
        v = 'v'; h.prisma(rect(-11.9, .4, 12.34, 2.5), .1, 2.956, v); h.prisma(rect(-1.35, 0, 1.35, 2.97), .1, 4.2, v); h.prisma(rect(-1.24, .15, 1.24, 2.84), 4.2, 4.72, v); h.tapa(circulo(*CP, RP + .1, 24), AG, v)
        h.torno([(.95, 4.72), (.9, 6.5), (.72, 8.6), (.82, 9.5), (.5, 10.05), (.4, 10.3), (.45, 11.1), (.3, 11.6), (0, 11.9)], v, -.15, 1.35, 0, 7); h.prisma([(-.3, 1.1), (-.05, 1.0), (.1, 2.2), (-.15, 2.2)], 11.2, 12., v); h.prisma([(.85, .1), (.95, .1), (.95, 2.3), (.85, 2.3)], 5.4, 7.6, v)
        for i in range(12): a = np.radians(np.linspace(30 * i, 30 * i + 30, 3)); h.malla([[(*polar(r, b, CA2), (alto(*polar(r, b, CA2)) if r < R1 else piso(*polar(r, b, CA2)) + .19)) for b in a] for r in (R2, 26.5)], v)
