"""Where everything is at time t (seconds). No Blender here, so the picture and the sound share one clock."""
import math, numpy as np
CUT = dict(s1=0., s2=1.8, s3=3.0, s4=4.4, s5=6.0, s6=7.2, s7=7.8, s8=8.8, s9=10.8, end=12.); X = (-82., 0., 82.); FL = -92.; R0 = 27.
def shot(f): t = f / 30 + 1e-6; return max(i for i, k in enumerate(list(CUT)[:-1], 1) if CUT[k] <= t)
cl = lambda x: min(1., max(0., x)); ss = lambda x: cl(x) ** 2 * (3 - 2 * cl(x)); out = lambda x: 1 - (1 - cl(x)) ** 3
def spring(u, w=26., d=10.): return 0. if u <= 0 else 1 - math.exp(-d * u) * math.cos(w * u)
def wave(t, i, per, hop, lag, lead):                                     # typing: 0..1 height and seconds since the last landing
    p = (t - i * lag + lead) % per; return (4 * (p / hop) * (1 - p / hop), 9.) if p < hop else (0., p - hop)
def squash(a, k=.16): return 1. if a > 1 else 1 - k * math.exp(-13 * a) * math.cos(34 * a)
A = (.6, .4, .13, .2); B = (.4667, .32, .10, .05)                        # calm typing (20 whole cycles in the loop) and the angrier kind
def calm(t, i): h, a = wave(t, i, *A); return 8 + 52 * h, squash(a)
def angry(t, i): h, a = wave(t - CUT['s3'], i, *B); return 2 + 70 * h, squash(a, .24)
def land(c, a, b): per, hop, lag, lead = c; return sorted((round(a0, 4), i) for i in range(3) for n in range(-2, 40) for a0 in [n * per + i * lag - lead + hop] if a <= a0 < b)
TAPS1 = [x for x in land(A, 0, 12) if x[0] < 1.8 or x[0] > 11.3]; TAPS3 = [(a + CUT['s3'], i) for a, i in land(B, 0, 1.38)]
G, E = 2300., .42; REL = (1.85, 1.89, 1.93); TO = ((-128., 40.), (-8., -10.), (112., 70.)); Y0 = [calm(REL[i], i)[0] for i in range(3)]
def bounces(i):                                                          # landing times and speeds after the bubble pops
    h = Y0[i] - (FL + R0); t = REL[i] + math.sqrt(2 * h / G); v = math.sqrt(2 * h * G); L = [(t, v)]
    while v * E > 60: v *= E; t += 2 * v / G; L.append((t, v))
    return L
def fall(t, i):
    if t < REL[i]: return X[i], calm(t, i)[0], 26.
    L = bounces(i); lo = FL + R0; k = 1 - math.exp(-3.4 * max(0, t - L[0][0])); x, z = X[i] + (TO[i][0] - X[i]) * k, 26 + (TO[i][1] - 26) * k
    if t < L[0][0]: return x, Y0[i] - G / 2 * (t - REL[i]) ** 2, z
    n = max(j for j, (a, _) in enumerate(L) if a <= t); v = L[n + 1][1] if n + 1 < len(L) else 0.; d = t - L[n][0]; return x, lo + max(0., v * d - G / 2 * d * d), z
F0, F1 = 2.6, 6.2                                                        # frenzy: bounces per second at the start and the end
def phase(t): d = t - CUT['s5']; T = CUT['s6'] - CUT['s5']; return F0 * d + (F1 - F0) * d * d / (2 * T)
def frenzy(t, i): p = phase(t) + (.45, .12, .78)[i]; u = p % 1; n = int(p // 1); return X[i] * 1.05 + 13 * math.sin(2.4 * (p + i)), FL + R0 + (178 + 26 * math.sin(n * 2.1 + i * 1.3)) * 4 * u * (1 - u), 20 + 34 * math.sin(1.7 * p + 2 * i)
def hits5(): g = np.arange(CUT['s5'], CUT['s6'], 1 / 2000); return sorted((float(g[k]), i) for i in range(3) for p in [np.array([phase(t) for t in g]) + (.45, .12, .78)[i]] for k in np.where(np.diff(np.floor(p)) > 0)[0])
MERGE, SQ, LAUNCH = 7.36, 7.55, 7.63
def big(t):                                                              # the single ball: x scale, y scale, height
    u = t - MERGE; q = 124 * (1 - .42 * math.exp(-15 * u) * math.cos(26 * u)); d = .17 * ss((t - SQ) / .08) * (1 - ss((t - LAUNCH) / .04)); s = .22 * ss((t - LAUNCH) / .05); sy = (1 - d) * (1 + s); return q / math.sqrt(sy), q * sy, 44 - 124 * d * .9 + (17000 * (t - LAUNCH) ** 2 if t > LAUNCH else 0)
LAND = 8.8 + .085
def slow(u):                                                             # chips: real speed, then time nearly stops, then lets go
    g = np.linspace(0, max(u, 0), 200); w = 1 - .95 * np.vectorize(ss)((g - .14) / .10) * (1 - np.vectorize(ss)((g - 1.30) / .16)); return float(np.trapezoid(w, g))
def shake(u, a=1.): return (0., 0.) if u < 0 else (a * math.exp(-9 * u) * math.sin(71 * u), a * math.exp(-8 * u) * math.cos(83 * u))
UP, POP = 10.93, 11.22                                                   # the k scrolls away; the next bubble arrives
def scroll(t): u = cl((t - UP) / .42); return 640 * (u ** 2.2 / (u ** 2.2 + (1 - u) ** 2.2)) if u < 1 else 640.
