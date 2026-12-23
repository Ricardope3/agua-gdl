"""Write the colonia lists of web/descuento.html (/descuento) from pipelines/descuento_listas.tsv.

    python3 pipelines/descuento.py            rewrite the two lists in the page
    python3 pipelines/descuento.py --check    fail if the table breaks a rule or the page is stale; write nothing

The table holds rows as printed in the Periódico Oficial El Estado de Jalisco, with one space between words:
E, the 627 rows of the Anexo Único of Decreto 30501/LXIV/26 (4 Dec 2026); A, B and D, rows of the three
lists of SIAPA's Junta de Gobierno for Decreto 30216/LXIV/26 (14 Aug, 8 Oct and 1 Dec 2026) that have no
annex row of the same name in their municipio. Each row was read on its page image (research round
siapa-portal-2026-12-04, inventory/discount-lists/; D's rows and a sample of the others again on 5 Dec).
«Same name» is `clave()`, the key by which the page's finder calls a name «con ese nombre»: accents, capitals
and punctuation aside, number words from uno to treinta, ordinals and roman numerals as digits, the lists'
abbreviations written out (test_descuento.py runs the finder in node and holds the two to the same keys).
The annex's three misprints also count as `grafia_siapa`, the way SIAPA's bulletin of 25 Nov writes them,
which the finder also takes. `pagina` is the PDF page, which is also the printed one; `tabla` names A's
second table. `CUENTAS` and `HUELLAS` pin the rows: change them with the table. The finder and the copy are
edited by hand.
"""
import csv
import hashlib
import html
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
TABLA = ROOT / "pipelines/descuento_listas.tsv"
PAGE = ROOT / "web/descuento.html"
COLUMNAS = ["lista", "fila", "colonia", "municipio", "pagina", "tabla", "grafia_siapa"]
MUNICIPIOS = {"GUADALAJARA": "Guadalajara", "TLAQUEPAQUE": "Tlaquepaque", "TONALA": "Tonalá",
              "TONALÁ": "Tonalá", "ZAPOPAN": "Zapopan"}
ORDEN = ["Guadalajara", "Tlaquepaque", "Tonalá", "Zapopan"]
SEGUNDA = "Sin registro en padrón de usuarios"
GACETA = "https://apiperiodico.jalisco.gob.mx/api/newspaper/getAsset?q=newspaper/"
LISTAS = {
    "E": {"paginas": (38, 53), "url": GACETA + "26311/1796418500-2026-12-04-IV.pdf",
          "titulo": "Anexo Único", "corto": "Anexo"},
    "D": {"paginas": (4, 17), "url": GACETA + "26205/1796158046-2026-12-01-IX.pdf", "mb": 15,
          "fecha": "1 de diciembre de 2026", "titulo": "Lista del 1 de diciembre", "corto": "1 dic",
          "anexo": "«Anexo 2: Zonas de aplicación», «LISTADO GLOBAL DE COLONIAS CON DESCUENTO»"},
    "B": {"paginas": (4, 11), "url": GACETA + "25862/1791483823-2026-10-08-IV.pdf", "mb": 9,
          "fecha": "8 de octubre de 2026", "titulo": "Lista del 8 de octubre", "corto": "8 oct",
          "anexo": "«LISTADO GLOBAL DE COLONIAS CON DESCUENTO»"},
    "A": {"paginas": (7, 12), "url": GACETA + "25557/1786740179-2026-08-14-.pdf", "mb": 18,
          "fecha": "14 de agosto de 2026", "titulo": "Lista del 14 de agosto", "corto": "14 ago",
          "anexo": "«Anexo \"A\"»"},
}
# Above A's second table: the acuerdo's point Segundo (PDF p. 4) and, for CEDHJ's name, its considerando 2 (p. 3).
NOTA_SEGUNDA = ("La segunda tabla de esta lista se titula «Sin registro en padrón de usuarios». El punto segundo del "
                "acuerdo instruye al Director General del SIAPA a corroborar, en conjunto con la Comisión Estatal de "
                "Derechos Humanos Jalisco (CEDHJ), «el listado de las 32 (treinta y dos) colonias sin coincidencias en "
                "el Padrón de Usuarios del Organismo», y que el organismo revise los reportes de calidad del agua, "
                "para que, «a partir de un dictamen técnico, se pongan a consideración y se publique el listado de "
                "colonias referidas»")
