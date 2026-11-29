#!/usr/bin/env python3
"""Delivery QA: runs the delivery checklist as MEASUREMENTS and writes a report with PASS / WARN / FAIL per item.

  python3 qa.py <final.mp4> [--platform reels|tiktok|shorts|none] [--brief brief.md] [--beats beats.json]
                [--captions captions.json] [--reference <ref analysis.json>] [--plan-duration 45]
                [--target-lufs -14] [--out <dir>] [--fast]

Writes <video dir>/qa/<name>/vNN/ (new folder per run, never overwritten): report.md, report.json, sheet.jpg
(timestamps), profile.png (speed per frame), safezones.jpg (text-like boxes found in the platform deadzones) and,
with --reference, self_analysis/ (ref_analyze of the final) + a gap list for v2.
Exit code: 0 = no FAIL · 1 = at least one FAIL · 2 = bad input.

Each item says HOW it was judged: measured (a number from the file), estimated (a heuristic that can be wrong,
shown on a picture for confirmation) or needs-human (cannot be measured; listed so it is not forgotten).

--captions: [{"start_s":1.2,"end_s":2.0,"box":[x,y,w,h],"color":"#ffffff","text":"..."}], box in output pixels.
            (Also read from beats.json key "captions" if present.)
--reference: analysis.json written by ref_analyze.py for the reference video.
"""
import argparse, json, math, os, pathlib, re, shutil, subprocess, sys, time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_check as RC  # noqa: E402
RA = RC.RA

ZONES = json.loads((HERE.parent / "reference" / "safezones.json").read_text())
PLATFORM_MAX_S = {"reels": 180, "tiktok": 600, "shorts": 180, "none": None}
STD_FPS = (23.976, 24, 25, 29.97, 30, 48, 50, 59.94, 60)


class Report:
    def __init__(self):
        self.items = []

    def add(self, group, name, status, value, target="", basis="measured", negative="", note=""):
        self.items.append({"group": group, "item": name, "status": status, "value": value, "target": target,
                           "basis": basis, "negative": negative, "note": note})

    def worst(self):
        order = {"FAIL": 3, "WARN": 2, "PASS": 1, "INFO": 0, "SKIP": 0}
        return max((order[i["status"]] for i in self.items), default=0)


def parse():
    ap = argparse.ArgumentParser(description="Delivery QA as measurements (see module doc).", formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("video")
    ap.add_argument("--platform", default="reels", choices=sorted(ZONES["platforms"]))
    ap.add_argument("--brief"); ap.add_argument("--beats"); ap.add_argument("--captions"); ap.add_argument("--reference")
    ap.add_argument("--plan-duration", type=float, help="planned duration in seconds (else from beats/brief)")
    ap.add_argument("--target-lufs", type=float, default=-14.0, help="integrated loudness target (default -14)")
    ap.add_argument("--out", help="output root (default <video dir>/qa/<name>)")
    ap.add_argument("--fast", action="store_true", help="skip the per-frame motion analysis (container/loudness/black/freeze only)")
    a = ap.parse_args()
    a.video = pathlib.Path(a.video).resolve()
    if not a.video.is_file(): ap.error(f"video not found: {a.video}")
    for k in ("brief", "beats", "captions", "reference"):
        v = getattr(a, k)
        if v:
            p = pathlib.Path(v).resolve()
            if not p.is_file(): ap.error(f"--{k} not found: {p}")
            setattr(a, k, p)
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool): ap.error(f"{tool} not found on PATH")
    a.root = pathlib.Path(a.out).resolve() if a.out else a.video.parent / "qa" / re.sub(r"[^A-Za-z0-9._-]+", "_", a.video.stem)
    return a


# ---------------------------------------------------------------- helpers
def ff_filter_log(path, af=None, vf=None, extra=()):
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(path)]
    if af: cmd += ["-af", af]
    if vf: cmd += ["-vf", vf]
    if af and not vf: cmd += ["-vn"]
    if vf and not af: cmd += ["-an"]
    cmd += list(extra) + ["-f", "null", "-"]
    return subprocess.run(cmd, capture_output=True, text=True).stderr


