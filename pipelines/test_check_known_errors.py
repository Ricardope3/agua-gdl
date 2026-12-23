import pathlib
import sys
import tempfile
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import check_known_errors as ck  # noqa: E402

DATE = "31 de marzo de " + "2027"  # split, or the check flags this file
ERROR = f"La rotación termina el {DATE}."


class Folders(unittest.TestCase):
    def test_skips_audit_folders_and_dated_audit_rounds(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            skip = ("audit-2026-11-18", "x/audit-twin-frozen", "verification-2026-11-29-audit",
                    "x/verification-2026-11-03-rules-audit", "citation-audit-2026-11-03")
            read = ("security-audit", "auditorias", "auditor", "audits-2026-11-18", "pre-audit-notes", "x/audit", "x/y")
            for folder in skip + read:
                (root / folder).mkdir(parents=True)
                (root / folder / "notas.md").write_text(ERROR + "\n", encoding="utf-8")
            self.assertEqual({f.parent.relative_to(root).as_posix() for f in ck.files([root], [])}, set(read))
            # A folder named on the command line is read, whatever its name.
            self.assertEqual(len(list(ck.files([root / "audit-2026-11-18"], []))), 1)


class Excerpts(unittest.TestCase):
    def test_excerpt_shows_the_error(self):
        lines = (
            " " * 60 + ERROR,  # indented further than the excerpt's 40 characters
            "Straße, ﬁn, ǅ, ½: " * 20 + ERROR,  # each repeat folds 5 characters longer
            unicodedata.normalize("NFD", "Según él, sí: " * 20 + ERROR),  # each accent folds away
            "x" * 5000 + " " + ERROR + " " + "x" * 5000,
        )
        with tempfile.TemporaryDirectory() as d:
            for i, line in enumerate(lines):
                with self.subTest(line=i):
                    f = pathlib.Path(d) / f"{i}.md"
                    f.write_text("\n" + line + "\n", encoding="utf-8")
                    hits = ck.scan(f)
                    self.assertEqual(len(hits), 1)
                    self.assertIn(f"{f}:2: [rotation-end] «", hits[0])
                    self.assertIn(DATE, hits[0])
                    self.assertIn("termina el", hits[0])
                    self.assertLess(len(hits[0]), 300)


if __name__ == "__main__":
    unittest.main()
