---
name: historias
description: Turn Agua GDL's checked facts into stories with an arc, the way a good columnist thinks — read how an author reasons, put the same questions to our own facts, group what was done again and again, order it so it opens on a picture, turns and ends where it began, then test it on a cold listener and against the sources. Use it when Ricardo sends a column, an article or a post and says «piensa como él», «historias como esta» or «similar stories»; asks to group facts or events, for arcs, a narrative, «una historia que enganche» or what else our research can tell; or when a research round closes and someone must say which story it completes. For one Día's list or his own script use guiones; for a claim set against its papers as a web page, nocuadra.
---

# Historias

Arguments: a link to a column or a post, a subject, some Días, «lo nuevo» (what the last rounds brought), or nothing.

What comes out is a few stories of four or five steps, each step a fact already checked, in an order that makes you ask «and then?». It is not a script: Ricardo tells it in his own words. This repo is public, so only the method lives here; the stories, their scores and their sources go in the private research repo. `H` below is the `hechos/` folder of the newest `~/agua-gdl/research/serie-dia-*/`. Open each file this page names at its step, not all of them before you start.

The first time (1 Jan 2027) 21 were written and 10 stayed. The facts were fine. What sank most of the others is said in the step where it happened. How this page was tested, and what it didn't improve: that round's README, «The skill, tested».

## 1. See what is already told

- **The book** is `H/historias.json`. `python3 H/historias.py --lee` prints its stories as they are heard; `python3 H/mira.py --historia SLUG` sets one over its facts. Look at one that scored high before you write any.
- **The bank** is `~/agua-gdl/research/historias-nuevas-*/banco.json`: the ones that fell. The README beside it says why each did and what would bring it back. It needs that piece, not a new title.

## 2. Read the piece for how its author thinks

No piece? Go to step 3 with the questions there.

- Read it whole, and more than one: a column shows a subject, five show a way of reasoning. What refuses `curl` often opens in Ricardo's Chrome, never past a captcha or a login (`.claude/rules/research.md`).
- Write what the author does as a question you could put to any pile of facts. What do they ask after a finding? What do they set side by side? What do they refuse to conclude? A column on a discount that someone else ends up paying gives «who pays in the end?», not «the discount».
- Their figures, phrases and finds stay theirs. A figure enters a story only when our own source says it.
- Write down who was read, what was only read in part, and the questions: `como-piensan/README.md` in the newest `historias-nuevas-*` has the first 23.

## 3. Put the questions to our facts

Given some Días, read all their facts first: `python3 H/mira.py --dia 43 44 45`. Given a subject, `--busca`. Then the questions. «Stayed» is how many of the stories made that way got 12 or more of 18 from a cold listener. One listener, 21 stories: an order to try them in, not a law.

| Question | Learned from | Stayed | `python3 H/mira.py …` |
|---|---|---|---|
| Follow one object, one place or one daily habit through several homes or years. What does each one do with it? | Camarena | 3 of 3 | `--cosas` |
| They found something. Where, who was told, when was it tested again, who went on drinking? Which of those did nobody answer? | Torres Espinoza | 2 of 2 | `--actos no-sabe papel secreto` |
| Who decides whether it is wrong, and who pays if it is? Is it the same one? | Torres Espinoza | 1 of 1 | `--actos cobro perdon` |
| What did the old announcement promise, and what was there on the date? | Lomelí | 1 of 1 | `--actos plazo` |
| What did their own people or papers say that same week? | Mellado | 1 of 1 | `--mes MONTH FROM TO` |
| Two neighbours, one office: what does each get? What is hard on you and soft on them? | Lomelí | 1 of 2 | `--actos aviso cobro perdon` |
| Follow the water, or a report, stop by stop. Who watches each one? | N+ Focus | 1 of 2 | `--cosas canal` |
| Who pays in the end? | Torres Espinoza | 0 of 1, and a whole Día | `--actos impuestos` |
| Is that a result or only activity? What does that word oblige them to do? What was this office for? | Torres Espinoza, Toussaint | 0 of 5 | `--actos meta presume` |

What stayed had a thing you can see or a person who should have answered. What fell had an idea: goals, responsibility, the word in a report. Use the last row for one step of a story, not for its spine.

`--actos` counts what was done again (named a paper, gave a date, blamed someone else) and `--cosas` the things of every day that come back (a jug, a leak, a canal), by year and across the Días. They give leads: open each fact (`mira.py ID -f`).

## 4. Group by what they did again, then try to break it

- «Everything about lead» is a folder. «Each time they named a paper we asked for it, and it wasn't there» is a story: one act, different people, different years.
- Say it in the one sentence a neighbour would repeat before you look for more facts. If it takes two, it isn't a story yet.
- **Make two steps change places. If nobody would notice, it is a list.** Seven of the 21 were.
- Two facts that rest on the same paper are one step (`mira.py ID -f` shows where each one comes from). Told as two, one answer sounds like two refusals.
- Look for what ruins it: the fact that helps the government, the other explanation, the date after which it stopped being true. It goes in, or the story goes out.

