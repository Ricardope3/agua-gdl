# Coverage: panel video, script v1 (29 Nov 2026)

The depth pass for `guion.html` v1: 30 scenes, 5:15, 1920×1080, text only, Ricardo speaks over it at the panel of 3 Dec 2026. Read on 29 Nov 2026 unless a row says otherwise. Nothing here is committed or published.

## Status of the depth pass

1. **Unasked moves.** Implied claims, register coverage, a steelman per body, right-of-reply drafts and a lawyer's read: below.
2. **Rawest material.** Each quote was compared with the rawest copy we hold, with these limits:
   - Ciudad Granja's outlets: Somos El Medio's title and date were read on its YouTube watch page (`publishDate` 22 Oct 20:46 Pacific, 21:46 in Guadalajara), Meganoticias's headline and date on its saved capture (`web/fuentes/0c5d847257db-t.jpg`, «Fecha: 21-10-2026»). Mural's and Meganoticias's article pages answered 403, so those words rest on `web/publicaciones.json`. The four comments were re-read in the JSON; the Facebook threads were not re-opened.
   - «de 2 a 3»: the raw capture `research/transparency/verification-2026-11-03/captures/01-capture-register/rotacion-home.html` holds it, with «No serán cortes totales.» (response `date` 3 Nov 02:45 GMT, 2 Nov in Guadalajara; `last-modified` 21 Oct). The 15 Oct file is SIAPA's press release, not the page (`public-sources/README.md:9`).
   - The Zapopan oficios and SIAPA's UT/2628/2026 were read on their page images on 24–26 Nov (`/nocuadra`, `/tlajomulco`, register C-49 and C-64). They were not re-opened on 29 Nov.
   - SIAPA's 8.5 %: the landing's link no longer opens the article, so it is not used.
3. **Methods.**
   - The ledger below has one row per line on screen.
   - Every figure was re-counted by script from its raw file: the PNT export, `publicaciones.json`, the API snapshot, `zapopan-reportes.json`, `colonias.json`, `rotation.json`, `/fotos` and `/correcciones`.
   - `pipelines/copy_rules.known_errors` was run on every line of the page: 0 hits.
   - `refs.py check` was not run.
