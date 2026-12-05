# SIAPA's spending 2018–2025, the 2019 claim, and @cruizch's data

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

`hallazgos-2026-12-04.md` adds two findings from SIAPA's own 2025 files: a $5.2 M move out of chapter 7000
that no published budget modification records, and the OIC's audit of chemicals tender SIAPA-SP-10065767-2024.

## Short answer

- **Source.** Both slides come from SIAPA's own *Plan Institucional* (2024 edition), PDF page 22, Tabla 8
  «Total, de egresos por cada capítulo de Clasificador por Objeto de Gasto», «Fuente: Elaboración propia, 2024».
  The slide's source URL is the 2024 plan's PDF on plan.jalisco.gob.mx (below). The table covers 2018–2023 only.
- **Two cells on the slides are wrong** (details under «Slide errors»): the slide's 2023 obras públicas figure
  copies the «resto» (9000) column, and its 2021 servicios generales figure copies a typo in the 2024 plan.
- **Tabla 8 is what SIAPA paid in the year (pagado), and that changes the reading.** SIAPA's year-end statements
  by chapter and concept, 2018–2025, are in `estado-analitico.md`. Every Tabla 8 chapter, 2018–2023, equals their
  pagado to the peso (one 2018 cell differs by $29,127.15).
  - Pagado swings with bills left unpaid at year end, so the analysis now uses devengado: what SIAPA received
    and owed for in the year.
  - On pagado, chapter 6000 averaged 15.6 % below 2018 over 2019–2023 and was 23 % below in 2022 and 2023. On
    devengado it was −16.0 %, +4.1 %, +9.0 %, −12.7 % and +2.6 % in 2019–2023, then −18.7 % (2024) and
    −41.4 % (2025).
- **No «aggressive» cut to public works shows for 2019–2023; 2025 is different.** Obra pública proper, concepts
  6100 + 6200 on devengado, was below 2018 in 2019 (−32.6 %) and 2022 (−25.5 %). It was at or above 2018 in 2020,
  2021 and 2023. Then it fell 38.1 % in 2024 and 80.9 % in 2025, to $87.6 M (2023 pesos), the lowest of the
  eight years. Chapter 6000 as a whole (6300 included) was 41.4 % below 2018 on devengado in 2025. Its approved
  budget, $106.3 M, is misleading alone: $473.7 M was added during the year (`estado-analitico.md`).
- **The deepest 2019–2021 fall is in chapter 2000** (materiales y suministros). On pagado (Tabla 8) it was 44 %,
  32 % and 51 % below 2018 in real terms in 2019, 2020 and 2021. On devengado it was 37 %, 21 % and 41 % below.
  - Most of the fall was concept 2300 (materias primas), not chemicals.
  - Treatment chemicals (2500, devengado) were 36.0 %, 10.7 % and 6.4 % below 2018 in 2019–2021. From 2022 they
    were 71 % to 140 % above it.
  - ASEJ's chemical costs for 2021–2023 come within 1–4 % of concept 2500's devengado.
  - Details in `estado-analitico.md` and `capitulos-y-calidad.md`.
- **Income fell more than spending.** SIAPA's own income (tariffs and fees, Tabla 9) was 15.5 % lower in real
  terms in 2023 than in 2018, and 19–21 % lower in 2021–2022. Total spending was 10.5 % lower on average over
  2019–2023. (Total income falls 18 % by 2023, but the 2023 row has no federal or state figures: not
  comparable.)
- **2018 is the only year before 2019 here.** It is also the previous state administration's last year (to 5
  Dec 2018). There is no 2013–2017 spending, so these figures can't show a break *at* 2019. 2024 and 2025 come
  from the year-end statements (`estado-analitico.md`), not from Tabla 8.
- **The party timeline in the question is off.** Movimiento Ciudadano has governed Guadalajara's municipality
  since October 2015 (Wikipedia, not checked against a primary source). What changed in December 2018 was the
  *state* government. SIAPA is a decentralised body of the state executive: the governor or a person he names
  presides over its board, and the governor appoints and removes its director (SIAPA law, arts. 1, 6 and 13).
  So a 2019 break, where there is one, coincides with the start of the 2018–2024 state administration, not with
  a change in Guadalajara's city hall. The CNDH compilation lists a single reform between 2013 and 12 Oct 2019
  (decree 27369, art. 6 III h), from which we infer that arts. 1, 6 I and 13's appointment power read the same in
  2018 (the 2018 text itself was not read). Art. 13's requirements for the director were reformed later; the power
  to appoint and remove stayed («The SIAPA law», under «Political and legal timeline»).
