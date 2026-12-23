#!/bin/sh
# Rebuilds datos/ from INEGI's Continuo de Elevaciones Mexicano 3.0, Jalisco at 30 m (CEM_V3_20170619_R30_E14.zip,
# 117 MB, not kept in the repo). Download it from
#   https://www.inegi.org.mx/app/geo2/elevacionesmex/DownloadFile.do?file=CEM_V3_20170619_R30_E14.zip&res=30&entidad=14
# unzip it and pass the .bil:  sh experiments/mapas/prep.sh /path/Jalisco15_r30m.bil
# GDAL comes with Postgres.app here. -z 1.5 on Mercator metres: the hillshade is about 1.6× at this latitude. The frame is comun.js's VIEW (-103.53, 20.50, -103.14, 20.80) in Web Mercator.
# The colour ramp, rampa.txt, is a copy of /capas's (~/agua-gdl-notes/research/capas-28oct/ramp.txt).
set -eu
BIL=${1:?path to Jalisco15_r30m.bil}
RAMP=$(dirname "$0")/rampa.txt
OUT=$(dirname "$0")/datos
TMP=$(mktemp -d)
PATH=/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH
TE=$(python3 -c "
import math
R=6378137
X=lambda l:R*math.radians(l)
Y=lambda p:R*math.log(math.tan(math.pi/4+math.radians(p)/2))
print(X(-103.53),Y(20.50),X(-103.14),Y(20.80))")
gdalwarp -q -overwrite -t_srs EPSG:3857 -te $TE -ts 2048 0 -r bilinear "$BIL" "$TMP/view.tif"
gdaldem hillshade -q -multidirectional -z 1.5 "$TMP/view.tif" "$TMP/hill.tif"
gdaldem color-relief -q "$TMP/view.tif" "$RAMP" "$TMP/color.tif"
mkdir -p "$OUT"
gdal_translate -q -of JPEG -co QUALITY=85 "$TMP/hill.tif" "$OUT/sombra.jpg"
gdal_translate -q -of JPEG -co QUALITY=85 "$TMP/color.tif" "$OUT/color.jpg"
# heights: Int16 little-endian, 512 × 421 cells of 84.8 m (relieve-3d.html's GW, GH, CELDA), 32767 = no data
gdal_translate -q -of ENVI -ot Int16 -outsize 512 0 -r average "$TMP/view.tif" "$TMP/alt.bin"
cp "$TMP/alt.bin" "$OUT/alturas.bin"
rm -f "$OUT"/*.aux.xml
rm -r "$TMP"
