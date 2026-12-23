#!/usr/bin/env python3
"""Makes every file of the logo (the azulejo Ricardo chose on 22 Dec 2026) from the drawing below, with Chrome for the PNGs.
   web/logo.svg: the tile with rounded corners, for pages. aguagdl.svg: the same, square to the edge, for profile pictures.
   aguagdl-una-tinta.svg: the flower alone in one ink, for posters (cartel-japon, experiments/carteles)."""
import pathlib, shutil, struct, subprocess, tempfile
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
AZUL, CREMA, ORO = "#1d3f9e", "#fbfaf6", "#f2c84b"
GOTA = "M0 -14C6 -35 32 -52 32 -80A32 32 0 0 0 -32 -80C-32 -52 -6 -35 0 -14Z"


def flor(tinta, centro, escala):
    gotas = "".join(f'<path d="{GOTA}" transform="rotate({r})"/>' for r in (45, 135, 225, 315))
    return (f'<g transform="translate(100 100) scale({escala})"><g{tinta}>{gotas}</g>'
            f'<circle r="12"{centro}/></g>')


def svg(dentro):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{dentro}</svg>\n'


def loseta(radio, escala):
    return svg(f'<rect width="200" height="200" rx="{radio}" fill="{AZUL}"/>'
               + flor(f' fill="{CREMA}"', f' fill="{ORO}"', escala))


def png(texto, lado, destino, tmp):
    hoja = tmp / "h.html"
    hoja.write_text(f'<!doctype html><style>html,body{{margin:0;overflow:hidden}}svg{{display:block;width:{lado}px;height:{lado}px}}</style>{texto}')
    # Chrome won't open a window this small, so the picture is cut from a bigger one
    grande = tmp / "g.png"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    "--force-device-scale-factor=1", "--window-size=900,900", f"--screenshot={grande}", hoja.as_uri()],
                   check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(grande), "-vf", f"crop={lado}:{lado}:0:0",
                    "-frames:v", "1", "-update", "1", "-pix_fmt", "rgba", str(destino)], check=True, stdin=subprocess.DEVNULL)


def main():
    pagina, foto = loseta(24, .93), loseta(0, .84)
    (REPO / "web/logo.svg").write_text(pagina)
    (REPO / "aguagdl.svg").write_text(foto)
    (REPO / "aguagdl-una-tinta.svg").write_text(svg(flor("", "", 1.02)))
    fav = REPO / "aguagdl_favicon"
    with tempfile.TemporaryDirectory() as d:
        tmp = pathlib.Path(d)
        for lado, nombre in ((192, "android-chrome-192x192.png"), (512, "android-chrome-512x512.png"), (180, "apple-touch-icon.png")):
            png(foto, lado, fav / nombre, tmp)
        chico = loseta(24, 1)
        capas = []
        for lado in (16, 32, 48):
            png(chico, lado, tmp / f"{lado}.png", tmp)
            capas.append((lado, (tmp / f"{lado}.png").read_bytes()))
        for lado in (16, 32):
            shutil.copy(tmp / f"{lado}.png", fav / f"favicon-{lado}x{lado}.png")
        png(foto, 800, REPO / "experiments/canal-youtube/foto.png", tmp)
    ico, pos = struct.pack("<HHH", 0, 1, len(capas)), 6 + 16 * len(capas)
    for lado, datos in capas:
        ico += struct.pack("<BBBBHHII", lado, lado, 0, 0, 1, 32, len(datos), pos)
        pos += len(datos)
    (fav / "favicon.ico").write_bytes(ico + b"".join(x for _, x in capas))
    for nombre in ("favicon.ico", "apple-touch-icon.png", "android-chrome-192x192.png", "android-chrome-512x512.png"):
        shutil.copy(fav / nombre, REPO / "web" / nombre)
    print("listo")


if __name__ == "__main__":
    main()
