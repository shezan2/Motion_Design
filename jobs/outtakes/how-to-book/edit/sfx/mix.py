"""Sound for "How to book on Outtakes, in 4 steps" (Instagram guide reel): sound effects only, no music (L0015).
Taps put their onset on the press frame; whooshes put their PEAK on the fastest frame of their move (the camera curves
in html/scene.js); keys sound on the frames where a letter appears in the recording; one beat drop on the OUTTAKES
lock, then silence (L0001; the last 0.45 s is digital silence).
Timing is read from the scene's T table and KEYS list (html/scene.js), so the picture and the sound share one clock.

  OT_SRC=synth     placeholder sounds made with the skill's sfx_synth.py (self-generated), for the animatic
  OT_SRC=epidemic  the final effects, downloaded fresh for this video into edit/sfx/epidemic/ (never committed)

    python3 edit/sfx/mix.py   -> edit/sfx/sfx_raw.wav, edit/cues.json
Loudness (two-pass to -14 LUFS, -1.5 dBTP) is done by edit/export_audio.sh.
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

# ---------------------------------------------------------------- the scene's clock
T = {k: float(v) for k, v in re.findall(r"(\w+):\s*(-?\d+(?:\.\d+)?)", re.search(r"const T = \{(.*?)\};", SCENE, re.S).group(1))}
KEYS = [int(v) for v in re.search(r"const KEYS = \[([^\]]*)\]", SCENE).group(1).split(",")]
VOCUT = os.environ.get("OT_VO") == "1"       # the voiceover cut: the picture is time-warped (html/scene.js WARP), 22.17 s
WARP = [[int(a), int(b)] for a, b in re.findall(r"\[(\d+), (\d+)\]", re.search(r"const WARP = \[(.*?)\];", SCENE, re.S).group(1))]


def nf(sf):
    """scene frame -> film frame (identity unless the voiceover cut)"""
    if not VOCUT:
        return sf
    for i in range(1, len(WARP)):
        if sf <= WARP[i][1]:
            (a, sa), (b, sb) = WARP[i - 1], WARP[i]
            return a + (b - a) * (sf - sa) / (sb - sa)
    return WARP[-1][0] + (sf - WARP[-1][1])


DUR = (665 if VOCUT else T["last"]) / FPS
N = int(round(SR * DUR))


def load(name):
    """any WAV/MP3 -> float32 stereo at 48 kHz (decoded by ffmpeg)"""
    path = HERE / SRC / f"{name}.wav"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


# logical sound -> (file, rate factor, gain offset dB, trim of the file in s). The cue gains below are set for the final
# palette (the same Epidemic family as the launch film); the synth placeholders only stand in for them.
VOICE = {
    "synth": {k: (k, 1.0, 0.0, None) for k in ["tap", "key", "tick", "pop", "whoosh", "whoosh_big", "boom"]},
    "epidemic": {"tap": ("tap", 1.0, 0.0, None), "key": ("key", 1.0, 0.0, None), "tick": ("key", 1.35, -2.0, None),
                 "pop": ("pop", 1.0, 0.0, None),
                 "whoosh": ("whoosh_airy", 1.0, 0.0, "build"),      # the long build is cut to 0.22 s before the peak (no risers)
                 "whoosh_big": ("whoosh_big", 1.0, 0.0, (0.40, None)), "boom": ("boom", 1.0, 0.0, (0.0, 1.4)),   # the drop decays before the last 0.45 s of silence
                 "roomtone": ("roomtone", 1.0, 0.0, None)},
}[SRC]
FILES = sorted({v[0] for v in VOICE.values()})
S = {k: load(k) for k in FILES}
# where the anchor sits in each file (s): onset for hits, peak for whooshes. synth: the generator's own measurement;
# epidemic: measured after download (edit/sfx/epidemic/anchors.json)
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


def place(name, frame, gain_db=0.0, rate=1.0, pan=0.0, src=None, fin=0.003, fout=0.03, anchor=True, what=""):
    """the file's anchor (onset or peak) sounds on `frame` (film frames); anchor=False: the segment starts there (beds)"""
    file, rk, gk, trim = VOICE[name]
    rate, gain_db = rate * rk, gain_db + gk
    a = S[file]
    if src is None:
        src = (A[file] - 0.22, None) if trim == "build" else (trim or (0, None))
    s0 = int(src[0] * SR)
    s1 = len(a) if src[1] is None else int(src[1] * SR)
    a = varispeed(a[s0:s1], rate)
    ref = ((A[file] - src[0]) / rate) if anchor else 0.0
    a = fade(a, fin, fout) * (10 ** (gain_db / 20))
    a = a * np.array([np.sqrt(0.5 * (1 - pan)) * 1.414, np.sqrt(0.5 * (1 + pan)) * 1.414], np.float32)
    frame = nf(frame)
    t = frame / FPS
    start = int(round((t - ref) * SR))
    if start < 0:
        a = a[-start:]
        start = 0
    end = min(N, start + len(a))
    if end > start:
        mix[start:end] += a[: end - start]
    cues.append({"t": round(t, 3), "frame": round(frame, 2), "sound": name, "gain_db": gain_db, "rate": rate,
                 "anchor": "peak" if name.startswith("whoosh") else "onset", "what": what})


def whoosh(frame, gain=-8.0, rate=1.0, pan=0.0, what="", big=False):
    place("whoosh_big" if big else "whoosh", frame, gain, rate, pan, fin=0.02, fout=0.25, what=what)


