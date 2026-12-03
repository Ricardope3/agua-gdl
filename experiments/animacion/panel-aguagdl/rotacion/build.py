#!/usr/bin/env python3
"""Writes film-1.html … film-6.html: the Zapopan altitude scene (about 9 s, 16:9) six ways, for the panel film,
and ajustes-2.html: film-2 with a panel (ajustes.js) that moves its map; the values it copies go in ajustes-2.json.
film-2 opens with variant 5's slide, whose two half-maps then fly together into the tilting map (Ricardo, 3 Dec: «add this
slide before the animation, have the map seamlessly turn into the next slide»); ANTES and DURS[2] set its length.
film-2-b26.html is film-2 entered from b26 itself (Ricardo, 3 Dec: «seamlessly transition between these two slides»):
b26's section, CSS and calor() are copied from ../film-wrapped-v5.html and frozen at its last full frame, its projection
is fitted to our map, and the slide grows out of it (escena.js DESDE). costura.py sews its 4K frames into the film.

    python3 build.py

Data: web/datos/cruces.json as committed on origin/main (pipelines/cruces.py; the ~/agua-gdl checkout may be on another
branch) and web/colonias_siapa.topo.json (its hash must be the one cruces.json records). Every figure a variant states
or draws is asserted here; a failed assertion stops the build. The look comes verbatim from ../film-wrapped-v5.html
(its helpers, ../herramientas/wrapped.css and wrapped.js, its footer), so the scene matches b26 – b26r. The pictures
are drawn by escena.js, which reads only the DATA block written here: every word on screen is in TEXTO below.
Script: guion.html v2, approved by Ricardo in chat on 3 Dec 2026 (r1, r2; cards a1 – a3 not taken).
"""
import hashlib
import json
import math
import pathlib
import re
import subprocess

AQUI = pathlib.Path(__file__).resolve().parent
PANEL = AQUI.parent
ROOT = AQUI.parents[3]
DUR = 9
DURS = {2: 19}   # variant 2's map runs 10 s longer than the others: Ricardo's tuned moves end at 17.7 s of its clock
# film-2's slide: the flight from variant 5's two half-maps to the map runs from ini to ini + dur (film seconds) and ends
# at second «entra» of the map's own clock, so the map's zero falls at ini + dur - entra. ajustes-2.json's "antes" wins.
ANTES = {"ini": 8.0, "dur": 2.0, "entra": 3.4}

# ---------- data ----------
blob = subprocess.run(["git", "-C", str(ROOT), "show", "origin/main:web/datos/cruces.json"], capture_output=True, check=True).stdout
D = json.loads(blob)
topo_bytes = (ROOT / "web/colonias_siapa.topo.json").read_bytes()
assert D["topo"] == hashlib.sha256(topo_bytes).hexdigest()[:16], "the map changed since cruces.json was written"
assert D["min_pob"] == 500 and D["banda"] == 20
Z = [c for c in D["colonias"] if c["m"] == "Z"]
assert all(c["e"] is not None for c in Z)

# Reports that join to a colonia: the list's rows minus the unjoined and Zapopan's bulk load of 1 Nov (cruces.py docstring).
R = sum(c["r"] for c in Z)
assert R == 5608 == D["total"]["Z"] - D["sin_unir"]["Z"] - D["carga"]["Z"]
POB = sum(c["pob"] for c in Z)
assert POB == 1443084

# Variant 2 names the five Zapopan colonias with the most reports, spelled as the film's b26 map spells them.
# film-wrapped-v5's data (siapabot-reportes, with the 1 Nov bulk load) ranks the same five in the same order;
# the counts differ (533 there, 513 here for Lomas de la Primavera), so the labels carry names only.
TOP5 = {"LOMAS DE LA PRIMAVERA": "Lomas de la Primavera", "CIUDAD GRANJA": "Ciudad Granja",
        "SANTA ANA TEPETITLAN": "Santa Ana Tepetitlán", "GUADALUPE INN": "Guadalupe Inn", "CHAPALITA INN": "Chapalita Inn"}
