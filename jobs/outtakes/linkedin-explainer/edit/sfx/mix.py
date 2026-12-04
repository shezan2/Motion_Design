"""Sound for the Outtakes LinkedIn explainer (4:5, 38 s): sound effects only, no music, no room tone or noise bed
(L0019). Taps put their onset on the press frame; whooshes put their peak on the fastest frame of their move; one beat
drop on the OUTTAKES lock, then silence (L0001; last 0.45 s digital silence). Timing is read from the scene's T table
(html/scene.js), so picture and sound share one clock.

  OT_SRC=synth     placeholder sounds made with the skill's sfx_synth.py (self-generated), for the animatic
  OT_SRC=epidemic  the final effects, downloaded fresh for this video into edit/sfx/epidemic/ (never committed)
    python3 edit/sfx/mix.py   -> edit/sfx/sfx_raw.wav, edit/cues.json
"""
import json
import math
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
T = {k: float(v) for k, v in re.findall(r"(\w+):\s*(-?\d+(?:\.\d+)?)", re.search(r"const T = \{(.*?)\};", SCENE, re.S).group(1))}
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


def mid(a, b):
    """The fastest frame of an ease-in-out move from frame a to frame b."""
    return a + 0.5 * (b - a)


# ---------------------------------------------------------------- hook: the viewfinder hunts, locks on the ball
place("tick", T["hunt1"] + 1, -17, 1.25, -0.2, what="the viewfinder brackets appear")
place("tick", T["h1"] + 7, -15, 1.0, -0.1, what="EVERY SIDELINE SHOT lands")
place("tick", T["h1"] + 12, -15, 0.95, 0.1, what="STARTS WITH A SEARCH. lands")
place("tick", T["hunt2"] + 7, -18, 1.15, 0.2, what="the brackets jump to a second subject")
place("tick", T["hunt3"] + 1, -18, 1.1, -0.2, what="the brackets travel to the ball")
place("pop", T["focus"], -6, 1.45, 0.0, what="focus lock on the ball: the photo snaps sharp")
place("tick", T["focus"] + 3, -14, 1.6, 0.0, what="focus confirm double-beep")
# ---------------------------------------------------------------- the problem
whoosh(mid(T["pb"], T["pb"] + 12), -12, 1.05, 0.0, "the hook rolls out, the problem rolls in")
for k, r in (("dm1", 1.45), ("dm2", 1.5), ("dm3", 1.55)):
    place("pop", T[k] + 1, -11, r, 0.35, what=f"a DM goes out ({k})")
