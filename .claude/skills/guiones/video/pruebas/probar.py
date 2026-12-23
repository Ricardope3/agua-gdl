#!/usr/bin/env python3
"""Pruebas de las herramientas de video. Solo miden números: esta prueba no mira las imágenes; las revisa una persona.

Uso: zsh probar.sh [parte …]   (o python3 probar.py; con «zsh probar.sh foto mapa» corren solo los grupos que lleven esa palabra)
  PRUEBAS_DIR    carpeta de salida (por omisión $TMPDIR/guiones-video-pruebas)
  CLIP_PERSONAS  un video con personas para medir la máscara; sin él, el bloque recorte usa una toma sintética
"""
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
VIDEO = AQUI.parent
ARMAR = VIDEO / 'armar.py'
sys.dont_write_bytecode = True
sys.path.insert(0, str(VIDEO))
os.environ.setdefault('GUIONES_A_LA_VEZ', '2')   # aquí ya corren varios grupos a la vez
import armar  # solo para leer sus modos y tipos de gráfico
EJEMPLO = VIDEO / 'ejemplo' / 'episodio.json'
D = Path(os.environ.get('PRUEBAS_DIR') or os.path.join(os.environ.get('TMPDIR') or '/tmp', 'guiones-video-pruebas')).expanduser()
CLIP = os.environ.get('CLIP_PERSONAS') or ''
LOGS, TOMAS, E = D / 'logs', D / 'tomas', D / 'e2e'
DIA = E / 'dia-99'
LOCAL = threading.local()   # cada grupo de pruebas corre en su hilo y guarda sus filas aparte
# Recorte por silencios: hasta medio cuadro de redondeo (1/60 s) más el paso del detector; lo medido llega a 0.033 s.
# Un relleno que falte (0.15 s antes, 0.30 s después) queda muy por fuera.
TOL_CORTE = 0.05
DESDE_HASTA = {True: (10, 16), False: (0.3, 5.2)}


def herramienta(n):
    return shutil.which(n) or f'/opt/homebrew/bin/{n}'


FF, FP, PDFTOPPM = herramienta('ffmpeg'), herramienta('ffprobe'), herramienta('pdftoppm')
PY = sys.executable or 'python3'


def corre(cmd, log=None):
    cmd = [str(c) for c in cmd]
    t = time.time()
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True)
    texto = (r.stdout + r.stderr).decode('utf-8', 'replace') if log is not False else ''
    if log:
        (LOGS / log).write_text(' '.join(cmd) + '\n\n' + texto, encoding='utf-8')
    return r.returncode, r.stdout, texto, time.time() - t


def fila(nombre, medido, ok):
    LOCAL.filas.append((nombre, str(medido), 'PASS' if ok else 'FAIL'))
    return ok


def omite(nombre, porque):
    LOCAL.filas.append((nombre, porque, 'OMITIDA'))


def sonda(archivo):
    _, out, _, _ = corre([FP, '-v', 'error', '-count_packets', '-show_entries',
                          'stream=codec_type,codec_name,profile,width,height,pix_fmt,r_frame_rate,color_primaries,color_transfer,'
                          'color_space,sample_rate,channels,nb_read_packets:format=duration', '-of', 'json', archivo], log=False)
    d = json.loads(out or b'{}')
    v = next((s for s in d.get('streams', []) if s.get('codec_type') == 'video'), {})
    a = next((s for s in d.get('streams', []) if s.get('codec_type') == 'audio'), {})
    return v, a, float((d.get('format') or {}).get('duration') or 0)


def formato(v):
    return (f'{v.get("width")}x{v.get("height")} {v.get("r_frame_rate")} '
            f'{v.get("color_primaries")}/{v.get("color_transfer")}/{v.get("color_space")}')


def es_709(v):
    return (v.get('width'), v.get('height'), v.get('r_frame_rate')) == (1080, 1920, '30/1') and \
        (v.get('color_primaries'), v.get('color_transfer'), v.get('color_space')) == ('bt709', 'bt709', 'bt709')


def cuadros(v):
    return int(v.get('nb_read_packets') or -1)


