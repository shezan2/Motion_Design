"""Outtakes 3D film: full SFX mix, synthesised from scratch (numpy/scipy only).

Reads edit/timeline.json (sfx_cues, 30 fps, 900 frames) and writes into this folder:
  sfx_mix.wav (48 kHz stereo 24-bit, exactly 30.000 s) + stems:
  stem_ambience_hum.wav, stem_hits.wav, stem_shutters.wav, stem_whooshes.wav
Families: shutter, floodlight clunk, whoosh, low hit, iris ratchet, shimmer, soft tick.
Run: python3 sfx_build.py
"""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt, sosfilt_zi, resample_poly

HERE = Path(__file__).resolve().parent
TL = json.loads((HERE.parent / "timeline.json").read_text())
SR, FPS = 48000, TL["fps"]
NS = TL["frames"] * SR // FPS            # 1,440,000 samples = 30.000 s
PAD = int(1.5 * SR)                      # render tail, cropped at the end
N = NS + PAD
FR = SR / FPS
rng = np.random.default_rng(20261204)
TARGET_LUFS, TP_CEIL = -14.0, -1.5
BED_LUFS = -30.0  # room tone loud enough that quiet passages never play as silence on a phone

STEMS = {k: np.zeros((2, N)) for k in ("amb", "hits", "shutters", "whooshes")}
PLACED = []   # (kind, frame, stem, mono signal, start index, transient?)


# ------------------------------------------------------------------ dsp helpers
def sos_(kind, fc, o=2):
    return butter(o, fc, btype=kind, fs=SR, output="sos")

def bp(x, lo, hi, o=2): return sosfilt(sos_("band", [lo, hi], o), x)
def hp(x, fc, o=2): return sosfilt(sos_("high", fc, o), x)
def lp(x, fc, o=2): return sosfilt(sos_("low", fc, o), x)
def noise(n): return rng.standard_normal(n)
def ex(n, k): return np.exp(-np.arange(n) / SR * k)
def tt(n): return np.arange(n) / SR

def swept_bp(x, f0, f1, q=1.2, block=256):
    """Band-pass noise whose centre follows f0->f1 arrays (len n), block-wise."""
    n = len(x); out = np.zeros(n); zi = None
    for s in range(0, n, block):
        fc = float(np.clip(f0[min(s, n - 1)], 60, 18000))
        s_ = butter(2, [fc / (1 + 0.5 / q), min(fc * (1 + 0.5 / q), 20000)], btype="band", fs=SR, output="sos")
        if zi is None or zi.shape[0] != s_.shape[0]:
            zi = np.zeros((s_.shape[0], 2))
        y, zi = sosfilt(s_, x[s:s + block], zi=zi)
        out[s:s + block] = y
    return out

def pan_gains(p):
    a = (p + 1) * np.pi / 4
    return np.cos(a) * 1.414, np.sin(a) * 1.414

def place(stem, sig, frame, gain=1.0, pan=0.0, lead=0.003, kind="", transient=True, pre_frames=0.0):
    """Transient (sample `lead` into sig) lands on frame/30 s. Soft attacks: pre_frames earlier.
    2.5 ms fade-in on every placed sound. sig mono or (2,n)."""
    sig = np.asarray(sig, float)
    st = sig if sig.ndim == 2 else np.vstack([sig, sig])
    mono = st.mean(0)
    t0 = int(round(frame * FR - pre_frames * FR - lead * SR))
    fi = int(0.0025 * SR)
    st = st.copy(); st[:, :fi] *= np.linspace(0, 1, fi)
    if sig.ndim == 1:
        gl, gr = pan_gains(pan); st = np.vstack([st[0] * gl, st[1] * gr])
    else:
        gl, gr = pan_gains(pan); st = st * np.array([[gl], [gr]])
    a, b = max(t0, 0), min(t0 + st.shape[1], N)
    STEMS[stem][:, a:b] += st[:, a - t0:b - t0] * gain
    PLACED.append((kind, frame, stem, mono * gain, t0, transient))


