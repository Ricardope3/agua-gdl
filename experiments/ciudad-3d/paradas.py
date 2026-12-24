"""Las paradas de camión de OpenStreetMap para el tráfico de /guadalajara-3d.  python3 paradas.py nodos.json SALIDA/paradas.bin
nodos.json es la respuesta de Overpass con highway=bus_stop. Escribe tríos int16: x, y (metros desde 672000, 2286500 en UTM 13N) y 1 si OpenStreetMap le pone parabús."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'animacion/terreno-pintado'))
from calles import utm
n = [e for e in json.load(open(sys.argv[1]))['elements'] if e.get('tags', {}).get('highway') == 'bus_stop' and e['tags'].get('network') != 'Masai Mara']
P = np.asarray(utm(np.array([e['lat'] for e in n]), np.array([e['lon'] for e in n])))
P = (P if P.shape == (len(n), 2) else P.T) - [672000, 2286500]
T = np.array([e['tags'].get('shelter') == 'yes' for e in n]); v = (np.abs(P) < 32000).all(1); q = np.column_stack([np.rint(P[v]), T[v]]).astype('<i2'); q = np.unique(q, axis=0); assert len(q) > 5000
Path(sys.argv[2]).write_bytes(q.tobytes()); print(len(n), 'paradas,', len(q), 'escritas,', int(q[:, 2].sum()), 'con parabús')