orden = sorted(Z, key=lambda c: -c["r"])
assert [c["n"] for c in orden[:5]] == list(TOP5) and orden[4]["r"] > orden[5]["r"], [(c["n"], c["r"]) for c in orden[:6]]
assert all(sum(c["n"] == k for c in Z) == 1 for k in TOP5)
RANGO = {k: i + 1 for i, k in enumerate(TOP5)}

# r2: «gran altitud» = the colonias where the highest third of the population lives, 1,627 m or more.
CORTE = 1627
alto = [c for c in Z if c["e"] >= CORTE]
bajo = [c for c in Z if c["e"] < CORTE]
assert (len(alto), sum(c["pob"] for c in alto), sum(c["r"] for c in alto)) == (262, 479254, 5009)
assert (len(bajo), sum(c["pob"] for c in bajo), sum(c["r"] for c in bajo)) == (445, 963830, 599)
assert round(100 * 479254 / POB, 1) == 33.2 and round(100 * 5009 / R, 1) == 89.3
# 1,627 m is where that third starts: everyone at 1,627 m or more is under a third; adding the next colonia down passes it.
siguiente = max(c["e"] for c in bajo)
assert 479254 <= POB / 3 < 479254 + sum(c["pob"] for c in Z if c["e"] == siguiente), siguiente