- **No corruption finding in what was read, which is not the same as a clearance.** ASEJ's financial audits of
  SIAPA for 2021, 2022 and 2023 each say every observation was attended (cleared on SIAPA's answers: papers and,
  in some cases, refunds; not proof that anything was fixed), and each says no criminal complaint was
  filed because the audit didn't detect conduct that could be criminal. **2024 is different** (found later on
  4 Dec 2026): three results stood, all in 1 Jan – 5 Dec 2024, with a «probable daño» of $195,556,461.41
  (users' debts with no documented collection action during 2024, meters with no evidence of where they were
  installed, deficient pumping works), sent for administrative investigation; still no criminal complaint
  (`en-contra.md`, B11). 2021 and 2022
  had no recoveries; 2023 had $278,906.10, the same amount ASEJ observed in one work for deficient execution.
  What they do document: budgets modified 17–18 % above what SIAPA collected (2021, 2022), a 16 % underspend in
  2021 that ASEJ calls «un desempeño crítico en el ejercicio del gasto» (in a report that still concludes «su
  manejo es aceptable»), no annual performance report in 2021 or 2022, and a 2023 performance audit with seven recommendations, among them reports attended within their deadline
  with a deadline falling to 25.63 % in 2023 (section «ASEJ's audits»).
- **What reflects badly on SIAPA, ranked, is in `en-contra.md`.** It adds SIAPA's own *Plan Institucional*
  self-diagnosis. Its FODA lists «Infraestructura, equipo y herramientas con alto nivel de obsolescencia», the
  same words in 2022 and 2024. Wastewater «saneamiento» in its area fell from 65.08 % (end of 2021) to 61.88 %
  (end of 2023). Its inventory gives its «pozos» properties an average age of 40 years. The file ranks these
  with ASEJ's standing findings, ASEJ's 2024 audit and the state human-rights commission's Recommendation
  10/2022, names who held each answerable post («Quién respondía»), and gives card copy and what not to say.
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
| Ley que crea el OPD SIAPA (CNDH compilation) | Published 24 Dec 2013 (decree 24805/LX/13), «Última reforma incorporada 12 de octubre de 2019»; its list of reforms holds one, decree 27369 (art. 6 III h). Arts. 1, 6, 10, 13, 14. | https://aguaysaneamiento.cndh.org.mx/Content/doc/Normatividad/15Ley_OPDPESISAPA_Jal.pdf |
| Congreso de Jalisco, committee report on INFOLEJ 1044/LXIV | «Dictamen que aprueba, con modificaciones» an initiative of 21 Jul 2025 reforming art. 13. Scanned; its «Texto actual» column shows art. 13 after a reform later than 2019. Whether the plenary passed it: not checked. | https://infolej.congresojal.gob.mx/documentos/estados/R_158949.pdf |
| ASEJ, *Informe Individual* SIAPA 2021 | Financial and public-works audit, 78 pages, folio 1416/2023. Last-Modified 28 Apr 2023. | https://www.asej.gob.mx/transparencia_asej/sites/default/files/informes_finales/Sistema%20Intermunicipal%20de%20los%20Servicios%20de%20Agua%20Potable%20y%20Alcantarillado%202021.pdf |
| ASEJ, *Informe Individual* SIAPA 2022 | 60 pages, folio 1188/2024. | https://www.asej.gob.mx/transparencia_asej/sites/default/files/informes_finales/Sistema%20Intermunicipal%20de%20los%20Servicios%20de%20Agua%20Potable%20y%20Alcantarillado%20(SIAPA)%202022.pdf |
| ASEJ, *Informe Individual* SIAPA 2023 | 110 pages, folio 1603/2025. Last-Modified 16 May 2025. | https://www.asej.gob.mx/transparencia_asej/sites/default/files/informes_finales/Sistema%20Intermunicipal%20de%20los%20Servicios%20de%20Agua%20Potable%20y%20Alcantarillado%202023.pdf |
| ASEJ, SIAPA 2023, «Apartado Desempeño» | Performance audit of 2021–2023, 139 pages (PDF created 4 Jun 2025), seven recommendations. | https://www.asej.gob.mx/transparencia_asej/sites/default/files/informes_finales/Sistema%20Intermunicipal%20de%20los%20Servicios%20de%20Agua%20Potable%20y%20Alcantarillado%202023%20Apartado%20Desempe%C3%B1o.pdf |
| ASEJ, *Informe Individual* SIAPA 2024 | Financial and public-works audit of 2024, with a budget and performance section (pp. 62–70), 74 pages, folio 2265/2026, PDF created 7 May 2026. Three results stood (1, 21, 42). | https://www.asej.gob.mx/transparencia_asej/sites/default/files/informes_finales/SIAPA%202024_0.pdf |
| CEDHJ, Recomendación 10/2022 | 14 Feb 2022, to SIAPA and five state agencies, on turbid water and lack of water; 204 pages. CEDHJ's own URL answered 404; this is the copy `web/exige.html` links. | https://zapotlanejo.gob.mx/transparencia/archivos/Reco%2010-2022%20VP.pdf |
| MIDE Jalisco, fichas 160 and 1746 | The state's wastewater-treatment indicators (statewide; Santiago basin), downloaded as PDF. | https://mide.jalisco.gob.mx/mide/reporte/ficha_indicador/160 · …/1746 |
| DOF, 19 Jun 2014 | CONAGUA's PRODDER guidelines under art. 231-A of the Ley Federal de Derechos. | https://dof.gob.mx/nota_detalle.php?codigo=5349288&fecha=19/06/2014 |
| Periódico Oficial «El Estado de Jalisco», 10 Jan 2023, No. 16, Sección IV | Decree 29117/LXIII/22 reforming art. 13 of the SIAPA law, pp. 3–5 (page images checked). | https://periodicooficial.jalisco.gob.mx/sites/periodicooficial.jalisco.gob.mx/files/01-10-23-iv.pdf |
| Press, for who held each post | El Financiero (6 Dec 2018), Expansión Política (6 Dec 2024), Letra Fría (30 Oct 2026), UDG TV (7 Jul 2026), Publimetro (23 Mar 2026). | Links in `en-contra.md`, «Quién respondía» |
| Ricardo's two photos of the talk, 3 Dec 2026 | The «Ejercicio de egresos vs inflación anualizada» slide (the only source for `datos/charla_2026-12-03.csv`'s inflation, «gasto más inflación» and «variación» columns) and the chapters slide with its source line cut off. Not public. | — |
| @ZapopanLab, 3 Dec 2026 (20:16 Guadalajara) | Three photos of the talk: the chapters slide with its full source URL and the 2023 obras and 2021 servicios cells highlighted, the 2015 vs 2019 map slide, and the «oportunismos partidistas» slide. | https://x.com/ZapopanLab/status/2128674776675754136 |
| @cruizch, April 2026 deck | «Análisis de los reportes por agua sucia o turbia en el área metropolitana de Guadalajara», SIAPA data obtained by transparency. | https://docs.google.com/presentation/d/1rB5dogGXCkj2jdMoBWXn9_CdsnTrO1e3deI2S8Qm5yI/edit |
| @cruizch, July 2026 deck | «Análisis de reportes realizados por ciudadanos al SIAPA», answers to his own online form. | https://docs.google.com/presentation/d/1PmFewLxXicPU-6ShImDYEfySMfHpiT2zebzrkRzM8uo/edit |
| @Jnlomeli, 19 Mar 2026 | SIAPA's transparency answer on turbid-water reports 2025–Jan 2026 (scanned PDF, 7 pages: oficio UT/472/2026 of 13 Mar 2026, expediente UT/SIAPA/195/2026, PNT folio 140279226000191, tables from the Dirección de Abastecimiento y Operación) and a processed sheet. | https://x.com/Jnlomeli/status/2034757143996363255 · PDF https://drive.google.com/file/d/1AHPq-uWsDLcp4l8Ay3VDi6C9qsB8eQE_/view · sheet https://docs.google.com/spreadsheets/d/1WgalgceE1vUISNYq41efu-FZ_W_aBBtOp0SFHLq-84I/edit |
| Constitución Política del Estado de Jalisco, compilation to the 12 Nov 2015 reform | Art. 38 (the governor takes office on 6 December of the election year) and art. 73 III (ayuntamientos from 1 October). | https://transparencia.info.jalisco.gob.mx/sites/default/files/CONSTITUCI%C3%93N%20POL%C3%8DTICA%20DEL%20ESTADO%20DE%20JALISCO%20VIGENTE_0.pdf |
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
| `datos/inpc.csv` | Annual-average and December index (2015 = 100), Dec/Dec and average inflation, 2014–2023, from FRED (MEXCPIALLMINMEI). 2024 and 2025 annual averages are chained from FRED's FPCPITOTLZGMEX (World Bank, annual-average inflation); their December columns are blank (`estado-analitico.md`, «Prices»). |
| `datos/estado_analitico_2018_2025.csv` | SIAPA's Estado Analítico del Ejercicio del Presupuesto de Egresos, 2018–2025: every chapter and concept (73 rows a year) with aprobado, ampliaciones/reducciones, modificado, devengado, pagado and subejercicio, the period, source URL, page and a note for each inferred or untranscribed cell. |
| `estado-analitico.md` | The year-end statements: sources with hashes and page pins, how they were read and checked, tables by stage, and the answers (Tabla 8 is pagado; devengado against pagado; chemicals, obra pública, machinery, 2024–2025). |
| `datos/reportes_turbia_anual.csv` | Colonias and reports of «agua sucia o turbia» per period, as the April deck's table gives them. The 2015 to Jan–Jun 2023 rows sum to the deck's 10,565 records. |
| `datos/turbia_2025_2026.csv` | The processed sheet of SIAPA's 2025–Jan 2026 answer: 843 rows (colonia, reports, month, year, municipio). |
| `datos/cruizch_posts_agua.csv` | 119 posts by @cruizch about water, 8 Nov 2021 to 3 Dec 2026: date (UTC), link, photo count and the first 240 characters. An index for finding things, not a quote source: quote from the post itself. |
| `en-contra.md` | The findings that reflect badly on SIAPA and the state government, ranked A/B/C with pages, card copy and what not to say. |
| `capitulos-y-calidad.md` | What chapters 2000 (materiales y suministros) and 6000 (obras públicas) hold, by CONAC's definitions; how much of chapter 2000 is treatment chemicals (our estimate from ASEJ's figures); and what drives water quality from source to tap (WHO, SIAPA's own 2020 explanations to the CEDHJ, CONAGUA's network age and material), with card copy and what not to say. |
| `patron.md` | The pattern since 2018 as one argument: officials blaming «décadas» against SIAPA's own cuts to public works (6000) and bienes muebles e inmuebles (5000); SIAPA's 2020–2021 «cumple con la norma» to the CEDHJ against the commission's 2022 findings; who warned and what came of it; lack of urgency (ASEJ, Las Pintas, missed dates); the 2026 timeline of protests and announcements, with polls; counterweights, Spanish card copy and what not to say. |
| `analisis.py` | The analysis. |
| `salida/egresos_reales.csv` | Every chapter, total and income per year, nominal and in 2023 pesos, with each chapter's share of spending (Tabla 8, so pagado). |
| `salida/estado_analitico_reales.csv` | Every chapter and concept 2018–2025: aprobado, modificado, devengado and pagado, nominal and in 2023 pesos, and the real change of devengado and pagado against 2018. |
| `salida/charla_vs_fuente.csv` | Each slide cell against the 2024 plan and the corrected value, with a note where they differ. |
| `salida/turbia_vs_faltadeagua.csv` | Each turbid-water colonia (2025–Jan 2026) with its rows in Agua GDL's Guadalajara and Zapopan «Falta de agua» lists. |
| `salida/encuesta_16nov_vs_faltadeagua.csv` | The colonias of @cruizch's 16 Nov 2026 survey thread with their rows in the same lists. |

