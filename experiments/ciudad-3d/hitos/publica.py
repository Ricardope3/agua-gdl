"""Pasa a web/hitos/ lo que hornear.py dejó en TRABAJO: mallas, texturas WebP en dos tamaños, la versión de lejos de todos y hitos.json.
  blender -b --factory-startup -P publica.py [-- NOMBRE...]      (sin nombres, todos; Blender solo se usa para guardar WebP)"""
import bpy, gzip, hashlib, json, os, shutil, struct, sys
from pathlib import Path
import numpy as np
K = Path(__file__).resolve().parent; sys.path.insert(0, str(K)); from sitios import HITOS, PARCHES, hundido; from aligera import aligera
W = K.parents[2] / 'web/hitos'; T = Path('~/Movies/agua-gdl/ciudad-3d/hitos').expanduser(); W.mkdir(exist_ok=True); cuales = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def ppm(p): b = p.read_bytes(); w, h = map(int, b.split(b'\n', 2)[1].split()); return np.frombuffer(b[-w * h * 3:], np.uint8).reshape(h, w, 3)
def mitad(q): q = q[:q.shape[0] // 2 * 2, :q.shape[1] // 2 * 2].astype(np.float32); return ((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4 + .5).astype(np.uint8)
def webp(q, sal, cal):
    h, w = q.shape[:2]; im = bpy.data.images.new('w', w, h, alpha=False); im.colorspace_settings.name = 'sRGB'; v = np.ones((h, w, 4), np.float32); v[..., :3] = q[::-1] / 255.; im.pixels.foreach_set(v.ravel()); im.update(); im.file_format = 'WEBP'; im.save(filepath=str(sal), quality=cal); bpy.data.images.remove(im); return sal.stat().st_size // 1024
CORTES = (.1, .2, .4, .8, 1.6)   # metros: el tamaño de pieza desde el que se corta la malla
def ordena(b, e=1.):
    """Las piezas sueltas (barrotes, ollas, molduras) van de mayor a menor, para que la página deje de dibujar de lejos las que ya no se ven. El tamaño de una pieza es la raíz de su largo por su ancho: un barrote cuenta como delgado. Regresa la malla, la de teléfono (sin lo menor de CORTES[1]) y cuántos índices quedan en cada corte."""
    nv, ni = struct.unpack_from('<II', b); o = 8; C = []
    for tipo in ('<i2',) * 3 + ('<u2',) * 2 + ('<i2',) * 2 + ('i1',): a = np.frombuffer(b, tipo, nv, o); o += a.nbytes; C.append(np.cumsum(a.astype(np.int64)).astype(tipo))
    I = np.cumsum(np.frombuffer(b, '<i4', ni, o).astype(np.int64)).reshape(-1, 3); P = np.stack(C[:3], 1).astype(np.int64); _, u = np.unique(P, axis=0, return_inverse=True); g = np.arange(u.max() + 1); F = u.ravel()[I]
    while True:   # cada grupo toma el menor número de sus vecinos hasta que nada cambia
        m = g[F].min(1); h = g.copy(); [np.minimum.at(h, F[:, k], m) for k in range(3)]; h = h[h]
        if (h == g).all(): break
        g = h
    q = g[F[:, 0]]; _, q = np.unique(q, return_inverse=True); n = q.max() + 1; lo, hi = np.full((n, 3), 1 << 30), np.full((n, 3), -(1 << 30)); V = P[I]; np.minimum.at(lo, q, V.min(1)); np.maximum.at(hi, q, V.max(1)); d = np.sort(hi - lo, 1) / 100. * e; s = np.sqrt(d[:, 2] * np.maximum(d[:, 1], .01)); clase = np.searchsorted(CORTES, s, 'right')[q]
    def arma(J):
        us, pr, inv = np.unique(J.ravel(), return_index=True, return_inverse=True); r = np.argsort(pr); pos = np.empty(len(us), np.int64); pos[r] = np.arange(len(us)); w = us[r]; dif = lambda v, t: np.diff(v.astype(np.int64), prepend=0).astype(t).tobytes(); X = pos[inv]
        return gzip.compress(struct.pack('<II', len(w), len(X)) + b''.join(dif(c[w], c.dtype) for c in C) + dif(X, '<i4'), 9, mtime=0), len(w), len(X)
    J = I[np.argsort(-clase, kind='stable')]; k = [int((clase >= c).sum()) * 3 for c in range(len(CORTES) + 1)]; return arma(J), arma(J[:k[2] // 3]), k
LIGEROS = {'tonala', 'santuario', 'tonala_mercado', 'tonala_palacio', 'juarez', 'parga', 'parroquia', 'andador', 'centro_quiosco', 'parian'}   # los que van ordenados y con malla de teléfono
TELEFONO = {'centro_quiosco': 15000, 'zapopan_arcos': 45000, 'akron': 45000, 'cabanas': 60000}   # los de mucha talla menuda: en el teléfono, cuando más, estos triángulos (aligera.py), con sus propios cortes («cortesm»); sólo los que a 1:1 se ven igual de día y de noche
def cortada(n):
    """La malla ordenada, la de teléfono y los cortes de cada una. La aligerada solo tiene un corte, de lejos (lo menor de CORTES[2]): lo demás ya es poco y se dibuja completo."""
    e = json.load(open(T / f'{n}.json')).get('escala', 1); (a, *_), (c, *_), k = ordena(gzip.decompress((T / f'{n}.gz').read_bytes()), e)
    if n not in TELEFONO: return a, c, k, None
    l, de = aligera(gzip.decompress(c), TELEFONO[n], e); return a, gzip.compress(l, 9, mtime=0), k, [struct.unpack_from('<II', l)[1]] * 5 + [int((de < k[3] // 3).sum()) * 3]
def limpia(P, I, D, N):
    """Donde el volumen sencillo no toca una cara que se vea, el color salió de una escondida, casi negra: se toma el de las caras claras más cercanas que miran hacia el mismo lado."""
    a = P[I].astype(float); c = a.mean(1); n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; l = (D * np.array([.3, .59, .11])).sum(1); D2, N2 = D.copy(), N.copy(); k = 0
    for i in range(len(I)):
        s = np.flatnonzero((n * n[i]).sum(1) > .75); s = s[np.argsort(((c[s] - c[i]) ** 2).sum(1))[:24]]; r = np.percentile(l[s], 75); b = s[l[s] > .8 * r][:8]
        if l[i] < .55 * r and len(b): D2[i] = D[b].mean(0).round(); N2[i] = N[b].mean(0).round(); k += 1
    return D2, N2, k
hechos = {}; antes = json.load(open(W / 'hitos.json'))['hitos'] if (W / 'hitos.json').exists() else {}   # los cortes de los que no se publican ahora se quedan como están
for n in cuales or [k for k in HITOS if (T / f'{k}.gz').exists()]:
    if (T / f'{n}.gz').exists():
        shutil.copy(T / f'{n}.gz', W / f'{n}.gz')
        if n in LIGEROS or n in TELEFONO:
            a, c, k, m = cortada(n); hechos[n] = (k if n in LIGEROS else None, m); (W / f'{n}-m.gz').write_bytes(c); print(n, 'triángulos por corte', [q // 3 for q in k], 'teléfono', [q // 3 for q in m or k[2:]], len(c) // 1024, 'KB')
            if n in LIGEROS: (W / f'{n}.gz').write_bytes(a)
        kb = [(W / f'{n}.gz').stat().st_size // 1024]
        for s, x in (('', 'd'), ('-n', 'n')):
            q = ppm(T / f'{n}{s}.ppm'); kb += [webp(q, W / f'{n}-{x}2.webp', 78 if n in LIGEROS else 84), webp(mitad(q), W / f'{n}-{x}1.webp', 74 if n in LIGEROS else 82)]
        print(n, *kb, 'KB', flush=True)
    if (T / f'{n}-s.ppm').exists():
        kb = []
        for s, x in (('-s', 's'), ('-sn', 'z')): q = ppm(T / f'{n}{s}.ppm'); kb += [webp(q, W / f'{n}-{x}2.webp', 80), webp(mitad(q), W / f'{n}-{x}1.webp', 78)]
        print(n, 'suelo', *kb, 'KB', flush=True)
# de lejos: vértices compartidos, índices y un color de día y otro de noche por cara
L = []; hs = {}
for n, (x, y) in HITOS.items():
    if not (W / f'{n}.gz').exists(): continue
    d = np.load(T / f'{n}-l.npz'); P, I = d['P'], d['I']; assert len(P) < 65536; m = json.load(open(T / f'{n}.json')); k, km = hechos.get(n) or [antes.get(n, {}).get(q) for q in ('cortes', 'cortesm')]; hs[n] = dict(x=x, y=y, v=m['vertices'], i=m['indices'], alto=m['alto'], radio=m['radio'], tramas=m['tramas'], **({'cortes': k} if k else {}), **({'cortesm': km} if km else {}), lv=len(P), lt=len(I), **({'e': m['escala']} if m.get('escala', 1) != 1 else {}), **({'s': round(hundido(x, y), 2)} if abs(hundido(x, y)) > .01 else {}))
    Dl, Nl, k = limpia(P, I, d['D'], d['N']); print(n, 'de lejos:', k, 'caras corregidas de', len(I), flush=True)
    dif = lambda v, t: np.diff(v.astype(int), prepend=0).astype(t).tobytes(); L.append(b''.join(dif(P[:, i], '<i2') for i in range(3)) + dif(I.ravel(), '<u2') + b''.join(dif(c[:, i], 'u1') for c in (Dl, Nl) for i in range(3)))
(W / 'lejos.gz').write_bytes(gzip.compress(b''.join(L), 9, mtime=0)); ps = {n: dict(zip(('x', 'y', 'l', 'w', 'g'), v)) for n, v in PARCHES.items() if (W / f'{n}-s2.webp').exists()}
v = hashlib.sha1(b''.join(f.read_bytes() for f in sorted(W.iterdir()) if f.name != 'hitos.json')).hexdigest()[:8]; json.dump(dict(version=v, hitos=hs, parches=ps), open(W / 'hitos.json', 'w'), separators=(',', ':')); import fino; fino.pon(); print('lejos', (W / 'lejos.gz').stat().st_size // 1024, 'KB,', sum(h['lt'] for h in hs.values()), 'triángulos; en total', round(sum(f.stat().st_size for f in W.iterdir()) / 1e6, 2), 'MB', flush=True); from aprieta import aprieta; aprieta(W); sys.stdout.flush(); os._exit(0)
