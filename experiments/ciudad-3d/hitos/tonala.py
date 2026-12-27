"""La Plaza Cihualpilli de Tonalá: el Palacio Municipal, el frente del mercado, el kiosco, la escultura y los arriates con su reja.
Palacio: una foto de Commons con su cámara resuelta (38 m de frente en el satélite). Mercado y kiosco: una foto y el satélite. Del techo del kiosco no hay foto: el satélite da su planta de ocho lados y su color; la forma es un dibujo. Costados y espaldas van lisos.
Marco: x a lo largo de la calle Juárez hacia el oriente, y hacia el norte, z desde la plaza."""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tan, degrees, atan
from pathlib import Path
import numpy as np
import casas_t as ct
import kit
from kit import circulo, rect, vano
CENTRO, GIRO = (11150., -4950.), -14.6
def _g(p, a): a = radians(a); return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
def _r(p): return _g(p, GIRO)
PAL, GP = (-21.0, 15.8), 91.5            # la esquina suroriente del palacio y hacia dónde corre su fachada
MER = (-4.5, 14.5, 36.5, 53.2)           # el mercado
KIO, EST = (18.4, -4.4), (-4.9, -5.4)    # el centro del kiosco y el de la escultura
UE, ZE = 1.8, 1.3                        # ancho de la losa de la escultura y a qué altura queda
def _pal(p): q = _g(p, GP); return (q[0] + PAL[0], q[1] + PAL[1], p[2])
def _v(ojo, mira, f, tam=(1200, 800), giro=0): return dict(ojo=_r(ojo), mira=_r(mira), f=f, tam=tam, giro=giro, sube=0)
def _c(c):   # las cámaras resueltas de la escultura
    (x, y, z), a, b, g, f = c; a, b = radians(a), radians(b); o = np.array((x * UE + EST[0] - UE / 2, y * UE + EST[1] - UE / 2, z * UE + ZE)); d = np.array((sin(a) * cos(b), cos(a) * cos(b), sin(b))); return _v(tuple(o), tuple(o + d * 8), 2 * degrees(atan(960 / f)), (960, 1444), g)
import cihualpilli as ci
VISTAS = {'palacio': _v(_pal((-19.1, -15.75, 1.54)), _pal((6.15, -.42, 6.72)), 40.7, (1048, 778), -1.3), 'est1': _c(ci.FOTO1), 'est2': _c(ci.FOTO2), 'kiosco': _v((9.5, -20.5, 1.6), (14.6, 4, 3.6), 62, (1200, 1000)), 'kiosco2': _v((2, -14, 1.7), (18.4, -4.4, 3), 52), 'mercado': _v((4, -9, 1.7), (12, 14, 4.2), 66), 'aire': _v((-6, -62, 38), (4, 8, 2), 52, (1300, 900)), 'portal': _v(_pal((-6, -9, 1.6)), _pal((9, 2, 3.5)), 60), 'hidalgo': _v((-13, -30, 1.6), (-15, 20, 4), 62)}
_l = lambda f, a, b, col, w, an: (_r(f(a)), _r(f(b)), col, w, an)
_i = lambda p: p
LP = [_l(_pal, (x, -7, .4), (x, 0, 6), (1., .76, .46), 1500, 95) for x in (4, 13, 24, 33)] + [_l(_pal, (x, 2., 4.3), (x, 2., 0), (1., .8, .52), 260, 150) for x in (3, 13, 23, 32)]
FAROLES = [(-12., 1.4), (-12.4, -13.8), (-7., 11.6), (9.2, -4.), (6.6, 12.), (16., 11.4), (36., 11.), (9., -20.4), (24.4, -8.6), (39.8, -6.), (-1.6, -23.4), (34., -23.2), (-14.6, 24.), (-14.6, 36.), (-14.6, 48.)]
LUCES = [_l(_i, (KIO[0], KIO[1], 5.), (KIO[0], KIO[1], 1.7), (1., .82, .55), 420, 160), _l(_i, (EST[0] - 3, EST[1] - 3.4, .4), (EST[0], EST[1], 3), (1., .86, .64), 420, 60), _l(_i, (EST[0] + 3.2, EST[1] - 3, .4), (EST[0], EST[1], 3), (1., .86, .64), 300, 60)] + [_l(_i, (x, y + .3, 3.9), (x, y + .3, 0), (1., .78, .47), 330, 158) for x, y in FAROLES]
LM = [_l(_i, (x, 9, .5), (x, 14.5, 5), (.95, .95, 1.), 700, 95) for x in (0, 12, 24, 34)] + [_l(_i, (x, 13.2, 2.4), (x, 13.4, 0), (1., .82, .55), 160, 150) for x in (-2, 6, 14, 22, 30)]

def materiales(mt):
    mt.liso('naranja_tp', '#cf6c52', '#b4553c', mancha=.3, sucio=.6, veta=.18, bump=.08, grano=.08); mt.piedra('cantera_tp', '#b5a694', '#9a8b7a', '#74675a', .42, .8, .012, .34, .5, .6, .2, .2, mota='#80776c', cuanta=.2); mt.liso('piedra_tp', '#b6a796', '#998a79', mancha=.4, sucio=.6, veta=.5, bump=.15); mt.piedra('ladrillo_tp', '#b0573d', '#9c4a34', '#a99c8c', .07, .24, .012, .2, .1, .4, .1, .2)
    mt.liso('blanco_tp', '#eceae3', '#dedbd2', mancha=.14, sucio=.4, veta=.2, bump=.05); mt.liso('verde_tp', '#2c5527', '#234620', bump=0, sucio=.25); mt.liso('nudo_tp', '#e6e4dc', bump=0, sucio=.1); mt.liso('madera_tp', '#b9743a', '#9c5d2c', veta=.4, bump=.1); mt.liso('fierro_tp', '#26221f', '#332d28', bump=0, sucio=.2); mt.vidrio('vidrio_tp', '#2a2c2e', '#ffc27a', .7, .05, '#9a5f2c', .42)
    mt.liso('rojo_tp', '#c3553f', '#b04a36', mancha=.3, sucio=.45, veta=.3, bump=.05); mt.vidrio('reja_tp', '#59636a', '#ffd9a0', .4, .045, '#b4583a', .8); mt.liso('toldo_tp', '#5b9a4e', '#4e8a43', veta=.2, bump=.05); mt.liso('adentro_tp', '#2b2622', '#1f1b18', luz='#ffcf8a', brillo=.5); mt.liso('lona_tp', '#f1f1ee', '#e4e4e0', sucio=.2, veta=0); mt.vidrio('domo_tp', '#8fa09f', '#ffe2b0', .3, .12, '#e8e8e2', 1.1)
    mt.piedra('adoque_tp', '#9d8a74', '#87755f', '#6f604e', .32, .62, .016, .35, .3, .5, .25, .5, mota='#a89a86', cuanta=.2); mt.piedra('braza_tp', '#a08f86', '#857a78', '#c0b5a5', .3, .36, .03, .3, .1, .45, .2, .3, tipo=2); mt.liso('bronce_tp', '#cbc9c2', '#a39a89', mancha=.4, sucio=.7, veta=.4, bump=.12, costra=.08); mt.piedra('greca_tp', '#a7a197', '#8f887c', '#625c53', .5, .5, .001, .3, .2, .5, .2, .1); mt.liso('placa_tp', '#b5553a', '#a44a32', bump=.05); mt.liso('fleco_tp', '#e9e6db', sucio=.2)
    mt.liso('seto_tp', '#3a672f', '#5c8c40', mancha=.75, bump=.15); mt.hojas('croto_tp', '#7f3a22', '#b98a2c', '#5d7a30'); mt.hojas('buga_tp', '#4f7a34', '#7fa046', '#9db455'); mt.liso('teja_tp', '#b4694d', '#a2583f', mancha=.4, sucio=.45); mt.liso('claro_tp', '#d9cdb8', '#c9bba2', mancha=.3, sucio=.4, veta=.3); mt.liso('tabla_tp', '#6e4a30', '#5b3c27', veta=.3); mt.liso('farol_tp', '#f3ead2', luz='#ffd592', brillo=5.); mt.liso('amarillo_tp', '#e9c477', '#ddb665', mancha=.2, sucio=.4, veta=.2); mt.liso('hroja_tp', '#c23b2c', '#a52f2a', grano=.2, bump=0, sucio=.3); mt.liso('hamar_tp', '#e6b63a', '#d49a2e', grano=.2, bump=0, sucio=.3); mt.liso('hverde_tp', '#4e8a3a', '#3b7031', grano=.2, bump=0, sucio=.3); mt.liso('agua1_tp', '#c4364e'); mt.liso('agua2_tp', '#e9dcc0'); mt.liso('agua3_tp', '#d9842e'); ct.materiales(mt, '_tp'); mt.losas('loseta_tp', '#b9a993', '#ab9b86', '#8f816e', .4, .4, .02)

# ---------- palacio ----------
COL = [0., 2.83, 5.8, 19.4, 22.1, 24.9, 27.8, 30.6, 33.5, 36.4]
ARC = [(.32, 2.51, 2.86), (3.15, 5.46, 2.8), (6.4, 8.72, 3.56), (16.68, 19.0, 3.56)] + [(a + .32, b - .32, 2.8) for a, b in zip(COL[3:], COL[4:])]   # de dónde a dónde y dónde arranca la curva
def _arcos(z0):   # la orilla de abajo de la fachada, con los arcos
    c = []
    for a, b, z in ARC: r = (b - a) / 2; y = -2. if (a, z) in ((6.4, 3.56), (16.68, 3.56)) else z0; c += [(a, y), (a, z)] + [(a + r - r * cos(pi * k / 14), z + r * sin(pi * k / 14)) for k in range(1, 14)] + [(b, z), (b, y)]
    return c
