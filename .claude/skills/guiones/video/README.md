# Video de la serie «Día N»

Estas herramientas arman cada episodio vertical (1080×1920, 30 cuadros por segundo). Juntan las tomas del iPhone con gráficas, citas y recortes de documentos. Tú escribes un archivo `episodio.json`, y `armar.py` corta los silencios, quita el fondo cuando hace falta, dibuja los gráficos, empareja el volumen y entrega un `.mp4` listo para TikTok o Reels.

Ricardo revisa los resultados: las pruebas solo miden números.

**El estilo de la serie es `"fondo": "foto"`** (Ricardo lo eligió el 21 dic 2026): pocas palabras en Helvetica clara, abajo a la izquierda, sobre una sombra suave. Cuando su propio fondo no se ve (modos recorte y completo), detrás van las fotos y los videos que él escoge, uno tras otro y con el grano «Talavera suave», o el mapa pintado de la ciudad, sin filtro ni grano. Cuando sale él, también pueden taparlo un rato. Nada de tarjetas ni letras gigantes. Se escribe en minúsculas normales, no en mayúsculas. Lo dibuja `plantillas/foto.html`; sus medidas y colores están en las tablas del principio.

Quedan dos fondos de antes, que la serie ya no usa: liso y de agua (`"fondo": "agua"`): claro arriba, donde van los textos, y agua con luz abajo. El agua es nuestra: sale de fórmulas, en `plantillas/agua.js`. No usa láminas, cuadros ni recortes de los videos que inspiraron el estilo, que son obra de otra persona.

## Grabar con el iPhone

- Ajustes › Cámara › Grabar video: **1080p a 30 cps**.
- Ajustes › Cámara › Grabar video › **Video HDR: desactivado**. Si se queda prendido, el armado lo pasa a color normal, pero los tonos quedan menos fieles.
- Una pared lisa detrás y la luz de frente: una ventana o una lámpara delante de ti, nunca detrás.
- Encuadre de la cintura para arriba, con aire sobre la cabeza.
- El teléfono fijo (en un tripié o apoyado) y vertical.
- Un clip por bloque, en el orden del guion.
- Un segundo callado antes y después de hablar. El armado corta esos silencios solo.

## Carpetas

```
~/Movies/agua-gdl/serie-dia/dia-01/
  episodio.json
  tomas/      los clips del día, en orden: el primer bloque que usa toma lleva el primer video, y así
  .cache/     lo que el armado guarda para no repetir trabajo; se puede borrar
~/Movies/agua-gdl/serie-dia/dia-01.mp4    el episodio terminado
```

El `episodio.json` también puede vivir junto al guion, para que quede en git con él; entonces lleva escritos `tomas` y `salida` con sus rutas en `~/Movies`, y en `historia`, el nombre del guion sin su número. Así están los de la serie, en `~/agua-gdl/research/serie-dia-2026-12-20/graficos/dia-NN/`. Las tomas y los videos nunca van a un repositorio.

Las tomas se ordenan por nombre como las ordena una persona (`IMG_8` va antes de `IMG_10`). Se ignoran los archivos que no son video (como los `.AAE` del iPhone) y los ocultos (como los `._` que deja una memoria USB). Un bloque con `"toma": "IMG_1234.MOV"` usa ese archivo y de todos modos ocupa su lugar en el orden.

## Comandos

Antes de armar, revisa el plan: bloques, qué toma lleva cada uno, dónde corta, qué fotos y videos salen (si son varios o te tapan un rato, también de qué segundo a qué segundo) y cuánto dura todo. Necesita las tomas. No dibuja nada.

```bash
python3 ~/agua-gdl/.claude/skills/guiones/video/armar.py ~/agua-gdl/research/serie-dia-2026-12-20/graficos/dia-01/episodio.json --plan
```

Armar el episodio:

```bash
python3 ~/agua-gdl/.claude/skills/guiones/video/armar.py ~/agua-gdl/research/serie-dia-2026-12-20/graficos/dia-01/episodio.json
```

Otras formas:

