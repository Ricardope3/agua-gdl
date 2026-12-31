"""The companies' metals and cyanide on /contamina and /folleto and on the paper leaflet, from retc-santiago-2004-2024.csv (see retc_santiago.py).

Usage: python3 experiments/contamina-nestle/empresas.py [--check]
Writes the blocks between the «empresas.py: …» markers in web/contamina.html, web/folleto.html and experiments/folleto/folleto.html, and prints the
sums the copy around them quotes. --check writes nothing: it fails if a block is stale, if a page has lost one of the sentences in FRASES (each holds
figures computed here) or if one gives another number of «empresas y puntos de descarga». It reads no other prose.

EMPRESAS groups the register's 56 establishments (NRA) into 40 companies, by the names in the register: our grouping.
A year is «en revisión» and stays out of the sum when it is more than ten times the same company's next-highest year (metals plus cyanide). Nestlé's are the
four figures /contamina-nestle#en-revision holds (DUDOSAS in retc.py). That they may be typing or unit errors is our inference: SEMARNAT publishes them in
its verified file. The rule says nothing about a company with a single year.
REUDAC has the 28 names of the Gobierno de Jalisco's list of 5 Feb 2020 (29 entries: Nestlé has two, Ocotlán and Zula).
"""
import csv, pathlib, re, sys, unicodedata
from collections import defaultdict

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
VECES = 10
EMPRESAS = {
    "Aluminio y Tecnologías Siderúrgicas": "ATSLJ1407011",
    "Barras Metálicas": "BMELJ1407011",
    "BorgWarner Morse Systems México": "BMT9J1407011",
    "Casa Cuervo (José Cuervo)": "CCU301412411",
    "Grupo Celanese": "GCE5S1406611 GCE5S1406621",
    "Cemex Concretos": "CCOUA1406611",
    "Ciclo Combinado Tierra Mojada": "CCT1412400094",
    "Corporación de Occidente": "COC6B1407011",
    "Cromadora Hermanos Pulido": "CHPRP1412411",
    "Cromados Rivera": "CRI8A1407011",
    "Crown Envases México": "CEM521407011",
    "DSM Nutritional Products México": "DNPMB1407011",
    "Effem México": "EMEQR1406611",
    "Empaques Modernos de Guadalajara": "EMG571407011 EMGEA1407011",
    "Empaques Moldeados de América": "EMAN31407011",
    "Envases Universales de México": "EUM7X1407011",
    "Grivatec": "GRI8A1407011 GRIND1407011",
    "Hershey México": "HME2I1407011",
    "Hilasal Mexicana": "HME3A1407011",
    "Honda de México": "HME9G1407011 HME9Q1407011",
    "IBM de México": "IMC8S1407011 IMM8S1407011",
    "Industrias Petroquímicas Mexicanas": "IPM5S1407011 IPMEA1407011",
    "Infineum México": "IME691407011 IMEEA1407011",
    "Maquiladora de Oleaginosas": "MOLMC1407011",
    "Mexichem Derivados (planta El Salto)": "MDE5I1407011 PEN5I1407011 PENRP1407011",
    "Mexichem Soluciones Integrales": "MSI6E1406611",
    "Nestlé (plantas de Ocotlán)": "NME1406300025 NMEEA1406311 NMEML1406311",
    "Onity Industrial": "OIN8A1407011",
    "Pemex Refinación": "PRE140701111 PREM91412011",
    "Plásticos Rex": "PRE6E1406611",
    "Precitubo": "PRE1407000055 PRE7J1407011 PREEA1407011",
    "QAPI": "QAP9M1403911",
    "Quimi-Kao": "QKA5H1407011",
    "Sanmina SCI": "SSM8S1407022 SSM8S1407023",
    "SemMaterials México": "SME6A1407011",
    "Tyco Valves and Controls de México": "TVC7X1407011",
    "Urrea Herramientas Profesionales": "UHP7Z1407011",
    "Virbac México": "VME2W1407011",
    "ZF Suspension Technology Guadalajara": "ZSS9K1407011 ZSS9K1407012",
    "Zoltek de México": "ZME5S1407011",
}
REUDAC = [
    "Apelsa", "Asociación de Colonos del Parque Industrial El Salto A.C.", "BorgWarner Morse Systems México", "CEDIS Farmacias Guadalajara", "Convertidora GMV",
    "Cromadora Hermanos Pulido", "Cytec de México", "Cremería Carmen Álvarez (punto de descarga)", "Casa Cuervo (José Cuervo)",
    "Porcícola Los Arámbula y Lienzo Charro Taretán (punto de descarga)", "Tequila 7 Leguas, Fábrica Vencedora (punto de descarga)",
    "Tequilera Casa Patrón (Patrón Spirits)", "Empaques Modernos de Guadalajara", "Fábrica de Mermeladas", "Fábrica de Sulfato el Águila", "Hershey México", "Honda de México",
    "Maquiladora de Oleaginosas", "Mexichem Derivados (planta El Salto)", "Nacional de Conductores Eléctricos", "Nestlé (plantas de Ocotlán)", "Parque Industrial Guadalajara",
    "Productividad Envases de Jalisco", "Quimi-Kao", "SASA Productora Industrializada (Sonora Agropecuaria)", "Servicios Estrella Azul de Occidente", "Urrea Herramientas Profesionales",
    "Zoltek de México",
]
NESTLE = {(2021, "NME1406300025", "cianuro"), (2022, "NME1406300025", "metales"), (2022, "NMEML1406311", "metales"), (2023, "NME1406300025", "metales")}
PROFEPA = {"Casa Cuervo (José Cuervo)": "Profepa, planta Camichines", "Tequila 7 Leguas, Fábrica Vencedora (punto de descarga)": "Profepa"}
NES = "Nestlé (plantas de Ocotlán)"
PAPEL = 4  # bars on paper before Nestlé's