VF = [1.65, 4.5, 21., 23.9, 26.8, 29.7, 32.7, 35.6]
def reja(h, x0, x1, y, z0, z1, mat, paso=.13, r=.009, medio=None):
    n = max(2, round((x1 - x0) / paso)); [h.caja(x0, y - .018, z, x1, y + .018, z + .035, mat, base=mat) for z in (z0 + .05, z1 - .035)]; h.repite(lambda: h.caja(-r, -r, 0, r, r, z1 - z0 - .06, mat), [(x0 + (k + .5) * (x1 - x0) / n, y, z0 + .05) for k in range(n)])
    if medio: h.repite(lambda: h.torno([(.02, 0), (.03, .02), (.02, .04), (.03, .06), (.02, .08)], medio, n=5), [(x0 + (k + .5) * (x1 - x0) / n, y, z0 + (z1 - z0) * (.55 if k % 4 else .72)) for k in range(0, n, 2)])
def arbotante(h, x, z):   # farol de fierro en su brazo
    h.tubo([(x, 0, z - .5), (x, -.25, z - .42), (x, -.55, z - .1), (x, -.95, z)], .025, 'fierro_tp', 5); h.tubo([(x, 0, z), (x, -.95, z)], .02, 'fierro_tp', 5); h.tubo([(x, 0, z - .8), (x, -.1, z - .55), (x, 0, z - .3)], .02, 'fierro_tp', 4)
    with h.en(x, -.95, z - .62): h.torno([(.03, 0), (.12, .08), (.19, .42)], 'farol_tp', n=6, suave=False); h.torno([(.24, .42), (.2, .47), (.07, .6), (.02, .66)], 'fierro_tp', n=6, suave=False); h.torno([(.02, -.06), (.13, .06), (.13, .09)], 'fierro_tp', n=6, suave=False)