- `--solo gancho`: arma un solo bloque en `dia-01.gancho.mp4`.
- `--rapido`: una máscara más tosca y un codificador más rápido, para borradores. También deja pasar las fotos de muestra, y dice en qué bloques falta que Ricardo escoja; mientras falte alguno, el archivo se llama `dia-01.prueba.mp4`, para que nadie lo tome por el video terminado.
- `--kit`: además deja en `dia-01-kit/` (`dia-01.prueba-kit/` si es ese borrador) las capas de cada bloque, para retocar en CapCut o DaVinci: los gráficos en ProRes 4444 con transparencia; en los bloques recorte, tu figura sin fondo, también en ProRes 4444; y en cada bloque con toma, la toma ya cortada (H.264, audio en estéreo); con el estilo de foto, también cada foto y cada video con su grano (en `.mp4`; en `.jpg`, la foto que está quieta), y el mapa como se pintó. En un bloque completo esa toma solo da la voz: el episodio no muestra su imagen.
- `--vistas CARPETA`: deja un cuadro quieto y chico (540×960) de cada bloque, para ver el episodio antes de grabar. Es un cuadro del video: la foto sale tan cerca como va en ese segundo y el video, en el cuadro que le toca, igual que en Taller. Si el bloque lleva varias fotos, deja una vista más por cada una que no haya salido. No necesita las tomas: donde vas tú pone una silueta. Cada bloque necesita su `estimado`. También escribe `vistas.json`, con el bloque y el segundo de cada cuadro y las huellas del `episodio.json` y del `fotos.json`, para que la página de lectura sepa si las vistas son de otra versión, y la carpeta donde está lo que Ricardo escogió.
- `--ficha`: no arma nada; escribe en JSON lo que Taller necesita para enseñar cada toma (sus gráficos, sus fotos y sus videos, y si son de muestra).
- `--ubicar documento.pdf 19 "frase"`: da la caja de una frase en la página 19 para usarla en `resaltar`. La busca renglón por renglón; si la frase ocupa dos, con `"*"` salen todos los renglones de la página con su caja. Solo da cajas. La cita se copia leyendo la página, nunca de lo que lee la máquina.

Probar las herramientas (mide números, no mira imágenes):

```bash
zsh ~/agua-gdl/.claude/skills/guiones/video/pruebas/probar.sh
```

Con nombres detrás corre solo esas partes: `probar.sh foto elegidas` (piezas, cortes, vigilante, agua, foto, foto_acerca, elegidas, historia, videos, varias, mapa, mapa_vistas, episodio). Para correr varias a la vez, dale a cada una su carpeta con `PRUEBAS_DIR=` delante.

Para medir también la máscara, ponle `CLIP_PERSONAS=/ruta/a/un/video-con-gente.mp4` delante.

Al volver a armar, solo se rehace lo que cambió: si corriges un texto, se vuelve a dibujar y componer ese bloque; los demás salen de `.cache/` y solo se repite la unión final.

Los gráficos y las fotos que se acercan se dibujan hasta de tres en tres (`GUIONES_A_LA_VEZ=1` delante del comando los dibuja uno por uno). Las fotos que se acercan alargan el primer armado: el Día 1, con siete, pasó de 3 min 38 s a 6 min 40 s, con la computadora ocupada en otras cosas (22 dic 2026). El agua se dibuja una sola vez en la computadora y sirve para todos los episodios: son 300 cuadros por modo, unos 140 MB en total, en `~/Library/Caches/guiones-video/agua/`.

Si ffmpeg deja de avanzar 90 s en cualquier paso, `armar.py` lo detiene y dice qué paso era y dónde está su registro, en vez de quedarse esperando. El dibujo de los gráficos se detiene solo si Chrome no responde en 60 s; preparar, pdftoppm y sips no tienen límite. Con Ctrl-C o un `kill`, `armar.py` primero le pide al programa en curso que termine, para que cierre lo suyo, y a los 5 s lo detiene a la fuerza.

## Los tres modos

- **yo**: tu toma a pantalla completa, con un acercamiento lento opcional (`zoom`). Los gráficos van encima: con el estilo de foto, letras claras sobre una sombra; con los otros, en tarjetas con fondo propio. Con el estilo de foto, las fotos y los videos que él escoja lo tapan un rato mientras sigue hablando.
- **recorte**: los gráficos llenan la pantalla. Tu figura, sin fondo, aparece abajo al centro. Los gráficos se quedan entre y = 260 y y = 1000 para no taparte (y = 940 con fondo de agua, para que no los salpique). Con el estilo de foto van abajo, sobre la sombra que cubre tu pecho, y nunca llegan a tu cara.
- **completo**: solo gráficos, con el audio de la toma. Si el bloque no tiene toma y sí `duracion`, va en silencio. Así salen el cierre y las fotos.

