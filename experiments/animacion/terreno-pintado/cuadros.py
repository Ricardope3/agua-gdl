"""Cuadros fijos del mapa pintado: pinta la vista y le pone los textos con el estilo de la serie.
Uso: python3 cuadros.py [NOMBRE…] [--rapido] [--carpeta CARPETA]
Deja salida/NOMBRE.png (con textos), CARPETA/NOMBRE.png (sin nada encima; las vistas de la ciudad, a 2160 × 3840) y CARPETA/NOMBRE.vista.json (dónde
cae cada nombre y el crédito). Con eso, un bloque del episodio.json de un Día lleva "mapa": "NOMBRE": la pintura limpia, sin filtro ni grano.
--rapido: pinta a 540 × 960 para probar la cámara (NOMBRE-prueba.png). Una vista ya pintada no se repite si no cambió.
CARPETA: las capas que dejan preparar.sh y preparar_ciudad.sh; si no se dice, ~/Movies/agua-gdl/mapa-pintado."""
import json, os, shutil, subprocess, sys
from pathlib import Path
from lugares import LUGARES, secos
AQUI = Path(__file__).resolve().parent; arg = sys.argv[1:]; rapido = '--rapido' in arg; arg = [a for a in arg if a != '--rapido']
D = Path(arg[arg.index('--carpeta') + 1] if '--carpeta' in arg else '~/Movies/agua-gdl/mapa-pintado').expanduser()
if '--carpeta' in arg: i = arg.index('--carpeta'); del arg[i:i + 2]
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CREDITO = '© OpenStreetMap y Overture Maps (edificios y calles, con Google y Microsoft). Alturas de edificios ×{}: Google Open Buildings, junio de 2023. Árboles: Meta y WRI. Ríos y relieve ×{}: INEGI. Colonias: SIAPA.'
# vista: trazo, cámara x y z, mira x y z, ángulo, exageración, foco, nitidez, sol (azimut, altura). z de la cámara ya va exagerada; la de la mira, en metros reales
# ciudad: edificios × y grueso de los ríos. puntos: (nombre en lugares.py, lado, texto si es otro, segunda línea); lado: der, izq (con punto), y con «~» sin punto; centro, abajo, arriba
CUADROS = {
 'canal': dict(vista='1 706500 2224000 47000 690900 2256600 1560 46 3 52000 5 285 30',
  puntos=[('Presa Corona', 'izq', '', '20 de 20 análisis: contaminada'), ('Canal Las Pintas, donde termina', 'der', 'Las Pintas', ''), ('Guadalajara, vista canal', 'centro', '', '')],
  titulo='55 kilómetros de canales a cielo abierto', apoyo='',
  pie='Análisis del río: CONAGUA, 2024 y 2025. Camino: CEDHJ, Recomendación 10/2026. Relieve: INEGI, alturas ×3. Trazo: © OpenStreetMap. Colonias: SIAPA.'),
 'acueducto': dict(vista='2 700000 2215000 44000 686400 2247100 1560 50 3 50000 5 285 30',
  puntos=[('Lago de Chapala, vista acueducto', 'centro', '', ''), ('Cerro del Cuatro', 'der', '', '')],
  titulo='Así sería el nuevo acueducto: 42 kilómetros', apoyo='<i style="background:#e2603a"></i>26 km con bombas<br><i style="background:#5c86ea"></i>16 km por gravedad',
  pie='Proyecto, según su estudio de impacto ambiental (SEMARNAT, 14JA2026HD236). Relieve: INEGI, alturas ×3. Agua: © OpenStreetMap. Colonias: SIAPA.'),
 'ciudad': dict(vista='0 664616 2317029 36000 670000 2286500 1500 64 3 46000 1.2 298 35', ciudad=(6, 1.35),
  puntos=[('Lago de Chapala', 'centro', '', ''), ('Río Santiago, aguas arriba', 'der~', 'Río Santiago', ''), ('Presa El Ahogado', 'izq~', 'Presa<br>El Ahogado', ''), ('Presa de las Pintas', 'izq~', '', ''),
          ('San Juan de Dios', 'izq~', '', ''), ('Río Atemajac, vista ciudad', 'abajo', '', '')],
  titulo='', apoyo='Día 1 de hablar sobre el agua en Guadalajara', pie=CREDITO.format(6, 3)),
 'plantas': dict(base='ciudad', puntos=[(p, l, t, '') for p, l, t in (('Potabilizadora 1, Miravalle', 'der', '1 Miravalle'), ('Potabilizadora 2, Las Huertas', 'izq', '2 Las Huertas'), ('Potabilizadora 3, San Gaspar', 'der', '3 San Gaspar'), ('Potabilizadora 4, Toluquilla', 'der', '4 Toluquilla'),
          ('Tratadora El Ahogado', 'der cafe', 'El Ahogado'), ('Tratadora Agua Prieta', 'der cafe', 'Agua Prieta'))], titulo='', apoyo='<i class="r"></i>Potabilizadoras<i class="r cafe" style="margin-left:40px"></i>Tratan aguas negras', pie=CREDITO.format(6, 3)),
 # de cerca, con los edificios y el relieve al doble
 'barranca': dict(vista='0 678800 2301800 7600 672300 2291200 1545 48 2 9500 2 298 32', ciudad=(2, 1),
  puntos=[('San Juan de Dios, vista barranca', 'izq~', '', ''), ('Río Atemajac, vista barranca', 'abajo', '', '')], titulo='', apoyo='', pie=CREDITO.format(2, 2)),
 'colomos': dict(vista='0 668800 2297600 6400 665300 2289800 1570 46 2 7000 2 298 32', ciudad=(2, 1),
  puntos=[('Los Colomos, vista colomos', 'der~', '', ''), ('Andares', 'der~', '', ''), ('Río Atemajac, vista colomos', 'abajo', '', '')], titulo='', apoyo='', pie=CREDITO.format(2, 2)),
 'sur': dict(vista='0 683000 2260000 6400 678500 2272500 1550 50 2 12000 2 298 32', ciudad=(2, 1),
  puntos=[('Tratadora El Ahogado', 'izq cafe', '', ''), ('Presa El Ahogado, vista sur', 'centro', '', ''), ('Presa de las Pintas', 'arriba', '', ''), ('Potabilizadora 1, Miravalle', 'der', '1 Miravalle', ''), ('Potabilizadora 2, Las Huertas', 'der', '2 Las Huertas', '')],
  titulo='', apoyo='', pie=CREDITO.format(2, 2)),
}
CSS = '''*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden}body{position:relative;font-family:"Helvetica Neue";font-weight:500;color:#f5efdc;-webkit-font-smoothing:antialiased}
img,.s{position:absolute;left:0;top:0;width:1080px;height:1920px}.s{background:linear-gradient(180deg,#080c1c00 52%,#080c1ca8 80%)}
.b{position:absolute;left:90px;width:800px;bottom:430px}.t{font-size:66px;line-height:1.14;letter-spacing:-.015em;text-wrap:balance}.a{font-size:40px;line-height:1.35;margin-top:22px}
.a i{display:inline-block;width:44px;height:12px;border-radius:6px;margin-right:18px;vertical-align:middle}.a .r{width:26px;height:26px;border-radius:50%;background:#f5efdc;border:7px solid #5c86ea;margin:-6px 16px 0 0}.a .cafe{border-color:#e2603a}.p{font-size:24px;line-height:1.35;font-weight:400;margin-top:26px;opacity:.9}
.l{position:absolute;font-size:34px;line-height:1.2;white-space:nowrap;text-shadow:0 0 14px #080c1c,0 0 5px #080c1c,0 1px 3px #080c1c}.l small{display:block;font-size:29px}
.o{position:absolute;width:26px;height:26px;margin:-13px;border-radius:50%;background:#f5efdc;border:7px solid #0f2a72}.o.cafe{border-color:#e2603a}.o.azul{border-color:#5c86ea}
/* en la ciudad, la sombra solo va detrás del texto, para no apagar el mapa */.ciudad .s{background:radial-gradient(ellipse 760px 330px at 400px 1395px,#080c1cc4 35%,#080c1c00 100%)}.sola .s{background:radial-gradient(ellipse 620px 125px at 460px 1442px,#080c1c8c 30%,#080c1c00 100%)}'''
def pinta(nombre, c, xy):
    """Pinta la vista, si no está ya pintada igual, y devuelve dónde caen los puntos, en 1080 × 1920."""
    prog = 'pinta-ciudad' if 'ciudad' in c else 'pinta'; bin_ = D / prog
    if not bin_.exists() or bin_.stat().st_mtime < max((AQUI / f).stat().st_mtime for f in ('pinta.c', 'ciudad.h')):
        subprocess.run(['cc', '-O3', '-ffast-math', *(['-DCIUDAD'] if 'ciudad' in c else []), '-o', str(bin_), str(AQUI / 'pinta.c'), '-lpthread'], check=True)
    env = {**os.environ, **({'EDIFICIOS': str(c['ciudad'][0]), 'RIOS': str(c['ciudad'][1]), 'PINCEL': '2'} if 'ciudad' in c else {})}
    k = 1 if 'ciudad' not in c else 2; w, h, m = (540, 960, 1) if rapido else (1080 * k, 1920 * k, 3); ppm, png = D / f'{nombre}.ppm', D / f'{nombre}{"-rapido" if rapido else ""}.png'
    capas = ['alturas.f32', *(['ciudad/altura.u8', 'ciudad/suelo.u8', 'ciudad/rios_d.f32'] if 'ciudad' in c else [])]; sello = png.with_suffix('.sello')
    clave = json.dumps([c['vista'], c.get('ciudad'), w, h, m, bin_.stat().st_mtime, *((D / f).stat().st_mtime for f in capas)]); lista = png.exists() and sello.exists() and sello.read_text() == clave
    if lista: w, h, m = 540, 960, 1   # la pintura sirve: basta una pasada chica para saber dónde caen los puntos
    r = subprocess.run([str(bin_), str(D), str(ppm), *c['vista'].split(), str(m), str(w), str(h)], input=''.join(f'{x} {y} 0\n' for x, y in xy), text=True, capture_output=True, check=True, timeout=300, env=env)
    if not lista: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ppm), str(png)], check=True, timeout=60, stdin=subprocess.DEVNULL); sello.write_text(clave)
    ppm.unlink()
    return png, [(1080 / w * float(a), 1080 / w * float(b), float(t) > 0) for a, b, _, t in (l.split() for l in r.stdout.splitlines())]
