"""Shared audio + file helpers for the director sound scripts (sfx_*, mix, assets, fonts).

Not a command. Everything here is measurement or safe file handling:
  decode()            any audio/video file -> mono float32 via ffmpeg (-nostdin)
  onsets()            spectral-flux onsets, each refined sample-accurately with the SAME rule as ref_analyze.py
                      (first sample where the smoothed envelope reaches 50 % between local floor and local peak),
                      so a transient measured in a catalogue file and in a render means the same instant
  hit_features()      start / onset / peak / tail / centroid / flatness / loudness of one sound file
  classify()          acoustic class heuristics (click, tick, pop, whoosh, impact, riser, glitch)
  lufs_integrated()   ITU-R BS.1770 K-weighted loudness in numpy (gated), plus max momentary
  write_wav()         stdlib wave writer, 16/24-bit
  refuse_existing()   never overwrite without --force
"""
import datetime, hashlib, importlib.util, json, math, os, re, shutil, subprocess, sys, wave
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks, lfilter, resample_poly

SKILL = Path(__file__).resolve().parent.parent
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".aif", ".aiff", ".caf", ".mov", ".mp4", ".webm"}


# ---------------------------------------------------------------- errors / files
class UserError(Exception):
    """A problem with the input. Printed as one line, exit code 2."""


def run_cli(main):
    try:
        sys.exit(main() or 0)
    except UserError as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(2)
    except KeyboardInterrupt:
        sys.exit(130)


def need_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise UserError(f"{tool} not found on PATH (install ffmpeg first)")


def refuse_existing(path, force=False):
    p = Path(path)
    if p.exists() and not force:
        raise UserError(f"{p} exists - pass --force to replace it (nothing was written)")
    if not p.parent.exists():
        raise UserError(f"output folder {p.parent} does not exist")
    return p


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def write_json(path, obj, force=False):
    p = refuse_existing(path, force)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, p)
    return p


def library_root():
    """$DIRECTOR_LIBRARY, else <skill>/library. None if neither exists."""
    for cand in (os.environ.get("DIRECTOR_LIBRARY"), SKILL / "library"):
        if cand and Path(cand).is_dir(): return Path(cand)
    return None


def license_classifier():
    """classify(path) -> (status, reason) from <library>/tools/license_scan.py, or None if the library is missing."""
    lib = library_root()
    f = lib / "tools" / "license_scan.py" if lib else None
    if not f or not f.exists(): return None
    spec = importlib.util.spec_from_file_location("director_license_scan", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.classify


# ---------------------------------------------------------------- audio io
def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    try: return float(r.stdout.strip())
    except ValueError: return None


def probe_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate,channels,codec_name",
                        "-of", "json", str(path)], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    try: s = json.loads(r.stdout)["streams"][0]
    except (ValueError, KeyError, IndexError): return None
    return {"sample_rate": int(s.get("sample_rate", 0)), "channels": int(s.get("channels", 0)), "codec": s.get("codec_name")}


def decode(path, sr=48000):
    """Mono float32 at `sr`. Raises UserError if there is no audio."""
    if not Path(path).exists(): raise UserError(f"{path} not found")
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode != 0:
        raise UserError(f"cannot decode audio from {path}: {r.stderr.decode(errors='ignore').strip()[:200]}")
    y = np.frombuffer(r.stdout, np.float32).copy()
    if len(y) == 0: raise UserError(f"{path} has no audio stream")
    return y


def write_wav(path, y, sr, bits=24):
    y = np.clip(np.asarray(y, np.float64), -1.0, 1.0)
    if y.ndim == 1: y = y[:, None]
    ch = y.shape[1]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch); w.setframerate(int(sr))
        if bits == 16:
            w.setsampwidth(2); w.writeframes((y * 32767).round().astype("<i2").tobytes())
        else:
            q = (y * 8388607).round().astype("<i4").reshape(-1)
            b = q.view(np.uint8).reshape(-1, 4)[:, :3]
            w.setsampwidth(3); w.writeframes(b.tobytes())


