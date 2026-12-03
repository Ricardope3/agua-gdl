#!/usr/bin/env python3
"""costura.py: cose la escena de altitud en la película del panel a 4K (3 dic 2026).

Sale de wrapped-v5-4k sin b05, b06, b09 y b21 (los cortes de Ricardo, COSTURA.md) y con la escena de
film-2-b26.html entre b26 y b26m: abre en el último cuadro lleno de b26 (5187), así que b26 se corta en 5186
y sus tres cuadros de salida no van. La escena viene de rodar-rapido.py --granar (PNG con el grano puesto).

  1. enlaza (duro) cada cuadro en una carpeta numerada nueva, 000000.png en adelante;
  2. codifica una vez: libx264 -crf 18 -pix_fmt yuv420p a 30 fps;
  3. escribe <salida>-cuadros.md con los segundos y cuadros nuevos de cada escena.
No mueve ni borra nada: pasa la v5 a anteriores/wrapped/ a mano, después de revisar las costuras.
--seco imprime la tabla y no toca nada.
"""
import os, re, subprocess, sys

P = os.path.expanduser("~/Movies/agua-gdl/panel-aguagdl")
V5, ALT = f"{P}/cuadros/frames-wrapped-v5-4k", f"{P}/rotacion/cuadros-2-b26-grano"
OUT, MP4 = f"{P}/cuadros/frames-wrapped-v6-4k", f"{P}/panel-aguagdl-wrapped-v6-4k.mp4"
TABLA_V5, MD = f"{P}/anteriores/wrapped/panel-aguagdl-wrapped-v5-4k-cuadros.md", MP4[:-4] + "-cuadros.md"   # movida tras coser
SECO = "--seco" in sys.argv
PARTES = [(V5, 0, 719), (V5, 1560, 3359), (V5, 3540, 5186), (ALT, 0, 767), (V5, 5190, 9419)]
ALT_MOV = [(0, .85, "b26 se vuelve Zapopan"), (.7, 2.5, "Zapopan se parte en dos"), (2.63, 4.6, "texto y contadores"),
           (8.0, 10.0, "vuelo al mapa 3D"), (25.1, 25.5, "sale al fondo liso")]

for p in (OUT, MP4, MD):
    if os.path.exists(p) and not SECO: sys.exit(f"{p} ya existe: no lo piso")
if os.path.exists(f"{ALT}/SIN-GRANO"): sys.exit(f"{ALT} no tiene grano")

# 1. la lista de cuadros, revisada antes de enlazar nada
lista = [(d, f) for d, a, b in PARTES for f in range(a, b + 1)]
falta = [f"{d}/{f:06d}.png" for d, f in lista if not os.path.exists(f"{d}/{f:06d}.png") or os.path.getsize(f"{d}/{f:06d}.png") < 10000]
if falta and not SECO: sys.exit(f"faltan {len(falta)} cuadros, el primero {falta[0]}")
if SECO: print(f"seco: {len(lista)} cuadros, faltan {len(falta)}")
else:
  os.makedirs(OUT)
  for n, (d, f) in enumerate(lista): os.link(f"{d}/{f:06d}.png", f"{OUT}/{n:06d}.png")
  print(f"{len(lista)} cuadros enlazados en {OUT}", flush=True)

  # 2. una sola codificación
  subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-stats", "-framerate", "30", "-i", f"{OUT}/%06d.png",
                "-frames:v", str(len(lista)), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", MP4], check=True)

# 3. la tabla: cada escena de la v5 con su corrimiento; la de altitud entra tras b26
def seg(x): return f"{x:g}" if x == int(x) else f"{x:.1f}"
filas, nuevo, nb = [], {}, 0
for d, a, b in PARTES:
    nuevo[(d, a)] = nb; nb += b - a + 1
for ln in open(TABLA_V5, encoding="utf-8"):
    m = re.match(r"\| (\w+) \| \d+ \| [\d.–]+ \| (\d+)–(\d+) \| (.*) \|$", ln.rstrip("\n"))
    if not m: continue
    esc, a, b, mov = m[1], int(m[2]), int(m[3]), m[4]
    parte = next(((d, pa, pb) for d, pa, pb in PARTES if d == V5 and pa <= a <= pb), None)
    if not parte: continue
    d, pa, pb = parte; b = min(b, pb); dn = nuevo[(d, pa)] - pa
    mov = re.sub(r"(\d+\.\d)–(\d+\.\d)", lambda q: f"{float(q[1]) + dn / 30:.1f}–{float(q[2]) + dn / 30:.1f}", mov)
    filas.append((esc, a + dn, b + dn, mov))
    if esc == "b26":
        x = nuevo[(ALT, 0)]
        filas.append(("alt", x, x + 767, ", ".join(f"{x / 30 + i:.1f}–{x / 30 + j:.1f} {t}" for i, j, t in ALT_MOV)))
assert [r[1] for r in filas] == [0] + [r[2] + 1 for r in filas[:-1]] and filas[-1][2] == len(lista) - 1, "la tabla no cubre los cuadros"
with (sys.stdout if SECO else open(MD, "w", encoding="utf-8")) as o:
    o.write(f"# Cuadros de la película del panel, wrapped v6 (3 dic 2026)\n\n{seg(len(lista) / 30)} s · {len(lista)} cuadros a 30 fps. "
            "Cosido por rotacion/costura.py desde wrapped-v5-4k: sin b05, b06, b09 ni b21; la escena de altitud "
            "(«alt», rotacion/film-2-b26.html) entre b26 y b26m.\n\n| escena | n | segundos | cuadros | movimientos (inicio–fin, s) |\n|---|---|---|---|---|\n")
    for i, (esc, a, b, mov) in enumerate(filas, 1):
        o.write(f"| {esc} | {i} | {seg(a / 30)}–{seg((b + 1) / 30)} | {a}–{b} | {mov} |\n")
if not SECO: print(f"{MP4}\n{MD}: {len(filas)} escenas")
