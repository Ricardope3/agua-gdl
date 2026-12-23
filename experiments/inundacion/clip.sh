#!/bin/sh
# Graba el clip en cuatro partes a la vez y le pone la lluvia (ruido, no una grabación): sh clip.sh CARPETA  (con el servidor «experiments» prendido)
set -e; K=$(dirname "$0"); C=$1/cuadros; U="http://localhost:7200/experiments/inundacion/?clip"; mkdir -p "$C"
node "$K/graba.mjs" "$C" "$U" --de 0 --a 127 & a=$!; node "$K/graba.mjs" "$C" "$U" --de 128 --a 254 & b=$!; node "$K/graba.mjs" "$C" "$U" --de 255 --a 382 & c=$!; node "$K/graba.mjs" "$C" "$U" --de 383 --a 509 & d=$!
wait $a; wait $b; wait $c; wait $d
ffmpeg -v error -y -framerate 30 -i "$C/%05d.jpg" -f lavfi -i "anoisesrc=color=pink:r=48000:d=17:a=.35:seed=7" -f lavfi -i "anoisesrc=color=brown:r=48000:d=17:a=.5:seed=3" -filter_complex "[1]highpass=f=900,lowpass=f=9000[a];[2]lowpass=f=300[b];[a][b]amix=2:normalize=0,afade=t=in:st=1.4:d=2.4,volume='if(lt(t,10),1,max(.45,1-.18*(t-10)))':eval=frame,afade=t=out:st=15.6:d=1.4,aformat=channel_layouts=stereo[s]" -map 0:v -map "[s]" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 160k -movflags +faststart -t 17 "$1/prueba-plaza-del-sol.mp4" </dev/null
