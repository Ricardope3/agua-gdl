#!/usr/bin/env python3
"""Our stills beside the reference at the same moments: the reference's frames on the top row, ours under them.

  python3 junto.py <film.html> <tiempos.json> <pares.json> <carpeta> [escena ...] [--alto 560] [--clips <dir>]

pares.json says, for each scene, which reference clip it copies and which moments go together:
  {"n1": {"clip": "04-fondo-anillos.mp4", "pares": [[0.4, 1.35], [1.5, 2.45]]}}   # [seconds into our scene, seconds into the clip]
A scene may list several entries ({"b12b": [{...}, {...}]}) when it copies more than one clip; the sheets are then <escena>-1.png, <escena>-2.png.
Clips are looked up in --clips (default ~/Movies/agua-gdl/wrapped/referencia; INDICE.md there says what each shows and when).
Writes <carpeta>/<escena>.png. A phone recording is narrower than 9:16, so each row keeps its own shape and the same height.
Ours are shot with rodar.mjs at scale 1 (page errors and hung frames stop the run); nothing here is a render.
The pares file is also the record of what was compared: keep it beside the film (wrapped-2026/pares-referencia.json).
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
def nodo(args, plazo, env=None):
    """rodar.mjs with a deadline; past it, SIGTERM, on which rodar.mjs closes its Chrome (a kill would leave it running)."""
    p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    try: o, e = p.communicate(timeout=plazo)
    except subprocess.TimeoutExpired:
        p.terminate()
        try: o, e = p.communicate(timeout=10)
        except subprocess.TimeoutExpired: p.kill(); o, e = p.communicate()
    return subprocess.CompletedProcess(args, p.returncode, o, e)
a = sys.argv[1:]
def opcion(nombre, omision):
    if nombre in a: i = a.index(nombre); v = a[i + 1]; del a[i:i + 2]; return v
    return omision
alto = int(opcion("--alto", 560)); clips = Path(opcion("--clips", Path.home() / "Movies/agua-gdl/wrapped/referencia"))
if len(a) < 4: sys.exit(__doc__)
film, tiempos, pares, carpeta, solo = Path(a[0]).resolve(), json.loads(Path(a[1]).read_text()), json.loads(Path(a[2]).read_text()), Path(a[3]), a[4:]
(carpeta / "cuadros").mkdir(parents=True, exist_ok=True); (carpeta / "ref").mkdir(exist_ok=True)
hojas = []
for e, v in pares.items():
    if e.startswith("_") or (solo and e not in solo): continue
    if e not in tiempos["inicio"]: sys.exit(f"{e}: no está en tiempos.json")
    for k, p in enumerate(v if isinstance(v, list) else [v]):
        t0, d = tiempos["inicio"][e], tiempos["dur"][e]
        fs = [min(round((t0 + o) * 30), round((t0 + d) * 30) - 1) for o, _ in p["pares"]]
        hojas.append((e + (f"-{k + 1}" if isinstance(v, list) else ""), clips / p["clip"], [r for _, r in p["pares"]], fs))
todos = sorted({f for *_, fs in hojas for f in fs})
with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lista: lista.write("\n".join(map(str, todos)))
r = nodo(["node", str(AQUI / "rodar.mjs"), str(film), str(carpeta / "cuadros"), lista.name], 60 + 25 * len(todos)); malas = 0
print(r.stdout.strip())
if r.returncode: sys.exit(r.returncode)
for nombre, clip, rs, fs in hojas:
    if not clip.exists(): print(f"{nombre}: falta {clip}"); continue
    refs = []
    for i, t in enumerate(rs):
        o = carpeta / "ref" / f"{nombre}-{i}.png"; refs.append(o)
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", str(t), "-i", str(clip), "-frames:v", "1", str(o)], capture_output=True, text=True, timeout=120)
    n = len(fs); ent = [x for o in refs for x in ("-i", str(o))] + [x for f in fs for x in ("-i", str(carpeta / "cuadros" / f"{f:06d}.png"))]
    wo = round(alto * 9 / 16 / 2) * 2; ancho = n * (wo + 6)
    fc = "".join(f"[{i}]scale=-2:{alto},pad=iw+6:ih+6:3:3:white[s{i}];" for i in range(n)) + "".join(f"[{n + i}]scale={wo}:{alto},pad=iw+6:ih+6:3:3:white[s{n + i}];" for i in range(n))
    fc += "".join(f"[s{i}]" for i in range(n)) + f"hstack={n}[a];" + "".join(f"[s{n + i}]" for i in range(n)) + f"hstack={n}[b];[a]pad=max(iw\\,{ancho}):ih:0:0:white[a2];[b]pad=max(iw\\,{ancho}):ih:0:0:white[b2];[a2][b2]vstack"
    q = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *ent, "-filter_complex", fc, "-frames:v", "1", str(carpeta / f"{nombre}.png")], capture_output=True, text=True, timeout=120)
    print(f"{nombre:8} {clip.name}  ref {rs}  cuadros {fs}" + (f"  ffmpeg: {q.stderr.strip()[:300]}" if q.returncode else "")); malas += q.returncode != 0
sys.exit(5 if malas else 0)
