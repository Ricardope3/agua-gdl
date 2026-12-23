#!/usr/bin/env python3
"""Five data posters in the cartel-japon look (.claude/skills/cartel-japon/SKILL.md).

    python3 experiments/carteles/build.py [--tirar]

Reads the repo's published data, prints every figure the posters state (check them against the pages before
a piece goes out), and writes carteles.html to ~/Movies/agua-gdl/cartel-japon/datos/ (never the repo): the
skill's template with its helpers, plus D (the data) and the recipes in piezas.js. --tirar also shoots each
piece as cartel, post and historia with headless Chrome. Nothing here is published or linked from web/.
"""
import collections, csv, json, math, pathlib, re, subprocess, sys, tempfile

AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
SKILL = REPO / ".claude" / "skills" / "cartel-japon"
OUT = pathlib.Path.home() / "Movies" / "agua-gdl" / "cartel-japon" / "datos"
PIEZAS = ["mapa", "semana", "reloj", "pipas", "promesas"]
FORMATOS = {"cartel": "1080,1528", "post": "1080,1350", "historia": "1080,1920"}
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def carga(rel):
    return json.loads((REPO / rel).read_text())


def centroides():
    """Area centroid (lon, lat) of each colonia's first polygon in SIAPA's map, keyed name|municipio|cp."""
    t = carga("web/colonias_siapa.topo.json")
    sx, sy = t["transform"]["scale"]; tx, ty = t["transform"]["translate"]
    arcos = []
    for a in t["arcs"]:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcos.append(pts)

    def anillo(ids):
        r = []
        for i in ids:
            p = arcos[i] if i >= 0 else arcos[~i][::-1]
            r += p if not r else p[1:]
        return r

    out = {}
    for g in t["objects"]["colonias"]["geometries"]:
        ring = anillo(g["arcs"][0] if g["type"] == "Polygon" else g["arcs"][0][0])
        a = cx = cy = 0.0
        for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
            k = x0 * y1 - x1 * y0; a += k; cx += (x0 + x1) * k; cy += (y0 + y1) * k
        c = (cx / (3 * a), cy / (3 * a)) if a else ring[0]
        p = g["properties"]
        out.setdefault(f'{p["n"]}|{p["m"]}|{p["cp"]}', c)
    return out


def mapa():
    d = carga("web/publicaciones.json"); P = d["publicaciones"]
    n = collections.Counter(c for p in P for c in p["colonias"])
    cen = centroides()
    falta = [c for c in n if c not in cen]
    assert not falta, falta
    lat0 = sum(cen[c][1] for c in n) / len(n); k = math.cos(math.radians(lat0))
    xy = {c: (lon * k, -lat) for c, (lon, lat) in cen.items()}
    xs = [xy[c][0] for c in n]; ys = [xy[c][1] for c in n]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    m = .03 * (x1 - x0); x0 -= m; x1 += m; y0 -= m; y1 += m
    w = x1 - x0
    norm = lambda c: (round((xy[c][0] - x0) / w, 4), round((xy[c][1] - y0) / w, 4))
    polvo = [norm(c) for c in cen if c not in n and x0 <= xy[c][0] <= x1 and y0 <= xy[c][1] <= y1]
    top = [[c.split("|")[0], *norm(c), v] for c, v in n.most_common(4)]
    com = sum(1 for p in P if p.get("tipo") == "comentario")
    fechas = sorted(p["fecha"] for p in P)
    return {"pts": [[*norm(c), v] for c, v in n.items()], "polvo": polvo, "asp": round((y1 - y0) / w, 4),
            "max": max(n.values()), "top": top, "colonias": len(n), "entradas": len(P), "comentarios": com,
            "publicaciones": len(P) - com, "desde": fechas[0], "hasta": fechas[-1], "mapa_colonias": len(cen)}


def semana():
    z = carga("web/zones.json")
    return {"zonas": [{"z": q["zone"], "cols": sorted((w + 6) % 7 for w in q["weekdays"])} for q in z["zones"]],
            "revisado": z["checked"], "inicio": z["start"], "cortes": sum(len(q["weekdays"]) for q in z["zones"])}


def reloj():
    d = carga("web/datos/siapabot-reportes.json"); h = d["horas"]["Guadalajara"]
    v = [a + b for a, b in zip(h["siapa"], h["otros"])]
    assert sum(v) == d["total"]["Guadalajara"]
    return {"h": v, "total": sum(v), "max": max(v), "hmax": v.index(max(v)), "min": min(v), "hmin": v.index(min(v)),
            "rango": d["rango"]["Guadalajara"], "folio": d["fuentes"]["Guadalajara"]["folio"]}


def pipas():
    r = list(csv.DictReader((REPO / "web/datos/zapopan-pipas-por-dia.csv").open()))
    n = [int(x["pipas"]) for x in r]
    return {"n": n, "dias": [x["dia"] for x in r], "max": max(n), "anunciadas": 45,
            "dudas": [x["dia"] for x in r if x["nota"].startswith("pipas")]}


def promesas():
    p = carga("web/promesas.json")
    v = [[x["codigo"], x["veredicto"]] for x in p["promesas"]]
    return {"lista": v, "cuenta": dict(collections.Counter(b for _, b in v)), "actualizado": p["actualizado"]}


def main():
    D = {"mapa": mapa(), "semana": semana(), "reloj": reloj(), "pipas": pipas(), "promesas": promesas()}
    for k, v in D.items():
        print(k, json.dumps({a: b for a, b in v.items() if a not in ("pts", "polvo")}, ensure_ascii=False))
    print("mapa: puntos", len(D["mapa"]["pts"]), "polvo", len(D["mapa"]["polvo"]))
    src = (SKILL / "plantilla.src.html").read_text()
    svg = re.sub(r'\s*fill="#[0-9a-fA-F]+"', "", (REPO / "aguagdl-una-tinta.svg").read_text()).replace("\n", "")
    corte = "window.renderAt ="
    assert src.count(corte) == 1 and "/*LOGO*/" in src
    js = "const D = " + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n" + (AQUI / "piezas.js").read_text() + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "carteles.html").write_text(src.replace("/*LOGO*/", svg).replace(corte, js + corte))
    print("→", OUT / "carteles.html")
    if "--tirar" in sys.argv:
        procs = []
        for p in PIEZAS:
            for f, s in FORMATOS.items():
                tmp = tempfile.mkdtemp()
                procs.append(subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}",
                    f"--window-size={s}", "--virtual-time-budget=6000", f"--screenshot={OUT / f'{p}-{f}.png'}",
                    f"file://{OUT / 'carteles.html'}?c={p}&formato={f}"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        for q in procs:
            q.wait()
        print("tiradas", len(procs))


if __name__ == "__main__":
    main()