def gris(archivo, filtro='format=gray'):
    _, out, _, _ = corre([FF, '-nostdin', '-v', 'error', '-i', archivo, '-vf', filtro] +
                         ['-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], log=False)
    return out


def alfa_media(png):
    _, out, _, _ = corre([FF, '-nostdin', '-v', 'error', '-i', png, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], log=False)
    a = out[3::4]
    return sum(a) / max(1, len(a)) / 255 * 100


def alfa_cuadro(video, k):
    _, out, _, _ = corre([FF, '-nostdin', '-v', 'error', '-i', video, '-vf', f'select=eq(n\\,{k})', '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], log=False)
    a = out[3::4]
    return sum(a) / max(1, len(a)) / 255 * 100


def prueba_tiempos(cache):
    malos, total = [], 0
    for lista in sorted((cache / 'graficos').glob('*/lista.txt')):
        texto = lista.read_text(encoding='utf-8')
        esperados, t = [], 0.0
        for d in re.findall(r'^duration ([\d.]+)$', texto, re.M):
            esperados.append(round(t * 30))
            t += float(d)
        esperados.append(round(t * 30))
        _, out, _, _ = corre([FP, '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-select_streams', 'v',
                              '-show_entries', 'packet=pts_time', '-of', 'csv=p=0'], log=False)
        pts = [float(x.strip(',')) for x in out.decode().split() if re.match(r'^[\d.]+,?$', x)]
        total += 1
        if len(pts) != len(esperados) or any(abs(p * 30 - e) > 0.01 for p, e in zip(pts, esperados)):
            malos.append(f'{lista.parent.name}: {len(pts)} vs {len(esperados)}')
    fila('gráficos: cada captura cae en su cuadro (30 cps exactos)', f'{total - len(malos)}/{total} bloques exactos' +
         (f' ({"; ".join(malos)})' if malos else ''), total > 0 and not malos)


def media_region(png, caja):
    v, _, _ = sonda(png)
    w, h = v['width'], v['height']
    x0, y0, x1, y1 = int(caja[0] * w), int(caja[1] * h), int(caja[2] * w), int(caja[3] * h)
    px = gris(png, f'crop={x1 - x0}:{y1 - y0}:{x0}:{y0},format=gray')
    return sum(px) / max(1, len(px))


def genera():
    for d in (LOGS, TOMAS):
        d.mkdir(parents=True, exist_ok=True)

    def tono(f, a, b, dur):
        return f"sine=frequency={f}:sample_rate=48000:duration={dur},volume='if(between(t,{a},{b}),1,0)':eval=frame"
    x264 = ['-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-b:a', '128k']
    pasos = {
        '00-base.mov': [FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=1920x1080:rate=30:duration=5',
                        '-f', 'lavfi', '-i', tono(440, 1.0, 4.0, 5)] + x264,
        '01-rotada.mov': [FF, '-nostdin', '-y', '-display_rotation', '90', '-i', TOMAS / '00-base.mov', '-c', 'copy'],
        '02-tono.mov': [FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=1080x1920:rate=30:duration=5.5',
                        '-f', 'lavfi', '-i', tono(523, 0.6, 4.6, 5.5)] + x264,
        '04-hlg.mov': [FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=1080x1920:rate=30:duration=4',
                       '-f', 'lavfi', '-i', tono(330, 0.5, 3.5, 4), '-vf',
                       'setparams=color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc:range=tv,format=p010le',
                       '-c:v', 'hevc_videotoolbox', '-profile:v', 'main10', '-tag:v', 'hvc1', '-b:v', '12M',
                       '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc',
                       '-c:a', 'aac', '-ar', '48000'],
    }
    for nombre, cmd in pasos.items():
        genera_uno(TOMAS / nombre, lambda tmp, cmd=cmd: cmd + [tmp])
    genera_uno(D / 'documento.pdf', lambda tmp: [PY, AQUI / 'pdf_prueba.py', tmp])
    genera_uno(D / 'foto.jpg', lambda tmp: [FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=1600x1200:duration=1',
                                            '-frames:v', '1', tmp])


def genera_uno(destino, orden):
    """Escribe con otro nombre y renombra al final: un archivo a medias no se queda como bueno."""
    if destino.exists():
        return
    tmp = destino.with_name('.tmp-' + destino.name)
    c, _, _, _ = corre(orden(tmp), f'genera-{destino.name}.log')
    if c != 0 or not tmp.exists():
        tmp.unlink(missing_ok=True)
        sys.exit(f'No pude generar {destino.name}; registro en {LOGS}')
    os.replace(tmp, destino)


def prueba_herramientas():
    bins = {}
    for n in ('preparar', 'ubicar'):
        c, out, texto, t = corre([PY, ARMAR, '--herramienta', n], f'compilar-{n}.log')
        bins[n] = out.decode().strip()
        fila(f'compila {n}.swift', f'código {c}, {t:.1f} s', c == 0 and Path(bins[n]).exists())
    return bins


def prueba_preparar(binario):
    salida = D / 'prep'
    salida.mkdir(exist_ok=True)
    for toma, nombre in (('01-rotada.mov', 'giro 90° + tono'), ('02-tono.mov', 'vertical + tono'), ('04-hlg.mov', 'HLG HEVC 10 bits')):
        c, _, texto, t = corre([binario, TOMAS / toma, salida, '--calidad', 'balanced'], f'preparar-{toma}.log')
        fila(f'preparar {toma} ({nombre}): termina', f'código {c}, {t:.1f} s', c == 0)
        base = Path(toma).stem
        vn, an, _ = sonda(salida / f'{base}.norm.mp4')
        vm, _, _ = sonda(salida / f'{base}.mask.mp4')
        ve, _, _ = sonda(TOMAS / toma)
        fila(f'preparar {toma}: formato del video', formato(vn), es_709(vn) and not an)
        fila(f'preparar {toma}: formato de la máscara', formato(vm), es_709(vm))
        fila(f'preparar {toma}: cuadros entrada = video = máscara', f'{cuadros(ve)} = {cuadros(vn)} = {cuadros(vm)}',
             cuadros(ve) == cuadros(vn) == cuadros(vm) > 0)
    ref = ('[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p[r];'
           '[0:v]format=yuv420p[n];[n][r]ssim')
    for nombre, filtro, bien in (('giro igual al de ffmpeg (SSIM ≥ 0.90)', ref, lambda s: s >= 0.90),
                                 ('giro contrario da otra imagen (SSIM < 0.80)',
                                  ref.replace('[1:v]scale', '[1:v]transpose=clock,scale'), lambda s: s < 0.80)):
        args = [FF, '-nostdin', '-hide_banner', '-i', salida / '01-rotada.norm.mp4']
        if 'transpose' in filtro:
            args += ['-noautorotate']
        args += ['-i', TOMAS / '01-rotada.mov', '-filter_complex', filtro, '-frames:v', '30', '-f', 'null', '-']
        c, _, texto, _ = corre(args, 'ssim.log')
        m = re.findall(r'All:([\d.]+)', texto)
        s = float(m[-1]) if m else -1
        fila(f'preparar: {nombre}', f'{s:.4f}', c == 0 and bien(s))
    sin = D / 'prep-sin'
    sin.mkdir(exist_ok=True)
    for f in sin.glob('*.mp4'):
        f.unlink()
    c, _, _, t = corre([binario, TOMAS / '02-tono.mov', sin, '--sin-mascara'], 'preparar-sin.log')
    vn, _, _ = sonda(sin / '02-tono.norm.mp4')
    fila('preparar --sin-mascara: solo el video', f'código {c}, máscara {"sí" if (sin / "02-tono.mask.mp4").exists() else "no"}, '
         f'{cuadros(vn)} cuadros', c == 0 and not (sin / '02-tono.mask.mp4').exists() and cuadros(vn) == 165)


def prueba_pdf(ubicar):
    pdf = D / 'documento.pdf'
    caja = [66 / 612 + 0.01, (792 - 562) / 792 + 0.005, 300 / 612 - 0.01, (792 - 532) / 792 - 0.005]
    medias = {}
    for clave, extra in (('normal', []), ('sin anotaciones', ['-hide-annotations'])):
        destino = D / f'pagina-{"n" if not extra else "s"}'
        corre([PDFTOPPM, '-r', '200', '-f', '2', '-l', '2', '-singlefile', '-png'] + extra + [pdf, destino], 'pdftoppm.log')
        medias[clave] = media_region(destino.with_suffix('.png'), caja)
    fila('PDF: la anotación negra se queda al renderizar (luma < 60)', f'{medias["normal"]:.1f}', medias['normal'] < 60)
    fila('PDF: la prueba distingue (sin anotaciones, luma > 120)', f'{medias["sin anotaciones"]:.1f}', medias['sin anotaciones'] > 120)
    texto_armar = ARMAR.read_text(encoding='utf-8')
    fila('armar.py nunca oculta anotaciones', f'{texto_armar.count("hide-annotations")} apariciones', 'hide-annotations' not in texto_armar)
    c, out, texto, _ = corre([PY, ARMAR, '--ubicar', pdf, '2', 'inversion en obras'], 'ubicar.log')
    linea = out.decode('utf-8', 'replace').strip().splitlines()[:1]
    try:
        x0, y0, x1, y1 = [float(v) for v in linea[0].split()[:4]]
    except (IndexError, ValueError):
        x0 = y0 = x1 = y1 = -1
    esperada = (72 / 612, (792 - 663) / 792, 220 / 612, (792 - 646) / 792)
    ok = c == 0 and all(abs(a - b) <= 0.04 for a, b in zip((x0, y0, x1, y1), esperada))
    fila('ubicar: frase sin acentos en su caja (±0.04)', f'{x0:.3f} {y0:.3f} {x1:.3f} {y1:.3f} '
         f'(esperada {" ".join(f"{v:.3f}" for v in esperada)})', ok)
    c, _, texto, _ = corre([ubicar, D / 'pagina-n.png', 'frase que no aparece'], 'ubicar-no.log')
    fila('ubicar: frase ausente sale con código 1', f'código {c}', c == 1 and 'no encontré' in texto)


def arma_episodio():
    if E.exists():
        if not (E / '.pruebas').exists():
            sys.exit(f'{E} ya existe y no es de estas pruebas: bórrala o usa otra PRUEBAS_DIR.')
        shutil.rmtree(E)
    tomas = DIA / 'tomas'
    tomas.mkdir(parents=True)
    (E / '.pruebas').write_text('carpeta de pruebas\n', encoding='utf-8')
    personas = Path(os.path.expanduser(CLIP)) if CLIP else None
    # Nombres como los del iPhone: en orden natural IMG_8 va antes de IMG_10; en orden de letras, no.
    enlaces = {'IMG_8.MOV': TOMAS / '01-rotada.mov', 'IMG_9.MOV': TOMAS / '02-tono.mov',
               ('IMG_10' + (personas.suffix if personas else '.MOV')): personas or (TOMAS / '02-tono.mov'),
               'IMG_11.MOV': TOMAS / '04-hlg.mov', 'IMG_12.MOV': TOMAS / '02-tono.mov'}
    for nombre, destino in enlaces.items():
        (tomas / nombre).symlink_to(destino)
    # Los dos quedarían primeros si no se ignoraran: un .AAE del iPhone y un ._ como los que deja macOS en una memoria.
    (tomas / 'IMG_7.AAE').write_text('no es video\n', encoding='utf-8')
    (tomas / '._IMG_8.MOV').write_bytes(bytes(4096))
    ep = json.loads(EJEMPLO.read_text(encoding='utf-8'))
    ep.update({'dia': 99, 'tomas': str(tomas), 'salida': str(E / 'dia-99.mp4')})
    for b in ep['bloques']:
        for g in b.get('graficos') or []:
            if g['tipo'] == 'oficio':
                g['pdf'] = str(D / 'documento.pdf')
            if g['tipo'] == 'imagen':
                g['archivo'] = str(D / 'foto.jpg')
        if b['id'] == 'documento':
            b['desde'], b['hasta'] = DESDE_HASTA[bool(personas)]
    archivo = DIA / 'episodio.json'
    archivo.write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding='utf-8')
    return archivo, ep, personas


def lee_plan(texto):
    bloques = {}
    for m in re.finditer(r'^\s+\d+\. (\S+) · (\w+) · (?:toma (\S+) · desde ([\d.]+) · hasta ([\d.]+)|sin toma) · ([\d.]+) s \((\d+) cuadros\)',
                         texto, re.M):
        bloques[m.group(1)] = {'toma': m.group(3), 'desde': float(m.group(4)) if m.group(4) else None,
                               'hasta': float(m.group(5)) if m.group(5) else None, 'n': int(m.group(7))}
    t = re.search(r'^total: ([\d.]+) s \((\d+) cuadros\)', texto, re.M)
    return bloques, (float(t.group(1)), int(t.group(2))) if t else (0.0, 0)


def prueba_errores(archivo, ep):
    malo = json.loads(json.dumps(ep))
    malo['bloques'][2]['graficos'][0]['pdf'] = str(D / 'no-existe.pdf')
    f = DIA / 'malo-pdf.json'
    f.write_text(json.dumps(malo, ensure_ascii=False), encoding='utf-8')
    c, _, texto, _ = corre([PY, ARMAR, f, '--plan'], 'error-pdf.log')
    fila('error claro: falta el PDF', f'código {c}', c == 1 and 'No encuentro el PDF' in texto)
    malo = json.loads(json.dumps(ep))
    malo['bloques'].append({'id': 'extra', 'modo': 'yo', 'graficos': []})
    f = DIA / 'malo-toma.json'
    f.write_text(json.dumps(malo, ensure_ascii=False), encoding='utf-8')
    c, _, texto, _ = corre([PY, ARMAR, f, '--plan'], 'error-toma.log')
    fila('error claro: falta una toma', f'código {c}', c == 1 and 'Falta la toma' in texto)
    casos = (
        ('error claro: id que no sirve como nombre de archivo', lambda m: m['bloques'][0].update(id='../fuera'), 'solo puede llevar'),
        ('error claro: duración escrita en letras',
         lambda m: m['bloques'].append({'id': 'mal', 'modo': 'completo', 'duracion': 'diez'}), 'va en segundos'),
        ('error claro: nivel del letrero fuera de 0 a 1', lambda m: m['bloques'][4]['graficos'][1].update(nivel=[1, 3]), '«nivel» es del letrero'),
        ('error claro: relleno de agua en un gráfico que no lo lleva', lambda m: m['bloques'][1]['graficos'][0].update(relleno='agua'), '«relleno» solo puede'),
        ('error claro: un tiempo mal escrito', lambda m: m['bloques'][1]['graficos'][0].update(entra='a la mitad'), 'en parte del bloque'),
        ('error claro: fondo que no existe', lambda m: m.update(fondo='mar'), '"foto", "agua" o "liso"'),
        ('error claro: fondo de foto sin foto', lambda m: m['bloques'][1].update(fondo='foto'), 'necesitan «foto»'),
        ('error claro: foto con un encuadre imposible',
         lambda m: m['bloques'][1].update(fondo='foto', foto={'archivo': 'x.jpg', 'x': 3}), '«foto» es una ruta'),
        ('error claro: la foto no está', lambda m: m['bloques'][1].update(fondo='foto', foto='no-esta.jpg'), 'No encuentro la foto'),
        ('error claro: un paso del ciclo sin texto', lambda m: m['bloques'][1]['graficos'][0]['pasos'].append({'t': 1}), 'cada paso del ciclo'),
        ('error claro: el tramo de las barras nombra un año que no está',
         lambda m: next(g for b in m['bloques'] for g in b.get('graficos') or [] if g['tipo'] == 'barras').update(
             tramo={'de': '1900', 'a': '1901', 'texto': 'x'}), '«tramo» es solo de las barras'),
        ('error claro: página que no es número', lambda m: m['bloques'][2]['graficos'][0].update(pagina='dos'), 'número de la página'),
    )
    for k, (nombre, cambia, espera) in enumerate(casos):
        malo = json.loads(json.dumps(ep))
        cambia(malo)
        f = DIA / f'malo-{k}.json'
        f.write_text(json.dumps(malo, ensure_ascii=False), encoding='utf-8')
        c, _, texto, _ = corre([PY, ARMAR, f, '--plan'], f'error-{k}.log')
        fila(nombre, f'código {c}' + (', con traza de Python' if 'Traceback' in texto else ''),
             c == 1 and espera in texto and 'Traceback' not in texto)
    for f in DIA.glob('malo-*.json'):
        f.unlink()


def procesos(carpeta):
    """Los procesos que nombran esa carpeta en su línea de comando."""
    r = subprocess.run(['ps', '-axww', '-o', 'pid=,command='], stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
    return [l for l in r.stdout.splitlines() if str(carpeta) in l]


def prueba_vigilante():
    """El vigilante de ffmpeg con límite de 3 s: detiene al que no avanza o se congela, deja al que avanza aunque llene
    el registro de líneas, y un SIGTERM al armado no deja su ffmpeg corriendo."""
    d = D / 'vigilante'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    codigo = ('import json, sys\n'
              'sys.path.insert(0, sys.argv[1])\n'
              'import armar\n'
              'armar.ATORADO = 3\n'
              'armar.senales()\n'
              'try:\n'
              '    armar.corre([armar.programa("ffmpeg")] + json.loads(sys.argv[2]), armar.Path(sys.argv[3]), "La prueba")\n'
              'except armar.Fallo as e:\n'
              '    print(e)\n'
              '    sys.exit(1)\n'
              'except KeyboardInterrupt:\n'
              '    print("Interrumpido.")\n'
              '    sys.exit(130)\n')
    escribe = ('import sys, time\n'
               'with open(sys.argv[1], "wb") as f:\n'
               '    for _ in range(20):\n'
               '        f.write(bytes(9600))\n'
               '        f.flush()\n'
               '        time.sleep(0.2)\n'
               '    time.sleep(60)\n')
    pcm = ['-nostdin', '-y', '-f', 's16le', '-ar', '48000', '-ac', '1', '-i']

    def caso(nombre, cmd, escritor=None, senal=None):
        t = time.time()
        p = subprocess.Popen([PY, '-B', '-c', codigo, str(VIDEO), json.dumps([str(c) for c in cmd]), str(LOGS / f'vigilante-{nombre}.log')],
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        w = subprocess.Popen([PY, '-c', escribe, str(escritor)], stdin=subprocess.DEVNULL) if escritor else None
        try:
            if senal:
                time.sleep(senal)
                p.send_signal(signal.SIGTERM)
            salida, _ = p.communicate(timeout=60)
            cod = p.returncode
        except subprocess.TimeoutExpired:
            p.kill()
            salida, _ = p.communicate()
            cod = None
        finally:
            if w:
                w.kill()
                w.wait()
        salida = salida.decode('utf-8', 'replace')
        (LOGS / f'vigilante-{nombre}-salida.log').write_text(salida, encoding='utf-8')
        return cod, salida, time.time() - t

    sin_datos, congela = d / 'sin-datos', d / 'se-congela'
    for tubo in (sin_datos, congela):
        os.mkfifo(tubo)
    cod, salida, s = caso('sin-datos', pcm + [sin_datos, d / 'a.wav'])
    fila('vigilante: ffmpeg que no avanza (tubería sin datos) se detiene', f'código {cod}, {s:.1f} s',
         cod == 1 and 'atorado' in salida and 'Traceback' not in salida and s < 20)
    cod, salida, s = caso('se-congela', pcm + [congela, d / 'b.wav'], escritor=congela)
    fila('vigilante: ffmpeg que avanza 4 s y se congela se detiene después (de 6 a 20 s)', f'código {cod}, {s:.1f} s',
         cod == 1 and 'atorado' in salida and 6 <= s < 20)
    cod, salida, s = caso('ruidoso', ['-nostdin', '-y', '-re', '-f', 'lavfi', '-i', 'testsrc2=size=160x120:rate=120:duration=6',
                                      '-vf', 'showinfo', '-f', 'md5', d / 'c.md5'])
    tam = (LOGS / 'vigilante-ruidoso.log').stat().st_size if (LOGS / 'vigilante-ruidoso.log').exists() else 0
    fila('vigilante: ffmpeg sano que llena el registro (6 s, límite 3 s) no se detiene',
         f'código {cod}, {s:.1f} s, registro de {tam // 1024} KB', cod == 0 and s >= 5 and tam > 64 * 1024)
    cod, salida, s = caso('senal', ['-nostdin', '-y', '-re', '-f', 'lavfi', '-i', 'testsrc2=size=160x120:rate=30:duration=30',
                                    '-f', 'md5', d / 'd.md5'], senal=2)
    fila('SIGTERM al armado: sale con código 130 sin esperar a ffmpeg', f'código {cod}, {s:.1f} s',
         cod == 130 and 'Interrumpido' in salida and s < 15)
    dibuja = {'dia': 96, 'tomas': str(d / 'tomas'), 'bloques': [
        {'id': f'largo{i}', 'modo': 'completo', 'duracion': 30, 'graficos': [
            {'tipo': 'barras', 'relleno': 'agua', 'datos': [['a', 3 + i], ['b', 1]]}]} for i in range(3)]}
    for c in ('tomas', 'tmp'):
        (d / c).mkdir()
    (d / 'episodio.json').write_text(json.dumps(dibuja), encoding='utf-8')
    with open(LOGS / 'interrumpe-dibujo.log', 'wb') as f:
        p = subprocess.Popen([PY, '-B', str(ARMAR), str(d / 'episodio.json')], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT,
                             env={**os.environ, 'TMPDIR': str(d / 'tmp'), 'GUIONES_A_LA_VEZ': '2'})
    abiertos = 0
    for _ in range(100):   # hasta que los dos Chrome estén abiertos
        time.sleep(0.2)
        abiertos = len({l for l in procesos(d) if 'Google Chrome' in l and '--type=' not in l})
        if abiertos >= 2 or p.poll() is not None:
            break
    time.sleep(1)
    t = time.time()
    p.send_signal(signal.SIGTERM)
    try:
        cod = p.wait(timeout=30)
    except subprocess.TimeoutExpired:
        p.kill()
        cod = p.wait()
    fila('SIGTERM mientras dibuja dos bloques a la vez: sale con código 130', f'código {cod}, {abiertos} Chrome abiertos, {time.time() - t:.1f} s',
         cod == 130 and abiertos == 2 and time.time() - t < 15)
    for tubo in (sin_datos, congela):
        try:
            os.close(os.open(tubo, os.O_WRONLY | os.O_NONBLOCK))
        except OSError:
            pass
    for _ in range(10):   # con la máquina ocupada tardan en cerrarse; uno olvidado sigue vivo 30 s
        time.sleep(0.5)
        vivos = [l.split(None, 1)[0] for l in procesos(d)]
        if not vivos:
            break
    fila('vigilante y SIGTERM: no queda vivo ningún proceso de estas pruebas', f'{len(vivos)} vivos' + (f' (pid {", ".join(vivos)})' if vivos else ''),
         not vivos)


def prueba_cortes():
    """Solo --plan, con tres tomas cortas: sin audio, voz desde el primer instante y una pausa a media frase."""
    d = D / 'cortes'
    tomas = d / 'tomas'
    tomas.mkdir(parents=True, exist_ok=True)
    video = ['-f', 'lavfi', '-i', 'testsrc2=size=1080x1920:rate=30:duration=4']
    x264 = ['-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p']
    aac = ['-c:a', 'aac', '-ar', '48000', '-b:a', '128k']

    def voz(expr):
        return ['-f', 'lavfi', '-i', f"sine=frequency=440:sample_rate=48000:duration=4,volume='{expr}':eval=frame"]
    pasos = {'1-sinaudio.mov': video + x264,
             '2-arranque.mov': video + voz('if(lt(t,3),1,0)') + x264 + aac,
             '3-pausa.mov': video + voz('if(between(t,0.5,1.5)+between(t,2.5,3.5),1,0)') + x264 + aac}
    for nombre, args in pasos.items():
        genera_uno(tomas / nombre, lambda tmp, args=args: [FF, '-nostdin', '-y'] + args + [tmp])
    ep = {'dia': 98, 'tomas': str(tomas), 'salida': str(d / 'dia-98.mp4'),
          'bloques': [{'id': 'sinaudio', 'modo': 'yo'}, {'id': 'arranque', 'modo': 'yo'}, {'id': 'pausa', 'modo': 'yo'}]}
    archivo = d / 'episodio.json'
    archivo.write_text(json.dumps(ep), encoding='utf-8')
    c, _, texto, _ = corre([PY, ARMAR, archivo, '--plan'], 'cortes-plan.log')
    bloques, _ = lee_plan(texto)
    nota = any('sinaudio' in l and 'sin voz detectada' in l for l in texto.splitlines())
    for bid, (a, b), que in (('sinaudio', (0.0, 4.0), 'toma sin audio: entera, con aviso'),
                             ('arranque', (0.0, 3.3), 'voz desde el primer instante: empieza en 0'),
                             ('pausa', (0.35, 3.8), 'pausa a media frase: se queda dentro')):
        x = bloques.get(bid, {})
        dd, hh = x.get('desde'), x.get('hasta')
        ok = c == 0 and dd is not None and abs(dd - a) <= TOL_CORTE and abs(hh - b) <= TOL_CORTE and (bid != 'sinaudio' or nota)
        fila(f'cortes, {que} ({a}–{b} s)', f'desde {dd} hasta {hh}' if dd is not None else f'código {c}, sin plan', ok)


def prueba_episodio():
    archivo, ep, personas = arma_episodio()
    c, _, texto, _ = corre([PY, ARMAR, archivo, '--plan'], 'plan.log')
    bloques, (total_s, total_n) = lee_plan(texto)
    fila('armar --plan: termina y lista los 7 bloques', f'código {c}, {len(bloques)} bloques, {total_s:.3f} s', c == 0 and len(bloques) == 7)
    esperado = {'gancho': 'IMG_8.MOV', 'ciclo': 'IMG_9.MOV', 'documento': 'IMG_10' + (personas.suffix if personas else '.MOV'),
                'numero': 'IMG_11.MOV', 'foto': None, 'linea': 'IMG_12.MOV', 'cierre': None}
    orden = ' '.join(f'{k}={x.get("toma") or "-"}' for k, x in bloques.items())
    fila('tomas en orden natural (IMG_8 antes de IMG_10), sin el .AAE ni el oculto', orden,
         {k: x.get('toma') for k, x in bloques.items()} == esperado)
    for bid, (a, b) in (('gancho', (1.0, 4.0)), ('ciclo', (0.6, 4.6)), ('numero', (0.5, 3.5))):
        x = bloques.get(bid, {})
        d, h = x.get('desde') or -1, x.get('hasta') or -1
        fila(f'recorte por silencios, {bid} (voz {a}–{b} s, ±{TOL_CORTE})', f'desde {d:.3f} hasta {h:.3f} (esperado {a - 0.15:.2f}, {b + 0.30:.2f})',
             abs(d - (a - 0.15)) <= TOL_CORTE and abs(h - (b + 0.30)) <= TOL_CORTE)
    x, (a, b) = bloques.get('documento', {}), DESDE_HASTA[bool(personas)]
    fila(f'desde/hasta dados se respetan ({a}–{b} s)', f'{x.get("desde")}–{x.get("hasta")}',
         abs((x.get('desde') or -1) - a) < 0.02 and abs((x.get('hasta') or -1) - b) < 0.04)
    prueba_errores(archivo, ep)

    c, _, texto, t = corre([PY, ARMAR, archivo], 'armar.log')
    final = E / 'dia-99.mp4'
    modos = {b.get('modo') or 'yo' for b in ep['bloques']}
    tipos = {g['tipo'] for b in ep['bloques'] for g in b.get('graficos') or []}
    fila(f'armar: episodio con los {len(armar.MODOS)} modos y los {len(armar.REQUERIDOS)} tipos de gráfico termina',
         f'código {c}, {t:.0f} s; el episodio trae {len(modos)} modos y {len(tipos)} tipos',
         c == 0 and final.exists() and modos == set(armar.MODOS) and tipos == set(armar.REQUERIDOS))
    if not final.exists():
        return bloques
    c, _, solo, _ = corre([PY, ARMAR, archivo, '--solo', 'foto'], 'solo.log')
    vs, _, _ = sonda(E / 'dia-99.foto.mp4')
    fila('armar --solo: un bloque en su propio archivo', f'código {c}, {cuadros(vs)} cuadros (plan {bloques.get("foto", {}).get("n")})',
         c == 0 and cuadros(vs) == bloques.get('foto', {}).get('n'))
    cambio = json.loads(archivo.read_text(encoding='utf-8'))
    for b in cambio['bloques']:
        if b['id'] == 'foto':
            b['graficos'][0]['fuente'] = (b['graficos'][0].get('fuente') or '') + ' (cambio)'
    f = DIA / 'cambio.json'
    f.write_text(json.dumps(cambio, ensure_ascii=False), encoding='utf-8')
    c2, _, rehecho, _ = corre([PY, ARMAR, f, '--solo', 'foto'], 'cambio.log')
    f.unlink()
    sin = 'dibujando' not in solo and 'componiendo' not in solo
    con = 'dibujando' in rehecho and 'componiendo' in rehecho
    fila('caché: sin cambios no se vuelve a dibujar ni componer; con un texto cambiado, sí',
         f'sin cambio: {"nada" if sin else "rehízo"}; con cambio: {"rehízo" if con else "nada"} (código {c2})',
         c == 0 and c2 == 0 and sin and con)
    v, a, dur = sonda(final)
    fila('final: 1080x1920, 30/1, bt709', formato(v), es_709(v))
    fila('final: audio AAC 48 kHz', f'{a.get("codec_name")} {a.get("sample_rate")}', a.get('codec_name') == 'aac' and a.get('sample_rate') == '48000')
    fila('final: cuadros = suma del plan', f'{cuadros(v)} = {total_n}', cuadros(v) == total_n)
    fila('final: duración = suma del plan (±0.2 s)', f'{dur:.3f} s vs {total_s:.3f} s', abs(dur - total_s) <= 0.2)
    c, _, texto, _ = corre([FF, '-nostdin', '-hide_banner', '-i', final, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], 'ebur128.log')
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', texto)
    p = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', texto)
    li = float(i[-1]) if i else 0.0
    pk = float(p[-1]) if p and p[-1] != '-inf' else None
    fila('final: volumen integrado −14 ±1 LUFS', f'{li:.1f} LUFS', abs(li + 14) <= 1)
    fila('final: pico real ≤ −1.0 dBTP', f'{pk:.1f} dBTP' if pk is not None else f'sin medida ({p[-1] if p else "ebur128 no dio el pico"})',
         pk is not None and pk <= -1.0)
    cabeza = final.read_bytes()[:4 << 20]
    fila('final: moov antes de mdat (+faststart)', f'moov {cabeza.find(b"moov")}, mdat {cabeza.find(b"mdat")}',
         0 <= cabeza.find(b'moov') < cabeza.find(b'mdat'))

    cache = DIA / '.cache'
    prueba_tiempos(cache)
    paginas = sorted((cache / 'paginas').glob('*.png'))
    if paginas:
        m = media_region(paginas[0], [66 / 612 + 0.01, (792 - 562) / 792 + 0.005, 300 / 612 - 0.01, (792 - 532) / 792 - 0.005])
        fila('armar: su página del PDF conserva la anotación (luma < 60)', f'{m:.1f}', m < 60)
    infos = [(json.loads(f.read_text(encoding='utf-8')), f.parent) for f in (cache / 'graficos').glob('*/info.json')]
    tapadas = [(i['tapadas'], d) for i, d in infos if i.get('tapadas')]
    if tapadas:
        tp, d = tapadas[0]
        peor = 0
        for x0, y0, x1, y1 in tp['cajas']:
            x0, y0, x1, y1 = int(x0) + 2, int(y0) + 2, int(x1) - 2, int(y1) - 2
            px = gris(d / tp['captura'], f'crop={x1 - x0}:{y1 - y0}:{x0}:{y0},format=gray')
            peor = max(peor, max(px) - min(px)) if px else 999
        fila('tapar: cada caja es un color sólido (YMAX−YMIN ≤ 2)', f'{len(tp["cajas"])} cajas, opacidad {tp["opacidad"]}, rango {peor}', peor <= 2)
    else:
        fila('tapar: cada caja es un color sólido', 'no hay cajas en info.json', False)
    yo = [(i, d) for i, d in infos if i.get('transparente') and json.loads((d / 'bloque.json').read_text(encoding='utf-8'))['modo'] == 'yo']
    for i, d in yo:
        capturas = sorted(d.glob('f*.png'))
        a0, a1 = alfa_media(capturas[0]), alfa_media(capturas[-1])
        fila(f'yo: primer cuadro transparente, último con gráficos ({i["cuadros"]} cuadros)', f'alfa {a0:.2f} % → {a1:.2f} %', a0 == 0 and 0.5 < a1 < 80)
    errores = [e for i, _ in infos for e in i.get('errores') or []]
    avisos = [e for i, _ in infos for e in i.get('avisos') or []]
    fila('plantilla: sin errores de página', f'{len(errores)} errores, {len(avisos)} avisos', not errores)
    if avisos:
        (LOGS / 'avisos-plantilla.txt').write_text('\n'.join(avisos), encoding='utf-8')

    if personas:
        m = sorted((cache / 'tomas').glob(f'*/{personas.resolve().stem}.mask.mp4'))
        n = sorted((cache / 'tomas').glob(f'*/{personas.resolve().stem}.norm.mp4'))
        if m and n:
            vm, _, _ = sonda(m[0])
            vn, _, _ = sonda(n[0])
            fila('personas: cuadros del video = de la máscara', f'{cuadros(vn)} = {cuadros(vm)}', cuadros(vn) == cuadros(vm) > 0)
            _, out, _, _ = corre([FF, '-nostdin', '-v', 'error', '-i', m[0], '-vf',
                                  "select='not(mod(n,15))',scale=270:480:flags=area:out_range=pc,format=gray",
                                  '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], log=False)
            cob = sum(out) / max(1, len(out)) / 255 * 100
            fila('personas: la máscara cubre entre 3 % y 70 %', f'{cob:.1f} % ({len(out) // (270 * 480)} cuadros medidos)', 3 <= cob <= 70)
        else:
            fila('personas: máscara en la caché', 'no está', False)
    else:
        omite('personas: máscara', 'sin CLIP_PERSONAS')
    return bloques


def prueba_kit(bloques):
    archivo = DIA / 'episodio.json'
    c, _, texto, t = corre([PY, ARMAR, archivo, '--kit'], 'kit.log')
    kit = E / 'dia-99-kit'
    fila('armar --kit: termina', f'código {c}, {t:.0f} s', c == 0 and kit.is_dir())
    ep = json.loads(archivo.read_text(encoding='utf-8'))
    esperados, malos, audio_mal, con_audio = set(), [], [], 0
    for k, b in enumerate(ep['bloques'], 1):
        x = bloques.get(b['id'], {})
        n = x.get('n')
        partes = ['graficos.mov']
        if b['modo'] != 'yo' and (b.get('fondo') or ep.get('fondo')) == 'agua':
            partes.append('agua.mp4')
        if x.get('toma'):
            partes += (['recorte.mov'] if b.get('modo') == 'recorte' else []) + ['toma.mp4']
        for sufijo in partes:
            f = kit / f'{k:02d}-{b["id"]}-{sufijo}'
            esperados.add(f.name)
            v, a, _ = sonda(f) if f.exists() else ({}, {}, 0)
            if sufijo.endswith('.mov'):
                bien = v.get('codec_name') == 'prores' and v.get('profile') == '4444' and str(v.get('pix_fmt')).startswith('yuva444p')
            else:
                bien = v.get('codec_name') == 'h264' and v.get('pix_fmt') == 'yuv420p'
                _, fuente, _ = sonda(DIA / 'tomas' / x['toma']) if sufijo == 'toma.mp4' else ({}, {}, 0)
                if fuente and a.get('codec_name') == 'aac' and a.get('channels') == 2:
                    con_audio += 1
                elif fuente:
                    audio_mal.append(f'{f.name}: {a.get("codec_name")}, {a.get("channels")} canales')
            if not bien or cuadros(v) != n or (v.get('width'), v.get('height')) != (1080, 1920):
                malos.append(f'{f.name}: {v.get("codec_name")} {v.get("profile")} {v.get("pix_fmt")} {cuadros(v)}/{n}')
    hay = {p.name for p in kit.iterdir()} if kit.is_dir() else set()
    sobran, faltan = sorted(hay - esperados), sorted(esperados - hay)
    fila('kit: capas con su formato y cuadros; figura sin fondo solo en los bloques recorte',
         f'{len(esperados) - len(malos)}/{len(esperados)} bien' + (f' ({"; ".join(malos)})' if malos else '') +
         (f'; sobran {", ".join(sobran)}' if sobran else '') + (f'; faltan {", ".join(faltan)}' if faltan else ''),
         esperados and not malos and not sobran and not faltan)
    fila('kit: la toma cortada trae su audio en AAC estéreo', f'{con_audio} bien' + (f' ({"; ".join(audio_mal)})' if audio_mal else ''),
         con_audio > 0 and not audio_mal)
    recorte = kit / '03-documento-recorte.mov'
    if not CLIP:
        omite('kit: el recorte de la persona trae transparencia', 'sin CLIP_PERSONAS')
    elif recorte.exists():
        a = alfa_cuadro(recorte, bloques.get('documento', {}).get('n', 2) // 2)
        fila('kit: el recorte de la persona trae transparencia (3–70 % opaco)', f'{a:.1f} %', 3 <= a <= 70)
    else:
        fila('kit: el recorte de la persona trae transparencia', 'no está', False)
    yo = kit / '01-gancho-graficos.mov'
    if yo.exists():
        a = alfa_cuadro(yo, bloques.get('gancho', {}).get('n', 2) - 1)
        fila('kit: la capa de gráficos del modo yo es transparente fuera de las tarjetas', f'{a:.1f} % opaco', 0.5 < a < 80)


def cambios(entrada, filtro, n):
    """Cuánto cambia cada cuadro respecto del anterior (media de la diferencia de luma), en n cuadros."""
    _, out, _, _ = corre([FF, '-nostdin', '-v', 'error'] + entrada + ['-vf', f'{filtro},format=gray,tblend=all_mode=difference,signalstats,'
                          'metadata=print:key=lavfi.signalstats.YAVG:file=-', '-frames:v', str(n), '-f', 'null', '-'], log=False)
    return [float(x) for x in re.findall(r'YAVG=([\d.]+)', out.decode())][:n]   # ffmpeg mide un cuadro más del que se le pide


def minimo(entrada, filtro, n):
    _, out, _, _ = corre([FF, '-nostdin', '-v', 'error'] + entrada + ['-vf', f'{filtro},format=gray,signalstats,'
                          'metadata=print:key=lavfi.signalstats.YMIN:file=-', '-frames:v', str(n), '-f', 'null', '-'], log=False)
    v = [float(x) for x in re.findall(r'YMIN=([\d.]+)', out.decode())]
    return min(v[:n]) if len(v) >= n else -1.0


def serie(entrada, filtro, n):
    """Los primeros n cuadros en gris, chicos, para compararlos uno por uno."""
    _, out, _, _ = corre([FF, '-nostdin', '-v', 'error'] + entrada + ['-vf', f'{filtro},format=gray', '-frames:v', str(n),
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], log=False)
    alto = len(out) // n
    return [out[i * alto:(i + 1) * alto] for i in range(n)] if alto else []


def distinto(a, b):
    return sum(abs(x - y) for x, y in zip(a[::7], b[::7]))


def prueba_agua():
    """La vuelta de cada modo: que esté entera, que se cierre sin costura y que la espuma no llegue a donde van los gráficos."""
    cache = D / 'agua' / '.cache'
    vueltas = {}
    with ThreadPoolExecutor(2) as ex:
        for modo, (d, n) in zip(armar.LINEAS, ex.map(lambda m: armar.agua(m, cache), armar.LINEAS)):
            vueltas[modo] = (d, n)

    def mide(modo):
        d, n = vueltas[modo]
        entrada = ['-framerate', '30', '-loop', '1', '-i', d / 'a%04d.jpg']
        return cambios(entrada, 'scale=540:960:flags=area', n), minimo(entrada, f'crop=1080:{armar.LINEAS[modo][2]}:0:0', n)
    with ThreadPoolExecutor(2) as ex:
        for modo, (c, claro) in zip(vueltas, ex.map(mide, vueltas)):
            d, n = vueltas[modo]
            enteros = sum(1 for f in d.glob('a*.jpg') if f.stat().st_size > 50000)
            fila(f'agua, {modo}: los {n} cuadros de la vuelta están', f'{enteros}', enteros == n == 300)
            adentro, costura = c[:-1], c[-1] if c else 99
            fila(f'agua, {modo}: la vuelta se cierra sin costura (el salto no pasa del mayor entre cuadros vecinos)',
                 f'costura {costura:.2f}, vecinos {min(adentro):.2f}–{max(adentro):.2f}', len(c) == n and costura <= max(adentro) * 1.02)
            fila(f'agua, {modo}: la espuma nunca llega a los gráficos (arriba de y = {armar.LINEAS[modo][2]}, luma ≥ 240)', f'{claro:.0f}', claro >= 240)


def prueba_fondo():
    """Un episodio chico con agua: dos bloques recorte seguidos (el agua no brinca en el corte), letras y tiempos en porcentaje; y las vistas."""
    d = D / 'fondo'
    if d.exists():
        shutil.rmtree(d)
    tomas = d / 'dia-97' / 'tomas'
    tomas.mkdir(parents=True)
    (tomas / '1.mov').symlink_to(TOMAS / '02-tono.mov')
    (tomas / '2.mov').symlink_to(TOMAS / '02-tono.mov')
    ep = {'dia': 97, 'fondo': 'agua', 'tomas': str(tomas), 'salida': str(d / 'dia-97.mp4'), 'bloques': [
        {'id': 'a', 'modo': 'recorte', 'desde': 1, 'hasta': 2, 'persona': 0.3, 'estimado': 5, 'graficos': [
            {'tipo': 'texto', 'texto': 'Uno', 'entra': '50%'}]},
        {'id': 'b', 'modo': 'recorte', 'desde': 1, 'hasta': 2, 'persona': 0.3, 'estimado': 5, 'vista': [1, '90%'], 'graficos': [
            {'tipo': 'barras', 'relleno': 'agua', 'datos': [['a', 3], ['b', 1]], 'resaltar': ['a']}]},
        {'id': '3c-letras', 'modo': 'completo', 'duracion': 1.5, 'graficos': [
            {'tipo': 'letrero', 'pos': 'agua', 'texto': 'AGUA SUCIA', 'entra': -1}]}]}
    f = d / 'dia-97' / 'episodio.json'
    f.write_text(json.dumps(ep, ensure_ascii=False), encoding='utf-8')
    sin = json.loads(json.dumps(ep))
    sin['tomas'] = str(d / 'dia-97' / 'todavia-no')
    g = d / 'dia-97' / 'sin-tomas.json'
    g.write_text(json.dumps(sin, ensure_ascii=False), encoding='utf-8')
    with ThreadPoolExecutor(2) as ex:
        armado = ex.submit(corre, [PY, ARMAR, f, '--rapido'], 'fondo.log')
        previas = ex.submit(corre, [PY, ARMAR, g, '--vistas', d / 'vistas'], 'vistas.log')
        (c, _, texto, t), (cv, _, tv, sv) = armado.result(), previas.result()
    final = d / 'dia-97.mp4'
    v, _, _ = sonda(final) if final.exists() else ({}, {}, 0)
    fila('fondo de agua: el episodio termina con sus 105 cuadros', f'código {c}, {cuadros(v)} cuadros, {t:.0f} s', c == 0 and cuadros(v) == 105)
    if not final.exists():
        return
    vuelta, _ = armar.agua('recorte', D / 'agua' / '.cache')
    lado = 'crop=200:800:0:1060,scale=50:200:flags=area'
    video, aguas = (serie(e, lado, k) for e, k in ((['-i', final], 60), (['-framerate', '30', '-i', vuelta / 'a%04d.jpg'], 70)))
    bien = sum(1 for k, v in enumerate(video) if min(range(len(aguas)), key=lambda j: distinto(v, aguas[j])) == k)
    fila('fondo de agua: sigue donde iba al pasar de un bloque a otro (cada cuadro lleva el agua que le toca)', f'{bien} de 60 cuadros', bien == 60)
    arriba, abajo = (gris(final, f'select=eq(n\\,45),crop=1080:{a}:0:{y},scale=1:1:flags=area,format=gray') for a, y in ((180, 20), (420, 1060)))
    fila('fondo de agua: claro arriba (luma > 235), agua abajo (luma < 200)', f'{arriba[0]} y {abajo[0]}', arriba[0] > 235 and abajo[0] < 200)
    listas = [json.loads((x.parent / 'info.json').read_text()) | {'d': x.parent} for x in (d / 'dia-97' / '.cache' / 'graficos').glob('*/lista.txt')
              if '"Uno"' in (x.parent / 'bloque.json').read_text(encoding='utf-8')]
    primera = re.search(r'^duration ([\d.]+)$', (listas[0]['d'] / 'lista.txt').read_text(), re.M) if listas else None
    seg = float(primera.group(1)) if primera else -1
    fila('tiempos en porcentaje: con "entra": "50%" el gráfico espera a la mitad del bloque (1 s)', f'entra después de {seg:.2f} s', 0.5 <= seg <= 0.57)
    hechas = sorted((d / 'vistas').glob('*.jpg'))
    medidas = {(sonda(x)[0].get('width'), sonda(x)[0].get('height')) for x in hechas}
    fila('vistas: un cuadro por bloque (dos si se piden dos), sin tomas, de 540x960', f'código {cv}, {" ".join(x.stem for x in hechas)}, {sv:.0f} s',
         cv == 0 and [x.stem for x in hechas] == ['01-a', '02-b-1', '02-b-2', '03-3c-letras'] and medidas == {(540, 960)})
    lista = json.loads((d / 'vistas' / 'vistas.json').read_text(encoding='utf-8')) if (d / 'vistas' / 'vistas.json').exists() else {}
    fila('vistas.json: nombra cada vista con su bloque y su segundo, y trae la huella del episodio',
         ' '.join(f'{v["bloque"]}@{v["t"]}' for v in lista.get('vistas', [])) or 'no está',
         [(v['archivo'], v['bloque'], v['t']) for v in lista.get('vistas', [])]
         == [('01-a.jpg', 'a', 4.6), ('02-b-1.jpg', 'b', 1), ('02-b-2.jpg', 'b', 4.5), ('03-3c-letras.jpg', '3c-letras', 1.1)]
         and lista.get('episodio') == hashlib.sha256(g.read_bytes()).hexdigest())
    letras = [x for x in (d / 'dia-97' / '.cache' / 'vistas').glob('*/vista.jpg') if 'AGUA SUCIA' in (x.parent / 'bloque.json').read_text(encoding='utf-8')]
    if letras:
        px = gris(letras[0], 'crop=820:400:75:1040,format=gray')   # las dos líneas de letras, paradas sobre el agua
        oscuro = sum(1 for p in px[::7] if p < 200) / max(1, len(px[::7])) * 100
        fila('letrero: las letras llenan su lugar (entre 25 % y 85 % de su caja va con agua)', f'{oscuro:.0f} %', 25 <= oscuro <= 85)
    avisos = [l for l in tv.splitlines() + texto.splitlines() if 'aviso:' in l]
    fila('fondo de agua: la plantilla no avisa que algo no cabe', f'{len(avisos)} avisos', not avisos)


def prueba_foto():
    """El estilo de la serie: foto con grano detrás de los bloques recorte y completo, y todos los gráficos sin avisos."""
    d = D / 'foto'
    if d.exists():
        shutil.rmtree(d)
    tomas = d / 'dia-95' / 'tomas'
    tomas.mkdir(parents=True)
    for k in (1, 2):
        (tomas / f'{k}.mov').symlink_to(TOMAS / '02-tono.mov')
    foto = {'archivo': str(D / 'foto.jpg'), 'x': 0.2}
    dia = {'tipo': 'dia', 'texto': 'Día 1 de hablar sobre el agua en Guadalajara', 'entra': -0.5}
    datos = [[str(a), 100 + 60 * (a % 3)] for a in range(2018, 2026)]
    todos = [
        [{'tipo': 'letrero', 'texto': 'Una frase corta de ejemplo'}, {'tipo': 'cita', 'texto': 'una cita de ejemplo que ocupa dos o tres renglones', 'fuente': 'Quién · dónde, fecha'}],
        [{'tipo': 'numero', 'valor': '$30,000', 'texto': 'texto bajo la cifra', 'fuente': 'Fuente'}],
        [{'tipo': 'barras', 'titulo': 'Un título de ejemplo', 'unidad': 'Millones', 'datos': datos, 'resaltar': ['2025'],
          'tramo': {'de': '2019', 'a': '2025', 'texto': 'Unos años de ejemplo'}, 'fuente': 'Fuente'}],
        [{'tipo': 'ciclo', 'pasos': [{'texto': 'Uno'}, {'texto': 'Un paso que ocupa más de un renglón de texto'}, {'texto': 'Tres'}], 'fuente': 'Fuente'}],
        [{'tipo': 'linea', 'filas': [{'t': 0, 'anio': '2019', 'texto': 'Un hecho'}, {'t': 1, 'anio': '2024', 'texto': 'Otro hecho'}]}],
        [{'tipo': 'oficio', 'pdf': str(D / 'documento.pdf'), 'pagina': 1, 'recorte': [0, 0, 1, 0.2], 'fuente': 'Documento'}, {'tipo': 'texto', 'texto': 'Texto'}],
        [{'tipo': 'cierre', 'texto': '¿Una pregunta de ejemplo?'}]]
    armado = {'dia': 95, 'fondo': 'foto', 'tomas': str(tomas), 'salida': str(d / 'dia-95.mp4'), 'bloques': [
        {'id': 'yo', 'modo': 'yo', 'desde': 1, 'hasta': 2, 'graficos': [dia, {**todos[0][1], 'entra': -0.5}]},
        {'id': 'recorte', 'modo': 'recorte', 'foto': foto, 'zoom': [1, 1], 'desde': 1, 'hasta': 2, 'graficos': [{**todos[0][1], 'entra': -0.5}]},
        {'id': 'completo', 'modo': 'completo', 'foto': foto, 'zoom': [1, 1], 'duracion': 1.5, 'graficos': [{**todos[1][0], 'entra': '50%'}]}]}
    quietos = {'dia': 95, 'fondo': 'foto', 'bloques': [
        {'id': f'v{k}', 'modo': 'completo' if k in (2, 3) else 'recorte', 'foto': foto, 'zoom': [1, 1], 'estimado': 5, 'graficos': [dia] + g} for k, g in enumerate(todos)]}
    f, g = d / 'dia-95' / 'episodio.json', d / 'dia-95' / 'quietos.json'
    f.write_text(json.dumps(armado, ensure_ascii=False), encoding='utf-8')
    g.write_text(json.dumps(quietos, ensure_ascii=False), encoding='utf-8')
    c, _, texto, t = corre([PY, ARMAR, f, '--rapido', '--kit'], 'foto.log')
    cv, _, tv, _ = corre([PY, ARMAR, g, '--vistas', d / 'vistas'], 'foto-vistas.log')
    final = d / 'dia-95.prueba.mp4'   # con fotos de muestra no toma el nombre del video terminado
    v, _, _ = sonda(final) if final.exists() else ({}, {}, 0)
    fila('fondo de foto: el episodio termina con sus 105 cuadros', f'código {c}, {cuadros(v)} cuadros, {t:.0f} s', c == 0 and cuadros(v) == 105)
    if not final.exists():
        return
    grano = list((d / 'dia-95' / '.cache' / 'fotos').glob('*.jpg'))
    fila('fondo de foto: el grano se pone una sola vez por foto y encuadre', f'{len(grano)}', len(grano) == 1)
    centro = 'crop=1080:300:0:540,scale=54:15:flags=area,format=gray'   # entre las dos sombras
    base = gris(grano[0], centro)
    orig = gris(D / 'foto.jpg', 'scale=2560:1920,crop=1080:1920:296:0,' + centro)
    def nivel(a, b):   # niveles de gris por muestra; sin cuadro no hay medida
        return distinto(a, b) / len(a[::7]) if a and len(a) == len(b) else 999
    x = nivel(gris(final, 'select=eq(n\\,100),' + centro), base)
    fila('fondo de foto, completo: detrás va la foto con su grano', f'diferencia {x:.1f}', x < 7)
    x = nivel(base, orig)
    fila('fondo de foto: el filtro cambia la foto', f'diferencia {x:.1f}', 8 < x < 999)
    abajo = 'crop=800:480:90:1010,format=gray'
    claros = [sum(1 for p in gris(final, f'select=eq(n\\,{n}),' + abajo) if p > 200) for n in (15, 45, 65, 100)]
    fila('fondo de foto: el texto claro se ve en los tres modos, y en el completo no antes de su segundo', str(claros),
         min(claros[0], claros[1], claros[3]) > 4000 and claros[2] < 400)
    capas = sorted(x.name for x in (d / 'dia-95.prueba-kit').glob('*'))
    fila('fondo de foto: el kit trae la foto de los bloques que la llevan', ' '.join(x for x in capas if 'foto' in x),
         [x for x in capas if x.endswith('-foto.jpg')] == ['02-recorte-foto.jpg', '03-completo-foto.jpg'])
    _, out, _, _ = corre([FP, '-v', 'error', '-select_streams', 'v', '-show_entries', 'frame=pix_fmt,sample_aspect_ratio,color_range,color_space,chroma_location',
                          '-of', 'csv=p=0', final], log=False)
    tipos = {l.strip() for l in out.decode().splitlines() if l.strip()}
    fila('los bloques salen con los mismos parámetros de video', f'{len(tipos)}: ' + ' / '.join(sorted(tipos)), len(tipos) == 1)
    avisos = [l for l in tv.splitlines() + texto.splitlines() if 'aviso:' in l]
    fila('fondo de foto: los diez tipos de gráfico caben, sin avisos', f'código {cv}, {len(avisos)} avisos', cv == 0 and not avisos)


def prueba_foto_acerca():
    """La foto de fondo se acerca despacio desde el encuadre que Ricardo le dio, con el grano quieto; con [1, 1] no se mueve, y el mapa nunca."""
    d = D / 'foto-acerca'
    if d.exists():
        shutil.rmtree(d)
    tomas, suyas = d / 'dia-91' / 'tomas', d / 'dia-91' / 'fotos'
    tomas.mkdir(parents=True)
    suyas.mkdir()
    (tomas / '1.mov').symlink_to(TOMAS / '02-tono.mov')
    # oscura a la izquierda y clara desde x = 600; la otra, de un solo gris, solo deja ver el grano
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'color=c=0x303030:s=1080x1920,format=rgb24,drawbox=x=600:y=0:w=480:h=1920:c=0xd0d0d0:t=fill', '-frames:v', '1', '-q:v', '1', suyas / 'orilla.jpg'], 'acerca-orilla.log')
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'color=c=0x808080:s=1080x1920,format=rgb24', '-frames:v', '1', '-q:v', '1', suyas / 'lisa.jpg'], 'acerca-lisa.log')
    vista = pinta_mapa(d, [])
    bloques = [{'id': 'recorte', 'modo': 'recorte', 'desde': 1, 'hasta': 2}, {'id': 'completo', 'modo': 'completo', 'duracion': 1}, {'id': 'mas', 'modo': 'completo', 'duracion': 1, 'zoom': [1.1, 1.2]},
               {'id': 'quieta', 'modo': 'completo', 'duracion': 1, 'zoom': [1, 1]}, {'id': 'lisa', 'modo': 'completo', 'duracion': 1}, {'id': 'mapa', 'modo': 'completo', 'duracion': 1, 'zoom': [1, 1.2], 'mapa': vista}]
    encuadre = {'archivo': 'orilla.jpg', 'zoom': 2, 'x': 0.25, 'y': 0.5}   # la orilla empieza en x = 600 * 2 - 1080 * 0.25 = 930
    (suyas / 'fotos.json').write_text(json.dumps({**{b['id']: encuadre for b in bloques[:4]}, 'lisa': {'archivo': 'lisa.jpg'}}), encoding='utf-8')
    f = d / 'dia-91' / 'episodio.json'
    f.write_text(json.dumps({'dia': 91, 'fondo': 'foto', 'tomas': str(tomas), 'salida': str(d / 'dia-91.mp4'), 'bloques': bloques}), encoding='utf-8')
    c, _, texto, t = corre([PY, ARMAR, f, '--rapido', '--kit'], 'acerca.log')
    final = d / 'dia-91.mp4'
    v, _, _ = sonda(final) if final.exists() else ({}, {}, 0)
    if not fila('foto que se acerca: el episodio termina con sus 180 cuadros', f'código {c}, {cuadros(v)} cuadros, {t:.0f} s', c == 0 and cuadros(v) == 180):
        return

    def orilla(n):   # la primera columna que pasa de la mitad entre lo oscuro y lo claro
        x = gris(final, f'select=eq(n\\,{n}),crop=1080:300:0:540,scale=1080:1:flags=area,format=gray')
        medio = (sum(x[700:800]) + sum(x[1000:1080]) * 100 / 80) / 200 if len(x) == 1080 else 999
        return next((k for k in range(700, 1080) if x[k] > medio), -1)
    lugares, esperados = [orilla(n) for n in (0, 29, 30, 59, 60, 89, 90, 119)], [930, 953, 930, 953, 969, 1008, 930, 930]
    fila('foto que se acerca: empieza en el encuadre de Ricardo y termina a 1.06, en recorte y completo; con «zoom» va de uno a otro', f'{lugares[:6]}, se espera {esperados[:6]}',
         all(abs(a - b) <= 3 for a, b in zip(lugares[:6], esperados)))
    fila('foto que se acerca: con [1, 1] se queda quieta', str(lugares[6:]), all(abs(a - 930) <= 3 for a in lugares[6:]))
    paso = cambios(['-i', final], "select='between(n\\,30\\,59)',setpts=N/30/TB,crop=1080:1200:0:0,scale=270:300:flags=area", 29)[1:]
    fila('foto que se acerca: avanza parejo, sin brincos', f'de {min(paso):.2f} a {max(paso):.2f}' if paso else 'sin medida', len(paso) == 28 and min(paso) > 0 and max(paso) < 3 * min(paso))

    def grano(n, filtro=''):
        return gris(final, f'select=eq(n\\,{n}),{filtro}crop=600:600:200:300,format=gray')
    uno, otro, crece = grano(120), grano(149), grano(120, 'scale=1146:2036:flags=bicubic,crop=1080:1920,')
    dif = [distinto(uno, x) / len(uno[::7]) if uno and len(uno) == len(x) else 999 for x in (otro, crece)]
    fila('foto que se acerca: el grano no crece ni se mueve con ella', f'cambia {dif[0]:.1f} niveles; si creciera, {dif[1]:.1f}', dif[0] * 3 < dif[1] < 999)
    x = distinto(*(gris(final, f'select=eq(n\\,{n}),scale=270:480:flags=area,format=gray') for n in (151, 179))) / (270 * 480 / 7)
    fila('foto que se acerca: el mapa pintado no se mueve, y avisa que su «zoom» no se usa', f'cambia {x:.2f}', x < .5 and texto.count('su «zoom» de acercamiento no se usa') == 1)
    hechas = sorted(x.suffix for x in (d / 'dia-91' / '.cache' / 'fotos').iterdir())
    fila('foto que se acerca: el mismo acercamiento se dibuja una vez, y no quedan cuadros sueltos', ' '.join(hechas), hechas == ['.jpg', '.jpg', '.mp4', '.mp4', '.mp4'])
    capas = sorted(x.name for x in (d / 'dia-91-kit').glob('*') if x.stem.endswith(('-foto', '-mapa')))
    k, _, _ = sonda(d / 'dia-91-kit' / '02-completo-foto.mp4')
    fila('foto que se acerca: el kit trae el acercamiento en video, y quieta la que no se mueve', ' '.join(capas), es_709(k) and cuadros(k) == 30
         and capas == ['01-recorte-foto.mp4', '02-completo-foto.mp4', '03-mas-foto.mp4', '04-quieta-foto.jpg', '05-lisa-foto.mp4', '06-mapa-mapa.jpg'])


def prueba_elegidas():
    """Las fotos que Ricardo pone en el taller (fotos/fotos.json, junto a sus tomas) son las que salen; con una de muestra, el video terminado se detiene."""
    d = D / 'elegidas'
    if d.exists():
        shutil.rmtree(d)
    suyas = d / 'dia-92' / 'fotos'
    suyas.mkdir(parents=True)
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'gradients=s=1200x1600:c0=0x203050:c1=0xe8d8b0:x0=0:y0=0:x1=1199:y1=1599:n=2:d=1:r=1', '-frames:v', '1', suyas / 'la-mia.jpg'], 'elegidas-foto.log')
    muestra, viejo, titulo = str(D / 'foto.jpg'), 'Foto publicada en octubre de 2026', 'Día 92 de hablar sobre el agua en Guadalajara'
    texto = {'tipo': 'texto', 'texto': 'Una frase', 'entra': -0.5}
    bloques = [{'id': 'uno', 'modo': 'completo', 'foto': {'archivo': muestra, 'zoom': 1.5, 'x': 0.2}, 'duracion': 1, 'graficos': [{'tipo': 'dia', 'texto': titulo}, {'tipo': 'dia', 'texto': viejo, 'entra': 0.2}, texto]},
               {'id': 'dos', 'modo': 'completo', 'foto': muestra, 'duracion': 1, 'graficos': [{'tipo': 'dia', 'texto': viejo, 'entra': -0.5}, texto]},
               {'id': 'tres', 'modo': 'completo', 'duracion': 1, 'graficos': [texto]},
               {'id': 'yo', 'modo': 'yo', 'estimado': 1, 'toma': str(TOMAS / '02-tono.mov'), 'desde': 1, 'hasta': 2, 'graficos': [{'tipo': 'dia', 'texto': titulo}]},
               {'id': 'liso', 'modo': 'completo', 'fondo': 'liso', 'duracion': 1, 'graficos': [texto]}]
    f = d / 'dia-92' / 'episodio.json'
    f.write_text(json.dumps({'dia': 92, 'fondo': 'foto', 'tomas': str(d / 'dia-92' / 'tomas'), 'salida': str(d / 'dia-92.mp4'), 'bloques': bloques}, ensure_ascii=False), encoding='utf-8')
    antes = f.read_bytes()

    def elige(e):
        (suyas / 'fotos.json').write_text(e if isinstance(e, str) else json.dumps(e, ensure_ascii=False), encoding='utf-8')

    def ficha():
        c, out, texto, _ = corre([PY, ARMAR, f, '--ficha'], 'elegidas-ficha.log')
        try:
            j = json.loads(out)
        except ValueError:
            return {}, texto or f'código {c}', []
        return {b['id']: b for b in j['bloques']}, '', j['sobran']

    def plan():
        c, _, texto, _ = corre([PY, ARMAR, f, '--plan'], 'elegidas-plan.log')
        return c, texto
    c, texto_plan = plan()
    fila('foto por elegir: un bloque sin foto de muestra y sin la suya no pasa', f'código {c}', c == 1 and '«tres»' in texto_plan and 'necesitan «foto»' in texto_plan)
    suya = {'archivo': 'la-mia.jpg', 'zoom': 1.4, 'x': 0.1, 'y': 0.8}
    elige({'tres': {'archivo': 'la-mia.jpg'}, 'yo': suya, 'liso': suya, 'borrado': suya})
    b, mal, sobran = ficha()
    fila('foto por elegir: la ficha separa el letrero de la foto y deja el título de la serie',
         mal or ' '.join(f'{k}:{v["de"]}' for k, v in b.items()), bool(b) and [b[k]['de'] for k in ('uno', 'dos', 'tres', 'yo')] == ['muestra', 'muestra', 'suya', None]
         and b['uno']['letrero'] == viejo and b['uno']['entra'] == 0.2 and [g.get('texto') for g in b['uno']['config']['graficos']] == [titulo, 'Una frase']
         and b['yo']['config']['graficos'][0]['texto'] == titulo and b['tres']['letrero'] == '' and b['tres']['muestra'] is None)
    c, texto_plan = plan()
    fila('foto por elegir: una puesta en un bloque sin foto, o que ya no existe, se avisa y no estorba', f'código {c}, sobran {" ".join(sobran)}',
         c == 0 and sobran == ['liso', 'borrado'] and '«liso» no se usa: ese bloque ya no lleva foto' in texto_plan and '«borrado» no se usa: ese bloque ya no existe' in texto_plan)
    renglon = {k: next((l for l in texto_plan.splitlines() if f' {k} · ' in l), '') for k in ('uno', 'tres', 'yo')}
    fila('foto por elegir: el plan dice de quién es cada foto', renglon['uno'].split(' · ')[-1], 'falta la de Ricardo' in renglon['uno'] and 'foto de Ricardo: la-mia.jpg' in renglon['tres'] and 'encima de Ricardo: la-mia.jpg de 0.3 a 0.8 s' in renglon['yo'])
    c, _, sale, _ = corre([PY, ARMAR, f], 'elegidas-tope.log')
    fila('foto por elegir: el video terminado se detiene y nombra los bloques', f'código {c}', c == 1 and 'Falta la foto de Ricardo en uno, dos:' in sale and not (d / 'dia-92.mp4').exists())
    c, _, sale, _ = corre([PY, ARMAR, f, '--solo', 'tres'], 'elegidas-solo.log')
    fila('foto por elegir: --solo mira nada más su bloque', f'código {c}', c == 0 and (d / 'dia-92.tres.mp4').exists())
    c, _, sale, _ = corre([PY, ARMAR, f, '--rapido'], 'elegidas-rapido.log')
    fila('foto por elegir: --rapido deja pasar las de muestra y las nombra', f'código {c}', c == 0 and 'pendiente: falta la foto de Ricardo en uno, dos:' in sale and (d / 'dia-92.prueba.mp4').exists())
    fila('foto por elegir: y ese borrador no toma el nombre del video terminado', ' '.join(sorted(x.name for x in d.glob('*.mp4'))), not (d / 'dia-92.mp4').exists())

    elige({'uno': suya, 'dos': {**suya, 'letrero': ' Tonalá, diciembre de 2026 '}, 'tres': {'archivo': 'la-mia.jpg'}})
    b, mal, sobran = ficha()
    fila('foto elegida: entra con su encuadre y se lleva el letrero de la de muestra; el suyo, si lo escribe, queda', mal or f'«{b["uno"]["letrero"]}» «{b["dos"]["letrero"]}»',
         bool(b) and all(b[k]['de'] == 'suya' and b[k]['foto']['nombre'] == 'la-mia.jpg' and [b[k]['foto'][q] for q in ('zoom', 'x', 'y')] == [1.4, 0.1, 0.8] for k in ('uno', 'dos'))
         and b['uno']['letrero'] == '' and b['dos']['letrero'] == 'Tonalá, diciembre de 2026' and b['uno']['muestra']['letrero'] == viejo and b['uno']['muestra']['zoom'] == 1.5)
    entran = [b[k]['entra'] for k in ('uno', 'dos', 'tres')] if b else []
    elige({k: {'archivo': 'la-mia.jpg', 'letrero': 'Hoy'} for k in ('uno', 'dos', 'tres')})
    con, mal, _ = ficha()
    salen = [next(g['entra'] for g in v['graficos'] if g['texto'] == 'Hoy') for v in armar.carga(f)[0]['bloques'][:3]]
    fila('letrero de la foto: el que escribe Ricardo entra cuando entraba el de muestra, y el taller lo sabe desde antes', f'{entran} {salen}', entran == salen == [0.2, -0.5, -0.5] == [con[k]['entra'] for k in ('uno', 'dos', 'tres')])
    elige({'uno': suya, 'dos': {**suya, 'letrero': ' Tonalá, diciembre de 2026 '}, 'tres': {'archivo': 'la-mia.jpg'}})
    c, _, sale, _ = corre([PY, ARMAR, f, '--vistas', d / 'vistas'], 'elegidas-vistas.log')
    lista = json.loads((d / 'vistas' / 'vistas.json').read_text(encoding='utf-8')) if c == 0 else {}
    fila('foto elegida: las vistas guardan la huella de fotos.json, y ya no queda nada pendiente', f'código {c}',
         lista.get('fotos') == hashlib.sha256((suyas / 'fotos.json').read_bytes()).hexdigest() and 'pendiente' not in sale)
    ep, _ = armar.carga(f)
    huella = ep['_huellas']['fotos']
    elige({'uno': suya, 'dos': {**suya, 'x': 0.7}, 'tres': {'archivo': 'la-mia.jpg'}})
    fila('foto elegida: la huella es de lo que se leyó, aunque la cambie mientras se dibuja', '', huella == lista.get('fotos') != hashlib.sha256((suyas / 'fotos.json').read_bytes()).hexdigest())
    centro = 'crop=1080:300:0:540,scale=54:15:flags=area,format=gray'   # entre las dos sombras
    grises = {gris(x, centro): x for x in (d / 'dia-92' / '.cache' / 'fotos').glob('*.jpg')}
    orden = [FF, '-nostdin', '-v', 'error', '-i', suyas / 'la-mia.jpg', '-vf', 'scale=2016:2688:flags=lanczos,crop=1080:1920:94:614,' + centro, '-frames:v', '1', '-f', 'rawvideo', '-']
    pide, sale_vista = corre(orden, log=False)[1], gris(d / 'vistas' / '01-uno.jpg', 'scale=1080:1920,' + centro)
    cerca = min(grises, key=lambda g: distinto(g, sale_vista)) if grises else b''
    orden_de = lambda g: [sum(g[k::54]) for k in range(54)]
    def parecido(p, q):   # correlación: el filtro cambia los niveles, pero no hacia dónde se aclara la foto
        p, q = orden_de(p), orden_de(q)
        mp, mq = sum(p) / len(p), sum(q) / len(q)
        abajo = (sum((x - mp) ** 2 for x in p) * sum((y - mq) ** 2 for y in q)) ** .5
        return sum((x - mp) * (y - mq) for x, y in zip(p, q)) / abajo if abajo else 0
    x, y = distinto(cerca, sale_vista) / max(1, len(sale_vista[::7])), parecido(pide, sale_vista)
    fila('foto elegida: en la vista sale la suya, con el grano', f'diferencia {x:.1f} con su foto con grano, parecido {y:.2f} con la original', len(pide) == len(sale_vista) and x < 3 and y > .95)

    elige({'uno': {'muestra': muestra}, 'dos': {'muestra': muestra, 'x': 0.9, 'letrero': ''}, 'tres': {'archivo': 'la-mia.jpg'}})
    b, mal, _ = ficha()
    c, _, sale, _ = corre([PY, ARMAR, f], 'elegidas-muestra.log')
    fila('foto de muestra elegida a propósito: conserva su letrero y su encuadre, o los que él cambie, y el video sale', mal or f'código {c}, «{b["uno"]["letrero"]}» «{b["dos"]["letrero"]}»',
         c == 0 and bool(b) and b['uno']['de'] == b['dos']['de'] == 'elegida' and b['uno']['letrero'] == viejo and b['uno']['foto']['zoom'] == 1.5 and b['uno']['foto']['x'] == 0.2
         and b['dos']['letrero'] == '' and b['dos']['foto']['x'] == 0.9)
    elige({'uno': {'muestra': 'otra.jpg'}, 'tres': {'archivo': 'la-mia.jpg'}})
    b, mal, _ = ficha()
    c, texto_plan = plan()
    fila('foto de muestra elegida: si el episodio ya trae otra, vuelve a faltar', mal or b['uno']['de'], c == 0 and b['uno']['de'] == 'muestra' and 'ya no trae esa' in texto_plan)
    elige({'tres': {'archivo': 'no-esta.jpg'}})
    b, mal, _ = ficha()
    c, texto_plan = plan()
    fila('foto elegida que ya no está: el video no se arma, y el taller lo sabe', mal or f'código {c}', c == 1 and 'No encuentro la foto del bloque «tres»' in texto_plan and bool(b) and b['tres']['foto']['archivo'] is None)
    for nombre, malo, dice in (('no es JSON', '{"uno": ', 'No pude leer'), ('una lista', '[]', 'un objeto por bloque'), ('una ruta en vez de un nombre', {'uno': {'archivo': '../x.jpg'}}, 'el nombre de una foto'),
                               ('las dos cosas a la vez', {'uno': {'archivo': 'x.jpg', 'muestra': muestra}}, 'el nombre de una foto'), ('un campo que no existe', {'uno': {'archivo': 'x.jpg', 'giro': 3}}, 'el nombre de una foto'),
                               ('un encuadre imposible', {'uno': {'archivo': 'x.jpg', 'zoom': 0.5}}, 'fotos.json, «zoom» va de 1 en adelante')):
        elige(malo)
        c, texto_plan = plan()
        _, mal, _ = ficha()
        fila(f'error claro: fotos.json con {nombre}', f'código {c}', c == 1 and dice in texto_plan and dice in mal and 'Traceback' not in texto_plan + mal)
    fila('foto por elegir: el episodio queda como estaba', '', f.read_bytes() == antes)

    # Cuál «dia» es el título de la serie y cuál el letrero de la foto, que se va con ella.
    titulos, letreros = ['Día 92', 'Dia N de hablar sobre el agua', 'DÍA 92 de hablar\nsobre el agua', 'Día __ de hablar sobre el agua'], ['Día 12 de noviembre de 2026, Tonalá', 'Día 3 sin agua', 'Diario de la obra']
    otro, bloque = d / 'dia-92' / 'letreros.json', lambda i, dia, **mas: {'id': f'b{i}', 'modo': 'completo', 'foto': muestra, 'graficos': [{'tipo': 'dia', 'texto': dia, **mas}, texto]}
    def escribe(bloques):
        otro.write_text(json.dumps({'dia': 92, 'fondo': 'foto', 'tomas': str(d / 'dia-92' / 'tomas'), 'bloques': bloques}, ensure_ascii=False), encoding='utf-8')
    escribe([bloque(i, x) for i, x in enumerate(titulos + letreros)] + [{**bloque('t', 'Un letrero', entra='40%'), 'duracion': 10}])
    elige({f'b{i}': {'archivo': 'la-mia.jpg'} for i in range(len(titulos + letreros))})
    c, out, mal, _ = corre([PY, ARMAR, otro, '--ficha'], 'elegidas-letreros.log')
    b = {x['id']: x for x in json.loads(out)['bloques']} if c == 0 else {}
    quedan = [x['config']['graficos'][0]['texto'] for k, x in b.items() if k != 'bt' and x['config']['graficos'][0]['tipo'] == 'dia']
    fila('letrero de la foto: el título de la serie se queda, y una fecha que empieza con «Día 12» se va con la de muestra', f'código {c}, {len(quedan)} títulos', quedan == titulos)
    fila('letrero de la foto: el taller sabe en qué segundo entra, y abre un bloque sin duración', f'{b["bt"]["entra"]} s' if b else mal, bool(b) and b['bt']['entra'] == 4 and b['b0']['segundos'] == 5)
    dos = bloque(0, 'Un letrero')
    dos['graficos'].append({'tipo': 'dia', 'texto': 'Otro letrero', 'entra': 2})
    escribe([dos])
    elige({})
    c, _, sale, _ = corre([PY, ARMAR, otro, '--ficha'], 'elegidas-dos.log')
    fila('error claro: dos letreros en una foto', f'código {c}', c == 1 and 'una foto lleva un solo letrero' in sale and 'Traceback' not in sale)
    escribe([{**bloque(0, 'Día 92 de hablar sobre el agua'), 'duracion': 1}])
    elige({'b0': {'archivo': 'la-mia.jpg', 'letrero': 'Tala'}})
    c, _, sale, _ = corre([PY, ARMAR, otro, '--plan'], 'elegidas-encima.log')
    fila('letrero de la foto: si el bloque lleva también el título, avisa que van en el mismo lugar', f'código {c}', c == 0 and 'los dos van en el mismo lugar' in sale)


def orilla(archivo, n):
    """En qué columna empieza lo claro, en el cuadro n: así se sabe qué foto se ve, o qué cuadro de un video. Entre las dos sombras."""
    x = gris(archivo, f'select=eq(n\\,{n}),crop=1080:300:0:540,scale=1080:1:flags=area,format=gray')
    orden = sorted(x)
    if len(x) != 1080 or orden[-60] - orden[60] < 40:
        return None
    medio = (orden[60] + orden[-60]) / 2
    return next(k for k in range(1080) if x[k] > medio)


def hace_barra(archivo, dura):
    """Un video oscuro donde lo claro avanza 10 px por cuadro desde x = 60, y a los 3 segundos se va: su orilla dice qué cuadro es. overlay cuenta desde 1."""
    gris_de = lambda c: f'color=c={c}:s=1080x1920:r=30:d={dura}'
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', gris_de('0x303030'), '-f', 'lavfi', '-i', gris_de('0xd0d0d0'), '-filter_complex',
           "[0][1]overlay=x='50+10*n':y=0:enable='lte(n,90)',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", '-c:v', 'libx264', '-crf', '10', '-colorspace', 'bt709', '-color_range', 'tv', archivo], f'barra-{archivo.parent.name}-{archivo.stem}.log')
    return archivo


