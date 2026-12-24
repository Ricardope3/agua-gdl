import json
import tempfile
import unittest
from pathlib import Path

import colonia_pages
import siapa_mapa


class CpEscaping(unittest.TestCase):
    def test_crafted_cp_is_escaped_and_slugged(self):
        rows = json.loads(colonia_pages.COLONIAS.read_bytes())
        rows += [["PRUEBA", "Zapopan", '45000<img src=x onerror=alert(1)>', "1"],
                 ["PRUEBA DOS", "Zapopan", "45000", "1"],
                 ["PRUEBA DOS", "Zapopan", '45000"><img src=x onerror=alert(1)>', "1"]]
        with tempfile.TemporaryDirectory() as d:
            fixture = Path(d) / "colonias_mapa.json"
            fixture.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
            old = colonia_pages.COLONIAS
            colonia_pages.COLONIAS = fixture
            try:
                files = colonia_pages.build()
            finally:
                colonia_pages.COLONIAS = old
        html_out = "".join(t for f, t in files.items() if f.endswith(".html"))
        self.assertNotIn("<img", html_out)
        self.assertIn("&lt;img", files["index.html"])
        self.assertIn("&lt;img", files["municipio-zapopan.html"])
        self.assertFalse([f for f in files if any(c in f for c in '<>"/')], "slug characters leaked into a file name")
        self.assertIn("prueba-dos-zapopan-45000-img-src-x-onerror-alert-1.html", files)


class AreaShares(unittest.TestCase):
    """«% del área» is of the whole colonia: until Dec 2026 the pages split 100 % between the zones
    and hid what falls outside them all (Chapalita: 63 % for a zone that covers 13 %)."""

    def test_shares_are_of_the_whole_colonia(self):
        topo = json.loads(colonia_pages.mapa_colonias.SRC.read_bytes())
        arcs = siapa_mapa.decode_arcs(topo)
        zones = {int(g["properties"]["z"]): siapa_mapa.polygons(g, arcs) for g in topo["objects"]["zonas"]["geometries"]}
        boxes = {z: [siapa_mapa.bbox([p]) for p in polys] for z, polys in zones.items()}
        pieces = {}
        for g in topo["objects"]["colonias"]["geometries"]:
            p = g["properties"]
            pieces.setdefault((p["n"], p["m"], p.get("cp", "")), []).append(siapa_mapa.polygons(g, arcs))
        files, examined, partly = colonia_pages.build(), 0, 0
        for f, text in files.items():
            if not f.endswith(".json"):
                continue
            d = json.loads(text)
            outlines = pieces[d["name"], d["municipio"], d["cp"]]
            if len(d["zones"]) < 2 or len(outlines) > 1:
                continue
            examined += 1
            partly += "outside_share" in d
            pts = list(siapa_mapa.samples(outlines[0], 6000))
            for z in d["zones"]:
                real = 100 * sum(siapa_mapa.inside(pt, zones[z["zone"]], boxes[z["zone"]]) for pt in pts) / len(pts)
                self.assertAlmostEqual(z["share"], real, delta=3, msg=f"{f}: zona {z['zone']}")
            out = 100 * sum(not any(siapa_mapa.inside(pt, zones[z], boxes[z]) for z in zones) for pt in pts) / len(pts)
            self.assertAlmostEqual(d.get("outside_share", 0), out, delta=3, msg=f"{f}: fuera")
            if "outside_share" in d:
                self.assertIn(f"Cerca del {d['outside_share']} % del área queda", files[f[:-5] + ".html"])
        self.assertGreater(examined, 50)
        self.assertGreater(partly, 5)


if __name__ == "__main__":
    unittest.main()
