# glifos-mayas: glyph-shaped gradients for the wrapped look

**What Ricardo asked for (his words, 5 Dec 2026):** «i wanted the gradient animations with vague curves and shapes inspired by the mayan gliphs». That is: the `wrapped-animation` look's own gradient, the blurred contour bands drifting on the dark grainy ground, with the bands taking soft shapes that recall parts of a carved Maya glyph block. No text, no data, no icons. Ten of them. They are `gradientes.html` and `gradientes.js`, described under «The ten gradient loops».

**What he added on seeing the first stills (5 Dec 2026):** «the reference from /wrapped-animation are far more beautifull and awe inspuring, so please improve the glifos»; «perform 3 loops of getting the preview shots, then comparing with the wrapped animation and try to make them beautifull withouth drifting to afar from the glif inspiration»; and «these animations will be background animations like the /wrapped-animation background gradients like the petals and such, so the glipfs shouldn't be too complex cuz they are supposed to be in the background, top and bottom». So: backgrounds, one simple form at the top and one at the bottom, the middle dark, measured against the reference clips, not against taste.

**What was built first, and rejected (4 Dec 2026):** ten data slides (`film.html`, `kit.js`, `escenas.js`) with invented signs (tinaco, llave, cubeta…), bar-and-dot counts of the cut calendar and on-screen copy. His request was «create some animations using the skill /wrapped-animation but capturing the vibe of the mayan gliph, create 10 animations, be creative and think outside the box, find some common ground»; I read «animations» as story slides. He answered: «you are not understanding me at all this is not what i asked for». Those files stay as a record and a drawing kit; they are not the deliverable. The lesson is in `.claude/rules/vetos.md` (5 Dec 2026): when he names a look's element («the gradient animations»), build that element, and show a stills sheet before building ten of anything.

**Then (5 Dec 2026), on the second model's sheet beside the reference:** «improve the skill and try again». The skill got a section on designing a new background and a measuring tool (`wrapped-animation/SKILL.md`, «Designing a new background»; `herramientas/fondos/retrato.py`), and the loops were rebuilt to the reference's numbers: the third model, below.

**Then (5 Dec 2026), on the third model's videos:** «yes i very much like them, make more with these as inspiration, research this glifs before doing the animations», with five drawings of six signs (CHAN «snake», HAAB' «year», MUYAL «cloud», OOL «heart», tu-pa «earspool», PAKAL «shield»), and, while that was being built, with the wall photo again: «make some variations with more depth like how it was actually carved in stone, i don't want the stone color, just the depth». So: a second set of six loops, one per sign («Research 3», «The second set»), each also as a carved version: the same forms as a relief lit from one side, in the look's colours.

**Then three more messages the same night (5 Dec 2026).** With a photo of a white plaster panel of glyph blocks: «did you see the depth in images like this?». With that photo, a stone wall of glyph blocks and four painted pots: «also create some variants with these colors and materials, i want you to place close attention to the ceramic and pottery colors shape and vibe, study it closely and make some variants taking this in mind, look at the materials closely and try to make these background animations». And with the plaster panel once more: «for this type of variant place close attention to the depth and girth and color and shades». So: the carved versions were recut, and seven more loops made from the photos' own materials («Materials»).

**Then (5 Dec 2026), on the videos of 11–29:** «the new variants are too squared off, check again the images i sent and try to recrceate better», and after it «improve it». So: the blocks of the walls and pots were drawn again from the photos, as clusters of round pebbles, and the squared single signs with them («Rounder»). Thirteen loops were rendered again. Asked «Are the redrawn blocks round enough now?», he answered «Yes, they're good» (5 Dec 2026).

This file is the whole record: what was measured on the wall, what was read online, how the gradients are made, what went wrong and what is not verified. Read it before measuring or searching again. Experiments only: nothing here is for `web/`.

## State

