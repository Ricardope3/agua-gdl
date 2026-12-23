#!/usr/bin/env python3
"""Build film.html for «Guadalajara Wrapped 2026» (guion v4.17).

  python3 build.py            # asserts every figure, checks the wording against the guion page, writes film.html
  python3 build.py --tiempos  # also prints the timeline (slide, start, seconds, frames)

film.html = the template's head (styles, helpers, traced backgrounds, measured tables: everything before its
«scenes» mark, with DATA, T and DUR replaced) + ESTILO + escenas-v417.js.

Three kinds of figure, each handled differently:
  COMPROBADO   recomputed here from a file in the repo; the build stops if it differs.
  ARITMETICA   two figures from a cited document, checked only against each other here.
  DEL_GUION    taken as the guion page words it; its source is in fuentes-v45.md and was not opened by this script.
The wording check compares every slide's words with the guion page's `texto`: a script word missing from the film stops the build.
"""
import csv, json, re, sys, html
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
PLANTILLA = REPO / ".claude/skills/wrapped-animation/plantilla.html"
GUION = AQUI / "guion-v417/index.html"
GASTO = REPO / ".claude/worktrees/siapa-gasto/experiments/siapa-gasto/salida/estado_analitico_reales.csv"

def miles(n): return f"{n:,}"

# ---------- figures recomputed from files (COMPROBADO) ----------
dat = json.loads((AQUI / "datos.json").read_text())
bot = json.loads((REPO / "web/datos/siapabot-reportes.json").read_text())["cuatro"]
por_mun = {k: sum(x or 0 for x in v) for k, v in bot["serie"].items()}
assert por_mun == {"Zapopan": 13784, "Guadalajara": 10481, "Tlaquepaque": 2779, "Tonalá": 2272}, por_mun
TOTAL = sum(por_mun.values()) + bot["sin_municipio"]
assert TOTAL == 29332 == bot["distintos"][0], (TOTAL, bot["distintos"])

gdl = list(csv.DictReader(open(REPO / "web/datos/guadalajara-reportes.csv")))
zap = list(csv.DictReader(open(REPO / "web/datos/zapopan-reportes.csv")))
# Colonias: the count the site publishes (pipelines/siapabot_reportes.py joins spellings of one colonia: «Lomas de La Primavera» 13 + 520).
sbc = json.loads((REPO / "web/datos/siapabot-reportes.json").read_text())["colonias"]
def top3(m): return [(c["colonia"], c["reportes"]) for c in sorted((c for c in sbc if c["m"] == m), key=lambda c: -c["reportes"])[:3]]
top_g, top_z = top3("G"), top3("Z")
assert top_g == [("MONUMENTAL", 390), ("ORO", 347), ("ATLAS", 327)], top_g
assert top_z == [("LOMAS DE LA PRIMAVERA", 533), ("CIUDAD GRANJA", 472), ("SANTA ANA TEPETITLAN", 374)], top_z
def canales(filas, colonia):
    d = {}
    for r in filas:
        if r["colonia"].strip().upper() == colonia: d[r["origen"].strip()] = d.get(r["origen"].strip(), 0) + 1
    return d
can_g, can_z = canales(gdl, "MONUMENTAL"), canales(zap, "LOMAS DE LA PRIMAVERA")
# b8 and b8b: the split by channel, as each ayuntamiento's list names the channel (the slide says SIAPAbot for «API-SIAPA» / «SIAPA»)
assert can_g == {"API-SIAPA": 371, "Teléfono 070": 18, "Presencial": 1}, can_g
assert sum(can_z.values()) == 533 and (can_z["24/7"], can_z["SIAPA"], can_z["Visores Zapopan"]) == (375, 70, 64), can_z
assert 533 - 375 - 70 - 64 == 24
def mas_usado(filas):
    d = {}
    for r in filas: d[r["origen"].strip()] = d.get(r["origen"].strip(), 0) + 1
    return max(d.items(), key=lambda x: x[1])
CANALES = {"Monumental": can_g, "Lomas de la Primavera": can_z}
canal_top_g, canal_top_z = mas_usado(gdl), mas_usado(zap)                  # b9's «Sobre todo por:»
assert canal_top_g[0] == "API-SIAPA" and canal_top_z[0] == "24/7", (canal_top_g, canal_top_z)

pico = dat["reportes_oficiales"]["pico"]
assert pico["Zapopan"] == {"dia": "2026-10-23", "n": 1009} and pico["Guadalajara"] == {"dia": "2026-11-11", "n": 785}
assert dat["pipas_zapopan"]["pipas"] == 420 and dat["pipas_zapopan"]["dias"] == 20
est = dat["zapopan_estatus"]
assert est["En proceso"] == 8857 and sum(est.values()) == 9828 == len(zap) and round(8857 / 9828 * 100) == 90
assert dat["publicaciones"]["dos_semanas_o_mas"] == 787

