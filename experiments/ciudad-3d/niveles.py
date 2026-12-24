"""Qué calles van en túnel, para que calles.py no las pinte en la superficie.  python3 niveles.py [CARPETA_OSM]
Lee la red de calles de OpenStreetMap que baja trafico.py (red_*.json) y escribe niveles.json: los puntos de cada túnel, en grados por 1e7. No baja nada. Un par de segundos."""
import json, sys
from pathlib import Path
O = Path(sys.argv[1] if len(sys.argv) > 1 else '~/Movies/agua-gdl/ciudad-3d/osm-trafico').expanduser(); K = Path(__file__).resolve().parent
vias = {}
for f in sorted(O.glob('red_*.json')):
    for w in json.load(open(f))['elements']:
        if w['type'] == 'way' and w['tags'].get('highway'): vias[w['id']] = w
tun = [w for _, w in sorted(vias.items()) if w['tags'].get('tunnel') not in (None, 'no')]
json.dump({'tuneles': [[[round(p['lon'] * 1e7), round(p['lat'] * 1e7)] for p in w['geometry']] for w in tun]}, open(K / 'niveles.json', 'w'), separators=(',', ':'))
print(len(vias), 'calles,', len(tun), 'tramos en túnel')
