# trazar_caja_alturas.py <playlists recording.mp4> <outdir> <ramp.json> [layers]: trace the crate slide's background as heights, not colours (plantilla.html, CRH_*; ninth loop, 2 Dec 2026).
# Why: the colour trace (trazar_caja.py: a cell every 6 px of 402, colours interpolated) drew band edges softer than the recording's. This background is one height per pixel sent
# through a colour ramp (the intro's ramp, refined on the crate's own colours by rampa_refinar.py, kept as rampa_caja.json: 5.0 of 255 mean distance in colour, grain included). Heights interpolate
# smoothly and the ramp is applied per output pixel, so an edge between two bands stays as sharp as the ramp makes it.
# 35.1-41.7 s at 15 fps, 402 x 874, a cell every 3 px for rows 104-700, each the 5 x 5 mean colour turned into its nearest height on the ramp. Hidden cells (covers' box, pill, buttons,
# texts and anything bright near them below the covers) are filled per frame by diffusion. The frames x cells table is cut to its mean and strongest layers; frames where the swiped
# cover crosses the side strips are left out and their curve values interpolated. Prints what is left over, in heights and in colour, on the cells the recording shows.
import sys, json, subprocess, base64, numpy as np
from scipy import ndimage as ndi
np.seterr(all='ignore')
REC, OUT, RAMP = sys.argv[1:4]; R = int(sys.argv[4]) if len(sys.argv) > 4 else 16; T0, DUR, FPS = 35.1, 6.6, 15
L = np.array(json.load(open(RAMP)), float); NL = len(L); FS = np.linspace(0, 1, NL)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', str(T0), '-t', str(DUR), '-i', REC, '-vf', 'fps=%d,scale=402:874' % FPS, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
r = np.frombuffer(raw, np.uint8).reshape(-1, 874, 402, 3).astype(np.float32); n = len(r); print('frames read:', n)
b = ndi.uniform_filter(r, (1, 5, 5, 1))
ys = np.arange(104, 701, 3); xs = np.arange(1, 402, 3); GH, GW = len(ys), len(xs); Yc, Xc = np.meshgrid(ys, xs, indexing='ij'); g = b[:, ys][:, :, xs]
def inv(c):
    c = c.reshape(-1, 3); h = np.empty(len(c), np.float32)
    for i in range(0, len(c), 40000): h[i:i + 40000] = FS[((c[i:i + 40000, None] - L[None]) ** 2).sum(2).argmin(1)]
    return h
H = inv(g).reshape(n, GH, GW)
# The pile's box moves: the covers rise from below (CR_D: the front cover's distance from rest per 1/60 s from 0.1 s into the scene, px of 402; plantilla.html). Above the pile the
# recording shows the background, so those cells are read, not filled. Columns 66-350: the front cover spans 80-340 and the covers behind it reach 68-345.
CR_D = [491.5, 452, 410, 370.5, 336, 305.5, 279.5, 253.5, 234, 215, 197.5, 181, 167, 154, 141, 130, 119.5, 110, 101.5, 93, 85, 78, 71, 65, 59, 54, 49, 44, 39.5, 35.5, 32, 28, 25, 22, 19, 17, 14, 12, 10, 8.5, 7, 5.5, 4, 3, 2.5, 2, 1, 1, .5, 0]
rise = np.array([CR_D[0] + 40 * max(0, -fr) if fr < 0 else np.interp(fr, np.arange(len(CR_D)), CR_D) for fr in (np.arange(n) / FPS - .1) * 60])[:, None, None]
hid = ((Xc >= 66) & (Xc <= 350))[None] & (Yc[None] >= 190 + rise) & (Yc[None] <= 512 + rise)
hid = hid | (((Yc <= 128) & (Xc >= 88) & (Xc <= 320)) | ((Yc <= 128) & ((Xc <= 60) | (Xc >= 340))))[None]
lum = ndi.maximum_filter(b.mean(3) > 36, (1, 17, 17))     # ground is 28; anything brighter within 8 px, frame by frame, below the covers
hid = hid | (lum[:, ys][:, :, xs] & ((Yc >= 500) & (Xc >= 24) & (Xc <= 378))[None])
print('grid %d x %d; hidden cells %.1f %%' % (GW, GH, 100 * hid.mean()))
cen = r[:, 220:480, 90:320].reshape(n, -1); d = np.r_[0, np.abs(np.diff(cen, axis=0)).mean(1)]; tt = T0 + np.arange(n) / FPS
sw = (d > 3) & (tt > 39.5); ok = np.ones(n, bool)
for i in np.where(sw)[0]: ok[max(0, i - 3):i + 6] = 0
print('frames left out (cover leaving):', ' '.join('%.2f' % x for x in tt[~ok]))
F = H.copy()
for _ in range(1500):
    Q = np.pad(F, ((0, 0), (1, 1), (1, 1)), mode='edge'); F = np.where(hid, (Q[:, :-2, 1:-1] + Q[:, 2:, 1:-1] + Q[:, 1:-1, :-2] + Q[:, 1:-1, 2:]) / 4, H)
