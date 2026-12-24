"""Cuántos metros cubre cada pixel del archivo chico de un monumento (-d1) o de su piso (-s1): con eso la página decide de qué tamaño guarda cada foto según la distancia.
  python3 fino.py      (sin Blender) vuelve a sacar el dato «fino» de hitos.json; publica.py lo llama al final"""
import gzip, json, struct
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[3] / 'web/hitos'
def ancho(p):
    b = p.read_bytes()[:32]; k = b[12:16]
    return struct.unpack('<H', b[26:28])[0] & 0x3fff if k == b'VP8 ' else (struct.unpack('<I', b[21:25])[0] & 0x3fff) + 1 if k == b'VP8L' else int.from_bytes(b[24:27], 'little') + 1
def fino(n, H):
    """El tamaño que no pasa el 90 % de la superficie; si ese último pedazo es liso y muy estirado, a lo más el doble de lo que no pasa el 75 %."""
    b = gzip.decompress((W / f'{n}.gz').read_bytes()); nv, ni = np.frombuffer(b, '<u4', 2); o = 8
    def toma(t, c): nonlocal o; r = np.cumsum(np.frombuffer(b, t, c, o), dtype=t); o += c * np.dtype(t).itemsize; return r
    P = np.stack([toma('<i2', nv) for _ in range(3)], 1) * .01 * H.get('e', 1); U = np.stack([toma('<u2', nv) for _ in range(2)], 1) / 65535.; o += int(nv) * 5; I = toma('<i4', ni).reshape(-1, 3)
    p, q = (P[I[:, i]] - P[I[:, 0]] for i in (1, 2)); d, e = (U[I[:, i]] - U[I[:, 0]] for i in (1, 2)); a = np.linalg.norm(np.cross(p, q), axis=1); u = np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]); s = u > 1e-12
    r = np.sqrt(a[s] / u[s]) / ancho(W / f'{n}-d1.webp'); k = np.argsort(r); c = np.cumsum(a[s][k]); m, x = (r[k][np.searchsorted(c, f * c[-1])] for f in (.75, .9)); return round(float(min(x, 2 * m)), 3)
def pon():
    f = W / 'hitos.json'; h = json.loads(f.read_text())
    for n, H in h['hitos'].items(): H['fino'] = fino(n, H)
    for n, S in h['parches'].items(): S['fino'] = round(S['l'] / ancho(W / f'{n}-s1.webp'), 3)
    f.write_text(json.dumps(h, separators=(',', ':'))); return h
if __name__ == '__main__': h = pon(); print(*(f"{n} {q['fino']}" for g in ('hitos', 'parches') for n, q in h[g].items()), sep='\n')
