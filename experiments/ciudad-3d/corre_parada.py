"""Mueve en web/capas-3d/gente.gz una parada de camión que ya no cae en su banqueta, sin rehacer lo demás:  python3 corre_parada.py -7490.2,907.1 -7489.4,910.6
Sirve cuando se corre una calle (calles_corridas.txt). tren_y_gente.py rehace todas y las pega solas a la orilla de la calle."""
import gzip, hashlib, re, sys
from pathlib import Path
W = Path(__file__).resolve().parents[2] / 'web/capas-3d'; b = gzip.decompress((W / 'gente.gz').read_bytes()); a, c = ([round(float(v) * 10) for v in q.split(',')] for q in sys.argv[1:3]); o = 0
def r():
    global o
    n = s = 0
    while True:
        k = b[o]; o += 1; n |= (k & 127) << s; s += 7
        if k < 128: return n
z = lambda n: -(n + 1) // 2 if n & 1 else n // 2
n = r(); P = []; x = y = 0
for _ in range(n): x += z(r()); y += z(r()); P.append([x, y, r()])
i = [k for k, p in enumerate(P) if abs(p[0] - a[0]) < 5 and abs(p[1] - a[1]) < 5]; assert len(i) == 1, f'{len(i)} paradas en {sys.argv[1]}'; P[i[0]][:2] = c
s = bytearray()
def v(n):
    while n > 127: s.append(n & 127 | 128); n >>= 7
    s.append(n)
zz = lambda n: v(2 * n if n >= 0 else -2 * n - 1)
v(n); x = y = 0
for p, q, k in P: zz(p - x); zz(q - y); v(k); x, y = p, q
(W / 'gente.gz').write_bytes(gzip.compress(bytes(s) + b[o:], 9, mtime=0)); t = (W / 'tren.json').read_text()
t, k = re.subn(r'"version":"[0-9a-f]+"', '"version":"%s"' % hashlib.sha1(bytes(s) + b[o:] + t.encode()).hexdigest()[:10], t); assert k == 1; (W / 'tren.json').write_text(t); print('movida', sys.argv[1], '->', sys.argv[2])