## Spending, corrected and in real terms

Tabla 8, which is the pagado column of SIAPA's year-end statements (`estado-analitico.md`). For what SIAPA
received and owed for each year (devengado), and for 2024–2025, use `estado-analitico.md`.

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

2023's chapter 4000 is blank in Tabla 8 (`salida/` writes 0), so 2023's total leaves it out. It was $68 M in
2022, and SIAPA's 2023 statement prints 0 for it. 2023's income is own income only: its federal and state cells are blank.

Change against 2018, real terms, on pagado (Tabla 8):

| Series | 2019 | 2020 | 2021 | 2022 | 2023 | Mean 2019–2023 |
|---|---|---|---|---|---|---|
| 2000 materiales y suministros (pagado) | −44.1 % | −32.3 % | −50.7 % | −3.1 % | −5.8 % | −27.2 % |
| 6000 obras públicas (pagado) | −19.3 % | −6.6 % | −5.3 % | −23.2 % | −23.3 % | −15.6 % |
| Total egresos | −9.5 % | −5.7 % | −14.9 % | −10.3 % | −12.1 % | −10.5 % |
| Total ingresos (Tabla 9) | −4.8 % | −9.9 % | −18.3 % | −17.1 % | −18.0 %* | −13.6 % |
| Ingresos propios (Tabla 9) | −4.8 % | −11.2 % | −21.1 % | −19.4 % | −15.5 % | −14.4 % |

