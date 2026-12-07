# Measuring the mark's entrance (2 Dec 2026)

Scripts as they were run, kept so the numbers in `referencia.md` can be redone. They read raw RGB frames 402 px wide:

- the recording (intro, 3.3 s from 8.7 s, 60 fps): `ffmpeg -ss 8.7 -t 3.3 -i <intro recording> -vf fps=60,scale=402:874 -f rawvideo -pix_fmt rgb24 ref.raw`; the mark's centre row is 420;
- ours (30 fps): `ffmpeg -framerate 30 -i <frames>/%06d.png -vf scale=402:714 -f rawvideo -pix_fmt rgb24 e.raw`; centre row 343.

| Script | What it prints |
|---|---|
| `m2.py <W> <file> <height> <fps> <centre row> <step> <first> <last>` | per frame: «mass» (sum of each pixel's largest channel above the ground, 28), the lit box at half the maximum, the centroid, mean colour in three zones |
| `edge.py <file> <height> <fps> <centre row> <centre x> <step> <first> <last>` | per frame: width of the 25–75 % edge on the badge's top and left (1.349 σ of a Gaussian blur) and the mass |
| `geo.py <file> <height> <fps> <centre row>` | circle fitted to the badge's upper-left rim, and where the year ends on the right |
| `tabla2.py <folder holding marca/ref.raw>` | the `MARK_B` and `MARK_Y` rows for `plantilla.html`: colours in nine places along the upper-left to lower-right diagonal, about every 1/30 s (badge: brighter pixels; year: median of ink pixels) |

Read each script before reuse: the crops and thresholds are for this recording.
