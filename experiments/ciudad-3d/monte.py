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
    norte = (Y1 - 2286500) - nd.mean(np.indices((H, W))[0], L, i) * P; rio = (largo >= 5000) & (largo >= 15 * ancho) & (norte > 2500); r = np.memmap(C / 'rios_d.f32', np.float32, 'r', shape=(7600, 5600)); y, x = ((np.arange(n) + .5) * P / 15 for n in (H, W)); arroyo = r[np.ix_((y + (2326000 - Y1) / 15).astype(int), (x + (X0 - 636000) / 15).astype(int))] < 170   # los cauces que el mapa pinta sin estar en suelo.u8, con unos 60 m a cada lado: la distancia de rios_d no va en metros, sube como 57 por cada 20 m, y una marca de un solo punto se pierde al comprimir
    quieta = (nd.binary_dilation(np.isin(L, i[~rio]), v8, 3) | arroyo) & ~nd.binary_dilation(np.isin(L, i[rio]), v8, 3)
    az = np.where(quieta, 0, np.where(nd.binary_dilation(np.isin(L, i[rio]), v8, 2), np.maximum(az, .85), az)); en_rio = np.isin(L, i[rio]); print('río', int(rio.sum()), 'pedazos; agua quieta', int((~rio).sum()))
# dónde va agua y dónde quedó el lecho seco: el agua turbia da un NDVI de cero o menos; la piedra y la orilla, más. Va en el verde, que el WebP guarda sin perder detalle: el agua, casi en cero
# El agua baja y revuelta, con hierba en la orilla, no baja tanto el NDVI: también cuenta la que ve el índice de agua (verde contra infrarrojo medio), y un hilo seguido por lo más mojado, para que el río no se corte. Sin eso, los 3.5 km abajo de la presa de Colimilla salían secos, y las seis fechas ven agua ahí (26 dic 2026)
mn = np.nanmedian([(g - s) / (g + s) for g, s in zip(q['green'], q['swir16'])], 0); mn = np.where(agua > .2, np.nan_to_num(mn, nan=-1), -1)
hilo = np.zeros((H, W), bool)
if not F:   # el hilo: de punta a punta del río, por donde el índice ve más agua (el camino más barato), para que la corriente no se corte
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
    n = int(en_rio.sum()); ix = np.full((H, W), -1); ix[en_rio] = np.arange(n); g = np.where(en_rio, 1 + 30 * np.clip(.15 - mn, 0, 1), 0); a, b, c = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        u = np.s_[:H - dy, max(0, -dx):W - max(0, dx)]; v = np.s_[dy:, max(0, dx):W + min(0, dx)]; q_ = en_rio[u] & en_rio[v]; a.append(ix[u][q_]); b.append(ix[v][q_]); c.append(((g[u] + g[v]) / 2 * np.hypot(dx, dy))[q_])
    red = coo_matrix(tuple([np.concatenate(c), (np.concatenate(a), np.concatenate(b))]), shape=(n, n)).tocsr(); f, co = np.nonzero(en_rio); que = [0]
    for vez in range(30):   # primero el tramo más largo; luego, cada brazo que quede a más de 1 km (el Verde y el Santiago se juntan aquí)
        pasos, _, _ = dijkstra(red, directed=False, indices=que, unweighted=True, min_only=True, return_predecessors=True); pasos = np.where(np.isfinite(pasos), pasos, -1); k = int(pasos.argmax())
        if vez == 0: que = [k]; continue
        if vez > 1 and pasos[k] * P < 1000: break
        _, de, _ = dijkstra(red, directed=False, indices=que, min_only=True, return_predecessors=True)
        while k >= 0:
            hilo[f[k], co[k]] = True; que.append(k); a = de[k]
            if a >= 0 and f[a] != f[k] and co[a] != co[k]: hilo[max((f[a], co[k]), (f[k], co[a]), key=lambda z: mn[z])] = True   # en diagonal, también la esquina: si no, al comprimir se corta
            k = a
    print('hilo', int(hilo.sum()), 'puntos de', n)
