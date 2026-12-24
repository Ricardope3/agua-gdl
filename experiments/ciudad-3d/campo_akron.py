"""El campo alrededor del Estadio Akron: la tierra seca, el matorral, los terrenos segados, las brechas, la ciclopista roja y los árboles.  python3 estacionamientos.py akron lo escribe en web/capas-3d/autos.gz
Todo está medido a ojo sobre la imagen de satélite de Esri (World Imagery), en puntos de seis recortes; cada recorte dice dónde empieza y cuántos metros mide un punto. Los caminos son los de la página (web/ciudad), que caen encima de los del satélite.
REALES son los árboles que se ven uno por uno. Los de las hileras son dibujo: en el satélite hay uno chico cada 6 a 10 m a la orilla de cada camino, y así van, con el lugar de cada uno al azar; igual las matas del matorral y los huizaches sueltos."""
import json, math
from pathlib import Path
import numpy as np
import simis as S

rec = lambda x, y, k: lambda *p: [(x + k * a, y - k * b) for a, b in p]
sat, nw, n, e, s, an = rec(-13100, 2288, 1.5), rec(-12800, 2305, .6), rec(-12150, 2305, .6), rec(-11750, 1525, .6), rec(-12150, 975, .6), rec(-12150, 1480, .4)
CENTRO = np.array([-11876.5, 1188.5])

# el terreno alrededor del cerrito, de camino a camino: ahí el suelo y los árboles son de aquí
RUEDO = an((72, 120), (140, 118), (200, 128), (262, 118), (330, 112), (420, 122), (520, 140), (620, 128), (700, 118), (800, 118), (900, 135), (1000, 138), (1100, 128), (1190, 112), (1196, 150), (1172, 212), (1160, 300), (1152, 430), (1158, 560), (1186, 700), (1190, 860), (1170, 960), (1108, 1100), (1012, 1212), (962, 1250), (760, 1248), (560, 1232), (480, 1205), (352, 1140), (262, 1100), (140, 1085), (96, 1075), (80, 900), (72, 500))
# qué, polígono. 0 segado (hileras de poniente a oriente), 1 tierra pelona, 2 arado, 3 matorral tupido, 4 matorral ralo
SUELOS = [(0, [(-12435.8, 1829.8), (-12380, 1834), (-12320, 1835.8), (-12224, 1844.2), (-12140, 1840), (-12065, 1838.2), (-12072.2, 1741), (-12080, 1654), (-12129.2, 1649.2), (-12129.2, 1595.8), (-12224, 1585), (-12290, 1579), (-12344, 1552), (-12386, 1519), (-12440, 1465), (-12462.5, 1448), (-12477.5, 1373), (-12477.5, 1253), (-12650, 1215.5), (-12707, 1220), (-12740, 1328), (-12758, 1380.5), (-12665, 1391), (-12575, 1470.5), (-12551, 1583), (-12545, 1640), (-12464, 1646), (-12446, 1654), (-12446, 1765)]),
    (1, [(-12707, 1220), (-12650, 1220), (-12480, 1268), (-12480, 1088), (-12597, 1046), (-12608, 1103), (-12687, 1148)]), (2, [(-12500, 2050), (-12407, 1933), (-12410, 1927), (-12536, 1831), (-12569, 1882), (-12593, 1878), (-12605, 1915), (-12632, 1903), (-12643, 1936)]),
    (0, [(-11405, 1695.5), (-11150, 1698.5), (-11145.5, 1425), (-11480, 1421), (-11450, 1478), (-11423, 1568)]), (1, sat((770, 895), (878, 900), (872, 926), (770, 930))), (1, [(-11642, 1130), (-11600, 1150), (-11606, 1060), (-11640, 985), (-11712, 925), (-11720, 950), (-11680, 1010), (-11650, 1060)]),
    (3, sat((1185, 228), (1255, 225), (1250, 290), (1185, 330), (1150, 332), (1122, 400), (1100, 470), (1085, 570), (1040, 592), (1020, 640), (1020, 745), (1105, 770), (1112, 830), (1122, 900), (990, 906), (930, 912), (985, 830), (1000, 760), (985, 690), (980, 600), (1000, 510), (1062, 400), (1130, 312), (1182, 252))),
    (3, n((515, 612), (600, 602), (700, 640), (690, 760), (640, 900), (590, 1060), (522, 1068))), (3, sat((535, 882), (600, 866), (690, 884), (742, 914), (700, 940), (560, 950), (528, 916))), (4, sat((905, 922), (1105, 912), (1068, 1085), (1190, 1122), (1238, 1100), (1212, 1220), (1090, 1250), (1000, 1366), (880, 1428), (872, 1392), (896, 1100))),
    (4, sat((697, 942), (872, 932), (864, 1238), (690, 1228))), (4, sat((300, 830), (415, 820), (470, 840), (532, 900), (520, 945), (320, 960)))]
