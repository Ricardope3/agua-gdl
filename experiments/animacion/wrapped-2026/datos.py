"""Figures for the Agua GDL 2026 wrapped script, computed from the repo's raw files.

python3 experiments/animacion/wrapped-2026/datos.py  -> prints datos.json beside this file
Every number in guion.md comes from here; nothing is typed by hand.
"""
import csv, json, statistics, collections
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
W = REPO / "web"

sb = json.loads((W / "datos/siapabot-reportes.json").read_text())
zr = json.loads((W / "datos/zapopan-reportes.json").read_text())
gcsv = list(csv.DictReader(open(W / "datos/guadalajara-reportes.csv", encoding="utf-8")))
zcsv = list(csv.DictReader(open(W / "datos/zapopan-reportes.csv", encoding="utf-8")))
pipas = list(csv.DictReader(open(W / "datos/zapopan-pipas-por-dia.csv", encoding="utf-8")))
amon = list(csv.DictReader(open(W / "datos/siapa-dg-135-2026-amoniacal.csv", encoding="utf-8")))
pub = json.loads((W / "publicaciones.json").read_text())["publicaciones"]
rot = json.loads((REPO / "api/data/rotation.json").read_text())

d = {}

# Official reports (transparency answers)
assert len(gcsv) == sb["total"]["Guadalajara"], (len(gcsv), sb["total"])
assert len(zcsv) == sb["total"]["Zapopan"] == zr["total"], (len(zcsv), zr["total"])
d["reportes_oficiales"] = {
    "Guadalajara": len(gcsv), "Zapopan": len(zcsv), "suma": len(gcsv) + len(zcsv),
    "rango": sb["rango"], "pico": sb["pico"], "fuentes": sb["fuentes"],
}
for m, (a, b) in sb["rango"].items():
    import datetime as dt
    d["reportes_oficiales"].setdefault("dias", {})[m] = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days + 1
d["zapopan_estatus"] = dict(zr["estatus"])
assert sum(d["zapopan_estatus"].values()) == zr["total"]
d["zapopan_en_proceso_pct"] = round(100 * d["zapopan_estatus"]["En proceso"] / zr["total"], 1)

top = sorted(sb["colonias"], key=lambda c: -c["reportes"])[:5]
d["top5_colonias_oficial"] = [(c["colonia"], {"Z": "Zapopan", "G": "Guadalajara"}[c["m"]], c["reportes"]) for c in top]
d["colonias_con_reporte_oficial"] = {m: sum(1 for c in sb["colonias"] if c["m"] == k) for k, m in (("Z", "Zapopan"), ("G", "Guadalajara"))}

# Zapopan pipas
d["pipas_zapopan"] = {
    "dias": len(pipas), "desde": pipas[0]["dia"], "hasta": pipas[-1]["dia"],
    "pipas": sum(int(r["pipas"]) for r in pipas),
    "litros": sum(int(r["litros"]) for r in pipas if r["litros"]),
    "pico": max(((r["dia"], int(r["pipas"])) for r in pipas), key=lambda x: x[1]),
}

# Ammonia, raw water to Planta 1 (Agua GDL reading of SIAPA DG-135/2026, Gráfico 1, p. 5)
col = "lectura_agua_gdl_grafico_1_pag_5_mg_l"
v = [(r["mes"], float(r[col])) for r in amon]
hasta22 = max(x for m, x in v if m < "2023")
mx = max(v, key=lambda x: x[1])
assert mx == ("2026-01", 3.62), mx
assert dict(v)["2024-07"] == 2.18
d["amoniaco"] = {"meses": len(v), "max_hasta_2022": hasta22, "max": mx, "veces_limite": round(mx[1] / 0.5, 1),
                 "meses_sobre_limite_2026": [m for m, x in v if m >= "2026" and x > 0.5],
                 "max_por_anio": {a: max((x, m) for m, x in v if m[:4] == a) for a in sorted({m[:4] for m, _ in v})}}
assert d["amoniaco"]["max_por_anio"]["2025"] == (2.28, "2025-12")

# Public posts on /reportes
dias = [p["dias"] for p in pub if isinstance(p.get("dias"), (int, float))]
mun = collections.Counter()
cols = set()
for p in pub:
    for k in p.get("colonias") or []:
        cols.add(k)
    for m in {k.split("|")[1] for k in p.get("colonias") or []}:
        mun[m] += 1
d["publicaciones"] = {
    "total": len(pub), "desde": min(p["fecha"] for p in pub), "hasta": max(p["fecha"] for p in pub),
    "colonias": len(cols), "por_municipio": mun.most_common(5),
    "con_dias": len(dias), "mediana_dias": statistics.median(dias), "max_dias": max(dias),
    "dos_semanas_o_mas": sum(x >= 14 for x in dias),
}

d["rotacion"] = {"inicio": rot["start"], "fin_supuesto": rot["end"], "zonas": rot["zones"] if isinstance(rot["zones"], int) else len(rot["zones"]), "fuente": rot["source"]}

(AQUI / "datos.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(json.dumps(d, ensure_ascii=False, indent=1))

assert round(533 / d["reportes_oficiales"]["dias"]["Zapopan"], 1) == 25.4
assert d["top5_colonias_oficial"][0] == ("LOMAS DE LA PRIMAVERA", "Zapopan", 533)
assert d["publicaciones"]["mediana_dias"] == 15 and d["publicaciones"]["dos_semanas_o_mas"] == 787
