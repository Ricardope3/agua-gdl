"""Writes web/datos/cruces.json, the numbers behind /cruces: the official «Falta de agua» reports of Guadalajara and
Zapopan set against each colonia's elevation, population, home water storage and SIAPA's calendar.

    python3 pipelines/cruces.py            # rebuild (needs research/inegi-2020/, local only)
    python3 pipelines/cruces.py --check    # the JSON matches the map and adds up (no INEGI files needed)

Reports: the two lists siapabot_reportes.py reads (Zapopan 15 Oct-4 Nov, Guadalajara 15 Oct-19 Nov 2026), joined to
SIAPA's map by folded name within each municipio, as that script does. A colonia is the group of map polygons with
one folded name in one municipio. The lists' date is likelier the registration than the day the water went.
Zapopan's bulk load of 1 Nov from 19 h (its «SIAPA» rows with no pair in SIAPA's own list) is left out, as
siapabot_reportes.py leaves it out of its daily series.
Elevation: each polygon's centre on INEGI's 5 m terrain model, averaged to the 3D map's 30 m grid by
experiments/ciudad-3d/terreno.py (research/inegi-2020/elev-colonias.json, sampled 25 Dec 2026, one row per map polygon
in the map's order). Until then it came from the Continuo de Elevaciones Mexicano 3.0, which has false hills of 30 to
50 m in flat city. A colonia's elevation is its polygons' mean.
Population and homes: INEGI, Censo de Población y Vivienda 2020, by manzana (ageb_mza_urbana_14_cpv2020_csv.zip),
each manzana placed in the polygon holding its vertex mean (Marco Geoestadístico 2020, 14m.shp, cut to Guadalajara
and Zapopan and reprojected to WGS84 with ogr2ogr as research/inegi-2020/mz.geojson). Suppressed census cells
(«*», «N/D») count as unknown: a share uses only the manzanas that give both its numerator and TVIVPARHAB.
Calendar: api/data/rotation.json, the days in force on each date (the «previous» days through 3 Nov). A colonia is
in the rotation when any of its polygons is in a zone (mapa.js's main zones).
"""
import collections
import csv
import datetime as dt
import hashlib
import io
import json
import pathlib
import statistics as st
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from siapabot_reportes import TOTAL, cuatro, lee  # noqa: E402
from zapopan_reportes import ALIAS as ALIAS_ZAP, fold, main_zones  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
INEGI = next((p for p in (ROOT / "research/inegi-2020", pathlib.Path.home() / "agua-gdl/research/inegi-2020") if p.exists()), None)
TOPO = ROOT / "web/colonias_siapa.topo.json"
ROT = ROOT / "api/data/rotation.json"
DEST = ROOT / "web/datos/cruces.json"
MUN = {"039": "guadalajara", "120": "zapopan"}
VARS = ["VPH_AGUADV", "VPH_AGUAFV", "VPH_TINACO", "VPH_CISTER"]
MIN_POB = 500  # colonias with fewer residents stay on the map but out of rates and correlations
DIAS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
BANDA = 20  # metres per elevation band


def topo_polys(topo):
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcs = []
    for a in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in a:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(r):
        out = []
        for i in r:
            p = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += p if not out else p[1:]
        return out

    for g in topo["objects"]["colonias"]["geometries"]:
        polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"] if g["type"] == "MultiPolygon" else []
        yield g.get("properties", {}), [[ring(r) for r in p] for p in polys]


