#!/bin/sh
# cortar.sh <frames-dir> <outdir> [letter, default i]: one clip per animation type from the film's frames, and a side-by-side (source left, ours right) for each.
F=$1; O=$2; R=/Users/ricardoespinoza/Movies/agua-gdl/wrapped/referencia; D=/Users/ricardoespinoza/Downloads
mkdir -p "$O"
# Colour tags (ninth loop): an untagged 1080 x 1920 file leaves the player to guess the matrix; read as BT.709 our untagged encode differed from its own PNG by 2.9 of 255.
L=${3:-i}; TAG="scale=out_color_matrix=bt709:out_range=tv"; TAGS="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
while read name a b src ss; do
  n=$(( b - a ))
  ffmpeg -v error -nostdin -y -framerate 30 -start_number $a -i "$F/%06d.png" -frames:v $n -vf "$TAG" $TAGS -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart "$O/$L-$name.mp4" </dev/null
  case $src in share) S="$R/02-cuadricula-y-vuelo.mp4";; *) S="$D/ScreenRecording_12-02-2026 ${src}_1.MP4";; esac
  dur=$(awk -v n=$n 'BEGIN{printf "%.3f", n/30}')
  ffmpeg -v error -nostdin -y -ss $ss -t $dur -i "$S" -i "$O/$L-$name.mp4" -filter_complex "[0:v]fps=30,scale=-2:960,setsar=1[a];[1:v]scale=-2:960,setsar=1[b];[a][b]hstack=shortest=1" -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart "$O/lado-$name.mp4" </dev/null
  echo "$name frames $a-$((b-1)) ($dur s) source $src at $ss"
done <<LIST
01-marca 0 150 11-05-59 8.7
02-cuadricula-vuelo 150 233 share 0
03-revelacion-numero 233 330 share 2.767
04-lista 330 480 10-41-08 4.085
05-collage 477 630 10-53-01 16.687
06-caja 630 825 10-53-01 35.1
07-paquete 855 915 10-56-06 2.917
08-giro 920 966 10-56-06 4.55
09-deslizar 987 1047 10-56-06 11.433
10-final 1077 1275 10-56-06 52.36
11-anos 1275 1455 10-58-41 35.73
LIST
