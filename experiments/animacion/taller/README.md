# taller: a local editor for our animations

**What Ricardo asked for (his words, 21 Dec 2026):** «with this info make me a lunagraph.com clone so i can tweak all of the animations that we've been working on». «This info» was a post by @putrikarunian (18 Dec 2026) with a video of Lunagraph, a design tool: canvas in the middle, a panel of live controls («Props») for the piece in view. Taller copies that way of working, not Lunagraph's name, look, text or art. It has no chat: «Copiar cambios» gives a text to paste into Claude instead. Since 22 Dec 2026 it is also where he chooses the photos and clips on screen in each take of a «Día N» video (below).

```sh
node experiments/animacion/taller/servidor.mjs   # then open http://localhost:7140
```

`?peli=panel&escena=b06` opens a film on a scene, and `?dia=dia-02&toma=3-necesidad` a Día on a take; with neither, it opens what was open last. In the Claude app, launch.json calls it «taller». No packages to install; it needs Node, Chrome and, for video, ffmpeg. `CHROME=` and `FFMPEG=` say where they are if it doesn't find them; `PORT=` changes the port, for the tests too, and `SERIE=` says which folder has the Día scripts.

## What it does

- **Films stay untouched.** The server reads a film, changes its line-start `const` to `let` in memory so any number can move live, adds `adaptadores.js` and `puente.js`, and serves the copy. It writes only in `ajustes/`, `fotos/` and `salidas/`, and outside the repo in each story's folder (`~/Movies/agua-gdl/serie-dia/fotos/<story>/`). `armar.py`, which it runs, keeps its `.cache/` beside each Día's takes.
- **Escena:** the controls of the scene in view. **Elemento:** the piece picked on the canvas or in the list (drag moves it, the corner scales it, double click takes the inner piece). **Todos los valores:** the numbers and colours the film declares at the start of a line, minus size and layout constants, big data tables and what an adapter leaves out (`sin`). On each slider the small mark is the original value and yellow is what changed.
- **Timeline:** drag a drop to change when something enters; ←/→ move the one you picked by a frame (shift: 0.1 s).
- **N cambios** (by the title) lists what changed and puts back one or all. **Comparar** shows the original beside it. Edits stay in the browser (`localStorage`), so each browser has its own, and two tabs on the same film share them: what changes in one shows in the other, as a step it can undo. **Ajustes** saves a named set in `ajustes/<film>/<name>.json`, which any browser can open; a name that exists, in any capitals, asks «¿Reemplazar?» first.
- **Exportar:** a scene, the whole film or one frame, at 1× or 2×, into `salidas/` (gitignored). It carries the edits, has no sound, and runs one job at a time.
- Keys: space, ←/→ (shift: ten), ⌘Z, ⇧⌘Z, C (compare), 0 (fit), Esc. With a piece picked, the arrows move it. After a mouse click, space belongs to the film; on a button reached with the keyboard, it presses the button.

## Films

`catalogo.mjs` lists seventeen entries: style A of the Día series (`estilo-dia/film.html`, four moments of Día 1 with the grain of `filtro-grano/` on its photos; the photos are gitignored), Wrapped 2026, the panel in both styles, the six Zapopan altitude tests, the 29 Maya backgrounds, the ten Maya tests, Nestlé, Tlajomulco and the three videos of `reflejos-agua`. For each it says which file holds what (`fuente`) and how to rebuild the film (`rehacer`). An entry whose file is missing shows closed, with the reason.

**In a fresh clone** (21 Dec 2026) three are closed: both panel films and Tlajomulco are not in git yet. Git also lacks `panel-aguagdl/herramientas/wrapped.*`, has older copies of `panel-aguagdl/build.py` and of the template Wrapped, the panel and Zapopan share, and ignores Wrapped's photos. There `prueba.mjs` fails and names each missing source, and `prueba-ventana.mjs` runs only its `dias`, `diasFuera`, `diasCruces`, `diasJunte`, `diasGuion`, `arranque` and `servidor` parts, one per `--solo`.

**`reflejos-agua` needs its plates.** It is one page with three videos (`?v=1`, `2`, `3`), and it redraws someone else's artwork: @putrikarunian's «Daylight» footers, with the author's contact details on them. It is for studying the water, not for publishing. The plates it reads are cut from those videos, so they stay out of the repo, in `~/Movies/agua-gdl/reflejos-agua/placas` (`PLACAS` overrides it); without them its three entries show closed. `placas-reflejos.sh` rebuilds them (33 PNG, 60 MB) in about five minutes from the left half of `comparacion-v1..v3.mp4`, which is the original video at 1080 wide. The first plates came from the 2160-wide files, no longer on this Mac, so these are a little softer.

