"""Pinta el suelo de alrededor de un monumento visto desde arriba, con la sombra de sus edificios y árboles.  blender -b --factory-startup -P parche.py -- PEDAZO [--res 4096] [--muestras 48] [--sin-noche]
Calles, jardines, plazas y fuentes: OpenStreetMap (osm-suelo.json, de «baja_osm.py»). Lo que OSM no trae (bandas del piso, flores, rayas) va en «suelo_NOMBRE» del módulo de cada monumento.
Escribe en TRABAJO PEDAZO-s.ppm (día) y PEDAZO-sn.ppm (noche); «publica.py» los pasa a web/hitos."""
import sys; from pathlib import Path; K = Path(__file__).resolve().parent; sys.path.insert(0, str(K))
from estudio import *; import teselas
nombre = a[0]; RES, MU = op('--res', 4096), op('--muestras', 48); PX, PY, LX, LY, G = sitios.PARCHES[nombre]; g_ = radians(G); R = hypot(LX, LY) / 2 + 45; MODS = [n for n, (x, y) in sitios.HITOS.items() if hypot(x - PX, y - PY) < R]; osm = json.load(open(K / 'osm-suelo.json')).get(nombre, [])
s = kit.Hito(); mt.basicos(); mt.suelos(); mods = [importlib.import_module(n) for n in MODS]; [getattr(m, 'materiales', lambda q: None)(mt) for m in mods]; ambiente()
loc = lambda p: (p[0] - PX, p[1] - PY)
ANCHO = {'motorway': 3.6, 'trunk': 3.5, 'primary': 3.4, 'secondary': 3.3, 'tertiary': 3.3, 'residential': 3.3, 'unclassified': 3.3, 'living_street': 3.4, 'service': 3.}; CARR = {'motorway': 3, 'trunk': 3, 'primary': 3, 'secondary': 3, 'tertiary': 2, 'residential': 2, 'unclassified': 2, 'living_street': 1, 'service': 1}
def tira(pts, w, z, mat, junta=True):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = hypot(x1 - x0, y1 - y0)
        if L > .05: nx, ny = (y1 - y0) / L * w / 2, -(x1 - x0) / L * w / 2; s.tapa([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], z, mat)
    if junta: [s.tapa(circulo(x, y, w / 2, 14), z, mat) for x, y in pts]
def orilla(pts, w, z0, z1, mat):   # guarnición de un jardín
    q = pts if area(pts) > 0 else pts[::-1]; s.barrido(q, [(w, z0), (w, z1), (0, z1), (0, z0)], mat, True)
def area(p): return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2
def limpia(p): q = [p[0]]; [q.append(v) for v in p[1:] if hypot(v[0] - q[-1][0], v[1] - q[-1][1]) > .05]; return q[:-1] if hypot(q[0][0] - q[-1][0], q[0][1] - q[-1][1]) < .05 else q
def rayas(p, q, w=3.4, paso=1.05, an=.5):   # paso de cebra a lo largo de p-q
    L = hypot(q[0] - p[0], q[1] - p[1]); dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; n = int(L / paso)
    for i in range(n): t = (i + .5) * L / n; x, y = p[0] + dx * t, p[1] + dy * t; s.tapa([(x - dx * an / 2 + dy * w / 2, y - dy * an / 2 - dx * w / 2), (x + dx * an / 2 + dy * w / 2, y + dy * an / 2 - dx * w / 2), (x + dx * an / 2 - dy * w / 2, y + dy * an / 2 + dx * w / 2), (x - dx * an / 2 - dy * w / 2, y - dy * an / 2 + dx * w / 2)], .085, 'raya')
