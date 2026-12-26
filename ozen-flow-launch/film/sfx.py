"""Sound for the Ozen Flow film: every effect synthesised here, no music. Also mixes in audio/voice.wav.
python sfx.py  ->  audio/sfx.wav (effects only) and audio/mix.wav (effects + voice), 48 kHz stereo"""
import os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); SR = 48000; DUR = 41; N = DUR * SR; rng = np.random.default_rng(12)
dry, wet = np.zeros((N + SR * 6, 2)), np.zeros((N + SR * 6, 2))
T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2): return sosfilt(butter(o, [lo, hi] if lo and hi else (lo or hi), 'band' if lo and hi else ('high' if lo else 'low'), fs=SR, output='sos'), x)
def put(x, at, g=1., pan=0., rev=.2):
    if x.ndim == 1:
        p = np.broadcast_to(np.asarray(pan, float), x.shape); x = np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.2
    i = int(at * SR); e = min(len(dry), i + len(x)); dry[i:e] += x[:e - i] * g; wet[i:e] += x[:e - i] * g * rev
def fade(x, a=.004, b=.02):
    x = x.copy(); n, m = max(1, int(a * SR)), max(1, int(b * SR)); x[:n] *= np.linspace(0, 1, n) ** 2; x[-m:] *= np.linspace(1, 0, m); return x
def sweep_noise(d, f0, f1, shape, q=1.1):              # noise whose colour glides from f0 to f1, built from overlapping filtered blocks
    n = int(d * SR); src = rng.standard_normal(n + SR); out = np.zeros(n); k = 28; hop = n / k
    for i in range(k + 1):
        f = f0 * (f1 / f0) ** (i / k); w = np.clip(1 - abs(np.arange(n) - i * hop) / hop, 0, 1); lo, hi = max(30, f / 2 ** (q / 2)), min(20000, f * 2 ** (q / 2)); seg = np.where(w > 0)[0]
        a, b = max(0, seg[0] - 2000), seg[-1] + 1; y = filt(src[a:b], lo, hi); out[a:b] += y / (np.sqrt((y ** 2).mean()) + 1e-9) * w[a:b]
    return fade(out * shape(np.linspace(0, 1, n)) * .25)
bell = lambda c, w: (lambda u: np.where(u < c, np.clip(u / c, 0, 1) ** 2.2, np.exp(-((u - c) / w) ** 2 * 2.5)))
def whoosh(at, d, f0, f1, g, c=.6, pan=(0, 0), rev=.25): put(sweep_noise(d, f0, f1, bell(c, 1 - c)), at, g, np.linspace(pan[0], pan[1], int(d * SR)), rev)
def boom(at, g, f=92, lo=34, d=1.6, click=.25, rev=.35):
    t = T(d); ph = 2 * np.pi * np.cumsum(lo + (f - lo) * np.exp(-t * 16)) / SR; x = np.sin(ph) * np.exp(-t * 3.6 / d * 1.4); x = np.tanh(x * 2.2) * .6
    c = filt(rng.standard_normal(len(t)), 900, 5200) * np.exp(-t * 85) * click; put(fade(x + c, .001, .1), at, g, 0, rev)
def metal(at, f, g, d=2.2, pan=0., bright=1., rev=.5):   # a struck bar: inharmonic partials, no chord
    t = T(d); x = np.zeros_like(t)
    for k, (r, a, dec) in enumerate([(1, 1, 2.4), (2.756, .62, 3.6), (5.404, .42, 6), (8.933, .26, 9), (13.34, .15, 14), (18.6, .08, 20)]):
        if f * r < 19000:
            for dt in (-.6, .6): x += np.sin(2 * np.pi * (f * r + dt * (k + 1)) * t + rng.uniform(0, 6)) * a * (bright if k else 1) * np.exp(-t * dec * 2.2 / d) / 2
    x += filt(rng.standard_normal(len(t)), 3000, 14000) * np.exp(-t * 190) * .5; put(fade(x * .3, .0006, .2), at, g, pan, rev)
