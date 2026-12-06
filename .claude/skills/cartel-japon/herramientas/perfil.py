# perfil.py <image> <x0,y0> <x1,y1> <n> [r]: n colours along a line (coords as fractions of width/height), each a mean over a (2r+1)^2 box at 1/4 size
import subprocess, sys
p = sys.argv[1]; a = [float(v) for v in sys.argv[2].split(",")]; b = [float(v) for v in sys.argv[3].split(",")]; n = int(sys.argv[4]); r = int(sys.argv[5]) if len(sys.argv) > 5 else 1
o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
W, H = int(o[0]) // 2, int(o[1]) // 2
d = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", p, "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
out = []
for k in range(n):
    t = k / (n - 1); x = round((a[0] + (b[0] - a[0]) * t) * (W - 1)); y = round((a[1] + (b[1] - a[1]) * t) * (H - 1)); s = [0, 0, 0]; m = 0
    for yy in range(max(0, y - r), min(H, y + r + 1)):
        for xx in range(max(0, x - r), min(W, x + r + 1)):
            i = (yy * W + xx) * 3; s[0] += d[i]; s[1] += d[i + 1]; s[2] += d[i + 2]; m += 1
    out.append("#%02x%02x%02x" % tuple(v // m for v in s))
print(" ".join(out))
