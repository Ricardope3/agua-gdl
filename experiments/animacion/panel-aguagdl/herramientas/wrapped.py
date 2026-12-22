"""film.html (build.py, look del sitio) -> film-wrapped.html: la misma película en el look de la skill wrapped-animation, en 16:9.

No toca el guion ni los datos: toma las escenas ya armadas y comprobadas por build.py y les cambia el escenario
(fondo oscuro con grano, un acento por escena, fondos de bandas de .claude/skills/wrapped-animation/plantilla.html,
titulares anchos, entradas de 0.23 s que suben 36 px, salidas de 0.10 s, empuje entre secciones, números que ruedan).

Uso: python3 herramientas/wrapped.py   (después de build.py)
"""
import sys, re
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
REPO = AQUI.parents[2]
SRC = (AQUI / "film.html").read_text(encoding="utf-8")
PLANT = (REPO / ".claude/skills/wrapped-animation/plantilla.html").read_text(encoding="utf-8")

# ---------------------------------------------------------------- piezas del original
cuerpo = SRC[SRC.index('<div id="lienzo">') + len('<div id="lienzo">'):SRC.index("<script>")]
cuerpo = cuerpo[:cuerpo.rindex("</div>")]
m = re.search(r'<div id="top">(<svg.*?</svg>)Agua GDL</div>\s*<div id="doble"></div>', cuerpo, re.S)
LOGO = m.group(1)
cuerpo = cuerpo.replace(m.group(0), "")
guion = SRC[SRC.index("<script>"):]
DATOS = re.search(r"^const D = .*;$", guion, re.M).group(0)
CALOR = guion[guion.index("function calor("):guion.index("// Piezas:")]

# ---------------------------------------------------------------- colores: del sitio al acento de la escena
INK, INK2, INK3, CARD, SUELO, BLANCO = "var(--ink)", "var(--ink2)", "var(--ink3)", "var(--card)", "var(--suelo)", "var(--blanco)"
MAPA = {"#14213d": INK, "#1d3f9e": INK, "#4f5b7a": INK2, "#c4cfe9": INK3, "#c9cdd8": INK3, "#dfe3ec": INK3, "#8f9cc4": INK2, "#8d98b5": INK2,
        "#d95926": BLANCO, "#f3f1ea": INK, "#b9c3dd": INK2, "#f1eee4": CARD, "#fbfaf6": SUELO, "#3d4d78": INK3, "#1b2a4d": CARD}
CAMBIOS = {k: 0 for k in MAPA}


def estilo(mm):
    s = mm.group(1)
    s = s.replace("background:#fff", "background:" + CARD)
    s = re.sub(r"box-shadow:[^;\"]*rgba\(20,33,61[^;\"]*", "box-shadow:none", s)
    s = re.sub(r"\bitalic ", "", s).replace("font-style:italic", "font-style:normal")
    s = s.replace("rgba(242,200,75,.55)", "color-mix(in srgb, var(--ink) 38%, var(--suelo))")
    for k, v in MAPA.items():
        n = len(re.findall(re.escape(k), s, re.I))
        if n:
            CAMBIOS[k] += n
            s = re.sub(re.escape(k), v, s, flags=re.I)
    return 'style="' + s + '"'


cuerpo = re.sub(r'style="([^"]*)"', estilo, cuerpo)
# los atributos fill/stroke no aceptan var(): se marcan y el guion los pasa a style al cargar
ATR = dict(MAPA)
ATR["#fff"] = SUELO   # bordes blancos entre colonias


def atributo(mm):
    v = ATR.get(mm.group(2).lower())
    return f'{mm.group(1)}="{mm.group(2)}" data-c{mm.group(1)[0]}="{v}"' if v else mm.group(0)


cuerpo = re.sub(r'\b(fill|stroke)="(#[0-9a-fA-F]{3,6})"', atributo, cuerpo)
cuerpo = cuerpo.replace('stop-color="#d95926"', 'stop-color="#f4f4f4"')

# ---------------------------------------------------------------- fondos de la plantilla wrapped
a = PLANT.index("const PAL = {")
b = PLANT.index("/* ---------- scenes ---------- */")
FONDOS = PLANT[a:b]
FONDOS = re.sub(r"^/\* Timeline in seconds.*?^const DUR = [^\n]*\n", "", FONDOS, flags=re.S | re.M)
assert "const T = {" not in FONDOS and "function bgRipple" in FONDOS and "function bgArcs" in FONDOS

CSS = (AQUI / "herramientas/wrapped.css").read_text(encoding="utf-8")
JS = (AQUI / "herramientas/wrapped.js").read_text(encoding="utf-8")

out = f"""<!doctype html>
<html lang="es-MX">
<meta charset="utf-8">
<meta name="robots" content="noindex">
<title>Agua GDL · panel · look wrapped (16:9)</title>
<style>
{CSS}
</style>
<div id="lienzo">
  <div class="layer" id="lb"><canvas id="bg2" width="192" height="108"></canvas></div>
  <div class="layer" id="la"><canvas id="bg" width="192" height="108"></canvas></div>
  <div id="stage" hidden></div><div id="scenes" hidden></div>
  <div id="sube">
{cuerpo}
  </div>
  <canvas id="grain" width="270" height="480"></canvas>
  <div id="foot"><i>{LOGO}</i><span class="wide">AGUAGDL.COM</span></div>
</div>
<script>
const FPS = 30;
{FONDOS}
</script>
<script>
{DATOS}
{CALOR}
{JS}
</script>
</html>
"""
SALIDA = sys.argv[1] if len(sys.argv) > 1 else "film-wrapped.html"  # otro nombre para no pisar el que se está rodando
(AQUI / SALIDA).write_text(out, encoding="utf-8")
print(f"{SALIDA}: {len(out):,} bytes · colores cambiados en style: {CAMBIOS}")
