#!/usr/bin/env python3
"""Segundo paso del recorte de b29, después de instagram-recorte.html.

El recorte tapa la burbuja «Note» con blanco plano 251 dentro del círculo, pero la sombra de la burbuja
deja la foto en 241–248 justo fuera del rectángulo (64–144 × 4–80) y el salto se ve como un cuadro.
Aquí el rectángulo se rellena resolviendo Laplace con los píxeles originales de alrededor como borde
(el borde del círculo queda libre), así que no queda costura. No toca ningún píxel fuera del rectángulo.

Uso: instagram-parche.py <recorte.bmp de sips> <salida.png>
"""
import math
import struct
import sys
import zlib

src, out = sys.argv[1], sys.argv[2]
b = open(src, "rb").read()
off = struct.unpack_from("<I", b, 10)[0]
w, h = struct.unpack_from("<ii", b, 18)
bpp = struct.unpack_from("<H", b, 28)[0]
assert bpp in (24, 32), bpp
st = bpp // 8
fila = (w * st + 3) & ~3
abajo = h > 0
h = abs(h)
img = []
for y in range(h):
    yy = h - 1 - y if abajo else y
    img.append([[b[off + yy * fila + x * st + 2], b[off + yy * fila + x * st + 1], b[off + yy * fila + x * st]] for x in range(w)])
antes = [[p[:] for p in r] for r in img]

X0, X1, Y0, Y1 = 64, 144, 4, 80  # el rectángulo del recorte
CX, CY, R = 119.03, 150.48, 99.22  # el círculo ajustado por mínimos cuadrados
OSCURO = (12, 16, 19)


def prof(x, y):
    return R - math.hypot(x + 0.5 - CX, y + 0.5 - CY)


def cob(x, y):
    return max(0.0, min(1.0, prof(x, y) + 0.5))


def en_rect(x, y):
    return X0 <= x < X1 and Y0 <= y < Y1


M = [(x, y) for y in range(Y0, Y1) for x in range(X0, X1) if cob(x, y) > 0]
dentro = set(M)
val = {p: [251.0, 251.0, 251.0] for p in M}
vec = {}
for x, y in M:
    v = []
    for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if q in dentro:
            v.append((True, q))
        elif not en_rect(*q) and 0 <= q[0] < w and 0 <= q[1] < h and prof(*q) >= 3:  # el borde suavizado del original no cuenta
            v.append((False, q))
    vec[(x, y)] = v

for vuelta in range(5000):
    mayor = 0.0
    for p in M:
        v = vec[p]
        if not v:
            continue
        for c in range(3):
            s = sum(val[q][c] if libre else img[q[1]][q[0]][c] for libre, q in v) / len(v)
            nuevo = val[p][c] + 1.9 * (s - val[p][c])
            mayor = max(mayor, abs(nuevo - val[p][c]))
            val[p][c] = nuevo
    if mayor < 0.005:
        break
assert mayor < 0.005, f"no convergió: {mayor}"

for x, y in M:
    a = cob(x, y)
    img[y][x] = [max(0, min(255, round(val[(x, y)][c] * a + OSCURO[c] * (1 - a)))) for c in range(3)]


def salto(im, pares):
    return max(abs(im[y1][x1][c] - im[y2][x2][c]) for (x1, y1), (x2, y2) in pares for c in range(3))


abajo_ = [((x, Y1 - 1), (x, Y1)) for x in range(X0, X1) if min(prof(x, Y1), prof(x, Y1 - 1)) >= 3]
derecha = [((X1 - 1, y), (X1, y)) for y in range(Y0, Y1) if min(prof(X1, y), prof(X1 - 1, y)) >= 3]
izquierda = [((X0 - 1, y), (X0, y)) for y in range(Y0, Y1) if min(prof(X0 - 1, y), prof(X0, y)) >= 3]
fuera = [((x, y), (x + 1, y)) for y in range(84, 96) for x in range(150, 190)]
print(f"vueltas {vuelta + 1} · {len(M)} píxeles")
for nombre, pares in (("abajo", abajo_), ("derecha", derecha), ("izquierda", izquierda)):
    print(f"salto en el borde {nombre}: antes {salto(antes, pares)}, después {salto(img, pares)}")
print(f"salto entre vecinos en la foto sin tocar (x 150–190, y 84–96): {salto(img, fuera)}")
assert all(img[y][x] == antes[y][x] for y in range(h) for x in range(w) if not en_rect(x, y))

raw = b"".join(b"\x00" + bytes(v for p in r for v in p) for r in img)


def trozo(t, d):
    return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)


open(out, "wb").write(b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                      + trozo(b"IDAT", zlib.compress(raw, 9)) + trozo(b"IEND", b""))
