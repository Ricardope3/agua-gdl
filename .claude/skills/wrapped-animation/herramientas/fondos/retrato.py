"""A background's numbers on one line, so a NEW background can be put beside the recording's before judging by eye.

  python3 retrato.py [--ui] <label>=<image or video>[@seconds] ...     # one row per picture
  python3 retrato.py mov <label>=<video>@<start>+<length> ...          # how much each one moves
  python3 retrato.py mov <label>=<still>,<still 0.5 s later> ...       # the same from two stills (its seam column means nothing)

Every picture is stretched to 270 x 480 (ffmpeg on PATH; numpy, scipy), grain averaged out. A pixel is
«colour» when any channel is more than 30 levels from the ground #1a1a1a. --ui leaves out what the
recordings carry and ours don't: status bar, the three round buttons, progress bar, and the text band
37-57 % down (so «medio» is measured on 30-37 and 57-70 % only) and the «Next» hint at the lower left. Columns:

  suelo     % of the frame that is ground
  arr med aba   % of the top 30 %, the middle 40 % and the bottom 30 % that is colour
  llega     how far the colour comes in from the top and from the bottom edge, % of the height
            (last row where over a fifth of the row is colour)
  claro     % of the colour brighter than luma 170: the bright cores
  sat       mean saturation of the colour, 0-100
  tonos     how many of twelve 30-degree hue bins hold over 4 % of the saturated colour
  borde     edge strength inside the colour: mean step of the 5x5-filtered picture, levels per cell
  crestas   bright crests a column crosses inside a lobe (top, bottom): how many bands are stacked
  ancho     median distance between crests, % of the height: how broad one band is
  espejo    left-right mirror likeness of the lobes, 0-1 (1 = symmetric about the centre line)
  corte     % of the top and bottom edge rows, and of the side edges inside the lobes, that is colour:
            forms cut by the frame

mov reads ten frames a second and prints the mean change of the coloured pixels, levels of 255: between
frames 0.5 s apart (median and maximum over the stretch), between frames 0.1 s apart (the same), and
«costura», the change from the last frame read back to the first. In a loop that closes, costura is one
more 0.1 s step: compare it with the 0.1 s columns, never with the 0.5 s ones. A beat that falls on the
loop's end makes it as big as the biggest 0.1 s step, not bigger; over 1.25 x the biggest it prints SALTA
and exits 1 (give the whole loop: <video>@0+<its length>). A recording's stretch doesn't have to close.
A picture with no colour in any frame (a blank shot, a page that threw) prints BLANCO and exits 1.
"""
import subprocess, sys
import numpy as np
from scipy import ndimage as ndi

W, H, SUELO = 270, 480, 26.


def cuadros(src, t=None, dur=None, fps=None):
    a = ["ffmpeg", "-v", "error", "-nostdin"] + (["-ss", str(t)] if t is not None else []) + (["-t", str(dur)] if dur else []) + ["-i", src]
    a += ["-vf", (f"fps={fps}," if fps else "") + f"scale={W}:{H}:flags=area"] + ([] if dur else ["-frames:v", "1"]) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.uint8)
    return raw.reshape(-1, H, W, 3).astype(np.float32)


def mascara(ui):
    m = np.ones((H, W), bool)
    if ui:
        y, x = np.mgrid[0:H, 0:W] / np.array([H, W], np.float32).reshape(2, 1, 1)
        m &= ~((y > .012) & (y < .058))                                              # clock, island, battery
        for cx in (.08, .5, .92):
            m &= ~((np.abs(x - cx) < .075) & (y > .06) & (y < .125))                 # back, mark, sound
        m &= ~((y > .93) & (y < .955))                                               # progress bar
        m &= ~((y > .37) & (y < .57))                                                # the slide's text
        m &= ~((x < .22) & (y > .87) & (y < .93))                                    # «Next»
    return m


