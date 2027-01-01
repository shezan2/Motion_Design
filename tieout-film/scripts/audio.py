"""Soundtrack for the film: original score + effects + guide voice, all placed on src/film.json.
Writes public/mix.wav (with voice) and public/bed.wav (music and effects only, to record your own voice over).
Needs numpy and scipy. Usage: python3 scripts/audio.py"""
import json, pathlib
from math import gcd
import numpy as np
from scipy import signal as ss
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
R = pathlib.Path(__file__).parent.parent
film = json.loads((R / "src/film.json").read_text()); DUR, BL = film["duration"], film["blocks"]
S = {k: v for b in BL.values() for k, v in b["scenes"].items()}; V = {k: v for b in BL.values() for k, v in b["vo"].items()}  # block clocks
VO = {k: b["at"] + v for b in BL.values() for k, v in b["vo"].items()}  # film clock
OFF = 0.0
def clock(block):  # everything placed after this call is in that block's seconds
    global OFF; OFF = BL[block]["at"]
SR = 48000; N = int(DUR * SR); rng = np.random.default_rng(7)
DUCK, MUSIC = 0.55, 0.40  # how far music drops under the voice, and its level
music = np.zeros((N, 2)); verb = np.zeros((N, 2)); fx = np.zeros((N, 2)); voice = np.zeros(N)

def put(bus, x, t, g=1.0, pan=0.0):
    i = int((t + OFF) * SR)
    if i >= N or i < 0: return
    x = x[: N - i]
    if x.ndim == 1: x = np.stack([x * np.sqrt((1 - pan) / 2) * 1.414, x * np.sqrt((1 + pan) / 2) * 1.414], 1)
    bus[i:i + len(x)] += x * g
T = lambda d: np.arange(int(d * SR)) / SR
env = lambda d, a, k: np.minimum(1, T(d) / a) * np.exp(-T(d) * k)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def filt(x, f, kind="low", o=2): return ss.sosfilt(ss.butter(o, f, kind, fs=SR, output="sos"), x)
def noise(d): return rng.standard_normal(int(d * SR))

# ---- instruments
def pluck(m, d=0.55, bright=1.0):
    t = T(d); f = hz(m); mod = np.exp(-t * 22) * 2.2 * bright
    x = np.sin(2 * np.pi * f * t + mod * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 8) + 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 14)
    return x * np.minimum(1, t / 0.002) * np.minimum(1, (d - t) / 0.03)
def saw(f, t): 
    n = int(min(24, 9000 / f)); return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, n + 1))
def pad(ms, d, cut=1400):
    t = T(d); L = sum(saw(hz(m) * 1.003, t) for m in ms); Rr = sum(saw(hz(m) * 0.997, t) for m in ms)
    e = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.45)
    return np.stack([filt(L, cut) * e, filt(Rr, cut) * e], 1) / len(ms)
