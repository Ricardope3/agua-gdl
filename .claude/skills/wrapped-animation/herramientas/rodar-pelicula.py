#!/usr/bin/env python3
"""A whole film (or a stretch of it) at 4K, any stage size: shot without the grain, the grain added while encoding.

  python3 rodar-pelicula.py <film.html> <carpeta> <desde> <hasta> [--mp4 salida.mp4] [--escala 2] [--tiradores 8]
                            [--fmt jpeg|png] [--comprobar 16] [--crf 18] [--solo-codificar]

The portrait twin of experiments/animacion/panel-aguagdl/herramientas/rodar-rapido.py (which is fixed at 1920x1080), written
5 Dec 2026 for wrapped-2026: at escala 2 a PNG capture with the grain on hung on the first frame tried, and JPEG frames with the
grain baked in would send the grain through JPEG. So:
  1. the stage size is read from the film's own <canvas id="grain" width height>;
  2. a copy of the film with #grain hidden is written beside it (relative paths) and removed at the end;
  3. the missing frames are dealt to several rodar.mjs (one Chrome each, every call with a deadline), as JPEG 95 or, with
     --fmt png, lossless. JPEG: a hung frame is retried alone in a fresh Chrome, twice. PNG: the hung frame and the next 30
     of that shooter's list are taken at once as WebP at quality 100 and turned into PNG (listed in POR-WEBP.txt): retrying a
     PNG that hangs stalled the first run, and the hang comes back on the same frames in a fresh Chrome (render b's photo
     collage, 4 shooters of 4). Chrome's WebP at 100 is lossless (PSNR inf against a PNG capture of
     the same frame) and shot every frame tried that had fallen back in render b: eight from six scenes alone (1.8-5.6 s a
     frame) and 44 of the collage in a test run. Until 5 Dec 2026 the fallback was JPEG 100 (POR-JPEG.txt, still read): three of
     render b's 922 such frames read 37.8, 40.8 and 43.4 dB in blue against the lossless frame. Frames already in the folder are
     kept, so a stopped run resumes where it was;
  4. --comprobar N shoots N frames again, each alone in a fresh Chrome, and wants them identical (PSNR inf): frames must not
     depend on which frame the same Chrome drew before;
  5. --mp4 encodes once: the grain is computed from the film's own rnd() and grain loop (refused if they changed), enlarged
     by nearest neighbour as image-rendering: pixelated does, and laid by blend overlay at the CSS opacity with the frame as the
     first input (in CSS the backdrop decides), at 16 bits (at 8 the blend truncates and the whole frame reads half a level
     darker: 26.36 against the page's 26.87 on the ground, 26.84 at 16 bits); libx264, bt709, tv range, tagged.
The folder gets a SIN-GRANO file: never mix its frames with grained ones. Progress prints every 30 s; run it under caffeinate -dis.
A page error (rodar.mjs «ERRORES») stops before encoding: a scene that throws shoots as an empty stage.
"""
import argparse, hashlib, os, random, re, signal, subprocess, sys, tempfile, threading, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RODAR = os.path.join(AQUI, "rodar.mjs")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = "#grain { opacity: .10; mix-blend-mode: overlay;"
GRANO_JS = r"""
const fs = require("fs"); const [html, out, W, H] = process.argv.slice(1); const s = fs.readFileSync(html, "utf8");
const rndSrc = s.match(/function rnd\(seed\) \{[^\n]*\}/)?.[0];
const bucle = `im = x.createImageData(${W}, ${H}), r = rnd(42);\n  for (let i = 0; i < im.data.length; i += 4) { const v = 255 * r(); im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }`;
if (!rndSrc || !s.includes(bucle)) { console.error("the film's grain is not the loop this tool knows: read it before shooting"); process.exit(2); }
const r = new Function(rndSrc + "; return rnd;")()(42), a = new Uint8ClampedArray(W * H);
for (let i = 0; i < a.length; i++) a[i] = 255 * r();
fs.writeFileSync(out, a);
"""

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("html"); ap.add_argument("out"); ap.add_argument("desde", type=int); ap.add_argument("hasta", type=int)
ap.add_argument("--tiradores", type=int, default=8); ap.add_argument("--escala", type=int, default=2); ap.add_argument("--mp4")
ap.add_argument("--fmt", choices=("jpeg", "png"), default="jpeg"); ap.add_argument("--crf", default="18"); ap.add_argument("--comprobar", type=int, default=0); ap.add_argument("--solo-codificar", action="store_true")
a = ap.parse_args()
html, out = os.path.abspath(a.html), os.path.abspath(os.path.expanduser(a.out))
if a.mp4 and os.path.exists(os.path.expanduser(a.mp4)): sys.exit(f"{a.mp4} exists: give the render a new name (older renders are moved, never overwritten)")
cuadros = range(a.desde, a.hasta + 1)
src = open(html, encoding="utf-8").read()
m = re.search(r'<canvas id="grain" width="(\d+)" height="(\d+)">', src)
if not m: sys.exit(f"{html} has no <canvas id=\"grain\" width height>: this tool reads the stage size there")
W, H = int(m[1]), int(m[2])
if src.count(CSS) != 1: sys.exit(f"«{CSS}» is not in {html} exactly once: the grain changed, read it before shooting")
os.makedirs(out, exist_ok=True)
marca = os.path.join(out, "SIN-GRANO")
if any(f[:6].isdigit() for f in os.listdir(out)) and not os.path.exists(marca): sys.exit(f"{out} already holds frames with grain: use a new folder")
open(marca, "w").write(f"{os.path.basename(html)} {W}x{H} escala {a.escala}: frames without #grain; the grain is added while encoding (rodar-pelicula.py)\n")
sin = html[:-5] + ".rapido-singrano.html"
EXT = "jpg" if a.fmt == "jpeg" else "png"
ENV = {**os.environ, "FMT": a.fmt, "ANCHO": str(W), "ALTO": str(H)}

