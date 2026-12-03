"""Population (INEGI 2020, by manzana) of the colonias with at least N official
water complaints (web/datos/siapabot-reportes.json, Guadalajara and Zapopan).

A manzana counts for a colonia when its centroid falls inside one of the
colonia's polygons in web/colonias_siapa.topo.json, the same polygons the
complaint pipeline matched by name. Manzanas whose POBTOT INEGI hides ("*")
count as 0. Colonias the pipeline couldn't match to a polygon are left out,
so the sum is a floor.

    python3 experiments/animacion/wrapped-2026/poblacion.py [N]
"""
import csv, io, json, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INEGI = ROOT / "research/inegi-2020"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10

topo = json.loads((ROOT / "web/colonias_siapa.topo.json").read_text())
sx, sy = topo["transform"]["scale"]
tx, ty = topo["transform"]["translate"]
arcs = []
for a in topo["arcs"]:
    x = y = 0
    pts = []
    for dx, dy in a:
        x += dx; y += dy
        pts.append((x * sx + tx, y * sy + ty))
    arcs.append(pts)


def ring(ids):
    out = []
    for i in ids:
        p = arcs[i] if i >= 0 else arcs[~i][::-1]
        out.extend(p if not out else p[1:])
    return out


def polys(g):
    if g["type"] == "Polygon":
        return [[ring(r) for r in g["arcs"]]]
    if g["type"] == "MultiPolygon":
        return [[ring(r) for r in p] for p in g["arcs"]]
    return []


def inside(pt, r):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def in_poly(pt, p):
    return inside(pt, p[0]) and not any(inside(pt, h) for h in p[1:])


sys.path.insert(0, str(ROOT / "pipelines"))
from siapabot_reportes import fold  # same name folding as the pipeline

rep = json.loads((ROOT / "web/datos/siapabot-reportes.json").read_text())
sel = [c for c in rep["colonias"] if c["reportes"] >= N]
con = [c for c in sel if c["poligonos"]]
want = {("Zapopan" if c["m"] == "Z" else "Guadalajara", c["clave"]): c for c in con}

shapes = {}  # key -> list of (bbox, poly)
for g in topo["objects"]["colonias"]["geometries"]:
    p = g["properties"]
    for mun in ("Zapopan", "Guadalajara"):
        k = (mun, fold(p["n"]))
        if mun in p.get("m", "") and k in want:
            for poly in polys(g):
                xs = [q[0] for q in poly[0]]; ys = [q[1] for q in poly[0]]
                shapes.setdefault(k, []).append(((min(xs), min(ys), max(xs), max(ys)), poly))

pob = {}
with zipfile.ZipFile(INEGI / "censo.zip") as z:
    name = "ageb_mza_urbana_14_cpv2020/conjunto_de_datos/conjunto_de_datos_ageb_urbana_14_cpv2020.csv"
    for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="latin-1")):
        if r["MZA"] != "000" and r["MUN"] in ("039", "120"):
            pob[r["ENTIDAD"] + r["MUN"] + r["LOC"] + r["AGEB"] + r["MZA"]] = int(r["POBTOT"]) if r["POBTOT"].isdigit() else 0

mz = json.loads((INEGI / "mz.geojson").read_text())
total, used, por = 0, set(), {}
for f in mz["features"]:
    cv = f["properties"]["CVEGEO"]
    if cv not in pob or cv in used:
        continue
    g = f["geometry"]
    r0 = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
    pt = (sum(p[0] for p in r0) / len(r0), sum(p[1] for p in r0) / len(r0))
    for k, lst in shapes.items():
        if any(b[0] <= pt[0] <= b[2] and b[1] <= pt[1] <= b[3] and in_poly(pt, p) for b, p in lst):
            por[k] = por.get(k, 0) + pob[cv]
            total += pob[cv]
            used.add(cv)
            break

sin = [c["colonia"] for c in sel if not c["poligonos"]]
cero = [k[1] for k in want if por.get(k, 0) == 0]
out = {
    "umbral": N,
    "colonias_con_umbral": len(sel),
    "con_poligono": len(con),
    "sin_poligono": len(sin),
    "con_poligono_y_poblacion_0": len(cero),
    "poblacion_2020": total,
    "por_municipio": {m: sum(v for k, v in por.items() if k[0] == m) for m in ("Guadalajara", "Zapopan")},
    "top": sorted(([k[0], k[1], v] for k, v in por.items()), key=lambda x: -x[2])[:10],
    "sin_poligono_lista": sin,
    "poblacion_0_lista": cero,
}
(Path(__file__).parent / f"poblacion-{N}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print({k: v for k, v in out.items() if not k.endswith("_lista") and k != "top"})
