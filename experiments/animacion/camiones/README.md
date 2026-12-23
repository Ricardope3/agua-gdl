# Camiones de Guadalajara, prueba de 10 segundos (23 dic 2026)

Un miércoles de 5:00 a 7:12 según el horario oficial, sobre la ciudad de /guadalajara-3d. Prueba local: no está publicada. El video se hizo con el visor de antes del papel recortado;
los ganchos de `servidor.mjs` siguen entrando en el de hoy, pero no se ha vuelto a hacer el video con él. La capa «Transporte» de la página salió de aquí.

- `horario.py GTFS AAAAMMDD SALIDA.json`: del GTFS a viajes (4:00 a 9:00, solo la zona metropolitana).
- `servidor.mjs VIAJES.json`: http://localhost:7155. Lee el visor de `web/` y le agrega los ganchos en memoria; si el visor cambia y un gancho no aparece una sola vez, falla.
- `camiones.js`: reloj, cámara, camiones y letras. `__cuadro(s)` pinta el segundo s, siempre igual.
- `rueda.mjs SALIDA URL --s 0,5,9` (cuadros sueltos) o `--de 0 --a 99` (una parte).

```sh
unzip datos/setran-gtfs-2026-12-14.zip -d datos/gtfs
python3 -I horario.py datos/gtfs 20261209 datos/viajes.json
node servidor.mjs datos/viajes.json
```

## Datos

GTFS de SETRAN, archivos del 14 dic 2026: <https://files.mobilitydatabase.org/mdb-3632/latest.zip> (el enlace de SETRAN es <https://ualabee.com/api/v3/cities/35/gtfs-feeds/public>). No declara licencia: resolverlo antes de publicar. El de marzo de 2024 (mdb-2366) está vencido.

Límites:
- Son viajes programados, no posiciones reales. El tiempo real existe en apps de Ualabee y SITEUR, pero no como dato abierto.
- El horario pone unos 5,000 viajes a la vez a las 7:12. La prensa habla de 4,500 unidades en todo Jalisco (marzo de 2026). No sabemos por qué no cuadra: la pantalla dice «viajes en curso», nunca «camiones en la calle».
- Se descartan los viajes con velocidad media imposible (menos de 5 o más de 70 km/h): 684 de 18,108 en la ventana.
- De cerca los camiones se dibujan más grandes que su tamaño real, y con los colores de la clave, no los suyos.
- La salida del sol (7:19 el 9 de diciembre) es un cálculo aproximado.
