"""Aclara la sombra de un monumento recién horneado. El piso es la sombra de papel del mapa: el color a pleno sol por (.72, .655, .685). Lo que queda debajo se acerca a él sin emparejarse, de modo que lo negro llega a cuatro décimas del piso y un portal o una cornisa siguen teniendo fondo. Si el monumento trae `hondo(P)`, oscurece además de día lo que esa función diga, como un portal; la noche no se toca. No hornea otra vez la luz, sólo el color, que tarda segundos.
  blender -b --factory-startup -P papel.py -- NOMBRE [--res 2048]      justo después de hornear.py y una sola vez; luego, «hornear.py -- NOMBRE --res … --solo-malla», para la versión de lejos, y publica.py"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from estudio import *
nombre = a[0]; RES = op('--res', 2048); mod = importlib.import_module(nombre); mt.basicos(); getattr(mod, 'materiales', lambda m: None)(mt); ambiente()
h = kit.Hito(); mod.modela(h); UV, _ = h.empaca(RES)
# el atlas tiene que ser el mismo con el que se horneó
b = gzip.decompress((T / f'{nombre}.gz').read_bytes()); nv = struct.unpack_from('<I', b)[0]; uv = np.stack([np.cumsum(np.frombuffer(b, '<u2', nv, 8 + 6 * nv + 2 * nv * k).astype(np.int64)) & 65535 for k in (0, 1)], 1); mio = set(map(tuple, np.round(np.clip(UV, 0, 1) * 65535).astype(int).tolist())); fuera = sum(not any((x + i, y + j) in mio for i in (-1, 0, 1) for j in (-1, 0, 1)) for x, y in uv.tolist()); assert not fuera, f'{fuera} de {nv} vértices no caen donde se hornearon: ¿otro --res, o cambió el modelo?'
import hashlib; ya = T / f'{nombre}-papel.txt'; huella = lambda: hashlib.sha1((T / f'{nombre}.ppm').read_bytes()).hexdigest(); assert not ya.exists() or ya.read_text() != huella(), 'ya se aclaró: hornéalo de nuevo primero'
dia = leeppm(T / f'{nombre}.ppm').astype(np.float32) / 255; assert dia.shape[0] == RES, dia.shape; mt.alisa(True)
o = objeto(h, (False,), 'unicas', UV); im = bpy.data.images.new('color', RES, RES, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0); im.colorspace_settings.name = 'Non-Color'
for m in o.data.materials: t = m.node_tree; q = t.nodes.new('ShaderNodeTexImage'); q.image = im; t.nodes.active = q; [setattr(z, 'select', z == q) for z in t.nodes]
o.data.uv_layers.active = o.data.uv_layers['atlas']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; cy.samples = 8; cy.use_denoising = False; k = sc.render.bake; k.margin = 6; k.margin_type = 'EXTEND'; k.use_clear = True
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}); color = rellena(lee(im).copy()); dice('color horneado, medio', color.mean((0, 1)).round(3))
PLENO = np.array([1.63, 1.50, 1.39]); piso = tinta(color * PLENO) * np.array([.72, .655, .685]); r = dia / np.maximum(piso, 1e-3); nuevo = np.where(r < 1, piso * (.42 + .58 * r), dia).astype(np.float32); sube = nuevo - dia
if hasattr(mod, 'hondo'): cy.samples = 1; bpy.ops.object.bake(type='POSITION'); P = lee(im)[..., :3]; v = np.array([w.co for w in o.data.vertices]); assert np.abs(P.max((0, 1)) - v.max(0)).max() < .5, 'la posición horneada no es la del modelo'; f = mod.hondo(P.astype(np.float64)); assert (f < .7).mean() > .01, 'la sombra honda casi no cayó en ningún punto'; nuevo *= f[..., None].astype(np.float32); dice(f'sombra honda en {(f < .95).mean():.1%} de los puntos')
dice(f'suben {(sube.max(2) > .02).mean():.0%} de los puntos; de esos, {np.median(sube.max(2)[sube.max(2) > .02]) if (sube.max(2) > .02).any() else 0:.2f} de 1 a la mitad')
ppm_(nuevo, T / f'{nombre}.ppm'); ya.write_text(huella()); p = T / f'{nombre}-n.ppm'
if p.exists(): ppm_(leeppm(p) / 255. + sube * [.25, .30, .47] * .75, p)
sys.stdout.flush(); os._exit(0)
