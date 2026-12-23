---
name: animacion
description: Learn motion from a reference video and build animations for Agua GDL — UI transitions on the site (CSS) or short explainer videos (animated maps, collage, storyboard scenes). Use it when Ricardo sends a video or a post with one and says «aprende esta animación», «haz algo así», «anímalo», or asks for an animated map, a motion graphic, a transition or an explainer video.
---

Arguments: a reference (video file, or a post with one) and what to animate. Either may be missing.

A reference is a model for the form. The subject is always Guadalajara's water and Agua GDL's data (`.claude/rules/evidence.md`), in the shared look (`.claude/rules/vetos.md`: no off-brand styles).

## 0. The script, reviewed by Ricardo

Before anything else (studying a reference, a prompt, a still), write the script and have Ricardo review it (his rule, 25 Nov 2026). The script is every line that will be on screen or spoken, in order, each with its source and pin, and one sentence on what the picture does meanwhile. Nothing is built or handed off until he has approved it; a change to the wording afterwards goes back through him.

The voice-over, the guion page, `film.html` and the build prompt are one script. A line added to one goes into all of them, or each of the others marks it as missing (26 Nov 2026: a beat added to the guion page never reached the voice-over).

### Depth pass, before each review

Ricardo wants a deeper version of the job, not a bigger one (26 Nov 2026). Before the script reaches him, do what an investigative video desk would do. Put the results in the guion page's `SUGS` and in a `cobertura-<date>.md` beside the round's research notes; the film doesn't grow because of it.

1. **What a professional adds that nobody asked for.**
   - **Implied claims.** For every line, write what a viewer believes after one muted watch with captions, including what a cut or a juxtaposition suggests. Each impression needs a source, just like the words do. On 26 Nov, «2.4 veces el agua de pozo de todo el municipio» had a sourced number and gave a false impression: the comparison was with the town's public wells, not all its wells.
   - **Coverage.** Set every entry on the film's subject in the contradictions register (`research/transparency/official-contradictions.md`) and in the subject's research folder against the script. Each is either in (the beat), proposed (the line and its pin) or out (the reason).
   - **Steelman each body** before calling a line fair. If a body points elsewhere, the script says so: on 26 Nov, a body's «no existen» was cut from its «they are the neighbour's».
   - **Right of reply.** Draft the questions for each body or company the film names. Ricardo decides whether to send them.
   - **Lawyer's read.** List the accusing words («Mentira», «miente») and the named companies. Ricardo decides (`.claude/rules/vetos.md`).
