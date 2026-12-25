#!/usr/bin/python3
"""La música y los sonidos del video. Uso: sonido.py CARPETA (con musica/jarabe-tapatio-mariachi-177304.mp3); deja CARPETA/sonido.wav.
Es un mariachi de verdad, grabado en la calle: el tempo se mueve. GOLPES dice en qué segundo de la grabación cae cada compás del video (2.5 s, seis golpes del jarabe)
y la pista se estira apenas, sin cambiar de tono, para que cada corte caiga en su golpe. Las uniones van donde la pieza cierra una frase o calla."""
import subprocess, sys, json, numpy as np
D, SR, B, DUR = sys.argv[1], 48000, 2.5, 215.0
def lee(f, af='anull'): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', af, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
# la calle: fuera el retumbo, menos soplido y menos caja, un poco más de aire
X = lee(D + '/musica/jarabe-tapatio-mariachi-177304.mp3', 'highpass=f=65,afftdn=nr=7:nf=-38,equalizer=f=320:t=q:w=1:g=-2.5,equalizer=f=2900:t=q:w=1.2:g=-1.5,equalizer=f=95:t=q:w=.9:g=2.5,highshelf=f=7500:g=2.5')[1200:]   # afftdn atrasa 25 ms
N = int(DUR * SR); M = np.zeros((N, 2)); F = np.zeros((N, 2)); rng = np.random.default_rng(7)
def estira(puntos, w=.075, busca=.011):
    """[(segundo del video, segundo de la grabación)...] -> la grabación acomodada a esos puntos (WSOLA: pedazos traslapados, cada uno donde mejor empalma con el anterior)"""
    v, g = map(np.array, zip(*puntos)); n = int(w * SR) // 2 * 2; h = n // 2; b = int(busca * SR); L = int((v[-1] - v[0]) * SR); W = np.hanning(n + 1)[:n, None]; y = np.zeros((L + 2 * n, 2)); mono = X.mean(1); sigue = None
    d = np.gradient(g, v) if len(v) > 2 else np.full(2, (g[1] - g[0]) / (v[1] - v[0]))
    def mapa(t): i = min(max(np.searchsorted(v, t) - 1, 0), len(v) - 2); l = v[i + 1] - v[i]; q = (t - v[i]) / l; return (2*q**3 - 3*q*q + 1) * g[i] + (q**3 - 2*q*q + q) * l * d[i] + (3*q*q - 2*q**3) * g[i + 1] + (q**3 - q*q) * l * d[i + 1]
    for k in range(-h, L + h, h):
        a = int(mapa(v[0] + (k + h) / SR) * SR) - h; a = min(max(a, b), len(X) - n - b - 1)
        if sigue is not None and sigue + n < len(X):
            r = mono[sigue:sigue + n:2]; z = mono[a - b:a + b + n]; q = np.array([r @ z[o:o + n:2] / (np.linalg.norm(z[o:o + n:2]) + 1e-9) for o in range(0, 2 * b, 6)]); a += int(q.argmax()) * 6 - b
        y[k + h:k + h + n] += X[a:a + n] * W; sigue = a + h
    return y[h:h + L]
def pega(y, t, entra=.012, sale=.03):
    k = int(t * SR); y = y[:N - k].copy(); e, s = int(entra * SR), int(sale * SR); y[:e] *= np.linspace(0, 1, e)[:, None] ** .5; y[-s:] *= np.linspace(1, 0, s)[:, None] ** .5; M[k:k + len(y)] += y
