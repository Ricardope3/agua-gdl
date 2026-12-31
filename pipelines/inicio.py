"""Writes web/inicio.json, the film that plays on the landing (/), and its transcript in web/index.html.

Every figure the film shows from the site's own data is computed here from web/ and asserted against the
number the scene states, so a data change that moves a figure stops the build instead of reaching the film.
The MC chapter's budget lines come from documents outside web/ (the SIAPA's year-end budget
statements); they are typed in below with their sources, and the percentages the film states are
computed from them. Quotes are copied as written, each with its source.

--check fails when web/inicio.json or the transcript in web/index.html is out of date, and prints how many
scenes, figures and links it checked.
"""
import csv
import datetime as dt
import html
import json
import math
import pathlib
import re
import sys
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WEB = ROOT / "web"
sys.path.insert(0, str(HERE))
from cisternas import centre, decode_arcs, outline  # noqa: E402

OUT = WEB / "inicio.json"
INDEX = WEB / "index.html"
INI, FIN = "<!-- inicio.py: guion -->", "<!-- /inicio.py: guion -->"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

revisados = []  # (what, value) for every figure asserted
dichos = {}  # what each assert checked, by its label: every big figure on screen names its assert (num(..., de=...))
atados = []  # (block, label) for every big figure
de_fuera = []  # big figures that are an outside source's claim, not the repo's data (num(..., fuera=...))


def igual(que, calculado, dicho):
    if calculado != dicho:
        sys.exit(f"inicio.py: {que}: the data give {calculado!r}, the film says {dicho!r}")
    if que in dichos:
        sys.exit(f"inicio.py: two asserts named «{que}»")
    revisados.append(que)
    dichos[que] = dicho
    return dicho


def miles(n):
    return f"{n:,}"


def dia_txt(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {MESES[d.month - 1]}"


def clave(s):
    s = unicodedata.normalize("NFD", s.upper())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s).strip()


def leer(nombre):
    return json.loads((WEB / nombre).read_text(encoding="utf-8"))


