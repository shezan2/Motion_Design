#!/usr/bin/env python3
"""Shared render-level measurements for preview.py and qa.py (import this module; it has no CLI of its own).

It reuses ref_analyze.py's per-frame measurement (camera tracking, cut detection, curve fits) and adds what
a finished render needs: dead-still runs, velocity jumps, start/end snaps at seams, camera overshoot and a
comparison of the measured motion against a library transition's authored curve. Everything is measured on
pixels, not on the animation data.

Speed signal per frame (px/frame at 1080 width):
  cam   = hypot(dx, dy) + |ln(scale)| * 540   (global motion: pans, pushes, swipes, zooms)
  obj   = phase-correlated shift inside the region that changed (one dominant moving object in a still frame)
  speed = cam when the change spans >= 50 % of the frame (or tracking/refinement says global), else obj
  diff  = 99.9th percentile of the raw |frame - previous| in 0..255 (anything visibly changing at all)
Limits: several objects moving at once in a still frame give a mixed `obj`; the jump/snap checks then need eyes.
"""
import json, math, os, pathlib, subprocess, sys, shutil
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ref_analyze as RA  # noqa: E402

JUMP_RATIO = 0.6          # same threshold as the library's data-level smooth check
STILL_DIFF = 2.0          # p99.9 |diff| below this (0..255) = nothing visibly changed
STILL_MIN_S = 0.2         # a dead-still run longer than this inside motion is flagged (library negative: >12 f @60)
MIN_PEAK = 2.0            # px/frame: whole-frame runs slower than this are creeps, not moves
MIN_PEAK_LOCAL = 8.0      # px/frame: local object estimates are noisier; slower object moves are only 'visible change'
SEAM_WIN_S = 0.25


class Fail(Exception):
    """User-facing error: printed as one line, exit code 2."""


def need(tool):
    if not shutil.which(tool):
        raise Fail(f"{tool} not found on PATH")


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def next_version_dir(base: pathlib.Path, prefix="v"):
    """Reserve base/vNN (NN = next free number) without ever touching existing rounds. Returns (final, staging)."""
    base.mkdir(parents=True, exist_ok=True)
    nums = [int(p.name[len(prefix):]) for p in base.iterdir() if p.is_dir() and p.name.startswith(prefix) and p.name[len(prefix):].isdigit()]
    n = (max(nums) + 1) if nums else 1
    final = base / f"{prefix}{n:02d}"
    staging = base / f".{prefix}{n:02d}.partial"
    if staging.exists(): shutil.rmtree(staging)
    staging.mkdir()
    return final, staging


def commit_dir(staging: pathlib.Path, final: pathlib.Path):
    if final.exists(): raise Fail(f"{final} appeared while rendering; nothing overwritten, results left in {staging}")
    staging.rename(final)


# ---------------------------------------------------------------- measurement
def _prof_shift(a, b, maxs):
    """Shift s maximising the normalised correlation of edge profiles: b[x] ~ a[x + s]. Returns (s, ncc).
    Vectorised over all lags (np.correlate + cumulative sums), overlap must be >= 40 %."""
    x, y = np.diff(np.asarray(a, np.float64)), np.diff(np.asarray(b, np.float64))
    n = len(x)
    if n < 8: return 0, -1.0
    full = np.correlate(x, y, mode="full")            # index k <-> lag s = k - (n - 1): sum x[i + s] * y[i]
    lags = np.arange(-(n - 1), n)
    cx, cy = np.concatenate([[0], np.cumsum(x)]), np.concatenate([[0], np.cumsum(y)])
    cx2, cy2 = np.concatenate([[0], np.cumsum(x * x)]), np.concatenate([[0], np.cumsum(y * y)])
    best = (0, -1.0)
    sel = np.where((np.abs(lags) <= maxs) & (n - np.abs(lags) >= 0.4 * n))[0]
    for k in sel:
        s = int(lags[k]); m = n - abs(s)
        xa, xb = (s, n) if s >= 0 else (0, n + s)        # x window
        ya, yb = (0, n - s) if s >= 0 else (-s, n)       # y window
        sx, sy = cx[xb] - cx[xa], cy[yb] - cy[ya]
        vx = (cx2[xb] - cx2[xa]) - sx * sx / m; vy = (cy2[yb] - cy2[ya]) - sy * sy / m
        c = (full[k] - sx * sy / m) / (math.sqrt(max(vx, 0) * max(vy, 0)) + 1e-9)
        if c > best[1]: best = (s, float(c))
    return best


