# reflejos-agua: recreating a light-and-water footer

A study, not a film of ours: three 10 s videos from x.com/putrikarunian/status/2133619347646239157
(«Footer explorations on light & water effects», 2160×3056, 60 fps, 600 frames each) rebuilt as one
WebGL shader and compared with the source frame by frame. Asked for by Ricardo on 17 Dec 2026 and worked
in 14 rounds until 18 Dec 2026, when he called it good enough. Nothing here is published and nothing goes in `web/`.

The source videos and every plate cut from them stay out of the repo (they are the author's artwork).
Without the plates the page draws nothing. Needs ffmpeg, numpy, node and Chrome.

## What is here

- `film.html` — the shader page. `?v=1|2|3&tex=<plates url>&f=<frame>`; `w=2160` renders at the source's size (default 1080 wide); every number in `PARAMS` can be set from the query. Sizes in the shader are in 1080-px units at any output size.
- `preparar.py <ref dir> <plates dir>` — builds the masks, rock plates and statistics the shader reads (about 3 min).
- `base_momento.py <ref dir> <plates dir> <variant> [frame]` — builds the water's base plate. With `HYBRID=1 FAR0=.95` (the setting used, frames 160, 515 and 26 for videos 1, 2, 3): one frame of the source as drawn, and only the pixels that are light take the flat fill found under them. Other env: `VOTE`, `GROW`, `FLICK` (the fill's majority vote and the flicker test), `FARRAW`, `FARWHITE` (earlier far-water options).
- `rodar.mjs <film.html> <plates dir> <variant> <out.mp4> [frames] [query]` — one headless Chrome over CDP, frames piped to ffmpeg. 150 frames at 1080 wide take about 20 s; at full size about half a second a frame. Env `RA_TIMEOUT`, `RA_F0`, `RA_STEP`, `RA_DEBUG`.
- Measures, each run on the source and on the render:
  - `comparar.py <ref.mp4> <mine.mp4> <prefix>` — motion, spread over time and mean colour per band (letters, surface, middle, rocks).
  - `luz_vida.py <video> [frames] [x0 x1 y0 y1]` — in one window, the share of lit pixels still lit after 1 to 40 frames and how fast the unlit drawing decorrelates. It separates «the drawing moves» from «the light flickers».
  - `mapa_luz.py <a.mp4> [b.mp4]` — share of lit pixels in a grid of rows and columns: where light is missing.
  - `vaiven.py <video>` — per band and lag, how far the band shifted as a whole and how well it still matches.
  - `medir_rayos.py <video> <median plate> - [F0 F1]` — rays: share, lifetimes, crossings and widths per row, density across the frame.
  - `flujo_fino.py`, `deriva.py`, `polar.py`, `tonos.py` — flow under the waterline, travel of the light on the rocks, rays unrolled about their vanishing point, the drawing's colours.
- Superseded, kept for the record: `limpiar.py`, `base_nitida.py`, `base_plana.py` (earlier base plates), `flujo.py` (first flow measure).

## How the picture is made

1. Base: one moment of the source's water as drawn (outlines, textures, steady white dots), with rays and glow removed. A pixel is light when it is pale and much brighter than its darkest frames within 13 frames, or nearest a known light colour; it takes the flat fill a majority vote finds under it.
2. Warp, inside a water mask: one smooth wave field lying on the underside of the surface in perspective, drifting away from the viewer. Its vertical shift varies slowly sideways, so flat shapes stay flat. The far rows are kept nearly as drawn and get a small quick shimmer of their own. No palette snap and no added outlines: both damaged the drawing.
3. Light: a column of glow fitted to the source's light map (top-heavy, weaker on the far rows), fine fast flicker, small spots that burn to white, sparkles as diagonal stars. Light lifts the blue fills and leaves cream alone.
4. Video 1's rays: a few thick cream beams and many thin short-lived ones from one vanishing point, all turning the same way.
5. Rocks and sand: four brightness-rank plates blended by a travelling noise of streaks. The torn waterline comes from the share of time the scene covers each pixel.

## What the source measures

