#!/usr/bin/env python3
"""The checks on an encoded film, against the frames it was made from (animacion step 3, for a rodar-pelicula.py render).

  python3 revisar-pelicula.py <video.mp4> <carpeta de cuadros> <tiempos.json> <salida> [--grano .10] [--cada 15] [--quietos escena:s,...]
                              [--numeros escena,...] [--clips escena,...]

Prints one line per check, «OK» or «FALLA», and exits 1 on any FALLA:
  1. the file: frames = the folder's frames = the timeline's (sum of dur x 30), size = the frames' size, 30 fps, yuv420p,
     bt709 and tv range tagged on all four fields;
  2. still stretches in the source frames: runs of 15 or more identical frames (0.5 s), listed with their scene. The grain
     is static, so a held frame is byte-identical; a scene whose background drifts has none. --quietos b8:0.9,b15:6 declares
     the ones the beat list asks for (a card waiting to be read, a slide the script marks «sin animar»); any other is a FALLA.
     quieto.mjs finds the same runs before a single frame is shot;
  3. every frame in its place: each --cada-th frame and the first and last frame of every scene are decoded from the mp4 and
     compared with their source frame plus the grain (PSNR). An encode reads 38-50 dB; a frame out of place reads under 30;
  4. one frame a second of the whole film as contact sheets (<salida>/hoja-NN.png, 30 to a sheet, ten to a row, the scene's
     name and second printed here, not on the picture), to be looked at: this tool does not judge them;
  5. <salida>/movimiento.csv: per frame, the scene and the mean luma change against the frame before (at 135x240), and per
     scene the longest stretch under 0.02: a hold the beat list does not ask for is a bug;
  6. <salida>/cuadros.md: each scene's start, length and frames, to find a frame from a sheet;
  7. --numeros n1,b7: each named scene's frame 4 before its last (before the 0.1 s exit), from the mp4, four to a sheet
     (<salida>/numeros-N.png, at a third of 4K): where a rolling number lands, to read the final value;
  8. --clips b3b,n3: each named scene cut from the mp4 as <salida>/clips/<scene>.mp4 at 1080 wide, grain and all, for the
     scenes no reference clip was put beside (render b's clips came from the frames without grain).
Everything it prints also goes to <salida>/revisar.log, with the command line, so the log beside the sheets is always the run
that made them (5 Dec 2026: a log from an earlier run, ending «2 FALLA», was filed beside the passing run's psnr.log).
What it does not see: whether a move looks right. Press play.
"""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("mp4"); ap.add_argument("cuadros"); ap.add_argument("tiempos"); ap.add_argument("salida")
ap.add_argument("--grano", default=".10"); ap.add_argument("--cada", type=int, default=15)
ap.add_argument("--quietos", default="", help="still stretches the beat list asks for, as escena:seconds,escena:seconds (the longest allowed in that scene)")
ap.add_argument("--numeros", default="", help="scenes where a number lands: their last frame before the exit, four to a sheet")
ap.add_argument("--clips", default="", help="scenes to cut from the mp4 as short clips at 1080 wide")
a = ap.parse_args()
mp4, dirc, sal = (os.path.abspath(os.path.expanduser(p)) for p in (a.mp4, a.cuadros, a.salida))
os.makedirs(sal, exist_ok=True)
class Doble:
    def __init__(s, *fs): s.fs = fs
    def write(s, x): [f.write(x) for f in s.fs]
    def flush(s): [f.flush() for f in s.fs]
sys.stdout = Doble(sys.stdout, open(os.path.join(sal, "revisar.log"), "w"))
print("python3 revisar-pelicula.py " + " ".join(sys.argv[1:]))
T = json.load(open(a.tiempos)); orden = T["orden"]
ini = {e: round(T["inicio"][e] * 30) for e in orden}; fin = {e: round((T["inicio"][e] + T["dur"][e]) * 30) - 1 for e in orden}
total = round(sum(T["dur"][e] for e in orden) * 30)
def escena(f): return next((e for e in orden if ini[e] <= f <= fin[e]), "?")
arch = sorted(f for f in os.listdir(dirc) if f[:6].isdigit()); ext = arch[0].rsplit(".", 1)[1]; n0 = int(arch[0][:6])
fallas = 0
def linea(ok, txt):
    global fallas; fallas += not ok; print(("OK     " if ok else "FALLA  ") + txt, flush=True)
def ff(*args, **kw): return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *args], capture_output=True, text=True, **kw)
def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                        "stream=width,height,pix_fmt,color_range,color_space,color_primaries,color_transfer,r_frame_rate,nb_read_frames", "-of", "json", p], capture_output=True, text=True, timeout=900)
    return json.loads(r.stdout)["streams"][0]

