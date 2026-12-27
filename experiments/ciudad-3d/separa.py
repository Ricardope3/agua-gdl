"""Dos calles que llegan juntas a un cruce, o salen juntas de él (un enlace que se incorpora a su avenida), pueden traer sus carriles de orilla a menos de lo que mide un coche de ancho: dos coches lado a lado se rozan, ninguno da el paso y ahí se hace una fila que no se mueve.
separa() corre de lado la de menos importancia, sólo el tramo que le estorba a la otra, sin sacarla de su asfalto ni pegarla a una tercera. La usa trafico.py."""
import numpy as np
CABE, LUGAR, LARGO = .85, 2.3, 60.   # entre centros de carril: un camión de 2.5 y un coche de 1.9, con 10 cm; hasta dónde se mira, desde la raya

def muestras(p, paso=2.):
    c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.linspace(0, c[-1], max(3, int(c[-1] / paso) + 2)); q = np.c_[np.interp(s, c, p[:, 0]), np.interp(s, c, p[:, 1])]; e = np.gradient(q, axis=0); e /= np.maximum(np.hypot(*e.T), 1e-6)[:, None]
    return s, q, e

def pares(T, PT, B, R):
    """Cada par de calles con punta en el mismo cruce cuyos carriles corren a menos de LUGAR: (falta, cruce, i, de cuál lado de i queda la otra, j, muestras de i, lo que falta en cada una)."""
    r, M = [], {}
    for c, br in B.items():
        v = [(i, k) for i, k in br if T[i].cl > 6]
        if len(v) < 2: continue
        for i, k in v:
            if i not in M: M[i] = muestras(PT[i])
            s, q, e = M[i]; u = s if k == 0 else s[-1] - s; a = (u >= R[i, k] - .5) & (u < R[i, k] + LARGO) & (s[-1] - u >= R.get((i, 1 - k), 0) - .5)   # de raya a raya: adentro del cruce sí se juntan
            if not a.any(): continue
            for j, h in v:
                if j == i or T[j].niv != T[i].niv: continue
                if j not in M: M[j] = muestras(PT[j])
                s2, q2, e2 = M[j]; w = s2 if h == 0 else s2[-1] - s2; z = np.flatnonzero((w >= R[j, h] - .5) & (w < R[j, h] + LARGO) & (s2[-1] - w >= R.get((j, 1 - h), 0) - .5))
                if not len(z): continue
                D = q2[z][None] - q[a][:, None]; m = np.hypot(D[..., 0], D[..., 1]).argmin(1); d = D[np.arange(len(m)), m]; ea, eb = e[a], e2[z][m]
                lado = ea[:, 0] * d[:, 1] - ea[:, 1] * d[:, 0]; al = abs((ea * d).sum(1)); medio = lambda t: (t.f + t.b - 1) / 2 * t.par
                falta = np.where((abs((ea * eb).sum(1)) > .94) & (al < 1.6), LUGAR - (abs(lado) - medio(T[i]) - medio(T[j])), 0).clip(0)
                if falta.max() > .02: F = np.zeros(len(s)); F[a] = falta; r.append((float(falta.max()), c, i, k, float(np.sign(lado[falta.argmax()])), j, F))
    return r + sueltas(T, PT, B, R)

def pisos(T, B):
    """Por qué pisos va cada calle en un punto a s metros de su inicio, si mide l: el suyo y, a LARGO metros o menos de donde se vuelve otra (la rampa que entra al túnel, el puente que baja), también el de ella."""
    otro = {}
    for br in B.values():
        if len(br) == 2:
            (i, k), (j, h) = br; otro[i, k], otro[j, h] = T[j].niv, T[i].niv
    def va(i, s, l): n = T[i].niv; p, q = np.where(s < LARGO, otro.get((i, 0), n), n), np.where(l - s < LARGO, otro.get((i, 1), n), n); return np.minimum(np.minimum(p, q), n), np.maximum(np.maximum(p, q), n)
    return va