# Variant 1: escalera.Z as written, and recomputed from the colonias (bands of 20 m, colonias of 500+ residents, 5+ per band).
ESC = D["escalera"]["Z"]
bandas = {}
for c in Z:
    if c["pob"] >= 500:
        bandas.setdefault(c["e"] // 20 * 20, []).append(c)
assert [b["desde"] for b in ESC] == [k for k in sorted(bandas) if len(bandas[k]) >= 5]
for b in ESC:
    v = bandas[b["desde"]]
    assert b["t"] == [len(v), sum(c["pob"] for c in v), sum(c["r"] for c in v)]
TASAS = [round(1000 * b["t"][2] / b["t"][1], 2) for b in ESC]
assert [b["desde"] for b in ESC] == list(range(1480, 1740, 20))
assert TASAS == [0.11, 0.04, 0.05, 0.04, 0.0, 0.19, 0.98, 4.33, 10.74, 13.36, 7.8, 13.72, 16.64], TASAS
assert max(TASAS[:6]) <= 0.2   # almost zero up to 1,600 m
LUZ_DESDE = 1620               # bars lit at the end: the band that holds 1,627 m and those above it

# Variant 3: 100 tiles.
assert round(100 * 5009 / R) == 89 and round(100 * 479254 / POB) == 33

# Variant 4: the ruler spans every colonia with residents (and the three without residents that have reports).
pobladas = [c for c in Z if c["pob"] > 0 or c["r"] > 0]
assert (min(c["e"] for c in pobladas), max(c["e"] for c in pobladas)) == (1390, 1786)
assert sum(c["r"] for c in pobladas) == R and sum(1 for c in Z if c["pob"] == 0 and c["r"]) == 3
REGLA = [1380, 1800]
assert REGLA[0] <= 1390 and 1786 <= REGLA[1]

# Variant 5: both halves, rounded as written.
assert f"{479254 / 1000:.0f}" == "479" and f"{963830 / 1000:.0f}" == "964"
assert f"{5009:,}" == "5,009" and f"{599:,}" == "599"

# Variant 6 and 2: colonias of 500+ residents (as /cruces), reports per 1,000.
base = [c for c in Z if c["pob"] >= 500]
assert len(base) == 439 == D["rotacion"]["Z"]["todas"]["colonias"]
tasas = sorted(1000 * c["r"] / c["pob"] for c in base)
assert (min(c["e"] for c in base), max(c["e"] for c in base)) == (1390, 1752)
assert round(tasas[-1], 1) == 202.0 and sum(1 for x in tasas if x == 0) == 309
VMAX = tasas[int(0.98 * (len(tasas) - 1))]   # /cruces tops its scale at the 98th percentile
assert round(VMAX, 1) == 57.4
EJE_Y = 225                                  # scatter's top, above the highest rate
assert tasas[-1] < EJE_Y
# The cloud rises to the right: below 1,600 m, 140 of 157 colonias have no report and none passes 3.8 per 1,000; every
# colonia above 5 per 1,000 is at 1,600 m or more. The floor runs right too: 75 of the 157 colonias at 1,627 m or more have none.
bajo_b = [1000 * c["r"] / c["pob"] for c in base if c["e"] < 1600]
assert len(bajo_b) == 157 and sum(1 for x in bajo_b if x == 0) == 140 and max(bajo_b) < 3.8
assert all(c["e"] >= 1600 for c in base if 1000 * c["r"] / c["pob"] > 5)
assert sum(1 for c in base if c["e"] >= CORTE and c["r"] == 0) == 75 and sum(1 for c in base if c["e"] >= CORTE) == 157

# ---------- words on screen ----------
# r1 and r2 exactly as approved (guion.html v2). Variant labels: chart units and ticks, and variant 5's figures as the guion's v5 card names them.
TEXTO = {
    "rotulo": "Zapopan · reportes de falta de agua",
    "pregunta": "¿Dónde están?",
    "linea": "La mayoría de los reportes vienen de colonias con gran altitud",
    "marca": "mayoría",
    "unidad": "reportes por cada 1,000 habitantes",
    "cuadro_r": "Cada cuadro, 1 % de los reportes",
    "cuadro_p": "Cada cuadro, 1 % de los habitantes",
    "clave": "en colonias con gran altitud",
    "arriba": "Arriba", "abajo": "Abajo",
    "arriba_d": "colonias a 1,627 m o más · 479 mil habitantes",
    "abajo_d": "colonias debajo de 1,627 m · 964 mil habitantes",
    "reportes": "reportes",
    "calor": "densidad suavizada · reportes por km²",
}
guion = (AQUI / "guion.html").read_text()
assert 'const VERSION = "v2 · 3 dic 2026"' in guion
for k in ("rotulo", "pregunta", "linea"):
    assert TEXTO[k] in re.sub(r"<[^>]+>", "", guion).replace("\\n", " "), k
assert TEXTO["marca"] in TEXTO["linea"]
PROHIBIDO = ["causa", "por la altura", "tienen agua", "Guadalajara", "rotación", "SIAPA", "97", "rho", "11.3", "0.13", "más altas"]
for k, v in TEXTO.items():
    for p in PROHIBIDO:
        assert p not in v, (k, p)
assert str(CORTE).replace("1627", "1,627") in TEXTO["arriba_d"] and str(CORTE).replace("1627", "1,627") in TEXTO["abajo_d"]

# ---------- map rings (variants 2 and 5), as /cruces draws them: outer rings in km on a local plane, x east, y south ----------
T = json.loads(topo_bytes)
(sx, sy), (tx, ty) = T["transform"]["scale"], T["transform"]["translate"]
arcs = []
for a in T["arcs"]:
    x = y = 0
    pts = []
    for dx, dy in a:
        x += dx; y += dy
        pts.append((x * sx + tx, y * sy + ty))
    arcs.append(pts)
geoms = T["objects"]["colonias"]["geometries"]
LAT0, LON0 = 20.68, -103.39
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.57


def ring(r):
    out = []
    for i in r:
        p = arcs[i] if i >= 0 else arcs[~i][::-1]
        out += p if not out else p[1:]
    return out


def anillos(c):
    rs = []
    for i in c["p"]:
        g = geoms[i]
        polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"] if g["type"] == "MultiPolygon" else []
        for p in polys:
            r = [((lon - LON0) * KX, (LAT0 - lat) * KY) for lon, lat in ring(p[0])]
            s = [r[0]]
            for q in r:
                if abs(q[0] - s[-1][0]) + abs(q[1] - s[-1][1]) > 0.04:
                    s.append(q)
            if len(s) > 2:
                rs.append([round(v, 2) for q in s for v in q])
    return rs


# ---------- page ----------
v5 = (PANEL / "film-wrapped-v5.html").read_text()

# ---------- variant 5's heat, drawn as b26 draws its map of the official lists (../build.py, «mapa de calor», 1 Dec):
# reports per km², a Gaussian per map polygon at its largest part's centroid, a colonia's reports split among its polygons
# by area. Zapopan's reports only: the same 5,608 the two counters split (b26's map has 5,986 for Zapopan, as
# siapabot-reportes.json keeps the 1 Nov bulk load that cruces.json leaves out). One field for Zapopan as a whole; each
# panel shows it inside its own half. The scale tops at the field's densest point, rounded up as b26 rounds. ----------
DJ = json.loads(re.search(r"data-j='(\{\"stops\".*?)'", v5).group(1))
SIGMA = round(math.sqrt(1 / (2 * math.pi * DJ["k"])), 3)
assert SIGMA == 0.6 and DJ["max"] == 400 and len(DJ["stops"]) == 6, (SIGMA, DJ["max"])
assert 'data-cf="var(--card)" stroke="#3d4d78" data-cs="var(--ink3)"' in v5 and "densidad suavizada · reportes por km²" in v5


def partes_km(i):
    g = geoms[i]
    polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"] if g["type"] == "MultiPolygon" else []
    return [[((lon - LON0) * KX, (LAT0 - lat) * KY) for lon, lat in ring(p[0])] for p in polys]


def area_km(r):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]))) / 2