def _resid_shift(prev, cur, sx, sy):
    """Mean |cur(x,y) - prev(x+sx, y+sy)| / 255 over the overlap (both blurred)."""
    h, w = cur.shape
    sx, sy = int(round(sx)), int(round(sy))
    if abs(sx) >= w * 0.6 or abs(sy) >= h * 0.6: return 1.0
    a = prev[max(0, sy):h + min(0, sy), max(0, sx):w + min(0, sx)]
    b = cur[max(0, -sy):h + min(0, -sy), max(0, -sx):w + min(0, -sx)]
    m = 4
    if a.shape[0] <= 2 * m or a.shape[1] <= 2 * m: return 1.0
    return float(np.mean(np.abs(a[m:-m, m:-m] - b[m:-m, m:-m]))) / 255.0


def raw_pass(src, w, h):
    """Second, slightly larger decode: visible change per frame (p99.9 |diff|, 0..255) and a projection-based
    global shift estimate that survives very fast, smeared full-frame moves where feature tracking gives up."""
    import cv2
    out, prev = [], None
    maxx, maxy = int(w * 0.45), int(h * 0.45)
    for fr in RA.frames(src, w, h):
        g = cv2.GaussianBlur(fr.mean(axis=2).astype(np.float32), (5, 5), 0)
        if prev is None:
            out.append({"diff": 0.0}); prev = g; continue
        ad = np.abs(g - prev)
        d = float(np.percentile(ad, 99.9))
        ys_, xs_ = np.nonzero(ad > 6)
        ov = 0.0
        if len(xs_) > 20:   # spatial spread of what changed: ~1 = whole frame (camera), small = a local object
            x0, x1, y0, y1 = (np.percentile(xs_, 1), np.percentile(xs_, 99), np.percentile(ys_, 1), np.percentile(ys_, 99))
            area = float((x1 - x0) * (y1 - y0)) / (w * h)
            # local object speed: phase correlation inside the changed region only (one dominant object)
            pad = 12
            xa, xb = int(max(0, x0 - pad)), int(min(w, x1 + pad)); ya, yb = int(max(0, y0 - pad)), int(min(h, y1 + pad))
            if xb - xa >= 16 and yb - ya >= 16:
                # copies: cv2.phaseCorrelate with a window writes into non-contiguous input views (OpenCV 5)
                a_, b_ = prev[ya:yb, xa:xb].copy(), g[ya:yb, xa:xb].copy()
                win = cv2.createHanningWindow((xb - xa, yb - ya), cv2.CV_32F)
                (ox, oy), resp = cv2.phaseCorrelate(a_, b_, win)
                if resp > 0.15: ov = math.hypot(ox, oy)
        else:
            area = 0.0
        sx, cx = _prof_shift(prev.mean(axis=0), g.mean(axis=0), maxx)
        sy, cy = _prof_shift(prev.mean(axis=1), g.mean(axis=1), maxy)
        out.append({"diff": d, "area": area, "obj": ov, "px": sx, "py": sy, "ncc": min(cx, cy) if (sx and sy) else (cx if sx else cy if sy else max(cx, cy)),
                    "r0": _resid_shift(prev, g, 0, 0), "rs": _resid_shift(prev, g, sx, sy), "_prev": prev, "_cur": g})
        prev = g
    return out


def measure(src, width=240, diff_width=540):
    meta = RA.probe(src)
    diff_width = min(diff_width, meta['width'])
    rows, (aw, ah) = RA.measure(src, meta, width)
    fps = meta["fps"]
    dw = diff_width - diff_width % 2
    dh = int(round(dw * meta["height"] / meta["width"])); dh -= dh % 2
    raw = raw_pass(src, dw, dh)
    n = min(len(rows), len(raw))
    rows, raw = rows[:n], raw[:n]
    k = 1080.0 / dw
    refined = 0
    for r, q in zip(rows, raw):
        r["diff"] = q["diff"]; r["area"] = q.get("area", 0.0); r["obj"] = q.get("obj", 0.0) * k
        if "px" not in q: continue
        # content moves left by d px  <=>  cur[x] = prev[x + d]  =>  dx = -shift
        if not r["track_ok"] and max(abs(q["px"]), abs(q["py"])) >= 2 and q["ncc"] > 0.6:
            r_tr = _resid_shift(q["_prev"], q["_cur"], -r["dx"] / k, -r["dy"] / k)
            if q["rs"] < 0.7 * q["r0"] and q["rs"] < r_tr:
                r.update(dx=-q["px"] * k, dy=-q["py"] * k, resid=min(r.get("resid", 1.0), q["rs"] * 1.0), refined=True)
                refined += 1
    for q in raw: q.pop("_prev", None); q.pop("_cur", None)
    cuts, _ = RA.detect_cuts(rows, fps)
    # a 'cut' whose new frame is explained by a global shift of the previous one is a fast move, not a cut
    cuts = [c for c in cuts if not (c < len(raw) and "rs" in raw[c] and raw[c]["rs"] < 0.04 and raw[c]["rs"] < 0.5 * raw[c]["r0"])]
    flashes = RA.detect_flashes(rows)
    for i in set(cuts) | set(flashes) | {f + 1 for f in flashes}:
        if i < len(rows): rows[i].update(dx=0.0, dy=0.0, scale=1.0, rot=0.0, energy=0.0)
    for r in rows:
        r["cam"] = math.hypot(r["dx"], r["dy"]) + abs(math.log(max(r["scale"], 1e-3))) * 540.0
        r["global"] = r.get("area", 1.0) >= 0.5 or r.get("refined", False) or r["track_ok"]
        r["speed"] = r["cam"] if r["global"] else r["obj"]
    shots = RA.shots_from_cuts(n, cuts)
    segs = RA.motion_segments(rows, shots, fps)
    return {"meta": meta, "rows": rows, "fps": fps, "cuts": cuts, "flashes": flashes, "shots": shots, "segments": segs, "refined_frames": refined}