def sueltas(T, PT, B, R):
    """Lo mismo, para las calles que corren juntas sin compartir cruce: un enlace que ya se acerca a la avenida y todavía no llega a ella."""
    from scipy.spatial import cKDTree
    punta, n, M, va = {}, [], {}, pisos(T, B)
    for c, br in B.items():
        for i, _ in br: punta.setdefault(i, set()).add(c)
    for i, t in enumerate(T):
        if t.cl > 6: s, q, e = M[i] = muestras(PT[i]); x = np.flatnonzero((s >= R.get((i, 0), 0) - .5) & (s[-1] - s >= R.get((i, 1), 0) - .5)); n.append((np.full(len(x), i), x, q[x], e[x], *(p[x] for p in va(i, s, s[-1]))))
    I, X, Q, E, bajo, alto = map(np.concatenate, zip(*n)); P = cKDTree(Q).query_pairs(11, output_type='ndarray'); P = P[I[P[:, 0]] != I[P[:, 1]]]
    medio = np.array([(t.f + t.b - 1) / 2 * t.par for t in T]); a, b = np.r_[P, P[:, ::-1]].T; d = Q[b] - Q[a]; lado = E[a][:, 0] * d[:, 1] - E[a][:, 1] * d[:, 0]
    falta = LUGAR - (abs(lado) - medio[I[a]] - medio[I[b]]); r = {}
    for x in np.flatnonzero((falta > .02) & (bajo[a] <= alto[b]) & (bajo[b] <= alto[a]) & (abs((E[a] * d).sum(1)) < 1.6) & (abs((E[a] * E[b]).sum(1)) > .94)):
        i, j = int(I[a[x]]), int(I[b[x]])
        if punta.get(i, set()) & punta.get(j, set()): continue
        w = r.setdefault((i, j), [0., 0., np.zeros(len(M[i][0]))]); y = X[a[x]]; w[2][y] = max(w[2][y], falta[x])
        if falta[x] > w[0]: w[:2] = float(falta[x]), float(np.sign(lado[x]))
    return [(f, (min(i, j), max(i, j)), i, 0, g, j, F) for (i, j), (f, g, F) in r.items()]

def muros(T, PT, orillas):
    """Las calles a nivel cuyo carril de orilla roza el muro de una rampa o de una zanja que va a su lado: {calle: (lo que le falta hacia la izquierda en cada muestra, hacia la derecha)}. orillas: x, y, x, y en decímetros, con lo de afuera a la derecha."""
    from scipy.spatial import cKDTree
    if not len(orillas): return {}
    o = np.array(orillas) / 10.; m = (o[:, :2] + o[:, 2:]) / 2; d = o[:, 2:] - o[:, :2]; l = np.maximum(np.hypot(*d.T), 1e-6); n = np.c_[d[:, 1], -d[:, 0]] / l[:, None]; ar = cKDTree(m); lejos = l.max() / 2 + 9; r = {}
    for i, t in enumerate(T):
        if t.niv or not ar.query_ball_point(PT[i], lejos + 30, return_length=True).any(): continue
        s, q, e = muestras(PT[i]); N = np.c_[-e[:, 1], e[:, 0]]; w = [np.zeros(len(s)), np.zeros(len(s))]; pide = (t.f + t.b - 1) / 2 * (t.par if t.cl > 6 else 2.35) + CABE
        for x, v in enumerate(ar.query_ball_point(q, lejos)):
            if not v: continue
            v = np.array(v); D = q[x] - m[v]; a = (D * n[v]).sum(1); k = (abs(n[v] @ N[x]) > .94) & (a > .3) & (abs((D * d[v]).sum(1) / l[v]) < l[v] / 2 + 1)
            for j in v[k]: y = pide - float((q[x] - m[j]) @ n[j]); g = int(n[j] @ N[x] < 0); w[g][x] = max(w[g][x], y)
        if max(w[0].max(), w[1].max()) > .25: r[i] = w
    return r

