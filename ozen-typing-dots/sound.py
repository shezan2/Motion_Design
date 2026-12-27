"""python sound.py OUT.wav -> 12 s of effects, no music, placed on the same clock as the picture (moves.py). Tails wrap round, so the loop has no audible seam."""
import sys, os, numpy as np, moves as M
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../ozen-flow-launch/film/sfx.py')).read().split('# 1. slits')[0].replace('DUR = 41', 'DUR = 12').replace('os.path.dirname(os.path.abspath(__file__))', '"."'); exec(src)
L, PRE = 12.0, 1.0; at = lambda t: t + PRE; PAN = (-.4, 0., .4)
def tok(t0, f, g, pan, heavy=0., rev=.25):                               # a ball landing: a short knock on something hollow, with a little steel in it
    t = T(.5); x = np.sin(2 * np.pi * f * t * (1 + .05 * np.exp(-t * 90))) * np.exp(-t * 34) + .5 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t * 60) + .10 * np.sin(2 * np.pi * f * 6.3 * t) * np.exp(-t * 14) + filt(rng.standard_normal(len(t)), 1500, 9000) * np.exp(-t * 420) * .5
    put(fade(x * .4 + heavy * .8 * np.sin(2 * np.pi * 88 * t) * np.exp(-t * 22), .0004, .1), t0, g, pan, rev)
def clink(t0, f, g, pan, rev=.5): t = T(1.1); put(fade(sum(np.sin(2 * np.pi * f * r * t + r) * a * np.exp(-t * k) for r, a, k in ((1, 1, 7), (2.76, .6, 11), (5.4, .35, 19), (8.93, .2, 30))) * .16, .0004, .2), t0, g, pan, rev)
def pop(t0, g, f=420): t = T(.16); put(fade(np.sin(2 * np.pi * np.cumsum(f * (1 + 2.2 * np.clip(t / .05, 0, 1) ** 1.5)) / SR) * np.exp(-t * 34) * .7 + filt(rng.standard_normal(len(t)), 800, 7000) * np.exp(-t * 200) * .4, .001, .03), t0, g, 0, .3)
def grit(t0, d, n, g, lo=500, hi=3400, skew=2.4, rev=.35):               # stone chips landing
    B = np.zeros((int((d + 1) * SR), 2))
    for _ in range(n): u = rng.beta(1, skew) * d; f = np.exp(rng.uniform(np.log(lo), np.log(hi))); t = T(.09); x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + filt(rng.standard_normal(len(t)), f * .6, min(f * 3, 15000)) * np.exp(-t * 110) * 1.4) * .16 * rng.uniform(.2, 1) ** 1.6; p = rng.uniform(-.9, .9); i = int(u * SR); x = fade(x, .0004, .02); B[i:i + len(x)] += np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1)
    put(B, t0, g, 0, rev)
# calm typing, and again as the loop comes round
typing = lambda a, b: [tok(at(t), (392, 494, 587)[i], .85, PAN[i]) for t, i in M.TAPS1 if a <= t < b]; typing(0, 6)
# the bubble goes, the balls drop and roll
pop(at(1.85), 1.2, 520)
for i in range(3):
    for n, (t, v) in enumerate(M.bounces(i)): clink(at(t), (1180, 1390, 1040)[i] * (1 + .01 * n), 1.0 * (v / 580) ** 1.1, PAN[i]); tok(at(t), 210, .7 * v / 580, PAN[i])
