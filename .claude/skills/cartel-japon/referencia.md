# cartel-japon: the reference, measured

M = measured with the tools in `herramientas/` on the downloaded files (4 Dec 2026). E = by eye on the image or on a zoomed crop. The files are small web copies (422–1438 px wide, JPEG or PNG), so colours carry compression and whatever the poster's photographer did; treat hex values as ±a few units and grain as a floor.

## Sources

- https://x.com/hamzaalabou/status/2128617128643498084 — six posters the post credits to Koichi Sato, 1980s. Files `sato-01` … `sato-06`.
- https://x.com/luusssso/status/2128121518249152572 — seven posters the post presents as 1980s Japanese graphic design. Files `lusso-01` … `lusso-07`.

Authors, years and titles are the posts' claims or what is printed on each sheet; none was checked against a museum or archive record. Don't publish a credit from this file without checking it. sato-04's head line appears to begin «'95年» (E, 422 px copy): the post's «80s» may not hold for every sheet.

Local copies (not in the repo): `~/Movies/agua-gdl/cartel-japon/referencia/` (the 13 files), `vistas/` (an eight-view sheet per poster, `todos.png`, `notan-todos.png`), `detalle/` (zoom crops), `pruebas/` (template renders; `d-*` is the last round).

## The thirteen

Size, ratio, dark share (pixels with luma < 40) and grain (sd of luma, of 255, on the flattest 96×96 block) are M from `medir_cartel.py`. «Printed» is text read on the sheet (E); «—» means not read, not that nothing is printed.

| File | px | Ratio | Dark | Grain | What it is | Printed |
|---|---|---|---|---|---|---|
| sato-01 | 642×935 | 0.687 | 18 % | 5.6 | halo around a dark core, cyan → violet, vertical white columns top right | 第一回国民文化祭 |
| sato-02 | 453×634 | 0.715 | 10 % | 1.0 | dome of light over a hard horizon, reflected block | IdcN |
| sato-03 | 493×700 | 0.704 | 7 % | 1.5 | magenta flame on ultramarine | Koizumi |
| sato-04 | 422×600 | 0.703 | 0 % | 1.0 | twilight ramp inside a paper frame | — |
| sato-05 | 800×1123 | 0.712 | 0 % | 0.9 | paper, two inks overprinted, calligraphy | — |
| sato-06 | 800×1126 | 0.710 | 20 % | 1.4 | wing over a black/white horizon, counterchanged | — |
| lusso-01 | 900×1280 | 0.703 | 43 % | 5.3 | diagonal spectrum beams, colour blocks, information grid | Inter Design '85 Kyushu |
| lusso-02 | 911×1280 | 0.712 | 0 % | 1.7 | cobalt ground, one soft yellow arc | JAGDA 1986 |
| lusso-03 | 935×1280 | 0.730 | 32 % | 3.7 | chrome arcs | Osaka 1983 |
| lusso-04 | 930×1311 | 0.709 | 53 % | 0.1 | Earth inside a white ring on black | Hiroshima Appeals 1989 |
| lusso-05 | 1438×2048 | 0.702 | 57 % | 1.3 | isometric stippled bar letters, white spray at the foot | The 14th Summer Jazz Festival |
| lusso-06 | 898×1269 | 0.708 | 5 % | 1.1 | concentric keylined rings | Communication & Print |
| lusso-07 | 892×1260 | 0.708 | 4 % | 0.9 | spectrum panel on paper, giant letters across its edge | The Modern Poster, The Museum of Modern Art, New York, June 6 – September 6, 1988 |

## Ramps and inks (M)

Positions are fractions of the sheet's width (W) or height (H). Sampled with `perfil.py`.

**sato-01, halo** — from the centre downward, distance in W: 0 core (dark) · .096 #76839c · .144 #f7f7f7 · .192 #dfeeee · .24 #abd8e5 · .288 #90c9dd · .336 #7ec2da · .384 #66b5db · .432 #59a6d7 · .48 #6d8bc3 · .528 #5b5e97 · .576 #363668 · .624 #262542. The halo is wider than tall: horizontally it is still #8486b1 at .5 W.

**lusso-04, ring** — centre to left, 20 stops: blue disc #3996d2 … #0064b2, then #2ba0da #bcd3ed #e1e9f5 #d4dcec #253c64 #020516. The falloff is banded (steps), not smooth.

**lusso-07, panel** — panel x 9.2–90.8 %, y 6.5–86.8 %; paper #f1ece7. Ramp at x = .30, y .07 → .87: #271874 #261b79 #202c89 #1d479d #296dac #5495ae #8ec79a #cae688 #eaed81 #f9e67b #fdc278 #fd8f6b #fd605e #fe4550 #fe2f4d #fe2253.