def shimmer(at, d, g, f0=2400, f1=7200, pan=(-.6, .6), rev=.5):   # light sliding over polished metal
    t = T(d); u = t / d; x = np.zeros_like(t)
    for r in (1, 1.37, 1.93, 2.71): x += np.sin(2 * np.pi * np.cumsum(np.minimum(f0 * r * (f1 / f0) ** u, 17000)) / SR + rng.uniform(0, 6)) * (.5 + .5 * np.sin(2 * np.pi * (5 + r * 3) * t + r)) / 4
    x = x * .13 + sweep_noise(d, f0 * 1.4, f1 * 1.5, lambda v: np.ones_like(v), .5) * .8; put(fade(x * np.sin(np.pi * u) ** 1.6, .01, .05), at, g, np.linspace(*pan, len(t)), rev)
def tick(at, g, f=2600, pan=0., rev=.08):
    t = T(.06); put(fade((np.sin(2 * np.pi * f * t) * np.exp(-t * 170) + filt(rng.standard_normal(len(t)), 2000, 9000) * np.exp(-t * 420) * .7) * .5, .0004, .01), at, g, pan, rev)
def pop(at, g, f=420, up=1.9, pan=0., d=.09, rev=.12):
    t = T(d); put(fade(np.sin(2 * np.pi * np.cumsum(f * (1 + (up - 1) * (1 - np.exp(-t * 60)))) / SR) * np.exp(-t * 42) * .6, .001, .01), at, g, pan, rev)
def thump(at, g):
    for dt, k in ((0, 1), (.17, .62)): boom(at + dt, g * k, 62, 40, .42, .02, .12)
def rumble(at, d, g, lo=28, hi=95, shape=None):
    n = int(d * SR); u = np.linspace(0, 1, n); s = shape(u) if shape else np.sin(np.pi * u) ** .5
    x = np.stack([filt(rng.standard_normal(n), lo, hi), filt(rng.standard_normal(n), lo, hi)], 1); x = x / np.sqrt((x ** 2).mean()) * .16; m = x.mean(1, keepdims=True); put((m * .8 + x * .4) * s[:, None], at, g, 0, .15)
def air(at, d, g, hi=1400): n = int(d * SR); x = np.stack([filt(rng.standard_normal(n), 180, hi) for _ in 'lr'], 1); put(x / np.sqrt((x ** 2).mean()) * .02 * np.sin(np.pi * np.linspace(0, 1, n))[:, None] ** .4, at, g, 0, .2)

