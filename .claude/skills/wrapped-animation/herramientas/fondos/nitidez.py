# nit2.py <recording> <rec-time> <ours png|video> <our-time|-> <out.png> <mode> <x0,x1,y0,y1> [...]: boxes of the recording (px of 402 x 874) against the same place in ours.
# mode f: backgrounds stretched over the whole frame (X = u*402, Y = v*874); mode c<cy>: placed like the objects (ours y = cy + (row/874 - .5) * 2349, x * 1080/402).
# Prints, per box: edge strength (mean abs step of the 5x5-box-filtered picture) recording, ours, ratio; mean colour difference of the filtered pictures, of 255.
import sys, subprocess, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/Users/ricardoespinoza/agua-gdl/.claude/skills/wrapped-animation/herramientas/fondos'); import png
rec, rt, ours, ot, out, mode = sys.argv[1:7]
def grab(v, t, vf, w, h):
    a = ['ffmpeg', '-v', 'error', '-nostdin'] + (['-ss', t] if t != '-' else []) + ['-i', v, '-vf', vf, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.uint8).reshape(h, w, 3).astype(np.float32)
R = grab(rec, rt, 'scale=402:874', 402, 874)
if mode == 'f': O = grab(ours, ot, 'scale=402:874', 402, 874); oy = lambda y: y
else:
    cy = float(mode[1:]); O = grab(ours, ot, 'scale=402:714', 402, 714); oy = lambda y: np.round((cy + (y / 874 - .5) * 2349) * 402 / 1080).astype(int)
tiles = []
for box in sys.argv[7:]:
    x0, x1, y0, y1 = map(int, box.split(',')); rows = np.arange(y0, y1); a = R[rows, x0:x1]; b = O[np.clip(oy(rows), 0, len(O) - 1), x0:x1]
    fa = ndi.uniform_filter(a, (5, 5, 1)); fb = ndi.uniform_filter(b, (5, 5, 1)); g = lambda f: (np.abs(np.diff(f, axis=0)).mean() + np.abs(np.diff(f, axis=1)).mean()) / 2
    print('%s: edge recording %.2f ours %.2f (ratio %.2f); colour difference %.1f' % (box, g(fa), g(fb), g(fb) / g(fa), np.abs(fa - fb).mean()))
    t = np.concatenate([a, np.full((4, a.shape[1], 3), 255), b]); tiles.append(np.pad(t, ((0, 0), (0, 402 - t.shape[1]), (0, 0)), constant_values=90)); tiles.append(np.full((8, 402, 3), 128.))
png.save(out, np.kron(np.concatenate(tiles), np.ones((2, 2, 1))))