place("tick", T["seen"] + 1, -19, 1.4, 0.35, what="Seen")
place("tick", T["typing"] + 1, -20, 1.2, -0.35, what="their typing dots start")
place("tick", T["typingEnd"] + 2, -22, 0.9, -0.35, what="... and stop: no answer")
# ---------------------------------------------------------------- the turn: the lock floods the frame, the card opens
whoosh(T["turn"] + 12, -5, 0.9, 0.0, "the light floods out from the ball, the brackets open into the card", big=True)
place("pop", T["turn"] + 13, -6, 1.0, 0.0, what="the card opens inside the brackets")
place("tick", T["s0"] + 17, -12, 1.0, 0.0, what="OUTTAKES rolls in")
# ---------------------------------------------------------------- for athletes and teams
place("pop", T["c1"] + 1, -8, 1.2, 0.0, what="the FOR ATHLETES AND TEAMS chip pops in")
place("tick", T["c1"] + 17, -13, 1.04, 0.0, what="FIND BY SPORT rolls in")
whoosh(T["c1"] + 18, -10, 1.0, 0.15, "push from the photographer grid into one card")
place("tap", T["tapCard"], -2.5, 1.0, 0.1, what="tap the photographer's card")
place("tick", T["c2"] + 17, -13, 1.08, 0.0, what="SEE THE WORK rolls in")
whoosh(mid(T["swoop1"], T["swoop1End"]), -9, 1.05, 0.3, "swoop across to the portfolio and prices")
whoosh(mid(T["swoop2"], T["swoop2End"]), -9, 0.95, -0.3, "swoop back to the Book button")
place("tap", T["tapBook"], -2.5, 1.0, 0.0, what="tap Book")
whoosh(mid(T["sheetIn"], T["sheet"]), -9, 1.1, 0.0, "the profile pushes up, the booking sheet comes in")
place("tick", T["c3"] + 17, -13, 1.0, 0.0, what="BOOK IN ONE PLACE rolls in")
whoosh(mid(T["toDates"], T["toDatesEnd"]), -13, 1.2, 0.1, "glide down to the dates")
place("tap", T["tapDate"], -2.5, 0.97, 0.15, what="tap a free date")
whoosh(mid(T["vswitch"], T["checkout"]), -8, 1.1, 0.0, "the sheet slides up, checkout slides in")
place("tick", T["c4"] + 17, -13, 1.06, 0.0, what="PAYMENT HELD SAFE rolls in")
whoosh(mid(T["glide"], T["glideEnd"]), -12, 1.1, 0.1, "glide down to the payment note")
whoosh(T["mark"] + T["markLen"] / 2, -20, 1.6, 0.2, "the marker sweeps under 'Outtakes holds your payment'")
# ---------------------------------------------------------------- for photographers
whoosh(mid(T["hswitch1"], T["dash"]), -6, 0.95, 0.3, "checkout slides out, the photographer dashboard slides in", big=True)
place("pop", T["p1"] + 3, -9, 1.0, 0.0, what="the chip flips to FOR PHOTOGRAPHERS")
place("tick", T["p1"] + 17, -13, 0.98, 0.0, what="SHOOT, GET BOOKED, GET PAID. rolls in")
whoosh(mid(T["hswitch2"], T["tg"]), -7, 1.0, 0.3, "the dashboard slides out, Telegram slides in")
place("tick", T["p2"] + 17, -13, 1.1, 0.0, what="BOOKINGS ON TELEGRAM rolls in")
place("pop", T["tg"] + 12, -6, 0.9, -0.2, what="the Outtakes bot's message arrives")
whoosh(T["tgMark"] + 6, -20, 1.6, 0.2, "the marker sweeps under the message")
# ---------------------------------------------------------------- proof: 63 photographers
whoosh(T["proof"] + 6, -7, 0.9, 0.0, "the dark panel rises, the card shrinks into the photo grid")
place("pop", T["proof"] + 14, -9, 1.1, 0.0, what="the card lands as the centre tile")
for n, d in enumerate([12, 16, 20, 24]):
    place("tick", T["proof"] + d, -21 + n, 1.2 + 0.08 * n, (-0.4, 0.4, -0.2, 0.2)[n], what="the photo tiles fill in")
last = 0
for g in range(int(T["count"]), int(T["countEnd"])):  # one tick for every 7 photographers counted (the count eases out)
    u = 1 - (1 - (g - T["count"]) / (T["countEnd"] - T["count"])) ** 3
    k = math.floor(63 * u / 7)
    if k > last:
        place("tick", g, -16, 1.3 + 0.02 * k, 0.0, what=f"the count passes {7 * k}")
        last = k
place("pop", T["countEnd"], -4, 0.95, 0.0, what="63 lands")
# ---------------------------------------------------------------- the end: one beat drop on the lock, then silence
whoosh(T["end"] + 4, -11, 0.85, 0.0, "the proof falls away, the tagline rises")
place("tick", T["end"] + 13, -14, 0.92, 0.0, what="STORIES TOLD lands")
place("tick", T["end"] + 18, -14, 0.88, 0.0, what="THROUGH FRAMES. lands")
whoosh(T["lock"] - 3, -9, 0.85, 0.0, "the tagline lifts away, the wordmark resolves")
place("boom", T["lock"], -2.5, 1.0, 0.0, fin=0.002, fout=0.8, what="BEAT DROP on the OUTTAKES lock")

mix[int((DUR - 0.45) * SR):] = 0.0
mix *= 0.89 / max(np.abs(mix).max(), 1e-6)
with wave.open(str(HERE / "sfx_raw.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
(HERE.parent / "cues.json").write_text(json.dumps({"fps": FPS, "duration_s": round(DUR, 4), "source": SRC,
                                                   "cues": sorted(cues, key=lambda c: c["t"])}, indent=1))
print(f"{len(cues)} cues ({SRC}), {DUR:.3f} s -> edit/sfx/sfx_raw.wav, edit/cues.json")
