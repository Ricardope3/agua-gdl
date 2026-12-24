"""De las notas que deja un monumento en h.matas a las matas que siembra la página: python3 matas.py andador

Imprime la lista para `C.siembran` (web/guadalajara-3d-tlaquepaque.js, MATAS): x, y, z, alto y radio en
centímetros desde el centro del monumento, y el giro. Una mata redonda es una planta; una bola de ficus, dos
encimadas; una larga, una hilera a lo largo; una que cuelga angosta, una columna. No necesita Blender, pero sí
su Python o uno con numpy y mathutils.
"""
import sys, importlib
from math import ceil, degrees, sqrt
import kit


def plantas(matas):
    P = []
    for i, (x, y, z, rx, ry, rz, a, b) in enumerate(matas):
        g = i * 1.7 % 6.28; r = sqrt(rx * ry)
        if rz > 1.8 * max(rx, ry):   # columna
            r = max(rx, ry) * 1.05; n = ceil(2 * rz / (1.5 * r)); P += [(x, y, z - rz + (2 * rz - 1.9 * r) * j / max(1, n - 1), 2 * r, r, g + j) for j in range(n)]
        elif max(rx, ry) > 1.6 * min(rx, ry):   # hilera
            l, a, b = (rx, a, b) if rx > ry else (ry, -b, a); r = (min(rx, ry) + rz) * .5; n = max(1, round(2 * l / (1.5 * r))); P += [(x + a * t, y + b * t, z - rz, 1.95 * rz, r, g + j) for j in range(n) for t in [(2 * (j + .5) / n - 1) * max(0, l - .3 * r)]]
        elif r > .55: P += [(x, y, z - rz, 1.9 * rz, r, g), (x, y, z - .25 * rz, 1.28 * rz, r * .84, g + 2)]   # bola
        else: P.append((x, y, z - rz, 1.95 * rz, r, g))
    return P


if __name__ == '__main__':
    nombre = sys.argv[1]; sys.argv = ['x', nombre]; h = kit.Hito(); importlib.import_module(nombre).modela(h); P = plantas(h.matas)
    print(f'{len(h.matas)} notas, {len(P)} matas, radios de {min(p[4] for p in P):.2f} a {max(p[4] for p in P):.2f} m', file=sys.stderr)
    print(' '.join(','.join(str(round(v * 100)) for v in p[:5]) + f',{p[5] % 6.283:.1f}' for p in P))
