#!/usr/bin/env python3
"""Stills before a render: six frames of each test, tiled into one strip per test.

  python3 herramientas/fotos.py <outdir>            # all ten
  python3 herramientas/fotos.py <outdir> 2 5        # only tests 2 and 5
  python3 herramientas/fotos.py <outdir> 4 --t 3.3 3.4 3.5   # test 4 at these local times

Writes <outdir>/NN-nombre.png (six frames side by side, 360 px each). Needs Chrome, node and ffmpeg; nothing to install.
ESCENAS below must match escenas.js (name, seconds); nothing checks it, so change both.
"""
import pathlib
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent.parent
RODAR = AQUI.parents[2] / ".claude/skills/wrapped-animation/herramientas/rodar.mjs"
FPS = 30
# name, seconds, six local times worth looking at (entrances, the move's middle, the rest)
ESCENAS = [
    ("cartucho", 6.0, [.45, .7, 1.5, 2.9, 3.4, 5.0]),
    ("muro", 7.0, [.3, 1.2, 2.4, 3.3, 3.7, 5.8]),
    ("cuenta", 6.5, [.5, 1.5, 2.2, 2.9, 3.5, 5.5]),
    ("estela", 7.0, [.4, .9, 2.0, 3.35, 3.5, 6.0]),
    ("rueda", 7.6, [.5, 1.1, 2.15, 3.0, 5.5, 7.0]),
    ("relieve", 7.0, [.3, 1.5, 2.6, 4.4, 5.2, 6.5]),
    ("cincel", 7.0, [.7, 1.4, 2.5, 3.8, 4.8, 6.5]),
    ("mosaico", 6.5, [.4, .8, 1.3, 1.9, 3.0, 6.0]),
    ("tanda", 7.5, [.5, 1.2, 1.9, 3.0, 4.5, 7.0]),
    ("carta", 8.0, [.5, 1.5, 2.05, 3.65, 4.9, 7.0]),
]


def inicio(n):
    return sum(d for _, d, _ in ESCENAS[: n - 1])


def main():
    args = sys.argv[1:]
    out = pathlib.Path(args.pop(0)).resolve()
    tiempos = None
    if "--t" in args:
        i = args.index("--t")
        tiempos = [float(x) for x in args[i + 1:]]
        args = args[:i]
    cuales = [int(a) for a in args] or list(range(1, len(ESCENAS) + 1))
    (out / "cuadros").mkdir(parents=True, exist_ok=True)
    plan = {n: [round((inicio(n) + t) * FPS) for t in (tiempos or ESCENAS[n - 1][2])] for n in cuales}
    lista = out / "cuadros.txt"
    lista.write_text(" ".join(str(f) for fs in plan.values() for f in fs))
    subprocess.run(["node", str(RODAR), str(AQUI / "film.html"), str(out / "cuadros"), str(lista)], check=True, timeout=600)
    for n, fs in plan.items():
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for f in fs:
            cmd += ["-i", str(out / "cuadros" / f"{f:06d}.png")]
        cmd += ["-filter_complex", "".join(f"[{i}:v]scale=360:-1[v{i}];" for i in range(len(fs))) + "".join(f"[v{i}]" for i in range(len(fs))) + f"hstack=inputs={len(fs)}", "-frames:v", "1", "-update", "1",
                str(out / f"{n:02d}-{ESCENAS[n - 1][0]}.png")]
        subprocess.run(cmd, check=True, timeout=120)
        print(f"{n:02d} {ESCENAS[n - 1][0]}: frames {fs}")


if __name__ == "__main__":
    main()
