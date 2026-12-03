"""Sound for "Get your bookings on Telegram, in 3 steps" (Instagram guide reel): sound effects only, no music (L0015),
no room tone or noise bed (user, 2 Dec: "remove that white noise"). Taps put their onset on the press frame; whooshes put
their peak on the fastest frame of their move; one beat drop on the OUTTAKES lock, then silence (L0001; last 0.45 s
digital silence). Timing is read from the scene's T table (html/scene.js), so picture and sound share one clock.

  OT_SRC=synth     placeholder sounds made with the skill's sfx_synth.py (self-generated), for the animatic
  OT_SRC=epidemic  the final effects, downloaded fresh for this video into edit/sfx/epidemic/ (never committed)
    python3 edit/sfx/mix.py   -> edit/sfx/sfx_raw.wav, edit/cues.json
"""
import json
import os
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SCENE = (HERE.parent.parent / "html" / "scene.js").read_text()
SR, FPS = 48000, 30
SRC = os.environ.get("OT_SRC", "synth")
VOCUT = os.environ.get("OT_VO") == "1"           # the voiceover cut: the scene's T_VO table (timed to the take)
T = {k: float(v) for k, v in re.findall(r"(\w+):\s*(-?\d+(?:\.\d+)?)",
                                        re.search(r"const T_VO = \{(.*?)\};" if VOCUT else r"const T_SFX = \{(.*?)\};", SCENE, re.S).group(1))}
DUR = T["last"] / FPS
N = int(round(SR * DUR))


def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / SRC / f"{name}.wav"), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


# logical sound -> (file, rate factor, gain offset dB, trim). Cue gains are set for the final palette.
VOICE = {
    "synth": {k: (k, 1.0, 0.0, None) for k in ["tap", "key", "tick", "pop", "whoosh", "whoosh_big", "boom"]},
    "epidemic": {"tap": ("tap", 1.0, 0.0, None), "key": ("key", 1.0, 0.0, None), "tick": ("key", 1.35, -2.0, None),
                 "pop": ("pop", 1.0, 0.0, None), "whoosh": ("whoosh_airy", 1.0, 0.0, "build"),
                 "whoosh_big": ("whoosh_big", 1.0, 0.0, (0.40, None)), "boom": ("boom", 1.0, 0.0, (0.0, 1.4))},
}[SRC]
FILES = sorted({v[0] for v in VOICE.values()})
S = {k: load(k) for k in FILES}
if SRC == "synth":
    A = {}
    for k in FILES:
        qc = json.loads((HERE / SRC / f"{k}.wav.provenance.json").read_text())["qc"]
        A[k] = qc["peak_s"] if k.startswith("whoosh") else qc["onset_s"]
else:
    A = json.loads((HERE / SRC / "anchors.json").read_text())
mix = np.zeros((N, 2), np.float32)
cues = []


def varispeed(a, rate):
    if abs(rate - 1) < 1e-3:
        return a
    n = int(len(a) / rate)
    x = np.arange(n) * rate
    i = np.minimum(x.astype(int), len(a) - 2)
    fr = (x - i)[:, None]
    return a[i] * (1 - fr) + a[i + 1] * fr


def fade(a, fin, fout):
    a = a.copy()
    k = min(len(a), int(fin * SR))
    if k > 0:
        a[:k] *= np.linspace(0, 1, k)[:, None]
    k = min(len(a), int(fout * SR))
    if k > 0:
        a[-k:] *= np.linspace(1, 0, k)[:, None]
    return a


def place(name, frame, gain_db=0.0, rate=1.0, pan=0.0, fin=0.003, fout=0.03, what=""):
    file, rk, gk, trim = VOICE[name]
    rate, gain_db = rate * rk, gain_db + gk
    a = S[file]
    src = (A[file] - 0.22, None) if trim == "build" else (trim or (0, None))
    a = varispeed(a[int(src[0] * SR): len(a) if src[1] is None else int(src[1] * SR)], rate)
    ref = (A[file] - src[0]) / rate
    a = fade(a, fin, fout) * (10 ** (gain_db / 20))
    a = a * np.array([np.sqrt(0.5 * (1 - pan)) * 1.414, np.sqrt(0.5 * (1 + pan)) * 1.414], np.float32)
    start = int(round((frame / FPS - ref) * SR))
    if start < 0:
        a, start = a[-start:], 0
    end = min(N, start + len(a))
    if end > start:
        mix[start:end] += a[: end - start]
    cues.append({"t": round(frame / FPS, 3), "frame": round(frame, 2), "sound": name, "gain_db": gain_db, "rate": rate,
                 "anchor": "peak" if name.startswith("whoosh") else "onset", "what": what})


