"""Limpia la noche horneada de un monumento: b noche NOMBRE…   (en Blender, después de hornear.py y antes de publica.py; una sola vez por horneada, que filtra otra vez lo filtrado; con --solo-baja, nada más baja)
La luz de los focos sale con grano: cada punto junta pocas muestras. Aquí la luz (la noche menos lo que queda del día) se promedia con la de los puntos de junto que tienen el mismo color de día, así que un filo de color o de sombra se respeta.
Después baja la luz de lo que dice APAGA en el módulo del monumento: {material: (cuánta queda, hasta qué altura)}. El visor le sube la noche a lo claro y las jardineras salían de oro."""
import sys, pathlib, numpy as np
T = pathlib.Path.home() / 'Movies/agua-gdl/ciudad-3d/hitos'; K = np.array([1, 4, 6, 4, 1]) / 16.; DIA = np.array([.25, .30, .47], np.float32) * .75
def lee(p): b = open(p, 'rb').read(); c = b.split(b'\n', 3); w, h = map(int, c[1].split()); return np.frombuffer(c[3], np.uint8).reshape(h, w, 3).astype(np.float32) / 255
def corre(a, y, x): return np.roll(a, (y, x), (0, 1))
def limpia(L, D, pasos=(1, 2), sd=.045, sl=1.6):
    """À-trous: en cada pasada el peso baja con la diferencia de color del día (sd) y con lo que se aparta de la luz de alrededor (sl veces el grano)."""
    for n, e in enumerate(pasos):
        l = L.sum(2); m = sum(corre(l, i * e, j * e) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9; v = np.sqrt(np.maximum(sum(corre(l * l, i * e, j * e) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9 - m * m, 0)) + .02; S = np.zeros_like(L); P = np.zeros(L.shape[:2], np.float32)
        for i in range(-2, 3):
            for j in range(-2, 3):
                d = ((corre(D, i * e, j * e) - D) ** 2).sum(2) / (2 * sd * sd); q = (corre(m, i * e, j * e) - m) / (sl * v); w = (K[i + 2] * K[j + 2] * np.exp(-d - .5 * q * q)).astype(np.float32); S += corre(L, i * e, j * e) * w[..., None]; P += w
        L = S / P[..., None]
    return L
def baja(nom, L):
    """Las piezas de APAGA, por el cuadro de su carta en el atlas: se vuelve a armar el modelo, que acomoda igual sus cartas."""
    import importlib, kit
    m = importlib.import_module(nom); A = getattr(m, 'APAGA', {})
    if not A: return 0
    h = kit.Hito(); m.modela(h); r = L.shape[0]; uv = np.array(h.empaca(r)[0]); z = np.array(h.P)[:, 2]; K = np.array(h.K); alto = np.full(len(h.cartas), -1e9); np.maximum.at(alto, K, z); lo, hi = np.full((len(h.cartas), 2), 1e9), np.full((len(h.cartas), 2), -1e9); np.minimum.at(lo, K, uv); np.maximum.at(hi, K, uv); n = 0
    for k, q in {h.K[f[0]]: h.mats[q] for f, q, c in zip(h.F, h.FM, h.FR) if not c}.items():
        if q in A and alto[k] < A[q][1]: (a, b), (c, d) = lo[k] * r, hi[k] * r; L[max(0, int(r - d) - 2):int(r - b) + 3, max(0, int(a) - 2):int(c) + 3] *= A[q][0]; n += 1
    return n
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; solo = '--solo-baja' in a; sys.path.insert(0, str(pathlib.Path(__file__).parent))
    for q in [q for q in a if q[0] != '-']:
        D, N = lee(T / f'{q}.ppm'), lee(T / f'{q}-n.ppm'); L = N - D * DIA; g = lambda a: float(np.abs(a - corre(a, 0, 1)).mean()); R = L if solo else limpia(L, D); print(q, 'grano antes', round(g(L) * 255, 2), 'después', round(g(R) * 255, 2), 'cartas bajadas', baja(q, R)); s = np.clip((R + D * DIA) * 255 + .5, 0, 255).astype(np.uint8); (T / f'{q}-n.ppm').write_bytes(b'P6\n%d %d\n255\n' % s.shape[1::-1] + s.tobytes())
