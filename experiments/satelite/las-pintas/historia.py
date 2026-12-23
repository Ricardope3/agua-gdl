#!/usr/bin/env python3
"""Las Pintas, 2017–2026: the dam's cover on every clear Sentinel-2 date, set against the dates that contracts and
announcements gave for cleaning it (8 Dec 2026, not deployed).

  python3 -I experiments/satelite/las-pintas/historia.py             # search, read, measure, draw
  python3 -I experiments/satelite/las-pintas/historia.py --hoja      # same, from the cached search
  python3 -I experiments/satelite/las-pintas/historia.py --comparar  # 2019 dates in both collections, both ways

Same method, thresholds and outline as medir.py. Collection 1 (sentinel-2-c1-l2a) where it has the date; the older
sentinel-2-l2a collection fills the dates Collection 1 lacks (2017, most of 2018, 2019 before 24 March, 2022 before
December). Writes historia.csv, cruce.csv, historia.html and img-historia/ (gitignored). README.md says what the
numbers can and cannot say; CRUCE.md sets each window against them.
"""
import csv
import datetime as dt
import html
import json
import os
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import medir as m  # noqa: E402

m.IMG = os.path.join(AQUI, "img-historia")
DESDE, HASTA = "2017-01-01T00:00:00Z", "2026-12-08T23:59:59Z"
COLECCIONES = [("c1", "sentinel-2-c1-l2a"), ("l2a", "sentinel-2-l2a")]
SIAPA = "https://www.siapa.gob.mx/sites/default/files/"
# Each window: what a contract or a public statement said was done to the dam, and when. Contract dates were read
# on the page images of SIAPA's scanned PDFs (8 Dec 2026); the rest are what the outlet reports, as its claim.
# tipo: contrato (SIAPA's own contract), anuncio (an official said it), obra (works on the dam that are not a clean-up).
VENTANAS = [
    {"id": "anuncio-2019-12", "tipo": "anuncio", "inicio": "2019-12-15", "fin": "",
     "dice": "Reverso cita una publicación del gobernador en Facebook: ya iniciaron el desazolve, el dragado y el "
             "retiro de maleza de la presa",
     "fuente": "https://reverso.mx/el-lirio-es-el-rey-hacen-trabajo-inutil-en-la-presa-de-las-pintas/"},
    {"id": "AD-107/20", "tipo": "contrato", "inicio": "2020-06-03", "fin": "2020-08-31",
     "dice": "SIAPA: «Desazolve de la presa Las Pintas», 90 días; acta de entrega-recepción del 14 de octubre de "
             "2020, sin prórrogas, 11.2 millones de pesos",
     "fuente": SIAPA + "contrato_siapa-est-rpe-ad-107-20.pdf"},
    {"id": "AD-170/20", "tipo": "obra", "inicio": "2020-11-05", "fin": "2020-12-19",
     "dice": "SIAPA: casetas para operadores, obras para el desazolve en contenedores y motores para las cuatro "
             "compuertas; no es una limpieza del vaso",
     "fuente": SIAPA + "contrato_siapa-est-rpe-ad-170-20.pdf"},
    {"id": "AD-005/21", "tipo": "contrato", "inicio": "2021-01-13", "fin": "2021-02-02",
     "dice": "SIAPA: «Control de maleza acuática en presa Las Pintas», 21 días; el acta del 24 de mayo de 2021 "
             "anota un convenio que amplió plazo y monto, sin decir hasta cuándo",
     "fuente": SIAPA + "siapa-est-rpe-ad-005-21_contrato.ok_.pdf"},
    {"id": "anuncio-2022", "tipo": "anuncio", "inicio": "2022-03-01", "fin": "2022-06-02",
     "dice": "Tráfico ZMG (2 de junio de 2022): la SGIA dice que concluyó la extracción de azolve, maleza y basura "
             "en las 36.63 hectáreas de la presa, en trabajos que empezaron en marzo",
     "fuente": "https://traficozmg.com/2022/06/terminan-desazolve-de-la-presa-las-pintas/"},
    {"id": "CSS-024/25", "tipo": "contrato", "inicio": "2025-05-31", "fin": "2025-08-28",
     "dice": "SIAPA: «Desazolve de las presa Las Pintas», 90 días; acta de entrega-recepción del 28 de agosto de "
             "2025, con un convenio de ampliación de plazo y monto. El 15 de mayo la SGIA anunció la limpieza "
             "(Publimetro)",
     "fuente": SIAPA + "siapa-est-rpd-css-024-25_contrato.07.pdf"},
    {"id": "CS-002/26 y CS-003/26", "tipo": "contrato", "inicio": "2026-02-06", "fin": "2026-04-16",
     "dice": "SIAPA: «Trabajos de desazolve, limpieza, recuperación de la capacidad hidráulica…», dos frentes, 70 "
             "días. El 7 y 8 de abril el gobierno dijo que la limpieza concluyó al 100 % (Quadratín)",
     "fuente": SIAPA + "contrato_003-26.ok_.pdf"},
    {"id": "CEA-2026", "tipo": "anuncio", "inicio": "2026-10-21", "fin": "2026-12-08",
     "dice": "CEA: desazolve de la presa y el canal; los trabajos en el canal arrancaron el miércoles 21 de octubre "
             "(Milenio, 22 Oct); 35 % de avance el 27 de noviembre (TV Azteca Jalisco). El día del anuncio N+ no vio "
             "maquinaria en la presa",
     "fuente": "https://www.aztecajalisco.com/programas/limpieza-de-la-presa-y-canal-de-las-pintas-registra-35-de-avance/"},
]
ANTES, DESPUES, LUEGO = 120, 120, 150  # days looked at before a window, after it, and «later» (from this day on)
CAMPOS = ["fecha", "coleccion"] + m.CAMPOS[1:]


