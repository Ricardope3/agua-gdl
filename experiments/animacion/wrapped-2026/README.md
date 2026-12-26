# Guadalajara Wrapped 2026 (guion v4.18): state on 5 Dec 2026

Portrait film, 22 slides, 174.0 s, 5,220 frames. After render b, n3 was changed and shot alone; render c is render b with that n3 (below). Render b's brief is `PROMPT-render-b.md` (render a's, `PROMPT-render-v417.md`); the look, the moves and the tools are the `wrapped-animation` skill (`.claude/skills/wrapped-animation/SKILL.md`: «A film from a script: stills first», «The 4K render of a portrait film» and «Video in a tile»).

## What is here

- `build.py` writes `film.html` and `tiempos.json`; `--tiempos` also prints the timeline, so it is never read-only: don't run it while frames are being shot unless the film is meant to change (a reviewer ran it in the middle of render b; it wrote the same bytes). It asserts the figures it can recompute and compares each slide's words with `guion-v417/index.html`.
- `escenas-v417.js`: the scenes. `rinde(t, D, L)` there makes a traced background of L seconds last a slide of D seconds (b5c, b8); `vidAt` plays a video tile from numbered frames.
- `videos_b.py` writes the five video tiles' frames (`fotos/videos-b/`; n2 two, n3 three; render b had six); `marcas.swift` reads each frame's text and faces with Vision for it.
- `pares-referencia.json`: which moments of which reference clip each scene was put beside.

## Render c (5 Dec 2026): render b with the new n3

Asked whether to build the whole film with this n3 now or wait for his own fixes, Ricardo said «Build it now». Nothing was shot.

- **Film:** `~/Movies/agua-gdl/wrapped/pruebas/wrapped-2026-v417-4k-2026-12-05-c.mp4` (2160×3840, 30 fps, H.264, no sound, 174.0 s, 241 MB). Beside it, `wrapped-2026-v417-4k-2026-12-05-c-revision/`: `hoja-01.png` … `hoja-06.png`, `numeros-1.png` … `numeros-3.png`, `revisar.log`, `psnr.log`, `movimiento.csv`, `cuadros.md`, `clips/` (b3b, n3, b15) and two copies for viewing, `wrapped-2026-c-1080.mp4` (1080×1920, crf 20, 53 MB) and `wrapped-2026-c-720-movil.mp4` (720×1280, 1.25 Mbit/s in two passes, 27 MB: a file sent in chat may weigh at most 30 MiB, and the 1080 copy was refused).
- **Frames:** `~/Movies/agua-gdl/wrapped/cuadros/v417-4k-2026-12-05-c/`: render b's `000000.png` … `005219.png` as hard links, frames 945–1274 linked from the n3 shoot (`v417-4k-2026-12-05-c-n3/`) instead. The links take no new space: `du` over the three folders together gives this one 3.5 MiB, its own files `grano.png`, `SIN-GRANO`, `POR-JPEG.txt` (b's 922 frames less n3's 133: 789) and `huellas.txt` (this film's fingerprints from the fixed `quieto.mjs`).
- **Frames deleted (25 Dec 2026), at Ricardo's request:** the PNGs of b, c and c-n3 are gone; the folders keep `huellas.txt`, `POR-JPEG.txt` and `SIN-GRANO`. The next change shoots the whole film again. Checked first: 16 frames from eight places redrawn from this `film.html`; 14 were identical to c's and the other two (1900, 1901) are among its JPEG-fallback frames. The photos and clips it needs (`fotos/`, `guion-v417/`, `logos/`) are not in this repo: don't delete them.
- **Only n3 changed:** `film.html` differs from render b's (fcb48354) only in n3: its CSS (`.vids.tres`), its tiles in `DATA` (`n3.vids`, four to three) and its markup (`git diff fcb48354 31368f3f -- film.html`); `renderAt` sets every scene but the current one to `display: none`. Yet `quieto.mjs` against b's `huellas.txt` marked all 5,220 frames: its fingerprint held the hidden scenes' markup too. Fingerprinting only what is on show (as `quieto.mjs` does now), b's `film.html` and this one differ in frames 945–1274 alone; fingerprinted the old way, b's `film.html` today gives all 5,220 of b's recorded fingerprints. The fingerprint does not see picture files, so they were checked by date: of the files the film reads (`fotos/`, `guion-v417/`, `logos/`), only the police and smoke tiles' frames (`fotos/videos-b/n3-policia/`, `n3-humo/`, both shown only in n3) are newer than render b's first frame.
- **Checks:** `rodar-pelicula.py film.html <frames> 0 5219 --fmt png --solo-codificar --comprobar 24 --mp4 …`: 24 random frames (from 2 to 4639) redrawn alone from this `film.html` matched the folder's byte for byte; encoded in 436 s. `revisar-pelicula.py` with render b's flags: all OK (5,220 frames in the file, the folder and the timeline; 2160×3840; 30 fps; `yuv420p`; the four colour tags; the eight still stretches all declared; 370 frames decoded from the mp4 against their source frame plus grain, 38.2–49.3 dB, mean 42.3). Looked at: the six sheets (n3's three tiles at 32–42 s; every other scene as in b) and the three number sheets (every number at rest).
- **Not checked:** nobody here has watched the film at speed or looked at `clips/`; outside n3, b's 789 JPEG-fallback frames stay, a little softer in blue («Render b» below).

## After render b: n3 alone (5 Dec 2026)

Ricardo on render b's n3: «this slide with the videos doesnt show the police beating the young man, so on the left side please remove the lower left video and just have the policy brutality video take up the whole left side and clearly show the police beating the young man», then «dont render the whole thing just the one slide». He also declined the text fixes proposed after b («i don't like your fixes»; «Flags from the evidence check» below, and `.claude/rules/vetos.md`).

