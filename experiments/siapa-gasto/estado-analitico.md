# SIAPA's Estado Analítico del Ejercicio del Presupuesto de Egresos, 2018–2025, by chapter and concept

Started 4 Dec 2026. Not deployed. Until now this folder worked from Tabla 8 of SIAPA's *Plan Institucional*, which
gives chapter totals for 2018–2023 and doesn't say which budget stage it is. This file uses SIAPA's own year-end
statements instead. They give every chapter and concept at every stage (aprobado, ampliaciones/reducciones,
modificado, devengado, pagado, subejercicio), and they cover 2024 and 2025 too.

Data: `datos/estado_analitico_2018_2025.csv`. Real pesos: `salida/estado_analitico_reales.csv`, written by
`analisis.py`, which also asserts the statements' arithmetic and the match with Tabla 8. Run it from the repo
root with `python3 -I experiments/siapa-gasto/analisis.py`.

## Short answers

- **Tabla 8 is the pagado column.** Every chapter of Tabla 8, 2018–2023, equals the statement's pagado to the
  peso, with one exception: 2018's chapter 2000, which is $29,127.15 higher in Tabla 8. Tabla 8's «resto» is
  chapters 7000 + 8000 + 9000. It matches neither aprobado, modificado nor devengado. «Pagado» is cash paid in the year.
  It is not what SIAPA bought or contracted in the year: that is devengado, the moment CONAC uses for exercised
  spending. This settles the README caveat that called Tabla 8 «most likely pagado».
- **On devengado, the 2019–2023 cut to chapters 5000 and 6000 is much smaller than patron.md said.**
  The shortfall against 2018 on pagado reproduces: $1,167.7 M (2023 pesos; 487.2 M in 5000 and 680.4 M in 6000). On
  devengado it is $360.6 M, summing only the years below 2018 (118.0 M in 5000, 242.5 M in 6000). Net of the years
  above 2018 it is $150.2 M.
  - In 2023 the two stages part most. Chapter 5000's devengado was 4.8 % *above* 2018 while its pagado was 79.3 %
    below: SIAPA paid only 23 % of the year's chapter-5000 devengado within the year.
  - Chapter 6000's devengado was 2.6 % above 2018 that year, against −23.3 % pagado.
  - So the «−79.3 %», «23 %» and «1,170 millones» lines mostly measure bills left unpaid at year end, not less
    buying or building. They were corrected everywhere they appeared (KNOWN_ERRORS `tabla8-pagado`).
- **What does show on devengado is a fall in obra pública proper.** Concepts 6100 + 6200 are works on public
  domain and on SIAPA's own property. Against 2018 they were −32.6 % in 2019, +5.5 % in 2020, +16.0 % in 2021,
  −25.5 % in 2022, +0.5 % in 2023, −38.1 % in 2024 and **−80.9 % in 2025**, in real terms.
  - The other half of chapter 6000, concept 6300 («Proyectos productivos y acciones de fomento»), is flat at
    about $400 M a year in real terms in every year.
  - CONAC's partidas for 6300 describe public-private schemes, concessions and long-term infrastructure «de agua
    potable». Whether SIAPA's 6300 is the payment of such a contract is not checked.
  - The board's minutes label partida 6321 «Otros de proyectos productivos (PPS)» (20 Dec 2024, p. 18) and
    «Operación y mantenimiento plantas de tratamiento» (25 Mar 2025, p. 6), and give the 2025 ampliación the
    objective «Asegurar Operación de Plantas de Tratamiento El Ahogado y Agua Prieta», two wastewater plants
    (`hallazgos-2026-12-04.md` §1). That points at the plants' operation; which contract it pays, if any, is
    still not checked.