\* Not like-for-like: 2023 has no federal or state figures.

Nominal 6000, as printed: 677.7 (2018), 566.5, 677.9, 726.9, 635.6, 669.8 (2023), millions.

What the plan itself says under the table (2024 edition): «En los últimos 6 años, en promedio, el 31% de los
egresos del SIAPA se han concentrado en el personal y el 33% en sus servicios generales.»

Caveats:

- **Tabla 8 is pagado (settled 4 Dec 2026).** The plan doesn't say which budget stage Tabla 8 is.
  - SIAPA's year-end statements do. Every Tabla 8 chapter for 2018–2023 equals their pagado to the peso, with
    «resto» = chapters 7000 + 8000 + 9000. The one exception is 2018's chapter 2000: Tabla 8 382,752,148,
    pagado 382,723,020.85. `analisis.py` asserts all of this (`estado-analitico.md`).
  - Before the statements were read, this caveat inferred pagado from ASEJ's 2021 audit. That audit's «diferencia
    de $87.57 millones» between the Estado Analítico de Egresos' pagado and the $3,596.80 M of the Ley de
    Disciplina Financiera balance gives 3,596.80 + 87.57 = 3,684.37, Tabla 8's 2021 sum with the 2022 plan's
    servicios generales. The statements confirm it: 2021 total pagado is $3,684,372,509.64.
  - Tabla 9's totals match ASEJ's «ingresos recaudados» in both years ($4,058.70 M, $4,445.30 M).
  - Still SIAPA's own figures: cite them as SIAPA's statements or plan, not as audited spending.
- Chapter 6000 is public works, not all investment: some capital spending sits in 5000 (bienes muebles e
  inmuebles), and some maintenance in 2000 and 3000. «Investment» on any page should name the chapter.
- Tabla 9's income is almost all SIAPA's own (tariffs and fees): 2018 own income was $4,255 M of $4,388 M. Its
  fall is a fall in what SIAPA collected, in real terms. Nothing here says why.
- Inflation: real values use the annual-average index. The Dec/Dec rate gives nearly the same result (next
  section).

## ASEJ's audits of SIAPA, 2021–2023

The Auditoría Superior del Estado de Jalisco publishes an *Informe Individual* per entity and year (links in
Sources). Found: 2021, 2022 and 2023, plus a separate performance audit of 2021–2023. The 2021 and 2023 files
have no «(SIAPA)» in their name, the 2022 file does; both patterns answered 404 for 2017–2020 and 2024 on
4 Dec 2026. The 2024 report was found later that day under a third name, `SIAPA%202024_0.pdf` (Sources); its
findings are in `en-contra.md`, B11 and B12. 2017–2020: not found.

### 2022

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

### 2021

- **Budget** (result 1): modified budget $4,749.85 M, devengado $4,002.60 M: «la entidad fiscalizable registró
  un subejercicio del 16%; y por ello se concluye que tuvo un desempeño crítico en el ejercicio del gasto». Ratio
  of modified budget to income collected ($4,058.70 M): 1.17, «Esto implica que no se mantuvo ajuste entre la
  programación del gasto y los ingresos recaudados». The $87.57 M gaps between the analytical statements and the
  Disciplina Financiera balance are in «Caveats» above.
