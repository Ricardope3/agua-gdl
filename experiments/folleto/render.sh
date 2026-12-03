#!/bin/sh
# Renders folleto.html to folleto.pdf (two letter pages, landscape) and one PNG per side.
# Usage: experiments/folleto/render.sh
set -eu
DIR=$(cd "$(dirname "$0")" && pwd)
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
URL="file://$DIR/folleto.html"
# Bake each coffee background (photo, opacity, fade) into a flat 300 dpi JPEG at its box's size, captured at
# twice the size (headless Chrome ignores windows under ~500 px wide) and 1.5625 device pixels per CSS pixel.
MEDIDAS=$("$CHROME" --headless=new --disable-gpu --allow-file-access-from-files --window-size=1056,816 \
  --dump-dom "$URL#medir" 2>/dev/null | sed -n 's/.*data-medidas="\([^"]*\)".*/\1/p')
[ -n "$MEDIDAS" ] || { echo "render.sh: could not measure the backgrounds" >&2; exit 1; }
TMP=$(mktemp -d)
echo "$MEDIDAS" | tr ';' '\n' | while read -r K W H; do
  ANCHO=$(awk -v v="$W" 'BEGIN { printf "%d", v * 2 + .5 }'); ALTO=$(awk -v v="$H" 'BEGIN { printf "%d", v * 2 + .5 }')
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --force-device-scale-factor=1.5625 --window-size="$ANCHO,$ALTO" \
    --screenshot="$TMP/$K.png" "$URL#hornear-$K-${ANCHO}x$ALTO" 2>/dev/null
  sips -s format jpeg -s formatOptions 85 "$TMP/$K.png" --out "$DIR/fondos/horneado-$K.jpg" >/dev/null
done
rm -r "$TMP"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --allow-file-access-from-files \
  --print-to-pdf="$DIR/folleto.pdf" "$URL" 2>/dev/null
# 11 x 8.5 in at 150 dpi, one PNG per side.
for CARA in exterior interior; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --force-device-scale-factor=1.5625 --window-size=1056,816 \
    --screenshot="$DIR/cara-$CARA.png" "$URL#$CARA" 2>/dev/null
done
echo "wrote folleto.pdf, cara-exterior.png, cara-interior.png"