# segundo de la grabación en cada compás del video
G1 = [5.89, 8.46, 11.08, 13.70, 16.28, 18.93, 21.52, 24.00, 26.53, 29.09, 31.74, 34.39, 37.01, 39.48, 42.00]   # el llamado de trompetas, el tema y los violines
Q = [42.85, 45.53, 48.17, 50.68, 53.35, 55.83, 58.63, 61.12, 63.88, 66.42]   # la parte quedita
R = [66.42, 69.17, 71.79, 74.45, 77.09, 79.88]                                                                 # entran todos, la fiesta
G2 = [79.88, 82.46, 85.08, 87.66, 90.31, 92.89, 95.47, 98.12, 100.65]                                          # el violín solo, y a los seis compases entran todos
G3 = [95.47, 98.12, 100.65, 103.20, 105.74, 108.27, 110.88, 113.50, 116.09, 118.67]                            # repite los dos compases de todos (la pieza ya los trae dos veces) y sigue hasta el violín quedito
def tramo(c0, G): pega(estira([(c0 * B, G[0])] + [((c0 + k) * B, g) for k, g in enumerate(G) if k] + [((c0 + len(G) - 1) * B + .03, G[-1] + .03)]), c0 * B)
# la pieza va dos veces: la primera se regresa al llamado donde los de todos cierran su cuarta frase; la segunda sigue hasta el final
tramo(0, G1); tramo(14, Q[:-1] + R); tramo(28, G3[:-1]); tramo(36, G1); tramo(50, Q[:-1] + R); tramo(64, G2); tramo(72, G3)
pega(estira([(81 * B, 123.02), (82 * B, 125.50)]), 81 * B, .012, .05)                                          # otra vez el llamado, y el silencio que le sigue
pega(estira([(82 * B, 137.72), (DUR, 137.72 + 4 * B)]), 82 * B)                                                # la última frase, a su paso, con su final
def banda(x, f0, f1, q=1.1):
    """ruido por una banda que se mueve de f0 a f1 (Hz), en pedazos traslapados"""
    n, h = 2048, 512; w = np.hanning(n); y = np.zeros(len(x) + n); fr = np.fft.rfftfreq(n, 1 / SR) + 1
    for i in range(0, len(x), h):
        s = np.zeros(n); t = x[i:i + n]; s[:len(t)] = t; f = f0 * (f1 / f0) ** (i / len(x)); y[i:i + n] += np.fft.irfft(np.fft.rfft(s * w) * np.exp(-(np.log2(fr / f) / q) ** 2)) * w
    return y[:len(x)]
def pon(y, t, g, p0=0., p1=0.):
    k = int(t * SR); a = max(0, -k); y = y[a:]; k = max(0, k); y = y[:N - k]; p = np.linspace(p0, p1, len(y)); F[k:k + len(y), 0] += g * y * np.cos((p + 1) * np.pi / 4); F[k:k + len(y), 1] += g * y * np.sin((p + 1) * np.pi / 4)
def aire(t, d, pico, f0, f1, g, p0=0., p1=0.):
    """un soplo: dura d, empieza en t y suena más fuerte en «pico» (0 a 1)"""
    n = int(d * SR); u = np.linspace(0, 1, n); e = np.where(u < pico, (u / pico) ** 2.2, ((1 - u) / (1 - pico)) ** 1.8); y = banda(rng.standard_normal(n), f0, f1); pon(y / np.abs(y).max() * e, t, g, p0, p1)
def golpe(t, g, f=52, d=.9):
    n = int(d * SR); u = np.arange(n) / SR; y = np.sin(2 * np.pi * (f * u + 34 * (1 - np.exp(-u * 26)) / 26)) * np.exp(-u * 5.5); c = banda(rng.standard_normal(int(.05 * SR)), 2600, 900) * np.exp(-np.linspace(0, 6, int(.05 * SR))); y[:len(c)] += c / np.abs(c).max() * .22; pon(y, t, g)
def brillo(t, g, d=1.6):
    n = int(d * SR); u = np.arange(n) / SR; y = sum(np.sin(2 * np.pi * h * u) * np.exp(-u * k) for h, k in ((2349.3, 4), (3520, 5), (4698.6, 7), (7040, 9))); pon(y / np.abs(y).max() * np.minimum(1, u / .004), t, g, -.3, .3)
