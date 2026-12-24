"""Casona neocolonial de tezontle y cantera, con portada labrada, torre-mirador de azulejo, portal y patio. La portada sigue la de la casa Zuno (fotos de Wikimedia Commons); lo demás es inventado.
Metros; el origen es el centro de la fachada, al ras del suelo; la calle queda hacia -y."""
from casona_kit import *
P, Z1, Z2 = 1.09, 5.49, 9.05   # piso de la planta baja, de la alta y pie de la cornisa
FE, CA, TE = 'fierro_a', 'cantera', 'tezontle'
def materiales(m):
    comunes(m); m.pintado('florero_', __import__('casona_herreria').florero(), 1.24, 1.86, sucio=.2, mancha=.03); m.piedra('tezontle', '#94493c', '#ad5b49', '#cfae97', .15, .21, .022, .05, .06, .35, .02, 0, cerca=.6, tipo=2, mota='#6e362f', cuanta=.2); m.piedra('piedra_n', '#4b4443', '#5f5654', '#bcaa98', .20, .30, .026, .05, .05, .35, .02, 0, cerca=.6, tipo=2, mota='#6f4a42', cuanta=.12)
    calado('h_cancel', 'cancel', '#8fa3a9'); calado('h_corazon', 'corazon', '#a9bdc2'); calado('h_ovalos', 'ovalos', '#a9bdc2'); calado('h_lanza', 'lanza', '#a9bdc2'); calado('celosia', 'celosia', '#a5602f'); m.liso('madera_c', '#b5682f', '#a65d2a', grano=.02, mancha=.05, sucio=.4, bump=0, veta=.06, cerca=.4); m.liso('sombra', '#3b2a22', '#35261f', grano=0, mancha=0, sucio=.2, bump=0, luz='#ffb05a', brillo=.25)

def anillo(h, R, r, z, y, n, alto=.03):
    """Los tableros labrados de una arquivolta: rosetas y aspas de hojas, separados por filetes."""
    for i in range(n):
        a = pi * (i + .5) / n; x, zz = R * cos(a), z + R * sin(a)
        if i == n // 2: continue
        if i % 2 == 0: h.roseta(x, zz, r, CA, y, 7, .045)
        else: [h.hoja(x, zz, r * 1.15, r * .72, a * 180 / pi + g, CA, y, .035) for g in (45, 135, 225, 315)]
    for i in range(1, n): a = pi * i / n; h.cinta([((R - r * 1.2) * cos(a), z + (R - r * 1.2) * sin(a)), ((R + r * 1.2) * cos(a), z + (R + r * 1.2) * sin(a))], .03, .028, CA, y)
