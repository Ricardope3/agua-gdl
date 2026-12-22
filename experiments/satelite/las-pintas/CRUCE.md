# Announced cleanups against the images (8 Dec 2026, not checked for publication)

Every time a government said it cleaned or desilted the Presa de las Pintas, or SIAPA's register lists a
contract for it, we compare what Sentinel-2 saw before, during and after, and, through clouds, what Sentinel-1's
radar saw. The numbers come from `historia.py` (`historia.csv`, `cruce.csv`, `parciales.csv`) and `radar.py`
(`radar.csv`). The method is medir.py's: hectares inside OSM's 34.8 ha
outline, counted as open water, plants or neither.

Each window gets one of three verdicts:
- **«Coincide»**: the images show the change the announcement describes, in its dates.
- **«No se ve»**: the images had a view and show no such change.
- **«No se puede saber»**: what was announced can't be seen from space, or there was no view.

A «No se ve» says what the images show, not why: it is never evidence of intent. The government's words stay
its words. The neighbours' chronology published by Reverso stays theirs.

## What the images can and can't see

- **Can see:** the share of the surface covered by floating plants or algae, open water, and «neither»
  (exposed bed, mud, very muddy or shallow water, machinery, haze the masks missed), at 10 m, every 5 days
  when clear.
- **Can't see:**
  - dredging under water or under the plant cover;
  - volumes («64 mil 183 metros cúbicos»);
  - work in the inlet canal or outside the outline;
  - who did the work or who paid for it.
- **Clouds.** June to September is the rainy season. Some windows have no clear view for weeks. Partly
  cloudy and hazy dates (`historia.py --parciales`) are read only where the dam itself is clear.
- **Radar.** Sentinel-1 sees through clouds: 672 passes read, the last on 21 Dec 2026. (Until that day `radar.py` dropped
  70 passes of 2026, whose catalogue entries use another field name; the calibration below predates them.) It measures
  roughness, not colour. Radar dates here are Guadalajara's: orbit 12 passes early in the morning (about
  12:50 UTC), orbits 49 and 151 in the evening (about 01:00 UTC the next day). On 326 passes within two days of a clear optical date
  (`radar.py --calibrar`):
  - plant cover reads −13.6 dB (VH median), with 0.2% of the dam below −20 dB;
  - open water reads −21.3 dB, with 77% below −20 dB;
  - the drained bed (passes of 17 Mar to 4 May 2020) read −17.7 to −18.7 dB, with 21–32% below −20 dB;
  - the share below −20 dB tracks the optical share of open water (correlation 0.94), but runs low on small
    openings: on 4 Aug 2025 the optical image showed 2.94 ha of open water, and the passes of 6 and 9 Aug read
    2.2% and 4.5% of the zone (about 0.6 and 1.3 ha).
  The radar's zone is the dam minus a 20 m shore band (29.3 ha).
- **Regrowth limits** (all clear dates, the first on 13 Jan 2018, after the 8 Dec offset fixes, METODOS.md §1).
  - The fastest rise in plant cover within 30 days was +23.1 ha (11.45 ha on 29 Oct 2022 to 34.52 on
    28 Nov 2022).
  - Starting below 5 ha, the fastest rise was +7.0 ha in 30 days (4.46 on 29 Sep 2022 to 11.45 on 29 Oct)
    and +12.2 ha in 40 days (3.97 on 24 Sep to 16.19 on 3 Nov 2022).

## Summary

