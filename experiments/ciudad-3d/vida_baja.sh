#!/bin/zsh
# Baja de OpenStreetMap (Overpass) y de KayKit lo que usa vida.py.  zsh vida_baja.sh [CARPETA]
# Una consulta a la vez: con varias juntas el servidor responde 504. KayKit City Builder Bits, de Kay Lousberg, es CC0.
D=${1:-~/Movies/agua-gdl/ciudad-3d/osm-vida}; mkdir -p $D/kaykit/m; B="20.50,-103.56,20.80,-103.20"; C="20.64,-103.42,20.70,-103.33"
q() { [[ -s $D/$1.json ]] && return; for i in 1 2 3; do curl -s -m 100 -A "map-bake/1.0" -o $D/$1.json --data-urlencode "data=[out:json][timeout:60];$2" https://overpass-api.de/api/interpreter; head -c 60 $D/$1.json | grep -q '{' && return; sleep 15; done; rm -f $D/$1.json; echo "no bajó $1"; }
q avenidas "way[highway~'^(motorway|trunk|primary|secondary|tertiary)\$'][name]($B);out tags geom;"
q comida "nwr[amenity~'^(restaurant|fast_food|cafe|bar|ice_cream)\$'][name]($B);out tags center;"
q calle "(nwr[amenity=pharmacy][name~'Simi',i]($B);nwr[amenity=pharmacy][brand~'Simi',i]($B););out tags geom;"
q peatonal "(way[highway=pedestrian]($C);way[highway=footway][bridge]($B););out tags geom;"
K=https://raw.githubusercontent.com/KayKit-Game-Assets/KayKit-City-Builder-Bits-1.0/main/addons/kaykit_city_builder_bits/Assets/gltf
for f in citybits_texture.png {car_sedan,car_hatchback,car_stationwagon,car_taxi,bench,bush}.{gltf,bin}; do [[ -s $D/kaykit/m/$f ]] || curl -s -m 60 -o $D/kaykit/m/$f $K/$f; done
