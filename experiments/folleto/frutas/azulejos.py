#!/usr/bin/env python3
"""Draws the flap's seven fruit tiles in a Talavera style, one SVG per fruit, and the row of
vitroleros (one per agua, in the same order) that stands under them.

Usage: python3 -I experiments/folleto/frutas/azulejos.py
Writes tamarindo.svg, limon.svg, jamaica.svg, pina.svg, pepino.svg, melon.svg, sandia.svg and
vitroleros.svg next to this file.
Cobalt frame and outlines, flat fills in the Talavera colours. Nothing here comes from a photo.
"""
import math
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, AZUL_OSC = '#1d3f9e', '#142d75'
AMARILLO, NARANJA = '#f2b630', '#e0782a'
VERDE, VERDE_OSC, VERDE_CLARO, VERDE_PALIDO = '#3a9a52', '#1f6b3a', '#b9d873', '#e4efbf'
ROJO, ROJO_OSC = '#d23a2c', '#8f2219'
OCRE, OCRE_CLARO = '#b8742f', '#dba25a'
NEGRO, CREMA = '#1d1b2b', '#f7f2dc'
PIEL, MELON, MELON_CLARO = '#e6cd88', '#f2994a', '#f8c27f'


def n(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.')


def trazo(w=2):
    return f'stroke="{AZUL_OSC}" stroke-width="{n(w)}" stroke-linejoin="round" stroke-linecap="round"'


def polar(cx, cy, r, grados):
    a = math.radians(grados)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def flor_borde(x, y, g, dist, rx, ry, abre, centro):
    s = ''
    for d in (-abre, 0, abre):
        px, py = polar(x, y, dist, g + d)
        s += f'<ellipse cx="{n(px)}" cy="{n(py)}" rx="{rx}" ry="{ry}" transform="rotate({n(g + d + 90)} {n(px)} {n(py)})" fill="{AZUL}"/>'
    return s + f'<circle cx="{x}" cy="{y}" r="{centro}" fill="{AMARILLO}" stroke="{AZUL}" stroke-width="1.2"/>'


def marco(cuerpo):
    esquinas = ''.join(flor_borde(x, y, g, 8.5, 3.1, 7, 32, 5) for x, y, g in ((8, 8, 45), (112, 8, 135), (8, 112, -45), (112, 112, 225)))
    medios = ''.join(flor_borde(x, y, g, 6, 2.2, 5, 42, 3.4) for x, y, g in ((60, 8, 90), (60, 112, -90), (8, 60, 0), (112, 60, 180)))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">'
            '<defs><clipPath id="dentro"><rect x="8" y="8" width="104" height="104"/></clipPath></defs>'
            f'<rect x="1.5" y="1.5" width="117" height="117" rx="4" fill="#fff" stroke="{AZUL}" stroke-width="3"/>'
            f'<g clip-path="url(#dentro)">{esquinas}{medios}</g>'
            f'<rect x="8" y="8" width="104" height="104" fill="none" stroke="{AZUL}" stroke-width="1.2"/>'
            f'{cuerpo}</svg>\n')


def hoja(base, punta, ancho, color=VERDE):
    (bx, by), (tx, ty) = base, punta
    dx, dy = tx - bx, ty - by
    largo = math.hypot(dx, dy)
    nx, ny = -dy / largo, dx / largo
    mx, my = bx + dx * .5, by + dy * .5
    return (f'<path d="M{n(bx)} {n(by)} Q{n(mx + nx * ancho)} {n(my + ny * ancho)} {n(tx)} {n(ty)} '
            f'Q{n(mx - nx * ancho)} {n(my - ny * ancho)} {n(bx)} {n(by)}Z" fill="{color}" {trazo(1.8)}/>'
            f'<path d="M{n(bx)} {n(by)} L{n(bx + dx * .82)} {n(by + dy * .82)}" fill="none" {trazo(1)}/>')


