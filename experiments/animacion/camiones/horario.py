"""Horario oficial (GTFS de SETRAN) a viajes que la página puede mover.
python3 -I horario.py CARPETA_GTFS AAAAMMDD SALIDA.json"""
import collections as c, csv, datetime, json, math, sys

G, DIA, SALIDA = sys.argv[1:4]
AMG = {"BUS": 0, "ME": 0, "ST": 1, "MM": 1, "MMP": 1, "MMA": 1, "MT": 2}  # el resto es de otras ciudades
DESDE, HASTA, OX, OY = 4 * 3600, 9 * 3600, 672000, 2286500
lee = lambda n: csv.DictReader(open(f"{G}/{n}.txt", encoding="utf-8-sig"))
seg = lambda h: int(h[:-6]) * 3600 + int(h[-5:-3]) * 60 + int(h[-2:])

def utm(lat, lon):
    a, f, k = 6378137, 1 / 298.257223563, .9996; e = f * (2 - f); p = math.radians(lat); s, co, t = math.sin(p), math.cos(p), math.tan(p)
    n = a / math.sqrt(1 - e * s * s); T = t * t; ep = e / (1 - e); C = ep * co * co; A = math.radians(lon + 105) * co
    M = a * ((1 - e / 4 - 3 * e**2 / 64 - 5 * e**3 / 256) * p - (3 * e / 8 + 3 * e**2 / 32 + 45 * e**3 / 1024) * math.sin(2 * p) + (15 * e**2 / 256 + 45 * e**3 / 1024) * math.sin(4 * p) - 35 * e**3 / 3072 * math.sin(6 * p))
    x = k * n * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep) * A**5 / 120) + 5e5
    y = k * (M + n * t * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A**4 / 24 + (61 - 58 * T + T * T + 600 * C - 330 * ep) * A**6 / 720))
    return x - OX, y - OY

fecha = datetime.date(int(DIA[:4]), int(DIA[4:6]), int(DIA[6:])); semana = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"][fecha.weekday()]
activo = {x["service_id"] for x in lee("calendar") if x[semana] == "1" and x["start_date"] <= DIA <= x["end_date"]}
for x in lee("calendar_dates"):
    if x["date"] == DIA: (activo.add if x["exception_type"] == "1" else activo.discard)(x["service_id"])
rutas = {r["route_id"]: r for r in lee("routes")}
viajes = {t["trip_id"]: t for t in lee("trips") if t["service_id"] in activo and rutas[t["route_id"]]["agency_id"] in AMG}
frec = c.defaultdict(list)
for f in lee("frequencies"): frec[f["trip_id"]].append((seg(f["start_time"]), seg(f["end_time"]), int(f["headway_secs"])))
paradas = {s["stop_id"]: utm(float(s["stop_lat"]), float(s["stop_lon"])) for s in lee("stops")}
usa = {t["shape_id"] for t in viajes.values()}; forma = c.defaultdict(list)
for p in lee("shapes"):
    if p["shape_id"] in usa: forma[p["shape_id"]].append((int(p["shape_pt_sequence"]), *utm(float(p["shape_pt_lat"]), float(p["shape_pt_lon"]))))
for k, v in forma.items():
    v.sort(); d = 0; w = []
    for i, (q, x, y) in enumerate(v):
        if i: d += math.hypot(x - v[i - 1][1], y - v[i - 1][2])
        w.append((q, x, y, d))
    forma[k] = w
pasa = c.defaultdict(list)
with open(f"{G}/stop_times.txt", encoding="utf-8-sig") as f:
    next(f)
    for l in f:
        t, _, h, s, q = l.rstrip("\r\n").split(",")
        if t in viajes: pasa[t].append((int(q), seg(h), s))

# cada parada se busca sobre el trazo, siempre hacia adelante
cache, lejos = {}, []
def sobre(fid, ids):
    k = (fid, ids)
    if k in cache: return cache[k]
    w, j, piso, sale = forma[fid], 0, 0., []
    for n, s in enumerate(ids):
        px, py = paradas[s]; mejor = None
        for i in range(j, len(w) - 1):
            _, x, y, d = w[i]; _, X, Y, D = w[i + 1]; L = D - d
            if L <= 0: continue
            if mejor and d - piso > 4000: break
            u = min(1, max(0, ((px - x) * (X - x) + (py - y) * (Y - y)) / L / L)); e = math.hypot(x + u * (X - x) - px, y + u * (Y - y) - py) + max(0, d - piso) * .01
            if d + u * L >= piso and (mejor is None or e < mejor[0]): mejor = (e, i, d + u * L)
        if mejor is None: sale.append(piso); continue
        lejos.append(mejor[0]); j, piso = mejor[1], mejor[2]; sale.append(piso)
    cache[k] = sale; return sale

fids, patrones, sal, firma, malos = {}, {}, [], c.Counter(), 0
for t, ps in pasa.items():
    ps.sort(); v = viajes[t]; fid = v["shape_id"]; ini = ps[0][1]; dur = ps[-1][1] - ini
    if len(forma[fid]) < 2 or dur <= 0: continue
    inicios = [q for a, b, h in frec[t] for q in range(a, b, h)] if t in frec else [ini]
    inicios = [q for q in inicios if q < HASTA and q + dur > DESDE]
    if not inicios: continue
    d = sobre(fid, tuple(p[2] for p in ps))
    if not 5 < (d[-1] - d[0]) / dur * 3.6 < 70: malos += 1; continue  # horario o trazo equivocado en el archivo
    clave = (fids.setdefault(fid, len(fids)), tuple((p[1] - ini, round(x)) for p, x in zip(ps, d)))
    n = patrones.setdefault(clave, len(patrones))
    for q in inicios: sal.append((q, n, AMG[rutas[v["route_id"]]["agency_id"]], t)); firma[v["route_id"], fid, q] += 1
rep = sum(v - 1 for v in firma.values()); lejos.sort()
print("día", DIA, semana, "servicios", sorted(activo)); print("viajes en la ventana", len(sal), "| descartados", malos, "| repetidos (misma ruta, trazo y salida)", rep)
print("parada a su trazo, m: mediana %.0f, 95%% %.0f, máx %.0f" % (lejos[len(lejos) // 2], lejos[int(len(lejos) * .95)], lejos[-1]))
P = list(patrones); dur = [k[1][-1][0] for k in P]
for h in (5, 5.5, 6, 6.5, 7, 7.5, 8): T = h * 3600; print(h, c.Counter(s for q, n, s, _ in sal if q <= T < q + dur[n]))
v = sorted(k[1][-1][1] / k[1][-1][0] * 3.6 for k in P); print("km/h", [round(v[int(len(v) * q)]) for q in (0, .05, .5, .95, .999)])
json.dump({"dia": DIA, "formas": [[[round(x, 1), round(y, 1)] for _, x, y, _ in forma[k]] for k in fids], "patrones": [[f, [n for par in p for n in par]] for f, p in P], "viajes": [[q, n, s] for q, n, s, _ in sorted(sal)]}, open(SALIDA, "w"), separators=(",", ":"))
