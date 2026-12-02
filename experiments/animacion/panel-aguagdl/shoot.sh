#!/bin/sh
# shoot.sh <film.html> <outdir> <frame>: copia de .claude/skills/animacion/shoot.sh a 1920×1080, con tiempo virtual para que carguen fotos y recortes
f=$(printf "%06d" $3); p=$(mktemp -d)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --user-data-dir=$p --window-size=1920,1080 --force-device-scale-factor=${SCALE:-1} --virtual-time-budget=4000 --screenshot=$2/$f.png "file://$1?f=$3" >/dev/null 2>&1 </dev/null
rm -rf $p
