#!/bin/sh
# Las corridas de la prueba, una tras otra (cada una usa todos los núcleos): sh corre.sh CARPETA
W=$1; : > "$W/corridas.txt"
for m in 60 10 20 30 40 50 70 80 90 100; do "$W/agua" "$W" 5 $m 60 "$W/p$m" 2>>"$W/corridas.log" >>"$W/corridas.txt"; done
"$W/agua" "$W" 5 60 60 "$W/d60" 10 2>>"$W/corridas.log" >>"$W/corridas.txt"       # como si el drenaje se llevara 10 mm por hora
"$W/agua" "$W" 5 60 60 "$W/r60" 0 .05 2>>"$W/corridas.log" >>"$W/corridas.txt"    # calles más rugosas
"$W/agua" "$W" 5 60 60 "$W/t60" 0 .03 cuadros 2>>"$W/corridas.log" >>"$W/corridas.txt"   # un mapa por minuto
"$W/agua" "$W" 2.5 60 60 "$W/fina60" 2>>"$W/corridas.log" >>"$W/corridas.txt"     # malla al doble de fina
"$W/agua" "$W" 5 0 60 "$W/base" 2>>"$W/corridas.log" >>"$W/corridas.txt"          # solo muros y terreno
echo listo >>"$W/corridas.txt"
