#!/usr/bin/env python3
"""Original vs rebuild: which transitions do not match yet, and by how much.

  python3 ref_compare.py <original> <rebuild> <out_dir> [--roi auto|none|x,y,w,h] [--top 8] [--force]

<original> and <rebuild> are each a video or a folder that already holds a ref_analyze analysis.
Videos are analysed first (into <out_dir>/original and <out_dir>/rebuild); the rebuild is measured in the
SAME region as the original, so a comp shown inside a filmed monitor is compared like for like.

The two videos are aligned in time (cross-correlation of motion energy), then compared in windows around
every transition and every larger camera move of the original. Per window and channel (x, y, zoom, rotation):
  amount          how far it moves (ratio rebuild / original)
  t50             when half of the move is done (frames, + = rebuild late)
  dur             10-90 % duration ratio (< 1 = rebuild too fast)
  overshoot       spring past the target, percentage points
  shape           RMS distance of the normalised progress curves (% of the move)
plus motion blur (sharpness dip), and the cut frame. Writes:
  compare.md      windows ranked worst first, with a plain-language fix per finding (read this)
  compare.json    all numbers
  pairs/pair_NN.jpg   every frame of the worst windows, original row above rebuild row
Requires what ref_analyze.py requires.
"""
import argparse, json, math, os, pathlib, subprocess, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ref_analyze as RA  # noqa: E402

CH = {"x": ("dx", 20.0, "px"), "y": ("dy", 20.0, "px"), "zoom": ("scale", 0.03, "log"), "rot": ("rot", 1.0, "deg")}
TOL = {"t50_f": 2, "dur_lo": 0.8, "dur_hi": 1.25, "amt_lo": 0.8, "amt_hi": 1.25, "os_pp": 3.0, "shape_pct": 12.0, "blur": 0.2, "cut_f": 1}


