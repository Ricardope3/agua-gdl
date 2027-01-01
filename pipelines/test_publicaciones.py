import json
import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import publicaciones  # noqa: E402
from publicaciones import BLOQUEO, visible  # noqa: E402

# The addresses are from the ranges reserved for examples (RFC 5737 and 3849).
BLOQUEADAS = ["<p>ID de referencia: 0.1a2b</p>", "<p>IP: 203.0.113.7</p>", "<p>Your IP: 2001:db8:85a3:0:0:8a2e:370:7334</p>",
              "<p>Your IP: 2001:db8::8a2e:370:7334</p>", "<p>Your IP: 2001:db8:85a3::7334</p>", "<h1>Sorry, you have been blocked</h1>",
              "<title>Just a moment...</title>", "<p>Request blocked. We can't connect</p>", "<p>Request ID: abc</p>", "<p>Ray ID: abc</p>",
              "<h1>Access Denied</h1>", "<h1>Acceso denegado</h1>", "<title>Attention Required!</title>", "<p>Verify you are human</p>",
              "<p>Verifica que eres humano</p>", "<h1>Are you a robot?</h1>", "<p>Confirma que no eres un robot</p>",
              "<h1>403 Forbidden</h1><hr>nginx", "<h1>404 Not Found</h1>", "<h1>429 Too Many Requests</h1>", "<h1>502 Bad Gateway</h1>",
              "<h1>503 Service Unavailable</h1>"]
ARTICULOS = ["<h1>Vecinos bloquean avenida Vallarta por falta de agua</h1><p>El 20.10.2026 a las 18:30:15, 1,234 familias</p>",
             "<h1>Residents blocked the avenue</h1><script>var ip='203.0.113.7'</script><!-- Ray ID: x --><style>a{b:c}</style>",
             "<h1>Suben 4.5.1 por ciento las tarifas</h1><p>SIAPA pidi&oacute; el ID del medidor. Horario: 9:00 a 14:00</p>"]


class Bloqueo(unittest.TestCase):
    def test_block_pages_are_caught(self):
        for dom in BLOQUEADAS:
            self.assertTrue(BLOQUEO.search(visible(dom)), dom)

    def test_articles_pass(self):
        for dom in ARTICULOS:
            self.assertIsNone(BLOQUEO.search(visible(dom)), dom)

    def test_only_the_article_is_saved(self):
        paginas = {"https://a.example/nota": ARTICULOS[0], "https://a.example/bloqueo": BLOQUEADAS[1], "https://a.example/vacia": "<html></html>"}

        def run(cmd, **_):
            if cmd[0] == "sips":
                pathlib.Path(cmd[-1]).write_bytes(b"jpg")
                return types.SimpleNamespace(stdout=b"")
            shot = next(a for a in cmd if a.startswith("--screenshot=")).split("=", 1)[1]
            pathlib.Path(shot).write_bytes(b"png")
            return types.SimpleNamespace(stdout=paginas[cmd[-1]].encode())

        # A neighbour's post is never screenshot: the page shows whose account it is.
        doc = {"publicaciones": [{"red": "web", "fuente": "medio", "url": u} for u in paginas]
               + [{"red": "web", "fuente": "vecinos", "url": "https://a.example/nota"}]}
        with tempfile.TemporaryDirectory() as web, mock.patch.multiple(publicaciones, WEB=pathlib.Path(web), CHROME=sys.executable, headline=lambda u: None), \
                mock.patch.object(publicaciones.shutil, "which", return_value="sips"), mock.patch.object(publicaciones.subprocess, "run", run), \
                mock.patch.object(publicaciones.sys, "stderr"):
            self.assertEqual(publicaciones.fetch_captures(doc), 1)
            self.assertEqual(len(list((pathlib.Path(web) / "fuentes").iterdir())), 1)
        self.assertEqual(["captura" in p for p in doc["publicaciones"]], [True, False, False, False])

    def test_a_neighbours_screenshot_is_refused(self):
        doc = json.loads(publicaciones.DATA.read_text())
        de = {f: next(p for p in doc["publicaciones"] if p["fuente"] == f and (f == "vecinos" or p.get("captura"))) for f in ("medio", "vecinos")}
        with mock.patch.object(publicaciones, "errors", []) as errors:
            publicaciones.validate(doc)
            self.assertEqual(errors, [])
            de["vecinos"]["captura"] = de["medio"]["captura"]
            publicaciones.validate(doc)
            self.assertEqual(len(errors), 1)
            self.assertIn("neighbour", str(errors[0]))


if __name__ == "__main__":
    unittest.main()
