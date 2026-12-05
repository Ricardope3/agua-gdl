"""tabla.py <numeros.txt of medir> <output of retrato.py mov over the encoded loops>: the README's numbers table, from the files."""
import sys
num, mov = open(sys.argv[1]).read().splitlines(), open(sys.argv[2]).read().splitlines()
fila, par, lazo, modo = {}, {}, {}, 0
for l in num:
    p = l.split()
    if not p: continue
    if p[0] == "suelo": modo = 1; continue
    if p[0] == "cambio": modo = 2; continue
    if modo == 1: fila[p[0]] = dict(claro=int(p[7]), sat=int(p[8]), tonos=int(p[9]), borde=float(p[10]), ancho=float(p[13]))
    if modo == 2: par[p[0]] = float(p[1])
for l in mov:
    p = l.split()
    if len(p) > 6 and p[6] in ("cierra", "SALTA"): lazo[p[0].split("-", 1)[1]] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5]), p[6])
assert len(fila) == len(par) == 19 and all(k in lazo for k in fila), (len(fila), len(par), sorted(lazo))
R = dict(claro=(7, 18), sat=(45, 63), tonos=(6, 9), borde=(3.2, 4.8), ancho=(4.0, 6.2), mov=(18, 27))
def m(v, k, f="{}"):
    a, b = R[k]; t = f.format(v); return t if a <= v <= b else f"**{t}**"
print("| loop | claro | sat | tonos | borde | ancho | change in 0.5 s, two stills | the same over the encoded loop (median, max) | loop's end against the biggest 0.1 s step |")
print("|---|---|---|---|---|---|---|---|---|")
print("| *reference* | 7–18 | 45–63 | 6–9 | 3.2–4.8 | 4.0–6.2 | 18–27 | 18–27 | |")
for n, k in enumerate(fila, 11):
    f, z = fila[k], lazo[k]
    print(f"| {n} {k} | {m(f['claro'], 'claro')} | {m(f['sat'], 'sat')} | {m(f['tonos'], 'tonos')} | {m(f['borde'], 'borde', '{:.2f}')} | {m(f['ancho'], 'ancho', '{:.1f}')} | {m(par[k], 'mov', '{:.1f}')} | {m(z[0], 'mov', '{:.1f}')}, {z[1]:.1f} | {z[4]:.1f} against {z[3]:.1f}: {'closes' if z[5] == 'cierra' else 'JUMPS'} |")
