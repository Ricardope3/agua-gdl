// The rotation map shared by /mapa and /avisos: SIAPA's colonias and zones from
// /colonias_siapa.topo.json (built by pipelines/siapa_mapa.py), decoded here without a library.
window.aguaMapa = (() => {
  "use strict";
  const DATA = "/colonias_siapa.topo.json";
  const COLORS = {
    light: { 1: "#008300", 2: "#2a78d6", 3: "#eda100", 4: "#1baf7a", 5: "#6250d6", 6: "#e87ba4", 7: "#e34948" },
    dark: { 1: "#008300", 2: "#3987e5", 3: "#c98500", 4: "#199e70", 5: "#9085e9", 6: "#d55181", 7: "#d94141" },
  };
  // Below this share of its area in a zone, a colonia only touches that zone's border.
  const BORDER = 15;
  const PREFIXES = ["COLONIA ", "COL ", "FRACCIONAMIENTO ", "FRACC ", "FRAC "];
  const MUNICIPIOS = { "SAN PEDRO TLAQUEPAQUE": "TLAQUEPAQUE", GDL: "GUADALAJARA" };

  const norm = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toUpperCase().replace(/[^A-Z0-9]+/g, " ").trim();
  // fold normalizes like the API's colonia index: norm plus the usual prefixes dropped.
  const fold = (s) => {
    const n = norm(s);
    const p = PREFIXES.find((x) => n.startsWith(x));
    return p ? n.slice(p.length) : n;
  };
  const municipioKey = (m) => {
    const k = norm(m);
    return MUNICIPIOS[k] || k;
  };
  const joinES = (items) => items.length < 2 ? items.join("") : items.slice(0, -1).join(", ") + " y " + items[items.length - 1];
  const zonesOf = (s) => s ? s.split(",").map(Number) : [];

  // zones(props) reads z and p: all the colonia's zones by share of its area inside them, the ones it is
  // really in (main), the ones it only borders, and whether it is split between zones.
  function zones(props) {
    const zs = zonesOf(props.z);
    const shares = new Map();
    if (props.p) {
      for (const z of zs) shares.set(z, 0);
      for (const part of props.p.split(",")) {
        const [z, pct] = part.split(":");
        if (z) shares.set(Number(z), Number(pct));
      }
    }
    if (zs.length < 2 || !shares.size) return { all: zs, main: zs, border: [], split: zs.length > 1, shares };
    const all = [...zs].sort((a, b) => shares.get(b) - shares.get(a));
    const main = all.filter((z, i) => i === 0 || shares.get(z) >= BORDER);
    const border = all.filter((z) => !main.includes(z));
    return { all, main, border, split: main.length > 1, shares };
  }
  const zoneWord = (zs) => (zs.length > 1 ? "zonas " : "zona ") + joinES(zs.map(String));
  // theZones: "la zona 6" · "las zonas 5 y 6".
  const theZones = (zs) => (zs.length > 1 ? "las " : "la ") + zoneWord(zs);
  const borderWord = (zs) => `al límite con ${theZones(zs)}`;
  // label: "Zona 6" · "Zonas 5 y 6" · "Zona 6, al límite con la zona 5" · "Fuera de la rotación".
  function label(props) {
    const z = zones(props);
    if (!z.all.length) return "Fuera de la rotación";
    const main = zoneWord(z.main);
    return main.charAt(0).toUpperCase() + main.slice(1) + (z.border.length ? `, ${borderWord(z.border)}` : "");
  }
  // describe: the sentence a card shows above the zones, or null for a plain single-zone colonia.
  function describe(props) {
    const z = zones(props);
    if (z.all.length < 2) return null;
    // f: the percent of this outline outside every zone; p splits only the rest. A colonia can be
    // drawn in several outlines (EL TAPATIO), so the sentence speaks of the one marked on the map
    const out = Number(props.f) || 0;
    const real = (zone) => out ? Math.max(1, Math.round(z.shares.get(zone) * (100 - out) / 100)) : Math.round(z.shares.get(zone));
    const gap = out ? ` Cerca del ${out} % de la superficie marcada en el mapa queda fuera de las zonas que dibuja el SIAPA. Si tu calle queda fuera, confírmalo con el SIAPA.` : "";
    if (z.split) {
      const pct = z.shares.size ? ` (más o menos ${joinES(z.main.map((zone) => `${real(zone)} %`))} de su superficie)` : "";
      return `Esta colonia queda repartida entre las ${zoneWord(z.main)}${pct}. Mira en el mapa de qué lado del límite entre zonas queda tu casa, o usa tu ubicación.`
        + (z.border.length ? ` También toca el límite de ${theZones(z.border)}.` : "") + gap;
    }
    return `Esta colonia está en ${theZones(z.main)}, ${borderWord(z.border)}. Si vives junto a ese límite, revisa también los días de ${z.border.length > 1 ? "esas zonas" : `la zona ${z.border[0]}`}.` + gap;
  }

  // TopoJSON → GeoJSON. Arcs are delta-encoded and quantized; a negative index is the arc
  // reversed, and consecutive arcs share their junction point, which is pushed only once.
  function decode(topo) {
    const [sx, sy] = topo.transform.scale;
    const [tx, ty] = topo.transform.translate;
    const arcs = topo.arcs.map((arc) => {
      let x = 0, y = 0;
      return arc.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; });
    });
    const ring = (idx) => {
      const pts = [];
      for (const i of idx) {
        const a = i < 0 ? arcs[~i].slice().reverse() : arcs[i];
        if (pts.length) pts.pop();
        for (const p of a) pts.push(p);
      }
      return pts;
    };
    const geometry = (g) => g.type === "Polygon"
      ? { type: "Polygon", coordinates: g.arcs.map(ring) }
      : { type: "MultiPolygon", coordinates: g.arcs.map((poly) => poly.map(ring)) };
    const features = (name) => topo.objects[name].geometries.map((g, i) => ({ type: "Feature", id: i, properties: g.properties, geometry: geometry(g) }));
    return { colonias: features("colonias"), zonas: features("zonas"), meta: topo.meta || {} };
  }
  const inRing = ([x, y], ring) => {
    let hit = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [x1, y1] = ring[i], [x2, y2] = ring[j];
      if ((y1 > y) !== (y2 > y) && x < (x2 - x1) * (y - y1) / (y2 - y1) + x1) hit = !hit;
    }
    return hit;
  };
  // contains(f, [lng, lat]).
  const contains = (f, pt) => (f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates)
    .some((rings) => inRing(pt, rings[0]) && !rings.slice(1).some((r) => inRing(pt, r)));

  let loading = null;
  function load() {
    if (!loading) {
      loading = fetch(DATA).then((r) => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }).then(decode);
      loading.catch(() => { loading = null; });
    }
    return loading;
  }
  // find: the colonias drawn under a name from SIAPA's list, in that municipio when given.
  function find(colonias, name, municipio) {
    const n = fold(name);
    const m = municipio ? municipioKey(municipio) : null;
    return colonias.filter((f) => fold(f.properties.n) === n && (!m || f.properties.m.split(/\s+y\s+/i).some((x) => municipioKey(x) === m)));
  }

  function tiles(L, map) {
    map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);
  }
  const node = (tag, className, text) => {
    const n = document.createElement(tag);
    if (className) n.className = className;
    if (text != null) n.textContent = text;
    return n;
  };

  // draw puts the zones and every colonia on map. opts: dark, days(zone) → text or null,
  // onClick(feature, event). Returns the layers, the home bounds, highlight helpers and
  // setDark(dark), which recolours all of it when the visitor switches the theme.
  function draw(L, map, { colonias, zonas }, opts = {}) {
    let dark = !!opts.dark;
    const color = (z) => COLORS[dark ? "dark" : "light"][z] || "#888888";
    const edge = () => dark ? "#0b1a24" : "#1f2d3a";
    const faint = () => dark ? "#9bb8ca" : "#6b7f8c";
    const ink = () => dark ? "#f0f9ff" : "#0c1e2c";
    const halo = () => dark ? "#06141d" : "#ffffff";
    let focus = null;
    const zoneStyle = (f) => {
      const z = f.properties.z;
      const dim = focus && focus !== z;
      return { color: color(z), weight: dim ? 1 : 2, fillColor: color(z), fillOpacity: dim ? 0.04 : 0.16 };
    };
    const zoneLayer = L.geoJSON({ type: "FeatureCollection", features: zonas }, { interactive: false, style: zoneStyle }).addTo(map);
    const home = zoneLayer.getBounds().pad(0.04);
    const coloniaStyle = (f) => {
      const z = zones(f.properties);
      if (!z.all.length) return { color: faint(), weight: 0.8, fillColor: "#000000", fillOpacity: focus ? 0 : 0.02, dashArray: null };
      const dim = focus && !z.all.includes(focus);
      return { color: dim ? faint() : edge(), weight: dim ? 0.6 : 1, fillColor: color(z.main[0]), fillOpacity: dim ? 0.04 : 0.3, dashArray: z.split ? "4 3" : null };
    };
    const tip = (f) => {
      const p = f.properties;
      const z = zones(p);
      const el = node("span", "", `${p.n} · ${String(p.m).replace(/San Pedro Tlaquepaque/g, "Tlaquepaque")}`);
      if (!z.all.length) {
        el.append(node("span", "sub", "Fuera de la rotación"));
        return el;
      }
      for (const zone of z.main) {
        const line = node("span", "sub");
        const dot = node("span", "dot");
        dot.style.setProperty("--zc", color(zone));
        const days = opts.days && opts.days(zone);
        line.append(dot, `Zona ${zone}` + (days ? `: ${days}` : ""));
        el.append(line);
      }
      if (z.border.length) el.append(node("span", "sub", borderWord(z.border).replace(/^al/, "Al")));
      return el;
    };
    const coloniaLayer = L.geoJSON({ type: "FeatureCollection", features: colonias }, {
      renderer: L.canvas({ padding: 0.5 }),
      style: coloniaStyle,
      onEachFeature: (f, layer) => {
        layer.bindTooltip(() => tip(f), { sticky: true, className: "map-label" });
        layer.on("click", (e) => { if (opts.onClick) opts.onClick(f, e); });
        layer.on("mouseover", () => layer.setStyle({ weight: 2, fillOpacity: 0.5 }));
        layer.on("mouseout", () => coloniaLayer.resetStyle(layer));
      },
    }).addTo(map);
    let marks = [];
    // highlight outlines f over everything; label (text) floats above it.
    function highlight(f, label) {
      const gj = { type: "Feature", geometry: f.geometry, properties: {} };
      const under = L.geoJSON(gj, { interactive: false, style: { color: halo(), weight: 9, fill: false } });
      const over = L.geoJSON(gj, { interactive: false, style: { color: ink(), weight: 4, fill: false } });
      const group = L.featureGroup([under, over]).addTo(map);
      if (label) {
        const b = group.getBounds();
        const t = L.tooltip({ permanent: true, direction: "top", className: "map-label" }).setLatLng([b.getNorth(), b.getCenter().lng]).setContent(node("span", "", label)).addTo(map);
        group.on("remove", () => t.remove());
      }
      marks.push({ group, under, over });
      return group;
    }
    function clearHighlights() {
      for (const m of marks) m.group.remove();
      marks = [];
    }
    function setFocus(z) {
      focus = z;
      zoneLayer.setStyle(zoneStyle);
      coloniaLayer.setStyle(coloniaStyle);
    }
    function setDark(d) {
      dark = d;
      zoneLayer.setStyle(zoneStyle);
      coloniaLayer.setStyle(coloniaStyle);
      for (const m of marks) {
        m.under.setStyle({ color: halo() });
        m.over.setStyle({ color: ink() });
      }
    }
    return { zoneLayer, coloniaLayer, home, color, get ink() { return ink(); }, get halo() { return halo(); }, highlight, clearHighlights, setFocus, setDark };
  }

  const icon = (name) => {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "i");
    svg.setAttribute("aria-hidden", "true");
    const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    use.setAttribute("href", `/icons.svg?v=6#${name}`);
    svg.append(use);
    return svg;
  };
  // cross is a plain × for closing: the sprite's "x" is the X (Twitter) logo used on /exige.
  const cross = () => {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "i");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", "M6 6l12 12M18 6L6 18");
    svg.append(path);
    return svg;
  };
  // card builds the colonia card the pages float over the map (an <aside class="card">).
  // o: title, subtitle, sentence (a warning above the zones, or null), main (zones the
  // colonia is in), side (zones it only borders), extra (zones the other source gives) with
  // extraNote, days(z) → text or null, next(z) → ISO date or null, noCuts(z) → its calendar has no days, dateES(iso), color(z),
  // links(z) → nodes for the buttons, note (text or node), onClose().
  function card(o) {
    const c = node("aside", "card");
    const close = node("button", "close");
    close.type = "button";
    close.setAttribute("aria-label", "Cerrar");
    close.append(cross());
    close.addEventListener("click", () => { if (o.onClose) o.onClose(); });
    c.append(close, node("h2", "", o.title), node("p", "where", o.subtitle));
    const zbox = (z, side) => {
      const box = node("div", side ? "zbox side" : "zbox");
      box.style.setProperty("--zc", o.color(z));
      const days = o.days(z);
      box.append(node("p", "zn", side ? `Zona ${z} · al otro lado del límite` : `Zona ${z}`), node("p", "zd", days || "No pudimos cargar los días"));
      const next = o.next(z);
      if (next) {
        const line = node("p", "next");
        line.append(icon("calendar"), " Próximo racionamiento: ", node("strong", "", o.dateES(next)));
        box.append(line);
      } else if (o.noCuts && o.noCuts(z)) box.append(node("p", "next", "Es lo que dice el calendario del SIAPA; no confirma que haya agua todos los días."));
      return box;
    };
    const main = o.main || [], side = o.side || [], extra = o.extra || [];
    if (!main.length) {
      const out = node("div", "zbox");
      out.append(node("p", "zn", "Fuera de la rotación"), node("p", "zd", "Según el mapa del SIAPA, aquí no toca racionamiento."));
      c.append(out);
    }
    if (o.sentence) c.append(node("p", "warn", o.sentence));
    for (const z of main) c.append(zbox(z, false));
    for (const z of side) c.append(zbox(z, true));
    if (o.extraNote) c.append(node("p", "warn", o.extraNote));
    for (const z of extra) c.append(zbox(z, false));
    const all = [...main, ...side, ...extra];
    if (all.length && o.links) {
      const sub = node("div", "subscribe");
      for (const z of all) sub.append(...o.links(z));
      c.append(sub);
    }
    if (o.note) c.append(typeof o.note === "string" ? node("p", "note", o.note) : o.note);
    return c;
  }

  // recenter(L, map, go, position): a button beside the zoom buttons that brings the map back to
  // where it started; go() does the moving, since each page starts somewhere else.
  function recenter(L, map, go, position = "bottomright") {
    const Ctl = L.Control.extend({
      onAdd() {
        const bar = L.DomUtil.create("div", "leaflet-bar leaflet-control-centrar");
        const a = L.DomUtil.create("a", "", bar);
        a.href = "#";
        a.title = "Volver a centrar el mapa";
        a.setAttribute("role", "button");
        a.setAttribute("aria-label", a.title);
        a.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" style="vertical-align:-4px" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.5" fill="currentColor"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>';
        L.DomEvent.disableClickPropagation(bar);
        L.DomEvent.on(a, "click", (e) => { L.DomEvent.preventDefault(e); go(); });
        return bar;
      },
    });
    return new Ctl({ position }).addTo(map);
  }

  // pinch makes a trackpad pinch (ctrl + wheel in Chrome, Edge and Firefox) follow the fingers, as Leaflet's
  // own touch pinch does: Leaflet's wheel handler drops each step that arrives while a zoom animates, so a
  // pinch crawled. Mid-gesture the map only moves (cheap CSS transforms); 200 ms after the last step it
  // settles where it is, unsnapped, and redraws. Uses Leaflet 1.9.4 internals, pinned in vendor/.
  function pinch(map) {
    const box = map.getContainer();
    // ours: the settling animation is this handler's; cut: when it last ended one early. Leaflet's own
    // 250 ms timer for a cut animation still fires, so the next settle waits it out instead of being ended by it.
    let start = null, zoom = 0, center = null, end = 0, frame = 0, ours = false, cut = 0;
    map.on("zoomend", () => { ours = false; });
    const finish = () => {
      if (!start) return;
      const wait = cut + 260 - Date.now();
      if (wait > 0) { end = setTimeout(finish, wait); return; }
      cancelAnimationFrame(frame);
      start = null;
      // No snapping to zoomSnap: the map stays at the zoom the fingers left it at, instead of jumping.
      map._animateZoom(center, zoom, true, true);
      ours = true;
    };
    box.addEventListener("wheel", (e) => {
      if (!e.ctrlKey) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      // A pinch that resumes while the last one settles ends that animation instead of being dropped.
      if (map._animatingZoom) {
        if (!ours) return;
        cut = Date.now();
        map._onZoomTransitionEnd();
      }
      const at = map.mouseEventToContainerPoint(e);
      if (!start) {
        map._stop();
        start = { zoom: map.getZoom(), anchor: map.containerPointToLatLng(at), half: map.getSize().divideBy(2) };
        zoom = start.zoom;
        map._moveStart(true, false);
      }
      const dy = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1);
      zoom = Math.min(Math.max(zoom - dy / (100 * Math.LN2), map.getMinZoom()), map.getMaxZoom());
      center = map.unproject(map.project(start.anchor, zoom).subtract(at.subtract(start.half)), zoom);
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => map._move(center, zoom, { pinch: true, round: false }));
      clearTimeout(end);
      end = setTimeout(finish, 200);
    }, { capture: true, passive: false });
  }

  // oneTip keeps one hover label open on map. Leaflet 1.9.4 opens the tooltip of a marker the pointer
  // crossed mid-drag once the map stops, wherever the pointer is by then, and it stayed beside the next one.
  function oneTip(map) {
    const open = new Set(), hover = matchMedia("(hover: hover)").matches, box = map.getContainer();
    // Where the pointer is, hit-tested afresh (:hover lags while the map glides); pointerover since mouseover comes first.
    let at = null;
    for (const type of ["pointerover", "pointermove"]) box.addEventListener(type, (e) => { at = [e.clientX, e.clientY]; }, { capture: true, passive: true });
    box.addEventListener("pointerleave", () => { at = null; });
    map.on("tooltipclose", ({ tooltip: t }) => open.delete(t));
    map.on("tooltipopen", ({ tooltip: t }) => {
      if (t.options.permanent) return;
      open.add(t);
      queueMicrotask(() => {
        if (!t.isOpen()) return;
        const el = t._source && t._source.getElement && t._source.getElement();
        if (hover && el && !el.matches(":focus") && !(at && el.contains(document.elementFromPoint(at[0], at[1])))) { t.close(); return; }
        for (const o of open) if (o !== t) o.close();
      });
    });
  }

  // cisternas puts the community water points from /cisternas.json on map, in a pane above the colonias,
  // with a «Cisternas» switch at position: a drop where an official map gives the spot, and at the
  // colonia's centre where a source names only the colonia (a hollow drop, also for an «aprox» address).
  // opts.control false (the /cisternas page) skips the switch: the drops are the page's content.
  function cisternas(L, map, position = "topright", opts = {}) {
    map.createPane("cisternas").style.zIndex = 590;
    // Below CERCA the drops shrink, so a cluster of them doesn't hide the colonias and badges beneath.
    const CERCA = 13;
    const drop = (solid, small) => L.divIcon({
      className: "cisterna-ico",
      iconSize: small ? [12, 15] : [22, 28],
      iconAnchor: small ? [6, 14] : [11, 26],
      popupAnchor: small ? [0, -12] : [0, -22],
      tooltipAnchor: small ? [0, -14] : [0, -26],
      html: `<svg viewBox="0 0 22 28" width="${small ? 12 : 22}" height="${small ? 15 : 28}" aria-hidden="true"><path d="M11 2C11 2 3 11.5 3 17a8 8 0 0 0 16 0C19 11.5 11 2 11 2z" fill="${solid ? "#0284c7" : "#ffffff"}" stroke="${solid ? "#ffffff" : "#0284c7"}" stroke-width="2.2"${solid ? "" : ' stroke-dasharray="3 2"'}/></svg>`,
    });
    const layer = L.layerGroup();
    const small = () => map.getZoom() < CERCA;
    // The drop's name for screen readers (the svg is aria-hidden), set again whenever its icon is swapped.
    const named = (m) => { const n = m.getElement(); if (n && m.options.label) { n.setAttribute("role", "img"); n.setAttribute("aria-label", m.options.label); } };
    let wasSmall = small();
    map.on("zoomend", () => {
      if (small() === wasSmall) return;
      wasSmall = small();
      layer.eachLayer((m) => { m.setIcon(drop(m.options.solid, wasSmall)); named(m); });
    });
    const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
    fetch("/cisternas.json").then((r) => r.ok ? r.json() : Promise.reject(r.status)).then((d) => {
      const src = (k) => { const f = d.fuentes[k]; return `<a href="${f.url}" target="_blank" rel="noopener">${esc(f.titulo)}</a>` + (f.mapa ? ` · <a href="${f.mapa}" target="_blank" rel="noopener">mapa oficial</a>` : ""); };
      const foot = '<br><a href="/pipas" target="_top">Cómo pedir una pipa</a>';
      // On hover (pointer devices only) the same information, without links, in the pages' map-label card;
      // the native title is gone, since it showed late and in the system's style.
      const hover = matchMedia("(hover: hover)").matches;
      const tip = (m, head, lines) => {
        m.options.label = head.replace(/<[^>]*>/g, "");
        m.on("add", () => named(m));
        if (!hover) return m;
        m.bindTooltip(`${head}${lines.map((x) => `<span class="sub">${x}</span>`).join("")}`, { direction: "top", className: "map-label gota" });
        m.on("popupopen", () => m.closeTooltip());
        m.on("tooltipopen", () => { if (m.isPopupOpen()) m.closeTooltip(); });
        return m;
      };
      const APROX = "Ubicación aproximada: la fuente no da el punto exacto.";
      const srcText = (k) => esc(d.fuentes[k].titulo);
      wasSmall = small();
      for (const x of d.puntos) {
        tip(L.marker([x.lat, x.lon], { pane: "cisternas", icon: drop(!x.aprox, small()), solid: !x.aprox, keyboard: false }),
          x.capa === "SIAPA" ? "Punto de agua (capa «SIAPA» del mapa)" : "Cisterna comunitaria",
          [`${esc(x.lugar || "Sin dirección publicada")}, ${esc(x.municipio)}`, ...(x.aprox ? [APROX] : []), `Fuente: ${srcText(x.fuente)}`])
          .bindPopup(`<b>${x.capa === "SIAPA" ? "Punto de agua (capa «SIAPA» del mapa)" : "Cisterna comunitaria"}</b><br>${esc(x.lugar || "Sin dirección publicada")}, ${esc(x.municipio)}${x.aprox ? `<br>${APROX}` : ""}<br>Fuente: ${src(x.fuente)}${foot}`)
          .addTo(layer);
      }
      for (const x of d.colonias) {
        tip(L.marker(x.centro, { pane: "cisternas", icon: drop(false, small()), solid: false, keyboard: false }),
          `Cisterna comunitaria en ${esc(x.nombre)}, ${esc(x.municipio)}`,
          [`${x.lugar ? esc(x.lugar) + ". " : ""}Ubicación aproximada: centro de la colonia.`, `Fuente: ${srcText(x.fuente)}`])
          .bindPopup(`<b>Cisterna comunitaria en ${esc(x.nombre)}, ${esc(x.municipio)}</b><br>${x.lugar ? esc(x.lugar) + ". " : ""}Ubicación aproximada: centro de la colonia.<br>Fuente: ${src(x.fuente)}${foot}`)
          .addTo(layer);
      }
      layer.addTo(map);
      if (opts.control === false) return;
      const Ctl = L.Control.extend({
        onAdd() {
          const bar = L.DomUtil.create("div", "leaflet-bar leaflet-control-cisternas");
          const a = L.DomUtil.create("a", "", bar);
          a.href = "#";
          a.innerHTML = '<svg viewBox="0 0 22 28" width="14" height="18" aria-hidden="true" style="vertical-align:-4px"><path d="M11 2C11 2 3 11.5 3 17a8 8 0 0 0 16 0C19 11.5 11 2 11 2z" fill="#0284c7"/></svg>';
          a.setAttribute("role", "button");
          a.setAttribute("aria-pressed", "true");
          a.title = "Cisternas comunitarias: mostrar u ocultar";
          a.setAttribute("aria-label", a.title);
          L.DomEvent.disableClickPropagation(bar);
          L.DomEvent.on(a, "click", (e) => {
            L.DomEvent.preventDefault(e);
            const on = !map.hasLayer(layer);
            on ? layer.addTo(map) : layer.remove();
            a.setAttribute("aria-pressed", String(on));
          });
          return bar;
        },
      });
      new Ctl({ position }).addTo(map);
    }).catch(() => {});
    return layer;
  }

  return { DATA, BORDER, COLORS, recenter, norm, fold, joinES, zonesOf, zones, label, describe, borderWord, zoneWord, theZones, decode, contains, load, find, tiles, draw, card, icon, cross, cisternas, pinch, oneTip };
})();
