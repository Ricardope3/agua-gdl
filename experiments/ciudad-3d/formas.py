"""Edificios de Overture (edif.parquet) a edificios.bin, en UTM 13N, para losas.c. Solo el contorno exterior: los patios quedan tapados.
Uso: python3 formas.py CARPETA SALIDA   (CARPETA: mapa-pintado/ciudad). Lee el WKB a mano: no necesita extensiones de duckdb."""
import struct, sys, zlib
from pathlib import Path
import duckdb, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'animacion/terreno-pintado'))
from capas import utm
D, S = Path(sys.argv[1]), Path(sys.argv[2])

def anillos(b):
    """(contorno exterior en grados, cuántos huecos) de cada polígono del WKB."""
    t = struct.unpack_from('<I', b, 1)[0]
    def poli(i):
        n = struct.unpack_from('<I', b, i + 5)[0]; i += 9; fuera = None
        for k in range(n):
            m = struct.unpack_from('<I', b, i)[0]
            if k == 0: fuera = np.frombuffer(b, '<f8', 2 * m, i + 4).reshape(-1, 2)
            i += 4 + 16 * m
        return fuera, n - 1, i
    if t == 3: return [poli(0)[:2]]
    if t != 6: return []
    n = struct.unpack_from('<I', b, 5)[0]; i = 9; sal = []
    for _ in range(n): a, h, i = poli(i); sal.append((a, h))
    return sal

def area(p): x, y = p[:, 0] - p[0, 0], p[:, 1] - p[0, 1]; return abs((x[:-1] * y[1:] - x[1:] * y[:-1]).sum()) / 2

c = duckdb.connect(); q = c.execute(f"select id,height,num_floors,class,g from '{D}/edif.parquet'"); n = huecos = 0
with open(S / 'edificios.tmp', 'wb', 1 << 22) as f:
    while (r := q.fetchmany(40000)):
        reg = [(i, h, p, cl, a, hu) for i, h, p, cl, g in r for a, hu in anillos(bytes(g)) if a is not None and len(a) > 3]
        todo = np.concatenate([a for *_, a, _ in reg]); u = utm(todo[:, 1], todo[:, 0]); k = 0
        for i, h, p, cl, a, hu in reg:
            v = u[k:k + len(a)]; k += len(a); m2 = area(v)
            # la misma regla de alturas que ciudad_formas.py: fuera las que son errores de captura
            alto = 0 if (h or 0) > 25 and p is None and m2 > 3000 or cl == 'house' and (p or 0) >= 5 and h is None and m2 < 200 else h if h is not None else (p or 0) * 3.2
            f.write(struct.pack('<fII', alto, zlib.crc32(i.encode()), len(v))); f.write(np.ascontiguousarray(v, '<f8').tobytes()); n += 1; huecos += hu > 0
(S / 'edificios.tmp').rename(S / 'edificios.bin'); print(n, 'contornos;', huecos, 'con patio')
