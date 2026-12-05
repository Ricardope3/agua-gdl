#!/usr/bin/env python3
"""Six stills per scene, tiled 3x2, before any full shoot: the first look at a film and what goes beside the reference.

  python3 seis.py <film.html> <tiempos.json> <carpeta> [escena ...] [--momentos m.json] [--celda 360]

tiempos.json is what the film's build.py writes: {"orden": [...], "inicio": {escena: s}, "dur": {escena: s}}.
Without --momentos each scene is shot at 6 %, 22 %, 40 %, 60 %, 80 % and 97 % of its length (the last one falls inside
the 0.10 s exit when the scene has one: pass its own moments to see the final hold). m.json: {"escena": [s, s, ...]}, seconds
from the scene's start, any number of them (they are tiled three to a row).
Writes <carpeta>/<escena>.png (the sheet) and <carpeta>/cuadros/<frame>.png, prints each scene's frames, and stops with
rodar.mjs's own exit code if the page reported an error or a frame hung. It shoots with REVISAR=1, so texts that overlap, touch,
leave the frame, sit on the footer or lose contrast against what is behind them are listed before you look at a single sheet (what
that check sees and does not: rodar.mjs's header). With four scenes or more it also writes <carpeta>/todas.png, one still per scene
(the fifth moment, 80 % by default), eleven to a row: the whole film at a glance. Nothing here is a render: escala 1, PNG.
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
momentos = json.loads(Path(opcion("--momentos", "")).read_text()) if "--momentos" in a else {}
celda = int(opcion("--celda", 360))
if len(a) < 3: sys.exit(__doc__)
film, tiempos, carpeta, solo = Path(a[0]).resolve(), json.loads(Path(a[1]).read_text()), Path(a[2]), a[3:]
cuadros = carpeta / "cuadros"; cuadros.mkdir(parents=True, exist_ok=True)
FR = (.06, .22, .40, .60, .80, .97)
plan = {}
for e in tiempos["orden"]:
    if solo and e not in solo: continue
    t0, d = tiempos["inicio"][e], tiempos["dur"][e]
    ts = momentos.get(e) or [round(d * f, 3) for f in FR]
    plan[e] = [min(round((t0 + t) * 30), round((t0 + d) * 30) - 1) for t in ts]
todos = sorted({f for fs in plan.values() for f in fs})
with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lista: lista.write("\n".join(map(str, todos)))
r = nodo(["node", str(AQUI / "rodar.mjs"), str(film), str(cuadros), lista.name], 60 + 25 * len(todos), {**os.environ, "REVISAR": "1"}); malas = 0
print(r.stdout.strip())
for e, fs in plan.items():
    filas = [fs[i:i + 3] for i in range(0, len(fs), 3)]
    ent = [x for f in fs for x in ("-i", str(cuadros / f"{f:06d}.png"))]
    alto = round(celda * 16 / 9)
    fc, k, nombres = [], 0, []
    for j, fila in enumerate(filas):
        esc = "".join(f"[{k + i}]scale={celda}:-2,pad={celda + 6}:ih+6:3:3:0x333333[s{k + i}];" for i in range(len(fila)))
        relleno = "".join(f"color=0x333333:s={celda + 6}x{alto + 6}[p{j}{i}];" for i in range(3 - len(fila)))
        ins = "".join(f"[s{k + i}]" for i in range(len(fila))) + "".join(f"[p{j}{i}]" for i in range(3 - len(fila)))
        fc.append(esc + relleno + f"{ins}hstack=3[f{j}]"); nombres.append(f"[f{j}]"); k += len(fila)
    fc = ";".join(fc) + (";" + "".join(nombres) + f"vstack={len(filas)}" if len(filas) > 1 else ";[f0]null")
    q = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *ent, "-filter_complex", fc, "-frames:v", "1", str(carpeta / f"{e}.png")], capture_output=True, text=True, timeout=120)
    print(f"{e:6} cuadros {fs}" + (f"  ffmpeg: {q.stderr.strip()[:200]}" if q.returncode else "")); malas += q.returncode != 0
if len(plan) > 3:
    uno = [fs[min(4, len(fs) - 1)] for fs in plan.values()]; filas = [uno[i:i + 11] for i in range(0, len(uno), 11)]
    ent = [x for f in uno for x in ("-i", str(cuadros / f"{f:06d}.png"))]
    fc = "".join(f"[{i}]scale=236:-2,pad=iw+4:ih+4:2:2:0x333333[s{i}];" for i in range(len(uno))); k = 0
    for j, fila in enumerate(filas):
        fc += "".join(f"[s{k + i}]" for i in range(len(fila))) + (f"hstack={len(fila)}" if len(fila) > 1 else "null") + f",pad={11 * 240}:ih:0:0:0x333333[f{j}];"; k += len(fila)
    fc += "".join(f"[f{j}]" for j in range(len(filas))) + (f"vstack={len(filas)}" if len(filas) > 1 else "null")
    q = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *ent, "-filter_complex", fc, "-frames:v", "1", str(carpeta / "todas.png")], capture_output=True, text=True, timeout=180)
    print("todas.png " + " ".join(plan) + (f"  ffmpeg: {q.stderr.strip()[:200]}" if q.returncode else "")); malas += q.returncode != 0
sys.exit(r.returncode or (5 if malas else 0))