def inside(x, y, rings):
    def inr(r):
        c, j = False, len(r) - 1
        for i in range(len(r)):
            (xi, yi), (xj, yj) = r[i], r[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                c = not c
            j = i
        return c
    return any(inr(p[0]) and not any(inr(h) for h in p[1:]) for p in rings)


def num(v):
    try:
        return int(v)
    except ValueError:
        return None


def censo(polys):
    """Census sums per polygon index, from the manzanas whose vertex mean falls inside it."""
    with zipfile.ZipFile(INEGI / "censo.zip") as z:
        name = next(n for n in z.namelist() if n.endswith("conjunto_de_datos_ageb_urbana_14_cpv2020.csv"))
        rows = csv.DictReader(io.TextIOWrapper(z.open(name), encoding="latin-1"))
        mz = {}
        for r in rows:
            if r["MUN"] in MUN and r["MZA"] not in ("000", ""):
                mz["14" + r["MUN"] + r["LOC"] + r["AGEB"] + r["MZA"]] = r
    cells = collections.defaultdict(list)
    boxes = []
    for i, (_, rings) in enumerate(polys):
        xs = [x for p in rings for r in p for x, _ in r]
        ys = [y for p in rings for r in p for _, y in r]
        if not xs:
            continue
        b = (min(xs), min(ys), max(xs), max(ys))
        boxes.append(b)
        for cx in range(int(b[0] * 50), int(b[2] * 50) + 1):
            for cy in range(int(b[1] * 50), int(b[3] * 50) + 1):
                cells[cx, cy].append(i)
    out = collections.defaultdict(lambda: collections.Counter())
    tot = fuera = 0
    for f in json.loads((INEGI / "mz.geojson").read_text())["features"]:
        r = mz.get(f["properties"]["CVEGEO"])
        if not r or not num(r["POBTOT"]):
            continue
        g = f["geometry"]
        ring = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
        x = sum(a for a, _ in ring) / len(ring)
        y = sum(b for _, b in ring) / len(ring)
        tot += int(r["POBTOT"])
        for i in cells.get((int(x * 50), int(y * 50)), []):
            if polys[i][0].get("m") in ("Guadalajara", "Zapopan") and inside(x, y, polys[i][1]):
                c = out[i]
                c["pob"] += int(r["POBTOT"])
                viv = num(r["TVIVPARHAB"])
                if viv is not None:
                    c["viv"] += viv
                    for v in VARS:
                        n = num(r[v])
                        if n is not None:
                            c[v] += n
                            c[v + "_base"] += viv
                break
        else:
            fuera += int(r["POBTOT"])
    return out, tot, fuera


def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for t in range(i, j + 1):
            r[o[t]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    a, b = rank(a), rank(b)
    ma, mb = st.mean(a), st.mean(b)
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return round(sum((x - ma) * (y - mb) for x, y in zip(a, b)) / den, 2) if den else None


def build():
    if INEGI is None:
        sys.exit("cruces.py: research/inegi-2020/ is local only; --check needs no INEGI files")
    topo = json.loads(TOPO.read_text())
    polys = list(topo_polys(topo))
    elev = json.loads((INEGI / "elev-colonias.json").read_text())
    if len(elev) != len(polys) or any(any(p.get(k, "") != e[0].get(k, "") for k in ("n", "m", "cp"))
                                      for (p, _), e in zip(polys, elev)):
        sys.exit("elev-colonias.json doesn't follow the map's polygons; sample it again")
    cen, pob_tot, pob_fuera = censo(polys)

    grupos = {}
    for i, (p, rings) in enumerate(polys):
        for mk in ("guadalajara", "zapopan"):
            if p.get("m") == mk.capitalize():
                k = (mk, fold(p["n"]))
                g = grupos.setdefault(k, {"n": p["n"], "polys": [], "elev": [], "zonas": set(), "c": collections.Counter()})
                g["polys"].append(i)
                if elev[i][3] not in (None, ""):
                    g["elev"].append(int(elev[i][3]))
                g["zonas"].update(main_zones(p))
                g["c"].update(cen.get(i, {}))

    rows = lee()
    dias = sorted({r["fecha"][:10] for r in rows})
    di = {d: i for i, d in enumerate(dias)}
    cuatro(rows, dias)  # pairs Zapopan's «SIAPA» rows with SIAPA's list, setting r["par"]; same test as siapabot_reportes.py
    carga = lambda r: (r["m"] == "Zapopan" and r["origen"] == "SIAPA" and not r.get("par")  # noqa: E731
                       and "2026-11-01 19" <= r["fecha"] < "2026-11-02")
    fin = {m: max(r["fecha"][:10] for r in rows if r["m"] == m) for m in TOTAL}
    rep = collections.defaultdict(lambda: [0] * len(dias))
    horas = collections.defaultdict(lambda: [0] * 24)  # (mk, colonia) -> by hour, Zapopan's «SIAPA» channel left out
    sin, sin_mapa, excluidos = collections.Counter(), collections.Counter(), 0
    for r in rows:
        if carga(r):
            excluidos += 1
            continue
        mk = "zapopan" if r["m"] == "Zapopan" else "guadalajara"
        if not r["colonia"] or mk not in r["mcol"]:
            sin[r["m"]] += 1
            continue
        k = fold(r["colonia"])
        if mk == "zapopan":
            k = ALIAS_ZAP.get(k, k)
        if (mk, k) not in grupos:
            sin[r["m"]] += 1
            sin_mapa[r["m"]] += 1  # has a colonia name the map doesn't have in that municipio
            continue
        rep[mk, k][di[r["fecha"][:10]]] += 1
        if len(r["fecha"]) >= 13 and not (mk == "zapopan" and r["origen"] == "SIAPA"):
            horas[mk, k][int(r["fecha"][11:13])] += 1

    rot = json.loads(ROT.read_text())

    def cortes(zona, d):
        for p in rot["previous"]:
            if d <= p["until"]:
                return p["zones"].get(zona, [])
        return rot["zones"].get(zona, [])

    def desde_corte(zona, d):
        """Days since the zone's last cut day on or before d (0 = a cut day), per the calendar in force each day."""
        day = dt.date.fromisoformat(d)
        for k in range(8):
            x = day - dt.timedelta(k)
            if x.isoformat() >= rot["start"] and DIAS[x.weekday()] in cortes(zona, x.isoformat()):
                return k
        return None

    colonias = []
    for (mk, k), g in sorted(grupos.items(), key=lambda t: (t[0][0], t[1]["n"])):
        c = g["c"]
        share = {v: round(c[v] / c[v + "_base"], 3) if c[v + "_base"] >= 20 else None for v in VARS}
        serie = rep.get((mk, k), [0] * len(dias))
        colonias.append({
            "n": g["n"], "m": "G" if mk == "guadalajara" else "Z", "p": g["polys"],
            "e": round(st.mean(g["elev"])) if g["elev"] else None,
            "pob": c["pob"], "viv": c["viv"],
            "agua": share["VPH_AGUADV"], "tinaco": share["VPH_TINACO"], "cisterna": share["VPH_CISTER"],
            "z": sorted(g["zonas"], key=int),
            "r": sum(serie), "d": {str(i): v for i, v in enumerate(serie) if v},
        })

    # Rates within each municipio, over colonias with MIN_POB residents or more; «todos» counts every joined report.
    def grupo(cs):
        base = [c for c in cs if c["pob"] >= MIN_POB]
        con_e = [c for c in base if c["e"] is not None]
        pob = sum(c["pob"] for c in base)
        return {"colonias": len(base), "pob": pob, "reportes": sum(c["r"] for c in base),
                "todos": sum(c["r"] for c in cs), "tasa": round(1000 * sum(c["r"] for c in base) / pob, 2) if pob else None,
                "altura": round(st.median(c["e"] for c in con_e)) if con_e else None,
                "rho": spearman([c["e"] for c in con_e], [c["r"] / c["pob"] for c in con_e]) if len(con_e) >= 10 else None}

    rotacion, escalera = {}, {}
    for m in ("G", "Z"):
        cs = [c for c in colonias if c["m"] == m]
        rotacion[m] = {"todas": grupo(cs), "dentro": grupo([c for c in cs if c["z"]]),
                       "fuera": grupo([c for c in cs if not c["z"]])}
        bands = collections.defaultdict(list)
        for c in cs:
            if c["pob"] >= MIN_POB and c["e"] is not None:
                bands[c["e"] // BANDA * BANDA].append(c)
        escalera[m] = []
        for b, v in sorted(bands.items()):
            if len(v) < 5:
                continue
            fila = {"desde": b}
            for clave, sel in (("t", v), ("d", [c for c in v if c["z"]]), ("f", [c for c in v if not c["z"]])):
                fila[clave] = [len(sel), sum(c["pob"] for c in sel), sum(c["r"] for c in sel)]
            escalera[m].append(fila)

    # Hour of the report × elevation tercile, per municipio; terciles split the hours plotted, not all reports.
    reloj = {}
    for m, mk in (("G", "guadalajara"), ("Z", "zapopan")):
        cs = sorted([c for c in colonias if c["m"] == m and c["e"] is not None and sum(horas.get((mk, fold(c["n"])), []))],
                    key=lambda c: c["e"])
        pesos = [sum(horas[mk, fold(c["n"])]) for c in cs]
        corte1, corte2 = sum(pesos) / 3, 2 * sum(pesos) / 3
        acc, tercios = 0, [[], [], []]
        for c, w in zip(cs, pesos):
            tercios[0 if acc < corte1 else 1 if acc < corte2 else 2].append(c)
            acc += w
        reloj[m] = []
        for t in tercios:
            h = [0] * 24
            for c in t:
                for i, v in enumerate(horas[mk, fold(c["n"])]):
                    h[i] += v
            reloj[m].append({"desde": t[0]["e"], "hasta": t[-1]["e"], "colonias": len(t), "horas": h})

    # Reports by days since the colonia's zone last had a cut, against how often each offset occurs in the calendar.
    ciclo = {}
    for m in ("G", "Z"):
        obs, esp = [0] * 7, [0] * 7
        for c in colonias:
            if c["m"] != m or len(c["z"]) != 1 or not c["pob"]:
                continue
            for i, d in enumerate(dias):
                if d > fin["Guadalajara" if m == "G" else "Zapopan"]:
                    continue
                k = desde_corte(c["z"][0], d)
                if k is None or k > 6:
                    continue
                obs[k] += c["d"].get(str(i), 0)
                esp[k] += c["pob"]
        tot_o, tot_e = sum(obs), sum(esp)
        ciclo[m] = {"reportes": obs, "indice": [round((o / tot_o) / (e / tot_e), 2) if e else None for o, e in zip(obs, esp)]}

    return {
        "nota": "Generado por pipelines/cruces.py; no editar a mano.",
        "topo": hashlib.sha256(TOPO.read_bytes()).hexdigest()[:16],
        "dias": dias, "fin": {"G": fin["Guadalajara"], "Z": fin["Zapopan"]},
        "total": {"G": TOTAL["Guadalajara"], "Z": TOTAL["Zapopan"]},
        "sin_unir": {"G": sin["Guadalajara"], "Z": sin["Zapopan"]}, "carga": {"G": 0, "Z": excluidos},
        "sin_mapa": {"G": sin_mapa["Guadalajara"], "Z": sin_mapa["Zapopan"]},
        "poblacion": {"censo": pob_tot, "fuera": pob_fuera},
        "min_pob": MIN_POB, "banda": BANDA,
        "rotacion": rotacion, "escalera": escalera, "reloj": reloj, "ciclo": ciclo,
        "colonias": colonias,
    }


def check():
    d = json.loads(DEST.read_text())
    if d["topo"] != hashlib.sha256(TOPO.read_bytes()).hexdigest()[:16]:
        sys.exit("cruces.json: the colonia map changed; rebuild with research/inegi-2020/")
    n = len(json.loads(TOPO.read_text())["objects"]["colonias"]["geometries"])
    cs = d["colonias"]
    if not cs or any(i >= n for c in cs for i in c["p"]):
        sys.exit("cruces.json: a colonia points past the map")
    if d["total"] != {"G": TOTAL["Guadalajara"], "Z": TOTAL["Zapopan"]}:
        sys.exit("cruces.json: the report lists changed; rebuild with research/inegi-2020/")
    for m in ("G", "Z"):
        unidos = sum(c["r"] for c in cs if c["m"] == m)
        if unidos + d["sin_unir"][m] + d["carga"][m] != d["total"][m]:
            sys.exit(f"cruces.json: {m} reports don't add up ({unidos} + {d['sin_unir'][m]} + {d['carga'][m]} != {d['total'][m]})")
        if d["rotacion"][m]["dentro"]["todos"] + d["rotacion"][m]["fuera"]["todos"] != unidos:
            sys.exit(f"cruces.json: {m}'s rotation split doesn't add up")
    print(f"cruces.json: {len(cs)} colonias, {sum(c['r'] for c in cs)} reports joined, OK")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        out = build()
        DEST.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"wrote {DEST.relative_to(ROOT)}: {len(out['colonias'])} colonias, {DEST.stat().st_size // 1024} KB")
        check()
