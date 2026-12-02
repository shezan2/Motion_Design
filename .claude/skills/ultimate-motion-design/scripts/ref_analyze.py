#!/usr/bin/env python3
"""Reference analysis: measure a reference video instead of eyeballing it.

  python3 ref_analyze.py <video> <out_dir> [--library <dir>] [--width 240] [--drill 0.35] [--roi auto|none|x,y,w,h]

--roi: measure only the region where the picture changes. "auto" (default) finds it, which matters for
screen recordings filmed off a monitor or a comp shown inside a frame; px values then refer to that
region scaled to 1080 wide. x,y,w,h in source pixels sets it by hand, "none" uses the whole frame.

Writes to <out_dir>:
  breakdown.md          readable summary (read this first)
  analysis.json         all measurements (per-frame series, cuts, shots, motion segments, transitions, audio)
  timeline.png          luma / cut score / motion / sharpness / audio on one time axis, cuts marked
  shots.jpg             one frame per shot with index + timestamp
  drills/drill_NN.jpg   EVERY frame (native fps) around each transition candidate
  transitions_draft/    one JSON per measured transition, in the library schema (verdict "untested")

What is measured per frame: mean luma, colour-histogram distance to previous frame (cuts), Laplacian
sharpness (motion blur), global camera motion (translation / scale / rotation from tracked features,
phase correlation as fallback for flat graphics), dense-flow motion energy.
Motion segments are fitted against the library curves (named, settle with overshoot, free bezier).
Audio: onset times (spectral flux), tempo, integrated loudness; visual events are paired with the
nearest onset to give the SFX offset.
Requires: ffmpeg/ffprobe, numpy, scipy, opencv-python, Pillow.
"""
import argparse, json, math, os, pathlib, shutil, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import least_squares
from scipy.signal import find_peaks

HERE = pathlib.Path(__file__).resolve().parent
# library: $DIRECTOR_LIBRARY, else <skill>/library (shipped), else none
try:
    sys.path.insert(0, str(HERE)); import config as _cfg  # noqa: E402
    DEFAULT_LIB = str(_cfg.library_dir()[0] or (HERE.parent / "library"))
except Exception:  # noqa: BLE001 - analysis must still run without a profile
    DEFAULT_LIB = os.environ.get("DIRECTOR_LIBRARY") or str(HERE.parent / "library")


# ---------------------------------------------------------------- probe / decode
VF_PRE = ""   # crop filter for the active region, prepended to every decode


def probe(src):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", src],
                                  capture_output=True, text=True, check=True).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    num, den = map(int, v.get("avg_frame_rate", v["r_frame_rate"]).split("/"))
    fps = num / den if den else 30.0
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []):
        if "rotation" in sd: rot = int(sd["rotation"])
    rot = int(v.get("tags", {}).get("rotate", rot))
    if abs(rot) % 180 == 90: w, h = h, w          # ffmpeg auto-rotates on decode: report displayed size
    dur = float(j["format"].get("duration", v.get("duration", 0)))
    return {"fps": fps, "width": w, "height": h, "rotation": rot, "duration_s": dur,
            "frames_est": int(round(dur * fps)), "has_audio": a is not None, "codec": v.get("codec_name"),
            "made_with": made_with(j, v)}


def made_with(j, v):
    """Encoder / handler / app tags: often reveal the editing tool (CapCut, Premiere, AE, Lavf = re-encoded)."""
    tags = {}
    for src in (j.get("format", {}).get("tags", {}), v.get("tags", {})):
        for k, val in src.items():
            kl = k.lower()
            if any(x in kl for x in ("encoder", "handler", "software", "comment", "creation_time", "major_brand", "com.apple", "vendor")):
                tags[k] = str(val)[:80]
    hint = " ".join(tags.values()).lower()
    guess = next((n for key, n in (("capcut", "CapCut"), ("premiere", "Premiere Pro"), ("after effects", "After Effects"),
                                    ("davinci", "DaVinci Resolve"), ("final cut", "Final Cut"), ("lavf", "re-encoded (ffmpeg/platform)"),
                                    ("isom", None)) if key in hint and n), None)
    return {"tags": tags, "tool_guess": guess}


def frames(src, w, h):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", f"{VF_PRE}scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def grab(src, t, w):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, t):.4f}", "-i", src, "-frames:v", "1", "-vf", f"{VF_PRE}scale={w}:-2",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(__import__("io").BytesIO(raw)).convert("RGB") if raw else Image.new("RGB", (w, w * 16 // 9))


def all_frames_between(src, t0, t1, w):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, t0):.4f}", "-i", src, "-t", f"{t1 - t0:.4f}",
                          "-vf", f"{VF_PRE}scale={w}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    out, i = [], 0
    sig = b"\x89PNG\r\n\x1a\n"
    parts = raw.split(sig)[1:]
    import io
    for prt in parts:
        try: out.append(Image.open(io.BytesIO(sig + prt)).convert("RGB"))
        except Exception: pass
    return out


