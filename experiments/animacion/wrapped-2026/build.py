#!/usr/bin/env python3
"""Writes film.html: the wrapped-animation template's head (styles, helpers, backgrounds, measured tables), DATA and escenas.js.

python3 experiments/animacion/wrapped-2026/build.py

Figures that come from the repo's data are computed and asserted here. Figures quoted from the press (2.3 millones, 627, 2,500, 40, 3,
18 de 297, 600, 4 de cada 10) are typed as guion.html has them; their sources are in guion.html's BEATS.
"""
import csv, json, pathlib, re

here = pathlib.Path(__file__).resolve().parent
root = here.parents[2]
W = root / "web"
miles = lambda n: f"{n:,}"

# ---------- figures ----------
sb = json.loads((W / "datos/siapabot-reportes.json").read_text())
zr = json.loads((W / "datos/zapopan-reportes.json").read_text())
d = json.loads((here / "datos.json").read_text())  # datos.py's output; rerun datos.py when the data changes
cols = {(c["m"], c["colonia"]): c for c in sb["colonias"]}

# b7: complaints counted once (lower bound), and SIAPAbot by municipio
c4 = sb["cuatro"]
assert c4["distintos"][0] == 29332 and c4["total_siapa"] == 21740
mun = c4["siapa_por_municipio"]
assert (mun["Guadalajara"], mun["Zapopan"], mun["Tlaquepaque"], mun["Tonalá"]) == (9465, 7208, 2779, 2272)
assert c4["inicio_siapa"].startswith("2026-10-23") and sb["rango_siapa"]["Guadalajara"][1] == "2026-11-19" and sb["rango_siapa"]["Zapopan"][1] == "2026-11-04"

# b8: most complaints on the SIAPA channel alone
por_siapa = sorted(sb["colonias"], key=lambda c: -c["siapa"])
assert (por_siapa[0]["colonia"], por_siapa[0]["m"], por_siapa[0]["siapa"]) == ("MONUMENTAL", "G", 371)

# b8b: most complaints on the other channels. Every row of Zapopan's list is one folio with one «origen».
zcsv = list(csv.DictReader(open(W / "datos/zapopan-reportes.csv", encoding="utf-8")))
assert len({r["folio"] for r in zcsv}) == len(zcsv) == 9828
lomas = [r for r in zcsv if r["colonia"].strip().upper() == "LOMAS DE LA PRIMAVERA"]
assert len(lomas) == 533 and sum(r["origen"] == "SIAPA" for r in lomas) == 70
otros = sorted(sb["colonias"], key=lambda c: -(c["reportes"] - c["siapa"]))
assert (otros[0]["colonia"], otros[0]["reportes"] - otros[0]["siapa"]) == ("LOMAS DE LA PRIMAVERA", 463)

# b9: top five, every channel
top = sorted(sb["colonias"], key=lambda c: -c["reportes"])[:5]
assert [(c["colonia"], c["reportes"]) for c in top] == [("LOMAS DE LA PRIMAVERA", 533), ("CIUDAD GRANJA", 472), ("MONUMENTAL", 390), ("SANTA ANA TEPETITLAN", 374), ("GUADALUPE INN", 362)]
NOMBRE = {"LOMAS DE LA PRIMAVERA": "Lomas de la Primavera", "CIUDAD GRANJA": "Ciudad Granja", "MONUMENTAL": "Monumental", "SANTA ANA TEPETITLAN": "Santa Ana Tepetitlán", "GUADALUPE INN": "Guadalupe Inn"}
MUN = {"Z": "Zapopan", "G": "Guadalajara"}

# b10: peaks and pipas
assert sb["pico"]["Zapopan"] == {"dia": "2026-10-23", "n": 1009} and sb["pico"]["Guadalajara"] == {"dia": "2026-11-11", "n": 785}
pipas = list(csv.DictReader(open(W / "datos/zapopan-pipas-por-dia.csv", encoding="utf-8")))
assert sum(int(r["pipas"]) for r in pipas) == 420 and len(pipas) == 20 and (pipas[0]["dia"], pipas[-1]["dia"]) == ("2026-10-15", "2026-11-03")

# b12: Zapopan's statuses
est = dict(zr["estatus"])
assert est["En proceso"] == 8857 and zr["total"] == 9828 and round(10 * 8857 / 9828) == 9
assert sb["fuentes"]["Zapopan"]["fecha"] == "2026-11-06"