def sub(m, d): t = T(d); return (np.sin(2 * np.pi * hz(m) * t) + 0.25 * np.sin(4 * np.pi * hz(m) * t)) * np.minimum(1, t / 0.012) * np.minimum(1, (d - t) / 0.06)
def kick(): t = T(0.32); return np.sin(2 * np.pi * (46 * t + 5.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 11)
def hat(d=0.05): return filt(noise(d), 7500, "high") * np.exp(-T(d) * 75)
def clap(): return filt(noise(0.16), [1100, 5200], "band") * np.exp(-T(0.16) * 30)

# ---- score: 100 BPM, one bar = 2.4 s, every scene cut lands on the grid
B = 0.6
D1 = [(38, [62, 65, 69]), (34, [58, 62, 65]), (41, [60, 65, 69]), (36, [60, 64, 67])]    # Dm Bb F C
D2 = [(41, [65, 69, 72]), (36, [64, 67, 72]), (38, [65, 69, 74]), (34, [62, 65, 70])]    # F C Dm Bb
def bars(t0, t1, prog, o):
    n = 0; t = t0
    while t < t1 - 1e-6:
        root, ch = prog[n % 4]; span = min(2.4, t1 - t)
        if o.get("pad"): put(music, pad([c - 12 for c in ch] + [ch[1]], span + 0.4, o.get("cut", 1300)), t, o["pad"]); put(verb, pad(ch, span + 0.4, 1800), t, o["pad"] * 0.35)
        if o.get("sub"):
            for b in ([0, 1.5, 2.5] if o.get("drive") else [0]):
                if b * B < span: put(music, sub(root, min((0.85 if o.get("drive") else 2.2), span - b * B)), t + b * B, o["sub"])
        arp = [0, 2, 1, 2, 0, 1, 2, 1, 0, 2, 1, 2, 1, 0, 2, 1]
        for i in range(16):
            s = t + i * B / 4
            if s >= t1 - 1e-6: break
            if o.get("arp") and (i % 2 == 0 or o.get("dense")):
                m = ch[arp[i]] + (12 if o.get("oct") and i % 4 == 2 else 0); g = o["arp"] * (1 if i % 4 == 0 else 0.68)
                put(music, pluck(m, bright=o.get("bright", 1)), s, g, pan=0.45 * (-1) ** i); put(verb, pluck(m), s, g * 0.5)
            if o.get("tick") and i % 2 == 0: put(music, hat(), s, o["tick"] * (1 if i % 4 == 2 else 0.5), 0.15)
            if o.get("kick") and i % 4 == 0: put(music, kick(), s, o["kick"])
            if o.get("clap") and i in (4, 12): put(music, clap(), s, o["clap"])
        t += 2.4; n += 1
END = BL["hook"]["at"] + S["hookEnd"]  # the freeze, in film seconds
bars(0.0, S["gap"], D1, dict(sub=0.28, arp=0.13, dense=1, tick=0.10, kick=0.34, pad=0.10, cut=1500))
bars(S["gap"], 19.2, D1, dict(sub=0.24, arp=0.12, tick=0.11, kick=0.28, pad=0.05, bright=0.7))
bars(19.2, END, D1, dict(sub=0.20, arp=0.10, tick=0.10, bright=0.5))
clock("body")
bars(S["trades"], S["rekey"], D1, dict(sub=0.26, arp=0.13, tick=0.10, kick=0.30, pad=0.05, bright=0.8))
bars(S["rekey"] , 32.4, D1, dict(sub=0.26, arp=0.13, dense=1, tick=0.12, kick=0.30, pad=0.05, bright=0.8))
bars(33.6, S["read"], D2, dict(sub=0.30, drive=1, arp=0.15, tick=0.13, kick=0.42, clap=0.10, pad=0.07))
bars(S["read"], S["math"], D2, dict(sub=0.30, drive=1, arp=0.15, dense=1, tick=0.13, kick=0.42, clap=0.10, pad=0.07))
bars(S["math"], S["review"], D2, dict(sub=0.20, arp=0.16, dense=1, tick=0.10, bright=1.3))
bars(S["review"], S["engine"], D2, dict(sub=0.30, drive=1, arp=0.14, tick=0.13, kick=0.42, clap=0.10, pad=0.07))
bars(S["engine"], S["wedge"], D2, dict(sub=0.30, drive=1, arp=0.15, dense=1, oct=1, tick=0.14, kick=0.44, clap=0.12, pad=0.09, cut=1900))
bars(S["wedge"], S["wedgeEnd"], D2, dict(sub=0.34, drive=1, arp=0.17, dense=1, oct=1, tick=0.15, kick=0.48, clap=0.14, pad=0.13, cut=2800, bright=1.4))
clock("close")
# resolved final chord on the name, then again, higher, on "Get paid."
for t, ch, g, d in [(V["c1"], [53, 60, 65, 69, 72], 0.15, 4.4), (V["c2"] + 1.14, [65, 69, 72, 79], 0.10, 2.3)]:
    put(music, pad(ch, d, 2200), t, g); put(verb, pad(ch, d, 2600), t, g * 0.6)
    for i, m in enumerate(ch): put(music, pluck(m + 12, 1.4), t + i * 0.045, 0.16); put(verb, pluck(m + 12, 1.4), t + i * 0.045, 0.14)
put(music, sub(41, 3.6) * np.exp(-T(3.6) * 0.8), V["c1"], 0.34)
# the freeze: everything stops dead
i0, i1 = int(END * SR), int((BL["body"]["at"] + S["trades"]) * SR); music[i0:i1] = 0; verb[i0:i1] = 0
ir = np.stack([filt(noise(1.9), 5200) * np.exp(-T(1.9) * 3.4) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([ss.fftconvolve(verb[:, c], ir[:, c])[:N] for c in (0, 1)], 1); wet[i0:i1] = 0
music += wet * 0.55

# ---- effects, on the same seconds the picture uses
def whoosh(d=0.7, lo=300, hi=3800, peak=0.55):
    t = T(d) / d; x = noise(d); a, b = filt(x, lo * 2), filt(x, [lo, hi], "band"); return (a * (1 - t) + b * t) * np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.6)
def thud(f=52, d=0.5, k=9): t = T(d); return np.sin(2 * np.pi * (f * t + 3 * (1 - np.exp(-t * 40)))) * np.exp(-t * k) + 0.25 * filt(noise(d), 900) * np.exp(-t * 45)
def click(f=2400, d=0.03): t = T(d); return (np.sin(2 * np.pi * f * t) * 0.6 + 0.5 * filt(noise(d), 3000, "high")) * np.exp(-t * 190)
def slap(): return filt(noise(0.12), [500, 4200], "band") * np.exp(-T(0.12) * 42)
def chime(ms, d=1.1): return sum(np.pad(pluck(m, d - j * 0.07, 0.6), (int(j * 0.07 * SR), 0))[: int((d - 0.3) * SR)] for j, m in enumerate(ms))
def glass(d=1.5): t = T(d); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(2093, 5), (3136, 7), (4410, 9), (5920, 12)]) * 0.3 + filt(noise(d), 5500, "high") * np.exp(-t * 28)
clock("open")
put(fx, whoosh(0.9, peak=.7), 6.65, 0.3); put(fx, thud(46, 0.9, 6), 5.55, 0.7)
for i in range(60): put(fx, click(1500, 0.02), 0.6 + 4.9 * (i / 60) ** 0.9, 0.10, rng.uniform(-.6, .6))
for i in range(25): put(fx, click(1700), 9.08 + i * 0.041, 0.16, -0.6 + i * 0.02)
for i in range(57): put(fx, click(1700 if i < 25 else 1250), 11.6 + i * 0.0255, 0.16 if i < 25 else 0.22, -0.6 + i * 0.022)
put(fx, thud(55, 0.6, 8), 12.95, 0.65)
for i in range(4): put(fx, slap(), V["o3"] + 2.6 + i * 0.24, 0.5, 0.3)
put(fx, whoosh(1.0, peak=.75), 18.85, 0.36)
clock("body")
for s in ["rekey", "rulebook", "read", "backtest", "engine", "wedge"]: put(fx, whoosh(), S[s] - 0.05, 0.30)
put(fx, whoosh(0.6), S["review"] - 0.1, 0.28)
clock("hook")
put(fx, thud(60), V["h1"] + 0.66, 0.55); put(fx, filt(noise(0.35), [1500, 6000], "band") * env(0.35, .05, 5), V["h2"] + 2.0, 0.09)
put(fx, click(1500), V["h2"] + 2.45, 0.3)
put(fx, whoosh(1.1, peak=.7), 5.9, 0.26); put(fx, thud(44, 0.8, 6), V["h3"] + 1.3, 0.95); put(fx, slap(), V["h3"] + 1.31, 0.7); put(fx, whoosh(1.0), 8.6, 0.24)
clock("body")
put(fx, glass(), S["freeze"], 0.42); put(fx, thud(36, 1.4, 3), S["freeze"], 0.7)
d = 4.8; put(fx, filt(noise(d), [250, 900], "band") * np.minimum(1, T(d) / .8) * np.minimum(1, (d - T(d)) / .4), S["freeze"], 0.035)
for i in range(30): put(fx, click(1900 if i % 2 else 1600), 14.15 + 1.2 * i / 29, 0.22, -0.7 + 1.4 * i / 30)
for j in range(2): put(fx, thud(70, 0.35, 12), V["f3"] + j * 0.12, 0.5)
put(fx, whoosh(0.9), 17.95, 0.3); put(fx, filt(noise(1.5), [2500, 7000], "band") * env(1.5, .2, 1.2), V["p1"] + 1.3, 0.045)
for j in range(24): put(fx, pluck(74 + [0, 3, 7, 10, 12][j % 5], 0.2), V["p1"] + 1.35 + j * 0.058, 0.035, -0.3 + j / 40)
for j in range(2): put(fx, thud(110, 0.25, 16), V["p1"] + 1.98 + j * 0.14, 0.35)
put(fx, thud(42, 0.8, 7), V["p1"] + 2.78, 0.85)
for i in range(8):
    for j in range(6): put(fx, click(2900 + 300 * rng.random(), 0.02), 23.35 + i * 0.36 + j * 0.045, 0.10 + 0.06 * rng.random(), 0.3)
