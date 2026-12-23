---
name: cartel-japon
description: Build a poster, post or story card for Agua GDL in the manner of 1980s Japanese poster design — one airbrushed phenomenon of light on a near-black or single-ink ground, a white-hot core, spectral ramps, print grain, and type in two sizes only (tiny dense information at the edges, one title, vertical Mincho columns). Use it when Ricardo asks for a «cartel», a poster, a card or a cover «como los japoneses», «estilo Koichi Sato», «como los carteles de los 80», an airbrush or glow look, or names this skill.
---

Arguments: what the piece says and where it will be shown (print, feed, story, a film's title card). Either may be missing.

This skill is a look: thirteen reference posters studied with ffmpeg, a template that redraws eight of their constructions, and the tools to measure a new reference and to compare a render with it. Everything measured, and the log of every comparison cycle, is in `referencia.md`: read its «Comparison log» before measuring anything again. It is for content (cards, covers, stills and backgrounds for a film). It is off-brand for the site: nothing in this look goes into `web/` (`.claude/rules/vetos.md`, «styles that drift from the shared look»). For a moving piece, `animacion`'s rules bind too (`.claude/skills/animacion/SKILL.md`): script reviewed by Ricardo first, frames a pure function of time, checks on the encoded file.

## What the reference is

Two X posts Ricardo sent on 4 Dec 2026: six posters credited there to Koichi Sato and seven credited to 1980s Japanese graphic design. Rows, sources and every measured value are in `referencia.md`; the images and the study sheets are in `~/Movies/agua-gdl/cartel-japon/` (never in the repo).

We take the form: how the sheet is composed, how light and colour are built, the grain, the proportions and the handling of type. We don't take any poster's artwork, photograph, logo, lettering or text, and we don't redraw one poster as ours: each recipe keeps a construction and changes the subject (the core of the halo is Agua GDL's drop, the letters spell our words).

## The laws

Read these before touching a recipe; a piece that breaks one stops looking like the reference. M = measured, E = by eye; values in `referencia.md`.

