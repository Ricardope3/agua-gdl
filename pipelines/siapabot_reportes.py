"""Writes web/datos/siapabot-reportes.json, the counts behind /siapabot-reportes, from the lists of «Falta de agua»
reports that the Ayuntamientos of Zapopan and Guadalajara and SIAPA delivered through the PNT.

--check fails when the JSON is out of date or a CSV no longer adds up.

Zapopan: web/datos/zapopan-reportes.csv (see pipelines/zapopan_reportes.py), folio 140292426004981, 9,828 rows,
15 Oct to 4 Nov 2026; channel «SIAPA» is one of nine «Origen» values.
Guadalajara: web/datos/guadalajara-reportes.csv, our transcription of the annex to oficio DTBP/DAI/11078/2026
(exp. DAI/9234/2026, folio 140284626008421, 1 Dec 2026): 302 pages printed from a spreadsheet with Folio, Reporte,
Ubicación, Origen and Fecha de Reporte. The PDF is never published: its Ubicación carries street and house number.
The CSV keeps every record (10,265, 34 a page) but only the colonia and municipio from Ubicación: blank where the
field held a street, a house number or a shop's name instead (68 rows). Channel «API-SIAPA» on 9,666 rows; the rest
are Teléfono 070, GuaZap, Presencial, Regidor and Atención Ciudadana. Wrapped rows carry their time on a later line
(SIAPAGDL00005426, GUMX00577602): checked on the page images, 224 and 293.
Neither list says what its date is (registration is likelier than the day the water went); the page says «fecha del
registro en la lista». Neither says that «SIAPA» or «API-SIAPA» means the SIAPA's bot: the page says what the lists say.
Colonias are joined to SIAPA's map by folded name within each municipio, as zapopan_reportes.py does (its ALIAS too).

SIAPA: web/datos/siapa-reportes.csv, our transcription of the list of «SIAPABOT» reports that SIAPA delivered with
oficio UT/2709/2026 (exp. UT/SIAPA/1203/2026, folio 140279226001293, 2 Dec 2026), pp. 5-457: 21,740 rows, 23 Oct
15:48 to 19 Nov, folio, date, concepto and status, no location. The municipio is the folio's letters (SIAPAGDL,
SIAPAZAP, SIAPATLQ, SIAPATON); the list never labels them; 16 rows carry other letters and stay blank.
The three lists overlap. A Guadalajara «API-SIAPA» row with the same folio as a SIAPA row and a time within 300 s is
one report (all such pairs are 0 s apart); a Zapopan «SIAPA» row 0-180 s after a SIAPAZAP row is one report, paired
one to one in time order (folios differ). «cuatro» counts each report once per municipio and day; it leaves out
Zapopan's «SIAPA» rows of 1 Nov from 19 h, a bulk load whose time is the load's, which likely repeat SIAPA rows of
earlier days (the research consolidation, research/transparency/verification-2026-12-02-answers/consolidado/).
"""
import collections
import csv
import datetime as dt
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from zapopan_reportes import ALIAS as ALIAS_ZAP, SIN_COLONIA, fold, main_zones  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZAP = ROOT / "web/datos/zapopan-reportes.csv"
GDL = ROOT / "web/datos/guadalajara-reportes.csv"
DEST = ROOT / "web/datos/siapabot-reportes.json"
TOPO = ROOT / "web/colonias_siapa.topo.json"
SIA = ROOT / "web/datos/siapa-reportes.csv"
TOTAL = {"Zapopan": 9828, "Guadalajara": 10265}
TOTAL_SIA = {"zapopan": 7208, "guadalajara": 9465, "tlaquepaque": 2779, "tonala": 2272, "": 16}
CUATRO = {"zapopan": "Zapopan", "guadalajara": "Guadalajara", "tlaquepaque": "Tlaquepaque", "tonala": "Tonalá"}
MAX_GB, MAX_ZB = 300, 180
CASI_VACIO = 20  # fewer SIAPA rows than this in a day: «la lista del SIAPA casi no tiene reportes ese día»
SIAPA = {"Zapopan": "SIAPA", "Guadalajara": "API-SIAPA"}
ORIGENES_GDL = {"API-SIAPA", "Teléfono 070", "GuaZap", "Presencial", "Regidor", "Atención Ciudadana"}
FECHA_GDL = re.compile(r"2026-(10-(1[5-9]|2\d|3[01])|11-([0-2]\d|30))( \d\d:\d\d:\d\d)?")
# A street or house number where the colonia should be: the CSV must never carry one.
DIRECCION = re.compile(r"\d{3,}|[#/,]|^(C\.|CALLE|AV\.?|AVENIDA|PRIV\.?|PRIVADA|AND\.?|ANDADOR|CERRADA|CALZ\.?|CALZADA|BLVD\.?) ",
                       re.I)
DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def lee():
    out = []
    with ZAP.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            col = "" if r["colonia"] in SIN_COLONIA else r["colonia"]
            out.append(dict(m="Zapopan", folio=r["folio"], fecha=r["fecha"].replace("/", "-"), colonia=col,
                            mcol="zapopan", origen=r["origen"]))
    with GDL.open(encoding="utf-8", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            if not FECHA_GDL.fullmatch(r["fecha"]) or r["origen"] not in ORIGENES_GDL:
                sys.exit(f"{GDL.name}:{n}: {r['folio']} has a bad fecha or origen")
            if DIRECCION.search(r["colonia"]):
                sys.exit(f"{GDL.name}:{n}: {r['folio']}'s colonia looks like a street or house number")
            out.append(dict(m="Guadalajara", folio=r["folio"], fecha=r["fecha"], colonia=r["colonia"],
                            mcol=r["municipio"] or "guadalajara", origen=r["origen"]))
    return out


def cuatro(rows, dias):
    """Reports by municipio and day across the three lists, each counted once (see the docstring)."""
    t = lambda s: dt.datetime.fromisoformat(s)  # noqa: E731
    with SIA.open(encoding="utf-8", newline="") as f:
        sia = list(csv.DictReader(f))
    n = collections.Counter(r["municipio"] for r in sia)
    if dict(n) != TOTAL_SIA:
        sys.exit(f"{SIA.name}: {dict(n)}, expected {TOTAL_SIA}")
    for r in sia:
        r["t"] = t(r["fecha"])
    por_folio = collections.defaultdict(list)
    for b in sia:
        por_folio[b["folio"]].append(b)
    usados, gb, sin_par = set(), 0, collections.Counter()
    for g in rows:
        if g["m"] != "Guadalajara" or g["origen"] != "API-SIAPA":
            continue
        g["t"] = t(g["fecha"])
        cands = [b for b in por_folio.get(g["folio"], []) if id(b) not in usados]
        if cands:
            b = min(cands, key=lambda b: abs((b["t"] - g["t"]).total_seconds()))
            if abs((b["t"] - g["t"]).total_seconds()) <= MAX_GB:
                usados.add(id(b))
                gb += 1
                continue
        sin_par[g["fecha"][:10]] += 1
    pool = sorted((b for b in sia if b["municipio"] == "zapopan"), key=lambda b: b["t"])
    zb, j0 = 0, 0
    zs = sorted((r for r in rows if r["m"] == "Zapopan" and r["origen"] == "SIAPA"), key=lambda r: r["fecha"])
    for z in zs:
        z["t"] = t(z["fecha"])
        while j0 < len(pool) and (z["t"] - pool[j0]["t"]).total_seconds() > MAX_ZB:
            j0 += 1
        j = j0
        while j < len(pool) and pool[j]["t"] <= z["t"]:
            if id(pool[j]) not in usados:
                usados.add(id(pool[j]))
                z["par"] = True
                zb += 1
                break
            j += 1
    carga = lambda r: (r["m"] == "Zapopan" and r["origen"] == "SIAPA" and not r.get("par")  # noqa: E731
                       and "2026-11-01 19" <= r["fecha"] < "2026-11-02")
    di = {d: i for i, d in enumerate(dias)}
    serie = {m: [0] * len(dias) for m in CUATRO.values()}
    excluidos = 0
    for r in rows:
        if carga(r):
            excluidos += 1
            continue
        serie[r["m"]][di[r["fecha"][:10]]] += 1
    sin_municipio = 0
    for b in sia:
        if id(b) in usados:
            continue
        if not b["municipio"]:
            sin_municipio += 1
            continue
        serie[CUATRO[b["municipio"]]][di[b["fecha"][:10]]] += 1
    inicio = min(b["fecha"] for b in sia)
    # Days SIAPA's list barely covers (28 Oct: 10 rows, 29 Oct: none): for the municipios it alone covers, a gap.
    por_dia = collections.Counter(b["fecha"][:10] for b in sia)
    for m in ("Tlaquepaque", "Tonalá"):
        serie[m] = [None if d < inicio[:10] or por_dia[d] < CASI_VACIO else v for d, v in zip(dias, serie[m])]
    total = len(rows) + len(sia) - gb - zb
    return {
        "fuente": {"folio": "140279226001293", "oficio": "UT/2709/2026", "expediente": "UT/SIAPA/1203/2026",
                   "fecha": "2026-12-02", "csv": "/datos/siapa-reportes.csv"},
        "total_siapa": len(sia),
        "siapa_por_municipio": {CUATRO.get(k, "sin letras"): v for k, v in n.most_common()},
        "estatus_siapa": collections.Counter(b["estatus"].lower() for b in sia).most_common(),
        "inicio_siapa": inicio,
        "pares": {"Guadalajara": gb, "Zapopan": zb},
        # Guadalajara «API-SIAPA» rows with no row of SIAPA's list at the same folio and time: all, and by day.
        "sin_par_guadalajara": {"total": sum(sin_par.values()), "por_dia": dict(sorted(sin_par.items()))},
        "distintos": [total - excluidos, total],
        "carga_zapopan": excluidos,
        "sin_municipio": sin_municipio,
        # The municipio's own list covers these days; outside them a count is SIAPA's list alone.
        "lista_propia": {"Zapopan": [dias[0], "2026-11-04"], "Guadalajara": [dias[0], dias[-1]],
                         "Tlaquepaque": None, "Tonalá": None},
        "siapa_por_dia": [por_dia[d] for d in dias],
        "casi_vacio": CASI_VACIO,
        "serie": serie,
        # Colour scales: Zapopan and Guadalajara share one, Tlaquepaque and Tonalá another (they report far less).
        "grupos": [["Zapopan", "Guadalajara"], ["Tlaquepaque", "Tonalá"]],
    }


def build():
    rows = lee()
    for m, t in TOTAL.items():
        n = sum(1 for r in rows if r["m"] == m)
        if n != t:
            sys.exit(f"{m}: {n} rows, expected {t}")
    if len({r["folio"] for r in rows}) != len(rows):
        sys.exit("repeated folios")

    topo = json.loads(TOPO.read_text())
    mapa = {"zapopan": collections.defaultdict(list), "guadalajara": collections.defaultdict(list)}
    for g in topo["objects"]["colonias"]["geometries"]:
        p = g["properties"]
        for mk in mapa:
            if mk.capitalize() in p.get("m", ""):
                mapa[mk][fold(p["n"])].append(p)

    dias = sorted({r["fecha"][:10] for r in rows})
    # Streaks count list days as calendar days: the lists must cover every day between their ends.
    d0 = dt.date.fromisoformat(dias[0])
    if dias != [(d0 + dt.timedelta(i)).isoformat() for i in range(len(dias))]:
        sys.exit("a day is missing from both lists: streaks would join across it")
    di = {d: i for i, d in enumerate(dias)}
    # dia × municipio × (siapa | otros)
    serie = {m: {"siapa": [0] * len(dias), "otros": [0] * len(dias)} for m in TOTAL}
    horas = {m: {"siapa": [0] * 24, "otros": [0] * 24} for m in TOTAL}
    semana = {m: [[0] * 24 for _ in range(7)] for m in TOTAL}
    origen = {m: collections.Counter() for m in TOTAL}
    grupos = {}
    sin_colonia = collections.Counter()
    fuera = collections.Counter()
    for r in rows:
        m, d = r["m"], r["fecha"][:10]
        canal = "siapa" if r["origen"] == SIAPA[m] else "otros"
        serie[m][canal][di[d]] += 1
        origen[m][r["origen"]] += 1
        if len(r["fecha"]) >= 13:
            h = int(r["fecha"][11:13])
            horas[m][canal][h] += 1
            semana[m][dt.date.fromisoformat(d).weekday()][h] += 1
        if not r["colonia"]:
            sin_colonia[m] += 1
            continue
        mk = "zapopan" if "zapopan" in r["mcol"] else "guadalajara" if "guadalajara" in r["mcol"] else None
        if mk is None or (m == "Guadalajara" and mk == "zapopan") or (m == "Zapopan" and mk != "zapopan"):
            fuera[m] += 1  # a Guadalajara report outside the city (Tlaquepaque, Tonalá, Zapopan): counted, not mapped
            continue
        k = fold(r["colonia"])
        if mk == "zapopan":
            k = ALIAS_ZAP.get(k, k)
        g = grupos.setdefault((mk, k), {"n": 0, "siapa": 0, "dias": collections.Counter(), "escrito": collections.Counter()})
        g["n"] += 1
        g["siapa"] += canal == "siapa"
        g["dias"][di[d]] += 1
        g["escrito"][r["colonia"]] += 1

    def racha(ix):
        best, ini = [0, None, None], None
        for j, i in enumerate(ix):
            ini = i if j == 0 or i != ix[j - 1] + 1 else ini
            if i - ini + 1 > best[0]:
                best = [i - ini + 1, ini, i]
        return best

    colonias = []
    for (mk, k), g in grupos.items():
        polys = mapa[mk].get(k, [])
        zonas = sorted({z for p in polys for z in main_zones(p)}, key=int)
        escrito = [e for e, _ in sorted(g["escrito"].items(), key=lambda x: (-x[1], x[0]))]
        colonias.append({
            "m": "Z" if mk == "zapopan" else "G",
            "colonia": polys[0]["n"] if polys else escrito[0].upper(),
            "clave": k if polys else None,
            "reportes": g["n"],
            "siapa": g["siapa"],
            "zonas": zonas,
            "poligonos": len(polys),
            # [day index, reports] for each day with any: the map's day-by-day layer.
            "dias": sorted(g["dias"].items()),
            # The longest run of consecutive days with at least one report: [days, first index, last index].
            "racha": racha(sorted(g["dias"])),
        })
    colonias.sort(key=lambda c: (-c["reportes"], c["colonia"]))

    def rango(m, canal=None):
        ds = [d for d in dias if (serie[m]["siapa"][di[d]] if canal == "siapa" else serie[m]["siapa"][di[d]] + serie[m]["otros"][di[d]])]
        return [ds[0], ds[-1]] if ds else None

    comun = [max(rango("Zapopan", "siapa")[0], rango("Guadalajara", "siapa")[0]),
             min(rango("Zapopan", "siapa")[1], rango("Guadalajara", "siapa")[1])]
    sin_siapa = {m: [d for d in dias if rango(m, "siapa")[0] <= d <= rango(m, "siapa")[1] and serie[m]["siapa"][di[d]] == 0]
                 for m in TOTAL}
    pico = {m: max(((serie[m]["siapa"][i] + serie[m]["otros"][i]), dias[i]) for i in range(len(dias))) for m in TOTAL}
    zonas = {m: collections.Counter() for m in "ZG"}
    for c in colonias:
        if c["clave"]:
            zonas[c["m"]][" y ".join(c["zonas"]) if len(c["zonas"]) < 3 else "varias"] += c["reportes"]
    return {
        "fuentes": {
            "Zapopan": {"folio": "140292426004981", "oficio": "11000000/CER.CIU/2026/0878", "fecha": "2026-11-06",
                        "notificacion": {"oficio": "02050000/2026/7942", "fecha": "2026-11-17"},
                        "pdf": "/datos/zapopan-respuesta-140292426004981.pdf", "csv": "/datos/zapopan-reportes.csv",
                        "canal_siapa": "SIAPA"},
            "Guadalajara": {"folio": "140284626008421", "oficio": "DTBP/DAI/11078/2026", "expediente": "DAI/9234/2026",
                            "fecha": "2026-12-01", "csv": "/datos/guadalajara-reportes.csv", "canal_siapa": "API-SIAPA"},
        },
        "dias": dias,
        "total": {m: TOTAL[m] for m in TOTAL},
        "rango": {m: rango(m) for m in TOTAL},
        "rango_siapa": {m: rango(m, "siapa") for m in TOTAL},
        "comun": comun,
        "sin_siapa": sin_siapa,
        "pico": {m: {"dia": pico[m][1], "n": pico[m][0]} for m in TOTAL},
        "origen": {m: origen[m].most_common() for m in TOTAL},
        "serie": serie,
        "horas": horas,
        "semana": semana,
        "dias_semana": DIAS_SEMANA,
        "sin_colonia": dict(sin_colonia),
        "fuera_del_municipio": dict(fuera),
        "por_zona": {m: zonas[m].most_common() for m in zonas},
        "colonias": colonias,
        "cuatro": cuatro(rows, dias),
    }


def main():
    out = build()
    text = json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"
    on_map = sum(1 for c in out["colonias"] if c["clave"])
    c4 = out["cuatro"]
    summary = (f"three lists: {c4['distintos'][0]}-{c4['distintos'][1]} distinct (pairs {c4['pares']}); "
               f"{sum(out['total'].values())} reports, {len(out['dias'])} days, {len(out['colonias'])} colonias "
               f"({on_map} on SIAPA's map), shared SIAPA window {out['comun'][0]} to {out['comun'][1]}")
    if "--check" in sys.argv:
        if not DEST.exists() or DEST.read_text() != text:
            sys.exit(f"{DEST.relative_to(ROOT)} is out of date: run python3 pipelines/siapabot_reportes.py")
        print(f"{DEST.relative_to(ROOT)} up to date: {summary}")
        return
    DEST.write_text(text)
    print(f"wrote {DEST.relative_to(ROOT)}: {summary}, {DEST.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
