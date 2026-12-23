import contextlib
import html
import io
import json
import re
import shutil
import subprocess
import tempfile
import unicodedata
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

import descuento as d

# Runs the page's finder in node: its helpers alone to key names, then the whole script over the lists parsed
# from the page's own markup (Listas below), typing each query into the box.
NODO = r"""
const vm = require("vm");
const { pagina, listas, nombres, consultas } = JSON.parse(require("fs").readFileSync(0, "utf8"));
const desde = pagina.lastIndexOf("<script>") + "<script>".length;
const script = pagina.slice(desde, pagina.indexOf("</script>", desde));
const [a, z] = [script.indexOf("const STOP"), script.indexOf("const filas = [];")];
if (a < 0 || z < a) throw new Error("the finder's helpers are not where the test looks for them");
const { tokens, llave } = vm.runInContext(script.slice(a, z) + "\n({ tokens, llave });", vm.createContext({}));
const claves = nombres.map(n => [tokens(n).map(t => t.k).join(" "), llave(tokens(n))]);
const oyentes = {};
const el = {
  q: { value: "", addEventListener: (t, f) => { oyentes[t] = f; }, focus() {} },
  res: { innerHTML: "", addEventListener() {} },
  cuenta: { textContent: "" },
  limpiar: { hidden: true, addEventListener() {} },
};
const detalles = listas.map(x => ({ dataset: x.dataset, querySelectorAll: s => {
  if (s !== "ol[data-m]") throw new Error(s);
  return x.ols;
} }));
const document = {
  querySelectorAll: s => {
    if (s === "details.lista") return detalles;
    if (s === ".cols li.hit") return [];
    throw new Error(s);
  },
  getElementById: id => el[id] || null,
};
vm.runInContext(script, vm.createContext({ document, location: { search: "", hash: "" }, addEventListener() {}, URLSearchParams }));
const busquedas = consultas.map(q => {
  el.q.value = q;
  oyentes.input();
  return { html: el.res.innerHTML, cuenta: el.cuenta.textContent };
});
process.stdout.write(JSON.stringify({ claves, busquedas }));
"""
MISMO = "En el Anexo Único del decreto, con ese nombre"
OTRAS = "Otras colonias del anexo con esas palabras"
PALABRAS = "En el Anexo Único del decreto, con esas palabras"
ANTERIORES = "En listas de descuento anteriores del SIAPA"
SOLO_ANTERIORES = "No la encontramos en el Anexo Único"
NADA = "No la encontramos"
DEL_ANEXO = (MISMO, OTRAS, PALABRAS)
CORTA = "Escribe al menos dos letras o números."
SIGUE = "Sigue escribiendo el nombre de tu colonia."
VACIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Listas(HTMLParser):
    """The page's lists as its finder walks them: each details.lista, the ol[data-m] in it, each element in those
    with its id, data-* and first child node (its text; null for an element; none when empty)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.listas, self.pila, self.hijo, self.texto = [], [], None, False

    def primero(self, nodo):
        if self.hijo is not None and "firstChild" not in self.hijo:
            self.hijo["firstChild"] = nodo

    def handle_starttag(self, tag, attrs):
        self.primero({"nodeValue": None})
        self.texto = False
        a = dict(attrs)
        datos = {re.sub(r"-([a-z])", lambda m: m.group(1).upper(), k[5:]): v or "" for k, v in attrs
                 if k.startswith("data-")}
        lista = next((n for t, n in reversed(self.pila) if t == "details" and n is not None), None)
        padre = self.pila[-1][1] if self.pila else None
        nodo = None
        if tag == "details" and "lista" in (a.get("class") or "").split():
            nodo = {"dataset": datos, "ols": []}
            self.listas.append(nodo)
        elif tag == "ol" and "data-m" in a and lista is not None:
            nodo = {"dataset": datos, "children": []}
            lista["ols"].append(nodo)
        elif padre is not None and "children" in padre:
            nodo = {"id": a.get("id") or "", "dataset": datos}
            padre["children"].append(nodo)
            self.hijo = nodo
        if tag not in VACIOS:
            self.pila.append((tag, nodo))

    def handle_endtag(self, tag):
        self.texto = False
        i = next((i for i in range(len(self.pila) - 1, -1, -1) if self.pila[i][0] == tag), None)
        if i is None:
            return
        cerrados = [n for _, n in self.pila[i:]]
        del self.pila[i:]
        if self.hijo is not None and any(n is self.hijo for n in cerrados):
            self.hijo.setdefault("firstChild", None)
            self.hijo = None

    def handle_data(self, data):
        if self.hijo is None:
            return
        if "firstChild" not in self.hijo:
            self.hijo["firstChild"] = {"nodeValue": data}
            self.texto = True
        elif self.texto:
            self.hijo["firstChild"]["nodeValue"] += data

    def handle_comment(self, data):
        self.primero({"nodeValue": data})
        self.texto = False


def copia():
    return [dict(r) for r in d.leer()]


def fila(filas, lista, n):
    return next(r for r in filas if r["lista"] == lista and r["n"] == n)


def ident(r):
    return f"{r['lista'].lower()}{r['n']}"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def plano(s):
    """The finder's key for earlier names of one group: accents, capitals and punctuation aside."""
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.category(c).startswith("M"))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def maximo():
    return int(re.search(r"const MAX = (\d+);", d.PAGE.read_text(encoding="utf-8")).group(1))


