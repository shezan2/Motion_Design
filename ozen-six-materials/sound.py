"""python sound.py OUT.wav  -> 9 s of effects, no music. The tails wrap round to the start, so the loop has no audible seam."""
import sys, os, numpy as np
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../ozen-flow-launch/film/sfx.py')).read().split('# 1. slits')[0].replace('DUR = 41', 'DUR = 9').replace('os.path.dirname(os.path.abspath(__file__))', '"."'); exec(src)
L = 9.0; PRE = 1.0                                                              # one second of lead-in, folded back afterwards
C = [(38 + 45 * i) / 30 + PRE for i in range(6)]                                # the moment each new material appears
def ping(at, f, g, d=1.6, pan=0., rev=.6):                                      # struck glass: thin, bright, long
    t = T(d); x = sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k) for r, a, k in ((1, 1, 3.2), (2.32, .5, 5), (4.25, .3, 8), (6.63, .16, 13))); put(fade(x * .22 + filt(rng.standard_normal(len(t)), 6000, 15000) * np.exp(-t * 260) * .25, .0005, .2), at, g, pan, rev)
def drop(at, g, f, pan): t = T(.16); put(fade(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.clip(t / .07, 0, 1) ** 2)) / SR) * np.exp(-t * 30) * .5, .003, .02), at, g, pan, .3)
def grit(at, g, d, lo, hi, n, rev=.2):
    for _ in range(n): u = rng.beta(1, 2.4) * d; t = T(.03 + .03 * rng.random()); put(fade(filt(rng.standard_normal(len(t)), lo, hi) * np.exp(-t * 130), .0005, .005), at + u, g * rng.uniform(.25, 1) * (1 - u / d * .7), rng.uniform(-.7, .7), rev)
for i, c in enumerate(C): whoosh(c - .26, .46, 260, 2600, .85, .58, (.5, -.5) if i % 2 else (-.5, .5), .2)
h = .045                                                                        # landing, just after the swap
metal(C[5] + h, 640, .42, 2.0, -.1); boom(C[5] + h, .34, 96, 46, .6, .1, .15); shimmer(C[5] + .2, 1.1, .20, 2600, 6400)      # chrome
ping(C[0] + h, 1870, .55, 1.7, -.2); ping(C[0] + h + .075, 2790, .26, 1.3, .35); boom(C[0] + h, .16, 120, 70, .3, .05, .1)     # glass
metal(C[1] + h, 392, .50, 2.4, .1, .55, .6); metal(C[1] + h, 196, .24, 2.0, 0, .3, .5); boom(C[1] + h, .40, 80, 40, .8, .05, .2); shimmer(C[1] + .15, 1.2, .18, 1900, 4800)      # gold
whoosh(C[2] + .01, .42, 900, 380, .62, .18, (-.3, .3), .25); [drop(C[2] + a, g, f, p) for a, g, f, p in ((.05, .75, 210, 0), (.16, .5, 330, -.5), (.27, .42, 420, .5), (.43, .34, 300, .2), (.66, .3, 520, -.4), (.88, .28, 380, .35), (1.02, .22, 610, -.1))]      # liquid
boom(C[3] + h, .55, 74, 48, .36, .0, .06); whoosh(C[3] + .02, .34, 520, 240, .42, .2, (0, 0), .05); whoosh(C[3] + .24, .3, 420, 260, .16, .4, (0, 0), .05)      # plush: a soft, dry landing
boom(C[4] + h, 1.05, 104, 34, 1.3, .7, .35); grit(C[4] + h, .9, .16, 500, 5000, 16); grit(C[4] + .16, .5, .95, 1400, 7000, 30)      # stone
t = T(2.2); ir = np.stack([filt(rng.standard_normal(len(t)), 260, 8000) * np.exp(-t * 3.6) for _ in 'lr'], 1); ir[:int(.01 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
x = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in (0, 1)], 1); n, p = int(L * SR), int(PRE * SR); y = np.zeros((n, 2)); k = np.arange(len(x)); np.add.at(y, (k - p) % n, x)
def limit(x, ceil): z = np.vstack([x, x, x]); pk = maximum_filter1d(abs(z).max(1), int(.006 * SR)); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); g = np.minimum(gaussian_filter1d(g, .004 * SR), g); return (z * g[:, None])[len(x):2 * len(x)]
y = limit(np.tanh(y * float(os.environ.get('GAIN', 1.6))), .84); wavfile.write(sys.argv[1], SR, y.astype('f4')); print('peak %.2f' % abs(y).max(), 'seam jump %.4f' % abs(y[0] - y[-1]).max())
