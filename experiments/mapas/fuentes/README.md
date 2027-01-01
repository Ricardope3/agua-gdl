# ¿De dónde viene el agua de Guadalajara? (23 dic 2026, not deployed)

A watercolour still: each source is a colour and its stripe is as wide as its share. Modelled on Brian Busch's map of the
upper Colorado (https://x.com/brianjbusch/status/2135530256866082900), sent by Ricardo.

`sh baja.sh CARPETA` once (terrain and lake, about 10 MB), then `sh rinde.sh CARPETA` paints `fondo.png` (`mancha.py`) and shoots
`cartel.html` into `CARPETA/fuentes.png`, 2160 × 2700, in about 20 s; `SOLO_CARTEL=1` redoes only the lettering. Also reads the city
and the Calderón dam from `~/Movies/agua-gdl/mapa-pintado`. Needs numpy, scipy and Chrome.

- **Shares:** El Informador, 7 Oct 2026, Juan Pablo Macías's estimates with SIAPA data: aqueduct 44 % (5.32 m³/s), old system
  19 % (2.36), wells 19 % (2.36), Calderón 17 % (2), springs 1 %.
- **They differ from other counts.** McCulligh (2024), 2017–2022: 6.3 Chapala, 2.8 wells and springs, 1.1 Calderón. The state's
  aqueduct study (`an-0007b`, SIAPA data), 2025: Chapala 6.65, against 7.68 here, and Calderón 1.90.
- **The old system came back in part:** 680 l/s about 10 Nov and 680 more on 17 Nov (La Crónica, 17 Nov 2026, the governor).
- **Computed:** basins and streams, from the terrain in 143 m cells (flow always downhill to the lake or the edge); a stream shows from
  3.2 km² of drainage. They are not a hydrological survey. The wells' stains are surface drainage, not the aquifer. Lerma's and
  the northern basins go on past the frame and fade into the paper.
- **Drawn:** smoothed routes; Calderón's line only joins the dam to the city; the aqueduct follows the new project's points, which
  share the old one's right of way; the wells' stripe starts at Tesistán though Toluquilla feeds it too (nobody publishes the
  split); the springs' start has no known place; the long bend only leads to the key.
- **Rejected («looks ugly»), 23 Dec:** embossed grey relief with flat stripes; then separate stains with a street grid, no streams and
  the bundle hooked around the city.
