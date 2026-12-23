"""Pasa a web/hitos/ lo que hornear.py dejó en TRABAJO: mallas, texturas WebP en dos tamaños, la versión de lejos de todos y hitos.json.
  blender -b --factory-startup -P publica.py [-- NOMBRE...]      (sin nombres, todos; Blender solo se usa para guardar WebP)"""
import bpy, gzip, hashlib, json, os, shutil, struct, sys
from pathlib import Path
import numpy as np
K = Path(__file__).resolve().parent; sys.path.insert(0, str(K)); from sitios import HITOS, PARCHES, hundido
W = K.parents[2] / 'web/hitos'; T = Path('~/Movies/agua-gdl/ciudad-3d/hitos').expanduser(); W.mkdir(exist_ok=True); cuales = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def ppm(p): b = p.read_bytes(); w, h = map(int, b.split(b'\n', 2)[1].split()); return np.frombuffer(b[-w * h * 3:], np.uint8).reshape(h, w, 3)
def mitad(q): q = q[:q.shape[0] // 2 * 2, :q.shape[1] // 2 * 2].astype(np.float32); return ((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4 + .5).astype(np.uint8)
def webp(q, sal, cal):
    h, w = q.shape[:2]; im = bpy.data.images.new('w', w, h, alpha=False); im.colorspace_settings.name = 'sRGB'; v = np.ones((h, w, 4), np.float32); v[..., :3] = q[::-1] / 255.; im.pixels.foreach_set(v.ravel()); im.update(); im.file_format = 'WEBP'; im.save(filepath=str(sal), quality=cal); bpy.data.images.remove(im); return sal.stat().st_size // 1024
def limpia(P, I, D, N):
    """Donde el volumen sencillo no toca una cara que se vea, el color salió de una escondida, casi negra: se toma el de las caras claras más cercanas que miran hacia el mismo lado."""
    a = P[I].astype(float); c = a.mean(1); n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; l = (D * np.array([.3, .59, .11])).sum(1); D2, N2 = D.copy(), N.copy(); k = 0
    for i in range(len(I)):
        s = np.flatnonzero((n * n[i]).sum(1) > .75); s = s[np.argsort(((c[s] - c[i]) ** 2).sum(1))[:24]]; r = np.percentile(l[s], 75); b = s[l[s] > .8 * r][:8]
        if l[i] < .55 * r and len(b): D2[i] = D[b].mean(0).round(); N2[i] = N[b].mean(0).round(); k += 1
    return D2, N2, k
for n in cuales or [k for k in HITOS if (T / f'{k}.gz').exists()]:
    if (T / f'{n}.gz').exists():
        shutil.copy(T / f'{n}.gz', W / f'{n}.gz'); kb = [(W / f'{n}.gz').stat().st_size // 1024]
        for s, x in (('', 'd'), ('-n', 'n')):
            q = ppm(T / f'{n}{s}.ppm'); kb += [webp(q, W / f'{n}-{x}2.webp', 84), webp(mitad(q), W / f'{n}-{x}1.webp', 82)]
        print(n, *kb, 'KB', flush=True)
    if (T / f'{n}-s.ppm').exists():
        kb = []
        for s, x in (('-s', 's'), ('-sn', 'z')): q = ppm(T / f'{n}{s}.ppm'); kb += [webp(q, W / f'{n}-{x}2.webp', 80), webp(mitad(q), W / f'{n}-{x}1.webp', 78)]
        print(n, 'suelo', *kb, 'KB', flush=True)
# de lejos: vértices compartidos, índices y un color de día y otro de noche por cara
L = []; hs = {}
for n, (x, y) in HITOS.items():
    if not (W / f'{n}.gz').exists(): continue
    d = np.load(T / f'{n}-l.npz'); P, I = d['P'], d['I']; assert len(P) < 65536; m = json.load(open(T / f'{n}.json')); hs[n] = dict(x=x, y=y, v=m['vertices'], i=m['indices'], alto=m['alto'], radio=m['radio'], tramas=m['tramas'], lv=len(P), lt=len(I), **({'e': m['escala']} if m.get('escala', 1) != 1 else {}), **({'s': round(hundido(x, y), 2)} if abs(hundido(x, y)) > .01 else {}))
    Dl, Nl, k = limpia(P, I, d['D'], d['N']); print(n, 'de lejos:', k, 'caras corregidas de', len(I), flush=True)
    dif = lambda v, t: np.diff(v.astype(int), prepend=0).astype(t).tobytes(); L.append(b''.join(dif(P[:, i], '<i2') for i in range(3)) + dif(I.ravel(), '<u2') + b''.join(dif(c[:, i], 'u1') for c in (Dl, Nl) for i in range(3)))
(W / 'lejos.gz').write_bytes(gzip.compress(b''.join(L), 9, mtime=0)); ps = {n: dict(zip(('x', 'y', 'l', 'w', 'g'), v)) for n, v in PARCHES.items() if (W / f'{n}-s2.webp').exists()}
v = hashlib.sha1(b''.join(f.read_bytes() for f in sorted(W.iterdir()) if f.name != 'hitos.json')).hexdigest()[:8]; json.dump(dict(version=v, hitos=hs, parches=ps), open(W / 'hitos.json', 'w'), separators=(',', ':')); print('lejos', (W / 'lejos.gz').stat().st_size // 1024, 'KB,', sum(h['lt'] for h in hs.values()), 'triángulos; en total', round(sum(f.stat().st_size for f in W.iterdir()) / 1e6, 2), 'MB', flush=True); os._exit(0)
