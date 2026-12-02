"""Escribe experiments/animacion/panel-aguagdl/guion-v3.html desde la v2 publicada (copia local) y los cambios v3."""
import json, re, sys

LIVE, V2, OUT = sys.argv[1:4]
src = open(LIVE, encoding="utf-8").read()
B = {b["id"]: b for b in json.load(open(V2, encoding="utf-8"))}
ORDEN = [b["id"] for b in json.load(open(V2, encoding="utf-8"))]

def nc(s):
    return f" · <span class='nc'>{s}</span>"

def cambia(i, **kw):
    for k, v in kw.items():
        if k == "mas":
            B[i]["fuente"] += nc("cambio v3: " + v)
        else:
            B[i][k] = v

cambia("b02", que="Nombre en serif itálica; debajo, los otros tres renglones; abajo, dos huecos grises con «Oracle» y «Microsoft» donde irían los logos (pendientes, p-logos)", mas="ningún cambio de texto. En el cuadro, dos huecos grises donde irían los logos (p-logos). «He trabajado en Oracle y Microsoft» es dato tuyo: sin verificar por mí")
cambia("b04",
       texto="<b>15 oct: empieza la rotación</b><br>627 colonias · 40 % de los hogares<br><span class='que'>según el SIAPA</span>",
       que="Tres fotos de /fotos sin caras ni placas, cada una con su crédito como lo pone /fotos: una llave con un hilo de agua (Oblatos, N+), un depósito vacío (San Marcos, El Occidental) y un tambo que se llena de agua espumosa (El Retiro, UnoTV; su nota es de agua sucia). Se acercan despacio (Ken Burns); debajo, el texto",
       mas="vuelve «según el SIAPA» en pantalla: las dos cifras son suyas y la película debe entenderse sin voz")
cambia("b17",
       texto="<b>2,113 comentarios de vecinos</b><br>en 282 publicaciones · <b>826</b> bajo publicaciones del propio SIAPA<br><span class='que'>1,851 en Facebook, 174 en X y 88 en TikTok · es donde buscamos, no una muestra</span>",
       que="El 2,113 cuenta hacia arriba; debajo, barras de las cinco cuentas con más comentarios bajo sus publicaciones, la del SIAPA en cobalto",
       mas="el desglose por red, porque la escena anterior dice «Facebook» y no todos son de ahí (publicaciones.json al e905f4d0, campo red de cada comentario: facebook 1,851, x 174 y «web» 88; los 88 «web» están todos en tiktok.com, 84 bajo cuentas personales y 4 bajo Tráfico ZMG)")
cambia("b18",
       texto="«Colonia Santa Cecilia lleva 15 dias sin agua!» <span class='que'>19 oct</span><br>«En mi colonia el tizate y tenemos dos semanas sin agua» <span class='que'>20 oct</span><br>«Tenemos 11 días sin una gota de agua en chapalita inn» <span class='que'>22 oct</span><br>«MAS DE 30 DIAS SIN AGUA .<br>!!!!CIUDAD GRANJA SIN AGUA !!!!» <span class='que'>7 nov</span><br><span class='que'>Comentarios bajo publicaciones del SIAPA; los días son los que cada quien escribió.</span>",
       mas="vuelven el salto de renglón del cuarto comentario y el pie de la v1 («los días son los que cada quien escribió»)")
cambia("b25",
       texto="<b>Zapopan prometió</b> 45 pipas y 100 cisternas <span class='que'>19 oct</span><br><b>Entregó</b> 34 pipas el día con más · 49 cisternas en su lista <span class='que'>oficios del 6 y 12 nov · las 34, lectura nuestra de su gráfica</span><br><span class='que'>Que 51 no estén en la lista no prueba que no existan.</span><br><span class='que'>Después lo llamó una meta por «materializar».</span>",
       que="Barras de «pipas por día · lectura nuestra», del 15 oct al 3 nov, que suben hasta 34 bajo una raya punteada naranja en 45; a la derecha, «cisternas»: 100 cuadros, 49 se llenan y 51 quedan en blanco",
       mas="«lectura nuestra» y lo de las 51 pasan a la pantalla (sin voz no se oirían). Las barras salen de web/datos/zapopan-pipas-por-dia.csv, 20 días, como las publica /zapopan. En pantalla, los títulos «pipas por día · lectura nuestra» y «cisternas»")