def prueba_historia():
    """De qué carpeta salen las fotos de un episodio: la de su historia, tenga el número que tenga, y nunca la de otra."""
    d = D / 'historia'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    for g in ('dia-04-uno', 'dia-05-dos', 'banco-tres', 'banco-uno'):
        (d / f'guion-{g}.md').write_text('x', encoding='utf-8')
    fotos, mal, no_dice = d / 'serie' / 'fotos', [], 'no hay ningún guion'
    casos = (('graficos/dia-04', None, 'uno'), ('graficos/dia-04', 'uno', 'uno'), ('graficos/banco-tres', None, 'tres'), ('graficos/banco-tres', 'tres', 'tres'), ('graficos/banco-uno', None, 'banco-uno'),   # la del banco se llama como la de un Día, y es otra
             ('graficos/dia-09', None, None), ('suelto/dia-04', None, None), ('suelto/dia-04', 'uno', 'uno'),
             ('graficos/dia-04', 'dos', 'ahora es dia-05'), ('graficos/dia-05', 'tres', 'ahora es banco-tres'), ('graficos/dia-04', 'nadie', no_dice), ('graficos/dia-04', 'Los Tanques', 'sin su número'))
    for carpeta, dice, espera in casos:
        try:
            sale = armar.carpeta_fotos({'tomas': str(d / 'serie' / 'dia-04' / 'tomas'), **({'historia': dice} if dice else {})}, d / carpeta)
        except armar.Fallo as e:
            sale = str(e)
        bien = sale == (fotos / espera if espera else d / 'serie' / 'dia-04' / 'fotos') if isinstance(sale, Path) else ' ' in str(espera) and espera in sale
        if not bien:
            mal.append(f'{carpeta} «{dice}»: {sale}')
    fila('fotos por historia: la dice el episodio o el guion de su número; si no son la misma, se detiene', '; '.join(mal) or f'{len(casos)} casos', not mal)
    ep = {'dia': 4, 'tomas': str(d / 'dia-04' / 'tomas'), 'salida': str(d / 'dia-04.mp4'), 'bloques': [{'modo': 'completo', 'graficos': [{'tipo': 'dia', 'texto': 'Día 4 de hablar sobre el agua en Guadalajara'}]}]}
    del_6, mal = [{'modo': 'completo', 'graficos': [{'tipo': 'texto', 'texto': 'Como en el Día 6'}]}, {'modo': 'completo', 'graficos': [{'tipo': 'dia', 'texto': 'Día\N{NO-BREAK SPACE}6 de hablar sobre el agua en Guadalajara'}]}], []
    casos = (('graficos/dia-04', {}, ''), ('graficos/dia-04', {'dia': '4'}, ''), ('graficos/banco-tres', {'dia': None}, ''), ('suelto/dia-04', {'dia': 6}, ''), ('graficos/dia-04', {'dia': None}, 'le falta «dia»'),
             ('graficos/dia-04', {'dia': 6}, 'pero «dia» dice 6.'), ('graficos/dia-04', {'tomas': str(d / 'dia-06' / 'tomas')}, 'pero «tomas» apunta a dia-06.'), ('graficos/dia-04', {'salida': str(d / 'dia-06.mp4')}, 'pero «salida» apunta a dia-06.'),
             ('graficos/dia-04', {'bloques': del_6}, 'pero un letrero dice «Día 6 de hablar…».'))
    for carpeta, cambios, espera in casos:
        f, dice = d / carpeta / 'episodio.json', ''
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({**ep, **cambios}), encoding='utf-8')
        try:
            armar.carga(f)
        except armar.Fallo as e:
            dice = str(e)
        if espera not in dice or bool(espera) != bool(dice):
            mal.append(f'{carpeta} {cambios}: {dice}')
    fila('el número: el episodio, sus tomas, su video y sus letreros dicen el de su carpeta, o se detiene', '; '.join(mal) or f'{len(casos)} casos', not mal)


