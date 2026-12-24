"""Lo primero que baja /guadalajara-3d, lo más ligero que se puede sin perder nada: las alturas empacadas, las de la ciudad aparte de las lomas de afuera, y la foto de la ciudad en chico, para abrir con ella.
Lo llama hornea.py. lee(web/ciudad) devuelve las alturas de la ciudad en metros, para las herramientas que las necesitan; el que lee en la página es «malla», en web/guadalajara-3d.js."""
import gzip, json, struct, subprocess as sp, zlib
from pathlib import Path
import numpy as np
CORTES = (2, 5, 11, 24)

def _lista(D):   # a qué lista va cada punto: según lo que faltó en los de arriba (dos renglones, y dos más a cada lado)
    p = np.zeros((D.shape[0] + 2, D.shape[1] + 4), np.int64); p[2:, 2:-2] = D; a = p[1:-1]
    return np.searchsorted(CORTES, 2 * a[:, 2:-2] + a[:, 1:-3] + a[:, 3:-1] + a[:, :-4] + a[:, 4:] + p[:-2, 2:-2], side='right')
def empaca(z):
    """z: alturas en decímetros. Casi todas son metros enteros: va lo que le falta a «oeste + norte − noroeste» para dar con cada punto, en cinco listas de a dos por byte (15 = no cupo: sigue en otra lista; 255 = tampoco: va en 16 bits), y al final los decímetros de los renglones que los tienen."""
    z = z.astype(np.int64); M = (z + 5) // 10; r = z - 10 * M; p = np.zeros((M.shape[0] + 1, M.shape[1] + 1), np.int64); p[1:, 1:] = M; p[0, 1:] = 0
    e = M - (p[1:, :-1] + p[:-1, 1:] - p[:-1, :-1]); v = np.where(e < 0, -2 * e - 1, 2 * e); d = np.minimum(v, 255); q = _lista(d); E = v[v > 254].astype('<u2'); c, B = [], []
    for k in range(5):
        s = d[q == k]; m = np.minimum(s, 15); m = np.append(m, 0) if len(m) % 2 else m; x = s[s > 14]; c += [len(s), len(x)]; B += [(m[::2] | m[1::2] << 4).astype(np.uint8).tobytes(), x.astype(np.uint8).tobytes()]
    f = np.where((r != 0).any(1))[0]; y0, ny = (int(f[0]), int(f[-1] - f[0] + 1)) if len(f) else (0, 0)
    return struct.pack('<13I', len(E), y0, ny, *c) + E.tobytes() + b''.join(B) + (r[y0:y0 + ny] + 5).astype(np.uint8).tobytes()
def desempaca(b, h, w):
    """Lo contrario: alturas en decímetros y dónde se quedó."""
    ne, y0, ny, *c = struct.unpack_from('<13I', b); E = np.frombuffer(b, '<u2', ne, 52); o = 52 + 2 * ne; B = np.frombuffer(b, np.uint8); L = []
    for k in range(5): n, x = c[2 * k:2 * k + 2]; a = B[o:o + (n + 1) // 2]; o += len(a); v = np.stack([a & 15, a >> 4], 1).ravel()[:n].astype(np.int64); v[v > 14] = B[o:o + x]; o += x; L.append(v)
    D, M, i, e = np.zeros((h, w), np.int64), np.zeros((h, w), np.int64), [0] * 5, 0
    for j in range(h):
        q = _lista(D[max(0, j - 2):j + 1])[-1]
        for k in range(5): s = q == k; n = int(s.sum()); D[j, s] = L[k][i[k]:i[k] + n]; i[k] += n
        v = D[j].copy(); s = v > 254; n = int(s.sum()); v[s] = E[e:e + n]; e += n; f = np.where(v & 1, -(v + 1) // 2, v // 2); M[j] = np.cumsum(f) + (M[j - 1] if j else 0)
    M *= 10; M[y0:y0 + ny] += B[o:o + ny * w].reshape(ny, w).astype(np.int64) - 5; return M, o + ny * w
def gz(b):   # del mismo archivo, la que salga más chica
    r = []
    for m, s in ((8, zlib.Z_FILTERED), (9, zlib.Z_HUFFMAN_ONLY), (9, zlib.Z_DEFAULT_STRATEGY), (9, zlib.Z_RLE)): c = zlib.compressobj(9, zlib.DEFLATED, 31, m, s); r.append(c.compress(b) + c.flush())
    return min(r, key=len)

def alturas(W, den, fue, construido):
    """den: la ciudad, cada 30 m; fue: lo de afuera, cada 120 m (decímetros); construido: 408 × 400 bytes. Deja alturas.gz y lomas.gz."""
    # las lomas que caen enteras bajo la ciudad no se dibujan: ahí el plano sigue solo, y no pesa
    f = np.array(fue, np.int64); a = (f + 5) // 10
    for j in range(202, 548): a[j, 102:448] = a[j, 101] + np.cumsum(np.diff(a[j - 1, 101:448]))
    f[202:548, 102:448] = 10 * a[202:548, 102:448]
    for n, z, mas in (('alturas', np.array(den, np.int64), construido.tobytes()), ('lomas', f, b'')):
        b = empaca(z); assert (desempaca(b, *z.shape)[0] == z).all(), n; (W / f'{n}.gz').write_bytes(gz(b + mas))
def fotos(W):
    """La foto de la ciudad a la mitad y su luz a la cuarta parte: con esas se abre. Las enteras se piden al subir."""
    # a la mitad justa: lo que le falta al alto para partirse entre dos (y entre dos otra vez, la chica) se llena repitiendo el último renglón
    for n, de, f in (('base-m', 'base', 3), ('base-lm', 'base-l', 1)):
        t = W / f'{n}.ppm'; sp.run(['ffmpeg', '-v', 'error', '-y', '-i', W / f'{de}.webp', '-vf', f'format=gbrp,pad=iw:ih+{f},fillborders=bottom={f}:mode=smear,scale=iw/2:ih/2:flags=area,format=rgb24', t], check=True, stdin=sp.DEVNULL); sp.run(['cwebp', '-quiet', '-q', '45', '-m', '6', '-sharp_yuv', t, '-o', W / f'{n}.webp'], check=True); t.unlink()
def lee(W):
    d = json.loads((Path(W) / 'indice.json').read_text())['denso']; return desempaca(gzip.decompress((Path(W) / 'alturas.gz').read_bytes()), d['h'], d['w'])[0] / 10.
