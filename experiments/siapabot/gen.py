#!/usr/bin/env python3
"""Builds the /siapabot-reportes versions (1 Dec 2026) straight into web/: siapabot-reportes.html («Recorrido», indexed and
in the menu since 1 Dec; the others stay noindex)
and siapabot-reportes-2.html to -4.html («Mapa por día», «Reloj», «Cuadritos»), from web/nocuadra-p3.html's head,
menu and footer. Every figure in the copy is computed here from web/datos/siapabot-reportes.json and
zapopan-reportes.json; the charts draw from the same JSON (web/siapabot.js). --check fails when a page is stale."""
import collections
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEB = HERE.parents[1] / "web"
D = json.loads((WEB / "datos/siapabot-reportes.json").read_text())
ZJ = json.loads((WEB / "datos/zapopan-reportes.json").read_text())
base = (WEB / "nocuadra-p3.html").read_text(encoding="utf8")

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def titulo(s):
    return " ".join(w if i and w in ("de", "del", "la", "las", "los", "el", "y") else w.capitalize() for i, w in enumerate(s.lower().split()))


def n(x):
    return f"{x:,}"


def dia(iso):
    _, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]}"


def total_dia(m, i):
    return D["serie"][m]["siapa"][i] + D["serie"][m]["otros"][i]


ix = {d: i for i, d in enumerate(D["dias"])}
a, b = ix[D["comun"][0]], ix[D["comun"][1]] + 1
gh = D["horas"]["Guadalajara"]["siapa"]
gh_top = max(range(24), key=lambda h: gh[h])
g_siapa_dias = sum(1 for v in D["serie"]["Guadalajara"]["siapa"] if v)
g_siapa_span = ix[D["rango_siapa"]["Guadalajara"][1]] - ix[D["rango_siapa"]["Guadalajara"][0]] + 1
zcol = [c for c in D["colonias"] if c["m"] == "Z"]
gcol = [c for c in D["colonias"] if c["m"] == "G"]
ambas = set(D["sin_siapa"]["Zapopan"]) & set(D["sin_siapa"]["Guadalajara"])
# The «SIAPA» channel's busiest hour in Zapopan, and the one day that fills most of it.
_zs = [r for r in csv.DictReader((WEB / "datos/zapopan-reportes.csv").open(encoding="utf-8")) if r["origen"] == "SIAPA"]
_zh = collections.Counter(r["fecha"][:10] for r in _zs if r["fecha"][11:13] == f"{ZJ['canal_hora']['SIAPA'][0]:02d}")
z_lote_dia, z_lote_n = _zh.most_common(1)[0]
assert sum(_zh.values()) == ZJ["canal_hora"]["SIAPA"][1], _zh
# Streaks: the colonia with the longest run of consecutive days with reports, and how the lists' ends cut the rest.
_r = sorted(D["colonias"], key=lambda c: (-c["racha"][0], -c["reportes"], c["colonia"]))
_fin = {"Z": D["rango"]["Zapopan"][1], "G": D["rango"]["Guadalajara"][1]}
_top20 = _r[:20]
_abiertas = [c for c in _top20 if D["dias"][c["racha"][2]] == _fin[c["m"]]]
_tras_hueco = [c for c in _top20 if c["m"] == "G" and D["dias"][c["racha"][1]] == "2026-10-30"]
assert _r[0]["racha"][0] > _r[1]["racha"][0], "the longest streak is tied: the copy names one colonia"
assert D["dias"][_r[0]["racha"][2]] == _fin[_r[0]["m"]], "the copy says the longest streak reaches the list's last day"
F = {
    "total": n(sum(D["total"].values())),
    "z": n(D["total"]["Zapopan"]),
    "g": n(D["total"]["Guadalajara"]),
    "z_desde": dia(D["rango"]["Zapopan"][0]), "z_hasta": dia(D["rango"]["Zapopan"][1]),
    "g_desde": dia(D["rango"]["Guadalajara"][0]), "g_hasta": dia(D["rango"]["Guadalajara"][1]),
    "comun_desde": dia(D["comun"][0]), "g_siapa_desde": dia(D["rango_siapa"]["Guadalajara"][0]), "comun_hasta": dia(D["comun"][1]),
    "comun_z": n(sum(D["serie"]["Zapopan"]["siapa"][a:b])),
    "comun_g": n(sum(D["serie"]["Guadalajara"]["siapa"][a:b])),
    "z_pico": n(D["pico"]["Zapopan"]["n"]), "z_pico_dia": dia(D["pico"]["Zapopan"]["dia"]),
    "g_pico": n(D["pico"]["Guadalajara"]["n"]), "g_pico_dia": dia(D["pico"]["Guadalajara"]["dia"]),
    "z_siapa": n(dict(D["origen"]["Zapopan"])["SIAPA"]),
    "g_siapa": n(dict(D["origen"]["Guadalajara"])["API-SIAPA"]),
    "huecos_ambas": " y ".join(str(int(x[-2:])) for x in sorted(ambas)) + " de octubre",
    "huecos_z": ", ".join(str(int(x[-2:])) for x in D["sin_siapa"]["Zapopan"]) + " de octubre",
    "z_lote_dia": dia(z_lote_dia.replace("/", "-")), "z_lote_n": n(z_lote_n),
    "z_canal_dias": ZJ["canal_dias"]["SIAPA"], "z_dias": len(ZJ["dias"]),
    "z_canal_hora": ZJ["canal_hora"]["SIAPA"][0], "z_canal_hora_n": n(ZJ["canal_hora"]["SIAPA"][1]),
    "g_canal_dias": g_siapa_dias, "g_canal_span": g_siapa_span,
    "g_hora": gh_top, "g_hora_n": n(gh[gh_top]),
    "z_sin": n(D["sin_colonia"].get("Zapopan", 0)), "g_sin": n(D["sin_colonia"].get("Guadalajara", 0)),
    "g_fuera": n(D["fuera_del_municipio"].get("Guadalajara", 0)),
    "z_col": n(len(zcol)), "g_col": n(len(gcol)),
    "z_top": titulo(zcol[0]["colonia"]), "z_top_n": n(zcol[0]["reportes"]),
    "g_top": titulo(gcol[0]["colonia"]), "g_top_n": n(gcol[0]["reportes"]),
    "r_col": titulo(_r[0]["colonia"]), "r_mun": {"Z": "Zapopan", "G": "Guadalajara"}[_r[0]["m"]],
    "r_n": _r[0]["racha"][0], "r_desde": dia(D["dias"][_r[0]["racha"][1]]), "r_hasta": dia(D["dias"][_r[0]["racha"][2]]),
    "r2_n": _r[1]["racha"][0], "r_dias_lista": len(D["dias"]),
    "r_abiertas": len(_abiertas), "r_tras_hueco": len(_tras_hueco),
}
# The three lists (SIAPA's «SIAPABOT» list joined to the two municipal ones): pipelines/siapabot_reportes.py, key «cuatro».
C4 = D["cuatro"]
_tot = {m: sum(v or 0 for v in C4["serie"][m]) for m in sum(C4["grupos"], [])}
_pico = {m: max(range(len(D["dias"])), key=lambda i: C4["serie"][m][i] or 0) for m in ("Tlaquepaque", "Tonalá")}
for _m, _i in _pico.items():
    assert sorted((v or 0 for v in C4["serie"][_m]), reverse=True)[1] < C4["serie"][_m][_i], f"{_m}: tied peak"
