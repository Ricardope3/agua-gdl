#!/bin/sh
# sh rinde.sh CARPETA: pinta el fondo y saca CARPETA/fuentes.png (2160 x 2700)
set -e
AQUI=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; SAL=$(cd "$1" && pwd)
[ -n "$SOLO_CARTEL" ] || python3 "$AQUI/mancha.py" "$SAL"
cp "$AQUI/cartel.html" "$SAL/cartel.html"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --user-data-dir="$SAL/.chrome" --window-size=2160,2700 --virtual-time-budget=4000 --screenshot="$SAL/fuentes.png" "file://$SAL/cartel.html" 2>/dev/null