# medio ancho, clase (0 tierra, 1 ladrillo rojo, 2 vereda), puntos
BRECHAS = [(1.8, 0, nw((650, 560), (740, 558), (820, 562), (860, 530), (920, 470), (935, 415), (970, 345), (1000, 315), (1080, 270), (1120, 210), (1165, 150), (1200, 100), (1240, 75))), (2, 0, nw((1243, 0), (1246, 75), (1250, 300), (1256, 560), (1258, 700), (1245, 770), (1225, 790), (1210, 940), (1197, 1085))),
    (1.8, 0, n((180, 625), (215, 598), (300, 588), (375, 588), (410, 603), (515, 608), (512, 800), (510, 960), (522, 1085))), (1.8, 0, n((205, 700), (175, 850), (180, 1000), (200, 1065), (330, 1075))), (2, 0, nw((690, 0), (760, 80), (830, 170), (890, 265), (935, 350), (960, 440), (980, 530), (1030, 610), (1075, 670), (1085, 692), (1160, 702))),
    (1.6, 0, nw((575, 325), (700, 312), (800, 297), (890, 278))), (.9, 2, nw((870, 300), (865, 390), (830, 460), (800, 540), (765, 610), (740, 680))), (1.4, 0, s((815, 910), (825, 1000), (830, 1120), (865, 1160), (880, 1220), (870, 1255))), (1.5, 0, nw((0, 960), (45, 900), (50, 840), (40, 800), (130, 765))), (1.5, 0, nw((0, 1045), (60, 1080), (140, 1095), (180, 1130), (185, 1170))),
    (1.3, 1, an((108, 0), (112, 60), (138, 122), (176, 158), (215, 166), (262, 150), (330, 124), (352, 122))), (1.2, 1, an((352, 176), (440, 184), (520, 176), (610, 152), (700, 132), (780, 130))), (1.5, 1, an((104, 330), (102, 400), (112, 470), (128, 520), (134, 560))), (1.6, 1, an((180, 556), (182, 620), (176, 676), (160, 720)))]
# árboles que se ven uno por uno en anillo: punto, y radio de la copa en puntos de .4 m
REALES = [(240,183,14),(297,180,16),(265,187,9),(343,250,11),(383,220,10),(409,208,10),(427,246,6),(342,280,10),(323,272,5),(188,250,13),(218,258,10),(233,270,9),(190,292,13),(209,279,11),(219,340,12),(260,373,9),(393,318,7),(413,322,5),(453,322,7),(473,320,9),(430,318,5),(543,200,10),(578,253,11),(600,250,10),(565,275,8),(651,283,35),(673,228,9),(380,373,9),(423,375,8),(440,382,8),(410,395,9),(380,423,10),(573,320,9),(757,173,9),(745,249,14),(818,212,10),(855,211,10),(920,322,17),(970,375,8),(975,123,9),(1005,553,10),(1042,497,16),(1078,540,20),(1073,595,14),(1048,625,10),(1038,668,16),(1125,660,18),(1152,700,12),(1155,748,18),(1143,853,14),(1160,830,8),(1083,1003,14),(1055,1025,18),(990,1028,14),(835,1137,10),(868,1125,9),(745,1150,16),(742,1195,14),(757,1218,12),(783,1195,12),(807,1215,11),(852,1213,12),(887,1213,7),(915,1218,9),(972,1182,7),(1023,1085,8),(488,1130,13),(443,1094,11),(353,1092,17),(303,1097,24),(393,1120,7),(95,1095,12),(172,1113,6),(293,1210,18),(213,977,30),(270,1003,18),(300,1018,13),(310,630,13),(213,655,10),(296,652,6),(343,665,8),(278,745,11),(215,710,5),(117,155,8),(153,112,7),(185,125,9),(425,118,9),(545,115,7),(115,292,8),(105,312,10),(128,242,6),(110,525,10),(113,610,11),(10,895,14),(48,935,12),(15,970,15),(1280,228,8),(1277,268,8),(1272,300,8),(1268,335,7),(1268,395,5),(1266,428,8),(1267,519,10),(1271,575,8),(1298,737,10),(1301,777,8),(1293,893,8),(1110,1238,12),(1096,1262,8),(1088,1280,7),(932,1388,10),(1180,1372,16),(1038,1435,9)]
# jardineras secas con su orilla de piedra, y la zanja que cruza el terreno (medio ancho, clase 3)
CAMAS = [an(*p) for p in (((247, 208), (262, 203), (276, 222), (272, 240), (256, 236)), ((470, 202), (520, 200), (522, 212), (500, 222), (468, 216)), ((500, 232), (540, 215), (600, 208), (672, 212), (680, 222), (620, 226), (560, 232), (505, 242)), ((215, 300), (240, 287), (272, 300), (290, 330), (322, 335), (318, 352), (290, 372), (262, 358), (240, 362), (225, 345), (240, 325)),
    ((895, 365), (905, 366), (935, 398), (968, 440), (960, 446), (925, 415)), ((985, 475), (995, 470), (1010, 520), (1012, 545), (1000, 545), (988, 510)), ((1090, 680), (1104, 680), (1108, 700), (1098, 740), (1088, 760), (1080, 750), (1086, 720)), ((1010, 890), (1022, 892), (1015, 925), (985, 965), (965, 990), (958, 980), (990, 950)), ((800, 1100), (870, 1075), (875, 1082), (840, 1105), (805, 1110)),
    ((260, 815), (275, 815), (300, 850), (330, 880), (358, 885), (355, 895), (320, 895), (285, 870)), ((270, 920), (300, 925), (345, 960), (378, 990), (370, 998), (320, 970), (280, 945)), ((250, 672), (264, 675), (270, 700), (262, 712), (250, 700)), ((960, 1160), (1000, 1125), (1040, 1112), (1045, 1122), (1005, 1150), (975, 1180)))]