NOTA = {("E", 80): "así en el decreto", ("E", 270): "así en el decreto", ("E", 404): "así en el decreto",
        ("A", 216): "así en la lista"}
ANEXO_TOTAL = 627
# Earlier rows beside an annex row printed differently, both read on their page images (5 Dec 2026). The page
# calls the annex row «parecido»: the documents never say the two are the same colonia.
PARECIDAS = {("A", 4): [56], ("A", 73): [109], ("A", 113): [492], ("A", 138): [492], ("A", 189): [597],
             ("B", 52): [69], ("B", 86): [91], ("B", 95): [106, 75], ("B", 138): [173], ("B", 174): [229], ("B", 183): [109],
             ("B", 201): [325], ("B", 259): [344], ("B", 271): [263], ("B", 281): [367], ("B", 292): [384],
             ("B", 335): [589, 483], ("B", 336): [597]}
NOTA_PARECIDAS = ("Junto a algunas colonias anotamos un nombre parecido en el anexo. Los documentos no dicen si "
                  "se trata de la misma colonia.")
# Rows per list, municipio and table. A dropped, added or moved row fails the check until this changes with it.
CUENTAS = {
    ("E", "Guadalajara", ""): 259, ("E", "Tlaquepaque", ""): 110, ("E", "Tonalá", ""): 49, ("E", "Zapopan", ""): 209,
    ("D", "Guadalajara", ""): 12, ("D", "Tlaquepaque", ""): 25, ("D", "Tonalá", ""): 12, ("D", "Zapopan", ""): 2,
    ("B", "Guadalajara", ""): 90, ("B", "Tlaquepaque", ""): 37, ("B", "Tonalá", ""): 8, ("B", "Zapopan", ""): 32,
    ("A", "Guadalajara", ""): 39, ("A", "Tlaquepaque", ""): 13, ("A", "Tonalá", ""): 7, ("A", "Zapopan", ""): 53,
    ("A", "Guadalajara", SEGUNDA): 13, ("A", "Tlaquepaque", SEGUNDA): 6, ("A", "Tonalá", SEGUNDA): 4,
    ("A", "Zapopan", SEGUNDA): 9,
}
# sha256 of each list's rows, every column as in the table, so no name, page or row changes unseen.
HUELLAS = {"E": "bb828c99683a52a062813cc6553b764e8a6622756c6cb4ad4a21f8eba57b5ae4",
           "D": "2dfcfe7009e036c08713836c298383ed558831e3aa0e96de7c62b545a5196dc5",
           "B": "fae00ed7b6f41ffe855b1dd48ff187a82f1ec2170e595898613bf277356c3c26",
           "A": "bb266a3e32ee3e034dadaffc825e5478bb1fb6ec2a3fc39716bd2d5772c977c9"}
# The words of the page's finder (NUM, ABR and canon() in web/descuento.html), in capitals.
NUMEROS = {"UNO": "1", "DOS": "2", "TRES": "3", "CUATRO": "4", "CINCO": "5", "SEIS": "6", "SIETE": "7",
           "OCHO": "8", "NUEVE": "9", "DIEZ": "10", "ONCE": "11", "DOCE": "12", "TRECE": "13", "CATORCE": "14",
           "QUINCE": "15", "DIECISEIS": "16", "DIECISIETE": "17", "DIECIOCHO": "18", "DIECINUEVE": "19",
           "VEINTE": "20", "VEINTIUNO": "21", "VEINTIDOS": "22", "VEINTITRES": "23", "VEINTICUATRO": "24",
           "VEINTICINCO": "25", "VEINTISEIS": "26", "VEINTISIETE": "27", "VEINTIOCHO": "28", "VEINTINUEVE": "29",
           "TREINTA": "30", "PRIMERO": "1", "PRIMERA": "1", "PRIMER": "1", "SEGUNDO": "2",
           "SEGUNDA": "2", "TERCERO": "3", "TERCERA": "3", "TERCER": "3", "CUARTO": "4", "CUARTA": "4",
           "QUINTO": "5", "QUINTA": "5", "SEXTO": "6", "SEXTA": "6", "SEPTIMO": "7", "SEPTIMA": "7",
           "OCTAVO": "8", "OCTAVA": "8", "NOVENO": "9", "NOVENA": "9", "DECIMO": "10", "DECIMA": "10",
           "I": "1", "II": "2", "III": "3", "IV": "4", "V": "5", "VI": "6", "VII": "7", "VIII": "8", "IX": "9",
           "X": "10"}
