# Soundtrack for "Dave Got Paid in Seagull": the narration (gain only), a light bouncy score (pizzicato, tuba,
# glockenspiel, brushes) that ducks under speech and drops out on the gags, and synthesized SFX locked to the same
# word timings the picture uses (voice/words.json, reactions 2 frames early). Master to -14 LUFS, peaks <= -1 dBTP.
# SFX, score and master bus live in sfxlib.py (shared by every episode).
# Run:  python3 audio/sound.py   ->  audio/mix.wav (48 kHz stereo 24-bit, 66.2 s)
import json
import os
import numpy as np
from sfxlib import *  # noqa: F401,F403  (SR, ns, rng, place, pan, the SFX and score/master)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W = json.load(open(os.path.join(ROOT, "voice", "words.json")))
w = lambda i: W[i]["s"]
L = 2 / 30
FPS = 30
VOICE_END = 63.62
DUR = round((VOICE_END + 2.6) * FPS) / FPS
N = ns(DUR)
R = rng(7)


# ---------------------------------------------------------------- SFX timeline (seconds, mono, gain)
sfx = np.zeros((2, N))


def S(t, x, g=1.0, p=0.0):
    place(sfx, pan(np.asarray(x, float), p), t, g)


S(w(5) - L, shutter(), 1.0)
S(w(5) - L + 0.02, sparkle_chord(84), 0.5)
S(w(14) - L, gull_call(), 0.55, 0.2)
S(w(15) - L, murmur(14.63 - (w(15) - L)), 1.0)
S(w(15) - L + 0.1, ref_whistle(), 0.5, -0.3)
S(w(15) - L, bird_chirps(8.0, rng(32), 0.3, "sparrow") if True else 0, 0.15, 0.4)
S(w(23) - 0.05, shutter(), 0.8)
S(w(29) - L, kick_thud(), 1.0)
S(w(34) - L - 0.62, achoo(), 0.7, 0.2)
S(12.25, net_swish(), 0.6)
S(w(37) - L - 0.4, flaps(1.9), 0.5, -0.2)
S(w(43) - L, shutter(), 1.0)
S(w(43) - L + 0.03, sparkle_chord(88), 0.55)
for tt0 in [16.0, 16.27, w(48) - L]:
    S(tt0, pop(1000), 0.6)
S(w(51) - L, pop(1200), 0.6)
S(w(55) - L, pop(1300), 0.6)
S(w(54) - L, pop(1100), 0.5)
S(w(60) - L, cha_ching(), 0.6, 0.2)
r = rng(33)
k = w(61) - L
while k < w(66) - L - 0.1:
    S(k, key_click(r), 0.7)
    k += r.uniform(0.07, 0.16)
S(w(66) - L, msg_whoosh(), 0.6)
S(w(74) - L, seen_ding(), 0.9)
for i in range(5):
    S(w(75) - L + i * 0.14, paper_flip(34 + i), 0.6)
S(w(78) - L, ping(), 0.7, 0.2)
S(w(85) - L, ping(), 0.7, -0.2)
S(28.95, laptop_close(), 0.8)
S(w(94) - L + 0.02, knock(), 0.8)
S(w(99) - L, flaps(0.35, 9), 0.5)
S(w(99) - L + 0.05, squawk(950, 0.25, 9), 0.3, 0.2)
for i, (te, big) in enumerate([(w(107), 0.8), (w(111), 0.9), (w(114), 1.2)]):
    S(te - 0.12, gulp(big), 0.9)
S(w(119) - L, hope_chime(), 0.6)
S(w(120) - L, record_scratch(), 0.8)
S(w(140) - L, shop_bell(), 0.5, -0.3)
S(w(149) - L - 0.12, creak(0.3), 0.6, -0.3)
S(w(149) - L + 0.16, door_slam(0.9), 0.9, -0.2)
S(w(150) - L, whoosh(0.9, rng(35), 0.5, 300, 2500, 0.8, 0.3), 0.5)
r = rng(36)
for i in range(6):
    S(w(155) - L - 0.6 + i * 0.25, stroll_step(r, 0.4), 0.35, -0.4 if i % 2 else 0.4)
S(w(156) - L, ui_tick(), 0.7)
S(w(159) - L, ui_tick(), 0.9)
S(w(163) - L, pay_chime(), 0.6)
S(w(166) - L, pop(800), 0.6, -0.3)
S(w(168) - L, pop(850), 0.6, 0.3)
S(w(171) - L - 0.5, flaps(0.5, 10), 0.5, 0.4)
S(w(171) - L, bonk(), 0.9)
S(w(171) - L + 0.1, twinkle(), 0.35)
S(w(172) - L, pay_chime(), 0.45)
S(w(175) - L, squawk(1000, 0.22, 12), 0.35, 0.3)
S(w(184) - L, fanfare(), 0.6)
S(w(184) - L, sparkle_chord(91, 4, 0.04), 0.4)
for i in range(3):
    S(w(191) - L + i * 0.15, stamp(), 0.8)
r = rng(37)
for i in range(5):
    S(w(194) - L + i * 0.29, stroll_step(r, 0.5), 0.4)
S(w(194) - L + 0.05, door_slam(0.35), 0.5)
S(60.6, rustle(0.8), 0.7)
S(w(204) - L, seen_ding(), 1.0)
S(VOICE_END + 0.05, logo_hit(), 0.8)

# ---------------------------------------------------------------- score (drops: likes silence, smash cut to the drawer, the final hold)
mus = score(N, [(0.0, 16.9, 1.0, 0.08), (17.35, w(120) - L, 1.0, 0.08), (w(127) - L, w(150) - L, 0.6, 0.08), (w(150) - L, 61.3, 1.2, 0.9)])
master(os.path.join(ROOT, "voice", "voice.wav"), W, sfx, mus, N, os.path.join(HERE, "mix.wav"))
