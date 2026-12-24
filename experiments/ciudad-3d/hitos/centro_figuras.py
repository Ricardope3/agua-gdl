"""Las mujeres de fierro que hacen de columna en el quiosco de la Plaza de Armas, con volúmenes (escultura.py), dibujadas a mano mirando fotos de Wikimedia Commons.
Cada una en su marco: x a la derecha de quien la ve desde afuera, y hacia adentro del quiosco, z desde la punta del paño. Las caras son inventadas. El resultado se guarda en la carpeta de trabajo y se rehace si cambia el código."""
import hashlib, inspect
from math import cos, sin, pi, radians
from pathlib import Path
import numpy as np
from escultura import Vol, suave
from zapopan_figuras import Cabeza, brazo, tela, anillo, A

def _mujer(mira=0, lado=0, hebra=1):
    """El cuerpo, el paño anudado y la cabeza; las poses le ponen los brazos."""
    v = Vol((-.42, -.34, -.02), (.42, .30, 1.74), .0108); m = hebra
    v.tubo([(.010 * m, .0, .30), (.020 * m, -.004, .46), (.018 * m, -.008, .57), (.004 * m, -.004, .72), (-.006 * m, -.010, .87), (-.004 * m, -.004, 1.02), (0, .012, 1.13)], (.138, .156, .150, .108, .124, .138, .090), .04, n=(0, 1, 0), chato=1.30)
    v.bola((.014 * m, -.060, .640), (.094, .060, .098), .05); [v.bola((q * .062, -.088, .955), (.055, .046, .054), .026) for q in (-1, 1)]; v.bola((.010 * m, -.124, .690), .010, .008, -1); v.tubo([(0, -.122, .92), (.004, -.112, .74)], .007, .016, -1)
    v.tubo([(-.150, .012, 1.105), (0, .010, 1.140), (.150, .012, 1.105)], (.048, .056, .048), .035); v.tubo([(0, .012, 1.12), (0, -.004, 1.27)], (.052, .044), .03)
    # el paño: la tela que baja pegada al fuste y, encima, los pliegues que rodean la cadera y se juntan en el nudo
    v.tubo([(.0, .0, .16), (.006 * m, .0, .26), (.014 * m, .0, .38), (.018 * m, .0, .49)], (.150, .168, .176, .166), .02, n=(0, 1, 0), chato=1.14); x = .112 * m
    for i, (z0, caida, R, g) in enumerate(((.545, .012, .164, .024), (.505, .030, .172, .026), (.455, .052, .176, .027), (.395, .074, .176, .027), (.325, .090, .172, .026), (.250, .094, .166, .024), (.185, .080, .158, .020))):
        P = []
        for k in range(11): u = k / 10; a = radians(-205 + 150 * u) if m > 0 else radians(25 - 150 * u); f = 1 - .10 * u; P.append((.016 * m + R * f * cos(a), R * .86 * f * sin(a) - .012 * u, z0 + (.488 - z0) * u ** 1.5 - caida * sin(pi * u)))
        v.tubo(suave(P, 2), g, .009)
    v.tubo([(.016 * m + .168 * cos(a), .146 * sin(a), .500 + .030 * cos(2 * a)) for a in np.linspace(radians(-55), radians(155), 9)] if m > 0 else [(.016 * m + .168 * cos(a), .146 * sin(a), .500 + .030 * cos(2 * a)) for a in np.linspace(radians(235), radians(25), 9)], .036, .012); v.tubo([(.016 * m + .160 * cos(a), .140 * sin(a), .400) for a in np.linspace(0, pi, 8)], .040, .02)
    tela(v, [(x - .045 * m, -.150, .505), (x, -.188, .470), (x + .012 * m, -.180, .34), (x - .010 * m, -.172, .19), (x - .004 * m, -.168, .02)], (.030, .046, .042, .036, .014), 5, .009); tela(v, [(x + .01 * m, -.178, .48), (x + .052 * m, -.162, .38), (x + .050 * m, -.146, .22)], (.030, .032, .010), 4, .009); v.bola((x, -.192, .490), (.044, .036, .038), .010); v.bola((x + .044 * m, -.176, .520), (.034, .028, .026), .010)
    o = Cabeza(v, (.0, -.022, 1.395), mira, lado, .86); o.cara((0, .004, 1.24)); o.b((0, .026, .060), (.104, .124, .108), .012); o.b((0, .146, .020), (.062, .054, .058), .018)
    for i in range(7): a = -2.35 + 4.7 * i / 6; o.b((.112 * sin(a), .012 - .128 * cos(a), .078 + .016 * (i % 2)), (.030, .030, .030), .007)   # los rizos alrededor de la frente
    [o.b((q * (.104 - .010 * i), .010 + .030 * i, .040 - .046 * i), (.028, .034, .032), .008) for q in (-1, 1) for i in range(3)]; return v, o
