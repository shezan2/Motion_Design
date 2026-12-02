#!/usr/bin/env python3
"""One timing source for picture, captions, marks and SFX (spec: reference/beats.md, schema: schema/beats.schema.json).

  python3 beats.py build    --words vo_words.json --cues cues.json --out-dir edit/ [--fps 30] [--audio vo.wav | --duration 42.5] [--force]
  python3 beats.py build    --cues cues.json --out-dir edit/ --duration 20 [--fps 30]   film without voice: every cue needs at_s
  python3 beats.py validate edit/beats.json
  python3 beats.py export   edit/beats.json --out-dir edit/ [--fps 60] [--formats json,ts,js] [--force]
  python3 beats.py show     edit/beats.json
  python3 beats.py sfx-plan edit/beats.json            print the SFX list in build_story.py's plan format

Inputs
  words  Scribe format {"words": [{"text", "start", "end", "type"}]} (type other than "word" is ignored)
  cues   JSON list (or {"beats": [...]}) of {"id", "phrase"|"word"|"at_s", ...} or a text file with one cue per line:
             hook: nobody knows          phrase (searched in order after the previous cue)
             reveal @ 14                 word index
             cta @ 41.20s                absolute seconds
Outputs (written next to each other in --out-dir; existing files need --force)
  beats.json  canonical: seconds + derived frames, words included (captions.py reads it directly)
  beats.ts    Remotion: typed BEATS / WORDS, frame numbers at the stated fps, helpers beat(id), f(seconds)
  beats.js    HyperFrames / plain HTML: window.BEATS (also CommonJS module.exports)
Import:  from beats import load;  b = load("edit/beats.json")
"""
import argparse, hashlib, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

SCHEMA_ID = "director.beats/1"
SCHEMA_FILE = Path(__file__).resolve().parent.parent / "schema" / "beats.schema.json"
EVENT_TYPES = {"sfx", "transition", "mark", "caption", "cut", "zoom", "graphic", "music", "custom"}
ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
EPS = 1e-6


def norm(t):
    return re.sub(r"[^\w']+", "", t.lower(), flags=re.UNICODE).strip("'")


def load_words(path):
    d = config.load_json(path, "word timings")
    raw = d.get("words") if isinstance(d, dict) else d
    if not isinstance(raw, list) or not raw:
        raise DirectorError(f"{path}: expected {{\"words\": [...]}} with at least one word")
    out = []
    for k, w in enumerate(raw):
        if not isinstance(w, dict) or w.get("type", "word") != "word":
            continue
        try:
            s, e = float(w["start"]), float(w["end"])
        except (KeyError, TypeError, ValueError):
            raise DirectorError(f"{path}: word {k} needs numeric start/end")
        out.append({"i": len(out), "text": str(w.get("text", "")).strip(), "start": round(s, 4), "end": round(e, 4), "type": "word"})
    if not out:
        raise DirectorError(f"{path}: no entries of type 'word'")
    return out


CUE_LINE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_-]*)\s*(?::\s*(.+?)|@\s*([0-9.]+)\s*(s)?)\s*$")


