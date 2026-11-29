"""Voiceover version: the user's take (take1.wav, from their screen recording) split into its nine phrases, each phrase
level-matched (house rule: lines within 1 LU), placed on its beat, and the SFX ducked under the voice. No bed under speech.

    python3 edit/vo/vo_mix.py   -> edit/vo/vo_raw.wav (40 s, VO + ducked SFX, before loudness) + the captions (.srt)
Phrase boundaries were measured on the take (pauses below max-25 dB); there was no transcript, the match to the script
is by order and length (9 phrases = the script's 9 sentences).
"""
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR, DUR = 48000, 34.0333       # v9: the headaches first (no voice), the v6 film faster; ends 0.48 s after the last word
N = int(SR * DUR)


def load(p):
    w = wave.open(str(p))
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).astype(np.float32) / 32768
    assert w.getframerate() == SR, w.getframerate()
    return a if a.shape[1] == 2 else np.repeat(a, 2, axis=1)


take = load(HERE / "take1.wav")
sfx = load(HERE.parent / "sfx" / "sfx_raw_vo.wav")
sfx = np.pad(sfx, ((0, max(0, N - len(sfx))), (0, 0)))[:N]

# (take start, take end, film time, text) — film times sit each phrase on its picture beat
import sys
sys.path.insert(0, str(HERE.parent))
from warp import ns                                              # v6 seconds -> film seconds (edit/warp.py)
PHRASES = [     # (take start, take end, film time = the v6 beat through the time map, text)
    (0.95, 1.92, ns(4.72), "Whatever you play,"),                  # the reel lands on the statement
    (2.39, 3.66, ns(6.75), "find a photographer for it."),         # the search bar rises, Football is typed
    (4.09, 4.76, ns(10.30), "See their work."),                    # the real photographer cards, REAL PORTFOLIOS.
    (5.30, 6.07, ns(15.00), "See their price."),                   # AJ's profile, CLEAR PRICES UPFRONT.
    (6.55, 8.89, ns(19.50), "Pick your date, and pay once they accept."),  # tap Sat 12; PAY ONCE THEY ACCEPT.
    (9.55, 10.77, ns(25.20), "Then just play."),                   # the push into match day
    (11.21, 12.69, ns(27.20), "Your photos come to you."),         # PHOTOS DELIVERED., the photo lands
    (13.49, 13.89, ns(32.99), "Outtakes."),                        # right after the beat drop on the lock
    (14.60, 17.32, ns(33.60), "Find a photographer at outtakes dot S G."),  # the CTA and the URL
]
for (a0, b0, t0, _), (a1, b1, t1, _) in zip(PHRASES, PHRASES[1:]):
    assert t0 + (b0 - a0) + 0.1 < t1, f"phrases overlap at {t0:.2f} s"
PAD0, PAD1, F0, F1 = 0.04, 0.07, 0.015, 0.045


def rms_db(x):
    m = x.mean(1)
    frames = m[: len(m) // 480 * 480].reshape(-1, 480)
    e = np.sqrt((frames ** 2).mean(1)) + 1e-9
    db = 20 * np.log10(e)
    voiced = db[db > db.max() - 30]
    return 20 * np.log10(np.sqrt(np.mean((10 ** (voiced / 20)) ** 2)))


vo = np.zeros((N, 2), np.float32)
pres = np.zeros(N, np.float32)                       # where the voice speaks (for ducking)
levels = []
for a, b, t, txt in PHRASES:
    seg = take[int((a - PAD0) * SR):int((b + PAD1) * SR)].copy()
    k0, k1 = int(F0 * SR), int(F1 * SR)
    seg[:k0] *= np.linspace(0, 1, k0)[:, None]
    seg[-k1:] *= np.linspace(1, 0, k1)[:, None]
    levels.append(rms_db(seg))
    vo_seg = seg
    s0 = int((t - PAD0) * SR)
    vo[s0:s0 + len(vo_seg)] += vo_seg
    pres[int((t - 0.06) * SR):int((t + b - a) * SR)] = 1.0   # duck 60 ms ahead, so the effects are down when the word starts

# level-match: every phrase to the median speech level (re-place with gains)
target = float(np.median(levels))
vo[:] = 0
for (a, b, t, txt), lv in zip(PHRASES, levels):
    seg = take[int((a - PAD0) * SR):int((b + PAD1) * SR)].copy()
    k0, k1 = int(F0 * SR), int(F1 * SR)
    seg[:k0] *= np.linspace(0, 1, k0)[:, None]
    seg[-k1:] *= np.linspace(1, 0, k1)[:, None]
    g = 10 ** ((target - lv) / 20)
    s0 = int((t - PAD0) * SR)
    vo[s0:s0 + len(seg)] += seg * g
    print(f"  {t:6.2f}s  {b - a:4.2f}s  {lv:6.1f} dB -> gain {target - lv:+5.1f} dB   {txt}")

# ducking: SFX down 12 dB while the voice speaks (80 ms in, 300 ms out)
def smooth(x, up, down):
    y = np.zeros_like(x); acc = 0.0
    au, ad = np.exp(-1 / (up * SR)), np.exp(-1 / (down * SR))
    for i in range(0, len(x), 48):                   # 1 ms steps, then held
        v = x[i]
        acc = (au * acc + (1 - au) * v) if v > acc else (ad * acc + (1 - ad) * v)
        y[i:i + 48] = acc
    return y

duck = 1 - (1 - 10 ** (-12 / 20)) * smooth(pres, 0.03 / 48, 0.30 / 48)
vo_gain = 10 ** ((-12 - target) / 20)               # voice speech level about -12 dBFS before loudness
mix = vo * vo_gain + sfx * 0.55 * duck[:, None]
def win_db(x, t0, t1):
    seg = x[int(t0 * SR):int(t1 * SR)].mean(1)
    return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
for a, b, t, txt in PHRASES:                          # house rule: the voice sits >= 8 dB above everything else while it speaks
    v, x = win_db(vo * vo_gain, t, t + b - a), win_db(sfx * 0.55 * duck[:, None], t, t + b - a)
    print(f"  voice over SFX {v - x:+5.1f} dB   {txt}")
k = int(0.03 * SR); e = int((DUR - 0.40) * SR)          # the last 0.40 s stays silent (30 ms fade into it, no click)
mix[e - k:e] *= np.linspace(1, 0, k)[:, None]; mix[e:] = 0.0
mix *= 0.89 / max(np.abs(mix).max(), 1e-6)
with wave.open(str(HERE / "vo_raw.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
lv = np.array(levels)
print(f"phrase levels before matching: spread {lv.max() - lv.min():.1f} dB; all matched to {target:.1f} dB")

# captions for the VO cut: one cue per phrase, on the film's timeline
def ts(t):
    ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
ends = [min(t + b - a + 0.25, (PHRASES[i + 1][2] - 0.05) if i + 1 < len(PHRASES) else DUR - 0.05) for i, (a, b, t, txt) in enumerate(PHRASES)]
srt = [f"{i + 1}\n{ts(t)} --> {ts(ends[i])}\n{txt}\n" for i, (a, b, t, txt) in enumerate(PHRASES)]
(HERE / "outtakes-launch-vo-v4.srt").write_text("\n".join(srt))
print("captions -> outtakes-launch-vo-v4.srt")