def prueba_videos():
    """Los videos que van de fondo: el cuadro que está en pantalla en su segundo, los colores de uno en HDR, y el mismo video con dos nombres."""
    d = D / 'videos'
    if d.exists():
        shutil.rmtree(d)
    suyas, cache = d / 'dia-94' / 'fotos', d / 'cache'
    suyas.mkdir(parents=True)
    barra = hace_barra(suyas / 'barra.mp4', 4)
    for nombre, quita in (('hueco', 'between(n,20,27)'), ('quieto', 'between(n,20,109)')):   # quieto: el cuadro 19 se queda 3 segundos, como en una grabación de pantalla
        corre([FF, '-nostdin', '-y', '-i', barra, '-vf', f"select='not({quita})'", '-fps_mode', 'passthrough', '-c:v', 'libx264', '-crf', '10', d / f'{nombre}.mp4'], f'videos-{nombre}.log')

    def ve(nombre, desde):
        n = armar.saca_cuadros(d / f'{nombre}.mp4', desde, 6, d / 'sueltos', f'{nombre}-{desde}-', cache, nombre)
        return [orilla(x, 0) or -1 for x in sorted((d / 'sueltos').glob(f'{nombre}-{desde}-*.jpg'))], n
    (v, _), (_, final) = ve('hueco', .81), ve('hueco', 3.9)
    fila('video: cada cuadro es el que está en pantalla en su segundo, aunque al video le falten, y llega al último', f'{v}, {final} al final',
         len(v) == 6 and all(abs(a - b) <= 4 for a, b in zip(v, (250, 250, 250, 250, 340, 350))) and final == 3)
    v, _ = ve('quieto', 2.9)
    fila('video: también si se queda muchos segundos en el mismo cuadro', str(v), len(v) == 6 and all(abs(x - 250) <= 4 for x in v))

    # Un video del iPhone (HLG): sin pasarlo a los colores del episodio, sale deslavado.
    franjas = ''.join(f',drawbox=x=0:y={y}:w=540:h=160:c={c}:t=fill' for y, c in ((240, '0xc03028'), (400, '0x2f8f46'), (560, '0x3a55b0')))
    hlg, a_mano = d / 'hlg.mov', d / 'a-mano.mp4'
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', f'color=c=0x202020:s=540x960:r=30:d=1,format=rgb24{franjas}', '-vf',
           'scale=in_primaries=bt709:in_transfer=bt709:out_primaries=bt2020:out_transfer=arib-std-b67:out_color_matrix=bt2020nc:out_range=tv', '-c:v', 'hevc_videotoolbox', '-profile:v', 'main10', '-pix_fmt', 'p010le', '-b:v', '4M',
           '-tag:v', 'hvc1', '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv', hlg], 'videos-hlg.log')
    corre(['/usr/bin/avconvert', '--source', hlg, '--preset', 'PresetHighestQuality', '--output', a_mano, '--replace'], 'videos-a-mano.log')
    pide = lambda x: ({'id': x.stem}, {'archivo': str(x), 'desde': 0, 'zoom': 1, 'x': .5, 'y': .5}, x)
    rgb = lambda x: gris(x, 'select=eq(n\\,0),scale=54:96:flags=area,format=rgb24')
    with ThreadPoolExecutor(2) as ex:
        (c1, q1), (c2, q2) = ex.map(lambda x: (armar.clip(*pide(x), 6, cache), armar.cuadro_de(*pide(x), .1, cache)), (hlg, a_mano))
    lejos = [distinto(rgb(a), rgb(b)) / (54 * 96 * 3 / 7) for a, b in ((c1, c2), (q1, q2))]
    fila('video en HDR: pasa a los colores del episodio, en el video y en las vistas', f'{armar.colores(hlg).get("color_transfer")}, a {lejos[0]:.2f} y {lejos[1]:.2f} niveles del que pasó Apple',
         armar.colores(hlg).get('color_transfer') in armar.HDR and max(lejos) < 1)

    vp9 = d / 'vp9.mp4'   # en HDR también, pero en un formato que el convertidor de Apple no abre
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'color=c=0x808080:s=320x568:r=30:d=0.5,format=yuv420p10le,setparams=color_primaries=bt2020:color_trc=smpte2084:colorspace=bt2020nc',
           '-c:v', 'libvpx-vp9', '-cpu-used', '8', vp9], 'videos-vp9.log')
    try:
        dice = f'lo dejó pasar: {armar.clip(*pide(vp9), 6, cache)}'
    except armar.Fallo as e:
        dice = str(e)
    fila('video en HDR que macOS no puede pasar: se detiene, dice cuál es y qué hacer', dice.splitlines()[0],
         all(x in dice for x in ('Bloque «vp9»: vp9.mp4 está en HDR', 'su formato es vp9', 'Escoge otro video en el taller')) and not list((cache / 'clips').glob('*.tmp*')))

    # El mismo video guardado con dos nombres, uno en cada toma: se le pone el grano una sola vez.
    shutil.copy(barra, suyas / 'otra-barra.mp4')
    f = d / 'dia-94' / 'episodio.json'
    f.write_text(json.dumps({'fondo': 'foto', 'tomas': str(d / 'dia-94' / 'tomas'), 'salida': str(d / 'dia-94.mp4'),
                             'bloques': [{'id': i, 'modo': 'completo', 'duracion': 1, 'graficos': [{'tipo': 'texto', 'texto': 'Una frase', 'entra': -0.5}]} for i in ('uno', 'dos')]}), encoding='utf-8')
    (suyas / 'fotos.json').write_text(json.dumps({'uno': {'archivo': 'barra.mp4'}, 'dos': {'archivo': 'otra-barra.mp4'}}), encoding='utf-8')
    c, _, texto, _ = corre([PY, ARMAR, f, '--rapido'], 'videos-dos-nombres.log')
    fila('video: el mismo con dos nombres se prepara una sola vez', f'código {c}, {texto.count("poniendo el grano a")} vez', c == 0 and texto.count('poniendo el grano a') == 1)


