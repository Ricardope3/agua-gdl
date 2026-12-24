"""Pone las avenidas de OpenStreetMap sobre la calle que pinta el visor: él dibuja las de Overture y las nuestras son una copia más nueva; donde una avenida cambió de trazo (el Periférico, casi 6 metros) los coches iban por el pasto.
La usan trafico.py (la red de los coches) y vida.py (los recorridos). P: los puntos, en metros de la escena, que se corren aquí mismo. T: los tramos, cada uno con n (sus puntos en P), cl (clase del visor), niv, ring y uno.
Con sentido=True una calle de un solo sentido busca nada más líneas pintadas que van para su lado: la de junto, al revés, no le sirve aunque esté más cerca. Donde a 9.5 metros no hay ninguna, la busca hasta 14, y ésa tiene que ser de su misma clase y seguir el corrimiento de la muestra de junto; si tampoco, se queda donde está y sale en la lista."""
import collections, functools, subprocess, tempfile
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
AQUI = Path(__file__).resolve().parent

@functools.lru_cache
def pintadas():   # las líneas que pinta el visor: de dónde a dónde y su clase, su rumbo y su largo
    tmp = Path(tempfile.mkdtemp()) / 'trazos.f32'; subprocess.run(['node', str(AQUI / 'trazos.mjs'), str(tmp)], check=True); g = np.fromfile(tmp, '<f4').reshape(-1, 5); tmp.unlink(); tmp.parent.rmdir()
    d = g[:, 2:4] - g[:, :2]; l = np.hypot(*d.T); k = l > .3; return g[k], d[k], l[k]