# 1. slits of light
tick(0, .5, 1900, 0, .5); rumble(0, 3.9, .7, shape=lambda u: np.clip(u * 8 + .25, 0, 1) * np.clip((1 - u) * 6, 0, 1)); whoosh(.25, 2.7, 160, 900, .28, .8, (-.2, .2)); shimmer(1.0, 2.2, .26, 1800, 5200); metal(2.05, 910, .10, 1.8, -.3); metal(2.3, 910, .08, 1.8, .3)
# 2. one light along the edge
boom(3.5, .75, 80, 32, 2.0, .08, .5); rumble(3.5, 4.1, .95, shape=lambda u: np.clip(u * 10, 0, 1) * (.7 + .3 * u) * np.clip((1 - u) * 12, 0, 1)); shimmer(4.0, 3.2, .40, 1500, 6400, (-.8, .5)); whoosh(3.9, 3.3, 220, 1300, .30, .7, (-.7, .5))
# 3. the star, then everything stops
boom(7.5, .8, 84, 34, 1.8, .08, .5); rumble(7.5, 3.0, 1.15, 28, 120, lambda u: .55 + .45 * u); shimmer(7.8, 2.6, .42, 2000, 9000, (-.5, .6)); put(sweep_noise(2.3, 200, 7000, lambda u: u ** 2.6, 1.4), 8.2, .85, 0, .1)
for i, t in enumerate([.9, 2.1, 3.3, 4.5, 5.6, 6.6, 7.55, 8.35, 9.0, 9.55, 10.0, 10.3]): thump(t, .34 + .035 * i)
# 5. the reveal
boom(12, 1.5, 150, 30, 3.0, .7, .7); t = T(2.6); put(fade(filt(rng.standard_normal(len(t)), 300, 9000) * np.exp(-t * 5) * .32, .0008, .2), 12, .9, 0, .8); metal(12, 173, .85, 3.6, 0, 1.3, .7); metal(12.01, 411, .35, 3, .3, 1.2, .7); whoosh(12.05, 1.5, 3200, 260, .34, .12, (.6, -.4), .5)
whoosh(12.36, .22, 500, 2600, .34, .85, (-.2, 0)); whoosh(12.62, .22, 600, 3000, .34, .85, (.2, 0))
for at, f, p in ((12.55, 784, -.2), (12.82, 1174.7, .2)): metal(at, f, .85, 2.8, p, 1, .6); boom(at, .55, 170, 60, .35, .5, .2)
whoosh(13.95, .75, 380, 1500, .42, .6, (.5, -.5)); shimmer(14.45, .8, .5, 2600, 7600, (-.5, .5)); metal(14.52, 1568, .16, 1.6, .2); tick(14.86, .5, 1500, .4, .3); boom(14.86, .28, 130, 60, .3, .1)
# 6. your product, today: dry and small
air(16.5, 3.0, .5, 700); tick(16.8, .75, 900, 0, .02); pop(17.0, .16, 300, 1, 0, .05, 0)
# 7. in Flow
whoosh(19.3, .5, 300, 3400, .5, .85, (0, .3)); whoosh(19.5, .3, 900, 4200, .45, .85, (-.1, .4)); boom(19.8, .85, 150, 48, .7, .5, .3); metal(19.8, 1046, .22, 1.4, .3); tick(19.83, .5, 1300, .3)
for i in range(11): pop(19.86 + i * .06, .34, 330 * 1.09 ** i, 1.8, -.5 + i * .1); 
whoosh(20.0, 1.0, 500, 1800, .2, .5, (-.4, .3)); whoosh(20.5, .95, 1400, 4800, .26, .7, (-.7, .1)); tick(20.12, .3, 1700, -.6); metal(21.42, 2093, .22, 1.4, .1); air(19.8, 4.2, .8)
# 8. the work
for i in range(4):
    t = 24 + i * 1.22; p = [-.55, -.2, .2, .55][i]; whoosh(t - .18, .3, 400, 2600, .4, .8); boom(t, .95 + .06 * i, 140 + 8 * i, 42, .9, .55, .35); whoosh(t + .62, .55, 2200, 500, .34, .5, (0, p)); boom(t + 1.12, .3, 120, 62, .22, .35, .1)
metal(24.03, 523, .25, 1.6); [pop(25.22 + .17 + j * .09, .42, 480 * 1.12 ** j, 1.8, -.2 + .1 * j) for j in range(4)]; [tick(26.44 + j / 2.6, .55, 1200 + 260 * j, 0, .05) for j in range(3)]
whoosh(27.62, .7, 500, 2600, .4, .5, (-.5, .5)); metal(28.05, 784, .5, 2, -.15); metal(28.2, 1174.7, .5, 2.2, .15); [tick(28.8 + i * .06, .22, 1900, -.5 + i * .33) for i in range(4)]; rumble(23.9, 5.7, .5)
# 9. calm, bold, alive
air(29.4, 1.6, 2.6, 2400); whoosh(29.45, 1.4, 260, 900, .30, .5, (-.5, .5), .5)
whoosh(30.68, .22, 300, 1500, .4, .9); boom(30.9, 1.5, 165, 36, 1.0, .9, .35); put(fade(filt(rng.standard_normal(int(.25 * SR)), 200, 3000) * np.exp(-T(.25) * 26) * .4, .0005), 30.9, .8, 0, .3)
for i in range(6):
    t = T(.34); f = 300 * 1.16 ** i; put(fade(np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * (1 - np.exp(-t * 34)) + .12 * np.exp(-t * 9) * np.sin(2 * np.pi * 14 * t))) / SR) * np.exp(-t * 13) * .5, .001), 31.93 + i * .06, .55, -.5 + i * .2, .25)
