# armar.py: plantilla.src.html → plantilla.html, with aguagdl-una-tinta.svg inlined as one-colour paths (fill removed, so
# the mark takes the text colour). Run it after every edit to the .src file.
import pathlib, re
aqui = pathlib.Path(__file__).resolve().parent.parent; repo = aqui.parents[2]
svg = (repo / "aguagdl-una-tinta.svg").read_text()
svg = re.sub(r'\s*fill="#[0-9a-fA-F]+"', "", svg).replace("\n", "")
src = (aqui / "plantilla.src.html").read_text()
assert "/*LOGO*/" in src and "`" not in svg
(aqui / "plantilla.html").write_text(src.replace("/*LOGO*/", svg))
print("plantilla.html", len(src) + len(svg), "bytes")