def faststart(path):
    """True if the moov atom precedes mdat (progressive playback starts before the download ends)."""
    with open(path, "rb") as f:
        pos, size = 0, os.path.getsize(path)
        while pos < size:
            f.seek(pos); hdr = f.read(16)
            if len(hdr) < 8: return None
            n = int.from_bytes(hdr[:4], "big"); typ = hdr[4:8].decode("latin1")
            if n == 1: n = int.from_bytes(hdr[8:16], "big")
            if typ == "moov": return True
            if typ == "mdat": return False
            if n < 8: return None
            pos += n
    return None


def rel_lum(hexc):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2); return (hi + 0.05) / (lo + 0.05)


def lum_rgb(rgb):
    return rel_lum("#%02x%02x%02x" % tuple(int(v) for v in rgb))


def grab_rgb(path, t, w):
    from PIL import Image
    im = RA.grab(str(path), t, w)
    return np.asarray(im.convert("RGB")), im


def plan_duration(a, beats):
    if a.plan_duration: return a.plan_duration, "--plan-duration"
    if beats and isinstance(beats, dict) and beats.get("duration_s"): return float(beats["duration_s"]), "beats.duration_s"
    if a.brief:
        txt = a.brief.read_text(errors="ignore")
        m = re.search(r"(?i)(duration|length|länge|dauer|target)[^\n0-9]{0,30}(\d+(?:[.,]\d+)?)\s*(s\b|sec|seconds|sekunden)", txt)
        if m: return float(m.group(2).replace(",", ".")), "brief.md"
    return None, None


