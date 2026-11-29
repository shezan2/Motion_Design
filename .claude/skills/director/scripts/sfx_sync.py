#!/usr/bin/env python3
"""Measure whether every SFX really lands on its picture event IN THE RENDER (not in the plan).

  python3 sfx_sync.py check <render.mp4|wav> <cues.json> [--fps 30] [--sfx-stem sfx.wav | --minus render_without_sfx.mp4]
                     [--words words.json [--vo-stem vo.wav]] [--engine remotion] [--tol-frames 1 --warn-frames 2] [--out report.json]
  python3 sfx_sync.py calibrate <sync_clip.mp4> [--engine remotion]    # flash (picture) vs beep (sound) in ONE file

cues.json: {"fps": 30, "latency_frames": 0, "cues": [{"id": "c1", "t_s": 1.25 | "frame": 37, "kind": "whoosh",
            "anchor": "onset" | "peak", "file": "sfx/whoosh.wav", "end_s": 1.6}]}
  t_s/frame = the picture event; anchor = which part of the sound must sit on it (onset = transient, peak = loudest point,
  e.g. the middle of a whoosh or the end of a riser). Schema: <library>/schema/sfx_cues.schema.json.

How: if the cue names its file, that file is slid over the render around the event (normalised cross-correlation,
"template"): finds the hit under voice and music and is gain-independent; otherwise (or if the match is < 0.3) the
nearest spectral-flux onset (same sample-accurate rule as ref_analyze.py) or the envelope peak is used ("onset").
Where the sound is measured (best first): --sfx-stem (mix.py writes one) > --minus (render minus a render without SFX;
the trick that isolates SFX under a voice) > the render's own mix (VO and music can mask; marked as such).
Each cue: measured time, offset in ms and frames, PASS (<= tol) / WARN (<= warn) / FAIL / NOT-MEASURABLE.
Also: SFX per second (cue table and measured), min gap per class, layers on one event, same file repeated, sounds that ring
past their end_s, and - with --words - SFX louder than the voice within +-100 ms of a word.
A consistent offset across cues is reported as engine latency with the fix (Remotion: <Audio> in a <Sequence> sounds ~2 frames late).
Exit 1 if any cue FAILs.
"""
import argparse, json, math, subprocess, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundlib as sl

SR = 48000
ENGINE_NOTES = {
    "remotion": "Remotion plays an <Audio> inside a <Sequence> about 2 frames after its `from`. Fix: render the sound as ONE "
                "mixed WAV (mix.py) and mux it with ffmpeg, or move every cue earlier by the measured frames and keep "
                "`latency_frames` in the cue file so the shift is data, not memory.",
    "hyperframes": "Measure once with `calibrate` on the sync clip; store the result as latency_frames in the cue file.",
    "ffmpeg": "adelay/amix placement is sample-accurate; a consistent offset here usually means the SFX file has lead-in "
              "silence that was not subtracted (catalogue onset_s) or the video was trimmed with a keyframe-snapped -ss.",
}


def load_cues(path, fps_override):
    try: d = json.loads(Path(path).read_text())
    except FileNotFoundError: raise sl.UserError(f"{path} not found")
    except ValueError as e: raise sl.UserError(f"{path} is not valid JSON ({e})")
    fps = fps_override or d.get("fps")
    if not fps or fps <= 0: raise sl.UserError("no fps: put \"fps\" in the cue file or pass --fps")
    cues = d.get("cues")
    if not isinstance(cues, list) or not cues: raise sl.UserError("cue file has no \"cues\" list")
    out = []
    for i, c in enumerate(cues):
        cid = c.get("id") or f"cue{i + 1}"
        if "t_s" in c: t = float(c["t_s"])
        elif "frame" in c: t = float(c["frame"]) / fps
        else: raise sl.UserError(f"cue {cid}: needs t_s or frame")
        anchor = c.get("anchor", "onset")
        if anchor not in ("onset", "peak"): raise sl.UserError(f"cue {cid}: anchor must be onset or peak")
        out.append({**c, "id": cid, "t": t, "anchor": anchor})
    out.sort(key=lambda c: c["t"])
    return d, fps, out