def corre_al_eje(P, T, di=print, sentido=False):
    largo = lambda n: float(np.hypot(*np.diff(P[n], axis=0).T).sum())
    g, d, l = pintadas(); m = np.ceil(l / 3).astype(int) + 1; j = np.repeat(np.arange(len(g)), m); u = np.concatenate([np.linspace(0, 1, q) for q in m])
    Q, R, K = g[j, :2] + d[j] * u[:, None], (d / l[:, None])[j], g[j, 4].astype(int); ar = cKDTree(Q); mueve, fijos, km, sin, quieta = collections.defaultdict(list), set(), 0., [], collections.defaultdict(list)
    def cuanto(t, q, e, N, solo, alcance=9.5):   # a cuántos metros de cada muestra queda la línea pintada
        o = np.full(len(q), np.nan)
        for i, v in enumerate(ar.query_ball_point(q, alcance)):
            v = np.array(v, int); v = v[(R[v] @ e[i] if solo else abs(R[v] @ e[i])) > .97] if len(v) else v; w = v[K[v] == t.cl] if len(v) else v; v = w if len(w) or alcance > 9.5 else v
            if len(v): r = (Q[v] - q[i]) @ N[i]; z = abs((Q[v] - q[i]) @ e[i]) < 2.5; r = r[z]; o[i] = r[abs(r).argmin()] if len(r) else np.nan
        ok = ~np.isnan(o); return o, ok, ok.mean() >= .7 and np.median(abs(o[ok])) >= .6
    for t in T:
        if t.niv: fijos.update(t.n)
    for t in T:
        if t.cl < 7 or t.niv or t.ring or largo(t.n) < 40: continue
        p = P[t.n]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.linspace(0, c[-1], int(c[-1] / 8) + 2); q = np.c_[np.interp(s, c, p[:, 0]), np.interp(s, c, p[:, 1])]; e = np.gradient(q, axis=0); e /= np.maximum(np.hypot(*e.T), 1e-6)[:, None]; N = np.c_[-e[:, 1], e[:, 0]]
        o, ok, va = cuanto(t, q, e, N, sentido and t.uno); cerca = ok
        if sentido and t.uno:
            if not ok.all():   # lo de más lejos vale si sigue el corrimiento de la muestra de junto, o si la calle entera quedó lejos
                f = cuanto(t, q, e, N, True, 14.)[0]
                if cerca.any():
                    for r in (range(1, len(o)), range(len(o) - 2, -1, -1)):
                        for i in r:
                            a = o[i - 1 if r.step > 0 else i + 1]
                            if np.isnan(o[i]) and abs(f[i] - a) < 1.5: o[i] = f[i]
                else: o = f
                ok = ~np.isnan(o); va = ok.mean() >= .7 and np.median(abs(o[ok])) >= .6
            if ok.mean() < .7: sin.append((t, round(c[-1]), np.round(q[len(q) // 2]).astype(int).tolist()))
        if not va and not (sentido and ok.mean() >= .7): continue
        km += c[-1] / 1000 * va
        for n, h in zip(t.n, c):
            z = ok & (abs(s - h) < 34); i = abs(s - h).argmin()
            if z.any(): (mueve if va else quieta)[n].append((N[i], np.median(o[z]), bool((z & cerca).any())))
    def junta(n, v):   # en un cruce manda la que halló su línea cerca; con sentido, el punto queda donde se cruzan las dos líneas, y no a medio camino
        if not sentido: return np.mean([a * b for a, b, _ in v], axis=0)
        v = v + quieta[n]; v = [q for q in v if q[2]] or v; return np.linalg.lstsq(np.array([q[0] for q in v]), np.array([q[1] for q in v]), rcond=.35)[0]
    D = {n: junta(n, v) for n, v in mueve.items() if n not in fijos}
    for t in T:   # las que llegan a una movida la siguen, menos cada vez, en 40 metros
        c = np.r_[0, np.cumsum(np.hypot(*np.diff(P[t.n], axis=0).T))]
        for n, h in zip(t.n[1:-1], c[1:-1]):
            if n in mueve or n in fijos: continue
            f = [(D[m], 1 - x / 40) for m, x in ((t.n[0], h), (t.n[-1], c[-1] - h)) if m in mueve and m in D and x < 40]; v = sum((a * w for a, w in f), np.zeros(2))
            if sentido and len(f) > 1: v = v / max(1, f[0][1] + f[1][1])   # entre dos movidas pegadas, sin pasarse de lo que se movieron
            if v.any(): D[n] = v
    for n, v in D.items(): P[n] += v
    di('al eje pintado', round(km, 1), 'km,', len(D), 'puntos, el que más', round(max(np.hypot(*v) for v in D.values()), 1), 'm')
    return D, sin

def corre_lo_que_estorba(P, T, di=print, gana=3.):
    """Como corre_al_eje, y además pone en su carril la calle de un solo sentido que quedó sobre la de junto: sólo si con eso gana tres metros en promedio, con las que llegan a ella, y sin que ninguna quede peor que antes. Lo demás no se mueve."""
    P0 = P.copy(); corre_al_eje(P, T, di); hoy = P.copy(); P[:] = P0; corre_al_eje(P, T, di, True); nue = P.copy(); P[:] = hoy; mv = np.hypot(*(nue - hoy).T); g, d, l = pintadas()
    m = np.ceil(l).astype(int) + 1; j = np.repeat(np.arange(len(g)), m); Q = g[j, :2] + d[j] * np.concatenate([np.linspace(0, 1, q) for q in m])[:, None]; R = (d / l[:, None])[j]; ar = cKDTree(Q)
    def lejos(t, X):   # de cada muestra a la línea pintada que va para su lado
        p = X[t.n]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.linspace(0, c[-1], int(c[-1] / 6) + 2); q = np.c_[np.interp(s, c, p[:, 0]), np.interp(s, c, p[:, 1])]; e = np.gradient(q, axis=0); e /= np.maximum(np.hypot(*e.T), 1e-6)[:, None]; o = np.full(len(q), 25.)
        for i, v in enumerate(ar.query_ball_point(q, 25)):
            v = np.array(v, int); c = R[v] @ e[i] if len(v) else v; v = v[(c if t.uno else abs(c)) > .9]
            if len(v): o[i] = np.hypot(*(Q[v] - q[i]).T).min()
        return o
    de = collections.defaultdict(list)
    for i, t in enumerate(T):
        if mv[t.n].max() > .02:
            for n in t.n: de[n].append(i)
    todas = {i for l in de.values() for i in l}; grupo = {i for i in todas if T[i].cl > 6 and mv[T[i].n].max() > 2 and len(lejos(T[i], hoy)) > 8 and lejos(T[i], nue).mean() < lejos(T[i], hoy).mean() - gana}; primeras = len(grupo); fila = list(grupo); veto = set()
    while fila:
        for n in T[fila.pop()].n:
            for i in de[n] if mv[n] > .5 else ():
                if i not in grupo: grupo.add(i); fila.append(i)
    while True:
        P[:] = hoy
        for i in grupo - veto: P[T[i].n] = nue[T[i].n]
        for i in veto: P[T[i].n] = hoy[T[i].n]
        mal = set()
        for i in {i for k in grupo for n in T[k].n for i in de[n]} - veto:
            if T[i].cl > 6 and np.hypot(*(P[T[i].n] - hoy[T[i].n]).T).max() > .05: x, y = lejos(T[i], hoy), lejos(T[i], P); mal |= {i} if y.mean() > x.mean() + .05 or y.max() > x.max() + .5 else set()
        if not mal: break
        veto |= mal
    r = [i for i in todas if np.hypot(*(P[T[i].n] - hoy[T[i].n]).T).max() > .05]; di('a su carril', primeras, 'calles y', len(r) - primeras, 'que llegan a ellas; se quedaron', len(veto))
    return [(T[i], hoy[T[i].n]) for i in r]
