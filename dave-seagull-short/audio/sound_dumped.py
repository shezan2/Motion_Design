# Soundtrack for episode 2, "Dave Gets Dumped": narration (voice/ep2), the series score in four spans that cut on the
# gags (the dump, the deadpan), and SFX locked to the picture's word timings (reactions 2 frames early).
# Run:  python3 audio/sound_dumped.py  ->  audio/mix-dumped.wav (48 kHz stereo 24-bit, ~33 s)
import json
import os
import numpy as np
from sfxlib import *  # noqa: F401,F403  (SR, ns, tt, rng, place, pan, the SFX and score/master)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W = json.load(open(os.path.join(ROOT, "voice", "ep2", "words.json")))
w = lambda i: W[i]["s"]
L = 2 / 30
VOICE_END = 30.45
N = ns(round((VOICE_END + 2.6) * 30) / 30)

sfx = np.zeros((2, N))


def S(t, x, g=1.0, p=0.0):
    place(sfx, pan(np.asarray(x, float), p), t, g)


def buzz(dur=0.5):
    """phone vibrating on a desk: two pulses of a low rattle"""
    t = tt(dur)
    gate = ((t % 0.25) < 0.17).astype(float)
    y = np.sin(TAU * 170 * t) * (0.6 + 0.4 * np.sign(np.sin(TAU * 34 * t)))
    y += bp(rng(80).standard_normal(len(t)), 300, 1800) * 0.25
    return lp(y * gate, 2500) * 0.5


def mynah_call(seed=81):
    """a short whistled two-note mynah call"""
    y = np.zeros(ns(0.5))
    for i, (f0, f1) in enumerate([(1800, 2600), (2400, 1500)]):
        t = tt(0.16)
        f = f0 + (f1 - f0) * t / 0.16
        s = np.sin(np.cumsum(TAU * f / SR)) * np.sin(np.pi * t / 0.16) ** 0.8
        place_m(y, s * 0.6, i * 0.2)
        place_m(y, squawk(f0 * 0.6, 0.12, seed + i) * 0.15, i * 0.2)
    return y


# the hook: a sweet open, then the scratch on "dumps"
S(0.02, hope_chime(), 0.5)
S(0.15, twinkle(0.6), 0.25)
S(w(2) - L, record_scratch(), 0.9)
S(w(4) - L, ping(), 0.6, 0.2)
S(w(8) - L, pop(1300), 0.7)
S(w(8) - L + 0.05, twinkle(0.4), 0.3)
# camera
S(w(13) - L, shutter(), 1.0)
S(w(13) - L + 0.02, sparkle_chord(84), 0.5)
# the pitches
S(w(14) - L, murmur(w(29) - L - (w(14) - L), 41), 1.0)
S(w(14) - L + 0.1, ref_whistle(), 0.45, -0.3)
for tt0 in [w(16) - 0.05, w(18) - 0.05, w(21) - 0.05]:
    S(tt0, shutter(), 0.5)
S(w(20) - L, whoosh(0.4, rng(42), 0.2, 600, 3000, 0.7, 0.1), 0.5, -0.2)
S(w(22) - L, whoosh(0.35, rng(43), 0.15, 600, 3000, 0.7, 0.1), 0.6, 0.2)
S(w(22) - L + 0.05, pop(900), 0.4, 0.2)
for i in range(6):
    S(w(25) - L + i * 0.12, pop(1000 + 90 * i), 0.55, (-1) ** i * 0.4)
r = rng(44)
for i in range(6):
    S(w(27) - L + 0.1 + i * 0.22, stroll_step(r, 0.4), 0.3, -0.5 if i % 2 else 0.5)
S(w(28) - L + 0.2, mynah_call(), 0.35, 0.3)
# Outtakes
S(w(29) - L, whoosh(0.9, rng(45), 0.5, 300, 2500, 0.8, 0.3), 0.5)
S(w(29) - L + 0.3, shop_bell(), 0.4, -0.3)
r = rng(46)
for i in range(5):
    S(w(33) - L - 0.5 + i * 0.25, stroll_step(r, 0.4), 0.3, -0.4 if i % 2 else 0.4)
S(w(37) - L, ui_tick(), 0.8)
S(w(41) - L, pay_chime(), 0.6)
for k in range(20):
    S(w(43) - L + k * 0.05, ui_tick(), 0.35 + 0.02 * k, (-1) ** k * 0.3)
S(w(48) - L, fanfare(), 0.6)
S(w(48) - L, sparkle_chord(91, 4, 0.04), 0.4)
# she texts
S(w(51) - L, buzz(), 0.9)
S(w(51) - L + 0.05, ping(), 0.4)
r = rng(47)
for k in range(4):
    S(w(52) - L - 0.3 + k * 0.07, key_click(r), 0.5)
S(w(52) - L, msg_whoosh(), 0.5)
S(w(56) - L + 0.2, twinkle(0.5), 0.3)
S(w(60) - L, whoosh(0.5, rng(48), 0.25, 500, 3500, 0.8, 0.15), 0.6)
S(w(60) - L + 0.45, pay_chime(), 0.45)
S(w(61) - L, msg_whoosh(), 0.5)
# full price
S(w(74) - L, stamp(), 1.0)
S(w(74) - L + 0.05, cha_ching(), 0.6, 0.2)
# the mynah
r = rng(49)
for k in range(5):
    S(w(76) - L + k * 0.18, ui_tick() * 0.3, 0.4, -0.3)  # tiny hops
S(w(77) - L, mynah_call(83), 0.45, -0.2)
S(w(78) - L, whoosh(0.45, rng(50), 0.15, 800, 4000, 0.7, 0.1), 0.6)
S(w(78) - L + 0.05, flaps(1.2, 11), 0.5, 0.3)
S(w(80) - L + 0.1, shutter(), 0.9)
S(w(80) + 0.2, mynah_call(85), 0.35, 0.5)
S(VOICE_END + 0.05, logo_hit(), 0.8)

# score: in on the camera, out at "Then she texts" (a breath), back for the hope, cut dead on the deadpan, out bright
mus = score(N, [
    (w(9) - L, w(49) - L, 1.0, 0.25),
    (w(52) - L, w(67) - L, 0.7, 0.05),
    (w(71) - L, VOICE_END + 0.6, 1.2, 0.8),
])
master(os.path.join(ROOT, "voice", "ep2", "voice.wav"), W, sfx, mus, N, os.path.join(HERE, "mix-dumped.wav"))
