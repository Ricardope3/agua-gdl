"""El vuelo del canal (Día 11, toma 2): 17 s, 30 cuadros por segundo, 1080 × 1920.
Uso: python3 vuelo.py CARPETA SALIDA [--plan]   (CARPETA: la de preparar.sh; --plan solo calcula y revisa)
Deja SALIDA/canal-vuelo.mp4 (con textos) y SALIDA/canal-vuelo-sin-texto.mp4. Si se corta, al repetirlo sigue donde iba."""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
from capas import utm
from lugares import LUGARES
AQUI = Path(__file__).resolve().parent; D = Path(sys.argv[1]); SAL = Path(sys.argv[2]).expanduser(); FPS, DUR = 30, 17.; N = int(FPS * DUR)
C = json.load(open(D / 'canal.json')); canal = np.array([utm(*p) for p in C]); km = np.r_[0, np.cumsum(np.hypot(*np.diff(canal, axis=0).T))] / 1000; L = km[-1]
suave = lambda a, b, x: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(np.clip((x - a) / (b - a), 0, 1))
k = np.linspace(0, L, 1100); fino = np.stack([np.interp(k, km, canal[:, i]) for i in (0, 1)], 1)
g = np.exp(-(np.arange(-300, 301) * L / 1100) ** 2 / (2 * 5. ** 2)); g /= g.sum()
liso = np.stack([np.convolve(np.pad(fino[:, i], 300, mode='edge'), g, 'valid') for i in (0, 1)], 1)
FIN, LEJOS, ALTO = np.array([690900., 2256600.]), np.array([15600., -32600., 42320.]), 1560 * 3
def camara(t):
    a = L * suave(1.6, 9.8, t); s = np.exp(np.log(.3) * (1 - suave(1.2, 10.2, t))); w = suave(5.5, 10.2, t)
    p = np.array([np.interp(a, k, liso[:, i]) for i in (0, 1)]) + np.array([4300, -9400]) * s
    p = p * (1 - w) + FIN * w; o = LEJOS * s * (1 - .035 * suave(10.2, DUR + 3, t) * 1)
    return a, np.r_[p + o[:2], ALTO + o[2]], p, np.linalg.norm(o)
PUNTOS = [tuple(canal[0]), LUGARES['Presa La Calera'], tuple(canal[-1]), LUGARES['Guadalajara']]
PROG, FUENTE = D / 'pinta', AQUI / 'pinta.c'
if not PROG.exists() or PROG.stat().st_mtime < FUENTE.stat().st_mtime: subprocess.run(['cc', '-O3', '-ffast-math', '-o', str(PROG), str(FUENTE), '-lpthread'], check=True)
def pinta(i, sal, s=2, w=1080, h=1920, **env):
    t = i / FPS; a, c, p, d = camara(t); gris = suave(10.6, 11.8, t)
    r = subprocess.run([str(PROG), str(D), str(sal), '1', *(f'{v:.2f}' for v in c), f'{p[0]:.2f}', f'{p[1]:.2f}', '1560', '46', '3', f'{d:.0f}', '5', '285', '30', str(s), str(w), str(h)],
        input='\n'.join('%.1f %.1f 0' % q for q in PUNTOS + [tuple(np.interp(a, km, canal[:, i]) for i in (0, 1))]) + '\n', text=True, capture_output=True, check=True, timeout=60, env={**os.environ, 'AVANCE': f'{a if t > 1.6 else 0:.3f}', 'GRIS': f'{gris:.3f}', 'TEMBLOR': '0', **env})
    return a, [tuple(map(float, l.split())) for l in r.stdout.splitlines()]
if __name__ == '__main__':
    datos = []
    if '--plan' in sys.argv:
        for i in range(0, N, 15):
            a, q = pinta(i, D / 'plan.ppm', 1, 108, 192); datos.append((i / FPS, a, q)); print('%4.1f s %5.1f km ' % (i / FPS, a), '  '.join('%5.0f,%5.0f%s' % (x * 10, y * 10, '*' if tapa else '') for x, y, _, tapa in q))
        sys.exit()
    SAL.mkdir(parents=True, exist_ok=True); F = D / 'vuelo'; F.mkdir(exist_ok=True)
    for i in range(N):
        j, z = F / f'{i:04d}.json', F / f'{i:04d}.ppm'
        if not (j.exists() and z.exists()):
            a, q = pinta(i, z); j.write_text(json.dumps({'t': i / FPS, 'km': a, 'p': q}))
        if i % 60 == 0: print('cuadro', i, 'de', N, flush=True)
    (F / 'cuadros.json').write_text(json.dumps([json.loads((F / f'{i:04d}.json').read_text()) for i in range(N)]))
    subprocess.run(['node', str(AQUI / 'textos.mjs'), str(F)], check=True, timeout=600)
    base = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', str(F / '%04d.ppm')]
    fin = ['-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart']
    subprocess.run(base + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv'] + fin + [str(SAL / 'canal-vuelo-sin-texto.mp4')], check=True, timeout=300, stdin=subprocess.DEVNULL)
    subprocess.run(base + ['-framerate', '30', '-i', str(F / 't%04d.png'), '-filter_complex', '[0][1]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv'] + fin + [str(SAL / 'canal-vuelo.mp4')], check=True, timeout=300, stdin=subprocess.DEVNULL)
    print('listo')
