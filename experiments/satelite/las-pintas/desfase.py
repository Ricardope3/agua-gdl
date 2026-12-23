#!/usr/bin/env python3
"""Which old-collection items still carry Sentinel-2's +1000 (8 Dec 2026, not deployed).

  python3 -I experiments/satelite/las-pintas/desfase.py

Each item from baseline 04.00 that historia.csv reads from Earth Search's older sentinel-2-l2a collection (all of
2022 before December) is set beside Planetary Computer's copy of the same scene over medir.py's window: the median
of the pixel-by-pixel difference. Planetary Computer's raw level stays steady from one date to the next; Earth
Search's sits about 1000 below it where Earth Search took the +1000 out and level with it where it didn't. Prints
each item that is level, unclear or without a copy, then the counts, and exits 1 if the level ones are not exactly
medir.CON_DESFASE. Planetary Computer's SAS token is asked for once and never printed or stored; the windows go to
cache/pc/ (gitignored). METODOS.md §1.
"""
import csv
import json
import os
import site
import sys

sys.path.append(site.getusersitepackages())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import medir as m  # noqa: E402
import radar  # noqa: E402

PC = "https://planetarycomputer.microsoft.com/api"
CARPETA = os.path.join(m.CACHE, "pc")


def main():
    escenas = {e["id"]: e for e in json.load(open(os.path.join(m.CACHE, "escenas-historia.json")))}
    usados = [(r["fecha"], r["escena"]) for r in csv.DictReader(open(os.path.join(m.AQUI, "historia.csv")))
              if r["coleccion"] == "l2a" and r["baseline"] >= "04.00"]
    os.makedirs(CARPETA, exist_ok=True)
    token = radar.pedir(f"{PC}/sas/v1/token/sentinel-2-l2a")["token"]
    cuenta, conserva = {}, set()
    for fecha, ident in usados:
        es = m.ventana(escenas[ident], "B02")
        busca = radar.pedir(f"{PC}/stac/v1/search", {
            "collections": ["sentinel-2-l2a"], "datetime": f"{fecha}T00:00:00Z/{fecha}T23:59:59Z",
            "query": {"s2:mgrs_tile": {"eq": "13QFC"}}, "limit": 10})
        # The copy with Earth Search's own baseline first; a reprocessed one only if that one has no pixels here.
        copias = sorted(busca["features"], key=lambda it: it["properties"].get("s2:processing_baseline") != "04.00")
        dif, de = None, None
        for it in copias:
            ruta = os.path.join(CARPETA, it["id"] + "_B02.asc")
            if not os.path.exists(ruta):
                m.correr([m.gdal("gdal_translate"), "-q", "-projwin", str(m.XMIN), str(m.YMAX), str(m.XMAX),
                          str(m.YMIN), "-tr", "10", "10", "-r", "nearest", "-of", "AAIGrid",
                          "/vsicurl/" + it["assets"]["B02"]["href"] + "?" + token, ruta + ".part"])
                os.replace(ruta + ".part", ruta)
                if os.path.exists(ruta + ".part.aux.xml"):
                    os.remove(ruta + ".part.aux.xml")
            pc = m.leer_asc(ruta)
            ok = (pc > 0) & (es > 0)
            if ok.sum() >= 1000:
                dif, de = float(np.median(pc[ok] - es[ok])), it["properties"].get("s2:processing_baseline")
                break
        if dif is None:
            clase = "no copy"
        elif abs(dif) < 50:
            clase = "level"
            conserva.add(ident)
        elif abs(dif - 1000) < 50:
            clase = "1000 below"
        else:
            clase = "unclear"
        cuenta[clase] = cuenta.get(clase, 0) + 1
        if clase != "1000 below" or de != "04.00":
            print(fecha, ident, clase, "" if dif is None else f"(median difference {dif:+.0f} DN, copy {de})")
    print(len(usados), "items:", ", ".join(f"{v} {k}" for k, v in sorted(cuenta.items())))
    if conserva != m.CON_DESFASE:
        print("CON_DESFASE disagrees: add", sorted(conserva - m.CON_DESFASE), "drop", sorted(m.CON_DESFASE - conserva))
        sys.exit(1)
    print("CON_DESFASE matches")


if __name__ == "__main__":
    main()
