#!/usr/bin/env python3
"""Build the sound of a video from one cue table: voice + music bed + SFX, with separate stems.

  python3 mix.py --cues cues.json --out-dir "<project>/edit/mix_v1" [--vo vo.wav] [--music bed.mp3 --music-start 12.0]
                 [--catalog sfx_catalog.json] [--platform reels] [--duration 31.5] [--force]
Then mux:  ffmpeg -nostdin -i video.mp4 -i <out-dir>/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest out.mp4

What it does differently from "drop the files on the timeline":
- SFX are placed so the TRANSIENT lands on the event: start = event - onset_s (anchor onset) or - peak_s (anchor peak),
  taken from the catalogue (measured), else measured now. A whoosh with 300 ms run-up starts 300 ms early.
  Placement is sample-accurate (numpy), so there is no engine latency in this path.
- Music: read 5 s MORE than needed, loudnorm the bed, THEN trim to length and fade (loudnorm shortens -t cut-outs by
  seconds and the fade never comes). Ducked under the voice with a sidechain compressor (slow attack/release).
- The voice is left 1:1 (no normalisation); the WHOLE mix is brought to the platform target with one static gain and a
  limiter (alimiter level=0, otherwise it adds make-up gain) - never a loudnorm over the final mix.
- Every stem's length is measured against the target (+-1 frame), plus integrated LUFS and true peak of the mix.
Writes: vo.wav, music.wav (ducked), sfx.wav, mix.wav, mix_report.json (placements + measurements).
cue fields used: t_s|frame, anchor, file (relative to --sfx-root, default the cue file's folder), gain_db, kind.
"""
import argparse, json, math, os, re, subprocess, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundlib as sl
from sfx_sync import load_cues

SR = 48000
PLATFORM_LUFS = {"reels": -14.0, "tiktok": -14.0, "shorts": -14.0, "youtube": -14.0, "podcast": -16.0, "broadcast": -23.0}
KIND_GAIN_DB = {"pop": -9, "click": -10, "tick": -12, "whoosh": -8, "swoosh": -9, "impact": -6, "boom": -6, "riser": -8,
                "glitch": -10, "ting": -9, "typing": -12, "texture": -14}


def ff(args, what):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], capture_output=True, text=True)
    if r.returncode: raise sl.UserError(f"ffmpeg failed while {what}: {r.stderr.strip()[-300:]}")


def ebur128(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-nostats", "-v", "info", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", txt); tp = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", txt)
    f = lambda m: None if not m or "inf" in m.group(1) else float(m.group(1))
    return f(i), f(tp)