def centroide(r):
    a = cx = cy = 0
    for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
        f = x1 * y2 - x2 * y1
        a += f; cx += (x1 + x2) * f; cy += (y1 + y2) * f
    return cx / (3 * a), cy / (3 * a)


CALOR = []
for c in Z:
    if not c["r"]:
        continue
    gs = [partes_km(i) for i in c["p"]]
    areas = [sum(area_km(r) for r in g) for g in gs]
    for g, a in zip(gs, areas):
        x, y = centroide(max(g, key=area_km))
        CALOR.append([round(x, 3), round(y, 3), round(c["r"] * a / sum(areas), 3)])
assert abs(sum(p[2] for p in CALOR) - R) < 0.5, sum(p[2] for p in CALOR)
PASO, RK = 0.05, 3 * SIGMA
malla = {}
for x, y, n_ in CALOR:
    k_ = n_ / (2 * math.pi * SIGMA ** 2)
    for gx in range(math.floor((x - RK) / PASO), math.ceil((x + RK) / PASO) + 1):
        for gy in range(math.floor((y - RK) / PASO), math.ceil((y + RK) / PASO) + 1):
            d2 = (gx * PASO - x) ** 2 + (gy * PASO - y) ** 2
            if d2 < RK * RK:
                malla[(gx, gy)] = malla.get((gx, gy), 0) + k_ * math.exp(-d2 / (2 * SIGMA ** 2))
DMAX_REAL = max(malla.values())
DMAX = next(v for v in (100, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1200, 1500, 2000) if v >= DMAX_REAL)
print(f"variante 5: {len(CALOR)} polígonos con reportes; densidad máxima {DMAX_REAL:.0f} reportes/km², escala hasta {DMAX} (b26: {DJ['max']})")

# b09's background (the rings) for variant 2, verbatim from v5: from the traced grids to the end of bgRings.
j0, j1 = v5.index("const b64 = s =>"), v5.index("/* Petals")
ANILLOS = v5[j0:j1].strip()
assert all(f">{v}</text>" in v5 for v in TOP5.values()), "a top-5 name is spelled differently from the film"
assert ANILLOS.count("function bgRings(") == 1 and "RINGT = [" in ANILLOS and ANILLOS.endswith("}")
# b09 runs 12 s in the film. Its top ring stays whole until about 6 s; from about 7 s it thins and the traced grid
# behind it shows (Ricardo, 3 Dec: «janky»). Variant 2 runs the rings at b09's speed at first, then slows them to a
# drift that ends on b09's second FONDO_FIN (escena.js).
m = re.search(r'id="b09" data-a="([\d.]+)" data-b="([\d.]+)"', v5)
B09_DUR = float(m.group(2)) - float(m.group(1))
assert B09_DUR == 12, B09_DUR
FONDO_FIN = 6.0
assert FONDO_FIN < B09_DUR
# The map's values for variant 2: ajustes-2.html moves them and «Copiar valores» gives the JSON for this file.
AJ = AQUI / "ajustes-2.json"
AJUSTES = json.loads(AJ.read_text()) if AJ.exists() else {}
css = (PANEL / "herramientas/wrapped.css").read_text()
wjs = (PANEL / "herramientas/wrapped.js").read_text()
assert css.strip() in v5 and wjs.strip() in v5, "wrapped.css or wrapped.js differ from what film-wrapped-v5.html carries"


