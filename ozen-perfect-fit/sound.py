"""python sound.py OUT.wav -> 10 s of effects, no music, on the same clock as the picture (beats.py). Tails wrap round, so the loop has no audible seam."""
import sys, os, numpy as np, beats as M
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../ozen-flow-launch/film/sfx.py')).read().split('# 1. slits')[0].replace('DUR = 41', 'DUR = 12').replace('os.path.dirname(os.path.abspath(__file__))', '"."'); exec(src)
L, PRE = 10.0, 1.0; at = lambda t: t + PRE; ns = lambda t: rng.standard_normal(len(t)); bed = np.zeros((int(L * SR), 2)); tt = np.arange(int(L * SR)) / SR
k = np.arange(0, L, 1 / 200); openness = np.array([np.clip(M.zO(t) / 110, 0, 1) ** .6 if t < M.CLICK or t > M.LIFT else 0 for t in k]); openness = gaussian_filter1d(openness, 4, mode='wrap'); g = np.interp(tt, k, openness)
# the light: a low electric hum that is louder the more light is showing, built from whole cycles so it loops
for f, a in ((55, .5), (82.5, .28), (110, .34), (165, .2), (220, .12), (330, .07), (495, .035)):
    for c, d in ((0, -.1), (1, .1)): bed[:, c] += np.sin(2 * np.pi * (f + d) * tt + f + c) * a * (.85 + .15 * np.sin(2 * np.pi * .4 * tt + f))
bed *= (g * .17)[:, None]
def swell(t0, t1, f0, f1, gain, shape):                                  # air being pushed out of a closing gap
    d = t1 - t0; n = int(d * SR); x = sweep_noise(d, f0, f1, shape, 1.3); y = sweep_noise(d, f0 * 1.9, f1 * 1.9, shape, .7); put(np.stack([x + .5 * y, x * .8 + .6 * np.roll(y, 300)], 1), at(t0), gain, 0, .25)
def clunk(t0, g, f, body=1., pan=0.):                                    # precise metal latch: two contacts a few ms apart, then weight
    t = T(.5)
    for dt, a in ((0, 1.), (.011, .7)): put(fade(sum(np.sin(2 * np.pi * f * r * t + r) * b * np.exp(-t * q) for r, b, q in ((1, .8, 34), (2.31, .6, 48), (3.87, .45, 70), (6.1, .3, 95))) * .4 + filt(ns(t), 1800, 9000) * np.exp(-t * 300) * .55, .0003, .05), at(t0) + dt, g * a, pan, .3)
    if body: boom(at(t0), g * body, 130, 42, .7, .35, .25)
air(at(0), L, .35, 1600)
tick(at(0), .5, 1300, 0, .4)                                             # something for the very first frame
swell(1.25, M.CLICK, 420, 5200, .34, lambda u: np.clip(u / .5, 0, 1) ** 1.4 * (1 - np.clip((u - .965) / .035, 0, 1)))
swell(M.CUT[1] - .05, M.CUT[1] + .4, 300, 900, .2, bell(.3, .7)); rumble(at(1.7), 2.25, .3, 40, 130, lambda u: u ** 1.5)
clunk(M.CLICK, 2.3, 510, .95); metal(at(M.CLICK), 196, .55, 1.6, 0, .6, .5); shimmer(at(M.CLICK + .05), .85, .8, 2600, 7600, (-.5, .5), .5)
for i, (a, f) in enumerate(zip(M.DASH, (1180, 1480))): whoosh(at(a - .22), .24, 900, 4200, .28, .9, (0, -.2 + .4 * i), .1); clunk(a, 1.0, f, .25, -.2 + .4 * i)
whoosh(at(M.CUT[3] + .02), M.SLAM - M.CUT[3], 180, 3600, .75, .95, (.3, .1), .15)
clunk(M.SLAM, 2.5, 300, 1.15); metal(at(M.SLAM), 131, .9, 2.2, .1, .7, .5); shimmer(at(M.SLAM + .03), .55, .7, 2000, 6800, (-.4, .7), .5)
tick(at(M.DIM), .8, 620, 0, .35); t = T(.5); put(fade(np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t * 3.2) + 36) / SR) * np.exp(-t * 6) * .4, .004, .1), at(M.DIM), .9, 0, .3)   # the lights go down
tick(at(M.GLOW), 1.0, 900, .3, .4); whoosh(at(M.GLOW - .28), 1.1, 160, 1500, .5, .45, (-.4, .4), .35); t = T(2.0)
for f, a in ((110, .5), (165, .3), (220, .35), (330, .18), (440, .10)): put(fade(np.sin(2 * np.pi * f * t + f) * a * np.clip(t / .18, 0, 1) * np.exp(-t * 1.5) * .22, .02, .4), at(M.GLOW), 1.15, .0, .5)
metal(at(M.GLOW + .42), 880, .22, 2., .45, .5, .6); tick(at(M.LINE), .55, 2300, 0, .3)
pop(at(M.LIFT), 1.2, 150, 2.4, 0, .14, .3); clunk(M.LIFT + .02, .8, 420, .5); swell(M.LIFT + .04, 9.75, 4800, 420, .34, lambda u: np.clip(u / .05, 0, 1) * (1 - u) ** 1.3); whoosh(at(M.LIFT + .25), .75, 300, 3000, .6, .6, (.2, .9), .25)
t = T(2.2); ir = np.stack([filt(ns(t), 200, 7500) * np.exp(-t * 4.) for _ in 'lr'], 1); ir[:int(.01 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); x = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in (0, 1)], 1)
x = x[:int((L + PRE + 4) * SR)]; n, p = int(L * SR), int(PRE * SR); y = bed.copy(); np.add.at(y, (np.arange(len(x)) - p) % n, x)
def limit(x, ceil): z = np.vstack([x, x, x]); pk = maximum_filter1d(abs(z).max(1), int(.006 * SR)); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); g = np.minimum(gaussian_filter1d(g, .004 * SR), g); return (z * g[:, None])[len(x):2 * len(x)]
y = limit(np.tanh(y * float(os.environ.get('GAIN', 1.15))), .72); wavfile.write(sys.argv[1], SR, y.astype('f4')); print('peak %.2f' % abs(y).max(), 'seam jump %.4f' % abs(y[0] - y[-1]).max()); print('level per half second', [int(round(20 * np.log10(np.sqrt((y[i:i + SR // 2] ** 2).mean()) + 1e-9))) for i in range(0, n, SR // 2)])
