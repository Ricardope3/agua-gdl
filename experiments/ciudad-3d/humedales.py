"""Qué parte de cada presa es agua abierta y qué parte plantas, para que /guadalajara-3d no pinte un lago donde hay un humedal.
  python3 experiments/ciudad-3d/humedales.py [CARPETA]     (CARPETA: experiments/satelite/el-salto con su cache/; sin ella, la de ~/agua-gdl)
Lee las imágenes de Sentinel-2 que ya bajó ese estudio (no baja nada), del 8 de octubre al 17 de noviembre de 2026, y escribe web/ciudad-humedales.webp:
una franja por presa, 10 m por punto; rojo, cuánto es agua abierta (0) o no (1); verde, qué tan seco (NDVI; junto al agua no, que ahí el punto mezcla las dos); azul, qué tan claro. Imprime las hectáreas de la leyenda
y los rectángulos que lleva el sombreador (HUMEDAL en guadalajara-3d.js). Agua: banda 11 menor a 0.10 y sin NDVI mayor a 0.4 en la mitad de las fechas o más. Plantas: NDVI mediano mayor a 0.4."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
E = Path(sys.argv[1] if len(sys.argv) > 1 else '~/agua-gdl/experiments/satelite/el-salto').expanduser(); sys.path.insert(0, str(E)); import cambios as c
DESDE, HASTA, OX, OY = '2026-10-08', '2026-11-17', 672000, 2286500; WEB = Path(__file__).resolve().parents[2] / 'web'
def dentro(p, X, Y):
    d = np.zeros(X.shape, bool)
    for (a, b), (e, f) in zip(p, p[1:] + p[:1]):
        if b != f: d ^= ((b > Y) != (f > Y)) & (X < (e - a) * (Y - b) / (f - b) + a)
    return d
def suave(q, n=1):
    for _ in range(n): z = np.pad(q, 1, 'edge'); q = (z[1:-1, 1:-1] * 4 + (z[:-2, 1:-1] + z[2:, 1:-1] + z[1:-1, :-2] + z[1:-1, 2:]) * 2 + z[:-2, :-2] + z[:-2, 2:] + z[2:, :-2] + z[2:, 2:]) / 16
    return q
def presa(area, nombre):
    esta = lambda e: all((Path(c.CACHE) / area / e['id'] / f'{b}.pnm').exists() for b in c.BANDAS + ['SCL'])
    F = c.despejadas([e for e in c.escenas() if DESDE <= e['fecha'][:10] <= HASTA and esta(e)], area); N, A, C = [], [], []
    for e, scl in F:
        r = c.leer(e, area); m = np.isin(scl, c.MALAS); n = (r['B08'] - r['B04']) / (r['B08'] + r['B04']); n[m] = np.nan; w = ((r['B11'] < c.AGUA_B11) & ~(n > .4)).astype(float); w[m] = np.nan; q = np.dstack([r['B04'], r['B03'], r['B02']]); q[m] = np.nan; N.append(n); A.append(w); C.append(q)
    n, a, q = np.nanmedian(N, 0), np.nanmean(A, 0), np.nanmedian(C, 0); x0, y0, x1, y1 = c.AREAS[area][1]; H, W = n.shape; X, Y = np.meshgrid(x0 + 5 + 10 * np.arange(W), y1 - 5 - 10 * np.arange(H)); D = np.zeros((H, W), bool)
    g = json.load(open(os.path.join(c.AQUI, c.CONTORNOS[area])))['features'][0]['geometry']; ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for an in [r for p in ps for r in p]:
        t = subprocess.run([c.gdal('gdaltransform'), '-s_srs', 'EPSG:4326', '-t_srs', 'EPSG:32613', '-output_xy'], input='\n'.join(f'{p[0]} {p[1]}' for p in an), capture_output=True, text=True, check=True).stdout; D ^= dentro([tuple(map(float, l.split()[:2])) for l in t.splitlines()], X, Y)
    k = np.where(a >= .5, 1, np.where(n > .4, 2, 3)); ha = lambda m: round(float((D & m).sum()) * .01, 1)
    print(nombre, len(F), 'fechas', F[0][0]['fecha'][:10], 'a', F[-1][0]['fecha'][:10], '· contorno', ha(D), 'ha · agua abierta', ha(k == 1), '· plantas', ha(k == 2), '· ni una ni otra', ha(k == 3))
    for i, s in ((1, 'agua'), (2, 'plantas'), (3, 'otro')): print('   color', s, (np.median(q[D & (k == i)], 0) / .2).round(2))
    lu = q[..., 0] * .3 + q[..., 1] * .59 + q[..., 2] * .11; p5, p95 = np.percentile(lu[D & (k == 2)], [4, 96]); j, i = np.where(D); j0, j1, i0, i1 = max(j.min() - 20, 0), min(j.max() + 21, H), max(i.min() - 20, 0), min(i.max() + 21, W)
    im = np.dstack([1 - suave(a), np.clip((.72 - suave(n)) / .42, 0, 1) * (1 - np.clip(suave(a, 4) * 5, 0, 1)), np.clip((lu - p5) / (p95 - p5), 0, 1)])[j0:j1, i0:i1]; return im, (x0 + 10 * i0 - OX, y1 - 10 * j0 - OY, 10 * (i1 - i0), 10 * (j1 - j0))
def campo(area):
    """El suelo de alrededor, en la misma ventana y fechas: rojo, NDVI (0 a 0.8); verde, qué tan claro; azul, qué tan rojizo. La mediana de las seis fechas."""
    F = c.despejadas([e for e in c.escenas() if DESDE <= e['fecha'][:10] <= HASTA and all((Path(c.CACHE) / area / e['id'] / f'{b}.pnm').exists() for b in c.BANDAS + ['SCL'])], area); L = []
    for e, scl in F: r = c.leer(e, area); q = np.dstack([(r['B08'] - r['B04']) / (r['B08'] + r['B04']), r['B04'] * .3 + r['B03'] * .59 + r['B02'] * .11, r['B04'] / r['B03']]); q[np.isin(scl, c.MALAS)] = np.nan; L.append(q)
    q = np.nanmedian(L, 0); x0, y0, x1, y1 = c.AREAS[area][1]; print('Campo', len(F), 'fechas', [np.nanpercentile(q[..., k], [5, 25, 50, 75, 95]).round(3).tolist() for k in range(3)])
    return np.dstack([np.clip(q[..., 0] / .8, 0, 1), np.clip((q[..., 1] - .04) / .12, 0, 1), np.clip((q[..., 2] - .7) / .8, 0, 1)]), (x0 - OX, y1 - OY, x1 - x0, y1 - y0)
P = [presa('ahogado', 'El Ahogado'), presa('lodos', 'Las Pintas'), campo('ahogado')]; AN = max(p[0].shape[1] for p in P); AL = sum(p[0].shape[0] for p in P); im, y = np.zeros((AL, AN, 3)), 0
for q, (x, yy, w, h) in P:
    b = np.pad(q, ((0, 0), (0, AN - q.shape[1]), (0, 0)), 'edge'); im[y:y + len(q)] = b; print(f'   esquina ({x}, {yy}), {w} x {h} m; en la imagen, renglón {y} de {AL}, ancho {q.shape[1]} de {AN}'); y += len(q)
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / 'h.ppm'; f.write_bytes(b'P6\n%d %d\n255\n' % (AN, AL) + (np.nan_to_num(im) * 255).round().astype(np.uint8).tobytes()); s = WEB / 'ciudad-humedales.webp'
    subprocess.run(['cwebp', '-quiet', '-q', '88', str(f), '-o', str(s)], check=True); print(s, s.stat().st_size // 1024, 'KB')
