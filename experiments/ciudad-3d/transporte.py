"""Hornea web/capas-3d/: el horario oficial (GTFS de SETRAN) para que /guadalajara-3d mueva cada camión y cada tren.
python3 -I transporte.py CARPETA_GTFS SALIDA"""
import bisect, collections as c, csv, datetime, gzip, hashlib, json, math, os, re, sys

G, SALIDA = sys.argv[1:3]
OX, OY = 672000, 2286500
AMG = {"BUS", "ME", "ST", "MM", "MMP", "MMA", "MT"}  # las demás agencias son de Vallarta, Tepatitlán, Lagos y Zapotlanejo
TIPOS = {"habil": datetime.date(2027, 1, 13), "sabado": datetime.date(2027, 1, 16), "domingo": datetime.date(2027, 1, 17)}  # un día normal de cada tipo
CORTA, JUNTA = 4 * 3600, 25  # el día de servicio empieza a las 4; una parada se omite si quitarla mueve el camión menos de 25 m
# clave, nombre, grupo, color, vagones, largo de cada uno (m), ancho. Los colores parten de los del archivo, aclarados donde se confundían
SISTEMAS = [
    ("tren1", "Línea 1", "Mi Tren", "#b3202f", 2, 29, 2.65), ("tren2", "Línea 2", "Mi Tren", "#00936a", 2, 29, 2.65), ("tren3", "Línea 3", "Mi Tren", "#e0218a", 3, 21, 2.7), ("tren4", "Línea 4", "Mi Tren", "#f08312", 2, 29, 2.65),
    ("calzada", "Mi Macro Calzada", "Mi Macro", "#12a5a8", 2, 8.8, 2.55), ("periferico", "Mi Macro Periférico", "Mi Macro", "#7a35d6", 2, 8.8, 2.55), ("aeropuerto", "Mi Macro Aeropuerto", "Mi Macro", "#2f7fe0", 1, 12, 2.55),
    ("alcalzada", "Alimentadoras de Calzada", "Mi Macro", "#8fd14a", 1, 10.5, 2.5), ("coperiferico", "Complementarias de Periférico", "Mi Macro", "#a995ea", 1, 12, 2.5), ("alperiferico", "Alimentadoras de Periférico", "Mi Macro", "#c255c9", 1, 10.5, 2.5),
    ("sitren", "SiTren", "SiTren", "#ff7d5c", 1, 12, 2.55), ("alinea4", "Alimentadoras de la Línea 4", "SiTren", "#ffb066", 1, 10.5, 2.5),
    ("rutast", "Rutas T", "Mi Transporte", "#e8302a", 1, 11.5, 2.55), ("rutasc", "Rutas C, T-C y LM", "Mi Transporte", "#4c9a2b", 1, 10.5, 2.5), ("electrico", "Ruta eléctrica C98", "Mi Transporte", "#d9c21e", 1, 10.5, 2.5)]
lee = lambda n: csv.DictReader(open(f"{G}/{n}.txt", encoding="utf-8-sig"))
seg = lambda h: int(h[:-6]) * 3600 + int(h[-5:-3]) * 60 + int(h[-2:])

def sistema(r):
    i, a = r["route_id"], r["agency_id"]
    if a == "MT": return "tren" + re.fullmatch(r"MT_L([1-4])", i)[1]
    if a == "ME": return "electrico"
    if a == "MMA": return "aeropuerto"
    if a == "ST": return "alinea4" if i.startswith("L4-A") else "sitren"
    if a in ("MM", "MMP"): return {"MC-L": "calzada", "MC-A": "alcalzada", "MP-T": "periferico", "MP-C": "coperiferico", "MP-A": "alperiferico"}[i[:4]]
    if a == "BUS": return "rutast" if re.match(r"T\d", i) and "-C" not in i else "rutasc"

def letrero(r):
    """El código que se pinta en el camión y, si el archivo la da, la variante."""
    i, corto, largo = r["route_id"].strip(), r["route_short_name"].strip(), r["route_long_name"].strip()
    if r["agency_id"] == "MT": return "Línea " + i[-1], ""
    if i in ("MC-L1E", "MC-L1P"): return "MC " + largo, "Expreso" if i[-1] == "E" else "Parador"
    if r["agency_id"] == "MMA": return "Aerop. " + corto, ""
    if i.startswith("MP-T"): return i, ""
    # hay nombres cortos cortados a seis letras (T13CC3): el código completo está en el identificador
    if re.fullmatch(r"T\d\d[A-C]?C\d\d?|T\d\d[A-C]C\d|T\d\d[A-C]L\d", corto) and "-" not in corto: return i.split(" ")[0], largo
    if not corto:
        m = re.fullmatch(r"([A-Z]+\d+[A-Z]?(?:-[A-Z]?\d+)*)(?:[ -]+(.+))?", largo); return m[1], (m[2] or "").strip("()")
    m = re.fullmatch(r"(\S+) (?:- )?(.+)", corto)
    if m: return m[1], " · ".join(q for q in (m[2], largo) if q)
    return corto, "" if largo == corto else largo