def prueba_varias():
    """Varias fotos y videos en una toma: cada uno en su rato, con su letrero, detrás de él o encima. Van por historia, aunque el Día cambie de número."""
    d = D / 'varias'
    if d.exists():
        shutil.rmtree(d)
    ronda, serie = d / 'ronda', d / 'serie'
    f, tomas, suyas = ronda / 'graficos' / 'dia-93' / 'episodio.json', serie / 'dia-93' / 'tomas', serie / 'fotos' / 'la-prueba'
    for x in (f.parent, tomas, suyas):
        x.mkdir(parents=True)
    (ronda / 'guion-dia-93-la-prueba.md').write_text('# Día 93\n', encoding='utf-8')
    solas = d / 'solas' / 'tomas'   # él y el mapa sin nada encima, para comparar
    solas.mkdir(parents=True)
    for x in (tomas / '1.mov', tomas / '2.mov', solas / '1.mov'):
        x.symlink_to(TOMAS / '02-tono.mov')
    gris_de = lambda c: f'color=c={c}:s=1080x1920:r=30'
    for nombre, x in (('izq', 300), ('der', 800)):   # oscura, y clara desde x
        corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', gris_de('0x303030') + f',format=rgb24,drawbox=x={x}:y=0:w={1080 - x}:h=1920:c=0xd0d0d0:t=fill', '-frames:v', '1', '-q:v', '1', suyas / f'{nombre}.jpg'], f'varias-{nombre}.log')
    for nombre, dura in (('barra', 4), ('corta', 1)):
        hace_barra(suyas / f'{nombre}.mp4', dura)
    vista, muestra, titulo = pinta_mapa(d, []), str(D / 'foto.jpg'), {'tipo': 'dia', 'texto': 'Día 93 de hablar sobre el agua en Guadalajara', 'entra': -0.5}
    frase = {'tipo': 'texto', 'texto': 'Una frase', 'entra': -0.5}
    bloques = [{'id': '1-gancho', 'modo': 'yo', 'estimado': 2, 'desde': 1, 'hasta': 3, 'graficos': [titulo, frase]},
               {'id': '2-tubo', 'modo': 'recorte', 'foto': muestra, 'estimado': 2, 'vista': [1.3333], 'desde': 1, 'hasta': 3, 'graficos': [frase]},
               {'id': '3-recibo', 'modo': 'completo', 'foto': muestra, 'duracion': 2, 'graficos': [frase]},
               {'id': '4-mapa', 'modo': 'completo', 'mapa': vista, 'duracion': 2, 'graficos': [frase]},
               {'id': '5-sola', 'modo': 'completo', 'foto': muestra, 'duracion': 1, 'zoom': [1, 1], 'graficos': [frase, {'tipo': 'dia', 'texto': 'Foto de archivo', 'entra': -0.5, 'sale': '40%'}]}]
    f.write_text(json.dumps({'dia': 93, 'fondo': 'foto', 'tomas': str(tomas), 'salida': str(d / 'dia-93.mp4'), 'bloques': bloques}, ensure_ascii=False), encoding='utf-8')
    puestas = {'1-gancho': [{'archivo': 'izq.jpg', 'entra': .25, 'sale': .5, 'letrero': 'Echeverría, Guadalajara\nAgosto de 2026', 'de': 'x1'}, {'archivo': 'barra.mp4', 'entra': .6, 'sale': .9, 'desde': 1}],
               '2-tubo': [{'archivo': 'izq.jpg'}, {'archivo': 'barra.mp4'}, {'archivo': 'der.jpg'}],
               '3-recibo': [{'archivo': 'der.jpg', 'entra': 0}, {'archivo': 'corta.mp4', 'entra': .25}],
               '4-mapa': {'archivo': 'der.jpg'}, '7-sola': [{'archivo': 'izq.jpg', 'letrero': 'Tala'}], '9-nada': {'archivo': 'izq.jpg'}}

    def elige(e):
        (suyas / 'fotos.json').write_text(json.dumps(e, ensure_ascii=False), encoding='utf-8')

    def pide(*mas):
        c, out, texto, t = corre([PY, ARMAR, f, *mas], f'varias{"".join(str(x) for x in mas if str(x).startswith("--"))}.log')
        return c, out, texto, t
    elige(puestas)
    sin, g = d / 'sin.mp4', d / 'sin.json'
    g.write_text(json.dumps({'fondo': 'foto', 'tomas': str(solas), 'fotos': str(d / 'solas'), 'salida': str(sin), 'bloques': [bloques[0], bloques[3]]}, ensure_ascii=False), encoding='utf-8')
    with ThreadPoolExecutor(2) as ex:
        otro = ex.submit(corre, [PY, ARMAR, g, '--rapido'], 'varias-sin.log')
        c, _, texto, t = pide('--rapido', '--kit')
        otro.result()
    final = d / 'dia-93.mp4'
    v, _, _ = sonda(final) if final.exists() else ({}, {}, 0)
    if not fila('varias fotos: el episodio termina con sus 270 cuadros', f'código {c}, {cuadros(v)} cuadros, {t:.0f} s', c == 0 and cuadros(v) == 270):
        return
    izq, der = 540 - 240 * 1.06, 540 + 260 * 1.06   # donde queda la orilla de cada foto cuando se quita, ya acercada; en «5-sola» no se mueve
    espera = {15: 300, 29: izq, 36: 360, 53: 530, 60: 300, 79: izq, 80: 60, 99: 250, 100: 800, 119: der, 120: 800, 134: der, 135: 60, 164: 350, 179: 350, 198: 800, 224: der, 240: 300, 269: 300}
    hay = {n: orilla(final, n) for n in espera}
    mal = [f'{n}: {hay[n]} y no {x:.0f}' for n, x in espera.items() if hay[n] is None or abs(hay[n] - x) > 4]
    fila('varias fotos: cada una entra y sale en su cuadro, se acerca en su rato, y el video corre desde el segundo que se le pidió', '; '.join(mal) or f'{len(espera)} cuadros', not mal)
    nivel = lambda n: distinto(*(gris(x, f'select=eq(n\\,{k}),scale=270:480:flags=area,format=gray') for x, k in ((final, n), (sin, n if n < 60 else n - 120)))) / (270 * 480 / 7)
    solo_el, tapado = [nivel(n) for n in (0, 14, 30, 35, 54, 59, 180, 197, 225, 239)], [nivel(n) for n in (15, 29, 36, 53, 198, 224)]
    fila('varias fotos: antes, entre una y otra y después se ve él, o el mapa', f'cambia a lo más {max(solo_el):.2f} niveles; con foto, de {min(tapado):.0f} en adelante', max(solo_el) < 1 and min(tapado) > 10)
    claros = lambda n, y: sum(1 for p in gris(final, f'select=eq(n\\,{n}),crop=200:36:90:{y},format=gray') if p > 190)
    arriba, abajo = [claros(n, 262) for n in (15, 29, 40)], [claros(n, 302) for n in (15, 29, 40)]
    fila('varias fotos: el letrero de dos renglones sale con la suya, y el título de la serie con la que no trae', f'{arriba} {abajo}', min(arriba) > 150 and min(abajo[:2]) > 150 and abajo[2] < 20)
    entra = [claros(n, 262) for n in (240, 251, 252, 269)]
    fila('letrero de la foto: el que él escribe se quita cuando se quitaba el de muestra', str(entra), min(entra[:1]) > 60 and entra[3] < 20)
    parche = [sum(gris(final, f'select=eq(n\\,{n}),crop=50:300:4:540,format=gray')) / 15000 for n in range(36, 54, 4)]
    fila('video con grano: la luz no parpadea', f'lo oscuro va de {min(parche):.1f} a {max(parche):.1f}', max(parche) - min(parche) < 1.5)
    fila('varias fotos: avisa del video que se acaba antes, de las que cambiaron de toma y de la que ya no tiene', '', 'el video corta.mp4 se acaba 0.5 s antes' in texto
         and 'puso esas fotos en «7-sola», y el guion cambió: ahora van en «5-sola»' in texto and '«9-nada» no se usa: ese bloque ya no existe' in texto and texto.count('aviso:') == 3)
    capas = sorted(x.name for x in (d / 'dia-93-kit').glob('*') if '-foto' in x.name or '-mapa.' in x.name)
    fila('varias fotos: el kit las trae numeradas', ' '.join(capas), capas == ['01-1-gancho-foto-1.mp4', '01-1-gancho-foto-2.mp4', '02-2-tubo-foto-1.mp4', '02-2-tubo-foto-2.mp4', '02-2-tubo-foto-3.mp4',
                                                                           '03-3-recibo-foto-1.mp4', '03-3-recibo-foto-2.mp4', '04-4-mapa-foto.mp4', '04-4-mapa-mapa.jpg', '05-5-sola-foto.jpg'])
    _, out, _, _ = corre([FP, '-v', 'error', '-select_streams', 'v', '-show_entries', 'frame=pix_fmt,sample_aspect_ratio,color_range,color_space,chroma_location', '-of', 'csv=p=0', final], log=False)
    tipos = {l.strip() for l in out.decode().splitlines() if l.strip()}
    fila('varias fotos: los bloques salen con los mismos parámetros de video', f'{len(tipos)}: ' + ' / '.join(sorted(tipos)), len(tipos) == 1)

    c, out, mal, _ = pide('--ficha')
    j = json.loads(out) if c == 0 else {'bloques': [], 'fotos': '', 'sobran': []}
    b = {x['id']: x for x in j['bloques']}
    fila('varias fotos: van en la carpeta de su historia, y el taller sabe de qué toma vienen', mal or f'{Path(j["fotos"]).relative_to(d)} · {b["5-sola"]["viene"]}', c == 0 and Path(j['fotos']) == suyas and j['sobran'] == ['9-nada']
         and b['5-sola']['viene'] == '7-sola' and b['1-gancho']['viene'] == '1-gancho')
    fila('varias fotos: la ficha las trae en orden, con su rato, y dice qué tomas las llevan encima', ' '.join(f'{k}:{len(x["fotos"])}{"+" if x["tapa"] else ""}' for k, x in b.items()),
         bool(b) and [(len(x['fotos']), x['tapa'], x['lleva']) for x in b.values()] == [(2, True, True), (3, False, True), (2, False, True), (1, True, True), (1, False, True)]
         and [(x['nombre'], x['entra'], x['sale'], x['desde'], x['video'], x['letrero']) for x in b['1-gancho']['fotos']] == [('izq.jpg', .25, .5, 0, False, 'Echeverría, Guadalajara\nAgosto de 2026'), ('barra.mp4', .6, .9, 1, True, '')]
         and b['5-sola']['sale'] == .4 and not any('cortes' in x['config'] for x in b.values()))
    c, _, texto, _ = pide('--plan')
    fila('varias fotos: el plan dice cuándo sale cada una', f'código {c}', c == 0 and '· encima de Ricardo: izq.jpg de 0.5 a 1.0 s, barra.mp4 de 1.2 a 1.8 s' in texto
         and '· fotos de Ricardo: izq.jpg de 0.0 a 0.7 s, barra.mp4 de 0.7 a 1.3 s, der.jpg de 1.3 a 2.0 s' in texto and '· encima de Ricardo: der.jpg de 0.6 a 1.5 s' in texto and '· foto de Ricardo: izq.jpg' in texto)

    c, _, texto, _ = pide('--vistas', d / 'vistas')
    lista = json.loads((d / 'vistas' / 'vistas.json').read_text(encoding='utf-8')) if c == 0 else {'vistas': []}
    van, antes = [], {b['id']: sum(x['duracion'] if 'duracion' in x else x['hasta'] - x['desde'] for x in bloques[:i]) for i, b in enumerate(bloques)}
    for x in lista['vistas']:
        if x['bloque'][0] != '2':   # sin él en medio, la vista es el mismo cuadro que el video; medido aquí, un video da hasta 3 niveles menos, y un cuadro corrido pasa de 3.8
            n = round((antes[x['bloque']] + x['t']) * 30)
            van.append(distinto(gris(d / 'vistas' / x['archivo'], 'scale=270:480:flags=area,format=gray'), gris(final, f'select=eq(n\\,{n}),scale=270:480:flags=area,format=gray')) / (270 * 480 / 7))
    por = [sum(1 for x in lista['vistas'] if x['bloque'] == b['id']) for b in bloques]
    fila('varias fotos, vistas: cada foto sale en una, igual que en el video', f'{por}, {max(van or [999]):.1f} niveles', c == 0 and por == [2, 3, 2, 2, 1] and len(van) == 7 and max(van) < 3.3)
    justo = [[sum(gris(d / 'vistas' / x['archivo'], f'crop=30:150:{c}:270,format=gray')) / 4500 for c in (360, 410)] for x in lista['vistas'] if x['bloque'] == '2-tubo' and round(x['t'] * 30) == 40]
    fila('varias fotos, vistas: la que cae en un corte trae la foto que entra, no la que se va', f'{justo}, a los lados de la columna 800', len(justo) == 1 and justo[0][1] - justo[0][0] > 60)
    dicen = {b['id'][0]: [x.get('letrero', '?') for x in lista['vistas'] if x['bloque'] == b['id']] for b in bloques}
    fila('varias fotos, vistas: la lista dice en qué carpeta están las que se usaron, y el letrero de la que se ve', f'{lista.get("carpeta", "")}, {dicen}', Path(lista.get('carpeta', '')).expanduser() == suyas
         and dicen == {'1': ['Echeverría, Guadalajara\nAgosto de 2026', ''], '2': ['', '', ''], '3': ['', ''], '4': ['', None], '5': ['Tala']})

    clips = {x: x.stat().st_mtime_ns for x in (f.parent / '.cache', serie / 'dia-93' / '.cache') for x in x.glob('clips/*/clip.mp4')}
    elige({**puestas, '3-recibo': [{'archivo': 'der.jpg', 'entra': 0}, {'archivo': 'corta.mp4', 'entra': .3}]})
    c, _, texto, _ = pide('--solo', '3-recibo', '--rapido')
    corte = [orilla(d / 'dia-93.3-recibo.mp4', n) or -1 for n in (17, 18)] if c == 0 else [-1, -1]
    fila('video con grano: mover un corte no lo vuelve a hacer', f'{len(clips)} videos, {corte}', len(clips) == 3 and all(x.stat().st_mtime_ns == t for x, t in clips.items()) and 'poniendo el grano' not in texto
         and abs(corte[0] - der) <= 4 and abs(corte[1] - 60) <= 4)

    unas, tres = 'unas fotos dicen cuándo entran y otras no: se reparten parejo', [{'archivo': 'izq.jpg'}, {'archivo': 'der.jpg', 'entra': .5}, {'archivo': 'barra.mp4'}]
    for nombre, puso, dicen, no in (('si unas dicen cuándo entran y otras no, se reparten parejo, y lo avisa', {'2-tubo': tres}, (f'en «2-tubo» {unas}', 'izq.jpg de 0.0 a 0.7 s, der.jpg de 0.7 a 1.3 s, barra.mp4 de 1.3 a 2.0 s'), 'no sale'),
                                    ('lo mismo si eran de fondo y en esa toma ahora sale él', {'1-gancho': tres}, (f'en «1-gancho» {unas}', 'izq.jpg de 0.6 a 0.9 s, der.jpg de 0.9 a 1.2 s, barra.mp4 de 1.2 a 1.5 s'), 'no sale'),
                                    ('si a una no le queda ningún momento, lo avisa', {'2-tubo': [tres[0], tres[1], {**tres[2], 'entra': .5}]}, ('en «2-tubo», der.jpg no sale: no le queda ningún momento en la toma',), unas),
                                    ('a una toma que él dejó vacía no le tocan las de otra que ya no está', {'3-recibo': [], '3-viejo': tres[:1]}, ('«3-viejo» no se usa: ese bloque ya no existe',), 'puso esas fotos en')):
        elige(puso)
        c, _, texto, _ = pide('--plan')
        fila(f'varias fotos: {nombre}', f'código {c}', c == 0 and all(x in texto for x in dicen) and no not in texto)

    for nombre, malo, dice in (('una que entra antes de que se quite la otra', {'1-gancho': [{'archivo': 'izq.jpg', 'entra': .2, 'sale': .6}, {'archivo': 'der.jpg', 'entra': .5}]}, 'las fotos van en el orden en que salen'),
                               ('un «entra» en segundos', {'2-tubo': [{'archivo': 'izq.jpg', 'entra': 0}, {'archivo': 'der.jpg', 'entra': 3.5}]}, 'en qué parte de la toma, de 0 a 1'),
                               ('un «desde» que no es número', {'2-tubo': [{'archivo': 'barra.mp4', 'desde': '1'}]}, 'en qué segundo empieza el video'),
                               ('un video que no está', {'1-gancho': [{'archivo': 'otro.mp4'}]}, 'No encuentro el video del bloque «1-gancho»')):
        elige(malo)
        c, _, texto, _ = pide('--plan')
        fila(f'error claro: fotos.json con {nombre}', f'código {c}', c == 1 and dice in texto and 'Traceback' not in texto)


