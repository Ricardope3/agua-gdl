"""Copy rules shared by pipelines/promesas.py, scripts/lint_copy.py and scripts/check_known_errors.py."""
import re
import unicodedata

# Wording that claims intent; allowed only inside a quote. Matched against plain() text.
BANNED = re.compile(r"\b(miente|mienten|mintio|mintieron|mintiendo|mentira|mentiras|engana|enganan|enganando|engano|enganaron|traiciono|traicionaron)\b")

# Errors we published or filed once and must not repeat. Each is matched per line against fold()
# text: `wrong` must match, `near` (if set) must match the same line, and a line matching `ok`
# (the correct form, or text that discusses the error) passes. Add one whenever a fact-check
# finds an error that could come back; `bad` and `good` are examples test_copy_rules.py checks.
KNOWN_ERRORS = [
    dict(id="ut329-adaptadas",
         bad='de la orden dice que se adoptó «a partir de consultas realizadas con expertos en la materia»', good='de la orden dice que «fueron adaptadas medidas a partir de consultas realizadas con expertos en la materia»',
         wrong=r"\badopt\w*", near=r"expert|ut-?329|0217|consultas realizadas", ok=r"adaptad",
         msg="the CEA oficio UT-329 says «fueron adaptadas medidas», not adopted",
         found="2 Nov 2026; recurred 3 Nov on /promesas"),
    dict(id="rotation-end",
         bad='Vigencia: 15 de octubre de 2026 a 31 de marzo de 2027.', good='Vigencia: desde el 15 de octubre de 2026, hasta marzo de 2027.',
         wrong=r"31 de marzo,? del? 2027|31 mar\w*\.? 2027|mar\w* 31,? 2027|31/0?3/2027",
         ok=r"supuest|assum|asumid|hasta marzo|tomamos|seguimos|our reading|nuestra lectura|success|`end`|\bcontratos?\b|\bcontracts?\b"
            # works ending on the date itself («las obras terminan el 31 de marzo», "works end on 30 and 31 March"),
            # on a line that says nothing of SIAPA, the rotation, cuts, rationing, the service, water or a program
            r"|^(?!.*\b(?:siapa|rotaci|rotation|cort(?:e|ar)|cuts?\b|racion|ration|tandeo|suspen|desabasto|interrupci|outage"
            r"|restricci|servicio|service|normal|agua|water|calendario|schedule|horario|program|plan(?:es|s)?\b|esquema))"
            r".*(?:\bobras? (?:termin|conclu|finaliz|acab)\w*(?: el)?|\bworks (?:end|finish|conclud|complet)\w*(?: on| by)?)"
            r"(?: \d{1,2},?(?: and| y| o| or)?)* 31(?:/0?3/| de marzo| mar)",
         msg="SIAPA says «hasta marzo de 2027»; 31 March is our assumption, not a stated date",
         found="3 Nov 2026"),
    dict(id="corte-promise",
         bad='El SIAPA prometió que cada corte duraría «por máximo un día».', good='El Gobierno de Jalisco prometió que cada racionamiento duraría «por máximo un día».',
         wrong=r"\bcortes?\b[^«»]{0,30}«?(por )?maximo",
         msg="the promise is about «racionamientos» and says «No serán cortes totales»; don't put «corte» beside «por máximo un día»",
         found="3 Nov 2026"),
    dict(id="zamora-david",
         bad='David Zamora, secretario general de Gobierno', good='David Zamora, secretario de Infraestructura y Obra Pública (SIOP)',
         wrong=r"david zamora[^.;|)]{0,40}secretari\w* general",
         msg="David Zamora is SIOP; the Secretario General is Salvador Zamora",
         found="2 Nov 2026"),
    dict(id="zamora-salvador",
         bad='Salvador Zamora, titular de la SIOP', good='Salvador Zamora, secretario general de Gobierno',
         wrong=r"salvador zamora[^.;|)]{0,40}\bsiop\b",
         msg="Salvador Zamora is the Secretario General; SIOP is David Zamora",
         found="2 Nov 2026"),
    dict(id="granja-53-colonias",
         bad='Ciudad Granja aparece entre 53 colonias atendidas por 22 pipas.', good='En una nota sobre 22 pipas que atienden 53 colonias de Guadalajara, La Silla Rota menciona a Ciudad Granja.',
         wrong=r"53 colonias", near=r"granja", ok=r"de guadalajara",
         msg="La Silla Rota's 22 pipas serve 53 colonias de Guadalajara; Ciudad Granja (Zapopan) is only named as reporting shortages",
         found="3 Nov 2026"),
    dict(id="congreso-turno-app",
         bad='El 23 de octubre, el Congreso ya no turnó a comisiones la iniciativa de la APP.', good='El 21 de octubre, la presidenta anunció que la Federación pondrá entre 12 mil y 13 mil millones para el acueducto.',
         wrong=r"(ya no|dejo de) (turn|procesar)\w*[^.;]{0,30} comisiones|stopped processing the app",
         msg="no source says Congress stopped turning the APP to committee on 23 Oct; the cited Crónica story is about something else",
         found="3 Nov 2026 (fact-check #7)"),
    dict(id="rotation-promise-siapa",
         bad='El SIAPA prometió racionamientos «por máximo un día».', good='El Gobierno de Jalisco prometió racionamientos «por máximo un día».',
         wrong=r"siapa(</a>)? (prometio|dijo|dice|anuncio)[^.;]{0,40}(un dia|cortes totales|racionamiento)|prometio el siapa|(segun|dice) el siapa[^.;]{0,40}(maximo un dia|cortes totales|racionamientos? (dura|por semana))|(maximo un dia|cortes totales|racionamiento)»?[^.;]{0,30}segun el siapa|segun el <a[^>]*rotaciondeservicio[^>]*>siapa</a>",
         ok=r"sistema|director|ajustar|tandeo|lista",
         msg="the rotation page that promises «por máximo un día» and «no serán cortes totales» speaks as the Gobierno de Jalisco, not SIAPA",
         found="3 Nov 2026 (fact-check #5); still on 2,238 pages, the bot and the calendars on 4 Nov; in the weekly email (api/cmd/informe, outside the scan until 7 Nov)"),
    dict(id="dos-a-tres-presente",
         bad='Según el SIAPA, cada zona tiene de 2 a 3 racionamientos por semana.', good='El Gobierno de Jalisco prometió de 2 a 3 racionamientos por semana; en noviembre su página pasó a «de 3 a 4», y desde el 15 de diciembre su calendario marca uno o dos días por zona, y ninguno en la zona 7.',
         wrong=r"cada zona tiene (de )?(2|dos) (a|y) (3|tres)|tiene entre (2|dos) y (3|tres) racionamientos|each zone has 2 to 3",
         msg="«de 2 a 3 racionamientos» was the rotation page's promise (now «de 3 a 4»); its calendar gave zones 1, 2, 4 and 5 four days from 4 Nov to 14 Dec and gives one or two since, none to zone 7",
         found="4 Nov 2026 (error hunt)"),
    dict(id="dos-a-tres-sin-el-cambio",
         bad='La página de la rotación promete de 2 a 3 racionamientos por semana «por máximo un día».', good='El Gobierno de Jalisco prometió de 2 a 3 racionamientos por semana «por máximo un día», y ahora su página dice «de 3 a 4».',
         wrong=r"\b(?:2|dos)\s*(?:a|o|-|–)\s*(?:3|tres)\s+(?:racionamientos|cortes)\b|\bentre\s+(?:2|dos)\s+y\s+(?:3|tres)\s+(?:racionamientos|cortes)\b",
         near=r"prometi|promete|promesa|tendra|gobierno|pagina|sitio|rotacion|\bdice\b|segun",
         ok=r"\b(?:3|tres)\s*(?:a|-|–)\s*(?:4|cuatro)(?:\s+racionamientos\b|»)|\bdecia\s+«?(?:de\s+)?(?:2|dos)\s*(?:a|-|–)\s*(?:3|tres)\b|\((?:\d{1,2} (?:de )?oct\w*|[1-3] (?:de )?nov\w*)(?:,? (?:de )?2026)?\)|captura del (?:\d{1,2} (?:de )?oct\w*|[1-3] (?:de )?nov\w*)",
         msg="the rotation page said «de 2 a 3 racionamientos» in October and in our 3 Nov capture; our 26 Nov copy and the live page on 7 Dec say «de 3 a 4»: put «de 3 a 4 racionamientos» beside it, write «decía» before it or date it in parentheses (17 oct, 2 nov)",
         found="7 Dec 2026 (/, /mapa, /avisos and /reportes still gave «de 2 a 3» as the promise)"),
    dict(id="cuatro-dias-sin-el-cambio",
         bad='Desde el 3 de noviembre, su calendario marca cuatro días a las zonas 1, 2, 4 y 5.', good='El 3 de noviembre su calendario subió a cuatro días en las zonas 1, 2, 4 y 5, y desde el 15 de diciembre marca uno o dos días por zona, y ninguno en la zona 7.',
         wrong=r"\b(?:4|cuatro) dias(?: (?:por|a la) semana)?(?: de (?:corte|racionamiento)s?)? (?:a|en|para) las zonas 1, 2, 4 y 5\b|\blas zonas 1, 2, 4 y 5 (?:tienen|suman|pierden|marcan|llevan) (?:4|cuatro) dias\b",
         ok=r"\b15 (?:de )?dic(?:iembre)?\b",
         msg="SIAPA cut the days on 15 Dec 2026 to one or two per zone and none for zone 7: say so beside the November count, and never that the water is back",
         found="18 Dec 2026 (/, /mapa, /avisos and /reportes still gave the November count as today's)"),
    dict(id="exhorto-seis",
         bad='MC votó en contra del exhorto para indemnizar a las seis personas detenidas.', good='MC votó en contra del exhorto para indemnizar a las personas detenidas y golpeadas el 11 de octubre.',
         wrong=r"exhorto[^.;]{0,40}indemniz\w*[^.;]{0,20}\b(seis|6)\b",
         msg="per Nación321 the approved exhorto covers the people «detenidas y golpeadas»; the six are the separate request to the Fiscalía",
         found="3 Nov 2026 (fact-check #8)"),
    dict(id="mc-diez-de-once",
         bad='El Congreso aprobó el exhorto, pero los 10 diputados de MC votaron en contra.', good='El exhorto se aprobó 21 a 10: votaron en contra 10 de los 11 diputados de MC (el otro no votó).',
         wrong=r"\b(?:los|sus) (?:10|diez) (?:diputad|legislador|integrant)\w*(?: emecistas| de (?:mc|movimiento ciudadano)\b| de la bancada naranja)|\b(?:toda la|la) bancada(?: completa)? de (?:mc|movimiento ciudadano)\b[^.;]{0,50}\bvot\w* (?:en contra|por no)|(?:pri|pvem)\b[^.;]{0,40}(?:tampoco respaldaron|descartaron)[^.;]{0,40}fiscalia|(?:\bmc\b|movimiento ciudadano|emecistas)[^.;]{0,30}\bvot\w* en contra de[^.;]{0,40}(?:retirar|desist|los cargos)",
         ok=r"rechazaron la solicitud|los 10 integrantes de la bancada naranja votaron en contra(?: de la propuesta|»)|diputados de mc votan en contra de retirar cargos a los 6 detenidos|emecistas e algunos|«la bancada completa de movimiento ciudadano|confirmed for|los seis detenidos de la marcha|desista de la accion penal\.»",
         msg="the signed vote records (INFOLEJ R_167864 and R_167859, 29 Oct 2026): 10 of MC's 11 deputies voted against the compensation exhorto and the 11th cast no vote; the request to the Fiscalía failed 12 for, 0 against, 20 abstentions: MC's 11 and every PAN, PRI and PVEM deputy who voted",
         found="8 Dec 2026 (MC stories round, W63); /noticias said «los 10 diputados de MC» and «la bancada completa» since 30 Oct"),
    dict(id="rotation-site-siapa",
         bad='los archivos que su sitio de rotación publica', good='los archivos con su nombre que publica el sitio de rotación al que remite',
         wrong=r"su (sitio|portal|pagina) (oficial )?de rotacion|(sitio|portal|pagina)( web| oficial)? de rotacion (de|del) siapa|siapa publica y actualiza|siapa (publica|habilito)[^.;]{0,30}(sitio|lista|mapa)",
         ok=r"refuted|gobierno de jalisco[^.;]{0,40}habilito|credits the site to the state",
         msg="SIAPA's 15 Oct bulletin says the Gobierno de Jalisco «habilitó un sitio de consulta»; SIAPA only links to it",
         found="4 Nov 2026 (transparency dodge review: R4 plan row and note)"),
    dict(id="rios-casi-todos-intermitentes",
         bad='Los ríos y arroyos son los que dibujó el INEGI, casi todos intermitentes', good='Los ríos y arroyos son los que dibujó el INEGI, la mayoría intermitentes (el 86 % de lo largo trazado, sin contar canales)',
         wrong=r"casi todos intermitentes|los entubo o los cubrio",
         msg="web/capas/rios.json: 86 % of the natural streams' traced length is intermittent (75 % of all lines, canals and virtual lines included), not «casi todos»; no source says which the city piped or covered",
         found="8 Dec 2026 (auditor on /terreno; /capas had it since 28 Oct)"),
    dict(id="vi-l-sin-caudal",
         bad='remite a la fracción VI inciso L, cuyo rubro es «Los informes trimestrales y anuales de actividades del sujeto obligado», sin registros diarios de caudal', good='remite a la fracción VI inciso L, cuyo rubro empieza «Los informes trimestrales y anuales de actividades del sujeto obligado», sin precisar en qué informe ni en qué parte constan',
         wrong=r"sin registros diarios de caudal", near=r"inciso l|informes trimestrales",
         msg="nobody opened the PDFs that SIAPA's fracción VI-L page links; say only that SIAPA didn't say which document holds the flows (art. 87.2)",
         found="5 Nov 2026 (legal review of appeal R3)"),
    dict(id="728-sin-medio",
         bad='la cifra de 728 registros de colonias, atribuida públicamente al director general de la Comisión Estatal del Agua', good='los 728 «registros de colonias con baja presión o suspensión» que Siker y Quadratín atribuyeron el 19 de octubre de 2026 a la CEA',
         wrong=r"atribuid\w* publicamente", near=r"728|director general", ok=r"uncredited\(",
         msg="name the outlet: Siker and Quadratín (19 Oct) carry «baja presión o suspensión»; Jalisco TV says only «baja presión»",
         found="5 Nov 2026 (legal review of P2)"),
    dict(id="zapopan-otros-canales",
         bad='Otros: Visores Zapopan, GuaZap, áreas de Cercanía, Contacto y Participación Ciudadana, y Delegaciones', good='Otros: Visores Zapopan, GuaZap, Coordinación y Agentes de Cercanía Ciudadana, Dirección de Contacto Ciudadano, Participación Ciudadana y Delegaciones',
         wrong=r"contacto y participacion ciudadana", near=r"cercania",
         msg="Zapopan's list (folio 140292426004981) has «Dirección De Contacto Ciudadano», masculine, and «Agentes De Cercanía Ciudadana» are agents, not an área",
         found="18 Nov 2026 (re-review of /reportes-zapopan)"),
    dict(id="zapopan-fecha-registro",
         bad='Reportes por día de registro', good='Reportes por fecha de la lista',
         wrong=r"dia de registro|cuando se registraron", near=r"reporte|grafica",
         msg="Zapopan's list (folio 140292426004981) doesn't say what its «Fecha» is; it only looks like the registration time: say «fecha de la lista»",
         found="18 Nov 2026 (re-review of /reportes-zapopan)"),
    dict(id="retc-tabla-rt",
         bad='Tabla compilada por RT en Español con datos del RETC.', good='Tabla elaborada por Agua GDL: los kilos del RETC son cifras autorreportadas que RT difundió en 2020 y estamos cotejando contra el RETC público.',
         wrong=r"compilad\w* por rt|tabla de rt", near=r"retc|emisiones",
         ok=r"elaborada por agua gdl|cotejando",
         msg="the RETC kg figures come from company self-reports (2004–2018); RT (2020) only published Zoltek's — attribute the table to Agua GDL and say the rest is being verified",
         found="19 Nov 2026 (audit E1)"),
    dict(id="2500-hasta-stat",
         bad='<span><b>2,500</b> litros por segundo menos: una cuarta parte de la demanda habitual de la ciudad</span>',
         good='<span>hasta 2,500 litros por segundo menos, cerca de una cuarta parte de la demanda habitual de la ciudad</span>',
         wrong=r"2,?500.{0,20}litros por segundo menos", near=r"cuarta parte|publimetro|demanda", ok=r"hasta",
         msg="the 2,500 L/s shortfall is a ceiling («hasta»), not a fixed figure, per the Publimetro piece",
         found="19 Nov 2026 (audit)"),
    dict(id="zapopan-una-vertiente",
         bad='El de 27 de octubre añadió «una vertiente de atención para servicios estratégicos como hospitales».',
         good='El del 27 dijo que la operación tiene «dos vertientes de atención: una para servicios estratégicos como hospitales y otra para la atención directa a la población».',
         wrong=r"una vertiente de atencion para servicios estrategicos",
         msg="Zapopan's 27 Oct 2026 bulletin says «dos vertientes de atención: una para servicios estratégicos como hospitales y otra…»; quote it as written",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="zapopan-840-solo-25",
         bad='La línea de litros marca 840,000 solo el 25 de octubre', good='llegan a 840,000 o más solo el 25 de octubre, el 2 y el 3 de noviembre',
         wrong=r"840,?000( litros)? solo el 25 de octubre|840 mil( litros)? solo el 25", ok=r"noviembre",
         msg="in the chart annexed to oficio 011300/2026/0150 the litres reach 840,000 or more on 25 Oct and on 2 and 3 Nov (1,000,000 and 1,010,000)",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="zapopan-34-maximo",
         bad='<span class="cifra">34 pipas, el máximo</span>', good='34 pipas el día con más en la gráfica; el mismo oficio dice «36 pipas en servicio» al 3 de noviembre',
         wrong=r"34 pipas,? (como |el )?maximo|maximo de 34 pipas", ok=r"36",
         msg="34 is the highest day in oficio 0150's chart, but the same oficio says «36 pipas en servicio» on 3 Nov: say «en la gráfica» and keep the 36 beside it",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="zapopan-dia-del-anuncio",
         bad='El 19 de octubre —el día del anuncio— registran 11.', good='El 19 de octubre, día del boletín, registran 11.',
         wrong=r"dia del anuncio", near=r"19 de octubre|19 oct", ok=r"dia del boletin|contradict|fixed|wrong",
         msg="the operativo was announced on 17 Oct (27 Oct bulletin; UT-089/2026 p. 6); 19 Oct is the date of the bulletin with the 45 pipas",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="zapopan-seis-solicitudes",
         bad='<li><span class="n">6</span><span class="t">solicitudes de transparencia con las que pedimos los registros (folios 140292426004978 a …004984)</span></li>',
         good='Esa noche presentamos las siete solicitudes a Zapopan (folios 140292426004978 a 140292426004984).',
         wrong=r"\b(6|seis)(</span><span class=\"t\">| )solicitudes", near=r"4978",
         msg="folios 140292426004978 to 140292426004984 are seven requests",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="zapopan-ut-fecha",
         bad='respuesta UT-091/2026, 12 de noviembre de 2026', good='respuesta UT-091/2026, 17 de noviembre, con el oficio 011300/2026/0150, 12 de noviembre',
         wrong=r"ut-0(88|89|90|91|92|93)/2026,? (del )?12 de noviembre",
         msg="Protección Civil's UT answers were notified on 17 Nov 2026; 12 Nov is the date of Planificación's oficios 0148 and 0150",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="zapopan-combustible-3104",
         bad='no hay registro de la unidad 4706 del 19 al 25 de octubre, ni de la 3125 antes del 26 de octubre',
         good='no hay bitácora de la 3125 antes del 26 de octubre, ni de la 3104 después del 25, ni de la 4706 del 19 al 25 de octubre',
         wrong=r"3125 antes del 26 de octubre", near=r"4706", ok=r"3104 despues",
         msg="UT-093/2026's fuel logs also have no entries for unit 3104 after 25 Oct; list all three gaps",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="zapopan-unidad-municipal",
         bad='que entregó la Unidad Municipal de Protección Civil y Bomberos (oficio 011300/2026/0150)',
         good='que entregó Protección Civil y Bomberos de Zapopan (oficio 011300/2026/0150)',
         wrong=r"(entrego|entregada por|entregaron|respuesta de) la unidad municipal de proteccion civil|la unidad municipal de proteccion civil( y bomberos)? (entrego|respondio|dice|dijo)",
         msg="the body is the OPD Coordinación Municipal de Protección Civil y Bomberos de Zapopan; «Unidad Municipal» is the bulletin's wording and stays inside its quote",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="zapopan-verificacion-inventada",
         bad='con verificación a dos lecturas', good='Las cifras de las gráficas son nuestra lectura; dejamos nuestras dudas en cada pie de gráfica y en el CSV.',
         wrong=r"dos lecturas|celda por celda", near=r"verificacion|transcripcion|revisad",
         msg="no record shows a two-reading or cell-by-cell check of the Zapopan transcriptions; describe only what was done and where the doubts are",
         found="24 Nov 2026 (rewrite of /nocuadra as /zapopan)"),
    dict(id="bot-promise-date",
         bad='El Gobierno de Jalisco prometió el 14 de octubre racionamientos «por máximo un día».', good='El Gobierno de Jalisco presentó el programa el 15 de octubre; la página de rotación que habilitó prometió racionamientos «por máximo un día».',
         wrong=r"(?:prometi\w*|promesa) (?:el |del )?14 de octubre",
         msg="the Gobierno de Jalisco presented the programme in its 15 Oct 2026 bulletin; no source dates the rotation promise 14 Oct",
         found="26 Nov 2026 (fact-check sweep, bot reminder)"),
    dict(id="sin-cortes-totales",
         bad='racionamientos «por máximo un día» y «sin cortes totales»', good='racionamientos «por máximo un día» y que «no serán cortes totales»',
         wrong=r"«sin cortes totales»",
         msg="the rotation page says «No serán cortes totales»; «sin cortes totales» is not a quote",
         found="26 Nov 2026 (fact-check sweep, bot reminder)"),
    dict(id="siapa-numeros-no-entregados",
         bad='El SIAPA no ha entregado los números: los leímos sobre su gráfica.', good='El oficio no trae la tabla de valores: los leímos sobre sus gráficas.',
         wrong=r"siapa no ha entregado los (numeros|valores)|su tabla no se ha entregado|tabla de valores[^\n]*no entregada",
         msg="DG-135/2026 has graphs but no table of values; that does not establish that SIAPA withheld the numbers",
         found="26 Nov 2026 (adversarial review; /tlajomulco and animation copies)"),
    dict(id="tlajomulco-nunca-respondio",
         bad='Tlajomulco nunca le respondió al SIAPA.', good='Tlajomulco no contestó ese oficio del SIAPA.',
         wrong=r"tlajomulco nunca le respondio al siapa",
         msg="DTRC/1740/2026 says only «el municipio no emitió respuesta al referido oficio», not that it never responded through any channel",
         found="26 Nov 2026 (adversarial review, animation script and prompt)"),
    dict(id="rt-zoltek-solo",
         bad='Solo los kilos de Zoltek están publicados por RT.', good='RT publicó varias de estas cifras: Zoltek, Cuervo, Celanese, Nestlé y un combinado de Hershey, Honda y Quimi-Kao.',
         wrong=r"solo (?:los kilos|publica los kilos) de zoltek",
         msg="RT also published figures for Cuervo, Celanese, Nestlé and a Hershey/Honda/Quimi-Kao combination, not only Zoltek",
         found="26 Nov 2026 (final diff review, historical /correcciones entry)"),
    dict(id="lagos-mas-de-una-planta",
         bad='El registro no dice qué planta usa esos pozos (en Lagos de Moreno hay más de una de Nestlé).', good='En Lagos de Moreno, el RETC verificado registra dos establecimientos a nombre de Nestlé en 2008 y en 2012, uno de productos lácteos y otro de helados y paletas; solo el de helados en 2006, 2009 y 2013, y uno de productos lácteos en 2023 y 2024. En 2004, 2005, 2007, 2010, 2011 y de 2014 a 2022 no registra ninguno.',
         wrong=(r"\blagos(?: de moreno)?\b[^.;|]{{0,25}}\b{v}\s+{q}|\b{v}\s+en lagos(?: de moreno)?,?\s+{q}"
                r"|\b{v}\s+{q}(?:(?!\ben\b)[^.;|]){{0,40}}\ben lagos\b"
                r"|\b(?:las|sus) (?:dos |varias |2 )?(?:plantas|fabricas|establecimientos) de nestle (?:en|de) lagos\b").format(
             v=r"(?:hay|tiene|tienen|existen?|operan?|cuenta con|posee|mantiene|alberga|concentra|reune)",
             q=r"(?:mas de una?|dos|tres|2|3|varias|varios|multiples)(?:\s+(?:de sus\s+)?(?:plantas?|fabricas?|establecimientos?|instalaciones)\b|\s+de nestle\b|\s*(?:[),.;:\"»<]|$))"),
         near=r"nestl|\bpozos?\b", ok=r"«[^»]*\bmas de una de nestle\b[^»]*»",
         msg="the RETC verificado registers two establishments under Nestlé's name in Lagos de Moreno in 2008 and 2012 (dairy, ice cream), only the ice-cream one in 2006, 2009 and 2013, one (dairy) in 2023 and 2024 and none in 2004, 2005, 2007, 2010, 2011 or 2014 to 2022; say what it registers and when, not how many plants there are",
         found="28 Nov 2026 (folleto review, /contamina-nestle)"),
    dict(id="30216-vigente-al-15-dic",
         bad='Decreto 30216/LXIV/26, artículo Cuarto (obligatorio hasta el 15 de diciembre de 2026)', good='Decreto 30216/LXIV/26, artículo Cuarto (abrogado el 4 de diciembre de 2026 por el decreto 30501/LXIV/26)',
         wrong=r"(?:obligatori\w*|vigente|valido|rige|vence|vencio|termina)(?: hasta)? el (?:dia )?15 de (?:diciembre|dic)\b",
         near=r"30216|obligacion del decreto|el descuento", ok=r"30501|abrog|\biba a (?:finalizar|vencer)",
         msg="Decreto 30501/LXIV/26 (POE 4 Dec 2026, art. tercero, p. 37; in force on publication, transitorio primero, p. 38) abrogated 30216 on 4 Dec; it no longer runs to 15 Dec",
         found="5 Dec 2026 (30501 sweep of /promesas and /noticias)"),
    dict(id="cincuenta-anos-sin-la-razon",
         bad='Nos dijeron que había agua para 50 años. De qué color, no dijeron.', good='Nos dijeron, según La Razón, que había agua para 50 años. De qué color, no dijeron.',
         # water *for* the next 50 years, not pipes 50 years old; the near words name who said it, not a quote's «garantizar»
         wrong=r"\b(?:agua|abasto|water|supply)\b[^.;|]{0,60}?\b(?:para|por|for)(?: los| the)?(?: proximos| siguientes| next)? (?:50|cincuenta|fifty) (?:anos|years)\b"
               r"|\b(?:50|cincuenta|fifty) (?:anos|years) (?:de agua|of water)\b|\bagua\b[^.;|]{0,40}\bmedio siglo\b|\bmedio siglo\b[^.;|]{0,30}\bagua\b",
         near=r"nos dijeron|\bdij\w*|\bdicen?\b|promet\w*|promesa|asegur(?:o|a|aron)\b|garantiz(?:o|a|aron)\b|anunci\w*|declar\w*"
              r"|alfaro|lemus|gobierno|gobernador|\bsaid\b|\btold\b|promis\w*|claim\w*",
         ok=r"la razon|razon\.com|milenio|paraphras|parafras",
         msg="«para los próximos 50 años» is La Razón's paraphrase of Alfaro (23 Feb 2024), not his quoted words: name La Razón on the line («según La Razón»)",
         found="14 Dec 2026 (integral review: the landing's «Después» hook)"),
    dict(id="295-millones-sin-gastar",
         bad='¿A dónde se fueron los $295 millones que no gastó?', good='(dropped: the gap between recaudado and devengado is not missing money)',
         wrong=r"a donde se fueron los \$?295 millones|\$?295 millones (?:que )?no (?:gasto|uso)|295 millones sin gastar",
         msg="2024's recaudado minus devengado ($295.6 M, ASEJ p. 67) is not unaccounted money: payables fell 268.2 M that year, which absorbs most of it",
         found="15 Dec 2026 (integral review: the landing's 2024 scene)"),
    dict(id="zapopan-lecturas-grafica",
         bad='La gráfica marca entre 25 y 34 pipas por día y entre 600 mil y 1.01 millones de litros diarios.', good='La gráfica marca entre 26 y 34 pipas por día y entre 680 mil y 1.08 millones de litros diarios.',
         wrong=r"entre 25 y 34 pipas|entre 600 mil y 1[.,]01 millones|840(?: mil|,000) litros: 25 pipas|2026-10-25,25,840000",
         ok=r"misread|had been misread|leimos mal",
         msg="misread chart labels: 25 Oct is 26 pipas, and 25 Oct-3 Nov runs from 680,000 to 1,080,000 litres (UT-132/2026, oficio 011304/2026/0484, PDF pp. 8-9)",
         found="18 Dec 2026 (/zapopan, /pipas, the CSV)"),
    dict(id="zapopan-minuta-no-entregada",
         bad='<strong>La minuta no la entregaron.</strong>', good='Primero no entregaron la minuta; llegó el 7 de diciembre.',
         wrong=r"la minuta no la entregaron|la minuta de la mesa del 13 de octubre\b.{0,220}no entregada",
         msg="Zapopan delivered the 13 Oct minuta on 7 Dec 2026 (folio 140292426005299, oficio 02050000/2026/8492)",
         found="19 Dec 2026 (/zapopan)"),
    dict(id="acueducto-587-al-ano",
         bad='Serían alrededor de 587 millones de pesos del presupuesto estatal cada año.', good='La iniciativa permite pagar hasta 2 mil 538 millones de pesos en un solo año, sin IVA.',
         wrong=r"(?<![\d.,])587 ?(?:millones|mdp|million)", near=r"acueducto|aqueduct|presupuesto|cada ano|al ano|a year|iniciativa|\bapp\b",
         ok=r"quitamos la cifra|no (?:aparece|sale|viene) en la iniciativa|n.t in the bill|not in the bill",
         msg="UDG TV's 587 million a year isn't in the aqueduct bill (INFOLEJ 3772/LXIV), which lets one year reach 2,538 million before IVA (p. 18) or 2,321 (p. 24)",
         found="22 Dec 2026 (/promesas, twice)"),
    dict(id="siapa-cuota-por-m3",
         bad='La tarifa del SIAPA sigue en 83.67 pesos por metro cúbico.', good='La cuota mensual del SIAPA es de 83.67 pesos, con los primeros 5 m³ incluidos.',
         wrong=r"83[.,]67\s*(?:pesos|mxn)?\s*(?:mensuales|al mes|a month)?\s*(?:/|\b(?:por|per|cada|el|a)\b)\s*(?:cada |el |un )?(?:m ?(?:<sup>)?3\b|metros? cubicos?|cubic met)"
               r"|(?:\bm ?(?:<sup>)?3(?:</sup>)?|\bmetros? cubicos?|\bcubic met(?:er|re)s?)(?: (?:extra|adicional|de agua|of water))? (?:cuesta|vale|sale|se cobra|se paga|esta|costs?|is|at|a|en)(?: (?:a|en|de|unos))? \$?83[.,]67\b",
         ok=r"cuota mensual|monthly fee|not a price per|no (?:es )?el precio",
         msg="83.67 pesos is SIAPA's fixed monthly fee for a home, first 5 m³ included; each further m³ costs 19.91 to 40.62 (Guadalajara's Ley de Ingresos 2026, SIAPA tariff, PDF p. 14). N+ prints it per m³ in its own words",
         found="22 Dec 2026 (three private notes; never on the site)"),
    dict(id="siapa-tarifa-2027-sin-publicar",
         bad='El SIAPA no ha publicado su resolución de tarifas para 2027.', good='Las leyes de ingresos de siete municipios mantienen para 2027 la tarifa de 2025 del SIAPA.',
         wrong=r"no (?:ha publicado|publica|se conocen?)(?: todavia| aun)? (?:su |sus |la |las |una )?(?:resolucion de )?tarifas?\b", near=r"\b2027\b",
         ok=r"con que lo comparamos",
         msg="seven municipios' 2027 revenue laws, approved 30 Nov 2026, keep SIAPA's 2025 tariff (Decreto 29848/LXIV/2025): Guadalajara's PDF p. 354. The requests filed in October quote the old card and stay as sent",
         found="23 Dec 2026 (/promesas, A3)"),
    dict(id="iniciativa-acueducto-sin-leer",
         bad='Todavía no leemos el texto de la iniciativa.', good='La iniciativa del 8 de octubre pone los pagos a cargo de la Comisión Estatal del Agua.',
         wrong=r"(?:todavia|aun) no (?:leemos|hemos leido)\b[^.]{0,30}\biniciativa|falta leer la iniciativa|servicio a los usuarios,? que seguiria en manos del siapa",
         msg="the aqueduct bill (INFOLEJ 3772/LXIV, 29 pages without its annexes) was read whole on 23 Dec 2026: the CEA pays (pp. 12, 15), SIAPA's fees are left out of the alternate source and of the state's guarantee, not of the CEA's own (pp. 12, 15, 20), the investor operates, after the handover too (pp. 13, 19), and it doesn't say expressly who would serve the city's users. October's e-mails and requests quote the old cards and stay as sent",
         found="23 Dec 2026 (/promesas, A1 and A2)"),
    dict(id="secretario-misma-frase",
         bad='El secretario dijo que la empresa no tendrá «la operación misma» y, en la misma frase, que «se obliga además, a mantener la operación».',
         good='El secretario dijo que la empresa no tendrá «la operación misma» y, en la misma declaración, que «se obliga además, a mantener la operación».',
         wrong=r"\b(?:la|una) (?:misma|sola) (?:frase|oracion)\b|\bsame sentence\b", near=r"mantener la operacion",
         ok=r"\bno (?:\w+ )?en la misma (?:frase|oracion)|not (?:in )?the same sentence",
         msg="El Informador, 8 Oct 2026, prints the finance secretary's two phrases in separate sentences of one statement, with another between them: «en la misma declaración»",
         found="23 Dec 2026 (/promesas, opinion)"),
    dict(id="chapalita-63-del-area",
         bad='Chapalita: Zona 6 (63 % del área) y Zona 5 (37 % del área).', good='Chapalita: Zona 6 (13 % del área), Zona 5 (8 % del área) y cerca del 79 % fuera de las zonas.',
         wrong=r"\b(?:63|37) ?% (?:del area|de su (?:area|superficie))|\b63 y 37 ?%", near=r"chapalita",
         msg="those shares left out the 79 % of Chapalita outside every zone SIAPA draws: of the whole colonia, 13 % is in zone 6 and 8 % in zone 5 (f in colonias_siapa.topo.json; same error on 13 more split colonias)",
         found="24 Dec 2026 (/colonia, /avisos)"),
]


def plain(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().casefold()


def fold(s):
    """plain() that keeps «» and other non-accent symbols."""
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).casefold()


def source_span(s, start, end):
    """The span of s that fold(s)[start:end] comes from. fold() works one character at a time, but a
    character can fold to more (ß, ﬁ, …) or to nothing (a decomposed accent), so positions shift."""
    if s.isascii():
        return start, end
    k, a = 0, None
    for i, c in enumerate(s):
        k += len(fold(c))
        if a is None and k > start:
            a = i
        if a is not None and k >= end:
            b = i + 1
            while b < len(s) and not fold(s[b]):  # an accent that folds away goes with its letter
                b += 1
            return a, b
    return (len(s) if a is None else a), len(s)


_KNOWN = [(e, re.compile(e["wrong"]), re.compile(e.get("near") or ""), re.compile(e.get("ok") or r"(?!)"))
          for e in KNOWN_ERRORS]


def known_errors(line):
    """(entry, match) for each KNOWN_ERRORS entry the line repeats. The match is in fold(line):
    source_span() gives the part of line it comes from."""
    p = fold(line)
    return [(e, m) for e, wrong, near, ok in _KNOWN
            if (m := wrong.search(p)) and near.search(p) and not ok.search(p)]