whoosh(31.85, .5, 500, 3000, .3, .5, (-.4, .4))
# 10. the question
air(33, 3.5, 1.1, 900); boom(33, .3, 80, 40, .8, .02, .4)
for t in (34, 34.5, 35, 35.5, 36): tick(t, .5 if t % 1 == 0 else .26, 2100 if t % 1 == 0 else 1500, .35, .15)
# 11. the name, and back to the slits
whoosh(36.2, .34, 300, 2600, .45, .9); boom(36.5, 1.15, 130, 32, 2.4, .35, .6); metal(36.5, 784, .6, 3, -.2, .9, .6); metal(36.77, 1174.7, .62, 3.4, .2, .9, .6); rumble(36.5, 4.5, .75, shape=lambda u: np.clip(u * 12, 0, 1) * (1 - u) ** .8 * .9 + .1 * np.clip((1 - u) * 20, 0, 1))
shimmer(37.6, 2.3, .20, 2200, 6000); put(sweep_noise(.85, 3800, 150, lambda u: np.sin(np.pi * np.clip(u, 0, 1)) ** 1.2, 1.2), 40.0, .5, 0, .15); tick(40.88, .3, 1900, 0, .3)

# room: stereo exponential noise tail, darker as it decays
t = T(2.6); ir = np.stack([filt(rng.standard_normal(len(t)), 220, 7500) * np.exp(-t * 2.9) + filt(rng.standard_normal(len(t)), 220, 2200) * np.exp(-t * 1.9) * .6 for _ in 'lr'], 1); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
sfx = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in (0, 1)], 1) * 1.1; sfx = sfx[:N]
hold = np.ones(N); a, b, c = int(10.5 * SR), int(10.56 * SR), int(11.985 * SR); hold[a:b] = np.linspace(1, 0, b - a); hold[b:c] = 0; sfx *= hold[:, None]      # the held breath really is silent
sfx[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))[:, None]
def limit(x, ceil):
    pk = maximum_filter1d(abs(x).max(1), int(.006 * SR)); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); g = np.minimum(gaussian_filter1d(g, .004 * SR), g); return x * g[:, None]
_, v = wavfile.read(f'{A}/voice.wav'); v = sosfiltfilt(butter(2, 75, 'high', fs=SR, output='sos'), v.astype('f8'))
from voice import CUT
for s, e, at in CUT:                                                 # even the lines out, but keep part of their natural difference
    i, j = int(at * SR), int((at + e - s) * SR); r = np.sqrt((v[i:j] ** 2)[abs(v[i:j]) > .02].mean()); v[i:j] *= (.15 / r) ** .7
env = gaussian_filter1d(abs(v), .02 * SR); v *= np.minimum(1, (.14 / np.maximum(env, 1e-6)) ** .35) * 1.3      # gentle levelling
vr = np.stack([fftconvolve(v, ir[:, c])[:N] for c in (0, 1)], 1); voice = v[:, None] * np.array([[1, 1]]) + vr * .045
sfx = limit(np.tanh(sfx * .62) / .9, .82); duck = 1 - .5 * np.clip(gaussian_filter1d(maximum_filter1d(abs(v), int(.16 * SR)), .05 * SR) / .12, 0, 1)
mix = limit(sfx * duck[:, None] * 1.1 + voice, .84)
wavfile.write(f'{A}/sfx_raw.wav', SR, sfx.astype('f4')); wavfile.write(f'{A}/mix_raw.wav', SR, mix.astype('f4')); print('peak', abs(sfx).max(), abs(mix).max())
