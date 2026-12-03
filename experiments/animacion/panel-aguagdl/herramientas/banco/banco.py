#!/usr/bin/env python3
"""banco.py [variantes]: pruebas de velocidad del rodaje a 4K de film-wrapped.html (2 dic 2026).

Toma los mismos 16 cuadros (de todas las escenas, con los que colgaron: 600, 2121, 3401, 7076) de varias formas,
cuatro tiradores en paralelo, y mide el tiempo de reloj. La referencia son los cuadros de v2 ya tomados con shoot.sh
(frames-wrapped-v2-4k): cada variante se compara con ellos por PSNR (inf = idéntico; más de 45 dB no se ve).

Variantes: base (shoot.sh, como v2), cpu (rodar-h tal cual: se cuelga a 4K), gpu (Chrome con ANGLE sobre Metal),
singrano (cpu sin grano; el grano se pone después con ffmpeg, mezcla overlay al 10 % como el CSS), singrano-jpeg,
gpu-singrano, y la codificación (libx264 contra h264_videotoolbox en 300 cuadros). Escribe resultados.md junto a los cuadros.
Uso: python3 banco.py            (todas)   |   python3 banco.py gpu singrano
"""
import os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
PANEL = os.path.dirname(os.path.dirname(AQUI))
HTML = os.path.join(PANEL, "film-wrapped.html")
SIN = os.path.join(PANEL, "film-banco-singrano.html")  # junto al original, por las rutas relativas; se borra al final
RX, SHOOT = os.path.join(os.path.dirname(AQUI), "rodar-x.mjs"), os.path.join(PANEL, "shoot.sh")
M = os.path.expanduser("~/Movies/agua-gdl/panel-aguagdl")
REF = os.path.join(M, "frames-wrapped-v2-4k")
OUT = os.path.join(M, "banco")
CUADROS = [0, 300, 600, 900, 1300, 1700, 2121, 2500, 3000, 3401, 3450, 4000, 4600, 5300, 6000, 7076]
N = 4
res = []

def log(s):
    print(s, flush=True); res.append(s)

def psnr(a, b):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", a, "-i", b, "-lavfi", "psnr", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"average:(\S+)", r.stderr)
    return m.group(1) if m else "?"

def rodar(nombre, html, env):
    d = os.path.join(OUT, nombre); os.makedirs(d, exist_ok=True)
    partes = [CUADROS[i::N] for i in range(N)]
    def uno(lista):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as t:
            t.write("\n".join(map(str, lista)))
        r = subprocess.run(["node", RX, html, d, t.name, "2"], capture_output=True, text=True, env={**os.environ, **env})
        os.unlink(t.name); return r.stdout
    t0 = time.time()
    with ThreadPoolExecutor(N) as ex:
        salidas = list(ex.map(uno, partes))
    dt = time.time() - t0
    txt = "\n".join(salidas)
    colg = re.findall(r"COLGADO (\d+)", txt); ms = [int(x) for x in re.findall(r"ms \d+ (\d+)", txt)]
    gl = re.findall(r"gl (.*)", txt)
    hechos = len([f for f in os.listdir(d) if f[:6].isdigit()])
    log(f"| {nombre} | {hechos}/16 | {dt:.0f} s | {dt / max(hechos, 1):.1f} s | {sum(ms) / len(ms) / 1000 if ms else 0:.1f} s | {', '.join(colg) or '—'} | {gl[0] if gl else ''} |")
    return d

def base():
    d = os.path.join(OUT, "base"); os.makedirs(d, exist_ok=True)
    t0 = time.time()
    subprocess.run(["xargs", "-P", str(N), "-n", "1", "sh", SHOOT, HTML, d], input="\n".join(map(str, CUADROS)), text=True, env={**os.environ, "SCALE": "2"})
    dt = time.time() - t0
    log(f"| base (shoot.sh) | {len(os.listdir(d))}/16 | {dt:.0f} s | {dt / 16:.1f} s | — | — | |")
    return d

def granear(d, ext):
    """el grano de la página, a 4K con vecino más cercano, mezclado overlay al 10 % (como #grain en wrapped.css)"""
    g = os.path.join(OUT, "grano-4k.png")
    if not os.path.exists(g):
        # el canvas no se saca de Chrome (toDataURL se colgó 2 h el 2 dic): grano.mjs repite rnd(42) de wrapped.js
        g1 = os.path.join(OUT, "grano.gray")
        subprocess.run(["node", os.path.join(os.path.dirname(AQUI), "grano.mjs"), HTML, g1], check=True)
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "1920x1080", "-i", g1,
                        "-vf", "scale=3840:2160:flags=neighbor", "-pix_fmt", "rgb24", g], check=True)
    o = d + "-granado"; os.makedirs(o, exist_ok=True)
    t0 = time.time()
    for f in CUADROS:
        if not os.path.exists(f"{d}/{f:06d}.{ext}"): continue
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", f"{d}/{f:06d}.{ext}", "-i", g, "-filter_complex",
                        "[0]format=gbrp[a];[1]format=gbrp[b];[a][b]blend=all_mode=overlay:all_opacity=0.1,format=rgb24", f"{o}/{f:06d}.png"], check=True)
    log(f"| + grano con ffmpeg ({os.path.basename(d)}) | | {time.time() - t0:.0f} s (16 cuadros, uno a uno) | | | | |")
    return o

