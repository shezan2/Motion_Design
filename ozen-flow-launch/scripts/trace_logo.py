"""Trace the supplied ÖZEN wordmark PNG (brand-src/wordmark.png) into SVG paths.

Each connected part (two umlaut bars, the O with its star, ZEN) is traced on its own
at 4x so it can be animated separately. Writes src/logo.json.
"""
import json, re, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
UP = 4
im = Image.open(ROOT / "brand-src/wordmark.png")
W, H = im.size
alpha = np.array(im.resize((W * UP, H * UP), Image.LANCZOS))[..., 3]
mask = alpha > 127
lab, n = ndimage.label(mask)
names = {}
for i, s in enumerate(ndimage.find_objects(lab), 1):
    x0 = s[1].start / UP
    names[i] = "bar1" if x0 < 200 and s[0].stop / UP < 30 else "bar2" if s[0].stop / UP < 30 else "o" if x0 < 50 else "zen"

out = {"w": W, "h": H, "parts": {}}
for i, name in names.items():
    bmp = np.where(lab == i, 0, 255).astype(np.uint8)
    with tempfile.TemporaryDirectory() as d:
        Image.fromarray(bmp).convert("1").save(f"{d}/p.bmp")
        subprocess.run(["potrace", f"{d}/p.bmp", "-b", "svg", "--flat", "-u", "1", "-a", "1.0", "-O", "0.4", "-o", f"{d}/p.svg"], check=True)
        svg = Path(f"{d}/p.svg").read_text()
    d_attr = " ".join(re.findall(r'\sd="([^"]+)"', svg))
    out["parts"][name] = d_attr
# potrace coordinates: y up, in 4x pixels
out["transform"] = f"translate(0 {H}) scale({1/UP} {-1/UP})"
(ROOT / "src/logo.json").write_text(json.dumps(out))
print({k: len(v) for k, v in out["parts"].items()})
