#!/usr/bin/env python3
"""Las Pintas desde el espacio: a test (8 Dec 2026, not deployed).

Reads small windows of Sentinel-2 L2A (Collection 1, Element 84's Earth Search on AWS, no login)
over the Presa de las Pintas in El Salto, measures open water, plant or algae cover and the rest
inside OpenStreetMap's outline of the dam, for the whole dam and for its west lobe, and writes
medidas.csv, img/ and hoja.html.

  python3 -I experiments/satelite/las-pintas/medir.py           # search, read, measure, draw
  python3 -I experiments/satelite/las-pintas/medir.py --hoja    # same, from the cached search
  python3 -I experiments/satelite/las-pintas/medir.py --sensibilidad   # the README's threshold table

Needs GDAL's command-line tools (Postgres.app ships them) and numpy. Raw windows go to cache/,
images to img/; both are rebuilt by this script and kept out of git. README.md says what the
numbers mean and what they cannot say.
"""
import base64
import csv
import datetime as dt
import html
import json
import os
import shutil
import site
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(AQUI, "cache")
IMG = os.path.join(AQUI, "img")
STAC = "https://earth-search.aws.element84.com/v1/search"
COLECCION = "sentinel-2-c1-l2a"
DESDE, HASTA = "2025-10-01T00:00:00Z", "2026-12-08T23:59:59Z"
# OSM way 29558457 «Presa de las Pintas», read 8 Dec 2026 (way version 4 of 22 May 2024), saved in presa.geojson.
BUSQUEDA = [-103.3315, 20.5764, -103.3225, 20.5836]
EPSG = 32613  # UTM 13N, tile 13QFC
# Window in UTM metres, aligned to both the 10 m and the 20 m grids: 2.4 km a side, 240 x 240 pixels.
XMIN, YMIN, XMAX, YMAX = 673200, 2275400, 675600, 2277800
LADO = 240
OESTE_X = 674320  # the west lobe: the part of the outline west of this easting (column 112)
BANDAS = {"blue": "B02", "green": "B03", "red": "B04", "nir": "B08", "swir16": "B11"}
MALAS = [0, 1, 3, 8, 9, 10, 11]  # SCL: no data, defective, cloud shadow, clouds, cirrus, snow
AGUA_SCL = 6  # SCL's water class: a cross-check column only
AGUA_B11 = 0.10  # water: short-wave infrared reflectance below this (water absorbs it, dark or turbid)
ANILLO = 20  # pixels (200 m) around the outline that must be clear too: haze and shadows spill over
NUBES_MAX = 1.0  # % of the dam and its ring flagged by SCL; above this a date is not measured
BRUMA_MAX = 0.13  # median blue reflectance of the window; above it, haze SCL does not flag (10 Feb 2026)
NDVI_PLANTAS = 0.4
PLANTAS_NIR = 0.15  # plants also need this much near infrared: on dark water NDVI is noise
# Old-collection items (Earth Search's «sentinel-2-l2a», baseline 04.00 on) whose pixels still carry Sentinel-2's
# +1000. On 8 Dec 2026 each of the 62 such items historia.csv uses (all of 2022) was set beside Planetary
# Computer's copy of the same scene, which keeps the +1000: on these six the two agree within a few DN; on 55 Earth
# Search's sit about 1000 below, as they sit below Collection 1's on all 564 scenes both Earth Search collections
# hold; 13 Nov 2022 has no copy there. The item flag «earthsearch:boa_offset_applied» is false on these and on
# items without the offset alike. METODOS.md §1.
CON_DESFASE = {"S2B_13QFC_20220201_0_L2A", "S2A_13QFC_20220206_0_L2A", "S2B_13QFC_20220211_0_L2A",
               "S2A_13QFC_20220216_0_L2A", "S2B_13QFC_20220221_0_L2A", "S2A_13QFC_20220226_0_L2A"}
