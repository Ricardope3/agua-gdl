"""Rebuilds experiments/contamina-nestle/retc-santiago-2004-2024.csv from SEMARNAT's own yearly workbooks and compares the two. Standard library only.

1. Download http://sinat.semarnat.gob.mx/retc/retc/RETC_Verificado_2004-2024.zip (29,618,132 bytes, Last-Modified 19 Jan 2026,
   sha256 e61bac509d9e452e863bbbe9cefd6d62c4fd625aeac293a9a59062463be9d663) and unzip it in a folder of its own.
2. python3 -I pruebas/origen.py FOLDER experiments/contamina-nestle/retc-santiago-2004-2024.csv [--rows YEAR NRA [YEAR NRA …]]
--rows also prints those registrations' rows for those years as they stand in the workbook: name, address and coordinates, then row number, substance, value, unit.
"""
import csv, pathlib, re, sys, unicodedata, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
MUN = {"el salto": "El Salto", "juanacatlan": "Juanacatlán", "zapotlanejo": "Zapotlanejo", "poncitlan": "Poncitlán", "ocotlan": "Ocotlán"}
MET = ("arsenico", "cadmio", "cromo", "mercurio", "niquel", "plomo")


def sin(s):
    return re.sub(r"\s+", " ", "".join(c for c in unicodedata.normalize("NFD", (s or "").lower().strip()) if unicodedata.category(c) != "Mn"))


def filas(libro):  # sheet, row number, {column letter: value}
    z = zipfile.ZipFile(libro)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for _, el in ET.iterparse(z.open("xl/sharedStrings.xml")):
            if el.tag == M + "si":
                ss.append("".join(t.text or "" for t in el.iter(M + "t")))
                el.clear()
    rel = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    for hoja in ET.fromstring(z.read("xl/workbook.xml")).iter(M + "sheet"):
        t = rel[hoja.get(RID)]
        t = t.lstrip("/") if t.startswith("/") else "xl/" + t
        if "worksheets" not in t:
            continue
        for _, el in ET.iterparse(z.open(t)):
            if el.tag != M + "row":
                continue
            d = {}
            for c in el.iter(M + "c"):
                v, col = c.find(M + "v"), re.match(r"[A-Z]+", c.get("r")).group()
                if c.get("t") == "s" and v is not None:
                    d[col] = ss[int(v.text)]
                elif c.get("t") == "inlineStr":
                    d[col] = "".join(x.text or "" for x in c.iter(M + "t"))
                elif v is not None:
                    d[col] = v.text
            yield hoja.get("name"), int(el.get("r")), d
            el.clear()


def lee(arg):  # one year: [(row number, registration, municipality, group, kg, unit)] and the rows asked for with --rows
    carpeta, año, pide = arg
    libro = next(pathlib.Path(carpeta).rglob(f"retc {año}.xlsx"))
    gen, emis, hdr, sale, lineas = {}, [], {}, [], []
    for hoja, n, d in filas(libro):
        inv = {sin(v): k for k, v in d.items() if v} if hoja not in hdr else {}
        if "nra" in inv and len(inv) > 8:
            hdr[hoja] = inv
            continue
        h = hdr.get(hoja)
        if not h:
            continue
        if "agua" in h:
            emis.append((hoja, n, {k: d.get(col) for k, col in h.items()}))
        else:
            nra = (d.get(h["nra"]) or "").strip()
            mk, ek = (next((k for k in h if t(k)), None) for t in (lambda k: "municipio" in k, lambda k: k in ("estado", "entidad federativa")))
            if nra:
                gen[nra] = (d.get(h[mk]) if mk else "", d.get(h[ek]) if ek else "")
                if (año, nra) in pide:
                    lineas.append(f"{libro.name}, sheet «{hoja}», row {n}: " + " | ".join(v.strip() for v in d.values() if (v or "").strip()))
    for hoja, n, r in emis:
        nra = (r.get("nra") or "").strip()
        if sin(r.get("estado") or r.get("entidad federativa") or gen.get(nra, ("", ""))[1]) != "jalisco":
            continue
        muni = MUN.get(sin(r.get("municipio") or gen.get(nra, ("", ""))[0]))
        sust = (r.get("sustancia") or r.get("descripcion") or "").strip()
        grupo = "metales" if sin(sust).startswith(MET) else "cianuro" if sin(sust).startswith("cianuro") else None
        v = (r.get("agua") or "").strip()
        if not muni or not grupo or v in ("", "-") or not float(v):
            continue
        u = (r.get("unidad") or "").strip().lower()
        assert u.startswith(("ton", "kg")), (año, n, u)
        sale.append(((str(año), nra, muni, grupo), float(v) * (1000 if u.startswith("ton") else 1), u))
        if (año, nra) in pide:
            lineas.append(f"{libro.name}, sheet «{hoja}», row {n}: {sust} = {float(v):.12g} {u}")
    return sale, lineas


def main():
    p = sys.argv[4:] if "--rows" in sys.argv else []
    pide = {(int(a), n) for a, n in zip(p[::2], p[1::2])}
    tot, munis, unidades = defaultdict(float), defaultdict(int), defaultdict(int)
    with ProcessPoolExecutor() as pool:
        for sale, lineas in pool.map(lee, [(sys.argv[1], año, pide) for año in range(2004, 2025)]):
            if lineas:
                print("\n".join(lineas))
            for clave, kg, u in sale:
                tot[clave] += kg
                munis[clave[2]] += 1
                unidades[u] += 1
    csv_ = {(r["año"], r["nra"], r["municipio"], r["grupo"]): float(r["kg"]) for r in csv.DictReader(open(sys.argv[2], encoding="utf-8"))}
    for nombre, t in (("SEMARNAT's workbooks", tot), ("published CSV", csv_)):
        print(f"{nombre}: {len(t)} rows, {len({k[1] for k in t})} establishments, {sum(t.values()):,.2f} kg")
    print("only in the workbooks:", sorted(set(tot) - set(csv_)), "· only in the CSV:", sorted(set(csv_) - set(tot)))
    print("values that differ:", sum(abs(tot[k] - csv_[k]) > 0.00011 for k in set(tot) & set(csv_)))
    print(f"workbook rows: {sum(munis.values()):,} · " + ", ".join(f"{m} {munis.get(m, 0):,}" for m in MUN.values()) + " · units: " + ", ".join(f"{u} {n}" for u, n in sorted(unidades.items(), key=lambda x: -x[1])))


if __name__ == "__main__":
    main()