def linea_anexo(r):
    """The finder's line for an annex row."""
    return (f'<li><span class="tag">Anexo</span> <a href="#{ident(r)}">{esc(r["colonia"])}</a> · {r["m"]} · '
            f'fila {r["n"]}, <a href="{d.LISTAS["E"]["url"]}#page={r["p"]}" rel="noopener">pág. {r["p"]}</a></li>')


def enlace_anterior(r):
    """The finder's link to an earlier row, inside the line of its name."""
    tabla = f" («{r['tabla']}»)" if r["tabla"] else ""
    return f'<a href="#{ident(r)}">{d.LISTAS[r["lista"]]["corto"]}, fila {r["n"]}</a>{tabla}'


def grupos(texto):
    """Each heading of a result with the rows its list links to, in order."""
    return {m.group(1): re.findall(r'href="#([edba]\d+)"', m.group(2))
            for m in re.finditer(r'<p><strong>([^<]*)</strong>[^<]*</p><ul class="hits">(.*?)</ul>', texto)}


def con_palabra(prefijo):
    """For a one-word query: the annex rows and the earlier rows with a word, as the finder keys it, that starts
    with it, in the page's order."""
    rs = [r for r in d.leer() if any(w.startswith(prefijo) for w in d.clave(r["colonia"] + " " + r["grafia_siapa"]).split())]
    return [r for r in rs if r["lista"] == "E"], [r for r in rs if r["lista"] != "E"]


def agrupa(viejas):
    """Earlier rows by municipio and name, as the finder lists them: each group's ids, groups in order."""
    g = {}
    for r in viejas:
        g.setdefault((r["m"], plano(r["colonia"])), []).append(ident(r))
    return list(g.values())


def buscador(nombres=(), consultas=()):
    node = shutil.which("node")
    assert node, "the finder's tests need node, as scripts/check.sh does"
    pagina = d.PAGE.read_text(encoding="utf-8")
    p = Listas()
    p.feed(pagina)
    p.close()
    datos = {"pagina": pagina, "listas": p.listas, "nombres": list(nombres), "consultas": list(consultas)}
    r = subprocess.run([node, "-e", NODO], input=json.dumps(datos), capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-3000:]
    return json.loads(r.stdout)


