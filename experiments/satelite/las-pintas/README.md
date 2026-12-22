# Las Pintas from space: a Sentinel-2 test (8 Dec 2026, not deployed)

Free Sentinel-2 images of the Presa de las Pintas (El Salto), from 1 Oct 2025 to 8 Dec 2026, measured inside
OpenStreetMap's outline of the dam: how much of it is open water, how much plants or algae, and how much neither.
It began with Ricardo's question of whether the GeoAI posts on X could serve Agua GDL; Las Pintas because the
government ties the cuts to cleaning it: ending the tandeos «dependerá de los resultados de las obras» (Crónica,
`web/noticias.html` l. 671 at `2494b02e`), and the CEA says what could end in the second half of December is the
saneamiento of Las Pintas, not the tandeo (l. 759).

Rerun on 21 Dec 2026: two more dates in `medidas.csv` (12 Dec measured, 17 Dec cloudy), 108 dates and 63 measured; `radar.py`
fixed (it dropped 70 passes of 2026), 672 passes to 21 Dec. The
text and counts below are those of 8 Dec.

Nothing here is published, and nothing is a claim until `verificador` and Ricardo have seen it.

## Files

| File | What |
|---|---|
| `medir.py` | The whole pipeline: search, read, measure, draw. |
| `presa.geojson` | OSM way 29558457 «Presa de las Pintas» as read on 8 Dec 2026 (way version 4 of 22 May 2024; the way dates from 2009): 34.8 ha on the 10 m grid. |
| `medidas.csv` | One row per date (106): measured, or why not. |
| `hoja.html` | Every measured date (62), newest first, with its images from `img/`. |
| `resumen.html` | Ten dates with the images inside the file (about 1 MB), to send on its own. Gitignored; rebuilt by every run. |
| `cache/` | Raw band windows as ASCII grids (113 MB). Gitignored. |
| `img/` | Natural colour, infrared and class images per date, cropped to the dam (4.8 MB). Gitignored. |
| `historia.py` | The same measure from 3 Jan 2017: every scene in both collections, and each announced or contracted clean-up set against it. |
| `desfase.py` | Which items of the older collection still carry Sentinel-2's +1000, checked against Planetary Computer's copies (`../METODOS.md` §1). |
| `historia.csv` | One row per date (697): 337 measured, 330 skipped for cloud, 30 for haze. None in 2017: its few clear dates flag 1.1–2.1% of the dam as cloud, over the 1% limit. |
| `cruce.csv`, `parciales.csv` | Each window's dates and medians; partly cloudy dates read where the dam itself is clear (`--parciales`). |
| `historia.html`, `img-historia/` | The sheet of every measured date since 2017 (images gitignored, 32 MB). |
| `radar.py` | Sentinel-1 radar from 2019 (Microsoft Planetary Computer, anonymous token): `radar.csv`, `radar-calibracion.csv`, `radar-hoja.html` (images in `img-radar/`, gitignored). |
| `CRUCE.md` | Every announced clean-up since 2019 against the images and the radar, with a verdict each. |

```sh
python3 -I experiments/satelite/las-pintas/medir.py          # searches again, reads what isn't cached
python3 -I experiments/satelite/las-pintas/medir.py --hoja   # reuses the cached search (seconds)
```

It needs GDAL's command-line tools (it finds Postgres.app's) and numpy (in user site-packages, which the
script adds to the path under `-I`). Preview with the «experiments» entry of `.claude/launch.json` at
http://localhost:7200/experiments/satelite/las-pintas/hoja.html. A new date needs `HASTA` moved forward.

## What the images show

Hectares are inside the 34.8 ha outline; the west lobe is the part west of easting 674320 (14.1 ha), the white
line in the class images. Every number is in `medidas.csv`.

1. **Covered until February 2026.** On every clear date from 18 Oct 2025 to 5 Feb 2026 (22), plants or algae
   covered 32.4–34.5 ha, with one outlier at 29.9 on 6 Jan. The images can't tell lirio from other plants.
2. **Cleared in February and March, from west to east.** Open water: 4.5 ha on 15 Feb, 9.3 on 20 Feb,
   17.5 on 7 Mar, 33.3 on 22 Mar. Patches come back between dates (25 Feb, 12 Mar in the west lobe): floating
   plants drift. NTR reported 23 million pesos spent on similar saneamiento in January–April 2026 that didn't
   last because the sources of pollution weren't blocked (`web/noticias.html` l. 746). The images can't link
   the two: they don't show who removed the cover, how, or with what money.
