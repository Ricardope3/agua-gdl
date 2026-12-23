"""Dónde está el cruce, con las calles de OpenStreetMap. osm.json sale de Overpass (https://overpass-api.de/api/interpreter), con esta consulta:
[out:json][timeout:50];(way["highway"]["name"~"Popocat"](20.63,-103.43,20.67,-103.37);way["highway"]["name"~"López Mateos"](20.63,-103.43,20.67,-103.37);way["name"~"Plaza del Sol"](20.63,-103.43,20.67,-103.37);way["highway"]["name"~"Mariano Otero"](20.63,-103.43,20.67,-103.37););out geom;"""
import json,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../animacion/terreno-pintado')); a=sys.argv; sys.argv=['x','.']
from capas import utm
import numpy as np
from collections import defaultdict
W=os.path.expanduser('~/Movies/agua-gdl/inundacion'); g=defaultdict(set)
for e in json.load(open(W+'/osm.json'))['elements']:
    for p in e['geometry']: g[e['tags'].get('name')].add((p['lat'],p['lon']))
for k,v in g.items(): m=np.array(list(v)); print(k,len(v),utm(m[:,0],m[:,1]).min(0).round(),utm(m[:,0],m[:,1]).max(0).round())
u=lambda q:np.concatenate([utm(*np.array(list(v)).T) for k,v in g.items() if q in k])
P,L=u('Popocat'),u('López Mateos'); d=np.hypot(P[:,None,0]-L[None,:,0],P[:,None,1]-L[None,:,1]); i=np.unravel_index(d.argmin(),d.shape); print('cruce',P[i[0]].round(1),'a',d.min().round(1),'m')
