"""El relieve de /guadalajara-3d con el terreno de INEGI a 5 m, y el de 30 m donde no hay.  python3 terreno.py [--baja] [HOJAS] [MAPA] [SALIDA]
El de 30 m (Continuo de Elevaciones Mexicano 3.0) trae lomas redondas de 30 a 50 m en plena ciudad plana; el de 5 m, el Continuo 4.0 y Copernicus no las tienen.
HOJAS: carpeta con las hojas *_mt.bil y *_mt.hdr (modelo digital de elevación tipo terreno con 5 m de resolución: sin casas ni árboles). Con --baja las pide a INEGI: 80 hojas, 394 MB, dos minutos.
MAPA: la carpeta de mapa-pintado; no la cambia. SALIDA: la carpeta que lee hornea.py: ligas a todo lo de MAPA, y su propio alturas.f32.
Las hojas se enciman 160 m y ahí se pasa de una a otra poco a poco; donde se acaban, se pasa al de 30 m en ORILLA metros. Un cuarto de minuto."""
import io, json, math, re, sys, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ORILLA, H, W, X0, Y1 = 600, 3800, 2800, 636000, 2326000   # la malla de mapa-pintado: 30 m, en UTM 13N
CAJA = np.s_[760:2372, 298:1936]   # la ciudad, la de alturas.gz
def suave(k): k = np.clip(k, 0, 1); return k * k * (3 - 2 * k)

def baja(hojas):
    """Las hojas de 1:10 000 que tocan la ciudad, de la página de INEGI (Continuo de Elevaciones, pestaña «Relieve»). De cada zip sólo salen las alturas y sus metadatos."""
    U = 'https://www.inegi.org.mx/app/geo2/elevacionesmex/'; hojas.mkdir(parents=True, exist_ok=True)
    def pide(u, **d): return urllib.request.urlopen(urllib.request.Request(u, data=urllib.parse.urlencode(d).encode() if d else None, headers={'User-Agent': 'mapa-gdl/1.0'}), timeout=90).read()
    gra = lambda q: (math.degrees(q['x'] / 6378137), math.degrees(2 * math.atan(math.exp(q['y'] / 6378137)) - math.pi / 2)); L = [q['cve'] for q in json.loads(pide(U + 'getFormato10k.do', res='5', mod='T')) if -103.652 < gra(q)[0] < -103.098 and 20.357 < gra(q)[1] < 20.856]
    def una(c):
        if (hojas / f'{c.lower()}_mt.bil').exists(): return
        q = next(k for k in json.loads(pide(U + 'getF10KDescarga.do', res='5', mod='T', cve=c)) if k['mod'] == 'T' and k['res'] == '5')
        with zipfile.ZipFile(io.BytesIO(pide(q['url_descarga'] + '_b.zip'))) as z:
            for n in z.namelist(): b = re.split(r'[\\/]', n)[-1]; re.fullmatch(r'f13d\d\d[a-f]\d_mt\.(bil|hdr|prj|txt)', b) and (hojas / b).write_bytes(z.read(n))
    with ThreadPoolExecutor(3) as e: list(e.map(una, L))
    print(len(L), 'hojas en', hojas)

def fino(hojas):
    """Las hojas en la malla de 30 m: alturas, y qué parte de cada celda tiene dato. Cada dato pesa según qué tan lejos está de la orilla de su hoja."""
    b = sorted(Path(hojas).expanduser().rglob('*_mt.hdr')); s, p, n = np.zeros(H * W), np.zeros(H * W), np.zeros(H * W)
    if not b: sys.exit(f'No hay hojas *_mt.hdr en {hojas}')
    for h in b:
        k = {a[0].upper(): a[1] for a in (l.split() for l in h.read_text('latin1').splitlines()) if len(a) > 1}; w, m = int(k['NCOLS']), int(k['NROWS']); assert float(k['XDIM']) == 5, h
        z = np.fromfile(h.with_suffix('.bil'), '<f4').reshape(m, w); v = (z > 0) & (z < 6000); d = nd.distance_transform_edt(np.pad(v, 1))[1:-1, 1:-1]
        i, j = ((float(k['ULXMAP']) + 5 * np.arange(w) - X0) // 30).astype(int), ((Y1 - float(k['ULYMAP']) + 5 * np.arange(m)) // 30).astype(int); v &= ((j >= 0) & (j < H))[:, None] & ((i >= 0) & (i < W)); q = (j[:, None] * W + i)[v]
        s += np.bincount(q, d[v] * z[v], H * W); p += np.bincount(q, d[v], H * W); n += np.bincount(q, minlength=H * W)
    print(len(b), 'hojas'); return np.divide(s, p, out=np.zeros(H * W), where=p > 0).reshape(H, W), np.minimum(n / 36, 1).reshape(H, W)

def junta(viejo, z, n):
    z = np.where(n > .5, z, viejo); d = nd.distance_transform_edt(np.pad(n > .5, 1))[1:-1, 1:-1] * 30; z = viejo + suave((d - 30) / ORILLA) * (z - viejo)
    # suavizado a 30 m, menos en las laderas de 40 a 60 % de pendiente en adelante: a las calles se les quitan los brincos de una celda a otra, y el archivo pesa menos
    l = nd.gaussian_filter(z, 1); q = np.clip((np.hypot(*np.gradient(nd.gaussian_filter(z, 1.5))) / 30 - .4) / .2, 0, 1); return np.where(d > 0, l + q * (z - l), viejo)
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--baja']; hojas, mapa, sal = (Path(x).expanduser() for x in a + ['~/Movies/agua-gdl/ciudad-3d/relieve-5m/hojas', '~/Movies/agua-gdl/mapa-pintado', '~/Movies/agua-gdl/ciudad-3d/mapa-5m'][len(a):])
    if '--baja' in sys.argv: baja(hojas)
    viejo = np.fromfile(mapa / 'alturas.f32', np.float32).reshape(H, W).astype(float); z, n = fino(hojas); r = junta(viejo, z, n); sal.mkdir(parents=True, exist_ok=True)
    for f in mapa.iterdir():
        if f.name != 'alturas.f32' and not (sal / f.name).is_symlink(): (sal / f.name).symlink_to(f)
    r.astype(np.float32).tofile(sal / 'alturas.f32'); f = lambda m: m[CAJA].sum() * 9e-4
    print(f'en la caja de la ciudad, {f(n > .5):.0f} de {f(n >= 0):.0f} km2 con dato fino; cambian más de 5 m {f(abs(r - viejo) > 5):.0f} km2, más de 15 m {f(abs(r - viejo) > 15):.0f}')