- Water under the waterline: the band shifts as a whole by only 2 px in 10 frames (video 3) while its drawing decorrelates; in unlit windows the drawing's correlation after 5, 10 and 20 frames is 0.87, 0.74, 0.57 (video 3), 0.77, 0.60, 0.37 (video 2), 0.62, 0.43, 0.25 (video 1).
- Light: a lit pixel is still lit one frame later in 80 % (video 1), 77 % (video 2) and 87 % (video 3) of cases, and after 10 frames in 42 %, 30 % and 66 %.
- Rays (video 1): the bright ones turn about the vanishing point at +0.03 to +0.09 rad/s and light a pixel for a median of 4 frames; a few pale beams stay put for 50–150 frames.
- Light on the rocks, travel at a lag of 8 frames: video 2, left rock +1.06 px per frame to the right, right rock 0.34 upward; video 1, left rock +0.52 to the right; video 3, in place.

## Result, round 14 (source / recreation)

First 150 frames at 1080 wide, measured before the last small speed changes (the full 600-frame table replaces this when the final renders are measured):

| band | v1 motion | v1 mean RGB | v2 motion | v2 mean RGB | v3 motion | v3 mean RGB |
|---|---|---|---|---|---|---|
| letters | 2.10 / 2.02 | 222 239 239 / 226 242 241 | 1.79 / 0.89 | 222 239 240 / 227 242 243 | 0.35 / 0.22 | 245 249 247 / 243 248 248 |
| surface | 5.98 / 5.04 | 96 187 202 / 91 188 205 | 5.25 / 1.99 | 112 179 186 / 111 184 194 | 2.60 / 1.12 | 177 211 218 / 178 213 220 |

Drawing correlation in unlit windows after 5, 10, 20 frames, left of the light: video 1 0.62, 0.43, 0.25 / 0.69, 0.52, 0.36; video 2 0.77, 0.60, 0.37 / 0.89, 0.77, 0.61; video 3 0.87, 0.74, 0.57 / 0.89, 0.78, 0.66. Far water (rows 0.60–0.70): video 1 0.60, 0.39, 0.30 / 0.77, 0.62, 0.51; video 2 0.70, 0.55, 0.41 / 0.96, 0.91, 0.81; video 3 0.84, 0.72, 0.55 / 0.96, 0.91, 0.82.

Lit pixels still lit after 1, 5, 10 frames, under the letters: video 1 80, 54, 42 % / 89, 70, 59 %; video 2 77, 43, 30 % / 87, 53, 42 %; video 3 87, 75, 66 % / 95, 82, 72 %.

Rays, video 1, frames 120–299 (measured before the hybrid base; the ray code did not change after): rays crossing the rows at 0.50 to 0.75 of the height: 5.1, 4.6, 3.9, 6.4, 7.0, 6.4 / 3.3, 3.0, 5.4, 7.4, 5.9, 4.4; width at the 90th percentile on the same rows 17, 11, 11, 11, 9, 6 / 18, 16, 13, 9, 6, 5; mean colour 239 240 230 / 238 243 230.

## What still differs

- It is not pixel-identical and cannot be: the source's motion is chaotic and does not loop, and its artwork is not available, so the base is a frame of the video itself.
- The source's surface is redrawn all the time; mine is one drawing being bent. Where the warp is strong, under the waterline, shapes stretch into swirls the source does not have.
- Mean change between frames is lower than the source's on the surface of videos 2 and 3 (about 40 %). Raising the warp to close it is what made earlier rounds jiggle; the rest is light that flickers faster in the source from one frame to the next.
- The far water is stiller than the source's in all three.
- Video 1: too few rays near the waterline and too many at mid depth; the thick ones stay wide further down and all have hard edges where the source's are soft. The light on the left rock changes in place where the source's drifts right (not worked on since round 9).
- Video 2: the rock light's speed and streak width were not worked on since round 9 (+1.36 against +1.06 px per frame then).
- Not checked: the letters of videos 1 and 2 at full size after the hybrid base; consecutive full-size frames of the final renders; space-time slices and rock-light travel after round 9.

## Rounds

1–4 matched band statistics with a jittering warp («the water is just jiggling», Ricardo). 5–9 replaced it with a travelling field, two kinds of rays and travelling rock light. 10–14 were about sharpness and video 3's jiggle: the base went from a time median, to flat fills with a palette snap, to flat fills alone, to the drawn moment with only the light removed; the light was fitted with the light map and the lifetime measure. The lessons are in `.claude/skills/animacion/referencias.md` («Light on water, posterised»).

Finished videos: `~/Movies/agua-gdl/reflejos-agua/` (side by side `comparacion-v<n>.mp4`, a lighter copy, and `recreacion-v<n>.mp4`; earlier rounds in `anteriores/`).
