# Prompt: make the 4K film render faster

**Done 2 Dec 2026, night:** `herramientas/rodar-rapido.py` won (about 6× faster shooting at 4K on b26m). Numbers in `~/Movies/agua-gdl/panel-aguagdl/banco/resultados.md`; how to use it in the `wrapped-animation` skill, «16:9 and long films». Kept below for the record.

> **Moved 2 Dec 2026, 22:00:** frame folders now live in `~/Movies/agua-gdl/panel-aguagdl/cuadros/` (all but `frames-wrapped-v2-4k`, left at the top while the benchmark reads it), old wrapped videos in `anteriores/wrapped/`, tests in `pruebas/`. The latest film is `panel-aguagdl-wrapped-v5-4k.mp4` (v4's droplet waves, m02/m03 without the SIAPA chart cutout); stitch new frames against `cuadros/frames-wrapped-v5-4k/`. No 720p previews: Ricardo doesn't need them.

Paste this to the next agent. Start it in `~/agua-gdl`.

---

Make the panel film's 4K render faster. Ricardo thinks the grain is the bottleneck. Settle it with measurements, adopt what wins, and fold it into the tools and the skill. **Don't re-render the whole film to prove it.** Test on the benchmark frames and at most one scene.

## Where things stand (2 Dec 2026, evening)

- The film is `experiments/animacion/panel-aguagdl/film-wrapped-v3.html` (314 s, 9,420 frames, 3840×2160), built by `herramientas/wrapped.py film-wrapped-v3.html` from `film.html` (`build.py`), `herramientas/wrapped.css` and `herramientas/wrapped.js`. `film-wrapped.html` is still v2's (306 s).
- Output: `~/Movies/agua-gdl/panel-aguagdl/panel-aguagdl-wrapped-v3-4k.mp4`. Its frames are in `frames-wrapped-v3-4k/`: hard links into `frames-wrapped-v2-4k/` and `frames-wrapped-v3-4k-nuevos/`. Keep all three folders.
- **Tonight's numbers**, measured on this Mac:
  - `shoot.sh` (one Chrome per frame, CPU) runs eight in parallel at 65–85 frames a minute: about 2 h for the whole film.
  - Two 4K `libx264 -crf 18` encodes of about 9.3k frames each, run in parallel, took 12 min (19:54–20:06).
  - `rodar-h.mjs` (one Chrome for many frames) is about 3× faster per frame, but at 4K it hangs on most frames.
- **The hang:**
  - It's the full-size grain: the `#grain` canvas (1920×1080, CSS `opacity: .10; mix-blend-mode: overlay; image-rendering: pixelated`). With the grain hidden, or with neither opacity nor blend, frame 600 shoots. With either one, it hangs.
  - Tried tonight, all still hang: a 512-px tiled background, a capture without clip, `--force-device-scale-factor` in place of the emulation, and no emulation at all.
  - `shoot.sh` also hung on 3 of 9,180 frames (2121, 4420, 7076).
  - Read `.claude/skills/wrapped-animation/SKILL.md`, «16:9 and long films».
- **The grain is static:** `wrapped.js` draws it once with `rnd(42)`, and nothing moves it. That's why it can be added after the shoot.
- Nothing is committed. Commit only if Ricardo asks (author soporte@aguagdl.com, no AI trailer, name the files).

## The benchmark (already written; it was running at 20:10)

`herramientas/banco/banco.py` and `herramientas/banco/rodar-x.mjs` (`rodar-h.mjs` with `GPU=1`, `FMT=jpeg`, per-frame timing and a grain dump).

`python3 herramientas/banco/banco.py [variants]` shoots the same 16 frames at 4K, four shooters in parallel. The frames cover every part of the film, including the ones that hung (600, 2121, 3401, 7076). It compares each variant with the v2 frames by PSNR. It writes `~/Movies/agua-gdl/panel-aguagdl/banco/resultados.md`.

| Variant | What it does |
|---|---|
| `base` | `shoot.sh`, the reference time |
| `cpu` | `rodar-h` as it is (expected to hang) |
| `gpu` | Chrome with `--use-angle=metal --enable-gpu-rasterization --ignore-gpu-blocklist` and no `--disable-gpu` |
| `singrano` | grain hidden; the grain added afterwards by ffmpeg (`blend=all_mode=overlay:all_opacity=0.1` in `gbrp`, with the page's own grain canvas scaled to 4K by nearest neighbour) |
| `singrano-jpeg` | the same, saving JPEG |
| `gpu-singrano` | GPU and no grain |
| `codifica` | `libx264 -crf 18` against `h264_videotoolbox -q:v 65` on 300 frames: time, size and PSNR |

1. **Read `resultados.md` first.** If it's missing or partial, the run was cut short: rerun the missing variants. It refuses to run while an encode is going. Don't run it during any shoot either, or the timings are worthless.
2. **Check the script before trusting it.** It was written in a hurry and hasn't run to the end yet. Things that could be wrong:
   - The ffmpeg overlay order. In CSS overlay the backdrop decides the branch, so the frame must be ffmpeg's first (top) input.
   - Whether the GPU flags actually reach the GPU (`INFO=1` prints the WebGL renderer).
   - Whether a variant that hangs leaves the rest of its frames unshot (it does; the count shows it).

## What to decide

1. **Is the grain the bottleneck?** Compare the per-frame time of `singrano` with `cpu`/`base`, and say whether hiding it ends the hangs.
2. **Does ffmpeg's grain match the page's?** PSNR of `singrano-granado` against the v2 frames: `inf` means identical, above about 45 dB is invisible. If it doesn't match, fix the blend (order, colour space, rounding) before anything else, and look at a 100 % crop.
3. **Does the GPU help, and does it change the picture?** GPU canvas drawing can differ slightly from CPU. A changed look counts against it unless Ricardo accepts it, so show him a crop.
4. **JPEG or PNG**, and **the hardware encoder** for drafts only (it looks worse at the same size; the panel copy stays on `libx264 -crf 18`).

## If a faster path wins

- Make it the path in `herramientas/rodar-todo.py`, or a new `rodar-rapido.py`; keep the old ones working. Ideally:
  - shoot without grain;
  - add the grain in the same ffmpeg command that encodes: the image sequence and `-loop 1 -i grano-4k.png` through `blend` in `filter_complex`, then `format=yuv420p`, one pass, no second set of PNGs.
- Prove it on one scene (for example b26m, frames 5190–5429 of v3). Compare its frames with `frames-wrapped-v3-4k/` by PSNR, and time it. Then stop. A full render is Ricardo's call, with the time stated.
- Update `.claude/skills/wrapped-animation/SKILL.md` (16:9 section: commands, measured rates, what didn't work), `.claude/skills/animacion/SKILL.md` step 4, and `experiments/animacion/panel-aguagdl/PROMPT-arreglos-wrapped.md` and `PROMPT-ondas.md` (their «Shooting at 4K» parts), so the next render uses it.
- If nothing wins, say so with the numbers, and leave `shoot.sh` as the 4K path.

## Rules for this job

- **Don't sink time into the hang.** If a path hangs, record it and move to the next one. On 2 Dec an hour went into debugging it, and Ricardo said it was costing money.
- **Another agent may be changing the waves background at the same time** (`PROMPT-ondas.md`). It owns `wrapped.js`, `wrapped.css` and the film files. You own the shooting tools, `banco/` and the skills' render sections. Don't rebuild `film-wrapped*.html` yourself: build test copies under other names, and delete them after.
- **Frames are hard-linked between folders.** Never write into `frames-wrapped-v2-4k/` or `frames-wrapped-v3-4k/`: Chrome and ffmpeg overwrite in place, which would change every film sharing those files. Shoot into a new folder.
- Report what's measured and what isn't, and what's committed (nothing unless asked).