- **Observations**: «Se formularon en total 68 (sesenta y ocho) observaciones»: 14 financial for
  $989,776,835.38 and 54 in public works for $499,335,725.91, and of each group the report says the observations
  «fueron debidamente atendidas».
- «No se determina la existencia de recuperaciones operadas», nor probable ones. No administrative
  responsibility from the budget analysis, and no criminal complaint, in the same words as 2022 («no se
  advirtieron irregularidades o inconsistencias que pudieran constituir conductas delictivas»). Conclusion:
  «su manejo es aceptable».
- **Performance** (results 70–72): the evaluated indicator «no cumplió con los atributos de consistencia; por lo
  tanto, la gestión no se apegó al criterio de eficacia»; «en la Cuenta Pública 2021 no se presentó el Informe
  Anual de Desempeño en la Gestión»; «la gestión se aproximó razonablemente al criterio de economía, pero no a
  los criterios de eficacia y eficiencia».

### 2023

- No budget-analysis section in this report.
- **Observations**: «Se formularon en total 94 (noventa y cuatro) observaciones»: 70 financial for
  $1,267,330,147.07 and 24 in public works for $236,266,109.84; of each group, «fueron atendidas,
  aclarando con ello lo observado». 14 recommendations: 6 financial (results 71–73, 105–107), 1 public works
  (108), 7 performance (98–104, the separate audit below).
- **Recoveries**: «se efectuaron recuperaciones por la cantidad de $278,906.10 […] que corresponde a reintegros
  realizados a la Hacienda Pública de la entidad fiscalizada». The same amount is the line «Se detectaron
  deficiencias en la obra, propiciadas por la mala ejecución de los trabajos, el uso de materiales de menor
  calidad que las especificadas, o bien, por la utilización de mano de obra deficiente» in result 88
  (rehabilitation of sewer and water lines in Jardines de la Patria and Colinas de San Javier and telemetry at the
  Belenes pumping station, Zapopan), which ASEJ cleared on «la documentación que demuestra que … se efectuaron
  los trabajos de reparación», sent by SIAPA (A23 p. 82). That the
  recovery is this line is read from the matching amount; the report doesn't link them.
- No criminal complaint, same wording; «su manejo es aceptable».

### 2023 performance audit (2021–2023)

Seven recommendations, 23-DAD-PR-001 to 007-700006-A-02; its closing status table (Tabla 43) gives each one as
«Con medidas de atención en proceso». **The opening summaries of findings 01-01 and 02-01 (recommendations 1 and 3)
carry figures ASEJ later replaced** after SIAPA's clarifications, in three tables marked «Esta tabla sustituye a la tabla del mismo número presentada como
parte del hallazgo». Never quote the opening figures; use the revised ones:

| | Opening figure (superseded) | Revised figure | ASEJ on the clarification |
|---|---|---|---|
| 1. Potabilización | Parameters within norm 82.19 % → 81.57 %; total and faecal coliforms «no reportaron ningún valor dentro de norma»; arsenic and mercury within limits in «menor al uno por ciento» of samples | 91.91 % (2021), 90.91 % (2022), 90.11 % (2023), −0.99 % a year. Total coliforms 89.41 / 88.92 / 91.57 %, faecal 95.83 / 96.95 / 94.23 %, arsenic 100 % each year, mercury 99.52 / 100 / 100 % | «la aclaración no deja sin efecto el aspecto de la recomendación que se sostiene» |
| 3. Supply | Extraction 3.29, 3.31 and 3.44 times the authorised volume: «sobreexplotación» | 0.840, 0.843 and 0.878 of the volume authorised to SIAPA and the CEA | «cambió el sentido del hallazgo», and the sustainable-use element «deja sin efecto» |

The revised table counts N.D. results as zero, converts μg/l to mg/l and leaves out plant influents, tanks and
wells. Other parameters in it, % within norm 2021 / 2022 / 2023: free residual chlorine 60.69 / 57.01 / 72.20;
turbidity 96.01 / 95.82 / 91.29; aluminium 46.23 / 56.25 / 14.53; manganese 87.17 / 98.41 / 68.88. Its footnotes:
«No se remitió información sobre el monitoreo de 23 parámetros previstos en las dos NOM»; arsenic values ran
from 0.001 to 0.1348 mg/L against a limit of 0.025 mg/L, while the table gives 100 % within norm (whether the high
values come from the excluded tanks and wells: not checked); several metals were sampled 16 times in 2022.
These are SIAPA's own monitoring as ASEJ reprocessed it, not a laboratory finding by Agua GDL, and not a
statement about any colonia's tap.

Findings that stood, from each recommendation's supporting table (2021 / 2022 / 2023; TMVA = ASEJ's average
annual rate):

- Rec. 1, cost: real cost of inputs per m³ disinfected from surface sources 0.77 / 1.32 / 1.46 pesos, +38.12 %
  a year; per 1,000 m³ from groundwater, +28.78 % a year.
- Rec. 2, monitoring: parameters sampled in wells, plants, the distribution network and tanks against those
  obliged at their frequency, 61.49 % / 48.86 % / 60.34 %. «no desvirtúan los hallazgos».
