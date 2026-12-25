# Guadalajara en 3D, con el Simi bailando

Video de 215 s (1920×1080, 60 cuadros) del mapa de `/guadalajara-3d`, a partir de la página misma: nada está vuelto a dibujar. El Simi baila al compás de un mariachi y lleva los cortes. Salen casi todos los lugares del menú de la página, con su nombre: el Centro y sus edificios, el Mercado San Juan de Dios (a pie, por el pasillo de la fruta), quince templos en tres columnas, Tlaquepaque, Tonalá y su tianguis (a pie), otros tres tianguis, las glorietas y los puentes del poniente, Zapopan, los agaves, las universidades, Andares, Los Colomos, la barranca, la presa El Ahogado, la potabilizadora de Miravalle, la marcha del 11 de octubre, la fiesta (mariachis, escaramuza, tastoanes, danzantes, los dos estadios y la afición), el Expiatorio de día y de noche, las casonas, Chapultepec, la Navidad y una posada. No salen, a propósito, Las Pintas y las plantas 2, 3 y 4: desde el aire se parecen a las que sí están.

Seis coches van por su calle con la misma cámara a un lado: el vocho en Vallarta, un sedán de los noventa en el puente Matute Remus, una camioneta de redilas en los Arcos del Milenio, un taxi en La Minerva, una combi en Javier Mina y el camión rojo bajo el viaducto de la Línea 3.

Lo pidió Ricardo el 24 de diciembre de 2026. Los coches salen manejados; del juego no sale nada más (ni misiones, ni patrullas, ni marcador). Versiones anteriores: con cumbia, commit `1bf56cfe`; 72.5 s, `d4403452`; 90 s, `3681730b`; 125 s, con las universidades, `3427c8d7`. El 25 pidió casi todos los lugares y la cultura, más coches con la vista del vocho, y caminar por un tianguis y por el mercado.

El video y las tomas no están en el repo: `~/Movies/agua-gdl/ciudad-3d-video/`.

## La versión vertical (TikTok)

