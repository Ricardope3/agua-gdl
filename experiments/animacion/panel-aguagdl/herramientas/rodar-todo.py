#!/usr/bin/env python3
"""rodar-todo.py <film.html> <outdir> <desde> <hasta> [escala] [tiradores]: toma los cuadros que falten en outdir.
Reparte la lista entre varios rodar-h.mjs; si uno se cuelga en un cuadro (sale con 3, «COLGADO f»),
toma ese cuadro con shoot.sh (un Chrome por cuadro, como v6) y relanza rodar-h.mjs con lo que queda."""
import os, subprocess, sys, tempfile, threading

html, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
esc = sys.argv[5] if len(sys.argv) > 5 else "1"
n = int(sys.argv[6]) if len(sys.argv) > 6 else 4
aqui = os.path.dirname(os.path.abspath(__file__))
rodar, shoot = os.path.join(aqui, "rodar-h.mjs"), os.path.join(aqui, "..", "shoot.sh")
os.makedirs(out, exist_ok=True)

def tiene(f):
    p = os.path.join(out, f"{f:06d}.png")
    return os.path.exists(p) and os.path.getsize(p) > 10000

faltan = [f for f in range(a, b + 1) if not tiene(f)]
print(f"faltan {len(faltan)} de {b - a + 1}", flush=True)
colgados, errores = [], []

def tirador(lista):
    while lista:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as t:
            t.write("\n".join(map(str, lista)))
        r = subprocess.run(["node", rodar, html, out, t.name, esc], capture_output=True, text=True)
        os.unlink(t.name)
        if "ERRORES:" in r.stdout: errores.append(r.stdout)
        malo = [int(l.split()[1]) for l in r.stdout.splitlines() if l.startswith("COLGADO ")]
        if malo:
            # un cuelgue sigue mientras dure la escena: los 40 siguientes de la lista van con shoot.sh
            f = malo[0]; colgados.append(f); i = lista.index(f)
            for g in lista[i:i + 40]:
                if not tiene(g): subprocess.run(["sh", shoot, html, out, str(g)], env={**os.environ, "SCALE": esc})
        lista = [f for f in lista if not tiene(f)]
        if not malo and lista:
            errores.append(f"rodar-h salió con {r.returncode} y quedan {len(lista)}: {r.stderr[-300:]}"); return

hilos = [threading.Thread(target=tirador, args=(faltan[i::n],)) for i in range(n)]
for h in hilos: h.start()
for h in hilos: h.join()
quedan = [f for f in range(a, b + 1) if not tiene(f)]
print(f"colgados (tomados con shoot.sh): {len(colgados)} {sorted(colgados)[:20]}")
print("ERRORES:\n" + "\n".join(errores) if errores else "sin errores")
print(f"quedan {len(quedan)}")
