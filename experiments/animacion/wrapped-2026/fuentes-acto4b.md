# Wrapped 2026, Acto 4b («Mirando atrás»): sources for m1, m2, m4, m5

Checked 4 Dec 2026 against the primary files named below. Script: claude.ai artifact «Guion Wrapped 2026»
(`~/agua-gdl-notes/artifacts.md`). m3 and m6 were not re-checked in this pass.

## m1: Lemus's «décadas» quote

- **The slide's quote:** @PabloLemusN on X, 1 Nov 2026, 2:39 PM (https://x.com/PabloLemusN/status/2116993529775841758),
  about the new PP1 Miravalle plant: «Desde el @GobiernoJalisco invertimos en infraestructura para darle solución
  a este tema de décadas, sin generar deuda pública ni aumentar las tarifas.» Read on 4 Dec from the screenshot
  `research/social-evidence/2026-11-01-lemus-pp1-miravalle.jpg` (capture note beside it, same name `.md`).
  - Slide: «Pablo Lemus llama al problema del agua «este tema de décadas»». It says «el problema del agua», not
    «el abandono del SIAPA», because the post is about water treatment and doesn't name SIAPA.
- **Also his:** the 2 Nov 2026 video message (https://x.com/PabloLemusN/status/2117308383204089987) shows the
  subtitle «se gestó durante décadas,» in the frame captured in `research/social-evidence/2026-11-02-lemus-mensaje-agua.jpg`
  (read on 4 Dec). It's one subtitle frame, not the full transcript.
- **Earlier, naming SIAPA (verbatim):** «Debemos reconocer que hubo un abandono brutal desde hace más de 20 años del
  SIAPA, un organismo operador sin recursos, sobretodo con mucha nómina, con muchos compromisos políticos, cero
  técnicos, que derivó en una crisis institucional».
- **Where:** interview on Radio Metrópoli, reported by Lino González Corona, La Crónica de Hoy, 13 Jul 2026
  (`datePublished` 2026-07-13T22:07:40Z):
  https://www.cronica.com.mx/jalisco/2026/07/13/mejor-calidad-del-agua-a-finales-de-agosto-y-principios-de-septiembre-pablo-lemus/
- **Archive (local, gitignored):** `research/wrapped-2026/lemus-cronica-2026-07-13.html` (fetched 4 Dec 2026 with
  plain curl, sha256 starts `50e940502618aa06`) and the article text in `lemus-cronica-2026-07-13.txt`.
- In that interview he said «desde hace más de 20 años»; the reporter paraphrases it as «fue mal manejado durante
  dos décadas». The «décadas» wording on the slide comes from the 1 Nov post, not from this interview.
- **Context from the same article, worth knowing before using m1:**
  - He says the investments «durante los últimos años en Jalisco, fueron más bien para garantizar el abasto».
  - He says «se dejó de invertir en las plantas potabilizadoras de agua, principalmente en la de Miravalle, la
    PP1, que está en una situación verdaderamente lamentable».
  - «Más de 20 años» before 2026 reaches back before 2006, so his claim covers governments before MC. m6 answers
    it with «No son décadas»; that is the script's argument, not something the sources show (see the caveats below).
- Not checked: the Radio Metrópoli audio (the interview quote rests on La Crónica's transcription), and the live X
  posts today (the quotes rest on the 2 Nov screenshots).

## m2: 2019, obra pública −32.6 %

- **Figure:** devengado in concepts 6100 + 6200 (obra pública en bienes de dominio público + en bienes propios),
  in 2023 pesos, was 32.6 % below 2018 in 2019.
- **Recomputed 4 Dec from** `.claude/worktrees/siapa-gasto/experiments/siapa-gasto/salida/estado_analitico_reales.csv`
  (written by `analisis.py` from SIAPA's year-end Estado Analítico del Ejercicio del Presupuesto de Egresos):
  - 2018: 448,861,025 + 8,815,851 = 457,676,876 (2023 pesos)
  - 2019: 235,861,375 + 72,489,327 = 308,350,702
  - 308,350,702 / 457,676,876 − 1 = −32.63 %
- Same figure in that worktree's `README.md:37` and `estado-analitico.md:29`.
- **Wording on the slide:** «RECORTAN la inversión en obra pública del SIAPA: 32.6 %». The script used to say
  «la inversión del SIAPA». That is wider than the figure: chapter 6000 as a whole (6300 included) fell 16.0 % on
  devengado in 2019, and total spending fell about 5 %.
- **Caveats the same study states (README.md:36–38):**
  - «No "aggressive" cut to public works shows for 2019–2023».
  - 6100 + 6200 was at or above 2018 in 2020 (+5.5 %), 2021 and 2023, and −25.5 % in 2022.
  - 2018, the base year, was the previous government's last year.
  - The siapa-gasto README warns that the evidence rules out «Movimiento Ciudadano lowered investment and caused the
    crisis».
- Rounding: 32.6 % rounds to 33 %, not 32 %. The slide shows 32.6 %.

## m4: 2024, cobró 5,480 M, usó 94.6 %, 295 M sin gastar

- **Source:** ASEJ, *Informe Individual del Sistema Intermunicipal de los Servicios de Agua Potable y
  Alcantarillado 2024*, p. 67 of 74, «Tabla 05. Análisis sobre el desempeño presupuestal (cifras en pesos a
  precios corrientes)». Local file: `research/siapa-gasto/asej-2024/siapa_2024_0.pdf` (page 67 confirmed with
  `pdftotext -f 67 -l 67`); text in `research/siapa-gasto/asej-2024/s.txt`, around line 3052.
  - Recaudado (ingresos) (A): $5,479,702,372.00
  - Modificado (egresos) (B): $5,859,598,974.00
  - Devengado (egresos) (C): $5,184,059,607.00
  - Pagado (egresos) (E): $4,764,686,492.00
- **Script figures, recomputed:**
  - 5,184,059,607 / 5,479,702,372 = 94.60 %
  - 5,479,702,372 − 5,184,059,607 = $295,642,765
- **These are our computations, not ASEJ's.** ASEJ's own measures on the same page:
  - subejercicio 11.53 % against the modified budget, which it rates «Desempeño crítico» in efficiency;
  - «Economía: Desempeño en riesgo»;
  - a positive balance of $715,015,880.00 under the Ley de Disciplina Financiera format (ingresos $5,365,123,797,
    pagados $4,650,107,917).
- **Caveats:**
  - Devengado is total spending of every kind, not investment. The script said «$295 millones que no invirtieron»;
    the slide now says «que no gastó».
  - Money not spent isn't money lost or missing: «¿A dónde se fueron?» is a question, not a finding.
  - ASEJ's «probable daño» for SIAPA 2024 is a different figure ($195.56 M, per the script's earlier note; not
    re-checked in this pass).

## m5: 2025, obra pública −81 %

- 6100 + 6200 devengado in 2025: $87.6 M (2023 pesos), −80.9 % against 2018 (`README.md:38`, `README.md:456`,
  `estado-analitico.md:43`). Not recomputed from the CSV in this pass.
- The slide's «81 %» and «ya descontada la inflación» match.

## Open

- m1: re-open the 1 Nov post live before the film is published (the quote rests on the 2 Nov screenshot).
- m2: the photo of Enrique Alfaro.
- m3: not re-checked here (CEDHJ, Feb. 2022; Milenio, Mar. 2026).
- Framing: Acto 4b ascribes SIAPA's record to «los años de MC» and ends «Son los años en los que ellos han estado
  en el poder». The figures show what SIAPA spent; they don't show who caused the crisis (AGENTS.md: no causation;
  nonpartisan).