# ------------------------------------------------------------------ voices
def shutter(big=1.0, seed_w=0.0):
    """Mirror slap (thump + knock) then curtain (two fine clicks + metal ring). Slight stereo."""
    n = int(0.22 * SR); t = tt(n)
    outs = []
    for ch in range(2):
        o = np.zeros(n)
        # mirror slap: soft low knock + woody click
        o += np.sin(2 * np.pi * (95 + 60 * np.exp(-t * 90)) * t) * ex(n, 60 / big ** 0.3) * 0.55 * big
        o += bp(noise(n), 900, 4200) * ex(n, 520) * 0.8
        # curtain: first and second blade, ~30 ms and 36 ms later
        for d, f0, g in [(0.029, 2900, 0.75), (0.037, 4100, 0.6)]:
            i = int(d * SR); m = n - i; tm = tt(m)
            o[i:] += hp(noise(m), 3200) * ex(m, 650) * g * 0.8
            o[i:] += np.sin(2 * np.pi * f0 * tm) * ex(m, 330) * 0.22 * g
        # faint mechanical spring tail
        i = int(0.062 * SR); m = n - i
        o[i:] += bp(noise(m), 5000, 9000) * ex(m, 180) * 0.12
        outs.append(o)
    st = np.vstack(outs)
    # stereo width: decorrelated tiny delay on the right (0.25 ms) keeps mono sum clean
    d = int(0.00025 * SR); st[1] = np.roll(st[1], d) * (1 - 0.0 * seed_w)
    return st * 0.9 * (0.85 + 0.15 * big) 

def clunk(pitch=1.0, length=0.9):
    """Floodlight bank relay: deep thump, metal body knock, short inharmonic ring, 100 Hz electrical buzz."""
    n = int(length * SR); t = tt(n)
    f = (62 * pitch) * (1 + 1.1 * np.exp(-t * 38))
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, 11)
    body = np.sin(2 * np.pi * 138 * pitch * t) * ex(n, 26) * 0.5
    knock = lp(noise(n), 1800 * pitch) * ex(n, 170) * 0.9
    ring = sum(np.sin(2 * np.pi * f0 * pitch * t + k) * ex(n, kd) * g
               for k, (f0, kd, g) in enumerate([(487, 17, .12), (1142, 24, .09), (1873, 33, .06), (2650, 45, .035)]))
    buzz = lp(sum(np.sin(2 * np.pi * 100 * pitch * h * t) / h for h in (1, 2, 3, 4, 5)), 900) * ex(n, 10) * 0.16
    buzz *= np.minimum(1, t / 0.006)
    return np.tanh((thump * 1.1 + body + knock + ring + buzz) * 1.1) * 0.85

def low_hit(level=1.0, tail=0.8, k=None, bright=0.0, length=None):
    """Cinematic low hit: sub drop + body + soft air; ~`tail` s audible tail."""
    length = length or tail + 0.9
    n = int(length * SR); t = tt(n)
    k = k or (5.5 if tail >= .8 else 7.5)
    f = 41 + 40 * np.exp(-t * 9)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, k)
    body = np.sin(2 * np.pi * (84 + 30 * np.exp(-t * 14)) * t) * ex(n, k * 1.9) * 0.55
    thud = lp(noise(n), 700) * ex(n, 28) * 0.8
    crack = hp(noise(n), 2500) * ex(n, 220) * (0.18 + 0.25 * bright)
    air = bp(noise(n), 400, 3200) * ex(n, k * 0.85) * 0.14 * np.minimum(1, t / 0.03)
    return np.tanh((sub * 1.35 + body + thud + crack + air) * 1.15) * 0.9

