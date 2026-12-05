# Soundtrack for "Dave Got Paid in Seagull": the narration (gain only), a light bouncy score (pizzicato, tuba,
# glockenspiel, brushes) that ducks under speech and drops out on the gags, and synthesized SFX locked to the same
# word timings the picture uses (voice/words.json, reactions 2 frames early). Master to -14 LUFS, peaks <= -1 dBTP.
# Uses the DSP / instrument / SFX kit from the cartoon-3d-short skill (dsp.py, instruments.py, sfx_gen.py, MIT).
# Run:  python3 audio/sound.py   ->  audio/mix.wav (48 kHz stereo 24-bit, 66.2 s)
import json
import os
import numpy as np
from dsp import SR, TAU, ns, tt, rng, lp, hp, bp, reson, colored, fades, place, pan, st, dbg, read_wav, write_wav, integrated, true_peak, modal
from instruments import m2f, pluck, brass, glock, brush, triangle, timpani, cymbal
from sfx_gen import whoosh, bird_chirps, stroll_step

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


# ---------------------------------------------------------------- small SFX
def env_exp(n, tau):
    return np.exp(-np.arange(n) / SR / tau)


def shutter():
    r = rng(1)
    a = hp(r.standard_normal(ns(0.02)), 2500) * env_exp(ns(0.02), 0.004)
    b = bp(r.standard_normal(ns(0.05)), 1500, 7000) * env_exp(ns(0.05), 0.008) * 0.8
    y = np.zeros(ns(0.12))
    y[: len(a)] += a
    y[ns(0.055): ns(0.055) + len(b)] += b
    return y * 0.9


def sparkle_chord(base=84, n=5, gap=0.05):
    y = np.zeros(ns(2.0))
    for i, m in enumerate([0, 4, 7, 12, 16][:n]):
        g = glock(m2f(base + m), 0.5, rng(10 + i), 1.6)
        y[ns(i * gap): ns(i * gap) + len(g)] += g
    return y


def squawk(f0=1050, dur=0.32, seed=3):
    r = rng(seed)
    t = tt(dur)
    f = f0 * (1.0 + 0.25 * np.exp(-t / 0.04)) * (1 - 0.35 * (t / dur) ** 1.5)
    ph = np.cumsum(TAU * f / SR)
    y = sum((1 / k ** 0.9) * np.sin(k * ph + r.uniform(0, TAU)) for k in range(1, 14))
    y = reson(y, 2300, 4) * 0.6 + reson(y, 1200, 3) * 0.4
    y += bp(r.standard_normal(len(t)), 1500, 5000) * 0.08
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.6
    return fades(y * e / (np.abs(y).max() + 1e-9), 0.003, 0.03)


def gull_call():
    y = np.zeros(ns(0.9))
    for i, (f, d) in enumerate([(1100, 0.26), (1000, 0.22), (900, 0.3)]):
        s = squawk(f, d, 3 + i)
        o = ns(i * 0.28)
        y[o: o + len(s)] += s
    return y


def ref_whistle():
    t = tt(0.85)
    f = 2650 + 120 * np.sign(np.sin(TAU * 28 * t)) * 0.5
    y = np.sin(np.cumsum(TAU * f / SR)) + 0.3 * np.sin(2 * np.cumsum(TAU * f / SR))
    e = np.clip(t / 0.02, 0, 1) * np.clip((0.85 - t) / 0.08, 0, 1)
    y = y * e * (1 + 0.15 * np.sin(TAU * 28 * t))
    return fades(y * 0.4 + bp(rng(4).standard_normal(len(t)), 2000, 6000) * 0.06 * e, 0.005, 0.03)


def kick_thud():
    t = tt(0.25)
    f = 60 + 90 * np.exp(-t / 0.02)
    y = np.sin(np.cumsum(TAU * f / SR)) * np.exp(-t / 0.06)
    y += lp(rng(5).standard_normal(len(t)), 1800) * np.exp(-t / 0.012) * 0.6
    return y


def achoo():
    r = rng(6)
    a = np.zeros(ns(1.1))
    # "ah... ah..." inhales (rising breathy vowel), then the "CHOO" burst
    for i, (st0, d, f0) in enumerate([(0.0, 0.25, 260), (0.3, 0.3, 300)]):
        t = tt(d)
        g = np.sin(np.cumsum(TAU * (f0 + 60 * t / d) / SR))
        v = reson(g + 0.4 * r.standard_normal(len(t)) * 0.2, 800, 5) + reson(g, 1250, 6) * 0.6
        a[ns(st0): ns(st0) + len(v)] += v * np.sin(np.pi * t / d) * 0.25
    t = tt(0.45)
    nz = r.standard_normal(len(t))
    ch = bp(nz, 2500, 7000) * np.exp(-t / 0.05) * 1.2
    oo = reson(np.sin(np.cumsum(TAU * 220 * (1 - 0.2 * t) / SR)) + 0.3 * nz, 400, 4) * np.clip((t - 0.04) / 0.02, 0, 1) * np.exp(-t / 0.18)
    a[ns(0.62): ns(0.62) + len(t)] += ch + oo * 0.5
    return a / np.abs(a).max()