def utm(lat, lon):
    a, f, k = 6378137, 1 / 298.257223563, .9996; e = f * (2 - f); p = math.radians(lat); s, co, t = math.sin(p), math.cos(p), math.tan(p)
    n = a / math.sqrt(1 - e * s * s); T = t * t; ep = e / (1 - e); C = ep * co * co; A = math.radians(lon + 105) * co
    M = a * ((1 - e / 4 - 3 * e**2 / 64 - 5 * e**3 / 256) * p - (3 * e / 8 + 3 * e**2 / 32 + 45 * e**3 / 1024) * math.sin(2 * p) + (15 * e**2 / 256 + 45 * e**3 / 1024) * math.sin(4 * p) - 35 * e**3 / 3072 * math.sin(6 * p))
    x = k * n * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep) * A**5 / 120) + 5e5
    y = k * (M + n * t * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A**4 / 24 + (61 - 58 * T + T * T + 600 * C - 330 * ep) * A**6 / 720))
    return x - OX, y - OY

SEM = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]; cal, cambios = list(lee("calendar")), list(lee("calendar_dates"))
def servicios(d):
    k = d.strftime("%Y%m%d"); s = {x["service_id"] for x in cal if x[SEM[d.weekday()]] == "1" and x["start_date"] <= k <= x["end_date"]}
    for x in cambios:
        if x["date"] == k: (s.add if x["exception_type"] == "1" else s.discard)(x["service_id"])
    return s
dias = {k: servicios(d) for k, d in TIPOS.items()}; fin = max(x["end_date"] for x in cal); usados = set().union(*dias.values())
# los festivos: días entre semana o sábados con horario de domingo
fest = [d for n in range(2000) if (d := datetime.date(2026, 12, 23) + datetime.timedelta(n)).strftime("%Y%m%d") <= fin and d.weekday() < 6 and "3" in servicios(d)]

rutas = {r["route_id"]: r for r in lee("routes") if r["agency_id"] in AMG}
viajes = {t["trip_id"]: t for t in lee("trips") if t["service_id"] in usados and t["route_id"] in rutas}
frec = c.defaultdict(list)
for f in lee("frequencies"): frec[f["trip_id"]].append((seg(f["start_time"]), seg(f["end_time"]), int(f["headway_secs"])))
paradas = {s["stop_id"]: utm(float(s["stop_lat"]), float(s["stop_lon"])) for s in lee("stops")}
usa = {t["shape_id"] for t in viajes.values()}; forma = c.defaultdict(list)
for p in lee("shapes"):
    if p["shape_id"] in usa: forma[p["shape_id"]].append((int(p["shape_pt_sequence"]), *utm(float(p["shape_pt_lat"]), float(p["shape_pt_lon"]))))
def mide(v):
    d, w = 0, []
    for x, y in v:
        if w: d += math.hypot(x - w[-1][0], y - w[-1][1])
        w.append((x, y, d))
    return w
forma = {k: mide([(x, y) for _, x, y in sorted(v)]) for k, v in forma.items()}

def salteadas(w, ids):
    """Unas cuantas paradas vienen fuera de orden en el archivo: se queda la serie más larga que sí avanza, si son casi todas."""
    m = []
    for s in ids:
        px, py = paradas[s]; m.append(min((alseg(a, b, (px, py)), a[2] + min(b[2] - a[2], math.dist(a[:2], (px, py)))) for a, b in zip(w, w[1:])))
    largo, de = [1] * len(m), [-1] * len(m)
    for i in range(len(m)):
        for j in range(i):
            if m[j][1] <= m[i][1] + 1 and largo[j] >= largo[i]: largo[i], de[i] = largo[j] + 1, j
    q, i = set(), len(m) - 1
    while i >= 0: q.add(i); i = de[i]
    if 0 not in q or len(q) < .85 * len(m): return [0, 0], [1e4]
    return [e[1] if i in q else None for i, e in enumerate(m)], sorted(m[i][0] for i in q)

