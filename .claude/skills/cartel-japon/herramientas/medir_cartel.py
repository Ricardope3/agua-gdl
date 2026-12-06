# medir_cartel.py <image>...: per poster, through ffmpeg: size, ratio, centre-column ramp (13 stops),
# mid-row ramp (9 stops), top colours bucketed to 8 levels, dark share, and grain (std of luma minus its 5 px blur).
import subprocess, sys
def raw(path, vf, w, h, pix="rgb24"):
    return subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf", vf, "-pix_fmt", pix, "-f", "rawvideo", "-"], capture_output=True).stdout
def dims(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])
hx = lambda p: "#%02x%02x%02x" % tuple(p)
for path in sys.argv[1:]:
    W, H = dims(path); w = 120; h = round(H * w / W)
    d = raw(path, f"scale={w}:{h}:flags=area", w, h)
    px = lambda x, y: d[(y * w + x) * 3:(y * w + x) * 3 + 3]
    def avg(x, y, r=2):
        s = [0, 0, 0]; n = 0
        for yy in range(max(0, y - r), min(h, y + r + 1)):
            for xx in range(max(0, x - r), min(w, x + r + 1)):
                p = px(xx, yy); s[0] += p[0]; s[1] += p[1]; s[2] += p[2]; n += 1
        return [v // n for v in s]
    col = [hx(avg(w // 2, round(h * k / 12 * 0.96 + h * 0.02))) for k in range(13)]
    row = [hx(avg(round(w * k / 8 * 0.94 + w * 0.03), h // 2)) for k in range(9)]
    b = {}; dark = 0
    for i in range(0, len(d), 3):
        p = d[i:i + 3]; k = tuple(min(255, (v // 32) * 32 + 16) for v in p); b[k] = b.get(k, 0) + 1
        if max(p) < 40: dark += 1
    n = w * h; top = sorted(b.items(), key=lambda kv: -kv[1])[:7]
    g = raw(path, "format=gray", W, H, "gray"); gb = raw(path, "format=gray,gblur=sigma=5", W, H, "gray")
    # grain on the smoothest 96x96 block of a 6x8 grid (lowest blurred-gradient), so type and edges stay out
    best = None
    for gy in range(8):
        for gx in range(6):
            x0 = int(W * (gx + 0.5) / 6) - 48; y0 = int(H * (gy + 0.5) / 8) - 48
            if x0 < 0 or y0 < 0 or x0 + 96 > W or y0 + 96 > H: continue
            s = 0; s2 = 0; mn = 255; mx = 0; lum = 0
            for yy in range(y0, y0 + 96, 2):
                o = yy * W
                for xx in range(x0, x0 + 96, 2):
                    v = g[o + xx] - gb[o + xx]; s += v; s2 += v * v; q = gb[o + xx]; lum += q
                    if q < mn: mn = q
                    if q > mx: mx = q
            m = 48 * 48; sd = (s2 / m - (s / m) ** 2) ** 0.5
            if best is None or (mx - mn, sd) < best[0]: best = ((mx - mn, sd), sd, lum / m, gx, gy)
    print(f"== {path.split('/')[-1]}  {W}x{H}  ratio {W/H:.3f}  dark<40 {dark/n*100:.0f}%")
    print("  centre column top→bottom:", " ".join(col))
    print("  mid row left→right:      ", " ".join(row))
    print("  colours:", "  ".join(f"{hx(k)} {v/n*100:.0f}%" for k, v in top))
    print(f"  grain sd {best[1]:.1f} of 255 on the flattest block (col {best[3]}, row {best[4]}, luma {best[2]:.0f})")