def separa(T, PT, B, R, medio, di=print, orillas=()):
    """Cambia PT aquí mismo (el trazo de cada calle, no los puntos de los cruces) y devuelve las calles que se corrieron y cuánto."""
    from scipy.spatial import cKDTree
    peor = lambda l: {f'{x:.1f}': len({q[1] for q in l if q[0] > x}) for x in (.02, .3, .5, 1, 2)}; quedan = pares(T, PT, B, R); di('lugares con carriles demasiado juntos (cruces, y pares de calles que no comparten uno), por cuántos metros:', peor(quedan)); hoy, ancho = {}, lambda t: (t.f + t.b - 1) / 2 * (t.par if t.cl > 6 else 2.35)
    manda = lambda i: (not T[i].lig, T[i].cl, T[i].f + T[i].b, -i)
    G = [muestras(p, 3.)[1:] for p in PT]; I = np.repeat(np.arange(len(PT)), [len(m[0]) for m in G]); va = pisos(T, B); bajo, alto = (np.concatenate(z) for z in zip(*(va(i, np.linspace(0, c[-1], len(m[0])), c[-1]) for i, (m, c) in enumerate(zip(G, (muestras(p, 3.)[0] for p in PT))))))
    for vuelta in range(4):
        mueve = {}   # calle: lo que le falta en cada muestra hacia la izquierda y hacia la derecha de su trazo
        for falta, c, i, k, lado, j, F in quedan:
            if (manda(i) < manda(j)) == (vuelta % 3 != 2): w = mueve.setdefault(i, [np.zeros(len(F)), np.zeros(len(F))]); a = int(lado > 0); w[a] = np.maximum(w[a], F)   # la otra queda a la izquierda: se corre a la derecha
        junto = muros(T, PT, orillas); di('  calles pegadas al muro de una rampa o una zanja', len(junto), 'la que más', round(max((float(max(a.max(), b.max())) for a, b in junto.values()), default=0), 2), 'm')
        for i, F in junto.items(): w = mueve.setdefault(i, [np.zeros(len(F[0])), np.zeros(len(F[0]))]); w[0] = np.maximum(w[0], F[0]); w[1] = np.maximum(w[1], F[1])
        if not mueve: break
        Q, E = np.concatenate([m[0] for m in G]), np.concatenate([m[1] for m in G]); ar = cKDTree(Q)
        for i, (izq, der) in mueve.items():
            t = T[i]; s, q, e = muestras(PT[i]); N = np.c_[-e[:, 1], e[:, 0]]; v = der * -1. if der.max() >= izq.max() else izq; g = np.sign(v[abs(v).argmax()]); v = abs(v); u = s / s[-1]; h0 = np.interp(u, *hoy[i]) if i in hoy else np.zeros(len(s)); tope = max(0, medio[t.cl] - ancho(t) - 1.25)
            # todo el tramo se corre parejo, y entra y sale en unos 25 metros
            z = abs(s[:, None] - s[None]); v = (v[None] - np.maximum(0, z - 8) * .06).max(1).clip(0); v = np.minimum(v, tope - g * h0).clip(0)   # sin salirse del asfalto
            bj, at = va(i, s, s[-1])
            for x, l in enumerate(ar.query_ball_point(q, 14)):   # sin pegarse a la calle del otro lado; la que va por otro piso no estorba
                l = np.array(l); l = l[(I[l] != i) & (bajo[l] <= at[x]) & (alto[l] >= bj[x])]; D = Q[l] - q[x]; y = (D @ N[x]) * g; ok = (abs(D @ e[x]) < 2.2) & (y > .3) & (abs(E[l] @ e[x]) > .9)
                if ok.any(): l, y = l[ok], y[ok]; v[x] = min(v[x], max(0, (y - np.array([ancho(T[j]) for j in I[l]])).min() - ancho(t) - LUGAR))
            v = (v[None] + z * .06).min(1); w = np.exp(-(z / 5) ** 2); v = (w * v).sum(1) / w.sum(1)
            if v.max() < .03: continue
            hoy[i] = (u, h0 + g * v); PT[i] = q + N * (g * v)[:, None]; m = len(G[i][0]); x = np.linspace(0, s[-1], m); G[i] = np.c_[np.interp(x, s, PT[i][:, 0]), np.interp(x, s, PT[i][:, 1])], G[i][1]
        quedan = pares(T, PT, B, R); di('  vuelta', vuelta, 'se corren', len(mueve), 'y quedan', peor(quedan))
        if not quedan and not muros(T, PT, orillas): break
    return {i: h for i, (u, h) in hoy.items()}, quedan