cache = {}
def sobre(fid, ids):
    """Metros a los que cae cada parada sobre el trazo, siempre hacia adelante, y qué tan lejos queda de él.
    Cada parada tiene varios lugares posibles (ida, vuelta, cruces); se elige la serie completa con menos error."""
    k = (fid, ids)
    if k in cache: return cache[k]
    w, antes, pasos = forma[fid], None, []
    for s in ids:
        px, py = paradas[s]; todos = []
        for (x, y, d), (X, Y, D) in zip(w, w[1:]):
            L = D - d
            if L > 0: u = min(1, max(0, ((px - x) * (X - x) + (py - y) * (Y - y)) / L / L)); todos.append((math.hypot(x + u * (X - x) - px, y + u * (Y - y) - py), d + u * L))
        m = min(todos)[0]; cand = [q for i, q in enumerate(todos) if q[0] <= m + 120 and (not i or q[0] <= todos[i - 1][0]) and (i == len(todos) - 1 or q[0] <= todos[i + 1][0])]
        if antes is None: act = [(e + d * .01, d, e, -1) for e, d in cand]
        else:
            recta = math.dist(paradas[s], pp); act = []
            for e, d in cand:  # hasta 80 m hacia atrás son paradas mal puestas, no una vuelta
                q = min(((c0 + abs(d - d0 - recta) * .01, i) for i, (c0, d0, _, _) in enumerate(antes) if d0 <= d + 80), default=None)
                if q: act.append((q[0] + e, max(d, antes[q[1]][1]), e, q[1]))
        if not act: cache[k] = salteadas(w, ids); return cache[k]
        pasos.append(act); antes, pp = act, paradas[s]
    fin_ = w[-1][2]; i = min(range(len(antes)), key=lambda i: antes[i][0] + (fin_ - antes[i][1]) * .01); sale, err = [], []
    for act in reversed(pasos): _, d, e, i = act[i]; sale.append(d); err.append(e)
    cache[k] = sale[::-1], sorted(err); return cache[k]

def adelgaza(p, tol, dist):
    """Douglas-Peucker: índices que se quedan."""
    q, pila = {0, len(p) - 1}, [(0, len(p) - 1)]
    while pila:
        a, b = pila.pop(); m, n = tol, -1
        for i in range(a + 1, b):
            e = dist(p[a], p[b], p[i])
            if e > m: m, n = e, i
        if n > 0: q.add(n); pila += [(a, n), (n, b)]
    return sorted(q)
def alseg(a, b, p):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy; u = min(1, max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L)) if L else 0
    return math.hypot(a[0] + u * dx - p[0], a[1] + u * dy - p[1])
enhora = lambda a, b, p: abs(a[1] + (b[1] - a[1]) * (p[0] - a[0]) / max(1, b[0] - a[0]) - p[1])

porparadas, fuera, prop, patrones = c.Counter(), c.Counter(), {}, c.defaultdict(lambda: {k: [] for k in TIPOS})
def cierra(t, ps):
    v = viajes[t]; r = v["route_id"]; ps.sort(); ini, dur = ps[0][1], ps[-1][1] - ps[0][1]; ids = tuple(p[2] for p in ps); fid = v["shape_id"]
    if dur <= 0 or len(ps) < 2: fuera[r, "sin duración"] += 1; return
    bien = lambda m: 4 < m / dur * 3.6 < 75
    usa_trazo = fid in forma and len(forma[fid]) > 1
    if usa_trazo: d, err = sobre(fid, ids); usa_trazo = bien(d[-1] - d[0]) and err[int(len(err) * .9)] < 150
    if not usa_trazo:  # el trazo no es el de estas paradas: se va de parada en parada
        fid = "p:" + "|".join(ids)
        if fid not in forma: forma[fid] = mide([paradas[s] for s in ids])
        d = [w[2] for w in forma[fid]]
        if not bien(d[-1]): fuera[r, "%.0f km/h" % (d[-1] / dur * 3.6)] += 1; return
        porparadas[r] += 1
    pts = [(p[1] - ini, round(x)) for p, x in zip(ps, d) if x is not None]; clave = (fid, r, v["trip_headsign"].strip(), tuple(pts[i] for i in adelgaza(pts, JUNTA, enhora)))
    for q in [q for a, b, h in frec[t] for q in range(a, b, h)] if t in frec else [ini]:
        for k, s in dias.items():
            if v["service_id"] in s: patrones[clave][k].append(q + 86400 if q < CORTA else q)
act, ps = None, []
with open(f"{G}/stop_times.txt", encoding="utf-8-sig") as f:
    next(f)
    for l in f:
        t, _, h, s, q = l.rstrip("\r\n").split(",")
        if t != act:
            if act in viajes: cierra(act, ps)
            act, ps = t, []
        if t in viajes: ps.append((int(q), seg(h), s))
