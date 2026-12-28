"""python sound.py OUT.wav -> 24 s of effects, no music, on the same clock as the picture (beats.py). Tails wrap round, so the loop has no audible seam."""
import sys, os, numpy as np, beats as M
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../ozen-flow-launch/film/sfx.py')).read().split('# 1. slits')[0].replace('DUR = 41', 'DUR = 24').replace('os.path.dirname(os.path.abspath(__file__))', '"."'); exec(src)
L, PRE = 24.0, 1.0; at = lambda t: t + PRE; ns = lambda t: rng.standard_normal(len(t))
def clink(t0, f, g, pan=0., rev=.5, k=1.): t = T(1.3); put(fade(sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * d * k) for r, a, d in ((1, 1, 6), (2.76, .6, 10), (5.4, .35, 17), (8.93, .2, 28))) * .16, .0004, .2), t0, g, pan, rev)
def rubber(t0, g, pan=0.): t = T(.4); put(fade(np.sin(2 * np.pi * np.cumsum(120 + 130 * np.exp(-t * 30) + 14 * np.sin(2 * np.pi * 17 * t)) / SR) * np.exp(-t * 13) * .8 + filt(ns(t), 300, 1800) * np.exp(-t * 60) * .35, .001, .08), t0, g, pan, .2)
def leather(t0, g, pan=0.): t = T(.35); put(fade(np.sin(2 * np.pi * np.cumsum(95 + 150 * np.exp(-t * 55)) / SR) * np.exp(-t * 20) * .95 + filt(ns(t), 700, 4200) * np.exp(-t * 130) * .8, .0006, .05), t0, g, pan, .25)
def glass(t0, g, pan=0.): t = T(.7); put(fade(sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * d) for f, a, d in ((1720, .5, 16), (2930, .4, 22), (4610, .25, 30), (190, .8, 26))) * .35 + filt(ns(t), 2500, 9000) * np.exp(-t * 260) * .4, .0004, .1), t0, g, pan, .4)
def water(t0, d, g, lo=250, hi=5200, dec=4.): t = T(d); w = 1 + .5 * np.interp(t, np.arange(0, d + .03, .03), rng.uniform(-1, 1, int(d / .03) + 2)[:len(np.arange(0, d + .03, .03))]); put(fade(filt(ns(t), lo, hi) * np.exp(-t * dec) * w * .55, .004, .15), t0, g, 0, .35)
def drips(t0, d, n, g):
    for _ in range(n): u = d * rng.random() ** 1.4; f = rng.uniform(500, 1500); t = T(.07); put(fade(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .07)) / SR) * np.exp(-t * 46) * .5, .002, .02), t0 + u, g * rng.uniform(.3, 1), rng.uniform(-.7, .7), .45)
def shutter(t0, g, f=1., pan=0.):
    for dt, k in ((0, 1.), (.045, .8), (.062, .5)): t = T(.05); put(fade((filt(ns(t), 1800 * f, 11000) * np.exp(-t * 190) + .5 * np.sin(2 * np.pi * 640 * f * t) * np.exp(-t * 150)) * .8 * k, .0004, .01), t0 + dt, g, pan, .22)
