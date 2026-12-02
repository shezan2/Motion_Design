"""Footage plates for the how-to-book explainer: the user's four iPad recordings of the live site (2 Dec 2026), cut into
shots, cropped to the page (no status bar, Safari chrome or recording banner) and written as JPEG frames that the scene
loads frame by frame (html/plates/<shot>/NNNN.jpg + html/plates/plates.json). Then:
  - track.json: the page's vertical scroll offset per frame (phase correlation on a strip without sticky UI);
  - grid_long.jpg, profile_long.jpg: the scrolling list and profile stitched into long pages, so the film's camera can
    scroll them with its own easing (content coordinates = the first frame's plate coordinates);
  - clean-up of iPadOS overlays that are not the site: the floating keyboard key over Continue (form) and the scroll
    indicator (grid). Nothing of the site itself is changed.
    python3 edit/plates.py
"""
import json
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "html" / "plates"
U = Path("/root/.claude/uploads/8e4b6730-cb35-51ff-92e1-6d538a53c653")
REC = {1: U / "27ef3f93-ScreenRecording_12-02-2026_11-18-36_1.mov",   # home -> list -> Kellehershotz's profile
       2: U / "9a482271-ScreenRecording_12-02-2026_11-21-19_1.mov",   # Football list -> profile -> Book -> order options
       4: U / "08038e73-ScreenRecording_12-02-2026_11-21-19_1.mov"}   # place typed -> Continue -> checkout -> terms
# shot: (recording, start s, end s or None for a still, crop x, y, w, h, fps)
SHOTS = {
    "home":     (1, 0.40, None, 0, 264, 2388, 1404, 0),
    "grid1":    (1, 1.75, 3.75, 0, 264, 2388, 1404, 60),
    "profile":  (1, 7.00, 8.60, 0, 90, 2388, 1578, 60),
    "sheet":    (2, 4.25, 7.95, 1493, 120, 895, 1548, 30),
    "form":     (4, 0.00, 3.80, 1493, 120, 895, 1548, 30),
    "checkout": (4, 4.45, 8.45, 100, 110, 2200, 1558, 30),
}
if OUT.exists():
    shutil.rmtree(OUT)
meta = {}
for name, (r, a, b, x, y, w, h, fps) in SHOTS.items():
    d = OUT / name; d.mkdir(parents=True)
    vf = f"crop={w}:{h}:{x}:{y}" + (f",fps={fps}" if fps else "")
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{a}", "-i", str(REC[r])]
    cmd += (["-t", f"{b - a}"] if b else ["-frames:v", "1"])
    cmd += ["-vf", vf, "-q:v", "3", str(d / "%04d.jpg")]
    subprocess.run(cmd, check=True)
    n = len(list(d.glob("*.jpg")))
    meta[name] = {"rec": r, "src_start": a, "src_end": b, "crop": [x, y, w, h], "fps": fps, "frames": n}
    print(f"{name:9s} rec{r} {a:5.2f}-{b if b else a:5.2f} s  crop {w}x{h}+{x}+{y}  {n} frames")
(OUT / "plates.json").write_text(json.dumps(meta, indent=1))


# ---------------------------------------------------------------- scroll tracking
import numpy as np                     # noqa: E402  (only needed for the post steps)
from PIL import Image                  # noqa: E402


def _strip(shot, fr, x0, x1, y0, y1, k=2):
    im = Image.open(OUT / shot / f"{fr:04d}.jpg").convert("L").crop((x0, y0, x1, y1))
    a = np.asarray(im.resize((im.width // k, im.height // k))).astype(float)
    a -= a.mean()
    return a * np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1])[None, :]


def _dy(a, b):
    F = np.fft.fft2(a) * np.conj(np.fft.fft2(b))
    F /= np.abs(F) + 1e-9
    r = np.real(np.fft.ifft2(F))
    dy = np.unravel_index(np.argmax(r), r.shape)[0]
    return dy - r.shape[0] if dy > r.shape[0] // 2 else dy


STRIP = {"grid1": (0, 1700, 300, 1400), "profile": (0, 1900, 300, 1578), "sheet": (0, 895, 200, 1350),
         "form": (0, 895, 150, 1350), "checkout": (0, 2200, 250, 1558)}   # x0, x1, y0, y1: no sticky header/footer
track = {}
for shot, box in STRIP.items():
    off, prev = [0.0], _strip(shot, 1, *box)
    for fr in range(2, meta[shot]["frames"] + 1):
        cur = _strip(shot, fr, *box)
        off.append(off[-1] + 2 * _dy(prev, cur))
        prev = cur
    track[shot] = off
(OUT / "track.json").write_text(json.dumps(track))


# ---------------------------------------------------------------- long pages
def stitch(shot, fa, fb, cut, name):
    A = Image.open(OUT / shot / f"{fa:04d}.jpg")
    B = Image.open(OUT / shot / f"{fb:04d}.jpg")
    d = int(round(track[shot][fb - 1] - track[shot][fa - 1]))
    im = Image.new("RGB", (A.width, B.height + d))
    im.paste(A.crop((0, 0, A.width, cut)), (0, 0))                 # the page top from frame A
    im.paste(B.crop((0, cut - d, B.width, B.height)), (0, cut))     # the rest from frame B, below its floating header
    return im, d


grid, d = stitch("grid1", 1, 97, 1300, "grid_long.jpg")            # 2388 x 2462
g = np.asarray(grid).copy()
g[1290:1362, 2368:2388] = g[1200:1272, 2340:2360]                  # iOS scroll indicator -> the page's own margin
Image.fromarray(g).save(OUT / "grid_long.jpg", quality=92)
prof, d2 = stitch("profile", 24, 96, 1500, "profile_long.jpg")     # 2388 x 2494 (frame 24: the banner has loaded)
prof.save(OUT / "profile_long.jpg", quality=92)
co, d3 = stitch("checkout", 49, 61, 1250, "checkout_long.jpg")    # 2200 x 1900, terms not ticked yet
co.save(OUT / "checkout_long.jpg", quality=92)
print("long pages: grid scroll", d, "profile scroll", d2, "checkout scroll", d3)

# ---------------------------------------------------------------- the iPadOS keyboard key over Continue (form plate)
# The button and its margins are symmetric about x = 448, so the right end is rebuilt as the mirror of the left end.
for fp in sorted((OUT / "form").glob("*.jpg")):
    a = np.asarray(Image.open(fp).convert("RGB")).copy()
    if a[1450, 448].mean() < 80:                                   # only frames that show the black Continue button
        xs = np.arange(712, 866)
        a[1366:1506, xs] = a[1366:1506, 896 - xs]
        Image.fromarray(a).save(fp, quality=95)
print("form: keyboard key removed")

# ---------------------------------------------------------------- the iOS scroll indicator in the order sheet's margin
# (x 884-889, below the sheet's header, above its footer): the plain margin next to it is copied over it
for fp in sorted((OUT / "sheet").glob("*.jpg")):
    a = np.asarray(Image.open(fp).convert("RGB")).copy()
    a[112:1311, 882:892] = a[112:1311, 870:880]
    Image.fromarray(a).save(fp, quality=95)
print("sheet: scroll indicator removed")
