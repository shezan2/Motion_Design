"""Sound for the Outtakes public launch film: Epidemic Sound effects only (no music), placed on the film's own timeline.
Every whoosh puts its PEAK on the fastest frame of its move; taps and chimes put their onset on the event frame.
The end: one beat drop on the OUTTAKES lock (f814), then silence (last 0.4 s below -60 dB). Room tone stops before the lock.

    python3 edit/sfx/mix.py   -> edit/sfx/sfx_raw.wav, edit/cues.json (the cue table)
Loudness (two-pass to -14 LUFS, -1.5 dBTP) is done by the export step.
"""
import json
import os
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR, FPS = 48000, 30
DUR = float(os.environ.get('OT_DUR', '30'))    # the voiceover version runs 31 s
VO = os.environ.get('OT_VO') == '1'           # VO version: no room-tone bed under the voice (user rule)
N = int(SR * DUR)


def load(name):
    w = wave.open(str(HERE / "epidemic" / f"{name}.wav"))
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    return a


S = {k: load(k) for k in ["whoosh_airy", "whoosh_big", "tap", "key", "chime", "shutter", "crowd", "boom", "roomtone"]}
# measured in the files (sec): where the peak / onset sits
PEAK = {"whoosh_airy": 2.29, "whoosh_big": 0.62}
ONSET = {"tap": 0.0, "key": 0.005, "chime": 0.07, "shutter": 0.386, "boom": 0.01}   # shutter: the loud click (the file opens with noise, then silence)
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


def place(name, t, gain_db=0.0, rate=1.0, pan=0.0, src=(0, None), fin=0.004, fout=0.03, anchor="onset", what=""):
    """t = when the anchor (peak or onset) should sound, in film seconds."""
    a = S[name]
    s0 = int(src[0] * SR); s1 = len(a) if src[1] is None else int(src[1] * SR)
    a = varispeed(a[s0:s1], rate)
    ref = (PEAK.get(name, 0) - src[0]) / rate if anchor == "peak" else (ONSET.get(name, 0) - src[0]) / rate
    a = fade(a, fin, fout) * (10 ** (gain_db / 20))
    lg, rg = np.sqrt(0.5 * (1 - pan)) * 1.414, np.sqrt(0.5 * (1 + pan)) * 1.414
    a = a * np.array([lg, rg], np.float32)
    start = int((t - ref) * SR)
    if start < 0:
        a = a[-start:]; start = 0
    end = min(N, start + len(a))
    mix[start:end] += a[: end - start]
    cues.append({"t": round(t, 3), "frame": round(t * FPS, 1), "sound": name, "gain_db": gain_db, "rate": rate,
                 "anchor": anchor, "what": what})


def whoosh(f, gain=-6, rate=1.0, pan=0.0, what="", big=False):
    """A whoosh whose build is cut to <= 0.25 s (no risers), peak on frame f."""
    if big:
        place("whoosh_big", f / FPS, gain, rate, pan, src=(0.40, None), fin=0.02, fout=0.4, anchor="peak", what=what)
    else:
        place("whoosh_airy", f / FPS, gain, rate, pan, src=(PEAK["whoosh_airy"] - 0.22, None), fin=0.03, fout=0.5,
              anchor="peak", what=what)


f = lambda frame: frame / FPS
# --- the reel: one swish per seam (fastest frame between two words), alternating pitch and pan
for k, (fr, rate, pan) in enumerate([(4, 0.95, -0.25), (22, 1.06, 0.25), (44, 0.98, -0.25), (66, 1.10, 0.25), (88, 1.02, -0.2)]):
    whoosh(fr, -7 if k else -9, rate, pan, f"reel seam {k}")
for k, fr in enumerate([114, 120, 126]):                       # the flicks: tighter, higher
    whoosh(fr, -11, 1.45 + 0.08 * k, (-1) ** k * 0.3, "reel flick")
whoosh(137, -8, 0.9, 0, "reel lands on WHATEVER YOU PLAY")
place("tap", f(141), -10, 0.7, 0, what="statement settles")
# --- search
whoosh(200, -9, 0.9, 0, "header shrinks, search bar rises")
for k in range(8):                                             # one quiet key per typed letter
    place("key", f(222 + 2.6 * (k + 1)), -9, [1.0, 1.06, 0.96, 1.03, 0.98, 1.08, 0.95, 1.02][k], 0.1, what="typing")
place("tap", f(244), -8, 1.25, 0.2, what="search button appears")
place("tap", f(252), -3, 1.0, 0.2, what="search pressed")
whoosh(262, -10, 1.0, 0, "results rise")
whoosh(306, -6, 1.15, 0, "list scroll")
whoosh(338, -14, 1.3, 0.3, "card carousel slide")
place("tap", f(348), -2, 1.0, 0.1, what="tap AJ shotzs")
whoosh(361, -7, 0.85, 0, "card morphs into the profile")
whoosh(410, -14, 1.3, -0.3, "profile carousel slide")
place("tap", f(446), -2, 1.0, 0, what="tap See packages")
whoosh(462, -8, 0.95, 0, "booking sheet rises")
place("tap", f(500), -3, 1.0, 0.25, what="tap Sat 12")
place("tap", f(522), -2, 0.95, 0, what="tap Book")
whoosh(525, -15, 1.5, 0, "request sent")
place("chime", f(550), -1, 1.0, 0, fout=0.3, what="AJ shotzs accepted")
place("tap", f(570), -2, 0.95, 0, what="tap Pay")
place("chime", f(573), -3, 1.12, 0, fout=0.3, what="booked")
# --- match day
whoosh(620, -3.5, 1.0, 0, "push up into match day", big=True)
place("crowd", f(600), -7, 1.0, 0, src=(8.0, 13.6), fin=0.6, fout=0.7, what="stadium crowd under match day (cheer peaks as the photo lands)")
whoosh(673, -6, 1.06, 0, "push left to the delivered photo", big=True)
place("shutter", f(686), -2, 1.0, 0, src=(0.33, None), what="the photo lands: Your photos are in")
whoosh(759, -9, 0.9, 0, "the photo zooms out into the grid")
for k, fr in enumerate([762, 765, 768, 771, 774]):             # every second tile: a shutter, varied
    place("shutter", f(fr), -12, [0.9, 1.15, 1.0, 1.3, 1.08][k], (-1) ** k * 0.35, src=(0.33, None), what="grid tile")
whoosh(802, -6, 0.8, 0, "grid folds into the wordmark")
# --- the end: one beat drop on the lock, then silence
place("boom", f(814), -2.5, 1.0, 0, fin=0.002, fout=0.9, src=(0, 2.35), what="BEAT DROP on the OUTTAKES lock")
# room tone glue, gone before the lock (nothing under the final card but the drop)
if not VO:
    place("roomtone", 0.0, 4.0, 1.0, 0, src=(10.0, 37.1), fin=0.3, fout=0.5, what="room tone bed")

mix[int((DUR - 0.45) * SR):] = 0.0                              # last 0.45 s: true silence
peak = np.abs(mix).max()
mix *= 0.89 / max(peak, 1e-6)
with wave.open(str(HERE / ("sfx_raw_vo.wav" if VO else "sfx_raw.wav")), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
(HERE.parent / ("cues_vo.json" if VO else "cues.json")).write_text(json.dumps({"fps": FPS, "duration_s": DUR, "cues": sorted(cues, key=lambda c: c["t"])}, indent=1))
print(f"{len(cues)} cues, raw peak normalised; wrote sfx_raw.wav and ../cues.json")