# ---------------------------------------------------------------- hook: the title over the live home page
place("tick", T["w1"] + 1, -15, 1.0, -0.15, what="BOOK lands")
place("tick", T["w3"] + 1, -16, 1.1, 0.15, what="SPORTS lands")
place("tick", T["w4"] + 1, -15, 0.95, 0.0, what="PHOTOGRAPHER lands")
place("pop", T["w5"] + 2, -3, 1.0, 0.0, what="IN 4 STEPS. lands on its green highlight")
whoosh(T["morph"] + 0.4 * (T["morphEnd"] - T["morph"]), -9, 0.9, 0.0, "the home page grows into the step card")
# ---------------------------------------------------------------- 1 FIND YOUR PHOTOGRAPHER
place("pop", T["s1"] + 1, -7, 1.15, 0.0, what="the green step circle pops in")
place("tick", T["s1"] + 2 + 6, -13, 1.0, 0.0, what="step 1 title rolls in")
place("tap", T["tapLook"], -2.5, 1.0, 0.0, what="tap Look for Photographer")
whoosh(T["grid"] + 3 + 0.2 * (T["scrollEnd"] - T["grid"] - 3), -11, 1.1, 0.0, "the list scrolls to Kellehershotz")
place("tap", T["tapCard"], -2.5, 0.95, 0.05, what="tap Kellehershotz")
# ---------------------------------------------------------------- 2 CHECK THEIR PROFILE
place("tick", T["s2"] + 2 + 6, -13, 1.06, 0.0, what="step 2 title rolls in")
whoosh((T["swoop1"] + T["swoop1End"]) / 2, -8, 1.0, 0.25, "swoop to the free dates")
whoosh((T["swoop2"] + T["swoop2End"]) / 2, -8, 1.08, -0.25, "swoop back to Book")
place("tap", T["tapBook"], -2.5, 1.0, -0.1, what="tap Book Kellehershotz")
# ---------------------------------------------------------------- 3 PICK A PACKAGE AND DATE
whoosh((T["whip"] + T["whipEnd"]) / 2, -6, 0.95, 0.3, "the order sheet slides in, the camera follows", big=True)
place("tick", T["s3"] + 2 + 6, -14, 1.12, 0.0, what="step 3 title rolls in")
place("tap", T["tapExtra"], -3.5, 1.1, -0.2, what="tick the extra (+S$5)")
whoosh(T["tapExtra"] + 4 + 0.2 * (T["tapDate"] - 6 - T["tapExtra"] - 4), -15, 1.2, 0.0, "the sheet scrolls to the dates")
place("tap", T["tapDate"], -2.5, 1.05, 0.2, what="pick Sun 6 Dec")
whoosh((T["down"] + T["downEnd"]) / 2, -8, 1.05, 0.0, "scroll down to the place")
for k, kf in enumerate(KEYS):                                    # one key per letter the recording types
    place("key", T["downEnd"] + (kf - 1) / 2, -9, [1.0, 1.06, 0.96, 1.03, 0.98, 1.08, 0.95, 1.02][k % 8], 0.1, what="typing North Vista Sec")
place("tap", T["tapContinue"], -2.5, 0.95, 0.0, what="tap Continue")
# ---------------------------------------------------------------- 4 PAY SECURELY
place("tick", T["s4"] + 2 + 6, -13, 1.18, 0.0, what="step 4 title rolls in")
whoosh((T["scroll"] + T["tapTerms"] - 7) / 2, -12, 1.15, 0.0, "the checkout scrolls to the terms")
place("tap", T["tapTerms"], -3.5, 1.1, -0.25, what="tick the terms")
whoosh(T["info"] + 6 + 4.5, -20, 1.6, 0.2, "the marker sweeps under 'holds your payment'")
place("tap", T["tapPay"], -1.5, 0.9, 0.0, what="press Pay S$65 (press and cut)")
# ---------------------------------------------------------------- the end: one beat drop on the lock, then silence
whoosh(T["end"] + 3, -10, 0.85, 0.0, "the wordmark resolves out of the cut")
place("boom", T["lock"], -2.5, 1.0, 0.0, fin=0.002, fout=0.8, what="BEAT DROP on the OUTTAKES lock")
if "roomtone" in VOICE and os.environ.get("OT_BED") == "1":   # removed by default (user, 2 Dec: no white noise)                                              # a quiet bed under the steps, gone before the lock
    place("roomtone", 0, -3.0, 1.0, 0.0, src=(10.0, 10.0 + T["lock"] / FPS - 0.2), fin=0.25, fout=0.35, anchor=False, what="room tone bed")

mix[int((DUR - 0.45) * SR):] = 0.0                               # last 0.45 s: true silence
peak = np.abs(mix).max()
mix *= 0.89 / max(peak, 1e-6)
with wave.open(str(HERE / ("sfx_raw_vo.wav" if VOCUT else "sfx_raw.wav")), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
(HERE.parent / ("cues_vo.json" if VOCUT else "cues.json")).write_text(json.dumps({"fps": FPS, "duration_s": round(DUR, 4), "source": SRC,
                                                   "cues": sorted(cues, key=lambda c: c["t"])}, indent=1))
print(f"{len(cues)} cues ({SRC}), {DUR:.3f} s -> edit/sfx/sfx_raw.wav, edit/cues.json")
