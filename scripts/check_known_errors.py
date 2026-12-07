#!/usr/bin/env python3
"""Fail when a known factual error comes back anywhere it could be published or filed.

    python3 scripts/check_known_errors.py            scan the repo, plus research/ when present
    python3 scripts/check_known_errors.py PATH ...   scan these files or folders too (e.g. ~/agua-gdl-notes)

The errors live in KNOWN_ERRORS (pipelines/copy_rules.py). Unlike lint_copy.py this reads inside
quotes too: several errors were misquotes. research/ is gitignored, so CI scans only tracked files.
Review records quote the errors on purpose and are skipped: fact-check-* files, error-hunt-* folders,
findings.json in verification-* folders, audit-* folders, dated rounds with «audit» among the words
of their name (verification-2026-11-29-audit, not auditorias-siapa-2025) and experiment «-before-»
snapshots. So are lines that name KNOWN_ERRORS, which restate a rule. Others' text and files kept off git are skipped
too: the pages a verification round fetched (paginas/ directly in a verificacion-* or verification-*
folder) and whatever git ignores in each folder's own repo, such as a virtualenv, downloads, ZonaDocs'
articles (research/estilo-zonadocs/corpus/), and the Wrapped film's third-party pictures and clips and
a build of the film whose sources are tracked and read. A folder git ignores is skipped whole and
counted; a file named on the command line is always read.
"""
import os
import pathlib
import re
import subprocess
import sys
import unicodedata

root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "pipelines"))
from copy_rules import known_errors, source_span  # noqa: E402

SUFFIXES = {".html", ".json", ".md", ".py", ".go", ".txt", ".yml", ".mjs", ".js", ".ics", ".xml", ".svg", ".csv", ".webmanifest"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", "worktrees", "combined", "text", "extracted", "ocr-images", "public-sources", "responses", "captures"}
SKIP_FILES = {root / "pipelines/copy_rules.py"}
DEFAULT = ["web", "docs", ".claude", ".github", "pipelines", "experiments", "api", "AGENTS.md", "README.md", "research"]
DATED = re.compile(r"\d{4}-\d\d-\d\d")
GIT_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}  # a hook's GIT_DIR names the hook's repo
_ignored = {}


def ignored(folder):
    """(at, paths): where folder sits in its repo and the paths git ignores there, both relative to the
    repo's top, folders ending in /. Outside a repo, or when git fails or names the folder another way
    (case, a link), (None, set()), and everything is read."""
    try:
        r = subprocess.run(["git", "-C", str(folder), "rev-parse", "--show-toplevel"], capture_output=True, text=True, env=GIT_ENV)
        if r.returncode:
            return None, set()
        top = pathlib.Path(r.stdout.strip()).resolve()
        at = folder.resolve().relative_to(top)
        if top not in _ignored:
            r = subprocess.run(["git", "-C", str(top), "ls-files", "--others", "--ignored", "--exclude-standard", "--directory", "-z"],
                               capture_output=True, env=GIT_ENV)
            _ignored[top] = ({unicodedata.normalize("NFC", e) for e in r.stdout.decode("utf-8", "surrogateescape").split("\0") if e}
                             if r.returncode == 0 else set())
    except (OSError, ValueError):
        return None, set()
    return at, _ignored[top]


def is_ignored(rel, paths):
    s = unicodedata.normalize("NFC", rel.as_posix())  # git lists names precomposed; macOS may store them decomposed
    return s in paths or any(s[:i + 1] in paths for i, c in enumerate(s) if c == "/")


def audit_folder(name):
    """audit-*, or a dated round with «audit» among the words of its name (verification-2026-11-29-audit)."""
    return name.startswith("audit-") or ("audit" in name.split("-") and DATED.search(name) is not None)


def files(paths, skipped):
    """The files to read under paths; those git ignores go to skipped instead."""
    for p in paths:
        if p.is_file():
            yield p
        elif p.is_dir():
            at, gone = ignored(p)
            for f in sorted(p.rglob("*")):
                dirs = f.relative_to(p).parts[:-1]
                if (f.is_file() and f.suffix in SUFFIXES and not f.name.startswith("fact-check-") and not (f.name == "findings.json" and any(d.startswith(("verification-", "error-hunt-")) for d in f.parts)) and not ("-before-" in f.name and "experiments" in f.parts)
                        and not any(d.startswith("error-hunt-") for d in dirs)
                        and not any(audit_folder(d) for d in dirs)
                        and not any(a.startswith(("verificacion-", "verification-")) and b == "paginas" for a, b in zip(f.parts, f.parts[1:-1]))
                        and not SKIP_DIRS & set(dirs)):
                    if at is not None and is_ignored(at / f.relative_to(p), gone):
                        skipped.append(f)
                    else:
                        yield f


def scan(f):
    hits = []
    try:
        text = f.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None
    if f.suffix == ".ics":
        # A calendar folds long lines mid-word (newline + space) and escapes commas: read the
        # logical lines, so the line numbers are theirs, not the file's.
        text = re.sub(r"\\([,;])", r"\1", re.sub(r"\r?\n[ \t]", "", text)).replace("\\n", " ").replace("\\N", " ")
    for n, line in enumerate(text.splitlines(), 1):
        if "KNOWN_ERRORS" in line:
            continue
        for e, m in known_errors(line):
            a, b = source_span(line, m.start(), m.end())  # m is a match in the folded line
            hits.append(f"{f}:{n}: [{e['id']}] «{line[max(0, a - 40):b + 40].strip()}»: {e['msg']}")
    return hits


def main(argv):
    paths = [root / p for p in DEFAULT if (root / p).exists()] + [pathlib.Path(a).expanduser() for a in argv]
    skipped = []
    read = {f: scan(f) for f in files(paths, skipped) if f.resolve() not in SKIP_FILES}
    scanned = [f for f, found in read.items() if found is not None]
    hits = [h for f in scanned for h in read[f]]
    for h in hits:
        print(h)
    calendars = sum(f.suffix == ".ics" for f in scanned)
    print(f"{len(scanned)} files scanned, {calendars} of them calendars; {len(read) - len(scanned)} unreadable as UTF-8; "
          f"{len(skipped)} skipped because git ignores them")
    if not scanned or (not calendars and (root / "web/calendario").is_dir()):
        print("nothing to scan: the check covered no files, or none of web/calendario's calendars")
        return 1
    if hits:
        print(f"{len(hits)} known error(s) found; fix them or, if the line is right, make it state the correct form")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