class ClaveTest(unittest.TestCase):
    def test_spellings_of_one_name(self):
        for a, b in [("SAN FELIPE SEGUNDA SECCION", "San Felipe 2da. Secc."), ("SAN FELIPE SEGUNDA SECCION", "SN. FELIPE II SECCIÓN"),
                     ("UNIDAD HABITACIONAL INFONAVIT", "U.H. INFONAVIT"), ("FRANCISCO VILLA", "FCO. VILLA"),
                     ("ARCOS DE ZALATITÁN II", "ARCOS DE ZALATITAN 2"), ("LOMAS TERCERA SECCION", "LOMAS 3RA SECCION"),
                     ("FRACCIONAMIENTO EL CERRO", "FRACC. EL CERRO"), ("AMPLIACIÓN DEL SUR", "AMPL. DEL SUR"),
                     ("DOCE DE DICIEMBRE", "12 de Diciembre"), ("VEINTE DE NOVIEMBRE", "20 DE NOVIEMBRE")]:
            self.assertEqual(d.clave(a), d.clave(b), f"{a} / {b}")

    def test_other_names_stay_apart(self):
        for a, b in [("RESIDENCIAL LA ESTANCIA", "LA ESTANCIA"), ("SANTA MARÍA TEQUEPEXPAN", "SANTA MARÍA TEQUETEXPAN"),
                     ("20 DE NOVIEMBRE", "2 DE NOVIEMBRE"), ("SAN FELIPE PRIMERA SECCION", "SAN FELIPE SEGUNDA SECCION"),
                     ("LAS TERRAZAS", "TERRAZAS")]:
            self.assertNotEqual(d.clave(a), d.clave(b), f"{a} / {b}")
        self.assertEqual(d.clave("PRIMAVERA"), "PRIMAVERA")


class SameWordsAsTheSearchTest(unittest.TestCase):
    """clave() and the page's search must call the same names equal (the page says so above the earlier lists)."""

    def setUp(self):
        self.js = d.PAGE.read_text(encoding="utf-8")

    def objeto(self, nombre):
        m = re.search(rf"const {nombre} = \{{(.*?)\}};", self.js, re.S)
        self.assertIsNotNone(m, nombre)
        return {k.upper(): v.upper() for k, v in re.findall(r'(\w+): "([^"]*)"', m.group(1))}

    def test_number_words_and_abbreviations(self):
        self.assertEqual(self.objeto("NUM"), d.NUMEROS)
        self.assertEqual(self.objeto("ABR"), d.ABBR)

    def test_ordinals_and_unidad_habitacional(self):
        js = re.search(r"\^\(\\d\+\)\(\?:([a-z|]+)\)\$", self.js)
        py = re.fullmatch(r"\(\\d\+\)\(\?:([A-Z|]+)\)", d.ORDINAL.pattern)
        self.assertEqual(js.group(1).upper().split("|"), py.group(1).split("|"))
        self.assertIn(r"/\bu\.?\s?h\.?(?=\s|$)/g", self.js)