def ruta(f, d=None): return os.path.join(d or out, f"{f:06d}.{EXT}")
def tiene(f): return os.path.exists(ruta(f)) and os.path.getsize(ruta(f)) > 10000
parar, vivos = threading.Event(), set()
def limpiar(*_):
    parar.set()
    for p in list(vivos): p.terminate()   # SIGTERM: each rodar.mjs closes its own Chrome
    if os.path.exists(sin): os.remove(sin)
    if _: sys.exit(1)
signal.signal(signal.SIGTERM, limpiar); signal.signal(signal.SIGINT, limpiar)

def chrome(lista, destino, fmt=None):
    """One rodar.mjs over a list. Returns its output; a deadline of its own on top of rodar.mjs's 20 s a call."""
    if parar.is_set(): return "PARADO"
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as t: t.write("\n".join(map(str, lista)))
    p = subprocess.Popen(["node", RODAR, sin, destino, t.name, str(a.escala)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env={**ENV, "FMT": fmt, "Q": "100"} if fmt else ENV)
    vivos.add(p)
    try:
        return p.communicate(timeout=25 * len(lista) + 90)[0]
    except subprocess.TimeoutExpired:   # terminate, not kill: a killed node leaves its Chrome running
        p.terminate()
        try: o = p.communicate(timeout=10)[0]
        except subprocess.TimeoutExpired: p.kill(); o = p.communicate()[0]
        return (o or "") + "\nPLAZO"
    finally: vivos.discard(p); os.unlink(t.name)

def rodar():
    faltan = [f for f in cuadros if not tiene(f)]
    print(f"{W}x{H} escala {a.escala}: faltan {len(faltan)} de {len(cuadros)}, {a.tiradores} tiradores, {a.fmt}", flush=True)
    if not faltan: return
    colgados, errores, por_webp, t0, listo = [], [], [], time.time(), threading.Event()

    def tirador(lista):
        while lista and not parar.is_set():
            txt = chrome(lista, out)
            if parar.is_set(): return
            if "ERRORES:" in txt: errores.append(txt[txt.index("ERRORES:"):][:600])
            if "PLAZO" in txt: errores.append(f"a shooter passed its deadline with {len(lista)} frames")
            malo = [int(l.split()[1]) for l in txt.splitlines() if l.startswith("COLGADO ") and l.split()[1].isdigit()]
            for f in malo:
                colgados.append(f)
                if a.fmt == "png":       # PNG captures hang on some stretches (5 Dec: the photo collage, every frame from 1.5 s in); JPEG never has, and WebP shot every hung frame tried.
                    k = lista.index(f) if f in lista else 0   # Don't try again: this frame and the next 30 of the list go as lossless WebP and are turned into PNG
                    tramo = [g for g in (lista[k:k + 31] if f in lista else [f]) if not tiene(g)]
                    with tempfile.TemporaryDirectory() as d:
                        chrome(tramo, d, "webp")
                        for g in tramo:
                            wp = os.path.join(d, f"{g:06d}.webp")
                            tmp = os.path.join(out, f".{g:06d}.tmp.png")   # a leading dot: never read as a frame
                            if not os.path.exists(wp): continue   # not shot: still missing, so the no-progress check below says so
                            try: ok = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", wp, "-frames:v", "1", "-update", "1", "-pix_fmt", "rgb24", "-compression_level", "2", tmp], timeout=120).returncode == 0
                            except subprocess.TimeoutExpired: ok = False; errores.append(f"frame {g}: WebP to PNG passed 120 s")
                            if ok: os.replace(tmp, ruta(g)); por_webp.append(g)   # rgb24 like Chrome's PNGs: the WebP decodes as argb
                            elif os.path.exists(tmp): os.unlink(tmp)
                else:
                    for _ in range(2):
                        if not tiene(f): chrome([f], out)
            antes = len(lista); lista = [f for f in lista if not tiene(f)]
            if lista and len(lista) == antes: errores.append(f"a shooter made no progress and leaves {len(lista)}: {txt[-300:]}"); return

    def avance():
        hechos0 = len(cuadros) - len(faltan); ultimo, quieto = 0, 0
        while not listo.wait(30):
            h = sum(1 for f in cuadros if tiene(f)) - hechos0; dt = time.time() - t0
            quieto = quieto + 1 if h == ultimo else 0; ultimo = h
            print(f"  {time.strftime('%H:%M:%S')} {h}/{len(faltan)} ({h / dt * 60:.0f}/min, colgados {len(colgados)})" + ("  SIN AVANCE 90 s" if quieto >= 3 else ""), flush=True)

    hilos = [threading.Thread(target=tirador, args=(faltan[i::a.tiradores],)) for i in range(a.tiradores)]
    threading.Thread(target=avance, daemon=True).start()
    for h in hilos: h.start()
    for h in hilos: h.join()
    listo.set(); dt = time.time() - t0; quedan = [f for f in cuadros if not tiene(f)]
    print(f"rodados {len(faltan) - len(quedan)} en {dt:.0f} s ({(len(faltan) - len(quedan)) / dt * 60:.0f}/min); colgados {len(colgados)}; por WebP {len(por_webp)} (POR-WEBP.txt); quedan {len(quedan)} {quedan[:10]}", flush=True)
    if por_webp: open(os.path.join(out, "POR-WEBP.txt"), "a").write("\n".join(map(str, sorted(por_webp))) + "\n")
    if errores: print("ERRORES:\n" + "\n".join(sorted(set(errores))), flush=True); limpiar(); sys.exit(2)
    if quedan: limpiar(); sys.exit("frames missing: not encoding")

def comprobar(n):
    """n frames again, each alone in a fresh Chrome: the same bytes, or the frame depends on what was drawn before it."""
    jpeg = {int(x) for n in ("POR-JPEG.txt", "POR-WEBP.txt") if os.path.exists(os.path.join(out, n)) for x in open(os.path.join(out, n)).read().split()}   # those came by another road and their PNG capture hangs
    rng = random.Random(417); resto = [f for f in cuadros if f not in jpeg]; elegidos = sorted(rng.sample(resto, min(n, len(resto)))); mal = []
    if not elegidos: print("comprobar: every frame came by the fallback; none to draw again", flush=True); return
    with tempfile.TemporaryDirectory() as d:
        def uno(f): chrome([f], d)
        hs = [threading.Thread(target=uno, args=(f,)) for f in elegidos]
        for i in range(0, len(hs), a.tiradores):
            for h in hs[i:i + a.tiradores]: h.start()
            for h in hs[i:i + a.tiradores]: h.join()
        for f in elegidos:
            if not os.path.exists(ruta(f, d)): mal.append(f"{f}: not shot"); continue
            if hashlib.md5(open(ruta(f, d), "rb").read()).digest() == hashlib.md5(open(ruta(f), "rb").read()).digest(): continue
            r = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-i", ruta(f, d), "-i", ruta(f), "-lavfi", "psnr", "-f", "null", "-"], capture_output=True, text=True, timeout=120)
            p = re.search(r"average:(\S+)", r.stderr); mal.append(f"{f}: PSNR {p[1] if p else '?'}")
    print(f"comprobar: {len(elegidos)} cuadros solos ({elegidos[0]}…{elegidos[-1]}; fuera del sorteo los {len(jpeg)} tomados por WebP o JPEG), " + ("todos idénticos a los de la carpeta" if not mal else "DISTINTOS: " + "; ".join(mal)), flush=True)
    if mal: limpiar(); sys.exit(4)

def grano():
    g = os.path.join(out, "grano.png")
    with tempfile.NamedTemporaryFile(suffix=".gray") as t:
        subprocess.run(["node", "-e", GRANO_JS, html, t.name, str(W), str(H)], check=True, timeout=120)
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-i", t.name,
                        "-vf", f"scale={W * a.escala}:{H * a.escala}:flags=neighbor", "-pix_fmt", "rgb24", g], check=True, timeout=120)
    return g