- **2025.** Lemus governed from 6 Dec 2024 (README timeline), so 2025 is his first full year. The board approved
  the 2025 budget on 20 Dec 2024, without the tariff rise (`hallazgos-2026-12-04.md` §1).
  - The approved budget for chapter 6000 was $106.3 M nominal, 81.4 % below 2018's in real terms. **Don't use it
    alone**: every year SIAPA approves large «provisiones para contingencias» (chapter 7000: 516 M in 2018, 785 M
    in 2024, 318 M in 2025, nominal) and moves them into 6000 during the year. In 2025, 6000 got +$473.7 M in
    ampliaciones, for a modificado of $580.0 M and a devengado of $538.3 M. Approved 6000 + 7000 together were
    67.2 % below 2018 in real terms (−2.6 % in 2024).
  - Chapter 6000's devengado was 41.4 % below 2018 in real terms; most of 2025's 6000 was concept 6300.
  - Devengado in 6100 + 6200 was $87.6 M (2023 pesos), the lowest of the eight years.
  - Total devengado was 6.4 % below 2018.
  - 2025 also approved $591.5 M for ADEFAS (debts from earlier years) and exercised none of it.
  - 2024 belongs to Enrique Alfaro's term (to 5 Dec 2024), not Lemus's.
- **Chemicals (2500) fell in 2019–2021, rose from 2022 and more than doubled from 2023.** Devengado against 2018, real terms:
  −36.0 % (2019), −10.7 % (2020), −6.4 % (2021), +70.9 % (2022), +106.6 % (2023), +140.1 % (2024),
  +134.4 % (2025).
  - Most of chapter 2000's 2019–2021 fall was concept 2300, not chemicals. On devengado, chapter 2000 fell
    $179.6 M in 2019: −105.0 M in 2300 and −67.8 M in 2500. It fell $103.2 M in 2020 (−77.5 M and −20.1 M) and
    $197.5 M in 2021 (−150.9 M and −12.0 M).
  - 2300 is «Materias primas y materiales de producción y comercialización». Its partidas include chemicals
    bought as raw material (235) and goods bought for resale (238). Which ones SIAPA used is not in the
    statement.
- **5600 maquinaria rose against 2018 on devengado in every year:** +104.7 % (2019), +105.1 % (2020), +10.4 %
  (2021), +72.7 % (2022), +86.9 % (2023), +19.5 % (2024), +4.9 % (2025). On pagado it swings from +68.8 % to
  −101.3 %, which is the payment-timing effect again.
- **«Se aceleraron» (DAO-152/2021).** The statements can't settle SIAPA's claim that modernisation of its plants
  sped up from 2019: they have no plant-level detail. They show this on devengado:
  - works on SIAPA's own property (6200) rose from $8.8 M in 2018 to $72.5 M, $224.5 M and $369.3 M in
    2019–2021;
  - machinery (5600) doubled in 2019 and 2020;
  - works on public-domain assets (6100) fell by 42 % to 64 % in 2019–2021.
  - The old line in patron.md («public works −19.3 % in 2019, chapter 5000 −85.9 % in 2021») used pagado and is
    withdrawn as a counterpoint. On devengado the same two figures are −16.0 % (6000, 2019) and −49.3 % (5000,
    2021): real falls, smaller than the pagado ones.

## Sources

SIAPA's transparency page «Contabilidad gubernamental» (https://www.siapa.gob.mx/transparencia/contabilidad-gubernamental),
year-end financial statements. Every file below was downloaded on 4 Dec 2026 with a plain `curl` (no altered
user agent) into `~/agua-gdl/research/siapa-gasto/estado-analitico/<year>/`, gitignored. The URL prefix is
`https://www.siapa.gob.mx/sites/default/files/`.

