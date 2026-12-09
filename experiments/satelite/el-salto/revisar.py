#!/usr/bin/env python3
"""Checks on cambios.py's results (8 Dec 2026), all from the cached windows:

  python3 -I experiments/satelite/el-salto/revisar.py --orilla    # fill along Las Pintas' shore: orilla.csv
  python3 -I experiments/satelite/el-salto/revisar.py --manchas   # the lots' NDVI-drop clusters over time: lodos-manchas.csv
  python3 -I experiments/satelite/el-salto/revisar.py --brillo    # bare ground that darkened or brightened: brillo.csv
  python3 -I experiments/satelite/el-salto/revisar.py --secas     # the shore again, dry seasons from Jan 2017: orilla-secas.csv
  python3 -I experiments/satelite/el-salto/revisar.py --serie LAT LON   # one place's NDVI and colour, date by date

--orilla: patches within 300 m of the dam's OSM outline that were water or green in 2017 and 2018 and without green in
2025 and 2026 (the CEDHJ's «rellenos … dentro del vaso regulador»), and how much of the ring was water in 2017–18.
--manchas: the pixels cambios.py --lodos flags (NDVI fell from Sep–20 Oct to Nov–8 Dec in 2026, not in 2025), grouped
into 8-connected clusters; for the ten largest, median NDVI by season from Aug 2025, to tell a harvest from a new lot.
--brillo: sludge dumped on bare ground would not change NDVI, so this compares brightness instead: pixels bare in both
windows (Sep–20 Oct and 1–27 Nov, the same days both years), whose change in 2026 falls outside 2025's 1st–99th
percentile once each year's median shift is removed.
--secas: the CEDHJ (Recommendation 10/2026) dates the first fill of the dam's basin to June 2017, before the first rainy
season --orilla can use. This uses January–March instead, from 2017 (dates with under 5% of the dam flagged, no haze),
on medir.py's window and outline, and prints the north-bank patch beside the canal inlet date by date.
--serie: the --manchas cluster that holds the point (or lies within 100 m of it), else the 5 x 5 pixels around it:
median NDVI and natural colour on every clear date from Aug 2025, for the README's parcel-by-parcel readings.
"""
import csv
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cambios as c  # noqa: E402

np = c.np
AREA = "lodos"


def grupos(mascara, minimo=1):
    """8-connected clusters of a boolean mask, largest first, as lists of (row, column)."""
    etiqueta = np.zeros(mascara.shape, int)
    salida = []
    for y, x in zip(*np.nonzero(mascara)):
        if etiqueta[y, x]:
            continue
        n = len(salida) + 1
        pila, pix = [(y, x)], []
        etiqueta[y, x] = n
        while pila:
            a, b = pila.pop()
            pix.append((a, b))
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    p, q = a + da, b + db
                    if 0 <= p < mascara.shape[0] and 0 <= q < mascara.shape[1] and mascara[p, q] and not etiqueta[p, q]:
                        etiqueta[p, q] = n
                        pila.append((p, q))
        salida.append(pix)
    return [g for g in sorted(salida, key=len, reverse=True) if len(g) >= minimo]


def latlon(fila, columna):
    x0, y0, x1, y1 = c.AREAS[AREA][1]
    e, n = x0 + 10 * columna + 5, y1 - 10 * fila - 5
    r = subprocess.run([c.gdal("gdaltransform"), "-s_srs", f"EPSG:{c.EPSG}", "-t_srs", "EPSG:4326", "-output_xy"],
                       input=f"{e} {n}\n", env=c.ENV, capture_output=True, text=True, check=True)
    lon, lat = map(float, r.stdout.split()[:2])
    return round(lat, 5), round(lon, 5)


def escribir(nombre, filas):
    if not filas:
        print(nombre, "not written: no rows")
        return
    with open(os.path.join(c.AQUI, nombre), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)


