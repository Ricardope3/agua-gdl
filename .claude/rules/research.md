---
paths:
  - "research/**"
---

# research/ (private, a separate repo)

`research/` is git-ignored here and exists only in the main checkout, so a worktree reads it at `~/agua-gdl/research/`. Its front door is `~/agua-gdl/research/README.md`: a map, by tema, of everything researched in this repo, in `research/` and in the notes repo.

- Before you search the web, draft a request or open a round, look at what exists: `python3 ~/agua-gdl/research/tools/buscar.py nestle pozo` (separate words find the files that hold all of them, words inside quotes are one phrase; it ignores accents and capitals and ends with what it covered), then the tema's dossier in `~/agua-gdl/research/temas/`. A PNT id or a folio: `python3 ~/agua-gdl/research/tools/mapa.py id F70`.
- A subagent with no shell (`buscador`, `recolector`) gets the dossier's path in its brief, and `~/agua-gdl/research/CATALOGO.md` to Grep. Grep needs the path: from this repo's root it skips `research/`.
- A new investigation is one folder with a README, never a loose file at the top of `research/`. When the round ends, name the folder in its tema: `python3 ~/agua-gdl/research/tools/mapa.py check` fails until you do.
- Filing a round doesn't close it. Read the fact lists of the Días not yet posted (`hechos/dia-*.json` in the newest `~/agua-gdl/research/serie-dia-*/`; since 23 Dec 2026 Ricardo chooses facts and says the script himself), and any script he has dictated (`guion-dia-*.md`), against what it found. Correct each fact it contradicts, never its `id`, as `~/agua-gdl/research/serie-dia-*/hechos/README.md` says («Change or add a fact»), tell him if a script he dictated says it, and write in the round's README which lists you read. Its video ideas go in `ideas*.md`, named in the newest `serie-dia-*` README and in `~/agua-gdl/research/temas/videos-difusion.md` (the same check fails until they are). On 22 Dec 2026 a round was handed over without this, with a script (we wrote them then) still saying a figure that a city council's own minutes corrected.
- Paths there are evidence (ledgers pin `file:line`, `SHA256SUMS` seal files). Before you move or rename a folder, follow the README's «Moving or renaming».
- Write each finding into the round the day you find it, and the deliverable before you read the evidence again: a long session loses what is only in its context.
- When the press cites a study, a contract or a release, look for the document itself on the body's own site before you write: it corrects dates and figures and gives better quotes.
- An official page that refuses `curl` often opens in Ricardo's Chrome, and its viewers only in a browser: read them as any visitor would, never past a captcha, a login or a security warning. What still doesn't open goes in a list of blocked links in the round, for Ricardo to try.
- Before each commit of a round run `python3 ~/agua-gdl/research/tools/privacidad.py FOLDER`. What names private people (contracts, registers, payment lists, a news page's sidebar) stays out of git, with its hash and address in it and what it says in our words. File names, folder names and web addresses carry names too, and a page that blocks the visit prints the visitor's internet address.
- It has its own commits and hooks: commit by path as `soporte@aguagdl.com`, push it after each commit without asking (Ricardo, 15 Dec 2026), and never add its files to this repo.
- The series' facts, and carousel and post scripts written here, follow «Patterns, not proof» and «Everyday words» in `.claude/rules/evidence.md`. The research pre-commit runs `python3 ~/agua-gdl/research/tools/jerga.py` on what is staged in files named `guion*.md`: it reads the voice from «>» lines and names a script with none as not checked.
