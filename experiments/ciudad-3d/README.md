# Guadalajara en 3D (22 Dec 2026)

Bakes `web/ciudad/` (44 MB), what https://aguagdl.com/guadalajara-3d streams: 1,539,179 buildings, relief, streets, water and
trees of the metro area, in the browser with plain WebGL2 (`web/guadalajara-3d.js`, no libraries). It uses the layers of the
painted map (`../animacion/terreno-pintado/README.md`, which has the sources, licences and how to rebuild them).

```sh
python3 experiments/ciudad-3d/hornea.py   # about 3 minutes, downloads nothing; wipes and rewrites web/ciudad/
```

| File | Does |
|---|---|
| `formas.py` | Overture's outlines to UTM 13N, outer ring only |
| `losas.c` | 2 km tiles of buildings and trees, biggest buildings first, so a far tile draws only its first ones |
| `suelo.c` | the ground from above, painted by `pinta.c` with shadows at real scale |
| `hornea.py` | runs all three, packs them and writes `indice.json`, with the places' points |

- **Scale is real**, 1:1, unlike the painted stills (buildings ×2 to ×6 there).
- **Points:** `lugares.py`, except the city names, Andares and the barranca, which `hornea.py` puts on the real spot
  (`SITIOS`, from OpenStreetMap): in `lugares.py` Zapopan and Andares sit 5.4 km and 2.1 km away.
- **Every push that changes `web/ciudad/` adds its size to the repo for good.** Change the look in the viewer, not the bake,
  when either would do.
- **Test it** in a visible window or headless Chrome with `--use-angle=metal --enable-gpu`: the page doesn't draw while hidden.
  `window.__ciudad` has `cam`, `vuela(view, ms)`, `ponNoche`, `pinta()` and `estado()`. `/guadalajara-3d#andares` opens on a view.
- Not tested: a real phone (only Chrome's emulation), Safari and Firefox.