cambia("b26",
       texto="<b>9,828 reportes</b> por falta de agua en Zapopan<br>15 de octubre – 4 de noviembre<br><span class='que'>Lista del propio municipio · el mapa muestra los 5,986 de colonias que están en el mapa del SIAPA; 1,936 no dicen colonia</span>",
       que="Fondo tinta (#14213d) con las colonias de Zapopan del mapa del SIAPA, de cerca: el mapa se acerca a donde hay reportes y el norte del municipio sale del cuadro. A la izquierda corre la «fecha en la lista» del 15 oct al 4 nov; cada colonia enciende un círculo amarillo que crece con sus reportes acumulados y un contador, «reportes en el mapa», suma hasta 5,986. Las 15 colonias cuyo nombre está en dos o tres polígonos del mapa (99 reportes) encienden sus polígonos, porque la lista no dice cuál. Al final, las cinco con más se ponen naranjas con su nombre y su número",
       mas="el pie cuadra con lo que se ve (5,986 en el mapa: en_mapa de zapopan-reportes.json) y la barra dice «fecha en la lista», no «registro», como /zapopan (la lista no dice qué es su fecha). Tinta de la marca en vez de «azul noche» (p-mapa). La fecha corre a la izquierda, no arriba, y el mapa se acerca a las colonias con reportes para que los círculos no se encimen")
B["m01"].update(
    t="2:42–2:52",
    texto="<b>¿Por qué la rotación?</b><br>«se decidió suspender el uso del agua que llega de la presa Las Pintas y el sistema antiguo de Chapala, la fuente del agua de mala calidad»<br><span class='que'>La página de la rotación, 26 nov · la rotación es solo para los hogares que surte la Planta 1, en Miravalle</span>",
    fuente="Captura del 26 nov de la página de la rotación: research/transparency/public-sources/2026-11-26-siapa-rotacion.txt, renglones 12–18 (el porqué) y 28–35 («únicamente a los hogares suministrados por la Planta Potabilizadora No. 1»); «Planta potabilizadora no. 1 Miravalle»: oficio DG-135/2026, Gráfico 1 (recorte tlaj-grafica-5.png)"
           + nc("cambio v3: escena reescrita. Sale «655 colonias» (chocaba con las 627 de la escena 3 y es otra cuenta: «colonias y fraccionamientos», en pasado, del SIAPA a la CEDHJ) y «data de 1956» pasa al recorte de la escena 23. Entra el porqué que da la propia página de la rotación (p-porque). Leído de la captura de texto, no de la imagen de la página. 2 s más, tomados de la escena 21"),
    que="La cita en grande; el marcador amarillo pasa por «la fuente del agua de mala calidad»; abajo, el pie")
cambia("m02", t="2:52–3:10",
       texto="<b>Lo que nos entregó Tlajomulco:</b> el oficio del SIAPA con 74 meses de amoniaco en el agua que llega a la planta<br><span class='que'>Nitrógeno amoniacal en agua cruda, promedio mensual, enero 2020 – febrero 2026 · límite que cita el SIAPA: 0.5 mg/L · valores: lectura nuestra de su gráfica, ±0.05</span>",
       que="Gráfica de línea que se dibuja mes por mes, con los años 2020 a 2026 abajo y «mg/L» en el eje; la raya punteada naranja «límite 0.5» está desde el inicio y en la esquina, el recorte del Gráfico 1 del oficio. La línea pasa el límite en 2023; en enero de 2026 llega a 3.62 (punto naranja) y termina en febrero con 3.01",
       mas="«el oficio del SIAPA» (los datos son del SIAPA; Tlajomulco nos entregó el oficio) y «lectura nuestra» en pantalla. 2 s menos, para la escena 20")
