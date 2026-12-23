# filtro-grano

Puts the grain and colour of Shane Ramos's «Dune Part 3» posters (x.com/TheShaneRamos_/status/2135128730007953880, seen 21 Dec 2026) on any picture. No text or signature is copied.

**To tweak it live, use Taller** (`../taller`): «Agregar una foto». `film.html` is the same filter drawn on the graphics card; `filtro.py` does it from the command line, with the starting values. Both read `paletas.js`. On the test photo the two gave the same average colour (within 0.1 of 255) and the same grain strength (21 Dec 2026); the dots fall in different places because the noise is drawn differently.

    python3 experiments/animacion/filtro-grano/filtro.py photo.jpg out.jpg
    python3 experiments/animacion/filtro-grano/filtro.py photo.jpg out.jpg --tono natural   # keep the photo's own colours
    --tono azul     default; the names are the keys of paletas.js
    --fuerza 1.65   grain strength (1 = light, 2.2 = heavy)
    --lado 2048     long side of the output; the grain is sized for 2048

Needs ffmpeg and numpy; HEIC goes through `sips`.

What was measured on the posters (1638 × 2048):
- The grain is a halftone screen at 30°, period 6.7 px, roughened by noise: peaks at (.129, .074) and (.074, -.129) cycles/px in the five posters with flat areas to measure.
- Dark dots grow as the picture darkens: rust specks in the lights, light specks in the darks. Strongest in the midtones (sd about 31 of 255).
- Blacks sit near (10, 11, 12); whites are cool, near (228, 235, 237). `azul` follows the blue poster's colour at each brightness and `cobre` the rust ones'; the other palettes are ours.

`fuerza`, `ruido`, `suavidad`, `F0`, `BW`, `luces` and `sombras` were fitted to the posters' grain statistics at six brightness levels.
