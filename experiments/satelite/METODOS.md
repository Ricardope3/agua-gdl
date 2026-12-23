# What others do, and what we took from it (8 Dec 2026)

A survey of how other projects, papers and newsrooms measure reservoirs, floating plants, fill and dumps from
space. It was done for the Las Pintas and El Salto tests (`las-pintas/`, `el-salto/`). Each item says what we
checked ourselves; anything marked «lead» comes from a search summary and has not been read in full.

## 1. A trap in Earth Search's older collection (found, fixed)

Earth Search's older `sentinel-2-l2a` collection has already subtracted, on almost every item, the 1000-DN
offset that ESA added with processing baseline 04.00 (25 Jan 2022). Its items still list `raster:bands` offset
−0.1, so code that trusts the metadata subtracts it twice. Six items of February 2022 are the exception: their
pixels still carry the +1000.

- **First test (8 Dec).** We read the same scene from both collections over a 3 km box around the dam (script
  not kept). On 14 Oct 2023, B11 and B08 were exactly 1000 DN lower in the old collection at the 10th, 50th and
  90th percentiles. On 11 Jun 2021, the old collection's reprocessed item (`_2`, baseline 05.00) was also
  exactly 1000 lower. Its original item (`_0`, baseline 03.00) is a different processing and differs unevenly
  (median −1019).
- **Every scene both collections hold (8 Dec).** Each of the 564 old-collection items from baseline 04.00 that
  has a Collection 1 copy reads about 1000 DN below it over the dam's window (median of the pixel differences;
  six of them between 979 and 1022, different processings). None of them carries the offset.
- **The six that do.** Collection 1 has 2022 only from December, so the 62 old-collection items `historia.csv`
  reads for 2022 have no Collection 1 copy. `desfase.py` sets each beside Planetary Computer's copy of the same
  scene: Planetary Computer's raw blue level stays steady (window medians 1910 to 2044 DN on the clear dates from
  27 Jan to 8 Mar 2022), while Earth Search's sits about 1000 below it on 55 items and level with it (within 6 DN) on 1, 6, 11,
  16, 21 and 26 Feb. Two of the 55 (22 Apr and 4 Oct) were compared with Planetary Computer's reprocessed copy
  (baseline 05.10), its original having no pixels over the window; 13 Nov has no copy there, and its blue reads
  0.099 like the dates around it (0.097–0.100).
- **What pointed there first.** On the five clear February dates the window's median blue read 0.19–0.20
  against 0.091 on 27 Jan and 0.104 on 3 Mar, so all five were dropped as haze. On 1 Feb, SCL's water (12.11 ha)
  agrees with band 11's (14.48 ha) only once the 0.1 is taken off.