cambia("m03", que="Tres renglones grandes, uno cada 3 s, sobre la gráfica atenuada. Con el primero se marca la franja de 2020 a 2022, bajo 0.27; con el segundo, un punto naranja en cada uno de los 22 meses; con el tercero, un círculo en el 3.62", mas="ningún cambio de texto; build.py comprueba en el CSV el 0.27, los 22 de 32 meses con el margen de ±0.05 y el 3.62. Los puntos van en los 22 meses que pasan de 0.55 en nuestras dos lecturas del oficio (Gráfico 1, p. 5, y Figura 1, p. 2). La gráfica de /tlajomulco pinta 23 con su propia regla; «al menos 22» sigue siendo cierto")
cambia("m04",
       que="Los tres renglones del anexo del oficio, recortados como en /tlajomulco; el marcador amarillo pasa por las dos citas y después por «la antigüedad de la infraestructura, la cual data de 1956»",
       mas="ningún cambio de texto. Las dos citas coinciden con la imagen del recorte (tlaj-planta-4.png y -5.png); agrego el renglón siguiente, «data de 1956», que salió de la escena 20")
cambia("m05", que="Mapa del sur de la ZMG con los 7 puntos que el SIAPA dio con coordenadas; se encienden uno por uno con su número del oficio y arriba a la derecha entra su foto del anexo con el mismo número. Luego entra la cita de Tlajomulco; los puntos no cambian", mas="ningún cambio de texto. Sale «los puntos quedan en gris punteado»: la película no dice quién tiene razón. Las fotos van arriba a la derecha, con su número, para no tapar los puntos. Lo que Tlajomulco dice de otra descarga, al Arroyo Seco, queda como pregunta (p-vecino)")
cambia("m06",
       texto="La SGIA le dijo a la CEDHJ que, según la COPRISJAL, «el agua que salía de las plantas de tratamiento cumplía con todas las condiciones de calidad»<br><span class='que'>Así lo resume la Recomendación 10/2026, p. 43. En el texto de sus 191 páginas no aparece la palabra amoniaco.</span>",
       que="El resumen de la recomendación en una tarjeta de documento; marcador en la cita",
       mas="la cita no es de la CEDHJ: es su resumen de un oficio de la SGIA sobre muestreos de la COPRISJAL (/tlajomulco). «No aparece la palabra amoniaco» como lo dice la página; sin verificar hoy contra el PDF (p-cedhj)")
cambia("m07",
       texto="Pedimos al SIAPA los reportes de laboratorio del agua cruda y la tratada de la Planta 1, de julio a octubre de 2026. Su área de operación respondió:<br>«no se cuenta con documentales o archivos que contengan la información…»<br><span class='que'>Nos remitió a una página con análisis «realizados en las fuentes de abastecimiento», según su oficio.</span>",
       que="Los renglones del oficio UT/2475/2026, recortados como en /tlajomulco, con marcador amarillo en la frase",
       mas="dice qué pedimos como lo dice /tlajomulco, que respondió su área de operación («en esta área operativa», recorte tlaj-sin-registros-5.png) y adónde nos mandó: es su versión")
cambia("b27",
       texto="<b>El mismo oficio, dos respuestas</b><br>Tlajomulco nos entregó el DG-135/2026 con sus anexos el 24 de noviembre.<br>El SIAPA lo reservó el 26: dice que está vinculado con una carpeta de investigación de la FGR.<br>Ese día presentamos un recurso de revisión.",
       que="Dos tarjetas: a la izquierda, el membrete del oficio, el sello «entregado» y «Tlajomulco · 24 nov»; a la derecha, los renglones de la reserva del SIAPA (oficio UT/2628/2026) con marcador y «SIAPA · 26 nov». Sin decir que alguien miente: solo los dos hechos",
       mas="«completo» → «con sus anexos» (lo que dice /tlajomulco) y vuelve «dice que»: el vínculo con la FGR es lo que afirma el SIAPA")
cambia("b29",
       que="Teléfono dibujado; en la pantalla, un hueco gris con «Instagram» donde irá la captura del perfil @aguagdl.com.mx (pendiente, p-captura); al lado, el texto y el contador de correcciones")