HA = 0.01  # one 10 m pixel
RECORTE = (70, 178, 56, 178)  # rows and columns drawn: the outline (rows 84–163, columns 71–162) and ~140 m around it
# The dates the self-contained summary shows: covered, clearing, open, the last clear image before the closure, after it.
RESUMEN = ["2025-11-17", "2026-02-20", "2026-03-07", "2026-03-22", "2026-06-15", "2026-08-26", "2026-10-08",
           "2026-11-07", "2026-11-17", "2026-12-07"]
# Dates on the chart, each from an entry of /noticias (web/noticias.html), which links the outlet.
EVENTOS = [
    ("2026-10-06", "1", "Lemus anuncia que la ciudad dejará de usar por un tiempo la presa Las Pintas (El Informador)"),
    ("2026-10-15", "2", "empieza el tandeo (El Informador)"),
    ("2026-10-20", "3", "nota del 20 de octubre: el día en que se anunció el desazolve, N+ no vio maquinaria ni "
                        "personal en la presa y la CEA dijo que los trabajos van dentro de la planta de bombeo; "
                        "Quadratín reportó el inicio con maquinaria pesada"),
    ("2026-10-21", "4", "Milenio: el miércoles 21 arrancaron el desazolve y la rehabilitación de colectores en el "
                        "canal (Quadratín y Milenio dan días distintos)"),
    ("2026-10-28", "5", "Un Salto de Vida denuncia que los lodos del desazolve van en camiones a predios de El Salto y "
                        "Tlajomulco (Milenio)"),
]
PERIODOS = [("2026-01-01", "2026-04-30", "enero a abril de 2026: según NTR, 23 millones de pesos en acciones de "
                                         "saneamiento similares, que no duraron porque no se bloquearon las fuentes "
                                         "de contaminación (/noticias, 21 de octubre). Las imágenes no dicen quién "
                                         "quitó la cubierta de la presa, cómo ni con qué dinero")]


def gdal(nombre):
    ruta = shutil.which(nombre)
    if not ruta:
        ruta = os.path.join("/Applications/Postgres.app/Contents/Versions/latest/bin", nombre)
    if not os.path.exists(ruta):
        sys.exit(f"{nombre} not found: install GDAL or Postgres.app")
    return ruta


ENV = dict(os.environ, GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
           GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_RETRY_DELAY="2")


def correr(args):
    r = subprocess.run(args, env=ENV, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(args[:2])}… failed:\n{r.stderr.strip()}")


def buscar(coleccion=COLECCION, desde=DESDE, hasta=HASTA):
    """Every scene over the dam in the period, following the search's next links."""
    cuerpo = {"collections": [coleccion], "bbox": BUSQUEDA, "datetime": f"{desde}/{hasta}", "limit": 100}
    escenas = []
    while cuerpo:
        req = urllib.request.Request(STAC, data=json.dumps(cuerpo).encode(), headers={
            "Content-Type": "application/json", "User-Agent": "aguagdl-satelite"})
        d = json.load(urllib.request.urlopen(req, timeout=60))
        for it in d["features"]:
            p = it["properties"]
            epsg = p.get("proj:epsg") or int(str(p.get("proj:code", "0")).split(":")[-1])
            if epsg != EPSG:
                sys.exit(f"{it['id']}: EPSG {epsg}, expected {EPSG}")
            bandas = {}
            for comun, b in list(BANDAS.items()) + [("scl", "SCL")]:
                a = it["assets"][comun]
                rb = (a.get("raster:bands") or [{}])[0]
                # The older collection lists -0.1 on every item, but before baseline 04.00 its pixels carry no
                # offset, and from 04.00 most had the +1000 taken out: see CON_DESFASE.
                if coleccion == "sentinel-2-l2a":
                    offset = -0.1 if it["id"] in CON_DESFASE else 0
                else:
                    offset = rb.get("offset", 0)
                bandas[b] = {"href": a["href"], "escala": rb.get("scale", 1), "offset": offset}
            escenas.append({"id": it["id"], "fecha": p["datetime"], "nubes_teja": p.get("eo:cloud_cover"),
                            "baseline": p.get("s2:processing_baseline"), "bandas": bandas})
        nxt = [l for l in d.get("links", []) if l.get("rel") == "next"]
        cuerpo = nxt[0].get("body") if nxt else None
    escenas.sort(key=lambda e: e["fecha"])
    return escenas


