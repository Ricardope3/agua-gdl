"""Los monumentos de /guadalajara-3d: dónde están y qué terreno ocupan, en metros del visor (UTM 13N menos 672000, 2286500).
plantas.json: sus contornos en Overture Maps (ODbL, edición 2026-12-16.0). Lo leen hornea.py (quita los edificios genéricos y aplana el terreno) y los modelos."""
import json
from pathlib import Path
PLANTAS = json.load(open(Path(__file__).with_name('plantas.json')))
# dónde va el origen de cada modelo; sus ejes son los del mapa (cada módulo gira lo suyo, para que el sol le dé donde es)
HITOS = {'catedral': (143.9, 791.), 'expiatorio': (-1048.1, 374.2), 'basilica': (-4566.8, 5628.5), 'puente': (-4677.4, -618.4), 'cabanas': (1087.6, 772.75), 'degollado': (398.31, 781.8),
    'arcos': (-3758.79, 454.42), 'minerva': (-4022.15, 452.1), 'akron': (-11876.5, 1188.5), 'jalisco': (2112.64, 3899.31), 'andador': (3802, -3358), 'parian': (3968, -3408),
    'zapopan_arcos': (-4131.4, 5534.6),
    'centro_quiosco': (189.8, 692.9),
    # Tonalá: la Plaza Cihualpilli
    'santuario': (11105.2, -4952.), 'tonala': (11150., -4950.), 'tonala_palacio': (11123.3, -4905.8), 'tonala_mercado': (11174.0, -4921.3), 'juarez': (11150.0, -4997.5), 'parga': (11209.3, -4951.9), 'parroquia': (11279.6, -5016.5)}
