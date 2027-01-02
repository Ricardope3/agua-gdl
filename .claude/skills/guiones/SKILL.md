---
name: guiones
description: Work on Agua GDL's short vertical video series «Día N de hablar sobre el agua en Guadalajara», which Ricardo records on his phone — make a Día's list of checked facts, read which ones he chose, take down the script he says aloud and check it against the list, and build the episode from his takes with the tools in video/. Use when Ricardo asks for a guion, a TikTok or Reel script, «el siguiente día», the facts of a Día, a video idea from the research, or to put his takes together with graphs and document cutouts.
---

Arguments: the story or the Día number, «elegidos» to read what he chose, his dictated words, or «ideas» to rank the next ones, or «armar» with the folder of his takes.

The series: Ricardo talks to camera for 60–90 s; graphs, numbers and cutouts from the documents come on screen,
sometimes with his own figure cut out over them (never a split screen). He posts three a week, and «Día N» counts
posting days. The facts are ours to check; the finished video is his to review (below).

## We list facts, he says the script (23 Dec 2026)

Ricardo asked for no more written scripts: «just a bunch of bullet points of things that I could potentially say», each with its year, a ✓ and a
✕. He picks, says the video aloud, and we take down his words. In the newest `~/agua-gdl/research/serie-dia-*/`:

1. **A new Día is a list**, never a guion: `hechos/COMO-HACER-UNA-LISTA.md`, and the bar it has to clear, `hechos/COMO-SE-JUZGA.md`: a fact
   that is true and boring stays out.
   `python3 hechos/juzga.py --estado` says how every list stands.
2. **He chose, or he dictated:** `hechos/README.md`, «After he chooses»: read his marks (`hechos/elegidos.py`), save his raw words first, make
   `guion-dia-NN-<slug>.md` out of them without rewording, check each sentence against the list, and tie the pictures to the new takes.
   If a check stops his words (`jerga.py`, `tiempos.py`, `hilo.py`), show him the line: he decides, and nobody rewords it to make the check pass.
3. **Then steps 9 to 11 below**, and «The style».

A story that joins facts of several Días, or one that thinks like a column he sent, is `/historias`.

Steps 1 to 8 below are how we wrote whole scripts. Use them only if he asks for one written (a carousel, another video), and as advice when
he asks what would make his own version stronger: offer it in the chat, never put it in his script.

## What makes a Día

His criteria, in his words: «bad management, money going to waste, politicians lying or politicians really not
taking the blame». And every Día has to get a reaction: amazement, indignation, anger or frustration. The reaction
comes from the facts, found in the data and said in an easy way, never from inflating them. First whoever governs and
runs the water; the federal agency and any other government count too. Nobody can promise that a video goes viral:
after posting, compare who stays past 3 s, the average watched, and shares and saves per 1,000 views, and rank the
next ones by that. People share what makes them angry or what they can use, so rank stories by: it touches the
viewer's tap, bill or health; it fits one sentence; it is absurd or makes you angry; their own words against their
own documents; someone would forward it; and a two-second hook. The most interesting go first. Every few Días, a
useful one (who to call, how to leave a record) gives a breather.

«If it makes enough sense, that's good for us»: a Día can set out a pattern without proof that one thing caused the
other. Each fact under it is sourced; the link is said as ours («yo creo…»); the obvious other cause is named.
`.claude/rules/evidence.md` («Patterns, not proof», «Everyday words») governs this, and `.claude/rules/vetos.md`
lists what he has already rejected.

## Steps (to write a whole script, only if he asks)

1. **Find what exists.** `python3 ~/agua-gdl/research/tools/buscar.py WORDS`, the dossier in
   `~/agua-gdl/research/temas/` (videos: `videos-difusion.md`), and the series round's `lo-que-sigue.md` (in order) and `ideas-banco.md` (each idea marked fact, Día, open or dropped), which list
   the next Días with their sources. Rank by data already held before anything that needs a new request.
   Then read the voice of every Día already written: a new hook can sit on a chain already told, and openings and
   closing questions repeat.
