# The logo: azulejo (22 Dec 2026)

Ricardo asked for a redesign and chose the azulejo from six directions: «i like azulejo, let's use that as a logo». Four drops make a Talavera flower on a cobalt tile. The tile carries its own ground, so one file works on the white header, the landing's dark one and a phone's home screen.

- `python3 experiments/logo/hacer.py` writes every file: `web/logo.svg`, the icons in `aguagdl_favicon/` and `web/`, `aguagdl.svg` (square to the edge, for profile pictures), `aguagdl-una-tinta.svg` (one ink, for posters) and the YouTube picture. Change the drawing there, never in a file it writes. Two files copy the drop's path by hand: `experiments/canal-youtube/banner.html` and `logos.js` here. Raise the `?v=` after `/logo.svg` in every page (`git grep -n 'logo.svg?v='`).
- `hoja.png` is the sheet he chose from (`logos.js`, `hoja.html`, `rinde.sh`; row 0 now draws today's logo, since it loads `web/logo.svg`).
- The printed leaflet (`experiments/folleto/`) reads `web/logo.svg`: run its `render.sh` after a change. Films and posters rendered before that day keep the old drop.
