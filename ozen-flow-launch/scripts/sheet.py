"""Tile stills into a labelled contact sheet: sheet.py out.jpg a.jpg b.jpg ..."""
import sys
from PIL import Image, ImageDraw

out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f) for f in files]
w, h = ims[0].size
cols = 3 if len(ims) > 4 else 2
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8), (60, 60, 60))
d = ImageDraw.Draw(sheet)
for i, (f, im) in enumerate(zip(files, ims)):
    x, y = 8 + (i % cols) * (w + 8), 8 + (i // cols) * (h + 8)
    sheet.paste(im, (x, y))
    label = f.rsplit("_", 1)[-1].replace(".jpg", "s")
    d.rectangle([x, y, x + 70, y + 22], fill=(0, 0, 0))
    d.text((x + 6, y + 5), label, fill=(255, 255, 0))
sheet.save(out, quality=88)
print(out)
