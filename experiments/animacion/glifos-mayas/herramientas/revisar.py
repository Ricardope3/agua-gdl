#!/usr/bin/env python3
"""revisar.py <videos folder> <out folder>: the encoded loops of the second set (11-29) as they stand in the folder.

Writes three files: hechos.txt (each loop's width, height, pixel format, colour space, rate, frames and bytes, then
the two row files with their length), mov.txt (retrato.py mov over each whole loop: change per half second and per
tenth of a second, and whether the loop closes) and pasos.txt (pasos.py: where the big frame-to-frame steps fall).
Exits 1 if a loop is missing, a tool fails or a loop does not close. About 50 s for the 19 loops (5 Dec 2026).
tabla.py turns medir's numeros.txt and this mov.txt into the README's table.
"""
import pathlib
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent
RETRATO = AQUI.parents[3] / ".claude/skills/wrapped-animation/herramientas/fondos/retrato.py"


def sonda(f, mas=""):
    campos = "stream=width,height,r_frame_rate,nb_frames,pix_fmt,color_space" + mas
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", campos, "-of", "csv=p=0", str(f)],
                          capture_output=True, text=True, check=True).stdout.strip()


def main(g, out):
    g, out = pathlib.Path(g), pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    lazos = []
    for n in range(11, 30):
        f = sorted(g.glob(f"{n:02d}-*.mp4"))
        if len(f) != 1:
            sys.exit(f"loop {n}: {len(f)} files in {g}")
        lazos.append(f[0])
    hechos = [f"{f.stem} {sonda(f)} {f.stat().st_size}" for f in lazos]
    for nombre in ("gradientes-11-16.mp4", "gradientes-17-29.mp4"):
        if (g / nombre).exists():
            hechos.append(f"{nombre[:-4]} {sonda(g / nombre, ',duration')} {(g / nombre).stat().st_size}")
    (out / "hechos.txt").write_text("\n".join(hechos) + "\n")
    mal = 0
    for nombre, cmd in (("mov", [sys.executable, str(RETRATO), "mov"] + [f"{f.stem}={f}@0+8" for f in lazos]),
                        ("pasos", [sys.executable, str(AQUI / "pasos.py")] + [str(f) for f in lazos])):
        r = subprocess.run(cmd, capture_output=True, text=True)
        (out / f"{nombre}.txt").write_text(r.stdout)
        print(f"{nombre}: exit {r.returncode}, {len(r.stdout.splitlines())} lines")
        if r.returncode:
            mal = 1
            print(r.stderr[-2000:] or r.stdout[-2000:])
    raros = [h for h in hechos[:len(lazos)] if h.split()[1] != "1080,1920,yuv420p,bt709,30/1,240"]
    for h in raros:
        print("not 1080x1920 yuv420p bt709 30 fps 240 frames:", h)
    print(f"{len(lazos)} loops, {len(hechos) - len(lazos)} row files; written to {out}")
    return 1 if mal or raros else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
