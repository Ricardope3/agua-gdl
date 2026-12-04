# SIAPA's spending 2018–2023, the 2019 claim, and @cruizch's data

Not deployed, nothing here is public on the site. Started 4 Dec 2026 from two photographed slides of the
#DatosYTequilas talk by @cruizch (3 Dec 2026): «Ejercicio de egresos vs inflación anualizada» and «Egresos por
capítulo del Clasificador por Objeto del Gasto». In Ricardo's photo the second slide's source line is cut off;
@ZapopanLab's photo of the same slide shows it whole (Sources).

Questions:

1. Where do the two tables come from, and are the slides right?
2. Did SIAPA cut investment from about 2019, and does that line up with a change of government?
3. What of @cruizch's data can Agua GDL use, and how does it cross with Agua GDL's own report lists?

Run from the repo root: `python3 -I experiments/siapa-gasto/analisis.py` (standard library; it imports `fold`
from `pipelines/zapopan_reportes.py`). It reads `datos/` and `web/datos/*-reportes.csv`, writes `salida/` and
prints the summary quoted below. It touches nothing public.

## Short answer

- **Source.** Both slides come from SIAPA's own *Plan Institucional* (2024 edition), PDF page 22, Tabla 8
  «Total, de egresos por cada capítulo de Clasificador por Objeto de Gasto», «Fuente: Elaboración propia, 2024».
  The slide's source URL is the 2024 plan's PDF on plan.jalisco.gob.mx (below). The table covers 2018–2023 only.
- **Two cells on the slides are wrong** (details under «Slide errors»): the slide's 2023 obras públicas figure
  copies the «resto» (9000) column, and its 2021 servicios generales figure copies a typo in the 2024 plan.
- **No «aggressive» cut to public works shows in these tables.** Chapter 6000 (obras públicas) never fell much in
  pesos of each year: between $566 M (2019) and $727 M (2021), against $678 M in 2018. In 2023 pesos it averaged
  15.6 % below 2018 over 2019–2023, and was 23 % below in 2022 and 2023.
- **The deepest fall is in chapter 2000** (materiales y suministros): 44 %, 32 % and 51 % below 2018 in real
  terms in 2019, 2020 and 2021. It was back within 6 % of 2018 by 2022–2023. Which items fell (chemicals,
  fuel, pipe) is not in the table: not checked.
- **Income fell more than spending.** SIAPA's own income (tariffs and fees, Tabla 9) was 15.5 % lower in real
  terms in 2023 than in 2018, and 19–21 % lower in 2021–2022. Total spending was 10.5 % lower on average over
  2019–2023. (Total income falls 18 % by 2023, but the 2023 row has no federal or state figures: not
  comparable.)
- **2018 is the only year before 2019 in the table.** It is also the previous state administration's last year (to 5 Dec 2018). There is no 2013–2017
  or 2024–2025 spending here, so these tables can't show a break *at* 2019, only that 2019–2023 sit below 2018.
- **The party timeline in the question is off.** Movimiento Ciudadano has governed Guadalajara's municipality
  since October 2015 (Wikipedia, not checked against a primary source). What changed in December 2018 was the
  *state* government. SIAPA is a decentralised body of the state executive: the governor or a person he names
  presides over its board, and the governor appoints and removes its director (SIAPA law, arts. 1, 6 and 13).
  So a 2019 break, where there is one, coincides with the start of the 2018–2024 state administration, not with
  a change in Guadalajara's city hall. (Articles as in the CNDH compilation, reforms to 12 Oct 2019; the text in
  force in 2018 and any later reform were not checked.)
- **No corruption finding in what was read, which is not the same as a clearance.** ASEJ's audit of SIAPA's
  2022 accounts says its 53 observations ($519 M) «fueron debidamente atendidas», found no recoveries, and filed
  no criminal complaint because the audit didn't detect conduct that could be criminal. It does document a
  modified budget 18 % above what SIAPA collected, a positive budget balance of $254 M, no annual performance
  report, and management that «no se apegó al criterio de eficiencia» (section below). Other years' audits
  were not found.
