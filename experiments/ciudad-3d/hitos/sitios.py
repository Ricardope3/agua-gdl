"""Los monumentos de /guadalajara-3d: dónde están y qué terreno ocupan, en metros del visor (UTM 13N menos 672000, 2286500).
plantas.json: sus contornos en Overture Maps (ODbL, edición 2026-12-16.0). Lo leen hornea.py (quita los edificios genéricos y aplana el terreno) y los modelos."""
import json
from pathlib import Path
PLANTAS = json.load(open(Path(__file__).with_name('plantas.json')))
# dónde va el origen de cada modelo; sus ejes son los del mapa (cada módulo gira lo suyo, para que el sol le dé donde es)
HITOS = {'catedral': (143.9, 791.), 'expiatorio': (-1048.1, 374.2)}
# pedazos de suelo que se pintan a detalle: centro, medidas (largo, ancho) y giro en grados
PARCHES = {
    'centro': (280, 772, 480, 266, 0), 'expiatorio': (-1050, 375, 176, 196, 0), 'basilica': (-4560, 5615, 290, 236, 0), 'cabanas': (1118, 778, 350, 210, 0),
    'minerva': (-3910, 452, 356, 128, 0), 'puente': (-4832, -532, 850, 74, -29.2), 'akron': (-11876, 1187, 380, 390, 0), 'jalisco': (2112, 3898, 310, 330, 0)}
def _circulo(x, y, r):
    import math
    return [[x + r * math.cos(a * math.pi / 8), y + r * math.sin(a * math.pi / 8)] for a in range(17)]
def _tira(x, y, l, w, g):
    import math
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    return [[x + u * l / 2 * c - v * w / 2 * s, y + u * l / 2 * s + v * w / 2 * c] for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
# lo que se quita de los edificios y árboles genéricos
QUITA = [q[0] for k in PLANTAS for q in PLANTAS[k]] + [_circulo(-4024, 452, 27), [[-3766, 434], [-3751, 434], [-3751, 475], [-3766, 475], [-3766, 434]], _tira(-4832, -532, 850, 44, -29.2)]