sin = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
n2, n0 = (lambda v: f"{v:,.2f}"), (lambda v: f"{v:,.0f}")
de = {nra: e for e, ns in EMPRESAS.items() for nra in ns.split()}
CSV = list(csv.DictReader((AQUI / "retc-santiago-2004-2024.csv").open(encoding="utf-8")))
filas = [(int(r["año"]), r["nra"], r["grupo"], float(r["kg"]), r["municipio"]) for r in CSV]
assert len(filas) == 401 and {f[1] for f in filas} == set(de) and len(de) == 56 and len(EMPRESAS) == 40 and len(set(REUDAC)) == 28
assert {f[4] for f in filas} == {"El Salto", "Zapotlanejo", "Poncitlán", "Ocotlán"}  # /contamina: none in Juanacatlán

por_año = defaultdict(lambda: defaultdict(float))
muni = {}
for año, nra, g, kg, m in filas:
    por_año[de[nra]][año] += kg
    assert muni.setdefault(de[nra], m) == m
fuera = {}  # company -> the one year the rule holds
for e, ys in por_año.items():
    v = sorted(ys.values(), reverse=True)
    if len(v) > 1 and v[0] > VECES * v[1]:
        fuera[e] = max(ys, key=ys.get)
assert NES not in fuera
dudosa = lambda año, nra, g: (año, nra, g) in NESTLE or fuera.get(de[nra]) == año
queda, rev, resto = defaultdict(lambda: defaultdict(float)), defaultdict(float), defaultdict(lambda: defaultdict(float))
for año, nra, g, kg, _ in filas:
    if dudosa(año, nra, g):
        rev[de[nra]] += kg
    else:
        queda[de[nra]][g] += kg
        resto[de[nra]][año] += kg
suma = {e: sum(queda[e].values()) for e in EMPRESAS}
todo = {e: sum(ys.values()) for e, ys in por_año.items()}
menos = sorted((e for e in EMPRESAS if todo[e] < 1), key=sin)  # under 1 kg in all: one sentence, not a row
ambos = sorted(set(REUDAC) & set(EMPRESAS), key=sin)
nombres = sorted(set(REUDAC) | set(EMPRESAS), key=sin)
orden = sorted(EMPRESAS, key=lambda e: -suma[e])
lugar = orden.index(NES) + 1
rango = lambda ys: str(min(ys)) if len(ys) == 1 else f"{min(ys)}–{max(ys)}"
AÑOS_REV = {**{e: str(a) for e, a in fuera.items()}, NES: "2021 a 2023"}

enlace = lambda e: f'<a href="/contamina-nestle">{e}</a>' if e == NES else e


def fila_contamina(e):
    nota = f' <span class="mini">{PROFEPA[e]}: «Sin irregularidades» (ver la nota)</span>' if e in PROFEPA else ""
    if e not in EMPRESAS:
        return f"<tr><td>{e}{nota}</td><td>Sí</td><td>—</td><td>—</td></tr>"
    a = f"{len(por_año[e])} ({rango(por_año[e])})"
    if e in AÑOS_REV:
        a += f"; {AÑOS_REV[e]}, <a href=\"#en-revision\">en revisión</a>"
    return f"<tr><td>{enlace(e)}{nota}</td><td>{'Sí' if e in REUDAC else '—'}</td><td>{a}</td><td>{n2(suma[e])}</td></tr>"


