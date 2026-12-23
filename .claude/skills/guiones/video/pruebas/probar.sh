#!/bin/zsh
# Pruebas de las herramientas de video: solo miden números. Cómo se ve el video lo revisa una persona.
# Uso: zsh probar.sh [parte …]   (sin partes corren todas; «zsh probar.sh foto mapa», solo las que lleven esa palabra)
#   PRUEBAS_DIR=carpeta     dónde escribir (por omisión $TMPDIR/guiones-video-pruebas)
#   CLIP_PERSONAS=video.mp4 un video con gente para medir la máscara; sin él, el recorte usa una toma sintética
emulate -R zsh
set -u
aqui=${0:A:h}
faltan=()
for p in ffmpeg ffprobe pdftoppm swiftc python3; do
  (( $+commands[$p] )) || [[ -x /opt/homebrew/bin/$p ]] || faltan+=($p)
done
[[ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" || -n ${CHROME:-} ]] || faltan+=(Chrome)
if (( ${#faltan} )); then
  print -u2 "Faltan programas: ${(j:, :)faltan}"
  exit 2
fi
exec python3 "$aqui/probar.py" "$@" </dev/null
