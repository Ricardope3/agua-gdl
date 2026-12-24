"""Modela, alumbra y hornea un monumento.  blender -b --factory-startup -P hornear.py -- NOMBRE [opciones]
  --vista X,Y    solo dibuja esas vistas del módulo (VISTAS) en TRABAJO/NOMBRE-X.jpg, para compararlas con una foto; --noche con los focos (acaba en -n); --escala N, N veces más grandes; --nublado con cielo gris, como en las fotos; --sol RUMBO,ALTURA con el sol a la hora de la foto; --recorte x,y,ancho,alto, solo ese pedazo, en fracciones desde arriba a la izquierda (acaba en -r)
  --caras        en rojo las caras que miran hacia adentro
  --area         en qué materiales se va el atlas;  --liso  sin tramas, como queda en el atlas
  --res N --muestras N   atlas y calidad (2048, 160);  --sin-noche   --sin-parche   --solo-parche   --solo-malla (sin hornear)
Escribe en TRABAJO (~/Movies/agua-gdl/ciudad-3d/hitos) la malla .gz y las texturas sin comprimir; «publica.py» las pasa a web/hitos."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from estudio import *
nombre = a[0]; RES, MU = op('--res', 2048), op('--muestras', 160); mod = importlib.import_module(nombre)
mt.basicos(); getattr(mod, 'materiales', lambda m: None)(mt); ambiente(); rellena_luz(getattr(mod, 'RELLENO', ())); FOCOS = getattr(mod, 'LUCES', [])
h = kit.Hito(); mod.modela(h); tris = sum(len(f) - 2 for f in h.F); dice(nombre, len(h.P), 'vértices,', tris, 'triángulos,', len(h.cartas), 'cartas'); UV, ppm = h.empaca(RES); dice('atlas', RES, f'{ppm:.1f} px por metro')
A = objeto(h, (False,), 'unicas', UV); B = objeto(h, (True,), 'copias', UV)
suelo = kit.Hito(); getattr(mod, 'suelo', lambda s: s.tapa(kit.rect(-400, -400, 400, 400), 0, 'plaza'))(suelo); S = objeto(suelo, (False, True), 'suelo'); vec = kit.Hito(); getattr(mod, 'vecinos', lambda v: None)(vec); N = objeto(vec, (False, True), 'vecinos'); dice('escena lista')
if '--caras' in a:
    for m in bpy.data.materials:
        if m.get('listo'): t = m.node_tree; o = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); s = o.inputs[0].links[0].from_socket; g = t.nodes.new('ShaderNodeNewGeometry'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 0, 1); e.inputs[1].default_value = 3; x = t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(s, x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
if '--area' in a:   # en qué se va el atlas
    c = np.array(h.cartas); ar = (c[:, 2] - c[:, 0]) * (c[:, 3] - c[:, 1]) * c[:, 4] ** 2; q = {}
    for m, k in {(h.mats[m], h.K[f[0]]) for f, m in zip(h.F, h.FM)}: q[m] = q.get(m, 0) + ar[k]
    print(*(f'{m} {v:.0f}' for m, v in sorted(q.items(), key=lambda z: -z[1])), sep=', '); print('mayores:', *(f'{h.mats[m]} {v:.0f}' for v, m in sorted({(round(ar[h.K[f[0]]]), m) for f, m in zip(h.F, h.FM)}, reverse=True)[:14]), sep=', '); sys.stdout.flush(); os._exit(0)
if '--liso' in a: mt.alisa(True)
if '--nublado' in a: nublado()
if '--sol' in a: pon_sol(*map(float, op('--sol', '').split(',')))
if '--vista' in a:
    for q in op('--vista', '').split(','):
        v = mod.VISTAS[q]; W, H = (int(t * float(op('--escala', '1'))) for t in v.get('tam', (960, 540))); camara(v['ojo'], v['mira'], v['f'], W, H, v.get('giro', 0.), v.get('sube', 0.)); de_noche('--noche' in a, FOCOS); z = sc.render; rec = [float(t) for t in op('--recorte', '').split(',') if t]; z.use_border = z.use_crop_to_border = bool(rec); nom = f'{nombre}-{q}' + ('-n' if '--noche' in a else '') + ('-r' if rec else '')
        if rec: x, y, w, k = rec; z.border_min_x, z.border_max_x, z.border_min_y, z.border_max_y = x, x + w, 1 - y - k, 1 - y
        s = dibuja(W, H, op('--muestras', 24), T / f'v{os.getpid()}.exr'); s = tinta(s[..., :3]); ppm_(s, T / f'v{os.getpid()}.ppm'); os.system(f"ffmpeg -v error -y -i '{T}/v{os.getpid()}.ppm' -q:v 3 '{T}/{nom}.jpg'; rm '{T}/v{os.getpid()}.ppm'"); dice('vista', T / f'{nom}.jpg')
    os._exit(0)   # sin esperar a que Metal acabe de compilar

# ---- horno ----
def hornea(o, res, mu):
    im = bpy.data.images.new('horno', res, res, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'
    for m in o.data.materials: t = m.node_tree; q = t.nodes.get('horno') or t.nodes.new('ShaderNodeTexImage'); q.name = 'horno'; q.image = im; t.nodes.active = q; [setattr(z, 'select', z == q) for z in t.nodes]
    o.data.uv_layers.active = o.data.uv_layers['atlas']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; cy.samples = mu; cy.use_denoising = False; cy.use_light_tree = not any(q.name.startswith('cuenco') and not q.hide_render for q in bpy.data.objects); b = sc.render.bake; b.margin = 6; b.margin_type = 'EXTEND'; b.use_clear = True; bpy.ops.object.bake(type='COMBINED'); s = lee(im).copy(); bpy.data.images.remove(im); return rellena(s)
def cintas(h, P, U, M, tr, caras):
    """Los cables (h.cables: primer vértice, el que sigue al último y si es grueso) se van como cintas de cuatro vértices sobre su eje: el visor las abre hacia la cámara y nunca las deja más delgadas que un pixel. En M va hacia dónde sube el cable; la trama es 200 + lado + 2 si es grueso."""
    from estudio import SOL; X = np.array(h.P); p, u, m, t, c = [P], [U], [M], [tr], list(caras); n = len(P); e = getattr(mod, 'ESCALA', 1)
    for a, b, g in h.cables:
        k = (b - a) // 2; r = [X[a:a + k], X[a + k:b]]; o = [q[:-1].mean(0) for q in r]; w = [((q - x) / np.linalg.norm(q - x, axis=1)[:, None]) @ np.array(SOL) for q, x in zip(r, o)]; j = int(np.argmin(np.abs(w[0] - .45))); d = o[1] - o[0]; assert d[2] > .5, 'cable acostado'
        for x, i in ((o[0], a + j), (o[1], a + k + j)):
            for l in (0, 1): p.append(np.round(x * 100 / e).astype(np.int64)[None]); u.append(U[i][None]); m.append(np.round(d[:2] / d[2] * 1000).astype(np.int64)[None]); t.append(np.array([200 + l + 2 * g]))
        c.append((n, n + 1, n + 3, n + 2)); n += 4
    return np.concatenate(p), np.concatenate(u), np.concatenate(m), np.concatenate(t), c
def guarda(h, UV, nom):
    """Malla por columnas y con diferencias, para que gzip la apriete: x y z (cm), UV del atlas (16 bits), UV en cm y número de la trama que dibuja el visor, índices."""
    us = [m for m in h.mats if m in mt.TRAMAS]; num = {m: i + 1 for i, m in enumerate(us)} | {m: 240 for m in mt.HOJAS} | mt.AIRE | mt.VIVA; tr = np.zeros(len(h.P), np.int64)
    for f, m in zip(h.F, h.FM):
        k = num.get(h.mats[m], 0)
        if k: tr[list(f)] = k
    e = getattr(mod, 'ESCALA', 1); P = np.round(np.array(h.P) * 100 / e).astype(np.int64); M = np.where((tr[:, None] > 0) & (tr[:, None] != 240), np.round(np.array(h.M, float) * 100), 0).astype(np.int64); U = np.round(np.clip(UV, 0, 1) * 65535).astype(np.int64); caras = [f for f, m in zip(h.F, h.FM) if h.mats[m] != getattr(h, 'cable', '')]
    if hasattr(h, 'cables'): P, U, M, tr, caras = cintas(h, P, U, M, tr, caras)
    assert max(np.abs(P).max(), np.abs(M).max()) < 32000, 'más de 320 m: pon ESCALA en el módulo o cambia el origen de la trama'
    Q, inv = np.unique(np.c_[P, U, M, tr], axis=0, return_inverse=True); inv = inv.ravel(); I = np.array([(inv[f[0]], inv[f[i]], inv[f[i + 1]]) for f in caras for i in range(1, len(f) - 1)]); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    _, pri = np.unique(I.ravel(), return_index=True); orden = I.ravel()[np.sort(pri)]; nuevo = np.full(len(Q), -1, np.int64); nuevo[orden] = np.arange(len(orden)); Q = Q[orden]; I = nuevo[I].ravel()   # en el orden en que se usan: comprime mejor
    dif = lambda v, t: np.diff(v, prepend=0).astype(t).tobytes(); b = struct.pack('<II', len(Q), len(I)) + b''.join(dif(Q[:, i], '<i2') for i in range(3)) + b''.join(dif(Q[:, i], '<u2') for i in (3, 4)) + b''.join(dif(Q[:, i], '<i2') for i in (5, 6)) + dif(Q[:, 7], '<i1') + dif(I, '<i4'); g = gzip.compress(b, 9, mtime=0); (T / f'{nom}.gz').write_bytes(g)
    json.dump(dict(vertices=len(Q), indices=len(I), escala=e, alto=round(float(P[:, 2].max()) * e / 100, 1), radio=round(float(np.hypot(P[:, 0], P[:, 1]).max()) * e / 100, 1), tramas=[mt.TRAMAS[m] for m in us]), open(T / f'{nom}.json', 'w')); dice('malla', nom, len(Q), 'vértices,', len(I) // 3, 'triángulos,', len(g) // 1024, 'KB; tramas:', *us)
def lejana(h, UV, nom, paso=getattr(mod, 'CUADRO', 4.5)):
    """La versión de lejos: los volúmenes sencillos de «lejos» del módulo, en cuadros de unos metros; el color de cada uno es el promedio de lo que el modelo completo enseña ahí."""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    if not hasattr(mod, 'lejos'): return dice('sin versión de lejos')
    P = np.array(h.P); U = np.array(UV); J = np.array([(f[0], f[i], f[i + 1]) for f, m in zip(h.F, h.FM) if h.mats[m] not in mt.AIRE for i in range(1, len(f) - 1)]); arbol = BVHTree.FromPolygons(P.tolist(), J.tolist()); q = kit.Hito(); mod.lejos(q); X = np.array(q.P); pts, tri = [], []
    for f in q.F:
        if len(f) == 4:
            a, b, c, d = X[list(f)]; nu = max(1, round(max(np.linalg.norm(b - a), np.linalg.norm(c - d)) / paso)); nv = max(1, round(max(np.linalg.norm(d - a), np.linalg.norm(c - b)) / paso)); o = len(pts); s, r = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); s, r = s[..., None], r[..., None]; pts += list(((1 - r) * ((1 - s) * a + s * b) + r * ((1 - s) * d + s * c)).reshape(-1, 3))
            for j in range(nv):
                for i in range(nu): k = o + j * (nu + 1) + i; tri += [(k, k + 1, k + nu + 2), (k, k + nu + 2, k + nu + 1)]
        else:
            o = len(pts); pts += list(X[list(f)]); tri += [(o, o + i, o + i + 1) for i in range(1, len(f) - 1)]
    p, inv = np.unique(np.round(np.array(pts) * 100).astype(int), axis=0, return_inverse=True); I = inv.ravel()[np.array(tri)]; p = p / 100.; nn = np.cross(p[I[:, 1]] - p[I[:, 0]], p[I[:, 2]] - p[I[:, 0]]); l = np.linalg.norm(nn, axis=1); I, nn, l = I[l > 1e-3], nn[l > 1e-3], l[l > 1e-3]; nn = nn / l[:, None]
    az = np.random.default_rng(3); NM = 20; s, r = az.random((2, len(I), NM)); f = s + r > 1; s[f], r[f] = 1 - s[f], 1 - r[f]; S = p[I[:, 0]][:, None] + s[..., None] * (p[I[:, 1]] - p[I[:, 0]])[:, None] + r[..., None] * (p[I[:, 2]] - p[I[:, 0]])[:, None]; uv = np.full((len(I), NM, 2), np.nan)
    for i in range(len(I)):
        no = Vector(nn[i])
        for j in range(NM):
            z = Vector(S[i, j]) + no * 2.2; k = None
            for _ in range(5):
                lo, n1, k, dd = arbol.ray_cast(z, -no, 6.)
                if k is None or n1.dot(no) > .05: break
                z = lo - no * .01; k = None
            if k is None: lo, n1, k, dd = arbol.find_nearest(Vector(S[i, j]))
            A, B, C = P[J[k]]; v0, v1, v2 = B - A, C - A, np.array(lo) - A; e = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; D = e[0] * e[2] - e[1] ** 2
            if D > 1e-14: b1, b2 = (e[2] * e[3] - e[1] * e[4]) / D, (e[0] * e[4] - e[1] * e[3]) / D; a0, a1, a2 = U[J[k]]; uv[i, j] = a0 + b1 * (a1 - a0) + b2 * (a2 - a0)
    cs = []
    for x in ('', '-n'):
        im = leeppm(T / f'{nom}{x}.ppm'); re = im.shape[0]; X = np.clip(np.nan_to_num(uv) * re, 0, re - 1).astype(int); c = im[re - 1 - X[..., 1], X[..., 0]].astype(float); c = np.where(np.isnan(uv[..., :1]), np.nan, c) ** 2.2; cs.append(np.nan_to_num(np.nanmean(c, axis=1) ** (1 / 2.2), nan=120).round().astype(np.uint8))
    np.savez(T / f'{nom}-l.npz', P=np.round(p * 100 / getattr(mod, 'ESCALA', 1)).astype(int), I=I, D=cs[0], N=cs[1]); dice('de lejos', len(I), 'triángulos,', len(p), 'vértices')
dia = None
if '--solo-malla' in a: guarda(h, UV, nombre); lejana(h, UV, nombre); sys.stdout.flush(); os._exit(0)
if '--solo-parche' not in a:
    mt.alisa(True); de_noche(False); dia = tinta(hornea(A, RES, MU)); ppm_(dia, T / f'{nombre}.ppm'); dice('día horneado')
    if '--sin-noche' not in a: de_noche(True, FOCOS); n = tinta(hornea(A, RES, MU)); ppm_(dia * [.25, .30, .47] * .75 + n, T / f'{nombre}-n.ppm'); dice('noche horneada')
    guarda(h, UV, nombre); lejana(h, UV, nombre)
sys.stdout.flush(); os._exit(0)