def leer_asc(ruta):
    with open(ruta) as f:
        cab = {}
        for _ in range(6):
            pos = f.tell()
            linea = f.readline().split()
            if linea and linea[0].lower() in ("ncols", "nrows", "xllcorner", "yllcorner", "cellsize",
                                              "nodata_value", "dx", "dy"):
                cab[linea[0].lower()] = float(linea[1])
            else:
                f.seek(pos)
                break
        a = np.loadtxt(f)
    if a.shape != (LADO, LADO) or cab.get("xllcorner") != XMIN or cab.get("yllcorner") != YMIN:
        raise RuntimeError(f"{ruta}: unexpected grid {a.shape} {cab}")
    return a


def ventana(escena, banda):
    """One band over the window, on the 10 m grid, cached as an ASCII grid."""
    carpeta = os.path.join(CACHE, escena["id"])
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, banda + ".asc")
    if not os.path.exists(ruta):
        metodo = "bilinear" if banda == "B11" else "nearest"  # B11 and SCL are 20 m; SCL is classes
        tmp = ruta + ".part"
        correr([gdal("gdal_translate"), "-q", "-projwin", str(XMIN), str(YMAX), str(XMAX), str(YMIN),
                "-tr", "10", "10", "-r", metodo, "-of", "AAIGrid",
                "/vsicurl/" + escena["bandas"][banda]["href"], tmp])
        os.replace(tmp, ruta)
        aux = tmp + ".aux.xml"
        if os.path.exists(aux):
            os.remove(aux)
    return leer_asc(ruta)


def desfase(escena, leer=None):
    """An old-collection item from baseline 04.00 cached with offset None (before 8 Dec 2026): -0.1 if it is in
    CON_DESFASE, else 0. Given leer (band -> raw window), it also warns when the darkest 1% of the blue pixels SCL
    calls vegetation, bare soil or water is 1000 DN or more on an item outside the list: worth checking against
    another copy, though cloud and haze trip it too (20 of the 564 twinned items), so it doesn't decide."""
    if escena.get("_desfase") is None:
        escena["_desfase"] = -0.1 if escena["id"] in CON_DESFASE else 0.0
        if leer is not None and not escena["_desfase"]:
            dn, scl = leer("B02"), leer("SCL")
            dn = dn[np.isin(scl, [4, 5, 6]) & (dn > 0)]
            if dn.size >= 100 and np.percentile(dn, 1) >= 1000:
                print(f"{escena['id']}: clear blue pixels at 1000 DN or more; check its offset (CON_DESFASE)",
                      file=sys.stderr)
    return escena["_desfase"]


def reflectancia(escena, banda):
    b = escena["bandas"][banda]
    dn = ventana(escena, banda)
    offset = b["offset"] if b["offset"] is not None else desfase(escena, lambda x: ventana(escena, x))
    r = dn * b["escala"] + offset
    r[dn == 0] = np.nan  # 0 is no data
    return r


def mascara():
    ruta = os.path.join(CACHE, "presa.asc")
    if not os.path.exists(ruta):
        os.makedirs(CACHE, exist_ok=True)
        utm = os.path.join(CACHE, "presa-utm.geojson")
        tif = os.path.join(CACHE, "presa.tif")
        for p in (utm, tif):
            if os.path.exists(p):
                os.remove(p)
        correr([gdal("ogr2ogr"), "-t_srs", f"EPSG:{EPSG}", "-f", "GeoJSON", utm, os.path.join(AQUI, "presa.geojson")])
        correr([gdal("gdal_rasterize"), "-q", "-burn", "1", "-te", str(XMIN), str(YMIN), str(XMAX), str(YMAX),
                "-tr", "10", "10", "-ot", "Byte", "-init", "0", utm, tif])
        correr([gdal("gdal_translate"), "-q", "-of", "AAIGrid", tif, ruta])
    return leer_asc(ruta) > 0


def crecer(m, veces):
    m = m.copy()
    for _ in range(veces):
        g = m.copy()
        g[1:, :] |= m[:-1, :]
        g[:-1, :] |= m[1:, :]
        g[:, 1:] |= m[:, :-1]
        g[:, :-1] |= m[:, 1:]
        m = g
    return m