Its **Movimiento nuevo** box switches between the current water (on, `uRank` 1, round 15: it changes drawing by zones) and the one before (off, `uRank` 0, rounds 5 to 14: it bends the drawing, the «jello» Ricardo rejected). Nine numbers belong to that older movement, and «Todos los valores» shows them only then. Four are never read by the shader and never shown: `uRaySpd`, `uRayThr`, `uRayDens`, `uCauSpd`. `uGlowFar` and `uGlowNear` show when `uCol` is under 1.

## What is on screen in each take of a «Día N» video

**What Ricardo asked for (his words, 22 Dec 2026):** «in Taller i want to be able to see the photos you have collected that for each topic we are talking about and i want to be able to select the ones that are going to appear on screen while im talking». The list has every Día of the series, those that are only a script and the banked ones included, with how many takes still need a choice and how many photos and clips were collected for it. A Día shows a card per take: what he says in it, read from its script, the frame as the video will draw it (with its texts, the grain, and a silhouette where he goes), and beside it what was collected for that take. A worktree has no `research/`, so there it reads the one in `~/agua-gdl`.

- **What was collected** comes from `material.json`, beside the scripts, which says which takes each piece suits. `material.py` checks it. The files are in `~/Movies/agua-gdl/serie-dia/material/`, or beside the list when their path opens with `./` or `../`. A YouTube video shows its cover and only opens its link: the clip isn't on this Mac.
- **Choosing:** tap a photo or a clip to add it to the take, tap it again to take it off. They come on screen in the order he taps them. Hovering plays a clip. Open the take for the rest: all that was collected for that take, for the Día and for the other Días, with a search by colonia, street or what it shows, and what he uploaded.
- **When each one comes in:** drag the edges in the strip under the picture, which snap to the words, or tap a word of what he says and then a photo. The word times are approximate, and stay so after he records: the window shares the words and the pictures out over the length the script estimates, and the video over the take's real one. A cut is saved as a part of the take, so it keeps its place. «Repartir parejo» shares the time out evenly again. In a take where he fills the screen, or over the painted map, a photo covers him or the map for a while, and none is needed. Two notes in the panel are also in `armar.py`: a clip that ends before it leaves, and more than 10 seconds with nothing new on screen. The panel looks only at what he chose; `armar.py` also looks at the stand-ins and the bare map. If only some of them say when they come in (he now appears in a take where they were the background), both share the time out evenly.
- **Framing and label:** drag, scroll, pinch or use the bars; the panel also has the second a clip starts at and the label, one or two small lines at the top for where and when it was taken. It comes filled in from the list. «De dónde salió» has who published it, or the document and page it came from, with its link, and what to be careful with. ⌘Z undoes.
- **His own photos:** «Subir una mía», or drop them on a card, on the take's row in the list or on the open take, or paste them. Each is redrawn as a JPEG of at most 4096 px, so the place and time a phone hides in it don't go along. His videos can't be uploaded here: copy them into the folder the panel names, and they show up under «Tuyas».
- **Keeping the stand-in** has to be his decision: «Dejar la de muestra». Until each take that needs a picture has one or the other, the finished video stops and names the takes. Taking a photo off never deletes a file.
- **It saves by itself** in the story's folder, `~/Movies/agua-gdl/serie-dia/fotos/<story>/`: the files and `fotos.json`, what he chose per take. The story is the script's name without its number (`guion-dia-06-los-tanques.md` is `los-tanques`), so a Día that changes number keeps its choices, and so does one that goes from script to episode. If the number changes while that Día is open, the window follows the story and says so, and the server refuses to save, upload, copy or remove anything under another story. The episode says its story too (`"historia"`): if its folder kept the number of a Día that is now another one, the list says so and that Día stays closed until the folder is renamed. A collected piece is copied there when he chooses it (on a Mac's disk the copy takes no extra room). `armar.py` reads it from there; its README has the format. Never copy it into `episodio.json`.
- **A Día that is only a script** can be filled in too: its takes and lengths come from the script, and its texts on screen are not built yet. Nothing is written beside the scripts.
- Every save rereads `fotos.json`, so a change made by hand or in another window stays. If it was to the same take, the window says so and shows it instead of writing over it; if you had moved on, it names the Día and the take. The window rereads the script and the list every 15 s and when you come back to it.
- If the script's takes change, what he chose follows the take with the same name or, failing that, the same number. A file that is gone counts as missing, and the take says it can't find it. A take he empties stays empty, even if an older one had its number. A choice left on a take that no longer carries a photo is listed in the panel, where «Borrar lo guardado de esas tomas» forgets it; the photos stay in the folder. While `episodio.json` or `fotos.json` can't be read, nothing is written.

The window draws with the video tool's own `foto.html` and `grano.html`, and `prueba-dias.mjs` compares the two, moment by moment, averaged in squares of 24 px.

## Photos with grain

**Agregar una foto** (or drop one on the window, or paste it) puts the poster grain of `../filtro-grano` on any picture, live. Each photo is its own entry, under «Fotos con grano», with controls for the palette (15, and the ten colours of the chosen one can be edited), colour intensity (overall and in darks, mids and lights), the grain and the light. **Comparar** shows the photo without the filter. **Exportar** gives a PNG at 2048 px on the long side, or 4096 with the dots redrawn sharp.

- The browser scales the photo to 2048 px, the size the grain was measured for, and the server keeps that copy in `fotos/` (gitignored; `FOTOS=` moves it). HEIC goes through `sips`. «Quitar esta foto» deletes the copy, never your file.
- A photo added while you look at another one opens with that one's edits. Saved sets are shared by all photos (`ajustes/grano/`).
- A photo for a Día video goes on its take instead (above); the ones added here are also there, without the filter, under «Tuyas». The video always has the grain of the saved set «Talavera suave»; what is changed here doesn't reach it.
- `filtro-grano/film.html` is the page, and `paletas.js` the palettes, which `filtro.py` reads too. The starting numbers (`GRANO`, `LUZ`) are also in `filtro.py`: change both.

## Applying the copied changes

«Copiar cambios» gives one line per change, `route: before → now`, then which file holds what, the command that rebuilds the film, and a note where a number is not enough (a text, a speed, a limit in the source). Most films' HTML is generated: change the source and rebuild, never the page. The exceptions:

- The Maya pages read their `.js` files, and `reflejos-agua/film.html` is its own source: nothing to rebuild.
- The builders of Wrapped, the panel and Nestlé also read files inside `.claude/worktrees/`, so they run only on the Mac that has them. Nestlé's can read them elsewhere: `build.py <carousel folder>`.

The eleven generated films came out byte for byte the same when rebuilt in a copy of the repo on 21 Dec 2026.

**Then clear them in Taller** («N cambios», «Quitar todos»). A change that adds up (`x`, `y`, `escala`, `giro` and everything marked ×) would otherwise show twice. Taller keeps a fingerprint of the film with the edits (its HTML and its local scripts) and asks when the film is no longer the one they were made on. Routes go by position (`ESC[3]`, `:nth-child(2)`): after a rebuild that adds or removes scenes or pieces, an old edit can land on another one.

A route is one of:

| Route | What it is in the film |
|---|---|
| `GOTA.vel`, `ESC[3].an[0].s` | A variable of the film, by its own name. In the panel films `ESC[3].an[0]` is the first move of the fourth scene (both count from 0): `s` is when it starts, from the start of its scene, and `d` how long it lasts, in seconds. In Nestlé and Tlajomulco, `G.…` is in seconds of the whole film |
| `PARAMS.uRkN` | `reflejos-agua`: that number in the row of the `PARAMS` table for the video named in the text (1, 2 or 3). Colours are three numbers from 0 to 1 there: divide each pair of the hex code by 255 |
| `GRANO.…`, `LUZ.…`, `COLOR.…`, `PALETAS.…` | Photos with grain: the tables at the top of `filtro-grano/film.html`, and `paletas.js` |
| `css:--tinta` | A CSS variable of the page |
| `ent:<selector>` | Wrapped only: the `t0` that element gets in its `enter(…)` call |
| `esc:<scene>.vel` | The scene plays this many times faster. No film has this number: divide the scene's length and every time inside it by it, and move the scenes that follow. What lasts a fixed time in the code (the crossfade, an entrance with no duration of its own) stays as long as it was |
| `esc:<scene>.fvel`, `.fdes` | Wrapped, the panel with waves and Zapopan: the time the background's function receives becomes `time * fvel + fdes`. Whatever the film adds in the call is scaled too: `t + 4` becomes `(t + 4) * fvel + fdes` |
| `esc:<scene>.tono`, `sat`, `brillo`, `contraste`, `blur`, `opac` | CSS filters on the background layers: hue-rotate (deg), saturate, brightness, contrast, blur (px), opacity. In a crossfade, the scene that leaves keeps its own |
| `esc:<scene>.g<N>-ini`, `-paso`, `-dur` | Six or more equal pieces in a row (same type, same parent, no text), the first at `an[N]`: start = `ini` + (its old start − the earliest in the run) × `paso`; duration × `dur` |
| `esc:estela-….hombro`, `lin`, `onda`, `sal` | The four arguments of `estela(…)` in `glifos-mayas/materiales.js` |
| `g:img.…` | The same filters over the whole picture, in every scene |
| `g:ent.curva`, `.dur`, `.sube` | Every entrance that rises: its curve (`CURVA` in `adaptadores.js`), its duration × and its rise ×. In the panel with waves and Zapopan those are the «sube» moves; Nestlé and Tlajomulco have only `g:ent.sube` |
| `g:latido`, `g:grano`, `g:linea`, `g:pie` | The wave's beat ×, the grain's opacity ×, the stroke width × (Maya tests), the footer on or off |
| `g:dura` | `reflejos-agua`: seconds to show and export. The film has no length of its own; it is the number of frames asked of its `rodar.mjs`, at 60 a second |
| `el:<selector>\|x`, `y` | Pixels added in the piece's own coordinates: CSS `translate`, or `left`/`top` for a word inside a line |
| `el:<selector>\|escala`, `giro` | CSS `scale` and `rotate` (deg) around the centre of the piece. Inside an SVG, the source also needs `transform-box: fill-box; transform-origin: center` |
| `el:<selector>\|opac`, `brillo`, `blur`, `oculto` | Filters on that piece; `visibility: hidden` |
| `el:<selector>\|tam`, `peso`, `interletra`, `interlinea`, `color`, `texto` | font-size (px), font-weight, letter-spacing (em), line-height, colour (and fill in SVG), text |

The panel film with waves and the six Zapopan tests cap «aparece» at 0.3333 s and keep «cuenta» at 0.8 s or more (`aplica`). Taller lifts both limits, so a duration past them also needs the limit changed in the source; the copied text says so. For those two, the «before» is how long the film really took, which can differ from the number written in the source.

## Files

| File | What it is |
|---|---|
| `servidor.mjs` | The server, on 127.0.0.1 only. Restart it after changing it, `dias.mjs` or `catalogo.mjs` |
| `dias.mjs`, `tomas.js`, `tomas.css` | The Días: the server's part (scripts, episodes, what was collected, `fotos.json`), and the window's. What each take shows comes from `armar.py --ficha` |
| `adaptadores.js` | One adapter per kind of film: its scenes, its controls and their names, and the wrappers that make its functions read the edits |
| `puente.js` | Runs inside the film: reads and writes routes, draws a moment, picks and edits pieces |
| `index.html`, `taller.css`, `taller.js` | The window |
| `catalogo.mjs` | The films, and `consulta`, what follows the file name in a film's address |
| `exporta.mjs`, `chrome.mjs`, `png.mjs` | Export; a headless Chrome of its own with a deadline on every call; PNG comparison. `chrome.mjs` talks to Chrome through a pipe: Node's WebSocket drops messages over 4 MB, and a 2× frame can weigh more |
| `placas-reflejos.sh` | Rebuilds the plates of `reflejos-agua` |
| `prueba.mjs`, `prueba-ventana.mjs`, `prueba-dias.mjs` | The three tests below |

**Adding a film:** it must draw as a pure function of time through `renderAt(t)` and stop its own loop with `?f=0`. Add it to `catalogo.mjs` with `fuente` (each file and what lives in it), `rehacer` (the whole sentence, command included) and, if a text has to change somewhere else too, `texto`. Then write an adapter with `escenas` and `controles`; `todos()` finds the rest. `capas` names the background layers that take the filters, and `previa` the one that shows the leaving scene in a crossfade. A control inactive at the current values takes `dormido: true` and a note that says why. A film that keeps all its scenes in one DOM takes `junta: true`. `sinRitmo` and `sinImagen`, in what `controles` returns, leave out the speed and the whole-picture filters. `sin(route, T)` keeps out of «Todos los valores» what does nothing, and `notas` adds a line to the copied text when a change matches; measure before you hide a number (one hidden by reading the code turned out to be the switch between two ways of moving the water). A film that loads its own pictures sets `window.ready` to a promise, and Taller waits for it. Run `prueba.mjs <id>`.

## Tests

The first two need the server running; the third starts its own. They exit 1 on a failure, and 2 if they don't know a film, a Día or an option.

```sh
node experiments/animacion/taller/prueba.mjs [film …] --hilos=4   # every control, in at least one scene where it works
node experiments/animacion/taller/prueba-ventana.mjs              # the window and the server, with real clicks, drags and keys
node experiments/animacion/taller/prueba-dias.mjs [dia-02 …]      # is what the window shows what the video will have?
```

- `prueba.mjs` checks that the unedited film looks like its original at three moments per scene, that every control changes the picture, that the picture comes back after each scene's edits are removed, and that the canvas pieces respond. From inside the page it also checks that an edit can always be removed, that no value has two routes or is rewritten by the film, and that everything offered is declared in a file `catalogo.mjs` names. Run it after changing `adaptadores.js`, `puente.js`, `catalogo.mjs` or a film. To go faster, give it film names, `--solo=original|controles|piezas|dentro` or `--escena=b06,b07`. `--comunes` tries a shared control in every scene that offers it (minutes) and `--avisos` says where one did nothing. A film you name that can't be tested counts as a failure.
- `prueba-ventana.mjs` checks gestures, undo, compare, saved sets, the change list, the copied text, zoom and pan, the keys, the timeline's drops, speed and repeat, the question after a rebuild, that a slider, a number or a text in use survives a change in the panel, two tabs, a browser with no room left, the server switched off and on, opening every film and its full list of values, photos (add a JPG and a HEIC, palette, intensity, compare, shared sets, export, remove), a made-up Día in a temporary folder (drop, frame, label, undo, keep the stand-in, the same choice read by `armar.py`, changes from outside, two changes to the same take, the script reread while you move the photo or go to another take, an iPhone's HEIC, dragging a thumbnail, leaving while a photo uploads, a photo whose file is gone, Taller switched off, what the server refuses), what was collected for it (add, order, time by word, by edge or evenly, search, clips, where each came from), a Día that is only a script and one that changes number while it is open, exports (an image and a video, both also at 2×, one image over 4 MB, a loop with grain, cancel), and the server by itself (who may write, empty and repeated names, no Chrome or ffmpeg, two jobs at once, nothing left running). Under a minute on a free Mac; on a busy one, run it by parts or Chrome times out. `--solo=gestos|detalles|teclas|mano|tropiezos|peliculas|fotos|dias|diasFuera|diasCruces|diasJunte|diasGuion|arranque|servidor|exportar` runs one part. Run it after changing the window or the server. It deletes what it saves and exports.
- `prueba-dias.mjs` works on a temporary copy of the episodes. It puts a made-up photo and a clip behind the first take that needs one, and a photo over the first take where he appears and over the first one on the map, and compares every take, at every moment, with the stills of `armar.py --vistas`. Then it moves the photo 2 %, takes its label off and starts the clip half a second later: if it can't tell, it fails. About a minute per Día; without a name, all of them. With `--videos` it compares instead one clip of each colour format among the collected ones (codec, matrix, range, size), because ffmpeg reads the colours for the video and Chrome for the window. Run it after changing `tomas.js`, `dias.mjs`, `armar.py` or its templates, and with `--videos` after collecting clips from a new place.
- Chrome alternates between two nearly equal rasters of the same frame, so each reference is captured twice and «changed» means more than 12 channels away from both.

## Limits

- **Preview speed** (21 Dec 2026, this Mac, headless Chrome, 1440 × 900 at 2×; one or two scenes of nine films tried, and the three water videos): 30 of 30 frames a second in both panel styles, Zapopan 1 and 2, Nestlé and Tlajomulco; 23 in Wrapped's `b10`, 22 in the Maya tests' `cartucho` and 15 in the background `barras`; 60 of 60 in the three `reflejos-agua` videos. When it falls behind it skips frames, keeps time and says so; the export has every frame.
- Only Chrome was tried.
- An edit to a piece holds in every moment that piece is on screen; there are no keyframes.
- Drops that fall on the same moment cover each other: in a window 1440 pixels wide, 29 of the panel film's 256 have no part in view (21 Dec 2026). Move the one on top, or type the number in «Escena».
- The preview has no sound.
