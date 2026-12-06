# Shared sound kit for the Dave episodes: synthesized SFX, the bouncy score and the master bus.
# Built on the cartoon-3d-short skill's dsp.py / instruments.py / sfx_gen.py (MIT, see LICENSE-cartoon-3d-short).
import numpy as np
from scipy.ndimage import minimum_filter1d
from dsp import SR, TAU, ns, tt, rng, lp, hp, bp, reson, colored, fades, place, pan, st, dbg, read_wav, write_wav, integrated, true_peak, modal
from instruments import m2f, pluck, brass, glock, brush, triangle, timpani, cymbal
from sfx_gen import whoosh, bird_chirps, stroll_step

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



# ---------------------------------------------------------------- score: bouncy pizz + tuba + glock + brushes, 112 bpm, C Am F G
BPM = 112
BEAT = 60 / BPM
PROG = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [53, 57, 60]), (43, [55, 59, 62])]
MELODY = [76, None, 79, 76, 74, None, 72, None, 74, 76, None, 74, 72, None, 67, None]


def _section(buf, t0, t1, bright, seed):
    r = rng(100 + seed)
    nb = int((t1 - t0) / BEAT)
    for b in range(nb):
        t = t0 + b * BEAT
        root, chord = PROG[(b // 4) % 4]
        if b % 2 == 0:
            place(buf, pan(brass(m2f(root - 12 + (7 if b % 4 == 2 else 0)), BEAT * 0.6, 0.55, r, "tuba")), t, 0.55)
        else:
            for k, m in enumerate(chord):
                place(buf, pan(pluck(m2f(m), 0.45, r, 0.5, 0.6), -0.4 + 0.4 * k), t + 0.004 * k, 0.22)
        place(buf, pan(brush(0.35, r), 0.3), t + BEAT / 2, 0.25)
        if b % 2 == 1:
            place(buf, pan(brush(0.5, r, 0.2), -0.2), t, 0.3)
        mel = MELODY[(b * 2) % 16]
        if bright > 0.5 and mel and (b // 16) % 2 == 1:
            place(buf, pan(glock(m2f(mel + 12), 0.3, r, 1.0), 0.25), t, 0.18 * bright)


def score(N, spans):
    """spans: [(start, end, brightness, fade_out_s)]: the score plays in each span and stops dead (or fades) at its end"""
    mus = np.zeros((2, N))
    for i, (a, b, br, fo) in enumerate(spans):
        sec = np.zeros((2, N))
        _section(sec, a, b + BEAT, br, i)
        g = np.ones(N)
        ia, ib = ns(a), min(N, ns(b))
        g[:ia] = 0
        g[ib:] = 0
        k = ns(fo)
        g[max(ia, ib - k):ib] *= np.linspace(1, 0, ib - max(ia, ib - k))
        mus += sec * g[None, :]
    return mus


def master(voice_path, words, sfx, mus, N, out_path, duck_db=-7.0):
    """voice at -17, music at -27 (ducked under speech), SFX at -23 LUFS; the sum to -14 LUFS, peaks limited to -1.5 dBFS"""
    vo, sr = read_wav(voice_path)
    assert sr == SR, sr
    voice = np.zeros((2, N))
    v = vo[0][:N]
    voice[:, :len(v)] = v[None, :]
    key = np.zeros(N)
    for x in words:
        key[ns(max(0, x["s"] - 0.05)): ns(x["e"] + 0.1)] = 1
    ker = np.hanning(ns(0.25)); ker /= ker.sum()
    mus = mus * dbg(duck_db * np.convolve(key, ker, "same"))[None, :]
    voice *= dbg(-17.0 - integrated(voice))
    mus *= dbg(-27.0 - integrated(mus))
    sfx = sfx * dbg(-23.0 - integrated(sfx))
    mix = voice + mus + sfx
    mix *= dbg(-14.0 - integrated(mix))
    ceil = dbg(-1.5)
    need = np.minimum(1.0, ceil / np.maximum(np.abs(mix).max(axis=0), 1e-9))
    g = minimum_filter1d(need, size=2 * ns(0.005) + 1)
    rel = np.ones_like(g); k2 = np.exp(-1 / (0.08 * SR)); acc = 1.0
    for i in range(N):
        acc = g[i] if g[i] < acc else acc * k2 + g[i] * (1 - k2)
        rel[i] = acc
    mix *= rel[None, :]
    mix = np.stack([fades(mix[0], 0.002, 0.3), fades(mix[1], 0.002, 0.3)])
    write_wav(out_path, mix)
    print("%s: %.2f s  integrated %.1f LUFS  true peak %.2f dBTP" % (out_path, N / SR, integrated(mix), true_peak(mix)))
