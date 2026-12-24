"""Modela, alumbra y hornea una casona con su jardín.  blender -b --factory-startup -P casona_hornea.py -- NOMBRE [opciones]
  --vista X,Y   solo dibuja esas vistas del módulo en ~/Movies/agua-gdl/ciudad-3d/casonas/NOMBRE-X.jpg; --nublado, --sol RUMBO,ALTURA, --escala N, --recorte x,y,w,h y --muestras N, como en hornear.py
  --caras       en rojo las caras que miran hacia adentro;  --cuenta  triángulos por función;  --casa  sin el jardín
  --revisa      cuenta, por renglón, las caras volteadas (se ven por atrás y no por el frente) y lo que flota
  --malla       escribe la malla con la luz de la vez pasada, si nada cambió de lugar en el atlas
Con NOMBRE = comun, las hojas que comparten todas: recortes.webp (herrería y follaje) y azulejos.webp.
Sin opciones hornea cuatro luces (cielo, rebote, sol y noche) y escribe web/capas-3d/casonas/NOMBRE.gz y NOMBRE.webp."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from estudio import *
import casona_kit as ck, casona_lugares as lu, collections, hashlib
from math import ceil
from mathutils import Vector
T = Path('~/Movies/agua-gdl/ciudad-3d/casonas').expanduser(); T.mkdir(parents=True, exist_ok=True); WEB = Path(__file__).resolve().parents[3] / 'web/capas-3d/casonas'; nombre = a[0]; 

def guarda_webp(q, ruta, cal):
    alto, ancho = q.shape[:2]; im = bpy.data.images.new('w', ancho, alto, alpha=False); im.colorspace_settings.name = 'sRGB'; v = np.ones((alto, ancho, 4), np.float32); v[..., :3] = (q[::-1] / 255.)[..., None] if q.ndim == 2 else q[::-1] / 255.; im.pixels.foreach_set(v.ravel()); im.update(); im.file_format = 'WEBP'; ruta.parent.mkdir(parents=True, exist_ok=True); im.save(filepath=str(ruta), quality=cal); bpy.data.images.remove(im); dice(ruta.name, ancho, 'x', alto, ruta.stat().st_size // 1024, 'KB')
if nombre == 'comun':
    im, d = ck.pa.hoja_recortes(); q = np.full((1920, 1024), 255, np.uint8)   # celdas de 256 en el orden de RECORTES; los tonos de las hojas a media escala; el cancel, grande, hasta abajo
    for i, n in enumerate(ck.RECORTES):
        c = d[n]; x, y, z = (0, 1408, 512) if n == 'cancel' else (i % 4 * 256, i // 4 * 256, 256); q[y:y + z, x:x + z] = im[c['y']:c['y'] + c['l'], c['x']:c['x'] + c['l']]
        if 'tx' in c: k = i - len(ck.he.DIBUJOS); q[1280:1408, k * 128:k * 128 + 128] = im[c['ty']:c['ty'] + 128, c['tx']:c['tx'] + 128]
    guarda_webp(q, WEB / 'recortes.webp', op('--calidad-imagen', 88)); az = np.concatenate([(np.clip(f(256), 0, 1)[::-1] * 255 + .5).astype(np.uint8) for f, _ in ck.he.AZULEJOS.values()], 0); guarda_webp(az, WEB / 'azulejos.webp', op('--calidad-imagen', 88)); sys.stdout.flush(); os._exit(0)
mod = importlib.import_module(('centro_' if nombre in lu.CENTRO else 'casona_') + nombre); L = lu.LOTES[nombre]; WEB = WEB.parent / 'centro' if nombre in lu.CENTRO else WEB; WEB.mkdir(exist_ok=True)
ambiente(); sol = sys.modules['estudio'].sol; h = ck.Casona(); h.lote = L
if '--cuenta' in a or '--revisa' in a:   # en qué función se van los triángulos
    cu = collections.Counter(); lin = {}; f0 = ck.Casona.f; suyos = {mod.__file__, str(Path(__file__).resolve().parent / 'casona_jardin.py')}
    def f(s, ix, m, f0=f0): n = sys._getframe(1); [n := n.f_back for _ in range(14) if n.f_code.co_filename not in suyos and n.f_back]; q = f'{n.f_code.co_name}:{n.f_lineno}'; cu[q] += len(ix) - 2; k = sys._getframe(1); [k := k.f_back for _ in range(5) if k.f_code.co_name in ('f', 'plano', 'malla', 'tapa', 'g')]; lin[len(s.F)] = q + ' ' + k.f_code.co_name; return f0(s, ix, m)
    ck.Casona.f = f
mod.modela(h); casa = len(h.F)
if '--casa' not in a and hasattr(mod, 'jardin'): mod.jardin(h)
FM, FR, FL = np.array(h.FM), np.array(h.FR, bool), np.array(h.FL); nt = np.array([len(f) - 2 for f in h.F])
dice(nombre, len(h.P), 'vértices,', nt.sum(), 'triángulos: casa', nt[:casa].sum(), 'y jardín', nt[casa:].sum(), '; por nivel', *(int(nt[FL == k].sum()) for k in (1, 2, 3)), ';', len(h.cartas), 'cartas,', len(h.vent), 'ventanas,', len(h.plantas), 'plantas,', len(h.focos), 'focos')
if '--cuenta' in a:   # --nivel 1: solo lo que se ve de lejos
    k = int(op('--nivel', 0)); cu = collections.Counter()
    for i, c in lin.items(): cu[c.split()[0]] += int(nt[i]) if k in (0, FL[i]) else 0
    print(*(f'{v:6d} {c}' for c, v in cu.most_common(44) if v), sep='\n'); sys.stdout.flush(); os._exit(0)
if '--revisa' in a:   # de cada cara opaca salen rayos por los dos lados: si por atrás se llega al cielo y por el frente no, está volteada
    from mathutils.bvhtree import BVHTree
    opaca = np.array([ck.MATS[m]['clase'] not in ('fierro', 'hoja') for m in h.mats])[FM]; PV = [Vector(p) for p in h.P]; sel = np.where(opaca)[0]; ar = BVHTree.FromPolygons(PV, [h.F[f] for f in sel], epsilon=0.); az = np.random.default_rng(4); D = az.normal(size=(14, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); D = [Vector(d) for d in D]; malas = collections.Counter(); quien = {}
    for f in sel:
        if FR[f] or f not in lin: continue
        q = h.F[f]; c = sum((PV[i] for i in q), Vector()) / len(q); g = (PV[q[1]] - PV[q[0]]).cross(PV[q[2]] - PV[q[0]])
        if g.length < 2e-4: continue
        g.normalize(); s = [0, 0]
        for d in D:
            for k, e in enumerate((1, -1)): r = (d if d.dot(g) * e > 0 else -d); s[k] += c.z + r.z * 40 > 0 and ar.ray_cast(c + g * e * .004, r, 60)[0] is None
        if s[1] > 2 and s[1] > 1.6 * s[0]: malas[lin[f]] += 1; quien.setdefault(lin[f], []).append((*(round(float(t), 2) for t in c), '>', *(round(float(t), 1) for t in g), h.mats[FM[f]]))
    print('volteadas:', sum(malas.values()), 'de', len(sel)); print(*(f'{v:5d} {k} ' + ' | '.join(' '.join(map(str, t)) for t in quien[k][::max(1, len(quien[k]) // 3)][:4]) for k, v in malas.most_common(40)), sep='\n'); sys.stdout.flush(); os._exit(0)
if (falta := [m for m in h.mats if m not in ck.MATS]): raise SystemExit(f'falta el material {falta}')
ck.arma(h.mats + ['pasto', 'laja'])

# ---- vistas de prueba ----
sol.rotation_euler = Vector(tuple(-lu.gira(SOL, -L['g']))).to_track_quat('-Z', 'Y').to_euler()
if '--vista' in a:
    A = objeto(h, (False, True), 'casona'); suelo = kit.Hito(); suelo.tapa(rect(-70, -70, 70, 70), -.03, 'pasto'); S = objeto(suelo, (False, True), 'suelo')
    if '--caras' in a:
        for m in bpy.data.materials: t = m.node_tree; o = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); s = o.inputs[0].links[0].from_socket; g = t.nodes.new('ShaderNodeNewGeometry'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 0, 1); e.inputs[1].default_value = 3; x = t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(s, x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
    if '--nublado' in a: nublado()
    if '--sol' in a: pon_sol(*map(float, op('--sol', '').split(',')))
    for q in op('--vista', '').split(','):
        v = mod.VISTAS[q]; W, H = (int(t * float(op('--escala', '1'))) for t in v.get('tam', (960, 540))); camara(v['ojo'], v['mira'], v['f'], W, H, v.get('giro', 0.), v.get('sube', 0.)); z = sc.render; rec = [float(t) for t in op('--recorte', '').split(',') if t]; z.use_border = z.use_crop_to_border = bool(rec); nom = f'{nombre}-{q}' + ('-r' if rec else '')
        if rec: x, y, w, k = rec; z.border_min_x, z.border_max_x, z.border_min_y, z.border_max_y = x, x + w, 1 - y - k, 1 - y
        s = dibuja(W, H, op('--muestras', 24), T / f'v{os.getpid()}.exr'); s = tinta(s[..., :3]); ppm_(s, T / f'v{os.getpid()}.ppm'); os.system(f"ffmpeg -v error -y -i '{T}/v{os.getpid()}.ppm' -q:v 3 '{T}/{nom}.jpg'; rm '{T}/v{os.getpid()}.ppm'"); dice('vista', T / f'{nom}.jpg')
    sys.stdout.flush(); os._exit(0)

# ---- el atlas: cada carta grande, su lugar; cada cara chica, un solo pixel ----
RES = op('--res', 1024); P, N, C, M, K, O = np.array(h.P), np.array(h.N), np.array(h.C, float), np.array(h.M, float), np.array(h.K), np.array(h.O); cartas = np.array(h.cartas, float); nl = np.array([len(f) for f in h.F]); ini = np.r_[0, np.cumsum(nl)]; LV = np.fromiter((i for f in h.F for i in f), np.int64); FK = K[LV[ini[:-1]]]; unicas = np.where(~FR)[0]
sueltas = np.ones(len(cartas), bool); usos = np.bincount(LV, minlength=len(P)); np.logical_and.at(sueltas, K[LV], usos[LV] <= 1)   # cartas de caras que no comparten puntos
ncar = np.bincount(FK[unicas], minlength=len(cartas)); usada = ncar > 0; an, al = np.maximum(cartas[:, 2] - cartas[:, 0], 0) * cartas[:, 4], np.maximum(cartas[:, 3] - cartas[:, 1], 0) * cartas[:, 4]
def reparte(k):
    w, q = an * k, al * k; chica = usada & ((np.maximum(w, q) < 7) & (np.minimum(w, q) < 3.5) | (np.maximum(w, q) < 4.5)); grande = np.where(usada & ~chica)[0]; gira = q > w; a_, b_ = np.where(gira, q, w), np.where(gira, w, q); grande = grande[np.lexsort((-a_[grande], -b_[grande].round()))]; celdas = int(ncar[chica & sueltas].sum() + (chica & ~sueltas).sum()); y0 = ceil(celdas / RES); x = 0; y = y0; alto = 0; pon = np.zeros((len(cartas), 2))
    for i in grande:
        u, v = ceil(a_[i]) + 3, ceil(b_[i]) + 3
        if u > RES: return None
        if x + u > RES: x = 0; y += alto; alto = 0
        if y + v > RES: return None
        pon[i] = x + 1.5, y + 1.5; x += u; alto = max(alto, v)
    return chica, grande, gira, pon, y0
lo, hi = 2., 90.
for _ in range(18): m = (lo + hi) / 2; lo, hi = (m, hi) if reparte(m) else (lo, m)
chica, grande, gira, pon, filas = reparte(lo); dice('atlas', RES, f'{lo:.1f} px por metro;', len(grande), 'cartas y', filas, 'renglones de caras sueltas')
q = (C - cartas[K, :2]) * cartas[K, 4:5] * lo; q = np.where(gira[K][:, None], q[:, ::-1], q); UV = pon[K] + q   # en pixeles del atlas final
ul = UV[LV].copy()   # la UV para hornear va por esquina: las caras sueltas llenan su celda
celda = 0; caras_de = collections.defaultdict(list)
for f in unicas: caras_de[FK[f]].append(f)
esq = {3: np.array([(0, 0), (1, 0), (0, 1)], float), 4: np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)}; nada = np.array([-9., -9.])
for k in np.where(chica)[0]:
    fs = caras_de[k]
    if sueltas[k]:
        for f in fs: o = np.array((celda % RES, celda // RES), float); ul[ini[f]:ini[f + 1]] = o + esq[nl[f]] if nl[f] in esq else nada; UV[LV[ini[f]:ini[f + 1]]] = o + .5; celda += 1
    else:   # lisa y chica: un pixel para toda, con la luz de cuatro caras repartidas
        o = np.array((celda % RES, celda // RES), float); UV[LV[np.concatenate([np.arange(ini[f], ini[f + 1]) for f in fs])]] = o + .5; cuatro = [fs[int(i)] for i in np.linspace(0, len(fs) - 1, 4)]
        for f in fs: ul[ini[f]:ini[f + 1]] = nada
        for i, f in enumerate(cuatro): ul[ini[f]:ini[f + 1]] = o + (esq[nl[f]] + [i % 2, i // 2]) / 2
        celda += 1
UV = UV[O]; huella = hashlib.sha1(np.r_[UV.ravel().round(2), P.ravel().round(3)].tobytes()).hexdigest()[:16]

# ---- hornear ----
def malla_bl(caras, nom, uvs=None):
    ix = np.concatenate([np.arange(ini[f], ini[f + 1]) for f in caras]); us, l = np.unique(LV[ix], return_inverse=True); me = bpy.data.meshes.new(nom); n = nl[caras]; me.vertices.add(len(us)); me.vertices.foreach_set('co', P[us].astype(np.float32).ravel()); me.loops.add(len(l)); me.loops.foreach_set('vertex_index', l.astype(np.int32)); me.polygons.add(len(n)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(n)[:-1]].astype(np.int32)); me.polygons.foreach_set('loop_total', n.astype(np.int32)); me.polygons.foreach_set('material_index', FM[caras].astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(n), bool)); me.uv_layers.new(name='m').data.foreach_set('uv', M[LV[ix]].astype(np.float32).ravel())
    if uvs is not None: v = uvs[ix] / RES; me.uv_layers.new(name='atlas').data.foreach_set('uv', np.c_[v[:, 0], 1 - v[:, 1]].astype(np.float32).ravel())
    me.update(calc_edges=True); me.normals_split_custom_set_from_vertices(N[us].astype(np.float32).tolist()); [me.materials.append(bpy.data.materials[m]) for m in h.mats]; o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
luces = T / f'{nombre}.luz.npz'; lamparas = '--noche' in a   # --noche: la luz de día se queda y solo se hornean otra vez las lámparas
if '--malla' in a or lamparas: d = np.load(luces); assert str(d['huella']) == huella, 'cambió la forma: hay que hornear'; F, G, S, Nn = d['F'], d['G'], d['S'], d['N']; noche_max = float(d['nm'])
if '--malla' not in a:
    X = malla_bl(unicas, 'unicas', ul); copias = np.where(FR)[0]; Y = malla_bl(copias, 'copias') if len(copias) else None; suelo = kit.Hito(); suelo.tapa(rect(-90, -90, 90, 90), -.05, 'laja')
    for v in L.get('vecinos', ()): suelo.prisma(v[0], 0, v[1], 'encalado')
    objeto(suelo, (False, True), 'suelo'); E2 = RES * 2; im = bpy.data.images.new('horno', E2, E2, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'
    for m in X.data.materials: t = m.node_tree; q = t.nodes.new('ShaderNodeTexImage'); q.image = im; t.nodes.active = q; [setattr(z, 'select', z == q) for z in t.nodes]
    X.data.uv_layers.active = X.data.uv_layers['atlas']; bpy.ops.object.select_all(action='DESELECT'); X.select_set(True); bpy.context.view_layer.objects.active = X; cy.use_denoising = False; b = sc.render.bake; b.margin = 0; b.use_clear = True; mundo = sc.world.node_tree.nodes['Background']; k = op('--calidad', 1.)
    def pasa(tipo, mu, **q): cy.samples = max(1, int(mu * k)); bpy.ops.object.bake(type=tipo, **q); r = lee(im).copy(); dice('horneado', tipo, *q.get('pass_filter', ())); return r
    def junta(v, m): m = m[..., None].astype(np.float32) if v.ndim == 3 else m.astype(np.float32); z = v * m; s = lambda t: t[::2, ::2] + t[1::2, ::2] + t[::2, 1::2] + t[1::2, 1::2]; n = s(m); return np.where(n > 0, s(z) / np.maximum(n, 1e-6), 0), (n if v.ndim == 2 else n[..., 0]) > 0
    mundo.inputs[0].default_value = (1, 1, 1, 1); sol.hide_render = True; r = pasa('NORMAL', 1, normal_space='OBJECT'); hay = r[..., 3] > .5; nn = r[..., :3] * 2 - 1; cielo = pasa('DIFFUSE', 24 if lamparas else 96, pass_filter={'DIRECT'})[..., :3].mean(2); vivo = hay & (cielo > .03)
    if not lamparas: mundo.inputs[1].default_value = 0.; sol.hide_render = False; sol.data.color = (1, 1, 1); sol.data.energy = pi; dl = lu.gira(SOL, -L['g']); nls = nn @ dl; di = pasa('DIFFUSE', 20, pass_filter={'DIRECT'})[..., 0]; bien = hay & (nls > .06); sombra = np.clip(di / np.maximum(nls, .06), 0, 1)
    if not lamparas: mundo.inputs[1].default_value = .55; mundo.inputs[0].default_value = (.86, .93, 1.08, 1); sol.data.color = (1., .95, .86); sol.data.energy = pi * 1.0; reb = pasa('DIFFUSE', 72, pass_filter={'INDIRECT'})[..., :3].mean(2); vivo = hay & (cielo + reb * .62 > .03); bien &= vivo   # lo que tapa otra pieza no cuenta: se llena con lo de junto
    mundo.inputs[1].default_value = 0.; sol.hide_render = True
    for m in bpy.data.materials:
        e = m.node_tree and m.node_tree.nodes.get('de_noche')
        if e: e.inputs[1].default_value = 5. if ck.MATS[m.name].get('enciende') else 14. if ck.MATS[m.name]['clase'] == 'lampara' else 0.
    for i, (p, m, w, g, r) in enumerate(h.focos): luz('SPOT' if m else 'POINT', f'foco{i}', p, m, energy=w * (160 if m else 60), color=(1, 1, 1), shadow_soft_size=r, **({'spot_size': radians(g), 'spot_blend': .8} if m else {}))
    noc = pasa('DIFFUSE', 128, pass_filter={'DIRECT', 'INDIRECT'})[..., :3].mean(2); noche_max = float(np.percentile(noc[hay], 99.6)) or 1.; ll = lambda v, m: rellena(np.dstack([v, v, v, m.astype(np.float32)]))[..., 0]
    if not lamparas: nz = nn[..., 2]; abierto = (1 + nz) / 2 + (1 - nz) / 2 * .5; amb = (cielo * 1. + reb * .62) / np.maximum(abierto, .3); parte = np.clip(reb * .62 / np.maximum(cielo + reb * .62, .02), 0, 1); F, m0 = junta(amb, vivo); G, _ = junta(parte, vivo); S, ms = junta(sombra, bien); F, G, S = ll(F, m0), ll(G, m0), ll(S, ms)
    Nn, mn = junta(noc, vivo | hay & (noc > .02) if lamparas else vivo); Nn = ll(Nn, mn); np.savez(luces, F=F, G=G, S=S, N=Nn, nm=noche_max, huella=huella); dice('ambiente', *np.percentile(F[mn], (2, 25, 50, 75, 98)).round(2), '; noche', *np.percentile(Nn[mn], (25, 50, 75, 98)).round(3), 'máx', round(noche_max, 2))

# ---- la imagen de la luz ----
medio = lambda v: (v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2]) / 4
celdas = lambda v: v if not filas else np.concatenate([v[:filas], v[filas:]])
def ocho(v): return (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)
hoja = np.concatenate([ocho(F / 1.25), ocho(S), np.concatenate([ocho(medio(G)), ocho(np.sqrt(np.clip(medio(Nn) / noche_max, 0, 1)))], 1)], 0)
guarda_webp(hoja, WEB / f'{nombre}.webp', op('--calidad-imagen', 84))

# ---- la malla ----
usados = [m for m in h.mats if (FM == h.mats.index(m)).any()]; cod = {h.mats.index(m): i for i, m in enumerate(usados)}; assert len(usados) < 128 and len(h.vent) < 255 and len(h.anclas) < 255
capas = dict(piedra=ck.CAPAS, azulejo=list(ck.he.AZULEJOS), fierro=ck.RECORTES, hoja=ck.RECORTES, ventana=[None], agua=ck.CAPAS, lampara=ck.CAPAS); hx = lambda c: [round(int(c[i:i + 2], 16) / 255, 4) for i in (1, 3, 5)]; pal = []
for m in usados: q = ck.MATS[m]; cl = ck.CLASES.index(q['clase']); pal += [*hx(q['c']), cl, *hx(q['c2']), capas[q['clase']].index(q['capa']) if q['clase'] != 'ventana' else int(bool(q.get('enciende'))), *hx(q['cj']), q['rel'], round(1 / q['paso'][0], 4), round(1 / q['paso'][1], 4), 0, 0]
calado = np.array([ck.MATS[m]['clase'] in ('fierro', 'hoja') or m == 'chorro' for m in h.mats])[FM]; orden_ = np.lexsort((np.arange(len(FL)), FL, calado)); tr = []; cortes = []
for c in (False, True):
    for n in (1, 2, 3): sel = orden_[(calado[orden_] == c) & (FL[orden_] == n)]; [tr.append((h.F[f][0], h.F[f][i], h.F[f][i + 1], cod[FM[f]])) for f in sel for i in range(1, len(h.F[f]) - 1)]; cortes.append(len(tr) * 3)
tr = np.array(tr, np.int64); cv = np.zeros(len(P), np.int64); 
for i in range(3): cv[tr[:, i]] = tr[:, 3]
ix = tr[:, :3].ravel(); us, pri = np.unique(ix, return_index=True); us = us[np.argsort(pri)]; nue = np.zeros(len(P), np.int64); nue[us] = np.arange(len(us)); ix = nue[ix]
def octa(n): n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9); q = np.where(n[:, 2:] < 0, (1 - np.abs(n[:, 1::-1])) * np.where(n[:, :2] >= 0, 1, -1), n[:, :2]); return np.round(q * 127).astype(np.int64)
nor = N[us] / np.maximum(np.linalg.norm(N[us], axis=1, keepdims=True), 1e-9); col = [np.round(P[us] * 256).astype(np.int64), np.round(M[us] * 256).astype(np.int64), np.round(UV[us] / RES * 65536).clip(0, 65535).astype(np.int64), octa(nor), cv[us][:, None], np.array(h.VA)[us][:, None], np.array(h.VW)[us][:, None]]; assert max(np.abs(col[0]).max(), np.abs(col[1]).max()) < 32768, 'no cabe'
def planos(d, t, k): z = ((d << 1) ^ (d >> (8 * t.itemsize - 1))).astype(f'<u{t.itemsize}').view('u1').reshape(len(d), -1); return b''.join(z[:, i].tobytes() for i in range(k))   # los bytes bajos juntos y los altos juntos se comprimen mejor
b = b''.join(planos(np.diff(v, prepend=0).astype('<i2'), np.dtype('<i2'), 2) if len(t) > 2 else np.diff(v, prepend=0).astype(t).tobytes() for c, t in zip(col, ('<i2', '<i2', '<u2', 'i1', 'u1', 'u1', 'u1')) for v in c.T) + planos(np.diff(ix, prepend=0).astype('<i4'), np.dtype('<i4'), 3)
cab = dict(nv=len(us), ni=len(ix), cortes=cortes, pal=pal, vent=[round(float(x), 3) for v in h.vent for x in (*v, 0, 0)], anclas=[[round(float(t), 2) for t in q] for q in h.anclas[2:]], plantas=[[p[0], *(round(float(t), 2) for t in p[1:])] for p in h.plantas], focos=[[*(round(float(t), 2) for t in p), round(float(w), 2)] for p, m, w, *_ in h.focos if not m], topes=[[round(float(t), 2) for t in q] for q in h.topes], x=L['x'], y=L['y'], g=L['g'], z=L.get('z'), res=RES, noche=round(noche_max, 3), caja=[round(float(t), 2) for t in (*P[us].min(0), *P[us].max(0))])
j = json.dumps(cab, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); ruta = WEB / f'{nombre}.gz'; ruta.write_bytes(gzip.compress(struct.pack('<I', len(j)) + j + b, 9, mtime=0)); dice('listo:', len(us), 'vértices,', len(ix) // 3, 'triángulos;', ruta.stat().st_size // 1024, 'KB de malla y', (WEB / f'{nombre}.webp').stat().st_size // 1024, 'KB de luz'); sys.stdout.flush(); os._exit(0)
