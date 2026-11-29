"""Sound for the Outtakes public launch film (v9: the headaches, then the v6 film faster): Epidemic Sound effects only (no music).
Every whoosh puts its PEAK on the fastest frame of its move; taps and chimes put their onset on the event frame.
Act 1: the four headaches slam on a 14 f beat (light hits, no brand sound). The v6 cues are written on the v6 timeline and
placed through the time map (edit/warp.py). The end: one beat drop on the OUTTAKES lock, then silence (last 0.45 s digital
silence). Room tone stops before the lock. Effects downloaded fresh for this version (edit/sfx/epidemic_v9/, one download
per track per video).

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
DUR = float(os.environ.get('OT_DUR', '32.633'))  # the SFX cut runs 32.63 s (979 f), the voiceover cut 34.03 s (1021 f)
VO = os.environ.get('OT_VO') == '1'           # VO version: no room-tone bed under the voice (user rule)
NOBED = os.environ.get('OT_NOBED') == '1'     # measurement stem: every cue, no room tone (edit/check_sync_direct.py)
N = int(SR * DUR)


def load(name):
    w = wave.open(str(HERE / "epidemic_v9" / f"{name}.wav"))
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    return a


S = {k: load(k) for k in ["whoosh_airy", "whoosh_big", "tap", "key", "chime", "shutter", "crowd", "boom", "roomtone", "slam"]}
# measured in the files (sec): where the peak / onset sits
PEAK = {"whoosh_airy": 2.29, "whoosh_big": 0.62}
ONSET = {"tap": 0.0, "key": 0.005, "chime": 0.07, "shutter": 0.386, "boom": 0.01, "slam": 0.03}   # slam: three hits, at 0.03 / 2.015 / 3.615 s   # shutter: the loud click (the file opens with noise, then silence)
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


def place(name, t, gain_db=0.0, rate=1.0, pan=0.0, src=(0, None), fin=0.004, fout=0.03, anchor="onset", what="", onset=None):
    """t = when the anchor (peak or onset) should sound, in film seconds."""
    a = S[name]
    s0 = int(src[0] * SR); s1 = len(a) if src[1] is None else int(src[1] * SR)
    a = varispeed(a[s0:s1], rate)
    # anchor: "peak" / "onset" = that point of the file sounds at t; "start" = the trimmed segment itself starts at t (beds)
    ref = 0.0 if anchor == "start" else ((PEAK.get(name, 0) - src[0]) / rate if anchor == "peak" else ((ONSET.get(name, 0) if onset is None else onset) - src[0]) / rate)
    a = fade(a, fin, fout) * (10 ** (gain_db / 20))
    lg, rg = np.sqrt(0.5 * (1 - pan)) * 1.414, np.sqrt(0.5 * (1 + pan)) * 1.414
    a = a * np.array([lg, rg], np.float32)
    start = int((t - ref) * SR)
    if start < 0:
        a = a[-start:]; start = 0
    end = min(N, start + len(a))
    mix[start:end] += a[: end - start]
    cues.append({"t": round(t, 3), "frame": round(t * FPS, 1), "sound": name, "gain_db": gain_db, "rate": rate,
                 "anchor": anchor, "what": what, "end_s": round(end / SR, 3)})


def whoosh(f, gain=-6, rate=1.0, pan=0.0, what="", big=False):
    """A whoosh whose build is cut to <= 0.25 s (no risers), peak on frame f."""
    if big:
        place("whoosh_big", f / FPS, gain, rate, pan, src=(0.40, None), fin=0.02, fout=0.4, anchor="peak", what=what)
    else:
        place("whoosh_airy", f / FPS, gain, rate, pan, src=(PEAK["whoosh_airy"] - 0.22, None), fin=0.03, fout=0.5,
              anchor="peak", what=what)


import sys
sys.path.insert(0, str(HERE.parent))
from warp import nf                                              # v6 frame -> film frame (edit/warp.py)
f = lambda frame: frame / FPS                                    # film frames
g = lambda v6frame: nf(v6frame) / FPS                            # v6 frames, through the time map
# --- act 1: the headaches slam in on a 14 f beat (light, tight hits; the one dark impact stays the beat drop)
for k, (fr, hit, rate) in enumerate([(-3, 0.03, 1.0), (11, 2.015, 1.04), (25, 3.615, 0.97), (39, 0.03, 1.12)]):
    place("slam", f(max(0, fr + 4)), -5, rate, [0.0, -0.15, 0.15, 0.0][k], src=(hit - 0.02, hit + 0.62), fout=0.12, onset=hit,
          what="a headache slams in")
whoosh(78, -6, 1.1, 0, "the headaches fly up, the light comes on, the first sport rolls in")
# --- the reel: one swish per seam (fastest frame between two words), alternating pitch and pan
for k, (fr, rate, pan) in enumerate([(4, 0.95, -0.25), (22, 1.06, 0.25), (44, 0.98, -0.25), (66, 1.10, 0.25), (88, 1.02, -0.2)]):
    whoosh(nf(fr), -7 if k else -9, rate, pan, f"reel seam {k}")
for k, fr in enumerate([114, 120, 126]):                       # the flicks: tighter, higher
    whoosh(nf(fr), -11, 1.45 + 0.08 * k, (-1) ** k * 0.3, "reel flick")
whoosh(nf(137), -8, 0.9, 0, "reel lands on WHATEVER YOU PLAY")
place("tap", g(141), -10, 0.7, 0, what="statement settles")
# --- search (timeline with the selling-point slot, 29 Nov)
whoosh(nf(202), -9, 0.9, 0, "the statement leaves up, the search bar rises")
for k, fr in enumerate([206, 306, 451, 551, 624, 814]):        # one quiet tick per selling point, on the seam of its roll (t0+6, fastest frame);
    place("tap", g(fr), -13, [1.15, 0.95, 1.1, 0.92, 1.18, 1.0][k], (-1) ** k * 0.2, what="selling point rolls in")   # 686 and 895 ride on other hits
for k, fr in enumerate([210, 214, 218]):                       # EVERY SPORT. ONE PLACE.: the sport chips pop in under the bar
    place("key", g(fr), -15, [1.35, 1.5, 1.62][k], (-1) ** k * 0.25, what="sport chips pop in")
for k in range(8):                                             # one quiet key per typed letter
    place("key", g(222 + 2.6 * (k + 1)), -9, [1.0, 1.06, 0.96, 1.03, 0.98, 1.08, 0.95, 1.02][k], 0.1, what="typing")
place("tap", g(243), -8, 1.2, -0.1, what="Football chip picked (the last letter)")
place("tap", g(244), -8, 1.25, 0.2, what="search button appears")
place("tap", g(252), -3, 1.0, 0.2, what="search pressed")
whoosh(nf(262), -10, 1.0, 0, "results rise")
whoosh(nf(336), -6, 1.15, 0, "list scroll")
whoosh(nf(401), -14, 1.3, 0.3, "card carousel slide")
place("tap", g(412), -2, 1.0, 0.1, what="tap AJ shotzs")
whoosh(nf(425), -7, 0.85, 0, "card morphs into the profile")
whoosh(nf(477), -14, 1.3, -0.3, "profile carousel slide")
place("tap", g(525), -2, 1.0, 0, what="tap See packages")
whoosh(nf(541), -8, 0.95, 0, "booking sheet rises")
for k, fr in enumerate([557, 565, 573]):                       # SEE WHO'S FREE.: the free days light up on the calendar
    place("key", g(fr), -16, [1.3, 1.42, 1.55][k], (-1) ** k * 0.15, what="free days light up")
place("tap", g(590), -3, 1.0, 0.25, what="tap Sat 12")
place("tap", g(612), -2, 0.95, 0, what="tap Book")
whoosh(nf(615), -15, 1.5, 0, "request sent")
place("chime", g(660), -1, 1.0, 0, fout=0.3, what="AJ shotzs accepted")
place("tap", g(684), -2, 0.95, 0, what="tap Pay")
place("chime", g(687), -3, 1.12, 0, fout=0.3, what="booked, secure payment")
# --- match day
whoosh(nf(754), -3.5, 1.0, 0, "push up into match day", big=True)
place("crowd", g(734), -7, 1.0, 0, src=(8.0, 13.6), fin=0.6, fout=0.7, anchor="start", what="stadium crowd under match day (cheer peaks as the photo lands)")
whoosh(nf(813), -6, 1.06, 0, "push left to the delivered photo", big=True)
place("shutter", g(826), -2, 1.0, 0, src=(0.33, None), what="the photo lands: Your photos are in")
whoosh(nf(897), -9, 0.9, 0, "the photo zooms out into the grid")
for k, fr in enumerate([900, 903, 906, 909, 912]):             # every second tile: a shutter, varied
    place("shutter", g(fr), -12, [0.9, 1.15, 1.0, 1.3, 1.08][k], (-1) ** k * 0.35, src=(0.33, None), what="grid tile")
whoosh(nf(974), -6, 0.8, 0, "grid folds into the wordmark")
# --- the end: one beat drop on the lock, then silence
place("boom", g(986), -2.5, 1.0, 0, fin=0.002, fout=0.9, src=(0, 2.05), what="BEAT DROP on the OUTTAKES lock")   # fully faded by 32.6 s, before the silence
# room tone glue, gone before the lock (nothing under the final card but the drop)
if NOBED:
    pass
elif not VO:
    place("roomtone", 0.0, 4.0, 1.0, 0, src=(10.0, 39.9), fin=0.3, fout=0.5, anchor="start", what="room tone bed")   # 0-29.9 s, ends before the lock (30.09 s)

mix[int((DUR - 0.45) * SR):] = 0.0                              # last 0.45 s: true silence
peak = np.abs(mix).max()
mix *= 0.89 / max(peak, 1e-6)
with wave.open(str(HERE / ("sfx_raw_nobed.wav" if NOBED else "sfx_raw_vo.wav" if VO else "sfx_raw.wav")), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
if not NOBED:
    (HERE.parent / ("cues_vo.json" if VO else "cues.json")).write_text(json.dumps({"fps": FPS, "duration_s": DUR, "cues": sorted(cues, key=lambda c: c["t"])}, indent=1))
print(f"{len(cues)} cues, raw peak normalised; wrote {'sfx_raw_nobed.wav (measurement stem)' if NOBED else 'sfx_raw_vo.wav and ../cues_vo.json' if VO else 'sfx_raw.wav and ../cues.json'} ({DUR} s)")