def borde(m):
    dentro = m.copy()
    dentro[1:, :] &= m[:-1, :]
    dentro[:-1, :] &= m[1:, :]
    dentro[:, 1:] &= m[:, :-1]
    dentro[:, :-1] &= m[:, 1:]
    return m & ~dentro


def png(rgb, nombre):
    os.makedirs(IMG, exist_ok=True)
    ppm = os.path.join(IMG, nombre + ".ppm")
    with open(ppm, "wb") as f:
        f.write(f"P6 {rgb.shape[1]} {rgb.shape[0]} 255\n".encode())
        f.write(np.ascontiguousarray(rgb, dtype=np.uint8).tobytes())
    salida = os.path.join(IMG, nombre + ".png")
    correr([gdal("gdal_translate"), "-q", "-of", "PNG", ppm, salida])
    os.remove(ppm)
    aux = salida + ".aux.xml"
    if os.path.exists(aux):
        os.remove(aux)


def estirar(a, hasta):
    a = np.nan_to_num(a, nan=0.0)
    return np.clip(255 * (np.clip(a, 0, hasta) / hasta) ** (1 / 1.6), 0, 255)


class Zonas:
    def __init__(self):
        self.presa = mascara()
        columnas = np.arange(LADO)[None, :].repeat(LADO, 0)
        self.oeste = self.presa & (columnas < (OESTE_X - XMIN) // 10)
        self.revisar = crecer(self.presa, ANILLO)
        self.linea = borde(self.presa)
        corte = np.zeros_like(self.presa)
        corte[:, (OESTE_X - XMIN) // 10] = True
        self.corte = corte & self.presa


def medir(escena, z):
    scl = ventana(escena, "SCL")
    fila = {"fecha": escena["fecha"][:10], "escena": escena["id"], "baseline": escena["baseline"],
            "nubes_teja_pct": round(escena["nubes_teja"], 1) if escena["nubes_teja"] is not None else "",
            "nubes_presa_pct": round(100 * (np.isin(scl, MALAS) & z.revisar).sum() / z.revisar.sum(), 1)}
    if fila["nubes_presa_pct"] > NUBES_MAX:
        fila["motivo"] = "nubes"
        return fila
    r = {b: reflectancia(escena, b) for b in BANDAS.values()}
    fila["azul_mediana"] = round(float(np.nanmedian(r["B02"])), 3)
    if fila["azul_mediana"] > BRUMA_MAX:
        fila["motivo"] = "bruma"
        return fila
    with np.errstate(divide="ignore", invalid="ignore"):
        ndvi = (r["B08"] - r["B04"]) / (r["B08"] + r["B04"])
        ndwi = (r["B03"] - r["B08"]) / (r["B03"] + r["B08"])
        mndwi = (r["B03"] - r["B11"]) / (r["B03"] + r["B11"])
    validos = z.presa & ~np.isin(scl, MALAS)
    plantas = validos & (ndvi > NDVI_PLANTAS) & (r["B08"] > PLANTAS_NIR)
    agua = validos & ~plantas & (r["B11"] < AGUA_B11)
    resto = validos & ~agua & ~plantas
    for sufijo, zona in (("", z.presa), ("_oeste", z.oeste)):
        fila["agua" + sufijo + "_ha"] = round((agua & zona).sum() * HA, 2)
        fila["plantas" + sufijo + "_ha"] = round((plantas & zona).sum() * HA, 2)
        fila["resto" + sufijo + "_ha"] = round((resto & zona).sum() * HA, 2)
    fila["sin_dato_ha"] = round((z.presa & ~validos).sum() * HA, 2)
    fila["agua_scl_ha"] = round((validos & (scl == AGUA_SCL)).sum() * HA, 2)
    fila["agua_ndwi_ha"] = round((validos & (ndwi > 0)).sum() * HA, 2)
    fila["agua_mndwi_ha"] = round((validos & (mndwi > 0)).sum() * HA, 2)
    clave = escena.get("clave") or escena["fecha"][:10] + "_" + escena["id"].split("_")[2][9:15]
    color = np.dstack([estirar(r["B04"], 0.25), estirar(r["B03"], 0.25), estirar(r["B02"], 0.25)])
    falso = np.dstack([estirar(r["B08"], 0.45), estirar(r["B04"], 0.25), estirar(r["B03"], 0.25)])
    infra = np.dstack([estirar(r["B11"], 0.35), estirar(r["B08"], 0.45), estirar(r["B04"], 0.25)])
    clases = 0.35 * falso  # outside the outline: the false colour, dimmed
    clases[agua] = (40, 110, 190)
    clases[plantas] = (70, 160, 60)
    clases[resto] = (205, 180, 130)
    clases[z.presa & ~validos] = (150, 150, 150)
    clases[z.corte] = (255, 255, 255)
    f0, f1, c0, c1 = RECORTE
    for nombre, img in (("color", color), ("infra", infra), ("clases", clases)):
        img = img.copy()
        img[z.linea] = (255, 215, 0)
        png(img[f0:f1, c0:c1], f"{clave}_{nombre}")
    fila["img"] = clave
    return fila


CAMPOS = ["fecha", "escena", "baseline", "nubes_teja_pct", "nubes_presa_pct", "azul_mediana", "motivo",
          "agua_ha", "plantas_ha", "resto_ha", "sin_dato_ha", "agua_oeste_ha", "plantas_oeste_ha",
          "resto_oeste_ha", "agua_scl_ha", "agua_ndwi_ha", "agua_mndwi_ha", "img"]


def grafica(filas, sufijo, tope):
    medidas = [f for f in filas if f.get("img")]
    x0 = dt.date.fromisoformat(DESDE[:10])
    x1 = dt.date.fromisoformat(HASTA[:10])
    an, al, iz, ab, ar = 1000, 250, 44, 28, 34

    def px(d):
        return iz + (an - iz - 10) * (dt.date.fromisoformat(d) - x0).days / (x1 - x0).days

    def py(v):
        return ar + (al - ar - ab) * (1 - v / tope)

    partes = [f'<svg viewBox="0 0 {an} {al}" role="img" aria-label="Hectáreas por fecha">']
    for a, b, _ in PERIODOS:
        partes.append(f'<rect x="{px(a):.1f}" y="{ar}" width="{px(b) - px(a):.1f}" height="{al - ar - ab}" class="periodo"/>')
    for v in range(0, int(tope) + 1, 5 if tope <= 20 else 10):
        partes.append(f'<line x1="{iz}" x2="{an - 10}" y1="{py(v):.1f}" y2="{py(v):.1f}" class="reg"/>'
                      f'<text x="{iz - 6}" y="{py(v) + 4:.1f}" class="eje" text-anchor="end">{v}</text>')
    d = x0.replace(day=1)
    while d <= x1:
        partes.append(f'<text x="{px(d.isoformat()):.1f}" y="{al - 8}" class="eje">{d.strftime("%m/%y")}</text>')
        d = (d + dt.timedelta(days=32)).replace(day=1)
    for i, (fecha, num, _) in enumerate(EVENTOS):
        x = px(fecha)
        partes.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{ar}" y2="{al - ab}" class="evento"/>'
                      f'<text x="{x:.1f}" y="{ar - 4 - 12 * (i % 2)}" class="num" text-anchor="middle">{num}</text>')
    for clave, clase in (("agua", "agua"), ("plantas", "plantas"), ("resto", "resto")):
        k = clave + sufijo + "_ha"
        pts = " ".join(f"{px(f['fecha']):.1f},{py(f[k]):.1f}" for f in medidas)
        partes.append(f'<polyline points="{pts}" class="l-{clase}"/>')
        for f in medidas:
            partes.append(f'<circle cx="{px(f["fecha"]):.1f}" cy="{py(f[k]):.1f}" r="3" class="p-{clase}">'
                          f'<title>{f["fecha"]}: {f[k]} ha</title></circle>')
    partes.append("</svg>")
    return "\n".join(partes)


def hoja(filas, z, seleccion=None):
    """The sheet: every measured date, newest first, or with seleccion the given dates, oldest first, with the
    images inside the file so it can be sent on its own."""
    medidas = [f for f in filas if f.get("img")]

    def src(f, nombre):
        if not seleccion:
            return f"img/{f['img']}_{nombre}.png"
        with open(os.path.join(IMG, f"{f['img']}_{nombre}.png"), "rb") as g:
            return "data:image/png;base64," + base64.b64encode(g.read()).decode()

    mostradas = [f for f in medidas if f["fecha"] in seleccion] if seleccion else list(reversed(medidas))
    if seleccion and len(mostradas) != len(seleccion):
        sys.exit(f"summary dates not measured: {sorted(set(seleccion) - {f['fecha'] for f in mostradas})}")
    omitidas = [f for f in filas if not f.get("img")]
    anios = sorted({f["fecha"][:4] for f in medidas})
    total, oeste = z.presa.sum() * HA, z.oeste.sum() * HA
    tarjetas = []
    for f in mostradas:
        tarjetas.append(f"""
<figure id="f{f['fecha']}">
  <figcaption><strong>{f['fecha']}</strong> · toda la presa: agua {f['agua_ha']}, plantas {f['plantas_ha']}, resto
  {f['resto_ha']} ha · lóbulo oeste: agua {f['agua_oeste_ha']}, plantas {f['plantas_oeste_ha']}, resto {f['resto_oeste_ha']} ha</figcaption>
  <div class="tres">
    <img src="{src(f, 'color')}" alt="Color natural, {f['fecha']}" loading="lazy">
    <img src="{src(f, 'infra')}" alt="Infrarrojo, {f['fecha']}" loading="lazy">
    <img src="{src(f, 'clases')}" alt="Clases, {f['fecha']}" loading="lazy">
  </div>
</figure>""")
    filas_tabla = "\n".join(
        f"<tr><td>{f['fecha']}</td><td>{f['nubes_presa_pct']}</td><td>{f.get('azul_mediana', '')}</td>"
        f"<td>{f.get('motivo', '')}</td><td>{f.get('agua_ha', '')}</td><td>{f.get('plantas_ha', '')}</td>"
        f"<td>{f.get('resto_ha', '')}</td><td>{f.get('agua_oeste_ha', '')}</td><td>{f.get('resto_oeste_ha', '')}</td>"
        f"<td>{f.get('agua_scl_ha', '')}</td><td>{f.get('agua_ndwi_ha', '')}</td><td>{f.get('agua_mndwi_ha', '')}</td></tr>" for f in filas)
    eventos = "".join(f"<li><b>{n}</b> {d[8:10]}/{d[5:7]}: {html.escape(t)}</li>" for d, n, t in EVENTOS)
    periodos = "".join(f"<li>Franja gris: {html.escape(t)}</li>" for _, _, t in PERIODOS)
    nubes = sum(1 for f in omitidas if f.get("motivo") == "nubes")
    bruma = sum(1 for f in omitidas if f.get("motivo") == "bruma")
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Las Pintas desde el espacio (prueba)</title>
<style>
  body {{ font: 15px/1.45 system-ui, sans-serif; margin: 0 auto; max-width: 1100px; padding: 16px; color: #1d1d1b; background: #fbfaf6; }}
  h1 {{ font-size: 24px; margin: 8px 0; }} h2 {{ font-size: 18px; margin-top: 28px; }}
  .nota {{ color: #555; font-size: 13px; }}
  svg {{ width: 100%; height: auto; background: #fff; border: 1px solid #ddd; }}
  .reg {{ stroke: #eee; }} .eje {{ font-size: 11px; fill: #666; }} .num {{ font-size: 11px; fill: #b33; font-weight: 700; }}
  .evento {{ stroke: #b33; stroke-dasharray: 4 3; }} .periodo {{ fill: #000; opacity: .05; }}
  .l-agua, .l-plantas, .l-resto {{ fill: none; stroke-width: 1.5; }}
  .l-agua {{ stroke: #286ebe; }} .p-agua {{ fill: #286ebe; }}
  .l-plantas {{ stroke: #46a03c; }} .p-plantas {{ fill: #46a03c; }}
  .l-resto {{ stroke: #b49660; }} .p-resto {{ fill: #b49660; }}
  .ley span {{ display: inline-block; width: 10px; height: 10px; margin: 0 4px 0 12px; }}
  ul.ev {{ font-size: 13px; color: #444; padding-left: 18px; }}
  figure {{ margin: 18px 0; }} figcaption {{ margin-bottom: 6px; }}
  .tres {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }}
  .tres img {{ width: 100%; image-rendering: pixelated; display: block; }}
  .ancho {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; font-size: 13px; }} td, th {{ border-bottom: 1px solid #ddd; padding: 3px 8px; text-align: right; }}
</style>
</head>
<body>
<h1>Las Pintas desde el espacio <span class="nota">(prueba, no publicada)</span></h1>
<p>Imágenes Sentinel-2 de la Presa de las Pintas (El Salto), del {DESDE[:10]} al {HASTA[:10]}: {len(filas)} fechas,
{len(medidas)} medidas; {nubes} con nubes o sombras sobre la presa o a 200 m de ella y {bruma} con bruma. Cada pixel
mide 10 × 10 m. El contorno amarillo es el de OpenStreetMap ({total:.1f} ha, leído el 8 de diciembre de 2026), no un
dato oficial; la línea blanca separa el lóbulo oeste ({oeste:.1f} ha) del resto.</p>
<p class="nota">Plantas o algas: NDVI &gt; {NDVI_PLANTAS:g} con infrarrojo cercano &gt; {PLANTAS_NIR:g}; no distingue
lirio, tule, pasto o algas, y las plantas flotantes se mueven con el viento. Agua: lo demás que refleja menos de
{AGUA_B11:g} en el infrarrojo de onda corta (banda 11), como el agua abierta, oscura o turbia. Resto: lo que no es ni
lo uno ni lo otro: tierra o lodo expuesto, agua muy somera, orillas mezcladas o plantas ralas. Las columnas SCL, NDWI y
MNDWI de la tabla son otras formas de contar el agua, para comparar. Una imagen no dice cuántos metros cúbicos
de azolve se sacaron, quién hizo qué, ni cómo está la calidad del agua.</p>
<h2>Toda la presa, hectáreas</h2>
<p class="ley nota"><span style="background:#286ebe"></span>agua<span style="background:#46a03c"></span>plantas o algas
<span style="background:#b49660"></span>resto</p>
{grafica(filas, "", 40.0)}
<h2>Lóbulo oeste, hectáreas</h2>
{grafica(filas, "_oeste", 15.0)}
<ul class="ev">{eventos}{periodos}</ul>
<h2>{'Algunas fechas, de la más vieja a la más nueva' if seleccion else 'Cada fecha medida, de la más nueva a la más vieja'}</h2>
<p class="nota">Izquierda: color natural. Centro: infrarrojo (bandas 11, 8 y 4): el agua se ve negra, las plantas verdes y
la tierra o el lodo café o rosa. Derecha: las clases (azul agua, verde plantas o algas, café resto, gris sin dato).</p>
{''.join(tarjetas)}
<h2>Todas las fechas</h2>
<div class="ancho"><table><tr><th>fecha</th><th>nubes en presa y anillo %</th><th>azul mediano</th><th>omitida por</th><th>agua ha</th>
<th>plantas ha</th><th>resto ha</th><th>agua oeste ha</th><th>resto oeste ha</th><th>agua SCL ha</th><th>agua NDWI ha</th><th>agua MNDWI ha</th></tr>
{filas_tabla}</table></div>
<p class="nota">Contains modified Copernicus Sentinel data {'–'.join(anios[::max(1, len(anios) - 1)])}. Contorno de la
presa © <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a> (ODbL). Imágenes leídas de Earth Search (Element 84, AWS), colección {COLECCION}.</p>
</body>
</html>
"""


def sensibilidad():
    """Medians by period of water and «neither» for nine thresholds, from the cache (README's table)."""
    escenas = {e["id"]: e for e in json.load(open(os.path.join(CACHE, "escenas.json")))}
    filas = [f for f in csv.DictReader(open(os.path.join(AQUI, "medidas.csv"))) if f["img"]]
    z = Zonas()
    datos = []
    for f in filas:
        e = escenas[f["escena"]]
        r = {b: reflectancia(e, b) for b in ("B04", "B08", "B11")}
        with np.errstate(divide="ignore", invalid="ignore"):
            ndvi = (r["B08"] - r["B04"]) / (r["B08"] + r["B04"])
        datos.append((f["fecha"], z.presa & ~np.isin(ventana(e, "SCL"), MALAS), r, ndvi))
    periodos = [("2026-03-22", "2026-05-31", "mar–may"), ("2026-06-01", "2026-10-05", "jun–ago"),
                ("2026-10-06", "2026-12-31", "oct–dic")]
    print("B11 NDVI | per period: whole-dam water, west water, west neither (median ha)")
    for b11 in (0.08, 0.10, 0.12):
        for nd in (0.3, 0.4, 0.5):
            partes = []
            for a, b, nombre in periodos:
                w, wo, ro = [], [], []
                for fecha, validos, r, ndvi in datos:
                    if a <= fecha <= b:
                        pl = validos & (ndvi > nd) & (r["B08"] > PLANTAS_NIR)
                        agua = validos & ~pl & (r["B11"] < b11)
                        w.append(agua.sum() * HA)
                        wo.append((agua & z.oeste).sum() * HA)
                        ro.append((validos & ~pl & ~agua & z.oeste).sum() * HA)
                partes.append(f"{nombre} {np.median(w):.1f} {np.median(wo):.1f} {np.median(ro):.1f}")
            print(f"{b11:.2f} {nd:.1f} | " + " | ".join(partes))


def main():
    if "--sensibilidad" in sys.argv:
        return sensibilidad()
    ruta_escenas = os.path.join(CACHE, "escenas.json")
    if "--hoja" in sys.argv and os.path.exists(ruta_escenas):
        escenas = json.load(open(ruta_escenas))
    else:
        escenas = buscar()
        os.makedirs(CACHE, exist_ok=True)
        json.dump(escenas, open(ruta_escenas, "w"), indent=1)
    z = Zonas()
    with ThreadPoolExecutor(6) as ex:  # fetch the cloud mask of every scene first
        list(ex.map(lambda e: ventana(e, "SCL"), escenas))
    with ThreadPoolExecutor(6) as ex:
        filas = list(ex.map(lambda e: medir(e, z), escenas))
    # Two scenes of one overpass on the same day: keep a measured one, else the clearer (the first on a tie).
    porfecha = {}
    for f in filas:
        prev = porfecha.get(f["fecha"])
        if prev is None or (f.get("img") and not prev.get("img")) or (
                bool(f.get("img")) == bool(prev.get("img")) and f["nubes_presa_pct"] < prev["nubes_presa_pct"]):
            porfecha[f["fecha"]] = f
    filas = [porfecha[k] for k in sorted(porfecha)]
    usadas = {f"{f['img']}_{n}.png" for f in filas if f.get("img") for n in ("color", "infra", "clases")}
    for nombre in os.listdir(IMG) if os.path.isdir(IMG) else []:
        if nombre not in usadas:
            os.remove(os.path.join(IMG, nombre))
    with open(os.path.join(AQUI, "medidas.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for fila in filas:
            w.writerow(fila)
    with open(os.path.join(AQUI, "hoja.html"), "w") as f:
        f.write(hoja(filas, z))
    with open(os.path.join(AQUI, "resumen.html"), "w") as f:
        f.write(hoja(filas, z, RESUMEN))
    medidas = [f for f in filas if f.get("img")]
    print(f"{len(escenas)} scenes, {len(filas)} dates, {len(medidas)} measured, "
          f"{sum(1 for f in filas if f.get('motivo') == 'nubes')} cloudy, "
          f"{sum(1 for f in filas if f.get('motivo') == 'bruma')} hazy; dam {int(z.presa.sum())} px, "
          f"west lobe {int(z.oeste.sum())} px")


if __name__ == "__main__":
    main()
