#!/bin/sh
# hoja.sh <video> <out.png> <start> <dur> <fps> <cols> <rows> [cellw]: contact sheet; cell k (row-major, from 0) is at start + k/fps
w=${8:-170}
ffmpeg -v error -nostdin -y -ss "$3" -t "$4" -i "$1" -vf "fps=$5,scale=$w:-2,tile=$6x$7:padding=3:color=white" -frames:v 1 "$2"