def movimientos(nombre, graficos, dur):
    """Los segundos en que cambia algo en un bloque de puros gráficos."""
    d = D / 'tiempos' / nombre
    d.mkdir(parents=True, exist_ok=True)
    (d / 'bloque.json').write_text(json.dumps({'modo': 'completo', 'duracion': dur, 'graficos': graficos}, ensure_ascii=False), encoding='utf-8')
    c, _, texto, _ = corre([herramienta('node'), armar.CAPTURAR, d / 'bloque.json', d], f'tiempos-{nombre}.log')
    if c:
        return None, texto
    t, s = 0.0, []
    for x in re.findall(r'^duration ([\d.]+)$', (d / 'lista.txt').read_text(encoding='utf-8'), re.M):
        s.append(round(t, 2))
        t += float(x)
    return s, json.loads((d / 'info.json').read_text(encoding='utf-8')).get('avisos')


def prueba_a_tiempo():
    """Los pasos del ciclo y la llave de las barras salen en su segundo: fuera de sus ratos no se mueve nada."""
    casos = (
        ('ciclo', [{'tipo': 'ciclo', 'entra': 0, 'cierra': 3, 'pasos': [{'texto': 'Uno', 't': 0.2}, {'texto': 'Dos', 't': 1.7}]}],
         'ciclo: cada paso sale en su segundo, su flecha justo antes y la vuelta se cierra cuando se pide', ((0, 0.65), (1.2, 2.15), (3, 3.55))),
        ('tramo', [{'tipo': 'barras', 'entra': 0, 'datos': [['2018', 3], ['2019', 1]], 'tramo': {'de': '2019', 'a': '2019', 'texto': 'Dos', 't': 2.5}}],
         'barras: la llave bajo los años sale en su segundo', ((0, 1.2), (2.5, 3.15))),
    )
    for nombre, graficos, titulo, ratos in casos:
        s, extra = movimientos(nombre, graficos, 4)
        if s is None:
            fila(titulo, extra.strip().splitlines()[-1] if extra.strip() else 'no dibujó', False)
            continue
        fuera = [x for x in s if not any(a - 0.02 <= x <= b + 0.02 for a, b in ratos)]
        vacios = [r for r in ratos if not any(r[0] <= x <= r[1] for x in s)]
        fila(titulo, f'{len(s)} cambios, {len(fuera)} fuera de tiempo, {len(vacios)} ratos sin movimiento, {len(extra or [])} avisos',
             not fuera and not vacios and not extra)


