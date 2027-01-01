#!/bin/sh
# sh baja.sh CARPETA: baja el relieve (Terrain Tiles, AWS) y el lago (OpenStreetMap) y deja dem.npz y lago.json
set -e
AQUI=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1/teselas"; SAL=$(cd "$1" && pwd)
curl -sS --fail --parallel --parallel-max 16 --max-time 90 "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/11/[432-442]/[900-909].png" -o "$SAL/teselas/#1_#2.png"
curl -sS --fail --retry 4 --retry-delay 5 -m 40 -A 'map-script' --data-urlencode 'data=[out:json][timeout:60];rel["natural"="water"]["name"="Lago de Chapala"];out geom;' https://overpass-api.de/api/interpreter -o "$SAL/lago.json"
python3 "$AQUI/junta.py" "$SAL/teselas" "$SAL/dem.npz"
