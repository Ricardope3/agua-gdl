"""hojas.py <videos folder> <out folder>: the photo-beside-still sheet for the materials and the before/after sheets (frame 36 = 1.2 s of each loop, top 1080x700 of the frame, as in the first sheet)."""
import pathlib, subprocess, sys
G, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
VIEJO = G / "anteriores/bloques-cuadrados"
def uno(carpeta, n):
    f = sorted(carpeta.glob(f"{n:02d}-*.mp4")); assert len(f) == 1, (carpeta, n, f); return f[0]
CELDA = "select=eq(n\\,36),crop=1080:700:0:0,scale=540:350,format=rgb24"
def run(entradas, graf, salida):
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y"]
    for e in entradas: cmd += ["-i", str(e)]
    subprocess.run(cmd + ["-filter_complex", graf, "-frames:v", "1", "-update", "1", str(salida)], check=True, timeout=300)
    print(salida.name, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(salida)], capture_output=True, text=True).stdout.strip())
# 1. photo | still, three rows of two pairs; the photo cells are the first sheet's own
lazos = [24, 25, 26, 27, 28, 29]
cajas = [(0, 0), (1080, 0), (0, 350), (1080, 350), (0, 700), (1080, 700)]
g = "[0:v]format=rgb24,split=6" + "".join(f"[p{i}]" for i in range(6)) + ";"
g += "".join(f"[p{i}]crop=540:350:{x}:{y}[a{i}];" for i, (x, y) in enumerate(cajas))
g += "".join(f"[{i + 1}:v]{CELDA}[s{i}];" for i in range(6))
g += "".join(f"[a{2 * r}][s{2 * r}][a{2 * r + 1}][s{2 * r + 1}]hstack=inputs=4[r{r}];" for r in range(3))
g += "[r0][r1][r2]vstack=inputs=3"
run([VIEJO / "materiales-comparacion.png"] + [uno(G, n) for n in lazos], g, OUT / "materiales-comparacion.png")
# 2. before (top row) and after (bottom row), a white strip between
for nombre, lazos in (("antes-y-despues-signos.png", [15, 16, 18, 20, 21, 22]), ("antes-y-despues-muros-y-vasijas.png", [23, 24, 25, 26, 27, 28, 29])):
    k = len(lazos)
    g = "".join(f"[{i}:v]{CELDA}[v{i}];" for i in range(2 * k))
    g += "".join(f"[v{i}]" for i in range(k)) + f"hstack=inputs={k},pad=iw:ih+14:0:0:white[a];"
    g += "".join(f"[v{i}]" for i in range(k, 2 * k)) + f"hstack=inputs={k}[b];[a][b]vstack"
    run([uno(VIEJO, n) for n in lazos] + [uno(G, n) for n in lazos], g, OUT / nombre)