def linea_de(prefijo):
    hits = [l for l in v5.split("\n") if l.startswith(prefijo)]
    assert len(hits) == 1, (prefijo, len(hits))
    return hits[0]


i0, i1 = v5.index("const FPS = 30;"), v5.index("const stage = document.getElementById")
AYUDA = "\n".join([v5[i0:i1].strip(),
                   linea_de("const la = document.getElementById"), linea_de("const bxA = document.getElementById"),
                   linea_de("const smooth = "), linea_de("const WAVE_RAMP = "), linea_de("function pw2("), linea_de("function rampRGB(")])
assert "function rnd(seed) {" in AYUDA
m = re.search(r'<div id="foot">.*?</div>', v5, re.S)
PIE = m.group(0)
assert PIE.count("<path") == 3 and "AGUAGDL.COM" in PIE

# ---------- film-2-b26.html: film-2 for the panel film, entered from b26 (Ricardo, 3 Dec: «seamlessly transition between
# these two slides, doesnt matter if you remove the "donde estan" slides»). The page carries b26's own markup and its heat
# drawing (calor) from film-wrapped-v5.html, held at b26's last full frame, so its first frame is b26's. escena.js draws
# Zapopan over it in b26's projection, fitted here: the first point of every ring of b26's outlines against the same ring
# in the topojson, one straight line per axis (../build.py, Proy and trazo). ----------
m = re.fullmatch(r'<section class="escena " id="b26" data-a="([\d.]+)" data-b="([\d.]+)">(.*)</section>', linea_de('<section class="escena " id="b26" '))
B26_A, B26_B, B26_HTML = float(m.group(1)), float(m.group(2)), m.group(3)
assert (B26_A, B26_B) == (151, 173), (B26_A, B26_B)
B26_LT = round(B26_B - B26_A - 0.1, 4)   # wrapped.js fades a scene out over its last 0.10 s: this is its last full frame
CALOR_JS = v5[v5.index("function calor(x, t) {"):v5.index("/* Motor del look wrapped")].strip()
assert CALOR_JS.endswith("}") and CALOR_JS.count("function ") == 1
assert B26_HTML.count('<div class="capa" style="position:absolute;left:-80px;top:-150px;') == 1
# the section sits at (80, 150) inside #sube, which sits at top -40: the capa's origin falls on the frame's (0, -40)
assert ".escena { position: absolute; left: 80px; right: 80px; top: 150px;" in css and "#sube { position: absolute; left: 0; top: -40px;" in css
B26_DY = -40
assert B26_HTML.count('<div style="margin-top:34px;width:420px">') == 1, "b26's legend (escena.js moves it) changed"
assert set(re.findall(r'\bid="([^"]+)"', B26_HTML)) == {"caja26"}
d26 = re.findall(r'<path d="([^"]+)" fill="#1b2a4d" data-cf="var\(--card\)"', B26_HTML)
assert len(d26) == 1
M26 = [tuple(map(float, r.split("L", 1)[0].split(","))) for r in re.findall(r"M([^Z]+)Z", d26[0])]


def anillos_mun():
    """Every ring (holes too) of Zapopan's and Guadalajara's colonias, in the topojson's order, as b26's map draws them."""
    out = []
    for g in geoms:
        if not any(v in (g.get("properties", {}).get("m") or "") for v in ("Zapopan", "Guadalajara")):
            continue
        polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"] if g["type"] == "MultiPolygon" else []
        out += [ring(r) for p in polys for r in p]
    return out


def ajuste(xs, ys):
    n = len(xs); mx, my = sum(xs) / n, sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b


RING26 = anillos_mun()
# trazo leaves out a ring with fewer than 3 points 1 px apart: guess the projection from both outlines' extents, keep the
# rings that guess draws, fit on their first points, and check the fit keeps the same rings
xs_, ys_ = [p[0] for p in M26], [p[1] for p in M26]
lo_, la_ = [q[0] for r in RING26 for q in r], [q[1] for r in RING26 for q in r]
d_ = re.findall(r"(-?[\d.]+),(-?[\d.]+)", d26[0])
px_, py_ = [float(a) for a, _ in d_], [float(b) for _, b in d_]
prov = ((min(px_) * max(lo_) - max(px_) * min(lo_)) / (max(lo_) - min(lo_)), (max(px_) - min(px_)) / (max(lo_) - min(lo_)),
        (min(py_) * min(la_) - max(py_) * max(la_)) / (min(la_) - max(la_)), (max(py_) - min(py_)) / (min(la_) - max(la_)))