Los cortes entre bloques son secos. `"transicion": "fundido"` hace que el bloque entre desde negro en un cuarto de segundo.

En pantalla se respetan los márgenes de TikTok: nada importante en los 260 px de arriba, los 420 de abajo ni los 190 de la derecha.

## El archivo del episodio

Un ejemplo con todos los tipos está en `ejemplo/episodio.json`.

```json
{"dia": 1, "titulo": "…", "historia": "circulo-vicioso",
 "tomas": "~/Movies/agua-gdl/serie-dia/dia-01/tomas",
 "salida": "~/Movies/agua-gdl/serie-dia/dia-01.mp4",
 "bloques": [ … ]}
```

Las rutas pueden empezar con `~`. Si una ruta es relativa, cuenta desde la carpeta del `episodio.json`. Sin `salida`, el episodio queda junto a la carpeta del día, como en el dibujo de arriba (`serie-dia/dia-01.mp4`).

Con `"fondo": "foto"` junto a `dia`, todo el episodio lleva el estilo de la serie, y cada bloque recorte o completo necesita su `foto` o su `mapa`. **Lo que sale en pantalla lo escoge Ricardo en Taller** (22 dic 2026), toma por toma: de lo que ya se juntó para ese tema (`material.json`, junto a los guiones) o de lo suyo. Ahí también decide cuándo entra cada foto o video, lo encuadra y le escribe su letrero. La `foto` del episodio es solo de muestra, para las vistas mientras él escoge: que diga lo mismo que el bloque, sin caras ni placas. La parte de abajo, donde van las letras, va oscura o tranquila: una foto con letreros grandes ahí se pelea con el texto. Una foto de la casa de alguien no ilustra el caso de otra persona.

Cada foto se acerca despacio mientras está en pantalla, de su encuadre a 1.06 veces ese encuadre y hacia el centro del cuadro; el grano se queda quieto encima, siempre del mismo tamaño. Con `"zoom": [1, 1]` en el bloque, las que van de fondo se quedan quietas; las que te tapan a ti o al mapa se acercan siempre. Un video corre sin su sonido, con el mismo grano y con la luz medida en su primer cuadro. Si está en HDR, como los que graba el iPhone, primero lo pasa a color normal el convertidor de Apple (`avconvert`); si no, saldría lavado. Hay formatos que ese convertidor no abre, como VP9: entonces el armado se detiene y dice cuál es el video. Lo ya dibujado se guarda en la caché del día.

Lo que él escoge queda en la carpeta de su historia, `~/Movies/agua-gdl/serie-dia/fotos/<historia>/`: los archivos y `fotos.json`, que Taller escribe y este programa lee. La historia es el nombre del guion sin su número (`guion-dia-06-los-tanques.md` es `los-tanques`), y el episodio la dice en `historia`. Un episodio sin guion ni `historia` los lleva junto a sus tomas, en `fotos/`; con `"fotos": "…"`, el episodio dice otra carpeta. No pases nada de esto al `episodio.json`.

Cuando un Día cambia de número, sus fotos se quedan donde están. Lo que cambia de nombre, a la vez, es el guion y la carpeta de su episodio (`graficos/dia-NN/`), y en su `episodio.json` se corrigen `dia`, `tomas`, `salida` y los letreros «Día N de hablar…». Si algo se queda con el número de antes, el armado se detiene y Taller lo dice, para no ponerle a un Día las fotos o el número de otro. Las tomas ya grabadas también se pasan a la carpeta del número nuevo: de esas nadie avisa, porque el armado no sabe de qué historia son.

```json
{
  "1-gancho": [{ "archivo": "hoyo.mp4", "desde": 3.5, "entra": 0.3, "sale": 0.6, "letrero": "Miravalle, septiembre de 2026" }],
  "3-necesidad": { "archivo": "img-1234.jpg", "zoom": 1.4, "x": 0.2, "y": 0.5, "letrero": "Tesistán, diciembre de 2026" },
  "4-cobran": [{ "archivo": "fuga.mp4" }, { "archivo": "presa.jpg", "entra": 0.55 }],
  "5-avisaron": { "muestra": "../../fotos/f303ad23b1d8.jpg" }
}
```