# b3b: ammonia series (Agua GDL's reading of Gráfico 1, p. 5 of SIAPA's DG-135/2026)
serie = [(r["mes"], float(r["lectura_agua_gdl_grafico_1_pag_5_mg_l"])) for r in csv.DictReader(open(W / "datos/siapa-dg-135-2026-amoniacal.csv", encoding="utf-8"))]
assert len(serie) == 74 and serie[0][0] == "2020-01" and serie[-1][0] == "2026-02"
assert max(serie, key=lambda x: x[1]) == ("2026-01", 3.62) and 3.62 / 0.5 > 7
LIM = 0.5

# b5c: neighbours' posts
assert d["publicaciones"]["dos_semanas_o_mas"] == 787


def grafica():
    """900 x 520 chart in the slide's accent: the series, the limit, the peak. #clipr is opened by the scene."""
    X0, X1, Y0, Y1, top = 40, 860, 440, 70, 3.8
    x = lambda i: X0 + (X1 - X0) * i / (len(serie) - 1)
    y = lambda v: Y0 + (Y1 - Y0) * v / top
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, (_, v) in enumerate(serie))
    ip = [m for m, _ in serie].index("2026-01")
    return (f"<svg viewBox='0 0 900 520' width='900' height='520' style='overflow:visible;color:var(--ink)'>"
            f"<defs><clipPath id='cl'><rect id='clipr' x='0' y='0' width='0' height='520'/></clipPath></defs>"
            f"<line x1='{X0}' x2='{X1}' y1='{y(LIM):.1f}' y2='{y(LIM):.1f}' stroke='currentColor' stroke-width='3' stroke-dasharray='10 10' opacity='.8'/>"
            f"<text x='{X0}' y='{y(LIM) - 14:.1f}' fill='currentColor' font-size='30'>límite: 0.5</text>"
            f"<polyline clip-path='url(#cl)' points='{pts}' fill='none' stroke='currentColor' stroke-width='7' stroke-linejoin='round' stroke-linecap='round'/>"
            f"<circle class='pk' cx='{x(ip):.1f}' cy='{y(3.62):.1f}' r='13' fill='currentColor'/>"
            f"<text class='pk' x='{x(ip) - 26:.1f}' y='{y(3.62) + 12:.1f}' fill='currentColor' font-size='44' font-weight='800' text-anchor='end'>3.62 · enero 2026</text>"
            f"<text x='{X0}' y='500' fill='currentColor' font-size='30'>2020</text><text x='{X1}' y='500' fill='currentColor' font-size='30' text-anchor='end'>2026</text>"
            f"<text x='450' y='500' fill='currentColor' font-size='26' text-anchor='middle' opacity='.8'>mg/l de nitrógeno amoniacal</text></svg>")


F = lambda n: "fotos/" + n
for n in ["b1-agua-sucia.jpg", "b1-gobernador.jpg", "b3b-miravalle.jpg", "b8-estadio-jalisco.jpg", "cara-lemus.jpg", "cara-delgadillo.jpg", "cara-jauregui.jpg",
          "cara-barboza1.jpg", "cara-juarez1.jpg", "logo-siapabot.png", "logo-guazap.png", "logo-zapopan.png", "logo-aguagdl.svg"] + [f"collage-{i}.jpg" for i in range(1, 11)]:
    assert (here / "fotos" / n).exists(), n
collage = [F(f"collage-{i}.jpg") for i in range(1, 11)]
SIAPABOT = {"img": F("logo-siapabot.png"), "bare": 1}
GUAZAP = {"img": F("logo-guazap.png"), "bare": 1}