def detect_roi(src, meta, pairs=80):
    """Bounding box (source px) of the part of the frame whose content changes, or None if that is most of the frame.
    Neighbouring frames are aligned first (so a handheld phone filming a monitor does not light up the whole
    room), then the residual is accumulated per pixel; the largest connected changing area wins. Finds a
    filmed monitor, a picture-in-picture comp or a phone mockup and ignores the static surroundings."""
    sw = 160; sh = int(round(sw * meta["height"] / meta["width"])); sh -= sh % 2
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", f"scale={sw}:{sh}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    n = len(raw) // (sw * sh)
    if n < 8: return None
    st = np.frombuffer(raw[:n * sw * sh], np.uint8).reshape(n, sh, sw)
    gap = max(1, int(round(meta["fps"] / 10)))           # ~0.1 s apart: enough change, little drift
    acc = np.zeros((sh, sw), np.float32); used = 0
    for i in np.linspace(0, n - 1 - gap, min(pairs, n - gap)).astype(int):
        a_, b_ = st[i], st[i + gap]
        M = None
        pts = cv2.goodFeaturesToTrack(a_, maxCorners=200, qualityLevel=0.01, minDistance=4)
        if pts is not None and len(pts) >= 12:
            nxt, ok, _ = cv2.calcOpticalFlowPyrLK(a_, b_, pts, None, winSize=(15, 15), maxLevel=2)
            ok = ok.reshape(-1) == 1
            if ok.sum() >= 10: M, _ = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0)
        w_ = cv2.warpAffine(a_, M, (sw, sh), borderMode=cv2.BORDER_REPLICATE) if M is not None else a_
        r = cv2.absdiff(cv2.GaussianBlur(w_, (3, 3), 0), cv2.GaussianBlur(b_, (3, 3), 0)).astype(np.float32)
        acc += np.minimum(r, 60); used += 1
    d = acc / max(used, 1)
    d[:3, :] = d[-3:, :] = 0; d[:, :3] = d[:, -3:] = 0     # warp borders
    # relative to the strongest change: a fixed percentile would always mark the same share of the frame
    thr = max(1.5, 0.3 * float(np.percentile(d, 99)))
    mask = (d > thr).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))    # stray edge pixels
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))  # fill flat areas inside the active region
    k, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
    if k <= 1: return None
    best = max(range(1, k), key=lambda j: float(d[lab == j].sum()))
    x, y, w, h = (int(v) for v in stats[best, :4])
    if w * h > 0.7 * sw * sh or w < sw * 0.15 or h < sh * 0.05: return None
    sx, sy = meta["width"] / sw, meta["height"] / sh
    pad = 2
    x0, y0 = max(0, x - pad), max(0, y - pad); x1, y1 = min(sw, x + w + pad), min(sh, y + h + pad)
    X, Y, W, H = int(x0 * sx), int(y0 * sy), int((x1 - x0) * sx), int((y1 - y0) * sy)
    return [X, Y, W - W % 2, H - H % 2]


def carrier_motion(src, meta, roi, width=320):
    """Per-frame motion of everything OUTSIDE the active region (the room around a filmed monitor = the phone's
    own shake). Returned per frame as dx, dy (source px), scale, rot; subtracting it leaves the comp's camera."""
    W, H = meta["frame_size"]; w = width - width % 2; h = int(round(w * H / W)); h -= h % 2
    k = w / W
    x, y, rw, rh = roi
    mask = np.full((h, w), 255, np.uint8)
    m = int(0.03 * w)
    mask[max(0, int(y * k) - m):int((y + rh) * k) + m, max(0, int(x * k) - m):int((x + rw) * k) + m] = 0
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         stdout=subprocess.PIPE)
    out, prev, n = [], None, w * h
    cx, cy = (x + rw / 2) * k, (y + rh / 2) * k      # report the carrier's effect at the region's centre
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        g = np.frombuffer(b, np.uint8).reshape(h, w)
        r = {"dx": 0.0, "dy": 0.0, "scale": 1.0, "rot": 0.0, "ok": False}
        if prev is not None:
            pts = cv2.goodFeaturesToTrack(prev, maxCorners=300, qualityLevel=0.01, minDistance=6, mask=mask)
            if pts is not None and len(pts) >= 20:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None, winSize=(21, 21), maxLevel=3)
                good = st.reshape(-1) == 1
                if good.sum() >= 15:
                    M, inl = cv2.estimateAffinePartial2D(pts[good], nxt[good], method=cv2.RANSAC, ransacReprojThreshold=1.5)
                    if M is not None and inl is not None and inl.sum() >= 10:
                        tx = M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx
                        ty = M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy
                        r = {"dx": float(tx / k), "dy": float(ty / k), "scale": float(math.hypot(M[0, 0], M[1, 0])),
                             "rot": float(math.degrees(math.atan2(M[1, 0], M[0, 0]))), "ok": True}
        out.append(r); prev = g
    p.wait()
    return out