- Una toma lleva una sola (un objeto) o varias (una lista, en el orden en que salen). Una lista vacía es una toma que él dejó sin nada, para que no le toquen las de otra que ya no está.
- `archivo` es una foto o un video de esa carpeta; `muestra`, que decidió quedarse con la del episodio (la ruta va igual que en `foto`; si el episodio luego trae otra, ya no cuenta). Uno de los dos, no ambos. `zoom`, `x` y `y` son los de `foto`: el encuadre con el que empieza. Cuánto se acerca lo dice el `zoom` del bloque, en `episodio.json`, y vale para todas las que van de fondo.
- `entra` y `sale` dicen en qué parte de la toma, de 0 a 1: así siguen en su lugar cuando él graba y la toma dura otra cosa. `entra` va en todas o en ninguna (la primera de un bloque recorte o completo nunca la necesita); sin ella, se reparten parejo. Si unas la llevan y otras no, como pasa cuando en una toma con fotos de fondo ahora sales tú, también se reparten parejo, y el armado lo avisa.
- En recorte y completo van una tras otra, sin huecos: la primera empieza con la toma, y cada una se quita cuando entra la siguiente (ahí `sale` no cuenta). En los bloques yo, y sobre el mapa, lo tapan un rato: entre una y otra puede verse él, o el mapa, y ahí ninguna hace falta. Si no dicen cuándo, van del 30 al 75 % de la toma, para que abra y cierre con su cara.
- `desde` es el segundo en el que empieza un video. Si se acaba antes de que se quite, se queda en su último cuadro, y el armado lo avisa.
- `letrero` es lo que se lee chico arriba de la foto, en uno o dos renglones, y entra y sale con ella. Sin él, una suya va sin letrero y una de muestra conserva el del episodio; `""` lo quita. El de la foto de muestra es el gráfico `dia` del bloque que no sea el título de la serie, y se va con ella. Cuenta como título «Día N», solo o seguido de «de hablar…»; «Día 12 de noviembre» ya es un letrero. Cada foto lleva uno: con dos, el programa se detiene. El título sale en el mismo lugar: si el bloque lleva una sola foto de fondo, con los dos avisa; si lleva varias, o te tapan un rato, el título se quita mientras se ve un letrero.
- `de` dice de qué pieza de `material.json` salió. Solo lo usa Taller.
- Si cambia el `id` de un bloque, lo que lleva se va con la toma que se sigue llamando igual y, si no hay, con la del mismo número. Lo que se queda sin toma no se usa. Las dos cosas se avisan.
- Mientras a un bloque recorte o completo le falte que él escoja, el video no se termina: el armado se detiene y nombra los bloques. `--vistas` sigue con la foto de muestra, y también `--plan` y `--rapido` si ya están las tomas; los tres lo dicen. Un bloque sin foto de muestra, sin mapa y sin nada escogido los detiene a todos: solo Taller lo abre.
- Si a una que escogió no le queda ningún momento en la toma, no sale, y el armado lo avisa.
- Una imagen no llena la pantalla más de 10 segundos sin que entre nada (`.claude/rules/youtube.md`): si pasa, el armado avisa entre qué segundos. En recorte no lo cuenta, porque ahí se mueve él.

**El mapa pintado de la ciudad va en `mapa`, nunca en `foto`.** Es para ríos, arroyos, canales, presas, plantas y árboles. Sale tal como se pintó, sin el filtro, el grano ni la sombra de las fotos (Ricardo, 21 dic 2026): solo lleva un velo suave detrás de las letras, mientras se ven. En `completo` salen los nombres de los lugares que caben, y si uno a la vista no sale dice por qué; en `recorte`, donde tu figura tapa el centro, solo los que pidas, y avisa si alguno cae sobre ella. Si el mapa llega en `foto`, el programa se detiene y lo dice. Al terminar escribe el crédito, que va en la publicación; un vuelo no lo trae, y lo avisa. Las vistas que hay, y cómo pintar otra: `experiments/animacion/terreno-pintado/README.md`.

Con `"fondo": "agua"` junto a `dia`, todo el episodio lleva agua; con `"fondo"` en un bloque, solo ese. El agua sigue donde iba al pasar de un bloque a otro, así que no brinca en los cortes. En los bloques yo el fondo es tu toma: de la marca del agua solo llegan los colores y las letras.

### Bloque

