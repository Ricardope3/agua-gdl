#!/bin/bash
# Gets a cloud session's machine ready to render (.claude/rules/render.md): the render tools look for Chrome and ffmpeg
# at their Mac paths, and Chrome doesn't start as root without --no-sandbox. Run once per session, before the first shot.
[ "$(uname)" = Linux ] || { echo "nube.sh: this is not a cloud session. Renders don't run on the laptop." >&2; exit 1; }
set -e
chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mkdir -p "$(dirname "$chrome")" /opt/homebrew/bin
printf '#!/bin/sh\nexec "%s" --no-sandbox "$@"\n' "${CHROMIUM:-/opt/pw-browsers/chromium}" > "$chrome"
chmod +x "$chrome"
for p in ffmpeg ffprobe; do
  bin=$(command -v "$p") || { echo "nube.sh: $p is not installed." >&2; exit 1; }
  [ "$bin" = "/opt/homebrew/bin/$p" ] || ln -sfn "$bin" "/opt/homebrew/bin/$p"
done
"$chrome" --version
# A page that asks for Helvetica Neue gets TeX Gyre Heros. System folders: Chrome here has a home folder of its own.
mkdir -p /usr/local/share/fonts/agua
cp "$(dirname "$0")"/../experiments/fuentes/*.otf /usr/local/share/fonts/agua/
cat > /etc/fonts/conf.d/00-helvetica-neue.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig><match target="pattern"><test name="family" compare="eq"><string>Helvetica Neue</string></test><edit name="family" mode="assign" binding="same"><string>TeX Gyre Heros</string></edit></match></fontconfig>
XML
fc-cache -f
case "$(fc-match "Helvetica Neue:bold")" in
  *"TeX Gyre Heros"*) echo "Helvetica Neue is drawn with TeX Gyre Heros." ;;
  *) echo "nube.sh: the stand-in for Helvetica Neue did not install." >&2; exit 1 ;;
esac
for f in "Avenir Next" "Hiragino Mincho ProN" Baskerville "Iowan Old Style" Georgia Didot Futura Menlo; do
  [ -n "$(fc-list "$f")" ] || echo "MISSING FONT: $f"
done
echo "Chrome swaps a missing font for another without an error: check a piece's font-family lines before you render it."