def jamaica():
    cx, cy = 60, 58
    s = hoja(polar(cx, cy, 8, 150), polar(cx, cy, 50, 150), 10) + hoja(polar(cx, cy, 8, 30), polar(cx, cy, 50, 30), 10)
    petalo = 'M0 -6 C-9 -9 -19 -24 -13 -34 C-8 -41 -2 -38 0 -34 C2 -38 8 -41 13 -34 C19 -24 9 -9 0 -6Z'
    interior = 'M0 -9 C-5 -12 -9 -20 -6 -26 C-3 -29 -1 -27 0 -25 C1 -27 3 -29 6 -26 C9 -20 5 -12 0 -9Z'
    for k in range(5):
        g = -90 + 72 * k + 90
        s += (f'<g transform="translate({cx} {cy}) rotate({g})"><path d="{petalo}" fill="{ROJO}" {trazo()}/>'
              f'<path d="{interior}" fill="{NARANJA}" stroke="none"/></g>')
    s += f'<circle cx="{cx}" cy="{cy}" r="8.5" fill="{ROJO_OSC}" {trazo()}/>'
    tip = polar(cx, cy, 22, -52)
    s += f'<path d="M{cx} {cy} L{n(tip[0])} {n(tip[1])}" stroke="{AZUL_OSC}" stroke-width="5" stroke-linecap="round"/>'
    s += f'<path d="M{cx} {cy} L{n(tip[0])} {n(tip[1])}" stroke="{AMARILLO}" stroke-width="2.6" stroke-linecap="round"/>'
    for k in range(5):
        px, py = polar(tip[0], tip[1], 4.2, -52 + 72 * k)
        s += f'<circle cx="{n(px)}" cy="{n(py)}" r="2" fill="{AMARILLO}" {trazo(1.1)}/>'
    return s


def bezier(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c for a, b, c in zip(p0, p1, p2))


def vaina(p0, p1, p2, tubo=5.4, bulto=8.6, bultos=4):
    d = f'M{n(p0[0])} {n(p0[1])} Q{n(p1[0])} {n(p1[1])} {n(p2[0])} {n(p2[1])}'
    ts = [(i + .5) / bultos for i in range(bultos)]
    centros = [bezier(p0, p1, p2, t) for t in ts]
    s = f'<path d="{d}" fill="none" stroke="{AZUL_OSC}" stroke-width="{n(2 * tubo + 4)}" stroke-linecap="round"/>'
    s += ''.join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(bulto + 2)}" fill="{AZUL_OSC}"/>' for x, y in centros)
    s += f'<path d="{d}" fill="none" stroke="{OCRE}" stroke-width="{n(2 * tubo)}" stroke-linecap="round"/>'
    s += ''.join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(bulto)}" fill="{OCRE}"/>' for x, y in centros)
    s += ''.join(f'<path d="M{n(x - 4)} {n(y - 3.4)} q3 -2.6 6.4 -.6" fill="none" stroke="{OCRE_CLARO}" stroke-width="1.8" stroke-linecap="round"/>'
                 for x, y in centros)
    for i in range(1, bultos):
        t = i / bultos
        (x, y), (x2, y2) = bezier(p0, p1, p2, t), bezier(p0, p1, p2, t + .01)
        largo = math.hypot(x2 - x, y2 - y)
        nx, ny = -(y2 - y) / largo, (x2 - x) / largo
        s += f'<path d="M{n(x + nx * tubo)} {n(y + ny * tubo)} L{n(x - nx * tubo)} {n(y - ny * tubo)}" stroke="{AZUL_OSC}" stroke-width="1.2" stroke-linecap="round"/>'
    largo = math.hypot(p0[0] - p1[0], p0[1] - p1[1])
    ux, uy = (p0[0] - p1[0]) / largo, (p0[1] - p1[1]) / largo
    s += f'<path d="M{n(p0[0] + ux * 5)} {n(p0[1] + uy * 5)} l{n(ux * 5)} {n(uy * 5)}" stroke="{AZUL_OSC}" stroke-width="4.4" stroke-linecap="round"/>'
    s += f'<path d="M{n(p0[0] + ux * 5)} {n(p0[1] + uy * 5)} l{n(ux * 5)} {n(uy * 5)}" stroke="#6b3a1a" stroke-width="2" stroke-linecap="round"/>'
    return s


