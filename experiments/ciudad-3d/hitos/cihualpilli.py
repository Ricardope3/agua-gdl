"""La figura de la Plaza Cihualpilli, esculpida con volúmenes (escultura.py). Sus articulaciones salen de dos fotos de Commons con las cámaras resueltas a la vez.
Unidad: el ancho de su losa. Marco: x a la derecha y hacia adentro, desde la esquina izquierda de la cara de la placa, z desde la losa."""
import hashlib
from pathlib import Path
import numpy as np
from escultura import Vol, suave, f4
ALTO = 1.8   # metros por unidad: sale de la altura del ojo de quien tomó las fotos y de la ropa colgada de atrás; puede errar un 15 por ciento
FOTO1, FOTO2 = ((-3.91, -2.24, .21), 59.49, 7.27, 1.71, 4943.4), ((3.74, -1.14, .15), -63.8, 8.85, -3.3, 3783.8)   # ojo, rumbo, cabeceo, giro, pixeles de lente, en fotos de 1920 x 2888
A = lambda *p: np.array(p, float)
un = lambda v: v / np.linalg.norm(v)
HL, HR = A(.823, .424, 1.05), A(.772, .652, .905); PEL, CIN, COS, PEC, NUC = A(.70, .43, .525), A(.69, .425, .655), A(.722, .458, .762), A(.75, .508, .885), A(.80, .56, 1.)
LAT = un(HL - HR); EJE = un(PEC - CIN); FR = un(np.cross(LAT, EJE)); FR = FR if FR[0] < 0 else -FR   # hacia su izquierda, a lo largo del torso y hacia su frente
CAB = A(.826, .606, 1.112); CF = un(A(-.62, -.62, .42)); CL = un(np.cross(A(0, 0, 1), CF)); CL = CL if CL[1] < 0 else -CL; CU = np.cross(CF, CL); CU = CU if CU[2] > 0 else -CU
L0, L1 = A(.672, 1.015, .0), A(.328, -.057, 2.095)   # la lanza