E_ = dict(tira=tira, orilla=orilla, rayas=rayas, s=s, centro=(PX, PY)); ajuste = next((getattr(m, f'suelo_{nombre}') for m in mods if hasattr(m, f'suelo_{nombre}')), None); quita = getattr(ajuste, 'quita', ()) if ajuste else (); asfalto = getattr(ajuste, 'asfalto', ()) if ajuste else ()   # vías que OSM da como concreto y en las fotos son de asfalto
s.tapa(rect(-R - 200, -R - 200, R + 200, R + 200), 0, 'banqueta'); lamparas = []
for o in osm:
    t, p = o['t'], [loc(q) for q in o['p']]; h = t.get('highway'); cerr = len(p) > 3 and hypot(p[0][0] - p[-1][0], p[0][1] - p[-1][1]) < .1; sup = t.get('surface', '')
    if o.get('id') in quita or t.get('tunnel') == 'yes' or t.get('layer', '0').startswith('-') or 'building' in t: continue
    if cerr and (t.get('area') == 'yes' or t.get('place') == 'square' or (h == 'pedestrian' and not t.get('junction')) or t.get('area:highway')) and t.get('natural') != 'water': s.tapa(orden(limpia(p)), .02, 'plaza')
    if cerr and (t.get('leisure') in ('garden', 'park', 'pitch') or t.get('landuse') in ('grass', 'flowerbed', 'village_green') or t.get('natural') in ('scrub', 'grassland', 'shrubbery')) and h != 'pedestrian':
        q = orden(limpia(p)); ar = abs(area(q)); jardin = t.get('leisure') != 'park' or ar < 2600
        if len(q) > 2 and jardin: s.tapa(q, .10, 'pasto'); orilla(q, .22, 0, .16, 'guarnicion')
        elif len(q) > 2: s.tapa(q, .015, 'plaza')
    if cerr and (t.get('natural') == 'water' or t.get('leisure') == 'swimming_pool' or t.get('amenity') == 'fountain'): q = orden(limpia(p)); s.tapa(q, .2, 'agua'); orilla(q, .55, 0, .45, 'guarnicion')
    if h in ANCHO and not (cerr and t.get('area') == 'yes'):
        n = float(t.get('lanes', CARR[h])); w = n * ANCHO[h] + (2.2 if h == 'residential' and 'lanes' not in t else .6); m = 'adoquin' if sup in ('paving_stones', 'sett', 'cobblestone') else 'concreto_calle' if sup == 'concrete' and o.get('id') not in asfalto else 'calle'; p = limpia(p) if not cerr else limpia(p) + [p[0]]; tira(p, w + .5, .05, 'guarnicion'); tira(p, w, .06, m); L = 0
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            l = hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / max(l, 1e-6), (y1 - y0) / max(l, 1e-6)
            for c in range(1, int(n)):
                d = (c - n / 2) * ANCHO[h]
                for k in range(int(l / 9)): u = (k + .5) * 9; s.tapa([(x0 + dx * v + dy * (d + e), y0 + dy * v - dx * (d + e)) for v, e in ((u - 1.6, .07), (u + 1.6, .07), (u + 1.6, -.07), (u - 1.6, -.07))], .08, 'raya')
            while L < l: lamparas.append((x0 + dx * L + dy * (w / 2 + .8) * (1 if len(lamparas) % 2 else -1), y0 + dy * L - dx * (w / 2 + .8) * (1 if len(lamparas) % 2 else -1))); L += 24
            L -= l
    elif h in ('footway', 'path', 'pedestrian', 'steps', 'cycleway') and not (cerr and h == 'pedestrian'):
        if (t.get('footway') == 'crossing' or t.get('crossing')) and hypot(p[0][0] - p[-1][0], p[0][1] - p[-1][1]) < 27: rayas(p[0], p[-1])
        elif t.get('footway') != 'sidewalk': tira(limpia(p), {'pedestrian': 7., 'steps': 3.4, 'cycleway': 2.}.get(h, 3.), .035 if h != 'cycleway' else .07, 'ciclovia' if h == 'cycleway' else 'plaza')
    if t.get('amenity') == 'fountain' and len(p) == 1: x, y = p[0]; s.torno([(2.6, 0), (2.6, .5), (2.2, .5), (2.2, .25)], 'guarnicion', x, y, 0, n=28); s.tapa(circulo(x, y, 2.2, 28), .25, 'agua')
if ajuste: ajuste(E_)
S = objeto(s, (False, True), 'suelo'); cajas, cont, arb = teselas.cerca(PX - R - 30, PY - R - 30, PX + R + 30, PY + R + 30); sobra = next((m.sobra for m in mods if hasattr(m, 'sobra')), lambda x, y: False); cajas = [q for q in cajas if not sobra(*q[:2])]; cont = [q for q in cont if not sobra(*np.mean(q[0], 0))]; arb = [q for q in arb if not sobra(*q[:2])]; som = kit.Hito()
# lo que QUITA va a borrar no echa sombra, aunque web/ciudad/ todavía lo traiga
def quitado(x, y): return any(sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(q, list(q[1:]) + [q[0]])) % 2 for q in sitios.QUITA)
cajas = [q for q in cajas if not quitado(q[0], q[1])]; cont = [q for q in cont if not quitado(*np.mean(q[0], 0)[:2])]; arb = [q for q in arb if not quitado(q[0], q[1])]
# más allá de 60 m la sombra ya no llega al parche: no vale la memoria
def lejano(x, y): c, z = cos(g_), sin(g_); dx, dy = x - PX, y - PY; return abs(dx * c + dy * z) > LX / 2 + 60 or abs(dy * c - dx * z) > LY / 2 + 60
cajas = [q for q in cajas if not lejano(q[0], q[1])]; cont = [q for q in cont if not lejano(*np.mean(q[0], 0)[:2])]; arb = [q for q in arb if not lejano(q[0], q[1])]
for x, y, l, w, an, al in cajas:
    with som.en(x - PX, y - PY, 0, an * 180 / pi): som.prisma(rect(-l / 2, -w / 2, l / 2, w / 2), -1, al, 'vecino')
