"""python sound.py MOTION.npz OUT.wav  -> 12 s of effects, no music. The tails wrap round to the start, so the loop has no audible seam."""
import sys, os, numpy as np
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../ozen-flow-launch/film/sfx.py')).read().split('# 1. slits')[0].replace('DUR = 41', 'DUR = 12').replace('os.path.dirname(os.path.abspath(__file__))', '"."'); exec(src)
M = np.load(sys.argv[1]); C9 = os.environ.get('CUT') == '9'; L, PRE = 9. if C9 else 12., 1.0; F0 = np.arange(360)       # CUT=9: the same events on the timing of the 9-second cut
if C9: import nine; m = nine.m
else: m = lambda f: f
at = lambda f: m(f) / 30 + PRE; span = lambda a, b: round(float(m(b) - m(a)) / 30, 6)
def ping(t0, f, g, d=1.6, pan=0., rev=.6): t = T(d); x = sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k) for r, a, k in ((1, 1, 3.2), (2.32, .5, 5), (4.25, .3, 8), (6.63, .16, 13))); put(fade(x * .22 + filt(rng.standard_normal(len(t)), 6000, 15000) * np.exp(-t * 260) * .25, .0005, .2), t0, g, pan, rev)
def drop(t0, g, f, pan): t = T(.16); put(fade(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.clip(t / .07, 0, 1) ** 2)) / SR) * np.exp(-t * 30) * .5, .003, .02), t0, g, pan, .3)
def fill(a, b, g, rev=.35):                                              # liquid filling glass: a hollow note that climbs with the level, loud only while it moves
    t = T(span(a, b)); f = np.interp(m(a) + t * 30, m(np.arange(361)), np.arange(361)); p = np.interp(f, F0, M['pct']); v = gaussian_filter1d(np.interp(f, F0, np.abs(M['v'])), .012 * SR); e = np.clip(v / 330, 0, 1) ** .8; hz = 190 * 2 ** (p / 100 * 3.1); ph = 2 * np.pi * np.cumsum(hz * (1 + .012 * np.sin(2 * np.pi * 11 * t))) / SR
    n = rng.standard_normal(len(t)); bub = filt(n, 300, 1800) * (.55 + .45 * np.sin(2 * np.pi * 23 * t + 3 * np.sin(2 * np.pi * 5.3 * t))); hi = filt(n, 2500, 9000) * (p / 100); x = (np.sin(ph) * .30 + np.sin(ph * 2.01) * .10 + np.sin(ph * 3.02) * .05 + bub * .34 + hi * .22) * e; pan = np.interp(p, (0, 100), (-.55, .55)); put(fade(x, .005, .02), at(a), g, pan, rev)
def glassfall(t0, g, d, n, rev=.45, out=False):                          # many small struck pieces
    B = np.zeros((int((d + 1) * SR), 2))
    for _ in range(n):
        u = rng.beta(.8, 2.6) * d; f = rng.uniform(1900, 7200); t = T(.10 + .3 * rng.random()); x = (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.59 * t + 1) + .35 * np.sin(2 * np.pi * f * 2.41 * t)) * np.exp(-t * rng.uniform(16, 46)) * .10 * rng.uniform(.25, 1) * (1 - .7 * u / d); p = rng.uniform(-.8, .8); i = int(u * SR); x = fade(x, .0004, .02); B[i:i + len(x)] += np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1)
    t = np.arange(len(B)) / SR; B += np.stack([filt(rng.standard_normal(len(B)), 2600, 14000) for _ in 'lr'], 1) * (np.exp(-t * 20) * .5 + np.exp(-t * 5) * .06)[:, None]
    if out: return B
    put(B, t0, g, 0, rev)
