# Proof table: /contamina, /folleto, the paper leaflet

Session 3 of the corrections of 31 December 2026. Every sentence added or changed on these pages, with the source that supports it. Base: commit 9b45c42 of `main`.

- Pages: `web/contamina.html`, `web/folleto.html`, `experiments/folleto/folleto.html`, two notes of `web/contamina-nestle.html`, one number of `web/index.html`, five entries of `web/correcciones.html`.
- A script wrote this file from the pages and the sources saved in this session. It takes each sentence and its line from the page, and it compared each of the 73 quotes with the saved document, at the page cited: it stops if a quote isn't there word for word (it ignores only spaces, line breaks and end-of-line hyphens) or if a changed sentence has no row.
- All the PDFs cited are digital text, none is a scan. Lists of table rows are written with « | » between cells.
- To repeat the figures: `python3 experiments/contamina-nestle/empresas.py --check` (the pages against the CSV) and `pruebas/origen.py` (the CSV against SEMARNAT's own workbooks; its first lines say how).

## Where the kilos come from

SEMARNAT, *Registro de Emisiones y Transferencia de Contaminantes*, verified base 2004–2024: [index](http://sinat.semarnat.gob.mx/retc/retc/index.php), file `RETC_Verificado_2004-2024.zip` (29,618,132 bytes, Last-Modified 19 January 2026, sha256 `e61bac509d9e452e863bbbe9cefd6d62c4fd625aeac293a9a59062463be9d663`), downloaded on 31 December 2026 at 12:37:59 UTC. The published CSV is `experiments/contamina-nestle/retc-santiago-2004-2024.csv`. `pruebas/origen.py` rebuilds it from the workbooks:

```text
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
ok: 95 rows, sentences and counts match
```

## /contamina · `web/contamina.html`

### C1. How many companies: 56, not 39

- **Page and line:** `web/contamina.html`, l. 8, 13, 162, 169 (before: l. 8, 13, 158, 165 of 9b45c42)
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

- **Page and line:** `web/contamina.html`, l. 156 (before: l. 152 of 9b45c42)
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

- **Page and line:** `web/contamina.html`, l. 156 (before: l. 152 of 9b45c42)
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

- **Page and line:** `web/contamina.html`, l. 164 (before: l. 160 of 9b45c42)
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

- **Page and line:** `web/contamina.html`, l. 164 (before: l. 160 of 9b45c42)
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

- **Page and line:** `web/contamina.html`, l. 165 (before: l. 161 of 9b45c42)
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

- **Page and line:** `web/contamina.html`, l. 171 (before: l. 167 of 9b45c42)
- **Before:**
  - Empresa | Señalada en el REUDAC | Metales y cianuro al agua, RETC (kg)
- **Now:**
  - Empresa | REUDAC, 2020 | Años con reporte en el RETC, 2004–2024 | Kilos al agua, sin los que están en revisión
- **Note:** The rows are in «The companies' table» below.

### C8. Notes under the table

- **Page and line:** `web/contamina.html`, l. 226, 227 (before: l. 210 of 9b45c42)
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

### C9. Profepa's inspections of Casa Cuervo and Siete Leguas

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

### C10. «Pudieran estar ligadas»: announced, not handed over

- **Page and line:** `web/contamina.html`, l. 230 (before: l. 212 of 9b45c42)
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

### C11. The figures under review: the rule and the total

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

### C12. The figures under review: why they may be slips

- **Page and line:** `web/contamina.html`, l. 233 (new)
- **Before:** nothing
- **Now:**
  - Pueden ser errores de captura o de unidades, como un gramo escrito como kilo.
  - Es nuestra lectura: la Semarnat publica esas cifras en su base verificada.
  - En el reporte de Casa Cuervo de 2013, el cadmio viene en dos renglones, uno con 0.6619 kg (sus compuestos) y otro con 661.9: mil veces más.
  - Con el arsénico pasa casi lo mismo: 0.364045 y 364.04.
  - En el de Zoltek del mismo año, el níquel, el cromo y el plomo llevan la misma cifra, 4,666 kg cada uno; en 2012, los seis metales y el cianuro sumaban 53.20 kg.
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

- **Note:** An inference, written as one. 661.9 ÷ 0.6619 = 1,000; 364.04 ÷ 0.364045 = 999.99, hence «casi lo mismo».

### C13. The request to Semarnat

- **Page and line:** `web/contamina.html`, l. 234 (new)
- **Before:** nothing
- **Now:**
  - El 1 de diciembre de 2026 le pedimos por transparencia a la Semarnat esos dos reportes de 2013, con la cantidad y la unidad, y el registro de su verificación (folio 340026700724526).
  - El plazo para responder vence el 15 de enero de 2027.
  - Las cifras que sí sumamos tampoco están comprobadas: solo no rebasan esa regla.
  - Y la regla no sirve para una empresa con un solo año de reporte.
- **Note:** Folio 340026700724526, filed on 1 December 2026 on the Plataforma Nacional de Transparencia; answer due on 15 January 2027, both read in this session in the platform's own list of our requests (private file; the folio is public). The last two sentences are the rule's limits: ours.

### C14. The table of the figures under review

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


### C15. Where the water comes from: the old system

- **Page and line:** `web/contamina.html`, l. 254 (before: l. 218 of 9b45c42)
- **Before:**
  - 6 de cada 10 litros venían de Chapala antes del cierre: 44% por el acueducto y 19% por el «sistema antiguo», el que el SIAPA dejó de usar, según estimaciones del especialista Juan Pablo Macías con datos del SIAPA (El Informador).
- **Now:**
  - 6 de cada 10 litros venían de Chapala antes del cierre: 44% por el acueducto y 19% por el «sistema antiguo», el que se suspendió en octubre, según estimaciones del especialista Juan Pablo Macías con datos del SIAPA (El Informador).
  - En noviembre volvió a usarse en parte: el día 17 entró en funcionamiento el segundo equipo de bombeo de Las Pintas y, según el gobernador, los dos aportan mil 360 de los cerca de 2 mil 500 litros por segundo que se dejaron de conducir (Publimetro, Crónica Jalisco).
- **Source:** [El Informador, 7 Oct 2026](https://www.informador.mx/jalisco/chapala-aporta-6-de-cada-10-litros-asi-se-distribuye-el-agua-en-guadalajara-ante-la-rotacion-por-el-cierre-del-sistema-antiguo-20261007-0073.html). Opened 31 Dec 2026, 12:36:09 UTC: live page, saved and read.
  - Exact words: «el Sistema Antiguo aporta 2.36 metros cúbicos por segundo (m³/s) para la ciudad, lo que representa el 19% del caudal total»
- **Source:** [Publimetro, 17 Nov 2026](https://www.publimetro.com.mx/jalisco/2026/11/17/jalisco-recupera-54-del-caudal-perdido-al-activar-segundo-bombeo-en-las-pintas/). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «Jalisco recuperó 54% de la capacidad de conducción de agua que había perdido tras el cierre de su antiguo sistema de abastecimiento, luego de que este martes 17 de noviembre entró en funcionamiento el segundo equipo de bombeo de Las Pintas.»
  - Exact words: «El gobernador Pablo Lemus Navarro informó que los dos equipos aportan mil 360 litros por segundo, de los aproximadamente dos mil 500 que se dejaron de conducir cuando se suspendió el sistema anterior.»
- **Source:** [Crónica Jalisco, 18 Nov 2026](https://www.cronica.com.mx/jalisco/bienestar/2026/11/18/lemus-preve-reducir-tandeos-de-agua-en-diciembre-con-recuperacion-de-bombeo/). Opened 31 Dec 2026, 12:36:09 UTC: live page, saved and read.
  - Exact words: «el primer sistema de bombeo fue encendido hace ocho días y permitió recuperar 680 L/s, mientras que el segundo comenzó a operar este martes 17 de noviembre, con otros 680 L/s.»
- **Figures:** Sum:

  ```text
  680 + 680 = 1,360
  ```


### C16. Where the old system takes its water

- **Page and line:** `web/contamina.html`, l. 255 (before: l. 219 of 9b45c42)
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

### C17. The irregular discharges: who said each figure

- **Page and line:** `web/contamina.html`, l. 257 (before: l. 220 of 9b45c42)
- **Before:**
  - A mediados de octubre, el SIAPA hablaba de 72 puntos de descarga irregulares (SDP Noticias); el 27 de octubre, las autoridades reportaron 150 descargas irregulares, 50 de ellas inhabilitadas (El Informador).
- **Now:**
  - Las descargas irregulares.
  - A mediados de octubre, el director del SIAPA hablaba de al menos 72 puntos en el recorrido del canal (SDP Noticias).
  - El 27 de octubre, El Informador publicó que ya eran 150 en el sistema antiguo, 50 de ellas inhabilitadas, según el director de la Comisión Estatal del Agua (CEA) (El Informador); un día después, el director general de la Conagua habló de «150 descargas irregulares, de las cuales ya se clausuraron 80» (Presidencia).
  - A principios de diciembre, la CEA reportaba haber atendido alrededor del 80% de las 158 detectadas (El Informador).
- **Source:** [SDP Noticias, 14 Oct 2026](https://www.sdpnoticias.com/estados/jalisco/jalisco-apunta-a-descargas-domiciliarias-e-industriales-por-la-contaminacion-del-agua/). Opened 31 Dec 2026, 12:31:04 UTC: live page, saved and read.
  - Exact words: «De acuerdo con Ismael Jáuregui, director del Sistema Intermunicipal de los Servicios de Agua Potable y Alcantarillado (SIAPA), se han detectado al menos 72 puntos de descargas irregulares en el recorrido que sigue el canal de Las Pintas»
- **Source:** [El Informador, 27 Oct 2026](https://www.informador.mx/jalisco/agua-crecen-descargas-residuales-en-las-pintas-20261027-0020.html). Opened 31 Dec 2026, 12:31:03 UTC: live page, saved and read.
  - Exact words: «El número de descargas irregulares de aguas residuales detectadas en el Sistema Antiguo de Abasto Chapala-Guadalajara aumentó a 150, luego de que en una semana se identificaran 47 nuevos puntos de contaminación, informó el director de la Comisión Estatal del Agua (CEA), Luis Barboza Niño.»
  - Exact words: «De las 150 descargas localizadas, 50 ya fueron inhabilitadas.»
- **Source:** [Presidencia de la República, 28 Oct 2026](https://www.gob.mx/presidencia/prensa/gobierno-de-mexico-invertira-14-mil-500-mdp-para-garantizar-agua-en-guadalajara-sin-deuda-ni-privatizacion-presidenta-claudia-sheinbaum). Opened 31 Dec 2026, 12:36:08 UTC: live page, saved and read.
  - Exact words: «se realiza un proceso de ordenamiento mediante el cual se han detectado 150 descargas irregulares, de las cuales ya se clausuraron 80.»
- **Source:** [El Informador, 3 Dec 2026](https://www.informador.mx/jalisco/mejora-de-calidad-del-agua-es-gracias-a-decisiones-tomadas-tandeos-se-reduciran-a-partir-del-15-de-diciembre-lemus-20261203-0126.html). Opened 31 Dec 2026, 12:36:24 UTC: live page, saved and read.
  - Exact words: «La CEA reportó que había atendido alrededor del 80% de las 158 detectadas.»
- **Note:** The officials named in the quotes are public servants, quoted in their posts. In the Presidencia page the words are those of Conagua's director general.

### C18. Which companies: the concrete firm, the complaints

- **Page and line:** `web/contamina.html`, l. 258 (before: l. 220 of 9b45c42)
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

### C19. CIATEJ: 25 sites in all

- **Page and line:** `web/contamina.html`, l. 263 (before: l. 225 of 9b45c42)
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
- **Note:** CIATEJ's own summary (p. 3) speaks of «el monitoreo de 25 corrientes tributarias y de la corriente principal», which the page had followed; its method and its table of stations give 25 in all. In the second sentence only the CEA's name was shortened, since it now appears in full earlier.

### C20. Health: the UdeG study

- **Page and line:** `web/contamina.html`, l. 272 (before: l. 234 of 9b45c42)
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
- **Note:** The comparison was with unexposed blood cells, not with a control group of people.

### C21. Health: the UASLP study

- **Page and line:** `web/contamina.html`, l. 273 (before: l. 235 of 9b45c42)
- **Before:**
  - Un estudio de la Universidad Autónoma de San Luis Potosí con 178 habitantes de El Salto y Juanacatlán encontró plomo, aluminio y níquel en todas las personas analizadas, mercurio en el 59% de los niños de los dos municipios y cadmio en el 47% de los niños de El Salto, según lo presentado a la comunidad (Milenio).
- **Now:**
  - Un estudio de la Universidad Autónoma de San Luis Potosí con 178 habitantes de El Salto y Juanacatlán encontró plomo, aluminio y níquel en la sangre y la orina de todas las personas analizadas, mercurio en el 59% de los niños de los dos municipios y cadmio en el 47% de los niños de El Salto, según los resultados que presentó el colectivo Un Salto de Vida (Milenio).
- **Source:** [Milenio, 18 Nov 2025](https://www.milenio.com/comunidad/contaminacion-rio-santiago-intoxica-habitantes-salto). Opened 31 Dec 2026, 13:05:50 UTC: the live page answers 403 from this machine; read in the project's archived copy of the page.
  - Exact words: «La investigación, realizada por la Universidad Autónoma de San Luis Potosí a 178 habitantes, demostró que el 100% de las personas analizadas tienen presencia de metales pesados como plomo, aluminio y níquel en su sangre y orina.»
  - Exact words: «Los resultados, que evidencian una crisis de salud pública, fueron presentados por el colectivo Un Salto de Vida.»
  - Exact words: «Cadmio en 47% de niños y 59% de adultos de El Salto»
  - Exact words: «Mercurio en 59% de niños de El Salto y Juanacatlán»

### C22. Health: the 461 children

- **Page and line:** `web/contamina.html`, l. 274 (before: l. 236 of 9b45c42)
- **Before:**
  - En 2023, el Gobierno de Jalisco detectó a 461 niños de El Salto, Juanacatlán y Poncitlán con señales de inflamación renal, según datos de la Coordinación de Desarrollo Social obtenidos por transparencia (El Informador).
  - Las causas se siguen estudiando.
- **Now:**
  - Entre enero y septiembre de 2023, el Gobierno de Jalisco detectó a 461 niños de El Salto, Juanacatlán y Poncitlán con señales de inflamación renal, alrededor del 4% de 12 mil 087 pruebas, según datos de la Coordinación de Desarrollo Social obtenidos por transparencia.
  - La propia Coordinación aclara que ese resultado «no hace diagnóstico de enfermedad renal» (El Informador).
  - La nota no menciona el río.
- **Source:** [El Informador, «14 de noviembre de 2023 - 03:26 hs»](https://www.informador.mx/jalisco/Salud-Detectan-que-461-ninos-tienen-inflamacion-renal-20231114-0026.html). Opened 31 Dec 2026, 12:58:54 UTC: live page, saved and read.
  - Exact words: «el cual arrojó que 461 niños de El Salto, Juanacatlán y Poncitlán resultaron con albuminuria por encima de los 300 mg/dl que significa una detección inicial positiva o inflamación renal.»
  - Exact words: «Es importante señalar que dicho resultado no hace diagnóstico de enfermedad renal»
  - Exact words: «Entre el 1 de enero y el 30 de septiembre de 2023, la Coordinación realizó 12 mil 087 detecciones de albuminuria a menores, lo que significa que alrededor de 4% salió con niveles elevados en la proteína.»
- **Figures:** Sum:

  ```text
  461 ÷ 12,087 = 3.8 %
  ```

- **Note:** «Las causas se siguen estudiando» came out: the story does not say it. Whole article read twice: it never mentions the river, and the page now says so.

### C23. The section's heading

- **Page and line:** `web/contamina.html`, l. 279 (before: l. 241 of 9b45c42)
- **Before:**
  - Lo que ya reconocieron las autoridades
- **Now:**
  - Advertencias y recomendaciones desde 2009
- **Note:** Our heading. The old one said the authorities acknowledged it; Conagua did not accept Recommendation 12/2010 and the state's executive accepted 43 of the 100 points of 1/2009 (next two rows).

### C24. 2009: 43 of 100 points

- **Page and line:** `web/contamina.html`, l. 281 (new)
- **Before:** nothing
- **Now:**
  - El Ejecutivo del estado aceptó 43 de los 100 puntos que le propuso y no aceptó 57; en abril de 2022 reportaba avances en 37 (CNDH, Recomendación 134/2022).
- **Source:** [CNDH, Recomendación 134/2022, 30 June 2022 (PDF, 204 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2022-07/REC_2022_134.pdf#page=27), PDF p. 27. Opened 31 Dec 2026, 12:31:06 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «se advierte un deficiente cumplimiento a más de 13 años de su emisión y aceptación, total o parcial.»
  - Exact words: «Tabla. Estado actual de cumplimiento de la Macro Recomendación 1/2009 de la CEDHJ (Búsqueda al 12/04/2022;»
- **Note:** Read on the page image of PDF page 27. Row «Ejecutivo» of the table: Propuestos 100, Aceptados 43, No aceptados 57, Avances reportados 37.

### C25. 2010: Conagua did not accept it

- **Page and line:** `web/contamina.html`, l. 282 (new)
- **Before:** nothing
- **Now:**
  - La Conagua no aceptó la recomendación (CNDH, Carta de Novedades 226).
- **Source:** [CNDH, Carta de Novedades 226 (PDF)](https://www.cndh.org.mx/sites/default/files/documentos/2019-03/carta226.pdf#page=4), PDF p. 4. Opened 31 Dec 2026, 12:31:05 UTC: live PDF, saved; page image read too.
  - Exact words: «En dos ocasiones anteriores la Comisión Nacional del Agua tampoco aceptó las recomendaciones 54/2011 que se refiere a la contaminación del Río Usumacinta, y la 12/2010, relativa a la descarga de residuos químicos al Río Santiago en Jalisco que provocó la muerte de un menor.»

### C26. 2020: the IACHR's precautionary measures

- **Page and line:** `web/contamina.html`, l. 283 (before: l. 245 of 9b45c42)
- **Before:**
  - 2020: la Comisión Interamericana de Derechos Humanos dictó medidas cautelares para habitantes de El Salto, Juanacatlán y Poncitlán (CIDH).
- **Now:**
  - 2020: la Comisión Interamericana de Derechos Humanos dictó el 5 de febrero medidas cautelares para quienes viven a 5 kilómetros o menos del Santiago en Juanacatlán y El Salto, y para la gente de San Pedro Itzicán, Agua Caliente, Chalpicote y Mezcala, en Poncitlán (CIDH, CNDH, Recomendación 134/2022).
- **Source:** [CNDH, Recomendación 134/2022, 30 June 2022 (PDF, 204 pages)](https://www.cndh.org.mx/sites/default/files/documentos/2022-07/REC_2022_134.pdf#page=24), PDF p. 24. Opened 31 Dec 2026, 12:31:06 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «El 5 de febrero de 2020, la CIDH dirigió medida cautelar no. 708-19, mediante resolución 07/2020, a favor de pobladores de las zonas aledañas al río Santiago, en particular, de aquellas incluidas en un radio de 5 kilómetros de dicho cuerpo de agua en los municipios de Juanacatlán y El Salto, así como de los pobladores de las localidades de San Pedro Itzicán, Agua Caliente, Chalpicote y Mezcala en el municipio de Poncitlán»
- **Note:** Not checked in the IACHR's own document: oas.org answers 403 to this machine. The sentence follows the CNDH's account of the resolution, and the page links both.

### C27. 2022: CNDH and Conacyt

- **Page and line:** `web/contamina.html`, l. 284 (before: l. 246 of 9b45c42)
- **Before:**
  - 2022: la CNDH concluyó que se violaron los derechos a un medio ambiente sano, al agua, a la salud y el interés superior de la niñez (CNDH), y El Salto aparece entre las Regiones de Emergencia Sanitaria y Ambiental del Conahcyt (Conahcyt).
- **Now:**
  - 2022: la CNDH concluyó que se violaron los derechos a un medio ambiente sano, al agua, a la salud y el interés superior de la niñez (CNDH), y una publicación del Conacyt nombró a El Salto entre cuatro «Regiones de Emergencia Sanitaria y Ambiental» (Conacyt, noviembre de 2022).
- **Source:** [Conacyt, Reseña, «Noviembre de 2022» (PDF, 62 pages)](https://repositorio-toxicologia.conahcyt.mx/jspui/bitstream/1000/64/2/Resena%20Macroexpediente%202022-3.pdf#page=6), PDF p. 6. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «Regiones de Emergencia Sanitaria y Ambiental (RESA)»
  - Exact words: «localizadas en: 1) El Salto, Jalisco; 2) Cuenca de la Independencia, Guanajuato; 3) Norte del Estado de México-Sur del Valle del Mezquital, Hidalgo y 4)»
- **Source:** [Conacyt, Reseña, «Noviembre de 2022» (PDF, 62 pages)](https://repositorio-toxicologia.conahcyt.mx/jspui/bitstream/1000/64/2/Resena%20Macroexpediente%202022-3.pdf#page=1), PDF p. 1. Opened 31 Dec 2026, 12:24:41 UTC: live PDF, saved; text read at the page cited.
  - Exact words: «Noviembre de 2022»
- **Note:** «Conacyt» and not «Conahcyt»: the publication is of November 2022 and calls itself Conacyt. The CNDH half of the sentence did not change.

## /folleto · `web/folleto.html`

### F1. The table's title

- **Page and line:** `web/folleto.html`, l. 240 (before: l. 239 of 9b45c42)
- **Before:**
  - Las empresas que más contaminan con metales y cianuro, junto al río Santiago
- **Now:**
  - Metales y cianuro que las empresas reportaron al agua
- **Note:** A title that does not rank: the register is what each company reports about itself.

### F2. What the table covers

- **Page and line:** `web/folleto.html`, l. 241 (before: l. 240 of 9b45c42)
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

- **Page and line:** `web/folleto.html`, l. 243, 246, 247, 248, 249, 250 (before: l. 242, 244, 245, 246, 247, 248, 249 of 9b45c42)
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

- **Page and line:** `web/folleto.html`, l. 254 (before: l. 252 of 9b45c42)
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

## The paper leaflet · `experiments/folleto/folleto.html`

### P1. Title and subtitle

- **Page and line:** `experiments/folleto/folleto.html`, l. 309, 311 (before: l. 309, 311 of 9b45c42)
- **Before:**
  - Las empresas que más contaminan con metales y cianuro, junto al río Santiago
  - kg de metales y cianuro que ellas mismas reportaron al agua, 2004–2024⁠8
- **Now:**
  - Metales y cianuro que las empresas reportaron al agua
  - kg junto al río Santiago, 2004–2024, sin las cifras en revisión⁠8
- **Note:** Same title as the page.

### P2. The bars and their description for screen readers

- **Page and line:** `experiments/folleto/folleto.html`, l. 310, 316, 317 (before: l. 310, 312, 313, 314 of 9b45c42)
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
  - En revisión, aparte: Nestlé, 18,555 kg (2021 a 2023); Zoltek, 16,483 (2013); Casa Cuervo, 9,531 (2013).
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

- **Page and line:** `experiments/folleto/folleto.html`, l. 290 (before: l. 290 of 9b45c42)
- **Before:**
  - Revisado el 28 de noviembre de 2026 · aguagdl.com
- **Now:**
  - Revisado el 28 de noviembre de 2026; la gráfica de metales y cianuro, el 31 de diciembre · aguagdl.com
- **Note:** Only the chart was checked again on 31 December.

## /contamina-nestle · `web/contamina-nestle.html`

### N1. Neither page adds the figures under review

- **Page and line:** `web/contamina-nestle.html`, l. 251 (before: l. 251 of 9b45c42)
- **Before:**
  - La página del folleto sí las suma en su tabla de empresas, con este mismo aviso.
- **Now:**
  - Tampoco las suman ¿Quién contamina el agua? ni la página del folleto.
- **Note:** It follows from the two tables above.

### N2. Nestlé's 283.20 kg

- **Page and line:** `web/contamina-nestle.html`, l. 252 (before: l. 252 of 9b45c42)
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

- **Page and line:** `web/index.html`, l. 333, 344, 441 (before: l. 333, 344, 441 of 9b45c42)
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

## /correcciones · `web/correcciones.html`

### K1. Entry on the table

- **Page and line:** `web/correcciones.html`, l. 3 (new)
- **Before:** nothing
- **Now:**
  - En /contamina rehicimos la tabla de empresas con el RETC verificado de la Semarnat, de 2004 a 2024.
  - La anterior decía dar los kilos del periodo que cada empresa reportó, pero los de Casa Cuervo, Grupo Celanese, ZF y Nestlé eran de menos años; decía reunir a las 21 empresas con más kilos, pero le faltaban Grivatec, Mexichem Soluciones Integrales y Onity Industrial; ponía una raya a Cromadora Hermanos Pulido y a Maquiladora de Oleaginosas, que reportaron 21.00 y 8.70 kg, y sumaba cifras que pueden ser errores de captura o de unidades.
  - Esas cifras, 45,607.77 de los 57,822.94 kg reportados, ahora van aparte, en revisión: Zoltek pasa de 16,536.85 a 53.75 kg y Casa Cuervo, de 9,900.09 a 901.72.
  - Contamos otra vez los nombres de los dos registros: son 56 empresas y puntos de descarga, no 39, también en la portada. /contamina-nestle explica la nueva cifra de Nestlé, 283.20 kg; antes, 82.60.
- **Figures:** `python3 experiments/contamina-nestle/empresas.py`, lines of its output:

  ```text
  40 companies in the RETC + 28 names in the REUDAC − 12 in both = 56
  en revisión: 45,607.77 of 57,822.94 kg (78.9%); left: 12,215.17
  ```

- **Figures:** The old table against the register: see «The old table» below.

### K2. Entry on the leaflet

- **Page and line:** `web/correcciones.html`, l. 3 (new)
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


### K3. Entry on Las Pintas

- **Page and line:** `web/correcciones.html`, l. 3 (new)
- **Before:** nothing
- **Now:**
  - En /contamina corregimos lo de Las Pintas.
  - El sistema antiguo volvió a usarse en parte en noviembre.
  - Las 150 descargas irregulares las informó el director de la Comisión Estatal del Agua, y un día después el de la Conagua, no «las autoridades» en general.
  - Quitamos «Ninguna empresa ha sido señalada oficialmente por Las Pintas»: el 9 de septiembre, El Informador publicó que Tlaquepaque clausuró una concretera por derramar desechos hacia el Arroyo Seco.
  - Y Poncitlán no está río abajo de El Salto: ahí está la presa de donde sale el agua del sistema antiguo.
- **Note:** Sources: the rows of /contamina on Las Pintas, on the irregular discharges and on the concrete firm.

### K4. Entry on the REUDAC, CIATEJ and the recommendations

- **Page and line:** `web/correcciones.html`, l. 3 (new)
- **Before:** nothing
- **Now:**
  - En /contamina quitamos que el Gobierno de Jalisco muestreó las descargas del REUDAC en 2019 y que ya había entregado la lista al Gobierno federal: el documento no da la fecha del muestreo, y El Informador solo publicó que los hallazgos se reportarían esa semana.
  - El diagnóstico del CIATEJ usó 25 sitios en total, no 25 afluentes más el río.
  - La sección «Lo que ya reconocieron las autoridades» cambió de nombre: la Conagua no aceptó la Recomendación 12/2010, y el Ejecutivo del estado aceptó 43 de los 100 puntos de la 1/2009.
- **Note:** Sources: the rows of /contamina on the REUDAC, on CIATEJ and on the 2009 and 2010 recommendations.

### K5. Entry on health

- **Page and line:** `web/correcciones.html`, l. 3 (new)
- **Before:** nothing
- **Now:**
  - En la parte de salud de /contamina, el estudio de la UdeG comparó la sangre de los habitantes con células no expuestas, no con un grupo de personas, y los resultados de la Universidad Autónoma de San Luis Potosí los presentó el colectivo Un Salto de Vida.
  - Quitamos «Las causas se siguen estudiando», que la nota sobre los riñones de los niños no dice.
- **Note:** Sources: the three health rows of /contamina.

### K6. The date of the five entries

- **Page and line:** `web/correcciones.html`, l. 3 (new)
- **Before:** nothing
- **Now:**
  - 31 de diciembre de 2026.
- **Note:** The day the corrections were published, in Guadalajara.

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

## Not checked, or not opened from here

- The IACHR's resolution 7/2020 (MC-708-19), linked on /contamina: `https://www.oas.org/es/cidh/decisiones/pdf/2020/7-20MC708-19-ME.docx` answers 403 to this machine. Not checked in the original; the sentence follows the CNDH's Recommendation 134/2022, p. 24.
- The paper in *Toxics* on the publisher's own page (`https://www.mdpi.com/2305-6304/13/10/887`, where the DOI leads): 403. Its full text was read in Europe PMC.
- Milenio's story on its live page: 403. Read in the project's archived copy of the page.
- Why the figures under review are so high: not known. That they may be typing or unit slips is our inference, and the pages say so; SEMARNAT was asked for the two largest reports.
- Sentences of /contamina that this task did not change were not reread one by one.
