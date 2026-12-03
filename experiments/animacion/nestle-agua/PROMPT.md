Build Agua GDL's second film, «Nestlé y el agua de Jalisco», from the script Ricardo approved on 25 Nov 2026 (v1 of https://claude.ai/artifact/1PvWc9hVW4MNE5uVsbkHv2; its source is `experiments/animacion/nestle-agua/guion.html`, the `BEATS` array). It is the video version of carousel 24. Use the `animacion` skill (steps 2–4) and follow `.claude/rules/evidence.md` and `.claude/rules/vetos.md`. Work in `~/agua-gdl`.

## The piece
- Vertical video, 1080×1920, 30 fps, about 61 s, H.264, no audio (Ricardo adds the voice-over). Shown on social media.
- Output: `~/Movies/agua-gdl/nestle-agua-v1.mp4`. Working files stay in `experiments/animacion/nestle-agua/`. Never in `web/`.
- Start from the first film's sources in `experiments/animacion/tlajomulco-amoniaco/`: `plantilla.html` (stage, `renderAt(t)`, the beat table `G`) and `build.py` (fills the data and asserts every number). Copy them; don't edit that folder (it has uncommitted work).
- Look: carousel 24's «ficha» style, so the film and the carousel read as one piece. See the rendered slides in `.claude/worktrees/carrusel-nestle/experiments/carrusel/out/24-nestle-agua/` (`hoja.png` shows all five) and the tokens in that worktree's `experiments/carrusel/estilos.py`: ink `#14213d`, cobalt `#1d3f9e`, cream `#fbfaf6`, highlighter yellow `#f2c84b`, alarm red `#b3231a`, muted `#4f5b7a`, pale bar `#9fb0d8`; italic serif headlines, the Agua GDL drop and name at the top, the double rule. No one-off styles.
- The carousel lives on the branch `carrusel-nestle` (worktree `.claude/worktrees/carrusel-nestle`), not on `main`. Read from the worktree; write nothing there.

## Beats (times approximate; set exact frames in `G` first, then build)
Scene 1, Lagos de Moreno.
1. 0.3 s. Kicker «Lagos de Moreno, Jalisco». Headline «La planta «Cero agua» de Nestlé». An empty vertical timeline draws under it.
2. 1.8 s. First point, blue: «2014» · «Abre la planta «cero agua». Según The Food Tech, operaría «sin extraer el líquido del subsuelo».»
3. 6.5 s. Second point, red: «2019» · «Su propio reporte: sacó 11,000 m³ de pozo. El resto, 296,000 m³, salió de la leche.» «11,000 m³» in red, counting up from 0.
4. 11.5 s. Third point, red: «2026» · «La CONAGUA aún le registra un permiso para 3 pozos: 599,600 m³ al año.» «CONAGUA» as the carousel's name badge (white on cobalt), «599,600 m³» in red.
5. 16 s. «Su permiso es unas 54 veces lo que reportó sacar de pozo en 2019.» Two bars on one scale: 11,000 (barely visible) and 599,600 (red), which grows to the full width.

Scene 2, Ocotlán, the bars.
6. 20.5 s. The timeline leaves. Kicker «Ocotlán, Jalisco». Headline «Nestlé tiene permiso para 2.4 veces el agua de pozo del Municipio de Ocotlán», highlighter under «2.4 veces». Band «Permisos de agua de pozo en Ocotlán, en m³ al año».
7. 23 s. Two bars grow together on one scale: «Nestlé en Ocotlán · Uso industrial · 5 permisos · 2,330,753 m³» (red) and «Municipio de Ocotlán · Uso público urbano · 15 permisos · 964,091 m³» (blue). Nestlé's keeps growing after the municipio's stops. The numbers count with the bars and land on the exact figures.
8. 28 s. A third bar enters, green: «Ocotlán · Uso agrícola · 103 permisos · 10,054,936 m³»; the other two shrink to its scale. Then the notice: «Son los límites que autoriza la CONAGUA, no el agua que de verdad se extrae.»

