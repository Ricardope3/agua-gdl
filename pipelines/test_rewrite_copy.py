import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location(
    "rewrite_copy", pathlib.Path(__file__).resolve().parent.parent / "scripts/rewrite_copy.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

PAGE = """<html><head><title>Agua GDL · Prueba</title></head><body>
<nav><a href="/">Inicio</a></nav>
<main><h2 id="x">Lo que está pasando</h2>
<p><strong>94</strong><span class="t">colonias sin agua, el 15 % de las 627, reconoció la CEA el 19 de octubre, según <a href="https://siker.mx/n">Siker</a></span></p>
<p><q class="cita">tenemos al menos 16 días sin agua</q> <span>Ciudad Granja · 20 de octubre</span><span id="vacío"></span></p>
<!-- gen.py: muro --><p>Generado, no se toca</p><!-- /gen.py: muro -->
</main><footer>Pie</footer></body></html>"""


def blocks():
    _, segs = rc.segments(PAGE)
    return [(rc.compact(s, PAGE), s) for s in segs]


class RewriteCopy(unittest.TestCase):
    def test_round_trip_and_skips(self):
        texts = [t for (t, _), _ in blocks()]
        self.assertEqual(len(texts), 4, texts)  # title, h2 and two paragraphs; nav, footer and marked region skipped
        for (t, ph), seg in blocks():
            html, errs = rc.expand(t, ph)
            self.assertEqual(errs, [])
            self.assertEqual(html, PAGE[seg.start:seg.end])

    def test_numbers_fold(self):
        self.assertEqual(rc.numbers("9,828 reportes y $14,500 millones"), rc.numbers("9 mil 828 reportes y 14 mil 500 millones de pesos"))
        self.assertEqual(rc.numbers("cuatro días, 15 %"), rc.numbers("4 días, 15%"))
        self.assertNotEqual(rc.numbers("la segunda marcha"), rc.numbers("la tercera marcha"))

    def test_planted_mistakes(self):
        (t, ph), seg = blocks()[2]
        def errors(new):
            html, errs = rc.expand(new, ph)
            e, _ = rc.compare(rc.plain(t), rc.plain(new))
            return errs + e + rc.quote_errors(t, new, ph, seg.owner)
        self.assertEqual(errors("<strong>" + t + "</strong>"), [])
        for bad in (t.replace("94", "93"), t.replace("627", ""), t.replace("<a2>Siker</a2>", "Siker"),
                    t.replace("CEA", "comisión"), t + " Esto pasa porque no hay agua.", t + " Es una omisión.",
                    t.replace("19 de octubre", "19 de noviembre"), t.replace("según", "y"), t + "<span>x</span>"):
            self.assertTrue(errors(bad), bad)
        (q, qph), qseg = blocks()[3]
        html, errs = rc.expand(q.replace("al menos ", ""), qph)
        self.assertTrue(rc.quote_errors(q, q.replace("al menos ", ""), qph, qseg.owner))


if __name__ == "__main__":
    unittest.main()
