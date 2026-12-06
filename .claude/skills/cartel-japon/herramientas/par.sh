#!/bin/sh
# par.sh <reference> <ours> <out.png> [x0,y0,x1,y1] [height]: the reference on the left and ours on the right at the same
# height (default 1000). With a box (fractions of each sheet) both are cropped to it first, so the pair is an enlarged
# crop of the same place: read falloffs, edges, grain and type there, never on a contact sheet.
h=${5:-1000}; c=""
if [ -n "$4" ]; then
  set -- "$1" "$2" "$3" $(echo "$4" | tr , ' ')
  c="crop=iw*($6-($4)):ih*($7-($5)):iw*($4):ih*($5),"
fi
ffmpeg -v error -nostdin -y -i "$1" -i "$2" -filter_complex "[0]${c}scale=-2:${h}:flags=lanczos[a];[1]${c}scale=-2:${h}:flags=lanczos[b];[a][b]hstack=inputs=2" "$3"