class FinderTest(unittest.TestCase):
    """The page's finder, run in node over the lists in the page's markup."""

    def revisa(self, q, b):
        """What every result keeps: known headings, annex rows under the annex's headings only, the earlier
        heading that fits, and a count equal to the rows listed when none is cut."""
        texto = b["html"]
        titulos = re.findall(r"<p><strong>([^<]*)</strong>", texto)
        self.assertLessEqual(set(titulos), {*DEL_ANEXO, ANTERIORES, SOLO_ANTERIORES, NADA}, q)
        g = grupos(texto)
        anexo = [i for t in DEL_ANEXO for i in g.get(t, [])]
        viejas = g.get(ANTERIORES, []) + g.get(SOLO_ANTERIORES, [])
        self.assertTrue(all(i[0] == "e" for i in anexo), q)
        self.assertFalse(any(i[0] == "e" for i in viejas), q)
        if OTRAS in g:
            self.assertIn(MISMO, g, q)
        if PALABRAS in g:
            self.assertNotIn(MISMO, g, q)
        self.assertEqual(ANTERIORES in g, bool(anexo and viejas), q)
        self.assertEqual(SOLO_ANTERIORES in g, bool(viejas and not anexo), q)
        if NADA in titulos:
            self.assertEqual((g, b["cuenta"]), ({}, "Sin resultados"), q)
        elif g and "más: escribe más del nombre" not in texto:
            self.assertEqual(b["cuenta"], f"{len(anexo)} en el anexo, {len(viejas)} en listas anteriores", q)

    def test_it_keys_names_as_clave_does(self):
        filas = d.leer()
        nombres = sorted({r["colonia"] for r in filas} | {r["grafia_siapa"] for r in filas if r["grafia_siapa"]})
        otros = ["U.H. INFONAVIT", "U. HABITACIONAL LOS PINOS", "SN. FELIPE II SECC.", "San Felipe 2da. Secc.",
                 "Fracc. El Cerro", "1º DE MAYO", "doce de diciembre", "Lomas 3ra", "veintiún", "constructor"]
        claves = buscador(nombres=nombres + otros)["claves"]
        self.assertEqual(len(claves), len(nombres) + len(otros))
        self.assertTrue(nombres)
        for n, (k, ll) in zip(nombres + otros, claves):
            self.assertEqual(k.upper(), d.clave(n), n)
            self.assertEqual(ll.upper(), d.clave(n), f"{n}: the finder's «con ese nombre» key")

    def test_each_row_finds_itself_on_its_line_and_its_namesakes_as_the_same_name(self):
        filas = d.leer()
        busquedas = buscador(consultas=[r["colonia"] for r in filas])["busquedas"]
        tope = maximo()
        anexo = [r for r in filas if r["lista"] == "E"]
        self.assertEqual(len(busquedas), len(filas))
        for r, b in zip(filas, busquedas):
            self.revisa(r["colonia"], b)
            k = d.clave(r["colonia"])
            mismas = [ident(a) for a in anexo if k == d.clave(a["colonia"]) or (a["grafia_siapa"] and k == d.clave(a["grafia_siapa"]))]
            self.assertEqual(grupos(b["html"]).get(MISMO, []), mismas[:tope], r["colonia"])
            if r["lista"] == "E":
                self.assertIn(linea_anexo(r), b["html"], r["colonia"])
                continue
            linea = next((x for x in re.findall(r"<li>(.*?)</li>", b["html"]) if f'href="#{ident(r)}"' in x), "")
            cabeza = re.match(r'<span class="tag alt">Lista anterior</span> <b>([^<]*)</b> · ([^·<]+) · ', linea)
            self.assertIsNotNone(cabeza, r["colonia"])
            self.assertEqual((plano(html.unescape(cabeza.group(1))), cabeza.group(2)), (plano(r["colonia"]), r["m"]),
                             r["colonia"])
            self.assertRegex(linea, re.escape(enlace_anterior(r)) + "(?: · |$)", r["colonia"])

    def test_the_misprints_and_the_spellings_the_page_gives_for_them(self):
        m = re.search(r"Tres nombres vienen así en el decreto: ([^;<]+); el buscador también los encuentra como "
                      r"([^<]+?)\.</p>", d.PAGE.read_text(encoding="utf-8"))
        self.assertIsNotNone(m)
        impresos, grafias = (re.split(r", | y ", x) for x in m.groups())
        filas = d.leer()
        malas = [r for r in filas if r["grafia_siapa"]]
        self.assertEqual(impresos, [r["colonia"] for r in malas])
        self.assertEqual(grafias, [r["grafia_siapa"] for r in malas])
        pares = [(r, q) for r in malas for q in (r["colonia"], r["grafia_siapa"], r["grafia_siapa"].lower(),
                                                   plano(r["grafia_siapa"]))]
        anexo = [r for r in filas if r["lista"] == "E"]
        busquedas = buscador(consultas=[q for _, q in pares])["busquedas"]
        for (r, q), b in zip(pares, busquedas):
            self.revisa(q, b)
            mismas = [a for a in anexo if d.clave(q) in (d.clave(a["colonia"]), d.clave(a["grafia_siapa"]))]
            self.assertIn(r, mismas, q)
            self.assertEqual(grupos(b["html"]).get(MISMO), [ident(a) for a in mismas], q)
            self.assertIn(linea_anexo(r), b["html"], q)

    def test_one_word_queries_list_every_row_with_that_word_up_to_max(self):
        tope = maximo()
        consultas = ["san", "SAN", "la", "La"]
        for q, b in zip(consultas, buscador(consultas=consultas)["busquedas"]):
            self.revisa(q, b)
            anexo, viejas = con_palabra(q.upper())
            juntas = agrupa(viejas)
            self.assertTrue(anexo and len(juntas) > 1, q)
            g = grupos(b["html"])
            self.assertNotIn(MISMO, g, q)
            self.assertEqual(g.get(PALABRAS), [ident(r) for r in anexo][:tope], q)
            self.assertIn(f"<p><strong>{PALABRAS}</strong> ({len(anexo)}):</p>", b["html"], q)
            self.assertEqual(g.get(ANTERIORES), [i for x in juntas[:tope] for i in x], q)
            mas = [n - tope for n in (len(anexo), len(juntas)) if n > tope]
            self.assertEqual([int(x) for x in re.findall(r"<p>Y (\d+) más: escribe más del nombre\.</p>", b["html"])],
                             mas, q)
            self.assertEqual(b["cuenta"], f"{len(anexo)} en el anexo, {len(viejas)} en listas anteriores", q)
            if q == "san":
                self.assertGreater(len(anexo), tope, "«san» must fill the annex's list past MAX")

    def test_numbers_and_short_queries(self):
        consultas = ["20", "2 de noviembre", "12 de diciembre", "doce de diciembre", "Doce de Diciembre", "a", "",
                     "  ", "la ", "de la ", "colonia ", "constructor"]
        b = dict(zip(consultas, buscador(consultas=consultas)["busquedas"]))
        for q, x in b.items():
            self.revisa(q, x)
        veinte = [ident(r) for r in d.leer() if "20" in d.clave(r["colonia"]).split()]
        self.assertTrue(veinte)
        self.assertEqual(re.findall(r'href="#([edba]\d+)"', b["20"]["html"]), veinte)
        self.assertEqual(b["2 de noviembre"]["cuenta"], "Sin resultados")
        for q in ("12 de diciembre", "doce de diciembre", "Doce de Diciembre"):
            self.assertEqual(grupos(b[q]["html"]).get(MISMO), ["e463"], q)
        self.assertEqual(b["a"], {"html": f"<p>{CORTA}</p>", "cuenta": CORTA})
        for q in ("", "  "):
            self.assertEqual(b[q], {"html": "", "cuenta": ""}, repr(q))
        for q in ("la ", "de la ", "colonia "):
            self.assertEqual(b[q], {"html": f"<p>{SIGUE}</p>", "cuenta": SIGUE}, repr(q))
        self.assertEqual(b["constructor"]["cuenta"], "Sin resultados")


