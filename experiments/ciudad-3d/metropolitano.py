#!/usr/bin/env python3
"""El Parque Metropolitano para /guadalajara-3d: escribe web/capas-3d/metropolitano.gz.

Lee metropolitano.json, que guarda lo medido: contornos y caminos de OpenStreetMap y, sobre
la foto aérea, cada copa de árbol, cada techo de asador y qué tan verde se ve el suelo por
cuadro de 10 m. Lo dibuja web/guadalajara-3d-metropolitano.js. Con --check solo compara.
"""
import gzip
import heapq
import json
import math
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SALE = AQUI.parents[1] / "web/capas-3d/metropolitano.gz"
CX, CY = -9540, 160
M = json.loads((AQUI / "metropolitano.json").read_text())
dm = lambda p: [round((p[0] - CX) * 10), round((p[1] - CY) * 10)]


def simple(p, e=.35):
    """Quita los puntos que se apartan menos de e metros (Douglas y Peucker)."""
    if len(p) < 3:
        return p
    (ax, ay), (bx, by) = p[0], p[-1]
    l = math.hypot(bx - ax, by - ay)
    d = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / l if l > .01 else math.hypot(x - ax, y - ay) for x, y in p]
    k = max(range(len(p)), key=d.__getitem__)
    return simple(p[:k + 1], e)[:-1] + simple(p[k:], e) if d[k] > e else [p[0], p[-1]]


def plano(p):
    return [v for q in simple(p) for v in dm(q)]


def dentro(x, y, p):
    si = False
    for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            si = not si
    return si


# qué camino es cada uno y su medio ancho en metros (medido en la foto: la ciclovía 4.6 m, los andadores 2.4)
def camino(t):
    h, s = t["highway"], t.get("surface", "")
    if h == "cycleway":
        return "c", 2.4
    if h == "service":
        return "s", 2.6
    if h == "pedestrian":
        return "p", 1.8
    return ("t", 1.0) if s in ("gravel", "unpaved", "") else ("p", 1.25)


caminos, zonas = [], {}
zona = lambda k, p: zonas.setdefault(k, []).append(plano(p))
for q in M["cosas"]:
    t, g = q["t"], q["g"]
    if len(g) < 2:
        continue
    if "highway" in t:
        k, w = camino(t)
        caminos.append([k, round(w * 10), *plano(g)])
    elif t.get("natural") == "water":
        x = sum(p[0] for p in g) / len(g)
        zona("lago" if t.get("name") else "seco" if abs(x + 9505) < 20 else "tular", g)
    elif t.get("natural") == "beach":
        zona("arena", g)
    elif t.get("amenity") == "parking":
        zona("asfalto", g)
    elif t.get("leisure") == "track":
        zona("pista", g)
    elif t.get("leisure") == "playground":
        zona("juegos", g)
    elif t.get("sport") == "basketball":
        zona("concreto", g)
    elif t.get("sport") == "baseball":
        zona("cesped", g)
    elif t.get("leisure") == "pitch" and "sport" in t:
        x, y = sum(p[0] for p in g[:4]) / 4, sum(p[1] for p in g[:4]) / 4
        zona("sintetico" if (y > 830 and x > -9700) or x > -9460 else "cesped", g)

# las plazas de concreto, medidas en la foto: la de Torres Rojas (con su anillo y el tramo del poniente) y la de Torres Amarillas
rueda = lambda x, y, r, n=28: [(x + r * math.cos(i * 2 * math.pi / n), y + r * math.sin(i * 2 * math.pi / n)) for i in range(n + 1)]
for p in ([(-9338, 56), (-9316, 56), (-9299, 61), (-9278, 61), (-9287, 40), (-9290, 10), (-9304, 20), (-9311, 29), (-9329, 29), (-9338, 41)], [(-9389, 60), (-9365, 60), (-9365, 48), (-9389, 48)], [(-9352, 20), (-9326, 25), (-9325, 18), (-9352, 13)], rueda(-9346, 50, 13.4), rueda(-9223, 510, 12.5), [(-9211, 513), (-9205, 541), (-9192, 541), (-9186, 519), (-9194, 510), (-9211, 507)]):
    zona("plaza", p)
zona("jardin", rueda(-9346, 50, 6.8))
zona("jardin", rueda(-9223, 510, 6.8))


def red(tipos):
    G, pts = {}, {}
    nudo = lambda p: (round(p[0]), round(p[1]))
    for q in M["cosas"]:
        if "highway" not in q["t"] or camino(q["t"])[0] not in tipos:
            continue
        for a, b in zip(q["g"], q["g"][1:]):
            u, v = nudo(a), nudo(b)
            pts[u], pts[v] = a, b
            if u != v:
                d = math.dist(a, b)
                G.setdefault(u, {})[v] = d
                G.setdefault(v, {})[u] = d
    return G, pts


