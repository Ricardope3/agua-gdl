---
paths:
  - "web/publicaciones.json"
  - "web/promesas.json"
  - "web/promesas.html"
  - "web/noticias.html"
  - "web/pipas.html"
  - "web/contamina.html"
  - "web/antisionismo.html"
  - "web/exige.html"
  - "web/index.html"
  - "web/reportes.html"
  - "web/pipas-v*.html"
  - "web/pipas-variantes.html"
  - "web/cisternas.json"
  - "pipelines/cisternas*"
  - "experiments/pipas/**"
  - "web/informes.html"
  - "web/semana/**"
  - "web/fuentes/**"
  - "pipelines/publicaciones.py"
  - "pipelines/promesas.py"
  - "pipelines/videos.py"
---

# Evidence and published claims

A wrong published claim is this project's most expensive failure. Official statements, press releases and an authority's account of its own acts are its claims, not facts: write «según el SIAPA…» or «el SIAPA dijo», link it, and don't adopt its words as ours («clandestinas», «saneamiento», «control»; research/transparency AGENT-CONTEXT rule 7). A cause («por eso», «porque») stated as fact needs a source that states it; as our reading, see «Patterns» below. Also read `docs/EDITORIAL.md`. Voice and format follow `docs/ESTILO.md` (ZonaDocs' style); restyle copy with `scripts/rewrite_copy.py`, which refuses an edit that drops or adds a figure, date, quote, name, link, negation or hedge, or adds a cause. For checking sources, use the `verificador` subagent; for finding them, `buscador`.

`scripts/stale_dates.py` lists the dated «al 19 de octubre», «revisado el…» and `veredicto_fecha`/`checked` claims over 10 days old (`check.sh` shows the count, never fails): recheck the fact, then move its date.

Three checks the scripts can't make (5 Nov legal review): a quote from a scanned oficio is compared with the page image, accents and capitals included, never only with its OCR; a page or file «has no X» only if all of it, links included, was read, otherwise say what the page shows; a file's date is the server's saved `Last-Modified` header, not the date inside the file.

Four more from the 5 Nov appeals (private research repo, lessons-learned §18), each caught only by a reader: credit words to whoever the source credits them to (an oficio's paraphrase of the President is the oficio's, «según el oficio»; a press quote with no speech verb is «la nota cita», not «X dijo»); keep a figure's qualifier as the source gives it («en condiciones operativas» is not «operan»; read every row before calling a table monthly); quote to the end of the clause that sets the meaning; and describe a request, promise or document point with all its alternatives, not the one that suits the argument.

