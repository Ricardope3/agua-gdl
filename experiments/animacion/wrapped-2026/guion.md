# Agua GDL Wrapped 2026: guion v4 (historia, para revisión, sin animar)

**Para quién:** adolescentes de la zona metropolitana. Frases cortas, cero siglas sin explicar; cada diapositiva dice primero de qué hablamos.
**Formato:** vertical 1080×1920, 30 fps, ~75 s, solo texto. Estilo `wrapped-animation`; pie `AGUAGDL.COM`; arriba a la izquierda, en todas, la etiqueta `FUENTES AL FINAL`.
**Versión anterior:** `guion-v3.md` (misma historia y mismas cifras; v4 cambia cómo se dice, no qué se dice). `guion.html` sigue en v3.

## Qué cambia en v4

Reglas tomadas de la forma de un carrusel «wrapped» de 11 láminas que mandó Ricardo (2 dic; solo la forma, el tema es el nuestro):

1. **Una idea por lámina, 15 palabras o menos en pantalla.** El contexto largo de v3 pasa a «Nota» (no se anima). Una lámina que necesita un párrafo para entenderse se parte o se corta.
2. **Número + una línea + remate seco.** El remate es un hecho corto, no un adjetivo («El más alto en 6 años de datos.»). Sin sarcasmo: el dato hace el trabajo.
3. **Un asterisco por lámina, en letra chica abajo,** para el límite del dato (de quién es, qué no cubre). Es donde vive la atribución; no se quita para ahorrar espacio.
4. **Una lámina con fecha exacta** («El 15 de octubre») para que la historia tenga un día, no solo un año.
5. **Voz de wrapped** donde el dato lo aguanta: «Top 5», «la colonia que más…», «tu 2026 en 5 líneas». No «récord del año»: nuestros datos cubren semanas, no el año.
6. **Lámina de resumen antes del cierre** (lista con rayas): es la que la gente captura y comparte.
7. **Cierre en dos mitades que riman** (lo que no, lo que sí) y un solo botón.
8. **Última lámina: «Fuentes»,** en letra monoespaciada, con oficios, folios y medios.
**Cifras:** las del repo salen de `datos.py` → `datos.json` (con asserts). Las de medios fueron verificadas contra la página del medio el 2 dic (fuentes primarias sin abrir).

## La línea de la historia

> **El agua de Las Pintas se fue ensuciando → por eso el gobierno dejó de usarla → por eso empezaron los cortes → la gente lo reportó → las quejas se quedaron sin resolver → tú puedes hacer que se vea.**

Cinco actos. Cada uno termina con una frase puente que abre el siguiente («Y entonces…», «¿Y qué pasó?»). La causa y el efecto van **solo donde una fuente los une**:

| Eslabón | ¿Lo dice una fuente? | Cómo va en pantalla |
|---|---|---|
| El agua que entra a la planta trae cada vez más amoniaco | Sí: oficio DG-135/2026 (nuestra lectura de su gráfica) | Dato |
| Ese amoniaco viene de aguas negras | Lo dice el SIAPA; Tlajomulco lo niega | «Según el SIAPA» |
| Hay agua turbia, con bacteria o con poco cloro en las casas | Sí: N+, El Imparcial, Milenio (cada uno, su dato) | Dato, con quién lo dice |
| **Agua sucia de Las Pintas → dejan de usarla → tandeo** | **Sí, lo dicen el gobernador** (El Informador, 6 oct; Publimetro, 8 oct) **y el portal del gobierno** («la fuente del agua de mala calidad»); verificado 2 dic | «Por eso», atribuido: «según el gobernador» |
| Tandeo → quejas por falta de agua | Las quejas son por falta de agua y empiezan el 15 oct, día uno del tandeo | «Desde que empezaron los cortes» |
| Quejas → no se resolvieron | Sí: estatus de Zapopan | Dato |

(Regla del proyecto: no afirmar causa que la fuente no afirma. La cadena del acto 1 al 2 la afirma el gobierno; va como su explicación, no como nuestra conclusión.)

---

## ACTO 1 · El agua se fue ensuciando (0–20 s)

**b1 · Intro** · lavanda
- Marca Agua GDL → **Guadalajara Wrapped 2026** · sub: **El año del agua**
- (3 dic, Ricardo) Fotos: de fondo, agua sucia (de /fotos con permiso, o tomada por Agua GDL); la cara del gobernador Pablo Lemus (foto oficial o de prensa con permiso; crédito en b15). Elegidas por Ricardo el 3 dic: `fotos/b1-agua-sucia.jpg`, `fotos/b1-gobernador.jpg`. Falta su crédito para b15.
- Riesgo: su cara junto al agua sucia en la primera lámina se lee como «él es el responsable». La única relación con fuente es b5a (anunció dejar de usar Las Pintas).

