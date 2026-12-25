// Los letreros del video, sacados de las tomas (t en tomas.js): si varias tomas anchas seguidas dicen lo mismo, es uno solo; el de una columna va con ella. Tiempos en compases. Lo usan letras.mjs (1920×1080) y vertical.js (TikTok).
window.__LETREROS = (T, COMPASES) => {
  const L = [], anchas = T.filter((t) => t.col === undefined), FIN = COMPASES - 4;
  for (const [i, t] of anchas.entries()) { if (!t.t || anchas[i - 1]?.t === t.t) continue; let j = i; while (anchas[j + 1]?.t === t.t) j++; const corta = t.l < 1 && i === j, tapa = T.find((q) => q.col !== undefined && q.c >= t.c && q.c < anchas[j].c + anchas[j].l)?.c ?? 1e3; L.push({ de: t.c + (corta ? .03 : .08), a: Math.min(tapa, anchas[j].c + anchas[j].l - (corta ? .015 : .03)), t: t.t, clase: "lugar", corta }); }
  for (const t of T) if (t.col !== undefined) L.push({ de: t.c + .04, a: t.c + t.l - .01, t: t.t, clase: "columna", col: t.col, corta: true });
  L.push({ de: 2.75, a: 4.0, t: "Guadalajara en 3D", clase: "titulo" }, { de: FIN + 2.12, a: 999, t: "Guadalajara en 3D", clase: "fin" }, { de: FIN + 2.35, a: 999, t: "aguagdl.com/guadalajara-3d", clase: "sitio" },
    { de: FIN + 2.5, a: 999, t: "Mapa: © OpenStreetMap, Overture Maps, Google, Microsoft, INEGI, Setran, Meta y WRI", clase: "mapa" }, { de: FIN + 2.5, a: 999, t: "Música: «Jarabe Tapatío», un mariachi en la calle, grabado por Lenguaverde (freesound.org), CC0", clase: "musica" });
  return L;
};