def portada(h):
    W, HA = 1.05, 2.80; imp = P + HA - W; F = -.95
    with h.en(0, F):
        # cuerpo de tezontle con el zaguán
        h.muro((-2.95, 0), (2.95, 0), 0, Z1, TE, [dict(tipo='arco', u=2.95, z=P, w=2 * W, h=HA, n=20, prof=1.75, jamba='encalado')]); h.plano([(-2.95, -F, 0), (-2.95, 0, 0), (-2.95, 0, Z1), (-2.95, -F, Z1)], TE); h.plano([(2.95, 0, 0), (2.95, -F, 0), (2.95, -F, Z1), (2.95, 0, Z1)], TE)
        c = [(x, z) for x, z in vano('arco', 0, P, 2 * W, HA, 20)]; c = c[1:] + c[:1]
        h.moldura([(x, 0, z) for x, z in c], (0, -1, 0), [(0, -.40), (0, .03), (.03, .055), (.065, .055), (.065, .015), (.275, .015), (.275, .055), (.31, .055), (.34, .075), (.34, .12), (.37, .155), (.41, .155), (.41, .105), (.63, .105), (.63, .155), (.67, .175), (.72, .175), (.72, 0)], CA)
        anillo(h, W + .17, .092, imp, -.015, 13); anillo(h, W + .52, .105, imp, -.105, 15); h.clave(0, P + HA - .06, .40, .84, CA, .30); h.rizo(0, P + HA + .30, .30, 90, CA, 1.2, 1, .05, .05, -.33)
        for e in (-1, 1):
            a, b = sorted((e * (W - .02), e * (W + .76))); h.corte(a, b, imp - .20, [(0, 0), (.03, .02), (.03, .13), (.06, .15), (.06, .19), (0, .20)], CA, v0=.18); h.corte(a, b, P, [(.03, 0), (.03, .20), (0, .25)], CA, v0=.18)
            for u, r in ((W + .17, .06), (W + .52, .07)): h.roseta(e * u, imp - .125, r, CA, -.205, 6, .03)
            for k in range(3):
                z = P + .48 + k * .42; h.punta(e * (W + .17), z, .15, .28, CA, -.015, .05)
                if k == 1: h.roseta(e * (W + .52), z, .10, CA, -.105, 7, .045)
                else: [h.hoja(e * (W + .52), z, .16, .085, g, CA, -.105, .04) for g in (90, 270, 20, 160, 200, 340)]
        # pilastras, pedestales y columnas
        for e in (-1, 1):
            x = e * 2.25
            with h.en(0, 0): h.pilastra((x - .27, 0), (x + .27, 0), P, 4.69, .11, CA, .3, .26, .05); h.tablero(x - .16, P + .75, x + .16, 4.25, CA, -.112, .03, .035)
            r = rect(x - .36, -.88, x + .36, -.06); h.barrido(r, [(.05, 0), (.05, P + .10), (0, P + .15), (0, P + .36), (.03, P + .38), (.06, P + .42), (.06, P + .48), (0, P + .485)], CA); h.tapa(r, P + .485, CA); h.salomonica(x, -.48, P + .48, 4.69, .205, CA, .34, 12, .9)
        # entablamento con resaltos sobre las columnas
        m = [(-2.95, .02), (-2.95, 0), (-2.62, 0), (-2.62, -.78), (-1.88, -.78), (-1.88, 0), (1.88, 0), (1.88, -.78), (2.62, -.78), (2.62, 0), (2.95, 0), (2.95, .02)]; h.cornisa(m, 4.69, .80, .27, CA, False, .075); h.tapa(m, 5.50, CA)
        for e in (-1, 1): a = rect(e * 2.25 - .37, -.78, e * 2.25 + .37, 0); h.tapa(a, 4.69, CA, abajo=True)
        # escalinata
        q = [(-1.92 * cos(pi * i / 20), -1.75 * sin(pi * i / 20)) for i in range(21)]; al, hu = P / 7, .29; f = []
        for i in range(7, 0, -1): f += [(i * hu, P - i * al), (i * hu, P - (i - 1) * al - .05), (i * hu + .03, P - (i - 1) * al - .04), (i * hu + .03, P - (i - 1) * al - .008), (i * hu + .02, P - (i - 1) * al)]
        h.barrido(q, f + [(0, P)], CA, False, tapas=False); h.tapa(q, P, 'piso_barro')
        # zaguán: reja, farol y cancel de madera
        h.reja(-W, W, P - .02, P - .02 + 3.5 * W / 1.2, .30, 'h_cancel', 1, doble=.03)
        for x in (-W + .03, W - .03, 0): h.caja(x - .022, .28, P, x + .022, .34, imp + (0 if x else .0), 'fierro_n')
        h.farolillo(0, 1.0, P + 1.95, .55); h.tubo([(0, 1.0, P + 2.5), (0, 1.0, P + HA)], .01, 'fierro_n', 4, False); h.plano([(-W, .0, P + .002), (W, .0, P + .002), (W, 1.75, P + .002), (-W, 1.75, P + .002)], 'talavera')
        h.plano([(x, 1.75, z) for x, z in vano('arco', 0, P, 2 * W, HA, 20)], 'sombra'); h.reja(-W, W, P + .8, P + HA, 1.70, 'celosia', 9, doble=0); h.caja(-W, 1.62, P, W, 1.74, P + .85, 'madera_c')
        for x in (-W + .05, 0, W - .05): h.caja(x - .05, 1.60, P, x + .05, 1.70, P + HA, 'madera_c')
        for i in range(4): x = -W + .30 + i * .5; h.tablero(x - .19, P + .12, x + .19, P + .74, 'madera_c', 1.62, .035, .05); h.roseta(x, P + .43, .13, 'madera_c', 1.58, 4, .04)
        h.caja(-W, 1.58, imp - .05, W, 1.70, imp + .06, 'madera_c', base='madera_c')
        # balcón sobre su ménsula
        h.mensula(0, 4.58, .46, .91, .98, CA, -.05); [h.rizo(e * .40, 5.12, .46, 90 + e * 14, CA, 1.2, -e, .09, .07, -.29) for e in (-1, 1)]
        b = [(-1.12, 0), (-.82, -1.0), (.82, -1.0), (1.12, 0)]; h.barrido(b, [(-.10, 0), (-.02, .02), (-.02, .06), (.03, .08), (.03, .13), (0, .15)], CA, False, 5.49); h.tapa(b, 5.64, CA); h.tapa([(x * .93, y * .93) for x, y in b], 5.49, CA, abajo=True)
        h.barandal([(-1.03, .13), (-.77, -.93), (.77, -.93), (1.03, .13)], 5.64, .95, 'h_ovalos', FE)
        for x in (-.60, .60): h.maceta(x, -.74, 5.64, .12, .20)
        # segundo cuerpo: el arco por donde se ve el cielo
        Y0, Y1 = .14, .66; z0, w, ha = 5.50, .56, 2.25; vz = z0 + .14
        o = vano('arco', 0, vz, 2 * w, ha, 14); h.losa(rect(-1.30, z0, 1.30, 8.42), Y0, Y1, CA, huecos=[o])
        k = o[1:] + o[:1]; h.moldura([(x, Y0, z) for x, z in k], (0, -1, 0), [(0, -.02), (0, .06), (.04, .08), (.09, .08), (.09, .035), (.19, .035), (.19, .08), (.24, .08), (.24, 0)], CA)
        for i in range(9):
            a = pi * (i + .5) / 9
            if i != 4: h.punta((w + .14) * cos(a), vz + ha - w + (w + .14) * sin(a), .10, .10, CA, Y0 - .035, .03)
        h.clave(0, vz + ha - .04, .28, .46, CA, .16, Y0)
        for e in (-1, 1):
            a, b = sorted((e * (w - .02), e * (w + .30))); h.corte(a, b, vz + ha - w - .22, [(0, 0), (.03, .02), (.03, .12), (.06, .14), (.06, .18), (0, .19)], CA, v0=.09 - Y0, cerca=Y0 + .02); h.roseta(e * (w + .14), vz + ha - w - .14, .06, CA, Y0 - .115, 6, .03)
            x = e * 1.07; h.placa([(x - .15, z0 + .14), (x + .15, z0 + .14), (x + .15, 8.36), (x - .15, 8.36)], .05, CA, Y0)
            for z, l in ((z0 + .95, .52), (z0 + 2.05, .46)): h.tablero(x - .10, z - l / 2, x + .10, z + l / 2, CA, Y0 - .052, .035, .03); h.punta(x, z, .13, .13, CA, Y0 - .02, .05)
        h.cornisa(rect(-1.30, Y0, 1.30, Y1), 8.02, .72, .30, CA, True, .065); h.tapa(rect(-1.30, Y0, 1.30, Y1), 8.75, CA)
        for x in (-.78, 0, .78): h.roseta(x, 8.33, .085, CA, Y0 - .02, 7, .04)
        # frontón de curvas
        g = [(1.24, 0), (1.24, .10), (.98, .10)] + [(.98 - .78 * k, .10 + 1.02 * k ** 2.1) for k in np.linspace(.12, 1, 9)]; g = [(-x, 8.75 + z) for x, z in g] + [(x, 8.75 + z) for x, z in g[::-1]]; h.losa([(-1.24, 8.75), (1.24, 8.75), *g[::-1][1:-1]], Y0 + .05, Y1 - .05, CA); h.albardilla(g[2:-2], Y0 + .05, Y1 - .05, CA, .11, .08)
        h.hoja(0, 9.62, .62, .26, -90, CA, Y0 + .04, .08); [h.rizo(e * .30, 9.02, .44, 62 * e, CA, 1.2, 1, .07, .055, Y0 + .04) for e in (-1, 1)]; h.roseta(0, 8.95, .10, CA, Y0 + .03, 7, .05)
        h.caja(-.24, .16, 9.87, .24, .64, 10.02, CA, base=CA); h.torno([(.14, 0), (.14, .06), (.09, .12), (.12, .18), (.18, .28), (.13, .42), (.06, .50), (.09, .54), (.05, .60), (0, 1.0)], CA, 0, .4, 10.02, n=10, filo=50)
        for e in (-1, 1): h.caja(e * 1.12 - .15, .25, 8.84, e * 1.12 + .15, .55, 9.0, CA); h.torno([(.08, 0), (.08, .05), (.16, .16), (.17, .24), (.12, .35), (0, .40)], CA, e * 1.12, .4, 9.0, n=10, filo=60)
        # aletones y pirámides sobre las columnas
        for e in (-1, 1):
            t = np.linspace(0, pi / 2, 8); arc = [(1.30 + .78 * (1 - cos(k)) + .0, 7.55 - 1.22 * sin(k)) for k in t]; pts = [(e * x, z) for x, z in arc][::e]; h.pretil(pts, 5.50, .18, .60, TE, CA, grueso=.10, vuelo=.07); h.rizo(e * 1.62, 6.12, .62, 90 - e * 34, CA, 1.25, -e, .10, .07, .18); x = e * 2.25; h.caja(x - .30, -.74, 5.50, x + .30, .60, 6.12, CA); h.barrido(rect(x - .30, -.74, x + .30, .60), [(0, 0), (.07, .03), (.09, .1), (0, .13)], CA, z=6.12); h.tapa(rect(x - .30, -.74, x + .30, .60), 6.25, CA); h.tablero(x - .20, 5.60, x + .20, 6.02, CA, -.742, .035, .04); h.roseta(x, 5.81, .11, CA, -.71, 7, .05); h.remate(x, -.42, 6.25, .46, 1.35, CA)

