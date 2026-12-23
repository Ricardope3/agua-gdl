#!/bin/sh
# La ciudad encima del relieve: edificios, árboles, calles y ríos.  sh preparar_ciudad.sh CARPETA   (la misma de preparar.sh, que va primero)
# Antes de correrlo, pregúntale a Ricardo: overture.py y ciudad_formas.py hacen que duckdb baje sus extensiones httpfs y spatial, que son programas.
# Baja unos 3 GB y tarda minutos. Lo que ya está no se vuelve a bajar: para rehacer solo las capas, borra ciudad/altura.u8 y vuelve a correrlo.
set -eu
D=$(cd "${1:?carpeta de trabajo}" && pwd); K=$(cd "$(dirname "$0")" && pwd); C="$D/ciudad"; mkdir -p "$C/alt" "$C/chm"
PATH=/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH; export GDAL_CACHEMAX=256 C
[ -s "$D/alturas.f32" ] || { echo "Falta el relieve: corre antes preparar.sh $D"; exit 1; }
python3 "$K/overture.py" "$C"
# «wait» a secas no dice si algo falló: se espera a cada proceso, y con uno que falle se para aquí
T=; espera() { mal=; for p in $T; do wait "$p" || mal=1; done; T=; [ -z "$mal" ] || { echo "Falló $1. Al repetir, lo que sí quedó no se vuelve a hacer."; exit 1; }; }
o() { [ -s "$C/$4" ] || python3 "$K/overture.py" "$C" "$1" "$2" "$3" "$4"; }
o buildings building "id,height,num_floors,class,subtype,names.primary nombre,sources[1].dataset fuente" edif.parquet & T="$T $!"
o transportation segment "subtype,class" calles.parquet & T="$T $!"
o base land_use "subtype,class,names.primary nombre" uso.parquet & T="$T $!"
o base water "subtype,class,names.primary nombre,is_intermittent,level,cast(source_tags as varchar) tags" agua.parquet & T="$T $!"
espera "la descarga de Overture"
# todo a una malla de 2.5 m (UTM 13N): alturas de Google en centímetros, árboles de Meta en metros
E="-te 645000 2255000 694000 2303000 -tr 2.5 2.5 -t_srs EPSG:32613 -q -overwrite -of ENVI -multi"
if [ ! -s "$C/alt25.u16" ]; then
  xargs -P 8 -n 1 sh -c 'o="$C/alt/$(basename "$1")"; [ -s "$o" ] || { gdal_translate -q -of GTiff -b 2 -tr 2 2 -r average -ot UInt16 -scale 0 655.35 0 65535 -a_nodata none -co COMPRESS=LZW -co TILED=YES "$1" "$o.tmp" && mv "$o.tmp" "$o"; }' _ < "$K/alturas_google.txt"
  # el 0 es «sin dato»: si no se dice, donde dos teselas se enciman una celda vacía borra la buena y 307 mil edificios pierden su altura
  gdalbuildvrt -q -overwrite -srcnodata 0 -vrtnodata 0 "$C/alt.vrt" "$C"/alt/*.tif
  gdalwarp $E -r bilinear -srcnodata 0 -dstnodata 0 -ot UInt16 "$C/alt.vrt" "$C/alt25.tmp"; mv "$C/alt25.tmp" "$C/alt25.u16"
fi
if [ ! -s "$C/chm25.u8" ]; then
  for k in 023301102 023301120 023301103 023301121; do [ -s "$C/chm/$k.tif" ] || { curl -fsS -C - -m 900 -o "$C/chm/$k.tmp" "https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/$k.tif" && mv "$C/chm/$k.tmp" "$C/chm/$k.tif"; } & T="$T $!"; done
  espera "la descarga de los árboles"
  gdalwarp $E -r average -ot Byte "$C/chm/023301102.tif" "$C/chm/023301120.tif" "$C/chm/023301103.tif" "$C/chm/023301121.tif" "$C/chm25.tmp"; mv "$C/chm25.tmp" "$C/chm25.u8"
fi
if [ ! -s "$C/altura.u8" ]; then
  rm -f "$C"/formas*.bin "$C/bloques.u8"; for p in base 0 1 2 3; do python3 "$K/ciudad_formas.py" "$C" $p & T="$T $!"; done; espera "el paso de los edificios a UTM"
  cat "$C/formas_base.bin" "$C/formas_0.bin" "$C/formas_1.bin" "$C/formas_2.bin" "$C/formas_3.bin" > "$C/formas.bin"
  cc -O3 -o "$C/malla" "$K/ciudad_malla.c" -lm; "$C/malla" "$C"; rm -f "$C"/formas*.bin "$C/malla"
fi
python3 "$K/ciudad_campos.py" "$C"
cc -O3 -ffast-math -DCIUDAD -o "$D/pinta-ciudad" "$K/pinta.c" -lpthread
echo "Lista. Prueba: python3 $K/cuadros.py ciudad --rapido --carpeta $D"
