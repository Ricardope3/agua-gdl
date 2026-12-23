#!/bin/sh
# El visor de /guadalajara-3d como estaba en b7d643f3, con sus datos (70 MB), en datos/visor/: sh visor.sh
set -e; K=$(cd "$(dirname "$0")" && pwd); mkdir -p "$K/datos/visor"
git -C "$K/../.." archive -o "$K/datos/visor.tar" b7d643f3:web guadalajara-3d.html guadalajara-3d.js ciudad hitos
tar -xf "$K/datos/visor.tar" -C "$K/datos/visor"; rm "$K/datos/visor.tar"