# ---------------------------------------------------------------- smoothness on pixels
def _runs(mask):
    i, out = 0, []
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]: j += 1
            out.append((i, j)); i = j
        else: i += 1
    return out


def smooth_findings(m, t_offset=0.0, seams=None):
    """Findings on the rendered pixels. Times are reported in source time (frame/fps + t_offset).
    Each finding: {kind, t, frame, value, severity, negative, at_seam, note}."""
    rows, fps, cuts = m["rows"], m["fps"], set(m["cuts"])
    seams = sorted(seams or [])
    n = len(rows)
    cam = np.array([r["speed"] for r in rows]); diff = np.array([r["diff"] for r in rows])
    T = lambda i: round(i / fps + t_offset, 3)
    def at_seam(i):
        t = i / fps + t_offset
        return any(abs(t - s) <= SEAM_WIN_S for s in seams)
    F = []
    # 1. dead-still runs (nothing visibly changes)
    still = diff < STILL_DIFF
    still[0] = False
    for a, b in _runs(still):
        dur = (b - a) / fps
        if dur > STILL_MIN_S or (at_seam(a) and b - a >= 3):
            F.append({"kind": "still", "t": T(a), "frame": a, "value": round(dur, 3), "frames": b - a, "severity": "WARN",
                      "negative": "stillstand-und-luecken-an-der-naht", "at_seam": at_seam(a),
                      "note": f"{b - a} frames ({dur:.2f} s) without visible change"})
    # 2. velocity profile per continuous move: jumps, start at full speed, end snap
    moving = cam > 0.35
    for a, b in _runs(moving):
        seg = cam[a:b]
        local = not any(rows[i]["global"] for i in range(a, b))
        if b - a < 3 or seg.max() < (MIN_PEAK_LOCAL if local else MIN_PEAK): continue
        if any(c in cuts for c in range(a, b + 1)): continue
        peak = float(seg.max())
        pre = cam[a - 1] if a > 0 else 0.0
        first = float(seg[0])
        if (first - pre) > 0.5 * peak and a > 0:
            F.append({"kind": "start-jump", "t": T(a), "frame": a, "value": round((first - pre) / peak, 2), "severity": "WARN",
                      "negative": "bewegung-startet-mit-vollgas", "at_seam": at_seam(a),
                      "note": f"speed goes 0 -> {first / peak:.0%} of peak in one frame (peak {peak:.1f} px/f)"})
        for i in range(a + 1, b):
            dv = abs(cam[i] - cam[i - 1])
            if dv > JUMP_RATIO * peak and not (i - 1 == a and (first - pre) > 0.5 * peak):
                F.append({"kind": "velocity-jump", "t": T(i), "frame": i, "value": round(dv / peak, 2), "severity": "WARN",
                          "negative": "geschwindigkeitssprung-an-rampen-naht", "at_seam": at_seam(i),
                          "note": f"speed changes by {dv / peak:.0%} of peak between two frames ({cam[i - 1]:.1f} -> {cam[i]:.1f} px/f)"})
        last = float(seg[-1]); post = cam[b] if b < n else 0.0
        if last > 0.25 * peak and post < 0.1 * peak and b < n:
            F.append({"kind": "end-snap", "t": T(b), "frame": b, "value": round(last / peak, 2), "severity": "WARN",
                      "negative": "stillstand-und-luecken-an-der-naht", "at_seam": at_seam(b),
                      "note": f"move stops from {last / peak:.0%} of peak to rest in one frame"})
    # 3. overshoot of global moves: camera (whole frame changes) must not overshoot; objects should (3-8 %)
    area = np.array([r.get("area", 1.0) for r in rows])
    for s in m["segments"]:
        a0, b0 = int(s["start_f"]), int(s["end_f"])
        big = abs(s["amount"] - (1.0 if s["channel"] == "scale" else 0)) > (0.02 if s["channel"] == "scale" else 20)
        if s["channel"] not in ("x", "y", "scale") or s["overshoot_pct"] <= 1.5 or not big: continue
        whole = float(np.median(area[a0:b0 + 1])) if b0 >= a0 else 1.0
        if whole >= 0.5:
            F.append({"kind": "camera-overshoot", "t": T(a0), "frame": a0, "value": s["overshoot_pct"], "severity": "WARN",
                      "negative": "landung-ohne-nachfedern", "at_seam": at_seam(a0),
                      "note": f"whole-frame {s['channel']} move overshoots {s['overshoot_pct']}% (camera never overshoots; changes span {whole:.0%} of the frame)"})
        else:
            F.append({"kind": "object-overshoot", "t": T(a0), "frame": a0, "value": s["overshoot_pct"], "severity": "INFO",
                      "negative": "landung-ohne-nachfedern", "at_seam": at_seam(a0),
                      "note": f"object {s['channel']} move overshoots {s['overshoot_pct']}% (objects: 3-8 % is the library target; changes span only {whole:.0%} of the frame)"})
    F.sort(key=lambda f: f["t"])
    return F


