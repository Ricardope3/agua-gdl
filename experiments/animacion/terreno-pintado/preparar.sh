#!/bin/sh
# Baja el relieve y los trazos, y deja las capas y el programa listos.  sh preparar.sh CARPETA  (fuera del repo; la ciudad la pone después preparar_ciudad.sh)
set -eu
D=${1:?carpeta de trabajo}; K=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D/cem" "$D/osm"
PATH=/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH
# Jalisco (14) y Michoacán (16): la orilla sur de Chapala cae en el archivo de Michoacán
cem() { [ -s "$D/cem/$2" ] || { curl -fsS -m 300 -o "$D/cem/$1.zip" "https://www.inegi.org.mx/app/geo2/elevacionesmex/DownloadFile.do?file=CEM_V3_20170619_R30_E$1.zip&res=30&entidad=$1"; unzip -oq "$D/cem/$1.zip" -d "$D/cem/$1"; mv "$D/cem/$1"/* "$D/cem"; rm -r "$D/cem/$1.zip" "$D/cem/$1"; }; }
cem 14 Jalisco15_r30m.bil; cem 16 Michoacan15_r30m.bil
gdalwarp -q -overwrite -t_srs EPSG:32613 -te 636000 2212000 720000 2326000 -tr 30 30 -r cubic -srcnodata 32767 -dstnodata 32767 "$D/cem/Michoacan15_r30m.bil" "$D/cem/Jalisco15_r30m.bil" "$D/dem.tif"
gdal_translate -q -of ENVI -ot Float32 "$D/dem.tif" "$D/dem.f32"
# Overpass contesta «200» aunque se quede a medias, y solo lo dice en «remark»: esa respuesta no se guarda
osm() { [ -s "$D/osm/$1" ] || { curl -fsS -m 100 -A 'terrain-still/1.0' --data-urlencode "data=$2" https://overpass-api.de/api/interpreter -o "$D/osm/$1.tmp"
  python3 -c 'import json, sys; j = json.load(open(sys.argv[1])); sys.exit("Overpass no terminó: " + j["remark"] if j.get("remark") else None if j["elements"] else "Overpass contestó vacío")' "$D/osm/$1.tmp"; mv "$D/osm/$1.tmp" "$D/osm/$1"; }; }
osm canales.json '[out:json][timeout:80];(way["waterway"~"canal|river"](20.25,-103.45,20.72,-102.95);way["waterway"]["name"~"Pintas|Atequiza|Ahogado|Aurora",i](20.25,-103.45,20.72,-102.95);nwr["name"~"Presa.*(Corona|Pintas)",i](20.25,-103.45,20.72,-102.95););out geom;'
osm agua.json '[out:json][timeout:80];(relation["natural"="water"]["name"](20.08,-103.55,20.78,-102.85);way["natural"="water"]["name"](20.08,-103.55,20.78,-102.85););out geom;'
osm rio.json '[out:json][timeout:80];(way["waterway"="river"]["name"~"Santiago|Verde",i](20.28,-103.6,21.0,-102.8);relation["natural"="water"]["name"="Lago de Chapala"](20.08,-103.55,20.4,-102.6););out geom;'
python3 "$K/ruta.py" "$D"
python3 "$K/capas.py" "$D"
cc -O3 -ffast-math -o "$D/pinta" "$K/pinta.c" -lpthread