_ini = C4["inicio_siapa"]
_flojos = [(d, v) for d, v in zip(D["dias"], C4["siapa_por_dia"]) if d >= _ini[:10] and v < C4["casi_vacio"]]
assert [d for d, _ in _flojos] == ["2026-10-28", "2026-10-29"] and _flojos[1][1] == 0, _flojos  # «el 28 y el 29 … (10 y ninguno)»
_sp = C4["sin_par_guadalajara"]
F.update({
    "s_total": n(C4["total_siapa"]), "dist_lo": n(C4["distintos"][0]), "dist_hi": n(C4["distintos"][1]),
    "par_g": n(C4["pares"]["Guadalajara"]), "par_z": n(C4["pares"]["Zapopan"]), "carga": n(C4["carga_zapopan"]),
    "sin_mun": n(C4["sin_municipio"]), "nuevo": n(dict(C4["estatus_siapa"])["nuevo"]),
    "s_inicio": f"{dia(_ini[:10])} a las {_ini[11:16]}", "s_hasta": dia(D["dias"][-1]),
    "flojo_28": n(_flojos[0][1]),
    "tlq_pico_dia": dia(D["dias"][_pico["Tlaquepaque"]]), "tlq_pico": n(C4["serie"]["Tlaquepaque"][_pico["Tlaquepaque"]]),
    "ton_pico_dia": dia(D["dias"][_pico["Tonalá"]]), "ton_pico": n(C4["serie"]["Tonalá"][_pico["Tonalá"]]),
    "g_sin_par": n(_sp["total"]), "g_sin_par_ini": n(_sp["por_dia"][_ini[:10]]),
})
assert C4["distintos"][0] > 29000  # «Más de 29 mil»
assert dia(_ini[:10]) == F["comun_desde"]  # the sin-par day is named «23 de octubre»
assert ambas == {"2026-10-28", "2026-10-29"}, ambas
solo_z = sorted(set(D["sin_siapa"]["Zapopan"]) - ambas)
assert solo_z == ["2026-10-30", "2026-10-31"], solo_z  # «la de Zapopan tampoco el 30 y 31»
assert 20000 <= sum(D["total"].values()) < 21000  # «Veinte mil»
# «el segundo [pico] va del 6 al 14 de noviembre»: every day 6–14 Nov above both neighbours of the run.
_g = [total_dia("Guadalajara", ix[f"2026-11-{x:02d}"]) for x in range(5, 16)]
assert min(_g[1:-1]) > max(_g[0], _g[-1]), _g
# «El primer pico … empieza el mismo día en que aparece … API-SIAPA»: that day beats every earlier day.
_g0 = ix[D["rango_siapa"]["Guadalajara"][0]]
assert all(total_dia("Guadalajara", _g0) > 2 * total_dia("Guadalajara", i) for i in range(_g0)), _g0


def fill(s):
    return re.sub(r"\{(\w+)\}", lambda m: str(F[m.group(1)]), s)


