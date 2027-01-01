# caja_entrada.py <video> <start> <n>: the year text on the front cover as one blob (closed mask), per frame at 60 fps: centre and size, px at 402 wide.
import sys, subprocess, numpy as np
from scipy import ndimage as ndi
v, ss, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); Wd, Ht = 402, 874
raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', ss, '-i', v, '-vf', f'scale={Wd}:{Ht}', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, Ht, Wd, 3).astype(int)
for k in range(F.shape[0]):
    f = F[k]; r, g, b = f[..., 0], f[..., 1], f[..., 2]
    B = (b > 200) & (g > 120) & (g < 200) & (r > 60) & (r < 160); B[:110] = False
    B = ndi.binary_closing(B, iterations=4); lab, m = ndi.label(B); best = None
    for i, sl in enumerate(ndi.find_objects(lab)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 60 <= w <= 125 and 22 <= h <= 60 and 1.5 < w / h < 3.2:
            a = (lab[sl] == i + 1).sum()
            if best is None or a > best[0]: best = (a, (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2, w, h)
    print('%.3f' % (float(ss) + k / 60), ('%6.1f %6.1f %3d %3d' % best[1:]) if best else '-')