def escenas_todas():
    ruta = os.path.join(m.CACHE, "escenas-historia.json")
    if "--hoja" in sys.argv and os.path.exists(ruta):
        return json.load(open(ruta))
    todas = []
    for corto, coleccion in COLECCIONES:
        for e in m.buscar(coleccion, DESDE, HASTA):
            partes = e["id"].split("_")
            e["coleccion"] = corto
            e["clave"] = f"{e['fecha'][:10]}_{corto}{partes[2][9:15] if corto == 'c1' else partes[3]}"
            todas.append(e)
    os.makedirs(m.CACHE, exist_ok=True)
    json.dump(todas, open(ruta, "w"), indent=1)
    return todas


def legible(e):
    # A few old-collection items (4 in 2018) point at ESA's requester-pays JPEG 2000 bucket instead of a COG.
    return all(b["href"].startswith("https://") for b in e["bandas"].values())


def elegir(escenas):
    """Collection 1's scenes, plus the older collection's on the dates Collection 1 lacks."""
    escenas = [e for e in escenas if legible(e)]
    fechas_c1 = {e["fecha"][:10] for e in escenas if e["coleccion"] == "c1"}
    return [e for e in escenas if e["coleccion"] == "c1" or e["fecha"][:10] not in fechas_c1]


def medir_todas(escenas, z):
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda e: m.ventana(e, "SCL"), escenas))
    with ThreadPoolExecutor(6) as ex:
        filas = list(ex.map(lambda e: dict(m.medir(e, z), coleccion=e["coleccion"]), escenas))
    porfecha = {}
    for f in filas:
        prev = porfecha.get(f["fecha"])
        if prev is None or (f.get("img") and not prev.get("img")) or (
                bool(f.get("img")) == bool(prev.get("img")) and f["nubes_presa_pct"] < prev["nubes_presa_pct"]):
            porfecha[f["fecha"]] = f
    return [porfecha[k] for k in sorted(porfecha)]


def dias(a, b):
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


