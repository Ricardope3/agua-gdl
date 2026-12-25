"""Hornea web/ciudad/ para /guadalajara-3d: edificios, suelo, relieve e índice.  python3 hornea.py [TRABAJO] [MAPA]
Todo sale de las capas de ~/Movies/agua-gdl/mapa-pintado (../animacion/terreno-pintado/README.md), con el relieve a 5 m que terreno.py deja en ciudad-3d/mapa-5m. No baja nada. Unos 7 minutos.
Trabaja aparte y cambia web/ciudad/ hasta el final, cuando todo salió bien.
Con --casas repite solo las calles, los edificios y los árboles, y deja el suelo pintado y el relieve como estaban: para un cambio de losas.c, recorta.h o jardines.txt. Minuto y medio."""
import gzip, hashlib, json, os, shutil, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
K = Path(__file__).resolve().parent; REPO = K.parents[1]; sys.path[:0] = [str(K.parent / 'animacion/terreno-pintado'), str(K / 'hitos')]
from lugares import LUGARES
from sitios import DESNIVELES, PARCHES, PLANOS, QUITA, SUELOS
import calles, empaca
SOLO = '--casas' in sys.argv; a = [x for x in sys.argv[1:] if x != '--casas']; T = Path(a[0] if a else '~/Movies/agua-gdl/ciudad-3d').expanduser(); M = Path(a[1] if len(a) > 1 else '~/Movies/agua-gdl/ciudad-3d/mapa-5m').expanduser()
FIN, W = REPO / 'web/ciudad', T / 'ciudad-nueva'; OX, OY = 672000, 2286500   # el origen del visor, en UTM 13N
(T / 'quita.txt').write_text(''.join(f'{len(q)} ' + ' '.join(f'{x + OX:.2f} {y + OY:.2f}' for x, y in q) + '\n' for q in QUITA)); os.environ['QUITA'] = str(T / 'quita.txt')
# faltan.txt: los edificios que OpenStreetMap no trae, medidos en el satélite
def falta(l): p, c = l.split('calle'); a, *p = p.replace('(', ' ').replace(')', ' ').split(); p = [tuple(map(float, q.split(','))) for q in p]; c = c.split(); assert len(p) == len(c), l; return f'{float(a)} {len(p)} ' + ' '.join(f'{x + OX:.2f} {y + OY:.2f}' for x, y in p) + ' ' + ' '.join(c) + '\n'
(T / 'pon.txt').write_text(''.join(falta(l) for l in (K / 'faltan.txt').read_text().splitlines() if l.strip() and l[0] != '#'))
def corre(*c): sp.run([str(x) for x in c], check=True)
# GEOS recorta las casas contra la calle: el que trae Postgres.app o el de Homebrew; GEOS=/carpeta si está en otra parte
GEOS = next((g for g in map(Path, (os.environ.get('GEOS', ''), '/Applications/Postgres.app/Contents/Versions/latest', '/opt/homebrew', '/usr/local', '/usr')) if (g / 'include/geos_c.h').exists()), None)
if not GEOS: sys.exit('Falta GEOS (geos_c.h): viene con Postgres.app o con Homebrew. Si está en otra carpeta: GEOS=/carpeta python3 hornea.py')
for d in ('bin', 'suelo'): shutil.rmtree(T / d, ignore_errors=True); (T / d).mkdir(parents=True)
corre('cc', '-O3', '-w', f'-I{GEOS}/include', '-o', T / 'losas', K / 'losas.c', f'-L{GEOS}/lib', '-lgeos_c', f'-Wl,-rpath,{GEOS}/lib', '-lm'); corre('cc', '-O3', '-w', '-ffast-math', '-DCIUDAD', '-o', T / 'suelo.x', K / 'suelo.c', '-lpthread')
eb = T / 'edificios.bin'
if SOLO: shutil.rmtree(W, ignore_errors=True); shutil.copytree(FIN, W)
elif not eb.exists() or eb.stat().st_mtime < max(f.stat().st_mtime for f in (M / 'ciudad/edif.parquet', K / 'formas.py')): corre(sys.executable, K / 'formas.py', M / 'ciudad', T)
if not SOLO: corre(sys.executable, '-W', 'ignore', K / 'vias.py', T); shutil.rmtree(W, ignore_errors=True); W.mkdir()
trazos = calles.main(M / 'ciudad', W, T / 'trazos.bin')
# los edificios que Google ve y ningún mapa trae. libres.txt: donde ya hay algo hecho aparte (los contornos de ctx.libres en el visor)
(T / 'libres.txt').write_text(''.join(f'{len(p)} ' + ' '.join(f'{x + OX:.1f} {y + OY:.1f}' for x, y in p) + '\n' for p in ([tuple(map(float, q.split(','))) for q in l.split()] for l in (K / 'libres.txt').read_text().splitlines() if l.strip() and l[0] != '#')))
if not SOLO: corre(sys.executable, K / 'sincontorno.py', T, M)
os.environ['SINCONTORNO'] = str(T / 'sincontorno.bin')
corre(T / 'losas', M / 'ciudad', T, T / 'bin')
losas = [tuple(map(int, l.split())) for l in open(T / 'lista.txt')]
# el suelo va en pares: color y luz (suelo.c). En las losas, uno sobre otro en la misma imagen; de lejos, en dos, con la luz a la mitad
def webp(sal, q, *ppm, f='null'): t = T / f'suelo/{sal.stem}-w.ppm'; corre('ffmpeg', '-v', 'error', '-y', *[x for r in ppm for x in ('-i', r)], '-filter_complex', f, t); corre('cwebp', '-quiet', '-q', q, '-m', 6, '-sharp_yuv', t, '-o', sal); t.unlink()
def suelo(n, *a): c, l = T / f'suelo/{n}-c.ppm', T / f'suelo/{n}-l.ppm'; corre(T / 'suelo.x', M, c, l, *a); return c, l
finas = [l for l in losas if l[2] >= 150]
for i, j, n, _ in losas: (W / f'e{i}-{j}.gz').write_bytes(gzip.compress((T / f'bin/{i}-{j}.bin').read_bytes(), 9, mtime=0))
def termina(): shutil.rmtree(FIN, ignore_errors=True); shutil.move(W, FIN); print(len(losas), 'losas,', sum(l[2] for l in losas), 'edificios,', round(sum(f.stat().st_size for f in FIN.iterdir()) / 1e6, 1), 'MB en', FIN)
con = {l[:2] for l in losas}
def renglones(): return [[i, j, n, int(n >= 150), int((i, j) in trazos)] for i, j, n, _ in losas] + [[i, j, 0, 0, 1] for i, j in sorted(trazos - con)]
def version(): return hashlib.sha1(b''.join(f.read_bytes() for f in sorted(W.iterdir()) if f.name != 'indice.json')).hexdigest()[:8]
if SOLO:
    v = json.load(open(W / 'indice.json')); de = {(r[0], r[1]): r for r in v['losas']}
    if any(de.get(l[:2], [0] * 5)[3] != int(l[2] >= 150) for l in losas): sys.exit('Cambió qué losas llevan suelo propio: hay que hornear todo')
    v.update(version=version(), edificios=sum(l[2] for l in losas), arboles=sum(l[3] for l in losas), losas=renglones())
    json.dump(v, open(W / 'indice.json', 'w'), ensure_ascii=False, separators=(',', ':')); termina(); sys.exit()
