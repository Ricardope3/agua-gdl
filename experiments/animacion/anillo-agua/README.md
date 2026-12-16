# anillo-agua: a ring of water, and glyph motifs filled with it

**What Ricardo asked for (15 Dec 2026, his words):** «a distinctive brand animation style or sort of identity», «a watery animation», «in the edges, like top, bottom, left and right, just in the background, similarly to the wrapped animation», «inspired by these Mayan glyphs» but «more like the animation I sent today»: «imagine as if the glyphs are alive and are moving. How would they move if they had water animations?», taking «bits and pieces or motifs», one or two per animation, behaving «like a fluid».

The reference is the first video of x.com/mamunrabbe/status/2127401924005941608 («Motion inspo 012», 30 Nov 2026; the maker of the piece is not named in the post). The glyph sheets he sent are three drawings (the twenty day signs lettered a–k′, 35 blue blocks, nine black blocks); their authors and licences are unknown, so neither they nor the video are in the repo.

## State

- `anillo.py`: a replica of the reference ring, third pass. Calm stretches match the reference's numbers; the push-in, the crescent and the drain do not («The replica against the reference»). A study, not a deliverable.
- `glifos.py`: four 8 s loops of glyph motifs holding water at the frame's edges (`cartucho`, `numeral`, `volutas`, `nube`), third pass. On the first pass Ricardo said **«it doesn't look very polished»**, and while the second rendered, **«why doesn't it look more like the original style?»** (both 15 Dec 2026). The third pass answers that («Third pass»). His view of it is not known.
- **He rejected the traced forms** after the third pass (15 Dec 2026): «very well traced lines, and that's not really what I want», «too stiff», «don't trace the lines that way, just allow the particles to move». Asked, he chose: the motif «in the currents», «barely hinted», «corner clouds», «calm drift only». `glifos.py` stays for the record.
- `corrientes.py`: the answer to that, a first test. No outline and no container: particles ride a steady flow of six eddies (two scrolls, their smaller twins, two whirlpools) in two corner clouds, each living one 8 s loop and fading in and out, so the water always travels and the loop closes. A half-size preview (540 × 960) was rendered and sent; frame-to-frame change 1.79 (median), last frame to first 1.84, mean luma 30, lit pixels 27–32 %. That is about three times the reference's calm stretch and twice as much of the frame lit, so it is likely livelier and bigger than «calm drift» wants; five frames were looked at, the video not watched. His view is not known.
- On `corrientes.py`'s preview he said (15 Dec 2026): «I want more fluid dynamics», «like some veins», «they're just circling. They're not flowing», «more waves», the motifs «just a tiny bit more noticeable», and asked for «an interactive HTML page so I can tweak some things, a lot of parameters».
- `laboratorio.html`: that page, published as a private artifact («Agua viva: laboratorio»). In the browser, on the CPU: a 60 × 107 grid fluid (velocity advected, kept divergence-free, eddies fed by vorticity confinement) pushed by currents along the motif paths, by travelling swell and by the pointer; 70,000 particles ride it, are born around the motif paths and carried forward and back by swell and by ripples from each corner, so they bunch on the crests. 33 sliders in four groups, four presets, and a box with the settings as text for him to send back. Checked in headless Chromium at 1300 and 390 px wide: no page errors, 33–35 ms a frame without a GPU; one still of each preset was looked at. Its defaults are my guess; nobody has judged it in motion.
- **His settings (15 Dec 2026)**, sent back from the lab and kept as its preset «Ricardo 15 Dec»: beads and bar in all four corners, 200,000 particles living 1.5 s, speed 3, wide cloud (spread 385) held near its corner (reach 280, pull 30.5), almost no current along the motif (1), swell that pushes (32) but barely lifts (3), no ripples or bright crests, little glow (0.25) and short trails (0.14). `rodar.cjs` filmed them at 1080 × 1920, 300 frames, twice: at the slider's speed (0.1 simulated s a frame) and at half. Mean luma 3.9–4.9 and 2–4 % of pixels lit at 180 × 320: a dim fine mist along the top and bottom. The 1080 render reads about a sixth dimmer than the page at 720 (4.28 against 5.18 on one frame each). Stripes he would have seen in the page came from the pull being read a cell at a time; it is now interpolated, which is the one difference from what he tuned. Not a loop. His view of the renders is not known.
- **Lab, third version (15 Dec 2026)**, at his request: his settings are the page's defaults; one motif at the top and one at the bottom instead of one a corner, each with its own form, size, position and turn (sliders, or drag it while «Show motif paths» is on); a feathers form (five plumes fanning from a bead). 39 sliders and two form pickers. Changed without his asking: «Reach» is now measured from the motif's lines, not from its centre, so the lit water follows a motif when it is resized (with one centred motif and his reach of 280, the old rule would have cut the bar's ends); and water is shared among a motif's lines by their length. Default forms are my pick (beads and bar on top, as he had; feathers below, so he sees them). The older text below describes the first version's corners and counts. Checked headless at 1300 and 390 px: no page errors, each of the five forms drawn, a drag moved the bottom motif, the four presets load. `rodar.cjs` now films these defaults, not the four-corner layout of the two videos he has.
- **His second settings (15 Dec 2026)**, kept as the preset «Ricardo 15 Dec, S»: a lying S at the top edge (size 500, centred 10 px down) and one at the bottom (570, at 1,850), 130,000 particles, slow (speed 0.55), thick (3), no eddies to speak of, no restlessness, spray or current; water born close to the line (spread 55) and lit only within 160 px of it; a long slow swell (1,200 px, height 28, push 32) with bright crests (0.9). Filmed with `rodar.cjs` at 1080 × 1920, 300 frames at 0.55/30 simulated s a frame: change between frames 0.40 (median, at 180 × 320), mean luma 5.6–6.9, 7–9 % of pixels lit. Four frames were looked at: dust in two curls along the top and bottom edges, each S half off the frame. Not a loop; not watched in motion; his view is not known.
- Nothing here is Maya writing: the motifs are outlines only and spell nothing.

## Files and commands

```sh
python3 anillo.py still <outdir> 20 300 733        # stills of the ring
python3 anillo.py video <out.mp4>                  # 1,304 frames, 720 x 900, about 5 min on 4 cores
python3 glifos.py still <outdir> volutas 0 150     # stills of a loop
python3 glifos.py video <out.mp4> volutas          # 240 frames, 1080 x 1920
python3 medir.py <video> [--csv motion.csv]        # the numbers below, for any ring video
```

Needs numpy, scipy and ffmpeg. Every frame is a function of its number alone. Videos go outside the repo.

## The reference, measured

720 × 900, 30 fps, 1,304 frames (43.5 s), one continuous shot. Luma change is the mean absolute change between frames at 180 × 225. «Measured» is from `medir.py` or the scripts run on 15 Dec; «by eye» from frame sheets.

| Beat | Frames | What happens |
|---|---|---|
| Crescent | 0–38 | A hairline circle, about 31 % of the frame's width in radius (by eye), with a soft crescent of haze outside it on the upper right, thick in the middle and a white-hot hairline at both tips, edged red and green (lens fringe). It sways. Mean luma 2.6–4, lit pixels 4 % (measured). |
| Fill | 39–80 | The crescent pours in along the inside of the ring from the left; lit share 3 % → 16 % by frame 72 (measured). A band under the ring first, then the hole in the middle closes. |
| Calm | 80–510 | A disc of blue dust with a dark hole, off-centre and never round, and smoky wisps brightest under the hole and along the lower rim. No rotation: the best angular shift over 10 frames is 0° at five moments, and two frames 10 apart correlate 0.87–0.94 (measured). Change 0.47 a frame (median). Mean luma climbs 10.5 → 20. |
| Push | 510–727 | The camera pushes in to about 2.2× (by eye; the lit half-width goes 0.35 → 0.49 of the frame and clips), the disc sliding right and up. Close up it is grains. Luma to 35. |
| Snap | 728–752 | Back to full view in about 12 frames with the three colours pulled apart, then a small bounce; change up to 10.4 a frame (measured). |
| Calm | 753–1146 | As before, the hole smaller, luma falling 17 → 10. |
| Drain | 1147–1294 | The middle empties to a band, the band runs round to the lower right and becomes the crescent again. Change 1.3–2.0 a frame (measured). The last frame is close to the first with the crescent lower: not a closed loop. |

Colour, inside the disc at frame 300 (measured): luma 10–40 is (17, 22, 51), 40–80 (39, 61, 126), 80–130 (67, 103, 194), 130–190 (101, 156, 237), above 190 (231, 238, 247); the brightest band is 1.6 % of the disc. Hue about 222°. Inside mean luma 45–65, spread 49–55, grain (luma minus its 2 px blur) 18–22. The ground is black (0.5).

White text in a wide display face sits over it from about frame 60 to about 1,280 (by eye); it belongs to the brand the piece was made for and is not copied.

## How the ring is made (`anillo.py`)

- 650,000 particles start spread over a disc 1.45 ring radii wide. Each frame they are displaced by four fields of plane waves: two that swirl (the curl of a potential) and two that gather (its gradient). Where the gradient fields squeeze, particles bunch into bright ribbons, as light does under water.
- A cloud texture read on the swirled positions sets how much each particle shines: dim voids, bright ribbons along the texture's zero lines. The total is held constant.
- A hole is pushed open in the middle, area kept, so the water it displaces rings it. Water pressed past the rim stays under it as a bright band; that band is all there is while the hole is wide, which is the fill and the drain.
- Parked, each particle sits in the crescent; it is blurred 9 px, its tips 1.6 px. Each particle goes from parked to loose along the ring (angle and radius interpolated apart), the far tip first.
- One splat a particle, nearest pixel; density through `1 - exp(-k·d)` into the measured colour ramp. The camera and the colour split are applied after.

## The replica against the reference (third pass, `medir.py`)

| Stretch (s) | Change a frame, ref / ours | Mean luma | Lit share |
|---|---|---|---|
| Crescent 0–1 | 0.88 / 0.38 | 3.3 / 4.4 | 0.04 / 0.07 |
| Fill 2 | 1.32 / 1.02 | 11.9 / 7.5 | 0.14 / 0.08 |
| Calm 3–16 | 0.49 / 0.56 | 15.1 / 10.5 | 0.17 / 0.14 |
| Push 17–23 | 1.13 / 3.02 | 29.0 / 24.7 | 0.34 / 0.40 |
| Snap 24 | 3.50 / 5.18 | 20.2 / 20.4 | 0.26 / 0.35 |
| Calm 25–37 | 0.58 / 0.54 | 13.6 / 11.7 | 0.16 / 0.17 |
| Drain 38–42 | 1.61 / 0.56 | 9.9 / 6.0 | 0.11 / 0.07 |

Inside the disc at five calm frames: mean 34–47 (reference 45–65), spread 37–45 (49–55), grain 20–25 (18–22), two frames 10 apart alike 0.67–0.78 (0.87–0.94), brightest band 0.9–1.5 % (1.3–1.9 %).

What the numbers and the side-by-side sheet say:

- **Close:** the beats and their order, the calm stretches' pace, grain, the share of highlights, the snap's colour split.
- **Too jumpy in the push:** each grain is one pixel, so close up they flicker; the reference's grains are soft blots that hold still. Ours changes 3× as much a frame there.
- **Too still at both ends:** the crescent barely sways and the drain is a thin band, not the reference's thick sloshing arc.
- **Flatter:** the reference's wisps are flame-like and have depth (a lit sphere seen from a little above); ours are caustic lines on a flat disc. Mid-tones are less saturated: (74, 101, 171) against (67, 103, 194).
- **Wisps change faster** than the reference's (alike 0.7 against 0.9) although the frame-to-frame change is the same: more of ours is grain flicker and less is slow drift.

The first pass had the water leaving the rim uncovered and hard caustic lines (the gradient fields too strong); the second was 1.5× too fast and six times too jumpy in the push. Not watched in motion by anyone.

## The glyph sheets, studied

Measured with `../glifos-mayas/herramientas/redondez.py linea` (corner radius ρ as a share of half the short side; fill of the bounding box) and a one-off script (ink share, line directions).

| Sheet | Forms | Median ρ | Median fill | Ink | Lines within 15° of level or upright |
|---|---|---|---|---|---|
| Day signs, a–k′ | 38 closed outlines | 0.56 | 0.888 | 11.3 % | 50.7 % of edge weight |
| Blue blocks, 7 × 5 | 32 | 0.49 | 0.786 | 22.8 % | 44.4 % |
| Black blocks, 3 × 3 | 9 | 0.42 | 0.894 | 20.9 % | 50.0 % |

Even directions would give 33 %; the bins between carry 5–8 % each. By eye:

- **Cartouche.** Every day sign is a rounded square drawn twice, a heavy outline and a thin one inside it, with one sign in the middle.
- **Scroll feet.** Under most day signs, three small curls on a base line, the outer two turned outward.
- **Bars and dots.** Down the left of many blocks, two or three upright bars and a column of dots or rings.
- **Beads.** Rows of small circles along a top or a side; rings of dots around a form.
- **Rings.** A circle inside a circle (m, w, e′, f′), four dots around a centre (k, l).
- **Curls.** Hooks, a lying S, spirals that end in a small round.
- **Hatching** for dark areas; **profile heads**, hands and animals, which these loops leave alone.
- **Line.** The blue and day-sign sheets are drawn by hand, the line swelling and thinning; the black sheet is one even heavy line (median stroke 3 px against 1). Blocks are clusters of unequal round parts, not grids.

Nothing was read as writing and no source on the signs was opened this time; the names on the first sheet are as printed on it.

## How the glyphs hold water (`glifos.py`)

One idea carries over from the ring: **a form is a glass, and the water recedes to its outline and floods back.** Each body is a signed distance field. Particles start inside the bodies, ride the same swirling and gathering fields (here every wave repeats a whole number of times in 8 s, so frame 240 is frame 0), slosh along the outline, and are pressed back under it when they leave. Each body breathes on its own phase: its water may sit only so deep, and what is deeper is pushed out against the outline as a bright band, as in the ring's fill and drain. A faint hairline keeps the form when it is empty.

| Loop | Top and sides | Bottom |
|---|---|---|
| `cartucho` | a day sign's corner, cut by the top right: outer channel, inner field with a round hole | one great scroll on a base bar |
| `numeral` | a bar and three dots down the left edge | a bar and three dots up the right edge |
| `volutas` | three beads cut by the top | two great scrolls with stems, ending in drops |
| `nube` | a ring and a disc with a hole, cut by the top right corner | a lying S and two dots |

Second pass, after «it doesn't look very polished»: 1.8 M particles (finer dust); two soft glows around the water; strokes that thin toward their tips and end in a drop; bars that swell in the middle; the cloud texture read where each particle ends up (the first pass read it before the particles were pressed back, which cut the wisps into shards); smoother normals (the first pass showed ribs across the scrolls, from the spiral's straight segments); a 0.3 % colour fringe; interiors mostly dark with bright ribbons.

