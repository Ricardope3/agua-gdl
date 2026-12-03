# Agua GDL Wrapped 2026: guion v3 (historia, para revisión, sin animar)

**Para quién:** adolescentes de la zona metropolitana. Frases cortas, cero siglas sin explicar; cada diapositiva dice primero de qué hablamos.
**Formato:** vertical 1080×1920, 30 fps, ~70 s, solo texto. Estilo `wrapped-animation`; pie `AGUAGDL.COM`.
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
- Marca Agua GDL + **2026** → **Guadalajara 2026** · sub: **El año del agua**

**b2 · Frase** · coral · *nueva: diapositiva de frase*
- **Antes de quedarnos sin agua, el agua ya venía mal.**
- Sub: Esta es la historia de 2026, paso a paso.

**b3 · Túnel de años: el amoniaco** · coral · *plantilla: túnel*
- Contexto: **La Planta 1 del SIAPA (quien manda el agua a tu casa) recibe agua de la presa Las Pintas y del sistema antiguo de Chapala. Ahí miden el amoniaco del agua que entra, antes de limpiarla.** Según el SIAPA, sube por las aguas negras que caen al canal de Las Pintas. Lo máximo que permite la norma: 0.5.
- Fuente de las dos entradas: portal del gobierno, rotaciondeserviciosiapa.jalisco.gob.mx: «se decidió suspender el uso del agua que llega de la presa Las Pintas y el sistema antiguo de Chapala, la fuente del agua de mala calidad». Oficio DG-135, p. 2: el nitrógeno amoniacal «aportado por estas descargas» ha causado «un incremento perjudicial en el influente que es enviado a la planta potabilizadora no. 1… el límite permisible establecido por la norma es de 0.5 mg/l» (verificado sobre la imagen de la página, 2 dic). La medida es la entrada total de la planta, no solo Las Pintas.
- 2020 · 0.11 → 2021 · 0.11 → 2022 · 0.27 → 2023 · 1.37 → 2024 · 2.18 → 2025 · 2.28 → **2026 · 3.62**
- Remate: **En enero de 2026: más de 7 veces el límite.**
- Fuente: `web/datos/siapa-dg-135-2026-amoniacal.csv` (lectura de Agua GDL ±0.05 sobre el Gráfico 1, p. 5 del oficio DG-135/2026; máximo de cada año); /tlajomulco. Es agua **antes** de potabilizar; no decimos que salía así de la llave.

**b4 · Tarjetas: lo que salía de la llave** · lavanda · *plantilla: pack y tarjetas*
- Puente: **¿Y en las casas?**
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
- Sub: El gobernador dijo que le caían descargas de aguas sucias, y que los expertos recomendaron no usarla.
- Cita (El Informador, 6 oct 2026, Pablo Lemus): «A lo largo del canal de Las Pintas detectamos varias descargas irregulares que terminan en la presa de Las Pintas» y «Los expertos nos recomiendan que la mejor decisión es dejar de utilizar el agua de la presa Las Pintas y el sistema antiguo de Chapala para abastecer de agua a la ciudad.»

**b5b · Número gigante** · lima · *nueva*
- Arriba: **Eso significó dejar de mandar**
- Rueda: **2,500**
- Abajo: litros de agua por segundo. Cerca de **una cuarta parte** de lo que usa la ciudad.
- Fuente: Publimetro, 8 oct 2026: «reducir hasta 2 mil 500 litros por segundo… aproximadamente una cuarta parte de la demanda habitual de la metrópoli». (Crónica, 18 nov, cita al gobernador con «cerca de 30 %»: no usar el porcentaje sin decir de quién es.)

**b5c · Frase** · lima · *nueva*
- **Con menos agua, llegaron los cortes: 4 de cada 10 casas de la ciudad.**
- Sub: Se llama *tandeo*: el SIAPA corta el agua por zonas, unos días cada semana. Empezó el 15 de octubre.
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

## ACTO 5 · Lo que sigue (58–70 s)

**b13 · Frase** · lima
- **2026 no fue normal. No lo normalicemos.**
- Sub: Si nadie lo cuenta, no pasó.

**b14 · Cierre** · lima
- **Reporta si no te llega el agua o llega sucia.**
- Avisos gratis antes de cada corte, por Telegram.
- **aguagdl.com**

---

## Preguntas para ti
1. **Cierre de la historia:** el SIAPA dice que la tercera bomba (principios de diciembre) reducirá los cortes (Crónica, 19 nov). ¿Lo añadimos al acto 5 como «lo que prometieron», o esperamos a ver si pasa?
2. ¿Un solo 20,093 con letra chica, o GDL y Zapopan por separado (periodos de 36 y 21 días)?
3. Título: «El año del agua», «El año sin agua» o «El año del tandeo».
4. ¿Abro también los documentos originales de las tarjetas del acto 1 (boletín de Salud, CEDHJ, informe ciudadano, NOM-127)?
5. Turbiedad (tarjeta 2): ¿«la norma permite 3» (la vigente, más fuerte) o su propia frase «la norma dice 4»?
6. ¿Pido el boletín de la CEDHJ y el de Salud a mano (tu Chrome), o basta con los medios?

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