A = F.reshape(n, -1).astype(np.float64); mean = A[ok].mean(0); U, sv, Vt = np.linalg.svd(A[ok] - mean, full_matrices=False); seen = ~hid.any(0).reshape(-1); vis = ~hid.reshape(n, -1)
col = lambda h: L[np.clip(np.round(h * (NL - 1)), 0, NL - 1).astype(int)]
gs = g.reshape(n, -1, 3)[:, seen]
print('the ramp alone (heights as read), colour left over on seen cells: %.2f of 255' % np.abs(col(A[:, seen]) - gs).mean())
for k in (4, 8, 12, 16, 20, 24, 32):
    rec = mean + (U[:, :k] * sv[:k]) @ Vt[:k]; print('%d layers: heights off by %.4f; colour %.2f of 255' % (k, np.abs(rec - A[ok])[:, seen].mean(), np.abs(col(rec[:, seen]) - gs[ok]).mean()))
V = Vt[:R]; cur = (A - mean) @ V.T; idx = np.arange(n)
for k in range(R): cur[~ok, k] = np.interp(idx[~ok], idx[ok], cur[ok, k])
sc = np.abs(V).max(1); Vq = np.round(V / sc[:, None] * 127).astype(np.int8); mq = np.clip((mean * 255).round(), 0, 255).astype(np.uint8)
cs = np.abs(cur).max(0); cq = np.round(cur / cs * 1000)                      # curves as integers to 1000
rec = mq / 255 + ((cq * cs / 1000) * sc / 127) @ Vq.astype(np.float64)
e = np.abs(col(rec[:, seen]) - gs).reshape(n, -1).mean(1); print('after rounding, %d layers, all frames, colour on seen cells: %.2f' % (R, e.mean())); print('per frame, every 0.33 s:', ' '.join('%.1f:%.1f' % (tt[i], e[i]) for i in range(0, n, 5)))
np.save(OUT + '/crh_rec.npy', rec.reshape(n, GH, GW).astype(np.float32))
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
open(OUT + '/crh.js', 'w').write('const CRH_GW = %d, CRH_GH = %d, CRH_FPS = %d, CRH_N = %d, CRH_K = [%s];\n' % (GW, GH, FPS, n, ', '.join('%.4g' % (s / 127 * c / 1000) for s, c in zip(sc, cs)))
  + 'const CRH_M = b64("' + b64(mq) + '"), CRH_V = Int8Array.from(b64("' + b64(Vq.astype(np.uint8)) + '"), x => x << 24 >> 24);\n'
  + 'const CRH_C = [' + ', '.join('[' + ', '.join('%.0f' % x for x in cq[:, k]) + ']' for k in range(R)) + '];\n'
  + 'const CRH_RAMP = "' + ' '.join('%02x%02x%02x' % tuple(np.clip(L[i].round(), 0, 255).astype(int)) for i in range(NL)) + '".split(" ").map(c => hex("#" + c));\n')
print('bytes of crh.js:', len(open(OUT + '/crh.js').read()))
