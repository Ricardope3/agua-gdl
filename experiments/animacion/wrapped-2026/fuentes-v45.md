# Wrapped 2026, guion v4.5 (4 Dec 2026): Ricardo's notes on v4.4, and their sources

Script: the claude.ai artifact «Guion Wrapped 2026», version `1796448393-e2a7` (`~/agua-gdl-notes/artifacts.md`).
Acto 4b sources (m1, m2, m4, m5) are in `fuentes-acto4b.md`. Images of the six changed slides: `preview/v45/laminas-cambiadas.png`.
Archived pages are under `research/wrapped-2026/`, which is gitignored and stays local.

## What changed

| Slide | Ricardo's note | What the slide says now | Why it differs |
|---|---|---|---|
| n2 | UdeG samples with «17 veces» the allowed turbidity; show really dirty water | «En marzo, investigadores de la UdeG encontraron muestras de agua en la ZMG con hasta **13 veces** la turbiedad que permite la norma», plus two video tiles from neighbours | No source gives 17. Telediario gives 13 (up to 40 units against a maximum of 3). |
| b3b | Add «¿Por qué la mala calidad del agua?» and «Según datos del SIAPA… ya tenía 7 veces» | The question, then «Según datos del SIAPA, en enero de 2026 el agua que llegaba a la Planta Miravalle ya tenía más de 7 veces el límite…» | Kept «que llegaba a», because this is water before treatment. Kept «más de 7»: 3.62 / 0.5 = 7.2. |
| n3 | «La primera mega marcha»; «gas pimienta» after it was said to be safe for children; the child clip; excessive force; «11 detenidos fueron torturados en Casa Jalisco»; the police clip | «11 de octubre · La primera Mega marcha»; 10 mil personas; families with children; **gas lacrimógeno**; the governor admitted «uso excesivo de la fuerza»; detainees reported beatings inside Casa Jalisco; *CEPAD says torture, CNDH investigates*. Two tiles: the child with the face blurred, and the police | See «n3 claims» below |
| b5a → b5c | Merge the two slides | «En octubre, el gobierno dejó de usar el agua de Las Pintas.* Y el 15 de octubre empezaron los cortes en 4 de cada 10 casas.» b5a is out of ORDEN. | Same sources as before |
| b7 | Drop the SIAPAbot-only figures; show bars of all sources by municipio | Bars: Zapopan 13,784 · Guadalajara 10,481 · Tlaquepaque 2,779 · Tonalá 2,272. Dates are 15 oct–19 nov. | The old «desde el 23 de octubre» was wrong (see below) |
| m6 | «Son los años en los que Movimiento Ciudadano ha estado en el poder» | As asked | His call (`vetos.md`, 2026-12-04) |
| b4, b5b, b7b, b14 | Remove | Out of ORDEN, and the «Guardadas» act header is gone. Their BEATS and MOCK entries stay in the page source but are not shown. | — |

## n2: turbidity

- **Telediario, 19 Mar 2026**: https://telediario.mx/comunidad/alerta-sanitaria-por-siapa-udg-acusa-gobernanza-toxica-en-jalisco
  - Archive: `research/wrapped-2026/telediario-2026-03-19-udg-turbiedad.html`; quotes read from it on 4 Dec.
  - «Investigadores universitarios exigen la declaratoria de alerta sanitaria tras detectar microorganismos y niveles de turbiedad que superan 13 veces la norma oficial en el Área Metropolitana.»
  - «Según las muestras, el agua presenta niveles de turbiedad de hasta 40 unidades, cuando la Norma Oficial Mexicana 127 establece un máximo de 3.»
  - It says «particularmente en Tonalá y el oriente de la ciudad» and «al menos 150 colonias».
- **Milenio, 18 Mar 2026**, the same press conference: «casi 40, cuando la norma oficial máxima es de tres».
  - Archive: `research/wrapped-2026/milenio-2026-03-18-alerta-sanitaria.html`.
  - Milenio names the researcher. The slide does not name her: she spoke publicly as a UdeG academic, but no name is needed.
- **Caveats:**
  - No source gives the number of samples, the sampling dates or the colonias.
  - The N+ note in v4.4 (where the researcher says the norm allows 4, which would make it 10 times) was not read.
  - «13 veces» is a rounded quotient (13.3), and Telediario prints it.
- **Video tiles** (thumbnails from `web/fuentes/`, listed in `web/fotos.json`, tema «calidad»):
  - `c12f6038b0d5`: Vallarta Norte, 21 Oct, https://x.com/vallartanortesl/status/2113075712299278820 (brown water from a tap).
  - `8371820b1f5d`: IMDEC A.C. reel, Infonavit El Rosario, 6 Nov, https://www.facebook.com/reel/1103822975756103 (black water in a sink).
  - They are from October and November, not March, so the slide labels each with its colonia and date.
  - **There is no permission for either yet.**
  - Other candidates with the same tema: `171767392ee9` (Los Olivos, 13 Oct), `f8accbdbe5d3` (Villas del Ixtepete, 23 Nov), `af4f5d4ee8d7` (Valle de Tonantzin 2, Tonalá, 10 Nov).