for i in range(4):
    t = 27.0 + i * 0.42; put(fx, whoosh(0.35), t - 0.05, 0.13, 0.4)
    for j in range(9): put(fx, click(3000, 0.02), t + 0.7 + j * 0.05, 0.08, 0.4)
    put(fx, slap(), V["p3"] + 0.3 + i * 0.32, 0.55, 0.3)
put(fx, whoosh(0.8, peak=.9), 32.3, 0.34)
for i in range(6): put(fx, click(1300), S["reveal"] + 0.3 + i * 0.085, 0.25); put(fx, thud(120, 0.2, 20), S["reveal"] + 0.64 + i * 0.085, 0.25)
put(fx, chime([77, 81, 84]), S["reveal"] + 1.25, 0.14)
for s in (102, 140, 185, 252): t = 38 + s / 300 * 4.6; put(fx, pluck(81, 0.3), t, 0.13, -0.3); put(fx, slap(), t + 0.52, 0.28, 0.4)
for i in range(6): put(fx, slap(), 43.98 + i * 0.13, 0.45, -0.2 + i * 0.14)
put(fx, whoosh(1.2, 900, 6500), V["s2"] + 1.85, 0.16)
for i in range(6): put(fx, pluck(76 + [0, 2, 4, 7, 9, 12][i], 0.3), V["s2"] + 2.1 + i * 0.14, 0.09, -0.3 + i * .15)
put(fx, whoosh(0.7), 48.5, 0.26)
for t in (49.9, 50.45, 50.8, 51.1, 51.7, 51.85): put(fx, click(1700), t, 0.28)
put(fx, chime([72, 79]), 52.1, 0.14); put(fx, thud(62, .4), 52.85, 0.5)
put(fx, pluck(65, 0.5, 2), V["s4"] + 0.4, 0.2); put(fx, pluck(64, 0.5, 2), V["s4"] + 0.52, 0.2); put(fx, whoosh(0.7), 56.5, 0.15); put(fx, whoosh(0.7), 57.45, 0.13)
put(fx, click(1900, 0.05), 58.3, 0.75); put(fx, chime([77, 81, 84, 89], 1.5), 58.42, 0.24)
for i in range(16): put(fx, click(2100, 0.02), 58.65 + i * 0.045, 0.09)
MISS = [[3, 17, 22, 34], [9, 21, 30], [6, 19, 38], [12, 27], [4, 33], [25], [14], [31], [], [], [], []]
for k, m in enumerate(MISS):
    for i in range(0, 40, 4): put(fx, click(1700 + k * 70, 0.02), 61.7 + 0.6 * k + i * 0.015, 0.05, -0.4)
    for i in m: put(fx, thud(90, 0.15, 25), 61.7 + 0.6 * k + i * 0.015, 0.16, -0.4)
    put(fx, pluck(65 + [0, 2, 4, 5, 7, 9, 10, 12, 14, 16, 17, 19][k], 0.3), 62.3 + 0.6 * k, 0.07, 0.4)
