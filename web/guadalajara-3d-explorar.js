// El cajón «Explorar» de /guadalajara-3d: los temas con su foto, un tema por zonas, el buscador y lo que queda cerca de donde se mira.
// Los lugares son los botones de la página (section > h3, y h4 si el tema va por zonas): aquí sólo se esconden y se acomodan, nunca se copian. Si este archivo no carga, queda la lista completa.
window.__explorar = (O) => {
  "use strict"; const { $, cerca } = O;
  const caja = $("#lugares"), ruta = $("#ruta"), chips = $(".temas"), busca = $("#busca-lugar"), h = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e; };
  const llano = (t) => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase(), nombre = (b) => (b.querySelector("span") || b).textContent;
  // otros nombres con los que se busca
  const ALIAS = { mercado: "libertad", mercadonave: "libertad san juan de dios", akron: "omnilife chivas", puente: "atirantado", cabanas: "instituto cultural orozco", linea3: "tren ligero", simi: "farmacia botarga", tejuino: "comida bebida", tortas: "comida", arenaring: "coliseo", barranca: "huentitan", regional: "inah", musa: "museo de las artes udg", pajaro: "goeritz", magos: "colunga", universales: "colunga", tototl: "silva", ninosheroes: "desaparecidos", navidadrotonda: "hombres jaliscienses ilustres", estatuas: "jaliscienses ilustres", marcha: "casa jalisco protesta agua", pp1: "siapa potabilizadora", pp2: "siapa potabilizadora", pp3: "siapa potabilizadora", pp4: "siapa potabilizadora", cajaagua: "siapa", andares: "puerta de hierro" };
  // lo que quede fuera de los temas no se pierde: va en «Otros»
  const sueltos = [...caja.querySelectorAll("[data-vista]")].filter((b) => !b.closest("section")); if (sueltos.length) { const s = h("section"), t = h("div", "tarjetas"); t.append(...sueltos); s.append(h("h3", "", "Otros"), t); caja.append(s); }
  const inicio = h("div", "inicio"), lista = h("div", "tarjetas tres"), hCerca = h("h3", "", "Cerca de lo que ves"), junto = h("div", "tarjetas tres"), nada = h("p", "nada"); inicio.append(lista, hCerca, junto); caja.prepend(inicio, nada); nada.setAttribute("role", "status");
  const foto = (v) => { const f = new Image(320, 200); f.alt = ""; f.loading = "lazy"; f.onerror = () => f.remove(); f.src = `/img/mapa-3d/${v}.webp`; return f; };
  const temas = [...caja.querySelectorAll("section")].map((s) => { const n = s.querySelector("h3").textContent, b = h("button", "tema"), t = h("span", "", n), c = h("em"); b.type = "button"; t.append(c); b.append(foto(s.dataset.foto || s.querySelector("[data-vista]")?.dataset.vista), t); b.addEventListener("click", () => abre(yo)); lista.append(b);
    const zonas = [...s.querySelectorAll(".tarjetas")].map((t) => { const z = t.previousElementSibling; return { t, h: z?.localName === "h4" ? z : null, n: z?.localName === "h4" ? z.textContent : "" }; }), yo = { s, n, b, c, zonas }; return yo; });
  let tema = null, zona = "", texto = "";
  const cuantos = (e) => e.querySelectorAll("[data-vista]").length;
  const pinta = () => { const Q = llano(texto).split(/[^a-z0-9ñ]+/).filter(Boolean); let n = 0;
    for (const { s, n: nt, b, c, zonas } of temas) { const k = cuantos(s); b.hidden = !k; if (c.textContent !== "" + k) c.textContent = k; let hay = 0;
      for (const { t, h: z, n: nz } of zonas) { let v = 0; for (const l of t.querySelectorAll("[data-vista]")) { let si = true; if (Q.length) { const w = llano([nombre(l), ALIAS[l.dataset.vista] || "", nt, nz].join(" ")); si = Q.every((q) => w.startsWith(q) || w.includes(" " + q) || w.includes("(" + q)); } l.hidden = !si; if (si) v++; } const ver = v > 0 && (Q.length > 0 || !zona || zona === nz); t.hidden = !ver; if (z) z.hidden = !ver || !!zona; hay += v; }
      s.hidden = !hay || !(Q.length || tema?.s === s); n += Q.length ? hay : 0; }
    inicio.hidden = !!(Q.length || tema); nada.hidden = !Q.length || n > 0; const aviso = nada.hidden ? "" : `No hay ningún lugar con «${texto.trim()}». Prueba con otro nombre o con el municipio.`; if (nada.textContent !== aviso) nada.textContent = aviso; ruta.hidden = !tema || Q.length > 0; caja.classList.toggle("unico", !!tema && !Q.length);
    chips.hidden = ruta.hidden || tema.zonas.length < 2; if (!chips.hidden) { ruta.lastElementChild.textContent = tema.n; for (const q of chips.children) q.setAttribute("aria-pressed", q.dataset.z === zona); } else if (tema) ruta.lastElementChild.textContent = tema.n; };
  const arriba = () => { caja.scrollTop = 0; };
  const abre = (q) => { tema = q; zona = ""; chips.replaceChildren(...(q && q.zonas.length > 1 ? [{ n: "", t: q.s }, ...q.zonas] : []).map(({ n, t }) => { const b = h("button", "", n || "Todos"); b.type = "button"; b.dataset.z = n; b.append(h("em", "", cuantos(t))); b.addEventListener("click", () => { zona = n; pinta(); arriba(); b.scrollIntoView({ block: "nearest", inline: "nearest" }); }); return b; })); pinta(); arriba(); if (q) caja.focus({ preventScroll: true }); };
  $("#a-temas").addEventListener("click", () => { const q = tema; abre(null); q?.b.focus({ preventScroll: true }); q?.b.scrollIntoView({ block: "nearest" }); });
  busca.addEventListener("input", () => { texto = busca.value; pinta(); arriba(); });
  busca.addEventListener("keydown", (e) => { e.stopPropagation(); if (e.key === "Escape" && busca.value) { e.preventDefault(); busca.value = texto = ""; pinta(); } else if (e.key === "Escape") $("#cierra-explorar").click(); else if (e.key === "Enter") { const b = texto.trim() && caja.querySelector("section:not([hidden]) .tarjetas:not([hidden]) [data-vista]:not([hidden])"); if (b) { busca.blur(); b.click(); } } });
  // lo que queda cerca: los tres lugares más próximos a lo que se mira, si ya se bajó de la vista de toda la ciudad
  const metros = (d) => d < 950 ? `a ${Math.max(50, Math.round(d / 50) * 50)} m` : `a ${(d / 1000).toFixed(1)} km`;
  const acerca = () => { const L = cerca().slice(0, 3); hCerca.hidden = junto.hidden = !L.length; junto.replaceChildren(...L.map(({ b, d }) => { const q = h("button", "tema"), t = h("span", "", nombre(b)); q.type = "button"; t.append(h("em", "", metros(d))); q.append(foto(b.dataset.vista), t); q.addEventListener("click", () => b.click()); return q; })); };
  new MutationObserver(() => pinta()).observe(caja, { subtree: true, childList: true }); pinta();
  return { abierto: () => { if (texto) { busca.value = texto = ""; } pinta(); acerca(); } };
};