def _mano(v, c, r=.030): v.bola(c, (r, r * .85, r * 1.05), .016)
def _velo(v, P, q, r=.020):   # un paño inflado: va por la orilla P y se recoge en q
    P = np.array(suave(P, 3)); q = np.array(q, float); v.lienzo([np.array((q + (a - q) * f0, q + (b - q) * f1, q + (a - q) * f1)) for a, b in zip(P, P[1:]) for f0, f1 in ((.0, 1.),)], r * .7, .010); v.tubo(P, r, .010); [v.tubo([q + (P[i] - q) * s + (0, .022 * sin(pi * s), 0) for s in np.linspace(.15, 1, 6)], r * .8, .012) for i in range(1, len(P) - 1, 3)]

def siringa():   # un brazo en alto con el velo; la otra mano, con la flauta de carrizos, en la cadera
    v, o = _mujer(-8, 4); brazo(v, (-.158, .005, 1.115), (-.222, -.030, 1.385), (-.050, -.062, 1.600), .042, .02); _mano(v, (.020, -.070, 1.612)); _velo(v, [(.040, -.060, 1.618), (.170, -.020, 1.580), (.268, .030, 1.440), (.265, .070, 1.270), (.190, .085, 1.110), (.110, .085, 1.040)], (.075, .080, 1.260))
    brazo(v, (.158, .005, 1.110), (.262, -.020, .850), (.150, -.160, .640), .040, .02); _mano(v, (.112, -.180, .622)); [v.tubo([(-.050 + .026 * i, -.196, .668), (-.050 + .026 * i, -.190, .600 - .013 * i)], .014, .003) for i in range(7)]; return v, 1500
def pandero():   # una mano sobre la cabeza; la otra baja con el pandero
    v, o = _mujer(16, 5); brazo(v, (.158, .005, 1.115), (.275, -.010, 1.345), (.085, -.020, 1.585), .042, .02); _mano(v, (.022, -.030, 1.602)); _velo(v, [(.060, .010, 1.605), (.220, .050, 1.540), (.330, .060, 1.390), (.300, .085, 1.200), (.170, .095, 1.050)], (.080, .085, 1.240)); brazo(v, (-.158, .000, 1.110), (-.150, -.130, .875), (.075, -.205, .660), .040, .02); _mano(v, (.118, -.214, .625))
    c, u, w = A(.200, -.225, .545), A(.86, .30, .42), A(-.34, .02, .94); u /= np.linalg.norm(u); w = w - u * (w @ u); w /= np.linalg.norm(w); P = [c + u * .112 * cos(t) + w * .112 * sin(t) for t in np.linspace(0, 2 * pi, 22)]; v.tubo(P, .017, .006); return v, 1500
def velo():   # los dos brazos alrededor de la cabeza y un paño que cruza el pecho
    v, o = _mujer(-14, -6, -1)
    for q in (-1, 1): brazo(v, (q * .156, .005, 1.115), (q * .280, -.010, 1.350), (q * .100, .010, 1.575), .042, .02); _mano(v, (q * .052, .006, 1.600))
    tela(v, [(-.150, -.060, 1.120), (-.085, -.146, 1.030), (.010, -.158, .930), (.105, -.128, .800), (.158, -.050, .680)], (.030, .042, .044, .040, .030), 4, .012); _velo(v, [(-.060, .030, 1.610), (-.200, .050, 1.560), (-.320, .050, 1.400), (-.315, .080, 1.210), (-.215, .090, 1.040), (-.120, .090, .960)], (-.080, .085, 1.230)); return v, 1500
def cantaro():   # la mano en la cadera, con el codo afuera; la otra sostiene un cántaro junto al hombro
    v, o = _mujer(-18, -4); brazo(v, (-.158, .005, 1.110), (-.298, .015, .870), (-.168, -.105, .640), .041, .02); _mano(v, (-.130, -.128, .622)); brazo(v, (.158, .002, 1.112), (.262, -.075, .905), (.190, -.150, 1.105), .040, .02); _mano(v, (.170, -.165, 1.140))
    c = A(.215, -.080, 1.245); v.tubo([c + (0, 0, -.080), c + (0, 0, -.030), c + (0, 0, .040), c + (0, 0, .085), c + (0, 0, .115)], (.034, .070, .074, .034, .048), .008); tela(v, [(.150, -.040, 1.130), (.080, -.140, 1.020), (-.030, -.152, .900), (-.130, -.100, .770)], (.026, .036, .038, .024), 4, .012); return v, 1500

PIEZAS = dict(siringa=siringa, pandero=pandero, velo=velo, cantaro=cantaro)
def piezas(donde, cuales=None):
    """{nombre: (puntos, triángulos, normales)}, cada una en su marco."""
    r = {}; base = ''.join(inspect.getsource(f) for f in (_mujer, _mano, Cabeza, brazo, tela, anillo)) + (Path(__file__).parent / 'escultura.py').read_text(encoding='utf-8')
    for n in cuales or PIEZAS:
        clave = hashlib.sha1((inspect.getsource(PIEZAS[n]) + base).encode()).hexdigest(); a = Path(donde) / f'centro-{n}.npz'
        if a.exists():
            z = np.load(a)
            if str(z['clave']) == clave: r[n] = tuple(z[str(i)] for i in range(3)); continue
        v, k = PIEZAS[n](); r[n] = v.malla(k); np.savez(a, clave=clave, **{str(i): x for i, x in enumerate(r[n])})
    return r
