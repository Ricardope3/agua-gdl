"""Modela, alumbra y hornea una casona.  blender -b --factory-startup -P casona_hornea.py -- NOMBRE [opciones]
  --vista X,Y   solo dibuja esas vistas del módulo en ~/Movies/agua-gdl/ciudad-3d/casonas/NOMBRE-X.jpg; --noche, --nublado, --sol RUMBO,ALTURA, --escala N, --recorte x,y,w,h y --muestras N, como en hornear.py
  --caras       en rojo las caras que miran hacia adentro;  --cuenta  triángulos por función"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from estudio import *
import casona_kit as ck
T = Path('~/Movies/agua-gdl/ciudad-3d/casonas').expanduser(); T.mkdir(parents=True, exist_ok=True); nombre = a[0]; mod = importlib.import_module('casona_' + nombre)
mt.basicos(); mod.materiales(mt); ambiente(); FOCOS = getattr(mod, 'LUCES', []); h = ck.Casona()
if '--cuenta' in a:   # en qué función se van los triángulos
    import collections; cu = collections.Counter(); f0 = ck.Casona.f
    def f(s, ix, m, f0=f0): n = sys._getframe(1); [n := n.f_back for _ in range(12) if n.f_code.co_filename != mod.__file__ and n.f_back]; cu[f'{n.f_code.co_name}:{n.f_lineno}'] += len(ix) - 2; return f0(s, ix, m)
    ck.Casona.f = f
mod.modela(h); tris = sum(len(f) - 2 for f in h.F); dice(nombre, len(h.P), 'vértices,', tris, 'triángulos (', sum(len(f) - 2 for f, r in zip(h.F, h.FR) if not r), 'sin contar copias),', len(h.cartas), 'cartas')
if '--cuenta' in a: print(*(f'{v:6d} {k}' for k, v in cu.most_common(40)), sep='\n'); sys.stdout.flush(); os._exit(0)
A = objeto(h, (False, True), 'casona'); suelo = kit.Hito(); mod.suelo(suelo); S = objeto(suelo, (False, True), 'suelo')
if '--caras' in a:
    for m in bpy.data.materials:
        if m.get('listo'): t = m.node_tree; o = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); s = o.inputs[0].links[0].from_socket; g = t.nodes.new('ShaderNodeNewGeometry'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 0, 1); e.inputs[1].default_value = 3; x = t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(s, x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
if '--nublado' in a: nublado()
if '--sol' in a: pon_sol(*map(float, op('--sol', '').split(',')))
if '--vista' in a:
    for q in op('--vista', '').split(','):
        v = mod.VISTAS[q]; W, H = (int(t * float(op('--escala', '1'))) for t in v.get('tam', (960, 540))); camara(v['ojo'], v['mira'], v['f'], W, H, v.get('giro', 0.), v.get('sube', 0.)); de_noche('--noche' in a, FOCOS); z = sc.render; rec = [float(t) for t in op('--recorte', '').split(',') if t]; z.use_border = z.use_crop_to_border = bool(rec); nom = f'{nombre}-{q}' + ('-n' if '--noche' in a else '') + ('-r' if rec else '')
        if rec: x, y, w, k = rec; z.border_min_x, z.border_max_x, z.border_min_y, z.border_max_y = x, x + w, 1 - y - k, 1 - y
        s = dibuja(W, H, op('--muestras', 24), T / f'v{os.getpid()}.exr'); s = tinta(s[..., :3]); ppm_(s, T / f'v{os.getpid()}.ppm'); os.system(f"ffmpeg -v error -y -i '{T}/v{os.getpid()}.ppm' -q:v 3 '{T}/{nom}.jpg'; rm '{T}/v{os.getpid()}.ppm'"); dice('vista', T / f'{nom}.jpg')
sys.stdout.flush(); os._exit(0)