amo = [(r["mes"], float(r["lectura_agua_gdl_grafico_1_pag_5_mg_l"])) for r in csv.DictReader(open(REPO / "web/datos/siapa-dg-135-2026-amoniacal.csv"))]
assert len(amo) == 74 and amo[0][0] == "2020-01" and amo[-1][0] == "2026-02", (len(amo), amo[0], amo[-1])
PICO = max(amo, key=lambda x: x[1])
assert PICO == ("2026-01", 3.62) and PICO[1] / 0.5 > 7, PICO

obra = {}
for r in csv.DictReader(open(GASTO)):
    if r["concepto"] in ("6100", "6200"): obra[r["anio"]] = obra.get(r["anio"], 0) + float(r["devengado_pesos_2023"] or 0)
assert round((obra["2019"] / obra["2018"] - 1) * 100, 1) == -32.6, obra
assert round((obra["2025"] / obra["2018"] - 1) * 100) == -81, obra
QUEDA = obra["2025"] / obra["2018"]                                       # 0.191: the 2025 bar's height beside 2018's
assert round(QUEDA * 100) == 19

# ---------- ARITMETICA: ASEJ 2024, p. 67 (both figures as the guion gives them) ----------
COBRO, GASTO24 = 5_479_702_372, 5_184_059_607
assert COBRO - GASTO24 == 295_642_765 and round(GASTO24 / COBRO * 100, 1) == 94.6

DEL_GUION = ["n1: 1,502 y 1,013 (El Informador, 21 jun 2026)", "n2: 13 veces, 40 unidades, norma 3 (Telediario, 19 mar 2026)",
             "n3: 10 mil personas, 10 detenidos (Ricardo, 5 dic 2026; fuente por verificar)", "b5c: 4 de cada 10 casas, 40 % (portal del gobierno)",
             "m3: CEDHJ feb. 2022, Milenio mar. 2026", "m4: $5,480M (ASEJ 2024, p. 67)", "b12b: lo que cada quien hizo o dijo (prensa)", "b15: la lista de fuentes"]

# ---------- the chart (b3b) ----------
def grafica():
    W, H, y0, k = 86, 46, 39.3, 9.8                                        # y = y0 - mg/L * k: the limit 0.5 at 34.4, the peak 3.62 at 3.8
    pts = " ".join(f"{i * W / (len(amo) - 1):.1f},{y0 - v * k:.1f}" for i, (_, v) in enumerate(amo))
    ip = amo.index(PICO); px, py = ip * W / (len(amo) - 1), y0 - PICO[1] * k
    return (f"<svg viewBox='-2 -4 {W + 4} {H + 6}' style='width:900px;height:auto;overflow:visible'>"
            f"<defs><clipPath id='clip'><rect id='clipr' x='-2' y='-6' width='0' height='60'/></clipPath></defs>"
            f"<line x1='0' x2='{W}' y1='{y0 - .5 * k:.1f}' y2='{y0 - .5 * k:.1f}' stroke='#f2f2f2' stroke-dasharray='1.5 1.5' stroke-width='.35'/>"
            f"<text x='0' y='{y0 - .5 * k - 1.2:.1f}' fill='#f49088' font-size='2.9'>límite 0.5</text>"
            f"<polyline clip-path='url(#clip)' points='{pts}' fill='none' stroke='#f49088' stroke-width='1.1' stroke-linejoin='round'/>"
            f"<circle class='pk' cx='{px:.1f}' cy='{py:.1f}' r='1.5' fill='#f49088'/>"
            f"<text class='pk' x='{W}' y='{py - 3.2:.1f}' fill='#f49088' font-size='4.2' font-weight='800' text-anchor='end'>3.62 · ene 2026</text>"
            f"<text x='0' y='{H + 1}' fill='#f49088' font-size='2.9' opacity='.8'>2020</text><text x='{W}' y='{H + 1}' fill='#f49088' font-size='2.9' opacity='.8' text-anchor='end'>2026</text></svg>")

# ---------- DATA: every word on screen (wording: guion v4.17, final) ----------
F, G, L = "fotos/", "guion-v417/", "logos/"
def logo(ruta, h):
    """A logo with its width, read from the file: the slide is measured before its pictures load."""
    b = (AQUI / ruta).read_bytes()
    if ruta.endswith(".png"): w0, h0 = int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
    else: w0, h0 = map(float, re.search(r'viewBox="[\d.-]+ [\d.-]+ ([\d.]+) ([\d.]+)"', b.decode()).groups())
    return {"img": ruta, "h": h, "w": round(h * w0 / h0, 1)}