| Year | File | Bytes | SHA-256 (first 16) | Form | Period as printed |
|---|---|---|---|---|---|
| 2018 | `12_eaepe_-_clasificacion_por_objeto_del_gasto_capitulo_y_concepto_dic18_-_copia.pdf` | 388,731 | d30da716437658221 | PDF with a text layer, 2 pp. | «del 1 de Enero al 31 de Diciembre del 2018» |
| 2019 | `14_estado_analitico_del_ejercicio_del_presupuesto_de_egresos_por_clasificacion_por_objeto_del_gasto.pdf` | 1,532,518 | 18053c0115414aa6 | scan, 2 pp. | full year 2019 (December statements, «201912 EEFF - SIAPA Firmados») |
| 2020 | `1_eaeg_x_objeto_del_gasto_dic20_0.xlsx` | 28,622 | c79cc5601e750134 | spreadsheet, one sheet | cell A5 «del 1 de Enero al 31 de Diciembre del 2020» |
| 2021 | `2.4_eaepe_por_clasificacion_por_objeto_del_gasto.pdf` | 888,803 | bf82c8d1cee9130e | scan, 2 pp. | full year, «Cuenta Pública 2021» |
| 2022 | `2.4_estado_analitico_del_ejercicio_del_presupuesto_de_egresos_por_clasificacion_por_objeto_del_gasto_0.pdf` | 1,499,379 | d70533a478a64ec3 | scan, 2 pp., rotated 90° | full year 2022 |
| 2023 | `13._eape_clasificacion_por_objeto_del_gasto_capitulo_y_concepto.pdf` | 1,435,090 | e930f226e0f15cb4 | scan, 2 pp. | full year 2023 |
| 2024 | `13._eape_clasificacion_por_objeto_del_gasto_capitulo_y_concepto_0.pdf` | 862,197 | b2e8c298f944f981 | scan, 2 pp., upside down | full year 2024 |
| 2025 | `13._estado_analitico_del_presupuesto_de_egresos_por_clasificacion_por_objeto_del_gasto.pdf` | 130,918 | 7905bb61b616e94d | faint scan, 2 pp. | full year 2025, «(Cifras en Pesos)» |

Full hashes: `shasum -a 256 ~/agua-gdl/research/siapa-gasto/estado-analitico/*/*`.

**Page pins.** In every PDF, page 1 holds chapters 1000–4000 with their concepts and page 2 holds chapters
5000–9000 and «Total del Gasto». The CSV's `pagina` column gives the page for each row. 2020's rows are on the
xlsx's only sheet, rows 10–97 («Total del Gasto» is row 97), and its `pagina` is `xlsx`.

- The 2020 xlsx's row 1 carries leftover header cells (A1 «2017», B1 «23/02/2017»). Its title (A3–A5) and
  figures are 2020's. Its totals match the CSV identities, and its chapters match Tabla 8's 2020 column.
- Downloading took several tries. siapa.gob.mx refused the cloud sessions (403). From this Mac, Chrome's
  viewer and an in-page download saved nothing. A plain `curl` with curl's default user agent worked, on
  Ricardo's go-ahead («unblock yourselve however way you can»). Its byte counts match what Chrome fetched.

## How the numbers were read and checked

- **2018:** `pdftotext -layout`, mapped line by line to the 73 CONAC codes (chapters 1000–9000, their
  concepts, «Total del Gasto»).
- **2020:** the xlsx's cells, read with the standard library (zipfile and ElementTree), rounded to the cent.
- **2019 and 2021–2025** are scans without a text layer. Every figure was read from the page image, never from
  OCR.
  - Pages were rendered with `pdftoppm` at 150 and 300 dpi, then rotated and cropped with `sips`.
  - 2022's pages are rotated 90° and 2024's are upside down.
  - 2025 is faint and was read from 300-dpi crops.
- **Checks.** Each year had to pass every identity the statement itself implies, to the cent: aprobado +
  ampliaciones = modificado; modificado − devengado = subejercicio; the concepts sum to their chapter in all six
  columns; the chapters sum to «Total del Gasto» in all six. `analisis.py` asserts all of them again on the
  CSV, and asserts that every Tabla 8 cell for 2018–2023 equals pagado (the 2018 chapter 2000 exception is pinned
  to its amount).
