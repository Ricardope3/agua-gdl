# Guadalajara en 3D (22–23 Dec 2026)

Bakes `web/ciudad/` (47 MB), what https://aguagdl.com/guadalajara-3d streams: the buildings, relief, streets, water and trees
of the metro area, in the browser with plain WebGL2 (`web/guadalajara-3d.js`, no libraries). It uses the layers of the painted
map (`../animacion/terreno-pintado/README.md`, which has the sources, licences and how to rebuild them). The monuments are
modelled one by one in `hitos/` (below) and go to `web/hitos/`.

```sh
python3 experiments/ciudad-3d/terreno.py --baja   # once: INEGI's 5 m terrain, 394 MB, into ~/Movies/agua-gdl/ciudad-3d/relieve-5m and mapa-5m
python3 experiments/ciudad-3d/hornea.py   # about 7 minutes, downloads nothing; replaces web/ciudad/ once everything is ready
                                          # with --casas, only streets, buildings and trees: about a minute, after a full run
python3 experiments/ciudad-3d/simis.py    # then this: the pharmacy fronts go on the walls just baked
node experiments/ciudad-3d/lejos.mjs      # and this: the city seen from far away, read from the new tiles
```

It needs cc, ffmpeg and cwebp, numpy and duckdb in Python, and GEOS (`geos_c.h`), which Postgres.app and Homebrew carry;
`GEOS=/folder` if it's somewhere else.