def measure_cue(sig, env10, cue, fps, onset_list, sr=SR):
    t = cue["t"]
    if cue["anchor"] == "onset":
        W = max(0.12, 4 / fps)
        cand = [(o, s) for o, s in onset_list if abs(o - t) <= W]
        if not cand: return None, "no transient within %.0f ms" % (W * 1000)
        # nearest of the stronger half (a weak onset of a tail must not win over the real hit)
        smax = max(s for _, s in cand)
        o = min((x for x in cand if x[1] >= 0.5 * smax), key=lambda x: abs(x[0] - t))[0]
        return o, None
    W = 0.25
    a, b = max(0, int((t - W) * sr)), min(len(env10), int((t + W) * sr))
    if b - a < 10 or env10[a:b].max() < 1e-5: return None, "no sound within 250 ms"
    return (a + int(np.argmax(env10[a:b]))) / sr, None


def measure_by_template(sig, t, tmpl, off, W=0.3, sr=SR):
    """Matched filter: slide the cue's own SFX file over the render around the event (normalised cross-correlation).
    Finds the sound under voice and music, independent of gain. Returns (measured anchor time, ncc) or (None, ncc)."""
    from scipy.signal import correlate
    L = len(tmpl)
    a = int(round((t - off - W) * sr)); b = int(round((t - off + W) * sr)) + L
    a0, b0 = max(0, a), min(len(sig), b)
    seg = sig[a0:b0]
    if len(seg) <= L: return None, 0.0
    c = correlate(seg, tmpl, mode="valid", method="fft")
    e = np.concatenate([[0.0], np.cumsum(seg.astype(np.float64) ** 2)])
    tn = float(np.linalg.norm(tmpl)) + 1e-12
    local = np.sqrt(np.maximum(e[L:] - e[:-L], 1e-4 * tn * tn))[: len(c)]   # floor: near-silent windows cannot score
    ncc = c / (local * tn)
    ncc[ncc > 1.01] = 0.0                                                     # numerically impossible -> rounding junk
    k = int(np.argmax(ncc))
    # prominence: best match vs. matches more than 10 ms away (a periodic background gives a flat ncc)
    far = np.abs(np.arange(len(ncc)) - k) > int(0.01 * sr)
    prom = float(ncc[k] / (np.percentile(np.abs(ncc[far]), 95) + 1e-9)) if far.any() else 1.0
    return (a0 + k) / sr + off, float(ncc[k]), prom


def rms_db(x):
    return sl.db(math.sqrt(float(np.mean(x ** 2)))) if len(x) else -120.0


def density(cues, fps, measured_onsets, dur):
    ts = [c["t"] for c in cues]
    per_s = len(ts) / max(dur, 1e-6)
    mx = max((sum(1 for u in ts if t <= u < t + 1) for t in ts), default=0)
    layers = sum(1 for a, b in zip(ts, ts[1:]) if (b - a) * fps < 1)
    gaps = {}
    for k in sorted({c.get("kind", "?") for c in cues}):
        kt = [c["t"] for c in cues if c.get("kind", "?") == k]
        if len(kt) > 1: gaps[k] = round(min(np.diff(kt)) * fps, 1)
    files = [c.get("file") for c in cues if c.get("file")]
    run, best = 1, 1
    for a, b in zip(files, files[1:]):
        run = run + 1 if a == b else 1; best = max(best, run)
    return {"cues_per_s": round(per_s, 2), "max_cues_in_1s": mx, "measured_onsets_per_s": round(len(measured_onsets) / max(dur, 1e-6), 2),
            "layers_on_same_event": layers, "min_gap_same_kind_frames": gaps, "distinct_files": len(set(files)),
            "same_file_max_consecutive": best if files else 0,
            "flags": [f for f in [per_s > 3 and "more than 3 SFX per second on average (negative: sfx-zu-dicht-slop; aim ~2/s)",
                                  mx > 4 and f"{mx} SFX inside one second somewhere",
                                  layers and f"{layers} events carry more than one sound (one sound per event)",
                                  best > 3 and f"the same file plays {best}x in a row (rotate variants; negative: sfx-monoton-falsche-klassen)",
                                  files and len(set(files)) < 5 and len(cues) >= 10 and "fewer than 5 distinct files for 10+ cues"] if f]}


