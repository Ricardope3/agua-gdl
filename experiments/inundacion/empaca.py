"""Junta las corridas en un archivo para la página: python3 empaca.py CARPETA
datos/agua.gz: capas de 1600×880 en centímetros (8 bits). Primero 0,10…100 mm (lo más hondo de cada tormenta) y luego la de 60 mm, minuto a minuto (0 a 60 y cada 5 hasta 120).
Bajo las casas se copia el agua de la celda vecina, para que la orilla quede escondida en la pared."""
import gzip, json, sys
from pathlib import Path
import numpy as np
W, H = 1600, 880; D = Path(sys.argv[1]); S = Path(__file__).parent / 'datos'; S.mkdir(exist_ok=True)
muro = np.fromfile(D / 'base-muro.u8', np.uint8).reshape(H, W) > 0
def estira(a):
    a = a.copy(); sin = muro.copy()
    for _ in range(2):
        b, hay = np.zeros_like(a), np.zeros_like(sin)
        for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v, m = np.roll(a, (dj, di), (0, 1)), np.roll(~sin, (dj, di), (0, 1)); b = np.maximum(b, np.where(m, v, 0)); hay |= m
        n = sin & hay; a[n] = b[n]; sin &= ~hay
    return a
cm = lambda f: np.minimum(255, np.fromfile(D / f, np.float32).reshape(H, W) * 100 + .5).astype(np.uint8)
capas = [np.zeros((H, W), np.uint8)] + [cm(f'p{m}-max.f32') for m in range(10, 101, 10)]
t = np.memmap(D / 't60-hondo.u8', np.uint8, 'r').reshape(-1, H, W); mins = [*range(61), *range(65, 120, 5), len(t) - 1]
q = np.stack([estira(np.where(muro, 0, c)) for c in capas + [t[m] for m in mins]])
moja = (q.max(0) >= 3)
(S / 'agua.gz').write_bytes(gzip.compress(q.tobytes(), 6, mtime=0)); json.dump(dict(w=W, h=H, x=660100, y=2287900, c=5, lluvias=list(range(0, 101, 10)), minutos=mins, cuenca_km2=9.03), open(S / 'agua.json', 'w'))
print(q.shape, 'minutos', len(t), 'celdas con agua', int(moja.sum()), (S / 'agua.gz').stat().st_size // 1024, 'KB')
j, i = int((2287900 - 2284876) / 5), int((666692.6 - 660100) / 5)
for k, m in enumerate(range(0, 101, 10)): print(m, 'mm', 'cruce', q[k, j-8:j+9, i-8:i+9].max(), 'cm')