Scene 3, Ocotlán, the discharge.
9. 33 s. Kicker «Ocotlán, Jalisco». Headline «¿Qué pasa con el agua que usa Nestlé en Ocotlán?»
10. 34.5 s. Blue card: «Expansión, 6 de octubre de 2016» · big «100%» · ««100% del agua utilizada será reciclada», según la nota», highlighter under the quote.
11. 39 s. Red card under it, with «vs» between: «Su propio reporte, año 2019» · big «341,000 m³» counting up · «descargados a ríos o lagos, de 415,000 m³ que sacó de pozo».
12. 44 s. Line under both cards: «La CONAGUA le permite descargar hasta 912,500 m³ al año a un río en Ocotlán.»

Scene 4.
13. 48 s. Kicker «Ocotlán y Lagos de Moreno». Headline «Lo que falta saber». Three numbered questions enter one by one, about 2.7 s apart: «¿Cuánta agua de pozo saca Nestlé hoy en Ocotlán y Lagos de Moreno?» · «¿Por qué conserva un permiso de 599,600 m³ al año si en 2019 reportó sacar 11,000?» · «¿Qué tratamiento recibe el agua que descarga y con qué calidad sale?»

Close.
14. 57 s to the end (~61 s). The Agua GDL drop, «El agua de Jalisco es de todos», «Todo el detalle, con sus fuentes:» and «aguagdl.com/contamina-nestle». No /exige line.

Each scene carries the carousel's small source line at the bottom, worded as on the matching slide, and «aguagdl.com». Wording and quotes appear exactly as written above, accents and guillemets included. Don't change any on-screen wording; if something can't be done as written, stop and report.

## Logos
The script Ricardo approved names no company logo, and the skill allows only public bodies' logos in films, so: no Nestlé logo (the name in text), the CONAGUA name badge as in the carousel, and no shield on the municipio bar. Ricardo was asked whether to carry the carousel's Nestlé logo and Ocotlán shield into the film and has not answered; leave room in the bar labels so they can be added (the files are in the worktree's `experiments/carrusel/logos/`).

## Facts, sources and checks
- Every figure and quote comes from `.claude/worktrees/carrusel-nestle/experiments/carrusel/carruseles/24-nestle-agua.json` (`fuentes` holds each source's URL and quoted text; `calculo` on each slide shows the sums) and `datos/nestle_repda.json` beside it. `build.py` reads both and asserts, failing the build on any mismatch:
  - Ocotlán: Nestlé 5 títulos summing 874,753 + 570,000 + 410,000 + 260,000 + 216,000 = 2,330,753; público urbano 15 títulos = 964,091; agrícola 103 títulos = 10,054,936; 2,330,753 ÷ 964,091 rounds to 2.4.
  - Lagos de Moreno: 599,600 ÷ 11,000 = 54.5, shown as «unas 54»; 11,000 + 296,000 = 307,000.
  - Discharge: 712,500 + 200,000 = 912,500; 341,000 and 415,000 (CDP megalitres × 1,000).
  - Every on-screen quote is a substring of its source's `cita` in the JSON.
- Checked on 25 Nov in the planning session: the Ocotlán figures and counts against `nestle_repda.json` and the three sums. NOT re-read against the originals: the quotes (Expansión, The Food Tech, El Siglo de Torreón), the CDP figures (Nestlé, Water Security 2020, pp. 19, 26–27) and the two REPDA titles (08JAL101116/12FMDA16, JAL155912); they are as carousel 24 recorded them. If you can read an original, check it and report which; SIAPA-style rules apply to fetches (plain curl, no spoofed user agent; ask Ricardo before downloading a file).
- A permit is a limit, not use: nothing on screen may say Nestlé extracts or discharges the permitted volumes. The 2019 figures are Nestlé's own report, presented as its claim.

## Process
Follow the skill: frame table first; stills of six or seven frames (one per scene, plus the three-bar rescale and the two-card frame) checked for overlaps and text off-frame; then the full render (about 1,830 frames), encode, and step 3 on the encoded file (a bump in `motion.csv` for every beat, no unplanned hold over 0.5 s; the reading holds are the planned ones). Swift tools: compile `frames.swift` and `encode.swift` from `.claude/skills/animacion/`; shoot with its `shoot.sh`.

## Report back
The video's path and length; the contact sheet; every check with its number (asserts, motion bumps, holds); which sources you re-read and which you didn't; anything that could not be done as written. Commit nothing and don't touch `web/` or the carousel worktree; Ricardo presses play before anything is published.
