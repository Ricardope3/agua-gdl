import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK = re.compile(r"descargarAdjuntosPorSolicitud/([0-9A-Fa-f]{8})")
# Answers read page by page on 31 Dec 2026: none prints the applicant's name. Many answers do, so read
# every page of a new one, scans included, before adding it here; if it does, give its folio, no link.
READ = {"0BD5450F", "22E33D7A", "7322E754", "9A267087", "A75AB1FB", "B5D52163", "C175AF25", "C6A9D1E5", "FEAEFF6D"}


def unread(text):
    return {h.upper() for h in LINK.findall(text)} - READ


class AnswerLinks(unittest.TestCase):
    def test_only_answers_read_are_linked(self):
        r = subprocess.run(["git", "-C", str(ROOT), "grep", "-hIE", "descargarAdjuntosPorSolicitud/[0-9A-Fa-f]{8}"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, "no links found: the check read nothing")
        self.assertEqual(unread(r.stdout), set(), "an answer nobody read for the applicant's name is linked; see READ")

    def test_a_new_link_is_caught(self):
        self.assertEqual(unread("…/descargarAdjuntosPorSolicitud/" + "12ab34cd" + "0" * 24), {"12AB34CD"})


if __name__ == "__main__":
    unittest.main()