def retrato(img, ui):
    img = ndi.gaussian_filter(img, (1, 1, 0)); ok = mascara(ui)
    col = (np.abs(img - SUELO).max(2) > 30) & ok
    luma = img @ np.array([.2126, .7152, .0722], np.float32)
    mx, mn = img.max(2), img.min(2); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    parte = lambda a, b: 100 * col[int(a * H):int(b * H)].sum() / max(1, ok[int(a * H):int(b * H)].sum())
    fila = np.array([col[r].sum() / ok[r].sum() if ok[r].sum() > W / 2 else np.nan for r in range(H)])   # a row the mask hides says nothing
    fin = lambda f: next((r for r in range(H // 2) if np.nan_to_num(f[r:r + 8], nan=1).max() < .2), H // 2)
    arriba, abajo = fin(fila), fin(fila[::-1])
    n = max(1, col.sum())
    hue = np.degrees(np.arctan2(np.sqrt(3) * (img[..., 1] - img[..., 2]), 2 * img[..., 0] - img[..., 1] - img[..., 2])) % 360
    vivos = col & (sat > .25); bins = np.bincount((hue[vivos] // 30).astype(int), minlength=12) / max(1, vivos.sum())
    f = ndi.uniform_filter(img, (5, 5, 1)); paso = (np.abs(np.diff(f, axis=0))[:, :-1] + np.abs(np.diff(f, axis=1))[:-1]).mean(2) / 2
    borde = paso[col[:-1, :-1]].mean() if col.any() else 0
    ls = ndi.gaussian_filter(luma, 2.5)
    def crestas(a, b):
        cuenta, saltos = [], []
        for c in range(4, W - 4, 4):
            v, k = ls[a:b, c], col[a:b, c]
            if k.sum() < 12: continue
            p = [i for i in range(2, len(v) - 2) if k[i] and v[i] >= v[i - 2:i + 3].max() and v[i] - min(v[max(0, i - 14):i + 15].min(), 255) > 10]
            p = [i for j, i in enumerate(p) if j == 0 or i - p[j - 1] > 3]
            cuenta.append(len(p)); saltos += list(np.diff(p))
        return (np.mean(cuenta) if cuenta else 0), saltos
    ca, sa = crestas(0, int(.36 * H)); cb, sb = crestas(int(.64 * H), H)
    ancho = 100 * np.median(sa + sb) / H if sa + sb else 0
    lob = np.r_[0:int(.36 * H), int(.64 * H):H]; a, b = ls[lob], ls[lob][:, ::-1]; k = (col[lob] | col[lob][:, ::-1]) & ok[lob] & ok[lob][:, ::-1]
    espejo = float(np.corrcoef(a[k], b[k])[0, 1]) if k.sum() > 50 else 0
    orilla = np.r_[col[:6][ok[:6]], col[-6:][ok[-6:]]].mean() * 100
    lados = np.c_[col[lob][:, :4], col[lob][:, -4:]].mean() * 100
    return dict(suelo=100 * (~col & ok).sum() / ok.sum(), arr=parte(0, .3), med=parte(.3, .7), aba=parte(.7, 1), lla=100 * arriba / H, llb=100 * abajo / H,
                claro=100 * (luma[col] > 170).sum() / n, sat=100 * sat[col].mean() if col.any() else 0, tonos=int((bins > .04).sum()), borde=borde,
                ca=ca, cb=cb, ancho=ancho, espejo=espejo, orilla=orilla, lados=lados)


def parte_at(s):
    nombre, _, src = s.partition("=")
    src, _, t = src.partition("@")
    return nombre, src, t


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "mov":
        print(f"{'':14s} cambio en 0.5 s (mediana, max)   en 0.1 s (mediana, max)   costura")
        saltan = 0
        for s in args[1:]:
            nombre, src, t = parte_at(s); t0, _, dur = t.partition("+")
            fr = np.concatenate([cuadros(f) for f in src.split(",")])[[0, 0, 0, 0, 0, 1]] if "," in src else cuadros(src, float(t0), float(dur), 10)
            fr = ndi.gaussian_filter(fr, (0, 1, 1, 0)); col = (np.abs(fr - SUELO).max(3) > 30).any(0)
            if not col.any():
                print(f"{nombre:14s} BLANCO: no colour in any frame"); saltan += 1; continue
            d = [np.abs(fr[i + 5] - fr[i])[col].mean() for i in range(len(fr) - 5)]
            if "," in src:
                print(f"{nombre:14s} {np.median(d):6.1f} {np.max(d):6.1f}   (two stills: no 0.1 s steps, no costura)"); continue
            d1 = [np.abs(fr[i + 1] - fr[i])[col].mean() for i in range(len(fr) - 1)]; cos = np.abs(fr[-1] - fr[0])[col].mean(); salta = cos > 1.25 * np.max(d1); saltan += salta
            print(f"{nombre:14s} {np.median(d):6.1f} {np.max(d):6.1f}   {np.median(d1):12.1f} {np.max(d1):6.1f}   {cos:9.1f}   {'SALTA' if salta else 'cierra'}   ({len(fr)} frames, {100 * col.mean():.0f} % colour)")
        sys.exit(1 if saltan else 0)
    ui = "--ui" in args
    print(f"{'':14s} suelo  arr med aba   llega    claro sat tonos borde  crestas   ancho espejo  corte")
    blancos = 0
    for s in [a for a in args if a != "--ui"]:
        nombre, src, t = parte_at(s)
        img = cuadros(src, float(t) if t else None)[0]
        if not ((np.abs(ndi.gaussian_filter(img, (1, 1, 0)) - SUELO).max(2) > 30) & mascara(ui)).any():
            print(f"{nombre:14s} BLANCO: no colour"); blancos += 1; continue
        r = retrato(img, ui)
        print(f"{nombre:14s} {r['suelo']:4.0f}  {r['arr']:4.0f} {r['med']:3.0f} {r['aba']:3.0f}  {r['lla']:3.0f} {r['llb']:3.0f}   {r['claro']:4.0f} {r['sat']:4.0f} {r['tonos']:4d} {r['borde']:6.2f}  {r['ca']:3.1f} {r['cb']:3.1f}  {r['ancho']:5.1f}  {r['espejo']:5.2f}  {r['orilla']:3.0f} {r['lados']:3.0f}")
    sys.exit(1 if blancos else 0)