def corta(G, u, v, sin=None):
    """El camino más corto de u a v, sin pasar por el tramo «sin»: lo que mide y sus puntos al revés."""
    D, de, cola = {u: 0}, {}, [(0, u)]
    while cola:
        d, a = heapq.heappop(cola)
        if a == v:
            break
        if d > D[a]:
            continue
        for b, l in G[a].items():
            if (a, b) != sin and d + l < D.get(b, 1e9):
                D[b], de[b] = d + l, a
                heapq.heappush(cola, (d + l, b))
    if v not in de:
        return None
    c = [v]
    while c[-1] != u:
        c.append(de[c[-1]])
    return D[v], c


def pasa_por(tipos, P):
    """La vuelta cerrada que pasa por esos puntos: la del lago."""
    G, pts = red(tipos)
    N, sale, largo = [min(G, key=lambda n: math.dist(n, p)) for p in P], [], 0
    for a, b in zip(N, N[1:] + N[:1]):
        d, c = corta(G, a, b)
        largo += d
        sale += c[:0:-1]
    print(f"  vuelta al lago: {largo:.0f} m")
    return plano([pts[n] for n in sale + sale[:1]])


def vueltas(tipos, minimo, cuantas):
    """Las vueltas cerradas más largas que se pueden dar por esos caminos, para quien corre o pedalea."""
    G, pts = red(tipos)
    hechas, listas = set(), []
    for u in sorted(G):
        for v in sorted(G[u]):
            if u > v or (u, v) in hechas:
                continue
            hay = corta(G, u, v, (u, v))
            if not hay:
                continue
            c = hay[1]
            largo = hay[0] + G[u][v]
            for a, b in zip(c, c[1:]):
                hechas.add((min(a, b), max(a, b)))
            if largo >= minimo:
                listas.append((largo, c))
    listas.sort(key=lambda t: (-t[0], t[1]))
    sale, usadas = [], set()
    for largo, c in listas:
        k = {(min(a, b), max(a, b)) for a, b in zip(c, c[1:])}
        if len(k & usadas) > .5 * len(k):
            continue
        usadas |= k
        sale.append(plano([pts[a] for a in c + c[:1]]))
        print(f"  vuelta {tipos}: {largo:.0f} m")
        if len(sale) == cuantas:
            break
    return sale


# los que quedarían encima de algo que se dibuja: techos, chorros, juegos del Metro Can, plaza
LIBRES = [(x, y, 4.2) for x, y, _ in M["asadores"]] + [(-9480, 684, 9), (-9448, 690, 9), (-9436, 672, 9), (-9446, 650, 9), (-9426, 632, 8), (-9320, 46, 17), (-9346, 50, 13), (-9341, 246, 13), (-9223, 510, 12), (-9196, 528, 12)]
CANCHAS = [q["g"] for q in M["cosas"] if q["t"].get("leisure") == "pitch"]
arboles = []
for i, (x, y, r, d, v) in enumerate(M["arboles"]):
    if any(math.hypot(x - a, y - b) < c for a, b, c in LIBRES) or any(dentro(x, y, p) for p in CANCHAS):
        continue
    a = (i * .618034) % 1
    alto = 2.2 + r * .55 if r < 2 else 3.4 + r * (1.05 + .35 * a) + 5 * max(0, d - .45)
    # las que en la foto se ven café son las que tiran la hoja en secas: jacaranda y primavera entre ellas
    k = 3 if r < 1.8 else 1 if v < -6 and a < .30 else 2 if v < -6 and a < .42 else 0
    arboles += [round((x - CX) * 5), round((y - CY) * 5), round(alto * 10), k]

datos = {"de": [CX, CY], "parque": plano(M["parque"]), "caminos": caminos, "zonas": zonas, "arboles": arboles, "rueda": vueltas("cs", 300, 5), "anda": vueltas("ptc", 250, 14) + [pasa_por("ptc", [(-9538.7, 270.7), (-9542, 330), (-9462.3, 437), (-9416.5, 414.4), (-9470, 330), (-9496.2, 284.7)])], "asadores": [v for x, y, _ in M["asadores"] for v in dm((x, y))], "verdor": M["verdor"]}
sale = gzip.compress(json.dumps(datos, separators=(",", ":")).encode(), 9, mtime=0)
print(f"{len(caminos)} caminos, {sum(map(len, zonas.values()))} zonas, {len(arboles) // 4} de {len(M['arboles'])} árboles, {len(M['asadores'])} asadores, {len(sale)} bytes")
if "--check" in sys.argv:
    if json.loads(gzip.decompress(SALE.read_bytes())) != json.loads(gzip.decompress(sale)):
        sys.exit("web/capas-3d/metropolitano.gz no corresponde a metropolitano.json: vuelve a correr metropolitano.py")
else:
    SALE.write_bytes(sale)