- Rec. 3, sewers: metres of sewer rehabilitated per 10,000 dwellings 129.07 / 114.84 / 89.01 (−16.96 %).
- Rec. 4, maintenance: corrective maintenance services at wastewater plants 87 / 119 / 199 (+51.24 %), against
  preventive 209 / 208 / 220.
- Rec. 5, users' reports: of reports with a deadline, attended within it 34.58 % / 35.35 % / 25.63 %
  (−13.91 %); average days to attend 9.28 / 9.00 / 11.45. Reports with a same-day deadline include «falta de
  agua potable en predio y/o zona». «no se aclara la recomendación».
- Rec. 6, wastewater: parameters monitored at the treatment plants SIAPA runs against those obliged at their
  frequency, 25.09 % / 36.85 % / 39.96 %. «no desvirtúan».
- Rec. 7, non-domestic discharges: users in the sampling register monitored 206 / 133 / 130 (52.69 % /
  34.02 % / 33.25 %, −20.56 %). «no desvirtúan».

### What the audits support

They are not a finding that there was no corruption: ASEJ says what its audits didn't detect, year by year. What
they do document, each with its link: budgets modified 17–18 % above what SIAPA collected (2021, 2022); a 16 %
underspend in 2021 that ASEJ calls «desempeño crítico»; a positive budget balance of $254 M in 2022 (collected
minus paid); no annual performance report in 2021 or 2022; management that in 2021 «se aproximó razonablemente
al criterio de economía, pero no a los criterios de eficacia y eficiencia», and in 2022 met efficacy, «se
aproximó razonablemente» to economy and «no se apegó al criterio de eficiencia»; and the performance findings above, with
their revised figures. For 2024 they add a «probable daño» of $195,556,461.41 in three results, sent for
administrative investigation, with no criminal complaint (`en-contra.md`, B11). «Corrupción» can't be said:
«probable daño» is what can, as ASEJ's words.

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

- That anyone «aggressively» cut public works in 2019–2023: 6000's nominal pagado (Tabla 8) stayed within
  566–727 M, a real fall of 5–23 % on pagado; on devengado it ran from −16.0 % to +9.0 %. 2024 (−18.7 %) and 2025
  (−41.4 %) are another matter (`estado-analitico.md`).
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
| 6 Dec 2018 – 5 Dec 2024 | Enrique Alfaro (MC), governor of Jalisco | El Financiero, 6 Dec 2018: «rindió protesta como gobernador para el periodo 2018-2024»; party from Wikipedia es, rev 176151414 |
| 6 Dec 2018 – 5 Dec 2024 | Carlos Enrique Torres Lugo, SIAPA's director general | Named «Director General» in the Directorio of both plans (2022 p. 60, 2024 p. 63); dates from Letra Fría, 30 Oct 2026 (`en-contra.md`, «Quién respondía») |
| 9 Sep 2019 (session); in the compilation as of 12 Oct 2019 | Decree 27369 reforms art. 6 III h) (the Administración and Hacienda seats on the board): the only reform the compilation lists | CNDH compilation |
| 2021–2023 | Pablo Lemus, mayor of Guadalajara | Wikipedia es, rev 176453297 |
| 6 Dec 2024 | Pablo Lemus, governor of Jalisco | Expansión Política, 6 Dec 2024: «rindió protesta como Gobernador de Jalisco … para el periodo 2024-2030» |
| Dec 2024 – 23 Mar 2026 | Antonio Juárez Trueba, SIAPA's director general | Letra Fría (start month); the governor's words as UDG TV quotes them (the 23 Mar 2026 row) |
| 6 Dec 2022 (session); published 10 Jan 2023; in effect from 6 Dec 2024 | Decree 29117/LXIII/22 reforms art. 13: «Corresponde al titular del Poder Ejecutivo del Estado designar y remover al Director General del Organismo. Será requisito que la persona designada cuente con título profesional en materias afines al objeto del organismo, cinco años de experiencia comprobable y trayectoria reconocida en la materia.» Transitorio: «surtirá sus efectos a partir del 6 de diciembre de 2024». Promulgated by Governor Alfaro on 13 Dec 2022 (p. 5). The old text already required «cinco años de experiencia y trayectoria reconocida en la materia» (CNDH's copy of the law); the reform added the degree and «comprobable» | Periódico Oficial, 10 Jan 2023, No. 16, Sección IV, pp. 3–5 (page images checked) |
| 21 Jul 2025 | Initiative INFOLEJ 1044/LXIV to reform art. 13 again (more requirements for the director); a committee report approves it with changes. Plenary vote: not checked | R_158949 |
| 23 Mar 2026 | Governor Lemus replaces Juárez Trueba with Ismael Jáuregui Castañeda as SIAPA's director general: «He dado la indicación de relevar al ingeniero Antonio Juárez Trueba como director general del SIAPA y he designado al ingeniero Ismael Jáuregui Castañeda como nuevo titular de dicha dependencia» | UDG TV (7 Jul 2026) quotes it, after embedding his post of 23 Mar 2026, whose visible text is cut off (the post's full text was not seen); Publimetro, 23 Mar 2026 |

