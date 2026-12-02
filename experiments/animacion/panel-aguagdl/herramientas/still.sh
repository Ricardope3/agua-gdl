#!/bin/zsh
# uso: still.sh <id> <cuadro> <carpeta> <film.html>
id=$1; f=$2; out=$3; film=$4
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --user-data-dir=$out/chr-$id --window-size=1920,1080 --virtual-time-budget=4000 --screenshot=$out/$id.png "file://$film?f=$f" >/dev/null 2>&1 </dev/null
rm -rf $out/chr-$id