def hum(t0, d, g): t = T(d); u = t / d; x = sum(np.sin(2 * np.pi * f * t + f) * a for f, a in ((55, .7), (110, .4), (165, .2), (221, .1))); put(fade(x * .25 * np.clip(u / .1, 0, 1) * (1 - u) ** .5, .03, .3), t0, g, 0, .2)
for a, b, h in zip(M.CUT, M.CUT[1:] + [L], (2400, 700, 3000, 2600, 900, 600, 2400, 3000)): air(at(a), b - a, .5, h)           # quiet room tone, a different room for each set
# 1. four objects, four landings, each with a short spin of air
P1 = (-.45, -.4, .45, .45)
for i, a in enumerate(M.SPIN): whoosh(at(a - .05), .34, 500, 4200, .22, .35, (P1[i], -P1[i] * .4), .15)
rubber(at(M.SPIN[0]), 1.3, P1[0]); leather(at(M.SPIN[1]), 1.3, P1[1]); clink(at(M.SPIN[2]), 1480, 1.35, P1[2]); clink(at(M.SPIN[2] + .07), 2210, .7, P1[2]); glass(at(M.SPIN[3]), 1.2, P1[3])
whoosh(at(M.GO - .02), .56, 180, 6400, .85, .86, (0, 0), .2)
# 2. splash, then the site rises
whoosh(at(M.CUT[1] + .02), .22, 3000, 700, .3, .8, (0, 0), .1); boom(at(M.SPLASH), 1.25, 120, 38, .9, .3, .3); water(at(M.SPLASH), 1.5, 1.7, 220, 6200, 3.6); water(at(M.SPLASH + .16), 1.2, .7, 700, 9000, 3.); drips(at(M.SPLASH + .35), 1.0, 16, .5)
whoosh(at(M.RISE - .04), .55, 200, 2600, .4, .5, (0, 0), .3); water(at(M.RISE + .06), 1.1, .9, 300, 4200, 3.2); [clink(at(M.RISE + .42 + d), f, g, p, .8, .55) for d, f, g, p in ((0, 1047, .8, -.2), (.05, 1568, .55, .25))]; drips(at(M.RISE + .55), 1.5, 14, .45)
whoosh(at(M.NUDGE - .02), .4, 400, 2600, .3, .4, (-.5, .5), .25); water(at(M.NUDGE + .04), .8, .6, 300, 4600, 4.); clink(at(M.NUDGE + .05), 1319, .7, .2, .8, .6)
# 3. key, lock, door
whoosh(at(M.CUT[2] - .02), .3, 700, 3600, .35, .6, (-.7, -.2), .15); clink(at(M.CUT[2] + .24), 1320, .5, -.3)
for dt, f, g in ((0, 900, 1.5), (.05, 1500, 1.2), (.12, 620, 1.7)): tick(at(M.TURN + dt), g, f, -.2, .3)
boom(at(M.TURN + .12), .45, 160, 70, .25, .4, .2); t = T(.55); put(fade(np.sign(np.sin(2 * np.pi * np.cumsum(46 + 34 * np.sin(np.pi * t / .55)) / SR)) * filt(ns(t), 500, 1900) * np.sin(np.pi * t / .55) * .22, .02, .1), at(M.DOOR), .55, .3, .4)
whoosh(at(M.DOOR), .5, 240, 1900, .45, .55, (.6, .1), .25); [tick(at(7.72 + .045 * i), .5 - .03 * i, 2900 + 60 * i, .25, .1) for i in range(9)]
# 4. kick
whoosh(at(M.KICK - .30), .32, 500, 5200, .7, .9, (.8, 0), .1); leather(at(M.KICK), 2.1); boom(at(M.KICK), .9, 150, 52, .5, .5, .25); glass(at(M.KICK + .01), .45)
shutter(at(M.KICK + .10), 1.1, 1., .3); [whoosh(at(M.KICK + .08 + d), .4, 900, 5600, .32, .6, p, .15) for d, p in ((.04, (0, -.9)), (.1, (0, .9)), (.16, (0, 0)))]; leather(at(M.KICK + .42), .8, .35); leather(at(M.KICK + .66), .4, .35)
whoosh(at(M.FLIP - .02), .26, 900, 4200, .3, .5, (.5, .3), .15); shutter(at(M.FLIP + .11), 1.2, 1.15, .4)
# 5. shutters, each one sharper, then a burst of them
for i, a in enumerate(M.SNAP): shutter(at(a), 1.5 + .25 * i, 1 + .22 * i, (0, -.35, .35)[i]); boom(at(a), .55, 110, 45, .4, .2, .3); t = T(.5); put(fade(np.sin(2 * np.pi * np.cumsum(5200 + 6000 * t) / SR) * np.exp(-t * 7) * .045, .02, .1), at(a + .05), .6, 0, .3)
for i, a in enumerate(M.MORE): shutter(at(a), .95, 1.1 + .12 * i, (-.7, .7, -.5, .5, 0)[i])
# 6. power on
tick(at(M.WAKE), 1.3, 700, 0, .3); clink(at(M.WAKE + .02), 880, .75, 0, .6, .7); hum(at(M.WAKE), 3.3, .55); [tick(at(M.WAKE + .05 * i + .02 * (i / 10) ** 2), .5, 3200 + 90 * i, 0, .1) for i in range(1, 11)]; clink(at(M.WAKE + .57), 1318, .6, 0, .6, .7)
whoosh(at(M.OPEN - .06), .36, 300, 5000, .5, .4, (-.2, .2), .25); boom(at(M.OPEN), .5, 140, 60, .4, .2, .3)
# 7. everything back together, one hit
whoosh(at(M.CUT[6]), .62, 260, 7000, .95, .93, (-.5, 0), .1); boom(at(M.HIT), 1.7, 140, 30, 2., .8, .4); metal(at(M.HIT), 220, 1.0, 2.4, 0, 1., .55); clink(at(M.HIT), 1175, .8); [whoosh(at(M.HIT + .03), .4, 3200, 500, .3, .15, p, .2) for p in ((0, -.9), (0, .9))]
# 8. the printer
for i, a in enumerate(M.PRINT): t = T(.085); put(fade((np.sign(np.sin(2 * np.pi * (205 + 9 * (i % 3)) * t)) * .16 + filt(ns(t), 1200, 6500) * .55) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 58 * t))), .002, .012), at(a), 1.0, 0, .12)
tick(at(M.PRINT[-1] + .13), 1.2, 1300, 0, .3); pop(at(M.ICON), 1.5, 440, 2.1, .4, .12, .3); clink(at(M.ICON + .04), 1568, .5, .4, .6, .7)
t = T(.26); put(fade(filt(ns(t), 1400, 9500) * (.35 + .65 * (rng.random(len(t) // 220 + 1).repeat(220)[:len(t)] > .35)) * (.5 + t / .26) * .75, .002, .03), at(M.RIP), 1.5, -.1, .2); whoosh(at(M.RIP + .12), .35, 900, 5200, .35, .3, (0, -.7), .2)
whoosh(at(M.RUSH), .58, 200, 6800, 1.0, .95, (.3, 0), .1)
t = T(2.2); ir = np.stack([filt(ns(t), 220, 7500) * np.exp(-t * 4.2) for _ in 'lr'], 1); ir[:int(.01 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); x = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in (0, 1)], 1)
x = x[:int((L + PRE + 4) * SR)]; n, p = int(L * SR), int(PRE * SR); y = np.zeros((n, 2)); np.add.at(y, (np.arange(len(x)) - p) % n, x)
def limit(x, ceil): z = np.vstack([x, x, x]); pk = maximum_filter1d(abs(z).max(1), int(.006 * SR)); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); g = np.minimum(gaussian_filter1d(g, .004 * SR), g); return (z * g[:, None])[len(x):2 * len(x)]
y = limit(np.tanh(y * float(os.environ.get('GAIN', 1.12))), .68); wavfile.write(sys.argv[1], SR, y.astype('f4')); print('peak %.2f' % abs(y).max(), 'seam jump %.4f' % abs(y[0] - y[-1]).max()); print('level per half second', [int(round(20 * np.log10(np.sqrt((y[i:i + SR // 2] ** 2).mean()) + 1e-9))) for i in range(0, n, SR // 2)])
