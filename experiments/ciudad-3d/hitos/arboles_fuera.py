"""La lista de los árboles que un monumento le deja a la página (Hito.sembrado), en metros del mapa: [x, y, alto, radio, especie], para pegarla en web/guadalajara-3d.js.
  blender -b --factory-startup -P arboles_fuera.py -- cabanas basilica degollado
Hasta el 25 de diciembre de 2026 esos tres llevaban sus árboles horneados: 831 piezas con la foto borrosa. Salieron de las mallas publicadas sin volver a hornear, buscando cerca de cada árbol las piezas sueltas de su copa y su tronco; en las texturas queda su sombra. En la página, el laurel grande del Cabañas lleva 6.6 m de radio y no 5.34: tapa la mancha que dejó en el pretil."""
import importlib, json, sys
from pathlib import Path
K = Path(__file__).resolve().parent; sys.path.insert(0, str(K)); import kit
J = json.loads((K.parents[2] / 'web/hitos/hitos.json').read_text())['hitos']
for n in sys.argv[sys.argv.index('--') + 1:]:
    h = kit.Hito(); importlib.import_module(n).modela(h); L = []
    for x, y, z, a, c, m in h.siembra: e = 'podado' if n != 'cabanas' else 'naranjo' if a <= 6.5 else 'laurel'; L.append([round(J[n]['x'] + x, 1), round(J[n]['y'] + y, 1), round(a * 1.02, 1), round(a * (.46 if e == 'laurel' else .40), 2), e])
    print(n, len(L), json.dumps(L))
