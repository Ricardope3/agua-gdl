"""El Parián de Tlaquepaque: la manzana de portales con su patio, su quiosco, sus mesas y sus equipales.
Ejes del mapa desde (3968, -3408): x al oriente, y al norte. El contorno es el de OpenStreetMap (146312945), un cuadro con las cuatro esquinas cortadas; los techos y las esquinas con remate, del satélite.
Las formas y las medidas salen a ojo de fotos de Commons (de 2007 a 2014; la fachada con remate, de una del 23 de diciembre de 2013) y los colores, amarillo pálido con arcos blancos, de un video de septiembre de 2026: en 2013 estaba pintado de vino. Lo que está bajo la copa de los árboles del patio no se ve desde arriba: ahí la medida es aproximada.
Los letreros de los negocios no se copian. Las piezas chicas (faroles, macetas, sombrillas) son las del Andador (andador.py)."""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
import numpy as np
import andador as A
from kit import circulo, rect, regular
CENTRO = (3968, -3408)
ESCALA = .5
# el terreno de la página bajo la manzana, en centímetros respecto del centro, en los vértices de su malla (cada 31.25 m, de poniente a oriente y de norte a sur). Sube 1.3 m del noroeste al sureste
TERRENO = np.array([[-155, -155, -155, -155, -112, -146, -155, -155, -155], [-155, -155, -155, -111, -64, -90, -97, -150, -155], [-155, -155, -155, -80, -55, -55, -55, -89, -152], [-155, -155, -155, -80, -55, 1, -47, -55, -87], [-155, -155, -155, -80, 1, 40, 20, 16, -52], [-155, -155, -155, -80, 24, 45, 45, 45, 21], [-155, -155, -155, -80, 24, 45, 45, 118, 48], [-155, -155, -155, -80, -42, 31, 118, 144, 129], [-155, -155, -155, -80, -55, 101, 144, 145, 145]]) / 100.
def terreno(x, y):   # sobre los mismos triángulos que dibuja la página
    u, v = np.clip((np.asarray(x, float) + 124.25) / 31.25, 0, 7.999), np.clip((126.75 - np.asarray(y, float)) / 31.25, 0, 7.999); a, b = u.astype(int), v.astype(int); i, j = u - a, v - b; Z = TERRENO; p, q, o, e = Z[b, a + 1], Z[b + 1, a], Z[b, a], Z[b + 1, a + 1]
    return np.where(i + j < 1, o + (p - o) * i + (q - o) * j, e + (q - e) * (1 - i) + (p - e) * (1 - j))
def acomoda(P):
    """Las piezas siguen el suelo hasta medio metro de alto; de 2.4 m arriba van sobre un plano casi a nivel, para que arcos y cornisas queden rectos. En medio se estiran los fustes. La página usa la misma cuenta (web/guadalajara-3d-tlaquepaque.js)."""
    P = np.array(P, float); d = terreno(P[:, 0], P[:, 1]); s = np.clip((P[:, 2] - .5) / 1.9, 0, 1); P[:, 2] += d + s * (-.22 + .011 * P[:, 0] - .003 * P[:, 1] - d); return [tuple(q) for q in P.tolist()]
