#!/bin/sh
# vistas.sh <image> <out.png>: one sheet, eight views of a poster, each 480 px wide, 4 columns × 2 rows:
# original | luma | masses (blur 3 % of width) | edges
# saturation (max−min of RGB) | 8 inks (elbg) | grain ×8 (minus its blur) | notan (masses blurred 1 %, cut at 43 % luma)
ffmpeg -v error -nostdin -y -i "$1" -filter_complex "
[0]scale=480:-2:flags=lanczos,format=rgb24,split=8[o][a][b][c][d][e][f][g];
[a]format=gray,format=rgb24[lu];
[b]gblur=sigma=14[bl];
[c]format=gray,edgedetect=low=0.06:high=0.18,format=rgb24[ed];
[d]format=gbrp,geq=r='max(max(r(X,Y),g(X,Y)),b(X,Y))-min(min(r(X,Y),g(X,Y)),b(X,Y))':g='max(max(r(X,Y),g(X,Y)),b(X,Y))-min(min(r(X,Y),g(X,Y)),b(X,Y))':b='max(max(r(X,Y),g(X,Y)),b(X,Y))-min(min(r(X,Y),g(X,Y)),b(X,Y))',format=rgb24[sa];
[e]elbg=codebook_length=8:nb_steps=4,format=rgb24[po];
[f]format=gray,split[f1][f2];[f2]gblur=sigma=3[f3];[f1][f3]blend=all_expr='clip(128+(A-B)*8,0,255)',format=rgb24[gr];
[g]format=gray,gblur=sigma=4,lut=y='if(gt(val,110),255,0)',format=rgb24[ty];
[o][lu][bl][ed][sa][po][gr][ty]xstack=inputs=8:layout=0_0|w0_0|w0+w1_0|w0+w1+w2_0|0_h0|w0_h0|w0+w1_h0|w0+w1+w2_h0" "$2"