def whoosh(dur_s, wide=1.0, f_lo=500, f_hi=5200, doppler=True, tail=0.18, peak_at=0.45):
    """Airy filtered-noise pass with a doppler-ish pitch sweep (rise then fall) and pan travel."""
    n = int((dur_s + tail) * SR); t = tt(n); u = np.clip(t / dur_s, 0, 1.6)
    chans = []
    for ch in range(2):
        x = noise(n)
        if doppler:
            sw = np.where(u < peak_at, u / peak_at, 1 - 0.55 * (u - peak_at) / (1 - peak_at + 1e-9))
            fc = f_lo * (f_hi / f_lo) ** np.clip(sw, 0, 1)
        else:
            fc = np.geomspace(f_lo, f_hi, n)
        y = swept_bp(x, fc, fc, q=0.9)
        y += 0.35 * hp(x, 6000) * 0.0 + 0.25 * swept_bp(noise(n), fc * 1.9, fc * 1.9, q=0.7)
        chans.append(y)
    env = np.where(u < peak_at, np.sin(np.clip(u / peak_at, 0, 1) * np.pi / 2) ** 1.6,
                   np.cos(np.clip((u - peak_at) / (1 - peak_at + 1e-9), 0, 1) * np.pi / 2) ** 1.4)
    env = np.where(u > 1, env[int(dur_s * SR)] * np.exp(-(t - dur_s) * 18) if False else env * np.exp(-np.maximum(t - dur_s, 0) * 22), env)
    st = np.vstack(chans) * env
    # pan travel L -> R (equal power), width scaled
    pan = (np.clip(u, 0, 1) * 2 - 1) * 0.7 * wide
    a = (pan + 1) * np.pi / 4
    st[0] *= np.cos(a) * 1.414; st[1] *= np.sin(a) * 1.414
    return st * 0.55

def riser_mech(dur_s):
    """Lens rises from the centre spot: servo whine (pitch rising, FM flutter) + gear ticks + low riser."""
    n = int(dur_s * SR); t = tt(n); u = t / dur_s
    f = 70 * (240 / 70) ** u ** 1.3
    flutter = 1 + 0.025 * np.sin(2 * np.pi * (9 + 18 * u) * t)
    servo = sum(np.sin(2 * np.pi * np.cumsum(f * h * flutter) / SR) / h ** 1.3 for h in (1, 2, 3, 5)) * 0.25
    servo = lp(servo, 2600)
    gear_rate = 14 + 46 * u
    gear = (np.sin(2 * np.pi * np.cumsum(gear_rate) / SR) > 0.93).astype(float)
    gear = hp(lp(np.convolve(gear, np.hanning(24), "same") * 1.0, 6000), 1200) * 0.0 + \
           bp(noise(n), 1800, 5200) * np.convolve(gear, np.hanning(60), "same") * 0.6
    rn = swept_bp(noise(n), np.geomspace(180, 3800, n), None, q=0.8) * 0.8
    base = np.sin(2 * np.pi * np.cumsum(np.geomspace(38, 95, n)) / SR) * 0.5
    env = (0.06 + 0.94 * u ** 1.8)
    out = (servo * 1.0 + gear * 0.7 + rn * 0.55 + base) * env
    out *= np.minimum(1, (n - np.arange(n)) / (0.03 * SR))     # soft release into the dive
    return np.vstack([out, np.roll(out, int(0.0004 * SR))]) * 0.7

def iris_ratchet(dur_s):
    """Fine mechanical ratchet: tiny ticks, interval 110 ms -> 16 ms, rising level and pitch."""
    n = int((dur_s + 0.05) * SR); out = np.zeros(n)
    times, tcur, i = [], 0.0, 0
    while tcur < dur_s - 0.02:
        times.append(tcur)
        u = tcur / dur_s
        tcur += 0.115 * (0.016 / 0.115) ** (u ** 0.85)
    for j, tm in enumerate(times):
        u = tm / dur_s; m = int(0.012 * SR); tq = tt(m)
        f0 = 3000 + 2200 * u
        c = (hp(noise(m), 3000 + 1500 * u) * ex(m, 900) * 0.8 + np.sin(2 * np.pi * f0 * tq) * ex(m, 650) * 0.45
             + np.sin(2 * np.pi * 420 * tq) * ex(m, 400) * 0.25)
        i0 = int(tm * SR)
        out[i0:i0 + m] += c * (0.35 + 0.65 * u ** 0.8)
    # faint blade-friction rustle that closes in
    u = np.linspace(0, 1, n)
    out += bp(noise(n), 2500, 7500) * (u ** 2.2) * 0.07
    return np.vstack([out, np.roll(out, 11)]) * 0.9