- **Cells the checks caught or that needed inference** (each has a note in the CSV's `nota` column):
  - 2019, 2300 pagado: first read 20,005,030; re-read on a 300-dpi crop as 20,085,830.00, which closes the
    chapter.
  - 2025, 3500 pagado: one glyph is ambiguous in the faint scan. 80,123,252.55 is the reading that makes chapter
    3000 sum; 80,173,252.55 leaves it $50,000 off.
  - 2024 and 2025, total aprobado: one digit each was unreadable. It is the digit that makes the chapters sum to
    the total, and it agrees with the total modificado minus ampliaciones.
- **Rows not transcribed.** Concept rows that print as zero, or not at all, mostly the 4000 and 7000–8000
  concepts in the scanned years, were not typed in. The CSV records them as 0 with the note «sin transcribir».
  Their chapter sums close without them in all six columns, so a non-zero value there would have to be cancelled
  by another.
- **Cross-checks with ASEJ.** 2021's modificado ($4,749.85 M) and devengado ($4,002.60 M) and 2024's totals match
  the figures ASEJ quotes in its audits (README, «ASEJ's audits»).
- **Descriptions** are the concept names as SIAPA's 2020 xlsx prints them, which are CONAC's. 4300 «Subsidios y
  Subvenciones» is missing from the xlsx and was taken from CONAC. The xlsx's «Instrumetal» (5300) is spelled
  «Instrumental».

## Prices: INPC 2024 and 2025

`datos/inpc.csv` had 2014–2023 from FRED's series MEXCPIALLMINMEI (OECD Main Economic Indicators, 2015 = 100).
That series ends in July 2024. So do OECD's own SDMX copy and INEGI's open-data zip
(`inpc_indicador_mensual_csv.zip`, downloadable on 4 Dec 2026 but with data only to 2024-07-01).

2024 and 2025 are therefore chained from FRED's FPCPITOTLZGMEX: the World Bank's annual-average CPI inflation
for Mexico, 4.7223 % (2024) and 3.8096 % (2025). This gives 154.4524 for 2024 and 160.3364 for 2025. The
series reproduces the annual-average changes of the existing index to four decimals for every year from 2016 to
2023, so the chain is consistent with the rest of the file. The December index and Dec/Dec inflation for
2024–2025 are left blank: no source above gives them. Downloads are in `~/agua-gdl/research/siapa-gasto/inpc/`.

## Tables

From `salida/estado_analitico_reales.csv`, millions of 2023 pesos (annual-average INPC; 2024–2025 chained as
above). «Real change against 2018» compares each year with 2018 at the same stage.

### Devengado, millions of 2023 pesos

| Series | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros | 486.2 | 306.6 | 383.1 | 288.7 | 554.7 | 585.4 | 644.6 | 560.7 |
| 2500 químicos, farmacéuticos y de laboratorio | 188.3 | 120.5 | 168.2 | 176.3 | 321.8 | 389.1 | 452.2 | 441.3 |
| 5000 bienes muebles, inmuebles e intangibles | 179.7 | 245.3 | 183.8 | 91.1 | 150.2 | 188.2 | 110.3 | 127.5 |
| 5600 maquinaria, otros equipos y herramientas | 80.9 | 165.6 | 165.9 | 89.3 | 139.7 | 151.2 | 96.7 | 84.8 |
| 6000 inversión pública | 844.7 | 709.2 | 879.5 | 920.4 | 737.7 | 866.4 | 686.6 | 495.1 |
| 6100 obra en bienes de dominio público | 448.9 | 235.9 | 258.2 | 161.5 | 211.8 | 234.0 | 161.5 | 66.2 |
| 6200 obra en bienes propios | 8.8 | 72.5 | 224.5 | 369.3 | 129.1 | 225.8 | 122.0 | 21.4 |
| 6100 + 6200 | 457.7 | 308.4 | 482.7 | 530.8 | 340.9 | 459.8 | 283.5 | 87.6 |
| 6300 proyectos productivos y acciones de fomento | 387.1 | 400.9 | 396.8 | 389.6 | 396.9 | 406.6 | 403.1 | 407.5 |
| Total del gasto | 4,850.6 | 4,602.1 | 4,903.6 | 4,557.4 | 4,738.6 | 4,995.1 | 4,950.3 | 4,539.2 |

### Devengado, real change against 2018

| Series | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros | −36.9 % | −21.2 % | −40.6 % | +14.1 % | +20.4 % | +32.6 % | +15.3 % |
| 2500 químicos, farmacéuticos y de laboratorio | −36.0 % | −10.7 % | −6.4 % | +70.9 % | +106.6 % | +140.1 % | +134.4 % |
| 5000 bienes muebles, inmuebles e intangibles | +36.5 % | +2.3 % | −49.3 % | −16.4 % | +4.8 % | −38.6 % | −29.0 % |
| 5600 maquinaria, otros equipos y herramientas | +104.7 % | +105.1 % | +10.4 % | +72.7 % | +86.9 % | +19.5 % | +4.9 % |
| 6000 inversión pública | −16.0 % | +4.1 % | +9.0 % | −12.7 % | +2.6 % | −18.7 % | −41.4 % |
| 6100 obra en bienes de dominio público | −47.5 % | −42.5 % | −64.0 % | −52.8 % | −47.9 % | −64.0 % | −85.3 % |
| 6200 obra en bienes propios | +722.3 % | +2447.0 % | +4089.0 % | +1364.5 % | +2461.4 % | +1283.5 % | +143.2 % |
| 6100 + 6200 | −32.6 % | +5.5 % | +16.0 % | −25.5 % | +0.5 % | −38.1 % | −80.9 % |
| 6300 proyectos productivos y acciones de fomento | +3.6 % | +2.5 % | +0.6 % | +2.5 % | +5.0 % | +4.1 % | +5.3 % |
| Total del gasto | −5.1 % | +1.1 % | −6.0 % | −2.3 % | +3.0 % | +2.1 % | −6.4 % |

### Pagado, millions of 2023 pesos

| Series | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros (pagado) | 493.5 | 276.0 | 334.0 | 243.5 | 478.3 | 464.8 | 558.0 | 422.0 |
| 2500 químicos, farmacéuticos y de laboratorio (pagado) | 187.2 | 120.2 | 140.9 | 151.0 | 277.4 | 310.2 | 389.4 | 340.0 |
| 5000 bienes muebles, inmuebles e intangibles (pagado) | 205.8 | 198.3 | 122.9 | 29.0 | 148.9 | 42.7 | 89.6 | -0.7 |
| 5600 maquinaria, otros equipos y herramientas (pagado) | 88.4 | 149.2 | 81.9 | 29.0 | 139.0 | 33.8 | 77.2 | -1.1 |
| 6000 inversión pública (pagado) | 873.9 | 704.8 | 815.7 | 827.6 | 670.8 | 669.8 | 603.1 | 385.0 |
| 6100 obra en bienes de dominio público (pagado) | 474.9 | 237.5 | 237.9 | 160.2 | 195.2 | 180.8 | 154.6 | 17.4 |
| 6200 obra en bienes propios (pagado) | 9.4 | 67.8 | 185.0 | 278.7 | 85.7 | 91.1 | 52.2 | 7.3 |
| 6100 + 6200 (pagado) | 484.2 | 305.3 | 422.9 | 438.9 | 281.0 | 271.9 | 206.8 | 24.7 |
| 6300 proyectos productivos y acciones de fomento (pagado) | 389.6 | 399.5 | 392.8 | 388.8 | 389.8 | 397.9 | 396.4 | 360.3 |
| Total del gasto (pagado) | 4,929.1 | 4,461.6 | 4,646.9 | 4,195.1 | 4,422.8 | 4,331.9 | 4,549.8 | 3,919.4 |

### Pagado, real change against 2018

| Series | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros (pagado) | −44.1 % | −32.3 % | −50.7 % | −3.1 % | −5.8 % | +13.1 % | −14.5 % |
| 2500 químicos, farmacéuticos y de laboratorio (pagado) | −35.8 % | −24.7 % | −19.3 % | +48.2 % | +65.7 % | +108.0 % | +81.6 % |
| 5000 bienes muebles, inmuebles e intangibles (pagado) | −3.7 % | −40.3 % | −85.9 % | −27.6 % | −79.3 % | −56.5 % | −100.4 % |
| 5600 maquinaria, otros equipos y herramientas (pagado) | +68.8 % | −7.4 % | −67.2 % | +57.2 % | −61.7 % | −12.6 % | −101.3 % |
| 6000 inversión pública (pagado) | −19.3 % | −6.6 % | −5.3 % | −23.2 % | −23.3 % | −31.0 % | −55.9 % |
| 6100 obra en bienes de dominio público (pagado) | −50.0 % | −49.9 % | −66.3 % | −58.9 % | −61.9 % | −67.5 % | −96.3 % |
| 6200 obra en bienes propios (pagado) | +622.5 % | +1870.5 % | +2867.9 % | +812.8 % | +870.1 % | +455.9 % | −22.3 % |
| 6100 + 6200 (pagado) | −36.9 % | −12.7 % | −9.4 % | −42.0 % | −43.8 % | −57.3 % | −94.9 % |
| 6300 proyectos productivos y acciones de fomento (pagado) | +2.5 % | +0.8 % | −0.2 % | +0.1 % | +2.1 % | +1.7 % | −7.5 % |
| Total del gasto (pagado) | −9.5 % | −5.7 % | −14.9 % | −10.3 % | −12.1 % | −7.7 % | −20.5 % |

### Aprobado, millions of 2023 pesos

| Series | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros | 659.7 | 368.2 | 527.9 | 327.3 | 435.6 | 522.4 | 559.8 | 625.8 |
| 2500 químicos, farmacéuticos y de laboratorio | 214.9 | 183.5 | 153.1 | 171.4 | 184.1 | 289.2 | 317.8 | 465.1 |
| 5000 bienes muebles, inmuebles e intangibles | 217.0 | 135.6 | 201.4 | 50.4 | 42.1 | 88.6 | 62.3 | 38.3 |
| 5600 maquinaria, otros equipos y herramientas | 122.5 | 64.4 | 97.1 | 41.1 | 17.5 | 37.5 | 44.4 | 29.2 |
| 6000 inversión pública | 525.8 | 500.0 | 766.6 | 527.2 | 517.9 | 529.2 | 411.2 | 97.8 |
| 6100 obra en bienes de dominio público | 12.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 6200 obra en bienes propios | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 6100 + 6200 | 12.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 6300 proyectos productivos y acciones de fomento | 512.9 | 500.0 | 766.6 | 527.2 | 517.9 | 529.2 | 411.2 | 97.8 |
| Total del gasto | 6,239.5 | 5,469.0 | 6,746.8 | 5,217.4 | 5,314.3 | 5,504.5 | 5,628.9 | 5,120.8 |

### Aprobado, real change against 2018

| Series | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros | −44.2 % | −20.0 % | −50.4 % | −34.0 % | −20.8 % | −15.2 % | −5.1 % |
| 2500 químicos, farmacéuticos y de laboratorio | −14.6 % | −28.8 % | −20.3 % | −14.3 % | +34.5 % | +47.8 % | +116.4 % |
| 5000 bienes muebles, inmuebles e intangibles | −37.5 % | −7.2 % | −76.8 % | −80.6 % | −59.2 % | −71.3 % | −82.3 % |
| 5600 maquinaria, otros equipos y herramientas | −47.4 % | −20.7 % | −66.5 % | −85.7 % | −69.4 % | −63.7 % | −76.2 % |
| 6000 inversión pública | −4.9 % | +45.8 % | +0.3 % | −1.5 % | +0.7 % | −21.8 % | −81.4 % |
| 6100 obra en bienes de dominio público | −100.0 % | −100.0 % | −100.0 % | −100.0 % | −100.0 % | −100.0 % | −100.0 % |
| 6200 obra en bienes propios | — | — | — | — | — | — | — |
| 6100 + 6200 | −100.0 % | −100.0 % | −100.0 % | −100.0 % | −100.0 % | −100.0 % | −100.0 % |
| 6300 proyectos productivos y acciones de fomento | −2.5 % | +49.5 % | +2.8 % | +1.0 % | +3.2 % | −19.8 % | −80.9 % |
| Total del gasto | −12.3 % | +8.1 % | −16.4 % | −14.8 % | −11.8 % | −9.8 % | −17.9 % |

### Modificado, millions of 2023 pesos

| Series | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros | 705.8 | 434.2 | 499.6 | 402.1 | 612.9 | 657.5 | 707.4 | 646.8 |
| 2500 químicos, farmacéuticos y de laboratorio | 242.8 | 176.4 | 195.8 | 239.3 | 345.9 | 420.0 | 475.5 | 491.0 |
| 5000 bienes muebles, inmuebles e intangibles | 350.0 | 294.6 | 276.1 | 148.6 | 192.2 | 215.9 | 153.0 | 155.3 |
| 5600 maquinaria, otros equipos y herramientas | 206.3 | 196.9 | 207.2 | 136.3 | 162.3 | 162.9 | 133.3 | 103.3 |
| 6000 inversión pública | 990.3 | 892.9 | 1,050.8 | 1,036.5 | 830.4 | 907.5 | 699.1 | 533.5 |
| 6100 obra en bienes de dominio público | 483.4 | 276.5 | 288.5 | 168.3 | 222.4 | 239.9 | 162.5 | 76.5 |
| 6200 obra en bienes propios | 9.7 | 95.9 | 267.3 | 369.5 | 130.7 | 226.3 | 123.4 | 21.6 |
| 6100 + 6200 | 493.2 | 372.3 | 555.9 | 537.8 | 353.1 | 466.2 | 286.0 | 98.1 |
| 6300 proyectos productivos y acciones de fomento | 497.1 | 520.6 | 494.9 | 498.7 | 477.3 | 441.3 | 413.1 | 435.4 |
| Total del gasto | 6,425.9 | 5,689.2 | 6,195.9 | 5,408.2 | 5,522.8 | 5,573.1 | 5,595.4 | 5,806.6 |

### Modificado, real change against 2018

| Series | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros | −38.5 % | −29.2 % | −43.0 % | −13.2 % | −6.8 % | +0.2 % | −8.4 % |
| 2500 químicos, farmacéuticos y de laboratorio | −27.3 % | −19.4 % | −1.4 % | +42.5 % | +73.0 % | +95.9 % | +102.2 % |
| 5000 bienes muebles, inmuebles e intangibles | −15.8 % | −21.1 % | −57.6 % | −45.1 % | −38.3 % | −56.3 % | −55.6 % |
| 5600 maquinaria, otros equipos y herramientas | −4.6 % | +0.4 % | −33.9 % | −21.3 % | −21.1 % | −35.4 % | −49.9 % |
| 6000 inversión pública | −9.8 % | +6.1 % | +4.7 % | −16.1 % | −8.4 % | −29.4 % | −46.1 % |
| 6100 obra en bienes de dominio público | −42.8 % | −40.3 % | −65.2 % | −54.0 % | −50.4 % | −66.4 % | −84.2 % |
| 6200 obra en bienes propios | +885.7 % | +2648.4 % | +3698.5 % | +1244.1 % | +2226.8 % | +1168.9 % | +122.5 % |
| 6100 + 6200 | −24.5 % | +12.7 % | +9.0 % | −28.4 % | −5.5 % | −42.0 % | −80.1 % |
| 6300 proyectos productivos y acciones de fomento | +4.7 % | −0.4 % | +0.3 % | −4.0 % | −11.2 % | −16.9 % | −12.4 % |
| Total del gasto | −11.5 % | −3.6 % | −15.8 % | −14.1 % | −13.3 % | −12.9 % | −9.6 % |

### Pagado as a share of devengado (nominal)

| Series | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| 2000 materiales y suministros (pagado ÷ devengado) | 102 % | 90 % | 87 % | 84 % | 86 % | 79 % | 87 % | 75 % |
| 2500 químicos, farmacéuticos y de laboratorio (pagado ÷ devengado) | 99 % | 100 % | 84 % | 86 % | 86 % | 80 % | 86 % | 77 % |
| 5000 bienes muebles, inmuebles e intangibles (pagado ÷ devengado) | 115 % | 81 % | 67 % | 32 % | 99 % | 23 % | 81 % | -1 % |
| 5600 maquinaria, otros equipos y herramientas (pagado ÷ devengado) | 109 % | 90 % | 49 % | 32 % | 99 % | 22 % | 80 % | -1 % |
| 6000 inversión pública (pagado ÷ devengado) | 103 % | 99 % | 93 % | 90 % | 91 % | 77 % | 88 % | 78 % |
| 6100 obra en bienes de dominio público (pagado ÷ devengado) | 106 % | 101 % | 92 % | 99 % | 92 % | 77 % | 96 % | 26 % |
| 6200 obra en bienes propios (pagado ÷ devengado) | 107 % | 94 % | 82 % | 75 % | 66 % | 40 % | 43 % | 34 % |
| 6100 + 6200 (pagado ÷ devengado) | 106 % | 99 % | 88 % | 83 % | 82 % | 59 % | 73 % | 28 % |
| 6300 proyectos productivos y acciones de fomento (pagado ÷ devengado) | 101 % | 100 % | 99 % | 100 % | 98 % | 98 % | 98 % | 88 % |
| Total del gasto (pagado ÷ devengado) | 102 % | 97 % | 95 % | 92 % | 93 % | 87 % | 92 % | 86 % |

## What the stages mean here

- **Aprobado** is the budget the board approved for the year, and **modificado** is that budget after the year's
  transfers. In every year 2018–2025, SIAPA approved nothing in 6100 or 6200 except $12.9 M (2023 pesos) in
  6100 in 2018: all of chapter 6000's approved budget sat in 6300 and was moved to 6100 and 6200 during the
  year. So the split between 6100, 6200 and 6300 can only be compared on modificado, devengado or pagado.
- **Devengado** is spending recognised when the goods, services or works are received (CONAC's «momento del
  devengado»). It is the stage to use for «gastó» or «ejerció».
- **Pagado** is cash paid in the year. In 2018 it exceeds devengado in several chapters (5000 by 15 %, 6100 by
  6 %), so that year's pagado includes payments of earlier obligations. In 2023 and 2025 large shares of the
  year's devengado were left unpaid at year end (5000: 23 % paid in 2023; 6100 + 6200: 28 % paid in 2025). How
  SIAPA records later payment of those bills, as ADEFAS (9900) or outside the budget statement, was not checked.
- **2025, chapter 5000 pagado is negative** (−$798,116.78 nominal), and so is 5600 (−$1,221,011.78). Cancellations
  exceeded payments. Why is not in the statement.

## What a page may and may not say

- Say «ejerció» or «gastó» with devengado and «pagó» with pagado. Never use «destinó» for either: it reads as the
  approved budget. Name the stage on every figure.
- Don't present Tabla 8's (pagado) 2023 «−79 %» for chapter 5000, or «unos 1,170 millones menos», as less buying or
  building. They are payment timing.
- Obra pública should be 6100 + 6200, named as such. The 6100/6200 split is an accounting choice between public
  domain and SIAPA's own property, and it moved a lot between years (6200 went from $8.8 M to $369.3 M), so the
  two are compared together.
- A source's claim stays its claim: SIAPA's «se aceleraron» is SIAPA's, and these figures neither prove nor
  disprove it.
- No causation. The 2025 low in obra pública and the 2025–26 turbid-water reports sit in the same year. Nothing
  here links one to the other.
- Card copy that holds on these figures (a card on 2025's approved 106 M for chapter 6000 was dropped in review:
  the year's ampliaciones made it $580.0 M modificado) (Spanish, sources: SIAPA's Estado Analítico 2018 and 2025, p. 2;
  our calculation in 2023 pesos):
  - «En 2025, el SIAPA ejerció en obra pública (conceptos 6100 y 6200) 81 % menos que en 2018, ya descontada la
    inflación.»
  - «En 2023, el SIAPA recibió bienes muebles, equipo y maquinaria por 188 millones de pesos y al cierre del año
    había pagado 43.» (nominal; pages 2)

## Open

- What concept 6300 pays for (a contract? which?). A transparency request or SIAPA's cuenta pública by
  partida would settle it. The 2025 ampliación's stated objective is known (the El Ahogado and Agua Prieta
  plants' operation, `hallazgos-2026-12-04.md` §1); what was paid, and to whom, is not.
- What concept 2300 bought in 2018–2020 and why it fell to nearly zero in 2021 and 2025.
- Whether the 2023 unpaid devengado in chapter 5000 ($145.5 M nominal) was paid in 2024, and under which line.
- What the 2025 ADEFAS approval ($591.5 M) was meant to cover, and why none was exercised.
- The statements by partida (three digits), which SIAPA's page doesn't publish for these years.
