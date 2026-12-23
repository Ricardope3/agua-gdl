---
paths:
  - "experiments/animacion/**"
  - "experiments/canal-youtube/**"
  - "experiments/carteles/**"
  - "experiments/folleto/**"
  - "experiments/fuentes/**"
  - "experiments/logo/**"
  - ".claude/skills/animacion/**"
  - ".claude/skills/cartel-japon/**"
  - ".claude/skills/guiones/**"
  - ".claude/skills/wrapped-animation/**"
---

# Rendering happens in a cloud session (Ricardo, 23 Dec 2026: his laptop gets hot and slow)

- **What counts:** shooting frames or stills of a film, poster or card with headless Chrome, encoding or re-encoding video, and test renders of either. Not `scripts/shot.mjs` or opening a page with `?play`.
- **In a session on the laptop:** don't render, not even a short test. Commit what the render needs and push it to a branch, not `main` (a push there deploys `web/`), then start a cloud session for it (the Agent tool with `isolation: "remote"`) or tell Ricardo to open one. Name the branch, the command and the frames.
- **In a cloud session:** run `scripts/nube.sh` first. It puts Chrome and ffmpeg where the tools look for them and lists the missing fonts. The skills' commands run without `caffeinate`, which is Mac-only. The machine seen on 23 Dec had 4 cores, so use at most 4 shooters (`--tiradores 4` in `rodar-pelicula.py`, `xargs -P 4`), and no Metal, so no `GPU=1`.
- **Fonts:** the cloud machine has no Mac fonts. `nube.sh` installs TeX Gyre Heros (`experiments/fuentes/`, free; Ricardo's choice) and pages that ask for Helvetica Neue get it with no edit. It has only regular and bold: weight 500 comes out regular, 800 and 900 bold. Don't splice cloud frames with text into a film shot on the Mac: the lettering changes mid-film, so shoot it whole. Avenir Next, Georgia, Menlo and others have no stand-in (`nube.sh` lists the ones checked): Chrome draws another font and reports nothing, so don't render a piece that uses one; tell Ricardo. On 23 Dec those were wrapped-2026's `.mono` text (b15), nestle-agua, estilo-dia, the folleto, `cartel-japon` and two of the guiones templates.
- **Files outside git aren't there:** `~/Movies/agua-gdl/` (references, takes, earlier frames) and wrapped-2026's `fotos/` and `videos/`. List what a render needs before starting it. Third-party pictures and clips never go in this public repo; ask Ricardo how to send them.
- **The exception, Mac-only steps:** whatever compiles Swift (`armar.py`, so every Día video, `videos_b.py`, `parcial.py`, `frames.swift`, `encode.swift`) or calls `sips` (scripts of the folleto, `canal-youtube`, `filtro-grano` and the panel film). They can't run in the cloud as written. Ask Ricardo before each one runs on the laptop, and encode with ffmpeg instead of `encode.swift`. Scripts that need zsh fail in the cloud until it is installed.
- **Finish by sending the video** to Ricardo in the session: the machine and its files are erased later. Renders stay out of the repo.
- **Tested on 23 Dec 2026:** `gradientes.py render` with loop 1 (no text), 240 frames at 1080 × 1920 to mp4 in 54 s; ten stills of the wrapped `plantilla.html` with TeX Gyre Heros, where `REVISAR=1` found no overlap or overflow. Not tested there: 4K, `rodar-pelicula.py`, `cartel-japon`, the folleto.
