#!/usr/bin/env python3
"""Fails when a script of the 3D map holds a character above U+00FF.

One such character makes the browser keep the whole file at two bytes a letter,
twice the memory. In a string or a template write its escape; in a comment use
plain letters. Usage: check_letras_3d.py [web folder]"""
import sys
from pathlib import Path

web = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "web"
files = sorted(web.glob("guadalajara-3d*.js")) + sorted(web.glob("hitos/*.js"))
bad = [f"{p.relative_to(web)}:{n}: U+{ord(c):04X}" for p in files
       for n, line in enumerate(p.read_text(encoding="utf-8").split("\n"), 1) for c in line if ord(c) > 255]
if not files:
    sys.exit(f"no map scripts in {web}")
if bad:
    sys.exit("write these as escapes (or plain letters in a comment):\n" + "\n".join(bad))
print(f"{len(files)} map scripts, no wide characters")