2. **Start from the rawest material.** Use each document's page image, the live register, the original article and the rendered film. Don't work from the register, a ledger, a reading note or the guion's timings. Where we hold only someone's summary of a document (a recommendation's account of an oficio), say so, and don't present it as the body's own words. Read the whole summary, because it may say the opposite elsewhere: on 26 Nov, two pages of one recommendation named opposite actors for the same act.
3. **Methods and tools.**
   - One ledger row per line: the claim, the implied claim, the source and pin, how it was read, and the result.
   - Each quote goes through `refs.py check` and is compared with its page image, since OCR lets a wrong quote pass.
   - Each figure is asserted by `build.py` or by a saved script run on the raw file.
   - Do a red-team read as the lawyer of each body the film names.
4. **What shows it is right, other than you or Ricardo.**
   - A `verificador` that didn't write the script reads the final text against the sources.
   - The paraphrase test: one sentence per beat on what a first-time viewer takes away, matched against the ledger. Any claim the ledger lacks is a failed line. Writing it yourself is only a proxy. The real test is someone outside the project watching once, muted; ask Ricardo for that.
   - The bodies' answers, if Ricardo sends the questions.
   - The arithmetic, reproduced from the raw files.

On the review page, say which of 1–4 were done and which were not.

Review it on a page, not in chat (Ricardo, 25 Nov 2026). Copy `experiments/animacion/tlajomulco-amoniaco/guion.html` beside the film and change only its `VERSION`, `BEATS` (one row per line: time, text, source and pin, what the picture does) and `SUGS` (your suggestions or open questions, each with Sí / No / Sí, con cambios). Publish it with `capabilities: {comments: {}}`. Ricardo writes a note under each line and presses «Enviar a Claude», which sends every note as one comment to this session. «Copiar notas» gives the same text to paste in chat, for the other org or a local copy. Each round:
- read the thread, apply the notes, bump `VERSION`, and publish to the same URL with `edits`;
- mark every changed line «cambio vN» in its source field, and keep facts you could not check marked «sin verificar»;
- when a note conflicts with `evidence.md` or a rule in this skill, ask on the page as a question rather than applying it silently, and write his answer into the rule;
- resolve the thread once applied;
- end with an approval question; approval is a «Sí» there or his word in chat.

## 1. Study the reference

Never describe motion from the post's text or from memory: measure it.

1. Get the video. For an X post, `https://api.fxtwitter.com/<user>/status/<id>` returns the full text, the quoted post and each video's variants; take the 720 px one. Ask Ricardo before downloading (file, source, size) and save it in its own empty folder outside the repo.
2. Build the frame tool (macOS only; no ffmpeg needed):
   `swiftc -O -o <tmp>/frames .claude/skills/animacion/frames.swift`
3. Overview: `<tmp>/frames <video> <outdir> 240 6 5` prints duration, fps and size, writes `motion.csv` (per frame: mean luma change against the previous frame) and one contact sheet of 30 timestamped frames.
4. Find the transitions in `motion.csv`: a run of frames above ~0.3 is one move and runs of 0 are holds. One isolated spike is a hard cut; a run of high values is a fast camera move, not a cut. Count frames; milliseconds = frames × 1000 / fps. The spans include the fades between scenes, so take where a move starts and settles from the dense sheet. Motion mostly on every other frame means it is animated on twos.
5. Dense sheet per transition, one cell per frame: `<tmp>/frames <video> <outdir> 300 6 4 <t0> <t1> <1/fps>`. Read the sheet. When several scenes play side by side, study one at a time with `CROP=x,y,w,h` (fractions of the frame, from the top left) in front of the command.
6. Write one row per transition: trigger, duration (frames and ms), what changes (position, size, opacity, blur, colour, radius), order and stagger, what holds still, how it ends (overshoot, settle). Mark each value «measured» (from the csv) or «by eye» (from a sheet). Easing is always by eye.

`referencias.md` holds the rows from the references studied so far. Add to it; don't re-measure what is there.

## 2. Build

Don't build the animation in the session that planned it. Write a prompt for another agent to build it in a fresh session, and give Ricardo that prompt (Ricardo's rule, 25 Nov 2026; a long session re-reads itself on every call, about 240k tokens each by the end of the first film). The prompt stands alone:
- the goal and where the piece will be shown (format, size, length, with or without voice);
- the script and the list of beats with timings;
- every fact on screen with its source file and pin, and the quotes as written; the ledger and the `cobertura` file from the depth pass;
- the data files to read and the numbers the build must assert;
- «use the `animacion` skill» and the rules that bind it (`evidence.md`, `vetos.md`, the No cuadra skill if it is one);
- where the files and the video go, and what to report back (checked, not checked, nothing committed).

The beats and timings are set on the script Ricardo approved in step 0; show him that list too before writing the prompt for anything long.

**On the site (`web/`)**: read `.claude/rules/web.md` first.
- CSS transitions and `@keyframes` on `transform` and `opacity` only; no animation library.
- Reuse the durations and curves already in `web/reportes.html` (grep `cubic-bezier` and `transition:`) before adding new ones.
- Everything sits inside `@media (prefers-reduced-motion: no-preference)` or has a `reduce` override, and the page reads the same with motion off. Ricardo's iPhone has Reduce Motion on: he won't see it there.
- Motion explains a change of state (where a panel came from, which row opened). Nothing loops, nothing moves while the visitor reads.
- Check with `npm run dev` and `node scripts/shot.mjs <path>` at both widths.

**As a video** (outside `web/`; working files in `experiments/` or the notes repo):
- Script first: one short sentence per beat, every date, number and place tied to its source. No real person's likeness. Logos only of the public bodies the film names (SIAPA, municipios), from their official sites or Ricardo's files (Ricardo, 25 Nov 2026); no other logos.
- Geography from the repo's data (`web/zones.json`, `web/colonias_siapa.topo.json`), never drawn by hand.
- Write the timing first: one list of beats with frame numbers, from the voice-over's words, and read every cue from it. Give every element an end frame.
- Every frame is a function of its frame number alone (no clocks, no random without a seed, no state carried over), so any frame can be drawn by itself and checked.
- Write numbers, not adjectives: durations in frames, colours in hex, curves as `cubic-bezier`, bounce as a damping ratio (1.0 none, for text; 0.8 one small bounce; 0.5 two, for characters). Exits run shorter than entrances.
- Draw frames in code at 30 fps and encode them; say what had to be installed (ffmpeg is not on this Mac).
- Render a contact sheet of 10–12 frames and fix overlaps, empty stretches and text off-frame before the full render.
- Ricardo tunes a finished film by eye in Taller (`experiments/animacion/taller/`, 21 Dec 2026). When he pastes a list that starts «Cambios del taller en…», change the files it names, rebuild only as it says (some films need no rebuild), and tell him to clear the edits there. That folder's README explains every route in the list. It also says how to add a new film.
- Ricardo publishes; this skill only produces the file.