def codificar(g):
    falta = [f for f in cuadros if not tiene(f)]   # image2 stops at the first gap without a word: check here (--solo-codificar comes straight here)
    if falta: sys.exit(f"{len(falta)} frames missing, not encoding: {falta[:10]}")
    op = float(re.search(r"#grain \{ opacity: ([.\d]+);", src)[1]); t0 = time.time(); mp4 = os.path.abspath(os.path.expanduser(a.mp4))
    fc = (f"[0]format=gbrp16le[a];[1]format=gbrp16le[b];[a][b]blend=all_mode=overlay:all_opacity={op}:shortest=1,"
          "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709")   # the -color_* options alone left primaries and transfer untagged
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-n", "-framerate", "30", "-start_number", str(a.desde), "-i", f"{out}/%06d.{EXT}",
                    "-loop", "1", "-framerate", "30", "-i", g, "-filter_complex", fc, "-frames:v", str(len(cuadros)),
                    "-c:v", "libx264", "-crf", a.crf, "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                    "-movflags", "+faststart", mp4], check=True, timeout=60 + 2 * len(cuadros))
    print(f"codificado {len(cuadros)} cuadros en {time.time() - t0:.0f} s → {mp4}", flush=True)

try:
    if not a.solo_codificar or a.comprobar:
        open(sin, "w", encoding="utf-8").write(src.replace(CSS, "#grain { display: none; opacity: .10; mix-blend-mode: overlay;"))
    if not a.solo_codificar: rodar()
    if a.comprobar: comprobar(a.comprobar)
    if a.mp4: codificar(grano())
finally:
    limpiar()
