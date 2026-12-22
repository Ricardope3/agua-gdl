Build version 2 of Agua GDL's first film, «Tlajomulco y el amoniaco», from the script Ricardo approved (v4 of https://claude.ai/artifact/4RoyP63Royy8jnoBTR4wxa; its source is `experiments/animacion/tlajomulco-amoniaco/guion.html`, the `BEATS` array). Use the `animacion` skill (steps 2–4) and follow `.claude/rules/evidence.md` and `.claude/rules/vetos.md`. Work in `~/agua-gdl`.

## The piece
- Vertical video, 1080×1920, 30 fps, about 45 s, H.264, no audio (Ricardo adds the voice-over). Shown on social media.
- Output: `~/Movies/agua-gdl/tlajomulco-amoniaco-v2.mp4`. Working files stay in `experiments/animacion/tlajomulco-amoniaco/`. Never in `web/`.
- Start from the v1 sources beside this file: `plantilla.html` (stage, `renderAt(t)`, the beat table `G`) and `build.py` (fills the data and asserts every number). Keep their look: same tokens, fonts, double rule, cards. Keep the chart scene as it is, except where the beats below change it.

## Beats (times approximate; set exact frames in `G` first, then build)
1. 0.3 s. Top label: [Tlajomulco logo] «Tlajomulco y el canal de Las Pintas» (no «No cuadra»). Headline «El amoniaco del agua que entra a la Planta 1».
2. 1.4 s. Subtitle: «Nitrógeno amoniacal 💩 en el agua cruda que llega a la Planta Potabilizadora 1 del SIAPA, en Miravalle, antes de potabilizarse. Promedio de cada mes, en mg/L.» The 💩 sits right after «Nitrógeno amoniacal».
3. 3.0 s. Axes and the dashed limit line, «Límite que cita el SIAPA: 0.5 mg/L». Footnote unchanged from v1.
4. 4.6–12.6 s. The line runs Jan 2020 → Feb 2026 with the month and mg/L counter; blue under 0.5, orange above.
5. 7.0 s «Hasta 2022 el promedio no pasó de 0.27 mg/L». 10.5 s «Julio de 2024 llegó a 2.18 mg/L» with a ring. 12.7 s «3.62 mg/L · Enero de 2026. Más de siete veces el límite» with a ring.
6. NEW, about 17.5–25 s. Map scene, Vox style. The chart shrinks away; the four municipios the plant supplies appear: Guadalajara, Zapopan, Tlaquepaque (San Pedro Tlaquepaque) and Tonalá, nothing else. One after another, each fills with its own colour and gets its outline in that same colour, with its logo and its name above it. Line on screen: «Esta planta abastecía a 655 colonias y fraccionamientos de Guadalajara, Zapopan, Tlaquepaque y Tonalá, según el SIAPA».
7. About 25.5 s. Headline «Se echan la culpa entre ellos». The map leaves; scene 2 begins.
8. About 26 s. Card 1: title «Según el [SIAPA logo]», then «6 de marzo de 2026», then big «10 puntos de descarga», then the quote «por el Canal Las Pintas transitan aguas residuales provenientes de descargas de aguas sanitarias y/o residuales que se encuentran dentro del municipio de Tlajomulco de Zúñiga», highlighter on its end as in v1. Source line «Oficio DG-135/2026, p. 1».
9. About 33 s. Card 2: title «Según [Tlajomulco logo] el gobierno de Tlajomulco», then «finales de marzo», then big «no existen descargas», then «se realizaron tres recorridos en campo en conjunto con el SIAPA para visitar estos 10 puntos, constatando que no existen descargas de aguas residuales al canal "Las pintas"», highlighter as in v1. Source line «Oficio DAPIH/0331-01/2026, p. 3».
10. About 39.5 s. Closing: «Tlajomulco no contestó ese oficio del SIAPA», under it the quote «el municipio no emitió respuesta al referido oficio» and the source «Respuesta de Tlajomulco a una solicitud de transparencia (DTRC/1740/2026), 20 de noviembre de 2026, p. 4».
11. About 41 s to the end (~45 s). «Los documentos: aguagdl.com/tlajomulco».

Quotes appear exactly as written above, accents and capitals included. Don't change any on-screen wording; if something can't be done as written, stop and report.

## Facts, sources and checks
- Series: `web/datos/siapa-dg-135-2026-amoniacal.csv`. `build.py` keeps its asserts (74 months, 2020-01 to 2026-02, max 3.62 in 2026-01, max 0.27 through 2022, 2.18 in 2024-07, 3.62/0.5 > 7).
- Quotes and pins: as checked against `web/tlajomulco.html` on 25 Nov; not re-read against the PDFs. If you can, check each against its PDF page image (not OCR) and report which you checked.
- «655 colonias y fraccionamientos … abastecía esa planta, según el SIAPA a la CEDHJ»: from `web/tlajomulco.html`; the document and page are NOT pinned yet. Find them in the page's sources (likely the CEDHJ's Recomendación 10/2026) and report the pin. If you can't find it, build the film anyway, but say so first in your report. The wording «abastecía» (past tense) is the source's; the script on the page says «llega a», which overstated it. Ricardo will see this note.
- Map geography from the repo's data only (`web/colonias_siapa.topo.json`, `web/zones.json`, or another municipal boundary file already in the repo); never drawn by hand. Say which file and field gave each municipio's outline. `build.py` asserts the four municipios are found.
- Logos: Tlajomulco, Guadalajara, Zapopan, San Pedro Tlaquepaque and Tonalá from each government's official website (Ricardo's decision, 25 Nov 2026); SIAPA from `~/Downloads/siapalogo.png` (light-blue drops and wordmark on dark blue; place it on a matching dark pill or recolour nothing else). Save each download in its own folder outside the repo first, then copy into the film folder; record each file's URL in a `logos.md` beside it. Plain curl, no spoofed user agent.

## Process
Follow the skill: frame table first, stills of five or six frames checked for overlaps (especially the map labels and the two card titles with logos), then the full render, encode, and step 3 on the encoded file (a bump in `motion.csv` for every beat, no unplanned hold over 0.5 s). Swift tools: compile `frames.swift` and `encode.swift` from `.claude/skills/animacion/`.

## Report back
The video's path and length; the contact sheet; every check with its number (asserts, motion bumps, holds); which quotes you checked against the PDFs and which you didn't; the 655 pin or that it's missing; each logo's URL. Commit nothing and don't touch `web/`; Ricardo presses play before anything is published.