4. **Outside proof.**
   - Verificador: ran on 29 Nov; it did not write the script. Each finding was re-checked on the raw files before it was applied: 2 wrong (b17's «41 cuentas» counted labels, not accounts; b05's date is 4 Nov, not 3), 4 misleading (b06's residues, b20's «publicaciones», b10's cut quote, b18's back-count shown as fact), 5 nits (b09's day order and attribution, b04's pin and «40 %», b05's raw capture, b24's 91, b25's reading of a chart). All applied; the rows below say «fixed after the verificador».
   - Muted watch by someone outside the project: needs Ricardo.
   - Right of reply: drafts only, not sent.
   - Arithmetic: reproduced (list at the end).
5. **Approval.** Ricardo approved the script in chat on 29 Nov 2026 without notes («approved, do the animation»): v1, sha256 `65b16b304f434a68bd83864fbf0d0cf7fc7d34bacae97e430d1f8f73ed528e6b`. Read as: every line stays as written and no suggestion adds anything the script doesn't have (no presenter page, no profession, no 728 records, no 2 Dec line). Still open: b30's Instagram handle (p-instagram). The p-replica questions are unsent. The build brief is `PROMPT.md` beside this file; the API snapshot behind b15 is `datos/api-v1-reportes-2026-11-29.json`.

## Ledger

Columns: the line on screen; what a viewer takes away after one muted watch; the source and its pin; how it was read; the result.

| # | Line | Takeaway | Source and pin | Read | Result |
|---|---|---|---|---|---|
| b01 | Agua GDL · aguagdl.com | The project and its site | `web/logo.svg` | File | ok |
| b02 | Ricardo Espinoza · vecino de Guadalajara | The speaker lives in Guadalajara | `web/quien-somos.html`: «Agua GDL lo hace una sola persona: Ricardo Espinoza (…), vecino de Guadalajara.» | Page text | ok |
| b03 | Una sola persona. Sin partido, sin gobierno, sin patrocinios. | Independent and unfunded | `quien-somos`: «No hay equipo, oficina ni organización detrás»; «no pertenece al SIAPA, a ningún gobierno ni a ningún partido»; «no recibe donativos, patrocinios ni dinero de partidos o gobiernos, y no tiene anuncios» | Page text | ok: a summary of the three |
| b04 | 15 de octubre de 2026: empieza la rotación del agua | The start date | SIAPA's press release, 15 Oct (siapa.gob.mx/prensa/…; `public-sources/2026-10-15-siapa-rotacion.html`): «iniciará el jueves 15 de octubre» | Capture | ok. Pin fixed after the verificador: it is the press release, not the rotation page |
| b04 | 627 colonias | 627 colonias are in the rotation | Siker, 19 Oct: «las 627 colonias que integran el programa de rotación del Siapa»; SIAPA communiqué, 25 Nov (`web/promesas.html:535`): «627 de ellas abastecidas desde la planta 1 de Miravalle y que actualmente forman parte de la rotación» | Siker read live; page line | ok |
| b04 | los hogares de la Planta 1: el 40 % de los hogares de la ciudad | 40 % of homes | 26 Nov capture (`2026-11-26-siapa-rotacion.txt:33–35`): «únicamente a los hogares suministrados por la Planta Potabilizadora No. 1, que representan el 40% de los hogares de la ciudad» | Capture | ok: the page's claim, attributed in the caption. Fixed after the verificador: «el 40 % de la ciudad» read as 40 % of the city |
| b04 | hasta marzo de 2027 | It ends in March 2027 | SIAPA's 15 Oct press release: «se mantendrá hasta marzo de 2027»; Siker, 19 Oct: «hasta marzo de 2027». The rotation page no longer says March (live 29 Nov; 26 Nov capture) | Capture, read live | ok as SIAPA's claim. The end is contested (C-45). Proposed: p-3dic |
| b04 | Según el SIAPA, su página de la rotación y Siker | – | – | – | Attribution for the three figures; «el SIAPA» added after the verificador (March comes from its press release) |
| b05 | «Cada zona tendrá de 2 a 3 racionamientos por semana por máximo un día» (2 nov) | The page promised this | Raw capture `research/transparency/verification-2026-11-03/captures/01-capture-register/rotacion-home.html` (`date` 3 Nov 02:45 GMT, 2 Nov in Guadalajara); reading note, 2 Nov (`research/transparency/public-sources/capturas-2026-11-02/press-siapa-c6b155.md:9`); `web/index.html:299` | Capture | ok |
| b05 | «Cada zona tendrá de 3 a 4 racionamientos por semana por máximo un día» (26 nov) | The page changed its promise | 26 Nov capture, `2026-11-26-siapa-rotacion.txt:40–46` | Capture | ok. When it changed, between 2 and 26 Nov: not known |
| b05 | «No serán cortes totales.» | No total cuts were promised | Same capture, :40–46 | Capture | ok |
| b05 | Desde el 4 de noviembre, el calendario marca cuatro días por semana a las zonas 1, 2, 4 y 5. | Why the text changed | `api/data/rotation.json`: `previous` runs `until` 2026-11-03, that day included (`api/internal/rotation/rotation.go:175–177`); register C-10: «from 4 November» (`ajustes.php`, updated 3 Nov 21:26 UTC) | JSON, code | fixed after the verificador: said «3 de noviembre», as `web/index.html:303` still does. SIAPA cut the days again on 15 dic 2026: true of November only |
| b06 | A los cuatro días: 94 colonias sin agua o con caudal mínimo, el 15 % de las 627, reconoció la CEA el 19 de octubre | The CEA admitted 94 | Siker, 19 Oct: «La CEA presentó el primer balance del sistema de rotación de agua: 94 colonias enfrentan falta de suministro o caudal mínimo»; «La Comisión Estatal del Agua (CEA) reconoció este lunes (19.10.26) que las afectaciones alcanzan al 15 por ciento de las 627 colonias…»; 94/627 = 15.0 % | Read live | ok, with Siker's credit at the foot. The same balance appeared with other figures (C-22). Proposed: p-94 |
| b06 | Según Siker, la CEA habló de residuos en las redes y de agua turbia. | What the CEA said about residues | Siker: the director «explicó que la acumulación de residuos en las redes de distribución impide que el agua llegue en condiciones adecuadas a todos los hogares»; «las tuberías todavía contienen sedimentos que provocan turbiedad» | Read live | fixed after the verificador: «La CEA lo atribuyó a residuos en las tuberías» implied it blamed the outages on residues; Siker has it about the water's condition |
| b07 | 1 · Avisos · 13 de octubre | The project began on 13 Oct, with reminders | git 38de2f18, 13 Oct 15:35, «Project 1: WhatsApp rotation reminders service» | git | ok |
| b08 | Un bot que avisa la noche antes del corte de tu zona. | What the bot did | `api/internal/bot/messages.go:390` (msgTelegramReminder); the phone mock shows only its first line, with a sample zone and date | Code | ok |
| b08 | 15 oct: Meta cerró la cuenta de WhatsApp; seguimos en Telegram. | Meta closed the account | `AGENTS.md`: «WhatsApp ran until 15 Oct 2026, when Meta closed the account»; Telegram commits ea82814a and 3dd8505c, 15 Oct | Docs, git | ok. Meta's reason is not stated or known. Ask: p-whatsapp |
| b09 | Ciudad Granja, Zapopan · zona 6 | Its zone | `api/data/colonias.json`: CIUDAD GRANJA, ZAPOPAN, zone 6, not multi | JSON | ok |
| b09 | Calendario: cortes el viernes 16 y el lunes 19 de octubre | Its scheduled cuts | `rotation.json`, `previous` (until 3 Nov): zone 6 on Monday and Friday. Computed: 16 Oct 2026 is a Friday, 19 Oct a Monday | JSON, computed | fixed after the verificador: «lunes y viernes (16 y 19)» put the days in the wrong order |
| b09 | «15 días sin agua en Ciudad Granja, Zapopan; habitantes suman cuatro días de protestas.» (Somos El Medio, 22 oct) | 15 days without water by 22 Oct | `publicaciones.json`, youtube.com/watch?v=gkaYmZ5Dppw; title and `publishDate` (22 Oct in Guadalajara) read on the watch page | Read live | ok as the outlet's title. Its description says «casi dos semanas» |
| b09 | «…carecen de éste desde el pasado 8 de octubre, pese a contar con pozos propios.» (Mural, 22 oct) | Without water since 8 Oct | `publicaciones.json`, mural.com.mx/…/ar3300275 | As collected; the page answers 403 | not checked at source |
| b09 | Acusaron «que no se ha respetado el calendario de tandeos establecido por el (…) SIAPA» (Meganoticias, 21 oct) | Neighbours say the calendar wasn't kept | `publicaciones.json`, meganoticias.mx/…/781415; saved capture `web/fuentes/0c5d847257db-t.jpg` (headline; «Fecha: 21-10-2026») | Capture for date and headline; the article answers 403 | date and headline ok; the quoted words not checked at source. On screen it is the neighbours' accusation |
| b09 | Según Mural, sin agua desde el 8 de octubre, antes de la rotación. | The outage predates the rotation | Mural 22 Oct, in its own voice: «carecen de éste desde el pasado 8 de octubre»; Mural 20 Oct (ar3298796) attributes it: «aseguran, padecen desde el pasado 8 de octubre» | As collected (403) | fixed after the verificador: was «Según los vecinos, en Mural». No causation claimed |
| b10 | «el esquema actual no alcanza para cumplir con 1 día sin agua y 3 con agua» «…dado que la presión no se recupera por completo y el agua no llega a los puntos más altos o más lejanos de los tanques de distribución». Operadores del SIAPA, según Conciencia Pública, 1 nov | SIAPA's operators said the scheme can't keep its rhythm | Raw capture, `research/transparency/verification-2026-11-03/captures/05-audit-only-findings/concienciapublica-20261101-tandeos.txt:101`; `web/noticias.html:600` | Capture | ok: attributed to the outlet. Fixed after the verificador: the quote stopped at «más lejanos», mid-clause |
| b11 | Un aviso de corte no le sirve a quien ya no tiene agua. | Ricardo's view | – | – | Opinion. Ask: p-frase |
| b12 | 18 de octubre: el bot cambia | When | git a1869f69, 18 Oct 21:37 | git | ok |
| b12 | «Vecinos nos contaron que el agua se va desde antes del corte y tarda más en volver.» | Why | `messages.go:379` (AvisosChange) | Code | ok: the bot's own words |
| b12 | Dos días antes: «¿Ahorita tienes agua?» ✅ Sí · 🟡 Poca · ❌ No | The new notice | `messages.go:341–352` (msgNotice), `:223–229` (waterAnswers) | Code | ok |
| b12 | «Si ya se te fue, no te mandamos el aviso de la noche antes.» | The skip | `messages.go:382` | Code | ok |
| b12 | Después de la tanda, a quien no tenía o tenía poca: «¿Ya regresó el agua?» | The follow-up | `messages.go:357–362` (msgFollowUp); `:382` | Code | ok. The reminders are still sent: the production log for 27 Nov reads «tg reminders 7/7, previo 8/8, regreso 4/4». Ask: p-avisos |
| b13 | 2 · Reportes · 18 de octubre | When the map began | git 77c15958, 18 Oct, adds `web/reportes.html` | git | ok |
| b14 | Un mapa para que los vecinos reporten si tienen agua, como aguajalisco.org. | A similar project exists | aguajalisco.org, read 29 Nov: «Un mapa colaborativo donde los vecinos de la ZMG (…) reportan si tienen agua, baja presión o servicio normal…» | Read live | ok. No chronology claimed. Ask: p-aguajalisco |
| b15 | 2,383 reportes en el mapa desde el 18 de octubre | The total | api.aguagdl.com/v1/reportes, 29 Nov 13:30: `historico` 2383 | Snapshot | ok. How the 2,383 spread across colonias: not checked (a week's 150 «sin agua» rows were 137 from one colonia) |
| b15 | En las últimas 24 horas: 3 (29 nov) | Few reports now | Same snapshot: `total` 3 | Snapshot | ok |
| b15 | 4 de noviembre: apagamos la vista en vivo; no alcanzaban los reportes. | Why the view went off | git 3b675edb, 4 Nov: «LIVE flag (off): too few map reports for the live 24-hour view» | git | ok. Ask: p-nadie |
| b16 | Lo que sí había: quejas en Facebook, X y TikTok, bajo las publicaciones del SIAPA y de los medios. | Where the complaints were | `publicaciones.json`: 1,946 Facebook, 271 X, 99 TikTok, 246 other, of 2,562; first commit 5a910ab9, 20 Oct | Script | ok |
| b16 | Agentes de IA las leen una por una y guardan cada una con su enlace. | How we collect | Our method (`barrido-noticias`, `navegador`); `web/reportes.html:1107` | Docs | ok as fact. Meta's terms: not checked. Ask: p-agentes |
| b17 | 2,113 comentarios de vecinos, en 282 publicaciones de gobiernos, medios, páginas, grupos y cuentas personales | The size of the set | `publicaciones.json` (`actualizado` 2026-11-28): 2,113 «comentario», 282 parent posts under 41 `en.quien` labels; «Cuenta personal en TikTok» groups 14 handles and «Cuenta personal en X» 10 | Script | fixed after the verificador: «de 41 cuentas» counted labels, not accounts |
| b17 | 826 bajo publicaciones del propio SIAPA | Most complaints sit under SIAPA's posts | Same, by parent account | Script | ok. Partly where we searched, so the caption says so |
| b17 | Es donde buscamos, no una muestra. | No representativeness | `web/reportes.html:1108` | Page | ok |
| b18 | Four comments: «Colonia Santa Cecilia lleva 15 dias sin agua!» (19 oct); «En mi colonia el tizate y tenemos dos semanas sin agua» (20 oct); «Tenemos 11 días sin una gota de agua en chapalita inn» (22 oct); «MAS DE 30 DIAS SIN AGUA .» / «!!!!CIUDAD GRANJA SIN AGUA !!!!» (7 nov, two lines as written) | Long outages | `publicaciones.json`, as written, all under SIAPA Guadalajara's posts; no names | As collected | wording, dates and parent posts re-read in the JSON; the Facebook threads not re-opened |
| b18 | Comentarios bajo publicaciones del SIAPA; los días son los que cada quien escribió. | The days are the commenters' own | Each comment's own count | As collected | fixed after the verificador: «Algunas faltas de agua empezaron antes de la rotación» was our back-count, which no comment states; kept as a note (p-antes) |
| b19 | De los vecinos, solo entran publicaciones con al menos 5 reacciones y 1 comentario, o comentarios en publicaciones así. Cada una con su fecha y su enlace. | The inclusion rule | `web/reportes.html:1107` | Page | ok |
| b20 | 2,562 notas, publicaciones y comentarios · 420 colonias | The size | `publicaciones.json`: 2,113 comments, 449 notes and posts | Script | fixed after the verificador: «2,562 publicaciones» clashed with b17's 282 publicaciones. By name and municipio: 414. Ask: p-cp |
| b20 | 252 colonias con al menos un reporte de una semana o más sin agua | Neighbours' reports, not a measurement | Same; landing calculation `web/index.html:456–476`, sentence at :285 | Script | ok. By name and municipio: 250 |
| b20 | La recolección va por rachas: no es una muestra de la ciudad. | No representativeness | `web/reportes.html:1108` | Page | ok |
| b21 | /noticias desde el 16 de octubre | – | git 7f423d41, 16 Oct | git | ok |
| b21 | /fotos: 244 fotos y videos de 66 medios, grupos y cuentas de vecinos | – | `web/fotos.html`: «244 fotos y videos que publicaron 66 medios, grupos y cuentas de vecinos desde el 11 de octubre» | Page | ok. Ask: p-fotos |
| b22 | 3 · Transparencia · 16 de octubre: la primera solicitud | The first request's date | PNT export of 27 Nov (`research/transparency/mis_solicitudes-2026-11-27b.xls`): earliest reception 2026-10-16 | Script | ok |
| b23 | Pedimos los documentos: cuántas pipas salieron, dónde están las cisternas, cuántos reportes llegaron, qué oficios se mandaron. | What we ask for | One request each: UT-091/2026 (from 140292426004982), 140292426004978, 140292426004981, 140290426001765 and 140279226001270 | Folios | ok |
| b24 | 173 solicitudes a 36 instituciones · 49 al SIAPA | The volume | Same export: 173 rows, 173 distinct folios («No. de folio»), 36 institutions, SIAPA 49 | Script | ok |
| b24 | 73 terminadas · 100 en proceso (al 27 de noviembre) | Status | Same: Terminada 73, En proceso 91, «En proceso, parcialmente competente» 7, «En proceso con prórroga» 2 | Script | fixed after the verificador: «91 en proceso» left out 9 of 173 |
| b25 | Lo prometido: «45 pipas y 100 cisternas comunitarias» (boletín, 19 oct) | The promise | Zapopan bulletin, 19 Oct: «Zapopan contará con 45 pipas y 100 cisternas comunitarias» (C-49); `web/nocuadra.html:116–129` | Page; register | ok |
| b25 | Lo entregado: 34 pipas el día con más, y «36 pipas en servicio» al 3 de noviembre; la lista de cisternas termina en la número 49 | The record | PC chart, oficio 011300/2026/0150, 12 Nov, p. 4 (UT-091/2026, from 140292426004982); `nocuadra.html:127`. «listado de cisternas instaladas», oficio 11000000/CER.CIU/2026/0876 (140292426004978) | Page images, 24 Nov round | ok |
| b25 | La diferencia: ni la gráfica ni el conteo llegan a 45; 51 cisternas no están en la lista, y eso no prueba que no existan. Zapopan respondió después que era una meta por «materializar». | The gap, and the steelman | `nocuadra.html:129` | Page | ok |
| b26 | 9,828 reportes por falta de agua en Zapopan, del 15 de octubre al 4 de noviembre, en la lista del propio municipio. | Zapopan's own count | `web/datos/zapopan-reportes.json`: total 9828, 2026-10-15 to 2026-11-04. Folio 140292426004981, oficio 02050000/2026/7942 (17 Nov), with Cercanía Ciudadana's 11000000/CER.CIU/2026/0878 (6 Nov). `web/zapopan.html`: «9,828 reportes por falta de agua que entregó el propio Zapopan» | JSON, page | ok. Not set beside the map's 2,383: they aren't counted alike. The «estatus» figures are not used |
| b27 | El mismo oficio del SIAPA (DG-135/2026, 6 de marzo) | – | C-64; `web/tlajomulco.html` (#reserva) | Page; register | ok |
| b27 | Tlajomulco nos lo entregó con sus anexos el 24 de noviembre. | Delivered without a reserve | Folio 140290426001765: 16 pp. with its annexes, by email, as the annexes its PNT answer announced (C-64) | Register, read on the files 24 Nov | ok |
| b27 | El SIAPA lo reservó el 26 de noviembre: dice que está vinculado con hechos de una carpeta de investigación de la Fiscalía General de la República. | SIAPA's reason, as its reason | Oficio UT/2628/2026, p. 3, folio 140279226001270: «se encuentra vinculada con hechos materia de una carpeta de investigación, radicada en la Fiscalía General de la Republica…»; `tlajomulco.html:561` | Register, read on the page image 26 Nov | ok |
| b27 | Ese día presentamos un recurso de revisión. | We appealed | `tlajomulco.html:561` | Page | ok |
| b28 | Lo que llega, lo publicamos en aguagdl.com y en Instagram. | We publish | The Ciudad Granja carousel (7 slides), posted by 6 Nov (`PUBLICADOS.md` on the carousel branch) | Branch file | sin verificar: handle and posts. Ask: p-instagram |
| b29 | Cada dato lleva su fuente, con enlace y fecha. | Our rule | `quien-somos`: «Cada dato lleva su fuente, con enlace y fecha» | Page | ok: our claim about ourselves |
| b29 | Si nos equivocamos, lo corregimos a la vista: 12 correcciones publicadas. | Corrections are public | `quien-somos`; `web/correcciones.html`: 12 entries in the Registro, 19–29 Nov | Script | ok |
| b30 | aguagdl.com · Telegram: @AvisoAguaGDLbot · Instagram: [handle] | Where to find us | `web/index.html` (t.me/AvisoAguaGDLbot) | Page | ok. Handle: Ricardo |

## Register coverage

The register is `research/transparency/official-contradictions.md`, C-01 to C-65, read 29 Nov. Each row the film touches is listed as in, proposed or out, with the reason.

| Row | Subject, strength | Status |
|---|---|---|
| C-10 | The rotation page against itself, direct | In: b05 |
| C-22 | How many colonias: four figures from one balance, weak | Proposed: p-94. The film uses Siker's 94, as the landing does |
| C-21 | Public counts, no record, possible | Out (time); the question to the CEA below covers it |
| C-26 | Old pipes or the source water, weak | Out: it is about 2020–2023; b06 gives the CEA's own 2026 cause |
| C-45 | The rotation's end, weak | Partly in: b04 attributes «hasta marzo de 2027» to the page. Proposed: p-3dic |
| C-19, C-25, C-28 | When water passes again; what reduces the rotation | Out (time). The 2–3 Dec pump is in p-3dic |
| C-49 | Zapopan pipas, probable | In: b25 |
| C-48 | Hospitals, probable | Out (time); `/nocuadra` carries it, with its innocent explanation |
| C-46, C-47 | Order 202601203; the 75 colonias list, strong | Out: each needs a scene of its own to explain; `/zapopan` carries them |
| C-50, C-51, C-52, C-53 | Other Zapopan records | Out (time) |
| C-30, C-34, C-36, C-54 | Pipas in Guadalajara and the SIAPA's | Out: the film uses Zapopan as its one example |
| C-57 | Planta 1 in March 2026, what DG-135 says | Out: b27 shows the reserve, not the oficio's content; `/tlajomulco` carries it |
| C-64 | SIAPA reserves what Tlajomulco delivered, direct | In: b27 |
| C-01–C-09, C-11–C-18, C-20, C-23, C-24, C-27, C-29, C-31–C-33, C-35, C-37–C-44, C-55, C-56, C-58–C-63, C-65 | The March episode, discharges, plants, debts, other municipios, vinazas | Out: other subjects. The film covers what Agua GDL did, with one example per stage |

## Steelman, per body

- **Gobierno de Jalisco (the rotation page; b04, b05).** The text changed after the calendar did, which looks like an update rather than a hidden change. C-10's innocent reading is that each cut counts as one day and «Suspendido» means low pressure. The film shows the two texts and the calendar, and says nothing about intent.
- **CEA (b06).** Its 94 is the lowest figure from that balance, and it gave a cause: residues in the network. The film quotes that cause.
- **SIAPA (b09, b10, b17, b18).**
  - Ciudad Granja has its own wells, and the neighbours date its outage to 8 Oct, before the rotation, so the rotation may not be the cause. The caption says «antes de la rotación».
  - The operators' quote describes a physical limit: pressure doesn't recover at high or distant points.
  - The comments sit under SIAPA's posts partly because we searched there, and b17's caption says so.
- **SIAPA (b27).** A holder may classify its own copy whatever another body does. Its Unidad may not know what Tlajomulco released. The FGR may have asked for confidentiality, though no document shows it. The film states the two facts and SIAPA's own reason; the appeal tests it.
- **Zapopan (b25, b26).** It later called 45 and 100 a goal «por materializar», which is on screen. It counted 36 pipas in service on 3 Nov, also on screen. The 51 cisternas may exist; the screen says that too. The 9,828 reports are its own record, which it kept and released.
- **aguajalisco.org (b14).** Named without a chronology.
- **Meta (b08).** The film says only that the account was closed, not why.

## Right of reply (drafts; Ricardo decides)

If sent by Tuesday 1 Dec, the answers could reach the panel. Otherwise they go with the publication.

**Al SIAPA**

1. En el oficio UT/2628/2026 (solicitud 140279226001270) reservó el oficio DG-135/2026 «toda vez que la misma se encuentra vinculada con hechos materia de una carpeta de investigación, radicada en la Fiscalía General de la Republica». ¿Qué carpeta es? ¿Por qué reserva un oficio que el Ayuntamiento de Tlajomulco entregó con sus anexos el 24 de noviembre de 2026 (solicitud 140290426001765)?
2. ¿En qué fecha cambió la página rotaciondeserviciosiapa.jalisco.gob.mx «de 2 a 3 racionamientos por semana» por «de 3 a 4», y por qué?
3. ¿Qué días tuvo servicio la colonia Ciudad Granja (Zapopan, zona 6) entre el 8 y el 22 de octubre de 2026?

**Al Gobierno de Zapopan**

1. ¿Cuántas pipas y cuántas cisternas comunitarias operan hoy? ¿Dónde están las cisternas que no aparecen en el listado del oficio 11000000/CER.CIU/2026/0876 (solicitud 140292426004978)?

**A la CEA**

1. ¿Con qué registros contó las 94 colonias sin agua o con caudal mínimo que reconoció el 19 de octubre de 2026? ¿Cuántas siguen así hoy?

## Lawyer's read

- **Accusing words on screen:** none. A scan for «mient», «mentir», «minti», «fraude», «corrup», «ocult» and «engañ» matched only «racionamientos», «funcionamiento» and a note to the builder in b27.
- **Named bodies:** Gobierno de Jalisco (its rotation page), SIAPA, CEA, Gobierno de Zapopan, Tlajomulco, the FGR (only inside SIAPA's own reason), and Meta (WhatsApp).
- **Outlets quoted:** Siker, Mural, Meganoticias, Somos El Medio and Conciencia Pública; on the review page only, also Quadratín, Jalisco TV and Crónica.
- **Project named:** aguajalisco.org.
- **People:** no private person's name. Ricardo's name appears by his choice.
- **Lines with risk:**
  - b16: automated reading, against Meta's terms (not checked; p-agentes).
  - b27: a reserve tied to a criminal probe. The film gives facts only, and the appeal is pending.
  - b08: the reason for Meta's closure is not given.
- **Logos:** none planned besides Agua GDL's. If any are added, only the public bodies named.

## Paraphrase test (proxy; written by the script's author)

One sentence per scene on what a first-time viewer takes away, matched against the ledger.

- **b01–b03.** This is Agua GDL, run by one resident of Guadalajara with no party, government or sponsor.
- **b04.** On 15 Oct a rotation began for 627 colonias, the homes Planta 1 serves, 40 % of the city's homes, until March 2027, per SIAPA, its page and Siker.
- **b05.** The page promised 2 to 3 rationings a week, a day at most, and no total cuts. It now says 3 to 4. Since 4 Nov four zones have four days.
- **b06.** Four days in, the CEA admitted 94 colonias had no water or very little; per Siker, it spoke of residues in the pipes and cloudy water.
- **b07–b08.** On 13 Oct a reminder bot started. Meta closed its WhatsApp on 15 Oct, so it moved to Telegram.
- **b09.** Ciudad Granja's cuts were set for 16 and 19 Oct. Per Mural, it had been without water since 8 Oct, before the rotation; neighbours said the calendar wasn't kept.
- **b10.** SIAPA's operators, per Conciencia Pública, said the scheme couldn't keep one day off and three on, because pressure doesn't recover.
- **b11–b12.** A reminder is useless without water. So from 18 Oct the bot asks first, skips the reminder for whoever has none, and asks afterwards whether it came back.
- **b13–b15.** A map took 2,383 reports, but only 3 in the last day. Its live view went off on 4 Nov.
- **b16–b18.** The complaints were on Facebook, X and TikTok, under SIAPA's and outlets' posts. AI agents read them and saved each with its link: 2,113 comments under 282 posts, 826 under SIAPA's, where we searched. Neighbours wrote of 11 to 30 days, in their own counts.
- **b19–b21.** Only posts with 5 reactions and a comment count, each with its date and link: 2,562 notes, posts and comments, 420 colonias, 252 with a week or more, not a sample. Then /noticias and /fotos.
- **b22–b24.** From 16 Oct, 173 requests to 36 institutions asked for the documents. By 27 Nov, 73 were finished and 100 in process.
- **b25.** Zapopan promised 45 pipas and 100 cisternas. Its records show 34 at most in a day (our reading of its chart), 36 in service on 3 Nov, and 49 cisternas. It later called them a goal.
- **b26.** Zapopan's own list has 9,828 reports of no water in 21 days.
- **b27.** SIAPA reserved, citing an FGR investigation, an oficio Tlajomulco had given us in full. We appealed.
- **b28–b30.** We publish on the site and Instagram. Every fact carries its source. 12 corrections are published.

Result: no takeaway lacks a ledger row. The real test is someone outside the project watching once, muted.

## Figures the build must assert

| Source | Figures |
|---|---|
| API snapshot, 29 Nov 13:30 | `historico` 2383; last 24 h `total` 3. If the build refreshes them, the dates on screen change with them (p-nadie) |
| `research/transparency/mis_solicitudes-2026-11-27b.xls` | 173 rows, 173 distinct folios, 36 institutions, SIAPA 49, Terminada 73, En proceso 91, «En proceso, parcialmente competente» 7, «En proceso con prórroga» 2 (100 in process), earliest reception 2026-10-16 |
| `web/publicaciones.json` (`actualizado` 2026-11-28) | 2,562 entries: 2,113 «comentario» and 449 notes and posts; by site 1,946 Facebook, 271 X, 99 TikTok; 282 parent posts under 41 labels (not accounts), SIAPA Guadalajara 826 (678 Facebook, 148 X); 420 colonia keys, 252 with 7 days or more |
| `web/fotos.html` | 244 and 66 |
| `web/correcciones.html` | 12 entries |
| `web/datos/zapopan-reportes.json` | total 9828, from 2026-10-15 to 2026-11-04 |
| `api/data/colonias.json` | Ciudad Granja, Zapopan, zone 6 |
| `api/data/rotation.json` | `previous`: zone 6 Monday and Friday until 2026-11-03, that day included. From 2026-11-04: zones 1, 2, 4 and 5 have four days. Re-read on 2 Dec (p-3dic) |
| Computed | 94/627 = 15 %; zone 6's cuts from 15 to 22 Oct fall on Friday 16 and Monday 19; each of the four comments' outages starts before 15 Oct (a note, not on screen) |

## Not checked

- Mural's two stories and Meganoticias's article text (both answer 403); the four comments on Facebook.
- The date the page changed from «2 a 3» to «3 a 4» (between 2 and 26 Nov).
- SIAPA's 8.5 %: the link is dead.
- Meta's terms on automated collection (p-agentes).
- Ricardo's Instagram handle and which carousels were posted.
- When aguajalisco.org began.
- How the 2,383 map reports spread across colonias.
- `refs.py check` on the quotes.
- Meta's closing of the WhatsApp account rests on `AGENTS.md` alone (b08).
