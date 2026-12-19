"""Build the beats + SFX track for the Ozen Flow film: public/audio/mix_sfx.wav

Every sound is an ElevenLabs one-shot (sfx-src/*.mp3), trimmed to its onset and placed on a
frame-exact time, so picture and sound cannot drift. No music: the groove is kick, snare and hat
one-shots only. Scene cues are written in scene seconds and mapped to film seconds through the
same warp table the picture uses (src/timeline.json).
"""
import json
import subprocess
from pathlib import Path

import numpy as np
import pyloudnorm as pyln

ROOT = Path(__file__).resolve().parent.parent
T = json.loads((ROOT / "src/timeline.json").read_text())
SR = 48000
DUR = T["duration"]
N = int(DUR * SR)
W = T["warp"]


def film(scene):
    for (f0, s0), (f1, s1) in zip(W, W[1:]):
        if scene <= s1:
            return f0 + (scene - s0) / (s1 - s0) * (f1 - f0)
    return W[-1][0]


def load(name):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(ROOT / f"sfx-src/{name}.mp3"), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
        capture_output=True,
        check=True,
    ).stdout
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    peak = np.abs(x).max() or 1.0
    on = np.argmax(np.abs(x).max(axis=1) > 0.03 * peak)  # trim to the onset
    x = x[max(0, on - int(0.003 * SR)) :] / peak
    fade = min(len(x), int(0.02 * SR))
    x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return x


S = {p.stem: load(p.stem) for p in (ROOT / "sfx-src").glob("*.mp3")}
mix = np.zeros((N, 2))


def place(name, t_film, gain_db=0.0, pan=0.0, pre=0.0, cut=None):
    """pre: seconds of the sound that land before t (for risers/sucks that should END on t)."""
    x = S[name]
    if cut:
        x = x[: int(cut * SR)].copy()
        f = min(len(x), int(0.03 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(round((t_film - pre) * SR))
    g = 10 ** (gain_db / 20)
    lg, rg = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    a, b = max(0, i), min(N, i + len(x))
    if b <= a:
        return
    seg = x[a - i : b - i]
    mix[a:b, 0] += seg[:, 0] * g * lg
    mix[a:b, 1] += seg[:, 1] * g * rg


sc = lambda name, t_scene, *a, **k: place(name, film(t_scene), *a, **k)  # noqa: E731

# ---------------------------------------------------------------- groove (scene clock, 8ths = 0.5 s)
for bar in (3.0, 7.0, 11.0, 15.0):
    for u in range(8):
        t = bar + u * 0.5
        if t >= 19.25:
            break
        if u in (0, 3, 6):
            sc("kick", t, -3)
        if u == 4:
            sc("snare", t, -7)
        if u % 2 == 1:
            sc("hat", t, -17, pan=0.25)
# accents on each service change
for t in (10.0, 12.5, 15.0, 17.5):
    sc("kick", t, -2)

# ---------------------------------------------------------------- 0–3 s: feed
place("whoosh", 0.0, -4, cut=0.45)
sc("whoosh", 0.55, -10, pan=0.3, cut=0.4)
sc("thud", 1.25, -2)
sc("kick", 1.25, -2)
sc("bloom", 1.25, -8)
sc("tick", 1.4, -8, pan=-0.3)
sc("tick", 1.65, -8, pan=-0.3)
sc("swish", 2.25, -7)

# ---------------------------------------------------------------- 3–10 s: build
for i, t in enumerate((3.08, 3.33, 3.58)):
    sc("pop", t, -6, pan=(0.1, 0.5, 0.3)[i])
sc("zip", 4.3, -8, pan=0.3)
sc("chime", 4.86, -11, pan=0.2)
sc("swish", 4.9, -9)
sc("pop", 5.0, -8)
for i in range(0, 8, 2):
    sc("tick", 5.18 + i * 0.06, -14, pan=0.2 + i * 0.05)
sc("zip", 5.9, -12, pan=0.3)
sc("pop", 6.65, -10, pan=0.5)
sc("swish", 7.0, -7)
sc("click", 8.1, -2, pan=0.2)
sc("pulse", 8.12, -9)
sc("chime", 8.42, -13)
sc("swish", 9.5, -8)

# ---------------------------------------------------------------- 10–19 s: services
sc("tick", 10.75, -8)
sc("pop", 11.1, -10)
sc("swish", 11.75, -10)
sc("swish", 12.3, -8)
sc("whoosh", 12.6, -12, cut=0.4)
sc("pop", 13.72, -6)
sc("plane", 14.3, -8, pan=0.5)
sc("swish", 14.8, -8)
sc("click", 15.1, -8)
for i in range(3):
    sc("tick", 15.5 + i * 0.12, -12)
for i, t in enumerate((17.55, 17.8, 18.05)):
    sc("pop", t, -5, pan=(-0.3, 0.0, 0.3)[i])

# ---------------------------------------------------------------- montage: quarter-beat cuts, riser, implode
m0, m1 = T["montage"]
for k in range(6):
    place("kick", m0 + 0.25 * k, -3 if k % 2 == 0 else -5)
    place("hat", m0 + 0.25 * k + 0.125, -15, pan=0.3)
place("snare", m0 + 0.5, -8)
place("snare", m0 + 1.0, -8)
place("riser", m1, -6, pre=1.7)
place("suck", m1, -4, pre=0.32)

# ---------------------------------------------------------------- peak + end
sc("impact", 20.0, 0)
sc("bloom", 20.5, -12)
sc("swish", 20.9, -12)
sc("metal", 21.5, -6, pan=-0.2)
sc("metal", 21.75, -6, pan=0.2)
sc("whoosh", 22.0, -12, cut=0.45)
sc("glint", 22.95, -5)
sc("sub", 23.35, -6)
sc("tick", 23.6, -12)
sc("whoosh", 25.95, -12, cut=0.45)
sc("kick", 26.35, -5)
sc("sub", 26.35, -9)
sc("pop", 27.05, -8)
# a lighter groove under the lockup and end card, so the ending never sits in silence (film clock, 120 BPM)
for k in range(12):
    t = 18.24 + 0.5 * k
    if t >= T["loopAt"] - 0.05:
        break
    if k % 2 == 0:
        place("kick", t, -9)
    else:
        place("hat", t, -19, pan=0.25)
    if k % 4 == 3:
        place("snare", t, -14)
    place("hat", t + 0.25, -23, pan=-0.25)
# loop tail: the feed's scroll whoosh restarts so the seam is seamless
place("whoosh", T["loopAt"], -4, cut=0.25)

# ---------------------------------------------------------------- master: loudness, then a soft limiter
meter = pyln.Meter(SR)
lufs = meter.integrated_loudness(mix)
ceiling = 10 ** (-1.5 / 20)
dry = mix.copy()
gain = 10 ** ((-14.0 - lufs) / 20)
for _ in range(4):  # the limiter costs loudness, so re-aim a few times
    mix = np.tanh(dry * gain / ceiling) * ceiling
    gain *= 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
print(f"loudness in {lufs:.1f} LUFS -> {meter.integrated_loudness(mix):.1f} LUFS, peak {20*np.log10(np.abs(mix).max()):.1f} dBFS")

out = ROOT / "public/audio/mix_sfx.wav"
pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
import wave

with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(out)