| File | Does |
|---|---|
| `formas.py` | Overture's outlines to UTM 13N, outer ring only |
| `terreno.py` | the ground's heights, from INEGI's 5 m terrain model, in the map's 30 m grid, and the folder `hornea.py` reads (below) |
| `losas.c` | 2 km tiles of buildings and trees, biggest buildings first, so a far tile draws only its first ones. It also marks which walls face a street, and plants each tree where the viewer will put it: off the roadway, out of the houses and with no crown coming out through a roof (where it would, a smaller tree or none) |
| `recorta.h` | takes the roadway and its pavement out of every building, before `losas.c` turns it into a box or an outline (below) |
| `faltan.txt` | buildings the source map lacks, or draws as one when they are two: height, corners in metres of the scene and which sides face a street. `losas.c` adds them as they are; `QUITA` in `hitos/sitios.py` takes out the ones they replace |
| `sincontorno.py`, `sincontorno.h` | the buildings Overture lacks: rectangles where Google's heights show a roof and no map has an outline (below). `hornea.py` runs the script; the header lets `suelo.c` see their roofs |
| `libres.txt` | 136 outlines where `sincontorno.py` puts nothing: monuments, squares, bridges and the plots the viewer's own modules build on. A module that builds somewhere new adds its outline here before the next bake |
| `jardines.txt` | gardens and paving OpenStreetMap lacks, measured on Esri's satellite picture; `calles.py` paints them |
| `correcciones.txt` | what OpenStreetMap has wrong for the drawing, seen from above on Esri's picture (25 Dec 2026): 16 paved plazas mapped as parks, 12 outlines of water where there is planting, paving or earth, a pool mapped as a pond, three pools that are a whole plot or a house, and seven pools under a roof, painted as paving. Of the 166 outlines OpenStreetMap tags as pools on the map, 51 were looked at (the 45 largest and six smaller ones with a building over them); the other 115 were not reviewed. Each line has the OSM way, the photo's date and what is seen; `calles.py` applies it on every bake, finds each outline by its centre and area, and stops if one isn't there exactly once. The planted beds of those plazas aren't mapped either: the ones seen clearly are traced in `jardines.txt`, in pieces under 176 m², the size the viewer paints over paving. The blurred picture of the ground underneath still has that water, so each outline is painted as what is there and never just removed |
| `pastos.py`, `pastos.txt` | 898 small green areas between streets that OpenStreetMap lacks; `calles.py` paints them. The script finds patches of 80 m² to a hectare closed in by streets, railway, water, plazas or parking lots whose median NDVI in Sentinel-2 is .38 or more both on 16 April (dry season) and on 7 December 2026. It drops any with a building over 40 m² inside, taken from the published tiles in `web/ciudad`, because `sincontorno.bin` was not kept, so buildings without an outline count too. It also drops strips under 3 m from middle to edge, which the viewer already paints as medians or hides under its roadway, and patches enclosed mostly by service lanes: in two samples of 20 seen beside the aerial, all four errors were rows of trees in car parks, with a lowest NDVI of .43 to .55; a threshold of .56 would catch them and drop 682 of the 898 patches kept. That also leaves out real green areas on private grounds. Between .28 and .38 the aerial shows dry parks and a bus yard. `--revisa` measures every patch against buildings over 40 m² (smaller ones, kiosks and sheds, may stand on the grass), roadways, plazas, water, parking lots and `libres.txt`; parking lots that no map has can't be caught. Green is not the same as public: call them green areas, not parks. When streets change, run `calles.py` with an empty `pastos.txt`, then `pastos.py` on its output, then `calles.py` again and `juego/mapa.py` for the game's map |
| `calles.py` | streets, parks, pitches and water as lines and outlines per tile, which the viewer paints near the camera |
| `suelo.c` | the ground from above: colour without light, and apart from it the sun with its shadows and the visible sky |
| `transporte.py`, `aguas.py`, `cortes.py` | `web/capas-3d/`, the layers with a legend (below) |
| `vida.py`, `vida_baja.sh` | `web/capas-3d/` too: avenues, street and restaurant names, medians and cars (below) |
| `simis.py` | the key `simis` of `web/capas-3d/vida.json`: which wall gets each pharmacy's front, its size, and how far from it Dr. Simi dances (0: no room, no Simi). Where the pavement is under 2.6 m it looks for another spot within the same 30 m of the pharmacy's point (along the wall, a narrower front, another wall), so today all 112 fronts have him. New ones go at the end of the list: the video's recorder reads it by position. Run it after every bake (`hornea.py` doesn't), since walls move; it prints the counts that `web/guadalajara-3d.html` states |
| `niveles.py` | `niveles.json`: which streets run in a tunnel, so that `calles.py` doesn't paint them on the surface, and the ground streets within 15 m of one, so that it doesn't erase the real street above. `calles.py` alone rebuilds the street tiles in 20 s; then give `web/ciudad/indice.json` a new `version` |
| `vias.py` | which buildings cover 40 m or more of an avenue (light rail stations, mostly), for `losas.c` to drop; `hornea.py` runs it |
| `estacionamientos.py akron pensiones 177639923 754381163 930556343 andares-norte andares-grava andares-palmas andares-naranja tec-poniente tec-centro tec-oriente tec-eiad` | `web/capas-3d/autos.gz`, the car parks round the Akron, nineteen downtown, four at Andares and four at the Tec (outlines, rows, planters and trees read by eye on Esri's satellite picture, a palm's foot being where its shadow starts; bump the `?v=` in `guadalajara-3d-lotes.js` whenever this file changes). The Akron: outlines and aisles from OpenStreetMap; the rows and lamp posts of the two big lots, palms, tents, two lots OpenStreetMap lacks and the ways people walk to the gates, measured on Esri's satellite picture (`A_MANO`, `PLANTAS`, `PUESTOS`, `PASOS`); in the other lots the posts and most rows are computed (`llena`, `postes`); the screen, the giant shirt, a long canvas, three clothes racks, the parasols and three stands come from a drone photo instead, to about 3 m. `campo_akron.py`, beside it, adds the ground for about 1 km round the stadium, traced by eye on the same satellite picture: plots by kind, tracks, the red cycle path, stone-edged beds and 102 trees; the other 1,251 small trees and bushes are placed by rule, so they are drawing. Run it after every bake: a bay stays only if it touches no building, street, aisle, post, stand, tree trunk (`TRONCOS`, copied by hand from the baked trees) or other bay. With no names it takes the 565 outlines of the whole city: nobody has looked at that run and the page doesn't use it. `pensiones.py`, beside it, holds sixteen car parks near the centre that OpenStreetMap lacks or brings without bays: outline, rows, cars at the kerb, tree crowns and floor read by eye on the satellite picture; walls, gates, booths and boards after four street photos (the brick wall and the painted bands have none), the prices after a press photo, and where the picture doesn't show the entrance, on the side of the street; the people and the car leaving at each gate are invented (`entradas`). The page's streets and houses don't always fall where the picture has them, so a row moves up to 2.5 m and loses the bays that still clash. `QUITA` there lists five outlines where the tiles raise a building that doesn't exist; the viewer hides them (`SOBRAN`). When this file changes, raise its `?v=` in `guadalajara-3d-lotes.js` |
| `lejos.mjs` | `web/capas-3d/lejos.gz`, read from the published tiles, so run it after every bake (`hornea.py` doesn't): the streets as few lines, the 500 tallest buildings, how much the trees cover per 48 m and a guess of which roofs abound per 120 m (industrial sheds white, old quarters tile, dense small houses grey: an ornament, nobody counted them). `web/guadalajara-3d-lejos.js` paints them where the houses stop being drawn. Raise its `?v=` when the file's format changes: the file is cached for a day |
| `empaca.py` | what the page opens with, as light as it goes: the heights packed without loss, the city's (`alturas.gz`) apart from the hills outside it (`lomas.gz`), and the picture of the whole city at half size (`base-m.webp`, `base-lm.webp`); the viewer asks for the full one 700 m up. `lee('web/ciudad')` gives a tool the city's heights in metres |
| `hornea.py` | runs all of them, packs them and writes `indice.json`, with the places' points. Its last lines give the building counts the page quotes |

- **Scale is real**, 1:1, unlike the painted stills (buildings ×2 to ×6 there). One exception, which the page states: from more than about
  1.5 km up, the 500 tallest buildings grow with the distance (up to ×5 in height) so the city can be read by them.
- **What is real and what isn't:** outlines, heights, streets, trees and water come from the layers. The colours of walls and
  roofs, windows, doors, tanks, shadows of clouds, lamps and flowering trees are made up by the viewer; street widths
  come from each street's class, not from a measurement.
- **The look is cut paper**, inspired by Paper, by Alex Michael (https://paper.alexmichael.net): flat two-tone faces, terrain in stacked layers with a
  cut edge, banded water, ball trees. It lives in the viewer's shaders; the bake knows nothing of it. The strip «Hora» sets the hour.
- **Houses are trimmed to their street.** 221,292 of the 1.56 million outlines reached over the painted asphalt, because the outlines come from
  aerial pictures and the widths from each street's class. `recorta.h` cuts the street with its pavement (1.5 m) out of them: 374,000 are trimmed,
  about 30,000 go whole (two in three are under 20 m²: sheds, stalls, cars seen from above). A street of houses counts as 8.8 m wide,
  or 4 m where its own walls leave less, the two widths the viewer paints. Service lanes (`service`, class 4) only take small bites, so some buildings still cover one.
- **But a house doesn't vanish because its street is painted too wide.** One of 20 m² or more with a height of its own (OpenStreetMap's, or more than 2.5 m in
  Google's) keeps at least 60 % of its outline: the pavement gives way first, then the roadway, to 3 and to 2 m each side of the centre line, and if that isn't
  enough the house stays whole, standing in the street. Avenues (class 7 and up) are the exception, since they carry traffic two abreast: where giving the pavement
  isn't enough, the house is cut to the avenue's full width, and 60 such houses go. A box fitted to a crooked outline can lose a little more than its outline did. On 48 of the outlines
  checked against Esri's satellite picture, those without a height of their own were mostly asphalt, shade, trees or a car.
- **Some 63,000 buildings are deduced (64,000 pieces once cut at the tiles' edges), and the page says so.** Overture has no outline for whole blocks, factories among them, though Google's heights (June 2023) show roofs there.
  `sincontorno.py` takes what stands over 2.5 m in those gaps, away from trees, parks, water, streets and `libres.txt`, turns it to the nearest street and
  draws rectangles: one piece for each even roof (3,579, 5.4 km²: sheds and towers) and lots for the rest (59,565, 7.6 km²), 7 to 12 m of front in a block
  of houses and up to 22 m beside a shed, each with the median height of its cells. The roofs are measured; where one house ends and the next begins is a guess. Samples looked at on Esri's satellite picture stood
  on real roofs, except where the heights show a tower leaning out of its footprint: those halos are dropped (`torres`). Streets, service lanes included, always win over them, they stay
  about half a metre off the pavement, and one that crosses a tile's edge is cut there, because the page plants gardens and fences looking only at each tile's own houses.
- **Heights were checked** against the 9,657 OpenStreetMap buildings that carry theirs in metres: half are within 1.2 m, nine of ten within 3.2 m, and the tall ones
  come out low. No correction we tried did better on buildings left out of the fit, so they stay as Google gives them.
- **One light for everything:** the monuments have it baked in (`hitos/estudio.py`: sun at 228°, 40° high, and `tinta`), and
  `LUZ` in the viewer repeats it. Don't change either alone; a colour change for the whole picture goes in the viewer's `grado()`.
- **Points:** `lugares.py`, except the city names, Andares and the barranca, which `hornea.py` puts on the real spot
  (`SITIOS`, from OpenStreetMap): in `lugares.py` Zapopan and Andares sit 5.4 km and 2.1 km away.
- **`hitos/sitios.py`** says where each monument stands (`HITOS`), which ground is flattened and painted by hand round it
  (`PARCHES`) and which generic buildings go (`QUITA`). Bake the city again after changing the last two.
- **Every push that changes `web/ciudad/` adds its size to the repo for good.** Change the look in the viewer, not the bake,
  when either would do.
- **Test it** in a visible window or headless Chrome with `--use-angle=metal --enable-gpu`: the page doesn't draw while hidden.
  `window.__ciudad` has `cam`, `vuela(view, ms)`, `ponNoche`, `pinta()`, `dibuja()` and `estado()`. `/guadalajara-3d#andares`
  opens on a view.
- **Tested** on 23 Dec 2026 in Chrome (desktop and phone sizes, upright and sideways) and in Safari on the iOS 26.3 simulator.
  Not on a real phone, nor in Firefox.
- **What Safari taught:** with `sampler2DShadow` the whole city came out in shade on the iOS simulator, so the viewer compares the depths
  itself (`prueba`); and the names need a layer of their own (`will-change: transform`), or they leave streaks as they move.
- **Graphics memory** after visiting everything by day and by night: about 380 MB on a phone layout and 1 GB on a 2× desktop, plus the far city's texture (11 and 44 MB). `Q`, at the
  top of the viewer, holds the limits.

## Transport and rivers (`web/capas-3d/`)

Layers that open with their buttons (or `#transporte`, `#rios`, `#avenidas` and `#cortes`), one at a time, each with its legend. The page downloads nothing of theirs until then.

```sh
python3 -I experiments/ciudad-3d/transporte.py GTFS_FOLDER web/capas-3d   # 20 seconds; the feed, unpacked
python3 experiments/ciudad-3d/aguas.py                                     # rios.gz and rios.json, from the painted map's layers
```

- **Buses and trains** (`web/guadalajara-3d-transporte.js`): the timetable of the Secretaría de Transporte (https://files.mobilitydatabase.org/mdb-3632/latest.zip,
  file of 14 Dec 2026, calendar to 31 Dec 2027). It's the scheduled position, never GPS, so the page says «viajes en curso», not buses on the street.
  A day is a normal Wednesday, Saturday or Sunday, from 4:00 to 4:00. Checked by reading the baked files back against `stop_times.txt`: 81,013 stops
  of 325 routes, 11 m from the stop at its hour in the middle case, 26 m at the 99th percentile.
- **What the feed gets wrong:** some T16B-C03 stops come out of order, so `salteadas` skips them; T16B-C07 to Ceibas and T16B-C08 to Mesitas are left out (their hours give 2 to 3 km/h);
  MP-T04 and the airport's T01-A don't run in the current calendar. The feed states no licence.
- **Trains** of lines 1 to 3 aren't drawn where they run underground (only the label and a faint trail); Line 3 rides its viaduct. Vehicle sizes are approximate.
- **Cuts** (`web/guadalajara-3d-cortes.js`, `#cortes`): SIAPA's seven zones and the colonia search. `python3 experiments/ciudad-3d/cortes.py` writes `cortes.gz`, `cortes-colonias.gz` (outlines, fetched when a colonia is picked) and `cortes.json` from `web/colonias_siapa.topo.json`; standard library, two seconds; `--check` says if they are stale. The days are never baked: the page reads `/zones.json`. Each zone is a prism drawn only into the stencil: a pixel is inside when an odd number of its faces lie behind it, so the colour follows the outline over roofs and streets at any distance. Bit 1 is the ground's, bits 2 to 128 are the zones', and bit 2 is cleared and reused for the numbers and the chosen colonia.
- **Rivers** (`web/guadalajara-3d-rios.js`): the type is INEGI's (Red Hidrográfica: perennial, intermittent, canal) and OpenStreetMap's where only it has the line.
  Piped stretches are only the ones tagged as a tunnel in OpenStreetMap; others are missing.
- `window.__ciudad.puestas.transporte.datos()` has `ponHora(seconds)`, `elige`, `sel` and the lists, for tests.

## Line 3's viaduct (`web/guadalajara-3d-tren.js`)

```sh
python3 experiments/ciudad-3d/tren_y_gente.py GTFS.zip   # half a minute; writes tren.json (axes, piers, stations, tunnels) and gente.gz (bus stops, plazas, parks)
```

- **Real:** the axis, where it goes underground and the 13 elevated stations, from OpenStreetMap (8.3 and 7.1 km of viaduct; AMF's 2019 slides give 8.65 and 7.45 with the ramps).
- **Estimated:** every height and width. No engineering source was found, so the rail sits about 9.6 m above the street, judged from photos on Commons, and higher over road bridges.
  Piers stand about every 32 m, shifted up to 9 m to clear the streets that cross.
- **The stations:** one kit (glass tube, dark sleeve with the name, bridges, stairs, forecourt) drawn from photos on Commons and sized one by one in the `FORMA` table: the tube, the sleeve and the arms follow each
  outline in OpenStreetMap, some arms moved up to 5 m off a road or a house. The rail rises up to 1.9 m near them so the hall fits under the platforms. What stands at their feet is drawn, not surveyed.
  Central de Autobuses and Tlaquepaque Centro have no stairs in OpenStreetMap, so they have none here.
- `C.tren.pega(x, y)` gives the axis point and rail height, `bajo(line, x, y)` says if that line is in a tunnel there. Its own trains run on an invented timetable and leave when «Transporte» is on.

## The ground's heights (`terreno.py`, 25 Dec 2026)

The painted map's terrain, INEGI's Continuo de Elevaciones Mexicano 3.0 at 30 m, has round hills of 30 to 50 m in flat city: 1,589 m at Lázaro Cárdenas (-1200, -2500), where
INEGI's 5 m terrain says 1,552, its Continuo 4.0 says 1,560 and Copernicus says 1,558. INEGI's own server gives the same hill in version 3.0, so it isn't our conversion.
`terreno.py` puts INEGI's 5 m terrain in its place: 80 sheets at 1:10,000 that cover the whole city box, in editions of 2016 (40), 2017 (32) and 2026 (8).

- **It is ground, not roofs:** where buildings are tallest it rises 0.05 m above its surroundings; Copernicus, which sees roofs, rises 2.7 m.
- **Checked against Copernicus**, median difference taken out: cells more than 10 m apart went from 9.7 % to 1.0 %, and on gentle ground from 16,385 ha to 216. What is left there: towers
  and woods, which Copernicus counts, and quarries and a landfill that changed between the two.
- **The real hills stay** (Cerro del Cuatro, Tesoro, El Colli, La Reina, the barranca's rim) within 8 m of their old height and 5 of their old rise, and nearer Copernicus than before.
- **What it does worse:** some sheets disagree with their neighbours by tens of metres on the barranca's walls, and the drawn line of a river there climbs a wall now and then: year-round
  rivers climb more than 3 m along 18 km of 161 (11 before), and more than 10 m along 4, as before. Canals got better: 0.5 km above 3 m, from 6.9 of 154. The 4.0 is no better in the barranca and rougher in the city.
- **Heights go in whole metres and smoothed over 30 m**, less from 40 % of slope and not at all from 60 %. That took the robot of `mundo.mjs` from 3,704 m of jumps to 1,439 (2,067 with the old
  terrain) and made `alturas.gz` lighter than it was. Half-metre steps weigh 400 kB more and the car doesn't notice.
- **Under each landmark the ground is a plane** (`SUELOS` in `hitos/sitios.py`): its slope is fixed in `PLANOS`, the one its model was built on, and only its height comes from the data. When the bake
  fitted the slope too, El Ahogado tilted the other way and slabs baked underground, black, came out. A new patch needs its slope there.
  Mercado San Juan de Dios is walked inside on one level floor, so its ground is level too, at Cabañas' height (a third number in `PLANOS` fixes it): around it the map is up to 4.4 m above INEGI's data.
- **After a bake with other heights** run `desnivel/forma.py`, because `niveles.gz` holds absolute heights. Any module that writes one down must read `C.altura` instead.
- The painted map of the «Día N» videos still has the old terrain, hills and all.

## Bridges, ramps and underpasses (`web/guadalajara-3d-niveles.js`, `desnivel/`)

The map's ground has one height per point, so whatever passes over or under a street is a layer of its own: floors with their walls, ceilings,
columns, railings and lanes, in `web/capas-3d/niveles.gz`. The steps in `desnivel/` bake it and leave their matrices outside the repo (`rutas.py`):

| Step | What it does |
|---|---|
| `cruces.py` | where two OpenStreetMap streets cross without meeting, and which layer each one takes |
| `alturas.py` | the network around those crossings, a sample every 6 m or less |
| `tiras.py`, `techos.py` | Esri's World Imagery straightened along each tunnel, only to read by eye which stretches have a roof, and what was read |
| `resuelve.py` | the height of every sample: a linear program per group of crossings, with 6.3 m of clearance and gentle slopes |
| `forma.py` | heights into floors, edges, ceilings, columns and lanes, and the file the page reads |
| `cama.py`, `cama.mjs` | the roadbed of a hillside road (`CALLES`: Camino a Matatlán, Paseo del Palomar, Carretera a Saltillo down to its river crossing, Camino a Colimilla, Bosques de San Isidro Sur up to Saltillo, the MEX 54 road to San Esteban and two streets called Independencia in the east; each starts from the ground the one before left): how much each 30 m point near it rises or sinks (`camas.json`, decimetres, added by `hornea.py` at the end) so the road is level across. Its height comes from INEGI's 5 m terrain, held under 12 %, which is our assumption: nobody measured the road (16 % on Palomar and the northern Independencia, where INEGI's terrain climbs 16 and 18 % over 100 m). Two carriageways less than 25 m apart share one height: the 30 m grid can't hold two. On San Isidro's S-bend they run about 45 m apart and INEGI puts them mostly 16 to 24 m apart in height, so 748 m still lean; that road has its own weights, because with the shared ones the bend jumped more than before. Houses and the ground near the road go to the height INEGI gives them, not to where the old terrain had them; a few beside the road give way to it (within 200 m the mean error goes from 1.33 to 1.28 m on Palomar, 1.82 to 1.65 on Saltillo, 0.72 to 0.60 on Matatlán, 0.99 to 0.79 on Colimilla, 1.72 to 1.44 on San Isidro, 1.82 to 1.42 on San Esteban, 0.54 to 0.40 on the southern Independencia and 0.81 to 0.70 on the northern one). Other streets are weighted to keep their slope, not fixed: 76 m more of side street passes 22 % near Saltillo and 124 near San Isidro; 76 less near the southern Independencia. At 30 m it can't level every hairpin: where two turns pass close, some lean stays |
| `cauces.py`, `cauces.mjs` | the bed of the 167 km of year-round rivers, after `cama.py`: how much each 30 m point within 90 m rises or sinks (`cauces.json`, added by `hornea.py` after `camas.json`). The bed is the deepest INEGI's 5 m terrain has within 20 m of the river's line, and never rises downstream. It averaged 7.9 m above that and is now 1.1 m; what ran uphill by more than 3 m went from 20.1 to 4.7 km. No point goes below what INEGI has within 30 m of it, so it cuts no trench where the line is drawn off its valley; streets, houses and the monuments' ground hold their place (10 houses of 1.4 million and a few metres of one footpath move more than 1 m). 58 % of what still climbs is within 40 m of a street or a house. Bake with `hornea.py` after `cama.py` and again after this one: each reads the heights the site has |
| `camellones.py` | cuts out of `calles.gz` the medians inside a published ramp or over a published trench. Run it with `--escribe` after `vida.py` or `forma.py`, before `hornea.py`; the page also cuts them itself when it loads |

- **What is real and what isn't:** which streets cross, which one goes over, their lanes and their names come from OpenStreetMap, and the
  look of walls, kerbs and railings from street photographs. Heights and slopes are not surveyed: they come out of `resuelve.py`. Widths come
  from the number of lanes (`anchos.py`).
- **Only what was looked at is published.** `listos.json` names each approved crossing by a point of it; `"puente"` after the point publishes only
  what passes over. `python3 forma.py` writes those, and `--todo` writes every crossing, to look at them.
- **Where the painted road isn't where OpenStreetMap has it** (Periférico Norte, up to 9 m), cars drive on the paint, so the ramp or trench must too. `"pintado"` after the point in
  `listos.json` does that: `trafico.py` writes how far `eje.py` moved each point near it (`desnivel/corrido.json`) and `forma.py` moves the floors by the same amount. Run `trafico.py` first.
  Moving the cars to OpenStreetMap's line instead sat them right in the trench and left them on the medians outside it.
- **To add a crossing**, confirm it in a satellite picture and a street photo first (OpenStreetMap says which street goes over; the photo decides), add its point to `listos.json` and run
  `forma.py`, `trafico.py` and `forma.py` again. After any change to `techos.py` start with it, then `resuelve.py`: `resuelve.py` reads the `techos.json` it leaves outside the repo, and an old one moves the heights without failing any test. A bridge with no photo of its railing gets one of two styles from its street's number; `barandales.json` keeps the choice, so a published one never changes.
  `forma.py` writes the walls of ramps and trenches to `desnivel/orillas.json`, and `separa.py` moves the lanes beside them to .85 m
  when they are more than .25 m short of it, as far as the painted street allows. Where a lane turns across the foot of a ramp, `pies.mjs` takes the spots from `pisos.mjs` into `pies.json` and `forma.py` puts no railing there: run
  `node pisos.mjs > faults.txt; node pies.mjs faults.txt; python3 forma.py`, then `pisos.mjs` once more, which must end «sin fallas».
- **Railings follow the photos:** `estilo` in `forma.py` picks white tubes, the concrete parapet or República's steel zigzag. Jorge Álvarez del Castillo is two decks, each with its own
  railing in the middle. The flower pots on Vallarta's median are the page's `MACETAS`: the photo shows them, their spacing is ours.
- **Vallarta over Patria** has three levels. Two streets the solver used to drag down with the trench stay level (`ARAS` in `resuelve.py`), and the ramps' lengths come from the shadow of their walls in Esri's picture (`SUAVE`, `PIE`).
  `calles_corridas.txt` moves nine points of the painted side lane, which Overture's older copy had up to 3.4 m too near the bridge: keep it when tile c9-7 is baked again. The bus stop on that lane moved with it (`corre_parada.py`).
  The white planters' shape comes from the photos; their number, size and grass are by eye, narrowed to the median the lanes leave.
- **A U-turn or street that crosses level over a trench** is often tagged as a bridge, and `resuelve.py` would raise it: add its point to `HUNDE` there and only the road below sinks.
- **In the page**, `C.niveles.piso(x, y, z)` is the floor under a body at height `z`, and `pisa`, `calle` and `estorba` say the nearest floor, the
  height of a street and whether something `n` metres tall fits. The ground isn't painted over an open trench; houses and trees in the way are cut or
  hidden when their tile arrives, and other layers keep off through `C.libres`. Medians are cut before the street layer reads them, which waits for this
  one five seconds at most; after that they stay as they are until the next visit. The traffic asks it for its floor: each street's profile is read every three metres, and both
  axles rest on it, so cars climb the ramps nose up. A tunnel this layer doesn't have keeps its cars hidden.
- **In the driving game** (`web/juego/mundo.js`) the same floors hold the cars, the officers and the camera: `piso(x, y, z)` is the floor, `contra` adds walls, parapets and
  pillars, `rayo` stops at slabs, and `otro(…)` says whether two bodies are on different levels (measured from each one's own ground, so a hill isn't a bridge). After changing
  `niveles.gz`, `forma.py` or any of these, run `node experiments/ciudad-3d/juego/pruebas/pisos.mjs` (ten seconds, no browser): it drives every lane of every crossing, sends a
  patrol down behind the car and throws it at the walls. It also walks the ground streets that pass under a bridge or beside a ramp: nothing overhead may wall them off. Its `SABIDO` lists the drawing faults still open. Missions (`ruta.js`) use the underpasses that are dug (`mundo.cavado()` tells it where they run: 4 of the network's 170 tunnel streets on 25 Dec 2026) and go around the rest. `pruebas/caminos.mjs` checks both, and counts the routes that pass through a house.
- **Nothing stands where cars drive:** after planting trees, benches, posts or stalls beside a street, run `node experiments/ciudad-3d/juego/pruebas/arroyo.mjs --base …` with the
  preview running (`--solo postes`, half a minute, checks the whole city's lights, stop signs and bollards; `--solo cosas`, two and a half minutes, the places in its `EN` list; `--en "name:x,y"` for others; `--solo cosas --parte 1/4` checks a quarter of those places, so the parts can go at the same time and each fits in its turn at the graphics card).
  It compares positions with the lanes, so it also finds things nobody can crash into. On commit 5cea0371e it must fail. It compares heights too: a planter on a plaza five metres above a sunken road isn't in its lane.
- **No car changes floor at a jump:** after touching `perfil` or `nivel` in guadalajara-3d-trafico.js, `niveles.gz` or the traffic tiles, run `node experiments/ciudad-3d/juego/pruebas/saltos.mjs --base …` (half a minute). It drives every street that has cars and fails where the height jumps more than the ground does.

### Roads that still lean (measured 25 Dec 2026)

On the streets cars drive, 6,726 m lean more than 20 % across and 1,092 more than 30 %, on 29 streets. It was decided that day to stop here: 998 of the metres over 30 % are on four roads already
leveled as far as the 30 m grid allows, and the rest is mostly a mild tilt. `node juego/pruebas/ladeo.mjs` measures it again.

| Over 20 % (m) | Over 30 % (m) | Steepest | Street | Where it is |
|---|---|---|---|---|
| 940 | 0 | 28 % | Carr. Jiquilpan - Guadalajara | (-13867, -16872) |
| 828 | 38 | 31 % | Av. Jesús Michel González | (-7722, -20291) |
| 748 | 576 | 56 % | Av. Bosques de San Isidro Sur | (-3507, 11199) |
| 502 | 98 | 39 % | Camino a Colimilla | (11992, 1838) |
| 486 | 304 | 51 % | Camino a Matatlán | (17059, -880) |
| 372 | 0 | 28 % | Av. de la Patria | (-5278, 4519) |
| 358 | 0 | 24 % | Av. Las Fuentes | (-6772, -6278) |
| 294 | 0 | 27 % | Carr. a Saltillo | (376, 12375) |
| 284 | 0 | 23 % | Prol. Las Fuentes | (-6064, -6537) |
| 284 | 0 | 27 % | Av. Vista a la Campiña | (-6810, -6245) |
| 276 | 44 | 49 % | Periférico Norte | (6319, 4721) |
| 226 | 0 | 24 % | Carr. Guadalajara - Tepic | (-22011, 6142) |
| 190 | 20 | 33 % | Carr. MEX 54 - San Esteban | (-1406, 13473) |
| 180 | 12 | 31 % | Justo Sierra | (6442, -7632) |
| 758 | 0 | 27 % | 15 more streets, 100 m or less each | |

## On foot or by car from any place («A pie», «En coche»)

- The two buttons above the bar open the game at the chosen place, or where the camera looks when it is closer than 450 m. Addresses: `#a-pie=baratillo`, `#en-coche=puente`, `#a-pie=x,y,degrees`. A new place in `VISTAS` gets them by itself.
- Two tables in `web/guadalajara-3d.js`: `SOLO` lists the views with nothing to walk (no buttons), and `ENTRA` the places where the view alone gives a bad start, `[x, y, degrees]`, with a fourth value 1 for exactly there and up on a bridge.
- `J.entra(q)` in `web/juego/juego.js` waits for the tile, then `aPie()` finds the nearest free spot off the roadway facing open space, and `enCoche()` the nearest clear street within 420 m. On foot there are no missions, wanted level or car, and stalls (`C.solidos` kind 1) taller than 60 cm block the way; a car still knocks them over.
- After touching any of this or adding a place, run `node experiments/ciudad-3d/juego/pruebas/recorre.mjs --como pie --solo NAME --carpeta DIR`, then `--como coche`, and look at the pictures: the test does not notice a start that faces a wall.

- **Raised floors:** whoever walks stands on the ground, the pavements, the floors of `__pisos` and what a place adds to `C.altos`, a list of functions `(x, y) => metres above the ground`. A model that
  draws a floor higher than that needs its function there, or the walker sinks: La Estampida's lawn and mound did (25 Dec 2026).
- **Where the walk starts:** the place's whole front in view on a phone, no tree or post before it; `ENTRA` in `guadalajara-3d.js` fixes the spot. Look at `recorre.mjs`' pictures, since it passes a start that faces the wrong way.

## What a place may cost

Each new place may add 1.2 ms to a frame on the desktop and 1 ms on the phone's screen, measured with `puerta.mjs` against the live version, from its button and from where the walk starts.

- **One exception, the Feria del Cartón:** switched on, it adds up to 1.4 ms inside the aisle on the desktop (0.6 ms on the phone's screen), because there the stalls fill the screen on both sides. It was accepted on
  25 Dec 2026 because it stays off until someone turns it on; off, it adds 0.0 to 0.1 ms.

## Wild land: the canyon, the hills and the woods (`monte.py`, `web/guadalajara-3d-monte.js`)

- `monte.py` takes the median of six Sentinel-2 dates of the rainy season (25 July to 26 August 2026, clouds masked; the few points cloudy on all six take their nearest clear neighbour, and it stops if they pass 0.4%) and Meta/WRI's canopy heights. Red: NDVI. Green: how light the ground is. Blue: tree cover or, on water, how brown it is. Only the Santiago and the Verde in the canyon carry that brown (0.85 or more, with a 40 m margin; the shader tells river from creek by it); dams, lakes, creeks and the river at El Salto, which the satellite sees covered in lilies, are zero, and the viewer paints them as the map's own water. Inside the river's outline, pixels that are open water are nearly black in green, so the shader draws water only there and a stony bed, with bushes where NDVI is high, in the rest (red alone loses the strip to WebP's chroma subsampling). Open water is where NDVI is near zero or where green against short-wave infrared says water; an unbroken thread along the wettest cells of each arm longer than 1 km joins it. That thread is a drawing choice: below the Colimilla dam the index sees water in 27 to 52% of the bed on the six dates, and the map draws it in 82% of the 20 m cells (95% of the phone's 40 m ones). `ciudad-monte.webp` (20 m, 1057 KB) is for computers, `ciudad-monte-m.webp` (40 m, 297 KB) for phones and for planting, `ciudad-monte-f.webp` (80 m, 269 KB, from `--fuera`) for the relief around the city, where tree cover is estimated from NDVI. No bake needed.
- The ground shader (`monte` in `guadalajara-3d.js`) paints it only where the built-up density is low, and blends the river after the city's water. Without the images (`uMt` 0) the map looks as it did before them. A phone asks for them only when more than a fifth of the land within 2.5 km of the camera is wild, or from high up. It frees the images and the plants when less than a tenth is (`sueltaMonte`): kept, they cost memory everywhere else. The images are block-compressed like the photos (`enBloques`), a quarter of the size; their sides are first trimmed to a multiple of four. To weigh one place: `memoria.mjs --mapa --modo telefono --vistas expiatorio,arcediano,expiatorio`.
- `guadalajara-3d-monte.js` plants bushes and trees in 125 m cells around the camera, up to 3 ms a frame. Never on roads, paths, houses (2 m clear), the plan's parks, plazas, pitches and water, or cliffs. They have no collisions. The position of each plant is drawing.
- Drawing, not data: rock bands on steep ground, cobbles, gravel bars, foam, and which streams show a stony bed (the narrow ones). The canyon's terraces are the map's paper style (`capa`).
- Checked against dated photos from Wikimedia Commons, camera by camera; `fotos.mjs` takes `ojo`, `mira` and `fov`, and `piso` sets the camera's height above the ground.

## Plants on the dams (`humedales.py`, `web/ciudad-humedales.webp`)

- `humedales.py` reads the Sentinel-2 windows already in `experiments/satelite/el-salto/cache` (gitignored; it downloads nothing) and writes a 187 KB image for two dams and the land around El Ahogado. Red: how much of the six dates each 10 m pixel was not open water. Green: how dry. Blue: how bright. The ground shader reads it only where the map already paints water (`humedal()` in the core; its two boxes, `HUM` and `HUV`, must match what the script prints).
- **Measured** on six clear dates, 8 Oct to 17 Nov 2026, inside OpenStreetMap's outlines: El Ahogado 555.2 ha, with 6.2 open water, 509.2 plants and 39.8 neither; Las Pintas 34.8 ha, with 19.7, 6.1 and 9.0. Water is band 11 below 0.10 and plants NDVI above 0.4, as in `experiments/satelite/`. Water under plants counts as plants, and nothing here says which plant or how clean the water is.
- **Drawn:** the greens, the clumps, the wind lines, the darker beds (placed where the satellite sees darker plants), the thin channels (only in pixels that hold some water) and the strip of mud, reeds and dry grass on the shore.
- **The land around El Ahogado** is a third strip of the same image: the six dates' median NDVI, brightness and redness, which `campo()` in the ground shader turns into green, dry grass, bare earth and pale ground. It fades out 700 m before the window's edge and where houses are dense. Furrows, scrub and grain are drawn. Within 850 m of the plant roads are painted as earth, because they look pale in the image; elsewhere they stay paved.
- Other dams and Lake Chapala stay plain water: nobody has measured them for this map.

## Trees up close (`web/guadalajara-3d-arboles.js`)

- Within 160 m (95 on a phone) each far ball gives way to a drawn tree at the same spot, height and colour; full detail within 58 m (34), 42 % of the leaf cards beyond. Near trees fade into the cards below, and the cards into the balls, whose nearest distance is `uV` in `VARBOL`. The module loads once the first picture is complete, or after 6 s.
- From there to 620 m (560 on a phone) each tree is one card facing the camera, painted from the near ones. `retrata()` takes 17 portraits after the module loads, one per frame (the fourteen kinds, two more laurels and one more pluma), each from eight sides and two heights with the tree's own shadow, into one image (23 MB of graphics memory with its reductions, 13 on a phone; nothing to download). `reparte()` draws straight from the tiles' tree buffers, and `tarjeta`'s vertex shader picks the kind, so it repeats `especie()`'s thresholds too. Beyond, the balls. `C.arboles.medios = false` goes back to balls from 160 m (95), which is also what happens if a device rejects the cards' shader.
- Fourteen kinds, in `NOMBRES`: laurel, jacaranda, primavera, rosamorada, tabachin, pluma, podado, naranjo, washingtonia, datilera, plumosa, bugambilia, arbusto (a clipped shrub, only planted), casuarina (only in Los Colomos). No register says which tree stands where: `especie()` hands them out by the ball's colour, so its thresholds, `VARBOL`'s and `tarjeta`'s must change together. The greens were measured on street photos of Vallarta and Colonia Americana.
- Los Colomos has its own mix: inside `COLOMOS` (segments with a width, in `guadalajara-3d.js`) no tree blooms and nearly half are casuarinas, taller and narrower than the tiles say. `VARBOL`, `tarjeta` and `deBosque()` repeat the rule and must change together. The castle and SIAPA's old tank are `guadalajara-3d-colomos.js`, which also raises the slope between them (`C.altos`), smoother in the map's terrain than in the photos.
- Trunks that fall on a roadway (`ANCHO` plus 0.75 m) move to the pavement as the camera comes within twice that distance, one 250 m square per frame (service lanes are not checked). Every trunk, planted ones too, goes to `C.solidos` as kind 3, and `C.solidos.olvida(x0, y0, x1, y1)` tells the driving mode to ask again.
- To plant some from another layer: `C.siembran.push((q) => q.siembra("my-key", [[x, y, null, height, "jacaranda"], …]))`. Each row is x, y, ground height (`null` takes `C.altura`), tree height in metres, kind, crown radius (optional), pit angle in radians (optional; plus 2 whitewashes the trunk). Lean, turn and tone come from the position, so there is no seed; the spot may shift up to 1.2 m so that the ball beyond the cards gets the right colour, which fails for sizes the city does not give that kind (an orange tree over 5.5 m, a palm under 6 m). Calling it again with the key replaces the list; without a list it removes it. Plants of 2 m or less get no ball, no trunk to crash into and no shift: from 160 m out only their card shows. The pots, planters, medians and pedestrian orange trees of `guadalajara-3d-vida.js` are planted this way, one list per 500 m square and kind.
- The `recorte()` look turns a colour teal when its blue reaches its red: keep greens with more red than blue.
- Cost (24 Dec 2026, middle frame at 1300 × 800, density 2, 200 frames with and without): +0.6 ms on Vallarta and Chapultepec, nothing for the whole city. Orange trees +0.2 to 0.3 ms, shrubs up to +0.2.

## Residential streets (`web/guadalajara-3d-barrio.js`)

- **No data file.** Everything is worked out from the tiles already in memory: street lines, footprints, the fronts' plan and the trees. All of it is invented from street photos (KartaView, CC BY-SA 4.0: sequences 1219887, 1179143 and 1273539 in Jardín Real, and others in the east and round the Centro), and the page says so; only where the streets and houses stand is real.
- **`estudia(L)`** goes over a tile within 3 km (1.5 on a phone): which side of each house faces a street of class 5 or 6, how deep its front is, which style it gets (open garden, railing, or right on the pavement), where the driveway, gate and path go. It follows the doors and garages that `guadalajara-3d-fachadas.js` planned for that wall, so it waits up to three seconds for them. From that come the lots, the empty lots, the parked cars, the medians and the trees. About 35 ms a tile, in steps of 2 ms or less; it takes 9 ms a frame while the camera is still and 2 while it moves.
- **`arma()`** writes the tile's buffers and **`celda()`** the things seen up close (walls, railings, gates, hedges, pots, posts), in 100 m cells out to 330 m (170 on a phone), freed as the camera leaves. Two programs draw them: first what is solid, near to far and without `discard`, so the card can skip what it covers; then what is seen through (railings, hedges, bushes). Each cell keeps its copies in order of how far they are seen, and in a cell more than 68 m away each bush draws nine of its twenty-four sprigs. A sprig is drawn leaf by leaf in the shader (`ramita`), never from the trees' leaf picture: from a few metres that one closes up into flat squares.
- **The ground is painted, not modelled.** `teje()` in the core paints, bottom to top: the ground between buildings (`P.fondo`), the lots on both sides of each street (`P.lotes`; `LOTE` holds the four kinds: concrete, lawn, brick, dry grass), parks, pavements, kerbs and roads; then `C.tapizan` adds front yards, medians and each street's own paving (asphalt, concrete slabs, paving stones, cobbles). In that texture an alpha of .42 means «this is the final colour»: without it the ground's shader treats the texel as asphalt or as satellite tint. At eye level the finest level is 64 m wide: 3 cm a texel on a desktop, 6 on a phone.
- **Medians.** Where two parallel roadways run less than 16 m apart, the strip between them is grass with one kind of tree per stretch, sown one list per 500 m square: the trees module picks one level of detail for a whole list. `V.franjas` (the avenues' medians, in `guadalajara-3d-vida.js`) come first: over Chapultepec's and the pedestrian avenues' nothing is added, over Chapalita's and López Mateos's only grass, over the rest only the trees. The painted strip is as wide as the raised one and ends 2.5 m before its tips; between two tips, and where a street crosses, it is asphalt. The raised medians carry one lawn in tones that blend, a worn edge by the kerb, clipped hedges in stretches of 12 to 14 m and a row of agapanthus or lantana, the same flower along a whole avenue (`FIG.seto`, `agapanto`, `lantana`).
- **The plan's grass** (parks, verges, the loops of an interchange) is painted by `P.prado` as a mown lawn: tones of 8 to 30 m that blend, faint mower stripes, dry patches. Up close each area is stencilled four times, 16 cm off to each side: where all four fall it is lawn, elsewhere its worn edge. A grass area under 180 m2 is a planting bed instead: kerb, earth, three to nine shrubs and, from 40 m2, a tree. Areas of 900 to 60,000 m2 get trees in groups of three to five wherever the tile brings none within 12 m.
- **Other people's plots.** Whoever builds a place by hand pushes its outline to `C.libres` (`[[x, y], …]` in scene metres, `arboles: true` to keep the city's trees). Inside it nobody else draws: `C.ajeno(x, y)` says whether a point falls in one, and the lots, walls, plants, cars, posts, wires, median furniture and strollers ask it.
- **Trees.** `g.vivero` gives the tile's own trees and `g.planta(d, q)` replants them: those that fell on a roadway or a driveway are left out, those that fell on a house move to the nearest yard at least 3.6 m wide (or are left out if there is none), and pavement, garden and empty-lot trees join them.
- **Asphalt.** `GRIS` in the core (`C.GRIS`) is the one tone for sunlit asphalt, on avenues and residential streets: 114 of 255 on screen, where the street photos gave 111 to 121. Marks painted darker than it are wear, lighter ones paint.
- **Lamp posts.** `g.faros` holds the avenues' lamps, whose posts `guadalajara-3d-cables.js` plants; on classes 5 and 6 this module plants them, because it moves a lamp out of a driveway (`g.lin.F` has them all; the core lights them from there).
- **Which way is north:** in the tiles, boxes and outlined buildings store y pointing south, and street lines and land uses pointing north.
- **Solid things.** What stands on the ground as a box, taller than 30 cm and longer than 50 cm (walls, railings, gates, fences), goes to `C.solidos` in stretches of 6 m as its cell arrives, so the game's car and its camera don't cross it. This module's lamp posts and parked cars don't stop anybody yet. A lot loses the stretch where its garden, from the pavement back to the house, would lie on any roadway: a street that doesn't share a corner with its own, or its own past a bend (`despeja`).
- **What each family adds to its house** (`web/guadalajara-3d-frentes.js`). `alzado` calls `window.__frentes` for every house front of families 8 and 9, and it draws with this module's pieces: a roof edge (clay-tile eave, stepped cornice, painted band, merlons or a stepped parapet), frames, small tile roofs or iron guards on the windows, a balcony, an upper room that juts out over the garage or the pavement, a tile roof or a striped awning over the door, a moulding over the painted base, a lantern, the light meter with its pipe, a rain pipe and plants in tins. It repeats the relief's own sums (bays, floors, window sizes, parapet height in `guadalajara-3d-fachadas.js`), so if those change there, change them here. Which house gets what is a draw by the house's seed, with other odds for open gardens, railed fronts and houses on the pavement. Copied from street photos of Santa Tere, Oblatos and Jardín Real (KartaView, CC BY-SA 4.0).
- **The parked car beside you** (same file, `window.__cochecerca`). Inside 25 m of the eye (15 on a phone) a parked car changes to the near shape of the traffic (`guadalajara-3d-carros.js`, without its driver), taken when the page starts and packed the first time that a car of its kind is near: four meshes of about 1,600 triangles. On top of it go wheels of sixteen sides with rim and spokes, the sills and arches of the van, the roof closed against the window frames, and a soft shadow under the body. It reads the tile's own list of cars, so places and colours are the same and the far shape stops being drawn exactly where the near one starts. `C.V.cochecerca.R = 0` switches it off. A car that reaches the pavement from a short yard has its gate drawn open.
- **Cost** (24 Dec 2026, middle frame at density 2, the layer switched on and off in the same page and on again as a control): +0.7 ms in the east and +0.9 to 1.05 ms in Jardín Real; on a phone-sized screen, +0.3 to +0.6 ms in the same four views. The module weighs 39 KB packed.

## Fountains OpenStreetMap maps as water (`web/guadalajara-3d-fuentes.js`)

- The baked streets paint them as ponds in the grass. The module covers 25 with a stone rim and raised water, all in one mesh; `FUENTES` holds each outline. The interactive floors are flat, with jets, and the one on a slope goes down in steps.
- They came from a rule (water of 600 m² or less inside a park, garden or plaza, or tagged as a fountain) that caught 62 places on 25 Dec 2026. Only those seen to be a fountain from above, in Esri's photo, are in; it also caught real ponds, a dry hollow, two stream beds and a pool. Don't bake the rule.
- Left as ponds because the photo doesn't settle what they are: (-2446, 3265) and (-842, 3598), under trees, and the three strips at (-6899, -4392), (-6882, -4363) and (-6890, -4378).
- Around the centre the photo sits about 3 m west of OpenStreetMap's outlines. The places stay where OpenStreetMap has them, like the streets.
- The rim's height is a guess, 40 cm above the highest ground on its edge. Water is drawn in all of them.
- Three also needed `SOBRAN` in `web/guadalajara-3d.js`: a house the photo doesn't show, a tree and a lamp post stood in the water.

## Pools (class 9)

- The ground shader paints every pool the same light turquoise, whatever its water looks like in the photo; ponds, rivers and fountains keep their own colours. It tells them apart by the ground texture's colour, so keep pools the bluest water in `USOS`.
- Nine pools had a building over more than 80 % of them in the data. On Esri's picture (25 Dec 2026) four are open pools with no roof, so `SOBRAN` in `web/guadalajara-3d.js` takes those buildings out: (-8400, 5827), (5544, -2162), (-2035, -14098) and (-7826, 13386). The other five buildings stay: at (17528, -16996) there is a roof, and at (-27095, -17848), (-4135, 6687), (-8925, -3959) and (-8067, -14674) no open water can be made out.
- Another 23 pools are covered between 20 and 80 %. Nobody looked at them for this; four had already been corrected as outlines.

## Glorieta Chapalita (`web/guadalajara-3d-chapalita.js`)

- **From OpenStreetMap:** the round garden, the roadway round it, the kiosk, the fountain, the hut and fifteen benches. **From photos** (KartaView, 2018, CC BY-SA 4.0, sequences 1259063, 1287185, 1287401 and 1288839; one of the painters' stands from 2005 on Wikimedia Commons, CC BY-SA 2.5): the concrete roadway, the yellow kerb, the lawn strip with jacarandas, the paved ring walk, the brick border, the lamps, the bins, the blue panel, the tables under parasols, the strings of coloured bulbs and the painters' stands. **From the satellite** (looked at, never copied): the crowns that close the circle, the kiosk's white roof, the round garden of hedges and the clearing south of it. **Drawn:** the inner walks, the rest of the kiosk and the fountain, the hut's looks, the flowers, the pictures on sale and their clip lamps, and the people; the page says so.
- The floor is painted in the ground's texture. `C.rematan` (new in `teje()`) runs after the lane marks, for a floor that must cover the asphalt ring that the traffic module paints; `C.tapizan` runs before them.
- By night each easel has a clip lamp in `C.luces`: a small glow and a pool of 1.3 m in radius, in front of the canvas, so the rest of the paving stays blue grey. The clipped hedges (`ch_boj`) follow the recipe of the Plaza de Armas's.
- The trees are sown with `C.siembran` (lists `chapalita` and `chapalita baldio`, the empty lot to the south-east, which the satellite shows as bare ground with trees on its edges).
- The plan's own kiosk and hut are hidden in code until the next bake of `web/ciudad/`.

## El Pájaro de Fuego and the water box on Avenida Arcos (`web/guadalajara-3d-pajaro.js`, 25 Dec 2026)

- The bird's corners come from one least-squares fit over five photos (three of January 2015, one of March 2022, one press photo of 2023); every slab corner lands within 4 px at 1280 px wide. It gives 12.5 m of height, as the AACA Digital study says, but 21 m from wing to wing where the study says 15: the page prints only the height. The buttress's buried ends and the board marks are by eye.
- Its place and heading come from Esri's picture, read by eye: allow two metres. The orange-red is the 2023 repaint, from the press; the free photos still show it yellow.
- The water box copies one frontal photo of March 2022. Its sides, back and roof are drawn. The baked block is hidden in `SOBRAN`; its name label was already on the map (`lugares.py`), so the figure gives none.
- The stone reads 1901; El Informador says «late 19th century». The page gives both, each with its source.

## Street sculptures: Tototl, Colunga's magos and the Rotonda's statues (`web/guadalajara-3d-esculturas.js`, 25 Dec 2026)

- **Tototl.** One least-squares fit over four photos of the sculptor's model (looked at, never copied into the repo): four prisms on one axis, most corners within 5 px at 744 px wide. Scale, place and heading come from fitting that shape to its outline and its shadow in Esri's picture, which gives 20.3 m; the registry says 20 m, one press report about 10 m. The page says so.
- **The magos.** Five pieces in the Sala, eight in the Magos Universales; places from Esri, heights and which is tallest from a drone photo of December 2024. Only one whole seat and four heads have free close-up photos: that seat is copied, the other bodies are drawn and the page says so. The sofa, the table and the couch are read from the drone photo alone.
- **The Rotonda's statues.** 31 points from OpenStreetMap. No face and no name, by rule: never add either. Clothes, poses and headings are drawn.
- `gc_estatuas` is one figure of 27,000 triangles up close and 1,900 from afar; split it if the plaza gets slow on a phone.

## Andares (`web/guadalajara-3d-andares.js`, 25 Dec 2026)

- Five landmarks share one frame: `u` crosses the boulevard to the east and `v` follows it north, from the ramp's tip (0) to
  the hotel (310). Outlines: OpenStreetMap ways 974512131 (ramp), 974437607 (hotel), 974512136 and 974512137 (office tower),
  465331674 (green-roofed block); the mall's blocks, the canopy, the pools and the brick store come from Esri World Imagery,
  read by eye. Low roofs line up with OpenStreetMap; tall ones lean about 16 m west and 39 m south in that picture.
- Heights: hotel 173 m, tower 140.7 m (CTBUH). The ramp's top (80 m), the floors and the mall were compared with those two in
  the architects' photos on ArchDaily (896714 and 915774), which were only looked at: none is in the repo.
- Made up: the ramp's west side repeats the east one, the mall's fronts that no photo shows, the shops' light, the people.
- `SOBRAN` in `guadalajara-3d.js` takes the baked buildings away. The other towers around are still the baked ones.
- The shape can be checked without a browser: `pinta.mjs` (notes, `herramientas/`) draws any landmark from a photo's viewpoint.

## Place names (`web/guadalajara-3d-lugares.js`, `web/capas-3d/lugares.json`)

Parks, hospitals, museums, markets, temples, monuments, sports grounds, cemeteries and colonias, from OpenStreetMap: `lugares_baja.sh` downloads (one query at a time, about five minutes, into `~/Movies/agua-gdl/ciudad-3d/osm-lugares`), then `lugares.py` writes the data in a second and prints what a listed name no longer finds (`--ve` prints every name).

- **Rank** 1 to 4 says from how far a name shows (`LIM` in the module). `FIJO` in `lugares.py` lists by hand the places everyone looks for; the rest get a rank from their kind and size (`clase`). A place missing or too quiet: add it to `FIJO`. A name the map already puts on a monument goes in `YA`, so it does not show twice.
- **Left out:** names over 44 characters that `FIJO` does not shorten (`--ve` lists them) and the schools of one bulk import (nodes 3799000000–3803000000), several of them kilometres from the same campus drawn in OpenStreetMap.
- **Points.** A big place carries several points inside its outline: when the middle is off screen or taken, the name moves to the point nearest to what the camera looks at.
- **Order.** `guadalajara-3d-avenidas.js` calls the module twice: first the names that matter at this distance, then the streets, then the smaller names, then the restaurants. Nothing overlaps: every name reserves its box. A name already showing is preferred, so they don't trade places as the camera moves.
- With Cortes, Transporte or Ríos on, only ranks 1 and 2 show, without colonias. Quality level 0 draws 60 % of them.
- Cost measured on 24 Dec 2026: 0.2–0.3 ms a frame (worst of 360: 1.1 ms). `__ciudad.ctx.lugaresPuestos()` says what is showing and the last cost.

## Street life (`web/guadalajara-3d-vida.js`, `web/guadalajara-3d-gente.js`, `web/guadalajara-3d-avenidas.js`)

```sh
zsh experiments/ciudad-3d/vida_baja.sh         # OpenStreetMap (Overpass) and KayKit's models, to ~/Movies/agua-gdl/ciudad-3d/osm-vida
python3 experiments/ciudad-3d/vida.py          # a minute and a half; writes calles.gz, vida.json and modelos.gz. It also needs scipy, node and web/ciudad/
python3 experiments/ciudad-3d/vida.py --rutas  # only the routes, 25 seconds: the medians stay as published, with their numbers and plants, and camellones.mjs isn't needed
node experiments/ciudad-3d/camellones.mjs --escribe --incorpora --angosta .3   # always after vida.py, which writes the medians whole: cuts what would stand on a traffic lane. Run it twice. A path that only grazes a median trims that edge; the median splits only where a path crosses it from side to side.
```

`eje.py` moves OpenStreetMap's avenues onto the roads the page draws, which come from Overture's older copy; `vida.py` and `trafico.py` share it. `vida.py` fits each OpenStreetMap way before joining them into routes and only to a road going the same way, and puts a shared point where the two roads cross; `--lista` writes what moved and what found no road. `separa.py`, which only `trafico.py` uses, then sets apart two streets that run side by side, whether they meet at a junction (a ramp joining its avenue) or are only about to, when their edge lanes run closer than 2.3 m: cars stopped abreast there touched, and neither ever moved. It compares only streets on the same level; for the 60 m before a ramp turns into a tunnel or a bridge (one OpenStreetMap way ending where the other starts) both count as being on both levels, because the opposite carriageway may already be tagged as the tunnel. It shifts the lesser street sideways within its asphalt and keeps 2.3 m to a third one; each run prints how many places were too close and how many still are. After it, run `juego/mapa.py` and `camellones.mjs --escribe --angosta .3`.

**How many lanes a street gets:** `trafico.py` narrows a piece when a neighbour runs close, without counting the street it continues as a neighbour (that mistake had cost about a thousand short pieces a lane). An added lane stays only if it fits: `dibujada()` rebuilds the line as the page draws it, simplified and with rounded corners, and the piece goes back to its old count when its lanes would leave the painted street or climb a median more than before. The run prints how many went back; none, or thousands, means something broke. `NO_SE_VE` lists the three places where no aerial photo shows the extra lane.

Bake the city after `vida.py` changes `calles.gz`: `vias.py` reads it to drop the buildings that cover 40 m or more of an avenue
(26, nearly all light-rail stations that OpenStreetMap draws as buildings).

- **Real:** the avenues, their direction and lanes, the street and restaurant names, the footbridges, and where the pharmacies with «Simi» in their name are, all from OpenStreetMap.
  The medians of Chapultepec, Chapalita and López Mateos were drawn looking at photos.
- **Invented, and the page says so:** how many cars and people there are, the traffic lights, who dances, the crowds at the Akron and at Casa Jalisco, and the sound,
  which the page synthesizes (no recordings) and keeps off until asked.
- **The 11 October march** has a panel with sourced text (`<template id="relato">` in the page). The drawing shows a peaceful crowd, not the police or the violence,
  and no real person. Change a sentence only with its source open.
- **Figures** are built in code (`FIG`); the cars, bench and bush are KayKit City Builder Bits, by Kay Lousberg (CC0). `hace` picks what each one does, from walking to waving a flag; the comment above `VF`'s `main` lists the codes.
- **Crowds** are in `guadalajara-3d-gente.js`: the Akron's stands, pitch and esplanade (built when the camera comes near), and `puebla`, which fills a 500 m tile with people at
  its bus stops, plazas, parks, markets and universities, one tile a frame, and frees it when the camera leaves. The places come from `gente.gz`: the stops are SETRAN's GTFS, the rest
  OpenStreetMap; who stands there, the shelters and the stalls are invented. No fan gear carries a crest or letters. No place lies within 1.9 m of a pool, a fountain or a wall, and only the ones
  with 5.9 m clear all round get somebody strolling or running: those walk a circle of up to 5.6 m (`da` in `guadalajara-3d-vida.js`). The fountains drawn by hand are in `AGUA`, in the page's script.
- Inside the outlines of `C.libres` (ground that one layer draws by itself) the promenades plant no tree, bench, pot or lamp and `puebla` stands nobody: its owner does. Whoever walks along a promenade still crosses it.
- **`Q`** holds how many of each a phone and a desktop draw. With reduced motion everything starts still; «Movimiento» in the «Ver» menu starts it.
- `window.__ciudad.vuela('chivas' | 'simi' | 'marcha')`, or `#marcha` in the address, opens each scene.
- `web/guadalajara-3d-lotes.js` paints the lots into the ground once (`ctx.tapizan`, layer .536: over the service aisles, under the streets) and parks the traffic's own cars, without their drivers, at the traffic's three levels of detail and a fourth with half the faces; past 900 m (520 m on a phone) only the painted ones are left. Which car stands in which bay comes from the same hash in JavaScript and in the shader. `ctx.lotes.cerca(x, y, r, fn)` calls `fn(x, y, heading, length, id)` for every parked car near a point and `ctx.lotes.saca(id)` takes one away. The same file paints the dry ground round the stadium, everything that isn't a park, a pitch, water or a built block: the stencil counts the turns of each kind of use apart, so neither a pitch inside a park nor a plaza the tiles bring twice opens a hole in it. Its trees go through `ctx.siembran`, one 260 m square every 30 ms.
- `ctx.simis.cerca(x, y, r = 5)` says whether something planted at x, y would hide a Dr. Simi from someone across the street: r metres to each side of him, up to 13.5 m from the wall. The files that plant posts, signs and stalls don't ask it yet.

## Paseo Alcalde (`web/guadalajara-3d-paseo.js`, 26 Dec 2026)

From Libertad's end (y 319) to Jesús García (y 2114) the avenue is a 10 m walkway with one car lane on each side; only Juárez–Independencia and Manuel Acuña–Juan Álvarez are for walking alone. The module replaces three walking strips of `calles.gz` through `window.__franjasMas` (called right after `__calles`; replace in place, never remove, because a strip's index seeds plants and stalls).

- **Section:** ITDP México's 2023 sheet (sidewalk 4, lane 3, walkway 10, lane 3, sidewalk 4). Lane axes are OpenStreetMap's; north of Juan Álvarez the map has no southbound lane, so that one is paved where it should be and carries no cars.
- **What decided each stretch.** Juárez–Independencia: street photos of the Catedral, 26 June and 27 August 2025 (Commons) and 10 October 2025 (Crónica): bare concrete, no trees in the walkway. The orange trees that were there came with 26ffac870, which names no source. Santuario: it comes from Esri's aerial photo alone (undated; no street photo found), so it is the least certain stretch: bare concrete, two even rows of small dots read as pale blocks and young trees, in the order seen from above, and two station roofs. Which dot is a tree, the blocks' height (45 cm, a seat's), the roofs' height and supports, and the lamps are assumed. Two-lane blocks: tabachines at Guillermo Prieto (Commons, January 2023), in ITDP's sheet (2023) and at Reforma (Milenio, 22 December 2026); two rows at the walkway's edges, thin and mostly in leaf with a few flowers, as at Guillermo Prieto; half in full bloom only between y 403 and 484, where the aerial shows red. That photo also decides the tall blocks and benches between trees, the dark strip down the middle, and the slim dark lamp posts and small trees on the sidewalks. Where each one stands is drawn. Nothing newer than 2023 was found for the other blocks.
- **What the city scatters stays out:** `ANDADOR` in `guadalajara-3d.js` marks the blocks with lanes. `C.ajeno(x, y)` is true there, so generic poles, lamps and trees skip them; people and stalls ask with `C.ajeno(x, y, false)` and may stand there. If a block's axis changes in the module, change it there too.
- **Tree flag:** 16 more in a planted tree's turn thins its crown and trunk and leaves few flowers (`guadalajara-3d-arboles.js`); far away it uses `pluma`'s picture.
- **Strip fields:** `k` colour, `t` paving mode in `PT` (6 lane pavers, 7 concrete with a dark strip down the middle, 9 without it, 8 crossing with worn zebra, -1 no floor), `h` height, `amuebla(planta)` furniture, `brota` and `arbol` the figure that also plants a tree, `suyo` ignores `C.libres`. `por: 0` is a floor nobody walks: without it the walkers' route runs along the lane and `guadalajara-3d-peatones.js` closes it to cars.

## Street stalls (`web/guadalajara-3d-puestos.js`, `-vestuario.js`, `-pisos.js`)

- The first corner is three tejuino carts in front of the Cathedral; the button «Carritos de tejuino» passes by them after the last cart of the city. **Copied from photos:** each cart's shape, colours, goods and size, and the clothes people wear. The page's sources name the three Commons photos. **Drawn, and the page says so:** where the carts stand, who sells and who buys. Letters say only «TEJUINO», «CON NIEVE» and «CON NIEVE DE LIMÓN»: the real carts also carry business names and printed ads, left out.
- **Tejuino carts across the city (`web/guadalajara-3d-tejuinos.js`):** the same three carts repainted, 74 of them, each with its seller, buyers and things, through `C.puestos`. Code writes the table of places (`LUGARES`), never a hand: `tejuinos.mjs` takes markets, plazas, churches, parks, schools and stations from OpenStreetMap and looks for pavement beside each; `tejuinos_pagina.mjs` tests every spot in the page with the graphics card (posts, trunks, fences, roofs, low crowns, grass or asphalt underfoot, and which of eight sides sees the cart clean) and moves or drops it; `tejuinos_escoge.mjs` gives each its model, paint, cloth and scene, with no two alike within 5 km, and writes the table; `tejuinos_fotos.mjs` photographs them. View `tejuino` is cart 67, at the Glorieta Chapalita. One in four stays at night (`trasnocha`), and then the button and the labels leave out the rest. **From OpenStreetMap:** the places. **Drawn, and the page says so:** where each cart stands, who sells and who buys.
- Chapultepec's Saturday is `web/guadalajara-3d-chapultepec.js`, view `chapultepec`: 90 stalls of 30 kinds on ten stretches of the median, 42 of them with a canopy, bulbs strung from canopy to canopy, and the walkers' lanes. **From a source:** painters, craftspeople and booksellers keep to their own blocks (guadalajara.cc, linked on the page); goods, canopies and clothes follow a 2026 video walk and older press photos. **Drawn:** which stall stands where, the pictures on sale and the people. `PASEO` in that file is the table of places (metres from each stretch's first end); no stall touches a trunk, and no canopy covers a bench.
- `C.puestos` is one engine for any row of stalls. Push a class and a row from any layer, before or after it loads:
  ```js
  (window.__puestos ||= []).push({ clase: "mi-puesto", ancho: 3, fondo: 2.4, alto: 3, arma(d, pon) {   // metres; x towards the customer, y along the front
    pon("carpa", 0, 0, 0, [.95, .93, .88], undefined, { lejos: 1 });                                  // figure, x, y, turn, two tints; `lejos: 1` keeps it as the far shape
    pon.quien("sirve", -.9, 0, 0, d.de([[.9, .9, .88], [.3, .4, .6]])); } });                         // a person from the cast; `d` draws from the stall's own seed
  window.__puestos.push({ sitios: [[x, y, heading, "mi-puesto", seed]] });                            // or { p: line, clases: [[class, weight]], paso, aire: [from, to], salta, … } for a row
  ```
- Three levels: whole figures within 140 m (105 on a phone), a simpler twin (`nameL`, or `sencilla()` makes one) to 430 (230), and only the `lejos` pieces to 2,600 (1,300). A stall's instances are freed as the camera moves away; each figure's shape, once built, stays in memory like the rest of `FIG`. Work is cut into steps of about 1 ms a frame; after a jump of more than 90 m it may take 5 ms until the near figures are there. Figures too big for one step are generators with a `yield` between parts (`nueva(name, shadow, function* (h) {…})`).
- Each stall goes to `C.solidos` (kind 1), and `C.puestos.hay(x, y, m)` says if one is within `m` metres (12 at most): the crowd of the plazas uses it to keep off.
- `guadalajara-3d-vestuario.js` is the cast: `P.partes` builds a person from options (age, build, clothes, hair, what each hand holds) and `elenco` lists 27 of them, with a simple twin each. Codes 30–34, 47 and 48 of `hace` are their gestures: drinking, serving, painting, looking at goods, chatting, waiting.
- `C.pisos` lays real paving over the city's ground (Plaza Guadalajara's slabs, band and walk, measured on satellite and photos); `C.pisos.alto(x, y)` is its height, so nothing stands under it.
- **Pieces of the Centro (`guadalajara-3d-centro.js`):** the list of plazas that load on their own when the camera comes near: `[name, x, y, metres, version]`. Each one lives in `web/capas-3d/centro/NAME.js`, registers itself in `window.__centro[NAME]` and receives the same `V` as every street layer. Raise the version when you change a published file (`/capas-3d/*` is cached for a day). Its outline goes in `C.libres`, so no other layer plants, paves or walks on it.
- **Plaza Guadalajara** (`capas-3d/centro/plaza-guadalajara.js`): positions measured from a drone photo with the camera solved (December 2024), checked against a 2025 photo from the ground and two at night. Lists at the top of the file (planters, posts, stairs); poinsettias and Christmas spheres show from 1 December to 6 January. It hides the old plaza baked into the Cathedral's model by cutting its index count.
- **Street stalls of the Centro** (`capas-3d/centro/calles.js`): Galeana and Pedro Moreno, the square of San Juan de Dios with its taxi rank, Javier Mina beside the market, and Paseo Hospicio with its long pool. The umbrellas, the goods, the pool's stone kerb and the jets are drawn from four photos; which stall stands where is invented. For Galeana and Pedro Moreno, [«Centro de Guadalajara (feb 2026)», 1 Feb 2026](https://commons.wikimedia.org/wiki/File:Centro_de_Guadalajara_%28feb_2026%29.jpg) (YdelaT, public domain); for Javier Mina, [«San Juan de Dios (septiembre de 2023)», 10 Sep 2023](https://commons.wikimedia.org/wiki/File:San_Juan_de_Dios_%28septiembre_de_2023%29.jpg) (YdelaT, CC0); for the square and its taxis, [«Guadalajara Downtown11», 8 Aug 2015](https://commons.wikimedia.org/wiki/File:Guadalajara_Downtown11_%2820226750379%29.jpg) (terri_bateman, CC0); for the pool, [«Centro histórico de Guadalajara, 2025», 24 June 2025](https://commons.wikimedia.org/wiki/File:Centro_hist%C3%B3rico_de_Guadalajara,_2025.jpg) (Raúl-Kalika, CC BY-SA 4.0). Rows (`fila`) go around trunks and lamp posts with `estorbos`. The parked taxis are the traffic's own figure with its glass repainted, because the stalls' shader has other colour codes. Gesture 57 is the water: threads that always face the camera and travel along a parabola, and rings on the surface (parts 200 up).
- **To measure on the map,** look straight down (`x,y,distance,0,89,2`) and calibrate with something whose place you know. A picture 640 px high from 42 m is .0563 m per pixel, and it grows in proportion to the distance; roofs lean outward, so read positions at the ground.
- **Walkers in real clothes near the camera:** `C.viste(walker, x, y, z, cos, sin, distance, moving)` (`-vestuario.js`) draws a passer-by from the wardrobe and returns true; `guadalajara-3d-vida.js` falls back to the plain figure when it returns false.
- **Stall classes** also take `luz: [[forward, left, height, reach, strength]]` (a bulb and its pool at night) and `blando: 1` (people without a stall: nothing to crash into).
- **Hours:** a row of stalls takes `cierra: 1` (gone at night) or `abre: 1` (out only at night). A row that is not out is not an obstacle for whoever drives.
- **Food sellers (`guadalajara-3d-vendedores.js`):** charcoal tacos, desserts and salchipapas beside the Expiatorio at night, a motorcycle torta stall and a cut-fruit cart by day, each drawn from a dated photo taken in Guadalajara; the page says which places are real. Five sellers: +0.20 ms (walkway, night) and +0.15 ms (corner, day) on a phone's screen, 25 Dec 2026. `C.vende(x, y, heading, luck, small)` puts one anywhere: fruit, ice cream, a torta stall or bagged snacks by day; salchipapas, corn, tacos or desserts by night. Ice cream and corn copy photos from Tlaquepaque (2016, 2018), the snacks one from Guadalajara (2015). `venden` in `guadalajara-3d-gente.js` calls it once per tile, before the people, in plazas and parks and at big bus stops; it asks at eight points around the place, so nothing lands in `__sinGente`, `__sinVenta` or another stall.
- **Lamps of your own, at night:** `C.luces.push({ c: [[x, y, reach in metres, strength 0–1], …], f: [[x, y, z, bulb radius, r, g, b], …] }); C.alumbra();` from any layer, at any time. `c` adds to the street lamps' light map (`C.FAROL`), so the ground, people, stalls and trees near it light up; `f` is the bulb you see. To change them, edit your object and call `C.alumbra()` again. `guadalajara-3d-pisos.js` draws them: one more pass only when the list or the map changes. `C.faroles` stays for lamps with the street lamps' own pool.
- Cost of the corner (24 Dec 2026, middle of three runs of 40 frames, against `main`): +0.4 ms on a desktop at density 2 and +0.7 ms on a phone's screen, at 13 and 25 m.

## Vía RecreActiva (`web/guadalajara-3d-via.js`, `via.mjs`, `web/capas-3d/via.json`, 25 Dec 2026)

- **On** on Sundays from 8:00 to 14:00, Guadalajara time, or from its button or `#via`. It closes the streets of nine OpenStreetMap route relations (Ruta 1 is 16439879) and puts people on them. `window.__via(true|false)` does the same.
- **The table:** `node experiments/ciudad-3d/via.mjs RUTAS.json` matches the relations (an Overpass answer, kept outside the repo) to the map's own streets: `c` holds [name, dx, dy, half width, free middle] in decimetres; `d`, the halves of streets that split around something (Los Arcos), so both close. Left out: roundabouts, which stay open to cars, and pieces under 90 m. Where an open street runs right beside the route (Patria's side lanes, Mina at the Calzada), the half width shrinks to the room there is, 3.3 m at least; a street that only leads into the route closes with it. The script prints both lists. A deck is never narrowed for the street below it.
- **Closing:** `T.cierra(line, "via")` and `T.reabre("via")` in `-trafico.js`; `F.cierra(D, who)` and `F.abre(who)` in `-flujo.js`. Cars on a closed street vanish at the moment it closes; a street whose every exit is closed closes too. Crossings are walks with `rueda: 1` in `-peatones.js`: with a light, people go only if it stays red for as long as they need and the crossing is empty; without one, every 56 s the cars are held before the crossing and people go. A street on another level closes only when all its exits are closed. The streets open while someone drives in the game, and with «Transporte» on the people aren't drawn: the buses keep their timetable, without Sunday detours.
- **People:** four lanes each way (bikes fast and slow, skates, on foot) within 460 m of the camera (230 m on a phone), at most 420 (150). At the end of a stretch they cross to the other side and come back. Movements 81–86 are its own.
- **Test:** `node experiments/ciudad-3d/via_prueba.mjs` (about 20 s, no browser) runs 15 minutes at seven places with real traffic. It fails if someone waits over 100 s to cross, a car stands over 240 s, anyone touches a car, people stand inside each other (counted as drawn, by body), few people get across, the streets don't close with motion off, more than 12 people end up on someone else's spot with motion off, or the streets don't reopen. **On 27 Dec 2026** it passes at the seven places with seeds 1, 2, 3, 4, 5 and 7. The longest a car stands is 193 to 196 s near (574,588), in the queue at (719,609) by Mina and Juárez, whose cause was never found; before that day's changes it reached 417 s with some seeds. If it fails there again, don't raise the limit. **Still open, seen only without the Vía:** Patria at (-6174,4310), up to 731 s, where two lights stand 40 m apart and one car fits between them; and Álvarez del Castillo at (-1785,3629), 255 to 326 s, perhaps for the same reason. The test isn't part of `check.sh`. On 26 Dec 2026: longest wait 53 s, longest queue 193 s (Javier Mina, where detoured cars share one green), no contacts, at most two pairs overlapping at once. Lanes are set in metres (`CARRIL.o`), so a bike, a skater and a family fit side by side on the narrowest street (2.75 m usable per side); at a street's end the inner lanes turn first and those on foot last. On avenues with a median only the side in OpenStreetMap's relation closes, as a press photo of the Vía also shows; no source found says whether both sides of Chapultepec close. `trafico_prueba.mjs` near Los Arcos gives the same numbers as before the Vía.
- **Not drawn:** the activity stands, the loan-bike desks and the night edition.

## Zoológico Guadalajara (`web/guadalajara-3d-zoologico.js`, `-fauna`, `-safari`, 26 Dec 2026)

- **From OpenStreetMap:** paths, ponds, pens, the train's lane and its bridges, the safari road, the chairlift's 17 points and most buildings (`OSM`, `ANDADOR`, `TREN`, `CABLE`; decimetres, relative). **Read by eye from Esri World Imagery:** the entrance canopy, the works site, the masai roofs, the cages. The curved wall on Calzada Independencia keeps the outline the city already had. **From photos on Wikimedia Commons:** the frog-and-monkey fountain, the gate and water wall, the chairs and towers, the safari sign, the flamingos' lake.
- **Animals:** OSM names the pens of lions, tigers, hippos, elephants, cheetah, puma, giraffes, rhinos and lechwe. The zoo or the press names the other species; which pen each one has, how many there are and what they do is supposed. Four white rhinos arrived in October 2026 ([El Informador](https://www.informador.mx/jalisco/zoologico-guadalajara-la--increible-travesia-de-cuatro-rinocerontes-blancos-20261021-0112.html)).
- **Safari trucks and train (`-safari`):** three paints (cheetah, zebra, giraffe), measured from the zoo's own side view of a truck; five trucks go round `L.pista` and three white road trains round `L.via`. `horario()` gives every vehicle the same timetable, shifted, so they can't meet: a trapezoid of speed between stops (boarding, giraffes, hippos, rhinos; three stations). How many there are, their speed and their stops are supposed. Movement 94 follows the ground: phase = wheel turn + 64 × pitch + 8192 × roll. They don't run at night. For a test, `__zoo.SAFARI.t = seconds` stops the clock.
- **The train has no rails.** Photos show rubber tyres on a paved lane between low ochre walls. Every place where a path crosses it is a bridge in OpenStreetMap: `PUENTES` lifts the lane 2.95 m there, with arches, and people walk under. `rasante()` works out the lane's height once: the ramps it adds climb at most 13 %, and where the ground is steeper the lane follows it (0.19 at the steepest, measured every 2 m on 26 Dec 2026).
- **Hippo pond:** the zoo's visitor map puts the safari's hippos at the pond the road crosses. Its ground falls 3 m, so it is two level pools with a dam on the north and the road on a causeway; the wall round it is traced by eye from Esri's image.
- **Open roofs:** the aquarium and Antártida are drawn without part of their roof, like a doll's house, so the blue tunnel, the tanks and the penguins' ledge show. Their outlines are OSM's; the pieces inside follow the zoo's photos, but the layout, the sizes and the walls' colours are supposed (no photo of either building from outside was found). `ACU(s, t)` and `ANT(s, t)` turn metres along and across each building into map coordinates. Fish, visitors and the people in the queue are in `-safari.js`.
- **Kangaroos:** in the dirt clearing beside a small round-cornered hut that Esri's image shows at (4327, 6172); that it is theirs is supposed.
- **Manatees:** `MANATIES` places them; the pool is opaque, so `bajoAgua` paints the rest of each body on the surface. Two trees OSM or the canopy put inside the Calzada gate and the cheetahs' pen are taken out (`SOBRAN`) so both can be seen.
- **Monkeyland:** squirrel monkeys, the species in the zoo's Monkeyland photos, on the platforms (`TARIMAS`) and on the grass.
- **Not drawn, for lack of a clear photo or a recent source:** the polar bear. A visitor's figure has no real face or name.
- **Pieces:** `TROZOS`, each with a near and a far version and its own box; one is built per frame. Movements 90–93 (walk, stand, graze, lie) are in the fauna file: phase = 1000 × seed + 10 × reach + stride.
- **Old houses:** `QUITA` in `guadalajara-3d.js` hides 182 baked houses and roofs by the square metre their centre falls in, and `SOBRAN` keeps trees out of ponds, pens and roofs; both go when the city is baked again. Another 32 inside OSM's outline, west and north of what is drawn, stay as they were.
- **Trees:** the canopy map left the safari's belt, the grove north of it and the edge of the lions' pen bare. `BOSQUE` adds 433 trees in patches traced by eye over Esri's image; where each trunk stands in its patch, and its species, are drawn. They keep clear of the map's own trees, paths, pens and animals.
- **Safari floor:** grass with patches of dirt, loose stones and tufts, after the photos of 2021; each patch's place is drawn.
- **Views:** 27, in the «Zoológico» section of «Explorar»: `skyzoo` and those that begin with `zoo` or `safari`.

## Tec de Monterrey (`web/guadalajara-3d-tec.js`, 27 Dec 2026)

The main building (Hábitat), its terrace, the prepa, the Administrativo's front, the plaza, the flag's lawn, the ditch and the car parks' trees. The congress centre and the long buildings stay in `guadalajara-3d-universidades.js`; the car parks are `tec-*` in `estacionamientos.py`. Sources and photo pairs: `hitos/comparaciones.md`.

- From photos (tec.mx, Commons): walls, glass, the prow, the seven steps, the spheres, the signs' words, lamps, parasols. From Esri's aerials: outlines, walkways, lawn, solar panels, stalls and one tree per crown in the south and south-east car parks.
- Invented: the footbridges' rails, the tree species and heights, which windows are lit, the Hábitat's north side, the number of cars and the people. By eye: every height (Hábitat 22 m, its peak 28.4 m, the terrace 1 m); only the flagpole's comes from its shadow.
- OpenStreetMap's canal here (way 555322245) is a grass ditch with no visible water in four aerials (2018–2024). The ground tiles (`calles.py`), the minimap (`juego/mapa.py`) and the «Ríos» layer (`aguas.py`) still paint it blue; `ZANJA` covers it with `__pisos` floors until a bake drops it. The ponds are real.
- The second `campus` list (`tec2`) holds the library, the engineering school (EIAD), the parasol plaza and the classroom spine: four bars (`BARRAS`) joined by three covered plazas (`NUDOS`), on OpenStreetMap's outlines. From photos: the library's south and west, the EIAD's south, east and the west side of its passage, the bars' north side, one covered plaza with its round stair. Invented: the library's east half, the EIAD's north and west, the bars' south side, their 7 m rhythm and 16.4 m height, where the lawn chairs stand. The photo of the covered plaza doesn't say which of the three it is, and neither does the glazed end wall's: every joint and both free ends use the same model.
- The round stair stands under the slab, as in the photo; the round body the aerials show beside each joint is that slab's rounded end (OpenStreetMap ways 1097437986, 1097437988 and 1097437990). Its plain wall is invented, and so are the sizes of the light well and the second opening. Behind the discs, each floor has two straight flights with a landing between them, closed below, as the photo's sloping undersides show; the flights' length is by eye.
- The parasols, terraces, brick strips and dark ponds of the plaza were read off tec.mx's drone photo, whose camera was fitted to the ponds' and the library roof's corners (most within 10 px of 1400); the two kinds of parasol are the photo's. The sports dome beside it (`domo`) comes from four tec.mx photos and OpenStreetMap's outline; its height (8.3 m to 13.2 m) and court lines are by eye. The screen and the café beside the plaza, both in the drone photo, are not drawn.
- `cerca` in a building's entry is the distance, in metres, at which it swaps to its plain version (170 without it, 44 % of that on a phone): 95 m for the plaza, so chairs and tables are gone from the air.
- Glass and signs sit 16–18 cm off the wall: at 5 cm they flickered into it from a low camera.
- Faces that never get the map's sun take `MURO`, the rest `CREMA` (`umbria`), so one wall reads as one colour.

## Traffic (`web/guadalajara-3d-trafico.js` and `-flujo`, `-peatones`, `-senales`, `-cables`, `-carros`)

```sh
zsh experiments/ciudad-3d/trafico_baja.sh      # OpenStreetMap's streets, signals and turn bans, to ~/Movies/agua-gdl/ciudad-3d/osm-trafico
python3 experiments/ciudad-3d/trafico.py       # about 3 minutes; writes web/capas-3d/trafico/, whose format is at the top of the script
node experiments/ciudad-3d/camellones.mjs --escribe --incorpora --angosta .3   # after it: cuts the raised medians off the lanes, in calles.gz. trafico.py calls trazos.mjs (node, and web/ciudad/) to move the avenues onto the painted streets. Twice, as above.
node experiments/ciudad-3d/camellones.mjs --solo 4230,-8130,260 --angosta .3 --escribe   # instead, when only a few streets moved: just the medians within 260 m, kept down to 0.6 m wide
python3 experiments/ciudad-3d/juego/mapa.py   # after it too: the game's street search is read from the traffic tiles; check.sh fails if it's stale
python3 experiments/ciudad-3d/paradas.py ~/Movies/agua-gdl/ciudad-3d/osm-trafico/nodos.json web/capas-3d/trafico/paradas.bin
node experiments/ciudad-3d/trafico_prueba.mjs -4022,452,350 10   # ten minutes of traffic without a browser: overlaps, red lights run, stuck cars; the same --semilla gives the same run
node experiments/ciudad-3d/postes.mjs   # the whole city, about a minute, without a browser: bollards, signs and signals that the page's rule sets on asphalt, in a lane or on a turning path (28 Dec 2026: none in a lane or a turn; --ve lists them, --solo x,y,radius checks one place)
```

- **Real, from OpenStreetMap:** streets, directions, lanes (guessed from the street's class where the count is missing), turn bans, bus stops and 889 of the 1,091 signalled crossings. The rest are ours, where two
  avenues cross. Every stop sign is inferred from which street is bigger, and every signal time is invented.
- **Who goes first:** `flujo.js` holds the rules. A car reserves its path through a junction and doesn't enter unless there is room to leave it. The car that has waited
  longest gets the next turn, except when a walker or a full roundabout is what stops it; otherwise the Minerva locks up.
- **The safety net:** a car stuck for long is taken off, out of view only. Count those (`atorados`) when you change a rule.
- **Any change to a rule** needs the test above at Chapultepec (-2063,485), Unión (-2583,459), the Minerva and the Centro (160,780), with several seeds: one good run proves nothing.

## Mansions of Avenida Vallarta and the Palacio de Gobierno (`web/guadalajara-3d-casonas.js`)

- **What there is:** two mansions with their gardens on the avenue's north side (views `casonas` and `francesa`) and the palace on the Plaza de Armas (view `palacio`). **Measured on photos:** the palace's front, on two Commons photos over OpenStreetMap's outline; its back wall on Maestranza, by solving the cameras of five KartaView street frames (sequence 1222693, 2 June 2018; reference only, none published) against the outline's 72.2 m, good to about half a metre: `TRAS`, `PUERTA` and `OVALO` in `centro_palacio.py`, and the `kv…` views draw it from those cameras. Four of its northern balconies are out of every frame and assumed. **Modelled after photos, not measured:** the red mansion's carved door (Casa Zuno). **Drawn, and the page says so:** both mansions, their gardens and where they stand, the palace's Morelos and Pedro Moreno sides, patios and roof, and everybody in them.
- **Models:** `hitos/casona_neocolonial.py`, `casona_francesa.py` and `centro_palacio.py`, built with `casona_kit.py` (materials and pieces), `casona_jardin.py`, `casona_herreria.py` (ironwork and tiles as distance to the edge) and `casona_papel.py` (cut-out leaves). `casona_lugares.py` says where each one stands and which buildings and trees make way.
- **Blender only gives the light.** The file holds a colour, a pattern and a window number for each point, and the page draws the stone, tiles, wood, ironwork and lit rooms in its shader, so they stay sharp at arm's length. One grey image holds the four baked lights: sky, sun's shade, bounce and lamps.
  ```sh
  blender -b --factory-startup -t 4 -P experiments/ciudad-3d/hitos/casona_hornea.py -- francesa --vista frente  # a test picture; the file's first lines list the other options
  blender -b --factory-startup -t 4 -P experiments/ciudad-3d/hitos/casona_hornea.py -- francesa --cpu           # bakes and writes NAME.gz and NAME.webp in web/capas-3d/
  python3 experiments/ciudad-3d/hitos/casona_luz.py francesa 46                                                 # encodes the light again at another quality, in a second
  python3 experiments/ciudad-3d/hitos/casona_dobles.py                                                          # faces on top of each other: they bake black
  ```
  When a published file changes, raise `VER` (mansions) or the palace's `ver` in the same commit: `/capas-3d/*` is cached for a day. Bake from a copy of `hitos/` if anything else may touch the working tree meanwhile: Blender reads the scripts when its turn comes.
- **Three levels in one file:** whole; without level 3 when a pixel covers more than 0.14 m; and only level 1 beyond 0.5 m (0.28 m for the palace). `C.segun` brings the changes closer on slower devices once the quality levels exist. Triangles, near and far: red mansion 74,681 and 18,987, French 84,045 and 23,157 (their far shapes still weigh too much), palace 49,606 and 4,506. The mansions load within 1,500 m and are let go beyond 2,600; the palace, 900 and 1,700.
- **What the page gets from them:** plots in `C.libres`, walls and fences in `C.solidos` (gates closed), lamps in `C.luces`, garden trees in `C.siembran`, people through `C.personasPide` or, without that module, `V.extras`.
- **Cost** (24 Dec 2026, middle frame, with and without, two rounds, desktop at density 2): red mansion +1.0 and +1.2 ms, French +1.0 and +0.9, palace +0.7 in the only round that counts (the first one caught the page still loading). On a phone's screen, no difference beyond the noise.

## The eleven monuments (`hitos/`)

Catedral, Templo Expiatorio, Basílica de Zapopan, Puente Matute Remus, Hospicio Cabañas, Teatro Degollado, Arcos Vallarta, La Minerva, Estadio
Akron, Estadio Jalisco and Arcos de Zapopan. Each is a Python module that models it in code inside Blender 5.3 (run headless), out of measured plans and photos looked at
side by side; no photo is pasted on anything. `comparaciones.md` keeps the written rounds: what was wrong beside which photo, and what changed.

```sh
b() { blender -b --factory-startup -P experiments/ciudad-3d/hitos/$1.py -- "${@:2}"; }
b hornear catedral --vista X                    # draws a view of its VISTAS, to put beside a photo (options at the top of the file)
b hornear catedral --res 2048 --muestras 96     # bakes light and colour: about a minute on this Mac
b parche centro --res 4096 --muestras 40        # the painted ground round it
b publica catedral centro                       # writes web/hitos/ (31 MB in all) and hitos.json; without names, everything
```

Drafts, reference photos and uncompressed textures stay in `~/Movies/agua-gdl/ciudad-3d/`, never in the repo.

**Andador Independencia, in Tlaquepaque** (`andador.py`, 24 Dec 2026), goes through the same steps but is a street: eleven façades in one model with one atlas, so it counts as a
single monument in memory. What moves or repeats is in `web/guadalajara-3d-tlaquepaque.js`: the 210 umbrellas, the bulbs, the paving, the walkers, the trees and what stops a car.
The umbrellas' shade is baked on the walls, so both files must place them alike: `node experiments/ciudad-3d/hitos/andador_prueba.mjs` compares the two lists and
fails if one moved. The leaves of its pots, ball trees and climbers are the page's own shrubs, because baked leaves came out as big folded paper: `matas.py andador` prints their list (`MATAS`)
and the model keeps only their dark insides. The five generic blocks it replaces are in `QUITA`, for the next bake of the city; until then the viewer hides them by their centre (`QUITA` in `web/guadalajara-3d.js`).

**El Parián, in Tlaquepaque** (`parian.py`, 24 Dec 2026): the arcades, the patio and its kiosk are one monument. The front was measured on a photo of 23 December 2013 and the plan on the satellite
picture; the colours are those of a video of September 2026. The ground climbs 1.3 m from one corner to the other and the page seats a monument at a single height, so the model follows
the slope at floor level and straightens out below the cornices. The patio's floor belongs to the model, so its evening light is baked: `C.luces` lights the page's own floors, its people and its trees, not a monument.
The paving to the kerb, the trees, the strings of bulbs, the people and what stops a car are in `web/guadalajara-3d-tlaquepaque.js`; `comensales.py parian` prints who sits on which baked chair, so
run it again and paste its list if a table moves. On the roof (`azotea`), the sheet roofs, skylights, tanks and the tiled one stand where the satellite picture shows them; the rest is drawn.
`h.repite` bakes the middle copy and lends its light to the others, so nothing may hang over that one: an awning there left a black line on every arch of the north side (`TOLDOS`). The generic building and the city's trees up to the kerb are in `QUITA`, for the next bake of the city; until then `SOBRAN` in `web/guadalajara-3d.js` hides them.

| File | Does |
|---|---|
| `sitios.py` | where each monument stands, the painted patches of ground, the generic buildings that go and how much the terrain sinks or rises (`DESNIVELES`: a sunk pitch, a sunk plaza) |
| `kit.py` | the pieces: walls with openings, mouldings, lathes, columns, balustrades, trees, lamps; it also packs the faces in an atlas |
| `materiales.py` | the materials, drawn with nodes |
| `estudio.py` | the scene and the light, shared by the next two |
| `hornear.py`, `parche.py`, `publica.py` | bake a monument, bake a patch of ground, and turn both into what the page loads |
| `papel.py` | after `hornear.py`, for a monument with near-black shade: brings it closer to the map's paper shade without flattening it, and darkens by day what the monument's `hondo(P)` marks, such as an arcade (Tonalá's town hall, 24 Dec 2026). Then `hornear.py -- NAME --res … --solo-malla`, or the far version keeps the old shade, and `publica.py` |
| `aprieta.py` | `publica.py`'s last step: `web/hitos/lejos.gz` with 128 colours a monument and its faces reordered, same format (427 to 279 KB on 24 Dec 2026). Run it alone after a merge that brings an older `lejos.gz` |
| `noche.py` | cleans the speckle off a monument's baked night, once, between `hornear.py` and `publica.py` (`b noche andador`); a module's `APAGA` dims the pale pieces that would shine like gold |
| `calados.py` | gothic tracery, painted |
| `relieve.py`, `fronton_d.py`, `friso_d.py` | low reliefs modelled by hand as height fields: the Degollado's pediment and the bronze frieze behind it |
| `escultura.py`, `minerva_figura.py` | the Minerva's figure, sculpted with signed distances and turned into a mesh by OpenVDB |
| `teselas.py` | reads the baked city near a patch, for its shadows. So a patch is baked after the city |
| `osm-suelo.json`, `plantas.json` | streets, gardens and plazas from OpenStreetMap; the monuments' outlines from Overture (both ODbL) |

**What a module may define:** `materiales(m)`, `modela(h)`, `suelo(s)` and `vecinos(v)` (what surrounds it while baking), `LUCES` (night lamps:
place, target, colour, power, cone), `RELLENO` (soft daylight where the bake is too dark), `VISTAS` (cameras; the ones solved from photos carry the photo's name),
`lejos(h)` (a simpler shape for the far version), `ESCALA` (centimetres per unit; 2 when the model is longer than 320 m), `CUADRO` (metres per square of the
far version), `suelo_NAME(e)` (what OpenStreetMap lacks in the patch NAME) and `desnivel(dx, dy)`. Each module turns itself, so its axes are the map's and the sun hits where it should.

**What bites:**
- Stone courses, bricks and tiles aren't in the atlas: the viewer draws them live, from at most 12 patterns per monument. `hornear.py` prints them at the end.
- Every contour goes counterclockwise seen from outside. A reversed face looks fine in Blender's renders and bakes black.
- Copies made by `repite` share the light baked on the piece in the middle of the list: that one must be clean and exposed.
- Two pieces in the same plane stain each other: put one 3 cm in front. A gap at the back or under a slab shows the terrain through it.
- Material names are shared by all modules when a patch is baked, and the first one defined wins: each module ends its own in a suffix (`_e` the Expiatorio, `_b` the Basílica…).
- Cycles' light tree leaves white specks with lamps that don't fade with distance (`cuenco`), so `hornear.py` turns it off for those.
- In the mesh, the pattern column also carries special numbers: 200 to 203 cables, 240 leaves, 241 and 242 the fountain's mist.
- After changing `PARCHES`, `DESNIVELES` or `QUITA`, bake the city, then that patch.
- Judge it in the page, not only in Blender: near, from inside, by night and at phone size.

**Limits:** heights come from photos with solved cameras and from published figures, so they can be a few metres off; sculptures, signs and ornaments are simplified;
the statues' faces aren't portraits. The plazas' kiosks, lamps and benches are only the ones the photos showed.

## El cajón «Explorar»

`web/guadalajara-3d-explorar.js` acomoda los botones que ya están en la página: portada de temas con foto, un tema por zonas, buscador sin acentos (por nombre, tema, zona y los otros nombres de `ALIAS`) y «Cerca de lo que ves», los tres lugares más próximos a donde se mira. No copia botones: `data-vista` sale una sola vez por lugar, y las pruebas los cuentan todos aunque estén escondidos.

Un lugar nuevo es una línea `<button type="button" data-vista="…" aria-pressed="false">Nombre</button>` en su `<section>` (el tema) y su `<h4>` (la zona) de `web/guadalajara-3d.html`. Si queda fuera de los temas, sale en «Otros». La portada de cada tema es `data-foto`. La zona se tomó del municipio de la colonia que contiene el punto (las colonias de SIAPA, 25 dic 2026), no a ojo: el centro de la glorieta Chapalita, por ejemplo, cae en Zapopan. «Centro y sus barrios» son los lugares de Guadalajara a menos de kilómetro y medio de la Catedral.

## Hotel Riu: the base (`web/guadalajara-3d-hotelriu.js`, 27 Dec 2026)

- **The entrance faces the bridge** (south-west face, towards Lázaro Cárdenas). Three KartaView photos from 2018 (1179129/307, 1259697/546, 1183705/1168) laid over the plan prove it: sign, canopy and doors fall left of the south corner, the palms right of it. In Esri's aerial the canopy lies outside the middle of that face.
- **Which photo each part follows.** Panels, upper windows, projecting blocks, doors: Commons, *Hotel riu plaza guad.jpg* (2011). Canopy, planter, flame trees, cars by the corner: KartaView 2018. Tall palms, and that the front was still the same in December 2024: Commons, Luisalvaz 01 and 03, where the doors are hidden. Plain ends, tall grasses, cycads and two slim palms on the roundabout side: Commons, 2023.
- **Measured by eye** from those photos' perspective and OpenStreetMap's outline: the face is 60 m long, each block 11 m, and the canopy reaches out 14 m.
- **Assumed or invented.** The Calle La Villita side repeats the avenue's (only its corner was seen). So are that side's lawn and trees, the cars, the people and the exact place of plants, bollards, lamp posts and trees. No signs are drawn. The tower did not change.
- **Shared files.** The avenue's palms are their own species, `washingtonia_tupida` (index 14 in `guadalajara-3d-arboles.js`: full crown, dry skirt a third as long); every other palm keeps the old model. Its rows make the tree sheet 4,608 px, so a device whose limit is from 4,352 to 4,607 px now gets the smaller sheet (96 px a cell, not 128); one limited to 4,096 already did. The forecourt is paving 36 (grey concrete) in `guadalajara-3d-pisos.js`. `C.libres` clears the house gardens the city had drawn at the hotel's foot on Calle La Villita.