# ---------------------------------------------------------------- per-frame measurement
def measure(src, meta, width):
    w = width - width % 2
    h = int(round(w * meta["height"] / meta["width"])); h -= h % 2
    rows, prev_g, prev_hist = [], None, None
    fl = dict(maxCorners=300, qualityLevel=0.01, minDistance=6, blockSize=7)
    for fr in frames(src, w, h):
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1, 2], None, [16, 4, 4], [0, 180, 0, 256, 0, 256])
        cv2.normalize(hist, hist)
        r = {"luma": float(g.mean()), "sharp": float(cv2.Laplacian(g, cv2.CV_64F).var()),
             "cut": 0.0, "resid": 0.0, "dx": 0.0, "dy": 0.0, "scale": 1.0, "rot": 0.0, "energy": 0.0, "track_ok": False, "inl": 0.0}
        if prev_g is not None:
            r["cut"] = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA))
            small_p, small_c = cv2.resize(prev_g, (96, int(96 * h / w))), cv2.resize(g, (96, int(96 * h / w)))
            flow = cv2.calcOpticalFlowFarneback(small_p, small_c, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            r["energy"] = float(np.median(np.linalg.norm(flow, axis=2)) * w / 96)
            pts = cv2.goodFeaturesToTrack(prev_g, mask=None, **fl)
            M = None
            if pts is not None and len(pts) >= 20:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev_g, g, pts, None, winSize=(21, 21), maxLevel=3)
                good = st.reshape(-1) == 1
                if good.sum() >= 15:
                    M, inl = cv2.estimateAffinePartial2D(pts[good], nxt[good], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                    if M is not None and inl is not None and inl.sum() < 10: M = None
                    if M is not None: r["inl"] = float(inl.sum()) / float(good.sum())   # share of features that agree = rigid camera move
            # residual: how much of the new frame is NOT explained by the previous frame + camera motion
            # (catches cuts between images with similar colours, which the histogram misses)
            Mw = M if M is not None else np.float32([[1, 0, 0], [0, 1, 0]])
            if M is None:
                (sx, sy), resp = cv2.phaseCorrelate(np.float32(prev_g), np.float32(g))
                if resp > 0.1: Mw = np.float32([[1, 0, sx], [0, 1, sy]])
            warped = cv2.warpAffine(prev_g, Mw, (w, h), borderMode=cv2.BORDER_REPLICATE)
            m = 8  # ignore borders that the warp invents
            a1, a2 = cv2.GaussianBlur(warped, (5, 5), 0)[m:-m, m:-m], cv2.GaussianBlur(g, (5, 5), 0)[m:-m, m:-m]
            r["resid"] = float(np.mean(cv2.absdiff(a1, a2))) / 255.0
            if M is not None:
                s = math.hypot(M[0, 0], M[1, 0])
                # translation of the frame centre (so zoom about the centre is not read as a pan)
                cx, cy = w / 2, h / 2
                tx = M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx
                ty = M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy
                r.update(dx=float(tx), dy=float(ty), scale=float(s), rot=float(math.degrees(math.atan2(M[1, 0], M[0, 0]))), track_ok=True)
            else:
                (sx, sy), resp = cv2.phaseCorrelate(np.float32(prev_g), np.float32(g))
                if resp > 0.1: r.update(dx=float(sx), dy=float(sy))
        rows.append(r)
        prev_g, prev_hist = g, hist
    # px measured at analysis width -> px at 1080-wide reference frame
    k = 1080.0 / w
    for r in rows:
        r["dx"] *= k; r["dy"] *= k; r["energy"] *= k
    return rows, (w, h)


# ---------------------------------------------------------------- events
def robust_thresh(x, k, floor):
    med = float(np.median(x)); mad = float(np.median(np.abs(x - med))) + 1e-9
    return max(floor, med + k * 1.4826 * mad)


def detect_cuts(rows, fps):
    """Cut = colour histogram jumps OR the frame is not explained by the previous one + camera motion.
    Both scores are normalised by their own robust threshold; a cut is a local max > 1 of the larger one."""
    c = np.array([r["cut"] for r in rows]); e = np.array([r.get("resid", 0.0) for r in rows])
    th_c = robust_thresh(c[1:], 8, 0.30)
    th_e = robust_thresh(e[1:], 10, 0.06)
    score = np.maximum(c / th_c, e / th_e)
    # a residual spike must stand out against its neighbours (motion blur raises a whole run of frames)
    neigh = np.array([np.median(np.r_[e[max(0, i - 4):i], e[i + 1:i + 5]]) if len(e) > 1 else 0 for i in range(len(e))])
    resid_ok = e > 2.5 * neigh + 0.02
    score = np.where((c / th_c >= 1) | resid_ok, score, 0)
    pk, _ = find_peaks(np.r_[0, score[1:]], height=1.0, distance=max(2, int(fps * 0.15)))
    for r_, s in zip(rows, score): r_["cut_score"] = float(s)
    return [int(i) for i in pk], round(float(th_c), 3)


def detect_flashes(rows):
    l = np.array([r["luma"] for r in rows])
    base = np.convolve(l, np.ones(15) / 15, mode="same")
    pk, _ = find_peaks(l - base, height=40, distance=4)
    return [int(i) for i in pk]


def shots_from_cuts(n, cuts):
    b = [0] + cuts + [n]
    return [(b[i], b[i + 1]) for i in range(len(b) - 1) if b[i + 1] - b[i] > 0]


# ---------------------------------------------------------------- curve fitting
sys.path.insert(0, str(HERE))
try:
    from curves import NAMED, bezier, settle
except ImportError:  # library runtime as fallback
    sys.path.insert(0, str(pathlib.Path(DEFAULT_LIB) / "runtime"))
    from curves import NAMED, bezier, settle


def fit_progress(p):
    """p: measured progress 0..1(+overshoot) sampled evenly over the segment. Returns best fits."""
    u = np.linspace(0, 1, len(p))
    res = []
    for name, f in NAMED.items():
        res.append({"type": "named", "name": name, "rmse": float(np.sqrt(np.mean((np.array([f(x) for x in u]) - p) ** 2)))})
    os_ = float(max(0.0, p.max() - 1.0))
    if os_ > 0.01:
        f = settle(min(0.6, os_))
        res.append({"type": "settle", "params": [round(os_, 3)], "rmse": float(np.sqrt(np.mean((np.array([f(x) for x in u]) - p) ** 2)))})
    def err(q):
        f = bezier(*q); return np.array([f(x) for x in u]) - np.clip(p, 0, 1.0)
    try:
        q = least_squares(err, [0.4, 0.0, 0.2, 1.0], bounds=([0, -0.5, 0, 0], [1, 1.5, 1, 1.5])).x
        res.append({"type": "bezier", "params": [round(float(v), 3) for v in q], "rmse": float(np.sqrt(np.mean(err(q) ** 2)))})
    except Exception:
        pass
    res.sort(key=lambda r: r["rmse"])
    best_named = min((r for r in res if r["type"] in ("named", "settle")), key=lambda r: r["rmse"])
    top = res[:3]
    if best_named not in top: top.append(best_named)
    return top, os_


def fit_authored(p_all, fps):
    """Fit each library curve with free start and duration over the UNTRIMMED window.
    Returns the authored timing (what to type into the rebuild), not the visible 0.5-99.5 % span."""
    t = np.arange(len(p_all)) / fps
    best = None
    cands = list(NAMED.items())
    os_ = float(max(0.0, p_all.max() - 1.0))
    if os_ > 0.01: cands.append((f"settle({os_:.3f})", settle(min(0.6, os_))))
    span = len(p_all) / fps
    for name, f in cands:
        fv = np.vectorize(f)
        def err(q):
            t0, d = q
            return fv(np.clip((t - t0) / max(d, 1e-3), 0, 1)) - p_all
        for d0 in (0.4 * span, 0.7 * span):
            try:
                q = least_squares(err, [0.1 * span, d0], bounds=([-0.5 * span, 2 / fps], [span, 2 * span])).x
            except Exception:
                continue
            r = float(np.sqrt(np.mean(err(q) ** 2)))
            if best is None or r < best["rmse"]:
                best = {"curve": name, "start_offset_s": round(float(q[0]), 3), "dur_s": round(float(q[1]), 3), "rmse": round(r, 4)}
    return best


def motion_segments(rows, shots, fps):
    """Continuous camera moves inside a shot, per channel (x, y, scale, rot)."""
    segs = []
    chans = {"x": ("dx", 0.0, 1.5), "y": ("dy", 0.0, 1.5), "scale": ("scale", 1.0, 0.004), "rot": ("rot", 0.0, 0.08)}
    for si, (a, b) in enumerate(shots):
        for ch, (key, rest, th) in chans.items():
            v = np.array([rows[i][key] - rest for i in range(a + 1, b)])  # velocities inside the shot (skip the cut frame)
            if len(v) < 4: continue
            vs = np.convolve(v, np.ones(3) / 3, mode="same")
            mov = np.abs(vs) > th
            i = 0
            while i < len(mov):
                if not mov[i]: i += 1; continue
                j = i
                while j < len(mov) and (mov[j] or (j + 2 < len(mov) and mov[j + 1:j + 3].any())): j += 1
                hi = j  # short runs skip the fit but must still advance i
                if j - i >= 3:
                    lo, hi = max(0, i - 2), j
                    # include the settle tail: extend while the next 0.15 s still move more than 1 % of the move so far
                    # (sum of |v|, so a spring's way back is not cancelled by its way out)
                    amt = float(np.sum(np.abs(v[lo:j]))) + 1e-9; win = max(2, int(fps * 0.15))
                    while hi < len(v) and hi - j < int(fps * 1.0) and float(np.sum(np.abs(v[hi:hi + win]))) > 0.01 * amt: hi += 1
                    hi = min(len(v), hi + 2)
                    lo = max(0, i - 6)
                    step = np.log(np.clip(v[lo:hi] + 1.0, 1e-3, None)) if ch == "scale" else v[lo:hi]
                    pos = np.concatenate([[0], np.cumsum(step)])
                    end = pos[-1]
                    if abs(end) > 1e-6:
                        p_all = pos / end
                        # trim to the real move: first sample that left the start, last sample that was not yet at rest
                        moving_idx = np.where(np.abs(p_all) > 0.005)[0]
                        resting = np.where(np.abs(p_all - 1) > 0.005)[0]
                        s0 = max(0, int(moving_idx[0]) - 1) if len(moving_idx) else 0
                        s1 = min(len(p_all) - 1, int(resting[-1]) + 1) if len(resting) else len(p_all) - 1
                        p = (p_all[s0:s1 + 1] - p_all[s0]) / (1 - p_all[s0] + 1e-12)
                        fits, os_ = fit_progress(p)
                        authored = fit_authored(p_all, fps)
                        if authored: authored["start_s"] = round((a + lo) / fps + authored.pop("start_offset_s"), 3)  # pos[0] = frame before the first velocity
                        vv = np.abs(np.diff(pos[s0:s1 + 1]))
                        pk = int(np.argmax(vv)) if len(vv) else 0
                        f0 = a + lo + s0
                        # anticipation: progress dips the other way before the main move (wind-up)
                        pre = p_all[:s0 + pk + 1]
                        antic = float(max(0.0, -pre.min())) if len(pre) else 0.0
                        # settle swings: how often the move crosses its target after first reaching it
                        tail = p_all[s0:] - 1.0; first = np.where(tail >= 0)[0]
                        swings = 0
                        if len(first):
                            tt = tail[first[0]:]; tt = tt[np.abs(tt) > 0.01]
                            swings = int(np.sum(np.diff(np.sign(tt)) != 0)) if len(tt) > 1 else 0
                        segs.append({"shot": si, "channel": ch, "start_f": f0, "end_f": a + lo + s1,
                                     "start_s": round(f0 / fps, 3), "dur_s": round((s1 - s0) / fps, 3),
                                     "amount": round(float(math.exp(end)) if ch == "scale" else float(end), 3),
                                     "unit": "x" if ch == "scale" else ("deg" if ch == "rot" else "px@1080"),
                                     "peak_vel": round(float(vv.max() if len(vv) else 0) * (100 if ch == "scale" else 1), 3),
                                     "peak_at": round(pk / max(1, len(vv) - 1), 2), "overshoot_pct": round(100 * os_, 1),
                                     "anticipation_pct": round(100 * antic, 1), "settle_swings": swings,
                                     "fits": fits, "authored": authored})
                i = max(j + 1, hi)
    return segs


# ---------------------------------------------------------------- audio
def audio_analysis(src, meta):
    if not meta["has_audio"]: return None
    sr = 22050
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32)
    if len(y) < sr // 4: return None
    hop, win = 220, 1024  # 10 ms hop
    nfr = 1 + (len(y) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(nfr)[:, None]
    S = np.abs(np.fft.rfft(y[idx] * np.hanning(win), axis=1))
    flux = np.maximum(0, np.diff(np.log1p(S), axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux]); flux /= flux.max() + 1e-9
    rms = np.sqrt((y[idx] ** 2).mean(axis=1))
    th = robust_thresh(flux, 4, 0.12)
    pk, _ = find_peaks(flux, height=th, distance=5)
    # refine each onset sample-accurately: first sample in the window whose envelope reaches 50 % of the local peak
    env_s = np.abs(y)
    k = 64; env_s = np.convolve(env_s, np.ones(k) / k, mode="same")
    onsets = []
    for i in pk:
        a0, a1 = max(0, i * hop - win), min(len(y), i * hop + 2 * win)
        seg = env_s[a0:a1]
        if len(seg) == 0: continue
        floor, top = float(np.percentile(seg, 10)), float(seg.max())
        j = int(np.argmax(seg >= floor + 0.5 * (top - floor)))
        onsets.append(round((a0 + j) / sr, 4))
    # tempo from onset-envelope autocorrelation, 60..180 bpm
    env = flux - flux.mean()
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    lags = np.arange(len(ac)) * hop / sr
    ok = (lags >= 60 / 180) & (lags <= 60 / 60)
    bpm = round(60 / lags[ok][np.argmax(ac[ok])], 1) if ok.any() and len(pk) >= 12 else None
    lufs = None
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-nostats", "-i", src, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    for line in r.stderr.splitlines()[::-1]:
        if line.strip().startswith("I:") and "LUFS" in line:
            lufs = float(line.split()[1]); break
    return {"onsets_s": onsets, "bpm": bpm, "lufs": lufs,
            "rms_db": [round(float(20 * np.log10(x + 1e-9)), 1) for x in rms[::5]], "rms_step_s": 0.05}


def nearest(t, xs):
    if not xs: return None
    j = int(np.argmin([abs(x - t) for x in xs])); return round(xs[j] - t, 3)


# ---------------------------------------------------------------- transitions
def classify_transition(rows, i, fps, flashes):
    lo, hi = max(1, i - int(fps * 0.2)), min(len(rows) - 1, i + int(fps * 0.2))
    win = rows[lo:hi + 1]
    sh = np.array([r["sharp"] for r in rows]); base = np.median(sh) + 1e-9
    blur_dip = float(min(r["sharp"] for r in win) / base)
    trans_v = max(math.hypot(r["dx"], r["dy"]) for r in win)
    scale_v = max(abs(math.log(max(r["scale"], 1e-3))) for r in win)
    flash = any(lo <= f <= hi for f in flashes)
    lum = [r["luma"] for r in win]
    fam = "cut"
    if flash: fam = "light-burst"
    elif scale_v > 0.03: fam = "zoom-through" if blur_dip < 0.6 else "punch-zoom"
    elif trans_v > 40 and blur_dip < 0.6: fam = "whip"
    elif trans_v > 15: fam = "push"
    elif blur_dip < 0.5: fam = "blur-dissolve"
    elif min(lum) < 12: fam = "other"  # dip to black
    pre = rows[max(1, i - 3):i]; post = rows[i + 1:i + 4]
    v_in = max((math.hypot(r["dx"], r["dy"]) for r in pre), default=0)
    v_out = max((math.hypot(r["dx"], r["dy"]) for r in post), default=0)
    return {"family_guess": fam, "blur_dip": round(blur_dip, 2), "max_pan_px_per_f": round(trans_v, 1),
            "max_zoom_log_per_f": round(scale_v, 4), "flash": flash, "exit_vel_px_f": round(v_in, 1), "entry_vel_px_f": round(v_out, 1),
            "dip_to_black": min(lum) < 12}


def draft_transition(ref_slug, k, t, cls, segs_near, fps, onset_off):
    phases = []
    for s in segs_near[:3]:
        f = s["fits"][0]
        curve = {"type": f["type"], **({"name": f["name"]} if "name" in f else {}), **({"params": f["params"]} if "params" in f else {})}
        a0 = 1.0 if s["channel"] == "scale" else 0.0
        prop = {"x": "x", "y": "y", "scale": "scale", "rot": "rotate"}[s["channel"]]
        phases.append({"role": "camera", "target": "camera", "start_s": round(s["start_s"] - t, 3), "dur_s": s["dur_s"],
                       "curve": curve, "props": {prop: [a0, round(a0 + s["amount"] if s["channel"] != "scale" else s["amount"], 3)]}})
    if not phases:
        phases = [{"role": "out", "target": "scene", "start_s": 0, "dur_s": round(1 / fps, 4), "curve": {"type": "linear"}}]
    t0 = min(p["start_s"] for p in phases)
    for p in phases: p["start_s"] = round(p["start_s"] - t0, 3)
    dur = round(max(p["start_s"] + p["dur_s"] for p in phases), 3)
    return {
        "id": f"{ref_slug}-t{k:02d}", "name": f"{ref_slug} Transition {k} @ {t:.2f}s", "family": cls["family_guess"],
        "summary": f"Automatisch gemessen bei {t:.2f} s: {cls['family_guess']}, Blur-Dip {cls['blur_dip']}, Pan max {cls['max_pan_px_per_f']} px/f.",
        "styles": [], "duration_s": max(dur, round(1 / fps, 4)), "phases": phases, "overlap_s": 0,
        "motion_blur": {"type": "directional" if cls["blur_dip"] < 0.7 and cls["max_pan_px_per_f"] > 15 else ("zoom" if cls["blur_dip"] < 0.7 else "none"),
                        "follows_velocity": cls["blur_dip"] < 0.7},
        "sfx": ([{"kind": "unknown", "anchor": "start", "offset_s": onset_off}] if onset_off is not None and abs(onset_off) < 0.25 else []),
        "measured": {"is_measured": True, "fps_source": round(fps, 3), "method": "ref_analyze.py (Kamera-Tracking, Kurven-Fit)",
                     "raw": json.dumps(cls, ensure_ascii=False)},
        "rules": [], "pitfalls": ["Entwurf: Familie geraten, Phasen nur Kamera — Objekte im Bild im Drill pruefen und ergaenzen"],
        "verdict": "untested", "source": {"kind": "reference-replica", "ref": ref_slug}, "shareable": True,
        "license_note": "Messwerte aus Fremdreferenz; Referenz-Frames nicht weitergeben",
    }


# ---------------------------------------------------------------- library matching
def load_library(lib):
    out = []
    for f in sorted(pathlib.Path(lib, "transitions").glob("*.json")):
        try: out.append(json.loads(f.read_text()))
        except Exception: pass
    return out


def match_library(draft, lib):
    if not lib: return []
    from curves import curve_from
    sc = []
    u = np.linspace(0, 1, 20)
    mine = draft["phases"][0]
    try: mc = np.array([curve_from(mine["curve"], mine["dur_s"])(x) for x in u])
    except Exception: mc = u
    for t in lib:
        s = 0.0
        s += 0 if t["family"] == draft["family"] else 1.0
        s += min(1.0, abs(math.log((t["duration_s"] + 1e-3) / (draft["duration_s"] + 1e-3))))
        try:
            ph = max(t["phases"], key=lambda p: p["dur_s"])
            tc = np.array([curve_from(ph["curve"], ph["dur_s"])(x) for x in u])
            s += float(np.sqrt(np.mean((tc - mc) ** 2))) * 2
        except Exception:
            s += 0.5
        s -= 0.15 if t.get("verdict") == "approved" else 0
        sc.append((s, t["id"], t.get("verdict"), t["family"], t["duration_s"]))
    sc.sort()
    return [{"id": i, "verdict": v, "family": f, "duration_s": d, "distance": round(s, 2)} for s, i, v, f, d in sc[:3]]


# ---------------------------------------------------------------- pictures
def font(sz):
    try: return ImageFont.load_default(size=sz)
    except TypeError: return ImageFont.load_default()


def label(im, txt):
    d = ImageDraw.Draw(im); f = font(max(12, im.width // 10))
    bb = d.textbbox((0, 0), txt, font=f); d.rectangle((0, 0, bb[2] + 6, bb[3] + 4), fill="black"); d.text((3, 1), txt, fill="yellow", font=f)
    return im


def sheet(ims, cols, out):
    if not ims: return
    w, h = ims[0].size; rows = -(-len(ims) // cols)
    c = Image.new("RGB", (cols * w, rows * h), "black")
    for i, im in enumerate(ims): c.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    c.save(out, quality=88)


def timeline_png(rows, fps, cuts, flashes, audio, out):
    n = len(rows); W, lane = 1600, 90
    lanes = [("luma", [r["luma"] for r in rows]), ("cut score", [r["cut"] for r in rows]),
             ("pan px/f", [math.hypot(r["dx"], r["dy"]) for r in rows]), ("zoom %/f", [abs(r["scale"] - 1) * 100 for r in rows]),
             ("flow energy", [r["energy"] for r in rows]), ("sharpness", [r["sharp"] for r in rows])]
    if audio: lanes.append(("audio dB", audio["rms_db"]))
    im = Image.new("RGB", (W, lane * len(lanes) + 30), (18, 18, 20)); d = ImageDraw.Draw(im); f = font(14)
    dur = n / fps
    for li, (name, ys) in enumerate(lanes):
        y0 = li * lane; ys = np.array(ys, float)
        lo, hi = (np.percentile(ys, 1), np.percentile(ys, 99.5)) if len(ys) else (0, 1)
        if hi - lo < 1e-9: hi = lo + 1
        step = (audio["rms_step_s"] if name == "audio dB" else 1 / fps)
        pts = [(int(i * step / dur * (W - 1)), int(y0 + lane - 8 - (min(max(v, lo), hi) - lo) / (hi - lo) * (lane - 20))) for i, v in enumerate(ys)]
        if len(pts) > 1: d.line(pts, fill=(120, 200, 255), width=1)
        d.text((6, y0 + 4), name, fill=(200, 200, 200), font=f); d.line([(0, y0 + lane - 1), (W, y0 + lane - 1)], fill=(50, 50, 55))
    for c in cuts: x = int(c / fps / dur * (W - 1)); d.line([(x, 0), (x, lane * len(lanes))], fill=(255, 80, 80))
    for c in flashes: x = int(c / fps / dur * (W - 1)); d.line([(x, 0), (x, lane * len(lanes))], fill=(255, 220, 60))
    if audio:
        for t in audio["onsets_s"]: x = int(t / dur * (W - 1)); d.line([(x, lane * (len(lanes) - 1)), (x, lane * len(lanes))], fill=(120, 255, 140))
    for s in range(0, int(dur) + 1):
        x = int(s / dur * (W - 1)); d.text((x + 2, lane * len(lanes) + 8), f"{s}s", fill=(160, 160, 160), font=f)
    im.save(out)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--library", default=DEFAULT_LIB); ap.add_argument("--width", type=int, default=240)
    ap.add_argument("--drill", type=float, default=0.35, help="seconds before/after a transition in the drill sheet")
    ap.add_argument("--slug", default=None)
    ap.add_argument("--force", action="store_true", help="re-analyse into a folder that already holds an analysis")
    ap.add_argument("--roi", default="auto", help="auto | none | x,y,w,h (source px): region that is measured")
    ap.add_argument("--no-carrier", action="store_true", help="keep the motion of the frame around the region (default: subtract it)")
    a = ap.parse_args()
    if not os.path.isfile(a.video):
        sys.exit(f"error: video not found: {a.video}")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("error: ffmpeg/ffprobe not found (run doctor.py)")
    if pathlib.Path(a.out).exists() and (pathlib.Path(a.out) / "analysis.json").exists() and not a.force:
        sys.exit(f"error: {a.out} already holds an analysis (use --force or another folder)")
    out = pathlib.Path(a.out); (out / "drills").mkdir(parents=True, exist_ok=True); (out / "transitions_draft").mkdir(exist_ok=True)
    slug = a.slug or "".join(ch if ch.isalnum() else "-" for ch in pathlib.Path(a.video).stem.lower()).strip("-")[:30]
    meta = probe(a.video)
    global VF_PRE
    roi = None
    if a.roi == "auto": roi = detect_roi(a.video, meta)
    elif a.roi != "none":
        try: roi = [int(v) for v in a.roi.split(",")]; assert len(roi) == 4 and roi[2] > 16 and roi[3] > 16
        except (ValueError, AssertionError): sys.exit("error: --roi must be auto, none or x,y,w,h")
    if roi:
        VF_PRE = f"crop={roi[2]}:{roi[3]}:{roi[0]}:{roi[1]},"
        meta["roi"] = roi; meta["frame_size"] = [meta["width"], meta["height"]]
        meta["width"], meta["height"] = roi[2], roi[3]
        print(f"      active region {roi[2]}x{roi[3]} at {roi[0]},{roi[1]} (rest of the frame is static, ignored)", flush=True)
    print(f"[1/6] {meta['width']}x{meta['height']} @ {meta['fps']:.3f} fps, {meta['duration_s']:.2f} s, measuring every frame ...", flush=True)
    rows, (aw, ah) = measure(a.video, meta, a.width)
    fps, n = meta["fps"], len(rows)
    carrier = None
    if roi and not a.no_carrier:
        carrier = carrier_motion(a.video, meta, roi)
        ok = sum(c["ok"] for c in carrier)
        if ok >= 0.5 * len(carrier):
            kk = 1080.0 / roi[2]
            for r, c in zip(rows, carrier):   # comp camera = motion inside the region minus the phone/frame carrying it
                if c["ok"]:
                    r["dx"] -= c["dx"] * kk; r["dy"] -= c["dy"] * kk; r["scale"] /= max(c["scale"], 1e-6); r["rot"] -= c["rot"]
            mag = np.median([math.hypot(c["dx"], c["dy"]) for c in carrier if c["ok"]])
            print(f"      carrier (room/phone) motion removed: median {mag:.2f} px/frame, tracked {ok}/{len(carrier)} frames", flush=True)
            meta["carrier_removed"] = True
        else:
            carrier = None
    print(f"[2/6] {n} frames measured, detecting cuts/flashes ...", flush=True)
    cuts, cut_th = detect_cuts(rows, fps)
    flashes = detect_flashes(rows)
    for i in set(cuts) | set(flashes) | {f + 1 for f in flashes}:   # tracker output across a cut is meaningless
        if i < len(rows): rows[i].update(dx=0.0, dy=0.0, scale=1.0, rot=0.0, energy=0.0)
    shots = shots_from_cuts(n, cuts)
    print(f"[3/6] {len(cuts)} cuts, {len(shots)} shots, fitting motion curves ...", flush=True)
    segs = motion_segments(rows, shots, fps)
    print("[4/6] audio ...", flush=True)
    audio = audio_analysis(a.video, meta)
    onsets = audio["onsets_s"] if audio else []
    # transition candidates: cuts + flashes + strong in-shot blur dips with motion (whips without hard cut)
    sh = np.array([r["sharp"] for r in rows]); en = np.array([r["energy"] for r in rows])
    soft = [int(i) for i in find_peaks(-sh / (np.median(sh) + 1e-9), height=-0.45, distance=int(fps * 0.3))[0] if en[i] > robust_thresh(en, 4, 3)]
    raw = sorted(set(cuts) | set(flashes) | {i for i in soft if all(abs(i - c) > fps * 0.2 for c in cuts)})
    cand = []
    for i in raw:  # one transition = events closer than 0.15 s (flash + cut, cut + blur dip); keep the hard cut if any
        if cand and i - cand[-1][-1] <= fps * 0.15: cand[-1].append(i)
        else: cand.append([i])
    cand = [next((i for i in g if i in cuts), g[0]) for g in cand]
    lib = load_library(a.library)
    trans = []
    print(f"[5/6] {len(cand)} transition candidates, drills + drafts ...", flush=True)
    for k, i in enumerate(cand, 1):
        t = i / fps
        cls = classify_transition(rows, i, fps, flashes)
        near = sorted([s for s in segs if s["start_s"] - 0.6 <= t <= s["start_s"] + s["dur_s"] + 0.6], key=lambda s: -abs(s["peak_vel"]))
        off = nearest(t, onsets)
        if off is not None and abs(off) > 0.25: off = None      # no sound event belongs to this transition
        dr = draft_transition(slug, k, t, cls, near, fps, off)
        dr["library_match"] = match_library(dr, lib)
        (out / "transitions_draft" / f"{dr['id']}.json").write_text(json.dumps({k2: v for k2, v in dr.items() if k2 != "library_match"}, ensure_ascii=False, indent=1))
        ims = all_frames_between(a.video, t - a.drill, t + a.drill, 200)[:48]
        t_first = max(0.0, t - a.drill)
        sheet([label(im, f"{t_first + j / fps:.3f}") for j, im in enumerate(ims)], 8, out / "drills" / f"drill_{k:02d}.jpg")
        trans.append({"k": k, "frame": i, "t": round(t, 3), "is_hard_cut": i in cuts, **cls, "sfx_offset_s": off,
                      "motion_near": [{x: s[x] for x in ("channel", "start_s", "dur_s", "amount", "overshoot_pct")} | {"best_fit": s["fits"][0]} for s in near[:3]],
                      "library_match": dr["library_match"], "draft": f"transitions_draft/{dr['id']}.json"})
    print("[6/6] pictures + breakdown ...", flush=True)
    sheet([label(grab(a.video, (s0 + s1) / 2 / fps, 160), f"#{j} {s0 / fps:.2f}s") for j, (s0, s1) in enumerate(shots[:80])], 8, out / "shots.jpg")
    timeline_png(rows, fps, cuts, flashes, audio, out / "timeline.png")
    shot_len = [(b - a_) / fps for a_, b in shots]
    sync = [nearest(c / fps, onsets) for c in cuts] if onsets else []
    sync_ok = [x for x in sync if x is not None and abs(x) < 0.15]
    res = {"source": os.path.abspath(a.video), "meta": meta, "analysis_size": [aw, ah], "cut_threshold": round(cut_th, 3), "cuts_f": cuts, "cuts_s": [round(c / fps, 3) for c in cuts],
           "flashes_s": [round(f / fps, 3) for f in flashes], "shots": [{"start_s": round(a_ / fps, 3), "dur_s": round((b - a_) / fps, 3)} for a_, b in shots],
           "motion_segments": segs, "transitions": trans, "audio": audio,
           "stats": {"cuts_per_min": round(len(cuts) / max(1e-6, n / fps) * 60, 1), "mean_shot_s": round(float(np.mean(shot_len)), 2) if shot_len else None,
                     "median_shot_s": round(float(np.median(shot_len)), 2) if shot_len else None,
                     "cuts_on_onset_pct": round(100 * len(sync_ok) / len(sync), 0) if sync else None,
                     "median_cut_to_onset_s": round(float(np.median(sync_ok)), 3) if sync_ok else None},
           "series": {k: [round(r[k], 4) for r in rows] for k in ("luma", "cut", "dx", "dy", "scale", "rot", "energy", "sharp", "inl")}}
    if carrier: res["series"]["carrier_dx"] = [round(c["dx"], 3) for c in carrier[:n]]; res["series"]["carrier_dy"] = [round(c["dy"], 3) for c in carrier[:n]]
    (out / "analysis.json").write_text(json.dumps(res, ensure_ascii=False))
    write_breakdown(out, a.video, res)
    print(f"done -> {out / 'breakdown.md'}")


def write_breakdown(out, video, r):
    m, st, au = r["meta"], r["stats"], r["audio"]
    L = [f"# Reference breakdown: {pathlib.Path(video).name}", "",
         f"- **Format:** {m['width']}x{m['height']} ({'9:16' if m['height'] > m['width'] else '16:9' if m['width'] > m['height'] else '1:1'}-ish), {m['fps']:.3f} fps, {m['duration_s']:.2f} s" + (f", rotation {m['rotation']}°" if m['rotation'] else ""),
         f"- **Cutting:** {len(r['cuts_s'])} hard cuts, {st['cuts_per_min']} per minute, shot length median {st['median_shot_s']} s / mean {st['mean_shot_s']} s",
         f"- **Flashes:** {len(r['flashes_s'])}" + (f" at {', '.join(map(str, r['flashes_s'][:12]))} s" if r['flashes_s'] else "")]
    mw = m.get("made_with") or {}
    if mw.get("tags"):
        L.append(f"- **Made with:** {mw.get('tool_guess') or 'unknown'} — " + ", ".join(f"{k}={v}" for k, v in list(mw['tags'].items())[:6]))
    if au:
        L.append(f"- **Audio:** tempo ~{au['bpm']} bpm, loudness {au['lufs']} LUFS, {len(au['onsets_s'])} onsets; "
                 f"{st['cuts_on_onset_pct']}% of cuts within 150 ms of an onset (median offset {st['median_cut_to_onset_s']} s, negative = sound before picture)")
    else:
        L.append("- **Audio:** none")
    L += ["", "## Transitions", "", "| # | t (s) | hard cut | guess | blur dip | pan px/f | exit→entry px/f | SFX offset | best library match |", "|---|---|---|---|---|---|---|---|---|"]
    for t in r["transitions"]:
        lm = t["library_match"][0] if t["library_match"] else None
        L.append(f"| {t['k']} | {t['t']} | {'yes' if t['is_hard_cut'] else 'no'} | {t['family_guess']} | {t['blur_dip']} | {t['max_pan_px_per_f']} | "
                 f"{t['exit_vel_px_f']}→{t['entry_vel_px_f']} | {t['sfx_offset_s']} | " + (f"`{lm['id']}` ({lm['verdict']}, d={lm['distance']})" if lm else "–") + " |")
    L += ["", "## Camera moves (fitted curves)", "", "| shot | channel | visible start–dur (s) | amount | overshoot · swings · wind-up | peak at | best free fit (rmse) | **authored: curve · start · dur (rmse)** |", "|---|---|---|---|---|---|---|---|"]
    for s in sorted(r["motion_segments"], key=lambda s: s["start_s"])[:60]:
        f = s["fits"][0]; nm = f.get("name") or f"{f['type']} {f.get('params')}"
        au = s.get("authored")
        au_s = f"**{au['curve']}** · {au['start_s']} · {au['dur_s']} ({au['rmse']:.3f})" if au else "–"
        L.append(f"| {s['shot']} | {s['channel']} | {s['start_s']}–{s['dur_s']} | {s['amount']} {s['unit']} | {s['overshoot_pct']}% · {s.get('settle_swings', 0)} · {s.get('anticipation_pct', 0)}% | {s['peak_at']} | {nm} ({f['rmse']:.3f}) | {au_s} |")
    L += ["", "## How to read this", "",
          "- `drills/drill_NN.jpg` shows every frame around transition NN: confirm the guess there; object motion (cards, text) is NOT in the camera numbers.",
          "- **Authored** = library curve with free start + duration fitted to the whole move: use these numbers in the rebuild. The visible duration is shorter because ease-out tails are invisible.",
          "- A fit with rmse < 0.03 is a reliable curve; > 0.08 means the move is composed of several parts — split it in the drill.",
          "- Overshoot on a camera channel is rare in good references; on objects 3–8 % is typical for UI landings.",
          "- Exit velocity high and entry velocity similar = cut on motion (good seam). Large mismatch = hard seam, check if intended.",
          "- `transitions_draft/` are library-schema drafts: fix family/phases after the drill, then move them into the library."]
    (out / "breakdown.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
