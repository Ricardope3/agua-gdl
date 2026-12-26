"""Qué cubre el suelo fuera de la ciudad, para que /guadalajara-3d pinte el monte de la barranca, La Primavera y los cerros donde está.
  python3 experiments/ciudad-3d/monte.py [CARPETA] [--baja] [--fuera]     (CARPETA: ~/Movies/agua-gdl/ciudad-3d/sentinel-ago-2026)
Sentinel-2 L2A (Copernicus), seis fechas del 25 de julio al 26 de agosto de 2026, en plenas lluvias, que es como se pinta la barranca (Ricardo, 25 de diciembre de 2026); las nubes se quitan y queda la mediana, a 20 m. Hasta ese día era del 23 de octubre al 14 de noviembre, ya más seco.
Con --baja trae lo que falte de Earth Search (Element 84). Las copas, de Meta y WRI (mapa-5m/ciudad/chm25.u8). Escribe web/ciudad-monte.webp y ciudad-monte-m.webp (teléfono, a 40 m), con el mismo cuadro que base.webp:
rojo, NDVI de 0 a 1; verde, qué tan claro es el suelo y, casi en cero, dónde se ve agua; azul, qué parte cubren árboles de 3 m o más y, en el agua, qué tan café va.
Con --fuera hace ciudad-monte-f.webp, el relieve de alrededor (84 por 114 km, a 80 m), sin las copas: ahí el azul se estima del NDVI."""
import json, os, subprocess as sp, sys, tempfile, urllib.request, warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
B = '/Applications/Postgres.app/Contents/Versions/latest/bin/'; X0, Y0, X1, Y1, P = (636000, 2212000, 720000, 2326000, 80) if (F := '--fuera' in sys.argv) else (645000, 2255000, 694000, 2303000, 20); W, H = (X1 - X0) // P, (Y1 - Y0) // P
a = [x for x in sys.argv[1:] if x[0] != '-']; D = Path(a[0] if a else '~/Movies/agua-gdl/ciudad-3d/sentinel-ago-2026').expanduser(); C = Path('~/Movies/agua-gdl/ciudad-3d/mapa-5m/ciudad').expanduser(); WEB = Path(__file__).resolve().parents[2] / 'web'
SUF = '-f' if F else ''; FECHAS, BANDAS = ('2026-07-25', '2026-08-04', '2026-08-14', '2026-08-19', '2026-08-24', '2026-08-26'), ('red', 'green', 'blue', 'nir', 'swir16')
def baja():
    D.mkdir(parents=True, exist_ok=True); q = dict(collections=['sentinel-2-c1-l2a'], bbox=[-103.70, 19.99, -102.88, 21.04] if F else [-103.62, 20.38, -103.14, 20.83], datetime=f'{FECHAS[0]}T00:00:00Z/{FECHAS[-1]}T23:59:59Z', limit=200)
    f = json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search', json.dumps(q).encode(), {'Content-Type': 'application/json'}), timeout=60))['features']
    env = dict(os.environ, GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='2')
    def una(t):
        d, b = t; o = D / f'{d}-{b}{SUF}.tif'; h = ['/vsicurl/' + e['assets'][b]['href'] for e in f if e['properties']['datetime'][:10] == d]
        if not o.exists(): sp.run([B + 'gdalwarp', '-q', '-of', 'GTiff', '-t_srs', 'EPSG:32613', '-te', *map(str, (X0, Y0, X1, Y1)), '-tr', str(P), str(P), '-r', 'near' if b == 'scl' else 'average', '-co', 'COMPRESS=DEFLATE', *h, f'{o}.parte'], env=env, check=True); os.rename(f'{o}.parte', o)
    with ThreadPoolExecutor(8) as x: list(x.map(una, [(d, b) for d in FECHAS for b in (*BANDAS, 'scl')]))
def lee(d, b):
    with tempfile.TemporaryDirectory() as t: sp.run([B + 'gdal_translate', '-q', '-of', 'ENVI', '-ot', 'Float32', D / f'{d}-{b}{SUF}.tif', f'{t}/a'], check=True); return np.fromfile(f'{t}/a', np.float32).reshape(H, W)
if '--baja' in sys.argv: baja()
warnings.simplefilter('ignore'); q = {b: [] for b in BANDAS}
for d in FECHAS:
    m = np.isin(lee(d, 'scl'), (0, 1, 3, 8, 9, 10))   # sin dato, nube o sombra de nube
    for b in BANDAS: v = lee(d, b) * 1e-4 - .1; v[m] = np.nan; q[b].append(v)