def tramos(v):
    ini = v["inicio"]
    fin = v["fin"] or v["inicio"]
    return [("antes", lambda f: -ANTES <= dias(ini, f) < 0),
            ("durante", lambda f: ini <= f <= fin),
            ("despues", lambda f: 0 < dias(fin, f) <= DESPUES),
            ("luego", lambda f: LUEGO <= dias(fin, f) <= LUEGO + 120)]


def cruce(filas):
    medidas = [f for f in filas if f.get("img")]
    salida = []
    for v in VENTANAS:
        fila = {"id": v["id"], "tipo": v["tipo"], "inicio": v["inicio"], "fin": v["fin"]}
        for nombre, dentro in tramos(v):
            sel = [f for f in medidas if dentro(f["fecha"])]
            fila[f"{nombre}_n"] = len(sel)
            fila[f"{nombre}_fechas"] = f"{sel[0]['fecha']} a {sel[-1]['fecha']}" if sel else ""
            for k in ("plantas_ha", "agua_ha", "resto_ha"):
                fila[f"{nombre}_{k}"] = round(statistics.median(float(f[k]) for f in sel), 1) if sel else ""
            if nombre == "durante" and sel:
                fila["durante_plantas_min_ha"] = min(float(f["plantas_ha"]) for f in sel)
                fila["durante_resto_max_ha"] = max(float(f["resto_ha"]) for f in sel)
        salida.append(fila)
    return salida


def campos_cruce():
    c = ["id", "tipo", "inicio", "fin"]
    for nombre in ("antes", "durante", "despues", "luego"):
        c += [f"{nombre}_n", f"{nombre}_fechas", f"{nombre}_plantas_ha", f"{nombre}_agua_ha", f"{nombre}_resto_ha"]
        if nombre == "durante":
            c += ["durante_plantas_min_ha", "durante_resto_max_ha"]
    return c


def grafica_anio(anio, filas):
    x0, x1 = dt.date(anio, 1, 1), dt.date(anio, 12, 31)
    an, al, iz, ab, ar, tope = 1000, 170, 40, 22, 12, 40.0

    def px(d):
        d = min(max(dt.date.fromisoformat(d), x0), x1)
        return iz + (an - iz - 10) * (d - x0).days / (x1 - x0).days

    def py(v):
        return ar + (al - ar - ab) * (1 - float(v) / tope)

    partes = [f'<svg viewBox="0 0 {an} {al}" role="img" aria-label="Hectáreas en {anio}">']
    for v in VENTANAS:
        fin = v["fin"] or v["inicio"]
        if fin < x0.isoformat() or v["inicio"] > x1.isoformat():
            continue
        a, b = px(v["inicio"]), px(fin)
        partes.append(f'<rect x="{a:.1f}" y="{ar}" width="{max(b - a, 2):.1f}" height="{al - ar - ab}" '
                      f'class="v-{v["tipo"]}"><title>{html.escape(v["id"])}</title></rect>'
                      f'<text x="{a + 3:.1f}" y="{ar + 11}" class="vid">{html.escape(v["id"])}</text>')
    for v in range(0, int(tope) + 1, 10):
        partes.append(f'<line x1="{iz}" x2="{an - 10}" y1="{py(v):.1f}" y2="{py(v):.1f}" class="reg"/>'
                      f'<text x="{iz - 6}" y="{py(v) + 4:.1f}" class="eje" text-anchor="end">{v}</text>')
    for mes in range(1, 13):
        d = dt.date(anio, mes, 1).isoformat()
        partes.append(f'<text x="{px(d):.1f}" y="{al - 6}" class="eje">{mes:02d}</text>')
    del_anio = [f for f in filas if f["fecha"][:4] == str(anio)]
    for f in del_anio:
        if not f.get("img"):
            partes.append(f'<line x1="{px(f["fecha"]):.1f}" x2="{px(f["fecha"]):.1f}" y1="{al - ab}" '
                          f'y2="{al - ab + 4}" class="omitida"/>')
    medidas = [f for f in del_anio if f.get("img")]
    for clave in ("agua", "plantas", "resto"):
        k = clave + "_ha"
        pts = " ".join(f"{px(f['fecha']):.1f},{py(f[k]):.1f}" for f in medidas)
        partes.append(f'<polyline points="{pts}" class="l-{clave}"/>')
        for f in medidas:
            partes.append(f'<circle cx="{px(f["fecha"]):.1f}" cy="{py(f[k]):.1f}" r="2.5" class="p-{clave}">'
                          f'<title>{f["fecha"]} ({f["coleccion"]}): {f[k]} ha</title></circle>')
    partes.append("</svg>")
    return "\n".join(partes)