## n3 claims

Checked against the archived pages on 4 Dec.

| Ricardo's line | Source | On the slide |
|---|---|---|
| «La primera mega marcha» | Animal Político, 18 Oct, headline «Segunda megamarcha en Guadalajara» (`research/wrapped-2026/animal-2026-10-18-segunda-megamarcha.html`) | Kept |
| «gas pimienta» | Animal Político («policías utilizaron gases lacrimógenos y chorros de agua a presión») and El Imparcial, 11 Oct (headline «…termina con gas lacrimógeno…», `elimparcial-2026-10-11-fuera-lemus.html`) | **gas lacrimógeno** |
| «había dicho que la marcha iba a ser segura para niños» | Not found: no source says who said it. What exists: El Imparcial says «participaron familias con niñas y niños», and at the 18 Oct march people chanted for «la movilización se tornara segura y sin violencia» | «Fueron familias con niñas y niños». The «had said safe» line waits for a source. |
| «Se vio el uso de fuerza excesiva por la policía» | Lemus: «Hubo uso excesivo de la fuerza y detenciones injustas» (Animal Político, 15 Oct); CEDHJ: «posible uso excesivo de la fuerza» | As the governor's statement |
| «11 detenidos fueron torturados en Casa Jalisco» | No source gives 11, and none gives a count of people tortured. Animal Político, 15 Oct: «presuntas agresiones dentro de Casa Jalisco». CEPAD says torture (Animal Político, 13 Oct). The CNDH took the case. The CEDHJ says it did not document torture. | «Detenidos denunciaron golpes dentro de Casa Jalisco», with the asterisk «El CEPAD dice que hubo tortura; la CNDH lo investiga» |

**Clips:**

- **Child:** from «no soon tres.MP4», a 39.6 s compilation (`videos/n3-no-son-tres.mp4`), at about 8.3–10.3 s.
  - It carries the watermark «Colmena De Mamás Gdl».
  - It shows a minor whose face is mostly covered by a cloth.
  - The preview tile blurs the child's face (`preview/v45/n3-nino.jpg`), and the film should too.
  - **There is no permission from Colmena De Mamás yet.**
- **Police:** from v29044g50000db63ds7og65njv8tqrfg.MP4 (`videos/n3-mega-marcha.mp4`), filmed by someone at the march, who gave permission on 4 Dec (per Ricardo).
- **Dropped:** the gas and carteles tiles from v4.4, because the note names these two clips. They are still uploaded as `n3/gas.jpg` and `n3/carteles.jpg`.

## b7: complaints by municipio

Source: `web/datos/siapabot-reportes.json`, key `cuatro.serie`. It holds 36 daily values per municipio, 15 Oct to 19 Nov, and I summed them on 4 Dec.

| Municipio | Total | Before 23 Oct | Own list |
|---|---:|---:|---|
| Zapopan | 13,784 | 2,422 | 15 Oct–4 Nov |
| Guadalajara | 10,481 | 182 | 15 Oct–19 Nov |
| Tlaquepaque | 2,779 | 0 | none (SIAPAbot only) |
| Tonalá | 2,272 | 0 | none (SIAPAbot only) |
| No municipio | 16 | | |
| **All** | **29,332** | | `cuatro.distintos` = [29332, 29917], floor used |

- **Date fix:** the slide said «desde el 23 de octubre / 23 oct–19 nov». SIAPAbot data starts on 23 Oct at 15:48 (`inicio_siapa`), but the Guadalajara and Zapopan lists start on 15 Oct (`lista_propia`). 2,604 of the complaints come from before 23 Oct.
- **The bars don't compare municipios on equal terms.**
  - Zapopan and Guadalajara add their own lists to SIAPAbot.
  - Zapopan's list stops on 4 Nov.
  - Tlaquepaque and Tonalá have SIAPAbot only, from 23 Oct, and have no data on 28–29 Oct (null in the series).
  - The slide's footnote says this.
- **Folios:**
  - SIAPA: 140279226001293, oficio UT/2709/2026.
  - Guadalajara: 140284626008421.
  - Zapopan: 140292426004981.
- `web/datos/siapabot-reportes.json` has another session's uncommitted change. These totals come from the working copy as of 4 Dec.

## Not done or not checked

- Timings (`t`) were not recalculated after the merges and removals.
- The local `guion.html` is older than the artifact.
- No permission yet for the two n2 videos or the Colmena De Mamás clip.
- n3 «segura para niños» and «11 torturados»: waiting for Ricardo's sources.
- The N+ note on the norm being 4 has not been read.

## v4.6 (4 Dec 2026): colonias by municipio, with the logos of the sources

Artifact version `1796449391-49c9`. It went up on top of `1796448959-7421`, a publish by someone else that changed only Lemus's photo (`m/lemus.jpg` and the inline copy in b12b); that photo is kept. Images: `preview/v45/v46-colonias.png`.