## 5. Build the arc

1. **One thing to follow**, from the title to the close. What doesn't touch it goes out, however good.
2. **Open on something you can see or on someone's own sentence,** never on a figure, a plan or an office.
3. **The same thing again, and each time longer, worse or more absurd.** Years run one way after the opening; backwards works if every step goes further back.
4. **A turn:** what they said meets their own paper, or the rule that is hard on you turns out soft on them.
5. **Close where it opened:** the same object or the same words, now meaning something else. Then a question that gives people something to look for at home; one that only says the subject again undoes the close.
6. **What it can't say** stays written beside it (`cuida`, `falta`), with what they will answer (`dirian`).

## 6. Say each fact again

A fact's sentence was written to be true alone, with its year, its office and its place. Five of those in a row are a report, and that is how most of the first fifteen failed. So each step keeps its fact (`hecho`) and gets a told line (`dice`):

- 12 to 30 words, said in one breath, and it answers what the line before makes you ask.
- **It keeps its speaker and its size.** «Dijo la alcaldesa», «en esa colonia», «ese mes». Losing them was the commonest error: 28 of 125 lines had to change.
- One number at most, as it is said aloud («13 mil 570»); the fact that helps them can go in words («ya cerraron más de la mitad»). No street corner nobody knows, and no «él», «eso» or «a las seis semanas» without the thing it points to in the line before.
- Links that claim nothing: «pero», «y», «tres años después». «Porque» and «por eso» only when a source gives the cause.
- It doesn't sound like an ad: no close in two balanced halves («para ellos X, para ti Y»), no three in a row, no label of ours.

Start the draft in the round's folder with `python3 H/historias.py --nueva SLUG ID ID ID ID --archivo DRAFT.json`: it puts the facts in that order, each with its own sentence for you to say again, and leaves the other fields empty. `H/README.md`, «Stories that cross several Días», says how the files work, and `--historia` on one that stayed shows what goes in each field.

## 7. Check it, have it heard, check it again

1. `python3 H/historias.py --archivo DRAFT.json` until it says 0 to fix. It catches numbers, quotes and causes that the fact doesn't give, not a line that says more than its fact.
2. **The `oyente` agent** hears what `--lee SLUG …` prints for the new ones, saved in a file, and nothing else: no sources, no cautions, no hint of which ones you like. Two rounds at most, a new agent each time; when two tellings compete, two listeners hear them in opposite orders. Read where it got lost, what it now believes that nobody said, which line it didn't miss (cut it) and in what words it would send it.
3. **The score puts them in order; it approves nothing.** Between two readings, with another listener and another telling, one story fell 8 points of 18 and another rose 12. Don't score your own: the one who wrote them gave every story 15 or more, and the first listener gave one 15 and eight under 9. What set apart the ones that stayed: you'd send it on, a ten-year-old gets it, you can picture it, it makes you angry. Touching your bill counted less.
4. **Then the `verificador` agent** opens every fact against its line, the titles, openings and closes first: in twelve of the 21 the close said more than its facts.
5. After the last change run step 1 again. A step that is cut can leave a number in the title or the close with nothing under it.

## 8. Keep few, bank the rest, hand it over

- **The bar:** under 12 goes to the bank; 15 or more stands by itself; 12 to 14 is the judge's call (`H/COMO-SE-JUZGA.md`), and it says so beside its score until the judge has answered.
- At most ten in the book, so a better one sends the weakest to the bank. Move the entry into `historias.json`, run `historias.py` again (it compares the openings and the questions of all of them), and keep the listener's scores: «SLUG: 3 2 3 2 2 2», one per line, with `historias.py --lectura DATE FILE`.
- What falls goes whole to a `banco.json` in the round's folder (`todo.py` checks every bank), and its README says why it fell and what would bring it back. What was heard but not yet checked waits in a `candidatas.json` beside it.
- A fact that no Día has is offered to one in `H/propuestas/`. Search first (`mira.py --busca`): the six «new» facts of one story already belonged to another round.
- `python3 H/todo.py` runs every check of the series. Commit by path in the research repo and push, then update his page (`H/README.md`, «Update his page»).
- Tell Ricardo about three, not ten: each one as an arc, in two or three lines of plain Spanish, in the words someone would forward it with. Then how many fell and why, and what nobody has checked.

Write the stories down before you open the evidence again. One more source always feels useful, and what is only in your context gets lost.

## What a story can't do

- **Order lies too.** Two true lines side by side made the listener believe a cause that nobody had said. Ask what they believe now, and put in the date or the name that was missing.
- Never an intent, a crime or a cause of ours as fact. A reading of ours is labelled as ours (`.claude/rules/evidence.md`, «Patterns, not proof»).
- Officials by office; never a private person's name, home or corner. Nothing that hints how to vote.
- `.claude/rules/vetos.md` lists what Ricardo has already rejected.
