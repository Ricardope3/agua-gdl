#!/usr/bin/env python3
"""Stills or renders of gradientes.html (8 s loops, 240 frames each: the first ten, then the second set and its carved versions).

  python3 herramientas/gradientes.py fotos <outdir> [numbers]    # one sheet: the loops across, two moments down
  python3 herramientas/gradientes.py medir <outdir> [numbers]    # fotos, then the loops' numbers (numeros.txt) and a sheet beside the reference
  python3 herramientas/gradientes.py render <frames dir> <outdir> [numbers]   # one mp4 per loop, plus the ones rendered in a row

Numbers are 1-based places in NOMBRES; none means all. The row file is gradientes-diez.mp4 for loops 1-10 and
gradientes-<first>-<last>.mp4 for any other run of more than one.

medir is the round to run after every change to a loop: it puts three reference frames beside the ten stills
(comparacion.png; needs the clips in ~/Movies/agua-gdl/wrapped/referencia/) and prints each loop's numbers with the
skill's fondos/retrato.py. The reference's own numbers are in wrapped-animation/SKILL.md, «Designing a new background».

Frames are shot without grain (with it, the screenshot hangs); the render and the sheet lay the same grain over in ffmpeg.
Needs Chrome, node and ffmpeg. Frames are scratch; videos go outside the repo (~/Movies/agua-gdl/…).
NOMBRES must match the order of G in gradientes.js, then materiales.js.
"""
import pathlib
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent.parent
RODAR = AQUI.parents[2] / ".claude/skills/wrapped-animation/herramientas/rodar.mjs"
RETRATO = RODAR.parent / "fondos/retrato.py"
REF = pathlib.Path.home() / "Movies/agua-gdl/wrapped/referencia"
REFS = [("05-fondo-petalos.mp4", 1.2), ("04-fondo-anillos.mp4", 3.2), ("01-marca-intro.mp4", 2.4)]
HTML = AQUI / "gradientes.html"
N = 240
NOMBRES = ["barras", "cuentas", "voluta", "aros", "cartucho", "kin", "piramide", "petate", "concha", "plumas",
           "chan", "haab", "muyal", "ool", "tuup", "pakal",
           "chan-relieve", "haab-relieve", "muyal-relieve", "ool-relieve", "tuup-relieve", "pakal-relieve",
           "estela-relieve", "estela-yeso", "estela-piedra",
           "vaso-linea", "vaso-rojo", "vaso-fondo-negro", "cuenco-cafe"]
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
BLEND = "[0]format=gbrp[a];[1]format=gbrp[b];[a][b]blend=all_mode=overlay:all_opacity=0.1:shortest=1"  # the frame first: the backdrop decides
X264 = ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def grano(frames):
    """The page's grain (gradientes.js: rnd(42), one grey value per pixel), written as a PGM for ffmpeg to lay over."""
    f = frames / "grano.pgm"
    if not f.exists():
        s, out = 42, bytearray(1080 * 1920)
        for i in range(len(out)):
            x = s ^ (s >> 15)
            s = ((x * 2246822507) + 0x9E3779B9) & 0xFFFFFFFF
            out[i] = min(255, int(255 * s / 4294967296 + .5))
        f.write_bytes(b"P5 1080 1920 255\n" + bytes(out))
    return f


def codificar(frames, desde, n, mp4):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", str(desde), "-i", str(frames / "%06d.png"), "-loop", "1", "-i", str(grano(frames)),
                    "-filter_complex", BLEND + ",scale=out_color_matrix=bt709:out_range=tv", "-frames:v", str(n), *TAGS, *X264, str(mp4)], check=True, timeout=1200)


