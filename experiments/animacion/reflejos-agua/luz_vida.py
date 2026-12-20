"""How long the light lasts: share of lit pixels (G>225 and B>238) still lit after a lag,
and the same for the unlit drawing's brightness (correlation), in one window.
Usage: luz_vida.py <video.mp4> [frames=120] [x0 x1 y0 y1 as fractions]"""
import sys, subprocess, numpy as np
v = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 120
box = [float(a) for a in sys.argv[3:7]] if len(sys.argv) > 6 else [.30, .60, .48, .58]
W, H = 540, 764
raw = subprocess.run(['/opt/homebrew/bin/ffmpeg', '-v', 'error', '-i', v, '-frames:v', str(n), '-vf',
                      'scale=%d:%d:flags=area' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     stdin=subprocess.DEVNULL, capture_output=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)[:, int(box[2]*H):int(box[3]*H), int(box[0]*W):int(box[1]*W)].astype(np.float32)
lit = (f[..., 1] > 225) & (f[..., 2] > 238)
lum = (2*f[..., 0] + 5*f[..., 1] + f[..., 2]) / 8
print(v.split('/')[-1], 'lit share %.3f' % lit.mean())
print('lag  still-lit  drawing-corr(unlit in both)')
for lag in (1, 2, 5, 10, 20, 40):
    a, b = lit[:-lag], lit[lag:]
    keep = (a & b).sum() / max(a.sum(), 1)
    cs = []
    for i in range(0, len(f) - lag, 3):
        m = ~lit[i] & ~lit[i+lag]
        if m.sum() > 100:
            x, y = lum[i][m], lum[i+lag][m]
            cs.append(np.corrcoef(x, y)[0, 1])
    print('%3d   %.2f      %.2f' % (lag, keep, float(np.mean(cs))))