2. **Read every source yourself, this session.** A scan on its page image (render with `pdftoppm`, crop at 200 dpi
   for small print), a born-digital PDF in its text layer, a news page in its saved text. Quotes as written, accents
   and capitals from the image, never from OCR. Counts, sums and percentages by code, and the output read whole.
   Before a ratio carries a step, search the pages already saved for an official saying the same thing in everyday
   words: «no tenemos cemento» does what no percentage does.
   Before saying «they did X and then Y fell or rose», cut the year at X's date and compare the same months of the two
   years. A budget line isn't the thing in the quote: add up the payments labelled with that very word, and if they
   disagree with the official, the phrase stays his, between quotation marks, and never becomes ours. Before setting
   two percentages against each other, check that both count the same thing. Copy each link from the saved page.
   Never look under a redaction box. A lane report, an older script or a summary is a lead until you read the page.
   When a news note reports what an official said, go to that day itself: their own video or post, the session's minutes,
   who was and wasn't in the room, what was voted just before and after. In May 2026 the press put a vote down to «falta
   de pagos»; the minutes said the bills weren't due. Read a quoted line through to its end: the official's own limit is
   often in the next sentence. Look in older minutes for the same office saying the opposite. Two machines agreeing on
   what a video says isn't a person hearing it: say so in the Estado.
3. **Write the guion** in the round folder of the private research repo, `guion-dia-NN-<slug>.md`, in this shape:
   - Header: `# Día N · <title>`, then **Estado** (ready or what's missing, and what was read on which day),
     **Duración**, **Título**, **Texto para la publicación** (with hashtags), and one line on how to read it.
   - Blocks: `` ## n · <name> (0–0 s) · modo `yo|recorte|completo` ``, with the seconds left for `tiempos.py` to
     fill (step 7). «Di:» gives the key points he says in his own words; lines starting with «>» are one way to say
     them; **Cita tal cual** is said word for word, with its source; **En pantalla (cita)** is a quote shown and not
     said; **En pantalla** says what the graphic shows, not its look, with its phrases in sentence case. Optional lines
     are marked *(opcional)*.
   - Block 1 is the hook, said first, with his face on screen (mode `yo`) from the first frame and the contradiction
     in a few big words; the document that proves it comes on within the first seconds. The label «Día N de hablar
     sobre el agua en Guadalajara» is only on screen. Later blocks show graphics.
   - The last block gives our reading and the other cause, then a closing line and a question that asks viewers for
     their colonia or their experience.
   - `## Ojo`: every caveat, what a number is (ours or theirs), the other cause, and what not to say.
   - `## Fuentes`: numbered, each with path or URL and page or line, and «no se releyó hoy» where so.
4. **The subject he chose is the spine.** When Ricardo names what a Día is about, it runs from the first line to the
   last and it is in the title. A stronger case or hook goes inside it, as one of its steps. If a rewrite would move or
   shrink it, tell him right then, before going on.
   **One story, not a list of facts.** Ricardo: «it feels like you're stating fact after fact after fact […] people
   understand fact, then this, but [the governor] said this, things like that, contrast, continuation». Each sentence
   hangs from the one before, and each block opens by hooking onto the last one. The spine: the contradiction → *pero*
   what should have happened → *¿por qué? porque…* → *entonces*, what it does to you → *pero* the official said… →
   *y aun así*, their own paper → *por eso te pregunto…*. Read only the link words in order: they should tell the
   story by themselves. Links take words, so facts have to go: keep the ones that push the next sentence.
   A link is a claim too. «Porque», «por eso» and «entonces» state a cause: use them where a source says so or mark
   the reading as ours («yo lo leo así…»). Otherwise use a contrast (*pero*, *aun así*, *y mientras*) or a sequence
   (*luego*, *un mes después*), which claim no cause.
   Link words alone don't make a story. One guion follows one question or one thing (a bill, a tank, a contract, a
   truck) from the first line to the last: at most three to five figures, each step provoked by the one before, time
   running one way after the hook, and the close back on the opening image or phrase. A good fact that belongs to
   another question goes to the bank. Tell two people in the same office apart («el de antes», «el de ahora»), and
   don't end on a line that takes the story back. The closing question must not hand the government its answer, and two
   Días in a row never close on the same sentence.
   Answer the viewer's next question. If the story says they applied their fix, people ask what came of it: find that in
   their own accounts before closing, or say that it has been asked for.
   A strong quote enters at the step it belongs to: added after the ending, it sounds like a second video. The listener
   forgets who and when, so say it again in short: «el mismo director», «menos que en 2024» (not «que el año anterior»).