BRECHAS += [(.6, 3, an(*p)) for p in (((372, 310), (395, 290), (440, 270), (520, 252), (560, 235), (620, 228), (700, 235), (745, 250), (790, 268)), ((1140, 765), (1110, 820), (1085, 880)), ((1062, 930), (1050, 980), (1010, 1060), (960, 1130), (900, 1190), (860, 1192), (790, 1165), (765, 1150)), ((262, 612), (250, 660), (248, 720), (248, 780)), ((240, 818), (262, 860), (330, 930), (395, 985)))]
HUERTO = an((912, 196), (1010, 196), (1150, 290), (1000, 392), (912, 260))

ANCHO = [1.1, .9, 1.2, 2.5, 1.8, 2, 4.4, 3.6, 5.25, 5.4, 5.55, 5.7]
def losa(i, j):
    """Líneas (clase, puntos) y polígonos de uso (clase, puntos) de una losa, todos los que dibuja la página."""
    b = S.lee(S.W / f'c{i}-{j}.gz')
    if not b: return [], []
    X, Y = S.esquina(i, j); nl, np_, nr, nq = np.frombuffer(b, '<u4', 4).tolist(); d = np.frombuffer(b, 'u1'); o = 16; cl = d[o:o + nl].tolist(); us = d[o + nl:o + nl + nr].tolist(); o += nl + nr; m = nl + nr; cu = (d[o:o + m].astype(int) | d[o + m:o + 2 * m].astype(int) << 8).tolist(); o += 2 * m; V = []
    for q in (np_, np_, nq, nq): v = (d[o:o + q].astype(int) | d[o + q:o + 2 * q].astype(int) << 8).cumsum() & 65535; V.append(np.where(v > 32767, v - 65536, v) / 16); o += 2 * q
    def corta(c, n, x, y):
        p = 0
        for a, k in zip(c, n): yield a, np.stack([X + 1000 + x[p:p + k], Y - 1000 + y[p:p + k]], 1); p += k
    return list(corta(cl, cu[:nl], *V[:2])), list(corta(us, cu[nl:], *V[2:]))