(3 dic, orden de Ricardo: título → personas → stickers; luego la historia, todo ~9 s más tarde.)

**b7b · Número gigante: personas** · lavanda · *nueva 3 dic (nota de Ricardo: sumar la población de las colonias con 10+ quejas)*
- Arriba: En las colonias con 10 quejas o más viven · Rueda: **1.18 millones** · de personas. · Remate: **Solo en Guadalajara y Zapopan.**
- Asterisco: *186 colonias. Población del censo 2020 del INEGI; cálculo de Agua GDL.
- `poblacion.py` → `poblacion-10.json`: 263 colonias con 10+ quejas; 186 con polígono; manzanas INEGI 2020 con centro dentro: 1,180,218 (GDL 871,019 · Zapopan 309,199).
- Es un piso: faltan 77 colonias sin polígono, Tlaquepaque y Tonalá; no todos se quejaron ni se quedaron sin agua.
- Descartado: 2.3 millones del director del SIAPA (La Razón, 14 oct); sus propias cifras dan ~890 mil.

**b12b · Paquete de stickers: ¿Quién decide sobre tu agua?** · coral · *nueva 3 dic (notas 3 y 4)*
1. **Pablo Lemus**, gobernador · Dejó de usar Las Pintas y acordó el tandeo con los alcaldes del SIAPA. (El Informador, 6 oct; La Crónica, 12 oct: «El programa fue acordado el lunes 12 de octubre por el gobernador de Jalisco, Pablo Lemus Navarro, y los presidentes municipales que integran la Junta de Gobierno del SIAPA, correspondientes a Guadalajara, Zapopan, San Pedro Tlaquepaque, Tonalá, Tlajomulco, El Salto y Juanacatlán.»)
2. **Verónica Delgadillo**, alcaldesa de Guadalajara · Su municipio está en la Junta del SIAPA que acordó el tandeo. (Misma frase; nombra municipios, no a ella. Sin cita suya sobre el tandeo.)
3. **Ismael Jáuregui**, director del SIAPA desde el 23 mar · «es complicado tener una vigilancia total en un sistema que no tiene esa visualización»; contaminación «desde hace más de dos décadas» (El Informador, 8 oct).
4. **Luis Barboza**, titular de la CEA · «De nada nos va a servir sanear o desazolvar la Presa Las Pintas porque posteriormente le seguiría llegando agua residual» (La Crónica, 20 oct).
5. **Antonio Juárez Trueba**, exdirector del SIAPA · Lemus «dio la indicación de relevar del cargo» (El Informador, 23 mar); la nota no da el motivo.
- Asterisco: *Lo que cada quien hizo o dijo, según la prensa.
- Ricardo pidió «los responsables de este desastre»: las fuentes no dicen que ellos lo causaron; el título pregunta y cada sticker dice lo documentado. Otros seis alcaldes de la Junta sin nombre (no verificados). Fotos pendientes (pregunta 12). Citas leídas en las páginas el 3 dic por agente de búsqueda.

**b2 · Frase** · coral · *nueva: diapositiva de frase*
- **Antes de quedarnos sin agua, el agua ya venía mal.**
- (v4: sin subtítulo. La frase sola.)