def fila_revision(e):
    y = max(resto[e], key=resto[e].get)
    return f"<tr><td>{e}</td><td>{AÑOS_REV[e]}</td><td>{n2(resto[e][y])} ({y})</td><td>{n2(rev[e])}</td></tr>"


primeras = orden[:PAPEL]


def fila_folleto(e):
    nombre = e if e in primeras else f"Nestlé, en el lugar {lugar} de {len(EMPRESAS)}"
    return (f'<tr><td>{nombre} <span class="mini">{muni[e]}, {len(por_año[e])} años ({rango(por_año[e])})</span></td><td>{n2(queda[e]["metales"])}</td>'
            f'<td>{n2(queda[e]["cianuro"])}</td><td><strong>{n2(suma[e])}</strong></td></tr>')


def barra(e):
    clase, nombre = ("barra metal", e) if e in primeras else ("barra metal nestle", "Nestlé")
    pie = muni[e] if e in primeras else f"{muni[e]}, lugar {lugar} de {len(EMPRESAS)}"
    return (f'<div class="{clase}"><div class="lab"><span>{nombre} <i>· {pie}</i></span><b>{n0(suma[e])}</b></div>'
            f'<div class="bar" style="width: {100 * suma[e] / suma[primeras[0]]:.2f}%"></div></div>')


con_nestle = primeras + [NES]
BLOQUES = {
    ("web/contamina.html", "empresas", 10): [fila_contamina(e) for e in nombres if e not in menos],
    ("web/contamina.html", "en revisión", 10): [fila_revision(e) for e in sorted(AÑOS_REV, key=sin)],
    ("web/folleto.html", "empresas", 10): [fila_folleto(e) for e in con_nestle],
    ("experiments/folleto/folleto.html", "barras", 6): [barra(e) for e in con_nestle],
}
tot, tot_rev = sum(todo.values()), sum(rev.values())
ZOL, CUE = "Zoltek de México", "Casa Cuervo (José Cuervo)"
PAL = "cero una dos tres cuatro cinco seis siete ocho nueve diez".split()
pct = f"{100 * tot_rev / tot:.0f}%"
leida = "; ".join(f"{e}, {muni[e]}: {n0(suma[e])} kg" for e in primeras) + f"; Nestlé, {muni[NES]}, lugar {lugar} de {len(EMPRESAS)}: {n0(suma[NES])} kg"  # the chart's aria-label
# The reports /contamina quotes, substance by substance (rows 2224–2233 and 16221–16227 of SEMARNAT's «retc 2013.xlsx», 14544–14550 of «retc 2012.xlsx»).
sust = {(año, nra): {k: float(v) for r in CSV if (r["año"], r["nra"], r["grupo"]) == (año, nra, "metales") for k, v in (x.split("=") for x in r["sustancias_kg"].split("; "))}
        for año, nra in (("2013", "CCU301412411"), ("2013", "ZME5S1407011"), ("2012", "ZME5S1407011"))}