def rodar(frames, lista, partes=1):
    cuales = sorted({f // N + 1 for f in lista})
    r = subprocess.run(["node", str(AQUI / "herramientas/probar.cjs"), *map(str, cuales)], capture_output=True, text=True)   # a loop that throws would be shot as a copy of the frame before it
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.split(": ", 1)[1].split() == NOMBRES, "NOMBRES is out of step with G"
    procs, logs = [], []
    try:
        for k in range(partes):
            f = frames / f"lista-{k}.txt"
            mios = lista[k::partes]
            f.write_text(" ".join(str(x) for x in mios + mios[:1]))   # a fresh page's first frame comes out one level off on a few hundred pixels: shoot it again last (README, «What went wrong»)
            logs.append(open(frames / f"rodar-{k}.log", "w"))
            procs.append(subprocess.Popen(["node", str(RODAR), str(HTML), str(frames), str(f)], stdout=logs[-1], stderr=subprocess.STDOUT))
        for k, p in enumerate(procs):
            p.wait(timeout=1500)
            assert p.returncode == 0, f"shooter {k} failed (exit {p.returncode}; 2 = the page raised an error, 3 = a frame hung):\n" + (frames / f"rodar-{k}.log").read_text()[-1500:]
    finally:
        for p in procs:   # these shooters only, by their own objects: other sessions run rodar.mjs too
            if p.poll() is None:
                p.kill()
        for l in logs:
            l.close()
    faltan = [x for x in lista if not (frames / f"{x:06d}.png").exists()]
    assert not faltan, f"{len(faltan)} frames missing, first {faltan[:5]}"


def fotos(out, cuales):
    frames = out / "cuadros"
    frames.mkdir(parents=True, exist_ok=True)
    filas = [[(n - 1) * N + m for n in cuales] for m in (36, 156)]
    rodar(frames, [f for fila in filas for f in fila] + [f + 15 for f in filas[0]])   # and half a second after the first row, for retrato.py mov
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for fila in filas:
        for f in fila:
            cmd += ["-i", str(frames / f"{f:06d}.png")]
    k = len(cuales)
    cmd += ["-i", str(grano(frames))]
    lado = f"hstack=inputs={k}" if k > 1 else "null"   # hstack refuses a single input
    graf = "".join(f"[{i}:v]" for i in range(k)) + f"{lado}[a];" + "".join(f"[{i}:v]" for i in range(k, 2 * k)) + f"{lado}[b];[a][b]vstack,format=gbrp[h];"
    graf += f"[{2 * k}:v]format=gbrp,split={2 * k}" + "".join(f"[g{i}]" for i in range(2 * k)) + ";" + "".join(f"[g{i}]" for i in range(k)) + f"{lado}[ga];" + "".join(f"[g{i}]" for i in range(k, 2 * k)) + f"{lado}[gb];[ga][gb]vstack[gg];"
    graf += f"[h][gg]blend=all_mode=overlay:all_opacity=0.1,scale={300 * k}:-1"
    subprocess.run(cmd + ["-filter_complex", graf, "-frames:v", "1", "-update", "1", str(out / "gradientes-hoja.png")], check=True, timeout=120)
    print(out / "gradientes-hoja.png")


def medir(out, cuales):
    fotos(out, cuales)
    c = out / "cuadros"
    uno = [f"{NOMBRES[i - 1]}={c / f'{(i - 1) * N + 36:06d}.png'}" for i in cuales]
    par = [f"{NOMBRES[i - 1]}={c / f'{(i - 1) * N + 36:06d}.png'},{c / f'{(i - 1) * N + 51:06d}.png'}" for i in cuales]
    r = subprocess.run([sys.executable, str(RETRATO), *uno], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    m = subprocess.run([sys.executable, str(RETRATO), "mov", *par], capture_output=True, text=True)
    assert m.returncode == 0, m.stdout + m.stderr
    txt = r.stdout + "\n".join(l.split("   en 0.1 s")[0].split("   (two stills")[0] for l in m.stdout.splitlines()) + "\n"   # two stills have no 0.1 s steps and no seam
    (out / "numeros.txt").write_text(txt)
    print(txt)
    if all((REF / f).exists() for f, _ in REFS):
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for f, t in REFS:
            cmd += ["-ss", str(t), "-i", str(REF / f)]
        cmd += ["-i", str(out / "gradientes-hoja.png"), "-filter_complex",
                "[0:v]scale=300:533[a];[1:v]scale=300:533[b];[2:v]scale=300:533[c];[3:v]crop=iw:533:0:0[o];[a][b][c]hstack=inputs=3,pad=iw+30:ih:0:0:white[r];[r][o]hstack",
                "-frames:v", "1", "-update", "1", str(out / "comparacion.png")]
        subprocess.run(cmd, check=True, timeout=120)
        print(out / "comparacion.png")


def render(frames, out, cuales):
    frames.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    rodar(frames, [f for n in cuales for f in range((n - 1) * N, n * N)], 4)
    for n in cuales:
        mp4 = out / f"{n:02d}-{NOMBRES[n - 1]}.mp4"
        codificar(frames, (n - 1) * N, N, mp4)
        print(mp4.name)
    if len(cuales) > 1 and cuales == list(range(cuales[0], cuales[-1] + 1)):   # a run of neighbours: also in a row, in one file
        junto = out / ("gradientes-diez.mp4" if cuales == list(range(1, 11)) else f"gradientes-{cuales[0]:02d}-{cuales[-1]:02d}.mp4")
        codificar(frames, (cuales[0] - 1) * N, N * len(cuales), junto)
        print(junto.name, N * len(cuales), "frames")


def numeros(args):
    todos = list(range(1, len(NOMBRES) + 1))
    if not all(a.isdigit() and int(a) in todos for a in args):
        sys.exit(f"numbers run 1-{len(NOMBRES)}: {' '.join(args)}")
    return [int(a) for a in args] or todos


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] in ("fotos", "medir"):
        (fotos if a[0] == "fotos" else medir)(pathlib.Path(a[1]).resolve(), numeros(a[2:]))
    elif len(a) >= 3 and a[0] == "render":
        render(pathlib.Path(a[1]).resolve(), pathlib.Path(a[2]).resolve(), numeros(a[3:]))
    else:
        sys.exit(__doc__)