def dobla(h, largo=3.):
    """Parte por la mitad las orillas largas de abajo, para que pisos y muros doblen donde dobla el terreno."""
    P, m, F = h.P, {}, []; larga = lambda i, j: min(P[i][2], P[j][2]) < 2.4 and hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) > largo
    def medio(i, j):
        k = (min(i, j), max(i, j))
        if k not in m:
            m[k] = len(P)
            for L in (h.P, h.N, h.C, h.M): L.append(tuple((p + q) / 2 for p, q in zip(L[i], L[j])))
            h.K.append(h.K[i])
        return m[k]
    for f, *r in zip(h.F, h.FM, h.FR):
        if not any(larga(f[i - 1], f[i]) for i in range(len(f))): F.append((f, *r)); continue
        pila = [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
        while pila:
            t = pila.pop(); l = max((hypot(P[t[i - 1]][0] - P[t[i]][0], P[t[i - 1]][1] - P[t[i]][1]) * larga(t[i - 1], t[i]), i) for i in range(3))
            if not l[0]: F.append((t, *r)); continue
            i = l[1]; a, b, c = t[i - 1], t[i], t[(i + 1) % 3]; k = medio(a, b); pila += [(a, k, c), (k, b, c)]
    h.F, h.FM, h.FR = (list(q) for q in zip(*F))
LUCES = A.LUCES; copia, luz, barra, viga, fina = A.copia, A.luz, A.barra, A.viga, A.fina
RELLENO = [((x, y, -.16), .4, (1., .93, .82)) for x, y in ((1., .15), (-1., -.15), (.15, -1.), (-.15, 1.))]   # la claridad del patio y de la calle, que entra rasante bajo los arcos
# el contorno, contra el reloj desde el poniente de la esquina noroeste: con ese giro la calle queda a la derecha
E = [(-33.4, 28.), (-32., -27.5), (-25., -35.3), (21.9, -36.9), (29.9, -29.6), (33.2, 25.8), (26.5, 34.3), (-25.7, 35.3)]
PX, PY = (-17., 17.), (-19., 19.)   # el patio
QUIOSCO = (0., 0.)
LADO = .92   # la mesa
SUELO = .06   # el ladrillo del patio, arriba del terreno
PISO, CLARO, ALTO = .14, 4.55, 6.   # el piso del portal, su techo y el lomo de la cornisa
Z0 = 5.42   # el pie de la cornisa
ARR, CAP = 2.62, 2.44   # dónde arranca el arco y dónde empieza el capitel
_p = lambda x, y, z: (x, y, z)
VISTAS = {
    'ne': dict(ojo=(44.5, 41.5, 1.7), mira=(27.5, 27.8, 3.5), f=74, tam=(1600, 1000)), 'ne2': dict(ojo=(37.5, 38.5, 1.7), mira=(29.2, 29.4, 3.1), f=84, tam=(1600, 1000)), 'sw': dict(ojo=(-41, -45, 1.7), mira=(-27, -30, 3.5), f=74, tam=(1600, 1000)),
    'oeste': dict(ojo=(-37.6, 24, 1.7), mira=(-34, 0, 2.7), f=80, tam=(1600, 1000)), 'norte': dict(ojo=(24, 40.5, 1.7), mira=(4, 35.5, 2.8), f=80, tam=(1600, 1000)),
    'portal': dict(ojo=(-30.4, 21, 1.75), mira=(-30.2, -6, 1.9), f=80, tam=(1600, 1000)),
    'patio': dict(ojo=(-8.2, -17.2, 1.75), mira=(.6, 1, 2.5), f=80, tam=(1600, 1000)), 'patio2': dict(ojo=(12, -9.5, 1.7), mira=(-4, 5, 2.4), f=84, tam=(1600, 1000)),
    'aire': dict(ojo=(52, 64, 40), mira=(4, 4, 0), f=52, tam=(1600, 1000)), 'aire2': dict(ojo=(-46, -62, 30), mira=(-2, -4, 0), f=56, tam=(1600, 1000)), 'cenit': dict(ojo=(0, -8, 105), mira=(0, 0, 0), f=44, tam=(1300, 1300))}

def materiales(mt):
    A.materiales(mt); L = mt.liso
    L('amar_pn', '#f2dfab', '#ead49a', mancha=.06, sucio=.26, veta=.1, bump=.05, grano=.03); L('blanco_pn', '#f4f2ee', '#eae7e0', mancha=.06, sucio=.28, veta=.1, bump=.04, grano=.03); L('dentro_pn', '#f0c983', '#e6bb70', mancha=.06, sucio=.25, veta=.05, bump=0, grano=.03); L('techo_pn', '#f3e4bd', '#ead8ab', mancha=.06, sucio=.2, veta=0, bump=0, grano=.03)
    L('cantera_pn', '#b2aea8', '#a19d98', mancha=.12, sucio=.4, veta=.12, bump=.15, grano=.08); L('cuero_pn', '#b45a30', '#a04a25', mancha=.12, sucio=.3, bump=0); L('cuero2_pn', '#a3332a', '#8f2a22', mancha=.12, sucio=.3, bump=0); L('correa_pn', '#dcbf94', bump=0, sucio=.2); L('cedro_pn', '#c39561', '#ab7d4b', mancha=.15, sucio=.45, bump=0, veta=.3); L('zocalo_pn', '#2f4a72', '#28406a', mancha=.08, sucio=.25, bump=0)
    L('lona_pn', '#9c7148', '#8f653e', mancha=.1, sucio=.2, veta=.1, bump=0); L('vino_pn', '#74342b', '#632a23', mancha=.12, sucio=.25, veta=.1, bump=0); L('verde_pn', '#2f6a52', '#285c47', mancha=.1, sucio=.2, bump=0); L('hondo_pn', '#4a3a2c', '#3b2e23', mancha=.2, sucio=.3, bump=.2, grano=.2); L('caoba_pn', '#7a4527', '#66371d', mancha=.2, sucio=.35, veta=.3, bump=.1); L('noche_pn', '#2c2a29', '#242221', bump=0, sucio=.2)
    mt.losas('barro_pn', '#b0684b', '#a05a3f', '#83493a', .3, .3, .014, .12); mt.losas('ladrillo_pn', '#b4ada5', '#a79f97', '#938b83', .4, .133, .012, .14, pi / 4); mt.piedra('sillar_pn', '#a19c93', '#8f8a82', '#6f6a63', .42, .84, .016, .16, .15, .4, .08, .15); mt.vidrio('globo_pn', '#f6f1e6', '#ffe2b0', 3.2); L('vaso_pn', '#dfe6e2', bump=0, sucio=.1); L('jamaica_pn', '#9a2440', bump=0, sucio=.1); L('botella_pn', '#5a3a1c', bump=0, sucio=.1)
    c = lambda q: mt.srgb(q); i, j = np.indices((256, 256))
    def vichy(a, b): t = ((i // 32) % 2 + (j // 32) % 2)[..., None] / 2.; return (c(a) * t + c(b) * (1 - t)).astype(np.float32)   # el mantel de cuadros: donde se cruzan las tiras, el color entero
    for n, a, b in (('r', '#b3271f', '#f8f1e4'), ('a', '#1f55a5', '#e9f0f4')): mt.pintado(f'mantel_{n}_pn', vichy(a, b), LADO * 2 / 3, LADO * 2 / 3, sucio=.2, mancha=.06)
    y, x = (i + .5) / 256, (j + .5) / 256; I = np.zeros((256, 256, 3), np.float32) + c('#c22f29')   # el sarape: franjas a los dos lados de una greca de rombos
    for a, b, q in ((.0, .05, '#7a3b80'), (.05, .065, '#f6ead0'), (.065, .13, '#ee8a2c'), (.13, .15, '#f6ead0'), (.15, .22, '#1f8d92'), (.22, .24, '#f2c43d'), (.24, .30, '#d8487f'), (.30, .32, '#f6ead0'), (.32, .37, '#3f8f4e'), (.37, .39, '#f2c43d')): m = (np.abs(y - .5) >= .5 - b) & (np.abs(y - .5) < .5 - a); I[m] = c(q)
    r = np.abs((x * 7) % 1 - .5) * 2 + np.abs(y - .5) / .095; I[r < 1] = c('#f2c43d'); I[r < .62] = c('#f6ead0'); I[r < .3] = c('#1f8d92'); mt.pintado('mantel_c_pn', I, LADO, LADO, sucio=.2, mancha=.06)
    # papel de china: de día, su color; de noche, la vela de adentro (el visor empuja la noche al ámbar, así que la luz va corrida al azul)
    for n, a, b in (('r', '#e0528a', '#a93ad0'), ('v', '#5fa84a', '#577a8c'), ('n', '#ef8d2f', '#c04838'), ('a', '#3a86c4', '#4a54e4'), ('m', '#f1c13f', '#c8784c')): mt.vidrio(f'papel_{n}_pn', a, b, 1.)
    # la azotea: petatillo con lechada en tres tonos, tableros encalados, láminas, teja, tinacos y tragaluces
    for n, a, b, c_ in (('', '#ca9c7a', '#bc8b6a', '#e2cfb3'), ('2', '#d5af90', '#caa080', '#e8d8bf'), ('3', '#b9957d', '#ad8972', '#d6c5ac')): mt.losas(f'petatillo{n}_pn', a, b, c_, .28, .14, .014, .16)
    L('cal_pn', '#eadcc3', '#ddcdb0', mancha=.1, sucio=.2, veta=0, bump=0, grano=.04); L('tablero_pn', '#e6d8bd', '#dac9aa', mancha=.14, sucio=.35, veta=0, bump=0, grano=.05); L('tablero2_pn', '#d9c9ab', '#cdba99', mancha=.14, sucio=.35, veta=0, bump=0, grano=.05); L('canal_pn', '#a5775b', '#94694f', mancha=.15, sucio=.3, veta=0, bump=0)
    L('lamina_pn', '#8f5d45', '#81513b', mancha=.12, sucio=.2, veta=0, bump=0); L('lamina2_pn', '#a06f4e', '#8b5d40', mancha=.25, sucio=.25, veta=0, bump=0); L('lamina3_pn', '#a7aaa6', '#969a97', mancha=.12, sucio=.2, veta=0, bump=0); L('teja_pn', '#c9754f', '#bb6844', mancha=.12, sucio=.3, veta=0, bump=0); L('teja2_pn', '#d99a76', '#cd8c69', mancha=.12, sucio=.3, veta=0, bump=0); L('teja3_pn', '#b56140', '#a75638', mancha=.12, sucio=.3, veta=0, bump=0)
    L('tinaco_pn', '#303239', '#282a31', bump=0, sucio=.15); L('tinaco2_pn', '#4a4d56', '#41444d', bump=0, sucio=.1); L('gas_pn', '#dfe0dc', '#d2d3cf', bump=0, sucio=.2); L('cobre_pn', '#b5784f', '#a56a44', bump=0, sucio=.1); L('toldo_a_pn', '#2f66a8', '#285a98', mancha=.1, bump=0, sucio=.15); L('sombra_pn', '#4c7a5c', '#426e52', mancha=.12, bump=0, sucio=.15); L('servicio_pn', '#9aa08f', '#8b9282', mancha=.18, sucio=.35, veta=0, bump=0); mt.vidrio('tragaluz_pn', '#5f8580', '#ffc877', 1.1)
    L('lona_d_pn', '#d9ae78', '#cd9f68', mancha=.08, sucio=.12, veta=.08, bump=0)   # la lona por dentro, con el sol detrás

# ---- el marco de cada lado: x a lo largo, vista desde la calle; y hacia adentro ----
def tramo(i): a, b = E[i], E[(i + 1) % 8]; return a, b, hypot(b[0] - a[0], b[1] - a[1]), degrees(atan2(b[1] - a[1], b[0] - a[0]))
def adentro(d):   # el contorno, metido d metros
    q = []
    for i in range(8):
        a, b, c = E[i - 1], E[i], E[(i + 1) % 8]; u = np.array((b[0] - a[0], b[1] - a[1])); v = np.array((c[0] - b[0], c[1] - b[1])); u, v = u / hypot(*u), v / hypot(*v); n = np.array((-u[1] - v[1], u[0] + v[0])); q.append((b[0] + n[0] / (1 + u @ v) * d, b[1] + n[1] / (1 + u @ v) * d))
    return q
def curva(c, s, zs, b, n=14): return [(c - s * cos(pi * i / n), zs + b * sin(pi * i / n)) for i in range(n + 1)]   # el arco carpanel, de izquierda a derecha
def claro(h, x0, x1, c, s, b, z1, t=.46, mat='amar_pn', zs=ARR, n=14, orla=.27):
    """Un paño de portal de x0 a x1 con su arco de centro c, medio claro s y flecha b: las dos caras, el intradós y la moldura."""
    P = curva(c, s, zs, b, n); f = lambda y: [(x0, y, zs)] + [(x, y, z) for x, z in P] + [(x1, y, zs), (x1, y, z1), (x0, y, z1)]
    h.plano(f(0), mat)
    with h.fino(.4): h.plano(f(t)[::-1], 'dentro_pn')
    with h.fino(.7): h._faja([(x, 0, z) for x, z in P[::-1]], [(x, t, z) for x, z in P[::-1]], 'blanco_pn')
    h.moldura([(x, 0, z) for x, z in P[::-1]], (0, -1, 0), [(0, -.02), (0, .05), (orla * .62, .05), (orla * .7, .085), (orla, .085), (orla, 0)], 'blanco_pn')
@fina(.8)
def columna(h, x, y, taza=False):
    """Fuste redondo de cantera con su basa y su capitel cuadrado; las del frente llevan una taza de piedra al pie."""
    with h.en(x, y, 0):
        h.torno([(.31, 0), (.31, .16), (.27, .2), (.27, .26), (.215, .32), (.205, 1.3), (.19, CAP - .1), (.23, CAP - .07), (.23, CAP)], 'cantera_pn', n=14, filo=30)
        for a, z0, z1 in ((.25, CAP, CAP + .06), (.29, CAP + .06, ARR)): h.prisma(rect(-a, -a, a, a), z0, z1, 'blanco_pn', base='blanco_pn')
        if taza: h.torno([(.2, 0), (.24, .1), (.16, .2), (.16, .34), (.42, .52), (.46, .62), (.44, .66), (.37, .66), (.3, .58)], 'cantera_pn', 0, -.62, n=14, filo=30); A.racimos(h, 0, -.62, .78, .34, .34, .26, 'hoja_tq', 7, -.2)
def cebolla(h, x, y, z, e=1.):   # el remate de cada pilar
    h.torno([(.2, 0), (.2, .12), (.11, .2), (.2, .38), (.215, .5), (.14, .64), (.05, .8), (.07, .92), (0, 1.02)], 'blanco_pn', x, y, z, n=8, filo=40)
TOLDOS = {0: (3, 10), 2: (7,), 4: (2, 9), 6: (2, 8)}   # nunca en el claro de en medio (n // 2): ése es el que se hornea y los demás copian su luz
def farol(h, x, z=3.62, e=1.5, v=.62): A.arbotante(h, x, z + .62, v, 0, .013); A.linterna(h, x, -v + .04, z, e)

def lado(h, i, n):
    """Uno de los cuatro lados largos: n claros iguales entre los pilares de las esquinas."""
    a, b, L, g = tramo(i); w = (L - 1.) / n; h.lado = f'l{i}'
    with h.en(*a, 0, g):
        s = w / 2 - .31; h.repite(lambda: claro(h, 0, w, w / 2, s, 1.36, 4.72), [(.5 + w * k, 0, 0) for k in range(n)])
        h.repite(lambda: columna(h, 0, .23), [(.5 + w * k, 0, 0) for k in range(1, n)])
        h.repite(lambda: cebolla(h, 0, .02, ALTO), [(.5 + w * k, 0, 0) for k in range(1, n)])
        for k in range(1, n):
            if k % 2: farol(h, .5 + w * k)
        r = np.random.default_rng(i)
        for k in range(n):   # los toldos verdes, unos cuantos
            if k in TOLDOS[i]:
                with h.en(.5 + w * (k + .5), 0, 0): copia(h, ('toldo', i), lambda: A.toldo(h, -s - .1, s + .1, 3.72, 1.5, .92, 'verde_pn', falda=.3, onda=.3, orla='crema_tq'), 0, 0, 0)
        for k in range(1, n):   # macetones junto a los pilares
            if (k + i) % 3 == 0: A.maceta(h, .5 + w * k + .55, -.42, 0, .3, .5, 'barro_tq', ('yuca', 'helecho', 'mata')[k % 3], k + i)

def frente(h, i, remate):
    """Una esquina cortada: tres arcos, el del centro más ancho, y arriba el remate de curvas con su ojo de buey."""
    a, b, L, g = tramo(i); h.lado = f'f{i}'; c = L / 2; m = 1.88; q = [c - m - .29, c + m + .29]   # las dos columnas
    with h.en(*a, 0, g):
        claro(h, q[0], q[1], c, m, 1.42, 4.72, orla=.3); s = (q[0] - .5) / 2 - .16
        for x0, x1, k in ((.5, q[0], .5 + s + .02), (q[1], L - .5, L - .5 - s - .02)): claro(h, x0, x1, k, s, 1.34, 4.72, n=14)
        [columna(h, x, .23, True) for x in q]; [farol(h, x, 3.74, 1.7, .7) for x in q]
        if not remate: h.repite(lambda: cebolla(h, 0, .02, ALTO), [(x, 0, 0) for x in q]); return
        arco = lambda cx, cz, r, a0, a1, n, e=1.: [(cx + e * r * cos(radians(a0 + (a1 - a0) * j / n)), cz + r * sin(radians(a0 + (a1 - a0) * j / n))) for j in range(n + 1)]
        R, zc = 1.22, Z0 + .98; D = arco(c + R + 1.3, zc, .98, -90, -180, 9, 1.3 / .98)[:-1]; alto = [(L, Z0)] + D + arco(c, zc, R, 0, 180, 24) + [(2 * c - x, z) for x, z in D[::-1]] + [(0, Z0)]   # el cuarto hueco termina a plomo, donde nace el medio círculo
        cara = [(0, 5.03), (L, 5.03)] + alto; ojo = circulo(c, zc - .1, .33, 18); h.plano([(x, 0, z) for x, z in cara], 'amar_pn', [[(x, 0, z) for x, z in ojo]])
        with h.fino(.5): h.plano([(x, .32, z) for x, z in cara[::-1]], 'amar_pn', [[(x, .32, z) for x, z in ojo]])
        h._faja([(x, 0, z) for x, z in ojo + ojo[:1]], [(x, .32, z) for x, z in ojo + ojo[:1]], 'blanco_pn')
        h.moldura([(x, 0, z) for x, z in alto], (0, -1, 0), [(.0, .0), (.0, .1), (.12, .12), (.12, .2), (.3, .24), (.3, .34), (.54, .38), (.58, .38), (.58, -.34), (0, -.34)], 'blanco_pn')
        h.moldura([(x, 0, z) for x, z in ojo], (0, -1, 0), [(0, 0), (0, .09), (.15, .09), (.15, 0)], 'blanco_pn', cerrada=True)
        r = arco(c, zc - .1, .8, -14, 194, 22); h.moldura([(x, 0, z) for x, z in r], (0, -1, 0), [(0, 0), (0, .07), (.08, .07), (.08, .12), (.19, .12), (.19, 0)], 'blanco_pn')

def pilar(h, k):   # el de cada esquina del contorno: abraza las dos caras
    a, b, c = E[k - 1], E[k], E[(k + 1) % 8]; u = np.array((b[0] - a[0], b[1] - a[1])); v = np.array((c[0] - b[0], c[1] - b[1])); u, v = u / hypot(*u), v / hypot(*v); nu, nv = np.array((u[1], -u[0])), np.array((v[1], -v[0])); b = np.array(b); d = (nu + nv) / (1 + nu @ nv)
    f = lambda o, l, t: [tuple(q) for q in (b - u * l + nu * o, b + d * o, b + v * l + nv * o, b + v * l - nv * t, b - d * t, b - u * l - nu * t)]
    h.prisma(f(.1, .5, .5), .5, 4.72, 'blanco_pn', tapa=False); h.prisma(f(.17, .57, .5), 0, .5, 'cantera_pn'); h.barrido(f(.1, .5, .5), [(0, .5), (.045, .5), (.045, .56), (0, .6)], 'blanco_pn'); h.barrido(f(.1, .5, .5), [(0, 4.1), (.045, 4.1), (.045, 4.18), (0, 4.2)], 'blanco_pn'); h.barrido(f(.1, .5, .5), [(0, 4.42), (.06, 4.46), (.06, 4.56), (.12, 4.6), (.12, 4.72)], 'blanco_pn'); h.prisma(f(.115, .32, .5), .86, 3.86, 'amar_pn', tapa=False); cebolla(h, *(b - d * .02), ALTO)

def cornisas(h, remates):
    """La franja blanca sobre los arcos, el friso y la cornisa doble, que se corta donde sube el remate."""
    with h.fino(.62): h.barrido(E, [(-.46, 4.72), (.08, 4.72), (.13, 4.79), (.13, 4.98), (.06, 5.05), (.0, 5.05)], 'blanco_pn')
    perfil = [(0, Z0), (.09, Z0), (.11, Z0 + .1), (.22, Z0 + .14), (.24, Z0 + .24), (.34, Z0 + .3), (.38, Z0 + .42), (.38, ALTO - .04), (.3, ALTO), (-.34, ALTO), (-.34, 5.2)]
    cortes = [i for i in range(8) if i in remates]
    for j, i in enumerate(cortes):   # de una esquina con remate a la siguiente
        k = cortes[(j + 1) % len(cortes)]; C = [E[(i + 1 + t) % 8] for t in range((k - i - 1) % 8 + 1)]
        h.barrido(C, [(0, 5.03), (0, Z0 + .02)], 'amar_pn', False, tapas=False)
        with h.fino(.55): h.barrido(C, perfil, 'blanco_pn', False)
    for q in [t for i in cortes for t in (i, (i + 1) % 8)]:   # la cuña que queda en la esquina entre la cornisa y el remate, bajo el florón
        a, b, c = (np.array(E[(q + t) % 8]) for t in (-1, 0, 1)); u, v = (b - a) / hypot(*(b - a)), (c - b) / hypot(*(c - b)); nu, nv = np.array((u[1], -u[0])), np.array((v[1], -v[0])); d = (nu + nv) / (1 + nu @ nv)
        h.malla([[(*(b + n * o), z) for n in (nu, d, nv)] for o, z in [(.003, Z0)] + perfil[1:-2] + [(.003, ALTO)]], 'blanco_pn', suave=False)

def corredor(h, x0, x1, y, n, vano):
    """El muro del fondo, en n paños de x0 a x1: puertas de medio punto con su abanico y ventanas, el guardapolvo de azulejo y su remate de madera. vano(k): ancho, alto y si es puerta."""
    w = (x1 - x0) / n
    with h.en(x0, y, 0), h.fino(.46):
        for k in range(n):
            x = w * (k + .5); an, al, puerta = vano(k)
            v = dict(tipo='arco', u=w / 2, z=PISO, w=an, h=al, prof=.4, marco=(.2, .07, 'caoba_pn'), **({} if puerta == 2 else dict(fondo='oscuro_tq'))) if puerta else dict(tipo='rect', u=w / 2, z=1.3, w=an, h=al, prof=.3, fondo='oscuro_tq', marco=(.14, .05, 'caoba_pn'))
            h.muro((w * k, 0), (w * (k + 1), 0), PISO - .1, CLARO, 'dentro_pn', [v])
            for q0, q1 in ((w * k, x - an / 2 - .2), (x + an / 2 + .2, w * (k + 1))) if puerta else ((w * k, w * (k + 1)),): h.barrido([(q0, 0), (q1, 0)], [(0, PISO - .1), (.03, PISO - .1), (.03, 1.12), (.0, 1.12)], 'zocalo_pn', False, tapas=False); h.barrido([(q0, 0), (q1, 0)], [(.0, 1.1), (.06, 1.1), (.06, 1.18), (0, 1.18)], 'caoba_pn', False, tapas=False)
            if puerta:   # el abanico de rejas del medio punto
                z = PISO + al - an / 2; viga(h, x - an / 2, x + an / 2, .1, .2, z - .05, z + .05, 'caoba_pn'); [barra(h, (x + .25 * cos(t), .15, z + .25 * sin(t)), (x + an / 2 * cos(t), .15, z + an / 2 * sin(t)), .02, 'caoba_pn', 4) for t in np.linspace(0, pi, 9)[1:-1]]
                luz(h, x, -.7, 3.9, (0, .3, -1), A.CA, 210, 150)
def colgantes(h, P):   # los faroles que cuelgan del techo de los corredores, de su cadena
    for x, y in P: A.linterna(h, x, y, 3.02, 1.35); barra(h, (x, y, 3.62), (x, y, CLARO), .012)
def portales(h):
    """Lo que hay detrás de los arcos: el piso de barro, el muro amarillo con su guardapolvo de azulejo, las puertas y el techo."""
    h.lado = 'portal'; I, J = adentro(.2), adentro(4.9); patio = rect(PX[0], PY[0], PX[1], PY[1])
    h.barrido(adentro(-.12), [(0, -.3), (0, PISO)], 'cantera_pn'); O = adentro(-.12); m = 4.3; R = [(PX[0] - m, PY[0] - m), (PX[1] + m, PY[0] - m), (PX[1] + m, PY[1] + m), (PX[0] - m, PY[1] + m)]
    pisos = [([O[i], O[(i + 1) % 8], J[(i + 1) % 8], J[i]], [I[i], I[(i + 1) % 8], J[(i + 1) % 8], J[i]]) for i in range(8)] + [tuple([R[i], R[(i + 1) % 4], q[(i + 1) % 4], q[i]] for q in (patio, rect(PX[0] - .2, PY[0] - .2, PX[1] + .2, PY[1] + .2))) for i in range(4)]   # sólo lo que se ve: el portal, el salón y los cuatro pasos de las esquinas; el techo acaba dentro del muro, que en el paño se le veía la orilla
    corta = lambda p, q, e, v: tuple(p[k] + (q[k] - p[k]) * (v - p[e]) / (q[e] - p[e]) for k in (0, 1))   # dónde cruza la orilla p-q la recta x = v o y = v
    for i, (sx, sy) in ((1, (0, 0)), (3, (1, 0)), (5, (1, 1)), (7, (0, 1))):
        x, y = PX[sx], PY[sy]; dx, dy = 2 * sx - 1, 2 * sy - 1; ax, ay = x - dx * 5.2, y - dy * 5.2; e = (J[i], J[i + 1]) if i < 7 else (J[7], J[0]); w = [(J[i - 1], J[i]), (e[1], J[(i + 2) % 8])]; a, b = ((corta(*w[0], 0, ax), corta(*w[1], 1, ay)) if i in (3, 7) else (corta(*w[0], 1, ay), corta(*w[1], 0, ax)))
        g = [a, *e, b] + ([(ax, y + dy * m), (x + dx * m, y + dy * m), (x + dx * m, ay)] if i in (1, 5) else [(x + dx * m, ay), (x + dx * m, y + dy * m), (ax, y + dy * m)]); pisos.append((g, g))
    for p, t in pisos:
        with h.fino(.31): h.tapa(p, PISO, 'barro_pn')
        with h.fino(.18): h.tapa(t, CLARO, 'techo_pn', abajo=True)
    for i in range(8):
        a, b = J[i], J[(i + 1) % 8]; L = hypot(b[0] - a[0], b[1] - a[1]); largo = i % 2 == 0; n = 5 if largo else 1
        with h.en(*a, 0, degrees(atan2(b[1] - a[1], b[0] - a[0]))):
            corredor(h, 0, L, 0, n, (lambda k: ((2.5, 3.05, 1), (1.5, 1.7, 0))[k % 2]) if largo else lambda k: (3.3, 3.35, 2)); colgantes(h, [(L * (k + 1) / (n + 1), -2.45) for k in range(n)] if largo else [(L / 2, -2.4)])

# ---- la azotea: los techos, tragaluces, tinacos y el tejado, donde los enseña el satélite; lo demás es dibujo ----
T0, T1 = 5.3, 5.5   # el techo del portal y el de los cuartos, un escalón más arriba
MX, MY = 21.3, 23.3   # hasta dónde llegan los cuartos del lado del patio
def recorta(P, e, lo, hi):   # el polígono convexo P entre dos rectas del eje e (0, x; 1, y)
    for s, v in ((1, lo), (-1, hi)):
        Q = []
        for p, q in zip(P, P[1:] + P[:1]):
            a, b = s * (p[e] - v), s * (q[e] - v)
            if a >= 0: Q.append(p)
            if a * b < 0: t = a / (a - b); Q.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        P = Q
        if len(P) < 3 or abs(sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(P, P[1:] + P[:1]))) < .002: return []
    return P
def tableros(h, P, z, e, n, mat, filas=1, j=.1, d=.35):
    """El techo P colado en n tableros a lo largo del eje e, y en «filas» a lo ancho, con sus juntas de cal al mismo nivel. mat(k, f): el papel de cada tablero."""
    v = [p[e] for p in P]; c = np.linspace(min(v), max(v), n + 1); w = [p[1 - e] for p in P]; r = np.linspace(min(w), max(w), filas + 1); pon = lambda Q, m: Q and h.tapa(Q, z, m)
    with h.fino(d):
        for k in range(n):
            T = recorta(P, e, c[k] + (j / 2 if k else -1), c[k + 1] - (j / 2 if k < n - 1 else -1))
            U = recorta(P, e, c[k] - j / 2, c[k] + j / 2) if k else []   # la junta también va partida por filas: con vértices a media orilla se abrían rendijas negras
            for f in range(filas):
                a, b = r[f] + (j / 2 if f else -1), r[f + 1] - (j / 2 if f < filas - 1 else -1); pon(T and recorta(T, 1 - e, a, b), mat(k, f)); pon(U and recorta(U, 1 - e, a, b), 'cal_pn')
                if f: pon(T and recorta(T, 1 - e, r[f] - j / 2, r[f] + j / 2), 'cal_pn'); pon(U and recorta(U, 1 - e, r[f] - j / 2, r[f] + j / 2), 'cal_pn')
def faldon(h, P, z0, zf, mat):   # los muros bajo un techo inclinado: zf(x, y) es la altura del techo
    with h.fino(.4):
        for (a, b), (c, d) in zip(P, P[1:] + P[:1]): h.plano([(a, b, z0), (c, d, z0), (c, d, zf(c, d)), (a, b, zf(a, b))], mat)
def lamina(h, x0, y0, x1, y1, za, zb, e, mat, paso=.52):
    """Techo de lámina con sus nervios: sube de za a zb a lo largo del eje e, y vuela un poco sobre sus muros."""
    v = .14; faldon(h, rect(x0 + v, y0 + v, x1 - v, y1 - v), T1, lambda x, y: (za + (zb - za) * (((x - x0) / (x1 - x0)) if e == 0 else (y - y0) / (y1 - y0))) - .03, 'cal_pn')
    a, b = (y0, y1) if e == 0 else (x0, x1); n = max(2, round((b - a) / paso)); w = (b - a) / n; u = [a + w * (k + t) for k in range(n) for t in (0, .74, .87)] + [b]; s = [q for k in range(n) for q in (0, 0, .055)] + [0]
    with h.fino(.62): h.malla([[(p, y, z + q) for p, q in zip(u, s)] for y, z in ((y0, za), (y1, zb))] if e else [[(x, p, z + q) for p, q in zip(u, s)] for x, z in ((x1, zb), (x0, za))], mat, suave=False)
def tragaluz(h, x0, y0, x1, y1):
    """Domo de vidrio a dos aguas con sus barrotes; de noche se ve prendido el cuarto de abajo."""
    dx, dy = x1 - x0, y1 - y0; l, a, g = (dx / 2, dy / 2, 0) if dx > dy else (dy / 2, dx / 2, 90)
    with h.en((x0 + x1) / 2, (y0 + y1) / 2, T1, g), h.fino(.7):
        z, t = .24, .24 + a * .42; h.barrido(rect(-l, -a, l, a), [(0, 0), (0, z), (-.09, z), (-.09, z - .08)], 'blanco_pn'); a -= .08; l -= .08
        for s in (1, -1): h.plano([(-l * s, -a * s, z - .04), (l * s, -a * s, z - .04), (l * s, 0, t), (-l * s, 0, t)], 'tragaluz_pn'); h.plano([(l * s, -a * s, z - .04), (l * s, a * s, z - .04), (l * s, 0, t)], 'tragaluz_pn')
        n = max(2, round(2 * l / .72)); h.repite(lambda: [h.tubo([(0, -a * s, z), (0, 0, t + .03)], .032, 'blanco_pn', 3, False) for s in (1, -1)], [(-l + 2 * l * k / n, 0, 0) for k in range(n + 1)]); h.tubo([(-l, 0, t + .03), (l, 0, t + .03)], .045, 'blanco_pn', 4)
def tejado(h):
    """El único techo de teja: canales de barro de tres tonos, con la esquina cortada como el edificio."""
    P = [(6.4, -31.6), (19.1, -31.7), (20., -30.9), (16.5, -27.2), (6.4, -27.2)]; z = lambda y: 5.66 + (y + 31.7) / 4.5 * .5; faldon(h, P, T1, lambda x, y: z(y) - .02, 'amar_pn'); paso = .3; H = {}
    fila = lambda y: [(0, y, z(y)), (.05, y, z(y) + .085), (.15, y, z(y) + .11), (.22, y, z(y) + .07), (.25, y, z(y)), (paso, y, z(y))]
    for k in range(44):
        x = 6.3 + paso * k; m = ('teja2_pn' if k % 3 else 'teja_pn') if 11. < x < 14.6 else ('teja_pn', 'teja3_pn', 'teja_pn', 'teja_pn', 'teja3_pn')[k * 3 % 5]; H.setdefault((m, x < 16.2 or x), []).append(x)
    with h.fino(.62):
        for (m, x), L in H.items(): hi = -27.08 if x is True else -27.08 - max(0, L[0] + .15 - 16.5) * 1.057; h.repite(lambda: h.malla([fila(-31.82), fila(hi)], m, suave=False), [(q, 0, 0) for q in L])
    h.tubo([(6.3, -27.1, 6.2), (16.5, -27.1, 6.2), (19.5, -30.4, 5.88)], .07, 'cal_pn', 5)
def tinaco(h, x, y, z=T1): copia(h, 'tinaco', lambda: (h.torno([(.6, 0), (.63, .06), (.63, .3), (.6, .34), (.63, .38), (.63, .62), (.6, .66), (.63, .7), (.63, .9), (.5, 1.02), (.25, 1.08)], 'tinaco_pn', n=11, filo=25), h.torno([(.27, 1.06), (.27, 1.13), (0, 1.16)], 'tinaco2_pn', n=8, filo=25)), x, y, z)
def gas(h, x, y, g): copia(h, 'gas', lambda: (h.tubo([(-1.05, 0, .55), (-.98, 0, .55), (-.8, 0, .55), (.8, 0, .55), (.98, 0, .55), (1.05, 0, .55)], [.1, .27, .37, .37, .27, .1], 'gas_pn', 10), [h.caja(a - .07, -.3, 0, a + .07, .3, .26, 'cantera_pn') for a in (-.55, .55)], h.caja(-.14, -.12, .9, .14, .12, 1.02, 'rojo_tq')), x, y, T1, g)
def tiro(h, x, y, e=1.): copia(h, 'tiro', lambda: h.torno([(.24, 0), (.24, .08), (.15, .1), (.15, .72), (.31, .74), (.0, .98)], 'gas_pn', n=8, filo=25), x, y, T1, 0, e)   # la salida de una campana de cocina
def clima(h, x, y, g=0): copia(h, 'clima', lambda: (h.caja(-.5, -.2, .08, .5, .2, .78, 'gas_pn'), h.plano([(-.18 + .27 * cos(t), -.215, .43 + .27 * sin(t)) for t in np.linspace(0, 2 * pi, 11)[:-1]], 'tinaco2_pn')), x, y, T1, g)
def tiesto(h, x, y, k): copia(h, ('tiesto', k % 3), lambda: (h.torno([(.17, 0), (.25, .36), (.27, .36), (.27, .42), (.2, .42)], 'barro_tq', n=8, filo=30), A.racimos(h, 0, 0, .68, .36, .36, .3, ('hoja_tq', 'hoja_tq', 'verde_h_tq')[k % 3], 6 + k % 3, -.2)), x, y, T1, k * 50, 1 + .16 * (k * 7 % 5))
def tendedero(h, x, y0, y1, telas):
    """Los manteles recién lavados, en su mecate."""
    [h.tubo([(x, y, T1), (x, y, T1 + 1.45)], .035, 'caoba_pn', 5) for y in (y0, y1)]; n = len(telas); w = (y1 - y0 - .3) / n; z = T1 + 1.4; comba = lambda y: z - .3 * (1 - ((y - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2); q = np.linspace(y0, y1, 7); h.tubo([(x, y, comba(y)) for y in q], .012, 'cal_tq', 3, False)
    for k, t in enumerate(telas):
        c = y0 + .15 + w * (k + .5); a = LADO / 2
        with h.fino(2.4): copia(h, ('tendido', t), lambda: [h.malla([[(s * (.03 + b * .05 * (-1) ** i), s * u, v) for i, u in enumerate(np.linspace(-a, a, 5))] for v, b in ((-.78, 1.), (0, 0.))], t, suave=False) for s in (1, -1)], x, c, comba(c) - .01, 4 * (k % 3 - 1))
def antena(h, x, y, g):
    with h.en(x, y, T1, g):
        F = [[(r * cos(t), -.12 - (r * sin(t)) * .62 + q * .78, .95 + (r * sin(t)) * .78 + q * .62) for t in np.linspace(0, 2 * pi, 11)] for r, q in ((.02, 0), (.3, .05), (.5, .15))]; h.malla(F[::-1], 'gas_pn', cerrada=True); h.malla(F, 'gas_pn', cerrada=True); h.tubo([(0, 0, 0), (0, 0, .9)], .04, 'tinaco2_pn', 5); barra(h, (0, -.12, .7), (0, .3, 1.3), .015, 'tinaco2_pn', 3)
def azotea(h):
    h.lado = 'azotea'; O, C, J, K = adentro(.3), adentro(.68), adentro(4.9), adentro(5.04); fr = lambda i, Q: [((x - E[i][0]) * u + (y - E[i][1]) * v, (y - E[i][1]) * u - (x - E[i][0]) * v) for L in (tramo(i)[2],) for u, v in (((E[(i + 1) % 8][0] - E[i][0]) / L, (E[(i + 1) % 8][1] - E[i][1]) / L),) for x, y in Q]
    for i in range(8):   # el techo del portal: canal al pie del pretil y tableros de petatillo
        a, b, L, g = tramo(i); s = (i + 1) % 8; gris = {2: (3, 5, 7), 4: (2, 9), 6: (6,), 0: (4, 11)}.get(i, ())
        with h.en(*a, 0, g):
            with h.fino(.6): h.tapa(fr(i, [O[i], O[s], C[s], C[i]]), T0, 'canal_pn')
            tableros(h, fr(i, [C[i], C[s], J[s], J[i]]), T0, 0, 18 if i % 2 == 0 else 3, lambda k, f: 'petatillo3_pn' if k in gris else ('petatillo_pn', 'petatillo2_pn', 'petatillo_pn', 'petatillo_pn', 'petatillo2_pn')[(k * 3 + i) % 5])
    G = [((-MX, PY[1] + .3), (MX, MY), 0, 13), ((-MX, -MY), (MX, PY[0] - .3), 0, 13), ((-MX, PY[0] - .3), (PX[0] - .3, PY[1] + .3), 1, 12), ((PX[1] + .3, PY[0] - .3), (MX, PY[1] + .3), 1, 12)]
    for q, ((x0, y0), (x1, y1), e, n) in enumerate(G): tableros(h, rect(x0, y0, x1, y1), T0, e, n, lambda k, f: 'petatillo3_pn' if (q, k) in ((2, 3), (2, 4), (2, 5), (0, 9), (3, 8)) else ('petatillo_pn', 'petatillo2_pn', 'petatillo_pn')[(k * 5 + q) % 3])   # y el del corredor del patio
    with h.fino(.5):   # el escalón de los cuartos, con su pretil blanco
        p = [(0, T0 - .05), (0, T1 + .16), (.05, T1 + .16), (.05, T1 + .26), (-.14, T1 + .26), (-.14, T1 - .05)]; h.barrido(J, p, 'blanco_pn'); h.barrido(rect(-MX, -MY, MX, MY)[::-1], p, 'blanco_pn')
    M = lambda q: lambda k, f: ('tablero_pn', 'tablero2_pn', 'tablero_pn', 'tablero_pn', 'tablero2_pn', 'tablero_pn', 'tablero_pn')[(k * 3 + f * 5 + q) % 7]
    x, y = MX + .14, MY + .14
    for q, (P, e, n) in enumerate(((recorta(K, 1, y, 99), 0, 15), (recorta(K, 1, -99, -y), 0, 15), (recorta(recorta(K, 0, -99, -x), 1, -y, y), 1, 13), (recorta(recorta(K, 0, x, 99), 1, -y, y), 1, 13))): tableros(h, P, T1, e, n, (lambda k, f: 'servicio_pn' if 6 < k < 11 else M(3)(k, f)) if q == 3 else M(q), 2, .09, .3)
    # lo que enseña el satélite
    lamina(h, 1.6, 23.9, 10., 30., 5.78, 6.08, 1, 'lamina_pn'); lamina(h, -28., 2.4, -23., 10.9, 5.78, 6.08, 0, 'lamina_pn'); lamina(h, 21.9, -20., 26.4, -4.9, 5.78, 6.08, 0, 'lamina_pn'); lamina(h, -27.6, -25.6, -23., -19.6, 5.72, 5.95, 0, 'lamina2_pn', .4)
    P = [(23.6, -27.6), (25.2, -24.7), (20.9, -24.7)]; zf = lambda x, y: 5.74 + (y + 27.6) * .07; faldon(h, P, T1, lambda x, y: zf(x, y) - .02, 'cal_pn')
    with h.fino(.6): h.plano([(x, y, zf(x, y)) for x, y in P], 'lamina3_pn')
    tragaluz(h, -7.2, 24.9, -3.5, 29.2); tragaluz(h, 21.7, -24.4, 25., -20.3); tragaluz(h, .1, -26.1, 4.5, -24.); tejado(h)
    for x, y in ((-12.7, -29.4), (-11.3, -29.3), (-6.5, -29.4), (-5.1, -29.4), (-1.2, -29.), (-11.6, -25.6), (-24.1, 12.2), (-24.1, 13.7), (-23.9, 15.3), (-24.1, 16.8)): tinaco(h, x, y)
    for k, (x, y) in enumerate(((-19.6, 28.9), (-18.4, 27.6), (-19.2, 26.2), (-17.4, 29.1), (-16.6, 26.6), (-15.2, 28.3), (-14.6, 25.6), (-21.3, -28.6), (-20.2, -29.4), (-20.6, -27.3), (-19., -28.2), (-18.6, -26.6), (-17.6, -29.3), (-16.9, -27.4))): tiesto(h, x, y, k)
    # lo que no se alcanza a distinguir: cocina, gas, clima y el patio de servicio con los manteles tendidos
    gas(h, -26.4, -4., 90); gas(h, 13., 28.4, 4); gas(h, -15.2, -25., -6)
    for x, y, e in ((-2., -26.6, 1.), (-9., -26.2, 1.2), (12.4, 25.4, 1.), (15.6, 27.2, 1.25), (-25.6, -1., 1.), (-26.8, 20.6, 1.2), (24.6, -2.6, 1.), (-10.6, 26.6, 1.)): tiro(h, x, y, e)
    for x, y, g in ((17.4, 25., 0), (18.8, 25., 0), (-22.9, 20.4, 90), (-22.9, 22., 90), (-26., -14.6, 90), (3.2, -30.2, 180), (4.6, -30.2, 180)): clima(h, x, y, g)
    tendedero(h, 23.6, 1.2, 7.4, ('mantel_r_pn', 'mantel_a_pn', 'mantel_r_pn', 'mantel_r_pn', 'mantel_a_pn')); tendedero(h, 25.4, 1.2, 7.4, ('mantel_a_pn', 'mantel_r_pn', 'mantel_a_pn', 'mantel_r_pn', 'mantel_a_pn'))
    for m, (x0, y0, x1, y1), za, zb in (('sombra_pn', (22.6, 9.6, 27.2, 15.4), 7., 6.75), ('toldo_a_pn', (-28., -19., -26.1, -10.6), 6.35, 6.7)):   # la malla del patio de servicio y la lona azul
        z = lambda x, y: za + (zb - za) * (x - x0) / (x1 - x0) - .22 * sin(pi * (x - x0) / (x1 - x0)) * sin(pi * (y - y0) / (y1 - y0)); R = [[(x, y, z(x, y)) for x in np.linspace(x0, x1, 5)] for y in np.linspace(y0, y1, 6)]
        with h.fino(.5): h.malla(R, m); h.malla([[(x, y, q - .025) for x, y, q in c] for c in zip(*R)], m); [h.tubo([(x, y, T1), (x, y, z(x, y))], .04, 'caoba_pn', 5) for x in (x0 + .1, x1 - .1) for y in (y0 + .1, y1 - .1)]
    for k, (x, y, z) in enumerate(((23.2, 11., 0), (23.2, 11.5, 0), (23.2, 11., .3), (23.7, 11.2, 0), (23.2, 11.5, .3), (23.2, 11., .6), (26.5, 13.9, 0), (26.5, 14.4, 0), (26.5, 13.9, .3))): copia(h, ('caja', k * 5 % 4), lambda: h.caja(-.21, -.21, 0, .21, .21, .28, ('rojo_tq', 'amar_tq', 'azul_tq', 'verde_h_tq')[k * 5 % 4]), x, y, T1 + z, k * 11 % 9 - 4)
    h.caja(25., 14.2, T1, 26., 15., T1 + .85, 'cantera_pn'); h.caja(22.9, 13.4, T1, 23.7, 15., T1 + .75, 'caoba_pn'); antena(h, 19.6, 27.6, 25); h.caja(-1.9, 28.1, T1, -.8, 29.2, T1 + .4, 'blanco_pn'); h.caja(-2., 28., T1 + .4, -.7, 29.3, T1 + .47, 'lamina3_pn')
    for q in ([(-12., -28.6), (-12., -24.4), (-3.4, -24.4)], [(-5.8, -28.6), (-5.8, -24.4)], [(-24.1, 18.), (-22., 18.), (-22., 23.)], [(-25., -4.), (-22.2, -4.), (-22.2, 1.)]): h.tubo([(x, y, T1 + .07) for x, y in q], .045, 'cobre_pn', 4)
    luz(h, 25., 12.4, 6.6, (0, -.2, -1), A.CA, 150, 165); luz(h, 24.5, 4.4, 7.2, (0, 0, -1), A.CA, 110, 165); luz(h, -27., -14.8, 6.2, (.1, 0, -1), A.CA, 90, 160); luz(h, -17.4, 27.6, 7.2, (0, 0, -1), A.CA, 80, 165); luz(h, -8.8, -28., 7.2, (0, 0, -1), A.CA, 90, 165)

# ---- el patio ----
def fachada(h, a, b, n, sem):
    """Un lado del patio: pilares cuadrados con capitel, arcos rebajados, el toldo de media luna de cada claro y su cornisa."""
    L = hypot(b[0] - a[0], b[1] - a[1]); w = L / n; h.lado = f'p{sem}'
    with h.en(*a, 0, degrees(atan2(b[1] - a[1], b[0] - a[0]))):
        h.repite(lambda: claro(h, 0, w, w / 2, w / 2 - .33, .95, 5.0, .5, 'amar_pn', 2.5, 12, .2), [(w * k, 0, 0) for k in range(n)])
        def poste():
            h.prisma(rect(-.27, .0, .27, .5), PISO, 2.3, 'amar_pn', tapa=False); h.prisma(rect(-.31, -.04, .31, .54), 0, .55, 'zocalo_pn'); h.barrido(rect(-.27, 0, .27, .5), [(0, 2.22), (.05, 2.24), (.05, 2.36), (.1, 2.4), (.1, 2.5), (0, 2.5)], 'blanco_pn')
        h.repite(poste, [(w * k, 0, 0) for k in range(1, n)])
        with h.fino(.6): h.barrido([(0, 0), (L, 0)], [(-.3, 5.0), (0, 5.0), (.08, 5.02), (.08, 5.12), (.18, 5.18), (.18, 5.34), (-.3, 5.36)], 'blanco_pn', False, tapas=False)
        s = w / 2 - .12; h.repite(lambda: concha(h, s, 1.25, 2.52, 1.28), [(w * (k + .5), -.02, 0) for k in range(n)])
        for k in range(1, n):
            if k % 2: farol(h, w * k, 3.2, 1.3, .8)
        # el salón: su muro del fondo, los dos cantos y los faroles; las esquinas quedan abiertas, para que se vea el patio desde la calle
        q = 5.2; D = 6.4; h.lado = f's{sem}'; corredor(h, q, L - q, 4.3, 5, lambda k: ((1.9, 2.75, 1), (1.7, 1.6, 0))[k % 2]); colgantes(h, [(w * (k + .5), 2.1) for k in range(1, n - 1)])
        with h.fino(.4): h.muro((q, 4.3 + D), (q, 4.3), PISO, CLARO, 'dentro_pn'); h.muro((L - q, 4.3), (L - q, 4.3 + D), PISO, CLARO, 'dentro_pn')
@fina(.6)
def concha(h, s, v, z, H, mat='lona_pn', m=12):
    """Toldo de media luna: la lona, su raya y su dobladillo claros, y por dentro el color de la tela con el sol detrás."""
    fila = lambda t: [(s * cos(pi - pi * j / m) * cos(pi / 2 * t) ** .7, -v * sin(pi * j / m) ** .75 * cos(pi / 2 * t), z + H * sin(pi / 2 * t)) for j in range(m + 1)]; fin = [(s * .12 * cos(pi - pi * j / m), 0, z + H) for j in range(m + 1)]
    for t, q in (((0, .07), mat), ((.07, .13), 'crema_tq'), ((.13, .36, .58, .8), mat)): h.malla([fila(u) for u in t] + ([fin] if t[0] == .13 else []), q)
    h.malla([[(x * .93, y * .93, q - .1) for x, y, q in c] for c in zip(*[fila(t) for t in (0, .07, .13, .36, .58, .8)], fin)], 'lona_d_pn')   # a un palmo de la lona, que de lejos la malla ligera las cruzaba
    P = fila(0); pico = lambda j: z - .21 + .05 * (j % 2); h.malla([[(x, y - .004, pico(j) + .055) for j, (x, y, _) in enumerate(P)], [(x, y - .004, z) for x, y, _ in P]], mat, suave=False); h.malla([[(x, y - .006, pico(j)) for j, (x, y, _) in enumerate(P)], [(x, y - .006, pico(j) + .058) for j, (x, y, _) in enumerate(P)]], 'crema_tq', suave=False)
    h.malla([[(x, y + .01, pico(j)) for j, (x, y, _) in reversed(list(enumerate(P)))], [(x, y + .01, z) for x, y, _ in P[::-1]]], 'lona_d_pn', suave=False)
def quiosco(h):
    """El templete de los mariachis: base de sillares con su cenefa de conchas, barandal de roleos, globos de luz y techo de dos aguas."""
    h.lado = 'quiosco'; oct = lambda r: regular(0, 0, r, 8); f = 'fierro_tq'
    with h.en(*QUIOSCO, 0):
        h.prisma(oct(5.45), .0, 1.5, 'sillar_pn', tapa=False); h.barrido(oct(5.45), [(.12, 0), (.12, .22), (0, .28)], 'sillar_pn'); h.barrido(oct(5.45), [(0, 1.44), (.16, 1.5), (.16, 1.86), (.1, 1.9)], 'cantera_pn')
        with h.fino(.5): h.tapa(oct(5.55), 1.9, 'barro_pn')
        for i in range(8):   # las conchitas de la cenefa y los agujeros de arriba
            g = 45 * i
            with h.en(0, 0, 0, g):
                l = 5.45 * sin(pi / 8) / cos(pi / 8); k = 11; copia(h, 'concha', lambda: h.repite(lambda: h.losa([(-.17, 1.5), (-.15, 1.4), (-.08, 1.32), (0, 1.3), (.08, 1.32), (.15, 1.4), (.17, 1.5)], -.1, .0, 'cantera_pn', atras=False), [(-l + 2 * l * (j + .5) / k, -5.45, 0) for j in range(k)]))
                copia(h, 'hoyos', lambda: h.repite(lambda: h.disco(0, -5.615, 1.7, .05, 'noche_pn', 7), [(-l + 2 * l * (j + .5) / 9, 0, 0) for j in range(9)]))
                if i != 6: copia(h, 'reja', lambda: A.barandal(h, [(-l + .06, -5.3), (l - .06, -5.3)], 1.9, .95, l * 2 / 5 - .03, 0, 'rizo', .013, f)); copia(h, 'flores', lambda: [pascua(h, -l + 2 * l * (j + .5) / 5, -5.42, 1.9, j) for j in range(5)])
        P = oct(5.3)
        for i, (x, y) in enumerate(P): copia(h, 'globos', lambda: globos(h), x, y, 1.9, degrees(atan2(y, x)) + 90)
        # el techo: dos tiros de lámina con su linternilla
        a, b = oct(6.35), oct(2.3); cierra = lambda q, z: [(x, y, z) for x, y in q + q[:1]]
        with h.fino(.6): h.malla([cierra(a, 4.72), cierra(b, 5.95)], 'vino_pn', suave=False)
        h.malla([cierra(b, 5.95), cierra(b, 6.22)], 'noche_pn', suave=False); h.malla([cierra(oct(2.75), 6.16), cierra(oct(.12), 7.0)], 'vino_pn', suave=False); h.tapa(oct(2.75), 6.16, 'noche_pn', abajo=True)
        with h.fino(.4): h.malla([cierra(b, 5.86), cierra(oct(6.3), 4.66)], 'noche_pn', suave=False); h.tapa(b, 5.86, 'noche_pn', abajo=True)
        h.torno([(.12, 6.98), (.16, 7.06), (.08, 7.16), (.12, 7.3), (.03, 7.44), (.015, 7.9)], f, n=8)
        for r, z, H, k in ((6.36, 4.74, .34, 14), (2.76, 6.17, .2, 7)):
            for i in range(8):
                with h.en(0, 0, 0, 45 * i): copia(h, ('cenefa', r), lambda: cenefa(h, r, z, H, k))
        for i, (x, y) in enumerate(oct(6.33)): barra(h, (x, y, 4.75), (b[i][0], b[i][1], 5.97), .03, f, 4)
        for g in range(0, 360, 90): luz(h, 1.6 * cos(radians(g)), 1.6 * sin(radians(g)), 4.6, (0, 0, -1), A.OR, 170, 160)
        with h.en(0, 0, 0, 270): escalera(h)
def cenefa(h, r, z, H, k):   # la guarda de picos redondos del techo
    l = r * sin(pi / 8) / cos(pi / 8); w = 2 * l / k; c = [(-l + w * (i + j / 4), z - H * .5 - H * .5 * sin(pi * j / 4)) for i in range(k) for j in range(4)] + [(l, z - H * .5), (l, z), (-l, z)]; h.plano([(x, -r, q) for x, q in c], 'noche_pn'); h.plano([(x, -r + .01, q) for x, q in c[::-1]], 'noche_pn')
def globos(h):   # el poste con su ramo de globos
    f = 'fierro_tq'; h.tubo([(0, 0, 0), (0, 0, 2.95)], .05, f, 6, False); h.torno([(.1, 0), (.1, .1), (.055, .16)], f, n=8)
    for g, r, z in ((0, .0, 2.1), (90, .34, 1.98), (-90, .34, 1.98), (180, .34, 1.98)):
        x, y = r * sin(radians(g)), -.16 - (r * cos(radians(g)) if g == 180 else 0) * .8; h.tubo([(0, 0, z - .22), (x * .8, y, z - .2), (x, y, z - .02)], .014, f, 4, False); h.bola(x, y, z, .125, 'globo_pn', 9, 6)
    luz(h, 0, -.5, 2.1, (0, -.4, -1), A.OR, 120, 165)
def pascua(h, x, y, z, k=0):   # maceta de barro con su nochebuena
    with h.en(x, y, z): copia(h, 'pascua', lambda: (h.torno([(.1, 0), (.14, .2), (.155, .2), (.155, .25), (.12, .25)], 'barro_tq', n=8, filo=30), A.racimos(h, 0, 0, .36, .19, .19, .13, 'rojo_tq', 5, -.1)), 0, 0, 0, k * 40)
def escalera(h):
    n = 10; e = 1.9 / n
    for i in range(n): h.caja(-1., -5.6 - .3 * (n - i), 0, 1., -5.6 - .3 * (n - i - 1) + (.0 if i < n - 1 else .1), e * (i + 1), 'cantera_pn')
    for s in (-1, 1): h.prisma(rect(*sorted((s * 1., s * 1.22))[:1], -8.75, sorted((s * 1., s * 1.22))[1], -5.5), 0, .3, 'sillar_pn'); x = s * 1.11; h.malla([[(x - .11, -8.75, 0), (x + .11, -8.75, 0), (x + .11, -5.5, 0), (x - .11, -5.5, 0), (x - .11, -8.75, 0)], [(x - .11, -8.75, .42), (x + .11, -8.75, .42), (x + .11, -5.5, 2.3), (x - .11, -5.5, 2.3), (x - .11, -8.75, .42)]], 'sillar_pn', suave=False); h.plano([(x - .11, -8.75, .42), (x + .11, -8.75, .42), (x + .11, -5.5, 2.3), (x - .11, -5.5, 2.3)], 'cantera_pn')

# ---- mesas ----
@fina(.8)
def equipal(h, piel):
    """La silla de Jalisco: el tambor de tiras de cedro cruzadas, el asiento y el respaldo redondo de cuero con su correa en equis. Mira hacia -y."""
    m = 8; P = lambda r, z, k: (r * cos(2 * pi * k / m), r * sin(2 * pi * k / m), z)
    h.torno([(.2, .04), (.2, .42)], 'noche_pn', n=6, suave=False)
    for k in range(m):   # tiras en equis
        for s in (1, -1): a, b = P(.262, .0, k), P(.252, .43, k + s); d = .027; n = (cos(2 * pi * (k + s / 2) / m), sin(2 * pi * (k + s / 2) / m)); t = (-n[1] * d, n[0] * d); h.plano([(a[0] - t[0], a[1] - t[1], a[2]), (a[0] + t[0], a[1] + t[1], a[2]), (b[0] + t[0], b[1] + t[1], b[2]), (b[0] - t[0], b[1] - t[1], b[2])], 'cedro_pn')
    h.torno([(.272, .0), (.277, .055)], 'cedro_pn', n=m); h.torno([(.285, .41), (.287, .47), (.0, .5)], piel, n=9, filo=40)
    q = 9; an = [radians(-28 + 236 * i / (q - 1)) for i in range(q)]; H = [.62, .72, .8, .86, .88, .86, .8, .72, .62]; r0, r1 = .287, .345
    fuera = [[(r0 * cos(t), r0 * sin(t), .45) for t in an], [(r1 * cos(t), r1 * sin(t), z) for t, z in zip(an, H)]]; h.malla(fuera, piel); h.malla([[(x * .92, y * .92, z) for x, y, z in f[::-1]] for f in fuera], piel)
    h.malla([[(r1 * k * cos(t), r1 * k * sin(t), z + d) for t, z in zip(an, H)] for k, d in ((1.012, -.034), (1.02, .006), (.905, .004))], 'correa_pn', suave=False)   # la orilla de cuero claro
    en = lambda j, v: tuple(1.012 * (1 - v) * p + 1.012 * v * o if k < 2 else (1 - v) * p + v * o for k, (p, o) in enumerate(zip(fuera[0][j], fuera[1][j])))   # un punto del respaldo, tantito afuera
    for s in (0, 1): V = [(.08, .16), (.28, .36), (.5, .58), (.7, .78), (.86, .94)]; V = V[::-1] if s else V; h.malla([[en(2 + k, v[0]) for k, v in enumerate(V)], [en(2 + k, v[1]) for k, v in enumerate(V)]], 'correa_pn')
def servicio(h, v):
    """Lo que hay en la mesa: 0, florero y servilletas; 1, jarra de barro con dos vasos; 2, totopos, salsa y dos botellas; 3, cazuela de barro con sus popotes."""
    vaso = lambda x, y, m='vaso_pn': h.torno([(.034, .76), (.042, .88), (0, .87)], m, x, y, n=6)
    if v == 0: h.torno([(.045, .76), (.06, .82), (.035, .88), (.05, .92)], 'azul_tq', .06, .1, n=7); [h.bulto(.06 + .07 * cos(t), .1 + .07 * sin(t), 1.0 + .03 * (k % 2), .06, .06, .05, ('naran_tq', 'amar_tq', 'cal_tq', 'rosa_tq')[k], 6, 3) for k, t in enumerate((0, 1.7, 3.2, 4.8))]; h.caja(-.24, -.02, .76, -.12, .06, .88, 'azul_tq')
    elif v == 1: h.torno([(.06, .76), (.1, .84), (.095, .92), (.05, .98), (.065, 1.04), (.05, 1.03)], 'barro_tq', .08, .12, n=9, filo=40); h.tubo([(.17, .12, .87), (.23, .12, .95), (.14, .12, 1.02)], .012, 'barro_tq', 3, False); vaso(-.16, .06); vaso(.02, -.2, 'jamaica_pn'); h.torno([(.05, .76), (.075, .8), (0, .79)], 'rojo_tq', -.22, -.2, n=7)
    elif v == 2: h.torno([(.1, .76), (.15, .84), (0, .82)], 'cedro_pn', -.08, .04, n=9, filo=40); [h.plano([(-.08 + .09 * cos(t), .04 + .09 * sin(t), .83), (-.08 + .03 * cos(t + 1.4), .04 + .03 * sin(t + 1.4), .9), (-.08 + .05 * cos(t + 2.6), .04 + .05 * sin(t + 2.6), .82)], 'amar_tq') for t in (0, 1.3, 2.5, 3.8, 5.1)]; h.torno([(.05, .76), (.075, .8), (0, .79)], 'rojo_tq', .14, -.1, n=7); [h.torno([(.032, .76), (.032, .88), (.013, .94), (.013, .99), (0, .99)], 'botella_pn', x, y, n=6, filo=40) for x, y in ((.2, .16), (-.26, -.2))]
    else: h.torno([(.08, .76), (.13, .82), (.14, .87), (.12, .87), (.11, .84), (0, .85)], 'barro_tq', .02, .04, n=10, filo=40); [h.tapa(circulo(.02 + .06 * cos(t), .04 + .06 * sin(t), .036, 7), .866 + .004 * k, m) for k, (t, m) in enumerate(((.3, 'naran_tq'), (2.2, 'amar_tq'), (4.2, 'verde_h_tq')))]; [barra(h, (.02, .04, .85), (x, y, 1.02), .007, m, 3) for x, y, m in ((-.08, .12, 'rojo_tq'), (.12, .13, 'cal_tq'))]; vaso(-.22, -.14); vaso(.24, -.12)
def pata(h): h.torno([(.24, 0), (.24, .05), (.06, .1), (.06, .7)], 'caoba_pn', n=7)
def mantel(h, tela):
    """La tela, extendida sobre la mesa y con un pliegue en cada esquina. El dibujo es el de la tela plana, así que los cuadros doblan en la orilla sin cortarse."""
    a = LADO / 2; h.tapa(rect(-a, -a, a, a), .76, tela); arriba, abajo, D = [], [], []
    for k in range(4):
        n = (cos(pi / 2 * k - pi / 2), sin(pi / 2 * k - pi / 2)); l = (-n[1], n[0])
        for u, o, z in ((-1, 0, .39), (-.84, .014, .475), (-.55, .05, .48), (0, .034, .505), (.55, .05, .48), (.84, .014, .475)):
            x, y = n[0] * a + l[0] * a * u, n[1] * a + l[1] * a * u; dx, dy = (n[0] - l[0], n[1] - l[1]) if u == -1 else n; e = .062 if u == -1 else o
            arriba.append((x, y, .76)); abajo.append((x + dx * e, y + dy * e, z)); D.append((x + dx * (.76 - z), y + dy * (.76 - z)))
    for q in (arriba, abajo, D): q.append(q[0])
    h.malla([abajo, arriba], tela, suave=False, m=lambda i, j, p: arriba[j][:2] if i else D[j])
def mesa(h, tela, v):
    """El pie, el mantel y lo servido son piezas aparte: del mantel hay pocos y van con mucho más textura que lo demás, para que los cuadros salgan de orilla dura a tres metros."""
    sitio = h.lado; h.lado = 'sombra' if sitio == 'sombra' else 'patio'
    copia(h, 'pata', lambda: pata(h))
    with h.fino(5. if h.lado == 'sombra' else 7.6): copia(h, ('mantel', tela, v), lambda: mantel(h, tela))
    with h.fino(1.05): copia(h, ('servicio', v), lambda: servicio(h, v))
    h.lado = sitio
def juego(h, x, y, z, g, tela, k=0, sillas=4, piel='cuero_pn'):
    """Una mesa con sus equipales, algo movidos. Cuatro de cada diez están ocupados: la lista de quién se sienta la imprime comensales.py para la página."""
    with h.en(x, y, z, g):
        mesa(h, tela, TELA.index(tela) + (h.lado != 'sombra'))
        for i in range(sillas):
            t = 90 * i + ((k * 7 + i * 13) % 17 - 8); d = .84 + .04 * ((k + i) % 3); a = (d * sin(radians(t)), -d * cos(radians(t)), 0, t + 180 + ((k * 5 + i * 3) % 9 - 4) * 3); copia(h, ('equipal', piel), lambda: equipal(h, piel), *a)
            if (k * 11 + i * 7 + k // 3) % 5 in ((0, 2) if k % 4 else (0, 1, 2, 3)) and k % 6 != 5:   # hay mesas llenas y mesas solas
                with h.en(*a): T = h.T; h.sentados.append((T[4], T[5], T[6], degrees(atan2(T[2], T[0]))))
TELA = ('mantel_r_pn', 'mantel_a_pn', 'mantel_c_pn')
def mesas(h):
    """En los portales, en el patio y en el salón, dejando libre el paso y cuatro metros alrededor del quiosco."""
    k = 0; h.lado = 'sombra'
    for i in range(8):
        a, b, L, g = tramo(i); n = int((L - 3.) / 2.75) if i % 2 == 0 else 2
        with h.en(*a, PISO, g):
            for j in range(n):
                x = (1.9 + (L - 3.8) * j / max(1, n - 1)) if i % 2 == 0 else (1.75, L - 1.75)[j]
                if i % 2 == 0 and abs((x / L * 5) % 2 - .5) < .22: continue   # frente a las puertas
                juego(h, x, 2.1 + .25 * ((j * 3) % 3 - 1), 0, (j * 29 % 5 - 2) * 6, TELA[(k * 2 + k // 3) % 3], k, piel='cuero2_pn' if i == 2 else 'cuero_pn'); k += 1
    a, b = PX; c, d = PY
    for (p, q, n) in (((a, d), (b, d), 8), ((b, d), (b, c), 9), ((b, c), (a, c), 8), ((a, c), (a, d), 9)):   # el salón, un claro sí y otro no
        L = hypot(q[0] - p[0], q[1] - p[1]); w = L / n
        with h.en(*p, PISO, degrees(atan2(q[1] - p[1], q[0] - p[0]))):
            for j in range(1, n - 1): juego(h, w * (j + .5), 1.75, 0, (j * 29 % 5 - 2) * 6, TELA[(k + k // 2) % 3], k, 4 if j % 2 else 3); k += 1
    h.lado = 'patio'
    for i in range(44):
        t = 2 * pi * i / 22 + (.14 if i >= 22 else 0); r = 10.7 if i < 22 else 14.; x, y = r * cos(t) * 1.02, r * sin(t) * 1.12
        if abs(x) > 15.2 or abs(y) > 17.2 or (y < 0 and abs(x) < 1.8) or (abs(y) < 1.9 and x < 0) or any(hypot(x - q[0], y - q[1]) < 2.55 for q in ARRIATES): continue
        juego(h, x, y, SUELO, i * 31 % 90, TELA[(i * 5 + i // 4) % 3], i)
ARRIATES = [(-11.6, 12.9), (11.8, 12.5), (-12., -12.8), (11.6, -13.1)]   # los cajetes redondos con los árboles viejos
ARBOLES = [(-11.6, 12.9, 9.2), (11.8, 12.5, 8.6), (-12., -12.8, 8.8), (11.6, -13.1, 9.4)]
HILOS = [((6.4 * cos(t), 6.4 * sin(t), 4.72), (17. * cos(t) / m, 17. * sin(t) / m, 5.02) if abs(cos(t)) * 19 > abs(sin(t)) * 17 else (19. * cos(t) / n, 19. * sin(t) / n, 5.02)) for k in range(16) for t in (2 * pi * (k + .5) / 16,) for m, n in ((abs(cos(t)), abs(sin(t))),)]   # del techo del quiosco a los muros del patio
hilo = lambda p, q, t: p[2] + (q[2] - p[2]) * t - 2.6 * t * (1 - t)   # la altura del hilo, con su comba
def farolillo(h, x, y, z, k):   # de papel de china, en gajos de colores
    def hace():
        for j in range(8): a, b = 2 * pi * j / 8, 2 * pi * (j + 1) / 8; h.malla([[(r * cos(t), r * sin(t), q) for t in (a, b)] for r, q in ((.05, -.3), (.19, -.1), (.19, .1), (.05, .3))], (('papel_r_pn', 'papel_v_pn', 'papel_n_pn', 'papel_a_pn'), ('papel_m_pn', 'papel_r_pn'), ('papel_a_pn', 'papel_m_pn', 'papel_r_pn', 'papel_m_pn'))[k % 3][j % (4, 2, 4)[k % 3]], suave=False)
        h.tubo([(0, 0, .3), (0, 0, .42)], .006, 'fierro_tq', 3, False); h.tubo([(0, 0, -.5), (0, 0, -.3)], [.03, .012], 'rosa_tq', 4, False)
    copia(h, ('farolillo', k % 3), hace, x, y, z, k * 23)
def patio(h):
    h.lado = 'piso'
    with h.fino(.55): h.tapa(rect(PX[0], PY[0], PX[1], PY[1]), SUELO, 'ladrillo_pn')
    for i, (x, y) in enumerate(ARRIATES):   # tierra oscura, helechos, hojas moradas y piedra blanca; el árbol y las matas los pone la página
        h.torno([(1.72, 0), (1.72, .1), (1.6, .14), (1.6, .36), (1.68, .4), (1.68, .46), (1.42, .46), (1.42, .3)], 'cantera_pn', x, y, n=20, filo=30); h.tapa(circulo(x, y, 1.44, 18), .34, 'hondo_pn')
        for j in range(9): t = 2 * pi * j / 9 + i; A.penca(h, x + 1.08 * cos(t), y + 1.08 * sin(t), .34, .62, 9, .11, ('verde_h_tq', 'verde_o_tq', 'mora_tq')[(j + i) % 3], i * 9 + j, .95, .75)
        h.repite(lambda: h.bulto(0, 0, 0, .075, .06, .045, 'cal_tq', 5, 3), [(x + r * cos(t), y + r * sin(t), .35) for j in range(22) for r, t in ((1.28 + .07 * (j % 3), 2 * pi * j / 22 + .1 * (j % 4)),)])
        with h.en(0, 0, SUELO): [A.banca(h, x + 2.35 * cos(radians(g)), y + 2.35 * sin(radians(g)), g + 90) for g in (40 + 90 * i, 175 + 90 * i)]
    for k in range(7): t = radians(45 * k + (0 if k < 4 else 45) + 22.5); A.maceta(h, 6.15 * cos(t), 6.15 * sin(t), 0, .44, .7, 'barro_tq', ('mata', 'helecho')[k % 2], k)   # las ollas de barro al pie del quiosco
    for k, (p, q) in enumerate(HILOS):   # farolitos de papel de colores, en los mismos hilos que los focos de la página
        for t in ((.34, .72) if k % 2 else (.52,)): farolillo(h, *[p[j] + (q[j] - p[j]) * t for j in (0, 1)], hilo(p, q, t) - .42, k)
    a, b = PX; c, d = PY
    for k, (p, q, n) in enumerate((((a, d), (b, d), 8), ((b, d), (b, c), 9), ((b, c), (a, c), 8), ((a, c), (a, d), 9))): fachada(h, p, q, n, k)
    for x, y in ((a, c), (b, c), (b, d), (a, d)): h.prisma(rect(x - .3, y - .3, x + .3, y + .3), 0, 5.0, 'amar_pn')
    # de noche: la luz sale de cada arco al patio, los globos alumbran alrededor del quiosco y los hilos de focos, lo de en medio
    for p, q, n in (((a, d), (b, d), 8), ((b, d), (b, c), 9), ((b, c), (a, c), 8), ((a, c), (a, d), 9)):
        u, v = (q[0] - p[0]) / n, (q[1] - p[1]) / n; m = hypot(u, v); e, f = v / m, -u / m
        for k in range(n): luz(h, p[0] + u * (k + .5) + e * 1.5, p[1] + v * (k + .5) + f * 1.5, 2.9, (e * .5, f * .5, -1), A.CA, 95, 165)
    for t in range(8): t = radians(45 * t + 22.5); luz(h, 6.9 * cos(t), 6.9 * sin(t), 3.7, (.35 * cos(t), .35 * sin(t), -1), A.OR, 150, 165)
    for p, q in HILOS: luz(h, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 3.9, (0, 0, -1), A.CA, 90, 165)

def afuera(h):
    h.lado = 'calle'
    for i in REMATES:
        a, b, L, g = tramo(i)
        with h.en(*a, 0, g):
            for x in (L * .5 - 3.9, L * .5 + 3.9): copia(h, 'roja', lambda: A.sombrilla(h, 0, 0, 0, 1.45, 2.75, 'rojo_tq', 8, .2), x, -2.6); juego(h, x, -2.6, 0, 20 if x < 5 else 65, TELA[int(x) % 3], int(x) + i, 3)
            for x in (-.55, L + .55): A.macetero(h, x, -.75, .42, .74, 'barro_tq', 'palma', int(x) + 2)
    B = lambda: h.torno([(.12, 0), (.12, .09), (.075, .13), (.065, .6), (.09, .64), (.09, .7), (.062, .74), (.08, .82), (0, .92)], 'fierro_tq', n=7, filo=40)
    for P in ([(37.65 - .049 * (30.5 - y), y) for y in np.linspace(21.5, 3.5, 9)], [(37.65 - .049 * (30.5 - y), y) for y in np.linspace(-1.5, -33.5, 15)], [(x, -41.55 - .0284 * (x + 56)) for x in np.linspace(-24., 22., 21)]):   # lo de en medio, libre para pasar
        for x, y in P: copia(h, 'bolardo', B, x, y, 0)
        for (x, y), (u, w) in zip(P, P[1:]): h.tubo([(x + (u - x) * t, y + (w - y) * t, .67 - 1.1 * t * (1 - t)) for t in (.03, .2, .5, .8, .97)], .017, 'fierro_tq', 3, False)
REMATES = (1, 5)   # las esquinas con remate: la del suroeste y la del noreste, como se ven en el satélite
def modela(h):
    h.lado = ''; h.matas, h.sentados = [], []; LUCES.clear(); A.tapas(h)
    for i, n in ((0, 12), (2, 10), (4, 12), (6, 11)): lado(h, i, n)
    for i in (1, 3, 5, 7): frente(h, i, i in REMATES)
    h.lado = 'pilar'; [pilar(h, k) for k in range(8)]; cornisas(h, REMATES); portales(h); azotea(h); patio(h); quiosco(h); mesas(h); afuera(h)
    d = [A.PAPEL.get(m[:-3], 1.) if m.endswith('_tq') else 1. for m in h.mats]
    for k, m in {h.K[f[0]]: m for f, m in zip(h.F, h.FM)}.items(): h.cartas[k][4] *= d[m]
    dobla(h); h.P = acomoda(h.P)
    if LUCES: a, b = acomoda([l[0] for l in LUCES]), acomoda([l[1] for l in LUCES]); LUCES[:] = [(p, q, *l[2:]) for p, q, l in zip(a, b, LUCES)]
def suelo(s):
    q = np.linspace(-124.25, 125.75, 65); s.malla([[(x, y, float(terreno(x, y)) - .01) for x in q] for y in np.linspace(-123.25, 126.75, 65)], 'andador_tq', suave=False)
def vecinos(v):
    for x, y, z in ARBOLES:   # la sombra de las copas
        for k in range(5): t = 2 * pi * k / 5 + x; v.bulto(x + 1.7 * cos(t), y + 1.7 * sin(t), z - 1.6 + .5 * (k % 2), 1.6, 1.6, .8, 'copa_v_tq', 9, 5)
def lejos(h):
    h.prisma(E, -.4, 5.9, 'v', huecos=[rect(PX[0], PY[0], PX[1], PY[1])]); h.prisma(regular(*QUIOSCO, 5.5, 8), 0, 1.9, 'v'); h.torno([(6.3, 4.7), (2.3, 5.95), (0, 7.)], 'v', *QUIOSCO, n=8); dobla(h, 9.); h.P = acomoda(h.P)