- **Nothing here supports causation.** The tables show timing, not why. Agua GDL's rules forbid claiming
  causation and require nonpartisan copy: see «For the "Guadalajara wrapped"».

## Sources

All retrieved 4 Dec 2026. Copies of the PDFs and raw downloads stayed in the session scratchpad, not in the repo.

| Source | What | Where |
|---|---|---|
| SIAPA, *Plan Institucional*, 2024 edition | Tablas 8 (egresos by chapter) and 9 (ingresos by source), 2018–2023, PDF p. 22. Last-Modified 25 Nov 2024. 77 pages. | https://plan.jalisco.gob.mx/wp-content/uploads/2024/11/Sistema-Intermunicipal-de-los-Servicios-de-Agua-Potable-y-Alcantarillado-.pdf |
| SIAPA, *Plan Institucional*, 2022 edition | The same two tables for 2018–2021, PDF p. 22. Last-Modified 28 Feb 2023. | https://plan.jalisco.gob.mx/wp-content/uploads/2022/12/PI-SIAPA-2022-Paginado.pdf |
| OECD Main Economic Indicators via FRED, series MEXCPIALLMINMEI | Mexico's CPI, 2015 = 100, monthly. Its Dec/Dec changes match the slide's «inflación anualizada» column. | https://fred.stlouisfed.org/series/MEXCPIALLMINMEI |
| World Bank, FP.CPI.TOTL (MEX) | Cross-check: the same 2023/2018 ratio of annual averages (1.2895). | https://data.worldbank.org/indicator/FP.CPI.TOTL?locations=MX |
| Ley que crea el OPD SIAPA (CNDH compilation) | Published 24 Dec 2013, last reform incorporated 12 Oct 2019. Arts. 1, 6, 13, 14. | https://aguaysaneamiento.cndh.org.mx/Content/doc/Normatividad/15Ley_OPDPESISAPA_Jal.pdf |
| Ricardo's two photos of the talk, 3 Dec 2026 | The «Ejercicio de egresos vs inflación anualizada» slide (the only source for `datos/charla_2026-12-03.csv`'s inflation, «gasto más inflación» and «variación» columns) and the chapters slide with its source line cut off. Not public. | — |
| @ZapopanLab, 3 Dec 2026 (20:16 Guadalajara) | Three photos of the talk: the chapters slide with its full source URL and the 2023 obras and 2021 servicios cells highlighted, the 2015 vs 2019 map slide, and the «oportunismos partidistas» slide. | https://x.com/ZapopanLab/status/2128674776675754136 |
| @cruizch, April 2026 deck | «Análisis de los reportes por agua sucia o turbia en el área metropolitana de Guadalajara», SIAPA data obtained by transparency. | https://docs.google.com/presentation/d/1rB5dogGXCkj2jdMoBWXn9_CdsnTrO1e3deI2S8Qm5yI/edit |
| @cruizch, July 2026 deck | «Análisis de reportes realizados por ciudadanos al SIAPA», answers to his own online form. | https://docs.google.com/presentation/d/1PmFewLxXicPU-6ShImDYEfySMfHpiT2zebzrkRzM8uo/edit |
| @Jnlomeli, 19 Mar 2026 | SIAPA's transparency answer on turbid-water reports 2025–Jan 2026 (scanned PDF, 7 pages) and a processed sheet. | https://x.com/Jnlomeli/status/2034757143996363255 · PDF https://drive.google.com/file/d/1AHPq-uWsDLcp4l8Ay3VDi6C9qsB8eQE_/view · sheet https://docs.google.com/spreadsheets/d/1WgalgceE1vUISNYq41efu-FZ_W_aBBtOp0SFHLq-84I/edit |
| Wikipedia (es) | Terms of office: Jalisco's governors (Sandoval, Alfaro, Lemus) and Guadalajara's mayors. Not primary. | revisions 176151414 (Alfaro), 175964793 (Sandoval), 176453297 (Lemus) |