if (D / 'ciudad/suelo.u8').exists() and (mal := secos(D)): sys.exit('Estos nombres de lugares.py no caen en el agua: ' + '; '.join(mal))
listo, faltan = {}, []; (AQUI / 'salida').mkdir(exist_ok=True)
for n in arg or CUADROS:
    c = CUADROS[n]; base = c.get('base', n); v = CUADROS[base]; todos = [n] + [k for k, q in CUADROS.items() if k != n and q.get('base', k) == base]
    if base not in listo:
        xy = {k: [LUGARES[p] for p, *_ in CUADROS[k]['puntos']] for k in {base, *todos}}
        png, q = pinta(base, v, [p for k in xy for p in xy[k]]); q = iter(q); listo[base] = png, {k: [next(q) for _ in xy[k]] for k in xy}
    png, donde = listo[base]; h = ''; color = 'azul' if 'ciudad' in v else ''; nombres = []
    for (lugar, lado, t, s), (px, py, tapa) in zip(c['puntos'], donde[n]):
        t = t or lugar.split(', vista ')[0]; lado, _, tono = lado.partition(' '); punto = lado in ('der', 'izq'); d = 30 if punto else 16; sube = 42 if '<br>' in t else 22
        if not tapa: nombres.append(dict(nombre=t.replace('<br>', '\n'), x=round(px / 1080, 4), y=round(py / 1920, 4), lado=lado.rstrip('~'), **({'punto': tono or 'azul'} if punto else {}), **({'grande': True} if lado == 'centro' else {})))
        pos = {'izq': f'right:{1080 - px + d}px;top:{py - sube}px;text-align:right', 'der': f'left:{px + d}px;top:{py - sube}px', 'centro': f'left:{px}px;top:{py}px;transform:translate(-50%,-50%);font-size:44px',
               'abajo': f'left:{px}px;top:{py + 10}px;transform:translateX(-50%)', 'arriba': f'left:{px}px;top:{py - 10}px;transform:translate(-50%,-100%)'}[lado.rstrip('~')]
        print(f'  {n}: {t} en {px:.0f}, {py:.0f}', 'TAPADO POR EL RELIEVE' if tapa else ''); h += (f'<div class="o {tono or color}" style="left:{px}px;top:{py}px"></div>' if punto else '') + f'<div class="l" style="{pos}">{t}' + (f'<small>{s}</small>' if s else '') + '</div>'
    web, fin, clase = D / f'{n}.html', AQUI / 'salida' / f'{n}.png', ('ciudad' if 'ciudad' in v else '') + ('' if c['titulo'] or c['apoyo'] else ' sola')
    if not rapido: k = 2 if 'ciudad' in v else 1; (D / f'{n}.vista.json').write_text(json.dumps(dict(imagen=png.name, ancho=1080 * k, alto=1920 * k, credito=c['pie'], nombres=nombres), ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    web.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body class="{clase}"><img src="{png.name}"><div class="s"></div>{h}<div class="b"><div class="t">{c["titulo"]}</div>' + (f'<div class="a">{c["apoyo"]}</div>' if c['apoyo'] else '') + f'<div class="p">{c["pie"]}</div></div>', encoding='utf-8')
    if rapido: fin = D / f'{n}-prueba.png'
    fin.unlink(missing_ok=True)
    try: subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={D}/chrome-{n}', '--allow-file-access-from-files', '--window-size=1080,1920', f'--screenshot={fin}', web.as_uri()], capture_output=True, timeout=25, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired: pass
    web.unlink(); shutil.rmtree(D / f'chrome-{n}', ignore_errors=True)
    print(fin, fin.stat().st_size if fin.exists() else 'NO SALIÓ'); faltan += [] if fin.exists() else [n]
if faltan: sys.exit('No salieron: ' + ', '.join(faltan))
