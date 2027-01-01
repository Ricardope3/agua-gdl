# Proof table: /contamina, /folleto, the paper leaflet

Session 3 of the corrections of 31 December 2026. Every sentence added or changed on these pages, with the source that supports it. Base: commit 517d286 of `main`, the last one before these. On these pages it differs from 9b45c42, the commit the critique read, only in `web/index.html` and `web/correcciones.html`, where session 1 changed other lines.

- Pages: `web/contamina.html`, `web/folleto.html`, `experiments/folleto/folleto.html`, two notes of `web/contamina-nestle.html`, one number of `web/index.html`, one sentence of `web/antisionismo.html`, six entries of `web/correcciones.html`.
- This file is on `claude/amazing-cray-v189mz`, the only branch besides `main` that this session may push to. It is not on `main` or on the site.
- A script wrote this file from the pages and the sources saved in this session. It takes each sentence and its line from the page, and it compared 156 of the 168 quotes with the saved document, at the page cited: it stops if a quote isn't there word for word (it ignores only spaces, line breaks and end-of-line hyphens) or if a changed sentence has no row. The other 12 are from SIAPA's letter DG-135/2026, a scan without text: read on the page images.
- Every other PDF cited has digital text. Lists of table rows are written with « | » between cells.
- Line numbers are those of `main` at 02e504d. In `web/correcciones.html`, other sessions' entries stand between mine.
- To repeat the figures: `python3 experiments/contamina-nestle/empresas.py --check` (the pages against the CSV) and `pruebas/origen.py` (the CSV against SEMARNAT's own workbooks; its first lines say how).

## Where the kilos come from

SEMARNAT, *Registro de Emisiones y Transferencia de Contaminantes*, verified base 2004–2024: [index](http://sinat.semarnat.gob.mx/retc/retc/index.php), file `RETC_Verificado_2004-2024.zip` (29,618,132 bytes, Last-Modified 19 January 2026, sha256 `e61bac509d9e452e863bbbe9cefd6d62c4fd625aeac293a9a59062463be9d663`), downloaded on 31 December 2026 at 12:37:59 UTC. The published CSV is `experiments/contamina-nestle/retc-santiago-2004-2024.csv`. `pruebas/origen.py` rebuilds it from the workbooks:

```text
retc 2013.xlsx, sheet «Datos Generales», row 3594: ZME5S1407011 | ZOLTEK DE MEXICO, S.A DE C.V. | 325220 | Fabricación de fibras químicas. | Quimica | 5S | Produccion de fibras y filamentos sinteticos y artificiales | PRODUCCIÓN DE FIBRAS Y FILAMENTOS SINTÉTICOS Y ARTIFICIALES (SÓLO SI  INVOLUCRA REACCIÓN Q | ZONA INDUSTRIAL | 20°28'56" | 103°13'53" | CARRETERA A EL SALTO KM 3 S/N | na | EL SALTO | JALISCO | El Salto | 45680
retc 2013.xlsx, sheet «Emisiones y Transferencias», row 16221: Níquel (compuestos) = 4666 kg
retc 2013.xlsx, sheet «Emisiones y Transferencias», row 16222: Mercurio = 93.32 kg
retc 2013.xlsx, sheet «Emisiones y Transferencias», row 16223: Cadmio = 933.2 kg
retc 2013.xlsx, sheet «Emisiones y Transferencias», row 16224: Cromo (compuestos) = 4666 kg
retc 2013.xlsx, sheet «Emisiones y Transferencias», row 16225: Cianuro inorgánico/orgánico = 803.4852 kg
retc 2013.xlsx, sheet «Emisiones y Transferencias», row 16226: Plomo (compuestos) = 4666 kg
retc 2013.xlsx, sheet «Emisiones y Transferencias», row 16227: Arsénico = 655.1064 kg
SEMARNAT's workbooks: 401 rows, 56 establishments, 57,822.94 kg
published CSV: 401 rows, 56 establishments, 57,822.94 kg
only in the workbooks: [] · only in the CSV: []
values that differ: 0
workbook rows: 1,212 · El Salto 1,009, Juanacatlán 0, Zapotlanejo 88, Poncitlán 73, Ocotlán 42 · units: kg 640, ton 333, ton/año 149, kg/año 90
```

All that `python3 experiments/contamina-nestle/empresas.py` prints:

```text
40 companies in the RETC + 28 names in the REUDAC − 12 in both = 56
in both: BorgWarner Morse Systems México, Casa Cuervo (José Cuervo), Cromadora Hermanos Pulido, Empaques Modernos de Guadalajara, Hershey México, Honda de México, Maquiladora de Oleaginosas, Mexichem Derivados (planta El Salto), Nestlé (plantas de Ocotlán), Quimi-Kao, Urrea Herramientas Profesionales, Zoltek de México
under 1 kg in all (7): Aluminio y Tecnologías Siderúrgicas, Barras Metálicas, Cemex Concretos, Cromados Rivera, Effem México, Plásticos Rex, Tyco Valves and Controls de México
en revisión: 45,607.77 of 57,822.94 kg (78.9%); left: 12,215.17
  Nestlé (plantas de Ocotlán): 2021 a 2023, 18,555.38 kg, 160.0 times its next-highest year; left 283.20
  Zoltek de México: 2013, 16,483.11 kg, 309.8 times its next-highest year; left 53.75
  Casa Cuervo (José Cuervo): 2013, 9,531.46 kg, 50.1 times its next-highest year; left 901.72
  Mexichem Soluciones Integrales: 2017, 545.32 kg, 28.4 times its next-highest year; left 19.32
  Virbac México: 2009, 289.11 kg, 1,204.1 times its next-highest year; left 0.24
  IBM de México: 2006, 171.37 kg, 67.2 times its next-highest year; left 2.56
  Pemex Refinación: 2004, 32.02 kg, 92.5 times its next-highest year; left 0.74
  1 Grupo Celanese: 3,495.61 kg (3,184.63 metals, 310.98 cyanide), 14 years, 2005–2019; as reported 3,495.61
  2 Empaques Modernos de Guadalajara: 1,380.48 kg (1,285.69 metals, 94.79 cyanide), 18 years, 2004–2024; as reported 1,380.48
  3 Hilasal Mexicana: 1,351.98 kg (1,301.38 metals, 50.60 cyanide), 11 years, 2004–2016; as reported 1,351.98
  4 Casa Cuervo (José Cuervo): 901.72 kg (869.57 metals, 32.15 cyanide), 13 years, 2005–2024; as reported 10,433.17
  5 ZF Suspension Technology Guadalajara: 773.85 kg (764.34 metals, 9.50 cyanide), 14 years, 2005–2023; as reported 773.85
  6 Quimi-Kao: 679.62 kg (534.36 metals, 145.26 cyanide), 9 years, 2005–2024; as reported 679.62
  7 Grivatec: 615.43 kg (610.24 metals, 5.19 cyanide), 4 years, 2006–2010; as reported 615.43
  8 Hershey México: 511.58 kg (509.03 metals, 2.54 cyanide), 14 years, 2006–2024; as reported 511.58
  9 Ciclo Combinado Tierra Mojada: 375.45 kg (375.45 metals, 0.00 cyanide), 5 years, 2020–2024; as reported 375.45
 10 Crown Envases México: 300.87 kg (266.81 metals, 34.06 cyanide), 17 years, 2004–2023; as reported 300.87
 11 Nestlé (plantas de Ocotlán): 283.20 kg (219.96 metals, 63.24 cyanide), 10 years, 2004–2024; as reported 18,838.58
 12 Urrea Herramientas Profesionales: 283.12 kg (276.13 metals, 6.99 cyanide), 13 years, 2004–2024; as reported 283.12
 13 Corporación de Occidente: 246.00 kg (241.85 metals, 4.15 cyanide), 4 years, 2008–2024; as reported 246.00
 14 Envases Universales de México: 231.22 kg (174.82 metals, 56.40 cyanide), 11 years, 2007–2024; as reported 231.22
 15 Honda de México: 216.19 kg (207.38 metals, 8.81 cyanide), 9 years, 2004–2014; as reported 216.19
 16 Precitubo: 134.61 kg (134.34 metals, 0.27 cyanide), 16 years, 2004–2024; as reported 134.61
 17 Industrias Petroquímicas Mexicanas: 104.26 kg (100.72 metals, 3.54 cyanide), 2 years, 2004–2006; as reported 104.26
 18 BorgWarner Morse Systems México: 72.24 kg (68.77 metals, 3.47 cyanide), 9 years, 2004–2024; as reported 72.24
 19 Zoltek de México: 53.75 kg (49.66 metals, 4.09 cyanide), 4 years, 2010–2013; as reported 16,536.86
 20 Onity Industrial: 42.85 kg (42.20 metals, 0.65 cyanide), 2 years, 2004–2005; as reported 42.85
 21 Sanmina SCI: 40.01 kg (37.43 metals, 2.59 cyanide), 10 years, 2004–2021; as reported 40.01
 22 Mexichem Derivados (planta El Salto): 34.72 kg (28.98 metals, 5.74 cyanide), 13 years, 2004–2016; as reported 34.72
 23 Cromadora Hermanos Pulido: 21.00 kg (21.00 metals, 0.00 cyanide), 1 years, 2004; as reported 21.00
 24 Mexichem Soluciones Integrales: 19.32 kg (19.29 metals, 0.03 cyanide), 3 years, 2012–2018; as reported 564.64
 25 DSM Nutritional Products México: 10.77 kg (10.36 metals, 0.41 cyanide), 7 years, 2004–2023; as reported 10.77
 26 QAPI: 10.77 kg (10.77 metals, 0.00 cyanide), 2 years, 2006–2007; as reported 10.77
 27 Maquiladora de Oleaginosas: 8.70 kg (8.55 metals, 0.16 cyanide), 2 years, 2013–2014; as reported 8.70
 28 Infineum México: 7.74 kg (6.87 metals, 0.87 cyanide), 8 years, 2004–2013; as reported 7.74
 29 IBM de México: 2.56 kg (0.50 metals, 2.05 cyanide), 3 years, 2006–2009; as reported 173.93
 30 SemMaterials México: 2.17 kg (1.86 metals, 0.31 cyanide), 1 years, 2009; as reported 2.17
 31 Empaques Moldeados de América: 1.78 kg (0.51 metals, 1.26 cyanide), 2 years, 2006–2007; as reported 1.78
 32 Pemex Refinación: 0.74 kg (0.70 metals, 0.04 cyanide), 5 years, 2004–2009; as reported 32.76
 33 Barras Metálicas: 0.29 kg (0.28 metals, 0.01 cyanide), 1 years, 2006; as reported 0.29
 34 Virbac México: 0.24 kg (0.23 metals, 0.01 cyanide), 2 years, 2007–2009; as reported 289.35
 35 Plásticos Rex: 0.20 kg (0.19 metals, 0.00 cyanide), 1 years, 2008; as reported 0.20
 36 Effem México: 0.08 kg (0.06 metals, 0.02 cyanide), 1 years, 2008; as reported 0.08
 37 Aluminio y Tecnologías Siderúrgicas: 0.04 kg (0.02 metals, 0.02 cyanide), 1 years, 2007; as reported 0.04
 38 Cemex Concretos: 0.02 kg (0.02 metals, 0.00 cyanide), 1 years, 2006; as reported 0.02
 39 Cromados Rivera: 0.00 kg (0.00 metals, 0.00 cyanide), 2 years, 2005–2007; as reported 0.00
 40 Tyco Valves and Controls de México: 0.00 kg (0.00 metals, 0.00 cyanide), 1 years, 2010; as reported 0.00
ok: 96 rows, sentences and counts match
```

## /contamina · `web/contamina.html`

### C1. How many companies: 56, not 39

- **Page and line:** `web/contamina.html`, l. 8, 13, 162, 169 (before: l. 8, 13, 158, 165 of 517d286)
- **Before:**
  - Los registros oficiales de descargas contaminantes al Río Santiago nombran a 39 empresas y puntos de descarga, y el daño a la salud está documentado.
  - Las 39 empresas y puntos de descarga señalados en registros oficiales y el daño a la salud, con fuentes.
  - Dos registros públicos nombran empresas en la cuenca del Río Santiago y Chapala.
  - Entre los dos suman 39 empresas y puntos de descarga:
  - Ver las 39 empresas y puntos de descarga
- **Now:**
  - Dos registros oficiales nombran a 56 empresas y puntos de descarga en la cuenca del Río Santiago, y el daño a la salud está documentado.
  - Las 56 empresas y puntos de descarga que nombran dos registros oficiales y el daño a la salud, con fuentes.
  - Dos registros públicos nombran empresas en la cuenca del Río Santiago.
  - Entre los dos suman 56 empresas y puntos de descarga; 12 aparecen en los dos:
  - Ver las 56 empresas y puntos de descarga
- **Source:** [Gobierno de Jalisco, first part of the REUDAC, dated «5 de febrero 2020» (PDF, 1 page)](https://drive.google.com/file/d/1UzfDnXJ0MwzNB_WDz9OsoASqQiWyxepy/view), PDF p. 1. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; page image read too.
  - Exact words: «las cuales pudieran estar ligadas a las siguientes empresas:»
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  40 companies in the RETC + 28 names in the REUDAC − 12 in both = 56
  in both: BorgWarner Morse Systems México, Casa Cuervo (José Cuervo), Cromadora Hermanos Pulido, Empaques Modernos de Guadalajara, Hershey México, Honda de México, Maquiladora de Oleaginosas, Mexichem Derivados (planta El Salto), Nestlé (plantas de Ocotlán), Quimi-Kao, Urrea Herramientas Profesionales, Zoltek de México
  ```

- **Note:** 40 companies in the RETC extract (its 56 registrations, grouped by us) + 28 names in the REUDAC list − 12 in both = 56. It is a coincidence that the extract also has 56 registrations. «y Chapala» came out because the extract covers five municipalities by the Santiago and none on the lake's shore.

### C2. Lede: Las Pintas pumps again in part

- **Page and line:** `web/contamina.html`, l. 156 (before: l. 152 of 517d286)
- **Before:**
  - El Sistema Intermunicipal de los Servicios de Agua Potable y Alcantarillado (SIAPA) reconoce que desde diciembre de 2025 empeoró la calidad del agua que entraba por el canal de Las Pintas, y en octubre el gobernador Pablo Lemus anunció que dejaría de usar ese sistema, con menos agua para repartir durante meses.
- **Now:**
  - El Sistema Intermunicipal de los Servicios de Agua Potable y Alcantarillado (SIAPA) reconoce que desde diciembre de 2025 empeoró la calidad del agua que entraba por el canal de Las Pintas, y en octubre el gobernador Pablo Lemus anunció que dejaría de usar ese sistema, con menos agua para repartir durante meses; en noviembre volvió a usarse en parte.
- **Source:** [Crónica Jalisco, 18 Nov 2026](https://www.cronica.com.mx/jalisco/bienestar/2026/11/18/lemus-preve-reducir-tandeos-de-agua-en-diciembre-con-recuperacion-de-bombeo/). Opened 31 Dec 2026, 12:36:09 UTC: live page, saved and read.
  - Exact words: «El mandatario aclaró que el antiguo acueducto de Chapala ya se está utilizando parcialmente, pero todavía no se almacena agua en la presa Las Pintas, debido a que continúan los trabajos de limpieza y dragado.»
- **Source:** [Publimetro, 17 Nov 2026](https://www.publimetro.com.mx/jalisco/2026/11/17/jalisco-recupera-54-del-caudal-perdido-al-activar-segundo-bombeo-en-las-pintas/). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «luego de que este martes 17 de noviembre entró en funcionamiento el segundo equipo de bombeo de Las Pintas.»
- **Source:** [Expansión Política, 7 Oct 2026](https://politica.expansion.mx/estados/2026/10/07/guadalajara-tendra-menos-agua-por-seis-meses-crisis). Opened 31 Dec 2026, 12:36:08 UTC: live page, saved and read.
  - Exact words: «SIAPA reconoció que se produjo un deterioro significativo de la calidad del agua que ingresaba al Canal de Las Pintas desde diciembre de 2025»
  - Exact words: «anunció que suspenderá el uso del agua de la Presa Las Pintas y el antiguo sistema de abastecimiento Chapala»
- **Note:** Only «; en noviembre volvió a usarse en parte» is new.

### C3. Lede: the river, without «río abajo… Poncitlán»

- **Page and line:** `web/contamina.html`, l. 156 (before: l. 152 of 517d286)
- **Before:**
  - Río abajo, en El Salto, Juanacatlán y Poncitlán, el Santiago es uno de los ríos más contaminados de México: los registros oficiales nombran a 39 empresas y puntos de descarga, y los estudios encuentran metales en la sangre y daño en el ADN de quienes viven ahí.
- **Now:**
  - La cuenca del Santiago es una de las más contaminadas de México, según afirmó en 2017 la Procuraduría Federal de Protección al Ambiente (Profepa) (CNDH, Recomendación 134/2022).
  - Dos registros oficiales nombran a 56 empresas y puntos de descarga, y los estudios encuentran metales en la sangre y daño en el ADN de habitantes de El Salto y Juanacatlán.
- **Source:** [CNDH, Recomendación 134/2022, 30 June 2022 (PDF, 204 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2022-07/REC_2022_134.pdf#page=36), PDF p. 36. Opened 31 Dec 2026, 12:31:06 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «La PROFEPA, en su Recomendación emitida en 2017, afirmó que la cuenca del río Santiago es una de las más contaminadas de México, con presencia de altas cantidades de metales pesados provenientes de los corredores industriales a orillas del mismo.»
- **Source:** [CIATEJ for FONNOR and Semadet, water-quality diagnosis, «Agosto 10, 2022» (PDF, 269 pages)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2024/04/Diagnostico-de-calidad-del-agua-en-los-rios-Santiago-y-Zula-y-sus-afluentes-1.pdf#page=35), PDF p. 35. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «Presa Corona»
  - Exact words: «Poncitlán»
- **Source:** [Milenio, 18 Nov 2025](https://www.milenio.com/comunidad/contaminacion-rio-santiago-intoxica-habitantes-salto). Opened 31 Dec 2026, 13:05:50 UTC: the live page answers 403 from this machine; read in the project's archived copy of the page.
  - Exact words: «demostró que el 100% de las personas analizadas tienen presencia de metales pesados como plomo, aluminio y níquel en su sangre y orina.»
- **Source:** [Toxics 13(10), 887, 2025, doi 10.3390/toxics13100887 (open access, CC BY)](https://doi.org/10.3390/toxics13100887). Opened 31 Dec 2026, 12:28:09 UTC: full text from Europe PMC's public service (https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12568238/fullTextXML): the publisher's page answers 403 from this machine.
  - Exact words: «DNA damage was primarily localized in El Salto–Juanacatlán, Puente Grande, and Cuenca del Ahogado.»
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  40 companies in the RETC + 28 names in the REUDAC − 12 in both = 56
  in both: BorgWarner Morse Systems México, Casa Cuervo (José Cuervo), Cromadora Hermanos Pulido, Empaques Modernos de Guadalajara, Hershey México, Honda de México, Maquiladora de Oleaginosas, Mexichem Derivados (planta El Salto), Nestlé (plantas de Ocotlán), Quimi-Kao, Urrea Herramientas Profesionales, Zoltek de México
  ```

- **Note:** The old sentence put Poncitlán downriver of the city's intake; Presa Corona, where the old system takes its water, is in Poncitlán. «Uno de los ríos más contaminados de México» had no source beside it; now it is Profepa's statement, as the CNDH quotes it.

### C4. REUDAC: date, and no sampling year

- **Page and line:** `web/contamina.html`, l. 164 (before: l. 160 of 517d286)
- **Before:**
  - REUDAC (2020): el Gobierno de Jalisco muestreó descargas en 2019 y encontró aguas residuales con al menos un contaminante por encima de la norma que, según el propio gobierno, «pudieran estar ligadas» a 29 empresas (documento oficial, El Informador).
- **Now:**
  - REUDAC (5 de febrero de 2020): en la primera parte de su Registro Estatal Único de Descargas y Aportes Contaminantes, el Gobierno de Jalisco muestreó descargas y encontró aguas residuales con al menos un contaminante por encima de la norma que, según el propio gobierno, «pudieran estar ligadas» a 29 empresas (documento oficial, El Informador).
- **Source:** [Gobierno de Jalisco, first part of the REUDAC, dated «5 de febrero 2020» (PDF, 1 page)](https://drive.google.com/file/d/1UzfDnXJ0MwzNB_WDz9OsoASqQiWyxepy/view), PDF p. 1. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; page image read too.
  - Exact words: «5 de febrero 2020»
  - Exact words: «Como parte de la primera parte del Registro Estatal Único de Descargas y Aportes Contaminantes (REUDAC), realizamos el muestreo para identificar presencia de contaminantes básicos y metales, del que resultaron descargas de aguas residuales con al menos un contaminante por encima del parámetro permitido por la NOM, las cuales pudieran estar ligadas a las siguientes empresas:»
- **Source:** [El Informador, «5 de febrero de 2020 - 17:58 hs»](https://www.informador.mx/jalisco/Gobierno-de-Jalisco-senala-a-29-empresas-por-contaminacion-en-el-Rio-Santiago-20200205-0135.html). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «se dio a conocer la primera parte del Registro Estatal Único de Descargas, en el que 29 empresas pudieran estar ligadas a descargas de contaminantes básicos y metales en el afluente.»
- **Note:** Neither document gives the year of the sampling, so «en 2019» came out. The Drive file opened without a login.

### C5. REUDAC: 29 entries, 28 names

- **Page and line:** `web/contamina.html`, l. 164 (before: l. 160 of 517d286)
- **Before:**
  - En la tabla, la Porcícola Los Arámbula y el Lienzo Charro Taretán van en una sola fila, como un solo punto de descarga.
- **Now:**
  - El documento numera 29; aquí son 28 porque Nestlé aparece dos veces, por Ocotlán y por Zula.
- **Source:** [Gobierno de Jalisco, first part of the REUDAC, dated «5 de febrero 2020» (PDF, 1 page)](https://drive.google.com/file/d/1UzfDnXJ0MwzNB_WDz9OsoASqQiWyxepy/view), PDF p. 1. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; page image read too.
  - Exact words: «Descarga Porcícola Los Arámbula y Lienzo Charro Taretán»
  - Exact words: «Nestle Servicios Industriales S.A. de C.V. (Ocotlán)»
  - Exact words: «Nestle Servicios Industriales S.A. de C.V. (Zula)»
- **Note:** Entry 10 of the list is the Porcícola and the Lienzo Charro together: they are one entry in the document, so the old explanation of 28 was wrong. Entries 21 and 22 are Nestlé's.

### C6. RETC: 40 companies, 2004–2024

- **Page and line:** `web/contamina.html`, l. 165 (before: l. 161 of 517d286)
- **Before:**
  - RETC: los metales y el cianuro que las propias empresas reportaron haber arrojado al agua en El Salto, Zapotlanejo, Poncitlán y Ocotlán al Registro de Emisiones y Transferencia de Contaminantes de la Semarnat (las 21 con más kilos; el periodo reportado varía por empresa, dentro de 2004–2018).
- **Now:**
  - RETC (2004–2024): 40 empresas reportaron haber arrojado al agua arsénico, cadmio, cromo, mercurio, níquel, plomo o cianuro en El Salto, Zapotlanejo, Poncitlán y Ocotlán, según el Registro de Emisiones y Transferencia de Contaminantes de la Semarnat.
  - En Juanacatlán no lo reportó ninguna.
  - Son cifras de las propias empresas, no análisis de laboratorio.
- **Source:** [SEMARNAT, RETC, index page](http://sinat.semarnat.gob.mx/retc/retc/index.php). Opened 31 Dec 2026, 12:31:05 UTC: live page, saved and read.
  - Exact words: «Archivo de Excel con datos del RETC, de los cuales se verificó la información y cumplieron con los criterios establecidos.»
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  40 companies in the RETC + 28 names in the REUDAC − 12 in both = 56
  in both: BorgWarner Morse Systems México, Casa Cuervo (José Cuervo), Cromadora Hermanos Pulido, Empaques Modernos de Guadalajara, Hershey México, Honda de México, Maquiladora de Oleaginosas, Mexichem Derivados (planta El Salto), Nestlé (plantas de Ocotlán), Quimi-Kao, Urrea Herramientas Profesionales, Zoltek de México
  ```

- **Figures:** Rows of those substances with water above zero in SEMARNAT's yearly workbooks, 2004–2024 (`pruebas/origen.py`):

  ```text
  El Salto: 1,009, Zapotlanejo: 88, Poncitlán: 73, Ocotlán: 42, Juanacatlán: 0
  ```

- **Note:** «Las 21 con más kilos» was false: Grivatec, Mexichem Soluciones Integrales and Onity Industrial were missing (see «The old table» below).

### C7. The table's heading

- **Page and line:** `web/contamina.html`, l. 171 (before: l. 167 of 517d286)
- **Before:**
  - Empresa | Señalada en el REUDAC | Metales y cianuro al agua, RETC (kg)
- **Now:**
  - Empresa | REUDAC, 2020 | Años con reporte en el RETC, 2004–2024 | Kilos al agua, sin los que están en revisión
- **Note:** The rows are in «The companies' table» below.

### C8. Notes under the table

- **Page and line:** `web/contamina.html`, l. 226, 227 (before: l. 210 of 517d286)
- **Before:**
  - Tabla elaborada por Agua GDL.
  - La columna del REUDAC sigue el documento oficial de 2020 y la cobertura de El Informador; los kilos de la columna RETC son cifras que las propias empresas reportaron al Registro de Emisiones y Transferencia de Contaminantes de la Semarnat (2004–2018).
  - La nota de RT en Español (RT, enero de 2020) difundió en 2020 varias de estas cifras (Zoltek, Cuervo, Celanese, Nestlé y un combinado de Hershey, Honda y Quimi-Kao); estamos cotejando las demás contra el RETC público.
  - Son cifras autorreportadas, así que pueden quedarse cortas, y el artículo atribuye algunas a periodos más cortos que 2004–2018.
  - Los kilos de la columna RETC incluyen metales y cianuro, con el periodo que cada empresa reportó.
- **Now:**
  - Tabla elaborada por Agua GDL, en orden alfabético.
  - La columna del REUDAC sigue el documento del 5 de febrero de 2020.
  - Los años y los kilos son los que cada empresa reportó al agua en el RETC verificado de la Semarnat: seis metales (arsénico, cadmio, cromo, mercurio, níquel, plomo y sus compuestos) y cianuro.
  - Juntamos los establecimientos de cada empresa (los 401 renglones, en CSV).
  - En las dos últimas columnas, una raya quiere decir que el RETC no tiene reportes de esas sustancias en esos municipios, no que la empresa no descargue.
  - Otras siete reportaron menos de un kilo en total: Aluminio y Tecnologías Siderúrgicas, Barras Metálicas, Cemex Concretos, Cromados Rivera, Effem México, Plásticos Rex y Tyco Valves and Controls de México.
  - Como son cifras autorreportadas, pueden quedarse cortas o pasarse.
- **Source:** [SEMARNAT, RETC, index page](http://sinat.semarnat.gob.mx/retc/retc/index.php). Opened 31 Dec 2026, 12:31:05 UTC: live page, saved and read.
  - Exact words: «Archivo de Excel con datos del RETC, de los cuales se verificó la información y cumplieron con los criterios establecidos.»
- **Source:** [RT en Español, 23 Jan 2020](https://actualidad-rt.com/actualidad/340761-envenenamiento-ninos-mexico-rio-contaminacion-trasnacionales). Opened 31 Dec 2026, 12:31:04 UTC: live page, saved and read.
  - Exact words: «la compañía suiza de alimentos Nestlé, que arrojó al menos 82,6 kilogramos de contaminantes al agua de 2018 a 2013»
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  under 1 kg in all (7): Aluminio y Tecnologías Siderúrgicas, Barras Metálicas, Cemex Concretos, Cromados Rivera, Effem México, Plásticos Rex, Tyco Valves and Controls de México
  ```

- **Note:** The old column mixed periods: for four companies its kilos are RT's shorter ones (see «The old table»). «Pueden quedarse cortas o pasarse»: the caveat now runs in both directions.

### C9. Two names, one address

- **Page and line:** `web/contamina.html`, l. 227 (new)
- **Before:** nothing
- **Now:**
  - Plásticos Rex y Mexichem Soluciones Integrales dieron la misma dirección en Poncitlán; las contamos aparte porque no confirmamos que sean la misma empresa.
- **Figures:** SEMARNAT's verified workbooks, sheet «Datos Generales» (`pruebas/origen.py … --rows 2008 PRE6E1406611 2012 MSI6E1406611`):

  ```text
  retc 2008.xlsx, sheet «Datos Generales», row 1926: PRE6E1406611 | PLASTICOS REX S.A. DE C.V. | 326120 | Fabricación de tubería y conexiones, y tubos para embalaje | Articulos y productos plasticos | 6E | Fabricacion de productos y articulos de plastico | PRODUCCION DE TUBERIAS DE PVC | 0 | 0 | 20°22'50" | 102°57'30" | CARRETERA GUADALAJARA OCOTLAN | KM. 60.4 | EJIDO SAN SEBASTIAN | JALISCO | Poncitlan | 45950
  retc 2012.xlsx, sheet «Datos Generales», row 1218: MSI6E1406611 | MEXICHEM SOLUCIONES INTEGRALES S.A. DE C.V. | Articulos y productos plasticos | 326120 | Fabricación de tubería y conexiones, y tubos para embalaje. | 6E | PRODUCCION DE TUBERIAS DE PVC | 20°22'50" | 102°57'30" | CARRETERA GUADALAJARA-OCOTLAN | KM.60.4 | INFONAVIT EL ROMEREÑO | GRANJAS SAN MIGUEL | EJIDO SAN SEBASTIAN | PONCITLAN | Poncitlan | JALISCO | 45950
  ```

- **Note:** Found by comparing the address and the coordinates of the 56 registrations in SEMARNAT's yearly sheets: it is the only pair we count apart that shares both. If they were one company, the count would be 55, and Nestlé eleventh of 39. We found no document that says they are, so the page counts them apart and says why.

### C10. Profepa's inspections of Casa Cuervo and Siete Leguas

- **Page and line:** `web/contamina.html`, l. 228 (new)
- **Before:** nothing
- **Now:**
  - Las inspecciones de la Profepa.
  - En la respuesta del Gobierno de México a la Comisión para la Cooperación Ambiental, del 25 de septiembre de 2023, las inspecciones a las descargas de la planta Camichines de Casa Cuervo, en Zapotlanejo, y de la fábrica La Vencedora de Tequila Siete Leguas, en Atotonilco el Alto, aparecen «Sin irregularidades»; las de otra planta de Casa Cuervo, en Tequila, con «Irregularidades leves» (pp. 39 y 40).
  - No es una respuesta al muestreo de Jalisco: esa tabla no trae fechas, y la lista del REUDAC no dice de qué planta de José Cuervo es la descarga.
- **Source:** [Government of Mexico, answer to the Commission for Environmental Cooperation, SEM-23-003, 25 Sept 2023 (PDF, 53 pages; printed page = PDF page − 4)](https://www.cec.org/wp-content/uploads/wpallimport/files/23-3-rsp_es_redacted.pdf#page=1), PDF p. 1. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; page images of 43 and 44 read too.
  - Exact words: «RESPUESTA DE LOS ESTADOS UNIDOS MEXICANOS»
  - Exact words: «Ciudad de México, a 25 de septiembre de 2023.»
- **Source:** [Government of Mexico, answer to the Commission for Environmental Cooperation, SEM-23-003, 25 Sept 2023 (PDF, 53 pages; printed page = PDF page − 4)](https://www.cec.org/wp-content/uploads/wpallimport/files/23-3-rsp_es_redacted.pdf#page=43), PDF p. 43. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; page images of 43 and 44 read too.
  - Exact words: «De igual manera, la PROFEPA comunicó que por parte de su Subprocuraduría de Inspección Industrial se han llevado a cabo las acciones de inspección en materia de descarga de aguas residuales, tal como se describen a continuación:»
- **Source:** [Government of Mexico, answer to the Commission for Environmental Cooperation, SEM-23-003, 25 Sept 2023 (PDF, 53 pages; printed page = PDF page − 4)](https://www.cec.org/wp-content/uploads/wpallimport/files/23-3-rsp_es_redacted.pdf#page=44), PDF p. 44. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; page images of 43 and 44 read too.
  - Exact words: «Sin irregularidades»
  - Exact words: «Irregularidades leves»
  - Exact words: «Zapotlanejo»
  - Exact words: «Atotonilco el Alto»
- **Source:** [Gobierno de Jalisco, first part of the REUDAC, dated «5 de febrero 2020» (PDF, 1 page)](https://drive.google.com/file/d/1UzfDnXJ0MwzNB_WDz9OsoASqQiWyxepy/view), PDF p. 1. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; page image read too.
  - Exact words: «Descarga José Cuervo (Punto de Descarga)»
  - Exact words: «Descarga Tequila 7 Leguas Fábrica Vencedora»
- **Note:** Read on the page images of PDF pages 43 and 44 (printed 39 and 40): Tequila Siete Leguas, S.A. de C.V. (Fabrica de Tequila la Vencedora), Atotonilco el Alto, «Sin irregularidades»; Casa Cuervo, S.A. de C.V. (Planta Camichines), Zapotlanejo, «Sin irregularidades»; Casa Cuervo, S.A. de C.V., Tequila, «Irregularidades leves». The table has no column of dates.

### C11. «Pudieran estar ligadas»: announced, not handed over

- **Page and line:** `web/contamina.html`, l. 230 (before: l. 212 of 517d286)
- **Before:**
  - «Pudieran estar ligadas» es la redacción oficial: el gobierno entregó la lista al gobierno federal para que la Conagua, que es la que puede sancionar, determinara responsabilidades.
  - No es una sentencia.
- **Now:**
  - «Pudieran estar ligadas» es la redacción oficial, no una sentencia: el 5 de febrero de 2020 el gobierno anunció que reportaría los hallazgos al Gobierno federal esa misma semana, para que la Conagua «determine si hay responsabilidad o no por parte de los corporativos» (El Informador).
- **Source:** [El Informador, «5 de febrero de 2020 - 17:58 hs»](https://www.informador.mx/jalisco/Gobierno-de-Jalisco-senala-a-29-empresas-por-contaminacion-en-el-Rio-Santiago-20200205-0135.html). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «Se dijo que estos hallazgos serían reportados al Gobierno federal en una reunión esta misma semana para que la Comisión Nacional del Agua determine si hay responsabilidad o no por parte de los corporativos.»
- **Source:** [Gobierno de Jalisco, first part of the REUDAC, dated «5 de febrero 2020» (PDF, 1 page)](https://drive.google.com/file/d/1UzfDnXJ0MwzNB_WDz9OsoASqQiWyxepy/view), PDF p. 1. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; page image read too.
  - Exact words: «las cuales pudieran estar ligadas a las siguientes empresas:»
- **Note:** The source only announces the handover for that week. The next sentence of the page (479 permit holders, three inspectors) did not change.

### C12. The figures under review: the rule and the total

- **Page and line:** `web/contamina.html`, l. 231, 232 (new)
- **Before:** nothing
- **Now:**
  - Las cifras en revisión
  - Seis empresas tienen un año en el que reportaron más de diez veces lo de cualquier otro de sus años.
  - No sumamos esos años en la tabla, igual que las cuatro cifras de Nestlé de 2021 a 2023 que ya estaban en revisión: son 45,607.77 de los 57,822.94 kg reportados, el 79%.
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  en revisión: 45,607.77 of 57,822.94 kg (78.9%); left: 12,215.17
    Nestlé (plantas de Ocotlán): 2021 a 2023, 18,555.38 kg, 160.0 times its next-highest year; left 283.20
    Zoltek de México: 2013, 16,483.11 kg, 309.8 times its next-highest year; left 53.75
    Casa Cuervo (José Cuervo): 2013, 9,531.46 kg, 50.1 times its next-highest year; left 901.72
    Mexichem Soluciones Integrales: 2017, 545.32 kg, 28.4 times its next-highest year; left 19.32
    Virbac México: 2009, 289.11 kg, 1,204.1 times its next-highest year; left 0.24
    IBM de México: 2006, 171.37 kg, 67.2 times its next-highest year; left 2.56
    Pemex Refinación: 2004, 32.02 kg, 92.5 times its next-highest year; left 0.74
  ```

- **Note:** Our rule, said as ours: a company's year is held when it is more than ten times that company's next-highest year. It holds six company-years; Nestlé's four figures of 2021 to 2023 were already under review on /contamina-nestle#en-revision.

### C13. The figures under review: why they may be slips

- **Page and line:** `web/contamina.html`, l. 233 (new)
- **Before:** nothing
- **Now:**
  - Pueden ser errores de captura o de unidades, como un gramo escrito como kilo.
  - Es nuestra lectura: la Semarnat publica esas cifras en su base verificada.
  - En el reporte de Casa Cuervo de 2013, el cadmio viene en dos renglones, uno con 0.6619 kg (sus compuestos) y otro con 661.9: mil veces más.
  - Con el arsénico pasa casi lo mismo: 0.364045 y 364.04.
  - Los dos renglones altos suman 1,025.94 de sus 9,531.46 kg en revisión; los demás no traen esa pista.
  - En el reporte de Zoltek del mismo año, el níquel, el cromo y el plomo llevan 4,666 kg cada uno; en 2012 llevaban 13.62, 14.09 y 14.09 kg.
- **Source:** [SEMARNAT, RETC, index page](http://sinat.semarnat.gob.mx/retc/retc/index.php). Opened 31 Dec 2026, 12:31:05 UTC: live page, saved and read.
  - Exact words: «Archivo de Excel con datos del RETC, de los cuales se verificó la información y cumplieron con los criterios establecidos.»
- **Figures:** SEMARNAT's verified workbooks:

  ```text
  retc 2013.xlsx, sheet «Emisiones y Transferencias», Casa Cuervo, Planta Los Camichines (CCU301412411), column «agua»:
    row 2224: Cadmio (compuestos) = 0.6619 kg
    row 2225: Níquel (compuestos) = 1924.4107168 kg
    row 2226: Mercurio (compuestos) = 0.033095 kg
    row 2227: Cianuro inorgánico/orgánico = 223.3670569 kg
    row 2228: Arsénico (compuestos) = 0.364045 kg
    row 2229: Mercurio = 3044.37 kg
    row 2230: Cromo (compuestos) = 3312.3095 kg
    row 2231: Cadmio = 661.9 kg
    row 2233: Arsénico = 364.04 kg
    sum: 9,531.46 kg
  retc 2013.xlsx, sheet «Emisiones y Transferencias», Zoltek de México (ZME5S1407011), column «agua»:
    row 16221: Níquel (compuestos) = 4666 kg
    row 16222: Mercurio = 93.32 kg
    row 16223: Cadmio = 933.2 kg
    row 16224: Cromo (compuestos) = 4666 kg
    row 16225: Cianuro inorgánico/orgánico = 803.4852 kg
    row 16226: Plomo (compuestos) = 4666 kg
    row 16227: Arsénico = 655.1064 kg
    sum: 16,483.11 kg
  retc 2012.xlsx, sheet «Emisiones y Transferencias», Zoltek de México (ZME5S1407011), column «agua»:
    row 14544: Cianuro inorgánico/orgánico = 4.085897 kg/año
    row 14545: Mercurio = 0.281786 kg/año
    row 14546: Arsénico = 4.2127007 kg/año
    row 14547: Cadmio = 2.81786 kg/año
    row 14548: Cromo (compuestos) = 14.0893 kg/año
    row 14549: Níquel (compuestos) = 13.6243531 kg/año
    row 14550: Plomo (compuestos) = 14.0893 kg/año
    sum: 53.20 kg
  ```

- **Note:** An inference, written as one. 661.9 ÷ 0.6619 = 1,000; 364.04 ÷ 0.364045 = 999.99, hence «casi lo mismo». 661.9 + 364.04 = 1,025.94. Mercury has two rows as well, 3,044.37 and 0.033095, but they are about 92,000 times apart, not a thousand; chromium, nickel and cyanide have one row each.

### C14. The request to Semarnat

- **Page and line:** `web/contamina.html`, l. 234 (new)
- **Before:** nothing
- **Now:**
  - El 1 de diciembre de 2026 le pedimos por transparencia a la Semarnat esos dos reportes de 2013, con la cantidad y la unidad, y el registro de su verificación (folio 340026700724526).
  - El plazo para responder vence el 15 de enero de 2027.
  - Las cifras que sí sumamos tampoco están comprobadas: solo no rebasan esa regla.
  - Y la regla no sirve para una empresa con un solo año de reporte.
- **Note:** Folio 340026700724526, filed on 1 December 2026 on the Plataforma Nacional de Transparencia; answer due on 15 January 2027, both read in this session in the platform's own list of our requests (private file; the folio is public). The last two sentences are the rule's limits: ours.

### C15. The table of the figures under review

- **Page and line:** `web/contamina.html`, l. 236, 239, 240, 241, 242, 243, 244, 245 (new)
- **Before:** nothing
- **Now:**
  - Empresa | Año en revisión | Su siguiente año más alto, en kilos | Kilos en revisión
  - Casa Cuervo (José Cuervo) | 2013 | 190.41 (2007) | 9,531.46
  - IBM de México | 2006 | 2.55 (2009) | 171.37
  - Mexichem Soluciones Integrales | 2017 | 19.18 (2018) | 545.32
  - Nestlé (plantas de Ocotlán) | 2021 a 2023 | 116.00 (2004) | 18,555.38
  - Pemex Refinación | 2004 | 0.35 (2006) | 32.02
  - Virbac México | 2009 | 0.24 (2007) | 289.11
  - Zoltek de México | 2013 | 53.20 (2012) | 16,483.11
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
    Nestlé (plantas de Ocotlán): 2021 a 2023, 18,555.38 kg, 160.0 times its next-highest year; left 283.20
    Zoltek de México: 2013, 16,483.11 kg, 309.8 times its next-highest year; left 53.75
    Casa Cuervo (José Cuervo): 2013, 9,531.46 kg, 50.1 times its next-highest year; left 901.72
    Mexichem Soluciones Integrales: 2017, 545.32 kg, 28.4 times its next-highest year; left 19.32
    Virbac México: 2009, 289.11 kg, 1,204.1 times its next-highest year; left 0.24
    IBM de México: 2006, 171.37 kg, 67.2 times its next-highest year; left 2.56
    Pemex Refinación: 2004, 32.02 kg, 92.5 times its next-highest year; left 0.74
  ```

- **Figures:** Kilos per year (metals plus cyanide), from the CSV:

  ```text
  Casa Cuervo (José Cuervo): 2005 78.50, 2007 190.41, 2012 20.72, 2013 9,531.46, 2014 1.75, 2015 2.04, 2016 145.98, 2017 85.68, 2018 112.48, 2019 122.58, 2020 100.81, 2021 21.35, 2024 19.42
  IBM de México: 2006 171.37, 2008 0.0045, 2009 2.55
  Mexichem Soluciones Integrales: 2012 0.14, 2017 545.32, 2018 19.18
  Nestlé (plantas de Ocotlán): 2004 116.00, 2007 25.85, 2013 38.19, 2014 18.55, 2015 7.26, 2016 18.66, 2021 13,969.61, 2022 4,565.64, 2023 77.72, 2024 1.11
  Pemex Refinación: 2004 32.02, 2005 0.0003, 2006 0.35, 2007 0.14, 2009 0.25
  Virbac México: 2007 0.24, 2009 289.11
  Zoltek de México: 2010 0.52, 2011 0.03, 2012 53.20, 2013 16,483.11
  ```


### C16. Where the water comes from: the old system

- **Page and line:** `web/contamina.html`, l. 254 (before: l. 218 of 517d286)
- **Before:**
  - 6 de cada 10 litros venían de Chapala antes del cierre: 44% por el acueducto y 19% por el «sistema antiguo», el que el SIAPA dejó de usar, según estimaciones del especialista Juan Pablo Macías con datos del SIAPA (El Informador).
  - Un estudio académico da cifras parecidas: «Entre 2017 y 2022, el SIAPA suministraba un promedio de 10.1 m³/s: 6.3 de Chapala, 2.8 de pozos y manantiales y 1.1 de la presa Calderón», y extraía en promedio 5.0 m³/s por el acueducto y 1.8 m³/s del sistema del río Santiago (McCulligh, Revista de El Colegio de San Luis, 2024).
- **Now:**
  - 6 de cada 10 litros venían de Chapala antes del cierre: 44% por el acueducto y 19% por el «sistema antiguo», el que se suspendió en octubre, según estimaciones del especialista Juan Pablo Macías con datos del SIAPA (El Informador).
  - En noviembre volvió a usarse en parte: el día 17 entró en funcionamiento el segundo equipo de bombeo de Las Pintas y, según el gobernador, los dos aportaban mil 360 de los cerca de 2 mil 500 litros por segundo que se dejaron de conducir (Publimetro, Crónica Jalisco).
  - El 14 de diciembre, el gobernador dijo que ya se habían recuperado 2 mil 100 de los 2 mil 500 (Excélsior).
  - Un estudio académico da cifras parecidas a las de antes del cierre: «Entre 2017 y 2022, el SIAPA suministraba un promedio de 10.1 m³/s: 6.3 de Chapala, 2.8 de pozos y manantiales y 1.1 de la presa Calderón», y extraía en promedio 5.0 m³/s por el acueducto y 1.8 m³/s del sistema del río Santiago (McCulligh, Revista de El Colegio de San Luis, 2024).
- **Source:** [El Informador, 7 Oct 2026](https://www.informador.mx/jalisco/chapala-aporta-6-de-cada-10-litros-asi-se-distribuye-el-agua-en-guadalajara-ante-la-rotacion-por-el-cierre-del-sistema-antiguo-20261007-0073.html). Opened 31 Dec 2026, 12:36:09 UTC: live page, saved and read.
  - Exact words: «el Sistema Antiguo aporta 2.36 metros cúbicos por segundo (m³/s) para la ciudad, lo que representa el 19% del caudal total»
- **Source:** [Publimetro, 17 Nov 2026](https://www.publimetro.com.mx/jalisco/2026/11/17/jalisco-recupera-54-del-caudal-perdido-al-activar-segundo-bombeo-en-las-pintas/). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «Jalisco recuperó 54% de la capacidad de conducción de agua que había perdido tras el cierre de su antiguo sistema de abastecimiento, luego de que este martes 17 de noviembre entró en funcionamiento el segundo equipo de bombeo de Las Pintas.»
  - Exact words: «El gobernador Pablo Lemus Navarro informó que los dos equipos aportan mil 360 litros por segundo, de los aproximadamente dos mil 500 que se dejaron de conducir cuando se suspendió el sistema anterior.»
- **Source:** [Crónica Jalisco, 18 Nov 2026](https://www.cronica.com.mx/jalisco/bienestar/2026/11/18/lemus-preve-reducir-tandeos-de-agua-en-diciembre-con-recuperacion-de-bombeo/). Opened 31 Dec 2026, 12:36:09 UTC: live page, saved and read.
  - Exact words: «el primer sistema de bombeo fue encendido hace ocho días y permitió recuperar 680 L/s, mientras que el segundo comenzó a operar este martes 17 de noviembre, con otros 680 L/s.»
- **Source:** [Excélsior, «14 de diciembre de 2026 - 14:50 Hrs»](https://www.excelsior.com.mx/nacional/jalisco-inicia-eliminacion-tandeos-agua-area-metropolitana-guadalajara). Opened 31 Dec 2026, 19:03:21 UTC: live page, saved and read.
  - Exact words: «el mandatario detalló que se han recuperado 2 mil 100 de los 2 mil 500 litros por segundo que dejaron de recibirse tras el cierre de la presa de Las Pintas el pasado 6 de octubre»
- **Source:** [McCulligh, Revista de El Colegio de San Luis, 2024, doi 10.21696/rcsl142520241568 (PDF)](https://revista.colsan.edu.mx/index.php/COLSAN/article/download/1568/1608), PDF p. 15. Opened 31 Dec 2026, 14:11:59 UTC: live PDF on the journal's site, saved; text read at the page cited.
  - Exact words: «Entre 2017 y 2022, el SIAPA suministraba un promedio de 10.1 m3/s: 6.3 de Chapala, 2.8 de pozos y manantiales y 1.1 de la presa Calderón»
  - Exact words: «Entre 2017 y 2022, el SIAPA extraía un promedio de 5.0 m3/s por el acueducto y 1.8 m3/s del sistema del río Santiago»
- **Figures:** Sum:

  ```text
  680 + 680 = 1,360
  ```

- **Note:** Both figures, of 17 November and of 14 December, are the governor's, each with its date. The second is water «recovered»: the story doesn't say that all of it comes through Las Pintas, and neither does the page ([Crónica Jalisco, 15 Dec](https://www.cronica.com.mx/jalisco/guadalajara/2026/12/15/reduce-siapa-los-dias-de-rotacion-del-agua-siete-zonas-tendran-menos-suspensiones/), opened 19:02:58 UTC, also credits wells and the plants of Toluquilla and San Gaspar). McCulligh's sentence only gained «a las de antes del cierre», so that nobody compares it with December's figure; the study's two parts, 5.0 and 1.8, add up to 6.8 and not to its 6.3 for Chapala.

### C17. Where the old system takes its water

- **Page and line:** `web/contamina.html`, l. 255 (before: l. 219 of 517d286)
- **Before:**
  - El sistema antiguo toma agua del propio Río Santiago, en su parte alta cerca de Ocotlán, y la lleva por canales abiertos (Atequiza y Las Pintas) hasta la presa Las Pintas y la planta potabilizadora de Miravalle (CEDHJ, Recomendación 10/2026).
- **Now:**
  - El sistema antiguo toma agua del propio Río Santiago, en su parte alta, en la presa Derivadora Corona, en Poncitlán, y la lleva por canales abiertos (Atequiza y Las Pintas) hasta la presa Las Pintas y la planta potabilizadora de Miravalle (CEDHJ, Recomendación 10/2026, CIATEJ, 2022).
- **Source:** [CEDHJ, Recomendación 10/2026 (PDF, 191 pages)](https://cedhj.org.mx/assets_web/doc/recomendaciones/emitidas/2026/20260430150739/recomendacion_1777583259457.pdf#page=50), PDF p. 50. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «en este trayecto a la altura del kilómetro 44, el río se bifurca, a través de la presa “Derivadora Corona” con el objeto de llevar agua para el uso público urbano al área metropolitana de Guadalajara así como a los distritos de riego; en esta presa nace el canal “Atequiza”»
- **Source:** [CIATEJ for FONNOR and Semadet, water-quality diagnosis, «Agosto 10, 2022» (PDF, 269 pages)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2024/04/Diagnostico-de-calidad-del-agua-en-los-rios-Santiago-y-Zula-y-sus-afluentes-1.pdf#page=35), PDF p. 35. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «Presa Corona»
  - Exact words: «Poncitlán»
- **Note:** CIATEJ's table on PDF page 35 lists station E15, «Presa Corona», in Poncitlán, on the Río Santiago.

### C18. The irregular discharges: who said each figure

- **Page and line:** `web/contamina.html`, l. 257 (before: l. 220 of 517d286)
- **Before:**
  - A mediados de octubre, el SIAPA hablaba de 72 puntos de descarga irregulares (SDP Noticias); el 27 de octubre, las autoridades reportaron 150 descargas irregulares, 50 de ellas inhabilitadas (El Informador).
- **Now:**
  - Las descargas irregulares.
  - A mediados de octubre, el director del SIAPA hablaba de al menos 72 puntos en el recorrido del canal (SDP Noticias).
  - El 27 de octubre, El Informador publicó que ya eran 150 en el sistema antiguo, 50 de ellas inhabilitadas, según el director de la Comisión Estatal del Agua (CEA) (El Informador); un día después, según el comunicado de la Presidencia, el director general de la Conagua informó de «150 descargas irregulares, de las cuales ya se clausuraron 80» (Presidencia).
  - A principios de diciembre, la CEA reportaba haber atendido alrededor del 80% de las 158 detectadas (El Informador).
  - El día 14, un subsecretario de la Secretaría de Infraestructura y Obra Pública (SIOP) aseguró que «Ya no hay descargas sanitarias en Las Pintas», gracias a obras provisionales, mientras se construyen los colectores (El Informador).
- **Source:** [SDP Noticias, 14 Oct 2026](https://www.sdpnoticias.com/estados/jalisco/jalisco-apunta-a-descargas-domiciliarias-e-industriales-por-la-contaminacion-del-agua/). Opened 31 Dec 2026, 12:31:04 UTC: live page, saved and read.
  - Exact words: «De acuerdo con Ismael Jáuregui, director del Sistema Intermunicipal de los Servicios de Agua Potable y Alcantarillado (SIAPA), se han detectado al menos 72 puntos de descargas irregulares en el recorrido que sigue el canal de Las Pintas»
- **Source:** [El Informador, 27 Oct 2026](https://www.informador.mx/jalisco/agua-crecen-descargas-residuales-en-las-pintas-20261027-0020.html). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «El número de descargas irregulares de aguas residuales detectadas en el Sistema Antiguo de Abasto Chapala-Guadalajara aumentó a 150, luego de que en una semana se identificaran 47 nuevos puntos de contaminación, informó el director de la Comisión Estatal del Agua (CEA), Luis Barboza Niño.»
  - Exact words: «De las 150 descargas localizadas, 50 ya fueron inhabilitadas.»
- **Source:** [Presidencia de la República, 28 Oct 2026](https://www.gob.mx/presidencia/prensa/gobierno-de-mexico-invertira-14-mil-500-mdp-para-garantizar-agua-en-guadalajara-sin-deuda-ni-privatizacion-presidenta-claudia-sheinbaum). Opened 31 Dec 2026, 12:36:08 UTC: live page, saved and read.
  - Exact words: «El director general de la Comisión Nacional del Agua, Efraín Morales López, detalló que»
  - Exact words: «Adicionalmente, en esta zona se concluyen este año colectores estratégicos y se realiza un proceso de ordenamiento mediante el cual se han detectado 150 descargas irregulares, de las cuales ya se clausuraron 80.»
  - Exact words: «Aseguró que con estas obras se atiende la problemática de calidad del agua»
- **Source:** [El Informador, 3 Dec 2026](https://www.informador.mx/jalisco/mejora-de-calidad-del-agua-es-gracias-a-decisiones-tomadas-tandeos-se-reduciran-a-partir-del-15-de-diciembre-lemus-20261203-0126.html). Opened 31 Dec 2026, 12:36:24 UTC: live page, saved and read.
  - Exact words: «La CEA reportó que había atendido alrededor del 80% de las 158 detectadas.»
- **Source:** [El Informador, «14 de diciembre de 2026 - 13:32 hs»](https://www.informador.mx/jalisco/siop-frena-descargas-irregulares-en-el-canal-de-las-pintas-siguen-trabajos-de-colectores-20261214-0109.html). Opened 31 Dec 2026, 19:01:44 UTC: live page, saved and read.
  - Exact words: «José María Goya Carmona, subsecretario de Infraestructura Social de la SIOP, confirmó que frenaron las descargas irregulares de aguas residuales que llegaban al canal de Las Pintas»
  - Exact words: «Ya no hay descargas sanitarias en Las Pintas»
  - Exact words: «Eso se logró controlar a través de estas obras provisionales, y a la par»
  - Exact words: «seguimos avanzando con la construcción de los colectores»
- **Note:** The officials named in the quotes are public servants, quoted in their posts. The Presidencia page has no quotation marks there: the words are the communiqué's account of what Conagua's director general reported, and the page says «según el comunicado».

### C19. Which companies: the concrete firm, the complaints

- **Page and line:** `web/contamina.html`, l. 258 (before: l. 220 of 517d286)
- **Before:**
  - Ninguna empresa ha sido señalada oficialmente por Las Pintas.
- **Now:**
  - ¿De qué empresas son?
  - El 9 de septiembre, El Informador publicó que Tlaquepaque clausuró una empresa concretera por derramar desechos hacia el canal pluvial del Arroyo Seco (El Informador), que la CEDHJ describe como «afluente del canal de Las Pintas» (Recomendación 10/2026, p. 71).
  - En noviembre, las autoridades estatales informaron de nueve denuncias contra presuntos responsables de vertidos ilegales, y una diputada de Futuro señaló que seguía sin conocerse con claridad qué empresas eran responsables, según La Silla Rota.
- **Source:** [El Informador, «9 de septiembre de 2026 - 13:15 hs»](https://www.informador.mx/jalisco/clausuran-empresa-en-tlaquepaque-por-descargas-irregulares-al-arroyo-seco-20260909-0114.html). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «Por derramar desechos hacia el canal pluvial del Arroyo Seco y por acumular residuos que afectan el flujo del agua, personal de Inspección y Vigilancia de Reglamentos e Inspección Ambiental y de Protección Civil y Bomberos de Tlaquepaque clausuraron una empresa concretera, ubicada en la colonia La Gigantera.»
- **Source:** [CEDHJ, Recomendación 10/2026 (PDF, 191 pages)](https://cedhj.org.mx/assets_web/doc/recomendaciones/emitidas/2026/20260430150739/recomendacion_1777583259457.pdf#page=71), PDF p. 71. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «al ser el arroyo seco, afluente del canal de Las Pintas»
- **Source:** [La Silla Rota, 19 Nov 2026](https://lasillarota.com/estados/2026/11/19/van-193-descargas-ilegales-detectadas-en-cuerpos-de-agua-de-jalisco-538121.html). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «Las autoridades estatales también informaron sobre la presentación de nueve denuncias contra presuntos responsables de vertidos ilegales.»
  - Exact words: «La diputada de Futuro, Mariana Casillas, reprochó a las autoridades la falta de transparencia sobre las descargas irregulares en Las Pintas y señaló que, pese a que el Legislativo solicitó información desde el 23 de octubre, seguían sin conocerse con claridad cuántas permanecían activas, cuáles habían sido clausuradas y qué empresas eran responsables.»
- **Note:** The deputy quoted is an elected official; the page gives only her party. The first story gives neither the firm's name nor the day of the closure, so the page gives the day it was published. The sentence «Ninguna empresa ha sido señalada oficialmente por Las Pintas» came out.

### C20. CIATEJ: 25 sites in all

- **Page and line:** `web/contamina.html`, l. 263 (before: l. 225 of 517d286)
- **Before:**
  - Un diagnóstico del CIATEJ para el Fondo Noroeste (FONNOR) y la Semadet de Jalisco (2022) monitoreó 25 afluentes y el cauce principal en la cuenca alta del Santiago y concluyó que «el 64% de las corrientes fluviales monitoreadas no tienen posibilidad de biodegradarse y requiere procesos físicos y químicos para su tratamiento».
  - Un análisis de los monitoreos de la Comisión Estatal del Agua (CEA) de 2009 a 2012 dentro del Polígono de Fragilidad Ambiental de la cuenca El Ahogado calificó el agua del Santiago «de calidad pobre e incompatible para uso humano», con un índice pensado para proteger la vida acuática (Contreras-Dávila y otros, 2013).
- **Now:**
  - Un diagnóstico del CIATEJ para el Fondo Noroeste (FONNOR) y la Semadet de Jalisco (2022) analizó muestras que la CEA tomó en 25 sitios de los ríos Santiago y Zula y de sus afluentes principales, y concluyó que «el 64% de las corrientes fluviales monitoreadas no tienen posibilidad de biodegradarse y requiere procesos físicos y químicos para su tratamiento».
  - Un análisis de los monitoreos de la CEA de 2009 a 2012 dentro del Polígono de Fragilidad Ambiental de la cuenca El Ahogado calificó el agua del Santiago «de calidad pobre e incompatible para uso humano», con un índice pensado para proteger la vida acuática (Contreras-Dávila y otros, 2013).
- **Source:** [CIATEJ for FONNOR and Semadet, water-quality diagnosis, «Agosto 10, 2022» (PDF, 269 pages)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2024/04/Diagnostico-de-calidad-del-agua-en-los-rios-Santiago-y-Zula-y-sus-afluentes-1.pdf#page=11), PDF p. 11. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «La toma de muestras se realiza por la CEA en 25 sitios seleccionados de muestreo que se localizan en los ríos Santiago y Zula, así como en sus afluentes principales.»
- **Source:** [CIATEJ for FONNOR and Semadet, water-quality diagnosis, «Agosto 10, 2022» (PDF, 269 pages)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2024/04/Diagnostico-de-calidad-del-agua-en-los-rios-Santiago-y-Zula-y-sus-afluentes-1.pdf#page=26), PDF p. 26. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «se eligieron los 25 puntos definitivos para el monitoreo»
- **Source:** [CIATEJ for FONNOR and Semadet, water-quality diagnosis, «Agosto 10, 2022» (PDF, 269 pages)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2024/04/Diagnostico-de-calidad-del-agua-en-los-rios-Santiago-y-Zula-y-sus-afluentes-1.pdf#page=3), PDF p. 3. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «el 64% de las corrientes fluviales monitoreadas no tienen posibilidad de biodegradarse y requiere procesos físicos y químicos para su tratamiento»
- **Source:** [Contreras-Dávila and others, 2013 (PDF on the state government's Río Santiago site)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2023/05/calidad_del_agua_del_rio_santiago_dentro_del_poligono_de_fragilidad_ambiental_en_la_cuenca_el_ahogado.pdf#page=2), PDF p. 2. Opened 31 Dec 2026, 14:11:51 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «el monitoreo realizado por la Comisión Estatal del Agua de Jalisco (2009-2012)»
  - Exact words: «caracterizando el agua como de calidad pobre e incompatible para uso humano»
- **Source:** [Contreras-Dávila and others, 2013 (PDF on the state government's Río Santiago site)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2023/05/calidad_del_agua_del_rio_santiago_dentro_del_poligono_de_fragilidad_ambiental_en_la_cuenca_el_ahogado.pdf#page=5), PDF p. 5. Opened 31 Dec 2026, 14:11:51 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «los objetivos computados están en relación a la protección de vida acuática»
- **Note:** CIATEJ's own summary (p. 3) speaks of «el monitoreo de 25 corrientes tributarias y de la corriente principal», which the page had followed; its method and its table of stations give 25 in all. In the second sentence only the CEA's name was shortened, since it now appears in full earlier.

### C21. Health: the UdeG study

- **Page and line:** `web/contamina.html`, l. 272 (before: l. 234 of 517d286)
- **Before:**
  - Investigadores de la Universidad de Guadalajara (UdeG) encontraron daño genético en linfocitos de habitantes de El Salto, Juanacatlán, Puente Grande, El Ahogado y la ribera de Chapala: el estudio tomó muestras de 12 voluntarios por población y halló daño genético significativo en los grupos expuestos frente al grupo de control, lo que, según el artículo, eleva el riesgo de cáncer de la población expuesta.
  - Según la nota de prensa de la UdeG, las 150 personas muestreadas presentaron daño y Puente Grande fue la población más afectada.
  - En el mismo estudio, la genotoxicidad del agua medida in vitro aumenta de Chapala hacia El Salto (revista Toxics, 2025, UdeG).
- **Now:**
  - Investigadores de la Universidad de Guadalajara (UdeG) encontraron daño genético en linfocitos, células de la sangre, de habitantes de la ribera de Chapala, El Salto, Juanacatlán, la cuenca de El Ahogado y Puente Grande.
  - El artículo habla de 12 voluntarios por población y de un daño significativo en todas las zonas frente a células de sangre no expuestas; la nota de prensa de la UdeG, de 150 personas, todas con daño, y de Puente Grande como la población más afectada.
  - El mismo estudio probó el agua: su capacidad de dañar el ADN aumenta de Chapala hacia El Salto, y ese aumento, según los autores, eleva el riesgo de cáncer de la población expuesta.
  - Entre sus límites, dicen que no hicieron mediciones fisicoquímicas (revista Toxics, 2025, UdeG).
- **Source:** [Toxics 13(10), 887, 2025, doi 10.3390/toxics13100887 (open access, CC BY)](https://doi.org/10.3390/toxics13100887). Opened 31 Dec 2026, 12:28:09 UTC: full text from Europe PMC's public service (https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12568238/fullTextXML): the publisher's page answers 403 from this machine.
  - Exact words: «were collected from 12 volunteers per population through household visits in Chapala, Ajijic, La Barca, Jamay, El Salto–Juanacatlán, Cuenca del Ahogado, and Puente Grande»
  - Exact words: «Both positive (EMS 50 mM) and negative (unexposed blood cells) controls were included.»
  - Exact words: «The DNA damage observed in lymphocytes from inhabitants near contaminated waterways across all zones (Figure 5) exhibited a distinct pattern from the in vitro findings of this study, but it was still significant compared to the negative control (p ≤ 0.05).»
  - Exact words: «genotoxicity increases from Chapala to El Salto due to the additional input of genotoxic contaminants, thereby elevating the cancer risk for the exposed population.»
  - Exact words: «Furthermore, physicochemical measurements were not performed, which may vary from one area to another and could alter genotoxic properties.»
- **Source:** [Universidad de Guadalajara, press note, 25 March 2026](https://www.udg.mx/es/noticia/estudio-del-cucba-detecta-dano-al-adn-en-personas-expuestas-sustancias-toxicas-del-rio). Opened 31 Dec 2026, 12:24:41 UTC: live page, saved and read.
  - Exact words: «el equipo de investigación tomó muestras de sangre a 150 personas en poblaciones como El Salto, Juanacatlán, Puente Grande, la cuenca del Ahogado y la Ribera del Lago Chapala»
  - Exact words: «Aunque todas las muestras presentaron daño genético, el nivel de este se diferenciaba según las características de cada lugar, siendo Puente Grande donde mayores afectaciones encontraron»
- **Note:** The old page said «frente al grupo de control». The paper never uses those words: its negative control is «unexposed blood cells», and it does not say whose.

### C22. Health: the UASLP study

- **Page and line:** `web/contamina.html`, l. 273 (before: l. 235 of 517d286)
- **Before:**
  - Un estudio de la Universidad Autónoma de San Luis Potosí con 178 habitantes de El Salto y Juanacatlán encontró plomo, aluminio y níquel en todas las personas analizadas, mercurio en el 59% de los niños de los dos municipios y cadmio en el 47% de los niños de El Salto, según lo presentado a la comunidad (Milenio).
- **Now:**
  - Un estudio de la Universidad Autónoma de San Luis Potosí con 178 habitantes de El Salto y Juanacatlán encontró plomo, aluminio y níquel en la sangre y la orina de todas las personas analizadas, mercurio en el 59% de los niños de los dos municipios y cadmio en el 47% de los niños de El Salto, según los resultados que presentó el colectivo Un Salto de Vida (Milenio).
- **Source:** [Milenio, 18 Nov 2025](https://www.milenio.com/comunidad/contaminacion-rio-santiago-intoxica-habitantes-salto). Opened 31 Dec 2026, 13:05:50 UTC: the live page answers 403 from this machine; read in the project's archived copy of the page.
  - Exact words: «La investigación, realizada por la Universidad Autónoma de San Luis Potosí a 178 habitantes, demostró que el 100% de las personas analizadas tienen presencia de metales pesados como plomo, aluminio y níquel en su sangre y orina.»
  - Exact words: «Los resultados, que evidencian una crisis de salud pública, fueron presentados por el colectivo Un Salto de Vida.»
  - Exact words: «Cadmio en 47% de niños y 59% de adultos de El Salto»
  - Exact words: «Mercurio en 59% de niños de El Salto y Juanacatlán»

### C23. Health: the 461 children

- **Page and line:** `web/contamina.html`, l. 274 (before: l. 236 of 517d286)
- **Before:**
  - En 2023, el Gobierno de Jalisco detectó a 461 niños de El Salto, Juanacatlán y Poncitlán con señales de inflamación renal, según datos de la Coordinación de Desarrollo Social obtenidos por transparencia (El Informador).
  - Las causas se siguen estudiando.
- **Now:**
  - Entre enero y septiembre de 2023, el Gobierno de Jalisco detectó a 461 niños de El Salto, Juanacatlán y Poncitlán con señales de inflamación renal, alrededor del 4% de 12 mil 087 pruebas, según datos de la Coordinación de Desarrollo Social obtenidos por transparencia.
  - La propia Coordinación aclara que ese resultado «no hace diagnóstico de enfermedad renal»: los envían con un nefrólogo, y a dos pacientes de Poncitlán les diagnosticaron enfermedad renal crónica en etapas tempranas (El Informador).
  - La nota no menciona el río; sí dice que el consumo de comida chatarra «es un factor que favorece a este problema».
- **Source:** [El Informador, «14 de noviembre de 2023 - 03:26 hs»](https://www.informador.mx/jalisco/Salud-Detectan-que-461-ninos-tienen-inflamacion-renal-20231114-0026.html). Opened 31 Dec 2026, 12:58:54 UTC: live page, saved and read.
  - Exact words: «el cual arrojó que 461 niños de El Salto, Juanacatlán y Poncitlán resultaron con albuminuria por encima de los 300 mg/dl que significa una detección inicial positiva o inflamación renal.»
  - Exact words: «Es importante señalar que dicho resultado no hace diagnóstico de enfermedad renal, por lo cual, son referidos con un médico nefrólogo para evaluación clínica laboratorial, de la cual se han diagnosticado con enfermedad renal crónica en etapas tempranas a dos pacientes, mismos que residen en las localidades de San Pedro Itzicán y Agua Caliente en el municipio de Poncitlán»
  - Exact words: «Entre el 1 de enero y el 30 de septiembre de 2023, la Coordinación realizó 12 mil 087 detecciones de albuminuria a menores, lo que significa que alrededor de 4% salió con niveles elevados en la proteína.»
  - Exact words: «El consumo de alimentos chatarra por parte de los menores es un factor que favorece a este problema.»
- **Figures:** Sum:

  ```text
  461 ÷ 12,087 = 3.8 %
  ```

- **Note:** «Las causas se siguen estudiando» came out: the story does not say it. Whole article read twice: it never mentions the river, and the page now says so. The end of the second sentence, the nephrologist and the two diagnoses, is another session's (7d6705b), and so is the clause on junk food (dddb99d), which the story gives in the caption of its photo; I compared both with the story.

### C24. The section's heading

- **Page and line:** `web/contamina.html`, l. 279 (before: l. 241 of 517d286)
- **Before:**
  - Lo que ya reconocieron las autoridades
- **Now:**
  - Advertencias y recomendaciones desde 2009
- **Note:** Our heading. The old one said the authorities acknowledged it; Conagua did not accept Recommendation 12/2010 and the state's executive accepted 43 of the 100 points of 1/2009 (next two rows).

### C25. 2009: 43 of 100 points

- **Page and line:** `web/contamina.html`, l. 281 (new)
- **Before:** nothing
- **Now:**
  - El Ejecutivo del estado aceptó 43 de los 100 puntos que le propuso y no aceptó 57; en abril de 2022 reportaba avances en 37 (CNDH, Recomendación 134/2022).
- **Source:** [CNDH, Recomendación 134/2022, 30 June 2022 (PDF, 204 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2022-07/REC_2022_134.pdf#page=27), PDF p. 27. Opened 31 Dec 2026, 12:31:06 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «se advierte un deficiente cumplimiento a más de 13 años de su emisión y aceptación, total o parcial.»
  - Exact words: «Tabla. Estado actual de cumplimiento de la Macro Recomendación 1/2009 de la CEDHJ (Búsqueda al 12/04/2022;»
- **Note:** Read on the page image of PDF page 27. Row «Ejecutivo» of the table: Propuestos 100, Aceptados 43, No aceptados 57, Avances reportados 37.

### C26. 2010: the boy's age

- **Page and line:** `web/contamina.html`, l. 282 (before: l. 244 of 517d286)
- **Before:**
  - 2010: la Comisión Nacional de los Derechos Humanos (CNDH) dirigió su Recomendación 12/2010 a la Conagua por un niño de 9 años que cayó al Santiago el 25 de enero de 2008 y murió el 13 de febrero de ese año.
- **Now:**
  - 2010: la Comisión Nacional de los Derechos Humanos (CNDH) dirigió su Recomendación 12/2010 a la Conagua por un niño, «menor de 9 años de edad», que cayó al Santiago el 25 de enero de 2008 y murió el 13 de febrero de ese año.
- **Source:** [CNDH, Recomendación 12/2010, 2 March 2010 (PDF)](https://www.cndh.org.mx/sites/default/files/doc/Recomendaciones/2010/REC_2010_012.pdf#page=1), PDF p. 1. Opened 31 Dec 2026, 12:31:05 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «V1, menor de 9 años de edad»
- **Source:** [CNDH, Recomendación 12/2010, 2 March 2010 (PDF)](https://www.cndh.org.mx/sites/default/files/doc/Recomendaciones/2010/REC_2010_012.pdf#page=5), PDF p. 5. Opened 31 Dec 2026, 12:31:05 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «El 25 de enero de 2008, V1 cayó al río Santiago»
  - Exact words: «donde permaneció internado hasta su fallecimiento, el 13 de febrero de ese año»
- **Source:** [CNDH, Carta de Novedades 205, March 2010 (PDF, 11 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2019-04/carta205.pdf#page=9), PDF p. 9. Opened 31 Dec 2026, 18:20:51 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «V1, menor de 9 años de edad, atribuibles a servidores públicos de la Comisión Nacional del Agua (CONAGUA)»
- **Note:** Found while rereading. The CNDH's words can mean «a minor, aged 9» or «under 9», and press stories say eight, so the page now quotes the CNDH and gives no age of its own. Those stories are not linked here because they name the child.

### C27. 2010: Conagua did not accept it

- **Page and line:** `web/contamina.html`, l. 282 (new)
- **Before:** nothing
- **Now:**
  - La Conagua no aceptó la recomendación (CNDH, Carta de Novedades 226).
- **Source:** [CNDH, Carta de Novedades 226 (PDF)](https://www.cndh.org.mx/sites/default/files/documentos/2019-03/carta226.pdf#page=4), PDF p. 4. Opened 31 Dec 2026, 12:31:05 UTC: live PDF, saved; page image read too.
  - Exact words: «En dos ocasiones anteriores la Comisión Nacional del Agua tampoco aceptó las recomendaciones 54/2011 que se refiere a la contaminación del Río Usumacinta, y la 12/2010, relativa a la descarga de residuos químicos al Río Santiago en Jalisco que provocó la muerte de un menor.»

### C28. 2020: the IACHR's precautionary measures

- **Page and line:** `web/contamina.html`, l. 283 (before: l. 245 of 517d286)
- **Before:**
  - 2020: la Comisión Interamericana de Derechos Humanos dictó medidas cautelares para habitantes de El Salto, Juanacatlán y Poncitlán (CIDH).
- **Now:**
  - 2020: la Comisión Interamericana de Derechos Humanos dictó el 5 de febrero medidas cautelares para quienes viven a 5 kilómetros o menos del Santiago en Juanacatlán y El Salto, y para la gente de San Pedro Itzicán, Agua Caliente, Chalpicote y Mezcala, en Poncitlán (CIDH, CNDH, Recomendación 134/2022).
- **Source:** [CNDH, Recomendación 134/2022, 30 June 2022 (PDF, 204 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2022-07/REC_2022_134.pdf#page=24), PDF p. 24. Opened 31 Dec 2026, 12:31:06 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «El 5 de febrero de 2020, la CIDH dirigió medida cautelar no. 708-19, mediante resolución 07/2020, a favor de pobladores de las zonas aledañas al río Santiago, en particular, de aquellas incluidas en un radio de 5 kilómetros de dicho cuerpo de agua en los municipios de Juanacatlán y El Salto, así como de los pobladores de las localidades de San Pedro Itzicán, Agua Caliente, Chalpicote y Mezcala en el municipio de Poncitlán»
- **Note:** Not checked in the IACHR's own document: oas.org answers 403 to this machine. The sentence follows the CNDH's account of the resolution, and the page links both.

### C29. 2022: CNDH and Conacyt

- **Page and line:** `web/contamina.html`, l. 284 (before: l. 246 of 517d286)
- **Before:**
  - 2022: la CNDH concluyó que se violaron los derechos a un medio ambiente sano, al agua, a la salud y el interés superior de la niñez (CNDH), y El Salto aparece entre las Regiones de Emergencia Sanitaria y Ambiental del Conahcyt (Conahcyt).
- **Now:**
  - 2022: la CNDH concluyó que se violaron los derechos a un medio ambiente sano, al agua, a la salud y el interés superior de la niñez (CNDH), y una publicación del Conacyt nombró a El Salto entre cuatro «Regiones de Emergencia Sanitaria y Ambiental» (Conacyt, noviembre de 2022).
- **Source:** [Conacyt, Reseña, «Noviembre de 2022» (PDF, 62 pages)](https://repositorio-toxicologia.conahcyt.mx/jspui/bitstream/1000/64/2/Resena%20Macroexpediente%202022-3.pdf#page=6), PDF p. 6. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «Regiones de Emergencia Sanitaria y Ambiental (RESA)»
  - Exact words: «localizadas en: 1) El Salto, Jalisco; 2) Cuenca de la Independencia, Guanajuato; 3) Norte del Estado de México-Sur del Valle del Mezquital, Hidalgo y 4)»
- **Source:** [Conacyt, Reseña, «Noviembre de 2022» (PDF, 62 pages)](https://repositorio-toxicologia.conahcyt.mx/jspui/bitstream/1000/64/2/Resena%20Macroexpediente%202022-3.pdf#page=1), PDF p. 1. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «Noviembre de 2022»
- **Source:** [CNDH, Recomendación 134/2022, 30 June 2022 (PDF, 204 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2022-07/REC_2022_134.pdf#page=1), PDF p. 1. Opened 31 Dec 2026, 12:31:06 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «SOBRE EL CASO DE LAS VIOLACIONES A LOS DERECHOS HUMANOS A UN MEDIO AMBIENTE SANO, AL AGUA Y SANEAMIENTO, A LA SALUD Y AL PRINCIPIO DEL INTERÉS SUPERIOR DE LA NIÑEZ, DERIVADO DE LA CONTAMINACIÓN EN EL RÍO SANTIAGO, EN EL ESTADO DE JALISCO.»
- **Note:** «Conacyt» and not «Conahcyt»: the publication is of November 2022 and calls itself Conacyt. The CNDH half of the sentence did not change.

### C30. Mekorot: one agreement, not several

- **Page and line:** `web/contamina.html`, l. 302 (before: l. 264 of 517d286)
- **Before:**
  - Mekorot, la empresa nacional de agua de Israel, firmó acuerdos con la Conagua en 2013 (Conagua) y está en la base de datos de la ONU de empresas con actividades en los asentamientos israelíes en territorio palestino ocupado (ONU).
- **Now:**
  - Mekorot, la empresa nacional de agua de Israel, firmó en 2013 un convenio con la Conagua para proteger y remediar acuíferos (Conagua) y está en la base de datos de la ONU de empresas con actividades en los asentamientos israelíes en territorio palestino ocupado (ONU).
- **Source:** [Conagua, press release, 27 Nov 2013](https://www.gob.mx/conagua/prensa/firman-mexico-e-israel-acuerdo-para-la-remediacion-de-acuiferos). Opened 31 Dec 2026, 18:23:02 UTC: live page, saved and read.
  - Exact words: «el Titular de la Comisión Nacional del Agua (Conagua), David Korenfeld, y el Director Ejecutivo de Mekorot, empresa del agua del Estado de Israel, firmaron un Convenio para la protección y remediación de acuíferos.»
- **Source:** [UN Human Rights Council, A/HRC/43/71, 28 February 2020 (PDF, 10 pages, ecoi.net's copy)](https://www.ecoi.net/en/file/local/2024766/A_HRC_43_71_E.pdf#page=7), PDF p. 7. Opened 31 Dec 2026, 18:23:03 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «Mekorot Water Company Ltd.»
- **Source:** [UN Human Rights Council, A/HRC/60/19, 26 September 2025 (PDF, 15 pages, in Spanish)](https://documents.un.org/doc/undoc/gen/g25/149/56/pdf/g2514956.pdf#page=12), PDF p. 12. Opened 31 Dec 2026, 18:31:20 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «Mekorot Water Company Ltd.»
- **Note:** Found while rereading. The other agreement of that day was signed by Israel's ambassador (row on /antisionismo). The sentence's second half did not change: Mekorot is no. 54 of the UN's list of 2020, the one the page links, and still no. 100 in the one of 2025.

### C31. 2010: the arsenic in the river

- **Page and line:** `web/contamina.html`, l. 282 (new)
- **Before:** nothing
- **Now:**
  - La recomendación dice que, cuando el niño cayó, el arsénico del río rebasaba la norma del agua para uso y consumo humano (NOM-127, p. 18), y cita un informe de junio de 2008 del Instituto Mexicano de Tecnología del Agua (IMTA) en el que todos los valores de arsénico cumplían con la norma de descargas (NOM-001) y con la Ley Federal de Derechos (p. 10).
- **Source:** [CNDH, Recomendación 12/2010, 2 March 2010 (PDF)](https://www.cndh.org.mx/sites/default/files/doc/Recomendaciones/2010/REC_2010_012.pdf#page=18), PDF p. 18. Opened 31 Dec 2026, 12:31:05 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «la contaminación por arsénico que presentaba al momento en que V1 cayó en sus aguas, rebasaba los parámetros establecidos por la Norma Oficial Mexicana NOM-127-SSA1-1994, Salud Ambiental. Agua para Uso y Consumo Humano.»
- **Source:** [CNDH, Recomendación 12/2010, 2 March 2010 (PDF)](https://www.cndh.org.mx/sites/default/files/doc/Recomendaciones/2010/REC_2010_012.pdf#page=10), PDF p. 10. Opened 31 Dec 2026, 12:31:05 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «el informe de resultados del monitoreo del río Santiago y arroyo El Ahogado, elaborado en junio de 2008 por el Instituto Mexicano de Tecnología del Agua (IMTA), igualmente concluyó»
  - Exact words: «En lo correspondiente a arsénico todos los valores encontrados cumplen con la NOM-001-Semarnat-1996 como con la Ley Federal de Derechos.»
- **Note:** Added once the owner agreed. The whole document was searched for arsenic (pp. 1, 2, 5, 10 and 15 to 18): it gives no measurement of the river for the day the boy fell in, and it dates the IMTA's report, not its samples. So the page gives both statements as the document's and draws nothing from them.

### C32. Tlajomulco on the ten points (another session's)

- **Page and line:** `web/contamina.html`, l. 256 (before: l. 220 of 517d286)
- **Before:**
  - En la misma recomendación, Tlajomulco responde que recorrió con el SIAPA los puntos señalados y que «se constató que no existen estas descargas» (CEDHJ, Recomendación 10/2026).
- **Now:**
  - En la misma recomendación, Tlajomulco responde que recorrió con el SIAPA los puntos señalados, que «se constató que no existen estas descargas» y que sí las hay hacia el Arroyo Seco, en la colindancia con Tlaquepaque, donde no tiene infraestructura (CEDHJ, Recomendación 10/2026).
  - En diciembre nos respondió que, el 5 y el 6 de marzo, cinco de los diez puntos eran canales e infraestructura pluvial seca, cuatro estaban fuera del municipio y en el que queda, El Guayabo, vio aguas residuales, que relacionó con trabajos de mantenimiento en un cárcamo (/tlajomulco).
- **Source:** [CEDHJ, Recomendación 10/2026 (PDF, 191 pages)](https://cedhj.org.mx/assets_web/doc/recomendaciones/emitidas/2026/20260430150739/recomendacion_1777583259457.pdf#page=52), PDF p. 52. Opened 31 Dec 2026, 12:31:04 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «se realizaron 3 recorridos en campo junto con el SIAPA para visitar estos 10 puntos y se constató que no existen estas descargas; también se visitaron varios puntos del arroyo El Seco, en los que se detectó la existencia de descargas de aguas residuales hacia el cauce de este arroyo, en zonas colindantes con el municipio de San Pedro Tlaquepaque, donde el municipio de Tlajomulco de Zúñiga no tiene infraestructura.»
- **Source:** [Ayuntamiento de Tlajomulco, oficio DTRC/1893/2026, answer of 11 December 2026 to our request 140290426001915 (7 pages; the site quotes it and does not publish the file)](https://aguagdl.com/tlajomulco), PDF p. 3. Opened 1 Jan 2027, 00:46 UTC: a scan without text: pp. 3 and 4 read on the page images.
  - Exact words: «cinco de los puntos correspondían a canales e infraestructura pluvial que se encontraba seca, cuatro se ubicaban fuera de los límites territoriales del municipio»
- **Source:** [Ayuntamiento de Tlajomulco, oficio DTRC/1893/2026, answer of 11 December 2026 to our request 140290426001915 (7 pages; the site quotes it and does not publish the file)](https://aguagdl.com/tlajomulco), PDF p. 4. Opened 1 Jan 2027, 00:46 UTC: a scan without text: pp. 3 and 4 read on the page images.
  - Exact words: «la presencia de aguas residuales en el sitio donde el canal El Guayabo descarga hacia el canal Las Pintas, situación relacionada con trabajos de mantenimiento en el cárcamo Equinoccio.»
- **Note:** Another session wrote both sentences (dddb99d) after this file was finished. I compared them with the two documents: they hold.

## /folleto · `web/folleto.html`

### F1. The table's title

- **Page and line:** `web/folleto.html`, l. 240 (before: l. 239 of 517d286)
- **Before:**
  - Las empresas que más contaminan con metales y cianuro, junto al río Santiago
- **Now:**
  - Metales y cianuro que las empresas reportaron al agua
- **Note:** A title that does not rank: the register is what each company reports about itself.

### F2. What the table covers

- **Page and line:** `web/folleto.html`, l. 241 (before: l. 240 of 517d286)
- **Before:**
  - Arsénico, cadmio, cromo, mercurio, níquel, plomo y cianuro que cada empresa reportó al agua en el RETC de la Semarnat de 2004 a 2024, en El Salto, Juanacatlán, Zapotlanejo, Poncitlán y Ocotlán, sumando todos sus establecimientos de esos municipios 8.
- **Now:**
  - Arsénico, cadmio, cromo, mercurio, níquel, plomo y cianuro que cada empresa reportó al agua en el RETC de la Semarnat de 2004 a 2024, en El Salto, Juanacatlán, Zapotlanejo, Poncitlán y Ocotlán, sumando todos sus establecimientos de esos municipios 8 y sin las cifras que tenemos en revisión.
  - De 40 empresas, aquí van las cuatro con más kilos y Nestlé.
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  40 companies in the RETC + 28 names in the REUDAC − 12 in both = 56
    1 Grupo Celanese: 3,495.61 kg (3,184.63 metals, 310.98 cyanide), 14 years, 2005–2019; as reported 3,495.61
    2 Empaques Modernos de Guadalajara: 1,380.48 kg (1,285.69 metals, 94.79 cyanide), 18 years, 2004–2024; as reported 1,380.48
    3 Hilasal Mexicana: 1,351.98 kg (1,301.38 metals, 50.60 cyanide), 11 years, 2004–2016; as reported 1,351.98
    4 Casa Cuervo (José Cuervo): 901.72 kg (869.57 metals, 32.15 cyanide), 13 years, 2005–2024; as reported 10,433.17
   11 Nestlé (plantas de Ocotlán): 283.20 kg (219.96 metals, 63.24 cyanide), 10 years, 2004–2024; as reported 18,838.58
  ```


### F3. The table

- **Page and line:** `web/folleto.html`, l. 243, 246, 247, 248, 249, 250 (before: l. 242, 244, 245, 246, 247, 248, 249 of 517d286)
- **Before:**
  - Empresa | Municipio | Años con reporte | Metales (kg) | Cianuro (kg) | Total (kg)
  - Nestlé (plantas de Ocotlán) | Ocotlán | 2004–2024 | 4,813.81 | 14,024.77 | 18,838.58
  - Zoltek de México | El Salto | 2010–2013 | 15,729.29 | 807.57 | 16,536.86
  - Casa Cuervo (José Cuervo) | Zapotlanejo | 2005–2024 | 10,177.66 | 255.52 | 10,433.17
  - Grupo Celanese | Poncitlán | 2005–2019 | 3,184.63 | 310.98 | 3,495.61
  - Empaques Modernos de Guadalajara | El Salto | 2004–2024 | 1,285.69 | 94.79 | 1,380.48
  - Hilasal Mexicana | El Salto | 2004–2016 | 1,301.38 | 50.60 | 1,351.98
- **Now:**
  - Empresa, municipio y años con reporte | Metales (kg) | Cianuro (kg) | Total (kg)
  - Grupo Celanese · Poncitlán, 14 años (2005–2019) | 3,184.63 | 310.98 | 3,495.61
  - Empaques Modernos de Guadalajara · El Salto, 18 años (2004–2024) | 1,285.69 | 94.79 | 1,380.48
  - Hilasal Mexicana · El Salto, 11 años (2004–2016) | 1,301.38 | 50.60 | 1,351.98
  - Casa Cuervo (José Cuervo) · Zapotlanejo, 13 años (2005–2024) | 869.57 | 32.15 | 901.72
  - Nestlé, en el lugar 11 de 40 · Ocotlán, 10 años (2004–2024) | 219.96 | 63.24 | 283.20
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
    1 Grupo Celanese: 3,495.61 kg (3,184.63 metals, 310.98 cyanide), 14 years, 2005–2019; as reported 3,495.61
    2 Empaques Modernos de Guadalajara: 1,380.48 kg (1,285.69 metals, 94.79 cyanide), 18 years, 2004–2024; as reported 1,380.48
    3 Hilasal Mexicana: 1,351.98 kg (1,301.38 metals, 50.60 cyanide), 11 years, 2004–2016; as reported 1,351.98
    4 Casa Cuervo (José Cuervo): 901.72 kg (869.57 metals, 32.15 cyanide), 13 years, 2005–2024; as reported 10,433.17
   11 Nestlé (plantas de Ocotlán): 283.20 kg (219.96 metals, 63.24 cyanide), 10 years, 2004–2024; as reported 18,838.58
  ```


### F4. The note: the figures under review, apart

- **Page and line:** `web/folleto.html`, l. 254 (before: l. 252 of 517d286)
- **Before:**
  - Casi todo lo de las tres primeras viene de uno o dos años muy por encima de los demás de cada empresa, que pueden ser errores de captura o de unidades: Nestlé, 13,961.53 kg de cianuro en 2021 y 4,565.64 kg de metales en 2022; Zoltek, 15,679.63 kg de metales en 2013; Casa Cuervo, 9,308.09 kg de metales en 2013.
  - En Nestlé y el agua de Jalisco esas cifras de Nestlé siguen en revisión.
  - La tabla de 39 empresas de ¿Quién contamina el agua? cubre de 2004 a 2018, así que sus cifras son otras.
- **Now:**
  - En revisión, aparte: Nestlé, 18,555.38 kg (2021 a 2023); Zoltek, 16,483.11 kg (2013), y Casa Cuervo, 9,531.46 kg (2013).
  - Casi todo sale de uno o dos años muy por encima de los demás de cada empresa, que pueden ser errores de captura o de unidades.
  - Es nuestra lectura: la Semarnat las publica en su base verificada.
  - Con las de otras cuatro empresas, son el 79% de los kilos reportados.
  - La tabla de todas y el porqué están en ¿Quién contamina el agua?; las cifras de Nestlé, una por una, en Nestlé y el agua de Jalisco.
- **Source:** [SEMARNAT, RETC, index page](http://sinat.semarnat.gob.mx/retc/retc/index.php). Opened 31 Dec 2026, 12:31:05 UTC: live page, saved and read.
  - Exact words: «Archivo de Excel con datos del RETC, de los cuales se verificó la información y cumplieron con los criterios establecidos.»
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  en revisión: 45,607.77 of 57,822.94 kg (78.9%); left: 12,215.17
    Nestlé (plantas de Ocotlán): 2021 a 2023, 18,555.38 kg, 160.0 times its next-highest year; left 283.20
    Zoltek de México: 2013, 16,483.11 kg, 309.8 times its next-highest year; left 53.75
    Casa Cuervo (José Cuervo): 2013, 9,531.46 kg, 50.1 times its next-highest year; left 901.72
    Mexichem Soluciones Integrales: 2017, 545.32 kg, 28.4 times its next-highest year; left 19.32
    Virbac México: 2009, 289.11 kg, 1,204.1 times its next-highest year; left 0.24
    IBM de México: 2006, 171.37 kg, 67.2 times its next-highest year; left 2.56
    Pemex Refinación: 2004, 32.02 kg, 92.5 times its next-highest year; left 0.74
  ```

- **Figures:** Sum:

  ```text
  Nestlé, Zoltek and Casa Cuervo hold 18,555.38 + 16,483.11 + 9,531.46 = 44,569.95 kg; the other four, 545.32 + 289.11 + 171.37 + 32.02 = 1,037.82; together 45,607.77 = 78.9 % of 57,822.94
  ```


### F5. The correction, dated

- **Page and line:** `web/folleto.html`, l. 255 (new)
- **Before:** nothing
- **Now:**
  - Corregimos esta tabla el 31 de diciembre de 2026: antes sumaba las cifras en revisión y ponía a esas tres empresas en los primeros lugares.
  - Si en tu folleto impreso van primero, es de antes de esa fecha.
- **Figures:** `git show 9b45c42:web/folleto.html`, the old order:

  ```text
  Nestlé (plantas de Ocotlán) | Ocotlán | 2004–2024 | 4,813.81 | 14,024.77 | 18,838.58
  Zoltek de México | El Salto | 2010–2013 | 15,729.29 | 807.57 | 16,536.86
  Casa Cuervo (José Cuervo) | Zapotlanejo | 2005–2024 | 10,177.66 | 255.52 | 10,433.17
  Grupo Celanese | Poncitlán | 2005–2019 | 3,184.63 | 310.98 | 3,495.61
  Empaques Modernos de Guadalajara | El Salto | 2004–2024 | 1,285.69 | 94.79 | 1,380.48
  Hilasal Mexicana | El Salto | 2004–2016 | 1,301.38 | 50.60 | 1,351.98
  ```

- **Note:** The old table is commit 9b45c42's, `web/folleto.html` ll. 242–249.

### F6. The note on Ciel

- **Page and line:** `web/folleto.html`, l. 278 (before: l. 275 of 517d286)
- **Before:**
  - Ciel sale de la portada de Coca-Cola México, que habla de «tapas Powerade, Ciel y Flashlyte»; su página de marcas no la trae, pero Expansión dice que, a través de Coca-Cola FEMSA, se comercializa «agua embotellada Ciel».
- **Now:**
  - Ciel no está en la página de marcas de Coca-Cola México.
  - La pusimos porque su portada hablaba de «tapas Powerade, Ciel y Flashlyte» el 28 de noviembre de 2026, y porque Expansión dice que, a través de Coca-Cola FEMSA, se comercializa «agua embotellada Ciel».
- **Source:** [Expansión, 28 Nov 2025](https://expansion.mx/empresas/2025/11/28/marcas-que-pertenecen-a-coca-cola-mexico). Opened 31 Dec 2026, 18:25:05 UTC: live page, saved and read.
  - Exact words: «también se comercializan otros productos, como agua embotellada Ciel»
- **Note:** Found while rereading. Opened in Chromium on 31 December: Coca-Cola México's front page (`https://www.coca-cola.com/mx/es`, 18:30:30 UTC) no longer has those words, and its brands page (`https://www.coca-cola.com/mx/es/brands`, 18:35:02 and 18:44:17 UTC) has no Ciel. What the front page said on 28 November is what the leaflet's session read that day (`experiments/folleto/README.md`): no capture was kept, so not checked again. The paper version doesn't carry this note.

## The paper leaflet · `experiments/folleto/folleto.html`

### P1. Title and subtitle

- **Page and line:** `experiments/folleto/folleto.html`, l. 309, 311 (before: l. 309, 311 of 517d286)
- **Before:**
  - Las empresas que más contaminan con metales y cianuro, junto al río Santiago
  - kg de metales y cianuro que ellas mismas reportaron al agua, 2004–2024⁠8
- **Now:**
  - Metales y cianuro que las empresas reportaron al agua
  - kg junto al río Santiago, 2004–2024, sin las cifras en revisión⁠8
- **Note:** Same title as the page.

### P2. The bars and their description for screen readers

- **Page and line:** `experiments/folleto/folleto.html`, l. 310, 316, 317 (before: l. 310, 312, 313, 314 of 517d286)
- **Before:**
  - Kilos de metales y cianuro que cada empresa reportó al agua, 2004 a 2024: Nestlé, Ocotlán: 18,839 kg; Zoltek de México, El Salto: 16,537 kg; Casa Cuervo (José Cuervo), Zapotlanejo: 10,433 kg; Grupo Celanese, Poncitlán: 3,496 kg; Empaques Modernos de Guadalajara, El Salto: 1,380 kg; Hilasal Mexicana, El Salto: 1,352 kg
  - Nestlé · Ocotlán | 18,839
  - Zoltek de México · El Salto | 16,537
  - Casa Cuervo (José Cuervo) · Zapotlanejo | 10,433
- **Now:**
  - Kilos de metales y cianuro que cada empresa reportó al agua junto al río Santiago, 2004 a 2024, sin las cifras en revisión: Grupo Celanese, Poncitlán: 3,496 kg; Empaques Modernos de Guadalajara, El Salto: 1,380 kg; Hilasal Mexicana, El Salto: 1,352 kg; Casa Cuervo (José Cuervo), Zapotlanejo: 902 kg; Nestlé, Ocotlán, lugar 11 de 40: 283 kg
  - Casa Cuervo (José Cuervo) · Zapotlanejo | 902
  - Nestlé · Ocotlán, lugar 11 de 40 | 283
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
    1 Grupo Celanese: 3,495.61 kg (3,184.63 metals, 310.98 cyanide), 14 years, 2005–2019; as reported 3,495.61
    2 Empaques Modernos de Guadalajara: 1,380.48 kg (1,285.69 metals, 94.79 cyanide), 18 years, 2004–2024; as reported 1,380.48
    3 Hilasal Mexicana: 1,351.98 kg (1,301.38 metals, 50.60 cyanide), 11 years, 2004–2016; as reported 1,351.98
    4 Casa Cuervo (José Cuervo): 901.72 kg (869.57 metals, 32.15 cyanide), 13 years, 2005–2024; as reported 10,433.17
   11 Nestlé (plantas de Ocotlán): 283.20 kg (219.96 metals, 63.24 cyanide), 10 years, 2004–2024; as reported 18,838.58
  ```

- **Note:** Rounded to the kilo. Celanese, Empaques Modernos and Hilasal keep the figures they had.

### P3. The note

- **Page and line:** `experiments/folleto/folleto.html`, l. 319 (new)
- **Before:** nothing
- **Now:**
  - En revisión, aparte, las tres mayores: Nestlé, 18,555 kg (2021 a 2023); Zoltek, 16,483 (2013); Casa Cuervo, 9,531 (2013).
  - Creemos que pueden ser errores de captura o de unidades.
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
    Nestlé (plantas de Ocotlán): 2021 a 2023, 18,555.38 kg, 160.0 times its next-highest year; left 283.20
    Zoltek de México: 2013, 16,483.11 kg, 309.8 times its next-highest year; left 53.75
    Casa Cuervo (José Cuervo): 2013, 9,531.46 kg, 50.1 times its next-highest year; left 901.72
    Mexichem Soluciones Integrales: 2017, 545.32 kg, 28.4 times its next-highest year; left 19.32
    Virbac México: 2009, 289.11 kg, 1,204.1 times its next-highest year; left 0.24
    IBM de México: 2006, 171.37 kg, 67.2 times its next-highest year; left 2.56
    Pemex Refinación: 2004, 32.02 kg, 92.5 times its next-highest year; left 0.74
  ```

- **Note:** The old paper chart had no note.

### P4. The date on the cover

- **Page and line:** `experiments/folleto/folleto.html`, l. 290 (before: l. 290 of 517d286)
- **Before:**
  - Revisado el 28 de noviembre de 2026 · aguagdl.com
- **Now:**
  - Revisado el 28 de noviembre de 2026; la gráfica de metales y cianuro, el 31 de diciembre · aguagdl.com
- **Note:** Only the chart was checked again on 31 December.

## /contamina-nestle · `web/contamina-nestle.html`

### N1. Neither page adds the figures under review

- **Page and line:** `web/contamina-nestle.html`, l. 251 (before: l. 251 of 517d286)
- **Before:**
  - La página del folleto sí las suma en su tabla de empresas, con este mismo aviso.
- **Now:**
  - Tampoco las suman ¿Quién contamina el agua? ni la página del folleto.
- **Note:** It follows from the two tables above.

### N2. Nestlé's 283.20 kg

- **Page and line:** `web/contamina-nestle.html`, l. 252 (before: l. 252 of 517d286)
- **Before:**
  - La tabla de ¿Quién contamina el agua? da 82.60 kg para Nestlé: la cifra sí se reproduce del RETC público —82.65 kg de metales y cianuro que la planta de Ocotlán reportó al agua entre 2013 y 2018 (61.51 kg de metales y 21.14 kg de cianuro), la ventana que cita RT—, no como metales solos de todo 2004–2018.
- **Now:**
  - La tabla de ¿Quién contamina el agua? da 283.20 kg para Nestlé: los 219.96 kg de metales y los 63.24 kg de cianuro que las plantas de Ocotlán reportaron de 2004 a 2024, sin las cifras en revisión.
  - Lagos de Moreno no entra porque esa tabla solo cubre municipios junto al río Santiago.
  - Antes del 31 de diciembre de 2026 daba 82.60 kg, la cifra de RT para 2013 a 2018.
- **Source:** [RT en Español, 23 Jan 2020](https://actualidad-rt.com/actualidad/340761-envenenamiento-ninos-mexico-rio-contaminacion-trasnacionales). Opened 31 Dec 2026, 12:31:04 UTC: live page, saved and read.
  - Exact words: «la compañía suiza de alimentos Nestlé, que arrojó al menos 82,6 kilogramos de contaminantes al agua de 2018 a 2013»
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
   11 Nestlé (plantas de Ocotlán): 283.20 kg (219.96 metals, 63.24 cyanide), 10 years, 2004–2024; as reported 18,838.58
  ```

- **Figures:** Nestlé in Ocotlán, from the CSV:

  ```text
  metals: 2004 88.00, 2007 11.75, 2013 17.05, 2014 18.55, 2015 7.26, 2016 18.66, 2021 8.07, 2022 4,565.64, 2023 77.72, 2024 1.11
  cyanide: 2004 28.00, 2007 14.10, 2013 21.14, 2021 13,961.53
  2013 to 2018: 82.65 kg (RT's period)
  ```


## The home page (one number) · `web/index.html`

### H1. How many companies, on the home page

- **Page and line:** `web/index.html`, l. 333, 345, 442 (before: l. 333, 345, 442 of 517d286)
- **Before:**
  - 39
  - 39 empresas y puntos de descarga nombran los registros oficiales del Río Santiago: quién contamina
  - Las 39 empresas y puntos de descarga que nombran los registros oficiales del Río Santiago y el daño a la salud, con sus fuentes.
- **Now:**
  - 56
  - 56 empresas y puntos de descarga nombran los registros oficiales del Río Santiago: quién contamina
  - Las 56 empresas y puntos de descarga que nombran los registros oficiales del Río Santiago y el daño a la salud, con sus fuentes.
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  40 companies in the RETC + 28 names in the REUDAC − 12 in both = 56
  in both: BorgWarner Morse Systems México, Casa Cuervo (José Cuervo), Cromadora Hermanos Pulido, Empaques Modernos de Guadalajara, Hershey México, Honda de México, Maquiladora de Oleaginosas, Mexichem Derivados (planta El Salto), Nestlé (plantas de Ocotlán), Quimi-Kao, Urrea Herramientas Profesionales, Zoltek de México
  ```

- **Note:** Only this number changed on the home page, in its three places.

## /antisionismo (one sentence) · `web/antisionismo.html`

### A1. Mekorot's agreement and the ambassador's

- **Page and line:** `web/antisionismo.html`, l. 175 (before: l. 175 of 517d286)
- **Before:**
  - México tiene acuerdos con Mekorot desde 2013 (Conagua).
- **Now:**
  - En 2013, la Conagua firmó un convenio con Mekorot y un acuerdo de cooperación con la embajadora de Israel en México (Conagua).
- **Source:** [Conagua, press release, 27 Nov 2013](https://www.gob.mx/conagua/prensa/firman-mexico-e-israel-acuerdo-para-la-remediacion-de-acuiferos). Opened 31 Dec 2026, 18:23:02 UTC: live page, saved and read.
  - Exact words: «firmaron un Convenio para la protección y remediación de acuíferos.»
  - Exact words: «el Titular de la Conagua, David Korenfeld y la Embajadora de Israel en México, Rodica Radian Gordon, firmaron un acuerdo sobre Cooperación en materia de Tecnologías del Agua y Administración de Recursos Hídricos.»
- **Note:** The same claim as on /contamina. The people named in the quotes are public servants, quoted in their posts. Whether either agreement is still in force: not checked, and the page no longer says «tiene».

## /correcciones · `web/correcciones.html`

### K1. Entry on the boy's age, Mekorot and Ciel

- **Page and line:** `web/correcciones.html`, l. 9 (new)
- **Before:** nothing
- **Now:**
  - En /contamina decíamos que el niño por el que la CNDH dirigió la Recomendación 12/2010 tenía 9 años; la CNDH escribió «menor de 9 años de edad».
  - También faltaba lo que esa recomendación dice del arsénico del río: que rebasaba la norma del agua para uso y consumo humano cuando el niño cayó, y que, según un informe de junio de 2008, cumplía con la norma de descargas.
  - Ahí y en /antisionismo decíamos que Mekorot firmó «acuerdos» con la Conagua.
  - El 27 de noviembre de 2013 la Conagua anunció dos: Mekorot firmó uno, sobre acuíferos; el otro, de cooperación en tecnologías del agua, lo firmó la embajadora de Israel en México.
  - Y en /folleto, la nota sobre Ciel citaba la portada de Coca-Cola México como si siguiera igual: ahora lleva la fecha en que la leímos, porque ya no trae esas palabras.
- **Note:** Sources: the rows of /contamina, /antisionismo and /folleto on each.

### K2. Entry on the table

- **Page and line:** `web/correcciones.html`, l. 17 (new)
- **Before:** nothing
- **Now:**
  - En /contamina rehicimos la tabla de empresas con el RETC verificado de la Semarnat, de 2004 a 2024.
  - La anterior decía dar los kilos del periodo que cada empresa reportó, pero los de Casa Cuervo, Grupo Celanese, ZF y Nestlé eran de menos años; decía reunir a las 21 empresas con más kilos, pero le faltaban Grivatec, Mexichem Soluciones Integrales y Onity Industrial; ponía una raya a Cromadora Hermanos Pulido y a Maquiladora de Oleaginosas, que reportaron 21.00 y 8.70 kg, y sumaba cifras que pueden ser errores de captura o de unidades.
  - Ahora todas las cifras en revisión, 45,607.77 de los 57,822.94 kg reportados de 2004 a 2024, van aparte: Zoltek pasa de 16,536.85 a 53.75 kg y Casa Cuervo, de 9,900.09 a 901.72.
  - Contamos otra vez los nombres de los dos registros: son 56 empresas y puntos de descarga, no 39, también en la portada. /contamina-nestle explica la nueva cifra de Nestlé, 283.20 kg; antes, 82.60.
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  40 companies in the RETC + 28 names in the REUDAC − 12 in both = 56
  en revisión: 45,607.77 of 57,822.94 kg (78.9%); left: 12,215.17
  ```

- **Figures:** The old table against the register: see «The old table» below.
- **Figures:** Sum:

  ```text
  of the kilos now under review, the old table held Zoltek 16,483.11 + Casa Cuervo 9,531.46 + Virbac 289.11 + IBM 171.37 + Pemex 32.02 = 26,507.07; Nestlé's 18,555.38 (2021 to 2023) and Mexichem Soluciones Integrales' 545.32 were not in it
  ```


### K3. Entry on the leaflet

- **Page and line:** `web/correcciones.html`, l. 18 (new)
- **Before:** nothing
- **Now:**
  - En /folleto y en el folleto para imprimir cambió la gráfica de metales y cianuro.
  - Se llamaba «Las empresas que más contaminan con metales y cianuro, junto al río Santiago» y ponía primero a Nestlé, Zoltek y Casa Cuervo, casi todo por cifras de uno o dos años que pueden ser errores.
  - Sin las cifras en revisión, las cuatro con más kilos son Grupo Celanese, Empaques Modernos de Guadalajara, Hilasal Mexicana y Casa Cuervo, y Nestlé queda en el lugar 11 de 40; las que están en revisión siguen a la vista, aparte.
  - Si tienes un folleto impreso antes de esta fecha, trae la gráfica anterior.
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
    1 Grupo Celanese: 3,495.61 kg (3,184.63 metals, 310.98 cyanide), 14 years, 2005–2019; as reported 3,495.61
    2 Empaques Modernos de Guadalajara: 1,380.48 kg (1,285.69 metals, 94.79 cyanide), 18 years, 2004–2024; as reported 1,380.48
    3 Hilasal Mexicana: 1,351.98 kg (1,301.38 metals, 50.60 cyanide), 11 years, 2004–2016; as reported 1,351.98
    4 Casa Cuervo (José Cuervo): 901.72 kg (869.57 metals, 32.15 cyanide), 13 years, 2005–2024; as reported 10,433.17
   11 Nestlé (plantas de Ocotlán): 283.20 kg (219.96 metals, 63.24 cyanide), 10 years, 2004–2024; as reported 18,838.58
  ```


### K4. Entry on Las Pintas

- **Page and line:** `web/correcciones.html`, l. 19 (new)
- **Before:** nothing
- **Now:**
  - En /contamina corregimos lo de Las Pintas.
  - El sistema antiguo volvió a usarse en parte en noviembre.
  - Faltaba lo que el Gobierno de Jalisco dijo el 14 de diciembre: que ya se habían recuperado 2 mil 100 de los 2 mil 500 litros por segundo perdidos con el cierre y que ya no había descargas sanitarias en Las Pintas, gracias a obras provisionales.
  - Las 150 descargas irregulares las informó el director de la Comisión Estatal del Agua, y un día después el de la Conagua, no «las autoridades» en general; /noticias decía lo mismo y también cambió.
  - Quitamos «Ninguna empresa ha sido señalada oficialmente por Las Pintas»: el 9 de septiembre, El Informador publicó que Tlaquepaque clausuró una concretera por derramar desechos hacia el Arroyo Seco.
  - Y Poncitlán no está río abajo de El Salto: ahí está la presa de donde sale el agua del sistema antiguo.
- **Note:** Sources: the rows of /contamina on Las Pintas, on the irregular discharges and on the concrete firm. «/noticias decía lo mismo y también cambió» is another session's (ad93efc): that heading of /noticias now names the CEA.

### K5. Entry on the REUDAC, CIATEJ and the recommendations

- **Page and line:** `web/correcciones.html`, l. 20 (new)
- **Before:** nothing
- **Now:**
  - En /contamina quitamos que el Gobierno de Jalisco muestreó las descargas del REUDAC en 2019 y que ya había entregado la lista al Gobierno federal: el documento no da la fecha del muestreo, y El Informador solo publicó que los hallazgos se reportarían esa semana.
  - El diagnóstico del CIATEJ usó 25 sitios en total, no 25 afluentes más el río.
  - La sección «Lo que ya reconocieron las autoridades» cambió de nombre: la Conagua no aceptó la Recomendación 12/2010, y el Ejecutivo del estado aceptó 43 de los 100 puntos de la 1/2009.
- **Note:** Sources: the rows of /contamina on the REUDAC, on CIATEJ and on the 2009 and 2010 recommendations.

### K6. Entry on health

- **Page and line:** `web/correcciones.html`, l. 21 (new)
- **Before:** nothing
- **Now:**
  - En la parte de salud de /contamina, decíamos que el estudio de la UdeG comparó a los habitantes con un «grupo de control»; el artículo habla de células de sangre no expuestas.
  - Los resultados de la Universidad Autónoma de San Luis Potosí los presentó el colectivo Un Salto de Vida.
  - Quitamos «Las causas se siguen estudiando», que la nota sobre los riñones de los niños no dice, y agregamos lo que sí dice: a dos pacientes les diagnosticaron enfermedad renal crónica en etapas tempranas, y el consumo de comida chatarra «es un factor que favorece a este problema».
- **Note:** Sources: the three health rows of /contamina. The last clause, on the two patients, is another session's (7d6705b).

## The companies' table, old and new

56 names: 49 rows and the seven of the note. Kilos from `empresas.py`; REUDAC from the government's list (Drive file, page image and text read).

| Company | Old: REUDAC | Old: kg, RETC | New: REUDAC, 2020 | New: years with a report | New: kg without the figures under review | As reported, 2004–2024 |
|---|---|---|---|---|---|---|
| Apelsa | Sí | — | Sí | — | — | — |
| Asociación de Colonos del Parque Industrial El Salto A.C. | Sí | — | Sí | — | — | — |
| BorgWarner Morse Systems México | Sí | 19.66 | Sí | 9 (2004–2024) | 72.24 | 72.24 |
| Casa Cuervo (José Cuervo) | Sí | 9,900.09 | Sí | 13 (2005–2024); 2013, en revisión | 901.72 | 10,433.17 |
| CEDIS Farmacias Guadalajara | Sí | — | Sí | — | — | — |
| Ciclo Combinado Tierra Mojada | not listed | not listed | — | 5 (2020–2024) | 375.45 | 375.45 |
| Convertidora GMV | Sí | — | Sí | — | — | — |
| Corporación de Occidente | not listed | not listed | — | 4 (2008–2024) | 246.00 | 246.00 |
| Cremería Carmen Álvarez (punto de descarga) | Sí | — | Sí | — | — | — |
| Cromadora Hermanos Pulido | Sí | — | Sí | 1 (2004) | 21.00 | 21.00 |
| Crown Envases México | — | 112.23 | — | 17 (2004–2023) | 300.87 | 300.87 |
| Cytec de México | Sí | — | Sí | — | — | — |
| DSM Nutritional Products México | not listed | not listed | — | 7 (2004–2023) | 10.77 | 10.77 |
| Empaques Modernos de Guadalajara | Sí | 219.72 | Sí | 18 (2004–2024) | 1,380.48 | 1,380.48 |
| Empaques Moldeados de América | not listed | not listed | — | 2 (2006–2007) | 1.78 | 1.78 |
| Envases Universales de México | — | 99.56 | — | 11 (2007–2024) | 231.22 | 231.22 |
| Fábrica de Mermeladas | Sí | — | Sí | — | — | — |
| Fábrica de Sulfato el Águila | Sí | — | Sí | — | — | — |
| Grivatec | not listed | not listed | — | 4 (2006–2010) | 615.43 | 615.43 |
| Grupo Celanese | — | 1,924.00 | — | 14 (2005–2019) | 3,495.61 | 3,495.61 |
| Hershey México | Sí | 421.51 | Sí | 14 (2006–2024) | 511.58 | 511.58 |
| Hilasal Mexicana | — | 1,349.51 | — | 11 (2004–2016) | 1,351.98 | 1,351.98 |
| Honda de México | Sí | 213.45 | Sí | 9 (2004–2014) | 216.19 | 216.19 |
| IBM de México | — | 172.84 | — | 3 (2006–2009); 2006, en revisión | 2.56 | 173.93 |
| Industrias Petroquímicas Mexicanas | — | 104.81 | — | 2 (2004–2006) | 104.26 | 104.26 |
| Infineum México | not listed | not listed | — | 8 (2004–2013) | 7.74 | 7.74 |
| Maquiladora de Oleaginosas | Sí | — | Sí | 2 (2013–2014) | 8.70 | 8.70 |
| Mexichem Derivados (planta El Salto) | Sí | 33.28 | Sí | 13 (2004–2016) | 34.72 | 34.72 |
| Mexichem Soluciones Integrales | not listed | not listed | — | 3 (2012–2018); 2017, en revisión | 19.32 | 564.64 |
| Nacional de Conductores Eléctricos | Sí | — | Sí | — | — | — |
| Nestlé (plantas de Ocotlán) | Sí | 82.60 | Sí | 10 (2004–2024); 2021 a 2023, en revisión | 283.20 | 18,838.58 |
| Onity Industrial | not listed | not listed | — | 2 (2004–2005) | 42.85 | 42.85 |
| Parque Industrial Guadalajara | Sí | — | Sí | — | — | — |
| Pemex Refinación | — | 32.75 | — | 5 (2004–2009); 2004, en revisión | 0.74 | 32.76 |
| Porcícola Los Arámbula y Lienzo Charro Taretán (punto de descarga) | Sí | — | Sí | — | — | — |
| Precitubo | — | 86.14 | — | 16 (2004–2024) | 134.61 | 134.61 |
| Productividad Envases de Jalisco | Sí | — | Sí | — | — | — |
| QAPI | not listed | not listed | — | 2 (2006–2007) | 10.77 | 10.77 |
| Quimi-Kao | Sí | 664.85 | Sí | 9 (2005–2024) | 679.62 | 679.62 |
| Sanmina SCI | — | 32.30 | — | 10 (2004–2021) | 40.01 | 40.01 |
| SASA Productora Industrializada (Sonora Agropecuaria) | Sí | — | Sí | — | — | — |
| SemMaterials México | not listed | not listed | — | 1 (2009) | 2.17 | 2.17 |
| Servicios Estrella Azul de Occidente | Sí | — | Sí | — | — | — |
| Tequila 7 Leguas, Fábrica Vencedora (punto de descarga) | Sí | — | Sí | — | — | — |
| Tequilera Casa Patrón (Patrón Spirits) | Sí | — | Sí | — | — | — |
| Urrea Herramientas Profesionales | Sí | 231.45 | Sí | 13 (2004–2024) | 283.12 | 283.12 |
| Virbac México | — | 289.80 | — | 2 (2007–2009); 2009, en revisión | 0.24 | 289.35 |
| ZF Suspension Technology Guadalajara | — | 163.94 | — | 14 (2005–2023) | 773.85 | 773.85 |
| Zoltek de México | Sí | 16,536.85 | Sí | 4 (2010–2013); 2013, en revisión | 53.75 | 16,536.86 |
| Aluminio y Tecnologías Siderúrgicas | not listed | not listed | — | in the note | under 1 kg | 0.0425 |
| Barras Metálicas | not listed | not listed | — | in the note | under 1 kg | 0.2926 |
| Cemex Concretos | not listed | not listed | — | in the note | under 1 kg | 0.0188 |
| Cromados Rivera | not listed | not listed | — | in the note | under 1 kg | 0.0026 |
| Effem México | not listed | not listed | — | in the note | under 1 kg | 0.0793 |
| Plásticos Rex | not listed | not listed | — | in the note | under 1 kg | 0.1969 |
| Tyco Valves and Controls de México | not listed | not listed | — | in the note | under 1 kg | 0.0024 |

## The old table

It said it gave «las 21 con más kilos» with «el periodo que cada empresa reportó», 2004–2018. Over 2004–2018, the 21 with most kilos in the register include Grivatec, Mexichem Soluciones Integrales and Onity Industrial, which the old table did not have. It showed a dash for Cromadora Hermanos Pulido (21.00 kg in the register) and Maquiladora de Oleaginosas (8.70 kg).

| Company | Old table | CSV, 2004–2018 | CSV, another period that gives the old figure |
|---|---|---|---|
| Zoltek de México | 16,536.85 | 16,536.86 |  |
| Casa Cuervo (José Cuervo) | 9,900.09 | 10,169.01 | 2008–2018: 9,900.10 |
| Grupo Celanese | 1,924.00 | 3,488.78 | RT's 1.92 tonnes (2008–2018) |
| Hilasal Mexicana | 1,349.51 | 1,351.98 |  |
| Quimi-Kao | 664.85 | 666.26 |  |
| Hershey México | 421.51 | 421.43 |  |
| Virbac México | 289.80 | 289.35 |  |
| Urrea Herramientas Profesionales | 231.45 | 230.74 |  |
| Empaques Modernos de Guadalajara | 219.72 | 218.01 |  |
| Honda de México | 213.45 | 216.19 |  |
| IBM de México | 172.84 | 173.93 |  |
| ZF Suspension Technology Guadalajara | 163.94 | 727.48 | 2010–2018: 163.95 |
| Crown Envases México | 112.23 | 111.88 |  |
| Industrias Petroquímicas Mexicanas | 104.81 | 104.26 |  |
| Envases Universales de México | 99.56 | 100.18 |  |
| Precitubo | 86.14 | 86.14 |  |
| Nestlé (plantas de Ocotlán) | 82.60 | 224.50 | 2013–2018: 82.65 |
| Mexichem Derivados (planta El Salto) | 33.28 | 34.72 |  |
| Pemex Refinación | 32.75 | 32.76 |  |
| Sanmina SCI | 32.30 | 32.30 |  |
| BorgWarner Morse Systems México | 19.66 | 18.92 |  |

## Checked and left as they were

26 sentences of /contamina, and the 28 names marked «Sí» under REUDAC. They hold, so they did not change. With the rows above, that is every sentence of the page that states a fact: what has no entry is headings, demands, the thanks of l. 297 and the page's stance.

- **`web/contamina.html`, l. 156:** El agua de Guadalajara viene sobre todo del Lago de Chapala y de la parte alta del Río Santiago.
  - Source: [El Informador, 7 Oct 2026](https://www.informador.mx/jalisco/chapala-aporta-6-de-cada-10-litros-asi-se-distribuye-el-agua-en-guadalajara-ante-la-rotacion-por-el-cierre-del-sistema-antiguo-20261007-0073.html). Opened 31 Dec 2026, 12:36:09 UTC.
    - Exact words: «desde el lago de Chapala, llega en conjunto el 63% del total del agua que se suministra para Guadalajara, es decir, seis de cada diez litros»
  - Source: [CEDHJ, Recomendación 10/2026 (PDF, 191 pages)](https://cedhj.org.mx/assets_web/doc/recomendaciones/emitidas/2026/20260430150739/recomendacion_1777583259457.pdf#page=50), PDF p. 50. Opened 31 Dec 2026, 12:31:04 UTC.
    - Exact words: «el río se bifurca, a través de la presa “Derivadora Corona” con el objeto de llevar agua para el uso público urbano al área metropolitana de Guadalajara»

- **`web/contamina.html`, l. 230:** Además, la Conagua tenía en 2022 a 479 titulares con permiso para descargar al Santiago, 153 de ellos industriales, y la Profepa contaba con solo tres inspectores de industria en la delegación (CNDH, Recomendación 134/2022).
  - Source: [CNDH, Recomendación 134/2022, 30 June 2022 (PDF, 204 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2022-07/REC_2022_134.pdf#page=23), PDF p. 23. Opened 31 Dec 2026, 12:31:06 UTC.
    - Exact words: «al 28 de marzo de 2022, contaba con 479 permisionarios de aguas residuales que descargan sus aguas residuales al río Santiago (153 de tipo industrial, 23 pecuario, 31 doméstico y/o público urbano, 217 de servicios, 5 múltiples y/o diferentes usos y 50 sin datos)»
  - Source: [CNDH, Recomendación 134/2022, 30 June 2022 (PDF, 204 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2022-07/REC_2022_134.pdf#page=16), PDF p. 16. Opened 31 Dec 2026, 12:31:06 UTC.
    - Exact words: «ya que cuenta con sólo tres inspectores en materia de industria para esa Delegación»
  - Note: True for 2022, and the sentence says 2022. Profepa's answer of 18 December 2026 to our request 340024400185026 gives two inspectors in Jalisco as of 20 November 2026, one of them posted at the airport (read in our transcription of the scan, not on its page image). Not added: outside this task.

- **`web/contamina.html`, l. 256:** El SIAPA reconoció que desde diciembre de 2025 empeoró la calidad del agua que entra al canal Las Pintas (Expansión).
  - Source: [Expansión Política, 7 Oct 2026](https://politica.expansion.mx/estados/2026/10/07/guadalajara-tendra-menos-agua-por-seis-meses-crisis). Opened 31 Dec 2026, 12:36:08 UTC.
    - Exact words: «SIAPA reconoció que se produjo un deterioro significativo de la calidad del agua que ingresaba al Canal de Las Pintas desde diciembre de 2025.»

- **`web/contamina.html`, l. 256:** También informó a la CEDHJ que el origen son descargas irregulares de aguas residuales desde Tlajomulco hacia el canal, y la CEDHJ concluyó que se violaron los derechos al agua y a la salud.
  - Source: [CEDHJ, Recomendación 10/2026 (PDF, 191 pages)](https://cedhj.org.mx/assets_web/doc/recomendaciones/emitidas/2026/20260430150739/recomendacion_1777583259457.pdf#page=74), PDF p. 74. Opened 31 Dec 2026, 12:31:04 UTC.
    - Exact words: «a través del cual informó que el origen fáctico se deriva de descargas irregulares de aguas sanitarias y residuales provenientes del municipio de Tlajomulco de Zúñiga hacia el canal Las Pinta»
  - Source: [CEDHJ, Recomendación 10/2026 (PDF, 191 pages)](https://cedhj.org.mx/assets_web/doc/recomendaciones/emitidas/2026/20260430150739/recomendacion_1777583259457.pdf#page=1), PDF p. 1. Opened 31 Dec 2026, 12:31:04 UTC.
    - Exact words: «Asunto: Violación de los derechos humanos a la legalidad, a la seguridad jurídica, al agua potable y saneamiento, a un medio ambiente sano, a la protección de la salud y a los derechos de acceso en materia ambiental»

- **`web/contamina.html`, l. 256:** El gobernador atribuyó la mala calidad del agua a las descargas irregulares a lo largo del canal y anunció que dejaría de usar Las Pintas y el sistema antiguo (Expansión).
  - Source: [Expansión Política, 7 Oct 2026](https://politica.expansion.mx/estados/2026/10/07/guadalajara-tendra-menos-agua-por-seis-meses-crisis). Opened 31 Dec 2026, 12:36:08 UTC.
    - Exact words: «Lemus explicó que la causa de la mala calidad del agua es el sistema antiguo de abastecimiento que trae el líquido del Lago de Chapala, ya que a lo largo del canal hay varias descargas irregulares que terminan en la Presa de Las Pintas»
    - Exact words: «anunció que suspenderá el uso del agua de la Presa Las Pintas y el antiguo sistema de abastecimiento Chapala»

- **`web/contamina.html`, l. 263:** En algunas estaciones encontró patógenos por arriba de los límites para descargas municipales, «lo cual es un indicador de que aguas residuales sin tratar son descargadas de forma directa»; en estiaje, cadmio y los plaguicidas heptacloro y aldrín, compuestos organoclorados que, según el estudio, están prohibidos en México desde 1991 (CIATEJ, 2022).
  - Source: [CIATEJ for FONNOR and Semadet, water-quality diagnosis, «Agosto 10, 2022» (PDF, 269 pages)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2024/04/Diagnostico-de-calidad-del-agua-en-los-rios-Santiago-y-Zula-y-sus-afluentes-1.pdf#page=3), PDF p. 3. Opened 31 Dec 2026, 12:31:04 UTC.
    - Exact words: «En algunas de las estaciones se detectó la presencia de patógenos por arriba de los límites recomendados para descargas de aguas residuales municipales lo cual es un indicador de que aguas residuales sin tratar son descargadas de forma directa»
    - Exact words: «se identificó durante el estiaje presencia importante de algunos metales pesados altamente tóxicos como el cadmio (Cd) y de compuestos organoclorados como el Heptacloro y el Aldrín»
    - Exact words: «los compuestos organoclorados fueron prohibidos en México desde el año 1991»

- **`web/contamina.html`, l. 263:** Son muestras de ríos y arroyos, no del agua de la llave.
  - Source: [CIATEJ for FONNOR and Semadet, water-quality diagnosis, «Agosto 10, 2022» (PDF, 269 pages)](https://riosantiago.jalisco.gob.mx/wp-content/uploads/2024/04/Diagnostico-de-calidad-del-agua-en-los-rios-Santiago-y-Zula-y-sus-afluentes-1.pdf#page=11), PDF p. 11. Opened 31 Dec 2026, 12:31:04 UTC.
    - Exact words: «La toma de muestras se realiza por la CEA en 25 sitios seleccionados de muestreo que se localizan en los ríos Santiago y Zula, así como en sus afluentes principales.»

- **`web/contamina.html`, l. 281:** 2009: la Comisión Estatal de Derechos Humanos de Jalisco emitió su Recomendación 1/2009 por la contaminación del Santiago (CEDHJ).
  - Source: [CEDHJ, Recomendación 1/2009, 27 January 2009 (PDF)](https://transparencia.info.jalisco.gob.mx/sites/default/files/Recoemndacion%2001_2009.pdf#page=1), PDF p. 1. Opened 31 Dec 2026, 12:31:05 UTC.
    - Exact words: «Recomendación 1/2009»
    - Exact words: «Guadalajara, Jalisco, 27 de enero de 2009»
  - Source: [CEDHJ, Recomendación 1/2009, 27 January 2009 (PDF)](https://transparencia.info.jalisco.gob.mx/sites/default/files/Recoemndacion%2001_2009.pdf#page=4), PDF p. 4. Opened 31 Dec 2026, 12:31:05 UTC.
    - Exact words: «la contaminación del río Santiago, su grado y sus fuentes»

- **`web/contamina.html`, l. 282:** Según la CNDH, el niño presentó «una intoxicación aguda por arsénico derivada del grave estado de contaminación del río Santiago».
  - Source: [CNDH, Recomendación 12/2010, 2 March 2010 (PDF)](https://www.cndh.org.mx/sites/default/files/doc/Recomendaciones/2010/REC_2010_012.pdf#page=17), PDF p. 17. Opened 31 Dec 2026, 12:31:05 UTC.
    - Exact words: «V1 presentó una intoxicación aguda por arsénico derivada del grave estado de contaminación del río Santiago»
  - Note: What the same document says about the arsenic in the river is now in the next sentence of the page: see its row.

- **`web/contamina.html`, l. 282:** La CNDH concluyó que los servidores públicos de la Conagua «encargados legalmente del control y vigilancia de la contaminación del río Santiago, incumplieron con los preceptos relativos a la protección a la salud y a la conservación del medio ambiente» (CNDH).
  - Source: [CNDH, Recomendación 12/2010, 2 March 2010 (PDF)](https://www.cndh.org.mx/sites/default/files/doc/Recomendaciones/2010/REC_2010_012.pdf#page=18), PDF p. 18. Opened 31 Dec 2026, 12:31:05 UTC.
    - Exact words: «encargados legalmente del control y vigilancia de la contaminación del río Santiago, incumplieron con los preceptos relativos a la protección a la salud y a la conservación del medio ambiente»

- **`web/contamina.html`, l. 167:** Nestlé, a fondo: cuánta agua de pozo puede sacar en Ocotlán y Lagos de Moreno, cuánta puede descargar a un río y qué reportó haber arrojado al agua, en Nestlé y el agua de Jalisco.
  - Note: A link: what it announces is on /contamina-nestle. The kilos there were rebuilt in this session from SEMARNAT's workbooks: metals 853.98 kg and cyanide 289.44 kg without the figures under review, all its plants in Jalisco.

- **`web/contamina.html`, l. 259:** En su oficio DG-135/2026, del 6 de marzo de 2026, dirigido al director de Agua Potable e Infraestructura Hidráulica de Tlajomulco, el SIAPA dice que su personal ha documentado que por el canal Las Pintas «transitan aguas residuales provenientes de descargas de aguas sanitarias y/o residuales que se encuentran dentro del municipio de Tlajomulco de Zúñiga».
  - Source: [SIAPA, oficio DG-135/2026, 6 March 2026 (PDF, 16 pages)](https://aguagdl.com/datos/siapa-dg-135-2026.pdf#page=1), PDF p. 1. Opened 31 Dec 2026, 18:48 UTC.
    - Exact words: «Guadalajara, Jalisco a 06 de marzo del 2026»
    - Exact words: «DIRECTOR DE AGUA POTABLE E INFRAESTRUCTURA HIDRAULICA»
    - Exact words: «por el Canal Las Pintas transitan aguas residuales provenientes de descargas de aguas sanitarias y/o residuales que se encuentran dentro del municipio de Tlajomulco de Zúñiga»

- **`web/contamina.html`, l. 259:** Nombra diez puntos principales por donde, según el oficio, entra agua «con olor y color característico del agua residual», y anexa un plano con los diez puntos y fotos con coordenadas de ocho sitios (siete de esos puntos y uno en el km 4 del Arroyo Seco).
  - Source: [SIAPA, oficio DG-135/2026, 6 March 2026 (PDF, 16 pages)](https://aguagdl.com/datos/siapa-dg-135-2026.pdf#page=4), PDF p. 4. Opened 31 Dec 2026, 18:48 UTC.
    - Exact words: «se han identificado los ingresos de caudales hacia el Canal Las Pintas con olor y color característico del agua residual, siendo los puntos principales en: El Capulín 1, 2 y 3, El Guayabo, El Zapote, La Carreta, El Edén, La Teja, Vaso Regulador Adolf Horn y 1º. De Mayo.»
  - Note: Plan with its list of ten points: PDF p. 7. Photographs with coordinates, pp. 8–15: Capulín 1, El Guayabo, La Carreta, El Edén, La Teja, Vaso Regulador Adolf Horn, km 4 of the Arroyo Seco and 1º de Mayo.

- **`web/contamina.html`, l. 259:** Según el SIAPA, el nitrógeno amoniacal del agua que se envía a la planta potabilizadora 1, en Miravalle, «ha alcanzado más de 3.50 mg/l»; el oficio lo pone junto al límite de 0.5 mg/L que, según el mismo oficio, fija la norma de agua para uso y consumo humano (NOM-127-SSA1-2021).
  - Source: [SIAPA, oficio DG-135/2026, 6 March 2026 (PDF, 16 pages)](https://aguagdl.com/datos/siapa-dg-135-2026.pdf#page=2), PDF p. 2. Opened 31 Dec 2026, 18:48 UTC.
    - Exact words: «el influente que es enviado a la planta potabilizadora no. 1, cabe señalar que el límite permisible establecido por la norma es de 0.5 mg/l, sin embargo, ha alcanzado más de 3.50 mg/l.»
  - Source: [SIAPA, oficio DG-135/2026, 6 March 2026 (PDF, 16 pages)](https://aguagdl.com/datos/siapa-dg-135-2026.pdf#page=4), PDF p. 4. Opened 31 Dec 2026, 18:48 UTC.
    - Exact words: «La Norma Oficial Mexicana NOM-127-SSA1-2021, que establece los límites permisibles de la calidad del agua para uso y consumo humano, indica como límite permisible 0.5 mg/L.»

- **`web/contamina.html`, l. 259:** También dice que desde diciembre de 2025 el deterioro es «mucho mayor al registrado durante el propio temporal de lluvias» y que esa condición «rebasa la capacidad operativa de la planta potabilizadora, ya que no fue diseñada para tratar agua con estas características de calidad».
  - Source: [SIAPA, oficio DG-135/2026, 6 March 2026 (PDF, 16 pages)](https://aguagdl.com/datos/siapa-dg-135-2026.pdf#page=4), PDF p. 4. Opened 31 Dec 2026, 18:48 UTC.
    - Exact words: «desde el mes de diciembre de 2025 se ha observado un deterioro significativo y mucho mayor al registrado durante el propio temporal de lluvias. Esta condición rebasa la capacidad operativa de la planta potabilizadora, ya que no fue diseñada para tratar agua con estas características de calidad.»

- **`web/contamina.html`, l. 259:** En las gráficas del oficio, el promedio mensual pasa de cerca de 0.1 mg/L en 2020 y 2021 a unos 3.6 mg/L en enero de 2026.
  - Source: [SIAPA, oficio DG-135/2026, 6 March 2026 (PDF, 16 pages)](https://aguagdl.com/datos/siapa-dg-135-2026.pdf#page=5), PDF p. 5. Opened 31 Dec 2026, 18:48 UTC.
    - Exact words: «los valores promedio mensuales de nitrógeno amoniacal del agua cruda que ingresa a la PP1»
  - Note: Read by eye on the charts of PDF pp. 2 and 5: about 0.1 in 2020 and 2021, about 3.6 at «ene-26».

- **`web/contamina.html`, l. 259:** Son mediciones del agua cruda que entra a la planta: el oficio no trae resultados del agua ya potabilizada ni de la que llega a las casas.
  - Source: [SIAPA, oficio DG-135/2026, 6 March 2026 (PDF, 16 pages)](https://aguagdl.com/datos/siapa-dg-135-2026.pdf#page=5), PDF p. 5. Opened 31 Dec 2026, 18:48 UTC.
    - Exact words: «los valores promedio mensuales de nitrógeno amoniacal del agua cruda que ingresa a la PP1»
  - Note: All 16 pages looked at: no result for treated water or for homes.

- **`web/contamina.html`, l. 259:** Tlajomulco nos entregó el oficio por transparencia el 24 de noviembre de 2026 (folio 140290426001765): el oficio completo (PDF, 16 páginas; difuminamos un nombre escrito a mano junto al sello de recibido de la primera página) y los valores mensuales de las gráficas (CSV).
  - Note: 16 pages, the handwritten name beside the stamp is blurred. Date from the project's private log: the platform dates the answer 23 November, and this letter came the next day with the annexes that were missing from it.

- **`web/contamina.html`, l. 261:** Los valores del CSV los leímos nosotros en las dos gráficas del oficio (pp. 2 y 5), que no traen la tabla, con un margen de ±0.05 mg/L.
  - Note: Both charts, on PDF pp. 2 and 5, come without a table of values.

- **`web/contamina.html`, l. 261:** El eje llega a enero de 2026, pero la línea tiene un punto más; lo tomamos como febrero de 2026 (unos 3.0 mg/L) porque el propio oficio habla de los promedios «de los meses de enero y febrero».
  - Source: [SIAPA, oficio DG-135/2026, 6 March 2026 (PDF, 16 pages)](https://aguagdl.com/datos/siapa-dg-135-2026.pdf#page=5), PDF p. 5. Opened 31 Dec 2026, 18:48 UTC.
    - Exact words: «los valores promedio de los meses de enero y febrero superaron entre el 39 y 88% los valores máximos presentados en años previos.»
  - Note: One point past «ene-26», at about 3.0.

- **`web/contamina.html`, l. 264:** «Hasta principios de 2012, los niveles de tratamiento de los 8.3 metros cúbicos por segundo (m3/s) de aguas residuales municipales de la AMG no rebasaban el 1%, según datos del» SIAPA.
  - Source: [McCulligh, «Los retos políticos y sociales del saneamiento de aguas residuales municipales: Casos de la Cuenca Alta del río Santiago» (PDF, 10 pages)](https://estudiosdeldesarrollo.mx/wp-content/uploads/2019/10/piCindy.pdf#page=3), PDF p. 3. Opened 31 Dec 2026, 18:23:01 UTC.
    - Exact words: «Hasta principios de 2012, los niveles de tratamiento de los 8.3 metros cúbicos por segundo (m3/s) de aguas residuales municipales de la AMG no rebasaban el 1%, según datos del Sistema Intermunicipal para los Servicios de Agua y Alcantarillado (SIAPA)»

- **`web/contamina.html`, l. 264:** Desde mayo de 2012 opera la planta de El Ahogado, «para tratar el 20% de las descargas domésticas», y desde 2014 la de Agua Prieta, que en 2018, por falta de un túnel colector entonces «aún sin licitar», no captaba las aguas del oriente de la ciudad.
  - Source: [McCulligh, «Los retos políticos y sociales del saneamiento de aguas residuales municipales: Casos de la Cuenca Alta del río Santiago» (PDF, 10 pages)](https://estudiosdeldesarrollo.mx/wp-content/uploads/2019/10/piCindy.pdf#page=3), PDF p. 3. Opened 31 Dec 2026, 18:23:01 UTC.
    - Exact words: «A partir de mayo de 2012, ha estado en operación la primera de las dos macro-plantas de tratamiento de la ZMG, la Planta de Tratamiento de Aguas Residuales (PTAR) El Ahogado, para tratar el 20% de las descargas domésticas de la ZMG. La segunda macro-planta, Agua Prieta, entró en operación en el año 2014, sin embargo, por falta de un túnel colector – aún sin licitar – esta planta no capta las aguas de las cuencas al oriente de la ciudad»
  - Note: The page says «en 2018», the year of the text, and not that it is so today.

- **`web/contamina.html`, l. 264:** Las dos se construyeron con contratos de construcción, operación y transferencia «de 20 años con empresas subsidiarias del grupo japonés Mitsui (Atlatec y Servicios de Agua Trident) y, en el caso de Agua Prieta, con la participación de la empresa mexicana ICA» (McCulligh, 2018).
  - Source: [McCulligh, «Los retos políticos y sociales del saneamiento de aguas residuales municipales: Casos de la Cuenca Alta del río Santiago» (PDF, 10 pages)](https://estudiosdeldesarrollo.mx/wp-content/uploads/2019/10/piCindy.pdf#page=3), PDF p. 3. Opened 31 Dec 2026, 18:23:01 UTC.
    - Exact words: «de 20 años con empresas subsidiarias del grupo japonés Mitsui (Atlatec y Servicios de Agua Trident) y, en el caso de Agua Prieta, con la participación de la empresa mexicana ICA»

- **`web/contamina.html`, l. 264:** Según datos de la CEA citados por El Informador en marzo de 2026, Jalisco tiene 231 plantas de tratamiento y al menos 87 fuera de operación (El Informador).
  - Source: [El Informador, «14 de marzo de 2026 - 04:00 hs»](https://www.informador.mx/jalisco/siapa-autoridades-toleran-contaminacion-del-agua-en-guadalajara-20260314-0025.html). Opened 31 Dec 2026, 18:23:01 UTC.
    - Exact words: «Según datos de la Comisión Estatal del Agua, en Jalisco existen 231 plantas de tratamiento, pero al menos 87 se encuentran fuera de operación.»

- **`web/contamina.html`, l. 265:** Según datos de la Conagua publicados por El Informador en marzo de 2026, «desde 2019 a la fecha, apenas se han aplicado 20 sanciones por descargas irregulares de aguas residuales en cuerpos de agua de Jalisco» (El Informador).
  - Source: [El Informador, «14 de marzo de 2026 - 04:00 hs»](https://www.informador.mx/jalisco/siapa-autoridades-toleran-contaminacion-del-agua-en-guadalajara-20260314-0025.html). Opened 31 Dec 2026, 18:23:01 UTC.
    - Exact words: «Datos proporcionados por la Comisión Nacional del Agua revelan que, desde 2019 a la fecha, apenas se han aplicado 20 sanciones por descargas irregulares de aguas residuales en cuerpos de agua de Jalisco.»

- **`web/contamina.html`, l. 285:** 2026: el relator especial de la ONU sobre sustancias tóxicas, Marcos Orellana, advirtió sobre las «zonas de sacrificio» en México, un término que también usa el observatorio «Zonas de Sacrificio en México»; la nota menciona a El Salto-Juanacatlán dentro de un listado de la Semarnat (Grupo Animal).
  - Source: [Grupo Animal, «22 de marzo de 2026»](https://grupoanimal.mx/sociedad/onu-zonas-sacrificio-mexico-emergencia). Opened 31 Dec 2026, 18:23:02 UTC.
    - Exact words: «externó su preocupación por la proliferación de zonas de sacrificio en México»
    - Exact words: «El observatorio de Zonas de Sacrificio en México, un proyecto colectivo impulsado por la organización Conexiones Climáticas»
    - Exact words: «la Secretaría de Medio Ambiente y Recursos Naturales (Semarnat) tiene identificadas seis regiones de emergencia ambiental que se encuentran en El Salto-Juanacatlán, Jalisco»

- **The 28 names under REUDAC**, against the 29 entries of [Gobierno de Jalisco, first part of the REUDAC, dated «5 de febrero 2020» (PDF, 1 page)](https://drive.google.com/file/d/1UzfDnXJ0MwzNB_WDz9OsoASqQiWyxepy/view), PDF p. 1. Opened 31 Dec 2026, 12:24:41 UTC; entry → name on the page:

  ```text
  Apelsa → Apelsa
  Asociación de Colonos del Parque Industrial El Salto A.C. → Asociación de Colonos del Parque Industrial El Salto A.C.
  BorgWarner Morse Systems Mexico, S.A. de C.V. → BorgWarner Morse Systems México
  CEDIS Farmacias Guadalajara → CEDIS Farmacias Guadalajara
  Convertidora GMV, S.A. de C.V. → Convertidora GMV
  Cromadora Hermanos Pulido S.A. de C.V. → Cromadora Hermanos Pulido
  Cytec de México, S.A. de C.V. → Cytec de México
  Descarga Cremería Carmen Álvarez → Cremería Carmen Álvarez (punto de descarga)
  Descarga José Cuervo (Punto de Descarga) → Casa Cuervo (José Cuervo)
  Descarga Porcícola Los Arámbula y Lienzo Charro Taretán → Porcícola Los Arámbula y Lienzo Charro Taretán (punto de descarga)
  Descarga Tequila 7 Leguas Fábrica Vencedora → Tequila 7 Leguas, Fábrica Vencedora (punto de descarga)
  Descarga Tequilera Casa Patrón (Patrón Spirits) → Tequilera Casa Patrón (Patrón Spirits)
  Empaques Modernos de Guadalajara, S.A. de C.V. → Empaques Modernos de Guadalajara
  Fábrica de Mermeladas, S.A. de C.V. → Fábrica de Mermeladas
  Fabrica de Sulfato el Aguila S.A de C.V. → Fábrica de Sulfato el Águila
  Hershey México, S.A. de C.V. → Hershey México
  Honda de México, S.A. de C.V. → Honda de México
  Maquiladora de Oleaginosas, S.A. de C.V. → Maquiladora de Oleaginosas
  Mexichem Derivados, S.A. de C.V. (Planta El Salto) → Mexichem Derivados (planta El Salto)
  Nacional de Conductores Eléctricos, S.A. de C.V. → Nacional de Conductores Eléctricos
  Nestle Servicios Industriales S.A. de C.V. (Ocotlán) → Nestlé (plantas de Ocotlán)
  Nestle Servicios Industriales S.A. de C.V. (Zula) → Nestlé (plantas de Ocotlán)
  Parque Industrial Guadalajara → Parque Industrial Guadalajara
  Productividad Envases de Jalisco, S.A. de C.V. → Productividad Envases de Jalisco
  Quimi-Kao S.A. de C.V. → Quimi-Kao
  SASA Productora Industrializada S.A. de C.V (Sonora Agropeceuaria) → SASA Productora Industrializada (Sonora Agropecuaria)
  Servicios Estrella Azul de Occidente S.A. de C.V → Servicios Estrella Azul de Occidente
  Urrea Herramientas Profesionales S.A. de C.V. → Urrea Herramientas Profesionales
  Zoltek de México, S.A. de C.V. → Zoltek de México
  ```

## Count

27 points: **26 fixed, 1 not checked**; 26 sentences and 28 names **stand**.

| Point of the task | Status | Where, or why |
|---|---|---|
| «Las 21 con más kilos» was false | fixed | C7, C8; and the companies' table below |
| Zoltek's and Casa Cuervo's kilos come from one year, 2013 | fixed | C12, C13, C14, C15; set apart, and the slip said as our reading |
| Sums that don't match their own years: Celanese, ZF, Nestlé | fixed | N2; and the companies' table below |
| The periods were the press's; the warning ran one way only | fixed | C8 |
| Profepa's «Sin irregularidades» for Casa Cuervo's Camichines plant and Siete Leguas | fixed | C10 |
| The number of companies on /contamina | fixed | C1, C5, C6, C9 |
| The number of companies on the home page | fixed | H1 |
| The leaflet's title, order and note, on the page | fixed | F1, F2, F3, F4, F5 |
| The leaflet's title, order and note, on paper | fixed | P1, P2, P3, P4; the HTML |
| The leaflet's printable files | fixed | `experiments/folleto/render.sh` needs macOS, so the session that checks this work ran it on the owner's Mac: commit 9852af2 on `main`. I looked at both images of that commit: the chart has the title, the order, the five figures and the note of the corrected HTML, the cover has its date, and nothing is cut off. `folleto.pdf` is not in git: not seen |
| «Río abajo, en El Salto, Juanacatlán y Poncitlán» | fixed | C3, C17 |
| The sampling «en 2019», and the official document nobody had opened | fixed | C4; opened: it gives no year for the sampling |
| «El gobierno entregó la lista al gobierno federal» | fixed | C11 |
| Las Pintas «dejó de usar» | fixed | C2, C16 |
| Who said the 150 irregular discharges | fixed | C18 |
| «Ninguna empresa ha sido señalada oficialmente por Las Pintas» | fixed | C19 |
| «25 afluentes y el cauce principal» | fixed | C20 |
| «Lo que ya reconocieron las autoridades» | fixed | C24, C25, C27 |
| The paper on DNA damage | fixed | C21 |
| The IACHR's measures MC-708-19 | fixed | C28; as the CNDH tells them |
| The IACHR's own resolution | not checked | oas.org answers 403 to this machine; its link is under «Not checked» |
| The Conahcyt document | fixed | C29 |
| Found while rereading: the boy's age, «9 años», on /contamina | fixed | C26 |
| Found while rereading: «acuerdos» with Mekorot, on /contamina and /antisionismo | fixed | C30, A1 |
| Found while rereading: Ciel's note cited a front page that no longer says it, on /folleto | fixed | F6 |
| Found while rereading: what the government said about Las Pintas on 14 December was missing, on /contamina | fixed | C16, C18 |
| Found while rereading: what Recommendation 12/2010 says about the arsenic in the river was missing on /contamina | fixed | C31; added once the owner agreed |

## Where these figures differ from the ones the task gave

- **Which kilos are held.** The task held 43,514.89 kg: Nestlé's cyanide of 2021 (13,961.53) and metals of 2022 (4,565.64), and the metals of 2013 of Zoltek (15,679.63) and Casa Cuervo (9,308.09). The pages hold the whole year of a company, cyanide included, because it comes from the same report and jumps too: Zoltek's cyanide goes from 4.09 kg in 2012 to 803.49 in 2013, Casa Cuervo's to 223.37 when its next-highest year is 22.00.
- **Order.** So Casa Cuervo stays fourth, with 901.72 kg, and Zoltek is not fifth but nineteenth, with 53.75.
- **Nestlé: 283.20 kg, eleventh of 40,** not 311.41 and twelfth. /contamina-nestle already held four figures, and the fourth is 28.21 kg of metals of 2023: 311.41 − 28.21 = 283.20. The two pages now hold the same four.
- **Four more companies** pass the same rule (a year more than ten times the company's next-highest): IBM, Mexichem Soluciones Integrales, Pemex and Virbac. With them, 45,607.77 of the 57,822.94 kg are held.
- **56 names, no minimum.** 40 in the RETC + 28 in the REUDAC − 12 in both. The CSV also has 56 establishments: a coincidence, not the same count.

## Changed though the task did not list it

- `web/contamina-nestle.html`, two sentences: they explained /contamina's old 82.60 kg and /folleto's old raw total, and neither exists now.
- Three claims found wrong or out of date while rereading: the boy's age and Mekorot's agreements on /contamina (the second also on /antisionismo), and the note on Ciel on /folleto. Each has its row.
- What the government said about Las Pintas on 14 December, which /contamina lacked: in the rows on the old system and on the irregular discharges.
- What the CNDH's Recommendation 12/2010 says about the arsenic in the river, pp. 10 and 18. /contamina quoted that document on the boy's poisoning and mentioned neither statement. I asked the owner, who agreed; it has its row.
- `experiments/contamina-nestle/empresas.py` writes the tables of both pages and the paper chart from the CSV, and `scripts/check.sh` runs its `--check`. It replaces `experiments/folleto/top_metales.py`.
- `pipelines/copy_rules.py`: eleven rules, so that the old claims can't come back.

## The rest of /folleto and the paper leaflet

Read whole. Only the metals chart and the note on Ciel changed.

- **Its 47 quotes:** 28 found word for word on the live pages it links. Four of SinEmbargo's (ll. 232 to 234) are in that page's own data; seven of AC Bebidas' annual report (ll. 204, 205, 207 and 208) and two of The Food Tech's «cero agua» story (l. 185), in the project's archived copies. One changed (l. 278). One is a search term (l. 322). The other four are under «Not checked».
- **Nestlé's kilos, l. 186:** rebuilt from SEMARNAT's 21 yearly workbooks. Metals, 5,447.8232 − 4,565.6384 (2022) − 28.2067 (2023) = 853.9781 kg; cyanide, 14,250.9730 − 13,961.5328 (2021) = 289.4402 kg. The chart's 283.20 is Ocotlán alone.
- **The paper version** says nothing that the page doesn't.
- **Links:** 30 of 40 open from here; the ten that don't are listed below.

## The same claims on pages of other sessions

- `web/exige.html`, l. 347: «El sistema que se cerró en octubre recibe descargas…», though part of it has pumped again since November. Another session corrected it (d2343e2).
- `web/noticias.html`, l. 712, a heading that gave the 150 discharges to «las autoridades»: another session corrected it (ad93efc).

## Checks

- `scripts/check.sh`, last line before the last push (02e504d, 1 January, 00:43:02 UTC): `PASS: all 36 checks in 60s (default)`. It also passed before the other three: on 862964d (31 December, 17:54:59 UTC), bee4987 (18:38:46) and 8a7ed78 (19:05:58). The Go integration tests need a database and skip in that run.
- On GitHub, `test`, `docker` and `Workers Builds: agua-gdl`, all `success` on 862964d, bee4987, ad93efc, 702e4e5, 8a7ed78 and 02e504d.
- 37 mistakes planted one by one in the pages and the script: the check caught all 37.
- Every changed block looked at on screenshots at 390 and 1300 px, those of the second push at 19:01 UTC, once it was live.
- Two reviewers who had not written the pages, one round each. What they found was corrected before the first push. They did not see the other three pushes, bee4987, 8a7ed78 and 02e504d.

## Published

On `main` since 17:56:39 UTC of 31 December; bee4987 since 18:39:06, 8a7ed78 since 19:06:23 and 02e504d since 00:43:08 of 1 January (18:43 of 31 December in Guadalajara). No pull request. GitHub accepted the four pushes with this notice: «Bypassed rule violations for refs/heads/main: - Changes must be made through a pull request.» Live, read back from the site:

```text
00:47:53 UTC 200 https://aguagdl.com/contamina: 129 of 129 new sentences there, 0 of 76 old ones left, bytes equal
00:47:54 UTC 200 https://aguagdl.com/folleto: 18 of 18 new sentences there, 0 of 13 old ones left, bytes equal
00:47:54 UTC 200 https://aguagdl.com/contamina-nestle: 4 of 4 new sentences there, 0 of 2 old ones left, bytes equal
00:47:54 UTC 200 https://aguagdl.com/: 5 of 5 new sentences there, 0 of 5 old ones left, bytes equal
00:47:54 UTC 200 https://aguagdl.com/antisionismo: 1 of 1 new sentences there, 0 of 1 old ones left, bytes equal
00:47:54 UTC 200 https://aguagdl.com/correcciones: 80 of 80 new sentences there, 0 of 1 old ones left, bytes equal
ok

00:48:12 UTC https://aguagdl.com/contamina l. 162: Entre los dos suman 56 empresas y puntos de descarga; 12 aparecen en los dos:
00:48:12 UTC https://aguagdl.com/contamina l. 232: No sumamos esos años en la tabla, igual que las cuatro cifras de Nestlé de 2021 a 2023 que ya estaban en revisión: son 45,607.77 de los 57,822.94 kg reportados, el 79%.
00:48:12 UTC https://aguagdl.com/contamina l. 233: Pueden ser errores de captura o de unidades, como un gramo escrito como kilo.
00:48:12 UTC https://aguagdl.com/contamina l. 204: Nestlé (plantas de Ocotlán) | Sí | 10 (2004–2024); 2021 a 2023, en revisión | 283.20
00:48:12 UTC https://aguagdl.com/contamina l. 222: Zoltek de México | Sí | 4 (2010–2013); 2013, en revisión | 53.75
00:48:12 UTC https://aguagdl.com/contamina l. 254: En noviembre volvió a usarse en parte: el día 17 entró en funcionamiento el segundo equipo de bombeo de Las Pintas y, según el gobernador, los dos aportaban mil 360 de los cerca de 2 mil 500 litros por segundo que se dejaron de conducir (Publimetro, Crónica Jalisco).
00:48:12 UTC https://aguagdl.com/contamina l. 254: El 14 de diciembre, el gobernador dijo que ya se habían recuperado 2 mil 100 de los 2 mil 500 (Excélsior).
00:48:12 UTC https://aguagdl.com/contamina l. 257: El día 14, un subsecretario de la Secretaría de Infraestructura y Obra Pública (SIOP) aseguró que «Ya no hay descargas sanitarias en Las Pintas», gracias a obras provisionales, mientras se construyen los colectores (El Informador).
00:48:12 UTC https://aguagdl.com/contamina l. 282: 2010: la Comisión Nacional de los Derechos Humanos (CNDH) dirigió su Recomendación 12/2010 a la Conagua por un niño, «menor de 9 años de edad», que cayó al Santiago el 25 de enero de 2008 y murió el 13 de febrero de ese año.
00:48:12 UTC https://aguagdl.com/contamina l. 282: La recomendación dice que, cuando el niño cayó, el arsénico del río rebasaba la norma del agua para uso y consumo humano (NOM-127, p. 18), y cita un informe de junio de 2008 del Instituto Mexicano de Tecnología del Agua (IMTA) en el que todos los valores de arsénico cumplían con la norma de descargas (NOM-001) y con la Ley Federal de Derechos (p. 10).
00:48:12 UTC https://aguagdl.com/contamina l. 282: La Conagua no aceptó la recomendación (CNDH, Carta de Novedades 226).
00:48:12 UTC https://aguagdl.com/contamina l. 302: Mekorot, la empresa nacional de agua de Israel, firmó en 2013 un convenio con la Conagua para proteger y remediar acuíferos (Conagua) y está en la base de datos de la ONU de empresas con actividades en los asentamientos israelíes en territorio palestino ocupado (ONU).
00:48:12 UTC https://aguagdl.com/folleto l. 240: Metales y cianuro que las empresas reportaron al agua
00:48:12 UTC https://aguagdl.com/folleto l. 254: En revisión, aparte: Nestlé, 18,555.38 kg (2021 a 2023); Zoltek, 16,483.11 kg (2013), y Casa Cuervo, 9,531.46 kg (2013).
00:48:12 UTC https://aguagdl.com/folleto l. 278: La pusimos porque su portada hablaba de «tapas Powerade, Ciel y Flashlyte» el 28 de noviembre de 2026, y porque Expansión dice que, a través de Coca-Cola FEMSA, se comercializa «agua embotellada Ciel».
00:48:12 UTC https://aguagdl.com/antisionismo l. 175: En 2013, la Conagua firmó un convenio con Mekorot y un acuerdo de cooperación con la embajadora de Israel en México (Conagua).
00:48:12 UTC https://aguagdl.com/ l. 442: Las 56 empresas y puntos de descarga que nombran los registros oficiales del Río Santiago y el daño a la salud, con sus fuentes.
00:48:12 UTC https://aguagdl.com/contamina-nestle l. 252: La tabla de ¿Quién contamina el agua? da 283.20 kg para Nestlé: los 219.96 kg de metales y los 63.24 kg de cianuro que las plantas de Ocotlán reportaron de 2004 a 2024, sin las cifras en revisión.
00:48:12 UTC https://aguagdl.com/correcciones l. 9: En /contamina decíamos que el niño por el que la CNDH dirigió la Recomendación 12/2010 tenía 9 años; la CNDH escribió «menor de 9 años de edad».
00:48:12 UTC https://aguagdl.com/correcciones l. 9: También faltaba lo que esa recomendación dice del arsénico del río: que rebasaba la norma del agua para uso y consumo humano cuando el niño cayó, y que, según un informe de junio de 2008, cumplía con la norma de descargas.
00:48:12 UTC https://aguagdl.com/correcciones l. 17: En /contamina rehicimos la tabla de empresas con el RETC verificado de la Semarnat, de 2004 a 2024.
```

/correcciones and the home page are counted whole: 80 and 5 new sentences, other sessions' included. Mine on the home page are the three with the number 56.

## Cold reread

- First, before publishing (14:05 UTC): the 45 rows written by then, each source at the place cited. Three things corrected: the concrete firm's closure was dated by the story and not by the closure; the deputy's quote was cut short; some command lines showed more than the row needed. The rows that changed afterwards were reread before publishing.
- Second (18:07 UTC): every source downloaded again and the 132 quotes looked for at the page cited: 127 found word for word. The other five are Milenio's, whose page answers 403 to this machine: they were compared with the archived copy only. Nothing to correct.
- Third (18:58 UTC): the nine sources of the entries added since, downloaded again: their 18 quotes found word for word.
- Fourth (19:08 UTC): the six sources of the two sentences on Las Pintas, downloaded again: their 13 quotes found word for word.
- Fifth (1 January, 00:47 UTC): the CNDH's recommendation, the CEDHJ's 10/2026 and the story on the 461 children, downloaded again: their 18 quotes found word for word, those on the arsenic among them.

## Not checked, or not opened from here

- The IACHR's resolution 7/2020 (MC-708-19), linked on /contamina: `https://www.oas.org/es/cidh/decisiones/pdf/2020/7-20MC708-19-ME.docx` answers 403 to this machine. Not checked in the original; the sentence follows the CNDH's Recommendation 134/2022, p. 24.
- The paper in *Toxics* on the publisher's own page (`https://www.mdpi.com/2305-6304/13/10/887`, where the DOI leads): 403. Its full text was read in Europe PMC.
- Milenio's story on its live page (`https://www.milenio.com/comunidad/contaminacion-rio-santiago-intoxica-habitantes-salto`): 403. Read in the project's archived copy of the page.
- Why the figures under review are so high: not known. That they may be typing or unit slips is our inference, and the pages say so; SEMARNAT was asked for two of those reports, Zoltek's and Casa Cuervo's of 2013 (folio 340026700724526).
- /folleto, four quotes that no page opened here and no archived source has word for word: l. 203 «Producción y/o distribución de bebidas carbonatadas y no carbonatadas», l. 210 «uno de los embotelladores de Coca-Cola más importantes del mundo», l. 299 «la marca de café de altura 100% arábica» and l. 300 «Con 37 años en el mercado y originario de Veracruz…».
- /folleto, l. 278: what Coca-Cola México's front page said on 28 November. The leaflet's session read it that day; no capture was kept.
- /folleto, the well volumes of Bebidas Mundiales' three titles: read on screen in Conagua's registry on 28 November by the leaflet's session; the registry refuses this machine.
- /folleto, the ten links that don't open from here:
  - `https://app.conagua.gob.mx/consultarepda.aspx` (403)
  - `https://www.arcacontal.com/es` (403)
  - `https://www.bmv.com.mx/es/Grupo_BMV/InfoFinanciera/ACBE-32774` (no answer)
  - `https://www.elsiglodetorreon.com.mx/noticia/2014/abren-planta-con-cero-agua.html` (403)
  - `https://thefoodtech.com/packaging-y-procesamiento/inauguran-primera-fabrica-de-alimentos-cero-agua/` (403)
  - `https://thefoodtech.com/packaging-y-procesamiento/blason-celebra-con-elegancia/` (403)
  - `https://thefoodtech.com/soluciones-y-tecnologia-alimentaria/descubre-el-cafe-mexicano-de-cafiver/` (403)
  - nestle.com.mx: `/brands`, `/brands/nutricion-infantil` and `/brands/nestle-professional` (403)

FINISHED · on `main`: 2262647, e6e8228, b5e2a80, cd80ff0, 50a0c57, fe7f964, 73d77a4, 862964d, bee4987, 8a7ed78, 02e504d · by other sessions: 9852af2, the leaflet's printable files, rendered on the owner's Mac; 7d6705b, the end of the kidney sentence; dddb99d, Tlajomulco's answers and the end of the sentence on the river, on /contamina; ad93efc and d2343e2, the same claims on /noticias and /exige · not checked: the IACHR's own resolution (403), four quotes, one front page and three titles of /folleto, and the links listed above