**sato-02, dome** — centre column top → bottom, 21 stops: #0c2c22 #042a22 #03342a #1c4e42 #38614f #4a6d5d #5e796a #778b79 #909d7e #b5b58d #d1cd94 #e3dca4 #dfe0ba #e0e0b3 #e1d894 #decdac #daa19e #9a7996 #485469 #132b25 #16271e. Column at x = .08: dark teal rising to #7f7a60 at y = .647, then #1b291e. Horizon ≈ .685 H.

**sato-04, twilight** — y .08 → .93: #563f44 #64484a #704e4e #7f5a54 #92635a #a47163 #b37c66 #c08d6a #c6956f #ca9f75 #cea778 #cda36c #c48e5c #b66f47 #834d38.

**lusso-02, arc** — ground #2447a7 (top #1d41a1, bottom #0d2c92); ink #d69b17; edge softness ≈ .025 W; thickness ≈ .095 W; the arc belongs to a circle of radius ≈ 1.24 W.

**lusso-01, beams** — ≈ 60° from the horizontal; sequence blue #0554bb / pink #d088a2–#df95a6 / white #f3f5f7; the outer beams maroon #652744.

**lusso-06, rings** — yellow #f9b407, green #009c44, blue #0575bb, deep blue #035caa, magenta #e81487, red #e83013; each ≈ .0185 W wide with a black keyline.

**lusso-05, bars** — red ≈ #d03030–#e23b28, green #107030, a yellow (not sampled); black stipple on every face; white spray over the bottom ~30 %; top band 0–15 % H with green hairlines.

**Grounds and papers** — near-blacks #0b0c0c–#1b1a18; papers #f1ece7 (lusso-07), #dcd4c5 (sato-04's frame).

## Type (E, % of the sheet's height)

| Poster | Title | Secondary | Small | Placement |
|---|---|---|---|---|
| sato-01 | 4.7 (glyph) | 5.5 | 1.0 | vertical columns hanging from the top right |
| lusso-02 | 4.8 (date) | 2.0 | 0.7 | flush left at 4.2 % W, tick marks 5.5 % × 0.9 % W |
| lusso-03 | 4.8 | — | — | band in the top 17 % |
| lusso-04 | — | 1.8 (italic, at y 2.6 %) | — | one centred line at the head |
| lusso-05 | 7.3 | 2.2–2.5 | 0.9 | top band between hairlines, columns to its right |
| lusso-07 | ≈ 12 (cap height, giant letters) | 2.0 (caption) | — | letters on a grid across the panel; caption centred at the foot |

## Render grain against the reference (M)

Last round (`pruebas/d-*.png`), each render scaled to its reference's width before measuring:

| Receta | Render | Reference |
|---|---|---|
| halo | 3.8 | 5.6 (sato-01) |
| horizonte | 1.2 | 1.0 (sato-02) |
| haces | 5.0 | 5.3 (lusso-01) |
| arco | 1.6 | 1.7 (lusso-02) |
| espectro | 1.2 | 0.9 (lusso-07) |
| ondas | 1.1 | 1.1 (lusso-06) |
| papel | 1.2 | 1.0 (sato-04) |
| moteado | 1.4 | 1.3 (lusso-05) |

## Commands

```sh
cd .claude/skills/cartel-japon
python3 -I herramientas/medir_cartel.py <image>…                 # size, ratio, ramps, inks, dark share, grain
python3 -I herramientas/perfil.py <image> .5,.5 .5,.95 12        # 12 colours from the centre down
herramientas/vistas.sh <image> <out.png>                         # eight views in one sheet
python3 -I herramientas/hoja.py <out.png> - <image>…             # contact sheet; a filter instead of "-" applies to every cell
python3 -I herramientas/armar.py                                 # plantilla.src.html → plantilla.html
herramientas/tirar.sh halo historia ~/Movies/agua-gdl/cartel-japon/pruebas/x.png "grano=3"
```

## Not measured

The yellow of lusso-05; any ramp of sato-03, sato-05, sato-06 and lusso-03 beyond the centre column and mid row that `medir_cartel.py` prints; the typefaces (none identified); line spacing and tracking; real print sizes.

## Comparison log

How each round of renders read against the reference, so nobody measures this twice. Tools: `herramientas/par.sh` (same-height pair, or an enlarged crop of the same box in both), `herramientas/comparar.py` (numbers below). `comparar.py` scales both to 360×509: luma percentiles p2/p25/p50/p75/p98, «croma» = mean of max−min of RGB, «vivo» = share of pixels with croma > 110, «oscuro» = share with luma < 40, «borde» = mean luma gradient after a 3×3 box, «celdas» = mean difference of 36×51 cell means, of 255. Type differs by design, so «celdas» never reaches 0; read it with a box that leaves the type out. Pairs and crops of every round are in `~/Movies/agua-gdl/cartel-japon/ciclos/<n>/`.

