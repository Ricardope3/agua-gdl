# Mapas en capas y en relieve (8 Dec 2026, not deployed)

Two prototypes Ricardo asked for after map posts on X (Qgis2threejs, a Hong Kong «deconstructed» map from
everycitymap.com, OSM building mapping). Both draw only layers the site already serves; nothing here is in `web/`.

- `despiece.html`: the metro area as six sheets: relieve, curvas cada 100 m, ríos (INEGI, as /capas), zonas del
  tandeo (SIAPA's map), cisternas (`web/cisternas.json`) and official «falta de agua» reports per 1,000 inhabitants
  (`web/datos/cruces.json`, the numbers behind /cruces: Guadalajara 15 Oct–19 Nov, Zapopan 15 Oct–4 Nov 2026,
  colonias of 500 inhabitants or more). CSS 3D, the method everycitymap.com uses (what we saw in its page's DOM in the
  browser on 8 Dec: a 2,200 px perspective stage, a `preserve-3d` world turned by a matrix3d, six plates holding
  1,200 × 900 PNG snapshots, one per layer). Arrangements: Junta,
  Pila, Cascada, Las 6 (a flat grid); plate shapes Placa, Orgánica (faded edges), Círculo; drag to orbit, Girar.
  «Animación» loops junta → pila → cascada → las 6 → pila, about 17 s.
- `relieve-3d.html`: the same frame as a WebGL slab (no library), the terrain from INEGI's CEM 3.0 with earth walls
  like Qgis2threejs, colour relief × hillshade on top and switchable layers: zonas, reportes, ríos, curvas.
  Relief exaggeration ×1–×8 (×4 by default). Drag to orbit, wheel or pinch to zoom, arrow keys.
- `comun.js`: loads the layers and paints each onto a canvas in Web Mercator over `VIEW` (−103.53, 20.50,
  −103.14, 20.80: SIAPA's zoned colonias with a margin). The relief image is /capas's `relieve.jpg`, placed by its
  own corners.
- `datos/`: `alturas.bin` (Int16, 512 × 421 cells of 84.8 Web Mercator metres, about 79.3 m on the ground; 922–2,267 m), `color.jpg`, `sombra.jpg`. `prep.sh`
  rebuilds them from INEGI's download (117 MB, not kept; the URL is in the script) with `rampa.txt`, /capas's
  colour ramp; it reproduced `alturas.bin` byte for byte on 8 Dec (`cmp`).

## Run

```sh
python3 -m http.server 7200 --bind 127.0.0.1   # from the repo root (.claude/launch.json «experiments»)
```

Then `/experiments/mapas/despiece.html` and `/experiments/mapas/relieve-3d.html`. Parameters: `?formato=vertical`
(a 1080 × 1920 frame with no controls, for recording), `?modo=pila|cascada|mesa|junta`, `?forma=organica|circulo`,
`?quieto` (jump to the arrangement, for stills), and on the 3D page `?capa=reportes`.

## Not done

- No video rendered yet; the vertical frames are ready for the panel film's recorder.
- The reports layer leaves out what /cruces leaves out: reports whose colonia isn't on SIAPA's map and Zapopan's
  1 Nov load (`sin_unir`, `carga`; the sources line prints the counts), and colonias under 500 inhabitants.
- The cisternas layer draws `puntos` and the colonias of `colonias`; `sin_coordenadas` and `sin_ubicar` aren't drawn.
- Copy and sources lines not reviewed by Ricardo. They describe the reports as what the two governments
  registered, per 1,000 inhabitants, never as days without water, and claim nothing about altitude causing them.
- The 3D page's texture is 2,048 px over 40 km: street-level zoom is soft.
- OSM water facilities (idea 3) not checked: Overpass was at capacity on 8 Dec.