| Campo | Qué es |
|---|---|
| `id` | Nombre corto y único: `gancho`, `cifra`, `cierre`. |
| `modo` | `yo`, `recorte` o `completo`. |
| `toma` | Archivo de la carpeta de tomas. Si va `null`, se usa el siguiente video en orden. |
| `desde`, `hasta` | Segundos de la toma que se usan. Si van `null`, se corta del inicio de la voz menos 0.15 s al final de la voz más 0.30 s. |
| `duracion` | Solo para bloques sin toma: cuántos segundos duran (van en silencio). |
| `zoom` | `[1.0, 1.06]`: acercamiento lento de lo que va detrás, del primer valor al segundo. En modo yo es tu toma, y si no se da no se acerca. En recorte y completo es cada foto, contando desde su encuadre y en el rato que está en pantalla: si no se da va de 1 a 1.06, y con `[1, 1]` se quedan quietas. Un video, el mapa y las fotos que te tapan a ti o al mapa no lo usan; con el mapa, avisa. |
| `transicion` | `null` (corte seco) o `"fundido"`. |
| `persona` | Opcional, modo recorte: qué parte del alto ocupa tu figura (0.62 si no se da; 0.9 con el estilo de foto). |
| `fondo` | `"foto"`, `"agua"` o `"liso"`. Si no se da, el del episodio (liso si tampoco). |
| `foto` | Con `"fondo": "foto"`, en recorte y completo: la foto de muestra, mientras Ricardo escoge en Taller las que van. Su ruta, o `{"archivo": "…", "zoom": 1, "x": 0.5, "y": 0.5}`. `x` y `y` dicen qué parte se ve (0 es la orilla izquierda o de arriba, 1 la otra). Es el encuadre con el que empieza; cuánto se acerca lo dice el `zoom` del bloque. |
| `mapa` | En lugar de `foto`: el nombre de una vista (`"ciudad"`), o `{"vista": "ciudad", "zoom": 1, "x": 0.5, "y": 0.5, "nombres": ["Río Atemajac", {"nombre": "Presa de las Pintas", "t": "40%"}]}`. Las vistas de la ciudad salen nítidas hasta `zoom` 2; `canal` y `acueducto`, solo en 1: si te pasas, avisa. `nombres` dice cuáles salen (`[]`, ninguno) y `t`, desde cuándo. También puede ser un vuelo del mapa en `.mp4`, vertical y sin más datos: corre desde su principio y, si la voz dura más, se queda en el último cuadro. |
| `estimado` | Segundos que calcula el guion. Solo lo usan las vistas; al armar manda la toma. |
| `vista` | Qué momento muestra la vista: segundos, `"40%"` o una lista (una vista por cada uno). Si no se da, 0.4 s antes del final. |
| `graficos` | Lista de gráficos del bloque. |

### Gráficos

Los tiempos van en segundos desde el inicio del bloque, ya cortado, o en parte del bloque (`"40%"`). El porcentaje sirve mientras no hay tomas: se acomoda a lo que dure la tuya. Todos los gráficos aceptan:

- `entra`: cuándo empieza a aparecer (0 si no se da); tarda 0.45 s en verse entero. Con `-0.5` o menos ya está entero desde el primer cuadro, y sus animaciones (barras que crecen, cifras que ruedan) van igual de adelantadas.
- `sale`: cuándo se va. Si no se da, se queda hasta el final del bloque.
- `pos`: opcional. En modo yo: `arriba`, `centro`, `abajo` o `completa`. En los otros dos, un `letrero` con `"pos": "agua"` queda parado sobre la línea del agua. El estilo de foto no lo usa: todo sube desde abajo a la izquierda.

Si dos gráficos coinciden en el tiempo, se apilan sin encimarse. El texto se encoge hasta un mínimo y nunca se sale de su lugar; si ni así cabe, o si una palabra queda cortada en la orilla, el armado escribe una línea que empieza con «aviso:». Un armado limpio no escribe ninguna.

