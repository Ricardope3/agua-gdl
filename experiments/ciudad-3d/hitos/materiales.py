"""Los materiales de los monumentos: nodos de Blender hechos con código, sin fotos. Colores a ojo, comparados con fotos de Wikimedia Commons.
UV «m»: metros a lo largo del muro y altura. NOCHE junta los nodos que solo alumbran de noche."""
import bpy, numpy as np
NOCHE = []
TRAMAS, PATRON, MOTAS = {}, [], []   # sillares, ladrillos y azulejos: el visor los dibuja en vivo; en el atlas solo va su color medio con la luz
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c) + (1.,)
class Red:
    def __init__(s, nombre): s.m = bpy.data.materials.new(nombre); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.m['listo'] = True
    def n(s, tipo, ent=None, **prop):
        q = s.t.nodes.new('ShaderNode' + tipo)
        for k, v in prop.items(): setattr(q, k, v)
        for k, v in (ent or {}).items():
            e = q.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, e)
            else: e.default_value = v
        return q
    def uv(s): return s.n('UVMap', uv_map='m').outputs[0]
    def pos(s): return s.n('NewGeometry').outputs['Position']
    def op(s, o, a, b=0., c=0., fija=False): q = s.n('Math', {0: a, 1: b, 2: c}, operation=o, use_clamp=fija); return q.outputs[0]
    def rango(s, v, a, b, c, d): q = s.n('MapRange', {'Value': v, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, clamp=True); return q.outputs[0]
    def escala(s, v, e): return s.n('Mapping', {'Vector': v, 'Scale': e}).outputs[0]
    def ruido(s, v, e, det=4., asp=.55): return s.n('TexNoise', {'Vector': v, 'Scale': e, 'Detail': det, 'Roughness': asp}, noise_dimensions='3D').outputs[0]
    def mezcla(s, f, a, b, modo='MIX'): q = s.n('Mix', data_type='RGBA', blend_type=modo, clamp_factor=True); e = q.inputs; [s.t.links.new(v, e[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(e[i], 'default_value', v) for i, v in ((0, f), (6, a), (7, b))]; return q.outputs[2]
    def por(s, col, *fs):
        for f in fs: q = s.n('VectorMath', {0: col, 'Scale': f}, operation='SCALE'); col = q.outputs[0]
        return col
    def ao(s, d, a=.25, b=.95, c=.5): return s.rango(s.n('AmbientOcclusion', {'Distance': d}, samples=12).outputs['AO'], a, b, c, 1.)
    def costra(s, k): z = s.n('SeparateXYZ', {0: s.n('NewGeometry').outputs['Normal']}).outputs[2]; return s.op('SUBTRACT', 1., s.op('MULTIPLY', k, s.op('MULTIPLY', s.rango(z, .3, .85, 0., 1.), s.rango(s.ruido(s.pos(), 1.1, 5., .65), .36, .56, .15, 1.))))   # lo que mira al cielo se ennegrece a manchas
    def fin(s, col, alto=None, fuerza=.3, dist=.05, luz=None, brillo=0.):
        e = {'Color': col, 'Roughness': .5}
        if alto is not None: e['Normal'] = s.n('Bump', {'Height': alto, 'Strength': fuerza, 'Distance': dist}).outputs[0]
        sh = s.n('BsdfDiffuse', e).outputs[0]
        if luz: q = s.n('Emission', {'Color': luz, 'Strength': 0.}); NOCHE.append((q, brillo)); sh = s.n('AddShader', {0: sh, 1: q.outputs[0]}).outputs[0]
        s.t.links.new(sh, s.n('OutputMaterial').inputs[0]); return s.m

def trama(nombre, b, c1, c2, cj, largo, alto, junta, tipo=1):
    c1, c2, cj = (np.array(lin(c)[:3]) for c in (c1, c2, cj)); q = 1 - (1 - junta / alto) * (1 - junta / largo); m = (c1 + c2) / 2 * (1 - q) + cj * q; TRAMAS[nombre] = [round(largo, 3), round(alto, 3), round(junta, 3), tipo] + [round(float(v), 3) for c in (c1, c2, cj) for v in (c / m) ** (1 / 2.2)]; PATRON.append((b, m, [tuple(b.inputs[k].default_value) for k in ('Color1', 'Color2', 'Mortar')]))
def sueltas(c1, c2, mota, parte): return [round(parte, 3)] + [round(float(v), 3) for v in (np.array(lin(mota)[:3]) / ((np.array(lin(c1)[:3]) + np.array(lin(c2)[:3])) / 2)) ** (1 / 2.2)]
def alisa(si):
    for s in MOTAS: s.inputs[1].default_value = 0. if si else 1.
    for b, m, v in PATRON:
        for k, c in zip(('Color1', 'Color2', 'Mortar'), v): b.inputs[k].default_value = tuple(m) + (1.,) if si else c
        if 'j' not in b: b['j'] = b.inputs['Mortar Size'].default_value
        b.inputs['Mortar Size'].default_value = 0. if si else b['j']
def piedra(nombre, c1, c2, junta, alto=.5, largo=1., j=.03, mancha=.28, veta=.25, sucio=.5, grano=.14, bump=.35, tono=None, cerca=1.2, tipo=1, mota=None, cuanta=.09):
    r = Red(nombre); uv, p = r.uv(), r.pos(); b = r.n('TexBrick', {'Vector': uv, 'Color1': lin(c1), 'Color2': lin(c2), 'Mortar': lin(junta), 'Scale': 1., 'Mortar Size': j, 'Mortar Smooth': .35, 'Bias': 0., 'Brick Width': largo, 'Row Height': alto}, offset=.5, offset_frequency=2, squash=1.); trama(nombre, b, c1, c2, junta, largo, alto, j, tipo)
    g = r.ruido(p, 4.5, 6., .65); col = b.outputs[0]
    junta_ = b.outputs[1]
    if tipo == 2:   # mampostería: piedras sin hiladas, como las dibuja el visor; al hornear se apaga
        v = r.escala(uv, (1 / largo, 1 / alto, 1.)); w = r.n('VectorMath', {0: r.n('TexNoise', {'Vector': v, 'Scale': 2.1, 'Detail': 1.}).outputs['Color'], 1: (.5, .5, .5)}, operation='SUBTRACT').outputs[0]   # orillas chuecas
        v = r.n('VectorMath', {0: v, 1: r.n('VectorMath', {0: w, 'Scale': .5}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]; k = dict(voronoi_dimensions='2D'); e = {'Vector': v, 'Scale': 1., 'Randomness': .7}; q = r.n('SeparateColor', {0: r.n('TexVoronoi', e, feature='F1', **k).outputs['Color']}); d = r.n('TexVoronoi', e, feature='DISTANCE_TO_EDGE', **k).outputs[0]
        junta_ = r.rango(d, .35 * j / alto, .7 * j / alto, 1., 0.); si = r.n('Math', {0: 1., 1: 1.}, operation='MULTIPLY'); MOTAS.append(si); pie = r.mezcla(r.op('MULTIPLY', q.outputs[0], q.outputs[0]), lin(c1), lin(c2))
        if mota: pie = r.mezcla(r.op('GREATER_THAN', q.outputs[1], 1 - cuanta), pie, lin(mota)); TRAMAS[nombre] += sueltas(c1, c2, mota, cuanta)
        pie = r.por(pie, r.rango(q.outputs[2], 0., 1., .82, 1.16)); col = r.mezcla(si.outputs[0], col, r.mezcla(junta_, pie, lin(junta))); junta_ = r.op('MULTIPLY', junta_, si.outputs[0])
    if tono: col = r.mezcla(r.rango(r.ruido(p, .33, 3.), .5, .66, 0., .75), col, lin(tono))   # sillares de otro banco
    if mota and tipo != 2:   # y piedras sueltas más oscuras
        u = r.n('SeparateXYZ', {0: uv}); f = r.op('FLOOR', r.op('DIVIDE', u.outputs[1], alto), 0.); c = r.op('FLOOR', r.op('ADD', r.op('DIVIDE', u.outputs[0], largo), r.op('MULTIPLY', r.op('SUBTRACT', 1., r.op('FLOORED_MODULO', f, 2.)), .5)), 0.)
        q = r.n('TexWhiteNoise', {'Vector': r.n('CombineXYZ', {0: c, 1: f}).outputs[0]}, noise_dimensions='2D').outputs[0]; s = r.n('Math', {0: r.op('GREATER_THAN', q, 1 - cuanta), 1: 1.}, operation='MULTIPLY'); MOTAS.append(s); col = r.mezcla(r.op('MULTIPLY', s.outputs[0], r.op('SUBTRACT', 1., b.outputs[1])), col, lin(mota)); TRAMAS[nombre] += sueltas(c1, c2, mota, cuanta)
    col = r.por(col, r.rango(g, .3, .7, 1 - grano, 1 + grano), r.rango(r.ruido(p, .16, 5.), .36, .64, 1 - mancha, 1.06), r.rango(r.ruido(r.escala(p, (1.3, 1.3, .07)), 1., 5.), .45, .72, 1., 1 - veta), r.ao(cerca, .2, .92, 1 - sucio))
    return r.fin(col, r.op('ADD', r.op('MULTIPLY', junta_, -1.), r.op('MULTIPLY', g, .5)), bump, .05)
def liso(nombre, c, c2=None, grano=.1, mancha=.15, sucio=.4, bump=.12, veta=.12, cerca=1., luz=None, brillo=0., costra=0.):
    r = Red(nombre); p = r.pos(); g = r.ruido(p, 5., 5.); col = r.mezcla(r.rango(r.ruido(p, .5, 4.), .4, .6, 0., 1.), lin(c), lin(c2 or c))
    return r.fin(r.por(col, r.rango(g, .3, .7, 1 - grano, 1 + grano), r.rango(r.ruido(p, .2, 4.), .38, .62, 1 - mancha, 1.05), r.rango(r.ruido(r.escala(p, (1.6, 1.6, .08)), 1., 4.), .45, .72, 1., 1 - veta), r.ao(cerca, .2, .92, 1 - sucio), *([r.costra(costra)] if costra else [])), g, bump, .04, lin(luz) if luz else None, brillo)
def azulejo(nombre, c1, c2, junta='#8a8468', lado=.22, mota=None, cuanta=.5, sucio=.35, mancha=.18):
    r = Red(nombre); uv, p = r.uv(), r.pos(); b = r.n('TexBrick', {'Vector': uv, 'Color1': lin(c1), 'Color2': lin(c2), 'Mortar': lin(junta), 'Scale': 1., 'Mortar Size': lado * .06, 'Mortar Smooth': .2, 'Bias': 0., 'Brick Width': lado, 'Row Height': lado}, offset=.5, offset_frequency=2, squash=1.); col = b.outputs[0]; trama(nombre, b, c1, c2, junta, lado, lado, lado * .06, 3 if mota else 1); TRAMAS[nombre] += sueltas(c1, c2, mota, cuanta * .3) if mota else []
    if mota:   # piezas sueltas repuestas con otro color
        q = r.n('TexWhiteNoise', {'Vector': r.n('VectorMath', {0: r.n('VectorMath', {0: uv, 'Scale': 1 / lado}, operation='SCALE').outputs[0]}, operation='FLOOR').outputs[0]}, noise_dimensions='2D').outputs[0]; s = r.n('Math', {0: r.op('GREATER_THAN', q, 1 - cuanta * .3), 1: 1.}, operation='MULTIPLY'); MOTAS.append(s); col = r.mezcla(r.op('MULTIPLY', s.outputs[0], r.rango(r.ruido(p, .35, 3.), .42, .62, .15, 1.)), col, lin(mota))
    return r.fin(r.por(col, r.rango(r.ruido(p, .22, 4.), .36, .64, 1 - mancha, 1.06), r.rango(r.ruido(r.escala(p, (1.5, 1.5, .08)), 1., 4.), .45, .72, 1., .85), r.ao(.8, .2, .9, 1 - sucio)), r.op('MULTIPLY', b.outputs[1], -1.), .2, .02)
def pintado(nombre, im, u, v, sucio=.35, mancha=.15, repite=True, bump=0., junta=None, luz=None, brillo=0., masc=None, alto=None, dist=.03):
    """Dibujo hecho con numpy (filas de abajo arriba, sRGB 0-1) que cubre u x v metros de la UV «m». masc: qué parte se enciende de noche; alto: el relieve (sin él, el del color), dist: cuántos metros son 0-1."""
    h, w = im.shape[:2]; I = bpy.data.images.new(nombre, w, h); q = np.ones((h, w, 4), np.float32); q[..., :3] = im
    if masc is not None: q[..., 3] = masc; I.alpha_mode = 'CHANNEL_PACKED'
    I.pixels.foreach_set(q.ravel()); I.pack(); r = Red(nombre); p = r.pos(); t = r.n('TexImage', {'Vector': r.escala(r.uv(), (1 / u, 1 / v, 1.))}, image=I, interpolation='Linear', extension='REPEAT' if repite else 'EXTEND'); col = t.outputs[0]; e = (r.por(lin(luz)[:3], t.outputs[1]) if masc is not None else r.por(col, 1.)) if luz else None
    if alto is not None: J = bpy.data.images.new(nombre + '_alto', w, h, is_data=True); q[..., :3] = alto[..., None]; q[..., 3] = 1; J.pixels.foreach_set(q.ravel()); J.pack(); alto = r.n('TexImage', {'Vector': r.escala(r.uv(), (1 / u, 1 / v, 1.))}, image=J, interpolation='Linear', extension='REPEAT' if repite else 'EXTEND').outputs[0]
    m = r.fin(r.por(col, r.rango(r.ruido(p, .22, 4.), .36, .64, 1 - mancha, 1.06), r.rango(r.ruido(p, 5., 4.), .3, .7, .93, 1.07), r.ao(.8, .2, .9, 1 - sucio)), (col if alto is None else alto) if bump else None, bump, dist, e, brillo); return m
def srgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def losas(nombre, c1, c2, junta, lado=1.2, alto=None, j=.02, mancha=.22, giro=0., grano=.08, pos=True):
    """Pisos vistos desde arriba: por posición, no por carta."""
    r = Red(nombre); p = r.pos(); v = r.n('Mapping', {'Vector': p, 'Rotation': (0, 0, giro)}).outputs[0]; b = r.n('TexBrick', {'Vector': v, 'Color1': lin(c1), 'Color2': lin(c2), 'Mortar': lin(junta), 'Scale': 1., 'Mortar Size': j, 'Mortar Smooth': .3, 'Bias': 0., 'Brick Width': lado, 'Row Height': alto or lado}, offset=.5, offset_frequency=2, squash=1.)
    if lado < 20: trama(nombre, b, c1, c2, junta, lado, alto or lado, j)
    return r.fin(r.por(b.outputs[0], r.rango(r.ruido(p, 3., 5.), .3, .7, 1 - grano, 1 + grano), r.rango(r.ruido(p, .07, 6., .6), .36, .64, 1 - mancha, 1.05)))
def pasto(nombre, c1='#587a3c', c2='#7e994f'):
    r = Red(nombre); p = r.pos(); return r.fin(r.por(r.mezcla(r.rango(r.ruido(p, .35, 6., .7), .35, .65, 0., 1.), lin(c1), lin(c2)), r.rango(r.ruido(p, 7., 4.), .3, .7, .78, 1.2)))
HOJAS, AIRE = [], {}   # el visor deshace en hojas lo primero (240) y dibuja lo segundo como brisa (241 cortina, 242 penacho), que ni se hornea ni sale en las vistas
VIVA = {}   # agua que el visor mueve despacio: 239, del centro hacia afuera; 238, a lo largo de su pieza
def viva(nombre, como): VIVA[nombre] = como
def brisa(nombre, como): liso(nombre, '#ffffff'); AIRE[nombre] = como
def hojas(nombre, c1, c2, c3):
    HOJAS.append(nombre)
    r = Red(nombre); p = r.pos(); g = r.ruido(p, 2.6, 6., .75); return r.fin(r.por(r.mezcla(r.rango(g, .38, .62, 0., 1.), lin(c1), r.mezcla(r.rango(r.ruido(p, .8, 2.), .4, .6, 0., 1.), lin(c2), lin(c3))), r.ao(1.6, .15, .9, .45)), g, 1., .45)
def agua(nombre='agua', c='#4a7580', c2='#7fa6ab'):
    r = Red(nombre); p = r.pos(); return r.fin(r.por(r.mezcla(r.rango(r.ruido(p, .22, 3.), .35, .65, 0., 1.), lin(c), lin(c2)), r.rango(r.ruido(r.escala(p, (.7, 2.2, 1.)), 2.2, 4.), .3, .7, .9, 1.1)))
def vidrio(nombre, c='#20262c', luz='#ffb45a', brillo=.9, reja=0., cr='#6d675c', paso=.45):
    """Ventana: oscura de día, encendida de noche; reja: ancho de los cuadros en metros."""
    r = Red(nombre); uv = r.uv(); col = r.mezcla(r.rango(r.ruido(uv, .8, 2.), .35, .65, 0., 1.), lin(c), tuple(2.2 * x for x in lin(c)[:3]) + (1.,)); e = lin(luz)
    if reja:
        b = r.n('TexBrick', {'Vector': uv, 'Color1': (1, 1, 1, 1), 'Color2': (1, 1, 1, 1), 'Mortar': (0, 0, 0, 1), 'Scale': 1., 'Mortar Size': reja, 'Mortar Smooth': .1, 'Brick Width': paso, 'Row Height': paso}, offset=0., squash=1.); col = r.mezcla(b.outputs[1], col, lin(cr)); e = r.por(e[:3], r.op('SUBTRACT', 1., b.outputs[1]))
    return r.fin(r.por(col, r.ao(1., .2, .9, .6)), luz=e, brillo=brillo)

def basicos():
    """Los que comparten todos; cada monumento agrega los suyos."""
    liso('hierro', '#2c2b2a', '#3d3936', bump=0, sucio=.2); liso('negro', '#15130f', sucio=.3); liso('bronce', '#4f7a66', '#6b9a80', mancha=.3); liso('blanco', '#efe9dc', '#e2dac8', mancha=.2, sucio=.45); liso('mamposteria', '#cbbca2', '#b9a888'); liso('concreto', '#c3bdb1', '#aca598')
    vidrio('vidrio'); vidrio('ventana', reja=.05, paso=.5); vidrio('claro', '#5c6f78', brillo=.6); liso('puerta', '#6a4f38', '#7d6047', mancha=.2, bump=.2, sucio=.55, veta=.3)
    hojas('follaje', '#3f6b34', '#6c9444', '#86a94f'); hojas('follaje2', '#4d7440', '#7f9c4a', '#a2b257'); hojas('follaje3', '#355c33', '#557f3c', '#6f9347'); liso('tronco', '#6b5846', '#57473a'); agua()
    piedra('gris_e', '#b5b0a6', '#8f8a82', '#7d7872', .13, 3.4, .01, .2, .1, .4, .1, .1); liso('gris_o', '#6d7076', '#5c5f66', sucio=.4)
    liso('cantera_f', '#b9a68c', '#a8957c', sucio=.45); liso('farol', '#f0ead8', '#e9e0c8', bump=0, sucio=.1, luz='#ffd28a', brillo=1.6)
    losas('plaza', '#d9c9ae', '#cdbb9d', '#b7a58a', 1.2, .6); losas('banqueta', '#d6cbb8', '#cbbfaa', '#b9ad98', 1.5); losas('calle', '#62605c', '#5b5956', '#5f5d59', 40, 40, 0, .16); losas('adoquin', '#b3a591', '#a4957f', '#8c7f6c', .5, .25, .03); liso('raya', '#ece6d8', mancha=.3); losas('tierra', '#cdb48c', '#c3a87f', '#c8ae86', 30, 30, 0); pasto('pasto'); pasto('jardin', '#4f7d38', '#739a48'); losas('guarnicion', '#e4dccb', '#dad0bd', '#c9bfac', 1., .5)
    liso('flor_roja', '#c2453a', '#d9774a', grano=.4, bump=0); liso('flor_amarilla', '#e0b43c', '#efd070', grano=.4, bump=0)
    liso('flores', '#b8504a', '#d58a4e', grano=.35); liso('vecino', '#d8c9ae', sucio=0, mancha=.1, bump=0)
def suelos():
    """Los del suelo pintado (parche.py)."""
    liso('guarnicion', '#d9d2c4', '#c9c1b1', bump=0, sucio=.2, mancha=.12); losas('concreto_calle', '#bdb8ae', '#b4aea3', '#a7a197', 5., 3.4, .05, .16); losas('ciclovia', '#96a898', '#90a292', '#90a292', 40, 40, 0, .12); losas('cantera_piso', '#c9b195', '#bda386', '#a99074', .9, .45, .02, .2); losas('gris_piso', '#a9a49b', '#9d988f', '#8d887f', .8, .4, .02, .2); losas('claro_piso', '#e2d8c4', '#d8cdb7', '#c4b8a0', 1., .5, .02, .14); losas('rojo_piso', '#b0775c', '#a56c52', '#93614a', .5, .25, .02, .2)
    pasto('jardin', '#4f7a35', '#76994a'); liso('flor_morada', '#8f5b9a', '#b588bd', grano=.4, bump=0)
