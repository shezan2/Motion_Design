"""Outtakes film v2: the full sound track, synthesised from scratch (numpy/scipy), sound effects only.

A 120 BPM pulse built from sports sounds: kicks (ball thump + sub), stadium stomp-claps, camera shutters as hats,
a referee whistle, crowd roar, whooshes and type hits. Every placement reads ../timeline.json (frames at 30 fps).
Writes sfx_mix.wav (48 kHz, 24-bit, exactly 30.000 s, -14 LUFS, true peak <= -1.5 dBTP) + stems.

  python3 sfx_build.py
"""
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, resample_poly, sosfilt

HERE = Path(__file__).resolve().parent
TL = json.loads((HERE.parent / "timeline.json").read_text())
SR, FPS = 48000, TL["fps"]
NS = TL["frames"] * SR // FPS
PAD = int(2.0 * SR)
N = NS + PAD
FR = SR / FPS
B = TL["beat"]
rng = np.random.default_rng(20261205)
TARGET_LUFS, TP_CEIL = -14.0, -1.5
STEMS = {k: np.zeros((2, N)) for k in ("drums", "shutters", "hits", "whooshes", "crowd")}
PLACED = []


# ------------------------------------------------------------------ dsp helpers
def sos_(kind, fc, o=2):
    return butter(o, fc, btype=kind, fs=SR, output="sos")


def bp(x, lo, hi, o=2): return sosfilt(sos_("band", [lo, hi], o), x)
def hp(x, fc, o=2): return sosfilt(sos_("high", fc, o), x)
def lp(x, fc, o=2): return sosfilt(sos_("low", fc, o), x)
def noise(n): return rng.standard_normal(n)
def ex(n, k): return np.exp(-np.arange(n) / SR * k)
def tt(n): return np.arange(n) / SR


def swept_bp(x, fc, q=1.0, block=256):
    n = len(x)
    out = np.zeros(n)
    zi = None
    for s in range(0, n, block):
        f = float(np.clip(fc[min(s, n - 1)], 60, 18000))
        s_ = butter(2, [f / (1 + 0.5 / q), min(f * (1 + 0.5 / q), 20000)], btype="band", fs=SR, output="sos")
        if zi is None:
            zi = np.zeros((s_.shape[0], 2))
        y, zi = sosfilt(s_, x[s:s + block], zi=zi)
        out[s:s + block] = y
    return out


def pan_gains(p):
    a = (p + 1) * np.pi / 4
    return np.cos(a) * 1.414, np.sin(a) * 1.414


def place(stem, sig, frame, gain=1.0, pan=0.0, lead=0.002, kind="", pre=0.0):
    """Transient `lead` s into sig lands on `frame`. pre: seconds the sound starts before its anchor (whoosh peaks)."""
    sig = np.asarray(sig, float)
    st = sig if sig.ndim == 2 else np.vstack([sig, sig])
    t0 = int(round(frame * FR - pre * SR - lead * SR))
    fi = int(0.002 * SR)
    st = st.copy()
    st[:, :fi] *= np.linspace(0, 1, fi)
    gl, gr = pan_gains(pan)
    st = st * np.array([[gl], [gr]])
    a, b = max(t0, 0), min(t0 + st.shape[1], N)
    if b > a:
        STEMS[stem][:, a:b] += st[:, a - t0:b - t0] * gain
    PLACED.append((kind, frame))


# ------------------------------------------------------------------ voices
def kick(punch=1.0, length=0.5):
    """Ball-thump kick: pitched sub sweep, leather knock, short click."""
    n = int(length * SR)
    t = tt(n)
    f = 46 + 120 * np.exp(-t * 34)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, 8.5)
    knock = bp(noise(n), 180, 900) * ex(n, 60) * 0.5 * punch
    click = hp(noise(n), 2500) * ex(n, 500) * 0.22 * punch
    return np.tanh((body * 1.25 + knock + click) * 1.3) * 0.92