def strain(t0, g, f0): t = T(.34); u = t / t[-1]; f = f0 * (1 + .55 * np.sin(np.pi * u) ** 1.2); ph = 2 * np.pi * np.cumsum(f) / SR; put(fade((np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3.01 * ph)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 47 * t))) * np.sin(np.pi * u) ** .7 * .16, .01, .04), t0, g, .25, .25)      # rubbery effort
# the pump
boom(at(1), .42, 110, 46, .5, .2, .15); fill(0, 66, .95); boom(at(26), .5, 110, 46, .5, .2, .15); ping(at(17), 1240, .10, .8, -.2); ping(at(46), 1480, .10, .8, 0)
# the chase: faster and higher, then a dead stop against the last percent
boom(at(66), .8, 130, 40, .9, .4, .3); fill(66, 150, 1.15); rumble(at(66), round(span(66, 147) - .05, 6), 1.1, 30, 130, lambda u: .35 + .65 * u ** 1.5); whoosh(at(64), .5, 300, 2800, .5, .4, (-.5, .4)); whoosh(at(108), .4, 500, 3600, .5, .5, (.5, -.3)); boom(at(111), .7, 140, 44, .7, .4, .3); put(sweep_noise(span(111, 147), 300, 8000, lambda u: u ** 2.4, 1.3), at(111), .75, 0, .1)
for f, z in ((33, -1), (69, 0), (89, 1), (116, 2), (127, 3), (135, 4)): drop(at(f), .5, 330 + 80 * z, -.3 + .2 * z)
boom(at(147), 1.0, 120, 38, .55, .8, .25); ping(at(147), 1760, .42, 1.1, .3, .5)
# 99: nothing. a clock. two honest attempts
air(at(152), span(152, 221), .5, 600)
for i, f in enumerate((160, 170, 190, 212)): tick(at(f), .5, 1900 if i % 2 else 2300, .1, .25)
strain(at(173), .8, 170); drop(at(183), .32, 260, .3); strain(at(196), 1.1, 205); drop(at(207), .4, 210, .3); put(sweep_noise(.36, 500, 6000, lambda u: u ** 3, 1.2), at(214), .34, 0, .05)
# 100: the smash, time hanging, the snap
boom(at(226), 1.45, 150, 30, 1.9, .9, .5); glassfall(at(226), 1.15, 1.1, 90); metal(at(226), 311, .34, 2.0, 0, 1.2, .6); whoosh(at(227), .75, 1500, 180, .5, .15, (.3, -.3), .5); shimmer(at(229), .8, .26, 5200, 2200, (.6, -.6)); whoosh(at(240), .48, 260, 3400, .8, .88, (-.6, .1), .2)
boom(at(253), .95, 104, 38, .9, .4, .3); metal(at(253), 523, .55, 2.6, -.1, 1., .6); metal(at(253), 784, .26, 2.4, .2, .8, .6); shimmer(at(258), 1.9, .30, 2300, 7200); air(at(250), 2.6, 1.6, 2400)
# rewind: the smash backwards, the note falling, the glass closing with a click
B = glassfall(0, 1, .55, 60, out=True)[:int(.80 * SR)][::-1]; put(B * np.linspace(0, 1, len(B))[:, None] ** 1.5, at(342) - .80, .85, 0, .15); whoosh(at(317), .8, 3000, 300, .55, .5, (.5, -.5), .2); fill(318, 360, .8); ping(at(342), 2350, .30, .8, -.1, .4); boom(at(342), .5, 130, 60, .3, .5, .1)
t = T(2.2); ir = np.stack([filt(rng.standard_normal(len(t)), 260, 8000) * np.exp(-t * 3.6) for _ in 'lr'], 1); ir[:int(.01 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
x = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in (0, 1)], 1)
g = np.ones(len(x)); a, b = int(at(150) * SR), int(at(224) * SR); k = int(.05 * SR); x[a:b] *= 1.; x = x[:int((L + PRE + 4) * SR)]; n, p = int(L * SR), int(PRE * SR); y = np.zeros((n, 2)); np.add.at(y, (np.arange(len(x)) - p) % n, x)
def limit(x, ceil): z = np.vstack([x, x, x]); pk = maximum_filter1d(abs(z).max(1), int(.006 * SR)); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); g = np.minimum(gaussian_filter1d(g, .004 * SR), g); return (z * g[:, None])[len(x):2 * len(x)]
y = limit(np.tanh(y * float(os.environ.get('GAIN', 1.2))), .66); wavfile.write(sys.argv[2], SR, y.astype('f4')); print('peak %.2f' % abs(y).max(), 'seam jump %.4f' % abs(y[0] - y[-1]).max()); print('level per half second', [int(round(20 * np.log10(np.sqrt((y[i:i + SR // 2] ** 2).mean()) + 1e-9))) for i in range(0, n, SR // 2)])