def palacio(h):
    N, C, P = 'naranja_tp', 'cantera_tp', 'piedra_tp'; L = 38.; ZT = 10.02
    ventana = lambda x, w, z0, z1: rect(x - w / 2, z0, x + w / 2, z1); hu = [ventana(x, .9, 5.42, 8.66) for x in VF] + [ventana(x, .8, 7.05, 8.6) for x in (7.85, 17.5)] + [ventana(12.6, 2.9, 5.5, 8.6)]
    ab = _arcos(2.36); cont = [(-.36, 2.36)] + [q for q in ab] + [(36.72, 2.36), (36.72, -2.), (L, -2.), (L, ZT), (-.36, ZT)]
    pu = (10.95, 13.95, 4.1); i = next(k for k, q in enumerate(cont) if q == (16.68, -2.)); cont[i:i] = [(pu[0], -2.), (pu[0], pu[2]), (pu[1], pu[2]), (pu[1], -2.)]
    h.plano([(x, 0, z) for x, z in cont], N, [[(x, 0, z) for x, z in q] for q in hu])
    for c in hu: q = c + c[:1]; h._faja([(x, 0, z) for x, z in q], [(x, .3, z) for x, z in q], P); h.plano([(x, .3, z) for x, z in c], 'vidrio_tp', org=c[0])
    for x0, x1, z in ARC:   # intradós, aro de cantera y cara de atrás
        r = (x1 - x0) / 2; b = 0. if z > 3 else 2.36; q = [(x0, b), (x0, z)] + [(x0 + r - r * cos(pi * k / 14), z + r * sin(pi * k / 14)) for k in range(1, 14)] + [(x1, z), (x1, b)]; h._faja([(x, 0, z_) for x, z_ in q[::-1]], [(x, .5, z_) for x, z_ in q[::-1]], P); h.moldura([(x, 0, z_) for x, z_ in q[::-1]], (0, -1, 0), [(0, 0), (0, .07), (.05, .07), (.07, .05), (.3, .05), (.33, .02), (.33, 0)], C)
    h.plano([(x, .5, z) for x, z in [(-.36, 2.36)] + ab + [(L, 2.36), (L, 4.72), (-.36, 4.72)] if z > -1][::-1], N) if False else [h.caja(a, .06, 2.36, b, .5, 4.7, N, base=P) for a, b in [(-.36, .3), (2.53, 3.13), (5.48, 5.9)] + [(q - .3, q + .3) for q in COL[3:-1]] + [(36.1, 38.)]]
    for x in COL:   # columnas en su dado
        with h.en(x, .28): h.barrido(rect(-.34, -.34, .34, .34), [(0, -2), (0, .72), (.03, .74), (.03, .82), (-.04, .86)], P); h.tapa(rect(-.34, -.34, .34, .34), .85, P); h.torno([(.32, .84), (.32, .92), (.27, .96), (.25, 1.), (.24, 1.6), (.215, 2.08), (.24, 2.1), (.24, 2.14), (.215, 2.16), (.28, 2.24), (.28, 2.26)], P, n=16, filo=40); h.barrido(rect(-.31, -.31, .31, .31), [(-.06, 2.22), (0, 2.26), (.03, 2.3), (.03, 2.37), (-.1, 2.375)], P)
    # portada de cantera, de la puerta al remate
    with h.en(0, -.12):
        x0, x1 = 9.55, 15.75; pa = [(x0, -2.), (pu[0], -2.), (pu[0], pu[2]), (pu[1], pu[2]), (pu[1], -2.), (x1, -2.), (x1, 10.1), (x0, 10.1)]; ni = [[(x - .32, 6.4), (x + .32, 6.4), (x + .32, 7.7)] + [(x + .32 * cos(pi * k / 8), 7.7 + .32 * sin(pi * k / 8)) for k in range(1, 8)] + [(x - .32, 7.7)] for x in (10.25, 14.95)]; ve = ventana(12.6, 2.9, 5.5, 8.6)
        h.plano([(x, 0, z) for x, z in pa], C, [[(x, 0, z) for x, z in q] for q in ni + [ve]]); [h.plano([(x, 0, -2), (x, .13, -2), (x, .13, 10.1), (x, 0, 10.1)][::s], C) for x, s in ((x1, 1), (x0, -1))]
        for q in ni: w = q + q[:1]; h._faja([(x, 0, z) for x, z in w], [(x, .3, z) for x, z in w], P); h.plano([(x, .3, z) for x, z in q], P); x = q[0][0] + .32; h.moldura([(x, 0, z) for x, z in q[1:] + q[:1]], (0, -1, 0), [(0, 0), (0, .06), (.1, .06), (.1, 0)], P); h.caja(x - .42, -.16, 6.24, x + .42, 0, 6.4, P, base=P)
        w = ve + ve[:1]; h._faja([(x, 0, z) for x, z in w], [(x, .14, z) for x, z in w], P); h.moldura([(x, 0, z) for x, z in ve[1:] + ve[:1]], (0, -1, 0), [(0, 0), (0, .08), (.16, .08), (.16, 0)], P); [h.caja(12.6 - 1.45 + 2.9 * k / 4 - .035, .28, 5.5, 12.6 - 1.45 + 2.9 * k / 4 + .035, .4, 8.6, 'madera_tp') for k in range(5)]; h.caja(11.15, .28, 7.7, 14.05, .4, 7.8, 'madera_tp', base='madera_tp'); h.cornisa([(11., 0), (14.2, 0)], 8.78, .22, .2, P, False)
        w = [(pu[1], -.5), (pu[1], pu[2]), (pu[0], pu[2]), (pu[0], -.5)]; h.moldura([(x, 0, z) for x, z in w], (0, -1, 0), [(0, 0), (0, .1), (.2, .1), (.24, .05), (.42, .05), (.42, 0)], P); h._faja([(x, 0, z) for x, z in w], [(x, .7, z) for x, z in w], P)
        for x in (10.0, 15.3): h.pilastra((x - .3, 0), (x + .3, 0), 0, 4.55, .1, C, .5, .35)
    h.caja(-.36, 4.1, 0, L, 4.4, 4.72, N); h.tapa(rect(-.36, .5, L, 4.12), 4.7, 'blanco_tp', abajo=True); h.repite(lambda: h.caja(-.07, .5, 4.52, .07, 4.12, 4.7, 'tabla_tp', base='tabla_tp'), [(x, 0, 0) for x in np.arange(.6, L, .95)]); h.tapa(rect(-.3, .0, L, 4.1), .02, 'loseta_tp')
    for x in (1.5, 4.4, 20.8, 26.3, 32.): h.losa(rect(x - .62, .02, x + .62, 2.85), 4.06, 4.1, 'madera_tp'); h.moldura([(x + .62, 4.1, 0), (x + .62, 4.1, 2.85), (x - .62, 4.1, 2.85), (x - .62, 4.1, 0)], (0, -1, 0), [(0, 0), (0, .06), (.2, .06), (.2, 0)], P); h.losa(rect(x - .05, .1, x + .05, 2.8), 4.03, 4.06, 'tabla_tp')
    h.plano([(pu[0], 4.09, 0), (pu[1], 4.09, 0), (pu[1], 4.09, 3.6), (pu[0], 4.09, 3.6)], 'adentro_tp')
    # marcos, balcones y ventanas chicas
    def balcon():
        w = [(.45, 5.42), (.45, 8.66), (-.45, 8.66), (-.45, 5.42)]; h.moldura([(x, 0, z) for x, z in w], (0, -1, 0), [(0, 0), (0, .1), (.17, .1), (.22, .06), (.27, .06), (.27, 0)], P); h.caja(-.78, -.12, 8.9, .78, 0, 9.02, P, base=P); h.barrido([(-1.05, .02), (-1.05, -.66), (1.05, -.66), (1.05, .02)], [(-.5, 4.98), (-.24, 5.02), (-.2, 5.1), (-.08, 5.14), (0, 5.24), (.04, 5.26), (.04, 5.36), (0, 5.4)], P, cerrado=False); h.tapa(rect(-1.05, -.66, 1.05, 0), 5.4, P)
        for x0, x1 in ((-.45, 0), (0, .45)): h.losa([(x0 + .02, 5.45), (x1 - .02, 5.45), (x1 - .02, 8.62), (x0 + .02, 8.62)], .2, .28, 'madera_tp', atras=False, huecos=[rect(x0 + .1, 6.3 + 1.15 * k, x1 - .1, 7.3 + 1.15 * k) for k in (0, 1)])
        reja(h, -1.02, 1.02, -.68, 5.4, 6.72, 'fierro_tp', .125)
        for s in (-1, 1):
            with h.en(s * 1.02, 0, 0, 90): reja(h, -.68, 0, 0, 5.4, 6.72, 'fierro_tp', .13)
    h.repite(balcon, [(x, 0, 0) for x in VF])
    for x in (7.85, 17.5): w = [(x + .4, 7.05), (x + .4, 8.6), (x - .4, 8.6), (x - .4, 7.05)]; h.moldura([(a, 0, z) for a, z in w], (0, -1, 0), [(0, 0), (0, .08), (.2, .08), (.2, 0)], P); h.barrido([(x - .72, 0), (x - .72, -.1), (x + .72, -.1), (x + .72, 0)], [(0, 8.82), (.03, 8.9), (.12, 9.), (.14, 9.12), (0, 9.2)], P, cerrado=False); h.barrido([(x - .66, 0), (x - .66, -.1), (x + .66, -.1), (x + .66, 0)], [(-.05, 6.78), (.05, 6.88), (.08, 6.92), (.08, 7.02), (0, 7.05)], P, cerrado=False)
    # balcón grande, abombado
    b = [(7.5, 0), (7.5, -.35), (9.2, -.4), (9.6, -.95), (10.8, -1.3), (12.65, -1.42), (14.5, -1.3), (15.7, -.95), (16.1, -.4), (17.8, -.35), (17.8, 0)]; b = [(9.3, 0), (9.32, -.5), (9.7, -.92), (10.8, -1.25), (12.6, -1.38), (14.4, -1.25), (15.5, -.92), (15.88, -.5), (15.9, 0)]
    h.barrido(b, [(-.8, 4.62), (-.62, 4.7), (-.56, 4.86), (-.36, 4.92), (-.3, 5.08), (-.12, 5.14), (-.06, 5.26), (.03, 5.28), (.03, 5.4), (0, 5.44)], P, cerrado=False); h.tapa(b[::1], 5.43, P)
    for (x0, y0), (x1, y1) in zip(b, b[1:]):
        with h.en(x0, y0, 0, degrees(atan2(y1 - y0, x1 - x0))): reja(h, 0, hypot(x1 - x0, y1 - y0), .05, 5.42, 6.5, 'fierro_tp', .125)
    # bajadas, cornisa y pretil
    for x in (5.92, 19.28): h.pilastra((x - .14, 0), (x + .14, 0), 4.45, 9.3, .1, P, 0, .25, .06)
    ce = [(-.36, 7.), (-.36, 0), (L, 0), (L, 9.)]; h.barrido(ce, [(0, 9.92), (.03, 9.94), (.03, 10.04), (0, 10.06)], 'blanco_tp', cerrado=False); h.barrido(ce, [(0, 10.06), (.08, 10.12), (.08, 10.24), (.16, 10.3), (.28, 10.38), (.28, 10.52), (.2, 10.58), (0, 10.6)], P, cerrado=False)
    tr = [(-.36, 6.2), (9.4, 9.6), (15.8, 16.1), (19.1, L)]
    for x0, x1 in ((-.36, 6.2), (19.1, L)):
        h.caja(x0, 0, 10.55, x1, .32, 11.5, N); h.caja(x0, -.02, 11.16, x1, 0, 11.34, 'blanco_tp', base='blanco_tp'); h.barrido([(x0, 0), (x1, 0)], [(0, 11.5), (.05, 11.53), (.05, 11.86), (.1, 11.9), (.1, 12.), (-.35, 12.02)], 'ladrillo_tp', cerrado=False)
    for x0, x1 in ((6.2, 9.6), (15.7, 19.1)):
        h.caja(x0, 0, 10.55, x1, .32, 10.85, P); h.caja(x0, -.03, 11.7, x1, .35, 11.95, P, base=P); k = 12; h.repite(lambda: h.caja(-.07, .04, 10.85, .07, .26, 11.7, P), [(x0 + (j + .5) * (x1 - x0) / k, 0, 0) for j in range(k)])
    h.barrido([(-.36, 7.), (-.36, .4)], [(.12, 10.58), (.12, 10.7), (-.3, 10.86)], 'teja_tp', cerrado=False)
    for x in (1.9, 7.1, 17.9, 21.4, 27., 34.2): ct.olla(h, x, 3.4, .02, .42, .95, 'barro_tp', 0, 14); ct.planta(h, x, 3.4, .95, .42, 'mata_tp', np.random.default_rng(int(x * 10)))
    for x in (4.6, 22.9, 29.6):
        with h.en(x, 3.55): banca(h)
    for x in (0, 5.85, 19.35, 25.1, 31.3, 37.6): h.caja(x - (.42 if x == 0 else .3), -.06, 10.55, x + .3, .4, 12.05, P); h.jarron(x, .17, 12.05, .95, P, 10)
    # espadaña con reloj y campana
    R = 1.25; X0 = 12.65; g = [(2.75, 10.5), (2.75, 12.0), (2.58, 12.05), (2.55, 12.3)] + [(2.55 - 1.3 * sin(pi / 2 * k / 9), 14.7 - 2.4 * cos(pi / 2 * k / 9)) for k in range(1, 10)] + [(1.4, 14.74), (1.42, 14.92), (R, 15.)]; e = [(X0 + x, z) for x, z in g] + [(X0 + R * cos(pi * k / 14), 15.7 + R * sin(pi * k / 14)) for k in range(15)] + [(X0 - x, z) for x, z in g[::-1]]
    cm = [(12.17, 14.9), (13.13, 14.9), (13.13, 15.6)] + [(12.65 + .48 * cos(pi * k / 10), 15.6 + .48 * sin(pi * k / 10)) for k in range(1, 10)] + [(12.17, 15.6)]
    h.losa(e, -.1, .7, C, huecos=[cm]); h.moldura([(x, -.1, z) for x, z in e[2:]], (0, -1, 0), [(-.02, 0), (-.02, .1), (.06, .14), (.16, .1), (.2, .04), (.2, 0)], P); h.moldura([(x, -.1, z) for x, z in cm[1:] + cm[:1]], (0, -1, 0), [(0, 0), (0, .06), (.12, .06), (.12, 0)], P); h.torno([(.12, 0), (.06, .1), (.17, .22), (.17, .4), (.05, .52), (0, .56)], P, 12.65, .3, 16.92, n=8); q = [(X0 - .98, 14.95), (X0 + .98, 14.95), (X0 + .98, 15.7)] + [(X0 + .98 * cos(pi * k / 12), 15.7 + .98 * sin(pi * k / 12)) for k in range(1, 12)] + [(X0 - .98, 15.7)]; h.plano([(x, -.104, z) for x, z in q], 'ladrillo_tp', [[(X0 + (x - X0) * 1.34, -.104, 15.45 + (z - 15.45) * 1.24) for x, z in cm]])
    h.caja(5.6, 3.4, 9.9, 15.8, 8.6, 12.5, N, 'teja_tp'); [h.caja(x - .05, 2.35, 10., x + .05, 2.45, 14.95, 'fierro_tp') for x in (9.35, 11.75)]; h.caja(9.25, 2.34, 14.95, 11.85, 2.46, 15.07, 'fierro_tp', base='fierro_tp'); h.repite(lambda: h.torno([(.36, 0), (.37, .04), (.27, .16), (.21, .38), (.14, .54), (0, .6)], 'fierro_tp', n=12), [(x, 2.4, 14.25) for x in (9.8, 10.55, 11.3)]); h.torno([(.3, 0), (.31, .03), (.22, .12), (.17, .3), (.12, .42), (0, .46)], 'bronce', 12.65, .3, 15.05, n=12); h.caja(12.17, .24, 15.55, 13.13, .36, 15.67, 'tabla_tp', base='tabla_tp')
    h.disco(12.65, -.115, 12.85, .8, 'blanco_tp', 28); h.moldura([(12.65 + .8 * cos(2 * pi * k / 28), -.1, 12.85 + .8 * sin(2 * pi * k / 28)) for k in range(28)], (0, -1, 0), [(-.02, 0), (-.02, .1), (.05, .14), (.13, .08), (.13, 0)], P, cerrada=True)
    for k in range(12): a = 2 * pi * k / 12; h.losa([(12.65 + r * cos(a + d), 12.85 + r * sin(a + d)) for r, d in ((.58, .05), (.58, -.05), (.72, -.04), (.72, .04))][::-1], -.125, -.115, 'fierro_tp', atras=False)
    for a, l, w in ((radians(62), .42, .035), (radians(-20), .6, .025)): u, v_ = cos(a), sin(a); h.losa([(12.65 - v_ * w, 12.85 + u * w), (12.65 + v_ * w, 12.85 - u * w), (12.65 + u * l, 12.85 + v_ * l)], -.135, -.12, 'fierro_tp', atras=False)
    for x in (.9, 5.2, 9.2, 16.1, 20.2, 25.6, 31.2, 36.6): arbotante(h, x, 9.55 if x not in (9.2, 16.1) else 9.2)
    # costado sur, abierto abajo, y lo de atrás según el satélite
    y0, y1, zi = 3.65, .55, 2.62; q = [(y0, -1.), (y0, zi)] + [((y0 + y1) / 2 + (y0 - y1) / 2 * cos(pi * k / 16), zi + 1.4 * sin(pi * k / 16)) for k in range(1, 16)] + [(y1, zi), (y1, 2.36)]
    h.plano([(-.36, y, z) for y, z in [(6.8, -1.)] + q + [(0, 2.36), (0, 10.02), (6.8, 10.02)]], N); h.plano([(.04, y, z) for y, z in [(4.12, -1.)] + q + [(.3, 2.36), (.3, 4.7), (4.12, 4.7)]][::-1], N)
    h._faja([(-.36, y, z) for y, z in q[::-1]], [(.04, y, z) for y, z in q[::-1]], P); h.moldura([(-.36, y, z) for y, z in q[::-1]], (-1, 0, 0), [(0, 0), (0, .07), (.05, .07), (.07, .05), (.3, .05), (.33, .02), (.33, 0)], C); h.barrido([(-.36, 6.8), (-.36, y0 + .33)], [(0, -1), (.05, -1), (.05, .9), (.02, .95), (0, .95)], 'rojo_tp', cerrado=False)
    with h.fino(.55):
        h.tapa(rect(-.3, .3, L, 9.), 10.0, 'teja_tp'); ct.muro(h, (L, 0), (L, 9.), -1, 10.6, [('vv', 0, 5.2), ('bb', 5.4, 4.6)], MP, '_tp', np.random.default_rng(4)); h.plano([(L, 9, 4), (-.36, 9, 4), (-.36, 9, 10.2), (L, 9, 10.2)], 'blanco_tp')
        c = rect(1.2, 9, 11, 32); h.barrido(c, [(0, -1), (0, 8.4), (0, 8.75), (-.22, 8.75), (-.22, 8.38)], N); h.tapa(c, 8.4, 'teja_tp')
    ct.casa(h, rect(38, .6, 44.6, 30), ['pv', 'vvvpvvv', None, None], MP, '_tp', alto=7.4, corona='jarrones', azotea=False, semilla=2); ct.casa(h, rect(11, 30, 39, 35.5), [None, 'v', 'v_v_v_v', 'v'], MP, '_tp', alto=8.2, corona='liso', azotea=False, semilla=6)
    ct.casa(h, [(1.2, 31), (-9.6, 31), (-12.6, 5.2), (1.2, 5.2)], [None, 'v_vpv_v', 'vpvv', None], dict(muro='amarillo_tp', zoc='rojo_tp', corona='blanco_tp', toldos=['toldo_tp'], pretil=.5), '_tp', alto=5.5, corona='ondas', azotea=False, semilla=9)
    with h.fino(.55):
        h.tapa(rect(11, 9, 38, 30), .05, 'loseta_tp'); [h.prisma(rect(*q), z, z + .5, 'domo_tp') for q, z in (((3.4, 11, 10.4, 20), 8.4), ((39, 3, 44, 15), 7.4), ((26.4, 2, 32, 7.5), 10.))]
        n = 9; F = [[(11.3 + 25.6 * i / n, 8.8 + 20.6 * j / n, 9.4 + .55 * sin(pi * i / n) * sin(pi * j / n) - .5 * (abs(2 * i / n - 1) * abs(2 * j / n - 1)) - .22 * (j % 2) * (.4 + abs(2 * i / n - 1))) for i in range(n + 1)] for j in range(n + 1)]; h.malla(F, 'lona_tp')
        h.malla([[(-7.5 + 6.6 * i / 8, 8.9 + 1.525 * j, 6.75 - .95 * abs(i / 4 - 1) - .13 * (j % 2) - .1 * sin(pi * i / 4) ** 2) for i in range(9)] for j in range(9)], 'toldo_tp'); [h.barrido([(-7.5, 8.9), (-.9, 8.9), (-.9, 21.1), (-7.5, 21.1)], [(0, 5.5), (0, 5.9), (-.12, 5.9), (-.12, 5.6)], 'blanco_tp')]
