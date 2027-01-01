# Prompt for the next agent: wrapped-animation, round after render j (2 Dec 2026)

Work in `~/agua-gdl`. Load the `wrapped-animation` skill and read, before touching anything: `SKILL.md` («Matching a background» rules 13–22, «Check against the reference», «Known gaps») and the last section of `referencia.md` (ninth loop).

## Goal

Ricardo's bar is 1:1 with the reference recordings in motion, layout, palette logic and timing. His last instruction (2 Dec 2026): «your focus should be in the background gradient animations, i want you to perfect that». Backgrounds first; objects only where he points at them. If he sends images, say for each which scene and moment it shows and what you understand the suggestion to be before changing code.

## Where things are

- Newest render: `~/Movies/agua-gdl/wrapped/pruebas/plantilla-2026-12-02-j.mp4` (1,455 frames, 48.5 s), clips and side-by-sides (source on the left) in `plantilla-2026-12-02-j-por-animacion/` (`j-01-marca` … `j-11-anos`, `lado-…`).
- Older renders: `pruebas/anteriores/`. Only the newest render stays in `pruebas/`: move the older ones there when yours lands. Move, never delete.
- Source clips: `~/Movies/agua-gdl/wrapped/referencia/` (`INDICE.md`); long recordings in `~/Downloads/ScreenRecording_12-02-2026 …`.
- Scene times: intro 0–5 s, grid 5–7.77, reveal 7.77–11, list 11–16, collage 16–21, crate 21–27.5, cards 27.5–42.5, years 42.5–48.5. Source offsets: `herramientas/cortar.sh`.

## What render j did, and the method to repeat

The crate's background was retraced as heights sent through a ramp (`bgCrateH`, `fondos/trazar_caja_alturas.py`, rule 19) and now reads 3.0–5.3 of 255 from the recording beside the pile with edges at 1.02–1.11 of its strength. For each background below: measure ours against the recording with `fondos/nitidez.py` on boxes you have looked at (no objects in them), find whether one ramp explains the slide (`fondos/rampa_refinar.py`), and only then retrace or refit. Show Ricardo recording / before / after for each.

## Backgrounds still to do, in this order

1. **Years tunnel**: measured in the ninth loop (count, angles, speeds, widths, fog; `referencia.md`), not built. Rebuild `bgTunnel` from those numbers, or ask Ricardo whether to trace it (tracing the tunnel is not yet approved).
2. **Collage whirl**: one traced still with a scale table; the recording's rings travel outward about 3.8 px/s. Try the crate's method on the strips the tiles never cover (heights, layers over 16.7–21.8 s of recording 10-53-01).
3. **Reveal ovals** and **list top swirl**: colour traces crossfaded or layered on coarse grids; check their edge strength, then retrace as heights if soft. The list's bottom arcs and their place were not measured in the ninth loop.
4. **Grid glow, cards stage**: stills; check edge strength only.
5. **Intro waves, mark**: not re-compared since render g.

## Other things known to be off (after the backgrounds)

- Crate: the tilt and lag of the covers behind the second, and the swipe table, are by eye; re-read `lado-06-caja.mp4` at 30 fps (`herramientas/par.sh`).
- Reveal text smaller than the recording's; the grid's lit group wider; the cards' stack fans too far right; `medir.sh` and `mosaico.py` not rerun since render e.

## Rules (Ricardo's)

- Match form only. Never copy the app's name, logo, wordmark, typeface, sentences, card art, covers or photos; the footer stays AGUAGDL.COM; template text stays placeholder.
- Traced backgrounds are approved for: list swirl, mark colours, rings, petals, collage whirl, crate, grid glow, reveal ovals, cards stage. Tracing anything else is Ricardo's call: tell him plainly, and show him recording / before / after pictures. A trace must not carry the app's text: hide generously and check the first test frames for ghosts.
- This look is for videos only; nothing goes into `web/`. Renders go in `~/Movies/agua-gdl/wrapped/pruebas/` under the next free letter (`plantilla-2026-12-02-k.mp4` or the day's date), never the repo.
- No `cd` in commands: absolute paths and `git -C`. Nothing is committed; don't commit unless asked.
- Another session may be editing: `stat` `plantilla.html` and the docs before each edit, change them with small replace-in-place edits on a fresh read, and render from a snapshot.
- After every edit to `plantilla.html`, extract its script and run `node --check` before shooting frames.
- Numbers come from tool output read whole. Say «not checked» for anything you didn't check.

## How to work

1. Shoot a few test frames of each changed scene and look at them before a full render (`node herramientas/rodar.mjs <html> <outdir> <framelist>`).
2. When the fixes hold, render the whole film (four `rodar.mjs` runs in parallel, then `ffmpeg -framerate 30 -i %06d.png -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart` with the colour tags of rule 22), run `herramientas/cortar.sh <frames-dir> <outdir> <letter>` for the per-animation clips and side-by-sides, and look at one frame per second of the whole film (rule 16).
3. Compare every changed scene with its source again, with a number where possible (ours against the recording on the cells the recording shows).
4. Document: a tenth-loop section at the end of `referencia.md` (what Ricardo asked, measurements, commands, mistakes), the moves table and «Known gaps» in `SKILL.md`, and any new lesson as a numbered rule. Then replace this prompt with one for the round after.

## Report back

For each background: what the recording does, what changed, the numbers before and after, what still differs. Then: what was not checked; where the render and clips are; what moved to `anteriores/`; nothing committed, nothing pushed, nothing in `web/`.
