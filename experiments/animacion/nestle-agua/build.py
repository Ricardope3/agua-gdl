#!/usr/bin/env python3
"""Writes film.html from plantilla.html, carousel 24's JSON and its REPDA sums. Every figure and quote on screen is asserted here.

The carousel lives on the branch carrusel-nestle; by default it is read from that worktree (nothing is written there).
build.py [carousel dir]
"""
import html, json, pathlib, re, sys
here = pathlib.Path(__file__).parent
root = here.parents[2]
car = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / ".claude/worktrees/carrusel-nestle/experiments/carrusel"
c = json.loads((car / "carruseles/24-nestle-agua.json").read_text())
r = json.loads((car / "datos/nestle_repda.json").read_text())
F = c["fuentes"]
linea, barras, versus, lista, cierre = c["slides"]
assert [s["tipo"] for s in c["slides"]] == ["linea", "barras", "versus", "lista", "cierre"]
n = 0


def ok(cond, que):
    global n
    assert cond, que
    n += 1


# Ocotlán (REPDA, aguas subterráneas): sums and counts from datos/nestle_repda.json, and the five Nestlé titles in the source's cita.
tit = [t["m3_anio"] for t in r["nestle"]]
ok(tit == [874753, 570000, 410000, 260000, 216000], "Nestlé's five titles")
ok(sum(tit) == 2330753 == r["por_uso"]["INDUSTRIAL (NESTLE)"]["m3_anio"], "Nestlé sum")
ok(r["por_uso"]["INDUSTRIAL (NESTLE)"]["titulos"] == 5 == len(tit), "Nestlé count")
ok(all(f"{int(v):,}.00" in F["repda_ocot"]["cita"] for v in tit), "titles in the REPDA cita")
ok(r["por_uso"]["PUBLICO URBANO"] == {"titulos": 15, "m3_anio": 964091.0}, "público urbano")
ok(r["por_uso"]["AGRICOLA"] == {"titulos": 103, "m3_anio": 10054936.0}, "agrícola")
ok(round(2330753 / 964091, 1) == 2.4, "2.4 veces")
b = {x["nombre"]: x for x in barras["barras"]}
ok([b[k]["valor"] for k in ("Nestlé en Ocotlán", "Municipio de Ocotlán", "Ocotlán")] == [2330753, 964091, 10054936], "carousel bar values")
ok([b[k]["cuantos"] for k in ("Nestlé en Ocotlán", "Municipio de Ocotlán", "Ocotlán")] == ["5", "15", "103"], "carousel bar counts")

# Lagos de Moreno: CDP megalitres × 1,000 and the REPDA title.
cdp = F["cdp"]["cita"]
lagos = cdp[cdp.index("MX PL Lagos de Moreno-Lacteos"):]
zula = cdp[cdp.index("MX PL Zula"):cdp.index("MX PL Lagos de Moreno-Lacteos")]
ok("Reporting year January 1 2019 December 31 2019" in cdp, "CDP reporting year 2019")
ok("Withdrawals from groundwater - renewable 11 " in lagos and "produced/entrained water 296 " in lagos and "(megaliters/year) 307 " in lagos, "CDP Lagos 11, 296, 307")
ok(11000 + 296000 == 307000, "11,000 + 296,000")
ok("599,600.00 0 0.00 3 599,600.00" in F["repda_lagos"]["cita"], "REPDA Lagos: 599,600 and 3 wells")
ok(199600 + 200000 + 200000 == 599600 and all(x in F["repda_lagos"]["cita"] for x in ("199,600.00", "200,000.00")), "three wells sum")
ok(round(599600 / 11000, 1) == 54.5 and int(599600 / 11000) == 54, "unas 54 veces")