DATA = {
    "tag": "FUENTES AL FINAL",
    "dur": {"b1": 5.5, "b7b": 4.5, "b12b": 6.5, "b3b": 8.4, "b4": 7.8, "b5a": 3.2, "b5b": 4.2, "b5c": 5.5, "b7": 5.5, "b8": 6.0, "b8b": 4.5, "b9": 4.8,
            "b10": 9.5, "b11": 2.2, "b12": 4.5, "b13": 5.0, "b14": 4.2, "b15": 4.0},
    "b1": {"logo": F("logo-aguagdl.svg"), "mark": "2026", "over": "AGUA GDL", "head": "Guadalajara Wrapped 2026", "sub": "El año del agua", "fotos": [F("b1-agua-sucia.jpg"), F("b1-gobernador.jpg")]},
    "b7b": {"foto": F("cara-jauregui.jpg"), "lead": "Según el director del SIAPA, el tandeo afectaría a", "n": 23, "unit": "millones",
            "after": "de personas en 627 colonias de la zona metropolitana de Guadalajara.", "note": "*Ismael Jáuregui, director del SIAPA, en La Razón, 14 oct 2026."},
    "b12b": {"head": "¿Quién decide sobre tu agua?", "lines": 2, "rows": [
        {"foto": F("cara-lemus.jpg"), "name": "Pablo Lemus", "line": "Gobernador · dejó Las Pintas, acordó el tandeo"},
        {"foto": F("cara-delgadillo.jpg"), "name": "Verónica Delgadillo", "line": "Guadalajara · sobre la tarifa: «No es información que se consultó con nosotros»"},
        {"foto": F("cara-jauregui.jpg"), "name": "Ismael Jáuregui", "line": "SIAPA · «es complicado tener una vigilancia total»"},
        {"foto": F("cara-barboza1.jpg"), "name": "Luis Barboza", "line": "CEA · «De nada nos va a servir sanear» la presa"},
        {"foto": F("cara-juarez1.jpg"), "name": "Antonio Juárez Trueba", "line": "ExSIAPA · despedido en marzo"}], "tail": "*Lo que cada quien hizo o dijo, según la prensa."},
    "b3b": {"head": "En enero de 2026, el agua que llegaba a la Planta Miravalle tenía más de 7 veces el límite de nitrógeno amoniacal.", "svg": grafica(), "foto": F("b3b-miravalle.jpg"), "cap": "Planta 1 Miravalle",
            "line": "El nitrógeno amoniacal proviene de orinas y heces humanas.*", "note": "*Llega con las aguas negras, según el SIAPA: de las descargas que caen al canal de Las Pintas. Agua antes de limpiarla, no la de tu llave."},
    "b4": {"head": "¿Y en las casas?", "list": [
        {"tab": "N+ · UdeG", "n": "40", "size": 260, "line": "de turbiedad en el agua. Lo permitido: 3.<small>Investigadora de la UdeG, N+, 8 jul 2026</small>"},
        {"tab": "TELEDIARIO", "n": "18 de 297", "size": 112, "line": "muestras con bacterias de suciedad.<small>Salud Jalisco, Telediario, 30 jul 2026</small>"},
        {"tab": "MILENIO · CEDHJ", "n": "600", "size": 240, "line": "colonias con quejas por el agua desde 2019.<small>Derechos Humanos de Jalisco, Milenio, 8 jul 2026</small>"}]},
    "b5a": {"head": "En octubre, el gobierno dejó de usar el agua de Las Pintas.", "note": "*El gobernador dijo que le caían descargas irregulares y que los expertos recomendaron no usarla."},
    "b5b": {"lead": "Eso significó dejar de mandar", "n": 2500, "unit": "litros de agua por segundo", "after": "<b>Cerca de una cuarta parte de lo que usa la ciudad.</b>", "note": "*«Hasta» 2,500, según Publimetro, 8 oct 2026."},
    "b5c": {"head": "El 15 de octubre", "sub": "empezaron los cortes en <b>4 de cada 10 casas</b>.", "fotos": collage, "line": "Le llaman tandeo, pero hubo colonias sin agua hasta por semanas.*",
            "note": f"*{d['publicaciones']['dos_semanas_o_mas']} publicaciones de vecinos hablan de dos semanas o más. 40 % de los hogares, según el portal del gobierno."},
    "b7": {"plates": [SIAPABOT, GUAZAP], "lead": "Quejas por falta de agua", "n": c4["distintos"][0],
           "after": f"Solo en SIAPAbot:<br>Guadalajara <b>{miles(mun['Guadalajara'])}</b> · Zapopan <b>{miles(mun['Zapopan'])}</b><br>Tlaquepaque <b>{miles(mun['Tlaquepaque'])}</b> · Tonalá <b>{miles(mun['Tonalá'])}</b>",
           "note": "*23 oct–19 nov, en SIAPAbot, GuaZap y otros canales; cada queja contada una vez. Datos del SIAPA y de los municipios, por transparencia."},
    "b8": {"foto": F("b8-estadio-jalisco.jpg"), "tiles": collage, "plates": [SIAPABOT], "q": "La colonia con más quejas<br>en SIAPAbot fue…", "label": "La colonia con más quejas en SIAPAbot",
           "title": NOMBRE[por_siapa[0]["colonia"]], "by": "Guadalajara, junto al Estadio Jalisco", "statLabel": "Quejas al SIAPA", "n": por_siapa[0]["siapa"],
           "note": "*Del 23 oct al 19 nov. En Zapopan, los datos del SIAPA llegan al 4 nov."},
    "b8b": {"plates": [{"img": F("logo-zapopan.png"), "h": 68}, {"txt": "Zapopan 24/7"}, GUAZAP, {"txt": "Visores Zapopan"}, {"txt": "Teléfono 070"}],
            "lead": "La colonia con más quejas por las otras líneas fue…", "name": NOMBRE[otros[0]["colonia"]], "n": otros[0]["reportes"] - otros[0]["siapa"], "by": "Zapopan",
            "note": "*Quejas al municipio, sin contar las del SIAPA. Zapopan: 15 oct–4 nov."},
    "b9": {"head": "Las colonias con más quejas", "lines": 2, "rows": [{"name": NOMBRE[c["colonia"]] + (" (GDL)" if c["m"] == "G" else ""), "m": MUN[c["m"]], "n": c["reportes"]} for c in top], "tail": "¿Está la tuya? Búscala en aguagdl.com"},
    "b10": {"dur": 9.5, "mark": "2026", "head": "Los números más altos", "tiles": collage, "items": [
        {"n": miles(sb["pico"]["Zapopan"]["n"]), "label": "Quejas en un solo día", "name": "Zapopan", "by": "23 de octubre", "line": ""},
        {"n": str(sb["pico"]["Guadalajara"]["n"]), "label": "Quejas en un día", "name": "Guadalajara", "by": "11 de noviembre", "line": ""},
        {"n": "420", "label": "Pipas en 20 días", "name": "Zapopan", "by": "15 oct–3 nov", "line": "Pipas: camiones con tanque que mandó el municipio."}]},
    "b11": {"head": "¿Y qué pasó con esas quejas?"},
    "b12": {"lead": "En Zapopan, 9 de cada 10 seguían", "word": "«En proceso»", "n": est["En proceso"], "of": f"de {miles(zr['total'])}", "note": "*En la lista que el municipio fechó el 6 de noviembre."},
    "b13": {"head": "Tu 2026 en 5 líneas", "rows": ["Amoniaco en la planta: <b>7 veces</b> el límite", "Hasta <b>2,500</b> litros por segundo menos", "Cortes en <b>4 de cada 10</b> casas",
                                                  f"<b>{miles(c4['distintos'][0])}</b> quejas por falta de agua", "Zapopan: <b>9 de cada 10</b> «en proceso»"], "tail": "*Cada dato, con su fuente, al final."},
    "b14": {"a": "No lo normalices.", "b": "Repórtalo.", "body": "Si no te llega el agua o llega sucia. Y avisos gratis antes de cada corte, por Telegram.", "btn": "aguagdl.com"},
    "b15": {"head": "Fuentes", "rows": ["SIAPA, oficio DG-135/2026 (amoniaco)", "rotaciondeserviciosiapa.jalisco.gob.mx (cortes, 40 %)", "La Razón, 14 oct 2026 · El Informador, 6 y 8 oct 2026",
                                       "Publimetro, 8 oct 2026 · N+, 8 jul 2026", "Telediario, 30 jul 2026 y 24 jul 2025", "Milenio, 8 jul 2026 · La Crónica, 12 y 20 oct 2026",
                                       "Transparencia: folios 140279226001293 (SIAPA),", "140284626008421 (Guadalajara) y", "140292426004981 (Zapopan)", "Publicaciones de vecinos: aguagdl.com/reportes"]},
}
assert DATA["b10"]["dur"] == DATA["dur"]["b10"]
assert c4["fuente"]["folio"] == "140279226001293" and sb["fuentes"]["Guadalajara"]["folio"] == "140284626008421" and sb["fuentes"]["Zapopan"]["folio"] == "140292426004981"

