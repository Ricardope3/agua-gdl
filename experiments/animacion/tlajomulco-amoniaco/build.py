#!/usr/bin/env python3
"""Writes film.html from the ammonia CSV, the municipio outlines and plantilla.html. Every figure on screen is asserted here."""
import csv, json, math, pathlib
here = pathlib.Path(__file__).parent
root = here.parents[2]
rows = [r for r in csv.reader(open(root / "web/datos/siapa-dg-135-2026-amoniacal.csv")) if r and r[0][:2] == "20"]
serie = [(m, float(v)) for m, v, _ in rows]
val = dict(serie)
assert len(serie) == 74 and serie[0][0] == "2020-01" and serie[-1][0] == "2026-02"
assert max(serie, key=lambda x: x[1]) == ("2026-01", 3.62)
assert max(v for m, v in serie if m <= "2022-12") == 0.27
assert val["2024-07"] == 2.18
assert 3.62 / 0.5 > 7

# 655 = 65 Zapopan + 168 Guadalajara + 171 San Pedro Tlaquepaque + 251 Tonalá: CEDHJ, Recomendación 10/2026, p. 50
# (SIAPA's oficio DJ/0108/2026, received 7 Apr 2026, as the Commission summarises it; again on p. 96).
assert 65 + 168 + 171 + 251 == 655

# Outlines: pipelines/municipios_amg.geojson (INE BGD Jalisco, Dec 2025, layer MUNICIPIO), field «nombre».
geo = json.loads((root / "pipelines/municipios_amg.geojson").read_text())
assert geo["crs"]["properties"]["name"].endswith("CRS84")
ORDEN = [("GUADALAJARA", "Guadalajara", "guadalajara.svg", "#142d75"), ("ZAPOPAN", "Zapopan", "zapopan.png", "#199e70"),
         ("SAN PEDRO TLAQUEPAQUE", "Tlaquepaque", "tlaquepaque.png", "#2a78d6"), ("TONALA", "Tonalá", "tonala.png", "#d95926")]
por = {f["properties"]["nombre"]: f["geometry"] for f in geo["features"]}
assert all(n in por for n, *_ in ORDEN), sorted(por)
assert all(por[n]["type"] == "Polygon" for n, *_ in ORDEN)
anillos = {n: por[n]["coordinates"] for n, *_ in ORDEN}
pts = [p for n in anillos for r in anillos[n] for p in r]
lat0 = sum(p[1] for p in pts) / len(pts)
k = math.cos(math.radians(lat0))
xs = [p[0] * k for p in pts]; ys = [-p[1] for p in pts]
W, H = 936, 980  # map box on the 1080 stage
s = min(W / (max(xs) - min(xs)), H / (max(ys) - min(ys)))
ox = (W - s * (max(xs) - min(xs))) / 2; oy = (H - s * (max(ys) - min(ys))) / 2
P = lambda p: (ox + (p[0] * k - min(xs)) * s, oy + (-p[1] - min(ys)) * s)
mapa = []
for n, nombre, logo, color in ORDEN:
    d, A, cx, cy = "", 0, 0, 0
    for r in anillos[n]:
        q = [P(p) for p in r]
        d += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in q) + "Z"
    q = [P(p) for p in anillos[n][0]]  # area centroid of the outer ring, for the label
    for (x1, y1), (x2, y2) in zip(q, q[1:] + q[:1]):
        c = x1 * y2 - x2 * y1; A += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
    caja = [round(min(x for x, _ in q), 1), round(min(y for _, y in q), 1), round(max(x for x, _ in q), 1), round(max(y for _, y in q), 1)]
    mapa.append({"nombre": nombre, "logo": "logos/" + logo, "color": color, "d": d, "cx": round(cx / (3 * A), 1), "cy": round(cy / (3 * A), 1), "caja": caja})
    assert (here / "logos" / logo).exists()
for f in ("siapa.png", "tlajomulco.png"):
    assert (here / "logos" / f).exists()

html = (here / "plantilla.html").read_text()
assert html.count("/*SERIE*/[]") == 1 and html.count("/*MAPA*/[]") == 1
html = html.replace("/*SERIE*/[]", json.dumps(serie)).replace("/*MAPA*/[]", json.dumps(mapa, ensure_ascii=False))
(here / "film.html").write_text(html)
print("film.html", len(html), "bytes;", len(serie), "meses;", len(mapa), "municipios:", ", ".join(m["nombre"] for m in mapa))