**Third pass**, after «why doesn't it look more like the original style?». Why it didn't: the reference is one fat volume of dust with smoky tendrils, soft at the edge and with no drawn outline until it is empty; the second pass was many thin outlined shapes (strokes 60–140 px wide) with a net of thin bright lines inside, a hard bright rim all the time, and nothing of the reference's crescent. Changed: 22 bodies in the four loops instead of 36, about 170–330 px across at their widest; the gathering fields weakened and the cloud texture made broad (tendrils with soft flanks, not a net); the rim half as bright; the hairline shown only while its body is empty; and an emptied body's water now waits outside it as a blurred crescent of haze on one side, as the reference's does.

Checked on the third pass's encoded files (15 Dec): 240 frames each. Every term in the motion repeats in 8 s, and the step from the last frame to the first is about the size of the largest step between neighbours (cartucho 1.34 against 1.63, numeral 0.67 / 1.05, nube 2.07 / 2.15, volutas 1.70 / 1.54; medians 0.57–1.09). Mean luma 10.2–25.4, lit pixels 11–31 %. Two stills a loop were looked at (frames 40 and 150); the videos were not watched.

## Not done, not verified

- Nobody has watched any of this in motion that I know of: what Ricardo was looking at when he said the first pass wasn't polished is not recorded.
- The loops' pace, glow and fringe are choices, not measured against anything. The colour ramp is the reference's.
- No text has been set over a loop. The middle of the frame is empty, but `numeral`'s side columns reach 348 px in from the left edge and 342 px in from the right, well past the wrapped look's 110 px side margins.
- The wrapped look's ground is `#1a1a1a` with grain over everything; these are on black, like the reference.
- The ring's push-in, snap and colour split have no counterpart in the loops; they only breathe.
- The breathing pushes water along the distance field's normals, which meet in a seam down the middle of each stroke; a faint line can show there while a body fills.
- In Python a frame takes about 3 s; a version for the site or for a film page would be WebGL.
- The reference's text, face and brand are not ours to use; only the motion and the look were studied.
