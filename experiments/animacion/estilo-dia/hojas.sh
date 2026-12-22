#!/bin/zsh
# Junta los cuatro momentos de cada estilo en una hoja: salida/estilo-A.jpg …
cd "${0:A:h}" && node vistas.mjs || exit 1
for e in A B C D E; do ffmpeg -v error -y -i salida/${e}%d.jpg -frames:v 1 -vf "scale=540:-1,tile=4x1:padding=24:margin=24:color=0x15171c" -q:v 2 -update 1 salida/estilo-$e.jpg </dev/null; done