def orilla():
    lista = c.escenas()
    k = {}
    for anio in (2017, 2018, 2025, 2026):
        sel = [e for e in lista if f"{anio}-{c.TEMPORADA[0]}" <= e["fecha"][:10] <= f"{anio}-{c.TEMPORADA[1]}"]
        k[anio] = c.clases(c.compuesto(c.despejadas(sel, AREA), AREA))
    dentro = c.mascara_osm(AREA, c.CONTORNOS[AREA])
    cerca = dentro.copy()
    for _ in range(30):  # 30 px = 300 m, 4-neighbour growth
        g = cerca.copy()
        g[1:] |= cerca[:-1]
        g[:-1] |= cerca[1:]
        g[:, 1:] |= cerca[:, :-1]
        g[:, :-1] |= cerca[:, 1:]
        cerca = g
    anillo = cerca & ~dentro
    antes = np.isin(k[2017], (1, 2)) & np.isin(k[2018], (1, 2))
    agua_antes = (k[2017] == 1) | (k[2018] == 1)
    despues = (k[2025] == 4) & (k[2026] == 4)
    perdido = antes & despues & anillo
    print("ring ha", round(anillo.sum() * c.HA, 1), "| lost in ring ha", round(perdido.sum() * c.HA, 2),
          "| water in 2017 or 2018 in the ring ha", round((agua_antes & anillo).sum() * c.HA, 2),
          "| of it without green in 2025-26 ha", round((agua_antes & anillo & despues).sum() * c.HA, 2))
    filas = []
    for pix in grupos(perdido, 20):  # 0.2 ha and up
        ys, xs = zip(*pix)
        lat, lon = latlon(sum(ys) / len(ys), sum(xs) / len(xs))
        filas.append({"ha": round(len(pix) * c.HA, 2), "lat": lat, "lon": lon,
                      "agua_2017_18_ha": round(float(sum(agua_antes[p] for p in pix)) * c.HA, 2)})
        print(filas[-1])
    escribir("orilla.csv", filas or [{"ha": "", "lat": "", "lon": "", "agua_2017_18_ha": ""}])


def marcados(lista):
    """cambios.lodos' flag: highest NDVI fell more than 0.3 from 1 Sep–20 Oct to 1 Nov–8 Dec in 2026, not more
    than 0.15 in 2025."""
    caida = {}
    for anio in (2025, 2026):
        antes = c.despejadas([e for e in lista if f"{anio}-09-01" <= e["fecha"][:10] <= f"{anio}-10-20"], AREA)
        despues = c.despejadas([e for e in lista if f"{anio}-11-01" <= e["fecha"][:10] <= f"{anio}-12-08"], AREA)
        with np.errstate(invalid="ignore"):
            caida[anio] = c.compuesto(antes, AREA)["ndvi_max"] - c.compuesto(despues, AREA)["ndvi_max"]
    with np.errstate(invalid="ignore"):
        return (caida[2026] > 0.3) & ~(caida[2025] > 0.15)


def serie_ndvi(lista, colores=False):
    """(date, NDVI[, colour]) for every clear date from 1 Aug 2025, flagged pixels masked."""
    salida = []
    for e in c.despejadas([e for e in lista if "2025-08-01" <= e["fecha"][:10] <= "2026-12-08"], AREA):
        e, scl = e
        r4, r8 = c.reflectancia(e, "B04", AREA), c.reflectancia(e, "B08", AREA)
        with np.errstate(all="ignore"):
            n = (r8 - r4) / (r8 + r4)
        n[np.isin(scl, c.MALAS)] = np.nan
        if colores:
            rgb = np.stack([r4, c.reflectancia(e, "B03", AREA), c.reflectancia(e, "B02", AREA)], 2)
            rgb[np.isin(scl, c.MALAS)] = np.nan
            salida.append((e["fecha"][:10], n, rgb))
        else:
            salida.append((e["fecha"][:10], n))
    return salida


def manchas():
    lista = c.escenas()
    nuevo = marcados(lista)
    todos = grupos(nuevo)
    top = todos[:10]
    print("flagged ha", round(nuevo.sum() * c.HA, 1), "| clusters", len(todos), "| ten largest hold",
          f"{100 * sum(map(len, top)) / max(1, nuevo.sum()):.0f}%")
    serie = serie_ndvi(lista)
    tramos = [("2025_sep_oct", "2025-09-01", "2025-10-20"), ("2025_nov_dic", "2025-11-01", "2025-12-08"),
              ("2026_mar_may", "2026-03-01", "2026-05-31"), ("2026_jul_ago", "2026-07-01", "2026-09-05"),
              ("2026_nov_dic", "2026-11-01", "2026-12-08")]
    filas = []
    for pix in top:
        ys, xs = map(np.array, zip(*pix))
        lat, lon = latlon(ys.mean(), xs.mean())
        valores = [(f, float(np.nanmedian(n[ys, xs]))) for f, n in serie if not np.isnan(n[ys, xs]).all()]
        fila = {"ha": round(len(pix) * c.HA, 2), "lat": lat, "lon": lon}
        for nombre, a, b in tramos:
            v = [x for f, x in valores if a <= f <= b]
            fila["ndvi_" + nombre] = round(float(np.median(v)), 2) if v else ""
        verde = [f for f, x in valores if f >= "2026-08-15" and x > 0.5]
        fila["ultimo_verde_2026"] = max(verde) if verde else ""
        filas.append(fila)
        print(fila)
    print("clear dates in the series:", len(serie))
    escribir("lodos-manchas.csv", filas)


