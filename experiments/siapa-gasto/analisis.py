"""SIAPA's spending by chapter 2018-2023, in real pesos, set against the 3 Dec 2026 #DatosYTequilas slides and
the turbid-water report counts; plus a name join of SIAPA's 2025-26 turbid-water colonias with Agua GDL's lists of
«Falta de agua» reports. See README.md. Run from the repo root: python3 -I experiments/siapa-gasto/analisis.py

Writes salida/*.csv and prints a summary. Reads only datos/ and web/datos/; touches nothing public.
"""
import collections
import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "pipelines"))
from zapopan_reportes import fold  # noqa: E402

DATOS, SALIDA = HERE / "datos", HERE / "salida"
CAPS = ["c1000", "c2000", "c3000", "c4000", "c5000", "c6000", "c9000"]
NOMBRE = {"c1000": "Servicios personales", "c2000": "Materiales y suministros", "c3000": "Servicios generales",
          "c4000": "Subsidios y transferencias", "c5000": "Bienes muebles e inmuebles", "c6000": "Obras públicas",
          "c9000": "Resto de los capítulos"}
BASE = 2023  # real pesos are pesos of this year, by the annual-average INPC


def leer(nombre):
    with open(DATOS / nombre, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cap(row, c):
    k = next(k for k in row if k.startswith(c + "_"))
    return float(row[k]) if row[k] else 0.0


def escribir(nombre, cab, filas):
    SALIDA.mkdir(exist_ok=True)
    with open(SALIDA / nombre, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(filas)


def egresos():
    """Tabla 8 of the 2024 plan, with 2021's chapter 3000 taken from the 2022 plan (the 2024 edition dropped its
    leading 1). Every other cell of 2018-2021 is the same in both editions; asserted here."""
    e24 = {int(r["anio"]): r for r in leer("egresos_pi2024.csv")}
    e22 = {int(r["anio"]): r for r in leer("egresos_pi2022.csv")}
    out = {}
    for y, r in e24.items():
        out[y] = {c: cap(r, c) for c in CAPS}
        if y in e22:
            for c in CAPS:
                a, b = cap(r, c), cap(e22[y], c)
                if (y, c) == (2021, "c3000"):
                    assert (a, b) == (241957731, 1241957731), (a, b)
                    out[y][c] = b
                else:
                    assert a == b, (y, c, a, b)
    return out


def main():
    inpc = {int(r["anio"]): r for r in leer("inpc.csv")}
    prom = {y: float(r["indice_promedio_anual_2015_100"]) for y, r in inpc.items()}
    decdec = {y: float(r["inflacion_dic_dic_pct"]) for y, r in inpc.items()}
    eg = egresos()
    ing = {int(r["anio"]): float(r["total"]) for r in leer("ingresos_pi2024.csv")}
    anios = sorted(eg)
    factor = {y: prom[BASE] / prom[y] for y in anios}

    filas = []
    for y in anios:
        tot = sum(eg[y].values())
        for c in CAPS:
            v = eg[y][c]
            filas.append([y, c[1:], NOMBRE[c], round(v), round(v * factor[y]), f"{100 * v / tot:.1f}"])
        filas.append([y, "total", "Total egresos", round(tot), round(tot * factor[y]), "100.0"])
        filas.append([y, "ingresos", "Total ingresos (Tabla 9)", round(ing[y]), round(ing[y] * factor[y]), ""])
    escribir("egresos_reales.csv", ["anio", "capitulo", "nombre", "nominal_pesos", f"pesos_{BASE}",
                                    "pct_del_total_egresos"], filas)

    real = {y: {c: eg[y][c] * factor[y] for c in CAPS} for y in anios}
    print(f"Real pesos of {BASE} (millions), annual-average INPC; 2021 c3000 from the 2022 plan")
    print("year " + " ".join(f"{c:>8}" for c in CAPS) + "    total  ingresos")
    for y in anios:
        print(f"{y} " + " ".join(f"{real[y][c] / 1e6:8.1f}" for c in CAPS)
              + f" {sum(real[y].values()) / 1e6:8.1f} {ing[y] * factor[y] / 1e6:8.1f}")
    print("\nChange vs 2018 in real terms:")
    for c in ["c2000", "c6000", "total", "ingresos"]:
        def val(y):
            if c == "total":
                return sum(real[y].values())
            if c == "ingresos":
                return ing[y] * factor[y]
            return real[y][c]
        avg = sum(val(y) for y in anios[1:]) / len(anios[1:])
        print(f"  {c:9} 2019-2023 mean {100 * (avg / val(2018) - 1):+6.1f}%   2023 {100 * (val(2023) / val(2018) - 1):+6.1f}%"
              f"   by year " + " ".join(f"{y}:{100 * (val(y) / val(2018) - 1):+.1f}" for y in anios[1:]))

    # The talk's slides against the source, in millions as the slides print them.
    ch = {int(r["anio"]): r for r in leer("charla_2026-12-03.csv")}
    e24 = {int(r["anio"]): r for r in leer("egresos_pi2024.csv")}
    comp = []
    for y in anios:
        for c in CAPS:
            s = ch[y][c]
            if not s:
                continue
            src24, fixed = cap(e24[y], c) / 1e6, eg[y][c] / 1e6
            nota = ""
            if abs(float(s) - round(src24, 2)) > 0.005:
                nota = "slide differs from the plan's table"
            elif abs(src24 - fixed) > 0.005:
                nota = "slide copies the plan's typo (2022 plan: 1,241,957,731)"
            comp.append([y, c[1:], s, f"{src24:.2f}", f"{fixed:.2f}", nota])
    escribir("charla_vs_fuente.csv", ["anio", "capitulo", "charla_mdp", "plan_2024_mdp", "corregido_mdp", "nota"],
             comp)
    print("\nSlide cells that differ from the source or copy its typo:")
    for r in comp:
        if r[5]:
            print("  ", r)

    # The slide's «Gasto más inflación»: 2018 grown by the PREVIOUS year's Dec/Dec inflation (2019 = 2018 x 1.0483).
    print("\nChapter 2000, the slide's method against the annual-average INPC:")
    b = eg[2018]["c2000"] / 1e6
    esperado = b
    for y in anios[1:]:
        esperado *= 1 + decdec[y - 1] / 100
        correcto = b * prom[y] / prom[2018]
        v = eg[y]["c2000"] / 1e6
        print(f"  {y}: slide method {esperado:7.2f} ({100 * (v / esperado - 1):+6.2f}%)   "
              f"annual average {correcto:7.2f} ({100 * (v / correcto - 1):+6.2f}%)   slide printed "
              f"{ch[y]['c2000_gasto_mas_inflacion']} ({ch[y]['c2000_variacion_pct']}%)")

    # Turbid-water reports per year (the @cruizch April 2026 deck, SIAPA data by transparency) next to spending.
    rep = {r["periodo"]: (int(r["colonias"]), int(r["reportes"])) for r in leer("reportes_turbia_anual.csv")}
    print("\nTurbid-water reports (deck) next to real chapters 2000 and 6000:")
    for y in anios:
        k = str(y) if str(y) in rep else "2023-01_a_2023-06"
        print(f"  {y}: reports {rep[k][1]:5} ({k})  c2000 {real[y]['c2000'] / 1e6:6.1f}  c6000 {real[y]['c6000'] / 1e6:6.1f}")

    cruza()


def cruza():
    """Colonias in SIAPA's 2025-Jan 2026 turbid-water answer (the processed sheet) against Agua GDL's two
    municipal lists of «Falta de agua» reports, Oct-Nov 2026. A name join within each municipio; the lists
    overlap (siapabot_reportes.py), so their counts are given apart and never added."""
    turb = collections.Counter()
    for r in leer("turbia_2025_2026.csv"):
        turb[(fold(r["municipio"]), fold(r["colonia"]))] += int(r["reportes"])
    gdl, zap = collections.Counter(), collections.Counter()
    with open(ROOT / "web/datos/guadalajara-reportes.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = fold(r["municipio"]).replace("SAN PEDRO ", "")
            gdl[(m, fold(r["colonia"]))] += 1
    with open(ROOT / "web/datos/zapopan-reportes.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            zap[("ZAPOPAN", fold(r["colonia"]))] += 1
    filas = []
    for (m, c), n in sorted(turb.items(), key=lambda kv: -kv[1]):
        filas.append([m, c, n, gdl.get((m, c), 0), zap.get((m, c), 0)])
    escribir("turbia_vs_faltadeagua.csv", ["municipio", "colonia_plegada", "reportes_turbia_2025_ene2026",
                                            "filas_lista_guadalajara", "filas_lista_zapopan"], filas)
    con = [f for f in filas if f[3] or f[4]]
    por_mun = collections.Counter(f[0] for f in filas)
    con_mun = collections.Counter(f[0] for f in con)
    print(f"\nTurbid-water colonias 2025-Jan 2026: {len(filas)} (municipio, colonia) pairs; "
          f"{len(con)} also appear in an Agua GDL «Falta de agua» list (name match):")
    for m in sorted(por_mun):
        print(f"  {m}: {con_mun[m]} of {por_mun[m]}")
    top = [f for f in filas if f[0] in ("GUADALAJARA", "ZAPOPAN")][:15]
    print("  top 15 turbid colonias in Guadalajara and Zapopan (turbid, GDL-list rows, Zapopan-list rows):")
    for f in top:
        print(f"    {f[1]:32} {f[2]:3} {f[3]:5} {f[4]:5}")

    # The colonias the @cruizch survey thread of 16 Nov 2026 names as without water (x.com/cruizch/status/
    # 2122435011785937203 and the next two posts). It says only «principalmente en Zapopan» and «principalmente
    # en Guadalajara» for each group, not each colonia's municipio, so the name is looked up in either list.
    encuesta = {
        "sin agua desde antes de los tandeos": ["Balcones del Cuatro", "El Álamo", "Paisajes del Tesoro",
                                               "Ciudad Granja", "Jardines Vallarta", "Lomas de Guadalupe",
                                               "Lomas del Seminario", "Miramar", "Vista del Pinar"],
        "desde el cambio en esta estrategia": ["Cuahutémoc", "El Rosario", "Jardines de San Francisco",
                                                   "Jardines del Rosario", "Santa Cecilia"],
    }
    GRAFIA = {"Cuahutémoc": "Cuauhtémoc"}  # the thread's spelling; the lists write CUAUHTEMOC
    por_nombre_g, por_nombre_z = collections.Counter(), collections.Counter()
    for (m, c), n in gdl.items():
        por_nombre_g[c] += n
    for (m, c), n in zap.items():
        por_nombre_z[c] += n
    filas = []
    print("\n@cruizch survey (16 Nov) colonias: rows in the Guadalajara list, rows in the Zapopan list (folded name)")
    for grupo, nombres in encuesta.items():
        for n in nombres:
            k = fold(GRAFIA.get(n, n))
            filas.append([grupo, n, por_nombre_g[k], por_nombre_z[k]])
            print(f"  {grupo[:28]:28} {n:28} {por_nombre_g[k]:5} {por_nombre_z[k]:5}")
    escribir("encuesta_16nov_vs_faltadeagua.csv", ["grupo_en_el_hilo", "colonia_como_la_escribe",
                                                   "filas_lista_guadalajara", "filas_lista_zapopan"], filas)


if __name__ == "__main__":
    main()