VERSIONES = [("siapabot-reportes", "Recorrido"), ("siapabot-reportes-2", "Mapa por día"),
             ("siapabot-reportes-3", "Reloj"), ("siapabot-reportes-4", "Cuadritos"), ("siapabot-reportes-5", "Formas de mapa")]

RACHAS = """
    <section aria-labelledby="h-rachas">
      <h2 id="h-rachas" class="ih">Días seguidos con reportes</h2>
      <p class="lede">{r_col} ({r_mun}) tiene reportes {r_n} días seguidos, del {r_desde} al {r_hasta}: todos los días hasta el último de la lista, así que la racha pudo seguir. Ninguna otra colonia pasa de {r2_n}.</p>
      <p>Las 20 colonias con más días seguidos en que al menos un reporte las nombra. La barra es la racha más larga; los cuadritos claros, los otros días con reportes.</p>
      <ul class="claves"><li><span class="sw uno"></span>Días seguidos</li><li><span class="sw dia"></span>Otros días con reportes</li><li><span class="sw hueco"></span>{huecos_ambas}: ninguna lista tiene el canal «SIAPA» o «API-SIAPA»</li><li><span class="sw fuera"></span>Fuera de la lista del municipio</li></ul>
      <div id="rachas"></div>
      <p class="note">Una racha cuenta días con al menos un reporte: no dice que la colonia entera estuviera sin agua todo ese tiempo. Las listas cortan las rachas: {r_abiertas} de las 20 llegan al último día de su lista (Zapopan termina el {z_hasta}), y {r_tras_hueco} de Guadalajara empiezan el 30 de octubre, justo después de los dos días sin el canal API-SIAPA.</p>
    </section>"""

FUENTES = """
    <section class="aviso-datos" aria-labelledby="como-leer">
      <h2 id="como-leer" class="ih">Cómo leer estos datos</h2>
      <ul>
        <li><strong>Un reporte no es una casa.</strong> Una casa puede reportar varias veces y muchas no reportan. Estas listas no miden cuántas casas se quedaron sin agua.</li>
        <li><strong>No cubren las mismas fechas.</strong> La de Zapopan va del {z_desde} al {z_hasta}; la de Guadalajara, del {g_desde} al {g_hasta}. En «Un hueco en los mismos días» comparamos solo del {comun_desde} al {comun_hasta}: del primer al último día en que las dos tienen reportes del canal que cada una llama «SIAPA» o «API-SIAPA». Las dos terminan donde termina el periodo que pedimos.</li>
        <li><strong>La fecha es la de la lista.</strong> Ninguna de las dos dice si es cuando se registró el reporte o cuando se fue el agua.</li>
        <li><strong>«SIAPA» y «API-SIAPA»</strong> es lo que dice la columna de origen de cada lista. Ninguna explica qué es ese canal.</li>
        <li><strong>Una colonia sin reportes</strong> sale solo con su contorno: no quiere decir que haya tenido agua. Algunos nombres no están en el mapa del SIAPA tal como vienen escritos; esos reportes están en la tabla y no en el mapa.</li>
        <li>En Zapopan, {z_sin} reportes no traen colonia. En Guadalajara, {g_sin} no traen colonia y {g_fuera} son de colonias de otros municipios.</li>
      </ul>
      <p class="note"><strong>Fuentes.</strong> Zapopan: respuesta a la solicitud 140292426004981, oficio 11000000/CER.CIU/2026/0878 (<a href="/datos/zapopan-respuesta-140292426004981.pdf">PDF</a>, <a href="/datos/zapopan-reportes.csv">nuestra transcripción</a>). Guadalajara: respuesta a la solicitud 140284626008421, oficio DTBP/DAI/11078/2026 del 1 de diciembre de 2026 (<a href="/datos/guadalajara-reportes.csv">nuestra transcripción</a>, solo colonia, fecha y origen). No publicamos el PDF de Guadalajara porque trae la calle y, casi siempre, el número de cada casa. Conteos: <a href="/datos/siapabot-reportes.json">siapabot-reportes.json</a>.</p>
      <p class="note">¿Ves un error? Escríbenos a <a href="mailto:soporte@aguagdl.com">soporte@aguagdl.com</a>.</p>
    </section>
    <section aria-labelledby="busca-t">
      <h2 id="busca-t" class="ih">Todas las colonias</h2>
      <div id="buscador"></div>
    </section>"""

CLAVES = '<ul class="claves"><li><span class="sw uno"></span>El canal que la lista llama «SIAPA» (Zapopan) o «API-SIAPA» (Guadalajara)</li><li><span class="sw otro"></span>Los otros canales de cada lista</li></ul>'

INTRO = """
    <p class="kicker">Lo que entregaron por transparencia</p>
    <h1>{titulo}</h1>
    <p class="lede">{total} reportes de falta de agua que los Ayuntamientos de Zapopan ({z}) y Guadalajara ({g}) entregaron por la Plataforma Nacional de Transparencia, contados por colonia. No publicamos ninguna dirección.</p>"""

