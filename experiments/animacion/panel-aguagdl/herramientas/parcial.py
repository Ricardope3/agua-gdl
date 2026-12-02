#!/usr/bin/env python3
"""Re-render only some scenes of the panel film and stitch them into an earlier render.

  python3 herramientas/parcial.py --base ~/Movies/agua-gdl/panel-aguagdl-v1.mp4 --cambia b05,m03 --out ~/Movies/agua-gdl/panel-aguagdl-v2.mp4

Run build.py first: the new frame numbers come from cuadros.md and the frames from film.html.
The base's scene table is <base>-cuadros.md (copy cuadros.md there after every full render).
Scenes in --cambia, new scenes and scenes whose length changed are shot again. Every other
scene is taken from the base, but first its frames, one a second, are shot from the new film.html and
compared with the base (one frame a second): a scene that differs (a shared overlay moved, a style changed) is shot
again too. The new render gets its own -cuadros.md, so it can be the base next time, but stitch
from the original full render where you can: each pass through the video re-encodes it.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
SKILL = AQUI.parents[2] / ".claude/skills/animacion"
UMBRAL = 1.5  # mean |diff| per channel: unchanged frames measured 0.6–0.7 against v1, changed ones 3.3 and up (30 Nov)


def tabla(md):
    filas = re.findall(r"^\| (\w+) \| \d+ \| [\d–]+ \| (\d+)–(\d+) \|", Path(md).read_text(encoding="utf-8"), re.M)
    if not filas:
        sys.exit(f"{md}: no scene rows")
    return {i: (int(a), int(b) + 1) for i, a, b in filas}, [i for i, _, _ in filas]


def shoot(film, carpeta, frames, nombre=lambda f: f"{f:06d}.png"):
    os.makedirs(carpeta, exist_ok=True)

    def uno(f):
        dest = Path(carpeta) / nombre(f)
        for _ in range(3):
            with tempfile.TemporaryDirectory() as tmp:
                try:
                    subprocess.run(["sh", str(AQUI / "shoot.sh"), str(film), tmp, str(f)], timeout=90, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except subprocess.TimeoutExpired:
                    subprocess.run(["pkill", "-f", f"\\?f={f}$"], stderr=subprocess.DEVNULL)
                    continue
                png = Path(tmp) / f"{f:06d}.png"
                if png.exists() and png.stat().st_size > 0:
                    shutil.move(png, dest)
                    return
        raise RuntimeError(f"frame {f} failed three times")

    with ThreadPoolExecutor(8) as ex:
        list(ex.map(uno, frames))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--cambia", default="", help="scene ids to shoot again, comma-separated")
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--sin-comparar", action="store_true", help="skip the three-frame check of reused scenes")
    o = ap.parse_args()
    base = Path(o.base).expanduser()
    out = Path(o.out).expanduser()
    if out.resolve() == base.resolve():
        sys.exit("--out must differ from --base")
    viejo, _ = tabla(base.with_name(base.stem + "-cuadros.md"))
    nuevo, orden = tabla(AQUI / "cuadros.md")
    film = AQUI / "film.html"
    if (AQUI / "build.py").stat().st_mtime > film.stat().st_mtime:
        sys.exit("build.py is newer than film.html: run build.py first")
    cambia = {x for x in o.cambia.split(",") if x}
    if cambia - set(orden):
        sys.exit(f"not in cuadros.md: {sorted(cambia - set(orden))}")

    rehacer = set(cambia)
    for i in orden:
        if i not in viejo:
            print(f"{i}: new scene, shooting"); rehacer.add(i)
        elif viejo[i][1] - viejo[i][0] != nuevo[i][1] - nuevo[i][0]:
            print(f"{i}: length changed, shooting"); rehacer.add(i)

    work = Path(tempfile.mkdtemp(prefix="parcial-"))
    stitch = work / "stitch"
    subprocess.run(["swiftc", "-O", "-o", str(stitch), str(SKILL / "stitch.swift")], check=True, stderr=subprocess.DEVNULL)

    if not o.sin_comparar:
        reusa = [i for i in orden if i not in rehacer]
        muestras = []  # (scene, k, new frame, old frame)
        for i in reusa:
            n = nuevo[i][1] - nuevo[i][0]
            for k, d in enumerate(sorted({*range(15, n - 15, o.fps), n - 16})):  # one a second: three per scene missed b06's moved fill (30 Nov)
                muestras.append((i, k, nuevo[i][0] + d, viejo[i][0] + d))
        cmp = work / "cmp"
        shoot(film, cmp, sorted({m[2] for m in muestras}))
        subprocess.run([str(stitch), "--frame", str(base), *[x for m in muestras for x in (str(m[3]), str(cmp / f"v{m[3]:06d}.png"))]], check=True)
        peor = {}
        for i, k, fn, fv in muestras:
            d = float(subprocess.run([str(stitch), "--diff", str(cmp / f"{fn:06d}.png"), str(cmp / f"v{fv:06d}.png")],
                                     check=True, capture_output=True, text=True).stdout)
            peor[i] = max(peor.get(i, 0), d)
        for i in reusa:
            marca = "  DIFFERS, shooting" if peor[i] > UMBRAL else ""
            print(f"{i}: reuse check {peor[i]:.2f}{marca}")
            if peor[i] > UMBRAL:
                rehacer.add(i)

    partes = []
    for i in orden:
        if i in rehacer:
            a, b = nuevo[i]
            carpeta = work / f"esc-{i}"
            print(f"{i}: shooting frames {a}–{b - 1} ({b - a})", flush=True)
            shoot(film, carpeta, range(a, b))
            partes.append(str(carpeta))
        else:
            partes.append(f"{base}:{viejo[i][0]}-{viejo[i][1]}")
    # merge consecutive ranges of the base into one part
    junto = []
    for p in partes:
        if junto and ".mp4:" in p and ".mp4:" in junto[-1]:
            a0, a1 = junto[-1].rsplit(":", 1)[1].split("-")
            b0, b1 = p.rsplit(":", 1)[1].split("-")
            if a1 == b0:
                junto[-1] = f"{base}:{a0}-{b1}"; continue
        junto.append(p)
    subprocess.run([str(stitch), str(out), str(o.fps), *junto], check=True)
    total = nuevo[orden[-1]][1]
    shutil.copy2(AQUI / "cuadros.md", out.with_name(out.stem + "-cuadros.md"))
    print(f"shot again: {', '.join(i for i in orden if i in rehacer) or 'none'} · expected {total} frames · work files in {work}")


main()