def flaps(dur, rate=7.0):
    r = rng(8)
    y = np.zeros(ns(dur))
    k = 0.0
    while k < dur:
        b = bp(r.standard_normal(ns(0.08)), 200, 1200) * env_exp(ns(0.08), 0.025)
        place_m(y, b, k)
        k += 1 / rate
    return y


def place_m(buf, x, t):
    i = ns(t)
    a, b = max(0, i), min(len(buf), i + len(x))
    if b > a:
        buf[a:b] += x[a - i: b - i]


def net_swish():
    return whoosh(0.5, rng(9), 0.12, 1500, 5000, 0.7, 0.15) * 0.7


def pop(f=900):
    t = tt(0.1)
    y = np.sin(np.cumsum(TAU * f * (1 + 1.2 * np.exp(-t / 0.01)) / SR)) * np.exp(-t / 0.025)
    return y * 0.8


def cha_ching():
    y = np.zeros(ns(1.4))
    place_m(y, hp(rng(11).standard_normal(ns(0.05)), 3000) * env_exp(ns(0.05), 0.01) * 0.5, 0)
    for i, f in enumerate([2093, 2637, 3136]):
        place_m(y, modal(1.2, [(f, 1, 0.6), (f * 2.76, 0.3, 0.2)], rng(12 + i)) * 0.35, 0.12 + 0.02 * i)
    return y


def key_click(r):
    return bp(r.standard_normal(ns(0.03)), 1500, 6000) * env_exp(ns(0.03), 0.006) * r.uniform(0.4, 0.8)


def msg_whoosh():
    t = tt(0.3)
    y = np.sin(np.cumsum(TAU * (500 + 1400 * (t / 0.3) ** 2) / SR)) * np.sin(np.pi * t / 0.3) * 0.4
    return y + whoosh(0.3, rng(13), 0.2, 800, 3000, 0.7, 0.08) * 0.4


def seen_ding():
    """dull, deflating 'seen' ding: a soft low bell with a downward bend"""
    t = tt(1.2)
    f = 660 * (1 - 0.04 * (1 - np.exp(-t / 0.3)))
    ph = np.cumsum(TAU * f / SR)
    y = np.sin(ph) * np.exp(-t / 0.45) + 0.3 * np.sin(2.76 * ph) * np.exp(-t / 0.15)
    return lp(y, 2500) * 0.5


def ping():
    t = tt(0.6)
    y = np.sin(TAU * 1568 * t) * np.exp(-t / 0.18) + 0.4 * np.sin(TAU * 2349 * t) * np.exp(-t / 0.12)
    y[ns(0.09):] += (np.sin(TAU * 2093 * t) * np.exp(-t / 0.2))[: len(y) - ns(0.09)]
    return y * 0.35


def paper_flip(seed):
    r = rng(seed)
    t = tt(0.12)
    return bp(r.standard_normal(len(t)), 1500, 8000) * np.sin(np.pi * t / 0.12) ** 2 * 0.5


def laptop_close():
    y = np.zeros(ns(1.2))
    t = tt(0.8)
    place_m(y, bp(rng(14).standard_normal(len(t)), 300, 2000) * 0.05 * np.sin(np.pi * t / 0.8), 0)
    tc = tt(0.15)
    place_m(y, (lp(rng(15).standard_normal(len(tc)), 1200) * np.exp(-tc / 0.02) + np.sin(TAU * 110 * tc) * np.exp(-tc / 0.04)) * 0.7, 0.85)
    return y


def knock(n=3):
    y = np.zeros(ns(1.0))
    for i in range(n):
        tc = tt(0.12)
        k = reson(rng(16 + i).standard_normal(len(tc)), 180, 6) * np.exp(-tc / 0.03) + reson(rng(20 + i).standard_normal(len(tc)), 420, 8) * np.exp(-tc / 0.015)
        place_m(y, k * 0.6 / 3, i * 0.17)
    return y / (np.abs(y).max() + 1e-9) * 0.7