cambia("b06", que="Retícula de 627 cuadros; 94 se pintan de naranja (15 %). Debajo, la leyenda «cada cuadro es una de las 627 colonias de la rotación»",
       mas="ningún cambio de texto; en pantalla, la leyenda de la retícula, para que se entienda sin voz. «De la rotación» es como lo dice la nota de Siker que cita /folleto («las 627 colonias que integran el programa de rotación del Siapa»)")
cambia("b07", que="Abajo se dibuja la regla de tiempo con «13 oct», «1 nov» y «3 dic»; un punto en el 13 oct con «1 · Avisos». Se queda hasta las pipas de Zapopan y se va cuando entra el mapa",
       mas="ningún cambio de texto; la regla ya no acompaña toda la película: se va con el mapa de Zapopan, que ocupa la pantalla, y no vuelve")
cambia("b09", que="Calendario «octubre de 2026» de la zona 6, del 8 al 22, con la letra de cada día; una raya en el 15 con «rotación»; los dos cortes (16 y 19) en cobalto; una barra naranja, llena del 8 al 22, se desvanece hacia la derecha. Leyendas: «corte de la zona 6 en el calendario» (cobalto) y «sin agua, según Mural» (naranja)",
       mas="ningún cambio de texto; en pantalla, las leyendas del calendario, para que se entienda sin voz")
cambia("b11", que="El teléfono se apaga; queda la frase sola, con la regla de tiempo abajo",
       mas="ningún cambio de texto; la regla de tiempo sigue abajo")
cambia("b16", que="Una columna de tarjetas de comentario genéricas: renglones grises sin texto legible, sin nombres ni fotos y sin la interfaz ni el logo de Facebook. Sube despacio; tres tarjetas se iluminan en amarillo y caen a una pila",
       mas="ningún cambio de texto; la nota de lo que se ve ya no dice «nombres tapados»: no hay nombres")
cambia("b20", que="El mapa se acerca a las 420 colonias con reportes y las colorea por días sin agua con la rampa roja de /reportes: «1–2 días», «3–6», «7–13» y «14 o más»; las que no dicen días van en gris azulado («sin días»)",
       mas="ningún cambio de texto; en pantalla, la leyenda de la rampa (los mismos cortes que /reportes: 1–2, 3–6, 7–13 y 14 o más)")
cambia("b24", que="Contador a 173; una barra se llena: 73 en cobalto, «terminadas», y el resto, «en proceso»",
       mas="ningún cambio de texto; en pantalla, las dos etiquetas de la barra")

for n, i in enumerate(ORDEN, 1):
    B[i]["n"] = n
    B[i]["img"] = f'<a href="previews/{i}.jpg" target="_blank"><img src="previews/{i}.jpg" width="1600" height="900" alt="Cuadro de la escena {n}" loading="lazy"></a>'
BEATS = [B[i] for i in ORDEN]

