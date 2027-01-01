#!/usr/bin/env python3
"""rodar-rapido.py <film.html> <carpeta> <desde> <hasta> [opciones]: rodaje a 4K sin grano, con el grano puesto al codificar (2 dic 2026).

El #grain de la película es fijo (rnd(42), nunca se mueve), así que se puede quitar al rodar y poner después:
  1. hace una copia del HTML con #grain oculto (junto al original, por las rutas relativas; se borra al final);
  2. reparte los cuadros que falten entre varios rodar-x.mjs (un Chrome para muchos cuadros, JPEG 95 por omisión);
     si uno se cuelga, ese cuadro y los 10 siguientes de su lista van con shoot.sh (un Chrome por cuadro) y sigue;
  3. con --mp4, codifica en una pasada: la secuencia y el grano a 4K (grano.mjs, vecino más cercano) por
     blend overlay al 10 % (el cuadro manda, como el backdrop en CSS), libx264 -crf 18 (o --borrador: VideoToolbox).
La carpeta lleva un archivo SIN-GRANO: no mezcles sus cuadros con los de shoot.sh/rodar-h (que traen el grano puesto).
Para empalmar en una carpeta vieja con grano, --granar <carpeta> escribe PNG con el grano ya puesto.

Opciones: --tiradores 8  --fmt jpeg|png  --escala 2  --mp4 salida.mp4  --borrador  --granar <carpeta>  --solo-codificar
Ejemplo:  python3 rodar-rapido.py ../film-wrapped-v3.html ~/Movies/agua-gdl/panel-aguagdl/cuadros/v3-rapido 5190 5429 --mp4 /tmp/b26m.mp4
"""
import argparse, os, re, signal, subprocess, sys, tempfile, threading, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RX, GRANO, SHOOT = os.path.join(AQUI, "rodar-x.mjs"), os.path.join(AQUI, "grano.mjs"), os.path.join(AQUI, "..", "shoot.sh")
CSS = "#grain { opacity: .10; mix-blend-mode: overlay;"
BLEND = "[0]format=gbrp[a];[1]format=gbrp[b];[a][b]blend=all_mode=overlay:all_opacity=0.1:shortest=1"

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("html"); ap.add_argument("out"); ap.add_argument("desde", type=int); ap.add_argument("hasta", type=int)
ap.add_argument("--tiradores", type=int, default=8); ap.add_argument("--fmt", choices=("jpeg", "png"), default="jpeg")
ap.add_argument("--escala", default="2"); ap.add_argument("--mp4"); ap.add_argument("--borrador", action="store_true")
ap.add_argument("--granar"); ap.add_argument("--solo-codificar", action="store_true")
a = ap.parse_args()
html, out = os.path.abspath(a.html), os.path.abspath(os.path.expanduser(a.out))
ext = "jpg" if a.fmt == "jpeg" else "png"
cuadros = range(a.desde, a.hasta + 1)
os.makedirs(out, exist_ok=True)

# las carpetas de cuadros comparten archivos por enlaces duros: Chrome y ffmpeg escriben en el sitio y cambiarían todas
for f in os.listdir(out)[:50]:
    if f[:6].isdigit() and os.stat(os.path.join(out, f)).st_nlink > 1:
        sys.exit(f"{out} tiene cuadros con enlaces duros ({f}): rueda en una carpeta nueva")
marca = os.path.join(out, "SIN-GRANO")
if any(f[:6].isdigit() for f in os.listdir(out)) and not os.path.exists(marca):
    sys.exit(f"{out} ya tiene cuadros con grano: usa una carpeta nueva")
open(marca, "w").write(f"{os.path.basename(html)}: cuadros sin #grain; el grano se pone al codificar (rodar-rapido.py)\n")

def ruta(f): return os.path.join(out, f"{f:06d}.{ext}")
def tiene(f): return os.path.exists(ruta(f)) and os.path.getsize(ruta(f)) > 10000

src = open(html, encoding="utf-8").read()
if src.count(CSS) != 1: sys.exit(f"no encuentro «{CSS}» una vez en {html}: el grano cambió, revisa antes de rodar")
sin = html[:-5] + ".rapido-singrano.html"

def limpiar(*_):
    if os.path.exists(sin): os.remove(sin)
    if _: sys.exit(1)
signal.signal(signal.SIGTERM, limpiar); signal.signal(signal.SIGINT, limpiar)

