#!/usr/bin/env python3
"""Burned-in captions as a transparent PNG sequence (works without libass/drawtext), then overlay with ffmpeg.

  python3 captions.py <words.json | beats.json> <out_dir> <duration_s> [--font NAME_OR_PATH] [--size 82] [--y 1180]
         [--words 1] [--upper] [--stroke 7] [--color #FFFFFF] [--fps 60] [--w 1080] [--h 1920] [--force]

Reads Scribe word timings or a beats.json (same "words" list: one timing source for picture and captions).
Default = "storytelling" system: one word at a time, heavy font, white + black outline + shadow, quick pop.
Font: --font (path or family name), else Montserrat Black, else Arial Black/Helvetica, searched in the profile's
fonts_dir and the OS font folders (config.py); if none is found the script stops and lists the searched folders.
Overlay: ffmpeg -i rawcut.mp4 -framerate <fps> -i <out_dir>/frames/%05d.png -filter_complex
  "[0:v][1:v]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]" -map "[v]" -map 0:a -c:v libx264 -crf 18 -c:a copy final.mp4
Always pass the exact rawcut duration.
"""
import argparse, json, os, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

DEFAULT_FONTS = ["Montserrat-Black", "Montserrat Black", "Arial Black", "Arial-Black", "Helvetica Bold", "Helvetica", "DejaVuSans-Bold"]


def _cli():
    ap = argparse.ArgumentParser(description="Captions as transparent PNG frames.")
    ap.add_argument("words"); ap.add_argument("out"); ap.add_argument("dur", type=float)
    ap.add_argument("--font", default=None); ap.add_argument("--size", type=int, default=82); ap.add_argument("--y", type=int, default=1180)
    ap.add_argument("--words-per", "--words", dest="per", type=int, default=1); ap.add_argument("--upper", action="store_true")
    ap.add_argument("--stroke", type=int, default=7); ap.add_argument("--color", default="#FFFFFF"); ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--force", action="store_true", help="replace an existing frames/ folder")
    a = ap.parse_args()
    # ---- validate everything before writing anything
    if a.dur <= 0 or a.dur > 3600:
        raise DirectorError("duration must be in (0, 3600] seconds")
    if not (1 <= a.fps <= 240 and 16 <= a.w <= 8192 and 16 <= a.h <= 8192 and 8 <= a.size <= 1000 and a.per >= 1 and 0 <= a.y <= a.h):
        raise DirectorError("bad numbers: fps 1..240, w/h 16..8192, size 8..1000, words >= 1, 0 <= y <= h")
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", a.color):
        raise DirectorError(f"--color must be #RRGGBB, got {a.color}")
    d = config.load_json(a.words, "word timings")
    words = [w for w in (d.get("words") if isinstance(d, dict) else d) or [] if isinstance(w, dict) and w.get("type", "word") == "word"]
    if not words:
        raise DirectorError(f"{a.words}: no words of type 'word'")
    for w in words:
        if not isinstance(w.get("start"), (int, float)) or not isinstance(w.get("end"), (int, float)):
            raise DirectorError(f"{a.words}: every word needs numeric start/end")
    names = [a.font] if a.font else DEFAULT_FONTS          # an explicit --font never falls back silently
    FONT, dirs = config.find_font(names)
    if not FONT:
        raise DirectorError("caption font not found (" + ", ".join(names[:3]) + (" ..." if len(names) > 3 else "") + "). Searched: "
                            + "; ".join(str(x) for x in dirs) + ". Install it (Montserrat Black is free on Google Fonts), "
                            "set libraries.fonts_dir in the profile, or pass --font /path/to/font.ttf")
    if a.font and not os.path.isfile(a.font):
        print(f"note: font '{a.font}' -> {FONT}", file=sys.stderr)
    out = Path(a.out)
    fr = out / "frames"
    if fr.exists() and any(fr.iterdir()) and not a.force:
        raise DirectorError(f"{fr} already has frames (use --force to replace, or another out_dir)")
    if (out / "cues.json").exists() and not a.force:
        raise DirectorError(f"{out / 'cues.json'} exists (use --force)")
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    chunks = []; cur = []
    for w in words:   # break after N words or at punctuation
        cur.append(w)
        if len(cur) >= a.per or re.search(r"[.,!?;:]$", w["text"]):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    cues = []
    for i, c in enumerate(chunks):
        text = " ".join(re.sub(r"[.,!?;:]+$", "", w["text"]) for w in c)
        nxt = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else None
        end = nxt if nxt is not None and nxt - c[-1]["end"] < 0.4 else c[-1]["end"] + 0.2
        if c[0]["start"] < a.dur:
            cues.append((c[0]["start"], min(end, a.dur), text.upper() if a.upper else text))

    def render(text, scale):
        size = a.size; f = ImageFont.truetype(FONT, size)
        while f.getlength(text) > a.w - 180 and size > 20:
            size -= 2; f = ImageFont.truetype(FONT, size)
        f = ImageFont.truetype(FONT, max(1, round(size * scale))); st = max(1, round(a.stroke * scale))
        im = Image.new("RGBA", (a.w, a.h)); d = ImageDraw.Draw(im)
        sh = Image.new("RGBA", (a.w, a.h))
        ImageDraw.Draw(sh).text((a.w / 2, a.y + 8), text, font=f, anchor="mm", fill=(0, 0, 0, 170), stroke_width=st, stroke_fill=(0, 0, 0, 170))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        d.text((a.w / 2, a.y), text, font=f, anchor="mm", fill=a.color, stroke_width=st, stroke_fill="black")
        return im

    out.mkdir(parents=True, exist_ok=True)
    if fr.exists():
        shutil.rmtree(fr)         # only reached with --force
    fr.mkdir()
    blank = Image.new("RGBA", (a.w, a.h)); n = round(a.dur * a.fps); cache = {}
    for k in range(n):
        t = k / a.fps; cue = next((c for c in cues if c[0] <= t < c[1]), None); img = blank
        if cue:
            age = int((t - cue[0]) * a.fps); sc = 0.88 + 0.12 * (1 - (1 - min(1, age / 5)) ** 2)
            key = (cue[2], round(sc, 3)); img = cache.get(key) or cache.setdefault(key, render(cue[2], sc))
        img.save(fr / f"{k:05d}.png")
    (out / "cues.json").write_text(json.dumps(cues, ensure_ascii=False, indent=1))
    print(f"{n} frames, {len(cues)} cues, font {os.path.basename(FONT)}")


if __name__ == "__main__":
    config.main_guard(_cli)