def load_cues(path):
    p = config.require_file(path, "cue list")
    txt = p.read_text(encoding="utf-8")
    try:
        d = json.loads(txt)
        cues = d.get("beats") if isinstance(d, dict) else d
        if not isinstance(cues, list):
            raise DirectorError(f"{path}: expected a list of cues or {{\"beats\": [...]}}")
        return cues
    except json.JSONDecodeError:
        pass
    cues = []
    for n, line in enumerate(txt.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = CUE_LINE.match(line)
        if not m:
            raise DirectorError(f"{path}:{n}: cannot parse '{line.strip()}' (use 'id: phrase', 'id @ 14' or 'id @ 12.5s')")
        cid, phrase, num, sec = m.groups()
        if phrase is not None:
            cues.append({"id": cid, "phrase": phrase.strip().strip('"')})
        elif sec:
            cues.append({"id": cid, "at_s": float(num)})
        else:
            if not num.isdigit():
                raise DirectorError(f"{path}:{n}: word index must be an integer (add 's' for seconds)")
            cues.append({"id": cid, "word": int(num)})
    return cues


def find_phrase(words, phrase, start, occurrence=1, what=""):
    toks = [norm(t) for t in phrase.split() if norm(t)]
    if not toks:
        raise DirectorError(f"{what}: empty phrase")
    seq = [norm(w["text"]) for w in words]
    hits = 0
    for i in range(start, len(seq) - len(toks) + 1):
        if seq[i:i + len(toks)] == toks:
            hits += 1
            if hits == occurrence:
                return i
    ctx = " ".join(w["text"] for w in words[start:start + 12])
    raise DirectorError(f"{what}: phrase '{phrase}' (occurrence {occurrence}) not found after word {start} ('{ctx} ...')")


def resolve_point(c, words, cursor, what, pre="", default=None):
    """Return (time_s, word_index or None, phrase or None) for keys phrase/word/at_s with an optional prefix ('end_')."""
    if c.get(pre + "phrase"):
        i = find_phrase(words, c[pre + "phrase"], cursor if not c.get(pre + "anywhere") else 0, int(c.get(pre + "occurrence", 1)), what)
        if pre == "end_":
            i += len([t for t in c[pre + "phrase"].split() if norm(t)]) - 1
            return words[i]["end"], i, c[pre + "phrase"]
        return words[i]["start"], i, c[pre + "phrase"]
    if c.get(pre + "word") is not None:
        i = c[pre + "word"]
        if not isinstance(i, int) or not 0 <= i < len(words):
            raise DirectorError(f"{what}: {pre}word {i} outside 0..{len(words) - 1}")
        return (words[i]["end"] if pre == "end_" else words[i]["start"]), i, None
    if c.get(pre + "at_s") is not None:
        return float(c[pre + "at_s"]), None, None
    if default is not None:
        return default, None, None
    raise DirectorError(f"{what}: needs 'phrase', 'word' or 'at_s'")


def build(words, cues, fps, duration, src, cue_base=None, out_base=None):
    if not cues:
        raise DirectorError("cue list is empty")
    beats, cursor, seen = [], 0, set()
    for n, c in enumerate(cues):
        if not isinstance(c, dict):
            raise DirectorError(f"cue {n}: expected an object")
        cid = c.get("id")
        what = f"cue '{cid}'"
        if not cid or not ID_RE.match(str(cid)):
            raise DirectorError(f"cue {n}: id '{cid}' must start with a letter (letters, digits, _ -)")
        if cid in seen:
            raise DirectorError(f"{what}: duplicate id")
        seen.add(cid)
        t, wi, phrase = resolve_point(c, words, cursor, what)
        t = max(0.0, t - float(c.get("pre_s", 0)))
        if wi is not None:
            cursor = wi + 1
        b = {"id": cid, "start_s": round(t, 4), "anchor": {"word": wi, "text": words[wi]["text"], "phrase": phrase,
                                                         "word_start_s": words[wi]["start"]} if wi is not None else None}
        for k in ("label", "transition_id"):
            if c.get(k):
                b[k] = c[k]
        if any(c.get(k) is not None for k in ("end_phrase", "end_word", "end_at_s")):
            e, _, _ = resolve_point(c, words, wi or 0, what + " end", pre="end_")
            b["end_s"] = round(e + float(c.get("post_s", 0)), 4)
        evs = []
        for k, ev in enumerate(c.get("events", []) or []):
            ew = f"{what} event {k}"
            if not isinstance(ev, dict) or ev.get("type") not in EVENT_TYPES:
                raise DirectorError(f"{ew}: type must be one of {', '.join(sorted(EVENT_TYPES))}")
            et, ewi, _ = resolve_point(ev, words, wi or 0, ew, default=t)
            et += float(ev.get("delay_s", 0))
            e = {k2: v for k2, v in ev.items() if k2 not in ("phrase", "word", "occurrence", "anywhere", "delay_s")}
            e["at_s"] = round(et, 4)
            e["anchor_word"] = ewi
            if e.get("file") and cue_base is not None and not Path(e["file"]).is_absolute():
                fp = (cue_base / e["file"]).resolve()      # relative to the cue file, stored relative to beats.json
                e["file"] = _rel(fp, out_base) if out_base else str(fp)
            evs.append(e)
        b["events"] = evs
        beats.append(b)
    for k, b in enumerate(beats):
        if "end_s" not in b:
            b["end_s"] = beats[k + 1]["start_s"] if k + 1 < len(beats) else round(duration, 4)
        inside = [w["i"] for w in words if w["start"] >= b["start_s"] - EPS and w["start"] < b["end_s"] - EPS]
        if inside:
            b["words"] = [inside[0], inside[-1]]
    doc = {"schema": SCHEMA_ID, "fps": fps, "duration_s": round(duration, 4), "source": src, "words": words, "beats": beats}
    return derive(doc)


def derive(doc, fps=None):
    """(Re)compute frame numbers and SFX play times for doc['fps'] (or a new fps)."""
    if fps:
        doc["fps"] = fps
    F = doc["fps"]
    fr = lambda s: int(round(s * F))
    doc["duration_f"] = max(1, fr(doc["duration_s"]))
    for b in doc["beats"]:
        b["start_f"], b["end_f"] = fr(b["start_s"]), fr(b["end_s"])
        for e in b.get("events", []):
            e["at_f"] = fr(e["at_s"])
            if e["type"] == "sfx":
                e["play_at_s"] = round(e["at_s"] + float(e.get("offset_s", 0)) - float(e.get("onset_s", 0)), 4)
                e["play_at_f"] = fr(e["play_at_s"])
    return doc


def validate(doc, base=None):
    """Return a list of error strings (empty = valid). Own checks always run; jsonschema adds structure checks when installed."""
    errs = []
    try:
        import jsonschema  # noqa: F401
        schema = json.loads(SCHEMA_FILE.read_text())
        v = jsonschema.Draft202012Validator(schema)
        errs += [f"schema: {'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in v.iter_errors(doc)]
    except ImportError:
        pass
    if doc.get("schema") != SCHEMA_ID:
        errs.append(f"schema must be '{SCHEMA_ID}'")
    fps, dur = doc.get("fps"), doc.get("duration_s")
    if not isinstance(fps, (int, float)) or fps <= 0:
        errs.append("fps must be > 0"); fps = 30
    if not isinstance(dur, (int, float)) or dur <= 0:
        errs.append("duration_s must be > 0"); dur = float("inf")
    tol = 1.0 / fps + EPS
    words = doc.get("words", [])
    for a, b in zip(words, words[1:]):
        if b["start"] < a["start"] - EPS:
            errs.append(f"words not monotonic at {b['i']} ('{b['text']}' {b['start']} < {a['start']})")
    for w in words:
        if w["end"] < w["start"] - EPS:
            errs.append(f"word {w['i']} ends before it starts")
        if w["end"] > dur + tol:
            errs.append(f"word {w['i']} '{w['text']}' ends at {w['end']} after the audio ({dur})")
    beats = doc.get("beats", [])
    ids = [b.get("id") for b in beats]
    for d in sorted({i for i in ids if ids.count(i) > 1}):
        errs.append(f"duplicate beat id '{d}'")
    prev = None
    for b in beats:
        bid = b.get("id")
        if not isinstance(bid, str) or not ID_RE.match(bid):
            errs.append(f"beat id '{bid}' invalid")
        s, e = b.get("start_s", -1), b.get("end_s", -1)
        if s < 0 or e < 0:
            errs.append(f"beat '{bid}': negative time"); continue
        if e <= s + EPS:
            errs.append(f"beat '{bid}': end {e} not after start {s}")
        elif (e - s) * fps < 1 - EPS:
            errs.append(f"beat '{bid}': shorter than one frame at {fps} fps")
        if e > dur + tol:
            errs.append(f"beat '{bid}': ends at {e} after the audio ({dur})")
        if prev:
            if s < prev["start_s"] - EPS:
                errs.append(f"beat '{bid}' starts before '{prev['id']}' (not monotonic)")
            elif s < prev["end_s"] - EPS:
                errs.append(f"beat '{bid}' overlaps '{prev['id']}' ({s} < {prev['end_s']})")
        for k, ev in enumerate(b.get("events", []) or []):
            w = f"beat '{bid}' event {k} ({ev.get('type')})"
            if ev.get("type") not in EVENT_TYPES:
                errs.append(f"{w}: unknown type")
            at = ev.get("at_s")
            if not isinstance(at, (int, float)) or at < -EPS or at > dur + tol:
                errs.append(f"{w}: at_s {at} outside 0..{dur}")
            if ev.get("type") == "sfx":
                pa = ev.get("play_at_s", at)
                if isinstance(pa, (int, float)) and pa < -EPS:
                    errs.append(f"{w}: sound would have to start at {pa:.3f} s (before 0): reduce onset_s/offset_s or move the beat")
                if ev.get("file") and base is not None:
                    fp = Path(ev["file"]) if Path(ev["file"]).is_absolute() else base / ev["file"]
                    if not fp.exists():
                        errs.append(f"{w}: file not found: {ev['file']}")
        prev = b
    return errs


def load(path, strict=True):
    doc = config.load_json(path, "beats")
    errs = validate(doc, Path(path).resolve().parent)
    if errs and strict:
        raise DirectorError(f"{path}: {len(errs)} problem(s): " + " | ".join(errs[:5]))
    return doc


def by_id(doc, bid):
    b = next((b for b in doc["beats"] if b["id"] == bid), None)
    if not b:
        raise DirectorError(f"no beat '{bid}' (have: {', '.join(x['id'] for x in doc['beats'])})")
    return b


# --------------------------------------------------------------------------- exporters
def to_ts(doc):
    F = doc["fps"]
    B = [{"id": b["id"], "label": b.get("label"), "start": b["start_f"], "end": b["end_f"], "dur": b["end_f"] - b["start_f"],
          "startS": b["start_s"], "endS": b["end_s"], "transitionId": b.get("transition_id"),
          "words": b.get("words"), "events": [{"type": e["type"], "at": e["at_f"], "atS": e["at_s"],
                                               **({"playAt": e["play_at_f"], "playAtS": e["play_at_s"]} if e["type"] == "sfx" else {}),
                                               **{k: e[k] for k in ("id", "sfx", "file", "gain", "transition_id", "dur_s", "data", "note") if k in e}}
                                              for e in b.get("events", [])]} for b in doc["beats"]]
    W = [{"i": w["i"], "text": w["text"], "start": int(round(w["start"] * F)), "end": int(round(w["end"] * F)), "startS": w["start"], "endS": w["end"]}
         for w in doc.get("words", [])]
    j = lambda x: json.dumps(x, ensure_ascii=False, indent=1)
    return f"""// GENERATED by director/scripts/beats.py from beats.json — do not edit; re-run `beats.py export`.
// Frames at {F} fps. Seconds are canonical (beats.json); frames are derived.
export const FPS = {F};
export const DURATION_FRAMES = {doc['duration_f']};
export const DURATION_S = {doc['duration_s']};

export type BeatEvent = {{type: string; at: number; atS: number; playAt?: number; playAtS?: number; id?: string; sfx?: string | null;
  file?: string | null; gain?: number; transition_id?: string | null; dur_s?: number; data?: Record<string, unknown>; note?: string}};
export type Beat = {{id: string; label?: string | null; start: number; end: number; dur: number; startS: number; endS: number;
  transitionId?: string | null; words?: number[] | null; events: BeatEvent[]}};
export type Word = {{i: number; text: string; start: number; end: number; startS: number; endS: number}};

export const BEATS: Beat[] = {j(B)};
export const WORDS: Word[] = {j(W)};

export const beat = (id: string): Beat => {{
  const b = BEATS.find((x) => x.id === id);
  if (!b) throw new Error(`beats.ts: no beat "${{id}}"`);
  return b;
}};
export const f = (seconds: number): number => Math.round(seconds * FPS);
"""


def to_js(doc):
    data = {"fps": doc["fps"], "duration_s": doc["duration_s"], "duration_f": doc["duration_f"], "beats": doc["beats"], "words": doc.get("words", [])}
    return ("// GENERATED by director/scripts/beats.py from beats.json — do not edit; re-run `beats.py export`.\n"
            "// Classic script: <script src=\"beats.js\"></script> then window.BEATS. In Node: require('./beats.js').\n"
            "(function (g) {\n  var BEATS = " + json.dumps(data, ensure_ascii=False) + ";\n"
            "  BEATS.beat = function (id) { for (var i = 0; i < BEATS.beats.length; i++) if (BEATS.beats[i].id === id) return BEATS.beats[i];"
            " throw new Error('beats.js: no beat ' + id); };\n"
            "  if (typeof module !== 'undefined' && module.exports) module.exports = BEATS;\n  g.BEATS = BEATS;\n"
            "})(typeof window !== 'undefined' ? window : globalThis);\n")


def write_outputs(doc, out_dir, formats, force):
    out_dir = Path(out_dir)
    if not out_dir.is_dir():
        raise DirectorError(f"output folder not found: {out_dir}")
    targets = {"json": out_dir / "beats.json", "ts": out_dir / "beats.ts", "js": out_dir / "beats.js"}
    unknown = set(formats) - set(targets)
    if unknown:
        raise DirectorError(f"unknown format(s): {', '.join(sorted(unknown))} (json, ts, js)")
    paths = {k: config.out_path(targets[k], force=force) for k in formats}   # check all before writing any
    body = {"json": lambda: json.dumps(doc, ensure_ascii=False, indent=1) + "\n", "ts": lambda: to_ts(doc), "js": lambda: to_js(doc)}
    for k, p in paths.items():
        config.atomic_write(p, body[k]())
    return paths


def sfx_plan(doc, base):
    out = []
    for b in doc["beats"]:
        for e in b.get("events", []):
            if e["type"] == "sfx" and e.get("file"):
                f = e["file"] if Path(e["file"]).is_absolute() else str((base / e["file"]).resolve())
                out.append({"t": max(0.0, e["play_at_s"]), "file": f, "trim": 0.0, "gain": e.get("gain", 0.5), "beat": b["id"]})
    return out


# --------------------------------------------------------------------------- cli
def _cli():
    ap = argparse.ArgumentParser(description="Build, validate and export the shared beat file.", formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("Inputs", 1)[1] if "Inputs" in __doc__ else None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build", help="words + cues -> beats.json/.ts/.js")
    p.add_argument("--words", help="word timings (omit for a film without voice: then every cue needs at_s, and --duration or --audio)")
    p.add_argument("--cues", required=True); p.add_argument("--out-dir", required=True)
    p.add_argument("--fps", type=float, default=30); p.add_argument("--audio"); p.add_argument("--duration", type=float)
    p.add_argument("--formats", default="json,ts,js"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("validate", help="check a beats.json"); p.add_argument("beats")
    p = sub.add_parser("export", help="re-export ts/js (optionally at another fps)"); p.add_argument("beats"); p.add_argument("--out-dir", required=True)
    p.add_argument("--fps", type=float); p.add_argument("--formats", default="ts,js"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("show", help="table of beats"); p.add_argument("beats")
    p = sub.add_parser("sfx-plan", help="SFX events in build_story plan format"); p.add_argument("beats")
    a = ap.parse_args()

    if a.cmd == "build":
        if a.fps <= 0 or a.fps > 240:
            raise DirectorError("--fps must be in (0, 240]")
        if a.words:
            words = load_words(a.words)
        else:                                   # film without voice (picture + music/SFX first): cues are timed by at_s
            words = []
            if not (a.audio or a.duration):
                raise DirectorError("no --words (a film without voice): give --duration S or --audio <music file>, and time every cue with at_s")
        cues = load_cues(a.cues)
        if a.audio:
            _, dur = audio_duration(a.audio)
        elif a.duration:
            dur = a.duration
        else:
            dur = words[-1]["end"] + 0.5
            print(f"note: no --audio/--duration, using last word end + 0.5 s = {dur:.2f} s", file=sys.stderr)
        out_dir = Path(a.out_dir).resolve()
        rel = lambda p: _rel(Path(p).resolve(), out_dir)
        src = {"words": rel(a.words) if a.words else None,
               "words_sha256": hashlib.sha256(Path(a.words).read_bytes()).hexdigest() if a.words else None,
               "audio": rel(a.audio) if a.audio else None, "cues": rel(a.cues)}
        if not a.words:                         # schema: source.words is a string when present; omit it without voice
            src.pop("words"); src.pop("words_sha256")
        doc = build(words, cues, int(a.fps) if float(a.fps).is_integer() else a.fps, dur, src,
                    cue_base=Path(a.cues).resolve().parent, out_base=out_dir)
        errs = validate(doc, out_dir)
        if errs:
            raise DirectorError(f"{len(errs)} problem(s), nothing written: " + " | ".join(errs[:6]))
        paths = write_outputs(doc, out_dir, [f.strip() for f in a.formats.split(",") if f.strip()], a.force)
        print(f"{len(doc['beats'])} beats, {len(doc['words'])} words, {doc['duration_s']} s @ {doc['fps']} fps -> " + ", ".join(p.name for p in paths.values()))
    elif a.cmd == "validate":
        doc = config.load_json(a.beats, "beats")
        errs = validate(doc, Path(a.beats).resolve().parent)
        if errs:
            for e in errs:
                print("  -", e, file=sys.stderr)
            config.die(f"{a.beats}: {len(errs)} problem(s)", 1)
        print(f"ok: {len(doc['beats'])} beats, {doc['duration_s']} s @ {doc['fps']} fps")
    elif a.cmd == "export":
        doc = load(a.beats)
        if a.fps:
            if a.fps <= 0 or a.fps > 240:
                raise DirectorError("--fps must be in (0, 240]")
            doc = derive(doc, int(a.fps) if float(a.fps).is_integer() else a.fps)
        fm = [f.strip() for f in a.formats.split(",") if f.strip()]
        if "json" in fm and Path(a.out_dir).resolve() == Path(a.beats).resolve().parent and not a.force:
            raise DirectorError("exporting json into the source folder would replace beats.json: use --force")
        paths = write_outputs(doc, a.out_dir, fm, a.force)
        print("wrote " + ", ".join(str(p) for p in paths.values()))
    elif a.cmd == "show":
        doc = load(a.beats, strict=False)
        print(f"{'id':16} {'start':>8} {'end':>8} {'frames':>11}  anchor / events")
        for b in doc["beats"]:
            an = (b.get("anchor") or {}).get("text") or ""
            ev = ", ".join(e["type"] + (f":{e.get('sfx') or e.get('transition_id') or ''}" if e["type"] in ("sfx", "transition") else "") for e in b.get("events", []))
            print(f"{b['id']:16} {b['start_s']:8.3f} {b['end_s']:8.3f} {b['start_f']:5d}-{b['end_f']:<5d}  {an}  {ev}")
    elif a.cmd == "sfx-plan":
        doc = load(a.beats)
        print(json.dumps(sfx_plan(doc, Path(a.beats).resolve().parent), indent=1))


def _rel(p, base):
    try:
        import os
        return os.path.relpath(p, base)
    except ValueError:      # other drive on Windows
        return str(p)


def audio_duration(path):
    j = config.ffprobe_json(path)
    d = float(j.get("format", {}).get("duration") or 0)
    if d <= 0:
        raise DirectorError(f"cannot read a duration from {path}")
    return j, d


if __name__ == "__main__":
    config.main_guard(_cli)