**Patterns, not proof** (Ricardo's rule, 19 Dec 2026: «we will never have evidence that would be 100% evidence that x caused y … what we need to do is find patterns and make statements that make a lot of sense»). The government won't publish a study proving that X caused Y, so we don't wait for one. A page, video or post may set out a pattern the documents show and the reading it supports, when that reading makes clear sense: each fact under it sourced, and the link between them said as ours («mi lectura es…», «yo creo…», «¿por qué cada año…?»), never as a proven finding or as a source's claim. Name the obvious other cause when there is one (drought, old pipes, broken meters). Example: SIAPA's vicious cycle (the private research folder circulo-vicioso-2026-12-15, README «Can the cycle be proven?»).

Field meanings, official terms to quote as written, and word pairs agents got wrong: `docs/GLOSARIO.md`.

Errors a fact-check found are listed in `KNOWN_ERRORS` (`pipelines/copy_rules.py`); `scripts/check_known_errors.py` (in `check.sh`) fails when one comes back in `web/` (calendars included, read unfolded), `docs/`, `pipelines/` or the local `research/`, quotes included; review records, others' text and what git ignores are skipped (its docstring lists them). When you find an error that could recur, add it there in the same commit as the fix.

## `publicaciones.json` (checked by `pipelines/publicaciones.py`)

News and neighbours' posts since 12 Oct 2026 about colonias without water, each with its link, date, colonias (keys of `colonias_mapa.json`), its words as published (`cita`, checked against the post when added), the days without water it gives (`dias`, or null), `bloqueo` for street blockades, and its reactions, comments and shares with the date they were read (`eco`). Top level also carries `busquedas`, the sorted distinct ISO dates of the searches for posts (shown on /reportes as the last search). `--check` validates shape and these rules; it does not fetch sources or confirm quotes, so a pass is not verification.

- News outlets (`fuente: medio`) count without a threshold and go first; neighbours (`vecinos`) need `regla.reacciones` reactions and `regla.comentarios` comments, and a neighbour's comment (`tipo: comentario`) counts only inside a post that meets the rule (`en`); on X, a reply counts by the post it answers. One article can give several entries, one per quote; a story that retells a post names it in `de` and counts as that post's source. An outlet keeps one spelling of its name (/reportes counts its stories as one source by `quien`), and its story under two links (the article and its video) carries the same `de` on both, or on neither.
- The other side of the story, only as the source's own claim: `regreso` (ISO date the source says the water came back, within `desde`..`fecha`), `parcial` (low or intermittent supply), `calidad` (quality-only complaint) and `causa` (the cause the source names, 1–80 chars). /reportes shows a colonia whose newest publication reports the return with a «regresó» headline, keeping the older days as history.
- Never a private person's name: `quien` is the outlet, «Grupo «…»» (public groups only), «Cuenta de vecinos …», a civil organisation's page in `ORGANIZACIONES` (a neighbours' report it posts, such as IMDEC A.C.'s) or empty; `en.quien` (the post a comment is in) is an outlet some `medio` entry names, one of those, or a public page listed in `PAGINAS` in the script (add one only after checking it's a page, not a person; a person's X account goes as «Cuenta personal en X», never by name). A link can still show an X handle; the privacy notice says anyone can ask soporte@aguagdl.com to remove theirs.
- `--eco` refreshes the X numbers through X's public embed endpoint (`cdn.syndication.twimg.com`, no login); Facebook's need a login and keep the date they were read. `--videos` uses the same public X embed to set `video: true` where it serves a video; direct reel/watch/YouTube/TikTok links require that marker too, while an absent marker means unknown. `pipelines/videos.py` (run after `publicaciones.py --check` passes) writes `web/videos.json`, the download list of video-carrying posts, stale-checked by `python3 pipelines/videos.py --check`; no page loads it yet. `--imagenes` (macOS, `sips`) saves each post's preview as a 480 px JPEG in `web/fuentes/` (`vista`; null for a logo or stock picture, which keeps it out of later runs), so visitors never load Facebook, X or the outlets; `--capturas` (headless Chrome) saves the top of each news article as `web/fuentes/<hash>-t.jpg` (`captura`) and its `og:title` as `titular`. The private notes say how the posts were found.
- Videos (the /reportes colonia stories take YouTube, TikTok and Facebook video links): a YouTube or TikTok link is `red: web` with `video: true`; an outlet's channel is `medio`, a person's account `vecinos` as «Cuenta de vecinos en TikTok, <colonia>» with `eco`. Web search can't read upload dates: search YouTube itself sorted by date and read each watch page's `publishDate` and `shortDescription`; read TikTok captions, dates and counts from the video page's `__UNIVERSAL_DATA_FOR_REHYDRATION__` in a browser (its oEmbed returns nothing to scripts). Quote the description or caption verbatim. A TikTok comment is `tipo: comentario` with `en.url` the video and `url` = `en.url?comment_id=<cid>`; the cid is read in a browser, and without one the comment stays out. `--imagenes` rejects YouTube's `…default.jpg`: save `i.ytimg.com/vi/<id>/hqdefault.jpg` through `sips` under the same `fuentes/<sha1(url)[:12]>.jpg` name. Facebook search hides video links, so reels come from links Ricardo sends. Tools and notes: `~/agua-gdl-notes/projects/videos/`.
- A repost is its original outlet's story: labcsa.org's reprints of Mural, El Informador or Tráfico ZMG carry the original outlet as `quien`, and one story with its retellings counts as one source.
- `fecha` is the day in Guadalajara: convert a UTC upload time, and don't derive it from Facebook's relative ages («2 sem», «3 d»).
- A post its author deleted or made private comes out of the file. `--eco` flags only X posts («doesn't show it any more» on stderr; a network error is not deletion); Facebook ones are noticed only when someone opens the link.
- Query and edit through the script, not ad-hoc Python: `q colonia~ARCOS 'fecha>=2026-10-20' --fields url,dias` (TSV with index, `--count`, `--all`; quote a filter with `>` or `<`, which the shell otherwise takes as a redirect, writing a file named `=2026-…`), `schema`, `add FILE.json` and `set INDEX field=value` (`field=` removes) validate the whole file and write only if it passes; `--data PATH` works on a copy.

## Pages

- `promesas.html` (/promesas): each government water promise beside the law or document, with a verdict and steps. Its cards and meter are generated: edit `web/promesas.json`, then run `python3 pipelines/promesas.py`. It fails unless every source has an archive.org snapshot or a private copy (`"captura": "privada"`), «Incumplida» has two independent sources, «Se contradice» quotes the document, each entry has one core step, no «miente/engañó» appears outside quotes, and «israelí» appears only in a quote; `--check` fails if the page is stale; `--drafts --out DIR` previews without archives outside `web/`. «Two independent sources» is checked only as two distinct `medio` strings: reprints of one story pass, so check independence yourself. The plan, research and private copies are in the private notes repo (`projects/promesometro.md`).
- `noticias.html` is the crisis day by day, curated by hand: videos load from YouTube, TikTok or X only when tapped (their thumbnails are in `img/videos/`, so opening the page contacts nobody), and «Día por día» filters by each `<article>`'s `data-tags`. Every item links its source; update «Última actualización» when you edit it. A banner hidden by a `daysFrom(...)` cutoff keeps that cutoff in step with its copy: a 31 Oct rewrite kept 18 Oct's and never showed.
- `pipas.html` (/pipas) gives SIAPATEL and each municipio's own line, each with its official source or the news report that quotes the announcement, the Ley del Agua's article 90, fracción VI, and the date they were checked. Publish a channel only when a source states it (SIAPABOT is SIAPA's line «para dudas», not a pipa channel; 073, not 070), and say a pipa is free only where the source does.
- `exige.html` (/exige) asks the governor and the 38 deputies to clean the rivers, bring clean and sufficient water, account for it and keep water public. It merges the old /exige (offices per municipio) and /escribe (the vote against the aqueduct APP); /escribe 301s here and its tab hashes still work. Tabs: Correo (the visitor's case, «¿Qué pasa en tu colonia?», builds the message until they edit it; one email per recipient, the governor first, through Gmail or their mail app), Tu diputación (INE section → district), X y Messenger, A quién (all 39 with email, accounts and phone) and Por qué. The governor's email and phone come from the Despacho's transparency directory, his X and Facebook are @GobiernoJalisco from jalisco.gob.mx; the deputies' from their Congreso profiles. Progress is kept in `localStorage` (`exige-enviados`, `exige-x`, `exige-messenger`; the privacy notice says so). `?q=&m=` from /reportes fills the colonia. Nothing is sent to Agua GDL.
- Advocacy pages: `exige.html`, `contamina.html` (Río Santiago polluters) and `antisionismo.html` (the maintainer's position against the State of Israel). Every factual claim there links its source; keep it that way, and never state that an Israeli company is part of the Jalisco aqueduct APP unless a source shows it.
- `informes.html` indexes reviewed weekly counts (`cmd/informe`, see `.claude/rules/api.md`); it says when none has been published.
