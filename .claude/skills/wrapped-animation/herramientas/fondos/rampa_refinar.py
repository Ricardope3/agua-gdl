# rampa_refinar.py <recording> <plantilla.html> <out.json> [times] [boxes]: does one colour ramp explain a slide's background, and which? Needs nothing beside it.
# Reads the intro's WAVE_RAMP from plantilla.html, takes the slide's background pixels from the recording (402 x 874, 7 frames averaged at each time to drop the grain, only inside
# the boxes, which must show background and nothing else), prints how far they sit from the intro's ramp, then refines it in eight passes: each colour takes its nearest height, each
# height's colour becomes the mean of its colours, smoothed so it stays a curve. Writes 101 colours for heights 0-1 (the input of trazar_caja_alturas.py).
# times: comma-separated seconds; boxes: x0,x1,y0,y1 joined by ';'. Defaults are the crate's (recording 10-53-01): they reproduce rampa_caja.json.
import sys, re, json, subprocess, numpy as np
rec, tpl, out = sys.argv[1:4]
times = [float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '36.6,37.3,38.0,38.7,39.4,40.1,41.2').split(',')]
boxes = [[int(v) for v in b.split(',')] for b in (sys.argv[5] if len(sys.argv) > 5 else '4,46,150,640;362,398,150,640;4,398,112,205').split(';')]
txt = next(l for l in open(tpl) if l.startswith('const WAVE_RAMP')); W = [(float(a), [int(h[i:i + 2], 16) for i in (0, 2, 4)]) for a, h in re.findall(r'\[([\d.]+),"#([0-9a-f]{6})"\]', txt)]
K = np.array([w[0] for w in W]); C = np.array([w[1] for w in W], float); print('WAVE_RAMP points read:', len(W))
def frames(t, n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', str(t), '-i', rec, '-vf', 'scale=402:874', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 874, 402, 3).astype(np.float32).mean(0)
seen = np.zeros((874, 402), bool)
for x0, x1, y0, y1 in boxes: seen[y0:y1, x0:x1] = 1
pix = np.concatenate([frames(t, 7)[seen] for t in times])[::3]; print('pixels used:', len(pix))
N = 101; FS = np.linspace(0, 1, N); L = np.stack([np.interp(FS, K, C[:, i]) for i in range(3)], 1)
def assign(L):
    j = np.empty(len(pix), int); e = np.empty(len(pix))
    for i in range(0, len(pix), 20000):
        dd = ((pix[i:i + 20000, None] - L[None]) ** 2).sum(2); j[i:i + 20000] = dd.argmin(1); e[i:i + 20000] = np.sqrt(dd.min(1))
    return j, e
for it in range(8):
    j, e = assign(L); print('pass %d%s: mean distance %.2f of 255, 90th percentile %.1f, 99th %.1f' % (it, ' (the intro ramp as it is)' if it == 0 else '', e.mean(), np.percentile(e, 90), np.percentile(e, 99)))
    M = L.copy()
    for k in range(N):
        m = j == k
        if m.sum() >= 40: M[k] = pix[m].mean(0)
    Ms = M.copy(); Ms[1:-1] = (M[:-2] + 2 * M[1:-1] + M[2:]) / 4; L = .5 * L + .5 * Ms   # keep it a smooth curve
cnt = np.bincount(j, minlength=N); print('colours per tenth of the ramp (a tenth with few colours is the intro ramp, not this slide):', [int(cnt[a:a + 10].sum()) for a in range(0, 100, 10)])
json.dump(L.round(1).tolist(), open(out, 'w'))
print(' '.join('%.2f:%02x%02x%02x' % (FS[i], *np.clip(L[i], 0, 255).astype(int)) for i in range(0, N, 5)))