def rodar():
    faltan = [f for f in cuadros if not tiene(f)]
    print(f"faltan {len(faltan)} de {len(cuadros)}, {a.tiradores} tiradores, {a.fmt}", flush=True)
    if not faltan: return
    open(sin, "w", encoding="utf-8").write(src.replace(CSS, "#grain { display: none; opacity: .10; mix-blend-mode: overlay;"))
    colgados, errores, t0, listo = [], [], time.time(), threading.Event()

    def por_shoot(g):
        if a.fmt == "png":
            subprocess.run(["sh", SHOOT, sin, out, str(g)], env={**os.environ, "SCALE": a.escala}, timeout=120)
        else:
            with tempfile.TemporaryDirectory() as t:
                subprocess.run(["sh", SHOOT, sin, t, str(g)], env={**os.environ, "SCALE": a.escala}, timeout=120)
                p = os.path.join(t, f"{g:06d}.png")
                if os.path.exists(p): subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", p, "-q:v", "1", ruta(g)], timeout=60)

    def tirador(lista):
        while lista:
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as t:
                t.write("\n".join(map(str, lista)))
            try:
                r = subprocess.run(["node", RX, sin, out, t.name, a.escala], capture_output=True, text=True,
                                   env={**os.environ, "FMT": a.fmt}, timeout=25 * len(lista) + 60)
                txt = r.stdout
            except subprocess.TimeoutExpired as e:
                txt = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
                errores.append(f"rodar-x pasó su plazo con {len(lista)} cuadros")
            os.unlink(t.name)
            if "ERRORES:" in txt: errores.append(txt[txt.index("ERRORES:"):][:500])
            malo = [int(l.split()[1]) for l in txt.splitlines() if l.startswith("COLGADO ") and l.split()[1].isdigit()]
            if malo:
                f = malo[0]; colgados.append(f); i = lista.index(f) if f in lista else 0
                for g in lista[i:i + 11]:
                    if not tiene(g): por_shoot(g)
            antes = len(lista); lista = [f for f in lista if not tiene(f)]
            if lista and len(lista) == antes:
                errores.append(f"un tirador no avanzó y deja {len(lista)}: {txt[-300:]}"); return

    def avance():  # cada 30 s: si no avanza, se ve enseguida
        hechos0 = len(cuadros) - len(faltan)
        while not listo.wait(30):
            h = sum(1 for f in cuadros if tiene(f)) - hechos0; dt = time.time() - t0
            print(f"  {time.strftime('%H:%M:%S')} {h}/{len(faltan)} ({h / dt * 60:.0f}/min, colgados {len(colgados)})", flush=True)

    hilos = [threading.Thread(target=tirador, args=(faltan[i::a.tiradores],)) for i in range(a.tiradores)]
    v = threading.Thread(target=avance, daemon=True); v.start()
    for h in hilos: h.start()
    for h in hilos: h.join()
    listo.set(); dt = time.time() - t0
    quedan = [f for f in cuadros if not tiene(f)]
    print(f"rodados {len(faltan) - len(quedan)} en {dt:.0f} s ({(len(faltan) - len(quedan)) / dt * 60:.0f}/min); "
          f"colgados (con shoot.sh): {sorted(colgados)}; quedan {len(quedan)} {quedan[:10]}", flush=True)
    if errores: print("ERRORES:\n" + "\n".join(errores), flush=True)
    if quedan: sys.exit("faltan cuadros: no codifico")

def grano4k():
    g = os.path.join(out, "grano-4k.png")
    with tempfile.NamedTemporaryFile(suffix=".gray") as t:
        subprocess.run(["node", GRANO, html, t.name], check=True, timeout=60)
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "1920x1080", "-i", t.name,
                        "-vf", "scale=3840:2160:flags=neighbor", "-pix_fmt", "rgb24", g], check=True, timeout=60)
    return g

def codificar(g):
    enc = ["-c:v", "h264_videotoolbox", "-q:v", "65"] if a.borrador else ["-c:v", "libx264", "-crf", "18", "-preset", "medium"]
    t0 = time.time()
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-stats", "-y", "-framerate", "30", "-start_number", str(a.desde), "-i", f"{out}/%06d.{ext}",
                    "-loop", "1", "-framerate", "30", "-i", g, "-filter_complex", BLEND + ",format=yuv420p",
                    "-frames:v", str(len(cuadros)), *enc, "-movflags", "+faststart", os.path.abspath(os.path.expanduser(a.mp4))], check=True)
    print(f"codificado {len(cuadros)} cuadros en {time.time() - t0:.0f} s → {a.mp4}", flush=True)

def granar(g):
    d = os.path.abspath(os.path.expanduser(a.granar)); os.makedirs(d, exist_ok=True)
    # ffmpeg escribe en el sitio: en una carpeta de enlaces duros cambiaría todas las películas que comparten el archivo
    if any(os.path.exists(f"{d}/{f:06d}.png") for f in cuadros) or any(f[:6].isdigit() and os.stat(os.path.join(d, f)).st_nlink > 1 for f in os.listdir(d)[:50]):
        sys.exit(f"{d} ya tiene cuadros de este tramo o enlaces duros: --granar va a una carpeta nueva")
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-framerate", "30", "-start_number", str(a.desde), "-i", f"{out}/%06d.{ext}",
                    "-loop", "1", "-framerate", "30", "-i", g, "-filter_complex", BLEND + ",format=rgb24",
                    "-frames:v", str(len(cuadros)), "-start_number", str(a.desde), f"{d}/%06d.png"], check=True)
    print(f"PNG con grano en {d}", flush=True)

try:
    if not a.solo_codificar: rodar()
    if a.mp4 or a.granar:
        g = grano4k()
        if a.mp4: codificar(g)
        if a.granar: granar(g)
finally:
    limpiar()
