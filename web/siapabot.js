// Shared data and drawing for /siapabot-reportes and its noindex versions: the «Falta de agua» reports that SIAPA
// and the Ayuntamientos of Zapopan and Guadalajara delivered through the PNT, from /datos/siapabot-reportes.json
// (pipelines/siapabot_reportes.py). Uses NC.alVer, NC.quieto and NC.esc from nocuadra-lab.js.
(() => {
  const SB = (window.SB = {});
  const NS = "http://www.w3.org/2000/svg";
  const fmt = (n) => Number(n).toLocaleString("es-MX");
  SB.fmt = fmt;
  let datos = null;
  SB.datos = () => (datos ||= fetch("/datos/siapabot-reportes.json")
    .then((r) => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
    .catch((e) => { datos = null; throw e; }));
  const MESES = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sep.", "oct.", "nov.", "dic."];
  SB.dia = (iso) => { const [, m, d] = iso.split("-"); return `${+d} ${MESES[+m - 1]}`; };
  SB.diaLargo = (iso) => new Date(iso + "T12:00:00Z").toLocaleDateString("es-MX", { timeZone: "UTC", weekday: "long", day: "numeric", month: "long" });
  SB.MUN = { Z: "Zapopan", G: "Guadalajara" };
  const el = (tag, attrs = {}, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (parent) parent.appendChild(e);
    return e;
  };
  // Plays fn when the box shows (or at once with reduced motion) and replays it on return.
  const alVer = (caja, anima, final) => { if (NC.quieto()) final(); else NC.alVer(caja, anima, 0.3, final); };
  SB.falla = (caja) => { caja.innerHTML = '<p class="note" role="status">No pudimos cargar los datos. Intenta de nuevo en unos minutos.</p>'; };

  // A table behind each chart, for screen readers and anyone who wants the numbers.
  const tabla = (caja, titulo, cabeza, filas) => {
    const d = document.createElement("details");
    d.className = "tabla";
    d.innerHTML = `<summary>${NC.esc(titulo)}</summary><div class="tabla-scroll"><table><thead><tr>${cabeza.map((c) => `<th scope="col">${NC.esc(c)}</th>`).join("")}</tr></thead><tbody>${filas.map((f) => `<tr>${f.map((c, i) => (i ? `<td>${NC.esc(c)}</td>` : `<th scope="row">${NC.esc(c)}</th>`)).join("")}</tr>`).join("")}</tbody></table></div>`;
    caja.appendChild(d);
  };

  // Reports by day as a mirror: Zapopan above the line, Guadalajara below, the SIAPA channel in blue and the
  // list's other channels in green. o.hasta (day index) draws only up to that day; o.marca shades a window.
  SB.espejo = (caja, d, o = {}) => {
    caja.innerHTML = "";
    caja.classList.add("serie", "espejo");
    const n = d.dias.length, W = 720, H = 380, izq = 44, der = 8, mitad = (H - 20) / 2, alto = mitad - 24;
    const tot = (m, i) => d.serie[m].siapa[i] + d.serie[m].otros[i];
    const max = Math.max(...d.dias.map((_, i) => Math.max(tot("Zapopan", i), tot("Guadalajara", i))));
    const tope = Math.ceil(max / 250) * 250;
    const y = (v) => (v / tope) * alto;
    const paso = (W - izq - der) / n, ancho = Math.max(2, paso - 3);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": o.etiqueta || "Reportes por día: Zapopan arriba, Guadalajara abajo" }, caja);
    if (o.marca) {
      const [a, b] = o.marca.map((x) => d.dias.indexOf(x));
      el("rect", { x: izq + a * paso - 1, y: 4, width: (b - a + 1) * paso, height: H - 28, class: "ventana" }, svg);
    }
    for (const v of [tope / 2, tope]) {
      for (const s of [-1, 1]) {
        el("line", { x1: izq, x2: W - der, y1: mitad - s * y(v), y2: mitad - s * y(v), class: "gl" }, svg);
        el("text", { x: izq - 6, y: mitad - s * y(v) + 4, "text-anchor": "end" }, svg).textContent = fmt(v);
      }
    }
    const barras = [];
    d.dias.forEach((dia, i) => {
      const x = izq + i * paso + 1.5;
      for (const [m, s] of [["Zapopan", -1], ["Guadalajara", 1]]) {
        const a = y(d.serie[m].siapa[i]), b = y(d.serie[m].otros[i]);
        const g = el("g", { class: "dia", style: `--i:${i}` }, svg);
        // Each half grows away from the middle line.
        g.style.transformOrigin = `0 ${mitad}px`;
        if (a) el("rect", { x, width: ancho, y: s < 0 ? mitad - a : mitad, height: a, class: "uno" }, g);
        if (b) el("rect", { x, width: ancho, y: s < 0 ? mitad - a - b : mitad + a, height: b, class: "otro" }, g);
        g.dataset.i = i;
        barras.push(g);
      }
    });
    el("line", { x1: izq, x2: W - der, y1: mitad, y2: mitad, class: "base" }, svg);
    el("text", { x: izq + 4, y: 16, class: "mun-et" }, svg).textContent = "Zapopan";
    el("text", { x: izq + 4, y: H - 26, class: "mun-et" }, svg).textContent = "Guadalajara";
    for (const i of [0, ...d.dias.map((x, j) => (x.endsWith("-01") || x.endsWith("-15") ? j : -1)).filter((j) => j > 0), n - 1]) {
      el("text", { x: izq + i * paso + paso / 2, y: H - 4, "text-anchor": "middle", class: "fecha" }, svg).textContent = SB.dia(d.dias[i]);
    }
    tabla(caja, "Ver la tabla por día", ["Día", "Zapopan: canal «SIAPA»", "Zapopan: otros canales", "Guadalajara: canal «API-SIAPA»", "Guadalajara: otros canales"],
      d.dias.map((x, i) => [SB.diaLargo(x), fmt(d.serie.Zapopan.siapa[i]), fmt(d.serie.Zapopan.otros[i]), fmt(d.serie.Guadalajara.siapa[i]), fmt(d.serie.Guadalajara.otros[i])]));
    const hasta = (k) => barras.forEach((g) => g.classList.toggle("si", +g.dataset.i <= k));
    const final = () => { caja.classList.remove("crece"); hasta(n - 1); };
    const anima = () => { caja.classList.add("crece"); hasta(-1); requestAnimationFrame(() => requestAnimationFrame(() => hasta(o.hasta ?? n - 1))); };
    if (o.alVer !== false) alVer(caja, anima, final); else { final(); caja.classList.add("corte"); }
    return { anima, final, hasta };
  };

  // Both municipios' colonias on the SIAPA's map, coloured by reports. pinta(k) shows the reports up to day k
  // (null: all). A colonia no report names is only outlined, never shown as having water.
  const CORTES = [1, 5, 25, 100, 250];
  const RAMPA = { light: ["#b7d3f6", "#6da7ec", "#2a78d6", "#1c5cab", "#0d366b"], dark: ["#184f95", "#256abf", "#3987e5", "#6da7ec", "#b7d3f6"] };
  const oscuro = () => (window.aguaDark ? window.aguaDark() : matchMedia("(prefers-color-scheme: dark)").matches);
  const clase = (n) => CORTES.reduce((c, x, i) => (n >= x ? i : c), 0);
  SB.rampa = () => RAMPA[oscuro() ? "dark" : "light"];
  SB.leyenda = (ul) => {
    if (!ul) return;
    ul.classList.add("limpia");
    ul.innerHTML = `<li class="escala"><b>Reportes por colonia</b><span class="rampa-ley">${SB.rampa().map((c) => `<i style="background:${c}"></i>`).join("")}</span><span class="ets">${CORTES.map((x) => `<span>${x}</span>`).join("")}</span></li>` +
      `<li class="sin"><span class="sw" style="background:${SB.base()}"></span>Ningún reporte la nombra así</li>`;
  };
  // Shared by the maps: no street map under the data, neutral colonias, and named labels with a halo.
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  SB.base = () => (oscuro() ? "#1e2433" : "#eef0f4");
  SB.borde = () => (oscuro() ? "#141a28" : "#ffffff");
  SB.titulo = (s) => s.toLowerCase().replace(/(^|\s)(\S)/g, (x, a, b) => a + b.toUpperCase()).replace(/ (De|Del|La|Las|Los|El|Y)(?= )/g, (x) => x.toLowerCase());
  SB.sinCalles = (map, caja) => {
    map.eachLayer((l) => { if (l instanceof L.TileLayer) map.removeLayer(l); });
    if (map.attributionControl) map.attributionControl.remove();  // no OSM tiles left to credit
    caja.classList.add("sin-calles");
  };
  // Where a colonia's label or spike stands: the middle of its largest polygon.
  SB.centros = (capa, de) => {
    const m = new Map();
    for (const l of capa.getLayers()) {
      const c = de(l.feature);
      if (!c) continue;
      const b = l.getBounds(), a = (b.getNorth() - b.getSouth()) * (b.getEast() - b.getWest());
      if (!m.has(c) || m.get(c).a < a) m.set(c, { a, p: b.getCenter() });
    }
    return new Map([...m].map(([c, v]) => [c, v.p]));
  };
  // Labels kept inside the frame; one that would overlap an earlier (higher-ranked) one is dropped.
  SB.rotulos = (map) => {
    const svg = L.svg({ padding: 0.2 }).addTo(map);
    const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
    g.setAttribute("class", "picos-mapa");
    svg._rootGroup.appendChild(g);
    return (items) => {
      g.innerHTML = "";
      const puestos = [], o0 = map.containerPointToLayerPoint([0, 0]), ancho = map.getSize().x;
      for (const [ll, txt] of items) {
        const pt = map.latLngToLayerPoint(ll), w = txt.length * 6.2;
        const x = Math.min(Math.max(pt.x, o0.x + w / 2 + 4), o0.x + ancho - w / 2 - 4), y = pt.y - 4;
        const caja = [x - w / 2, y - 12, x + w / 2, y + 2];
        if (puestos.some((b) => !(caja[2] < b[0] || caja[0] > b[2] || caja[3] < b[1] || caja[1] > b[3]))) continue;
        puestos.push(caja);
        const tx = document.createElementNS("http://www.w3.org/2000/svg", "text");
        tx.setAttribute("x", x); tx.setAttribute("y", y); tx.setAttribute("class", "et-mapa");
        tx.textContent = txt;
        g.appendChild(tx);
      }
    };
  };
  SB.mapa = (caja, o = {}) => {
    const M = window.aguaMapa;
    const falla = () => { (caja.closest(".mapa-grande") || caja).hidden = true; if (o.aviso) { o.aviso.hidden = false; o.aviso.textContent = "No pudimos cargar el mapa."; } return null; };
    if (!M || !M.load || !window.L) return Promise.resolve(falla());
    const map = NC.mapa(caja, { preferCanvas: true, zoomSnap: 0.25 });
    if (!map) return Promise.resolve(null);
    SB.sinCalles(map, caja);
    map.setView([20.68, -103.37], 11);
    return Promise.all([SB.datos(), M.load()]).then(([d, { colonias }]) => {
      const por = { Z: new Map(), G: new Map() };
      for (const c of d.colonias) if (c.clave) por[c.m].set(c.clave, c);
      const de = (f) => {
        const ms = f.properties.m || "";
        return (ms.includes("Zapopan") && por.Z.get(M.fold(f.properties.n))) || (ms.includes("Guadalajara") && por.G.get(M.fold(f.properties.n))) || null;
      };
      let hasta = null;
      const cuenta = (c) => (!c ? 0 : hasta === null ? c.reportes : c.dias.reduce((s, [i, n]) => (i <= hasta ? s + n : s), 0));
      const estilo = (f) => {
        const n = cuenta(de(f));
        return { color: SB.borde(), weight: 0.6, opacity: 1, fillOpacity: 1, fillColor: n ? SB.rampa()[clase(n)] : SB.base() };
      };
      const texto = (f) => {
        const c = de(f), n = cuenta(c);
        const zs = [...M.zones(f.properties).main].sort((a, b) => a - b);
        const l = n
          ? [`${fmt(n)} ${n === 1 ? "reporte" : "reportes"}${hasta === null ? "" : " hasta el " + SB.dia(d.dias[hasta])}`, `${SB.MUN[c.m]} · ${zs.length ? (zs.length > 1 ? "zonas " : "zona ") + zs.join(" y ") : "sin zona en el mapa"}`]
          : ["Ningún reporte la nombra así", "(no quiere decir que haya tenido agua)"];
        return NC.esc(f.properties.n) + l.map((x) => `<span class="sub">${NC.esc(x)}</span>`).join("");
      };
      const touch = matchMedia("(hover: none)").matches;
      const feats = colonias.filter((f) => /Zapopan|Guadalajara/.test(f.properties.m || ""));
      const capa = L.geoJSON(feats, {
        style: estilo,
        onEachFeature: (f, l) => {
          if (touch) l.bindPopup(() => texto(f)); else l.bindTooltip(() => texto(f), { sticky: true, className: "map-label", direction: "top" });
          l.on("mouseover", () => { l.setStyle({ weight: 2, color: css("--fg") || "#111" }); l.bringToFront(); });
          l.on("mouseout", () => capa.resetStyle(l));
        },
      }).addTo(map);
      // The five colonias with the most reports (up to the chosen day) are named on the map.
      const centro = SB.centros(capa, de);
      const rotula = SB.rotulos(map);
      const nombra = () => rotula([...centro.keys()].filter(cuenta).sort((a, b) => cuenta(b) - cuenta(a)).slice(0, 5)
        .map((c) => [centro.get(c), `${SB.titulo(c.colonia)} · ${fmt(cuenta(c))}`]));
      map.on("zoomend moveend viewreset", nombra);
      const con = L.featureGroup(capa.getLayers().filter((l) => de(l.feature)));
      map.invalidateSize();
      map.fitBounds(con.getBounds(), { padding: [8, 8] });
      SB.leyenda(o.leyenda);
      nombra();
      document.addEventListener("tema", () => { capa.setStyle(estilo); SB.leyenda(o.leyenda); });
      return { map, d, pinta: (k) => { hasta = k; capa.setStyle(estilo); nombra(); } };
    }).catch((e) => { console.error(e); return falla(); });
  };

  // Version 5: one map, five ways to draw the same counts, in the data-journalism manner: no street map under the
  // data, every colonia of both municipios as a neutral shape, colour or spikes only where reports name it, the
  // five highest labelled. Spikes are tapered triangles (height ∝ value, fixed width at every zoom) drawn in one SVG
  // and redrawn on zoom; hovering a colonia's shape highlights its spike.
  const BIV = { light: ["#c9d0e0", "#b5c0da", "#6c83b5", "#b8d6be", "#90b2b3", "#567994", "#73ae80", "#5a9178", "#2a5a5b"],
    dark: ["#3a4560", "#4a5a86", "#6c83b5", "#3f6a4c", "#5e8a8c", "#6f9ac4", "#73ae80", "#8fc0a8", "#b9e0dc"] };
  const BIV_R = [1, 25, 100], BIV_S = [1, 7, 14], CORTES_R = [1, 4, 8, 12, 16];
  const paso = (n, cs) => cs.reduce((c, x, i) => (n >= x ? i : c), 0);
  SB.MODOS = {
    "relleno": { et: "Color: reportes", nota: "Cada colonia se pinta según cuántos reportes la nombran. Se lee de un vistazo, pero una colonia grande pesa más a la vista que una chica con los mismos reportes." },
    "relleno-racha": { et: "Color: días seguidos", nota: "Cada colonia se pinta según su racha más larga de días seguidos con reportes. Muestra dónde se repitieron los reportes, no cuántos fueron." },
    "picos": { et: "Picos: reportes", nota: "Un pico por colonia, más alto con más reportes. El tamaño de la colonia ya no pesa. Pasa el cursor por una colonia, o tócala, para ver su pico y su cuenta." },
    "picos-racha": { et: "Picos: días seguidos", nota: "La altura es la racha más larga, de 1 a 21 días. Los picos de Zapopan no pueden pasar de 21: su lista termina el 4 de noviembre." },
    "bivariado": { et: "Reportes × días seguidos", nota: "Dos medidas en un color: hacia la derecha más reportes, hacia arriba más días seguidos. La esquina de arriba a la derecha de la leyenda: muchos reportes durante muchos días." },
  };
  const titulo = SB.titulo;
  SB.mapas = (caja, o = {}) => {
    const M = window.aguaMapa;
    if (!M || !M.load || !window.L) { (caja.closest(".mapa-grande") || caja).hidden = true; return Promise.resolve(null); }
    const map = NC.mapa(caja, { zoomSnap: 0.25 });
    if (!map) return Promise.resolve(null);
    SB.sinCalles(map, caja);
    map.setView([20.68, -103.37], 11);
    return Promise.all([SB.datos(), M.load()]).then(([d, { colonias }]) => {
      const por = { Z: new Map(), G: new Map() };
      for (const c of d.colonias) if (c.clave) por[c.m].set(c.clave, c);
      const de = (f) => {
        const ms = f.properties.m || "";
        return (ms.includes("Zapopan") && por.Z.get(M.fold(f.properties.n))) || (ms.includes("Guadalajara") && por.G.get(M.fold(f.properties.n))) || null;
      };
      let modo = o.modo || "relleno";
      const picos = () => modo === "picos" || modo === "picos-racha";
      const base = SB.base, borde = SB.borde;
      const estilo = (f) => {
        const c = de(f), s = { color: borde(), weight: 0.6, opacity: 1, fillOpacity: 1, fillColor: base() };
        if (!c || picos()) return s;
        if (modo === "relleno") return { ...s, fillColor: SB.rampa()[clase(c.reportes)] };
        if (modo === "relleno-racha") return { ...s, fillColor: SB.rampa()[paso(c.racha[0], CORTES_R)] };
        return { ...s, fillColor: BIV[oscuro() ? "dark" : "light"][paso(c.racha[0], BIV_S) * 3 + paso(c.reportes, BIV_R)] };
      };
      const ficha = (c) => `${NC.esc(titulo(c.colonia))}<span class="sub">${fmt(c.reportes)} ${c.reportes === 1 ? "reporte" : "reportes"} · ${SB.MUN[c.m]}</span><span class="sub">${c.racha[0] === 1 ? "1 día" : c.racha[0] + " días seguidos"}, del ${SB.dia(d.dias[c.racha[1]])} al ${SB.dia(d.dias[c.racha[2]])}</span>`;
      const touch = matchMedia("(hover: none)").matches;
      const feats = colonias.filter((f) => /Zapopan|Guadalajara/.test(f.properties.m || ""));
      let foco = null;
      const capa = L.geoJSON(feats, {
        style: estilo,
        onEachFeature: (f, l) => {
          const c = de(f);
          const html = () => (c ? ficha(c) : NC.esc(f.properties.n) + '<span class="sub">Ningún reporte la nombra así</span><span class="sub">(no quiere decir que haya tenido agua)</span>');
          if (touch) l.bindPopup(html); else l.bindTooltip(html, { sticky: true, className: "map-label", direction: "top" });
          l.on("mouseover", () => { l.setStyle({ weight: 2, color: css("--fg") || "#111" }); l.bringToFront(); foco = c; dibuja(); });
          l.on("mouseout", () => { capa.resetStyle(l); foco = null; dibuja(); });
        },
      }).addTo(map);
      // Where a colonia's spike stands: the middle of its largest polygon.
      const centro = new Map();
      for (const l of capa.getLayers()) {
        const c = de(l.feature);
        if (!c) continue;
        const b = l.getBounds(), a = (b.getNorth() - b.getSouth()) * (b.getEast() - b.getWest());
        if (!centro.has(c) || centro.get(c).a < a) centro.set(c, { a, p: b.getCenter() });
      }
      const cs = [...centro.keys()].sort((a, b) => centro.get(b).p.lat - centro.get(a).p.lat);
      const valor = (c) => (modo === "picos-racha" ? c.racha[0] : c.reportes);
      // One SVG over the map for spikes and labels, redrawn whenever the view changes.
      const svg = L.svg({ padding: 0.2 }).addTo(map);
      const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
      g.setAttribute("class", "picos-mapa");
      svg._rootGroup.appendChild(g);
      const ALTO = () => Math.min(140, map.getSize().y * 0.3), ANCHO = 7;
      function dibuja() {
        g.innerHTML = "";
        const etiquetas = [];
        if (picos()) {
          const max = Math.max(...cs.map(valor)), h0 = ALTO();
          const top = cs.slice().sort((a, b) => valor(b) - valor(a)).slice(0, 5);
          for (const c of cs) {
            const pt = map.latLngToLayerPoint(centro.get(c).p), h = Math.max(2, (valor(c) / max) * h0);
            const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
            path.setAttribute("d", `M${pt.x - ANCHO / 2},${pt.y}L${pt.x},${pt.y - h}L${pt.x + ANCHO / 2},${pt.y}Z`);
            path.setAttribute("class", "pico" + (modo === "picos-racha" && c.m === "Z" ? " z" : "") + (foco === c ? " foco" : ""));
            g.appendChild(path);
            if (top.includes(c) || foco === c) etiquetas.push([c, pt.x, pt.y - h - 6, `${titulo(c.colonia)} · ${fmt(valor(c))}${modo === "picos-racha" ? " días" : ""}`]);
          }
        } else if (modo !== "bivariado") {
          const top = cs.slice().sort((a, b) => (modo === "relleno-racha" ? b.racha[0] - a.racha[0] || b.reportes - a.reportes : b.reportes - a.reportes)).slice(0, 5);
          for (const c of top) { const pt = map.latLngToLayerPoint(centro.get(c).p); etiquetas.push([c, pt.x, pt.y - 4, `${titulo(c.colonia)} · ${fmt(modo === "relleno-racha" ? c.racha[0] : c.reportes)}${modo === "relleno-racha" ? " días" : ""}`]); }
        }
        // Labels: kept inside the frame; one that would overlap an earlier (higher-ranked) one is dropped.
        const puestos = [], o0 = map.containerPointToLayerPoint([0, 0]), ancho = map.getSize().x;
        for (const [, x0, y, txt] of etiquetas) {
          const w = txt.length * 6.2, x = Math.min(Math.max(x0, o0.x + w / 2 + 4), o0.x + ancho - w / 2 - 4);
          const caja = [x - w / 2, y - 12, x + w / 2, y + 2];
          if (puestos.some((b) => !(caja[2] < b[0] || caja[0] > b[2] || caja[3] < b[1] || caja[1] > b[3]))) continue;
          puestos.push(caja);
          const tx = document.createElementNS("http://www.w3.org/2000/svg", "text");
          tx.setAttribute("x", x); tx.setAttribute("y", y); tx.setAttribute("class", "et-mapa");
          tx.textContent = txt;
          g.appendChild(tx);
        }
      }
      map.on("zoomend moveend viewreset", dibuja);
      const leyenda = () => {
        const ul = o.leyenda;
        if (!ul) return;
        const sin = `<li class="sin"><span class="sw" style="background:${base()}"></span>Ningún reporte la nombra así</li>`;
        const escala = (colores, ets, titulo) => `<li class="escala"><b>${titulo}</b><span class="rampa-ley">${colores.map((c) => `<i style="background:${c}"></i>`).join("")}</span><span class="ets">${ets.map((e) => `<span>${e}</span>`).join("")}</span></li>`;
        if (modo === "relleno") ul.innerHTML = escala(SB.rampa(), CORTES.map(String), "Reportes por colonia") + sin;
        if (modo === "relleno-racha") ul.innerHTML = escala(SB.rampa(), CORTES_R.map(String), "Días seguidos con reportes") + sin;
        if (picos()) {
          const max = Math.max(...cs.map(valor));
          ul.innerHTML = `<li class="escala"><b>${modo === "picos" ? "Reportes por colonia" : "Días seguidos con reportes"}</b><span class="pico-ley"><svg viewBox="0 0 60 40" width="60" height="40" aria-hidden="true"><path class="pico" d="M4,38L7.5,6L11,38Z"/><path class="pico" d="M26,38L29.5,22L33,38Z"/></svg><span>${fmt(max)}<br>${fmt(Math.round(max / 2))}</span></span></li>` +
            (modo === "picos-racha" ? '<li class="sin"><span class="sw" style="background:var(--s3)"></span>Zapopan (su lista termina el 4 nov.)</li>' : "");
        }
        if (modo === "bivariado") {
          const b = BIV[oscuro() ? "dark" : "light"];
          ul.innerHTML = `<li class="escala biv"><b>Reportes × días seguidos</b><span class="biv-c"><span class="rej">${[2, 1, 0].map((s) => [0, 1, 2].map((r) => `<i style="background:${b[s * 3 + r]}"></i>`).join("")).join("")}</span><span class="ejes"><span>↑ días seguidos<br>1–6 · 7–13 · 14+</span><span>→ reportes<br>1–24 · 25–99 · 100+</span></span></span></li>` + sin;
        }
      };
      const pinta = () => { capa.setStyle(estilo); dibuja(); leyenda(); if (o.nota) o.nota.textContent = SB.MODOS[modo].nota; };
      const con = L.featureGroup(capa.getLayers().filter((l) => de(l.feature)));
      map.invalidateSize();
      map.fitBounds(con.getBounds(), { padding: [8, 8] });
      pinta();
      document.addEventListener("tema", pinta);
      return { map, d, modo: (m) => { modo = m; pinta(); } };
    });
  };

  // Hour of the day as a clock face: 24 bars around a circle, one ring per channel.
  SB.reloj = (caja, horas, o = {}) => {
    caja.innerHTML = "";
    caja.classList.add("reloj");
    const S = 320, c = S / 2, r0 = 46, r1 = c - 26;
    const max = Math.max(...horas.siapa.map((v, h) => v + horas.otros[h]));
    const svg = el("svg", { viewBox: `0 0 ${S} ${S}`, role: "img", "aria-label": o.etiqueta || "Reportes por hora del día" }, caja);
    for (const f of [0.5, 1]) el("circle", { cx: c, cy: c, r: r0 + (r1 - r0) * f, class: "gl", fill: "none" }, svg);
    const cuñas = [];
    for (let h = 0; h < 24; h++) {
      const a0 = ((h / 24) * 360 - 90 + 1.5) * Math.PI / 180, a1 = (((h + 1) / 24) * 360 - 90 - 1.5) * Math.PI / 180;
      const g = el("g", { class: "hora", style: `--i:${h}` }, svg);
      let base = r0;
      for (const [k, cls] of [["siapa", "uno"], ["otros", "otro"]]) {
        const v = horas[k][h];
        if (!v) continue;
        const r = base + (r1 - r0) * (v / max);
        const p = (rr, a) => `${c + rr * Math.cos(a)} ${c + rr * Math.sin(a)}`;
        el("path", { d: `M${p(base, a0)} L${p(r, a0)} A${r} ${r} 0 0 1 ${p(r, a1)} L${p(base, a1)} A${base} ${base} 0 0 0 ${p(base, a0)}Z`, class: cls }, g);
        base = r;
      }
      cuñas.push(g);
    }
    for (const [h, t] of [[0, "0 h"], [6, "6"], [12, "12"], [18, "18"]]) {
      const a = ((h / 24) * 360 - 90) * Math.PI / 180;
      el("text", { x: c + (r1 + 14) * Math.cos(a), y: c + (r1 + 14) * Math.sin(a) + 4, "text-anchor": "middle" }, svg).textContent = t;
    }
    el("text", { x: c, y: c + 5, "text-anchor": "middle", class: "centro" }, svg).textContent = o.centro || "";
    tabla(caja, "Ver la tabla por hora", ["Hora", o.uno || "Canal «SIAPA»", "Otros canales"], horas.siapa.map((v, h) => [`${h}:00 a ${h}:59`, fmt(v), fmt(horas.otros[h])]));
    const final = () => { caja.classList.remove("gira"); cuñas.forEach((g) => g.classList.add("si")); };
    const anima = () => { caja.classList.add("gira"); cuñas.forEach((g) => g.classList.remove("si")); requestAnimationFrame(() => requestAnimationFrame(() => cuñas.forEach((g) => g.classList.add("si")))); };
    alVer(caja, anima, final);
  };

  // Day of the week × hour: one cell per hour, darker with more reports.
  SB.semana = (caja, semana, nombres, etiqueta) => {
    caja.innerHTML = "";
    caja.classList.add("semana");
    const max = Math.max(...semana.flat());
    const W = 720, izq = 76, alto = 22, H = 7 * alto + 24, ancho = (W - izq) / 24;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": etiqueta }, caja);
    const celdas = [];
    semana.forEach((fila, d) => {
      el("text", { x: izq - 8, y: d * alto + 15, "text-anchor": "end" }, svg).textContent = nombres[d];
      fila.forEach((v, h) => {
        const r = el("rect", { x: izq + h * ancho + 1, y: d * alto + 1, width: ancho - 2, height: alto - 2, rx: 2, class: "celda", style: `--i:${h + d}` }, svg);
        r.dataset.q = v ? Math.min(4, Math.floor((v / max) * 5)) : "";
        if (!v) r.classList.add("cero");
        el("title", {}, r).textContent = `${nombres[d]}, ${h}:00: ${fmt(v)}`;
        celdas.push(r);
      });
    });
    const pinta = () => celdas.forEach((r) => { r.style.fill = r.dataset.q ? SB.rampa()[r.dataset.q] : "transparent"; });
    pinta();
    document.addEventListener("tema", pinta);
    for (const h of [0, 6, 12, 18, 23]) el("text", { x: izq + h * ancho + ancho / 2, y: H - 6, "text-anchor": "middle" }, svg).textContent = `${h} h`;
    tabla(caja, "Ver la tabla por día de la semana y hora", ["Día", ...Array.from({ length: 24 }, (_, h) => `${h} h`)], semana.map((f, d) => [nombres[d], ...f.map(fmt)]));
    const final = () => celdas.forEach((c) => c.classList.add("si"));
    const anima = () => { celdas.forEach((c) => c.classList.remove("si")); requestAnimationFrame(() => requestAnimationFrame(final)); };
    alVer(caja, anima, final);
  };

  // Reports by municipio and day across the three lists, one strip per municipio. Each group in d.cuatro.grupos
  // gets its own colour scale (Tlaquepaque and Tonalá report far less than Zapopan and Guadalajara), so a shade
  // compares days within a group, never across groups. A null day is one no list covers: hatched, not zero.
  SB.cuatro = (caja, d) => {
    const c4 = d.cuatro, n = d.dias.length;
    caja.innerHTML = "";
    caja.classList.add("cuatro");
    // Drawn at the box's own width (720 at most) so the labels keep their CSS size on phones.
    const W = Math.round(Math.min(720, Math.max(320, caja.clientWidth || 720))), izq = W < 500 ? 84 : 100, der = 6, alto = 26, sep = 40, top = 22, paso = (W - izq - der) / n;
    const filas = [];
    let y = top;
    c4.grupos.forEach((g, k) => {
      if (k) y += sep;
      const max = Math.max(...g.flatMap((m) => c4.serie[m].filter((v) => v != null)));
      // Five even steps from 1 to the group's busiest day, rounded to tidy numbers.
      const r = max > 500 ? 50 : 10, cortes = [1, ...[1, 2, 3, 4].map((j) => Math.round((max * j) / 5 / r) * r)];
      g.forEach((m) => { filas.push({ m, y, cortes, max, k }); y += alto; });
    });
    const H = y + 22;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `Reportes por día en ${c4.grupos.flat().join(", ")}; Tlaquepaque y Tonalá con su propia escala de color` }, caja);
    const defs = el("defs", {}, svg), pat = el("pattern", { id: "sb-raya", width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
    el("rect", { width: 2, height: 6, class: "raya" }, pat);
    const celdas = [];
    const propia = (m, dia) => { const p = c4.lista_propia[m]; return p && dia >= p[0] && dia <= p[1]; };
    for (const f of filas) {
      el("text", { x: izq - 8, y: f.y + alto / 2 + 4, "text-anchor": "end", class: "mun" }, svg).textContent = f.m;
      c4.serie[f.m].forEach((v, i) => {
        const x = izq + i * paso;
        if (v == null) { el("title", {}, el("rect", { x: x + 1, y: f.y + 1, width: paso - 2, height: alto - 2, rx: 2, class: "nulo" }, svg)).textContent = `${f.m}, ${SB.diaLargo(d.dias[i])}: sin datos (fuera de la lista del SIAPA, o un día en que casi no trae reportes)`; return; }
        const q = v ? f.cortes.filter((c) => v >= c).length - 1 : -1;
        const r = el("rect", { x: x + 1, y: f.y + 1, width: paso - 2, height: alto - 2, rx: 2, class: "celda" + (v ? "" : " cero"), style: `--i:${i}` }, svg);
        r.dataset.q = q;
        el("title", {}, r).textContent = `${f.m}, ${SB.diaLargo(d.dias[i])}: ${fmt(v)}${propia(f.m, d.dias[i]) ? "" : " (solo la lista del SIAPA)"}`;
        celdas.push(r);
      });
    }
    // Where only SIAPA's list speaks for Zapopan or Guadalajara: a thin rule above the strip.
    for (const f of filas.filter((f) => c4.lista_propia[f.m])) {
      const [a, b] = c4.lista_propia[f.m], ia = d.dias.indexOf(a), ib = d.dias.indexOf(b);
      if (ib < n - 1) {
        el("line", { x1: izq + (ib + 1) * paso + 1, x2: W - der - 1, y1: f.y - 4, y2: f.y - 4, class: "solo" }, svg);
        el("text", { x: W - der, y: f.y - 8, "text-anchor": "end", class: "solo-et" }, svg).textContent = "solo la lista del SIAPA";
      }
      if (ia > 0) el("line", { x1: izq + 1, x2: izq + ia * paso - 1, y1: f.y - 4, y2: f.y - 4, class: "solo" }, svg);
    }
    const g2 = filas.find((f) => f.k === 1);
    if (g2) el("text", { x: izq, y: g2.y - 10, class: "grupo-et" }, svg).textContent = "Escala propia: reportan mucho menos";
    for (const i of [0, ...d.dias.map((x, j) => (x.endsWith("-01") || x.endsWith("-15") || x.endsWith("-23") ? j : -1)).filter((j) => j > 0 && (W >= 500 || j < n - 6)), n - 1]) {
      el("text", { x: i === n - 1 ? W - der : izq + i * paso + paso / 2, y: H - 4, "text-anchor": i === n - 1 ? "end" : "middle", class: "fecha" }, svg).textContent = SB.dia(d.dias[i]);
    }
    const ley = document.createElement("ul");
    ley.className = "claves escalas";
    caja.appendChild(ley);
    const pinta = () => {
      const rampa = SB.rampa();
      celdas.forEach((r) => { r.style.fill = r.dataset.q >= 0 ? rampa[r.dataset.q] : "transparent"; });
      ley.innerHTML = c4.grupos.map((g) => { const f = filas.find((x) => x.m === g[0]); return `<li><b>${g.map(NC.esc).join(" y ")}</b><span class="rampa-ley">${rampa.map((c) => `<i style="background:${c}"></i>`).join("")}</span><span class="ets">${f.cortes.map((c) => `<span>${fmt(c)}</span>`).join("")}</span></li>`; }).join("") +
        `<li><span class="sw nulo"></span>Sin datos: antes de la lista del SIAPA, o el 28 y 29 de octubre, cuando casi no trae reportes</li>`;
    };
    pinta();
    document.addEventListener("tema", pinta);
    tabla(caja, "Ver la tabla por día", ["Día", ...c4.grupos.flat()], d.dias.map((x, i) => [SB.diaLargo(x), ...c4.grupos.flat().map((m) => (c4.serie[m][i] == null ? "sin lista" : fmt(c4.serie[m][i])))]));
    const final = () => celdas.forEach((c) => c.classList.add("si"));
    const anima = () => { celdas.forEach((c) => c.classList.remove("si")); requestAnimationFrame(() => requestAnimationFrame(final)); };
    alVer(caja, anima, final);
  };

  // The colonias most named, one bar each, in two columns.
  SB.top = (caja, d, n = 15) => {
    caja.innerHTML = "";
    caja.classList.add("top-col");
    const max = Math.max(...d.colonias.slice(0, 1).map((c) => c.reportes));
    for (const m of ["Z", "G"]) {
      const cs = d.colonias.filter((c) => c.m === m).slice(0, n);
      const col = document.createElement("div");
      col.innerHTML = `<h3>${SB.MUN[m]}</h3><ol>${cs.map((c, i) => `<li style="--i:${i}"><span class="nom">${NC.esc(c.colonia)}</span><span class="barra"><span style="--w:${(c.reportes / max) * 100}%"></span></span><span class="n">${fmt(c.reportes)}</span></li>`).join("")}</ol>`;
      caja.appendChild(col);
    }
    const final = () => caja.classList.add("si");
    const anima = () => { caja.classList.remove("si"); requestAnimationFrame(() => requestAnimationFrame(final)); };
    alVer(caja, anima, final);
  };

  // The colonias with the longest runs of consecutive days with reports: each day with reports is a faint cell,
  // the run a solid bar. Shaded: the days neither list has the «SIAPA»/«API-SIAPA» channel; hatched: days a
  // municipio's list doesn't cover.
  SB.rachas = (caja, d, n = 20) => {
    caja.innerHTML = "";
    const N = d.dias.length, ix = (iso) => d.dias.indexOf(iso);
      const cs = d.colonias.slice().sort((a, b) => b.racha[0] - a.racha[0] || b.reportes - a.reportes || a.colonia.localeCompare(b.colonia)).slice(0, n);
    const huecos = d.sin_siapa.Zapopan.filter((x) => d.sin_siapa.Guadalajara.includes(x)).map(ix);
    const cubre = { Z: d.rango.Zapopan.map(ix), G: d.rango.Guadalajara.map(ix) };
    const span = (cls, a, b, extra = "") => `<span class="${cls}" style="grid-column:${a + 1} / ${b + 2}${extra}"></span>`;
    const ol = document.createElement("ol");
    ol.className = "rachas";
    ol.style.setProperty("--n", N);
    ol.innerHTML = cs.map((c, k) => {
      const [len, a, b] = c.racha, abierta = b === cubre[c.m][1];
      const fuera = (cubre[c.m][0] > 0 ? span("fuera", 0, cubre[c.m][0] - 1) : "") + (cubre[c.m][1] < N - 1 ? span("fuera", cubre[c.m][1] + 1, N - 1) : "");
      return `<li><div class="et"><b>${NC.esc(titulo(c.colonia))}</b><span class="m">${SB.MUN[c.m]}</span><span class="n">${len} días seguidos${abierta ? ", hasta el último día de la lista" : ""}</span></div>` +
        `<div class="pista" role="img" aria-label="${NC.esc(titulo(c.colonia))}: ${len} días seguidos con reportes, del ${SB.dia(d.dias[a])} al ${SB.dia(d.dias[b])}">` +
        huecos.map((h) => span("hueco", h, h)).join("") + fuera + c.dias.map(([i]) => span("dia", i, i)).join("") + span("tramo", a, b, `;--i:${k}`) + "</div></li>";
    }).join("") + `<li aria-hidden="true" class="eje">${d.dias.map((x, i) => (i % 7 === 0 && i < N - 6 ? `<span style="grid-column:${i + 1} / span 6">${SB.dia(x)}</span>` : "")).join("")}<span style="grid-column:${N - 5} / ${N + 1};text-align:right">${SB.dia(d.dias[N - 1])}</span></li>`;
    caja.appendChild(ol);
    tabla(caja, "Ver la tabla de rachas", ["Colonia", "Municipio", "Días seguidos", "Del", "Al", "Reportes en esos días"], cs.map((c) => {
      const [len, a, b] = c.racha;
      return [titulo(c.colonia), SB.MUN[c.m], String(len), SB.dia(d.dias[a]), SB.dia(d.dias[b]), fmt(c.dias.filter(([i]) => i >= a && i <= b).reduce((s, [, v]) => s + v, 0))];
    }));
    const final = () => ol.classList.add("si");
    const anima = () => { ol.classList.remove("si"); requestAnimationFrame(() => requestAnimationFrame(final)); };
    alVer(ol, anima, final);
  };

  // One square per `unidad` reports, grouped by municipio and channel.
  SB.unidades = (caja, grupos, unidad = 10) => {
    caja.innerHTML = "";
    caja.classList.add("unidades");
    for (const g of grupos) {
      const k = Math.round(g.n / unidad);
      const div = document.createElement("div");
      div.className = "grupo";
      div.innerHTML = `<p class="et"><b>${fmt(g.n)}</b> ${NC.esc(g.et)}</p><div class="cuadros ${g.cls}" role="img" aria-label="${fmt(g.n)} ${NC.esc(g.et)}">${"<i></i>".repeat(k)}</div>`;
      caja.appendChild(div);
    }
    const qs = [...caja.querySelectorAll(".cuadros i")];
    const final = () => qs.forEach((q) => q.classList.add("si"));
    const anima = () => {
      qs.forEach((q) => q.classList.remove("si"));
      let i = 0;
      const lote = Math.max(1, Math.ceil(qs.length / 60));
      const t = setInterval(() => { for (let j = 0; j < lote && i < qs.length; j++) qs[i++].classList.add("si"); if (i >= qs.length) clearInterval(t); }, 16);
    };
    alVer(caja, anima, final);
  };

  // Every colonia, searchable.
  SB.buscador = (caja, d) => {
    caja.innerHTML = `<label class="busca">Busca tu colonia <input type="search" autocomplete="off" spellcheck="false"></label><p class="note" aria-live="polite"></p><div class="tabla-scroll"><table><thead><tr><th scope="col">Colonia</th><th scope="col">Municipio</th><th scope="col">Reportes</th><th scope="col">Por el canal SIAPA</th><th scope="col">Zona en el mapa del SIAPA</th></tr></thead><tbody></tbody></table></div>`;
    const tb = caja.querySelector("tbody"), inp = caja.querySelector("input"), nota = caja.querySelector(".note");
    const fold = (s) => (window.aguaMapa ? window.aguaMapa.fold(s) : s.toUpperCase());
    const pinta = () => {
      const q = fold(inp.value.trim());
      const cs = d.colonias.filter((c) => !q || fold(c.colonia).includes(q));
      tb.innerHTML = cs.slice(0, 60).map((c) => `<tr><th scope="row">${NC.esc(c.colonia)}</th><td>${SB.MUN[c.m]}</td><td>${fmt(c.reportes)}</td><td>${fmt(c.siapa)}</td><td>${c.clave ? (c.zonas.length ? c.zonas.join(" y ") : "sin zona") : "no está en el mapa con este nombre"}</td></tr>`).join("");
      nota.textContent = q ? `${fmt(cs.length)} ${cs.length === 1 ? "colonia" : "colonias"}${cs.length > 60 ? "; se muestran 60" : ""}.` : `Las 60 con más reportes de ${fmt(d.colonias.length)}. Si no aparece la tuya, ningún reporte de estas listas la nombra así, lo que no quiere decir que haya tenido agua.`;
    };
    inp.addEventListener("input", pinta);
    pinta();
  };
})();
