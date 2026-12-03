# Stitch plan: panel film with the altitude scene (3 Dec 2026)

**Done on 3 Dec, with a change of plan:** Ricardo asked for the scene right after b26, entered from b26 itself («seamlessly transition between these two slides», with r1 dropped). `costura.py` wrote `panel-aguagdl-wrapped-v6-4k.mp4` (9,165 frames, 305.5 s). The order is v5 0–719, 1560–3359, 3540–5186, then `film-2-b26.html`'s 768 frames, then v5 5190–9419. b26r stays where it was, after b26m. The source match below is still open.

The sections «New order» and «How» below are the plan as written before the change, kept as history: the film as built is in `INFORME.md`'s last section. «The source has to match» is still open.

## Ricardo's cuts (3 Dec 2026, chat, four screenshots of the v5-4K film)

«when stitching together the final result also remove the following slides». His screenshots were taken at 00:29, 00:34, 00:46 and 01:55 of `~/Movies/agua-gdl/panel-aguagdl/panel-aguagdl-wrapped-v5-4k.mp4` (314 s, 9,420 frames, 3840×2160, 30 fps; ffprobe, 3 Dec). Each time falls in one scene of `panel-aguagdl-wrapped-v5-4k-cuadros.md`, and each scene's text in `film-wrapped-v5.html` matches what his screenshot shows:

| scene | seconds | frames | on screen |
|---|---|---|---|
| b05 | 24–32 | 720–959 | «de ~~2 a 3~~ 3 a 4 racionamientos por semana» / «No serán cortes totales.» · La página de la rotación, 2 y 26 nov |
| b06 | 32–40 | 960–1199 | «94 colonias sin agua o con caudal mínimo a los cuatro días, reconoció la CEA» · Según Siker, 19 oct · grid of 627 |
| b09 | 40–52 | 1200–1559 | Ciudad Granja, Zapopan: calendar 8–22 oct · Somos El Medio, Mural |
| b21 | 112–118 | 3360–3539 | /fotos: 244 fotos y videos de 66 medios, grupos y vecinos |

Dependants checked on 3 Dec: «94 colonias», «Siker», «racionamiento», «cortes totales», «/fotos» and «244 fotos» appear only in their own scene. «Ciudad Granja» also appears in b26, as a label on the reports map («533 Ciudad Granja»), which stands on its own. After the cuts, b04 («15 oct: empieza la rotación · 627 colonias») runs into b07 («1 · Avisos»), and b20 runs into b22 («3 · Transparencia»). The film has no audio track (`build.py` has none).

## New order

| part | from v5-4K frames | scenes |
|---|---|---|
| 1 | 0–719 | b01, b02, b04 |
| 2 | 1560–3359 | b07, b08, b11, b13, b16, b17, b18, b20 |
| 3 | 3540–5729 | b22, b24, b25, b26f, b26, b26m, b26r |
| 4 | the chosen `rotacion-N` | the altitude scene (about 9 s) |
| 5 | 5730–9419 | m01 … m07, b27, b28, b31, b30 |

Dropped: 1,020 frames (34 s). The new length is 8,400 frames (280 s) plus the altitude scene, about 289 s. Recompute this from the real clip, don't take it from here.

## How

- The v5-4K frames are all in `~/Movies/agua-gdl/panel-aguagdl/cuadros/frames-wrapped-v5-4k`: 9,420 PNGs, `000000.png`–`009419.png`. They are hard links, and the 816 re-shot ones also sit in `-nuevos`. The grain is baked in (skill: «Never mix frames with and without grain»). The altitude scene's frames come from `rodar-rapido.py` without grain. Write grained PNGs of them with `--granar <folder>`, link everything into one numbered folder, and encode once with `libx264 -crf 18 -pix_fmt yuv420p` at 30 fps.
- Every cut sits on a scene boundary: scenes fade in place (out 0.10 s, in 0.2 s), so no transition needs drawing. Check each cut frame anyway, and both sides of the inserted scene.
- Output: `~/Movies/agua-gdl/panel-aguagdl/panel-aguagdl-wrapped-v6-4k.mp4` with its `-cuadros.md` (new seconds and frames per scene). Move the v5-4K files to `anteriores/`, never delete them.
- Checks (animacion step 3): duration and frame count against the table, 3840×2160, 30 fps, no blank or doubled frames at the five joins, a contact sheet of the joins.

## The source has to match

The panel film's script, `build.py` / `film-wrapped-v5.html` and `cuadros.md` are one script (`animacion` skill). Drop b05, b06, b09 and b21 from them too, and add the altitude scene, so a rebuild gives the same film. `build.py` and `cuadros.md` had another session's uncommitted edits on 3 Dec: read `git -C ~/agua-gdl diff` on them first, and touch only these scenes.