for p, al in cont: som.prisma(orden([loc(q) for q in p]), -1, al, 'vecino')
az = np.random.default_rng(5)
for x, y, al in arb:
    r = min(al * .42, 4.6); x, y = x - PX, y - PY; som.torno([(.2, 0), (.16, al * .5)], 'tronco', x, y, 0, n=5)
    for k in range(7): b = az.random(3); som.bulto(x + (b[0] - .5) * r * 1.1, y + (b[1] - .5) * r * 1.1, al * (.45 + .4 * b[2]), r * .5, r * .5, r * .42, 'follaje', 7, 4)
V = objeto(som, (False, True), 'vecinos'); fuera = [V]
for m, n in zip(mods, MODS):
    h = kit.Hito(); x, y = sitios.HITOS[n]
    with h.en(x - PX, y - PY): m.modela(h); getattr(m, 'vecinos', lambda v: None)(h)
    if hasattr(m, 'desnivel'): h.P = [(a_, b_, c_ - m.desnivel(a_ - x + PX, b_ - y + PY)) for a_, b_, c_ in h.P]   # aquí el suelo va plano: el modelo se acomoda a él
    fuera.append(objeto(h, (False, True), n))
for o in fuera:
    if o: o.visible_camera = False
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); cam.location = (0, 0, 400); cam.rotation_euler = (0, 0, g_); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = LX; c.clip_end = 900; sc.camera = cam; W, H = RES, round(RES * LY / LX / 2) * 2; dice(nombre, 'con', *MODS, '·', len(osm), 'piezas de OSM,', len(cajas) + len(cont), 'vecinos,', len(arb), 'árboles')
def tapa_huecos(q):   # bajo los edificios no llega la luz: se rellena con lo de alrededor para que no asome una orilla negra
    n = 1
    while n < max(q.shape[:2]): n *= 2
    b = np.zeros((n, n, 4), np.float32); b[:q.shape[0], :q.shape[1], :3] = q; b[:q.shape[0], :q.shape[1], 3] = HUECO; return rellena(b)[:q.shape[0], :q.shape[1]]
de_noche(False); q = tinta(dibuja(W, H, MU, T / 'p.exr')[..., :3]); HUECO = q.max(2) > .10; q = tapa_huecos(q); ppm_(q, T / f'{nombre}-s.ppm'); dice('día', W, H)
if '--sin-noche' not in a:
    k = [(x, y) for x, y in lamparas + getattr(ajuste, 'lamparas', []) if abs(x * cos(g_) + y * sin(g_)) < LX / 2 and abs(y * cos(g_) - x * sin(g_)) < LY / 2]; k = [k[i] for i in np.random.default_rng(1).permutation(len(k))[:110]]
    for i, (x, y) in enumerate(k): luz('POINT', f'foco_l{i}', (x, y, 5.5), energy=520, color=(1., .72, .42), shadow_soft_size=.25)
    for m, n in zip(mods, MODS):
        for i, l in enumerate(getattr(m, 'LUCES', [])): p, q_, col, w, *r = l; d = (sitios.HITOS[n][0] - PX, sitios.HITOS[n][1] - PY, -(m.desnivel(p[0], p[1]) if hasattr(m, 'desnivel') else 0)); luz('SPOT', f'foco_{n}{i}', tuple(np.add(p, d)), tuple(np.add(q_, d)), energy=w, color=col, spot_size=radians(r[0] if r else 90), spot_blend=.7, shadow_soft_size=.6)
    de_noche(True); n = tinta(dibuja(W, H, MU, T / 'p.exr')[..., :3]); n = tapa_huecos(n); ppm_(q * [.25, .30, .47] * .75 + n, T / f'{nombre}-sn.ppm'); dice('noche,', len(k), 'lámparas')
sys.stdout.flush(); os._exit(0)