def video(nombre):
    """A video tile (render b): the clip as numbered JPEG frames cut to the tile's size at 4K, written by videos_b.py; the scene shows one per 1/30 s."""
    d = AQUI / F / "videos-b" / nombre; n = len(list(d.glob("*.jpg")))
    assert n and (d / "0000.jpg").exists(), f"no frames for {nombre}: run python3 videos_b.py"
    return {"base": F + f"videos-b/{nombre}/", "n": n}
LSB, LGZ, LZA = logo(G + "logos/siapabot-lav.png", 62), logo(G + "logos/guazap-lav.png", 70), logo(G + "logos/zapopan-lav.png", 92)
COLLAGE_FOTOS = [F + f"collage-{i}.jpg" for i in range(1, 11)]
# The Agua GDL mark (web/logo.svg: the drop in two blues, its highlight and «GDL» in white). In the intro, in its own colours (ours; Ricardo kept it on
# 5 Dec 2026); in the footer, one colour, the slide's accent (SKILL «Logos»): the drop as a mask with the white cut out.
LOGO = (REPO / "web/logo.svg").read_text()
TRAZOS, VB = re.findall(r"<path [^>]*/>", LOGO), re.search(r'viewBox="([^"]+)"', LOGO).group(1)
assert len(TRAZOS) == 3 and 'fill="#ffffff"' in TRAZOS[2] and VB == "297 183 500 726", "web/logo.svg changed: look at it before rebuilding"
GOTA = f"<svg viewBox='{VB}' width='100%' height='100%' style='display:block;overflow:visible'>{''.join(TRAZOS)}</svg>"
negro = lambda tr: re.sub(r'fill="#[0-9a-f]{6}"', 'fill="black"', tr)
CRECIENTE = negro(TRAZOS[1]).replace('fill="black"', 'fill="black" stroke="black" stroke-width="3"')   # the stroke closes the hairline where the two blues meet
PIE_SVG = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{VB}'><mask id='m'><rect x='297' y='183' width='500' height='726' fill='white'/>"
           f"{negro(TRAZOS[2])}</mask><g mask='url(#m)'>{negro(TRAZOS[0])}{CRECIENTE}</g></svg>")
from urllib.parse import quote
PIE_URL = "data:image/svg+xml," + quote(PIE_SVG)
DUR = dict(b1=7.0, n1=6.5, n2=7.5, b3b=10.5, n3=11.0, b5c=8.5, b7=8.5, b8=8.5, b8b=7.5, b9=8.5, b10=10.0, b11=2.5, b12=6.0,
           m1=6.5, m2=8.0, m3=6.5, m4=10.5, m5=7.0, m6=4.5, b13=8.5, b12b=17.0, b15=3.0)
