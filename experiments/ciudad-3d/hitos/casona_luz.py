"""La imagen de la luz de una casona, desde lo horneado (NOMBRE.luz.npz): sol de cielo, sombra del sol, rebote y lámparas en una sola hoja gris.
python3 casona_luz.py NOMBRE [CALIDAD]   la rehace en un segundo, sin Blender (usa cwebp)"""
import os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

def alisa(v, s=.05, n=2):
    # quita el grano del horno sin borrar las orillas: cada punto se promedia solo con los vecinos que se le parecen
    for _ in range(n):
        a = np.zeros_like(v); w = np.zeros_like(v)
        for i in (-2, -1, 0, 1, 2):
            for j in (-2, -1, 0, 1, 2):
                q = np.roll(v, (i, j), (0, 1)); p = np.exp(-((q - v) / s) ** 2 - (i * i + j * j) / 5.); a += q * p; w += p
        v = a / w
    return v

def hoja(F, G, S, N, nm):
    medio = lambda v: (v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2]) / 4
    F, S, G, N = alisa(np.clip(F / 1.25, 0, 1)), alisa(np.clip(S, 0, 1), .16), alisa(np.clip(medio(G), 0, 1)), alisa(np.sqrt(np.clip(medio(N) / nm, 0, 1)), .04)
    return (np.concatenate([F, S, np.concatenate([G, N], 1)], 0) * 255 + .5).astype(np.uint8)

def guarda(h, ruta, calidad):
    with tempfile.NamedTemporaryFile(suffix='.ppm', delete=False) as f: f.write(b'P6\n%d %d\n255\n' % (h.shape[1], h.shape[0]) + np.repeat(h[..., None], 3, 2).tobytes())
    r = subprocess.run(['/opt/homebrew/bin/cwebp', '-quiet', '-q', str(calidad), '-m', '6', f.name, '-o', str(ruta)]); os.unlink(f.name); assert not r.returncode, 'cwebp falló'
    print(ruta.name, h.shape[1], 'x', h.shape[0], ruta.stat().st_size // 1024, 'KB')

if __name__ == '__main__':
    d = np.load(Path.home() / f'Movies/agua-gdl/ciudad-3d/casonas/{sys.argv[1]}.luz.npz')
    guarda(hoja(*(d[k].astype(np.float32) for k in 'FGSN'), float(d['nm'])), Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).resolve().parents[3] / f'web/capas-3d/casonas/{sys.argv[1]}.webp', float(sys.argv[2]) if len(sys.argv) > 2 else 60)
