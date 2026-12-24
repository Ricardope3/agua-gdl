# Guadalajara en 3D, con el Simi bailando

Video de 90 s (1920×1080, 60 cuadros) del mapa de `/guadalajara-3d`, a partir de la página misma: nada está vuelto a dibujar. El Simi baila al compás de un mariachi y lleva los cortes. Pasa por el Centro, el tejuino frente a la Catedral, el jarabe junto a la Rotonda, Tlaquepaque, Zapopan (los Arcos, Centro Zapopan y los puestos de la Plaza de las Américas), los campos de agave, el Templo Expiatorio, las casonas, la avenida Vallarta en un vocho y la avenida Chapultepec, donde anochece; vuelve al Expiatorio encendido y termina sobre la ciudad de noche.

Lo pidió Ricardo el 24 de diciembre de 2026. El coche sale manejado; del juego no sale nada más (ni misiones, ni patrullas, ni marcador). Ese mismo día pidió cambiar la cumbia por mariachi y agregar los agaves; la versión con cumbia es el commit `1bf56cfe`. Luego pidió más Zapopan y el Expiatorio con detalle: son siete compases más; la versión corta es el commit `92898e46`.

El video y las tomas no están en el repo: `~/Movies/agua-gdl/ciudad-3d-video/`.

## Cómo se rehace

```sh
PORT=7177 npm run dev                 # la página; chrome.mjs la busca ahí
node captura.mjs --paso 37 --dpr 1 --ancho 960 --alto 540 --dir /tmp/prueba 14   # unas fotos de una toma, para revisar
node captura.mjs                      # todas las tomas a ProRes; o sólo algunas: node captura.mjs 09 10
python3 sonido.py ~/Movies/agua-gdl/ciudad-3d-video   # la pista y los sonidos (necesita numpy)
node letras.mjs                       # los letreros, con transparencia
node monta.mjs                        # une todo; con --rapido, una prueba chica
```

| Archivo | Qué hace |
|---|---|
| `tomas.js` | la lista de tomas: en qué compás entra cada una, su cámara y si es de noche |
| `pagina.js` | corre en la página: pone la cámara, camina el reloj, maneja el coche y manda los cuadros |
| `reloj.js` | detiene el reloj de la página para avanzar cuadro por cuadro |
| `chrome.mjs` | abre Chrome sin ventana y cambia, sólo ahí, dos archivos al vuelo; `web/` queda igual |
| `captura.mjs`, `letras.mjs`, `sonido.py`, `monta.mjs` | tomas, letreros, sonido y unión |
| `fotos.mjs` | fotos sueltas para buscar encuadres |

Un compás del video son 2.5 s (150 cuadros): tres compases del jarabe, seis golpes. Todo cae en un compás: al mover una toma se mueven también su letrero y su sonido.

## Lo que hay que saber

- **La música es una grabación de la calle y el tempo se mueve.** `sonido.py` tiene la lista de en qué segundo de la grabación cae cada compás del video y la estira apenas (4 %), sin cambiar el tono. Medido, los golpes caen a 10 ms o menos de los cortes. Las cuatro uniones van donde la pieza cierra una frase o calla. Para alargarla se repiten dos compases que el mariachi ya toca dos veces (95.47 a 100.65); se hallaron comparando las notas de cada compás con las de los demás.
- **`afftdn` atrasa el sonido 25 ms**; `sonido.py` se los quita. Cualquier filtro nuevo hay que medirlo contra el original.
- **El baile sigue al jarabe**: `chrome.mjs` cambia el pulso de .32 a 5/12 s y escoge los pasos (`BAILE`); cada paso dura ocho golpes.
- **Los campos de agave** son los que registra OpenStreetMap; las matas, los surcos y los jimadores son dibujo.
- **Los Simis son los del mapa.** Que haya una farmacia ahí sale de OpenStreetMap; que tenga botarga es dibujo. El letrero no dice cuántos son, porque el mapa sigue sumando; `tomas.js` los llama por su lugar en la lista de `vida.json`.
- **Las casonas son dibujo**, inspiradas en las de la avenida Vallarta. Por eso el letrero dice «Casonas como las de antes» y no da nombre ni dirección.
- **Chrome puede perder la tarjeta de video** sin avisar y entrega cuadros negros. `captura.mjs` lo revisa cada 50 cuadros, tira la toma y la repite en un Chrome nuevo.
- **La cámara gira alrededor de un punto que debe estar en la fachada.** La del Expiatorio está en y = 374, no en 385 (el punto de la vista de la página): con el otro, el rosetón se salía del cuadro al acercarse.
- **Una cámara que pasa por varios puntos no debe pasarse de ellos**: la primera grúa se metió unos cuadros en una pared.
- **El color se marca dos veces**: con `-color_primaries` y `-color_trc` solos, x264 dejó dos de las tres marcas vacías; `monta.mjs` las escribe con `h264_metadata`.
- **El coche no obedece si el juego lee el teclado**: `chrome.mjs` le quita esa lectura y carga sólo lo que hace falta para manejar.

## Créditos

- Mapa: © OpenStreetMap, Overture Maps, Google, Microsoft, INEGI, Setran, Meta y WRI.
- Música: «Jarabe Tapatío / Mariachi», grabado por Lenguaverde en una calle de Oakland, California, el 20 de agosto de 2011: https://freesound.org/people/Lenguaverde/sounds/177304/ (CC0; no obliga a dar crédito, pero el video lo da). Se usa la copia de escucha que Freesound deja abierta (MP3); el archivo original pide cuenta.
- Los efectos de sonido están hechos en `sonido.py`.