def cuerpo():
    v = Vol((-.02, -.2, -.01), (1.08, .98, 1.62), .0062); p = lambda c, l, e, f: c + LAT * l + EJE * e + FR * f
    # torso: pelvis, cintura, costillas y pecho
    v.tubo(suave([PEL, CIN, COS, PEC, PEC + EJE * .055], 4), (.118, .104, .104, .118, .105), .03, n=FR, chato=1.38); v.tubo([HR, PEC + EJE * .085, HL], (.044, .062, .05), .05); v.tubo([PEC + EJE * .08, NUC, CAB - CU * .03], (.055, .036, .036), .03)
    for s in (-1, 1): v.bola(p(PEC, s * .056, .012, .066), .04, .035); v.bola(p(PEL, s * .055, -.03, -.055), .074, .05); v.tubo([p(PEC, s * .03, .065, .055), p(PEC, s * .1, .08, .03)], .009, .02); v.bola(p(PEC, s * .07, .035, -.065), (.05, .05, .06), .04)
    v.tubo([p(PEL, 0, .05, .083), p(COS, 0, -.02, .078), p(COS, 0, .05, .08)], .006, .02, -1); v.tubo([p(PEL, 0, .02, -.1), p(CIN, 0, 0, -.08), p(PEC, 0, 0, -.09), p(PEC, 0, .07, -.07)], .008, .025, -1); v.bola(p(CIN, 0, -.045, .083), .008, .008, -1)
    for s in (-1, 1): v.tubo([p(COS, s * .02, .04, .078), p(COS, s * .085, -.03, .05)], .005, .016, -1)
    # brazo izquierdo, arriba, con la lanza; el derecho baja al escudo
    PU, MU, CO = A(.414, .262, 1.503), A(.44, .274, 1.437), A(.611, .304, 1.262); v.tubo(suave([HL, HL * .45 + CO * .55, CO, CO * .55 + MU * .45, MU], 4), (.05, .044, .034, .037, .023), .02); v.bola(HL, .05, .03)
    MR, CR, NR = A(.645, .858, .385), A(.79, .722, .6), A(.678, .828, .43); v.tubo(suave([HR, HR * .5 + CR * .5, CR, CR * .55 + NR * .45, NR], 4), (.048, .043, .033, .036, .022), .02); v.bola(HR, .048, .03)
    ej = un(L1 - L0)
    for m, c, r in ((PU, MU, 1), (MR, NR, -1)):   # manos cerradas en la lanza
        q = L0 + ej * ((m - L0) @ ej); w = un(q - c - ej * ((q - c) @ ej)); u = np.cross(ej, w); v.tubo([c, m, q - w * .012], (.022, .027, .024), .012)
        for k in range(4): o = q + ej * (.03 - .019 * k); v.tubo([o + u * .022 - w * .012, o + u * .02 + w * .014, o + w * .023, o - u * .02 + w * .012, o - u * .02 - w * .008], .0085, .006)
        v.tubo([q - w * .02 + ej * .03 - u * .015, q + ej * .045 + u * .008, q + ej * .035 + w * .016 + u * .012], .009, .008)
    # pierna de adelante (la derecha) y la que hinca (la izquierda)
    v.tubo(suave([A(.655, .45, .5), A(.52, .29, .5), A(.37, .1, .465), A(.262, -.02, .432)], 4), (.1, .092, .078, .06), .035); v.bola(A(.245, -.03, .425), (.052, .052, .054), .02); v.tubo(suave([A(.25, -.022, .41), A(.185, .08, .33), A(.172, .19, .225), A(.18, .25, .13), A(.19, .262, .06)], 4), (.05, .054, .04, .029, .033), .025)
    v.tubo(suave([A(.765, .4, .5), A(.82, .27, .38), A(.835, .15, .25), A(.812, .05, .1)], 4), (.105, .1, .085, .062), .035); v.bola(A(.806, .036, .07), (.055, .058, .062), .02); v.tubo(suave([A(.815, .05, .065), A(.83, .16, .082), A(.838, .26, .09), A(.857, .385, .09)], 4), (.054, .062, .054, .032), .02)
    # pies: el de adelante, plano; el de atrás, apoyado en los dedos
    v.tubo([A(.195, .268, .035), A(.155, .235, .05), A(.105, .2, .028)], (.032, .03, .024), .02); v.bola(A(.207, .28, .03), .03, .015)
    for k in range(5): e = (k - 2) * .0165; v.tubo([A(.115 + e * .58, .205 - e * .82, .022), A(.078 + e * .58 + abs(k - 1) * .003, .176 - e * .82 + abs(k - 1) * .002, .014)], (.013, .0125) if k else (.017, .017), .005)
    v.tubo([A(.857, .385, .09), A(.862, .455, .105), A(.876, .515, .055)], (.034, .036, .032), .02); v.tubo([A(.872, .5, .05), A(.888, .56, .022)], (.034, .024), .015, n=(0, 0, 1), chato=1.2)
    for k in range(5): e = (k - 2) * .0165; v.tubo([A(.884 + e, .555, .02), A(.892 + e, .592 - abs(k - 1) * .003, .013)], .0125, .005)
    # taparrabo: cinturón y dos paños
    a = np.linspace(0, 2 * np.pi, 40); c = PEL + EJE * .062; v.tubo([c + LAT * .124 * np.cos(t) + FR * .092 * np.sin(t) + EJE * .018 * np.cos(t) for t in a], .011, .006)
    g = lambda *q: [p(PEL, *x) for x in q]; f = g((-.05, .065, .09), (.055, .065, .09), (.03, -.05, .125), (-.03, -.05, .125), (.02, -.12, .1), (-.025, -.12, .1)); v.lienzo([(f[0], f[1], f[2]), (f[0], f[2], f[3]), (f[3], f[2], f[4]), (f[3], f[4], f[5])], .008, .015)
    f = g((-.085, .06, -.08), (.095, .06, -.085), (.075, -.06, -.155), (-.06, -.06, -.15), (.055, -.165, -.165), (-.045, -.165, -.16)); v.lienzo([(f[0], f[1], f[2]), (f[0], f[2], f[3]), (f[3], f[2], f[4]), (f[3], f[4], f[5])], .008, .01)
    for q, r in (((HL * .62 + CO * .38), CO - HL), (HR * .52 + CR * .48, CR - HR)):   # brazaletes
        r = un(r); u = un(np.cross(r, A(.3, .2, 1))); w = np.cross(r, u)
        for d in (-.016, 0, .016): v.tubo([q + r * d + (u * np.cos(t) + w * np.sin(t)) * .046 for t in np.linspace(0, 2 * np.pi, 16)], .0065, .003)
    for c, r, R in ((A(.176, .235, .165), un(A(.0, .4, -.9)), .036), (A(.852, .36, .09), un(A(.12, 1, 0)), .04)):   # cascabeles de los tobillos
        u = un(np.cross(r, A(.2, .1, 1) if abs(r[2]) < .7 else A(1, 0, 0))); w = np.cross(r, u); v.tubo([c + (u * np.cos(t) + w * np.sin(t)) * R for t in np.linspace(0, 2 * np.pi, 16)], .007, .003)
        for t in np.linspace(0, 2 * np.pi, 11)[:-1]: d = u * np.cos(t) + w * np.sin(t); v.tubo([c + d * R, c + d * (R + .008) + r * .022], (.006, .009), .003)
    # collar de plumas abierto sobre el pecho
    c = PEC + EJE * .1 + FR * .02
    for k, t in enumerate(np.linspace(-1.35, 1.35, 15)): d = LAT * np.sin(t) - EJE * np.cos(t); q = c + d * .05 + FR * .058 * np.cos(t); v.tubo([q, c + d * .118 + FR * (.078 * np.cos(t * .8) + .012)], (.008, .0125), .003)
    v.tubo([c + (LAT * np.sin(t) - EJE * np.cos(t)) * .05 + FR * .06 * np.cos(t) for t in np.linspace(-1.5, 1.5, 12)], .009, .004)
    return v

