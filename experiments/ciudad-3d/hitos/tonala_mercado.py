"""El mercado municipal de Tonalá, del lado de la plaza. La forma está en tonala.py; aquí, su propio centro, sus luces y sus vistas, para que se hornee aparte."""
from math import cos, radians, sin
import tonala as t
from tonala import GIRO, materiales, suelo
from casas_t import desnivel
_a = radians(GIRO); D = (16, 33.8); _d = (D[0] * cos(_a) - D[1] * sin(_a), D[0] * sin(_a) + D[1] * cos(_a)); CENTRO = (t.CENTRO[0] + _d[0], t.CENTRO[1] + _d[1])
_m = lambda p: (p[0] - _d[0], p[1] - _d[1], p[2])
VISTAS = {k: {**v, 'ojo': _m(v['ojo']), 'mira': _m(v['mira'])} for k, v in t.VISTAS.items() if k in ('mercado', 'aire')}
LUCES = [(_m(a), _m(b), *c) for a, b, *c in t.LM]
def modela(h):
    with h.en(-_d[0], -_d[1], 0, GIRO):
        t.mercado(h)
    t.ct.inclina(h)
def lejos(h):
    with h.en(-_d[0], -_d[1], 0, GIRO):
        x0, y0, x1, y1 = t.MER; h.caja(x0, y0, -1, x1, y1, 6., 'blanco_tp', 'teja_tp'); h.caja(x0, y0, 6., x1, y0 + 19, 7.5, 'rojo_tp', 'rojo_tp')
CUADRO = 2.5
