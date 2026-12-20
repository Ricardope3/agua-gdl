---
paths:
  - "research/**"
---

# research/ (private, a separate repo)

`research/` is git-ignored here and exists only in the main checkout, so a worktree reads it at `~/agua-gdl/research/`. Its front door is `~/agua-gdl/research/README.md`: a map, by tema, of everything researched in this repo, in `research/` and in the notes repo.

- Before you search the web, draft a request or open a round, look at what exists: `python3 ~/agua-gdl/research/tools/buscar.py nestle pozo` (it ignores accents and capitals and ends with what it covered), then the tema's dossier in `~/agua-gdl/research/temas/`. A PNT id or a folio: `python3 ~/agua-gdl/research/tools/mapa.py id F70`.
- A subagent with no shell (`buscador`, `recolector`) gets the dossier's path in its brief, and `~/agua-gdl/research/CATALOGO.md` to Grep. Grep needs the path: from this repo's root it skips `research/`.
- A new investigation is one folder with a README, never a loose file at the top of `research/`. When the round ends, name the folder in its tema: `python3 ~/agua-gdl/research/tools/mapa.py check` fails until you do.
- Paths there are evidence (ledgers pin `file:line`, `SHA256SUMS` seal files). Before you move or rename a folder, follow the README's «Moving or renaming».
- It has its own commits and hooks: commit by path as `soporte@aguagdl.com`, and never add its files to this repo.
- Video, carousel and post scripts written here follow «Patterns, not proof» and «Everyday words» in `.claude/rules/evidence.md`. The research pre-commit runs `python3 ~/agua-gdl/research/tools/jerga.py` on what is staged in files named `guion*.md`: it reads the voice from «>» lines and names a script with none as not checked.