ABBR = {"STA": "SANTA", "STO": "SANTO", "SN": "SAN", "FCO": "FRANCISCO", "GRAL": "GENERAL", "AMPL": "AMPLIACION",
        "RES": "RESIDENCIAL", "FRACC": "FRACCIONAMIENTO", "FRAC": "FRACCIONAMIENTO", "SECC": "SECCION",
        "SEC": "SECCION", "COL": "COLONIA"}
ORDINAL = re.compile(r"(\d+)(?:A|O|RA|RO|ER|ERA|ERO|DA|DO|TA|TO|VA|VO|NA|NO|MA|MO)")


def palabra(x):
    d = ORDINAL.fullmatch(x)
    return d.group(1) if d else NUMEROS.get(x) or ABBR.get(x) or x


def clave(nombre):
    """The name minus accents, capitals and punctuation, with ordinals, number words and roman numerals as
    digits and the abbreviations written out, word by word as the page's search compares them."""
    s = unicodedata.normalize("NFD", nombre.upper())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"\bU\.?\s?H\.?(?=\s|$)", "UNIDAD HABITACIONAL", s)
    s = re.sub(r"\bU\.?\s+(?=HABITACIONAL\b)", "UNIDAD ", s)
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)
    return " ".join(palabra(x) for x in s.split())


def huella(filas, lista):
    lineas = ["\t".join(r[c] for c in COLUMNAS) for r in filas if r["lista"] == lista]
    return hashlib.sha256("\n".join(lineas).encode("utf-8")).hexdigest()


def cuentas(filas):
    c = {}
    for r in filas:
        k = (r["lista"], r["m"], r["tabla"])
        c[k] = c.get(k, 0) + 1
    return c