def clap():
    """Stadium stomp-clap: low stomp + a cluster of hand claps + short room."""
    n = int(0.45 * SR)
    t = tt(n)
    out = np.zeros((2, n))
    stomp = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 40)) * t) * ex(n, 22) * 0.6 + lp(noise(n), 400) * ex(n, 35) * 0.5
    for ch in range(2):
        c = np.zeros(n)
        for d in rng.uniform(0, 0.03, 9):
            i = int(d * SR)
            m = n - i
            c[i:] += bp(noise(m), 900, 3800) * ex(m, 140) * rng.uniform(0.5, 1.0)
        room = bp(noise(n), 500, 3000) * ex(n, 14) * 0.12
        out[ch] = stomp * 0.8 + c * 0.55 + room
    return out * 0.8


def shutter(big=1.0, pitch=1.0):
    """Mirror slap (thump + knock) then the two curtain clicks; faint spring tail."""
    n = int(0.2 * SR)
    t = tt(n)
    outs = []
    for ch in range(2):
        o = np.sin(2 * np.pi * (95 + 60 * np.exp(-t * 90)) * pitch * t) * ex(n, 60) * 0.5 * big
        o += bp(noise(n), 900 * pitch, 4200 * pitch) * ex(n, 520) * 0.8
        for d, f0, g in [(0.026, 2900, 0.75), (0.034, 4100, 0.6)]:
            i = int(d / pitch * SR)
            m = n - i
            o[i:] += hp(noise(m), 3200) * ex(m, 650) * g * 0.8
            o[i:] += np.sin(2 * np.pi * f0 * pitch * tt(m)) * ex(m, 330) * 0.2 * g
        i = int(0.058 * SR)
        o[i:] += bp(noise(n - i), 5000, 9000) * ex(n - i, 180) * 0.1
        outs.append(o)
    st = np.vstack(outs)
    st[1] = np.roll(st[1], int(0.00025 * SR))
    return st * 0.9


def word_hit(pitch=1.0, weight=1.0):
    """Type slam: short low thump + dry knock + air, one transient."""
    n = int(0.32 * SR)
    t = tt(n)
    thump = np.sin(2 * np.pi * (58 + 70 * np.exp(-t * 45)) * pitch * t) * ex(n, 16) * weight
    knock = bp(noise(n), 300 * pitch, 2200 * pitch) * ex(n, 90) * 0.55
    air = hp(noise(n), 4000) * ex(n, 120) * 0.12
    return np.tanh((thump * 1.1 + knock + air) * 1.2) * 0.85


def soft_tick(f=2100, level=1.0):
    n = int(0.05 * SR)
    t = tt(n)
    return (np.sin(2 * np.pi * f * t) * ex(n, 520) * 0.5 + bp(noise(n), 1500, 6000) * ex(n, 700) * 0.6
            + np.sin(2 * np.pi * 310 * t) * ex(n, 260) * 0.25) * 0.7 * level