def load_words(path):
    try: d = json.loads(Path(path).read_text())
    except (FileNotFoundError, ValueError) as e: raise sl.UserError(f"cannot read words {path}: {e}")
    ws = d.get("words", d) if isinstance(d, dict) else d
    out = [(float(w["start"]), float(w["end"]), w.get("text", "")) for w in ws if w.get("type", "word") == "word" and "start" in w]
    if not out: raise sl.UserError(f"{path} has no words with start/end")
    return out


def cmd_check(a):
    sl.need_ffmpeg()
    if not Path(a.render).exists(): raise sl.UserError(f"{a.render} not found")
    meta, fps, cues = load_cues(a.cues, a.fps)
    cues = [c for c in cues if c.get("file") or c.get("sfx_id") or "silent" not in (c.get("why") or "").lower()]  # deliberately silent rows have no sound to find
    if a.out: sl.refuse_existing(a.out, a.force)
    if a.tol_frames <= 0 or a.warn_frames < a.tol_frames: raise sl.UserError("need 0 < --tol-frames <= --warn-frames")
    mix = sl.decode(a.render, SR)
    if a.sfx_stem:
        sig, source = sl.decode(a.sfx_stem, SR), "sfx-stem"
    elif a.minus:
        dry = sl.decode(a.minus, SR); n = min(len(dry), len(mix))
        sig, source = mix[:n] - dry[:n], "difference (render - render without SFX)"
        resid = rms_db(sig) - rms_db(mix[:n])
        if resid < -60: raise sl.UserError("render and --minus render are identical: no SFX to measure")
    else:
        sig, source = mix, "render mix (voice/music can hide or fake transients)"
    dur = len(sig) / SR
    ons = sl.onsets(sig, SR, sens=3.0, floor=0.05, min_gap_s=0.03, min_level_db=-55)
    env10 = sl.envelope(sig, SR, 10)
    frame = 1 / fps
    rows, prev_t = [], None
    sfx_root = Path(a.sfx_root) if a.sfx_root else Path(a.cues).resolve().parent
    tcache = {}
    for c in cues:
        m, why, method, ncc, prom = None, None, None, None, None
        f = c.get("file") and (sfx_root / c["file"] if not Path(c["file"]).is_absolute() else Path(c["file"]))
        if f and f.exists() and not a.no_template:
            if str(f) not in tcache:
                ty = sl.decode(f, SR); tcache[str(f)] = (ty, sl.hit_features(ty, SR))
            ty, tf = tcache[str(f)]
            if not tf.get("silent"):
                off = tf["onset_s"] if c["anchor"] == "onset" else tf["peak_s"]
                cut0 = max(0, int((tf["start_s"] - 0.005) * SR)); cut1 = min(len(ty), int((tf["end_s"] + 0.02) * SR))
                m, ncc, prom = measure_by_template(sig, c["t"], ty[cut0:cut1], off - cut0 / SR)   # leading silence carries no information
                method = "template"
                if not (ncc >= 0.3 or (ncc >= 0.1 and prom >= 2.0)): m, method = None, None
        if m is None:
            m, why = measure_cue(sig, env10, c, fps, ons); method = "onset" if m is not None else None
        r = {"id": c["id"], "kind": c.get("kind"), "anchor": c["anchor"], "event_s": round(c["t"], 4),
             "event_frame": round(c["t"] * fps, 2), "file": c.get("file")}
        burst = prev_t is not None and c["t"] - prev_t < 0.15
        prev_t = c["t"]
        if m is None:
            r.update(status="NOT-MEASURABLE", reason=why)
        else:
            off = m - c["t"]; offf = off / frame
            st = "PASS" if abs(offf) <= a.tol_frames + 0.01 else ("WARN" if abs(offf) <= a.warn_frames + 0.01 else "FAIL")
            r.update(measured_s=round(m, 4), offset_ms=round(off * 1000, 1), offset_frames=round(offf, 2), status=st, method=method)
            if ncc is not None and method == "template": r["match"] = round(ncc, 3); r["prominence"] = round(prom, 1)
            if burst: r["note"] = "follows another cue within 150 ms - the tail of the previous sound can bias this one"
        if c.get("end_s") is not None and m is not None:
            e0 = int((float(c["end_s"]) + 0.05) * SR); e1 = min(len(sig), e0 + int(0.3 * SR))
            pk = env10[max(0, int(m * SR) - 100): int(m * SR) + int(0.1 * SR)].max() if m is not None else 0
            if e1 > e0 and pk > 0:
                ring = sl.db(env10[e0:e1].max() / pk)
                r["after_end_db"] = round(ring, 1)
                if ring > -30: r["ring"] = f"still {ring:.0f} dB re hit 50-350 ms after end_s"
        rows.append(r)
    meas = [r for r in rows if "offset_frames" in r]
    lat = None
    if len(meas) >= 3:
        offs = np.array([r["offset_frames"] for r in meas if not r.get("note")] or [r["offset_frames"] for r in meas])
        med, spread = float(np.median(offs)), float(np.median(np.abs(offs - np.median(offs))))
        lat = {"median_offset_frames": round(med, 2), "median_offset_ms": round(med * frame * 1000, 1), "spread_frames": round(spread, 2),
               "systematic": abs(med) >= 0.5 and spread <= 0.5}
        if lat["systematic"]:
            lat["fix"] = (f"every sound is ~{med:+.1f} frames {'late' if med > 0 else 'early'}: shift all cues by {-med:+.1f} frames "
                          f"(record latency_frames={round(med)} in the cue file = the engine plays that many frames late; whoever places cues "
                          f"for this engine subtracts it) - a constant offset is latency, not taste")
            if a.engine == "remotion" and 1 <= med <= 3: lat["matches"] = "known Remotion <Audio>-in-<Sequence> latency (~2 frames)"
    rep = {"render": str(a.render), "cues": str(a.cues), "fps": fps, "measured_on": source, "tolerance_frames": a.tol_frames,
           "warn_frames": a.warn_frames, "latency_frames_in_cue_file": meta.get("latency_frames", 0),
           "summary": {s: sum(1 for r in rows if r["status"] == s) for s in ("PASS", "WARN", "FAIL", "NOT-MEASURABLE")},
           "latency": lat, "engine": a.engine, "engine_note": ENGINE_NOTES.get(a.engine), "cues_report": rows,
           "density": density(cues, fps, ons, dur)}
    if a.words:
        words = load_words(a.words)
        if a.vo_stem: vo, vsrc = sl.decode(a.vo_stem, SR), "vo-stem"
        elif source == "sfx-stem":
            n = min(len(mix), len(sig)); vo, vsrc = mix[:n] - sig[:n], "render - sfx stem (voice + music)"
        else: vo, vsrc = None, None
        mask = []
        if vo is None:
            rep["masking"] = {"status": "not measurable", "why": "needs --sfx-stem or --vo-stem to separate voice and SFX"}
        else:
            for r in meas:
                m = r["measured_s"]
                hit = [w for w in words if w[0] - 0.1 <= m <= w[1] + 0.1]
                if not hit: continue
                a0, a1 = int(max(0, m - 0.1) * SR), int((m + 0.1) * SR)
                s_db, v_db = rms_db(sig[a0:a1]), rms_db(vo[a0:a1])
                if s_db > v_db:
                    mask.append({"id": r["id"], "word": hit[0][2], "sfx_rms_db": round(s_db, 1), "voice_rms_db": round(v_db, 1),
                                 "over_by_db": round(s_db - v_db, 1)})
            rep["masking"] = {"status": "measured", "voice_from": vsrc, "sfx_louder_than_voice": mask}
    if a.out: sl.write_json(a.out, rep, force=a.force)
    if a.json: print(json.dumps(rep, ensure_ascii=False, indent=1))
    else:
        print(f"measured on: {source}  fps {fps}  tol ±{a.tol_frames} f (warn ±{a.warn_frames})")
        for r in rows:
            o = f"{r['offset_ms']:+7.1f} ms {r['offset_frames']:+5.2f} f" if "offset_ms" in r else f"{r.get('reason', ''):>22s}"
            print(f"  {r['status']:15s} {r['id']:10s} {str(r.get('kind')):8s} {r['anchor']:5s} @{r['event_s']:7.3f}s  {o}"
                  + (f"  [{r['ring']}]" if r.get("ring") else "") + (f"  ({r['note'][:40]}...)" if r.get("note") else ""))
        print("summary", rep["summary"])
        if lat: print("latency", {k: v for k, v in lat.items()})
        if lat and lat.get("systematic") and a.engine in ENGINE_NOTES: print("hint:", ENGINE_NOTES[a.engine])
        d = rep["density"]; print(f"density {d['cues_per_s']}/s (max {d['max_cues_in_1s']} in 1 s), measured onsets {d['measured_onsets_per_s']}/s",
                                   *(["\n  ! " + f for f in d["flags"]] or []))
        if "masking" in rep: print("masking", json.dumps(rep["masking"], ensure_ascii=False))
        if a.out: print("report ->", a.out)
    return 1 if rep["summary"]["FAIL"] else 0