# 1. the file
v = probe(mp4); c = probe(os.path.join(dirc, arch[0]))
linea(int(v["nb_read_frames"]) == len(arch) == total, f"frames: file {v['nb_read_frames']}, folder {len(arch)}, timeline {total}")
linea((v["width"], v["height"]) == (c["width"], c["height"]), f"size {v['width']}x{v['height']} (frames {c['width']}x{c['height']})")
linea(v["r_frame_rate"] == "30/1" and v["pix_fmt"] == "yuv420p", f"{v['r_frame_rate']} fps, {v['pix_fmt']}")
tags = [v.get(k) for k in ("color_range", "color_space", "color_primaries", "color_transfer")]
linea(tags == ["tv", "bt709", "bt709", "bt709"], f"colour tags {tags}")

# 2. frozen stretches in the source
h = [hashlib.md5(open(os.path.join(dirc, f), "rb").read()).digest() for f in arch]
runs, i = [], 0
while i < len(h):
    j = i
    while j + 1 < len(h) and h[j + 1] == h[i]: j += 1
    if j - i + 1 >= 15: runs.append((n0 + i, n0 + j))
    i = j + 1
dicho = {k: float(v) for k, v in (x.split(":") for x in a.quietos.split(",") if x)}
de_mas = [(x, y) for x, y in runs if (y - x + 1) / 30 > dicho.get(escena(x), 0) + 1e-6]
linea(not de_mas, "still stretches of 0.5 s or more in the source frames: " + ("none" if not runs else "; ".join(f"{x}-{y} ({escena(x)}, {(y - x + 1) / 30:.2f} s{'' if (x, y) in de_mas else ', declared'})" for x, y in runs)))

# 3. every frame in its place
elegidos = sorted({f for f in range(n0, n0 + len(arch)) if (f - n0) % a.cada == 0} | {ini[e] for e in orden} | {fin[e] for e in orden})
elegidos = [f for f in elegidos if n0 <= f < n0 + len(arch)]
bordes = sorted({f for e in orden for f in (ini[e], fin[e])} - {f for f in elegidos if (f - n0) % a.cada == 0})
sel = f"not(mod(n\\,{a.cada}))" + "".join(f"+eq(n\\,{f - n0})" for f in bordes)
grano = os.path.join(dirc, "grano.png"); con = os.path.exists(os.path.join(dirc, "SIN-GRANO")) and os.path.exists(grano)
with tempfile.TemporaryDirectory() as d:
    for k, f in enumerate(elegidos): os.symlink(os.path.join(dirc, f"{f:06d}.{ext}"), os.path.join(d, f"{k:06d}.{ext}"))
    st = os.path.join(sal, "psnr.log")
    # round(): setpts truncates, and N/30/TB lands a hair under the whole number for some N (245, 246, 247 on 5 Dec 2026), so those frames were
    # paired with the source frame before theirs and read 31 dB in a film that was right.
    src = (f"[1]format=gbrp16le[x];[2]format=gbrp16le[g];[x][g]blend=all_mode=overlay:all_opacity={a.grano}:shortest=1,format=gbrp[o]" if con else "[1]format=gbrp[o]")
    r = ff("-i", mp4, "-framerate", "30", "-i", f"{d}/%06d.{ext}", *(["-loop", "1", "-framerate", "30", "-i", grano] if con else []),
           "-filter_complex", f"[0]select='{sel}',setpts='round(N/30/TB)',format=gbrp[m];{src};[m][o]psnr=stats_file={st}:shortest=1", "-fps_mode", "passthrough", "-f", "null", "-", timeout=3600)
    if r.returncode: print(r.stderr[-600:])
ps = [float(m) if m != "inf" else 99. for m in re.findall(r"psnr_avg:(\S+)", open(st).read())] if os.path.exists(st) else []
bajos = [(elegidos[k], p) for k, p in enumerate(ps) if p < 36]
linea(len(ps) == len(elegidos) and not bajos, f"mp4 against its frames{' + grain' if con else ''}: {len(ps)} of {len(elegidos)} frames compared"
      + (f", PSNR {min(ps):.1f}-{max(ps):.1f} dB, mean {sum(ps) / len(ps):.1f}" if ps else "")
      + ("" if not bajos else "; under 36 dB: " + ", ".join(f"{f} ({escena(f)}) {p:.1f}" for f, p in bajos[:12])))

# 4. one frame a second, as sheets
seg = total // 30 + (1 if total % 30 else 0); hojas = (seg + 29) // 30
r = ff("-y", "-i", mp4, "-vf", "select='not(mod(n\\,30))',scale=216:-2,tile=10x3:padding=4:color=0x333333", "-fps_mode", "passthrough", os.path.join(sal, "hoja-%02d.png"), timeout=1800)
if r.returncode: print(r.stderr[-300:])
for k in range(hojas):
    print(f"       hoja-{k + 1:02d}.png  s {k * 30}-{min(seg, (k + 1) * 30) - 1}: " + " ".join(f"{e}@{ini[e] / 30:.0f}" for e in orden if k * 900 <= ini[e] < (k + 1) * 900), flush=True)