SUGS = [
    ("ok", "<b>¿Apruebas el guion v3?</b> Las imágenes ya son cuadros del borrador de la película, no bocetos. Con tu sí hago la película completa (menos de una hora de render) y te paso el MP4. Un cambio de texto después vuelve a pasar por ti."),
    ("p-porque", "<b>El porqué de la rotación (escena 20, nueva).</b> La propia página de la rotación dice que se dejó de usar el agua de la presa Las Pintas y el sistema antiguo de Chapala, «la fuente del agua de mala calidad», y que la rotación es solo para los hogares de la Planta 1. Liga lo que vivió la gente con los datos del amoniaco. Ojo: la página no habla de amoniaco, y la película no dice que el amoniaco cause la rotación. ¿Entra?"),
    ("p-logos", "<b>Logos de Oracle y Microsoft (escena 2).</b> Tres cosas, una sola vez: sin la escena de «sin patrocinios», dos logos de empresas junto a tu nombre pueden leerse como patrocinio; tu regla del 25 nov solo admite logos de los organismos públicos que nombra la película; y las dos empresas ponen reglas al uso de su marca (no las revisé). Si los quieres, ¿me das permiso de bajarlos de sus páginas oficiales (antes te digo archivo y tamaño) o me mandas tú los archivos? La otra opción es dejar solo el texto."),
    ("p-captura", "<b>Instagram (escena 29).</b> Sin sesión, Instagram tapa el perfil con «Regístrate / Inicia sesión», así que no saqué la captura. ¿Me mandas una captura del perfil desde tu teléfono? Mostrar la pantalla de una red va contra la regla de no usar interfaces de redes; tú decides. Si va, ¿recorto seguidores y seguidos?"),
    ("p-amoniaco", "<b>Cómo decir lo del amoniaco.</b> La gráfica es del agua cruda que llega a la planta, no del agua que sale ni de la llave; la SGIA le dijo a la CEDHJ que la que salía de las plantas cumplía, y el SIAPA no nos dio análisis de la tratada. En voz, sin «nos están dando agua con amoniaco». ¿Sí?"),
    ("p-mapa", "<b>Mapa de Zapopan (escena 19).</b> Cruzo las colonias de la lista con los polígonos del mapa del SIAPA: entran 5,986 de los 9,828 reportes; 1,936 no dicen colonia y los otros 1,906 nombran colonias que no encuentro en ese mapa. La lista no dice qué es su «Fecha» (parece la de registro), así que la barra dice «fecha en la lista», como /zapopan. ¿Así?"),
    ("p-cedhj", "<b>La CEDHJ (escena 25).</b> «cumplía con todas las condiciones de calidad» no es frase de la CEDHJ: es su resumen de un oficio de la SGIA sobre muestreos de la COPRISJAL, y la escena ahora lo dice así. Lo de «no aparece la palabra amoniaco» salió de una búsqueda en el texto del PDF (29 nov); páginas que sean solo imagen no se revisaron, y hoy no abrí el PDF. ¿Así?"),
    ("p-vecino", "<b>Otra descarga (escena 24).</b> En el oficio DAPIH/0127-01/2026, Tlajomulco escribió que una descarga al Arroyo Seco «proviene del municipio de San Pedro Tlaquepaque». No es una de las diez del canal Las Pintas, así que no la puse. ¿La agregamos?"),
    ("p-recortes", "<b>Lo que quité además de lo que pediste</b>, para darle tiempo a los resultados: la cita de Conciencia Pública, «Pedimos los documentos…» (ahora dentro de la escena 17) y el filtro de 5 reacciones. Tres citas de Ciudad Granja quedaron en una. La crisis pasó de ~1:10 a ~0:40, y datos y transparencia de ~2:00 a ~3:00. ¿Regreso alguna?"),
    ("p-formato", "<b>Formato.</b> MP4 1920×1080, 30 cuadros por segundo, sin audio, 4:40, solo la película. ¿Sí?"),
    ("p-orden", "<b>El orden.</b> Avisos el 13 de octubre, la primera solicitud el 16 y la búsqueda en Facebook el 20 (primera versión de publicaciones.json). La regla de tiempo de abajo lo muestra; las cuento como tres frentes, no como «primero, luego, después». ¿Sí?"),
    ("p-frase", "<b>Tu frase.</b> La escena 9 dice «Un aviso de corte no le sirve a quien ya no tiene agua». ¿Así lo dirías?"),
    ("p-94", "<b>94 colonias (escena 5).</b> El mismo balance de la CEA salió con otras cifras (Quadratín: 270 colonias y «728 registros»; Jalisco TV: 2 %). Uso las 94 de Siker, como la portada. ¿Así?"),
    ("p-3dic", "<b>El día del panel.</b> Según Crónica (18 nov), la tercera bomba entraría «entre el 2 y 3 de diciembre». Propongo volver a leer la página del SIAPA el 2 de diciembre y, si cambió, traerte la línea nueva para la escena 4 antes de volver a renderizarla. ¿Sí?"),
    ("p-cp", "<b>420 y 252 (escena 14).</b> Son las cifras de la portada, por colonia y código postal; por nombre y municipio son 414 y 250 (seis colonias con dos códigos postales). ¿Uso las de la página?"),
    ("p-fotos", "<b>Fotos (escenas 3 y 15).</b> Solo fotos de /fotos sin caras ni placas, con el crédito de cada fuente como lo pone /fotos. ¿Sí?"),
    ("p-antes", "<b>Antes de la rotación.</b> Ciudad Granja y algunos comentarios empiezan antes del 15 de octubre; las escenas 6 y 13 lo dicen en pantalla para no dar a entender que la rotación los causó. ¿Así?"),
    ("p-replica", "<b>Réplica.</b> Antes del panel podemos mandar preguntas al SIAPA (la reserva del DG-135, los análisis de la planta y el cambio de «2 a 3» a «3 a 4»), a Zapopan (las cisternas) y a la CEA (las 94 colonias). Los borradores están en cobertura-2026-11-29.md. ¿Los mandas?"),
]
SUGS = [{"id": i, "texto": t} for i, t in SUGS]