def luma_per_frame(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate", "-of", "csv=p=0", src],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    try: n, d = r.stdout.strip().split("/"); fps = float(n) / float(d)
    except ValueError: raise sl.UserError(f"{src} has no video stream")
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", "scale=16:16,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    l = np.frombuffer(raw, np.uint8).reshape(-1, 256).mean(axis=1)
    return l, fps


def cmd_calibrate(a):
    sl.need_ffmpeg()
    if not Path(a.clip).exists(): raise sl.UserError(f"{a.clip} not found")
    l, fps = luma_per_frame(a.clip)
    d = np.diff(l, prepend=l[0])
    flashes = [i for i in range(1, len(l)) if d[i] > 60 and (i < 2 or d[i - 1] <= 60)]
    if not flashes: raise sl.UserError("no white flash found (need frames that jump by > 60 luma)")
    y = sl.decode(a.clip, SR)
    ons = [t for t, s in sl.onsets(y, SR, sens=3, floor=0.1)]
    pairs = []
    for f in flashes:
        t = f / fps
        near = [o for o in ons if abs(o - t) < 0.25]
        if near: pairs.append(min(near, key=lambda o: abs(o - t)) - t)
    if len(pairs) < 2: raise sl.UserError("fewer than 2 flash/beep pairs found")
    off = np.array(pairs) * fps
    res = {"clip": a.clip, "fps": round(fps, 3), "flashes": len(flashes), "pairs": len(pairs),
           "audio_minus_picture_frames": round(float(np.median(off)), 2), "spread_frames": round(float(off.max() - off.min()), 2),
           "audio_minus_picture_ms": round(float(np.median(pairs)) * 1000, 1), "engine": a.engine,
           "use": "put round(-audio_minus_picture_frames) as latency_frames into cue files rendered with this engine"}
    print(json.dumps(res, indent=1))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("render"); c.add_argument("cues")
    c.add_argument("--fps", type=float); c.add_argument("--sfx-stem"); c.add_argument("--minus"); c.add_argument("--words"); c.add_argument("--vo-stem")
    c.add_argument("--engine", choices=sorted(ENGINE_NOTES)); c.add_argument("--tol-frames", type=float, default=1.0)
    c.add_argument("--warn-frames", type=float, default=2.0); c.add_argument("--out"); c.add_argument("--force", action="store_true")
    c.add_argument("--json", action="store_true"); c.add_argument("--sfx-root", help="base for cue file paths (default: cue file folder)")
    c.add_argument("--no-template", action="store_true", help="only onset detection, no matched filter on the cue's own file")
    k = sub.add_parser("calibrate"); k.add_argument("clip"); k.add_argument("--engine", choices=sorted(ENGINE_NOTES))
    a = ap.parse_args()
    if a.cmd == "check" and a.sfx_stem and a.minus: raise sl.UserError("use --sfx-stem OR --minus, not both")
    return cmd_check(a) if a.cmd == "check" else cmd_calibrate(a)


if __name__ == "__main__":
    sl.run_cli(main)