def ramita(p0, p1, pares):
    (x0, y0), (x1, y1) = p0, p1
    s = f'<path d="M{n(x0)} {n(y0)} L{n(x1)} {n(y1)}" stroke="{AZUL_OSC}" stroke-width="3.2" stroke-linecap="round"/>'
    s += f'<path d="M{n(x0)} {n(y0)} L{n(x1)} {n(y1)}" stroke="{VERDE_OSC}" stroke-width="1.4" stroke-linecap="round"/>'
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for i in range(pares):
        t = (i + .6) / (pares + .4)
        bx, by = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for lado in (-1, 1):
            g = ang + lado * 62
            cx, cy = polar(bx, by, 4.2, g)
            s += f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="4.4" ry="2.3" transform="rotate({n(g)} {n(cx)} {n(cy)})" fill="{VERDE}" {trazo(1.2)}/>'
    return s


def tamarindo():
    return (ramita((28, 34), (64, 18), 5)
            + vaina((26, 68), (54, 34), (96, 46))
            + vaina((28, 96), (62, 70), (98, 82)))


def limon():
    s = hoja((74, 30), (102, 42), 7)
    s += f'<ellipse cx="44" cy="45" rx="24" ry="19" transform="rotate(-24 44 45)" fill="{VERDE}" {trazo()}/>'
    s += f'<circle cx="23.5" cy="55" r="2.6" fill="{VERDE_OSC}" {trazo(1.2)}/>'
    for x, y in ((36, 40), (46, 34), (52, 46), (40, 52), (56, 38), (30, 47)):
        s += f'<circle cx="{x}" cy="{y}" r="1" fill="{VERDE_OSC}"/>'
    cx, cy = 69, 71
    s += f'<circle cx="{cx}" cy="{cy}" r="26" fill="{VERDE}" {trazo()}/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="22.4" fill="{CREMA}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="20.4" fill="{VERDE_CLARO}"/>'
    for k in range(9):
        x, y = polar(cx, cy, 20.4, k * 40 - 90)
        s += f'<path d="M{cx} {cy} L{n(x)} {n(y)}" stroke="{CREMA}" stroke-width="2.2"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="3" fill="{CREMA}"/>'
    return s


def rodaja(cx, cy, r=15):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{VERDE_OSC}" {trazo()}/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{n(r - 2.6)}" fill="{VERDE_PALIDO}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{n(r * .5)}" fill="{VERDE_CLARO}"/>'
    for k in range(6):
        g = k * 60 + 30
        x, y = polar(cx, cy, r * .3, g)
        s += f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="1.1" ry="2" transform="rotate({g + 90} {n(x)} {n(y)})" fill="{CREMA}" stroke="{VERDE_OSC}" stroke-width=".6"/>'
    return s


def pepino():
    a, b = (28, 54), (92, 30)
    d = f'M{a[0]} {a[1]} L{b[0]} {b[1]}'
    s = f'<path d="{d}" stroke="{AZUL_OSC}" stroke-width="26" stroke-linecap="round"/>'
    s += f'<path d="{d}" stroke="{VERDE_OSC}" stroke-width="22" stroke-linecap="round"/>'
    largo = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / largo, (b[1] - a[1]) / largo
    nx, ny = -uy, ux
    for off in (-5.5, 0, 5.5):
        p = (a[0] + ux * 6 + nx * off, a[1] + uy * 6 + ny * off)
        q = (b[0] - ux * 6 + nx * off, b[1] - uy * 6 + ny * off)
        s += f'<path d="M{n(p[0])} {n(p[1])} L{n(q[0])} {n(q[1])}" stroke="{VERDE}" stroke-width="2.4" stroke-linecap="round"/>'
    for t, off in ((.2, -8), (.35, 8), (.5, -8), (.65, 8), (.8, -8)):
        x, y = a[0] + (b[0] - a[0]) * t + nx * off * .9, a[1] + (b[1] - a[1]) * t + ny * off * .9
        s += f'<circle cx="{n(x)}" cy="{n(y)}" r="1.2" fill="{VERDE_PALIDO}"/>'
    tallo = (b[0] + ux * 13, b[1] + uy * 13)
    s += f'<path d="M{n(b[0] + ux * 9)} {n(b[1] + uy * 9)} L{n(tallo[0])} {n(tallo[1])}" stroke="{AZUL_OSC}" stroke-width="4.4" stroke-linecap="round"/>'
    s += f'<path d="M{n(b[0] + ux * 9)} {n(b[1] + uy * 9)} L{n(tallo[0])} {n(tallo[1])}" stroke="{VERDE}" stroke-width="2" stroke-linecap="round"/>'
    return s + rodaja(42, 82) + rodaja(72, 86)