def brillo():
    lista = c.escenas()
    res = {}
    for anio in (2025, 2026):
        a = c.compuesto(c.despejadas([e for e in lista if f"{anio}-09-01" <= e["fecha"][:10] <= f"{anio}-10-20"], AREA), AREA)
        d = c.compuesto(c.despejadas([e for e in lista if f"{anio}-11-01" <= e["fecha"][:10] <= f"{anio}-11-27"], AREA), AREA)
        ba, bd = np.nanmean(a["color"], 2), np.nanmean(d["color"], 2)
        desnudo = (a["ndvi_max"] < 0.3) & (d["ndvi_max"] < 0.3) & (a["agua_frac"] < 0.2) & (d["agua_frac"] < 0.2)
        dif = bd - ba
        valido = desnudo & ~np.isnan(dif)
        res[anio] = (dif - np.median(dif[valido]), valido, ba, bd, float(np.median(dif[valido])))
    d25, v25, _, _, m25 = res[2025]
    d26, v26, ba, bd, m26 = res[2026]
    bajo, alto = np.percentile(d25[v25], 1), np.percentile(d25[v25], 99)
    print("bare px 2025", int(v25.sum()), "2026", int(v26.sum()), "| median change 2025", round(m25, 4), "2026", round(m26, 4),
          f"| 2026 beyond 2025's p1 {100 * (d26[v26] < bajo).mean():.1f}%, p99 {100 * (d26[v26] > alto).mean():.1f}%")
    filas = []
    for nombre, marca in (("oscurecio", v26 & (d26 < bajo) & ~(v25 & (d25 < bajo))),
                          ("aclaro", v26 & (d26 > alto) & ~(v25 & (d25 > alto)))):
        g = grupos(marca, 3)
        print(nombre, "ha", round(marca.sum() * c.HA, 1), "| clusters of 3 px and up", len(g))
        for pix in g[:8]:
            ys, xs = map(np.array, zip(*pix))
            lat, lon = latlon(ys.mean(), xs.mean())
            filas.append({"cambio": nombre, "ha": round(len(pix) * c.HA, 2), "lat": lat, "lon": lon,
                          "brillo_antes": round(float(np.nanmean(ba[ys, xs])), 3),
                          "brillo_despues": round(float(np.nanmean(bd[ys, xs])), 3)})
            print(filas[-1])
        for lugar, lat, lon in c.LUGARES:
            f, k = c.a_pixel(AREA, lat, lon)
            print("   within 500 m of", lugar[:45], round(marca[max(0, f - 50):f + 50, max(0, k - 50):k + 50].sum() * c.HA, 2), "ha")
    escribir("brillo.csv", filas)