| Tipo | Campos |
|---|---|
| `dia` | `texto` («Día 1 de hablar sobre el agua en Guadalajara»). Sin texto dice «Día N». Con otra cosa es el letrero de la foto de muestra: dónde y cuándo se tomó. En un bloque yo o con mapa habla de lo que se ve ahí, y se quita mientras una foto lo tapa. |
| `cita` | `texto` tal cual lo dice la fuente (las comillas «» se ponen solas) y `fuente`: «Quién · dónde · fecha, p. N». |
| `oficio` | `pdf`, `pagina`, `recorte` (la parte de la página que se ve), `resaltar` (cajas que se marcan como con plumón, una tras otra), `tapar` (cajas que se cubren con un color sólido, para datos personales), `fuente` y `zoom` (si no se da, la hoja se acerca despacio de 1 a 1.06; con `[1, 1]` se queda quieta). |
| `barras` | `titulo`, `unidad`, `datos` (`[["2018", 457.7], …]`), `resaltar` (las claves en azul fuerte), `etiquetas` (`{"2019": "−32.6 %"}`, en rojo sobre la barra), `tramo` (`{"de": "2019", "a": "2025", "texto": "…", "t": "70%"}`, una llave bajo esos años que sale en su segundo `t`) y `fuente`. |
| `numero` | `valor` («25.63 %», rueda hasta la cifra), `texto` y `fuente`. |
| `texto` | `texto`. Con `"estilo": "titulo"` sale en cursiva grande. |
| `letrero` | `texto` corto (de una a cinco palabras) en letras gigantes llenas de agua, y `fuente`. `nivel`: `[1, 0.1]` las vacía durante el bloque y `[0, 1]` las llena. |
| `imagen` | `archivo` (jpg, png o heic), `recorte`, `fuente` y `zoom`, como en `oficio`. |
| `ciclo` | `pasos` (de 2 en adelante; las flechas cierran la vuelta en rojo) y `fuente`. Salen uno tras otro cada `paso` segundos (opcional). Para que cada uno salga cuando lo dices: `{"texto": "…", "t": "40%"}` en lugar del texto, y `cierra` para la última flecha. |
| `linea` | `filas`: `{"t": 0, "anio": "2019", "texto": "…"}`. Cada fila se enciende en su segundo `t`. |
| `cierre` | `texto` y `dia` (si no se da, se toma el del episodio). Abajo dice aguagdl.com. |

En `barras` y `numero`, `"relleno": "agua"` llena de agua la cifra o las barras (las que no se resaltan van más pálidas). El estilo de foto ignora `relleno` y `nivel`; ahí el `letrero` es una frase corta en letra más grande, las barras van acostadas y el `ciclo` es una lista con una línea que baja y regresa al primer paso. Un paso cuyo `t` queda después de que se va el gráfico no aparece.

Las cajas de `recorte`, `resaltar` y `tapar` son fracciones de la página, con el origen arriba a la izquierda: `[x0, y0, x1, y1]`, de 0 a 1. Una caja de `resaltar` también puede ser `{"caja": [...], "t": 2.5}` para marcarla en un segundo exacto.

Las páginas del PDF se pasan a imagen a 200 ppp tal como son: las cajas negras de testado del documento se quedan, y el armado nunca mira debajo de ellas. `tapar` solo agrega cajas encima.

## Qué hace cada archivo

- `armar.py`: lee el episodio, corta, compone y une. Solo usa la biblioteca estándar de Python.
- `preparar.swift`: endereza la toma, la pasa a 1080×1920 a 30 cps en color normal y saca la máscara de la persona con Vision.
- `capturar.mjs`: dibuja los gráficos cuadro por cuadro con Chrome sin ventana. `chrome.mjs` abre y cierra ese Chrome.
- `plantillas/plantilla.html`: cómo se ven y se mueven los gráficos, con los colores y letras del sitio.
- `plantillas/foto.html`: el estilo de la serie, y los nombres y el velo del mapa pintado. `plantillas/grano.js` y `grano.html` ponen el grano a las fotos y a los videos; Taller usa las mismas. `grano.mjs` los guarda: `node grano.mjs FOTO SALIDA.jpg ZOOM X Y`, los cuadros del acercamiento con `node grano.mjs FOTO CARPETA ZOOM X Y CUADROS DE A`, o los de un video ya sacados a JPG con `node grano.mjs CARPETA CARPETA ZOOM X Y`.
- `plantillas/agua.js` y `agua.html`: el agua, calculada en la tarjeta gráfica; `agua.mjs` guarda su vuelta de 10 s, que se repite sin costura. Regla del movimiento: las manchas se mueven cada una por su cuenta; si toda el agua se dobla junta, parece gelatina.
- `ubicar.swift`: busca una frase en la imagen de una página y da su caja.
- `pruebas/`: las pruebas numéricas y un PDF de prueba que se genera solo.

Hace falta ffmpeg, pdftoppm (poppler), Node 22 o más nuevo, Google Chrome y las herramientas de línea de comandos de Xcode (`swiftc`). Las piezas en Swift se compilan solas la primera vez y se guardan en `~/Library/Caches/guiones-video/`.
