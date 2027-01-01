#!/usr/bin/env python3
"""Arma film.html, la película del panel de Agua GDL (3 dic 2026), desde guion-v3.html.

Lee cada «texto» tal cual del guion, comprueba cada cifra y cada cita contra su archivo (el repo al
e905f4d0, los archivos de research/ en disco) y se detiene si algo no cuadra. Escribe film.html y
cuadros.md (la tabla de cuadros). Uso: python3 build.py
"""
import csv, datetime as dt, hashlib, html, io, json, math, re, struct, subprocess, sys, tempfile, unicodedata
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
COMMIT = "e905f4d0"
GUION = AQUI / "guion-v3.html"
SHA_APROBADO = "1d610d4653d98444615471b4fcb57e1b6475ea576f6a8d40eec7dad7cc6807e4"  # guion-v3.html que Ricardo aprobó el 30 nov
CARRUSEL = REPO / ".claude/worktrees/carrusel/experiments/carrusel/out/21-ciudad-granja"
FPS = 30

CHEQUEOS = []


def ok(cond, que):
    CHEQUEOS.append(que)
    if not cond:
        sys.exit(f"ALTO: no cuadra: {que}")


def git(path, binario=False):
    r = subprocess.run(["git", "-C", str(REPO), "show", f"{COMMIT}:{path}"], capture_output=True)
    if r.returncode:
        sys.exit(f"ALTO: no está {path} en {COMMIT}")
    return r.stdout if binario else r.stdout.decode("utf-8")


def archivo_del_commit(path):
    """Ruta en disco de un archivo del sitio, si es idéntico al del commit (se sirve por file://)."""
    blob = subprocess.run(["git", "-C", str(REPO), "rev-parse", f"{COMMIT}:{path}"], capture_output=True, text=True).stdout.strip()
    disco = subprocess.run(["git", "-C", str(REPO), "hash-object", path], capture_output=True, text=True).stdout.strip()
    ok(blob and blob == disco, f"{path}: el archivo en disco es el del {COMMIT}")
    return (REPO / path).as_uri()


