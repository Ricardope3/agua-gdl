# Flood test: Plaza del Sol (23 Dec 2026)

One spot, one storm, to see whether «the city floods and still has no water» works as a clip. Ricardo asked for it after a French flood simulator (douar.parcelx.fr/inondation). Not deployed, nothing in `web/`.

- **Page:** start the «experiments» server and open http://localhost:7200/experiments/inundacion/ (slider, 0–100 mm in one hour). `?clip` is the film, driven by `__cuadro(seconds)`.
- **Clip:** `~/Movies/agua-gdl/inundacion/prueba-plaza-del-sol.mp4` (17 s, 1080×1920; the rain sound is synthetic).
- The page draws on the /guadalajara-3d viewer as it was in b7d643f3, before its cut-paper look (601a729b): `sh visor.sh` takes it from git into `datos/visor/` (71 MB). To move to a newer viewer, change the hash and `capa.js`, whose shader calls the viewer's own (`tinta`, `cielo`, `bruma`).

## Rebuild

Data and results: `~/Movies/agua-gdl/inundacion/`. `sh terreno.sh FOLDER` merges INEGI's unzipped tiles (`FOLDER/inegi`) into `mde5.f32` (5 m, EPSG:32613): F13D65 B1–B4 and C1–C4 (5 m) and F1 (1.5 m). The building shapes come from `~/Movies/agua-gdl/ciudad-3d/edificios.bin` and the ground from `~/Movies/agua-gdl/mapa-pintado/ciudad/suelo.u8`.

1. `cuenca.c`, `lugar.py`, `ver_cuenca.py`: which area drains to the crossing (streets from OpenStreetMap; the query is in `lugar.py`).
2. `sh corre.sh FOLDER` (binary `agua` from `agua.c`; about 15 minutes): ten storms, three checks, one minute-by-minute storm.
3. `sh visor.sh`, then `python3 empaca.py FOLDER`, which writes `datos/agua.*` (39 MB, gitignored: too heavy for a public page as it is).
4. `sh clip.sh FOLDER` records and encodes the clip, with its rain sound. `node graba.mjs OUT URL --s 7` shoots one frame.

## What it shows

Deepest water within two hours, in an 80 m square around López Mateos and Popocatépetl, rain falling in one hour, no drains: 10 mm 0.44 m, 20 mm 0.83, 40 mm 0.93, 60 mm 1.03, 100 mm 1.19. It fills like a bowl and spills, so the depth says little about how much it rained.

- With drains taking 10 mm an hour: 0.97 m at 60 mm. Rougher streets (n .05): 1.01 m. Grid of 2.5 m: 1.00 m (0.96 against 1.00 at minute 60). At 60 mm the depth was still creeping up when the runs ended, at minute 120.
- Reported there: about one metre on 6 Sep 2026 («donde el agua llegó a un metro de altura», [Los Primeros TV](https://www.losprimeros.tv/mundo/una-fuerte-tormenta-dejo-a-guadalajara-bajo-el-agua_a6a9df5d094159856e54f9e04)). No rainfall measurement for that storm was found, so this is not a replay of it.
- Water volume is conserved to 0.00 %.

Counter: rain × 9.03 km² ÷ (10.1 m³/s × 3600). 60 mm = 541,800 m³ = 14.9 hours. The 10.1 m³/s is what SIAPA supplied on average in 2017–2022 (McCulligh 2024, doi 10.21696/rcsl142520241568, read in its XML on 23 Dec 2026). The 9.03 km² come from the bare terrain, without drains or buildings: the largest area draining to a point within 50 m of the crossing.

## Limits

- No storm drains, no cars, no walls or kerbs. Underpasses are only as good as the terrain.
- INEGI's 5 m terrain here comes from satellite photogrammetry, not LiDAR. The viewer draws the water over a coarser 30 m terrain, so shorelines are approximate.
- Open ground takes in 20 mm an hour and ground under trees 10. Both are our assumptions, not measurements.
- The slider's map shows the deepest water at each point over two hours, not one moment; the clip does follow the clock.
- Rain is not drinking water and could not all be collected; both the page and the clip say so.
- Building shapes, colours and trees are the viewer's.