def leer():
    with open(TABLA, encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        assert lector.fieldnames == COLUMNAS, f"columns {lector.fieldnames} != {COLUMNAS}"
        filas = list(lector)
    for r in filas:
        r["n"] = int(r["fila"])
        r["p"] = int(r["pagina"])
        r["m"] = MUNICIPIOS.get(r["municipio"])
    return filas


def revisar(filas):
    """Every rule the table must keep; returns the count of rows per list."""
    errores = []
    vistos = set()
    for r in filas:
        donde = f"{r['lista']} {r['n']}"
        if r["lista"] not in LISTAS:
            errores.append(f"{donde}: unknown list")
            continue
        if (r["lista"], r["n"]) in vistos:
            errores.append(f"{donde}: repeated row")
        vistos.add((r["lista"], r["n"]))
        lo, hi = LISTAS[r["lista"]]["paginas"]
        if not lo <= r["p"] <= hi:
            errores.append(f"{donde}: page {r['p']} outside {lo}–{hi}")
        if r["m"] is None:
            errores.append(f"{donde}: municipio {r['municipio']!r} is not one of {sorted(MUNICIPIOS)}")
        nombre = r["colonia"]
        if not nombre.strip() or nombre != nombre.strip() or "\t" in nombre or "  " in nombre:
            errores.append(f"{donde}: {nombre!r} is empty, padded or has two spaces in a row")
        if nombre != nombre.upper():
            errores.append(f"{donde}: {nombre!r} is not as printed (the lists print capitals only)")
        if r["tabla"] not in ("", SEGUNDA) or (r["tabla"] and r["lista"] != "A"):
            errores.append(f"{donde}: table {r['tabla']!r}")
        misprint = r["lista"] == "E" and (r["lista"], r["n"]) in NOTA
        if bool(r["grafia_siapa"]) != misprint:
            errores.append(f"{donde}: grafia_siapa belongs on the annex rows {sorted(n for l, n in NOTA if l == 'E')} only")
    errores += [f"NOTA names {l} {n}, which the table lacks" for l, n in NOTA if (l, n) not in vistos]
    por_fila = {(r["lista"], r["n"]): r for r in filas}
    for (l, n), es in PARECIDAS.items():
        viejo = por_fila.get((l, n))
        if l == "E" or viejo is None:
            errores.append(f"PARECIDAS names {l} {n}, which is not an earlier row of the table")
            continue
        for e in es:
            if ("E", e) not in por_fila or por_fila[("E", e)]["m"] != viejo["m"]:
                errores.append(f"PARECIDAS: {l} {n} points to annex row {e}, missing or in another municipio")
    anexo = [r for r in filas if r["lista"] == "E"]
    if [r["n"] for r in anexo] != list(range(1, ANEXO_TOTAL + 1)):
        errores.append(f"annex: rows are not 1–{ANEXO_TOTAL} in order")
    corridas = [r["m"] for i, r in enumerate(anexo) if i == 0 or anexo[i - 1]["m"] != r["m"]]
    if corridas != ORDEN:
        errores.append(f"annex: municipios not in four runs {ORDEN}: {corridas}")
    en_anexo = {(r["m"], clave(r["colonia"])) for r in anexo}
    en_anexo |= {(r["m"], clave(r["grafia_siapa"])) for r in anexo if r["grafia_siapa"]}
    for r in filas:
        if r["lista"] != "E" and (r["m"], clave(r["colonia"])) in en_anexo:
            errores.append(f"{r['lista']} {r['n']} {r['colonia']}: the annex has this name in {r['m']}")
    for lista in LISTAS:
        rs = [r for r in filas if r["lista"] == lista]
        if [r["n"] for r in rs] != sorted(r["n"] for r in rs):
            errores.append(f"list {lista}: rows out of order")
        if [r["p"] for r in rs] != sorted(r["p"] for r in rs):
            errores.append(f"list {lista}: pages go backwards")
        orden = [(r["tabla"] != "", ORDEN.index(r["m"])) for r in rs if r["m"]]
        if orden != sorted(orden):
            errores.append(f"list {lista}: municipios out of the order {ORDEN} (each table on its own)")
    hay = cuentas(filas)
    for k in sorted(set(hay) | set(CUENTAS), key=str):
        if hay.get(k, 0) != CUENTAS.get(k, 0):
            errores.append(f"{' · '.join(x for x in k if x)}: {hay.get(k, 0)} rows, CUENTAS says {CUENTAS.get(k, 0)}")
    for lista in LISTAS:
        h = huella(filas, lista)
        if h != HUELLAS.get(lista):
            quien = "annex" if lista == "E" else f"list {lista}"
            errores.append(f"{quien} rows changed: their sha256 is {h}, HUELLAS[{lista!r}] says {HUELLAS.get(lista)!r}")
    cuenta = {k: sum(1 for r in filas if r["lista"] == k) for k in LISTAS}
    errores += [f"list {k}: no rows" for k, v in cuenta.items() if v == 0]
    if errores:
        sys.exit("descuento: pipelines/descuento_listas.tsv breaks its rules:\n  " + "\n  ".join(errores))
    return cuenta


ANEXO = {}


def li(r):
    attrs = f' id="{r["lista"].lower()}{r["n"]}" data-p="{r["p"]}"'
    if r["lista"] != "E":
        attrs += f' value="{r["n"]}"'
    if r["grafia_siapa"]:
        attrs += f' data-g="{html.escape(r["grafia_siapa"])}"'
    nota = NOTA.get((r["lista"], r["n"]))
    nota = f" <small>({nota})</small>" if nota else ""
    if (r["lista"], r["n"]) in PARECIDAS:
        enlaces = ", ".join(f'<a href="#e{e}">{html.escape(ANEXO[e]["colonia"])}</a> (fila {e}, pág. {ANEXO[e]["p"]})'
                            for e in PARECIDAS[(r["lista"], r["n"])])
        nota += f" <small>(parecido en el anexo: {enlaces})</small>"
    return f"<li{attrs}>{html.escape(' '.join(r['colonia'].split()))}{nota}</li>"


def abrir(lista, m=None):
    info = LISTAS[lista]
    extra = f' data-m="{m}"' if m else f' id="lista-{lista.lower()}"'
    return (f'<details class="lista" data-l="{lista}" data-u="{info["url"]}" data-t="{info["titulo"]}" '
            f'data-c="{info["corto"]}"{extra}>')


def bloque_anexo(filas):
    salida = []
    anexo = [r for r in filas if r["lista"] == "E"]
    for m in ORDEN:
        rs = [r for r in anexo if r["m"] == m]
        p0, p1 = rs[0]["p"], rs[-1]["p"]
        salida.append(abrir("E", m))
        salida.append(f'<summary><b>{m}</b> · {len(rs)} colonias <small>(filas {rs[0]["n"]} a {rs[-1]["n"]}, '
                      f'págs. {p0} a {p1})</small></summary>')
        salida.append(f'<ol class="cols" start="{rs[0]["n"]}" data-m="{m}">')
        salida.extend(li(r) for r in rs)
        salida.append("</ol>")
        salida.append("</details>")
    return "\n".join(salida)


def bloque_anteriores(filas):
    salida = []
    ANEXO.update({r["n"]: r for r in filas if r["lista"] == "E"})
    for lista in "DBA":
        info = LISTAS[lista]
        rs = [r for r in filas if r["lista"] == lista]
        lo, hi = info["paginas"]
        salida.append(abrir(lista))
        salida.append(f'<summary><b>{info["titulo"]}</b> · {len(rs)} colonias que el anexo no tiene con el mismo nombre '
                      f'en su municipio</summary>')
        salida.append(f'<p class="via">{info["anexo"]}, Periódico Oficial El Estado de Jalisco, '
                      f'<a href="{info["url"]}#page={lo}" rel="noopener">{info["fecha"]}, págs. {lo} a {hi}</a> '
                      f'(PDF, {info["mb"]} MB).</p>')
        if any(r["lista"] == lista and (r["lista"], r["n"]) in PARECIDAS for r in filas):
            salida.append(f'<p class="via">{NOTA_PARECIDAS}</p>')
        for tabla in ("", SEGUNDA):
            if tabla and any(r["tabla"] == tabla for r in rs):
                salida.append(f'<p>{NOTA_SEGUNDA} (<a href="{info["url"]}#page=4" rel="noopener">pág. 4</a>).</p>')
            for m in ORDEN:
                grupo = [r for r in rs if r["m"] == m and r["tabla"] == tabla]
                if grupo:
                    salida.append(f"<h3>{m}</h3>" if not tabla else f"<h3>{m} · «{tabla}»</h3>")
                    salida.append(f'<ol class="cols" data-m="{m}"' + (f' data-tabla="{tabla}"' if tabla else "") + ">")
                    salida.extend(li(r) for r in grupo)
                    salida.append("</ol>")
        salida.append("</details>")
    return "\n".join(salida)


def poner(texto, nombre, contenido):
    patron = re.compile(rf"(<!-- descuento\.py: {nombre} -->\n).*?(\n<!-- /descuento\.py: {nombre} -->)", re.S)
    nuevo, veces = patron.subn(lambda m: m.group(1) + contenido + m.group(2), texto)
    assert veces == 1, f"web/descuento.html: expected one «descuento.py: {nombre}» block, found {veces}"
    return nuevo


def main(argv):
    filas = leer()
    cuenta = revisar(filas)
    viejo = PAGE.read_text(encoding="utf-8")
    nuevo = poner(poner(viejo, "anexo", bloque_anexo(filas)), "anteriores", bloque_anteriores(filas))
    resumen = (f"{sum(cuenta.values())} rows: annex {cuenta['E']}; earlier rows outside it: "
               f"{cuenta['D']} (1 Dec), {cuenta['B']} (8 Oct), {cuenta['A']} (14 Aug)")
    if "--check" in argv:
        if nuevo != viejo:
            sys.exit("descuento: web/descuento.html is stale; run python3 pipelines/descuento.py")
        print(f"web/descuento.html up to date: {resumen}")
        return
    PAGE.write_text(nuevo, encoding="utf-8")
    print(resumen)


if __name__ == "__main__":
    main(sys.argv[1:])