2160×3840, 60 cuadros, los mismos 215 s, cortes y sonido. No es un recorte: `vertical.js` vuelve a encuadrar cada toma (abre el lente y aleja la cámara; las que no quedaron con la regla están en `AJUSTE`), las tres columnas son tres renglones y los letreros van arriba, porque TikTok tapa lo de abajo y la orilla derecha. No hay medida oficial de cuánto tapa: aquí se dejaron libres 320 px abajo y 120 a la derecha, de 1080×1920. Según [la guía de TikTok para desarrolladores](https://developers.tiktok.com/doc/content-posting-api-media-requirements) (vista el 25 de diciembre de 2026) se aceptan hasta 4096 px por lado, 60 cuadros, 4 GB y 10 minutos, según la cuenta.

```sh
node captura.mjs --vertical --dpr 1 --escala 1 --paso 37 --dir /tmp/prueba agave   # fotos para revisar
node captura.mjs --vertical --dir ~/Movies/agua-gdl/ciudad-3d-video/v6-tiktok/tomas   # las tomas, ya con su letrero, en HEVC de 10 bits
python3 sonido.py ~/Movies/agua-gdl/ciudad-3d-video/v6-tiktok   # el mismo sonido
node monta.mjs ~/Movies/agua-gdl/ciudad-3d-video/v6-tiktok --vertical   # no lleva letras.mjs
```

## Cómo se rehace

```sh
PORT=7177 npm run dev                 # la página; chrome.mjs la busca ahí, o donde diga BASE
node captura.mjs --paso 37 --dpr 1 --ancho 960 --alto 540 --dir /tmp/prueba agave   # unas fotos de una toma, para revisar
node captura.mjs --dir ~/Movies/agua-gdl/ciudad-3d-video/v6/tomas   # todas las tomas a ProRes; o sólo algunas: … arcos basilica (por su nombre completo)
python3 sonido.py ~/Movies/agua-gdl/ciudad-3d-video/v6   # la pista y los sonidos (necesita numpy)
node letras.mjs ~/Movies/agua-gdl/ciudad-3d-video/v6   # los letreros, con transparencia
node monta.mjs ~/Movies/agua-gdl/ciudad-3d-video/v6    # une todo; con --rapido, una prueba chica
```

| Archivo | Qué hace |
|---|---|
| `tomas.js` | la lista de tomas: en qué compás entra cada una, su letrero, su cámara, su coche y si es de noche |
| `pagina.js` | corre en la página: pone la cámara, camina el reloj, maneja el coche y manda los cuadros |
| `letreros.js` | qué dice cada letrero y cuándo, para las dos versiones |
| `vertical.js` | corre en la página con `--vertical`: el encuadre y los letreros de TikTok |
| `reloj.js` | detiene el reloj de la página para avanzar cuadro por cuadro |
| `chrome.mjs` | abre Chrome sin ventana y cambia, sólo ahí, tres archivos al vuelo; `web/` queda igual |
| `captura.mjs`, `letras.mjs`, `sonido.py`, `monta.mjs` | tomas, letreros, sonido y unión (la unión va por tramos: abrir las 110 tomas a la vez pide varios GB de memoria) |
| `fotos.mjs` | fotos sueltas para buscar encuadres |

Un compás del video son 2.5 s (150 cuadros): tres compases del jarabe, seis golpes. Cada toma trae su letrero en `t`, así que se mueven juntos; los sonidos de `sonido.py` van por compás y hay que moverlos a mano. Las tomas con `col` son una columna de un tercio de pantalla: entran un golpe después de la de su izquierda y van encima de las anchas.

## Lo que hay que saber

- **La música es una grabación de la calle y el tempo se mueve.** `sonido.py` tiene la lista de en qué segundo de la grabación cae cada compás del video y la estira apenas (4 %), sin cambiar el tono. Medido, los golpes caen a 10 ms o menos de los cortes. Las uniones van donde la pieza cierra una frase o calla. Para alargarla se repiten dos compases que el mariachi ya toca dos veces (95.47 a 100.65); se hallaron comparando las notas de cada compás con las de los demás. Para los 215 s la pieza va dos veces, como cuando el mariachi se regresa al principio.
- **De 42.85 a 79.88 la pieza cambia de ritmo** y no se pudo saber cuántos golpes trae: varias cuentas quedan igual de bien. Ahí cada corte va a un ataque fuerte de la grabación cercano a los 2.5 s, y la pista se acelera hasta 12 %. Medido en la pista final, casi todos esos cortes caen a 15 ms o menos de su ataque.
- **El mapa cambia entre una versión y otra.** Antes de reusar tomas viejas hay que comparar un cuadro de cada una con la página de hoy (`--paso 74` y ponerlos lado a lado): esta vez cambiaron la grúa, la Catedral y el jarabe.
- **Grabar todo son 110 tomas en tres procesos a la vez, unos 15 minutos.** Con los letreros al mismo tiempo la memoria se acaba: van después. **`letras.mov` pesa unos 10 GB** y cada compás de tomas unos 100 MB: revisar el disco antes de grabar.
- **`afftdn` atrasa el sonido 25 ms**; `sonido.py` se los quita. Cualquier filtro nuevo hay que medirlo contra el original.
- **El baile sigue al jarabe**: `chrome.mjs` cambia el pulso de .32 a 5/12 s y escoge los pasos (`BAILE`); cada paso dura ocho golpes.
- **Los campos de agave** son los que registra OpenStreetMap; las matas, los surcos y los jimadores son dibujo.
- **Los Simis son los del mapa.** Que haya una farmacia ahí sale de OpenStreetMap; que tenga botarga es dibujo. El letrero no dice cuántos son, porque el mapa sigue sumando; `tomas.js` los llama por su lugar en la lista de `vida.json`.
- **Las casonas son dibujo**, inspiradas en las de la avenida Vallarta. Por eso el letrero dice «Casonas como las de antes» y no da nombre ni dirección.
- **Chrome puede perder la tarjeta de video** sin avisar y entrega cuadros negros. `captura.mjs` lo revisa cada 50 cuadros, tira la toma y la repite en un Chrome nuevo.
- **La cámara gira alrededor de un punto que debe estar en la fachada.** La del Expiatorio está en y = 374, no en 385 (el punto de la vista de la página): con el otro, el rosetón se salía del cuadro al acercarse.
- **El mapa guarda 200 losas y un cuadro vertical alcanza a ver 202**: soltaba una y la volvía a pedir sin parar, y la espera de cada Simi pasaba del minuto. `chrome.mjs` sube el tope a 320 sólo para el video.
- **Alejar la cámara la mete en lo que haya detrás** (un muro, un poste, un árbol). Por eso casi todos los ajustes de `vertical.js` son `d: 1` o menos, con el lente más abierto.
- **Grabar en vertical fueron unos 13 minutos** (25 de diciembre de 2026) en tres procesos, y 7 GB de tomas. En los tianguis y mercados hay gente parada siempre en el mismo sitio: repetir la toma no los quita, mover el paso sí (`corre`).
- **Una cámara que pasa por varios puntos no debe pasarse de ellos**: la primera grúa se metió unos cuadros en una pared.
- **El color se marca dos veces**: con `-color_primaries` y `-color_trc` solos, x264 dejó dos de las tres marcas vacías; `monta.mjs` las escribe con `h264_metadata`.
- **La cámara de un coche (`junto`) va a siete metros**: más lejos se mete en la banqueta, en un barandal o en un puesto. `lado` cambia de carril y `s0` dice dónde empieza, para que no se atraviese otro coche ni un poste. El tránsito y la gente cambian en cada corrida: a veces un coche tapa al nuestro o alguien pasa frente a la cámara. Se graba dos o tres veces la misma toma, se ven completas y se escoge la limpia.
- **En una curva el coche sigue una línea de puntos (`via`)**, sacada de las calles del mapa (`__calles`).
- **A pie (`camina`)** la cámara da un paso por golpe de la música. Dentro del mercado la altura es la del piso de la nave (1530.12), no la del terreno.
- **El coche no obedece si el juego lee el teclado**: `chrome.mjs` le quita esa lectura y carga sólo lo que hace falta para manejar.

## Créditos

- Mapa: © OpenStreetMap, Overture Maps, Google, Microsoft, INEGI, Setran, Meta y WRI.
- Música: «Jarabe Tapatío / Mariachi», grabado por Lenguaverde en una calle de Oakland, California, el 20 de agosto de 2011: https://freesound.org/people/Lenguaverde/sounds/177304/ (CC0; no obliga a dar crédito, pero el video lo da). Se usa la copia de escucha que Freesound deja abierta (MP3); el archivo original pide cuenta.
- Los efectos de sonido están hechos en `sonido.py`.
