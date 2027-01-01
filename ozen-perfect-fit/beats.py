"""One clock for picture, captions and sound (seconds)."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator as PC
FPS, TOTAL, END = 30, 300, 10.; CUT = [0., 1.6, 3.87, 5.2, 6.6, 8.6]
CLICK, DASH, SLAM, GLOW, LINE, LIFT = 4.0, (4.57, 4.80), 5.97, 6.95, 7.45, 8.66; DIM = 6.38
cl = lambda x, a=0., b=1.: min(b, max(a, x)); ss = lambda x: (lambda k: k * k * (3 - 2 * k))(cl(x)); mix = lambda a, b, k: a + (b - a) * k
shot = lambda f: max(i for i, c in enumerate(CUT) if f / FPS >= c - 1e-6) + 1
_o = PC([-1, 0, 1.10, 1.6, 2.4, 3.2, 3.80, 3.93, CLICK, LIFT, 8.90, 9.45, 10, 11], [150, 150, 148, 116, 48, 20, 6, 4.2, 0, 0, 12, 112, 150, 150])
def zO(t): return max(0., float(_o(t))) + 2.6 * math.sin(2 * math.pi * t / 2.5) * ss((float(_o(t)) - 60) / 80)
def zD(i, t):                                                             # the dashes wait, then drop
    h = 196 + 26 * i; a = DASH[i] - .24
    if t < a: return h + 3 * math.sin(2 * math.pi * t / 2.5 + 1 + i)
    if t < DASH[i]: return h * (1 - ((t - a) / .24) ** 2)
    u = t - LIFT - .10 - .06 * i; return 0. if u < 0 else h * ss(u / (END - LIFT - .16)) + 3 * math.sin(2 * math.pi * t / 2.5 + 1 + i) * ss(u)
def zZ(t):                                                                # ZEN: hangs, then slams; later flies off past the lens
    if t < SLAM: return 330 * (1 - cl((t - CUT[3]) / (SLAM - CUT[3])) ** 2.6)
    u = t - LIFT - .04; return 0. if u < 0 else 150 * u + 1500 * u ** 2.6