DATA = {
 "dur": DUR, "anios": ["2018", "2019", "2022", "2024", "2025"], "t": {"zoom": 5.2, "barra": 1.2},
 "b1": {"mark": "Agua GDL", "svg": GOTA, "over": "AGUA GDL", "head": "Guadalajara Wrapped 2026", "sub": "El año del agua", "fondo": F + "b1-agua-sucia.jpg", "foto": F + "b1-gobernador.jpg"},
 "n1": {"lead": "De enero a marzo de 2026:", "n": 1502, "after": "reportes por agua turbia, con olor, de color raro o con sedimentos.",
        "b": "En 2025, en los mismos meses, fueron 1,013.", "note": "*Datos del SIAPA, en El Informador, 21 jun 2026."},
 "n2": {"lead": "En marzo, investigadores de la UdeG encontraron muestras de agua en la ZMG con hasta", "n": 13, "unit": "veces", "b": "la turbiedad que permite la norma.*",
        "vids": [video("n2-vallarta"), video("n2-rosario")],
        "note": "*Hasta 40 unidades; la norma (NOM-127) permite 3. Telediario, 19 mar 2026."},
 "b3b": {"head": "¿Por qué la mala calidad del agua?",
         "b": "Según datos del SIAPA, en enero de 2026 el agua que llegaba a la Planta Miravalle ya tenía más de 7 veces el límite de nitrógeno amoniacal.",
         "svg": grafica(), "foto": F + "b3b-miravalle.jpg", "line": "El nitrógeno amoniacal proviene de <b>orinas y heces humanas</b>.*",
         "note": "*Llega con las aguas negras, según el SIAPA: de las descargas que caen al canal de Las Pintas. Agua antes de limpiarla, no la de tu llave."},
 "n3": {"a": "11 de octubre", "b": "La primera mega marcha",
        "p1": "<b>10 mil personas</b> caminaron de La Minerva a Casa Jalisco por agua limpia. La policía usó <b>gas lacrimógeno</b> cuando el gobernador había dicho que la marcha sería segura, incluso para las familias.",
        "p2": "Se vio el uso de <b>fuerza excesiva</b> por la policía, y <b>10 detenidos</b> denunciaron golpes dentro de Casa Jalisco.",
        "vids": [video("n3-policia"), video("n3-colmena"), video("n3-humo")]},
 "b5c": {"a": "<b>En octubre, el gobierno dejó de usar el agua de Las Pintas</b>* y <b>el 15 de octubre</b> empezaron los cortes en <b>4 de cada 10 casas</b>.",
         "b": "Le llaman tandeo, pero hubo colonias sin agua hasta por semanas.**", "fotos": COLLAGE_FOTOS, "lugares": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
         "note": "*El gobernador dijo que le caían descargas irregulares y que los expertos recomendaron no usarla.<br>**787 publicaciones de vecinos hablan de dos semanas o más. 40 % de los hogares, según el portal del gobierno."},
 "b7": {"logos": [LSB, LGZ], "lead": "Del 15 de octubre al 19 de noviembre, en <b>SIAPAbot</b>, <b>GuaZap</b> y otros canales:", "n": TOTAL, "unit": "quejas por falta de agua",
        "bars": [{"name": m, "n": por_mun[m], "txt": miles(por_mun[m])} for m in ("Zapopan", "Guadalajara", "Tlaquepaque", "Tonalá")],
        "note": "*Cada queja contada una vez. Datos del SIAPA y de los municipios por transparencia; 15 oct–19 nov. Guadalajara y Zapopan mandaron sus propias listas; de Tlaquepaque y Tonalá solo hay SIAPAbot."},
 "b8": {"logos": [[logo(L + "guadalajara-lav.svg", 96), LSB], [{"txt": "Teléfono 070"}, LGZ]], "q": "En Guadalajara, la colonia con más quejas fue…", "title": "Monumental", "n": top_g[0][1],
        "by": "371 por SIAPAbot · 18 por el 070 · 1 en persona", "foto": F + "b8-estadio-jalisco.jpg", "tiles": COLLAGE_FOTOS,
        "note": "*Lista de quejas del Ayuntamiento de Guadalajara, por transparencia. 15 oct–19 nov."},
 "b8b": {"logos": [[LZA, {"txt": "Zapopan 24/7"}, LSB], [{"txt": "Visores Zapopan"}, LGZ]], "q": "En Zapopan, la colonia con más quejas fue…", "name": "Lomas de la Primavera", "n": top_z[0][1],
         "by": "375 por la línea Zapopan 24/7 · 70 por SIAPAbot · 64 por Visores · 24 por otras", "note": "*Lista de quejas del Ayuntamiento de Zapopan, por transparencia. Solo llega al 4 nov."},
 "b9": {"head": "Las colonias con más quejas", "lists": [
          {"escudo": L + "guadalajara-cor.svg", "name": "Guadalajara", "rows": [["Monumental", 390], ["Oro", 347], ["Atlas", 327]], "por": "Sobre todo por:", "logo": logo(G + "logos/siapabot-cor.png", 56)},
          {"escudo": G + "logos/zapopan-cor.png", "name": "Zapopan", "rows": [["Lomas de la Primavera", 533], ["Ciudad Granja", 472], ["Santa Ana Tepetitlán", 374]], "por": "Sobre todo por:", "logo": {"txt": "Zapopan 24/7"}}],
        "q": "¿Está la tuya? Búscala en aguagdl.com",
        "note": "*Listas de cada ayuntamiento, por transparencia: Guadalajara 15 oct–19 nov, Zapopan 15 oct–4 nov. Tlaquepaque y Tonalá: el SIAPA no dio la colonia."},
 "b10": {"head": "Los números más altos", "mark": "2026", "ch": [2.2, 4.8, 7.4], "tiles": COLLAGE_FOTOS, "items": [
          {"rank": "1", "n": "1,009", "name": "1,009 quejas en un solo día", "by": "Zapopan, 23 de octubre", "two": True},
          {"rank": "2", "n": "785", "name": "785 en un día", "by": "Guadalajara, 11 de noviembre"},
          {"rank": "3", "n": "420", "name": "420 pipas", "by": "(camiones con tanque) mandó Zapopan en 20 días"}]},
 "b11": {"head": "¿Y qué pasó con esas quejas?"},
 "b12": {"lead": "En Zapopan,", "n": 9, "of": "de cada 10", "word": "seguían “En proceso”", "pct": "(o 90 %)", "note": "8,857 de 9,828, en la lista que el municipio fechó el 6 de noviembre."},
 "m1": {"foto": G + "m/lemus.jpg", "a": "Pablo Lemus llama al problema del agua “este tema de décadas”.", "b": "Veamos qué hizo Movimiento Ciudadano cuando llegó al poder.", "note": "*@PabloLemusN en X, 1 nov. 2026."},
 "m5": {"queda": round(QUEDA, 4)},
 "tunel": [
  {"id": "m2", "a": "2019", "acc": "cor", "circ": f"<img src='{G}m/alfaro.jpg' style='width:100%;height:100%;object-fit:cover;display:block'>",
   "tx": "El primer año de MC en el poder.<br>¿Y qué hacen?<br><b>RECORTAN la inversión en obra pública del SIAPA:</b><span class='w'>32.6 %</span>",
   "ast": "Menos dinero para obras: tubos nuevos, arreglar tubos rotos y fugas, pozos y plantas que limpian el agua.<br>*Obra pública (conceptos 6100 y 6200), gasto devengado, 2019 contra 2018, ya descontada la inflación."},
  {"id": "m3", "a": "2022", "acc": "lim", "circ": f"<img src='{G}m/cedhj-10-2022.jpg' style='width:432px;height:auto;display:block;transform:rotate(-5deg) translateY(43px);box-shadow:0 16px 43px rgb(0 0 0 / .7)'>",
   "tx": "La Comisión Estatal de Derechos Humanos <b>comprobó</b> que se violaron los derechos al agua y a la salud. 😡<br><b>¿Qué hizo MC con esta info? 🤔</b>", "ast": "CEDHJ, feb. 2022 · Milenio, mar. 2026"},
  {"id": "m4", "a": "2024", "acc": "lav", "draw": "dona", "txs": "font-size:35px",
   "circ": "<div class='zoom'><div class='hoyo'><b>94.6 %</b><span>usado</span></div></div><div class='zl'><span style='top:62px'>el 5.4 % que no usó:</span><b>$295,642,765</b><span style='top:462px;font-size:28px'>casi 300 millones<br>de pesos</span></div>",
   "tx": "El SIAPA cobró <b>más de 5 mil millones</b> de pesos 🤑, como anillo al dedo 💍, porque su propio plan 📝 decía que su equipo estaba obsoleto.<br>Pero solo usó el <b>94.6%</b> de su dinero 😐<br>¿A dónde se fueron los <b>$295 millones</b> de pesos que no gastó? 🤷‍♂️🤷‍♀️💸",
   "ast": "SIAPA cobró $5,480M y gastó $295M menos. ASEJ, auditoría 2024, p. 67."},
  {"id": "m5", "a": "2025", "acc": "cor", "draw": "barras",
   "circ": "<div class='barras'><div><span style='height:259px;background:#3a64d8'></span><b>2018</b></div><div><span class='rojo' style='background:#d02020'></span><b>2025</b></div></div>",
   "tx": "Para el 2025, el SIAPA ya había reducido su inversión en obra pública<span class='w' style='color:#ff4a3a'>81%</span>comparado con 2018.",
   "ast": "Ya descontada la inflación. Fuente: estados financieros de cierre del SIAPA, 2018–2025."}],
 "m6": {"head": "No son décadas. Son los años en los que Movimiento Ciudadano ha estado en el poder.", "url": "aguagdl.com"},
 "b13": {"head": "Tu 2026 en 5 líneas", "rows": [
          "Llegando a 2026, SIAPA recorta la inversión a obra pública: <b>−81 %</b> de 2018 a 2025", "Amoniaco en el agua de la planta: <b>7 veces el límite</b>",
          "Cortes en <b>4 de cada 10</b> casas", f"<b>{miles(TOTAL)}</b> quejas por falta de agua", "En Zapopan, <b>9 de cada 10</b> “en proceso”"],
         "note": "*Cada dato, con su fuente, al final."},
 "b12b": {"head": "¿Quién decide sobre tu agua?", "pack": "¿Quién decide sobre tu agua?", "tab": "AGUA GDL 2026", "sw": [5.6, 10.0, 12.4, 14.6],
          "note": "*Lo que cada quien hizo o dijo, según la prensa.", "list": [
           {"foto": F + "cara-lemus.jpg", "name": "Pablo Lemus", "rol": "gobernador", "line": "Dejó de usar Las Pintas y acordó el tandeo con los alcaldes del SIAPA."},
           {"foto": F + "cara-delgadillo-ricardo.jpg", "name": "Verónica Delgadillo", "rol": "alcaldesa de Guadalajara", "line": "Su municipio está en la Junta del SIAPA que acordó el tandeo. Su representante votó por subir la tarifa del agua de 2026; ella dijo: “No es información que se consultó con nosotros”."},
           {"foto": F + "cara-jauregui.jpg", "name": "Ismael Jáuregui", "rol": "director del SIAPA", "line": "“es complicado tener una vigilancia total” del canal."},
           {"foto": F + "cara-barboza1.jpg", "name": "Luis Barboza", "rol": "titular de la CEA", "line": "“De nada nos va a servir sanear” la presa si le sigue llegando agua residual."},
           {"foto": F + "cara-juarez1.jpg", "name": "Antonio Juárez Trueba", "rol": "exdirector del SIAPA", "line": "Despedido en marzo."}]},
 "b15": {"head": "Fuentes", "url": "aguagdl.com", "rows": [
          "SIAPA, oficio DG-135/2026 (amoniaco) y estados financieros 2018–2025", "ASEJ, Informe Individual del SIAPA 2024 · CEDHJ, Recomendación 10/2022",
          "Transparencia: folios 140279226001293 (SIAPA), 140284626008421 (Guadalajara) y 140292426004981 (Zapopan); Protección Civil de Zapopan, oficio 011300/2026/0150",
          "rotaciondeserviciosiapa.jalisco.gob.mx (cortes, 40 %)", "El Informador, 23 mar, 21 jun, 6 y 8 oct 2026 · Telediario, 24 jul 2025 y 19 mar 2026",
          "Animal Político, 12, 15 y 18 oct 2026 · El Imparcial e Infobae, 11 oct 2026", "La Crónica, 12 y 20 oct 2026 · @PabloLemusN en X, 1 nov 2026", "Publicaciones de vecinos: aguagdl.com/reportes", "Fotos de Lemus: ComunicaciónJalisco, CC BY-SA 4.0"]},
}
# Render b: a picture with a larger copy of the same picture and crop in fotos/grandes/ (README «Render b») uses it; the rest keep render a's file.
def mejor(o):
    if isinstance(o, dict): return {k: mejor(v) for k, v in o.items()}
    if isinstance(o, list): return [mejor(v) for v in o]
    if isinstance(o, str): return re.sub(r"(?:fotos/|guion-v417/)((?:m/)?[\w.-]+\.jpg)", lambda m: F + "grandes/" + m.group(1) if (AQUI / F / "grandes" / m.group(1)).exists() else m.group(0), o)
    return o