def tapete(xs, z, r=.55):
    """Orilla de curvas y contracurvas: de izquierda a derecha, (x, altura) de cada tramo plano; entre dos alturas distintas va un cuarto de círculo hundido."""
    p = []
    for (x0, x1, a), sig in zip(xs, xs[1:] + [None]):
        p += [(x0, z + a), (x1, z + a)]
        if sig and abs(sig[2] - a) > .05:
            b, d = sig[0], sig[2]; k = np.linspace(0, pi / 2, 7)[1:-1]; p += [(b - (b - x1) * cos(q), z + a - (a - d) * sin(q)) for q in k] if d < a else [(x1 + (b - x1) * sin(q), z + a + (d - a) * (1 - cos(q))) for q in k]
    return p
def zocalo(h, camino, cerrado=False):
    h.barrido(camino, [(.06, 0), (.06, P - .20)], 'piedra_n', cerrado, tapas=False); h.barrido(camino, [(.06, P - .20), (.12, P - .17), (.12, P - .08), (.05, P - .03), (0, P)], CA, cerrado, tapas=False)
def faja(h, camino, z, cerrado=False): h.barrido(camino, [(0, -.24), (.05, -.22), (.05, -.10), (.10, -.06), (.15, -.04), (.15, .03), (0, .06)], CA, cerrado, z, tapas=False)
def portal(h):
    """Dos arcos sobre una columna de parra, con su barandal, su lambrín de azulejo y su terraza encima."""
    A, B, L = -7.60, -2.95, 4.65; zs = P + 2.30; r = .91; cs = (.32 + r, L - .32 - r); T = Z1 + .02
    zocalo(h, [(A, 0), (B, 0)])
    with h.cara((A, 0), (B, 0)):
        c = [(0, P), (.32, P), (.32, zs)] + arco(cs[0], zs, r, pi, 0, 14)[1:] + arco(cs[1], zs, r, pi, 0, 14)[:-1] + [(L - .32, zs), (L - .32, P), (L, P), (L, Z1), (0, Z1)]; h.losa(c, 0, .36, TE, canto=CA)
        for u in cs:
            h.moldura([(x, 0, z) for x, z in arco(u, zs, r, 0, pi, 14)], (0, -1, 0), [(0, -.02), (0, .05), (.05, .07), (.05, .03), (.17, .03), (.17, .08), (.22, .08), (.22, 0)], CA); h.clave(u, zs + r - .03, .26, .38, CA, .14)
            for i in range(7):
                a = pi * (i + .5) / 7
                if i != 3: h.roseta(u + (r + .11) * cos(a), zs + (r + .11) * sin(a), .055, CA, -.03, 6, .03)
        for a, b in ((0, .32), (L - .32, L)): h.corte(a, b, zs - .16, [(0, 0), (.04, .03), (.04, .10), (.07, .12), (.07, .16)], CA, v0=.03); h.placa(rect(a, P, b, zs - .16), .03, CA); [h.punta((a + b) / 2, P + .45 + k * .46, .17, .30, CA, -.03, .05) for k in range(4)]
        h.enredada(L / 2, .18, P, zs, .145, CA, 10, 2.6, 16); h.concha(L / 2, zs + .62, .20, CA, 0, 6, .07); [h.hoja(L / 2, zs + .60, .30, .12, g, CA, 0, .05) for g in (-62, -118)]
        for a, b in ((.32, L / 2 - .15), (L / 2 + .15, L - .32)): h.barandal([(a, .12), (b, .12)], P, .92, 'h_corazon', FE, poste=False)
        # adentro
        Y = 2.70; h.plano([(0, .36, P), (L, .36, P), (L, Y, P), (0, Y, P)], 'ladrillo_piso'); h.plano([(0, 0, P), (L, 0, P), (L, .36, P), (0, .36, P)], CA)
        h.muro_((0, Y), (L, Y), P, T - .3, 'encalado', [dict(tipo='rect', u=1.35, z=P, w=1.5, h=2.55, prof=.25, an=.16, madera=dict(zoclo=.7, cols=2, filas=4, marco=.06)), dict(tipo='rect', u=3.45, z=P + .95, w=1.2, h=1.6, prof=.25, an=.16, madera=dict(cols=2, filas=3))]); h.plano([(0, .36, P), (0, .36, T - .3), (0, Y, T - .3), (0, Y, P)][::-1], 'encalado'); h.plano([(L, .36, P), (L, .36, T - .3), (L, Y, T - .3), (L, Y, P)], 'encalado')
        for a, b in ((.02, .42), (2.28, L - .02)): h.placa(rect(a, P, b, P + .92), .03, 'talavera', Y)
        h.plano([(0, .36, T - .3), (L, .36, T - .3), (L, Y, T - .3), (0, Y, T - .3)][::-1], 'madera_o'); h.repite(lambda: h.caja(-.05, .36, -.16, .05, Y, 0, 'madera', tapa=False, base='madera'), [(x, 0, T - .3) for x in np.linspace(.25, L - .25, 9)])
        h.farolillo(cs[0], 1.4, P + 2.3, .42); h.tubo([(cs[0], 1.4, P + 2.72), (cs[0], 1.4, T - .3)], .008, 'fierro_n', 3, False); h.farolillo(cs[1], 1.4, P + 2.3, .42); h.tubo([(cs[1], 1.4, P + 2.72), (cs[1], 1.4, T - .3)], .008, 'fierro_n', 3, False)
        for x, y in ((3.0, 2.2), (4.1, 2.0)): h.torno([(.24, 0), (.27, .38), (.27, .42)], 'madera_c', x, y, P, n=9); h.torno([(.27, .42), (0, .45)], 'geranio', x, y, P, n=9); h.torno([(.28, .42), (.33, .86), (.30, .86), (.27, .44)], 'barro', x, y, P, n=9, a=(-20, 200))
        h.maceta(.25, .7, P, .19, .34, flor=None); h.maceta(4.35, .75, P, .19, .34)
        faja_ = [(0, 0), (L, 0)]; faja(h, faja_, Z1)
        t = tapete([(0, .42, 1.25), (1.02, 1.80, .72), (1.80, 2.85, 1.02), (2.85, 3.55, .72), (4.15, L, 1.45)], Z1); h.pretil(t, Z1, .02, .34, TE); [h.punta(L / 2, Z1 + .55, .55, .42, CA, .02, .07)]
        h.tapa(rect(0, .34, L, 4.3), Z1 + .04, 'ladrillo_piso'); h.jarron(L / 2, .18, Z1 + 1.12, .62, 'barro'); h.mata(L / 2, .18, Z1 + 1.82, .30, .26, 12, 'mata', np.random.default_rng(4)); h.mata(L / 2, .18, Z1 + 1.9, .34, .30, 10, 'bugambilia', np.random.default_rng(5), .6)