1. One phenomenon of light, centred, filling half to two thirds of the sheet. Type goes to the perimeter. Squint test: `hoja.py` with the notan filter must show one big simple light mass on dark (or one flat field), not several.
2. Soft against hard. Everything is airbrushed except exactly one hard edge: the core, the horizon, the panel's edge or a keyline. Two hard things, or none, and it fails.
3. The ground is near-black, never pure black (#0b0c0c–#1b1a18 M), or one flat spot ink (#2447a7 M). Colour arrives as light and runs in spectral order: white → cyan → blue → violet → black, or yellow → pink → violet.
4. White-hot centre. At peak brightness saturation falls to white; peak saturation sits in the mid ring (M, halo ramp).
5. Type in two extremes only: tiny dense information (0.7–1.3 % of the height, E) and one title (4.5–7 %, E). Nothing in between except one secondary line (≈2 %). Three placements seen: columns hanging from the top right, set vertically in Mincho; a top band, flush left, between hairline rules; tiny centred credits at the foot.
6. Type colour is white, a translucent tone of the ground (tone on tone) or one spot ink. Several colours appear only as the headings of an information grid.
7. Print texture always, and it is soft: clumps bigger than a pixel, coloured, weaker in the darks, never one-pixel grey static (M with `grano.py`: sd 0.7–1.7 of 255 on clean sheets, 2.8–5.3 on grainy ones; grueso 0.57–0.86; chroma grain ≈ the luma grain on most). Falloff edges are a smooth blur, not a dither. Paper is off-white (#f1ece7, #dcd4c5 M), never #fff.
8. Format 1:√2 or close (ratios 0.69–0.73 M).
9. Counterchange across the one hard edge: letters change ink where they cross the panel's edge, a figure flips across the horizon.
10. Inside a spectrum, letters and ground differ in hue, not in value (isoluminant): they shimmer instead of shouting.
11. Two families, never mixed in one sheet: airbrush (smooth or banded gradients, no outlines) and hard-edged (flat saturated inks, black keylines, stipple).

## The template

`plantilla.html` is generated: edit `plantilla.src.html`, then run `python3 -I herramientas/armar.py` (it inlines our logo in one ink, `aguagdl-una-tinta.svg`). Open it with `?c=<receta>&formato=<cartel|post|historia>`; optional `grano=<sd>` and `t=<seconds>`. Sizes: cartel 1080×1528, post 1080×1350, historia 1080×1920. Backgrounds are painted per pixel on a canvas from measured ramps; type is DOM on top, sized in `u(n)` = n % of the sheet's height, capped at the cartel's (W·√2), so it keeps its size on a taller sheet; a thin grain layer goes over the type so it sits in the print.

| Receta | Construction | From | Family |
|---|---|---|---|
| `halo` | eclipse: flat black core (the drop, `nucleo`), white ring, cyan → blue → violet falloff, wider than tall and taller upward; three short heavy Mincho columns top right | sato-01, lusso-04 | airbrush |
| `horizonte` | dome of light over one hard horizon, soft reflected block below; colours from a measured grid (`campo`) | sato-02 | airbrush |
| `haces` | soft diagonal beams at 65° of unequal width in three inks of ours, night in the upper right corner with the title in Mincho columns, landing on a band of measured colour slits, a red field with one hard skyline, a four-column information grid | lusso-01 | airbrush |
| `arco` | flat cobalt, one soft yellow arc of a circle bigger than the sheet, small gothic type flush left with tick marks | lusso-02 | airbrush |
| `espectro` | paper sheet, spectrum panel, giant letters on a grid that change ink at the panel's edge | lusso-07 | airbrush |
| `ondas` | concentric keylined rings in six inks around quartered discs | lusso-06 | hard-edged |
| `papel` | twilight field (`campo`, darker at the sides) inside a paper frame, tone-on-tone vertical title | sato-04 | airbrush |
| `moteado` | isometric bar letters in three inks with fine black grit (`mota`) on black, white spray of round specks rising from the foot (`rocio`), top band with hairlines | lusso-05 | hard-edged |

Not built: sato-03 (flame on ultramarine), sato-05 (two-ink overprint on paper), sato-06 (figure counterchanged across a horizon), lusso-03 (chrome arcs). Build one as a new `R.<name>` from its rows in `referencia.md`.

Helpers in the source, before `GRANO`: `campo(xs, ys, filas)` bilinear colour field from a measured grid; `rocio(dens, y0, color, seed)` spray of round specks on a 3-px lattice with density `dens(fy)` (`rocioPie` is lusso-05's); `mota(x0, y0, x1, y1, seed)` clumped black grit; `vn(x, y, c, seed)` smooth noise and `jit(x, y, seed)` for a ramp's dither (never `rnd` per pixel on a ramp); `granea(sd, cel, color)` and `granoSobreTipo(sd, cel)` the print grain; `gota(r)` the drop as a flat path; `nucleo(cx, cy, r)` the eclipse core. Use them instead of a new ramp or per-pixel noise.

Voices (macOS fonts, no downloads): `.min` Hiragino Mincho ProN for titles and vertical columns, `.got` Helvetica Neue bold for the gothic band, `.geo` Futura bold for giant letters, `.ita` Baskerville italic for one English-style line. Vertical Spanish is set with `.vert` (`writing-mode: vertical-rl`), letters rotated with the line, as the references do with Latin text.

Motion exists in three recipes only (`halo` breathes 1.2 %, `haces` drifts, `ondas` steps its inks) through `window.renderAt(t)`. It has not been rendered to video or checked; treat the template as stills until it is. Scene changes in a film fade in place (veto 2026-12-02: no slide push).

## Build

1. Say what the piece says in one line and get Ricardo's go on the copy. The template's text (`T` in the source) is sample copy from README.md and the landing as read on 4 Dec 2026; it is a placeholder, not a piece. Real copy follows `docs/EDITORIAL.md` and `.claude/rules/evidence.md`: every factual claim has its source, and a poster has no room for a footnote, so it carries a claim only if the piece it belongs to links the source.
2. Pick the recipe by family and by what the copy needs: a title and one sentence → `halo`, `horizonte`, `papel`; a question and a link → `arco`; a list of four things → `haces`; a word or a year → `espectro`, `moteado`; a slogan → `ondas`.
3. Change the copy and, if needed, the ramp. Keep the laws: change one thing at a time and re-shoot.
4. Shoot: `herramientas/tirar.sh <receta> <formato> ~/Movies/agua-gdl/cartel-japon/<pieza>/<nombre>.png`. Renders never go in the repo.
5. Compare with the reference, then fix and shoot again; one pass is never enough (the first build, judged on contact sheets, was «pretty ugly still»). Each cycle:
   - pair: `herramientas/par.sh <reference> <render> par.png` for the whole sheet, then two or three enlarged boxes (`par.sh ref render zoom.png .3,.3,.7,.7 1400`) on the falloff, the hard edge and the type. Read the image; a contact sheet hides everything that matters;
   - numbers: `python3 herramientas/comparar.py <render> <reference> [box]` (plain `python3`: numpy is in the user site, `-I` hides it). `celdas` is composition and colour, `borde` edge strength as a ratio, `croma` saturation as a ratio; use a box without type to judge the figure alone;
   - where a ramp doesn't fit, measure the field with `perfil.py` along several lines and feed it to `campo`; don't tune by eye;
   - write the cycle's numbers and what still differs into `referencia.md`'s log.
6. Then check, looking at the file:
   - contact sheet: `python3 -I herramientas/hoja.py out.png - render.png referencia.jpg`;
   - notan: same with the filter in `hoja.py`'s header — one mass;
   - grain: `python3 herramientas/grano.py <render> <reference> x,y …` on two or three boxes without type (a flat and a falloff): sd, grueso and color each near the reference's (table in `referencia.md`, «Cycle 6»), then look at a pixel-level pair of the same box. The amount alone is not enough: the first grain had the right sd and read as static;
   - type: a vertical column's text fits its height (overflow wraps into a new line to the left and can land on the figure), nothing touches the figure's hard edge, nothing is clipped, the small text is legible at the size it will be seen (a story is read on a phone: check at 390 px wide);
   - all three formats if the piece will be used in more than one.

## Data pieces

`experiments/carteles/` is the worked example of real data in this look: `build.py` reads the repo's published data, puts it and the recipes of `experiments/carteles/piezas.js` inside this template, and shoots five posters: `mapa` (one cloud of light, denser where more was published), `semana` (cut days as bare-paper holes in a spectrum), `reloj` (a corona that reaches further at the hours with more reports), `pipas` (a curtain of light per day under a hairline at the announced 45, mirrored short below the horizon) and `promesas` (one flat ring per commitment). The rule: the data is the shape of one phenomenon of light, never a chart with a glow. No axes, legends, value labels or bars at reading size; the numbers go in the tiny text, and the bevelled logo never sits inside the figure. Their state and open faults are in `referencia.md`. Start a new data piece there: the figure is the data, so it is ours by construction, and every number in the copy comes from the build, which prints them for checking against the page that publishes them.

## Measuring a new reference

`campo_girado.py <image> <a0:a1> <y1> <nu> <nv> [box to leave out]` (a field of parallel beams sampled in its own axes, with the angle picked for you), `medir_cartel.py <image>…` (size, ratio, centre column and mid row ramps, top inks, dark share, grain), `perfil.py <image> <x0,y0> <x1,y1> <n>` (colours along any line, in fractions of the sheet), `vistas.sh <image> <out.png>` (eight views: original, luma, masses, edges, saturation, eight inks, grain ×8, notan). Add its rows to `referencia.md` with M or E on each.

## Known gaps

- The template's renders are studies. `ondas`, `arco` and `halo` each sit very close to one poster's composition (compare `pruebas/comparacion.png`). Before a piece is published, change the figure, the inks or the layout enough that it is ours and not a redraw of that sheet; `moteado`, `espectro`, `haces`, `horizonte` and `papel` keep a construction but already differ in subject.
- Eight comparison cycles were run on 4–5 Dec 2026 (`referencia.md`, «Cycles 1–4», «Cycle 5» with what was tried and reverted, «Cycle 6» with the grain, «Cycle 7» with haces' own beams, «Cycle 8» with the data pieces). `moteado` sits small on historia. Grain still off: halo's and moteado's chroma; ondas and espectro not tuned. The five data pieces' copy and figures were not reviewed.
- `haces`' beams are ours since cycle 7 (generated, mirrored, own inks); its band still uses the 48 colours measured on lusso-01 and its red field stands in for that poster's photograph.
- `moteado`'s letters are straight bars only (A, G, U exist); a new word needs its letters added to `Lw`.
- `espectro`'s letters are bolder than the reference's.
- Fonts are the system's: a render on another machine may differ.