**b3 · Túnel de años: el amoniaco** · coral · *plantilla: túnel*
- Vista previa (2 dic): el túnel de la plantilla se alargó a 1.1 s por año, 7.7 s para los 7 años.
- En pantalla, arriba: **Amoniaco en el agua que entra a la planta que surte a 4 de cada 10 casas.** · chico: Límite: 0.5
- Asterisco: *Agua antes de limpiarla, no la de tu llave. Gráfica del SIAPA, oficio DG-135/2026; lectura de Agua GDL.
- Nota (v3, ya no va en pantalla): **La Planta 1 del SIAPA (quien manda el agua a tu casa) recibe agua de la presa Las Pintas y del sistema antiguo de Chapala. Ahí miden el amoniaco del agua que entra, antes de limpiarla.** Según el SIAPA, sube por las aguas negras que caen al canal de Las Pintas. Lo máximo que permite la norma: 0.5.
- Fuente de las dos entradas: portal del gobierno, rotaciondeserviciosiapa.jalisco.gob.mx: «se decidió suspender el uso del agua que llega de la presa Las Pintas y el sistema antiguo de Chapala, la fuente del agua de mala calidad». Oficio DG-135, p. 2: el nitrógeno amoniacal «aportado por estas descargas» ha causado «un incremento perjudicial en el influente que es enviado a la planta potabilizadora no. 1… el límite permisible establecido por la norma es de 0.5 mg/l» (verificado sobre la imagen de la página, 2 dic). La medida es la entrada total de la planta, no solo Las Pintas.
- 2020 · 0.11 → 2021 · 0.11 → 2022 · 0.27 → 2023 · 1.37 → 2024 · 2.18 → 2025 · 2.28 → **2026 · 3.62**
- Remate: **Enero de 2026: 7 veces el límite.** · segunda línea: **El más alto en 6 años de datos.**
  - 3.62 / 0.5 = 7.2 (`veces_limite`); máximo de los 74 meses de la serie (`amoniaco.max`). En 2026 solo enero y febrero pasan el límite (`meses_sobre_limite_2026`): el remate dice «enero», no «2026».
- Fuente: `web/datos/siapa-dg-135-2026-amoniacal.csv` (lectura de Agua GDL ±0.05 sobre el Gráfico 1, p. 5 del oficio DG-135/2026; máximo de cada año); /tlajomulco. Es agua **antes** de potabilizar; no decimos que salía así de la llave.

**b3b · Frase** · coral · *nueva: diapositiva de frase* (Ricardo, 3 dic; +3 s, lo que sigue se recorre)
- **En enero de 2026, el agua cruda de la Planta 1 de Miravalle tenía más de 7 veces el límite de nitrógeno amoniacal.**
- Asterisco: *Según el SIAPA, viene de las aguas negras que caen al canal de Las Pintas. Agua antes de limpiarla, no la de tu llave.
- 3.62 / 0.5 = 7.2 (`veces_limite`); aun en el borde bajo de la lectura (3.57) pasa de 7. «Viene de aguas negras» va como dicho del SIAPA: oficio DG-135, p. 2, «aportado por estas descargas».

**b4 · Tarjetas: lo que salía de la llave** · lavanda · *plantilla: pack y tarjetas*
- Puente: **¿Y en las casas?** · título de las tarjetas: **Lo que otros encontraron**
- v4, cada tarjeta: número grande + 6 palabras o menos + quién y cuándo en letra chica. Las explicaciones entre paréntesis («el cloro mata los microbios») van solo si caben en una línea.
1. **Vecinos con ayuda de investigadores del ITESO** · 42 muestras en 27 colonias: **41** con muy poco cloro (el cloro mata los microbios). El Imparcial, 26 abr 2026.
   - El Imparcial cita a La Jornada sin enlace; ni el artículo de La Jornada ni el informe ciudadano aparecieron en la búsqueda del 2 dic. Va citado «El Imparcial». No mezclar con otro estudio de 184 muestras.
2. **Una investigadora de la UdeG** · agua turbia hasta **40**. La norma de agua potable permite **3** desde 2025. Sobre todo Tonalá. N+, 8 jul 2026.
   - Ella dijo «la Norma en un 4»: era el límite hasta 2025. NOM-127-SSA1-2021 (DOF, 2 may 2022), tabla 1: «4.0 UNT», nota a: «será de 3.0 UNT a partir del segundo año posterior a la entrada en vigor» (vigor ~abr 2023 → 3.0 desde ~abr 2025). Opción más simple: «la norma permite 4» con su cita, o «más de 10 veces lo permitido» (40/3). Pregunta 5.
3. **Salud Jalisco** · bacterias coliformes (las que delatan suciedad) en **18 de 297** muestras. Sobre todo en Zapopan. Telediario, 30 jul 2026.
   - El secretario de Salud, citado por Telediario: «297 muestras y el hallazgo de 18 positividades predominantemente en el municipio de Zapopan»; Telediario: «resultados positivos a bacterias coliformes». N+ decía *E. coli*: no lo usamos. Boletín de Salud sin encontrar.
4. Revelación: **Derechos Humanos de Jalisco (CEDHJ)** · **600 colonias** identificadas por quejas sobre el agua desde 2019, según Milenio. 8 jul 2026.
   - «Agua sucia» está solo en el titular de Milenio, no en palabras de la CEDHJ: no lo usamos.
   - Cita de la visitadora: «Esas 600 colonias ya las tenemos identificadas»; Milenio: «desde 2019 documentan quejas por la gestión del SIAPA». Boletín de la CEDHJ: su sitio rechaza la descarga (403); sin abrir.
