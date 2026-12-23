#!/bin/sh
# comparar.sh <dir>: for each row of clips.txt (id, our start s, reference, its start s), encode our 2 s clip from <dir>/f (PNG frames), write <dir>/c/<id>.png (par sheet, 7.5 fps) and append both motion runs to <dir>/runs.txt
I=$1; H=$(dirname "$0"); DL=${DL:-$HOME/Downloads}
mkdir -p $I/c
while read id ot rf rt; do
  case $rf in share) R=$DL/2d927ad2b7b8750491940a49778c3e86afb07b642eb6271eb93d8daf3c45e99b.MP4; C="";; *) R="$DL/ScreenRecording_12-02-2026 $rf""_1.MP4"; C="crop=iw:ih*0.90:0:ih*0.10,";; esac
  f0=$(python3 -c "print(round($ot*30))")
  ffmpeg -v error -nostdin -y -framerate 30 -start_number $f0 -i $I/f/%06d.png -frames:v 60 -c:v libx264 -pix_fmt yuv420p -r 30 $I/c/$id.mp4 </dev/null
  sh $H/par.sh "$R" $rt $I/c/$id.mp4 0 2 7.5 15 $I/c/$id.png </dev/null
  ffmpeg -v error -nostdin -y -ss $rt -t 2 -i "$R" -c:v libx264 -pix_fmt yuv420p $I/c/$id-ref.mp4 </dev/null
  sh $H/medir.sh $I/c/$id-ref.mp4 $I/c/$id-ref.txt "$C" </dev/null
  sh $H/medir.sh $I/c/$id.mp4 $I/c/$id-our.txt </dev/null
  { echo "== $id ref"; python3 $H/corridas.py $I/c/$id-ref.txt 0.6 0.05 0.03; echo "-- ours"; python3 $H/corridas.py $I/c/$id-our.txt 0.6 0.05 0.03; } >> $I/runs.txt
done < $H/clips.txt