# Discharge: CDP Zula and REPDA JAL155912.
ok("withdrawals at this facility (megaliters/year) 415 " in zula and "groundwater - renewable 415 " in zula, "CDP Zula 415")
ok("discharges at this facility (megaliters/year) 341 " in zula and "Discharges to fresh surface water 341 " in zula, "CDP Zula 341")
ok(all(x in F["repda_desc"]["cita"] for x in ("712,500.00", "200,000.00", "OCOTLÁN", "RIO")), "REPDA discharge annexes")
ok(712500 + 200000 == 912500, "912,500")

# Quotes: each is word for word in its source's cita.
for cita, k in (("sin extraer el líquido del subsuelo", "foodtech"), ("cero agua", "foodtech"), ("Cero agua", "foodtech"), ("cero agua", "siglo"),
                ("100% del agua utilizada será reciclada", "exp")):
    ok(cita in F[k]["cita"], f"quote «{cita}» in {k}")
ok(F["exp"]["fecha"] == "2016-10-06", "Expansión's date")

# Wording: the template carries the carousel's text and the script's lines as written.
tpl = (here / "plantilla.html").read_text()
cuerpo = tpl[tpl.index('<div id="lienzo">'):tpl.index("<script>")]
texto = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", cuerpo)))
plano = lambda s: re.sub(r"\s+", " ", s.replace("**", "").replace("[[conagua]]", "CONAGUA").replace("[[nestle]]", "")).strip()
del_carrusel = [linea["kicker"], linea["titular"], linea["texto"], barras["kicker"], barras["titular"], barras["banda"], barras["aviso"],
                versus["kicker"], versus["titular"], versus["izq"]["kicker"], versus["izq"]["cifra"], versus["izq"]["texto"], versus["der"]["kicker"],
                versus["der"]["cifra"], versus["der"]["texto"], versus["destacado"], lista["kicker"], lista["titular"], *lista["items"],
                cierre["titular"], cierre["acciones"][1], cierre["url"]]
del_carrusel += [h["fecha"] + h["texto"] for h in linea["hitos"]]
del_carrusel += [x["nombre"] + x["uso"] + " · " + x["cuantos"] + " " + x["unidad"] + x["texto"] for x in barras["barras"]]
for s in del_carrusel:
    ok(plano(s) in texto, f"not on screen as the carousel has it: {plano(s)}")
ok("aguagdl.com/exige" not in tpl and "Pide cuentas" not in tpl, "no /exige line")
ok("<img" not in tpl and "logos/" not in tpl and "data:image" not in cuerpo, "no company logo, no shield")
# A permit is a limit: no line may say Nestlé extracts or discharges a permitted volume.
for m in re.finditer(r"(599,600|2,330,753|912,500)", texto):
    cerca = texto[max(0, m.start() - 110):m.end() + 20]
    ok(re.search(r"permis|permit", cerca), f"a permitted volume without «permiso»: {cerca}")

# Source lines: the carousel's footer wording (its build.py, footer()).
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def pie(s):
    out = []
    for k in s["fuentes"]:
        f = F[k]
        y, m, d = f["fecha"].split("-")
        e = f'{f["medio"]}, {"consultada el " if f.get("consultada") else ""}{int(d)} {MESES[int(m) - 1]} {y}'
        if e not in out:
            out.append(e)
    return "Fuente: " + "; ".join(out)


pies = [pie(s) for s in (linea, barras, versus, lista)]
ok(pies[1] == "Fuente: CONAGUA, Registro Público de Derechos de Agua (REPDA), 16 nov 2026", "slide 2's source line as rendered")

datos = {"lagos2019": 11000, "lagosPermiso": 599600, "nestle": 2330753, "municipio": 964091, "agricola": 10054936, "descarga2019": 341000, "pies": pies}
logo = (root / "web/logo.svg").read_text().strip()
assert tpl.count("/*DATOS*/{}") == 1 and tpl.count("<!--LOGO-->") == 2
out = tpl.replace("/*DATOS*/{}", json.dumps(datos, ensure_ascii=False)).replace("<!--LOGO-->", logo)
(here / "film.html").write_text(out)
print("film.html", len(out), "bytes;", n, "checks passed")