put(fx, chime([77, 84, 89], 1.3), 69.05, 0.2)
for i in range(8): t = 70.65 + i * 0.42 + 0.53; put(fx, thud(140, 0.18, 22), t, 0.28); put(fx, pluck(77 + [0, 4, 7, 12][i % 4], 0.35), t, 0.07)
put(fx, chime([77, 84]), V["w1"] + 0.6, 0.15)
for i, t in enumerate([V["w2"] + 0.82, V["w2"] + 2.1, V["w2"] + 3.78, V["w3"] + 0.1, V["w3"] + 0.35]): put(fx, slap(), t, 0.4, [.5, -.5, 0, -.5, .5][i]); put(fx, pluck(72 + [0, 2, 4, 7, 9][i], 0.4), t, 0.12)
clock("close"); put(fx, whoosh(), S["close"] - 0.05, 0.30); put(fx, chime([77, 84]), 85.5, 0.12)
for i in range(6): put(fx, click(1300), V["c1"] - 0.05 + i * 0.045, 0.2)

# ---- voice, duck, master
LEN = {}
for k, t in VO.items():
    sr, a = wavfile.read(R / f"public/vo/{k}.wav"); a = a.astype(float); a = a.mean(1) if a.ndim > 1 else a; a /= np.abs(a).max()
    a = ss.resample_poly(a, SR // gcd(SR, sr), sr // gcd(SR, sr)); LEN[k] = len(a); a = filt(a, 75, "high"); a /= np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)) / 0.13
    i = int(t * SR); a = a[: N - i]; voice[i:i + len(a)] += a
voice = np.tanh(voice * 1.25) / 1.15
e = ss.sosfiltfilt(ss.butter(1, 4, "low", fs=SR, output="sos"), np.abs(voice)); duck = 1 - DUCK * np.clip(e / 0.05, 0, 1)
fade = np.minimum(1, (DUR - np.arange(N) / SR) / 0.9)[:, None]
def master(x, rms, name):
    x = filt(x.T, 28, "high").T * fade; g = rms / np.sqrt(np.mean(x ** 2)); x = x * g
    w = int(0.005 * SR); pk = maximum_filter1d(np.abs(x).max(1), w)  # look-ahead peak limiter
    lim = uniform_filter1d(np.minimum(1, 0.78 / np.maximum(pk, 1e-9)), w)
    x = np.clip(x * lim[:, None], -0.80, 0.80)
    wavfile.write(R / f"public/{name}.wav", SR, (x * 32767).astype(np.int16)); print(name, "peak", round(np.abs(x).max(), 2), "min gain", round(lim.min(), 2))
bed = music * 0.85 + fx * 0.55
bedV = music * duck[:, None] * MUSIC + fx * (0.45 + 0.55 * duck[:, None]) * 0.5
def kw(x): return 20 * np.log10(np.sqrt(np.mean(filt(x, 250, "high") ** 2)) + 1e-9)
for k, t in VO.items():  # voice-to-bed ratio per line, above 250 Hz where speech lives
    a = int(t * SR); b = a + LEN[k]; print(k, round(kw(voice[a:b]) - kw(bedV[a:b].mean(1)), 1), end="  ")
print()
master(voice[:, None] + bedV, 0.13, "mix"); master(bed, 0.11, "bed")
