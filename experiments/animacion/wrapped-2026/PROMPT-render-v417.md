# Next agent: render «Guadalajara Wrapped 2026» from guion v4.17 (written 5 Dec 2026)

Use `/wrapped-animation` to turn the reviewed script into the video: vertical, 1080×1920, 30 fps. This replaces `PROMPT-render.md` (3 Dec), which describes v4.1 and an older slide order.

Start the session in `~/agua-gdl`. Read these first, all the way through:

- `AGENTS.md`
- `.claude/rules/vetos.md`
- `.claude/rules/evidence.md`
- `.claude/skills/animacion/SKILL.md`
- `.claude/skills/wrapped-animation/SKILL.md`, including «Check against the reference», «Designing a new background» and «Known gaps»
- `.claude/skills/wrapped-animation/referencia.md`

## Look at the reference videos carefully, before and while you build

Ricardo's standing complaint is that our scenes drift from the reference. Read the reference frame by frame; don't build from the skill's prose alone.

- **Reference clips:** `~/Movies/agua-gdl/wrapped/referencia/`
  - `INDICE.md` lists each clip, its source and the times of every move.
  - The clips are `01-marca-intro.mp4` … `11-tunel-anos.mp4`: mark intro, grid scan and fly-through, ruled list, ring background, petal background, collage, crate, card pack, card swipe, final reveal and year tunnel.
- **Long originals:** `~/Downloads/ScreenRecording_12-02-2026 *.MP4` and `~/Downloads/2d927ad2….MP4`. `INDICE.md` gives their checksums. Cut a new clip with `.claude/skills/wrapped-animation/herramientas/cortar.sh` when a scene needs a moment that isn't cut yet.
- **For every scene, before you write it:**
  - Open the matching clip.
  - Pull frames at its native rate with ffmpeg, and lay out contact sheets (`herramientas/hoja.sh`, `mosaico.py`).
  - Write down the timings you see.
- **After you build it:**
  - Put your stills beside the reference at the same moments (`herramientas/comparar.sh`, `par.sh`, `medir.sh`).
  - Fix what differs before you show Ricardo.
  - Send him the side-by-side, not only your frame.
- **Not ours to copy:** the app's name, logo, typeface, sentences or artwork. The form is ours to copy; the content is Guadalajara's water and our sources.

## The script

- **Live review page:** https://claude.ai/artifact/1Yg5kL2sEACLXGEt3hZfeY, version 1796454080-48c4 (v4.17).
- **Local copy of that version:** `experiments/animacion/wrapped-2026/guion-v417/index.html`, with the media it loads (`logos/`, `m/`, `n2/`, `n3/`).
  - `experiments/animacion/wrapped-2026/guion.html` beside it is the old v4.1. Don't build from it.
- **Inside the page:**
  - `BEATS`: each slide's screen text (`texto`), its notes (`.que`) and its sources (`fuente`).
  - `MOCK`: each slide's 9:16 sketch, which shows layout and wording only.
  - `TM`: the year-tunnel slides.
  - `ORDEN`: the slide order.
- **Wording:** the screen text in `texto` is final wording. Motion, timing and backgrounds come from the skill and the reference.
- **Change log:** `fuentes-v45.md` has every change from v4.5 to v4.17, with the checked source for each claim.
- **Guardrail:** `python3 experiments/animacion/wrapped-2026/comparar-guion-boceto.py <page>` compares script and sketch. Re-run it if you touch the page.

## Slide order (ORDEN) and the move to use

| Act | Slide | Accent | Move (skill table) |
|---|---|---|---|
| 1 El agua se fue ensuciando | b1 | lav | Mark intro: «Guadalajara Wrapped 2026» |
| | n1 | cor | Rolling number (1,502 turbid-water reports) |
| | n2 | cor | Rolling number (UdeG turbidity, ~40 against a limit of 3) |
| | b3b | cor | Chart + photo in a circle (new scene) |
| | n3 | lim | Date + four video tiles, 2×2, 76cqw (new scene) |
| 2 Por eso, el agua se fue | b5c | lim | Statement over neighbours' photos (collage) |
| 3 La gente lo reportó | b7 | lav | Rolling number + logo plates |
| | b8 | lav | Grid scan → fly-through |
| | b8b | lav | Rolling number + logo plates |
| | b9 | cor | Two ruled lists, one per municipio |
| | b10 | cor | Crate |
| 4 Y las quejas se quedaron ahí | b11 | lav | Statement |
| | b12 | cor | Rolling number |
| 4b El SIAPA en los años de MC | m1 | lav | Statement + portrait in a circle (Lemus) |
| | m2–m5 | cor, lim, lav, cor | Year tunnel: 2019 (photo), 2022, 2024 (donut), 2025 (bars shrinking to 19 %) |
| | m6 | lav | Statement |
| 5 Lo que sigue | b13 | lav | Ruled list «Tu 2026 en 5 líneas» |
| | b12b | cor | Card pack, one card per person |
| | b15 | neg | Sources, monospace, no animation |

