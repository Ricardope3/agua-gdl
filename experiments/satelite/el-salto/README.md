# El Salto from space (8 Dec 2026, not checked for publication)

A test of what Sentinel-2 can add to the places Un Salto de Vida works on: the sludge from the 2026 Las Pintas
desilting, the shore of the Presa de las Pintas, the Represa El Ahogado and the Los Laureles landfill. Nothing here
is checked for publication or belongs in `web/`. Every number below comes from the scripts and CSVs in this folder;
what a news source says stays that source's claim.

The short answer: the images see hectares, not truckloads. They confirm where land changed between 2017 and 2026,
and they can test claims at the scale of hectares; here none was confirmed or ruled out. They can't find sludge
piled in streets or on bare lots, and they can't see anything before 2017.

## Files and commands

Run from the repo root. Everything reads Sentinel-2 L2A windows from Element 84's Earth Search (no login) and caches
them in `cache/` (about 1 GB; gitignored, like `img/`). The scene list is `../las-pintas/cache/escenas-historia.json`,
written by `../las-pintas/historia.py` (same tile, 13QFC).

| Command | Writes | What |
|---|---|---|
| `python3 -I experiments/satelite/el-salto/cambios.py` | `anual.csv`, `perdido.csv`, `img/<area>/` | Rainy-season composites per year, 2017–2026, for three windows |
| `cambios.py --lodos` | `lodos.csv`, `lodos-lugares.csv`, `img/lodos/` | NDVI drop after the desilting began, near each named place |
| `revisar.py --manchas` | `lodos-manchas.csv` | The ten largest NDVI-drop clusters, season by season |
| `revisar.py --brillo` | `brillo.csv` | Bare ground that darkened or brightened (sludge wouldn't change NDVI) |
| `revisar.py --orilla` | `orilla.csv` | Fill within 300 m of Las Pintas' outline, rainy-season baseline |
| `revisar.py --secas` | `orilla-secas.csv` | The same ring with January–March baselines from 2017, and the north-bank patch |

`ahogado.geojson` and `laureles.geojson` are OSM outlines (relation 2127368 «Represa El Ahogado», way 837973354
«Relleno Sanitario Los Laureles»), read 8 Dec 2026. Las Pintas uses `../las-pintas/presa.geojson` (way 29558457).

## Method

- **Windows** (UTM 13N, 10 m pixels): El Ahogado and its wetland, 2,922 ha; Los Laureles, 794 ha; «lodos», from the
  Presa de las Pintas south to Santa Cruz del Valle, 3,571 ha.
- **Rainy-season composites.** For each year, the clear dates from 15 Aug to 30 Nov: SCL flags under 20% of the
  window (flagged pixels masked one by one) and the window's median blue reflectance at most 0.13 (haze). Each
  year had 7 to 14 dates (`anual.csv`). Per pixel:
  - «agua»: water (band 11 below 0.10, and not plants) on at least half the dates;
  - «verde»: NDVI above 0.5 on any date;
  - «sin verde»: NDVI never above 0.3 and water on under 20% of the dates;
  - the rest, «mezcla».
  Land that isn't paved, built on or filled turns green in the rains, so «sin verde» in the rainy season is a
  fair stand-in for built or bare ground.
- **«Perdido»:** water or green in both 2017 and 2018, «sin verde» in both 2025 and 2026. Requiring two years at
  each end keeps out one dry year or one fallow field. «Ganado» is the reverse.
- **The sludge lots.** Per pixel, the highest NDVI from 1 Sep to 20 Oct against 1 Nov to 8 Dec, in 2025 and 2026.
  A pixel is flagged when it fell more than 0.3 in 2026 and not more than 0.15 in 2025. In 2026 the first span has
  only two clear dates, 3 Sep and 8 Oct, so a drop between them, before the works began, is counted too. «Within
  500 m» of a place means the 1 km square centred on it.
- **One parcel over time** (`revisar.py --serie LAT LON`): the flagged cluster within 100 m of the point, else a
  5×5 block, with its median NDVI and colour on every date with clear pixels.
- **Brightness** (`--brillo`): pixels bare in both windows of both years (NDVI under 0.3, water under 20% of
  dates), with the «after» window cut to 1–27 Nov so both years cover the same days. Each year's median change is
  removed; a 2026 change counts when it falls outside 2025's 1st–99th percentile.
- **Las Pintas' shore** (`--secas`): medir.py's window and outline; January–March composites of dates with under 5%
  of the dam flagged and no haze (2017: 3 Jan to 22 Feb, five dates; 2021: 15; 2025: 17; 2026: 15). «Lost»: water
  on half the dates or median NDVI above 0.4 in 2017, median NDVI under 0.25 and water under 10% in 2021, 2025 and
  2026.

## Findings

### The sludge from the Las Pintas desilting

**What the sources say.**
- Milenio, 22 Oct 2026: the works in the canal began «Este miércoles» (21 Oct), with the material to go to
  «sitios autorizados en los municipios de Tonalá y Tlajomulco»
  ([Milenio](https://www.milenio.com/comunidad/canal-las-pintas-entra-en-proceso-de-saneamiento-ante-contaminacion)).
- ZonaDocs, 28 Oct, on Un Salto de Vida's statement: the colectivo says the sludge is being deposited in colonias of
  El Salto, Tlaquepaque and Tlajomulco and given to brickworks, and that the state government announced a site
  «a 11 kilómetros de la presa» without naming it
  ([ZonaDocs](https://www.zonadocs.mx/lodos-contaminados-de-las-pintas-terminan-en-colonias-de-el-salto-tlaquepaque-y-tlajomulco-denuncia-un-salto-de-vida/)).
- Milenio, 28 Oct: a dump of sediment «en un predio privado rodeado de ladrilleras sobre una calle de nombre
  Prisciliano Sánchez», in Santa Cruz del Valle, Tlajomulco
  ([Milenio](https://www.milenio.com/comunidad/hay-tiraderos-clandestinos-de-sedimentos-en-la-presa-de-las-pintas)).
- El Informador, 31 Oct: piles of sludge in a lot in «la colonia Insurgentes, en los límites de Tlaquepaque y El
  Salto»; the CEA admitted the sludge ended up on land that wasn't authorised and said the carriers chose the place.
  By 25 Oct, «más de cinco mil metros cúbicos extraídos»
  ([El Informador](https://www.informador.mx/jalisco/la-cea-corregira-destino-de-lodo-de-la-presa-las-pintas-20261031-0027.html)).
- La Silla Rota, 4 Nov: neighbours and colectivos reported sludge left in the streets of colonias such as La
  Huizachera, and in lots
  ([La Silla Rota](https://lasillarota.com/estados/2026/11/4/colonias-de-guadalajara-denuncian-hasta-32-dias-sin-suministro-de-agua-536015.html)).
- Meganoticias' report was not checked (the page refused the request). OCSAJ republishes a post tagged
  «Meganoticias» on El Ahogado (below); whether it is the same report isn't known.

**What the images show.**
- 44.7 ha of the window lost green between September–mid-October and November–December 2026 but not in 2025, in
  812 clusters; some of it, like Santa Cruz del Valle below, before the works began. The largest cluster is 1.55 ha;
  the ten largest hold 23% (`revisar.py --manchas`).
- Nine of the ten largest behave like fields (`lodos-manchas.csv`): bare in spring (median NDVI 0.15–0.26 in
  March–May 2026), green in the rains (0.68–0.89 from July to 5 Sep), lower or level after the rains in 2025 too. In
  November–December 2026 all nine were lower than a year earlier (0.14–0.39 against 0.37–0.63). An earlier
  harvest or dry spell reads the same as a lot being covered.
- The tenth (0.66 ha at 20.57891, −103.32956) is inside the dam's outline, in the west lobe: plants that had
  regrown by 8 Oct were gone in November. That is the dam's own desilting, not a lot.
- The 0.82 ha cluster at 20.58429, −103.32141 is inside OSM's wetland «La Ladrillera» (way 154913544, 9.3 ha), whose
  nearest corner is about 16 m from the dam's outline at its north-east tip (see the shore, below).
- **Prisciliano Sánchez.** A 1.08 ha cluster at 20.54813, −103.3206, about 270 m south of the OSM point used for the
  street (`revisar.py --serie 20.54813 -103.3206`). NDVI 0.92 on 3 Sep, 0.40 on 8 Oct, 0.41 on 23 Oct, 0.22 on
  2 Nov, 0.16–0.19 from 7 to 17 Nov, 0.26–0.27 in December. Most of the drop came before 8 Oct, ahead of the works;
  a second fall, 23 Oct–2 Nov, falls inside the reported dumping. On 7 Dec red was above green and green above blue
  (0.125, 0.103, 0.083), as on its bare spring dates. A year earlier the same pixels went from 0.74 (2 Nov 2025) to
  0.53 (27 Nov) and 0.37–0.50 in December, and they were bare from February to May 2026 (0.20–0.33). Harvest
  stubble looks like this; so could dried sludge. Only someone who knows the predio, or a sharper image, can say
  which.
- **Santa Cruz del Valle.** The 0.4 ha flagged cluster at 20.5443, −103.33494: NDVI 0.76 on 3 Sep, 0.16 on 8 Oct,
  0.12–0.16 after; in the same months of 2025 it stayed between 0.42 and 0.72. The drop came before 8 Oct, ahead of
  the reported start of the works (20 or 21 Oct), so the images don't tie it to the sludge. Since 8 Oct it has also
  been brighter (red 0.144–0.217) than when it was bare in March–May (0.111–0.155); dry stubble or a fresh cover
  could both do that.
- **Near each named place**, flagged hectares within 500 m (`lodos-lugares.csv`): Prisciliano Sánchez 3.1, the
  «Quintas del Valle» stop 1.9, Santa Cruz del Valle 1.0, La Huizachera 0.1, Calle Insurgentes in Las Pintitas 0.2.
  - La Huizachera is dense housing: sludge in its streets is far below what a 10 m pixel shows.
  - Nominatim found no «colonia Insurgentes» (three searches on 8 Dec: «Insurgentes, El Salto», «Insurgentes, San
    Pedro Tlaquepaque», «colonia Insurgentes, Jalisco»). The point used is Calle Insurgentes in Las Pintas, Las
    Pintitas, El Salto (way 155044870, 20.55839, −103.30846), about 3 km from the dam; the other hits are 7 km or
    more away. It is a guess at the place, not the place. The lot El Informador describes stays unlocated.
- **Brightness** (`revisar.py --brillo`, `brillo.csv`): this doesn't work here. Bare ground darkened more in 2026
  than in 2025 overall (median −0.026 against −0.015). Of what's left once that's removed, the biggest «darker»
  patches are white warehouse roofs (brightness 0.44–0.68 before). The «brighter» ones are dark bare ground that
  turned paler, most of them at the south end of the window among the fields (not looked at one by one).
  Near Calle Insurgentes, 1.54 ha darkened, scattered over roofs in a built-up block.

**Verdict.** The images neither confirm nor rule out the dumping: what was reported (truckloads in streets, piles on
lots, deliveries to brickworks) is smaller than or unlike what they measure. Two leads are worth a visit or a sharper
image: the Prisciliano Sánchez parcel and the La Ladrillera wetland.

### Las Pintas' shore

**The CEDHJ's finding.** Recommendation 10/2026, section 5.1, «Invasiones al vaso regulador de la presa La Pintas»
(PDF pages 113–121): a socio-environmental study compared Google Earth's historical images, georeferenced and
vectorised in QGIS. It dates «los primeros indicios de incursión en la zona norte» to June 2017, with «remoción de
vegetación y delimitaciones precarias»; by 2021 those settlements «se consolidaron con estructuras permanentes» and
«se detectó una nueva zona de invasión en el sector noroeste» (p. 117). Its image series starts in «Abril 2006», and
it labels June 2017 «Primera Invasión» (p. 118). Its map, «Enero 2025 (Situación Actual) Invasión total de 0.795 ha
aproximadas.», marks two polygons on the north shore, one by the canal inlet (p. 119); p. 120 repeats «0.795
hectáreas invadidas»
([CEDHJ](https://cedhj.org.mx/assets_web/doc/recomendaciones/emitidas/2026/20260430150739/recomendacion_1777583259457.pdf)).
Quotes checked against the page images of PDF pages 113 and 117–120 on 8 Dec.

**What the images show.**
- Inside OSM's outline (34.8 ha), nothing was lost: 0.0 ha with either baseline (`--orilla`, `--secas`).
- In the ring 300 m around it (87.1 ha), the rainy-season test finds one cluster of 0.2 ha or more: 0.29 ha at
  20.58012, −103.32141, east of the dam, never water in 2017–18 (`orilla.csv`).
- The January–March test from 2017 finds 2.15 ha (`orilla-secas.csv`). The two largest pieces are north-east of the
  dam: 0.99 ha at 20.58449, −103.32323 (121 m from the outline) and 0.69 ha at 20.58373, −103.32121, inside La
  Ladrillera, with 0.16 ha more of the wetland beside it. These were water or green in early 2017 and bare in the
  dry seasons since 2021. The part of the wetland the sludge test flagged (0.82 ha) still turned green in the rains
  (median NDVI 0.78 from July to 5 Sep 2026), so it reads as drying out, not built over, as far as 10 m shows.
  Whether the 0.69 and 0.99 ha pieces green in the rains wasn't checked.
- **The north-bank patch beside the canal inlet** (20 pixels around 20.5808, −103.3286, seven of them inside the
  outline), where the CEDHJ's western polygon sits:
  - from 3 Jan to 22 Feb 2017 it reads like the bare bank around it (red/green ratio 1.14–1.20, NDVI 0.21–0.29);
  - on 13 May 2017 it turns darker and redder (ratio 1.54, NDVI 0.10), and stays so on 2 and 22 Jun, 29 Nov 2017
    and 9 Mar 2018 (1.39–1.60);
  - by 19 Mar 2019 it reads like its surroundings again (1.22), and by 3 Mar 2021 it is greener (NDVI 0.47);
  - at most one of its 20 pixels read as water on any of these dates.
  Freshly moved earth fits a change like this, and so do other things. The change shows on 13 May 2017; the
  CEDHJ's first image showing the invasion is labelled «Junio 2017 (Primera Invasión)».
- At 10 m, the strip outside the outline's north shore looks built or bare on every clear date from January 2017.
  OSM's outline seems to follow the shore as it was after the fill (not checked against OSM's history), so the
  CEDHJ's 0.795 ha sit mostly at or just outside the line we measure.

**Verdict.** Sentinel-2 doesn't contradict the CEDHJ, and it can't confirm 0.795 ha either: the fill sits on the
edge, at the scale of a few pixels, and began in the archive's first months. The colour change on the north bank in
May 2017 is the one trace it shows. Google Earth's dated images, which the CEDHJ used, are the better tool here.

### Represa El Ahogado

- OSM's outline covers 555.2 ha. In the 2,922 ha window, 128.3 ha went from water or green (2017 and 2018) to
  without green (2025 and 2026); only 2.7 ha of it is inside the outline (`perdido.csv`).
- The losses sit at the edges (`img/ahogado/perdido.png`): a large block at the north-east corner among industrial
  buildings, a strip along the road on the east side, and new buildings, many with large grey roofs, across the
  south and west. The wetland's centre barely changed. 4.2 ha went the other way.
- «Sin verde» in the window was 398.7 ha in 2017 (with 58.8 ha without data) and 458.6 ha in 2018, and
  649.9–754.1 ha in 2024–2026 (`anual.csv`). Rain changes from year to year, so only the two-year test above is a
  loss.
- Open water in the window peaked at 47.4 ha (2021) across the ten rainy seasons; most of the represa reads as
  plants.
- **A figure OCSAJ publishes.** OCSAJ's post of 30 Jun 2026 (tagged «Meganoticias», bylined 29 Jun) says that of
  the 847.1 ha of the represa's federal zone, «200 ya han sido rellenadas y otras 350 presentan invasión parcial»
  ([OCSAJ](https://ocsaj.org/2026/06/30/invasiones-carcomen-a-las-presas-de-las-pintas-y-el-ahogado/)). It comes
  right after a sentence on what «colectivos ambientales» documented before state authorities in July 2025, but the
  page doesn't say who measured it, and it doesn't name Un Salto de Vida. The 350 ha are partial invasion, not
  fill. This can't be tested here: the federal zone isn't in OSM, and fill before 2017 isn't in Sentinel-2. What
  the images say is that 128.3 ha of the window changed since 2017–18. Landsat (from 1984, 30 m) could test the
  older fill.

### Los Laureles landfill

- OSM's outline covers 87.7 ha. 1.5 ha lost green (0.1 inside the outline); 8.6 ha gained it, 8.0 of them inside,
  where the landfill's middle is greener in 2025–26 than in 2017–18 (`perdido.csv`, `img/laureles/perdido.png`).
  The images can't say what grew.
- Methane over landfills is a different instrument: `../METODOS.md`, section 6.

## What this can't do

- See anything smaller than about half a hectare reliably, or anything in streets.
- Tell sludge from soil on bare ground, or a covered lot from a harvested field, in one season.
- See before 2017 (the scene list here starts on 3 Jan 2017).
- Name who did anything. A change in the images is never evidence of intent or of who is responsible.

## Questions for Un Salto de Vida

1. Is the parcel at 20.54813, −103.3206 (about 270 m south of Prisciliano Sánchez) the predio in Milenio's report?
2. Where exactly is the lot in «colonia Insurgentes» El Informador describes? A pin or a photo with a landmark is
   enough.
3. On which days did the trucks unload at each place? Dates let us pick the right images.
4. Which brickworks received material, roughly where?
5. Do they know who measured the 200 ha filled and 350 ha partly invaded in El Ahogado's federal zone (OCSAJ,
   June 2026), and is there a map behind them?
6. Do they know La Ladrillera, the wetland north-east of Las Pintas, and whether it is being filled or drained?

## Next

- Commercial or aerial images at under 1 m for the dates in question 3: Planet, Maxar, or Google Earth's dated
  imagery, which the CEDHJ used. A drone flight over the Prisciliano Sánchez parcel would settle it in an afternoon.
- Landsat 5, 7 and 8 from 1984 for El Ahogado's federal zone and Las Pintas' shore before 2017.
- Sentinel-1 radar for the 2026 desilting itself is in `../las-pintas/radar.py`; searched on 8 Dec up to that day,
  its catalogue had no pass over the dam after 10 Oct 2026.

## Credits

Contains modified Copernicus Sentinel data [2017–2026]. Outlines and places © OpenStreetMap contributors, ODbL.