ndvi = np.nanmedian([(n - r) / (n + r) for n, r in zip(q['nir'], q['red'])], 0); m = {b: np.nanmedian(v, 0) for b, v in q.items()}; hueco = np.isnan(ndvi); print('sin dato', hueco.mean().round(5)); assert F or hueco.mean() < .004, 'faltan fechas despejadas'
if not F and hueco.any(): i = tuple(nd.distance_transform_edt(hueco, return_distances=False, return_indices=True)); ndvi = ndvi[i]; m = {k: v[i] for k, v in m.items()}   # con nube en todas las fechas: lo del punto despejado más cercano
luz = m['red'] * .3 + m['green'] * .59 + m['blue'] * .11
def cuadros(f, op): v = np.memmap(C / f, np.uint8, 'r', shape=(19200, 19600)); return np.concatenate([op(v[i:i + 1600]).reshape(200, 8, W, 8).mean((1, 3)) for i in range(0, 19200, 1600)])
if F: ndvi = np.nan_to_num(ndvi); luz = np.nan_to_num(luz); copa, agua, casa = np.clip((ndvi - .58) / .24, 0, 1) * .8, nd.uniform_filter((np.nan_to_num(m['green']) > np.nan_to_num(m['nir'])) * 1., 1), ndvi * 0
else: copa, agua, casa = cuadros('chm25.u8', lambda v: v >= 3), cuadros('suelo.u8', lambda v: v == 5), cuadros('suelo.u8', lambda v: v >= 16)
# el agua: qué tan café, de los puntos que son casi pura agua, llevado a los de su orilla
cafe = np.clip((m['red'] / m['green'] - .70) / .45, 0, 1); pura = (agua > .55) & (ndvi < .35); s = nd.gaussian_filter(pura * 1., 4); cafe = nd.gaussian_filter(cafe * pura, 4) / np.maximum(s, 1e-6); az = np.where(nd.maximum_filter(agua, 3) > .2, np.where(s > 1e-3, cafe, .6), copa)
# sólo el río de la barranca, del norte de Tonalá para abajo, va café y con su lecho de piedra: lo largo y angosto (quince veces más largo que ancho y de 5 km o más). Las presas, las lagunas, los arroyos y el río en El Salto y Juanacatlán, que el satélite ve tapado de lirio, llevan cero en el azul y el visor las deja como el agua del mapa: con sus algas el NDVI no baja y salían como pedregal
v8 = np.ones((3, 3))
if F: L, n = nd.label(agua > .5); i = np.arange(1, n + 1); ancho = nd.maximum(nd.distance_transform_edt(L > 0), L, i) * 2 * P; quieta = nd.binary_dilation(np.isin(L, i[ancho >= 800]), v8, 3); az = np.where(quieta, 0, az); print('lagos de afuera', int((ancho >= 800).sum()))
else:
    L, n = nd.label(agua > .2, v8); i = np.arange(1, n + 1); ancho = nd.maximum(nd.distance_transform_edt(L > 0), L, i) * 2 * P; largo = np.array([max(s[0].stop - s[0].start, s[1].stop - s[1].start) for s in nd.find_objects(L)]) * P
    norte = (Y1 - 2286500) - nd.mean(np.indices((H, W))[0], L, i) * P; rio = (largo >= 5000) & (largo >= 15 * ancho) & (norte > 2500); r = np.memmap(C / 'rios_d.f32', np.float32, 'r', shape=(7600, 5600)); y, x = ((np.arange(n) + .5) * P / 15 for n in (H, W)); arroyo = r[np.ix_((y + (2326000 - Y1) / 15).astype(int), (x + (X0 - 636000) / 15).astype(int))] < 32   # los cauces que el mapa pinta sin estar en suelo.u8
    quieta = (nd.binary_dilation(np.isin(L, i[~rio]), v8, 3) | arroyo) & ~nd.binary_dilation(np.isin(L, i[rio]), v8, 3)
    az = np.where(quieta, 0, np.where(nd.binary_dilation(np.isin(L, i[rio]), v8, 1), np.maximum(az, .42), az)); print('río', int(rio.sum()), 'pedazos; agua quieta', int((~rio).sum()))
# dónde va agua y dónde quedó el lecho seco: el agua turbia da un NDVI de cero o menos; la piedra y la orilla, más. Va en el verde, que el WebP guarda sin perder detalle: el agua, casi en cero
moja = np.clip((.12 - ndvi) / .12, 0, 1) * (nd.maximum_filter(agua, 5) > .2) * (casa < .1) * (0 if F else 1)
# en la ciudad el visor no la usa: se empareja, para que pese menos
c = nd.gaussian_filter(casa, 2.); k = np.clip((c - .22) / .12, 0, 1); im = np.dstack([np.clip(ndvi, 0, 1), np.clip(luz / .22, 0, 1) ** .5 * (1 - .85 * moja), az]); im = im * (1 - k[..., None]) + np.array([.25, .75, .1]) * k[..., None]; im = np.round(im * 255).astype(np.uint8)
with tempfile.TemporaryDirectory() as t:
    Path(f'{t}/a.ppm').write_bytes(b'P6\n%d %d\n255\n' % (W, H) + im.tobytes())
    for n, w, cal in ((('ciudad-monte-f', W, 60),) if F else (('ciudad-monte', W, 62), ('ciudad-monte-m', W // 2, 66))): sp.run(['cwebp', '-quiet', '-q', str(cal), '-m', '6', '-sharp_yuv', '-resize', str(w), '0', f'{t}/a.ppm', '-o', WEB / f'{n}.webp'], check=True); print(n, w, (WEB / f'{n}.webp').stat().st_size // 1024, 'KB')
if F: sys.exit()
for n, x, y, r in (('ladera de la barranca', 7400, 9200, 400), ('Los Colomos', -4476, 3845, 300), ('La Primavera', -22000, 1000, 1000), ('río Santiago', 5900, 9000, 60)):
    j, i = int((Y1 - 2286500 - y) / P), int((672000 + x - X0) / P); k = max(1, r // P); z = np.s_[j - k:j + k, i - k:i + k]; print(n, 'NDVI', ndvi[z].mean().round(2), 'copas', copa[z].mean().round(2), 'luz', luz[z].mean().round(3))
