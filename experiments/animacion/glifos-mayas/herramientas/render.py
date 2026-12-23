#!/usr/bin/env python3
"""Shoots and encodes the ten tests: one mp4 each, plus the ten in a row.

  python3 herramientas/render.py <frames dir> <out dir>          # all ten
  python3 herramientas/render.py <frames dir> <out dir> 2 5      # only tests 2 and 5 (and the film, if all frames exist)

Four headless Chromes shoot at once (rodar.mjs, 1080x1920 PNG, renderAt(f/30)); ffmpeg encodes with the colours tagged.
The frames dir is scratch (about 1 GB for all ten); the out dir is where the videos go (~/Movies/agua-gdl/…, never the repo).
Each step has a deadline. Run it under `caffeinate -dis`.
"""
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fotos import AQUI, ESCENAS, FPS, RODAR, inicio  # noqa: E402

TAGS = ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
X264 = ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def cuadros(n):
    a = round(inicio(n) * FPS)
    return a, round(ESCENAS[n - 1][1] * FPS)


def main():
    frames = pathlib.Path(sys.argv[1]).resolve()
    out = pathlib.Path(sys.argv[2]).resolve()
    cuales = [int(a) for a in sys.argv[3:]] or list(range(1, len(ESCENAS) + 1))
    frames.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    todos = [f for n in cuales for f in range(cuadros(n)[0], cuadros(n)[0] + cuadros(n)[1])]
    procs, logs = [], []
    try:
        for k in range(4):
            lista = frames / f"lista-{k}.txt"
            lista.write_text(" ".join(str(f) for f in todos[k::4]))
            logs.append(open(frames / f"rodar-{k}.log", "w"))
            procs.append(subprocess.Popen(["node", str(RODAR), str(AQUI / "film.html"), str(frames), str(lista)], stdout=logs[-1], stderr=subprocess.STDOUT))
        for k, p in enumerate(procs):
            p.wait(timeout=1500)
            assert p.returncode == 0, f"shooter {k} failed (exit {p.returncode}; 2 = the page raised an error, 3 = a frame hung):\n" + (frames / f"rodar-{k}.log").read_text()[-1500:]
    finally:
        for p in procs:
            if p.poll() is None:
                p.kill()
        for l in logs:
            l.close()
    faltan = [f for f in todos if not (frames / f"{f:06d}.png").exists()]
    assert not faltan, f"{len(faltan)} frames missing, first {faltan[:5]}"
    for n in cuales:
        a, k = cuadros(n)
        mp4 = out / f"{n:02d}-{ESCENAS[n - 1][0]}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(a), "-i", str(frames / "%06d.png"), "-frames:v", str(k), *TAGS, *X264, str(mp4)], check=True, timeout=600)
        print(mp4.name, k, "frames")
    total = round(sum(d for _, d, _ in ESCENAS) * FPS)
    if all((frames / f"{f:06d}.png").exists() for f in range(total)):
        mp4 = out / "glifos-mayas-diez-pruebas.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", "0", "-i", str(frames / "%06d.png"), "-frames:v", str(total), *TAGS, *X264, str(mp4)], check=True, timeout=1200)
        print(mp4.name, total, "frames")


if __name__ == "__main__":
    main()
