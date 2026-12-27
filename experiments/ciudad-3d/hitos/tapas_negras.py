"""Las tapas negras de los monumentos, corregidas en la malla publicada sin volver a hornear.
  blender -b --factory-startup -P tapas_negras.py -- NOMBRE...   apunta en tapas_negras.json qué tapas de barridos y frontones de ese modelo alcanza a ver alguien
  python3 tapas_negras.py [NOMBRE...]                            (sin Blender; con el sips de la Mac) les cambia la textura en web/hitos y pone la versión nueva en hitos.json; pasarlo otra vez no cambia nada
kit.barrido y kit.fronton cerraban las puntas mirando hacia adentro: al hornear no les llegó luz y se veían como huecos. kit.py ya las cierra bien, para la próxima vez que se hornee.
Cada tapa que salió negra toma el pedazo de textura de la cara más cercana que mira hacia su mismo lado y es del color de su moldura, de día y de noche. No se mueve ningún punto."""
import gzip, hashlib, json, struct, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
np.seterr(all='ignore'); AQUI = Path(__file__).resolve().parent; W = AQUI.parents[2] / 'web/hitos'; LISTA = AQUI / 'tapas_negras.json'; TIPOS = ('<i2',) * 3 + ('<u2',) * 2 + ('<i2',) * 2 + ('u1',); NEGRO = 30
SUELTAS = {'tonala': [[9000, -9400, -400, 12400, -8450, 2000, -250, -968, 0], [9780, -6420, -400, 13180, -5450, 2000, 250, 968, 0]]   # la escalera del kiosco: sus costados, volteados igual que las tapas,
    + [[8950, -9400, 150 + 170 * i, 13300, -5450, 220 + 170 * i, 0, 0, 1000] for i in range(10)]}   # y lo de encima de cada escalón, a 5 mm de su huella: al redondear a centímetros se asomaba