def fina(l): i, j = l[:2]; c = suelo(f'{i}-{j}', 645000 + i * 2000, 2303000 - j * 2000, 2000 / 512, 512, 512, 3, 0); webp(W / f's{i}-{j}.webp', 30, *c, f='vstack'); [x.unlink() for x in c]
with ThreadPoolExecutor(3) as ex: list(ex.map(fina, finas))
for n, a, q in (('base', (645000, 2303000, 49000 / 4096, 4096, 4013, 3, 1), 45), ('fuera', (636000, 2326000, 60, 1400, 1900, 5, 1), 60)): c, l = suelo(n, *a); webp(W / f'{n}.webp', q, c); webp(W / f'{n}-l.webp', 45, l, f='scale=iw/2:-1:flags=area')
# relieve: dos mallas de alturas en decímetros, y qué tan construido está, para las luces de noche
z = np.fromfile(M / 'alturas.f32', np.float32).reshape(3800, 2800)
den, fue = np.round(z[760:2372, 298:1936]), np.round(z[2::4, 2::4])   # a metros enteros: con decímetros, alturas.gz pesa casi el triple y no se nota
# bajo cada monumento y su plaza el terreno es un plano, con la pendiente de PLANOS y a la altura que mejor le queda, y se une al de alrededor en unos 130 m
J, I = np.mgrid[:den.shape[0], :den.shape[1]]; PX, PY = 636000 + 298.5 * 30 - OX + 30. * I, 2326000 - 760.5 * 30 - OY - 30. * J
for n, (cx, cy, l, w, g) in SUELOS.items():
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); dx, dy = PX - cx, PY - cy; u, v = np.abs(dx * c + dy * s) - l / 2, np.abs(dy * c - dx * s) - w / 2; d = np.hypot(np.maximum(u, 0), np.maximum(v, 0)); d0 = d < 20
    p = PLANOS[n]; p = p if len(p) > 2 else (*p, (den - p[0] * dx - p[1] * dy)[d0].mean()); k = np.clip((175 - d) / 130, 0, 1); k = k * k * (3 - 2 * k); den += (k * (p[0] * dx + p[1] * dy + p[2] - den)).astype(np.float32)