INTRO_R = INTRO.replace("""{total} reportes de falta de agua que los Ayuntamientos de Zapopan ({z}) y Guadalajara ({g}) entregaron por la Plataforma Nacional de Transparencia, contados por colonia.""",
    """Tres listas entregadas por la Plataforma Nacional de Transparencia: la del SIAPA ({s_total} reportes de su canal «SIAPABOT»), la del Ayuntamiento de Zapopan ({z}) y la del de Guadalajara ({g}). Muchos reportes están en dos listas; contados una sola vez, son entre {dist_lo} y {dist_hi}, en Zapopan, Guadalajara, Tlaquepaque y Tonalá.""")
RACHAS_R = (RACHAS.replace("en que al menos un reporte las nombra.", "en que al menos un reporte de las listas de Zapopan o Guadalajara las nombra.")
            .replace("{huecos_ambas}: ninguna lista tiene", "{huecos_ambas}: ni la lista de Zapopan ni la de Guadalajara tienen"))
FUENTES_R = (FUENTES
    .replace("""        <li><strong>No cubren las mismas fechas.</strong> La de Zapopan va""", """        <li><strong>Las listas se repiten en parte.</strong> Contamos una vez cada reporte que está en dos listas: en Guadalajara, mismo folio y misma hora; en Zapopan, el mismo reporte entra a su lista entre 0 y 3 minutos después de entrar a la del SIAPA, con otro folio. Por eso el total va de {dist_lo} a {dist_hi}: los {carga} reportes que Zapopan cargó de golpe el 1 de noviembre pueden ser repetidos o no. La gráfica por municipio los deja fuera; el resto de la página cuenta las listas de Zapopan y Guadalajara tal como vienen.</li>
        <li><strong>La lista del SIAPA no dice dónde.</strong> No trae colonia, calle ni municipio: el municipio sale de las letras del folio (SIAPAGDL, SIAPAZAP, SIAPATLQ, SIAPATON), que la lista no explica; {sin_mun} folios traen otras letras. Por eso el mapa y las colonias son solo de Zapopan y Guadalajara. En la lista del SIAPA, {nuevo} de los {s_total} reportes tienen estatus «nuevo».</li>
        <li><strong>Tlaquepaque y Tonalá tienen su propia escala de color</strong> en la gráfica por municipio, porque reportan mucho menos. Compara sus días entre sí, no contra Zapopan o Guadalajara.</li>
        <li><strong>No cubren las mismas fechas.</strong> La del SIAPA va del {s_inicio} al {s_hasta}; la de Zapopan,""")
    .replace("""al {z_hasta}; la de Guadalajara, del {g_desde} al {g_hasta}. En «Un hueco""", """al {z_hasta}; la de Guadalajara, del {g_desde} al {g_hasta}. La de Guadalajara tiene {g_sin_par} reportes del canal «API-SIAPA» sin par en la del SIAPA (mismo folio y misma hora): {g_sin_par_ini} son del {comun_desde}. En «Un hueco""")
    .replace("en que las dos tienen reportes del canal que cada una llama «SIAPA» o «API-SIAPA». Las dos terminan donde", "en que las de Zapopan y Guadalajara tienen reportes del canal que cada una llama «SIAPA» o «API-SIAPA». Esas dos terminan donde")
    .replace("Ninguna de las dos dice si es cuando", "Ninguna de las tres dice si es cuando")
    .replace("Ninguna explica qué es ese canal.</li>", "Ninguna explica qué es ese canal, pero {par_g} de los {g_siapa} reportes «API-SIAPA» de Guadalajara tienen el folio y la hora de un reporte de la lista «SIAPABOT» del SIAPA.</li>")
    .replace("""<p class="note"><strong>Fuentes.</strong> Zapopan:""", """<p class="note"><strong>Fuentes.</strong> SIAPA: respuesta a la solicitud 140279226001293, oficio UT/2709/2026 del 2 de diciembre de 2026 (<a href="/datos/siapa-reportes.csv">nuestra transcripción</a>: folio, fecha, municipio según las letras del folio, concepto y estatus; la tabla del SIAPA no trae encabezados). Zapopan:"""))
for _a, _b in ((INTRO, INTRO_R), (RACHAS, RACHAS_R)):
    assert _a != _b
assert FUENTES_R.count("{") - FUENTES.count("{") == 13, "a FUENTES replacement missed"

PAGES = {}

