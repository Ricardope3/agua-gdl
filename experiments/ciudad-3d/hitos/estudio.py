"""Lo que comparten hornear.py y parche.py: la escena de Blender, la luz del mapa, los objetos y las imágenes."""
import bpy, gzip, importlib, json, os, struct, sys, time
from math import pi, sin, cos, tan, radians, atan2, hypot
from pathlib import Path
import numpy as np
import kit, materiales as mt, sitios
from kit import circulo, rect
a = sys.argv[sys.argv.index('--') + 1:]; op = lambda n, d: type(d)(a[a.index(n) + 1]) if n in a else d; T = Path('~/Movies/agua-gdl/ciudad-3d/hitos').expanduser(); T.mkdir(parents=True, exist_ok=True); t0 = time.time(); dice = lambda *x: print(f'[{time.time() - t0:5.1f}s]', *x, flush=True)
AZ, AL = radians(228), radians(40); SOL = np.array([sin(AZ) * cos(AL), cos(AZ) * cos(AL), sin(AL)])   # el sol del mapa: suroeste
def tinta(x): x = x * .74; x = x * (1 + x * .1) / (1 + x * .42) * 1.13; x = np.clip(x, 0, 1) ** (1 / 2.2); return x + (x * x * (3 - 2 * x) - x) * .28   # más clara y con menos contraste que la de la ciudad: la cantera se veía casi negra junto a las casas
def orden(p): return p if sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) > 0 else p[::-1]

