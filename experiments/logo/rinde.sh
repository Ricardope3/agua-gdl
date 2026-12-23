#!/bin/sh
# Rinde hoja.png: las seis direcciones junto al logo de ahora.
d=$(cd "$(dirname "$0")" && pwd)
"${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --window-size=1500,1450 --screenshot="$d/hoja.png" "file://$d/hoja.html" >/dev/null 2>&1 </dev/null
ls -l "$d/hoja.png"