moja = np.maximum(np.maximum(np.clip((.12 - ndvi) / .12, 0, 1), np.clip((mn - .02) / .06, 0, 1)), hilo) * (nd.maximum_filter(agua, 5) > .2) * ((casa < .1) | hilo) * (0 if F else 1)
# en la ciudad el visor no la usa: se empareja, para que pese menos
c = nd.gaussian_filter(casa, 2.); k = np.clip((c - .22) / .12, 0, 1); im = np.dstack([np.clip(ndvi, 0, 1), np.clip(luz / .22, 0, 1) ** .5 * (1 - .85 * moja), az]); im = im * (1 - k[..., None]) + np.array([.25, .75, .1]) * k[..., None]; 
if not F:   # los últimos 200 m se van volviendo la imagen de lejos (--fuera, que se hace antes), para que en la junta no se vea una raya
    with tempfile.TemporaryDirectory() as t: sp.run(['dwebp', '-quiet', '-ppm', WEB / 'ciudad-monte-f.webp', '-o', f'{t}/f.ppm'], check=True); q = open(f'{t}/f.ppm', 'rb').read(); lej = np.frombuffer(q, np.uint8, offset=len(q) - 1050 * 1425 * 3).reshape(1425, 1050, 3) / 255
    y, x = np.indices((H, W)); o = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) + .5; q = [(2326000 - Y1 + (y + .5) * P) / 80 - .5, (X0 - 636000 + (x + .5) * P) / 80 - .5]; w = np.clip(1 - o * P / 200, 0, 1) * (nd.maximum_filter(agua, 5) < .01); im = im * (1 - w[..., None]) + np.dstack([nd.map_coordinates(lej[..., c], q, order=1) for c in range(3)]) * w[..., None]
im = np.round(im * 255).astype(np.uint8)
with tempfile.TemporaryDirectory() as t:
    Path(f'{t}/a.ppm').write_bytes(b'P6\n%d %d\n255\n' % (W, H) + im.tobytes())
    if not F:   # la del teléfono, a la mitad: en el hilo manda el punto con agua, que promediado se vuelve pedregal; y cada cuadro es del río o es agua quieta, sin medias tintas
        m = im.reshape(H // 2, 2, W // 2, 2, 3).astype(float); v = m.mean((1, 3)); hay = lambda z: z.reshape(H // 2, 2, W // 2, 2).any((1, 3)); rr = hay(en_rio); v[..., 1] = np.where(hay(hilo), m[..., 1].min((1, 3)), v[..., 1]); v[..., 2] = np.where(nd.binary_dilation(rr, v8), np.maximum(v[..., 2], 235), np.where(hay(quieta), 0, v[..., 2]))
        Path(f'{t}/m.ppm').write_bytes(b'P6\n%d %d\n255\n' % (W // 2, H // 2) + np.round(v).astype(np.uint8).tobytes())
    for n, w, cal in ((('ciudad-monte-f', W, 60),) if F else (('ciudad-monte', W, 62), ('ciudad-monte-m', W // 2, 66))): sp.run(['cwebp', '-quiet', '-q', str(cal), '-m', '6', '-sharp_yuv', '-resize', str(w), '0', f"{t}/{'m' if n.endswith('-m') else 'a'}.ppm", '-o', WEB / f'{n}.webp'], check=True); print(n, w, (WEB / f'{n}.webp').stat().st_size // 1024, 'KB')
if F: sys.exit()
for n, x, y, r in (('ladera de la barranca', 7400, 9200, 400), ('Los Colomos', -4476, 3845, 300), ('La Primavera', -22000, 1000, 1000), ('río Santiago', 5900, 9000, 60)):
    j, i = int((Y1 - 2286500 - y) / P), int((672000 + x - X0) / P); k = max(1, r // P); z = np.s_[j - k:j + k, i - k:i + k]; print(n, 'NDVI', ndvi[z].mean().round(2), 'copas', copa[z].mean().round(2), 'luz', luz[z].mean().round(3))