5. **Simple enough for one listen.** People hear it once, on a phone, scrolling. About 160–230 words of voice
   (60–85 s at 2.7 words a second); about five numbers said, rounded, with the exact ones on screen; at most three
   quotes said aloud, and every paperwork phrase in them followed by the same thing in plain words; one idea per block, and
   «Di:» in one short line. A step the listener can't picture either gets an everyday image (a tinaco, your bill,
   your street) or goes to the screen. What doesn't fit goes on screen or into the next Día, never into a faster read.
   Listeners lose the thread at a pronoun far from its name, a third date, two totals that don't match and several
   officials in a row: name the thing again and leave the rest to the screen.
6. **Voice.** ZonaDocs' manner as `docs/ESTILO.md` sets it out: open on something concrete, then the number; say
   what the number is and what it isn't; attribute («según», «de acuerdo con»); give the authority its own words,
   then what it did not do; close on a short echo of the title; sober tone, no exclamation marks. Short sentences.
   Everyday words: an official term stays inside its quote and the next sentence says it in plain words («O sea…», once
   per guion: more is a tic). Round numbers in the voice («unos 23 millones»), exact ones on screen. One idea per
   block. Say dates so they survive a late posting: «en agosto de 2026», never «el año pasado» or «hoy se cumplen». Name officials by office while a naming
   rule is in force (the series round's README states it, with its end date); never a private person's name, and
   cover names in any cutout.
   Companies only on screen, where the document names them. Never «mintieron», intent or crime words; show the two
   statements side by side. A figure about water says which water in its own sentence (the river, before the plant, the tap): one listener heard the
   raw canal's bacteria as their tap's. No health advice and no water-quality verdict of our own; never present reports as
   representative or silence as water coming back.
7. **Check.** `python3 ~/agua-gdl/research/tools/jerga.py <guion>` must report 0 problems (the research pre-commit
   runs it on staged `guion*.md`). `python3 ~/agua-gdl/research/tools/tiempos.py --escribir <guion>` writes each
   block's seconds and the length from the word count, and prints the numbers and quotes said: never write times
   by hand (the pre-commit checks them with `--verificar` on staged `guion-dia-*.md`).
   `python3 ~/agua-gdl/research/tools/hilo.py <guion>` prints every sentence with the word that links it to the one
   before and fails on a list of facts (step 4; the pre-commit runs it too). It also fails on a date like «dos semanas
   antes» in an *(opcional)* line, or right after one, that doesn't say from what: skip the line and the date moves. It
   counts link words and can't tell a true «porque» from a false one. A clean jerga run only says no listed word is in the voice, not that the guion is
   easy: read the counts against step 5. Re-read your own Ojo and Fuentes against what you read: every pin opens to
   the quote.
   Then let someone hear it who knows nothing: the `oyente` agent gets the voice alone in a file (no Ojo, no screen, no
   context), as a neighbour scrolling at night, and says for each guion: what it is about in one sentence, where they
   got lost, the first line that made them react, what they understood that the voice didn't say, whether they'd send it and to whom. A list of facts passes every
   check above and fails here. Two rounds at most; then the evidence review of what changed.
   Last, write in the Ojo what a viewer would answer back, with its source and what to reply («ya mejoró», «eso era con
   el director de antes»), and read each voice line against our pending quejas: a script must not hand them an argument.
   Then draw it: `graficos/dia-NN/episodio.json` in the round folder, one block per take (its `id` opens with the
   take's number), each graphic timed to the words that call it, in the series' style (`"fondo": "foto"`, below) and the
   document crops free of names. A take about a river, canal, dam, plant or green area goes over the painted map (below). `armar.py episodio.json --vistas graficos/dia-NN/vistas` leaves a still per take
   without needing his takes, and the reading page puts each still beside its take. Fix every «aviso:» it prints.
8. **Order and calendar.** The round README keeps the order of the Días and says which file to open for
   each job; `antes-de-grabar.md` there says, by date, what to check before recording (`antes.py` prints what is due). Posting dates come only from the first day Ricardo gives, the
   README's «First day» line; code works out the rest, three a week. While it says «none yet», no Día has a date:
   don't call one due, don't ask him for takes against a day, and don't write a guion that only works on one. Once
   there is a day, set each pending answer's due date (`python3 ~/agua-gdl-notes/scripts/plazos.py`) against its
   Día's posting date, and say in `antes-de-grabar.md` whether the Día waits for it or goes out without it. Name the round in
   its tema file:
   `python3 ~/agua-gdl/research/tools/mapa.py check` must pass (it also fails when a guion cites, between backticks, a
   file of ours that isn't on disk).
   A guion is only as good as the last round of research: when one closes, read every guion not yet posted against
   it, and again the day before each one goes out (the official's post still up, the answer that was due, a newer
   figure). A figure an official gave twice that month in two versions is said with both. For the series, what
   changed goes in the Día's list and its notes; in a guion he has already dictated, in its Ojo and Fuentes, and tell him. Then rebuild his reading page (`pagina.py` in the round
   folder) and publish it again at its address in `~/agua-gdl-notes/artifacts.md`: that page is what he reads.
9. **Build the episode** when he sends his takes: they go in `~/Movies/agua-gdl/serie-dia/dia-NN/tomas/`, and
   the Día's `episodio.json` stays in the round folder and points to them. Run `armar.py --plan`, then the build, as
   `video/README.md` explains. Takes, caches and renders stay in `~/Movies`, never in a repo.
10. **Hand it over.** Ricardo reviews renders himself: don't view the rendered video or its frames. Confirm from the
   command output that the file is complete (duration, size), then open it for him, always and without asking
   (22 Dec 2026): `open -a "QuickTime Player" FILE.mp4`. Give him its path too.
   For YouTube, write its upload sheet too (title, thumbnail, description, «AI use»): `.claude/rules/youtube.md`.
11. **Commit** the research files by path in the research repo; skill and tool changes by path here, after
   `scripts/check.sh --quick`.

## The style (Ricardo's choice, 21 Dec 2026)

Every Día uses `"fondo": "foto"`. He rejected the water look, with its water-filled giant letters and cards: don't use
it or propose it again for this series.
- **Lots of footage and images** (Ricardo, 22 Dec 2026: «we want to show a lot of footage and images in our videos, mark
  that as a rule»). Every Día shows real videos and photos of what he is saying: the leak, the dry tap, the water truck,
  the march. For each Día, look for them when you make its list, save them outside the repo and list them in the round
  folder's `material.json`: file, link, date, place, what is seen, who posted it and the takes it fits (`material.py`
  checks it). Look in what we hold first (`web/videos.json`, `web/publicaciones.json`, `~/agua-gdl/research/fotos/`),
  then Facebook, X, YouTube and the news. He picks. Permission doesn't hold a video up and isn't raised again: his call,
  the same day («don't stress about the permission»). What still holds: the screen says only what is true of that clip
  (its place and date, never another case's), and no private person's name.
- Minimal: a few words in light Helvetica at the bottom left over a soft shade. Sentence case, never all capitals. No
  cards, no water fill, no script face.
- When his own background isn't on screen (`recorte`, `completo`), the photos and clips he chose fill the frame one after
  another, with the «Talavera suave» grain. In `yo`, his take is the background, with no filter, and a photo or a clip
  can cover him for a while as he goes on talking.
- **Ricardo chooses what is on screen in each take, in Taller** (22 Dec 2026: «i want to be able to see the photos you
  have collected that for each topic we are talking about and i want to be able to select the ones that are going to
  appear on screen while im talking»). Every script that he has dictated opens there, drawn or not, with a card per take: what he says in it,
  how the frame will look and the pieces of `material.json` that name that take. He taps the ones he wants, sets when
  each comes in, frames it and writes its label, and he can add his own. They are saved by story, in
  `~/Movies/agua-gdl/serie-dia/fotos/<slug>/`, so a Día that changes number keeps them, and `armar.py` reads them there:
  don't copy them into `episodio.json`. Each `episodio.json` says its `"historia"`, the guion's slug. To give a Día
  another number, rename its guion and its `graficos/dia-NN/` in the same step and correct `dia`, `tomas`, `salida` and
  the «Día N de hablar…» labels in the episode; leave the photos where they are. Anything that keeps the old number stops
  the build, and Taller says so, except takes already recorded: move them to the new number's folder yourself. When a Día
  is ready for him, say how many takes still need a choice and link him `http://localhost:7140/?dia=dia-NN` (launch.json
  «taller»).
- So each take needs something to choose from before he opens it: give every piece the takes it fits (`material.py SLUG`
  lists them, take by take) and look again for the takes that have nothing. Open every photo before you list it: one
  captioned «recibo» showed an office and the people waiting in it. When a guion's takes change, change them
  there too. Official letters and reports carry photos inside: `pdfimages -list` says on which pages; take the page image
  out, crop each photo, keep it in the round's `fuentes/` and give its document and page in `papel` instead of a link.
- Before the build, read his choices (`armar.py --plan` says what each take shows, and the seconds when there are several
  or they cover him) against the script: what the voice, a graphic or a label says about a photo must be true of that
  one. If you can't tell, ask him where and when.
- The `foto` in `episodio.json` is a stand-in from `~/agua-gdl/research/fotos/` for the stills: no faces or plates, calm
  where the words go, and never one person's home for another person's case. The build stops until he chooses, or keeps
  the stand-in on purpose («Dejar la de muestra»). The round's `evidencia/historia-guiones.md` lists where each came from.
- **Rivers, streams, canals, dams, water and wastewater plants, trees:** the background is the painted 3D map of the
  whole city, not a photo or a flat map. Ricardo: «when making videos about rivers and plants and things like that
  remember to use this map», and «when using the map we don't want the filter or the grain, remember that». In
  `episodio.json` the block says `"mapa": "VIEW"` instead of `foto`: it goes in as painted, with its place names. Views:
  `ciudad`, `plantas`, `barranca`, `colomos`, `sur` (El Ahogado and Las Pintas), `canal` (Atequiza and Las Pintas),
  `acueducto` (the planned one), or a flight's .mp4; a new one is a camera and its labels in
  `experiments/animacion/terreno-pintado/cuadros.py`. Names come from its `lugares.py`, never by eye.
  Its README has the source line to show, and what the map can't say.
- The measures and colours live in `video/plantillas/foto.html`; he tries changes in Taller (`dia-a`), and what he
  settles there is copied into that file.

## After a Día goes out

Comments that name colonias or experiences are leads for the next Días and for /reportes, never proof. A correction he
accepts goes into the Día's list, the guion's Ojo and, if it is a new kind of mistake, into this page or a check.