def whistle(dur=0.55):
    """Referee pea whistle: ~2.9 kHz tone with pea-rattle flutter, breath, quick attack and release."""
    n = int((dur + 0.08) * SR)
    t = tt(n)
    flutter = 1 + 0.022 * np.sin(2 * np.pi * 42 * t + 0.5 * np.sin(2 * np.pi * 7 * t))
    f = 2880 * flutter * (1 + 0.015 * np.minimum(t / 0.05, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    am = 1 - 0.38 * (0.5 + 0.5 * np.sin(2 * np.pi * 42 * t))
    breath = bp(noise(n), 2000, 7000) * 0.22
    env = np.minimum(1, t / 0.012) * np.clip((dur - t) / 0.06, 0, 1) ** 0.7
    env = np.maximum(env, 0)
    x = (tone * am + breath) * env
    room = lp(bp(noise(n), 1500, 5000), 6000) * ex(n, 9) * 0.04
    return np.vstack([x + room, np.roll(x, 14) + room]) * 0.55


def big_hit(level=1.0, tail=1.0, bright=1.0):
    """Cinematic impact: sub drop + body + crack + air."""
    n = int((tail + 1.2) * SR)
    t = tt(n)
    k = 4.5 / tail
    f = 38 + 52 * np.exp(-t * 8)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, k)
    body = np.sin(2 * np.pi * (82 + 40 * np.exp(-t * 14)) * t) * ex(n, k * 2.2) * 0.6
    thud = lp(noise(n), 650) * ex(n, 22) * 0.9
    crack = hp(noise(n), 2200) * ex(n, 160) * 0.35 * bright
    air = bp(noise(n), 300, 3500) * ex(n, k * 0.9) * 0.16 * np.minimum(1, t / 0.02)
    x = np.tanh((sub * 1.45 + body + thud + crack + air) * 1.2) * 0.95 * level
    return np.vstack([x, np.roll(x, 9)])


def boom(tail=2.2):
    n = int((tail + 0.6) * SR)
    t = tt(n)
    f = 31 + 30 * np.exp(-t * 5)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, 2.2 / tail * 1.4)
    rumble = lp(noise(n), 180) * ex(n, 3.0) * 0.5
    x = np.tanh((sub * 1.4 + rumble) * 1.1) * 0.9
    return np.vstack([x, np.roll(x, 31)])


def whoosh(dur_s, f_lo=400, f_hi=5200, peak_at=0.5, tail=0.15):
    n = int((dur_s + tail) * SR)
    t = tt(n)
    u = np.clip(t / dur_s, 0, 1.6)
    chans = []
    for ch in range(2):
        x = noise(n)
        sw = np.where(u < peak_at, u / peak_at, 1 - 0.6 * (u - peak_at) / (1 - peak_at + 1e-9))
        fc = f_lo * (f_hi / f_lo) ** np.clip(sw, 0, 1)
        y = swept_bp(x, fc, q=0.9) + 0.3 * swept_bp(noise(n), fc * 1.9, q=0.7)
        chans.append(y)
    env = np.where(u < peak_at, np.sin(np.clip(u / peak_at, 0, 1) * np.pi / 2) ** 1.8,
                   np.cos(np.clip((u - peak_at) / (1 - peak_at + 1e-9), 0, 1) * np.pi / 2) ** 1.3)
    env = env * np.exp(-np.maximum(t - dur_s, 0) * 25)
    st = np.vstack(chans) * env
    pan = (np.clip(u, 0, 1) * 2 - 1) * 0.6
    a = (pan + 1) * np.pi / 4
    st[0] *= np.cos(a) * 1.414
    st[1] *= np.sin(a) * 1.414
    return st * 0.6


def brake(dur=0.45):
    """Hard stop: falling filtered air + falling low tone (the camera brakes in front of the print)."""
    n = int(dur * SR)
    t = tt(n)
    u = t / dur
    fc = np.geomspace(3500, 250, n)
    air = swept_bp(noise(n), fc, q=0.8) * (1 - u) ** 1.2
    tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(160, 40, n)) / SR) * (1 - u) ** 1.5 * 0.5
    x = (air + tone) * np.minimum(1, t / 0.02)
    return np.vstack([x, np.roll(x, 20)]) * 0.7


def riser(dur):
    """Deliberate build for the burst: rising band noise + rising tone + tremolo, ends on the cut."""
    n = int(dur * SR)
    t = tt(n)
    u = t / dur
    fc = 300 * (6500 / 300) ** (u ** 1.4)
    x = swept_bp(noise(n), fc, q=1.4)
    tone = np.sin(2 * np.pi * np.cumsum(70 * (280 / 70) ** u) / SR) * 0.35
    trem = 1 - 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * (4 + 18 * u ** 2) * t))
    env = (0.05 + 0.95 * u ** 2.2) * trem
    y = (x + tone) * env
    return np.vstack([y, np.roll(y, 23)]) * 0.7


