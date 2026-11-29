"""Footage + voiceover reel builder (storytelling / faceless), driven by a JSON plan.

Usage:  python3 build_story.py plan.json [--preview] [--check] [--force] [--out PATH]

Never overwrites: an existing output gets the next free _vNN suffix (use --force to overwrite on purpose).
--check validates the plan (files, times, beats) and exits without rendering. Temp files go to a unique
temp folder that is removed afterwards (also on failure).

Plan (paths relative to the plan file):
{
  "fps": 30, "size": [1080, 1920], "out": "../Name_rawcut.mp4",
  "vo": "vo_tight.wav",
  "music": {"file": "/path/music.m4a", "gain": 0.14},            # optional
  "segments": [                                                   # back to back, out times in seconds
    {"out": [0.0, 3.7], "src": "../Clips/a.mp4", "start": 0.0, "speed": 1.0},
    {"out": [15.24, 15.85], "src": "../Clips/a.mp4", "start": 23.1,
     "zoom": {"scale": 2.1, "face": [[23.1, 753, 926], [23.5, 748, 945]]}}   # punch-in on a face (source time, x, y)
  ],
  "marks": [                                                      # all coordinates in output pixels
    {"type": "arrow", "t": 0.05, "dur": 0.8, "target": [640, 1000], "angle": 120, "length": 180},
    {"type": "circle", "t": 6.8, "dur": 0.9, "target": [620, 1040], "radius": 110},
    {"type": "glow", "t": 17.4, "dur": 0.9, "target": [380, 1270], "radius": 120, "color": "#2ECC71"},
    {"type": "arrow", "t": 5.0, "dur": 0.7, "keys": [[0, 740, 730], [0.35, 620, 830]], "angle": 60}
  ],
  "mark_sfx": {"file": "/path/ting.wav", "trim": 0.0, "gain": 0.45},   # optional, played on every mark
  "sfx": [{"t": 15.24, "file": "/path/boom.wav", "trim": 0.0, "gain": 0.6}],
  "beats": "beats.json"                                            # optional: the shared timing source (beats.py)
}

With "beats": every SFX event of the beat file that has a "file" is played at its play_at_s (transient on the
picture event); marks and sfx may say {"beat": "reveal", "beat_offset": 0.1} instead of "t".

Marks: "target" is tracked through the footage (Lucas-Kanade, needs opencv-python) unless "track": false;
"keys" = hand keyframes [t_rel, x, y] for motion too fast to track. "angle" = direction the arrow POINTS
(0 right, 90 down, 180 left, 270 up). Vary angles between arrows. Marks pop in fast and fade out fast.
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

PLAN = BASE = P = None
PREVIEW = False
FPS = 30; W, H = 1080, 1920; SEGS = []; END = 0.0; RED = "#E8361E"


def path(p): return p if os.path.isabs(p) else os.path.join(BASE, p)


def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def seg_of(t):
    for s in SEGS:
        if s["out"][0] <= t < s["out"][1]: return s
    return SEGS[-1]


def setup(plan_path, preview=False):
    """Load + validate the plan BEFORE any side effect. Raises DirectorError with one readable line."""
    global PLAN, BASE, P, PREVIEW, FPS, W, H, SEGS, END, RED
    PLAN = os.path.abspath(plan_path); BASE = os.path.dirname(PLAN)
    P = config.load_json(PLAN, "plan"); PREVIEW = preview
    if not isinstance(P, dict):
        raise DirectorError("plan must be a JSON object")
    FPS = P.get("fps", 30)
    try:
        W, H = (int(x) for x in P.get("size", [1080, 1920]))
    except (TypeError, ValueError):
        raise DirectorError("plan 'size' must be [width, height]")
    if not (isinstance(FPS, (int, float)) and 1 <= FPS <= 120) or W % 2 or H % 2 or not (16 <= W <= 8192 and 16 <= H <= 8192):
        raise DirectorError("fps 1..120 and an even size 16..8192 needed")
    SEGS = P.get("segments") or []
    if not SEGS:
        raise DirectorError("plan has no segments")
    errs = []
    prev_end = 0.0
    for k, s in enumerate(SEGS):
        o = s.get("out")
        if not (isinstance(o, list) and len(o) == 2 and all(isinstance(x, (int, float)) for x in o)) or o[1] <= o[0]:
            errs.append(f"segment {k}: 'out' must be [start, end] with end > start"); continue
        if abs(o[0] - prev_end) > 1e-3:
            errs.append(f"segment {k}: starts at {o[0]} but the previous ends at {prev_end} (segments are back to back)")
        prev_end = o[1]
        if not s.get("src") or not os.path.isfile(path(s["src"])):
            errs.append(f"segment {k}: source not found: {s.get('src')}")
        if s.get("speed", 1.0) <= 0:
            errs.append(f"segment {k}: speed must be > 0")
        if s.get("zoom") and not s["zoom"].get("face"):
            errs.append(f"segment {k}: zoom needs 'face' keyframes [[src_t, x, y], ...]")
    END = SEGS[-1]["out"][1] if not errs else prev_end
    if not P.get("vo") or not os.path.isfile(path(P["vo"])):
        errs.append(f"voiceover not found: {P.get('vo')}")
    if P.get("music") and not os.path.isfile(path(P["music"].get("file", ""))):
        errs.append(f"music not found: {P['music'].get('file')}")
    if P.get("mark_sfx") and not os.path.isfile(path(P["mark_sfx"].get("file", ""))):
        errs.append(f"mark_sfx not found: {P['mark_sfx'].get('file')}")
    beats = None
    if P.get("beats"):
        import beats as beats_mod
        try:
            beats = beats_mod.load(path(P["beats"]))
        except DirectorError as e:
            errs.append(f"beats: {e}")
        if beats:
            for b in beats["beats"]:
                for e in b.get("events", []):
                    if e["type"] == "sfx" and e.get("file"):
                        f = e["file"] if os.path.isabs(e["file"]) else os.path.join(os.path.dirname(path(P["beats"])), e["file"])
                        P.setdefault("sfx", []).append({"t": max(0.0, e["play_at_s"]), "file": f, "trim": 0.0, "gain": e.get("gain", 0.5), "_from_beat": b["id"]})
    for kind in ("marks", "sfx"):
        for k, m in enumerate(P.get(kind, []) or []):
            if "beat" in m:
                if not beats:
                    errs.append(f"{kind} {k}: refers to beat '{m['beat']}' but the plan has no valid 'beats' file"); continue
                b = next((x for x in beats["beats"] if x["id"] == m["beat"]), None)
                if not b:
                    errs.append(f"{kind} {k}: no beat '{m['beat']}'"); continue
                m["t"] = round(b["start_s"] + float(m.get("beat_offset", 0)), 4)
            if not isinstance(m.get("t"), (int, float)) or not 0 <= m["t"] <= END:
                errs.append(f"{kind} {k}: time {m.get('t')} outside 0..{END}")
            if kind == "sfx" and not os.path.isfile(path(m.get("file", ""))):
                errs.append(f"sfx {k}: file not found: {m.get('file')}")
            if kind == "marks":
                if m.get("type") not in ("arrow", "circle", "glow"):
                    errs.append(f"mark {k}: type must be arrow, circle or glow")
                if not isinstance(m.get("dur"), (int, float)) or m["dur"] <= 0:
                    errs.append(f"mark {k}: dur must be > 0")
                if "keys" not in m and not m.get("target"):
                    errs.append(f"mark {k}: needs 'target' [x, y] or 'keys'")
                if "keys" not in m and m.get("track", True):
                    try:
                        import cv2  # noqa: F401
                    except ImportError:
                        errs.append(f"mark {k}: tracking needs opencv-python (pip install opencv-python) or set \"track\": false / use \"keys\"")
    RED = P.get("mark_color", "#E8361E")
    if errs:
        raise DirectorError(f"plan has {len(errs)} problem(s): " + " | ".join(errs[:8]))


# ---------- video ----------
def zoom_filter(seg):
    """Punch-in (9 frames, ease-out) then slow creep, centred on a face that moves along hand keyframes.
    zoompan with d=1 per input frame; x/y are unzoomed input coords. 2x upscale first against jitter."""
    z = seg["zoom"]; Z = z.get("scale", 2.1); creep = z.get("creep", 0.12); punch = z.get("punch_frames", 9) / FPS
    L = seg["out"][1] - seg["out"][0]; src0 = seg.get("start", 0.0); face = z["face"]
    zx = (f"if(lt(it,{punch:.4f}),1+({Z - creep - 1:.3f})*(1-pow(1-it/{punch:.4f},3)),"
          f"{Z - creep:.3f}+{creep:.3f}*(it-{punch:.4f})/{max(L - punch, 0.01):.4f})")
    def pw(i):
        e = f"{face[-1][i]}"
        for a, b in reversed(list(zip(face, face[1:]))):
            s0, s1 = a[0] - src0, b[0] - src0
            e = f"if(lt(it,{s1:.3f}),{a[i]}+({b[i] - a[i]})*(it-{s0:.3f})/{max(s1 - s0, 0.001):.3f},{e})"
        return e
    return (f",scale={2 * W}:{2 * H}:flags=lanczos,zoompan=z='{zx}'"
            f":x='max(0,min(iw-iw/zoom,2*({pw(1)})-iw/zoom/2))':y='max(0,min(ih-ih/zoom,2*({pw(2)})-ih/zoom*0.45))'"
            f":d=1:s={W}x{H}:fps={FPS}")


def fit():
    """Scale + centre-crop any source to the output size (vertical stays vertical, 16:9 gets centre crop)."""
    return f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"


def seg_frames(t0, n):
    """Decode n grey frames from output time t0 exactly as the build shows them (for tracking)."""
    s = seg_of(t0); sp = s.get("speed", 1.0)
    cmd = [config.need_tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", f"{s.get('start', 0.0) + (t0 - s['out'][0]) * sp:.3f}", "-i", path(s["src"]),
           "-vf", f"setpts=PTS/{sp},fps={FPS},{fit()},format=gray", "-frames:v", str(n), "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W)


def track(t0, n, pt, box=70):
    import cv2
    fr = seg_frames(t0, n); x, y = map(float, pt); out = [(x, y)]
    for i in range(1, len(fr)):
        prev, cur = fr[i - 1], fr[i]
        mask = np.zeros_like(prev); x0, y0 = int(x), int(y)
        mask[max(0, y0 - box):y0 + box, max(0, x0 - box):x0 + box] = 255
        p0 = cv2.goodFeaturesToTrack(prev, 60, 0.01, 4, mask=mask)
        if p0 is not None:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, p0, None, winSize=(31, 31), maxLevel=3)
            d = (p1 - p0)[st[:, 0] == 1].reshape(-1, 2)
            if len(d): x += float(np.median(d[:, 0])); y += float(np.median(d[:, 1]))
        out.append((x, y))
    while len(out) < n: out.append(out[-1])
    a = np.array(out); k = np.ones(3) / 3
    return np.stack([np.convolve(np.pad(a[:, j], 1, mode="edge"), k, "valid") for j in range(2)], 1)


# ---------- marks ----------
def arrow_sprite(length, color, outline=10):
    """Straight block arrow pointing right, red fill + white outline + soft shadow. Returns (img, tip_xy)."""
    th = length * 0.26; hw = length * 0.30; hl = length * 0.42; pad = outline + 24
    w, h = int(length + 2 * pad), int(2 * hw + 2 * pad); cy = h / 2
    pts = [(pad, cy - th / 2), (pad + length - hl, cy - th / 2), (pad + length - hl, cy - hw), (pad + length, cy),
           (pad + length - hl, cy + hw), (pad + length - hl, cy + th / 2), (pad, cy + th / 2)]
    im = Image.new("RGBA", (w, h))
    sh = Image.new("RGBA", (w, h)); ImageDraw.Draw(sh).polygon([(x + 4, y + 7) for x, y in pts], fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.line(pts + [pts[0]], fill="white", width=outline * 2, joint="curve")
    d.polygon(pts, fill="white")
    inner = Image.new("RGBA", (w, h)); ImageDraw.Draw(inner).polygon(pts, fill=hexrgb(color) + (255,))
    im.alpha_composite(inner)
    return im, (pad + length + outline * 0.6, cy)


def render_mark(m, tr, d):
    n = len(tr); kind = m["type"]; col = m.get("color", RED if kind != "glow" else "#2ECC71")
    pop = 4; fade = 5
    if kind == "arrow":
        L = m.get("length", 180); ang = m.get("angle", 135); gap = m.get("gap", 24)
        spr, (tx, ty) = arrow_sprite(L, col)
    for f in range(n):
        t = f / FPS
        s = 0.6 + 0.4 * (1 - (1 - min(1, (f + 1) / pop)) ** 3)          # fast pop in
        s *= 1 + 0.08 * math.exp(-max(0, f - pop) / 3) if f >= pop else 1  # tiny settle
        a = 1.0 if f < n - fade else (n - f) / (fade + 1)               # fast fade out
        cx, cy = tr[f]
        canvas = Image.new("RGBA", (W, H))
        if kind == "arrow":
            poke = 10 * math.sin(t * 2 * math.pi * 2.2) if f >= pop else 0
            im = spr.resize((max(1, round(spr.width * s)), max(1, round(spr.height * s))), Image.LANCZOS)
            px, py = tx * s, ty * s
            rot = im.rotate(-ang, resample=Image.BICUBIC, expand=True)
            # tip position after rotation about the image centre
            ox, oy = px - im.width / 2, py - im.height / 2; r = math.radians(ang)
            rx = ox * math.cos(r) - oy * math.sin(r) + rot.width / 2; ry = ox * math.sin(r) + oy * math.cos(r) + rot.height / 2
            back = gap + poke
            gx, gy = cx - back * math.cos(r), cy - back * math.sin(r)
            canvas.alpha_composite(rot, (round(gx - rx), round(gy - ry)))
        elif kind == "circle":
            R = m.get("radius", 100) * s; prog = min(1, (f + 1) / 6)       # ring draws itself in 6 frames
            dr = ImageDraw.Draw(canvas); box = (cx - R, cy - R * 1.08, cx + R, cy + R * 1.08)
            dr.arc(box, -90, -90 + 360 * prog, fill=(255, 255, 255, 255), width=18)
            dr.arc(box, -90, -90 + 360 * prog, fill=hexrgb(col) + (255,), width=11)
        elif kind == "glow":
            R = m.get("radius", 110); pulse = 0.75 + 0.25 * math.sin(t * 2 * math.pi * 2)
            g = Image.new("RGBA", (W, H)); ImageDraw.Draw(g).ellipse((cx - R, cy - R, cx + R, cy + R), fill=hexrgb(col) + (int(150 * pulse),))
            canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(R * 0.45)))
            ImageDraw.Draw(canvas).ellipse((cx - R * .8, cy - R * .8, cx + R * .8, cy + R * .8), outline=hexrgb(col) + (int(230 * pulse),), width=6)
        if a < 1:
            al = canvas.getchannel("A").point(lambda v: int(v * a)); canvas.putalpha(al)
        canvas.save(os.path.join(d, f"{f:04d}.png"))


def render_marks(tmp):
    seqs = []
    for k, m in enumerate(P.get("marks", [])):
        n = round(m["dur"] * FPS)
        if "keys" in m:
            ts = [f / FPS for f in range(n)]; kt = [p[0] for p in m["keys"]]
            tr = np.stack([np.interp(ts, kt, [p[1] for p in m["keys"]]), np.interp(ts, kt, [p[2] for p in m["keys"]])], 1)
        elif m.get("track", True):
            tr = track(m["t"], n, m.get("track_point", m["target"]))
            off = np.array(m["target"]) - np.array(m.get("track_point", m["target"])); tr = tr + off
        else:
            tr = np.tile(np.array(m["target"], float), (n, 1))
        d = os.path.join(tmp, f"m{k}"); os.makedirs(d); render_mark(m, tr, d); seqs.append((m["t"], d))
    return seqs


# ---------- assemble ----------
def run_ff(args, what):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        raise DirectorError(f"ffmpeg failed ({what}): " + (r.stderr.strip().splitlines() or ["?"])[-1][:300])


def main(out_override=None, force=False):
    out = path(out_override or P.get("out", "out.mp4"))
    if PREVIEW: out = os.path.splitext(out)[0] + "_preview.mp4"
    if not os.path.isdir(os.path.dirname(out) or "."):
        raise DirectorError(f"output folder does not exist: {os.path.dirname(out)}")
    out = str(config.out_path(out, force=force, version=True))
    tmp = tempfile.mkdtemp(prefix="director_build_")
    try:
        seqs = render_marks(tmp)
        args = [config.need_tool("ffmpeg"), "-nostdin", "-v", "error", "-y"]; fc = []
        for i, s in enumerate(SEGS):
            a, b = s["out"]; sp = s.get("speed", 1.0)
            args += ["-ss", f"{s.get('start', 0.0):.3f}", "-t", f"{(b - a) * sp + 0.2:.3f}", "-i", path(s["src"])]
            zf = zoom_filter(s) if s.get("zoom") else ""
            fc.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{sp},fps={FPS},{fit()}{zf},setsar=1,trim=duration={b - a:.4f},setpts=PTS-STARTPTS[v{i}]")
        n = len(SEGS)
        fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[base]")
        last = "base"; idx = n
        for k, (t0, d) in enumerate(seqs):
            args += ["-framerate", str(FPS), "-itsoffset", f"{t0:.3f}", "-i", os.path.join(d, "%04d.png")]
            fc.append(f"[{last}][{idx}:v]overlay=eof_action=pass:format=auto[o{k}]"); last = f"o{k}"; idx += 1
        fc.append(f"[{last}]scale={W // 2}:{H // 2}[vout]" if PREVIEW else f"[{last}]null[vout]")
        args += ["-i", path(P["vo"])]; mix = [f"[{idx}:a]apad=whole_dur={END}[vo]"]; labels = ["[vo]"]; idx += 1
        if P.get("music"):
            mu = P["music"]; args += ["-i", path(mu["file"])]
            mix.append(f"[{idx}:a]atrim=0:{END},volume={mu.get('gain', 0.14)},afade=t=in:d=0.4,afade=t=out:st={max(0, END - 1.0)}:d=1.0[mu]")
            labels.append("[mu]"); idx += 1
        ev = list(P.get("sfx", []))
        if P.get("mark_sfx"):
            ev += [dict(P["mark_sfx"], t=m["t"]) for m in P.get("marks", [])]
        for k, e in enumerate(ev):
            args += ["-i", path(e["file"])]; ms = round(e["t"] * 1000)
            mix.append(f"[{idx}:a]atrim=start={e.get('trim', 0)},asetpts=PTS-STARTPTS,volume={e.get('gain', 0.5)},adelay={ms}|{ms}[s{k}]")
            labels.append(f"[s{k}]"); idx += 1
        # alimiter defaults to level=1 (make-up gain) -> always level=0
        mix.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{END},alimiter=limit=0.8:level=0[aout]")
        fc += mix
        part = out + ".part.mp4"
        args += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", str(END),
                 "-c:v", "libx264", "-crf", "23" if PREVIEW else "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", part]
        run_ff(args, "render")
        os.replace(part, out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        if os.path.exists(out + ".part.mp4"):
            os.remove(out + ".part.mp4")
    print("wrote", out)
    return out


def _cli():
    ap = argparse.ArgumentParser(description="Footage + voiceover reel builder driven by a JSON plan.")
    ap.add_argument("plan"); ap.add_argument("--preview", action="store_true", help="half size, faster, *_preview.mp4")
    ap.add_argument("--check", action="store_true", help="validate the plan only")
    ap.add_argument("--out", help="output path (default: plan 'out')"); ap.add_argument("--force", action="store_true", help="overwrite instead of _vNN")
    a = ap.parse_args()
    config.need_tool("ffmpeg")
    setup(a.plan, a.preview)
    if a.check:
        print(f"plan ok: {len(SEGS)} segments, {len(P.get('marks', []))} marks, {len(P.get('sfx', []))} sfx, {END:.2f} s @ {FPS} fps"); return
    main(a.out, a.force)


if __name__ == "__main__":
    config.main_guard(_cli)