for cx, cy, l, w, g, baja, orilla in DESNIVELES:
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); dx, dy = PX - cx, PY - cy; k = np.clip(1 - np.hypot(np.maximum(np.abs(dx * c + dy * s) - l / 2, 0), np.maximum(np.abs(dy * c - dx * s) - w / 2, 0)) / orilla, 0, 1); den -= (baja * k * k * (3 - 2 * k)).astype(np.float32)
for i, j, k in sum(json.loads((K / 'desnivel/camas.json').read_text()).values(), []): den[j, i] += k / 10   # las calles de ladera, parejas a lo ancho (desnivel/cama.py)
for i, j, k in json.loads((K / 'desnivel/cauces.json').read_text()): den[j, i] += k / 10   # el cauce de los ríos con agua todo el año, río abajo y al fondo (desnivel/cauces.py)
c = np.fromfile(M / 'ciudad/construido.f32', np.float32).reshape(1600, 1633)[:, :1632].reshape(400, 4, 408, 4).mean((1, 3)); c = (np.clip(c / .5, 0, 1) * 255).astype(np.uint8)
empaca.alturas(W, np.round(den * 10), np.round(fue * 10), c); empaca.fotos(W)
# LUGARES pone estos nombres donde caben en los cuadros pintados; aquí se vuela a ellos, así que van en su sitio (OpenStreetMap, 22 dic 2026):
# la Catedral, la basílica de Zapopan, el jardín Hidalgo de Tlaquepaque, el santuario del Sagrado Corazón de Tonalá, el centro comercial Andares y el puente de Arcediano
SITIOS = {'Guadalajara': (672182, 2287293), 'Zapopan': (667406, 2292138), 'Tlaquepaque': (675886, 2283184), 'Tonalá': (683081, 2281554), 'Andares': (665415, 2290922), 'Barranca de Huentitán': (677546, 2294462)}
lug = {k: [x - OX, y - OY] for k, (x, y) in {**LUGARES, **SITIOS}.items()}
json.dump(dict(version=version(), origen=[OX, OY], edificios=sum(l[2] for l in losas), arboles=sum(l[3] for l in losas),
    denso=dict(w=den.shape[1], h=den.shape[0], x=636000 + 298.5 * 30 - OX, y=2326000 - 760.5 * 30 - OY, c=30),
    fuera=dict(w=fue.shape[1], h=fue.shape[0], x=636000 + 2.5 * 30 - OX, y=2326000 - 2.5 * 30 - OY, c=120),
    losas=renglones(), lugares=lug), open(W / 'indice.json', 'w'), ensure_ascii=False, separators=(',', ':'))
termina()