MP = dict(muro='naranja_tp', zoc='rojo_tp', corona='piedra_tp', piedra=1, madera='madera_tp', toldos=['toldo_tp'])
def orden_(p): return p if sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) > 0 else p[::-1]

# ---------- mercado ----------
def costado_mercado(h, x, y0, y1):   # hacia Hidalgo: pilastras, franja pintada, gárgolas y bajadas con su escurrido. Es dibujo: de este lado no hay foto
    L = y1 - y0; n = 7; d = L / n
    with h.en(x, y1, 0, -90):   # u corre de norte a sur, la calle queda hacia -y
        h.barrido([(0, 0), (L, 0)], [(0, 4.32), (.05, 4.36), (.05, 4.62), (0, 4.66)], 'rojo_tp', cerrado=False); h.caja(0, -.012, 3.86, L, 0, 4.2, 'verde_tp', base='verde_tp')
        for i in range(n + 1):
            u = min(max(i * d, .2), L - .2); h.caja(u - .19, -.1, -1, u + .19, 0, 5.3, 'blanco_tp'); h.caja(u - .23, -.15, -1, u + .23, 0, .5, 'braza_tp'); h.caja(u - .24, -.16, 5.02, u + .24, 0, 5.3, 'claro_tp', base='claro_tp')
        for i in range(n):
            u = (i + .5) * d + (.9 if i % 2 else -.9)
            if i % 2: h.torno([(.055, .12), (.055, 5.3)], 'claro_tp', u, -.09, 0, n=6); [h.caja(u - .09, -.12, z, u + .09, 0, z + .05, 'fierro_tp', base='fierro_tp') for z in (.9, 2.9, 4.7)]; h.tubo([(u, -.09, .14), (u, -.26, .05)], .055, 'claro_tp', 6)
            else: h.caja(u - .1, -.42, 5.36, u + .1, 0, 5.5, 'claro_tp', base='claro_tp'); h.losa([(u - .16, 2.3), (u - .03, 1.75), (u + .06, 2.05), (u + .2, 3.6), (u + .14, 5.3), (u - .12, 5.3)], -.014, 0, 'mancha_tp', atras=False)
def mercado(h):
    v = len(h.P); _mercado(h); h.P[v:] = [(x, y, z if z < 3.3 else 3.3 + (z - 3.3) * 1.17) for x, y, z in h.P[v:]]   # comparado con la foto del triciclo de cañas: del toldo para arriba se veía bajo
def _mercado(h):
    x0, y0, x1, y1 = MER; n = 13; W = (x1 - x0) / n; B, R = 'blanco_tp', 'rojo_tp'; zs, zc = 6.05, 7.35; ra = ((W / 2) ** 2 + (zc - zs) ** 2) / (2 * (zc - zs))
    arco = lambda xc, k, d=0.: (xc + (ra + d) * sin(k), zc - ra + (ra + d) * cos(k)); am = atan2(W / 2, ra - (zc - zs)); K = [am * (2 * j / 12 - 1) for j in range(13)]
    h.plano([(x0, y0, -1), (x1, y0, -1), (x1, y0, 4.35), (x0, y0, 4.35)], B); h.plano([(x0, y0, 5.18), (x1, y0, 5.18), (x1, y0, 5.32), (x0, y0, 5.32)], B)
    # celosía
    h.plano([(x0, y0 + .1, 4.3), (x1, y0 + .1, 4.3), (x1, y0 + .1, 5.2), (x0, y0 + .1, 5.2)], 'adentro_tp')
    def celosia():
        q = 13; d = W / q; ho = [[(d * (i + .5 + .5 * (j % 2)) - (d if j % 2 and i == q - 1 else 0) * 0 + .068 * cos(pi * k / 3), 0, 4.45 + .165 * j + .068 * sin(pi * k / 3)) for k in range(6)] for j in range(5) for i in range(q - j % 2)]; h.plano([(0, 0, 4.35), (W, 0, 4.35), (W, 0, 5.18), (0, 0, 5.18)], B, ho)
    h.repite(celosia, [(x0 + i * W, y0, 0) for i in range(n)])
    for i in range(n):
        xc = x0 + (i + .5) * W; f = [arco(xc, k) for k in K]; c = [(xc - W / 2, 5.32), (xc + W / 2, 5.32)] + f[::-1]; h.plano([(x, y0 + .25, z) for x, z in c], 'reja_tp', org=(xc, 5.32))
        a, b = [arco(xc, k, .13) for k in K], [arco(xc, k, -.13) for k in K]; h.plano([(x, y0 - .15, z) for x, z in b + a[::-1]], R); h._faja([(x, y0 - .15, z) for x, z in b], [(x, y0 + .25, z) for x, z in b], R); h.malla([[(x, y, z) for x, z in a] for y in (y0 - .15, y0 + 10.)], R); yb = y0 + 10.
        h.plano([(x, yb, z) for x, z in a + [(xc + W / 2, 5.6), (xc - W / 2, 5.6)]], R)
        if i < 8: h.malla([[(x, y, z + .5) for x, z in a] for y in (yb + .3, yb + 9.5)], R); h.plano([(x, yb + .3, z + .5) for x, z in [(xc - W / 2, 5.6), (xc + W / 2, 5.6)] + a[::-1]], R); h.plano([(x, yb + 9.5, z + .5) for x, z in a + [(xc + W / 2, 5.6), (xc - W / 2, 5.6)]], R)
        for t in range(1, 4): x = xc - W / 2 + W * t / 4; h.caja(x - .025, y0 + .2, 5.32, x + .025, y0 + .25, arco(xc, atan2(x - xc, ra))[1] - .12 if abs(x - xc) > .01 else zc - .12, R)
        h.caja(xc - W / 2 + .1, y0 + .19, 6.1, xc + W / 2 - .1, y0 + .25, 6.16, R, base=R)
    for i in range(n + 1): x = x0 + i * W; h.caja(x - .17, y0 - .15, 5.25, x + .17, y0 + .25, 6.25, R, base=R); h.torno([(.04, 0), (.04, 5.2)], B, x, y0 - .06, 0, n=6)
    # los puestos de comida: toldo con ondas, barra, bancos, vitroleros y cazuelas
    az = np.random.default_rng(5); bancos = []
    for i in range(n):
        xc = x0 + (i + .5) * W; w = W - .3
        with h.en(xc, y0): ct.toldo(h, W - .1, 3.05, 'toldo_tp', '_tp', 2.1, .5, 'fleco_tp' if i % 3 == 1 else None); [h.tubo([(e * (W / 2 - .06), -2.08, 2.55), (e * (W / 2 - .06), -2.08, 0)], .022, 'fierro_tp', 5, False) for e in (-1, 1)]; h.losa(rect(-w / 2, 0, w / 2, 2.6), -.02, 0, 'adentro_tp', atras=False)
        if i % 5 == 2: continue
        m = ('blanco_tp', 'naranja_tp', 'amarillo_tp', 'verde_tp')[i % 4]; h.caja(xc - w / 2, y0 - .75, 0, xc + w / 2, y0 - .1, 1., m); h.caja(xc - w / 2 - .04, y0 - .92, 1., xc + w / 2 + .04, y0 - .08, 1.06, 'claro_tp', base='claro_tp'); bancos += [(xc - w / 2 + .35 + .72 * k + az.uniform(-.08, .08), y0 - 1.3 + az.uniform(-.1, .1), 0) for k in range(4) if az.random() < .85]
        for k in range(3): x = xc - w / 2 + .3 + .38 * k; y = y0 - .42; h.torno([(.1, 0), (.15, .05), (.16, .2), (.12, .32)], f'agua{k + 1}_tp', x, y, 1.06, n=7); h.torno([(.13, .3), (.14, .33), (.14, .36), (0, .37)], 'blanco_tp', x, y, 1.06, n=7)
        for k in range(3): ct.olla(h, xc + .35 + .38 * k, y0 - .4, 1.06, .17, .2, ('barro_tp', 'barro2_tp')[k % 2], 1, 9)
    h.repite(lambda: (h.torno([(.17, .7), (.18, .73), (.17, .76), (0, .765)], 'hroja_tp', n=8), h.torno([(.03, 0), (.03, .7)], 'fierro_tp', n=4), h.torno([(.15, 0), (.03, .04)], 'fierro_tp', n=6)), bancos)
    with h.fino(.5):
        c = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]; [ct.muro(h, a, b, -1, 5.3, [(l, 0, 4.4)], dict(muro=B, zoc='verde_tp', toldos=['toldo_tp'], piedra=1), '_tp', np.random.default_rng(7)) for a, b, l in zip(c, c[1:], ('cpcccvcpcc', 'ccvcpcvccpc', 'vPv_vpvPv_vPv'))]; costado_mercado(h, x0, y0, y1); h.barrido(c, [(0, 5.3), (.06, 5.34), (.06, 5.6), (-.2, 5.62)], R, cerrado=False, tapas=False); h.tapa(rect(x0, y0 + 9, x1, y1), 5.55, 'teja_tp')
        for q in ((22, 26, 27, 33), (28.5, 26, 34.5, 31), (22, 36, 27.5, 42), (30, 36, 35, 43), (2, 38, 8, 46), (12, 37, 18, 45)): h.prisma(rect(*q), 5.5, 6.5, 'domo_tp')

