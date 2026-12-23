"""Pinta las capas del terreno en la malla del relieve: agua, ciudad y distancia a cada trazo.
Uso: python3 -I capas.py CARPETA   (CARPETA: dem.f32, canal.json y osm/ como los deja preparar.sh)"""
import json, math, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
D = Path(sys.argv[1])
X0, Y1, W, H, C = 636000., 2326000., 2800, 3800, 30.   # UTM 13N, esquina noroeste, malla de 30 m

def utm(lat, lon):
    a, f = 6378137., 1 / 298.257222101; e2 = f * (2 - f); ep = e2 / (1 - e2); k0 = .9996
    p, l = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float) + 105)
    N = a / np.sqrt(1 - e2 * np.sin(p) ** 2); T = np.tan(p) ** 2; c = ep * np.cos(p) ** 2; A = l * np.cos(p)
    M = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * np.sin(2 * p)
             + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * np.sin(4 * p) - 35 * e2 ** 3 / 3072 * np.sin(6 * p))
    x = k0 * N * (A + (1 - T + c) * A ** 3 / 6 + (5 - 18 * T + T ** 2 + 72 * c - 58 * ep) * A ** 5 / 120) + 500000
    y = k0 * (M + N * np.tan(p) * (A ** 2 / 2 + (5 - T + 9 * c + 4 * c ** 2) * A ** 4 / 24 + (61 - 58 * T + T ** 2 + 600 * c - 330 * ep) * A ** 6 / 720))
    return np.stack([x, y], -1)

def rellena(m, anillos, v):
    """Relleno par-impar por renglones; los anillos en UTM."""
    seg = np.concatenate([np.stack([a[:-1], a[1:]], 1) for a in anillos if len(a) > 1])
    col = (seg[..., 0] - X0) / C - .5; ren = (Y1 - seg[..., 1]) / C - .5
    r0, r1 = max(0, math.ceil(ren.min())), min(H - 1, math.floor(ren.max()))
    for r in range(r0, r1 + 1):
        a, b = ren[:, 0], ren[:, 1]; s = (a <= r) != (b <= r)
        if not s.any(): continue
        xs = np.sort(col[s, 0] + (r - a[s]) / (b[s] - a[s]) * (col[s, 1] - col[s, 0]))
        for i in range(0, len(xs) - 1, 2):
            p, q = max(0, math.ceil(xs[i])), min(W, math.floor(xs[i + 1]) + 1)
            if q > p: m[r, p:q] = v

def distancia(linea, tope=600.):
    """Metros a la línea y avance (km) del punto más cercano; lejos queda en `tope`."""
    d = np.full((H, W), tope, np.float32); av = np.zeros((H, W), np.float32); s0 = 0.
    for a, b in zip(linea[:-1], linea[1:]):
        L = np.hypot(*(b - a))
        if L == 0: continue
        c0, c1 = (np.clip([min(a[0], b[0]) - tope, max(a[0], b[0]) + tope], X0, X0 + W * C - 1) - X0) // C
        r0, r1 = (Y1 - np.clip([max(a[1], b[1]) + tope, min(a[1], b[1]) - tope], Y1 - H * C + 1, Y1)) // C
        c0, c1, r0, r1 = int(c0), int(c1) + 1, int(r0), int(r1) + 1
        x = X0 + (np.arange(c0, c1) + .5) * C - a[0]; y = Y1 - (np.arange(r0, r1) + .5) * C - a[1]
        x, y = np.meshgrid(x, y); u = (b - a) / L
        t = np.clip(x * u[0] + y * u[1], 0, L); q = np.hypot(x - t * u[0], y - t * u[1])
        S = slice(r0, min(r1, H)), slice(c0, min(c1, W)); q = q[:H - r0, :W - c0]; t = t[:H - r0, :W - c0]
        n = q < d[S]; d[S] = np.where(n, q, d[S]); av[S] = np.where(n, (s0 + t) / 1000, av[S]); s0 += L
    return d, av, s0 / 1000

def ensancha(m, n):
    """La máscara, n celdas más ancha."""
    m = m.copy()
    for _ in range(n): q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m

def sin_huecos(z):
    """Fuera de Jalisco el archivo de INEGI viene vacío (32767): se prolonga la última altura de cada renglón."""
    malo = ensancha((z > 3200) | (z < 300), 2); c = np.arange(W); ant = None
    for r in np.flatnonzero(malo.any(1)):
        ok = ~malo[r]; z[r] = np.where(ok, z[r], np.interp(c, c[ok], z[r, ok])) if ok.any() else ant if ant is not None else 1500
        ant = z[r].copy()
    return int(malo.sum())