def shimmer(dur_s):
    """Soft high sparkle for the green glow: filtered air + sparse pentatonic pings, bell-shaped."""
    n = int((dur_s + 0.6) * SR); t = tt(n); u = np.clip(t / dur_s, 0, None)
    env = np.where(u < 1, np.sin(np.clip(u, 0, 1) * np.pi / 2) ** 1.5 * (1 - 0.35 * u), 0.65 * np.exp(-(t - dur_s) * 6.0))
    out = np.zeros((2, n))
    air = hp(noise(n), 5500) * 0.6, hp(noise(n), 5500) * 0.6
    for ch in range(2):
        out[ch] += lp(air[ch], 12500) * env * 0.35
    scale = np.array([1, 9 / 8, 5 / 4, 3 / 2, 5 / 3]) * 2093.0       # C7 pentatonic
    for _ in range(26):
        tm = rng.uniform(0, dur_s * 1.05); f = rng.choice(scale) * rng.choice([1, 1, 2])
        m = int(0.5 * SR); tq = tt(m); i0 = int(tm * SR)
        ping = np.sin(2 * np.pi * f * tq) * ex(m, rng.uniform(9, 16)) * 0.14
        ping *= env[min(i0, n - 1)]
        p = rng.uniform(-0.8, 0.8); gl, gr = pan_gains(p)
        e = min(m, n - i0)
        out[0, i0:i0 + e] += ping[:e] * gl; out[1, i0:i0 + e] += ping[:e] * gr
    return out * 0.8

def sparkle_hit():
    """Airy sparkle layered on the logo hit."""
    n = int(1.1 * SR); t = tt(n); out = np.zeros((2, n))
    for ch in range(2):
        out[ch] += hp(noise(n), 7000) * ex(n, 7) * 0.22 * np.minimum(1, t / 0.01)
    for f, dl, g in [(4186, .004, .18), (6272, .018, .13), (7902, .034, .1), (5588, .06, .07), (9397, .09, .05)]:
        i0 = int(dl * SR); m = n - i0
        pg = np.sin(2 * np.pi * f * tt(m)) * ex(m, 8) * g
        for ch, w in ((0, 1 - dl * 4), (1, 1 + dl * 4)):
            out[ch, i0:] += pg * w
    return out

def tick_soft(f=1900):
    n = int(0.05 * SR); t = tt(n)
    x = (np.sin(2 * np.pi * f * t) * ex(n, 520) * 0.5 + bp(noise(n), 1500, 6000) * ex(n, 700) * 0.6
         + np.sin(2 * np.pi * 310 * t) * ex(n, 260) * 0.25)
    return x * 0.7