def whoosh(frame, gain=-8.0, rate=1.0, pan=0.0, what="", big=False):
    place("whoosh_big" if big else "whoosh", frame, gain, rate, pan, fin=0.02, fout=0.25, what=what)


# ---------------------------------------------------------------- hook
place("tick", T["w1"] + 1, -15, 1.0, -0.15, what="GET lands")
place("tick", T["w3"] + 1, -16, 1.1, 0.15, what="BOOKINGS lands")
place("tick", T["w4"] + 3, -15, 0.95, 0.0, what="TELEGRAM lands")
place("pop", T["w5"] + 2, -3, 1.0, 0.0, what="IN 3 STEPS. lands on its green highlight")
whoosh(T["morph"] + 0.4 * (T["morphEnd"] - T["morph"]), -9, 0.9, 0.0, "the dashboard grows into the step card")
# ---------------------------------------------------------------- 1 OPEN SETTINGS
place("pop", T["s1"] + 1, -7, 1.15, 0.0, what="the green step circle pops in")
place("tick", T["s1"] + 8, -13, 1.0, 0.0, what="step 1 title rolls in")
place("tap", T["tapName"], -2.5, 1.0, -0.1, what="tap your name")
place("pop", T["menu"] + 1, -12, 1.3, -0.1, what="the account menu pops up")
place("tap", T["tapSettings"], -2.5, 1.05, -0.1, what="tap Settings")
# ---------------------------------------------------------------- 2 CONNECT TELEGRAM
place("tick", T["s2"] + 8, -13, 1.06, 0.0, what="step 2 title rolls in")
place("tap", T["tapNotif"], -2.5, 0.98, 0.0, what="tap Notifications")
whoosh(T["notif"] + 9, -11, 1.1, 0.2, "glide to the Telegram row")
whoosh(T["pan2"] + 7, -10, 1.15, 0.25, "glide to Connect Telegram")
place("tap", T["tapConnect"], -2.5, 0.95, 0.1, what="tap Connect Telegram")
# ---------------------------------------------------------------- 3 PRESS START
whoosh(T["switch"] + 5, -6, 0.95, 0.3, "the site slides out, Telegram slides in", big=True)
place("tick", T["s3"] + 8, -14, 1.12, 0.0, what="step 3 title rolls in")
place("tap", T["tapStart"], -2.0, 1.0, 0.0, what="tap Start")
place("key", T["sent"] + 2, -12, 0.85, 0.25, what="/start goes out")
place("pop", T["connected"] + 2, -6, 0.9, -0.2, what="the bot answers: Connected")
# ---------------------------------------------------------------- the payoff
place("pop", T["s4"] + 5, -5, 1.2, 0.0, what="the circle turns into a check")
whoosh(T["connected"] + 14, -10, 0.95, 0.0, "push into the reply")
whoosh(T["mark"] + T["markLen"] / 2, -20, 1.6 if T["markLen"] < 30 else 0.8, 0.2, "the marker sweeps under what it sends you")
# ---------------------------------------------------------------- the end: one beat drop on the lock, then silence
whoosh(T["end"] + 3, -10, 0.85, 0.0, "the wordmark resolves out of the cut")
place("boom", T["lock"], -2.5, 1.0, 0.0, fin=0.002, fout=0.8, what="BEAT DROP on the OUTTAKES lock")

mix[int((DUR - 0.45) * SR):] = 0.0
mix *= 0.89 / max(np.abs(mix).max(), 1e-6)
with wave.open(str(HERE / ("sfx_raw_vo.wav" if VOCUT else "sfx_raw.wav")), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
(HERE.parent / ("cues_vo.json" if VOCUT else "cues.json")).write_text(json.dumps({"fps": FPS, "duration_s": round(DUR, 4), "source": SRC,
                                                   "cues": sorted(cues, key=lambda c: c["t"])}, indent=1))
print(f"{len(cues)} cues ({SRC}), {DUR:.3f} s -> edit/sfx/sfx_raw.wav, edit/cues.json")
