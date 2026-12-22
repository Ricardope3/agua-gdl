"""Hornea web/ciudad/ para /guadalajara-3d: edificios, suelo, relieve e índice.  python3 hornea.py [TRABAJO] [MAPA]
Todo sale de las capas de ~/Movies/agua-gdl/mapa-pintado (../animacion/terreno-pintado/README.md). No baja nada. Unos 3 minutos."""
import gzip, hashlib, json, os, shutil, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
K = Path(__file__).resolve().parent; REPO = K.parents[1]; sys.path[:0] = [str(K.parent / 'animacion/terreno-pintado'), str(K / 'hitos')]
from lugares import LUGARES
from sitios import PARCHES, QUITA
a = sys.argv[1:]; T = Path(a[0] if a else '~/Movies/agua-gdl/ciudad-3d').expanduser(); M = Path(a[1] if len(a) > 1 else '~/Movies/agua-gdl/mapa-pintado').expanduser()
W = REPO / 'web/ciudad'; OX, OY = 672000, 2286500   # el origen del visor, en UTM 13N
(T / 'quita.txt').write_text(''.join(f'{len(q)} ' + ' '.join(f'{x + OX:.2f} {y + OY:.2f}' for x, y in q) + '\n' for q in QUITA)); os.environ['QUITA'] = str(T / 'quita.txt')
def corre(*c): sp.run([str(x) for x in c], check=True)
for d in ('bin', 'suelo'): shutil.rmtree(T / d, ignore_errors=True); (T / d).mkdir(parents=True)
corre('cc', '-O3', '-w', '-o', T / 'losas', K / 'losas.c', '-lm'); corre('cc', '-O3', '-w', '-ffast-math', '-DCIUDAD', '-o', T / 'suelo.x', K / 'suelo.c', '-lpthread')
if not (T / 'edificios.bin').exists(): corre(sys.executable, K / 'formas.py', M / 'ciudad', T)
corre(T / 'losas', M / 'ciudad', T, T / 'bin')
shutil.rmtree(W, ignore_errors=True); W.mkdir()
losas = [tuple(map(int, l.split())) for l in open(T / 'lista.txt')]
def jpg(ppm, sal, q): corre('ffmpeg', '-v', 'error', '-y', '-i', ppm, '-q:v', q, '-pix_fmt', 'yuvj420p', sal); ppm.unlink()
for i, j, n, _ in losas:
    (W / f'e{i}-{j}.gz').write_bytes(gzip.compress((T / f'bin/{i}-{j}.bin').read_bytes(), 9, mtime=0))
    if n >= 150: corre(T / 'suelo.x', M, T / f'suelo/{i}-{j}.ppm', 645000 + i * 2000, 2303000 - j * 2000, 2000 / 512, 512, 512, 3)
with ThreadPoolExecutor(8) as ex: list(ex.map(lambda l: jpg(T / f'suelo/{l[0]}-{l[1]}.ppm', W / f's{l[0]}-{l[1]}.jpg', 7), [l for l in losas if l[2] >= 150]))
corre(T / 'suelo.x', M, T / 'base.ppm', 645000, 2303000, 49000 / 4096, 4096, 4013, 3); jpg(T / 'base.ppm', W / 'base.jpg', 5)
corre(T / 'suelo.x', M, T / 'fuera.ppm', 636000, 2326000, 60, 1400, 1900, 5); jpg(T / 'fuera.ppm', W / 'fuera.jpg', 4)
# relieve: dos mallas de alturas en decímetros, como diferencias por renglón; y qué tan construido está, para las luces de noche
z = np.fromfile(M / 'alturas.f32', np.float32).reshape(3800, 2800)
def dif(m): m = np.round(m * 10).astype(np.uint16); d = m.copy(); d[:, 1:] = m[:, 1:] - m[:, :-1]; d[1:, 0] = m[1:, 0] - m[:-1, 0]; b = d.astype('<u2').tobytes(); return b[::2] + b[1::2]   # bytes bajos y luego altos
den, fue = z[760:2372, 298:1936].copy(), z[2::4, 2::4]
# bajo cada monumento y su plaza el terreno es un plano, el que mejor le queda, y se une al de alrededor en unos 130 m
J, I = np.mgrid[:den.shape[0], :den.shape[1]]; PX, PY = 636000 + 298.5 * 30 - OX + 30. * I, 2326000 - 760.5 * 30 - OY - 30. * J
for cx, cy, l, w, g in PARCHES.values():
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); dx, dy = PX - cx, PY - cy; u, v = np.abs(dx * c + dy * s) - l / 2, np.abs(dy * c - dx * s) - w / 2; d = np.hypot(np.maximum(u, 0), np.maximum(v, 0)); d0 = d < 20
    p = np.linalg.lstsq(np.stack([dx[d0], dy[d0], np.ones(d0.sum())], 1), den[d0], rcond=None)[0]; k = np.clip((175 - d) / 130, 0, 1); k = k * k * (3 - 2 * k); den += (k * (p[0] * dx + p[1] * dy + p[2] - den)).astype(np.float32)
c = np.fromfile(M / 'ciudad/construido.f32', np.float32).reshape(1600, 1633)[:, :1632].reshape(400, 4, 408, 4).mean((1, 3)); c = (np.clip(c / .5, 0, 1) * 255).astype(np.uint8)
(W / 'relieve.gz').write_bytes(gzip.compress(dif(den) + dif(fue) + c.tobytes(), 9, mtime=0))
# LUGARES pone estos nombres donde caben en los cuadros pintados; aquí se vuela a ellos, así que van en su sitio (OpenStreetMap, 22 dic 2026):
# la Catedral, la basílica de Zapopan, el jardín Hidalgo de Tlaquepaque, el santuario del Sagrado Corazón de Tonalá, el centro comercial Andares y el puente de Arcediano
SITIOS = {'Guadalajara': (672182, 2287293), 'Zapopan': (667406, 2292138), 'Tlaquepaque': (675886, 2283184), 'Tonalá': (683081, 2281554), 'Andares': (665415, 2290922), 'Barranca de Huentitán': (677546, 2294462)}
lug = {k: [x - OX, y - OY] for k, (x, y) in {**LUGARES, **SITIOS}.items()}
json.dump(dict(version=hashlib.sha1(b''.join(f.read_bytes() for f in sorted(W.iterdir()) if f.name != 'indice.json')).hexdigest()[:8], origen=[OX, OY], edificios=sum(l[2] for l in losas), arboles=sum(l[3] for l in losas),
    denso=dict(w=den.shape[1], h=den.shape[0], x=636000 + 298.5 * 30 - OX, y=2326000 - 760.5 * 30 - OY, c=30),
    fuera=dict(w=fue.shape[1], h=fue.shape[0], x=636000 + 2.5 * 30 - OX, y=2326000 - 2.5 * 30 - OY, c=120),
    losas=[[i, j, n, int(n >= 150)] for i, j, n, _ in losas], lugares=lug), open(W / 'indice.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(losas), 'losas,', sum(l[2] for l in losas), 'edificios,', round(sum(f.stat().st_size for f in W.iterdir()) / 1e6, 1), 'MB en', W)
