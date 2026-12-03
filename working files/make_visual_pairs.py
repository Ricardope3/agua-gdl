from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

root = Path(sys.argv[1])
font = ImageFont.load_default(size=24)
for phone_path in sorted(root.glob("*-390.png")):
    stem = phone_path.name.removesuffix("-390.png")
    desktop_path = root / f"{stem}-1300.png"
    if not desktop_path.exists():
        continue
    with Image.open(phone_path) as phone_src, Image.open(desktop_path) as desktop_src:
        phone = phone_src.convert("RGB")
        desktop = desktop_src.convert("RGB")
        canvas = Image.new("RGB", (phone.width + desktop.width + 60, max(phone.height, desktop.height) + 70), "white")
        draw = ImageDraw.Draw(canvas)
        draw.text((10, 10), f"{stem} — 390 px", fill="black", font=font)
        draw.text((phone.width + 40, 10), f"{stem} — 1300 px", fill="black", font=font)
        canvas.paste(phone, (10, 60))
        canvas.paste(desktop, (phone.width + 50, 60))
        output = root / f"pair-{stem}.jpg"
        canvas.save(output, quality=88, optimize=True)
        print(output.name, canvas.size, output.stat().st_size)
