Build Agua GDL's panel film, a 5:15 presentation video, from the script Ricardo approved on 29 Nov 2026: v1 of https://claude.ai/artifact/CmRWBwQdf3YfUpJ2Lei5ja. Its source is `experiments/animacion/panel-aguagdl/guion.html`, sha256 `65b16b304f434a68bd83864fbf0d0cf7fc7d34bacae97e430d1f8f73ed528e6b`, the `BEATS` array. He approved it in chat without notes («approved, do the animation»). Use the `animacion` skill (steps 2–4) and follow `AGENTS.md`, `.claude/rules/evidence.md`, `.claude/rules/vetos.md` and `.claude/rules/experiments.md`. Work in `~/agua-gdl`.

You share `main`'s checkout with Ricardo and other sessions. Create files only in `experiments/animacion/panel-aguagdl/` and in a temp folder outside the repo. Edit nothing else, commit nothing, stash nothing, switch no branch.

## The piece
- **Purpose.** Ricardo presents Agua GDL on a panel on Thursday 3 Dec 2026 and speaks live over this video. It is projected in a room to an audience from Guadalajara. It must also make sense muted.
- **Format.** Horizontal, 1920×1080, 30 fps, 5:15 (9,450 frames), H.264, no audio.
- **Readable from the back of the room.** Body text at least 40 px and captions at least 28 px at 1080p. Each scene's text stays up long enough to read in silence.
- **Output.** `~/Movies/agua-gdl/panel-aguagdl-v1.mp4`. Put its contact sheet and `motion.csv` beside it, named like the films already there (`nestle-agua-v1-hoja.jpg`, `nestle-agua-v1-motion.csv`).
- **Working files.** They stay in `experiments/animacion/panel-aguagdl/`, never in `web/`. Frames go in a temp folder outside the repo (182 GB were free on 29 Nov). Delete them once the encoded file passes step 3.
- **Start from the latest film.** Copy `experiments/animacion/nestle-agua/plantilla.html` (the stage, `renderAt(t)` and the beat table `G`) and its `build.py` (fills the data and asserts every number).
  - Don't edit `nestle-agua/` or `tlajomulco-amoniaco/`: both hold uncommitted work.
  - Their stage is vertical (1080×1920); this one is horizontal.
- **Shooting.** `.claude/skills/animacion/shoot.sh` hardcodes `--window-size=1080,1920`. Shoot with a copy in the film folder set to `1920,1080`. Don't edit the skill's tools.

## Look
- Use the site's shared Talavera look; `vetos.md` allows no off-brand styles:
  - paper `#fbfaf6`, ink `#14213d`, cobalt `#1d3f9e`, highlighter yellow `#f2c84b`;
  - italic serif headlines, the double rule and the logo `web/logo.svg`.