- Orden por fecha (abr → jul): la historia avanza en el tiempo.
- Citas exactas por tarjeta: ver «Notas de fuente» al final.

## ACTO 2 · Por eso, el agua se fue (20–32 s)

**b5a · Frase** · lima · *nueva*
- **En octubre, el gobierno dejó de usar el agua de Las Pintas.**
- Asterisco (v4, en vez del subtítulo): *El gobernador dijo que le caían descargas irregulares y que los expertos recomendaron no usarla.
- Cita (El Informador, 6 oct 2026, Pablo Lemus): «A lo largo del canal de Las Pintas detectamos varias descargas irregulares que terminan en la presa de Las Pintas» y «Los expertos nos recomiendan que la mejor decisión es dejar de utilizar el agua de la presa Las Pintas y el sistema antiguo de Chapala para abastecer de agua a la ciudad.»

**b5b · Número gigante** · lima · *nueva*
- Arriba: **Eso significó dejar de mandar**
- Rueda: **2,500**
- Abajo: litros de agua por segundo.
- Remate: **Cerca de una cuarta parte de lo que usa la ciudad.**
- Asterisco: *«Hasta» 2,500, según Publimetro, 8 oct.
- Fuente: Publimetro, 8 oct 2026: «reducir hasta 2 mil 500 litros por segundo… aproximadamente una cuarta parte de la demanda habitual de la metrópoli». (Crónica, 18 nov, cita al gobernador con «cerca de 30 %»: no usar el porcentaje sin decir de quién es.)

**b5c · Fecha** · lima · *nueva en v4: lámina de fecha*
- Grande: **El 15 de octubre**
- Línea: empezaron los cortes en **4 de cada 10 casas** de la ciudad.
- Chico: Se llama *tandeo*: te cortan el agua unos días cada semana.
- Asterisco: *40 % de los hogares, según el portal del gobierno.
- (v3 decía: «Con menos agua, llegaron los cortes: 4 de cada 10 casas de la ciudad.» El «con menos agua» ya lo dice b5b; aquí manda la fecha.)
- Fuentes: El Informador, 6 oct (voz del diario): «Como consecuencia de esta decisión, el suministro de agua tendrá que organizarse mediante un esquema de rotación». Portal del gobierno (rotaciondeserviciosiapa.jalisco.gob.mx, leído 2 dic): solo a «los hogares suministrados por la Planta Potabilizadora No. 1, que representan el 40% de los hogares de la ciudad». La lista del SIAPA dice «Días de corte» por zona (`colonias_siapa.pdf`, archivada 3 nov). `api/data/rotation.json`: inicio 15 oct, 7 zonas.
- Ojo: el mismo portal describe el racionamiento como «una disminución de la presión». Los vecinos y la lista del SIAPA hablan de días de corte; decimos «cortes» con la lista como fuente.
- **Ya no usamos «627 colonias»** (La Crónica, 12 oct): la lista del SIAPA del 3 nov da 598 colonias distintas (634 entradas colonia-zona; GDL 257, Zapopan 189, Tlaquepaque 104, Tonalá 48), contadas por código sobre `colonias_siapa.txt`.

**b6 · Collage: cuánto duró** · lima · *plantilla: collage + lista*
- Fotos de vecinos de `/fotos`.
- Contexto: **Lo que la gente contó en redes**
1. **2,562** publicaciones en **420** colonias
2. Lo más común: **15 días** sin agua
3. **787** publicaciones hablaron de dos semanas o más
4. «Aquí en Santa Cecilia ya van **10 semanas**»
- Fuente: `web/publicaciones.json` (12 oct–28 nov; 1,310 dicen días; mediana 15). Es lo que cada quien escribió, no una medición. Cita: comentario de Facebook, 6 nov, sin nombre.

## ACTO 3 · La gente lo reportó (30–48 s)

**b7 · Número gigante** · lavanda · *nueva: número gigante*
- Arriba: **Desde que empezaron los cortes, la gente se quejó**
- Rueda: **20,093**
- Abajo: quejas oficiales por falta de agua en **Guadalajara** y **Zapopan**.
- Remate (v4): **Y son solo dos de los cuatro municipios con cortes.**
  - Cuatro municipios en la lista de cortes del SIAPA (3 nov): Guadalajara, Zapopan, Tlaquepaque, Tonalá. Solo tenemos quejas de dos. Periodos distintos: GDL 36 días, Zapopan 21; por eso no decimos «en cinco semanas». No decir «faltan quejas» ni cuántas hay.