DATA = mejor(DATA)
ORDEN = "b1 n1 n2 b3b n3 b5c b7 b8 b8b b9 b10 b11 b12 m1 m2 m3 m4 m5 m6 b13 b12b b15".split()
assert list(DUR) == ORDEN


# ---------- wording: every script word is on its slide ----------
def palabras(t):
    t = re.sub(r"<[^>]+>", " ", html.unescape(t)); t = re.sub(r"\[[^\]]*\]", " ", t)
    return [w.strip(".,:;").lower() for w in re.findall(r"[\wÁÉÍÓÚÑáéíóúñü$%,.−/@-]+", t) if w.strip(".,:;")]
def cadenas(o, k=""):
    if isinstance(o, str): return [] if k in ("foto", "fondo", "img", "escudo", "fotos", "tiles", "vids", "base", "svg", "acc", "id", "draw", "txs", "mark", "tab", "pack", "n", "rank") or o.endswith((".jpg", ".png", ".svg")) else [o]
    if isinstance(o, dict): return [s for kk, v in o.items() for s in cadenas(v, kk)]
    if isinstance(o, list): return [s for v in o for s in cadenas(v, k)]
    return []
src = GUION.read_text()
guion = {m.group(1): m.group(2).replace('\\"', '"') for m in re.finditer(r'\{ id: "(\w+)",[^\n]*?texto: "((?:[^"\\]|\\.)*)"', src)}
mal = 0
for i in ORDEN:
    d = next((y for y in DATA["tunel"] if y["id"] == i), None) or DATA[i]
    film = palabras(" ".join(cadenas(d)) + (" " + miles(d["n"]) if isinstance(d, dict) and isinstance(d.get("n"), int) else "") + (" " + d["a"] if "circ" in d else "")
                    + (" " + " ".join(f"{a} {miles(b)}" for L_ in d.get("lists", []) for a, b in L_["rows"])) + (" " + " ".join(b["txt"] + " " + b["name"] for b in d.get("bars", []))))
    g = guion[i]; sin_que = re.sub(r"<span class='que'>.*?</span>", " ", g, flags=re.S)
    falta = [w for w in palabras(sin_que) if w not in film and (i, w) != ("b1", "marca")]
    sobra = [w for w in film if w not in palabras(g) and w not in palabras(re.sub(r"[\[\]]", " ", g))]
    if falta or sobra: print(f"  {i}: falta {falta} | de más {sobra}")
    mal += bool(falta)