FONDO = ("Qué cambió en la v3: comparé cada línea de la v2 con los archivos del repositorio (commit e905f4d0), los recortes de documentos que publica /tlajomulco y las capturas de la página de la rotación. "
         "Corregí lo que decía de más o sin atribuir (escenas 3, 12, 13, 18, 19, 21, 25, 26 y 27; cada una dice «cambio v3» en su fuente y por qué), "
         "y cambié la escena 20: en vez de «655 colonias» dice por qué hay rotación, con las palabras de su propia página. "
         "Las imágenes ya no son bocetos: son cuadros reales del borrador de la película, salidos del mismo archivo que se va a renderizar; ábrelas para verlas grandes. "
         "Las escenas marcadas «cambio v3 · imagen» dicen lo mismo que en la v2: cambia lo que se ve (leyendas, el mapa de Zapopan de cerca, la regla de tiempo), y su fuente dice qué. "
         "Los huecos grises son lo que falta: los logos de la escena 2 y la captura de Instagram de la 29. "
         "Siguen pendientes la lectura de un verificador que no escribió el guion y verla sin sonido con alguien de fuera del proyecto.")

def js(name, val):
    return f"const {name} = " + json.dumps(val, ensure_ascii=False) + ";"

out = src
out = re.sub(r'const VERSION = ".*?";', 'const VERSION = "v3 · 30 nov 2026";', out, count=1)
out = re.sub(r'const FONDO = ".*?";\n', lambda m: js("FONDO", FONDO) + "\n", out, count=1)
i = out.index("const BEATS = "); j = out.index("\n", i)
out = out[:i] + js("BEATS", BEATS) + out[j:]
i = out.index("const SUGS = "); j = out.index("\n", i)
out = out[:i] + js("SUGS", SUGS) + out[j:]
rep = [
    (".vista svg { display: block; width: 100%; height: auto; border: 1px solid var(--line); border-radius: 3px; aspect-ratio: 16 / 9 }",
     ".vista img { display: block; width: 100%; height: auto; border: 1px solid var(--line); border-radius: 3px; aspect-ratio: 16 / 9; background: var(--line) }"),
    ("grid-template-columns: minmax(0, 1fr) 400px;", "grid-template-columns: minmax(0, 1fr) 480px;"),
    ("Cada escena trae a la derecha un boceto de lo que sale en pantalla.", "Cada escena trae a la derecha un cuadro del borrador de la película, tomado cerca del final de la escena."),
    ("<figcaption>Boceto de la escena ${b.n}</figcaption>", "<figcaption>Cuadro del borrador · escena ${b.n}</figcaption>"),
    ("${b.id.startsWith(\"m\") ? '<span class=\"nuevo\">nueva</span>' : \"\"}", "${/cambio v3/.test(b.fuente) ? (/ningún cambio de texto/.test(b.fuente) ? '<span class=\"nuevo\">cambio v3 · imagen</span>' : '<span class=\"nuevo\">cambio v3</span>') : \"\"}"),
]
for a, b in rep:
    assert out.count(a) == 1, a
    out = out.replace(a, b)
open(OUT, "w", encoding="utf-8").write(out)
print("escenas", len(BEATS), "preguntas", len(SUGS), "bytes", len(out.encode()))
