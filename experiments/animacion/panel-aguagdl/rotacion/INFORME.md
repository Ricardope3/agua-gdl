# Altitude scene: six variants rendered (3 Dec 2026)

**Now (3 Dec 2026):** stitched into the 4K film as v6 (variant 2 with variant 5's slide in front, entered from b26); see the last section. The sections below are in the order the work happened, each dated. The panel film's source (`../build.py`, `film-wrapped-v5.html`, `cuadros.md`) still builds v5 (`COSTURA.md`).

First report: nothing committed, nothing stitched, Ricardo to pick a variant.

## Videos

Each file is 3840×2160, 30 fps, 270 frames and 9.000 s. All are in `~/Movies/agua-gdl/panel-aguagdl/rotacion/`:

1. `rotacion-1.mp4` (9.4 MB), «La escalera»: one bar per 20 m band shows reports per 1,000 residents. Bars stay near zero up to 1,600 m, then rise. From 5.3 s the bars from 1,620 m up light in the accent colour.
2. `rotacion-2.mp4` (19.5 MB), «El mapa que se inclina»: a top-down map of Zapopan's colonias, coloured by reports per 1,000. It tilts as on /cruces: the ground rises and lightens with elevation, and white columns grow from the high ground. There is no zone outline.
3. `rotacion-3.mp4` (14.4 MB), «Cien cuadros»: a grid scan over 10×10 tiles. First «Cada cuadro, 1 % de los reportes», with 89 tiles lit. Then «Cada cuadro, 1 % de los habitantes», with 33 lit. The key reads «en colonias con gran altitud». No figure is written.
4. `rotacion-4.mp4` (15.0 MB), «El altímetro»: an elevation ruler from 1,400 to 1,800 m. Each colonia drops in as a dot at its elevation, sized by population. 5,608 report streaks rain down and pile onto the dots above about 1,620 m, which grow and light.
5. `rotacion-5.mp4` (10.0 MB), «Dos Zapopan»: two panels, each with a small map with its half lit.
   - «Arriba»: 5,009 reportes, «colonias a 1,627 m o más · 479 mil habitantes».
   - «Abajo»: 599 reportes, «colonias debajo de 1,627 m · 964 mil habitantes».
   - The counters roll from 3.8 s.
6. `rotacion-6.mp4` (9.4 MB), «La nube que sube»: colonias with 500 or more residents, elevation against reports per 1,000 on a square-root axis. Dots pop onto the floor, then rise. The low ones stay down and the cloud climbs to the right. From 5.6 s the dots at 1,627 m or more light.

## Text

Every variant shows the same text:
- r1, 0–2.5 s: «Zapopan · reportes de falta de agua» / «¿Dónde están?».
- r2, from 2.63 s: «La mayoría de los reportes vienen de colonias con gran altitud», with «mayoría» turning white.

Layouts:
- Variants 1, 5 and 6 put the text at the top.
- Variants 2 and 3 put it on the left.
- Variant 4 puts it on the right.

All use the lavender accent with the `ondas2` background.

## Sheets

- One sheet per variant, `rotacion-N-hoja.png`: frames 15, 45, 72, 84 / 105, 126, 147, 168 / 189, 210, 231, 269.
- `rotacion-seis-7s.png`: all six at frame 210, in 2 columns × 3 rows.
- The sheets carry no labels, because this ffmpeg build has no `drawtext`.

## Checked

- **Data:** `build.py` asserts every figure from `origin/main:web/datos/cruces.json` (4f469b84) and the topo hash.
- **On-screen strings:** `build.py` checks r1 and r2 against the guion, and checks every string against a list of banned words.
- **Encoded files:** ffprobe size, fps, frame count and duration. A per-frame luma check found:
  - no doubled frames (YDIF is never 0; the lowest is 0.038, at frame 249 in 1, 5 and 6, where only the background moves);
  - no blank frames (YAVG 38–62).
- **Legibility:** the smallest text, the 26 px legend, reads in the 720p six-up, so it reads at 1080p.
- **Layout:** six 1080p stills per variant before 4K. They caught a map and a grid header inside the background bands, an oversized grid swell and faint dots, all fixed.
- **Text handover:** frame by frame, 0.3–2.9 s.
- **Shooting:** no hangs. Each film shot in 25–28 s and encoded in 10–14 s.

## Not checked

- The page wasn't watched live with `?play`, and the videos weren't watched in motion. I checked 12 stills per video plus the handover frames.
- No `verificador` run on the two lines.
- No reviewer pass on `escena.js` or `build.py`.

## For Ricardo or whoever stitches

- **Ruler range:** colonias with residents run from 1,390 to 1,786 m (1,390–1,752 m for those with 500 or more), not the prompt's «about 1,480–1,790». Three colonias with no residents have 4 reports between them.
- **Variant 5's totals:** 5,009 + 599 = 5,608 reports joined to a colonia. That is not Zapopan's list total. A viewer may set it against b26m's 13,784 for Zapopan.
- **Floor at the high end:** at 1,627 m or more, 75 of 157 colonias with 500 or more residents have no report, so the scatter's floor runs right too. Variants 4 and 6 show this. It is context, not a contradiction.
- **Labels beyond the two lines:** «reportes por cada 1,000 habitantes», tick labels, the two «Cada cuadro» headers and their key, «Arriba»/«Abajo» with their two detail lines, and «reportes». All are in `build.py`'s TEXTO and checked against the banned list.
- **Colour range:** the files are full range (`yuvj420p`, `pc`), and the data matches the tag (the background reads 25.5 against 26 in the source frame). `panel-aguagdl-wrapped-v5-4k.mp4` has no range tag, and v6-4k is `tv`. Don't stream-copy a variant into the film: re-encode the join or convert with `scale=out_range=tv`.
- **Frame folders:** `cuadros-1` … `cuadros-6` beside the videos are grain-free JPEGs (`SIN-GRANO`) and take 891 MB with the videos. They are kept for stitching.

## Skill

`.claude/skills/wrapped-animation/SKILL.md`, under «16:9 and long films», has a new bullet, «Variants of one new scene», covering:
- the build pattern;
- DPR-sized canvases;
- the helpers that exist (there is no `ioC`);
- the safe area outside the bands;
- framing a municipio map by population;
- stills before 4K;
- the colour-range warning.

## Later on 3 Dec, at Ricardo's request in chat

- **Variant 5, rendered again with b26's heatmap.** `rotacion-5.mp4` is new (3840×2160, 270 frames, 9.000 s, 10.1 MB, no doubled or blank frames). The earlier take is `rotacion-5-antes.mp4`, its sheet is `rotacion-5-antes-hoja.png` and its frames are `cuadros-5-antes/`.
  - **The heat:** b26's method and ramp, read from the film's own data-j: σ 0.6 km, reports per km², square-root scale. It uses Zapopan's reports only: the same 5,608 the counters split.
  - **The split:** one field and one scale for Zapopan as a whole. Its densest point is 386, so the scale tops at 400, the same as b26's. Each panel shows that field only inside its own half's colonias.
  - **The legend:** «0 · 100 · 400+», with «densidad suavizada · reportes por km²».
  - **Different source for b26:** b26's map counts 5,986 Zapopan reports. `siapabot-reportes.json` keeps the 1 Nov bulk load, which `cruces.json` leaves out.
- **Variant 2, tuning page.** `rotacion/ajustes-2.html` (with `ajustes.js`) shows film-2 with b09's rings background and a panel for the map only. The panel covers tilt, rotation (giro), zoom, horizontal and vertical pan, relief, colour by elevation, columns, entry timing and the crop. Each move has from, to, start, duration and curve. It also has a scrubber, play/pause and «Copiar valores».
  - With its starting values the map is identical to `rotacion-2.mp4` (pixel difference 0 in the map area, frames 150 and 210).
  - `film-2.html` now uses the rings background too; `rotacion-2.mp4` has not been rendered again.
  - The values go in `rotacion/ajustes-2.json`. Then run `python3 build.py` and render film-2.

## Variant 2 with Ricardo's values, 19 s (3 Dec, later)

- `rotacion/ajustes-2.json` holds the values Ricardo pasted. `film-2.html` and `ajustes-2.html` start from them. The page test (headless CDP) confirmed P2 equals the file and found no errors. «Volver a los de inicio» now returns to these values.
- Variant 2 runs 19 s (`DURS = {2: 19}` in `build.py`). The other five stay 9 s. In the page, the scrubber reaches 18.97 s.
- b09's 12 s of rings are stretched over the 19 s (`fondo_dur` in DATA, `escena.js` line 9). Left to run on, the top ring drifted out at about 13 s, leaving a dull haze. Stretched, frame 569's band matches b09's 12 s band.
- `rotacion-2.mp4` was rendered again: 3840×2160, 570 frames, 19.000 s, 31.3 MB, no doubled frames, YAVG 27–53. From about 14 s only the background moves: the columns end at 13.2 s, so YDIF stays under 0.05. The earlier 9 s take is `rotacion-2-antes.mp4`, with `rotacion-2-antes-hoja.png` and `cuadros-2-antes/`. No sheet was made for the new take: Ricardo is still tuning.
- With his crop (arriba 0, abajo 1015, izq 525), one polygon at the map's top right sits inside the top band.

## Variant 2: new values, top-5 labels and calmer rings (3 Dec, later still)

- `ajustes-2.json` now holds Ricardo's second set of values. The page test found P2 equal to them and no errors.
- **Top 5 colonias by report count** in `cruces.json`'s 5,608: Lomas de la Primavera 513, Ciudad Granja 449, Santa Ana Tepetitlán 374, Guadalupe Inn 362, Chapalita Inn 253. Sixth is Miramar with 230.
  - The film's `siapabot-reportes.json` (with the 1 Nov bulk load) ranks the same five in the same order: 533, 472, 374, 362, 258.
  - The labels carry names only, because the counts differ from b26's. Names are spelled as in the film. `build.py` asserts the top five, that there is no tie at fifth, and the spellings.
  - Each colonia's column and label share one colour from the film's PAL ramps: gold, coral, green, lime, cyan. The three neighbours (Ciudad Granja, Guadalupe Inn, Chapalita Inn) get coral, lime and cyan.
  - Column height is still reports per 1,000 residents, so these five are not the five tallest columns.
  - The labels enter from 11.2 s, 0.1 s apart (`P2.nombres`, in the page's «Entrada» group). They sit at least 40 px right of the headline.
- **The rings:** b09's top ring is whole to about 6 s, then thins and shows the traced grid. Ricardo called the old end «janky». They now run at b09's speed at first and slow to 15 %, ending on b09's 6 s (`fondo_fin`).
- **Not rendered.** `rotacion-2.mp4` is still the 19 s take with the old values and the stretched rings.
- **Bars by report count** (Ricardo's choice). Variant 2's bars now rise by report count. The colonia with the most reports reaches 1.4 × «alto», the same maximum as before; «tope» still caps. Every colonia with a report and a polygon gets a bar; the 500-resident filter is gone. The five named colonias are now the five tallest. The map's early colour is still per 1,000.
  - A label whose bar reaches the top band (y < 150) goes beside the bar, below the band. With Ricardo's framing that is Lomas de la Primavera, whose bar tops out inside the band.

## Variant 2: heatmap ground, gradient colours, steady labels (3 Dec, latest)

- `ajustes-2.json` holds Ricardo's latest values verbatim (labels from 11.2 s, columns 12.54–17.72 s, inclina to 73°). The page test found P2 equal to them, DUR 19, all five names at 18.9 s and no errors.
- **The ground is b26's heatmap** («color the map with the heatmaps»): variant 5's field and scale (reports per km², σ 0.6 km, square root up to 400, b26's six stops). Computed once in map km at 24 px per km. Each colonia paints it inside its own outline with its projection as a canvas matrix, so it rides the relief. The page's «Calor» start and duration fade it in. «Tono por altura» (the old «Color por altura») now only tints the ground under the heat. The per-1,000 colour on the ground is gone.
- **A legend** sits under the headline, at x 80, y 760: «0 · 100 · 400+» and «densidad suavizada · reportes por km²», as in variant 5 and b26. It fades in with the heat.
- **The five colours** are the heat ramp's five stops, hottest first: Lomas cream, Ciudad Granja orange, Santa Ana gold, Guadalupe Inn tan, Chapalita Inn blue. Tan and blue are lifted (×1.25, ×1.6) so they read on the dark ground. The other columns are now lavender (`tono(.45)` to `mix(INK, BLANCO, .3)`) instead of near-white, so the cream column stands apart.
- **Labels:**
  - **Lomas no longer drops.** A label whose bar nears the top band slides from above the bar to beside it, under the band, over 70 px of rise.
  - The topmost label is placed first. Others move down to clear it, never past their own bar top. A label that can't move down pushes the one above it up, never into the band.
  - Measured on every frame from 11 s to 19 s: the largest drop is 1.9 px per frame. Lomas sits at y 156 from 15.7 s to the end. The largest move is 11 px per frame, Lomas's slide at about 15 s.
  - From about 16.5 s the end of «Tepetitlán» touches the Lomas column (minor).
- A frame draws in about 10 ms (film-2, 1600×900, DPR 1).
- **Not rendered:** `rotacion-2.mp4` is still the older take.
- Ricardo's crop (abajo 1015) lets the map reach into the bottom band around 6 s, where the heat now shows bright spots.

## Variant 2 with variant 5's slide in front (3 Dec, latest)

Ricardo: «rebuild the html with these values, also add this slide before the animation, have the map seamlessly turn into the next slide». The values are `ajustes-2.json` as he pasted them.

- **Length:** film-2 now runs 25.6 s.
  - Variant 5's «Dos Zapopan» slide comes first, with variant 5's own timings, up to 8.0 s.
  - A 2 s flight follows (8.0–10.0 s).
  - The map runs on its own clock, whose zero falls at 6.6 s of the film. Its second 3.4 is where the flight ends.
  - The map times in `ajustes-2.json` are unchanged: film time = map time + 6.6.
- **The flight**, in three overlapping phases:
  - The two half-maps fly from their top views and merge into the map's camera. The heat stays on, and the slide's numbers, labels and divider fade in the first 0.25 s.
  - The headline's words drop to their new rows while the block is still at the top.
  - The words slide left as the block moves down into place. The legend travels with them, from under the slide's centre to its spot under the headline.
- **The legend** steps 60 px down in the flight's first quarter. Without the step, the left map's southern tip (down to y 883) passed behind it.
- **The background:** the slide's ondas2 crossfades to b09's rings at 9.5–10.5 s, after the kicker has left the top. The rings' taller top band covered the kicker in its slide position.
- **Checked:**
  - Frames 236–306, frame by frame: no word overlaps another, and no map pixel lies under any word or the legend.
  - Stills at 2.5, 4.7, 7.9 s, eight through the flight, and 10.5, 12.6, 16, 20 and 25.6 s.
  - Page test: P2 equals `ajustes-2.json`, DUR is 25.6 and the scrubber reaches 25.57 s. The new «Lámina» group shows «Vuela en» 8, «Dura» 2, «Llega al» 3.4. Setting «Vuela en» to 8.5 moves the map's zero to 7.1 s.
  - All five names are on screen at 25.5 s. The largest label move is 11.6 px per frame, which is the camera. Lomas holds at y 156 from 22.3 s.
  - A frame draws in 8.5–17 ms (1600×900, DPR 1), heaviest in the flight.
- **Variant 5 refactor:** variant 5 now shares `lamina()` and `leyenda()` with film-2. film-5, and films 1, 3, 4 and 6, are pixel-identical between the old and new `escena.js` (PSNR inf on 8 frames for film-5 and 2 each for the others). The word spans exist only in film-2.
- **To retune the slide:** use the «Lámina» group in `ajustes-2.html`, copy the values into `ajustes-2.json` (key `antes`) and run `python3 build.py`. The film's length is fixed at build time.
- **Still there:** one northern polygon sits inside the top band from about 10 s. It comes from Ricardo's crop (arriba 0).
- Nothing is stitched into the film and nothing is committed.
- **Rendered:** `rotacion-2.mp4` is 3840×2160, 768 frames, 25.600 s, 47.8 MB, `yuvj420p` full range.
  - No frame repeats the one before it, and YAVG runs 38–52.
  - The largest change between frames is spread over frames 287–292, where the block lands as the background fades.
  - From frame 730 (24.3 s) only the background moves.
  - The sheet is `rotacion-2-hoja.png` (frames 30, 141, 237, 264, 288, 378, 600, 767).
  - The earlier 19 s take, with Ricardo's first values and no heatmap, is now `rotacion-2-sin-lamina.mp4`, with its frames in `cuadros-2-sin-lamina/`.

## Stitched into the 4K film: b26 grows into «Dos Zapopan» (3 Dec, latest)

Ricardo: «render in 4k just the new section and then stitch it together with the move after this slide» (screenshot of b26), then «what i meant is to seamlessly transition between these two slides, doesnt matter if you remove the "donde estan" slides».

- **Film:** `~/Movies/agua-gdl/panel-aguagdl/panel-aguagdl-wrapped-v6-4k.mp4`.
  - 305.5 s, 9,165 frames (counted by ffprobe), 3840×2160, 30 fps, `yuv420p`, 309 MB.
  - Table: `panel-aguagdl-wrapped-v6-4k-cuadros.md`.
  - v5's mp4 and table are in `anteriores/wrapped/`. Its frames are hard links in `cuadros/frames-wrapped-v6-4k/`.
- **Order:** v5 0–719 (b01, b02, b04), 1560–3359 (b07 … b20), 3540–5186 (b22 … b26), the new scene's 768 frames, then v5 5190–9419 (b26m … b30).
  - Ricardo's four cuts (b05, b06, b09, b21) are out, and r1 «¿Dónde están?» isn't in it.
  - The new scene «alt» runs 138.9–164.5 s, frames 4167–4934.
- **The scene alone:** `rotacion/rotacion-2-b26.mp4` (25.6 s). Frames without grain are in `cuadros-2-b26/`, with grain in `cuadros-2-b26-grano/`. The page is `rotacion/film-2-b26.html`, written by `build.py`.
- **The move** (seconds of the scene):
  - It opens on b26's last full frame: b26's own markup, CSS and `calor()`, frozen at lt 21.9. b26's projection is fitted to our map (1,067 rings, worst point 0.054 px).
  - 0–0.45: b26's labels, text and clock fade.
  - 0.15–0.85: our Zapopan comes in under b26's heat, and b26's map and Guadalajara fade.
  - 0.7–2.5: Zapopan splits into the two half-maps. The other side's heat fades from 1.6 s. The legend (b26's own) moves to the slide's centre, and the background turns from plain to ondas2 (1.3–2.5).
  - From 2.63 s it is variant 5's slide as before, then the flight (8–10 s) and the map.
  - 25.1–25.6: it fades to plain background, so b26m starts as it did after b26.
- **Checked:**
  - Frame 0 against v5 frame 5187: max 2/255 at 1080p. At 4K it reads 31 dB, but 40 dB once blurred. The difference map shows only text edges, the footer included, which is the same markup in both: two shooters rasterise text differently, as the skill notes. Side-by-side crops look identical.
  - Each join frame (717–722, 2518–2521, 4165–4168, 4933–4936, 9164) decoded from the mp4 matches its source PNG at 42–49 dB, so every frame is in its place. The b26 → scene join changes YAVG by 0.3. There is a sheet of the 16 join frames.
  - Stills: 33 frames through the opening, the split, the flight and the end. The legend clears both maps throughout.
  - The raw frames have no small or missing files: the eight smallest are 760–767, the fade to plain background.
  - `build.py` reruns to byte-identical pages. `costura.py --seco` reprints the same table.
- **Not done:**
  - The film's source (`../build.py`, `../film-wrapped-v5.html`, `../cuadros.md`) still describes v5. The cuts and the insert exist only in the v6 mp4 and its table. Those files hold uncommitted edits from other work, outside this task's files.
  - Nothing is committed.
  - Ricardo hasn't seen the move in motion.