3. **Open water from 22 March to May:** 32.6–33.8 ha of water on all 15 clear dates.
4. **A patch in the west lobe from June.** On 15 Jun a part of the west lobe stops reflecting like open water
   (3.7 ha); on the clear dates of June to August it's 0.4–4.5 ha, and from 26 Aug a ring shape shows inside
   it. The lobe's open water: 7.9–12.3 ha (13.1 median in March–May).
5. **A six-week gap.** No clear image between 26 Aug and 8 Oct: all ten passes in between had clouds over the
   dam or its 200 m ring. The images can't say whether what follows began before or after the 6 Oct
   announcement.
6. **Since the 6 Oct announcement, the west lobe is mostly not open water.** On the seven clear dates from
   2 Nov to 7 Dec it has 1.6–3.4 ha of open water (8.5 on 8 Oct, 5.7 on 23 Oct); 7.7–10.5 ha reflect much
   more short-wave infrared than open water does, as exposed ground, mud or floating material would, and
   1.8–3.5 ha are plants. In natural colour that area is pale
   from 2 to 17 Nov and darker in December. The whole dam: 18.0–21.5 ha of open water on those dates, against
   27.7–32.3 in June–August and 32.6–33.8 in March–May; plants back on 4.0–6.1 ha since 8 Oct. The part east of
   the line held 19.4–20.1 ha of water from June to 23 Oct and 16.4–18.2 since 2 Nov.

These hold when the thresholds move. Medians by period, in hectares, over the clear dates of 22 Mar–28 May
(15), 15 Jun–26 Aug (9) and 8 Oct–7 Dec (9; the seven from 2 Nov alone give 2.3 for the west lobe's water at the
thresholds used):

| Water: B11 below | Plants: NDVI above | Whole dam, water (Mar–May / Jun–Aug / Oct–Dec) | West lobe, water | West lobe, neither |
|---|---|---|---|---|
| 0.08 | 0.3 | 33.0 / 28.2 / 19.0 | 12.7 / 8.8 / 1.9 | 1.2 / 3.9 / 7.4 |
| 0.10 | 0.4 (used) | 33.5 / 29.7 / 20.2 | 13.1 / 9.9 / 2.4 | 0.9 / 3.0 / 8.5 |
| 0.12 | 0.5 | 33.9 / 30.7 / 21.5 | 13.3 / 10.7 / 3.4 | 0.7 / 2.3 / 8.4 |

`medir.py --sensibilidad` prints all nine combinations (0.08, 0.10, 0.12 by 0.3, 0.4, 0.5). Across them, the
west lobe's median open water from 8 Oct stays at 1.9–3.4 ha and «neither» at 6.1–9.9; the whole dam's
water at 19.0–21.5.

## What they can't show

- How much sediment was removed, or what the pale area is: dredged ground, a spoil heap, sediment the canal
  brought in, or the bottom exposed by a lower level. Not the water level or depth either.
- Water quality. A colour is not a laboratory result.
- Who did what, or with what money.
- Lirio rather than tule, grass or algae.
- The shore as it is today: the outline is OSM's (way version 4 of 22 May 2024), not an official boundary.
- Edges: pixels are 10 m and band 11 is 20 m, so the outline's edge pixels are mixed.
- The spoil lots in El Salto and Tlajomulco (`web/noticias.html` l. 661): `../el-salto/README.md` looked and
  found nothing the images can tie to them.

## Method

- **Images.** Sentinel-2 L2A, Collection 1 (`sentinel-2-c1-l2a`), from Element 84's Earth Search on AWS
  (`https://earth-search.aws.element84.com/v1/search`, no login). Tile 13QFC, UTM 13N (EPSG:32613),
  processing baselines 05.11 to 05.13. GDAL reads a 2.4 km window (UTM 673200–675600 E, 2275400–2277800 N) from
  each band's cloud-optimized GeoTIFF; 20 m bands are resampled to 10 m (bilinear for B11, nearest for the
  scene classification). Reflectance is DN × 0.0001 − 0.1, from each asset's `raster:bands`; DN 0 is no data.
- **Which dates count.** 108 scenes, 106 dates: 6 May and 4 Dec each have two scenes of one overpass, and the
  measured or clearer one is kept (the first on a tie). A date is skipped when the scene classification (SCL) marks more than 1% of the dam and a 200 m ring
  around it as cloud, shadow, cirrus, defective or no data (41 dates), or when the median blue reflectance of
  the window is above 0.13, haze that SCL doesn't flag (3: 10 Feb, 1 May, 30 Jul). 62 are measured. The 0.13
  is a judgement from looking at the images, not tuned: kept dates reach 0.130, and 1 May (0.134) and 30 Jul
  (0.131) are close calls.