if mal: sys.exit(f"{mal} láminas con palabras del guion que no están en la película")

# ---------- write film.html ----------
ESTILO = """
  .wb { display: inline-block; font-weight: 800; letter-spacing: -.01em; transform: scaleX(1.28); line-height: 1.12; text-wrap: balance; }
  .giant { display: inline-block; font-size: 250px; font-weight: 800; line-height: 1; letter-spacing: -.02em; transform: scaleX(1.28); white-space: nowrap; }
  .note { font-size: 25px; line-height: 1.32; opacity: .8; padding: 0 110px; box-sizing: border-box; text-wrap: balance; }
  .body { text-wrap: balance; }
  .face-c { border-radius: 50%; background-size: cover; background-position: center; box-shadow: 0 0 0 6px var(--ink), 0 0 60px var(--ink); margin: 0 auto; flex: none; }
  .logos { display: flex; justify-content: center; align-items: center; gap: 34px; height: 100px; }
  .ochip { border: 3px solid var(--ink); border-radius: 40px; padding: 9px 30px; font-size: 27px; font-weight: 800; white-space: nowrap; }
  .vids { display: flex; justify-content: center; gap: 30px; }
  .vids.tres { display: grid; grid-template-columns: 398px 398px; grid-template-rows: 398px 398px; gap: 24px; width: 820px; margin: 0 auto; }
  .vids.tres .vt:first-child { grid-row: span 2; height: 820px; }
  .vt { position: relative; width: 398px; height: 398px; background-size: cover; background-position: center; box-shadow: 0 10px 30px #0008; }
  .vids:not(.tres) .vt { width: 400px; height: 500px; }
  .vt .vf { display: block; width: 100%; height: 100%; object-fit: cover; }
  .lado { display: flex; gap: 40px; align-items: center; padding: 0 110px; }
  .bars { width: 860px; margin: 0 auto; text-align: left; }
  .bars > div { display: grid; grid-template-columns: 250px 1fr 150px; align-items: center; height: 116px; border-top: 2px solid var(--ink); }
  .bars > div:last-child { border-bottom: 2px solid var(--ink); }
  .bars b { font-size: 36px; } .bars em { font-style: normal; font-weight: 800; font-size: 40px; text-align: right; }
  .bars i { display: block; height: 46px; } .bars u { display: block; height: 100%; background: var(--ink); width: 0; }
  .row .ct { font-size: 52px; font-weight: 800; }
  .lhead { position: absolute; left: 67px; width: 946px; height: 90px; display: flex; align-items: center; gap: 26px; font-size: 54px; }
  .lhead img { height: 78px; } .lhead .wide { transform-origin: 0 50%; }
  .ltail { position: absolute; left: 43px; width: 993px; height: 86px; border-top: 2px solid var(--ink); display: flex; align-items: center; gap: 22px; font-size: 32px; padding: 0 24px; box-sizing: border-box; }
  .ty { top: 420px; font: 900 140px/1 "Helvetica Neue", Arial, sans-serif; transform: scaleX(1.28); text-shadow: 0 0 43px color-mix(in srgb, var(--ink) 45%, transparent); }
  .tc { position: absolute; left: 259px; top: 600px; width: 562px; height: 562px; box-sizing: border-box; border-radius: 50%; border: 8px solid var(--ink); box-shadow: 0 0 43px color-mix(in srgb, var(--ink) 70%, transparent), inset 0 0 32px color-mix(in srgb, var(--ink) 35%, transparent); background: #141416; overflow: hidden; display: grid; place-items: center; text-align: center; color: #fff; }
  .tx { top: 1195px; font: 500 41px/1.25 "Helvetica Neue", Arial, sans-serif; padding: 0 70px; box-sizing: border-box; text-shadow: 0 1px 6px rgb(0 0 0 / .6); text-wrap: balance; }
  .tx b { font-weight: 800; } .tx .w { display: block; font: 900 80px/1.05 "Helvetica Neue", Arial, sans-serif; transform: scaleX(1.2); margin-top: 6px; }
  .ychips { position: absolute; top: 1548px; left: 540px; display: flex; gap: 22px; }
  .ychips span { flex: none; width: 205px; height: 76px; border-radius: 76px; background: rgb(255 255 255 / .08); color: #fff; display: grid; place-items: center; font: 800 37px/1 "Helvetica Neue", Arial, sans-serif; }
  .ychips span.on { background: var(--ink); color: #111; }
  .zoom { width: 454px; height: 454px; border-radius: 50%; display: grid; place-items: center; transform-origin: 193.6px 32.6px; }
  .hoyo { width: 335px; height: 335px; border-radius: 50%; background: #141416; display: grid; place-items: center; align-content: center; color: var(--ink); }
  .hoyo b { font: 900 86px/1 "Helvetica Neue", Arial, sans-serif; } .hoyo span { font: 32px/1.2 sans-serif; }
  .zl { position: absolute; inset: 0; text-align: center; }
  .zl b { position: absolute; left: 0; right: 0; top: 244px; font: 900 60px/1 "Helvetica Neue", Arial, sans-serif; color: #111; transform: scaleX(1.1); }
  .zl span { position: absolute; left: 0; right: 0; font: 700 33px/1.12 "Helvetica Neue", Arial, sans-serif; color: var(--ink); }
  .barras { display: flex; align-items: flex-end; gap: 65px; height: 324px; margin-top: 43px; }
  .barras > div { display: flex; flex-direction: column; align-items: center; gap: 11px; } .barras span { width: 119px; border-radius: 11px; display: block; } .barras b { font-size: 37px; }
  .mono { position: absolute; left: 90px; right: 90px; top: 350px; font: 30px/1.42 ui-monospace, Menlo, monospace; color: #cfcfcf; text-align: left; }
  .mono p { margin: 0 0 26px; }
  #deck .face .pic { width: 440px; height: 440px; left: 45px; top: 56px; }
  #deck .face .nm { top: 540px; font-size: 68px; line-height: 1.02; }
  #deck .face .cl { position: absolute; left: 45px; right: 190px; top: 700px; border-top: 3px solid #f2f2f2; padding-top: 24px; font-size: 39px; line-height: 1.28; }
  #deck .face .cl b { display: block; font-size: 31px; letter-spacing: .05em; text-transform: uppercase; margin-bottom: 16px; }
  #deck .face .rk { position: absolute; right: 190px; top: 60px; font: 900 110px/1 "Helvetica Neue", Arial; color: #f2f2f2; }
  #pack b { font-size: 150px; }
  #pack { top: 374px; } #strip { top: 316px; }   /* the template's pack ends at 1760 px, on the footer's mark: 40 px higher (beside clip 08, 5 Dec 2026) */
  #foot i { width: 69px; height: 100px; border-radius: 0; background: var(--ink); -webkit-mask: url("PIE_URL") center / contain no-repeat; mask: url("PIE_URL") center / contain no-repeat; }   /* Ricardo, 5 Dec 2026: the footer's circle is the Agua GDL drop */
""".replace("PIE_URL", PIE_URL)
p = PLANTILLA.read_text()
MARCA = "/* ---------- scenes ---------- */"
cabeza = p[: p.index(MARCA)]
# The template defines its measured tables (MARK_*, SCAN*, FLY_*, COLLAGE, CR_*, FLIP_A…) and small helpers after the «scenes» mark,
# between its demo scenes. Carry every top-level const/function from there except the demo's own plumbing and its draw functions.
FUERA = {"S", "scene", "PUSH", "ORDER", "q"}
tablas, dentro = [], False
for ln in p[p.index(MARCA):p.index("</script>", p.index(MARCA))].split("\n")[1:]:
    m = re.match(r"(?:const|function) (\w+)", ln)
    if m: dentro = m.group(1) not in FUERA and not m.group(1).startswith("draw")
    elif not ln.startswith((" ", "\t")): dentro = False
    if dentro: tablas.append(ln)
