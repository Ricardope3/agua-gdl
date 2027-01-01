# Next agent: render b of «Guadalajara Wrapped 2026» (written 5 Dec 2026)

Render a is the first full 4K render of guion v4.17: `~/Movies/agua-gdl/wrapped/pruebas/wrapped-2026-v417-4k-2026-12-05-a.mp4` (2160×3840, 30 fps, 177.0 s, 5,310 frames, no sound). Make render b from it:

- fix what Ricardo saw when he watched a (section 0);
- settle the open items he decides;
- make the pictures sharper.

Change scenes and reshoot only the frames that changed. Don't rebuild the film from scratch.

Start the session in `~/agua-gdl` with `/wrapped-animation`. Read these first, all the way through:

- `AGENTS.md`, `.claude/rules/vetos.md`, `.claude/rules/evidence.md`
- `.claude/skills/animacion/SKILL.md`
- `.claude/skills/wrapped-animation/SKILL.md`, especially «A film from a script: stills first» and «The 4K render of a portrait film»
- `.claude/skills/wrapped-animation/referencia.md`
- `experiments/animacion/wrapped-2026/README.md`: render a's state and the commands to change one scene
- `experiments/animacion/wrapped-2026/PROMPT-render-v417.md`: the brief for render a.
  - Its «Decisions to keep» still bind.
  - Its «Render» section names the panel film's tools. Use the skill's own tools instead (`seis.py`, `junto.py`, `quieto.mjs`, `rodar-pelicula.py`, `revisar-pelicula.py`).

## 0. Ricardo's notes from watching render a (5 Dec 2026)

His four notes, in his words, each with what it needs. They come before everything below.

### Note 1: the Agua GDL logo, in the intro and in the footer

> «the intro circle is supposed to be the logo agua gdl dropping with an expressive animation like the first version of the gdl wrapped video, the lower left corner circle also doesn't have the agua gdl logo»

- **The script asked for it.** b1's `texto` opens «Marca Agua GDL». Render a put the template's gradient badge and «2026» there instead (`build.py`, `DATA.b1.mark`).
- **The logo:** `web/logo.svg`, the blue drop with «GDL» (viewBox `297 183 500 726`). The same drop is drawn inline in the panel film's intro (`experiments/animacion/panel-aguagdl/film.html`, scene `b01`).
- **«The first version of the gdl wrapped video»** is most likely the panel film in this look:
  - first: `~/Movies/agua-gdl/panel-aguagdl/anteriores/wrapped/panel-aguagdl-wrapped-v1-4k.mp4` (2 Dec 2026);
  - last: `~/Movies/agua-gdl/panel-aguagdl/panel-aguagdl-wrapped-v6-4k.mp4` (3 Dec).
- **Its intro:**
  - The drop appears at about 0.3 s, with «Agua GDL» and «aguagdl.com» under it.
  - Waves open above and below.
  - In v6 they are rings spreading from the drop: `gota()` with the `GOTA` values Ricardo set, in `experiments/animacion/panel-aguagdl/herramientas/wrapped.js` («how a droplet makes waves when hitting a body of water»).
- **The drop never falls in those versions.** On contact sheets of v1, v2, v3, v4 and v6 (5 Dec), it fades in where it sits. «Dropping with an expressive animation» may ask for more than those versions did.
- **Ask before building:** send him one 30 fps strip of that intro beside a sketch of ours, and ask which he wants. A possible sketch:
  - the drop falls and lands;
  - the template's blur clears and its colour sweep plays over it;
  - the rings open from where it lands.
