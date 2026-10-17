Sitio estático de aguagdl.com, sin paso de build. `index.html` es la página de inicio.

Publicado en https://aguagdl.com con Cloudflare Pages (sin comando de build, carpeta de salida `web`); cada push a `main` lo vuelve a publicar. `www.aguagdl.com` redirige a `aguagdl.com` con una regla de Cloudflare.

`avisos.html` es la página para suscribirse por WhatsApp o Telegram; `privacidad.html` y `terminos.html` son el aviso de privacidad y los términos de uso, publicados el 14 de octubre de 2026 (la app de Meta enlaza a ellos, así que no cambies sus URL).

`mizona.html` («¿Qué zona me toca?») busca la zona por ubicación o colonia (`resultados.html`, que mostraba `/v1/results`, se quitó el 16 oct 2026 hasta que haya suficientes reportes; está en el historial de git). Usa `https://api.aguagdl.com`; para probarlas con la API local, agrega `?api=http://localhost:8080` (solo acepta localhost).

`noticias.html` («Noticias») es la crisis al día, curada a mano: cifras del encabezado, la marcha próxima, videos que se abren en un reproductor modal y se cargan de YouTube/TikTok/X solo al tocarlos (las miniaturas están en `img/videos/`, bajadas una vez de cada plataforma, para no contactar a nadie al abrir la página), el «Día por día» filtrable (cada `<article>` lleva `data-tags`: `represion`, `justicia`, `agua`, `acueducto`, `protesta`) y «Lo que dicen». Cada nota enlaza a su fuente; actualiza la fecha de «Última actualización» al editarla.

`votometro.html` («Votómetro») muestra lo que cada una de las 38 diputaciones ha dicho en público sobre el contrato del acueducto. La lista se genera con `python3 pipelines/votometro.py`; `diputados.js` es la lista de diputaciones que comparten `/escribe` y `/votometro`.

`promesas.html` («Lo que prometieron del acueducto») pone cada promesa del gobierno sobre el agua junto a la ley o el documento oficial. Sus tarjetas y su gráfica se generan desde `promesas.json` con `python3 pipelines/promesas.py`; no las edites a mano.