def prueba_cabe():
    """Ningún texto sale cortado: uno largo se encoge hasta caber y, si ni así cabe, la plantilla lo avisa."""
    largo = 'Aquí va una frase larga que ocupa muchos renglones y que tiene que caber completa en su lugar. '
    fuente = 'Quién lo dijo · dónde lo dijo · 1 de enero de 2026, p. 1'
    barras = {'tipo': 'barras', 'titulo': 'Un título de las barras que ocupa dos renglones completos', 'unidad': 'Millones de pesos',
              'datos': [['2018', 4], ['2019', 1]], 'fuente': fuente + '. ' + largo}
    casos = (
        ('cabe-cita', [{'tipo': 'cita', 'texto': largo * 4, 'fuente': fuente}, barras], 'una cita larga y unas barras con pie largo caben sin que nada salga cortado', False),
        ('cabe-numero', [{'tipo': 'numero', 'valor': '25.63 %', 'texto': largo * 2, 'fuente': fuente}, {'tipo': 'texto', 'texto': largo * 2}],
         'una cifra con texto largo y un texto caben sin que nada salga cortado', False),
        ('no-cabe', [{'tipo': 'cita', 'texto': largo * 40, 'fuente': fuente}], 'si un texto no cabe ni en su letra más chica, la plantilla avisa cuánto se corta', True),
    )
    for nombre, graficos, titulo, avisa in casos:
        s, extra = movimientos(nombre, graficos, 1)
        cortes = [a for a in extra or [] if 'se corta' in a] if s is not None else []
        fila(titulo, f'{len(cortes)} textos cortados, {len(extra or [])} avisos' if s is not None else 'no dibujó',
             s is not None and (bool(cortes) if avisa else not extra))


def color(archivo, cuadro, caja):
    """Color medio (rojo, verde, azul) de una zona del cuadro y cuánto varía de un píxel a otro: el grano se ve en lo segundo.
    Sin accurate_rnd, ffmpeg convierte con prisa y la medida sale hasta 4 niveles abajo de lo que trae el archivo. Un .jpg no es bt709."""
    x, y, w, h = caja
    entra = 'in_color_matrix=bt601:in_range=pc' if Path(archivo).suffix == '.jpg' else 'in_color_matrix=bt709:in_range=tv'
    _, out, _, _ = corre([FF, '-nostdin', '-v', 'error', '-i', archivo, '-vf',
                          f'select=eq(n\\,{cuadro}),scale={entra}:flags=accurate_rnd+full_chroma_int,format=gbrp,crop={w}:{h}:{x}:{y},format=rgb24',
                          '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], log=False)
    if len(out) != w * h * 3:
        return (-1, -1, -1), 999
    canales = [out[k::3] for k in range(3)]
    medias = [sum(c) / len(c) for c in canales]
    return tuple(medias), max((sum((v - m) ** 2 for v in c) / len(c)) ** .5 for c, m in zip(canales, medias))


VERDE, AZUL = (143, 179, 106), (47, 111, 208)


def pinta_mapa(d, nombres):
    """Una pintura de dos colores lisos, con su vista.json."""
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'color=c=0x8fb36a:s=2160x3840,format=rgb24,drawbox=x=1300:y=0:w=860:h=3840:c=0x2f6fd0:t=fill',
           '-frames:v', '1', d / 'vista.png'], f'{d.name}-vista.log')
    (d / 'vista.json').write_text(json.dumps({'imagen': 'vista.png', 'ancho': 2160, 'alto': 3840, 'credito': 'Crédito de ejemplo', 'nombres': nombres}, ensure_ascii=False), encoding='utf-8')
    return str(d / 'vista.json')