def tarjetas(v, filas):
    medidas = [f for f in filas if f.get("img")]
    elegidas = []
    for nombre, dentro in tramos(v):
        sel = [f for f in medidas if dentro(f["fecha"])]
        if nombre == "antes":
            sel = sel[-2:]
        elif nombre == "durante" and len(sel) > 3:
            sel = [sel[0], sel[len(sel) // 2], sel[-1]]
        elif nombre in ("despues", "luego"):
            sel = sel[:2] if nombre == "despues" else sel[:1]
        elegidas += [(nombre, f) for f in sel]
    nombres = {"antes": "antes", "durante": "durante", "despues": "después", "luego": "meses después"}
    partes = []
    for nombre, f in elegidas:
        partes.append(f"""<figure><figcaption><b>{f['fecha']}</b> · {nombres[nombre]}<br>plantas {f['plantas_ha']} ·
agua {f['agua_ha']} · resto {f['resto_ha']} ha</figcaption>
<img src="img-historia/{f['img']}_color.png" alt="Color natural, {f['fecha']}" loading="lazy">
<img src="img-historia/{f['img']}_clases.png" alt="Clases, {f['fecha']}" loading="lazy"></figure>""")
    return "\n".join(partes)


def pagina(filas, cruces, z):
    medidas = [f for f in filas if f.get("img")]
    anios = sorted({int(f["fecha"][:4]) for f in filas})
    por_col = {c: sum(1 for f in medidas if f["coleccion"] == c) for c, _ in COLECCIONES}
    graficas = "\n".join(f"<h3>{a}</h3>\n{grafica_anio(a, filas)}" for a in anios)
    secciones = []
    for v, c in zip(VENTANAS, cruces):
        resumen = " · ".join(
            f"{t}: {c[t + '_n']} fechas" + (f", plantas {c[t + '_plantas_ha']}, agua {c[t + '_agua_ha']}, resto "
                                            f"{c[t + '_resto_ha']} ha (medianas)" if c[t + "_n"] else "")
            for t in ("antes", "durante", "despues", "luego"))
        secciones.append(f"""<section id="{html.escape(v['id'])}">
<h3>{html.escape(v['id'])} · {v['inicio']}{' a ' + v['fin'] if v['fin'] else ''} <span class="tipo">{v['tipo']}</span></h3>
<p>{html.escape(v['dice'])}. <a href="{html.escape(v['fuente'])}">Fuente</a>.</p>
<p class="nota">{resumen}</p>
<div class="tira">{tarjetas(v, filas)}</div></section>""")
    total = z.presa.sum() * m.HA
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Las Pintas, 2017–2026 (prueba)</title>
<style>
  body {{ font: 15px/1.45 system-ui, sans-serif; margin: 0 auto; max-width: 1100px; padding: 16px; color: #1d1d1b; background: #fbfaf6; }}
  h1 {{ font-size: 24px; margin: 8px 0; }} h2 {{ font-size: 19px; margin-top: 30px; }} h3 {{ font-size: 15px; margin: 18px 0 4px; }}
  .nota {{ color: #555; font-size: 13px; }} .tipo {{ font-weight: 400; color: #666; font-size: 12px; }}
  svg {{ width: 100%; height: auto; background: #fff; border: 1px solid #ddd; }}
  .reg {{ stroke: #eee; }} .eje {{ font-size: 10px; fill: #666; }} .vid {{ font-size: 10px; fill: #444; }}
  .v-contrato {{ fill: #c0392b; opacity: .13; }} .v-anuncio {{ fill: #8e44ad; opacity: .13; }} .v-obra {{ fill: #777; opacity: .12; }}
  .omitida {{ stroke: #bbb; }}
  .l-agua, .l-plantas, .l-resto {{ fill: none; stroke-width: 1.3; }}
  .l-agua {{ stroke: #286ebe; }} .p-agua {{ fill: #286ebe; }}
  .l-plantas {{ stroke: #46a03c; }} .p-plantas {{ fill: #46a03c; }}
  .l-resto {{ stroke: #b49660; }} .p-resto {{ fill: #b49660; }}
  .ley span {{ display: inline-block; width: 10px; height: 10px; margin: 0 4px 0 12px; }}
  .tira {{ display: flex; gap: 10px; overflow-x: auto; padding-bottom: 6px; }}
  .tira figure {{ margin: 0; flex: 0 0 auto; width: 230px; font-size: 12px; }}
  .tira img {{ width: 112px; image-rendering: pixelated; }}
  .ancho {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; font-size: 12px; }} td, th {{ border-bottom: 1px solid #ddd; padding: 2px 6px; text-align: right; }}
</style>
</head>
<body>
<h1>Las Pintas, 2017–2026 <span class="nota">(prueba, no publicada)</span></h1>
<p>Cada fecha despejada de Sentinel-2 sobre la Presa de las Pintas desde 2017: {len(filas)} fechas, {len(medidas)}
medidas ({por_col['c1']} de la colección 1, {por_col['l2a']} de la colección anterior, que llena las fechas que la
colección 1 no tiene). Mismo método y contorno que <a href="hoja.html">la hoja de 2025–2026</a>: el contorno de
OpenStreetMap ({total:.1f} ha) es de 2024 y puede no coincidir con la orilla de años anteriores.</p>
<p class="nota">Franjas rojas: un contrato de SIAPA (fechas leídas en el contrato). Moradas: lo que dijo un funcionario,
según el medio. Grises: obras en la presa que no son limpieza. Rayitas grises abajo: fechas omitidas por nubes o bruma.
Plantas o algas no distingue lirio de tule, pasto o algas; resto es tierra, lodo, agua muy somera u orillas mezcladas.
Una imagen no dice cuántos metros cúbicos se sacaron, quién lo hizo ni con qué dinero.</p>
<h2>Año por año, hectáreas</h2>
<p class="ley nota"><span style="background:#286ebe"></span>agua<span style="background:#46a03c"></span>plantas o algas
<span style="background:#b49660"></span>resto</p>
{graficas}
<h2>Cada ventana, antes, durante y después</h2>
<p class="nota">Antes: hasta {ANTES} días antes del inicio. Después: hasta {DESPUES} días después del fin. Meses
después: de {LUEGO} a {LUEGO + 120} días después del fin. Cada tarjeta: color natural y clases (azul agua, verde
plantas o algas, café resto).</p>
{''.join(secciones)}
<p class="nota">Contains modified Copernicus Sentinel data {anios[0]}–{anios[-1]}. Contorno de la presa ©
<a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a> (ODbL). Imágenes leídas de Earth
Search (Element 84, AWS), colecciones sentinel-2-c1-l2a y sentinel-2-l2a.</p>
</body>
</html>
"""


def comparar(escenas, z, anios=("2019",)):
    """Dates that both collections have in the given years: measure each both ways and print the differences."""
    c1 = {e["fecha"][:10]: e for e in escenas if e["coleccion"] == "c1" and e["fecha"][:4] in anios}
    viejas = {}
    for e in escenas:
        if e["coleccion"] == "l2a" and e["fecha"][:10] in c1 and legible(e):
            viejas.setdefault(e["fecha"][:10], e)
    pares = []
    for fecha in sorted(viejas):
        a, b = m.medir(c1[fecha], z), m.medir(viejas[fecha], z)
        if a.get("img") and b.get("img"):
            pares.append((fecha, a, b))
    print("date | c1 plants water rest | l2a plants water rest")
    for fecha, a, b in pares:
        print(f"{fecha} | {a['plantas_ha']} {a['agua_ha']} {a['resto_ha']} | {b['plantas_ha']} {b['agua_ha']} {b['resto_ha']}")
    for k in ("plantas_ha", "agua_ha", "resto_ha"):
        d = [abs(a[k] - b[k]) for _, a, b in pares]
        if d:
            print(f"{k}: {len(d)} pairs, median |diff| {statistics.median(d):.2f} ha, max {max(d):.2f} ha")


def parciales(escenas, z, desde, hasta, nubes_max=20.0, bruma_max=0.16):
    """Partly cloudy or hazy dates (up to nubes_max % of the dam and ring flagged, median blue up to bruma_max):
    each class as a share of the clear part.

    Writes parciales.csv and img-parciales/. A share of the clear part is not the whole dam, and haze lowers NDVI:
    read each row beside the clear dates before and after, and look at its images.
    """
    m.NUBES_MAX = nubes_max
    m.BRUMA_MAX = bruma_max
    m.IMG = os.path.join(AQUI, "img-parciales")
    os.makedirs(m.IMG, exist_ok=True)
    filas = []
    for e in elegir(escenas):
        if not desde <= e["fecha"][:10] <= hasta or any(x["fecha"] == e["fecha"][:10] for x in filas):
            continue
        f = m.medir(e, z)
        if not f.get("img"):
            continue
        claro = f["plantas_ha"] + f["agua_ha"] + f["resto_ha"]
        filas.append({"fecha": f["fecha"], "escena": f["escena"], "nubes_presa_pct": f["nubes_presa_pct"],
                      "azul_mediana": f["azul_mediana"], "claro_ha": round(claro, 2), "plantas_pct": round(100 * f["plantas_ha"] / claro, 1),
                      "agua_pct": round(100 * f["agua_ha"] / claro, 1), "resto_pct": round(100 * f["resto_ha"] / claro, 1),
                      "img": f["img"]})
        print(filas[-1], flush=True)
    with open(os.path.join(AQUI, "parciales.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]) if filas else ["fecha"])
        w.writeheader()
        w.writerows(filas)


def main():
    escenas = escenas_todas()
    z = m.Zonas()
    if "--parciales" in sys.argv:
        i = sys.argv.index("--parciales")
        return parciales(escenas, z, sys.argv[i + 1], sys.argv[i + 2])
    if "--comparar" in sys.argv:
        return comparar(escenas, z, tuple(a for a in sys.argv[1:] if a.isdigit()) or ("2019",))
    elegidas = elegir(escenas)
    filas = medir_todas(elegidas, z)
    usadas = {f"{f['img']}_{n}.png" for f in filas if f.get("img") for n in ("color", "infra", "clases")}
    for nombre in os.listdir(m.IMG) if os.path.isdir(m.IMG) else []:
        if nombre not in usadas:
            os.remove(os.path.join(m.IMG, nombre))
    with open(os.path.join(AQUI, "historia.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for fila in filas:
            w.writerow(fila)
    cruces = cruce(filas)
    with open(os.path.join(AQUI, "cruce.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos_cruce())
        w.writeheader()
        for fila in cruces:
            w.writerow(fila)
    with open(os.path.join(AQUI, "historia.html"), "w") as f:
        f.write(pagina(filas, cruces, z))
    medidas = [f for f in filas if f.get("img")]
    print(f"{len(escenas)} scenes found, {len(elegidas)} read, {len(filas)} dates, {len(medidas)} measured, "
          f"{sum(1 for f in filas if f.get('motivo') == 'nubes')} cloudy, "
          f"{sum(1 for f in filas if f.get('motivo') == 'bruma')} hazy")


if __name__ == "__main__":
    main()