def analyse(path, out, roi, force):
    p = pathlib.Path(path)
    if p.is_dir():
        if not (p / "analysis.json").exists(): sys.exit(f"error: {p} holds no analysis.json")
        return p
    if not p.is_file(): sys.exit(f"error: not found: {p}")
    if (out / "analysis.json").exists() and not force: return out
    cmd = [sys.executable, str(HERE / "ref_analyze.py"), str(p), str(out), "--force", "--roi", roi]
    print("  " + " ".join(cmd[1:3]) + f" --roi {roi}", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(f"error: ref_analyze failed on {p}:\n{r.stderr[-2000:]}")
    return out


def series(a):
    s = a["series"]; fps = a["meta"]["fps"]
    t = np.arange(len(s["energy"])) / fps
    v = {"x": np.array(s["dx"], float), "y": np.array(s["dy"], float), "zoom": np.log(np.clip(np.array(s["scale"], float), 1e-3, None)),
         "rot": np.array(s["rot"], float), "energy": np.array(s["energy"], float), "sharp": np.array(s["sharp"], float)}
    return t, v, fps


def resample(t_src, x, t_dst, fps_src, fps_dst, rate=False):
    """Velocity series are per frame: convert to per second before interpolating, back after."""
    y = np.interp(t_dst, t_src, x * (fps_src if rate else 1.0), left=0.0, right=0.0)
    return y / (fps_dst if rate else 1.0)


def align(to, vo, tr, vr, fo, fr, max_s=2.0):
    g = 1.0 / 100
    T = np.arange(0, max(to[-1], tr[-1]) + g, g)
    eo = resample(to, vo["energy"], T, fo, 100, rate=True); er = resample(tr, vr["energy"], T, fr, 100, rate=True)
    so = resample(to, vo["sharp"], T, fo, 100); sr = resample(tr, vr["sharp"], T, fr, 100)
    def z(x): x = x - x.mean(); return x / (x.std() + 1e-9)
    a = np.concatenate([z(eo), 0.5 * z(so)]); b = np.concatenate([z(er), 0.5 * z(sr)])
    best, best_k = -1e9, 0
    L = len(T); m = int(max_s / g)
    for k in range(-m, m + 1):
        if k >= 0: c = float(np.dot(a[:L - k], b[k:L]) + np.dot(a[L:2 * L - k], b[L + k:]))
        else: c = float(np.dot(a[-k:L], b[:L + k]) + np.dot(a[L - k:], b[L:2 * L + k]))
        if c > best: best, best_k = c, k
    return best_k * g   # rebuild time = original time + offset


def refine_offset(to, vo, tr, vr, fo, fr, coarse, wins, max_s=0.3):
    """Median of per-window offsets: one deliberately (or wrongly) shifted move must not drag the alignment
    for every other window. Searches +-max_s around the coarse offset in 1/100 s steps."""
    g = 0.01
    T = np.arange(0, max(to[-1], tr[-1]) + g, g)
    eo = resample(to, vo["energy"], T, fo, 100, rate=True); er = resample(tr, vr["energy"], T, fr, 100, rate=True)
    so = resample(to, vo["sharp"], T, fo, 100); sr = resample(tr, vr["sharp"], T, fr, 100)
    def z(x): return (x - x.mean()) / (x.std() + 1e-9)
    eo, er, so, sr = z(eo), z(er), z(so), z(sr)
    loc = []
    for lo, hi, _, _k in wins:
        i0, i1 = int(lo / g), min(int(hi / g), len(T))
        if i1 - i0 < 10: continue
        best, bk = -1e9, None
        for k in range(int((coarse - max_s) / g), int((coarse + max_s) / g) + 1):
            j0, j1 = i0 + k, i1 + k
            if j0 < 0 or j1 > len(T): continue
            c = float(np.dot(eo[i0:i1], er[j0:j1]) + 0.5 * np.dot(so[i0:i1], sr[j0:j1]))
            if c > best: best, bk = c, k
        if bk is not None: loc.append(bk * g)
    if not loc: return coarse, []
    med = float(np.median(loc))
    # snap to whole frames of the original: a rebuild cut to the same audio is offset by 0 or whole frames
    return round(med * fo) / fo, loc


def windows(a, fps):
    """Two kinds, never merged: 'transition' windows around cuts/flashes/blur dips (judged on the picture,
    the cut frame and blur) and 'move' windows for larger camera moves, clipped to their shot (judged on
    the camera channels; a camera path summed across a cut means nothing)."""
    out = []
    tr = sorted(t["t"] for t in a["transitions"])
    names = {t["t"]: f"transition #{t['k']} ({t['family_guess']})" for t in a["transitions"]}
    for t in tr:
        if out and t - 0.2 <= out[-1][1] + 0.1:
            out[-1][1] = t + 0.3; out[-1][2].append(names[t])
        else: out.append([max(0.0, t - 0.2), t + 0.3, [names[t]], "transition"])
    shots = [(s_["start_s"], s_["start_s"] + s_["dur_s"]) for s_ in a["shots"]] or [(0.0, 1e9)]
    mv = []
    for sg in a["motion_segments"]:
        lim = {"x": 30, "y": 30, "scale": 0.05, "rot": 2.0}[sg["channel"]]
        amt = abs(math.log(sg["amount"])) if sg["channel"] == "scale" else abs(sg["amount"])
        if amt < lim: continue
        s0, s1 = next(((x, y) for x, y in shots if x <= sg["start_s"] + 1e-6 < y), shots[-1])
        lo = max(sg["start_s"] - 0.12, s0 + 2 / fps); hi = min(sg["start_s"] + min(sg["dur_s"], 1.6) + 0.25, s1 - 1 / fps)
        if hi - lo < 0.2: continue
        ch = "zoom" if sg["channel"] == "scale" else sg["channel"]
        mv.append([lo, hi, [f"{ch} move"], "move", (s0, s1)])
    mv.sort()
    merged = []
    for m in mv:
        if merged and m[4] == merged[-1][4] and m[0] <= merged[-1][1] and m[1] - merged[-1][0] <= 2.2:
            merged[-1][1] = max(merged[-1][1], m[1]); merged[-1][2] += m[2]
        else: merged.append(m)
    out += [m[:4] for m in merged]
    out.sort(key=lambda w: w[0])
    return [(lo, hi, sorted(set(w)), k) for lo, hi, w, k in out]


def progress(v):
    pos = np.concatenate([[0.0], np.cumsum(v)])
    return pos


def crossing(pos, frac, amt):
    """First index (fractional) where |pos| reaches frac*|amt| in the move's direction."""
    if abs(amt) < 1e-9: return None
    q = pos * np.sign(amt) / abs(amt)
    idx = np.where(q >= frac)[0]
    if not len(idx): return None
    i = int(idx[0])
    if i == 0: return 0.0
    return i - 1 + (frac - q[i - 1]) / max(q[i] - q[i - 1], 1e-9)


def visual_progress(a, lo, hi, off=0.0, w=96):
    """How far each frame is from the window's first frame toward its last (0..1), measured on pixels.
    Works where a camera fit cannot: wipes, floods, morphs, dissolves."""
    ims = frames_of(a, lo + off, hi + off, w)
    if len(ims) < 4: return None
    g = [np.asarray(im.convert("L"), np.float32) for im in ims]
    A, B = g[0], g[-1]
    dab = float(np.mean(np.abs(A - B)))
    if dab < 2.0: return None   # nothing changes visibly
    p = []
    for x in g:
        da, db = float(np.mean(np.abs(x - A))), float(np.mean(np.abs(x - B)))
        p.append(da / (da + db + 1e-9))
    return np.array(p), g


def channel_metrics(vo, vr, thr):
    po, pr = progress(vo), progress(vr)
    ao = po[-1] if abs(po[-1]) > abs(po).max() * 0.5 else po[np.argmax(np.abs(po))]
    ar = pr[-1] if abs(pr[-1]) > abs(pr).max() * 0.5 else pr[np.argmax(np.abs(pr))]
    so, sr = abs(ao) >= thr, abs(ar) >= thr
    if not so and not sr: return None
    m = {"amount_orig": round(float(ao), 3), "amount_rebuild": round(float(ar), 3)}
    if so and not sr or (so and abs(ar) < 0.3 * abs(ao)): m["issue"] = "missing"; return m
    if sr and not so: m["issue"] = "extra"; return m
    if np.sign(ao) != np.sign(ar): m["issue"] = "reversed"; return m
    m["amount_ratio"] = round(float(ar / ao), 2)
    c = {f: (crossing(po, f, ao), crossing(pr, f, ar)) for f in (0.1, 0.5, 0.9)}
    if all(x is not None for x in c[0.5]): m["t50_f"] = round(c[0.5][1] - c[0.5][0], 1)
    if all(x is not None for pair in (c[0.1], c[0.9]) for x in pair):
        do, dr = c[0.9][0] - c[0.1][0], c[0.9][1] - c[0.1][1]
        if do > 0.5: m["dur_ratio"] = round(float(dr / do), 2); m["dur_orig_f"] = round(float(do), 1)
    oso = max(0.0, float((po * np.sign(ao)).max() / abs(ao) - 1)) * 100
    osr = max(0.0, float((pr * np.sign(ar)).max() / abs(ar) - 1)) * 100
    m["overshoot_orig_pct"], m["overshoot_rebuild_pct"] = round(oso, 1), round(osr, 1)
    m["shape_pct"] = round(float(np.sqrt(np.mean((po / ao - pr / ar) ** 2))) * 100, 1)
    return m


def judge(m):
    """Plain findings + a severity number for one channel."""
    out, sev = [], 0.0
    if m.get("issue") == "missing": return ["move is missing in the rebuild"], 6.0
    if m.get("issue") == "extra": return ["rebuild moves here, original does not"], 4.0
    if m.get("issue") == "reversed": return ["rebuild moves the other way"], 6.0
    if abs(m.get("t50_f") or 0) > 12 or not 0.25 <= (m.get("dur_ratio") or 1) <= 4:
        return [f"a different move than the original (half-way {m.get('t50_f')} f, duration x{m.get('dur_ratio')}): compare the frames by eye"], 4.0
    t = m.get("t50_f")
    if t is not None and abs(t) >= TOL["t50_f"]:
        out.append(f"{abs(t):.0f} frames {'late' if t > 0 else 'early'}"); sev += min(4, abs(t) / 2)
    d = m.get("dur_ratio")
    if d is not None and not TOL["dur_lo"] <= d <= TOL["dur_hi"]:
        out.append(f"{'too fast' if d < 1 else 'too slow'} (duration x{d:.2f})"); sev += min(4, abs(math.log(d)) * 5)
    r = m.get("amount_ratio")
    if r is not None and not TOL["amt_lo"] <= r <= TOL["amt_hi"]:
        out.append(f"moves {'too little' if r < 1 else 'too far'} (x{r:.2f})"); sev += min(3, abs(math.log(r)) * 4)
    dos = m.get("overshoot_rebuild_pct", 0) - m.get("overshoot_orig_pct", 0)
    if abs(dos) >= TOL["os_pp"]:
        out.append(f"overshoot {m['overshoot_rebuild_pct']:.0f} % vs {m['overshoot_orig_pct']:.0f} %"); sev += min(3, abs(dos) / 4)
    if m.get("shape_pct", 0) >= TOL["shape_pct"] and not out:
        out.append(f"curve shape differs ({m['shape_pct']:.0f} %)"); sev += min(3, m["shape_pct"] / 10)
    return out, sev


def fix_hint(ch, m):
    if m.get("issue") == "missing": return f"add the {ch} move (orig {m['amount_orig']})"
    if m.get("issue") == "extra": return f"remove the {ch} move or keep it under the threshold"
    if m.get("issue") == "reversed": return f"flip the {ch} direction"
    if abs(m.get("t50_f") or 0) > 12 or not 0.25 <= (m.get("dur_ratio") or 1) <= 4: return f"rebuild the {ch} move from the original's frames"
    h = []
    if m.get("t50_f") is not None and abs(m["t50_f"]) >= TOL["t50_f"]: h.append(f"shift start {-m['t50_f']:+.0f} f")
    if m.get("dur_ratio") and not TOL["dur_lo"] <= m["dur_ratio"] <= TOL["dur_hi"]:
        h.append(f"duration x{1 / m['dur_ratio']:.2f} (orig 10-90 % = {m.get('dur_orig_f', 0):.0f} f)")
    if m.get("amount_ratio") and not TOL["amt_lo"] <= m["amount_ratio"] <= TOL["amt_hi"]: h.append(f"amount x{1 / m['amount_ratio']:.2f}")
    dos = m.get("overshoot_rebuild_pct", 0) - m.get("overshoot_orig_pct", 0)
    if abs(dos) >= TOL["os_pp"]:
        h.append(f"overshoot to {m['overshoot_orig_pct']:.0f} %" + (" (settle curve)" if m["overshoot_orig_pct"] >= 2 else " (no spring)"))
    if m.get("shape_pct", 0) >= TOL["shape_pct"] and not h: h.append("refit the curve from the original's drill")
    return "; ".join(h)


def compare(ao, ar, out, top):
    to, vo, fo = series(ao); tr, vr, fr = series(ar)
    coarse = align(to, vo, tr, vr, fo, fr)
    off, loc = refine_offset(to, vo, tr, vr, fo, fr, coarse, windows(ao, fo))
    res = {"offset_s": round(off, 3), "offset_coarse_s": round(coarse, 3), "offset_per_window_s": [round(x, 3) for x in loc], "fps_orig": fo, "fps_rebuild": fr, "windows": []}
    sh_o_med, sh_r_med = float(np.median(vo["sharp"])) + 1e-9, float(np.median(vr["sharp"])) + 1e-9
    cuts_r = np.array(ar["cuts_s"]) - off
    for lo, hi, why, kind in windows(ao, fo):
        io = np.arange(int(round(lo * fo)), min(len(to), int(round(hi * fo)) + 1))
        if len(io) < 3: continue
        tt = io / fo
        w = {"start_s": round(lo, 3), "end_s": round(hi, 3), "kind": kind, "why": why, "channels": {}, "findings": [], "fixes": [], "severity": 0.0}
        rc_in = [c for c in cuts_r if lo + 1 / fo < c < hi - 1 / fo]
        for ch, (_, thr, unit) in (CH.items() if kind == "move" and not rc_in else []):
            vro = resample(tr, vr[ch], tt + off, fr, fo, rate=True)
            m = channel_metrics(vo[ch][io], vro, thr)
            if m is None: continue
            f, sev = judge(m)
            m["unit"] = unit; w["channels"][ch] = m
            if f: w["findings"] += [f"{ch}: " + x for x in f]; w["fixes"].append(f"{ch}: {fix_hint(ch, m)}"); w["severity"] += sev
        # rigid camera fit only where most tracked features agree; otherwise the content itself changes
        inl_o = float(np.median(np.array(ao["series"].get("inl", [1.0] * len(to)))[io]))
        inl_r = float(np.median(resample(tr, np.array(ar["series"].get("inl", [1.0] * len(tr))), tt + off, fr, fo)))
        if min(inl_o, inl_r) < 0.6:
            for ch in list(w["channels"]):
                w["findings"] = [f for f in w["findings"] if not f.startswith(ch + ":")]; w["fixes"] = [f for f in w["fixes"] if not f.startswith(ch + ":")]
            w["channels"] = {}; w["severity"] = 0.0
            w["camera"] = f"not a rigid camera move here (feature agreement {inl_o:.2f}/{inl_r:.2f}); judged on pixels"
        vp = None
        if kind == "transition" and ao.get("source") and ar.get("source") and os.path.isfile(ao["source"]) and os.path.isfile(ar["source"]):
            po_ = visual_progress(ao, lo, hi); pr_ = visual_progress(ar, lo, hi, off)
            if po_ is not None and pr_ is not None:
                a_, ga = po_; b_, gb = pr_
                b_ = np.interp(np.arange(len(a_)) / fo, np.arange(len(b_)) / ar["meta"]["fps"], b_)
                def cr(p, f):
                    i = np.where(p >= f)[0]
                    if not len(i): return None
                    i = int(i[0]); return float(i) if i == 0 else i - 1 + (f - p[i - 1]) / max(p[i] - p[i - 1], 1e-9)
                c = {f: (cr(a_, f), cr(b_, f)) for f in (0.1, 0.5, 0.9)}
                vp = {"orig": [round(float(x), 3) for x in a_], "rebuild": [round(float(x), 3) for x in b_]}
                if None not in c[0.5]:
                    vp["t50_f"] = round(c[0.5][1] - c[0.5][0], 1)
                    if abs(vp["t50_f"]) >= TOL["t50_f"]:
                        w["findings"].append(f"picture: change is {abs(vp['t50_f']):.0f} frames {'late' if vp['t50_f'] > 0 else 'early'} (half-way point)")
                        w["fixes"].append(f"picture: shift {-vp['t50_f']:+.0f} f"); w["severity"] += min(4, abs(vp["t50_f"]) / 2)
                if None not in c[0.1] and None not in c[0.9]:
                    do, dr = c[0.9][0] - c[0.1][0], c[0.9][1] - c[0.1][1]
                    vp["dur_orig_f"], vp["dur_rebuild_f"] = round(do, 1), round(dr, 1)
                    if do >= 1.5 and not TOL["dur_lo"] <= dr / do <= TOL["dur_hi"]:
                        w["findings"].append(f"picture: change {'too fast' if dr < do else 'too slow'} ({dr:.0f} vs {do:.0f} frames for 10-90 %)")
                        w["fixes"].append(f"picture: 10-90 % over {do:.0f} f instead of {dr:.0f} f"); w["severity"] += min(4, abs(math.log(max(dr, .5) / do)) * 5)
                    elif do < 1.5 <= dr:
                        w["findings"].append(f"picture: original changes in one frame (hard), rebuild over {dr:.0f} frames")
                        w["fixes"].append("picture: make the change hard (cut / 1-frame switch)"); w["severity"] += 2.5
                vp["shape_pct"] = round(float(np.sqrt(np.mean((a_ - b_) ** 2))) * 100, 1)
                n = min(len(ga), len(gb)); m = [float(np.mean(np.abs(ga[i] - gb[min(len(gb) - 1, int(round(i * ar["meta"]["fps"] / fo)))]))) for i in range(n)]
                vp["max_mismatch"] = round(max(m) / 255 * 100, 1); vp["max_mismatch_at_s"] = round(lo + int(np.argmax(m)) / fo, 3)
        w["visual"] = vp
        # motion blur
        so_ = vo["sharp"][io] / sh_o_med; sr_ = resample(tr, vr["sharp"], tt + off, fr, fo) / sh_r_med
        bo, br = float(so_.min()), float(sr_.min())
        w["blur"] = {"min_sharp_orig": round(bo, 2), "min_sharp_rebuild": round(br, 2)}
        if abs(bo - br) >= TOL["blur"] and min(bo, br) < 0.8:
            w["findings"].append("motion blur " + ("missing/too weak" if br > bo else "too strong") + f" (sharpness {br:.2f} vs {bo:.2f})")
            w["fixes"].append(f"blur: peak blur {'up' if br > bo else 'down'} to match (orig dip {bo:.2f} of median)")
            w["severity"] += min(3, abs(bo - br) * 6)
        # cuts
        oc = [c for c in ao["cuts_s"] if lo <= c <= hi]
        rc = [c for c in cuts_r if lo - 0.2 <= c <= hi + 0.2]
        for c in oc:
            near = min(rc, key=lambda x: abs(x - c)) if rc else None
            if near is None:
                if vp is None: w["findings"].append(f"hard change at {c:.2f}s is soft in the rebuild"); w["severity"] += 3
            else:
                df = round((near - c) * fo)
                if abs(df) >= TOL["cut_f"]: w["findings"].append(f"cut {abs(df)} frame(s) {'late' if df > 0 else 'early'}"); w["fixes"].append(f"cut: move {-df:+d} f"); w["severity"] += min(3, abs(df))
        for c in rc:
            if not any(abs(c - x) < 0.15 for x in oc) and lo <= c <= hi:
                w["findings"].append(f"extra cut at {c:.2f}s (original has none here)"); w["severity"] += 2.5
        w["severity"] = round(w["severity"], 2)
        res["windows"].append(w)
    rk = sorted(res["windows"], key=lambda w: -w["severity"])
    res["summary"] = {"windows": len(rk), "off": sum(1 for w in rk if w["findings"]), "ok": sum(1 for w in rk if not w["findings"])}
    # pair sheets of the worst windows
    (out / "pairs").mkdir(parents=True, exist_ok=True)
    for k, w in enumerate([w for w in rk if w["findings"]][:top], 1):
        w["pair"] = f"pairs/pair_{k:02d}.jpg"
        pair_sheet(ao, ar, w["start_s"], w["end_s"], off, out / w["pair"], k, w)
    (out / "compare.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    write_md(out, ao, ar, res, rk)
    return res


def frames_of(a, t0, t1, width):
    roi = a["meta"].get("roi")
    RA.VF_PRE = f"crop={roi[2]}:{roi[3]}:{roi[0]}:{roi[1]}," if roi else ""
    try: return RA.all_frames_between(a["source"], t0, t1, width)
    finally: RA.VF_PRE = ""


def pair_sheet(ao, ar, lo, hi, off, path, k, w):
    from PIL import Image
    if not ao.get("source") or not ar.get("source") or not os.path.isfile(ao["source"]) or not os.path.isfile(ar["source"]): return
    fo = ao["meta"]["fps"]
    a_ims = frames_of(ao, lo, hi, 150)
    b_ims = frames_of(ar, lo + off, hi + off, 150)
    n = min(len(a_ims), 24)
    step = max(1, math.ceil(len(a_ims) / 24))
    idx = list(range(0, len(a_ims), step))[:24]
    cols = []
    for i in idx:
        t = lo + i / fo
        j = min(len(b_ims) - 1, int(round(i * ar["meta"]["fps"] / fo))) if b_ims else None
        A = RA.label(a_ims[i], f"O {t:.2f}")
        B = RA.label(b_ims[j], f"R {t:.2f}") if j is not None else Image.new("RGB", A.size)
        if B.size != A.size: B = B.resize(A.size)
        col = Image.new("RGB", (A.width, A.height * 2 + 2), (255, 0, 80)); col.paste(A, (0, 0)); col.paste(B, (0, A.height + 2)); cols.append(col)
    if not cols: return
    per = 12
    rows = [cols[i:i + per] for i in range(0, len(cols), per)]
    W = per * (cols[0].width + 2); H = len(rows) * (cols[0].height + 6)
    sheet = Image.new("RGB", (W, H), (20, 20, 20))
    for r, row in enumerate(rows):
        for c, im in enumerate(row): sheet.paste(im, (c * (im.width + 2), r * (im.height + 6)))
    sheet.save(path, quality=88)


def write_md(out, ao, ar, res, rk):
    s = res["summary"]
    L = ["# Original vs rebuild", "",
         f"- original: `{ao.get('source', '?')}` ({res['fps_orig']:g} fps)",
         f"- rebuild: `{ar.get('source', '?')}` ({res['fps_rebuild']:g} fps)",
         f"- time offset: rebuild = original {res['offset_s']:+.2f} s" + ("  (check: should be ~0 for a rebuild cut to the same audio)" if abs(res["offset_s"]) > 0.1 else ""),
         f"- measured region: {ao['meta'].get('roi') or 'full frame'}",
         f"- **{s['off']} of {s['windows']} windows do not match**, {s['ok']} match within tolerance", "",
         "Tolerances: half-way point ±2 frames, duration and amount ±20-25 %, overshoot ±3 percentage points, curve shape 12 %, blur 0.2, cut ±1 frame.",
         "Frame numbers are at the original's frame rate. `+` = rebuild later/more.", "",
         "## Worst first", ""]
    for w in rk:
        if not w["findings"]: continue
        L.append(f"### {w['start_s']:.2f}–{w['end_s']:.2f} s · severity {w['severity']:.1f} · {', '.join(w['why'])}")
        for f in w["findings"]: L.append(f"- {f}")
        if w["fixes"]: L.append(f"- **fix:** " + " · ".join(w["fixes"]))
        if w.get("pair"): L.append(f"- frames: `{w['pair']}` (top = original, bottom = rebuild)")
        L.append("")
    ok = [w for w in res["windows"] if not w["findings"]]
    if ok:
        L += ["## Matching", "", ", ".join(f"{w['start_s']:.2f}–{w['end_s']:.2f} s" for w in ok), ""]
    L += ["## Next", "", "Fix the worst window first, re-render, run this again; repeat until the list is empty or only",
          "findings you chose on purpose remain. Save every confirmed fix as a transition (library) and every",
          "rejected version as a negative example, so the next rebuild starts right."]
    (out / "compare.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Compare a rebuild against its original, transition by transition.")
    ap.add_argument("original"); ap.add_argument("rebuild"); ap.add_argument("out")
    ap.add_argument("--roi", default="auto", help="region for the original (the rebuild uses the same): auto | none | x,y,w,h")
    ap.add_argument("--top", type=int, default=8, help="frame sheets for the N worst windows")
    ap.add_argument("--force", action="store_true", help="re-analyse videos even if an analysis exists in out/")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    print("[1/3] analysing original ...", flush=True)
    po = analyse(a.original, out / "original", a.roi, a.force)
    ao = json.loads((po / "analysis.json").read_text())
    roi = ao["meta"].get("roi")
    rr = ",".join(map(str, roi)) if roi else "none"
    print("[2/3] analysing rebuild (same region) ...", flush=True)
    pr = analyse(a.rebuild, out / "rebuild", rr, a.force)
    ar = json.loads((pr / "analysis.json").read_text())
    fs_o = ao["meta"].get("frame_size", [ao["meta"]["width"], ao["meta"]["height"]])
    fs_r = ar["meta"].get("frame_size", [ar["meta"]["width"], ar["meta"]["height"]])
    if fs_o != fs_r: print(f"  note: frame sizes differ ({fs_o} vs {fs_r}); px are compared at 1080-wide scale", flush=True)
    if (ao["meta"].get("roi") or None) != (ar["meta"].get("roi") or None):
        print("  note: original and rebuild were measured in different regions; re-run on the videos for a like-for-like check", flush=True)
    print("[3/3] comparing ...", flush=True)
    res = compare(ao, ar, out, a.top)
    print(f"done: {res['summary']['off']} of {res['summary']['windows']} windows off, offset {res['offset_s']:+.2f} s -> {out / 'compare.md'}")


if __name__ == "__main__":
    main()