if act in viajes: cierra(act, ps)

# ---- salida ----
ks = [s[0] for s in SISTEMAS]; orden = sorted(rutas, key=lambda i: (ks.index(sistema(rutas[i])), [int(q) if q.isdigit() else q for q in re.split(r"(\d+)", letrero(rutas[i])[0])], i)); nr = {r: i for i, r in enumerate(orden)}
def varint(b, n):
    while n > 127: b.append(n & 127 | 128); n >>= 7
    b.append(n)
zz = lambda n: n * 2 if n >= 0 else -n * 2 - 1
claves = sorted(patrones, key=lambda k: (k[0], nr[k[1]], k[2], k[3])); fids = {f: i for i, f in enumerate(dict.fromkeys(k[0] for k in claves))}; dest = {d: i for i, d in enumerate(sorted({k[2] for k in claves}))}
trazos = bytearray(); varint(trazos, len(fids)); puntos = 0
for f in fids:
    w = forma[f]; q = adelgaza(w, 2, alseg); puntos += len(q); varint(trazos, len(q)); X = Y = D = 0
    for i in q:  # los metros van aparte: al adelgazar se acorta la línea, no el recorrido
        x, y, d = (round(v) for v in w[i]); varint(trazos, zz(x - X)); varint(trazos, zz(y - Y)); varint(trazos, d - D); X, Y, D = x, y, d
archivos = {"trazos": trazos}; viajesde, rep = {k: c.Counter() for k in TIPOS}, 0; pico = {}
for k in TIPOS:
    b, n, ev = bytearray(), 0, c.Counter(); hay = [q for q in claves if patrones[q][k]]; varint(b, len(hay)); ya = set()
    for q in hay:
        fid, r, d, pts = q; ini = []
        for x in sorted(patrones[q][k]):
            u = (fid, r, x); rep += u in ya
            if u not in ya: ya.add(u); ini.append(x)
        for x in (fids[fid], nr[r], dest[d], len(pts)): varint(b, x)
        T = D = 0
        for t, m in pts: varint(b, t - T); varint(b, m - D); T, D = t, m
        varint(b, len(ini)); a = 0
        for x in ini:
            varint(b, x - a); a = x
            for h in range(4, 28):
                if x <= h * 3600 < x + T: ev[h] += 1
        viajesde[k][r] += len(ini)
    archivos[k] = b; pico[k] = ev
gzs = {k: gzip.compress(bytes(v), 9, mtime=0) for k, v in archivos.items()}
tabla = []
for r in orden: cod, var = letrero(rutas[r]); tabla.append([cod, var, ks.index(sistema(rutas[r])), [viajesde[k][r] for k in TIPOS]])
indice = {"archivo": "2026-12-14", "hasta": f"{fin[:4]}-{fin[4:6]}-{fin[6:]}", "sistemas": [dict(zip(("clave", "nombre", "grupo", "color", "vagones", "largo", "ancho"), s)) for s in SISTEMAS], "rutas": tabla, "destinos": list(dest), "tipos": list(TIPOS), "festivos": [str(d) for d in fest]}
indice["version"] = hashlib.sha256(json.dumps(indice).encode() + b"".join(gzs.values())).hexdigest()[:10]
os.makedirs(SALIDA, exist_ok=True)
for k, v in gzs.items(): open(f"{SALIDA}/{k}.gz", "wb").write(v)
json.dump(indice, open(f"{SALIDA}/rutas.json", "w"), ensure_ascii=False, separators=(",", ":"))

print("KB:", {k: len(v) // 1000 for k, v in gzs.items()}, "rutas.json", os.path.getsize(f"{SALIDA}/rutas.json") // 1000, "| trazos", len(fids), "puntos", puntos, "patrones", len(claves))
print("viajes:", {k: sum(v.values()) for k, v in viajesde.items()}, "repetidos quitados", rep)
print("a la vez:", {k: dict(sorted(v.items())) for k, v in pico.items()})
fallas = sorted(e for _, r in cache.values() for e in r); print("parada a su trazo, m: mediana %.0f, 95%% %.0f, 99%% %.0f" % tuple(fallas[int(len(fallas) * q)] for q in (.5, .95, .99)))
print("de parada en parada:", dict(porparadas)); print("fuera:", dict(fuera)); print("festivos:", indice["festivos"])
for i, r in enumerate(orden):
    if not all(tabla[i][3]): print("ruta sin viajes algún día:", r, tabla[i])