# pedazos de suelo que se pintan a detalle: centro, medidas (largo, ancho) y giro en grados
PARCHES = {
    'centro': (280, 772, 480, 266, 0), 'expiatorio': (-1050, 375, 176, 196, 0), 'basilica': (-4560, 5615, 290, 236, 0), 'cabanas': (1118, 778, 350, 210, 0),
    'minerva': (-3910, 452, 356, 128, 0), 'puente': (-4795.3, -552.5, 970, 74, -29.2), 'akron': (-11876, 1187, 380, 390, 0), 'jalisco': (2112, 3898, 310, 330, 0), 'tonala': (11146.2, -4940.7, 112, 104, -14.6)}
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
    # Tonalá: el Santuario, el Palacio, el mercado, las casas de Benito Juárez (sus contornos caen sobre la calle) y las lonas del tianguis, que salían como casas
    [[11053.8, -4954.0], [11102.0, -4966.6], [11106.8, -4938.2], [11099.2, -4936.4], [11060.5, -4927.0], [11053.8, -4954.0]],
    [[11104.5, -4884.8], [11115.7, -4886.7], [11118.4, -4880.0], [11138.3, -4885.3], [11138.2, -4893.9], [11142.9, -4893.9], [11132.4, -4929.3], [11132.7, -4931.1], [11129.1, -4930.2], [11125.6, -4942.8], [11106.8, -4938.2], [11099.2, -4936.4], [11102.9, -4916.0], [11098.7, -4913.8], [11104.5, -4884.8]],
    [[11147.1, -4934.6], [11156.6, -4896.8], [11199.5, -4907.7], [11188.0, -4944.6], [11147.1, -4934.6]],
    [[11098.1, -4968.5], [11118.6, -4973.8], [11112.5, -4997.1], [11092.0, -4991.7], [11098.1, -4968.5]],
    [[11121.9, -4986.5], [11151.6, -4994.2], [11150.0, -5000.2], [11120.3, -4992.5], [11121.9, -4986.5]],
    [[11188.3, -4984.1], [11238.0, -4993.1], [11239.5, -4984.5], [11230.3, -4982.1], [11234.4, -4959.6], [11232.1, -4943.8], [11234.6, -4930.0], [11233.4, -4914.0], [11201.9, -4908.4], [11188.3, -4984.1]],
    # los árboles de la plaza, que van en tonala.py
    *(_circulo(x, y, 1.6) for x, y in ((11146.3, -4958.7), (11153.7, -4941.3), (11163.8, -4946.3), (11178.8, -4948.7), (11183.7, -4948.8), (11191.2, -4948.8), (11178.7, -4951.3), (11183.8, -4951.3), (11146.3, -4961.2), (11143.8, -4971.2), (11183.8, -4976.3), (11183.7, -4981.2))),
    [[11145.7, -4979.3], [11187.1, -4990.0], [11175.6, -5034.2], [11134.2, -5023.4], [11145.7, -4979.3]],
    *(_circulo(x, y, 1.6) for x, y in ((11152.0, -4976.4), (11168.8, -4957.0), (11192.6, -4943.5), (11132.3, -4961.5), (11167.1, -4980.1), (11132.2, -4952.7), (11152.3, -4897.8), (11144.3, -4928.4), (11145.3, -4943.7), (11149.9, -4910.9), (11136.7, -4951.1), (11139.3, -4946.2), (11147.0, -4919.9), (11173.4, -4981.5), (11160.8, -4979.1), (11140.5, -4938.9), (11144.2, -4948.3), (11143.8, -4974.1), (11139.3, -4932.2), (11148.2, -4897.1), (11142.7, -4934.1), (11135.8, -4941.0), (11149.4, -4897.1), (11142.9, -4919.2), (11142.3, -4952.5))),
    # Andador Independencia, Tlaquepaque: las cuadras que ahora son un modelo (hitos/andador.py)
    [[3845.8, -3353.9], [3845.8, -3338.6], [3823.2, -3339.6], [3823.2, -3345.9], [3802.8, -3346.5], [3802.8, -3353.7], [3845.8, -3353.9]],
    [[3768.8, -3328.1], [3762.4, -3328.2], [3762.6, -3354], [3795.8, -3353.8], [3795.6, -3334.9], [3785.9, -3335], [3785.9, -3330.4], [3777.9, -3330.5], [3777.7, -3313], [3768.2, -3313.1], [3768.8, -3328.1]],
    [[3764.1, -3412.7], [3800.2, -3412.1], [3799.3, -3361.4], [3756.7, -3362.1], [3758.1, -3445.7], [3767.4, -3445.5], [3766.9, -3415], [3764.2, -3415.1], [3764.1, -3412.7]],
    [[3843.9, -3384.4], [3861.4, -3384.4], [3861.4, -3363], [3831.4, -3363], [3831.4, -3384.2], [3837.8, -3384.3], [3837.8, -3380.5], [3843.9, -3380.5], [3843.9, -3384.4]],
    [[3842.5, -3380.6], [3838.7, -3380.7], [3838.8, -3390.8], [3842.6, -3390.8], [3842.5, -3380.6]],
    # El Parián, Tlaquepaque (hitos/parian.py), hasta la banqueta: la manzana y los árboles genéricos de sus orillas
    [[3924.5, -3448.9], [3996.3, -3451.3], [4000.3, -3448.0], [4003.2, -3377.5], [4004.5, -3364.0], [3924.5, -3364.0], [3924.5, -3448.9]],
    # cajas sueltas en las plazas: quioscos, techos y marquesinas que en 3D salían como casas
    *(_circulo(x, y, 4) for x, y in ((130, 691), (190, 693), (187, 656), (111, 738), (89, 736), (534, 798), (-4521, 5659), (-4501, 5673), (-4465, 5632), (-4516, 5589), (-4527, 5632))),
    # el Andador 20 de Noviembre de Zapopan: sus árboles genéricos, y las cuatro carpas de café que OpenStreetMap cuenta como casas. Las casas de los dos lados se quedan hasta que tengan sus fachadas
    [[-4206.5, 5550], [-4389.5, 5580.5], [-4386.5, 5597.5], [-4206.5, 5567], [-4206.5, 5550]],
    [[-4142.8, 5545.6], [-4195, 5554.2], [-4193.6, 5562.8], [-4141.4, 5554.2], [-4142.8, 5545.6]],
    *(_circulo(x, y, 3) for x, y in ((-4140.3, 5529.6), (-4128.7, 5516.1), (-4125.6, 5512.3), (-4121.3, 5507.1))),
    # Glorieta Chapalita: el kiosco y la caseta del jardín, que dibuja web/guadalajara-3d-chapalita.js
    [[-5636, -467], [-5624, -467], [-5624, -455], [-5636, -455], [-5636, -467]], [[-5598, -434], [-5590, -434], [-5590, -426], [-5598, -426], [-5598, -434]],
    # estadio Akron, orilla oriente del estacionamiento: seis casas que en el satélite son carpas y puestos (web/guadalajara-3d-lotes.js)
    [[-12133, 1228], [-12120, 1228], [-12120, 1264], [-12133, 1264], [-12133, 1228]], [[-12132, 1266], [-12123, 1266], [-12123, 1297], [-12132, 1297], [-12132, 1266]],
    # avenida Vallarta: la casona de cantera y ladrillo volcánico, y la francesa
    [[-1805.6, 502.6], [-1770.6, 503.8], [-1771.4, 537.4], [-1806.4, 536.4], [-1805.6, 502.6]], [[-1766.4, 504], [-1706.2, 506.2], [-1707.2, 540.6], [-1767.2, 538.4], [-1766.4, 504]],
    # Tonalá: la plaza entera, con 24 cajas sueltas (lonas de un día de tianguis, el quiosco y la esquina del mercado)
    [[11120.4, -4976.4], [11187.2, -4993.8], [11209.9, -4906.7], [11143.1, -4889.3], [11120.4, -4976.4]],
    # la otra caja de la entrada del tren ligero en la Plaza de Armas
    _circulo(185.5, 656.4, 4),
    # casas que OpenStreetMap pone donde el satélite no tiene ninguna: el pie de la escultura amarilla en el lazo de Mariano Otero, y el hueco entre los dos puentes de Lázaro Cárdenas
    [[-3605.5, -1244.6], [-3601.1, -1235.3], [-3608.3, -1232.0], [-3612.7, -1241.3], [-3605.5, -1244.6]], [[4667.3, -4874.3], [4664.5, -4867.7], [4646.9, -4875.1], [4649.7, -4881.7], [4667.3, -4874.3]],
    # manzana del hotel, al poniente de la Plaza de Armas: las dos cajas sueltas, que ahora son parte de los edificios de faltan.txt
    _circulo(90.6, 704.9, 2), _circulo(99.3, 662.2, 2),
    # al sur de la Plaza de Armas: donde OpenStreetMap trae una casa hay dos, que van en faltan.txt
    [[185, 616], [204, 616], [204, 638], [185, 638], [185, 616]],
    # una caja de 55 x 20 m encima de la peatonal 16 de Septiembre, y una casa que OpenStreetMap trae dos veces en la Plaza de los Mariachis
    [[136, 600], [154, 600], [154, 632], [136, 632], [136, 600]], [[785.5, 561.5], [793.5, 561.5], [793.5, 568.5], [785.5, 568.5], [785.5, 561.5]],
    # estacionamientos del centro donde el mapa de origen cuenta como casas las hileras de coches, un camión y unos tráileres: Google no les da altura (web/guadalajara-3d-simi.js los llena)
    [[132.5, -142], [146, -144.3], [140, -187], [122.8, -187.8], [132.5, -142]], [[-3048.9, -1588.6], [-2988.5, -1617.1], [-2988.1, -1630.2], [-2981.2, -1665.2], [-3018.7, -1665.2], [-3019.5, -1658.7], [-3038.7, -1658.7], [-3044.4, -1646.5], [-3048.9, -1588.6]], [[968.5, 225.5], [996, 221.5], [1016.5, 211], [1004.5, 171], [988.8, 166.8], [971.5, 175], [975.3, 190], [961.8, 194.5], [968.5, 225.5]], [[-1142.3, 3706.9], [-1091.7, 3708.1], [-1069.3, 3714.2], [-1061.1, 3704], [-1042.4, 3691.8], [-1018.3, 3653.1], [-1018.3, 3638.8], [-1061.1, 3624.5], [-1097.8, 3624.5], [-1090.9, 3640.8], [-1091.7, 3662.2], [-1134.1, 3663.3], [-1140.7, 3667.3], [-1142.3, 3706.9]], [[102.1, -79.1], [66.2, -68.6], [61.6, -70.6], [41.8, -119.4], [40.5, -122.5], [90.3, -122.2], [88, -121.5], [102.1, -79.1]]]
