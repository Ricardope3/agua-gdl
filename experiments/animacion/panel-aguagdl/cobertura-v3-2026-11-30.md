# Coverage: panel video, script v3 (30 Nov 2026)

The ledger for `guion-v3.html` (sha256 `1d610d46…`, approved by Ricardo on 30 Nov 2026): 30 scenes, 4:40, as rendered from `film.html`. It follows `cobertura-2026-11-29.md`, which covers v1.
- A line whose words are the same as in v1 points to its v1 row.
- Every other line has its own row here: the 17 beats whose text changed, m01–m07, and the captions and labels the film shows besides the texto.
- Nothing here is committed or published.

Columns:
- **Line:** the line on screen.
- **Takeaway:** what a viewer takes away after one muted watch.
- **Source and pin:** the source and its pin.
- **Read:** how and when the writer read it.
- **Result:** the result, filled in after the independent read. «Writer» marks the writer's own check; «verificador» marks the independent read.

## Ledger

| # | Line | Takeaway | Source and pin | Read | Result |
|---|---|---|---|---|---|
| b01 | Agua GDL · aguagdl.com | The project and its site | `web/logo.svg` | v1 row | ok (v1) |
| b02 | Ricardo Espinoza | The speaker | Ricardo's own note, 30 Nov | Chat | ok |
| b02 | Ingeniero de software, 6 años de experiencia | His profession | Ricardo's note, 30 Nov | Chat | Ricardo's own data, not checked |
| b02 | He trabajado en Oracle y Microsoft (with both logos) | He worked at both companies; not a sponsorship | Ricardo's note and logo files, 30 Nov | Chat | Ricardo's own data, not checked. The logos may read as sponsorship (flagged once on p-logos; he sent the files) |
| b02 | vecino de Guadalajara | He lives in Guadalajara | `web/quien-somos.html` («vecino de Guadalajara») | v1 row | ok (v1) |
| b04 | 15 oct: empieza la rotación | The start date | SIAPA press release, 15 Oct (`research/transparency/public-sources/2026-10-15-siapa-rotacion.html`): «iniciará el jueves 15 de octubre» | v1 row | ok (v1) |
| b04 | 627 colonias · 40 % de los hogares · según el SIAPA | Both figures are SIAPA's | 627: Siker 19 Oct and SIAPA communiqué 25 Nov (`web/promesas.html:535`); 40 %: 26 Nov capture `2026-11-26-siapa-rotacion.txt:33–35` | v1 rows | pending |
| b04 | Photo credits (Oblatos, N+; San Marcos, El Occidental; El Retiro, UnoTV) | Where the photos come from | `web/fotos.json` entries | Writer, build | pending |
| b05 | «de ~~2 a 3~~ 3 a 4 racionamientos por semana» | The page raised the number of cuts | 2 Nov raw capture (`research/transparency/verification-2026-11-03/captures/01-capture-register/rotacion-home.html`); 26 Nov capture `2026-11-26-siapa-rotacion.txt:40–46` | v1 rows | pending |
| b05 | «No serán cortes totales.» | SIAPA's promise, not ours | Same two captures | v1 row | pending |
| b05 | La página de la rotación, 2 y 26 nov | The dates of both readings | Same; the v1 verificador put the first at 2 Nov in Guadalajara (response `date` 3 Nov 02:45 GMT) | v1 row | pending |
| b06 | 94 colonias sin agua o con caudal mínimo a los cuatro días, reconoció la CEA · Según Siker, 19 oct | The CEA admitted 94; Siker reports it | Siker, 19 Oct: «94 colonias enfrentan falta de suministro o caudal mínimo» | v1 row; re-read 29 Nov | pending |
| b06 | Grid caption «cada cuadro es una de las 627 colonias de la rotación»; 94 of 627 in orange | 94 is 15 % of the rotation's colonias | Siker: «…el 15 por ciento de las 627 colonias»; «las 627 colonias que integran el programa de rotación del Siapa» | Writer, 29 Nov | pending |
| b09 | Ciudad Granja, Zapopan · «15 días sin agua en Ciudad Granja, Zapopan…» Somos El Medio, 22 oct | A news outlet reported 15 days | YouTube gkaYmZ5Dppw title; `publishDate` 22 Oct | v1 row | pending |
| b09 | Sin agua desde el 8 de octubre, antes de la rotación, según Mural. | Mural's claim; it began before the rotation | `web/publicaciones.json` (Mural ar3300275; the page answered 403) | v1 row | pending |
| b09 | Calendar labels: zona 6 cuts on 16 and 19 Oct; «corte de la zona 6 en el calendario», «sin agua, según Mural» | When the calendar cut the zone | `api/data/colonias.json` (Ciudad Granja → zona 6); `api/data/rotation.json` | Writer, build | pending |
| b07 | 1 · Avisos · 13 de octubre | The bot began on 13 Oct | git: first commit 13 Oct 2026 | v1 row | ok (v1) |
| b07 | Time ruler «13 oct», «1 nov», «3 dic» | A timeline | Dates only | – | ok |
| b08 | Un bot de Telegram que avisa la noche antes del corte de tu zona. | What the bot does | `api/internal/bot/messages.go` msgTelegramReminder | v1 row | pending (WhatsApp line removed in v2) |
| b11 | Un aviso de corte no le sirve a quien ya no tiene agua. | Ricardo's opinion | – | – | Opinion, not a claim |
| b13 | 2 · Quejas · 20 de octubre | The search began on 20 Oct | commit 5a910ab9 | Writer, v2 | pending |
| b16 | Empezamos a buscar quejas en Facebook. | Where the search began | commit 5a910ab9: `web/publicaciones.json` starts with 106 posts dated 12–20 Oct | Writer, v2 | pending: are those first 106 from Facebook? |
| b17 | 2,113 comentarios de vecinos · en 282 publicaciones · 826 bajo publicaciones del propio SIAPA | Counts from our collection | `web/publicaciones.json` at e905f4d0 | Writer, by script (v3) | pending |
| b17 | Bars: SIAPA Guadalajara 826, El Informador 395, Jalisco ZMG 190, Revista Jalisco 136, Tonalá de Hoy 109 | The accounts with most comments | Same | Writer, by script | pending |
| b17 | 1,851 en Facebook, 174 en X y 88 en TikTok · es donde buscamos, no una muestra | Split by network; not representative | Same, field `red`; the 88 «web» are all tiktok.com | Writer, by script (v3) | pending |
| b18 | Four quoted comments with their dates (19, 20, 22 Oct; 7 Nov) | Neighbours wrote these | `web/publicaciones.json`, as written, all under SIAPA Guadalajara posts | v1 rows | pending |
| b18 | Comentarios bajo publicaciones del SIAPA; los días son los que cada quien escribió. | The day counts are their words | Same | Writer | pending |
| b20 | 2,562 notas, publicaciones y comentarios · 420 colonias · 252 con al menos un reporte de una semana o más sin agua | Counts from our collection | `web/publicaciones.json` (28 Nov); same calculation as `web/index.html:456–476` | v1 row (p-cp) | pending |
| b20 | La recolección va por rachas: no es una muestra de la ciudad. · ramp «1–2 días», «3–6», «7–13», «14 o más», «sin días» | Not representative; colour = days | Same cuts as /reportes | Writer | pending |
| b21 | /fotos: 244 fotos y videos de 66 medios, grupos y vecinos | Size of /fotos | `web/fotos.html` | v1 row | pending: still 244 and 66? |
| b22 | 3 · Transparencia · 16 de octubre: la primera solicitud | First PNT request on 16 Oct | «Mis solicitudes» export, 27 Nov | v1 row | pending |
| b24 | 173 solicitudes a 36 instituciones · 49 al SIAPA · 73 terminadas · 100 en proceso · al 27 nov | Counts | «Mis solicitudes» export, 27 Nov | v1 rows | pending |
| b24 | pipas, cisternas, reportes, análisis del agua, oficios | What was asked | Same export, request texts | Writer | pending |
| b25 | Zapopan prometió 45 pipas y 100 cisternas 19 oct | The promise | `web/nocuadra.html:116–129`; `web/zapopan.html` | v1 row | pending |
| b25 | Entregó 34 pipas el día con más · 49 cisternas en su lista · oficios del 6 y 12 nov · las 34, lectura nuestra de su gráfica | What the documents show | Oficio 011300/2026/0150 (graph); oficio 11000000/CER.CIU/2026/0876 (list); `web/datos/zapopan-pipas-por-dia.csv` | v1 row; CSV by build | pending |
| b25 | Que 51 no estén en la lista no prueba que no existan. | Caveat | – | – | ok: a caveat, no claim |
| b25 | Después lo llamó una meta por «materializar». | Zapopan's later word | `web/nocuadra.html` / `web/zapopan.html` | v1 row | pending |
| b25 | Chart titles «pipas por día · lectura nuestra», «cisternas»; dashed line at 45; 100 squares, 49 filled | Same | Same | Writer, build | pending |
| b26 | 9,828 reportes por falta de agua en Zapopan · 15 de octubre – 4 de noviembre · Lista del propio municipio | Zapopan's own list | `web/datos/zapopan-reportes.csv`; oficio 02050000/2026/7942 (17 Nov), request 140292426004981 | Writer, by script (v2) | pending |
| b26 | el mapa muestra los 5,986 de colonias que están en el mapa del SIAPA; 1,936 no dicen colonia; counter «reportes en el mapa» to 5,986; «fecha en la lista» | What the map can and can't show | `zapopan-reportes.json` field `en_mapa` | Writer, by script (v3) | pending |
| b26 | Top five labels: Lomas de la Primavera 533, Ciudad Granja 472, Santa Ana Tepetitlán 374, Guadalupe Inn 362, Chapalita Inn 258 | The colonias with most reports | Same CSV | Writer, by script | pending |
| m01 | ¿Por qué la rotación? «se decidió suspender el uso del agua que llega de la presa Las Pintas y el sistema antiguo de Chapala, la fuente del agua de mala calidad» | SIAPA's own reason | 26 Nov capture `research/transparency/public-sources/2026-11-26-siapa-rotacion.txt:12–18` | Writer, v3, from the text capture | pending: quote exact? |
| m01 | La página de la rotación, 26 nov · la rotación es solo para los hogares que surte la Planta 1, en Miravalle | Scope of the rotation | Same capture `:28–35` («únicamente a los hogares suministrados por la Planta Potabilizadora No. 1»); «Miravalle»: DG-135/2026 Gráfico 1 (`tlaj-grafica-5.png`) | Writer, v3 | pending |
| m02 | Lo que nos entregó Tlajomulco: el oficio del SIAPA con 74 meses de amoniaco en el agua que llega a la planta | SIAPA's data, delivered by Tlajomulco | DG-135/2026 Gráfico 1 p. 5; request 140290426001765, delivered 24 Nov; `web/datos/siapa-dg-135-2026-amoniacal.csv` (74 rows) | Writer, 30 Nov; build counts 74 | pending |
| m02 | Nitrógeno amoniacal en agua cruda, promedio mensual, enero 2020 – febrero 2026 · límite que cita el SIAPA: 0.5 mg/L · valores: lectura nuestra de su gráfica, ±0.05 | Raw water, our reading of their chart | Same; `web/tlajomulco.html` | Writer, 30 Nov | pending |
| m03 | Hasta 2022: nunca más de 0.27 | Low before 2023 | CSV: max 2020–2022 = 0.27 (Sep 2022) | build.py asserts | ok (writer, build) |
| m03 | Desde julio de 2023: arriba del límite en al menos 22 de 32 meses | Mostly above the limit since mid-2023 | CSV with ±0.05 margin (24 without); `web/tlajomulco.html` | build.py asserts | ok (writer, build); /tlajomulco's chart marks 23 by its own rule |
| m03 | Enero de 2026: 3.62 mg/L, más de siete veces el límite | Peak | CSV; 3.62/0.5 = 7.24; the oficio says «más de 3.50 mg/l» | build.py asserts | ok (writer, build) |
| m04 | El SIAPA lo explica en el mismo oficio: «rebasa la capacidad operativa de la planta potabilizadora» «no fue diseñada para tratar agua con estas características de calidad» (+ «data de 1956» in the crop) | SIAPA's own explanation | DG-135/2026 annex, crops `tlaj-planta-4.png`, `-5.png` | Writer, against the crop images (v3) | pending |
| m05 | SIAPA: 10 descargas de aguas residuales al canal Las Pintas, en Tlajomulco | SIAPA's claim | DG-135/2026 (plan and photos; 7 with coordinates) | Writer, v2 | pending |
| m05 | Tlajomulco: «cinco actualmente no existen»; «no existen descargas de aguas residuales al canal» | Tlajomulco's denial; the film takes no side | Boletín 10 Mar; oficio DAPIH/0331-01/2026; `web/tlajomulco.html` | Writer, v2 | pending: are the two quotes from one document or two? |
| m05 | Map: 7 numbered points and photos from the annex | Where SIAPA put them | DG-135/2026 coordinates | Writer, build | pending |
| m06 | La SGIA le dijo a la CEDHJ que, según la COPRISJAL, «el agua que salía de las plantas de tratamiento cumplía con todas las condiciones de calidad» · Así lo resume la Recomendación 10/2026, p. 43 | The CEDHJ's summary of a SGIA oficio | CEDHJ Recomendación 10/2026, p. 43 (OFC.SGIA/0086/2026); `web/tlajomulco.html` | Writer, from /tlajomulco | pending |
| m06 | En el texto de sus 191 páginas no aparece la palabra amoniaco. | The recommendation never mentions ammonia | Text search of the PDF, 29 Nov (image-only pages not covered) | Text search | pending: not re-checked against the PDF |
| m07 | Pedimos al SIAPA los reportes de laboratorio del agua cruda y la tratada de la Planta 1, de julio a octubre de 2026. Su área de operación respondió: «no se cuenta con documentales o archivos que contengan la información…» | SIAPA's operations area says it holds no such reports | Request 140279226001178; UT/2475/2026 (13 Nov), crop `tlaj-sin-registros-5.png`; `web/tlajomulco.html` | Writer, v3 | pending |
| m07 | Nos remitió a una página con análisis «realizados en las fuentes de abastecimiento», según su oficio. | Its referral, in its words | Same oficio | Writer, v3 | pending |
| b27 | El mismo oficio, dos respuestas · Tlajomulco nos entregó el DG-135/2026 con sus anexos el 24 de noviembre. | Tlajomulco delivered it | `web/tlajomulco.html#reserva`; request 140290426001765 | Writer, v3 | pending |
| b27 | El SIAPA lo reservó el 26: dice que está vinculado con una carpeta de investigación de la FGR. · Ese día presentamos un recurso de revisión. | SIAPA reserved it, on its stated grounds; we appealed | UT/2628/2026, request 140279226001270, 26 Nov; register C-64 | v1 row; v3 wording | pending: appeal filed the same day? |
| b27 | Card labels «Tlajomulco · 24 nov», «SIAPA · 26 nov», stamp «entregado» | Same | Same | Writer | pending |
| b28 | Lo que llega, lo publicamos en aguagdl.com y en Instagram. | Where we publish | `experiments/carrusel/PUBLICADOS.md` | v1 row | pending |
| b29 | Cada dato lleva su fuente, con enlace y fecha. | Our method | `web/quien-somos.html` | v1 row | pending |
| b29 | 12 correcciones publicadas. | Count | `web/correcciones.html` | v1 row | pending: still 12? |
| b29 | Instagram capture, «instagram.com/aguagdl.com.mx · 30 nov»; it shows «4 posts · 39 followers · 51 following» | Our profile | Ricardo's screenshot, 30 Nov | Screenshot | ok |
| b30 | aguagdl.com · Telegram: @AvisoAguaGDLbot · Instagram: @aguagdl.com.mx | Contacts | `web/index.html` (t.me/AvisoAguaGDLbot); Ricardo's note | v1 row | ok (v1) |