def secas():
    sys.path.insert(0, os.path.join(c.AQUI, "..", "las-pintas"))
    import medir as m
    esc = {e["fecha"][:10]: e for e in c.escenas()}
    historia = list(csv.DictReader(open(os.path.join(m.AQUI, "historia.csv"))))
    presa = m.mascara()
    anillo = m.crecer(presa, 30) & ~presa

    def leer(f):
        e = esc[f]
        r4, r8, r11 = (m.reflectancia(e, b) for b in ("B04", "B08", "B11"))
        malo = np.isin(m.ventana(e, "SCL"), m.MALAS)
        with np.errstate(all="ignore"):
            n = (r8 - r4) / (r8 + r4)
        w = ((r11 < m.AGUA_B11) & ~(n > m.NDVI_PLANTAS)).astype(float)
        n[malo], w[malo] = np.nan, np.nan
        return e, n, w

    def temporada(anio):
        fechas = [r["fecha"] for r in historia if r["fecha"][:7] in (f"{anio}-01", f"{anio}-02", f"{anio}-03")
                  and r["nubes_presa_pct"] and float(r["nubes_presa_pct"]) < 5 and r["fecha"] in esc]
        usadas, nd, ag = [], [], []
        for f in fechas:
            e, n, w = leer(f)
            if np.nanmedian(m.reflectancia(e, "B02")) <= m.BRUMA_MAX:
                usadas.append(f)
                nd.append(n)
                ag.append(w)
        if not usadas:
            sys.exit(f"no clear January-March date in {anio}")
        with np.errstate(all="ignore"), c.warnings.catch_warnings():
            c.warnings.simplefilter("ignore")
            return usadas, np.nanmedian(np.stack(nd), 0), np.nanmean(np.stack(ag), 0)

    t = {anio: temporada(anio) for anio in (2017, 2021, 2025, 2026)}
    for anio, (fechas, _, _) in t.items():
        print(anio, len(fechas), "dates:", " ".join(fechas))
    antes = (t[2017][2] >= 0.5) | (t[2017][1] > m.NDVI_PLANTAS)
    despues = np.logical_and.reduce([(t[a][1] < 0.25) & (t[a][2] < 0.1) for a in (2021, 2025, 2026)])
    perdido = anillo & antes & despues
    print("ring ha", round(anillo.sum() * m.HA, 1), "| water or green Jan-Mar 2017, bare Jan-Mar 2021, 2025 and 2026:",
          round(perdido.sum() * m.HA, 2), "ha | inside the outline:", round((presa & antes & despues).sum() * m.HA, 2), "ha")
    ys0, xs0 = np.nonzero(presa)
    filas = []
    for pix in grupos(perdido, 3):
        ys, xs = map(np.array, zip(*pix))
        e_, n_ = m.XMIN + 10 * xs.mean() + 5, m.YMAX - 10 * ys.mean() - 5
        r = subprocess.run([c.gdal("gdaltransform"), "-s_srs", f"EPSG:{c.EPSG}", "-t_srs", "EPSG:4326", "-output_xy"],
                           input=f"{e_} {n_}\n", env=c.ENV, capture_output=True, text=True, check=True)
        lon, lat = map(float, r.stdout.split()[:2])
        filas.append({"ha": round(len(pix) * m.HA, 2), "lat": round(lat, 5), "lon": round(lon, 5),
                      "m_del_contorno": int(10 * np.min(np.hypot(ys0 - ys.mean(), xs0 - xs.mean())))})
        print(filas[-1])
    escribir("orilla-secas.csv", filas)
    # The patch on the north bank beside the canal inlet, around 20.5808, -103.3286: rows 114-117, columns 98-102.
    zona = np.zeros_like(presa)
    zona[114:118, 98:103] = True
    print("north-bank patch:", int(zona.sum()), "px,", int((zona & presa).sum()), "inside the outline")
    for f in ["2017-01-03", "2017-01-23", "2017-02-12", "2017-02-22", "2017-05-13", "2017-06-02", "2017-06-22",
              "2017-11-29", "2018-03-09", "2019-03-19", "2020-04-12", "2021-03-03", "2025-01-01"]:
        e, n, w = leer(f)
        claro = zona & ~np.isnan(n)
        rgb = [float(np.nanmedian(m.reflectancia(e, b)[claro])) for b in ("B04", "B03", "B02")]
        print(f, "RGB", *(round(v, 3) for v in rgb), "red/green", round(rgb[0] / rgb[1], 2),
              "NDVI", round(float(np.nanmedian(n[zona])), 2), "water px", int(np.nansum(w[zona])))


def serie(lat, lon):
    lista = c.escenas()
    f, k = c.a_pixel(AREA, lat, lon)
    nuevo = marcados(lista)
    cerca = [g for g in grupos(nuevo) if min(np.hypot(a - f, b - k) for a, b in g) <= 10]
    if cerca:
        pix = min(cerca, key=lambda g: min(np.hypot(a - f, b - k) for a, b in g))
        print("flagged cluster", round(len(pix) * c.HA, 2), "ha, centre", latlon(*np.mean(pix, 0)))
    else:
        pix = [(a, b) for a in range(f - 2, f + 3) for b in range(k - 2, k + 3)]
        print("no flagged cluster within 100 m: the 5 x 5 pixels around row", f, "column", k)
    ys, xs = map(np.array, zip(*pix))
    for fecha, n, rgb in serie_ndvi(lista, colores=True):
        if np.isnan(n[ys, xs]).all():
            continue
        r, g, b = (float(np.nanmedian(rgb[ys, xs, i])) for i in range(3))
        print(fecha, "NDVI", round(float(np.nanmedian(n[ys, xs])), 2), "RGB", round(r, 3), round(g, 3), round(b, 3),
              "clear px", int((~np.isnan(n[ys, xs])).sum()), "of", len(pix))


if __name__ == "__main__":
    if "--orilla" in sys.argv:
        orilla()
    elif "--manchas" in sys.argv:
        manchas()
    elif "--brillo" in sys.argv:
        brillo()
    elif "--secas" in sys.argv:
        secas()
    elif "--serie" in sys.argv:
        i = sys.argv.index("--serie")
        serie(float(sys.argv[i + 1]), float(sys.argv[i + 2]))
    else:
        sys.exit(__doc__)
