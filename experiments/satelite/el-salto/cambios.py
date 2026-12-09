#!/usr/bin/env python3
"""El Salto desde el espacio: land that stopped being water or green, 2017–2026, and the sludge lots of Oct 2026
(8 Dec 2026, a test for Un Salto de Vida's places; not deployed).

  python3 -I experiments/satelite/el-salto/cambios.py           # every area: yearly rainy-season composites
  python3 -I experiments/satelite/el-salto/cambios.py --lodos   # the lots: before and after 21 Oct 2026

Reads Sentinel-2 L2A windows from Element 84's Earth Search (Collection 1, the older collection on the dates it lacks;
the scene list is ../las-pintas/cache/escenas-historia.json, written by ../las-pintas/historia.py: same tile).
For each year, the clear dates from 15 Aug to 30 Nov (the rainy season and just after, when land that is not paved,
built or filled turns green): a pixel is «agua» if it was water on half the dates, «verde» if its NDVI passed 0.5 on
any date, «sin verde» if it never passed 0.3 and was water on under 20% of the dates. «Perdido»: water or green in both 2017 and 2018,
without green in both 2025 and 2026. README.md says what this can and cannot say.
"""
import csv
import json
import os
import shutil
import site
import subprocess
import sys
import warnings
from concurrent.futures import ThreadPoolExecutor

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(AQUI, "cache")
IMG = os.path.join(AQUI, "img")
PINTAS = os.path.join(AQUI, "..", "las-pintas")
ESCENAS = os.path.join(PINTAS, "cache", "escenas-historia.json")
EPSG = 32613
# Windows in UTM metres, aligned to the 20 m grid. OSM ids, read 8 Dec 2026: relation 2127368 «Represa El Ahogado»,
# way 171058366 (PTAR El Ahogado), way 837973354 «Relleno Sanitario Los Laureles», way 29558457 «Presa de las Pintas».
AREAS = {
    "ahogado": ("Represa El Ahogado y su humedal", (677800, 2267500, 683000, 2273120)),
    "laureles": ("Relleno Sanitario Los Laureles", (688900, 2271180, 691620, 2274100)),
    "lodos": ("De la presa Las Pintas a Santa Cruz del Valle", (672020, 2271000, 677180, 2277920)),
}
CONTORNOS = {"ahogado": "ahogado.geojson", "laureles": "laureles.geojson",
             "lodos": os.path.join("..", "las-pintas", "presa.geojson")}
BANDAS = ["B02", "B03", "B04", "B08", "B11"]
MALAS = [0, 1, 3, 8, 9, 10, 11]
MAX_MALAS = 20.0  # % of the window flagged by SCL; above this a date is skipped (flagged pixels are masked one by one)
BRUMA_MAX = 0.13
AGUA_B11, NDVI_VERDE, NDVI_SIN = 0.10, 0.5, 0.3
TEMPORADA = ("08-15", "11-30")
ANIOS = list(range(2017, 2027))
HA = 0.01
# Named places, for the lodos crops: each from the news the README cites, located in OSM (8 Dec 2026).
LUGARES = [
    ("Calle Prisciliano Sánchez, cerca de Quintas del Valle (OSM ways 901879217 y 1081265309)", 20.5505, -103.3213),
    ("Parada «Quintas del Valle», Santa Cruz del Valle (OSM node 9854544189)", 20.5390, -103.3259),
    ("Santa Cruz del Valle (OSM node 1946143956)", 20.5468, -103.3357),
    ("La Huizachera, Tlaquepaque (OSM node 4678649241)", 20.5634, -103.3305),
    # El Informador (31 Oct) names «la colonia Insurgentes, en los límites de Tlaquepaque y El Salto»; OSM has no such
    # colonia, only this street in Las Pintitas (way 155044870, via Nominatim): a guess, not the place itself.
    ("Calle Insurgentes, Las Pintitas, El Salto (OSM way 155044870)", 20.5584, -103.3084),
]


def gdal(nombre):
    ruta = shutil.which(nombre) or os.path.join("/Applications/Postgres.app/Contents/Versions/latest/bin", nombre)
    if not os.path.exists(ruta):
        sys.exit(f"{nombre} not found: install GDAL or Postgres.app")
    return ruta


ENV = dict(os.environ, GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
           GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_RETRY_DELAY="2")


def correr(args):
    r = subprocess.run(args, env=ENV, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(args[:2])}… failed:\n{r.stderr.strip()}")
    return r.stdout


def forma(area):
    x0, y0, x1, y1 = AREAS[area][1]
    return (y1 - y0) // 10, (x1 - x0) // 10


