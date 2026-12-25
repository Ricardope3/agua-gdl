"""Qué calles van en túnel, para que calles.py no las pinte en la superficie.  python3 niveles.py [CARPETA_OSM]
Lee la red de calles de OpenStreetMap que baja trafico.py (red_*.json) y escribe niveles.json, en grados por 1e7: «tuneles», los puntos de cada túnel, y «arriba», las calles que no van en túnel y pasan
a menos de quince metros de uno, para que calles.py no borre la calle de verdad que corre encima. No baja nada. Unos segundos."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'animacion/terreno-pintado')); _v = sys.argv; sys.argv = _v[:1] + ['.']   # capas.py lee su carpeta de los argumentos al importarse
from capas import utm
sys.argv = _v; O = Path(sys.argv[1] if len(sys.argv) > 1 else '~/Movies/agua-gdl/ciudad-3d/osm-trafico').expanduser(); K = Path(__file__).resolve().parent
vias = {}
for f in sorted(O.glob('red_*.json')):
    for w in json.load(open(f))['elements']:
        if w['type'] == 'way' and w['tags'].get('highway'): vias[w['id']] = w
tun = [w for _, w in sorted(vias.items()) if w['tags'].get('tunnel') not in (None, 'no')]
A_PIE = ('footway', 'path', 'cycleway', 'steps', 'pedestrian', 'track', 'bridleway', 'corridor', 'platform', 'construction', 'proposed')
def cada2(w):
    u = np.array([[p['lat'], p['lon']] for p in w['geometry']]); u = utm(u[:, 0], u[:, 1]); return np.concatenate([a + (b - a) * np.linspace(0, 1, 2 + int(np.hypot(*(b - a)) // 2))[:, None] for a, b in zip(u, u[1:])])
T = cKDTree(np.concatenate([cada2(w) for w in tun])); quietas = {w['id'] for w in tun}
arr = [w for i, w in sorted(vias.items()) if i not in quietas and w['tags']['highway'] not in A_PIE and len(w['geometry']) > 1 and T.query(cada2(w), distance_upper_bound=15)[0].min() < 15]
grados = lambda ws: [[[round(p['lon'] * 1e7), round(p['lat'] * 1e7)] for p in w['geometry']] for w in ws]
json.dump({'tuneles': grados(tun), 'arriba': grados(arr)}, open(K / 'niveles.json', 'w'), separators=(',', ':'))
print(len(vias), 'calles,', len(tun), 'tramos en túnel,', len(arr), 'calles junto a uno')
