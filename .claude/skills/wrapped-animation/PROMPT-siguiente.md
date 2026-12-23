> **Superseded.** This prompt was written after render d. The fifth loop (rings' top set and petals traced) and the sixth (the collage's and crate's own backgrounds) are recorded at the end of `referencia.md` and in SKILL.md's «Known gaps»; start there.

# Prompt for the next agent: wrapped-animation, round after 2 Dec 2026 (render d)

Work in `~/agua-gdl`. Use the `wrapped-animation` skill: read `.claude/skills/wrapped-animation/SKILL.md` (start with «Matching a background» and «Known gaps») and the last section of `referencia.md` before touching anything.

## Goal

Make `plantilla.html` closer to Ricardo's recordings of a music app's 2026 recap in four places, by looking at the comparison sheets first and fixing from measurements, not by eye where a measurement is possible. Ricardo's bar: «perfectly matched»; he rejected two hand-built versions of the list swirl as «nothing like the original».

## Look first

Render d is `~/Movies/agua-gdl/wrapped-pruebas/plantilla-2026-12-02-d.mp4` (1,455 frames, 48.5 s). Sheets beside it, reference on top and ours below:

| Sheet | Reference clip in `~/Downloads` | What to judge |
|---|---|---|
| `par-d-marca.png` (15 fps) | `ScreenRecording_12-02-2026 11-05-59_1.MP4`, 8.95–9.95 s | the mark's entrance |
| `par-d-lista.png` | `…10-41-08_1.MP4`, 4.3–8.9 s | the list's top swirl and bottom arcs, both palettes |
| `par-d-anillos.png` | `…13-21-50_1.MP4`, 1.2–4.6 s | the collage's rings (this sheet was made but not read) |
| `par-d-petalos.png` | `…13-22-32_1.MP4`, 1.0–6.0 s | the crate's petals |

Full-frame sheets are small. For each, make enlarged crops of the same region at the same moments (see `herramientas/par.sh` and SKILL.md, «Matching a background», step 6) and read them cell by cell.

## What is known to be off (seen on the sheets on 2 Dec)

1. **Mark entrance.** Ours is too big too early (about 70 % of full size on the fourth 15 fps frame, where the recording's is about 30 %), starts grey where the recording is pale blue-white, holds plain gold about two frames longer, and ends gold–green–blue where the recording ends mostly green with indigo at the lower right and a small gold patch at the upper left. Measure size, blur and mean colour per frame at 30 or 60 fps instead of reading a strip by eye; check whether the indigo shadow stays through the hold (not checked).
2. **List top swirl.** The traced tables (`ARC_T`) give the right family of shapes, but the middle, which the recording hides behind the status bar and pill, is invented and shows as an «eye» (violet and red before the cut, a red patch after it). The right edge's blue streaks are weaker than the recording's (the button mask removes them). Between tables it crossfades, so nothing travels. Ideas: fill the hidden middle with the flat level seen under the translucent pill (undo the pill's darkening instead of masking it), shrink the button masks, add tables or advect between them.
3. **Petals.** By eye throughout. The recording's are softer, overlap more, have paler stretched cores and a wider green band; ours has four top petals and two bottom ones with an orange rim that is too wide. Fit them: turn the frames into heights (`herramientas/fondos/rampa.py`), then fit ovals with the higher one winning. Measure their motion; the 2 px/s drift is a guess. In the crate the bottom fan is lowered 75 px so the text stays readable; keep the text readable.
4. **Rings.** Fitted and close on the one frame compared. Read the sheet; check the first 0.4 s (bloom) and the top's inner zone, which holds one colour where the recording is hidden.
5. **Whether these two backgrounds belong on the collage and the crate.** They come from two stat slides, and keep a red-green-blue ramp under a lime and a lavender accent. The reference's own collage and crate backgrounds (`…10-53-01_1.MP4`) were never fitted. Ask Ricardo, or fit those and move the rings and petals to a stat slide if he wants one.

## Rules (Ricardo's, unchanged)

- Match motion, layout, palette logic and timing. Do not copy the app's name, logo, wordmark, typeface, sentences, card art, covers or photos; the footer stays AGUAGDL.COM; the template's text stays placeholder, never data. The list swirl is traced from the recording's background at low resolution: tell Ricardo plainly if you extend that approach, it is his call.
- This look is for videos only; nothing goes into `web/`. Test renders go in `~/Movies/agua-gdl/wrapped-pruebas/` under a new name (`…-e.mp4`); keep the earlier files to compare against.
- No `cd` in commands: absolute paths and `git -C`. Nothing is committed and the skill folder is untracked; don't commit unless asked.
- Report timings and counts from tool output, read whole. Say «not checked» for anything you didn't check.
- After every edit to `plantilla.html`, extract its script and run `node --check` on it before shooting frames (a `//` comment on a one-line function once swallowed the function).

## How to render

Frames: `node herramientas/rodar.mjs <html> <outdir> <file with one frame number per line>`, four at once for a full run (about 10 minutes for 1,455). Encode: `ffmpeg -framerate 30 -i <dir>/%06d.png -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart <out.mp4>`. Scene times: intro 0–5 s, grid 5–11, list 11–16, collage 16–21, crate 21–27.5, cards 27.5–42.5, years 42.5–48.5. Reference offsets: intro `ours = rec − 8.7`; list `ours = rec + 6.915`; rings `scene t = rec − 0.95`.

## Report back

For each of the five points: what changed, how it was checked (sheet, number), what still differs. Then: not checked; `medir.sh` and `mosaico.py` were not rerun on render d; what was added to SKILL.md and `referencia.md`; nothing committed, nothing pushed, nothing in `web/`.