- **What didn't decide it.**
  - The item flag `earthsearch:boa_offset_applied` is false on these and on items without the offset alike
    (eight read). A GitHub thread, «Offset applying on Element84 products»
    (https://github.com/sertit/eoreader/discussions/120, Nov–Dec 2023), already said the tag is not reliable
    and that the offset is already in the pixels of Element 84's post-2022 products; eoreader's maintainer then
    made the library skip it for every Element 84 product, which would miss these six. Read through a fetch
    agent: a lead.
  - A pixel rule, the darkest 1% of the blue pixels SCL calls vegetation, soil or water at 1000 DN or more,
    picked the five measured February dates, but it also fires on 20 of the 564 twinned items, cloudy or hazy
    scenes without the offset (4 Sep 2023 among them). It now only warns about items outside the list.
  - Band 11 over SCL's water class: SCL calls some pixels of plant cover or drained bed water, so the median
    runs from 50 to 2,994 DN on twinned items without the offset (the top on 12 Apr 2020, the drained bed).
- **Fix.** `medir.buscar` sets offset 0 for `sentinel-2-l2a` items except the six in `medir.CON_DESFASE`, which
  keep −0.1; `medir.desfase` does the same for the scene list cached before the fix, which `cambios.py` reads.
  `desfase.py` repeats the Planetary Computer comparison and exits 1 if it disagrees with the list. Collection 1
  (`sentinel-2-c1-l2a`) keeps its −0.1, which is right: its pixels are 1000 higher.
- **Effect.**
  - The first fix (offset 0 on the old collection) changed only the 41 dates from 2022 in `historia.csv`. The
    other years' old-collection dates are older baselines with offset 0.
  - Rerun on 2018, 2021 and 2023, the two collections now agree on 84 shared dates: median difference
    0.00 ha, largest 0.30 ha (plants, water and neither). Before the fix the largest was 32 ha.
  - The second fix (the six) brought in the five February dates, hazy before: plants 19.99 ha on 1 Feb (with
    14.48 ha of water), 30.82–34.04 ha on 6–21 Feb. Nothing else in `historia.csv` or `cruce.csv` changed;
    26 Feb is cloudy over the dam either way.
  - In El Salto only 2022 moved with the first fix. El Ahogado's green went from 2436 to 1935 ha, now inside
    the other years' range. `perdido.csv` and the lodos outputs did not change. El Salto reads no February
    date of 2022, so the second fix changed nothing there.
- **Who else is exposed.** AWS's hyacinth sample for Hartbeespoort Dam
  (https://github.com/aws-samples/monitor-water-hyacinth-invasion, `Harties.ipynb`) reads the same old
  collection. It computes NDVI on raw DN with no offset, which is right for most of that collection and wrong
  for items like these six.

## 2. Radar through the clouds (applied: `las-pintas/radar.py`)

Optical images miss the rainy season. Sentinel-1 radar sees through cloud. Calm open water reads dark; a mat of
floating plants scatters the signal back and reads bright, most of all in VH.

- **Leads.**
  - Thompson et al., ESA Living Planet Symposium 2022
    (https://earth.esa.int/living-planet-symposium-2022-presentations/26.05.Thursday/Vienna/1330-1510/05_Thompson.pdf):
    VH backscatter separates floating plants from water; Sentinel-2 uses AWEI then NDMI. Overall accuracy is
    reported at 94.7% for radar and 92.4% for optical.
  - Simpson et al., *Remote Sensing* 14(12):2845, 2022 (https://www.mdpi.com/2072-4292/14/12/2845): hyacinth
    shows in radar when the patch is much larger than a resolution cell, «bigger than a quarter of a hectare».
  - Lake Tana, *Frontiers in Environmental Science* 2024
    (https://frontiersin.org/journals/environmental-science/articles/10.3389/fenvs.2024.1476014/pdf): VH,
    SAVI and NDWI were the strongest inputs to a random forest.
  - None of these gives a fixed dB threshold we could reuse.
- **Access (tested 8 Dec).** Microsoft Planetary Computer's `sentinel-1-rtc` issues an anonymous read token
  (`/api/sas/v1/token/sentinel-1-rtc`). The token states its expiry (`msft:expiry`); on 8 Dec one came with
  12 minutes left, and an expired token fails mid-read («Cannot read offset/size for strile»). `radar.py`
  asks again five minutes before the stated expiry. The data is on UTM 13N at 10 m like Sentinel-2; some
  passes sit 5 m off its grid and are resampled.
  - **Corrected 21 Dec 2026.** Most 2026 items give `proj:code` («EPSG:32613») instead of `proj:epsg`, and `radar.py`
    dropped them in silence. Fixed: 672 passes to 21 Dec 2026, 84 of them in 2026. The per-orbit and per-year counts
    below are the old ones, and the 2026 gap they describe was ours, not the satellite's.
  - Over the dam it had 602 passes from 1 Jan 2019 to 10 Oct 2026, on three relative orbits: 12 (187 passes,
    descending, about 12:50 UTC), 49 (206, ascending, about 01:05 UTC) and 151 (209, ascending, about
    00:57 UTC).
  - Platforms listed: Sentinel-1A to 14 Jun 2026, Sentinel-1D from 6 Jul 2026 (Guadalajara dates).
  - Passes per year: 72 to 92 from 2019 to 2025, 14 in 2026. From 2019 to 2025 passes are 2 to 12 days apart;
    in 2026, 12 to 57 days, with none from 1 Jan to 25 Feb.
  - Dates. Orbits 49 and 151 pass about 01:00 UTC, which is the evening before in Guadalajara; orbit 12 at
    about 12:50 UTC, early morning there. `radar.csv` gives Guadalajara's date (`fecha`) and the UTC time
    (`hora_utc`); before 8 Dec it gave the UTC date, a day late for the evening passes.
  - In June–July 2025, the 30 days with no optical view (10 Jun–10 Jul), it has passes on 19 Jun, 24 Jun,
    1 Jul and 6 Jul.
  - Credit: «Contains modified Copernicus Sentinel data processed by Microsoft».
- **Calibration, not borrowed thresholds.** `radar.py --calibrar` sets each pass beside a clear Sentinel-2 date
  at most two days away and prints what VH reads over known open water and known plant cover. Results on
  8 Dec, after both offset fixes and with Guadalajara's dates, 326 pairs (zone: the dam minus a 20 m shore band,
  2,926 pixels):

  | Optical class on the paired date | Pairs | VH median (dB), p10 to p90 | Share below −20 dB, median (range) |
  |---|---|---|---|
  | open water > 90% | 47 | −21.3 (−21.7 to −20.8) | 76.9% (59.3–84.9) |
  | plants > 90% | 149 | −13.6 (−14.4 to −12.8) | 0.2% (0.0–31.2) |
  | «neither» > 50% | 22 | −18.0 (−20.7 to −15.6) | 23.2% (4.0–85.6) |
  | mixed | 108 | −16.6 (−21.1 to −13.4) | 31.0% (0.0–82.4) |

  - The share below −20 dB against the optical share of open water: correlation 0.94, median difference
    3.8 points, largest 76.5.
  - The share runs low on small openings: on 4 Aug 2025 the optical image showed 2.94 ha of open water (8% of
    the outline), and the passes of 6 and 9 Aug read 2.2% and 4.5% of the zone.
  - Water and plant cover don't overlap: the brightest water pass (−20.4) is 5 dB darker than the darkest
    plant pass (−15.3). A drained or muddy bed falls between them, which is why «neither» spreads.
  - Drained bed as a control: from 18 Mar to 5 May 2020 the optical images show under 1 ha of water and 1.4 to
    6 ha of plants, the rest «neither». Radar read −17.7 to −18.7 dB on the passes of 17 Mar to 4 May, with
    21–32% below −20 dB. Water's return showed between the evening pass of 4 May and the morning pass of 7 May
    2020 (VH −18.1 to −19.8 dB; VV −10.3 to −16.0).
  - The 76.5-point miss is radar on 9 Jun 2021 against optical on 11 Jun: optical 90% «neither», radar 86%
    dark. Optical water was 33.88 ha on 6 Jun and 3.18 on 11 Jun, so this is probably muddy water read as
    «neither» (not checked on the image).
  - Plant cover that reads dark. In the paired plant group, the darkest passes are from February 2022: 31% of
    the zone below −20 dB on 4 and 16 Feb, while the optical images of 6 and 16 Feb read 96–97% plants. From
    18 Jan to 16 Feb 2022 the evening passes (orbits 49 and 151) read 31–45% dark overall and 59–76% in the west
    lobe; the morning pass of 14 Feb read 16% and 0.1%. From 23 Feb to 12 Mar it reads like plant cover again
    (0–3.5%).
    Not explained. A thin floating film reads green to Sentinel-2 and smooth to the radar, which would fit; so
    might a wind or geometry effect on one pass direction. Not checked.
  - What it reads in the gaps: `las-pintas/CRUCE.md` (CSS-024/25 and 2022). The contact sheet is
    `radar.py --hoja DESDE HASTA` (`radar-hoja.html`, `img-radar/`, gitignored).

## 3. Indices and thresholds

| Who | Water | Plants | Note |
|---|---|---|---|
| Us (`medir.py`) | B11 < 0.10 | NDVI > 0.4 and B08 > 0.15 | SCL water and NDWI kept as cross-check columns; both fail on some dates (README) |
| Thompson et al. (lead) | AWEI | NDMI after AWEI | Sentinel-2 half of their method |
| Ambio, 20 reservoirs, Landsat (lead; https://link.springer.com/article/10.1007/s13280-020-01360-6) | | NDVI > 0.3 | Decades of floating mats |
| BlueDot / eo-learn (https://eo-learn.readthedocs.io/en/latest/examples/water-monitor/WaterMonitorWorkflow.html) | NDWI, adaptive (Otsu) threshold per date | | Level = water area ÷ area when full, inside a nominal polygon: the same ratio we use |
| Saigon river, Naïve Bayes (https://github.com/n-janssens/Water-hyacinth-monitoring-tool) | | classifier, 91% accuracy (README) | Peak in the dry season |

What we could still adopt is a per-date Otsu threshold as a third cross-check on water. It is not done.

## 4. Cloud masks

The 2026 review «From Machine Learning to Large-Scale EO Products» (https://arxiv.org/pdf/2607.24532) is a
lead. It says deep-learning masks such as OmniCloudMask (https://omnicloudmask.readthedocs.io/) beat SCL on
hand-labelled benchmarks. The gain is modest for composites and larger for single scenes.

We use single scenes, but strictly:
- SCL at most 1% over the dam and a 200 m ring;
- a haze test on the median of B02;
- a partial-view mode for cloudy dates.

OmniCloudMask needs PyTorch, which isn't installed. Adopt it only if a question needs more dates than these
rules allow.

## 5. Datasets we did not use, and why

- **Dynamic World** (10 m land cover with water, flooded vegetation and bare ground, from 2015): WRI says it is
  meant for Google Earth Engine (https://datasets.wri.org/datasets/dynamic-world). We have no account. Lead.
- **Landsat Collection 2 Level-2** on the Planetary Computer, from 1982: the way back before 2017. It needs a
  signed token like the radar. Not done; it's the next step for «further back in the archive».
- **NASA FIRMS fires** for Los Laureles: the API needs a free MAP_KEY and the archive download needs a login
  (https://firms.modaps.eosdis.nasa.gov/api). Not done.

## 6. Methane at Los Laureles (queried 8 Dec)

Carbon Mapper's public catalogue API
(`https://api.carbonmapper.org/api/v1/catalog/plumes/annotated?bbox=-103.6&bbox=20.4&bbox=-103.1&bbox=20.85`)
lists 15 methane plume records in a box over the metro area. All are from Planet's Tanager-1 satellite,
between 19 Mar 2025 and 21 Feb 2026, sector 6A (solid waste), at two places:

- **Los Laureles.** Eight records sit within about 300 m of OSM way 837973354, «Relleno Sanitario Los
  Laureles». Their rates:

  | Date | kg CH₄/h |
  |---|---|
  | 19 Mar 2025 | 166 ± 67 |
  | 16 Apr 2025 | 272 ± 83 |
  | 22 Oct 2025 | 134 ± 39 and 198 ± 80 |
  | 21 Feb 2026 | 617 ± 122 |

  The other three (11 Jun 2025, 5 Jan 2026 and a second 21 Feb 2026 record) carry no rate.
- **Zapotlanejo.** Seven records around 20.646, −103.149, with no landfill mapped in OSM there. The site is not
  identified. Its rates reach 1257 ± 228 kg/h (22 Oct 2025).
- **Not checked.**
  - Carbon Mapper's licence terms.
  - Whether records without a rate mean «seen but not quantified».
  - What the Zapotlanejo site is.

## 7. Fill and dumps

Leads (search summaries):
- Bare soil is the easiest fill to detect; concrete and asphalt are harder (PolyU thesis,
  https://theses.lib.polyu.edu.hk/handle/200/10557).
- An ESA poster masks known roads, buildings and water with OSM and then follows bare-soil clusters through
  time (https://stateo26.esa.int/iframe-agenda/files/ID_306.pdf).
- A Chilean study of clothing dumps stresses open tools and free data
  (https://isprs-archives.copernicus.org/articles/XLVIII-G-2025/1389/2025/isprs-archives-XLVIII-G-2025-1389-2025.pdf).
- A UNDP Guatemala design note warns that urban soil, bare soil and garbage look alike
  (https://sdgfinance.undp.org/sites/default/files/2025-09/guatemala_design_april_vf.pdf).

Our «perdido» test is that method without the OSM mask. In the sludge test, nine of the ten largest clusters
behave like fields (bare in spring, green in the rains, `el-salto/README.md`): the confusion the UNDP note warns
about. Masking OSM farmland would cut some of them.

**Brightness for sludge (tried 8 Dec, failed here).** Sludge dumped on bare ground wouldn't change NDVI, so
`el-salto/revisar.py --brillo` compared the mean visible reflectance of ground bare in both windows, 1 Sep–20 Oct
against 1–27 Nov, in 2026 and in 2025, with each year's median change removed. It didn't separate anything: bare
ground as a whole darkened more in 2026 (median −0.026 against −0.015); the biggest «darker» patches are white
warehouse roofs (0.44–0.68 before), and the «brighter» ones dark bare ground that turned paler, mostly among the
fields at the south end of the window. Dried sludge, damp soil and
harvested fields span the same range at 10 m.

## 8. Newsrooms

- **Mongabay Latam and Data Crítica, «Derrames impunes».** Official data, satellite images read by university
  scientists, and fishing communities' evidence, set side by side
  (https://ijnet.org/es/story/im%C3%A1genes-satelitales-y-an%C3%A1lisis-de-datos-detr%C3%A1s-de-la-investigaci%C3%B3n-%E2%80%9Cderrames-impunes%E2%80%9D).
  Lead. It is the closest model for Las Pintas: images, contracts and the neighbours' chronology.
- **Bellingcat** guides on oil spills
  (https://bellingcat.com/resources/how-tos/2024/08/30/marine-oil-spill-detection-guide) and settlements
  (https://bellingcat.com/resources/2024/05/17/how-to-use-free-satellite-imagery-to-monitor-the-expansion-of-west-bank-settlements).
  EO Browser is being retired; Copernicus Browser is the free replacement. Lead.
- **SkyTruth on Juanacatlán**
  (https://skytruth.org/2023/09/skytruth-intern-michelle-evangelista-reports-on-mexicos-niagara-turned-into-an-industrial-hellscape/):
  Google Earth images of the falls' foam from 2003, 2016 and 2018. Illustration, no measurement. Lead.
- **Mexican hyacinth work.**
  - Presa Endhó: satellite monitoring put the plant at 70% of the dam, per Crónica, Mar 2026
    (https://www.cronica.com.mx/academia/2026/03/12/investigan-el-aumento-acelerado-del-lirio-acuatico/).
  - Valsequillo: Sentinel-2 and machine learning (https://revistatyca.org.mx/index.php/tyca/article/download/3773/2803/20888).
  - Yuriria: Sentinel-2 and Landsat (https://www.jovenesenlaciencia.ugto.mx/index.php/jovenesenlaciencia/article/download/4081/3563/13348).
  - All leads. Four searches found no newsroom piece that checks a government's announced cleanup against
    images. That is not proof none exists.
- **Reservoir silting.** India's Central Water Commission measures it from Sentinel-1 water-spread area at
  known levels (e.g. https://cwc.gov.in/sites/default/files/Sedimentation_assessment_Tattihalla_Karnataka.pdf).
  Lead. Without level readings for Las Pintas we can't do the same. A desilting volume can't be checked from
  area alone.