def ball_bounce(level=1.0):
    n = int(0.6 * SR)
    t = tt(n)
    thump = np.sin(2 * np.pi * (150 + 60 * np.exp(-t * 60)) * t) * ex(n, 30)
    slap = bp(noise(n), 700, 3200) * ex(n, 140) * 0.6
    room = bp(noise(n), 300, 2500) * ex(n, 9) * 0.05
    x = (thump + slap + room) * level
    return np.vstack([x, np.roll(x, 40)]) * 0.6


def found_ping():
    n = int(1.0 * SR)
    t = tt(n)
    x = (np.sin(2 * np.pi * 1760 * t) * 0.5 + np.sin(2 * np.pi * 2637 * t) * 0.3 + np.sin(2 * np.pi * 3520 * t) * 0.12) * ex(n, 5.5)
    x += np.pad(soft_tick(2600), (0, n - int(0.05 * SR)))
    return np.vstack([x, np.roll(x, 60)]) * 0.45


def shimmer(dur_s):
    n = int((dur_s + 0.6) * SR)
    t = tt(n)
    u = np.clip(t / dur_s, 0, None)
    env = np.where(u < 1, np.sin(np.clip(u, 0, 1) * np.pi) ** 1.2, 0.0) + np.where(u >= 1, 0.0, 0)
    out = np.zeros((2, n))
    for ch in range(2):
        out[ch] += lp(hp(noise(n), 5500), 12500) * env * 0.3
    for _ in range(14):
        tm = rng.uniform(0, dur_s)
        f = rng.choice([2093, 2637, 3136, 3520, 4186]) * rng.choice([1, 2])
        m = int(0.5 * SR)
        i0 = int(tm * SR)
        ping = np.sin(2 * np.pi * f * tt(m)) * ex(m, 12) * 0.1 * env[min(i0, n - 1)]
        gl, gr = pan_gains(rng.uniform(-0.7, 0.7))
        e = min(m, n - i0)
        out[0, i0:i0 + e] += ping[:e] * gl
        out[1, i0:i0 + e] += ping[:e] * gr
    return out * 0.7


def sparkle():
    n = int(1.2 * SR)
    t = tt(n)
    out = np.zeros((2, n))
    for ch in range(2):
        out[ch] += hp(noise(n), 7000) * ex(n, 6) * 0.2 * np.minimum(1, t / 0.01)
    for f, dl, g in [(4186, .004, .16), (6272, .02, .12), (5274, .045, .09), (7902, .07, .07)]:
        i0 = int(dl * SR)
        pg = np.sin(2 * np.pi * f * tt(n - i0)) * ex(n - i0, 7) * g
        out[0, i0:] += pg
        out[1, i0:] += pg * 0.9
    return out


