#!/bin/sh
# Renders folleto.html to folleto.pdf (two letter pages, landscape) and one PNG per side.
# Usage: experiments/folleto/render.sh
set -eu
DIR=$(cd "$(dirname "$0")" && pwd)
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
URL="file://$DIR/folleto.html"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --allow-file-access-from-files \
  --print-to-pdf="$DIR/folleto.pdf" "$URL" 2>/dev/null
# 11 x 8.5 in at 150 dpi, one PNG per side.
for CARA in exterior interior; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --force-device-scale-factor=1.5625 --window-size=1056,816 \
    --screenshot="$DIR/cara-$CARA.png" "$URL#$CARA" 2>/dev/null
done
echo "wrote folleto.pdf, cara-exterior.png, cara-interior.png"