def door_slam(big=1.0):
    t = tt(0.6)
    y = np.sin(np.cumsum(TAU * (55 + 40 * np.exp(-t / 0.03)) / SR)) * np.exp(-t / 0.12)
    y += lp(rng(21).standard_normal(len(t)), 1500) * np.exp(-t / 0.03) * 0.7
    y += reson(rng(22).standard_normal(len(t)), 260, 10) * np.exp(-t / 0.08) * 0.15
    return y * big


def gulp(big=1.0):
    t = tt(0.35)
    f = 420 * np.exp(-t / 0.12) + 90
    y = np.sin(np.cumsum(TAU * f / SR)) * np.sin(np.pi * np.clip(t / 0.3, 0, 1)) ** 0.7
    y += np.sin(TAU * 70 * t) * np.exp(-((t - 0.18) / 0.05) ** 2) * 0.8 * big
    return lp(y, 1800) * 0.9 * big


def hope_chime():
    y = np.zeros(ns(2.0))
    for i, m in enumerate([72, 76, 79, 84]):
        place_m(y, glock(m2f(m), 0.45, rng(30 + i), 1.5), i * 0.08)
    return y


def record_scratch():
    t = tt(0.55)
    rate = 1 + 2.5 * np.sin(np.pi * t / 0.55) * np.sign(np.sin(TAU * 4 * t))
    nz = colored(len(t), rng(23), 0.0)
    y = bp(nz, 400, 3000) * np.abs(rate) * 0.3
    y += np.sin(np.cumsum(TAU * (300 * np.abs(rate)) / SR)) * 0.25
    return fades(y * np.clip((0.55 - t) / 0.1, 0, 1), 0.002, 0.05)


def shop_bell():
    y = np.zeros(ns(1.6))
    for i in range(3):
        place_m(y, modal(1.4, [(1760, 1, 0.5), (4400, 0.3, 0.1), (2640, 0.4, 0.3)], rng(40 + i)) * 0.3, i * 0.07)
    return y


def creak(dur=0.4):
    t = tt(dur)
    f = 180 + 120 * t / dur
    imp = (np.sin(np.cumsum(TAU * f / SR)) > 0.97).astype(float)
    return reson(imp, 700, 10) * 0.6 + reson(imp, 1500, 12) * 0.3


def ui_tick():
    t = tt(0.06)
    return np.sin(TAU * 2400 * t) * np.exp(-t / 0.012) * 0.4


def pay_chime():
    y = np.zeros(ns(1.6))
    for i, m in enumerate([79, 84, 88]):
        place_m(y, glock(m2f(m), 0.55, rng(50 + i), 1.4), i * 0.09)
    return y


def bonk():
    t = tt(0.7)
    y = np.sin(np.cumsum(TAU * (180 + 260 * np.exp(-t / 0.05)) / SR)) * np.exp(-t / 0.09)
    y += np.sin(np.cumsum(TAU * (420 + 60 * np.sin(TAU * 9 * t)) / SR)) * np.exp(-t / 0.25) * 0.35  # boing
    y += lp(rng(24).standard_normal(len(t)), 2000) * np.exp(-t / 0.01) * 0.5
    return y


def twinkle(dur=0.9):
    y = np.zeros(ns(dur + 0.6))
    for i in range(6):
        place_m(y, glock(m2f(96 + [0, 4, 7, 4, 0, 7][i]), 0.25, rng(60 + i), 0.5), i * dur / 6)
    return y


def fanfare():
    y = np.zeros(ns(1.8))
    for m, d0, dur in [(67, 0.0, 0.12), (67, 0.14, 0.12), (72, 0.28, 0.9)]:
        for k in [0, 4, 7]:
            place_m(y, brass(m2f(m + k - 12 if k else m - 12), dur, 0.8, rng(70 + m + k), "stab"), d0)
    return y / (np.abs(y).max() + 1e-9) * 0.8


def stamp():
    t = tt(0.25)
    y = lp(rng(25).standard_normal(len(t)), 900) * np.exp(-t / 0.03) + np.sin(TAU * 90 * t) * np.exp(-t / 0.05)
    return y * 0.7


def rustle(dur=0.6):
    t = tt(dur)
    nz = bp(rng(26).standard_normal(len(t)), 2000, 9000)
    am = np.abs(lp(rng(27).standard_normal(len(t)), 25))
    return nz * am / (am.max() + 1e-9) * np.sin(np.pi * t / dur) * 0.4


def logo_hit():
    y = np.zeros(ns(2.6))
    t = tt(2.0)
    place_m(y, np.sin(TAU * 55 * t) * np.exp(-t / 0.5) * 0.6, 0)
    place_m(y, sparkle_chord(79, 4, 0.04) * 0.8, 0.02)
    return y


