#!/bin/sh
# tirar.sh <receta> <formato: cartel|post|historia> <out.png> [extra query, e.g. "t=2&grano=3"]: one PNG of a recipe, headless Chrome
d=$(cd "$(dirname "$0")/.." && pwd); case "$2" in post) s=1080,1350;; historia) s=1080,1920;; *) s=1080,1528;; esac
p=$(mktemp -d)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$p" --window-size=$s --virtual-time-budget=4000 --screenshot="$3" "file://$d/plantilla.html?c=$1&formato=$2&$4" >/dev/null 2>&1 </dev/null
rm -rf "$p"