area = lambda p: ((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) / 2
def cuenco(p, m=0): q = np.abs((np.atleast_2d(p) - CENTRO) / (119 + m, 133 + m)); return (q ** 2.8).sum(1) < 1   # el cerrito, con m metros de más

def planta(lotes, puestos, pasos):
    """Los árboles: [x, y, alto, especie, radio de la copa]. Ninguno cae en un camino, un lote, un edificio, un puesto, el agua ni una cancha."""
    r = np.random.default_rng(1188); K = [(i, j) for i in range(int((-13100 + S.OX - 645000) // 2000), int((-10900 + S.OX - 645000) // 2000) + 1) for j in range(int((2303000 - S.OY - 2288) // 2000), int((2303000 - S.OY - 88) // 2000) + 1)]
    lin, uso, casas = [], [], []
    for k in K: a, b = losa(*k); lin += a; uso += b; casas += [q for q, _, _ in S.edificios(*k)]
    cerca = lambda p: np.hypot(*(p.mean(0) - CENTRO)) < 1350
    T = [np.column_stack([p[:-1], p[1:], np.full(len(p) - 1, ANCHO[c] + (1.9 if 4 < c < 11 else 0) if c < 12 else 0)]) for c, p in lin if c < 12]; T += [np.column_stack([np.array(p)[:-1], np.array(p)[1:], np.full(len(p) - 1, 1.1)]) for p in pasos]; T += [np.column_stack([np.array(p)[:-1], np.array(p)[1:], np.full(len(p) - 1, w)]) for w, _, p in BRECHAS]; T = np.concatenate(T)
    T = T[(np.minimum(T[:, 0], T[:, 2]) > -13200) & (np.maximum(T[:, 0], T[:, 2]) < -10800)]
    malla = {}
    for k, (x0, y0, x1, y1, w) in enumerate(T):
        for i in range(int(min(x0, x1) - w - 3) // 20, int(max(x0, x1) + w + 3) // 20 + 1):
            for j in range(int(min(y0, y1) - w - 3) // 20, int(max(y0, y1) + w + 3) // 20 + 1): malla.setdefault((i, j), []).append(k)
    def camino(p):   # metros a la orilla del camino más cercano
        k = malla.get((int(p[0]) // 20, int(p[1]) // 20))
        if not k: return 9.
        t = T[k]; a, d = t[:, :2], t[:, 2:4] - t[:, :2]; u = np.clip(((p - a) * d).sum(1) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1); return float((np.hypot(*(p - a - u[:, None] * d).T) - t[:, 4]).min())
    duros = [np.array(p) for p in lotes] + [c for c in casas if cerca(c)] + [p for c, p in uso if c in (5, 6, 7, 8, 9) and area(p) > 0 and cerca(p)] + [np.array(HUERTO)]; cajas = np.array([[*p.min(0), *p.max(0)] for p in duros]); P0 = np.array([[q[1], q[2]] for q in puestos])
    sal, celdas = [], {}
    def pon(x, y, h, esp, copa, sep, orilla=.7):
        p = np.array([x, y])
        if camino(p) < orilla or cuenco(p, 5)[0] or np.hypot(*(P0 - p).T).min() < 5: return False
        for k in np.flatnonzero((cajas[:, 0] < x + 1.5) & (cajas[:, 2] > x - 1.5) & (cajas[:, 1] < y + 1.5) & (cajas[:, 3] > y - 1.5)):
            if S.dentro(p[None] + np.array([(0, 0), (1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2)]), duros[k]).any(): return False
        i, j = int(x) // 12, int(y) // 12
        for a in range(i - 1, i + 2):
            for b in range(j - 1, j + 2):
                for q in celdas.get((a, b), ()):
                    if math.hypot(q[0] - x, q[1] - y) < max(sep, .8 * (q[4] + copa)): return False
        q = [round(x, 1), round(y, 1), round(h, 1), esp, round(copa, 1)]; sal.append(q); celdas.setdefault((i, j), []).append(q); return True
    for a, b, c in REALES: x, y = an((a, b))[0]; c = max(1.6, c * .4); pon(x, y, 1.6 + 1.55 * c + .6 * r.random(), 'laurel' if c > 3.4 or r.random() < .5 else 'podado', c, 0, .2)
    n0 = len(sal)
    # a la orilla de cada terreno plantado del ruedo, por dentro
    for c, p in uso:
        if c != 2 or area(p) < 150 or np.hypot(*(p.mean(0) - CENTRO)) > 290: continue
        for k in range(len(p)):
            a, b = p[k], p[(k + 1) % len(p)]; L = np.hypot(*(b - a))
            if L < .5: continue
            t = (b - a) / L; q = np.array([-t[1], t[0]]); s = r.uniform(0, 7)
            while s < L: f = 1.5 + 1.1 * r.random(); x, y = a + t * s + q * f; h = r.uniform(3, 5); pon(x, y, h, 'podado' if r.random() < .62 else 'laurel', .28 * h + .3 * r.random(), 5.6, .5); s += r.uniform(6, 10)
    n1 = len(sal)
    # la banqueta de la avenida: cada 20 a 25 m, por fuera de la ciclopista
    for c, p in lin:
        if c != 2 or np.hypot(*(p.mean(0) - CENTRO)) > 900: continue
        d = np.hypot(*np.diff(p, axis=0).T); s = np.r_[0, d.cumsum()]; u = r.uniform(0, 20)
        while u < s[-1]:
            k = min(np.searchsorted(s, u, 'right') - 1, len(d) - 1); t = (p[k + 1] - p[k]) / max(d[k], 1e-6); o = p[k] + t * (u - s[k])
            if np.hypot(*(o - CENTRO)) < 1000:
                q = np.array([-t[1], t[0]]); lado = 1 if (q * (np.array([-11700, o[1]]) - o)).sum() > 0 else -1; x, y = o - q * lado * 2.6; h = r.uniform(4, 6.5); pon(x, y, h, 'laurel', .30 * h, 9, .4)
            u += r.uniform(20, 26)
    n2 = len(sal)
    # el matorral: matas en racimos y huizaches; en lo ralo, menos
    for clase, pol in SUELOS:
        if clase < 3: continue
        q = np.array(pol); A = abs(area(q)); lo, hi = q.min(0), q.max(0); k = int(A / (1050 if clase == 3 else 3600))
        for _ in range(k * 3):
            if k <= 0: break
            c = r.uniform(lo, hi)
            if not S.dentro(c[None], q)[0]: continue
            k -= 1; grande = r.random() < .55
            if grande: h = r.uniform(2.8, 5.4); pon(*c, h, 'pluma', .52 * h, 5, 1.2)
            for _ in range(r.integers(1, 5)): m = c + r.normal(0, 4.2, 2); h = r.uniform(2.05, 3.1); pon(*m, h, 'arbusto', .62 * h, 1.6, 1.)
    n3 = len(sal)
    # huizaches y matas sueltas en los llanos
    for _ in range(420):
        a, d = r.uniform(0, 2 * math.pi), 1050 * math.sqrt(r.uniform(.06, 1)); x, y = CENTRO + d * np.array([math.cos(a), math.sin(a)])
        if x < -12640 or x > -11215 or any(S.dentro(np.array([[x, y]]), np.array(p))[0] for c, p in SUELOS if c < 3) or r.random() < .45: continue
        h = r.uniform(2.4, 4.6); pon(x, y, h, 'pluma' if r.random() < .6 else 'arbusto', .5 * h, 14, 2.5)
    print('árboles del Akron: vistos', n0, 'hileras', n1 - n0, 'avenida', n2 - n1, 'matorral', n3 - n2, 'sueltos', len(sal) - n3); return sal
# calles de servicio de la página que en el satélite son de tierra: un punto de cada una
DE_TIERRA = [(-12118, 1646), (-12723, 1882), (-11612, 1074)]
def de_tierra():
    sal = []
    for q in DE_TIERRA:
        q = np.array(q, float); mejor = None
        for c, p in losa(int((q[0] + S.OX - 645000) // 2000), int((2303000 - S.OY - q[1]) // 2000))[0]:
            if c != 4: continue
            a, d = p[:-1], np.diff(p, axis=0); u = np.clip(((q - a) * d).sum(1) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1); m = np.hypot(*(q - a - u[:, None] * d).T).min()
            if mejor is None or m < mejor[0]: mejor = (m, p)
        print('brecha de la página a', round(float(mejor[0]), 1), 'm de', q.tolist()); sal.append((2.4, 0, mejor[1].tolist()))
    return sal
def datos(lotes, puestos, pasos):
    BRECHAS.extend(de_tierra())
    dm = lambda p: [round(v * 10) for q in p for v in (q[0] - CENTRO[0], q[1] - CENTRO[1])]; E = ['laurel', 'podado', 'pluma', 'arbusto']
    return dict(c=CENTRO.tolist(), ruedo=dm(RUEDO), suelos=[[c, dm(p)] for c, p in SUELOS] + [[5, dm(p)] for p in CAMAS], brechas=[[round(w * 10), c, dm(p)] for w, c, p in BRECHAS], arboles=[[round((q[0] - CENTRO[0]) * 10), round((q[1] - CENTRO[1]) * 10), round(q[2] * 10), E.index(q[3]), round(q[4] * 10)] for q in planta(lotes, puestos, pasos)])