## Decisions to keep

- **No slide push:** scenes fade in place (vetos, 2 Dec).
- **Backgrounds:** simple forms at the top and bottom, like the petals; no text or icons in them (vetos, 5 Dec; `experiments/animacion/glifos-mayas/README.md`).
- **Movimiento Ciudadano framing:** the party is named in m1–m6, and Lemus's and Alfaro's faces are shown. It stays (vetos, 4 Dec). Nonpartisan means no party owns us.
- **Quotes:** screen text uses “ ”, not « ».
- **b15:** lists only the sources of what is on screen.
- **n3:**
  - Ricardo's own words, no footnote.
  - The frames are cropped to leave out the TikTok watermark, which carries the uploader's username.
  - «11 detenidos» stays at his request.
- **b13 line 1:** «Llegando a 2026, SIAPA recorta la inversión a obra pública: −81 % de 2018 a 2025». The figure is m5's.

## Where the data and media are

- **m2–m5 figures:** `.claude/worktrees/siapa-gasto/experiments/siapa-gasto/`, on branch `claude/jolly-euler-6tnit5`. Use `analisis.py` and `salida/estado_analitico_reales.csv`.
- **Other figures:** each beat's `fuente`, plus `datos.py` → `datos.json` and `poblacion.py` in `experiments/animacion/wrapped-2026/`.
- **Asserting figures:** write a `build.py` that asserts every figure from these files. The pattern is `experiments/animacion/tlajomulco-amoniaco/build.py`.
- **Photos and logos:** `experiments/animacion/wrapped-2026/fotos/` and `guion-v417/`.
- **n3 video:** `videos/n3-mega-marcha.mp4` (an attendee's TikTok). `videos/n3-no-son-tres.mp4` is the Colmena De Mamás clip; see open item 2.
- **Template:** `.claude/skills/wrapped-animation/plantilla.html`, with `window.renderAt(t)`. Copy it to `experiments/animacion/wrapped-2026/film.html`.

## Open: tell Ricardo before a full render

1. **n3's «11 detenidos»** has no source yet. The page marks it «[sin fuente todavía para el 11]». The figures we found are 39 detained (government), 7 before a judge, and «al menos 10» complaints to the FGR, the last from a search snippet only.
2. **n3's child frame** (`n3/nino.jpg`, from Colmena De Mamás) has no permission to use.
3. **b3b's «orinas y heces»** has no source that anyone has read.
4. **Timings are stale.** The `t` fields don't add up: several say «—», and b12b says «8–14 s» but sits second to last. Propose a timeline from the skill's move durations and get Ricardo's OK.
5. **b12b's position.** Its note says it opens the story, but ORDEN puts it after b13. Ask which.
6. **From the 3 Dec prompt, not checked since:**
   - Barboza's and Juárez Trueba's faces are unconfirmed.
   - b8: is the Estadio Jalisco inside colonia Monumental?
   - b8b's 463.

   Check `PROMPT-siguiente.md` and `fuentes-v45.md` before you raise them again.
7. **Ocotlán pumping plant fact:** Ricardo hasn't decided whether to use it. It isn't in the script.

## Render (the skill's «Build» and «16:9 and long films» sections)

- **Tools:** the render tools are in `experiments/animacion/panel-aguagdl/herramientas/`: `rodar-x.mjs`, `rodar-rapido.py` and `rodar-h.mjs`.
- **Stills first:** six frames per scene with `rodar-x.mjs … 1`, tiled `2x3`, beside the reference. Show Ricardo before any 4K shoot.
- **Shoot only what changed.** Take the hang fallback at once. Put a deadline on every long step, run long shoots under `caffeinate -dis`, and check background jobs every few minutes.
- **Encode:** `libx264 -crf 18`, bt709 / tv. Look at the last frame of every rolling number.
- **Outputs:**
  - Tests go in `~/Movies/agua-gdl/wrapped/pruebas/`. Keep only the newest render there; move older ones to `pruebas/anteriores/`.
  - The finished film goes in `~/Movies/agua-gdl/`. Neither belongs in the repo.
- **After each round,** take one frame per second of the whole film and look at all of it.

## Commits

- `experiments/animacion/wrapped-2026/` is untracked. `~/agua-gdl` is on `skill/cartel-japon`, with other sessions' uncommitted work.
- Ask Ricardo which branch this goes on. Commit by path only, author `soporte@aguagdl.com`, with no AI trailer, and check `git log -1 --format=%ae`.
- Before committing, run `verificador` on figures and claims and `auditor` on the files.
- End by saying what's committed, what's rendered and where, and what isn't checked.
