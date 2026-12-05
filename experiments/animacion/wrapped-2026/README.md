# Guadalajara Wrapped 2026 (guion v4.17): state on 5 Dec 2026

Portrait film, 22 slides, 177.0 s, 5,310 frames. The brief is `PROMPT-render-v417.md`; the look, the moves and the tools are the `wrapped-animation` skill (`.claude/skills/wrapped-animation/SKILL.md`: «A film from a script: stills first» and «The 4K render of a portrait film»).

## What is here

- `build.py` writes `film.html` and `tiempos.json` (`python3 build.py --tiempos` prints the timeline). It asserts the figures it can recompute and compares each slide's words with `guion-v417/index.html`.
- `escenas-v417.js`: the scenes. `rinde(t, D, L)` there makes a traced background of L seconds last a slide of D seconds (b5c, b8).
- `pares-referencia.json`: which moments of which reference clip each scene was put beside.

## Render a (first full 4K render)

- Film: `~/Movies/agua-gdl/wrapped/pruebas/wrapped-2026-v417-4k-2026-12-05-a.mp4` (2160×3840, 30 fps, H.264, no sound, 200 MB).
- Beside it, `wrapped-2026-v417-4k-2026-12-05-a-revision/`: one frame a second (`hoja-01.png` … `hoja-06.png`), the rolling numbers' last frames (`numeros-1.png` … `numeros-3.png`), `revisar.log`, `movimiento.csv`, `psnr.log`, and `cuadros.md` (scene, start, frames).
- Frames, kept for stitching: `~/Movies/agua-gdl/wrapped/cuadros/v417-4k-2026-12-05/` (6.6 GB): `000000.png` … `005309.png` without grain, and beside them `grano.png` (the grain, not a frame), `SIN-GRANO`, `huellas.txt` and `POR-JPEG.txt` (the 287 frames that came by the JPEG fallback).
- Stills from before the render: `~/Movies/agua-gdl/wrapped/pruebas/v417-cuadros-2026-12-05/`. They predate the `rinde` fix, so b5c's and b8's late stills show the background a little further along than the film does.

Checked: `revisar.log`, all OK (run with the `--quietos` below): frame counts (file, folder and timeline: 5,310), size, 30 fps, `yuv420p`, bt709 and tv range tagged, every still stretch a declared hold, 376 frames decoded from the mp4 against their source frame plus grain (39.5–49.4 dB). The shoot's `--comprobar 24`: 24 frames redrawn alone, identical to the folder's. Looked at: the six sheets, and the final hold of twelve scenes where a number lands (`numeros-1` … `numeros-3`: n1, n2, b7, b8, b8b, b10, b12, m2, m3, m4, m5, m6). The first check's log, run before the timestamp fix and without `--quietos` (2 FALLA, both explained by those), is in `pruebas/anteriores/wrapped-2026-v417-4k-2026-12-05-a-revisar-primero/`.

Stand still on purpose: 0.9 s of b8 before the scan, b12b's card holds (1.1–4.2 s), b15 (6 s, «sin animar» in the guion).

Not checked: nobody has watched it play. The press figures (n1, n2, n3, b5c, m3, b12b) and the ASEJ page were not opened for this render; the film's words were compared with the guion page, not with the sources.

## Still open in the film (Ricardo's calls, listed in the brief)

1. n3's «11 detenidos» has no source.
2. n3's second tile is a parents' group's clip: no permission, the group's name shows, the child's face is blurred. A man's face is partly visible in the fourth tile.
3. b3b's «orinas y heces» has no source anyone has read.
4. The timeline is ours (177 s); the guion's `t` fields were stale.
5. b12b sits after b13, as ORDEN has it; its note says it opens the story.
6. The two n2 videos have no permission; the n2 and n3 tiles are stills.
7. Several source pictures are 230–250 px wide and are soft at 4K.

## To change a scene

```sh
python3 build.py
node ../../../.claude/skills/wrapped-animation/herramientas/quieto.mjs film.html tiempos.json <huellas-new.txt> <huellas-before.txt>   # prints the frames that changed
# move those frames out of the frames folder, then:
python3 ../../../.claude/skills/wrapped-animation/herramientas/rodar-pelicula.py film.html <frames folder> 0 5309 --mp4 <out.mp4> --fmt png --comprobar 24
python3 ../../../.claude/skills/wrapped-animation/herramientas/revisar-pelicula.py <out.mp4> <frames folder> tiempos.json <out folder> --quietos b8:0.9,b12b:4.2,b15:6
```

Render a's fingerprints are `huellas.txt` in its frames folder: pass that file as `<huellas-before.txt>`. If a scene changes length, every later frame shifts: rename the kept frames by the shift before shooting, or shoot the film again (about 15 minutes of shooting and 5 of encoding).

## In git and not

In git: `build.py`, `escenas-v417.js`, `film.html`, `tiempos.json`, `pares-referencia.json` and this README; the tools are in the skill's `herramientas/`.

Not in git, so a clean clone neither builds nor shows the film's pictures:

- Third-party pictures and clips: `fotos/`, `videos/`, `preview/` and `guion-v417/` (the script page and its pictures). `film.html` points at `fotos/`, `guion-v417/` and `logos/` by relative path; it embeds none of them.
- Files other sessions wrote: `logos/`, `datos.json` and `datos.py`, the briefs (`PROMPT-*.md`), the earlier scripts (`guion*`), the source notes (`fuentes-*.md`), `poblacion*`, `escenas.js` and `comparar-guion-boceto.py`.
- What `build.py` reads outside this folder as it stood on 5 Dec 2026: the skill's `plantilla.html` and `web/datos/siapabot-reportes.json`, both with changes not yet committed (with the committed versions it stops: the JSON has no `cuatro` block, the template no scan or crate tables), and the SIAPA spending table in the gitignored `.claude/worktrees/siapa-gasto/` (the −32.6 %, −81 % and 19 % asserts).
- The render's files under `~/Movies/agua-gdl/wrapped/`.