Tlaquepaque's and Tonalá's mayors, and SIAPA's directors before Dec 2018: not checked. The start days match Jalisco's
constitution (compilation to its 12 Nov 2015 reform, from the state's transparency portal): the governor «entrará
a ejercer su encargo el día seis de diciembre del año de la elección» (art. 38), and municipal presidents
«Iniciarán el ejercicio de sus funciones a partir del 1.° de octubre del año de la elección» (art. 73 III). Who
held each municipal office, Sandoval's term and Alfaro's leave in 2017 are from Wikipedia only: check them
against the Periódico Oficial or the electoral institute before a page prints them. The governors from Dec 2018
and SIAPA's directors from Dec 2018 are checked against the press and SIAPA's plans (above).

The SIAPA law (CNDH compilation):

- Art. 1: SIAPA is an «organismo público descentralizado del Poder Ejecutivo del Estado de Jalisco».
- Art. 6: «La Junta de Gobierno estará integrada por: I. Un Presidente que será el Gobernador del Estado o la
  persona que éste designe y tendrá voto de calidad en caso de empate». Its section III seats one representative
  each of Guadalajara, Zapopan, San Pedro Tlaquepaque and Tonalá, and nine of state agencies (General de Gobierno
  1, Infraestructura y Obra Pública 1, Medio Ambiente y Desarrollo Territorial 2, Administración 2, Hacienda
  Pública 1, Comisión Estatal del Agua 2), besides neighbourhood, university and business members.
- Art. 10, the board's powers: IV «Aprobar el proyecto de Presupuesto Anual de Egresos junto con la plantilla de
  personal», and X «Aprobar el Plan Anual de Obras e Inversiones para el Mantenimiento y Conservación de la
  Infraestructura a cargo del organismo presentado por el Director General».
- Art. 13: «Corresponde al titular del Poder Ejecutivo del Estado designar y remover al Director General del
  Organismo.» In the compilation it adds five years of experience and a recognised record in the field.
- Art. 14: the director prepares the plan of works and investment (V) and presents the budget to the board
  (VII).

In force in 2018, by inference: the compilation's list of reforms holds only decree 27369 (art. 6 III h), so
arts. 1, 6 I, 10 and 13 should have read in 2018 as quoted here; the 2018 text was not read, nor the original
text of 6 III h). Art. 13 changed after 2019 (the Congress report's «Texto actual» adds a professional degree and
«comprobable» experience), but its first sentence, on who appoints and removes the director, is the same. The
2025 committee report keeps the power with the governor and rewords its object as «la persona titular del
Organismo». So, by these texts, the governor appointed SIAPA's director in every year of the spending table, and
the board approved the *proyecto* of its budget and its plan of works. The governor, or the person he names, is
one member of that board, with the casting vote; it also seats the four municipios, nine state representatives
and neighbourhood, university and business members (art. 6).

## For the «Guadalajara wrapped»

Agua GDL's rules (AGENTS.md: nonpartisan; every claim links its source; a source's claim stays its claim;
never causation) rule out «Movimiento Ciudadano lowered investment and caused the crisis». The documents don't
show it. What a card can say, each line with its link:

- «En 2025, el SIAPA ejerció en obra pública (conceptos 6100 y 6200) 81 % menos que en 2018, ya descontada la
  inflación.» Link: SIAPA's Estado Analítico 2018 and 2025, p. 2 (`estado-analitico.md`).
  - Superseded: «en 2022 y 2023 el SIAPA destinó a obra pública (capítulo 6000) 23 % menos que en 2018».
    That line rested on Tabla 8, which is pagado. On devengado, 2022 was −12.7 % and 2023 +2.6 % (KNOWN_ERRORS
    `tabla8-pagado`).
  - SIAPA's own income in 2022 and 2023 was 19.4 % and 15.5 % below 2018 (Tabla 9, P24 p. 22).
- «En 2019, 2020 y 2021 el gasto en materiales y suministros cayó entre 21 % y 41 % frente a 2018, en términos
  reales.» This is devengado (`estado-analitico.md`); Tabla 8's pagado gives 32 % to 51 %. Most of the fall was
  concept 2300, not treatment chemicals.
- «El SIAPA es un organismo del Gobierno de Jalisco: el gobernador nombra a su director, y él o quien él
  designe preside su Junta de Gobierno (Ley del SIAPA, arts. 1, 6 y 13).» Then the period, by state
  administration: «2018–2024». If the card adds the board's powers, say «aprueba el proyecto de presupuesto» and
  name who else sits on it (art. 6), so the line doesn't read as the governor alone deciding the budget.
- From ASEJ, attributed to it, each with its report's link: «Según la Auditoría Superior del Estado, en 2021 el
  SIAPA tuvo un subejercicio del 16 % de su presupuesto, “un desempeño crítico en el ejercicio del gasto”.» (The
  same report concludes «su manejo es aceptable»: link it, and don't set this card beside a spending-cut card as
  if one explained the other.) «Según la Auditoría Superior del Estado, de los reportes que tenían un plazo de
  atención, el SIAPA atendió a tiempo el 34.58 % en 2021, el 35.35 % en 2022 y el 25.63 % en 2023.» «Los metros de drenaje rehabilitados por cada 10,000 viviendas bajaron de 129 en 2021 a
  89 en 2023, según la Auditoría Superior del Estado.» These are 2021–2023 only: they say nothing about 2019.