def sandia():
    cx, cy, r = 60, 50, 46
    izq, der = polar(cx, cy, r, 140), polar(cx, cy, r, 40)
    cuna = f'M{cx} 18 L{n(izq[0])} {n(izq[1])} A{r} {r} 0 0 0 {n(der[0])} {n(der[1])}Z'
    s = f'<defs><clipPath id="cuna"><path d="{cuna}"/></clipPath></defs><g clip-path="url(#cuna)">'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{VERDE_OSC}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r - 5}" fill="{VERDE_CLARO}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r - 7.5}" fill="{VERDE_PALIDO}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r - 10}" fill="{ROJO}"/></g>'
    s += f'<path d="{cuna}" fill="none" {trazo()}/>'
    for x, y in ((54, 44), (66, 44), (47, 59), (60, 61), (73, 59), (41, 74), (54, 77), (67, 77), (80, 74)):
        g = math.degrees(math.atan2(18 - y, cx - x)) + 90
        s += f'<ellipse cx="{x}" cy="{y}" rx="1.9" ry="3.2" transform="rotate({n(g)} {x} {y})" fill="{NEGRO}"/>'
    return s


def pina():
    cx, cy, rx, ry = 60, 74, 22, 27
    base = (cx, 50)
    s = ''
    for g, largo, color in ((-54, 18, VERDE_OSC), (54, 18, VERDE_OSC), (-34, 23, VERDE), (34, 23, VERDE),
                            (-16, 27, VERDE_OSC), (16, 27, VERDE_OSC), (0, 29, VERDE)):
        s += hoja(base, polar(base[0], base[1], largo, g - 90), 6, color)
    s += f'<defs><clipPath id="cascara"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/></clipPath></defs>'
    s += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{AMARILLO}"/><g clip-path="url(#cascara)">'
    t, paso = math.radians(38), 9
    for lado in (1, -1):  # the rind's diamonds: two families of parallel lines
        dx, dy, nx, ny = math.cos(t), lado * math.sin(t), -lado * math.sin(t), math.cos(t)
        for k in range(-6, 7):
            ox, oy = cx + nx * k * paso, cy + ny * k * paso
            s += (f'<path d="M{n(ox - dx * 40)} {n(oy - dy * 40)} L{n(ox + dx * 40)} {n(oy + dy * 40)}" '
                  f'stroke="{OCRE}" stroke-width="1.3"/>')
    for k in range(-6, 6):
        for j in range(-6, 6):
            a, b = (k + .5) * paso, (j + .5) * paso
            ux, uy = (b - a) / (2 * math.sin(t)), (a + b) / (2 * math.cos(t))
            if (ux / rx) ** 2 + (uy / ry) ** 2 < .8:
                s += f'<circle cx="{n(cx + ux)}" cy="{n(cy + uy)}" r="1.5" fill="{NARANJA}"/>'
    return s + f'</g><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" {trazo()}/>'


def gajo(cx, cy, R, r, a0, a1):
    (x0, y0), (x1, y1) = polar(cx, cy, R, a0), polar(cx, cy, R, a1)
    (x2, y2), (x3, y3) = polar(cx, cy, r, a1), polar(cx, cy, r, a0)
    return (f'M{n(x0)} {n(y0)} A{n(R)} {n(R)} 0 0 1 {n(x1)} {n(y1)} '
            f'L{n(x2)} {n(y2)} A{n(r)} {n(r)} 0 0 0 {n(x3)} {n(y3)}Z')


def melon():
    mx, my, mr = 44, 45, 27  # the whole melon, behind
    s = f'<defs><clipPath id="piel"><circle cx="{mx}" cy="{my}" r="{mr}"/></clipPath></defs>'
    s += f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="{PIEL}"/><g clip-path="url(#piel)">'
    for rx in (9, 19):
        s += f'<ellipse cx="{mx}" cy="{my}" rx="{rx}" ry="{mr}" fill="none" stroke="{OCRE}" stroke-width="1.3"/>'
    s += f'</g><circle cx="{mx}" cy="{my}" r="{mr}" fill="none" {trazo()}/>'
    s += f'<path d="M{mx} {my - mr + 1} L{mx + 3} {my - mr - 5}" stroke="{AZUL_OSC}" stroke-width="4.4" stroke-linecap="round"/>'
    s += f'<path d="M{mx} {my - mr + 1} L{mx + 3} {my - mr - 5}" stroke="{VERDE_OSC}" stroke-width="2" stroke-linecap="round"/>'
    cx, cy, R, r, a0, a1 = 64, 58, 35, 20, 12, 168  # a slice in front: rind, pale green, flesh, seeds
    for radio, color in ((R, PIEL), (R - 3.2, VERDE_PALIDO), (R - 5.4, MELON), (r + 3, MELON_CLARO)):
        s += f'<path d="{gajo(cx, cy, radio, r, a0, a1)}" fill="{color}"/>'
    s += f'<path d="{gajo(cx, cy, R, r, a0, a1)}" fill="none" {trazo()}/>'
    for g in (42, 66, 90, 114, 138):
        x, y = polar(cx, cy, r + 2.2, g)
        s += (f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="2.4" ry="1.3" transform="rotate({g} {n(x)} {n(y)})" '
              f'fill="{CREMA}" stroke="{OCRE}" stroke-width=".8"/>')
    return s


# Vitroleros: glass barrel jars with a glass lid, one per agua, each under its tile.
# The flap's row is seven tiles with 3 pt gaps across 217.8 pt (.frutas in folleto.html); the jars use
# the tiles' scale (1 unit = tile/120 pt), so their 2-unit outline weighs the same and each jar centres on its tile.
VIDRIO = '#eef3fb'
AGUAS = (  # agua, liquid, what floats in it besides ice; same order as the tiles
    ('tamarindo', OCRE, ''),
    ('limon', '#dbe58c', 'limon'),
    ('jamaica', '#a11d3c', ''),
    ('pina', '#f4cd5c', ''),
    ('pepino', '#9ccf86', 'pepino'),
    ('melon', '#f5ad6a', ''),
    ('sandia', '#f06a78', ''),
)
ANCHO_PT, HUECO_PT = 217.8, 3
AZULEJO_PT = (ANCHO_PT - (len(AGUAS) - 1) * HUECO_PT) / len(AGUAS)
U = AZULEJO_PT / 120


def aclara(color, cuanto):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v + (255 - v) * cuanto) for v in (r, g, b))


