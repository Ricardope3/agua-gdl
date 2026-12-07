# Prompt: six variants of the Zapopan altitude scene for the panel film (4K)

**Done and superseded (3 Dec 2026).** This is the prompt the six variants were built from. Ricardo then chose variant 2 with variant 5's «Dos Zapopan» slide in front, entered from b26, with r1 dropped and b05, b06, b09 and b21 cut. The film as built is in `INFORME.md`'s last section and `COSTURA.md`.

Start in `~/agua-gdl`. Use the `wrapped-animation` skill, and the `animacion` skill it builds on. Read `.claude/rules/evidence.md` and `.claude/rules/vetos.md` first. Ricardo approved the script at https://claude.ai/artifact/3LWG7915feLPNkqArqwUav (local copy: `experiments/animacion/panel-aguagdl/rotacion/guion.html`, v2 of 3 Dec 2026) in chat on 3 Dec 2026 («approved»), without answering its cards a1–a3. So build the two lines exactly as written: keep «con gran altitud» (not a1's wording) and add neither the rotation line (a2) nor the source line (a3). If the page's wording differs from the lines below, the page wins; stop and say so if they conflict.

## Goal

One new scene for the panel film (`experiments/animacion/panel-aguagdl/`, 16:9, the wrapped re-skin of v5: `film-wrapped-v5.html`, `herramientas/wrapped.css`, `herramientas/wrapped.js`). About 9 s, text only, no voice. Build it six ways (same lines, a different picture each), render all six at 3840×2160, 30 fps, and report back so Ricardo can pick one. **Don't stitch anything into the film**; that happens after he picks.

The proposed slot is right after b26r («Días seguidos con reportes», 181–191 s in `cuadros.md`), so the scene must read well after the reports map (b26), the four-municipio bars (b26m) and the streaks (b26r). Match their accent, type sizes, footer and grain exactly: open `film-wrapped-v5.html` at those seconds before you design anything.

## The lines (all six variants)

Ricardo's v1 notes removed the 97 %, the third of the population, the 11.3 vs 0.13 and the footer. Two lines remain:

