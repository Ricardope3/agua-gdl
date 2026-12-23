# mosaico.py <video> <f0> <f1> [thr]: per frame, the widest bright run (the chosen tile in a fly-through):
# width, left edge, top, bottom as % of the frame, and mean luminance. Reads the video through ffmpeg.
import subprocess, sys
W, H = 216, 384
d = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", sys.argv[1], "-vf", f"fps=30,scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
thr = int(sys.argv[4]) if len(sys.argv) > 4 else 60
for f in range(int(sys.argv[2]), int(sys.argv[3])):
    fr = d[f * W * H:(f + 1) * W * H]; best = (0, 0, 0)
    for y in range(40, 340):
        row = fr[y * W:(y + 1) * W]; run = 0
        for x in range(W):
            if row[x] > thr:
                run += 1
                if run > best[0]: best = (run, y, x - run + 1)
            else: run = 0
    cx = best[2] + best[0] // 2; y0 = y1 = best[1]
    while y0 > 0 and fr[y0 * W + cx] > thr: y0 -= 1
    while y1 < H - 1 and fr[y1 * W + cx] > thr: y1 += 1
    lum = sum(fr[y * W + cx] for y in range(y0 + 1, y1)) / max(1, y1 - y0 - 1)
    print(f"f{f} t{f/30:.3f} w{best[0]/W*100:5.1f}% x{best[2]/W*100:5.1f}% top{(y0+1)/H*100:5.1f}% bot{y1/H*100:5.1f}% lum{lum:5.0f}")
