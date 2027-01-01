# Next agent: render «Guadalajara Wrapped 2026» (written 3 Dec 2026)

**Superseded on 5 Dec 2026 by `PROMPT-render-v417.md`**, which renders guion v4.17.

Turn the reviewed script into the video. It is vertical, 1080×1920 at 30 fps, about 75 s long, and uses the `wrapped-animation` skill's look.

Start the session in `~/agua-gdl`. Before anything else, read:

- `AGENTS.md`
- `.claude/rules/vetos.md`
- `.claude/rules/evidence.md`
- `.claude/skills/animacion/SKILL.md`
- `.claude/skills/wrapped-animation/SKILL.md`: read all of it, including «Known gaps» and the 16:9 notes. It is the spec for every move and timing.

Ricardo's standing complaint is that styles drift from the reference. Open the reference clips in `~/Movies/agua-gdl/wrapped/referencia/` (`INDICE.md` lists them) before you build a scene, and copy the template's moves instead of inventing new ones.

## Where things are

- **Script:** `experiments/animacion/wrapped-2026/guion.html`.
  - It matches the review page, https://claude.ai/artifact/1Yg5kL2sEACLXGEt3hZfeY, version 21.
  - Each slide's text and source are in `BEATS`, and its sketch is in `MOCK`.
  - The sketches show layout and wording only. Motion, timing and backgrounds come from the skill, not from the sketches.
- **Out of date:** `guion.md`. Rewrite it from `guion.html`.
- **Context:** `PROMPT-siguiente.md`, which holds the decisions of 3 Dec and the open checks.
- **Data:** `datos.py` → `datos.json`, `poblacion.py` → `poblacion-10.json`, `web/datos/siapabot-reportes.json`.
- **Pictures:** `fotos/` holds the faces, the collage photos `collage-1…10.jpg`, the logos, `b1-*`, `b3b-miravalle.jpg` and `b8-estadio-jalisco.jpg`.
  - The logos are already cropped.
  - Zapopan's logo is grey on transparent: put it on a white plate.
  - Zapopan 24/7, Visores Zapopan and Teléfono 070 have no official logo, so show them as text plates.
- **Template:** `.claude/skills/wrapped-animation/plantilla.html`, with seven scenes on a 48.5 s timeline and `window.renderAt(t)`.
  - Copy it to `experiments/animacion/wrapped-2026/film.html`.
  - Write a `build.py` that fills `DATA` from the repo's data and asserts every figure. The pattern is `experiments/animacion/tlajomulco-amoniaco/build.py`.

## Slide order and the template scene to use

| Slide | Accent | Template scene / move |
|---|---|---|
| b1 | lav | Mark intro (title «Guadalajara Wrapped 2026», the two photos as tiles) |
| b7b | lav | Rolling number, portrait in a circle (Jáuregui) |
| b12b | cor | Ruled list, a face in a circle on each row |
| b3b | cor | Statement + chart + Miravalle circle (new scene) |
| b4 | lav | Cards: black face, ramp tab naming the outlet |
| b5a | lim | Statement |
| b5b | lim | Rolling number |
| b5c | lim | Collage (10 photos) |
| b7 | lav | Rolling number + logo plates |
| b8 | lav | Grid scan → fly-through, Estadio Jalisco photo |
| b8b | lav | Rolling number + logo plates |
| b9 | cor | Ruled list |
| b10 | cor | Crate, three changes |
| b11 | lav | Statement |
| b12 | cor | Rolling number |
| b13 | lav | Ruled list |
| b14 | lim | Closing statement and button |
| b15 | neg | Sources, monospace, no animation |

Use the times on each beat in `guion.html` as a starting point; the move durations in the skill's table take precedence.

## Decisions to keep

- **b7b:** «2.3 millones», credited to Ismael Jáuregui (La Razón, 14 Oct 2026). The slide says «afectaría», never «se quedaron sin agua». Ricardo confirmed this twice on 3 Dec.
- **No slide push.** Scenes fade in place (`vetos.md`, 2 Dec).
- **Copy:**
  - No sarcasm, and no causation unless a source states it.
  - A source's claim is credited to the source.
  - The slides speak about the city, never «tú escuchaste».
- **Photos:** no photo credits are needed (Ricardo, 3 Dec).

## Open: say these before calling it done

1. **b3b «orinas y heces humanas»:** no source has been read. Find one and read it, or tell Ricardo.
2. **Barboza and Juárez Trueba faces:** these are the lead photos of press articles, and nobody has confirmed they show those two men.
3. **b8b's 463** is 533 minus 70. Check whether a complaint can count on two channels.
4. **b8:** is the Estadio Jalisco inside the colonia Monumental? Run a point-in-polygon test against `web/colonias_siapa.topo.json`; `poblacion.py` has the functions.
5. **b4:** Ricardo hasn't confirmed that the cards are what he meant by «sticker from the source».
6. **The «Preguntas» on the review page:** p1, p3–p10 and p12 are unanswered. Ricardo hasn't approved the whole script («ok»). Ask him before a full render, not after.

## How to render (from the skill)

- **Stills first.** `node .claude/skills/wrapped-animation/herramientas/rodar-x.mjs film.html <scratch> <frames> 1`, six frames per scene, tiled with ffmpeg `tile=2x3`. Show Ricardo the stills before shooting at 4K.
- **Shoot only what changed.** Use `herramientas/rodar-rapido.py film.html <new folder> <from> <to> --mp4 <out.mp4>`. Take the hang fallback at once (`shoot.sh`); never debug the hang.
- **Watch long jobs.** Put a deadline on every long step and check background jobs every few minutes. Run long shoots under `caffeinate -dis`.
- **Encode.** Use `libx264 -crf 18` and tag the colours with bt709 / tv. Look at the last frame of every rolling number.
- **Outputs.** Tests go in `~/Movies/agua-gdl/wrapped/pruebas/`; move older renders to `pruebas/anteriores/` and keep only the newest. The finished video goes in `~/Movies/agua-gdl/`. Neither belongs in the repo.
- **After each round,** shoot one frame per second of the whole film and look at all of it.

## Commits

- The repo is on branch `research/chirps-mexico`, and other sessions are editing it. Commit by path only, author `soporte@aguagdl.com`, with no AI trailer.
- Before you commit, run `verificador` on the figures and claims and `auditor` on the files.
- End by saying what's committed, what's rendered and where, and what isn't checked.