def cajon(h, u, z, w, alto, sale, y=0.):
    """Balcón de cajón, de madera: tableros abajo, celosía entre postes torneados y su tejadito."""
    M = 'madera_c'; f = y - sale; a, b = u - w / 2, u + w / 2; m = [(a, y), (a, f), (b, f), (b, y)]
    for x in np.linspace(a + .22, b - .22, 4): h.mensula(x, z - .62, .16, .56, sale * .86, CA, y, hoja=False)
    h.tapa(m, z - .06, M, abajo=True); h.barrido(m, [(0, -.06), (.05, -.03), (.05, .05), (0, .08)], M, False, z, tapas=False); h.barrido(m, [(-.02, .08), (-.02, .92)], M, False, z, tapas=False); h.barrido(m, [(-.02, .92), (.05, .95), (.05, 1.02), (0, 1.05)], M, False, z, tapas=False); h.barrido(m, [(0, alto - .22), (0, alto - .10), (.06, alto - .05), (.06, alto + .02), (0, alto + .02)], M, False, z, tapas=False)
    n = 5
    with h.cara((a, f), (b, f), z):
        for i in range(n): x0, x1 = w * i / n, w * (i + 1) / n; h.tablero(x0 + .07, .15, x1 - .07, .86, M, .02, .03, .05); h.roseta((x0 + x1) / 2, .50, .13, M, -.01, 4, .045); h.reja(x0 + .04, x1 - .04, 1.05, alto - .22, .05, 'celosia', 2, doble=0)
        for x in np.linspace(.03, w - .03, n + 1): h.torno([(.045, 1.05), (.05, 1.18), (.028, 1.26), (.045, 1.6), (.028, 1.95), (.05, 2.02), (.045, alto - .2)], M, x, .03, 0, n=6)
        for i in range(n): u0 = w * (i + .5) / n; h.losa([(u0 - w / n / 2 + .05, alto - .22), *arco(u0, alto - .42, w / n / 2 - .07, pi, 0, 6)[0:0], (u0 - w / n / 2 + .05, alto - .42), *[(u0 + (w / n / 2 - .05) * -cos(q), alto - .42 + .16 * sin(q)) for q in np.linspace(.2, pi - .2, 6)], (u0 + w / n / 2 - .05, alto - .42), (u0 + w / n / 2 - .05, alto - .22)][::-1], .01, .04, M, atras=False)
    for p, q in (((a, y), (a, f)), ((b, f), (b, y))):
        with h.cara(p, q, z): h.tablero(.07, .15, sale - .07, .86, M, .02, .03, .05); h.reja(.04, sale - .04, 1.05, alto - .22, .05, 'celosia', 2, doble=0)
    h.plano([(a, y - .02, z + 1.0), (b, y - .02, z + 1.0), (b, y - .02, z + alto), (a, y - .02, z + alto)], 'sombra')
    o = .24; t0, t1 = z + alto + .02, z + alto + .52; q = [(a - o, y), (a - o, f - o), (b + o, f - o), (b + o, y)]; i, j = (a + .28, y, t1), (b - .28, y, t1); h.tejado((*q[1], t0), (*q[2], t0), j, i, 'teja', .2, .06); h.tejado((*q[0], t0), (*q[1], t0), i, i, 'teja', .2, .06); h.tejado((*q[2], t0), (*q[3], t0), j, j, 'teja', .2, .06); h.caballete((*q[1], t0 + .03), (i[0], i[1], i[2] + .04), 'teja', .08); h.caballete((*q[2], t0 + .03), (j[0], j[1], j[2] + .04), 'teja', .08); h.tapa(q, t0 - .015, M, abajo=True)