INEGI's own INPC files would be the primary source for prices, but on 4 Dec 2026 its open-data zip answered
«Esta liga ya no existe». siapa.gob.mx (its transparency budget pages) sits behind a firewall that refused this
session.

## Files

| File | What |
|---|---|
| `datos/egresos_pi2024.csv` | Tabla 8 of the 2024 plan, as printed, pesos. The 2023 cell of chapter 4000 is blank in the source (checked on the page image), so it is blank here. |
| `datos/egresos_pi2022.csv` | Tabla 8 of the 2022 plan (2018–2021), as printed. |
| `datos/ingresos_pi2024.csv`, `datos/ingresos_pi2022.csv` | Tabla 9 of each plan, as printed. 2023's federal and state cells are blank in the source. |
| `datos/charla_2026-12-03.csv` | The two slides' figures as shown, millions of pesos, including the slide's «gasto más inflación» and «variación» for chapters 2000 and 3000. Two of its cells are the slide errors below. |
| `datos/inpc.csv` | Annual-average and December index (2015 = 100), Dec/Dec and average inflation, 2014–2023, from FRED. |
| `datos/reportes_turbia_anual.csv` | Colonias and reports of «agua sucia o turbia» per period, as the April deck's table gives them. The 2015 to Jan–Jun 2023 rows sum to the deck's 10,565 records. |
| `datos/turbia_2025_2026.csv` | The processed sheet of SIAPA's 2025–Jan 2026 answer: 843 rows (colonia, reports, month, year, municipio). |
| `datos/cruizch_posts_agua.csv` | 119 posts by @cruizch about water, 8 Nov 2021 to 3 Dec 2026: date (UTC), link, photo count and the first 240 characters. An index for finding things, not a quote source: quote from the post itself. |
| `analisis.py` | The analysis. |
| `salida/egresos_reales.csv` | Every chapter, total and income per year, nominal and in 2023 pesos, with each chapter's share of spending. |
| `salida/charla_vs_fuente.csv` | Each slide cell against the 2024 plan and the corrected value, with a note where they differ. |
| `salida/turbia_vs_faltadeagua.csv` | Each turbid-water colonia (2025–Jan 2026) with its rows in Agua GDL's Guadalajara and Zapopan «Falta de agua» lists. |
| `salida/encuesta_16nov_vs_faltadeagua.csv` | The colonias of @cruizch's 16 Nov 2026 survey thread with their rows in the same lists. |

## Spending, corrected and in real terms

Millions of 2023 pesos (annual-average INPC). 2021's chapter 3000 is the 2022 plan's figure (see «Slide errors»).
Every other 2018–2021 cell is the same in both editions, which `analisis.py` asserts.

| Year | 1000 personal | 2000 materiales | 3000 servicios | 4000 transf. | 5000 bienes | 6000 obras | 9000 resto | Total | Ingresos |
|---|---|---|---|---|---|---|---|---|---|
| 2018 | 1,440.5 | 493.6 | 1,511.0 | 0.0 | 205.8 | 873.9 | 404.5 | 4,929.2 | 5,658.3 |
| 2019 | 1,395.0 | 276.0 | 1,487.9 | 0.0 | 198.3 | 704.8 | 399.7 | 4,461.6 | 5,386.6 |
| 2020 | 1,435.1 | 334.0 | 1,630.9 | 5.2 | 122.9 | 815.7 | 303.1 | 4,646.9 | 5,096.4 |
| 2021 | 1,420.6 | 243.5 | 1,414.1 | 11.1 | 29.0 | 827.6 | 249.1 | 4,195.1 | 4,621.3 |
| 2022 | 1,349.9 | 478.3 | 1,400.6 | 71.9 | 148.9 | 670.8 | 302.6 | 4,422.8 | 4,691.0 |
| 2023 | 1,411.3 | 464.8 | 1,369.0 | — | 42.7 | 669.8 | 374.3 | 4,331.9 | 4,638.7 |

2023's chapter 4000 is blank in the source (`salida/` writes 0), so 2023's total leaves it out; it was $68 M
in 2022. 2023's income is own income only: its federal and state cells are blank.

Change against 2018, real terms:

| Series | 2019 | 2020 | 2021 | 2022 | 2023 | Mean 2019–2023 |
|---|---|---|---|---|---|---|
| 2000 materiales y suministros | −44.1 % | −32.3 % | −50.7 % | −3.1 % | −5.8 % | −27.2 % |
| 6000 obras públicas | −19.3 % | −6.6 % | −5.3 % | −23.2 % | −23.3 % | −15.6 % |
| Total egresos | −9.5 % | −5.7 % | −14.9 % | −10.3 % | −12.1 % | −10.5 % |
| Total ingresos (Tabla 9) | −4.8 % | −9.9 % | −18.3 % | −17.1 % | −18.0 %* | −13.6 % |
| Ingresos propios (Tabla 9) | −4.8 % | −11.2 % | −21.1 % | −19.4 % | −15.5 % | −14.4 % |

\* Not like-for-like: 2023 has no federal or state figures.

Nominal 6000, as printed: 677.7 (2018), 566.5, 677.9, 726.9, 635.6, 669.8 (2023), millions.

What the plan itself says under the table (2024 edition): «En los últimos 6 años, en promedio, el 31% de los
egresos del SIAPA se han concentrado en el personal y el 33% en sus servicios generales.»

Caveats:

- The plan doesn't say whether Tabla 8 is the approved, modified or exercised budget. For 2022 its chapters sum
  to $4,191.15 M, which is neither the devengado ($4,490.33 M) nor the pagado ($4,095.60 M) that ASEJ's audit
  gives for that year (next section). Treat Tabla 8 as SIAPA's own figure, not audited spending. Tabla 9's 2022
  total, $4,445,295,403, does match ASEJ's «ingresos recaudados» ($4,445.30 M).
- Chapter 6000 is public works, not all investment: some capital spending sits in 5000 (bienes muebles e
  inmuebles), and some maintenance in 2000 and 3000. «Investment» on any page should name the chapter.
- Tabla 9's income is almost all SIAPA's own (tariffs and fees): 2018 own income was $4,255 M of $4,388 M. Its
  fall is a fall in what SIAPA collected, in real terms. Nothing here says why.
- Inflation: real values use the annual-average index. The Dec/Dec rate gives nearly the same result (next
  section).

## ASEJ's audit of SIAPA's 2022 accounts

The Auditoría Superior del Estado de Jalisco's *Informe Individual* of SIAPA for 2022 (60 pages, folio 1188/2024,
retrieved 4 Dec 2026):
https://www.asej.gob.mx/transparencia_asej/sites/default/files/informes_finales/Sistema%20Intermunicipal%20de%20los%20Servicios%20de%20Agua%20Potable%20y%20Alcantarillado%20(SIAPA)%202022.pdf
The same URL with other years answers 404; the other years' reports were not found.

- **Budget against income** (result 1): modified budget $5,233.51 M; devengado $4,490.33 M; ingresos recaudados
  $4,445.30 M. ASEJ: «la razón de ajuste entre el presupuesto modificado y los ingresos recaudados fue de 1.18
  […] Esto implica que no se mantuvo ajuste entre la programación del gasto y los ingresos recaudados.» Under the
  Ley de Disciplina Financiera format, SIAPA collected $4,349.74 M and paid $4,095.60 M: «un balance
  presupuestario positivo por el orden de $254.14 millones de pesos». ASEJ recommends better planning,
  programming and budgeting.
- **Observations**: «Se formularon en total 53 (cincuenta y tres) observaciones». 28 in the financial audit for
  $399,974,899.59 and 25 in the public-works audit for $118,953,839.31, and in both cases the report says the
  observations «fueron debidamente atendidas». 23 of the 28 financial ones are payments first observed «sin contar con
  los soportes documentales que aclaren y justifiquen dichas erogaciones» (e.g. result 10, «Otros productos
  químicos», $17,552,314.07). The public-works ones include works whose papers didn't let ASEJ verify how they
  were awarded, contracted and finished (e.g. result 36, «Rehabilitación de socavones y líneas de alcantarillado
  área sector Hidalgo», $11,417,633.98). Result by result, the report says what SIAPA then sent gave «elementos
  de prueba suficientes» (or «suficiente») to clear the observation: 52 times.