def apunta(nom):
    sys.path.insert(0, str(AQUI)); sys.dont_write_bytecode = True; import importlib, kit; from mathutils import Vector; from mathutils.bvhtree import BVHTree
    plano = kit.Hito.plano; suyas = set()
    def espia(s, *a, **k):
        n = len(s.F); r = plano(s, *a, **k); q = sys._getframe(1).f_code.co_name
        if q in ('barrido', 'moldura') or q == 'fronton' and len(a[0]) != 3: suyas.update(tuple(map(int, f)) for f in s.F[n:])
        return r
    kit.Hito.plano = espia; h = kit.Hito(); importlib.import_module(nom).modela(h); kit.Hito.plano = plano; P = np.array(h.P, float); F = [tuple(map(int, f)) for f in h.F]; T = BVHTree.FromPolygons(P.tolist(), [(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); azar = np.random.default_rng(1); R = []
    for f in F:
        if f not in suyas: continue
        p = P[list(f)]; n = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); l = np.linalg.norm(n)
        if l < 2e-3: continue
        n /= l; c = p.mean(0); D = azar.normal(size=(40, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D[D @ n < 0] *= -1
        if not any(sum(T.ray_cast(Vector(o + n * .006), Vector(d), 12.)[0] is None for d in D) > 3 for o in [c, *(c + (p[::max(1, len(p) // 8)] - c) * .85)]): continue   # se ve si de alguno de sus puntos sale libre una de cada diez miradas
        R.append([*map(int, np.round(np.r_[p.min(0), p.max(0)] * 1000)), *map(int, np.round(n * 1000))])
    j = json.loads(LISTA.read_text()) if LISTA.exists() else {}; j[nom] = R; LISTA.write_text('{\n' + ',\n'.join(f'"{k}":{json.dumps(j[k], separators=(",", ":"))}' for k in sorted(j)) + '\n}\n'); print(nom, len(suyas), 'tapas,', len(R), 'a la vista')

def imagen(f):
    with tempfile.TemporaryDirectory() as d:
        g = Path(d) / 'a.bmp'; subprocess.run(['sips', '-s', 'format', 'bmp', str(f), '--out', str(g)], check=True, capture_output=True); b = g.read_bytes()
    o, w, h, k = struct.unpack_from('<I', b, 10)[0], *struct.unpack_from('<ii', b, 18), b[28] // 8; r = (w * k + 3) // 4 * 4; a = np.frombuffer(b, np.uint8, r * abs(h), o).reshape(abs(h), r)[:, :w * k].reshape(abs(h), w, k)[..., :3]; return a if h > 0 else a[::-1]   # el renglón 0 es el de abajo, como v
def corrige(f, A, AN, E, lista):
    nom = f.name.split('.')[0].replace('-m', ''); fijas = len(lista); lista = lista + SUELTAS.get(nom, [])
    b = gzip.decompress(f.read_bytes()); nv, ni = struct.unpack_from('<II', b); o = 8; C = []
    for t in TIPOS + ('<i4',): a = np.frombuffer(b, t, ni if t == '<i4' else nv, o); o += a.nbytes; C.append(np.cumsum(a.astype(np.int64)).astype(t))
    assert o == len(b); I = C.pop().reshape(-1, 3); P = np.stack(C[:3], 1) * .01; U = np.stack(C[3:5], 1).astype(float); T = P[I]; lo, hi = T.min(1), T.max(1); n3 = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a3 = np.linalg.norm(n3, axis=1); m3 = n3 / np.maximum(a3, 1e-12)[:, None]; alto, ancho = A.shape[:2]
    color = lambda u, A=A: A[np.clip(u[..., 1] / 65535 * alto, 0, alto - 1).astype(int), np.clip(u[..., 0] / 65535 * ancho, 0, ancho - 1).astype(int)].astype(float)
    dentro = np.array([(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)]); luz = color(np.einsum('kq,tqc->tkc', dentro, U[I])); negra = (luz.mean(2) < NEGRO).all(1); luz = luz.mean(1);   # negra de lado a lado: una cara sombreada no lo es
    luzn = color(np.einsum('kq,tqc->tkc', dentro, U[I]), AN).mean(1); K = {}
    for i, p in enumerate(np.stack(C[:3], 1).tolist()): K.setdefault(tuple(p), []).append(i)
    toca = [[] for _ in range(nv)]; [toca[v].append(t) for t, q in enumerate(I.tolist()) for v in q]; esta = np.zeros(len(I), bool); L = []
    for nq, q in enumerate(lista):
        q = np.array(q, float) / 1000; n = q[6:]; k = np.where((lo >= q[:3] / E - .017).all(1) & (hi <= q[3:6] / E + .017).all(1) & (np.abs(m3 @ n) > .95) & (a3 > 1e-4) & negra & ~esta)[0]
        if len(k): esta[k] = True; L.append((k, n, nq >= fijas))
    N, M = U.copy(), I.copy(); X = [[] for _ in C]; hechas = sin = 0; peor = []
    for k, n, suelta in L:
        V = np.unique(I[k]); p = P[V]; c = p.mean(0); d = {t for v in V for w in K[tuple(int(C[i][v]) for i in range(3))] for t in toca[w]} - set(k.tolist()); d0 = [t for t in d if not esta[t]]; d = np.array([t for t in d if not esta[t] and luz[t].mean() >= NEGRO], int)
        ref = np.average(luz[d], axis=0, weights=a3[d] + 1e-9) if len(d) else None; mejor = None; junto = {tuple(int(C[i][v]) for i in range(3)) for v in V}
        rn = np.array([(np.eye(3) * .7 + .1)[i] @ U[I[t]] for t in d0 for i in range(3) if tuple(int(C[x][I[t, i]]) for x in range(3)) in junto]).reshape(-1, 2); rn = rn[color(rn).mean(1) >= NEGRO]
        if suelta or not len(rn): r = np.linalg.norm(np.clip(c, lo, hi) - c, axis=1); r[esta | (luz.mean(1) < NEGRO) | (suelta & (m3 @ n < .9))] = 1e9; rn = np.einsum('q,tqc->tc', np.ones(3) / 3, U[I[np.argsort(r)[:12]]])
        rn = np.percentile(color(rn, AN), (20, 50, 60), axis=0)   # la noche de lo que cierra, junto a la tapa
        for tol in (.96, .8, .5, 0):   # la que mira igual; si no hay, la que mira parecido; al final, la vecina misma
            g = d[a3[d] > 1e-4] if not tol else np.where((m3 @ n > tol) & (a3 > .02) & ~esta & (luz.mean(1) >= NEGRO))[0]
            if not len(g): continue
            r = np.linalg.norm(np.clip(c, lo[g], hi[g]) - c, axis=1); pre = r / 4 + (np.abs(luz[g] - ref).mean(1) / 9 if ref is not None else 0) + (np.abs(luzn[g] - np.clip(luzn[g], rn[0], rn[2])).mean(1) / 7); g = g[np.unique(np.r_[np.argsort(r)[:60], np.argsort(pre)[:150]])]
            for t in g:
                q = T[t]; m = m3[t]; e = q[1] - q[0]; e = e / np.linalg.norm(e); B = np.c_[e, np.cross(m, e)]; b2 = np.linalg.inv(np.c_[(q[1:] - q[0]) @ B].T); y = (p - c) @ B; g1 = y @ b2.T; gl = np.c_[-g1.sum(1), g1]; mk = np.maximum((-gl).max(0), 0) + 1e-9; s = min(1, .86 / mk.sum())   # cuánto cabe de la tapa en ese triángulo
                quiere = np.r_[0, (c - q[0]) @ B @ b2.T]; quiere[0] = 1 - quiere[1:].sum(); piso = s * mk + (1 - s * mk.sum()) * .1; libre = 1 - piso.sum(); w = np.maximum(quiere - piso, 0); l0 = piso + libre * (w / w.sum() if w.sum() > 0 else np.ones(3) / 3); u = (l0 + s * gl) @ U[I[t]]
                uu = np.r_[u, [l0 @ U[I[t]]], (u + np.roll(u, 1, 0)) / 2, (u + l0 @ U[I[t]]) / 2]; z = color(uu); r = np.linalg.norm(l0 @ q - c)
                if z.mean(1).min() < NEGRO * 1.5: continue
                zn = color(uu, AN); osc = (np.abs(zn.mean(0) - np.clip(zn.mean(0), rn[0], rn[2])).mean() + .3 * np.abs(zn.mean(0) - rn[1]).mean() + max(0, zn.mean(1).max() - rn[2].mean() * 1.2) * .7) / 4
                nota = osc + 1.5 * (not tol) + r / 4 + (np.abs(z.mean(0) - ref).mean() / 9 if ref is not None else 0) + (1 - s) * 2 + z.std(0).mean() / 25
                if mejor is None or nota < mejor[0]: mejor = nota, u, s, r
            if mejor and mejor[0] < 3: break
        if mejor is None: sin += 1; continue
        ajeno = np.array([any(t not in k for t in toca[v]) for v in V]); j = {}
        for v, u, x in zip(V, mejor[1], ajeno):
            if x:
                j[v] = nv + len(X[0]); [Y.append(int(q[v])) for Y, q in zip(X, C)]; X[3][-1], X[4][-1] = np.round(u)
            else: N[v] = np.round(u)
        for v, w in j.items(): M[k] = np.where(I[k] == v, w, M[k])
        hechas += 1; peor.append(mejor[0])
    print(' ', f.name, len(L), 'tapas negras,', hechas, 'vestidas,', sin, 'sin de dónde,', len(X[0]), 'vértices nuevos, nota', np.round(np.percentile(peor, (50, 90, 100)), 1).tolist() if peor else '')
    if not hechas: return nv
    C[3], C[4] = N[:, 0], N[:, 1]; C = [np.r_[q, np.array(x, q.dtype)] if len(x) else q for q, x in zip(C, X)]; d = lambda c, t: np.diff(c.astype(np.int64), prepend=0).astype(t).tobytes()
    f.write_bytes(gzip.compress(struct.pack('<II', len(C[0]), M.size) + b''.join(d(c, t) for c, t in zip(C, TIPOS)) + d(M.ravel(), '<i4'), 9, mtime=0)); return len(C[0])

if '--' in sys.argv: [apunta(n) for n in sys.argv[sys.argv.index('--') + 1:]]
elif __name__ == '__main__':
    j = json.load(open(W / 'hitos.json')); lista = json.loads(LISTA.read_text())
    for n in sys.argv[1:] or lista:
        print(n); A, AN = (imagen(W / f'{n}-{k}2.webp') for k in 'dn'); E = {'andador': .5, 'parian': .5}.get(n, 1); m = W / f'{n}-m.gz'
        while True:   # la segunda vuelta ya casi nunca encuentra; hasta que no cambie nada
            v = j['hitos'][n]['v']; m.exists() and corrige(m, A, AN, E, lista[n]); j['hitos'][n]['v'] = corrige(W / f'{n}.gz', A, AN, E, lista[n])
            if j['hitos'][n]['v'] == v: break
    j['version'] = hashlib.sha1(b''.join(f.read_bytes() for f in sorted(W.iterdir()) if f.name != 'hitos.json')).hexdigest()[:8]; json.dump(j, open(W / 'hitos.json', 'w'), separators=(',', ':'))