def prueba_mapa():
    """El mapa pintado sale como se pintó: sin el filtro, el grano ni la sombra de las fotos. La misma imagen puesta como «foto» sí
    los lleva, y así consta que la medida los ve. Los nombres salen donde y cuando se pide."""
    d = D / 'mapa'
    if d.exists():
        shutil.rmtree(d)
    tomas = d / 'dia-94' / 'tomas'
    tomas.mkdir(parents=True)
    (tomas / '1.mov').symlink_to(TOMAS / '02-tono.mov')
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=1080x1920:rate=30:duration=1', '-vf',
           'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '12', '-colorspace', 'bt709',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', d / 'vuelo.mp4'], 'mapa-vuelo.log')
    vista = pinta_mapa(d, [{'nombre': 'Río\nUno', 'x': .3, 'y': .3, 'lado': 'der', 'punto': 'azul'},
                           {'nombre': 'Presa Dos', 'x': .3, 'y': .45, 'lado': 'centro', 'grande': True}])
    letrero = {'tipo': 'texto', 'texto': 'Una frase corta'}
    ep = {'dia': 94, 'fondo': 'foto', 'tomas': str(tomas), 'salida': str(d / 'dia-94.mp4'), 'bloques': [
        {'id': 'limpio', 'modo': 'completo', 'mapa': vista, 'duracion': 1, 'graficos': [{**letrero, 'entra': '50%'}]},
        {'id': 'recorte', 'modo': 'recorte', 'mapa': {'vista': vista, 'nombres': [{'nombre': 'Presa Dos', 't': '40%'}]}, 'desde': 1, 'hasta': 2, 'graficos': []},
        {'id': 'foto', 'modo': 'completo', 'foto': {'archivo': str(d / 'vista.png')}, 'duracion': .5, 'graficos': []},
        {'id': 'vuelo', 'modo': 'completo', 'mapa': str(d / 'vuelo.mp4'), 'duracion': 1.5, 'graficos': []}]}
    f = d / 'dia-94' / 'episodio.json'
    f.write_text(json.dumps(ep, ensure_ascii=False), encoding='utf-8')
    c, _, texto, t = corre([PY, ARMAR, f, '--rapido', '--kit'], 'mapa.log')
    final = d / 'dia-94.prueba.mp4'
    v, _, _ = sonda(final) if final.exists() else ({}, {}, 0)
    fila('mapa pintado: el episodio termina con sus 120 cuadros', f'código {c}, {cuadros(v)} cuadros, {t:.0f} s', c == 0 and cuadros(v) == 120)
    if not final.exists():
        return
    zonas = (((60, 30, 400, 160), VERDE), ((60, 1740, 400, 160), VERDE), ((760, 30, 280, 160), AZUL), ((760, 1740, 280, 160), AZUL))

    def lejos(n):   # lo peor de las cuatro zonas: cuánto cambia el color y cuánto varía entre píxeles
        r = [(color(final, n, caja), pintado) for caja, pintado in zonas]
        return max(abs(a - b) for (m, _), p in r for a, b in zip(m, p)), max(s for (_, s), _ in r)
    (c1, g1), (c2, g2), (c3, g3) = lejos(25), lejos(58), lejos(70)
    fila('mapa pintado: los colores salen como se pintaron, arriba y abajo', f'a lo más {max(c1, c2):.1f} niveles de 255', max(c1, c2) <= 3)
    fila('mapa pintado: no lleva grano', f'varía {max(g1, g2):.2f}', max(g1, g2) < 1)
    fila('mapa pintado: la medida sí ve el filtro y el grano en una foto', f'{c3:.0f} niveles, varía {g3:.1f}', c3 > 12 and 2 < g3 < 900)

    def claros(n, x, y, w, h):
        return sum(1 for p in gris(final, f'select=eq(n\\,{n}),crop={w}:{h}:{x}:{y},format=gray') if p > 225)
    uno, dos = (340, 520, 240, 112), (200, 830, 260, 70)
    vistos = [claros(5, *uno), claros(5, *dos), claros(35, *uno), claros(58, *uno), claros(32, *dos), claros(58, *dos)]
    fila('mapa pintado: en completo salen los nombres; en recorte, solo el pedido y a su tiempo', str(vistos),
         vistos[0] > 500 and vistos[1] > 500 and vistos[2] == vistos[3] == vistos[4] == 0 and vistos[5] > 500)
    dif = []
    for en_final, en_vuelo in ((75, 0), (90, 15), (104, 29), (119, 29)):
        a, b = (gris(x, f'select=eq(n\\,{k}),scale=108:192:flags=area,format=gray') for x, k in ((final, en_final), (d / 'vuelo.mp4', en_vuelo)))
        dif.append(distinto(a, b) / len(a[::7]) if a and len(a) == len(b) else 999)
    fila('mapa pintado: un vuelo corre cuadro por cuadro y al final se queda en el último', ' '.join(f'{x:.2f}' for x in dif), max(dif) < 1.5)
    capas = sorted(x.name for x in (d / 'dia-94.prueba-kit').glob('*'))
    fila('mapa pintado: el kit trae el mapa y no lo llama foto', ' '.join(x for x in capas if 'mapa' in x or 'foto' in x),
         {'01-limpio-mapa.jpg', '02-recorte-mapa.jpg', '03-foto-foto.mp4', '04-vuelo-mapa.mp4'} <= set(capas))
    fila('mapa pintado: al final da el crédito, y avisa que el vuelo no lo trae', '', texto.count('crédito del mapa, para la publicación: Crédito de ejemplo') == 1
         and texto.count('vuelo.mp4 no trae su crédito') == 1 and texto.count('no trae su crédito') == 1)
    _, puestos = armar.revisa_mapa({'vista': vista, 'zoom': 2, 'x': 0, 'y': 1}, d, 'x', 'completo')
    lugar = [puestos[0]['x'], puestos[0]['y']]
    fila('mapa pintado: con zoom, los nombres siguen en su lugar', str(lugar), lugar == [648, -768])
    # como las plantas 1 y 4 en el mapa: la segunda no cabe a su derecha (la tapa TikTok) ni a su izquierda (pisa a la primera)
    (d / 'lleno.json').write_text(json.dumps({'imagen': 'vista.png', 'ancho': 2160, 'alto': 3840, 'credito': '', 'nombres': [
        {'nombre': 'Planta Una', 'x': .453, 'y': .425, 'lado': 'der', 'punto': 'azul'}, {'nombre': 'Planta Cuatro', 'x': .627, 'y': .407, 'lado': 'der', 'punto': 'azul'},
        {'nombre': 'Lago', 'x': .3, 'y': .2, 'lado': 'centro', 'grande': True}, {'nombre': 'Encimado', 'x': .3, 'y': .2, 'lado': 'centro'}]}), encoding='utf-8')
    g = d / 'dia-94' / 'lleno.json'
    g.write_text(json.dumps({**ep, 'bloques': [{'id': 'lleno', 'modo': 'completo', 'mapa': str(d / 'lleno.json'), 'duracion': 1, 'graficos': []}]}), encoding='utf-8')
    _, _, texto, _ = corre([PY, ARMAR, g, '--vistas', d / 'vistas'], 'mapa-lleno.log')
    vista_jpg = d / 'vistas' / '01-lleno.jpg'
    arriba = sum(1 for p in gris(vista_jpg, 'crop=120:26:279:356,format=gray') if p > 225) if vista_jpg.exists() else 0
    calla = [x.split('«')[1].split('»')[0] for x in texto.splitlines() if 'no cabe en este encuadre' in x]
    fila('mapa pintado: un nombre sin lugar a los lados sube; el que no cabe se avisa', f'{arriba} claros, avisa {calla}', arriba > 150 and calla == ['Encimado'])
    (d / 'rota.json').write_text('{"imagen": "vista.png", ', encoding='utf-8')
    (d / 'manca.json').write_text(json.dumps({'imagen': 'vista.png', 'ancho': 2160, 'nombres': []}), encoding='utf-8')
    (d / 'sin-pintura.json').write_text(json.dumps({'imagen': 'no-esta.png', 'ancho': 2160, 'alto': 3840, 'nombres': []}), encoding='utf-8')
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=640x360:rate=30:duration=0.2', '-pix_fmt', 'yuv420p', d / 'acostado.mp4'], 'mapa-acostado.log')
    malos = (
        ('la vista no está', {'mapa': 'no-esta'}, 'no encuentro el mapa'),
        ('un nombre que no trae', {'mapa': {'vista': vista, 'nombres': ['Tres']}}, 'no tiene el nombre «Tres». Tiene: Río Uno, Presa Dos'),
        ('zoom de menos de 1', {'mapa': {'vista': vista, 'zoom': .5}}, 'va de 1 en adelante'),
        ('el tiempo de un nombre mal escrito', {'mapa': {'vista': vista, 'nombres': [{'nombre': 'Río Uno', 't': 'luego'}]}}, 'el «t» de un nombre'),
        ('mapa y foto a la vez', {'mapa': vista, 'foto': str(D / 'foto.jpg')}, 'en lugar de «foto»'),
        ('en un bloque yo', {'modo': 'yo', 'mapa': vista}, 'en modo recorte o completo'),
        ('el mapa puesto como foto', {'foto': '../mapa-pintado/ciudad.png'}, 'no lleva el filtro ni el grano'),
        ('un vuelo con zoom', {'mapa': {'vista': str(d / 'vuelo.mp4'), 'zoom': 2}}, 'un vuelo del mapa va entero'),
        ('un vuelo acostado', {'mapa': str(d / 'acostado.mp4')}, 'saldría estirado'),
        ('la imagen en lugar de su vista', {'mapa': str(d / 'vista.png')}, 'no su imagen: "mapa": "vista"'),
        ('una vista a medio escribir', {'mapa': str(d / 'rota.json')}, 'no es una vista del mapa pintado'),
        ('una vista sin su alto', {'mapa': str(d / 'manca.json')}, 'no es una vista del mapa pintado'),
        ('una vista sin su pintura', {'mapa': str(d / 'sin-pintura.json')}, 'falta la pintura'),
        ('algo que «mapa» no lleva', {'mapa': {'vista': vista, 'nombre': 'Río Uno'}}, '«mapa» no lleva «nombre»'),
        ('un solo nombre, sin lista', {'mapa': {'vista': vista, 'nombres': 'Río Uno'}}, '«nombres» es una lista'),
        ('un nombre repetido', {'mapa': {'vista': vista, 'nombres': ['Río Uno', {'nombre': 'Río Uno', 't': 1}]}}, '«nombres» repite «Río Uno»'))
    fallan = []
    for k, (nombre, cambio, espera) in enumerate(malos):
        g = d / 'dia-94' / f'malo-{k}.json'
        g.write_text(json.dumps({**ep, 'bloques': [{'id': 'b', 'modo': 'completo', 'duracion': 1, 'graficos': [], **cambio}]}, ensure_ascii=False), encoding='utf-8')
        c, _, texto, _ = corre([PY, ARMAR, g, '--plan'], f'mapa-error-{k}.log')
        if c != 1 or espera not in texto or 'Traceback' in texto:
            fallan.append(nombre)
    fila('mapa pintado: cada error se explica', f'{len(malos) - len(fallan)} de {len(malos)}' + (f' (mal: {"; ".join(fallan)})' if fallan else ''), not fallan)


def prueba_mapa_vistas():
    """El mapa en las vistas quietas: el velo va solo detrás de lo que se ve, un nombre que no sale dice por qué, y un vuelo sale con sus colores."""
    d = D / 'mapa-vistas'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    vista = pinta_mapa(d, [{'nombre': 'Libre', 'x': .3, 'y': .3, 'lado': 'der', 'punto': 'azul'}, {'nombre': 'Entre letras', 'x': .25, 'y': .72, 'lado': 'der', 'punto': 'azul'},
                           {'nombre': 'Muy abajo', 'x': .3, 'y': .9, 'lado': 'centro'}, {'nombre': 'Muy arriba', 'x': .3, 'y': .05, 'lado': 'centro'},
                           {'nombre': 'En medio', 'x': .5, 'y': .45, 'lado': 'centro'}, {'nombre': 'De lado', 'x': .3, 'y': .39, 'lado': 'der', 'punto': 'azul'}])
    # su imagen dura un segundo y el último cuadro es azul; su audio dura dos
    corre([FF, '-nostdin', '-y', '-f', 'lavfi', '-i', 'color=c=0x8fb36a:s=1080x1920:r=30:d=1,format=rgb24,drawbox=c=0x2f6fd0:t=fill:enable=eq(n\\,29)',
           '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000:duration=2', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd,format=yuv420p', '-c:v', 'libx264', '-crf', '8',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', d / 'vuelo.mp4'], 'mapa-vistas-vuelo.log')
    largo = 'un hecho que tarda en salir y que por eso ocupa cinco renglones de este letrero, para que el último quede lejos de lo que ya se ve en la pantalla y del velo que lleva detrás'
    liso = {'vista': vista, 'nombres': []}
    bloques = [
        {'id': 'frase', 'mapa': liso, 'estimado': 3, 'vista': [.3, 1.9, 2.8], 'graficos': [{'tipo': 'texto', 'texto': 'Una frase corta', 'entra': 1, 'sale': 2.2}]},
        {'id': 'linea', 'mapa': liso, 'estimado': 5, 'vista': 1.5, 'graficos': [{'tipo': 'linea', 'filas': [{'t': 0, 'anio': str(2019 + k), 'texto': 'Un hecho'} for k in range(4)] + [{'t': 4, 'anio': '2026', 'texto': largo}]}]},
        {'id': 'ciclo', 'mapa': liso, 'estimado': 5, 'vista': 1.5, 'graficos': [{'tipo': 'ciclo', 'pasos': [{'texto': 'Uno', 't': 0}] + [{'texto': x, 't': 4} for x in ('Dos', 'Tres', 'Cuatro')]}]},
        {'id': 'nombres', 'mapa': vista, 'estimado': 3, 'graficos': [{'tipo': 'numero', 'valor': '35 %', 'texto': 'una cifra de ejemplo'}]},
        {'id': 'cerca', 'mapa': {'vista': vista, 'zoom': 2, 'x': 1, 'y': 0}, 'estimado': 3, 'graficos': []},
        {'id': 'pedido', 'mapa': {'vista': vista, 'zoom': 3, 'x': 1, 'y': 0, 'nombres': ['Libre']}, 'estimado': 3, 'graficos': []},
        {'id': 'figura', 'modo': 'recorte', 'mapa': {'vista': vista, 'nombres': ['En medio', 'De lado']}, 'estimado': 3, 'graficos': []},
        {'id': 'vuelo', 'mapa': str(d / 'vuelo.mp4'), 'estimado': 3, 'vista': [.3, 2.8], 'graficos': []}]
    f = d / 'episodio.json'
    f.write_text(json.dumps({'dia': 93, 'fondo': 'foto', 'bloques': [{'modo': 'completo', **b} for b in bloques]}, ensure_ascii=False), encoding='utf-8')
    c, _, texto, _ = corre([PY, ARMAR, f, '--vistas', d / 'vistas'], 'mapa-vistas.log')
    hechas = sorted(x.name for x in (d / 'vistas').glob('*.jpg'))
    if not fila('mapa pintado, vistas: salen todas', f'código {c}, {len(hechas)}', c == 0 and len(hechas) == 11):
        return

    def ve(nombre, x, y, w, h):   # las vistas miden la mitad
        return color(d / 'vistas' / f'{nombre}.jpg', 0, (x // 2, y // 2, w // 2, h // 2))[0]

    def lejos(medio, pintado):
        return max(abs(a - b) for a, b in zip(medio, pintado))
    antes, durante, luego = (ve(f'01-frase-{k}', 200, 1506, 200, 28) for k in (1, 2, 3))
    fila('mapa pintado: el velo sale con las letras y se va con ellas', f'verde {antes[1]:.0f}, {durante[1]:.0f}, {luego[1]:.0f}',
         max(lejos(antes, VERDE), lejos(luego, VERDE)) <= 3 and 80 < durante[1] < 140)
    x = [lejos(ve(n, 100, 1444, 300, 40), VERDE) for n in ('02-linea', '03-ciclo')]
    fila('mapa pintado: donde un renglón o un paso no ha salido, no hay velo', ' '.join(f'{v:.1f}' for v in x) + ' niveles', max(x) <= 3)
    x = ve('02-linea', 560, 1050, 80, 60)[1]   # cuatro renglones seguidos: sus velos se enciman
    fila('mapa pintado: donde se enciman varios velos no oscurece más', f'verde {x:.0f}; un velo entero da 72', 66 < x < 90)
    avisos, quien = {}, None
    for linea in texto.splitlines():
        if linea.strip().endswith('.jpg'):
            quien = linea.strip()[3:-4]
        elif 'aviso: el nombre' in linea and quien:
            avisos.setdefault(quien, []).append(linea.split('«')[1].split('»')[0] + ':' + linea.split('»')[1])
    esperados = {
        'nombres': ['Entre letras: no sale: las letras tapan su lugar en el mapa', 'Muy abajo: no sale: su lugar queda donde TikTok tapa el mapa', 'Muy arriba: no sale: su lugar queda donde TikTok tapa el mapa'],
        'pedido': ['Libre: no sale: su lugar queda fuera de este encuadre del mapa'],
        'figura': ['En medio: cae sobre tu figura, según la silueta de las vistas']}
    fila('mapa pintado: un nombre que no sale dice por qué, y si nadie lo pidió y queda fuera, no', f'{sum(map(len, avisos.values()))} avisos' if avisos == esperados else str(avisos), avisos == esperados)

    def claros(x, y, w, h):
        return sum(1 for p in gris(d / 'vistas' / '07-figura.jpg', f'crop={w // 2}:{h // 2}:{x // 2}:{y // 2},format=gray') if p > 225)
    izq, der = claros(140, 724, 156, 50), claros(350, 724, 50, 50)
    fila('mapa pintado: un nombre que caería en tu figura se pone del otro lado', f'{izq} claros a la izquierda, {der} a la derecha', izq > 100 and der == 0)
    x = [lejos(ve(f'08-vuelo-{k}', 100, 300, 800, 1200), c) for k, c in ((1, VERDE), (2, AZUL))]
    fila('mapa pintado: un cuadro del vuelo sale con sus colores, y pasado su final, el último', ' '.join(f'{v:.1f}' for v in x) + ' niveles', max(x) <= 3)
    borrosos = [l for l in texto.splitlines() if 'se ve borroso' in l]
    fila('mapa pintado: avisa cuando el zoom pasa del tamaño de la pintura', f'{len(borrosos)}', len(borrosos) == 1 and '«pedido»' in borrosos[0] and 'hasta 2 sale nítido' in borrosos[0])


def grupo_piezas():
    prueba_a_tiempo()
    prueba_cabe()
    bins = prueba_herramientas()
    if Path(bins.get('preparar', '')).exists():
        prueba_preparar(bins['preparar'])
    if Path(bins.get('ubicar', '')).exists():
        prueba_pdf(bins['ubicar'])


def grupo_agua():
    prueba_agua()
    prueba_fondo()


def grupo_episodio():
    bloques = prueba_episodio()
    if (E / 'dia-99.mp4').exists():
        prueba_kit(bloques)


def corre_grupo(g):
    LOCAL.filas = []
    t = time.time()
    try:
        g()
    except Exception as e:   # un grupo que truena no tapa lo que midieron los demás
        fila(f'{g.__name__}: corre completo', f'{type(e).__name__}: {e}', False)
    return LOCAL.filas, g.__name__, time.time() - t


def main():
    t0, piden = time.time(), sys.argv[1:]
    grupos = (grupo_piezas, prueba_cortes, prueba_vigilante, grupo_agua, prueba_foto, prueba_foto_acerca, prueba_elegidas, prueba_historia, prueba_videos, prueba_varias, prueba_mapa, prueba_mapa_vistas, grupo_episodio)
    if piden:
        grupos = [g for g in grupos if any(p in g.__name__ for p in piden)]
        if not grupos:
            sys.exit('No hay una parte con ese nombre. Hay: piezas, cortes, vigilante, agua, foto, foto_acerca, elegidas, historia, videos, varias, mapa, mapa_vistas, episodio')
    D.mkdir(parents=True, exist_ok=True)
    genera()
    for n in ('preparar', 'ubicar'):   # una sola vez y antes que nada: los grupos los usan al mismo tiempo
        corre([PY, ARMAR, '--herramienta', n], f'compilar-{n}-antes.log')
    FILAS, tiempos = [], []
    with ThreadPoolExecutor(len(grupos)) as ex:
        for filas, nombre, t in ex.map(corre_grupo, grupos):
            FILAS += filas
            tiempos.append(f'{nombre} {t:.0f} s')
    fallos = sum(1 for f in FILAS if f[2] == 'FAIL')
    pie = f'\n{len(FILAS) - fallos} de {len(FILAS)} sin fallas · {time.time() - t0:.0f} s ({", ".join(tiempos)}) · registros en {LOGS}'

    def tabla(corta):
        filas = [(a, b if not corta or len(b) <= 90 else b[:89] + '…', c) for a, b, c in FILAS]
        ancho, medido = max(len(f[0]) for f in filas), max(len(f[1]) for f in filas)
        lineas = [f'{"prueba".ljust(ancho)}  {"medido".ljust(medido)}  resultado', '-' * (ancho + medido + 11)]
        return '\n'.join(lineas + [f'{a.ljust(ancho)}  {b.ljust(medido)}  {c}' for a, b, c in filas]) + pie

    (D / 'resultado.txt').write_text(tabla(False) + '\n', encoding='utf-8')
    print(tabla(True))
    print('Estas pruebas solo miden números; cómo se ve el video lo revisa una persona.')
    return 1 if fallos else 0


if __name__ == '__main__':
    sys.exit(main())