t = T(.95); put(fade(filt(rng.standard_normal(len(t)), 160, 900) * np.exp(-t * 4.2) * (.6 + .4 * np.sin(2 * np.pi * 13 * t * np.exp(-t * .8))) * .5, .06, .2), at(2.16), .40, 0, .25)
# back, and angrier
boom(at(3.0), .95, 130, 42, .8, .4, .3); whoosh(at(2.82), .34, 300, 2600, .4, .85, (.4, -.2), .2)
for t, i in M.TAPS3: tok(at(t), (294, 370, 440)[i], 1.25, PAN[i] * 1.4, .55)
# one spotlight. a clock. one tiny rattle
tick(at(4.4), 1.6, 900, 0, .7); boom(at(4.4), .5, 90, 50, .3, .3, .5)
for n, t in enumerate((4.75, 5.0, 5.25, 5.5, 5.75)): tick(at(t), .55, 1900 if n % 2 else 2350, .15, .35)
for n in range(10): clink(at(5.19 + n / 28), 2300 + 60 * (n % 2), .20 * np.sin(np.pi * (n + 1) / 11), 0, .35)
# frenzy into one
whoosh(at(5.86), .3, 300, 3000, .4, .9, (-.4, .3), .1); rumble(at(6.0), 1.36, 1.0, 34, 160, lambda u: .25 + .75 * u ** 1.4)
for n, (t, i) in enumerate(M.hits5()): tok(at(t), (330, 415, 494)[i] * 2 ** (n / 16 * .8), .95 + .03 * n, PAN[i] * 1.6, .5); clink(at(t), 1300 + 50 * n, .3, PAN[i])
put(sweep_noise(.32, 500, 7000, lambda u: u ** 2.4, 1.2), at(7.04), .5, 0, .1)
boom(at(M.MERGE), 1.15, 150, 40, .9, .6, .3); metal(at(M.MERGE), 262, .75, 1.8, 0, 1.1, .5); clink(at(M.MERGE), 900, 1.2, 0)
whoosh(at(M.LAUNCH - .04), .42, 260, 5200, .5, .35, (0, 0), .25)
# silence, then something falling (everything before this is cut dead at 7.8 s: the silence is the joke)
old = dry.copy(), wet.copy(); dry[:] = 0; wet[:] = 0
tick(at(7.8), 1.4, 900, 0, .6); t = T(.80); u = t / t[-1]; put(fade(np.sin(2 * np.pi * np.cumsum(2300 * 2 ** (-1.5 * u)) / SR + .5 * np.sin(2 * np.pi * 6 * t)) * u ** 1.2 * .22, .05, .012), at(M.LAND - .80), 1.0, 0, .12)
# k
boom(at(M.LAND), 1.9, 140, 27, 2.2, 1., .45); boom(at(M.LAND), 1.0, 240, 60, .5, .9, .2); t = T(.8); put(fade(filt(rng.standard_normal(len(t)), 90, 2600) * (np.exp(-t * 24) * 1.2 + np.exp(-t * 6) * .3), .0008, .2), at(M.LAND), 1.2, 0, .5)
grit(at(M.LAND + .01), .75, 90, 1.5, 260, 2600); [tick(at(M.LAND + d), g, f, p, .4) for d, g, f, p in ((.06, 1.2, 700, -.4), (.11, 1., 1000, .5), (.17, .7, 800, .1))]
rumble(at(M.LAND + .15), 1.3, .55, 26, 90, lambda u: (1 - u) ** 1.2); grit(at(M.LAND + 1.48), .42, 70, .9, 500, 4200, 1.2)
# sent. next
typing(6, 12); whoosh(at(M.UP - .05), .5, 400, 4200, .45, .75, (-.2, .3), .25); pop(at(M.POP), 1.1, 420); [pop(at(M.POP + .09 + .05 * i), .35, 700 + 120 * i) for i in range(3)]
t = T(2.2); ir = np.stack([filt(rng.standard_normal(len(t)), 220, 7500) * np.exp(-t * 4.2) for _ in 'lr'], 1); ir[:int(.01 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
mix = lambda d, w: d + np.stack([fftconvolve(w[:, c], ir[:, c])[:len(w)] for c in (0, 1)], 1); q = np.arange(len(wet)) / SR - PRE; x = mix(*old) * (1 - np.clip((q - 7.80) / .05, 0, 1))[:, None] + mix(dry, wet)
x = x[:int((L + PRE + 4) * SR)]; n, p = int(L * SR), int(PRE * SR); y = np.zeros((n, 2)); np.add.at(y, (np.arange(len(x)) - p) % n, x)
def limit(x, ceil): z = np.vstack([x, x, x]); pk = maximum_filter1d(abs(z).max(1), int(.006 * SR)); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); g = np.minimum(gaussian_filter1d(g, .004 * SR), g); return (z * g[:, None])[len(x):2 * len(x)]
y = limit(np.tanh(y * float(os.environ.get('GAIN', 1.2))), .66); wavfile.write(sys.argv[1], SR, y.astype('f4')); print('peak %.2f' % abs(y).max(), 'seam jump %.4f' % abs(y[0] - y[-1]).max()); print('level per quarter second', [int(round(20 * np.log10(np.sqrt((y[i:i + SR // 4] ** 2).mean()) + 1e-9))) for i in range(0, n, SR // 4)])