**Why.** b8 named Monumental «la colonia con más quejas en SIAPAbot», but b9 put Lomas de la Primavera at the top. The two lists behind them measure different things:
- Guadalajara's list is 94 % «API-SIAPA» and runs to 19 Nov.
- Zapopan's list is 55 % «24/7» and runs only to 4 Nov.
- Up to 4 Nov, Monumental had only 35 complaints.
- SIAPA's own list has no colonia, so Tlaquepaque and Tonalá can't appear.

Now each municipio is ranked from its own list only, and each slide shows the logos of that list's channels.

| Slide | Colonia | Total | By channel (counted 4 Dec from the CSVs) |
|---|---|---:|---|
| b8, Guadalajara (folio 140284626008421) | Monumental | 390 | API-SIAPA 371 · Teléfono 070 18 · Presencial 1 |
| b9 | Oro | 347 | API-SIAPA 347 |
| b9 | Atlas | 327 | API-SIAPA 323 · Teléfono 070 4 |
| b8b, Zapopan (folio 140292426004981) | Lomas de la Primavera | 533 | 24/7 375 · SIAPA 70 · Visores Zapopan 64 · GuaZap 16 · Cercanía/Contacto Ciudadano 8 |
| b9 | Ciudad Granja | 472 | 24/7 340 · SIAPA 117 · Visores 8 · GuaZap 7 |
| b9 | Santa Ana Tepetitlán | 374 | 24/7 351 · Visores 13 · GuaZap 5 · others 5 (two spellings, 294 + 80) |

Notes on these counts:
- The totals match `web/datos/siapabot-reportes.json` «colonias».
- They count every row of each municipio's list. That includes Zapopan's bulk load of 1 Nov from 19 h, which the 29,332 total leaves out: 22 of Lomas de la Primavera's rows and 29 of Ciudad Granja's. Their rank doesn't change without those rows.
- Reading «API-SIAPA» and «SIAPA» as SIAPAbot is our interpretation. Neither list says so (see `panel-aguagdl/datos/logos/README.md`).

**Logos** (uploaded to the artifact under `logos/`):
- `siapabot.png` and `guazap.png`: from `experiments/animacion/panel-aguagdl/datos/logos/` (their README gives the sources).
- `zapopan.png` and `guadalajara.svg`: from `experiments/animacion/tlajomulco-amoniaco/logos/` (`logos.md` gives the sources).
- No logo was found for Línea 24/7, Visores Zapopan or Teléfono 070, so they appear as text.

### v4.6 logos in the wrapped look (artifact version `1796449767-b6c4`)

Ricardo said the white logo plates looked off and asked for the wrapped-animation style. Each logo is now one colour, the slide's accent: lavender `#a0a0f4` on b8 and b8b, coral `#f49088` on b9. There are no plates. Channels with no logo are outline chips in the accent with the wide bold face. Files are in `logos/` beside this note, made with ffmpeg on 4 Dec from the owners' files named above:

- **Guadalajara shield:** viewBox cropped to the ink (`168 90 748 930`, measured with ffmpeg `cropdetect` on a 1080 px render), giving `guadalajara-recorte.svg`. Only the fill colour changes: `guadalajara-lav.svg` and `guadalajara-cor.svg`.
- **SIAPA BOT:** 14 × 8 px of the poster's rounded box trimmed off, scaled ×3. Alpha = luminance above 0.80 (white letters on blue).
- **GuaZap:** scaled ×2. Alpha = distance from the green ground's luminance (0.62) minus 0.14, so both the white icon and the dark wordmark show.
- **Zapopan:** scaled ×2. Alpha = the file's own alpha, weighted by darkness.
- **Recolouring is a change to the owners' logos,** made at Ricardo's request. The shapes are unchanged.

## v4.7 year slides in the time tunnel (artifact version 1796450208-e469, 4 Dec 2026)

Ricardo: the m2 sketch (small stacked years 2015–2018 over a big 2019) didn't follow the reference. He sent `~/Movies/agua-gdl/wrapped/referencia/11-tunel-anos.mp4`, then added: «make sure that when we are changing the year, we move on to the next year with the same animation».

**What the clip shows** (read from frame sheets at 2 and 10 fps and a still at 3.0 s):
- The year is about 31 % down, wide and bold, in the accent.
- A photo in a circle is centred 49 % down. It is about 52 % of the width, with a thin accent ring and a glow.
- One sentence sits about 67 % down, with emphasis by weight.
- A row of year chips sits about 86 % down. The current year is a filled accent pill with dark type; the others are white on dark pills, and the row runs off both edges.
- Comets fly out from behind the circle. The accent shows as fog along the side edges and in the corners; the centre stays dark.
- The year change (0.0–1.2 s): the old slide fades where it stands and the palette cuts (coral to lime). Then there are a few frames of background and comets only, with the chip row sliding one step and the new year already filled. Then the new slide fades in where it stands. This matches the skill's «Year change» row.