def filas_csv(nombre):
    with open(WEB / nombre, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


e = html.escape


# ---------- blocks ----------
def B(k, h="", **kw):
    b = {"k": k, "h": h}
    b.update({a: v for a, v in kw.items() if v is not None})
    return b


def kick(h, **kw): return B("kick", h, **kw)
def tit(h, c=None, **kw): return B("tit", h, c=c, **kw)
def txt(h, c=None, **kw): return B("txt", h, c=c, **kw)
def nota(h, **kw): return B("nota", h, **kw)
def gancho(h, **kw): return B("gancho", h, **kw)
def anio(h, **kw): return B("anio", h, **kw)


def num(n, pre="", suf="", dec=None, de=None, fuera=None, **kw):
    b = B("num", "", n=n, **kw)
    if fuera:
        de_fuera.append(b)
    else:
        atados.append((b, de))
    if pre: b["pre"] = pre
    if suf: b["suf"] = suf
    if dec: b["dec"] = dec
    return b


def cita(texto, quien, **kw):
    return B("cita", f"«{texto}»<span class=\"quien\">{quien}</span>", **kw)


def fila(izq, der, c=None, sub=None, **kw):
    s = f"<span class=\"sub\">{sub}</span>" if sub else ""
    return B("fila", f"<span>{izq}{s}</span><span class=\"v\">{der}</span>", c=c, **kw)


def paso(f, h, c=None, **kw):
    return B("paso", f"<span class=\"f\">{f}</span><span>{h}</span>", c=c, **kw)


def barra(nombre, n, maximo, **kw):
    return B("barra", nombre, n=n, max=maximo, **kw)


def chips(anios, on):
    return B("chips", "".join(f"<span class=\"on\">{a}</span>" if a == on else f"<span>{a}</span>" for a in anios))


def botones(lista, **kw):
    rel = ' rel="noopener"'
    a = "".join('<a class="b-boton' + (" alt" if alt else "") + f'" href="{href}"' + (rel if href.startswith("http") else "") + f">{t}</a>"
                for t, href, alt in lista)
    return B("grupo", a, c="botones", alt=" · ".join(t for t, _, _ in lista), **kw)


def contador(texto, dias, cuenta, **kw):
    h = f"<span class=\"v\">0</span><span>{texto} <span class=\"d\">{dias[0]}</span></span>"
    return B("contador", h, dias=dias, cuenta=cuenta, **kw)


def palabras(b):
    if b["k"] == "num":
        return 2
    if b["k"] in ("contador", "linea", "chips"):
        return 4
    t = b.get("alt") or re.sub(r"<[^>]+>", " ", b["h"])
    return len(t.split())


def lectura(b):
    return max(0.9, palabras(b) / 3.3)


def escena(id, cap, pal, titulo, bloques, fuentes, fondo=None, tipo="texto", dur=None, mapa=None):
    """Times each block's entrance from the reading time of the blocks before it, unless a block gives its own."""
    t = 0.35
    previo = None
    for b in bloques:
        if "en" not in b:
            if previo is not None:
                p = palabras(previo)
                t += 0.22 if p <= 5 else min(0.3 + p / 4.2, 3.4)
            b["en"] = round(t, 2)
        t = b["en"]
        previo = b
    fin = max(b["en"] + lectura(b) * (0.55 if palabras(b) > 5 else 0.4) for b in bloques) + 1.6
    return {"id": id, "cap": cap, "pal": pal, "tipo": tipo, "titulo": titulo, "fondo": fondo,
            "dur": round(dur or max(5.0, fin), 1), "b": bloques, "fuentes": fuentes, **({"mapa": mapa} if mapa else {})}


# ---------- data ----------
def topo_colonias():
    t = leer("colonias_siapa.topo.json")
    arcs = decode_arcs(t)
    geo = []
    for g in t["objects"]["colonias"]["geometries"]:
        props = g.get("properties") or {}
        mejor, area = None, -1.0
        for poly in outline(arcs, g) if g["type"] in ("Polygon", "MultiPolygon") else []:
            r = poly[0]
            a = abs(sum(x1 * y2 - x2 * y1 for (y1, x1), (y2, x2) in zip(r, r[1:] + r[:1]))) / 2
            if a > area:
                mejor, area = r, a
        c = centre(mejor) if mejor else None
        geo.append({"n": props.get("n", ""), "m": props.get("m", ""), "cp": props.get("cp", ""), "c": c, "area": area})
    return geo


def lonlat(c):
    return [round(c[1], 4), round(c[0], 4)]


def grados(s):
    g, mi, se, h = re.match(r"(\d+)°(\d+)'([\d.]+)\"([NSEW])", s).groups()
    v = int(g) + int(mi) / 60 + float(se) / 3600
    return -v if h in "SW" else v


def main():
    check = "--check" in sys.argv[1:]
    geo = topo_colonias()
    links = []

    # --- the publications (/reportes) ---
    pub = leer("publicaciones.json")
    P = pub["publicaciones"]
    desde = igual("publications start", pub["desde"], "2026-10-12")
    hasta = igual("publications end", max(q["fecha"] for q in P), "2026-11-28")
    n_pub = igual("publications", len(P), 2561)
    n_col = igual("colonias with publications", len({c for q in P for c in q["colonias"]}), 420)
    n_14 = igual("publications of two weeks or more", sum(1 for q in P if (q.get("dias") or 0) >= 14), 787)
    n_c7 = igual("colonias with a week or more", len({c for q in P if (q.get("dias") or 0) >= 7 for c in q["colonias"]}), 252)
    d0 = dt.date.fromisoformat(desde)
    n_dias_pub = (dt.date.fromisoformat(hasta) - d0).days + 1
    dias_pub = [dia_txt((d0 + dt.timedelta(days=i)).isoformat()) for i in range(n_dias_pub)]
    por_dia = [0] * n_dias_pub
    for q in P:
        por_dia[(dt.date.fromisoformat(q["fecha"]) - d0).days] += 1
    cuenta_pub = [sum(por_dia[: i + 1]) for i in range(n_dias_pub)]
    igual("publications counted by day", cuenta_pub[-1], n_pub)
    por_clave = {}
    for i, g in enumerate(geo):
        k = f"{g['n']}|{g['m']}|{g['cp']}"
        if g["c"] and (k not in por_clave or g["area"] > geo[por_clave[k]]["area"]):
            por_clave[k] = i
    primera, cuantas = {}, {}
    for q in P:
        di = (dt.date.fromisoformat(q["fecha"]) - d0).days
        for c in q["colonias"]:
            primera[c] = min(primera.get(c, di), di)
            cuantas[c] = cuantas.get(c, 0) + 1
    pubs = [lonlat(geo[por_clave[c]]["c"]) + [primera[c], cuantas[c]] for c in sorted(primera) if c in por_clave]
    if len(pubs) < 0.9 * n_col:
        sys.exit(f"inicio.py: only {len(pubs)} of {n_col} colonias with publications found on the map")

    # the landing's own posts (the section with id="dicen"): each one is in publicaciones.json with the same day and words
    idx = INDEX.read_text(encoding="utf-8")
    trozo = re.search(r'id="dicen".*?</section>', idx, re.S)
    if not trozo:
        sys.exit('inicio.py: the landing has no section with id="dicen"')
    trozo = trozo[0]
    posts = re.findall(r"<li><q>(.*?)</q><span class=\"who\">(.*?) · (.*?) · <a href=\"(.*?)\"", trozo)
    n_li = len(re.findall(r"<li\b", trozo))
    if not posts or len(posts) != n_li:
        sys.exit(f"inicio.py: read {len(posts)} posts in the {n_li} items of the landing's section «dicen»")
    por_url = {}
    for q in P:
        por_url.setdefault(q["url"], []).append(q)
    dias_x = {}
    for palabras, _, fecha, url in posts:
        d, _, mes = fecha.partition(" de ")
        partes = [html.unescape(x).strip() for x in palabras.split("[…]") if x.strip()]
        # whole words, in the post's order, and enough of them to tell one post from another
        frase = re.compile(r"(?<!\w)" + ".*?".join(map(re.escape, partes)) + r"(?!\w)", re.S)
        q = next((q for q in por_url.get(url, []) if len(" ".join(partes).split()) >= 5
                  and dia_txt(q["fecha"]) == f"{d} {mes[:3]}" and frase.search(q["cita"])), None)
        if not q:
            sys.exit(f"inicio.py: the landing's post {url} ({fecha}) is not in publicaciones.json with that day and those words")
        dias_x[q["fecha"]] = fecha
    rango = f"del {dias_x[min(dias_x)]} al {dias_x[max(dias_x)]}"
    if rango not in trozo:
        sys.exit(f"inicio.py: the landing's posts run {rango}, and its note does not say so")
    revisados.append("the landing's posts")
    citas_x = []
    for url in ("https://x.com/Izkallii/status/2112258094591787242", "https://x.com/AlmilliR/status/2112172566726975632",
                "https://x.com/Gabino_420/status/2119159314862719454"):
        m = [p for p in posts if p[3] == url]
        if len(m) != 1:
            sys.exit(f"inicio.py: the landing's post {url} is gone; pick another from its section «dicen»")
        citas_x.append(m[0])
    revisados.append("three quotes from the landing")
    granja = [q for q in P if q["url"] == "https://www.youtube.com/watch?v=gkaYmZ5Dppw"]
    if len(granja) != 1 or granja[0]["dias"] != 15:
        sys.exit("inicio.py: the Somos El Medio video on Ciudad Granja is not in publicaciones.json as expected")
    granja = granja[0]

    # --- the official reports (/siapabot-reportes) ---
    sb = leer("datos/siapabot-reportes.json")
    c4 = sb["cuatro"]
    igual("reports counted once (low, high)", c4["distintos"], [29332, 29917])
    serie = {m: sum(x or 0 for x in v) for m, v in c4["serie"].items()}
    igual("reports by municipio", serie, {"Zapopan": 13784, "Guadalajara": 10481, "Tlaquepaque": 2779, "Tonalá": 2272})
    igual("reports without municipio", c4["sin_municipio"], 16)
    igual("municipios add up", sum(serie.values()) + c4["sin_municipio"], 29332)
    igual("SIAPA list starts", c4["inicio_siapa"][:10], "2026-10-23")
    igual("Zapopan's busiest day", sb["pico"]["Zapopan"], {"dia": "2026-10-23", "n": 1009})
    igual("Guadalajara's busiest day", sb["pico"]["Guadalajara"], {"dia": "2026-11-11", "n": 785})
    igual("Zapopan list ends", sb["rango"]["Zapopan"][1], "2026-11-04")
    top = {m: [(k["colonia"], k["reportes"]) for k in sorted((k for k in sb["colonias"] if k["m"] == m), key=lambda k: -k["reportes"])[:3]] for m in "GZ"}
    igual("top colonias, Guadalajara", top["G"], [("MONUMENTAL", 390), ("ORO", 347), ("ATLAS", 327)])
    igual("top colonias, Zapopan", top["Z"], [("LOMAS DE LA PRIMAVERA", 533), ("CIUDAD GRANJA", 472), ("SANTA ANA TEPETITLAN", 374)])

    gdl = filas_csv("datos/guadalajara-reportes.csv")
    mon = [r["origen"] for r in gdl if clave(r["colonia"]) == "MONUMENTAL"]
    igual("Monumental by channel", (len(mon), mon.count("API-SIAPA"), mon.count("Teléfono 070"), mon.count("Presencial")), (390, 371, 18, 1))
    zap = filas_csv("datos/zapopan-reportes.csv")
    lom = [r["origen"] for r in zap if clave(r["colonia"]) == "LOMAS DE LA PRIMAVERA"]
    igual("Lomas de la Primavera by channel", (len(lom), lom.count("24/7"), lom.count("SIAPA"), lom.count("Visores Zapopan")), (533, 375, 70, 64))
    en_proceso = igual("Zapopan reports «En proceso»", (sum(r["estatus"] == "En proceso" for r in zap), len(zap)), (8857, 9828))
    igual("nine in ten", round(10 * en_proceso[0] / en_proceso[1]), 9)
    igual("Zapopan list's date", sb["fuentes"]["Zapopan"]["fecha"], "2026-11-06")

    cr = leer("datos/cruces.json")
    dias_cr = cr["dias"]
    igual("reports map days", (dias_cr[0], dias_cr[-1], len(dias_cr)), ("2026-10-15", "2026-11-19", 36))
    en_mapa = sum(k["r"] for k in cr["colonias"])
    igual("reports on the map", en_mapa, 13519)
    igual("reports on the map, by subtraction", sum(cr["total"].values()) - sum(cr["sin_unir"].values()) - cr["carga"]["Z"], 13519)
    igual("Zapopan's bulk load", cr["carga"]["Z"], 585)
    grupos = {}
    for k in cr["colonias"]:
        if not k["r"]:
            continue
        cum, s = [], 0
        for i in range(len(dias_cr)):
            s += k["d"].get(str(i), 0)
            cum.append(s)
        clave_p = tuple(k["p"])
        grupos[clave_p] = [a + b for a, b in zip(grupos[clave_p], cum)] if clave_p in grupos else cum
    reportes = {"c": [[list(p), c] for p, c in sorted(grupos.items())], "dias": len(dias_cr), "max": max(c[-1] for c in grupos.values())}
    cuenta_cr = [sum(c[i] for c in grupos.values()) for i in range(len(dias_cr))]
    igual("reports on the map counted by day", cuenta_cr[-1], 13519)
    por_p = {tuple(k["p"]): k for k in cr["colonias"]}
    igual("Monumental on the map", (por_p[(458,)]["n"], por_p[(458,)]["r"]), ("MONUMENTAL", 390))
    igual("Lomas de la Primavera on the map", por_p[(644,)]["n"], "LOMAS DE LA PRIMAVERA")
    igual("Ciudad Granja on the map", por_p[(926,)]["n"], "CIUDAD GRANJA")

    # --- Zapopan's pipas and cisternas (/zapopan) ---
    pipas = filas_csv("datos/zapopan-pipas-por-dia.csv")
    igual("pipas, busiest day", max(int(r["pipas"]) for r in pipas), 34)
    cis = leer("cisternas.json")
    zap_cis = [[round(p["lon"], 4), round(p["lat"], 4)] for p in cis["puntos"] if p["fuente"] == "zap"]
    igual("Zapopan's cisternas", len(zap_cis), 49)

    # --- ammonia (/tlajomulco) ---
    am = filas_csv("datos/siapa-dg-135-2026-amoniacal.csv")
    k1, k2 = "lectura_agua_gdl_grafico_1_pag_5_mg_l", "lectura_agua_gdl_figura_1_pag_2_mg_l"
    igual("ammonia months", (len(am), am[0]["mes"], am[-1]["mes"]), (74, "2020-01", "2026-02"))
    igual("ammonia to 2022, highest", max(max(float(r[k1]), float(r[k2])) for r in am if r["mes"] < "2023-01"), 0.27)
    desde23 = [r for r in am if r["mes"] >= "2023-07"]
    igual("ammonia over the limit since July 2023, with our margin", (sum(min(float(r[k1]), float(r[k2])) - 0.05 > 0.5 for r in desde23), len(desde23)), (22, 32))
    pico = max(am, key=lambda r: float(r[k1]))
    igual("ammonia peak", (pico["mes"], pico[k1]), ("2026-01", "3.62"))
    igual("more than seven times the limit", int(float(pico[k1]) / 0.5), 7)

    tl = (WEB / "tlajomulco.html").read_text(encoding="utf-8")
    puntos_tl = re.findall(r'\["(\d+)", "([^"]+)", `([^`]+)`, `([^`]+)`\]', tl)
    igual("Tlajomulco's photographed points", [p[0] for p in puntos_tl], ["1", "2", "6", "7", "8", "9", "10"])
    for frase in ("cinco actualmente no existen desde hace muchos años", "con la desagregación y especificación pretendida",
                  "Esta condición rebasa la capacidad operativa de la planta potabilizadora, ya que no fue diseñada para tratar agua con estas características de calidad.",
                  "Desde julio de 2023 rebasó el límite en al menos 22 de 32 meses"):
        if frase not in tl:
            sys.exit(f"inicio.py: /tlajomulco no longer says «{frase}»")
        revisados.append("quote on /tlajomulco")

    # --- the MC chapter: public works (concepts 6100 + 6200), spent, millions of 2023 pesos ---
    # From the SIAPA's year-end «Estado analítico del ejercicio del presupuesto de egresos» by object of
    # spending, 2018 to 2025 (https://www.siapa.gob.mx/sites/default/files/, files below), deflated to 2023 pesos
    # in the spending study (research/historias-mc-2026-12-04/sources-for-every-claim.md, row C2).
    S = "https://www.siapa.gob.mx/sites/default/files/"
    OBRA = {2018: (457.7, "12_eaepe_-_clasificacion_por_objeto_del_gasto_capitulo_y_concepto_dic18_-_copia.pdf"),
            2019: (308.4, "14_estado_analitico_del_ejercicio_del_presupuesto_de_egresos_por_clasificacion_por_objeto_del_gasto.pdf"),
            2020: (482.7, "1_eaeg_x_objeto_del_gasto_dic20_0.xlsx"),
            2021: (530.8, "2.4_eaepe_por_clasificacion_por_objeto_del_gasto.pdf"),
            2022: (340.9, "2.4_estado_analitico_del_ejercicio_del_presupuesto_de_egresos_por_clasificacion_por_objeto_del_gasto_0.pdf"),
            2023: (459.8, "13._eape_clasificacion_por_objeto_del_gasto_capitulo_y_concepto.pdf"),
            2024: (283.5, "13._eape_clasificacion_por_objeto_del_gasto_capitulo_y_concepto_0.pdf"),
            2025: (87.6, "13._estado_analitico_del_presupuesto_de_egresos_por_clasificacion_por_objeto_del_gasto.pdf")}
    cambio = lambda a: round(100 * (OBRA[a][0] - OBRA[2018][0]) / OBRA[2018][0], 1)
    igual("public works 2019 against 2018", cambio(2019), -32.6)
    igual("public works 2025 against 2018", round(cambio(2025)), -81)
    # concept 2500, «Productos Químicos, Farmacéuticos y de Laboratorio», whose partidas name chlorine (ledger row C3):
    # devengado in the same statements, millions of 2023 pesos
    QUIM = {2018: 188.3, 2025: 441.3}
    igual("chemicals 2025 against 2018", round(100 * (QUIM[2025] - QUIM[2018]) / QUIM[2018], 1), 134.4)
    igual("chemicals more than doubled", QUIM[2025] > 2 * QUIM[2018], True)
    # the price series the study deflates by: OECD's CPI for Mexico to 2023, World Bank inflation for 2024-25
    PRECIOS = [["inflación (FRED)", "https://fred.stlouisfed.org/series/MEXCPIALLMINMEI"],
               ["2024–25 (FRED)", "https://fred.stlouisfed.org/series/FPCPITOTLZGMEX"]]
    igual("years above 2018", [a for a in OBRA if OBRA[a][0] > OBRA[2018][0]], [2020, 2021, 2023])
    igual("85 days", (dt.date(2026, 10, 6) - dt.date(2026, 7, 13)).days, 85)
    igual("the year with the least public works", min(OBRA, key=lambda a: OBRA[a][0]), 2025)
    # the 2025 tariff rise (ledger row C17, sources W18, W22 and W64): the roll call of session 30, 26 Jun 2025, counted
    # by party on INFOLEJ's own page on 8 Dec 2026 (for: MC 11, PAN 5, Hagamos 3, PVEM 2; against: 16); the quote as
    # Publimetro prints it (the committee's vote, 7-4), Telediario on the floor vote, read the same day; in force on
    # 4 Jul 2025, the day after the gazette (transitory PRIMERO, p. 76, page image)
    PUBLIMETRO = "https://www.publimetro.com.mx/jalisco/2025/06/26/congreso-de-jalisco-autoriza-alza-del-965-a-la-tarifa-del-agua/"
    INFOLEJ = "https://infolej.congresojal.gob.mx/RegistroVotacion.php?id_cambios=156626"
    TELEDIARIO = "https://www.telediario.mx/comunidad/incremento-siapa-aprobado-congreso-jalisco-subira"
    GACETA = "https://apiperiodico.jalisco.gob.mx/api/newspaper/getAsset?q=newspaper/23758/1751583675-2025-07-03-V.pdf"
    igual("the 2025 tariff vote", (11 + 5 + 3 + 2, 8 + 3 + 2 + 2 + 1), (21, 16))

    # ---------- the map's own layers ----------
    puntos = {}
    for n, nombre, la, lo in puntos_tl:
        puntos["t" + n] = {"lon": round(grados(lo), 5), "lat": round(grados(la), 5), "t": f"{n} · {nombre}", "lado": "izq" if n in ("1", "2") else "der", "tam": 0.72}
    colonias = {}
    for id_, p, t in (("monumental", 458, "Monumental"), ("lomas", 644, "Lomas de la Primavera"), ("granja", 926, "Ciudad Granja")):
        lon, lat = lonlat(geo[p]["c"])
        colonias[id_] = {"p": [p], "lon": lon, "lat": lat, "t": t}
    mapa_datos = {"reportes": reportes, "pubs": pubs, "cisternas": zap_cis, "puntos": puntos, "colonias": colonias,
                  "dias_txt": [dia_txt(d) for d in dias_cr]}
    # fsum, not sum: Python 3.12's sum() of floats rounds differently, and CI runs a newer Python than 3.9
    cz = [round(math.fsum(p[i] for p in zap_cis) / len(zap_cis), 5) for i in (0, 1)]

    # ---------- the film ----------
    INF = "https://www.informador.mx/jalisco/siapa-la-mala-calidad-del-agua-en-guadalajara-se-agravo-durante-este-ano-20260621-0024.html"
    TELE = "https://www.telediario.mx/comunidad/alerta-sanitaria-por-siapa-udg-acusa-gobernanza-toxica-en-jalisco"
    UNO = "https://www.unotv.com/estados/jalisco/gobierno-de-jalisco-reconoce-crisis-y-anuncia-medidas-para-combatir-mala-calidad-del-agua/"
    ROT = "https://rotaciondeserviciosiapa.jalisco.gob.mx/"
    CRO = "https://www.cronica.com.mx/jalisco/2026/07/13/mejor-calidad-del-agua-a-finales-de-agosto-y-principios-de-septiembre-pablo-lemus/"
    ANIMAL = "https://grupoanimal.mx/explicaciones/crisis-agua-sucia-guadalajara-cronologia"
    CRO12 = "https://www.cronica.com.mx/jalisco/guadalajara/2026/10/12/siapa-aplicara-dias-de-tandeo-en-627-colonias-a-partir-del-15-de-octubre/"
    RAZON = "https://www.razon.com.mx/mexico/amlo-alfaro-inauguran-acueducto-salto-calderon-abastecer-agua-guadalajara-566374"
    INF6 = "https://www.informador.mx/jalisco/siapa-en-guadalajara-jalisco-lemus-anuncia-cortes-de-agua-por-seis-meses-20261006-0158.html"
    BOL_TL = "https://tlajomulco.gob.mx/comunicacion-institucional/tlajomulco-descarta-descargas-irregulares-en-canal-de-las-pintas"
    BOL_ZAP = "https://www.zapopan.gob.mx/v3/noticias/zapopan-pone-en-marcha-operativo-de-suministro-de-agua-con-45-pipas-y-100-cisternas"
    ciudad = [0, -103.37, 20.665, 30]
    E = []

    # 2026
    E.append(escena("portada", "inicio", "lavender", "Guadalajara 2026", [
        kick("Agua GDL · el año en el agua"),
        tit("Guadalajara 2026", c="xl"),
        gancho("El año en que el agua llegó sucia, y luego dejó de llegar"),
        nota("Desliza o usa la rueda para pasar de escena. Toca para pausar; en pausa, los mapas se arrastran y se acercan. Cada dato trae su fuente abajo.", en=2.4),
    ], [], fondo=0, dur=7.5))

    # El agua sucia
    E.append(escena("reportes-calidad", "calidad", "lime", "1,502 reportes por la calidad del agua", [
        kick("De enero a marzo de 2026"),
        num(1502, en=0.8, fuera="El Informador"),
        txt("reportes por agua turbia, con olor, de color raro o con sedimentos"),
        txt("En los mismos meses de 2025 fueron <b>1,013</b>."),
        nota("Datos del SIAPA, según El Informador."),
    ], [["El Informador, 21 jun 2026", INF]], fondo=2))
    E.append(escena("turbiedad", "calidad", "lime", "13 veces la turbiedad que permite la norma", [
        kick("En marzo, investigadores de la UdeG encontraron agua con hasta", sigue=1),
        num(13, suf="<small> veces</small>", en=0.8, fuera="Telediario"),
        txt("la turbiedad que permite la norma"),
        nota("Hasta 40 unidades; la NOM-127 permite 3. Según Telediario."),
    ], [["Telediario, 19 mar 2026", TELE]], fondo=5))
    meses = [(r["mes"], float(r[k1])) for r in am]
    X = lambda i: round(104 * i / (len(meses) - 1), 2)
    Y = lambda v: round(36 - 36 * v / 4, 2)
    linea = " ".join(f"{'M' if i == 0 else 'L'}{X(i)},{Y(v)}" for i, (_, v) in enumerate(meses))
    ejes = "".join(f"<text x=\"{X(i)}\" y=\"41.5\" text-anchor=\"middle\">{m[:4]}</text>" for i, (m, _) in enumerate(meses) if m.endswith("-01"))
    ip = [m for m, _ in meses].index("2026-01")
    svg = (f"<svg viewBox=\"-2 -6 110 50\" role=\"img\" aria-label=\"Amoniaco en el agua que llegaba a la Planta 1, de enero de 2020 a febrero de 2026: "
           f"bajo 0.5 hasta mediados de 2023 y hasta 3.62 mg/L en enero de 2026\"><defs><clipPath id=\"corte-am\"><rect class=\"corte\" x=\"-2\" y=\"-6\" width=\"0\" height=\"50\"/></clipPath></defs>"
           f"<path class=\"eje\" d=\"M0,36H104\"/><path class=\"lim\" d=\"M0,{Y(0.5)}H104\"/><text x=\"0\" y=\"{Y(0.5) - 1.2}\">límite: 0.5 mg/L</text>"
           f"<g clip-path=\"url(#corte-am)\"><path class=\"area\" d=\"{linea} L104,36 L0,36Z\"/><path class=\"serie\" d=\"{linea}\"/></g>{ejes}"
           f"<text class=\"pk\" x=\"{X(ip) - 1.5}\" y=\"{Y(3.62) - 1.6}\" text-anchor=\"end\">3.62 · enero de 2026</text></svg>")
    E.append(escena("amoniaco", "calidad", "lime", "El amoniaco en el agua de la Planta 1", [
        kick("El amoniaco en el agua que llegaba a la Planta 1, mes por mes"),
        B("linea", svg, d=3.2, alt="Gráfica de 74 meses, de enero de 2020 a febrero de 2026."),
        txt("En enero de 2026: <b>3.62 mg/L</b>, más de siete veces el límite de la norma que cita el SIAPA.", en=4.0),
        nota("Es agua cruda, antes de potabilizarse: no dice cómo salió de la planta. Es nuestra lectura de la gráfica del oficio DG-135/2026 del SIAPA, con un margen de ±0.05."),
    ], [["/tlajomulco", "/tlajomulco"], ["los 74 meses (CSV)", "/datos/siapa-dg-135-2026-amoniacal.csv"], ["oficio DG-135/2026 (PDF)", "/datos/siapa-dg-135-2026.pdf"]], fondo=8))
    E.append(escena("amoniaco-meses", "calidad", "lime", "El amoniaco, de 2020 a 2026", [
        fila("De 2020 a 2022", "nunca más de 0.27", sub="promedio mensual del agua que llegaba a la Planta 1"),
        fila("Desde julio de 2023", "arriba del límite", sub="en al menos 22 de 32 meses, aun con nuestro margen de lectura", c="abierta"),
        fila("Enero de 2026", "3.62", c="ultima"),
        cita("Esta condición rebasa la capacidad operativa de la planta potabilizadora, ya que no fue diseñada para tratar agua con estas características de calidad.",
             "El SIAPA a Tlajomulco, oficio DG-135/2026, 6 de marzo de 2026"),
        nota("En Las Pintas, el canal y la presa que además del acueducto llevaban agua de Chapala a esa planta, era otra cosa: en las tablas del SIAPA de 2020 a 2022 contamos 117 de 160 muestras con más de 0.5; por promedio mensual, al menos 28 de 36 meses. No hemos encontrado un documento que explique la diferencia."),
    ], [["/tlajomulco", "/tlajomulco"], ["oficio DG-135/2026 (PDF)", "/datos/siapa-dg-135-2026.pdf"],
        ["SIAPA, tablas de 2020", "https://www.siapa.gob.mx/transparencia/fuentes-de-abastecimiento-2020"], ["2021", "https://www.siapa.gob.mx/transparencia/fuentes-de-abastecimiento-2021"], ["2022", "https://www.siapa.gob.mx/transparencia/fuentes-de-abastecimiento-2022"]], fondo=10))
    tp = puntos["t9"]
    # three annex photographs open out of their points, one at a time (Ricardo, 8 Dec 2026: «just one picture so it's not a side by side»),
    # as /tlajomulco's figures give them
    fig = {n: (src, int(w), int(h), alt, nombre, pag) for n, src, w, h, alt, nombre, pag in re.findall(
        r'<figure id="foto-(\w+)">\s*<a [^>]*>.*?<img src="([^"]+)" width="(\d+)" height="(\d+)" alt="([^"]+)"[^>]*>\s*'
        r'<!-- /foto:[^>]*>\s*</a>\s*<figcaption>Descarga ([^<]+)<span class="sub">[^<]*<a href="[^"#]*#page=(\d+)', tl, re.S)}
    POPS = [("9", 6.0), ("8", 8.8), ("6", 11.6)]
    igual("the descargas pop-ups' PDF pages", [fig[n][5] for n, _ in POPS], ["13", "12", "10"])
    igual("each pop-up's figure is its point's", [fig[n][4] for n, _ in POPS], [puntos["t" + n]["t"].split(" · ")[1] for n, _ in POPS])
    igual("each pop-up holds one photograph", [bool(re.search(r"fotograf[ií]as", fig[n][3], re.I)) for n, _ in POPS], [False] * 3)
    DG135 = "/datos/siapa-dg-135-2026.pdf"
    fotos_tl = [{"t": [t0, round(t0 + 2.6, 2)], "p": "t" + n, "src": fig[n][0], "w": fig[n][1], "h": fig[n][2], "alt": fig[n][3],
                 "pie": puntos["t" + n]["t"], "sub": f"Foto del SIAPA, oficio DG-135/2026, p.\N{NO-BREAK SPACE}{fig[n][5]}\N{NO-BREAK SPACE}del\N{NO-BREAK SPACE}PDF"} for n, t0 in POPS]
    E.append(escena("descargas", "calidad", "lime", "Los puntos de descarga en Tlajomulco", [
        kick("Tlajomulco, marzo de 2026"),
        txt("El SIAPA marcó en un plano <b>diez puntos de descarga</b>; su anexo trae fotos y coordenadas de siete."),
        cita("de los diez puntos señalados por el SIAPA, cinco actualmente no existen desde hace muchos años", "El director de Infraestructura Hidráulica de Tlajomulco, en el boletín del municipio, 10 de marzo", en=4.6),
        nota("El boletín no dice cuáles. En diciembre, Tlajomulco nos respondió que en marzo encontró cinco puntos secos, cuatro fuera del municipio y uno, El Guayabo, con aguas residuales, que relacionó con mantenimiento."),
    ], [["/tlajomulco", "/tlajomulco"], ["boletín de Tlajomulco, 10 mar 2026", BOL_TL], ["SIAPA, oficio DG-135/2026 (PDF)", DG135]], tipo="mapa", dur=15,
        mapa={"cam": [ciudad, [1.2, -103.37, 20.665, 30], [4.2, tp["lon"] + 0.012, tp["lat"] - 0.025, 13], [15, tp["lon"] + 0.01, tp["lat"] - 0.03, 12]],
              "capas": {"relieve": [0, None], "rios": [0.8, None], "puntos": [[3.4 + 0.35 * i, None, k] for i, k in enumerate(puntos)]},
              "fotos": fotos_tl}))

    # Los cortes
    E.append(escena("octubre", "cortes", "coral", "De los bloqueos a los cortes", [
        kick("Octubre de 2026"),
        paso("5 oct", "Vecinos de El Sauz y Lomas del 4 bloquean avenidas y paran la Línea 1 del Tren Ligero."),
        paso("6 oct", "El gobernador Pablo Lemus anuncia cortes de agua por zonas durante seis meses."),
        paso("11 oct", "Miles de personas marchan de La Minerva a Casa Jalisco por agua limpia. Las dispersan con gas lacrimógeno y chorros de agua. El Gobierno de Jalisco reportó 39 detenidos; el IMDEC contó 51."),
        paso("15 oct", "Empiezan los cortes."),
    ], [["Grupo Animal", ANIMAL], ["El Informador, 6 oct", INF6],
        ["UnoTV, 11 oct", "https://www.unotv.com/estados/jalisco/confirman-39-detenidos-en-marcha-por-el-agua-mientras-universidades-critican-uso-de-la-fuerza/"],
        ["La Verdad Juárez, 12 oct", "https://laverdadjuarez.com/2026/10/12/queremos-agua-no-represion-marcha-por-agua-limpia-en-guadalajara-termina-con-51-detenciones-arbitrarias/"],
        ["La Crónica, 12 oct", CRO12], ["/noticias", "/noticias#marcha"]], fondo=1))
    E.append(escena("lemus", "cortes", "coral", "«Una decisión difícil, pero responsable»", [
        cita("Es una decisión difícil, pero responsable. Significa que durante los próximos meses tendremos menos agua para distribuir, pero será agua de mejor calidad",
             "Pablo Lemus, gobernador de Jalisco, 6 de octubre, según UnoTV"),
    ], [["UnoTV, 6 oct 2026", UNO]], fondo=4))
    E.append(escena("627-colonias", "cortes", "coral", "627 colonias en la rotación", [
        num(627, en=0.6, fuera="La Crónica and the rotation portal"),
        txt("colonias entraron a la rotación de cortes"),
        nota("Según el portal de la rotación del gobierno, son el 40 % de los hogares."),
    ], [["La Crónica, 12 oct 2026", CRO12], ["portal de la rotación", ROT]], fondo=6))
    E.append(escena("promesa", "cortes", "coral", "Lo que prometió el Gobierno de Jalisco", [
        kick("Lo que prometió el Gobierno de Jalisco"),
        cita("Cada zona tendrá de 3 a 4 racionamientos por semana por máximo un día", "Página de la rotación, revisada el 31 de diciembre. En octubre decía «de 2 a 3»."),
        cita("No serán cortes totales. Los racionamientos consistirán en una disminución de la presión", "La misma página"),
        nota("Desde el 15 de diciembre, su calendario marca uno o dos días de corte por zona, y ninguno en la 7. Eso no confirma que haya agua."),
    ], [["página de la rotación", ROT], ["copia de octubre", "https://web.archive.org/web/20261017060936/https://rotaciondeserviciosiapa.jalisco.gob.mx/"]], fondo=2))
    E.append(escena("94-colonias", "cortes", "coral", "94 colonias sin agua o con caudal mínimo", [
        kick("Cuatro días después, el 19 de octubre"),
        num(94, en=0.8, fuera="Siker"),
        txt("colonias sin agua o con un caudal mínimo, reconoció la Comisión Estatal del Agua"),
        nota("Según Siker. Es el 15 % de las 627."),
    ], [["Siker, 19 oct 2026", "https://siker.com.mx/zmg/94-colonias-se-quedan-sin-agua-o-reciben-caudal-minimo-tras-inicio-de-rotacion-en-la-zmg/"]], fondo=9))
    cg = colonias["granja"]
    E.append(escena("ciudad-granja", "cortes", "coral", "Ciudad Granja", [
        kick("Ciudad Granja, Zapopan"),
        cita(e(granja["cita"]), f"{e(granja['quien'])}, 22 de octubre"),
        nota("Sin agua desde el 8 de octubre, antes de la rotación, según Mural."),
    ], [[f"{granja['quien']} (YouTube)", granja["url"]], ["Mural, 22 oct 2026", "https://www.mural.com.mx/bloquean-de-nuevo-vallarta-por-agua/ar3300275"], ["/reportes", "/reportes?q=Ciudad%20Granja"]], tipo="mapa", dur=10,
        mapa={"cam": [[0, -103.37, 20.665, 26], [3.5, cg["lon"] + 0.012, cg["lat"], 5.5], [10, cg["lon"] + 0.012, cg["lat"], 5]],
              "capas": {"resalta": [[2.6, None, "granja"]]}}))

    # Lo que publican
    E.append(escena("publicaciones", "vecinos", "lavender", "Lo que se publica, día por día", [
        kick("Lo que publican vecinos y medios, día por día"),
        contador("publicaciones al", dias_pub, cuenta_pub),
        txt(f"<b>{miles(n_pub)}</b> publicaciones de <b>{n_col}</b> colonias, del 12 de octubre al 28 de noviembre", en=10.4),
        nota("Es lo que encontramos donde buscamos, no una muestra de la ciudad. Cada punto es una colonia; crece con sus publicaciones."),
    ], [["/reportes", "/reportes"]], tipo="mapa", dur=14,
        mapa={"cam": [[0, -103.37, 20.665, 32], [11, -103.37, 20.665, 28]], "dias": [0.8, 10.2, n_dias_pub],
              "capas": {"pubs": [0.4, None]}}))
    E.append(escena("dos-semanas", "vecinos", "lavender", "Dos semanas o más sin agua", [
        num(n_14, de="publications of two weeks or more", en=0.6),
        txt("publicaciones hablan de dos semanas o más sin agua"),
        txt(f"Y <b>{n_c7}</b> colonias tienen al menos una que habla de una semana o más.", en=2.6),
        nota("Los días son los que escribió cada persona o medio. Si escribió semanas o meses, los pasamos a días: una semana, 7; un mes, 30."),
    ], [["/reportes", "/reportes"]], fondo=3))
    E.append(escena("vecinos", "vecinos", "lavender", "En sus palabras", [
        *[cita(q, f"{w} · {f} · <a href=\"{u}\" rel=\"noopener\">en X</a>") for q, w, f, u in citas_x],
        botones([("Ver las fotos", "/fotos", True)]),
    ], [[f"publicación en X, {f}", u] for _, _, f, u in citas_x], fondo=7))

    # Los reportes oficiales
    mx = max(serie.values())
    E.append(escena("reportes-oficiales", "quejas", "coral", "Más de 29 mil reportes oficiales", [
        kick("Lo que entregaron por transparencia"),
        num(c4["distintos"][0], de="reports counted once (low, high)", en=0.8),
        txt("reportes de falta de agua como mínimo, en las listas del SIAPA, Zapopan y Guadalajara"),
        *[barra(m, n, mx) for m, n in serie.items()],
        nota("Contados una vez, son entre 29,332 y 29,917; 16 no dicen municipio. Del 15 de octubre al 19 de noviembre. La lista de Zapopan termina el 4 de noviembre; Tlaquepaque y Tonalá solo están en la del SIAPA, que empieza el 23 de octubre."),
    ], [["/siapabot-reportes", "/siapabot-reportes"]], fondo=11))
    E.append(escena("mapa-reportes", "quejas", "coral", "Los reportes, día por día, en el mapa", [
        kick("Los reportes de Guadalajara y Zapopan, día por día"),
        contador("reportes al", [dia_txt(d) for d in dias_cr], cuenta_cr),
        txt(f"<b>{miles(en_mapa)}</b> reportes que pudimos ubicar en una colonia del mapa del SIAPA", en=10.6),
        nota("La lista de Zapopan termina el 4 de noviembre; los 585 reportes que cargó de golpe el 1 de noviembre no están."),
    ], [["/siapabot-reportes", "/siapabot-reportes"]], tipo="mapa", dur=14.5,
        mapa={"cam": [[0, -103.38, 20.68, 28], [12, -103.38, 20.68, 24]], "dias": [0.8, 10.2, len(dias_cr)],
              "capas": {"reportes": [0.3, None]}}))
    cm = colonias["monumental"]
    E.append(escena("monumental", "quejas", "coral", "Monumental, Guadalajara", [
        kick("La colonia con más reportes en la lista de Guadalajara"),
        tit("Monumental"),
        num(top["G"][0][1], de="top colonias, Guadalajara", en=1.2),
        fila("Por el canal que la lista llama «API-SIAPA»", "371"),
        fila("Teléfono 070", "18"),
        fila("Presencial", "1", c="ultima"),
    ], [["/siapabot-reportes", "/siapabot-reportes"], ["lista de Guadalajara (CSV)", "/datos/guadalajara-reportes.csv"]], tipo="mapa", dur=11,
        mapa={"cam": [[0, -103.38, 20.68, 24], [3, cm["lon"] + 0.01, cm["lat"], 4.5], [11, cm["lon"] + 0.01, cm["lat"], 4]],
              "capas": {"reportes": [0, None], "resalta": [[2.2, None, "monumental"]]}, "dias": [0, 0.01, len(dias_cr)]}))
    cl = colonias["lomas"]
    E.append(escena("lomas", "quejas", "coral", "Lomas de la Primavera, Zapopan", [
        kick("La colonia con más reportes en la lista de Zapopan"),
        tit("Lomas de la Primavera"),
        num(top["Z"][0][1], de="top colonias, Zapopan", en=1.2),
        fila("Zapopan 24/7", "375"),
        fila("SIAPA", "70"),
        fila("Visores Zapopan", "64"),
        fila("Otros canales", "24", c="ultima"),
    ], [["/siapabot-reportes", "/siapabot-reportes"], ["lista de Zapopan (CSV)", "/datos/zapopan-reportes.csv"]], tipo="mapa", dur=11,
        mapa={"cam": [[0, cm["lon"] + 0.01, cm["lat"], 4], [3.2, cl["lon"] + 0.012, cl["lat"], 6], [11, cl["lon"] + 0.012, cl["lat"], 5.5]],
              "capas": {"reportes": [0, None], "resalta": [[2.4, None, "lomas"]]}, "dias": [0, 0.01, len(dias_cr)]}))
    nombres = {"MONUMENTAL": "Monumental", "ORO": "Oro", "ATLAS": "Atlas", "LOMAS DE LA PRIMAVERA": "Lomas de la Primavera",
               "CIUDAD GRANJA": "Ciudad Granja", "SANTA ANA TEPETITLAN": "Santa Ana Tepetitlán"}
    E.append(escena("mas-reportes", "quejas", "coral", "Las colonias con más reportes", [
        tit("Las colonias con más reportes"),
        kick("En la lista de Guadalajara"),
        *[fila(nombres[n], miles(v), c="ultima" if i == 2 else None) for i, (n, v) in enumerate(top["G"])],
        kick("En la lista de Zapopan"),
        *[fila(nombres[n], miles(v), c="ultima" if i == 2 else None) for i, (n, v) in enumerate(top["Z"])],
        nota("Cada lista cuenta lo suyo: la de Zapopan llega al 4 de noviembre y la de Guadalajara al 19."),
    ], [["/siapabot-reportes", "/siapabot-reportes"]], fondo=13))
    E.append(escena("picos", "quejas", "coral", "El día con más reportes", [
        kick("El día con más reportes"),
        num(sb["pico"]["Zapopan"]["n"], de="Zapopan's busiest day", en=0.7),
        txt("en la lista de Zapopan, el 23 de octubre"),
        num(sb["pico"]["Guadalajara"]["n"], de="Guadalajara's busiest day", en=2.6),
        txt("en la de Guadalajara, el 11 de noviembre"),
        nota("Es la fecha que trae cada lista."),
    ], [["/siapabot-reportes", "/siapabot-reportes"]], fondo=1))
    E.append(escena("en-proceso", "quejas", "coral", "9 de cada 10, «En proceso»", [
        kick("En la lista de Zapopan del 6 de noviembre"),
        num(en_proceso[0], de="Zapopan reports «En proceso»", en=0.8),
        txt("de sus 9,828 reportes aparecen «En proceso»: <b>9 de cada 10</b>"),
    ], [["/zapopan", "/zapopan"], ["respuesta de Zapopan (PDF)", "/datos/zapopan-respuesta-140292426004981.pdf"]], fondo=4))

    # Lo que pedimos
    E.append(escena("cisternas-zapopan", "transparencia", "lime", "Las cisternas de Zapopan", [
        kick("Zapopan, 19 de octubre"),
        fila("Anunció", "45 pipas y 100 cisternas", sub="«contará con», dijo su boletín"),
        fila("La gráfica de pipas de su Protección Civil, el día con más", "34 pipas"),
        fila("Cisternas en la lista que nos entregó", "49", c="ultima"),
        nota("34 es nuestra lectura de su gráfica. Su respuesta llama a las 45 pipas y 100 cisternas una meta por «materializar». Que una cisterna no esté en la lista no prueba que no exista."),
    ], [["boletín de Zapopan, 19 oct 2026", BOL_ZAP], ["/zapopan", "/zapopan"], ["respuesta de Zapopan (PDF)", "/datos/zapopan-respuesta-140292426004978.pdf"], ["gráfica de Protección Civil (PDF)", "/datos/pcyb-respuesta-ut-091-2026.pdf#page=4"]], tipo="mapa", dur=13,
        mapa={"cam": [[0, -103.37, 20.665, 28], [3, cz[0] + 0.03, cz[1], 20], [13, cz[0] + 0.03, cz[1], 18]],
              "capas": {"cisternas": [2.4, None]}}))
    E.append(escena("analisis", "transparencia", "lime", "Los análisis de la Planta 1", [
        kick("Lo que pedimos por transparencia"),
        txt("Le pedimos al SIAPA los reportes de laboratorio del agua cruda y la tratada de la Planta 1, de julio a octubre de 2026."),
        cita("no se cuenta con documentales o archivos que contengan la información con la desagregación y especificación pretendida", "Su Dirección de Abastecimiento y Operación, 13 de noviembre (solicitud 140279226001178)"),
        nota("Nos remitió a una página con análisis «realizados en las fuentes de abastecimiento»."),
    ], [["/tlajomulco", "/tlajomulco"]], fondo=14))
    E.append(escena("dg-135", "transparencia", "lime", "El oficio que el SIAPA reservó", [
        kick("El oficio del amoniaco"),
        paso("24 nov", "Tlajomulco nos entrega los anexos de su respuesta; entre ellos, el oficio DG-135/2026 del SIAPA, con su gráfica."),
        paso("26 nov", "El SIAPA reserva su propio oficio: dice que está vinculado con una carpeta de investigación de la Fiscalía General de la República."),
        paso("26 nov", "Presentamos un recurso de revisión.", c="nuestra"),
    ], [["/tlajomulco", "/tlajomulco#reserva"]], fondo=10))

    # ¿Décadas?
    E.append(escena("decadas", "mc", "coral", "«Este tema de décadas»", [
        cita("Desde el @GobiernoJalisco invertimos en infraestructura para darle solución a este tema de décadas, sin generar deuda pública ni aumentar las tarifas.",
             "Pablo Lemus, en X, 1 de noviembre"),
        txt("Veamos qué hizo Movimiento Ciudadano cuando llegó al poder.", c="grande", en=4.2),
    ], [["Pablo Lemus en X", "https://x.com/PabloLemusN/status/2116993529775841758"]], fondo=11))
    # the 2024 scene (recaudado minus devengado, ASEJ p. 67, asked as missing money) was dropped on 15 Dec 2026: payables fell 268.2 M that
    # year, which absorbs most of the gap (research/analisis-integral-2026-12-14/informe.md, l. 239)
    anios = ["2019", "2022", "2025"]
    E.append(escena("mc-2019", "mc", "lavender", "2019", [
        kick("El primer año de MC en el poder"),
        anio("2019"),
        txt("El SIAPA gastó en obra pública", sigue=1),
        num(32.6, suf="<small> % menos</small>", dec=1, de="public works 2019 against 2018", en=1.6),
        txt("que en 2018"),
        nota("Obra pública: conceptos 6100 y 6200, gasto devengado en pesos de 2023: el cálculo con la inflación es nuestro."),
        chips(anios, "2019"),
    ], [["SIAPA, presupuesto ejercido 2018 (PDF)", S + OBRA[2018][1]], ["2019 (PDF)", S + OBRA[2019][1]], *PRECIOS], tipo="anio", fondo=12))
    E.append(escena("mc-2022", "mc", "lime", "2022", [
        anio("2022"),
        txt("En su Recomendación 10/2022, la Comisión Estatal de Derechos Humanos concluyó que se violaron los derechos al agua y a la salud."),
        txt("¿Qué hizo MC con esta información?", c="grande", en=3.6),
        nota("En marzo de 2026, según Milenio, la CEDHJ ubicó en 18 % el avance de toda la recomendación, dirigida a seis dependencias. De los puntos que aceptó el SIAPA, en octubre marcaba cuatro «Cumplido» y dos en vías de cumplimiento (folio 140293226000184)."),
        chips(anios, "2022"),
    ], [["Recomendación 10/2022 (PDF)", "https://zapotlanejo.gob.mx/transparencia/archivos/Reco%2010-2022%20VP.pdf"], ["Milenio", "https://www.milenio.com/comunidad/cedhj-suma-26-quejas-servicio-agua-amg"], ["respuesta de la CEDHJ", "https://servicios.plataformadetransparencia.org.mx/inai3/rest/organoGarante/administracionControlDescarga/descargarAdjuntosPorSolicitud/0BD5450FF9F7C497FCBE1B85D4F9A692"]], tipo="anio", fondo=14))
    # Ricardo, 8 Dec 2026: «at the same time you're getting charged more, they are spending less». The two facts side
    # by side, as the ledger keeps them: no source says the rise was to pay for those works, and nothing here says
    # the water got worse because of the spending
    E.append(escena("tarifa-2025", "mc", "lime", "2025: la tarifa", [
        anio("2025"),
        txt("El 26 de junio, el Congreso de Jalisco aprobó subir la tarifa del agua del SIAPA. Entró en vigor el 4 de julio."),
        txt("Movimiento Ciudadano puso 11 de los 21 votos a favor."),
        cita("subsanar años de abandono en infraestructura hídrica y asegurar la viabilidad financiera del Siapa", "La justificación en comisión, según Publimetro"),
        nota("También votaron a favor el PAN, Hagamos y dos diputados del Verde; 16 votaron en contra."),
        chips(anios, "2025"),
    ], [["Telediario, 26 jun 2025", TELEDIARIO], ["la votación en el Congreso", INFOLEJ], ["Publimetro, 26 jun 2025", PUBLIMETRO], ["Periódico Oficial, 3 jul 2025 (PDF)", GACETA]], tipo="anio", fondo=8))
    E.append(escena("mc-2025", "mc", "lavender", "2025", [
        anio("2025"),
        txt("Ese mismo año, el SIAPA gastó en obra pública", sigue=1),
        num(81, suf="<small> % menos</small>", de="public works 2025 against 2018", en=1.4),
        txt("que en 2018: el año con menos obra de 2018 a 2025"),
        txt("Y en productos químicos, como el cloro, más del doble que en 2018."),
        gancho("Te cobran más. Gastan menos en obra."),
        nota("Obra pública: conceptos 6100 y 6200; productos químicos: concepto 2500. Gasto devengado en pesos de 2023: el cálculo con la inflación es nuestro."),
        chips(anios, "2025"),
    ], [["SIAPA, presupuesto ejercido 2018 (PDF)", S + OBRA[2018][1]], ["2025 (PDF)", S + OBRA[2025][1]], *PRECIOS], tipo="anio", fondo=15))
    om = max(v for v, _ in OBRA.values())
    E.append(escena("obra-publica", "mc", "lavender", "La obra pública del SIAPA, año por año", [
        kick("Obra pública del SIAPA, en millones de pesos de 2023"),
        *[barra(str(a), round(v), round(om)) for a, (v, _) in OBRA.items()],
        nota("Conceptos 6100 y 6200, gasto devengado. No baja en línea recta: 2020, 2021 y 2023 quedaron arriba de 2018. La serie empieza en 2018."),
    ], [[f"{a}", S + f] for a, (_, f) in OBRA.items()], fondo=3))
    # Ricardo's pick of three wordings (15 Dec 2026); the id stays, so links to #no-son-decadas still play it
    E.append(escena("no-son-decadas", "mc", "coral", "¿Décadas?", [
        tit("¿Décadas?", c="xl"),
        txt("Estos son los años en los que Movimiento Ciudadano ha estado en el poder.", c="grande", en=1.4),
    ], [], fondo=6, dur=6.5))
    E.append(escena("85-dias", "mc", "lime", "85 días", [
        kick("POV: es 13 de julio de 2026 y tu gobernador te dice que el agua va a mejorar a finales de agosto"),
        paso("13 jul", "Pablo Lemus: «Vamos a empezar a ver mejor calidad del agua hacia finales de agosto y principios de septiembre (de 2026), y vamos a ver una mejora muy, muy importante, hacia febrero, marzo y abril del próximo año»."),
        paso("5 oct", "Vecinos bloquean avenidas y paran la Línea 1 del Tren Ligero."),
        paso("6 oct", "El mismo gobernador: «La ciudad está viviendo una crisis de agua potable como nunca antes». Y anuncia cortes por zonas: seis meses, «en una primera etapa»."),
        gancho("De «mejor calidad del agua» a «una crisis de agua potable como nunca antes»: 85 días."),
    ], [["La Crónica, 13 jul 2026", CRO], ["Grupo Animal", ANIMAL], ["UnoTV, 6 oct 2026", UNO]], fondo=2))
    E.append(escena("antes", "mc", "lavender", "Antes: agua para 50 años", [
        kick("Antes"),
        paso("feb 2024", "El gobernador Enrique Alfaro, de Movimiento Ciudadano, inaugura un acueducto. Según La Razón, dijo que con esa obra se resolvió el abasto de agua de Guadalajara «para los próximos 50 años»."),
        paso("abr 2024", "Sobre el riesgo de desabasto: «gracias al trabajo que hicimos hoy no tenemos ese riesgo»."),
    ], [["La Razón, 23 feb 2024", RAZON],
        ["La Razón, 16 abr 2024", "https://www.razon.com.mx/estados/gobierno-jalisco-garantiza-agua-obras-han-evitado-desabasto-amg-573143"]], fondo=0))
    E.append(escena("despues", "mc", "coral", "Después: cortes por zonas", [
        kick("Después"),
        paso("jul 2026", "Su sucesor, Pablo Lemus, del mismo partido: «¿dónde está el problema?, que se dejó de invertir en las plantas potabilizadoras de agua»."),
        paso("oct 2026", "Según UnoTV: «hoy el problema ya no es el abasto de agua, sino la calidad con la que llega a los hogares»."),
        paso("15 oct", "Empiezan los cortes por zonas."),
        # La Razón's paraphrase of Alfaro (ledger row D2), not his words: the hook names the paper, as «antes» does
        gancho("Nos dijeron, según La Razón, que había agua para 50 años. De qué color, no dijeron."),
    ], [["La Crónica, 13 jul 2026", CRO], ["UnoTV, 6 oct 2026", UNO], ["La Crónica, 12 oct 2026", CRO12], ["La Razón, 23 feb 2024", RAZON]], fondo=4))

    # Qué hacer
    # the works row says what «obra pública» counts, as «obra-publica» does; the price series go last, since on a phone
    # the film's source line shows about two lines and the rows' own links come first
    E.append(escena("cinco-lineas", "cierre", "lavender", "2026 en cinco líneas", [
        tit("2026 en cinco líneas"),
        fila("Obra pública del SIAPA, 2025 contra 2018", "−81 %", sub="(conceptos 6100 y 6200, gasto devengado, en pesos de 2023)"),
        fila("Amoniaco en el agua que llegaba a la Planta 1, enero", "más de 7 veces el límite"),
        fila("Hogares en la rotación de cortes, según el gobierno", "4 de cada 10"),
        fila("Reportes de falta de agua en tres listas oficiales", "más de 29 mil"),
        fila("En la lista de Zapopan del 6 de noviembre, «En proceso»", "9 de cada 10", c="ultima"),
    ], [["SIAPA, presupuesto ejercido 2018 (PDF)", S + OBRA[2018][1]], ["2025 (PDF)", S + OBRA[2025][1]], ["/tlajomulco", "/tlajomulco"],
        ["/siapabot-reportes", "/siapabot-reportes"], ["/zapopan", "/zapopan"], ["portal de la rotación", ROT], *PRECIOS], fondo=7))
    E.append(escena("que-hacer", "cierre", "lavender", "¿Y ahora?", [
        tit("¿Y ahora?", c="xl"),
        txt("Di si hay agua en tu colonia y exígele a quien le toca."),
        botones([("¿Hay agua en tu colonia?", "/reportes", True), ("Exige", "/exige", True)], en=2.4),
        botones([("Todo como texto", "#guion-texto", True)], en=2.8),
    ], [], fondo=12, dur=10))

    # ---------- checks on the film itself ----------
    ids = [x["id"] for x in E]
    if len(set(ids)) != len(ids):
        sys.exit("inicio.py: two scenes share an id")
    for x in E:
        if x["pal"] not in ("lavender", "coral", "lime"):
            sys.exit(f"inicio.py: {x['id']}: unknown palette")
        if x["tipo"] != "mapa" and x["fondo"] is None:
            sys.exit(f"inicio.py: {x['id']}: a scene without a map needs a background loop")
        for _, u in x["fuentes"]:
            links.append(u)
        for b in x["b"]:
            links += re.findall(r'href="([^"]+)"', b["h"])
    internos, fuera_n = 0, sum(u.startswith("https://") for u in links)
    for u in links:
        if u.startswith("/"):
            internos += 1
            ruta, _, ancla = u.partition("#")
            ruta = ruta.split("?")[0]
            f = WEB / (ruta.strip("/") or "index.html")
            if not f.exists():
                f = WEB / (ruta.strip("/") + ".html")
            if not f.exists():
                sys.exit(f"inicio.py: {u} is not a page or file in web/")
            if ancla and f.suffix == ".html" and f'id="{ancla}"' not in f.read_text(encoding="utf-8"):
                sys.exit(f"inicio.py: {u}: no id «{ancla}» on that page")
        elif not u.startswith(("https://", "#")):
            sys.exit(f"inicio.py: odd link {u}")
    capitulos = [{"id": "inicio", "t": "2026"}, {"id": "calidad", "t": "El agua sucia"}, {"id": "cortes", "t": "Los cortes"},
                 {"id": "vecinos", "t": "Lo que se publica"}, {"id": "quejas", "t": "Los reportes oficiales"},
                 {"id": "transparencia", "t": "Lo que pedimos"}, {"id": "mc", "t": "¿Décadas?"}, {"id": "cierre", "t": "¿Y ahora?"}]
    if [c["id"] for c in capitulos] != list(dict.fromkeys(x["cap"] for x in E)):
        sys.exit("inicio.py: chapters out of order")
    for x in E:
        if x["fondo"] is None:
            del x["fondo"]

    datos = {"nota": "Generado por pipelines/inicio.py; no editar a mano.", "capitulos": capitulos, "escenas": E, "mapa": mapa_datos}
    salida = json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + "\n"

    # ---------- the transcript ----------
    def plano(b):
        if b["k"] == "num":
            v = f"{b['n']:,.{b['dec']}f}" if b.get("dec") else miles(b["n"])
            return re.sub(r"<[^>]+>", "", (b.get("pre") or "") + v + (b.get("suf") or ""))
        if b["k"] == "grupo":
            return " · ".join(f'<a href="{u}"{r}>{t}</a>' for u, r, t in re.findall(r'<a class="b-boton[^"]*" href="([^"#][^"]*)"([^>]*)>(.*?)</a>', b["h"]))
        if b.get("alt"):
            return b["alt"]
        if b["k"] == "barra":
            return f"{b['h']}: {miles(b['n'])}"
        if b["k"] == "contador":
            return ""
        if b["k"] == "fila":
            partes = [re.sub(r"<[^>]+>", "", p) for p in re.findall(r"<span[^>]*>(.*?)</span>(?=<span class=\"v\">|$)", b["h"])]
            izq = re.sub(r"<[^>]+>", " ", b["h"].split('<span class="v">')[0]).split()
            der = re.sub(r"<[^>]+>", "", b["h"].split('<span class="v">')[1])
            return f"{' '.join(izq)}: {der}"
        if b["k"] == "paso":
            f, t = re.findall(r"<span class=\"f\">(.*?)</span><span>(.*)</span>", b["h"])[0]
            return f"{f}. {t}"
        if b["k"] == "cita":
            t, q = b["h"].split('<span class="quien">')
            q = re.sub(r"\s*\((.*?)\)", r", \1", q[:-len('</span>')].strip())
            return f"{t} ({q})"
        if b["k"] == "chips":
            return ""
        return b["h"]

    def frase(t):
        t = t.strip()
        return t if not t or t[-1] in ".?!»)" or t.endswith("</a>)") else t + "."

    caps = []
    for c in capitulos:
        items = []
        for x in (x for x in E if x["cap"] == c["id"]):
            bs = [(b, plano(b).strip()) for b in x["b"] if b["k"] != "contador"]
            bs = [(b, t) for b, t in bs if t]
            partes = []
            for j, (b, t) in enumerate(bs):
                sig = bs[j + 1][1] if j + 1 < len(bs) else ""
                # a number runs into the words after it («1,502 reportes…»), and so does a block marked sigue
                corre = (b["k"] == "num" and sig[:1].islower()) or b.get("sigue")
                partes.append(t if corre else frase(t))
            texto = " ".join(partes)
            if x["tipo"] == "mapa":
                texto = "En el mapa. " + texto
            rel = ' rel="noopener"'
            src = " · ".join(f'<a href="{e(u)}"' + (rel if u.startswith("http") else "") + f">{e(t)}</a>" for t, u in x["fuentes"])
            fuentes = f' <span class="src">Fuentes: {src}</span>' if src else ""
            items.append(f"      <li>{texto}{fuentes} "
                         f"<button type=\"button\" class=\"ir\" data-ir=\"{x['id']}\">Verlo</button></li>")
        caps.append(f"    <details{' open' if c['id'] == 'inicio' else ''}><summary>{e(c['t'])}</summary>\n    <ol>\n" + "\n".join(items) + "\n    </ol></details>")
    guion = INI + "\n  <div class=\"caps\">\n" + "\n".join(caps) + "\n  </div>\n  " + FIN
    if idx.count(INI) != 1 or idx.count(FIN) != 1:
        sys.exit("inicio.py: web/index.html needs one pair of «inicio.py: guion» markers")
    nuevo_idx = re.sub(re.escape(INI) + r".*?" + re.escape(FIN), lambda _: guion, idx, flags=re.S)

    def cifras(v):  # every number inside an asserted value, signs dropped (the screen says «32.6 % menos»)
        if isinstance(v, bool):
            return []
        if isinstance(v, (int, float)):
            return [abs(v)]
        if isinstance(v, dict):
            v = list(v.values())
        return [c for w in v for c in cifras(w)] if isinstance(v, (list, tuple)) else []
    de = {id(b): q for b, q in atados}
    sueltos = []
    for x in E:
        for b in x["b"]:
            if b["k"] != "num" or any(b is f for f in de_fuera):
                continue
            q = de.get(id(b))
            if q not in dichos:
                sueltos.append(f"{x['id']}: {b['n']} (names no assert: {q!r})")
            elif not any(abs(c - b["n"]) < 1e-9 for c in cifras(dichos[q])):
                sueltos.append(f"{x['id']}: {b['n']} is not in «{q}», which checked {dichos[q]!r}")
    if sueltos:
        sys.exit("inicio.py: big figures not tied to their assert: " + "; ".join(sueltos))
    nums = sum(b["k"] == "num" for x in E for b in x["b"])
    if not nums:
        sys.exit("inicio.py: no big figures found")

    viejo = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if check:
        malos = [str(p.relative_to(ROOT)) for p, a, b in ((OUT, viejo, salida), (INDEX, idx, nuevo_idx)) if a != b]
        if malos:
            sys.exit(f"inicio.py --check: out of date: {', '.join(malos)}; run python3 pipelines/inicio.py")
        if not revisados or not E:
            sys.exit("inicio.py --check: checked nothing")
        print(f"inicio.py --check: {len(E)} scenes, {len(revisados)} figures and quotes asserted ({nums - len(de_fuera)} big figures tied to one, {len(de_fuera)} from outside sources), {internos} links to the site resolved ({fuera_n} outside links not fetched), {len(pubs)} colonias with publications on the map, {len(posts)} posts of the landing found in publicaciones.json")
        return
    OUT.write_text(salida, encoding="utf-8")
    INDEX.write_text(nuevo_idx, encoding="utf-8")
    total = sum(x["dur"] for x in E)
    print(f"inicio.py: wrote {OUT.relative_to(ROOT)} ({len(salida) // 1024} KB, {len(E)} scenes, {int(total // 60)}:{int(total % 60):02d}) and the transcript; {len(revisados)} figures and quotes asserted")


if __name__ == "__main__":
    main()