# ---------- the template's parts ----------
CSS = """
  /* Guadalajara Wrapped 2026 (build.py): pieces the template has no scene for. Sizes follow the skill's (label 30-36, sentence 40, title 64, name 96). */
  .wb { display: inline-block; font-weight: 800; letter-spacing: -.01em; transform: scaleX(1.28); transform-origin: 50% 50%; text-align: center; }
  .giant { display: inline-block; font-size: 250px; line-height: 1; font-weight: 800; letter-spacing: -.02em; transform: scaleX(1.28); white-space: nowrap; }
  .note { font-size: 28px; line-height: 1.3; opacity: .8; padding: 0 120px; box-sizing: border-box; }
  .face-c { display: inline-block; border-radius: 50%; background-size: cover; background-position: center; box-shadow: 0 0 0 4px var(--ink), 0 0 44px var(--ink); }
  .plates { display: flex; gap: 22px; justify-content: center; align-items: center; flex-wrap: wrap; padding: 0 150px; }
  .plate { display: inline-flex; align-items: center; height: 84px; box-sizing: border-box; padding: 0 24px; border-radius: 16px; background: #fff; color: #111; font-weight: 800; font-size: 34px; }
  .plates > img { height: 84px; border-radius: 16px; }
  .btn { display: inline-block; background: var(--ink); color: #1a1a1a; font-weight: 800; font-size: 54px; padding: 26px 70px; border-radius: 99px; }
  .mono { position: absolute; left: 90px; right: 90px; top: 420px; font: 28px/1.7 ui-monospace, Menlo, "DejaVu Sans Mono", monospace; }
  #tag { position: absolute; left: 70px; top: 64px; font: 600 26px/1 ui-monospace, Menlo, "DejaVu Sans Mono", monospace; letter-spacing: .05em; color: var(--ink); }
  .face .cl { position: absolute; left: 45px; right: 190px; top: 640px; font-size: 52px; line-height: 1.18; }
  .face .cl small { display: block; margin-top: 34px; font-size: 30px; opacity: .8; }
  .row .ct { font-size: 56px; font-weight: 800; }
  .row b { font-weight: 800; }
"""
tpl = (root / ".claude/skills/wrapped-animation/plantilla.html").read_text().split("\n")
idx = lambda start, a=0: next(i for i in range(a, len(tpl)) if tpl[i].startswith(start))
i_style, i_foot, i_data, i_pal, i_T, i_clamp, i_scenes = idx("</style>"), idx('  <div id="foot">'), idx("/* DATA:"), idx("/* Palettes"), idx("/* Timeline"), idx("const clamp"), idx("/* ---------- scenes")
assert i_style < i_foot < i_data < i_pal < i_T < i_clamp < i_scenes
tablas = []
for nombre in ["const MARK_B =", "const MARK_Y", "const MARK_S", "const MARK_O", "const MARK_BLUR", "function markGrad", "const SCAN ", "const SCAN_W", "const scanAt", "const scanW", "const FLY_W", "const FLY_O",
               "const COLLAGE", "const CR_D", "const CR_LAG", "const CR_SWX", "const crRise"]:
    a = idx(nombre, i_scenes); b = a + 1
    while tpl[b].startswith("  "):
        b += 1  # a table or a function that runs over several lines
    tablas += tpl[a:b]
escenas = (here / "escenas.js").read_text()
out = (tpl[:i_style] + [CSS.strip("\n")] + tpl[i_style:i_foot] + ['  <div id="tag"></div>'] + tpl[i_foot:i_data]
       + ["/* DATA: written by build.py from the repo's data. Edit build.py, not this file. */", "const DATA = " + json.dumps(DATA, ensure_ascii=False) + ";", ""]
       + tpl[i_pal:i_T] + tpl[i_clamp:i_scenes] + ["/* Measured tables, copied from plantilla.html by build.py. */"] + tablas + ["", escenas, "</script>", "</html>"])
html = "\n".join(out).replace("<title>wrapped-animation · plantilla</title>", "<title>Guadalajara Wrapped 2026</title>")
(here / "film.html").write_text(html)
total = sum(DATA["dur"].values())
print(f"film.html {len(html):,} bytes; {len(DATA['dur'])} escenas; {total:.1f} s; {round(total * 30)} cuadros")
t = 0
for k, v in DATA["dur"].items():
    print(f"  {k:5} {t:6.1f}–{t + v:5.1f} s  cuadros {round(t * 30)}–{round((t + v) * 30) - 1}")
    t += v
