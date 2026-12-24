"""Los monumentos de /guadalajara-3d: dónde están y qué terreno ocupan, en metros del visor (UTM 13N menos 672000, 2286500).
plantas.json: sus contornos en Overture Maps (ODbL, edición 2026-12-16.0). Lo leen hornea.py (quita los edificios genéricos y aplana el terreno) y los modelos."""
import json
from pathlib import Path
PLANTAS = json.load(open(Path(__file__).with_name('plantas.json')))
# dónde va el origen de cada modelo; sus ejes son los del mapa (cada módulo gira lo suyo, para que el sol le dé donde es)
HITOS = {'catedral': (143.9, 791.), 'expiatorio': (-1048.1, 374.2), 'basilica': (-4566.8, 5628.5), 'puente': (-4677.4, -618.4), 'cabanas': (1087.6, 772.75), 'degollado': (398.31, 781.8),
    'arcos': (-3758.79, 454.42), 'minerva': (-4022.15, 452.1), 'akron': (-11876.5, 1188.5), 'jalisco': (2112.64, 3899.31),
    'zapopan_arcos': (-4131.4, 5534.6)}
# pedazos de suelo que se pintan a detalle: centro, medidas (largo, ancho) y giro en grados
PARCHES = {
    'centro': (280, 772, 480, 266, 0), 'expiatorio': (-1050, 375, 176, 196, 0), 'basilica': (-4560, 5615, 290, 236, 0), 'cabanas': (1118, 778, 350, 210, 0),
    'minerva': (-3910, 452, 356, 128, 0), 'puente': (-4795.3, -552.5, 970, 74, -29.2), 'akron': (-11876, 1187, 380, 390, 0), 'jalisco': (2112, 3898, 310, 330, 0)}
# lo que el terreno de 30 m no alcanza a ver: centro, medidas y giro, cuánto baja y en cuántos metros se une. La Plaza Tapatía queda como dos metros abajo del pórtico del Degollado (medido en fotos)
# (x, y, largo, ancho, giro, cuánto baja, orilla): la plaza de Los Fundadores; la explanada del Akron, que está más alta que el terreno viejo, y su cancha, hundida
DESNIVELES = [(545, 790, 110, 90, 0, 1.05, 55), (-12007.6, 1288.1, 100, 70, 68.7, -5.9, 100), (-11876.5, 1188.5, 116, 150, 9, 7.5, 40), (2112.64, 3899.31, 90, 124, -25.15, 5., 30)]
def hundido(x, y):
    """Cuánto bajó ahí el terreno por DESNIVELES: el visor sube lo mismo el monumento, que se modela sobre el terreno sin tocar."""
    from math import cos, hypot, radians, sin
    t = 0.
    for cx, cy, l, w, g, baja, orilla in DESNIVELES:
        c, s = cos(radians(g)), sin(radians(g)); dx, dy = x - cx, y - cy; k = max(0., min(1., 1 - hypot(max(abs(dx * c + dy * s) - l / 2, 0), max(abs(dy * c - dx * s) - w / 2, 0)) / orilla)); t += baja * k * k * (3 - 2 * k)
    return t
def _circulo(x, y, r):
    import math
    return [[x + r * math.cos(a * math.pi / 8), y + r * math.sin(a * math.pi / 8)] for a in range(17)]
def _tira(x, y, l, w, g):
    import math
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    return [[x + u * l / 2 * c - v * w / 2 * s, y + u * l / 2 * s + v * w / 2 * c] for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
# lo que se quita de los edificios y árboles genéricos
QUITA = [q[0] for k in PLANTAS for q in PLANTAS[k]] + [_circulo(-4024, 452, 27), [[-3766, 434], [-3751, 434], [-3751, 475], [-3766, 475], [-3766, 434]], _tira(-4795.3, -552.5, 970, 29, -29.2),
    # la parroquia de Chapalita, que se dibuja en web/guadalajara-3d-vida.js
    [[-5402.6, -674.7], [-5431.9, -688.5], [-5410.8, -732.6], [-5363.2, -710.2], [-5389.2, -655.5], [-5407.6, -664.2], [-5402.6, -674.7]],
    # el talud de pasto del Akron y sus cuatro casetas
    [[-11853, 1041], [-11828, 1046], [-11803, 1055], [-11773, 1073], [-11751, 1100], [-11739, 1135], [-11736, 1162], [-11737, 1186], [-11740, 1210], [-11744, 1234], [-11749, 1257], [-11758, 1284], [-11780, 1316], [-11810, 1341], [-11846, 1362], [-11875, 1363], [-11903, 1356], [-11929, 1344], [-11954, 1332], [-11980, 1305], [-12001, 1276], [-12011, 1242], [-12012, 1215], [-12012, 1191], [-12011, 1167], [-12005, 1144], [-11997, 1121], [-11986, 1097], [-11966, 1069], [-11938, 1049], [-11904, 1040], [-11879, 1039], [-11853, 1041]],
    _tira(-12038.5, 1251.5, 14, 6, 12.8), _tira(-12032.7, 1268.6, 14, 6, 12.8), _tira(-12026.2, 1286.7, 14, 6, 12.8), _tira(-12020, 1303.8, 14, 6, 12.8),
    # cajas sueltas en las plazas: quioscos, techos y marquesinas que en 3D salían como casas
    *(_circulo(x, y, 4) for x, y in ((130, 691), (190, 693), (187, 656), (111, 738), (89, 736), (534, 798), (-4521, 5659), (-4501, 5673), (-4465, 5632), (-4516, 5589), (-4527, 5632))),
    # el Andador 20 de Noviembre de Zapopan: sus árboles genéricos, y las cuatro carpas de café que OpenStreetMap cuenta como casas. Las casas de los dos lados se quedan hasta que tengan sus fachadas
    [[-4206.5, 5550], [-4389.5, 5580.5], [-4386.5, 5597.5], [-4206.5, 5567], [-4206.5, 5550]],
    [[-4142.8, 5545.6], [-4195, 5554.2], [-4193.6, 5562.8], [-4141.4, 5554.2], [-4142.8, 5545.6]],
    *(_circulo(x, y, 3) for x, y in ((-4140.3, 5529.6), (-4128.7, 5516.1), (-4125.6, 5512.3), (-4121.3, 5507.1)))]