### Round d (4 Dec 2026): what Ricardo called «pretty ugly still»

Built by eye from 1-D ramps and checked on contact sheets only. Whole-sheet numbers (ours / reference):

| Receta | croma | vivo % | oscuro % | borde | celdas | Read on the enlarged crops (E) |
|---|---|---|---|---|---|---|
| halo | 57.9 / 50.2 | 12.9 / 9.2 | 18.1 / 24.4 | 1.48 / 2.93 (0.51×) | 25.3 | Ramp already matches in four directions (below). Wrong: the core is our logo with an even indigo bevel all round and reads as clip art (the reference's core is a lens with one razor edge, lower right, and the opposite side dissolving into violet haze); title set as one long thin line of rotated Latin over 50 % of the height (reference: three short heavy columns in the top 24 %, a larger translucent secondary, tiny columns packed against them). |
| horizonte | 34.5 / 44.2 (0.78×) | 0.1 / 1.6 | 35.3 / 28.0 | 0.76 / 0.74 | 11.8 | Washed out: khaki where the reference is gold and orange near the horizon; sun too white and too wide; reflected block too narrow (ours solid to ±.25 W, reference to ±.31 W fading by ±.40 W) and without its orange edge. |
| haces | 48.7 / 51.5, p90 117 / 149 | 11.7 / 16.1 | 50.1 / 52.5 | 3.37 / 4.14 | 42.0 | Ground too light (p2/p25 9/15 against 0/4). Beams all alike and dithered into grey-cream; the reference's are unequal, pure blue between, white or pink cores with orange fringes. Blocks: ours are sixteen candy bars; the reference's band is mostly deep blue with a few narrow bright slits. The drawn «lens of light» reads cheap. Grid sparse. |
| arco | 130.1 / 129.5 | 94.4 / 90.8 | 0 / 0 | 1.13 / 1.77 (0.64×) | 14.9 | Close. Type too light and too clean (the reference's letters are heavy with a sprayed halo); our arc runs off the sheet, the reference's ends inside it (2 % and 98 % of the height) with round ends. |
| espectro | 86.0 / 88.1 | 39.0 / 40.6 | 5.0 / 9.0 | 2.35 / 3.07 | 27.7 | Close. Letters too heavy (Futura bold; the reference is a medium geometric with thinner strokes, and it has five rows of four, not four). |
| ondas | 177.6 / 175.0 | 88.3 / 86.4 | 6.7 / 7.1 | 3.92 / 3.55 | 30.2 | A near redraw. Nothing to fix in the technique. |
| papel | 64.9 / 66.8 | 0 / 3.4 | 0 / 0 | 0.95 / 1.2 | 12.7 | Too pale and flat: luma p2/p25/p50 76/110/145 against 62/92/125. The reference darkens toward both sides and the corners; its frame is thinner at the sides (panel from 5.5 % W) and its title is tone on tone in an olive gold, two glyphs 25 % of the height tall. |
| moteado | 19.0 / 33.3 (0.57×) | 10.4 / 18.0 | 71.0 / 61.3 | 4.59 / 2.94 (1.56×) | 25.8 | Letters cover 10.7 % of the sheet against 20.5 %, and lie flat (short extrusion). Spray: ours is 2-px square static from 72 % down; the reference is round specks, almost none above 84 %. Stipple too coarse and sparse. |

Measured for the fixes (M, 4 Dec 2026):

- **halo ramps, core → out** (11 stops over .45 H down/up, .5 W left/right). Reference down: #070709 #06070b #f6f7f6 #c9e5ec #90cbe0 #7bc0dc #59aeda #6d8ec6 #50528b #2b2e53. Left: #070709 #070709 #d5d8e0 #e6f1f2 #c4e2eb #a0d2e3 #8fcae3 #70bee2 #65b6e0 #77a7d3. Up: #070709 #1c1821 #e6e7e6 #cee0dc #9ac7ce #7bb5c3 #55a0c3 #4f72b3 #3a366b #171831. Right: #070709 #080707 #a7b0d1 #f1eee5 #e5eae5 #bfd8dc #9ac5d1 #94c1d4 #78b5d4 #68a6d2. Ours differs by a few units per stop except upward, where the reference is darker and greener (#55a0c3, #3a366b against our #68b4d8, #636ea5): the halo is not symmetric top to bottom. Core (luma < 45): reference centre (.480 W, .506 H), x .405–.575, y .443–.557.
- **lusso-05 spray**, share of pixels brighter than 128 per 4 %-high band, at 1080 px: 72 % 0.1 · 76 % 0.0 · 80 % 0.2 · 84 % 0.8 · 88 % 4.9 · 92 % 20.3 · 96 % 55.7. Round d: 2.3 · 6.2 · 13.4 · 23.9 · 36.0 · 47.9 · 57.4.
- **lusso-05 letters**: coloured pixels (croma > 90) 20.5 % of the sheet, bounding box x .02–.96, y .07 (the red title)–.77.
- **sato-02 field**, columns top → bottom (17 stops, y .03–.97): x .04 #0e2822 #0c2622 #072e25 #073127 #06352d #043f34 #074c44 #105c57 #396c66 #617668 #767560 #686a51 #142822 … · x .12 #0e231e #09221f #092420 #042a22 #033a30 #024d45 #0a5f57 #366c6a #55786f #70836e #858066 #917b5d #585034 #3a3f31 #1a2d29 #0f211e #11201b · x .20 #0a2520 #08231f #032f27 #073d31 #135447 #2e6661 #497570 #5f8179 #788a7e #8f937c #a3926f #cb925a #e3a36b #b87e79 #746579 #193034 #121f1b · x .30 #08271f #062821 #0c3b2f #245242 #406556 #54746a #668076 #809083 #949e86 #b2ad87 #ceb17b #e5b775 #e5c797 #d99996 #8a6f8f #233945 #121f19 · x .40 #092822 #032d27 #114336 #305c4a #486c5d #617c70 #7c8d7c #95a284 #bdb990 #d7cd90 #e3d489 #e4cf7e #e0cca8 #d89e9c #8a7191 #263d4a #12221a · x .50 #082921 #022f27 #17493c #38614e #4e6f5e #698070 #86947c #abae89 #d1cc94 #e2dda8 #dfe1bf #e3dd9c #e2d1a8 #daa29e #8e7492 #28404d #10241b.
- **sato-02 rows**, edge → centre (13 stops, x .02–.50): y .45 #166057 #145f5b #2e6966 #44736f #567c79 #6c8780 #7b8e83 #849283 #8e9985 #97a186 #a3aa88 #afb28a #b2b38b · y .60 #6e7765 #767a64 #7e7f68 #85866a #968f73 #a89a78 #bba77b #c7b27c #d1be7e #dbcd84 #e3d996 #dfdeb1 #dfe0ba · y .66 #717058 #78735b #85775e #978061 #ad8a60 #c29565 #d2a66b #ddb26f #e1bd78 #e4cc7a #e4d585 #e2dc9e #e0ddaa · y .72 (block) #1b3026 #182820 #2b3425 #83663e #c08657 #e9bb7a #e8c28b #e5c78e #e2c991 #e0cd93 #e0cf99 #dfd39d #e2d49f · y .80 #182e24 #13251f #1a281e #5c5646 #936f6c #c78788 #d38f90 #d59296 #d29498 #d29599 #d3989a #d49899 #d69a9c · y .88 #152b23 #0f221c #0f231e #1a2f2e #344246 #52546b #595973 #5a5a76 #5d5c76 #5b5d75 #5e5c78 #5d5f77 #5e6079. The block's sides are warmer and more saturated than its middle (orange #e9bb7a at the top corners).
- **lusso-01**, a horizontal cut at y .30, x .30 → .98 (48 stops): #7c304f #76455a #5a566b #2d5c7e #19578c #4c4e7a #964f91 #c16096 #d39ca8 #cdbcac #6d93b3 #1e71cd #2652b4 #61499e #db94a5 #f5d095 #e8e0e1 #7ba4df #1760c5 #1744a8 #74627b #d0c4d6 #e8e8f1 #e5e7f0 #ccc0d6 #645986 #0b48ae #3071cd #87ace3 #eee5e3 #f1cba4 #cd92aa #4b52a8 #0d50b4 #1a6dc9 #6c90b7 #cbb8af #c894a9 #bb669a #815093 #485282 #1a5486 #4f6769 #7a6a59 #9e782c #996f3d #4b2837 #322b29. Read: beams are unequal; between them pure blue (#0b48ae–#1e71cd); cores white-lilac (#e8e8f1) or cream (#f5d095, #f1cba4) with pink (#db94a5, #cd92aa) and violet (#61499e) shoulders; the outer beams go maroon and ochre (#7c304f, #9e782c).
- **lusso-01 block band** at y .52 (48 stops, x .02–.98): #0b1020 #0e1f4a #0a1f65 #302775 #ac1c6d #7d3765 #326a47 #065944 #06577f #074cb2 #093aa2 #103c9c #070f4d #631522 #c9411e #909e77 #0863c5 #064cb0 #043b8a #044180 #074397 #0e52a2 #335eb1 #aaaacf #617bb8 #1a57a9 #084491 #073e8d #16336a #0241a7 #044eb3 #1869bf #e9c454 #c0071a #0d031b #06297e #07399d #043ea6 #0549ad #044341 #015239 #456959 #930c5b #a30a63 #02146a #040d55 #030110 #010006: about three quarters blue, with narrow slits of magenta, green, red-orange, lilac white and yellow. At y .57 it is already near black (#01011a–#0a104d). Column x .60 below the band: black, then a red band #c31214–#df2816 from ≈ 63 to 71 % of the height, then black.
- **sato-04 field**, columns y .07 → .94 (15 stops): x .06 #432d31 #523638 #5e413f #724c48 #86574d #986455 #a8735b #b98363 #be8d67 #c1936a #c39869 #c1945f #b97c4f #a25536 #6a3929 · x .20 #493234 #593c3d #624342 #784f4b #8c5a50 #9f6859 #ae7760 #bb8663 #c39069 #c79a6e #c9a071 #c69b65 #be8453 #ac603d #74402d · x .50 #574145 #604548 #6f4e4d #7e5853 #92645c #a26f63 #b17a66 #c08d6a #c6966f #cb9f75 #cda777 #cca16b #c38c5b #b36a46 #784935 · x .80 #4d353e #614a45 #684b4b #755747 #8b5b55 #9d695c #ad7562 #bb8567 #c28f6a #c6986d #cba172 #c89c65 #be8451 #ae603d #6d3e2a · x .94 #402a34 #4e3535 #604340 #6a4c3e #835150 #986054 #aa6e5b #b77c61 #be8b66 #c5956a #c79a6a #c4935c #bb7d4a #a85632 #60311d. The sides are darker than the middle by about 20 levels at the top and bottom and 8 in the middle; round d was lighter than the reference everywhere at the top (#5d474a against #574145) and at the sides (#634a4c against #432d31). Frame: paper #a69581–#9f8e78; the panel starts at ≈ 5.5 % W and 6.5 % H and ends at ≈ 95 % H.

### The five data pieces, round 1 (4 Dec 2026)

No poster to subtract them from, so they were read against the laws (E): `mapa` is hundreds of small hard lights, not one phenomenon (law 1), and reads as a dark-mode dashboard; `reloj` is a fan with black gaps and our logo pasted in the middle; `pipas` is a bar chart with a glow, value labels, an axis and web type; `promesas` is `ondas` with a chart legend and square-static spray; `semana` is the closest, a table with clip-art circles. Common faults: chart furniture (labels, axes, legends) at the middle sizes law 5 forbids; the bevelled logo; Helvetica set like a web page; muddy ramps.

### Cycles 1–4 (4 Dec 2026): render → pair → measure → fix

One cycle = shoot every recipe (`tirar.sh`), pair each with its reference (`par.sh`, whole sheet and enlarged boxes), run `comparar.py`, change the recipe, shoot again. Sheets: `~/Movies/agua-gdl/cartel-japon/ciclos/<n>/` (0 = round d, 1 = recipes, 2 and 3 = data pieces and all formats, 4 = last; `ciclos/4/comparacion-recetas.png` has the eight pairs, `ciclos/4/antes-despues-datos.png` the data pieces before and after).

`celdas` against the reference, whole sheet, cartel format (M; type differs by design, so it never reaches 0):

| Receta | Round d | Now | borde | croma | What changed | What still differs (E) |
|---|---|---|---|---|---|---|
| halo | 25.3 | 21.3 | 0.51× → 0.58× | 1.12× | halo taller upward (dy × 1.1), `nucleo` core (indigo blur, soft black, sharp drop), title in three short heavy Mincho columns, two tiny columns | the reference carries far more small type (its edge strength is twice ours); in the box .05,.3,.6,.95 (figure only) celdas 15.5, borde 1.07×, croma 0.90×; still a near-redraw of sato-01 |
| horizonte | 11.8 | 5.3 | — | 0.78× → 0.91× | sky and reflection read from the measured grid with `campo`, mirrored on the centre | nothing large |
| haces | 42.0 | 34.1 | 0.83× | 1.06× | unequal bars with per-bar ramps, black gaps on the left, landing band from the 48 measured colours, red field with one hard skyline instead of the cyan lens, stars | bluer and cleaner than the reference; its information grid is sparse; the reference's ground is a photograph we don't copy |
| arco | 14.9 | 15.0 | 0.64× → 0.72× | — | arc ends inside the sheet (alto .435 H), all type weight 700 with a sprayed shadow | type positions differ by design; near-redraw of lusso-02 |
| espectro | 27.7 | 23.5 | — | — | letters at weight 500 | letter shapes (Futura against the reference's face) |
| ondas | 30.2 | 30.2 | — | — | not touched | near-redraw of lusso-06 |
| papel | 12.7 | 9.8 | — | — | field from the five measured columns with `campo`, panel inset .052 W, heavier tone-on-tone title | nothing large |
| moteado | 25.8 | 26.2 | 1.56× → 1.01× | 0.57× → 0.90× | letters bigger (b 1.2, alt 2.3), `mota` grit instead of square static, `rocio` round specks on a lattice with the density of `rocioPie` | letters still read smaller and more crowded; specks coarser than the reference's mist; the spray's share per band was not re-measured after the change |

A lower `celdas` is not the goal by itself: moteado and arco got visibly closer (edge strength and chroma) with the same `celdas`, because their type sits elsewhere. Read the three numbers and the enlarged pair together.

What worked, in the order it paid off:

1. **Fit a 2-D field, not a 1-D ramp.** horizonte and papel were each one vertical ramp with a vignette; the references change along x too (table above). `campo(xs, ys, filas)` interpolates the measured grid; halved both differences in one step.
2. **Measure the cut before drawing bands.** haces assumed equal beams; the cut at y .30 shows unequal widths and three kinds of core.
3. **Spray is round specks whose density rises steeply at the foot** (55.7 % in the last band, 0.8 % four bands up). Per-pixel random noise reads as TV static.
4. **No bevelled logo inside the figure.** The core is a flat drop (`gota`, `nucleo`); the logo with its highlight goes only at the foot, small.
5. **Type weight.** Light Mincho on a glow disappears; the references' columns are heavy and short. Tiny text never crosses the figure's bright ring.

### The five data pieces after the cycles (4 Dec 2026)

Rule adopted: the data is the shape of one phenomenon of light, never a chart with a glow. No axes, legends or value labels at reading size; numbers go in the tiny text. Whole-sheet stats, cartel format (M): mapa croma 22.6, oscuro 66.3 %; reloj 21.0, 71.5 %; pipas 37.6, 55.2 %; semana croma 65.0; promesas 132.9.

| Pieza | Round 1 | Now | Still open (E) |
|---|---|---|---|
| mapa | hundreds of hard dots | one cloud: a density of splats per colonia through the halo ramp (`1 - exp(-acc/max · 3.4)`), three leader labels, vertical title | labels sit over the white part of the cloud; the cloud's shape is no longer readable as a map without the labels |
| reloj | fan of 24 petals, logo in the middle | one corona whose reach per angle is that hour's reports, `nucleo` core, tiny hour marks | reads as the halo recipe with a lopsided glow: the hour scale is only in the tiny marks |
| pipas | bar chart with value labels and axis | curtain of light over a hard horizon, hairline at the announced 45, day/value pairs in tiny type | reflection is muddy; the footer is crowded |
| semana | table with shadowed circles | spectrum panel, bare-paper holes, letters and numerals straddling the panel's edge with counterchange | numerals touch the panel edge unevenly |
| promesas | `ondas` plus legend and static | 15 flat keylined rings running off the sheet, one tally line | near `ondas`; codes A1…B9 are very small |

None of the five has copy reviewed by Ricardo; the figures in their text are printed by `experiments/carteles/build.py` and were not re-checked against the published pages in this session.

### Cycle 5 (4 Dec 2026): haces and moteado

Sheets in `ciclos/5/` (`ciclo5.png`: both pairs and the post and historia formats). `ondas` was looked at again and left: its pair already matches ring for ring, and its `celdas` of 30.2 is the phase of the ring colours, which we don't want to copy more closely.

| Receta | Before | After | borde | croma | What changed |
|---|---|---|---|---|---|
| haces | 34.1 | 32.9 | 0.83× → 0.90× | 1.08× | beam angle 60° → 69° (read on the enlarged pair of the top 60 %: the reference's left beam edge moves .30 W over .81 W of height); period .112 W → .086 W; the ochre bar, which printed grey over blue, became magenta #c16096 with a maroon shoulder; black gaps only at the far left (n < −2); envelope wider (4.6 bars) and stronger (× 2.1) |
| moteado | 26.2 | 22.4 | 1.01× → 0.96× | 0.90× → 0.97× | letters 1.35× deeper in plan and taller (alt 2.7), S .0385 W, so the word fills x .03–.99 and y ≈ .25–.72 like the reference's; spray on a 2-px lattice with smaller specks (`.3 + .9·s^14 + .62·p²`) and density exponent 1.25 |

moteado's spray, share of pixels brighter than 128 per band (M): 72 % 0.0 · 76 % 0.0 · 80 % 0.3 · 84 % 1.2 · 88 % 3.5 · 92 % 17.7 · 96 % 48.3, against the reference's 0.1 · 0.0 · 0.2 · 0.8 · 4.9 · 20.3 · 55.7 (round d: 2.3 · 6.2 · 13.4 · 23.9 · 36.0 · 47.9 · 57.4).

Tried and reverted, so nobody tries them again:

- haces with period .128 W and bars 1.3× wider: 38.7. The reference's beams are denser, not wider.
- haces with the envelope centred further left (`(n + 2.2) / 5.2`) and bars 1.25× wider: 39.4; the dark upper left, which holds the composition, disappears.
- moteado with alt 3.6: the side faces cover the neighbouring letters and the word stops reading.

Still different (E): haces' beams are less white and reach less far left than the reference's, and its top half alone (box 0,0,1,.5) is at celdas 47.0; its grid has four short columns against five dense ones. moteado's word is sized from the width, so on historia it sits small in a tall black sheet.

### Cycle 6 (4 Dec 2026): the grain, and haces from a measured field

**Grain.** Ricardo: «you are not getting the grain correct». He was right, and `medir_cartel.py`'s single sd could not show it: our grain had the right amount and the wrong texture. `herramientas/grano.py <ours> <reference> x,y …` now reads, in a 96-px box at the reference's width: sd (after a 7×7 mean is taken out), **grueso** (sd of the 2×2-averaged grain over sd: 0.5 is one-pixel static, towards 1 is soft clumps) and **color** (chroma grain over luma grain). Pixel-level pairs: `ciclos/6/grano.png` (before) and `grano-despues.png`.

| Box | Reference sd · grueso · color | Ours before | Ours now |
|---|---|---|---|
| halo .62,.62 (sato-01) | 3.26 · 0.67 · 0.32 | 3.65 · 0.54 · 0.46 | 2.87 · 0.74 · 0.77 |
| halo .3,.75 | 2.76 · 0.73 · 0.37 | 3.97 · 0.53 · 0.52 | 3.89 · 0.75 · 0.77 |
| haces .45,.2 (lusso-01) | 5.32 · 0.56 · 1.02 | 5.69 · 0.71 · 1.17 | 4.73 · 0.67 · 1.08 |
| horizonte .3,.3 (sato-02) | 0.88 · 0.65 · 1.11 | 1.00 · 0.50 · 0.59 | 1.14 · 0.66 · 0.94 |
| horizonte .4,.5 | 0.72 · 0.57 · 1.53 | 0.98 · 0.52 · 0.64 | 0.96 · 0.67 · 1.11 |
| arco .6,.6 (lusso-02) | 1.71 · 0.86 · 0.49 | 1.60 · 0.56 · 0.47 | 1.66 · 0.86 · 0.58 |
| papel .4,.4 (sato-04) | 0.76 · 0.85 · 0.95 | 1.23 · 0.52 · 0.45 | 0.85 · 0.71 · 0.92 |
| papel .4,.7 | 0.83 · 0.82 · 0.91 | 1.26 · 0.51 · 0.45 | 0.90 · 0.71 · 0.84 |
| espectro .45,.45 (lusso-07, paper) | 1.56 · 0.79 · 0.98 | not measured | 1.42 · 0.79 · 0.92 |
| moteado .1,.2 (lusso-05, black) | 1.20 · 0.75 · 0.10 | not measured | 0.91 · 0.82 · 0.45 |

What the references' grain is (M, and E on the enlarged pairs): soft clumps bigger than a pixel (grueso 0.57–0.86; part of it is JPEG blocking on these web copies, which we can't separate), coloured, not grey (color ≈ 1 on sato-02, sato-04, lusso-01, lusso-07; ≈ 0.3–0.5 on sato-01 and lusso-02), weaker in the darks, and falloff edges that are a smooth blur. Ours was one-pixel grey static everywhere (grueso 0.50–0.56) plus a per-pixel dither on every ramp, which made edges ragged (arco).

What changed: `granea(sd, cel, color)` adds two octaves of smooth value noise (`vn`) with clumps of `cel` px, a separate chroma component and a weight that drops in the darks; `granoSobreTipo(sd, cel)` uses the same noise; ramp dithers use `jit` (smooth) instead of `rnd`. Per recipe (sd, cel, color): halo 2.4, 2.8, .15 · horizonte .58, 3.2, 1.6 · haces 4.8, 1.1, .85 · arco 2.4, 6, .35 · papel .6, 7, 1.2 · espectro, ondas, moteado at the defaults (cel 3, color .5). The `sd` argument is no longer the old scale: it is tuned so `grano.py` reads the reference's value; tune a new recipe the same way. Data pieces: mapa 2.6, 2.8, .15 · reloj 2.4, 2.8, .15 · pipas .7, 3.4, 1.3.

Still off: halo's chroma grain is twice the reference's (the ramp's `jit` moves hue); moteado's black has chroma grain the reference lacks; ondas and espectro's flats were not tuned.

**haces.** Tuning bars by eye had stalled at 32.9, so the beams were measured in their own axes: `herramientas/campo_girado.py lusso-01.jpg 62:76 .5 150 7 .85,.01,1,.49` picks the angle (65°, not the 69° read by eye in cycle 5), then takes 150 × 7 medians across and along the beams above the landing line, leaving out the box with the vertical type. `R.haces` paints that grid with `campo`. celdas 32.9 → 12.0 (top half alone 47.0 → 5.7), borde 0.78×, croma 0.98×. The band, the red field and the grid are unchanged. On post and historia the field is anchored on the landing line and extends upward by clamping.

This makes haces' upper half a blurred copy of lusso-01's beams (the measured grid is that poster's artwork at 150 × 7): right for a study of the look, not for a published piece. Before one is published, generate the beams from our own widths and inks (the cycle 5 code, in the session's history, did that at 32.9) or re-colour and re-space the grid.

### Cycle 7 (4 Dec 2026): haces with beams of our own

Ricardo asked for the beams to stop being lusso-01's. `R.haces` no longer paints the measured grid (it is gone from the template; re-run `campo_girado.py` to get it back for study). The beams are generated: widths .055–.115 W and gaps from a seeded sequence, three inks of ours (water #f4fbfb → #6cc9e6 → #1f63d6, white #f7f6fb → #b9a8f0 → #6a4fc8, sun #fdeeb4 → #f27fa0 → #8a3fae, one sun beam in four), deep blue #0b3aa0 between, one brightness per beam, the whole profile box-blurred so no edge is left inside. The sheet is mirrored: the night corner is the upper right, and the question sits there as three heavy Mincho columns (halo's placement) instead of running along a beam. Sheet: `ciclos/7/haces.png` (reference, then cartel, post, historia).

Kept from the measurement, as form: the 65° angle, a core about a third of a beam wide with two shoulders, and darkness that depends on the position across the beams, not along them.

`celdas` against lusso-01 means nothing now (mirrored, other inks). What is compared instead is the distribution of the top half (box 0,0,1,.5), M: luma p2/p25/p50/p75/p98 4/27/64/132/231 against 1/15/74/133/233 · croma 60.3 against 55.9 · vivid 18.3 % against 14.4 % · dark 31.3 % against 33.8 % · borde 4.0 against 3.95. Grain at .45,.2: sd 4.76, grueso 0.67, color 0.76 (reference 5.32 · 0.56 · 1.02).

Tried on the way: thin beams (.034–.086 W) whose brightness mixed towards the black ground came out grey and olive with hard dark lines (borde 1.45×, croma 0.81×); a lower brightness must mix towards the blue between beams, never towards the ground. A night corner from `ss(-.22, .28, u)` left only 14.5 % dark and the title over bright beams; `ss(-.06, .46, u)` gives 31.3 %.

Still open (E): the band and the red field are the cycle 1 ones (the band's 48 colours are measured on lusso-01; the red field stands in for its photograph), and the grid has four short columns.

### Cycle 8 (5 Dec 2026): the data pieces again, and halo's type

Everything was shot again and read large (`ciclos/8/antes/`); the eight recipes hold, so the cycle went to the faults still listed for the data pieces. Sheets: `ciclos/8/d1.png` (mapa, pipas, semana), `d2.png`, `halo.png` (reference, cartel, post, historia), `datos.png` (the five).

| Pieza | Fault (E) | Change |
|---|---|---|
| pipas | the reflection was a muddy slab with hard sides; stipple on the curtain's sides | the reflection is the curtain itself mirrored, 2.4× shorter, in sato-02's reflection inks (`d = (y - yb)/(yb - yt)/h · 2.4`), so each day reflects its own height; side fades use `jit`; day striation .8 ± .2 |
| mapa | the cloud ran off the left edge and under the tiny columns | box .98 W × .66 H centred at .5 W, .57 H; tiny columns 19 high |
| semana | the zone numerals sat outside the panel and touched its edge | numerals centred on the edge like the day letters (counterchange on both), size .054 H, holes r .24 of the cell |
| mapa, semana, reloj, pipas | per-pixel `rnd` dither on the ramps (the static of cycle 6, still in `piezas.js`) | `jit` everywhere |
| halo (template) | far less type than sato-01 | title 5.4 %, three tiny columns; borde 0.58× → 0.65× of the reference, celdas 21.9 |

Lesson for vertical columns: a `.vert` block with a fixed height wraps its overflow into new lines to the left, which can land on the figure (a fourth tiny column put two stray words on halo's core). Give each column a text that fits its height, and look at the core after any copy change.

Still open (E): reloj reads as halo with a lopsided glow; promesas' codes are very small; pipas' curtain has a faint speckle at its right side. Copy and figures of the five pieces are still unreviewed.

- Motion (`renderAt`) was not rendered or checked.
- post and historia: all recipes were looked at once in cycle 3; since then only halo, haces and moteado were looked at in the three formats. The data pieces are shot in the three by `build.py`, and only pipas (historia) and mapa (post) were looked at after cycle 8.
- sato-03, sato-05, sato-06 and lusso-03 are still not built.