def speed_profile(m):
    return [round(r["speed"], 3) for r in m["rows"]], [round(r["diff"], 2) for r in m["rows"]]


# ---------------------------------------------------------------- compare against a library transition
def load_transition(lib, tid):
    p = pathlib.Path(lib) / "transitions" / f"{tid}.json"
    if not p.exists(): raise Fail(f"transition '{tid}' not found in {p.parent}")
    return json.loads(p.read_text())


def dominant_phase(spec):
    best, amt = None, 0.0
    for ph in spec["phases"]:
        for prop, (a, b) in (ph.get("props") or {}).items():
            if prop in ("x", "y"):
                v = abs(b - a)
            elif prop == "scale":
                v = abs(math.log(max(b, 1e-3) / max(a, 1e-3))) * 540
            else:
                continue
            if v > amt: best, amt = (ph, prop), v
    return best


def compare_to_transition(m, t_start, spec, t_offset=0.0):
    """Measured progress of the global motion vs the library curve, starting at t_start (source time).
    Returns rmse, max deviation, measured 10-90 % time vs expected, verdict."""
    from curves import curve_from
    dp = dominant_phase(spec)
    if not dp: return {"id": spec["id"], "verdict": "n/a", "note": "transition has no x/y/scale phase to compare on pixels"}
    ph, prop = dp
    fps, rows = m["fps"], m["rows"]
    t0 = t_start + ph["start_s"]; dur = ph["dur_s"]
    i0 = int(round((t0 - t_offset) * fps)) - 1
    i1 = int(round((t0 + dur - t_offset) * fps)) + 2
    if i0 < 1 or i1 > len(rows):
        return {"id": spec["id"], "verdict": "n/a", "note": f"range does not cover {t0:.2f}-{t0 + dur:.2f} s"}
    key = {"x": "dx", "y": "dy"}.get(prop)
    if key:
        step = np.array([rows[i][key] for i in range(i0 + 1, i1)])
    else:
        step = np.array([math.log(max(rows[i]["scale"], 1e-3)) for i in range(i0 + 1, i1)])
    pos = np.concatenate([[0.0], np.cumsum(step)])
    if abs(pos[-1]) < 1e-6:
        return {"id": spec["id"], "verdict": "FAIL", "note": "no measurable motion where the transition should run"}
    p = pos / pos[-1]
    t = (np.arange(i0, i1) / fps + t_offset)
    c = curve_from(ph["curve"], dur)
    exp = np.array([c(min(1, max(0, (tt - t0) / dur))) if dur > 0 else float(tt >= t0) for tt in t])
    rmse = float(np.sqrt(np.mean((p - exp) ** 2))); mx = float(np.max(np.abs(p - exp)))
    def cross(arr, lvl):
        k = int(np.argmax(arr >= lvl)); return float(t[k])
    meas_1090 = cross(p, 0.9) - cross(p, 0.1); exp_1090 = cross(exp, 0.9) - cross(exp, 0.1)
    verdict = "PASS" if rmse < 0.05 and mx < 0.12 else ("WARN" if rmse < 0.1 else "FAIL")
    return {"id": spec["id"], "prop": prop, "curve": ph["curve"], "dur_s": dur, "rmse": round(rmse, 4), "max_dev": round(mx, 3),
            "t10_90_measured_s": round(meas_1090, 3), "t10_90_expected_s": round(exp_1090, 3), "verdict": verdict,
            "progress_measured": [round(float(x), 3) for x in p], "progress_expected": [round(float(x), 3) for x in exp],
            "t": [round(float(x), 4) for x in t]}