**What the sketches do now:**
- m2–m5 share one layout, built by `TUNEL()` in the page: year, circle, sentence, chips, comets and fog.
- **Chip row:** 2018 · 2019 · 2022 · 2024 · 2025, our own years only, so every change moves exactly one step. 2018 is there because it is the base year for m2 and m5.
- **Accents:** m2 coral, m3 lime (was coral), m4 lavender (was lime), m5 coral. The palette now cuts on every change; m2 and m3 were both coral, so their change would not have shown.
- **What goes in the circle:**
  - m2: the Alfaro photo placeholder.
  - m3: «[imagen: recomendación CEDHJ]», a suggestion that Ricardo has not chosen.
  - m4: a ring chart, 94.6 % used and 5.4 % unused (was a bar).
  - m5: the two bars, 2018 blue and 2025 red, as he specified.
- **The same change into m3, m4 and m5:** each sketch loops its own change every 5 s.
  - The old year shows from 0 to 1.00 s and fades in place over 1.00–1.10 s.
  - The palette and fog cut at 1.10 s.
  - The chips slide one step over 1.10–1.40 s.
  - The new year fades in over 1.23–1.56 s.
  - m2 enters from m1 by fading in on the tunnel background. m5 leaves for m6 by fading in place.
- **Comets:** 11 streaks, mostly at 238–324° (upward), plus 64°, 114° and 190°, following referencia.md's angle spread. Each is 1.2–5 cqw thick and coloured red → green → blue → cyan → white toward the head. Each runs outward over 4.1–4.9 s, so the head moves about 15 cqw/s; referencia.md gives 58–67 px/s of 402, i.e. 14–17 % of the width a second.
- **Reduce Motion:** with it on, the sketches show the settled slide and the comets stand still (checked with `--force-prefers-reduced-motion`).
- **Text and figures:** unchanged from v4.6. Only the layout and the `que` labels changed.

**Files:**
- Render check: `preview/v45/v47-tunel-cambio.png`. Rows are 0.5 s (old year), 1.17 s (background only), 1.4 s (fading in) and 3 s (settled); columns are m2–m5.
- The edit script: `preview/v45/v47-tunel-edits.py`.

**Not done:**
- The real film doesn't exist yet; these are sketches.
- The comets are drawn by eye, not traced from the clip.
- The guion's timings are not recalculated.

### m3's circle: the recommendation's cover (artifact version 1796450424-7d4b, 5 Dec 2026)

Ricardo chose the CEDHJ suggestion («Keep CEDHJ idea»), so the placeholder became the real cover.