| Window | Said or paid | Images | Verdict |
|---|---|---|---|
| Dec 2019, governor | Desilting, dredging and weed removal begun; «más de 90 millones» | Open water 2.5 → 0 ha, Nov–Dec 2019; plants 28.3 → 1.4 ha by 13 Mar 2020; «neither» (bare bed or mud) 28.5–33.4 ha until 2 May | Coincide |
| AD-107/20, 3 Jun–31 Aug 2020 | «Desazolve de la presa Las Pintas», 11.2 million | Dam refilling (15–26 ha of water on the four clear dates); plants 7.6 → 14.8 ha | No se puede saber |
| Oct–Nov 2020 (no contract found) | Neighbours: excavators in October, «La presa queda limpia de lirio» in November | Plants 20.2 → 0.1 ha, 29 Oct–13 Dec | Coincide (with the neighbours) |
| AD-005/21, 13 Jan–2 Feb 2021 | «Control de maleza acuática en presa Las Pintas» | Plants 0.06–0.11 ha inside the window, under 0.4 ha since 28 Nov 2020: nothing to remove | No se ve |
| Neighbours, Mar–May 2022 (and SGIA's undated sentence) | Two amphibious machines from March, withdrawn in May; «7 semanas» and 36.63 ha, year unclear | Plants 34.5 (18 Mar) → 0.9 ha (7 May); pale, probably muddy water over 21–27 ha on three of four dates from 12 May | Coincide (with the neighbours) |
| CSS-024/25, 31 May–28 Aug 2025 (real dates in its finiquito: 31 May–20 Jun) | «Desazolve», 90 days; SIAPA: three machines removing weed and dredging | 88.7–98.1% plant cover on all 10 optical views; radar reads plant cover on all 17 passes (at most 4.5% dark); an opening of 1–3 ha in the west lobe | No se ve |
| CS-002/26 and CS-003/26, 6 Feb–16 Apr 2026 | 33 of 36 ha cleared «iniciados el 13 de enero»; 23.6 million | Plants 32.6 (5 Feb) → 0.5 ha (22 Mar); nothing on 13 Jan–5 Feb | Coincide (from February) |
| CEA, from 21 Oct 2026 | Desilting of dam and canal; 35% by 27 Nov | Water 27.9 → 18.0 ha; neither 1.6 → 11.7 ha, mostly the west lobe | Coincide (draining seen; desilting itself can't be) |

## Window by window

### December 2019: the governor's post

Reverso dates the governor's Facebook post to 15 Dec 2019 and quotes it: «Van a ser más de 90 millones de
pesos…», «Ya iniciamos el desazolve, dragado y el retiro de maleza en la presa y el canal»
([Reverso, 30 Dec 2022](https://reverso.mx/el-lirio-es-el-rey-hacen-trabajo-inutil-en-la-presa-de-las-pintas/)).

- **Images (Collection 1).**
  - Water 2.47 ha on 19 Nov 2019, 0.02 on 14 Dec, 0 on 19 Dec.
  - Plants 28.3 (19 Nov) → 11.97 (13 Jan 2020) → 4.77 (7 Feb) → 1.41 (13 Mar).
  - «Neither» 28.5–33.4 ha on every clear date from 3 Mar to 2 May. On 12 Apr the whole bed is pale except a
    darker, partly green patch in the middle.
  - Water back with 12.57 ha on 12 May and 21.86 on 17 May.
  - Radar: VH −17.7 to −18.7 dB on the passes of 17 Mar to 4 May, between plant cover (−13.6) and open water
    (−21.3). On the morning pass of 7 May VH fell to −19.8 dB and VV from −10.3 to −16.0 dB: water came back
    between the evening of 4 May and the morning of 7 May.
- **The neighbours' chronology in the same article** agrees:
  - «Noviembre de 2019. La presa se le retira el volumen de agua»;
  - «Abril de 2020. Terminación de retiro de material en la zona oriente»;
  - «El día 6 de Mayo cae una tormenta» that stopped the work. The radar puts the water's return between
    the evening of 4 May and the morning of 7 May, which fits.
- **What the images can't settle.** The neighbours also say «Al centro de la presa, permanece una área de
  alrededor de 250 metros ancho por 380 metros de largo sin retiro del lodo» and «dejaron unas islas … en forma
  de cerros». Images can't tell mud removed from mud left.
- **Verdict: «Coincide».**

### AD-107/20: «Desazolve de la presa Las Pintas», 3 Jun–31 Aug 2020

SIAPA register: 11,224,606.59 pesos, finiquitada, avance 1.0. The contract file is
`contrato_siapa-est-rpe-ad-107-20.pdf` on siapa.gob.mx.

- **Images.** The dam was refilling: water 18.28 ha on 6 Jun, 18.93 on 21 Jul. Plants grew from 7.58 to
  14.81 ha.
- **What can't be seen.** Desilting under water.
- **A mismatch worth asking about.** The neighbours write that after the 6 May storm «Se detienen los trabajos
  de retiro de lodos… la maquinaria se retira de la presa», four weeks before this contract began. That is
  their account. What was done under AD-107/20, and where, is for the contract file and its bitácora to say.
- **Verdict: «No se puede saber».**

### October–November 2020: plants removed, no contract found

- **Images.** Plants 20.2 ha on 29 Oct, 13.5 on 3 Nov, 10.5 on 13 Nov, 2.18 on 23 Nov, 0.38 on 28 Nov, 0.1
  on 13 Dec.
- **The neighbours:** «Octubre de 2020. Inicia el proceso de limpieza del lirio con maquinaria tipo
  excavadora…», «Noviembre de 2020. La presa queda limpia de lirio y de maleza acuática».
- **The register.** SIAPA's 2020 contract in those weeks, AD-170/20 (5 Nov–19 Dec), is for operators' booths,
  works for desilting into containers and motors for the four gates, not plant removal. Who paid for the
  clearing isn't known.
- **Verdict: «Coincide»** with the neighbours.

### AD-005/21: «Control de maleza acuática en presa Las Pintas», 13 Jan–2 Feb 2021

SIAPA register: 4,785,141.50 pesos, finiquito, avance 1.0. The two actas of 24 May 2021
(`est-ad-005-21_finiquito.ok_.pdf`, read on its page images) give the real dates as 13 Jan–2 Feb 2021 (finiquito)
and the delivered amount as the contract's (entrega-recepción). The entrega-recepción's line «PRORROGAS: CONV AMP.
PLAZO Y MONTO» also appears in CSS-024/25's, whose finiquito says «Convenios: NO HUBO», so it doesn't show a convenio.

- **Images.** Plants 0.06–0.11 ha on the four clear dates inside the window (17, 22, 27 Jan, 1 Feb), 0.06–0.38 ha from 28 Nov 2020
  through February 2021, and under 1 ha on every clear date until 14 Oct 2021 (1.43 on 29 Oct). There was
  nothing visible to remove.
- **What could explain it** (not checked): the contract may cover prevention, the canal, or work outside
  the outline; its text and bitácora would say.
- **Verdict: «No se ve».**

### March–May 2022: the neighbours' machines, and SGIA's sentence

- **What was said.** The same sentence appears twice, under different dates:
  - Reverso (30 Dec 2022) quotes it inside a message it says the Gobierno de Jalisco issued on 6 Feb 2022, right
    after «En 2020 se continuó con el programa de limpieza y desazolve…»: «Los trabajos de este año iniciaron en
    marzo y en un periodo de 7 semanas se concluyó la extracción de azolve, maleza y basura en las 36.63
    hectáreas de la presa»
    ([Reverso, 30 Dec 2022](https://reverso.mx/el-lirio-es-el-rey-hacen-trabajo-inutil-en-la-presa-de-las-pintas/)).
  - Tráfico ZMG, 2 Jun 2022, «Terminan desazolve de la presa Las Pintas», gives the same sentence, adds «que
    representan el 98 por ciento de la superficie» and attributes the next one to SGIA («Detalla la SGIA…»)
    ([Tráfico ZMG](https://traficozmg.com/2022/06/terminan-desazolve-de-la-presa-las-pintas/)).
  - Which year «este año» means is not settled. In a message of 6 Feb 2022 it can't be work that began in March
    2022; read after the 2020 sentence it would be 2020, when the bed also lay drained from mid-March to early
    May (December 2019, above). Tráfico ZMG's headline reads it as 2022. We have not seen the government's
    original message.
- **The neighbours** (Reverso's chronology):
  - «Marzo de 2022. Se ingresa dos máquinas anfibias y maquinaria por las orillas para retirar el lirio»;
  - «Mayo de 2022. Se retiran las máquinas…»;
  - in the first storm, lirio let in through the inlet gate, «volviendo a llenar la presa al 30%».
- **Images.** These dates come from Earth Search's older collection, corrected for the offset on 8 Dec
  (METODOS.md §1).
  - Plants 34.52 ha on 18 Mar, 31.68 on 23 Mar, 27.57 on 7 Apr, 14.38 on 22 Apr, 7.01 on 2 May, 0.92 on
    7 May. 18 Mar to 7 May is seven weeks and a day.
  - On 12, 17 and 27 May most of the surface turns pale («neither» 21.31, 26.29 and 26.79 ha; 15.02 on
    22 May). That is exposed or barely covered silt, or very muddy water. The cross-check columns read water
    over most of it on those three dates (SCL 24.84–27.46 ha, NDWI 28.70–31.98, MNDWI 17.06–29.49); they fail
    on some dates (README.md), so they lean towards muddy water without settling it.
  - Radar on the six passes of 6–30 May: −20.9 to −21.4 dB, 70–80% below −20 dB. That reads like open water
    and unlike the drained bed of 2020 (−17.7 to −18.7 dB), so muddy water fits better than exposed silt.
  - Water again on 1 Jun (30.56 ha).
  - Plants stay under 1 ha until 6 Jun, then 2.59 on 1 Jul and 4.46 on 29 Sep (13%). The neighbours' 30%
    isn't seen on any clear date through September.
- **Reverso's own framing.** It says «en febrero de este 2022 se presumía que la Presa de Las Pintas estaba ya
  limpia de lirio y saneada». The images show it covered then: plants 25.83 ha on 27 Jan; 19.99 on 1 Feb, with
  14.48 ha of open water; 30.82–34.04 on 6–21 Feb; 34.34 on 3 Mar. The February figures exist only since the
  offset fix of 8 Dec (METODOS.md §1); 27 Jan and 3 Mar didn't need it. The radar's evening passes read
  31–45% of the dam dark from 18 Jan to 16 Feb while the optical images show cover; that isn't explained
  (METODOS.md §2), so it is no sign of open water here.
- **Regrowth.** 11.45 ha on 29 Oct, 34.52 on 28 Nov, 34.73 on 28 Dec. Reverso, 30 Dec 2022: «ahora vuelve a
  lucir igual».
- **Verdict: «Coincide» with the neighbours.** The months they give for the machines are the months the images
  show the cover going. Whether this is the work SGIA's sentence describes depends on its year.

### CSS-024/25: «Desazolve de las presa Las Pintas», 31 May–28 Aug 2025

- **What was said and paid.**
  - Publimetro, 15 May 2025: «La Secretaría de Gestión Integral del Agua (SGIA), arrancó los trabajos de
    limpieza y desazolve de maleza acuática en la presa “Las Pintas”…»
    ([Publimetro](https://www.publimetro.com.mx/jalisco/2025/05/15/inician-trabajos-de-limpieza-en-presa-las-pintas-de-cara-al-temporal-de-lluvias/)).
  - SIAPA, 29 May 2025: «Con apoyo de tres equipos se realiza el retiro de maleza acuática y se draga el
    embalse», done jointly with the CEA
    ([SIAPA](https://www.siapa.gob.mx/prensa/continua-siapa-trabajos-de-dragado-y-desazolve-en-presa-las-pintas)).
  - SIAPA's obras register, «ACTUALIZADO AL 31 DE DICIEMBRE DE 2025»: 80% avance; 11,954,914.53 pesos
    initial, 11,775,686.61 final; contractor URCONT GDL.
  - SIAPA's file `siapa-est-rpd-css-024-25_finiquito-ok.pdf` (read on its page images on 8 Dec) holds two
    actas, both dated 28 Aug 2025: the entrega-recepción física (page 1, 9:00) and the finiquito (pages 2–5,
    16:00). The finiquito gives «Fecha real de inicio de los trabajos: 31 de mayo de 2025» and «Fecha real de
    término de los trabajos: 20 de junio de 2025»: 21 days of a 90-day contract. «Convenios: NO HUBO».
  - The three estimates cover 31 May–5 Jun, 6–12 Jun and 13–20 Jun 2025 and add up to 11,775,686.60 pesos with
    VAT, 98.5% of the 11,954,914.53 contracted; the finiquito says SIAPA «HA PAGADO Y LIQUIDADO» that amount
    (page 5). Page 1, the entrega-recepción, lists the same three estimates and their sum, and says the works
    were delivered «CON UN IMPORTE TOTAL DE $3,778,517.97». The two figures on one page don't match, and
    neither fits the register's 80% avance four months later.
- **Images.** The dam was seen on 10 dates inside the window, some only partly clear. Plants as a share of the
  clear part:

  | 5 Jun | 10 Jun | 10 Jul | 20 Jul | 22 Jul | 25 Jul | 30 Jul | 4 Aug | 19 Aug | 24 Aug |
  |---|---|---|---|---|---|---|---|---|---|
  | 93.5% | 98.1% | 92.0% | 95.3% | 96.1% | 88.7% | 91.9% | 90.5% | 93.8% | 94.9% |

  - Before the window (21 Apr–21 May): 97.2–98.8%.
  - Inside the 21 days the finiquito gives (31 May–20 Jun), the two optical views, 5 and 10 Jun, read 93.5% and
    98.1% plants.
  - The only opening is water, almost all of it in the west lobe, from 20 Jul: 1.32 ha that day (1.27 in the
    west lobe), 2.94 on 4 Aug, 1.59 and 1.61 on 19 and 24 Aug (clear dates of the whole dam).
- **The 30-day gap (10 Jun–10 Jul) and regrowth.** On 10 Jul, 33.2 ha of the dam were clear and 92% of them
  plants: at least 30.6 ha. For most of the cover (to below 5 ha) to have been removed inside the gap and grown
  back by 10 Jul, it would have needed about +26 ha in under 30 days from below 5 ha. The record from that level is +7.0 ha. A partial clearing that left about 7.5 ha or more can't be ruled
  out by regrowth alone (the record from higher cover is +23.1 ha).
- **Radar.** 17 passes fell inside the contract window, never more than 12 days apart (7 to 19 Jun). Three are
  inside the finiquito's 21 days: 31 May, 7 Jun and 19 Jun, at −13.6 to −14.0 dB with 0.1–1.9% below −20 dB. Four
  are inside the optical gap: 19 Jun, 24 Jun, 1 Jul and 6 Jul.
  - On all 17, the dam read −12.5 to −14.4 dB. That is plant cover, not open water (−21.3) and not a drained
    bed (−17.7 to −18.7 in 2020).
  - The most below −20 dB was 4.5% (9 Aug), about 1.3 ha.
  - Inside the gap: −12.7 to −14.0 dB, 1.0–1.9% below −20 dB.
  - The one change is a dark patch under a hectare at the dam's west tip: absent on 7 Jun, present from
    19 Jun, and open water there in the optical images from 20 Jul. Something opened that corner inside the
    finiquito's 21 days; the images can't say what.
  - Compare 26 Feb 2026, three weeks into the 2026 contracts: 12% below −20 dB (32% in the west lobe), and
    43% on 10 Mar. The passes of January and early February, recovered on 21 Dec, read 0–1.3% to 7 Feb, then
    6.4% on 14 Feb and 17.4% on 19 Feb: the opening shows in the radar from mid-February.
  - What the radar settles in the gap, and what it doesn't. No pass had more than 4.5% of the zone below
    −20 dB, and VH stayed at plant-cover values. The share runs low on small openings (2.94 ha of water on
    4 Aug read 2.2% and 4.5%), and a drained bed read only 21–32% dark in 2020. So the radar rules out
    clearing most of the dam in the gap, not a patch of a few hectares. Work under the cover or in the canal
    wouldn't show.
- **Not seen.** Dredging under the cover, at the inlet, or in the canal.
- **Compare February–March 2026.** There the clearing is plain in every image (below). When this dam's cover is
  removed, the images show it.
- **Verdict: «No se ve».**

### CS-002/26 and CS-003/26, 6 Feb–16 Apr 2026

- **What was said and paid.**
  - Quadratín, 7 Apr 2026: «Los trabajos, iniciados el 13 de enero, abarcaron 33 de las 36 hectáreas del
    embalse afectadas por maleza acuática…»; «se retiraron 64 mil 183 metros cúbicos de azolve y maleza
    acuática»; «una inversión de 23.6 millones de pesos»
    ([Quadratín](https://jalisco.quadratin.com.mx/principal/concluyen-saneamiento-de-presa-las-pintas-promete-lemus-agua-mas-limpia/)).
  - The register's final amounts, 11,820,100.12 and 11,816,144.20 pesos (both 100%), add up to 23,636,244.32.
- **Images.**
  - Plants 33.22 ha on 16 Jan, 33.93 on 21 Jan, 32.35 on 31 Jan, 32.56 on 5 Feb.
  - Then 29.82 on 15 Feb, 24.88 on 20 Feb, 16.32 on 7 Mar, 0.53 on 22 Mar, 0.1 on 1 Apr, clearing from the
    west.
  - Between 13 Jan and 5 Feb the cover never fell more than 1.6 ha below its peak (33.93 to 32.35).
- **Verdict: «Coincide»** with the contracts' dates. The 13 Jan start isn't seen in the dam itself; work on the
  shore or in the canal, or preparation, wouldn't show. The volume can't be seen.

### CEA, from 21 Oct 2026

Milenio, 22 Oct 2026: «Este miércoles, arrancaron los trabajos de saneamiento en el canal de Las Pintas»,
with the material to go to «sitios autorizados en los municipios de Tonalá y Tlajomulco»
([Milenio](https://www.milenio.com/comunidad/canal-las-pintas-entra-en-proceso-de-saneamiento-ante-contaminacion)).
Quadratín reported the start of the desilting on 20 Oct (`web/noticias.html`, entry of 20 Oct); the two give
different days. No clear image falls between 8 and 23 Oct, so the difference changes nothing below.
TV Azteca Jalisco, 27 Nov 2026: 35% avance in the desilting of the dam and canal
([TV Azteca Jalisco](https://www.aztecajalisco.com/programas/limpieza-de-la-presa-y-canal-de-las-pintas-registra-35-de-avance/)).

- **Images.**
  - Water 27.85 ha on 8 Oct, 25.03 on 23 Oct, 20.16 on 2 Nov, 18.04 on 7 Dec.
  - «Neither» 1.58 → 11.67 ha.
  - In the west lobe, water 8.47 → 1.61 and «neither» 9.04.
  - Added 21 Dec: on 12 Dec, water 16.45 ha, «neither» 13.98, plants 4.34. 17 Dec was cloudy. On 14 Dec the state
    called the first stage of its water plan «concluida», the desilting of the dam included ([La Razón](https://www.razon.com.mx/estados/2026/12/14/anuncia-pablo-lemus-restablecimiento-del-servicio-de-agua-y-fin-de-tandeos-en-el-amg/));
    the images can't confirm or refute it.
  - Radar after the announcement: 49.1% of the zone below −20 dB on 18 Dec and 45.6% on 21 Dec, against 73.1% on 19 Oct
    and 70.9% on 10 Oct (same orbits, 151 and 12). The dam had not refilled.
- **Verdict: «Coincide»**: the images show the dam partly drained from the west, which desilting needs; the
  desilting itself, and the volume, can't be seen.

## Still open

- June–August 2026: a pale patch in the west lobe from 15 Jun and a ring from 26 Aug. Two searches found no
  news of works then.
- What AD-107/20, AD-005/21 and CSS-024/25 delivered (bitácoras, estimates, photos, disposal of the silt).
- Who removed the plants in Oct–Nov 2020.
- Why CSS-024/25's finiquito gives 21 days of work, why its entrega-recepción gives delivered works of
  3,778,517.97 pesos beside estimates of 11,775,686.60, and why the register says 80% four months later.

Contains modified Copernicus Sentinel data [2017–2026]. Contorno © colaboradores de OpenStreetMap (ODbL).