cu, zo, zo12 = sust.values()
assert (cu["Cadmio (compuestos)"], cu["Cadmio"], cu["Arsénico"]) == (0.6619, 661.9, 364.04) and abs(cu["Arsénico (compuestos)"] - 0.364045) < 1e-4
assert zo["Níquel (compuestos)"] == zo["Cromo (compuestos)"] == zo["Plomo (compuestos)"] == 4666
de_nestle = [n2(sum(kg for a, n, g, kg, _ in filas if (a, n, g) == k)) for k in sorted(NESTLE)]
# What the copy says with these figures, by page: each sentence must be there as written.
FRASES = {
    "web/contamina.html": [
        f"{len(ambos)} aparecen en los dos:", f"El documento numera 29; aquí son {len(REUDAC)} porque Nestlé aparece dos veces", f"{len(EMPRESAS)} empresas reportaron haber arrojado al agua",
        f">los {len(filas)} renglones, en CSV<", f"Otras {PAL[len(menos)]} reportaron menos de un kilo en total: {', '.join(menos[:-1])} y {menos[-1]}.",
        f"{PAL[len(fuera)].capitalize()} empresas tienen un año en el que reportaron más de {PAL[VECES]} veces lo de cualquier otro de sus años.", f"las {PAL[len(NESTLE)]} cifras de Nestlé de 2021 a 2023",
        f"<strong>{n2(tot_rev)} de los {n2(tot)} kg</strong> reportados, el {pct}.",
        "En el reporte de Casa Cuervo de 2013, el cadmio viene en dos renglones, uno con 0.6619 kg (sus compuestos) y otro con 661.9: mil veces más.", f"0.364045 y 364.04. Los dos renglones altos suman {n2(cu['Cadmio'] + cu['Arsénico'])} de sus {n2(rev[CUE])} kg en revisión; los demás no traen esa pista.",
        f"el níquel, el cromo y el plomo llevan 4,666 kg cada uno; en 2012 llevaban {n2(zo12['Níquel (compuestos)'])}, {n2(zo12['Cromo (compuestos)'])} y {n2(zo12['Plomo (compuestos)'])} kg.", "Plásticos Rex y Mexichem Soluciones Integrales dieron la misma dirección"],
    "web/index.html": [],  # only its counts, below: another file's copy
    "web/folleto.html": [
        f"De {len(EMPRESAS)} empresas, aquí van las {PAL[PAPEL]} con más kilos y Nestlé.",
        f"En revisión, aparte: Nestlé, {n2(rev[NES])} kg (2021 a 2023); Zoltek, {n2(rev[ZOL])} kg ({fuera[ZOL]}), y Casa Cuervo, {n2(rev[CUE])} kg ({fuera[CUE]}).",
        f"Con las de otras {PAL[len(AÑOS_REV) - 3]} empresas, son el {pct} de los kilos reportados."],
    "experiments/folleto/folleto.html": [leida, f"En revisión, aparte, las tres mayores: Nestlé, {n0(rev[NES])} kg (2021 a 2023); Zoltek, {n0(rev[ZOL])} ({fuera[ZOL]}); Casa Cuervo, {n0(rev[CUE])} ({fuera[CUE]})."],
    "web/contamina-nestle.html": [
        f"da {n2(suma[NES])} kg para Nestlé: los {n2(queda[NES]['metales'])} kg de metales y los {n2(queda[NES]['cianuro'])} kg de cianuro",
        f"{de_nestle[0]} kg de cianuro en 2021", f"{de_nestle[2]} kg de metales en 2022", f"y {de_nestle[1]} kg (", f"y {de_nestle[3]} kg de metales en 2023"],
}
CUENTA = re.compile(r"(\d+)(?:<[^>]+>|\s)*empresas y puntos de descarga")


def main():
    malas, vistas = [], 0
    check = "--check" in sys.argv
    for (ruta, nombre, sangria), lineas in BLOQUES.items():
        p = RAIZ / ruta
        s = p.read_text(encoding="utf-8")
        sp = " " * sangria
        pat = re.compile(rf"(<!-- empresas\.py: {nombre} -->\n).*?({sp}<!-- /empresas\.py -->)", re.S)
        assert len(pat.findall(s)) == 1, f"{ruta}: no «{nombre}» marker pair"
        nuevo = pat.sub(lambda m: m[1] + "".join(f"{sp}{l}\n" for l in lineas) + m[2], s)
        vistas += len(lineas)
        if nuevo != s:
            if check:
                malas.append(f"{ruta}: block «{nombre}» is stale")
            else:
                p.write_text(nuevo, encoding="utf-8")
                print("wrote", ruta, nombre)
    for ruta, frases in FRASES.items():
        s = (RAIZ / ruta).read_text(encoding="utf-8")
        cuentas = CUENTA.findall(s)
        vistas += len(frases) + len(cuentas)
        malas += [f"{ruta}: «{f}» is missing" for f in frases if f not in s] + [f"{ruta}: gives {n} empresas y puntos de descarga, not {len(nombres)}" for n in cuentas if n != str(len(nombres))]
        if ruta in ("web/contamina.html", "web/index.html") and not cuentas:
            malas.append(f"{ruta}: no number of «empresas y puntos de descarga» found")
    if not check:
        print(f"{len(EMPRESAS)} companies in the RETC + {len(REUDAC)} names in the REUDAC − {len(ambos)} in both = {len(nombres)}")
        print("in both:", ", ".join(ambos))
        print(f"under 1 kg in all ({len(menos)}):", ", ".join(menos))
        print(f"en revisión: {n2(tot_rev)} of {n2(tot)} kg ({100 * tot_rev / tot:.1f}%); left: {n2(tot - tot_rev)}")
        for e in sorted(AÑOS_REV, key=lambda e: -rev[e]):
            o = max(resto[e].values())
            print(f"  {e}: {AÑOS_REV[e]}, {n2(rev[e])} kg, {rev[e] / o:,.1f} times its next-highest year; left {n2(suma[e])}")
        for i, e in enumerate(orden, 1):
            print(f"{i:>3} {e}: {n2(suma[e])} kg ({n2(queda[e]['metales'])} metals, {n2(queda[e]['cianuro'])} cyanide), {len(por_año[e])} years, {rango(por_año[e])}; as reported {n2(todo[e])}")
    print("\n".join(malas) or f"ok: {vistas} rows, sentences and counts match")
    return bool(malas)


if __name__ == "__main__":
    sys.exit(main())