class TableTest(unittest.TestCase):
    def test_the_real_table_passes_and_is_counted(self):
        cuenta = d.revisar(copia())
        self.assertEqual(sum(cuenta.values()), sum(d.CUENTAS.values()))
        self.assertEqual(cuenta["E"], d.ANEXO_TOTAL)
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            d.main(["--check"])
        self.assertIn(f"{sum(d.CUENTAS.values())} rows", salida.getvalue())

    def falla(self, cambio, esperado):
        filas = copia()
        cambio(filas)
        with self.assertRaises(SystemExit) as e:
            d.revisar(filas)
        self.assertIn(esperado, str(e.exception))

    def test_parecidas_stay_in_their_municipio(self):
        self.assertEqual(len(d.PARECIDAS), 18)
        for cambio, esperado in (({("B", 336): [56]}, "points to annex row 56"),
                                 ({("B", 999): [597]}, "PARECIDAS names B 999"),
                                 ({("E", 56): [56]}, "PARECIDAS names E 56")):
            with mock.patch.object(d, "PARECIDAS", cambio):
                self.falla(lambda fs: None, esperado)

    def test_planted_rows_fail(self):
        def renombra(lista, n, nombre):
            return lambda fs: fila(fs, lista, n).update(colonia=nombre)

        def mueve(lista, n, municipio):
            return lambda fs: fila(fs, lista, n).update(municipio=municipio, m=d.MUNICIPIOS.get(municipio))

        def pagina(lista, n, p):
            return lambda fs: fila(fs, lista, n).update(pagina=str(p), p=p)

        def atrasa(lista):
            """The first row of a list's second page, put on the page before."""
            def cambio(fs):
                rs = [r for r in fs if r["lista"] == lista]
                r = next(r for a, r in zip(rs, rs[1:]) if r["p"] > a["p"])
                r.update(pagina=str(r["p"] - 1), p=r["p"] - 1)
            return cambio

        def cruza(lista):
            """Two neighbouring names of a list, swapped."""
            def cambio(fs):
                rs = [r for r in fs if r["lista"] == lista]
                a, b = next((a, b) for a, b in zip(rs, rs[1:]) if (a["m"], a["tabla"]) == (b["m"], b["tabla"]))
                a["colonia"], b["colonia"] = b["colonia"], a["colonia"]
            return cambio

        def adelanta(lista, n):
            """A row put before the row above it."""
            def cambio(fs):
                i = fs.index(fila(fs, lista, n))
                fs[i - 1], fs[i] = fs[i], fs[i - 1]
            return cambio

        def vacia(lista):
            def cambio(fs):
                fs[:] = [r for r in fs if r["lista"] != lista]
            return cambio

        bosco = fila(d.leer(), "D", 225)["colonia"]
        casos = [
            ("a dropped earlier row", lambda fs: fs.remove(fila(fs, "D", 387)), "D · Tlaquepaque: 24 rows, CUENTAS says 25"),
            ("a dropped annex row", lambda fs: fs.remove(fila(fs, "E", 300)), "annex: rows are not 1–627 in order"),
            ("a renamed annex row", renombra("E", 212, "SAN FELIPE SEGUNDA SECCIÓN"), "annex rows changed"),
            ("an annex row in another municipio", mueve("E", 259, "TLAQUEPAQUE"), "annex rows changed"),
            ("an annex row breaking the municipios' runs", mueve("E", 100, "ZAPOPAN"), "annex: municipios not in four runs"),
            ("a renamed earlier row", lambda fs: fila(fs, "D", 218).update(colonia=fila(fs, "D", 218)["colonia"] + " NORTE"),
             "list D rows changed"),
            ("an earlier row on the page before", atrasa("B"), "list B rows changed"),
            ("two earlier names swapped", cruza("B"), "list B rows changed"),
            ("an earlier row above the row before it", adelanta("D", 8), "list D: rows out of order"),
            ("an earlier row in another municipio", mueve("B", 156, "ZAPOPAN"), "municipios out of the order"),
            ("a municipio outside the four", mueve("D", 7, "GDL"), "D 7: municipio 'GDL' is not one of"),
            ("a row of no list", lambda fs: fila(fs, "D", 7).update(lista="C"), "C 7: unknown list"),
            ("a list with no rows", vacia("D"), "list D: no rows"),
            ("a page outside the list", pagina("A", 4, 13), "page 13 outside 7–12"),
            ("a page going backwards", pagina("D", 652, 9), "list D: pages go backwards"),
            ("a repeated row", lambda fs: fs.append(dict(fila(fs, "B", 156))), "B 156: repeated row"),
            ("a name not in capitals", renombra("D", 218, "San Eugenio"), "is not as printed"),
            ("two spaces in a name", renombra("D", 225, bosco.replace(" ", "  ", 1)), "two spaces in a row"),
            ("an empty name", renombra("D", 225, ""), "D 225: '' is empty, padded"),
            ("a padded name", renombra("D", 225, bosco + " "), f"D 225: {bosco + ' '!r} is empty, padded"),
            ("a tab in a name", renombra("D", 225, bosco.replace(" ", "\t", 1)),
             f"D 225: {bosco.replace(' ', chr(9), 1)!r} is empty, padded"),
            ("a table that is not A's second", lambda fs: fila(fs, "A", 204).update(tabla="Otra"), "A 204: table 'Otra'"),
            ("A's second table on another list", lambda fs: fila(fs, "B", 156).update(tabla=d.SEGUNDA),
             f"B 156: table {d.SEGUNDA!r}"),
            ("an earlier row the annex has, in digits", renombra("A", 4, "SAN FELIPE 2DA. SECC."),
             "the annex has this name in Guadalajara"),
            ("an earlier row the annex has, abbreviated", renombra("A", 5, "SN. FELIPE II SECCIÓN"),
             "the annex has this name in Guadalajara"),
            ("an earlier row the annex has, a number in digits", renombra("D", 518, "12 DE DICIEMBRE"),
             "the annex has this name in Zapopan"),
            ("a SIAPA spelling off the annex's misprints", lambda fs: fila(fs, "E", 81).update(grafia_siapa="X"),
             "E 81: grafia_siapa belongs on the annex rows"),
            ("a misprint without its SIAPA spelling", lambda fs: fila(fs, "E", 80).update(grafia_siapa=""),
             "E 80: grafia_siapa belongs on the annex rows"),
        ]
        for nombre, cambio, esperado in casos:
            with self.subTest(nombre):
                self.falla(cambio, esperado)

    def test_a_note_on_a_missing_row_fails(self):
        with mock.patch.dict(d.NOTA, {("B", 999): "así en la lista"}):
            self.falla(lambda fs: None, "NOTA names B 999, which the table lacks")

    def test_a_renamed_column_fails(self):
        texto = d.TABLA.read_text(encoding="utf-8")
        self.assertTrue(texto.startswith("\t".join(d.COLUMNAS) + "\n"))
        with tempfile.TemporaryDirectory() as t:
            tabla = Path(t) / "descuento_listas.tsv"
            tabla.write_text(texto.replace("grafia_siapa", "grafia", 1), encoding="utf-8")
            with mock.patch.object(d, "TABLA", tabla), self.assertRaises(AssertionError) as e:
                d.leer()
        self.assertIn("columns", str(e.exception))

    def test_a_page_without_its_markers_fails(self):
        texto = d.PAGE.read_text(encoding="utf-8")
        for nombre in ("anexo", "anteriores"):
            marca = f"<!-- /descuento.py: {nombre} -->"
            self.assertEqual(texto.count(marca), 1)
            with tempfile.TemporaryDirectory() as t:
                pagina = Path(t) / "descuento.html"
                pagina.write_text(texto.replace(marca, ""), encoding="utf-8")
                with mock.patch.object(d, "PAGE", pagina), self.assertRaises(AssertionError) as e:
                    d.main(["--check"])
            self.assertIn(f"expected one «descuento.py: {nombre}» block, found 0", str(e.exception))

    def test_a_stale_page_fails(self):
        texto = d.PAGE.read_text(encoding="utf-8")
        self.assertEqual(texto.count('<li id="d387" data-p="11" value="387">SANTA MARÍA TEQUEPEXPAN</li>'), 1)
        with tempfile.TemporaryDirectory() as t:
            pagina = Path(t) / "descuento.html"
            pagina.write_text(texto.replace(">SANTA MARÍA TEQUEPEXPAN<", ">SANTA MARIA TEQUEPEXPAN<"), encoding="utf-8")
            with mock.patch.object(d, "PAGE", pagina), self.assertRaises(SystemExit) as e:
                d.main(["--check"])
        self.assertIn("stale", str(e.exception))


if __name__ == "__main__":
    unittest.main()
