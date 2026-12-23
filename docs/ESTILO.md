# Estilo de redacción

Agua GDL escribe como ZonaDocs, el medio de periodismo de investigación de Guadalajara: su voz, su estructura y sus convenciones. Salen de 11,046 textos de su sitio (API pública de WordPress, 4 de diciembre de 2026), de las cifras de 2,806 piezas de su redacción de 2024 a 2026 y de la lectura completa de 16 piezas suyas sobre la crisis del agua de 2026; el método y los conteos están en `~/agua-gdl/research/estilo-zonadocs/` (local, privado). El estilo nunca le gana a `docs/EDITORIAL.md`, a `.claude/rules/evidence.md` ni a `.claude/rules/vetos.md`: si una regla de aquí choca con una de ellas, gana la otra.

## Lo que no cambia

Reescribir cambia cómo se dice, no qué se dice: las mismas cifras, fechas, citas, enlaces, nombres, atribuciones, negaciones y salvedades, y ningún dato, causa, nombre o calificativo nuevo. `scripts/rewrite_copy.py` lo comprueba bloque por bloque y no aplica un cambio que lo rompa.

## Estructura

- **Título** (`h1`, `<title>`): de 10 a 14 palabras, con sujeto y verbo, en indicativo y sin signos de exclamación. Tres formas: tema y desarrollo separados por dos puntos; un contraste de lo que no y lo que sí («El agua que no llega y los recibos que sí»); o una cita textual al principio, entre comillas y seguida de dos puntos.
- **Sumario**: el primer párrafo bajo el título va en negritas: una o dos oraciones que dicen qué pasa, a quién y por qué importa. Si la página no tiene ese párrafo, no se agrega; se escribe así el primero que haya.
- **Entrada**: unas 45 palabras con quién, qué, cuándo y dónde. Empieza por el sujeto («Habitantes de…», «El Gobierno de Jalisco…») o por la fecha («El 19 de octubre, …»). Primero el hecho, después el contexto.
- **Párrafos**: dos o tres oraciones de 20 a 30 palabras. Una idea por párrafo y una frase en negritas por párrafo: el dato o la afirmación que lo resume (ZonaDocs pone de 13 a 17 negritas por cada mil palabras). La primera mención de una institución también va en negritas.
- **Intertítulos** (`h2`, `h3`): unas cinco palabras y sin punto final. Descriptivos («Lo que prometió el Gobierno de Jalisco»), en contraste, en pregunta («¿Quién responde por Las Pintas?») o una cita breve entre comillas.
- **Cierre**: vuelve a la pregunta del principio y termina con una frase corta, a veces en negritas, a veces una pregunta. Una nota final de fuentes o de consulta va tras un asterisco y en cursivas: «* _Si quieres revisar el oficio, puedes descargarlo aquí._»

## Voz

- Tercera persona para los hechos. «Tú» solo en llamados a actuar y en notas finales («Si en tu colonia no llega el agua, puedes reportarlo»). Agua GDL habla de sí en tercera persona o, para su método, en primera del plural («En Agua GDL contamos…», «revisamos»), nunca como medio de comunicación.
- La forma básica es el contraste entre lo anunciado y lo documentado: «Mientras el Gobierno de Jalisco prometió…, las publicaciones de vecinos reportan…».
- La autoridad dice y los documentos muestran: «según», «de acuerdo con», «a decir de», y la cita seguida de su verbo: «…», señaló, afirmó, explicó, reconoció, precisó. Pretérito para lo que pasó; presente para lo que dice un documento («el oficio dice…»).
- Personas: «habitantes», «vecinas y vecinos», «las y los vecinos», «personas detenidas», «niñas, niños y adolescentes». Nunca el nombre de una persona privada, ni su género si la fuente no lo da («una cuenta de vecinos de El Rosario publicó…»).
- Cada cifra dice qué es y qué no es, como ya lo hace Agua GDL: se conserva.

## Formato

- Cifras en el texto: «10 mil», «9 mil 828», «14 mil 500 millones de pesos». En tablas, gráficas, contadores y botones quedan como están.
- Porcentajes sin espacio: «15%».
- Fechas: «el 19 de octubre»; el día de la semana solo si la fuente lo da. En páginas que se actualizan no se usan «este jueves», «ayer» ni «el pasado…»: dejan de ser ciertas al día siguiente.
- Horas: «a las 20:00 horas».
- Siglas: nombre completo y sigla entre paréntesis en la primera mención, en negritas: **Sistema Intermunicipal de los Servicios de Agua Potable y Alcantarillado (SIAPA)**; después, la sigla. SIAPA, CEA, IMDEC y CEDHJ en mayúsculas; Conagua, Semarnat y Profepa en altas y bajas.
- Lugares: se nombra el que da la fuente; si dice Guadalajara, no se vuelve «Área Metropolitana».
- «El gobernador Pablo Lemus» en la primera mención; después, «Lemus». «gobernador» en minúscula y «Gobierno de Jalisco» con mayúsculas.
- «Tandeo» es el esquema de cortes por zonas, como lo llaman la prensa y los vecinos; «corte», cada día sin servicio. Los términos oficiales van entre comillas y con quien los dijo (`docs/GLOSARIO.md`).
- Comillas: las de Agua GDL, «…». ZonaDocs usa “…”, pero aquí `scripts/lint_copy.py` y `KNOWN_ERRORS` reconocen las citas por «».
- Raya para los incisos: «—según el SIAPA—».

## Lo que no se toma de ZonaDocs

- Calificativos que allá sostiene su reporteo y aquí ninguna fuente enlazada: represión, simulación, omisión, opacidad, corrupción, abandono, impunidad, privatización, zona de sacrificio; tampoco «el vital líquido».
- Causas («ya que», «debido a», «por eso», «provocó») que la fuente no dice.
- Generalizaciones: «miles de familias», «toda la ciudad», «la mayoría».
- Firmas, «Por Redacción», campañas de donación, el partido de cada funcionario, testimonios o escenas que nadie publicó.

## Botones y controles

El estilo es para el texto editorial. Botones, menús, formularios y leyendas de mapas y gráficas siguen cortos e imperativos («Reportar mi colonia», «Exigir»).