- **Footer mark:** `#foot i` in `plantilla.html` (l. 64) is a plain 100 px circle in the accent. Put the drop there in the slide's accent, one colour, as the skill's logo rule says (change only the SVG's fill). Send him a still before you render.

### Note 2: the n2 tiles should play, without the «▶ video» tag

> «all of the images you tagged as videos should actually be playing instead of just having the word video, remove the video text and just play a small clip of the actual video»

- **What to change:** n2's two tiles carry «▶ video» (`build.py`, `DATA.n2.vids[].tag`; drawn at `escenas-v417.js` l. 139). Remove the tag and play a short, muted clip of each video in its tile.
- **The files aren't on disk.** Only the thumbnails are (`web/fuentes/c12f6038b0d5.jpg`, `8371820b1f5d.jpg`). The sources, from `fuentes-v45.md` l. 34–35:
  - Vallarta Norte's post on X, 21 Oct: https://x.com/vallartanortesl/status/2113075712299278820
  - IMDEC A.C.'s reel on Facebook, 6 Nov: https://www.facebook.com/reel/1103822975756103

  Ask him for the files, or for his OK to download them; give each one's name, source and size.
- **Permission:** neither owner has given it (`fuentes-v45.md` l. 91). He knew when he asked for them to play: don't raise it again.

### Note 3: the ammonia chart is cut at the end

> «why is the amoniaco chart kind of cutting at the end?»

- **The cause,** found in the code on 5 Dec:
  - A clip rectangle reveals the line. It starts at x = −2 and grows to `p × 86` (`escenas-v417.js` l. 149), so at full width it ends at x = 84.
  - The data run to x = 86 (`build.py`, `grafica()`, `W = 86`). January 2026's peak sits at x = 84.8 and February's 3.01 mg/L at x = 86.
  - So the line stops partway up its rise to the peak, below the peak's dot, and February never shows.
- **The fix:** grow the clip to the whole width plus the stroke: `p × 90`, so it runs from −2 to 88.
  - The line then reaches the dot and ends at February's 3.01 on the right edge (the last row of `web/datos/siapa-dg-135-2026-amoniacal.csv`).
  - Look at b3b's last frame at full size, and send it to him: the line will now end going down after the peak, not on it.

### Note 4: the mega marcha tiles should play, with his police clip

> «in the mega marcha slide you also didn't play the videos, i clipped the policy brutality video the way that i like in policebrutailty.mp4»

- **Play all four n3 tiles as video.** The guion's bracket already calls them «recuadros de video». Sources (`fuentes-v45.md` l. 54–59 and 312–315):
  - `videos/n3-mega-marcha.mp4`, the attendee's video: tile 1 (about 11 s), tile 3 and tile 4 (about 19.5 s).
  - `videos/n3-no-son-tres.mp4`: tile 2 (8.3–10.3 s).
- **His clip:** `~/Movies/agua-gdl/panel-aguagdl/policebrutality.mp4`: 9.55 s, 287 frames, 576×1024, with sound. Police in helmets and shields swing batons at the crowd by a fence.
  - It is the start of `videos/n3-mega-marcha.mp4`. Its first frame matches that video's first frame (53.8 dB), and its last matches the video at about 9.53 s (53.9 dB). The frames in between were not compared.
  - Use it as he cut it, for the police tile (tile 3, now `n3/policia.jpg`, which shows shields and a water cannon).
  - Ask in the same message as section 1 whether he meant another tile.
- **Check every frame of every clip, not only the still:**
  - **The TikTok watermark** carries the uploader's username and must stay out. It moves: it sits top left in the first seconds of `n3-mega-marcha.mp4`, then lower right. Crop or cover it frame by frame. His clip has it too.
  - **The child's face** in tile 2 stays blurred in every frame, with a blur that follows the face. Look at every frame at full size.
  - **The man in tile 4:** his face may show in the frames around 19.5 s.
- **Sharpness:** these clips are small. `n3-mega-marcha.mp4` and his clip are 576×1024; `n3-no-son-tres.mp4` is 1080×1920.

### Playing video in a frame-exact render (notes 2 and 4)

A suggestion, untested here:

1. Cut each clip to its frames with ffmpeg at 30 fps, cropped and scaled to twice the tile's stage size.
2. Keep them beside the videos, out of git.
3. Have the scene show the frame `floor(local t × 30)` as an image.

A `<video>` element seeked frame by frame may not land on the exact frame. Whether the headless Chrome these tools drive decodes H.264 was not checked.

Either way, a frame must depend on its time alone: `rodar-pelicula.py --comprobar` redraws random frames alone and compares them byte for byte. Then `quieto.mjs` lists n2's and n3's frames as changed, and only those get reshot.

## 1. His calls: ask them together, in one message, before building

1. **n3, «11 detenidos»:** there is no source. The guion page marks it «[sin fuente todavía para el 11]». The brief for a says it stays at his request.
   - Figures found during render a, from search snippets only (not checked): 39 detained (government), 7 before a judge, «al menos 10» complaints to the FGR.
   - If he wants a source, use `buscador`, then `verificador`.
2. **n3, tile 2** (`guion-v417/n3/nino.jpg`, from the Colmena De Mamás clip, which will now play): there is no permission. The page's name shows, and the child's face is blurred. Tile 4 (`n3/cubre-cara.jpg`) shows part of a man's face. Ask which he wants:
   - get permission;
   - crop or blur more;
   - replace the tile.
3. **b3b, «orinas y heces»:** no source that anyone has read.
   - The guion page's notes name a lead: a UNAM thesis (ru.dgb.unam.mx, TES01000689929), said to put urine at about 75 % of the nitrogen. Nobody has opened the PDF. Not checked.
4. **Length:** the 177 s timeline is ours. The first briefs aimed at about 75 s (`PROMPT-render.md` l. 5, `guion.md` l. 4). The audience is teenagers (`PROMPT-siguiente.md` l. 3). Ask whether 177 s stands, or what to cut.
5. **b12b's place:** ORDEN puts it after b13, but its note says it opens the story.
6. **Settled on 5 Dec:** the n2 and n3 tiles play (section 0, notes 2 and 4).
7. **The Ocotlán pumping plant fact:** undecided, and not in the script.
8. **Stills kept on purpose in a:**
   - b8: 0.9 s before the scan.
   - b12b's card holds: 1.1–4.2 s each. The template's own holds are 0.57–0.97 s (`referencia.md`).
   - b15: 6 s, «sin animar» in the guion.

   Ask whether they stay.
9. **Sound:** render a has none. Ask whether b needs a track, and whose.

## 2. Sharper pictures: do this without asking

Several pictures are smaller than the space they fill at 4K. Pixel sizes (`sips`, 5 Dec 2026):

| Picture | Pixels |
|---|---|
| `fotos/cara-lemus.jpg` | 230×230 |
| `fotos/cara-barboza1.jpg`, `cara-delgadillo.jpg`, `cara-jauregui.jpg`, `cara-juarez1.jpg` | 240×240 |
| `guion-v417/m/lemus.jpg` | 240×240 |
| `guion-v417/n2/*.jpg` and `n3/*.jpg` | 240×300 to 480×480; these become video clips (section 0) |
| `fotos/b1-gobernador.jpg` | 250×333 |
| `fotos/b3b-miravalle.jpg` | 400×400 |
| `fotos/collage-*.jpg` | 480–672 px wide |

How to fix them:

1. For each picture, measure the width it is shown at on the 1080 px stage. At escala 2, it needs twice that in pixels.
2. Get a larger copy of the same picture from the same source: `fuentes-v45.md` and each beat's `fuente`.
   - Never swap in a different picture without his OK.
   - Keep the crops render a used.
3. **Any new copy of `nino.jpg` gets the child's face blurred again** before anyone sees it. Look at it at full size.
4. Pictures and video stay out of git: the repo is public.

**The JPEG frames.** 287 frames of render a came through the JPEG fallback, because Chrome hung on PNG captures once the collage's photos were in: frames 1297–1568 and 1905–1919 (`POR-JPEG.txt` in the frames folder). At 4K, JPEG loses the blue channel (39–40 dB even at quality 100).

- Untested idea: pictures scaled to their shown size may stop the hangs.
- Try it on a 90-frame test of b5c.
- If the hangs stop, reshoot those 287 frames as PNG. If not, keep the JPEG frames and say so.

## 3. Motion: what render a's checks could not see

- The numeric checks pass a frame that sits one place off inside a slow scene. Nobody had watched a in play before Ricardo did.
- **Scenes with a reference clip:** for every scene you change, put 30 fps strips of the move beside the clip (`junto.py`; «Check against the reference» in the skill).
- **Scenes without one** were judged by eye only: b3b, n3, b7, b8b, b11, m1, m4, m5, m6, b15. Send Ricardo a short clip of each one you change before the full render.
- **Kept different from the reference on purpose in a.** Change these only if he asks:
  - The grid is 5/6 size and sits under the logos and the question.
  - The flown-in photo is 54 % of the width, not 63 %.
  - The colour bands are dimmed behind the footer.
  - The collage has 10 photos and no title.
  - The year chips are grey pills.
  - The tunnel's fog is a less saturated lime.

## 4. Making b without reshooting the film

The frames are in `~/Movies/agua-gdl/wrapped/cuadros/v417-4k-2026-12-05/`: 6.6 GB of grain-free PNG (the 287 JPEG-fallback frames are stored as PNG too), with `huellas.txt` (render a's fingerprints).

1. **Copy a's frames folder for b first.** Use `cp -c -R` (APFS clones: near-instant, no extra space; the disk had 64 GB free on 5 Dec 2026), so render a can still be re-encoded.
2. **Shared template:** `.claude/skills/wrapped-animation/plantilla.html` is shared with other sessions. Render a was built from the file as it stood at 2 Dec 2026, 19:12.
   - Before you build, `stat` it.
   - After you build, diff the head of the new `film.html` against a's.
   - If the template changed under you, find out what changed and ask Ricardo before shooting. A change there can touch every scene.
3. **Build and reshoot:**
   - `python3 build.py`. It asserts the figures and stops on a script word missing from the film.
   - `quieto.mjs` with a's `huellas.txt` as its last argument (the fingerprints before). It prints the frames whose fingerprint changed.
   - Move those frames out of b's folder.
   - `rodar-pelicula.py … --fmt png --comprobar 24`.
   - `revisar-pelicula.py … --quietos` with the stills he kept.

   The exact lines are in the README.
4. **If a scene changes length,** every later frame shifts. Rename the kept frames by the shift before shooting, or shoot the whole film again (about 15 min of shooting and 5 of encoding in render a).
5. **Look at the result:**
   - every contact sheet;
   - the last frame of every rolling number;
   - the stills of every scene you changed, beside the clip.

## 5. Before showing, filing or committing

- **Sources:** run `verificador` on the press figures (n1, n2, n3, b5c, m3, b12b) and on the ASEJ page behind m4. Nobody opened them for render a; the film's words were only compared with the guion page.
- **Filing:**
  - The new film goes in `~/Movies/agua-gdl/wrapped/pruebas/` as `wrapped-2026-v417-4k-<date>-b.mp4`, with its `-revision/` folder beside it.
  - In the same step, move a and its revision folder to `pruebas/anteriores/`.
  - Keep a's frames folder.
- **Committing:**
  - The session that made render a was committing its source on `skill/cartel-japon` when this was written: `build.py`, `escenas-v417.js`, `film.html`, `tiempos.json`, `pares-referencia.json`, `README.md`, and the skill's new tools. Check `git log -- experiments/animacion/wrapped-2026` and `git status` before you edit.
  - Commit by path, author `soporte@aguagdl.com`, no AI trailer. Check `git log -1 --format=%ae`.
  - Run `auditor` on the changed files first.
- **Finishing:**
  - Update the README's state section for render b.
  - Fold what you learn into the skill.
  - End by saying what is rendered and where, what is committed, and what isn't checked.