| id | time | on screen | source |
|---|---|---|---|
| r1 | 0–2.5 s | Label «Zapopan · reportes de falta de agua»; headline «¿Dónde están?» | — |
| r2 | 2.5–9 s | «La mayoría de los reportes vienen de colonias con gran altitud» (as approved; card a1's «…de las colonias más altas de Zapopan» was not taken) | cruces.json, Zapopan colonias (m = "Z"): the colonias where the highest third of the population lives, `e` ≥ 1,627 m: 262 colonias, `pob` 479,254 of 1,443,084 (33.2 %), `r` 5,009 of 5,608 (89.3 %) |

Not on screen (cards Ricardo left unanswered when he approved): a2, a small line «Y 97 % salen de colonias de la rotación del SIAPA» (5,457 of 5,608, colonias with `z` non-empty); a3, a source line under the headline like b26m's: «Lista del Gobierno de Zapopan, 15 oct – 4 nov · altura: INEGI · un reporte no es una casa».

No other claim goes on screen. In particular: no «causa», no «por la altura», no «tienen agua», no Guadalajara (its altitude and reports don't go together: rho 0.01), no correlation coefficients as text. Variant 5 is the only one that writes counts; the others show proportions by drawing.

## Data

- `web/datos/cruces.json` from `origin/main` (`git -C ~/agua-gdl show origin/main:web/datos/cruces.json`; the `~/agua-gdl` checkout is on another branch). Written by `pipelines/cruces.py`; its docstring says how each field is made. Per colonia: `n` name, `m` G/Z, `p` polygon indices into `web/colonias_siapa.topo.json`, `e` elevation in m, `pob`, `z` rotation zones (empty = outside), `r` reports, `d` reports by day index. Also `escalera` (bands of 20 m; `t`, `d`, `f` = [colonias, pob, reports] for all, inside, outside), `total`, `sin_unir`, `carga`.
- Colonia shapes: `web/colonias_siapa.topo.json` (TopoJSON, delta-encoded arcs; `web/cruces.html` has a decoder in its `iniciar()`).
- Write `rotacion/build.py`, standard library only, that reads that JSON and asserts every figure in the table above and any figure a variant draws (band rates, the 89 of 100 tiles, the two counters), then writes the `DATA` block each film reads. A figure that fails its assertion stops the build. Figures checked on 3 Dec 2026: below 1,627 m, 445 colonias, 963,830 residents, 599 reports; `escalera.Z` band rates per 1,000 (`t`): 1,480–1,580 m from 0.00 to 0.19, 1,600 m 0.98, 1,620 m 4.33, 1,640 m 10.74, 1,660 m 13.36, 1,680 m 7.80, 1,700 m 13.72, 1,720 m 16.64.

## The six variants

Files `rotacion/film-1.html` … `film-6.html`, each a standalone 16:9 page with `window.renderAt(t)` (frames a pure function of time, as the skill requires), sharing one `rotacion/escena.js` for the common lines, footer and timing where that helps.

1. **La escalera.** Bars by 20 m elevation band for Zapopan (`escalera.Z`, `t`: bands with 5+ colonias of 500+ residents), reports per 1,000: almost zero up to 1,600 m, then they rise; the top bars light last. Don't draw the inside/outside split.
2. **El mapa que se inclina.** Zapopan's colonias from above, coloured by reports per 1,000; the map tilts (as `/cruces` does: ground raised by elevation, a column per colonia), and the columns stand on the high ground. No zone outline.
3. **Cien cuadros.** The wrapped grid scan (skill: «Grid scan») over a 10×10 grid: 100 tiles = the reports, 89 light up in the accent (the highest colonias); the same grid becomes the population and 33 light up. No figure written.
4. **El altímetro.** An elevation ruler on the left (Zapopan's populated colonias run from about 1,480 to 1,790 m; check the range); each colonia drops in as a dot at its elevation, sized by population; the reports rain and pile onto the high dots.
5. **Dos Zapopan.** Split screen, «Arriba» (the third of the population living highest: 479,254, colonias at 1,627 m or more) and «Abajo» (963,830); two rolling counters, 5,009 and 599 reports. Assert both populations and counts.
6. **La nube que sube.** Each colonia (500+ residents) a dot, elevation against reports per 1,000 (square-root scale, like `/cruces`'s scatter); the low dots stay on the floor and the cloud rises to the right.

Durations and entrances from the skill's move table, not taste. Scenes fade in place (no slide push: vetoed 2 Dec 2026).

## Render

- Preview each with `?play` and fix what's off before any 4K render.
- Shoot each with `herramientas/rodar-rapido.py <film.html> <new folder> 0 269 --mp4 <out.mp4>` (9 s = 270 frames; adjust to the real length) at escala 2 (3840×2160). Grain is added in the encode; never mix grained and grain-free frames.
- Output: `~/Movies/agua-gdl/panel-aguagdl/rotacion/rotacion-1.mp4` … `rotacion-6.mp4`, plus one contact sheet per variant (`rotacion-N-hoja.png`) and a 2×3 sheet of all six at the 7 s mark.
- Check each encoded file (skill, step 3 of `animacion`): length, size, fps, no blank or doubled frames, every line on screen and legible at 1080p.
- Deadlines on every long step; if a render hangs, switch to the fallback at once (`.claude/skills/wrapped-animation/SKILL.md`, «The 4K hang»).

## Report back

Paths of the six videos and sheets; for each, one sentence on what the picture says; what you checked (assertions, encoded-file checks, a muted watch against the lines) and what you didn't. Commit nothing: the `~/agua-gdl` checkout holds other sessions' uncommitted work. Then fold anything you learned into the `wrapped-animation` skill and say what changed.
