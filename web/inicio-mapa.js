/* Agua GDL · the landing (/): the map under the player. It draws SIAPA's colonias (colonias_siapa.topo.json) and the
   layers a scene asks for, in the scene's own time; inicio.js moves the camera and hands it the visitor's when
   they drag or zoom. Layer data come from inicio.json (pipelines/inicio.py). */
(function () {
  "use strict";
  const LAT0 = 20.66, LON0 = -103.35;
  const KM = (111.32 * Math.cos((LAT0 * Math.PI) / 180)) / 1000; // km per map unit (a thousandth of a degree of longitude)
  const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360));
  const M0 = merc(LAT0);
  const X = (lon) => (lon - LON0) * 1000;
  const Y = (lat) => (-(merc(lat) - M0) * 180 * 1000) / Math.PI;
  const BOUNDS = { s: 20.330297, w: -103.660125, n: 21.000178, e: -102.86015 }; // capas/relieve.jpg's corners (terreno.js)
  const ZONAS = { 1: "#008300", 2: "#2a78d6", 3: "#eda100", 4: "#1baf7a", 5: "#6250d6", 6: "#e87ba4", 7: "#e34948" }; // mapa.js
  const RAMPA = [[0, [74, 30, 32]], [0.25, [161, 56, 62]], [0.5, [232, 79, 56]], [0.75, [244, 144, 136]], [1, [255, 226, 214]]];

  let listo = null, rios = null, relieve = null;
  const C = { geo: [], todas: null, zona: {}, rios: null };

  const rampa = (k) => {
    k = Math.max(0, Math.min(1, k));
    let i = 1;
    while (i < RAMPA.length - 1 && RAMPA[i][0] < k) i++;
    const [a, ca] = RAMPA[i - 1], [b, cb] = RAMPA[i], f = (k - a) / (b - a || 1);
    return `rgb(${ca.map((v, j) => Math.round(v + (cb[j] - v) * f)).join(",")})`;
  };

  function topo(t, name) {
    const [sx, sy] = t.transform.scale, [tx, ty] = t.transform.translate;
    const arcs = t.arcs.map((a) => { let x = 0, y = 0; return a.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; }); });
    const arc = (i) => (i < 0 ? arcs[~i].slice().reverse() : arcs[i]);
    const ring = (ids) => { const out = []; ids.forEach((i, k) => { const a = arc(i); out.push(...(k ? a.slice(1) : a)); }); return out; };
    return t.objects[name].geometries.map((g) => ({ props: g.properties || {},
      polys: g.type === "Polygon" ? [g.arcs.map(ring)] : g.type === "MultiPolygon" ? g.arcs.map((p) => p.map(ring)) : [] }));
  }

  function anillos(path, polys) {
    for (const poly of polys) for (const r of poly) {
      r.forEach(([lon, lat], k) => (k ? path.lineTo(X(lon), Y(lat)) : path.moveTo(X(lon), Y(lat))));
      path.closePath();
    }
  }

  function cargar() {
    if (listo) return listo;
    listo = fetch("/colonias_siapa.topo.json").then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((t) => {
      C.todas = new Path2D();
      for (const g of topo(t, "colonias")) {
        const p = new Path2D();
        anillos(p, g.polys);
        anillos(C.todas, g.polys);
        const z = String(g.props.z || "").split(",")[0];
        if (ZONAS[z]) anillos((C.zona[z] = C.zona[z] || new Path2D()), g.polys);
        C.geo.push({ p, n: g.props.n || "", m: g.props.m || "", z: g.props.z || "" });
      }
    }).catch((err) => { listo = null; throw err; }); // a failed load is tried again on the next map scene
    return listo;
  }

  function cargarRios() {
    if (rios) return rios;
    rios = fetch("/capas/rios.json").then((r) => r.json()).then((d) => {
      C.rios = { perenne: new Path2D(), intermitente: new Path2D() };
      for (const f of d.features) {
        const p = C.rios[f.properties.t === "perenne" ? "perenne" : "intermitente"], g = f.geometry;
        if (f.properties.t === "virtual") continue;
        for (const l of g.type === "LineString" ? [g.coordinates] : g.coordinates) l.forEach(([lon, lat], k) => (k ? p.lineTo(X(lon), Y(lat)) : p.moveTo(X(lon), Y(lat))));
      }
    }).catch(() => {});
    return rios;
  }

  // relieve.jpg, dimmed to the stage's dark ground once, so the hills read as a faint texture under the colonias
  function cargarRelieve() {
    if (relieve) return relieve;
    relieve = new Promise((ok) => {
      const i = new Image();
      i.onload = () => {
        const c = document.createElement("canvas");
        c.width = i.width; c.height = i.height;
        const x = c.getContext("2d");
        x.drawImage(i, 0, 0);
        const d = x.getImageData(0, 0, c.width, c.height), a = d.data;
        for (let k = 0; k < a.length; k += 4) {
          const l = (0.3 * a[k] + 0.59 * a[k + 1] + 0.11 * a[k + 2]) / 255;
          a[k] = 16 + l * 58; a[k + 1] = 16 + l * 58; a[k + 2] = 18 + l * 62;
        }
        x.putImageData(d, 0, 0);
        C.relieve = c;
        ok();
      };
      i.onerror = () => ok();
      i.src = "/capas/relieve.jpg";
    });
    return relieve;
  }

  // the scale and offset that put cam (map units, km across the stage's shorter side) at its focal point
  function vista(W, H, cam) {
    const s = Math.min(W, H) / (cam.km / KM);
    return { s, ox: cam.fx * W - cam.x * s, oy: cam.fy * H - cam.y * s };
  }

  function etiqueta(ctx, x, y, txt, color, tam, alpha) {
    ctx.globalAlpha = alpha;
    ctx.font = `700 ${tam}px ui-sans-serif, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`;
    ctx.lineJoin = "round";
    ctx.lineWidth = tam * 0.32;
    ctx.strokeStyle = "rgba(12,12,12,.85)";
    ctx.strokeText(txt, x, y);
    ctx.fillStyle = color;
    ctx.fillText(txt, x, y);
  }

  /* capas: what to draw and how strongly, from inicio.js: relieve, rios, base, zonas {a, z: {zone: alpha}},
     reportes {a, dia, lista}, pubs {a, dia, lista}, cisternas {a, lista}, puntos [{x, y, t, a}], resalta [{p, a, t, x, y}] */
  function dibujar(ctx, W, H, dpr, cam, capas, acc) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#151515";
    ctx.fillRect(0, 0, W, H);
    if (!C.todas) return;
    const v = vista(W, H, cam), px = 1 / v.s;
    ctx.setTransform(dpr * v.s, 0, 0, dpr * v.s, dpr * v.ox, dpr * v.oy);
    if (capas.relieve && C.relieve) {
      ctx.globalAlpha = capas.relieve;
      ctx.drawImage(C.relieve, X(BOUNDS.w), Y(BOUNDS.n), X(BOUNDS.e) - X(BOUNDS.w), Y(BOUNDS.s) - Y(BOUNDS.n));
    }
    ctx.globalAlpha = capas.base ?? 1;
    ctx.fillStyle = capas.relieve ? "rgba(40,40,42,.72)" : "#262628";
    ctx.fill(C.todas, "evenodd");
    if (capas.zonas && capas.zonas.a > 0) {
      for (const z in C.zona) {
        const a = capas.zonas.a * (capas.zonas.z ? capas.zonas.z[z] ?? 0 : 1);
        if (a <= 0) continue;
        ctx.globalAlpha = a * 0.82;
        ctx.fillStyle = ZONAS[z];
        ctx.fill(C.zona[z], "evenodd");
      }
    }
    if (capas.reportes && capas.reportes.a > 0) {
      const r = capas.reportes, d = Math.max(0, Math.min(r.lista.dias - 1, r.dia)), d0 = Math.floor(d), f = d - d0, max = Math.log1p(r.lista.max);
      ctx.globalAlpha = r.a;
      for (const [ps, cum] of r.lista.c) {
        const n = cum[d0] + ((cum[Math.min(d0 + 1, cum.length - 1)] ?? cum[d0]) - cum[d0]) * f;
        if (n < 0.5) continue;
        ctx.fillStyle = rampa(0.12 + (0.88 * Math.log1p(n)) / max);
        for (const p of ps) if (C.geo[p]) ctx.fill(C.geo[p].p, "evenodd");
      }
    }
    ctx.globalAlpha = (capas.base ?? 1) * 0.9;
    ctx.strokeStyle = "rgba(0,0,0,.55)";
    ctx.lineWidth = 0.7 * px;
    ctx.stroke(C.todas);
    if (capas.rios && C.rios) {
      ctx.lineCap = ctx.lineJoin = "round";
      ctx.globalAlpha = capas.rios * 0.55;
      ctx.strokeStyle = "#87b9ea";
      ctx.lineWidth = 0.8 * px;
      ctx.stroke(C.rios.intermitente);
      ctx.globalAlpha = capas.rios;
      ctx.lineWidth = 1.8 * px;
      ctx.stroke(C.rios.perenne);
    }
    for (const h of capas.resalta || []) {
      if (h.a <= 0) continue;
      ctx.globalAlpha = h.a;
      ctx.lineWidth = 2.6 * px;
      ctx.strokeStyle = acc;
      ctx.fillStyle = acc;
      for (const p of h.p) if (C.geo[p]) {
        ctx.globalAlpha = h.a * 0.35; ctx.fill(C.geo[p].p, "evenodd");
        ctx.globalAlpha = h.a; ctx.stroke(C.geo[p].p);
      }
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const P = (lon, lat) => [X(lon) * v.s + v.ox, Y(lat) * v.s + v.oy];
    const base = Math.max(11, Math.min(W, H) * 0.024);
    if (capas.cisternas && capas.cisternas.a > 0) {
      ctx.globalAlpha = capas.cisternas.a;
      ctx.fillStyle = "#87b9ea";
      const r = Math.max(2.2, base * 0.2);
      for (const [lon, lat] of capas.cisternas.lista) { const [x, y] = P(lon, lat); ctx.fillRect(x - r, y - r, 2 * r, 2 * r); }
    }
    if (capas.pubs && capas.pubs.a > 0) {
      const q = capas.pubs;
      ctx.fillStyle = acc;
      for (const [lon, lat, dia, n] of q.lista) {
        const e = Math.max(0, Math.min(1, (q.dia - dia) / 1.5));
        if (e <= 0) continue;
        const [x, y] = P(lon, lat), r = Math.max(2, base * 0.12) * Math.sqrt(n) * (0.6 + 0.4 * e);
        ctx.globalAlpha = q.a * 0.55 * e;
        ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
      }
    }
    for (const h of capas.resalta || []) if (h.a > 0 && h.t) {
      const [x, y] = P(h.lon, h.lat);
      ctx.textAlign = "center";
      etiqueta(ctx, x, y, h.t, "#f4f4f4", base * 1.05, h.a);
    }
    for (const p of capas.puntos || []) {
      if (p.a <= 0) continue;
      const [x, y] = P(p.lon, p.lat), r = base * (p.r || 0.34);
      ctx.globalAlpha = p.a;
      ctx.fillStyle = p.color || acc;
      ctx.strokeStyle = "rgba(12,12,12,.9)";
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      if (p.t) {
        ctx.textAlign = p.lado === "izq" ? "right" : "left";
        etiqueta(ctx, x + (p.lado === "izq" ? -1 : 1) * (r + base * 0.35), y + base * 0.35, p.t, p.color || acc, base * (p.tam || 0.9), p.a);
      }
    }
    ctx.globalAlpha = 1;
    ctx.textAlign = "left";
  }

  // the colonia under a stage point (CSS px), or -1
  const hit = document.createElement("canvas").getContext("2d");
  function colonia(W, H, cam, sx, sy) {
    if (!C.todas) return -1;
    const v = vista(W, H, cam);
    hit.setTransform(v.s, 0, 0, v.s, v.ox, v.oy);
    if (!hit.isPointInPath(C.todas, sx, sy, "evenodd")) return -1;
    for (let i = 0; i < C.geo.length; i++) if (hit.isPointInPath(C.geo[i].p, sx, sy, "evenodd")) return i;
    return -1;
  }

  // a stage point (CSS px) in map units
  function aMapa(W, H, cam, sx, sy) {
    const v = vista(W, H, cam);
    return [(sx - v.ox) / v.s, (sy - v.oy) / v.s];
  }

  window.MAPA = { X, Y, KM, cargar, cargarRios, cargarRelieve, dibujar, colonia, aMapa, vista, geo: C.geo, ZONAS };
})();