def jaula(h, u, z, w, alto, sale, y=0., piedra=True):
    """Reja volada de ventana, con repisa de cantera y copete."""
    a, b = u - w / 2, u + w / 2; h.reja(a, b, z, z + alto, y - sale, 'h_lanza', max(2, round(w / .48)), doble=.02)
    for x, r in ((a, 1), (b, -1)): c = [(x, y - .01, z), (x, y - sale, z), (x, y - sale, z + alto), (x, y - .01, z + alto)]; h.lamina(c if r > 0 else c[::-1], 'h_lanza', [(0, 0), (.5, 0), (.5, 1), (0, 1)] if r > 0 else [(0, 1), (.5, 1), (.5, 0), (0, 0)], '#a9bdc2')
    for x in (a, b): h.caja(x - .016, y - sale - .016, z, x + .016, y - sale + .016, z + alto + .06, FE); h.bola(x, y - sale, z + alto + .05, .035, FE, 6, 4)
    for q in (z + .01, z + alto - .02): h.barrido([(a, y), (a, y - sale), (b, y - sale), (b, y)], [(-.015, 0), (.015, 0), (.015, .035), (-.015, .035), (-.015, 0)], FE, False, q)
    h.rizo(u - .20, z + alto + .13, .40, 6, FE, 1.1, 1, .025, .015, y - sale); h.rizo(u + .20, z + alto + .13, .40, -6, FE, 1.1, 1, .025, .015, y - sale); h.bola(u, y - sale, z + alto + .15, .04, FE, 6, 4)
    if piedra: h.corte(a - .12, b + .12, z - .20, [(-.14, -.16), (-.05, -.10), (-.05, -.02), (.04, .02), (.04, .12), (.08, .14), (.08, .20)], CA, v0=sale); [h.mensula(x, z - .62, .16, .34, sale * .8, CA, y, False) for x in (a + .05, b - .05)]
def ala(h):
    """El ala derecha, de dos pisos, con su balcón de cajón y su pretil de curvas."""
    A, B, L = 2.95, 12., 9.05; zocalo(h, [(A, 0), (B, 0), (B, 15)])
    with h.cara((A, 0), (B, 0)):
        vs = [dict(tipo='rebajado', u=u, z=P + .62, w=1.30, h=2.55, f=.22, prof=.30, an=.20, repisa=False, clave=True, guarda=True, sube=.34, madera=dict(cols=2, filas=4)) for u in (1.95, 7.10)] + [dict(tipo='arco', u=u, z=Z1 + .62, w=1.05, h=2.05, prof=.28, an=.17, clave=True, madera=dict(cols=2, filas=3)) for u in (1.95, 7.10)]
        h.muro_((0, 0), (L, 0), P, Z2, TE, vs)
        for u in (1.95, 7.10): jaula(h, u, P + .62, 1.44, 2.05, .30); h.barandal([(u - .72, 0), (u - .72, -.42), (u + .72, -.42), (u + .72, 0)], Z1 + .56, .55, 'h_corazon', FE); h.corte(u - .78, u + .78, Z1 + .38, [(-.10, -.10), (-.02, -.02), (-.02, .04), (.04, .06), (.04, .16)], CA, v0=.44); [h.maceta(u + q, -.22, Z1 + .56, .11, .18, semilla=int(q * 9 + 9)) for q in (-.45, 0, .45)]
        u = 4.525; cajon(h, u, Z1 + .30, 2.75, 2.55, .86)
        # tablero de azulejo con su marco y su banca
        h.placa(rect(u - .62, P + .90, u + .62, P + 2.76), .02, 'florero_'); c = [(u + .62, P + .90), (u + .62, P + 2.76), (u - .62, P + 2.76), (u - .62, P + .90)]; h.moldura([(x, 0, z) for x, z in c], (0, -1, 0), [(0, 0), (0, .07), (.05, .09), (.05, .05), (.14, .05), (.14, .10), (.19, .10), (.19, 0)], CA, cerrada=True); h.guarda(u - .86, u + .86, P + 2.95, CA, .20, .26); h.concha(u, P + 3.22, .24, CA, -.05, 7, .08); h.repisa(u - .86, u + .86, P + .72, CA, .20, .16)
        for e in (-1, 1): h.farolillo(u + e * 1.12, -.30, P + 1.75, .42, brazo=.30)
        faja(h, [(0, 0), (L, 0)], Z1); h.cadena(L - .62, L, P, Z2, CA, .05); h.cadena(0, .5, Z1 + .1, Z2, CA, .05, lado=-1); h.cornisa([(0, 0), (L, 0)], Z2, .55, .34, CA, False, .085)
        t = tapete([(0, .55, 1.15), (1.15, 2.35, .62), (2.95, 3.40, 1.12), (3.85, 5.20, 1.62), (5.65, 6.10, 1.12), (6.70, 7.90, .62), (8.50, L, 1.15)], Z2 + .55); h.pretil(t, Z2 + .55, .02, .36, TE)
        o = [(u + r * cos(a), Z2 + 1.28 + r * sin(a)) for r, a in [((.30 if k % 2 == 0 else .20), pi / 2 + pi * k / 8) for k in range(16)]]; h.placa(o, .03, 'talavera', .02); o = [(u + .36 * cos(q), Z2 + 1.28 + .36 * sin(q)) for q in np.linspace(0, 2 * pi, 17)[:-1]]; h.moldura([(x, .02, z) for x, z in o], (0, -1, 0), [(0, 0), (0, .07), (.05, .09), (.11, .07), (.11, 0)], CA, cerrada=True)
        for x in (.28, L - .28): h.remate(x, .19, Z2 + 1.70, .40, 1.05, CA)
        h.jarron(u, .19, Z2 + 2.18, .75, CA, 10)