- **No recoveries, no responsibility, no criminal complaint**: «No se determina la existencia de recuperaciones
  operadas»; «De los resultados del análisis presupuestal, no se advierten inconsistencias que pudieran derivar en
  la determinación de las responsabilidades administrativas»; «no se presentaron denuncias penales […] en virtud de que […] no se advirtieron
  irregularidades o inconsistencias que pudieran constituir conductas delictivas».
- **Performance** (results 55–57): efficacy 63 %; «la gestión se apegó al criterio de eficacia, sin embargo no se
  apegó al criterio de eficiencia y se aproximó razonablemente al criterio de economía». Result 56: «en la Cuenta
  Pública 2022 no se presentó el Informe Anual de Desempeño en la Gestión previsto en el artículo 36 […] y
  tampoco se incluyen indicadores de resultados.»

This is not a finding that there was no corruption: ASEJ says what its audit didn't detect, in one year. What it
does document: a modified budget 18 % above what SIAPA collected, a positive budget balance of $254 M (collected
minus paid), no annual performance report, and management that met efficacy, «se aproximó razonablemente» to
economy and «no se apegó al criterio de eficiencia». Each of those can be said with this link; «corrupción»
can't.

## Slide errors

`salida/charla_vs_fuente.csv` compares the slides' 39 chapter figures with the source. 37 match both editions
of the plan to 0.01 M. Two don't:

1. **2023, chapter 6000 (obras públicas): the slide shows $374.32 M; the plan's table gives $669,833,007.** The
   slide's figure is the 2023 «resto de los capítulos» (9000) cell, $374,323,162, which the slide also shows in
   its own column. A copying error in the slide, so the slide's 2023 public-works fall (−45 % nominal against
   2018) is an error: the source gives −1.2 % nominal, −23.3 % real. The ZapopanLab photo shows the same slide
   with this cell highlighted, and the 2021 servicios cell too.
2. **2021, chapter 3000 (servicios generales): the 2022 plan gives $1,241.96 M; the slide shows $241.96 M,**
   **copying a typo in the 2024 plan.** The 2022 plan prints $1,241,957,731 for the same cell; every other
   2018–2021 cell agrees between the editions, and the 2024 plan's own text puts servicios generales at a third of spending. Against the slide's own
   inflation-adjusted 2018 figure for 2021 ($1,302.93 M), the slide's typo makes the chapter 81 % lower; the
   2022 plan's figure makes it 4.7 % lower (nominally 6.0 % above 2018's $1,171.78 M).

Both are guarded by `KNOWN_ERRORS` in `pipelines/copy_rules.py` (`siapa-obras-2023`, `siapa-servicios-2021`), so
`scripts/check_known_errors.py` fails if either figure reaches a page as a public-works or servicios figure.

