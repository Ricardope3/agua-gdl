"""El Palacio Municipal de Tonalá. La forma está en tonala.py; aquí, su propio centro, sus luces y sus vistas, para que se hornee aparte."""
from math import cos, radians, sin
import tonala as t
from tonala import GIRO, desnivel, materiales, suelo
_a = radians(GIRO); D = (-37, 36); _d = (D[0] * cos(_a) - D[1] * sin(_a), D[0] * sin(_a) + D[1] * cos(_a)); CENTRO = (t.CENTRO[0] + _d[0], t.CENTRO[1] + _d[1])
_m = lambda p: (p[0] - _d[0], p[1] - _d[1], p[2])
VISTAS = {k: {**v, 'ojo': _m(v['ojo']), 'mira': _m(v['mira'])} for k, v in t.VISTAS.items() if k in ('palacio', 'portal', 'aire', 'hidalgo')}
LUCES = [(_m(a), _m(b), *c) for a, b, *c in t.LP]
def modela(h):
    with h.en(-_d[0], -_d[1], 0, GIRO):
        with h.en(t.PAL[0], t.PAL[1], 0, t.GP): t.palacio(h)
def lejos(h):
    with h.en(-_d[0], -_d[1], 0, GIRO):
        with h.en(t.PAL[0], t.PAL[1], 0, t.GP): h.caja(-.3, 0, -1, 38, 9, 11.8, 'naranja_tp', 'teja_tp'); h.caja(1.2, 9, -1, 39, 35, 8.6, 'naranja_tp', 'lona_tp'); h.caja(38, .6, -1, 44.6, 30, 8., 'naranja_tp', 'teja_tp'); h.caja(-12, 5.2, -1, 1.2, 31, 6.2, 'amarillo_tp', 'teja_tp'); h.caja(11.4, 0, 11, 13.9, .7, 16.8, 'piedra_tp'); h.caja(10.1, 0, 11, 15.2, .7, 13., 'piedra_tp')
CUADRO = 2.5
