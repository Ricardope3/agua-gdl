#!/bin/zsh
# Baja de OpenStreetMap (Overpass) la red de calles con sus nodos, semáforos, altos, topes, vueltas prohibidas y vías del BRT.  zsh trafico_baja.sh [CARPETA]
# Una consulta a la vez y con pausa: con varias juntas el servidor responde 504.
D=${1:-~/Movies/agua-gdl/ciudad-3d/osm-trafico}; mkdir -p $D; T="20.42,-103.62,20.82,-103.16"
q() { local i; [[ -s $D/$1.json ]] && return; for i in 1 2 3 4 5 6; do curl -s --compressed -m 280 -A "map-bake/1.0" -o $D/$1.tmp --data-urlencode "data=[out:json][timeout:240][maxsize:1000000000];$2" https://overpass-api.de/api/interpreter; if head -c 80 $D/$1.tmp | grep -q '"version"' && tail -c 20 $D/$1.tmp | grep -q '}'; then mv $D/$1.tmp $D/$1.json; echo "$1 $(stat -f %z $D/$1.json)"; sleep 4; return; fi; echo "$1 intento $i: $(head -c 200 $D/$1.tmp | tr '\n' ' ')"; sleep $((20 * i)); done; rm -f $D/$1.tmp; echo "no bajó $1"; }
q nodos "(node[highway~'^(traffic_signals|stop|give_way|crossing|mini_roundabout|turning_circle|turning_loop|speed_camera|street_lamp|bus_stop)\$']($T);node[traffic_calming]($T);node[traffic_signals]($T););out body;"
q vueltas "rel[type=restriction]($T);out body;"
q brt "(way[highway=busway]($T);way[service=busway]($T);way[highway][busway]($T);way['lanes:psv']($T);way['busway:lanes']($T);way[highway=service][access=no][bus]($T);way[highway=service][psv]($T););out body geom;"
for a in 20.42 20.50 20.58 20.66 20.74; do for o in -103.62 -103.528 -103.436 -103.344 -103.252; do b=$(printf "%.3f,%.3f,%.3f,%.3f" $a $o $(($a+0.08)) $(($o+0.092))); q red_$(printf "%.3f_%.3f" $a $o) "way[highway~'^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|busway|road)(_link)?\$']($b);out body geom qt;"; done; done
echo LISTO