- Take fonts and tokens from the site's own pages (`web/index.html`, `web/reportes.html`), not from memory.
- Use orange `#d95926` where the script names orange (b05's strike-through, b06, b09). b20's map uses the site's own ramp from `web/reportes.html`.

## Beats
- **The 30 scenes are the `BEATS` rows.**
  - `t`: start and end.
  - `texto`: what is on screen, exactly as written.
  - `que`: what the picture does.
  - `fuente`: the source and pin. It never goes on screen.
- **No retyping.** `build.py` reads every `texto` straight from `guion.html` and checks its sha256 against the approved one above.
  - Markup: `<b>` is the scene's headline, `<br>` a line break, `<span class='que'>` a caption or date (smaller, muted), `<span class='nc'>` a placeholder (see below).
  - If the hash differs, stop and report. A wording change goes back through Ricardo.
- **Frames before building.** Set exact frames in `G` from `t` first (×30), then build. Every element gets an end frame. Exits run shorter than entrances.
- **The time ruler.** It runs 13 Oct to 3 Dec along the bottom from b07 on, as b07's `que` says. b07, b10, b12, b13 and b22 add their markers.
  - Stage 3's 16 Oct marker sits before stage 2's 18 Oct, because the three stages started the same week. Keep the scene order and the numbering as written.
  - Where a `que` leaves one thing alone on screen (b11, b30), say whether the ruler stays.

## Placeholders and open inputs
- **b30's Instagram handle.** b30 shows `Instagram: <span class='nc'>[tu usuario]</span>` because Ricardo hasn't given his handle.
  - Build it with the placeholder. `build.py` prints a warning while it is there.
  - If the handle reaches you from Ricardo, or from the session that started you, re-render scene 30 alone and re-encode.
  - Never invent a handle.
- **b28's slides.** The only carousel on record as published is Ciudad Granja's, seven slides: `.claude/worktrees/carrusel/experiments/carrusel/out/21-ciudad-granja/01.png`–`07.png`, on branch `carrusel-instagram`.
  - Use three of them. Read from that worktree and write nothing there.
  - If Ricardo names other published slides, use those.
- **SIAPA's page may change on 2 Dec.** Crónica (18 Nov) reports a third pump starting «entre el 2 y 3 de diciembre».
  - Add no line about it: new wording goes through Ricardo first.
  - Report how long scene 5 takes to re-render on its own.
- **No presenter mode.** Ricardo didn't take up the suggested page that advances scene by scene, so build only the video.

## Privacy and what the picture may show
- **Ricardo.** His name appears only as b02 writes it. Nothing else about him: no photo, employer, email, address or account names.
- **Likenesses.** No real person's likeness anywhere.
- **b16.** Its comment column has no names or profile photos. It uses lines without legible text, or real comments from `web/publicaciones.json` exactly as written. Invent nothing.
- **b18.** Its cards show only the comment, the colonia and the date.
- **Platforms.** No Telegram, Meta, Facebook, X, TikTok or Instagram logos or interfaces. b08's phone and b16's column are generic drawings.
- **Logos.** Only those of public bodies the film names, from their official sites or files Ricardo provided. `experiments/animacion/tlajomulco-amoniaco/logos/` and its `logos.md` hold the ones already gathered and where each came from.
- **b21's thumbnails.** Use photos from `web/fotos.json` as /fotos publishes them.
  - Blur every face and licence plate.
  - Credit each tile as /fotos credits it.
  - Leave out any tile you can't be sure is clean.
- **b27's oficios.** Use the crops already published on /tlajomulco, with no data on who asked.
- **b25's chart.** Draw only per-day values the site already publishes with their source. If it publishes none, show the 34 and the dashed line at 45 only.
- **Maps.** Geography comes only from the repo's data (`web/colonias_siapa.topo.json`, `web/zones.json`), never drawn by hand.
  - Mark no address (b02).
  - b04's map is not a count of 627; its `que` says why.
  - Never show b26's 9,828 beside the map's 2,383, because they aren't counted the same way.

## Facts, sources and checks
- **The ledger.** `cobertura-2026-11-29.md`, beside this file, gives every line's source, pin and how it was read. It has one row per line, then the paraphrase test, the figures table and the not-checked list. Read it whole before building.
- **Asserts.** `build.py` asserts every number on screen from the raw file the ledger names, and fails the build on any mismatch.
  - Read repo files at commit `e905f4d0` (`git show e905f4d0:<path>`), the state the script was checked against.
  - Report any figure that the current file would change; Ricardo decides whether to update it.
  - At least these:
    - b04: 627. b06: 94 of 627, which rounds to 15 %.
    - b05: «Desde el 4 de noviembre». The old pattern runs to 3 Nov inclusive: `api/data/rotation.json` `previous`, `api/internal/rotation/rotation.go:175–177`.
    - b09: 16 Oct 2026 is a Friday and 19 Oct a Monday, zone 6's days in `previous`.
    - b15: 2,383 (`historico`) and 3 (`total`), from the API snapshot taken 29 Nov 13:30. It is saved as `datos/api-v1-reportes-2026-11-29.json`; don't refresh it, because the date on screen is 29 Nov.
    - b17 (2,113, 282, 826) and b20 (2,562, 420, 252): from `web/publicaciones.json`, counted as the ledger says. b20's are the landing's figures, by colonia and postal code.
    - b21: 244 and 66, from `web/fotos.json`.
    - b24: 173, 36, 49, 73 and 100, from `research/transparency/mis_solicitudes-2026-11-27b.xls`. The ledger splits the 100 into three statuses. Reception dates are dd/mm/yyyy strings: parse them before you compare or sort.
    - b25: 45 and 100, 36, 49, and 51 = 100 − 49. The 34 is «nuestra lectura» of a chart, so assert only that the text says so.
    - b26: 9,828, from 15 Oct to 4 Nov, in `web/datos/zapopan-reportes.json`.
    - b29: 12, from `web/correcciones.html`.
- **Quotes.** Every quote on screen is a substring of its archived source as written, with its accents, capitals and spelling.
  - b18's comments keep their own spelling and spacing: «dias», «tizate», «chapalita inn», «SIN AGUA .».
  - `research/transparency/evidence/refs.py check` was not run on these quotes. Run it if it fits, and remember it ignores capitals and accepts OCR errors.
- **Not checked in the planning session:**
  - Mural's and Meganoticias' article texts. Both pages answered 403, so the words rest on `web/publicaciones.json`.
  - The Facebook threads, not re-opened.
  - Meta's terms on automated collection. b16's line is kept as Ricardo approved it.
  - Meta closing the WhatsApp account (b08), which rests on `AGENTS.md` alone.
  - When SIAPA's page changed «2 a 3» to «3 a 4».
  - If you can check one of these, do it and report.
- **Fetches.** Plain curl only: no spoofed user agent or referer, and never past a CAPTCHA or a bot wall. Ask Ricardo before you download a file.

## Process
Follow the skill.
1. Write the frame table first.
2. Shoot about 12 stills and check them for overlaps, empty stretches and text off-frame. Cover each stage, b04's map, the ruler, b08's and b12's phone, b09's calendar strip, b15's counter, b19's gate, b25's three columns and b27's two oficios.
3. Do the full render in the background: 9,450 frames, about an hour at 8 in parallel by the skill's earlier timing. Count the PNGs and re-shoot any missing.
4. Encode with `encode.swift`.
5. Run step 3 on the encoded file:
   - a bump in `motion.csv` for every planned move;
   - no hold over 0.5 s that the frame table doesn't plan;
   - a read of the contact sheets against the ledger, line by line, with every implied claim the picture adds in the ledger.

The muted watch by someone outside the project still needs Ricardo.

## Report back
- The video's path and length, and the contact sheet.
- Every check with its number: asserts, quotes matched, motion bumps, holds.
- Which sources you re-read and which you didn't.
- What is still open, starting with b30's handle.
- Anything that could not be done as written.

Commit nothing. Touch nothing in `web/`, `research/` or the carousel worktree. Ricardo presses play before anything is shown.