# ---------- kiosco ----------
def octa(r, g=22.5): return [(r / cos(pi / 8) * cos(radians(g + 45 * k)), r / cos(pi / 8) * sin(radians(g + 45 * k))) for k in range(8)]
ZK = 1.7
def kiosco(h):
    Q, P = 'adoque_tp', 'claro_tp'
    with h.en(*KIO):
        o = octa(4.1); h.barrido(o, [(.18, -1), (.18, .24), (.12, .3), (0, .32), (0, ZK - .24), (.06, ZK - .22), (.14, ZK - .16), (.14, ZK - .02), (.1, ZK)], Q); h.tapa(octa(4.22), ZK, 'loseta_tp')
        pi_ = octa(3.72); zi, al = ZK + 2.55, .27
        def pilar():
            h.barrido(rect(-al, -al, al, al), [(.07, 0), (.07, .3), (.03, .36), (0, .38), (0, 2.28), (.05, 2.32), (.05, 2.38), (.1, 2.42), (.1, 2.5), (.13, 2.52), (.13, 2.58), (0, 2.6)], Q)
        h.repite(pilar, [(x, y, ZK, 22.5 + 45 * k) if False else (x, y, ZK) for k, (x, y) in enumerate(pi_)])
        for k in range(8):   # arcos rebajados entre pilares
            (xa, ya), (xb, yb) = pi_[k], pi_[(k + 1) % 8]; L = hypot(xb - xa, yb - ya)
            with h.en(xa, ya, 0, degrees(atan2(yb - ya, xb - xa))):
                a, b = al + .02, L - al - .02; n = 12; ar = [(b - (b - a) * j / n, zi + .62 * sin(pi * j / n) ** .72) for j in range(n + 1)]; c = [(0, zi), (a, zi)] + ar[::-1][1:-1] + [(b, zi), (L, zi), (L, zi + 1.0), (0, zi + 1.0)]
                for y, s in ((-.2, 1), (.2, -1)): h.plano([(x, y, z) for x, z in c][::s], Q)
                q = [(b, zi)] + ar[1:-1] + [(a, zi)]; h._faja([(x, -.2, z) for x, z in q], [(x, .2, z) for x, z in q], Q); h.moldura([(x, -.2, z) for x, z in q], (0, -1, 0), [(0, 0), (0, .04), (.16, .04), (.16, 0)], Q)
                if k != 3: reja(h, a, b, 0, ZK, ZK + .98, 'verde_tp', .14, medio='nudo_tp')
        h.barrido(octa(3.95), [(0, zi + .95), (.06, zi + 1.), (.06, zi + 1.12), (.18, zi + 1.2), (.3, zi + 1.24), (.3, zi + 1.36), (0, zi + 1.4)], Q)
        # el techo: ocho aguas de lámina clara; es un dibujo
        zt = zi + 1.36; A, K = octa(4.8), octa(1.15); a2 = octa(3.1)
        for k in range(8):
            j = (k + 1) % 8; h.plano([(*A[k], zt), (*A[j], zt), (*a2[j], zt + .75), (*a2[k], zt + .75)], P); h.plano([(*a2[k], zt + .75), (*a2[j], zt + .75), (*K[j], zt + 1.75), (*K[k], zt + 1.75)], P); h.tubo([(*A[k], zt + .02), (*a2[k], zt + .77), (*K[k], zt + 1.77)], .045, P, 5)
        h.barrido(A, [(0, zt - .1), (.03, zt - .1), (.03, zt + .02), (0, zt + .03)], 'verde_tp'); h.tapa(A, zt - .09, 'tabla_tp', abajo=True); h.barrido(octa(.95), [(0, zt + 1.7), (0, zt + 2.15), (.2, zt + 2.2), (.2, zt + 2.27)], 'verde_tp'); h.piramide(0, 0, zt + 2.27, 2.3, .7, P, 8, 22.5, .03); h.bola(0, 0, zt + 2.94, .1, 'verde_tp', 8, 5); h.tubo([(0, 0, zt + 3.1), (0, 0, zt + 3.6)], .015, 'verde_tp', 4)
        # escalera al poniente, con sus barandales
        w, n, hu = 1.55, 10, .33
        for i in range(n): x = -4.2 - hu * i; h.caja(x - hu, -w, -1 if i == n - 1 else 0, x + .05, w, ZK - .17 * (i + 1) + (.0 if i < n else 0), Q); h.caja(x - hu - .04, -w, ZK - .17 * (i + 1) - .05, x, w, ZK - .17 * (i + 1) + .005, P, base=P)
        for s in (-1, 1):
            y = s * (w + .12); p0, p1 = (-4.15, y, ZK + .95), (-4.2 - hu * (n - .6), y, .98); h.caja(-4.2 - hu * n, min(y - .14, y + .14), -1, -4.1, max(y - .14, y + .14), .3, Q); h.tubo([p0, p1], .032, 'verde_tp', 6); h.tubo([(p0[0], y, p0[2] - .82), (p1[0], y, p1[2] - .82)], .018, 'verde_tp', 4); h.caja(p1[0] - .035, y - .035, 0, p1[0] + .035, y + .035, 1.02, 'verde_tp')
            def barrote(): h.caja(-.009, -.009, -.84, .009, .009, 0, 'verde_tp')
            m = 24; h.repite(barrote, [tuple(p0[i] + (p1[i] - p0[i]) * (k + .5) / m for i in range(3)) for k in range(m)]); h.repite(lambda: h.torno([(.03, 0), (.04, .02), (.03, .04)], 'nudo_tp', n=4), [tuple(p0[i] + (p1[i] - p0[i]) * (k + .5) / m - (.38 if i == 2 else 0) for i in range(3)) for k in range(0, m, 2)])
            q = [(x, z) for x, z in ((-4.1, ZK), (-4.2 - hu * n, .1), (-4.2 - hu * n, -.5), (-4.1, -.5))]; h.plano([(x, s * w, z) for x, z in q][::-s], Q)