- **The ten gradient loops:** third model (5 Dec 2026), built to the reference's numbers after Ricardo's «improve the skill and try again» on the second. Videos and sheets in `~/Movies/agua-gdl/wrapped/glifos-mayas/gradientes/` (`comparacion-con-referencia.png`, `gradientes-hoja.png`, `numeros.txt`); the second model's are in `anteriores/segundo-modelo/` there. **Ricardo likes them** («yes i very much like them», 5 Dec 2026).
- **The second set (5 Dec 2026):** six loops from the six signs he sent (11–16), their six carved versions (17–22) and seven loops from the photos' materials (23–29: a wall of blocks in the look's colours, in plaster and in stone; four painted pots), in the same folder: `11-chan.mp4` … `29-cuenco-cafe.mp4`, `gradientes-11-16.mp4`, `gradientes-17-29.mp4`. **After the videos of 11–29 were sent, Ricardo said «the new variants are too squared off»** (5 Dec 2026). Thirteen were drawn and rendered again (15, 16, 18, 20–29; «Rounder»), 28 and 29 once more after the hand-over sheet. **On the redrawn loops: «Yes, they're good»** (5 Dec 2026), after the before/after sheets and the photo-beside-still sheet were sent to him and the two rows opened in his player; whether he watched them in motion is not known. Beside the videos: `segunda-hoja.png`, `segunda-comparacion.png`, `segunda-numeros.txt`, `materiales-comparacion.png` (each material's photo beside its still), `antes-y-despues-signos.png` and `antes-y-despues-muros-y-vasijas.png` (each squared loop above its new one), `redondez-numeros.txt`. Earlier renders, in `anteriores/`: `bloques-cuadrados/` (the thirteen squared loops he rejected, the two rows, their sheets and numbers), `vasija-y-cuenco-antes-del-ultimo-repaso/` (28, 29 and the row as first drawn again), `relieve-pasada-2/` (tubes) and `relieve-pasada-3-golpe-fuerte/` (the carved loops with the beat at full strength). The photos are in `~/Movies/agua-gdl/wrapped/glifos-mayas/referencia/materiales/`, the six drawings in `referencia/signos/`.
- **The ten data tests:** rendered on 4 Dec, moved to `~/Movies/agua-gdl/wrapped/glifos-mayas/pruebas-con-datos/`. Rejected. `02-muro.mp4` there predates a later edit to `escenas.js` (the fly-through's start width, 165 → 178).
- **Nothing here is Maya writing.** The gradients only borrow outlines; the data tests' signs are invented, and their bar-and-dot numerals are the real system.

## Files

| File | What it is |
|---|---|
| `gradientes.html` | **The gradients' stage.** `?f=<frame>` draws one frame without grain (240 frames a loop), `?play` loops all 29 with grain, `?play&s=<1–29>` loops one, `?grano` adds the grain to a single frame, `?z=0.4` shrinks the stage. |
| `gradientes.js` | **The loops** (`G`: the ten, then `SEGUNDA`, the six signs and their six carved versions), the ramps (the look's three, plaster's and stone's), the distance helpers, `relieve` (the carved drawing) and `renderAt(t)`. |
| `materiales.js` | Loaded after it; adds loops 23–29: `diseno` (a block's parts, thrown once from seeded dice: main signs as pebbles, affixes as beads, pills and small pebbles), `MARCA` (the marks drawn inside a part), `tira` and `principal` (an affix strip, a main sign), `bloque` (reads a block at a point), `estela` (a wall of them, carved), `pintar` (a pot's wall, painted) and the pots' colours. See «Rounder». |
| `herramientas/probar.cjs` | Draws a frame of every loop outside the browser and fails if one throws; `gradientes.py` runs it before any shot («What went wrong»). |
| `herramientas/gradientes.py` | Stills sheet (`fotos`), stills plus numbers plus a sheet beside the reference (`medir`), or render of the gradients: shoots without grain, lays the grain over in ffmpeg. Each shooter draws its first frame again at the end of its list («What went wrong»). |
| `herramientas/redondez.py` | How round the forms in a picture are: corner radius and fill of every closed form («Rounder»). |
| `herramientas/revisar.py`, `pasos.py`, `tabla.py` | After a render of 11–29: each file's facts, movement and loop closure (`retrato.py mov`) and where the big frame-to-frame steps fall; `tabla.py` writes the numbers table of «Materials» from those files. |
| `herramientas/hojas.py` | The sheet of each material's photo beside its still, and the two sheets of each squared loop above its new one. It takes the photo cells and the squared frames from `anteriores/bloques-cuadrados/` beside the videos. |
| `herramientas/disenos.cjs` | Lists the marks each pot's blocks hold and the wall seeds whose block holds a head: what a change to a mark touches, before rendering. |
| `film.html` | The data tests' stage (rejected set). `?f=<frame>` draws one frame, `?play` loops, `?play&s=<1–10>` loops one test, `?hoja` shows the sign sheet, `?z=0.4` shrinks the stage. A frame that throws prints its error in red on the stage. |
| `kit.js` | The look (palettes, type, grain, backgrounds) and the glyph grammar (parts, signs, numerals, blocks). API below. |
| `escenas.js` | The ten tests and `hoja()`. One `escena(name, seconds, palette, draw)` each. |
| `build.py` | Writes `datos.js` from the repo's data and asserts every figure and line on screen. Run it first. |
| `datos.js` | Written by `build.py`. Don't edit. |
| `herramientas/fotos.py` | Six stills per test, tiled into one strip each. Use before any render. |
| `herramientas/render.py` | Shoots with four Chromes and encodes one mp4 per test plus the whole film. |
| `diseccion/medir.py`, `cajas.txt`, `medidas.txt` | The wall's measurement: script, the 15 hand-set boxes, and the script's output of 4 Dec 2026. |

Outside the repo, in `~/Movies/agua-gdl/wrapped/glifos-mayas/`: the videos; `referencia/` (the photo Ricardo sent as `muro-original.webp`, sha256 `c2b5d863…016aa4`, its groove trace `trazo.png`, the boxes on the photo `cuadricula.png`, 3× crops of the 15 blocks in `bloques/`, and the kit's sign sheet `hoja-de-signos.png`). The photo is not in the repo because its author and licence are unknown.

## Commands

```sh
python3 experiments/animacion/glifos-mayas/herramientas/gradientes.py fotos <scratch dir> [numbers]   # the gradients: one sheet, the loops × two moments
python3 experiments/animacion/glifos-mayas/herramientas/gradientes.py medir <scratch dir> [numbers]   # the round to run after every change: fotos, numeros.txt (retrato.py), comparacion.png beside three reference frames (19 loops: 50 s, 5 Dec 2026)
node experiments/animacion/glifos-mayas/herramientas/probar.cjs [numbers]   # every script of the page run in order and one frame of each loop drawn, outside the browser; gradientes.py runs it before any shot
python3 .claude/skills/wrapped-animation/herramientas/fondos/retrato.py mov <name>=<loop.mp4>@0+8 …   # after a render: movement over the whole loop and whether it closes (SALTA, exit 1)
python3 experiments/animacion/glifos-mayas/herramientas/revisar.py <videos folder> <scratch dir>   # after a render of 11–29: hechos.txt, mov.txt (the line above, for all 19) and pasos.txt (50 s)
python3 experiments/animacion/glifos-mayas/herramientas/tabla.py <medir's numeros.txt> <revisar's mov.txt>   # the numbers table of «Materials», from the files
python3 experiments/animacion/glifos-mayas/herramientas/hojas.py <videos folder> <scratch dir>   # each material's photo beside its still; each squared loop above its new one
python3 experiments/animacion/glifos-mayas/herramientas/redondez.py linea|claro <image> [--caja x0,y0,x1,y1] [--ver 30]   # how round the forms are («Rounder»)
node experiments/animacion/glifos-mayas/herramientas/disenos.cjs experiments/animacion/glifos-mayas   # the marks in each pot's blocks: run before and after changing a mark, to know which loops to render again
# numbers are places in NOMBRES: 1–10 the first ten, 11–16 the six signs, 17–22 their carved versions, 23–25 the walls, 26–29 the pots; none = all
caffeinate -dis python3 experiments/animacion/glifos-mayas/herramientas/gradientes.py render <frames dir> ~/Movies/agua-gdl/wrapped/glifos-mayas/gradientes [numbers]
# the rejected data tests:
python3 experiments/animacion/glifos-mayas/build.py
python3 experiments/animacion/glifos-mayas/herramientas/fotos.py <scratch dir>            # all ten; add numbers for some: … 2 5
python3 experiments/animacion/glifos-mayas/herramientas/fotos.py <scratch dir> 4 --t 3.3 3.4 3.5   # test 4 at these local times
caffeinate -dis python3 experiments/animacion/glifos-mayas/herramientas/render.py <frames dir> ~/Movies/agua-gdl/wrapped/glifos-mayas [numbers]
python3 experiments/animacion/glifos-mayas/diseccion/medir.py <photo> experiments/animacion/glifos-mayas/diseccion/cajas.txt <outdir>
```

The sign sheet needs Chrome directly, because `rodar.mjs` only passes `?f=`:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --window-size=1080,1920 --enable-logging=stderr --virtual-time-budget=3000 --screenshot=<out.png> "file://$PWD/experiments/animacion/glifos-mayas/film.html?hoja"
```

`--enable-logging=stderr` prints the page's console errors (`grep CONSOLE`). The browser pane opens local pages as static snapshots without scripts, so it can't preview this; use stills.

Timeline of the data tests (frames at 30 fps; a change to a test's length moves every later test, and `ESCENAS` in `fotos.py` must be kept equal to `escenas.js`):

| # | Test | Seconds | Frames |
|---|---|---|---|
| 01 | cartucho | 6.0 | 0–179 |
| 02 | muro | 7.0 | 180–389 |
| 03 | cuenta | 6.5 | 390–584 |
| 04 | estela | 7.0 | 585–794 |
| 05 | rueda | 7.6 | 795–1022 |
| 06 | relieve | 7.0 | 1023–1232 |
| 07 | cincel | 7.0 | 1233–1442 |
| 08 | mosaico | 6.5 | 1443–1637 |
| 09 | tanda | 7.5 | 1638–1862 |
| 10 | carta | 8.0 | 1863–2102 |

## The ten gradient loops

Backgrounds in the wrapped look, as its petals, rings and arcs are: one simple form at the bottom of the frame and one at the top, cropped by the edge, the middle left to the ground for whatever a slide sets there. Each loop is 8 s (240 frames at 30 fps, 1080 × 1920) and closes on itself: every term of time in `gradientes.js` is a whole number of turns of `T` (0–1). Loop *n* (1–10) is frames (n−1)·240 … n·240−1 of `gradientes.html`.

### Method (third model)

It is the skill's own model («Matching a background»): **one height per pixel, through a ramp measured from the recordings.** What changed from the second model is what each form is: no longer one plateau with wide contours, but **one simple form repeated as a family, every member climbing the whole ramp to a pale core** (the skill's «Designing a new background», rules 1–7).

- A loop is `f(x, y, T)` returning a height, 0 (ground) to 1. `x` runs −0.5…0.5 and `y` −0.889…0.889, in widths of the frame, y down.
- **Ramps** are copied from `wrapped-animation/plantilla.html`, not invented: `lavender` = `WAVE_RAMP` (the intro: ground, indigo, periwinkle, sky, teal, olive, mint, cream), `lime` = `ARC_A` and `coral` = `ARC_B` (the list's two palettes). `WAVE_RAMP` is dark olive at 0.47–0.66 and pale only above 0.85; the other two are pale above 0.9; `ARC_B` is brown at 0.3–0.4.
- **Profiles:** `lente(d, w, e)` a member seen as a lens: 0 at its edge, 1 at depth `w`, steep at the rim, so the ramp's low colours are thin rims and the core is broad; `halo(d, l)` the dim skirt; `cresta(p)` travelling crests whose trough stays at a quarter of the crest, so bands touch with a thin rim between them; `ecos(d, T, paso, a, b)` crests leaving a form, each band broader than the one before (`pow(d / paso, 0.8)`), three steps a loop, fading out by `b`; `ell` an ellipse (petals, feathers). `sig`, `ridge`, `banda`, `falda`, `domo` are the second model's and mostly unused now.
- **Slant:** `tilt(x, y, cx, cy, rot, sq, pe)` puts a form on a plane seen low and sets `u`, `v` and `q` (towards 0 at the horizon).
- **Shapes** are signed distances (`circ`, `box`, `cap`, joined by `smin` or `min`), after a small wobble of the screen (`warp`).
- **Composition:** `centro(y)` in `renderAt` fades every loop to ground across the middle (full in the outer 22 % of the height, ground from 39 % to 61 %). `espejo` repeats a loop's form upside down in the top half, half a loop out of step; `gira` turns it half a turn.
- **Motion:** a band travels one step every 2.7 s (three a loop; the reference's petals repeat every 2.8 s); the petal wheel turns two petals a loop, the feather fan one; the beat (`golpe`) lifts every height 5.5 % ten times a loop.
- **Drawing:** the field is 344 × 600 cells of 3.5 px, blurred 8 px (11 px in the second model: its edges measured softer than the reference's); the same field blurred wide, shown only in the outer 15 % of the height; the field again at 46 px added as light at 22 % (the glow). Grain goes on in ffmpeg («The screenshot hang»).

| # | Name | Ramp | The glyph part it borrows | The family | Top | What moves |
|---|---|---|---|---|---|---|
| 01 | barras | lavender | The numeral's bars | Blunt-ended bars stacked from the edge, shorter and dimmer towards the middle, each domed from rim to core | The same, upside down | Bars rise from the edge towards the middle and fade |
| 02 | cuentas | coral | The numeral's dots, as beads | A string of beads sweeping up to the right, larger towards the corner, and its scalloped outline again and again | Turned half a turn | Beads move along the string; outlines leave it |
| 03 | voluta | lime | The curl hook | One spiral arm, seen at a slant, cut by the edge | A smaller curl turning against it | The arm unwinds |
| 04 | aros | lavender | The ring-dot (an ear flare) | A dot in the corner and the rings round it, seen at a slant | Turned half a turn | Rings leave the dot |
| 05 | cartucho | coral | The block's rounded square | A rounded square on the edge and its outline again and again | Turned half a turn | Outlines leave it |
| 06 | kin | lime | The four-petalled day sign | A wheel of ten petals, long and short, its centre below the edge | Turned half a turn | The wheel turns two petals a loop |
| 07 | piramide | coral | A stepped platform | Three steps rising from the edge and their stepped outline | The same, upside down | Outlines leave it |
| 08 | petate | lavender | The mat sign | Two sets of cords crossing on a floor, palest where they cross | Turned half a turn | The two sets slide against each other |
| 09 | concha | lime | The shell | A hinge on the edge and scalloped growth lines | Turned half a turn | Lines leave the hinge |
| 10 | plumas | coral | A headdress | A fan of feathers from beyond the corner | Turned half a turn | The fan turns one feather a loop and sways |

The second model's ten were cartucho, cuentas, voluta, aros, barras, lobulos, perfil, red, bloque and muro; lobulos, perfil, bloque and muro were dropped (perfil and bloque were its weakest), red became petate, and kin, piramide, concha and plumas are new.

**To make an eleventh:** read the skill's «Designing a new background» first; add `{ nombre, pal, f }` to `G` and the name to `NOMBRES` in `herramientas/gradientes.py` (same order); run `gradientes.py medir`, look at `comparacion.png` and at the numbers against the reference's table in the skill; fix; then render only that number.

### The second model against the reference: three rounds (5 Dec 2026)

Reference frames: cut from the skill's clips in `~/Movies/agua-gdl/wrapped/referencia/` (`01-marca-intro`, `03-lista-remolino-y-arcos`, `04-fondo-anillos`, `05-fondo-petalos`, `06-collage`, `07-caja`, `11-tunel-anos`) with `ffmpeg -ss <s> -i <clip> -frames:v 1`. Each round's sheet is in `~/Movies/agua-gdl/wrapped/glifos-mayas/gradientes/anteriores/segundo-modelo/rondas/` (`ronda-1.png` … `ronda-3.png`).

What the reference does that the first model did not, read off those frames:

| The reference | The first model (rejected by Ricardo as less beautiful) |
|---|---|
| Most of the frame is ground; colour sits in a lobe at the top and one at the bottom | Stripes filled the whole frame |
| Two to five broad luminous bands, each with thin rims in other colours | Ten equal stripes cycling through six colours |
| Forms seen at a slant, cropped by the frame's edge | Flat icons centred in the frame |
| Soft, with a glow, some bands out of focus | One blur, crisp outlines |
| A measured ramp from ground to a bright core | An invented cyclic palette through a cosine |

- **Before round 1:** rebuilt on the height model with the measured ramps, the slant and the glow. Result: right colours, but drawn icons again (a head, a block, a net, a tiled floor), crossing the middle.
- **Round 1:** every loop recast as one simple form at the bottom and one at the top, `centro` added, blur 7 → 11 px. Result: the composition of the reference. Faults: flat fills (lobes, block), the profile filled the frame with one colour (a sign error: the body was drawn above the line), the net and the wall were hard grids.
- **Round 2:** `domo` so faces are gradients; profile fixed; net cords wider and wavier; wall cushions larger. Faults: the profile zigzagged (lips as two small bumps) and its low bands came out brown; brown haze round the beads and dots (the coral ramp's low end over a wide skirt); net harsh in red and green.
- **Round 3:** profile cut to brow, nose and chin and moved to brighter heights; net and profile swapped ramps (net lavender, profile coral); skirts in coral cut down; bars and wall enlarged; out-of-focus edges added.
- **Where it stands against the reference, by eye on the last sheet:** cartucho, voluta, aros and red are in the reference's family. Still short of it: the reference's forms are larger and more often diagonal or off-centre, where most of these are centred and symmetric; perfil is the weakest and reads as wavy stripes more than as a face; cuentas and barras are the most literal.
- **Rules of thumb that came out of it:** a flat face looks cheap, give every plateau a slope; the coral ramp's low heights are brown, keep skirts short and second outlines above 0.55 there; a grid needs fewer than three cells across to stay a background; judge on a sheet with the grain on.

### The third model: built to the reference's numbers (5 Dec 2026)

Ricardo, on the second model's sheet: «improve the skill and try again». The by-eye rounds had not said what was wrong, so the reference was measured (`retrato.py`, described in the skill) and the second model's videos beside it:

| | bright cores % | crest spacing, % of height | edge | hues of 12 | change in 0.5 s |
|---|---|---|---|---|---|
| Reference (petals, rings, intro waves) | 7–18 | 4.0–6.2 | 3.2–4.0 | 6–9 | 18–27 |
| Second model | 0–6 on eight of ten | 7–20 | 1.3–3.2 | 3–7 | 11–13 on three of five measured |
| Third model | 7–31 | 4.8–9.4 | 1.8–3.3 | 3–8 | 15–26 |

So the second model was flat (no form reached the ramp's pale end), broad and slow. Four passes of stills, each beside reference frames and through `retrato.py`:

1. **Families of thin crests with ground between them:** vivid, but neon tubes on black. The reference's bands touch.
2. **Troughs kept at a quarter of the crest, forms enlarged:** the reference's family. Faults: the bars were still thin tubes, the bead string and the stepped platform covered too much, the feathers were stubs.
3. **Three steps a loop, blur 11 → 8 px, platform cut by the sides, feathers lengthened:** motion and edges in or near the reference's range. Fault seen on the sheet beside the reference: five or more bands of equal width read as a ruled pattern.
4. **Each band broader than the one before; bars domed from rim to core** (they had been one flat colour each: three tries with a capsule and a steeper or slower profile did not fix it, a dome did).

Final numbers per loop: `numeros.txt` beside the videos. Still outside the reference's range: edge strength (1.8–3.3 against 3.2–4.8) and saturation (46–51 against 52–63); kin and concha have crests 9 % of the height apart; aros has more pale core than any reference frame (31 %).

### The second set: six signs, and each of them carved (5 Dec 2026)

Loops 11–22 (`SEGUNDA` in `gradientes.js`). Each sign's geometry is one function (`SIG.<name>`) that leaves its distances in `d1`…`d4`, `e1`, `e2`; the glow version and the carved version are two profiles over the same geometry. What each sign's drawing has is in «Research 3»; what the loop keeps of it:

| # | Name | Ramp | Kept from the sign | Glow version (11–16) | Carved version (17–22) |
|---|---|---|---|---|---|
| 11, 17 | chan | lime | The snake's body, the «curvy m» of its mouth as the body's wave, the scutes | Three coils crossing the frame, a wave running along them, scutes as lighter beads | The coils as raised bodies with a centre groove and scute cuts on the belly side |
| 12, 18 | haab | coral | The inverted-U «second ceiling» and the two vertical bands under it (cross-hatched in the drawing) | An arch on the edge, two bars inside, the arch's outline leaving it | Arch slab, raised rim, two raised bars cut with a hatch, two still outlines standing off the arch |
| 13, 19 | muyal | lavender | The S (drawn lying, as in the «lazy S» form) and the oval of dots round it | The S in an oval, sixteen dots going round, two bands leaving the oval | Oval slab, the S raised with a groove along its spine, the dots as half spheres, one outline |
| 14, 20 | ool | coral | The circle at the top, the lipped u, the two struts | A dot in a cup with out-turned lips on two struts; the dot beats (12 % on the look's beat); the cup's outline leaves it | The sign in its own block: slab with a groove parallel to its edge, cup and struts raised, the dot a half sphere |
| 15, 21 | tuup | lime | pa's net inside a frame (the one sign where the hatching is a net), the thick frames of the drawing, tu's three dots | Two framed nets, the small one above, the nets sliding; three dots | Frames raised, the net's cords raised on a sunk floor, the dots half spheres |
| 16, 22 | pakal | lavender | The squarish outline, a circle in each corner, the inner circle, hatching between | Outline, corner discs, the inner circle and rings leaving it (no hatching: it read as a flat fill) | Slab with raised rim, corner circles as rings with a boss, the inner circle a ring and a dome, the field between cut as a net |

Left out on purpose, because these are backgrounds: the snake's eye and fangs, the year sign's lower «face», the heart's arc inside its circle, the shield's face and hand.

**The carved drawing (`relieve` in `gradientes.js`).** Ricardo: «more depth like how it was actually carved in stone, i don't want the stone color, just the depth».

What follows is the third pass, the one rendered; the two before it are under «Three passes».

- The loop's function returns a **relief height**, not a colour height: a slab at 0.7–0.85 with a rounded shoulder 0.02 of the frame's width (`cojin`), a second level at 1 for a sign's parts, lines cut into a face (`surco`, `rayado` for cross-hatching), and a line parallel to every slab's edge, as every sign on the wall has («Research 1»). 1 is 26 cells tall for these six (`hondo`; `HONDO` = 15 is the default).
- **Its own field:** 580 × 1000 cells of 2 px. At the gradients' 3.5 px a carved edge shows its steps.
- **Colour** is a slow, shallow wash of the loop's ramp, between 0.62 and 0.94 of it, passing twice a loop (once for chan and tuup, which also move themselves), over ground and faces alike: one lobe is nearly one colour, as the plaster panel is one material, and the ground between slabs is that colour at half its brightness (`FONDO`). The lobe fades into the middle by brightness. (Fading along the ramp, as the gradients do, drew red, green and blue stripes across the fade.)
- **Light:** a lamp at the upper left, 53° above the surface, swinging ±29° once a loop. Each cell is multiplied by how its slope faces the lamp (0.34 in full shade, 1 on flat ground), by the **shadow a taller cell throws on it** (a march of 22 steps towards the lamp; up to −60 %), and by a darkening where it lies lower than the mean of its surroundings (channels and cut lines; up to −45 %); slopes that face the lamp more than flat ground does are lifted towards white (up to 27 %).
- **Drawing:** blur 1 px instead of 8, no out-of-focus layer at the edges, glow at 8 % instead of 22 %.
- Nothing ripples: what moves is the sign's own part (scutes, dots, hatching, the beat), the lamp and the wash.

**Three passes.** (1) Blur 3 px, shoulders 0.03–0.04, bands still travelling as low ripples: soft embossed plastic, the ripples mud. (2) Blur 1.6 px, rounded pillows (`lente` across the whole part), colour by height share (floor 15 %, faces all of the wash), lamp 38° up, shadows −70 %: beside the plaster photo it was rounded tubes with the hue changing across each face, long black shadows and half-sphere dots, where the photo has fat forms of one colour whose depth is all shade and lit edge. Never shown. (3) The one above, after «did you see the depth in images like this?»: flat faces, cut lines, one colour a lobe, high lamp, thin shadows. It is still **thin** next to the photo: slabs with hairline cuts. The girth he asked for next went into the walls («Materials»), not into these six; they only got taller (15 → 26 cells) and a wider shoulder (0.013 → 0.02).

### Materials: plaster, stone and painted pots (5 Dec 2026)

Loops 23–29, `materiales.js`. Photos as sent, in `~/Movies/agua-gdl/wrapped/glifos-mayas/referencia/materiales/`: `1-yeso` (white plaster panel of glyph blocks, a stock photo), `2-piedra` (stone wall of glyph blocks), `3-vaso-fondo-negro` (cylinder vase: the same block repeated, the ground between blocks painted dark, red-orange bands), `4-vaso-linea-negra` (sherds of a cylinder vase: white slip, fine black line, columns of dots, ochre base band), `5-vaso-con-rojo` (the same kind, with blocks painted red and an orange base), `6-cuenco-cafe` (flaring bowl: buff slip, loose brown brush). Which pots and sites they are was **not checked**: nothing here names them.

**What the photos were measured for.** Six-colour clustering of a crop of each (numpy k-means, k = 6, 60,000 pixels; the crop leaves out the photo's background), lightest first, with each colour's share:

| Photo | Colours and shares |
|---|---|
| 1 plaster | `#e6ebe9` 31 % · `#d7dbd6` 28 % · `#c5c1b5` 15 % · `#a9a090` 11 % · `#847966` 8 % · `#4d4231` 3 % |
| 2 stone | `#d0bb97` 17 % · `#bca67c` 24 % · `#a48d63` 18 % · `#846f48` 15 % · `#604e2c` 14 % · `#382b13` 10 % |
| 3 vase, dark ground | `#c8a984` 21 % · `#ae8b66` 18 % · `#936d46` 16 % · `#9e501f` 9 % · `#664627` 16 % · `#392716` 17 % |
| 4 vase, black line | `#ede5dc` 15 % · `#d3c9be` 17 % · `#b8ab9e` 16 % · `#9a8875` 14 % · `#685c51` 13 % · `#34312d` 21 % |
| 5 vase with red | `#f1ece6` 15 % · `#d5cec6` 13 % · `#b7b0a7` 22 % · `#8c8175` 20 % · `#605045` 14 % · `#2e251d` 13 % |
| 6 bowl | `#f2ddc2` 21 % · `#d0b292` 10 % · `#aa8b6d` 20 % · `#8f745c` 20 % · `#73553f` 13 % · `#4e3423` 12 % |

Darkest line colours (median of pixels under 22 % brightness): `#2a2927` (4), `#28221a` (5), `#2a1e15` (3), `#352011` (6), `#2c210c` (stone's shadows). The red paint, the orange and ochre bands and the moss were **chosen by eye** from the photos (`#a53a2a`, `#d9772e`, `#c4822f`, `#b4562a`, moss `#565828`): the masks tried for them mixed in shadow and gave duller medians (`#6d3126`, `#93573b`, `#a56c38`, `#9f5a2f`).

**What the photos show, and what was built from it.**

- **The plaster panel:** fat forms. Every outline is a raised band about a tenth of a block wide with a round shoulder; inner lines are round ridges, dots are domes or pills, hatching sits in sunk panels; channels between blocks are about a tenth of a block; one colour everywhere, the depth read from soft warm-beige shade on the lower right of every form and a deep brown only in the creases. (Proportions by eye.)
- **The stone wall:** the same kind of blocks as worn cushions, deeper channels in dark brown shadow, a pitted face, olive growth in the low places and along the top.
- **The pots:** a slipped wall (white, cream or buff, never even: mottled, crackled, sherds of slightly different tone), glyph blocks drawn with a brush in a dark line that is heavier on the outline than inside it, swells and thins with the hand and has flaked off in places; columns of dots between blocks (4, 5); a few blocks in red (5); a band of colour at rim or base (3, 4, 5); on 3 the ground between blocks is painted over; on 6 the brush is loose and runs to washes. A pot's bands curve, and its blocks crowd towards the sides.

**The first blocks, replaced the same day («Rounder»):** one set for both families (`bloque`): the six signs as closed blocks from the parts the glyph guide lists («Research 3»), each with an affix at its left (a tall oval with two strokes, three small blocks stacked, or a bar-and-dots number), since the blocks in the photos are compounds. They are far tidier and more alike than any block in the photos: six signs and three affixes, repeated.

**The walls** (`estela`; 23 in the lavender ramp, 24 plaster, 25 stone): four compounds across, rows hanging from each edge, the wall travelling one pair of compounds a loop. The first blocks' profile (the one in the code now is in «Rounder»): cushion at 0.5 with a shoulder 0.029 wide, a raised rim 0.027 wide round every outline, lines as ridges 0.017 wide (stone 0.02), filled spots as domes; height 1 is 22 cells (stone 26). The material's colour comes from `relieve` with `mat`: the light picks the place on a ramp made of the photo's colours, the ground at 86 % of a face's light. Stone also wears the relief (each height 40 % its neighbourhood's mean), pits it and tints low places and patches towards moss. One exponent on the light for each material brought the shades towards the photo's shares (the still's lit lobe, its top 520 px, assigned to the photo's six colours):

| | photo's shares | the still's |
|---|---|---|
| Plaster | 31 28 15 11 8 3 | 38 19 16 15 11 0 |
| Stone | 17 24 18 15 14 10 | 19 21 20 18 14 9 |

**The pots** (`pintar`; 26 `vaso-linea` from photo 4, 27 `vaso-rojo` from 5, 28 `vaso-fondo-negro` from 3, 29 `cuenco-cafe` from 6). x is an angle on a cylinder 1.2 frames wide, so compounds crowd towards the sides; bands sag 0.1 of the width in the middle; the rim band lies along the frame's top edge and the base band along its bottom. Slip: slow mottling (±5 %), finer mottling, and one crack (a noise contour) whose two sides differ 5.5 % in tone. Brush: outline 1.5 × the line's width, inner lines 0.8 ×, the width swelling 0.7–1.5 × along the hand, a frayed edge, thin paint the wash colour and thick paint the ink colour, up to 25–50 % worn off in patches. Light: a lamp left of centre swaying once a loop, a soft burnish stripe (strongest on 28). The pot turns two compounds a loop (three on 27) and every noise repeats with that turn, so the loop closes.

**Numbers**, all of the second set as it stands after «Rounder» (`gradientes.py medir`, 5 Dec at 08:07: frame 36 and the change to frame 51; `herramientas/revisar.py`: `retrato.py mov` over each encoded loop; the files' own output is `segunda-numeros.txt` beside the videos, and the squared blocks' is in `anteriores/bloques-cuadrados/`). Bold is outside the reference's range. The table is written by `herramientas/tabla.py` from those files, not by hand.

| loop | claro | sat | tonos | borde | ancho | change in 0.5 s, two stills | the same over the encoded loop (median, max) | loop's end against the biggest 0.1 s step |
|---|---|---|---|---|---|---|---|---|
| *reference* | 7–18 | 45–63 | 6–9 | 3.2–4.8 | 4.0–6.2 | 18–27 | 18–27 | |
| 11 chan | 12 | 45 | **10** | **3.04** | **9.4** | 20.5 | 19.9, 21.5 | 6.9 against 7.2: closes |
| 12 haab | 7 | 47 | **3** | **3.19** | 5.4 | 19.5 | 19.2, 22.1 | 6.3 against 6.9: closes |
| 13 muyal | **21** | **43** | **3** | 3.30 | 5.0 | **16.2** | **16.0**, 17.8 | 6.3 against 6.7: closes |
| 14 ool | **6** | 48 | **4** | **3.01** | 5.6 | 20.6 | 20.7, 23.0 | 6.7 against 7.6: closes |
| 15 tuup | 13 | **35** | 6 | 3.27 | 5.6 | **10.5** | **9.8**, 11.7 | 4.8 against 5.4: closes |
| 16 pakal | **23** | **43** | **4** | **2.37** | **8.0** | **6.7** | **6.5**, 8.8 | 4.9 against 5.2: closes |
| 17 chan-relieve | **3** | **42** | 6 | 3.53 | **3.5** | 24.6 | 24.8, 27.2 | 8.7 against 10.1: closes |
| 18 haab-relieve | **0** | **77** | **3** | **1.48** | **3.5** | **17.4** | 20.0, 25.2 | 3.3 against 8.3: closes |
| 19 muyal-relieve | **0** | 49 | **2** | **1.65** | 4.0 | 23.6 | 26.3, 34.3 | 4.3 against 11.3: closes |
| 20 ool-relieve | **0** | **77** | **3** | **1.66** | **3.3** | 18.6 | 22.1, 28.4 | 3.9 against 9.2: closes |
| 21 tuup-relieve | **0** | **42** | 6 | **2.75** | **3.8** | **12.7** | **13.5**, 16.5 | 3.2 against 5.5: closes |
| 22 pakal-relieve | **0** | 49 | **2** | **1.84** | **3.3** | 20.8 | 23.1, 29.7 | 3.7 against 10.0: closes |
| 23 estela-relieve | 8 | **31** | **3** | **5.37** | **3.3** | **33.6** | **35.5**, 44.1 | 19.3 against 21.2: closes |
| 24 estela-yeso | **61** | **7** | **0** | **4.97** | **3.3** | **28.3** | **30.5**, 31.7 | 14.7 against 15.5: closes |
| 25 estela-piedra | 11 | **38** | **1** | **5.36** | **3.3** | **29.5** | **32.7**, 35.7 | 14.3 against 15.6: closes |
| 26 vaso-linea | **29** | **12** | **1** | **5.24** | **3.5** | **28.1** | **27.4**, 28.1 | 9.9 against 10.2: closes |
| 27 vaso-rojo | **30** | **20** | **1** | **5.99** | **3.5** | **35.3** | **33.9**, 34.7 | 17.7 against 18.2: closes |
| 28 vaso-fondo-negro | 15 | **37** | **2** | **4.97** | **3.8** | **30.0** | **28.9**, 29.9 | 11.7 against 11.8: closes |
| 29 cuenco-cafe | **53** | **21** | **2** | **2.96** | 4.0 | **15.3** | **15.5**, 16.3 | 6.3 against 6.4: closes |

Reading it:

- **Glow (11–16):** band width is in range except `chan`'s (9.4) and `pakal`'s (8.0); pale cores run 6–23 % around the range's 7–18; saturation is at or under the floor on four of the six (35–48 against 45–63), four of the six show 3–4 hues against 6–9 (`chan` 10), and edge strength is at or under the floor on four of the six (2.4–3.3 against 3.2–4.8). `tuup` and `pakal` move a third to a half as much as the reference (6.5–10.5 against 18–27); both slowed a little with the redraw (over the loop they read 10.4 and 8.6 before it, 9.8 and 6.5 now).
- **The six signs carved (17–22):** almost no pale cores (0–3 %), and on five of the six edges softer than the reference's (1.5–2.8 against 3.2–4.8; `chan-relieve` 3.5): a carved face is one lit colour with a shoulder, not a stack of bands, so the numbers built for bands say little here and the photo beside the still says more. `tuup-relieve` is the slow one (13.5).
- **The walls and pots (23–29):** colour leaves the ranges on purpose: plaster is 61 % pale with no hue (saturation 7), the cream pots 29–53 % pale (29, 30, 53). Edge strength is over the range on the three walls and the three vases (4.97–5.99 against 3.2–4.8) and under it on the bowl (2.96: a fine, loose line and few forms).
- **Movement:** over the whole loop the three walls and the three vases are over the range (27.4–35.5 levels per half second against 18–27; before the redraw only the walls and `vaso-rojo` were: the new blocks carry more line). The bowl is under it (15.5). A wall travels one pair of compounds a loop (half the frame's width in 8 s) and cannot go slower and still close, short of a longer loop.
- **Every loop closes** (the last column): the step from the last frame back to the first is no bigger than the biggest 0.1 s step inside the loop.
- **The beat** (where the big frame-to-frame steps fall; section 3 of `segunda-numeros.txt`): ten a loop on the glow loops, 4.2–6.9 levels in one frame. On the carved signs (18–22), after `LATR`, no step over 7.0; `chan-relieve`, the walls and the pots have none over 1.8 × the loop's own median step. Before `LATR`, on the three measured (17, 19, 22): 8.3–16.7, a flash of the whole face (section 4 of the squared blocks' file).

### Rounder: the blocks drawn again from the photos (5 Dec 2026)

Ricardo, after watching 11–29: «the new variants are too squared off, check again the images i sent and try to recrceate better», then «improve it». On the loops drawn again as below: «Yes, they're good».

**Which loops changed.** Drawn and rendered again: the glow `tuup` and `pakal` (15, 16), the carved `haab`, `ool`, `tuup` and `pakal` (18, 20, 21, 22), the three walls (23–25) and the four pots (26–29). Untouched, the same files as before: 11–14, 17 and 19. The squared renders are in `anteriores/bloques-cuadrados/` beside the videos, with their sheets and numbers; `antes-y-despues-signos.png` and `antes-y-despues-muros-y-vasijas.png` show each squared loop above its new one.

**How squared, in numbers** (`herramientas/redondez.py`; one picture of each; every line it printed is in `redondez-numeros.txt` beside the videos). rho is a form's corner radius as a share of half its short side (0 a square corner, 1 a full round one); fill is its area over its bounding box (1 a rectangle, 0.785 an ellipse).

| What | forms | rho | fill |
|---|---|---|---|
| His drawings: the outlines of chan, muyal, ool, tu-pa and pakal (`linea`) | 5 | 0.60–0.71 | 0.86–0.90 |
| Photo 3: whole panels (`claro`) | 3 | 0.48–0.53 | 0.83–0.86 |
| First blocks, `vaso-linea` (26; `linea --caja 0,40,1080,600` on frame 36 of the mp4) | 8 | 0.47–0.61, median 0.52; the four in the two middle columns 0.47–0.49 | median 0.91 |
| First blocks, `vaso-rojo` (27; the same) | 7 | 0.45–0.68, median 0.51; the four in the two middle columns 0.45–0.51 | median 0.92 |
| Now, `vaso-linea` (the same crop of grain-free frame 6036) | 8 | 0.48–0.82, median 0.63; the four in the two middle columns 0.48–0.82 | median 0.81 |
| Now, `vaso-rojo` (frame 6276) | 8 | 0.39–0.82, median 0.58; the four in the two middle columns 0.42–0.74 | median 0.84 |
| Now, the dark vase's whole panels (`claro`, frame 6516) | 12 | eleven 0.49–0.57; one 0.98, its light patch cut by a line (fill 0.70) | 0.82–0.93 |
| First blocks: the bowl (`linea`, whole frame 36 of the mp4) | 12 | median 0.85 | median 0.87 |
| Now, the bowl (frame 6756) | 6 | 0.73–1.03, median 0.83 | median 0.74 |

Reading it: counting every form in the crop, the white vases' blocks went from medians of 0.52 and 0.51 to 0.63 and 0.58 (his drawings: 0.60–0.71), and their fill from 0.91–0.92 to 0.81–0.84, a rectangle's towards an oval's. The gain is modest in the middle and wide in the spread: the first blocks' middle columns were all 0.45–0.51, and the same columns now run 0.42–0.82, no two alike, some rounder than his drawings and two forms on each vase (0.39–0.49, fill 0.82–0.91) as square-cornered as the first blocks. (An earlier version of this table set the old middle columns against all of the new forms; the rows above are like for like.) The dark vase's panels are as square as the photo's own (0.49–0.57 against 0.48–0.53): that pot's blocks are near-square panels, and what changed there is what is drawn inside them. The bowl was round by this measure before (0.85) and after (0.83): what was wrong with it was tidy, equal ovals, not corners. What the tool cannot tell apart: the drawings are outlines of single signs and the stills are clusters of parts, so the rows are not like for like; forms towards a pot's sides are narrowed by the cylinder and read rounder; `claro` reads light patches, not outlines. **The walls were not measured** (a relief under side light has no clean outline): they were judged by eye, on `antes-y-despues-muros-y-vasijas.png`.

**What the photos and drawings have that the first blocks lacked.** A block is a cluster of pebbles: a main sign whose corners are rounded over 60–70 % of half its short side and whose sides bow out; affixes that are beads, pills and small pebbles, each with its own outline; no two blocks alike; nothing ruled. The first blocks were six signs in equal rounded squares, each with a straight-sided affix.

**What was built** (`materiales.js`; its comments carry the detail).

- `diseno(seed, est)` throws a block's parts once from seeded dice and keeps them. Kind 0 (the walls and the white vases): an affix strip at one side 72 % of the time (at the left 78 % of those), a strip above (30 %) or below (26 %), and one main sign, or two side by side 60 % of the time when there is no side strip (never the same mark twice). `tira` fills a strip with beads, a pill, two pebbles, or a bar and its dots.
- `principal` makes a main sign: a box with corners rounded over 50–80 % of half its short side, swollen 25–60 % of the way to the oval it holds (`forma`; `b` bends it like a bean), holding one of the marks of `MARCA`, picked from a list that depends on the room inside its rim (a head, a curl, an S and a wave need a wide room; a small room gets a dot or a ring round a dot).
- The hand: every block is turned by up to 1.4°, drawn at 96–100 % of its size, shifted, and bent by a slow noise (`onda`), so no two outlines are alike.
- **Walls** (`estela`): each wall has its own seeds (0, 40, 80). A main sign is a flat plate with a groove cut round it just inside the edge and its marks cut in, or, 42 % of the time, a flat rim (`RIM`, 0.021) round a sunk face whose marks stand up as ridges and domes; an affix is a flat lump with its mark cut into it; the parts of a block touch along thin grooves.
- **White vases** (26, 27): `doble` (a second, finer line inside each main sign, as on photo 4), `halo` (a ring of dots round one block in two on 26, one in three on 27, never two neighbours), `prop` 1.265 and `cabe` 1.02 (wider cells, blocks that nearly touch); on 27 one block in three has a broad red frame and red affixes (`ORLA` 0.24).
- **Dark vase** (28; kind 1): the same head in profile on every panel, as on photo 3: a ringed eye under a heavy lid, a nostril, a long toothed mouth out of the front edge, two ticks and an ear ribbon hanging from the top edge. Three rows instead of two, a band of small wide blocks under the rim (`cenefa`; kind 3), and a finer line (`w` 0.0052 in the first blocks, 0.0046 as first drawn again, 0.0032 now: on the still the 0.0046 lines were 11–13 px on a panel about 250 px wide, where the photo's are about a fiftieth of a panel, estimated on the photo).
- **Bowl** (29; kind 2): one row of loose signs: a column of three ovals of three heights (`tres`), a big round sign with a second line inside its outline, a long sign under a dashed arc (`raya`), a crescent and a drop under some (`S`), a wash in a quarter of the forms (`lavado`), and a finer line (`w` 0.0055 → 0.0036).
- **Single signs** (`gradientes.js`): `guijarro`, a rounded box swollen towards the oval it holds, replaces plain boxes in `tuup`, `pakal` and the neighbours' slabs of `haab-relieve` and `ool-relieve`; `pakal`'s corners are quarter circles cut by the outline.

**Keeping marks from reading as letters, digits, faces or icons.** These are backgrounds, and a mark that reads as a character pulls the eye. Seven looks at stills, each finding what the last one's cure had made:

1. Two tall ovals («00»), three strokes («III»), a curl over a dot («?»).
2. A dot over a crescent (a smiley), two dots and a wave in an oval (a face), two mirrored dashes (a frown), an S stood upright (the letter), a short curl («6»).
3. A crescent beside a dot (a moon and star, or an eye), a cup («U»), a «G», a wave between two dots («÷»), an eye and an ear curl over two bars (a face seen from the front), a rim band of icons.
4. Twin rings round a dot (a pair of eyes), two crescents under a sign (its feet), a pocket («U»), strokes running past the rim, a wave across a red frame.
5. A lobe from the wall with a dot in it (an eye), five dots stretched to a tall room («÷»).
6. None seen on the walls and pots, on small stills. Then, on the full-size sheets: `pakal`'s whole discs and `haab`'s short bars (eyes), and filled corner fields (almond eyes). Loops 16, 18 and 22 were rendered again.
7. On the sheet of each photo beside its still, at full size. The bowl read «08» (a tall oval holding two dashes beside two stacked ovals) and «8», and its two crescents were feet. Cured, its big sign was a face (a pill with a ring in it, centred over two level crescents) and its long sign an eye under lashes (a ring round a dot under the dashed arc), then «%» (three dashes and two dots loose in it), then a yin-yang (a wave with a dot in each hollow). The dark vase read a bold «@J», its lines twice the photo's weight. Loops 28 and 29 were rendered again.

The rules that held:

- A lone stroke in an empty room reads as a character. Run it to the room's wall (`Math.max(line, d + rim)` cuts it there) or split the room into cells.
- A round form holding a dot is an eye. A lobe is hatched and holds nothing.
- Two equal marks side by side are eyes or «00»; one on the other is «8». Never twins.
- A mark keeps its proportions: stretched, five dots become «÷».
- A part touching the one above becomes its feet, and two alike under a sign are feet even when clear of it.
- Rounding a box changes what is inside it: look again.
- Small marks loose in a big sign read as punctuation. A big sign holds cells, or a wave from wall to wall.
- A mark passed at a small size is looked at again at the size a new place uses it.
- The one deliberate exception is the dark vase's head: it is the photo's subject («Not done, not verified»).

**Checks.** `probar.cjs` before every shot. `disenos.cjs` before and after a change to a mark: the last pass touched only the blocks of 28 and 29, and the stills of 26 and 27 stayed byte-identical to their rendered frames. After the last edit to `materiales.js`, 21 stills of loops 23–29 were byte-identical to the frames behind the videos. A last run at 08:23 shot 39 stills of the thirteen redrawn loops from the code as it stands: 38 byte-identical to the rendered frames, the other one level off on 686 pixels because it was the first frame its page drew («What went wrong»), and identical when shot again not first. The two rows' frames equal the loops' by framemd5 (both rows, 08:25). Numbers and loop closure: the table above.

### The first model (kept for the record)

`B = distance × frequency − 2T` through `ramp(.5 − .5·cos(2π·B))`, mixed with the ground by a mask `M`, the look's six-colour palettes, a wobble scaled by `VAGO = 2.2`, a 16 px blur. It drew even contour stripes round a centred shape. Its two sheets were sent to Ricardo; the code was replaced in place and is not in git.

## The screenshot hang (5 Dec 2026)

With the grain on the page, `rodar.mjs` never got a frame of `gradientes.html`: the first run of `gradientes.py fotos` sat more than 5 min with no file.

- **Where it stops** (an instrumented copy of the shooter): `renderAt` returns in 15–23 ms, the two animation frames in 38 ms, and `Page.captureScreenshot` never answers. A plain `chrome --headless=new --screenshot` of the same URL works and prints no console error.
- **Tried without effect:** toggling the canvas' opacity each frame; rebuilding the page on `film.html`'s `.layer` structure; an invisible moving speck; removing or changing the blur; `mix-blend-mode: normal` on the grain; compositing field and grain into one canvas instead of a CSS layer.
- **What worked:** no grain on the page. With the grain hidden the screenshot took 437 ms.
- **Not explained:** `film.html` here carries the same full-size grain as a CSS layer and shoots fine, and it has `image-rendering: pixelated` on it (`film.html:15`), which the skill names as the cure at 4K. The grain layer tried on this page did not have that property, so it is the first thing to test if the grain must go back on the page.
- **What the tools do now:** `?f=` frames carry no grain; `herramientas/gradientes.py` writes the same grain (`rnd(42)`, one grey value per pixel, as `grano.pgm` in the frames folder) and ffmpeg lays it over, on the stills sheet and while encoding: `blend=all_mode=overlay:all_opacity=0.1` with the frame as the first input, which is the skill's fast path (`experiments/animacion/panel-aguagdl/herramientas/rodar-rapido.py`).
- **Rule of thumb:** when a shoot produces no file in the first 30 s, don't wait: hide the grain and try one frame.

## Research 1: the wall

Ricardo sent one photo (1280 × 720) of a wall of carved glyph blocks. The monument was not identified and the text was not read. Everything below is geometry, from `diseccion/medir.py` (output in `diseccion/medidas.txt`) or by eye where it says so.

**Method.** Grayscale; a groove is a pixel darker than its surroundings (`gauss σ 1.2 − gauss σ 14 < −6`), drawn as ink in `trazo.png`. The 15 block boxes were set by hand (`cajas.txt`): column and row profiles of gradient energy and of brightness both failed to find the gaps between blocks, because the mortar is as textured as the carving. Don't retry that; draw the boxes. Inside each box the split is the deepest vertical groove between 20 % and 80 % of the width.

**Measured.**

- **Grid:** 5 full columns × 3 full rows in the photo, more rows cut off above and below and a sixth column at the right edge (by eye).
- **Block:** a rounded square a little wider than tall: mean 240 × 203 px, width/height 1.18 (widths 214–290, heights 190–220). The kit uses 1.16.
- **Even density:** grooves cover 35–40 % of every one of the 15 blocks (38.6 % of the whole photo). No block is lighter than its neighbours.
- **Line directions:** 12 bins of 15°, share of edge weight: horizontal lines (0–15° and 165–180°) 17.3 % and 15.4 %, every other bin 4.9–9.1 % (even would be 8.3 %). So twice the even share of horizontals, which light from above partly explains, and no preferred diagonal: the drawing is curves.
- **Split of the block** (deepest vertical groove, % of the width):

| Split | Blocks (groove at) | Count |
|---|---|---|
| Narrow sign at the left, about a third, and a large main sign | D1 35, E1 36, C2 31, D2 31, E2 30, A3 37, B3 29, C3 29, E3 31 | 9 |
| Two signs of equal weight | A1 52, C1 46, A2 47, B2 42 | 4 |
| Thin strip at the left edge, about a fifth, and one mass | B1 21, D3 20 | 2 |

Columns are A–E left to right, rows 1–3 top to bottom. `muro()` in the kit deals blocks in this 9 : 4 : 2 mix.

**By eye, from the 3× crops** (`referencia/bloques/`):

- **Three kinds of main sign.** A framed sign on a three-lobed foot (B2, E2, A3, B3): the frame the Tzolk'in chart uses for day signs. Profile heads (E1, two in A2, A3, C3, D3), every one facing left. Abstract signs: a netted oval (D1), stacked bars and discs (E1, E3), four-petal discs (E3), nested arcs (C2).
- **Recurring parts.** Double outline (every sign is a raised cushion with a line parallel to its edge); ring-dots alone, in pairs or in rows of three or four; curl hooks closing corners, at least one in every block; a column of beads down the left side (C1, D1); long bars with a centre line, upright (C1, C3, D2) or stacked (E3); net fill once (D1). Many blocks carry a flat strip on top or a row of small feet below.
- **Guesses, not readings:** E2 resembles Ajaw, A3 Lamat, B2 Etz'nab', compared with the Tzolk'in chart at 200 px. Some bars may be numbers; none was read.

## Research 2: what was read online

Search summaries were thin (no diagram, no monument). Open the pages instead.

| Page | What it gave | Opened? |
|---|---|---|
| [Tzolk'in, Wikipedia](https://en.wikipedia.org/wiki/Tzolk%CA%BCin) | The chart of the 20 day signs: each in a rounded cartouche on a three-lobed foot. The source of the kit's `feet()` and of the three guesses above. | yes |
| [Maya numerals, Wikipedia](https://en.wikipedia.org/wiki/Maya_numerals) | Base 20, positional; zero is a shell, one a dot, five a bar; numbers after 19 are written vertically in powers of twenty. So 24 = one dot over four dots. | yes |
| [Maya script, Wikipedia](https://en.wikipedia.org/wiki/Maya_script) | «Maya inscriptions were most often written in columns two glyphs wide, with each successive pair of columns read left to right, top to bottom». Test 07's line. | yes |
| [Palenque glyphs-edit1.jpg, Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Palenque_glyphs-edit1.jpg) | Stucco glyphs at the Palenque site museum: carved thinner and sharper than Ricardo's photo, so not the same piece. | yes |
| [Tokovinine's sign catalog, Mesoweb](https://mesoweb.com/resources/catalog/Tokovinine_Catalog.pdf), [Palace Tablet C12, Mesoweb](https://www.mesoweb.org/palenque/monuments/PT/single/C12.html) | Found by search as places to compare single signs. | no |

Not looked up: head-variant numerals, the Long Count, emblem glyphs, the Maya calendar's month signs. Any of them on screen needs its own source first.

## Research 3: the six signs (5 Dec 2026)

Ricardo sent five drawings (kept as sent in `~/Movies/agua-gdl/wrapped/glifos-mayas/referencia/signos/`; their authors and licences are unknown, so they are not in the repo): CHAN «snake», JAAB' «year» and MUYAL «cloud» in one style, OOL «heart» with tu-p(a) «earspool», and PAKAL «shield» in another. The descriptions below are from the pages of S. Lee's *Classic Maya Glyph Guide* (CMGG, mayaglyphs.org), **opened and read** on 5 Dec 2026; the search summaries were as thin as in «Research 2» and are listed after. Nothing here was checked against Thompson's catalogue or Kettunen and Helmke's handbook, and the T-numbers that came only from search summaries are left out.

| Sign | Reading | What its drawing has, as CMGG lists it | Page |
|---|---|---|---|
| CHAN | snake (also used to write «sky») | A closed-mouth snake head: «Curvy m-mouth with fangs», an eye with a feeler, optionally one or two roundish cross-hatched regions over the top, an optional ring of tiny dots on the forehead. Also an open-mouth variant. | [CHAN 2](https://mayaglyphs.org/CWLhtml/CHAN_2_snakelogo.html) |
| HAAB | the 360-day unit, the Maya «year» | Abstract variant: a boulder outline divided by a horizontal line; top, an inverted U as a second ceiling and «Two non-touching vertical bands from the second ceiling to the floor, optionally cross-hatched»; bottom, a circle in the centre and an arc at each side. Whether it shows a drum is disputed on the page itself (Tokovinine: a drum; Bojkowska: not a drum). | [HAAB](https://mayaglyphs.org/CWLhtml/HAABlogo.html) |
| MUYAL | cloud (alternative reading TOKAL) | «S or mirror-image S», surrounded by an oval of dots. | [MUYAL](https://mayaglyphs.org/CWLhtml/MUYALlogo.html) |
| OHL / OL | heart | The same glyph as WAJ «tamale». Stylized variant: top, a circle with an arc inside; middle, a «Lipped u»; bottom, two vertical struts, optionally curved or cross-hatched. | [OHL](https://mayaglyphs.org/CWLhtml/OHLlogo.html) |
| tu-pa (TUUP) | ear-flare, earspool | Usually spelled with two syllable signs. tu: a long tripartite sign, some variants with three dots in a triangle. pa: a boulder outline whose top half is an inverted U, cross-hatched; the page says this is one of the few signs where the hatching is not a darkened area but a net. The TUUP logogram itself is rare. | [TUUP](https://mayaglyphs.org/CWLhtml/TUUPlogo.html), [pa](https://mayaglyphs.org/CWL2html/pa.html), [tu](https://mayaglyphs.org/CWL2html/tu.html) |
| PAKAL | shield | A squarish outline; «A medium-sized circle at each of the four corners»; an inner circle with a face (often a hand where the mouth would be); cross-hatching between the inner and outer circles. | [PAKAL](https://mayaglyphs.org/CWLhtml/PAKALlogo.html) |

**Cross-hatching** in a carved sign is, as the pa page puts it, the «carved equivalent of a darkened area» in most signs. So the hatched patches in the drawings are what a painter would fill in black; only pa's is a net.

**The carving.** The photo he sent with «how it was actually carved in stone» looks like the wall of «Research 1» again (by eye: same blocks in the same places; the file was not compared). What the carved versions take from it is what was measured or seen there: every sign a raised cushion with a line parallel to its edge, the ground between signs lower and in shadow, light from above. No source on Maya carving technique was read: the one search on it returned nothing on relief profiles.

**Search summaries only, not opened** (leads, not facts): [Maya Decipherment, «The Cloud-Bird Emblem Glyph»](https://mayadecipherment.com/2007/05/06/the-cloud-bird-emblem-glyph/) (the dotted S read as MUYAL by Houston and Stuart); [«Lazy-S», Mesoweb](https://mesoweb.org/pari/publications/RT10/LazyS.pdf) (the lying S as a cloud); [Mathews and Biro's dictionary, *utup*](http://research.famsi.org/mdp/mdp_detail.php?mayaSearch=&englishWordSearch=&spanishWordSearch=&TSearch=&TranSearch=&dateSearch=&letterSearch=U&englishSearch=&spanishSearch=&id=849&rootWord=utup&display=15&rowstart=45) (u-tu-pa, «his/her/its earflare»); [Kettunen and Helmke's handbook, Wayeb](https://www.wayeb.org/wp-content/uploads/2025/11/Kettunen_Helmke_2025_WH_English_20th_ed.pdf) (the likely source of three of the drawings, going by CMGG's «K&H» references; not opened).

## The common ground (as the data tests read it)

For the gradients the common ground is one thing: the doubled outline is a contour band («The ten gradient loops»). The table below is the wider reading the data tests were built on.

The two forms meet in more places than the look suggests. Each row is used by the test named.

| Glyph wall | Wrapped look | Test |
|---|---|---|
| A carving is a height at every point | Backgrounds are one height per pixel through a colour ramp | 06 relieve (the strongest: the bands become the block) |
| The block's outline, doubled | Contour bands and the intro's arcs | 01 cartucho |
| A wall of blocks on a grid | The tile grid, its travelling spotlight and the fly-through | 02 muro |
| Bar-and-dot numerals, base 20, places stacked | The rolling number | 03 cuenta |
| Columns of blocks read in a fixed order | The ruled list and its open row | 04 estela, 07 cincel |
| Calendar wheels and day signs | The year change and the time tunnel | 05 rueda |
| Signs packed tight at even density | The collage | 08 mosaico |
| A block filled or empty; ring-dots as drops | The count that rolls while a grid changes | 09 tanda |
| A block as an object with a front | The card: flip, swipe, sparkles | 10 carta |
| One stone, one colour | One accent per slide | all |
| Beads in a row | The beat every 0.75 s | 01 cartucho |

## The kit (`kit.js`), used only by the data tests

Everything draws on one canvas (`g`), over one of two background canvases, under a static grain. All frames are a function of `t`.

- **Constants and maths:** `FPS, W, H, GROUND, BG, WHITE, FONT, PAL{lavender,coral,lime}{ink,ramp[6]}`, `clamp, prog(t,t0,d), lerp, outC, inC, outQ, inQ, ioC, smooth, hex, mix, rnd(seed), TAU`.
- **Type:** `tx(s, x, y, px, o)`: `s` a string or an array of lines; `o`: `a` opacity, `dy`, `wide` (the heavy voice, bold 800 stretched 1.28), `w` weight, `al` align, `col`, `lh`, `ls`. `ent(t, t0, d = .2, rise = 36)` gives `{a, dy}` for the standard entrance. `etiqueta(t, n, NAME)` draws the test's label on a dark chip. `rueda(v, x, y, px, {n, a, dy, col})` is the rolling counter: a digit moves only while the digits below pass 9 → 0, and a leading zero is not drawn.
- **Backgrounds:** `campo(pal, fn(u, v, i, j) → [band, mask], hi)` colours every pixel of the low canvas (108 × 192, blur 10 px) or, with `hi`, the fine one (270 × 480, blur 2.5 px). `band` goes through a cosine before the ramp, `ramp(.5 − .5·cos(2π·band))`, so the ramp repeats as contour bands; a flat colour needs a chosen value (0.03 gives the ramp's first colour, 0.2 about a third of the way in). `lobulo(t, u, v, cy, cx0, size, cy2, k)` is a drifting lobe of bands (`cy2` mirrors a fainter one at the bottom, `k` is strength); `bandas(pal, t, …)` is `campo` with it. `pulso(t)` is the intro's beat, 0–1.
- **Parts** (all take a context `c` and a style `st = {ink, lw, fill}`; `sty(ink, lw, fillShare)` makes one, `fino(st)` halves the line): `pill` (cushion with its double outline), `ring` (ring-dot), `curl` (hook), `beads`, `bar` (with centre line), `feet` (three-lobed foot), `net`, `linea`.
- **Signs:** `SIGN.<name>(c, X, Y, s, st)` in a unit square; `sign(c, name, x, y, w, h, st)` fits one in a box. Names: `gota, llave, tinaco, cubeta, ola, lluvia, tubo, dia, cara, garrafon, campana, luna, concha, red`. See them with `?hoja`.
- **Numerals:** `numeral(c, v, x, y, w, h, st, zero = true)` draws 0–19 as bars and dots (shell for 0). `v` may be fractional while counting: the next dot grows, five dots turn into a bar, 19 gives way to the shell. `zero = false` leaves an unused place empty.
- **Blocks:** `block(c, sp, x, y, S, st, p = 1)`, width `1.16 × S`, height `S`. `sp = {lay, main, alt, pre, top, feet}`: `lay` 0 narrow sign + large one, 1 two equal signs, 2 thin beaded strip + one mass; `pre` one of `cuentas, rizos, barra, aros, red`; `top` 0, 1 (ring-dots) or 2 (bar with curls); `feet` 0 or 1. `p` from 0 to 1 builds it part by part (frame, sign, prefix, top, foot). `muro(seed, n)` deals `n` blocks in the measured mix. `stamp(sp, S, st)` draws a block once on its own canvas and `put(c, o, cx, cy, widthOut, a)` reuses it: use them for anything drawn more than a few times a frame.
- **Clock:** `escena(name, seconds, palette, draw(t))`; `draw` may return another palette (test 04 does, for its palette cut). `renderAt(t)` finds the scene, clears, draws, shows the background that was used and fades the scene out over its last 0.10 s.

## The ten data tests (rejected)

«Wrapped» timings are the skill's table (`.claude/skills/wrapped-animation/SKILL.md`). Everything else is by eye and nobody has compared it with a reference.

| # | What it tries | Wrapped timings used | By eye |
|---|---|---|---|
| 01 cartucho | The mark intro with a glyph block as the mark and the block's outline as the arcs | Mark grows about its lower right 0.3–0.67 s, blur 40 px at 0.5 s to none at 1.0 s, gone by 3.04 s; headline at 3.03 s rising 100 px in 0.5 s, subline 0.9 s later; beat every 0.75 s from 0.733 s | Six rings 0.23 s apart, their creep and widths |
| 02 muro | Grid scan and fly-through over a 7 × 12 wall | Tile (0,0) swells 0.37–0.53 s; spotlight sizes 16.5 / 14.4 / 8.9 % of the width at ½, 1, 1½ pitches; fly-through 0.70 s, dims over its last 8 frames, one bare frame, rests at 63 % of the width in 0.13 s; number rolls 0.8 s | The spotlight's path and speed; the grid has 84 tiles, not the reference's count |
| 03 cuenta | The rolling number counted twice: digits, and bar-and-dot in two places | Entrances 0.2 s | The count takes 2.0 s (the reference's 0.8 s is too fast to watch dots turn into bars) |
| 04 estela | The ruled list, rows as days | Rows 0.10 s apart; palette and open row change in a single frame (3.4 s); the old open row loses its small line 3 frames before; rules 4–96 % of the width | Row heights (134 and 216 px), seven rows where the reference has five |
| 05 rueda | Year change and tunnel on a week wheel | Old text out in 0.10 s, 0.13 s bare, new text in over 0.33 s; comets point at the hub | A step every 0.85 s, the turn 0.27 s; 16 comets, their speed and length |
| 06 relieve | The bands take a block's relief as their heights, then another's | Entrances | Everything: the block is drawn white with black grooves at 270 × 480, blurred at 1.2, 5 and 13 px (weights .45, .3, .25) and that sum is the height |
| 07 cincel | Blocks carved part by part in reading order | Entrances | One block every 0.62 s, built in 0.6 s; ten chips each |
| 08 mosaico | The collage with signs as tiles | Tiles fade in at 90 % one every 50 ms; big tile 37.5 % of the width tilted 8°; list rows 0.10, 0.25, 0.30, 0.45, 0.52 s after its start; hint 1.1 s after | Tile places and colours; 12 tiles where the reference has 14 |
| 09 tanda | A week as 7 zones × 7 days of blocks that fill, then drain where there is a cut | Entrances | All of it: the level rises 0.7–1.8 s, a day drains every 0.55 s from 2.2 s |
| 10 carta | Card rise, flip, swipe, sparkles | Rise 0.85 s; flip 0.25 s fast first; swipe 0.27 s, accelerating, tilting 10°; sparkles one every 55 ms | Holds between moves; the sparkles are the `dia` sign, not four-point stars |

## Every line on screen and its source

`build.py` asserts the figures; it pins the calendar checked on 3 Nov 2026 on purpose, so it fails when SIAPA changes the days.

| Test | Lines | Source |
|---|---|---|
| all | «PRUEBA NN · NOMBRE», «AGUAGDL.COM» | Labels |
| 01 | «El agua, tallada» · «Diez pruebas con la forma de un glifo maya.» | Title; no claim |
| 02 | «Rotación del SIAPA» · «7 zonas» · «Cada una con sus días de corte.» | `web/zones.json`: zones 1–7, each with `weekdays` |
| 03 | «24» · «días de corte por semana, sumando las 7 zonas.» · «× 20», «× 1» · «Punto = 1 · barra = 5 · concha = 0» | Sum of `weekdays` over the 7 zones = 24; Maya numerals (Wikipedia): 24 = 1 × 20 + 4 |
| 04 | «Zonas con corte, por día» · Lunes…Domingo with 4, 3, 2, 4, 3, 3, 5 · «2 de las 7 zonas» (Miércoles) · «5 de las 7 zonas» (Domingo) | `web/zones.json`, zones per weekday |
| 05 | «La semana de la rotación» · each day with «Zonas con corte: 1, 2, 4 y 5» (Lunes), «2, 4 y 5», «3 y 5», «1, 2, 3 y 5», «1, 3 y 6», «4, 6 y 7», «1, 2, 4, 6 y 7» | `web/zones.json` |
| 06 | «Las bandas del fondo toman la forma del glifo.» · «Una altura por pixel, pasada por una rampa de color.» | Says what the test does |
| 07 | «Se lee por pares de columnas: de izquierda a derecha y de arriba abajo.» | Maya script (Wikipedia), quoted above; the page says «most often», the line does not |
| 08 | «Signos de la rotación» · Tinaco, Cubeta, Llave, Garrafón, Gota · «Signos inventados para esta prueba. No son escritura maya.» | Ours |
| 09 | «Una semana de rotación» · ZONA, LUN…DOM · «24 de 49» · «casillas con corte en una semana: 7 zonas por 7 días.» | `web/zones.json`: 24 of the 7 × 7 zone-days |
| 10 | «Así avisa el bot» · «DOS DÍAS ANTES» «Aviso» · «LA NOCHE ANTES» «Recordatorio» · «Gratis, por Telegram: @AvisoAguaGDLbot» | `api/internal/bot/messages.go` («dos días antes y otra vez la noche antes»; it adds «una vez por tanda cuando los cortes van seguidos», which the cards leave out); `web/index.html` (handle); `web/llms.txt` («avisos gratuitos por Telegram») |

«Días de corte» and «con corte» are the bot's words. No line says «sin agua»: SIAPA says the cuts aren't total and neighbours report otherwise, and these tests take no side. The period's end (31 Mar 2027, `end` in `api/data/rotation.json`) is our assumption, so no test counts days over the whole period.

## What went wrong and how it was fixed

- **The request was misread** (see the top of this file). A stills sheet of two or three of the ten, sent before building the rest, would have cost a few minutes and caught it.
- **The first gradients were too literal, then merely softer:** thin bands, a 9 px blur and a small wobble drew crisp icons; more wobble and blur made them vaguer but no closer to the reference. They were built without opening the reference clips. Fix: «Against the reference».
- **A new look was judged without its reference open.** The clips are indexed in the skill (`referencia.md`, «Source clips»); cut frames from them and put them on the same sheet as the stills before sending anything.
- **Beads popping** in loop 02: a bead that wraps from the bottom to the top must do it off the frame (its range is ±1.2 widths, the frame is ±0.889), or the bands near the edge jump.
- **The screenshot hang**: its own section above.
- **Bands under text.** The first lobes sat on the titles, the labels and the footer, and accent text over bands of the same ramp can't be read. Fix: a top lobe's centre goes above the frame (`cy` −0.02 to −0.04, `size` 0.40–0.44, which reaches about 250 px down), a bottom lobe's below it (`cy` 1.08–1.09, strength 0.6), titles start at 250 px or lower, and the test label sits on a dark chip.
- **A flat glow came out pink.** `campo`'s band value passes through the cosine, so 0.12 landed between the ramp's first two colours. Use 0.03 for the first colour.
- **`rodar.mjs` doesn't report page errors**, so a broken frame would look like a blank one. `film.html` now prints the error on the stage.
- **Two days share an initial** (Martes, Miércoles): the wheel's heads are two letters.
- **Below about 70 px wide a block is texture**, not a readable sign (test 02's dim tiles are 62 px). Fine for a wall; don't put meaning there.
- **Speed.** Canvas `filter: blur()` on full-size strokes (test 01) is the slowest thing here; the rest shoots at several frames a second per Chrome. Render times are in «Renders».
- zsh reads `$h:color` as a modifier: write `${h}:`. This ffmpeg has `drawbox` but no `drawtext`.
- **A loop that throws is shot as a copy of the loop before it** (5 Dec 2026). The page draws every loop on one canvas, so when `estela` threw (a row index of −1 where the field runs past the frame's edge) the shooter saved the last good picture, and `retrato.py` printed the previous loop's numbers three times over. Seen only because three rows of numbers were identical. Fix: `herramientas/probar.cjs` draws a frame of every loop with stub canvases and fails on the first throw; `gradientes.py` runs it before any shot and also checks that `NOMBRES` matches `G`.
- **A patch to this file removed ten sections** (5 Dec 2026): a «replace from A to B» whose B was a heading four sections too far. The file was untracked, so git had no copy. Recovered whole from a backup, then checked line by line (17 old lines not in the new file, all of them the ones meant to be replaced). Before patching this file with a script: copy it to scratch, and compare the list of headings before and after.
- **Three wrong carved passes before the girth** («Three passes»): each was judged against a description of the photo, not against a crop of the photo beside a crop of the still. The crop-beside-crop sheet (`materiales-comparacion.png`) took one ffmpeg call.
- **«A shooter failed» was read wrong twice** (5 Dec 2026). `gradientes.py` sent the shooters' output to nowhere, so when `medir` failed during the render of 17–29 it was put down to two sets of shooters at once. It failed again with nothing else running. The cause: another session had changed the shared `rodar.mjs` that night so that a page error exits 2 («ERRORES»), and this page had one at load: `gradientes.html`'s own script declared `const q` and `gradientes.js` already had `let q` (for `tilt`, since the third model), a SyntaxError that killed the page's script and nothing else. So `?play`, `?f` and `?z` had done nothing for a day; the shots were not touched, because the shooter calls `renderAt` itself and `GRANO` is false unless the page's script sets it (four frames of 17, 24, 26 and 29 byte-identical before and after the fix). Fixed: the page's name is `qs`; `probar.cjs` now runs every script of the page in the page's order, the inline one included (failed on the old page with «Identifier 'q' has already been declared», passes on the new); `gradientes.py` keeps each shooter's output in `rodar-<k>.log` beside the frames and prints its end when one fails (tested on a copy of the kit with a throw only a browser sees: the smoke test passes, the kit stops with the page's error shown).
- **The beat was a colour flash on carved faces** (5 Dec 2026, found after the first render of 17–29). A check that every loop closes listed where the big frame-to-frame steps fall: ten a loop, 0.8 s apart, the loop's end one of them. That is the beat (`golpe`), as designed. But on the glow loops a beat is a step of 4–7 levels, and on the carved ones it was 13–21 (the beat at frame 191 of loops 17, 19, 22 and 23, on the shot frames), with 46–75 % of the lobe changing by over 20 levels in one frame: the beat moves the place on the ramp, a carved face is one colour, so the whole face changed hue at once. With `LATR` (0.35 of the beat on a carved face) the same beat is 6.9–8.4 on the three single signs, 2–10 % of the lobe over 20 levels; on the wall 15.6 and 36 %, of which about 12 is the wall's own travel (its steps without a beat run 12–13); these figures were read from that run's output and not saved to a file. Loops 17–23 were rendered again; the first render is in `gradientes/anteriores/relieve-pasada-3-golpe-fuerte/`. The plaster and stone walls and the pots have no beat (their colour is not on the look's ramp).
- **A loop-end check that compares only with the neighbouring frames calls every beating loop broken**: the beat falls on the loop's end, so the last-to-first step is two to five times the step before it. Compare it with the largest step anywhere in the loop. `retrato.py mov <loop>@0+8` now prints the 0.1 s steps beside «costura» and says `cierra` or `SALTA` (tested: two whole loops close; the same two cut at 7 s and 6.5 s read SALTA, 34 against 20 and 32 against 7).
- `fotos` and `medir` failed on a single loop (ffmpeg's `hstack` refuses one input). Fixed in `gradientes.py`; run on one loop and on two.
- `pkill -f rodar.mjs` was run once (about 01:09) to clear this folder's stopped render. Another session was also shooting with `rodar.mjs` later that night; whether one of its shooters was running at 01:09 is **not known**. Stop a render by its task, not by the shooter's name.
- **Forms were judged on colour numbers only** (5 Dec 2026). The materials' colours and shade shares were measured against the photos; the forms were not, though «Not done» said so in as many words («six tidy signs and three affixes repeated») and the squareness was plain on the crop sheet. Ricardo saw it at once: «too squared off». A form has numbers too: `herramientas/redondez.py` reads corner radius and fill, and the first blocks facing the viewer read 0.45–0.51 where his drawings read 0.60–0.71. Measure the thing he will judge, not only the thing that is easy to measure.
- **«None seen» was declared from small stills** (5 Dec 2026). The sixth look for letters and faces found none on the walls and pots, and the thirteen files were called good. The sheet of each photo beside its still, at full size, then showed the bowl reading «08» with feet and the dark vase a bold «@J» with lines twice the photo's weight. Look at the photo beside the still at full size, and at each mark at the size it is used there, before saying a loop is good.
- **A cure for one misreading made the next** (the bowl, five rounds of stills: «08», a face, an eye under lashes, «%», a yin-yang). What held was the rule, not the patch: small marks loose in a big sign read as punctuation, so a big sign holds cells or a wave from wall to wall («Rounder»).
- **A note beside the videos named the wrong loops** (5 Dec 2026): written from memory, it said 28 and 29 were rendered at 07:37–07:39; the render's own log says that run was 16, 18 and 22. Corrected the same hour. Times and loops come from the logs and the files' own times.
- **The first frame a fresh page draws is not byte-identical to the same frame drawn later** (5 Dec 2026): one level off on 643–686 pixels of 2,073,600 (0.03 %), spread over the whole frame. Found when one still of 39 failed a byte check against its rendered frame: loop 15's frame 36, first in its list. Shot first it gave one file five times; shot after another loop's stills it gave the rendered frame's file; loop 14's still also changed when it came first; and the first four frames of the 07:25 render (3360–3363, each a shooter's first) differ in the same way from the same frames shot later, the fifth does not. Why was **not looked for**. Nobody could see it, but it fails a byte check. `gradientes.py` now has every shooter draw its first frame again at the end of its list (tested: loop 15 alone gives the rendered frame's file). The videos were not rendered again: the first four frames of the first loop of a render run carry it (measured on the 07:25 run only).
- **The roundness table first compared unlike things** (5 Dec 2026): the first blocks' two middle columns against every form of the new ones, which made the redraw look rounder than it measures. Caught on reading the tool's own file whole before repeating its figures. The table in «Rounder» is like for like.

## Not done, not verified

- The gradient loops (third model): on their videos Ricardo said «yes i very much like them» (5 Dec 2026). Against the reference they were measured on one still each (frame 36 of the loop) and on the change between two stills half a second apart, not over the whole loop; edge strength and saturation are still under the reference's (table above). Whether they are beautiful is his call: the numbers only say they are no longer flat, broad or slow. Nobody has watched them behind a slide's text. The glyph likeness is by eye; kin, concha and plumas are close to the reference's own petals and rings, piramide and barras are the most literal.
- The second set (11–29): after its videos were sent Ricardo said «too squared off» (5 Dec 2026); whether he watched them in motion is not known. On the redrawn loops (15, 16, 18, 20–29) he said «Yes, they're good» (5 Dec 2026). Measured like the first ten on one still and one half-second change each, and on the encoded files over the whole loop (table in «Materials»). The signs' likeness is by eye against his five drawings.
- The carved six (17–22) are still thin next to the plaster photo (slabs with cut lines); only the walls (23–25) have the girth he asked for.
- The material loops (23–29) after «Rounder»: colours and shade shares are measured against the photos; the blocks' roundness is measured on the pots, on one still each, and is **by eye on the walls**. The blocks are still far tidier than any in the photos, whose blocks are heads, hands and animals drawn by hand: ours are invented marks in pebbles, and nothing here is Maya writing. The pots' brush is cleaner than any of the four pots'. The red, orange, ochre and moss colours are by eye. Which pots the photos show was not checked.
- Left as they are, for Ricardo to judge: the dark vase's panels are a toothed head in profile, as the photo's are (figurative, where every other mark is kept from reading as a face); the bowl's three-cell sign holds a ring round a dot in its big cell; `ool-relieve`'s cup can read as a bell; the glow loop `haab` (12) still has short bars; two of the eight forms measured on `vaso-linea` and two on `vaso-rojo` still read as square as the first blocks (0.39–0.49). All of these were in the message he answered with «Yes, they're good»; he named none of them.
- Nobody has watched the redrawn loops behind a slide's text. I checked them on stills, sheets and numbers, not in motion; Ricardo had the two rows open in his player before answering, and whether he watched them is not known. The walls and pots are far busier and (the pale ones) far brighter than any reference background; accent text may not sit over them without a dark chip. The walls and the three vases also move more than the reference (27–36 levels per half second against 18–27), and `tuup`, `pakal` and the bowl less (6.5–15.5): a wall must travel a whole pair of compounds in a loop to close, so slower means a longer loop or a wall that stands still under a moving lamp.
- The beat on the carved loops was set by a number (the glow loops' step), not by watching it.
- The browser preview (`gradientes.html?play&s=<n>&z=0.5`) was dead from the third model until 5 Dec (see «What went wrong»). After the fix it was opened in headless Chrome and asked what it had done (loop 24 playing with grain, the stage at half size, a pixel changing between two reads, no page error; the old page: an empty canvas and the SyntaxError). No person has looked at it. Chrome's own `--screenshot` hangs on the playing page, as in «The screenshot hang».
- The ffmpeg grain against the page's own grain was not compared on this page (on the panel film the same blend read 50.6 dB).
- Data tests: nobody has watched the motion against a reference; timings outside the «wrapped» column are guesses.
- The kit's blocks are sparser than the wall's (35–40 % grooves there; ours not measured). More inner detail would get closer: a second ornament inside each cartouche, beads along the top strip.
- Profile heads face left on the wall, and `cara` faces left too, but it is one head; the wall has many.
- No sound. No 16:9 version.
- The tunnel in test 05 is the by-eye one; the skill has measured numbers for it (`referencia.md`, «tunel_rayas») that were not used.
- `ESCENAS` in `herramientas/fotos.py` repeats the scene lengths of `escenas.js` by hand.

## Ideas not built

- Built since (15 Dec 2026), in `../anillo-agua/`: glyph motifs holding water at the frame's edges, after a reference ring of blue dust Ricardo sent, and a study of three more glyph sheets (cartouche, scroll feet, bars and dots, beads, rings, curls). Its README has the measurements.

- Gradients: one of these loops under a real wrapped slide's text; larger, off-centre and diagonal versions, as most of the reference's forms are; a loop driven by the wall's own groove trace (`trazo.png` blurred into a height field) instead of drawn shapes, which needs a photo we may use; a 16:9 set.
- A zone's emblem: one block per zone whose prefix carries the zone's number in bars and dots and whose signs are its cut days.
- A cut date written as a calendar block. It would need the real calendar's rules and a source for each sign; nothing here covers that.
- The relief of test 06 driven by a real carving's trace (`trazo.png`) instead of a drawn block: needs a photo we may use.
- Test 09's grid as a story card for one zone: only its column, seven days tall.

## Renders

- **4 Dec 2026, data tests:** 2,103 frames, four shooters, about 6–7 min with the encodes. Now in `pruebas-con-datos/`.
- **5 Dec 2026, gradients:** stills sheet only (20 frames, about 20 s). A full render was started and stopped at 556 of 2,400 frames when Ricardo asked for something first; it was running at roughly 170 frames a minute with four shooters. Those frames were of the first model and were deleted.
- **5 Dec 2026, gradients, second model:** 2,400 frames, four shooters, then the encodes. Now in `gradientes/anteriores/segundo-modelo/` with its sheets.
- **5 Dec 2026, gradients, third model:** 2,400 frames with four shooters and eleven encodes in 6 min 44 s (00:32:13–00:38:57). `01-barras.mp4` … `10-plumas.mp4` and `gradientes-diez.mp4` in `~/Movies/agua-gdl/wrapped/glifos-mayas/gradientes/`. Checked on the encoded files: each 1080 × 1920, 30 fps, 240 frames, bt709; one frame a second of every loop looked at on a sheet (no blank or broken frame); change per half second over the whole loop 12–26 levels (`retrato.py mov`; plumas the slowest at 11.7, the reference 18–27 and its list 9); change across the seam, a tenth of a second, 5–8 levels, a fifth to a third of the half-second change, as a closed loop should read. Not watched in motion by anyone.
- **5 Dec 2026, the six signs (11–16):** 1,440 frames, four shooters, started 01:01:38; the six files and `gradientes-11-16.mp4` carry 01:04–01:05.
- **5 Dec 2026, carved, walls and pots (17–29):** 3,120 frames, four shooters, fourteen encodes, 01:22:21–01:31:38 (the fine field of 580 × 1000 cells costs about as much per frame as the glow field). Then 17–23 again with the softer beat: 1,680 frames and eight encodes, 01:43:05–01:47:30, and the row `gradientes-17-29.mp4` encoded again from the frames folder (01:48:29). Checked on the encoded files of 11–29: each 1080 × 1920, 30 fps, 240 frames, yuv420p, bt709; the rows 1,440 and 3,120 frames; one frame a second of every loop looked at on sheets (no blank, broken or repeated loop); full-size top lobes of 24, 25, 27 and 28 looked at; movement, loop end and beat as in the table above. Not watched in motion by anyone.
- **5 Dec 2026, the redraw («Rounder»):** 15, 16, 18 and 20–29: 3,120 frames, four shooters, 13 encodes, 07:25:05–07:32:53. Then 16, 18 and 22 again, after the full-size sheets showed eyes in them (720 frames, 3 encodes, 07:37:39–07:39:12), and 28 and 29 again after the hand-over sheet (480 frames, 2 encodes, 08:00:51–08:02:18). The two rows were rebuilt by concat with stream copy (`gradientes-11-16.mp4` 1,440 frames, 48 s; `gradientes-17-29.mp4` 3,120 frames, 104 s), and every frame's framemd5 is the same as in its loop's own file. Checked on the encoded files of 11–29 (`herramientas/revisar.py`, 08:08, and again at 08:25 with the same output): each 1080 × 1920, 30 fps, 240 frames, yuv420p, bt709; every loop closes; movement and beat as in the table of «Materials». Stills from the code as it stands are byte-identical to the frames behind the videos (39 of the thirteen loops at 08:07; 21 of loops 23–29 after the last, comments-only edit to `materiales.js`; 39 again at 08:23, one of them only when it is not the first frame its page draws: «What went wrong»). Looked at: frame 36 of each of the thirteen on the before/after sheets, each material's still beside its photo, one frame a second of 28 and 29 and both their lobes at two moments at full size. Not watched in motion by me; Ricardo's answer is under «State».