PAGES["siapabot-reportes"] = ("Más de 29 mil reportes de falta de agua, día por día", True, """
    <div class="relato" id="relato">
      <div class="escena">
        <div class="capa" data-c="cuenta"><div id="unidades1"></div></div>
        <div class="capa" data-c="cuatro"><h3>Reportes por día en cada municipio</h3><div id="cuatro1"></div></div>
        <div class="capa" data-c="dias"><h3>Reportes por día</h3><div id="espejo1"></div>""" + CLAVES + """</div>
        <div class="capa" data-c="comun"><h3>Del {comun_desde} al {comun_hasta}</h3><div id="espejo2"></div><ul class="claves"><li><span class="sw ventana"></span>Del primer al último día en que las listas de Zapopan y Guadalajara tienen ese canal</li></ul></div>
        <div class="capa mapa" data-c="mapa"><div class="puntos-mapa" id="mapa1" role="region" aria-label="Mapa de Zapopan y Guadalajara con los reportes por colonia"></div><ul class="keys sobre" id="ley1"></ul><p class="note" id="aviso1" role="status" hidden></p></div>
        <div class="capa" data-c="horas"><div class="relojes"><div><h3>Zapopan</h3><div id="relojZ"></div></div><div><h3>Guadalajara</h3><div id="relojG"></div></div></div>""" + CLAVES + """</div>
        <div class="capa" data-c="top"><div id="top1"></div></div>
      </div>
      <ol class="pasos">
        <li class="paso" data-c="cuenta"><div class="tarjeta">
          <p class="grande">Tres listas, cuatro municipios</p>
          <p>Cada cuadrito son 10 reportes, contados una vez. {par_g} reportes de la lista de Guadalajara están también en la del SIAPA, con el mismo folio y la misma hora al segundo; {par_z} de la de Zapopan aparecen en la suya entre 0 y 3 minutos después de estar en la del SIAPA. Zapopan cargó otros {carga} de golpe el 1 de noviembre desde las 19 h: probablemente repiten reportes del SIAPA de días anteriores, pero no se pueden emparejar, así que no los contamos aquí.</p>
          <p class="fuente">Solicitudes 140279226001293 (SIAPA), 140292426004981 (Zapopan) y 140284626008421 (Guadalajara).</p>
        </div></li>
        <li class="paso" data-c="cuatro"><div class="tarjeta">
          <p class="grande">Tlaquepaque y Tonalá, con su propia escala</p>
          <p>Más oscuro, más reportes. Tlaquepaque y Tonalá reportan mucho menos que Zapopan y Guadalajara, así que tienen su propia escala de color: un cuadro oscuro en Tonalá es un día con muchos reportes para Tonalá, no uno igual a un día oscuro en Zapopan. Sus días con más reportes: Tlaquepaque, el {tlq_pico_dia} ({tlq_pico}); Tonalá, el {ton_pico_dia} ({ton_pico}).</p>
          <p>De Tlaquepaque y Tonalá solo tenemos la lista del SIAPA, que empieza el {s_inicio} y casi no tiene reportes el 28 y el 29 de octubre ({flojo_28} y ninguno). De Zapopan, después del {z_hasta}, también solo la del SIAPA.</p>
        </div></li>
        <li class="paso" data-c="dias"><div class="tarjeta">
          <p class="grande">Guadalajara tiene dos picos</p>
          <p>De aquí en adelante, solo las listas de Zapopan y Guadalajara, que dicen la colonia, tal como vienen. Zapopan arriba, Guadalajara abajo. El día con más reportes en Zapopan fue el {z_pico_dia} ({z_pico}); en Guadalajara, el {g_pico_dia} ({g_pico}). El primer pico de Guadalajara empieza el mismo día en que aparece en su lista el canal «API-SIAPA» ({g_siapa_desde}); el segundo va del 6 al 14 de noviembre. La lista de Zapopan termina el {z_hasta}; la de Guadalajara sigue hasta el {g_hasta}.</p>
        </div></li>
        <li class="paso" data-c="comun"><div class="tarjeta">
          <p class="grande">Un hueco en los mismos días</p>
          <p>Entre el {comun_desde} y el {comun_hasta}, las listas de Zapopan y Guadalajara tienen reportes del canal «SIAPA» o «API-SIAPA»: {comun_z} reportes en Zapopan y {comun_g} en Guadalajara. Ninguna de las dos tiene reportes de ese canal el {huecos_ambas}; la de Zapopan tampoco el 30 y 31. La lista del SIAPA tiene {flojo_28} reportes el 28 y ninguno el 29. Las listas no explican por qué.</p>
        </div></li>
        <li class="paso" data-c="mapa"><div class="tarjeta">
          <p class="grande">Colonia por colonia</p>
          <p>Más azul, más reportes. En Zapopan, la colonia más nombrada es {z_top} ({z_top_n}); en Guadalajara, {g_top} ({g_top_n}). Pasa el cursor o toca una colonia para ver su cuenta.</p>
        </div></li>
        <li class="paso" data-c="horas"><div class="tarjeta">
          <p class="grande">Dos etiquetas, dos relojes</p>
          <p>Según las listas de los Ayuntamientos: en Zapopan, el canal «SIAPA» aparece en {z_canal_dias} de los {z_dias} días de la lista y se amontona entre las {z_canal_hora} y las {z_canal_hora}:59 ({z_canal_hora_n} reportes; {z_lote_n} de ellos el {z_lote_dia}, cuando el canal vuelve a la lista). En Guadalajara, el canal «API-SIAPA» aparece en {g_canal_dias} de {g_canal_span} días y a toda hora; su hora con más es la de las {g_hora} ({g_hora_n}).</p>
          <p class="fuente">La hora es la de cada lista.</p>
        </div></li>
        <li class="paso" data-c="top"><div class="tarjeta">
          <p class="grande">Las colonias más nombradas</p>
          <p>Las colonias con más reportes de cada municipio. Abajo puedes buscar la tuya entre todas.</p>
        </div></li>
      </ol>
    </div>""", """
  SB.datos().then((d) => {
    const una = (caja, fn) => { let hecho = false; return (capa, first) => { if (first || !hecho) { fn(); hecho = true; } }; };
    NC.relato(document.getElementById("relato"), { capas: {
      cuenta: una(null, () => SB.unidades(document.getElementById("unidades1"), d.cuatro.grupos.flat().map((m) => ({ n: d.cuatro.serie[m].reduce((s, v) => s + (v || 0), 0), et: m, cls: "" })))),
      cuatro: una(null, () => SB.cuatro(document.getElementById("cuatro1"), d)),
      dias: una(null, () => SB.espejo(document.getElementById("espejo1"), d)),
      comun: una(null, () => SB.espejo(document.getElementById("espejo2"), d, { marca: d.comun })),
      mapa: (capa, first) => { if (first) SB.mapa(document.getElementById("mapa1"), { leyenda: document.getElementById("ley1"), aviso: document.getElementById("aviso1") }).then((r) => { capa._r = r; }); else if (capa._r) capa._r.map.invalidateSize(); },
      horas: una(null, () => { SB.reloj(document.getElementById("relojZ"), d.horas.Zapopan, { centro: "Zapopan", uno: "Canal «SIAPA»" }); SB.reloj(document.getElementById("relojG"), d.horas.Guadalajara, { centro: "Guadalajara", uno: "Canal «API-SIAPA»" }); }),
      top: una(null, () => SB.top(document.getElementById("top1"), d, 10)),
    } });
    SB.buscador(document.getElementById("buscador"), d);
  }).catch((e) => { console.error(e); SB.falla(document.getElementById("relato")); });""")

