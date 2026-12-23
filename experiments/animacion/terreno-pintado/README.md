# Painted map of Guadalajara (21–22 Dec 2026, not deployed)

A 3D model of the whole metropolitan area painted like gouache: terrain, 1.5 million buildings, trees, avenues, rivers,
streams, dams and Chapala. One model gives stills, close-ups and flights: a view is a camera and a few labels. No generated
images: every shape comes from the data below. Ricardo's standing request (21 Dec 2026): use it in the «Día N» videos about
rivers, plants «and things like that». The idea came from two posts on X, one on painting mountains from elevation data
(https://x.com/monokraum/status/2134963364442828816) and one on 3D cities (https://x.com/QuetzalRG/status/2135035575614779724).

## Use it in a Día

In the Día's `episodio.json` (`.claude/skills/guiones/video/README.md`), the block names the view:

```json
"mapa": "ciudad"
"mapa": {"vista": "ciudad", "zoom": 1.8, "x": 0.4, "y": 0.6, "nombres": ["Río Atemajac"]}
"mapa": "~/Movies/agua-gdl/serie-dia/dia-11/canal-vuelo-sin-texto.mp4"
```

**No filter and no grain.** Ricardo, 21 Dec 2026: «when using the map we don't want the filter or the grain, remember that».
`mapa` puts it in exactly as painted, stills and flights alike; only a soft shade sits behind the words while they show. The
tool refuses the map as a `foto`, which would get both.

- **Zoom:** the city views are painted at 2160 × 3840 and stay sharp up to 2; `canal` and `acueducto`, at 1080 × 1920, only
  at 1. The tool says when a zoom blurs.
- **Names:** in a `completo` block the ones that fit appear by themselves, and the tool says why a visible place got none. In
  `recorte`, where he covers the middle, only the ones listed, and it says when one falls on his figure.
- **Credit:** the tool prints the source line when it ends: put it on screen or in the post, because ODbL and CC BY ask for
  it. A flight carries none, and the tool says so: the canal's is under «The canal flight».

| View | Shows |
|---|---|
| `ciudad` | the whole city from the north, over the barranca, with Chapala behind. Rivers and dams named |
| `plantas` | the same painting (it has no PNG of its own) with SIAPA's four drinking-water plants (blue) and two wastewater plants (red). Fits Día 12, Toluquilla |
| `barranca` | San Juan de Dios and the Atemajac joining and dropping into the barranca |
| `colomos` | the Atemajac beside Los Colomos, with Andares |
| `sur` | Presa El Ahogado, its wastewater plant, Presa de las Pintas and plants 1 and 2 (fits Día 14, Las Pintas) |
| `canal` | canal de Atequiza and canal Las Pintas, presa Corona to presa Las Pintas (Día 11, take 2) |
| `acueducto` | the planned Chapala aqueduct, pumped and gravity stretches |

- **`python3 cuadros.py NAME`** writes `salida/NAME.png` (1080 × 1920, with title and sources). In
  `~/Movies/agua-gdl/mapa-pintado` it leaves the bare painting, `NAME.png`, and `NAME.vista.json`: where each name falls, and
  the source line. A Día reads those two. It ends with an error if a still doesn't come out.
- **A new view:** add an entry to `CUADROS` in `cuadros.py` and try it with `--rapido` (one second). Camera z is already
  exaggerated, the target's z is in real metres. City views: buildings ×6 from afar, ×2 up close; say it on screen.
- **Labels** go by name, and their points live only in `lugares.py`, never read off what a shape looks like: the lake with a
  road across it is Presa El Ahogado, not Las Pintas. A second point for one view is «Lugar, vista NAME». `python3 lugares.py`
  checks that every lake, dam, river and canal falls on painted water, and `cuadros.py` stops if one doesn't; it also prints
  where each label falls and whether the relief hides it.
- **Safe area:** TikTok covers the top 260 px, the bottom 420 and 190 on the right.
- **Flights:** `vuelo.py` is the canal's; copy its camera path for another one. A city frame at 1080 × 1920 takes seconds, so
  15 s of video is about an hour of painting: settle the path with `--plan` first.

## Files and rebuild

The layers (1.2 GB, compressed by APFS) live in `~/Movies/agua-gdl/mapa-pintado`, never in the repo. If they are lost:

```sh
sh preparar.sh ~/Movies/agua-gdl/mapa-pintado && sh preparar_ciudad.sh ~/Movies/agua-gdl/mapa-pintado
```

`preparar.sh`: terrain, lakes, canal and aqueduct (`ruta.py`, `capas.py`, `acueducto.csv`). `preparar_ciudad.sh`: buildings,
trees, streets and rivers (`overture.py`, `ciudad_formas.py`, `ciudad_malla.c`, `ciudad_campos.py`; about 3 GB of downloads,
then a minute). If one stops, run it again: what was cut short is redone, never taken as finished. `pinta.c` paints and
`ciudad.h` adds the city to it. Needs GDAL (Postgres.app), a C compiler, numpy, scipy, duckdb, ffmpeg, Node and Chrome.
**Ask Ricardo before running `preparar_ciudad.sh`:** `overture.py` and `ciudad_formas.py` make DuckDB fetch its add-ons httpfs
and spatial, which are compiled programs, and the repo's rule is never to download programs.

The rebuild is good if it prints `Google 1482993, sin dato 44628`. On 22 Dec 2026 the 15 layers rebuilt from the sources came
out identical, byte for byte, and so did the painting; OpenStreetMap's part is downloaded live, so later it can differ a little.

## Sources

- **Terrain and rivers:** INEGI, CEM 3.0 at 30 m (Jalisco and Michoacán) and its river network (`web/capas/rios.json`).
- **Buildings and streets:** Overture Maps 2026-12-16.0, ODbL. Of the 1,557,543 footprints downloaded, 784,856 are Google's,
  710,869 Microsoft's and 61,818 OpenStreetMap's; none is Esri's. Overture also lists TomTom as a source of streets: our file
  doesn't keep each street's source, so whether any here is TomTom's isn't checked.
- **Heights:** Google Open Buildings 2.5D Temporal, 30 Jun 2023 (CC BY 4.0), except 11,671 buildings with a height or a floor
  count in OSM (3.2 m a floor).
- **Trees:** Meta and WRI canopy height, 1 m (CC BY 4.0). **Colonias:** SIAPA (`web/colonias_siapa.topo.json`).
- **Lakes, dams, plants, canals:** OpenStreetMap (ODbL).
- **Drawn, not data:** farm plots, roof colours, tones, streaks on the water, line widths.

## What was checked (21–22 Dec 2026)

- 1,539,292 buildings drawn, 201 km² built. The `ciudad` view holds 94.5% of that area (98.2% of the central city), by the
  painter's own projection.
- Heights are estimates from space. Medians where OSM gives metres, OSM's first and Google's second: 3.5 and 4.2 m (2–5 m by
  OSM, 2,577 buildings), 6.0 and 5.1 (5–9 m, 6,246), 10.0 and 8.6 (9–15 m, 650), **16.0 and 12.0 (15–30 m, 126)**, 33.4 and
  37.1 (30–60 m, 32), 80.0 and 86.6 (over 60 m, 21). Mid-rises come out low, and anything built after June 2023 is missing or
  flat. 44,628 buildings have no height and are drawn at a default one.
- OSM heights left out as capture errors: 174 «houses» of five floors or more under 200 m² (78 m² at the median, 4 m tall by
  satellite) and 3 buildings over 25 m on more than 3,000 m² with no floors noted.
- Rivers: INEGI has 351 km perennial, 2,254 intermittent and 155 of canals here; stretches that OSM marks as piped are left out
  (7 km) and OSM's open channels missing from INEGI are added. A thin line is a seasonal stream: don't call it a river.
- San Juan de Dios: OSM maps 3.8 km open and 0.1 piped. Don't label the rest «entubado» without a source.
- Plants: positions are OSM's, not an official list. Overture's places put plant 1 at 39 m from ours, plant 2 at 116 and El
  Ahogado at 517. INEGI's directory (DENUE, sector 22, Nov 2026) puts plant 3 at 197 m, and gives plant 2 the street ours is on,
  though its dot falls 1 km away: seen from the satellite, the tanks are at ours. Agua Prieta was not cross-checked.
- Plant 4, Toluquilla, has no name in OSM. INEGI's directory has a «PLANTA POTABILIZADORA» of SIAPA at andador La Luna and
  andador Primavera, Santa María Tequepexpan (its dot falls 460 m south); Google Maps names that corner «Potabilizadora
  Toluquilla», with tanks in view, and OSM has the substation «Siapa Toluquilla» beside it. The point is the corner, give or take 100 m.
- Chapala: INEGI's file gives its surface as 1,357 m with the shore near 1,521, so `capas.py` lifts it to the shore.

## The canal and aqueduct stills

- Canal: CEDHJ, Recomendación 10/2026, pp. 50–51: canal Atequiza 29 km to presa La Calera, canal Las Pintas 26 km to its
  dam, open to the air. Our trace, the shortest path over OSM canals that mostly have no name: 54.7 km, passing La Calera at
  about km 29. The exact line is OSM's, not an official one. It starts beside CONAGUA's test site OCLSP3840M1.
- «20 de 20»: Día 11's guion, source 1. It is river water before treatment; its «Ojo» applies here too: no source says
  that today's water enters at presa Corona.
- Aqueduct: 90 points with heights in the MIA (SEMARNAT 14JA2026HD236), tables 2 and 3, kept in `acueducto.csv`: 25.92 km
  pumped, 16.46 by gravity. Our line: 42.37 km. The study's heights are 6.7 m above INEGI's (median), 23.1 at most. The two
  lengths were read on the page image (p. 14 of 71); the points, in the PDF's text. Its first point is the pumping station,
  978 m from the lake's open water, so the still puts no dot «Lago de Chapala» there.

## The canal flight (Día 11, take 2)

Ricardo picked the canal to animate (21 Dec 2026) and approved the clip the next day («It works»). Its script was Día 7 until
the Días were renumbered on 22 Dec. `vuelo.py` paints 510 frames (17 s, 30 fps), `textos.mjs` draws the texts and ffmpeg joins
them; if it stops, running it again resumes.

```sh
python3 vuelo.py CARPETA ~/Movies/agua-gdl/serie-dia/dia-11          # --plan prints the camera's positions and stops
```

It leaves `canal-vuelo.mp4` and `canal-vuelo-sin-texto.mp4`; renders stay out of the repo. After a change to the camera or the
paint, delete `CARPETA/vuelo` first, or the old frames are reused. Its source line, for the post: «Análisis del río: CONAGUA,
2024 y 2025. Camino: CEDHJ, Recomendación 10/2026. Relieve: INEGI, alturas ×3. Trazo: © OpenStreetMap. Colonias: SIAPA.»

- 0–2 s presa Corona; 2–10 s the line draws itself to Las Pintas; 10.5 s «Octubre de 2026: cierran ese camino» and the whole
  line turns grey (no source gives the spot of a gate, so none is drawn); 13 s the governor's quote of 28 Oct 2026, read in
  the Presidency's transcript.
- **The clip ends with the canal closed, and it didn't stay closed.** La Crónica, 17 Nov 2026, quotes the governor: the
  first pumps at Las Pintas, the canal's end, had been on again for a week and the second were starting; SIAPA's note of the
  18th counts three (Día 11's guion, source 5). What follows the clip must say so; the guion's next take does: «Pero dos
  semanas después ya traían agua por ahí otra vez».
- **Time a flight's texts to the take's words before painting it** (about an hour): 2.7 words a second from the start of the
  take, the pace of `research/tools/tiempos.py`. This one was painted first and closed the canal 8 s after the voice said it,
  so the take's words were reordered to match (22 Dec 2026).
- The kilometre counter runs to 55, the CEDHJ's 29 + 26; our trace is 54.7.
- Checked by numbers, not by eye (Ricardo reviews renders): texts inside the frame and not overlapping, points not hidden by
  the relief, and flicker between neighbouring frames (about 1 level of 255 on average, 3.5 at most, in three samples).