c = lambda b: b * B
soplo = lambda b, g=.13: aire(c(b) - .34, .62, .56, 420, 2600, g, -.6 if int(b) % 2 else .6, .6 if int(b) % 2 else -.6)
def corto(b, k): aire(c(b) - .1, .24, .5, 1500, 4200, .07, -.5 + .5 * k, .5 - .5 * k)
golpe(0, .5); [corto(1 + k / 3, k) for k in range(3)]
aire(c(2) + .1, 2.9, .42, 240, 1700, .30, -.3, .3); golpe(c(4), .34)                              # la grúa y la llegada a la Catedral
for b in (5, 6, 7, 8, 9, 10, 14, 23, 24, 28, 29, 30, 38.5, 41, 43, 44, 45, 47, 48, 50, 51, 52, 53, 56, 58, 60, 62, 64, 68, 69): soplo(b)
for b in (5.5, 7.5, 8.5, 10.5, 11, 11.5, 12, 12.5, 13, 13.5, 24.5, 25, 25.5, 39, 41.5, 53.5, 54, 54.5, 55, 55.5, 63.5): corto(b, int(b * 2) % 3)
soplo(15, .16); soplo(31, .16)                                                                       # a pie por el mercado y por el tianguis
for k in range(15): aire(c(18 + k // 3 + k % 3 / 6) - .1, .26, .5, 900, 3000, .08, k % 3 - 1, k % 3 - 1)  # las columnas entran cada una de su lado
for k in range(3): aire(c(34 + k / 6) - .1, .26, .5, 900, 3000, .08, k - 1, k - 1)
for b, d, g in ((26, 4.8, .15), (35, 4.8, .17), (37, 3.6, .15), (39.5, 3.6, .15), (42, 2.4, .17), (70, 4.8, .15)): soplo(b, .10); aire(c(b) + .1, d, .5, 190, 330, g, .4, -.4)  # los coches
aire(c(43) + 1.35, 1.1, .5, 700, 260, .18); aire(c(49) + .05, 2.2, .3, 260, 1300, .20, -.2, .3)    # bajo los Arcos; el vuelo sobre el agave
golpe(c(59), .3); golpe(c(65), .3); aire(c(67) + .1, 2.2, .5, 300, 900, .14, -.5, .5)               # la fiesta; el Expiatorio y la vuelta a sus torres
brillo(c(72) + 2.55, .035); aire(c(74) - 1.5, 1.55, .97, 300, 5200, .18); golpe(c(74), .36); brillo(c(74), .05)   # se prende la noche
aire(c(75) - .7, .9, .75, 300, 1500, .13); golpe(c(75), .34, 46, 1.4); brillo(c(75), .03, 2.2)       # el Expiatorio encendido
brillo(c(78), .05, 2.2)                                                                             # se ve el árbol
for b in (78, 79, 79 + 1 / 3, 79 + 2 / 3, 80, 80.5): golpe(c(b), .16, 60, .4); corto(b, 1)
[corto(81 + k / 3, 2 - k) for k in range(3)]
aire(c(82) + .2, 6.2, .38, 200, 1500, .28, .3, -.3); golpe(c(82) + 5.38, .4); brillo(c(82) + 5.38, .05, 2.2)   # la subida; el último acorde trae el título
# la calle no suena pareja: donde tocan quedito, se sube despacio (nunca más de 6 dB)
e = np.sqrt(np.convolve((M ** 2).mean(1)[::48], np.ones(1500) / 1500, 'same')); u = np.arange(len(e)) / 1000; ref = np.percentile(e, 80); g = np.clip((ref / (e + 1e-6)) ** .6, .8, 2.0); g = np.convolve(np.pad(g, 400, 'edge'), np.hanning(801) / np.hanning(801).sum(), 'valid'); g = np.where(u > 196, np.minimum(g, g[195500]), g); M *= np.interp(np.arange(N) / SR, u, g)[:, None]
S = M * .80 + F * .62; k = int(1.2 * SR); S[-k:] *= np.linspace(1, 0, k)[:, None] ** 2; S[:96] *= np.linspace(0, 1, 96)[:, None]
def guarda(x, f): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f], input=x.astype(np.float32).tobytes(), check=True)
def mide(f, af=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', af + 'loudnorm=I=-14.5:TP=-1.6:LRA=11:print_format=json', '-f', 'null', '-'], stderr=subprocess.PIPE, universal_newlines=True).stderr; return json.loads(r[r.rindex('{'):r.rindex('}') + 1])
guarda(F * .62, D + '/efectos.wav'); guarda(S * .5, D + '/mezcla.wav'); m = mide(D + '/mezcla.wav'); g = -14.5 - float(m['input_i']); guarda(S * .5 * 10 ** (g / 20), D + '/mezcla2.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D + '/mezcla2.wav', '-af', 'aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=0,aresample=48000', '-c:a', 'pcm_s24le', D + '/sonido.wav'], check=True)
q = mide(D + '/sonido.wav'); print('mezcla', m['input_i'], m['input_tp'], '-> final', q['input_i'], 'LUFS', q['input_tp'], 'dBTP', 'rango', q['input_lra'])