def texto_de(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    h = re.sub(r"<br\s*/?>", "\n", h)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()


def junta(s):
    return re.sub(r"\s+", " ", s).strip()


def norm(s):
    s = re.sub(r"[̀-ͯ]", "", unicodedata.normalize("NFD", s)).upper()
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


def fold(s):  # como web/mapa.js
    n = norm(s)
    for p in ["COLONIA ", "COL ", "FRACCIONAMIENTO ", "FRACC ", "FRAC "]:
        if n.startswith(p):
            return n[len(p):]
    return n


def segundos(mmss):
    m, s = mmss.split(":")
    return int(m) * 60 + int(s)


def miles(n):
    return f"{n:,}"


# ---------------------------------------------------------------- guion
fuente_guion = GUION.read_text(encoding="utf-8")
SHA = hashlib.sha256(GUION.read_bytes()).hexdigest()
i = fuente_guion.index("const BEATS")
BEATS, _ = json.JSONDecoder().raw_decode(fuente_guion[fuente_guion.index("[", i):])
B = {b["id"]: b for b in BEATS}
print(f"guion-v3.html sha256 {SHA}")
if SHA_APROBADO is None:
    print("AVISO: la v3 del guion aún no está aprobada; esta película es un borrador para las vistas previas")
elif SHA != SHA_APROBADO:
    sys.exit("ALTO: el guion cambió desde que Ricardo lo aprobó")
for b in BEATS:
    a, z = b["t"].split("–")
    b["a"], b["b"] = segundos(a), segundos(z)
# Ricardo, 1 dic, sobre la v3 aprobada: «update the map with the guadalajara data also add another slide for the
# streaks, add the top three colonias from guadalajara and zapopan». El guion aprobado no se toca (su sha sigue
# arriba); los cambios viven aquí: b26 cambia su texto y su mapa, y b26r entra después, de 10 s. Todo lo que sigue se recorre.
DUR_R = 10
B["b26"].update(
    texto="<b>20,093 reportes</b> por falta de agua en Zapopan y Guadalajara<br>15 de octubre – 19 de noviembre<br>"
          "<span class='que'>Listas de cada municipio · la de Zapopan llega al 4 nov · el mapa muestra los 13,900 de colonias que están en el mapa del SIAPA</span>",
    fuente="aguagdl.com/datos/siapabot-reportes.json (pipelines/siapabot_reportes.py, en disco): Zapopan 9,828 (solicitud 140292426004981) "
           "y Guadalajara 10,265 (solicitud 140284626008421, oficio DTBP/DAI/11078/2026); en el mapa del SIAPA, Zapopan 5,986 y Guadalajara 7,914; "
           "más reportes: Lomas de la Primavera 533, Ciudad Granja 472, Monumental 390, Santa Ana Tepetitlán 374, Guadalupe Inn 362; también se nombra Jardines de la Cruz 320; mapa de calor: núcleo gaussiano de 0.6 km por colonia (las de varios polígonos reparten por área), leyenda «densidad suavizada · reportes por km²», 0, 100 y 400+ (máximo medido 399) · "
           "cambio del 1 dic: entra Guadalajara (Ricardo)",
    que="Fondo tinta con las colonias de Zapopan y Guadalajara del mapa del SIAPA. A la izquierda corre la «fecha en la lista» del 15 oct al 19 nov; "
        "un mapa de calor crece con los reportes acumulados (densidad en reportes por km², escala fija con leyenda) y un contador, «reportes en el mapa», suma hasta 13,900; "
        "los días con muchos reportes nuevos sueltan anillos dorados. Al final se nombran las cinco con más y Jardines de la Cruz, cada una con una onda, y el mapa se queda 4 s más.",
)
# Ricardo, 1 dic: «leave also the final stage for longer»: el mapa completo se queda 4 s más.
HOLD26 = 4
B["b26"]["b"] += HOLD26
for x in BEATS[BEATS.index(B["b26"]) + 1:]:
    x["a"] += HOLD26; x["b"] += HOLD26
NUEVA = {"id": "b26r", "n": B["b26"]["n"] + 1, "t": "", "a": B["b26"]["b"], "b": B["b26"]["b"] + DUR_R,
         "texto": "<b>Días seguidos con reportes</b><br>Las tres colonias con más días seguidos en cada lista<br>"
                  "<span class='que'>Un día cuenta si la lista trae al menos un reporte de la colonia · la de Zapopan termina el 4 nov · "
                  "empata en 19 días Hacienda del Tepeyac (Zapopan)</span>",
         "fuente": "aguagdl.com/datos/siapabot-reportes.json, «racha» de cada colonia (pipelines/siapabot_reportes.py): Guadalajara, Jardines de la Cruz 21 días "
                   "(30 oct – 19 nov), Belisario Domínguez 19 (30 oct – 17 nov), San Martín 19 (30 oct – 17 nov); Zapopan, Guadalupe Inn 20 (16 oct – 4 nov), "
                   "Chapalita Inn 20 (16 oct – 4 nov), Lomas de la Primavera 19 (17 oct – 4 nov), empatada con Hacienda del Tepeyac 19; el empate se rompe por reportes. "
                   "Como en /siapabot-reportes · cambio del 1 dic (Ricardo)",
         "que": "Fondo crema; dos grupos, Guadalajara y Zapopan, con tres renglones cada uno: el nombre y «días seguidos», y una pista de los 36 días "
                "(15 oct – 19 nov) con un punto pálido por cada día con reportes y una barra cobalto que crece sobre la racha; la pista de Zapopan "
                "va rayada después del 4 nov, «sin lista»."}
k = BEATS.index(B["b26"]) + 1
for x in BEATS[k:]:
    x["a"] += DUR_R; x["b"] += DUR_R; x["n"] += 1
BEATS.insert(k, NUEVA)
B["b26r"] = NUEVA
# Ricardo, 2 dic: «show a bar chart with the total numbers of reports, including gdl and zapopan»: los reportes por municipio de
# las tres listas juntas (research/…/consolidado, consolidar.py), entre el mapa y las rachas, de 8 s. Texto aprobado el 2 dic (sin «juntas y sin repetidos»). El mapa no cambia: la
# lista junta solo suma reportes sin colonia.
DUR_M = 8
MUNICIPIOS = {"id": "b26m", "n": B["b26r"]["n"], "t": "", "a": B["b26r"]["a"], "b": B["b26r"]["a"] + DUR_M,
              "texto": "<b>29,316 reportes</b> en cuatro municipios<br>Las listas de Zapopan, Guadalajara y el SIAPA<br>"
                       "<span class='que'>15 oct – 19 nov · Tlaquepaque y Tonalá solo vienen en la lista del SIAPA, desde el 23 oct, "
                       "y Zapopan después del 4 nov también · un reporte no es una casa</span>",
              "fuente": "Las tres listas juntas, sin los reportes que aparecen en dos (research/transparency/verification-2026-12-02-answers/consolidado, "
                        "consolidar.py): SIAPA, solicitud 140279226001293 (oficio UT/2709/2026), 21,740 reportes del SIAPABOT del 23 oct al 19 nov, "
                        "municipio por las letras del folio; Zapopan 140292426004981; Guadalajara 140284626008421. Zapopan 13,784, Guadalajara 10,481, "
                        "Tlaquepaque 2,779, Tonalá 2,272; fuera, 585 de Zapopan marcados como probable duplicado (carga masiva del 1 nov) y 16 sin municipio · "
                        "cambio del 2 dic (Ricardo)",
              "que": "Cuatro barras, una por municipio, que crecen de mayor a menor con su cifra; el total rueda en el título."}
k = BEATS.index(B["b26r"])
for x in BEATS[k:]:
    x["a"] += DUR_M; x["b"] += DUR_M; x["n"] += 1
BEATS.insert(k, MUNICIPIOS)
B["b26m"] = MUNICIPIOS
# Ricardo, 1 dic: «add the slide saying where we got our data from we should only add the logos, add the PNT logo the siapa
# bot logo the 24/7 logo and the other logos if you can find them». Entra antes del mapa, de 7 s. Los logos y de dónde
# salió cada uno: datos/logos/README.md. La Línea 24/7, Visores Zapopan y el 070 no tienen logo propio: van con su nombre.
DUR_F = 7
FUENTES = {"id": "b26f", "n": B["b26"]["n"], "t": "", "a": B["b26"]["a"], "b": B["b26"]["a"] + DUR_F,
           "texto": "<b>De dónde salen estos reportes</b>",
           "fuente": "Solicitudes por la Plataforma Nacional de Transparencia: Zapopan 140292426004981 y Guadalajara 140284626008421. "
                     "Canales en la columna «Origen» de cada lista: Zapopan, 24/7 5,362, SIAPA 3,602, Visores Zapopan 489, GuaZap 240 y 135 de otras "
                     "cinco áreas; Guadalajara, API-SIAPA 9,666, Teléfono 070 372, GuaZap 211 y 16 de otros tres. Ninguna lista dice que «SIAPA» o "
                     "«API-SIAPA» sea el SIAPABOT; lo leemos así porque el canal empieza el 23 oct, cuando el SIAPA presentó el bot · cambio del 1 dic (Ricardo)",
           "que": "Fondo crema. Arriba, el logo de la Plataforma Nacional de Transparencia; dos líneas bajan a los logos de los gobiernos de Zapopan "
                  "y Guadalajara, y bajo cada uno, los canales de su lista: logos de SIAPABOT y GuaZap, y en texto la Línea 24/7, Visores y el 070."}
k = BEATS.index(B["b26"])
for x in BEATS[k:]:
    x["a"] += DUR_F; x["b"] += DUR_F; x["n"] += 1
BEATS.insert(k, FUENTES)
B["b26f"] = FUENTES
# Ricardo, 2 dic: «add another slide at the end … that it's available for everybody to use»: los CSV de Zapopan y
# Guadalajara, la skill transparencia y los datos del amoniaco de Tlajomulco, para un público de analistas de datos.
DUR_D = 15
REPO_URL = "github.com/Ricardope3/agua-gdl"
SKILL_URL = REPO_URL + "/tree/main/.claude/skills/transparencia"
DATOS_ABIERTOS = {"id": "b31", "n": B["b30"]["n"] + 1, "t": "", "a": B["b30"]["b"], "b": B["b30"]["b"] + DUR_D,
                  "texto": "<b>Los datos son de todos: úsenlos</b>"
                           "<br>Los reportes oficiales de Zapopan y Guadalajara, en CSV<br>aguagdl.com/siapabot-reportes"
                           "<br>El amoniaco de Tlajomulco mes por mes, en CSV, y los oficios del SIAPA<br>aguagdl.com/tlajomulco"
                           f"<br>La skill de Claude con la que escribimos las solicitudes de transparencia<br>Repositorio: {REPO_URL}<br>Skill: {SKILL_URL}"
                           "<br><span class='que'>Cada página dice de qué solicitud y qué oficio sale cada dato · "
                           "el PDF de Guadalajara no se publica porque trae domicilios</span>",
                  "fuente": "web/siapabot-reportes.html liga /datos/zapopan-reportes.csv y /datos/guadalajara-reportes.csv y dice que el PDF de "
                            "Guadalajara no se publica porque trae la calle y el número de cada casa; web/tlajomulco.html liga "
                            "/datos/siapa-dg-135-2026-amoniacal.csv (74 meses leídos del Gráfico 1 del oficio DG-135/2026) y los PDF de los oficios; "
                            ".claude/skills/transparencia/SKILL.md en el repositorio público · cambio del 2 dic (Ricardo)",
                  "que": "Fondo crema, logo arriba; tres renglones, cada uno con qué es y su dirección en cobalto, y la nota al pie."}
BEATS.append(DATOS_ABIERTOS)
B["b31"] = DATOS_ABIERTOS
# Ricardo, 2 dic: «remove this slide» (b29, correcciones y perfil de Instagram). Su escena se sigue armando y comprobando, pero no sale;
# las que vienen después se recorren lo que duraba.
k = BEATS.index(B["b29"]); DUR_29 = B["b29"]["b"] - B["b29"]["a"]
for x in BEATS[k + 1:]:
    x["a"] -= DUR_29; x["b"] -= DUR_29; x["n"] -= 1
BEATS.pop(k)
# Ricardo, 2 dic: «this should be the last slide»: el cierre (b30, aguagdl.com e Instagram) va después de los datos abiertos (b31)
c, d = B["b30"], B["b31"]
ok(BEATS[-2:] == [c, d], "b30 y b31 son las dos últimas antes de cambiarlas")
d["a"], d["b"], c["a"], c["b"] = c["a"], c["a"] + (d["b"] - d["a"]), c["a"] + (d["b"] - d["a"]), d["b"]
c["n"], d["n"] = d["n"], c["n"]
BEATS[-2:] = [d, c]
for x, y in zip(BEATS, BEATS[1:]):
    ok(x["b"] == y["a"], f"{x['id']} termina donde empieza {y['id']}")
DUR = BEATS[-1]["b"]
ok(BEATS[0]["a"] == 0, "la película empieza en 0")
for b in BEATS:
    if "class='nc'" in b["texto"]:
        print(f"AVISO: {b['id']} trae un hueco en su texto")

# ---------------------------------------------------------------- datos
PUB = json.loads(git("web/publicaciones.json"))["publicaciones"]
COM = [p for p in PUB if p.get("tipo") == "comentario"]
ROT = json.loads(git("api/data/rotation.json"))
COLS = json.loads(git("api/data/colonias.json"))
ZR = json.loads(git("web/datos/zapopan-reportes.json"))
ZRC = list(csv.DictReader(io.StringIO(git("web/datos/zapopan-reportes.csv"))))
PIPAS = list(csv.DictReader(io.StringIO(git("web/datos/zapopan-pipas-por-dia.csv"))))
AMON = list(csv.DictReader(io.StringIO(git("web/datos/siapa-dg-135-2026-amoniacal.csv"))))
TOPO = json.loads(git("web/colonias_siapa.topo.json"))
TLAJ_H = git("web/tlajomulco.html")
TLAJ = texto_de(TLAJ_H)
ALT = {m.group(1): html.unescape(m.group(2)) for m in re.finditer(r'<img src="/img/documentos/([a-z0-9-]+)\.png"[^>]*?alt="([^"]*)"', TLAJ_H)}
ZAP = texto_de(git("web/zapopan.html"))
NOC = texto_de(git("web/nocuadra.html"))
FOTOS_H = git("web/fotos.html")
CORR_H = git("web/correcciones.html")
QUIEN = texto_de(git("web/quien-somos.html"))
INDEX = git("web/index.html")
PROMESAS = texto_de(git("web/promesas.html"))
MSGS = git("api/internal/bot/messages.go")
CAP26 = junta((REPO / "research/transparency/public-sources/2026-11-26-siapa-rotacion.txt").read_text(encoding="utf-8"))
CAP02 = texto_de((REPO / "research/transparency/verification-2026-11-03/captures/01-capture-register/rotacion-home.html").read_text(encoding="utf-8"))
CAP15 = texto_de((REPO / "research/transparency/public-sources/2026-10-15-siapa-rotacion.html").read_text(encoding="utf-8"))


def lineas(bid):
    return B[bid]["texto"].split("<br>")


def sin_marcas(s):
    return junta(texto_de(s))


# b01, b30
ok("t.me/AvisoAguaGDLbot" in INDEX, "b30: el sitio liga t.me/AvisoAguaGDLbot")
ok("@AvisoAguaGDLbot" in B["b30"]["texto"] and "@aguagdl.com.mx" in B["b30"]["texto"], "b30: Telegram e Instagram como los dio Ricardo")

# b04
ok("iniciará el jueves 15 de octubre" in CAP15, "b04: el comunicado del SIAPA del 15 oct dice que la rotación inicia el jueves 15")
ok("627 de ellas abastecidas desde la planta 1 de Miravalle y que actualmente forman parte de la rotación" in PROMESAS, "b04: 627 colonias en la rotación (comunicado del SIAPA, 25 nov, en /promesas)")
ok("únicamente a los hogares suministrados por la Planta Potabilizadora No. 1, que representan el 40% de los hogares de la ciudad" in CAP26, "b04: 40 % de los hogares (página de la rotación, 26 nov)")
ok("627 colonias · 40 % de los hogares" in B["b04"]["texto"], "b04: el texto dice 627 y 40 %")

# b05
ok("Cada zona tendrá de 2 a 3 racionamientos por semana por máximo un día" in CAP02, "b05: «2 a 3 racionamientos por semana» en la captura del 2 nov")
ok("Cada zona tendrá de 3 a 4 racionamientos por semana por máximo un día" in CAP26, "b05: «3 a 4 racionamientos por semana» en la captura del 26 nov")
ok("No serán cortes totales." in CAP26, "b05: «No serán cortes totales.» en la captura del 26 nov")

# b06: Siker se leyó en vivo; la cifra está publicada con su fuente en /folleto
FOLLETO = texto_de(git("web/folleto.html"))
ok("94 colonias sin agua o con un caudal mínimo, el 15 % de las 627 de la rotación, reconoció la CEA el 19 de octubre, según Siker" in FOLLETO, "b06: 94 colonias, la CEA, 19 oct, según Siker (/folleto)")
ok(round(94 / 627 * 100) == 15, "b06: 94 de 627 redondea a 15 %")

# b09
granja = [c for c in COLS if c["name"] == "CIUDAD GRANJA"]
ok(len(granja) == 1 and granja[0]["municipio"] == "ZAPOPAN" and granja[0]["zones"] == [6], "b09: Ciudad Granja (Zapopan) es de la zona 6 en api/data/colonias.json")
ok(ROT["start"] == "2026-10-15" and ROT["skip"] == [] and ROT["extra"] == [], "b09: la rotación empezó el 15 oct, sin días saltados ni agregados")
prev = ROT["previous"]
ok(len(prev) == 1 and prev[0]["until"] == "2026-11-03" and prev[0]["zones"]["6"] == ["mon", "fri"], "b09: hasta el 3 nov la zona 6 tenía corte lunes y viernes")
D = dt.date
ok(D(2026, 10, 16).weekday() == 4 and D(2026, 10, 19).weekday() == 0, "b09: el 16 oct de 2026 es viernes y el 19 lunes")
ok(D(2026, 10, 15).weekday() == 3 and D(2026, 10, 8).weekday() == 3, "b09: el 8 y el 15 oct de 2026 son jueves")
ok([d.day for d in (D(2026, 10, 8) + dt.timedelta(n) for n in range(15)) if d >= D(2026, 10, 15) and d.weekday() in (0, 4)] == [16, 19], "b09: entre el 8 y el 22 oct, la zona 6 tuvo corte el 16 y el 19")
ok((D(2026, 10, 22) - D(2026, 10, 8)).days + 1 == 15, "b09: del 8 al 22 oct son 15 días")
somos = [p for p in PUB if p["quien"] == "Somos El Medio" and "15 días sin agua en Ciudad Granja, Zapopan" in p["cita"]]
ok(len(somos) == 1 and somos[0]["fecha"] == "2026-10-22", "b09: cita de Somos El Medio del 22 oct en publicaciones.json")
mural = [p for p in PUB if p["quien"] == "Mural" and "ar3300275" in p["url"] and "desde el pasado 8 de octubre" in p["cita"]]
ok(len(mural) == 1 and mural[0]["fecha"] == "2026-10-22", "b09: Mural, 22 oct: «desde el pasado 8 de octubre»")
ok("«15 días sin agua en Ciudad Granja, Zapopan…»" in B["b09"]["texto"], "b09: la cita en pantalla es el inicio del título")

# b07, b13 (fechas de commits, hora de Guadalajara según su propio huso)
def fecha_commit(c):
    return subprocess.run(["git", "-C", str(REPO), "show", "-s", "--format=%ad", "--date=short", c], capture_output=True, text=True).stdout.strip()
ok(fecha_commit("38de2f18") == "2026-10-13", "b07: el primer commit es del 13 oct")
ok(fecha_commit("5a910ab9") == "2026-10-20", "b13: el commit de las quejas es del 20 oct")
ok("func msgTelegramReminder" in MSGS, "b08: el bot de Telegram tiene su recordatorio")

# b17
ok(len(COM) == 2113, f"b17: 2,113 comentarios ({len(COM)})")
padres = {p["en"]["url"] for p in COM}
ok(len(padres) == 282, f"b17: 282 publicaciones de origen ({len(padres)})")
por_cuenta = Counter(p["en"]["quien"] for p in COM)
ok(por_cuenta["SIAPA Guadalajara"] == 826, "b17: 826 bajo publicaciones del SIAPA")
red = Counter(p["red"] for p in COM)
ok(red == Counter({"facebook": 1851, "x": 174, "web": 88}), f"b17: por red 1,851 / 174 / 88 ({dict(red)})")
ok(all("tiktok.com" in p["url"] for p in COM if p["red"] == "web"), "b17: los 88 «web» son de TikTok")
TOP5 = por_cuenta.most_common(5)
ok([n for _, n in TOP5] == [826, 395, 190, 136, 109], f"b17: las cinco cuentas con más comentarios ({TOP5})")
ok("1,851 en Facebook, 174 en X y 88 en TikTok" in B["b17"]["texto"], "b17: el desglose en pantalla")

# b18
CITAS18 = [("Colonia Santa Cecilia lleva 15 dias sin agua!", "2026-10-19", "19 oct"),
           ("En mi colonia el tizate y tenemos dos semanas sin agua", "2026-10-20", "20 oct"),
           ("Tenemos 11 días sin una gota de agua en chapalita inn", "2026-10-22", "22 oct"),
           ("MAS DE 30 DIAS SIN AGUA .\n!!!!CIUDAD GRANJA SIN AGUA !!!!", "2026-11-07", "7 nov")]
for c, f, d in CITAS18:
    h = [p for p in COM if c in p["cita"]]
    ok(len(h) == 1 and h[0]["fecha"] == f and h[0]["en"]["quien"] == "SIAPA Guadalajara", f"b18: «{c[:30]}…» tal cual, {d}, bajo el SIAPA")
    ok(f"«{c.replace(chr(10), '<br>')}» <span class='que'>{d}</span>" in B["b18"]["texto"], f"b18: la tarjeta «{c[:20]}…» lleva su fecha")

# b20 (método de la portada, web/index.html:456–476)
DIAS_K = {}
for p in PUB:
    for k in p["colonias"]:
        DIAS_K[k] = max(DIAS_K.get(k, 0), p.get("dias") or 0)
ok(len(PUB) == 2562, "b20: 2,562 notas, publicaciones y comentarios")
ok(len(DIAS_K) == 420, "b20: 420 colonias")
ok(sum(1 for v in DIAS_K.values() if v >= 7) == 252, "b20: 252 con al menos un reporte de 7 días o más")

# b21
ok("244 fotos y videos que publicaron 66 medios, grupos y cuentas de vecinos" in texto_de(FOTOS_H), "b21: 244 y 66 en /fotos")
TILES = []
for trozo in FOTOS_H.split('<a class="t ')[1:]:
    src = re.search(r'<img src="([^"]+)"', trozo)
    cap = re.search(r'<span class="cap"><b>([^<]*)</b>(?:<small>([^<]*)</small>)?', trozo)
    TILES.append((src.group(1) if src else None, html.unescape(cap.group(1)) if cap else "", html.unescape(cap.group(2) or "") if cap else ""))
ok(len(TILES) == 244, f"b21: /fotos publica 244 cuadros ({len(TILES)})")
TILE = {s: (b, sm) for s, b, sm in TILES if s}

# b22, b24
import xlrd  # noqa: E402
hoja = xlrd.open_workbook(str(REPO / "research/transparency/mis_solicitudes-2026-11-27b.xls")).sheet_by_index(0)
enc = [hoja.cell_value(0, c) for c in range(hoja.ncols)]
filas = [dict(zip(enc, [hoja.cell_value(r, c) for c in range(hoja.ncols)])) for r in range(1, hoja.nrows)]
ok(len(filas) == 173 and len({f["No. de folio"] for f in filas}) == 173, "b24: 173 solicitudes, 173 folios distintos")
ok(len({f["Institución"] for f in filas}) == 36, "b24: 36 instituciones")
ok(sum(1 for f in filas if "SIAPA" in f["Institución"] or "Sistema Intermunicipal" in f["Institución"]) == 49, "b24: 49 al SIAPA")
est = Counter(f["Estatus"] for f in filas)
ok(est["Terminada"] == 73 and sum(v for k, v in est.items() if k.startswith("En proceso")) == 100 and sum(est.values()) == 173, f"b24: 73 terminadas y 100 en proceso ({dict(est)})")
rec = sorted(dt.datetime.strptime(f["Fecha de recepción"], "%d/%m/%Y").date() for f in filas)
ok(rec[0] == D(2026, 10, 16), f"b22: la primera solicitud se recibió el 16 oct ({rec[0]})")

# b25
ok("«45 pipas y 100 cisternas comunitarias»" in ZAP and "El 19 de octubre de 2026 el Gobierno de Zapopan anunció" in ZAP, "b25: lo prometido el 19 oct (/zapopan)")
ok("Lo entregado, oficios del 6 y 12 de noviembre 34 pipas · 49 cisternas" in NOC, "b25: 34 pipas y 49 cisternas, oficios del 6 y 12 nov (/nocuadra)")
ok("lograr materializar un sistema de 45 pipas y 100 cisternas comunitarias" in ZAP and "meta por «materializar»" in NOC, "b25: «materializar»")
ok("los números son nuestra lectura de las etiquetas de la gráfica" in ZAP, "b25: /zapopan dice que los valores por día son su lectura")
PIPAS_D = [(r["dia"], int(r["pipas"])) for r in PIPAS]
ok(len(PIPAS_D) == 20 and PIPAS_D[0][0] == "2026-10-15" and PIPAS_D[-1][0] == "2026-11-03", "b25: 20 días de pipas, 15 oct – 3 nov")
ok(max(n for _, n in PIPAS_D) == 34 and max(n for _, n in PIPAS_D) < 45, "b25: el día con más tuvo 34, menos de 45")
ok(100 - 49 == 51, "b25: 51 = 100 − 49")
ok("lectura nuestra de su gráfica" in B["b25"]["texto"], "b25: el texto dice que las 34 son lectura nuestra")

# b26
ok(ZR["total"] == 9828 and len(ZRC) == 9828, "b26: 9,828 reportes")
ok(ZR["desde"] == "2026-10-15" and ZR["hasta"] == "2026-11-04", "b26: del 15 oct al 4 nov")
ok(ZR["sin_colonia"] == 1936 and ZR["en_mapa"] == 5986, "b26: 1,936 sin colonia, 5,986 en el mapa")
ESCRITO = {}
for c in ZR["colonias"]:
    for e in c.get("escrito", []):
        ok(e not in ESCRITO, f"b26: «{e}» se escribe de una sola colonia")
        ESCRITO[e] = c
DIAS26 = [d["dia"] for d in ZR["dias"]]
ok(len(DIAS26) == 21 and DIAS26[0] == "2026-10-15" and DIAS26[-1] == "2026-11-04", "b26: 21 días en la lista")
cuenta_dia = defaultdict(lambda: [0] * 21)
sin = 0
for r in ZRC:
    d = r["fecha"][:10].replace("/", "-")
    ok(d in DIAS26, f"b26: la fecha {d} está entre el 15 oct y el 4 nov") if d not in DIAS26 else None
    c = ESCRITO.get(r["colonia"])
    if c is None:
        sin += 1
        continue
    cuenta_dia[c["colonia"]][DIAS26.index(d)] += 1
ok(sin == 1936, "b26: 1,936 filas sin colonia")
for c in ZR["colonias"]:
    ok(sum(cuenta_dia[c["colonia"]]) == c["reportes"], f"b26: {c['colonia']} suma {c['reportes']}") if sum(cuenta_dia[c["colonia"]]) != c["reportes"] else None
CON_CLAVE = [c for c in ZR["colonias"] if c.get("clave")]
ok(sum(c["reportes"] for c in CON_CLAVE) == 5986, "b26: las colonias del mapa suman 5,986")
TOP26 = sorted(CON_CLAVE, key=lambda c: -c["reportes"])[:5]
NOMBRE26 = {"LOMAS DE LA PRIMAVERA": "Lomas de la Primavera", "CIUDAD GRANJA": "Ciudad Granja", "SANTA ANA TEPETITLAN": "Santa Ana Tepetitlán", "GUADALUPE INN": "Guadalupe Inn", "CHAPALITA INN": "Chapalita Inn"}
ok([(c["clave"], c["reportes"]) for c in TOP26] == [("LOMAS DE LA PRIMAVERA", 533), ("CIUDAD GRANJA", 472), ("SANTA ANA TEPETITLAN", 374), ("GUADALUPE INN", 362), ("CHAPALITA INN", 258)], "b26: las cinco con más")
ok(all(fold(NOMBRE26[c["clave"]]) == c["clave"] and c["poligonos"] == 1 for c in TOP26), "b26: los nombres de las cinco corresponden a su clave y a un solo polígono")
ok("SANTA ANA TEPETITLÁN" in TOP26[2]["escrito"], "b26: la lista escribe Tepetitlán con acento")
MULTI26 = [c for c in CON_CLAVE if c["poligonos"] > 1]
ok(len(CON_CLAVE) - len(MULTI26) == 152 and len(MULTI26) == 15 and sum(c["reportes"] for c in MULTI26) == 99, "b26: 152 círculos; 15 colonias en dos o tres polígonos, con 99 reportes")

# b26 y b26r (1 dic): las dos listas juntas, de web/datos/siapabot-reportes.json en disco (aún no en el commit fijado);
# lo de Zapopan se coteja con lo que este mismo build saca de zapopan-reportes.csv del commit.
SBJ = json.loads((REPO / "web/datos/siapabot-reportes.json").read_text(encoding="utf-8"))
SBJ_H = subprocess.run(["python3", str(REPO / "pipelines/siapabot_reportes.py"), "--check"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
ok(SBJ_H.returncode == 0, "b26: siapabot-reportes.json está al día con sus CSV (siapabot_reportes.py --check)")
DIAS_SB = SBJ["dias"]
ok(len(DIAS_SB) == 36 and DIAS_SB[0] == "2026-10-15" and DIAS_SB[-1] == "2026-11-19", "b26: 36 días, del 15 oct al 19 nov")
ok(SBJ["total"] == {"Zapopan": 9828, "Guadalajara": 10265} and sum(SBJ["total"].values()) == 20093, "b26: 9,828 + 10,265 = 20,093")
ok(SBJ["rango"] == {"Zapopan": ["2026-10-15", "2026-11-04"], "Guadalajara": ["2026-10-15", "2026-11-19"]}, "b26: Zapopan llega al 4 nov, Guadalajara al 19 nov")
# b26f: los canales de cada lista, como los cuentan las notas
ORIG = {m: dict(o) for m, o in SBJ["origen"].items()}
ok([ORIG["Zapopan"][k] for k in ("24/7", "SIAPA", "Visores Zapopan", "GuaZap")] == [5362, 3602, 489, 240]
   and 9828 - 5362 - 3602 - 489 - 240 == 135 and len(ORIG["Zapopan"]) == 9, "b26f: los canales de Zapopan (y 135 de otras cinco áreas)")
ok([ORIG["Guadalajara"][k] for k in ("API-SIAPA", "Teléfono 070", "GuaZap")] == [9666, 372, 211]
   and 10265 - 9666 - 372 - 211 == 16 and len(ORIG["Guadalajara"]) == 6, "b26f: los canales de Guadalajara (y 16 de otros tres)")
ok(SBJ["rango_siapa"] == {"Zapopan": ["2026-10-23", "2026-11-04"], "Guadalajara": ["2026-10-23", "2026-11-19"]}, "b26f: el canal del SIAPA empieza el 23 oct en las dos listas")
for f_ in ("140292426004981", "140284626008421", "5,362", "3,602", "489", "240", "135", "9,666", "372", "211", "16 de otros tres", "23 oct"):
    ok(f_ in B["b26f"]["fuente"], f"b26f: «{f_}» en las notas")
MAPA_SB = [c for c in SBJ["colonias"] if c["clave"]]
for c in MAPA_SB:
    ok(sum(n for _, n in c["dias"]) == c["reportes"], f"b26: {c['colonia']} suma sus días")
EN_MAPA = {m: sum(c["reportes"] for c in MAPA_SB if c["m"] == m) for m in "ZG"}
ok(EN_MAPA == {"Z": 5986, "G": 7914} and sum(EN_MAPA.values()) == 13900, "b26: en el mapa del SIAPA, 5,986 + 7,914 = 13,900")
zsb = {c["clave"]: c for c in MAPA_SB if c["m"] == "Z"}
ok(set(zsb) == {c["clave"] for c in CON_CLAVE}, "b26: las mismas colonias de Zapopan en el mapa en las dos fuentes")
for c in CON_CLAVE:
    v = [0] * 36
    for i, n in zsb[c["clave"]]["dias"]:
        v[i] = n
    ok(v[:21] == cuenta_dia[c["colonia"]] and not any(v[21:]), f"b26: {c['clave']} tiene los mismos reportes por día en las dos fuentes")
TOP_SB = sorted(MAPA_SB, key=lambda c: -c["reportes"])[:5]
NOMBRE_SB = {**NOMBRE26, "MONUMENTAL": "Monumental", "JARDINES DE LA CRUZ": "Jardines de la Cruz", "BELISARIO DOMINGUEZ": "Belisario Domínguez",
             "SAN MARTIN": "San Martín", "HACIENDA DEL TEPEYAC": "Hacienda del Tepeyac"}
ok([(c["clave"], c["reportes"]) for c in TOP_SB] == [("LOMAS DE LA PRIMAVERA", 533), ("CIUDAD GRANJA", 472), ("MONUMENTAL", 390), ("SANTA ANA TEPETITLAN", 374), ("GUADALUPE INN", 362)]
   and TOP_SB[4]["reportes"] > sorted(MAPA_SB, key=lambda c: -c["reportes"])[5]["reportes"], "b26: las cinco con más en las dos listas, sin empate en la quinta")
ok(all(fold(NOMBRE_SB[c["clave"]]) == c["clave"] and c["poligonos"] == 1 for c in TOP_SB), "b26: los nombres de las cinco corresponden a su clave y a un solo polígono")
for k_, v_ in (("20,093 reportes", 20093), ("13,900", 13900)):
    ok(k_ in B["b26"]["texto"], f"b26: «{k_}» en pantalla")
# b26m: reportes por municipio en las tres listas juntas
CONS = list(csv.DictReader(open(REPO / "research/transparency/verification-2026-12-02-answers/consolidado/reportes-consolidados.csv", encoding="utf-8")))
ok(len(CONS) == 29917, "b26m: 29,917 renglones en la lista junta")
DUP_M = [r for r in CONS if r["nota"].startswith("probable duplicado: carga masiva")]
ok(len(DUP_M) == 585 and all(r["municipio"] == "Zapopan" for r in DUP_M), "b26m: 585 probables duplicados, todos de Zapopan")
ID_DUP = {id(r) for r in DUP_M}
POR_MUN = Counter(r["municipio"] for r in CONS if id(r) not in ID_DUP)
BARRAS_M = [("Zapopan", POR_MUN["Zapopan"]), ("Guadalajara", POR_MUN["Guadalajara"]), ("Tlaquepaque", POR_MUN["San Pedro Tlaquepaque"]), ("Tonalá", POR_MUN["Tonalá"])]
ok(BARRAS_M == [("Zapopan", 13784), ("Guadalajara", 10481), ("Tlaquepaque", 2779), ("Tonalá", 2272)], "b26m: las cuatro barras")
ok(sum(v for _, v in BARRAS_M) == 29316 and sum(POR_MUN.values()) - 29316 == 16, "b26m: 29,316 en cuatro municipios y 16 sin municipio")
ok(min(r["fecha_hora"] for r in CONS)[:10] == "2026-10-15" and max(r["fecha_hora"] for r in CONS)[:10] == "2026-11-19", "b26m: del 15 oct al 19 nov")
ok(min(r["fecha_hora"] for r in CONS if r["municipio"] in ("San Pedro Tlaquepaque", "Tonalá"))[:10] == "2026-10-23"
   and all(r["fuentes"] == "SIAPA" for r in CONS if r["municipio"] in ("San Pedro Tlaquepaque", "Tonalá")), "b26m: Tlaquepaque y Tonalá solo en la lista del SIAPA, desde el 23 oct")
ok(all(r["fuentes"] == "SIAPA" for r in CONS if r["municipio"] == "Zapopan" and r["fecha_hora"][:10] > "2026-11-04"), "b26m: Zapopan después del 4 nov solo en la lista del SIAPA")
for f_ in ("13,784", "10,481", "2,779", "2,272", "585", "16 sin municipio", "140279226001293", "UT/2709/2026", "21,740"):
    ok(f_ in B["b26m"]["fuente"], f"b26m: «{f_}» en las notas")
ok("29,316 reportes" in B["b26m"]["texto"], "b26m: «29,316 reportes» en pantalla")
# b26r: la racha más larga de cada colonia es [días, primer índice, último índice]; se ordena por días y luego por reportes.
def racha_ok(c):
    ix = sorted(i for i, _ in c["dias"])
    mejor, ini = [0, None, None], None
    for j, i in enumerate(ix):
        ini = i if j == 0 or i != ix[j - 1] + 1 else ini
        if i - ini + 1 > mejor[0]:
            mejor = [i - ini + 1, ini, i]
    return mejor
for c in SBJ["colonias"]:
    ok(racha_ok(c) == c["racha"], f"b26r: la racha de {c['colonia']} se recalcula igual")
RACHAS = {}
for m in "GZ":
    todas = sorted([c for c in SBJ["colonias"] if c["m"] == m], key=lambda c: (-c["racha"][0], -c["reportes"]))
    ok(all(c["clave"] for c in todas[:3]), f"b26r: las tres de {m} están en el mapa del SIAPA (nombre del mapa)")
    RACHAS[m] = todas[:3]
    ok(todas[2]["racha"][0] > todas[3]["racha"][0] or m == "Z", f"b26r: sin empate en el tercer lugar de {m}")
ok([(c["clave"], c["racha"][0]) for c in RACHAS["G"]] == [("JARDINES DE LA CRUZ", 21), ("BELISARIO DOMINGUEZ", 19), ("SAN MARTIN", 19)], "b26r: las tres de Guadalajara")
ok([(c["clave"], c["racha"][0]) for c in RACHAS["Z"]] == [("GUADALUPE INN", 20), ("CHAPALITA INN", 20), ("LOMAS DE LA PRIMAVERA", 19)], "b26r: las tres de Zapopan")
emp = [c for c in SBJ["colonias"] if c["m"] == "Z" and c["racha"][0] == 19 and c not in RACHAS["Z"]]
ok([c["clave"] for c in emp] == ["HACIENDA DEL TEPEYAC"] and emp[0]["reportes"] < RACHAS["Z"][2]["reportes"], "b26r: Hacienda del Tepeyac empata en 19 y tiene menos reportes que Lomas de la Primavera")
ok(max(c["racha"][0] for c in SBJ["colonias"] if c["m"] == "Z") == 20 and max(c["racha"][0] for c in SBJ["colonias"]) == 21, "b26r: nadie pasa de 21; en Zapopan, de 20")
for m in "GZ":
    for c in RACHAS[m]:
        n_, a_, z_ = c["racha"]
        ok(f"{NOMBRE_SB[c['clave']]} {n_} (" in B["b26r"]["fuente"] or f"{NOMBRE_SB[c['clave']]} {n_} días" in B["b26r"]["fuente"], f"b26r: {NOMBRE_SB[c['clave']]} y sus {n_} días en las notas")
        fechas = f"{int(DIAS_SB[a_][8:])} {['oct', 'nov'][DIAS_SB[a_][5:7] == '11']} – {int(DIAS_SB[z_][8:])} {['oct', 'nov'][DIAS_SB[z_][5:7] == '11']}"
        ok(fechas in B["b26r"]["fuente"], f"b26r: {fechas} de {NOMBRE_SB[c['clave']]} en las notas")

# m01
ok("se decidió suspender el uso del agua que llega de la presa Las Pintas y el sistema antiguo de Chapala, la fuente del agua de mala calidad" in CAP26, "m01: la cita, tal cual, en la captura del 26 nov")
ok("la planta potabilizadora no. 1 Miravalle" in ALT.get("tlaj-grafica-5", ""), "m01: la Planta 1 es la de Miravalle (DG-135, Gráfico 1)")

# m02, m03
VAL = [(r["mes"], float(r["lectura_agua_gdl_grafico_1_pag_5_mg_l"])) for r in AMON]
ok(len(VAL) == 74 and VAL[0][0] == "2020-01" and VAL[-1][0] == "2026-02", "m02: 74 meses, enero 2020 – febrero 2026")
cent = {m: round(v * 100) for m, v in VAL}
ok(cent["2026-01"] == 362 and cent["2026-02"] == 301, "m02: enero 2026 = 3.62, febrero 2026 = 3.01")
ok(max(v for m, v in cent.items() if m <= "2022-12") == 27, "m03: hasta 2022 nunca más de 0.27")
desde = [m for m in cent if m >= "2023-07"]
ok(len(desde) == 32, "m03: de julio 2023 a febrero 2026 son 32 meses")
fig1 = {r["mes"]: round(float(r["lectura_agua_gdl_figura_1_pag_2_mg_l"]) * 100) for r in AMON}
ARRIBA22 = [m for m in desde if min(cent[m], fig1[m]) > 55]
ok(len(ARRIBA22) == 22, "m03: 22 de 32 meses arriba de 0.55 (límite más margen) en las dos lecturas del oficio, Gráfico 1 y Figura 1")
ok(sum(1 for m in desde if cent[m] > 55) == 23, "m03: 23 con la regla de la gráfica de /tlajomulco (Gráfico 1 > 0.55): «al menos 22» se cumple")
ok(sum(1 for m in desde if cent[m] > 50) == 24, "m03: 24 sin margen (Gráfico 1 > 0.5)")
ok(362 / 50 > 7, "m03: 3.62 es más de siete veces 0.5")
primero = min(m for m in cent if cent[m] > 50)
ok(primero.startswith("2023"), f"m02: la línea pasa el límite por primera vez en 2023 ({primero})")
ok("al menos 22 de 32" in TLAJ, "m03: /tlajomulco cuenta «al menos 22 de 32»")

# m04, m07, b27: citas contra los recortes publicados (texto alternativo del recorte, que se cotejó con su imagen)
def recortes(*ids):
    return junta(" ".join(ALT[i] for i in ids))
ok("rebasa la capacidad operativa de la planta potabilizadora" in recortes("tlaj-planta-4"), "m04: «rebasa la capacidad…» en el recorte")
ok("no fue diseñada para tratar agua con estas características de calidad" in recortes("tlaj-planta-4", "tlaj-planta-5").replace("tr atar", "tratar"), "m04: «no fue diseñada…» en los recortes 4 y 5")
ok(ALT["tlaj-planta-6"].startswith("data de 1956"), "m04: «data de 1956» en el recorte 6")
ok("no se cuenta con documentales o archivos que contengan la información" in recortes("tlaj-sin-registros-5", "tlaj-sin-registros-6"), "m07: la cita en los recortes del UT/2475/2026")
ok("realizados en las fuentes de abastecimiento" in TLAJ, "m07: «realizados en las fuentes de abastecimiento» en /tlajomulco")
ok("vinculada con hechos materia de una carpeta de investigación, radicada en la Fiscalía General de la Republica" in recortes("tlaj-reserva-5", "tlaj-reserva-6", "tlaj-reserva-7"), "b27: la reserva por la carpeta de la FGR, en los recortes")

# m05
PUNTOS = []
for m in re.finditer(r'<span class="punto" aria-hidden="true">(\d+)</span>.*?<figcaption>Descarga ([^<]+)<span class="sub">(\d+)°(\d+)\'([\d.]+)"N (\d+)°(\d+)\'([\d.]+)"W', TLAJ_H, flags=re.S):
    n, nombre, a, b_, c, d, e, f = m.groups()
    PUNTOS.append((int(n), html.unescape(nombre), int(a) + int(b_) / 60 + float(c) / 3600, -(int(d) + int(e) / 60 + float(f) / 3600)))
ok([p[0] for p in PUNTOS] == [1, 2, 6, 7, 8, 9, 10], f"m05: siete puntos con coordenadas, los del SIAPA ({[p[0] for p in PUNTOS]})")
ok("cinco actualmente no existen" in TLAJ and "no existen descargas de aguas residuales al canal" in TLAJ, "m05: las dos citas de Tlajomulco en /tlajomulco")
FOTO_PUNTO = {1: "capulin-1", 2: "guayabo", 6: "carreta", 7: "eden", 8: "teja", 9: "adolf-horn", 10: "1-mayo"}

# m06
ok("el agua que salía de las plantas de tratamiento cumplía con todas las condiciones de calidad" in TLAJ, "m06: la cita en /tlajomulco")
ok("191 páginas" in TLAJ and "Recomendación 10/2026" in TLAJ, "m06: la Recomendación 10/2026 y sus 191 páginas en /tlajomulco")

# b29
reg = CORR_H[CORR_H.index("Registro de correcciones"):]
reg = reg[:reg.index("<h2", 10)] if "<h2" in reg[10:] else reg
n_corr = len(re.findall(r"<li[ >]", reg)) or len(re.findall(r"<article", reg))
ok(n_corr == 12, f"b29: 12 correcciones en el registro ({n_corr})")
ok("Cada dato lleva su fuente, con enlace y fecha" in QUIEN, "b29: «Cada dato lleva su fuente, con enlace y fecha» (/quien-somos)")

# ---------------------------------------------------------------- mapas
TX = TOPO["transform"]


def anillos():
    sx, sy = TX["scale"]; tx, ty = TX["translate"]
    arcs = []
    for a in TOPO["arcs"]:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(idx):
        out = []
        for k in idx:
            pts = arcs[k] if k >= 0 else arcs[~k][::-1]
            out.extend(pts if not out else pts[1:])
        return out

    def geom(g):
        if g["type"] == "Polygon":
            return [[ring(r) for r in g["arcs"]]]
        if g["type"] == "MultiPolygon":
            return [[ring(r) for r in p] for p in g["arcs"]]
        return []
    return geom


GEOM = anillos()
FEATS = TOPO["objects"]["colonias"]["geometries"]


class Proy:
    def __init__(self, polys, caja, pad=0.0):
        xs = [p[0] for poly in polys for ring in poly for p in ring]
        ys = [p[1] for poly in polys for ring in poly for p in ring]
        self.lat0 = (min(ys) + max(ys)) / 2
        self.c = math.cos(math.radians(self.lat0))
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        dx, dy = (x1 - x0) * pad, (y1 - y0) * pad
        x0, x1, y0, y1 = x0 - dx, x1 + dx, y0 - dy, y1 + dy
        L, T, W, H = caja
        k = min(W / ((x1 - x0) * self.c), H / (y1 - y0))
        self.k, self.x0, self.y1 = k, x0, y1
        self.ox = L + (W - (x1 - x0) * self.c * k) / 2
        self.oy = T + (H - (y1 - y0) * k) / 2

    def __call__(self, lon, lat):
        return (self.ox + (lon - self.x0) * self.c * self.k, self.oy + (self.y1 - lat) * self.k)


def trazo(polys, pr, paso=1.0):
    out = []
    for poly in polys:
        for ring in poly:
            pts, last = [], None
            for lon, lat in ring:
                x, y = pr(lon, lat)
                if last is None or abs(x - last[0]) + abs(y - last[1]) >= paso:
                    pts.append((x, y)); last = (x, y)
            if len(pts) >= 3:
                out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return "".join(out)


def centro(polys, pr):
    best = None
    for poly in polys:
        ring = [pr(*p) for p in poly[0]]
        a = cx = cy = 0
        for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
            f = x1 * y2 - x2 * y1
            a += f; cx += (x1 + x2) * f; cy += (y1 + y2) * f
        if a and (best is None or abs(a) > best[0]):
            best = (abs(a), cx / (3 * a), cy / (3 * a))
    return best[1], best[2]


def clave_reportes(p):
    return f"{p['n']}|{p['m']}|{p.get('cp', '')}"


# ---------------------------------------------------------------- piezas de HTML
CAPA = '<div class="capa" style="position:absolute;left:-80px;top:-150px;width:1920px;height:1080px">'


def E(s, d, tipo, **kw):
    extra = "".join(f' data-{k}="{v}"' for k, v in kw.items())
    return f' data-e="{s:.2f},{d:.2f},{tipo}"{extra}'


def deco(linea, sub, attrs):
    assert linea.count(sub) >= 1, (linea, sub)
    i = linea.index(sub)
    return linea[:i] + f"<span data-deco {attrs}>{sub}</span><!--/deco-->" + linea[i + len(sub):]


def marca_b(linea, s, d=0.9, n=0):
    partes = linea.split("<b>")
    assert len(partes) > n + 1, linea
    partes[n + 1] = "" + partes[n + 1]
    return "<b>".join(partes[: n + 1]) + f'<b data-e="{s:.2f},{d:.2f},marca">' + "<b>".join(partes[n + 1:])


def limpia(h):
    h = re.sub(r"<span data-deco[^>]*>", "", h).replace("</span><!--/deco-->", "").replace("\u00a0", " ")
    return re.sub(r"<(b|s)( data-[a-z]+=\"[^\"]*\")+>", r"<\1>", h)


USADAS = defaultdict(list)


def P(bid, linea, s, d=0.6, cls="", tipo="sube", style=""):
    USADAS[bid].append(linea)
    solo_b = re.fullmatch(r"<b>[^<]*</b>", limpia(linea))
    cap = re.fullmatch(r"<span class='que'>[^<]*(?:<[^>]+>[^<]*)*</span>", limpia(linea)) and limpia(linea).count("<span") == 1
    c = "l" + (" tit" if solo_b else "") + (" cap" if cap else "") + (" " + cls if cls else "")
    st = f' style="{style}"' if style else ""
    return f'<p class="{c}"{E(s, d, tipo)}{st}>{linea}</p>'


def txt(bid, partes, cls="", style=""):
    st = f' style="{style}"' if style else ""
    return f'<div class="txt {cls}"{st}>' + "".join(partes) + "</div>"


LOGO = git("web/logo.svg")
LOGO = re.sub(r"<\?xml[^>]*>", "", LOGO).strip()


def logo(w, h):
    return LOGO.replace("<svg ", f'<svg width="{w}" height="{h}" ', 1)


def foto(src, x, y, w, h, s, credito=True, zoom=(0, 8)):
    b, sm = TILE[src]
    url = archivo_del_commit("web" + src)
    rot = f'<div class="rot"><b>{html.escape(b)}</b><small>{html.escape(sm)}</small></div>' if credito else ""
    return (f'<div class="foto obj" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"{E(s, 0.5, "aparece")}>'
            f'<img src="{url}" alt=""{E(zoom[0], zoom[1], "zoom")}>{rot}</div>')


def recorte(nombre, x, y, escala):
    url = archivo_del_commit(f"web/img/documentos/{nombre}.png")
    w, h = TAM[nombre]
    return f'<img src="{url}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w * escala:.0f}px;height:{h * escala:.0f}px" alt="">'


def tam_png(b):
    return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")


TAM = {}
for nombre in ["tlaj-planta-4", "tlaj-planta-5", "tlaj-planta-6", "tlaj-grafica-3", "tlaj-grafica-m1", "tlaj-grafica-m2", "tlaj-reserva-m1", "tlaj-reserva-m2",
               "tlaj-reserva-5", "tlaj-reserva-6", "tlaj-reserva-7", "tlaj-sin-registros-m1", "tlaj-sin-registros-m2", "tlaj-sin-registros-5", "tlaj-sin-registros-6", "tlaj-sin-registros-7"]:
    TAM[nombre] = tam_png(git(f"web/img/documentos/{nombre}.png", binario=True))


TMP = Path(tempfile.mkdtemp(prefix="panel-aguagdl-"))


def palabras_img(nombre, umbral=7):
    """Las palabras de un renglón recortado, como tramos de columnas con tinta; deben ser tantas como las de su texto alternativo."""
    png, bmp = TMP / f"{nombre}.png", TMP / f"{nombre}.bmp"
    png.write_bytes(git(f"web/img/documentos/{nombre}.png", binario=True))
    subprocess.run(["sips", "-s", "format", "bmp", str(png), "--out", str(bmp)], capture_output=True, check=True)
    b = bmp.read_bytes()
    off, w, h, bpp = struct.unpack_from("<I", b, 10)[0], struct.unpack_from("<i", b, 18)[0], abs(struct.unpack_from("<i", b, 22)[0]), struct.unpack_from("<H", b, 28)[0]
    paso = bpp // 8
    fila = (w * paso + 3) // 4 * 4
    col = [sum(1 for y in range(h) if sum(b[off + y * fila + x * paso: off + y * fila + x * paso + 3]) < 420) for x in range(w)]
    pal, x = [], 0
    while x < w:
        if col[x]:
            x0 = x
            while x < w and col[x]:
                x += 1
            if pal and x0 - pal[-1][1] <= umbral:
                pal[-1][1] = x
            else:
                pal.append([x0, x])
        else:
            x += 1
    palabras = ALT[nombre].split()
    ok(len(pal) == len(palabras), f"{nombre}: {len(pal)} palabras en la imagen y {len(palabras)} en su texto alternativo")
    return palabras, pal


PAL = {}


def tramo(nombre, frase):
    if nombre not in PAL:
        PAL[nombre] = palabras_img(nombre)
    palabras, pal = PAL[nombre]
    quita = lambda w: w.strip(",.;:«»")
    fw = [quita(w) for w in frase.split()]
    for i in range(len(palabras) - len(fw) + 1):
        if [quita(w) for w in palabras[i:i + len(fw)]] == fw:
            return pal[i][0], pal[i + len(fw) - 1][1]
    sys.exit(f"ALTO: «{frase}» no está en el renglón {nombre}")


def resalta(x, y, w, h, s, d=0.8):
    return f'<div class="resalta" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px"{E(s, d, "crece")}></div>'


def fraccion(alt, frase):
    """Dónde empieza y termina una frase dentro del renglón, por proporción de caracteres."""
    a = alt.index(frase)
    return a / len(alt), (a + len(frase)) / len(alt)


# ---------------------------------------------------------------- escenas
ESC = {}


def esc(bid, cuerpo, cls=""):
    b = B[bid]
    ESC[bid] = f'<section class="escena {cls}" id="{bid}" data-a="{b["a"]}" data-b="{b["b"]}">{cuerpo}</section>'


# b01
L = lineas("b01")
esc("b01", txt("b01", [f'<div{E(0.3, 0.7, "aparece")}>{logo(150, 218)}</div>', P("b01", L[0], 0.7), P("b01", L[1], 1.1)], "centro grande", "gap:20px"))

# b02
L = lineas("b02")
# los logos son los archivos que mandó Ricardo el 30 nov, tal como vienen; centrados en una misma línea
LOGOS02 = [("logo-oracle.png", 0, 266, 150, 2.4), ("logo-microsoft.webp", 330, 420, 90, 2.7)]
logos02 = ""
for archivo, x, w, h, s in LOGOS02:
    p = AQUI / "datos" / archivo
    ok(p.exists(), f"b02: {archivo}")
    logos02 += f'<img class="obj" src="{p.as_uri()}" alt="" style="position:absolute;left:{x}px;top:{625 - h // 2}px;width:{w}px;height:{h}px"{E(s, 0.5, "aparece")}>'
esc("b02", txt("b02", [P("b02", L[0], 0.3), P("b02", L[1], 0.9), P("b02", L[2], 1.4), P("b02", L[3], 1.9)], "ancho", "top:60px;gap:22px") + logos02)

# b04
L = lineas("b04")
fotos4 = [("/fuentes/03d97b5d89d9.jpg", 0), ("/fuentes/bd8ae7d3b0aa.jpg", 600), ("/fuentes/6cf9cca9bc85.jpg", 1200)]
cuerpo = "".join(foto(s, x, 10, 560, 315, 0.2 + 0.25 * k) for k, (s, x) in enumerate(fotos4))
esc("b04", cuerpo + txt("b04", [P("b04", L[0], 1.2), P("b04", L[1], 1.9), P("b04", L[2], 2.5)], "centro", "top:330px;gap:16px"))

# b05
L = lineas("b05")
l1 = deco(L[0].replace("<s>", f'<s data-e="1.40,0.60,tacha">'), "3 a 4", f'style="display:inline-block"{E(2.1, 0.5, "aparece")}')
l2 = deco(L[1], "«No serán cortes totales.»", f'class="marca"{E(3.6, 1.0, "marca")}')
esc("b05", txt("b05", [P("b05", l1, 0.3), P("b05", l2, 2.8), P("b05", L[2], 4.6)], "centro grande", "gap:30px"))

# b06
L = lineas("b06")
cel = []
for k in range(627):
    r, c = divmod(k, 33)
    t = E(2.0 + 2.5 * k / 93, 0, "naranja") if k < 94 else ""
    cel.append(f'<rect x="{c * 26}" y="{r * 26}" width="22" height="22" rx="2" fill="#c4cfe9"{t}/>')
grid = f'<svg class="obj" style="position:absolute;left:{80 + 880 + 13}px;top:{150 + 145}px" width="854" height="540" viewBox="0 0 854 540"{E(0.6, 0.5, "aparece")}>{"".join(cel)}<text x="0" y="530" style="font:italic 28px var(--serif);fill:#4f5b7a">cada cuadro es una de las 627 colonias de la rotación</text></svg>'
esc("b06", txt("b06", [P("b06", marca_b(L[0], 1.2), 0.3), P("b06", L[1], 1.0)]) + CAPA + grid + "</div>")

# b09
L = lineas("b09")
X0, Y0 = 80 + 880 + 20, 150
celdas, letras = [], "JVSDLMMJVSDLMMJ"
for k in range(15):
    dia = 8 + k
    x = X0 + k * 56
    corte = dia in (16, 19)
    celdas.append(f'<rect x="{x}" y="{Y0 + 250}" width="52" height="110" rx="3" fill="{"#1d3f9e" if corte else "#fff"}" stroke="#c4cfe9" stroke-width="2"/>'
                  f'<text x="{x + 26}" y="{Y0 + 318}" text-anchor="middle" style="font:700 34px var(--serif);fill:{"#fff" if corte else "#14213d"}">{dia}</text>'
                  f'<text x="{x + 26}" y="{Y0 + 236}" text-anchor="middle" class="leyenda" style="fill:#4f5b7a;font-size:28px">{letras[k]}</text>')
x15 = X0 + 7 * 56 - 2
cal = (f'<svg class="obj" style="position:absolute;left:0;top:0" width="1920" height="1080">'
       f'<defs><linearGradient id="abierta"><stop offset="{(14 * 56 + 52) / (1880 - X0):.3f}" stop-color="#d95926"/><stop offset="1" stop-color="#d95926" stop-opacity="0"/></linearGradient></defs>'
       f'<g{E(0.8, 0.5, "aparece")}><text x="{X0}" y="{Y0 + 196}" class="leyenda" style="fill:#4f5b7a;font-size:30px;font-style:italic">octubre de 2026</text>{"".join(celdas)}</g>'
       f'<g{E(2.4, 0.5, "aparece")}><line x1="{x15}" y1="{Y0 + 206}" x2="{x15}" y2="{Y0 + 470}" stroke="#14213d" stroke-width="3"/>'
       f'<text x="{x15 + 8}" y="{Y0 + 196}" style="font:italic 28px var(--serif);fill:#14213d">rotación</text></g>'
       f'<rect x="{X0}" y="{Y0 + 390}" width="{1880 - X0}" height="30" fill="url(#abierta)" style="transform-box:fill-box;transform-origin:0 50%"{E(3.2, 2.4, "crece")}/>'
       f'<g{E(5.8, 0.5, "aparece")} style="font:italic 28px var(--serif);fill:#4f5b7a">'
       f'<rect x="{X0}" y="{Y0 + 470}" width="26" height="26" fill="#1d3f9e"/><text x="{X0 + 38}" y="{Y0 + 492}">corte de la zona 6 en el calendario</text>'
       f'<rect x="{X0}" y="{Y0 + 516}" width="26" height="26" fill="#d95926"/><text x="{X0 + 38}" y="{Y0 + 538}">sin agua, según Mural</text></g></svg>')
esc("b09", txt("b09", [P("b09", L[0], 0.3), P("b09", L[1], 1.0), P("b09", L[2], 1.8)]) + CAPA + cal + "</div>")

# b07, b13, b22: las tres etapas
for bid in ("b07", "b13", "b22"):
    L = lineas(bid)
    esc(bid, txt(bid, [P(bid, L[0], 0.3), P(bid, L[1], 0.8)], "centro grande", "gap:18px"))

# b08 y b11: el teléfono es una pieza que dura las dos escenas
L = lineas("b08")
esc("b08", txt("b08", [P("b08", L[0], 0.3)], "grande", "width:760px"))
a8 = B["b08"]["a"]
TEL = (f'<div class="pieza" data-w="{a8},{B["b11"]["a"] + 2.25}">'
       f'<div class="tel obj" style="left:1330px;top:190px;width:360px;height:700px"><div class="pantalla">'
       f'<div style="position:absolute;left:24px;right:24px;top:70px;height:190px;background:#fff;border-radius:18px;box-shadow:0 6px 18px rgba(20,33,61,.14);padding:22px"{E(a8 + 1.6, 0.6, "sube")}>'
       f'<div style="display:flex;gap:12px;align-items:center;margin-bottom:18px">{logo(22, 32)}<div class="barra" style="width:120px;background:#8d98b5"></div></div>'
       f'<div class="barra" style="width:100%;margin-bottom:12px"></div><div class="barra" style="width:86%;margin-bottom:12px"></div><div class="barra" style="width:62%"></div></div>'
       f'<div style="position:absolute;inset:0;background:var(--tinta)"{E(B["b11"]["a"] + 0.5, 0.8, "aparece")}></div>'
       f'</div></div></div>')
L = lineas("b11")
esc("b11", txt("b11", [P("b11", L[0], 2.6)], "centro grande"))

# b16
L = lineas("b16")
filas16, pila = [], []
anchos = [0.92, 0.78, 0.86, 0.64, 0.9, 0.72, 0.82, 0.68, 0.88, 0.76, 0.84, 0.7, 0.9, 0.66]
luz = {3: 2.4, 6: 3.6, 9: 4.8}
for k, a in enumerate(anchos):
    y = 20 + k * 112
    brillo = f'<div style="position:absolute;inset:0;background:rgba(242,200,75,.55);border-radius:10px"{E(luz[k], 0.4, "aparece")}></div>' if k in luz else ""
    filas16.append(f'<div style="position:absolute;left:0;top:{y}px;width:520px;height:96px;background:#fff;border-radius:10px;box-shadow:0 2px 8px rgba(20,33,61,.08)">{brillo}'
                   f'<div style="position:absolute;left:16px;top:18px;width:44px;height:44px;border-radius:50%;background:#c4cfe9"></div>'
                   f'<div class="barra" style="position:absolute;left:76px;top:20px;width:150px;background:#8d98b5"></div>'
                   f'<div class="barra" style="position:absolute;left:76px;top:48px;width:{int(410 * a)}px"></div>'
                   f'<div class="barra" style="position:absolute;left:76px;top:72px;width:{int(300 * a)}px"></div></div>')
for j, (k, t) in enumerate(sorted(luz.items())):
    pila.append(f'<div style="position:absolute;left:{20 + j * 10}px;top:{560 - j * 22}px;width:300px;height:96px;background:#fff;border:3px solid #f2c84b;border-radius:10px;box-shadow:0 4px 10px rgba(20,33,61,.12)"{E(t + 0.5, 0.5, "sube")}>'
                f'<div class="barra" style="position:absolute;left:20px;top:26px;width:200px"></div><div class="barra" style="position:absolute;left:20px;top:54px;width:150px"></div></div>')
col16 = (f'<div class="obj" style="position:absolute;left:{80 + 880 + 340}px;top:150px;width:540px;height:780px;overflow:hidden">'
         f'<div style="position:absolute;left:10px;top:0;width:530px;height:1700px"{E(0.4, 7.2, "mueve", v="0,0,0,-560")}>{"".join(filas16)}</div></div>'
         f'<div class="obj" style="position:absolute;left:{80 + 880}px;top:150px;width:330px;height:780px">{"".join(pila)}</div>')
esc("b16", txt("b16", [P("b16", L[0], 0.3)], "grande", "width:820px") + CAPA + col16 + "</div>")

# b17
L = lineas("b17")
l0 = deco(L[0], "2,113", E(0.4, 1.6, "cuenta", k=2113))
barras = []
for k, (n, v) in enumerate(TOP5):
    y = 150 + 110 + k * 116
    w = 760 * v / TOP5[0][1]
    color = "#1d3f9e" if n == "SIAPA Guadalajara" else "#c4cfe9"
    barras.append(f'<text x="960" y="{y}" style="font:italic 30px var(--serif);fill:#14213d"{E(1.4 + 0.25 * k, 0.4, "aparece")}>{html.escape(n)}</text>'
                  f'<rect x="960" y="{y + 12}" width="{w:.0f}" height="40" rx="3" fill="{color}" style="transform-box:fill-box;transform-origin:0 50%"{E(1.6 + 0.25 * k, 0.8, "crece")}/>'
                  f'<text x="{960 + w + 12:.0f}" y="{y + 44}" style="font:700 32px var(--serif);fill:#14213d"{E(2.3 + 0.25 * k, 0.4, "aparece")}>{miles(v)}</text>')
bar17 = f'<svg class="obj" style="position:absolute;left:0;top:0" width="1920" height="1080"><g>{"".join(barras)}</g></svg>'
esc("b17", txt("b17", [P("b17", l0, 0.3), P("b17", marca_b(L[1], 3.4), 1.6), P("b17", L[2], 2.6)]) + CAPA + bar17 + "</div>")

# b18: cuatro tarjetas; la cuarta trae su propio salto de renglón
t18 = B["b18"]["texto"]
partes18 = re.findall(r"«.*?» <span class='que'>[^<]*</span>", t18, flags=re.S)
pie18 = t18.split("<br>")[-1]
ok(len(partes18) == 4 and "<br>".join(partes18 + [pie18]) == t18, "b18: cuatro tarjetas y el pie reconstruyen el texto")
tarjetas = []
for k, p in enumerate(partes18):
    r, c = divmod(k, 2)
    USADAS["b18"].append(p)
    cita, fecha = re.match(r"(«.*?») (<span class='que'>[^<]*</span>)", p, flags=re.S).groups()
    tarjetas.append(f'<div class="ficha obj" style="left:{c * 900}px;top:{r * 310}px;width:860px;height:280px;padding:34px 40px;display:flex;flex-direction:column;justify-content:center"{E(0.4 + 1.5 * k, 0.6, "sube")}>'
                    f'<p class="l" style="font-size:44px">{cita} {fecha}</p></div>')
USADAS["b18"].append(pie18)
esc("b18", "".join(tarjetas) + f'<div class="txt abajo" style="top:auto;height:120px"><p class="l cap"{E(6.6, 0.6, "sube")}>{pie18}</p></div>')

# b20: el mapa de /reportes por días sin agua (rampa del sitio)
L = lineas("b20")
todas = [(f, GEOM(f)) for f in FEATS]
CAJA20 = (960, 150, 880, 720)
pr20 = Proy([pp for f, g in todas if clave_reportes(f["properties"]) in DIAS_K for pp in g], CAJA20, pad=0.02)
SEV = {1: "#f59d8b", 2: "#ea6d56", 3: "#cc361e", 4: "#90200e"}
def sev(d):
    return 0 if d == 0 else 1 if d <= 2 else 2 if d <= 6 else 3 if d <= 13 else 4
base, capas = [], defaultdict(list)
pintadas = set()
for f, g in todas:
    k = clave_reportes(f["properties"])
    d = trazo(g, pr20, 1.2)
    if k in DIAS_K:
        capas[sev(DIAS_K[k])].append(d); pintadas.add(k)
    else:
        base.append(d)
ok(pintadas == set(DIAS_K), "b20: las 420 colonias están en el mapa del SIAPA")
ok(sum(1 for k in pintadas if DIAS_K[k] >= 7) == 252, "b20: el mapa pinta 252 de una semana o más")
colores = {0: "#c4cfe9", **SEV}
# municipios (Ricardo, 2 dic 2026): no hay límites municipales en el repo, así que el contorno sale de sus propias colonias.
# Un filtro SVG junta las colonias de cada municipio, cierra los huecos de menos de ~10 px entre ellas y deja un borde
# interior de 2 px, más grueso que el de colonia (0.5) y en un color que no está en la rampa ni en la base.
MUN20 = {"Zapopan": "Zapopan", "Guadalajara": "Guadalajara", "San Pedro Tlaquepaque": "Tlaquepaque", "Tonalá": "Tonalá",
         "Tlajomulco de Zúñiga": "Tlajomulco", "El Salto": "El Salto"}
MUN_COLOR = "#9fe870"
mun_capas, mun_rot = defaultdict(list), ""
for f, g in todas:
    m = f["properties"].get("m")
    if m in MUN20: mun_capas[m].append(trazo(g, pr20, 1.2))
for m, corto in MUN20.items():
    pts = [pr20(*p) for f, g in todas if f["properties"].get("m") == m for poly in g for p in poly[0]]
    pts = [q for q in pts if CAJA20[0] + 40 < q[0] < CAJA20[0] + CAJA20[2] - 40 and CAJA20[1] + 30 < q[1] < CAJA20[1] + CAJA20[3] - 30]
    if len(pts) < 50: continue
    mx, my = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
    mun_rot += f'<text x="{mx:.0f}" y="{my:.0f}" text-anchor="middle">{corto}</text>'
ok(len(mun_rot.split("<text")) - 1 >= 4, "b20: al menos cuatro municipios llevan nombre dentro del cuadro")
FILTRO20 = ('<filter id="borde20" filterUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080">'
            '<feMorphology in="SourceAlpha" operator="dilate" radius="5" result="d"/><feMorphology in="d" operator="erode" radius="5" result="c"/>'
            '<feMorphology in="c" operator="erode" radius="2" result="e"/><feComposite in="c" in2="e" operator="out" result="r"/>'
            f'<feFlood flood-color="{MUN_COLOR}"/><feComposite in2="r" operator="in"/></filter>')
mun20 = ("".join(f'<g filter="url(#borde20)"><path d="{"".join(mun_capas[m])}" fill="#000"/></g>' for m in MUN20 if mun_capas[m])
         + f'<g style="font:700 26px var(--sans, sans-serif);fill:{MUN_COLOR};paint-order:stroke;stroke:#1a1a1a;stroke-width:6px;stroke-linejoin:round">{mun_rot}</g>')
mapa20 = (f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080"><defs><clipPath id="caja20"><rect x="{CAJA20[0]}" y="{CAJA20[1]}" width="{CAJA20[2]}" height="{CAJA20[3]}"/></clipPath>{FILTRO20}</defs>'
          f'<g clip-path="url(#caja20)"><g class="obj" data-caja="{",".join(map(str, CAJA20))}"{E(0.4, 0.6, "aparece")}><path d="{"".join(base)}" fill="#f1eee4" stroke="#c9cdd8" stroke-width="0.6"/></g>'
          + "".join(f'<path d="{"".join(capas[s])}" fill="{colores[s]}" stroke="#fff" stroke-width="0.5"{E(1.4 + 0.5 * j, 0.6, "aparece")}/>' for j, s in enumerate([0, 1, 2, 3, 4])) + f'<g{E(3.0, 0.6, "aparece")}>{mun20}</g>' + "</g>"
          + f'<g{E(3.6, 0.5, "aparece")} style="font:italic 28px var(--serif);fill:#4f5b7a">'
          + "".join(f'<rect x="{970 + j * 168}" y="890" width="26" height="26" fill="{colores[s]}"/><text x="{1004 + j * 168}" y="912">{n}</text>'
                    for j, (s, n) in enumerate([(1, "1–2 días"), (2, "3–6"), (3, "7–13"), (4, "14 o más"), (0, "sin días")]))
          + "</g></svg>")
esc("b20", txt("b20", [P("b20", L[0].replace(" · ", "\u00a0· "), 0.3), P("b20", marca_b(L[1], 4.2), 1.2), P("b20", L[2], 2.4)]) + CAPA + mapa20 + "</div>")

# b21: mosaico de /fotos
L = lineas("b21")
FOTOS21 = ["/fuentes/faa083fee774.jpg", "/fuentes/fca496811e55.jpg", "/fuentes/bc019d56f0a3.jpg", "/fuentes/9a2990aa4cf6.jpg",
           "/fuentes/c51911ead87a.jpg", "/fuentes/aacf0eb4b99b.jpg", "/fuentes/22d629a0904e.jpg", "/fuentes/c295667928d4.jpg",
           "/fuentes/40c3eeb4c054.jpg", "/fuentes/034c9eb3ca91.jpg", "/fuentes/18cfe1b2ea54.jpg", "/fuentes/ce171a94659f.jpg"]
mos = "".join(foto(s, 88 + (k % 4) * 400, 96 + (k // 4) * 232, 384, 216, 0.5 + 0.12 * k, zoom=(0, 6)) for k, s in enumerate(FOTOS21))
esc("b21", txt("b21", [P("b21", L[0], 0.2)], "ancho") + mos)

# b24
L = lineas("b24")
l0 = deco(L[0], "173", E(0.4, 1.3, "cuenta", k=173))
W24 = 840
w73 = W24 * 73 / 173
bar24 = (f'<svg class="obj" style="position:absolute;left:0;top:0" width="1920" height="1080">'
         f'<rect x="960" y="430" width="{W24}" height="96" rx="4" fill="#c4cfe9" style="transform-box:fill-box;transform-origin:0 50%"{E(1.6, 0.8, "crece")}/>'
         f'<rect x="960" y="430" width="{w73:.0f}" height="96" rx="4" fill="#1d3f9e" style="transform-box:fill-box;transform-origin:0 50%"{E(2.6, 0.8, "crece")}/>'
         f'<g style="font:italic 30px var(--serif);fill:#4f5b7a"{E(3.4, 0.5, "aparece")}><text x="960" y="572">terminadas</text>'
         f'<text x="{960 + W24}" y="572" text-anchor="end">en proceso</text></g></svg>')
esc("b24", txt("b24", [P("b24", l0, 0.3), P("b24", L[1], 1.4), P("b24", L[2], 2.4)]) + CAPA + bar24 + "</div>")

# b25: pipas por día bajo la raya de 45; cisternas
L = lineas("b25")
X25, Y25, H25 = 120, 850, 400  # eje de las pipas: base en y=850, arriba de la regla
esc25 = H25 / 50
barras25 = []
for k, (dia, n) in enumerate(PIPAS_D):
    x = X25 + k * 50
    h = n * esc25
    barras25.append(f'<rect x="{x}" y="{Y25 - h:.0f}" width="38" height="{h:.0f}" fill="#1d3f9e" style="transform-box:fill-box;transform-origin:50% 100%"{E(3.2 + 0.12 * k, 0.6, "creceY")}/>')
kmax = max(range(20), key=lambda k: PIPAS_D[k][1])
x_end = X25 + 19 * 50 + 38
y45 = Y25 - 45 * esc25
waf = []
for k in range(100):
    r, c = divmod(k, 10)
    fill = E(6.6 + 1.6 * k / 48, 0, "naranja") if k < 49 else ""
    waf.append(f'<rect x="{1300 + c * 40}" y="{Y25 - 400 + r * 40}" width="34" height="34" rx="3" fill="#fff" stroke="#1d3f9e" stroke-width="2"{fill}/>')
pip = (f'<svg class="obj" style="position:absolute;left:0;top:0" width="1920" height="1080">'
       f'<line x1="{X25 - 10}" y1="{Y25}" x2="{x_end + 10}" y2="{Y25}" stroke="#14213d" stroke-width="2"/>'
       f'<g{E(1.0, 0.5, "aparece")}><line x1="{X25 - 10}" y1="{y45:.0f}" x2="{x_end + 10}" y2="{y45:.0f}" stroke="#d95926" stroke-width="4" stroke-dasharray="14 10"/>'
       f'<text x="{x_end + 18}" y="{y45 + 10:.0f}" style="font:700 30px var(--serif);fill:#d95926">45</text></g>'
       + "".join(barras25)
       + f'<text x="{X25 + kmax * 50 + 19}" y="{Y25 - PIPAS_D[kmax][1] * esc25 - 12:.0f}" text-anchor="middle" style="font:700 32px var(--serif);fill:#14213d"{E(6.0, 0.4, "aparece")}>34</text>'
       f'<g style="font:italic 28px var(--serif);fill:#4f5b7a"{E(1.0, 0.5, "aparece")}><text x="{X25}" y="{Y25 + 36}">15 oct</text><text x="{x_end}" y="{Y25 + 36}" text-anchor="end">3 nov</text>'
       f'<text x="{(X25 + x_end) / 2:.0f}" y="{Y25 + 70}" text-anchor="middle">pipas por día · lectura nuestra</text>'
       f'<text x="1498" y="{Y25 + 36}" text-anchor="middle">cisternas</text></g>'
       f'<g{E(1.0, 0.5, "aparece")}>{"".join(waf)}</g></svg>')
p25 = [P("b25", L[0], 0.3), P("b25", L[1], 3.0), P("b25", L[2], 9.0), P("b25", L[3], 10.6)]
esc("b25", txt("b25", p25, "ancho", "gap:10px") + CAPA + pip + "</div>")

# b26: el mapa de Zapopan y Guadalajara, estilo Vox. Se acerca a donde hay reportes; el norte de Zapopan sale por arriba del cuadro.
# (1 dic: antes solo Zapopan; los círculos salen de siapabot-reportes.json, cotejado arriba con zapopan-reportes.csv)
L = lineas("b26")
MUNS = {"Z": "Zapopan", "G": "Guadalajara"}
geo = [(f, GEOM(f)) for f in FEATS if any(v in (f["properties"].get("m") or "") for v in MUNS.values())]
por_clave = defaultdict(list)
for f, g in geo:
    for m, v in MUNS.items():
        if v in (f["properties"].get("m") or ""):
            por_clave[(m, fold(f["properties"]["n"]))].append(g)
ok(all(len(por_clave[(c["m"], c["clave"])]) == c["poligonos"] for c in MAPA_SB), "b26: cada colonia de las listas tiene sus polígonos en el mapa")
CAJA26 = (760, 30, 1120, 1020)
pr26 = Proy([pp for c in MAPA_SB for g in por_clave[(c["m"], c["clave"])] for pp in g], CAJA26, pad=0.03)
contornos = "".join(trazo(g, pr26, 1.0) for _, g in geo)
K26 = 46 / math.sqrt(533)
T0, T1 = 1.6, 13.6
burbujas, encendidas = [], []
acum_total = [0] * 37
for c in MAPA_SB:
    v = [0] * 36
    for i_, n_ in c["dias"]:
        v[i_] = n_
    serie = [0]
    for n_ in v:
        serie.append(serie[-1] + n_)
    for j_, s_ in enumerate(serie):
        acum_total[j_] += s_
    if c["poligonos"] == 1:
        x, y = centro(por_clave[(c["m"], c["clave"])][0], pr26)
        ok(CAJA26[0] < x < CAJA26[0] + CAJA26[2] and CAJA26[1] < y < CAJA26[1] + CAJA26[3], f"b26: {c['clave']} queda dentro del cuadro")
        c["_xy"] = (x, y)
        burbujas.append((c["reportes"], f'<circle cx="{x:.1f}" cy="{y:.1f}" r="0" fill="#f2c84b" fill-opacity="0.82" stroke="#14213d" stroke-width="1"{E(T0, T1 - T0, "serie", v=",".join(map(str, serie)), k=f"{K26:.4f}")}/>'))
    else:
        primero = next(j_ for j_, s_ in enumerate(serie) if s_ > 0) - 1
        t_ = T0 + (T1 - T0) * primero / 36
        encendidas.append(f'<path d="{"".join(trazo(g, pr26, 1.0) for g in por_clave[(c["m"], c["clave"])])}" fill="#f2c84b" fill-opacity="0.45" stroke="none"{E(t_, 0.3, "aparece")}/>')
ok(acum_total[-1] == 13900, "b26: el contador termina en 13,900")
# (1 dic, Ricardo: «make it match the data») el mapa de calor: densidad de reportes por km², suma exacta de un núcleo
# gaussiano por colonia; las colonias de varios polígonos reparten sus reportes por área. Lo dibuja el tipo «calor» de plantilla.html.
PX_KM = pr26.k / 110.7  # km por grado de latitud a 20.7° N
CAL_STOPS = [(0, (27, 42, 77, 0)), (0.12, (61, 77, 140, 120)), (0.3, (150, 120, 90, 190)), (0.5, (242, 200, 75, 225)), (0.75, (217, 89, 38, 240)), (1, (255, 240, 215, 250))]
SIGMA_KM = 0.6
S26 = SIGMA_KM * PX_KM


def area_px(g, pr):
    a = 0
    for poly in g:
        ring = [pr(*p) for p in poly[0]]
        a += abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]))) / 2
    return a


CAL = []
for c in MAPA_SB:
    gs = por_clave[(c["m"], c["clave"])]
    areas = [area_px(g, pr26) for g in gs]
    pts = [[*map(lambda z: round(z, 1), centro(g, pr26)), a / sum(areas)] for g, a in zip(gs, areas)]
    serie = [0]
    for i_ in range(36):
        serie.append(serie[-1] + dict(c["dias"]).get(i_, 0))
    CAL.append({"s": serie, "p": [[x, y, round(w, 4)] for x, y, w in pts]})
ok(round(sum(c_["s"][-1] * sum(p[2] for p in c_["p"]) for c_ in CAL)) == 13900, "b26: el mapa de calor reparte los 13,900 reportes")
ok(all(abs(sum(p[2] for p in c_["p"]) - 1) < 0.001 for c_ in CAL), "b26: cada colonia reparte el 100 % de sus reportes")
# el máximo de la escala: la densidad más alta del último día, medida en una malla de 2 px
RK = int(3 * S26) + 1
malla = defaultdict(float)
for c_ in CAL:
    for x, y, w in c_["p"]:
        n_ = c_["s"][-1] * w / (2 * math.pi * SIGMA_KM ** 2)
        for gx in range(int(x - RK) // 2, int(x + RK) // 2 + 1):
            for gy in range(int(y - RK) // 2, int(y + RK) // 2 + 1):
                d2 = (gx * 2 - x) ** 2 + (gy * 2 - y) ** 2
                if d2 < RK * RK:
                    malla[(gx, gy)] += n_ * math.exp(-d2 / (2 * S26 * S26))
DMAX_REAL = max(malla.values())
DMAX = next(v for v in (100, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1200, 1500, 2000) if v >= DMAX_REAL)
ok(f"máximo medido {DMAX_REAL:.0f})" in B["b26"]["fuente"] and f"{DMAX}+" in B["b26"]["fuente"], "b26: la escala y el máximo del mapa de calor están en las notas")
print(f"b26: σ {SIGMA_KM} km = {S26:.1f} px; densidad máxima {DMAX_REAL:.0f} reportes/km², escala hasta {DMAX}")
burbujas.sort(key=lambda z: -z[0])
naranjas = "".join(f'<circle cx="{c["_xy"][0]:.1f}" cy="{c["_xy"][1]:.1f}" r="{K26 * math.sqrt(c["reportes"]):.1f}" fill="#d95926" fill-opacity="0.92" stroke="#14213d" stroke-width="1"{E(T1 + 0.8, 0.4, "aparece")}/>' for c in TOP_SB)


def choca(a, b, m=8):
    return a[0] < b[2] + m and b[0] < a[2] + m and a[1] < b[3] + m and b[1] < a[3] + m


def toca(caja, cx, cy, r):
    nx, ny = min(max(cx, caja[0]), caja[2]), min(max(cy, caja[1]), caja[3])
    return (nx - cx) ** 2 + (ny - cy) ** 2 < r * r


# el nombre de cada municipio, donde no hay círculos: Zapopan en el centro de sus colonias dentro del cuadro, Guadalajara sobre su borde norte
rotulos, cajas_mun = "", []
for m, nombre in MUNS.items():
    pts = [pr26(*pp[0][0]) for f, g in geo if MUNS[m] in (f["properties"].get("m") or "") for pp in g]
    pts = [q for q in pts if 760 < q[0] < 1890 and 20 < q[1] < 1060]
    mx = sum(q[0] for q in pts) / len(pts)
    my = sum(q[1] for q in pts) / len(pts) if m == "Z" else min(q[1] for q in pts) + 40
    w = len(nombre) * 24
    caja = (mx - w / 2, my - 40, mx + w / 2, my + 8)
    ok(not any(toca(caja, c["_xy"][0], c["_xy"][1], K26 * math.sqrt(c["reportes"])) for c in MAPA_SB if "_xy" in c and c["reportes"] >= 40),
       f"b26: el nombre {nombre} no pisa un círculo de 40 reportes o más")
    cajas_mun.append(caja)
    rotulos += (f'<text x="{mx:.0f}" y="{my:.0f}" text-anchor="middle" class="halo" style="font:italic 700 44px var(--serif);fill:#8f9cc4;letter-spacing:1px"'
                f'{E(0.8, 0.6, "aparece")}>{nombre}</text>')


def cruza(x0, y0, x1, y1, caja, m=6):
    return any(caja[0] - m < x0 + (x1 - x0) * s / 20 < caja[2] + m and caja[1] - m < y0 + (y1 - y0) * s / 20 < caja[3] + m for s in range(21))


LIM26 = (780, 24, 1896, 1056)
circulos = [(c["_xy"][0], c["_xy"][1], K26 * math.sqrt(c["reportes"])) for c in TOP_SB]
otros = [(c["_xy"][0], c["_xy"][1], K26 * math.sqrt(c["reportes"])) for c in MAPA_SB if "_xy" in c and c not in TOP_SB]
ocupadas, lineas_, etiquetas = list(cajas_mun), [], []
ETIQ26 = TOP_SB + [next(c for c in MAPA_SB if c["clave"] == "JARDINES DE LA CRUZ")]  # Ricardo, 1 dic: «add the colonia name for this cluster»
ok(ETIQ26[-1]["reportes"] == 320 and ETIQ26[-1]["poligonos"] == 1, "b26: Jardines de la Cruz, 320 reportes, un polígono")
for c in ETIQ26:
    x, y = c["_xy"]
    r = K26 * math.sqrt(c["reportes"])
    nombre = NOMBRE_SB[c["clave"]]
    w, h = max(len(nombre) * 15.5, len(miles(c["reportes"])) * 19) + 8, 70
    mejor = None
    for ang in (0, 180, -20, 20, -40, 40, 160, -160, 140, -140, -90, 90):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for dist in (r + 26, r + 66, r + 112, r + 164, r + 230, r + 300):
            ax, ay = x + dist * ca, y + dist * sa
            modo = "end" if ca < -0.2 else ("middle" if ca <= 0.2 else "start")
            bx = {"end": ax - w, "middle": ax - w / 2, "start": ax}[modo]
            by = ay - h / 2 if modo != "middle" else (ay - h if sa < 0 else ay)
            caja = (bx, by, bx + w, by + h)
            if caja[0] < LIM26[0] or caja[2] > LIM26[2] or caja[1] < LIM26[1] or caja[3] > LIM26[3] or any(choca(caja, o) for o in ocupadas):
                continue
            if any(cruza(x, y, ax, ay, o) for o in ocupadas) or any(cruza(*s_, caja) for s_ in lineas_):
                continue
            costo = dist + 400 * sum(toca(caja, *q) for q in circulos) + 60 * sum(toca(caja, *q) for q in otros)
            if mejor is None or costo < mejor[0]:
                mejor = (costo, caja, ax, ay, modo)
    ok(mejor is not None, f"b26: cabe la etiqueta de {nombre}")
    _, caja, ax, ay, modo = mejor
    ocupadas.append(caja)
    lineas_.append((x, y, ax, ay))
    tx = {"end": caja[2], "middle": (caja[0] + caja[2]) / 2, "start": caja[0]}[modo]
    d = math.hypot(ax - x, ay - y)
    etiquetas.append(f'<g class="obj"{E(T1 + 1.0, 0.5, "aparece")}><line x1="{x + (ax - x) / d * 10:.0f}" y1="{y + (ay - y) / d * 10:.0f}" x2="{ax:.0f}" y2="{ay:.0f}" stroke="#f3f1ea" stroke-width="2"/>'
                     f'<text x="{tx:.0f}" y="{caja[1] + 28:.0f}" text-anchor="{modo}" class="halo" style="font:italic 30px var(--serif);fill:#f3f1ea">{nombre}</text>'
                     f'<text x="{tx:.0f}" y="{caja[1] + 64:.0f}" text-anchor="{modo}" class="halo" style="font:700 32px var(--serif);fill:#f2c84b">{miles(c["reportes"])}</text></g>')
etiq_dias = "|".join(f"{int(d[8:])} {['oct', 'nov'][d[5:7] == '11']}" for d in DIAS_SB)
GRAD26 = ",".join(f"rgba({r},{g},{b},{a / 255:.2f}) {p * 100:.0f}%" for p, (r, g, b, a) in CAL_STOPS)
CAL_J = json.dumps({"stops": CAL_STOPS, "c": CAL, "s": round(S26, 2), "k": round(1 / (2 * math.pi * SIGMA_KM ** 2), 5), "max": DMAX,
                    "top": [[round(c["_xy"][0], 1), round(c["_xy"][1], 1)] for c in ETIQ26], "t1": T1}, separators=(",", ":"))
mapa26 = (f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080"><defs><clipPath id="caja26"><rect x="740" y="0" width="1180" height="1080"/></clipPath></defs>'
          f'<g clip-path="url(#caja26)"><g class="obj" data-caja="740,0,1180,1080"{E(0.4, 0.8, "aparece")}><path d="{contornos}" fill="#1b2a4d" stroke="#3d4d78" stroke-width="0.7"/></g></g></svg>'
          f'<canvas width="1920" height="1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;clip-path:inset(0 0 0 740px)" data-j=\'{CAL_J}\'{E(T0, T1 - T0, "calor")}></canvas>'
          f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080"><g clip-path="url(#caja26)">{rotulos}</g>' + "".join(etiquetas) + "</svg>")
reloj = (f'<div style="position:absolute;left:0;top:520px;width:640px"{E(T0 - 0.4, 0.4, "aparece")}>'
         f'<p class="leyenda" style="color:#b9c3dd">fecha en la lista</p>'
         f'<p style="font:italic 700 66px/1.1 var(--serif);color:#f3f1ea"{E(T0, T1 - T0, "dia", txt=etiq_dias)}>15 oct</p>'
         f'<p style="font:700 66px/1.1 var(--serif);color:#f2c84b;margin-top:30px"{E(T0, T1 - T0, "serieN", v=",".join(map(str, acum_total)))}>0</p>'
         f'<p class="leyenda" style="color:#b9c3dd">reportes en el mapa</p>'
         f'<div style="margin-top:34px;width:420px"><div style="height:18px;border-radius:3px;background:linear-gradient(90deg,{GRAD26})"></div>'
         f'<div style="position:relative;height:34px;font:28px var(--serif);color:#f3f1ea">'
         f'<span style="position:absolute;left:0;top:4px">0</span><span style="position:absolute;left:50%;top:4px;transform:translateX(-50%)">{miles(DMAX // 4)}</span>'
         f'<span style="position:absolute;right:0;top:4px">{miles(DMAX)}+</span></div>'
         f'<p class="leyenda" style="color:#b9c3dd;margin-top:6px">densidad suavizada · reportes por km²</p></div></div>')
p26 = [P("b26", L[0], 0.3), P("b26", L[1], 0.8), P("b26", L[2], 1.2)]
esc("b26", '<div class="fondo"></div>' + CAPA + mapa26 + "</div>"
    + txt("b26", p26, "oscuro", "top:-20px;bottom:auto;width:640px;justify-content:flex-start;gap:14px") + reloj)

# b26m: cuatro barras, como b17
L = lineas("b26m")
l0 = deco(L[0], "29,316", E(0.4, 1.6, "cuenta", k=29316))
barras = []
for k, (n, v) in enumerate(BARRAS_M):
    y = 150 + 200 + k * 130
    w = 760 * v / BARRAS_M[0][1]
    barras.append(f'<text x="960" y="{y}" style="font:italic 34px var(--serif);fill:#14213d"{E(1.4 + 0.3 * k, 0.4, "aparece")}>{n}</text>'
                  f'<rect x="960" y="{y + 14}" width="{w:.0f}" height="48" rx="3" fill="#1d3f9e" style="transform-box:fill-box;transform-origin:0 50%"{E(1.6 + 0.3 * k, 0.8, "crece")}/>'
                  f'<text x="{960 + w + 14:.0f}" y="{y + 52}" style="font:700 36px var(--serif);fill:#14213d"{E(2.3 + 0.3 * k, 0.4, "aparece")}>{miles(v)}</text>')
bar26m = f'<svg class="obj" style="position:absolute;left:0;top:0" width="1920" height="1080"><g>{"".join(barras)}</g></svg>'
esc("b26m", txt("b26m", [P("b26m", l0, 0.3), P("b26m", L[1], 0.8), P("b26m", L[2], 3.4)]) + CAPA + bar26m + "</div>")

# b26r: días seguidos con reportes, las tres colonias de cada lista (como /siapabot-reportes)
L = lineas("b26r")
NX, PX0, PX1 = 120, 700, 1800  # nombre; la pista de 36 días
cel = (PX1 - PX0) / 36
fin_z = DIAS_SB.index(SBJ["rango"]["Zapopan"][1])
filas, y = [], 470
k_ = 0
for m in "GZ":
    filas.append(f'<text x="{NX}" y="{y}" style="font:700 34px var(--serif);fill:#14213d"{E(1.3 + 0.2 * k_, 0.5, "aparece")}>{MUNS[m]}</text>')
    y += 22
    for c in RACHAS[m]:
        n_, a_, z_ = c["racha"]
        s0 = 1.6 + 0.35 * k_
        dias_c = {i_ for i_, _ in c["dias"]}
        puntos = "".join(f'<rect x="{PX0 + i_ * cel + 2:.1f}" y="{y + 14}" width="{cel - 4:.1f}" height="26" rx="3" fill="#1d3f9e" fill-opacity="0.22"/>' for i_ in sorted(dias_c))
        raya = ""
        if m == "Z":
            raya = (f'<rect x="{PX0 + (fin_z + 1) * cel:.1f}" y="{y + 14}" width="{(35 - fin_z) * cel:.1f}" height="26" fill="url(#rayas)"/>'
                    + (f'<text x="{PX0 + (fin_z + 1 + 35) / 2 * cel + 0:.0f}" y="{y + 36}" text-anchor="middle" style="font:italic 28px var(--serif);fill:#4f5b7a;paint-order:stroke;stroke:#fbfaf6;stroke-width:8px;stroke-linejoin:round">sin lista</text>' if c is RACHAS[m][0] else ""))
        barra = (f'<rect x="{PX0 + a_ * cel + 1:.1f}" y="{y + 8}" width="{(z_ - a_ + 1) * cel - 2:.1f}" height="38" rx="6" fill="#1d3f9e" '
                 f'style="transform-box:fill-box;transform-origin:0 50%"{E(s0 + 0.5, 1.2, "crece")}/>')
        filas.append(f'<g{E(s0, 0.4, "aparece")}><text x="{NX}" y="{y + 30}" style="font:italic 32px var(--serif);fill:#14213d">{NOMBRE_SB[c["clave"]]}</text>'
                     f'<line x1="{PX0}" y1="{y + 46}" x2="{PX1}" y2="{y + 46}" stroke="#c4cfe9" stroke-width="2"/>{raya}{puntos}</g>{barra}'
                     f'<text x="{PX0 - 24}" y="{y + 38}" text-anchor="end" style="font:700 34px var(--serif);fill:#1d3f9e"{E(s0 + 1.5, 0.4, "aparece")}>{n_}</text>')
        y += 78
        k_ += 1
    y += 48
y_eje = y - 40
ok(y_eje < 1040, "b26r: la gráfica cabe en el cuadro")
marcas = [(0, "15 oct"), (DIAS_SB.index("2026-11-01"), "1 nov"), (fin_z, "4 nov"), (35, "19 nov")]
eje = "".join(f'<text x="{PX0 + (i_ + 0.5) * cel:.0f}" y="{y_eje}" text-anchor="middle" style="font:italic 28px var(--serif);fill:#4f5b7a">{e_}</text>' for i_, e_ in marcas)
graf26r = (f'<svg class="obj" style="position:absolute;left:0;top:0" width="1920" height="1080"><defs><pattern id="rayas" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           f'<line x1="0" y1="0" x2="0" y2="10" stroke="#c4cfe9" stroke-width="4"/></pattern></defs>'
           + "".join(filas) + f'<g{E(1.3, 0.5, "aparece")}>{eje}<text x="{PX0 - 24}" y="462" text-anchor="end" style="font:italic 28px var(--serif);fill:#4f5b7a">días seguidos</text></g></svg>')
p26r = [P("b26r", L[0], 0.3), P("b26r", L[1], 0.8), P("b26r", L[2], 5.4)]
esc("b26r", txt("b26r", p26r, "ancho", "gap:10px") + CAPA + graf26r + "</div>")

# b26f: de dónde salen los reportes, solo logos (datos/logos/README.md); los canales sin logo propio van con su nombre
L = lineas("b26f")
LOGOS = AQUI / "datos" / "logos"
MUNLOG = AQUI.parent / "tlajomulco-amoniaco" / "logos"
for p_ in (LOGOS / "pnt.svg", LOGOS / "siapabot.png", LOGOS / "guazap.png", MUNLOG / "zapopan.png", MUNLOG / "guadalajara.svg"):
    ok(p_.exists(), f"b26f: {p_.name}")


def img26(p_, x, y, w, h, s, extra=""):
    return f'<img class="obj" src="{p_.as_uri()}" alt="" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-fit:contain;{extra}"{E(s, 0.5, "aparece")}>'


def chip26(nombre, cx, y, w, h, s):
    return (f'<div class="obj" style="position:absolute;left:{cx - w // 2}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{h // 2}px;'
            f'background:#fff;box-shadow:inset 0 0 0 2px #c4cfe9;display:flex;align-items:center;justify-content:center;'
            f'font:700 36px var(--serif);color:#14213d"{E(s, 0.5, "aparece")}>{nombre}</div>')


CZ, CG = 560, 1360  # centros de las dos columnas
TW, TH = 330, 84    # cada canal
SBW = TW
SBH = round(TW * 245 / 1125)
GZH = round(TW * 325 / 1172)
pnt = img26(LOGOS / "pnt.svg", 960 - 210, 250, 420, 222, 0.6)
lineas26 = (f'<svg class="obj" style="position:absolute;left:0;top:0" width="1920" height="1080"{E(1.4, 0.6, "aparece")}>'
            f'<path d="M960 490 C960 540 {CZ} 520 {CZ} 560 M960 490 C960 540 {CG} 520 {CG} 560" fill="none" stroke="#c4cfe9" stroke-width="3"/></svg>')
muns = img26(MUNLOG / "zapopan.png", CZ - 88, 562, 176, 222, 1.8) + img26(MUNLOG / "guadalajara.svg", CG - 110, 555, 220, 220, 1.8)
Y1, Y2 = 800, 920
canales = (
    # Zapopan, en el orden de sus cuentas: 24/7, SIAPA, Visores, GuaZap
    chip26("Línea 24/7", CZ - TW // 2 - 12, Y1, TW, TH, 2.6)
    + img26(LOGOS / "siapabot.png", CZ + 12, Y1 + (TH - SBH) // 2, SBW, SBH, 2.8, "border-radius:14px")
    + chip26("Visores Zapopan", CZ - TW // 2 - 12, Y2, TW, TH, 3.0)
    + img26(LOGOS / "guazap.png", CZ + 12, Y2 + (TH - GZH) // 2, TW, GZH, 3.2, "border-radius:14px;clip-path:polygon(0 0,98% 0,98% 34%,100% 34%,100% 100%,0 100%)")
    # Guadalajara: API-SIAPA, 070, GuaZap
    + img26(LOGOS / "siapabot.png", CG - TW - 12, Y1 + (TH - SBH) // 2, SBW, SBH, 2.8, "border-radius:14px")
    + chip26("070", CG + 12 + TW // 2, Y1, TW, TH, 3.0)
    + img26(LOGOS / "guazap.png", CG - TW - 12, Y2 + (TH - GZH) // 2, TW, GZH, 3.2, "border-radius:14px;clip-path:polygon(0 0,98% 0,98% 34%,100% 34%,100% 100%,0 100%)")
)
p26f = [P("b26f", L[0], 0.3)]
esc("b26f", txt("b26f", p26f, "ancho", "gap:10px") + CAPA + pnt + lineas26 + muns + canales + "</div>")

# m01
L = lineas("m01")
l1 = deco(L[1], "la fuente del agua de mala calidad", f'class="marca"{E(3.4, 1.2, "marca")}')
esc("m01", txt("m01", [P("m01", L[0], 0.3), P("m01", l1, 1.0, style="max-width:1560px"), P("m01", L[2], 5.0)], "centro grande", "gap:30px"))

# m02 y m03: la gráfica es una pieza de las dos escenas
L2, L3 = lineas("m02"), lineas("m03")
GX0, GX1, GY0, GY1 = 220, 1780, 440, 900  # caja de la gráfica en el lienzo; y=GY1 es 0 mg/L
def gx(i):
    return GX0 + i * (GX1 - GX0) / 73
def gy(v):
    return GY1 - v * (GY1 - GY0) / 4
pts = " ".join(f"{gx(i):.1f},{gy(v):.1f}" for i, (_, v) in enumerate(VAL))
a2 = B["m02"]["a"]
TL0, TL1 = a2 + 1.6, a2 + 13.0
i_ene = [m for m, _ in VAL].index("2026-01")
t_ene = TL0 + (TL1 - TL0) * i_ene / 73
ejes = "".join(f'<line x1="{GX0}" y1="{gy(v):.0f}" x2="{GX1}" y2="{gy(v):.0f}" stroke="#dfe3ec" stroke-width="1.5"/><text x="{GX0 - 14}" y="{gy(v) + 10:.0f}" text-anchor="end" style="font:28px var(--serif);fill:#4f5b7a">{v}</text>' for v in (1, 2, 3, 4))
anios = "".join(f'<text x="{gx(12 * k):.0f}" y="{GY1 + 40}" text-anchor="middle" style="font:28px var(--serif);fill:#4f5b7a">{2020 + k}</text>' for k in range(7))
grafica_ancho = GX1 - GX0 + 30
GRAF = (f'<div class="pieza" data-w="{a2},{B["m03"]["b"]}">'
        f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080"><defs><clipPath id="revela"><rect x="{GX0 - 10}" y="{GY0 - 60}" height="{GY1 - GY0 + 80}" width="0"{E(TL0, TL1 - TL0, "ancho", k=grafica_ancho)}/></clipPath></defs>'
        f'<g class="obj"{E(B["m03"]["a"] + 0.2, 0.6, "atenua", k=0.3)}>'
        f'<g{E(a2 + 0.6, 0.5, "aparece")}>{ejes}{anios}<line x1="{GX0}" y1="{GY1}" x2="{GX1}" y2="{GY1}" stroke="#14213d" stroke-width="2"/>'
        f'<text x="{GX0 - 14}" y="{GY0 - 30}" text-anchor="end" style="font:italic 28px var(--serif);fill:#4f5b7a">mg/L</text>'
        f'<line x1="{GX0}" y1="{gy(0.5):.1f}" x2="{GX1}" y2="{gy(0.5):.1f}" stroke="#d95926" stroke-width="4" stroke-dasharray="14 10"/>'
        f'<text x="{GX1}" y="{gy(0.5) + 38:.0f}" text-anchor="end" style="font:italic 28px var(--serif);fill:#d95926">límite 0.5</text></g>'
        f'<polyline points="{pts}" fill="none" stroke="#1d3f9e" stroke-width="5" stroke-linejoin="round" clip-path="url(#revela)"/>'
        f'<g{E(t_ene, 0.4, "aparece")}><circle cx="{gx(i_ene):.1f}" cy="{gy(3.62):.1f}" r="11" fill="#d95926"/>'
        f'<text x="{gx(i_ene) - 36:.0f}" y="{gy(3.62) + 10:.0f}" text-anchor="end" style="font:700 34px var(--serif);fill:#d95926">3.62</text></g>'
        f'<text x="{gx(73) + 16:.0f}" y="{gy(3.01) + 10:.0f}" style="font:700 30px var(--serif);fill:#14213d"{E(TL1 + 0.1, 0.4, "aparece")}>3.01</text>'
        f'</g></svg>'
        # sin el recorte de la gráfica del SIAPA encima: la gráfica animada ya la muestra (Ricardo, 2 dic 2026)
        f'</div>')
esc("m02", txt("m02", [P("m02", L2[0], 0.3), P("m02", L2[1], 1.0)], "ancho", "gap:16px"))
# m03: tres renglones sobre la gráfica atenuada, con lo que cada uno señala
a3 = B["m03"]["a"]
banda = f'<rect x="{gx(0):.0f}" y="{gy(0.27):.1f}" width="{gx(35) - gx(0):.0f}" height="{gy(0) - gy(0.27):.1f}" fill="#1d3f9e" fill-opacity="0.25"/><line x1="{gx(0):.0f}" y1="{gy(0.27):.1f}" x2="{gx(35):.0f}" y2="{gy(0.27):.1f}" stroke="#1d3f9e" stroke-width="4"/>'
linea3 = " ".join(f"{gx(i):.1f},{gy(v):.1f}" for i, (_, v) in enumerate(VAL[:36]))
arriba = [i for i, (m, v) in enumerate(VAL) if m in ARRIBA22]
ok(len(arriba) == 22, "m03: 22 puntos naranjas")
puntos3 = "".join(f'<circle cx="{gx(i):.1f}" cy="{gy(VAL[i][1]):.1f}" r="8" fill="#d95926"{E(3.6 + 0.05 * j, 0.2, "aparece")}/>' for j, i in enumerate(arriba))
m03vis = (CAPA + f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080">'
          f'<g{E(0.6, 0.6, "aparece")}>{banda}<polyline points="{linea3}" fill="none" stroke="#1d3f9e" stroke-width="5"/></g>{puntos3}'
          f'<circle cx="{gx(i_ene):.1f}" cy="{gy(3.62):.1f}" r="24" fill="none" stroke="#d95926" stroke-width="5"{E(6.6, 0.5, "aparece")}/></svg></div>')
esc("m03", txt("m03", [P("m03", marca_b(L3[0], 1.2), 0.4, style="font-size:50px"), P("m03", marca_b(L3[1], 4.2), 3.4, style="font-size:50px"), P("m03", marca_b(L3[2], 7.2), 6.4, style="font-size:50px")], "ancho", "gap:12px") + m03vis)

# m04: los renglones del oficio, recortados como en /tlajomulco
L = lineas("m04")
ESC4 = 1.2
DOCX, DOCY = 84, 470
doc4 = [f'<div class="doc obj" style="left:{DOCX}px;top:{DOCY}px;width:{1410 * ESC4 + 60:.0f}px;height:{(40 + 39 + 48) * ESC4 + 70:.0f}px"{E(0.6, 0.5, "aparece")}>']
yy = 30
marcas4 = []
for nombre, frases in [("tlaj-planta-4", [("rebasa la capacidad operativa de la planta potabilizadora", 2.0, 0.7), ("no fue diseñada para tratar agua", 3.4, 0.5)]),
                       ("tlaj-planta-5", [("con estas características de calidad", 3.9, 0.5), ("la antigüedad de la infraestructura, la cual", 5.4, 0.5)]),
                       ("tlaj-planta-6", [("data de 1956", 5.9, 0.4)])]:
    w, h = TAM[nombre]
    doc4.append(recorte(nombre, 30, yy, ESC4))
    for fr, s0, d0 in frases:
        x0, x1 = tramo(nombre, fr)
        marcas4.append(resalta(30 + x0 * ESC4 - 4, yy - 2, (x1 - x0) * ESC4 + 8, h * ESC4 + 4, s0, d0))
    yy += h * ESC4 + 4
doc4.extend(marcas4)
doc4.append("</div>")
esc("m04", txt("m04", [P("m04", L[0], 0.3), P("m04", L[1], 1.4), P("m04", L[2], 3.0)], "ancho", "gap:14px") + CAPA + "".join(doc4) + "</div>")

# m05: los siete puntos del SIAPA con coordenadas
L = lineas("m05")
lons = [p[3] for p in PUNTOS]; lats = [p[2] for p in PUNTOS]
caja5 = [[[(min(lons) - 0.045, min(lats) - 0.03), (max(lons) + 0.03, min(lats) - 0.03), (max(lons) + 0.03, max(lats) + 0.03), (min(lons) - 0.045, max(lats) + 0.03)]]]
pr5 = Proy(caja5, (80 + 880, 150, 880, 780))
X5a, X5b = 80 + 880, 1840
alrededor = []
for f in FEATS:
    g = GEOM(f)
    xs = [pr5(*p)[0] for poly in g for ring in poly for p in ring[::8]]
    ys = [pr5(*p)[1] for poly in g for ring in poly for p in ring[::8]]
    if xs and max(xs) > X5a and min(xs) < X5b and max(ys) > 150 and min(ys) < 930:
        alrededor.append(trazo(g, pr5, 1.2))
ok(len(alrededor) > 20, f"m05: hay colonias del mapa del SIAPA alrededor de los puntos ({len(alrededor)})")
pts5, fotos5 = [], []
FOTO5_Y, FOTO5_W, FOTO5_H = 580, 450, 390  # debajo del texto (Ricardo, 30 nov: «move them below the text a little bigger»)
XY5 = {n: pr5(lon, lat) for n, _, lat, lon in PUNTOS}
def lado5(n):
    x, y = XY5[n]
    return -1 if any(m != n and math.dist(XY5[m], (x, y)) < 60 and XY5[m][0] > x for m in XY5) else 1
for j, (n, nombre, lat, lon) in enumerate(PUNTOS):
    x, y = pr5(lon, lat)
    t = 1.8 + 0.9 * j
    pts5.append(f'<g{E(t, 0.3, "aparece")}><circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="#d95926" stroke="#fff" stroke-width="3"/>'
                f'<text x="{x + 22 * lado5(n):.0f}" y="{y - 12:.0f}" text-anchor="{"end" if lado5(n) < 0 else "start"}" style="font:700 30px var(--serif);fill:#14213d">{n}</text></g>')
    url = archivo_del_commit(f"web/img/documentos/dg135-{FOTO_PUNTO[n]}-mini.webp")
    fin = 1.8 + 0.9 * (j + 1) if j < 6 else B["m05"]["b"] - B["m05"]["a"]
    fotos5.append(f'<div class="doc obj" style="left:84px;top:{FOTO5_Y}px;width:{FOTO5_W}px;height:{FOTO5_H}px;padding:6px"{E(t, fin - t, "cuadro")}>'
                  f'<img src="{url}" style="width:{FOTO5_W - 12}px;height:{FOTO5_H - 12}px;object-fit:cover" alt=""><b class="num5">{n}</b></div>')
mapa5 = (f'<svg style="position:absolute;left:0;top:0" width="1920" height="1080"><defs><clipPath id="caja5"><rect x="{X5a}" y="150" width="880" height="780"/></clipPath></defs>'
         f'<g class="obj" data-caja="960,150,880,780" clip-path="url(#caja5)"{E(0.6, 0.6, "aparece")}><path d="{"".join(alrededor)}" fill="#f1eee4" stroke="#c9cdd8" stroke-width="0.8"/></g>'
         + "".join(pts5) + "</svg>")
esc("m05", txt("m05", [P("m05", L[0], 0.3), P("m05", L[1], 1.0), P("m05", L[2], 8.6)], "", f"width:820px;gap:24px;justify-content:flex-start;bottom:{930 - FOTO5_Y + 20}px") + CAPA + mapa5 + "".join(fotos5) + "</div>")

# m06
L = lineas("m06")
l0 = deco(L[0], "«el agua que salía de las plantas de tratamiento cumplía con todas las condiciones de calidad»", f'class="marca"{E(2.6, 1.4, "marca")}')
esc("m06", f'<div class="ficha obj" style="left:80px;top:170px;width:1600px;padding:60px 70px"{E(0.3, 0.5, "aparece")}>{P("m06", l0, 0.7, style="font-size:48px")}</div>'
    + f'<div class="txt abajo" style="top:auto;height:180px">{P("m06", L[1], 4.8)}</div>')

# m07
L = lineas("m07")
ESC7 = 1.2
doc7 = [f'<div class="doc obj" style="left:187px;top:560px;width:{1238 * ESC7 + 60:.0f}px;height:{(48 + 42 + 44) * ESC7 + 70:.0f}px"{E(0.6, 0.5, "aparece")}>']
yy = 30
for nombre, frase, s in [("tlaj-sin-registros-5", "no se cuenta con", 2.6), ("tlaj-sin-registros-6", "documentales o archivos que contengan la información", 3.2), ("tlaj-sin-registros-7", None, None)]:
    w, h = TAM[nombre]
    doc7.append(recorte(nombre, 30, yy, ESC7))
    if frase:
        x0, x1 = tramo(nombre, frase)
        doc7.append(resalta(30 + x0 * ESC7 - 4, yy - 2, (x1 - x0) * ESC7 + 8, h * ESC7 + 4, s, 0.6))
    yy += h * ESC7 + 4
doc7.append("</div>")
esc("m07", txt("m07", [P("m07", L[0], 0.3), P("m07", L[1], 1.6), P("m07", L[2], 4.2)], "ancho", "gap:14px") + CAPA + "".join(doc7) + "</div>")

# b27: dos tarjetas
L = lineas("b27")
izq = (f'<div class="doc obj" style="left:120px;top:520px;width:800px;height:380px"{E(1.0, 0.5, "aparece")}>'
       + recorte("tlaj-grafica-m1", 40, 40, 0.8) + recorte("tlaj-grafica-m2", 40, 170, 1.0)
       + f'<div class="sello" style="left:440px;top:250px"{E(1.8, 0.4, "aparece")}>entregado</div>'
       + '<p class="leyenda" style="position:absolute;left:40px;bottom:24px">Tlajomulco · 24 nov</p></div>')
der = (f'<div class="doc obj" style="left:1000px;top:520px;width:800px;height:380px"{E(3.0, 0.5, "aparece")}>'
       + recorte("tlaj-reserva-m1", 40, 30, 0.8) + recorte("tlaj-reserva-m2", 40, 120, 1.0))
yy = 190
for nombre in ("tlaj-reserva-5", "tlaj-reserva-6", "tlaj-reserva-7"):
    der += recorte(nombre, 40, yy, 0.58)
    yy += TAM[nombre][1] * 0.58 + 4
der += resalta(36, 186, 1248 * 0.58 + 8, yy - 186 + 4, 4.2, 1.0) + '<p class="leyenda" style="position:absolute;left:40px;bottom:24px">SIAPA · 26 nov</p></div>'
esc("b27", txt("b27", [P("b27", L[0], 0.3), P("b27", L[1], 1.0), P("b27", L[2], 2.8), P("b27", L[3], 5.0)], "ancho", "gap:10px") + CAPA + izq + der + "</div>")

# b28: tres láminas del carrusel de Ciudad Granja, en abanico
L = lineas("b28")
lams = ""
for k, (n, rot, x) in enumerate([("02", -8, 1010), ("04", 0, 1250), ("06", 8, 1490)]):
    p = CARRUSEL / f"{n}.png"
    ok(p.exists(), f"b28: lámina {n} del carrusel de Ciudad Granja")
    lams += (f'<img class="obj" src="{p.as_uri()}" alt="" style="position:absolute;left:{x}px;top:{280 + abs(rot) * 4}px;width:320px;height:400px;border-radius:6px;'
             f'box-shadow:0 14px 30px rgba(20,33,61,.22);transform:rotate({rot}deg)"{E(0.6 + 0.3 * k, 0.5, "sube")}>')
esc("b28", txt("b28", [P("b28", L[0], 0.3)], "grande", "width:820px") + CAPA + lams + "</div>")

# b29
L = lineas("b29")
l1 = deco(L[1], "12", E(1.6, 1.0, "cuenta", k=12))
# la captura de Ricardo (30 nov), recortada al encabezado del perfil: sin menú, sin botones de su cuenta,
# sin la nota ni la burbuja de mensajes con fotos de otras cuentas (herramientas/instagram-recorte.html)
IG29 = AQUI / "datos" / "instagram-perfil-2026-11-30.png"
ok(IG29.exists() and tam_png(IG29.read_bytes()) == (590, 295), "b29: recorte del perfil, 590×295")
tel29 = (f'<div class="obj" style="position:absolute;left:960px;top:330px;width:880px;height:440px;border-radius:14px;overflow:hidden;'
         f'background:#0c1013;box-shadow:0 18px 40px rgba(20,33,61,.18)"{E(0.4, 0.5, "aparece")}>'
         f'<img src="{IG29.as_uri()}" alt="" style="display:block;width:880px;height:440px"></div>'
         f'<p class="leyenda" style="position:absolute;left:960px;top:790px;margin:0"{E(0.6, 0.5, "aparece")}><span>instagram.com/aguagdl.com.mx</span> · <span>30 nov</span></p>')
esc("b29", txt("b29", [P("b29", L[0], 0.3), P("b29", marca_b(l1, 2.8), 1.4)], "grande", "width:880px") + CAPA + tel29 + "</div>")

# b30
L = lineas("b30")
# Ricardo, 30 nov, sobre el guion aprobado: «for the last image don't add the aguagdl bot»
RETOQUES = {"b30": ("Telegram: @AvisoAguaGDLbot · Instagram: @aguagdl.com.mx", "Instagram: @aguagdl.com.mx")}
ok(L[1] == RETOQUES["b30"][0], "b30: el renglón de contacto del guion")
L[1] = RETOQUES["b30"][1]
esc("b30", txt("b30", [f'<div{E(0.3, 0.6, "aparece")}>{logo(120, 174)}</div>', P("b30", L[0], 0.6), P("b30", L[1], 1.1)], "centro grande", "gap:20px"))

# b31: datos abiertos
L = lineas("b31")
SIAPABOT_H = subprocess.run(["git", "-C", str(REPO), "show", "HEAD:web/siapabot-reportes.html"], capture_output=True, text=True, check=True).stdout
TLAJ_HEAD = subprocess.run(["git", "-C", str(REPO), "show", "HEAD:web/tlajomulco.html"], capture_output=True, text=True, check=True).stdout
ok('href="/datos/zapopan-reportes.csv"' in SIAPABOT_H and 'href="/datos/guadalajara-reportes.csv"' in SIAPABOT_H, "b31: /siapabot-reportes liga los dos CSV")
ok("No publicamos el PDF de Guadalajara porque trae la calle" in texto_de(SIAPABOT_H), "b31: /siapabot-reportes dice por qué no publica el PDF de Guadalajara")
ok('href="/datos/siapa-dg-135-2026-amoniacal.csv"' in TLAJ_HEAD and 'href="/datos/siapa-dg-135-2026.pdf"' in TLAJ_HEAD, "b31: /tlajomulco liga el CSV del amoniaco y el oficio")
ok(".claude/skills/transparencia/SKILL.md" in subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", "--name-only", "origin/main", ".claude/skills/transparencia"],
                                                           capture_output=True, text=True, check=True).stdout, "b31: la skill está en main del repositorio público")
URL = "font:700 44px/1.2 var(--serif);color:var(--cobalto);margin:-8px 0 18px"
URL2 = "font:700 38px/1.2 var(--serif);color:var(--cobalto);margin:-8px 0 0"
filas31 = [P("b31", L[0], 0.3)]
for k in range(3):
    filas31 += [P("b31", L[1 + 2 * k], 1.2 + 1.4 * k, style="font-size:44px"), P("b31", L[2 + 2 * k], 1.4 + 1.4 * k, style=URL2 if k == 2 else URL)]
filas31.append(P("b31", L[7], 4.2 + 0.4, style=URL2.replace("0 0", "0 18px")))
filas31.append(P("b31", L[8], 6.0, style="margin-top:12px"))
esc("b31", f'<div style="position:absolute;left:120px;top:80px"{E(0.2, 0.6, "aparece")}>{logo(70, 102)}</div>'
        + txt("b31", filas31, "ancho", "left:120px;top:200px;width:1700px;gap:6px"))

# ---------------------------------------------------------------- el texto en pantalla es el del guion
for b in BEATS:
    ok(b["id"] in ESC, f"{b['id']}: tiene escena")
    esperado = b["texto"].replace(*RETOQUES[b["id"]]) if b["id"] in RETOQUES else b["texto"]
    ok("<br>".join(limpia(x) for x in USADAS[b["id"]]) == esperado, f"{b['id']}: el texto en pantalla es el del guion, sin retocar (salvo RETOQUES)")

# ---------------------------------------------------------------- la regla de tiempo (b07 a b25)
R0, R1 = D(2026, 10, 13), D(2026, 12, 3)
RX0, RX1, RY = 80, 1840, 1000
def rx(d):
    return RX0 + (d - R0).days * (RX1 - RX0) / (R1 - R0).days
a7, a13, a22 = B["b07"]["a"], B["b13"]["a"], B["b22"]["a"]
REGLA = (f'<svg id="regla" width="1920" height="1080">'
         f'<line x1="{RX0}" y1="{RY}" x2="{RX1}" y2="{RY}" stroke="#14213d" stroke-width="3" style="transform-box:fill-box;transform-origin:0 50%"{E(a7 + 0.2, 0.8, "crece")}/>'
         f'<g{E(a7 + 0.6, 0.4, "aparece")}>'
         + "".join(f'<line x1="{rx(d):.1f}" y1="{RY - 8}" x2="{rx(d):.1f}" y2="{RY + 8}" stroke="#14213d" stroke-width="2"/>' for d in [D(2026, 11, 1)])
         + f'<text x="{RX0}" y="{RY + 40}" class="t">13 oct</text><text x="{rx(D(2026, 11, 1)):.0f}" y="{RY + 40}" class="t" text-anchor="middle">1 nov</text>'
         f'<text x="{RX1}" y="{RY + 40}" class="t" text-anchor="end">3 dic</text></g>'
         f'<g{E(a7 + 0.8, 0.4, "aparece")}><circle cx="{rx(D(2026, 10, 13)):.1f}" cy="{RY}" r="9" fill="#1d3f9e"/><text x="{rx(D(2026, 10, 13)):.0f}" y="{RY - 22}" class="h">1 · Avisos</text></g>'
         f'<g{E(a13 + 0.4, 0.4, "aparece")}><circle cx="{rx(D(2026, 10, 20)):.1f}" cy="{RY}" r="9" fill="#1d3f9e"/><text x="{rx(D(2026, 10, 20)):.0f}" y="{RY - 22}" class="h">2 · Quejas</text></g>'
         f'<g{E(a22 + 0.4, 0.4, "aparece")}><circle cx="{rx(D(2026, 10, 16)):.1f}" cy="{RY}" r="9" fill="#1d3f9e"/><text x="{rx(D(2026, 10, 16)):.0f}" y="{RY + 40}" class="h" style="font-size:28px">3 · Transparencia</text></g>'
         f'</svg>')
ok(rx(D(2026, 10, 16)) > RX0 + 88, "regla: la etiqueta del 16 oct no pisa «13 oct»")

# ---------------------------------------------------------------- armar
DATOS = {"dur": DUR, "top": [B["b02"]["a"], B["b30"]["a"]], "hueco": [B["b26"]["a"], B["b26"]["b"]], "regla": [B["b07"]["a"], B["b25"]["b"]]}
pl = (AQUI / "plantilla.html").read_text(encoding="utf-8")
for marca in ("<!--LOGO-->", "<!--ESCENAS-->", "<!--REGLA-->", "/*DATOS*/{}"):
    ok(pl.count(marca) == 1, f"plantilla: {marca} una vez")
pl = pl.replace("<!--LOGO-->", logo(32, 46))
pl = pl.replace("<!--ESCENAS-->", "\n".join(ESC[b["id"]] for b in BEATS) + "\n" + TEL + "\n" + GRAF)
pl = pl.replace("<!--REGLA-->", REGLA)
pl = pl.replace("/*DATOS*/{}", json.dumps(DATOS))


# ---------------------------------------------------------------- lo que se lee fuera del texto del guion está en sus notas
class Letras(HTMLParser):
    VACIAS = {"img", "br", "input", "meta", "link", "rect", "circle", "path", "line", "polyline", "image", "stop", "use", "ellipse", "polygon"}

    def __init__(self):
        super().__init__()
        self.pila, self.hay = [], defaultdict(list)

    def donde(self):
        return next((k for _, _, k in reversed(self.pila) if k), None)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        k = a.get("id") if tag == "section" and "escena" in cls else ("pieza " + a.get("data-w", "")) if "pieza" in cls else "regla" if a.get("id") == "regla" else None
        if tag not in self.VACIAS:
            self.pila.append((tag, cls, k))
        if a.get("data-txt") and self.donde() and not any("txt" in c for _, c, _ in self.pila):
            self.hay[self.donde()] += a["data-txt"].split("|")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VACIAS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in self.VACIAS or not any(t == tag for t, _, _ in self.pila):
            return
        while self.pila and self.pila.pop()[0] != tag:
            pass

    def handle_data(self, d):
        k = self.donde()
        if k and d.strip() and not any(t in ("style", "script") or "txt" in c for t, c, _ in self.pila):
            self.hay[k].append(d)


lee = Letras()
lee.feed(pl)
CREDITOS = {x for par in TILE.values() for x in par}
def notas(*ids):
    return " ".join(texto_de(B[i]["texto"] + " " + B[i]["que"] + " " + B[i]["fuente"]) for i in ids)
ok(set(lee.hay) <= set(B) | {"regla", f"pieza {B['m02']['a']},{B['m03']['b']}"}, f"pantalla: letras en {sorted(set(lee.hay) - set(B))}")
PENDIENTES = []
for k, cosas in lee.hay.items():
    pool = notas(*[b["id"] for b in BEATS if B["b07"]["a"] <= b["a"] < B["b25"]["b"]]) if k == "regla" else notas("m02", "m03") if k.startswith("pieza") else notas(k)
    for c in cosas:
        c = junta(html.unescape(c).replace("\u00a0", " "))
        if re.fullmatch(r"[\d.,]+|\d{1,2} (oct|nov|dic)|[LMJVSD]", c) or c in CREDITOS:
            continue
        # rótulos de municipio en el mapa de b20 (Ricardo, 2 dic 2026): nombres de lugar del campo «m» de las colonias, no afirmaciones
        if k == "b20" and c in MUN20.values():
            continue
        if "(p-" in c:
            PENDIENTES.append(f"{k}: {c}")
            continue
        ok(c in pool, f"{k}: «{c}» se lee en pantalla y no está en el texto ni en las notas del guion")
ok(SHA_APROBADO is None or not PENDIENTES, f"pantalla: quedan huecos pendientes en la versión aprobada: {PENDIENTES}")
for x in PENDIENTES:
    print("hueco pendiente:", x)
(AQUI / "film.html").write_text(pl, encoding="utf-8")

# la tabla de cuadros
filas_c = ["| escena | n | segundos | cuadros | movimientos (inicio–fin, s) |", "|---|---|---|---|---|"]
for b in BEATS:
    movs = sorted({(float(s), float(s) + float(d)) for s, d, _ in re.findall(r'data-e="([\d.]+),([\d.]+),([a-zN]+)"', ESC[b["id"]]) if float(d) > 0})
    lapsos = ", ".join(f"{b['a'] + s:.1f}–{b['a'] + e:.1f}" for s, e in movs[:12]) + (" …" if len(movs) > 12 else "")
    filas_c.append(f"| {b['id']} | {b['n']} | {b['a']}–{b['b']} | {b['a'] * FPS}–{b['b'] * FPS - 1} | {lapsos} |")
(AQUI / "cuadros.md").write_text("# Cuadros de la película del panel (v3 aprobada el 30 nov)\n\n" + f"{DUR} s · {DUR * FPS} cuadros a {FPS} fps. Generado por build.py.\n\n" + "\n".join(filas_c) + "\n", encoding="utf-8")
print(f"film.html: {len(pl):,} bytes · {DUR} s · {DUR * FPS} cuadros · {len(CHEQUEOS)} comprobaciones")