linea(all(os.path.exists(os.path.join(sal, f"hoja-{k + 1:02d}.png")) for k in range(hojas)), f"{hojas} contact sheets written")

# 5. motion
mv = os.path.join(sal, "mov.txt")
r = ff("-i", mp4, "-vf", f"scale=135:240,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file={mv}", "-f", "null", "-", timeout=1800)
if r.returncode: print(r.stderr[-300:])
ys = [float(x) for x in re.findall(r"YAVG=(\S+)", open(mv).read())] if os.path.exists(mv) else []
if os.path.exists(mv): os.remove(mv)
linea(len(ys) == len(arch) - 1, f"motion: {len(ys)} frame-to-frame changes read of {len(arch) - 1}")
with open(os.path.join(sal, "movimiento.csv"), "w") as o:
    o.write("cuadro,escena,cambio\n")
    for k, y in enumerate(ys): o.write(f"{n0 + k + 1},{escena(n0 + k + 1)},{y:.4f}\n")
print("       movimiento.csv (mean luma change per frame; per scene: mean, peak, longest stretch under 0.02)")
for e in orden:
    s = ys[max(0, ini[e] - n0 - 1):fin[e] - n0]; mejor = cur = 0
    for y in s: cur = cur + 1 if y < .02 else 0; mejor = max(mejor, cur)
    if s: print(f"       {e:6} mean {sum(s) / len(s):.3f}  peak {max(s):.2f}  quietest stretch {mejor / 30:.2f} s", flush=True)
# 6. the frame table
with open(os.path.join(sal, "cuadros.md"), "w") as o:
    o.write(f"# {os.path.basename(mp4)}: scenes and frames\n\n{v['width']}x{v['height']}, 30 fps, {total:,} frames, {total / 30:.1f} s. Frame = round(second x 30). "
            "hoja-NN.png: one frame a second, ten to a row.\n\n| scene | starts (s) | lasts (s) | frames |\n|---|---|---|---|\n"
            + "".join(f"| {e} | {T['inicio'][e]:.1f} | {T['dur'][e]:.1f} | {ini[e]}-{fin[e]} |\n" for e in orden))
print("       cuadros.md (scene, start, length, frames)")

# 7. where the numbers land
nums = [e for e in a.numeros.split(",") if e]
if nums:
    mal = [e for e in nums if e not in ini]
    if not mal: nums = sorted(set(nums), key=lambda e: ini[e])   # ffmpeg's select gives frames in film order: the labels must follow it
    linea(not mal, "numeros: " + (f"not in the timeline: {mal}" if mal else ", ".join(f"{e}@{fin[e] - 4}" for e in nums)))
    for k in range(0, len(nums) if not mal else 0, 4):
        fs = [fin[e] - 4 for e in nums[k:k + 4]]; hoja = os.path.join(sal, f"numeros-{k // 4 + 1}.png")
        r = ff("-y", "-i", mp4, "-vf", "select='" + "+".join(f"eq(n\\,{f - n0})" for f in fs) + f"',scale={v['width'] // 3}:-2,tile={len(fs)}x1:padding=8:color=0x333333",
               "-frames:v", "1", "-fps_mode", "passthrough", hoja, timeout=1800)
        linea(r.returncode == 0 and os.path.exists(hoja), f"numeros-{k // 4 + 1}.png: " + " ".join(nums[k:k + 4]) + (f" ({r.stderr[-200:]})" if r.returncode else ""))

# 8. short clips of named scenes, from the mp4
for e in [e for e in a.clips.split(",") if e]:
    if e not in ini: linea(False, f"clip {e}: not in the timeline"); continue
    os.makedirs(os.path.join(sal, "clips"), exist_ok=True); cl = os.path.join(sal, "clips", f"{e}.mp4"); n = fin[e] - ini[e] + 1
    r = ff("-y", "-i", mp4, "-vf", f"trim=start_frame={ini[e] - n0}:end_frame={fin[e] - n0 + 1},setpts=PTS-STARTPTS,scale=1080:-2:flags=lanczos", "-an",
           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", cl, timeout=1800)
    got = int(probe(cl)["nb_read_frames"]) if r.returncode == 0 and os.path.exists(cl) else 0
    linea(got == n, f"clip {e}: {got} of {n} frames → clips/{e}.mp4" + (f" ({r.stderr[-200:]})" if r.returncode else ""))
print(f"{fallas} FALLA" if fallas else "all checks OK (the sheets and the motion table are for you to read)")
sys.exit(1 if fallas else 0)
