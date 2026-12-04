# Next agent: Guadalajara Wrapped 2026 (state 4 Dec 2026)

## 4 Dec: the film is built and rendered once

- `build.py` asserts the repo figures and writes `film.html` from the skill's template plus `escenas.js`: 18 scenes, 95.8 s, 2,874 frames at 30 fps. Run `python3 build.py`, then `node --check` on its scripts.
- Ricardo approved the script and the render after his notes of 3–4 Dec: b3b's headline and chart are one step, the photo is captioned «Planta 1 Miravalle», the SIAPAbot logo shows during b8's scan, and the intro's gradient circle is now the Agua GDL drop (`fotos/logo-aguagdl.svg`, copied from `web/logo.svg`), which falls, squashes and springs back.
- A full render exists from the cloud session (Linux Chromium, fallback font instead of Helvetica Neue, no audio). It was sent in chat and is not in the repo. The final render has to run on the Mac (`rodar-rapido.py`), output to `~/Movies/agua-gdl/wrapped/`. To change one scene, re-render only its frames (cuadros printed by `build.py`) and re-encode.
- `guion.md` is now generated from `guion.html` (BEATS and SUGS); the section below that calls it out of date is stale.
- Still open: length (95.8 s vs ~75 s; cutting b10 was proposed), questions p1, p3–p6, p8, p10, p12, and the checks listed under «Open» below. Not done: a `verificador` pass on the press figures; the auditor's leads on b7's «23 oct–19 nov» (municipal lists start 15 Oct) and 29,332 being the low end of 29,332–29,917.

## 3 Dec: the script stage

Pick up the script for «Guadalajara Wrapped 2026»: a vertical 1080×1920 video, about 75 s long, for teenagers, in the `wrapped-animation` skill's look. Ricardo reviews it on a private artifact page and sends his notes from it. Start the session in `~/agua-gdl` and read `AGENTS.md`, `.claude/rules/vetos.md`, `.claude/rules/evidence.md` and `.claude/skills/wrapped-animation/SKILL.md`.

## Where things are

- **Review page:** https://claude.ai/artifact/1Yg5kL2sEACLXGEt3hZfeY, version 19.
  - Read it with Artifact `read` before every publish, because another session has published to it before.
  - The live page inlines every image as a data URI. The local `guion.html` uses relative paths: `fotos/`, `preview/` and `../../../web/fuentes/`.
- **Local copies:** `experiments/animacion/wrapped-2026/`.
  - `guion.html` is current and matches the page.
  - `guion.md` is **out of date**: it is still at the order before the 3 Dec notes. Rewrite it from `guion.html`.
  - Also here: `poblacion.py` and its output `poblacion-10.json`, `fotos/` (the photos, faces, logos and the b5c collage) and `preview/` (template frames).
- **How to republish:**
  1. Read the live page. The tool saves the full HTML to a file; copy that file to the scratchpad.
  2. Apply each edit to both that copy and `guion.html`. The edits are line-based on the `BEATS` lines (`  { id: "bX", ... }`), the `MOCK` lines (`  bX: ["lav|cor|lim|neg", "<html>"]`), the `PREV` captions and the id list in `prevImg`. In the publish copy, images are base64 data URIs.
  3. Pull the `<script>` out of both files and run `node --check` on it.
  4. Screenshot with headless Chrome: `--window-size=900,10000`, then crop with `sips`.
  5. Publish the copy.
- **Nothing is committed.** The repo is on branch `research/chirps-mexico` and other sessions are editing. Commit by path only, author `soporte@aguagdl.com`, no AI trailer.

## Slide order now

b1 (title, photos) → b7b → b12b → b3b → b4 → b5a → b5b → b5c → b7 → b8 → b8b → b9 → b10 → b11 → b12 → b13 → b14 → b15. b2, b3 and b6 were removed.

## Decided on 3 Dec

Ricardo decided:
- No photo credits are needed.
- Every slide has a gradient.
- b7b uses **2.3 millones** in Jáuregui's name. La Razón, 14 Oct 2026, re-read on 3 Dec: «afectarán a dos millones 300 mil personas que viven en 627 colonias». The slide says «afectaría», never «se quedaron sin agua».
  - The CEA gives no count of people.
  - Our 1.18 millones (people in colonias with 10+ complaints, census 2020) stays in the source notes, and so does his own math, about 890 mil.

Other choices made on 3 Dec:
- The b12b title asks «¿Quién decide sobre tu agua?»; it never says «responsables». Each sticker says only what is documented. Delgadillo's quote is on Telediario, 24 Jul 2025. Juárez Trueba is «despedido» (N+ headline «Destituyen»).
- b7: 29,332 complaints, counted once (`siapabot-reportes.json` «distintos», lower bound). The SIAPAbot counts by municipio are on the slide.
- b8: Monumental, 371, counting only the SIAPA channel. The Estadio Jalisco photo is the background, and the slide says «junto al», because it isn't checked whether the stadium is inside the colonia.
- b8b: Lomas de la Primavera, 463, which is 533 minus 70.

## 3 Dec, later (version 20)

- Ricardo resent his v4 notes on v19 and said they still apply. In reply, every slide in the sketch was restyled to the skill: all text in the slide's accent, footer as a round mark plus the address. b4 became template cards with ramp tabs naming the outlet. b5c is a mosaic of 10 photos from /fotos with no watermark (`fotos/collage-1…10.jpg`). b12b is a ruled list with faces. The SIAPAbot and GuaZap logos were cropped. b8b's logos sit on white plates; 24/7, Visores and 070 are text plates, because no official logos were found. b3b reads «proviene de orinas y heces humanas».
- b7b: Ricardo chose again to keep Jáuregui's 2.3 millones, not a CEA figure.

## Open: check before it ships

1. **b3b «orina y heces humanas».** The only source is UNAM theses found by search; none was opened. Find and read a source and cite it, or soften the line.
2. **Barboza and Juárez Trueba faces.** These are the lead photos of the La Crónica (20 Oct) and Telediario (18 Mar) articles. Nobody has confirmed the man shown is each of them.
3. **b8b's 463 is a subtraction.** Check whether `reportes` can count the same complaint on two channels. Zapopan's list ends 4 Nov and SIAPA's 19 Nov.
4. **b4 «sticker from the source».** I read this as coloured stickers with the outlet named on each. Ricardo hasn't confirmed it.
5. **b8: Estadio Jalisco against the colonia Monumental.** Do a point-in-polygon test against `web/colonias_siapa.topo.json`; `poblacion.py` has the functions.
6. **b12b in the sketch:** the sticker texts overlap. b7b version 19 wasn't screenshotted.
7. **Rewrite `guion.md`.** Then do an adversarial review with `verificador` on the claims and `auditor` on the files, then commit.
8. **Questions on the page still unanswered:** p1, p3–p10 and p12. p2 is answered: b7 now uses 29,332.

## Rules that bit here

- Quote only what you read on the page this session. A summary or a subagent's report is a lead, not a fact.
- A source's claim stays its claim: «según el SIAPA», «según el director».
- No sarcasm, and no causation unless a source states it.
- Don't defend an earlier number: re-check the source. Ricardo rejected the 2.3 million first («the government lies») and then chose it with the name attached.