def leer_pnm(ruta):
    with open(ruta, "rb") as f:
        datos = f.read()
    campos, pos = [], 0
    while len(campos) < 4:  # P5, width, height, maxval
        while datos[pos:pos + 1].isspace():
            pos += 1
        fin = pos
        while not datos[fin:fin + 1].isspace():
            fin += 1
        campos.append(datos[pos:fin])
        pos = fin
    ancho, alto, tope = int(campos[1]), int(campos[2]), int(campos[3])
    return np.frombuffer(datos, dtype=">u2" if tope > 255 else np.uint8, offset=pos + 1).reshape(alto, ancho)


def ventana(escena, banda, area):
    """One band over an area's window, 10 m pixels, cached as a PNM file (GDAL's raw drivers fail here)."""
    x0, y0, x1, y1 = AREAS[area][1]
    carpeta = os.path.join(CACHE, area, escena["id"])
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, banda + ".pnm")
    if not os.path.exists(ruta):
        tmp = os.path.join(carpeta, banda + ".part.pnm")
        correr([gdal("gdal_translate"), "-q", "-projwin", str(x0), str(y1), str(x1), str(y0), "-tr", "10", "10",
                "-r", "bilinear" if banda == "B11" else "nearest", "-ot", "Byte" if banda == "SCL" else "UInt16",
                "-of", "PNM", "/vsicurl/" + escena["bandas"][banda]["href"], tmp])
        os.replace(tmp, ruta)
        if os.path.exists(tmp + ".aux.xml"):
            os.remove(tmp + ".aux.xml")
    a = leer_pnm(ruta)
    if a.shape != forma(area):
        raise RuntimeError(f"{ruta}: {a.shape}, expected {forma(area)}")
    return a


def reflectancia(escena, banda, area):
    b = escena["bandas"][banda]
    dn = ventana(escena, banda, area).astype(float)
    offset = b["offset"]
    if offset is None:  # an old-collection item cached before 8 Dec 2026: see medir.CON_DESFASE
        if PINTAS not in sys.path:
            sys.path.insert(0, PINTAS)
        import medir
        offset = medir.desfase(escena, lambda x: medir.ventana(escena, x))
    r = dn * b["escala"] + offset
    r[dn == 0] = np.nan
    return r


def escenas():
    todas = [e for e in json.load(open(ESCENAS)) if all(b["href"].startswith("https://") for b in e["bandas"].values())]
    c1 = {e["fecha"][:10] for e in todas if e["coleccion"] == "c1"}
    elegidas, vistas = [], set()
    for e in sorted(todas, key=lambda e: (e["fecha"][:10], e["coleccion"] != "c1")):
        if (e["coleccion"] == "c1" or e["fecha"][:10] not in c1) and e["fecha"][:10] not in vistas:
            vistas.add(e["fecha"][:10])
            elegidas.append(e)
    return elegidas


def despejadas(lista, area):
    """The dates on which the window is clear: SCL flags under MAX_MALAS %, no haze."""
    with ThreadPoolExecutor(6) as ex:
        scls = list(ex.map(lambda e: ventana(e, "SCL", area), lista))
    claras = []
    for e, scl in zip(lista, scls):
        if 100 * np.isin(scl, MALAS).mean() <= MAX_MALAS:
            claras.append((e, scl))
    with ThreadPoolExecutor(6) as ex:
        azules = list(ex.map(lambda p: np.nanmedian(reflectancia(p[0], "B02", area)), claras))
    return [(e, scl) for (e, scl), az in zip(claras, azules) if az <= BRUMA_MAX]


def leer(e, area):
    return {b: reflectancia(e, b, area) for b in BANDAS}


def compuesto(fechas, area):
    """Per pixel over the dates: highest NDVI, share of dates as water, median colour, number of valid dates."""
    if not fechas:
        vacio = np.full(forma(area), np.nan)
        return {"ndvi_max": vacio, "agua_frac": vacio, "color": np.dstack([vacio] * 3), "n": np.zeros(forma(area), int)}
    with ThreadPoolExecutor(6) as ex:
        datos = list(ex.map(lambda p: (leer(p[0], area), p[1]), fechas))
    ndvi, agua, rgb = [], [], []
    for r, scl in datos:
        malo = np.isin(scl, MALAS)
        with np.errstate(divide="ignore", invalid="ignore"):
            n = (r["B08"] - r["B04"]) / (r["B08"] + r["B04"])
        n[malo] = np.nan
        w = ((r["B11"] < AGUA_B11) & ~(n > 0.4)).astype(float)
        w[malo | np.isnan(r["B11"])] = np.nan
        ndvi.append(n)
        agua.append(w)
        c = np.dstack([r["B04"], r["B03"], r["B02"]])
        c[malo] = np.nan
        rgb.append(c)
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")  # all-NaN pixels: no valid date
        return {"ndvi_max": np.nanmax(np.stack(ndvi), 0), "agua_frac": np.nanmean(np.stack(agua), 0),
                "color": np.nanmedian(np.stack(rgb), 0), "n": np.sum(~np.isnan(np.stack(ndvi)), 0)}