def torre(h):
    """La torre-mirador, con su ventana de dos arcos, su mirador abierto y su cúpula de azulejo."""
    X0, X1, Y0, Y1 = -12., -7.6, -.6, 3.8; R = rect(X0, Y0, X1, Y1); L = 4.4; zocalo(h, [(X1, 0), (X1, Y0)][::-1] and [(X0, Y1), (X0, Y0), (X1, Y0), (X1, 0)])
    for k in range(4):
        a, b = R[k], R[(k + 1) % 4]; frente = k == 0; vs = []
        if k in (0, 3): vs.append(dict(tipo='rebajado', u=L / 2, z=P + .62, w=1.45, h=2.55, f=.24, prof=.30, an=.20, repisa=False, clave=True, guarda=True, sube=.34, madera=dict(cols=2, filas=4)))
        if k in (0, 3): vs += [dict(tipo='arco', u=L / 2 + e * .54, z=Z1 + .30, w=.86, h=2.25, prof=.34, marco_=None, madera=dict(cols=2, filas=4, hojas=1, zoclo=.5)) for e in (-1, 1)]
        elif k == 1: vs.append(dict(tipo='arco', u=L - 1.5, z=Z1 + .9, w=.9, h=1.7, prof=.3, an=.16, madera=dict(cols=2, filas=3)))
        h.muro_(a, b, P if k in (0, 3) else 0, Z2, TE, vs)
        with h.cara(a, b):
            if k in (0, 3):
                jaula(h, L / 2, P + .62, 1.62, 2.05, .34)
                for e in (-1, 1): u = L / 2 + e * .54; h.moldura([(x, 0, z) for x, z in arco(u, Z1 + 2.12, .43, 0, pi, 12)], (0, -1, 0), [(0, -.02), (0, .05), (.05, .07), (.05, .03), (.11, .03), (.11, .07)], CA); h.placa(rect(L / 2 + e * 1.02 - .06, Z1 + .3, L / 2 + e * 1.02 + .06, Z1 + 2.12), .05, CA)
                h.salomonica(L / 2, -.02, Z1 + .3, Z1 + 2.12, .075, CA, .3, 8, 1.); h.roseta(L / 2, Z1 + 2.62, .17, CA, 0, 8, .07); m = [(L / 2 - 1.22, Z1 + .3), (L / 2 + 1.22, Z1 + .3), (L / 2 + 1.22, Z1 + 3.0), (L / 2 - 1.22, Z1 + 3.0)]; h.moldura([(x, 0, z) for x, z in m[1:] + m[:1]], (0, -1, 0), [(0, 0), (0, .06), (.06, .08), (.12, .05), (.12, 0)], CA)
                b_ = [(L / 2 - 1.35, 0), (L / 2 - 1.35, -.62), (L / 2 + 1.35, -.62), (L / 2 + 1.35, 0)]; h.barrido(b_, [(-.10, -.14), (-.02, -.10), (-.02, -.05), (.04, -.03), (.04, .04), (0, .06)], CA, False, Z1 + .24, tapas=False); h.tapa(b_, Z1 + .30, CA); h.tapa([(x, y * .84) for x, y in b_], Z1 + .10, CA, abajo=True); [h.mensula(L / 2 + q, Z1 - .52, .18, .62, .52, CA, 0, hoja=False) for q in (-1.05, -.35, .35, 1.05)]
                h.barandal([(L / 2 - 1.30, 0), (L / 2 - 1.30, -.57), (L / 2 + 1.30, -.57), (L / 2 + 1.30, 0)], Z1 + .30, .92, 'h_corazon', FE)
            z0 = P if k in (0, 3) else 5.6; h.cadena(0, .58, z0, Z2, CA, .05, lado=-1); h.cadena(L - .58, L, z0, Z2, CA, .05)
    faja(h, [(X0, Y1), (X0, Y0), (X1, Y0), (X1, 0)], Z1); h.cornisa(R, Z2, .50, .32, CA, True, .085); zm = Z2 + .52; h.tapa(R, zm, 'ladrillo_piso')
    # mirador
    H = 2.55; r = .70
    with h.en((X0 + X1) / 2, (Y0 + Y1) / 2, zm):
        s = 2.0; q = rect(-s, -s, s, s)
        for k in range(4):
            with h.cara(q[k], q[(k + 1) % 4]):
                W = 2 * s; zs = H - .28 - r; u = (.50 + r, W - .50 - r); c = [(0, 0), (.50, 0), (.50, zs)] + arco(u[0], zs, r, pi, 0, 12)[1:-1] + [(.50 + 2 * r, zs), (W - .50 - 2 * r, zs)] + arco(u[1], zs, r, pi, 0, 12)[1:-1] + [(W - .50, zs), (W - .50, 0), (W, 0), (W, H), (0, H)]; h.losa(c, 0, .28, TE, canto=CA)
                for x in u: h.moldura([(a, 0, b) for a, b in arco(x, zs, r, 0, pi, 12)], (0, -1, 0), [(0, -.02), (0, .05), (.05, .07), (.05, .03), (.12, .03), (.12, .07)], CA)
                h.salomonica(W / 2, .14, .0, zs, .085, CA, .32, 8, 1.); h.corte(0, .50, zs - .14, [(0, 0), (.05, .03), (.05, .14)], CA); h.corte(W - .50, W, zs - .14, [(0, 0), (.05, .03), (.05, .14)], CA); h.punta(W / 2, H - .24, .20, .20, 'talavera', 0, .05)
                for a, b in ((.50, W / 2 - .09), (W / 2 + .09, W - .50)): h.barandal([(a, .12), (b, .12)], 0, .78, 'h_corazon', FE, poste=False)
        h.tapa(q, H - .02, 'encalado', abajo=True); h.farolillo(0, 0, H - .85, .55); h.cornisa(q, H, .42, .30, CA, True, .08); h.tapa(q, H + .43, CA)
        for x, y in q: h.remate(x * .90, y * .90, H + .42, .38, .95, CA)
        # tambor y cúpula
        z = H + .42; O = kit_regular = regular(0, 0, 1.52, 8); h.prisma(O, z, z + .52, TE); h.imposta(O, z + .42, .16, .14, CA)
        for k in range(8): a = 2 * pi * k / 8; b, d = O[k - 1], O[k]; [h.roseta(hypot(d[0] - b[0], d[1] - b[1]) / 2, z + .22, .13, CA, 0, 6, .05) for _ in (0,)] if False else None
        pf = [(1.50, 0), (1.50, .30), (1.40, .62), (1.20, .98), (.90, 1.30), (.55, 1.55), (.28, 1.72), (.24, 1.80)]; h.torno(pf, 'zigzag', 0, 0, z + .58, n=16, filo=60)
        for k in range(8): a = 2 * pi * (k + .5) / 8; h.tubo([(p * 1.015 * cos(a), p * 1.015 * sin(a), z + .58 + b) for p, b in pf], .055, CA, 5, False)
        h.torno([(.34, 0), (.34, .08), (.26, .12), (.26, .62), (.36, .68), (.36, .76), (.30, .80), (.24, 1.0), (.10, 1.22), (.05, 1.3)], CA, 0, 0, z + 2.36, n=8, suave=False); [h.punta(0, 0, .1, .1, CA) for _ in ()]
        h.bola(0, 0, z + 3.62, .10, 'oro', 8, 6); h.tubo([(0, 0, z + 3.7), (0, 0, z + 4.75)], [.02, .008], 'fierro_n', 5); h.caja(-.32, -.008, z + 4.2, .32, .008, z + 4.225, 'fierro_n', base='fierro_n'); h.losa([(-.30, z + 4.32), (.02, z + 4.36), (.26, z + 4.30), (.14, z + 4.44), (.26, z + 4.58), (.02, z + 4.52), (-.16, z + 4.55)], -.006, .006, 'oro')
