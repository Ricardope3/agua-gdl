# Prompt: render the panel film in the wrapped look

Paste this to the next agent. Start it in `~/agua-gdl`.

---

Render the full panel film in the wrapped look, check it, and give Ricardo the file. The panel is on 3 Dec 2026.

## Where things stand (2 Dec 2026)

- `experiments/animacion/panel-aguagdl/film-wrapped.html` is the film: v6's 33 scenes (316 s, 9,480 frames, 30 fps), same wording, figures and timings, re-skinned in the `wrapped-animation` look at 16:9. It is generated; don't edit it.
- It is built by `python3 experiments/animacion/panel-aguagdl/herramientas/wrapped.py` from `film.html` (which `build.py` writes and asserts) plus `herramientas/wrapped.css` (the look) and `herramientas/wrapped.js` (engine: per-scene accent and background in `CFG`, timings, `renderAt(t)`). To change something, edit those and rebuild.
- Ricardo saw one still per scene and a 6 s test clip. He rejected the swipe-up push between sections (`.claude/rules/vetos.md`, 2 Dec); it is off (`empuja = false` in `wrapped.js`) and every scene changes by fading in place. Don't bring it back.
- He has not yet said «render». If his go-ahead isn't in your conversation, ask before the full render. Ask him too whether he wants 4K (v6 was 3840×2160) or 1080p.
- Nothing is committed. Commit only if he asks (author soporte@aguagdl.com, no AI trailer, name the files).

## Read first

`.claude/skills/wrapped-animation/SKILL.md` and `.claude/skills/animacion/SKILL.md` (step 3, the checks on the encoded file, and step 4). `experiments/animacion/panel-aguagdl/cuadros.md` has each scene's seconds.

## Render

1. Rebuild: `python3 /Users/ricardoespinoza/agua-gdl/experiments/animacion/panel-aguagdl/herramientas/wrapped.py`.
2. Shoot frames 0–9479 into one folder outside the repo, the list split four ways, four shooters in parallel, in the background:
   `node herramientas/rodar-h.mjs <absolute path to film-wrapped.html> <outdir> <framesfile> [escala]`. `escala` 2 gives 3840×2160; omitted gives 1920×1080. Files are `%06d.png`. The shooter prints `ERRORES:` if the page threw; read its output whole.
   Measured: about 6 frames a second with two shooters at 1080p. 4K is not timed; shoot 60 frames first and work out the time before starting the rest.
3. Check that all 9,480 files exist and none is empty before encoding.
4. Encode: `ffmpeg -framerate 30 -i <outdir>/%06d.png -c:v libx264 -pix_fmt yuv420p -crf 18 <out>.mp4`. v6 has no sound; check with `ffprobe` whether it has an audio stream before assuming.
5. Output: `~/Movies/agua-gdl/panel-aguagdl/panel-aguagdl-wrapped-v1[-4k].mp4`, with a `-cuadros.md` beside it as v6 has. Don't overwrite `panel-aguagdl-v6-4k.mp4`: it is the fallback for the panel.

## Check before you hand it over

Not checked yet, so these are yours:

- One frame per second of the whole film, read as contact sheets (for a single sheet ffmpeg needs `-frames:v 1` with `tile`). Look for text under a background band, text over the footer or the timeline rule, clipped lines, an empty scene, logos or documents dark on dark.
- Every scene change (33): the old scene fades out in 0.10 s, the next fades in, nothing slides. Only the change at 52 s was read. The four other former push points are 70 s, 118 s, 183 s and 293 s.
- The three rolling numbers (`cuenta` elements): digits roll and land on the figure `build.py` asserts, commas in place.
- The reports map legend in b26 (151–173 s) stays on one line.
- The footer changed accent a frame or two before the scene did at 52 s; see whether it shows at speed and fix it in `renderAt` if it does.
- Duration 316.0 s, 9,480 frames, the resolution asked for (`ffprobe`).
- `animacion`'s step 3 checks on the encoded file.

If a check fails, fix it in `wrapped.css` or `wrapped.js`, rebuild, reshoot only the frames of the scenes touched, and re-encode from the same folder.

## Decisions already made, to tell Ricardo if he asks

- Backgrounds are the skill's portrait traces stretched to 16:9 and kept to a strip at the top and a fainter one at the bottom (`MASCARA` in `wrapped.js`), not re-traced for landscape.
- Which accent and background each scene gets is the agent's choice (`CFG`).
- The heat map keeps its own colours; documents, photos and logos stay as objects, logos on white plates.
- The wide headline face is a stretched bold, as in the skill's template.
- The look is off-brand for the site: video only, nothing of it in `web/`.

## Finish

Send Ricardo the mp4 and say what is checked and what isn't, what is committed and what isn't. Then fold what you learned into `.claude/skills/wrapped-animation/SKILL.md`: the 16:9 use of the look, `rodar-h.mjs`, the push veto, and the 4K frame rate you measured.
