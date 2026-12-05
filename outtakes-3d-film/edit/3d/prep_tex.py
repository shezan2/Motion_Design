"""Build the photo library for the film.

plates/<name>.jpg : full-bleed photo (paper or white border cropped off), long side <= 2400
prints/<name>.jpg : the same photo as a print with a paper border (for prints seen as objects)
Sources: tex/ (earlier site capture, bordered prints) and photos/ (live site portfolio, 2048 px 'lg').
"""
import glob, os
import numpy as np
from PIL import Image, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {"p02", "p05", "p07", "p13", "p16", "p17", "p21", "p25", "p28", "p31", "p06", "p22"}  # avatars, photographer logos, caption overlays, matted prints, non-sport
PAPER = (239, 238, 233)
os.makedirs(os.path.join(HERE, "plates"), exist_ok=True); os.makedirs(os.path.join(HERE, "prints"), exist_ok=True)

def crop_border(im):
    a = np.asarray(im).astype(int)
    c = a[2:6, 2:6].reshape(-1, 3).mean(0)
    if c.min() < 200:          # corner not paper/white -> no border
        return im
    d = np.abs(a - c).sum(2) > 40
    rows = np.where(d.mean(1) > 0.5)[0]; cols = np.where(d.mean(0) > 0.5)[0]
    return im.crop((cols[0] + 3, rows[0] + 3, cols[-1] - 2, rows[-1] - 2))

srcs = [p for p in sorted(glob.glob(os.path.join(HERE, "tex", "*.jpg")))]
srcs += [p for p in sorted(glob.glob(os.path.join(HERE, "photos", "p*.jpg"))) if os.path.basename(p)[:3] not in SKIP]
for p in srcs:
    name = os.path.splitext(os.path.basename(p))[0]
    im = crop_border(Image.open(p).convert("RGB"))
    im.save(os.path.join(HERE, "plates", name + ".jpg"), quality=94)
    pr = im.copy(); pr.thumbnail((1400, 1400), Image.LANCZOS)
    b = int(round(0.045 * max(pr.size)))
    ImageOps.expand(pr, border=b, fill=PAPER).save(os.path.join(HERE, "prints", name + ".jpg"), quality=92)
    print(name, im.size)