def cuerpo(h):
    """Lo que falta: costados, fondo, la crujía de atrás, tejados y el patio con su fuente."""
    # ala derecha: costado, fondo y lado del patio
    vs = [dict(tipo='rebajado', u=u, z=P + .75, w=1.1, h=2.3, f=.2, prof=.28, an=.17, guarda=True, sube=.05, madera=dict(cols=2, filas=4)) for u in (2.6, 6.2, 9.8, 13.0)] + [dict(tipo='arco', u=u, z=Z1 + .75, w=1.0, h=1.9, prof=.28, an=.15, madera=dict(cols=2, filas=3)) for u in (2.6, 6.2, 9.8, 13.0)]
    h.muro_((12, 0), (12, 15), P, Z2, TE, vs); faja(h, [(12, 0), (12, 15)], Z1); h.cornisa([(12, 0), (12, 15)], Z2, .55, .34, CA, False)
    with h.cara((12, 0), (12, 15)): h.cadena(0, .62, P, Z2, CA, .05, lado=-1); h.pretil([(0, Z2 + 1.70), (.5, Z2 + 1.70), (.75, Z2 + 1.25), (1.1, Z2 + 1.05), (14.6, Z2 + 1.05), (15, Z2 + 1.05)], Z2 + .55, .02, .30, TE)
    for u in (4.4, 8.0, 11.4): h.tubo([(12.07, u, Z2 + .1), (12.07, u, .2)], .05, 'barro', 6, False)
    z2 = Z2 + .30; h.muro_((12, 15), (-12, 15), 0, z2, 'encalado', [dict(tipo='rect', u=u, z=z, w=1.1, h=1.7, prof=.25, an=.14, madera=dict(cols=2, filas=3)) for u in (3, 7.5, 12, 16.5, 21) for z in (P + 1., Z1 + .8)])
    h.muro_((2.95, 10.5), (2.95, 2.2), 0, z2, 'encalado', [dict(tipo='arco', u=u, z=P if z < 2 else Z1 + .2, w=1.1, h=2.4, prof=.3, an=.14, madera=dict(cols=2, filas=3, zoclo=.6)) for u in (1.6, 4.1, 6.7) for z in (P, Z1)]); h.muro((2.95, 2.2), (2.95, 0), Z1, z2, 'encalado')
    # crujía del fondo y la de la izquierda
    h.muro_((-3., 10.5), (2.95, 10.5), 0, z2, 'encalado', [dict(tipo='arco', u=u, z=P if z < 2 else Z1 + .2, w=1.2, h=2.5, prof=.3, an=.14, madera=dict(cols=2, filas=3, zoclo=.6)) for u in (1.1, 2.98, 4.85) for z in (P, Z1)])
    h.muro_((-3., 4.3), (-3., 10.5), 0, z2, 'encalado', [dict(tipo='arco', u=u, z=P if z < 2 else Z1 + .2, w=1.1, h=2.4, prof=.3, an=.14, madera=dict(cols=2, filas=3, zoclo=.6)) for u in (1.5, 4.5) for z in (P, Z1)]); h.muro((-3., 2.7), (-3., 4.3), 0, Z1 + .06, 'encalado')
    h.muro_((-7.6, 4.3), (-3., 4.3), Z1, z2, TE, [dict(tipo='arco', u=u, z=Z1 + .05, w=1.05, h=2.45, prof=.3, an=.17, clave=True, madera=dict(cols=2, filas=4, zoclo=.5)) for u in (1.15, 3.45)]); h.muro_((-12, 15), (-12, 3.8), 0, z2, TE, [dict(tipo='rebajado', u=u, z=P + .75, w=1.1, h=2.3, f=.2, prof=.28, an=.17, guarda=True, sube=.05, madera=dict(cols=2, filas=4)) for u in (2.4, 5.6, 8.8)] + [dict(tipo='arco', u=u, z=Z1 + .75, w=1.0, h=1.9, prof=.28, an=.15, madera=dict(cols=2, filas=3)) for u in (2.4, 5.6, 8.8)]); faja(h, [(-12, 15), (-12, 3.8)], Z1); h.muro((-7.6, 3.8), (-7.6, 4.3), Z1, Z2, TE)
    # tejados: agua hacia la terraza, hacia el patio y hacia afuera
    e, c = Z2 + .32, Z2 + 2.05; v = .42
    h.tejado((-7.6, 4.3 - v, e), (-3 + v, 4.3 - v, e), (-5.4, 7.4, c), (-7.6, 7.4, c)); h.tejado((-3 + v, 4.3 - v, e), (-3 + v, 10.5 - v, e), (-5.4, 12.75, c), (-5.4, 7.4, c)); h.tejado((-3 + v, 10.5 - v, e), (2.95 - v, 10.5 - v, e), (5.2, 12.75, c), (-5.4, 12.75, c)); h.tejado((2.95 - v, 10.5 - v, e), (2.95 - v, .5, e), (6.6, .5, c + .5), (6.6, 12.75, c + .5) if False else (5.2, 12.75, c)) if False else None
    h.tejado((2.95 - v, 10.5 - v, e), (2.95 - v, .45, e), (7.3, .45, c), (7.3, 12.75, c)); h.tejado((11.72, .45, e + .1), (11.72, 14.7, e + .1), (7.3, 12.75, c), (7.3, .45, c)); h.tejado((12, 15 + v, e), (-12 - .1, 15 + v, e), (-7.6, 12.75, c), (7.3, 12.75, c)); h.tejado((-12 - v, 15 + v, e), (-12 - v, 3.8, e), (-7.6, 3.8, c), (-7.6, 12.75, c)); h.tapa(rect(-7.6, 7.4, -5.4, 12.75), c - .01, 'ladrillo_piso')
    for a, b in (((-7.6, 7.4), (-5.4, 7.4)), ((-5.4, 7.4), (-5.4, 12.75)), ((-7.6, 12.75), (7.3, 12.75)), ((7.3, 12.75), (7.3, .45)), ((-7.6, 3.8), (-7.6, 12.75))): h.caballete((*a, c + .05), (*b, c + .05))
    h.barrido([(-7.6, 4.3), (-3, 4.3), (-3, 10.5), (2.95, 10.5), (2.95, .45)], [(0, -.12), (v - .02, -.02), (v, 0)], 'madera_o', False, e, tapas=False); h.barrido([(12, 15), (-12, 15), (-12, 3.8)], [(0, -.12), (v - .02, -.02), (v, 0)], 'madera_o', False, e, tapas=False); h.repite(lambda: h.caja(-.05, -v + .03, -.16, .05, .02, -.05, 'madera', tapa=False, base='madera'), [(x, 4.3, e) for x in np.linspace(-7.4, -3.2, 12)])
    # azotea del zaguán y patio
    h.tapa(rect(-2.95, -.95 + .5, 2.95, 2.2), Z1 + .05, 'ladrillo_piso'); h.muro((-3., 2.2), (2.95, 2.2)[::1], 0, Z1 + .06, 'encalado') if False else h.muro((2.95, 2.2), (-3., 2.2), 0, Z1 + .06, 'encalado'); h.balaustrada([(-2.8, 2.05), (2.8, 2.05)], Z1 + .05, CA, .85, .24, 2.8, .24, r=.07); h.tapa(rect(-3., 2.2, 2.95, 10.5), .16, 'piso_barro'); h.fuente(0, 6.3, 1.0, .16, .5, CA, 20, 1, ((.55, 1.15),)); [h.maceta(x, y, .16, .26, .42, semilla=i) for i, (x, y) in enumerate(((-2.4, 3.0), (2.4, 3.0), (-2.4, 9.8), (2.4, 9.8), (-2.5, 6.3), (2.4, 6.3)))]
def modela(h):
    portada(h); portal(h); ala(h); torre(h); cuerpo(h)
def suelo(s): s.tapa(rect(-60, -40, 60, 60), 0, 'jardin')
VISTAS = dict(zuno=dict(ojo=(.25, -9.6, 1.25), mira=(-.05, -.9, 4.15), f=48, tam=(960, 1280), giro=-1.5), portada=dict(ojo=(3.6, -7.6, 2.2), mira=(0, -.5, 4.2), f=58, tam=(960, 1100)), frente=dict(ojo=(0, -26, 2.2), mira=(0, 0, 6.2), f=62, tam=(1500, 900)), izq=dict(ojo=(-14, -15, 1.7), mira=(-5, 0, 5.6), f=66, tam=(1300, 900)), der=dict(ojo=(15, -14, 1.7), mira=(5.5, 0, 5.2), f=66, tam=(1300, 900)), aire=dict(ojo=(20, -26, 26), mira=(0, 5, 4), f=42, tam=(1300, 900)), atras=dict(ojo=(-22, 34, 20), mira=(0, 8, 4), f=42, tam=(1300, 900)))
