#!/usr/bin/env python3
"""Arma un episodio vertical (1080x1920, 30 cuadros/s) con las tomas del iPhone y los gráficos de la plantilla.

Uso:
  python3 armar.py EPISODIO.json [--plan] [--solo ID] [--kit] [--rapido]
  python3 armar.py EPISODIO.json --vistas CARPETA            (un cuadro quieto de cada bloque, sin necesitar las tomas)
  python3 armar.py EPISODIO.json --ficha                     (cada bloque en JSON, para el taller; no dibuja nada)
  python3 armar.py --ubicar DOCUMENTO.pdf PAGINA "frase"     (o PAGINA.png "frase")
"""
import argparse
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from pathlib import Path

ESTE = Path(__file__).resolve()
AQUI = ESTE.parent
PLANTILLA = AQUI / 'plantillas' / 'plantilla.html'
CAPTURAR = AQUI / 'capturar.mjs'
CHROME = AQUI / 'chrome.mjs'
FOTO_HTML = AQUI / 'plantillas' / 'foto.html'
GRANO_JS = AQUI / 'plantillas' / 'grano.js'
GRANO_HTML = AQUI / 'plantillas' / 'grano.html'
GRANO = AQUI / 'grano.mjs'
AGUA_JS = AQUI / 'plantillas' / 'agua.js'
AGUA_HTML = AQUI / 'plantillas' / 'agua.html'
AGUA = AQUI / 'agua.mjs'
CACHE_BIN = Path.home() / 'Library' / 'Caches' / 'guiones-video'
CUADROS_PY = 'experiments/animacion/terreno-pintado/cuadros.py'
MAPAS = Path.home() / 'Movies' / 'agua-gdl' / 'mapa-pintado'   # lo que deja cuadros.py
LADOS = {'der', 'izq', 'arriba', 'abajo', 'centro'}   # de qué lado de su punto va el nombre de un lugar; los acomoda foto.html
FPS = 30
W, H = 1080, 1920
SR = 48000
SPF = SR // FPS
PERSONA = 0.62
PERSONA_FOTO = 0.9   # con fondo de foto los textos van sobre el pecho, y la figura es más grande
TAPA = (0.3, 0.75)   # entre qué partes de la toma lo tapan las fotos, si no dicen cuándo: abre y cierra con su cara
QUIETA = 10   # segundos que una imagen puede llenar la pantalla sin que entre nada (.claude/rules/youtube.md)
ACERCA_FOTO = (1, 1.06)   # cada foto se acerca despacio en su rato, desde el encuadre que tiene; con "zoom": [1, 1] en el bloque, las de fondo se quedan quietas
ETIQUETAS = 'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv'
VERSION = '1'
LECTURA = '2'   # cámbiala si cambia cómo se sacan los cuadros de un clip: así se vuelven a hacer
HDR = {'arib-std-b67', 'smpte2084'}   # HLG, el de los iPhone, y PQ
VIDEOS = {'.mov', '.mp4', '.m4v'}
CONVERTIR = {'.heic', '.heif', '.tif', '.tiff'}
MODOS = ('yo', 'recorte', 'completo')
FONDOS = ('foto', 'agua', 'liso')
# Línea de agua, horizonte y hasta dónde llegan los gráficos sin que los salpique, en px. Las pruebas miden que la espuma no pase de ahí.
LINEAS = {'recorte': (1010, 1400, 940), 'completo': (1440, 1650, 1346)}
REQUERIDOS = {
    'dia': [], 'cita': ['texto'], 'oficio': ['pdf', 'pagina'], 'barras': ['datos'], 'numero': ['valor'],
    'texto': ['texto'], 'letrero': ['texto'], 'imagen': ['archivo'], 'ciclo': ['pasos'], 'linea': ['filas'], 'cierre': ['texto'],
}
CALIDADES = {'balanced': 1, 'accurate': 2}
ATORADO = 90
A_LA_VEZ = max(1, int(os.environ.get('GUIONES_A_LA_VEZ') or 3))   # gráficos y fotos que se dibujan al mismo tiempo; cada uno abre su Chrome
PARA = threading.Event()


class Fallo(Exception):
    pass


def programa(nombre):
    p = shutil.which(nombre)
    if p:
        return p
    candidatos = [Path(d) / nombre for d in ('/opt/homebrew/bin', '/usr/local/bin')]
    if nombre == 'node':
        candidatos += sorted(Path.home().glob('.local/share/mise/installs/node/*/bin/node'), key=lambda q: natural(q.parent.parent), reverse=True)
        candidatos += sorted(Path.home().glob('.nvm/versions/node/*/bin/node'), key=lambda q: natural(q.parent.parent), reverse=True)
    for p in candidatos:
        if p.exists():
            return str(p)
    raise Fallo(f'No encuentro el programa «{nombre}».')


def avance(texto):
    """Lo nuevo del registro: (si trae líneas que no son de estado, el último estado (cuadro, tamaño, tiempo) o None).
    Un ffmpeg atorado repite la misma línea de estado y nada más; uno sano cambia esos números o escribe otras cosas."""
    otras, estado = False, None
    for l in re.split(r'[\r\n]', texto):
        if not l.strip():
            continue
        if 'time=' in l and ('frame=' in l or 'size=' in l):
            estado = tuple(m.group(1) if m else '' for m in (re.search(rf'{k}=\s*(\S+)', l) for k in ('frame', 'size', 'time')))
        else:
            otras = True
    return otras, estado


def corre(cmd, log, que):
    log.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(c) for c in cmd]
    vigila = Path(cmd[0]).name == 'ffmpeg'
    atorado = False
    with open(log, 'w', encoding='utf-8', errors='replace') as f:
        f.write(' '.join(shlex.quote(c) for c in cmd) + '\n\n')
        f.flush()
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
        try:
            leido, resto, visto, quieto = 0, b'', None, time.monotonic()
            while True:
                try:
                    p.wait(timeout=1)
                    break
                except subprocess.TimeoutExpired:
                    pass
                if PARA.is_set():
                    raise Fallo(f'{que}: interrumpido.')
                if not vigila:
                    continue
                with open(log, 'rb') as g:
                    g.seek(leido)
                    nuevo = g.read()
                leido += len(nuevo)
                resto += nuevo
                corte = max(resto.rfind(b'\r'), resto.rfind(b'\n')) + 1
                otras, estado = avance(resto[:corte].decode('utf-8', 'replace'))
                resto = resto[corte:]
                if otras or (estado is not None and estado != visto):
                    quieto = time.monotonic()
                visto = estado or visto
                if time.monotonic() - quieto > ATORADO:
                    atorado = True
                    raise Fallo(f'{que}: ffmpeg se quedó atorado (no avanzó en {ATORADO:g} s) y lo detuve. '
                                f'Registro completo: {log}')
        finally:
            if p.poll() is None:
                if not atorado:
                    # Ctrl-C o kill: primero se le pide que termine, para que cierre lo suyo (node cierra su Chrome).
                    p.terminate()
                    try:
                        p.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        pass
                if p.poll() is None:
                    p.kill()
                p.wait()
    texto = log.read_text(encoding='utf-8', errors='replace')
    if p.returncode != 0:
        cola = '\n'.join(texto.splitlines()[-20:])
        raise Fallo(f'{que} falló (código {p.returncode}). Registro completo: {log}\nÚltimas líneas:\n{cola}')
    return texto


def a_la_vez(tareas):
    """Corre las tareas en hilos, A_LA_VEZ a la vez. Si una falla, o llega un Ctrl-C, las demás se detienen."""
    with ThreadPoolExecutor(A_LA_VEZ) as ex:
        futuros = [ex.submit(t) for t in tareas]
        try:
            for f in futuros:
                f.result()
        except BaseException:
            PARA.set()
            for f in futuros:
                f.cancel()
            raise


def senales():
    """SIGTERM y SIGHUP (un kill, cerrar la terminal) hacen lo mismo que Ctrl-C, así corre() detiene lo que tenía abierto."""
    def interrumpe(n, marco):
        raise KeyboardInterrupt
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, interrumpe)


def huella(*partes):
    return hashlib.sha256('\x00'.join(str(p) for p in partes).encode('utf-8')).hexdigest()[:16]


def firma(p):
    st = Path(p).stat()
    return f'{Path(p).resolve()}|{st.st_size}|{st.st_mtime_ns}'