- Attribute @cruizch's analysis as his: «Un análisis de @cruizch con datos del SIAPA obtenidos por transparencia
  cuenta 1,886 reportes por agua sucia o turbia en 2019, el año con más reportes desde 2015.» Whether to credit
  him by name, and to ask him first, is Ricardo's call.
- The strongest adverse cards are now in `en-contra.md`: ASEJ's «probable daño» of $195.6 M in 2024 (B11) and the
  CEDHJ's Recommendation 10/2022 (D1), with who held each post («Quién respondía»).

Don't use: the slide's 2023 obras figure or its 2021 servicios figure (errors above), «recortó agresivamente»,
any causal verb (provocó, causó, por culpa de), a party name as the subject of a spending sentence, «corrupción»,
the performance audit's superseded opening figures (its table above), or the parameter table as a statement
about the water people drink. The superseded figures are guarded in `KNOWN_ERRORS` (`asej-calidad-82`,
`asej-coliformes`, `asej-arsenico-mercurio`, `asej-extraccion`).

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

SIAPA's answer against the sheet and the deck:

- The scan is SIAPA's oficio UT/472/2026 of 13 Mar 2026 (Sources), answer «Afirmativo». The request covered
  Jan 2025 – Mar 2026; the answer says February and March 2026 «se encuentra aún en proceso de integración». The
  tables, one per month, print no totals.
- Three months were read on the scan at 200 dpi and compared row by row with the sheet: Jan 2025 (38 rows, 44
  reports), Apr 2025 (46, 55) and Jan 2026 (54, 72), 138 of the sheet's 843 rows. Every colonia, count and
  municipio matches. The other ten months were not compared. (At 80 dpi one Apr 2025 count misread as 1; it is 2,
  as in the sheet.)
- The sheet: 843 rows, 1,083 reports. 2025: 789 rows, 1,011 reports, 396 (municipio, colonia) pairs once names are
  folded (467 as written: the sheet doubles some spaces). Jan 2026: 54 rows, 72 reports, 54 pairs.
- The April deck's own wording: «el conjunto de datos de enero 2025 a enero 2026 presenta 878 registros, de los
  cuales, 678 (77.22%) pudieron ser referidos a una colonia y su municipio». Its table gives 821 reports from 267
  colonias in 2025 and 57 from 40 in Jan 2026 (821 + 57 = 878). No municipio subset of the sheet gives 821 or 267
  (Jan 2026 without Zapopan gives 40 colonias and 56 reports). Unreconciled: the deck likely counted another file
  or cleaned it differently. Cite the sheet's and the scan's counts as SIAPA's answer, and the deck's as the deck's.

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

- SIAPA's Estado Analítico by object of spending (capítulo y concepto) for 2018–2025: done
  (`estado-analitico.md`). Its own open items are listed there.
- Spending before 2018: SIAPA's cuenta pública or presupuesto pages (siapa.gob.mx/transparencia/
  presupuesto-y-contabilidad-siapa, now a 404; the index is /transparencia/contabilidad-gubernamental)) and ASEJ's reports for other years (2021–2023 found; the
  three print no spending by chapter). Without 2013–2017 there is no pre-2019 trend. A PNT request to SIAPA for its Estado Analítico
  del Ejercicio del Presupuesto de Egresos por capítulo y concepto, 2013–2017, would settle it; SIAPA's
  contabilidad page may also carry those years (not looked for).
- What concept 2300 (materias primas) bought in 2018–2020, the bulk of chapter 2000's 2019–2021 fall.
- The April deck's 878 records (821 + 57) against the sheet's 1,083 reports: unreconciled (Cross-reference).
  Ten of the thirteen months of the sheet were not compared with the scan.
- Municipal office holders, Sandoval's term and the 2017 leave come from Wikipedia; check them against the
  Periódico Oficial before publishing them. Governors and SIAPA directors from Dec 2018 are checked
  (`en-contra.md`, «Quién respondía»), but Torres Lugo's exact dates rest on Letra Fría, not on an appointment.
- SIAPA's directors general before Dec 2018 and the board's members by year. SIAPA's published minutes (2014,
  2018–2026, from https://www.siapa.gob.mx/transparencia/fraccion-vi-inciso-j) name both for each session; the
  22 Jan 2014 acuerdos give Ing. Aristeo Mejía Durán as Director General (text layer, not image-checked). No
  2015–2017 minutes are on the portal pages read on 4 Dec 2026. The table is not built.
- Whether the 2025 committee report on art. 13 (INFOLEJ 1044/LXIV) passed the plenary. A search agent read
  INFOLEJ 2688/LXIV (14 May 2026) as calling it approved «en primera lectura», and as showing art. 6 III with
  El Salto, Juanacatlán and Tlajomulco added to the board, a reform the CNDH compilation lacks: neither checked
  here. El Salto's representative does attend the board's sessions of 20 Dec 2024 (acta p. 1) and 14 Oct 2026
  (p. 3), both read on the page image.
- The original 2013 text of art. 6 III h).
- ASEJ's reports for 2017–2020: not found (a search agent found none on ASEJ's yearly index pages; not repeated
  here). ASEJ's follow-up of the 2024 investigations and of the 2023 performance recommendations.
- @JPMS79's report on the old conduction system, the NTR note on it, and @cruizch's COPRISJAL folder: not read.
