#!/bin/sh
# Rebuilds the relief files of /capas, /terreno and the landing: web/capas/{relieve,color,sombra}.jpg, alturas.bin and
# curvas.json, and this folder's copies in datos/. Two terrains of INEGI's, the second over the first:
#   the Continuo de Elevaciones Mexicano 3.0, Jalisco at 30 m (CEM_V3_20170619_R30_E14.zip, 122 MB, not kept), from
#   https://www.inegi.org.mx/app/geo2/elevacionesmex/DownloadFile.do?file=CEM_V3_20170619_R30_E14.zip&res=30&entidad=14
#   and the 5 m terrain model joined by experiments/ciudad-3d/terreno.py (its alturas.f32), because the first has false
#   hills of 30 to 50 m in flat city.
#   sh experiments/mapas/prep.sh /path/Jalisco15_r30m.bil ~/Movies/agua-gdl/ciudad-3d/mapa-5m
# GDAL comes with Postgres.app here; python3 needs numpy. -z 1.5 on Mercator metres: the hillshade is about 1.6× at this
# latitude. The narrow frame is comun.js's VIEW and the wide one is BOUNDS in capas.html, both in Web Mercator.
# A browser keeps these files for a day: after a rebuild, raise the ?v= in the pages that load them.
set -eu
BIL=${1:?path to Jalisco15_r30m.bil}
M5=${2:?folder with the 5 m alturas.f32}
AQUI=$(cd "$(dirname "$0")" && pwd)
OUT=$AQUI/datos
WEB=$AQUI/../../web/capas
TMP=$(mktemp -d)
PATH=/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH
te() { python3 -c "
import math,sys
w,s,e,n=map(float,sys.argv[1:]); R=6378137
X=lambda l:R*math.radians(l)
Y=lambda p:R*math.log(math.tan(math.pi/4+math.radians(p)/2))
print(X(w),Y(s),X(e),Y(n))" "$@"; }

cat > "$TMP/m5.vrt" <<V
<VRTDataset rasterXSize="2800" rasterYSize="3800"><SRS>EPSG:32613</SRS><GeoTransform>636000,30,0,2326000,0,-30</GeoTransform>
<VRTRasterBand dataType="Float32" band="1" subClass="VRTRawRasterBand"><SourceFilename relativeToVRT="0">$M5/alturas.f32</SourceFilename>
<ImageOffset>0</ImageOffset><PixelOffset>4</PixelOffset><LineOffset>11200</LineOffset><ByteOrder>LSB</ByteOrder></VRTRasterBand></VRTDataset>
V
gdal_translate -q "$TMP/m5.vrt" "$TMP/m5.tif"
vista() { # NAME WIDTH HEIGHT W S E N
  gdalwarp -q -ot Float32 -t_srs EPSG:3857 -te $(te "$4" "$5" "$6" "$7") -ts "$2" "$3" -r bilinear "$BIL" "$TMP/m5.tif" "$TMP/$1.tif"
  gdaldem hillshade -q -multidirectional -z 1.5 -compute_edges "$TMP/$1.tif" "$TMP/$1-sombra.tif"
  gdaldem color-relief -q "$TMP/$1.tif" "$AQUI/rampa.txt" "$TMP/$1-color.tif"
}
mkdir -p "$OUT"
vista cerca 2048 0 -103.53 20.50 -103.14 20.80
gdal_translate -q -of JPEG -co QUALITY=85 "$TMP/cerca-sombra.tif" "$OUT/sombra.jpg"
gdal_translate -q -of JPEG -co QUALITY=85 "$TMP/cerca-color.tif" "$OUT/color.jpg"
# heights: Int16 little-endian, 512 × 421 cells of 84.8 m (relieve-3d.html's GW, GH, CELDA), 32767 = no data
gdal_translate -q -of ENVI -ot Int16 -outsize 512 0 -r average "$TMP/cerca.tif" "$OUT/alturas.bin"

# relieve.jpg: the colour, darkened by the shading. curvas.json: every 100 m, without the loops that end as a point.
vista lejos 1600 1432 -103.660125 20.330297 -102.860150 21.000178
gdal_translate -q -of ENVI -co INTERLEAVE=BSQ "$TMP/lejos-color.tif" "$TMP/color.raw"
gdal_translate -q -of ENVI "$TMP/lejos-sombra.tif" "$TMP/sombra.raw"
gdal_contour -q -i 100 -a elev -f GeoJSON "$TMP/lejos.tif" "$TMP/todas.json"
ogr2ogr -f GeoJSON -t_srs EPSG:4326 -simplify 70 -lco COORDINATE_PRECISION=4 "$TMP/curvas.json" "$TMP/todas.json"
python3 - "$TMP" "$WEB/curvas.json" <<'P'
import json, sys
import numpy as np
t, curvas = sys.argv[1:]
c = np.fromfile(t + "/color.raw", np.uint8).reshape(3, 1432, 1600)
s = np.fromfile(t + "/sombra.raw", np.uint8).reshape(1, 1432, 1600) / 255
with open(t + "/relieve.ppm", "wb") as f:
    f.write(b"P6 1600 1432 255\n" + np.clip(c * (.51 + .55 * s), 0, 255).round().astype(np.uint8).transpose(1, 2, 0).tobytes())
fs = [{"type": "Feature", "properties": {"elev": f["properties"]["elev"]}, "geometry": f["geometry"]} for f in json.load(open(t + "/curvas.json"))["features"]
      if f["geometry"] and f["geometry"]["type"] == "LineString" and len(f["geometry"]["coordinates"]) > 3]
json.dump({"type": "FeatureCollection", "features": fs}, open(curvas, "w"), separators=(",", ":"))
P
gdal_translate -q -of JPEG -co QUALITY=85 "$TMP/relieve.ppm" "$WEB/relieve.jpg"
rm -f "$OUT"/*.aux.xml "$OUT"/*.hdr "$WEB"/*.aux.xml
cp "$OUT/sombra.jpg" "$OUT/color.jpg" "$OUT/alturas.bin" "$WEB/"
rm -r "$TMP"