def compara(d, ext="png"):
    v = [psnr(f"{d}/{f:06d}.{ext}", f"{REF}/{f:06d}.png") for f in CUADROS if os.path.exists(f"{d}/{f:06d}.{ext}")]
    num = [float(x) for x in v if x not in ("inf", "?")]
    log(f"- {os.path.basename(d)} contra v2: {v.count('inf')} idénticos de {len(v)}" + (f", el peor {min(num):.1f} dB, mediana {sorted(num)[len(num) // 2]:.1f} dB" if num else ""))

def codifica():
    for nombre, args in (("libx264 crf 18", ["-c:v", "libx264", "-crf", "18"]), ("h264_videotoolbox q 65", ["-c:v", "h264_videotoolbox", "-q:v", "65"])):
        o = os.path.join(OUT, nombre.split()[0] + ".mp4")
        t0 = time.time()
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-framerate", "30", "-start_number", "0", "-i", f"{REF}/%06d.png", "-frames:v", "300",
                        *args, "-pix_fmt", "yuv420p", o], check=True)
        dt = time.time() - t0
        q = subprocess.run(["ffmpeg", "-nostdin", "-i", o, "-framerate", "30", "-i", f"{REF}/%06d.png", "-frames:v", "300", "-lavfi", "[0][1]psnr", "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r"average:(\S+)", q.stderr)
        log(f"| {nombre} | {dt:.0f} s | {300 / dt:.1f} cuadros/s | {os.path.getsize(o) / 1e6:.0f} MB | {m.group(1) if m else '?'} dB |")

if __name__ == "__main__":
    pedir = set(sys.argv[1:]) or {"base", "cpu", "gpu", "singrano", "singrano-jpeg", "gpu-singrano", "codifica"}
    if subprocess.run(["pgrep", "-f", "ffmpeg -nostdin -loglevel error -y -framerate 30 -i"], capture_output=True).stdout:
        sys.exit("hay una codificación corriendo: espera a que termine, o los tiempos no sirven")
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    s = open(HTML, encoding="utf-8").read()
    assert s.count("#grain { opacity: .10;") == 1
    open(SIN, "w", encoding="utf-8").write(s.replace("#grain { opacity: .10;", "#grain { display: none; opacity: .10;"))
    try:
        log(f"# Banco de rodaje a 4K, {time.strftime('%d %b %Y %H:%M')}\n\n16 cuadros, {N} tiradores en paralelo, 3840×2160.\n")
        log("| variante | cuadros | reloj | por cuadro (reloj) | por cuadro (un tirador) | colgados | GPU |\n|---|---|---|---|---|---|---|")
        if "base" in pedir: base()
        if "cpu" in pedir: rodar("cpu", HTML, {})
        if "gpu" in pedir: rodar("gpu", HTML, {"GPU": "1", "INFO": "1"})
        if "singrano" in pedir: sg = rodar("singrano", SIN, {})
        if "singrano-jpeg" in pedir: sj = rodar("singrano-jpeg", SIN, {"FMT": "jpeg"})
        if "gpu-singrano" in pedir: gs = rodar("gpu-singrano", SIN, {"GPU": "1", "INFO": "1"})
        log("\n## Iguales a v2?\n")
        if "base" in pedir: compara(os.path.join(OUT, "base"))
        if "gpu" in pedir: compara(os.path.join(OUT, "gpu"))
        if "singrano" in pedir: compara(granear(sg, "png"))
        if "singrano-jpeg" in pedir: compara(granear(sj, "jpg"))
        if "gpu-singrano" in pedir: compara(granear(gs, "png"))
        if "codifica" in pedir:
            log("\n## Codificación, 300 cuadros a 4K\n\n| codificador | tiempo | velocidad | tamaño | PSNR contra los PNG |\n|---|---|---|---|---|")
            codifica()
    finally:
        os.remove(SIN)
        open(os.path.join(OUT, "resultados.md"), "w", encoding="utf-8").write("\n".join(res) + "\n")