## 3. Check your own output

Stills can't show motion: a frozen video passes a check made of screenshots.

- **Video:** run the frame tool on the rendered file. Every planned move shows as a bump in `motion.csv`; a hold of 0.5 s or more that the beat list doesn't ask for is a bug; in a loop, the last frame flows into the first. Then compare its rows with the reference's: durations within a frame or two, same order, same holds.
- **CSS:** the durations are the ones written in the stylesheet; what needs checking is each state on the way. On a copy of the page, trigger the change and freeze it: `for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms }`, with `ms` from the URL, then screenshot each time with headless Chrome (`--headless=new --screenshot`). Check the start, a third, two thirds and the end, at 390 and 1300 px.
- **The rendered film against the ledger:** watch the encoded file, or read its contact sheets, line by line. Every line on screen and every implied claim is in the ledger, and the paraphrase test from step 0 still holds once the picture is added.
- Report each check with its number, and what was not checked. Ricardo presses play before anything is published.

When a reference teaches something new, or a check finds a miss, add it to `referencias.md` or to this file.

## 4. Render a video without installs

Used for `experiments/animacion/tlajomulco-amoniaco/` (25 Nov 2026): no ffmpeg, only Chrome and Swift.

- One HTML file with a fixed stage (1080×1920 vertical) and `window.renderAt(t)`, a pure function of time that sets every style; the page reads `?f=<frame>` and calls `renderAt(f / FPS)`. No CSS transitions, timers or `Date`.
- A `build.py` beside the template fills in the data from the repo and asserts every number the film states (max, dates, ratios), so a data change fails the build instead of leaving a wrong figure on screen.
- Stills first: shoot five or six frames (`shoot.sh <film.html> <outdir> <frame>`) and look at them for overlaps before the full run. Stack blocks by measured height, not by guessed `top` values.
- Full run: one `shoot.sh` per frame, 8 in parallel (`seq 0 N | xargs -P 8 -I{} sh shoot.sh …`). About 1,100 frames took 6–7 minutes. A Chrome can hang on a frame: count the PNGs, kill the stuck process and re-shoot the missing ones. A one-Chrome-per-film shooter (`rodar.mjs`, `rodar-h.mjs`) is about 5× faster but hangs at 4K on a full-size grain or blend layer and on photo-heavy scenes. For a film with a static grain, use `panel-aguagdl/herramientas/rodar-rapido.py`: it shoots without the grain (about 500 frames a minute at 4K, six times `shoot.sh`), falls back to `shoot.sh` per hung frame and adds the grain while encoding (`wrapped-animation` SKILL, «16:9 and long films», for the numbers and the rule against mixing grained and grain-free frames). Give every long step a deadline and look at its progress while it runs; don't wait for a completion notice.
- Encode: `swiftc -O -o <tmp>/encode encode.swift`, then `encode <framesDir> <out.mp4> 30` (H.264, no audio). Finished videos go in `~/Movies/agua-gdl/<film>/` (one folder per film: the newest version and its sheets at the top, older versions in `anteriores/`), never in `web/` and never loose in `~/Movies/agua-gdl/`. After a full render, copy the film's scene table beside it as `<video>-cuadros.md`.
- Changing a few scenes: reshoot only those and splice them into the last full render with `stitch.swift` (`stitch <out.mp4> 30 <video.mp4>:F0-F1 <framesDir> …`). For the panel film, `herramientas/parcial.py --base <video> --cambia <ids> --out <new>` does it all: it reshoots the scenes you list, plus any whose length changed, and checks one frame a second of every reused scene against a fresh shot (cross-scene overlays move when timings change), reshooting any that differ. Splice from the full render, not from an earlier splice: each pass re-encodes.
- Then step 3 on the encoded file: every planned beat shows a bump in `motion.csv` and holds fall only where the viewer reads.
