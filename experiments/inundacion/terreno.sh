#!/bin/sh
# Junta las hojas de relieve del INEGI (carpetas en CARPETA/inegi, ya descomprimidas) en una malla de 5 m: sh terreno.sh CARPETA
G=$1/inegi; set -e
find "$G/" -iname '*.bil' | sort -r | tr '\n' '\0' | xargs -0 sh -c 'd=$0; gdalwarp -q -overwrite -t_srs EPSG:32613 -te 650000 2276000 674000 2295000 -tr 5 5 -r bilinear -srcnodata -3.4028231e+38 -dstnodata -9999 -of ENVI -ot Float32 "$@" "$d"' "$1/mde5.f32"
