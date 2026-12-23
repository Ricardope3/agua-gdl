#!/bin/sh
# Rinde banner.png (2560 × 1440) con Chrome. foto.png la hace experiments/logo/hacer.py.
d=$(cd "$(dirname "$0")" && pwd); c="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
for x in "banner 2560,1440"; do set -- $x
  "$c" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size="$2" --screenshot="$d/$1.png" "file://$d/$1.html" >/dev/null 2>&1 </dev/null; done
sips -g pixelWidth -g pixelHeight "$d/banner.png"; ls -l "$d"/*.png
