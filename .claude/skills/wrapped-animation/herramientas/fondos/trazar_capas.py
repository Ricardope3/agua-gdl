# trazar_capas.py <video.mp4> <outdir> <PREFIX> <t0> <dur> <fps> <layers> <rows-share> <hide> [chrome]
# Generic form of trazar_caja.py: keep a stretch of a recording's background as a mean picture plus its strongest layers (singular vectors), one value per
# frame each. For a background that moves too fast or too irregularly to fit (see SKILL.md, «Matching a background», step 12).
#   rows-share: trace the top share of the height only (0.62 = rows 0-62 %); below it the template fades to ground.
#   hide: rectangles the slide's own content covers, as shares "x0,y0,x1,y1;x0,y0,x1,y1" (cover, texts, footer). Filled per frame by diffusion.
#   chrome: "phone" masks a phone recording's status bar and top buttons (rows 0-9 %) as well. The share video has none.
# Grid: the frame scaled to 270 wide, a cell every 4 px (16 px of 1080), each the mean of 4 x 4 px.
# layers = 0 writes one still picture instead (the mean of the stretch): <PREFIX>_M only. layers = -1: the still is each cell's dimmest tenth over the stretch.
# Prints what the layers leave over on the cells the recording shows and writes <outdir>/<prefix>.js.
import sys, subprocess, base64, numpy as np
np.seterr(all='ignore')
REC, OUT, PRE = sys.argv[1:4]; T0, DUR = float(sys.argv[4]), float(sys.argv[5]); FPS, R = int(sys.argv[6]), int(sys.argv[7]); SH = float(sys.argv[8])
rects = [tuple(float(v) for v in r.split(',')) for r in sys.argv[9].split(';') if r]; phone = len(sys.argv) > 10 and sys.argv[10] == 'phone'
pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', REC], capture_output=True, text=True).stdout.strip().split(',')
Wd = 272; Ht = int(round(Wd * int(pr[1]) / int(pr[0]) / 4)) * 4
raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', str(T0), '-t', str(DUR), '-i', REC, '-vf', 'fps=%d,scale=%d:%d:flags=area' % (FPS, Wd, Ht), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
r = np.frombuffer(raw, np.uint8).reshape(-1, Ht, Wd, 3).astype(np.float32); n = len(r); print('frames read:', n, 'at', Wd, 'x', Ht)
g = r.reshape(n, Ht // 4, 4, Wd // 4, 4, 3).mean((2, 4)); GH = int(round(Ht // 4 * SH)); GW = Wd // 4; g = g[:, :GH]
Yc, Xc = np.meshgrid((np.arange(GH) + .5) / (Ht // 4), (np.arange(GW) + .5) / GW, indexing='ij'); hid = np.zeros((GH, GW), bool)
for x0, y0, x1, y1 in rects: hid |= (Xc >= x0) & (Xc <= x1) & (Yc >= y0) & (Yc <= y1)
if phone: hid |= Yc < .09
print('grid %d x %d; hidden cells %.1f %%' % (GW, GH, 100 * hid.mean()))
F = g.copy(); h3 = hid[None, ..., None]
for _ in range(800):
    Q = np.pad(F, ((0, 0), (1, 1), (1, 1), (0, 0)), mode='edge'); F = np.where(h3, (Q[:, :-2, 1:-1] + Q[:, 2:, 1:-1] + Q[:, 1:-1, :-2] + Q[:, 1:-1, 2:]) / 4, g)
A = F.reshape(n, -1).astype(np.float64); mean = A.mean(0) if R >= 0 else np.percentile(A, 10, axis=0);   # layers < 0: the dimmest tenth per cell, so what only passes (a lit tile) leaves no mark
R = max(R, 0); seen = np.repeat(~hid.reshape(-1), 3); b64 = lambda a: base64.b64encode(a.tobytes()).decode()
mq = np.clip(mean.round(), 0, 255).astype(np.uint8); head = 'const %s_GW = %d, %s_GH = %d' % (PRE, GW, PRE, GH)
if R == 0:
    print('still picture; frames differ from it on seen cells by %.2f of 255 (mean abs)' % np.abs(A - mean)[:, seen].mean())
    js = head + ';\nconst %s_M = b64("%s");\n' % (PRE, b64(mq))
else:
    U, sv, Vt = np.linalg.svd(A - mean, full_matrices=False)
    print('left over on seen cells, by layers kept (mean abs of 255):', ' '.join('%d:%.1f' % (k, np.abs((U[:, :k] * sv[:k]) @ Vt[:k] - (A - mean))[:, seen].mean()) for k in (0, 2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 30) if k <= n))
    V = Vt[:R]; cur = (A - mean) @ V.T; sc = np.abs(V).max(1); Vq = np.round(V / sc[:, None] * 127).astype(np.int8)
    rec = mq + (cur * sc / 127) @ Vq.astype(np.float64); e = np.abs(rec - A)[:, seen].reshape(n, -1).mean(1)
    print('after rounding to bytes, %d layers, all frames, seen cells: %.1f' % (R, e.mean())); print('per frame, every fifth:', ' '.join('%.2f:%.1f' % (T0 + i / FPS, e[i]) for i in range(0, n, 5)))
    js = head + ', %s_FPS = %d, %s_N = %d, %s_K = [%s];\n' % (PRE, FPS, PRE, n, PRE, ', '.join('%.4g' % (s / 127) for s in sc)) \
       + 'const %s_M = b64("%s"), %s_V = Int8Array.from(b64("%s"), x => x << 24 >> 24);\n' % (PRE, b64(mq), PRE, b64(Vq.astype(np.uint8))) \
       + 'const %s_C = [%s];\n' % (PRE, ', '.join('[' + ', '.join('%.0f' % x for x in cur[:, k]) + ']' for k in range(R)))
open('%s/%s.js' % (OUT, PRE.lower()), 'w').write(js); print('bytes of %s.js:' % PRE.lower(), len(js))
