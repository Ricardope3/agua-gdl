#!/bin/sh
# par.sh <ref> <ref-start> <ours> <our-start> <dur> <fps> <cols> <out.png> [cell-height]: the reference's frames on the top row, ours below, same times.
# Each row keeps its own shape (a phone recording is narrower than 9:16); the narrower row is padded on the right.
n=$7; h=${9:-300}
wd() { ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$1" | awk -F, -v h=$h '{ w = int(h * $1 / $2 / 2 + 0.5) * 2; print w }'; }
wa=$(wd "$1"); wb=$(wd "$3"); ra=$((n * wa + (n - 1) * 3)); rb=$((n * wb + (n - 1) * 3)); W=$ra; [ $rb -gt $W ] && W=$rb
ffmpeg -v error -nostdin -y -ss "$2" -t "$5" -i "$1" -ss "$4" -t "$5" -i "$3" -filter_complex \
 "[0:v]fps=$6,scale=$wa:$h,tile=${n}x1:padding=3:color=white,pad=$W:ih+3:0:0:white[a];[1:v]fps=$6,scale=$wb:$h,tile=${n}x1:padding=3:color=white,pad=$W:ih:0:0:white[b];[a][b]vstack=inputs=2" -frames:v 1 "$8"
