# tunel_rayas.py <video> <start> <nframes> <fps> <cy-share> <out-prefix>: streaks = what rises above each pixel's 15th percentile over time, read in polar space.
import sys, subprocess, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/Users/ricardoespinoza/agua-gdl/.claude/skills/wrapped-animation/herramientas/fondos'); import png
v, ss, n, fps, cyf, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
Wd, Ht = 402, 874
raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', ss, '-i', v, '-vf', f'fps={fps},scale={Wd}:{Ht}', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, Ht, Wd, 3).astype(np.float32); n = F.shape[0]
base = np.percentile(F, 15, axis=0); png.save(out + '-base.png', base); np.save(out + '-base.npy', base)
D = ndi.uniform_filter((F - base).max(axis=3), size=(1, 3, 3))
cx, cy = Wd / 2, cyf * Ht; NA, NR = 720, 500
a = np.arange(NA) * 2 * np.pi / NA; r = np.arange(NR)
X = cx + np.outer(r, np.cos(a)); Y = cy + np.outer(r, np.sin(a)); ok = (X >= 0) & (X < Wd - 1) & (Y >= 0) & (Y < Ht - 1)
xi = np.clip(X.astype(int), 0, Wd - 1); yi = np.clip(Y.astype(int), 0, Ht - 1)
rows = []
for k in range(n):
    P = D[k][yi, xi] * ok; M = P > 40
    M = np.concatenate([M, M[:, :40]], axis=1)   # wrap
    lab, m = ndi.label(M)
    for s_i, sl in enumerate(ndi.find_objects(lab)):
        r0, r1, a0, a1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if a0 >= NA or r1 - r0 < 25: continue
        reg = lab[sl] == s_i + 1; wa = reg.sum(axis=1)            # angular bins lit, per radius
        rr = np.arange(r0, r1); wpx = wa * 2 * np.pi / NA * rr      # width in recording px
        ac = (a0 + (reg * np.arange(a1 - a0)).sum() / reg.sum()) % NA / 2
        col = F[k][yi[r0:r1, a0 % NA:(a1 - 1) % NA + 1], xi[r0:r1, a0 % NA:(a1 - 1) % NA + 1]] if a1 <= NA else None
        pk = P[r0:r1, [x % NA for x in range(a0, a1)]].max(axis=1); rpk = r0 + int(pk.argmax())
        rows.append((k, round(ac, 1), r0, r1, r1 - r0, round(float(np.median(wpx)), 1), round(float(wpx.max()), 1), rpk, round(float(pk.max()))))
np.save(out + '-rows.npy', np.array(rows))
print('frame angle r0 r1 len medw maxw rpeak peak')
per = np.bincount([x[0] for x in rows], minlength=n); print('streaks per frame: min', per.min(), 'median', np.median(per), 'max', per.max())
for x in rows:
    if x[0] % 10 == 0: print(*x)
