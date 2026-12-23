# reflejos-agua: recreating a light-and-water footer

A study, not a film of ours: three 10 s videos from x.com/putrikarunian/status/2133619347646239157
(«Footer explorations on light & water effects», 2160×3056, 60 fps, 600 frames each) rebuilt as one
WebGL shader and compared with the source frame by frame. Asked for by Ricardo on 17 Dec 2026 and worked
in 15 rounds on 17 and 18 Dec 2026. He called round 14 good enough, then watched it at full size and rejected it:
«the motion of the water is so jiggly, it looks like jello not like water moving». Round 15 rebuilt the water;
he has not graded it. Nothing here is published and nothing goes in `web/`.

The source videos and every plate cut from them stay out of the repo (they are the author's artwork).
Without the plates the page draws nothing. Needs ffmpeg, numpy, node and Chrome.

## What is here

- `film.html` — the shader page. `?v=1|2|3&tex=<plates url>&f=<frame>`; `w=2160` renders at the source's size (default 1080 wide); every number in `PARAMS` can be set from the query. Sizes in the shader are in 1080-px units at any output size.
- `preparar.py <ref dir> <plates dir>` — builds the masks, rock plates and statistics the shader reads (about 3 min).
- `base_momento.py <ref dir> <plates dir> <variant> [frame]` — builds one drawn moment of the water: a frame of the source as drawn, where only the pixels that are light take the flat fill found under them (`HYBRID=1 FAR0=.95`, the setting used). Without a frame it picks the least-lit one and writes `softmo<n>.png` (frames 160, 515 and 26 for videos 1, 2, 3). With a frame and `OUT=mb`, `mc` or `md` it writes the other three moments the shader takes turns with (frames 20, 300, 440; 95, 235, 375; 166, 306, 446). Other env: `VOTE`, `GROW`, `FLICK` (the fill's majority vote and the flicker test), `FARRAW`, `FARWHITE` (earlier far-water options).
- `sin_rayos.py <plates dir> <variant> mb mc md` — away from the least-lit moment, pieces of video 1's and 2's cream rays survive in a moment; this replaces thin cream by the base moment's pixel and keeps round drawn dots. Not run on video 3, where cream is a colour of the drawing.
- `rodar.mjs <film.html> <plates dir> <variant> <out.mp4> [frames] [query]` — one headless Chrome over CDP, frames piped to ffmpeg. 150 frames at 1080 wide take about 20 s; at full size about half a second a frame. Env `RA_TIMEOUT`, `RA_F0`, `RA_STEP`, `RA_DEBUG`.
- Measures, each run on the source and on the render:
  - `comparar.py <ref.mp4> <mine.mp4> <prefix>` — motion, spread over time and mean colour per band (letters, surface, middle, rocks).
  - `luz_vida.py <video> [frames] [x0 x1 y0 y1]` — in one window, the share of lit pixels still lit after 1 to 40 frames and how fast the unlit drawing decorrelates. It separates «the drawing moves» from «the light flickers».
  - `mapa_luz.py <a.mp4> [b.mp4]` — share of lit pixels in a grid of rows and columns: where light is missing.
  - `vaiven.py <video>` — per band and lag, how far the band shifted as a whole and how well it still matches.
  - `medir_rayos.py <video> <median plate> - [F0 F1]` — rays: share, lifetimes, crossings and widths per row, density across the frame.
  - `bloques.py <video> [frames] [y0 y1] [block]` — the measure that tells a swaying sheet from wrinkling water: each block of the water is searched for in a later frame; it prints how much of the picture the best shift brings back and how alike the shifts of neighbouring blocks are.
  - `tonos_tiempo.py <variant> <video>` — share of a stretch of water in each colour of the drawing, and how busy its pattern is.
  - `flujo_fino.py`, `deriva.py`, `polar.py`, `tonos.py` — flow under the waterline, travel of the light on the rocks, rays unrolled about their vanishing point, the drawing's colours.
- Superseded, kept for the record: `limpiar.py`, `base_nitida.py`, `base_plana.py` (earlier base plates), `flujo.py` (first flow measure).

## How the picture is made

1. Water, four drawn moments: frames of the source's water as drawn (outlines, textures, steady white dots), with rays and glow removed. A pixel is light when it is pale and much brighter than its darkest frames within 13 frames, or nearest a known light colour; it takes the flat fill a majority vote finds under it.
2. Motion, in two parts, neither of which bends a neighbourhood as a whole:
   - The moments are shown in turn, as an endless sequence (each return of a moment is offset by up to 12 px sideways and 3 px down, less on the far rows). A slow gradient-noise field lying on the underside of the surface decides when each pixel moves on to the next drawing, so a frame holds one or two whole drawings and the next one opens as patches that grow where they are. The seam is a hard edge that follows the two drawings' strokes. Rates: 2, 1.5 and 1 drawings a second for videos 1, 2, 3.
   - A shimmer: two small displacements of short wavelength (cells of about 17 and 40 px, a few px of travel, vertical half the horizontal), changing 8 and 2.5 times a second, so every edge moves on its own. Video 3's is smaller and slower.
   The warp of rounds 5 to 14 is still in the shader behind `uRank=0`; it draws, and is the jello Ricardo rejected.
3. Light: a column of glow fitted to the source's light map (top-heavy, weaker on the far rows), fine fast flicker, small spots that burn to white, sparkles as diagonal stars. Light lifts the blue fills and leaves cream alone.
4. Video 1's rays: a few thick cream beams and many thin short-lived ones from one vanishing point, all turning the same way.
5. Rocks and sand: four brightness-rank plates blended by a travelling noise of streaks. The torn waterline comes from the share of time the scene covers each pixel.

## What the source measures

- Water under the waterline: the band shifts as a whole by only 2 px in 10 frames (video 3) while its drawing decorrelates; in unlit windows the drawing's correlation after 5, 10 and 20 frames is 0.87, 0.74, 0.57 (video 3), 0.77, 0.60, 0.37 (video 2), 0.62, 0.43, 0.25 (video 1).
- Light: a lit pixel is still lit one frame later in 80 % (video 1), 77 % (video 2) and 87 % (video 3) of cases, and after 10 frames in 42 %, 30 % and 66 %.
- Rays (video 1): the bright ones turn about the vanishing point at +0.03 to +0.09 rad/s and light a pixel for a median of 4 frames; a few pale beams stay put for 50–150 frames.
- Blocks of 24 px in the surface band (rows 0.48–0.62, first 150 frames, `bloques.py`), after 2, 5, 10 and 20 frames. Correlation as the block lies / after its best shift within 16 px: video 1 0.76, 0.50, 0.28, 0.15 / 0.81, 0.63, 0.48, 0.39; video 2 0.74, 0.51, 0.29, 0.13 / 0.78, 0.62, 0.48, 0.40; video 3 0.81, 0.68, 0.48, 0.25 / 0.83, 0.72, 0.58, 0.42. The shifts of two neighbouring blocks differ by 1.2 to 1.5 times the mean shift (0 would be «move together», about 1.4 is «unrelated»). So the water is not one sheet being displaced: neighbours move on their own and a shift brings back little. Round 14's video 2 on the same measure: 0.91, 0.70, 0.43, 0.21 / 0.95, 0.89, 0.82, 0.70, neighbours 0.5 to 0.6. That is the jello, measured.
- The source does not loop: the correlation of the water band between frames 10 apart and more falls and stays flat (about 0.25, 0.4 and 0.5 for videos 1, 2, 3) with no peak of return (measured on 18 Dec with a throwaway script, not kept).
- Light on the rocks, travel at a lag of 8 frames: video 2, left rock +1.06 px per frame to the right, right rock 0.34 upward; video 1, left rock +0.52 to the right; video 3, in place.

## Result, round 15 (source / recreation)

All 600 frames at 1080 wide (`comparar.py`):

| band | v1 motion | v1 mean RGB | v2 motion | v2 mean RGB | v3 motion | v3 mean RGB |
|---|---|---|---|---|---|---|
| letters | 2.01 / 1.47 | 224 243 244 / 224 242 243 | 1.82 / 1.27 | 222 241 243 / 221 241 244 | 0.39 / 0.27 | 249 253 252 / 248 252 252 |
| surface | 5.93 / 4.03 | 96 185 213 / 95 188 213 | 5.30 / 3.25 | 112 173 188 / 112 177 192 | 2.66 / 1.89 | 180 226 234 / 183 228 235 |
| middle | 2.69 / 2.07 | 74 176 226 / 74 176 225 | 1.61 / 1.19 | 101 174 213 / 98 171 213 | 1.04 / 0.56 | 179 225 231 / 176 225 231 |
| rocks | 0.73 / 0.49 | 132 199 232 / 130 195 232 | 1.76 / 1.30 | 170 221 239 / 168 220 239 | 0.54 / 0.33 | 213 238 235 / 209 237 234 |

Blocks of 24 px in the surface band, first 150 frames of the final renders (`bloques.py`; the source's rows are under «What the source measures»). Correlation as the block lies / after its best shift, at 2, 5, 10, 20 frames: video 1 0.82, 0.51, 0.30, 0.19 / 0.83, 0.61, 0.48, 0.43; video 2 0.80, 0.48, 0.29, 0.23 / 0.82, 0.59, 0.48, 0.46; video 3 0.88, 0.65, 0.41, 0.32 / 0.89, 0.69, 0.54, 0.49. Neighbours' shifts differ by 1.3 to 1.7 times the mean shift (source 1.2 to 1.5; round 14 0.5 to 0.6). Share of blocks that moved after 2 and 5 frames: video 1 25, 75 % (source 47, 74 %); video 2 27, 78 % (52, 78 %); video 3 10, 41 % (41, 59 %).

Drawing correlation in unlit windows after 5, 10, 20 frames (`luz_vida.py`, first 120 frames), source / recreation. Under the light: video 1 0.55, 0.38, 0.29 / 0.66, 0.49, 0.36; video 2 0.58, 0.44, 0.29 / 0.65, 0.52, 0.45; video 3 0.71, 0.52, 0.32 / 0.76, 0.61, 0.51. Left of it: video 1 0.62, 0.43, 0.25 / 0.63, 0.45, 0.31; video 2 0.77, 0.60, 0.37 / 0.62, 0.49, 0.45; video 3 0.86, 0.72, 0.51 / 0.74, 0.61, 0.56. Far water (rows 0.60–0.70): video 1 0.60, 0.39, 0.30 / 0.56, 0.37, 0.26; video 2 0.70, 0.55, 0.41 / 0.68, 0.54, 0.49; video 3 0.85, 0.73, 0.55 / 0.82, 0.70, 0.62.

Light and rays were not changed in round 15 and not measured again. Round 14's figures for them: lit pixels still lit after 1, 5, 10 frames, under the letters: video 1 80, 54, 42 % / 89, 70, 59 %; video 2 77, 43, 30 % / 87, 53, 42 %; video 3 87, 75, 66 % / 95, 82, 72 %. Rays, video 1, frames 120–299: crossing the rows at 0.50 to 0.75 of the height 5.1, 4.6, 3.9, 6.4, 7.0, 6.4 / 3.3, 3.0, 5.4, 7.4, 5.9, 4.4; width at the 90th percentile 17, 11, 11, 11, 9, 6 / 18, 16, 13, 9, 6, 5.

## What still differs

- It is not pixel-identical and cannot be: the source's water never repeats and its artwork is not available. Mine reuses four drawn moments of each video, cut from the video itself; a copy closer than that would be the source's own frames played back.
- A change of drawing is a cut along a moving seam. In the source shapes deform without a cut; in close-ups of mine a large shape can open over about ten frames, which the source never does. A seam can also pass through a drawn dot.
- The finest, quickest motion is still short: after 2 frames a quarter of my blocks have moved against half of the source's (a tenth against two fifths in video 3), and mean change between frames is 60 to 70 % of the source's on the surface. Part of that is light, which flickers faster in the source.
- Away from the light, videos 2 and 3 change faster in mine than in the source over 5 to 10 frames (left window, video 3: 0.74, 0.61 against 0.86, 0.72), and slower over 20.
- Video 1's moments are softer than the source and keep faint traces of rays and sparkles.
- Video 1: too few rays near the waterline and too many at mid depth; the thick ones stay wide further down and all have hard edges where the source's are soft. The light on the left rock changes in place where the source's drifts right (not worked on since round 9).
- Video 2: the rock light's speed and streak width were not worked on since round 9 (+1.36 against +1.06 px per frame then).
- Not checked: Ricardo's verdict on round 15; the whole film watched in motion (close-ups of six consecutive frames, space-time slices and the tables above stand in for it); the letters at full size; light, rays and rock light after the water changed; `sin_rayos.py`'s effect on every part of a plate (only the close-up windows were looked at).

## Rounds

1–4 matched band statistics with a jittering warp («the water is just jiggling», Ricardo). 5–9 replaced it with a travelling field, two kinds of rays and travelling rock light. 10–14 were about sharpness and video 3's jiggle: the base went from a time median, to flat fills with a palette snap, to flat fills alone, to the drawn moment with only the light removed; the light was fitted with the light map and the lifetime measure. 15 rebuilt the water's motion after Ricardo rejected round 14 as jello. Tried and dropped on the way, each close on band numbers and wrong in close-ups: per-pixel brightness-rank plates (blobs), held shapes over rank water, a slow and a fast field with outlines drawn along the seams (lines like a lava lamp), shifted copies of one frame (static), and a mosaic of the four moments switched pixel by pixel (no shape left whole in any still). Straight horizontal and vertical seams came from value noise, whose level lines run along its cells, and then from a hash that could differ in the last bit between two cells sharing a lattice point; the field is now gradient noise with a whole-number hash. The lessons are in `.claude/skills/animacion/referencias.md` («Light on water, posterised»).

Finished videos: `~/Movies/agua-gdl/reflejos-agua/` (side by side `comparacion-v<n>.mp4`, a lighter copy, and `recreacion-v<n>.mp4`; earlier rounds in `anteriores/`).