# ---------------------------------------------------------------- pictures
def thumbs(src, width):
    meta = RA.probe(src)
    w = width - width % 2
    h = int(round(w * meta["height"] / meta["width"])); h -= h % 2
    from PIL import Image
    return [Image.fromarray(fr[:, :, ::-1]) for fr in RA.frames(src, w, h)]


def _font(sz):
    return RA.font(sz)


def tile_sheet(ims, labels, cols, out, flags=None, bars=None, title=None):
    """Grid of thumbnails with a label each; flagged tiles get a red frame, `bars` (0..1) a speed bar."""
    from PIL import Image, ImageDraw
    if not ims: raise Fail("nothing to tile")
    w, h = ims[0].size
    head = 28 if title else 0
    lab = 18
    rows_ = -(-len(ims) // cols)
    sheet = Image.new("RGB", (cols * w, head + rows_ * (h + lab)), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    f = _font(13)
    if title: d.text((6, 6), title, fill=(230, 230, 230), font=_font(16))
    for k, im in enumerate(ims):
        x, y = (k % cols) * w, head + (k // cols) * (h + lab)
        sheet.paste(im.resize((w, h)), (x, y))
        bad = flags and flags[k]
        if bad: d.rectangle((x, y, x + w - 1, y + h - 1), outline=(255, 40, 40), width=4)
        if bars is not None:
            bw = int((w - 4) * max(0.0, min(1.0, bars[k])))
            d.rectangle((x + 2, y + h - 6, x + 2 + bw, y + h - 2), fill=(255, 80, 80) if bad else (90, 200, 255))
        d.text((x + 3, y + h + 2), labels[k], fill=(255, 210, 60) if not bad else (255, 90, 90), font=f)
    sheet.save(out, quality=88)


def profile_png(cam, diff, fps, t_offset, seams, findings, out, cuts=()):
    from PIL import Image, ImageDraw
    n = len(cam); W, lane = 1400, 120
    im = Image.new("RGB", (W, 2 * lane + 34), (18, 18, 20)); d = ImageDraw.Draw(im); f = _font(13)
    dur = max(n / fps, 1e-6)
    X = lambda i: int(i / max(1, n - 1) * (W - 1))
    for li, (name, ys) in enumerate((("speed px/f @1080 (global motion)", cam), ("visible change p99.9 |diff|", diff))):
        y0 = li * lane; ys = np.array(ys, float); hi = max(1e-6, float(np.percentile(ys, 99.5)) if len(ys) else 1)
        pts = [(X(i), int(y0 + lane - 8 - min(v, hi) / hi * (lane - 24))) for i, v in enumerate(ys)]
        if len(pts) > 1: d.line(pts, fill=(120, 200, 255), width=2)
        d.text((6, y0 + 4), name, fill=(200, 200, 200), font=f)
        d.line([(0, y0 + lane - 1), (W, y0 + lane - 1)], fill=(55, 55, 60))
    for c in cuts: d.line([(X(c), 0), (X(c), 2 * lane)], fill=(255, 220, 60))
    for s in seams:
        i = int(round((s - t_offset) * fps))
        if 0 <= i < n: d.line([(X(i), 0), (X(i), 2 * lane)], fill=(160, 120, 255), width=2)
    for fd in findings:
        i = fd["frame"]
        d.ellipse((X(i) - 5, lane - 14, X(i) + 5, lane - 4), fill=(255, 50, 50))
    step = 0.5 if dur <= 6 else 1 if dur <= 20 else 5
    t = math.ceil(t_offset / step) * step
    while t <= t_offset + dur:
        x = X(int(round((t - t_offset) * fps))); d.text((x + 2, 2 * lane + 10), f"{t:.1f}s", fill=(160, 160, 160), font=f)
        d.line([(x, 2 * lane), (x, 2 * lane + 8)], fill=(120, 120, 120)); t += step
    d.text((W - 400, 4), "purple = seam · yellow = cut · red dot = finding", fill=(150, 150, 150), font=f)
    im.save(out)


def ffprobe_json(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)])
    if r.returncode != 0: raise Fail(f"ffprobe cannot read {path}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout)
