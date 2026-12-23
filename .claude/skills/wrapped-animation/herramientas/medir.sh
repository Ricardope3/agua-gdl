#!/bin/sh
# medir.sh <video> <out.txt> [crop-filter,]: mean change per frame (ffmpeg). Phone recordings: pass "crop=iw:ih*0.90:0:ih*0.10," to drop the status bar.
ffmpeg -v error -nostdin -i "$1" -vf "${3}scale=135:-2,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=$2" -an -f null -