def dibuja(r, A, Bx, C, Dy):
    pts, last = 0, None
    for lon, lat in r:
        x, y = A + Bx * lon, C + Dy * lat
        if last is None or abs(x - last[0]) + abs(y - last[1]) >= 1.0:
            pts += 1; last = (x, y)
    return pts >= 3


for _ in range(3):
    usados = [r for r in RING26 if dibuja(r, *prov)]
    assert len(usados) == len(M26), (len(usados), len(M26))
    (A26, BX26), (C26, DY26) = ajuste([r[0][0] for r in usados], xs_), ajuste([r[0][1] for r in usados], ys_)
    prov = (A26, BX26, C26, DY26)
err26 = max(max(abs(A26 + BX26 * r[0][0] - x), abs(C26 + DY26 * r[0][1] - y)) for r, (x, y) in zip(usados, M26))
assert err26 < 0.06, f"b26's projection: worst first point {err26:.3f} px off (the path rounds to 0.1 px)"
# km on this script's plane (x east, y south) to frame px: x = ax + bx * km, y = ay + by * km
DESDE = {"lt": B26_LT, "bx": round(BX26 / KX, 5), "ax": round(A26 + BX26 * LON0, 3),
         "by": round(-DY26 / KY, 5), "ay": round(C26 + DY26 * LAT0 + B26_DY, 3)}
print(f"b26: {len(M26)} anillos, peor punto {err26:.3f} px; {DESDE['bx']:.3f} × {DESDE['by']:.3f} px por km; último cuadro completo en {B26_LT} s")

VARIANTES = {
    1: ("La escalera", "arriba"),
    2: ("El mapa que se inclina", "izq"),
    3: ("Cien cuadros", "izq"),
    4: ("El altímetro", "der"),
    5: ("Dos Zapopan", "arriba"),
    6: ("La nube que sube", "arriba"),
}
EXTRA_CSS = """
  /* rotacion: el texto de la escena en tres acomodos; lo demás es wrapped.css tal cual */
  .txt.der { left: auto; right: 0; width: 760px }
  .pic { position: absolute; left: -80px; top: -110px; width: 1920px; height: 1080px; pointer-events: none }
  .pic canvas { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px }
  .pic .et { position: absolute; white-space: nowrap }
  .pic .nombre { font: 400 30px/1.15 var(--serif); paint-order: stroke fill; -webkit-text-stroke: 7px var(--suelo) }
  .txt .w { display: inline-block }
"""


def colonias(con_mapa):
    out = []
    for c in Z:
        fila = {"e": c["e"], "pob": c["pob"], "r": c["r"]}
        if c["n"] in RANGO:
            fila["top"] = RANGO[c["n"]]
        if con_mapa:
            fila["a"] = anillos(c)
        out.append(fila)
    return out