- **Three tiles** (`.vids.tres` in `build.py`): his police clip down the whole left column (398×820 at 1080 wide), the Colmena clip top right and the smoke bottom right (398×398 each, gap 24). The block is still 820×820, so nothing else on the slide moves and the timeline is unchanged (n3 is frames 945–1274). The tiles enter at 2.4, 2.6 and 2.8 s.
- **Police tile:** x 146–500, y 70–799 of the 576×1024 clip (render b: a 430 px square from y 90), 259 frames from 0.0 s. An officer raises a baton over the young man and swings it down at him in about the clip's frames 20–80 (n3's 3.1–5.1 s); where it lands is hidden behind helmets and shields. At frame 173 (film 1190) the clip cuts to a second shot, where another officer's baton is raised. The crop clears the watermark's two places (left, x 10–137, y 467–561, to frame 147; then bottom right, logo x 513–552, y 775–818, text x 440–574, y 820–873).
- **Smoke tile:** third now, so it enters 0.2 s earlier and has 247 frames (241 in b), 13.0–21.2 s of the march clip. ffmpeg's `scdet` (threshold 8) flags no change of shot after its frame 136, so the six added frames continue the last shot.
- **Water cannon:** out. Its frames are still in `fotos/videos-b/n3-canon/`; nothing reads them.
- **Checks:** `python3 videos_b.py n3-policia n3-humo`: the control frame showed the watermark, then all 506 frames of both tiles read clean (the run's output was not kept; the script writes `fotos/videos-b/<tile>.json` only after the control and every frame pass, and both files hold the new stretch and crop). Looked at: eight stills at 1080 wide across n3 (`quietos-1080.png` in the revision folder), every 12th frame through the beating (`golpe-1080.png`) and the police tile's frames 44–104 (`policia-44-104.png`). The 4K shoot (`rodar-pelicula.py film.html <frames> 945 1274 --fmt png --tiradores 8 --comprobar 4 --mp4 …`): 330 frames in 65 s, none hung, the 4 redrawn alone identical; encoded in 29 s. Every 4K frame with a tile at rest (1023–1274) shows the clip frame it should (`espera.py`, tile boxes from the page by `cajas.mjs`, both beside the clip; `espera.log`): police 252 of 252 and smoke 240 of 240 by correlation (0.9993 or more), Colmena 244 of 246 and the other two its own white frames between shots (156–157), matched by level. `revisar-pelicula.py` on a one-scene timeline: all OK (330 frames, 2160×3840, 30 fps, tags; 23 frames of the mp4 against frames plus grain, 38.2–46.6 dB). The child's face is blurred in the encoded frames looked at (Colmena tile frames 162, 177, 192: `colmena-nino-borroso.png`).
- **Files:** `~/Movies/agua-gdl/wrapped/pruebas/anteriores/wrapped-2026-v417-4k-2026-12-05-c-n3.mp4` (n3 only, 11 s, 2160×3840, 42 MB; moved there with render b when render c landed) and beside it `wrapped-2026-v417-4k-2026-12-05-c-n3-revision/` (the sheets and logs above, `clips/n3.mp4` at 1080 wide). Frames: `~/Movies/agua-gdl/wrapped/cuadros/v417-4k-2026-12-05-c-n3/` (`000945.png` … `001274.png`, 712 MB), linked into render c's folder.
- **Not checked:** nobody here has watched the clip at speed.

## Render b (5 Dec 2026)

Ricardo's calls on render a, all in chat on 5 Dec 2026, and what changed:

- **Intro:** ours stays (the falling drop and «Agua GDL»). The panel film is a different video; don't compare this intro with it.
- **Footer:** the Agua GDL drop in the slide's accent on every frame, so b is a full reshoot.
- **n2:** both downloaded clips play (no «▶ video» tag, no sound).
- **n3:** «10 detenidos» (his words: «Se vio el uso de fuerza excesiva por la policía y 10 detenidos denunciaron golpes dentro de Casa Jalisco»). All four tiles play video: top left his police clip (`~/Movies/agua-gdl/panel-aguagdl/policebrutality.mp4`), top right the Colmena de Mamás clip («show the video»: no other moment, no more cropping), bottom left the water cannon at the arches, bottom right the man covering his mouth. Marchers' faces stay. Children's faces are blurred. (Changed after b: «After render b: n3 alone» above.)
- **b3b:** the chart's clip runs to p×90.
- **b12b:** Verónica Delgadillo's photo is the one Ricardo sent (`fotos/cara-delgadillo-ricardo.jpg`, from `~/Downloads/veronicadelgadillo.avif`; no source on record). The cards keep our holds; b12b stays after b13.
- **b15:** 3 s (was 6), with the row «Fotos de Lemus: ComunicaciónJalisco, CC BY-SA 4.0».
- **Kept:** «orinas y heces», the length, b8's 0.9 s hold, no sound, low-resolution pictures where no larger copy of the same picture exists.

### Video tiles

`videos_b.py` writes the six tiles as numbered JPEG frames in `fotos/videos-b/<tile>/` (and `<tile>.json`: clip, start, crop, the texts Vision read, the blur boxes); `vidAt` in `escenas-v417.js` plays them; `rodar.mjs` waits for each frame's decode (`window.__listo`). Clips and frames stay out of git.

| Tile | Clip | From | Frames | Notes |
|---|---|---|---|---|
| n2 left | `videos/n2-descarga-x/n2-vallarta-norte.mp4` | 0.0 s | 166 | render a's crop |
| n2 right | `videos/n2-descarga-fb/n2-el-rosario.mp4` (IMDEC's Facebook reel) | 0.0 s | 166 | render a's crop |
| n3 top left | Ricardo's `policebrutality.mp4` | 0.0 s | 259 | crop clears both watermark places |
| n3 top right | `videos/n3-no-son-tres.mp4` | 2.9 s | 251 | crop from y 664, below a picture-in-picture (a man in a suit on orange) that reaches row 662 until 3.77 s; ends at the cut at 11.27 s. The child's face is blurred in frames 158–208 (hand-marked boxes) and a second small hooded figure at the bottom edge in 176–208. The group's name stays |
| n3 bottom left | `videos/n3-mega-marcha.mp4` | 32.6 s | 247 | water cannon at the arches, then two more shots of the clip (umbrella at 147, shield wall at 232) |
| n3 bottom right | `videos/n3-mega-marcha.mp4` | 13.0 s | 241 | the man covering his mouth from about frame 160 |

Every frame of every tile (1,330) was read with Vision (`marcas.swift`): no TikTok text or uploader name. After the render all 1,330 were read again with the hardened binary (errors reported, no frame skipped): none. The check can see the watermark: the march clip's whole frames at 13, 20 and 33 s match it, and `videos_b.py` now stops unless the 13 s frame does. In the Colmena clip's whole frames at 4, 6 and 11 s Vision reads none, and none shows in the 6 s frame (looked at). Vision's faces in the Colmena tile (70, all outside the blur boxes) were looked at one by one: all adults (the marchers and an older woman in frames 0–78, the kneeling young woman holding the blurred child in 158–175, two men at 225). Every fourth frame of each tile was looked at on a sheet, and the Colmena child's shots frame by frame. On 4K test frames 1000–1089 no tile repeats a picture: the police, Colmena and smoke tiles matched the clip frame they should show in every frame, the water cannon (a slow pan) in 16 of 17 sampled frames, its change per frame following the clip's (the skill, «Video in a tile»).

### Sharper pictures

Where a larger copy of the same picture and crop was found, `fotos/grandes/` holds it and `build.py` (`mejor`) uses it: b1-gobernador, b8-estadio-jalisco, collage 4, 5, 7, 8 and 9, cara-barboza1, cara-jauregui, cara-juarez1, cara-lemus, m/cedhj-10-2022 and m/lemus. Collage 1, 2, 3, 6 and 10, b1-agua-sucia, b3b-miravalle and m/alfaro keep render a's files.

### The render

- Film: `~/Movies/agua-gdl/wrapped/pruebas/anteriores/wrapped-2026-v417-4k-2026-12-05-b.mp4` (2160×3840, 30 fps, H.264, no sound, 174.0 s, 240 MB), moved there with its revision folder when render c landed.
- Beside it, `wrapped-2026-v417-4k-2026-12-05-b-revision/`: one frame a second (`hoja-01.png` … `hoja-06.png`); `numeros-1.png` … `numeros-3.png`, each scene where a number lands, four frames before its exit, from the mp4 (n1, n2, b7, b8, b8b, b10, b12, m2, m3, m4, m5, m6); `revisar.log`, `movimiento.csv`, `psnr.log`, `cuadros.md` (scene, start, frames); and `clips/`: b3b, n3 and b15 at 1080×1920 from the frames without grain (`*-sin-grano.mp4`), with a sheet each for b3b and n3. The number sheets, `cuadros.md` and the clips were made by hand for b; `revisar-pelicula.py` now writes them itself (`--numeros`, `--clips`: cut from the mp4, grain and all). The questions put to Ricardo before b (intro, footer, b3b's chart, the n3 tiles) are in `pruebas/anteriores/b-preguntas/`.
- Frames, kept for stitching: `~/Movies/agua-gdl/wrapped/cuadros/v417-4k-2026-12-05-b/` (7.5 GB): `000000.png` … `005219.png` without grain, and beside them `grano.png`, `SIN-GRANO`, `huellas.txt` (b's fingerprints, from `quieto.mjs` before it left hidden scenes out) and `POR-JPEG.txt`. Render c's folder links to these frames: never write over one in place. `cuadros/v417-4k-2026-12-05-b-clon-de-a/` is a copy of render a's frames made before the footer change turned b into a full reshoot; nothing reads it.

Shot with `rodar-pelicula.py film.html <frames> 0 5219 --mp4 … --fmt png --comprobar 24` and 8 shooters: first 90 test frames (1000–1089, the check of the tiles' wait), then the other 5,130 in 826 s (373 a minute). 28 captures hung in the shoot, all in its first seven minutes, and took 868 frames to the JPEG fallback; with 54 among the test frames, 922 in all, between frames 134 and 2142: b1 76, n1 172, n3 133, b5c 252, b7 134, b8 90, b8b 65. Encoding took 318 s.

Checked: `revisar.log`, all OK (run with `--quietos b8:0.9,b12b:4.2,b15:3`): 5,220 frames in the file, the folder and the timeline; 2160×3840; 30 fps; `yuv420p`; bt709 and tv range tagged; every still stretch a declared hold (b8 0.9 s; b12b's six card holds, 1.1–4.2 s; b15 3 s); 370 frames decoded from the mp4 against their source frame plus grain, 38.4–49.3 dB (mean 42.4). `--comprobar 24`: 24 frames redrawn alone, each in a fresh Chrome, identical to the folder's (the JPEG frames are left out of the draw). Two of the test frames (1030, 1031) shot again after the run from the same `film.html`: byte for byte the same. `quieto.mjs` run again after the run: the film's fingerprints match `huellas.txt`. Looked at: the six sheets; the three number sheets (`numeros-1` … `numeros-3`, the last frames where a number lands in n1, n2, b7, b8, b8b, b10, b12, m2, m3, m4, m5, m6); sheets of the b3b and n3 clips (`clips/b3b-hoja.png`, `n3-hoja.png`) and b15's last frame.

Not checked: nobody has pressed play on the whole film; the clips have no grain; the 922 JPEG-fallback frames are a little softer in the blue channel than the rest: three of them (1036, 1320, 1553) shot again losslessly read 37.8, 40.8 and 43.4 dB in blue against the new shot. The tools now fall back to lossless WebP instead (the skill).

## Render a (first full 4K render)

- Film: `~/Movies/agua-gdl/wrapped/pruebas/anteriores/wrapped-2026-v417-4k-2026-12-05-a.mp4` (2160×3840, 30 fps, H.264, no sound, 200 MB), moved there when b landed.
- Beside it, `wrapped-2026-v417-4k-2026-12-05-a-revision/`: one frame a second (`hoja-01.png` … `hoja-06.png`), the rolling numbers' last frames (`numeros-1.png` … `numeros-3.png`), `revisar.log`, `movimiento.csv`, `psnr.log`, and `cuadros.md` (scene, start, frames).
- Frames, kept for stitching: `~/Movies/agua-gdl/wrapped/cuadros/v417-4k-2026-12-05/` (6.6 GB): `000000.png` … `005309.png` without grain, and beside them `grano.png` (the grain, not a frame), `SIN-GRANO`, `huellas.txt` and `POR-JPEG.txt` (the 287 frames that came by the JPEG fallback).
- Stills from before the render: `~/Movies/agua-gdl/wrapped/pruebas/anteriores/v417-cuadros-2026-12-05/` (moved there with a). They predate the `rinde` fix, so b5c's and b8's late stills show the background a little further along than the film does.

Checked: `revisar.log`, all OK (run with `--quietos b8:0.9,b12b:4.2,b15:6`): frame counts (file, folder and timeline: 5,310), size, 30 fps, `yuv420p`, bt709 and tv range tagged, every still stretch a declared hold, 376 frames decoded from the mp4 against their source frame plus grain (39.5–49.4 dB). The shoot's `--comprobar 24`: 24 frames redrawn alone, identical to the folder's. Looked at: the six sheets, and the final hold of twelve scenes where a number lands (`numeros-1` … `numeros-3`: n1, n2, b7, b8, b8b, b10, b12, m2, m3, m4, m5, m6). The first check's log, run before the timestamp fix and without `--quietos` (2 FALLA, both explained by those), is in `pruebas/anteriores/wrapped-2026-v417-4k-2026-12-05-a-revisar-primero/`.

Stood still on purpose: 0.9 s of b8 before the scan, b12b's card holds (1.1–4.2 s), b15 (6 s, «sin animar» in the guion).

## Flags from the evidence check

From the check of the press figures and the ASEJ page on 5 Dec 2026, read from live pages and the archives in `research/wrapped-2026/`; the n3 count, the 10 mil, the Telediario date, the portal's wording and ASEJ's p. 67 were read twice. None of these is changed in b. After b, Ricardo declined the text fixes proposed for 1–7 («i don't like your fixes», 5 Dec 2026): the copy stays as written; don't raise them again (`.claude/rules/vetos.md`). 9 and 10 were put to him in chat on 5 Dec 2026 as decisions, not fixes; he has not answered them.

1. **n3, «10 detenidos denunciaron golpes dentro de Casa Jalisco»:** no source counts 10 detainees reporting beatings inside Casa Jalisco. For 11 Oct: 39 detained (state government, CNDH), «al menos 50» (organizations, Animal Político, 12 Oct); detainees «denunciaron golpes y amenazas … así como presuntas agresiones dentro de Casa Jalisco», no count (Animal Político, 15 Oct); «Al menos 10 personas denunciaron ante la FGR» torture and arbitrary detention (SDP Noticias, 26 Oct, whose lead says «Al menos dos»). Ten detained is the official count of the second march, 18 Oct (Uno TV, 19 Oct; Milenio, 20 Oct: reading notes in `research/transparency/public-sources/lecturas-agentes-2026-11-02/`).
2. **n3, «10 mil personas»:** the state government's figure, «alrededor de 10 mil» (Animal Político, 12 Oct).
3. **n2, «En marzo, investigadores de la UdeG encontraron»:** Telediario (19 Mar) dates the press conference (18 Mar), not the samples.
4. **b5c and b13, «los cortes en 4 de cada 10 casas»:** the portal that gives the 40 % says the cuts «No serán cortes totales» (rationing is lower pressure). SIAPA's claim is its claim; the site says «cortes» throughout.
5. **m3's footnote cites «Milenio, mar. 2026»;** b15 doesn't list it.
6. **m4, «cobró»:** ASEJ's p. 67 says «Recaudado (ingresos)», all income, not only bills; the subtraction and the 94.6 % are ours.
7. **m4, «su propio plan decía que su equipo estaba obsoleto»:** not checked. The line is SIAPA's *Plan Institucional* (2022 and 2024 editions, FODA: «Infraestructura, equipo y herramientas con alto nivel de obsolescencia», per `.claude/worktrees/siapa-gasto/experiments/siapa-gasto/README.md`); the PDFs are online and were not downloaded. b15 doesn't list it.
8. **b3b, «orinas y heces»:** kept by Ricardo; SIAPA says only «descargas»; the guion's note points to UNAM theses that nobody here has read.
9. **b12b's photos:** Barboza's (La Crónica, 20 Oct) and Juárez Trueba's (Telediario, 18 Mar) are the articles' photos, not confirmed to show them (guion note); Delgadillo's is Ricardo's, no source on record; only Lemus's are credited in b15.
10. **Video tiles:** the second blurred figure in the Colmena tile (176–208) is our call, not Ricardo's.

## To change a scene

```sh
python3 build.py
node ../../../.claude/skills/wrapped-animation/herramientas/quieto.mjs film.html tiempos.json <huellas-new.txt> <huellas-before.txt>   # prints the frames that changed
# move those frames out of the frames folder (never write over one: render c's frames are hard links to b's), then:
python3 ../../../.claude/skills/wrapped-animation/herramientas/rodar-pelicula.py film.html <frames folder> 0 5219 --mp4 <out.mp4> --fmt png --comprobar 24
python3 ../../../.claude/skills/wrapped-animation/herramientas/revisar-pelicula.py <out.mp4> <frames folder> tiempos.json <out folder> --quietos b8:0.9,b12b:4.2,b15:3 \
    --numeros n1,n2,b7,b8,b8b,b10,b12,m2,m3,m4,m5,m6 --clips b3b,n3,b15
```

Render c's fingerprints are `huellas.txt` in its frames folder: pass that file as `<huellas-before.txt>`. Render a's and b's were written before `quieto.mjs` left hidden scenes out, so they compare only with each other. `quieto.mjs` does not see a change to the CSS alone or a tile's frames re-made by `videos_b.py` (same file names): move that scene's frames out by hand. To make the next render as a new folder of links instead, as render c was, link the frames only: `rodar-pelicula.py` rewrites `SIN-GRANO` and `grano.png` in place, so they must be the new folder's own files. If a scene changes length, every later frame shifts: rename the kept frames by the shift before shooting, or shoot the film again (about 14 minutes of shooting and 5 of encoding). A change to a video tile: `python3 videos_b.py <tile>` first, then look at the new frames.

## In git and not

In git: `build.py`, `escenas-v417.js`, `film.html`, `tiempos.json`, `pares-referencia.json`, `videos_b.py`, `marcas.swift` and this README; the tools are in the skill's `herramientas/`.

Not in git, so a clean clone neither builds nor shows the film's pictures:

- Third-party pictures and clips, listed in the repo's `.gitignore` (the repo is public, and a child is in the Colmena tile's frames, blurred): `fotos/` (with `fotos/grandes/` and the tiles' frames in `fotos/videos-b/`), `videos/`, `preview/` and `guion-v417/` (the script page and its pictures). `videos/marcas.txt` holds the uploaders' names that `videos_b.py` looks for in every frame, one a line; without it the script stops. `film.html` points at `fotos/`, `guion-v417/` and `logos/` by relative path; it embeds none of them. Ricardo's police clip and Delgadillo photo are outside the repo (`~/Movies/agua-gdl/panel-aguagdl/`, `~/Downloads/`).
- Files other sessions wrote: `logos/`, `datos.json` and `datos.py`, the briefs (`PROMPT-*.md`), the earlier scripts (`guion*`), the source notes (`fuentes-*.md`), `poblacion*`, `escenas.js` and `comparar-guion-boceto.py`.
- What `build.py` reads outside this folder as it stood on 5 Dec 2026: the skill's `plantilla.html` and `web/datos/siapabot-reportes.json`, both with changes not yet committed (with the committed versions it stops: the JSON has no `cuatro` block, the template no scan or crate tables), and the SIAPA spending table in the gitignored `.claude/worktrees/siapa-gasto/` (the −32.6 %, −81 % and 19 % asserts).
- The render's files under `~/Movies/agua-gdl/wrapped/`.
