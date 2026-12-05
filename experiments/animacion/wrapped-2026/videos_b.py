"""videos_b.py: the frames of the film's five video tiles (n2: two, n3: three), as fotos/videos-b/<tile>/0000.jpg … one per 1/30 s.

Each tile is a stretch of its clip, cut to the tile's shape and scaled to its size at 4K (escala 2); the scene shows frame floor((t - entrance) * 30)
(escenas-v417.js, vidAt). Ricardo's calls, 5 Dec 2026: no sound; n3's left column is his police clip (after render b: it must show the officer beating
the young man); the Colmena clip plays with the child's face blurred in every frame and the group's name left on; marchers' faces and the man covering
his mouth (bottom right) are not blurred; the TikTok watermark, which carries the uploader's name, stays out. Every crop keeps it out (as render a's
stills did), and every frame is read with Vision afterwards (marcas.swift): a frame with TikTok's name or the uploader's in it stops the script.
Vision must first find the watermark in a whole frame known to show it (CONTROL), or the script stops.

Stretches, crops and the child's boxes were chosen beside the clips (README «Render b» and «After render b: n3 alone»).
Run from this folder: python3 videos_b.py [tile …]
Needs ffmpeg, numpy and swiftc. Clips and frames are third-party and stay out of git (videos/, fotos/).
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
V = AQUI / "videos"; POLICIA = Path.home() / "Movies/agua-gdl/panel-aguagdl/policebrutality.mp4"
FPS = 30
# name: clip, start (s), frames, crop (x, y, w, h in the clip's pixels), size out. Frames: the tile's time on screen (n2 from 2.0 s of a 7.5 s
# scene; n3 from 2.4 + 0.2 i s of an 11 s scene) plus one, except the Colmena tile, cut at the clip's cut: it holds its last frame for one.
# n3 since render b (Ricardo, 5 Dec 2026: the tiles didn't show the police beating the young man): the police clip fills the left column, 398×820
# on the stage, and the water cannon is gone; render b's cannon tile was (n3-mega-marcha.mp4, 32.6, 247, (0, 190, 576, 576), (800, 800)).
TILES = {
    "n2-vallarta": (V / "n2-descarga-x/n2-vallarta-norte.mp4", 0.0, 166, (0, 129, 478, 598), (800, 1000)),   # render a's still: t 0, full width, 15 % down
    "n2-rosario": (V / "n2-descarga-fb/n2-el-rosario.mp4", 0.0, 166, (0, 130, 480, 600), (800, 1000)),      # the same
    "n3-policia": (POLICIA, 0.0, 259, (146, 70, 354, 729), (800, 1648)),       # Ricardo's clip: an officer raises a baton over the young man and swings
    # it down at him in about frames 20-80 (his head near x 300, y 520). Watermark (Vision text and the logo, 5 Dec 2026): left x 10-137, y 467-561,
    # to frame 147; then bottom right, logo x 513-552, y 775-818, text x 440-574, y 820-873. x 146-500, y 70-799 clears both. Render b's tile was
    # (146, 90, 430, 430), square.
    "n3-colmena": (V / "n3-no-son-tres.mp4", 2.9, 251, (0, 664, 1080, 1080), (800, 800)),   # render a's still (9.7 s); from y 664, below a picture-in-picture
    # of a man in a suit that reaches row 662 until 3.77 s; 251 frames, to the cut at 11.27 s (a split screen follows)
    "n3-humo": (V / "n3-mega-marcha.mp4", 13.0, 247, (0, 610, 402, 402), (800, 800)),      # render a's still (19.4 s): the man in the smoke; left of the watermark (x 436);
    # third tile since render b, so it enters at 2.8 s: 247 frames (241 in b)
}
# The uploaders' names are read from videos/marcas.txt (one a line; ignored by git, like the clips): the repo is public. Without it the check is blind.
if not (V / "marcas.txt").exists(): sys.exit("falta videos/marcas.txt: los nombres de quienes subieron los videos, uno por línea")
NOMBRES = [l.strip() for l in (V / "marcas.txt").read_text().splitlines() if l.strip()]
MARCA = re.compile("|".join([r"tik", r"t[il1]k\s*t[o0]k", "@"] + [re.escape(n) for n in NOMBRES]), re.I)

def corre(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode: sys.exit(f"falló: {' '.join(map(str, cmd))}\n{r.stderr.decode()[-800:]}")
    return r.stdout

def leer(png, w, h):
    return np.frombuffer(corre(["ffmpeg", "-nostdin", "-v", "error", "-i", png, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]), np.uint8).reshape(h, w, 3).copy()

def escribir(a, png):
    h, w, _ = a.shape
    corre(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", png], input=a.tobytes())

def caja_blur(a, r):
    """Box blur of radius r, three passes (close to a Gaussian)."""
    a = a.astype(np.float32)
    for _ in range(3):
        for ax in (0, 1):
            pad = [(0, 0)] * 3; pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax)
            a = ((c[2 * r + 1:] - c[:-2 * r - 1]) if ax == 0 else (c[:, 2 * r + 1:] - c[:, :-2 * r - 1])) / (2 * r + 1)
    return a

def difuminar(a, caja):
    """Blur an ellipse around the box (1.5 times its size), its edge feathered, so nothing of the face can be read."""
    H, W, _ = a.shape; x, y, w, h = caja; cx, cy = x + w / 2, y + h / 2; rx, ry = w * .75, h * .75
    x0, x1, y0, y1 = max(0, int(cx - rx * 1.4)), min(W, int(cx + rx * 1.4)), max(0, int(cy - ry * 1.4)), min(H, int(cy + ry * 1.4))
    z = a[y0:y1, x0:x1]; b = caja_blur(z, max(6, int(max(w, h) / 5)))
    yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    m = np.clip((1.25 - d) / .25, 0, 1)[..., None]
    a[y0:y1, x0:x1] = (z * (1 - m) + b * m).round().astype(np.uint8)

def marcas(pngs, herr):
    exe, src = herr / "marcas", AQUI / "marcas.swift"
    if not exe.exists() or exe.stat().st_mtime < src.stat().st_mtime: corre(["swiftc", "-O", "-o", str(exe), str(src)])
    out = []
    for i in range(0, len(pngs), 40): out += [json.loads(l) for l in corre([str(exe), *map(str, pngs[i:i + 40])]).decode().splitlines()]
    malos = [d["f"] for d in out if "error" in d]
    if len(out) != len(pngs) or malos: sys.exit(f"Vision no leyó {len(pngs) - len(out)} cuadros; con error: {malos[:5]}")
    return out

# The child in the Colmena tile, in its frames (from 2.9 s of the clip), boxes [x, y, w, h] in the tile's 800 px: a still photo of him lying down
# (frames 158-175, after a white flash; his face behind a pink bottle, so the box covers his head and the bottle's edge) and the shot of him standing
# with a cloth (176-208; cuts found by frame difference). Marked by hand on a 50 px grid every 4 frames (with the crop at y 584; moved up 59 px with it) and interpolated in between: Vision's face
# finder found him in 4 of the 33 standing frames and took the kneeling woman's face for his in the photo. The blur reaches 1.5 times each box.
NINO_FOTO = (158, 175, (400, 516, 120, 125))
NINO_CLAVES = {176: (625, 86, 160, 105), 180: (630, 91, 150, 95), 184: (630, 91, 150, 90), 188: (620, 81, 160, 110), 192: (615, 61, 155, 140),
               196: (610, 61, 140, 120), 200: (600, 51, 150, 120), 204: (590, 41, 150, 120), 208: (580, 41, 150, 110)}
# In the standing shot a second small figure lies hooded at the bottom edge, one eye and the nose showing under a hand: maybe a child too, so blurred.
NINO2 = (176, 208, (310, 640, 220, 150))

def nino():
    cajas = {i: [NINO_FOTO[2]] for i in range(NINO_FOTO[0], NINO_FOTO[1] + 1)}
    ks = sorted(NINO_CLAVES)
    for k0, k1 in zip(ks, ks[1:]):
        for i in range(k0, k1 + 1):
            u = (i - k0) / (k1 - k0); cajas[i] = [tuple(round(a + (b - a) * u) for a, b in zip(NINO_CLAVES[k0], NINO_CLAVES[k1]))]
    for i in range(NINO2[0], NINO2[1] + 1): cajas[i].append(NINO2[2])
    return cajas

# Positive control: the march clip's whole frame at 13.0 s shows the watermark (read on 5 Dec 2026). If Vision can't find it there, a clean read
# of the tiles proves nothing, so the script stops before any tile.
CONTROL = (V / "n3-mega-marcha.mp4", 13.0)

def control(herr):
    png = herr / "control.png"
    try:
        corre(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(CONTROL[1]), "-i", str(CONTROL[0]), "-frames:v", "1", str(png)])
        ve = any(MARCA.search(t["s"]) for t in marcas([png], herr)[0]["texto"])
    finally:
        png.unlink(missing_ok=True)
    if not ve: sys.exit(f"control: Vision no lee la marca en el cuadro entero de {CONTROL[0].name} a {CONTROL[1]} s; la revisión de los cuadros no vale")

def tile(nombre, herr):
    # The extracted PNGs are removed however the tile ends: an exit at the Vision check comes before the blur, and would leave the child's face.
    tmp = herr / nombre
    try: _tile(nombre, tmp, herr)
    finally: shutil.rmtree(tmp, ignore_errors=True)

def _tile(nombre, tmp, herr):
    clip, t0, n, (cx, cy, cw, ch), (ow, oh) = TILES[nombre]
    shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    corre(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t0), "-i", str(clip), "-an", "-vf", f"fps={FPS},crop={cw}:{ch}:{cx}:{cy},scale={ow}:{oh}:flags=lanczos",
           "-frames:v", str(n), "-start_number", "0", str(tmp / "%04d.png")])
    pngs = sorted(tmp.glob("*.png")); assert len(pngs) == n, (nombre, len(pngs), n)
    lect = marcas(pngs, herr)
    malas = [os.path.basename(d["f"]) for d in lect if any(MARCA.search(t["s"]) for t in d["texto"])]   # names only: the text read may be an uploader's
    if malas: sys.exit(f"{nombre}: la marca de TikTok sale en {len(malas)} cuadros, p. ej. {malas[:5]}")
    nota = {"tile": nombre, "clip": clip.name, "desde": t0, "cuadros": n, "recorte": [cx, cy, cw, ch], "textos": sorted({t["s"] for d in lect for t in d["texto"]})}
    if nombre == "n3-colmena":
        cajas = nino(); nota["nino"] = {i: [list(b) for b in bs] for i, bs in cajas.items()}
        for i, bs in cajas.items():
            a = leer(pngs[i], ow, oh)
            for b in bs: difuminar(a, b)
            escribir(a, pngs[i])
    dest = AQUI / "fotos/videos-b" / nombre; shutil.rmtree(dest, ignore_errors=True); dest.mkdir(parents=True)
    corre(["ffmpeg", "-nostdin", "-v", "error", "-start_number", "0", "-i", str(tmp / "%04d.png"), "-q:v", "2", "-start_number", "0", str(dest / "%04d.jpg")])
    assert len(list(dest.glob("*.jpg"))) == n
    (dest.parent / f"{nombre}.json").write_text(json.dumps(nota, ensure_ascii=False, indent=1))
    print(nombre, n, "cuadros;", len(nota["textos"]), "textos distintos leídos, en el .json (no se imprimen)", f"niño difuminado en {len(nota['nino'])} cuadros" if "nino" in nota else "")

if __name__ == "__main__":
    herr = Path(tempfile.gettempdir()) / "videos-b"; herr.mkdir(exist_ok=True)
    control(herr)
    for nombre in sys.argv[1:] or TILES: tile(nombre, herr)