def catalog_index(path):
    if not path: return {}, None
    p = Path(path)
    if not p.exists(): raise sl.UserError(f"catalogue {p} not found")
    cat = json.loads(p.read_text())
    root = (p.parent / cat.get("root", ".")).resolve()
    idx = {}
    for e in cat.get("entries", []):
        idx[str((root / e["path"]).resolve())] = e; idx["id:" + e["id"]] = e
    return idx, root


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cues", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--vo"); ap.add_argument("--music"); ap.add_argument("--music-start", type=float, default=0.0)
    ap.add_argument("--catalog"); ap.add_argument("--sfx-root"); ap.add_argument("--fps", type=float)
    ap.add_argument("--platform", choices=sorted(PLATFORM_LUFS), default="reels"); ap.add_argument("--target-lufs", type=float)
    ap.add_argument("--true-peak", type=float, default=-1.0, help="dBTP ceiling (default -1.0)")
    ap.add_argument("--duration", type=float, help="default: VO length, else last cue + 1.5 s")
    ap.add_argument("--music-rel-db", type=float, default=-16.0, help="bed loudness relative to the voice (LU)")
    ap.add_argument("--duck-ratio", type=float, default=2.2); ap.add_argument("--duck-attack-ms", type=float, default=180)
    ap.add_argument("--duck-release-ms", type=float, default=1200); ap.add_argument("--duck-threshold", type=float, default=0.03)
    ap.add_argument("--sfx-gain-db", type=float, default=0.0, help="added to every SFX")
    ap.add_argument("--fade-out", type=float, default=1.5); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    # ---------------- validate everything before writing anything
    sl.need_ffmpeg()
    meta, fps, cues = load_cues(a.cues, a.fps)
    out = Path(a.out_dir)
    names = ["vo.wav", "music.wav", "sfx.wav", "mix.wav", "mix_report.json"]
    if out.exists() and not a.force:
        clash = [n for n in names if (out / n).exists()]
        if clash: raise sl.UserError(f"{out} already has {', '.join(clash)} - new --out-dir (e.g. mix_v2) or --force")
    for p, what in ((a.vo, "--vo"), (a.music, "--music")):
        if p and not Path(p).exists(): raise sl.UserError(f"{what} {p} not found")
    sfx_root = Path(a.sfx_root) if a.sfx_root else Path(a.cues).resolve().parent
    idx, _ = catalog_index(a.catalog)
    vo_dur = sl.probe_duration(a.vo) if a.vo else None
    if a.vo and not vo_dur: raise sl.UserError(f"cannot read duration of {a.vo}")
    dur = a.duration or vo_dur or (cues[-1]["t"] + 1.5)
    if dur <= 0 or dur > 3600: raise sl.UserError("duration must be 0..3600 s")
    if a.music:
        md = sl.probe_duration(a.music)
        if md is None: raise sl.UserError(f"cannot read {a.music}")
        if md < a.music_start + dur: raise sl.UserError(f"music is {md:.2f}s, needs {a.music_start + dur:.2f}s from --music-start; pick an earlier start or a longer track")
    target = a.target_lufs if a.target_lufs is not None else PLATFORM_LUFS[a.platform]
    plan = []
    for c in cues:
        ref = c.get("file") or (("id:" + c["sfx_id"]) if c.get("sfx_id") else None)
        if not ref:
            if "silent" in (c.get("why") or "").lower(): continue   # documented: a deliberately silent move has no file
            raise sl.UserError(f"cue {c['id']}: needs file or sfx_id (or why: 'deliberately silent')")
        if ref.startswith("id:"):
            e = idx.get(ref)
            if not e: raise sl.UserError(f"cue {c['id']}: {ref} not in the catalogue")
            f = (Path(a.catalog).parent / json.loads(Path(a.catalog).read_text()).get("root", ".") / e["path"]).resolve()
        else:
            f = (sfx_root / ref).resolve() if not Path(ref).is_absolute() else Path(ref)
            e = idx.get(str(f))
        if not f.exists(): raise sl.UserError(f"cue {c['id']}: {f} not found")
        plan.append((c, f, e))
    n = int(round(dur * SR)); frame = 1 / fps
    out.mkdir(parents=True, exist_ok=True)

    # ---------------- SFX stem, sample-accurate
    sfx = np.zeros(n); placements = []; warn = []
    cache = {}
    for c, f, e in plan:
        if str(f) not in cache:
            y = sl.decode(f, SR); cache[str(f)] = (y, e if e and not e.get("silent") else sl.hit_features(y, SR), bool(e))
        y, feat, from_cat = cache[str(f)]
        off = feat["onset_s"] if c["anchor"] == "onset" else feat["peak_s"]
        g = float(c.get("gain_db", KIND_GAIN_DB.get(c.get("kind"), -8))) + a.sfx_gain_db
        start = c["t"] - off
        s0 = int(round(start * SR)); src0 = 0
        if s0 < 0: src0, s0 = -s0, 0; warn.append(f"{c['id']}: starts before 0 s, first {src0 / SR * 1000:.0f} ms cut")
        seg = y[src0:] * 10 ** (g / 20)
        seg = seg[: max(0, n - s0)]
        if len(seg) < len(y) - src0: warn.append(f"{c['id']}: runs past the end, cut")
        sfx[s0: s0 + len(seg)] += seg
        placements.append({"id": c["id"], "file": str(f.relative_to(sfx_root)) if sfx_root in f.parents else str(f), "anchor": c["anchor"],
                           "event_s": round(c["t"], 4), "anchor_offset_s": off, "offset_from": "catalogue" if from_cat else "measured now",
                           "start_s": round(start, 4), "gain_db": g})
    sl.write_wav(out / "sfx.wav", sfx, SR)

    # ---------------- voice stem 1:1
    if a.vo:
        ff(["-i", a.vo, "-vn", "-ac", "1", "-ar", str(SR), "-af", f"apad,atrim=0:{dur:.6f},asetpts=N/SR/TB", "-c:a", "pcm_s24le",
            str(out / "vo.wav")], "writing the voice stem")
        vo = sl.decode(out / "vo.wav", SR); vo_lufs = sl.lufs_integrated(vo, SR)[0]
    else:
        sl.write_wav(out / "vo.wav", np.zeros(n), SR); vo_lufs = None

    # ---------------- music: +5 s read, loudnorm, THEN trim + fade, then duck (sidechaincompress drops the last
    # audio frame - measured 53 ms short - so the ducked bed is padded/trimmed back to the exact length)
    if a.music:
        bed = (vo_lufs + a.music_rel_db) if vo_lufs is not None else target - 6
        bed = max(-40.0, min(-10.0, bed))
        fo = min(a.fade_out, dur / 3)
        ff(["-ss", f"{a.music_start:.3f}", "-t", f"{dur + 5:.3f}", "-i", a.music, "-vn", "-ac", "1",
            "-af", f"aresample={SR},loudnorm=I={bed:.1f}:TP=-3:LRA=11,aresample={SR},atrim=0:{dur:.6f},asetpts=N/SR/TB,"
                   f"afade=t=in:d=0.3,afade=t=out:st={dur - fo:.3f}:d={fo:.3f}", "-c:a", "pcm_s24le", str(out / "music_bed.wav")],
           "normalising the music bed")
        if a.vo:
            ff(["-i", str(out / "music_bed.wav"), "-i", str(out / "vo.wav"), "-filter_complex",
                f"[0:a][1:a]sidechaincompress=threshold={a.duck_threshold}:ratio={a.duck_ratio}:attack={a.duck_attack_ms}:"
                f"release={a.duck_release_ms}:makeup=1,apad,atrim=0:{dur:.6f},asetpts=N/SR/TB[d]", "-map", "[d]", "-c:a", "pcm_s24le", str(out / "music.wav")], "ducking the music")
            os.remove(out / "music_bed.wav")
        else:
            os.replace(out / "music_bed.wav", out / "music.wav")
    else:
        sl.write_wav(out / "music.wav", np.zeros(n), SR); bed = None

    # ---------------- sum, one static gain to the target, limiter (level=0), measure, correct once
    stems = {k: sl.decode(out / f"{k}.wav", SR) for k in ("vo", "music", "sfx")}
    for k, v in stems.items():
        if abs(len(v) - n) > SR * frame: raise sl.UserError(f"{k} stem is {len(v) / SR:.3f}s, expected {dur:.3f}s - not mixing a stem with the wrong length")
    pre = sum(np.pad(v, (0, max(0, n - len(v))))[:n] for v in stems.values())
    pre_lufs = sl.lufs_integrated(pre, SR)[0]
    if pre_lufs is None: raise sl.UserError("mix is silent")
    sl.write_wav(out / "_pre.wav", np.clip(pre, -4, 4) / 4, SR)  # stored 12 dB down so the sum cannot clip in the file
    gain = target - pre_lufs
    limit_db = a.true_peak - 0.3
    for attempt in range(3):
        g_total = gain + 20 * math.log10(4)
        ff(["-i", str(out / "_pre.wav"), "-af", f"volume={g_total:.3f}dB,alimiter=limit={10 ** (limit_db / 20):.4f}:level=0:attack=5:release=60,"
            f"aresample={SR}", "-ac", "2", "-c:a", "pcm_s24le", str(out / "mix.wav")], "limiting the mix")
        I, TP = ebur128(out / "mix.wav")
        if I is None: break
        ok_i, ok_tp = abs(I - target) <= 0.5, TP is None or TP <= a.true_peak + 0.05
        if ok_i and ok_tp: break
        if not ok_i: gain += target - I
        if not ok_tp: limit_db -= (TP - a.true_peak) + 0.1
    os.remove(out / "_pre.wav")
    mix_d = sl.probe_duration(out / "mix.wav")
    rep = {"target_lufs": target, "platform": a.platform, "true_peak_ceiling": a.true_peak, "duration_target_s": round(dur, 4),
           "mix": {"lufs_i": I, "true_peak_dbtp": TP, "duration_s": mix_d, "duration_ok": mix_d is not None and abs(mix_d - dur) <= frame,
                   "gain_db": round(gain, 2), "limiter_ceiling_db": round(limit_db, 2), "lufs_ok": I is not None and abs(I - target) <= 0.5,
                   "true_peak_ok": TP is not None and TP <= a.true_peak + 0.05},
           "voice": {"file": a.vo, "lufs_i": None if vo_lufs is None else round(vo_lufs, 1), "processing": "none (1:1)"},
           "music": {"file": a.music, "start_s": a.music_start, "bed_lufs": bed, "read_extra_s": 5.0,
                     "duck": {"ratio": a.duck_ratio, "attack_ms": a.duck_attack_ms, "release_ms": a.duck_release_ms} if a.vo and a.music else None},
           "sfx": {"count": len(placements), "placements": placements, "warnings": warn},
           "stems": {k: round(len(v) / SR, 4) for k, v in stems.items()}, "fps": fps,
           "verify": f'python3 sfx_sync.py check "{out / "mix.wav"}" "{a.cues}" --sfx-stem "{out / "sfx.wav"}"'}
    sl.write_json(out / "mix_report.json", rep, force=True)
    print(json.dumps({"mix": rep["mix"], "sfx": len(placements), "warnings": warn, "out": str(out)}, indent=1))
    return 0 if rep["mix"]["duration_ok"] and rep["mix"]["lufs_ok"] and rep["mix"]["true_peak_ok"] else 1


if __name__ == "__main__":
    sl.run_cli(main)