def contenido(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def ruta(valor, base):
    p = Path(os.path.expanduser(str(valor)))
    return p if p.is_absolute() else (base / p)


def natural(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', p.name)]


def compila(nombre):
    src = AQUI / f'{nombre}.swift'
    destino = CACHE_BIN / f'{nombre}-{contenido(src)}'
    if destino.exists():
        return destino
    CACHE_BIN.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_name(destino.name + '.tmp')
    swiftc = shutil.which('swiftc') or '/usr/bin/swiftc'
    corre([swiftc, '-O', '-swift-version', '5', src, '-o', tmp], CACHE_BIN / f'{destino.name}.log', f'Compilar {nombre}.swift')
    os.replace(tmp, destino)
    return destino


# ---------- el episodio ----------

def caja_valida(c):
    return (isinstance(c, list) and len(c) == 4 and all(isinstance(v, (int, float)) for v in c)
            and 0 <= c[0] < c[2] <= 1 and 0 <= c[1] < c[3] <= 1)


def zoom_valido(z):
    return isinstance(z, list) and len(z) == 2 and all(isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 1 for v in z)


def tiempo_valido(v):
    if isinstance(v, str):
        return bool(re.fullmatch(r'\d+(\.\d+)?\s*%', v)) and float(v.rstrip(' %')) <= 100
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def segundos(v, T):
    """Un tiempo en segundos, o en parte del bloque («40%»), pasado a segundos."""
    return round(float(v.rstrip(' %')) / 100 * T, 3) if isinstance(v, str) else v


def revisa_grafico(g, bid):
    t = g.get('tipo')
    if t not in REQUERIDOS:
        raise Fallo(f'Bloque «{bid}»: el tipo de gráfico «{t}» no existe ({", ".join(REQUERIDOS)}).')
    for campo in REQUERIDOS[t]:
        if g.get(campo) in (None, '', []):
            raise Fallo(f'Bloque «{bid}»: el gráfico {t} necesita «{campo}».')
    for campo in ('datos', 'pasos', 'filas', 'resaltar', 'tapar'):
        if g.get(campo) is not None and not isinstance(g[campo], list):
            raise Fallo(f'Bloque «{bid}»: «{campo}» del gráfico {t} es una lista, entre corchetes.')
    if t == 'oficio' and not (re.fullmatch(r'\d+', str(g['pagina'])) and int(g['pagina']) >= 1):
        raise Fallo(f'Bloque «{bid}»: «pagina» es el número de la página del PDF, de 1 en adelante, no «{g["pagina"]}».')
    for campo in ('recorte',):
        if campo in g and g[campo] is not None and not caja_valida(g[campo]):
            raise Fallo(f'Bloque «{bid}»: «{campo}» del gráfico {t} debe ser [x0, y0, x1, y1] entre 0 y 1.')
    for campo in ('resaltar', 'tapar'):
        if t in ('oficio', 'imagen'):
            for c in g.get(campo) or []:
                caja = c.get('caja') if isinstance(c, dict) else c
                if not caja_valida(caja):
                    raise Fallo(f'Bloque «{bid}»: una caja de «{campo}» del gráfico {t} no es [x0, y0, x1, y1] entre 0 y 1: {c}')
    if t in ('oficio', 'imagen') and g.get('zoom') is not None and not zoom_valido(g['zoom']):
        raise Fallo(f'Bloque «{bid}»: «zoom» del gráfico {t} es [inicio, fin], los dos de 1 en adelante '
                    '(por ejemplo [1, 1.06]; con [1, 1] se queda quieta).')
    if t == 'barras':
        for d in g['datos']:
            if not (isinstance(d, list) and len(d) == 2 and isinstance(d[1], (int, float))):
                raise Fallo(f'Bloque «{bid}»: cada dato de barras es ["clave", número]; no sirve {d}')
    if t == 'ciclo':
        for p in g['pasos']:
            if not (isinstance(p, str) or isinstance(p, dict) and isinstance(p.get('texto'), str) and p['texto'].strip()):
                raise Fallo(f'Bloque «{bid}»: cada paso del ciclo es un texto, o {{"texto": "…", "t": "40%"}} para darle su momento; no sirve {p}')
    tramo = g.get('tramo')
    if tramo is not None:
        claves = [str(d[0]) for d in g['datos']] if t == 'barras' else []
        if not (isinstance(tramo, dict) and isinstance(tramo.get('texto'), str) and tramo['texto'].strip()
                and str(tramo.get('de')) in claves and str(tramo.get('a')) in claves
                and claves.index(str(tramo['de'])) <= claves.index(str(tramo['a']))):
            raise Fallo(f'Bloque «{bid}»: «tramo» es solo de las barras y va como {{"de": "2019", "a": "2025", "texto": "…"}}, '
                        'con claves que estén en «datos» y en ese orden.')
    tiempos = [(k, g[k]) for k in ('entra', 'sale', 'paso', 'cierra') if g.get(k) is not None]
    tiempos += [('t', p['t']) for p in (g.get('pasos') or []) if t == 'ciclo' and isinstance(p, dict) and p.get('t') is not None]
    tiempos += [('t', tramo['t'])] if tramo is not None and tramo.get('t') is not None else []
    tiempos += [('t', f['t']) for f in (g.get('filas') or []) if isinstance(f, dict) and f.get('t') is not None]
    if t in ('oficio', 'imagen'):
        tiempos += [('t', c['t']) for c in (g.get('resaltar') or []) if isinstance(c, dict) and c.get('t') is not None]
    for k, v in tiempos:
        if not tiempo_valido(v):
            raise Fallo(f'Bloque «{bid}»: «{k}» del gráfico {t} va en segundos (2.5) o en parte del bloque ("40%"), no «{v}».')
    if g.get('relleno') is not None and (g['relleno'] != 'agua' or t not in ('barras', 'numero')):
        raise Fallo(f'Bloque «{bid}»: «relleno» solo puede ser "agua", y solo en barras y numero.')
    if g.get('nivel') is not None and not (t == 'letrero' and isinstance(g['nivel'], list) and len(g['nivel']) == 2
                                           and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in g['nivel'])):
        raise Fallo(f'Bloque «{bid}»: «nivel» es del letrero y va como [inicio, fin], de 0 (sin agua) a 1 (lleno).')
    if t == 'ciclo' and len(g['pasos']) < 2:
        raise Fallo(f'Bloque «{bid}»: el ciclo necesita al menos dos pasos.')


def revisa_foto(f, bid, de=None):
    """de: el archivo donde está el encuadre, si no es el episodio."""
    f = {'archivo': f} if isinstance(f, str) else f
    f = {'zoom': 1, 'x': 0.5, 'y': 0.5, **f} if isinstance(f, dict) else {}
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if not (isinstance(f.get('archivo'), str) and f['archivo'] and num(f['zoom']) and f['zoom'] >= 1
            and all(num(f[k]) and 0 <= f[k] <= 1 for k in 'xy')):
        raise Fallo(f'Bloque «{bid}»: ' + (f'en {de}, «zoom» va de 1 en adelante y «x», «y» de 0 a 1.' if de else
                    '«foto» es una ruta, o {"archivo": "…", "zoom": 1, "x": 0.5, "y": 0.5} con zoom de 1 en adelante y x, y de 0 a 1.'))
    if {MAPAS.name, 'terreno-pintado'} & set(Path(f['archivo']).parts):
        raise Fallo(f'Bloque «{bid}»: el mapa pintado no lleva el filtro ni el grano de las fotos. Ponlo así: "mapa": "{Path(f["archivo"]).stem}".')
    return f


def carpeta_fotos(ep, base):
    """Donde el taller guarda las fotos que Ricardo pone. Van con la historia («los-tanques») y no con el número del Día, que cambia:
    ~/Movies/agua-gdl/serie-dia/fotos/los-tanques. La historia la dice el episodio en «historia»; si no, es la del guion que lleva el nombre de su carpeta.
    Un episodio sin guion las lleva junto a sus tomas. experiments/animacion/taller/dias.mjs hace la misma cuenta."""
    suya, ronda, dice, historia = ruta(ep.get('tomas') or 'tomas', base).parent, base.parent.parent, ep.get('historia'), None
    if dice is not None and not (isinstance(dice, str) and re.fullmatch(r'[a-z0-9-]+', dice)):
        raise Fallo(f'«historia» es el nombre del guion sin su número, por ejemplo "los-tanques", no «{dice}».')
    if base.parent.name == 'graficos':
        dias = {}   # historia: su carpeta
        for g in sorted(ronda.glob('guion-dia-*.md'), reverse=True):
            m = re.fullmatch(r'guion-(dia-\d+)-(.+)', g.stem)
            if m:
                dias[m[2]] = m[1]
        dias.update({h if h not in dias else f'banco-{h}': f'banco-{h}' for h in (g.stem[len('guion-banco-'):] for g in ronda.glob('guion-banco-*.md'))})   # una del banco puede llamarse como la de un Día: es otra
        historia = next((h for h, d in sorted(dias.items()) if d == base.name), None)
        if dice and dice != historia:   # el Día cambió de número y su carpeta se quedó con el de antes: con ella saldrían las fotos de otra historia
            raise Fallo(f'El episodio de graficos/{base.name} es de «{dice}», y ' + (f'esa historia ahora es {dias[dice]}: ponle ese nombre a su carpeta y revisa en su episodio.json «dia», «tomas» y «salida».'
                                                                                if dice in dias else 'no hay ningún guion que se llame así.'))
    if ep.get('fotos'):
        return ruta(ep['fotos'], base)
    return suya.parent / 'fotos' / (dice or historia) if dice or historia else suya / 'fotos'


def revisa_numero(ep, base):
    """El episodio de graficos/dia-07 es el Día 7 en todo lo que dice. Si cambió de número y algo se quedó con el de antes, saldría en pantalla «Día 6», con las tomas del 6."""
    m = re.fullmatch(r'dia-(\d+)', base.name) if base.parent.name == 'graficos' else None
    if not m:
        return
    n = int(m[1])
    otros = lambda patron, *textos: sorted({x for t in textos for x in re.findall(patron, str(t or '')) if int(x) != n}, key=int)
    letreros = [json.dumps(b.get('graficos'), ensure_ascii=False) for b in ep['bloques'] if isinstance(b, dict)]
    mal = [] if str(ep.get('dia')) == str(n) else ['le falta «dia»' if ep.get('dia') is None else f'«dia» dice {ep["dia"]}']
    mal += [f'«{k}» apunta a dia-{x}' for k in ('tomas', 'salida') for x in otros(r'dia-(\d+)', ep.get(k))]
    mal += [f'un letrero dice «Día {x} de hablar…»' for x in otros(r'Día\s+(\d+)\s+de\s+hablar', *letreros)]
    if mal:
        raise Fallo(f'El episodio de graficos/{base.name} es el Día {n}, pero {", ".join(mal)}. Corrígelo; y si ya hay tomas grabadas, van en la carpeta del número nuevo.')


def lee_elegidas(carpeta):
    """fotos.json: las fotos y los videos que Ricardo puso en cada bloque desde el taller. Uno solo va como objeto; varios, en una lista, como salen:
    {"3-bloque": {"archivo": "foto.jpg", "zoom": 1, "x": 0.5, "y": 0.5, "letrero": "…"}, "4-otro": [{"archivo": "a.jpg"}, {"archivo": "b.mp4", "entra": 0.4, "desde": 3.5}]}.
    Una lista vacía es una toma a la que se las quitó: así no le tocan las de otra que ya no está. Devuelve también la huella del archivo."""
    f = carpeta / 'fotos.json'
    try:
        crudo = f.read_bytes()
        d = json.loads(crudo.decode('utf-8'))
    except FileNotFoundError:
        return {}, ''
    except (OSError, ValueError) as e:
        raise Fallo(f'No pude leer {f}, donde están las fotos de cada bloque: {e}')
    if isinstance(d, dict):
        d = {k: e if isinstance(e, list) else [e] for k, e in d.items()}
    if not isinstance(d, dict) or not all(isinstance(e, dict) for lista in d.values() for e in lista):
        raise Fallo(f'{f} es un objeto JSON con un objeto por bloque, o una lista si lleva varias fotos: {{"3-bloque": {{"archivo": "foto.jpg"}}}}.')
    return d, hashlib.sha256(crudo).hexdigest()


def reparte(elegidas, ids):
    """Las fotos van con el id de su bloque. Si el guion cambió, se van con la toma que se sigue llamando igual y, si no hay, con la del mismo número.
    Devuelve {id: con qué id se guardaron}; las que no salen ahí ya no tienen toma."""
    numero, nombre = (lambda i: re.match(r'\d*', i)[0]), (lambda i: re.sub(r'^\d+[a-z]?-', '', i))
    van = {i: i for i in ids if i in elegidas}
    for igual in (lambda i, k: nombre(i) == nombre(k), lambda i, k: numero(k) and numero(i) == numero(k)):
        for k in elegidas:
            i = next((i for i in ids if i not in van and igual(i, k)), None) if k not in van.values() else None
            if i:
                van[i] = k
    return van


TITULO = re.compile(r'd[ií]a\s+(\d+|_+|n)(\s+de\s+hablar\b.*)?', re.I | re.S)


def es_letrero(g):
    """El letrero de una foto es un «dia» que no dice el título de la serie («Día 2 de hablar sobre…»). «Día 12 de noviembre» sí es letrero."""
    return g['tipo'] == 'dia' and bool(g.get('texto')) and not TITULO.fullmatch(str(g['texto']).strip())


def revisa_elegida(e, bid, carpeta, muestra, dice):
    """Una de las que puso Ricardo, ya con todo lo que no dijo. None si se quedó con una de muestra que el episodio ya no trae."""
    a, m, archivo = e.get('archivo'), e.get('muestra'), carpeta / 'fotos.json'
    bien = isinstance(m, str) if a is None else m is None and isinstance(a, str) and Path(a).name == a and not a.startswith('.')
    if not bien or not isinstance(e.get('letrero', ''), str) or set(e) - {'archivo', 'muestra', 'zoom', 'x', 'y', 'letrero', 'entra', 'sale', 'desde', 'de'}:
        raise Fallo(f'Bloque «{bid}»: en {archivo} va el nombre de una foto o de un video de esa carpeta ("archivo") o el de la foto de muestra ("muestra"), '
                    'con «zoom», «x», «y», «letrero», «entra», «sale» y «desde» si hacen falta.')
    if not all(isinstance(e[k], (int, float)) and not isinstance(e[k], bool) and 0 <= e[k] <= (1 if k != 'desde' else 86400) for k in ('entra', 'sale', 'desde') if k in e):
        raise Fallo(f'Bloque «{bid}»: en {archivo}, «entra» y «sale» dicen en qué parte de la toma, de 0 a 1, y «desde», en qué segundo empieza el video.')
    if m is not None and (not muestra or m != muestra['archivo']):
        print(f'  aviso: Ricardo se quedó con la foto de muestra {m} para «{bid}», y el episodio ya no trae esa.')
        return None
    encuadre = {k: e[k] for k in ('zoom', 'x', 'y') if k in e}
    f = revisa_foto({'archivo': str(carpeta / a), **encuadre} if m is None else {**muestra, **encuadre}, bid, archivo)
    return {**f, 'de': 'suya' if m is None else 'elegida', 'letrero': e.get('letrero', '' if m is None else dice).strip(), 'desde': e.get('desde', 0),
            'entra': e.get('entra'), 'sale': e.get('sale'), 'video': Path(f['archivo']).suffix.lower() in VIDEOS}


def pone_fotos(b, lista, carpeta, falta=False):
    """Las fotos y los videos del bloque: los que eligió Ricardo en el taller o, si no ha elegido, la foto de muestra que trae el episodio.
    En «recorte» y «completo» van de fondo, uno tras otro. Cuando él llena la pantalla («yo») y sobre el mapa, lo tapan un rato; ahí nunca hace falta uno.
    El letrero de la de muestra se va con ella: decía dónde o cuándo se tomó esa, no la de él."""
    bid, tapa, graficos = b['id'], b['_tapa'], b.get('graficos') or []
    muestra = None if tapa else b.get('foto')
    if tapa:   # un letrero de ahí habla de lo que las fotos tapan
        b['graficos'] = graficos = [{**g, 'defondo': True} if es_letrero(g) else g for g in graficos]
    letreros = [] if tapa else [g for g in graficos if es_letrero(g)]
    if len(letreros) > 1:
        raise Fallo(f'Bloque «{bid}»: una foto lleva un solo letrero (un gráfico «dia» que no sea el título de la serie), y aquí hay {len(letreros)}.')
    b['_letrero'] = letreros[0] if letreros else None
    b['_entra'] = letreros[0].get('entra', 0) if letreros else -0.5   # cuándo entra el letrero, también el que escriba Ricardo
    dice = str(b['_letrero']['texto']) if letreros else ''
    b['_muestra'] = muestra and {**muestra, 'letrero': dice}
    fotos = [f for f in (revisa_elegida(e, bid, carpeta, muestra, dice) for e in lista or []) if f]
    if muestra and not fotos:
        fotos = [{**muestra, 'de': 'muestra', 'letrero': dice, 'desde': 0, 'entra': None, 'sale': None, 'video': Path(muestra['archivo']).suffix.lower() in VIDEOS}]
    entran = [f['entra'] for f in fotos[0 if tapa else 1:]]   # la primera de fondo está desde el principio
    if None in entran and any(v is not None for v in entran):   # le pasa a una toma que tenía fotos de fondo y ahora sale él
        print(f'  aviso: en «{bid}» unas fotos dicen cuándo entran y otras no: se reparten parejo. Acomódalas en el taller.')
        fotos = [{**f, 'entra': None, 'sale': None} for f in fotos]
        entran = [None] * len(entran)
    pasan = [v for v in ([v for f in fotos for v in (f['entra'], f['sale'])] if tapa else entran) if v is not None]
    if pasan != sorted(pasan):
        raise Fallo(f'Bloque «{bid}»: en {carpeta / "fotos.json"} las fotos van en el orden en que salen, y una entra antes de que se quite la anterior.')
    b['_fotos'] = fotos
    if tapa:
        return
    b['_foto'], b['_de'] = (fotos[0], fotos[0]['de']) if fotos else (None, 'falta')
    if not fotos and not falta:
        raise Fallo(f'Bloque «{bid}»: con fondo de foto, los bloques {b["modo"]} necesitan «foto» o «mapa».')
    nuevo = fotos[0]['letrero'] if len(fotos) == 1 else ''   # con varias, cada letrero va con la suya: config() los pone en «cortes»
    if fotos and nuevo != dice:
        b['_letrero'] = {'tipo': 'dia', 'entra': b['_entra'], **(letreros[0] if letreros else {}), 'texto': nuevo} if nuevo else None
        b['graficos'] = [g for g in graficos if not es_letrero(g)] + ([b['_letrero']] if nuevo else [])
    if b['_letrero'] and sum(g['tipo'] == 'dia' for g in b['graficos']) > 1:
        print(f'  aviso: «{bid}» lleva el título de la serie y el letrero de la foto, y los dos van en el mismo lugar: quita uno.')


def cortes(b):
    """En qué cuadros entra y sale cada foto: [(foto, a, z)]. De fondo van sin huecos; las que lo tapan a él o al mapa pueden dejarlos.
    Sin tiempos, se reparten parejo. El taller hace la misma cuenta (cortes, en tomas.js)."""
    fotos, n, k = b['_fotos'], b['_n'], len(b['_fotos'])
    ini, fin = TAPA if b['_tapa'] else (0, 1)
    entran = [f['entra'] for f in fotos]
    if not b['_tapa'] and fotos:
        entran[0] = 0
    if None in entran:
        entran = [ini + (fin - ini) * i / k for i in range(k)]
    salen = entran[1:] + [fin if fin > max(entran) else 1] if fotos else []
    if b['_tapa']:
        salen = [z if f['sale'] is None else f['sale'] for f, z in zip(fotos, salen)]
    cuadro = lambda parte: int(parte * n + 0.5)
    return [(f, cuadro(a), cuadro(z)) for f, a, z in zip(fotos, entran, salen) if cuadro(z) > cuadro(a)]


def revisa_mapa(m, base, bid, modo):
    """El mapa pintado de la ciudad en lugar de la foto. Va tal como se pintó, sin el filtro ni el grano (Ricardo, 21 dic 2026).
    Devuelve el fondo y los nombres de lugares que se escriben encima."""
    m = {'vista': m} if isinstance(m, str) else m if isinstance(m, dict) else {}
    v = m.get('vista')
    if not (isinstance(v, str) and v):
        raise Fallo(f'Bloque «{bid}»: «mapa» es el nombre de una vista ("ciudad"), un vuelo en .mp4, o {{"vista": "ciudad", "zoom": 1, "x": 0.5, "y": 0.5, "nombres": ["…"]}}.')
    sobra = set(m) - {'vista', 'zoom', 'x', 'y', 'nombres'}
    if sobra:
        raise Fallo(f'Bloque «{bid}»: «mapa» no lleva «{sorted(sobra)[0]}». Lleva «vista», «zoom», «x», «y» y «nombres».')
    p = ruta(v, base) if '/' in v or '.' in v else MAPAS / f'{v}.vista.json'
    if p.suffix.lower() not in VIDEOS | {'.json'}:
        raise Fallo(f'Bloque «{bid}»: en «mapa» va el nombre de la vista, no su imagen: "mapa": "{p.stem}".')
    if not p.is_file():
        raise Fallo(f'Bloque «{bid}»: no encuentro el mapa {p}. Las vistas se pintan con {CUADROS_PY}.')
    if p.suffix.lower() in VIDEOS:
        if set(m) - {'vista'}:
            raise Fallo(f'Bloque «{bid}»: un vuelo del mapa va entero, solo con su archivo.')
        ancho, alto, _ = pantalla(p)
        if abs(ancho / alto - W / H) > .01:
            raise Fallo(f'Bloque «{bid}»: el vuelo {p.name} mide {ancho}×{alto} y saldría estirado. Va vertical, de {W}×{H}.')
        return {'archivo': str(p), 'mapa': True}, []
    try:
        d = json.loads(p.read_text(encoding='utf-8'))
        pintura, hay = p.with_name(d['imagen']), {n['nombre'].replace('\n', ' '): n for n in d['nombres'] if n['lado'] in LADOS and n['x'] + n['y'] is not None}
        bien = d['ancho'] > 0 and d['alto'] > 0 and len(hay) == len(d['nombres'])
    except (ValueError, KeyError, TypeError, AttributeError):
        bien = False
    if not bien:
        raise Fallo(f'Bloque «{bid}»: {p.name} no es una vista del mapa pintado, o está incompleta. La escribe {CUADROS_PY}.')
    if not pintura.is_file():
        raise Fallo(f'Bloque «{bid}»: falta la pintura {pintura}. Vuelve a pintar la vista con {CUADROS_PY}.')
    z, x, y = (m.get(k, d) for k, d in (('zoom', 1), ('x', 0.5), ('y', 0.5)))
    if not (all(isinstance(q, (int, float)) and not isinstance(q, bool) for q in (z, x, y)) and z >= 1 and 0 <= x <= 1 and 0 <= y <= 1):
        raise Fallo(f'Bloque «{bid}»: el «zoom» del mapa va de 1 en adelante, y «x» y «y», de 0 a 1.')
    k = max(W / d['ancho'], H / d['alto']) * z
    w, h = d['ancho'] * k, d['alto'] * k
    if k > 1.01:
        print(f'  aviso: el mapa del bloque «{bid}» se ve borroso con ese zoom; hasta {z / k:.2g} sale nítido.')
    pide = m.get('nombres')
    if pide is None:   # en recorte la figura tapa el centro: ahí solo salen los que se piden
        pide = list(hay) if modo == 'completo' else []
    if not isinstance(pide, list):
        raise Fallo(f'Bloque «{bid}»: «nombres» es una lista: ["Río Atemajac", {{"nombre": "Presa de las Pintas", "t": "40%"}}].')
    nombres, puestos = [], set()
    for q in pide:
        q = {'nombre': q} if isinstance(q, str) else q
        if not (isinstance(q, dict) and q.get('nombre') in hay):
            raise Fallo(f'Bloque «{bid}»: ese mapa no tiene el nombre «{q.get("nombre") if isinstance(q, dict) else q}». Tiene: {", ".join(hay)}.')
        if q.get('t') is not None and not tiempo_valido(q['t']):
            raise Fallo(f'Bloque «{bid}»: el «t» de un nombre va en segundos (2.5) o en parte del bloque ("40%"), no «{q["t"]}».')
        if q['nombre'] in puestos:
            raise Fallo(f'Bloque «{bid}»: «nombres» repite «{q["nombre"]}».')
        puestos.add(q['nombre'])
        n = hay[q['nombre']]
        nombres.append({**n, 'x': round((W - w) * x + n['x'] * w, 1), 'y': round((H - h) * y + n['y'] * h, 1), 't': q.get('t'), 'pedido': m.get('nombres') is not None})
    return {'archivo': str(pintura), 'zoom': z, 'x': x, 'y': y, 'mapa': True, 'medida': [round(w), round(h)], 'credito': d.get('credito')}, nombres


def carga(archivo, falta=False):
    """falta: deja pasar un bloque sin foto, para que el taller lo enseñe."""
    archivo = Path(os.path.expanduser(archivo))
    try:
        crudo = archivo.read_bytes()
        ep = json.loads(crudo.decode('utf-8'))
    except FileNotFoundError:
        raise Fallo(f'No existe {archivo}')
    except json.JSONDecodeError as e:
        raise Fallo(f'{archivo} no es JSON válido (línea {e.lineno}, columna {e.colno}): {e.msg}')
    if not isinstance(ep, dict):
        raise Fallo(f'{archivo} debe ser un objeto JSON, entre llaves, con «bloques».')
    bloques = ep.get('bloques') or []
    if not isinstance(bloques, list) or not bloques:
        raise Fallo('El episodio no tiene bloques (una lista, entre corchetes).')
    if ep.get('dia') is not None and not re.fullmatch(r'\d{1,3}', str(ep['dia'])):
        raise Fallo(f'«dia» es el número del Día, por ejemplo 7, no «{ep["dia"]}».')
    if ep.get('fondo') not in (None,) + FONDOS:
        raise Fallo(f'«fondo» del episodio es "foto", "agua" o "liso", no «{ep["fondo"]}».')
    vistos, base = set(), archivo.parent.resolve()
    ep['_fotos'] = carpeta_fotos(ep, base)
    revisa_numero(ep, base)
    elegidas, puestas = lee_elegidas(ep['_fotos'])
    ep['_huellas'] = {'episodio': hashlib.sha256(crudo).hexdigest(), 'fotos': puestas}
    for i, b in enumerate(bloques, 1):
        if not isinstance(b, dict):
            raise Fallo(f'El bloque {i} no es un objeto JSON, entre llaves.')
        b['id'] = str(b.get('id') or f'bloque{i}')
        if not re.fullmatch(r'[\w-]+', b['id']):
            raise Fallo(f'El id «{b["id"]}» del bloque {i} solo puede llevar letras, números, - y _ (va en nombres de archivo).')
        if b['id'] in vistos:
            raise Fallo(f'Hay dos bloques con el id «{b["id"]}».')
        vistos.add(b['id'])
        b['modo'] = b.get('modo') or 'yo'
        if b['modo'] not in MODOS:
            raise Fallo(f'Bloque «{b["id"]}»: el modo «{b["modo"]}» no existe (yo, recorte o completo).')
        if b.get('transicion') not in (None, 'corte', 'fundido'):
            raise Fallo(f'Bloque «{b["id"]}»: la transición «{b["transicion"]}» no existe (fundido o nada).')
        pe = b.get('persona')
        if pe is not None and not (isinstance(pe, (int, float)) and 0.2 <= pe <= 1):
            raise Fallo(f'Bloque «{b["id"]}»: «persona» es la parte del alto que ocupa el recorte, entre 0.2 y 1 (por ejemplo 0.62).')
        z = b.get('zoom')
        if z is not None and not zoom_valido(z):
            raise Fallo(f'Bloque «{b["id"]}»: «zoom» es [inicio, fin], los dos de 1 en adelante (por ejemplo [1.0, 1.06]).')
        if b.get('fondo') not in (None,) + FONDOS:
            raise Fallo(f'Bloque «{b["id"]}»: «fondo» es "foto", "agua" o "liso", no «{b["fondo"]}».')
        fondo = b.get('fondo') or ep.get('fondo')
        b['_tono'] = fondo if fondo in ('foto', 'agua') else None
        b['_fondo'] = 'agua' if fondo == 'agua' and b['modo'] != 'yo' else None
        if b.get('foto') is not None:
            b['foto'] = revisa_foto(b['foto'], b['id'])
        b['_foto'], b['_fotos'], b['_tapa'] = None, [], b['modo'] == 'yo' or b.get('mapa') is not None
        if b.get('mapa') is not None:
            if fondo != 'foto' or b['modo'] == 'yo' or b.get('foto'):
                raise Fallo(f'Bloque «{b["id"]}»: «mapa» va en lugar de «foto», con "fondo": "foto" y en modo recorte o completo.')
            b['_foto'], b['_nombres'] = revisa_mapa(b['mapa'], base, b['id'], b['modo'])
        b['_persona'] = float(b.get('persona') or (PERSONA_FOTO if fondo == 'foto' else PERSONA))
        for v in b['vista'] if isinstance(b.get('vista'), list) else [b.get('vista')]:
            if v is not None and not tiempo_valido(v):
                raise Fallo(f'Bloque «{b["id"]}»: «vista» va en segundos (2.5) o en parte del bloque ("40%"), no «{v}».')
        for campo in ('duracion', 'desde', 'hasta', 'estimado'):
            v = b.get(campo)
            if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
                raise Fallo(f'Bloque «{b["id"]}»: «{campo}» va en segundos, como número (por ejemplo 4.5), no «{v}».')
        graficos = b.get('graficos') or []
        if not isinstance(graficos, list) or not all(isinstance(g, dict) for g in graficos):
            raise Fallo(f'Bloque «{b["id"]}»: «graficos» es una lista de objetos, entre corchetes.')
        for g in graficos:
            revisa_grafico(g, b['id'])
        b['_de'] = b['_muestra'] = b['_letrero'] = None
        b['_acerca'] = tuple(z or ACERCA_FOTO) if b['modo'] != 'yo' and b.get('mapa') is None else ACERCA_FOTO   # en «yo», el zoom del bloque es el de su toma
        if b.get('mapa') is not None and z is not None:
            print(f'  aviso: «{b["id"]}» lleva el mapa pintado, que se queda como se pintó: su «zoom» de acercamiento no se usa.')
    van = reparte(elegidas, [b['id'] for b in bloques])
    for b in bloques:
        b['_viene'] = van.get(b['id'])
        if b['_tono'] == 'foto':
            pone_fotos(b, elegidas.pop(b['_viene'], None), ep['_fotos'], falta)
            if b['_viene'] not in (None, b['id']):
                print(f'  aviso: Ricardo puso esas fotos en «{b["_viene"]}», y el guion cambió: ahora van en «{b["id"]}».')
    elegidas = {k: lista for k, lista in elegidas.items() if lista}
    for bid in elegidas:
        print(f'  aviso: la foto que Ricardo puso para «{bid}» no se usa: ' + ('ese bloque ya no lleva foto.' if bid in van.values() else 'ese bloque ya no existe.'))
    ep['_sobran'] = list(elegidas)
    return ep, base


def revisa_archivos(ep, base):
    for b in ep['bloques']:
        for f in b['_fotos']:
            if not ruta(f['archivo'], base).is_file():
                raise Fallo(f'No encuentro {"el video" if f["video"] else "la foto"} del bloque «{b["id"]}»: {ruta(f["archivo"], base)}')
        for g in b.get('graficos') or []:
            if g['tipo'] == 'oficio' and not ruta(g['pdf'], base).is_file():
                raise Fallo(f'No encuentro el PDF del bloque «{b["id"]}»: {ruta(g["pdf"], base)}')
            if g['tipo'] == 'imagen' and not ruta(g['archivo'], base).is_file():
                raise Fallo(f'No encuentro la imagen del bloque «{b["id"]}»: {ruta(g["archivo"], base)}')


def asigna_tomas(ep, base):
    carpeta = ruta(ep.get('tomas') or 'tomas', base)
    videos = []
    if carpeta.is_dir():
        videos = sorted((p for p in carpeta.iterdir()
                         if p.is_file() and p.suffix.lower() in VIDEOS and not p.name.startswith('.')), key=natural)
    n = 0
    for b in ep['bloques']:
        b['_toma'] = None
        if b.get('toma'):
            n += 1
            p = ruta(b['toma'], carpeta)
            if not p.is_file():
                raise Fallo(f'Falta la toma del bloque «{b["id"]}»: no existe {p}')
            b['_toma'] = p
        elif b.get('duracion') is None:
            n += 1
            if not carpeta.is_dir():
                raise Fallo(f'Falta la toma del bloque «{b["id"]}»: no existe la carpeta de tomas {carpeta}')
            if n > len(videos):
                raise Fallo(f'Falta la toma del bloque «{b["id"]}»: le toca el video número {n} y en {carpeta} hay {len(videos)}.')
            b['_toma'] = videos[n - 1]
        elif b['modo'] in ('yo', 'recorte'):
            raise Fallo(f'El bloque «{b["id"]}» está en modo {b["modo"]} y no tiene toma: dale una o usa el modo completo.')
    return carpeta


def sonda(p):
    r = subprocess.run([programa('ffprobe'), '-v', 'error', '-show_entries', 'format=duration:stream=codec_type',
                        '-of', 'json', str(p)], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode != 0:
        raise Fallo(f'No pude leer {p}: {r.stderr.strip()[-400:]}')
    d = json.loads(r.stdout or '{}')
    dur = float((d.get('format') or {}).get('duration') or 0)
    audio = any(s.get('codec_type') == 'audio' for s in d.get('streams') or [])
    return dur, audio


def pantalla(p):
    """Ancho, alto y segundos de la imagen de un video. Su audio puede durar más."""
    r = subprocess.run([programa('ffprobe'), '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,duration', '-of', 'json', str(p)],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    s = (json.loads(r.stdout or '{}').get('streams') or [{}])[0]
    if not (s.get('width') and s.get('height')):
        raise Fallo(f'No pude leer la imagen de {p}: {r.stderr.strip()[-400:]}')
    return s['width'], s['height'], float(s.get('duration') or sonda(p)[0])


def voz(p, dur, log):
    texto = corre([programa('ffmpeg'), '-nostdin', '-hide_banner', '-i', p, '-map', '0:a:0',
                   '-af', 'silencedetect=noise=-35dB:d=0.35', '-f', 'null', '-'], log, f'Buscar los silencios de {p.name}')
    inicios = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', texto)]
    finales = [float(x) for x in re.findall(r'silence_end: (-?[\d.]+)', texto)]
    silencios = [(a, finales[i] if i < len(finales) else dur) for i, a in enumerate(inicios)]
    desde, hasta = 0.0, dur
    if silencios and silencios[0][0] <= 0.05:
        desde = silencios[0][1]
    if silencios and silencios[-1][1] >= dur - 0.05:
        hasta = silencios[-1][0]
    if hasta <= desde:
        return None
    return desde, hasta


def calcula(ep, cache):
    """Pone en cada bloque su inicio (_d0, segundos en la toma), su largo en cuadros (_n) y cuántos cuadros van antes (_c0)."""
    mide(ep, cache)
    antes = 0
    for b in ep['bloques']:
        b['_c0'], antes = antes, antes + b['_n']


def mide(ep, cache):
    for b in ep['bloques']:
        toma = b['_toma']
        if toma is None:
            d = float(b['duracion'])
            if d <= 0:
                raise Fallo(f'Bloque «{b["id"]}»: la duración debe ser mayor que cero.')
            b['_d0'], b['_n'], b['_audio'], b['_nota'] = 0.0, max(1, round(d * FPS)), False, ''
            continue
        dur, audio = sonda(toma)
        if b.get('duracion') is not None:
            print(f'  aviso: el bloque «{b["id"]}» tiene toma; se ignora su «duracion».')
        d0, d1, nota = b.get('desde'), b.get('hasta'), ''
        if d0 is None or d1 is None:
            hablado = voz(toma, dur, cache / 'logs' / f'silencios-{b["id"]}.log') if audio else None
            if hablado is None:
                hablado, nota = (0.0, dur), 'sin voz detectada: toma completa'
            if d0 is None:
                d0 = max(0.0, hablado[0] - 0.15)
            if d1 is None:
                d1 = min(dur, hablado[1] + 0.30)
        d0, d1 = max(0.0, float(d0)), min(dur, float(d1))
        d0 = round(d0 * FPS) / FPS
        n = int(round((d1 - d0) * FPS))
        if n < 1:
            raise Fallo(f'El bloque «{b["id"]}» queda vacío (desde {d0:.2f} hasta {d1:.2f} s de {toma.name}).')
        b['_d0'], b['_n'], b['_audio'], b['_nota'] = d0, n, audio, nota


def imprime_plan(ep):
    total = 0
    for i, b in enumerate(ep['bloques'], 1):
        n = b['_n']
        total += n
        tipos = ', '.join(g['tipo'] for g in b.get('graficos') or []) or 'sin gráficos'
        if b['_toma'] is not None:
            origen = f'toma {b["_toma"].name} · desde {b["_d0"]:.3f} · hasta {b["_d0"] + n / FPS:.3f}'
        else:
            origen = 'sin toma'
        extra = f' · {b["_nota"]}' if b['_nota'] else ''
        trans = ' · fundido' if b.get('transicion') == 'fundido' else ''
        foto = {'suya': f' · foto de Ricardo: {Path(b["_foto"]["archivo"]).name}', 'elegida': ' · foto de muestra, elegida por Ricardo',
                'muestra': ' · foto de muestra: falta la de Ricardo'}[b['_de']] if b['_de'] else ''
        if b['_tapa'] and b['_fotos'] or len(b['_fotos']) > 1:
            foto = f' · {"encima" if b["_tapa"] else "fotos"} de Ricardo: ' + ', '.join(
                f'{Path(f["archivo"]).name} de {a / FPS:.1f} a {z / FPS:.1f} s' for f, a, z in cortes(b))
        print(f'  {i}. {b["id"]} · {b["modo"]} · {origen} · {n / FPS:.3f} s ({n} cuadros){trans} · {tipos}{foto}{extra}')
    print(f'total: {total / FPS:.3f} s ({total} cuadros)')
    return total


# ---------- piezas ----------

def prepara(b, cache, calidad, mascara):
    toma = b['_toma'].resolve()
    binario = compila('preparar')
    d = cache / 'tomas' / huella(firma(toma))
    norm, masc = d / f'{toma.stem}.norm.mp4', d / f'{toma.stem}.mask.mp4'
    marca = d / 'hecho.json'
    if marca.exists():
        info = json.loads(marca.read_text(encoding='utf-8'))
        if info.get('bin') == binario.name and (not mascara or (info.get('mascara')
                                                               and CALIDADES[info['calidad']] >= CALIDADES[calidad])):
            return norm, masc
    d.mkdir(parents=True, exist_ok=True)
    print(f'    preparando {toma.name}' + (f' con máscara ({calidad})' if mascara else ''))
    cmd = [binario, toma, d, '--calidad', calidad] + ([] if mascara else ['--sin-mascara'])
    texto = corre(cmd, cache / 'logs' / f'preparar-{toma.stem}.log', f'Preparar la toma {toma.name}')
    linea = [l for l in texto.splitlines() if l.startswith('preparar:')]
    if linea:
        print('    ' + linea[-1])
    marca.write_text(json.dumps({'bin': binario.name, 'mascara': mascara, 'calidad': calidad}), encoding='utf-8')
    return norm, masc


def pagina_pdf(g, base, cache, bid):
    pdf = ruta(g['pdf'], base)
    if not pdf.is_file():
        raise Fallo(f'No encuentro el PDF del bloque «{bid}»: {pdf}')
    p = int(g['pagina'])
    destino = cache / 'paginas' / f'{huella(firma(pdf), p, 200)}.png'
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        raiz = destino.with_name(f'{destino.stem}.{os.getpid()}.tmp')
        corre([programa('pdftoppm'), '-r', '200', '-f', p, '-l', p, '-singlefile', '-png', pdf, raiz],
              cache / 'logs' / f'pdf-{bid}-p{p}.log', f'Pasar a imagen la página {p} de {pdf.name}')
        hecho = raiz.with_name(raiz.name + '.png')
        if not hecho.exists():
            raise Fallo(f'No salió la página {p} de {pdf} (¿el PDF tiene esa página?)')
        os.replace(hecho, destino)
    return destino


def imagen_lista(f, cache, bid):
    if f.suffix.lower() not in CONVERTIR:
        return f
    destino = cache / 'imagenes' / f'{huella(firma(f))}.jpg'
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        tmp = destino.with_name(f'{destino.stem}.{os.getpid()}.{threading.get_ident()}.tmp.jpg')
        corre(['/usr/bin/sips', '-s', 'format', 'jpeg', f, '--out', tmp], cache / 'logs' / f'imagen-{bid}.log',
              f'Convertir {f.name} a JPEG')
        os.replace(tmp, destino)
    return destino


def colores(f):
    """Lo que un video dice de su imagen y de sus colores."""
    r = subprocess.run([programa('ffprobe'), '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,color_space,color_transfer,width,height', '-of', 'json', str(f)],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    return (json.loads(r.stdout or '{}').get('streams') or [{}])[0]


def sin_hdr(archivo, cache, bid):
    """Un video en HDR, como los del iPhone, pasado a los colores del episodio por el mismo macOS que prepara las tomas; leído tal cual sale deslavado. Los demás van como están."""
    if colores(archivo).get('color_transfer') not in HDR:
        return archivo
    destino = cache / 'clips' / f'{huella(contenido(archivo), "sin hdr")}.mp4'
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        tmp = destino.with_name(f'{destino.stem}.{os.getpid()}.{threading.get_ident()}.tmp.mp4')
        print(f'    pasando {archivo.name} de HDR a los colores del episodio')
        try:
            try:
                corre(['/usr/bin/avconvert', '--source', archivo, '--preset', 'PresetHighestQuality', '--output', tmp, '--replace'],
                      cache / 'logs' / f'hdr-{bid}-{archivo.stem}.log', f'Pasar {archivo.name} de HDR a los colores del episodio')
            except Fallo as e:
                if PARA.is_set():
                    raise
                raise Fallo(f'Bloque «{bid}»: {archivo.name} está en HDR y macOS no pudo pasarlo a los colores del episodio (su formato es {colores(archivo).get("codec_name")}). '
                            f'Escoge otro video en el taller, o guárdalo antes sin HDR.\n{e}')
            os.replace(tmp, destino)
        finally:
            tmp.unlink(missing_ok=True)
    return destino


def matriz(f):
    """Con qué fórmula se leen los colores de un video que no lo dice: la que usa Chrome (medida en la versión 159), para que en el taller se vea igual."""
    s = colores(f)
    chico = s.get('codec_name') == 'h264' and (s.get('width') or 0) <= 704 and (s.get('height') or 0) <= 576
    return '' if s.get('color_space') not in (None, 'unknown') else f'in_color_matrix={"bt601" if chico else "bt709"}:'


def saca_cuadros(archivo, desde, k, carpeta, prefijo, cache, bid):
    """k cuadros de un video, a su tamaño, a partir del segundo «desde». Devuelve cuántos salieron: el video puede acabarse antes.
    Cada uno es el que está en pantalla en su instante, igual que en Chrome. Por eso, si el instante cae entre dos cuadros, toma el primero, y no descarta los de antes
    del punto donde empieza a leer (-noaccurate_seek): una grabación de pantalla puede quedarse muchos segundos en el mismo."""
    carpeta.mkdir(parents=True, exist_ok=True)
    antes = max(0.0, desde - 1)
    corre([programa('ffmpeg'), '-nostdin', '-hide_banner', '-y', '-ss', f'{antes:.3f}', '-noaccurate_seek', '-i', archivo, '-map', '0:v:0', '-vf',
           f'settb=AVTB,setpts=PTS-{desde - antes + .001:.3f}/TB,fps={FPS}:start_time=0:round=up,scale={matriz(archivo)}out_color_matrix=bt601:out_range=pc,format=yuvj444p', '-frames:v', k, '-q:v', '1', carpeta / f'{prefijo}%06d.jpg'],
          cache / 'logs' / f'clip-{bid}-{archivo.stem}-{desde:g}.log', f'Sacar los cuadros de {archivo.name}')
    return len(list(carpeta.glob(f'{prefijo}*.jpg')))


def grano_a(origen, destino, f, cache, bid, *acerca):   # acerca: cuántos cuadros, y de cuánto a cuánto se acerca la foto
    corre([programa('node'), GRANO, origen, destino, *[f[q] for q in ('zoom', 'x', 'y')], *acerca], cache / 'logs' / f'foto-{bid}-{Path(f["archivo"]).stem}-{f["desde"]:g}.log',
          f'Poner el grano a {Path(f["archivo"]).name}')


def filtro():
    return [contenido(p) for p in (GRANO, GRANO_HTML, GRANO_JS, CHROME)]


def clip(b, f, archivo, k, cache):
    """k cuadros de un video con el mismo encuadre y el mismo grano que las fotos. Va sin su sonido: lo que se oye es la voz.
    La luz se mide en su primer cuadro y no se vuelve a medir: medida en cada uno, parpadearía."""
    d = cache / 'clips' / huella(LECTURA, contenido(archivo), f['desde'], [f[q] for q in ('zoom', 'x', 'y')], *filtro())
    hecho = lee_info(d / 'info.json')
    if hecho is None or not (hecho['cuadros'] >= k or hecho['fin']):
        k = -(-k // FPS) * FPS   # segundos enteros: mover un poco un corte no lo vuelve a hacer
        tmp = d.with_name(f'{d.name}.{os.getpid()}.{threading.get_ident()}.tmp')
        shutil.rmtree(tmp, ignore_errors=True)
        print(f'    poniendo el grano a {archivo.name}: {k / FPS:g} s de video')
        try:
            hay = saca_cuadros(sin_hdr(archivo, cache, b['id']), f['desde'], k, tmp / 'sin', 'c', cache, b['id'])
            if not hay:
                raise Fallo(f'Bloque «{b["id"]}»: el video {archivo.name} no llega al segundo {f["desde"]:g}, donde empieza.')
            (tmp / 'con').mkdir()
            grano_a(tmp / 'sin', tmp / 'con', f, cache, b['id'])
            corre([programa('ffmpeg'), '-nostdin', '-hide_banner', '-y', '-framerate', FPS, '-i', tmp / 'con' / 'c%06d.jpg', '-vf',
                   f'scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,{ETIQUETAS}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8',
                   '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', tmp / 'clip.mp4'],
                  cache / 'logs' / f'clip-{b["id"]}-{archivo.stem}-{f["desde"]:g}-grano.log', f'Guardar {archivo.name} con su grano')
            for sobra in ('sin', 'con'):
                shutil.rmtree(tmp / sobra)
            (tmp / 'info.json').write_text(json.dumps({'cuadros': hay, 'fin': hay < k, 'video': archivo.name}), encoding='utf-8')
            shutil.rmtree(d, ignore_errors=True)
            os.replace(tmp, d)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return d / 'clip.mp4'


def cuadro_de(b, f, archivo, t, cache):
    """Un solo cuadro de un video, t segundos después de que entra, con la luz de su primer cuadro. Pasado su final, el último."""
    t = max(0.0, min(f['desde'] + t, pantalla(archivo)[2] - .5 / FPS))
    destino = cache / 'clips' / f'{huella(LECTURA, contenido(archivo), f["desde"], round(t, 3), [f[q] for q in ("zoom", "x", "y")], *filtro())}.jpg'
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=destino.parent, prefix='cuadro-') as tmp:
            tmp, de = Path(tmp), sin_hdr(archivo, cache, b['id'])
            if not saca_cuadros(de, min(f['desde'], t), 1, tmp / 'sin', 'a', cache, b['id']) or not saca_cuadros(de, t, 1, tmp / 'sin', 'b', cache, b['id']):
                raise Fallo(f'Bloque «{b["id"]}»: no pude sacar el segundo {t:.1f} de {archivo.name}.')
            (tmp / 'con').mkdir()
            grano_a(tmp / 'sin', tmp / 'con', f, cache, b['id'])
            os.replace(tmp / 'con' / 'b000001.jpg', destino)
    return destino


def graficos_para(b, ep, base, cache):
    salida = []
    T = b['_n'] / FPS
    for g in b.get('graficos') or []:
        g = dict(g)
        for k in ('entra', 'sale', 'paso', 'cierra'):
            if g.get(k) is not None:
                g[k] = segundos(g[k], T)
        if g['tipo'] == 'ciclo':
            g['pasos'] = [{**p, 't': segundos(p['t'], T)} if isinstance(p, dict) and p.get('t') is not None else p for p in g['pasos']]
        if g.get('tramo') and g['tramo'].get('t') is not None:
            g['tramo'] = {**g['tramo'], 't': segundos(g['tramo']['t'], T)}
        if g.get('filas'):
            g['filas'] = [{**f, 't': segundos(f.get('t') or 0, T)} for f in g['filas']]
        if g['tipo'] in ('oficio', 'imagen') and g.get('resaltar'):
            g['resaltar'] = [{**c, 't': segundos(c['t'], T)} if isinstance(c, dict) and c.get('t') is not None else c for c in g['resaltar']]
        if g['tipo'] == 'oficio':
            png = pagina_pdf(g, base, cache, b['id'])
            g['src'], g['_firma'] = png.resolve().as_uri(), firma(png)
        elif g['tipo'] == 'imagen':
            f = ruta(g['archivo'], base)
            if not f.is_file():
                raise Fallo(f'No encuentro la imagen del bloque «{b["id"]}»: {f}')
            f = imagen_lista(f, cache, b['id'])
            g['src'], g['_firma'] = f.resolve().as_uri(), firma(f)
        elif g['tipo'] == 'cierre' and g.get('dia') is None:
            g['dia'] = ep.get('dia')
        elif g['tipo'] == 'dia' and not g.get('texto'):
            g['texto'] = f'Día {ep.get("dia", "")}'.strip()
        salida.append(g)
    return salida


def agua(modo, cache):
    """La vuelta de agua de ese modo: 300 cuadros que se repiten sin costura. Se dibuja una sola vez y sirve para todos los episodios."""
    linea, horizonte, _ = LINEAS[modo]
    d = CACHE_BIN / 'agua' / f'{modo}-{huella(linea, horizonte, *[contenido(p) for p in (AGUA_JS, AGUA_HTML, AGUA, CHROME)])}'
    datos = lee_info(d / 'info.json')
    if datos is None:
        print('    dibujando el agua (solo la primera vez)')
        corre([programa('node'), AGUA, d, '--linea', linea, '--horizonte', horizonte], cache / 'logs' / f'agua-{modo}.log', 'Dibujar el agua')
        datos = lee_info(d / 'info.json')
        if datos is None:
            raise Fallo(f'El agua no dejó {d / "info.json"}.')
    return d, int(datos['cuadros'])


def foto(b, f, base, cache, acerca=1):
    """Una imagen de fondo del bloque, quieta: la foto, encuadrada a 1080×1920, acercada esas veces y con el grano «Talavera suave»; o el mapa pintado, sin él."""
    archivo = ruta(f['archivo'], base)
    if not archivo.is_file():
        raise Fallo(f'No encuentro {"el mapa" if f.get("mapa") else "la foto"} del bloque «{b["id"]}»: {archivo}')
    if f.get('mapa'):
        return mapa(b, f, archivo, cache)
    archivo = imagen_lista(archivo, cache, b['id'])
    destino = cache / 'fotos' / f'{huella(contenido(archivo), [f[q] for q in ("zoom", "x", "y")], round(float(acerca), 4), *filtro())}.jpg'
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        tmp = destino.with_name(f'{destino.stem}.{os.getpid()}.{threading.get_ident()}.tmp.jpg')
        print(f'    poniendo el grano a {archivo.name}')
        grano_a(archivo, tmp, f, cache, b['id'], 1, acerca, acerca)
        os.replace(tmp, destino)
    return destino


def acercada(b, i, k):
    """Cuántas veces se ha acercado una foto en el cuadro i de los k que está en pantalla."""
    de, a = b['_acerca']
    return de + (a - de) * min(i, k - 1) / max(1, k - 1)


def va_detras(b, f, base, cache, k):
    """Lo que va detrás durante k cuadros: el video; la foto acercándose despacio desde su encuadre, con el grano quieto encima; si no se mueve, foto()."""
    if f.get('mapa'):
        return foto(b, f, base, cache)
    archivo = ruta(f['archivo'], base)
    if f['video']:
        return clip(b, f, archivo, k, cache)
    z = b['_acerca']
    if z[0] == z[1] or k == 1:
        return foto(b, f, base, cache, z[0])
    archivo = imagen_lista(archivo, cache, b['id'])
    destino = cache / 'fotos' / f'{huella(contenido(archivo), [f[q] for q in ("zoom", "x", "y")], z, k, *filtro())}.mp4'
    if destino.exists():
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    print(f'    acercando {archivo.name}: {k} cuadros con grano')
    d = Path(tempfile.mkdtemp(prefix=f'{destino.stem}.', dir=destino.parent))
    try:
        grano_a(archivo, d, f, cache, b['id'], k, *z)
        corre([programa('ffmpeg'), '-nostdin', '-hide_banner', '-y', '-framerate', FPS, '-i', d / 'g%06d.jpg', '-vf',
               f'scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,{ETIQUETAS}',
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-g', FPS, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
               '-color_range', 'tv', '-frames:v', k, '-movflags', '+faststart', d / 'foto.mp4'],
              cache / 'logs' / f'foto-{b["id"]}-{archivo.stem}-video.log', f'Guardar el acercamiento de {archivo.name}')
        os.replace(d / 'foto.mp4', destino)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return destino


def mapa(b, f, archivo, cache):
    """El mapa pintado, solo encuadrado a 1080×1920: sus colores salen como se pintaron. Un vuelo se usa tal cual."""
    if archivo.suffix.lower() in VIDEOS:
        return archivo
    (w, h), x, y = f['medida'], f['x'], f['y']
    corta = f'scale={w}:{h}:flags=lanczos,crop={W}:{H}:{round((w - W) * x)}:{round((h - H) * y)},format=yuvj444p'
    destino = cache / 'fotos' / f'{huella(contenido(archivo), corta)}.jpg'
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        tmp = destino.with_name(f'{destino.stem}.{os.getpid()}.{threading.get_ident()}.tmp.jpg')
        corre([programa('ffmpeg'), '-nostdin', '-hide_banner', '-y', '-i', archivo, '-vf', corta, '-frames:v', '1', '-q:v', '1', tmp],
              cache / 'logs' / f'mapa-{b["id"]}.log', f'Encuadrar el mapa del bloque «{b["id"]}»')
        os.replace(tmp, destino)
    return destino


def config(b, ep, base, cache):
    cfg = {'modo': b['modo'], 'duracion': b['_n'] / FPS, 'graficos': graficos_para(b, ep, base, cache)}
    if b['_tono']:
        cfg['fondo'] = b['_tono']
    if b['_tapa'] and b['_fotos'] or len(b['_fotos']) > 1:
        cfg['cortes'] = [{'entra': a / FPS, 'sale': z / FPS, 'letrero': f['letrero']} for f, a, z in cortes(b)]
    if b.get('mapa'):
        cfg['mapa'] = [{**n, 't': segundos(n['t'], b['_n'] / FPS)} for n in b['_nombres']]
        if b['modo'] == 'recorte':
            cfg['persona'] = b['_persona']
    if b['_fondo']:
        cfg['linea'], _, cfg['seco'] = LINEAS[b['modo']]
    return cfg


def dibujo(texto):
    return huella(texto, *[contenido(p) for p in (PLANTILLA, FOTO_HTML, CAPTURAR, CHROME, AGUA_JS)])


def captura(b, ep, base, cache, avisa=True):
    texto = json.dumps(config(b, ep, base, cache), sort_keys=True, ensure_ascii=False)
    d = cache / 'graficos' / dibujo(texto)
    info = d / 'info.json'
    datos = lee_info(info)
    if datos is None or datos.get('errores'):
        info.unlink(missing_ok=True)
        d.mkdir(parents=True, exist_ok=True)
        (d / 'bloque.json').write_text(texto, encoding='utf-8')
        print(f'    dibujando {b["id"]}: {b["_n"]} cuadros de gráficos')
        corre([programa('node'), CAPTURAR, d / 'bloque.json', d], cache / 'logs' / f'graficos-{b["id"]}.log',
              f'Dibujar los gráficos del bloque «{b["id"]}»')
        datos = lee_info(info)
        if datos is None:
            raise Fallo(f'Los gráficos del bloque «{b["id"]}» no dejaron {info}.')
        if datos.get('errores'):
            raise Fallo(f'La plantilla dio errores en el bloque «{b["id"]}»: {" | ".join(map(str, datos["errores"]))}')
    if datos['cuadros'] != b['_n']:
        raise Fallo(f'Los gráficos del bloque «{b["id"]}» salieron con {datos["cuadros"]} cuadros y el bloque tiene {b["_n"]}.')
    if avisa:
        for a in datos.get('avisos') or []:
            print(f'    aviso: {a}')
    return d, datos


def adelanta(bloques, ep, base, cache):
    """Dibuja a la vez los gráficos y las fotos de varios bloques; compone() ya los encuentra hechos."""
    unicos, fotos = {}, {}
    for b in bloques:   # uno por uno, porque aquí se pasan a imagen las páginas de los PDF
        unicos.setdefault(json.dumps(config(b, ep, base, cache), sort_keys=True), b)
    fondos = {}   # lo mismo, una sola vez: un video, con el tramo más largo; una foto, una por duración, porque se acerca a otro paso
    for b in bloques:
        for f, a, z in cortes(b):
            llave = (contenido(ruta(f['archivo'], base)), *[f[q] for q in ('zoom', 'x', 'y', 'desde')], None if f['video'] else (b['_acerca'], z - a))   # por lo que trae: el mismo video puede estar con dos nombres
            fondos[llave] = max(fondos.get(llave, (0,)), (z - a, b['id'], b, f), key=lambda v: v[0])
    a_la_vez([lambda b=b: captura(b, ep, base, cache, avisa=False) for b in unicos.values()] + [lambda b=b, f=f, k=k: va_detras(b, f, base, cache, k) for k, _, b, f in fondos.values()])


def lee_info(info):
    try:
        return json.loads(info.read_text(encoding='utf-8'))
    except (FileNotFoundError, ValueError):
        return None


def cuadros(n):
    return f'fps={FPS},tpad=stop_mode=clone:stop=-1,trim=end_frame={n},setpts=N/{FPS}/TB'


def zoom_perspectiva(z, n):
    z0, z1 = z
    paso = max(1, n - 1)
    z = f'({z0}+({z1}-({z0}))*on/{paso})'
    a, c = f'(W/2-W/(2*{z}))', f'(W/2+W/(2*{z}))'
    e, f = f'(H/2-H/(2*{z}))', f'(H/2+H/(2*{z}))'
    return (f"perspective=x0='{a}':y0='{e}':x1='{c}':y1='{e}':x2='{a}':y2='{f}':x3='{c}':y3='{f}'"
            ':interpolation=cubic:sense=source:eval=frame')


def compone(b, ep, base, cache, ajustes):
    n, d0 = b['_n'], b['_d0']
    T = n / FPS
    muestras = n * SPF
    modo = b['modo']
    dg, _ = captura(b, ep, base, cache)
    norm = masc = None
    if b['_toma'] is not None and modo != 'completo':
        norm, masc = prepara(b, cache, ajustes['calidad'], modo == 'recorte')
    z = b.get('zoom') or [1.0, 1.0]
    da, vuelta = agua(modo, cache) if b['_fondo'] else (None, 1)
    dm = foto(b, b['_foto'], base, cache) if b.get('mapa') else None
    fondos = [(va_detras(b, f, base, cache, z - a), a, z) for f, a, z in cortes(b)]
    con_foto = b['_tono'] == 'foto'
    fase = b['_c0'] % vuelta
    clave = huella(VERSION, da.name if da else '', firma(dm) if dm else '', [(firma(d), a, z) for d, a, z in fondos], fase, contenido(ESTE), b['id'], modo, n, d0, dg.name, ajustes['preset'], b.get('transicion'), z, b['_persona'],
                   firma(b['_toma']) if b['_toma'] else '', firma(norm) if norm else '', firma(masc) if modo == 'recorte' else '')
    destino = cache / 'bloques' / f'{b["id"]}-{clave}.mov'
    if destino.exists():
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)

    entradas, filtros = [], []

    def entrada(args):
        entradas.extend(args)
        return entradas.count('-i') - 1

    ig = entrada(['-f', 'concat', '-safe', '0', '-i', dg / 'lista.txt'])
    alfa = 'yuva444p' if modo == 'yo' or da or con_foto else 'yuv444p'
    filtros.append(f'[{ig}:v]format=rgba,{cuadros(n)},scale=out_color_matrix=bt709:out_range=tv,format={alfa}[{"g0" if da else "g"}]')
    if da:
        # El agua sigue donde se quedó en el bloque anterior, para que no brinque en los cortes.
        iw = entrada(['-framerate', FPS, '-loop', '1', '-i', da / 'a%04d.jpg'])
        filtros.append(f'[{iw}:v]trim=start_frame={fase}:end_frame={fase + n},setpts=N/{FPS}/TB,'
                       'scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv444p[w]')
        filtros.append('[w][g0]overlay=0:0:format=yuv444[g]')

    def imagen(d, k, sale, a=0):   # k cuadros de una foto o de un video, a partir del cuadro a del bloque
        if d.suffix.lower() in VIDEOS:   # si la voz dura más que el video, se queda el último cuadro
            j = entrada(['-i', d])
            cadena = f'{cuadros(k)},scale={W}:{H}:in_color_matrix=bt709:in_range=tv:out_color_matrix=bt709:out_range=tv'
        else:
            j = entrada(['-framerate', FPS, '-loop', '1', '-i', d])
            cadena = f'trim=end_frame={k},setpts=N/{FPS}/TB,scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv'
        filtros.append(f'[{j}:v]{cadena},format=yuv444p,setsar=1{f",setpts=(N+{a})/{FPS}/TB" if a else ""}[{sale}]')

    def encima(debajo):   # las fotos que lo tapan a él o al mapa, cada una en su rato
        for i, (d, a, z) in enumerate(fondos):
            imagen(d, z - a, f't{i}', a)
            filtros.append(f'[{debajo}][t{i}]overlay=0:0:format=yuv444:eof_action=pass[e{i}]')
            debajo = f'e{i}'
        return debajo
    if dm:
        imagen(dm, n, 'f')
    elif fondos and not b['_tapa']:
        if len(fondos) == 1:
            imagen(fondos[0][0], n, 'f')
        else:
            for i, (d, a, z) in enumerate(fondos):
                imagen(d, z - a, f'f{i}')
            filtros.append(''.join(f'[f{i}]' for i in range(len(fondos))) + f'concat=n={len(fondos)}:v=1:a=0,setpts=N/{FPS}/TB[f]')
    if modo in ('yo', 'recorte'):
        iv = entrada(['-ss', f'{d0:.6f}', '-i', norm])
        cara = f'[{iv}:v]setpts=PTS-STARTPTS,{cuadros(n)}'
        if modo == 'yo' and (z[0] != 1.0 or z[1] != 1.0):
            cara += ',' + zoom_perspectiva(z, n)
        filtros.append(cara + '[cara]')
    if modo == 'yo':
        filtros.append(f'[{encima("cara")}][g]overlay=0:0:format=yuv444[v0]')
    elif modo == 'recorte':
        im = entrada(['-ss', f'{d0:.6f}', '-i', masc])
        filtros.append(f'[{im}:v]setpts=PTS-STARTPTS,{cuadros(n)},scale=out_range=pc,format=gray,gblur=sigma=2.5[m]')
        alto = 2 * round(H * b['_persona'] / 2)
        filtros.append(f'[cara][m]alphamerge,scale=-2:{alto}:flags=lanczos[persona]')
        if con_foto:   # los textos y su sombra van encima de la figura
            filtros.append(f'[{encima("f") if dm else "f"}][persona]overlay=x=(W-w)/2:y=H-h:format=yuv444[fp]')
            filtros.append('[fp][g]overlay=0:0:format=yuv444[v0]')
        else:
            filtros.append('[g][persona]overlay=x=(W-w)/2:y=H-h:format=yuv444[v0]')
    elif con_foto:
        filtros.append(f'[{encima("f") if dm else "f"}][g]overlay=0:0:format=yuv444[v0]')
    else:
        filtros.append('[g]null[v0]')
    final_v = '[v0]'
    if b.get('transicion') == 'fundido':
        filtros.append('[v0]fade=t=in:st=0:d=0.25[v1]')
        final_v = '[v1]'
    # Todos los bloques salen con la misma forma de píxel y el mismo lugar del color: si no, el video cambia de parámetros en cada corte.
    filtros.append(f'{final_v}setsar=1,format=yuv420p,{ETIQUETAS}:chroma_location=left[v]')

    if b['_toma'] is not None and b['_audio']:
        ia = entrada(['-ss', f'{d0:.6f}', '-t', f'{T + 0.5:.6f}', '-i', b['_toma']])
        fuente = f'[{ia}:a:0]'
    else:
        ia = entrada(['-f', 'lavfi', '-t', f'{T + 0.5:.6f}', '-i', f'anullsrc=r={SR}:cl=stereo'])
        fuente = f'[{ia}:a]'
    entra_a = 0.1 if b.get('transicion') == 'fundido' else 0.008
    filtros.append(f'{fuente}aformat=sample_fmts=fltp:sample_rates={SR}:channel_layouts=stereo,'
                   f'apad=whole_len={muestras},atrim=end_sample={muestras},asetpts=N/SR/TB,'
                   f'afade=t=in:d={entra_a},afade=t=out:st={T - 0.008:.6f}:d=0.008[a]')

    tmp = destino.with_name(destino.stem + '.tmp.mov')
    cmd = [programa('ffmpeg'), '-nostdin', '-hide_banner', '-y'] + entradas + [
        '-filter_complex', ';'.join(filtros), '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-preset', ajustes['preset'], '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
        '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
        '-c:a', 'pcm_s16le', '-ar', str(SR), '-ac', '2', '-frames:v', str(n), '-movflags', '+write_colr', '-f', 'mov', tmp]
    print(f'    componiendo ({modo}, {T:.2f} s)')
    corre(cmd, cache / 'logs' / f'bloque-{b["id"]}.log', f'Componer el bloque «{b["id"]}»')
    os.replace(tmp, destino)
    return destino


def detras(b, t, base, cache):
    """La imagen que se ve detrás de los textos en el segundo t: la foto o el cuadro del video que toca, o el mapa. None donde sale Ricardo sin nada."""
    for f, a, z in cortes(b):
        if a / FPS <= t < z / FPS:
            return cuadro_de(b, f, ruta(f['archivo'], base), t - a / FPS, cache) if f['video'] else foto(b, f, base, cache, acercada(b, round(t * FPS) - a, z - a))
    return fotograma(foto(b, b['_foto'], base, cache), t, cache, b['id']) if b['_foto'] else None


def fotograma(f, t, cache, bid):
    """La imagen que va detrás en el segundo t: la foto misma, o el cuadro del vuelo del mapa."""
    if f.suffix.lower() not in VIDEOS:
        return f
    destino = cache / 'fotos' / f'{huella(firma(f), round(t * FPS))}.jpg'
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        t, tmp = max(0.0, min(t, pantalla(f)[2] - 1.5 / FPS)), destino.with_name(f'{destino.stem}.{os.getpid()}.{threading.get_ident()}.tmp.jpg')
        corre([programa('ffmpeg'), '-nostdin', '-hide_banner', '-y', '-ss', f'{t:.3f}', '-i', f, '-vf',   # un jpg va en bt601; sin decirlo, los colores se corren
               f'scale={W}:{H}:in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc,format=yuvj444p', '-frames:v', '1', '-q:v', '1', tmp],
              cache / 'logs' / f'vuelo-{bid}.log', f'Sacar un cuadro de {f.name}')
        os.replace(tmp, destino)
    return destino


def momentos(b, si_no=None):
    """Los segundos que calcula el guion para el bloque, y en cuáles se saca su cuadro quieto."""
    T = b.get('estimado') or b.get('duracion') or si_no
    if not T:
        raise Fallo(f'Bloque «{b["id"]}»: para las vistas hace falta «estimado», los segundos que calcula el guion.')
    pedidas = b.get('vista') if isinstance(b.get('vista'), list) else [b.get('vista')]
    b['_n'] = max(1, round(T * FPS))
    pedidas = [max(0, min(b['_n'] - 1, round((segundos(v, T) if v is not None else T - 0.4) * FPS))) / FPS for v in pedidas]   # en un cuadro del video, no entre dos
    solas = [(a + z) // 2 / FPS for _, a, z in cortes(b) if not any(a / FPS <= t < z / FPS for t in pedidas)]   # cada foto sale en alguna vista
    return T, sorted(pedidas + solas) if solas else pedidas


def vistas(ep, base, cache, carpeta):
    """Un cuadro quieto de cada bloque (o varios, si «vista» es una lista), con una silueta donde va Ricardo. No necesita las tomas."""
    carpeta.mkdir(parents=True, exist_ok=True)
    a_la_vez([lambda b=b, t=t: detras(b, t, base, cache) for b in ep['bloques'] for t in momentos(b)[1]])   # cada fondo abre su Chrome; abajo ya están hechos
    antes, piden = 0, []
    for i, b in enumerate(ep['bloques'], 1):
        T, pedidas = momentos(b)
        b['_c0'] = antes
        antes += b['_n']
        for j, t in enumerate(pedidas):
            cfg = config(b, ep, base, cache)
            cfg['vista'] = {'t': t, 'persona': b['_persona']}   # sin redondear: en el cuadro justo de un corte, mostraría la foto que se va
            atras = detras(b, t, base, cache)
            if atras:
                cfg['vista']['foto'] = atras.resolve().as_uri()
            if b['_fondo']:
                da, vuelta = agua(b['modo'], cache)
                cfg['vista']['agua'] = (da / f'a{(b["_c0"] + round(t * FPS)) % vuelta:04d}.jpg').as_uri()
            texto = json.dumps(cfg, sort_keys=True, ensure_ascii=False)
            nombre = f'{i:02d}-{b["id"]}' + (f'-{j + 1}' if len(pedidas) > 1 else '')
            letrero = next((f['letrero'] for f, a, z in cortes(b) if a / FPS <= t < z / FPS), None)   # el de la foto que se ve; None si ahí no hay ninguna
            piden.append((b['id'], t, nombre, texto, cache / 'vistas' / dibujo(texto), letrero))

    def dibuja(nombre, texto, d):
        d.mkdir(parents=True, exist_ok=True)
        (d / 'bloque.json').write_text(texto, encoding='utf-8')
        corre([programa('node'), CAPTURAR, d / 'bloque.json', d], cache / 'logs' / f'vista-{nombre}.log', f'Dibujar la vista {nombre}')
    faltan = {d: (nombre, texto) for _, _, nombre, texto, d, _ in piden if lee_info(d / 'info.json') is None}
    a_la_vez([lambda d=d, v=v: dibuja(*v, d) for d, v in faltan.items()])
    for _, _, nombre, _, d, _ in piden:
        corre([programa('ffmpeg'), '-nostdin', '-hide_banner', '-y', '-i', d / 'vista.jpg', '-vf', 'scale=540:960:flags=area',
               '-frames:v', '1', '-q:v', '4', carpeta / f'{nombre}.jpg'], cache / 'logs' / f'vista-{nombre}-chica.log', f'Achicar la vista {nombre}')
        print(f'  {nombre}.jpg' + ''.join(f'\n    aviso: {a}' for a in lee_info(d / 'info.json').get('avisos') or []))
    # La página de lectura compara estas huellas con las del episodio y las fotos: si no son iguales, las vistas son de una versión anterior. Los letreros son para describirlas.
    casa = str(ep['_fotos']).replace(str(Path.home()), '~', 1)
    lista = {**ep['_huellas'], 'carpeta': casa, 'vistas': [{'archivo': f'{nombre}.jpg', 'bloque': bid, 't': t, 'letrero': letrero} for bid, t, nombre, _, _, letrero in piden]}
    (carpeta / 'vistas.json').write_text(json.dumps(lista, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return piden


def ficha(ep, base, cache):
    """Lo que el taller necesita para enseñar cada bloque: sus textos sin el letrero de la foto, su foto, de quién es y en qué momentos se ve."""
    def suelta(f):   # una foto que Chrome pueda abrir; None si no está el archivo
        p = ruta(f['archivo'], base)
        return {**{k: f[k] for k in ('zoom', 'x', 'y')}, 'nombre': p.name, 'archivo': str(imagen_lista(p, cache, 'ficha').resolve()) if p.is_file() else None,
                **{k: f[k] for k in ('de', 'letrero', 'desde', 'entra', 'sale', 'video') if k in f}}
    salida = []
    for b in ep['bloques']:
        T, pedidas = momentos(b, 5)
        letrero = b['_letrero']
        d = {'id': b['id'], 'modo': b['modo'], 'segundos': T, 'momentos': pedidas, 'persona': b['_persona'],
             'fondo': 'mapa' if b.get('mapa') else b['_tono'], 'de': b['_de'], 'letrero': letrero['texto'] if letrero else '',
             'lleva': b['_tono'] == 'foto', 'tapa': b['_tapa'], 'viene': b['_viene'], 'fotos': [suelta(f) for f in b['_fotos']],
             'acerca': b['_acerca'], 'entra': segundos(b.get('_entra', -0.5), T), 'sale': segundos(b['_letrero']['sale'], T) if letrero and letrero.get('sale') is not None else None,
             'config': config({**b, '_fotos': [], 'graficos': [g for g in b.get('graficos') or [] if g is not letrero]}, ep, base, cache)}
        if b['_de']:
            d['foto'], d['muestra'] = b['_foto'] and suelta(b['_foto']), b['_muestra'] and {**suelta(b['_muestra']), 'letrero': b['_muestra']['letrero'], 'clave': b['_muestra']['archivo']}
        if b.get('mapa'):
            d['mapas'] = [str(fotograma(foto(b, b['_foto'], base, cache), t, cache, b['id']).resolve()) for t in pedidas]
        for g in d['config']['graficos']:
            g.pop('_firma', None)
        salida.append(d)
    return {'dia': ep.get('dia'), 'titulo': ep.get('titulo') or '', 'fotos': str(ep['_fotos']), 'sobran': ep['_sobran'], 'bloques': salida}


def falta_su_foto(bloques, rapido):
    """El video terminado no sale con una foto de muestra que Ricardo no eligió (22 dic 2026: las fotos las escoge él, en el taller).
    True si falta alguna y aun así se sigue."""
    faltan = [b['id'] for b in bloques if b['_de'] == 'muestra']
    if not faltan:
        return False
    dice = (f'falta la foto de Ricardo en {", ".join(faltan)}: la de ahora es de muestra. Él escoge en el taller lo que va en cada toma, '
            'o ahí mismo se queda con la de muestra.')
    if not rapido:
        raise Fallo(f'{dice[0].upper()}{dice[1:]} Para una prueba, --rapido.')
    print(f'pendiente: {dice}')
    return True


def avisa_fotos(bloques, base):
    """Lo que se nota al ver el video: algo que él puso y no sale, una imagen que se queda sola demasiado y un video que se acaba antes de su corte."""
    def tiempos(x, T):
        if isinstance(x, dict):
            return [segundos(v, T) for k, v in x.items() if k in ('entra', 'sale', 'cierra', 't') and v is not None] + [t for v in x.values() for t in tiempos(v, T)]
        return [t for v in x for t in tiempos(v, T)] if isinstance(x, list) else []
    for b in bloques:
        T, puestas, videos = b['_n'] / FPS, cortes(b), []
        for f in b['_fotos']:
            if not any(p is f for p, _, _ in puestas):
                print(f'  aviso: en «{b["id"]}», {Path(f["archivo"]).name} no sale: no le queda ningún momento en la toma. Acomódala en el taller.')
        for f, a, z in puestas:
            if f['video']:
                archivo, videos = ruta(f['archivo'], base), videos + [(a / FPS, z / FPS)]
                falta = (z - a) / FPS - (pantalla(archivo)[2] - f['desde'])
                if falta > 0.15:
                    print(f'  aviso: en «{b["id"]}», el video {archivo.name} se acaba {falta:.1f} s antes de que se quite, y ahí se queda quieto.')
        if b['modo'] == 'recorte':   # ahí se mueve él
            continue
        fijas = [(a / FPS, z / FPS) for f, a, z in puestas if not f['video']]
        if b.get('mapa') and Path(b['_foto']['archivo']).suffix.lower() not in VIDEOS:
            fijas = [(0, T)]
        marcas = sorted({0, T, *tiempos(b.get('graficos') or [], T), *tiempos(b.get('_nombres') or [], T), *(q / FPS for _, a, z in puestas for q in (a, z))})
        for x, y in zip(marcas, marcas[1:]):
            if y - x > QUIETA and any(a <= x and y <= z for a, z in fijas) and not any(a <= x and y <= z for a, z in videos):
                print(f'  aviso: en «{b["id"]}», del segundo {x:.1f} al {y:.1f} no entra nada en la pantalla: cambia de imagen, pon un video o que entre un texto.')


def filtro_disponible(nombre):
    r = subprocess.run([programa('ffmpeg'), '-hide_banner', '-filters'], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    return any(len(l.split()) > 1 and l.split()[1] == nombre for l in r.stdout.splitlines())


def une(piezas, salida, cache):
    lista = cache / 'final' / f'{huella(*[str(p) for p in piezas])}.txt'
    lista.parent.mkdir(parents=True, exist_ok=True)
    lineas = ("file '" + str(p.resolve()).replace("'", "'\\''") + "'\n" for p in piezas)
    lista.write_text('ffconcat version 1.0\n' + ''.join(lineas), encoding='utf-8')
    pre = 'highpass=f=80'
    if filtro_disponible('acompressor'):
        pre += ',acompressor=threshold=0.089:ratio=3:attack=10:release=150:makeup=1'
    objetivo = 'I=-14:TP=-1.5:LRA=11'
    base = [programa('ffmpeg'), '-nostdin', '-hide_banner', '-f', 'concat', '-safe', '0', '-i', lista]
    print('  midiendo el volumen')
    texto = corre(base + ['-vn', '-af', f'{pre},loudnorm={objetivo}:print_format=json', '-f', 'null', '-'],
                  cache / 'logs' / 'volumen-1.log', 'Medir el volumen')
    m = re.findall(r'\{[^{}]*"input_i"[^{}]*\}', texto)
    if not m:
        raise Fallo(f'loudnorm no dio sus medidas. Registro: {cache / "logs" / "volumen-1.log"}')
    med = json.loads(m[-1])
    if med['input_i'] in ('-inf', 'inf'):
        norma = pre   # puro silencio (un bloque solo y sin toma): no hay volumen que emparejar, y loudnorm daría NaN
    else:
        norma = (f'{pre},loudnorm={objetivo}:measured_I={med["input_i"]}:measured_TP={med["input_tp"]}'
                 f':measured_LRA={med["input_lra"]}:measured_thresh={med["input_thresh"]}'
                 f':offset={med["target_offset"]}:linear=true:print_format=summary')
    salida.parent.mkdir(parents=True, exist_ok=True)
    tmp = salida.with_name('.' + salida.stem + '.tmp.mp4')
    print('  escribiendo el video final')
    corre(base + ['-map', '0:v:0', '-map', '0:a:0', '-c:v', 'copy', '-af', norma, '-c:a', 'aac', '-b:a', '192k',
                  '-ar', str(SR), '-movflags', '+faststart+write_colr', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                  '-colorspace', 'bt709', '-y', tmp],
          cache / 'logs' / 'volumen-2.log', 'Escribir el video final')
    os.replace(tmp, salida)


def kit(b, i, ep, base, cache, ajustes, carpeta):
    n, d0 = b['_n'], b['_d0']
    T = n / FPS
    carpeta.mkdir(parents=True, exist_ok=True)
    nombre = f'{i:02d}-{b["id"]}'
    dg, _ = captura(b, ep, base, cache, avisa=False)
    prores = ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0',
              '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    ff = [programa('ffmpeg'), '-nostdin', '-hide_banner', '-y']
    corre(ff + ['-f', 'concat', '-safe', '0', '-i', dg / 'lista.txt', '-vf',
                f'format=rgba,{cuadros(n)},scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le,{ETIQUETAS}']
          + prores + ['-frames:v', str(n), carpeta / f'{nombre}-graficos.mov'],
          cache / 'logs' / f'kit-graficos-{b["id"]}.log', f'Kit: gráficos del bloque «{b["id"]}»')
    if b['_fondo']:
        da, vuelta = agua(b['modo'], cache)
        fase = b['_c0'] % vuelta
        corre(ff + ['-framerate', str(FPS), '-loop', '1', '-i', da / 'a%04d.jpg', '-vf',
                    f'trim=start_frame={fase}:end_frame={fase + n},setpts=N/{FPS}/TB,'
                    f'scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,{ETIQUETAS}',
                    '-c:v', 'libx264', '-preset', ajustes['preset'], '-crf', '16', '-frames:v', str(n), '-movflags', '+faststart',
                    carpeta / f'{nombre}-agua.mp4'],
              cache / 'logs' / f'kit-agua-{b["id"]}.log', f'Kit: agua del bloque «{b["id"]}»')
    if b.get('mapa'):
        df = foto(b, b['_foto'], base, cache)
        shutil.copyfile(df, carpeta / f'{nombre}-mapa{df.suffix.lower()}')
    puestas = cortes(b)
    for j, (f, a, z) in enumerate(puestas, 1):
        df = va_detras(b, f, base, cache, z - a)
        shutil.copyfile(df, carpeta / f'{nombre}-foto{f"-{j}" if len(puestas) > 1 else ""}{df.suffix.lower()}')
    if b['_toma'] is None:
        return
    # La figura sin fondo solo sale en los bloques recorte: en los demás no se gasta un pase de Vision.
    recorte = b['modo'] == 'recorte'
    norm, masc = prepara(b, cache, ajustes['calidad'], recorte)
    if recorte:
        corre(ff + ['-ss', f'{d0:.6f}', '-i', norm, '-ss', f'{d0:.6f}', '-i', masc, '-filter_complex',
                    f'[0:v]setpts=PTS-STARTPTS,{cuadros(n)}[c];'
                    f'[1:v]setpts=PTS-STARTPTS,{cuadros(n)},scale=out_range=pc,format=gray,gblur=sigma=2.5[m];'
                    f'[c][m]alphamerge,format=yuva444p10le,{ETIQUETAS}[v]', '-map', '[v]'] + prores
              + ['-frames:v', str(n), carpeta / f'{nombre}-recorte.mov'],
              cache / 'logs' / f'kit-recorte-{b["id"]}.log', f'Kit: recorte del bloque «{b["id"]}»')
    audio = ['-map', '1:a:0', '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-ac', '2'] if b['_audio'] else []
    corre(ff + ['-ss', f'{d0:.6f}', '-i', norm, '-ss', f'{d0:.6f}', '-t', f'{T:.6f}', '-i', b['_toma'],
                '-map', '0:v:0', '-vf', f'setpts=PTS-STARTPTS,{cuadros(n)},{ETIQUETAS}'] + audio
          + ['-c:v', 'libx264', '-preset', ajustes['preset'], '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
             '-color_primaries', 'bt709', '-color_trc', 'bt709', '-frames:v', str(n), '-movflags', '+faststart',
             carpeta / f'{nombre}-toma.mp4'],
          cache / 'logs' / f'kit-toma-{b["id"]}.log', f'Kit: toma del bloque «{b["id"]}»')


def ubicar(args):
    if len(args) not in (2, 3):
        raise Fallo('uso: --ubicar DOCUMENTO.pdf PAGINA "frase"  o  --ubicar PAGINA.png "frase"')
    tmp = None
    try:
        if len(args) == 3:
            archivo, frase = Path(os.path.expanduser(args[0])), args[2]
            if not archivo.is_file():
                raise Fallo(f'No existe {archivo}')
            if not re.fullmatch(r'\d+', args[1]) or int(args[1]) < 1:
                raise Fallo(f'PAGINA es un número de 1 en adelante, no «{args[1]}».')
            pagina = int(args[1])
            tmp = Path(tempfile.mkdtemp(prefix='ubicar-'))
            corre([programa('pdftoppm'), '-r', '200', '-f', pagina, '-l', pagina, '-singlefile', '-png', archivo, tmp / 'pagina'],
                  CACHE_BIN / 'logs' / 'ubicar-pdf.log', f'Pasar a imagen la página {pagina}')
            imagen = tmp / 'pagina.png'
            if not imagen.exists():
                raise Fallo(f'No salió la página {pagina} de {archivo} (¿el PDF tiene esa página?)')
        else:
            imagen, frase = Path(os.path.expanduser(args[0])), args[1]
            if not imagen.is_file():
                raise Fallo(f'No existe {imagen}')
        return subprocess.run([str(compila('ubicar')), str(imagen), frase], stdin=subprocess.DEVNULL).returncode
    finally:
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)


def creditos(bloques):
    mapas = [b['_foto'] for b in bloques if b['_foto'] and b['_foto'].get('mapa')]
    for c in dict.fromkeys(m['credito'] for m in mapas if m.get('credito')):
        print(f'crédito del mapa, para la publicación: {c}')
    for v in dict.fromkeys(Path(m['archivo']).name for m in mapas if not m.get('credito')):   # un vuelo es solo su video
        print(f'aviso: {v} no trae su crédito; está en experiments/animacion/terreno-pintado/README.md y va en la publicación.')


def main():
    ap = argparse.ArgumentParser(description='Arma un episodio de la serie.')
    ap.add_argument('episodio', nargs='?')
    ap.add_argument('--plan', action='store_true', help='solo muestra bloques, tomas, recortes y duración')
    ap.add_argument('--solo', metavar='ID', help='arma un solo bloque')
    ap.add_argument('--kit', action='store_true', help='además escribe capas ProRes 4444 por bloque para CapCut')
    ap.add_argument('--vistas', metavar='CARPETA', help='deja un cuadro quieto de cada bloque, sin necesitar las tomas')
    ap.add_argument('--rapido', action='store_true', help='máscara balanced y x264 veryfast; deja pasar las fotos de muestra')
    ap.add_argument('--ficha', action='store_true', help='escribe cada bloque en JSON, para el taller; no dibuja nada')
    ap.add_argument('--ubicar', nargs='+', metavar='ARG', help='busca una frase en una página: PDF PAGINA FRASE o PNG FRASE')
    ap.add_argument('--herramienta', metavar='NOMBRE', help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.herramienta:
        print(compila(a.herramienta))
        return 0
    if a.ubicar:
        return ubicar(a.ubicar)
    if not a.episodio:
        ap.error('falta EPISODIO.json')
    ajustes = {'calidad': 'balanced' if a.rapido else 'accurate', 'preset': 'veryfast' if a.rapido else 'medium'}
    if a.ficha:
        with redirect_stdout(io.StringIO()):   # por la salida va solo el JSON
            ep, base = carga(a.episodio, falta=True)
            d = ficha(ep, base, ruta(ep.get('tomas') or 'tomas', base).parent / '.cache')
        print(json.dumps(d))
        return 0
    ep, base = carga(a.episodio)
    revisa_archivos(ep, base)
    if a.vistas:
        cache = ruta(ep.get('tomas') or 'tomas', base).parent / '.cache'
        hechas = vistas(ep, base, cache, Path(os.path.expanduser(a.vistas)))
        print(f'listo: {len(hechas)} vistas en {a.vistas}')
        avisa_fotos(ep['bloques'], base)
        falta_su_foto(ep['bloques'], True)
        creditos(ep['bloques'])
        return 0
    carpeta = asigna_tomas(ep, base)
    cache = carpeta.parent / '.cache'
    salida = ruta(ep.get('salida') or base.parent / f'dia-{int(ep.get("dia") or 0):02d}.mp4', base)
    calcula(ep, cache)
    bloques = ep['bloques']
    if a.solo:
        bloques = [b for b in bloques if b['id'] == a.solo]
        if not bloques:
            raise Fallo(f'No hay un bloque con id «{a.solo}». Hay: {", ".join(b["id"] for b in ep["bloques"])}')
    print(f'Día {ep.get("dia", "?")} · {ep.get("titulo", "")}'.rstrip(' ·'))
    if a.plan:
        imprime_plan({'bloques': bloques})
    avisa_fotos(bloques, base)
    if a.plan:
        return 0
    if falta_su_foto(bloques, a.rapido):
        salida = salida.with_name(f'{salida.stem}.prueba{salida.suffix}')   # así nunca se confunde con el video terminado
    adelanta(bloques, ep, base, cache)
    piezas = []
    for i, b in enumerate(ep['bloques'], 1):
        if a.solo and b['id'] != a.solo:
            continue
        print(f'[{i}/{len(ep["bloques"])}] {b["id"]} · {b["modo"]}')
        piezas.append(compone(b, ep, base, cache, ajustes))
        if a.kit:
            kit(b, i, ep, base, cache, ajustes, salida.with_name(salida.stem + '-kit'))
    destino = salida.with_name(f'{salida.stem}.{a.solo}{salida.suffix}') if a.solo else salida
    une(piezas, destino, cache)
    dur, _ = sonda(destino)
    print(f'listo: {destino} · {dur:.2f} s')
    creditos(bloques)
    if a.kit:
        print(f'kit: {salida.with_name(salida.stem + "-kit")}')
    return 0


if __name__ == '__main__':
    senales()
    try:
        sys.exit(main())
    except Fallo as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)
    except (ValueError, TypeError, AttributeError, KeyError) as e:
        marcos = traceback.extract_tb(e.__traceback__)
        donde = ([m for m in marcos if Path(m.filename).resolve() == ESTE] or marcos)[-1]
        print(f'Error: algo no tiene la forma esperada ({type(e).__name__}: {e}; {Path(donde.filename).name}, línea {donde.lineno}). '
              'Si viene de un dato del episodio, revisa ese bloque contra la tabla de campos de video/README.md.', file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print('Interrumpido.', file=sys.stderr)
        sys.exit(130)
