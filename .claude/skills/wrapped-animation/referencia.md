# Reference studied

Six files Ricardo sent on 2 Dec 2026 (his own recordings of a music app's 2026 recap, in `~/Downloads`), measured first with `.claude/skills/animacion/frames.swift` and again the same day with ffmpeg 9.1 (installed by Ricardo; this build has no `drawtext`), frame by frame, with the tools in `herramientas/`. «Measured» is from the per-frame change (`medir.sh`, `corridas.py`) or pixel samples (`mosaico.py`); «by eye» is from a contact sheet at the recording's own frame rate (`hoja.sh`), to the nearest frame. Where the two passes differ, the ffmpeg row below replaced the old one.

| File | Size, fps, length (measured) | What it shows |
|---|---|---|
| `2d927ad2…e99b.MP4` | 1080×1920, 30 fps, 10.0 s, 300 frames | Share video: tile grid → fly-through → top song with rolling play count |
| `ScreenRecording…10-41-08` | 1206×2622, 60 fps, 15.8 s | Top genres: ruled list, the open row switching |
| `…10-53-01` | 60 fps, 142.3 s | Statement slide → playlists collage → album crate, #5 to #1 |
| `…10-56-06` | 60 fps, 68.2 s | Card pack: rip, five cards, flips, final reveal |
| `…10-58-41` | 60 fps, 378.0 s | Time tunnel: one slide per year, 2012–2025 |
| `…11-05-59` | 60 fps, 55.2 s | Mark intro, summary share cards, closing slide |
| `…13-21-50` (sent later on 2 Dec) | 1206×2622, 60 fps, 5.7 s | Stat slide «genres count»: two sets of concentric rings |
| `…13-22-32` (sent later on 2 Dec) | 1206×2622, 120 fps, 7.5 s | Stat slide «songs count»: fans of petals |

The phone recordings include the app's chrome and Ricardo's taps, so only auto-playing moves were timed from them.

## Source clips

Cut on 2 Dec 2026 from Ricardo's screen recordings of a music app's 2026 recap (and one share video), so every move and background the skill copies can be seen again without hunting through the long originals. They show the app's interface and branding, so they live outside the repo, in `~/Movies/agua-gdl/wrapped/referencia/`; `INDICE.md` there repeats this table.

Cut with ffmpeg 9.1, re-encoded for frame-exact ends (`-ss <from> -i <source> -t <length> -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p -an`), native frame rate kept, no sound. Times are seconds in the source. Checksums are SHA-256.

| Clip | Source | From–to (s) | fps, frames | Shows | Clip SHA-256 |
|---|---|---|---|---|---|
| `01-marca-intro.mp4` | `ScreenRecording_12-02-2026 11-05-59_1.MP4` | 8.5–14.0 | 60, 330 | Mark intro: badge and slanted year, arcs above and below, headline. Starts on the end of the slide before; bare ground 8.73 s | `e2e061af0e4c8f2b…` |
| `02-cuadricula-y-vuelo.mp4` | `2d927ad2b7b8750491940a49778c3e86afb07b642eb6271eb93d8daf3c45e99b.MP4` | 0–10.0 | 30, 300 | Share video (whole): tile grid scan, fly-through 2.033–2.733 s, rolling number | `22d40934cf09e5e5…` |
| `03-lista-remolino-y-arcos.mp4` | `ScreenRecording_12-02-2026 10-41-08_1.MP4` | 3.5–9.5 | 60, 360 | Ruled list: top swirl, bottom arcs and ripple, palette cut 6.70–6.90 s, open row | `7db7a719f1aad858…` |
| `04-fondo-anillos.mp4` | `ScreenRecording_12-02-2026 13-21-50_1.MP4` | 0–4.7 | 60, 282 | Stat slide «genres count»: push in 0.3–0.7 s, rings bloom 0.87–1.6 s, both ring sets. Ends before the control centre (4.7–4.8 s) | `ca9e9f9f936eef0a…` |
| `05-fondo-petalos.mp4` | `ScreenRecording_12-02-2026 13-22-32_1.MP4` | 0–6.8 | 120, 408 | Stat slide «songs count»: fans of petals, repeating every 2.8 s; 120 fps kept. Ends before the control centre (6.8–7.0 s) | `c3b2f001bc7ed857…` |
| `06-collage.mp4` | `ScreenRecording_12-02-2026 10-53-01_1.MP4` | 16.7–22.0 | 60, 318 | Statement to collage push (ends 17.17 s), tiles 17.17–17.9 s, list, whirl background | `19cec4999391c9a8…` |
| `07-caja.mp4` | `ScreenRecording_12-02-2026 10-53-01_1.MP4` | 35.0–42.0 | 60, 420 | Crate arrives 35.15–35.9 s, background bloom from 35.6 s, first album change 40.35 s | `561ce5ed390ada8c…` |
| `08-sobre-rasgado-y-giro.mp4` | `ScreenRecording_12-02-2026 10-56-06_1.MP4` | 2.5–6.0 | 60, 210 | Card pack: rip 3.117 s, open 4.15–4.6 s, flip 4.775–5.02 s, flip back from 5.285 s | `ba2abcc499b35f46…` |
| `09-deslizar-carta.mp4` | `ScreenRecording_12-02-2026 10-56-06_1.MP4` | 11.3–12.3 | 60, 60 | Card swipe 11.633–11.87 s and the rank label | `f842297efffcc067…` |
| `10-revelacion-final.mp4` | `ScreenRecording_12-02-2026 10-56-06_1.MP4` | 52.3–56.5 | 60, 250 | Final reveal: last swipe 52.56 s, two turns, glow, sparkles | `9b9b73cdda5e1b10…` |
| `11-tunel-anos.mp4` | `ScreenRecording_12-02-2026 10-58-41_1.MP4` | 38.0–44.0 | 60, 360 | Time tunnel: year slide and year change | `1c74b60bf1dc06ba…` |

Sources, in `~/Downloads` when cut (the originals are the evidence; keep them):

| Source | SHA-256 |
|---|---|
| `2d927ad2b7b8750491940a49778c3e86afb07b642eb6271eb93d8daf3c45e99b.MP4` | `a27a39207251400ac9b0dae4dc6075b410f3db9ec0cb03f8e9edcc4cabdbfdcd` |
| `ScreenRecording_12-02-2026 10-41-08_1.MP4` | `28795e2199aac9ef46c5e74c36df01e2a754593f2bd5f90280b0bdf505b14e52` |
| `ScreenRecording_12-02-2026 10-53-01_1.MP4` | `2488db60133eecb97ab0d537884f09021a1f66f37c4e3a2d3555d2165d3436b3` |
| `ScreenRecording_12-02-2026 10-56-06_1.MP4` | `7d890fe42426e5ceb99daf15bf896471476171127df09a577b0f2e386bbb53b1` |
| `ScreenRecording_12-02-2026 10-58-41_1.MP4` | `d74ceeec7be57478b6736ef7accbc0fe80f3e1b23ef32a79b5af05fc55484a13` |
| `ScreenRecording_12-02-2026 11-05-59_1.MP4` | `bddea35f0beb644281b7fdbbb1df1e2f8193dd5ca0b4018675c295a4ba106585` |
| `ScreenRecording_12-02-2026 13-21-50_1.MP4` | `3ff17c14deda5cde7da33797587f9ce3e220a1725dcf93926eea186dfa2aa5e5` |
| `ScreenRecording_12-02-2026 13-22-32_1.MP4` | `8594b3e8560bc5cded66a07ab05db82f2f4321a3ec5db6ed656a87af8e30e23c` |

`ScreenRecording_12-02-2026 11-05-59_1.MOV` (same recording, another container) was not used.
Not cut: the summary share cards and closing slide in 11-05-59, the rest of the crate's album changes (45.46, 66.85, 87.48, 116.92 s) and the other year slides; cut more with the command above when a loop needs them.

## Moves

| Move | Where | Timing | Notes |
|---|---|---|---|
| Grid scan | share video 0.33–2.2 s | clusters at 0.67, 1.00, 1.33, 1.67, 2.00 s (by eye, 10-frame cells) | 5×8 dim tiles; about nine light up and swell around a point |
| Fly-through | share video | 2.033–2.733 s, 22 frames (measured, `mosaico.py`) | Tile width per frame from 2.033 s, % of the frame: 15.3, 15.7, 16.7, 17.6, 19.4, 21.3, 24.1, 26.9, 29.6, 33.3, 38.0, 42.6, 48.1, 54.6, 62.0, 69.4, 77.3, 84.3, 90.7, 95.4, 98.1: an S-curve, fastest at 2.50–2.57 s, not exponential. It stops at the frame's width (a square 56 % of the height), never covering the frame. Centre stays on the middle column and drifts from 54.7 % to 46.6 % of the height. Luminance holds to 2.47 s, then falls 183, 177, 169, 157, 142, 122, 96, 67 (ground 26): the dimming takes 8 frames, not 4. Bare background at 2.767 s. The cluster's eight neighbours shrink back over 2.0–2.3 s (by eye) |
| Cover settles | share video | 2.80–2.94 s (by eye) | Fades in at resting size, 63 % of the width, top edge at 17.2 % of the height (measured), no movement |
| Text entrance | share video | label 2.83, name 2.87, artist 2.94, stat label 3.27 s; each about 6 frames (by eye) | Rises about 6 px on a 180 px cell, so about 36 px at 1080 |
| Rolling number | share video | 3.6–4.6 s (by eye) | Digits roll vertically; half-digits visible mid-roll |
| Slide push | playlists | 16.787–17.02 s; the run in the change data ends at 17.10 s with the title's fade (measured) | Old slide and its background leave upward while the new slide and its background arrive from below, a hard edge between them |
| Collage and list | playlists | title 17.03 s; tiles 17.17–17.9 s; rows at 17.17, 17.30, 17.37, 17.50, 17.57 s; hint line 18.1 s (by eye) | Twelve tiles, one every 50–70 ms |
| Crate arrives | crate | 35.17–35.8 s (by eye; run 35.17–36.39 s with the sentence) | A stack of covers rises from below the frame, fanned, a card with the year in front; the sentence fades in under it at 35.9–36.2 s |
| Album change | crate | 0.22–0.30 s per change (measured, ffmpeg: 40.34, 45.46, 66.85, 87.48, 116.92 s) | Front cover swings away to the left, hinged on its left edge, uncovering the next; the text under it crossfades afterwards |
| Year change | tunnel | fourteen runs of 0.57–0.78 s, mean 0.65 s (measured; the stretches where Ricardo scrubs the year row left out) | 38.73 s palette cut and fade-out; 38.83–38.93 s empty; 38.97–39.30 s fade-in in place (by eye) |
| Mark intro | intro | bare ground 8.73–8.98 s; blur-in 9.0–9.75 s; hold to 11.3 s; out 11.3–11.6 s; headline 11.65–11.9 s (by eye, 12 fps sheet) | The mark is a round badge and a slanted year, both filled with the gradient ramp, not the flat accent. It leaves blurring and sliding right. Arcs start at 9.15 s, do most of their growth by 10.7 s and keep creeping; they ease back a little once the headline is in |
| Pack rips | cards | 3.117–3.48 s (measured) | The strip across the top lifts about a strip's height and tilts 6–7°; the pack leans a degree or two. Then it waits for the tap |
| Pack opens | cards | 4.150–4.600 s (measured) | The pack drops out of the bottom, accelerating, while the cards rise about a tenth of their height from behind it; the strip leaves upward |
| Card flip | cards | 4.750–5.068 s and back 5.285–5.585 s (measured runs); at 60 fps the turn starts at 4.77 s, is edge-on at 4.83 s and flat by 4.97 s (by eye) | Rotation on the vertical axis through the card's centre, fast first and slowing: a quadratic ease-out over 0.20 s fits. The stack behind stays put |
| Card swipe | cards | 0.24–0.27 s (measured: 11.635, 27.755, 38.907 s) | The front card leaves to the left, accelerating and tilting about 10° anticlockwise; the next is already under it and steps forward. The rank label («#5» → «#4») crossfades in the last 0.10 s |
| Final reveal | cards | last swipe 52.56–52.83 s; first full turn 52.83–53.37 s at even speed; face-on hold 53.37–54.30 s, slowly growing to 82 % of the width while a glow rises from below; second full turn 54.30–55.0 s, slowing, edge-on with a flash behind it at 54.70 s; title 55.1–55.3 s; sparkles from 55.17 s, one every 50–60 ms; picture 55.3–56.0 s; name 55.5–56.0 s; figures 55.8–56.1 s (by eye, 15 fps sheet; runs measured 52.558–53.583 and 54.292–55.077 s) | The card is blank on both sides, its tab grey, until it lands; then the tab takes its colours |
| Open row | genres | palette and open row change in one frame at 6.685 s (measured: a 0.067 s run) | The open row is taller, its name near-white with a small line under it and an equaliser icon at the right; the others stay in the accent. Top and bottom gradient lobes |

## Added 2 Dec 2026 (clip loop)

Twelve 2 s clips of the template were put beside the recordings at matching moments (`herramientas/clips.txt`, `comparar.sh`). «Sheet» means read from a 7.5 fps par sheet (±0.07 s, ±2 % of the frame); «pixel scan» is measured on a full-size frame.

| Move | Where | Value | How |
|---|---|---|---|
| Mark | intro, 10.6 s | badge 5.5–36 % of the width, year 38–97 %, centre 48.1 % of the height | still at 540 px, by eye ±1 % |
| Intro arcs | intro, 10.6 s | about five arcs each side, 5.8 % of the height apart; nearest spans 26 % of the width, farthest 90 %; indigo halo, green body, mint/orange core | still, by eye |
| Headline entrance | intro 11.63–12.17 s | rises about 100 px (at 1920) and settles in about 0.5 s, centred 50 % down | sheet |
| Swirl lobe after the fly-through | share video 2.80 s | bright lobe over the top 15 % of the height | `mosaico.py` |
| Rolling number | share video | label from 3.4 s; digits settled by 4.4 s | sheet |
| List layout | genres 7.2 s | rules 4.0–95.9 % of the width at 30.05, 43.1, 52.14, 61.14, 70.18 and 80.13 % of the height (open row 13.05 %, closed 9.04 %); title text 25.1–27.2 % | pixel scan |
| Open row change | genres 6.63–6.95 s | the old open row's icon turns ▶ two frames before the palette cut; the new row's small line fades in over about 0.2 s | 30 fps sheet |
| Collage | playlists 17.2–18.6 s | upright packed mosaic, about 4 × 3, 8–88 % of the width, 29–63 % of the height; list centred from 69 %, rows 3.8 % apart; rings centred mid-width 23 % down | sheet |
| Card | cards 5–12 s | 5–88 % of the width, top 26 % of the height; rank label 19 % down | sheet |
| Final landing | cards 55.1–55.4 s | title 20 % down, its line 25 %; the card moves down about 11 % of the height as the title enters | sheet |
| Year slide | tunnel | year 29 % down; picture 36–63 % (about 51 % of the width); sentence 68 %; year chips 86 %. The old content is mostly gone on the frame the palette cuts | sheet |
| Stillness | cards recording | per-frame change never reads near 0 (medians 0.14–0.58 over the clips, phone noise included) | `medir.sh` |

## Added 2 Dec 2026 (second loop)

Read from `par.sh` sheets at the frame rate given and from pixel scans of single frames. Where a row here differs from one above, this one replaces it: the collage's «twelve tiles» and 8–88 %, the strip lifting «a strip's height», the first turn «at even speed», the card growing «to 82 %», the rank label crossfading «in the last 0.10 s», the next card «stepping forward», the card at 5–88 %, the landing moving the card 11 %, and the old open row changing «two frames» early. Percentages are of the recording's own width or height.

| Move | Where | Value | How |
|---|---|---|---|
| Intro arcs | intro 9.2–10.45 s | separate crescents, about 4.8 % of the height apart, nearest about 25 % of the width, farthest about 94 %; the nearest show first, about one more every 0.25 s; by 12.5 s the nearest two have faded back | 4 fps sheet and stills at 10.6 and 12.5 s, by eye |
| Intro waves (replaces the row above) | intro 9.3–17.5 s | one height per pixel through one colour ramp rebuilds the frame (mean error 4.7 of 255 over the lower half at 10.6 s); six waves a side, apexes 68.8, 74.3, 81.4, 86.3, 92.1 and about 103 % down at 10.6 s, arc radii 77–453 px (at 402 × 874), fitted mean height error 0.016; from 10.6 s each half slides out as a block: 0.2 % of the height by 11.0 s, 0.6 by 11.4, 1.5 by 11.6, 3.7 by 11.8, 6.1 by 12.0, 8.8 by 12.3, 10.5 by 12.6, 11.6 by 13.0, 12.6 by 14.0, 15.8 by 17.5; the nearest two do not fade, they move; inner waves brighten 10–30 % on the way | colours inverted to height, six-wave least-squares fit, then position, radius and gain refitted at twelve moments (scratch scripts, not kept in the skill) |
| List background | genres 3.5–9.5 s | one height through a ramp, as the intro; the palette cut is a 0.2 s crossfade of the ramp (6.70 s 15 %, 6.77 s 54 %, 6.83 s 89 %, 6.90 s done), shapes unchanged; bottom arcs around a point at 104 % of the width, 167 % of the height, outer edge 737 px away (at 402 × 874) at 4.0 s; inner level 0.83; a ripple's peak is 685 px out at 3.5 s and 710 px at 5.5 s, the next passes 685 px at about 8.7 s; top: red ring 12.9 % down at mid-width, 7.6 % at the left edge, 6.6 % at the right, ground by 22 %, creeping out about 2 px/s | radial height rows every 0.5 s; circle through three edge points; column scans |
| List | genres 5.0, 7.2 s | the recording opens with the list already shown, so its entrance can't be timed; the old open row loses its bars and small line three frames before the palette cut | stills; 30 fps sheet |
| Collage | playlists 16.75–19.5 s | title 17.6 % down, hint 21.2 %; tiles 2–98 % of the width, 25.9–62.7 % of the height; biggest 37.5 % wide, tilted about 8°, the others 17–19 % and upright; 14–16 tiles (by eye); rows at 69.4, 73.3, 77.1, 80.9, 84.8 %; title 17.0–17.15 s, first tile 17.1 s, all by 17.75 s; rows 17.1, 17.25, 17.3, 17.45, 17.52 s; everything keeps rising for about 1 s; the hint is near-white | still with a 10 % grid; 20 fps sheet |
| Crate layout | crate 37.5 s | front cover 17.5–82.5 % of the width, 25.7–56.5 % of the height; headline 64.7 %, line 70.5 %; after a change: label 60.3 %, name 64–67 %, detail 71 %, sentence 76 % | still with a 10 % grid |
| Crate arrives | crate 35.15–36.1 s | stack rises 35.15–35.9 s, slowing, the covers behind trailing; sentence 35.85–36.1 s, rising; background lobes from 35.6 s | 12 fps sheet, by eye |
| Album change | crate 40.35–41.1 s | cover swings 40.35–40.58 s and fades to a ghost; old text gone by 40.7 s; new text fades in 40.85–41.1 s | 30 fps and 5 fps sheets |
| Pack | cards 2.9 s | 6.3–93.8 % of the width, 26.6–86.4 % of the height; after the rip 9.2–90.4 % (scale about 0.92), leaning about 1.5° | still with a 10 % grid |
| Pack rips | cards 3.117–4.1 s | the hint goes at once; the strip's top rises 9.6 % of the height by about 3.38 s, tilted 5–7°, about 10° by 4.1 s; light between strip and pack grows 3.2–3.45 s | 30 fps sheet |
| Pack opens | cards 4.167–4.6 s | pack top per frame, px of a 468 px cell: 138, 140, 143, 150, 160, 175, 200, 222, 247, 282, 317, 367, 417 (fits t^2.2); strip leaves upward 4.3–4.5 s; the card rises about 4 % of the height and grows as it comes out | 30 fps sheet |
| Card at rest | cards 4.7 s | with its tab 6–86 % of the width, stack edges to 93 %, 25.4–76.6 % of the height; tab 14.6 % of the width; picture circle 56 % of the width; rank label 19.5 % down | luminance profile and grid still |
| Rank label | cards | after the open: max luminance 36 at 4.70 s, 141 at 5.00 s, 170 at 5.33 s. Over the swipe that starts at 11.633 s: 172 at 11.733, 112 at 11.767, 49 at 11.80, 37–39 to 11.867, 96 at 11.90, 154 at 12.00, 174 at 12.10 s | box scan per frame |
| Card flip | cards 4.775–5.02 s | edge-on about 4.84 s; the right edge comes forward | 60 fps sheet, by eye |
| Card swipe | cards 11.633–11.87 s | hand-driven at first; tilt about 10°; the next card already lies under the front one and does not move | 60 fps sheet, by eye |
| Final reveal, turns | cards 52.83–55.05 s | turn 1: edge-on 52.90, back 53.03, edge-on 53.23, face-on about 53.40 s; turn 2 from 54.30 s: edge-on 54.43, back 54.50, edge-on 54.70 with the flash (54.63–54.77), face-on about 55.05 s | 15 fps sheets, by eye |
| Final reveal, size | cards 53.4–54.3 s | card's left edge, % of the width: 22.5 at 53.40, 13.0 at 53.50, 6.0 at 53.633, 2.0 at 53.767, 0.2 at 53.933, 0.5 to 54.067, 3.2 at 54.20, 9.2 at 54.30 s; about 74 % of the width at 53.45 s and about 105 % at its largest | longest dark run per frame, row 40 % down |
| Final reveal, glow | cards 53.9 s | luminance at 40 % across: 49 at 62 % down, rising to 147 at the bottom edge, over the card; still on at turn 2's first edge-on | column profile; sheet |
| Final landing | cards 55.0–56.2 s | card 10–90 % of the width, 32.6–84.3 % of the height (7.7 % lower than at rest); title 20 %, line 25–27.5 %; title 55.1–55.3 s; small sparkles from 55.0 s, big from about 55.37 s; tab colours 55.1–55.23 s; picture 55.3–56.0 s; name 55.6–56.2 s; line 56.0–56.2 s; figures about 56.1 s | 15 fps sheet and still |
| Year slide | tunnel 40.5 s | year 30.6 % down; circle 52 % of the width, centred 49.3 % down; sentence 66–69 %; chips 86 %; the chips not chosen are near-white | still |

## Added 2 Dec 2026 (third loop: swirls and the mark's entrance)

Measured with ffmpeg frames and numpy (`herramientas/fondos/`). Pixel values are at 402 × 874 unless a row says 201 × 437. Where a row differs from one above, this one replaces it (the list's top swirl, the mark's entrance).

| What | Clip and time | Reading | How |
|---|---|---|---|
| Rings, shape | 13-21-50, 1.3–4.5 s | both outer edges are circles around fixed points: top centre (10, −172), bottom centre (450, 715) at 201 × 437; the edge is off the circle by 0.7–1.6 px (top) and 0.3–0.8 px (bottom) | least squares on the edge (height 0.5) every 0.2 s |
| Rings, growth | same | top radius 294.3 → 312.6 and bottom 447.2 → 464.5 between 1.53 and 4.53 s (201 × 437): 12.2 and 11.5 px/s at 402 × 874; bloom before that, 267.0 → 292.6 (top) and 423.1 → 445.4 (bottom) between 1.13 and 1.33 s | same fit, radius only |
| Rings, colour | same, 2.8–3.2 s | colour depends on the distance from the edge: `RING_TOP` (205 px inside to 40 px outside) and `RING_BOT` (170 px inside to 40 px outside), every 5 px | median colour per 5 px ring of the mean frame, interface masked |
| Rings, why not a height ramp | same, 3.5 s | one ramp read off a column (ground to cyan peak) inverts with mean error 13.2 of 255 and 43.9 at the 90th percentile: the inner blue is off that ramp | `rampa.py` |
| Rings, push | 13-21-50 | the slide before leaves and this one arrives between about 0.3 and 0.7 s | mean change per frame at 15 fps |
| Petals | 13-22-32, 1.0, 3.5 and 6.0 s | long ovals tilted about 35–40° across the top, tips near 20 % down; two large ones at the bottom tilted about −25°, upper edge about 79–80 % down; three small ones at the left edge, 68–75 % down, that come up one after another; neighbours meet in a shallow valley (height about 0.6), not a hard edge | height map printed as digits, and an enlarged sheet; by eye |
| List top swirl (replaces the earlier row) | genres 4.6–8.8 s | rings wider than tall (2.8 times near the centre, 1.7 times from 145 px out, by eye) around (208, 42); six tables of 45 angles × 29 ring distances, each the mean of 13 frames; 35–36 % of the cells see the background; consecutive tables differ by 0.08–0.12 (rms of height), first and last by 0.21; the best single shift between 4.6 and 6.3 s is 6 px outward (rms 0.159 against 0.194 unshifted), so the pattern changes more than it moves | `desenrollar.py` |
| Mark entrance (replaces «blurs in») | intro 8.95–9.9 s | first speck 8.95–9.1 s; pale blue-white blob at a third of the size 9.15 s; full size, blurred, gold with a pale rim 9.35–9.5 s; nearly sharp, green entering from the lower right 9.55 s; sharp with indigo at the lower right and an indigo shadow under the year 9.6–9.9 s | 15 fps strip cropped to the mark, by eye |

Tried and dropped, so nobody repeats them:
- List top swirl as a one-arm spiral, then as three thin ridges on wide ovals plus orbiting blobs: both read as lines and dots on a flat field. The recording has broad levels with soft streaks; its thin arcs are ramp colours at the rims of the streaks.
- Fitting the intro waves' width as a function of position: the waves keep their shape and each half slides as a block.
- A colour ramp read from thin rims: blur desaturates them; read it from gentle slopes.
- Comparing at a time outside the scene (list: before 4.085 s or after 9.085 s of the recording): the frame shows another slide.

## Added 2 Dec 2026 (fourth loop, after render d: mark, list top, rings, petals)

Pixel values at 402 × 874. Times for the mark are `t = recording − 8.7 s` (our intro's clock). Rows here replace the ones above on the same subject: the mark's extents (59–1048 px), «leaves sliding right», the headline at 2.95 s, the list's six unrolled tables and the rings' bloom.

| What | Clip and time | Reading | How |
|---|---|---|---|
| Mark, entrance is growth | intro, 60 fps, t 0.3–0.67 s | each shape grows about a point at its own lower right while a blur clears; it is not a fade of the finished mark and not a wipe (the centroid starts outside the badge's final rim, which a clipped reveal cannot do). Size as a share of final: 0.07 at 0.333 s, 0.25 at 0.4, 0.5 at 0.467, 0.78 at 0.533, 0.95 at 0.6, 1 at 0.667 (`MARK_S`); the year runs about 0.025 s behind the badge | lit box at half maximum, centroid and «mass» per frame (`herramientas/marca/m2.py`) |
| Mark, blur | same, to t 1.0 s | 25–75 % edge width of the badge's rim per frame, turned into a Gaussian blur (÷ 1.349, × 1080/402): about 40 px at 0.5 s, 24 at 0.6, 12 at 0.77, 5.6 at 0.9, 0 at 1.0 (`MARK_BLUR`) | `edge.py` |
| Mark, colours | same, t 0.45–2.88 s | each shape has its own corner-to-corner gradient; the colours sweep in from the lower right: pale blue-grey, gold, olive, periwinkle, indigo. Tables of nine places along the diagonal at about 28 moments (`MARK_B`, `MARK_Y`) | `tabla2.py`: badge from its brighter pixels, year from the median of ink pixels |
| Mark, the indigo stays | t 1.0–2.4 s | the lower-right zone holds about (81, 86, 175) through the hold | zone means, `m2.py` |
| Mark, size and growth in the hold | t 1.0–2.4 s | badge's left edge 29.7, 26.7, 17.1, 11.3 px and the year's right end 383, 391, 397, 401 px at 1.0, 1.3, 1.9, 2.4 s: the whole mark grows about 7.2 % a second about its centre (0.935 of its 10.6 s size at 1.0 s). At 10.6 s of the recording it spans 47–1072 px of 1080; the badge is 350 px across | circle fitted to the badge's upper-left rim, right end of the year (`geo.py`) |
| Mark, exit | t 2.53–3.03 s | it does not slide right (its left edge keeps moving left). The badge fades first while indigo covers what is left and the blur rises (2.5 px at 2.6 s, 14 at 2.77, 38 at 2.9); mass 1 at 2.53 s, 0.86 at 2.77, 0.46 at 2.9, 0.35 at 3.0, gone by 3.04 (`MARK_O`). The headline starts at 3.03–3.07 s | same scripts |
| Background canvas | list, 4.6–8.8 s | until render d every background drawn through `drawRGB` sat 3.7 % wider and 2.1 % taller than its fit, because the canvas is 20 px larger than the stage on each side and 0–1 ran over the canvas. Found as the best match between our list top and the recording (scale 1.04 × 1.02, 10 px up, difference 7.9 against 14.7 unshifted) | brute-force scale and shift search |
| List top, what the recording shows | genres, 4.1–9.1 s | the status bar is see-through; the pill and the two round buttons only darken: out = 0.35 × background + 19.2 per channel (four fits across the pill's edges: 0.348–0.372 and 16.9–19.6). Undone, the pill's area inverts with median error 3.9–6.7 of 255 (open background 2.2–2.6). Background seen on 66–68 % of the top 200 rows | `fondos/trazar_lista.py` |
| List top, traced grids (replaces the unrolled tables) | same | thirteen grids of 101 × 63 cells, 4 px apart, at 4.1, 4.5, 4.9, 5.3, 5.7, 6.1, 6.45, 7.15, 7.5, 7.9, 8.3, 8.7, 9.1 s, each the mean of 13 frames; neighbours differ by 0.027–0.042 (rms of height), 0.073 across the palette cut. Ours against the recording above our title (rows 0–167, interface masked, 5 × 5 mean): 6.7–8.7 of 255 at eleven moments; render d read 15.5–18.5 | `trazar_lista.py`, comparison by a scratch script |
| Rings, bloom (replaces «bloom 1.13–1.33 s» as an opening from nothing) | 13-21-50, 60 fps, 0.8–2.0 s | the rings brighten where they stand: the brightest ring's level (largest channel, 3 px rings) is 30 (ground) to 0.87 s, 66–72 at 1.0, 109–122 at 1.1, 155–172 at 1.2, 199–221 at 1.3, 221–243 at 1.4, 251 from 1.6 s; the lit band's inner edge is already at its place at 1.0 s | level by distance from each centre, per frame |
| Rings, inside the top set | same, 2.8–3.2 s | 260–210 px inside the edge, around the clock and the island: dim olive 42482b, brown-red 4b3229, olive 5c5c38, green 507c4e going outward. Loose: quartiles 40–90 apart per channel | median per 5 px ring, interface masked |
| Petals, they repeat | 13-22-32, 1.0–6.6 s | the heights repeat every 2.8 s: rms between frames a lag apart (mean of five starts) is 0.014 at 2.8 s, 0.022 at 2.9, 0.033 at 2.7 for the top; 0.022, 0.031, 0.041 for the bottom and left. A still picture is therefore right only every 2.8 s (the 4 s oval fit held still: 0.057 at 4.0 s, 0.118–0.128 at 2, 3, 5 and 6 s) | `fondos/petalos_alturas.py` (ramp inversion: median error 0.9–1.0 of 255), lag scan by a scratch script |
| Petals, flow (replaces «drift 2 px/s», a guess) | same | median flow of 20 px blocks 0.4 s apart: top fan (35, −10) px/s from 458 blocks, bottom fan (−30, −15) from 196, low ones at the left (20, 10) from 66. Along a petal's long axis block matching is weak, so read these as the across-axis speed plus a loose along-axis one. A time-position strip across each fan shows new petals born at the fan's inner edge (top) or dying at it (bottom) about every 2.7–2.8 s | `fondos/petalos_flujo.py`; strips by a scratch script |
| Petals, fitted chains (replaces the by-eye ovals) | same, phases 4.0, 4.7, 5.4, 6.1 s | three chains of ovals whose every property depends on the chain place u = k + (t − 4)/2.8 (`PET_CH`): rms 0.068 of the height range at the four fitted moments and 0.066–0.071 at 1.0, 2.0, 3.0 and 6.6 s, which were not fitted; render d's ovals read 0.148–0.168 at seven moments, bare ground 0.32. The descent stopped at its 150-sweep limit, not at convergence. Thirteen free ovals fitted to 4.0 s alone reach 0.055 there | `fondos/petalos_cadena.py` |
Tried and dropped in this loop:
- The mark as a soft radial mask opening over the finished shapes: the measured centroid and edges are those of growth about a lower-right point.
- The year's colours from the brightest fifth of its pixels: washed out. The median of ink pixels reads right.
- Petals as N equal ovals on a loop with a fade at each end (a conveyor): rms 0.095, and the left fan collapsed into one blob. Letting size, tilt and height change along the chain is what fits.
- Reading the petals' motion from ovals fitted moment by moment: the fits jitter by a step (12 px) and say nothing; the lag scan and block matching do.
- The list's top with wide box masks for the status bar and pill, the middle filled flat (eleven unrolled tables, 39 % seen): the middle read as a wedge. Enlarging the recording four times showed most of what the boxes hid.

## Colours (measured from the twelve stills, bucketed to 8 levels)

- Ground `#181818`–`#202020`.
- Text: lavender `#a0a0f0`–`#a0a0f8`, coral `#f09088`–`#f89090`, lime `#c8e870`.
- Lavender gradient, across one band: `#4838a0`, `#5048ac`, `#7388d8`, `#87b9ea`, `#a9d6c9`, `#5b7c25`, `#f8c058`.

Cards are objects: their faces carry near-white type on black, a ring round the portrait and a side tab in the ramp; only the text set on the slide itself is in the accent.

Not studied: sound, the share sheets and the swipeable summary cards (hand-driven), the «party» slide, the equaliser icon's motion, the crate's fan angles.

## Added 2 Dec 2026 (fifth loop, after render e: rings' top set and petals traced)

Ricardo on render e: the top rings «still not 1:1, look at each individual inner ring», the petals «curved and a bit smaller». Pixel values at 402 × 874. Rows here replace «Rings, shape/growth/colour/inside the top set» for the top set and «Petals, fitted chains».

| What | Where | Measured | How |
|---|---|---|---|
| Rings, top set is not concentric | 13-21-50, 0.9–4.8 s | time-position strips down x = 150, 260 and 330: the outer band moves out slowly; the inner green-teal band starts higher and merges into the blue below it, so inner rings spread faster than the outer edge. Searching a radial speed per distance band (centre (20, −344)): 12 px/s only at 550–620 px (the outer band), 0–4 elsewhere | strips at 20 fps; mid-frame error search |
| Rings, keyframes needed | same, 1.6–4.6 s | a held-out frame midway between two grids: 0.72 of 255 at 0.2 s spacing, 1.59 at 0.4 s, plain crossfade; with a radial flow of 8–22 px/s it is worse (1.4–2.8 and 2.4–4.5) | cleaned 4 px grids every 0.1 s |
| Rings, end of the recording | same | the control centre covers the slide from about 4.8 s; 4.6 s is the last clean moment used | sheet of cleaned grids |
| Buttons' darkening | both recordings, five moments | out = k × background + c across the rims: k 0.29–0.36, c 18.9–26.1, residual 7.7–12.4; 0.33 and 22 used | least squares, 24 angle bins |
| Petals, flow between grids | 13-22-32, 1.2–6.4 s | least mid-frame error at 0.2 s spacing: top (40, 0) px/s 1.00 of 255 (crossfade 1.36), bottom (−50, 0) 1.28 (1.74), left (20, 0) 0.51 (0.57); at 0.4 s spacing top 1.80 (3.70), bottom (−30, −20) 2.45 (4.95). Used: (40, 0), (−40, −10), (20, 0) | search in steps of 10 px/s |
| Petals, loop | same | frames 2.8 s apart differ by 1.4–2.2 of 255 (grain included), frames 0.1 s apart by 3.05 | cleaned grids |
| Tables | both | palette error 1.55 (rings), 1.82 and 1.31 (petals) of 255; cells seen: 89.2 % of the rings' top 95 rows, 87.7 % and 97.5 % of the petals' two blocks | `fondos/trazar_fondos.py`, output read whole |
| Ours against the recording | frames 515, 540, 570 (rings), 672, 700, 756 (petals) of render f's template | rings: 2.9, 3.2, 3.4 of 255 in the top 6 % of the height; petals: 3.7, 3.8, 2.9 in the top 17 % | our frame averaged to the same cells |

Rejected this loop: drawing the top rings by distance from one fitted circle (render e); straight ovals in chains for the petals (render e).

### How the fifth loop went (for whoever picks this up)

Ricardo's words on render e: «the top anillos are still not 1:1, look at each individual inner ring and see how it's made» and «the petals themselves are curved and a bit smaller, try harder». Mid-loop: «study them with ffmpeg» and «you don't have to re render the whole thing, just these animations».

1. **Looked before measuring.** Full-resolution crops (1206 wide) of both recordings at 3.0 s, then six moments tiled. What the eye found: the top rings are not concentric bands but separate arcs whose inner ones bend more tightly and sit off-centre from the outer edge; the petals are pointed, bent lobes with pale cores near one end, shorter than our ovals, not straight ellipses.
2. **Time-position strips** (`estudio_fondos.py tiras`, columns 150, 260, 330): the outer band creeps out; the green-teal band inside it starts higher and merges into the blue below it within about 2 s. One centre and one speed cannot make that, which is why render e's rings, exact on the outer edge, were wrong inside.
3. **Buttons measured, not masked** (`botones`): k 0.29–0.36, c 19–26 for the two round buttons in both recordings; 0.33 and 22 used, the same physics as the list's pill (0.35, 19.2).
4. **Cleaned grids every 0.1 s** of both recordings: 4 px cells, interface undone or hidden, hidden cells filled by diffusion. 86.7 % of all rings cells and 94.9 % of all petals cells were seen.
5. **How many keyframes, and whether to move them** (`medio`). Rings: plain crossfade wins (0.72 of 255 at 0.2 s spacing, 1.59 at 0.4 s); a radial flow only helps the outer band (12 px/s at 550–620 px from the centre) and hurts everywhere else, so the rings crossfade at 14 uneven moments, denser in the bloom. Petals: a flow per fan halves the error at 0.4 s spacing and cuts it by about a quarter at the 0.2 s spacing used (top 1.00 against 1.36, bottom 1.28 against 1.74, left 0.51 against 0.57), so the petals are carried along (40, 0), (−40, −10) and (20, 0) px/s between grids.
6. **Loop check** (`bucle`): petals 2.8 s apart differ by 1.4–2.2 of 255 against 3.0–3.2 for frames only 0.1 s apart, so one 2.8 s loop of 14 grids (each the mean of its two twins) stands for the whole recording.
7. **Stored as one byte per cell** into a 255-colour palette per table (k-means): palette error 1.3–1.8 of 255. The template grew from 177 KB to 672 KB with these tables (at that time; the sixth loop's tables took it to 1.18 MB).
8. **Spliced in place** of the old `RING_TOP`, `RING_R`, `PET_RAMP`, `PET_CH` code; `RING_BOT`, `RING_R2` and `RING_AL` kept for the bottom set. Script extracted and passed `node --check` before shooting.
9. **Checked on numbers, then on sheets** (`nuestro`, `par.sh`): rings 2.9–3.4 of 255 in the top 6 % of the height (3.2–4.9 between the title and the tiles), petals 2.9–3.8 in the top 17 %. Sheets `par-f-anillos.png` and `par-f-petalos.png` read the same to the eye.
10. **Rendered only the two scenes** (frames 480–824) as `anillos-petalos-2026-12-02-f.mp4`. A full render had been started and was stopped at Ricardo's word; its partial file (860 of 1,455 frames) was deleted so it would not pass for render f.

Mistakes on the way, so they are not repeated: PIL is not installed (writes go through ffmpeg rawvideo or `png.py`); an ffmpeg glob that matched nothing failed only the sheet, not the shot, so check the frame count before reading a sheet; `trazar_fondos.py` first ran its work at import time, which stopped `estudio_fondos.py` from reusing its `clean()` (now behind `main`).

What happened after: in the sixth loop (below) another session, on Ricardo's «Fit their own», traced the collage's and the crate's own backgrounds and set `OWN_BG = true` in `plantilla.html`. Since then the film shows those, and the rings and petals of this loop appear only with `OWN_BG = false` or in a stat slide that calls `bgRings` or `bgPetals`. Render f predates the switch.

## Added 2 Dec 2026 (sixth loop, after render e: the collage's and the crate's own backgrounds, traced)

Ricardo, asked whether the rings and petals belong on the collage and crate: «Fit their own». Recording 10-53-01, pixel values at 402 × 874 unless said. Render g (`plantilla-2026-12-02-g.mp4`), sheets `par-g-collage.png` and `par-g-caja.png`.

| What | Where | Measured | How |
|---|---|---|---|
| Collage, push ends | 16.95–17.35 s, 60 fps | change per frame falls from 31.5 to about 1.2 by 17.17 s; the frame at 17.033 s sits 34 px lower than the settled picture | mean abs frame difference; scale-and-shift search |
| Collage, when the whirl shows whole | 17.0–17.15 s | about 0.1 s: after the push, before the first tile fades in (faint at 17.1 s) | 20 fps sheet |
| Collage, list's ramp on this frame | 17.0–17.15 s | inversion error median 4.0–4.4 of 255, 90th percentile 16.6–18.4; the broad orange glow comes back red | `rampa_lista.inv`, sheet |
| Collage, change on the open strips | 17.5–22.0 s every 0.5 s | traced frame held still: 1.1–6.2 of 255; best scale about (201, 386): 0.9975, 1.0025, 1.015, 1.0225, 1.0325, 1.0325, 1.0275, 1.0175, 1.0025, 0.9925 → 1.0–4.3 | `fondos/trazar_collage.py` |
| Collage, rings' travel and repeat | 17–35 s, 10 fps | top edge at x = 201 rises about 35 rows in 9.2 s (3.8 px/s), fades, and a new one enters; frames a lag apart differ least at 10.0 s (6.3 of 255; 4.1 at 0.5 s) | time-position strip read by eye; lag scan |
| Collage, models that did not fit | 19–34.6 s, strips with tile tops in them | still frame 13.9; looping zoom (period 10.1 s, ratio 1.125) 12.7; turn in a slanted plane 9.0–15.8 against 11.1–18.0 unturned | grid searches; the strips of these two runs included tile tops and a hint line, so only the comparison between models holds |
| Collage, ours against the recording | frames 496, 540, 570, 585, 600, 624 of render g | 0.9, 2.8, 4.8, 4.6, 4.1, 3.0 of 255 on the two strips (bare ground: 4.0, 5.4, 8.0, 7.6, 6.5, 4.3) | `fondos/comparar_traza.py` |
| Crate, speed of change | 35.5–42 s, side strips and band above the covers | a frame against the one 0.2, 0.5, 1, 2 s later: 10.8, 18.9, 26.0, 32.3 of 255 | 5 × 5 smoothed, 10 fps |
| Crate, level over time (bloom) | same strips | above ground: 4 at 35.5 s, 29 at 36.0, 61 at 36.5, 79 at 37.0, then 67–80 | mean of the strips |
| Crate, near-repeat | 37–67 s, 15 fps at 201 × 437 | least difference at a lag of 6.67 s: 11.1 of 255 (6.0 at 0.2 s); grain floor 1.6 | lag scan; frame against the mean of its neighbours |
| Crate, models that did not fit | same | one colour loop with a phase per pixel: 57.8 left over (pixel mean alone: 17.2); periodic series, 1/2/3/4/6 harmonics at 6.6 s: 10.8, 9.1, 8.5, 8.2, 8.0 | least squares, frames with a cover change left out |
| Crate, layers | 35.1–41.7 s, 99 frames, grid 67 × 100 | left over on cells always seen, by layers kept: 0: 25.1, 2: 11.7, 4: 8.7, 6: 6.8, 8: 5.2, 10: 4.0, 12: 3.2, 16: 2.2, 20: 1.7; 14 layers after rounding to bytes, all frames: 3.9 (per frame 1.4–4.5; 23.0 and 9.4 at 40.4 and 40.8 s, where the swinging cover is in the recording's strips); 58.2 % of cells filled in | `fondos/trazar_caja.py`, output read whole |
| Crate, ours against the recording | frames 660, 675, 700, 720, 750, 780, 810, 824 of the template render g was shot from | 7.0, 8.3, 6.2, 5.3, 5.9, 6.9, 7.1, 6.1 of 255 (bare ground: 33.0–78.5) | `fondos/comparar_traza.py` |
| Whole film, stillness | render g | near-still runs (≥ 10 frames, change < 0.05): 0.03 s (10) and 18.97 s (20, collage); none in the cards scene (least change there 0.047), where renders b and e had three. Why the cards scene changed was not checked | `medir.sh` |

Rejected this loop: palette cycling and a periodic series for the crate; a looping zoom and a slanted turn for the collage; turning the collage's frame into heights. Not checked: `mosaico.py` on render g; every scene outside 16–27.5 s; whether shots of one frame are identical run to run (frame 540 shot alone and shot in sequence differ in the tile area: 76,592 px, mean 0.019 of 255; frame 720 is identical).

## Added 2 Dec 2026 (seventh loop: the intro waves' beat)

Ricardo, on the waves' slide-out: ours «looks just like a static asset shrinking, not a live object», the recording's «has a pulsating effect». Recording `…11-05-59`, lower half, 60 fps, 201 × 218; our seconds = the recording's − 8.7.

| What | Where | Measured | How |
|---|---|---|---|
| Beat, spacing | 13.183–22.183 s | mean brightness of the middle columns jumps at 13.183, 13.933, 14.683, 15.433, 16.183, 16.933, 17.683, 18.433, 19.183, 19.933, 20.683, 21.433, 22.183 s: 0.750 s apart | frame-to-frame change above 0.35 of 255 |
| Beat, not the codec | whole file | keyframes every 1.000 s (8.002, 9.002 … s); the recording's «next» button moves on the same frames as the waves | `ffprobe -skip_frame nokey`; difference picture after − before a beat |
| Beat, during the entrance and slide-out | 9.3–14.6 s | mean height of the middle strip, less its running median (31 frames): bumps at 9.450, 10.950, 11.767, 12.450, 13.217, 13.950 s, so 0.75 s apart back to the waves' first frames (none found at 10.2 s) | heights by nearest `WAVE_RAMP` colour |
| Beat, shape in time | ten beats, 14.683–21.433 s, brightest twentieth of the cells | by frame from the beat: −1: 0.11, 0: 0.91, 1–4: 1.0, 5: 0.91, 6: 0.76, 7: 0.60, 8: 0.46, 9: 0.38, 10: 0.30, 11: 0.22, 12: 0.15, 13: 0.10, 14: 0.06, 15: 0.02, then about −0.07 (drift between beats) | mean of frames +1…+4 less frames −6…−2, averaged |
| Beat, size | beats at 14.683, 16.183, 19.183, 21.433 s | height after / before 1.052, 1.061, 1.054, 1.053 (through the origin; straight line 1.04–1.06 with 0.000–0.007 added); by height before: 0.15–0.3: +0.007 to +0.009, 0.3–0.45: +0.029 to +0.032, 0.45–0.6: +0.032 to +0.035, 0.6–0.75: +0.040 to +0.050, 0.75–0.85: +0.014 to +0.024, above: +0.004 to +0.007 | cells with height above 0.15, the button's corner left out |
| Beat, where | same | a cone from the first wave down: bright cores gain, blue rims lose blue (they turn toward green), ground unchanged | difference picture, × 6 |
| Ours with the beat | intro frames 0–149 of the template, 30 fps | lower half's mean brightness jumps on frames 67 (2.233 s: +1.6; recording +2.1), 112 (3.733 s: +1.1; +0.7) and 135 (4.5 s: +1.2; +0.9); the beat at 2.983 s is inside the slide-out on both | middle columns, frame to frame |

Not what it looked like at first: the ticks on the time strip were taken for keyframes until the keyframe times were read. Not done: the beat's size inside the slide-out; whether the waves also move on the beat (only colour was compared); a beat in any other background; a per-wave or per-height gain.

## Added 2 Dec 2026 (eighth loop, after render g: grid scan, reveal, cards stage, tunnel; render i)

Ricardo, on render g: «still not 1:1 to the reference», review frame by frame why. The whole of render g was read against the clips at 4 fps, then each scene that differed at 30 fps. Share video = clip `02-cuadricula-y-vuelo.mp4` (1080 × 1920, no phone chrome; our seconds = its seconds + 5.0).

Why the skill fell short (four causes, each now a rule in SKILL.md, «Matching a background» 16–18):

1. A rendering bug nobody saw. `drawGrid` filled 108 × 192 px of a canvas the intro had left at 270 × 480, so the intro's waves stayed behind the tiles, with a dark rectangle at the top left, through the whole scan (renders d–g). Loops five to seven rendered only the scenes they touched and never re-read the film.
2. A move modelled from sheets that were too slow. The grid scan was described from 7.5 fps sheets as a 3 × 3 cluster popping every 0.33 s. At 30 fps it is one spotlight travelling without a stop.
3. Stand-ins kept where a loop never reached: the reveal's background was the list's swirl (a horseshoe of rings; the recording has slanted rainbow ovals), the cards' was a grey vignette, the tunnel's 22 short fat streaks from a point above the circle.
4. Invented motion: the cards' vignette drifted «so the frame is never still»; the recording's stage is still.

| What | Where | Measured | How |
|---|---|---|---|
| Grid scan, first tile | share video 0.37–0.53 s | tile (0,0) swells alone | per-cell brightness (max channel above 75 after a 5 × 5 box filter), 30 fps |
| Grid scan, path | 0.53–2.10 s | centre as (column, row), 44 frames: table `SCAN` in `plantilla.html`. Right along rows 0–2 to column 3, down the right side to row 6 by 1.3 s, left along row 6 to column 1 by 1.57 s, up to row 3.4 by 2.0 s, then toward the chosen tile (2,4). Not measured after 2.1 s | centroid of lit cells; biased toward the middle near the frame's edges |
| Grid scan, size by distance | same frames | median width, % of the frame, by distance from the centre in tile pitches: 0.25–0.5: 16.5; 0.5–0.75: 15.2; 0.75–1.0: 14.4; 1.0–1.25: 11.9; 1.25–1.5: 8.9; 1.5–1.75: 5.7; from 1.75: dim (4) | lit width per cell; the measure cannot read above 16.7 % (one cell) |
| Grid glow | 0.1–1.9 s | still: seen cells differ from the trace by 1.06 of 255; dark red along the top and the left edge | `trazar_capas.py … GRB 0.1 1.9 15 -1 1.0 "0.09,0.13,0.93,0.86;0.02,0.89,0.99,0.995"` (70.6 % hidden: the whole tile field and the footer) |
| Reveal background | 2.767–6.067 s | moves fast: frames 0.1 s apart differ 15.6 of 255; no repeat confirmed (a dip at a 3.0 s lag, 25.3 against 44–51) | mean abs difference by lag on seen cells |
| Reveal trace | same | 99 frames, 68 × 80 cells (top 66 %), 12 layers leave 1.2 of 255 (none: 19.3; 10: 1.4); 49.3 % hidden | `trazar_capas.py … REV 2.767 3.3 30 12 0.66 "0.17,0.16,0.83,0.66"` |
| Cards stage | recording 10-56-06, 6–11 s | still: frames differ from the mean by 1.19 of 255; indigo at the side edges and the bottom, dark middle and top | `trazar_capas.py … CDB 6.0 5.0 10 0 1.0 "0,0,1,0.125;0.03,0.22,0.96,0.82;0.3,0.165,0.7,0.225;0.15,0.85,0.85,0.93" phone` (76.2 % hidden) |
| Tunnel | recording 10-58-41, 40.0–40.5 s, 30 fps strip | by eye only: long thin streaks pointing at the photo circle's centre, several colours along each, little change frame to frame, fog in the corners | strip of 15 frames |
| Render i against the share video | 68 × 121 cells | reveal, top 14 %, at 2.9, 3.3, 3.8, 4.3, 4.8, 5.3, 5.6, 5.9 s: 6.5, 5.6, 6.8, 6.4, 5.7, 6.1, 5.3, 6.5 of 255 (render g: 56.9–80.2). Grid, top 11 %, at 0.3, 0.8, 1.3, 1.8 s: 2.9, 3.1, 2.8, 3.1 (render g: 56.8–57.1) | mean abs difference, grain and compression included |

Mistakes inside this loop: the first lit-tile measure (difference from the median over time) counted grain as 35–39 lit tiles a frame; the first grid and cards traces carried a ghost of the app's footer and top bar because the hidden rectangles were a line too small (seen on the first test frames, retraced before the render). The first tunnel was too faint against the side-by-side and was strengthened once, by eye.

Files: render `~/Movies/agua-gdl/wrapped/pruebas/plantilla-2026-12-02-i.mp4` (1,455 frames); eleven clips and eleven side-by-sides in `plantilla-2026-12-02-i-por-animacion/` (`herramientas/cortar.sh`); renders g and h moved to `pruebas/anteriores/`. Read on the side-by-sides this loop: grid, reveal, swipe, years. Not re-read this loop: intro, list, collage, crate, pack, flip, final (unchanged code; seen only on a one-frame-a-second sheet of the whole film). `medir.sh` and `mosaico.py` were not rerun on render i.

## Added 2 Dec 2026 (ninth loop, after render i: the crate measured, its background retraced as heights; render j)

What Ricardo asked. The prompt promised images; none came. During the round he sent a still of `lado-06-caja.mp4` («this animation needs a lot of improving to be a 1:1 rendition») and then: «your focus should be in the background gradient animations, i want you to perfect that». So the round did the crate (objects, then background) and measured, without building, the tunnel. Of the prompt's «known to be off» list, items 2–5 were not touched.

| What | Where | Result | How |
|---|---|---|---|
| Crate entrance | recording 10-53-01, 35.1–36.1 s, 60 fps | front cover's distance from rest per frame from 0.1 s: `CR_D` (491.5 px of 402 falling to 0 in 49 frames); the covers behind start 0.12, 0.245, 0.29, 0.32, 0.34 s later (`CR_LAG`; the last three by eye) and rest offset by `CR_PX`, `CR_PY` | `fondos/caja_entrada.py` (the year text tracked as one blob) |
| Crate layout | same, at rest | front cover 19.9–84.7 % of the width, centre 41.9 % down; hint line, headline, sub-line under it | pixel scan |
| Crate texts and change | same, 30 fps | headline from 0.80 s, sub-line 1.87 s, hint 1.97 s; one change at 5.23 s: cover slides left (`CR_SWX`, `CR_SWO`, read off a 30 fps sheet), hint out at +0.07 s, old texts out at +0.33 s over 0.10 s, new in from +0.70 s over 0.23 s | `fondos/caja_textos.py` (text-coloured pixels per band) |
| Crate background, diagnosis | render i against the recording, strips beside the pile | position and time right (best shift 2 px or less, no time offset); edge strength 0.94–0.98 of the recording's on the left strip, 0.68–0.75 on the right; colour difference 10–14 of 255, of which the left strip's was our pile 10 px too far left | scratch scripts `registro.py`, `residuo.py` (not kept), `fondos/nitidez.py` |
| One ramp? | 35.1–41.7 s | through the intro's `WAVE_RAMP`: 4.9–6.5 of 255 at seven moments; refined on the crate's own colours in eight passes: 4.97 mean, 90th percentile 10.1, 99th 26.0, grain included (`fondos/rampa_caja.json`, 101 colours) | `python3 fondos/rampa_refinar.py <recording> plantilla.html <out.json>` (needs nothing beside it; its defaults are the crate's seven moments and three boxes; rerun, it gives `rampa_caja.json` value for value: pass 0 reads 6.19, pass 7 4.97) |
| Height trace | same, 15 fps, 402 × 874, cells every 3 px, rows 104–698 (134 × 199) | the ramp alone leaves 1.9 of 255 on cells never hidden; 16 layers after rounding 4.7 over all 99 frames (3–5 outside the swipe; the 13 swipe frames, 40.17–40.97 s, are interpolated and read up to 24); 52.3 % of cells hidden | `python3 fondos/trazar_caja_alturas.py <recording> <outdir> fondos/rampa_caja.json 16` writes `crh.js` (the `CRH_*` lines of `plantilla.html`) |
| Ours against the recording | frames 681, 702, 732, 760 (1.7, 2.4, 3.4, 4.33 s), columns 0–66 and 352–402, rows 150–500 | colour difference: left 4.9, 4.8, 4.5, 5.3; right 5.9, 3.9, 3.2, 3.0. Edge strength, ours over the recording's: left 1.11, 1.09, 1.09, 1.06; right 1.08, 1.03, 1.04, 1.02. Before (colour trace, pile at 189 px), same strips: colour 13.7, 13.7, 13.9, 12.1 and 8.1, 6.0, 5.5, 5.7; edges 1.03, 1.06, 0.99, 0.94 and 0.78, 0.81, 0.78, 0.78 | `python3 fondos/nitidez.py <recording> <35.1 + t> <frame.png> - <out.png> c960 0,66,150,500 352,402,150,500` (rerun with the kept script on the after frames: the same eight pairs of numbers); test frames, not the encoded film |
| Tunnel | recording 10-58-41 from 35.8 s, px of 402 | 10–12 streaks a frame (the script counts 12–15 with interface noise near the centre), most at angles 235–325°, others near 62–69°, 114°, 190°; a streak's tail moves 20–27 px/s and its head 58–67 px/s, so it lengthens about 40 px/s (303°: 61–178 px from the centre, then 120–356 px 2.67 s later); big ones 12–25 px wide, widening outward, thin ones 4–8; they live longer than 2.7 s; white or cyan core with red, green and blue fringes. Fog hugs the side edges and corners (left edge 147, 53, 56 a fifth down; bottom corners 88–143 red), centre and top middle near ground (26–37). Ours: 13–20 streaks, mostly 4–8 px wide, and a radial lavender fog heaviest along the top and bottom rows (56–107) | `fondos/tunel_rayas.py`; not applied to `bgTunnel` |
| List and collage, render i | `fondos/nitidez.py`, mode f and c890 | list top (rows 108–165) at 1.0, 2.3, 4.0 s: colour 3.5, 3.7, 4.0; edges 1.04, 1.04, 1.01. Collage band under the tiles (rows 556–598): 2.3–2.4, edges 0.90–0.97, a dim band. The collage's side boxes and the list's bottom box caught tiles, buttons and our footer: no number | not a finding of softness in either |

Canvas: `bgCrateH` draws 405 × 720 with a 3.5 px blur (`res`); the other backgrounds are unchanged at 270 × 480 and 3 px. Blur 1.5, 2.5 and 3.5 px gave nearly the same edge strength (left strip 1.11–1.13, 1.07–1.09, 1.06–1.11), so the edge is set by the ramp, not the blur.

Mistakes inside this loop: the first tracker of the cover (blue pixels) followed other blue areas; the first crate rebuild let the covers behind trail 0.12 s each (six covers: too long) and hid the headline; a ramp «grown» from the crate's colours stopped at olive (15.1 of 255) and was dropped for the refined intro ramp; the first height trace hid a fixed box and left a crease beside the pile (rule 21); the first collage and list boxes for `nitidez.py` were chosen without looking and caught objects.

Encodes: the film and `cortar.sh` now carry BT.709 tags (rule 22).


Files: render `~/Movies/agua-gdl/wrapped/pruebas/plantilla-2026-12-02-j.mp4` (1,455 frames, BT.709 tags); eleven clips and eleven side-by-sides in `plantilla-2026-12-02-j-por-animacion/`; render i (`w.mp4` and its folder) moved to `pruebas/anteriores/`. On the encoded film the crate strips read, at 1.7, 3.4 and 4.33 s: colour 5.6, 5.3, 5.7 (left) and 6.7, 4.4, 4.4 (right), edges 1.11, 1.09, 1.06 and 1.08, 1.04, 1.02: about 1 of 255 more than the test frames, the encode's share. One frame per second of the whole film was looked at on a sheet; the side-by-sides of render j were not opened. Not done this loop: `medir.sh`, `mosaico.py`, `comparar.sh`; the tunnel, collage, reveal, list, grid and cards backgrounds are as in render i.

## Added 5 Dec 2026 (wrapped-2026 v4.17: stills beside the clips)

Read off frames pulled with `junto.py` and four frames of clip 11 at 603 px wide; by eye unless a number is given. The pairs of moments are in `experiments/animacion/wrapped-2026/pares-referencia.json`.

| What | Clip, moment | Reading |
|---|---|---|
| Tunnel needles | 11, at 2.73, 3.40, 4.10 and 5.23 s | Pointed at both ends, widest near the outer end. Not white: about half are the accent alone and dim; the rest are red down the middle with blue on one side and green on the other, pink and orange where two meet. This differs from the eighth loop's «white/cyan core», which was not re-measured frame by frame here. |
| Where a needle is born | same four frames, three needles | Inner end 327, 392 and 437 px (of 1080) from the circle's centre with lengths of 169, 310 and 229 px. At 107 px/s of lengthening that puts their birth 212–304 px out: at the circle's rim (radius 281), not at its centre. Positions read from a 603 px frame, so ±10 px. |
| Tunnel fog | same | The accent in all four corners and along both sides at mid-height; the centre stays dark. The clip's green is more saturated than our lime at low alpha (not matched: ours is the accent's own colour). |
| Stat slide over rings | 04, 1.05–4.55 s | Band in the top 35–38 % of the frame; text about 48 % down; a bright lobe bottom right from about 76 % of the height. |
| Stat slide over petals | 05, 0.5–6.5 s | Petals in the top 30 %; a second row from about 70 % down to the bottom edge, as bright as the top one. |
| Pack | 08, 0.4 s | 87.5 % of the width, from 27 to 87 % of the phone frame's height. In 9:16 the same shape takes about 70 % of the height (the template's 1,346 px of 1,920), which is why the template's pack reaches the footer. |
| Collage | 06, 0.55–5.0 s | Title above the mosaic (18 % down), list under it; the whirl shows behind and beside the tiles. Ours has no title above and ten photos (the guion's). |
| Year change | 11, 0.73 s | On the frame the palette cuts the old year's content is still faintly there; 0.83 s is empty; 1.03 s the new content at low opacity. |

Ours on these moves: `experiments/animacion/wrapped-2026/escenas-v417.js` (`bgTunnel2`, `post`, `fit`, the b8 and b12b scenes).

## Added 5 Dec 2026 (wrapped-2026 v4.17, 4K render: how long each traced background lasts)

A slide longer than its background's trace stands still once the trace ends. `herramientas/quieto.mjs` found two such slides in the first film built from a script (SKILL.md, «The 4K render of a portrait film»). Lengths, from the tables in `plantilla.html` and the «Known gaps» list; compare them with each slide's length in `tiempos.json` before the stills:

| Background | Lasts | Past its end | In wrapped-2026 |
|---|---|---|---|
| Collage whirl (`bgWhirl`, scale table `COL_S`) | 5.21 s | holds its last scale | b5c lasts 8.5 s: still for its last 3.2 s until `rinde` |
| Reveal's ovals (`bgReveal`, `REV_*`) | 99 frames, 3.3 s | holds its last frame | b8 after the cut: still for its last 1.2 s until `rinde` |
| Crate (`bgCrateH`) | 99 frames, 6.6 s | holds its last frame | b10 lasts 10 s: the film plays it at 0.66 of its speed |
| Rings' top set (`RINGT`) | 14 grids over 3.6 s | the last grid slides outward (by eye) | no still stretch found |
| Petals (`PETA`, `PETB`) | a 2.8 s loop | repeats | no still stretch found |
| Grid glow (`GRB_M`), cards' stage (`CDB_M`) | stills | | b8's first 0.9 s before the scan and b12b's card holds stand still, as in the template |

The template's own card holds stand still for 0.57–0.97 s: `quieto.mjs` on `plantilla.html` (5 Dec 2026, 1,455 frames) prints six runs, all in the cards scene (frames 840–861, 935–963, 971–992, 1006–1022, 1036–1052, 1066–1082) and none anywhere else. Ours hold 1.1–4.2 s because the cards carry sentences to read. The scan and the shot frames can differ by a frame at a run's end (b12b: 4928–4991 by fingerprint, 4928–4992 in the PNGs).