def murmur(dur, seed=31):
    r = rng(seed)
    n = ns(dur)
    nz = bp(colored(n, r, 0.5), 250, 2200)
    am = 0.6 + 0.4 * np.abs(lp(r.standard_normal(n), 3))
    am /= am.max()
    return nz * am * 0.12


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

# ---------------------------------------------------------------- score: bouncy pizz + tuba + glock + brushes, 112 bpm
BPM = 112
beat = 60 / BPM
mus = np.zeros((2, N))
prog = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [53, 57, 60]), (43, [55, 59, 62])]  # C Am F G
melody = [76, None, 79, 76, 74, None, 72, None, 74, 76, None, 74, 72, None, 67, None]


def M(t, x, g=1.0, p=0.0):
    place(mus, pan(np.asarray(x, float), p), t, g)


def section(t0, t1, bright=1.0, seed=0):
    r = rng(100 + seed)
    nb = int((t1 - t0) / beat)
    for b in range(nb):
        t = t0 + b * beat
        bar = (b // 4) % 4
        root, chord = prog[bar]
        if b % 2 == 0:
            M(t, brass(m2f(root - 12 + (7 if b % 4 == 2 else 0)), beat * 0.6, 0.55, r, "tuba"), 0.55)
        else:
            for k, m in enumerate(chord):
                M(t + 0.004 * k, pluck(m2f(m), 0.45, r, 0.5, 0.6), 0.22, -0.4 + 0.4 * k)
        M(t + beat / 2, brush(0.35, r), 0.25, 0.3)
        if b % 2 == 1:
            M(t, brush(0.5, r, 0.2), 0.3, -0.2)
        mel = melody[(b * 2) % 16]
        if bright > 0.5 and mel and (b // 16) % 2 == 1:
            M(t, glock(m2f(mel + 12), 0.3, r, 1.0), 0.18 * bright, 0.25)


# drops: likes silence, smash cut to the drawer, the final hold
S1 = [(0.0, 16.9, 1.0), (17.35, w(120) - L, 1.0), (w(127) - L, w(150) - L, 0.6), (w(150) - L, 61.3, 1.2)]
for i, (a, b, br) in enumerate(S1):
    sec = np.zeros((2, N))
    mus_save = mus
    mus = sec
    section(a, b + beat, br, i)
    mus = mus_save
    fade = np.ones(N)
    ia, ib = ns(a), min(N, ns(b))
    fade[:ia] = 0
    fo = ns(0.08 if i < 3 else 0.9)
    fade[ib:] = 0
    fade[max(ia, ib - fo):ib] *= np.linspace(1, 0, ib - max(ia, ib - fo))
    mus += sec * fade[None, :]

# ---------------------------------------------------------------- mix
vo, sr = read_wav(os.path.join(ROOT, "voice", "voice.wav"))
assert sr == SR, sr
voice = np.zeros((2, N))
v = vo[0][: N]
voice[:, : len(v)] = v[None, :]
# duck the music under speech (key = words.json)
key = np.zeros(N)
for x in W:
    key[ns(x["s"] - 0.05): ns(x["e"] + 0.1)] = 1
ker = np.hanning(ns(0.25)); ker /= ker.sum()
key = np.convolve(key, ker, "same")
duck = dbg(-7.0 * key)
mus *= duck[None, :]

vl = integrated(voice)
voice *= dbg(-17.0 - vl)
mus *= dbg(-27.0 - integrated(mus))
sfx *= dbg(-23.0 - integrated(sfx))
mix = voice + mus + sfx
mix *= dbg(-14.0 - integrated(mix))
# look-ahead peak limiter to -1.2 dBTP
ceil = dbg(-1.5)
pk = np.abs(mix).max(axis=0)
need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
win = ns(0.005)
from scipy.ndimage import minimum_filter1d
g = minimum_filter1d(need, size=2 * win + 1)
rel = np.ones_like(g)
k2 = np.exp(-1 / (0.08 * SR))
acc = 1.0
for i in range(N):  # release smoothing (attack is instant thanks to the look-ahead minimum)
    acc = g[i] if g[i] < acc else acc * k2 + g[i] * (1 - k2)
    rel[i] = acc
mix *= rel[None, :]
mix = fades(mix, 0.002, 0.3) if mix.ndim == 1 else np.stack([fades(mix[0], 0.002, 0.3), fades(mix[1], 0.002, 0.3)])
write_wav(os.path.join(HERE, "mix.wav"), mix)
print("dur %.2f s  integrated %.1f LUFS  true peak %.2f dBTP" % (N / SR, integrated(mix), true_peak(mix)))
