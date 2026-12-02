#!/usr/bin/env python3
"""Write an .srt subtitle file from word timings (the file Ozen delivers with every voiced film).

  python3 srt.py edit/beats.json --out final/<Name>.srt                 # words from beats.py build
  python3 srt.py edit/vo_words.json --out final/<Name>.srt --offset 0.4  # transcribe.py output; VO starts 0.4 s into the film
  python3 srt.py words.json --out x.srt --max-chars 32 --max-lines 2 --max-dur 5 --pause 0.45 [--force]

Input: any JSON with a "words" list of {"text", "start", "end"} in seconds (transcribe.py / Scribe / faster-whisper output,
or Director's edit/beats.json), or a bare list of such words. Items whose "type" is not "word" (spacing, audio events) are
skipped. Use the TIGHTENED words (the ones the film was cut to), not the raw take.

Cues break at sentence ends, at pauses >= --pause, and before a cue would exceed --max-lines x --max-chars or --max-dur.
Lines are balanced (two lines of similar length, broken at a space). A cue stays up until the next one starts when the gap
is shorter than --linger (no flicker), and never shorter than --min-dur. Text is copied exactly as spoken: fix spelling in
the transcript first, then re-run. Never overwrites without --force.
"""
import argparse, json, re, sys
from pathlib import Path

SENT_END = re.compile(r"[.!?…。！？]['\"”’)]*$")
CLAUSE_END = re.compile(r"[,;:–—，；：]['\"”’)]*$")


def die(msg, code=2):
    sys.stderr.write("error: " + msg + "\n")
    sys.exit(code)


def load_words(path):
    p = Path(path)
    if not p.is_file():
        die(f"input not found: {path}")
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        die(f"{path} is not valid JSON ({e.__class__.__name__}: {str(e)[:120]})")
    items = d if isinstance(d, list) else (d.get("words") if isinstance(d, dict) else None)
    if not isinstance(items, list):
        die(f"{path} has no \"words\" list (expected transcribe.py output or edit/beats.json)")
    words = []
    for w in items:
        if not isinstance(w, dict) or (w.get("type") not in (None, "word")):
            continue
        t = str(w.get("text", "")).strip()
        try:
            s, e = float(w["start"]), float(w["end"])
        except (KeyError, TypeError, ValueError):
            continue
        if t and e >= s:
            words.append((t, s, e))
    if not words:
        die(f"{path} contains no timed words")
    words.sort(key=lambda x: x[1])
    return words


def balance(text, max_chars, max_lines):
    """Split text into <= max_lines lines of similar length, breaking at spaces."""
    if len(text) <= max_chars or max_lines == 1:
        return [text]
    tokens = text.split(" ")
    best = None
    for i in range(1, len(tokens)):            # two-line split; more lines only if needed
        a, b = " ".join(tokens[:i]), " ".join(tokens[i:])
        worst = max(len(a), len(b))
        if best is None or worst < best[0]:
            best = (worst, [a, b])
    if best and best[0] <= max_chars or max_lines <= 2:
        return best[1] if best else [text]
    lines, cur = [], ""
    for t in tokens:                            # greedy fallback for 3+ lines
        if cur and len(cur) + 1 + len(t) > max_chars:
            lines.append(cur); cur = t
        else:
            cur = f"{cur} {t}".strip()
    return lines + ([cur] if cur else [])


def group(words, a):
    cues, cur = [], []
    limit = a.max_chars * a.max_lines
    for i, (t, s, e) in enumerate(words):
        if cur:
            text_len = len(" ".join(x[0] for x in cur)) + 1 + len(t)
            gap = s - cur[-1][2]
            cur_len = text_len - 1 - len(t)
            if (gap >= a.pause or text_len > limit or e - cur[0][1] > a.max_dur
                    or SENT_END.search(cur[-1][0])
                    or (CLAUSE_END.search(cur[-1][0]) and cur_len >= 0.6 * limit)):   # long cue: break at a comma
                cues.append(cur); cur = []
        cur.append((t, s, e))
    if cur:
        cues.append(cur)
    out = []
    for k, c in enumerate(cues):
        start, end = c[0][1], c[-1][2]
        nxt = cues[k + 1][0][1] if k + 1 < len(cues) else None
        if nxt is not None and nxt - end < a.linger:
            end = nxt                                   # stay up through short gaps
        if end - start < a.min_dur:
            end = start + a.min_dur if nxt is None else min(start + a.min_dur, max(nxt, end))
        out.append((max(0.0, start + a.offset), max(0.0, end + a.offset), " ".join(x[0] for x in c)))
    return out


def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000); m, ms = divmod(ms, 60_000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", help="JSON with a 'words' list (transcribe.py output or edit/beats.json)")
    ap.add_argument("--out", required=True, help="output .srt path")
    ap.add_argument("--max-chars", type=int, default=42, help="characters per line (default 42)")
    ap.add_argument("--max-lines", type=int, default=2, help="lines per cue (default 2; Ozen: two at most)")
    ap.add_argument("--max-dur", type=float, default=6.0, help="longest cue in seconds (default 6)")
    ap.add_argument("--min-dur", type=float, default=0.8, help="shortest cue in seconds (default 0.8)")
    ap.add_argument("--pause", type=float, default=0.45, help="a pause this long starts a new cue (default 0.45 s)")
    ap.add_argument("--linger", type=float, default=0.3, help="gaps shorter than this keep the cue up (default 0.3 s)")
    ap.add_argument("--offset", type=float, default=0.0, help="seconds to add (VO starts later in the film)")
    ap.add_argument("--force", action="store_true", help="overwrite an existing .srt")
    a = ap.parse_args()
    if a.max_chars < 8 or a.max_lines < 1 or a.max_dur <= 0 or a.min_dur < 0:
        die("--max-chars >= 8, --max-lines >= 1, --max-dur > 0 and --min-dur >= 0 please")
    out = Path(a.out)
    if out.exists() and not a.force:
        die(f"output exists: {out} (use --force to overwrite, or pick another name)")
    cues = group(load_words(a.words), a)
    blocks = []
    for n, (s, e, text) in enumerate(cues, 1):
        blocks.append(f"{n}\n{ts(s)} --> {ts(e)}\n" + "\n".join(balance(text, a.max_chars, a.max_lines)) + "\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(blocks), encoding="utf-8")
    longest = max(len(line) for b in blocks for line in b.splitlines()[2:]) if blocks else 0
    print(f"{len(cues)} cues -> {out}  (longest line {longest} chars, ends {ts(cues[-1][1]) if cues else '-'})")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        die("interrupted", 130)
    except OSError as e:
        die(f"{e.__class__.__name__}: {e}")