def cenefa(x0, y0, ancho, alto, estrellas):
    """The Talavera band as vectors (a tiled CSS background prints as blurry pixels): cobalt, a yellow star with an
    orange heart at each x in estrellas, a white dot halfway between neighbours, none cut at the ends."""
    k = alto / 16
    s = f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(ancho)}" height="{n(alto)}" rx="{n(alto / 8)}" fill="{AZUL}"/>'
    cy = y0 + alto / 2
    for x in estrellas:
        s += (f'<path d="M{n(x)} {n(cy - 6.4 * k)}L{n(x + 2.5 * k)} {n(cy)}L{n(x)} {n(cy + 6.4 * k)}L{n(x - 2.5 * k)} {n(cy)}Z'
              f'M{n(x - 7.4 * k)} {n(cy)}L{n(x)} {n(cy - 2.5 * k)}L{n(x + 7.4 * k)} {n(cy)}L{n(x)} {n(cy + 2.5 * k)}Z" fill="{AMARILLO}"/>'
              f'<circle cx="{n(x)}" cy="{n(cy)}" r="{n(1.8 * k)}" fill="{NARANJA}"/>')
    for a, b in zip(estrellas, estrellas[1:]):
        s += f'<circle cx="{n((a + b) / 2)}" cy="{n(cy)}" r="{n(1.7 * k)}" fill="#fff"/>'
    return s