# ---------- escultura ----------
def escultura(h):
    import escultura as es
    with h.en(EST[0], EST[1]):
        a = UE / 2; c = lambda r: rect(-r, -r, r, r); f = [(a + .46, -.6), (a + .4, .1), (a + .3, .6), (a + .2, ZE - .21), (a + .06, ZE - .17)]
        for (r0, z0), (r1, z1) in zip(f, f[1:]):
            for k in range(4):
                with h.en(g=90 * k): h.plano([(-r0, -r0, z0), (r0, -r0, z0), (r1, -r1, z1), (-r1, -r1, z1)], 'braza_tp')
        h.prisma(c(a), ZE - .2, ZE, 'bronce_tp')
        for k in range(4):   # greca de la losa
            with h.en(g=90 * k):
                n = 14; w = 2 * a / n
                for i in range(n):
                    x = -a + w * i; s = i % 2; z = ZE - .18; [h.caja(x + p * w, -a - .012, z + q0 * .16, x + p1 * w, -a + .01, z + q1 * .16, 'greca_tp', base='greca_tp') for p, p1, q0, q1 in (((.08, .92, .78, 1.), (.38, .62, .0, .8), (.08, .3, .3, .55)) if s else ((.08, .92, .0, .22), (.38, .62, .2, 1.), (.7, .92, .45, .7)))]
        with h.en(-a, -a, ZE, 0, UE):
            r = ci.piezas(Path('~/Movies/agua-gdl/ciudad-3d/hitos').expanduser())
            with h.fino(2.2): es.mete(h, *r['cuerpo'], 'bronce_tp')
            with h.fino(2.6): es.mete(h, *r['cabeza'], 'bronce_tp')
            L0, L1 = ci.L0, ci.L1; e = (L1 - L0) / np.linalg.norm(L1 - L0); h.tubo([tuple(L0), tuple(L1 - e * .2)], .0135, 'bronce_tp', 8)
            for k in range(5): h.tubo([tuple(L1 - e * (.27 - .018 * k)), tuple(L1 - e * (.262 - .018 * k))], .0195, 'bronce_tp', 8)
            la = np.array((.78, .1, .62)); la = la - e * (la @ e); la /= np.linalg.norm(la); no = np.cross(e, la); F = []   # la punta de pedernal
            for t, w, g in ((-.2, .014, .01), (-.17, .046, .02), (-.125, .062, .026), (-.075, .05, .022), (-.03, .026, .012), (0, .002, .002)): F.append([tuple(L1 + e * t + la * w * cos(u) + no * g * sin(u) * (1 + .3 * sin(5 * u + t * 40))) for u in np.linspace(0, 2 * pi, 11)])
            h.malla(F, 'bronce_tp', cerrada=True, suave=False)
            # el escudo, recargado en su piedra
            C = np.array((.42, .82, .175)); no = np.array((-.6, -.42, .7)); no /= np.linalg.norm(no); u = np.cross((0, 0, 1), no); u /= np.linalg.norm(u); w = np.cross(no, u); p = lambda r, t, d: tuple(C + (u * cos(t) + w * sin(t)) * r + no * d); T = np.linspace(0, 2 * pi, 33)
            h.malla([[p(r, t, d) for t in T] for r, d in ((0, -.03), (.2, -.03), (.212, -.015), (.212, .012), (.2, .022), (.18, .02), (.176, .008), (.13, .012), (.127, .02), (.112, .02), (.108, .01), (.06, .014), (.055, .026), (.03, .03), (0, .03))][::1], 'bronce_tp', cerrada=True, suave=False)
            for k in range(8): t = 2 * pi * k / 8; h.malla([[p(.06, t - .2, .015), p(.07, t, .032), p(.06, t + .2, .015)], [p(.107, t, .014)] * 3], 'bronce_tp', suave=False); h.malla([[p(.14, t + .25, .012), p(.155, t + .39, .026), p(.14, t + .53, .012)], [p(.172, t + .3, .012), p(.168, t + .39, .024), p(.172, t + .48, .012)]], 'bronce_tp', suave=False)
            h.bulto(.62, .88, .05, .19, .1, .11, 'bronce_tp', 9, 5, 20); h.bulto(.78, .9, .02, .1, .07, .06, 'bronce_tp', 8, 4); [h.bulto(x, y, .008, r, r * .8, r * .6, 'bronce_tp', 7, 4, 40 * x) for x, y, r in ((.93, .75, .028), (.95, .63, .02), (.1, .55, .022), (.06, .75, .026), (.3, .45, .018), (.45, .1, .018), (.9, .86, .03), (.14, .92, .03), (.28, .68, .02))]
        # la placa de barro, sin letras legibles
        with h.en(-.1, -a - .42, .28):
            h.plano([(-.36, -.04, 0), (.36, -.04, 0), (.36, .13, .5), (-.36, .13, .5)], 'placa_tp'); h.plano([(.36, -.04, 0), (.36, .1, 0), (.36, .25, .5), (.36, .13, .5)], 'placa_tp'); h.plano([(-.36, .1, 0), (-.36, -.04, 0), (-.36, .13, .5), (-.36, .25, .5)], 'placa_tp'); h.plano([(-.36, .13, .5), (.36, .13, .5), (.36, .25, .5), (-.36, .25, .5)], 'placa_tp')

# ---------- arriates, bancas y faroles ----------
AR = [[(-9.3, 2.2), (-5.2, 2.4), (1.6, -5.2), (6.6, -11.4), (6.4, -17.6), (.4, -21.8), (-5.8, -21.4), (-10.6, -15.8), (-9.4, -10.)],
      [(-4.8, 6.9), (-1., 10.6), (5.4, 10.6), (13.6, 8.6), (12.6, 4.8), (7.6, 1.6), (4.2, 2.2), (-.4, 5.6)],
      [(18.6, 9.4), (25., 9.8), (34., 7.6), (38.2, .8), (35.2, -2.6), (29., -1.6), (23.4, 3.2)],
      [(11.4, -12.8), (15.6, -12.2), (24.6, -9.9), (32.8, -5.6), (37.6, -8.4), (38.6, -20.4), (30.4, -21.8), (20.4, -20.6), (12.6, -19.4)]]
def _chaflan(p, r=1.3):   # esquinas redondeadas
    s = []
    for i, q in enumerate(p):
        a, b = p[i - 1], p[(i + 1) % len(p)]; u, v = [np.array(z) - q for z in (a, b)]; u, v = u / np.linalg.norm(u), v / np.linalg.norm(v); A, B = q + u * r, q + v * r; s += [tuple((1 - t) ** 2 * A + 2 * t * (1 - t) * np.array(q) + t * t * B) for t in (0, .5, 1)]
    return orden_([(float(x), float(y)) for x, y in s])
def _dentro(p, x, y):
    d = False
    for (a, b), (c, e) in zip(p, p[1:] + p[:1]):
        if (b > y) != (e > y) and x < (c - a) * (y - b) / (e - b) + a: d = not d
    return d
def pasto(h, c, z, mat, paso=5.):   # el pasto, en franjas: entero, el polígono de un arriate con entrantes salía con un hoyo
    x0, x1 = min(p[0] for p in c), max(p[0] for p in c); n = max(1, round((x1 - x0) / paso))
    def corta(q, x, s):
        r = []
        for a, b in zip(q, q[1:] + q[:1]):
            da, db = s * (a[0] - x), s * (b[0] - x)
            if da >= 0: r.append(a)
            if da * db < 0: k = da / (da - db); r.append((x, a[1] + (b[1] - a[1]) * k))
        return r
    for i in range(n):
        q = corta(corta(c, x0 + (x1 - x0) * i / n, 1), x0 + (x1 - x0) * (i + 1) / n, -1)
        if len(q) > 2: h.tapa(q, z, mat)
def croto(h, az, r):   # matas de hojas en punta, rojas, amarillas y verdes
    for t in range(3):
        cx, cy = az.uniform(-.16, .16, 2)
        for k in range(7):
            a = 2 * pi * (k + az.uniform(-.3, .3)) / 7; l = r * az.uniform(.8, 1.2); e = az.uniform(.35, 1.15); u, v = cos(a), sin(a); b = (cx, cy, .1 + .16 * t); w = .055 + .03 * az.random(); p = lambda q, d: (b[0] + u * q * cos(e) - v * d, b[1] + v * q * cos(e) + u * d, b[2] + q * sin(e) - .5 * q * q); m = ('hroja_tp', 'hamar_tp', 'hverde_tp', 'hroja_tp', 'hverde_tp')[int(az.integers(5))]; q = [p(0, 0), p(l * .55, -w), p(l, 0), p(l * .55, w)]; h.malla([[q[0], q[1]], [q[3], q[2]]], m, suave=False); h.malla([[q[0], q[3]], [q[1], q[2]]], m, suave=False)
def _mete(c, d):   # el contorno, d metros adentro
    s = []
    for i, q in enumerate(c):
        a, b = c[i - 1], c[(i + 1) % len(c)]; u, v = [np.array(z, float) for z in ((q[0] - a[0], q[1] - a[1]), (b[0] - q[0], b[1] - q[1]))]; u, v = u / np.linalg.norm(u), v / np.linalg.norm(v); n = np.array((-u[1] - v[1], u[0] + v[0])); n /= np.linalg.norm(n); s.append(tuple(float(z) for z in np.array(q) + n * d / max(.5, float(n @ np.array((-u[1], u[0]))))))
    return s
def _tramo(q, u0, u1):   # el pedazo de una línea cerrada entre dos distancias
    s, u = [], 0.
    for a, b in zip(q, q[1:] + q[:1]):
        L = hypot(b[0] - a[0], b[1] - a[1]); k0, k1 = max(0., (u0 - u) / L), min(1., (u1 - u) / L)
        if k1 > k0: s += [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) for k in (k0, k1)]
        u += L
    return [z for i, z in enumerate(s) if not i or hypot(z[0] - s[i - 1][0], z[1] - s[i - 1][1]) > .05]
def lustrosa(h, az, m, flor=0):   # mata de hojas sueltas sobre un corazón tupido
    h.bulto(0, 0, .3, .27, .27, .3, m, 6, 3)
    for k in range(34):
        a = 2.4 * k; e = 1.35 - 1.5 * (k / 34) ** .8 + az.uniform(-.1, .1); r = az.uniform(.27, .36); u, v, w = cos(a) * cos(e), sin(a) * cos(e), sin(e); x, y, z = u * r, v * r, .34 + w * r * 1.05; l, g = az.uniform(.13, .19), .055; s = az.uniform(.2, .75); T = (u * (1 - s), v * (1 - s), w * (1 - s) + s); q = [(x, y, z), (x + T[0] * l * .5 + v * g, y + T[1] * l * .5 - u * g, z + T[2] * l * .5), (x + T[0] * l, y + T[1] * l, z + T[2] * l - .02), (x + T[0] * l * .5 - v * g, y + T[1] * l * .5 + u * g, z + T[2] * l * .5)]; h.plano(q, 'hverde_tp' if k % 3 else m); h.plano(q[::-1], m)
    if flor: [h.bulto(.3 * cos(1.9 * k), .3 * sin(1.9 * k), .42 + .07 * (k % 3), .045, .045, .035, 'flor_tp', 5, 3) for k in range(6)]
# los árboles los siembra la página (web/guadalajara-3d-tonala.js), con las ramas y hojas de guadalajara-3d-arboles.js
SIEMBRA = {}   # dónde va cada cosa; siembra.py lo pasa a web/hitos/tonala-matas.json
def arriates(h, matas=False):   # con matas=True, solo lo que la página siembra (web/guadalajara-3d-tonala.js): aquí da sombra y no se baja
    if not matas: return _arriates(h, kit.Hito())
    _arriates(kit.Hito(), h)
