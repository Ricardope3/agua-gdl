"""Metals and cyanide that companies in El Salto, Juanacatlán, Zapotlanejo, Poncitlán and Ocotlán reported releasing to water in SEMARNAT's RETC, 2004–2024.

Usage: python3 experiments/contamina-nestle/retc_santiago.py [retc-jalisco-agua-2004-2024.csv]
The input (4,286 rows) was cut from SEMARNAT's public «RETC_Verificado_2004-2024.zip» and stays in the private research repo.
Writes retc-santiago-2004-2024.csv beside this script: one row per year, establishment and group, in kg (ton x 1000, kg x 1, g / 1000).
Metals are the substances whose name starts Arsénico, Cadmio, Cromo, Mercurio, Níquel or Plomo (our grouping, as in retc.py).
These are the companies' own reports. Several single years are far above the rest of the same company: possible unit errors, not checked with SEMARNAT.
"""
import csv, pathlib, sys, unicodedata
from collections import defaultdict

SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path.home() / "agua-gdl/research/transparency/verification-2026-11-29-audit/sourcing/retc/retc-jalisco-agua-2004-2024.csv")
MET = ("arsenico", "cadmio", "cromo", "mercurio", "niquel", "plomo")
MUN = {"el salto": "El Salto", "juanacatlan": "Juanacatlán", "zapotlanejo": "Zapotlanejo", "poncitlan": "Poncitlán", "ocotlan": "Ocotlán"}
sin = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.lower().strip()) if unicodedata.category(c) != "Mn")


def kg(u):
    u = u.strip().lower()
    return 1000.0 if u.startswith("ton") else 1.0 if u.startswith("kg") else 0.001 if u in ("g", "g/año") else None


tot, sus, nom = defaultdict(float), defaultdict(lambda: defaultdict(float)), {}
rows = list(csv.DictReader(SRC.open(encoding="utf-8-sig")))
assert len(rows) == 4286, len(rows)
for r in rows:
    m = MUN.get(sin(r["municipio"]))
    s = sin(r["sustancia"])
    g = "metales" if s.startswith(MET) else "cianuro" if s.startswith("cianuro") else None
    if not m or not g or r["agua"].strip() in ("", "-"):
        continue
    f = kg(r["unidad"])
    assert f is not None, r["unidad"]
    v = float(r["agua"]) * f
    if not v:
        continue
    k = (r["year"], r["NRA"].strip(), m, g)
    tot[k] += v
    sus[k][r["sustancia"].strip()] += v
    nom[k] = r["nombre"].strip()
out = pathlib.Path(__file__).parent / "retc-santiago-2004-2024.csv"
with out.open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["año", "nra", "nombre_en_el_registro", "municipio", "grupo", "kg", "sustancias_kg"])
    for k in sorted(tot):
        w.writerow([k[0], k[1], nom[k], k[2], k[3], f"{tot[k]:.4f}", "; ".join(f"{s}={x:.4f}" for s, x in sorted(sus[k].items()))])
print(len(tot), "rows,", len({k[1] for k in tot}), "establishments,", round(sum(tot.values()), 2), "kg")