**The slide's inflation method.** «Gasto más inflación» grows 2018's figure by each *previous* year's Dec/Dec
inflation (2019 = 2018 × 1.0483, 2018's rate). That lags prices by a year. It barely changes the result for
chapter 2000:

| Year | Slide method | Its change | Annual-average INPC | Its change | Slide printed |
|---|---|---|---|---|---|
| 2019 | 401.24 | −44.72 % | 396.67 | −44.09 % | 401.24 (−44.72 %) |
| 2020 | 412.59 | −32.73 % | 410.14 | −32.33 % | 412.54 (−32.73 %) |
| 2021 | 425.59 | −49.75 % | 433.48 | −50.66 % | 425.59 (−49.73 %) |
| 2022 | 456.91 | −0.80 % | 467.71 | −3.09 % | 456.91 (−0.80 %) |
| 2023 | 492.65 | −5.65 % | 493.56 | −5.82 % | 492.65 (−5.65 %) |

(The slide's 2020 and 2021 figures differ from the recomputed ones in the second decimal: rounding.)

## What the 2019 claim does and doesn't support

What @cruizch actually claims, in his words:

- 13 Apr 2026, presenting the April deck: «reportes por agua sucia o turbia al @siapagdl de enero de 2015 a
  junio de 2023 y de enero de 2025 a enero de 2026» (https://x.com/cruizch/status/2043697099540209831). The
  deck: «La administración 2018-2024 presentó +28.61% reportes promedio por mes en comparación con la
  administración 2013-2018», and «2019, de la administración 2018-2024, ha sido el peor de los últimos 10 años
  analizados con el mayor número de reportes (1,886) y colonias afectadas (312)».
- 10 Sep 2026: «administración estatal 2018-2024 aceleró declive del SIAPA»
  (https://x.com/cruizch/status/2098078249339301922), quoting a report by @JPMS79 that NTR covered, which
  @JPMS79 describes as «sobre el deterioro progresivo que ha sufrido el sistema antiguo de conducción y que se
  aceleró durante la gestión de Enrique Alfaro» (https://x.com/JPMS79/status/2098054103750381977). That report
  was not read here.
- 6 Oct 2026: «cuando las instituciones públicas son agencias de colocación, sin importar el color, llegamos a
  esto» (https://x.com/cruizch/status/2107580973491560557).
- 11 Oct 2026, thread: «La razón es el cambio de administración y las decisiones técnicas y políticas que
  afectaron al organismo» (https://x.com/cruizch/status/2109299263402635662).
- The talk, 3 Dec 2026, slide: «El tema del agua es crítico, técnico y político: no de narrativas u
  oportunismos partidistas» (ZapopanLab photo). ZapopanLab's summary of the talk, in its words: «Lo vincula con
  cambios institucionales entre 2015 y 2019. Con un punto álgido a partir del 2019. Es decir la toma de
  decisiones, falta de infraestructura, la corrupción han sido un gran impulsor del problema del #agua». No
  document read here shows corruption (see ASEJ above).

None of the 119 indexed posts says SIAPA cut investment; the spending argument comes from the talk's slides. His
claims are about the **state** administration 2018–2024, and he frames them as non-partisan.

What the data supports:

- Spending on chapters 2000 and 6000, total spending and income were lower in real terms in every year
  2019–2023 than in 2018, by SIAPA's own table.
- Turbid-water reports per year peaked in 2019 (1,886) and 2020 (1,788) in @cruizch's tally of SIAPA's
  transparency data, against 1,294 in 2018. 2016 had 1,393.
- By law the governor presides over SIAPA's board, with a casting vote, and appoints and removes its director
  (arts. 6 and 13); the board also seats the four municipios and others.

What it doesn't support:

- That anyone «aggressively» cut public works: 6000's nominal figure stayed within 566–727 M, and its real fall
  is 5–23 %.
- That spending caused the reports, or the shortage. Two short series moving together over six years, with one
  base year, can't carry that. Reports aren't water quality either: they depend on how SIAPA takes and logs them.
- That a party caused anything, or that the change was in Guadalajara's city hall.

## Political and legal timeline

| When | What | Source |
|---|---|---|
| 1 Mar 2013 – 5 Dec 2018 | Aristóteles Sandoval (PRI), governor of Jalisco | Wikipedia es, rev 175964793 |
| 24 Dec 2013 | Law creating SIAPA as an OPD of the state executive published | CNDH compilation |
| 1 Oct 2015 | Enrique Alfaro (MC) takes office as mayor of Guadalajara; leave of absence 17 Dec 2017 | Wikipedia es, rev 176151414 |
| 2015–2021 | Pablo Lemus (MC), mayor of Zapopan | Wikipedia es, rev 176453297 |
| 6 Dec 2018 – 2024 | Enrique Alfaro (MC), governor of Jalisco | Wikipedia es, rev 176151414 |
| 12 Oct 2019 | Last reform the CNDH compilation incorporates | CNDH compilation |
| 2021–2023 | Pablo Lemus, mayor of Guadalajara | Wikipedia es, rev 176453297 |
| 6 Dec 2024 | Pablo Lemus, governor of Jalisco | Wikipedia es, rev 176453297 |

Tlaquepaque's and Tonalá's mayors and SIAPA's directors by year: not checked.

The SIAPA law (CNDH compilation):

- Art. 1: SIAPA is an «organismo público descentralizado del Poder Ejecutivo del Estado de Jalisco».
- Art. 6: «La Junta de Gobierno estará integrada por: I. Un Presidente que será el Gobernador del Estado o la
  persona que éste designe y tendrá voto de calidad en caso de empate». Its section III seats one representative
  each of Guadalajara, Zapopan, San Pedro Tlaquepaque and Tonalá, and nine of state agencies (General de Gobierno
  1, Infraestructura y Obra Pública 1, Medio Ambiente y Desarrollo Territorial 2, Administración 2, Hacienda
  Pública 1, Comisión Estatal del Agua 2), besides neighbourhood, university and business members.
- Art. 13: «Corresponde al titular del Poder Ejecutivo del Estado designar y remover al Director General del
  Organismo.»
- Art. 14, VII: the director presents the budget to the board.

## For the «Guadalajara wrapped»

Agua GDL's rules (AGENTS.md: nonpartisan; every claim links its source; a source's claim stays its claim;
never causation) rule out «Movimiento Ciudadano lowered investment and caused the crisis». The documents don't
show it. What a card can say, each line with its link:

- «Según el propio SIAPA, en 2022 y 2023 gastó en obra pública 23 % menos que en 2018, ya descontada la
  inflación.» Link: the 2024 plan, p. 22. Name the chapter (6000, obras públicas).
- «En 2019, 2020 y 2021 el gasto en materiales y suministros cayó entre 32 % y 51 % frente a 2018, en términos
  reales.»
- «El SIAPA depende del Gobierno de Jalisco: el gobernador preside su Junta de Gobierno y nombra a su director
  (Ley del SIAPA, arts. 6 y 13).» Then the period, by state administration: «2018–2024».
- Attribute @cruizch's analysis as his: «Un análisis de @cruizch con datos del SIAPA obtenidos por transparencia
  cuenta 1,886 reportes por agua sucia o turbia en 2019, el año con más reportes desde 2015.» Whether to credit
  him by name, and to ask him first, is Ricardo's call.

Don't use: the slide's 2023 obras figure or its 2021 servicios figure (errors above), «recortó agresivamente»,
any causal verb (provocó, causó, por culpa de), or a party name as the subject of a spending sentence.

## Cross-reference with Agua GDL's data

`cruza()` joins colonias by folded name within the municipio. Caveats first:

- Different things: SIAPA's list counts turbid- or dirty-water reports; Agua GDL's lists count «Falta de agua»
  reports. Different periods too: 2025–Jan 2026 against Oct–Nov 2026.
- The join is by name only; a colonia can be spelled differently in the two lists, or two colonias can share a
  name.
- Agua GDL's Guadalajara and Zapopan lists overlap with SIAPA's own (`pipelines/siapabot_reportes.py`): counts
  are given per list and never added. Tlaquepaque and Tonalá have no list of their own; the Guadalajara list has
  39 Tlaquepaque and 5 Tonalá rows (`cruza()` drops «San Pedro»), and none of them matches a turbid-water colonia
  by name.
- A colonia absent from a list didn't necessarily have water: silence never means the water returned.

Results:

- 409 (municipio, colonia) pairs in the turbid-water sheet. 247 appear in one of Agua GDL's lists by name:
  Guadalajara 148 of 167, Zapopan 99 of 159, Tlaquepaque 0 of 48, Tonalá 0 of 35.
- Every colonia in Guadalajara and Zapopan with 10 or more turbid-water reports (turbid reports; rows in the
  Guadalajara list; rows in the Zapopan list): Jardines del Country 19; 23; 0. Residencial La Estancia
  (Zapopan) 18; 0; 173. Alcalde Barranquitas 16; 51; 0. Jardines Alcalde 15; 48; 0. Infonavit Miravalle 13;
  39; 0. Residencial Moctezuma (Zapopan) 13; 0; 58. El Colli Urbano (Zapopan) 12; 0; 0. Jardines de la Paz 12;
  28; 0. Independencia 10; 96; 0. Centro Barranquitas 10; 73; 0. Ciudad del Tepeyac (Zapopan) 10; 0; 0. Oblatos
  10; 193; 0. Residencial Juan Manuel 10; 1; 0. The rest are Guadalajara's. Full list in `salida/`.
- The 16 Nov 2026 survey thread (https://x.com/cruizch/status/2122435011785937203, names in posts 2 and 3:
  https://x.com/cruizch/status/2122435016903016758, https://x.com/cruizch/status/2122435019750912443) names 9
  colonias «sin agua desde antes de los tandeos de SIAPA principalmente en Zapopan» and 5 «desde el cambio en
  esta estrategia principalmente en Guadalajara». It gives no municipio per colonia, so each name is looked up
  in both lists (`salida/encuesta_16nov_vs_faltadeagua.csv`). 13 of 14 have rows in at least one list. Two of
  the nine «principalmente en Zapopan» ones, Balcones del Cuatro (43) and El Álamo (5), have rows only in the
  Guadalajara list. Paisajes del Tesoro has none under that spelling. The thread writes «Cuahutémoc»; the lists write
  CUAUHTEMOC (`GRAFIA`). The survey is his own online form and not a sample: never cite its counts as
  representative.

What Agua GDL could use from this:

- A lead list: turbid-water colonias with many SIAPA reports and none of our own could be checked in the next
  `/barrido-noticias`.
- Context on /promesas or No cuadra, only through SIAPA's own documents (the plan's tables), never through the
  cross-reference.

## Inventory of @cruizch's material

- April 2026 deck (above): SIAPA's turbid-water reports Jan 2015 – Jun 2023 (10,565 records, 8,321 of them
  placed in a colonia and municipio) and 2025 – Jan 2026, by year, month and colonia, with maps. The yearly
  counts are in `datos/reportes_turbia_anual.csv`. The record-level 2015–2023 data was not found published; only
  the deck's tables and maps.
- July 2026 deck (above): answers to his form for reports to SIAPA (https://forms.gle/skvauBQwJWyzfjMt9, posted
  26 Jun 2026). Self-selected.
- 23 Jul 2026: a Drive folder with COPRISJAL sampling data, asking why sample locations aren't reported
  (https://x.com/cruizch/status/2080352155353956583). Not opened here.
- 16 Nov 2026 survey thread (above).
- 3 Dec 2026 talk (#DatosYTequilas): the two spending slides, the 2015 vs 2019 map slide (198 vs 312 colonias)
  and the «oportunismos partidistas» slide.
- Posts by year in `datos/cruizch_posts_agua.csv`: 2021 3, 2022 8, 2023 2, 2025 7, 2026 99.

## Open items

- Spending before 2018 and after 2023: SIAPA's cuenta pública or presupuesto pages (siapa.gob.mx/transparencia/
  presupuesto-y-contabilidad-siapa, blocked here) and ASEJ's reports for other years (not at the 2022 report's
  URL pattern). Without 2013–2017 there is no pre-2019 trend. A PNT request to SIAPA for its Estado Analítico
  del Ejercicio del Presupuesto de Egresos por capítulo, 2013–2025 (approved, modified, devengado, pagado),
  would settle both this and the next item.
- What Tabla 8 measures: for 2022 it matches neither ASEJ's devengado nor its pagado.
- Which items in chapter 2000 fell in 2019–2021.
- The 2025–Jan 2026 sheet sums to 1,083 reports (1,011 in 2025, 72 in Jan 2026) over 789 and 54 rows (467 and 54 distinct colonias),
  but the April deck says 821 reports from 267 colonias in 2025 and 57 from 40 in Jan 2026. Unreconciled: read the
  scanned PDF's own totals before using either.
- Terms of office come from Wikipedia; check them against the Periódico Oficial before publishing a date.
- Tlaquepaque and Tonalá mayors; SIAPA's directors general by year.
- @JPMS79's report on the old conduction system: not read.
