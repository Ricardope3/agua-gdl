# caja_textos.py <video> <start> <n>: per frame at 30 fps, count of text-coloured pixels in bands (rows at 874): lavender in head/sub/label/by/line bands, near-white in the hint band.
import sys, subprocess, numpy as np
v, ss, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); Wd, Ht = 402, 874
raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', ss, '-i', v, '-vf', f'fps=30,scale={Wd}:{Ht}', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, Ht, Wd, 3).astype(int)
bands = {'hint': (510, 528), 'lab': (519, 536), 'head': (550, 592), 'sub': (606, 626), 'by': (612, 630), 'line': (654, 674)}
print('t      ' + ' '.join('%5s' % k for k in bands) + '  headrow')
for k in range(F.shape[0]):
    f = F[k]; r, g, b = f[..., 0], f[..., 1], f[..., 2]
    lav = (b > r + 35) & (abs(r - g) < 22) & (r > 70); wh = (r > 190) & (g > 190) & (b > 190)
    o = []
    for name, (a, c) in bands.items(): o.append(int((wh if name == 'hint' else lav)[a:c, 30:372].sum()))
    ys = np.nonzero(lav[500:700, 30:372].sum(axis=1) > 25)[0]
    print('%.3f ' % (float(ss) + k / 30) + ' '.join('%5d' % x for x in o) + ('  %d-%d' % (500 + ys.min(), 500 + ys.max()) if len(ys) else '  -'))