- **Classes.** Plants or algae: NDVI above 0.4 and near infrared (B08) above 0.15. Water: the rest, where
  short-wave infrared (B11) is below 0.10; water absorbs that band, dark or turbid. Neither: everything else.
- **Why not SCL's water class or NDWI** (both stay in `medidas.csv` to compare):
  - SCL's water class is exactly the same 2,787 pixels on 27 and 29 Mar and 11 and 18 Apr, where the infrared
    rule finds 4.7–5.8 ha more water; and it labels as water bright pixels whose near and short-wave
    infrared are high, like ground (245 of the 318 west-lobe pixels with B04 above 0.09 on 26 Aug). Why it does
    is not checked.
  - NDWI (green against near infrared) finds 6.9 ha of water on 21 May and 4.2 on 8 Oct, where the infrared
    rule finds 33.6 and 27.9. Those two dates had aerosol optical thickness of 0.35 and 0.37, against
    0.08–0.18 on the eight other dates checked (the `aot` asset): the atmospheric correction seems to darken the
    green band. Not checked further. 8 Oct, the first clear date after the announcement, carries that haze;
    the claims after the announcement rest on the seven dates from 2 Nov.
- **Not checked:** whether the 05.11–05.13 baselines shift reflectance between dates; what the ring shape in
  the west lobe is.

## The news on the chart

From `web/noticias.html` at `2494b02e`; each entry links its outlet.

| Date | Line | What |
|---|---|---|
| 6 Oct | 920 | Lemus: the city will stop using the presa Las Pintas for a while, about six months of tandeo (El Informador). |
| 15 Oct | 886 | The tandeo starts (El Informador); also `api/data/rotation.json` `start`. |
| 20 Oct | 762 | Entry of 20 Oct: on the day the desazolve was announced, N+ saw no machinery or staff at the dam; the CEA said the works are inside the pumping plant. Quadratín reported the start «con el uso de maquinaria pesada». |
| 21 Oct | 746 | Milenio: the desazolve and the collector works started in the canal on Wednesday the 21st. Same entry: NTR's 23 million in January–April. Quadratín (20 Oct entry) and Milenio give different start days. |
| 28 Oct | 661 | Un Salto de Vida: the desazolve's sludge goes by truck to lots in El Salto and Tlajomulco; 260 thousand m³, to end in December (Milenio). |

## Licences

Copernicus Sentinel data are free, full and open; the notice «Contains modified Copernicus Sentinel data
2025–2026» (2017–2026 for `historia.py`; «… processed by Microsoft» for the radar) goes on anything made from them (Legal notice on the use of Copernicus Sentinel Data and Service
Information, sentinels.copernicus.eu). The outline is © OpenStreetMap contributors, ODbL, with a link to
openstreetmap.org/copyright. Both notices are on the sheet.

## Next

Done on 8 Dec 2026 (round two): the spoil lots (`../el-salto/README.md`), the archive back to 2017 and the
announced clean-ups (`CRUCE.md`), radar for the cloudy months (`radar.py`, `../METODOS.md` §2), and a news search
for June 2026 (none found). Still open:

1. **June–October 2026.** What the pale patch in the west lobe from 15 Jun and the ring from 26 Aug are, and
   when the change after 6 Oct began. With the passes recovered on 21 Dec, the radar has 31 from 14 Jun to 10 Oct 2026 (`radar.csv`, dates in
   Guadalajara). The share of the west lobe below −20 dB changes with the orbit, so compare within one: orbit 12
   read 52% on 17 Jun, 80% on 4 Sep, 71% on 16 Sep, 69% on 28 Sep, 59% on 10 Oct and 49% on 22 Oct (optical on
   8 Oct: 8.5 of 14.1 ha open water). It falls gradually from September; no single date is placed yet.
2. **The PNT answers.** Requests for the contracts' bitácoras, estimates and disposal records (drafted, not
   yet filed); set the answers against `CRUCE.md` when they arrive.
3. **Before anything is published:** `verificador` on every sentence, and the images beside it. A first review
   ran on 8 Dec (`CRUCE.md`, `../el-salto/README.md`, `../METODOS.md` §2).