ANTES = {**ANTES, **AJUSTES.get("antes", {})}
T0 = ANTES["ini"] + ANTES["dur"] - ANTES["entra"]
assert 4.6 < ANTES["ini"] and ANTES["dur"] > 0 and 0 <= T0, ANTES   # the slide's counters finish at 4.6 s
for n, (nombre, acomodo) in VARIANTES.items():
    dur = round(T0 + DURS[2], 4) if n == 2 else DURS.get(n, DUR)
    data = {"variante": n, "nombre": nombre, "acomodo": acomodo, "dur": dur, "texto": TEXTO, "corte": CORTE,
            "esc": [{"desde": b["desde"], "tasa": t} for b, t in zip(ESC, TASAS)], "luz_desde": LUZ_DESDE,
            "regla": REGLA, "vmax": round(VMAX, 2), "eje_y": EJE_Y, "min_pob": 500,
            "pct_r": round(100 * 5009 / R), "pct_p": round(100 * 479254 / POB),
            "cuenta": {"arriba": 5009, "abajo": 599},
            "col": colonias(n in (2, 5))}
    if n == 2:
        data["fondo_fin"] = FONDO_FIN
        data["top5"] = list(TOP5.values())
        data.update({"antes": ANTES, "dur_mapa": DURS[2]})
    if n in (2, 5):   # 2: the slide, and the map's ground coloured with the same heat (Ricardo, 3 Dec: «color the map with the heatmaps»)
        data.update({"calor": CALOR, "sigma": SIGMA, "dmax": DMAX, "stops": DJ["stops"]})
    extra = f"\n{ANILLOS}" if n == 2 else ""
    ajustes = f"\nwindow.AJUSTES = {json.dumps(AJUSTES, separators=(',', ':'))};" if n == 2 else ""
    html = f"""<!doctype html>
<html lang="es-MX">
<meta charset="utf-8">
<meta name="robots" content="noindex">
<title>Agua GDL · panel · altura en Zapopan · {n}. {nombre}</title>
<!-- Escrito por rotacion/build.py: no editar a mano. Dibujo: escena.js. -->
<style>
{css}
{EXTRA_CSS}
</style>
<div id="lienzo">
  <div class="layer" id="lb"><canvas id="bg2" width="192" height="108"></canvas></div>
  <div class="layer" id="la"><canvas id="bg" width="192" height="108"></canvas></div>
  <div id="sube">
<section class="escena" id="b26z" data-a="0" data-b="{dur}"></section>
  </div>
  <canvas id="grain" width="270" height="480"></canvas>
  {PIE}
</div>
<script>
{AYUDA}{extra}
</script>
<script>
const D = {{"dur": {dur}}};
const DATA = {json.dumps(data, ensure_ascii=False, separators=(",", ":"))};{ajustes}
{wjs}
</script>
<script src="escena.js"></script>
"""
    (AQUI / f"film-{n}.html").write_text(html)
    print(f"film-{n}.html  {len(html) // 1024} KB  {nombre} ({acomodo}), {dur} s")
    if n == 2:   # the same page with a panel to move the map (ajustes.js); film-2.html stays what gets shot
        aj = html.replace(f"· {n}. {nombre}</title>", f"· ajustes {n}. {nombre}</title>").replace(
            '<script src="escena.js"></script>\n', '<script src="escena.js"></script>\n<script src="ajustes.js"></script>\n')
        assert aj.count("ajustes.js") == 1 and "ajustes 2." in aj
        (AQUI / "ajustes-2.html").write_text(aj)
        print(f"ajustes-2.html  {len(aj) // 1024} KB  valores de {'ajustes-2.json' if AJUSTES else 'escena.js'}")
        # for the panel film: b26 held at its last full frame inside the section (same box as b26's section), no «¿Dónde están?»
        seccion = f'<section class="escena" id="b26z" data-a="0" data-b="{dur}"></section>'
        datos = f"const DATA = {json.dumps(data, ensure_ascii=False, separators=(',', ':'))};"
        b = (html.replace(f"· {n}. {nombre}</title>", f"· {n}. {nombre}, desde b26</title>")
             .replace(seccion, seccion.replace("></section>", f'><div id="b26" style="position:absolute;left:0;top:0;width:1760px;height:780px">{B26_HTML}</div></section>'))
             .replace(datos, f"const DATA = {json.dumps({**data, 'desde': DESDE}, ensure_ascii=False, separators=(',', ':'))};")
             .replace(f"{AYUDA}{extra}\n", f"{AYUDA}{extra}\n{CALOR_JS}\n"))
        assert b.count('<div id="b26" ') == 1 and b.count('"desde":{') == 1 and b.count("function calor(x, t) {") == 1
        (AQUI / "film-2-b26.html").write_text(b)
        print(f"film-2-b26.html  {len(b) // 1024} KB  b26 → Dos Zapopan → el mapa, {dur} s")
print(f"Zapopan: {len(Z)} colonias, {POB:,} habitantes, {R:,} reportes; a {CORTE:,} m o más: {len(alto)}, 479,254, 5,009 "
      f"({100 * 5009 / R:.1f} %); debajo: {len(bajo)}, 963,830, 599. Franjas: {TASAS}. VMAX {VMAX:.1f}.")