# ------------------------------------------------------------------ ambience and crowd
def pink(n):
    X = np.fft.rfft(noise(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    return np.fft.irfft(X / np.sqrt(f), n)


def slow_mod(n, f_hi, depth):
    m = lp(noise(n), f_hi, 2)
    m = m / (np.std(m) + 1e-12)
    return np.clip(1 + depth * m, 0.05, None)


def stadium_bed(n):
    out = []
    for ch in range(2):
        p = lp(pink(n), 2200, 2)
        p /= np.std(p)
        murmur = 0
        for lo, hi, fm, dp in [(180, 420, 0.23, .45), (350, 900, 0.37, .5), (700, 1700, 0.6, .55)]:
            murmur = murmur + bp(noise(n), lo, hi) * slow_mod(n, fm, dp)
        murmur /= np.std(murmur) + 1e-12
        out.append(p * 0.5 + murmur * 0.6)
    return np.vstack(out)


def crowd_roar(n):
    """Roaring crowd: vowel-formant noise bands with independent slow surges + low rumble."""
    out = []
    for ch in range(2):
        x = 0
        for lo, hi, fm, dp, g in [(450, 950, 0.9, .35, 1.0), (1000, 1500, 1.1, .4, 0.8), (2200, 3000, 1.4, .45, 0.45),
                                  (120, 380, 0.5, .3, 0.7), (3200, 5200, 2.0, .5, 0.18)]:
            x = x + bp(noise(n), lo, hi) * slow_mod(n, fm, dp) * g
        x /= np.std(x) + 1e-12
        out.append(x)
    return np.vstack(out)


def env_from(points, n):
    fr = np.array([p[0] for p in points], float) * FR
    v = np.array([p[1] for p in points], float)
    return np.interp(np.arange(n), fr, v)


# ------------------------------------------------------------------ measurement / output
def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r[r.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
    LRA = float(re.search(r"LRA:\s+(-?[\d.]+) LU", s).group(1))
    TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
    return I, LRA, TP


def write24(path, x):
    x = np.clip(x, -1, 1 - 2 ** -23)
    v = np.round(x.T * 2 ** 23).astype(np.int32)
    raw = np.frombuffer(v.reshape(-1).astype("<i4").tobytes(), dtype=np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(raw)


def true_peak_limit(x, ceil_db, look=0.004, smooth=0.003):
    ceil = 10 ** (ceil_db / 20)
    pk = np.max(np.abs(resample_poly(x, 4, 1, axis=1)), axis=0)
    pk = pk.reshape(-1, 4).max(1) if len(pk) == 4 * x.shape[1] else pk[::4]
    g = np.minimum(1, ceil / np.maximum(pk, 1e-9))
    g = minimum_filter1d(g, int(look * SR) | 1)
    g = uniform_filter1d(g, int(smooth * SR) | 1)
    g = np.minimum(g, uniform_filter1d(np.minimum(1, ceil / np.maximum(pk, 1e-9)), 3))
    return x * g


# ------------------------------------------------------------------ the score
def shots(kind=None, prefix=None):
    return [s for s in TL["shots"] if (kind is None or s["kind"] == kind) and (prefix is None or s["id"].startswith(prefix))]


def build():
    sh = {s["id"]: s for s in TL["shots"]}
    # --- the pulse
    kicks = [0, 30, 45] + list(range(90, 210, B)) + [270, 300, 330, 360] + [420, 427, 434, 439, 443, 446, 449] + [450] \
        + list(range(570, 676, B)) + [690, 720, 750, 780]
    for k in kicks:
        lvl = 0.6 if k in (720, 750) else 1.0
        if 420 <= k < 450:
            lvl = 0.55 + 0.45 * (k - 420) / 29.0
        if k in (45, 450, 690, 780):
            lvl = 1.1
        place("drums", kick(punch=lvl), k, 0.85 * lvl, 0.0, kind="kick")
    for c in [105, 135, 165, 195, 585, 615, 645]:
        place("drums", clap(), c, 0.42, 0.0, kind="clap")
    # --- shutters: corridor flashes, montage cuts, burst cuts (motor drive), single moments
    for i, f in enumerate(sh["S03"]["flashes"]):
        place("shutters", shutter(1.0, 1.0 + 0.04 * (i % 3)), f, 0.34, (-0.35, 0.35)[i % 2], kind="shutter")
    for s in shots(prefix="S05"):
        place("shutters", shutter(1.0, 0.96 + 0.03 * (s["var"] % 4)), s["in"], 0.36, (-0.2, 0.2)[s["var"] % 2], kind="shutter")
    burst = shots(prefix="S11")
    for i, s in enumerate(burst):
        g = 0.26 + 0.14 * i / len(burst)
        place("shutters", shutter(0.9, 1.0 + 0.06 * (i % 4)), s["in"], g, rng.uniform(-0.3, 0.3), kind="motor")
    for f, g in [(262, 0.3), (360, 0.32), (556, 0.22)]:
        place("shutters", shutter(1.2), f, g, 0.0, kind="shutter")
    for ph, f in sh["S12"]["fill_photos"][1:]:
        place("shutters", shutter(0.8, 1.05), f, 0.2, 0.15, kind="fill")
    # --- type hits (one transient per word; same sound within a block, switch between blocks)
    blocks = [([w[1] for w in sh["S01"]["words"]], 1.0), ([w[1] for w in sh["S02"]["words"]], 1.08),
              ([w[1] for w in sh["S06"]["words"]], 0.92), ([w[1] for w in sh["S07"]["words"]], 1.12),
              ([w[1] for w in sh["S07"]["words2"]], 1.0), (sh["S12"]["land"], 0.9)]
    for times, p in blocks:
        for t in times:
            place("hits", word_hit(p), t, 0.5, 0.0, kind="word")
    for t in [w[1] for w in sh["S10"]["words"]]:
        place("hits", soft_tick(1700), t, 0.55, 0.0, kind="soft word")
    # --- big moments
    place("hits", whistle(0.5), 0, 0.42, 0.1, lead=0.012, kind="whistle")
    for f, lvl, tail in [(45, 1.0, 1.2), (450, 1.05, 1.5), (690, 0.95, 1.1), (780, 1.0, 1.4)]:
        place("hits", big_hit(lvl, tail), f, 0.9, 0.0, kind="big hit")
    place("hits", boom(2.2), 210, 0.8, 0.0, kind="boom")
    place("hits", sparkle(), 780, 0.38, 0.0, kind="sparkle")
    place("hits", found_ping(), 360, 0.42, 0.25, kind="found")
    place("hits", shimmer(1.0), 796, 0.2, 0.0, kind="sweep")
    place("hits", soft_tick(2300), TL["cta"]["in"], 0.5, -0.1, kind="cta")
    for f, lvl in [(528, 1.0), (543, 0.6), (554, 0.35)]:
        place("hits", ball_bounce(lvl), f, 0.55, 0.3, kind="bounce")
    for k, f in enumerate(range(312, 358, 2)):
        place("hits", soft_tick(1800 + 25 * k, 0.5 + 0.5 * k / 23), f, 0.16, 0.6 * np.sin(k * 0.9), kind="scan")
    # --- motion
    place("whooshes", whoosh(0.7, 350, 6500, 0.82), 88, 0.42, 0.0, pre=0.7 * 0.82, kind="dive")
    place("whooshes", whoosh(1.1, 300, 2600, 0.45), 104, 0.24, 0.0, pre=0.5, kind="corridor")
    place("whooshes", brake(0.45), 127, 0.5, 0.0, kind="brake")
    place("whooshes", whoosh(1.7, 250, 2200, 0.35), 214, 0.22, 0.0, pre=0.6, kind="orbit")
    place("whooshes", whoosh(0.8, 600, 5200, 0.2), 274, 0.36, 0.0, pre=0.16, kind="rush back")
    place("whooshes", whoosh(0.8, 300, 6000, 0.85), 386, 0.4, 0.0, pre=0.68, kind="zoom in")
    place("whooshes", whoosh(0.5, 500, 4000, 0.4), 750, 0.16, -0.3, pre=0.2, kind="fall")
    place("whooshes", whoosh(0.9, 250, 5000, 0.93), 778, 0.34, 0.0, pre=0.84, kind="dolly")
    place("whooshes", riser(106 / FPS), 570, 0.36, 0.0, lead=0.0, kind="riser")
    # --- crowd and ambience
    bed = stadium_bed(N)
    bed_env = env_from([(0, 0.8), (505, 0.8), (511, 0.12), (566, 0.12), (572, 0.7), (674, 0.85), (676, 0.03), (689, 0.03),
                        (690, 0.4), (780, 0.45), (790, 0.55), (900, 0.4), (960, 0.4)], N)
    bed *= bed_env
    roar = crowd_roar(N)
    roar_env = env_from([(0, 0.0), (386, 0.0), (448, 0.75), (452, 1.0), (470, 0.75), (505, 0.5), (510, 0.0), (570, 0.0),
                         (600, 0.15), (674, 0.7), (676, 0.0), (780, 0.0), (782, 0.22), (840, 0.12), (899, 0.05), (960, 0.0)], N)
    STEMS["crowd"] += roar * roar_env
    # --- the beat of silence before the last line: everything except the bed drops out 676..690
    d = np.ones(N)
    a0, a1 = int(676 * FR), int(676 * FR + 0.03 * SR)
    b0, b1 = int(690 * FR) - int(0.004 * SR), int(690 * FR)
    d[a0:a1] = np.linspace(1, 0, a1 - a0)
    d[a1:b0] = 0
    d[b0:b1] = np.linspace(0, 1, b1 - b0)
    for k in STEMS:
        STEMS[k] *= d
    # --- the quiet of OR PRIVATE: duck the drum/whoosh tails coming out of GRAND
    q = np.ones(N)
    q0, q1 = int(510 * FR), int(510 * FR + 0.04 * SR)
    q[q0:q1] = np.linspace(1, 0.08, q1 - q0)
    q[q1:int(569 * FR)] = 0.08
    for k in ("drums", "whooshes"):
        STEMS[k] *= q
    hq = np.ones(N)
    hq[q0:q1] = np.linspace(1, 0.15, q1 - q0)
    hq[q1:int(515 * FR)] = 0.15
    STEMS["hits"] *= hq
    return bed


def main():
    bed = build()
    tmp = HERE / ".tmp_measure.wav"

    def trim(x):
        return x[:, :NS]
    for _ in range(3):
        write24(tmp, trim(bed))
        b = lufs(tmp)[0]
        bed *= 10 ** ((-30.0 - b) / 20)
        if abs(b + 30.0) < 0.1:
            break
    write24(tmp, trim(STEMS["crowd"]))
    c = lufs(tmp)[0]
    STEMS["crowd"] *= 10 ** ((-22.0 - c) / 20)
    sfx = STEMS["drums"] + STEMS["shutters"] + STEMS["hits"] + STEMS["whooshes"] + STEMS["crowd"]

    def render(g):
        x = sosfilt(sos_("low", 16000, 2), bed + g * sfx, axis=1)
        x = true_peak_limit(x, TP_CEIL - 0.7)
        x = x[:, :NS].copy()
        return x
    g = 1.0
    for _ in range(8):
        x = render(g)
        write24(tmp, x)
        I, LRA, TP = lufs(tmp)
        if abs(I - TARGET_LUFS) < 0.08:
            break
        g *= 10 ** ((TARGET_LUFS - I) / 20)
    tmp.unlink()
    mix = render(g)
    write24(HERE / "sfx_mix.wav", mix)
    for name, x in {"stem_bed": bed, "stem_drums": g * STEMS["drums"], "stem_shutters": g * STEMS["shutters"],
                    "stem_hits": g * STEMS["hits"], "stem_whooshes": g * STEMS["whooshes"], "stem_crowd": g * STEMS["crowd"]}.items():
        write24(HERE / f"{name}.wav", x[:, :NS])
    I, LRA, TP = lufs(HERE / "sfx_mix.wav")
    w50 = int(0.05 * SR)
    rms = np.sqrt(uniform_filter1d(mix.mean(0) ** 2, w50))[w50:-w50]
    print(f"mix {NS / SR:.3f} s  integrated {I:.2f} LUFS  LRA {LRA:.1f} LU  true peak {TP:.2f} dBTP  "
          f"min 50 ms RMS {20 * np.log10(rms.min() + 1e-12):.1f} dBFS  cues {len(PLACED)}  ({len(PLACED) / 30:.1f}/s)")


if __name__ == "__main__":
    main()
