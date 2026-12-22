"""Does a background beat? Finds brightness jumps that repeat, their period, and how much they lift the heights.

  python3 pulso.py <recording> <start s> <length s> [ramp.json]

Reads the lower half of the recording at 60 fps (ffmpeg on PATH; numpy). Prints the jumps of the mean
brightness (a beat is a rise within one or two frames that repeats at a fixed spacing while the picture
is slow), the spacing between them, the rise's shape by frame averaged over the beats, and, with a ramp
(a JSON list of [position, "#rrggbb"], as WAVE_RAMP in plantilla.html), the height just after a beat
against just before. Also prints the recording's keyframe spacing: ticks at that spacing are the codec's,
not the picture's. Where the picture moves fast the jump hides in the motion: count back from a clear
beat by the period and check those frames by eye on a time strip of one column.
Run 2 Dec 2026 on recording 11-05-59 (9 s, 14 s, WAVE_RAMP): keyframes every 1.0 s; jumps 0.750 s apart
(median) at 10.950, 11.700, 13.183-16.200 and 19.183-22.183 s; height after / before 1.04-1.05 on the
slow beats. What it gets wrong, so read the output with care: the jumps before 10.6 s are the waves
coming in, not beats; the beats at 16.93-18.43 s are weaker and fall under its threshold; a beat inside
the slide-out reads below 1 (11.700: 0.978) because the picture moved; and the printed rise's tail is
bent by those same beats. WAVE_BEAT in plantilla.html is the rise from ten slow beats only
(14.683-21.433 s, the brightest twentieth of the cells): up in two frames, held five, gone after sixteen.
"""
import json, subprocess, sys
import numpy as np

rec, t0, dur = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
W, H, FPS = 201, 218, 60
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", rec, "-vf",
                      f"fps={FPS},crop=iw:ih/2:0:ih/2,scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                     stdin=subprocess.DEVNULL, capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
L = a.mean(3)
m = L[:, :, 60:140].mean((1, 2))
d = np.diff(m)
print(f"frames {len(a)} ({t0}-{t0 + len(a) / FPS:.2f} s)")

keys = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-skip_frame", "nokey", "-show_entries", "frame=pts_time",
                       "-of", "csv=p=0", rec], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout.split()
ks = np.diff([float(k.strip(",")) for k in keys if k.strip(",")])
if len(ks): print(f"keyframes: {len(ks) + 1}, spacing median {np.median(ks):.3f} s")

# a beat: the mean rises by more than five times the usual frame-to-frame change, over at most two frames
thr = 5 * np.median(np.abs(d)) + .2
beats = []
for i in range(2, len(d) - 45):
    r = m[i + 1] - m[i - 1]
    if r > thr and r >= max(m[j + 1] - m[j - 1] for j in range(i - 2, i + 3)) and (not beats or i - beats[-1] > 6):
        beats.append(i)
print("jumps at (s):", " ".join(f"{t0 + (i + 1) / FPS:.3f}" for i in beats))
if len(beats) > 2:
    gaps = np.diff(beats) / FPS
    print("spacing (s):", " ".join(f"{g:.3f}" for g in gaps), f"| median {np.median(gaps):.3f}")
    per = np.median(gaps)
    reg = [b for k, b in enumerate(beats) if (k and abs((b - beats[k - 1]) / FPS - per) < .03) or (k + 1 < len(beats) and abs((beats[k + 1] - b) / FPS - per) < .03)]
    print(f"regular beats: {len(reg)} of {len(beats)}")
    if reg:
        dd = np.zeros((H, W), np.float32)
        for b in reg: dd += L[b + 2:b + 6].mean(0) - L[b - 6:b - 1].mean(0)
        mask = dd > np.percentile(dd, 95)
        prof = np.zeros(34)
        for b in reg:
            s = L[b - 7:b + 27][:, mask].mean(1); prof += s - s[:5].mean()
        prof /= prof.max()
        print("rise by frame (-7..26 from the jump), share of its peak:", " ".join(f"{v:.2f}" for v in prof))
        if len(sys.argv) > 4:
            ramp = json.load(open(sys.argv[4])); xs = np.array([r[0] for r in ramp])
            cs = np.array([[int(r[1][k:k + 2], 16) for k in (1, 3, 5)] for r in ramp], float)
            g = np.linspace(0, 1, 501); tab = np.stack([np.interp(g, xs, cs[:, k]) for k in range(3)], 1).astype(np.float32)
            def height(img):
                p = img.reshape(-1, 3); out = np.empty(len(p), np.float32)
                for s in range(0, len(p), 8000): out[s:s + 8000] = g[((p[s:s + 8000, None, :] - tab[None]) ** 2).sum(2).argmin(1)]
                return out.reshape(img.shape[:2])
            for b in reg[:6]:
                h0, h1 = height(a[b - 6:b - 1].mean(0)), height(a[b + 2:b + 6].mean(0))
                k = (h0 > .15) & (np.arange(W)[None, :] > 40)   # the lit part; the left edge holds the recording's button
                print(f"beat {t0 + (b + 1) / FPS:.3f} s: height after / before {(h0[k] * h1[k]).sum() / (h0[k] ** 2).sum():.3f} over {k.sum()} cells")
