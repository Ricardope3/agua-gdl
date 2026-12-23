"""Sentinel-1 radar over the Presa de las Pintas, for the dates clouds hide from Sentinel-2.

Radar sees through clouds. Open calm water reflects the pulse away and reads dark; a mat of floating plants
scatters it back and reads bright, mostly in the cross-polarised band (VH). The images are Microsoft Planetary
Computer's sentinel-1-rtc (terrain-corrected gamma nought, 10 m, UTM 13N like Sentinel-2), read with the
anonymous token the Planetary Computer issues; nothing is downloaded but the dam's window.

Thresholds are not taken from papers: --calibrar sets the radar dates beside the Sentinel-2 dates of
historia.csv (two days apart at most) and prints what VH reads over known open water and known plant cover.

    python3 -I radar.py                 # every pass since 2019 -> radar.csv (cached in cache/radar/)
    python3 -I radar.py --calibrar      # radar beside historia.csv's clear Sentinel-2 dates
    python3 -I radar.py --hoja DESDE HASTA   # radar-hoja.html: the VH image of each pass in the period

Contains modified Copernicus Sentinel data processed by Microsoft (sentinel-1-rtc).
"""
import csv
import json
import os
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medir as m  # noqa: E402

np = m.np
m.ENV["CPL_VSIL_CURL_ALLOWED_EXTENSIONS"] = ".tif,.tiff"  # the radar files end in .tiff

STAC = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
TOKEN = "https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel-1-rtc"
COLECCION = "sentinel-1-rtc"
DESDE, HASTA = "2019-01-01T00:00:00Z", "2026-12-21T23:59:59Z"
CACHE = os.path.join(m.CACHE, "radar")
SALIDA = os.path.join(m.AQUI, "radar.csv")
HOJA = os.path.join(m.AQUI, "radar-hoja.html")
IMG = os.path.join(m.AQUI, "img-radar")
ADENTRO = 2  # pixels kept off the shore: the outline's edge mixes bank and water in the radar's speckle
OSCURO_DB = -20.0  # VH below this counts as dark; --calibrar says how well it splits water from plants
GDL = ZoneInfo("America/Mexico_City")  # Guadalajara keeps central time
CAMPOS = ["fecha", "hora_utc", "escena", "plataforma", "orbita", "vh_db_mediana", "vv_db_mediana", "oscuro_pct",
          "vh_db_oeste", "oscuro_oeste_pct", "pixeles"]