PAGES["siapabot-reportes-2"] = ("Los reportes, día por día, sobre el mapa", True, """
    <p>Mueve el día o dale play: cada colonia se pinta con los reportes que la nombran hasta ese día. Las barras de abajo son los reportes de cada día, Zapopan arriba y Guadalajara abajo.</p>
    <div class="mapa-grande"><div class="puntos-mapa" id="mapa2" role="region" aria-label="Mapa de Zapopan y Guadalajara con los reportes acumulados por colonia hasta el día elegido"></div><ul class="keys sobre" id="ley2"></ul></div><p class="note" id="aviso2" role="status" hidden></p>
    <div class="control-dia"><button class="button" id="play" type="button">Reproducir</button><input id="dia" type="range" min="0" max="0" value="0" aria-label="Día"><output id="dia-t" for="dia"></output></div>
    <p class="cifras" id="acum" aria-live="polite"></p>
    <div class="mini" id="espejo3"></div>""" + CLAVES + """
    <p class="note">La lista de Zapopan termina el {z_hasta}: después de ese día, solo cambian las colonias de Guadalajara. Ninguna de las dos listas tiene reportes del canal «SIAPA» o «API-SIAPA» el {huecos_ambas}.</p>""", """
  SB.datos().then((d) => {
    const inp = document.getElementById("dia"), out = document.getElementById("dia-t"), acum = document.getElementById("acum"), btn = document.getElementById("play");
    inp.max = d.dias.length - 1; inp.value = d.dias.length - 1;
    const ac = { Zapopan: [], Guadalajara: [] };
    for (const m of Object.keys(ac)) { let s = 0; d.dias.forEach((_, i) => { s += d.serie[m].siapa[i] + d.serie[m].otros[i]; ac[m].push(s); }); }
    const serie = SB.espejo(document.getElementById("espejo3"), d, { alVer: false });
    let mapa = null, t = null;
    const pon = (k) => {
      inp.value = k; out.textContent = SB.dia(d.dias[k]); inp.setAttribute("aria-valuetext", SB.diaLargo(d.dias[k]));
      acum.innerHTML = `Hasta el ${SB.diaLargo(d.dias[k])}: <b>${SB.fmt(ac.Zapopan[k])}</b> reportes en Zapopan y <b>${SB.fmt(ac.Guadalajara[k])}</b> en Guadalajara.`;
      serie.hasta(k);
      if (mapa) mapa.pinta(k === d.dias.length - 1 ? null : k);
    };
    const para = () => { clearInterval(t); t = null; btn.textContent = "Reproducir"; acum.setAttribute("aria-live", "polite"); };
    btn.addEventListener("click", () => {
      if (t) return para();
      let k = +inp.value >= d.dias.length - 1 ? 0 : +inp.value;
      btn.textContent = "Pausa"; acum.setAttribute("aria-live", "off"); pon(k);
      // About nine seconds for the whole run, as /reportes' timeline.
      t = setInterval(() => { k++; if (k >= d.dias.length) return para(); pon(k); }, Math.max(200, 9000 / d.dias.length));
    });
    inp.addEventListener("input", () => { para(); pon(+inp.value); });
    SB.mapa(document.getElementById("mapa2"), { leyenda: document.getElementById("ley2"), aviso: document.getElementById("aviso2") }).then((r) => { mapa = r; pon(+inp.value); });
    pon(+inp.value);
    SB.buscador(document.getElementById("buscador"), d);
  }).catch((e) => { console.error(e); document.querySelectorAll(".control-dia, #espejo3, #acum").forEach((x) => { x.hidden = true; }); SB.falla(document.querySelector(".mapa-grande")); });""")

