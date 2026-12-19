"""Build both soundtracks for the Ozen Flow film:

  public/audio/mix_sfx.wav   beats + SFX
  public/audio/mix_vo.wav    the same bed, ducked under an ElevenLabs voiceover

Every sound is an ElevenLabs one-shot (sfx-src/v2/*.mp3, the cleanest of three takes each), trimmed to
its onset, filtered, and placed on a frame-exact time. Scene cues are written in scene seconds and
mapped to film seconds through the same warp table the picture uses (src/timeline.json).

The mix is circular: anything that runs past the end wraps to the start, so the loop seam has
no gap and the final flick whoosh carries straight into frame 1.
"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = Path(__file__).resolve().parent.parent
T = json.loads((ROOT / "src/timeline.json").read_text())
SR = 48000
DUR = T["duration"]
N = int(round(DUR * SR))
W = T["warp"]
rng = np.random.default_rng(7)


def film(scene):
    for (f0, s0), (f1, s1) in zip(W, W[1:]):
        if scene <= s1:
            return f0 + (scene - s0) / (s1 - s0) * (f1 - f0)
    return W[-1][0]


def decode(path, tempo=1.0):
    args = ["ffmpeg", "-v", "error", "-i", str(path)]
    if tempo != 1.0:
        args += ["-af", f"atempo={tempo}"]
    raw = subprocess.run(args + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def filt(x, hp=None, lp=None):
    if hp:
        x = sosfilt(butter(2, hp, "highpass", fs=SR, output="sos"), x, axis=0)
    if lp:
        x = sosfilt(butter(2, lp, "lowpass", fs=SR, output="sos"), x, axis=0)
    return x


def prep(x, hp=30, lp=None, floor_db=-54, on=0.03):
    """Onset trim, filter, normalise, and cut the tail where it falls into the noise floor."""
    x = filt(x, hp, lp)
    mono = np.abs(x).max(axis=1)
    peak = mono.max() or 1.0
    start = np.argmax(mono > on * peak)
    x = x[max(0, start - int(0.002 * SR)) :] / peak
    env = np.sqrt(np.convolve((x**2).mean(axis=1), np.ones(480) / 480, "same"))
    alive = np.where(env > env.max() * 10 ** (floor_db / 20))[0]
    end = min(len(x), alive[-1] + int(0.01 * SR)) if len(alive) else len(x)
    x = x[:end].copy()
    f = min(len(x), int(0.025 * SR))
    x[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
    x[: int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))[:, None]
    return x


# the chosen take of each sound, and how it is shaped (see the spectrogram review in BEAT-PLAN.md)
PICK = {
    "kick": ("kick_0", dict(hp=28)),
    "hat": ("hat_2", dict(hp=400, lp=11000)),
    "clap": ("clap_1", dict(hp=180, lp=12000)),
    "whoosh": ("whoosh_1", dict(hp=60, lp=12000)),
    "whoosh2": ("whoosh_2", dict(hp=60, lp=12000)),
    "swish": ("swish_1", dict(hp=300, lp=10000)),
    "tap": ("tap_2", dict(hp=200, lp=12000)),
    "pluck": ("pluck_0", dict(hp=120, lp=12000)),
    "bloom": ("bloom_0", dict(hp=80)),
    "press": ("press_0", dict(hp=60, lp=12000)),
    "impact": ("impact_0", dict(hp=25)),
    "riser": ("riser_0", dict(hp=120, lp=12000, on=0.004)),
    "reverse": ("reverse_1", dict(hp=120, lp=12000, on=0.004)),
    "glint": ("glint_0", dict(hp=1500, lp=13000)),
    "metal": ("metaltap_0", dict(hp=150, lp=12000)),
    "sub": ("sub_1", dict(hp=25, lp=400)),
}
S = {k: prep(decode(ROOT / f"sfx-src/v2/{f}.mp3"), **kw) for k, (f, kw) in PICK.items()}
PEAK = {k: int(np.argmax(np.abs(x).max(axis=1))) / SR for k, x in S.items()}

# how much of each sound goes to the shared room (dB); low end stays dry so the beat stays tight
SEND = {"kick": None, "sub": None, "impact": -20, "hat": -22, "clap": -14, "pluck": -12, "tap": -13, "glint": -12, "metal": -12,
        "bloom": -14, "press": -18, "whoosh": -20, "whoosh2": -20, "swish": -18, "riser": -18, "reverse": -18}


def pitch(x, semis):
    """Resample to shift pitch (and length) by a number of semitones: a tuned pluck melody."""
    if not semis:
        return x
    k = 2 ** (semis / 12)
    idx = np.arange(0, len(x) - 1, k)
    i0 = idx.astype(int)
    fr = (idx - i0)[:, None]
    return x[i0] * (1 - fr) + x[i0 + 1] * fr


def new_bus():
    return np.zeros((N, 2)), np.zeros((N, 2))


dry, wet = new_bus()


def add(bus, x, i):
    """Circular add: what runs past the end wraps to the start (the film loops)."""
    for j in range(0, len(x), N):
        seg = x[j : j + N]
        a = (i + j) % N
        first = min(len(seg), N - a)
        bus[a : a + first] += seg[:first]
        if first < len(seg):
            bus[: len(seg) - first] += seg[first:]


def place(name, t, db=0.0, pan=0.0, at="onset", semis=0, cut=None, send=None):
    """at: 'onset' starts the sound on t, 'peak' lands its loudest moment on t, 'end' ends it on t."""
    x = pitch(S[name], semis)
    if cut:
        x = x[: int(cut * SR)].copy()
        f = min(len(x), int(0.03 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    off = {"onset": 0.0, "peak": PEAK[name] / 2 ** (semis / 12), "end": len(x) / SR}[at]
    i = int(round((t - off) * SR))
    g = 10 ** (db / 20)
    lg, rg = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    y = x * g * np.array([lg, rg])
    add(dry, y, i)
    s = SEND.get(name, -18) if send is None else send
    if s is not None:
        add(wet, y * 10 ** (s / 20), i)


sc = lambda name, t_scene, *a, **k: place(name, film(t_scene), *a, **k)  # noqa: E731

# ================================================================ cues
# ---------------------------------------------------------------- 0–3 s scene: feed
# the scroll whoosh is the loop flick (placed at the end, it wraps into frame 1); a second, softer
# air pass carries the scroll as it slows, and ticks mark the last posts going by
place("whoosh2", 0.12, -5, at="peak")
for i, t in enumerate((0.38, 0.62, 0.9)):
    place("tap", t, -19 + 2 * i, pan=0.35, semis=-2 * i)
sc("kick", 1.25, -5)  # the scroll lands on the hero card
sc("bloom", 1.24, -9)  # the card blooms into the Ozen arc
sc("swish", 1.4, -17, pan=-0.45)  # Static -> Motion
sc("whoosh", 2.62, -11, at="peak")  # the hero card grows to fill the frame

# ---------------------------------------------------------------- groove: scene 3 to 19.25, 8ths = 0.5 scene s
for bar in (3.0, 7.0, 11.0, 15.0):
    for u in range(8):
        t = bar + u * 0.5
        if t >= 19.2:
            break
        if u in (0, 3, 6):
            sc("kick", t, -4 if u == 0 else -6)
        if u == 4:
            sc("clap", t, -10)
        if u % 2 == 1:
            sc("hat", t, -20, pan=0.2)
        elif u in (2, 6):
            sc("hat", t, -26, pan=-0.2)
for t in (10.0, 12.5, 15.0, 17.5):  # each service lands on a kick
    sc("kick", t, -3)
    sc("sub", t, -16)

# ---------------------------------------------------------------- 3–10 s scene: build
for i, (t, n) in enumerate(((3.08, 0), (3.33, 4), (3.58, 7))):  # three nodes: a rising triad
    sc("pluck", t, -13, pan=(-0.35, 0.35, 0.0)[i], semis=n)
sc("swish", 4.3, -18, pan=0.3)  # the packet travels
sc("tap", 4.86, -12, semis=7)  # and arrives
sc("reverse", 4.98, -16, at="end")  # nodes collapse into the dashboard
for i in range(4):
    sc("tap", 5.18 + i * 0.06 * 2, -23, pan=0.15 + 0.1 * i, semis=2 * i)
sc("swish", 5.95, -19, pan=0.3)  # the line chart draws
sc("pluck", 6.65, -15, pan=0.3, semis=12)  # its end dot
sc("whoosh2", 7.12, -15, at="peak")  # dashboard morphs into the launch button
sc("press", 8.1, -4, pan=0.15)  # press
sc("sub", 8.1, -11)
sc("pluck", 8.42, -14, semis=7)  # Live
sc("whoosh", 9.85, -13, at="peak")  # the button opens into the frame

# ---------------------------------------------------------------- 10–19.25 s scene: services
sc("swish", 10.25, -20, pan=0.3)  # ring draws
sc("tap", 10.75, -13, pan=0.3)  # the square lands
sc("swish", 11.85, -19, pan=0.3)  # mark spins
sc("whoosh2", 12.45, -15, at="peak")  # square -> portrait
sc("pluck", 13.72, -12, pan=0.3, semis=12)  # like
sc("swish", 14.4, -14, pan=0.5)  # the post is sent
sc("whoosh2", 14.95, -15, at="peak")  # portrait -> widescreen
sc("press", 15.1, -12, pan=0.3)  # play
for i in range(3):
    sc("tap", 15.5 + i * 0.12, -22, pan=0.2 + 0.1 * i, semis=3 * i)
for i, (t, n) in enumerate(((17.55, 0), (17.8, 4), (18.05, 7))):  # three ad sizes
    sc("pluck", t, -12, pan=(-0.3, 0.05, 0.35)[i], semis=n)
sc("swish", 18.75, -19, pan=-0.5)  # the list leaves

# ---------------------------------------------------------------- montage: quarter-beat cuts, riser, implode
m0, m1 = T["montage"]
for k in range(7):
    t = m0 + 0.25 * k
    if t < m1 - 0.05:
        place("kick", t, -4 if k % 2 == 0 else -7)
        place("hat", t + 0.125, -19, pan=0.25)
place("clap", m0 + 0.5, -11)
place("clap", m0 + 1.0, -11)
place("riser", m1, -9, at="peak")
place("reverse", m1, -9, at="end")

# ---------------------------------------------------------------- peak + end card
sc("impact", 20.0, -1)  # the star is born
sc("bloom", 20.05, -15)
sc("swish", 20.95, -19)  # focus pull on the O
sc("bloom", 20.9, -13)  # a warm swell under the logo build, so the breath after the hit never goes empty
sc("metal", 21.5, -7, pan=-0.25)  # bar 1
sc("metal", 21.75, -7, pan=0.25, semis=2)  # bar 2
for k in range(4):  # hats only, carrying the pulse from the bars into the lockup
    place("hat", film(21.5) + 0.25 + 0.5 * k, -21, pan=0.25)
sc("whoosh", 22.42, -10, at="peak")  # the wordmark slides out
sc("reverse", 22.95, -11, at="end")  # air pulls in...
sc("glint", 22.95, -9)  # ...and the chrome catches the light
sc("sub", 23.35, -13)  # Flow
sc("tap", 23.62, -18, semis=5)  # tagline
sc("whoosh2", 26.1, -16, at="peak")  # lockup lifts
sc("kick", 26.35, -6)  # send line
sc("pluck", 27.05, -15, semis=7)  # url

# a lighter groove under the lockup and end card, so the ending never sits in silence (film clock, 120 BPM)
g0 = film(23.35)
k = 0
while True:
    t = g0 + 0.5 * k
    if t >= T["loopAt"] - 0.05:
        break
    if k % 2 == 0 and k > 0:
        place("kick", t, -7)
    if k % 4 == 2:
        place("clap", t, -14)
    place("hat", t + 0.25, -21, pan=0.25)
    k += 1

# the loop flick: the end card scrolls away and the feed scrolls in; this wraps into frame 1
place("riser", T["loopAt"] + 0.1, -12, at="peak")  # a breath in, then the flick
place("reverse", T["loopAt"] + 0.12, -6, at="end")
place("whoosh", T["loopAt"] + 0.17, -4, at="peak")
place("swish", T["loopAt"] + 0.02, -15)

# ================================================================ room + master
ir_len = int(1.3 * SR)
tt = np.arange(ir_len) / SR
ir = rng.standard_normal((ir_len, 2)) * np.exp(-tt / 0.32)[:, None]
ir = filt(ir, 250, 5500)
ir[: int(0.018 * SR)] = 0  # pre-delay
ir /= np.sqrt((ir**2).sum(axis=0))


def room(x):
    # circular convolution so the reverb tail wraps across the loop seam too
    y = np.stack([fftconvolve(x[:, c], ir[:, c]) for c in range(2)], axis=1)
    out = y[:N].copy()
    out[: len(y) - N] += y[N:]
    return out * 0.9


bed = dry + room(wet)
meter = pyln.Meter(SR)


def master(x, target=-14.0, ceiling_db=-1.5):
    ceiling = 10 ** (ceiling_db / 20)
    gain = 10 ** ((target - meter.integrated_loudness(x)) / 20)
    y = x
    for _ in range(5):  # the limiter costs loudness, so re-aim a few times
        y = np.tanh(x * gain / ceiling) * ceiling
        gain *= 10 ** ((target - meter.integrated_loudness(y)) / 20)
    return y


def write(x, name):
    out = ROOT / "public/audio" / name
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"{out.name}: {meter.integrated_loudness(x):.1f} LUFS, peak {20*np.log10(np.abs(x).max()):.1f} dBFS")


write(master(bed), "mix_sfx.wav")

# ================================================================ voiceover cut
# (line, take, film start, tempo). Each line starts as its words appear on screen.
VO = [
    ("static", 0, 0.02, 1.18),
    ("motion", 0, 1.30, 1.18),
    ("explain", 0, film(3.0) + 0.03, 1.0),
    ("show", 1, film(5.0) + 0.03, 1.0),
    ("launch", 0, film(7.0) + 0.03, 1.0),
    ("brand", 0, film(10.0) + 0.04, 1.0),
    ("social", 1, film(12.5) + 0.02, 1.0),
    ("product", 0, film(15.0) + 0.02, 1.0),
    ("ads", 0, film(17.5) + 0.02, 1.0),
    ("intro", 1, film(23.45) - 1.78, 1.0),
    ("tagline", 0, film(23.62), 1.0),
    ("send", 0, film(26.35) + 0.02, 1.0),
]
voice = np.zeros((N, 2))
spans = []
for name, take, t0, tempo in VO:
    x = prep(decode(ROOT / f"vo-src/{name}_{take}.mp3", tempo), hp=85, lp=15000, floor_db=-50)
    x = x.mean(axis=1, keepdims=True).repeat(2, axis=1)  # centred
    i = int(round(t0 * SR))
    add(voice, x, i)
    spans.append((t0, t0 + len(x) / SR))
    print(f"  VO {name:8s} {t0:6.2f}-{t0 + len(x) / SR:6.2f}")

# gentle leveller on the voice: even out the lines so none jumps out
env = np.sqrt(np.convolve((voice**2).mean(axis=1), np.ones(2400) / 2400, "same"))
gate = env > 1e-4
lvl = np.where(gate, 0.18 / np.maximum(env, 1e-4), 1.0) ** 0.5
lvl = np.convolve(lvl, np.ones(4800) / 4800, "same")
voice *= lvl[:, None]
# a little of the same room on the voice, so it sits in the space with the sounds
voice = voice + room(voice * 10 ** (-24 / 20))

# duck the bed under the voice: 7 dB, 40 ms in, 250 ms out
duck = np.zeros(N)
for a, b in spans:
    duck[int(a * SR) : int(b * SR)] = 1
att, rel = np.exp(-1 / (0.04 * SR)), np.exp(-1 / (0.25 * SR))
d = np.zeros(N)
lev = 0.0
for j in range(N):
    c = duck[j]
    lev = c + (lev - c) * (att if c > lev else rel)
    d[j] = lev
# look ahead 60 ms so the dip starts before the first syllable
d = np.concatenate([d[int(0.06 * SR) :], np.zeros(int(0.06 * SR))])
bed_vo = bed * (10 ** (-7 * d / 20))[:, None]
vo_mix = bed_vo * 10 ** (-2 / 20) + voice * 10 ** (5 / 20)
write(master(vo_mix), "mix_vo.wav")