# ------------------------------------------------------------------ ambience
def pink(n):
    X = np.fft.rfft(noise(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = f[1]
    return np.fft.irfft(X / np.sqrt(f), n)

def slow_mod(n, f_hi, depth, seed_off=0):
    m = lp(noise(n), f_hi, 2); m = m / (np.std(m) + 1e-12)
    return np.clip(1 + depth * m, 0.05, None)

def stadium_bed(n):
    out = []
    for ch in range(2):
        p = lp(pink(n), 2500, 2); p /= np.std(p)
        murmur = 0
        for lo, hi, fm, dp in [(180, 420, 0.23, .45), (350, 900, 0.37, .5), (700, 1700, 0.6, .55), (1300, 2600, 0.9, .5)]:
            murmur = murmur + bp(noise(n), lo, hi) * slow_mod(n, fm, dp)
        murmur = murmur / (np.std(murmur) + 1e-12)
        wind = lp(noise(n), 160, 2) * slow_mod(n, 0.12, 0.6); wind /= (np.std(wind) + 1e-12)
        swell = 1 + 0.18 * np.sin(2 * np.pi * (0.05 + 0.01 * ch) * np.arange(n) / SR + ch)
        out.append((p * 0.55 + murmur * 0.5 + wind * 0.45) * swell)
    return np.vstack(out)

def flood_hum(n, steps):
    """50 Hz + harmonics, two slightly detuned sets (slow beating); level steps with each floodlight bank."""
    t = tt(n); out = []
    for ch in range(2):
        d = (0.0, 0.31)[ch]; x = 0
        for h, g in [(1, .6), (2, 1.0), (3, .5), (4, .38), (5, .22), (6, .16), (8, .08)]:
            x = x + g * (np.sin(2 * np.pi * (50 * h) * t + h * 0.7 * ch) +
                         np.sin(2 * np.pi * (50.4 + d * 0.1) * h * t + h * 1.3) * 0.8)
        x = x * (1 + 0.04 * np.sin(2 * np.pi * 0.13 * t + ch))
        x += lp(noise(n), 700) * 0.08 * np.sqrt(np.mean(x ** 2))      # ballast buzz grit
        out.append(x)
    x = np.vstack(out)
    # level envelope: steps at each flood_on, smoothed over 0.5 s; fade to 0 around the cut
    g = np.zeros(n)
    for (fr, lvl) in steps:
        g[int(fr * FR):] = lvl
    g[int(742 * FR):] = np.interp(np.arange(n - int(742 * FR)), [0, 8 * FR], [g[int(742 * FR)], 0]) if True else 0
    g[int(750 * FR):] = 0
    g = uniform_filter1d(g, int(0.5 * SR))
    # first-on fade: pre-ramp 1.2 s
    return x * g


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
    b = v.reshape(-1).astype("<i4").tobytes()
    raw = np.frombuffer(b, dtype=np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(raw)

def true_peak_limit(x, ceil_db, look=0.004, smooth=0.003):
    ceil = 10 ** (ceil_db / 20)
    pk = np.max(np.abs(resample_poly(x, 4, 1, axis=1)), axis=0)
    pk = pk.reshape(-1, 4).max(1) if len(pk) == 4 * x.shape[1] else pk[::4]
    g = np.minimum(1, ceil / np.maximum(pk, 1e-9))
    g = minimum_filter1d(g, int(look * SR) | 1)
    g = uniform_filter1d(g, int(smooth * SR) | 1)
    g = np.minimum(g, uniform_filter1d(np.minimum(1, ceil / np.maximum(pk, 1e-9)), 3))
    return x * g

def master_chain(x):
    y = sosfilt(sos_("low", 15500, 2), x, axis=1)
    return y

def detect_onset(sig, start_idx, transient):
    """First sample where the 0.5 ms envelope crosses a threshold; returns absolute index."""
    env = uniform_filter1d(np.abs(sig), int(0.0005 * SR) | 1)
    if transient:
        w = env[: int(0.08 * SR)]; thr = 0.12 * w.max()
    else:
        thr = 10 ** (-40 / 20) * env.max()
    i = int(np.argmax(env > thr))
    return start_idx + i


# ------------------------------------------------------------------ build
def build():
    cues = TL["sfx_cues"]
    floods = [c["t"] for c in cues if c["kind"] == "flood_on"]
    pitches = [1.0, 1.09, 0.93, 1.16]
    pans = [-0.45, 0.45, -0.3, 0.3]
    fi = 0
    for c in cues:
        k, t = c["kind"], c["t"]
        if k == "flood_on":
            place("hits", clunk(pitches[fi]), t, 0.50, pans[fi], kind=k)
            place("shutters", shutter(0.8), t, 0.20, -pans[fi] * 0.6, kind=k + "+shutter")
            fi += 1
        elif k == "shutter":
            place("shutters", shutter(1.0), t, 0.30, float(rng.uniform(-0.18, 0.18)), kind=k)
        elif k == "shutter_big":
            place("shutters", shutter(1.8), t, 0.62, 0.0, kind=k)
        elif k == "whoosh":
            place("whooshes", whoosh(c["dur"] / FPS, wide=0.9, f_lo=700, f_hi=6200, peak_at=0.4), t, 0.30,
                  -0.3, kind=k, transient=False, pre_frames=1.5)
        elif k == "whoosh_long":
            dur = c["dur"] / FPS
            hi = 4200 if t < 400 else 6800
            place("whooshes", whoosh(dur, wide=1.0, f_lo=450, f_hi=hi, peak_at=0.55 if t > 600 else 0.5), t,
                  0.34 if t > 600 else 0.28, 0.0, kind=k, transient=False, pre_frames=1.5)
        elif k == "low_hit":
            place("hits", low_hit(0.5, tail=0.75, k=6.2, length=1.5), t, 0.46, 0.0, kind=k)
        elif k == "riser_mech":
            place("whooshes", riser_mech(c["dur"] / FPS), t, 0.34, 0.0, kind=k, transient=False, pre_frames=1.5)
        elif k == "iris_ratchet":
            place("shutters", iris_ratchet(c["dur"] / FPS), t, 0.26, 0.0, kind=k, transient=True)
        elif k == "logo_hit":
            place("hits", low_hit(1.0, tail=0.8, k=5.2, bright=1.0, length=1.9), t, 1.0, 0.0, kind=k)
            place("hits", sparkle_hit(), t, 0.42, 0.0, kind="logo_sparkle", transient=False)
        elif k == "shimmer":
            place("hits", shimmer(c["dur"] / FPS), t, 0.17, 0.0, kind=k, transient=False, pre_frames=1.5)
        elif k == "tick_soft":
            place("hits", tick_soft(1900 if t < 810 else 2300), t, 0.6, 0.1 if t < 820 else -0.1, kind=k)
        # hum_start handled in ambience

    # pre-hit pull-down on all non-ambience stems (shutter_big itself exempt): 742 click, then ~0.25 s near-silence
    d = np.ones(N)
    s0 = int(742 * FR + 0.075 * SR); s1 = s0 + int(0.02 * SR)
    e1 = int(750 * FR) - int(0.006 * SR); e0 = e1 - int(0.004 * SR)
    d[s0:s1] = np.linspace(1, 0.015, s1 - s0)
    d[s1:e0] = 0.015
    d[e0:e1] = np.linspace(0.015, 1, e1 - e0)
    # keep shutter_big out of the duck by rendering its own copy un-ducked
    big_idx = [p for p in PLACED if p[0] == "shutter_big"][0]
    for st in ("hits", "whooshes", "shutters"):
        STEMS[st] *= d
    # re-add shutter_big un-ducked tail (short): restore only its own signal over the duck window
    # (its own tail is already <-40 dB by 120 ms; add it back only where the duck would cut it)
    big = big_idx[3]; t0 = big_idx[4]
    seg = slice(s0, e1)
    restore = np.zeros(N); restore[t0:t0 + len(big)] = big
    pan_l, pan_r = 1.0, 1.0
    STEMS["shutters"][0, seg] += restore[seg] * (1 - d[seg]) * 0.5 * 1.0
    STEMS["shutters"][1, seg] += restore[seg] * (1 - d[seg]) * 0.5 * 1.0

    # ambience: bed (never silent) + hum
    bed = stadium_bed(N)
    bdg = np.ones(N)
    h0 = s0; h1 = s1
    bdg[h0:h1] = np.linspace(1, 0.18, h1 - h0)
    bdg[h1:int(750 * FR)] = 0.18
    r0 = int(750 * FR); r1 = r0 + int(0.7 * SR)
    bdg[r0:r1] = np.linspace(0.18, 0.75, r1 - r0)
    bdg[r1:] = 0.75
    bed *= bdg
    hum_steps = [(f, l) for f, l in zip(floods, [0.35, 0.6, 0.82, 1.0])]
    hum = flood_hum(N, hum_steps)
    return bed, hum


def main():
    bed, hum = build()
    tmp = HERE / ".tmp_measure.wav"
    # set bed to BED_LUFS (measured), hum 1 dB over it
    def trim(x): return x[:, :NS]
    for _ in range(3):
        write24(tmp, trim(bed)); b = lufs(tmp)[0]
        bed *= 10 ** ((BED_LUFS - b) / 20)
        if abs(b - BED_LUFS) < 0.1: break
    write24(tmp, trim(hum)); hm = lufs(tmp)[0]
    hum *= 10 ** ((BED_LUFS + 1.0 - hm) / 20)
    amb = bed + hum
    sfx = STEMS["hits"] + STEMS["shutters"] + STEMS["whooshes"]

    def render(g):
        x = master_chain(amb + g * sfx)
        x = true_peak_limit(x, TP_CEIL - 0.25)
        x = x[:, :NS].copy()
        x[:, -int(0.02 * SR):] *= np.linspace(1, 0.0, int(0.02 * SR))[None, :] * 0.5 + 0.5
        return x
    g = 1.0; hist = []
    for it in range(8):
        x = render(g); write24(tmp, x); I, LRA, TP = lufs(tmp)
        hist.append((g, I, TP))
        if abs(I - TARGET_LUFS) < 0.08: break
        g *= 10 ** ((TARGET_LUFS - I) / 20) ** 1.0
    tmp.unlink()
    gain = g
    mix = render(gain)
    write24(HERE / "sfx_mix.wav", mix)
    # stems share the same chain (lowpass, gain, same limiter gain not applied except overall mix) -> stems at mix scale
    names = {"stem_ambience_hum": amb, "stem_hits": gain * STEMS["hits"], "stem_shutters": gain * STEMS["shutters"],
             "stem_whooshes": gain * STEMS["whooshes"]}
    for nme, x in names.items():
        write24(HERE / f"{nme}.wav", master_chain(x)[:, :NS])

    I, LRA, TP = lufs(HERE / "sfx_mix.wav")
    with wave.open(str(HERE / "sfx_mix.wav")) as w:
        nfr, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
    spk = 20 * np.log10(np.max(np.abs(mix)) + 1e-12)
    print(f"\nmix: {nfr} frames @ {sr} Hz, {ch} ch, {sw*8}-bit -> {nfr/sr:.6f} s")
    print(f"integrated {I:.2f} LUFS  LRA {LRA:.1f} LU  true peak {TP:.2f} dBTP  sample peak {spk:.2f} dBFS  (SFX gain {20*np.log10(gain):+.1f} dB)")
    for stem in ("amb",):
        pass
    write24(HERE / ".tmp_a.wav", mix[:, :0] if False else bed[:, :NS] * 1.0)
    bl = lufs(HERE / ".tmp_a.wav")[0]; (HERE / ".tmp_a.wav").unlink()
    print(f"ambience bed alone: {bl:.1f} LUFS")
    # silence check: min 50 ms RMS over whole file
    w50 = int(0.05 * SR)
    rms = np.sqrt(uniform_filter1d(mix.mean(0) ** 2, w50))[w50:-w50]
    print(f"min 50 ms RMS: {20*np.log10(rms.min()+1e-12):.1f} dBFS (never digital silence)")
    mixm = mix.mean(0)
    # near-silence window before logo hit
    a, b = int((742 * FR) + 0.09 * SR), int(750 * FR) - int(0.01 * SR)
    pre = 20 * np.log10(np.sqrt(np.mean(mixm[a:b] ** 2)) + 1e-12)
    hitw = 20 * np.log10(np.sqrt(np.mean(mixm[int(750 * FR):int(750 * FR) + int(0.25 * SR)] ** 2)))
    print(f"pre-hit window 742f+90ms..750f RMS {pre:.1f} dBFS vs first 250 ms of logo_hit {hitw:.1f} dBFS")

    print("\ncue            frame  target_s  onset_s  delta_ms  delta_fr  method")
    print("-" * 78)
    for kind, fr, stem, sig, t0, tr in PLACED:
        if kind in ("logo_sparkle",): continue
        # transient cues: detect on the final mix around the cue (exact placement); soft: isolated signal start (-40 dB)
        tgt = fr / FPS
        if tr:
            lo = int(t0 - 0.01 * SR); lo = max(lo, 0)
            seg = mixm[lo: t0 + int(0.12 * SR)]
            # local onset on the mix: derivative-style first crossing
            env = uniform_filter1d(np.abs(seg), int(0.0005 * SR) | 1)
            base = np.median(env[: int(0.012 * SR)]) if t0 - lo > 0.012 * SR else 0
            pk = env[: int(0.06 * SR)].max()
            thr = max(0.2 * pk, 4 * base)
            i = int(np.argmax(env > thr)); on = (lo + i) / SR; meth = "mix"
        else:
            on = detect_onset(sig, t0, False) / SR; meth = "start -40dB (soft)"
        print(f"{kind:<14} {fr:>5}  {tgt:8.4f} {on:8.4f}  {1000*(on-tgt):+7.1f}  {(on-tgt)*FPS:+7.2f}  {meth}")


if __name__ == "__main__":
    main()