def cabeza():
    v = Vol(CAB - .24, CAB + .24, .0036); p = lambda f, l, u: CAB + CF * f + CL * l + CU * u
    v.tubo([p(-.014, 0, .02), p(.008, 0, .012)], (.066, .058), .02); v.tubo([p(.022, 0, .01), p(.03, 0, -.045)], (.046, .028), .025); v.tubo([p(-.012, 0, -.04), p(-.03, 0, -.12)], (.036, .04), .02)
    v.tubo([p(.062, 0, .028), p(.082, 0, -.004)], (.007, .0105), .008); [v.bola(p(.074, s * .0095, -.006), .007, .006) for s in (-1, 1)]; v.tubo([p(.058, -.03, .036), p(.066, 0, .032), p(.058, .03, .036)], .007, .012)
    for s in (-1, 1): v.bola(p(.061, s * .024, .02), .011, .008, -1); v.bola(p(.053, s * .024, .02), (.0105, .0105, .008), .003); v.bola(p(.046, s * .034, -.008), .018, .02)
    v.tubo([p(.06, -.017, -.027), p(.07, 0, -.025), p(.06, .017, -.027)], .0062, .004); v.tubo([p(.058, -.015, -.037), p(.068, 0, -.038), p(.058, .015, -.037)], .0068, .004); v.bola(p(.057, 0, -.056), .014, .014)
    # pelo jalado hacia atrás, mechones a los lados, trenza y dos plumas
    v.tubo([p(-.02, 0, .035), p(-.045, 0, .01)], (.07, .062), .02)
    for s in (-1, 1):
        for k, (a, b) in enumerate(((.02, .062), (.0, .068), (-.022, .07), (-.045, .062))): v.tubo(suave([p(.03 - k * .024, s * .035, .07), p(a, s * b, .03), p(a - .012, s * (b + .004), -.04), p(a - .03, s * (b - .006), -.1 - .012 * k), p(a - .055, s * (b - .012), -.155)], 4), (.012, .014, .015, .013, .006), .007)
        v.tubo([p(.016, s * .073, -.03), p(.014, s * .078, -.075)], (.009, .011), .003)
    for k in range(6): v.tubo([p(-.02 - .018 * k, -.05 + .02 * k, .083), p(-.07, -.05 + .02 * k, .05), p(-.095, -.045 + .018 * k, -.02)], .009, .006)
    v.tubo(suave([p(-.07, 0, -.02), p(-.095, .02, -.09), p(-.09, .03, -.16), p(-.1, .03, -.22)], 5), (.024, .02, .017, .01), .01)
    a = np.linspace(0, 2 * np.pi, 30); v.tubo([p(-.012 + .072 * np.cos(t), .07 * np.sin(t), .05 - .03 * np.cos(t + np.pi)) for t in a], .008, .004)
    for d in (0, .035): v.tubo(suave([p(-.075, d - .015, .025), p(-.13, d - .02, .055), p(-.19, d - .03, .035), p(-.225, d - .035, -.01)], 4), (.006, .015, .018, .006), .004, n=CU, chato=2.2)
    return v

def piezas(donde):
    clave = hashlib.sha1(Path(__file__).read_bytes() + (Path(__file__).parent / 'escultura.py').read_bytes()).hexdigest(); q = Path(donde) / 'cihualpilli.npz'
    if q.exists():
        z = np.load(q)
        if str(z['clave']) == clave: return {n: tuple(z[f'{n}{i}'] for i in range(3)) for n in ('cuerpo', 'cabeza')}
    c, k = cuerpo(), cabeza(); r = dict(cuerpo=c.malla(9000, sin=()), cabeza=k.malla(4600)); np.savez(q, clave=clave, **{f'{n}{i}': a for n, v in r.items() for i, a in enumerate(v)}); return r
