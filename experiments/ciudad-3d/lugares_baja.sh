#!/bin/zsh
# Baja de OpenStreetMap (Overpass) los lugares con nombre que usa lugares.py.  zsh lugares_baja.sh [CARPETA]
# Una consulta a la vez: con varias juntas el servidor responde 504.
D=${1:-~/Movies/agua-gdl/ciudad-3d/osm-lugares}; mkdir -p $D; B="20.50,-103.56,20.80,-103.20"
q() { [[ -s $D/$1.json ]] && return; for i in 1 2 3; do curl -s -m 60 -A "mapa-gdl/1.0" -o $D/$1.json --data-urlencode "data=[out:json][timeout:50];$2" https://overpass-api.de/api/interpreter; head -c 60 $D/$1.json | grep -q '{' && ! grep -q '"remark"' $D/$1.json && return; sleep 10; done; rm -f $D/$1.json; echo "no bajó $1"; }
q verde "(wr[leisure~'^(park|garden|nature_reserve|stadium|sports_centre|golf_course|water_park)\$'][name]($B);wr[boundary=protected_area][name]($B);wr[landuse~'^(cemetery|forest)\$'][name]($B);wr[natural~'^(water|wood)\$'][name]($B);nwr[natural~'^(peak|spring)\$'][name]($B););out tags bb;"
q turismo "nwr[tourism~'^(museum|zoo|theme_park|attraction|viewpoint|gallery|aquarium)\$'][name]($B);out tags bb;"
q historia "nwr[historic][name]($B);out tags bb;"
q cultura "nwr[amenity~'^(theatre|arts_centre|library|planetarium|conference_centre|exhibition_centre|events_venue)\$'][name]($B);out tags bb;"
q servicios "(nwr[amenity~'^(hospital|university|college|marketplace|bus_station|courthouse|townhall|prison)\$'][name]($B);nwr[building~'^(hospital|university|government|train_station|cathedral)\$'][name]($B);nwr[office=government][name][wikidata]($B);nwr[aeroway~'^(aerodrome|terminal)\$'][name]($B);nwr[place=square][name]($B););out tags bb;"
q compras "(wr[shop~'^(mall|department_store)\$'][name]($B);node[shop=mall][name]($B););out tags bb;"
q templos "nwr[amenity=place_of_worship][name]($B);out tags bb;"
# las orillas de lo grande, para que el nombre siga a quien se mete al parque; y por nombre, lo conocido que no cae en las clases de arriba
q orillas "(wr[leisure~'^(park|nature_reserve|golf_course)\$'][name]($B);wr[boundary=protected_area][name]($B);wr[landuse~'^(cemetery|forest)\$'][name]($B);wr[natural=wood][name]($B);wr[tourism=zoo][name]($B););out geom;"
q orillas2 "(wr[leisure~'^(stadium|sports_centre)\$'][name]($B);wr[amenity~'^(university|college|hospital)\$'][name]($B););out geom;"
q sueltos "nwr[name~'(Expo Guadalajara|Expo Ganadera|Arena (Guadalajara|VFG|Coliseo)|Casa Jalisco|Congreso del Estado|Palacio (Legislativo|Federal)|Mercado (de Abastos|del Mar|Corona|Alcalde)|Plaza Tapat|Parque (Revoluc|Rojo|Metropol|Trasloma)|Selva M.gica|Cosmopol|Glorieta|Rotonda|Biblioteca P.blica|Planetario|Consulado|Cruz (Roja|Verde)|Mirador|Barranca|Club Atlas|Plaza de Toros|Lienzo Charro|Exhacienda|Ex Hacienda|Hacienda|Centro Cultural|Casa de la Cultura)',i][!highway][!railway][!public_transport][!route]($B);out tags bb;"
q barrios "node[place~'^(suburb|neighbourhood|quarter|town|village)\$'][name]($B);out;"
# lo que la gente busca y no cae en lo de arriba, por su número
q buscados "(rel(id:17213578,15835129);node(id:1433127636,1454941277,1504274321,8599363820);way(1313117256););out tags bb;"