def pedir(url, cuerpo=None):
    req = urllib.request.Request(url, data=json.dumps(cuerpo).encode() if cuerpo else None, headers={
        "Content-Type": "application/json", "User-Agent": "aguagdl-satelite"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def buscar(desde=DESDE, hasta=HASTA):
    cuerpo = {"collections": [COLECCION], "bbox": m.BUSQUEDA, "datetime": f"{desde}/{hasta}", "limit": 500}
    escenas, url = [], STAC
    while cuerpo:
        d = pedir(url, cuerpo)
        for it in d["features"]:
            p = it["properties"]
            # Most 2026 items give «proj:code» ("EPSG:32613") instead of «proj:epsg»; until 21 Dec 2026 they were dropped.
            if str(p.get("proj:code") or p.get("proj:epsg")).split(":")[-1] != str(m.EPSG):
                continue  # another UTM zone's copy of the same pass
            escenas.append({"id": it["id"], "fecha": p["datetime"], "plataforma": p.get("platform", "").lower(),
                            "orbita": p.get("sat:relative_orbit"),
                            "bandas": {b: it["assets"][b]["href"] for b in ("vh", "vv")}})
        nxt = [l for l in d.get("links", []) if l.get("rel") == "next"]
        url, cuerpo = (nxt[0]["href"], nxt[0].get("body")) if nxt else (None, None)
    escenas.sort(key=lambda e: e["fecha"])
    return escenas


def ventana(escena, banda, token):
    """Linear gamma nought over medir.py's window, cached as an ASCII grid; NaN where there is no data."""
    carpeta = os.path.join(CACHE, escena["id"])
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, banda + ".asc")
    if not os.path.exists(ruta):
        tmp = ruta + ".part"
        # Some passes sit 5 m off Sentinel-2's grid: resample onto it (bilinear is exact where they align).
        m.correr([m.gdal("gdal_translate"), "-q", "-projwin", str(m.XMIN), str(m.YMAX), str(m.XMAX), str(m.YMIN),
                  "-tr", "10", "10", "-r", "bilinear", "-of", "AAIGrid", "/vsicurl/" + escena["bandas"][banda] + "?" + token, tmp])
        os.replace(tmp, ruta)
        if os.path.exists(tmp + ".aux.xml"):
            os.remove(tmp + ".aux.xml")
    a = m.leer_asc(ruta)
    a[(a <= 0) | (a == -32768)] = np.nan
    return a


def db(a):
    with np.errstate(divide="ignore", invalid="ignore"):
        return 10 * np.log10(a)


class Adentro:
    def __init__(self, z):
        fuera = m.crecer(~z.presa, ADENTRO)  # the shore band, grown into the dam
        self.presa = z.presa & ~fuera
        self.oeste = z.oeste & ~fuera


def dia(escena):
    """Guadalajara's date of the pass. Orbits 49 and 151 pass about 01:00 UTC, the evening before."""
    utc = datetime.strptime(escena["fecha"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    return {"fecha": utc.astimezone(GDL).date().isoformat(), "hora_utc": escena["fecha"][11:16]}


def medir_paso(escena, zona, token):
    vh, vv = db(ventana(escena, "vh", token)), db(ventana(escena, "vv", token))
    fila = {**dia(escena), "escena": escena["id"], "plataforma": escena["plataforma"], "orbita": escena["orbita"]}
    for sufijo, mask in (("", zona.presa), ("_oeste", zona.oeste)):
        v = vh[mask & np.isfinite(vh)]
        if sufijo == "":
            fila["pixeles"] = int(v.size)
            fila["vv_db_mediana"] = round(float(np.nanmedian(vv[mask])), 2) if v.size else ""
            fila["vh_db_mediana"] = round(float(np.median(v)), 2) if v.size else ""
            fila["oscuro_pct"] = round(100 * float((v < OSCURO_DB).mean()), 1) if v.size else ""
        else:
            fila["vh_db_oeste"] = round(float(np.median(v)), 2) if v.size else ""
            fila["oscuro_oeste_pct"] = round(100 * float((v < OSCURO_DB).mean()), 1) if v.size else ""
    return fila


_vigente = {"token": None, "vence": 0.0, "pedido": 0.0}
_candado = threading.Lock()


def token():
    """The anonymous SAS token, asked for again five minutes before its «msft:expiry». It can come with as little
    as 12 minutes left (8 Dec), and an expired one fails mid-read («Cannot read offset/size for strile»): that lost
    the last 23 passes of a run that took hours."""
    with _candado:
        ahora = time.time()
        if _vigente["token"] is None or (ahora > _vigente["vence"] - 300 and ahora - _vigente["pedido"] > 30):
            r = pedir(TOKEN)
            _vigente["pedido"] = ahora
            vence = datetime.strptime(r["msft:expiry"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            _vigente["token"], _vigente["vence"] = r["token"], vence.timestamp()
        return _vigente["token"]


def serie():
    z = m.Zonas()
    zona = Adentro(z)
    escenas = buscar()
    # One pass can be listed twice (two slices of the same datatake): keep the first per date and orbit.
    vistas, unicas = set(), []
    for e in escenas:
        clave = (dia(e)["fecha"], e["orbita"])
        if clave not in vistas:
            vistas.add(clave)
            unicas.append(e)
    print(f"{len(escenas)} items, {len(unicas)} passes; dam {int(zona.presa.sum())} px inside the shore band")
    def uno(e):
        t = ""
        try:
            t = token()
            return medir_paso(e, zona, t)
        except Exception as ex:  # a pass that fails to read is listed, not fatal
            texto = str(ex).replace(t, "<token>") if t else str(ex)
            return {**dia(e), "escena": e["id"], "plataforma": e["plataforma"], "orbita": e["orbita"],
                    "pixeles": "error: " + texto[-120:]}

    with ThreadPoolExecutor(6) as ex:
        filas = list(ex.map(uno, unicas))
    with open(SALIDA, "w", newline="") as f:
        w = csv.DictWriter(f, CAMPOS)
        w.writeheader()
        w.writerows(filas)
    errores = sum(1 for f in filas if str(f.get("pixeles", "")).startswith("error"))
    print(f"{SALIDA}: {len(filas)} passes, {errores} failed to read")


def calibrar():
    radar = [f for f in csv.DictReader(open(SALIDA)) if f["vh_db_mediana"] not in ("", None)]
    optico = [f for f in csv.DictReader(open(os.path.join(m.AQUI, "historia.csv"))) if f.get("agua_ha")]
    total = 34.8

    def dia(s):
        return date.fromisoformat(s)

    pares = []
    for r in radar:
        cerca = [o for o in optico if abs((dia(o["fecha"]) - dia(r["fecha"])).days) <= 2]
        if not cerca:
            continue
        o = min(cerca, key=lambda o: abs((dia(o["fecha"]) - dia(r["fecha"])).days))
        pares.append((r, o))
    grupos = {"agua > 90%": [], "plantas > 90%": [], "resto > 50%": [], "mezcla": []}
    for r, o in pares:
        a, p, s = (float(o[k]) / total for k in ("agua_ha", "plantas_ha", "resto_ha"))
        g = "agua > 90%" if a > .9 else "plantas > 90%" if p > .9 else "resto > 50%" if s > .5 else "mezcla"
        grupos[g].append((r, o))
    print(f"{len(pares)} radar passes within 2 days of a clear Sentinel-2 date")
    for g, lista in grupos.items():
        if not lista:
            continue
        vh = np.array([float(r["vh_db_mediana"]) for r, _ in lista])
        osc = np.array([float(r["oscuro_pct"]) for r, _ in lista])
        print(f"{g:14} n={len(lista):3}  VH median dB: min {vh.min():6.1f} p10 {np.percentile(vh, 10):6.1f} "
              f"median {np.median(vh):6.1f} p90 {np.percentile(vh, 90):6.1f} max {vh.max():6.1f}   "
              f"dark%: median {np.median(osc):5.1f} min {osc.min():5.1f} max {osc.max():5.1f}")
    # Pixel-share check: optical water share against radar dark share, every pair.
    a = np.array([float(o["agua_ha"]) / total * 100 for _, o in pares])
    d = np.array([float(r["oscuro_pct"]) for r, _ in pares])
    print(f"water% (optical) vs dark% (radar): correlation {np.corrcoef(a, d)[0, 1]:.2f}, "
          f"median |diff| {np.median(np.abs(a - d)):.1f} points, max {np.abs(a - d).max():.1f}")
    with open(os.path.join(m.AQUI, "radar-calibracion.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fecha_radar", "fecha_optica", "vh_db_mediana", "oscuro_pct", "agua_pct", "plantas_pct",
                    "resto_pct"])
        for r, o in pares:
            w.writerow([r["fecha"], o["fecha"], r["vh_db_mediana"], r["oscuro_pct"]] +
                       [round(float(o[k]) / total * 100, 1) for k in ("agua_ha", "plantas_ha", "resto_ha")])


def hoja(desde, hasta):
    z = m.Zonas()
    m.IMG = IMG  # medir.png writes there
    filas = [f for f in csv.DictReader(open(SALIDA)) if desde <= f["fecha"] <= hasta and f["vh_db_mediana"]]
    # Local dates run up to a day behind UTC: search a day either side.
    d0, d1 = date.fromisoformat(desde).toordinal() - 1, date.fromisoformat(hasta).toordinal() + 1
    escenas = {e["id"]: e for e in buscar(date.fromordinal(d0).isoformat() + "T00:00:00Z",
                                          date.fromordinal(d1).isoformat() + "T23:59:59Z")}
    r0, r1, c0, c1 = m.RECORTE
    tarjetas = []
    for f in filas:
        e = escenas.get(f["escena"])
        if not e:
            continue
        t = token()
        try:
            vh = db(ventana(e, "vh", t))[r0:r1, c0:c1]
        except Exception as ex:  # never let a URL with the token reach the terminal
            print(f["fecha"], f["orbita"], "failed:", str(ex).replace(t, "<token>")[-200:])
            continue
        gris = np.clip((vh + 28) / 20, 0, 1)  # -28 dB black, -8 dB white
        gris = np.nan_to_num(gris)
        rgb = np.stack([gris] * 3, -1)
        linea = z.linea[r0:r1, c0:c1]
        rgb[linea] = [1, 0.85, 0]
        nombre = f"{f['fecha']}-{f['orbita']}"
        m.png((rgb * 255).astype(np.uint8), nombre)
        tarjetas.append(f"<figure><img src='img-radar/{nombre}.png'><figcaption>{f['fecha']} · órbita {f['orbita']}"
                        f"<br>VH {f['vh_db_mediana']} dB · oscuro {f['oscuro_pct']}%</figcaption></figure>")
    with open(HOJA, "w") as h:
        h.write("<!doctype html><meta charset=utf-8><title>Radar, Presa de las Pintas</title><style>"
                "body{font:14px system-ui;margin:16px;background:#111;color:#eee}figure{display:inline-block;"
                "margin:6px}img{width:244px;image-rendering:pixelated}</style>"
                f"<h1>Sentinel-1 VH, {desde} a {hasta}</h1><p>Negro: −28 dB (agua abierta y calma). "
                "Blanco: −8 dB (plantas, orillas, edificios). Línea amarilla: contorno de OSM.</p>"
                + "".join(tarjetas) + "<p>Contains modified Copernicus Sentinel data processed by Microsoft "
                "(sentinel-1-rtc). Contorno © colaboradores de OpenStreetMap (ODbL).</p>")
    print(f"{HOJA}: {len(tarjetas)} passes")


def main():
    os.makedirs(CACHE, exist_ok=True)
    if "--calibrar" in sys.argv:
        return calibrar()
    if "--hoja" in sys.argv:
        i = sys.argv.index("--hoja")
        return hoja(sys.argv[i + 1], sys.argv[i + 2])
    return serie()


if __name__ == "__main__":
    main()