# ---------------------------------------------------------------- checks
def check_container(R, a, pj, meta):
    v = next((s for s in pj["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in pj["streams"] if s["codec_type"] == "audio"), None)
    if not v: R.add("specs", "video stream", "FAIL", "none"); return None, None
    R.add("specs", "video codec", "PASS" if v["codec_name"] in ("h264", "hevc") else "WARN", v["codec_name"], "h264 (or hevc)")
    R.add("specs", "pixel format", "PASS" if v.get("pix_fmt") == "yuv420p" else "WARN", v.get("pix_fmt"), "yuv420p (8-bit 4:2:0 plays everywhere)")
    W, H = meta["width"], meta["height"]
    if a.platform != "none":
        if (W, H) == (1080, 1920): st = "PASS"
        elif abs(W / H - 9 / 16) < 0.01: st = "WARN"
        else: st = "FAIL"
        R.add("specs", "resolution (displayed)", st, f"{W}x{H}", "1080x1920 (9:16)")
    else:
        R.add("specs", "resolution (displayed)", "INFO", f"{W}x{H}")
    R.add("specs", "rotation metadata", "PASS" if not meta["rotation"] else "WARN", meta["rotation"], "0 (players/platforms disagree on rotated files)")
    rf = v.get("r_frame_rate", "0/1"); af = v.get("avg_frame_rate", "0/1")
    fr = lambda s: (lambda n, d: n / d if d else 0)(*map(float, s.split("/")))
    vfr = abs(fr(rf) - fr(af)) > 0.01
    std = any(abs(meta["fps"] - x) < 0.01 for x in STD_FPS)
    R.add("specs", "frame rate", "PASS" if (std and not vfr) else "WARN", f"{meta['fps']:.3f}" + (" (variable)" if vfr else ""), "constant 24/25/30/50/60")
    fs = faststart(a.video)
    R.add("specs", "faststart (moov before mdat)", "PASS" if fs else "WARN", fs, "true")
    vdur = float(v.get("duration") or pj["format"].get("duration") or 0)
    if au:
        adur = float(au.get("duration") or vdur)
        R.add("specs", "audio stream", "PASS", f"{au['codec_name']} {au.get('sample_rate')} Hz {au.get('channels')} ch")
        R.add("specs", "audio sample rate", "PASS" if au.get("sample_rate") in ("44100", "48000") else "WARN", au.get("sample_rate"), "48000 or 44100")
        d = abs(vdur - adur)
        R.add("specs", "A/V length delta", "PASS" if d <= 0.05 else "WARN" if d <= 0.25 else "FAIL", f"{d:.3f} s", "<= 0.05 s")
    else:
        R.add("specs", "audio stream", "WARN", "none", "music/VO/SFX expected", negative="vorschau-ohne-sound-design")
    mx = PLATFORM_MAX_S.get(a.platform)
    if mx: R.add("specs", f"length within {a.platform} limit", "PASS" if vdur <= mx else "WARN", f"{vdur:.2f} s", f"<= {mx} s", basis="estimated",
                 note="platform limits change; check the current rule")
    return vdur, au


def check_duration(R, vdur, plan, src, fps):
    if plan is None:
        R.add("specs", "duration vs plan", "SKIP", f"{vdur:.3f} s", "no plan given (--plan-duration, beats duration_s or brief)")
        return
    d = vdur - plan
    st = "PASS" if abs(d) <= 2 / fps else "WARN" if abs(d) <= max(0.5, 0.05 * plan) else "FAIL"
    R.add("specs", "duration vs plan", st, f"{vdur:.3f} s ({d:+.3f})", f"{plan:.3f} s from {src}")


def check_loudness(R, a, has_audio):
    if not has_audio:
        R.add("sound", "integrated loudness", "SKIP", "no audio"); return None
    log = ff_filter_log(a.video, af="ebur128=peak=true")
    I = TP = LRA = None
    tail = log[log.rfind("Summary:"):] if "Summary:" in log else log
    m = re.search(r"I:\s*(-?[\d.]+|-inf)\s*LUFS", tail); I = float(m.group(1)) if m and m.group(1) != "-inf" else None
    m = re.search(r"LRA:\s*(-?[\d.]+)\s*LU", tail); LRA = float(m.group(1)) if m else None
    m = re.search(r"Peak:\s*(-?[\d.]+|-inf)\s*dBFS", tail); TP = float(m.group(1)) if m and m.group(1) != "-inf" else None
    if I is None:
        R.add("sound", "integrated loudness", "FAIL", "silent / not measurable", f"{a.target_lufs} LUFS"); return None
    d = abs(I - a.target_lufs)
    R.add("sound", "integrated loudness", "PASS" if d <= 1 else "WARN" if d <= 3 else "FAIL", f"{I:.1f} LUFS", f"{a.target_lufs:.0f} ±1 LUFS")
    if TP is not None:
        R.add("sound", "true peak", "PASS" if TP <= -1.0 else "WARN" if TP <= 0 else "FAIL", f"{TP:.1f} dBTP", "<= -1.0 dBTP")
    if LRA is not None: R.add("sound", "loudness range", "INFO", f"{LRA:.1f} LU", "short-form usually 4-9 LU")
    # silences + abrupt ending
    log = ff_filter_log(a.video, af="silencedetect=noise=-50dB:d=0.6")
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", log)]
    gaps = [(s, e) for s, e in zip(starts, ends + [None] * (len(starts) - len(ends)))]
    inner = [(round(s, 2), round(e, 2) if e else None) for s, e in gaps if s > 0.3 and e is not None]
    R.add("sound", "dead silence >= 0.6 s (inside)", "PASS" if not inner else "WARN", inner or "none", "none unless intended",
          negative="musik-bricht-am-ende-ab")
    sr = 22050
    y = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(a.video), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    if len(y) > sr:
        db = lambda s: 20 * math.log10(float(np.sqrt(np.mean(s ** 2))) + 1e-9)
        last, before = db(y[-int(0.05 * sr):]), db(y[-int(1.05 * sr):-int(0.05 * sr)])
        abrupt = last > -35 and last > before - 6
        R.add("sound", "ending fades out", "WARN" if abrupt else "PASS", f"last 50 ms {last:.1f} dBFS (1 s before {before:.1f})",
              "fade to < -35 dBFS", negative="musik-bricht-am-ende-ab")
    return I


def check_black_freeze(R, a, vdur):
    log = ff_filter_log(a.video, vf="blackdetect=d=0.05:pic_th=0.97")
    blacks = [(float(s), float(e)) for s, e in re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", log)]
    first = [b for b in blacks if b[0] < 0.05]
    R.add("picture", "black at the start", "FAIL" if first else "PASS", first or "none", "first frame has content")
    inner = [b for b in blacks if b[0] >= 0.05 and b[1] < vdur - 0.05]
    R.add("picture", "black frames inside", "PASS" if not inner else "WARN", [(round(s, 2), round(e, 2)) for s, e in inner] or "none", "none unless a dip is intended")
    log = ff_filter_log(a.video, vf="freezedetect=n=0.003:d=0.5")
    fz = [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", log)]
    fe = [float(x) for x in re.findall(r"freeze_end:\s*([\d.]+)", log)]
    frs = [(round(s, 2), round(e, 2) if e is not None else round(vdur, 2)) for s, e in zip(fz, fe + [None] * (len(fz) - len(fe)))]
    R.add("picture", "frozen picture >= 0.5 s", "PASS" if not frs else "WARN", frs or "none", "none unless a deliberate hold",
          negative="stillstand-und-luecken-an-der-naht")


def check_motion(R, a, m, beats_list, stage):
    rows, fps = m["rows"], m["fps"]
    n = len(rows)
    luma = np.array([r["luma"] for r in rows]); speed = np.array([r["speed"] for r in rows]); diff = np.array([r["diff"] for r in rows])
    # single-frame flashes / glitches
    one = []
    for i in range(1, n - 1):
        nb = (luma[i - 1] + luma[i + 1]) / 2
        if abs(luma[i] - nb) > 25 and abs(luma[i - 1] - luma[i + 1]) < 8: one.append((round(i / fps, 3), round(float(luma[i] - nb), 1)))
    R.add("picture", "single-frame flashes/glitches", "PASS" if not one else "WARN", one[:10] or "none", "none", basis="measured")
    hard = [(round(f / fps, 3), round(float(luma[f] - np.median(luma[max(0, f - 8):f])), 0)) for f in m["flashes"]]
    strong = [h for h in hard if h[1] > 150]
    R.add("picture", "white flashes", "WARN" if strong else ("INFO" if hard else "PASS"), hard or "none",
          "accent flashes stay under ~60 % opacity", negative="weissblitz-zu-hart", basis="measured")
    # cuts
    cuts_s = [round(c / fps, 3) for c in m["cuts"]]
    dur = n / fps
    R.add("edit", "hard cuts", "INFO", f"{len(cuts_s)} ({len(cuts_s) / max(dur, 1e-6) * 60:.1f}/min)", "", note=", ".join(map(str, cuts_s[:30])))
    # smoothness on the pixels
    seams = sorted(set(cuts_s) | {t for _, t in beats_list})
    F = RC.smooth_findings(m, 0.0, seams)
    warns = [f for f in F if f["severity"] != "INFO"]
    by = {}
    for f in warns: by.setdefault(f["kind"], []).append(f["t"])
    R.add("motion", "smoothness on the render", "PASS" if not warns else "WARN",
          "; ".join(f"{k} x{len(v)} @ {', '.join(map(str, v[:6]))}" for k, v in by.items()) or "no still runs, jumps, snaps or camera overshoot",
          "0 findings", negative="geschwindigkeitssprung-an-rampen-naht / stillstand-und-luecken-an-der-naht")
    # hook: something must move or change at once
    f05, f15 = int(0.5 * fps), int(1.5 * fps)
    early_change = next((i for i in range(1, min(n, f15)) if diff[i] >= RC.STILL_DIFF * 2 or speed[i] >= 1.0), None)
    cut_early = any(c < 1.5 for c in cuts_s)
    if early_change is None and not cut_early:
        R.add("hook", "visual change in the first 1.5 s", "FAIL", "none", "motion or a cut within 0.5 s")
    else:
        t_first = early_change / fps if early_change is not None else min(c for c in cuts_s if c < 1.5)
        R.add("hook", "visual change in the first 1.5 s", "PASS" if t_first <= 0.5 else "WARN", f"first change at {t_first:.2f} s",
              "<= 0.5 s (the first frames decide the scroll)")
    act = float(np.mean(diff[1:f15] >= RC.STILL_DIFF)) if n > 2 else 0
    R.add("hook", "share of the first 1.5 s with visible change", "PASS" if act >= 0.6 else "WARN", f"{act:.0%}", ">= 60 %")
    R.add("hook", "hook content (words, promise, first image)", "INFO", "", "", basis="needs-human")
    # beats -> nearest visual event
    if beats_list:
        events = sorted(set([c / fps for c in m["cuts"]] + [i / fps for i in range(1, n) if speed[i] > 1.0 >= speed[i - 1]] +
                            [i / fps for i in range(1, n) if diff[i] >= 20 > diff[i - 1]]))
        offs = []
        for bid, t in beats_list:
            if not events: break
            e = min(events, key=lambda x: abs(x - t)); offs.append((bid, round(t, 3), round((e - t) * fps, 1)))
        far = [o for o in offs if abs(o[2]) > 3]
        R.add("edit", "beats with a visual event within 3 frames", "PASS" if not far else "WARN", f"{len(offs) - len(far)}/{len(offs)}",
              "every beat lands on something", note="; ".join(f"{b}@{t}s {d:+.0f}f" for b, t, d in far[:10]), basis="measured")
    # pictures
    ims = RC.thumbs(str(a.video), 160)
    k = min(36, len(ims)); idx = sorted({int(round(i * (len(ims) - 1) / max(1, k - 1))) for i in range(k)})
    flagf = {f["frame"] for f in warns}
    step = max(1, (len(ims) - 1) // max(1, k - 1))
    RC.tile_sheet([ims[i] for i in idx], [f"{i / fps:.2f}s" for i in idx], 9, stage / "sheet.jpg",
                  flags=[any(j in flagf for j in range(i - step // 2, i + step // 2 + 1)) for i in idx],
                  title=f"{a.video.name} · {n} frames @ {fps:g} fps · red = smoothness finding near this tile")
    RC.profile_png(list(speed), list(diff), fps, 0.0, seams, warns, stage / "profile.png", cuts=m["cuts"])
    return F


def text_boxes(rgb):
    """Text-/graphic-like boxes (estimated): strong local contrast, horizontally grouped, plausible glyph-line size."""
    import cv2
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    grad = cv2.morphologyEx(g, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    _, bw = cv2.threshold(grad, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    if float(bw.mean()) > 0.35 * 255: return []          # busy texture everywhere: no reliable text estimate
    bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (max(3, g.shape[1] // 60), 3)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
    H, W = g.shape; out = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if not (H * 0.008 <= h <= H * 0.09 and w >= 1.6 * h and w <= W * 0.98 and area / (w * h) >= 0.3): continue
        roi = g[y:y + h, x:x + w]
        if float(roi.std()) < 25: continue
        out.append((int(x), int(y), int(w), int(h)))
    return out


def check_safe_zones(R, a, meta, captions, stage):
    if a.platform == "none":
        R.add("layout", "safe zones", "SKIP", "platform none"); return
    z = ZONES["platforms"][a.platform]
    W, H = meta["width"], meta["height"]
    kx, ky = W / ZONES["reference_size"][0], H / ZONES["reference_size"][1]
    top, bot, left, right = z["top"] * ky, H - z["bottom"] * ky, z["left"] * kx, W - z["right"] * kx
    def intrusion(b):
        x, y, w, h = b
        ix = max(0, min(x + w, right) - max(x, left)); iy = max(0, min(y + h, bot) - max(y, top))
        return 1 - (ix * iy) / max(1, w * h)          # share of the box outside the safe area
    # known caption boxes: exact
    if captions:
        bad = [(c.get("text", "")[:20], c["start_s"]) for c in captions if intrusion(c["box"]) > 0.02]
        R.add("layout", f"caption boxes inside {a.platform} safe area", "FAIL" if bad else "PASS", bad or f"{len(captions)} boxes ok",
              f"top>={z['top']}, bottom<={1920 - z['bottom']}, right<={1080 - z['right']} @1080x1920", negative="grafik-in-plattform-deadzone")
    # unknown overlays: estimated from text-like boxes on sampled frames
    from PIL import Image, ImageDraw
    dur = meta["duration_s"]; ts = list(np.arange(0.25, dur, max(0.5, dur / 60)))
    hits, tiles, labels, flags = [], [], [], []
    sw = 360; s = sw / W
    for t in ts:
        rgb, im = grab_rgb(a.video, t, sw)
        bxs = text_boxes(rgb)
        bad = [b for b in bxs if intrusion(tuple(v / s for v in b)) > 0.5]
        if bad: hits.append(round(float(t), 2))
        if bad and len(tiles) < 24:
            d = ImageDraw.Draw(im)
            for (x0, y0, x1, y1) in ((0, 0, sw, top * s), (0, bot * s, sw, H * s), (0, 0, left * s, H * s), (right * s, 0, sw, H * s)):
                d.rectangle((x0, y0, x1, y1), outline=(255, 0, 80), width=1)
            for b in bxs:
                d.rectangle((b[0], b[1], b[0] + b[2], b[1] + b[3]), outline=(255, 40, 40) if b in bad else (80, 200, 255), width=2)
            tiles.append(im); labels.append(f"{t:.2f}s"); flags.append(True)
    if tiles: RC.tile_sheet(tiles, labels, 6, stage / "safezones.jpg", flags=flags, title=f"text-like boxes in the {a.platform} deadzones (red) — confirm by eye")
    share = len(hits) / max(1, len(ts))
    R.add("layout", f"text/graphics in {a.platform} deadzones", "PASS" if not hits else "WARN",
          f"{len(hits)}/{len(ts)} sampled frames" + (f" ({', '.join(map(str, hits[:8]))} s)" if hits else ""), "0 frames",
          basis="estimated", negative="grafik-in-plattform-deadzone", note="see safezones.jpg" if tiles else "")


def check_captions(R, a, captions):
    if not captions:
        R.add("captions", "caption contrast vs real background", "SKIP", "no caption boxes given (--captions)", basis="measured")
        R.add("captions", "caption words match the script", "INFO", "", "", basis="needs-human")
        return
    worst = []
    for c in captions:
        t = (c["start_s"] + c["end_s"]) / 2
        rgb, _ = grab_rgb(a.video, t, RA.probe(str(a.video))["width"])
        x, y, w, h = (int(v) for v in c["box"])
        roi = rgb[max(0, y):y + h, max(0, x):x + w].reshape(-1, 3).astype(float)
        if not len(roi): continue
        tc = np.array([int(c.get("color", "#ffffff").lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)
        bg = roi[np.linalg.norm(roi - tc, axis=1) > 80]
        if len(bg) < 20: continue
        lt = rel_lum(c.get("color", "#ffffff"))
        lums = np.array([lum_rgb(p) for p in bg[:: max(1, len(bg) // 400)]])
        cr_med = contrast(lt, float(np.median(lums)))
        cr_bad = contrast(lt, float(np.percentile(lums, 90) if lt > 0.5 else np.percentile(lums, 10)))  # worst 10 % of the background
        worst.append((min(cr_med, cr_bad), c.get("text", "")[:24], round(t, 2), round(cr_med, 2), round(cr_bad, 2)))
    if not worst:
        R.add("captions", "caption contrast vs real background", "SKIP", "boxes contain no background pixels"); return
    worst.sort()
    mn = worst[0][0]
    R.add("captions", "caption contrast vs real background (WCAG)", "PASS" if mn >= 4.5 else "WARN" if mn >= 3 else "FAIL",
          f"min {mn:.2f}:1 ('{worst[0][1]}' @ {worst[0][2]} s)", ">= 4.5:1 (>= 3:1 large bold text)",
          note="median / brightest-10 % background: " + "; ".join(f"{w[2]}s {w[3]}/{w[4]}" for w in worst[:5]))
    R.add("captions", "caption words match the script", "INFO", "", "", basis="needs-human")


def compare_reference(R, a, stage, vdur):
    ref = json.loads(a.reference.read_text())
    out = stage / "self_analysis"
    r = subprocess.run([sys.executable, "-W", "ignore", str(HERE / "ref_analyze.py"), str(a.video), str(out), "--slug", "final"], capture_output=True, text=True)
    if r.returncode != 0:
        R.add("reference", "self analysis", "FAIL", "ref_analyze failed", note=r.stderr.strip()[-200:]); return []
    me = json.loads((out / "analysis.json").read_text())
    gaps = []
    rs, ms = ref.get("stats", {}), me.get("stats", {})
    rd, md = ref["meta"]["duration_s"], me["meta"]["duration_s"]
    R.add("reference", "duration vs reference", "INFO", f"{md:.2f} s vs {rd:.2f} s")
    for key, label, tol in (("cuts_per_min", "cuts per minute", 0.25), ("median_shot_s", "median shot length (s)", 0.25)):
        rv, mv = rs.get(key), ms.get(key)
        if rv and mv is not None:
            dev = abs(mv - rv) / max(rv, 1e-6)
            R.add("reference", label, "PASS" if dev <= tol else "WARN", f"{mv} vs ref {rv}", f"within ±{int(tol * 100)} %")
            if dev > tol: gaps.append(f"{label}: {mv} vs reference {rv} — " + ("cut faster" if (key == "cuts_per_min" and mv < rv) or (key == "median_shot_s" and mv > rv) else "cut slower"))
    # cut alignment (only meaningful when the timelines are comparable)
    if abs(md - rd) <= 0.1 * rd and ref.get("cuts_s"):
        mine = me.get("cuts_s", [])
        miss = [c for c in ref["cuts_s"] if not any(abs(c - x) <= 0.1 for x in mine)]
        extra = [c for c in mine if not any(abs(c - x) <= 0.1 for x in ref["cuts_s"])]
        R.add("reference", "cuts on the reference times (±0.1 s)", "PASS" if not miss else "WARN", f"{len(ref['cuts_s']) - len(miss)}/{len(ref['cuts_s'])}", "all",
              note=(f"missing {miss[:10]}" if miss else "") + (f" extra {extra[:10]}" if extra else ""))
        for c in miss[:10]: gaps.append(f"reference cut at {c:.2f} s has no cut in v1")
        # authored curves of camera moves
        bad = []
        for s in ref.get("motion_segments", []):
            au = s.get("authored")
            if not au: continue
            cand = [x for x in me.get("motion_segments", []) if x["channel"] == s["channel"] and abs(x["start_s"] - s["start_s"]) <= 0.3 and x.get("authored")]
            if not cand:
                bad.append(f"{s['channel']} move @ {s['start_s']} s ({au['curve']}, {au['dur_s']} s) missing in v1"); continue
            x = cand[0]["authored"]
            ratio = x["dur_s"] / max(au["dur_s"], 1e-6)
            if x["curve"] != au["curve"] or not 0.8 <= ratio <= 1.25:
                bad.append(f"{s['channel']} move @ {s['start_s']} s: reference {au['curve']} {au['dur_s']} s, v1 {x['curve']} {x['dur_s']} s")
        nseg = sum(1 for s in ref.get("motion_segments", []) if s.get("authored"))
        R.add("reference", "camera moves: authored curve + duration", "PASS" if not bad else "WARN", f"{nseg - len(bad)}/{nseg} match", "same curve, duration ±25 %",
              note="; ".join(bad[:6]))
        gaps += bad
    else:
        R.add("reference", "cut / curve alignment", "SKIP", "durations differ > 10 %; compare rates only")
    # SFX offsets
    ro, mo = rs.get("median_cut_to_onset_s"), ms.get("median_cut_to_onset_s")
    if ro is not None:
        st = "PASS" if mo is not None and abs(mo - ro) <= 1 / ref["meta"]["fps"] * 2 else "WARN"
        R.add("reference", "SFX offset to cuts (median)", st, f"{mo} s vs ref {ro} s", "±2 frames")
        if st == "WARN": gaps.append(f"SFX timing: reference sound sits {ro} s from the cut, v1 {mo} s (negative = sound first)")
    for t in ref.get("transitions", [])[:20]:
        lm = (t.get("library_match") or [None])[0]
        if lm and lm.get("verdict") == "approved" and not any(abs(t["t"] - c) <= 0.1 for c in me.get("cuts_s", []) + [x["t"] for x in me.get("transitions", [])]):
            gaps.append(f"reference transition @ {t['t']} s ({t['family_guess']}) — rebuild with library `{lm['id']}`")
    if ref.get("audio") and me.get("audio") and ref["audio"].get("lufs") is not None and me["audio"].get("lufs") is not None:
        R.add("reference", "loudness vs reference", "INFO", f"{me['audio']['lufs']} vs {ref['audio']['lufs']} LUFS")
    return gaps


# ---------------------------------------------------------------- report
def write_report(stage, final, a, R, meta, gaps, t_total):
    icon = {"PASS": "PASS", "WARN": "**WARN**", "FAIL": "**FAIL**", "INFO": "info", "SKIP": "skip"}
    cnt = {k: sum(1 for i in R.items if i["status"] == k) for k in ("PASS", "WARN", "FAIL")}
    L = [f"# QA {final.name}: {a.video.name}", "",
         f"**{cnt['FAIL']} FAIL · {cnt['WARN']} WARN · {cnt['PASS']} PASS** — platform `{a.platform}`, "
         f"{meta['width']}x{meta['height']} @ {meta['fps']:.3f} fps, {meta['duration_s']:.2f} s; checked in {t_total:.1f} s.", "",
         "A FAIL blocks \"done\" until the user accepts it. *measured* = number from the file, *estimated* = heuristic (confirm on the picture), "
         "*needs-human* = cannot be measured.", "",
         "| group | item | status | value | target | basis | library negative | note |", "|---|---|---|---|---|---|---|---|"]
    for i in R.items:
        v = i["value"] if not isinstance(i["value"], (list, tuple)) else ", ".join(map(str, i["value"]))
        L.append(f"| {i['group']} | {i['item']} | {icon[i['status']]} | {v} | {i['target']} | {i['basis']} | "
                 f"{('`' + i['negative'] + '`') if i['negative'] else ''} | {i['note']} |")
    if gaps:
        L += ["", "## Gap list for v2 (vs reference)", ""] + [f"- {g}" for g in gaps]
    L += ["", "Pictures: `sheet.jpg` (timestamps, red = smoothness finding), `profile.png` (speed per frame), "
          "`safezones.jpg` (only when something was found)."]
    (stage / "report.md").write_text("\n".join(L) + "\n")


def main():
    a = parse()
    t0 = time.time()
    try:
        pj = RC.ffprobe_json(a.video)
        meta = RA.probe(str(a.video))
        beats = json.loads(a.beats.read_text()) if a.beats else None
        beats_list = []
        if beats is not None:
            lst = beats if isinstance(beats, list) else beats.get("beats", [])
            bf = (None if isinstance(beats, list) else beats.get("fps")) or meta["fps"]
            for b in lst:
                t = b.get("t_s") if b.get("t_s") is not None else (b["frame"] / bf if b.get("frame") is not None else None)
                if t is not None: beats_list.append((str(b.get("id", "")), float(t)))
        captions = json.loads(a.captions.read_text()) if a.captions else (beats.get("captions") if isinstance(beats, dict) else None)
        if captions is not None and not (isinstance(captions, list) and all("box" in c and "start_s" in c and "end_s" in c for c in captions)):
            raise RC.Fail("captions must be a list of {start_s, end_s, box:[x,y,w,h], color}")
        if a.reference:
            ref = json.loads(a.reference.read_text())
            if "meta" not in ref or "stats" not in ref: raise RC.Fail(f"{a.reference} is not a ref_analyze analysis.json")
    except (RC.Fail, json.JSONDecodeError) as e:
        print(f"qa.py: {e}", file=sys.stderr); sys.exit(2)
    final, stage = RC.next_version_dir(a.root)
    R = Report(); gaps = []
    try:
        vdur, au = check_container(R, a, pj, meta)
        plan, src = plan_duration(a, beats)
        check_duration(R, vdur, plan, src, meta["fps"])
        check_loudness(R, a, au is not None)
        check_black_freeze(R, a, vdur)
        if not a.fast:
            m = RC.measure(str(a.video))
            check_motion(R, a, m, beats_list, stage)
        else:
            R.add("motion", "smoothness on the render", "SKIP", "--fast")
        check_safe_zones(R, a, meta, captions, stage)
        check_captions(R, a, captions)
        if a.reference: gaps = compare_reference(R, a, stage, vdur)
        R.add("delivery", "rights of every third-party asset (footage, music, fonts)", "INFO", "", "", basis="needs-human")
        R.add("delivery", "watch once with sound, full length", "INFO", "", "", basis="needs-human")
        t_total = time.time() - t0
        (stage / "report.json").write_text(json.dumps({"video": str(a.video), "platform": a.platform, "items": R.items, "gaps": gaps,
                                                       "seconds": round(t_total, 1)}, ensure_ascii=False, indent=1, default=str))
        write_report(stage, final, a, R, meta, gaps, t_total)
        RC.commit_dir(stage, final)
    except RC.Fail as e:
        shutil.rmtree(stage, ignore_errors=True); print(f"qa.py: {e}", file=sys.stderr); sys.exit(2)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True); raise
    cnt = {k: sum(1 for i in R.items if i["status"] == k) for k in ("FAIL", "WARN", "PASS")}
    print(f"QA -> {final}/report.md   {cnt['FAIL']} FAIL · {cnt['WARN']} WARN · {cnt['PASS']} PASS")
    for i in R.items:
        if i["status"] in ("FAIL", "WARN"):
            v = i["value"] if not isinstance(i["value"], (list, tuple)) else ", ".join(map(str, i["value"][:6]))
            print(f"  {i['status']:4} {i['group']}/{i['item']}: {str(v)[:110]}")
    sys.exit(1 if cnt["FAIL"] else 0)


if __name__ == "__main__":
    main()