PAGES["siapabot-reportes-3"] = ("¿A qué hora llegan los reportes?", False, """
    <section aria-labelledby="h-reloj">
      <h2 id="h-reloj" class="ih">El reloj de cada lista</h2>
      <p>Cada rebanada es una hora del día; entre más larga, más reportes con esa hora en la lista. En Zapopan, el canal «SIAPA» aparece en {z_canal_dias} de los {z_dias} días y se amontona entre las {z_canal_hora} y las {z_canal_hora}:59 ({z_canal_hora_n} reportes; {z_lote_n} de ellos el {z_lote_dia}, cuando el canal vuelve a la lista). En Guadalajara, el canal «API-SIAPA» aparece en {g_canal_dias} de {g_canal_span} días y a toda hora; su hora con más es la de las {g_hora} ({g_hora_n}).</p>
      <div class="relojes"><div><h3>Zapopan</h3><div id="relojZ"></div></div><div><h3>Guadalajara</h3><div id="relojG"></div></div></div>""" + CLAVES + """
      <p class="note">La hora es la que trae cada lista. Ninguna dice si es la hora en que se registró el reporte. Que {z_lote_n} reportes de Zapopan tengan hora entre las {z_canal_hora} y las {z_canal_hora}:59 del {z_lote_dia} hace pensar que se cargaron de una vez; la lista no lo dice.</p>
    </section>
    <section aria-labelledby="h-semana">
      <h2 id="h-semana" class="ih">Día de la semana y hora</h2>
      <p>Cada cuadro es una hora de un día de la semana, todos los canales juntos; entre más oscuro, más reportes.</p>
      <h3>Zapopan</h3><div id="semanaZ"></div>
      <h3>Guadalajara</h3><div id="semanaG"></div>
    </section>
    <section aria-labelledby="h-dias">
      <h2 id="h-dias" class="ih">Y por día</h2>
      <div id="espejo4"></div>""" + CLAVES + """
    </section>""", """
  SB.datos().then((d) => {
    SB.reloj(document.getElementById("relojZ"), d.horas.Zapopan, { centro: "Zapopan", uno: "Canal «SIAPA»" });
    SB.reloj(document.getElementById("relojG"), d.horas.Guadalajara, { centro: "Guadalajara", uno: "Canal «API-SIAPA»" });
    SB.semana(document.getElementById("semanaZ"), d.semana.Zapopan, d.dias_semana, "Reportes de Zapopan por día de la semana y hora");
    SB.semana(document.getElementById("semanaG"), d.semana.Guadalajara, d.dias_semana, "Reportes de Guadalajara por día de la semana y hora");
    SB.espejo(document.getElementById("espejo4"), d, { marca: d.comun });
    SB.buscador(document.getElementById("buscador"), d);
  }).catch((e) => { console.error(e); SB.falla(document.querySelector("main")); });""")

PAGES["siapabot-reportes-4"] = ("Cada cuadrito, diez reportes", False, """
    <section aria-labelledby="h-cuadros">
      <h2 id="h-cuadros" class="ih">{total} reportes, de diez en diez</h2>
      <p>Azul: lo que la lista llama «SIAPA» o «API-SIAPA». Verde: los otros canales de cada lista (en Zapopan, «24/7», «Visores Zapopan», «GuaZap» y otros; en Guadalajara, «Teléfono 070», «GuaZap», «Presencial» y otros).</p>
      <div id="unidades4"></div>
    </section>
    <section aria-labelledby="h-top">
      <h2 id="h-top" class="ih">Las 15 colonias más nombradas de cada municipio</h2>
      <p>De {z_col} colonias distintas en la lista de Zapopan y {g_col} en la de Guadalajara, juntando las formas de escribir el mismo nombre.</p>
      <div id="top4"></div>
    </section>""", """
  SB.datos().then((d) => {
    const suma = (o, k) => o.filter(([x]) => x === k).reduce((s, [, v]) => s + v, 0);
    const zs = suma(d.origen.Zapopan, "SIAPA"), gs = suma(d.origen.Guadalajara, "API-SIAPA");
    SB.unidades(document.getElementById("unidades4"), [
      { n: zs, et: "Zapopan, canal «SIAPA»", cls: "" }, { n: d.total.Zapopan - zs, et: "Zapopan, otros canales", cls: "otro" },
      { n: gs, et: "Guadalajara, canal «API-SIAPA»", cls: "" }, { n: d.total.Guadalajara - gs, et: "Guadalajara, otros canales", cls: "otro" }]);
    SB.top(document.getElementById("top4"), d);
    SB.buscador(document.getElementById("buscador"), d);
  }).catch((e) => { console.error(e); SB.falla(document.querySelector("main")); });""")


PAGES["siapabot-reportes-5"] = ("Cinco formas de poner los reportes en el mapa", True, """
    <p>Los mismos datos, dibujados de cinco maneras. Elige una: el texto bajo el mapa dice qué muestra bien y qué no.</p>
    <div class="modos" role="group" aria-label="Forma del mapa" id="modos"></div>
    <div class="mapa-grande"><div class="puntos-mapa" id="mapa5" role="region" aria-label="Mapa de Zapopan y Guadalajara con los reportes por colonia"></div><ul class="keys sobre limpia" id="ley5"></ul></div>
    <p class="note nota-modo" id="nota5" aria-live="polite"></p>""", """
  const caja = document.getElementById("modos");
  caja.innerHTML = Object.entries(SB.MODOS).map(([k, m], i) => `<button type="button" class="chip" data-modo="${k}" aria-pressed="${i === 0}">${m.et}</button>`).join("");
  SB.mapas(document.getElementById("mapa5"), { leyenda: document.getElementById("ley5"), nota: document.getElementById("nota5") }).then((r) => {
    if (!r) return;
    caja.addEventListener("click", (e) => {
      const b = e.target.closest("[data-modo]");
      if (!b) return;
      caja.querySelectorAll("[data-modo]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      r.modo(b.dataset.modo);
    });
  }).catch((e) => { console.error(e); SB.falla(document.querySelector(".mapa-grande")); });
  SB.datos().then((d) => SB.buscador(document.getElementById("buscador"), d)).catch(() => {});""")