def espejo(z, m):
    """Aplana el agua. INEGI trae el fondo de algunos vasos muy abajo de su orilla (Chapala a 1357 m, con la orilla a unos 1520):
    si está más de 8 m abajo, el nivel se toma de la orilla. Devuelve (nivel en INEGI, nivel usado)."""
    m = m > 0; crudo = nivel = float(np.median(z[m])); cerca = ensancha(m, 12) & ~m; orilla = z[ensancha(m, 3) & ~m]; orilla = orilla[orilla > crudo + 8]
    if orilla.size > .4 * (ensancha(m, 3) & ~m).sum():
        nivel = float(np.percentile(orilla, 25)); z[cerca & (z < nivel - 8)] = nivel
    z[m] = nivel
    return crudo, nivel

if __name__ == '__main__':
    g = lambda e: utm([p['lat'] for p in e], [p['lon'] for p in e])
    agua = np.zeros((H, W), np.uint8)
    z = np.fromfile(D / 'dem.f32', np.float32).reshape(H, W).copy(); print('celdas sin dato, prolongadas:', sin_huecos(z))
    VASOS = {'Laguna de Cajititlán', 'Presa de las Pintas', 'Presa La Calera', 'Presa Corona', 'Presa Las Tinajas', 'Laguna de Zacoalco', 'Presa El Cuervo',
             'Presa La Providencia', 'Presa El Zapote', 'Presa El Guayabo', 'Presa Los Alazanes', 'Presa El Llano', 'Represa El Ahogado', 'Presa de Calderón',
             'Presa La Colonia', 'Presa Santa Cruz de la Soledad', 'Laguna de San Marcos', 'Presa El Molino', 'Presa Las Rusias'}
    lago = [e for e in json.load(open(D / 'osm/rio.json'))['elements'] if e['type'] == 'relation']
    for e in json.load(open(D / 'osm/agua.json'))['elements'] + lago:
        if e['tags'].get('name') not in VASOS | {'Lago de Chapala'}: continue
        m = np.zeros((H, W), np.uint8)
        rellena(m, [g(e['geometry'])] if e['type'] == 'way' else [g(p['geometry']) for p in e['members'] if p['type'] == 'way' and p.get('geometry')], 1)
        if m.any():
            crudo, nivel = espejo(z, m); agua |= m
            if nivel - crudo > 8: print('  %s: INEGI %.0f m, orilla %.0f m' % (e['tags']['name'], crudo, nivel))
    t = json.load(open(REPO / 'web/colonias_siapa.topo.json')); (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']
    arcos = [np.cumsum(np.array(a), 0) * [sx, sy] + [tx, ty] for a in t['arcs']]
    ciudad = np.zeros((H, W), np.uint8); n = 0
    for i, o in enumerate(t['objects']['colonias']['geometries']):
        P = o.get('arcs') or []; P = [P] if o['type'] == 'Polygon' else P
        for pol in P:
            an = []
            for r in pol:
                q = np.concatenate([arcos[k] if k >= 0 else arcos[~k][::-1] for k in r]); an.append(utm(q[:, 1], q[:, 0]))
            rellena(ciudad, an, 1 + i * 97 % 254); n += 1
    rios = [g(e['geometry']) for e in json.load(open(D / 'osm/rio.json'))['elements'] if e['type'] == 'way']
    rio = np.full((H, W), 600, np.float32)
    for r in rios: rio = np.minimum(rio, distancia(r)[0])
    canal = np.array(json.load(open(D / 'canal.json'))); canal = utm(canal[:, 0], canal[:, 1])
    ac = np.loadtxt(AQUI / 'acueducto.csv', delimiter=',', skiprows=1)   # x, y y altura de los 90 puntos del estudio de impacto ambiental (tablas 2 y 3)
    alt = z[((Y1 - ac[:, 1]) // C).astype(int), ((ac[:, 0] - X0) // C).astype(int)]
    print('altura del estudio menos INEGI: mediana %.1f m, máx abs %.1f' % (np.median(ac[:, 2] - alt), np.abs(ac[:, 2] - alt).max()))
    dc, sc, Lc = distancia(canal); da, sa, La = distancia(ac[:, :2])
    print('canal %.1f km · acueducto %.2f km (estudio 42.38) · colonias %d · agua %.0f km2' % (Lc, La, n, agua.sum() * .0009))
    z.tofile(D / 'alturas.f32'); agua.tofile(D / 'agua.u8'); ciudad.tofile(D / 'ciudad.u8'); rio.tofile(D / 'rio.f32')
    np.stack([dc, sc]).tofile(D / 'canal.f32'); np.stack([da, sa]).tofile(D / 'acueducto.f32')