def cenefa_sola(ancho_pt, alto_pt=12, paso_pt=24):
    cuantas = max(1, round(ancho_pt / paso_pt))
    paso = ancho_pt / cuantas
    estrellas = [paso / 2 + i * paso for i in range(cuantas)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(ancho_pt)} {n(alto_pt)}">'
            f'{cenefa(0, 0, ancho_pt, alto_pt, estrellas)}</svg>\n')


def hielo(x, y, giro, lado=15):
    return (f'<rect x="{n(x - lado / 2)}" y="{n(y - lado / 2)}" width="{lado}" height="{lado}" rx="3" '
            f'transform="rotate({giro} {n(x)} {n(y)})" fill="#fff" {trazo(1.4)}/>')


def rodajita(x, y, cual, r=11):
    if cual == 'limon':
        s = f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{VERDE}" {trazo(1.4)}/>'
        s += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r - 2.2)}" fill="{CREMA}"/>'
        s += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r - 3.2)}" fill="{VERDE_CLARO}"/>'
        for k in range(8):
            px, py = polar(x, y, r - 3.2, k * 45)
            s += f'<path d="M{n(x)} {n(y)} L{n(px)} {n(py)}" stroke="{CREMA}" stroke-width="1.3"/>'
        return s
    s = f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{VERDE_OSC}" {trazo(1.4)}/>'
    s += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r - 2)}" fill="{VERDE_PALIDO}"/>'
    s += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r * .42)}" fill="{VERDE_CLARO}"/>'
    for k in range(6):
        px, py = polar(x, y, r * .42 + 1.6, k * 60 + 30)
        s += f'<ellipse cx="{n(px)}" cy="{n(py)}" rx=".9" ry="1.7" transform="rotate({k * 60 + 120} {n(px)} {n(py)})" fill="{CREMA}"/>'
    return s