# ---- escena ----
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; cy = sc.cycles
try: assert '--cpu' not in a; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in pr.devices]; cy.device = 'GPU'
except (AssertionError, TypeError): cy.device = 'CPU'   # sin tarjeta de gráficos (o con --cpu): mucho más lento
if '--hilos' in a: sc.render.threads_mode = 'FIXED'; sc.render.threads = op('--hilos', 4)
cy.max_bounces = 5; cy.diffuse_bounces = 4; cy.use_adaptive_sampling = False; cy.sample_clamp_indirect = 6; sc.view_settings.view_transform = 'Raw'; sc.render.film_transparent = False
def luz(tipo, nombre, pos=(0, 0, 0), a=None, **k):
    d = bpy.data.lights.new(nombre, tipo); o = bpy.data.objects.new(nombre, d); sc.collection.objects.link(o); o.location = pos
    for q, v in k.items(): setattr(d, q, v)
    if a is not None: from mathutils import Vector; o.rotation_euler = (Vector(a) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    return o
def objeto(h, cuales, nom, uv=None):
    F, M = tuple(zip(*[(f, m) for f, m, r in zip(h.F, h.FM, h.FR) if r in cuales and h.mats[m] not in mt.AIRE])) or ((), ())
    if not F: return None
    me = bpy.data.meshes.new(nom); P = np.array(h.P, np.float32); L = np.fromiter((i for f in F for i in f), np.int32); n = np.fromiter((len(f) for f in F), np.int32); ini = np.r_[0, np.cumsum(n)[:-1]].astype(np.int32); us, L = np.unique(L, return_inverse=True); L = L.astype(np.int32)
    me.vertices.add(len(us)); me.vertices.foreach_set('co', P[us].ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', ini); me.polygons.foreach_set('loop_total', n); me.polygons.foreach_set('material_index', np.array(M, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for nm, d in (('m', np.array(h.M, np.float32)), ('atlas', uv)):
        if d is not None: me.uv_layers.new(name=nm).data.foreach_set('uv', d[us][L].astype(np.float32).ravel())
    me.update(calc_edges=True); me.normals_split_custom_set_from_vertices(np.array(h.N, np.float32)[us].tolist())
    for m in h.mats:
        if m not in bpy.data.materials: raise SystemExit(f'falta el material «{m}»')
        me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
fondo = sol = None
def ambiente():
    global fondo, sol
    mundo = bpy.data.worlds.new('m'); sc.world = mundo; mundo.use_nodes = True; fondo = mundo.node_tree.nodes.get('Background') or mundo.node_tree.nodes.new('ShaderNodeBackground'); fondo.inputs[0].default_value = (.47, .46, .53, 1); fondo.inputs[1].default_value = 1.
    if not mundo.node_tree.nodes.get('World Output'): mundo.node_tree.links.new(fondo.outputs[0], mundo.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
    sol = luz('SUN', 'sol', (0, 0, 0), tuple(-SOL), energy=pi * 1.8, color=(1., .9, .745), angle=radians(.9))
def lee(im): q = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(q); return q.reshape(im.size[1], im.size[0], 4)[::-1]
def dibuja(ancho, alto, mu, ruta, limpia=True):
    # con --cpu, lo grande va en cuatro trozos que se enciman 32 px: quitarle el ruido entero a uno de 2048 pide 6.7 GB
    if '--cpu' not in a or not limpia or ancho * alto < 1.5e6: return dibuja_(ancho, alto, mu, ruta, limpia)
    r = sc.render; r.use_border = r.use_crop_to_border = True; mx, my, sal = ancho // 2, alto // 2, None
    for x0, x1 in ((0, mx), (mx, ancho)):
        for y0, y1 in ((0, my), (my, alto)):
            X0, X1, Y0, Y1 = max(0, x0 - 32), min(ancho, x1 + 32), max(0, y0 - 32), min(alto, y1 + 32); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = X0 / ancho, X1 / ancho, 1 - Y1 / alto, 1 - Y0 / alto
            q = dibuja_(ancho, alto, mu, ruta, limpia); assert q.shape[:2] == (Y1 - Y0, X1 - X0), (q.shape, Y1 - Y0, X1 - X0)
            if sal is None: sal = np.zeros((alto, ancho, q.shape[2]), np.float32)
            sal[y0:y1, x0:x1] = q[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
    r.use_border = r.use_crop_to_border = False; return sal
def dibuja_(ancho, alto, mu, ruta, limpia=True):
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = ancho, alto, 100; cy.samples = mu; cy.use_denoising = limpia; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = str(ruta); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(str(ruta)); im.colorspace_settings.name = 'Non-Color'; q = lee(im); bpy.data.images.remove(im); os.unlink(ruta); return q
def ppm_(q, ruta): q = (np.clip(q[..., :3], 0, 1) * 255 + .5).astype(np.uint8); Path(ruta).write_bytes(b'P6\n%d %d\n255\n' % (q.shape[1], q.shape[0]) + q.tobytes())
def leeppm(p): b = p.read_bytes(); w, h = map(int, b.split(b'\n', 2)[1].split()); return np.frombuffer(b[-w * h * 3:], np.uint8).reshape(h, w, 3)
def camara(ojo, mira, f, ancho, alto, giro=0., sube=0.):   # giro en grados; sube: el centro óptico, en anchos de la foto (las enderezadas no lo traen en medio)
    from mathutils import Vector, Quaternion
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = ojo; o.rotation_euler = ((Vector(mira) - Vector(ojo)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), radians(giro))).to_euler(); c.sensor_fit = 'HORIZONTAL'; c.angle = radians(f); c.shift_y = sube; c.clip_end = 5000; sc.camera = o
def pon_sol(rumbo, alto):   # solo para comparar con una foto de otra hora
    from mathutils import Vector; r, q = radians(rumbo), radians(alto); sol.rotation_euler = Vector((-sin(r) * cos(q), -cos(r) * cos(q), -sin(q))).to_track_quat('-Z', 'Y').to_euler(); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('relleno')]
def nublado(): sol.data.energy = pi * .5; sol.data.color = (1., .97, .93); sol.data.angle = radians(40); fondo.inputs[0].default_value = (.93, .95, 1., 1)   # la luz de casi todas las fotos aéreas: para comparar colores
def rellena_luz(l):   # luz suave de día. (hacia dónde va, fuerza, color): para una fachada que da la espalda al sol. (dónde está, fuerza, color, tamaño): para la sombra de un estadio techado; mira solo hacia arriba y no se apaga con la distancia
    for i, (d, w, c, *r) in enumerate(l):
        if not r: luz('SUN', f'relleno{i}', (0, 0, 0), d, energy=w, color=c, angle=radians(75)); continue
        t = luz('SPOT', f'cuenco{i}', d, (d[0], d[1], d[2] + 1), energy=w * 4 * pi ** 2, color=c, spot_size=pi, spot_blend=.04, shadow_soft_size=r[0]).data; t.use_nodes = True; n = t.node_tree; q = n.nodes.new('ShaderNodeLightFalloff'); q.inputs['Strength'].default_value = 1.; n.links.new(q.outputs['Constant'], next(k for k in n.nodes if k.type == 'EMISSION').inputs['Strength'])
def de_noche(si, focos=()):
    sol.hide_render = bool(si); [setattr(o, 'hide_render', bool(si)) for o in bpy.data.objects if o.name.startswith(('relleno', 'cuenco'))]; fondo.inputs[1].default_value = .05 if si else 1.
    for q, v in mt.NOCHE: q.inputs['Strength'].default_value = v if si else 0.
    if si and not bpy.data.objects.get('foco0'):
        for i, l in enumerate(focos): p, m, col, w, *r = l; luz('SPOT', f'foco{i}', p, m, energy=w, color=col, spot_size=radians(r[0] if r else 90), spot_blend=.7, shadow_soft_size=r[1] if len(r) > 1 else .6)
    for o in bpy.data.objects:
        if o.name.startswith('foco'): o.hide_render = not si
def rellena(s):
    """Los huecos del atlas toman el color de lo que tienen cerca: sin costuras oscuras al reducir la textura, y comprime mejor."""
    c, m = s[..., :3] * (s[..., 3:] > .5), (s[..., 3:] > .5).astype(np.float32); C, N = [c], [m]
    while C[-1].shape[0] > 1: q = lambda v: v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2]; c, m = q(C[-1]), q(N[-1]); e = np.maximum(m, 1e-9); C.append(np.where(m > 0, c / e, 0)); N.append((m > 0).astype(np.float32))
    r = C[-1]
    for c, m in zip(C[-2::-1], N[-2::-1]): r = np.where(m > 0, c, r.repeat(2, 0).repeat(2, 1))
    return r