tablas = "\n".join(tablas) + "\n"
for nombre in "MARK_B MARK_Y MARK_S MARK_O MARK_BLUR markGrad SCAN SCAN_W scanAt scanW FLY_W FLY_O odometer COLLAGE CR_D CR_LAG CR_PX CR_PY CR_PR CR_SWX CR_SWO crRise FLIP_A pw".split():
    assert re.search(rf"\b{nombre}\b\s*[=(]", tablas), f"la plantilla ya no define {nombre}"
i0, i1 = cabeza.index("/* DATA: build.py replaces this block."), cabeza.index("/* Palettes sampled")
cabeza = cabeza[:i0] + "const DATA = " + json.dumps(DATA, ensure_ascii=False) + ";\n\n" + cabeza[i1:]
cabeza, n = re.subn(r"const T = \{.*?\};\s*const DUR = T\.years\[1\];", "", cabeza, count=1, flags=re.S); assert n == 1
cabeza = cabeza.replace("</style>", ESTILO + "</style>", 1).replace("<title>wrapped-animation · plantilla</title>", "<title>Guadalajara Wrapped 2026 · v4.17</title>", 1)
(AQUI / "film.html").write_text(cabeza + MARCA + "\n" + tablas + (AQUI / "escenas-v417.js").read_text() + "</script>\n</html>\n")

t = 0; filas = []
for i in ORDEN: filas.append((i, t, DUR[i])); t = round(t + DUR[i], 3)
print(f"film.html: {len(ORDEN)} láminas, {t:.1f} s, {round(t * 30)} cuadros")
print("canales:", CANALES, "| más usado:", canal_top_g, canal_top_z)
print("del guion, sin abrir su fuente aquí:", "; ".join(DEL_GUION))
if "--tiempos" in sys.argv:
    for i, a, d in filas: print(f"  {i:5} {a:6.1f} s  {d:4.1f} s  cuadros {round(a * 30)}–{round((a + d) * 30) - 1}")
json.dump({"orden": ORDEN, "inicio": {i: a for i, a, _ in filas}, "dur": DUR}, open(AQUI / "tiempos.json", "w"), indent=1)
