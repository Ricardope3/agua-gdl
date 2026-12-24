# Guadalajara en 3D, con el Simi bailando

Video de 67.5 s (1920×1080, 60 cuadros) del mapa de `/guadalajara-3d`, a partir de la página misma: nada está vuelto a dibujar. El Simi baila al compás de la cumbia y lleva los cortes. Pasa por el Centro, el tejuino frente a la Catedral, el jarabe junto a la Rotonda, Tlaquepaque, Zapopan, las casonas, la avenida Vallarta en un vocho y la avenida Chapultepec, donde anochece.

Lo pidió Ricardo el 24 de diciembre de 2026. El coche sale manejado; del juego no sale nada más (ni misiones, ni patrullas, ni marcador).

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

Un compás son 2.5 s (150 cuadros). Todo cae en un compás: al mover una toma se mueven también su letrero y su sonido.

## Lo que hay que saber

- **El baile va a 96 por minuto**; en la página va a 93.75. `chrome.mjs` cambia el pulso de .32 a .3125 s y escoge los pasos (`BAILE`).
- **Los Simis son los del mapa.** Que haya una farmacia ahí sale de OpenStreetMap; que tenga botarga es dibujo. El letrero no dice cuántos son, porque el mapa sigue sumando; `tomas.js` los llama por su lugar en la lista de `vida.json`.
- **Las casonas son dibujo**, inspiradas en las de la avenida Vallarta. Por eso el letrero dice «Casonas como las de antes» y no da nombre ni dirección.
- **Chrome puede perder la tarjeta de video** sin avisar y entrega cuadros negros. `captura.mjs` lo revisa cada 50 cuadros, tira la toma y la repite en un Chrome nuevo.
- **Una cámara que pasa por varios puntos no debe pasarse de ellos**: la primera grúa se metió unos cuadros en una pared.
- **El color se marca dos veces**: con `-color_primaries` y `-color_trc` solos, x264 dejó dos de las tres marcas vacías; `monta.mjs` las escribe con `h264_metadata`.
- **El coche no obedece si el juego lee el teclado**: `chrome.mjs` le quita esa lectura y carga sólo lo que hace falta para manejar.

## Créditos

- Mapa: © OpenStreetMap, Overture Maps, Google, Microsoft, INEGI, Setran, Meta y WRI.
- Música: "No Frills Cumbia" Kevin MacLeod (incompetech.com). Licensed under Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/). Se usan los compases 8 a 25 y del 72 al final, con efectos encima; al publicarlo hay que poner este crédito.
- Los efectos de sonido están hechos en `sonido.py`.