def db(x):
    return float(20 * np.log10(max(float(x), 1e-12)))


# ---------------------------------------------------------------- envelopes + onsets
def envelope(y, sr, ms=1.5):
    k = max(1, int(sr * ms / 1000))
    return np.convolve(np.abs(y), np.ones(k) / k, mode="same")


def refine(env, a0, a1):
    """First sample in env[a0:a1] reaching 50 % between local floor (10th pct) and local peak. Same rule as ref_analyze.py."""
    seg = env[a0:a1]
    if len(seg) == 0: return None
    floor, top = float(np.percentile(seg, 10)), float(seg.max())
    if top <= floor: return None
    return a0 + int(np.argmax(seg >= floor + 0.5 * (top - floor)))


def flux(y, sr):
    hop = max(1, sr // 100)                       # 10 ms
    win = 1 << int(round(math.log2(sr * 1024 / 22050)))
    if len(y) < win: y = np.pad(y, (0, win - len(y)))
    nfr = 1 + (len(y) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(nfr)[:, None]
    S = np.abs(np.fft.rfft(y[idx] * np.hanning(win), axis=1))
    fl = np.maximum(0, np.diff(np.log1p(S * 50), axis=0)).sum(axis=1)
    fl = np.concatenate([[0.0], fl])
    # flux frame i compares window i-1 -> i; centre of the change is around i*hop + win/2
    return fl, hop, win


def onsets(y, sr, sens=4.0, floor=0.12, min_gap_s=0.05, min_level_db=-60):
    """[(t_s, strength 0..1)] sample-refined. Frames quieter than min_level_db (abs) are ignored."""
    fl, hop, win = flux(y, sr)
    if fl.max() <= 0: return []
    fln = fl / fl.max()
    med = np.median(fln); mad = np.median(np.abs(fln - med)) + 1e-9
    th = max(floor, med + sens * 1.4826 * mad)
    pk, _ = find_peaks(fln, height=th, distance=max(1, int(min_gap_s * sr / hop)))
    env = envelope(y, sr)
    out = []
    for i in pk:
        a0 = max(0, i * hop - win // 2); a1 = min(len(y), i * hop + win + win // 2)
        if db(env[a0:a1].max() if a1 > a0 else 0) < min_level_db: continue
        j = refine(env, a0, a1)
        if j is not None: out.append((j / sr, float(fln[i])))
    # de-duplicate refinements that collapsed onto the same transient
    ded = []
    for t, s in out:
        if ded and t - ded[-1][0] < min_gap_s * 0.5:
            if s > ded[-1][1]: ded[-1] = (t, s)
        else: ded.append((t, s))
    return ded


def peak_time(y, sr, smooth_ms=10):
    e = envelope(y, sr, smooth_ms)
    return int(np.argmax(e)) / sr


# ---------------------------------------------------------------- loudness
def _biquad_shelf(sr):
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = math.tan(math.pi * f0 / sr); Vh = 10 ** (G / 20); Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    b = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    return b, a


def _biquad_hp(sr):
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = math.tan(math.pi * f0 / sr)
    a0 = 1 + K / Q + K * K
    return [1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]


def k_weight(y, sr):
    b, a = _biquad_shelf(sr); y = lfilter(b, a, y)
    b, a = _biquad_hp(sr); return lfilter(b, a, y)


def lufs_integrated(y, sr):
    """(integrated LUFS or None if < 0.4 s, max momentary LUFS). Mono signal counted as one channel."""
    z = k_weight(np.asarray(y, np.float64), sr) ** 2
    blk, step = int(0.4 * sr), int(0.1 * sr)
    if len(z) < blk:
        ms = float(np.mean(z)) if len(z) else 0.0
        return None, (-0.691 + 10 * math.log10(ms) if ms > 0 else None)
    c = np.concatenate([[0.0], np.cumsum(z)])
    starts = np.arange(0, len(z) - blk + 1, step)
    ms = (c[starts + blk] - c[starts]) / blk
    L = -0.691 + 10 * np.log10(np.maximum(ms, 1e-20))
    mmax = float(L.max())
    keep = L > -70
    if not keep.any(): return None, mmax
    rel = -0.691 + 10 * math.log10(ms[keep].mean()) - 10
    keep2 = keep & (L > rel)
    if not keep2.any(): return None, mmax
    return float(-0.691 + 10 * math.log10(ms[keep2].mean())), mmax


def true_peak_db(y):
    return db(np.abs(resample_poly(np.asarray(y, np.float64), 4, 1)).max()) if len(y) else -120.0


# ---------------------------------------------------------------- one-sound features + classes
def hit_features(y, sr):
    """Measurements of one SFX file. Times in seconds from file start."""
    n = len(y); dur = n / sr
    pk = float(np.abs(y).max()) if n else 0.0
    if pk < 1e-6:
        return {"duration_s": round(dur, 4), "silent": True}
    e = envelope(y, sr, 5)
    emax = float(e.max())
    above = np.nonzero(e >= emax * 10 ** (-40 / 20))[0]
    start = above[0] / sr if len(above) else 0.0
    end = above[-1] / sr if len(above) else dur
    ons = onsets(y, sr, sens=3.0, floor=0.08)
    # bursts: envelope rises above 30 % of max after having fallen below 10 % (hysteresis), 6 ms smoothing
    e2 = envelope(y, sr, 6); hi, lo = e2.max() * 0.3, e2.max() * 0.1
    bursts, armed = 0, True
    for v in e2[:: max(1, sr // 4000)]:
        if armed and v >= hi: bursts += 1; armed = False
        elif not armed and v <= lo: armed = True
    strong = [t for t, s in ons if s >= 0.3]
    onset = strong[0] if strong else start
    p = peak_time(y, sr)
    lu, lm = lufs_integrated(y, sr)
    # spectral centroid + flatness over the loud part
    win = 2048
    seg = y[int(start * sr): max(int(end * sr), int(start * sr) + win)]
    if len(seg) < win: seg = np.pad(seg, (0, win - len(seg)))
    hop = win // 2
    nfr = 1 + (len(seg) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(nfr)[:, None]
    S = np.abs(np.fft.rfft(seg[idx] * np.hanning(win), axis=1)) + 1e-12
    fr = np.fft.rfftfreq(win, 1 / sr)
    energy = (S ** 2).sum(axis=1)
    wts = energy / energy.sum()
    cent_t = (S * fr).sum(axis=1) / S.sum(axis=1)
    cent = float((cent_t * wts).sum())
    flat = float(((np.exp(np.log(S).mean(axis=1)) / S.mean(axis=1)) * wts).sum())
    third = max(1, len(cent_t) // 3)
    cent_slope = float(cent_t[-third:].mean() - cent_t[:third].mean()) if len(cent_t) >= 3 else 0.0
    active = max(1e-3, end - start)
    return {
        "duration_s": round(dur, 4), "start_s": round(start, 4), "onset_s": round(onset, 4), "peak_s": round(p, 4),
        "end_s": round(end, 4), "attack_s": round(max(0.0, p - start), 4), "tail_s": round(max(0.0, end - p), 4),
        "active_s": round(active, 4), "peak_pos": round((p - start) / active, 3),
        "peak_dbfs": round(db(pk), 2), "true_peak_dbtp": round(true_peak_db(y), 2),
        "rms_dbfs": round(db(np.sqrt(np.mean(y[int(start * sr): int(end * sr) + 1] ** 2))), 2),
        "lufs_i": None if lu is None else round(lu, 1), "lufs_m_max": None if lm is None else round(lm, 1),
        "centroid_hz": round(cent), "brightness": "dark" if cent < 1500 else ("mid" if cent < 4000 else "bright"),
        "flatness": round(flat, 3), "centroid_slope_hz": round(cent_slope), "n_onsets": len(ons), "bursts": bursts,
    }


CLASSES = ("click", "tick", "pop", "whoosh", "swoosh", "impact", "riser", "glitch", "ting", "boom", "typing", "texture")
NAME_TAGS = {
    "click": ["click", "klick", "mouse", "button", "tap"], "tick": ["tick", "tic", "clock"],
    "pop": ["pop", "plop", "bubble", "blip"], "whoosh": ["whoosh", "woosh", "swish", "swipe", "whip", "transition", "pass"],
    "swoosh": ["swoosh"], "impact": ["impact", "hit", "thud", "punch", "slam", "drop", "kick"],
    "boom": ["boom", "bass", "sub"], "riser": ["riser", "rise", "build", "uplifter", "sweep"],
    "glitch": ["glitch", "stutter", "digital", "error"], "ting": ["ting", "ding", "bell", "chime", "sparkle", "shine"],
    "typing": ["typing", "keyboard", "type", "tastatur"], "texture": ["ambience", "ambient", "room", "texture", "drone"],
}


def name_tags(path):
    words = [w for w in re.split(r"[^a-z0-9äöüß]+", Path(path).stem.lower() + " " + Path(path).parent.name.lower()) if w]
    tags = sorted({c for c, keys in NAME_TAGS.items() for w in words for k in keys if w == k or w.startswith(k)})
    return tags, words


def acoustic_class(f):
    """Heuristic class from measurements only. Returns (class, confidence 0..1, reason)."""
    if f.get("silent"): return "silence", 1.0, "no signal"
    act, att, pos, flat, cent = f["active_s"], f["attack_s"], f["peak_pos"], f["flatness"], f["centroid_hz"]
    tail = f["tail_s"]
    if act >= 0.7 and pos >= 0.7:
        return "riser", 0.7, f"peak at {pos:.0%} of {act:.2f}s"
    if att >= 0.06 and 0.15 <= pos <= 0.85 and act <= 2.5:
        return ("swoosh" if act < 0.3 else "whoosh"), 0.6, f"slow attack {att*1000:.0f}ms, peak at {pos:.0%}"
    if f.get("bursts", 0) >= 4 and act <= 1.0:
        return "glitch", 0.6, f"{f['bursts']} bursts in {act:.2f}s"
    if att < 0.03:
        if cent < 600 or (cent < 1500 and tail >= 0.3):
            return "impact", 0.6, f"fast attack, dark ({cent} Hz), tail {tail:.2f}s"
        if act <= 0.07:
            return ("tick" if flat < 0.1 else "click"), 0.6, f"very short ({act*1000:.0f}ms)"
        if act <= 0.4 and flat < 0.05 and cent < 2500:
            return "pop", 0.55, f"short tonal hit ({act*1000:.0f}ms, {cent} Hz)"
        if flat < 0.05 and cent >= 1500:
            return "ting", 0.4, f"tonal bright hit, tail {tail:.2f}s"
        return "impact", 0.4, "fast attack"
    return "texture", 0.3, "no clear transient"


# ---------------------------------------------------------------- one hit trim (for generated / pack files)
def trim_one_hit(y, sr, pre_ms=4, fade_out_ms=40, floor_db=-50):
    """Cut leading silence to `pre_ms` before the onset and the tail at floor_db; short fade in/out. Returns (y, info)."""
    f = hit_features(y, sr)
    if f.get("silent"): return y, {"trimmed": False, "reason": "silent"}
    a = max(0, int((f["start_s"] - pre_ms / 1000) * sr))
    e = envelope(y, sr, 5)
    after = np.nonzero(e >= e.max() * 10 ** (floor_db / 20))[0]
    b = min(len(y), int(after[-1]) + int(0.01 * sr)) if len(after) else len(y)
    z = y[a:b].astype(np.float64).copy()
    fi = min(len(z), int(0.002 * sr)); fo = min(len(z), int(fade_out_ms / 1000 * sr))
    if fi: z[:fi] *= np.linspace(0, 1, fi)
    if fo: z[-fo:] *= np.linspace(1, 0, fo) ** 2
    return z, {"trimmed": True, "cut_start_s": round(a / sr, 4), "cut_end_s": round(b / sr, 4)}
