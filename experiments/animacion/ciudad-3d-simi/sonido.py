#!/usr/bin/python3
"""La pista y los sonidos del video. Uso: sonido.py CARPETA (con musica/no-frills-cumbia-96.mp3); deja CARPETA/sonido.wav.
La pista va a 96 por minuto: un compás son 2.5 s y empieza 0.02 s después. Compases 8 a 25 de la pista y luego del 72 al final, con una sola unión (compás 18 del video)."""
import subprocess, sys, json, numpy as np
D, SR, B, DUR = sys.argv[1], 48000, 2.5, 67.5
def lee(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout, np.float32).reshape(-1, 2)
X = lee(D + '/musica/no-frills-cumbia-96.mp3'); N = int(DUR * SR); M = np.zeros((N, 2)); F = np.zeros((N, 2)); rng = np.random.default_rng(7)
def pega(a, b, c, x=.012):
    """compases a..b de la pista en el compás c del video, con un cruce corto en cada orilla"""
    i, n, k, p = int((.02 + B * a) * SR), int(B * (b - a) * SR), int(B * c * SR), int(x * SR); y = X[max(0, i - p):i + n].copy().astype(float); y[:p] *= np.linspace(0, 1, p)[:, None] ** .5
    if c == 0: y = y[p:]; k += p
    y[-p:] *= np.linspace(1, 0, p)[:, None] ** .5; k -= p; y = y[:N - k]; M[k:k + len(y)] += y
pega(8, 26, 0); pega(72, 84, 18)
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
golpe(0, .5); [aire(c(1 + k / 4) - .11, .24, .5, 1500, 4200, .10, -.5 + .33 * k, .5 - .33 * k) for k in range(4)]
aire(c(2) + .1, 2.9, .42, 240, 1700, .34, -.3, .3); golpe(c(4), .42)                              # la grúa y la llegada a la Catedral
for b in (5, 7, 9, 12, 14): aire(c(b) - .34, .62, .56, 420, 2600, .15, -.6 if b % 2 else .6, .6 if b % 2 else -.6)
aire(c(9) + 1.35, 1.1, .5, 700, 260, .20); aire(c(11) + 1.9, .85, .7, 500, 3800, .2, .5, -.5)      # bajo los Arcos; la vuelta del Simi
aire(c(14) + .1, 4.8, .5, 190, 330, .15, .4, -.4)                                                  # el vocho
brillo(c(16) + 2.55, .035); aire(c(18) - 1.9, 1.95, .97, 300, 5200, .30); golpe(c(18), .62); brillo(c(18), .05)   # se prende la noche: aquí se unen las dos partes de la pista
for b in (19, 19.5, 20, 20.5, 21): golpe(c(b), .2, 60, .4); aire(c(b) - .1, .24, .5, 1300, 3600, .09, -.5, .5)
[aire(c(22 + k / 4) - .11, .24, .5, 1500, 4200, .10, .5 - .33 * k, -.5 + .33 * k) for k in range(4)]
aire(c(23) + .2, 6.2, .38, 200, 1500, .36, .3, -.3); golpe(c(25), .4); brillo(c(25), .05, 2.2)
S = M * .80 + F * .62; k = int(.35 * SR); S[-k:] *= np.linspace(1, 0, k)[:, None] ** 2; S[:96] *= np.linspace(0, 1, 96)[:, None]
def guarda(x, f): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f], input=x.astype(np.float32).tobytes(), check=True)
def mide(f, af=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', af + 'loudnorm=I=-14.5:TP=-1.6:LRA=11:print_format=json', '-f', 'null', '-'], stderr=subprocess.PIPE, universal_newlines=True).stderr; return json.loads(r[r.rindex('{'):r.rindex('}') + 1])
guarda(F * .62, D + '/efectos.wav'); guarda(S * .5, D + '/mezcla.wav'); m = mide(D + '/mezcla.wav'); g = -14.5 - float(m['input_i']); guarda(S * .5 * 10 ** (g / 20), D + '/mezcla2.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D + '/mezcla2.wav', '-af', 'aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=0,aresample=48000', '-c:a', 'pcm_s24le', D + '/sonido.wav'], check=True)
q = mide(D + '/sonido.wav'); print('mezcla', m['input_i'], m['input_tp'], '-> final', q['input_i'], 'LUFS', q['input_tp'], 'dBTP', 'rango', q['input_lra'])
