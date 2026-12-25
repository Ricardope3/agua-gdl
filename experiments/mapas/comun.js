// Shared by despiece.html and relieve-3d.html: loads the site's own layers and paints each one onto a canvas in the
// Web Mercator frame of web/capas/relieve.jpg (its BOUNDS in web/capas.html), so every layer and the elevation grid
// line up. Served from the repo root (python3 -m http.server), so web/ files are read as ../../web/….
(function () {
  const WEB = "../../web/";
  const BOUNDS = { s: 20.330297, w: -103.660125, n: 21.000178, e: -102.860150 }; // relieve.jpg's corners
  // The frame drawn: the metro area (SIAPA's zoned colonias span -103.48..-103.17, 20.56..20.72), with a margin.
  const VIEW = { s: 20.50, w: -103.53, n: 20.80, e: -103.14 };
  const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360));
  const X0 = VIEW.w, X1 = VIEW.e, Y0 = merc(VIEW.n), Y1 = merc(VIEW.s);
  const ASPECT = (Y0 - Y1) / (((X1 - X0) * Math.PI) / 180); // height / width
  const ZONAS = { 1: "#008300", 2: "#2a78d6", 3: "#eda100", 4: "#1baf7a", 5: "#6250d6", 6: "#e87ba4", 7: "#e34948" }; // mapa.js, light

  // lon/lat -> 0..1 within the frame
  const px = (lon) => (lon - X0) / (X1 - X0);
  const py = (lat) => (Y0 - merc(lat)) / (Y0 - Y1);

  const json = (f) => fetch(WEB + f).then((r) => { if (!r.ok) throw new Error(f + " " + r.status); return r.json(); });
  const img = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

  // TopoJSON (quantized, delta-encoded arcs) -> per geometry, a list of rings of [lon, lat]
  function topo(t, name) {
    const [sx, sy] = t.transform.scale, [tx, ty] = t.transform.translate;
    const arcs = t.arcs.map((a) => { let x = 0, y = 0; return a.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; }); });
    const arc = (i) => (i < 0 ? arcs[~i].slice().reverse() : arcs[i]);
    const ring = (ids) => { const out = []; ids.forEach((i, k) => { const a = arc(i); out.push(...(k ? a.slice(1) : a)); }); return out; };
    return t.objects[name].geometries.map((g) => ({
      props: g.properties || {},
      polys: g.type === "Polygon" ? [g.arcs.map(ring)] : g.type === "MultiPolygon" ? g.arcs.map((p) => p.map(ring)) : [],
    }));
  }

  function canvas(w) {
    const c = document.createElement("canvas");
    c.width = w; c.height = Math.round(w * ASPECT);
    return c;
  }
  function pathPolys(ctx, polys, W, H) {
    ctx.beginPath();
    for (const p of polys) for (const r of p) r.forEach(([lon, lat], i) => (i ? ctx.lineTo : ctx.moveTo).call(ctx, px(lon) * W, py(lat) * H));
  }
  function pathLine(ctx, coords, W, H) {
    coords.forEach(([lon, lat], i) => (i ? ctx.lineTo : ctx.moveTo).call(ctx, px(lon) * W, py(lat) * H));
  }

  async function cargar() {
    const [t, rios, curvas, cruces, cis, relieve] = await Promise.all([
      json("colonias_siapa.topo.json"), json("capas/rios.json"), json("capas/curvas.json?v=2"),
      json("datos/cruces.json"), json("cisternas.json"), img(WEB + "capas/relieve.jpg?v=2"),
    ]);
    const colonias = topo(t, "colonias");
    // official reports per 1,000 inhabitants, by map polygon (cruces.json: a colonia is a group of polygons)
    const tasa = new Map();
    for (const c of cruces.colonias) if (c.pob >= cruces.min_pob) for (const p of c.p) tasa.set(p, (c.r / c.pob) * 1000);
    return { colonias, rios, curvas, cruces, cis, relieve, tasa };
  }

  // Painters: each returns a canvas of width w. `tinta` is the paper colour of the sheet behind, for halos.
  const pintar = {
    relieve(d, w) {
      const c = canvas(w), x = c.getContext("2d");
      // relieve.jpg covers BOUNDS; place it so its corners land on their own coordinates
      const ax = px(BOUNDS.w) * c.width, ay = py(BOUNDS.n) * c.height;
      x.drawImage(d.relieve, ax, ay, px(BOUNDS.e) * c.width - ax, py(BOUNDS.s) * c.height - ay);
      return c;
    },
    rios(d, w, o = {}) {
      const c = canvas(w), x = c.getContext("2d"), W = c.width, H = c.height, k = W / 1600;
      x.lineCap = x.lineJoin = "round";
      const fs = d.rios.features.slice().sort((a, b) => a.properties.o - b.properties.o);
      for (const f of fs) {
        const { t, o: ord } = f.properties;
        x.strokeStyle = o.color || (t === "intermitente" ? "#5b8fd0" : "#1d5fbf");
        x.globalAlpha = t === "intermitente" ? 0.85 : 1;
        x.lineWidth = k * (t === "intermitente" ? 0.8 + 0.4 * (ord - 2) : 1.8 + 0.6 * (ord - 2));
        x.beginPath();
        const g = f.geometry;
        (g.type === "LineString" ? [g.coordinates] : g.coordinates).forEach((l) => pathLine(x, l, W, H));
        x.stroke();
      }
      return c;
    },
    curvas(d, w, o = {}) {
      const c = canvas(w), x = c.getContext("2d"), W = c.width, H = c.height, k = W / 1600;
      for (const f of d.curvas.features) {
        const mil = f.properties.elev % 500 === 0;
        x.strokeStyle = o.color || "#8a6a45";
        x.globalAlpha = mil ? 0.95 : 0.55;
        x.lineWidth = k * (mil ? 1.3 : 0.6);
        x.beginPath();
        const g = f.geometry;
        (g.type === "LineString" ? [g.coordinates] : g.coordinates).forEach((l) => pathLine(x, l, W, H));
        x.stroke();
      }
      return c;
    },
    zonas(d, w, o = {}) {
      const c = canvas(w), x = c.getContext("2d"), W = c.width, H = c.height, k = W / 1600;
      for (const g of d.colonias) {
        const z = String(g.props.z || "").split(",")[0];
        pathPolys(x, g.polys, W, H);
        x.fillStyle = ZONAS[z] || "#9aa3b5";
        x.globalAlpha = ZONAS[z] ? (o.alpha ?? 0.85) : 0.18;
        x.fill("evenodd");
        x.globalAlpha = 1;
        x.strokeStyle = o.edge || "rgba(20,33,61,.55)";
        x.lineWidth = 0.45 * k;
        x.stroke();
      }
      return c;
    },
    reportes(d, w, o = {}) {
      const c = canvas(w), x = c.getContext("2d"), W = c.width, H = c.height, k = W / 1600;
      const ramp = (v) => (v >= 20 ? "#7f0f17" : v >= 10 ? "#b3121f" : v >= 5 ? "#e0402f" : v >= 2 ? "#f28b6b" : "#f9c9b4");
      d.colonias.forEach((g, i) => {
        const v = d.tasa.get(i);
        if (v == null) return;
        pathPolys(x, g.polys, W, H);
        if (v > 0) { x.fillStyle = ramp(v); x.globalAlpha = o.alpha ?? 0.9; x.fill("evenodd"); }
        x.globalAlpha = 1;
        x.strokeStyle = o.edge || "rgba(127,15,23,.55)";
        x.lineWidth = 0.5 * k;
        x.stroke();
      });
      return c;
    },
    cisternas(d, w) {
      const c = canvas(w), x = c.getContext("2d"), W = c.width, H = c.height, k = W / 1600;
      const gota = (cx, cy, s, solid) => {
        x.beginPath();
        x.moveTo(cx, cy - s);
        x.bezierCurveTo(cx + s * 0.15, cy - s * 0.55, cx + s * 0.62, cy - s * 0.1, cx + s * 0.62, cy + s * 0.3);
        x.arc(cx, cy + s * 0.3, s * 0.62, 0, Math.PI);
        x.bezierCurveTo(cx - s * 0.62, cy - s * 0.1, cx - s * 0.15, cy - s * 0.55, cx, cy - s);
        x.fillStyle = solid ? "#0284c7" : "#ffffff"; x.fill();
        x.strokeStyle = solid ? "#ffffff" : "#0284c7"; x.lineWidth = 2 * k; x.stroke();
      };
      for (const p of d.cis.colonias) { // forma: polygons of rings of [lat, lon]
        pathPolys(x, p.forma.map((poly) => poly.map((r) => r.map(([la, lo]) => [lo, la]))), W, H);
        x.strokeStyle = "#0284c7"; x.setLineDash([4 * k, 3 * k]); x.lineWidth = 1.2 * k; x.stroke(); x.setLineDash([]);
      }
      for (const p of d.cis.colonias) gota(px(p.centro[1]) * W, py(p.centro[0]) * H, 13 * k, false);
      for (const p of d.cis.puntos) gota(px(p.lon) * W, py(p.lat) * H, 11 * k, true);
      return c;
    },
  };

  window.MAPAS = { BOUNDS, VIEW, ASPECT, ZONAS, px, py, cargar, pintar, canvas, merc };
})();
