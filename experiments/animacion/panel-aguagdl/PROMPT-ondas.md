# Prompt: change the waves gradient in the panel film

> **Moved 2 Dec 2026, 22:00:** frame folders now live in `~/Movies/agua-gdl/panel-aguagdl/cuadros/` (all but `frames-wrapped-v2-4k`, left at the top while the benchmark reads it), old wrapped videos in `anteriores/wrapped/`, tests in `pruebas/`. The latest film is `panel-aguagdl-wrapped-v5-4k.mp4` (v4's droplet waves, m02/m03 without the SIAPA chart cutout); stitch new frames against `cuadros/frames-wrapped-v5-4k/`. No 720p previews: Ricardo doesn't need them.

Paste this to the next agent. Start it in `~/agua-gdl`.

---

Ricardo wants changes to the waves gradient, the coloured ripple bands behind the text, in the panel film's wrapped look. **He'll describe the changes himself; ask him if they aren't in your conversation.** Make them, show him stills, then reshoot only the scenes that use the waves and stitch them into v3. **Don't re-render the whole film.**

## Where things stand (2 Dec 2026, evening)

- The film is `experiments/animacion/panel-aguagdl/film-wrapped-v3.html` (314 s, 9,420 frames, 30 fps, 3840×2160).
  - It's built by `python3 experiments/animacion/panel-aguagdl/herramientas/wrapped.py film-wrapped-v3.html` from `film.html` (written and asserted by `build.py`), `herramientas/wrapped.css` and `herramientas/wrapped.js`.
  - Edit the sources and rebuild; never edit the built HTML. Build your version as `film-wrapped-v4.html` (`wrapped.py film-wrapped-v4.html`), so v3's file stays as it is.
- Output: `~/Movies/agua-gdl/panel-aguagdl/panel-aguagdl-wrapped-v3-4k.mp4`, with `-cuadros.md` beside it.
- v3's frames are in `~/Movies/agua-gdl/panel-aguagdl/frames-wrapped-v3-4k/`: hard links into `frames-wrapped-v2-4k/` and `frames-wrapped-v3-4k-nuevos/`. Keep all three folders.
- Ricardo checks the video himself. Show him stills of the changed backgrounds before the 4K shoot, but don't run visual reviews he didn't ask for.
- Nothing is committed. Commit only if he asks (author soporte@aguagdl.com, no AI trailer, name the files).

## Where the waves are drawn

- **`bgRipple(pal, t)`** is the band drawing itself: band shapes, speed, blur.
  - It lives in `.claude/skills/wrapped-animation/plantilla.html` (around line 318), which `wrapped.py` reads (`PLANT`).
  - That file is the skill's template, shared with the vertical wrapped films. For a change only the panel film needs, override it in `wrapped.js` rather than editing the template, unless Ricardo wants it everywhere.
- **`drawRGB` and `ONDEO` in `herramientas/wrapped.js`** (from about line 18): the panel's extra warp. Ricardo asked for it on 2 Dec («more wave like and expressive»).
  - The bands' vertical offset: `dv = .045·sin(k(1.2u − .22O)) + .02·sin(k(2.7u + .37O) + 1.3) + c·.03·sin(1.4O)`.
  - The horizontal: `u + .015·sin(k(.8v + .15O))`.
  - `ondea(t, f)` turns it on for a background.
- **The three wave backgrounds** (`FONDO`, about lines 40–42 of `wrapped.js`):
  - `ondas`: lavender, with the opening entrance, `bgRipple(PAL.lavender, t)`;
  - `ondas2`: lavender, already open, `1.9 + vaYviene(t, 6)`;
  - `ondasC`: coral, already open.
  - Colours are in `PAL`. `SIN_MASCARA` keeps the waves unmasked (full height).
  - `LADO = { b16: 1 }` turns b16's waves 90° onto the left side, with a mask that rotates with the canvas: `to top` is the right on screen.
- **Which scene gets which background:** `CFG` in `wrapped.js`.

## The scenes that use the waves (v3 numbering, from `cuadros.md`)

| scene | background | seconds | frames |
|---|---|---|---|
| b01 | ondas | 0–6 | 0–179 |
| b02 | ondas2 | 6–16 | 180–479 |
| b04 | ondasC | 16–24 | 480–719 |
| b06 | ondasC | 32–40 | 960–1199 |
| b16 | ondasC (side) | 74–82 | 2220–2459 |
| b20 | ondasC | 102–112 | 3060–3359 |
| b22 | ondas2 | 118–122 | 3540–3659 |
| b24 | ondas2 | 122–130 | 3660–3899 |
| m02 | ondasC | 201–219 | 6030–6569 |
| m03 | ondasC | 219–229 | 6570–6869 |
| m06 | ondas2 | 253–263 | 7590–7889 |
| b30 | ondas2 | 306–314 | 9180–9419 |

That's 3,240 frames, about 40–50 min with `shoot.sh` at 4K, or about 7 min with `rodar-rapido.py`. If the change touches only one background, shoot only its scenes. Re-read `CFG` before you shoot, in case scenes were reassigned.

## Steps

1. **Get Ricardo's changes**, one by one if he sends them that way. Read `.claude/rules/vetos.md`:
   - no slide push between scenes;
   - keep the shared look;
   - on 2 Dec he asked for animated gradients on every background and more expressive waves; don't undo either.
2. **Preview cheaply.** `rodar-h.mjs` works fine at escala 1 (1080p): `node herramientas/rodar-h.mjs <abs path to film-wrapped-v4.html> <outdir> <framesfile> 1`. For motion, shoot a few seconds of one scene at 1080p and encode a short clip. Send Ricardo one still per changed background, plus the clip if the change is about motion. Wait for his OK.
3. **Check what else moved.** Render a few frames of scenes that *don't* use the waves from both `film-wrapped-v3.html` and `film-wrapped-v4.html` at escala 1, and compare them with ffmpeg `psnr`. They must read `inf`. If not, your change reached other scenes: either fix it, or add those scenes to the shoot.
4. **Shoot at 4K.**
   - Use `herramientas/rodar-rapido.py` (proven 2 Dec on b26m: about 500 frames a minute at 4K, six times `shoot.sh`; read the skill's 16:9 section first). Its frames have no grain: to link into an older (grained) folder, pass `--granar <new folder>` and link from there; never mix the two kinds.
   - If it fails, fall back at once to `shoot.sh`, eight at a time, in the background:
     `SCALE=2 caffeinate -dis xargs -P 8 -n 1 sh $P/shoot.sh $P/film-wrapped-v4.html <new folder> < list.txt`
   - Don't try `rodar-h` at 4K: it hangs on the grain. Check the frame count every few minutes while it runs.
   - If the count stops a few short of the end, a frame hung: `pkill -f 'screenshot=<folder>/00<frame>'` and shoot that one again.
5. **Stitch.**
   - **Shoot into a new folder** (for example `frames-wrapped-v4-4k-nuevos/`). Never write into `frames-wrapped-v2-4k/` or `frames-wrapped-v3-4k/`: their files are hard links, and Chrome or ffmpeg overwriting one in place changes every film that shares it.
   - Make `frames-wrapped-v4-4k/` from hard links (`os.link`): the new frame where you shot one, otherwise v3's frame at the same number. Lengths don't change, so the numbers line up.
   - Check: 9,420 files, all over 10 KB.
6. **Encode** `ffmpeg -framerate 30 -i <dir>/%06d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart ~/Movies/agua-gdl/panel-aguagdl/panel-aguagdl-wrapped-v4-4k.mp4` (about 6–12 min).
   - Copy `cuadros.md` beside it as `-cuadros.md`.
   - `ffprobe`: 314.0 s, 9,420 frames, 3840×2160.
   - Never overwrite v2, v3 or `panel-aguagdl-v6-4k.mp4` (the panel's fallback).
   - Files over 30 MB reach Ricardo only in the desktop app. For his phone, also make a 720p preview under 30 MB.

## Finish

- Say what changed, which scenes were reshot, what's checked (count, duration, resolution, the `inf` check on untouched scenes) and what isn't (the look: Ricardo's call).
- Say what's committed: nothing, unless he asked.
- Add anything new to `.claude/skills/wrapped-animation/SKILL.md`, and a line to `.claude/rules/vetos.md` if he rejects something.
- Another agent may be working on render speed (`PROMPT-eficiencia.md`). It owns the shooting tools and `banco/`; you own `wrapped.js`, `wrapped.css` and the film files.
