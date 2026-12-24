"""Dónde va cada casona: metros del mapa (este, norte), rumbo de su fachada en grados y su lote. Los edificios que quita están en QUITA_CASONAS."""
import numpy as np
from math import cos, sin, radians
G = 2.1   # la avenida Vallarta sube esto hacia el oriente
LOTES = dict(
    neocolonial=dict(x=-1788., y=515.3, g=G, z=1558.0),
    francesa=dict(x=-1737., y=519.0, g=G, z=1557.75),
    morisca=dict(x=-1778., y=475.3, g=G + 180, z=1558.0),
    tapatia=dict(x=-1729., y=477.2, g=G + 180, z=1557.6),
    palacio=dict(x=238.20, y=693.45, g=-86.563, z=None),
)
CENTRO = ('palacio',)   # los que no son casonas: su modelo es centro_NOMBRE.py y va en web/capas-3d/centro
# un contorno por lote: adentro no van ni las casas ni los árboles de siempre (basta con que quede adentro el centro de cada casa)
QUITA_CASONAS = [[*map(list, q), list(q[0])] for q in (
    ((-1805.6, 502.6), (-1770.6, 503.8), (-1771.4, 537.4), (-1806.4, 536.4)),
    ((-1766.4, 504.0), (-1706.2, 506.2), (-1707.2, 540.6), (-1767.2, 538.4)),
    ((-1805.0, 487.6), (-1751.6, 489.6), (-1750.8, 456.8), (-1804.0, 456.6)),
    ((-1751.4, 489.6), (-1705.6, 491.2), (-1704.4, 450.6), (-1740.0, 450.4), (-1750.6, 456.8)))]
def gira(v, g): c, s = cos(radians(g)), sin(radians(g)); return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]])
def lugar(n, x, y): q = LOTES[n]; c, s = cos(radians(q['g'])), sin(radians(q['g'])); return q['x'] + x * c - y * s, q['y'] + x * s + y * c
