"""Mix the film's sound from src/timeline.json. No music: ElevenLabs sound effects, a beat
built from ElevenLabs one-shots (kick, clap, hat), and optionally the ElevenLabs voiceover.

    python3 scripts/mix.py            -> out/audio/mix_sfx.wav, out/audio/mix_vo.wav

Every cue is placed on a timeline second, the same numbers the picture reads, so sound and
picture can't drift. Loudness is normalised on export (scripts/export.sh).
"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "src" / "timeline.json").read_text())
T = TL["t"]
SR = 48000
DUR = TL["duration"] + 0.5
N = int(DUR * SR)
SRC = ROOT / "sfx-src"


def decode(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


_cache = {}


def sample(name, max_len=None):
    """Load a one-shot, cut its lead-in so the transient sits on the cue, peak-normalise."""
    key = (name, max_len)
    if key in _cache:
        return _cache[key]
    x = decode(SRC / f"{name}.mp3")
    a = np.abs(x)
    start = max(0, int(np.argmax(a > a.max() * 0.08)) - int(0.003 * SR))
    x = x[start:]
    if max_len:
        n = int(max_len * SR)
        x = x[:n].copy()
        fade = min(len(x), int(0.03 * SR))
        x[-fade:] *= np.linspace(1, 0, fade)
    x = x / (np.abs(x).max() + 1e-9)
    _cache[key] = x
    return x


def resample(x, rate):
    if rate == 1.0:
        return x
    idx = np.arange(0, len(x) - 1, rate)
    return np.interp(idx, np.arange(len(x)), x)


class Bus:
    def __init__(self):
        self.L = np.zeros(N)
        self.R = np.zeros(N)

    def add(self, sig, t, db=0.0, pan=0.0):
        i = int(round(t * SR))
        if i >= N:
            return
        s = sig[: N - i] * (10 ** (db / 20))
        lg, rg = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
        self.L[i : i + len(s)] += s * lg
        self.R[i : i + len(s)] += s * rg


sfx, beat, vo = Bus(), Bus(), Bus()


def cue(name, t, db=0.0, pan=0.0, rate=1.0, max_len=None):
    sfx.add(resample(sample(name, max_len), rate), t, db, pan)


# ------------------------------------------------------------------ effects, one per visual change
cue("phone_shutter", 0.0, -3)  # frame one: the phone snap
cue("swipe_tick", T["swipe1"], -10, 0.3, max_len=0.18)
cue("swipe_tick", T["swipe2"], -10, 0.3, max_len=0.18)
cue("riser", T["flip"] - 1.0, -10)  # ends abruptly on the flip
cue("shutter", T["flip"], 0)
cue("focus_whoomp", T["flip"], -5)
for b in T["burst"]:
    cue("shutter", b, -2)
cue("whoosh", T["s3"], -11)
cue("hat", T["q"], -15)
cue("hat", T["q"] + 0.4, -15)
cue("strike", T["strike"], -5)
cue("whoosh", T["priceIn"], -13)

# odometer ticks: one per ones-digit change, from the same easing the picture uses
last, prev_t = 0, -1.0
for k in range(int((T["land1"] - T["spinFrom"]) * SR / 64)):
    t = T["spinFrom"] + k * 64 / SR
    x = min(1.0, (t - T["spinFrom"]) / (T["land1"] - T["spinFrom"]))
    v = int(35 * (1 - (1 - x) ** 3))
    if v != last and t - prev_t > 0.032:
        cue("digit_tick", t, -13, 0.15, max_len=0.07)
        prev_t = t
    last = v
cue("price_hit", T["land1"], -3)
cue("hat", T["audience"], -17)

cue("whoosh", T["s4"], -9)
for i in range(len("football")):
    cue("key_tap", T["typeStart"] + i * 0.075, -13, 0.2, rate=1 + 0.03 * (i % 3), max_len=0.1)
for i, c in enumerate(T["cards"]):
    cue("card_pop", c, -10, 0.15, rate=1 + 0.05 * i)
cue("ui_tap", T["tapCard"], -7, 0.2)
cue("whoosh", T["profile"], -17)
cue("ui_tap", T["tapPkg"], -7, 0.2)
cue("ui_tap", T["tapDate"], -7, 0.1)
cue("ui_tap", T["tapReq"], -7, 0.2)
cue("card_pop", T["tapReq"] + 0.06, -15)
cue("notif", T["notif"], -6)
cue("whoosh", T["sheet"], -15)
cue("ui_tap", T["tapPay"], -7, 0.2)
cue("pay_chime", T["paid"], -5)

cue("whoosh", T["s5"], -13)
cue("chat_pop", T["msg"], -8, -0.1)
for i, tt in enumerate(T["tiles"]):
    cue("chat_pop", tt, -10, -0.1, rate=1 + 0.06 * (i + 1))
cue("chat_pop", T["reply"], -10, -0.1, rate=0.94)
for r in T["reacts"]:
    cue("card_pop", r, -12, 0.1, rate=1.15)
cue("focus_whoomp", T["wall"], -4)
cue("crowd", T["wall"], -9)

cue("shutter", T["s6"], -1)
cue("sub_hit", T["logo"], -2)
cue("ui_tap", T["cta1"], -11)
cue("key_tap", T["cta2"], -16, max_len=0.1)
cue("hat", T["free"], -17)
cue("hat", T["send"], -17)

# ------------------------------------------------------------------ the beat (120 BPM, no melody)
kick, clap, hat = sample("kick", 0.45), sample("clap", 0.3), sample("hat", 0.12)
# cold open: a low sideline crowd and a heartbeat kick, so the first seconds are never silent
bed = sample("crowd")[: int(3.55 * SR)].copy()
bed[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))
beat.add(bed, 0.02, -15)
for t in (1.0, 2.0, 3.0):
    beat.add(kick, t, -15)
for t in (T["q"], T["q"] + 1.0, T["land1"] + 1.0):
    beat.add(kick, t, -10)
groove_end = T["wall"] - 0.5  # one bar of silence before the wall lands
t = 12.0
while t < groove_end:
    beat.add(kick, t, -9)
    beat.add(clap, t + 0.5, -13, 0.1)
    step = 0.125 if t >= T["s5"] else 0.25  # hats double up into the peak
    h = t + step
    while h < t + 1.0 - 1e-6:
        if abs((h - t) - 0.5) > 1e-6:
            beat.add(hat, h, -21 if step == 0.25 else -24, 0.35)
        h += step
    t += 1.0
beat.add(kick, T["wall"], -5)
t = T["wall"] + 0.5
while t < T["s6"] - 0.2:
    beat.add(kick, t, -9)
    if round((t - T["wall"]) / 0.5) % 2 == 1:
        beat.add(clap, t, -12, 0.1)
    beat.add(hat, t + 0.25, -21, 0.35)
    t += 0.5
for t in (27.0, 28.0, 29.0, 30.0):
    beat.add(kick, t, -13)

# ------------------------------------------------------------------ voiceover
take = decode(SRC / "vo_take1.mp3")
take = take / (np.abs(take).max() + 1e-9)
for seg in TL["vo"]:
    a, b = (int(s * SR) for s in seg["src"])
    piece = take[a:b].copy()
    f = int(0.012 * SR)
    piece[:f] *= np.linspace(0, 1, f)
    piece[-f:] *= np.linspace(1, 0, f)
    vo.add(piece, seg["at"], -1.5)


def env_follow(x, release=0.25, block=64):
    """Peak envelope: instant attack, exponential release, computed per block."""
    a = np.abs(x)
    nb = len(a) // block + 1
    peaks = np.array([a[i * block : (i + 1) * block].max() if i * block < len(a) else 0 for i in range(nb)])
    k = np.exp(-block / (release * SR))
    e, env = 0.0, np.zeros(nb)
    for i, m in enumerate(peaks):
        e = m if m > e else e * k
        env[i] = e
    return np.repeat(env, block)[: len(a)]


def write(path, L, R):
    peak = max(np.abs(L).max(), np.abs(R).max())
    L, R = L / peak * 0.89, R / peak * 0.89
    pcm = (np.stack([L, R], 1) * 32767).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(path, f"{len(L) / SR:.2f}s")


out = ROOT / "out" / "audio"
# SFX-only cut: the beat sits a little higher since nothing talks over it
write(out / "mix_sfx.wav", sfx.L + beat.L * 1.12, sfx.R + beat.R * 1.12)
# VO cut: duck the beat (up to -9 dB) and the effects (up to -4 dB) under the voice
d = env_follow((vo.L + vo.R) / 2)
d = np.clip(d / 0.35, 0, 1)
gb, gs = 10 ** (-9 * d / 20), 10 ** (-4 * d / 20)
write(out / "mix_vo.wav", sfx.L * gs + beat.L * gb + vo.L, sfx.R * gs + beat.R * gb + vo.R)