def page(slug, titulo, mapa, body, js):
    head = base[:base.index("</head>")]
    head = re.sub(r"<title>.*?</title>", f"<title>{titulo} · Agua GDL</title>", head)
    indexada = slug == "siapabot-reportes"
    desc = fill("Más de 29 mil reportes de falta de agua en Zapopan, Guadalajara, Tlaquepaque y Tonalá, de tres listas que el SIAPA y los Ayuntamientos de Zapopan y Guadalajara entregaron por transparencia, contados una vez, por día, colonia y hora." if indexada
                else "{total} reportes de falta de agua que los Ayuntamientos de Zapopan y Guadalajara entregaron por transparencia, contados por colonia, día y hora.")
    head = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + desc, head)
    og = "Zapopan, Guadalajara, Tlaquepaque y Tonalá" if indexada else "Zapopan y Guadalajara"
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r"\g<1>Reportes de falta de agua: " + og, head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', r"\g<1>" + desc, head)
    head = re.sub(r"<style>\n/\* Propuesta 3.*?</style>\n", "", head, flags=re.S)
    if not mapa:
        head = head.replace('<link rel="stylesheet" href="/vendor/leaflet-1.9.4/leaflet.css">\n', "")
    head = head.replace('<link rel="stylesheet" href="/nocuadra-lab.css">', '<link rel="stylesheet" href="/nocuadra-lab.css">\n<link rel="stylesheet" href="/siapabot.css">')
    i = base.index('<header class="top">')
    header = base[i:base.index("</header>", i) + len("</header>")].replace(' aria-current="page"', "")
    if slug == "siapabot-reportes":
        head = head.replace('<meta name="robots" content="noindex, nofollow">', f'<link rel="canonical" href="https://aguagdl.com/{slug}">')
        header = header.replace('<a href="/siapabot-reportes">', '<a href="/siapabot-reportes" aria-current="page">')
    footer = base[base.index("  <footer>"):base.index("</footer>") + len("</footer>")]
    cur = ' aria-current="page"'
    nav = '<nav class="versiones" aria-label="Versiones de esta página"><span class="et">Versiones</span>' + "".join(
        f'<a href="/{s}"{cur if s == slug else ""}><b>{k + 1}</b><span>{t}</span></a>' for k, (s, t) in enumerate(VERSIONES)) + "</nav>"
    scripts = ('<script src="/vendor/leaflet-1.9.4/leaflet.js"></script>\n<script src="/mapa.js"></script>\n' if mapa else '<script src="/mapa.js"></script>\n')
    scripts += '<script src="/nocuadra-lab.js"></script>\n<script src="/siapabot.js"></script>\n<script>\n(() => {' + js + "\n})();\n</script>\n"
    scripts += '<script>SB.datos().then((d) => SB.rachas(document.getElementById("rachas"), d, 20)).catch((e) => { console.error(e); SB.falla(document.getElementById("rachas")); });</script>\n'
    scripts += '<script>(() => { const b = document.querySelector(".versiones"), a = b && b.querySelector("[aria-current]"); if (a) b.scrollLeft = a.offsetLeft - (b.clientWidth - a.offsetWidth) / 2; })();</script>\n'
    intro, rachas, fuentes = (INTRO_R, RACHAS_R, FUENTES_R) if indexada else (INTRO, RACHAS, FUENTES)
    main = fill(intro.replace("{titulo}", titulo)) + fill(body) + fill(rachas) + fill(fuentes)
    return f"{head}</head>\n<body>\n<div class=\"wrap\">\n  {header}\n\n  {nav}\n  <main>{main}\n  </main>\n\n{footer}\n</div>\n{scripts}</body>\n</html>\n"


def main():
    stale = []
    for slug, (titulo, mapa, body, js) in PAGES.items():
        out = WEB / f"{slug}.html"
        text = page(slug, titulo, mapa, body, js)
        if "{" in re.sub(r"<script.*?</script>|<style.*?</style>", "", text, flags=re.S).replace("{{", ""):
            left = re.findall(r"\{\w+\}", re.sub(r"<script.*?</script>|<style.*?</style>", "", text, flags=re.S))
            if left:
                sys.exit(f"{slug}: unfilled {left}")
        if "--check" in sys.argv:
            if not out.exists() or out.read_text(encoding="utf8") != text:
                stale.append(slug)
            continue
        out.write_text(text, encoding="utf8")
        print("wrote", out.relative_to(WEB.parent))
    if stale:
        sys.exit(f"stale: {stale}: run python3 experiments/siapabot/gen.py")
    if "--check" in sys.argv:
        print(f"{len(PAGES)} pages up to date")


if __name__ == "__main__":
    main()
