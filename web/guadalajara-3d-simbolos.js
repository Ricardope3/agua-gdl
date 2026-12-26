// La hoja «Símbolos» del cajón «Explorar» de /guadalajara-3d: qué es cada dibujo del mapa, cuántos hay, y con qué se quita o se pone.
// Los nombres y sus cuentas salen de /capas-3d (guadalajara-3d-avenidas.js los deja en C.simbolos). Los números de HAY son los que dice «De dónde sale cada cosa» en la página: si cambian allá, cambian aquí.
window.__simbolos = async (C, caja) => {
  "use strict";
  caja.textContent = "Cargando los símbolos\u2026"; for (let i = 0; !C.simbolos; i++) { if (i > 150) throw new Error("sin nombres de lugares"); await new Promise((r) => setTimeout(r, 100)); }
  const { dibujo, cuantos } = C.simbolos, num = (n) => n.toLocaleString("es-MX");
  const TIPOS = [["colonia", "Colonias", "#33414d", "Aa"], ["parque", "Parques"], ["templo", "Templos"], ["deporte", "Canchas y deporte"], ["compras", "Mercados y compras"], ["hospital", "Hospitales"], ["escuela", "Escuelas y universidades"], ["cultura", "Museos, teatros y cultura"], ["agua", "Presas, lagos y ríos"], ["panteon", "Panteones"], ["monumento", "Monumentos y plazas"], ["cerro", "Cerros"], ["gobierno", "Gobierno"], ["diversion", "Diversión"], ["transporte", "Aeropuerto y centrales"], ["fonda", "Restaurantes y fondas", "#c2410c", "\u25cf", "de cerca"], ["calle", "Calles y avenidas", "#4f5b7a", "Aa"]].filter(([k]) => cuantos[k]);
  // [qué, cuántos, nota, letrero, color, a dónde lleva: una vista o una capa]
  const HAY = [["Edificios", 1572000, "Cerca de", "\u25a6", "#96500a", "ciudad"], ["Paradas de camión", 9328, "", "P", "#14606b", "transporte"], ["Cruces con semáforo", 1091, "", "\u25cf", "#33414d", "minerva"], ["Farmacias con botarga bailando", cuantos.simi, "", "Dr", "#1d3f9e", "simi"], ["Carritos de tejuino", 74, "", "T", "#8a4b12", "tejuino"], ["Agaves en sus surcos", 21600, "Unos", "\u2733", "#2f6b62", "agaves"], ["Estaciones elevadas de la Línea 3", 13, "", "3", "#a3185a", "linea3"]];
  const icono = (k, t) => dibujo[k] ? `<svg viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="${dibujo[k]}"/></svg>` : t;
  caja.innerHTML = `<h3><span>Nombres en el mapa<em>${num(TIPOS.reduce((s, [k]) => s + cuantos[k], 0))}</em></span><button type="button" class="todos"></button></h3>
    <div class="pares">${TIPOS.map(([k, n, c, t, nota]) => `<button type="button" class="ver-s l-${k}" data-s="${k}" aria-pressed="${!C.ocultos.has(k)}"><i${c ? ` style="--t:${c}"` : ""}>${icono(k, t)}</i><span>${n}<em>${num(cuantos[k])}${nota ? `, ${nota}` : ""}</em></span></button>`).join("")}</div>
    <h3><span>Dibujado por la ciudad</span></h3>
    <div class="pares">${HAY.map(([n, k, nota, t, c, va]) => `<button type="button" class="ver-s va" data-va="${va}"><i style="--t:${c}">${t}</i><span>${n}<em>${nota ? nota + " " : ""}${num(k)}</em></span></button>`).join("")}</div>
    <p class="nota">Toca un símbolo para quitarlo o ponerlo. Los nombres salen de OpenStreetMap y van apareciendo al acercarte. <a href="#datos">De dónde salen</a></p>`;
  const todos = caja.querySelector(".todos"), filas = [...caja.querySelectorAll("[data-s]")], nombres = document.querySelector("#nombres"), hay = () => nombres.getAttribute("aria-pressed") === "true";
  const pinta = () => { for (const b of filas) b.setAttribute("aria-pressed", hay() && !C.ocultos.has(b.dataset.s)); todos.textContent = filas.some((b) => b.getAttribute("aria-pressed") === "true") ? "Quitar todos" : "Poner todos"; C.sucia(); };
  // con «Nombres» apagado no se ve ninguno: tocar uno los prende
  caja.addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; const { s, va } = b.dataset;
    if (va) { (document.querySelector(`[data-vista="${va}"]`) || document.querySelector("#b-" + va))?.click(); return; }
    if (!hay()) { if (s) for (const [k] of TIPOS) if (k !== s) C.ocultos.add(k); C.ocultos.delete(s); if (!s) C.ocultos.clear(); nombres.click(); }
    else if (s) { if (!C.ocultos.delete(s)) C.ocultos.add(s); } else { const quita = todos.textContent === "Quitar todos"; for (const [k] of TIPOS) if (quita) C.ocultos.add(k); else C.ocultos.delete(k); }
    pinta(); });
  nombres.addEventListener("click", pinta); pinta();
};
