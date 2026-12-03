"""Read-only independent check of the Ocotlán RETC note; never writes source data."""
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "research/nestle-jalisco-2026-11-25/captures/retc-nestle-jalisco-2004-2024.csv"
NRA = "NMEML1406311"
YEARS = tuple(str(year) for year in range(2013, 2019))
METALS = ("Arsénico", "Cadmio", "Cromo", "Mercurio", "Níquel", "Plomo")
FACTORS = {
    "ton": Decimal("1000"),
    "ton/año": Decimal("1000"),
    "kg": Decimal("1"),
    "kg/año": Decimal("1"),
    "g": Decimal("0.001"),
}

def rounded(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

with SOURCE.open(encoding="utf-8", newline="") as handle:
    rows = list(csv.DictReader(handle))
assert len(rows) == 87, len(rows)

totals = defaultdict(Decimal)
substances = defaultdict(lambda: defaultdict(Decimal))
municipalities = set()
units = set()
for row in rows:
    if row["NRA"] != NRA or row["year"] not in YEARS:
        continue
    municipalities.add(row["municipio"])
    group = "metals" if row["sustancia"].startswith(METALS) else "cyanide" if row["sustancia"].startswith("Cianuro") else None
    if group is None:
        continue
    unit = row["unidad"].strip().lower()
    assert unit in FACTORS, (row["year"], row["sustancia"], unit)
    units.add(unit)
    raw = row["agua"].strip()
    value = Decimal("0") if raw in ("", "-") else Decimal(raw) * FACTORS[unit]
    if not value:
        continue
    key = (row["year"], group)
    totals[key] += value
    substances[key][row["sustancia"]] += value

print(f"source={SOURCE}")
print(f"NRA={NRA}; municipalities={sorted(municipalities)}; units={sorted(units)}")
for year in YEARS:
    for group in ("metals", "cyanide"):
        exact = totals[(year, group)]
        print(f"{year} {group}: exact={exact} kg; rounded={rounded(exact)} kg")
        for substance, value in sorted(substances[(year, group)].items()):
            print(f"  {substance}: {value} kg")

metals = sum((totals[(year, "metals")] for year in YEARS), Decimal("0"))
cyanide = sum((totals[(year, "cyanide")] for year in YEARS), Decimal("0"))
combined = metals + cyanide
print(f"TOTAL metals: exact={metals} kg; rounded={rounded(metals)} kg")
print(f"TOTAL cyanide: exact={cyanide} kg; rounded={rounded(cyanide)} kg")
print(f"TOTAL combined: exact={combined} kg; rounded={rounded(combined)} kg")
print(f"note components match: metals={rounded(metals) == Decimal('61.51')}; cyanide={rounded(cyanide) == Decimal('21.14')}; combined={rounded(combined) == Decimal('82.65')}")