- Letra chica: Datos que nos dieron los gobiernos por transparencia. GDL 15 oct–19 nov (10,265) · Zapopan 15 oct–4 nov (9,828).
- Comprobado 2 dic: el anexo de Guadalajara (302 páginas) trae 10,265 folios distintos, igual al CSV; los 10,220 del registro eran una primera lectura. Zapopan, 9,828 de 9,828 con subcategoría «Falta de agua en casa habitación». Guadalajara no trae columna de tipo: lo que la hace «falta de agua» es lo que pedimos (reportes de falta de servicio, F51) y que Atención Ciudadana mandó «el concentrado de los reportes».
- Fuente: `guadalajara-reportes.csv` (folio 140284626008421, oficio DTBP/DAI/11078/2026) + `zapopan-reportes.csv` (folio 140292426004981, oficio 11000000/CER.CIU/2026/0878).

**b8 · Rejilla → vuelo** · lavanda · *plantilla*
- **De cientos de colonias con quejas, la que más tuvo fue…**
- (No «657»: son nombres como los escribió cada gobierno; solo 372 coinciden con una colonia del mapa.)
- **Lomas de la Primavera**, Zapopan · rueda **533** · «más de 25 al día»
- Fuente: `siapabot-reportes.json`; 533 / 21 días = 25.4 (assert).

**b9 · Top 5** · coral · *plantilla: lista con rayas*
- **Las colonias con más quejas**: Lomas de la Primavera 533 · Ciudad Granja 472 · Monumental (GDL) 390 · Santa Ana Tepetitlán 374 · Guadalupe Inn 362
- Sub: ¿Está la tuya? Búscala en aguagdl.com

**b10 · Cajón: los peores días** · coral · *plantilla: crate*
- Vista previa (2 dic): para que salgan los 3 datos, la escena dura 10 s, no 6 (uno cada 2.6 s). Si hay que recortar, es candidata (pregunta 9).
- Título (v4): **Los números más altos** (no «récord del año»: los datos cubren del 15 oct al 19 nov).
1. **1,009 quejas en un solo día** · Zapopan, 23 de octubre
2. **785 en un día** · Guadalajara, 11 de noviembre
3. **420 pipas** (camiones con tanque) mandó Zapopan en 20 días
- Fuente: `pico`; `zapopan-pipas-por-dia.csv`.

## ACTO 4 · Y las quejas se quedaron ahí (48–58 s)

**b11 · Frase** · lavanda · *nueva*
- **¿Y qué pasó con esas quejas?**

**b12 · Número gigante** · coral · *nueva*
- Arriba: **En Zapopan, 9 de cada 10 seguían**
- Rueda: **«En proceso»** (o **90 %**)
- Abajo: 8,857 de 9,828, en la lista que el municipio fechó el 6 de noviembre.
- Fuente: `zapopan-reportes.json` `estatus` (reportes 15 oct–4 nov; oficio del área 6 nov, notificado 17 nov). Todos son «Falta de agua en casa habitación» (columna `subcategoria`, 9,828 de 9,828, comprobado). No decir «nunca las atendieron».

## ACTO 5 · Lo que sigue (58–75 s)

**b13 · Resumen** · lavanda · *nueva en v4; plantilla: lista con rayas*
- Título: **Tu 2026 en 5 líneas**
1. Amoniaco en el agua de la planta: **7 veces el límite**
2. Hasta **2,500** litros por segundo menos
3. Cortes en **4 de cada 10** casas
4. **20,093** quejas en Guadalajara y Zapopan
5. En Zapopan, **9 de cada 10** «en proceso»
- Cada línea repite una lámina anterior, con su misma cifra y su mismo límite (1: enero, agua antes de limpiar; 2: «hasta», Publimetro; 3: portal del gobierno; 4: Guadalajara y Zapopan; 5: lista fechada el 6 nov). Un asterisco para todas: *Cada dato, con su fuente, al final.
- Es la lámina pensada para captura de pantalla: tiene que entenderse sola.

**b14 · Cierre** · lima · *v4: dos mitades y un botón*
- Arriba, grande: **No lo normalices.**
- Abajo, grande: **Repórtalo.**
- Chico: Si no te llega el agua o llega sucia. Y avisos gratis antes de cada corte, por Telegram.
- Botón: **aguagdl.com**
- (v3 tenía dos láminas: «2026 no fue normal. No lo normalicemos.» + «Si nadie lo cuenta, no pasó.» y luego «Reporta si no te llega el agua o llega sucia.» Se funden en una. «Si nadie lo cuenta, no pasó» queda fuera: pregunta 7.)