- **Document:** `research/transparency/verification-2026-11-18-cedhj-10-2022/files/cedhj-recomendacion-10-2022-vp.pdf` (public version; gitignored research).
  - Page 1 reads «Recomendación 10/2022».
  - The text file, line 151: «Guadalajara, Jalisco, 14 de febrero de 2022».
  - The list «Autoridades a quien se dirige» has six entries, the last being the SIAPA (matches m3's fuente: «dirigida al SIAPA y otras cinco dependencias»).
  - «plenamente acreditado» is at line 8469 of the text.
  - The page's «Conceptos de violación de derechos humanos» list includes «Al derecho humano al agua y al saneamiento» and «A la protección de la salud», which is m3's claim.
- **Image:** page 1 rendered with `sips` at 1082 × 1400, flattened on white (the PDF page is transparent; the first JPEG came out black), cropped to the top 930 px and scaled to 640 px wide.
  - Saved as `preview/v45/m3-cedhj-10-2022.jpg`; served as `m/cedhj-10-2022.jpg`.
  - It shows as a sheet tilted −5° inside the circle. Render: `preview/v45/v47-m3-portada.png`.
- **Not checked:** whether the CEDHJ logo on the cover needs permission for a video. It is shown as part of a public document, not as our brand.

## v4.8 m4's zoom and blank notes (artifact version 1796450629-bc4e, 5 Dec 2026)

Ricardo on m4: «zoom in to the "tiny" sliver they are not using and show it's almost 300million pesos». Then: «reset the inputs cuz i think some older things slipped through».

**The zoom:**
- **Figure:** 5,479,702,372 − 5,184,059,607 = **295,642,765**, recomputed on 5 Dec from m4's fuente (ASEJ, Informe Individual del SIAPA 2024, p. 67, Tabla 05). The subtraction is ours, not ASEJ's. 5,184,059,607 / 5,479,702,372 = 94.6 % used; 5.4 % unused.
- **«casi 300 millones de pesos»:** a rounding of 295.6 million, ours.
- **Geometry:** the white sliver runs 340.56–360° of the ring. Its middle (350.28°, mid radius 18.25 cqw) is scaled ×5 and moved to the circle's centre, so the white band fills the circle.
- **Labels:** «el 5.4 % que no usó:» above the band, «$295,642,765» on it, «casi 300 millones de pesos» below.
- **Sketch timing** (in the 5 s loop, after the year change): ring until 2.2 s, zoom 2.2–3.0 s, figure fades in 3.0–3.3 s. With Reduce Motion the sketch shows the zoomed end.
- **Render:** `preview/v45/v48-m4-zoom.png` (1.8, 2.6 and 3.5 s, then m5 at 0.5 s showing the zoomed m4 fading out).

**The inputs:**
- **Where notes were kept:** the page stored them in the browser.
  - The note boxes and question answers were under `"guion-wrapped-" + VERSION`, a key that stayed the same between the 4 Dec publishes.
  - The removed slides and the section order were under fixed `-v44` keys.
- **The stale line:** `notasSec()` added «Quitar diapositivas: b4, b5b, b7b, b14» to every send, because those four (removed in v4.5) are still hidden by default.
- **Now:**
  - New keys `guion-wrapped-notas-v48`, `-quitadas-v48` and `-secciones-v48`, so the page opens blank.
  - The four old removals aren't reported. Only new removals are, or a «Regresar diapositivas» line if he restores one.
- **Tested** in headless Chrome: an untouched page sends nothing; one note in m4 sends only the header and that note.
- **Old data:** the old keys stay in his browser but nothing reads them.

## v4.9 sketches match the script (artifact version 1796450917-6a82, 5 Dec 2026)

Ricardo: «sometimes you don't respect the script with what is actually in the images so fix that», then «m5 for example».

**The check:** `comparar-guion-boceto.py` loads the page in headless Chrome and compares each slide's words.
- **Script side:** BEATS `texto` minus the grey `.que` lines.
- **Sketch side:** the frame's words minus tag, footer, footnote, chips and comets.
- **Footnotes:** each footnote is compared with the script's grey lines.
- **Ignored:** bracketed directions.
- **Result:** on v4.8 it flags 9 slides; on v4.9 it flags none, with b1's «Marca» allowed as a direction.

**What differed and what changed (the script is the reference):**
- **m5:** «Para el 2025,» was missing and the figure read «81 %» against the script's «81%». The footnote now reads as the script's: «Ya descontada la inflación. Fuente: estados financieros de cierre del SIAPA, 2018–2025.»
- **m4:** the sentence was shortened. Restored in full: «como anillo al dedo 💍, porque su propio plan 📝 decía que su equipo estaba obsoleto», «de su dinero», «$295 millones de pesos», «🤷‍♂️🤷‍♀️💸». It is set at 3.3 cqw to fit. Footnote as the script: «SIAPA cobró $5,480M y gastó $295M menos. ASEJ, auditoría 2024, p. 67.»
- **m2:** added the colon («del SIAPA:») and the script's grey line «Menos dinero para obras: tubos nuevos…».
- **n1:** the 2025/2026 bar chart (not in the script) is replaced by the script's sentence «En 2025, en los mismos meses, fueron 1,013.»
- **n2:** dropped the caption «Videos de vecinos: …», which wasn't in the script. The footnote gets «(NOM-127)».
- **b3b, b5c, b7, n3:** footnotes were shortened; now as written. n3 adds «39 detenidos según el gobierno; 51 según el Centro Prodh.». The rest of n3's grey text is production notes, not screen text.
- **b5c:** «Las Pintas.*» → «Las Pintas*», «Y el 15» → «y el 15».
- **b7:** added the lead-in «Del 15 de octubre al 19 de noviembre, en SIAPAbot, GuaZap y otros canales:» and «quejas por falta de agua» under the number. Its two logos are now in the accent colour, like b8 and b9.
- **b8:** dropped the caption «Junto al Estadio Jalisco». The script has the stadium as the background photo, which the sketch already shows.
- **b9:** «Sta. Ana» → «Santa Ana»; «¿Está la tuya? Búscala en aguagdl.com».
- **b12b:** every row in full (names, posts, sentences), at 2.9 cqw, plus the footnote «*Lo que cada quien hizo o dijo, según la prensa.»
- **Script changed in two places** (not the sketches), because the sketch carried a source the script lacked:
  - m1 grey line: «*@PabloLemusN en X, 1 nov. 2026.» (the quote's source in m1's fuente, checked 4 Dec).
  - m2 grey line: «*Obra pública (conceptos 6100 y 6200), gasto devengado, 2019 contra 2018, ya descontada la inflación.»

**Long slides:**
- m4: 37 words on screen.
- b12b: about 100 words on screen.
- Both are well over v4's «15 palabras o menos» rule. The script decides; the sketch only shows it.

**Files:**
- Render: `preview/v45/v49-b5c-b7.png`.
- Edit script: `preview/v45/v49-edits.py`.

### m2's photo (artifact version 1796451095-1bf4; credit note 1796451118-94e2, 5 Dec 2026)

- **The photo:** Ricardo sent the Enrique Alfaro photo in chat on 5 Dec (740 × 560). Kept as `preview/v45/m2-alfaro-original.jpg`.
- **The crop:** a 440 px square at (175, 30), scaled to 480 px. Saved as `preview/v45/m2-alfaro.jpg` and served as `m/alfaro.jpg`. It fills m2's circle in place of the dashed placeholder.
- **Credit:** none. Ricardo's call on 5 Dec («No credit needed»). Who took it is not recorded.
- **Checks:** `comparar-guion-boceto.py` still passes (0 slides off). Render: `preview/v45/v49-m2-alfaro.png`.

## v4.10 (5 Dec 2026): n3 in Ricardo's words

Ricardo asked why n3 didn't use his v4.4 words. v4.5 had rewritten every line, including ones the sources didn't require changing. Version 1796451728-feef puts his words back wherever the sources in «n3 claims» support them:

| His v4.4 line | Now | Why |
|---|---|---|
| «La primera mega marcha» | as written | Animal Político, 18 Oct: «Segunda megamarcha» |
| «10 mil personas caminaron de La Minerva a Casa Jalisco por agua limpia.» | as written («Unas» dropped) | Animal Político, 12 Oct: «Alrededor de 10 mil personas marcharon» |
| «La policía usó gas pimienta…» | «La policía usó gas lacrimógeno…» | Both notes say lacrimógeno |
| «…cuando había dicho que la marcha iba a ser segura para niños» | «…y en la marcha había familias con niñas y niños» | Nobody is on record saying it; El Imparcial: «participaron familias con niñas y niños» |
| «Se vio el uso de fuerza excesiva por la policía» | as written, with * «El gobernador lo reconoció: «Hubo uso excesivo de la fuerza»» | Lemus, Animal Político, 15 Oct |
| «11 detenidos fueron torturados en Casa Jalisco» | «detenidos denunciaron golpes dentro de Casa Jalisco», ** «El CEPAD dice que hubo tortura; la CNDH lo investiga» | No source gives 11 or confirms torture; Animal Político, 15 Oct: «presuntas agresiones dentro de Casa Jalisco»; 13 Oct: CEPAD |

- `comparar-guion-boceto.py`: 22 slides checked, 0 flagged.
- Render: `preview/v45/v410-n3.png`. Edit script: `preview/v45/v410-n3-edits.py`.
- Still waiting on Ricardo for sources on who said the march would be safe for children, and on the count of 11.

## v4.11 (5 Dec 2026): Lemus's guarantee at ITESO, and the 11

Published as version 1796452087-464b.

- **«había dicho que la marcha iba a ser segura para niños»:** Ricardo says Lemus said it at ITESO. Two pages support part of that. I read both and archived them in `research/wrapped-2026/`:
  - Salvador Camarena, who did the Radio ITESO interview, in N+'s «Es la Hora de Opinar». The video was uploaded 2026-10-14T03:06Z, which is 13 Oct in Guadalajara (`nmas-camarena-iteso.html`, transcript 06:40–07:22): «saliendo los chavos le preguntan si no los va a reprimir, si les da garantías para la marcha, y les dice que por supuesto»; «Otra estudiante le dice, el domingo garantizas que no nos vas a echar a la policía. Y él dice que garantiza que no va a haber represión.»
  - El Chamuco, 9 Oct (`elchamuco-2026-10-09-iteso.html`): «Lemus respondió que la ciudadanía podría marchar con tranquilidad». The encounter was on Thursday 8 Oct, as Lemus left Camarena's interview.
  - Neither page mentions children. Both are reporters' accounts, not Lemus's words. The slide therefore reads «cuando el gobernador había garantizado que no habría represión», without quotation marks, with the footnote «*Lo contó Salvador Camarena, que lo entrevistó en Radio ITESO el 8 de octubre (N+, 13 oct).»
  - La Jornada, 8 Oct, may carry his own words. curl got a 5.7 KB page (`jornada-2026-10-08-iteso.html`) with no hits; it was not read in a browser.
- **The 11:** Ricardo asked to keep it: «11 detenidos denunciaron golpes dentro de Casa Jalisco». No page read gives 11. The figures that do appear: 39 detained (government), 7 before a judge (Fiscalía, Grupo Animal 13 Oct), and «al menos 10» complaints to the FGR (SDP Noticias, search snippet only, not read in full). The script marks it «[sin fuente todavía para el 11]». It needs a source before the film.
- The video tiles were shrunk to 48cqw and the title to 7.8cqw so the three footnotes fit (`preview/v45/v411-n3.png`). `comparar-guion-boceto.py`: 22 slides, 0 flagged.

## v4.12 (5 Dec 2026): «segura, incluso para las familias»

Published as version 1796452209-cc2d. Ricardo: «i think lemus said it was safe for familias». He was right.

- **Infobae, 11 Oct** (`research/wrapped-2026/infobae-2026-10-11-lemus-derecho.html`), on a message from Lemus «difundido el sábado» (10 Oct): «el mandatario estatal afirmó que giró instrucciones para que la marcha se desarrolle de manera ordenada y segura. Añadió que se trabajará para que incluso las familias que lo deseen puedan acudir de forma tranquila, con respeto a quienes decidan participar.» It adds that on X «habló de garantizar que puedan manifestarse de manera pacífica y segura».
- **ABC Noticias, 11 Oct** (`abc-2026-10-11-ordenada-segura.html`): the video «fue publicado el pasado 10 de octubre». Its headline: «Recuerdan que Pablo Lemus prometió que la marcha en Guadalajara sería 'ordenada y segura'».
- Both pages summarize what he said; neither quotes him word for word. His own words need the video or the X post, which I have not seen.
- **The slide now reads:** «La policía usó gas lacrimógeno cuando el gobernador había dicho que la marcha sería segura, incluso para las familias.* Y llegaron familias con niñas y niños.»
- **The footnote now reads:** «*En un mensaje del 10 de octubre, según Infobae (11 oct). En el ITESO, el 8 de octubre, había garantizado que no habría represión, contó Salvador Camarena (N+, 13 oct).»
- **Checks:** `comparar-guion-boceto.py` flags 0 of 22 slides. Render: `preview/v45/v412-n3.png`.

## v4.13 (5 Dec 2026): n3 without footnotes, four big videos

Published as version 1796452556-18bb. Ricardo asked to:
- remove «Y llegaron familias con niñas y niños»;
- drop the asterisks and the footnote, since sources are listed at the end;
- make the videos bigger, and show the march video (v29044…MP4), the child, and any other pertinent clips.

**Sources slide (b15):** it did not yet list n3's sources. It now adds «Animal Político, 12, 15 y 18 oct 2026 · El Imparcial e Infobae, 11 oct 2026». The sketch adds «Animal Político · El Imparcial · Infobae». These cover what stays on screen:
- Animal Político: 10 mil (12 Oct); «primera» (18 Oct headline); Lemus's «uso excesivo»; golpes in Casa Jalisco (15 Oct).
- El Imparcial: gas lacrimógeno.
- Infobae: «segura, incluso para las familias».

**Off screen now** (still in the slide's notes): the ITESO guarantee (N+), CEPAD, the CNDH and the 39 / 51 detainee counts.

**Tiles:** a 2×2 grid of squares, 76cqw wide. Frames:
- `n3/gas-puerca.jpg`: the attendee's video (`videos/n3-mega-marcha.mp4`) at 11 s, crop 560×560 at (16, 190). Blue gas and the cardboard sign «EL AGUA PUERCA EL GOB…».
- `n3/nino.jpg`: as before. «no son tres», face blurred, Colmena De Mamás watermark, **no permission yet**.
- `n3/policia.jpg`: as before. The attendee's video; shields and water cannon.
- `n3/cubre-cara.jpg`: the attendee's video at 19.5 s, crop 430×430 at (0, 594). A man covers his face in the gas, and his hand and scarf hide most of it.
- Both new crops leave out the TikTok watermark, which carries the uploader's username (neutral credit, as agreed on 4 Dec).

**Not used:** fire trucks (30–31 s), the crowd at the shields (0–8 s) and the compilation's other shots. The compilation includes an older woman being helped after the gas (about 5–6 s), but it has no permission.

**Checks:** `comparar-guion-boceto.py` flags 0 of 22 slides. Render: `preview/v45/v413-n3.png`. The 11 is still marked «[sin fuente todavía para el 11]».

## v4.14 (5 Dec 2026): b15 lists every on-screen source; “ ” instead of « »

Published as version 1796452949-0605. Ricardo asked to bring the closing sources slide up to date («Yes, update b15») and to replace « » with double quotes.

**b15, script and sketch** (one line each, monospace, sketch at 2.9cqw, list in #9a9aa4 so it reads on the «negro» slide; «aguagdl.com» under it in lime):

- SIAPA, oficio DG-135/2026 (amoniaco) y estados financieros 2018–2025
- ASEJ, Informe Individual del SIAPA 2024 · CEDHJ, Recomendación 10/2022
- Transparencia: folios 140279226001293 (SIAPA), 140284626008421 (Guadalajara) y 140292426004981 (Zapopan); Protección Civil de Zapopan, oficio 011300/2026/0150
- rotaciondeserviciosiapa.jalisco.gob.mx (cortes, 40 %)
- El Informador, 23 mar, 21 jun, 6 y 8 oct 2026 · Telediario, 24 jul 2025 y 19 mar 2026
- Animal Político, 12, 15 y 18 oct 2026 · El Imparcial e Infobae, 11 oct 2026
- La Crónica, 12 y 20 oct 2026 · Publimetro, 8 oct 2026 · @PabloLemusN en X, 1 nov 2026
- Publicaciones de vecinos: aguagdl.com/reportes

The added lines come from the slides kept in v4.13: n1, n2, n3, m1–m5, b10 (pipas) and b12b. **Dropped:** N+, Milenio and INEGI, which only sourced b4 and b7b (removed) and m3's 18 %, which is not on screen. Publimetro stays for b13's «Hasta 2,500 litros por segundo menos», which came from removed b5b. The edit script is `preview/v45/v414/edits58.py`.

**Quotes:** in every slide's script text (`BEATS` texto), the sketches (`MOCK`, `Object.assign(MOCK…)`) and the tunnel configs (`TM`), « became “ and » became ”. 0 guillemets are left in screen text. 138 remain in the notes, `fuente` fields, `PREV` and the page's UI, which are not shown in the film.

**Checks:** `comparar-guion-boceto.py` flags 0 of 22 slides. `node --check` passes. Render (m1, b12b, b15; final state): `preview/v45/v414/shot58b.png`.

## v4.15 (5 Dec 2026): b13 line 2 in Ricardo's words

Published as version 1796453060-05a2. Ricardo asked to replace «Hasta 2,500 litros por segundo menos» with «SIAPA recorta la inversion a obra publica»; written with accents («inversión», «pública») in the script and the sketch.

- Source: m2 and m5 (SIAPA's closing financial statements 2018–2025; obra pública, concepts 6100 + 6200, −32.6 % in 2019 and −81 % in 2025 against 2018, after inflation). These are already on b15.
- b15 drops «Publimetro, 8 oct 2026»: it only sourced the 2,500 l/s line, from removed b5b (checked: no other on-screen text cites Publimetro; n3's mention is in its notes).
- Checks: `comparar-guion-boceto.py` flags 0 of 22 slides; `node --check` passes. Render: `preview/v45/v415/shot59.png`. Edit script: `preview/v45/v415/edits59.py`.

## 2026 obra pública: what SIAPA has published (looked up 5 Dec 2026, not used on screen)

Ricardo asked if there is 2026 data or a forecast. Obra pública = concepts 6100 + 6200, as in m2 and m5. All figures are nominal pesos, as SIAPA prints them.

| Period | Spent (devengado) | Source |
|---|---|---|
| 2018, full year | $354,924,968.45 | `research/siapa-gasto` estado analítico 2018 (m2/m5 data) |
| 2025, full year | $95,255,426.65 | same, 2025 closing |
| 1 Jan – 30 Sep 2025 | $8,348,566.96 (6100: $4,523,447.10; 6200: $3,825,119.86) | https://www.siapa.gob.mx/sites/default/files/12_estado_analitico_del_ejercicio_del_presupuesto_de_egresos_por_clasificacion_por_objeto_del_gasto_capitulo_y_concepto_3.pdf, p. 2 (scan; read from the page image) |
| 1 Jan – 30 Sep 2026 | $12,425,550.71 (6100: $8,454,909.02; 6200: $3,970,641.69) | https://www.siapa.gob.mx/sites/default/files/13._eaepe_clasificacion_por_objeto_del_gasto.pdf, p. 2 (scan, PDF created 9 Nov 2026; read from the page image) |

Each chapter's three concepts add up to its printed total in both reports.

- **2026 against 2025, same nine months:** +48.8 % in nominal pesos. 2026 is not lower than 2025 so far.
- **Budget:** the 2026 budget SIAPA sent gives chapter 6000 $466,318,655, all of it in 6300 «Proyectos productivos y acciones de fomento»; 6100 and 6200 were budgeted at $0. That was also true in 2025. By 30 Sep 2026 the modified budget for 6100 + 6200 was $22,966,766.95. Budget files: https://www.siapa.gob.mx/transparencia/presupuesto-de-egresos-anual-2026 (`presupuesto-2026-enviado.cleaned.csv`, `modificacion_presupuestal4_20263_30_sep_2026.csv`).
- **No forecast is possible from these files.** In 2025, 91 % of the year's obra pública was spent after September ($8.3 M by 30 Sep, $95.3 M for the year), and its modified budget grew in the last quarter too.
- Local copies: `research/siapa-gasto/estado-analitico/2026-ene-sep/`, `2025-ene-sep/` and `presupuesto-2026-csv/` (gitignored).

## v4.16 (5 Dec 2026): b13 line 2 with the −81 %

Published as version 1796453984-0a10. At Ricardo's request, line 2 now reads «SIAPA recorta la inversión a obra pública: **−81 %** de 2018 a 2025» in the script and the sketch.

- The figure and its years are m5's: obra pública (6100 + 6200) spent in 2025 against 2018, after inflation, from SIAPA's closing financial statements.
- «de 2018 a 2025» is there because b13 has to read on its own. The 2026 figures above (Jan–Sep, up 48.8 % nominal on 2025's same months) are not a full year and are not used.
- Checks: `comparar-guion-boceto.py` flags 0 of 22 slides; `node --check` passes. Render (b13 beside m5): `preview/v45/v416/shot60.png`.

## v4.17 (5 Dec 2026): obra pública first in b13

Published as version 1796454080-48c4. Ricardo wrote «1. Llegando a 2016 SIAPA recorta…». Asked about the year, he confirmed 2026, and he confirmed moving the line to number 1. It now reads «Llegando a 2026, SIAPA recorta la inversión a obra pública: **−81 %** de 2018 a 2025», with a comma added after the opening phrase.

- Order: obra pública, ammonia, cuts, complaints, Zapopan.
- The source note is renumbered to match (1: m2 and m5; 2: ammonia, January).
- Checks: `comparar-guion-boceto.py` flags 0 of 22 slides; `node --check` passes. Render: `preview/v45/v417/shot61.png`.
