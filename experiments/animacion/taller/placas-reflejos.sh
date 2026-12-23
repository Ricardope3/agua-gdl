#!/bin/sh
# placas-reflejos.sh [carpeta de las comparaciones] [carpeta de salida]: rehace las láminas que lee reflejos-agua/film.html.
# Los videos originales ya no están en esta Mac; la mitad izquierda de comparacion-v1..v3.mp4 es ese original, a 1080 de ancho en vez de 2160,
# así que las láminas salen algo más suaves que las primeras. Usa los guiones y los cuadros que dice reflejos-agua/README.md.
# Son obra de la autora: se quedan fuera del repo. Tarda unos cinco minutos.
set -eu
A=$(cd "$(dirname "$0")/../reflejos-agua" && pwd); M=${1:-$HOME/Movies/agua-gdl/reflejos-agua}; P=${2:-$M/placas}
T=$(mktemp -d); mkdir -p "$T/ref" "$T/tex" "$P"
# Si se detiene a la mitad, detiene también lo que dejó corriendo, y las láminas de antes se quedan como estaban.
limpia() { for j in $(jobs -p); do kill "$j" $(pgrep -P "$j") 2>/dev/null || true; done; rm -rf "${T:?}" "${P:?}/.nuevas"; }
trap limpia EXIT; trap 'exit 130' INT TERM HUP
espera() { for p in "$@"; do wait "$p"; done; }   # con set -e, si uno falla se detiene todo

a=; for n in 1 2 3; do
  ffmpeg -v error -y -i "$M/comparacion-v$n.mp4" -vf "crop=1080:1528:0:0,scale=2160:3056:flags=lanczos" -an -c:v libx264 -preset ultrafast -crf 8 -pix_fmt yuv420p "$T/ref/v$n.mp4" </dev/null & a="$a $!"; done
espera $a; echo "originales listos"
python3 "$A/preparar.py" "$T/ref" "$T/tex"; echo "láminas de rocas y luz listas"

export HYBRID=1 FAR0=.95
momentos() { n=$1; OUT=softmo python3 "$A/base_momento.py" "$T/ref" "$T/tex" "$n" "$2"; OUT=mb python3 "$A/base_momento.py" "$T/ref" "$T/tex" "$n" "$3"
  OUT=mc python3 "$A/base_momento.py" "$T/ref" "$T/tex" "$n" "$4"; OUT=md python3 "$A/base_momento.py" "$T/ref" "$T/tex" "$n" "$5"
  if [ "$n" != 3 ]; then python3 "$A/sin_rayos.py" "$T/tex" "$n" mb mc md; fi; }
momentos 1 160 20 300 440 & a=$!; momentos 2 515 95 235 375 & b=$!; momentos 3 26 166 306 446 & c=$!
espera $a $b $c

rm -rf "${P:?}/.nuevas"; mkdir "$P/.nuevas"   # primero todas aparte: si falta una, no se mezclan con las de antes
for n in 1 2 3; do for k in softmo lo hi med aux txt fx q80 mb mc md; do cp "$T/tex/$k$n.png" "$P/.nuevas/"; done; done; cp "$T/tex/params.json" "$P/.nuevas/"
mv "$P"/.nuevas/* "$P/"
echo "33 láminas en $P"