**b15 · Fuentes** · negro · *nueva en v4; letra monoespaciada, sin animar, 3 s*
- Título: **Fuentes**
- SIAPA, oficio DG-135/2026 (amoniaco)
- rotaciondeserviciosiapa.jalisco.gob.mx (cortes, 40 %)
- El Informador, 6 oct 2026 · Publimetro, 8 oct 2026
- El Imparcial, 26 abr 2026 · N+, 8 jul 2026 · Telediario, 30 jul 2026 · Milenio, 8 jul 2026
- Transparencia: folios 140284626008421 (Guadalajara) y 140292426004981 (Zapopan)
- Publicaciones de vecinos: aguagdl.com/reportes
- Pie: **aguagdl.com**
- Solo lo que salió en pantalla. Si una tarjeta del acto 1 se cae, su medio sale de aquí.

---

## Preguntas para ti
1. **Cierre de la historia:** el SIAPA dice que la tercera bomba (principios de diciembre) reducirá los cortes (Crónica, 19 nov). ¿Lo añadimos al acto 5 como «lo que prometieron», o esperamos a ver si pasa?
2. ¿Un solo 20,093 con letra chica, o GDL y Zapopan por separado (periodos de 36 y 21 días)?
3. Título: «El año del agua», «El año sin agua» o «El año del tandeo».
4. ¿Abro también los documentos originales de las tarjetas del acto 1 (boletín de Salud, CEDHJ, informe ciudadano, NOM-127)?
5. Turbiedad (tarjeta 2): ¿«la norma permite 3» (la vigente, más fuerte) o su propia frase «la norma dice 4»?
6. ¿Pido el boletín de la CEDHJ y el de Salud a mano (tu Chrome), o basta con los medios?
7. (v4) Cierre: ¿«No lo normalices. / Repórtalo.» o conservamos «Si nadie lo cuenta, no pasó»?
8. (v4) Fuentes: ¿lámina final como está, o además una página (por ejemplo aguagdl.com/wrapped) con los enlaces, para poner la dirección en la etiqueta de arriba?
9. (v4) El carrusel modelo son 11 láminas; nosotros llevamos 17 momentos en ~75 s. Si hay que cortar, los candidatos son b10 (peores días) y la tarjeta 4 de b4 (CEDHJ, la menos directa). ¿Cortamos o se queda largo?
10. (v4) ¿Lo sacamos también como carrusel de imágenes? Las láminas b3, b5b, b5c, b7, b9, b12, b13, b14 y b15 funcionan quietas.
11. (3 dic) 1.18 millones va junto a las quejas (b7b). ¿Bien ahí?
12. (3 dic) ¿Stickers tras b12 o tras b5c? ¿De dónde salen las fotos de los funcionarios?

## Notas de fuente (citas verificadas contra el medio, 2 dic)
- ITESO: «41 de las 42 muestras evaluadas, equivalentes al 97%, presentaron niveles inadecuados de» cloro residual (El Imparcial, citando a La Jornada; La Jornada sin abrir; 27 colonias según El Imparcial, 26 según Expansión → sin número).
- UdeG: «La turbiedad la marca la Norma en un 4 y nosotros vimos hasta llegó a 40, principalmente en Tonalá» (Aída Guerrero; muestras en parte de su casa; límite NOM-127 sin revisar).
- Salud: «Esta bacteria resultó positiva en 18 de las 297 muestras de agua… La mayor incidencia se ubica en Zapopan» (voz de N+; el secretario habla de «coliformes»).
- CEDHJ: «Esas 600 colonias ya las tenemos identificadas» (Katya Rico Espinoza, cuarta visitadora general); Milenio: «documentadas desde 2019 con base en denuncias ciudadanas».
- Tandeo: portal del gobierno, leído 2 dic: «el 40% de los hogares de la ciudad»; «la fuente del agua de mala calidad». (La Crónica decía 627 colonias el 12 oct; no se usa.)

## No entra (y por qué)
- Mapa de /reportes por municipio (`historico` 2,419): habría que consultar Postgres.
- Litros de pipas: una etiqueta ilegible el 15 oct.
- Colonias por municipio de Aztec/UdeG: el artículo no trae esos números.
- Niveles de Chapala (~70 %): no muestran crisis y confunden la historia.