def clases(c):
    k = np.zeros(c["ndvi_max"].shape, dtype=np.uint8)  # 0 sin dato
    k[c["n"] > 0] = 3  # mezcla
    k[(c["n"] > 0) & (c["ndvi_max"] < NDVI_SIN) & (c["agua_frac"] < 0.2)] = 4  # sin verde
    k[c["ndvi_max"] > NDVI_VERDE] = 2  # verde
    k[c["agua_frac"] >= 0.5] = 1  # agua
    return k


def png(rgb, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    ppm = ruta[:-4] + ".ppm"
    with open(ppm, "wb") as f:
        f.write(f"P6 {rgb.shape[1]} {rgb.shape[0]} 255\n".encode())
        f.write(np.ascontiguousarray(np.clip(np.nan_to_num(rgb), 0, 255), dtype=np.uint8).tobytes())
    correr([gdal("gdal_translate"), "-q", "-of", "PNG", ppm, ruta])
    os.remove(ppm)
    if os.path.exists(ruta + ".aux.xml"):
        os.remove(ruta + ".aux.xml")


def estirar(a, hasta=0.25):
    return np.clip(255 * (np.clip(np.nan_to_num(a), 0, hasta) / hasta) ** (1 / 1.6), 0, 255)


COLORES = {0: (120, 120, 120), 1: (40, 110, 190), 2: (70, 160, 60), 3: (215, 205, 170), 4: (150, 70, 60)}


def pintar_clases(k):
    out = np.zeros(k.shape + (3,))
    for v, col in COLORES.items():
        out[k == v] = col
    return out


def mascara_osm(area, nombre):
    """An OSM outline (presa.geojson-style file beside this script) burnt onto the area's grid, if present."""
    gj = os.path.join(AQUI, nombre)
    if not os.path.exists(gj):
        return None
    x0, y0, x1, y1 = AREAS[area][1]
    base = os.path.basename(nombre)
    tmp = os.path.join(CACHE, area, base + ".pnm")
    utm = os.path.join(CACHE, area, base + ".utm.geojson")
    for p in (tmp, utm):
        if os.path.exists(p):
            os.remove(p)
    correr([gdal("ogr2ogr"), "-t_srs", f"EPSG:{EPSG}", "-f", "GeoJSON", utm, gj])
    correr([gdal("gdal_rasterize"), "-q", "-burn", "1", "-te", str(x0), str(y0), str(x1), str(y1), "-tr", "10", "10",
            "-ot", "Byte", "-init", "0", "-of", "GTiff", utm, tmp + ".tif"])
    correr([gdal("gdal_translate"), "-q", "-of", "PNM", tmp + ".tif", tmp])
    return leer_pnm(tmp) > 0


def anual():
    lista = escenas()
    filas, cambios = [], []
    for area in ("ahogado", "laureles", "lodos"):
        por_anio = {}
        for anio in ANIOS:
            sel = [e for e in lista if f"{anio}-{TEMPORADA[0]}" <= e["fecha"][:10] <= f"{anio}-{TEMPORADA[1]}"]
            fechas = despejadas(sel, area)
            c = compuesto(fechas, area)
            k = clases(c)
            por_anio[anio] = k
            png(np.dstack([estirar(c["color"][..., i]) for i in range(3)]), os.path.join(IMG, area, f"{anio}_color.png"))
            png(pintar_clases(k), os.path.join(IMG, area, f"{anio}_clases.png"))
            fila = {"area": area, "anio": anio, "fechas": len(fechas),
                    "primera": fechas[0][0]["fecha"][:10] if fechas else "",
                    "ultima": fechas[-1][0]["fecha"][:10] if fechas else ""}
            for v, nombre in ((1, "agua"), (2, "verde"), (3, "mezcla"), (4, "sin_verde"), (0, "sin_dato")):
                fila[nombre + "_ha"] = round((k == v).sum() * HA, 1)
            filas.append(fila)
            print(area, anio, len(fechas), "dates", flush=True)
        antes = np.isin(por_anio[2017], (1, 2)) & np.isin(por_anio[2018], (1, 2))
        despues = (por_anio[2025] == 4) & (por_anio[2026] == 4)
        perdido = antes & despues
        ganado = (por_anio[2017] == 4) & (por_anio[2018] == 4) & np.isin(por_anio[2025], (1, 2)) & np.isin(por_anio[2026], (1, 2))
        base = np.array(png_color_2026(area))
        marca = base * 0.55
        marca[perdido] = (230, 40, 40)
        marca[ganado] = (40, 200, 230)
        png(marca, os.path.join(IMG, area, "perdido.png"))
        np.save(os.path.join(CACHE, area, "perdido.npy"), perdido)
        dentro = mascara_osm(area, CONTORNOS[area])
        cambios.append({"area": area, "contorno_ha": round(dentro.sum() * HA, 1),
                        "perdido_ha": round(perdido.sum() * HA, 1), "perdido_dentro_ha": round((perdido & dentro).sum() * HA, 1),
                        "ganado_ha": round(ganado.sum() * HA, 1), "ganado_dentro_ha": round((ganado & dentro).sum() * HA, 1)})
    with open(os.path.join(AQUI, "anual.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["area", "anio", "fechas", "primera", "ultima", "agua_ha", "verde_ha",
                                          "mezcla_ha", "sin_verde_ha", "sin_dato_ha"])
        w.writeheader()
        w.writerows(filas)
    with open(os.path.join(AQUI, "perdido.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cambios[0]))
        w.writeheader()
        w.writerows(cambios)


_color_2026 = {}


def png_color_2026(area):
    """The 2026 composite's colour, stretched, for the change map's background."""
    if area not in _color_2026:
        lista = [e for e in escenas() if f"2026-{TEMPORADA[0]}" <= e["fecha"][:10] <= f"2026-{TEMPORADA[1]}"]
        c = compuesto(despejadas(lista, area), area)
        _color_2026[area] = np.dstack([estirar(c["color"][..., i]) for i in range(3)])
    return _color_2026[area]


def a_pixel(area, lat, lon):
    x0, y0, x1, y1 = AREAS[area][1]
    r = subprocess.run([gdal("gdaltransform"), "-s_srs", "EPSG:4326", "-t_srs", f"EPSG:{EPSG}", "-output_xy"],
                       input=f"{lon} {lat}\n", env=ENV, capture_output=True, text=True, check=True)
    x, y = map(float, r.stdout.split())
    return int((y1 - y) // 10), int((x - x0) // 10)


def lodos():
    """Every clear date over the lots from 1 Sep to 8 Dec, in 2025 and 2026: crops around each named place, and the
    pixels whose NDVI fell from September–mid-October to November–December in 2026 but not in 2025."""
    area = "lodos"
    lista = escenas()
    filas, cambios = [], {}
    for anio in (2025, 2026):
        antes = despejadas([e for e in lista if f"{anio}-09-01" <= e["fecha"][:10] <= f"{anio}-10-20"], area)
        despues = despejadas([e for e in lista if f"{anio}-11-01" <= e["fecha"][:10] <= f"{anio}-12-08"], area)
        ca, cd = compuesto(antes, area), compuesto(despues, area)
        with np.errstate(invalid="ignore"):
            cambios[anio] = ca["ndvi_max"] - cd["ndvi_max"]
        for nombre, sel in (("antes", antes), ("despues", despues)):
            filas.append({"anio": anio, "tramo": nombre, "fechas": " ".join(e["fecha"][:10] for e, _ in sel)})
        for e, _ in antes[-1:] + despues:
            r = leer(e, area)
            png(np.dstack([estirar(r[b]) for b in ("B04", "B03", "B02")]),
                os.path.join(IMG, area, "fechas", f"{e['fecha'][:10]}_color.png"))
    with np.errstate(invalid="ignore"):
        nuevo = (cambios[2026] > 0.3) & ~(cambios[2025] > 0.15)
    marca = png_color_2026(area) * 0.55
    marca[nuevo] = (230, 40, 40)
    png(marca, os.path.join(IMG, area, "caida_ndvi_2026.png"))
    lugares = []
    for nombre, lat, lon in LUGARES:
        f, c = a_pixel(area, lat, lon)
        # «500m»: half the side of the 1 km square centred on the place, not a circle.
        lugares.append({"lugar": nombre, "lat": lat, "lon": lon, "fila": f, "columna": c,
                        "caida_ha_500m": round(nuevo[max(0, f - 50):f + 50, max(0, c - 50):c + 50].sum() * HA, 1)})
    with open(os.path.join(AQUI, "lodos.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["anio", "tramo", "fechas"])
        w.writeheader()
        w.writerows(filas)
    with open(os.path.join(AQUI, "lodos-lugares.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["lugar", "lat", "lon", "fila", "columna", "caida_ha_500m"])
        w.writeheader()
        w.writerows(lugares)
    print("new NDVI fall 2026, not 2025:", round(nuevo.sum() * HA, 1), "ha in the window")


if __name__ == "__main__":
    lodos() if "--lodos" in sys.argv else anual()
