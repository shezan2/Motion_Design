"""Footage plates for the Telegram-notifications tutorial: the user's iPad recording (3 Dec 2026, 12:57) of the
photographer dashboard -> Settings -> Notifications -> Connect Telegram -> the Outtakes bot -> Start -> Connected.
Cut into shots, cropped to the page (no status bar, Safari chrome, or the Telegram chat list) and written as JPEG frames
(html/plates/<shot>/NNNN.jpg + plates.json).

Privacy: the recording shows the account's email (sidebar footer, account menu, My account, Notifications), phone
number (My account) and bank digits (Payouts card). Those spots are blurred in every frame they appear in; the Telegram
chat list (other people's chats) is never in a crop. Nothing else of the site is changed.
    python3 edit/plates.py
"""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "html" / "plates"
REC = Path("/root/.claude/uploads/8e4b6730-cb35-51ff-92e1-6d538a53c653/9969cbb2-ScreenRecording_12-03-2026_12-57-16_1.mov")
WEB = (0, 112, 2370, 1556)          # x, y, w, h: below Safari's address bar
TG = (798, 62, 1572, 1606)          # the bot chat only: right of the split divider (x 796), below the status bar
# shot: (start s, end s or None for a still, crop, fps)
SHOTS = {
    "dash":  (2.55, None, WEB, 0),     # dashboard after its scroll, before the account menu opens
    "menu":  (2.60, 3.60, WEB, 60),    # the account menu pops in at 2.667 s (frame ~5)
    "acct":  (5.50, None, WEB, 0),     # Settings -> My account (the nav we tap Notifications in)
    "notif": (7.40, 8.78, WEB, 60),    # Notifications; the Connect Telegram press shows at 8.633-8.75 s (frames ~75-82)
    "tg":    (11.50, 18.50, TG, 30),   # the bot chat: card 12.33 s, tooltip off 14.95, press 15.0, /start 15.92, Connected 16.55
}
# blur boxes in crop coordinates (x0, y0, x1, y1), per shot
BLUR = {
    "dash":  [(126, 1482, 380, 1524), (1150, 1306, 1475, 1380)],                       # footer email; payout bank + digits
    "menu":  [(126, 1482, 380, 1524), (1150, 1306, 1475, 1380), (40, 900, 420, 960)],  # + the menu's account email
    "acct":  [(126, 1482, 380, 1524), (1534, 466, 1890, 518), (1534, 656, 1730, 708)], # + email and phone fields
    "notif": [(126, 1482, 380, 1524), (1056, 328, 1384, 368)],                          # + "To <email>"
    "tg":    [],
}

if OUT.exists():
    shutil.rmtree(OUT)
meta = {}
for name, (a, b, (x, y, w, h), fps) in SHOTS.items():
    d = OUT / name
    d.mkdir(parents=True)
    vf = f"crop={w}:{h}:{x}:{y}" + (f",fps={fps}" if fps else "")
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{a}", "-i", str(REC)]
    cmd += (["-t", f"{b - a}"] if b else ["-frames:v", "1"])
    cmd += ["-vf", vf, "-q:v", "2", str(d / "%04d.jpg")]
    subprocess.run(cmd, check=True)
    files = sorted(d.glob("*.jpg"))
    for fp in files:
        if not BLUR[name]:
            break
        im = Image.open(fp).convert("RGB")
        for box in BLUR[name]:
            region = im.crop(box)
            im.paste(region.filter(ImageFilter.GaussianBlur(11)), box[:2])
        im.save(fp, quality=95)
    meta[name] = {"src_start": a, "src_end": b, "crop": [x, y, w, h], "fps": fps, "frames": len(files)}
    print(f"{name:6s} {a:5.2f}-{b if b else a:5.2f} s  crop {w}x{h}+{x}+{y}  {len(files)} frames, {len(BLUR[name])} blur boxes")
(OUT / "plates.json").write_text(json.dumps(meta, indent=1))