def _arriates(h, sem):
    az = np.random.default_rng(11); barras, nudos, postes, tramos, setos, manchon = [], [], [], [], [], [[] for _ in range(6)]
    for k, p in enumerate(AR):
        c = _chaflan(p); h.barrido(c, [(.16, -.3), (.16, .2), (.02, .22), (.0, .1)], 'adoque_tp'); pasto(h, c, .1, 'cesped_tp')
        for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
            L = hypot(x1 - x0, y1 - y0)
            if L < .05: continue
            with h.en(x0, y0, 0, degrees(atan2(y1 - y0, x1 - x0))): [h.caja(0, .06, z, L, .09, z + .03, 'verde_tp', base='verde_tp') for z in (.28, .96)]
            n = max(1, round(L / .16)); tramos.append((x0, y0, x1, y1, .075, .2)); nx, ny = -(y1 - y0) / L * .075, (x1 - x0) / L * .075; q = [(x0 + (x1 - x0) * (i + .5) / n + nx, y0 + (y1 - y0) * (i + .5) / n + ny) for i in range(n)]; barras += [(x, y, .2) for x, y in q]; nudos += [(x, y, .5 + .22 * (i // 2 % 2)) for i, (x, y) in enumerate(q) if i % 3 == 0]; postes += [(x0 + nx, y0 + ny, 0)] if L > 1.2 else []
        # adentro: un seto recortado que corre paralelo a la reja, con sus entradas, y manchones de una sola planta
        q = _mete(c, 1.75); L = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(q, q[1:] + q[:1])]; tot = sum(L)
        for u0, u1 in ((.03, .30), (.37, .62), (.70, .95)):
            r = _tramo(q, u0 * tot, u1 * tot)
            if len(r) > 1: h.barrido(r, [(.24, 0), (.27, .3), (.25, .52), (.17, .6), (-.17, .6), (-.25, .52), (-.27, .3), (-.24, 0)], 'seto_tp', cerrado=False); [h.bulto(*q, .29, .24, .24, .37, 'seto_tp', 8, 5) for q in (r[0], r[-1])]; setos.append(r)
        d = _mete(c, 2.5); xs, ys = zip(*d); n = 0
        for _ in range(400):
            x, y = az.uniform(min(xs), max(xs)), az.uniform(min(ys), max(ys))
            if n >= 4 or not _dentro(d, x, y) or hypot(x - EST[0], y - EST[1]) < 4.4: continue
            n += 1; g = az.uniform(0, pi); a, b = az.uniform(1.4, 2.4), az.uniform(.6, .95); tipo = (n + k) % 3
            for u in np.arange(-a, a, .52):
                for v in np.arange(-b, b, .5):
                    if (u / a) ** 2 + (v / b) ** 2 > 1: continue
                    X, Y = x + u * cos(g) - v * sin(g) + az.uniform(-.13, .13), y + u * sin(g) + v * cos(g) + az.uniform(-.13, .13)
                    if _dentro(d, X, Y): manchon[tipo * 2 + int(az.integers(2))].append((X, Y, .08, az.uniform(.75, 1.2) * (1.15 - .35 * ((u / a) ** 2 + (v / b) ** 2))))
    for i, q in enumerate(manchon): sem.repite(lambda: croto(sem, az, .5) if i > 3 else lustrosa(sem, az, ('seto_tp', 'buga_tp')[i // 2], i // 2), q)
    # la orilla, tupida de crotos hasta la reja
    pos = [[] for _ in range(6)]
    for p in AR:
        c = _chaflan(p)
        for (x0_, y0_), (x1_, y1_) in zip(c, c[1:] + c[:1]):
            L = hypot(x1_ - x0_, y1_ - y0_); n = round(L / .46)
            for i in range(n):
                f = (i + az.uniform(.2, .8)) / n; d = az.uniform(.32, .6) + (.42 if i % 3 == 1 else 0); x, y = x0_ + (x1_ - x0_) * f - (y1_ - y0_) / L * d, y0_ + (y1_ - y0_) * f + (x1_ - x0_) / L * d
                if az.random() < .88: pos[int(az.integers(6))].append((x, y, .06, az.uniform(.8, 1.25)))
    for q in pos: sem.repite(lambda: croto(sem, az, .5), q)
    orilla = []
    with h.en(*EST):   # alrededor de la escultura, crotos y setos apretados
        for i in range(30):
            t = 2 * pi * i / 30; r = 2.15 / max(abs(cos(t)), abs(sin(t))) * az.uniform(.98, 1.12); q = az.uniform(.26, .42); x, y = r * cos(t), r * sin(t)
            if i % 4 == 0: h.bulto(x, y, .12 + q * .7, q, q, q * .95, 'seto_tp', 7, 4)
            else:
                orilla.append((EST[0] + x, EST[1] + y, .06, 1.24))
                with sem.en(EST[0] + x, EST[1] + y, .06): croto(sem, az, .62)
    # la jardinera que abraza al kiosco, con buganvilias
    with h.en(*KIO):
        for a0, a1 in ((-155, 155),):
            T = [radians(a0 + (a1 - a0) * i / 14) for i in range(15)]; e, d = 6.0, 4.35; c = [(e * cos(t), e * sin(t)) for t in T] + [(d * cos(t), d * sin(t)) for t in T[::-1]]; h.tapa(orden_(c), .12, 'cesped_tp'); h.barrido([(e * cos(t), e * sin(t)) for t in T], [(.14, -.3), (.14, .24), (-.06, .24), (-.06, .1)], 'adoque_tp', cerrado=False)
            for (x0, y0), (x1, y1) in zip([(e * cos(t), e * sin(t)) for t in T], [(e * cos(t), e * sin(t)) for t in T[1:]]):
                L = hypot(x1 - x0, y1 - y0)
                with h.en(x0, y0, 0, degrees(atan2(y1 - y0, x1 - x0))): [h.caja(0, 0, z, L, .03, z + .03, 'verde_tp', base='verde_tp') for z in (.3, .98)]
                n = 14; tramos.append((x0 + KIO[0], y0 + KIO[1], x1 + KIO[0], y1 + KIO[1], 0, .22)); q = [(x0 + (x1 - x0) * (i + .5) / n + KIO[0], y0 + (y1 - y0) * (i + .5) / n + KIO[1]) for i in range(n)]; barras += [(x, y, .22) for x, y in q]; nudos += [(x, y, .52 + .22 * (i // 2 % 2)) for i, (x, y) in enumerate(q) if i % 3 == 0]
            jard = [[], []]; [jard[i % 2].append((KIO[0] + r * cos(t), KIO[1] + r * sin(t), .1, az.uniform(1., 1.5))) for i in range(44) for t, r in ((radians(a0 + 6 + (a1 - a0 - 12) * i / 43), (4.75, 5.35)[i % 2] + az.uniform(-.1, .1)),)]
    SIEMBRA.update(reja=tramos, hojas=[(*a, *b) for r in setos for a, b in zip(r, r[1:])], croto=sum(manchon[4:], []) + sum(pos, []) + orilla, seto=manchon[0] + manchon[1] + jard[1], buga=manchon[2] + manchon[3] + jard[0])
    for i, q in enumerate(jard): sem.repite(lambda: lustrosa(sem, az, ('buga_tp', 'seto_tp')[i], 1 - i), q)
    sem.repite(lambda: sem.caja(-.013, -.013, 0, .013, .013, .92, 'verde_tp'), barras); sem.repite(lambda: sem.torno([(.018, 0), (.034, .034), (.018, .068)], 'nudo_tp', n=4), nudos); h.repite(lambda: h.caja(-.03, -.03, 0, .03, .03, 1.08, 'verde_tp'), postes)
def banca(h):
    for x in (-.75, .75): h.tubo([(x, .22, 0), (x, .2, .42), (x, .3, .88)], .022, 'verde_tp', 5); h.tubo([(x, -.24, 0), (x, -.22, .42), (x, .2, .42)], .022, 'verde_tp', 5); h.tubo([(x, -.22, .42), (x, -.26, .62), (x, .24, .64)], .02, 'verde_tp', 5)
    for y in (-.2, -.1, 0, .1): h.caja(-.86, y - .035, .43, .86, y + .035, .465, 'madera_tp', base='madera_tp')
    for y, z in ((.215, .56), (.24, .67), (.262, .78)): h.caja(-.86, y - .012, z, .86, y + .018, z + .075, 'madera_tp', base='madera_tp')
def farol(h):   # poste verde con su farol
    h.torno([(.2, 0), (.2, .12), (.14, .2), (.13, .7), (.16, .74), (.09, .84), (.06, 2.6), (.09, 2.66), (.05, 2.74), (.05, 3.5), (.1, 3.56), (.04, 3.64)], 'verde_tp', n=8, filo=50); h.torno([(.1, 3.64), (.2, 4.08)], 'farol_tp', n=6, suave=False); h.torno([(.25, 4.08), (.2, 4.14), (.07, 4.34), (.02, 4.42)], 'verde_tp', n=6, suave=False); h.torno([(.03, 3.6), (.12, 3.62), (.12, 3.66)], 'verde_tp', n=6, suave=False)
BANCAS = [(-10.7, -5.5, -90), (-10.9, -12.0, -90), (5.2, -8.0, 128), (-0.2, -1.8, 132), (15.0, 11.3, 180), (3.0, 11.4, 180), (27.6, -7.2, -152), (39.7, -14.0, 90), (10.9, -16.0, -90), (25.2, -0.3, -41), (17.2, 7.6, -40), (-8.6, -18.8, -50), (24.0, -22.0, 0), (16.4, -20.9, 8)]
def modela(h):
    with h.en(0, 0, 0, GIRO):
        kiosco(h); escultura(h); arriates(h)
        for x, y, g in BANCAS:
            with h.en(x, y, 0, g): banca(h)
        h.repite(lambda: farol(h), [(x, y, 0) for x, y in FAROLES])
    inclina(h)
ARBOLES = [(-.9, -12.6, 8), (1.5, 8.6, 6), (12, 6.7, 7), (28, 6.8, 6.6), (32.8, 7, 9.2), (34.6, 2.6, 6.8), (-.4, -19, 6.2), (36.4, -16.4, 9), (31.6, -19.4, 8), (18.2, -16.8, 7.4), (24.2, -14, 6.6), (-7.6, -13.8, 6.4)]   # los mismos que siembra la página
def vecinos(h):   # la sombra de lo que siembra la página
    az = np.random.default_rng(8)
    with h.en(0, 0, 0, GIRO):
        arriates(h, True)
        for x, y, al in ARBOLES:
            h.torno([(.16, 0), (.12, al * .6)], 'tronco_tp', x, y, 0, n=5); r = al * .4
            for k in range(9): a = 2.4 * k; q = r * .62 * (k / 8) ** .5; h.bulto(x + q * cos(a), y + q * sin(a), al * (.72 + .1 * az.random()), r * .42, r * .42, r * .26, 'hverde_tp', 7, 4)
    inclina(h)
# lo que la página ya no dibuja aquí (SOBRAN de web/guadalajara-3d.js): lonas de un día de tianguis, casas y árboles que ahora son modelo. Tampoco da sombra
SOBRAN = [[11053.8, -4954, 11102, -4966.6, 11106.8, -4938.2, 11099.2, -4936.4, 11060.5, -4927], [11104.5, -4884.8, 11115.7, -4886.7, 11118.4, -4880, 11138.3, -4885.3, 11138.2, -4893.9, 11142.9, -4893.9, 11132.4, -4929.3, 11132.7, -4931.1, 11129.1, -4930.2, 11125.6, -4942.8, 11106.8, -4938.2, 11099.2, -4936.4, 11102.9, -4916, 11098.7, -4913.8], [11147.1, -4934.6, 11156.6, -4896.8, 11199.5, -4907.7, 11188, -4944.6], [11098.1, -4968.5, 11118.6, -4973.8, 11112.5, -4997.1, 11092, -4991.7], [11121.9, -4986.5, 11151.6, -4994.2, 11150, -5000.2, 11120.3, -4992.5], [11188.3, -4984.1, 11238, -4993.1, 11239.5, -4984.5, 11230.3, -4982.1, 11234.4, -4959.6, 11232.1, -4943.8, 11234.6, -4930, 11233.4, -4914, 11201.9, -4908.4], [11145.7, -4979.3, 11187.1, -4990, 11175.6, -5034.2, 11134.2, -5023.4], [11120.4, -4976.4, 11187.2, -4993.8, 11209.9, -4906.7, 11143.1, -4889.3]]
def sobra(x, y): return any(_dentro(list(zip(q[::2], q[1::2])), x, y) for q in SOBRAN)
# el terreno pintado se aparta del plano de casas_t.py: cuántos centímetros, cada 6 m, desde 36 m al poniente y 48 al sur del centro (medido en la página con C.altura)
ALT = np.array([[26,24,21,23,27,31,34,38,35,29,23,16,10,3,-5,-13],[25,22,20,17,20,23,27,30,33,31,24,18,12,6,-1,-9],[24,21,18,16,13,16,20,23,26,29,26,20,14,8,2,-5],[23,20,17,15,12,10,12,16,19,22,25,22,16,10,4,-2],[24,19,16,13,11,8,6,8,11,14,17,20,17,11,5,0],[25,20,15,12,10,7,5,2,4,7,10,13,16,14,8,2],[26,21,16,11,8,6,3,1,0,3,6,8,11,14,12,6],[27,22,17,12,7,4,2,-1,-1,-2,1,4,7,10,13,10],[28,23,18,13,7,3,0,-3,-3,-3,-3,-1,2,5,8,11],[23,24,19,13,8,3,-2,-4,-4,-5,-5,-5,-3,0,3,6],[15,18,19,14,9,4,-1,-6,-6,-6,-6,-7,-7,-4,-2,1],[9,12,16,18,13,8,3,-2,-2,-3,-3,-3,-3,-1,2,5],[3,7,11,15,17,12,7,2,2,2,1,1,1,3,6,9],[-2,2,5,10,14,17,12,6,6,6,6,5,5,7,10,13],[-5,-4,0,4,9,14,16,11,10,10,10,9,9,11,14,17]]) / 100.
def desnivel(dx, dy):
    u, v = min(max((dx + 36) / 6, 0), 14.999), min(max((dy + 48) / 6, 0), 13.999); i, j = int(u), int(v); u -= i; v -= j
    return ct.desnivel(dx, dy) + float((ALT[j, i] * (1 - u) + ALT[j, i + 1] * u) * (1 - v) + (ALT[j + 1, i] * (1 - u) + ALT[j + 1, i + 1] * u) * v)
def inclina(h): h.P = [(x, y, z + desnivel(x, y)) for x, y, z in h.P]
def suelo(s): ct.ladera(s, 'plaza_tp')
_m = materiales
def materiales(mt): _m(mt); mt.liso('mancha_tp', '#cfc9ba', '#b7af9d', mancha=.6, sucio=.7, veta=.5, bump=0); mt.liso('hoja_tp', '#5b8a3c', '#4a7631', grano=.2, bump=0); mt.liso('tronco_tp', '#7a6450', '#665241', mancha=.3, veta=.5, bump=.12); mt.liso('encalado_tp', '#efece2', '#dcd6c8', mancha=.2, sucio=.7); mt.liso('flor_tp', '#b0387c', '#d2609c', grano=.4, bump=0); mt.pasto('cesped_tp', '#4a6b34', '#6c8646'); mt.losas('plaza_tp', '#b3a38b', '#a4947d', '#7f715f', .6, .6, .018, .1, giro=radians(GIRO)); mt.liso('sombra_tp', '#3a3530', '#2c2824', bump=0); mt.losas('plaza2_tp', '#a5957e', '#978772', '#756756', .6, .6, .018, .1, giro=radians(GIRO)); mt.losas('plaza3_tp', '#bfb099', '#b0a08a', '#8a7b68', .6, .6, .018, .1, giro=radians(GIRO)); mt.losas('franja_tp', '#a08c76', '#94806b', '#7f6e5b', .3, .3, .02, giro=radians(GIRO))
def lejos(h):
    with h.en(0, 0, 0, GIRO):
        with h.en(*KIO): h.prisma(octa(4.1), -1, ZK, 'adoque_tp'); h.torno([(5.2, 5.6), (1.2, 7.4), (.05, 8.4)], 'claro_tp', n=8, suave=False, g=22.5); [h.caja(x - .27, y - .27, ZK, x + .27, y + .27, 5.6, 'adoque_tp') for x, y in octa(3.72)]
        for p in AR: c = _chaflan(p); h.barrido(c, [(.16, 0), (.16, .5), (0, .5)], 'hverde_tp'); h.tapa(c, .5, 'cesped_tp')
        x, y = EST; h.caja(x - 1.1, y - 1.1, -1, x + 1.1, y + 1.1, ZE, 'braza_tp'); h.tubo([(x + .2, y + .5, ZE), (x, y + .2, ZE + 1.5), (x, y - .2, ZE + 2.5)], [.5, .35, .2], 'bronce_tp', 5); h.tubo([(x + .3, y + .9, ZE), (x - .3, y - 1., ZE + 3.8)], .05, 'bronce_tp', 4)
CUADRO = 2.5

def suelo_tonala(e):
    """El piso de la plaza, de Hidalgo y de la cuadra de Benito Juárez, y las lajas del atrio del Santuario."""
    import santuario as sa
    s, (PX, PY) = e['s'], e['centro']
    with s.en(CENTRO[0] - PX, CENTRO[1] - PY, 0, GIRO):
        s.tapa(rect(-24.5, -35.6, 47.6, 14.8), .09, 'plaza_tp'); s.tapa(rect(-25.5, 14., -4.2, 58.), .09, 'plaza_tp')
        az = np.random.default_rng(8)   # reposiciones y paso gastado: el tono cambia cada 5 a 15 m
        for _ in range(46):
            x, y, l, w = .6 * round(az.uniform(-24, 44) / .6), .6 * round(az.uniform(-34, 54) / .6), .6 * az.integers(3, 15), .6 * az.integers(3, 10); x1, y1 = min(x + l, 47.4 if y < 14 else -4.8), min(y + w, 14.4 if x > -5 else 57.6)
            if x1 > x and y1 > y: s.tapa(rect(x, y, x1, y1), .092 + .0001 * _, ('plaza2_tp', 'plaza3_tp')[_ % 2])
        for x, y in ((-16., -20.), (9., -23.1), (28., -23.1), (43.6, -10.), (-8., 13.4), (14.4, 13.2), (-18., 30.), (-18., 46.)): s.tapa(rect(x - .45, y - .22, x + .45, y + .22), .12, 'sombra_tp'); [s.tapa(rect(x - .4 + .13 * k, y - .18, x - .33 + .13 * k, y + .18), .125, 'franja_tp') for k in range(7)]
        for y in (-34.2, -23.6): s.tapa(rect(-24.5, y - .3, 47.6, y + .3), .1, 'franja_tp')
        for x in np.arange(-22., 47., 5.8): s.tapa(rect(x - .15, -33.9, x + .15, -23.9), .1, 'franja_tp')
        for x in (-23.4, -12.6): s.tapa(rect(x - .3, 15., x + .3, 58.), .1, 'franja_tp')
        for y in np.arange(18., 58., 5.8): s.tapa(rect(-23.1, y - .15, -12.9, y + .15), .1, 'franja_tp')
        for r0, r1, (x, y) in ((5.6, 6.2, KIO), (3.1, 3.6, EST)): s.barrido(circulo(x, y, r0, 32), [(0, .1), (r1 - r0, .1)], 'franja_tp')
    with s.en(sa.CENTRO[0] - PX, sa.CENTRO[1] - PY, 0, sa.GIRO):
        s.tapa([(-11.9, 12.6), (-12.5, -6.4), (-9.6, -13.6), (-4.2, -18.4), (11., -18.4), (17., -10.), (17., 1.), (6., 1.), (-6., 1.), (-6., 12.6)], .11, 'gris_piso_sc')
        for q in ([(-1.5, -18.), (1.7, -18.), (1.3, -9.), (1.6, .8), (-1.6, .8), (-2., -7.)], [(3., -14.), (9., -15.), (13., -9.), (11., -5.), (5., -8.)], [(-11., -4.), (-7., -6.), (-6.4, 2.), (-7.4, 11.), (-11.4, 11.)]): s.tapa(q, .115, 'gris2_sc')
suelo_tonala.lamparas = []