def vitrolero(i, cx, base, liquido, pieza):
    Y = [base - 21 * k for k in range(6)]          # the five bands' edges, bottom to top
    W = [42, 49, 51, 51, 49, 44]                    # half-width at each edge
    BULTO = [51, 53, 54, 53, 50]                    # each band's bulge (control point)
    der = ' '.join(f'Q{n(cx + BULTO[k])} {n((Y[k] + Y[k + 1]) / 2)} {n(cx + W[k + 1])} {n(Y[k + 1])}' for k in range(5))
    izq = ' '.join(f'Q{n(cx - BULTO[k])} {n((Y[k] + Y[k + 1]) / 2)} {n(cx - W[k])} {n(Y[k])}' for k in range(4, -1, -1))
    cuerpo = (f'M{n(cx - W[0])} {n(base)} L{n(cx + W[0])} {n(base)} {der} '
              f'Q{n(cx + 45)} {n(base - 115)} {n(cx + 33)} {n(base - 117)} L{n(cx + 33)} {n(base - 122)} '
              f'L{n(cx - 33)} {n(base - 122)} L{n(cx - 33)} {n(base - 117)} Q{n(cx - 45)} {n(base - 115)} {n(cx - W[5])} {n(Y[5])} '
              f'{izq}Z')
    nivel = base - 92
    s = f'<defs><clipPath id="v{i}"><path d="{cuerpo}"/></clipPath></defs>'
    s += f'<path d="{cuerpo}" fill="{VIDRIO}"/>'
    s += f'<g clip-path="url(#v{i})"><rect x="{n(cx - 70)}" y="{n(nivel)}" width="140" height="90" fill="{liquido}"/>'
    s += f'<ellipse cx="{n(cx)}" cy="{n(nivel)}" rx="49" ry="4.5" fill="{aclara(liquido, .35)}" {trazo(1.2)}/>'
    if pieza:  # slices float just under the ice; nothing sits lower in the jar
        for x, y in ((-31, 12), (3, 15), (31, 11)):
            s += rodajita(cx + x, nivel + y, pieza, 10)
    s += '</g>'
    for k in range(1, 5):
        s += (f'<path d="M{n(cx - W[k])} {n(Y[k])} Q{n(cx)} {n(Y[k] + 8)} {n(cx + W[k])} {n(Y[k])}" fill="none" '
              f'{trazo(1.4)} opacity=".55"/>')
    s += hielo(cx - 17, nivel - 2, -12) + hielo(cx + 15, nivel - 1, 14)
    s += f'<path d="{cuerpo}" fill="none" {trazo()}/>'
    # no tap: Ricardo asked for the grey tap to go (28 Nov)
    # glass lid: flange, dome, knob
    s += f'<rect x="{n(cx - 3.5)}" y="{n(base - 146)}" width="7" height="9" fill="{VIDRIO}" {trazo(1.6)}/>'
    s += f'<ellipse cx="{n(cx)}" cy="{n(base - 146.5)}" rx="11" ry="3.6" fill="{VIDRIO}" {trazo(1.6)}/>'
    s += f'<path d="M{n(cx - 34)} {n(base - 127)} Q{n(cx)} {n(base - 152)} {n(cx + 34)} {n(base - 127)}Z" fill="{VIDRIO}" {trazo()}/>'
    s += f'<rect x="{n(cx - 37)}" y="{n(base - 128)}" width="74" height="7" rx="3" fill="{VIDRIO}" {trazo()}/>'
    return s + (f'<path d="M{n(cx - 22)} {n(base - 132)} Q{n(cx - 14)} {n(base - 138)} {n(cx - 5)} {n(base - 139.5)}" fill="none" '
                f'stroke="#fff" stroke-width="3" stroke-linecap="round"/>')


def vitroleros():
    ancho, base, banda = ANCHO_PT / U, 154, 12 / U   # the counter band is 12 pt, like the cover's
    centros = [(AZULEJO_PT / 2 + i * (AZULEJO_PT + HUECO_PT)) / U for i in range(len(AGUAS))]
    mostrador = cenefa(0, base, ancho, banda, centros)   # one star under each jar; the jars stand on it
    cuerpo = ''.join(vitrolero(i, cx, base, liquido, pieza) for i, (cx, (_, liquido, pieza)) in enumerate(zip(centros, AGUAS)))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(ancho)} {n(base + banda)}">{mostrador}{cuerpo}</svg>\n'


if __name__ == '__main__':
    for nombre, dibujo in (('tamarindo', tamarindo), ('limon', limon), ('jamaica', jamaica), ('pina', pina),
                           ('pepino', pepino), ('melon', melon), ('sandia', sandia)):
        with open(os.path.join(AQUI, nombre + '.svg'), 'w', encoding='utf-8') as fh:
            fh.write(marco(dibujo()))
        print(nombre + '.svg')
    with open(os.path.join(AQUI, 'vitroleros.svg'), 'w', encoding='utf-8') as fh:
        fh.write(vitroleros())
    print('vitroleros.svg')
    # the cover's band spans the cover panel's text column: 3.6875 in less .3 in padding each side
    with open(os.path.join(AQUI, 'cenefa.svg'), 'w', encoding='utf-8') as fh:
        fh.write(cenefa_sola((3.6875 - .6) * 72))
    print('cenefa.svg')
