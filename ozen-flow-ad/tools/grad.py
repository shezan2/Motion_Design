"""Ozen heat gradient (cream > gold > rose > cobalt > ink) with film grain, matched to the brand board."""
import numpy as np
STOPS = [(0, '#E6E4D2'), (.16, '#E2DAB0'), (.30, '#D3A95F'), (.42, '#C08B72'), (.54, '#77669A'), (.67, '#2C52BC'), (.80, '#152A66'), (.92, '#0D111C'), (1, '#0C0C0D')]
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def heat(w, h, base=.45, slope=0., amp=.12, phase=0., freq=1., spread=.62, grain=.022, seed=0):
    x = np.linspace(0, 1, w)[None, :]; y = np.linspace(0, 1, h)[:, None]
    c = base + slope * (x - .5) + amp * np.sin(2 * np.pi * (freq * x + phase)); d = np.clip((y - c) / spread + .5, 0, 1)
    p = np.array([s[0] for s in STOPS]); C = np.array([hexc(s[1]) for s in STOPS]); im = np.stack([np.interp(d, p, C[:, i]) for i in range(3)], -1)
    return add_grain(im, grain, seed)
def add_grain(im, g=.022, seed=0):
    r = np.random.default_rng(seed); n = r.normal(0, 1, im.shape[:2]); n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1)) / 1.7; return np.clip(im + n[..., None] * g, 0, 1)
def solid(w, h, c, grain=.012, seed=0): return add_grain(np.ones((h, w, 3)) * hexc(c), grain, seed)
