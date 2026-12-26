"""python render.py OUTDIR [--frames 0:270] [--pct 100] [--samples 16] [--step 1]   (SHAPES=shapes.npz)  One PNG per frame; finished frames are kept."""
import argparse, math, os, time, numpy as np, scene as S, bpy
ap = argparse.ArgumentParser(); A = ap.add_argument; A('out'); A('--frames', default='0:270'); A('--pct', type=int, default=100); A('--samples', type=int, default=16); A('--step', type=int, default=1); A('--list'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
FPS, SHOT, FIRST, TOTAL = 30, 45, 38, 270; MATS = ['chrome', 'glass', 'gold', 'liquid', 'fabric', 'stone']     # the loop starts just after chrome has landed, so frame one is already a finished picture
def at(f): g = (f - FIRST) % TOTAL; i = int(g // SHOT); return MATS[(i + 1) % 6], (g - i * SHOT) / FPS
D = SHOT / FPS
def move(m, t):                                        # whip in from edge-on, settle, drift, whip out to edge-on
    heavy = {'stone': .085, 'fabric': .12, 'liquid': .12}.get(m, .10); yaw = -78 * math.exp(-t / heavy) + (-12 + 20 * t / D) + 82 * math.exp(-(D - t) / .085); e = math.exp(-t / .16); sq = (1, 1, 1); roll = 0.
    if m == 'fabric': w = math.exp(-t / .26) * math.cos(t * 2 * math.pi * 2.6); sq = (1 + .11 * w, 1 - .09 * w, 1 + .1 * w); roll = 4 * w
    if m == 'stone': roll = -2.2 * math.exp(-t / .07)
    return S.pose(yaw, 7 + 5 * e, roll, 1 + .05 * e, 130 * abs(math.sin(math.radians(yaw))), sq), yaw
rg = np.random.default_rng(11); DROPS = [(x, y, d, rg.uniform(4.5, 9), rg.uniform(42, 78), rg.uniform(0, .10), rg.uniform(.85, 1.15)) for x, y, d in [(160, 170, 215), (95, 270, 180), (130, 360, 150), (215, 400, 100), (300, 400, 70), (400, 330, 20), (430, 220, -10), (350, 140, -50), (250, 95, -95), (372, 95, -70), (420, 180, -30), (110, 310, 170)]]; CH = rg.uniform(-1, 1, (46, 6))
def opts(m, t):
    if m == 'liquid':
        k = .75 + 2.6 * math.exp(-t / .30); p = t * 9; wob = lambda x, y, z: (k * 1.5 * np.sin(y * .055 + p), k * 1.5 * np.sin(x * .06 - p * .8), k * 1.25 * np.sin(np.hypot(x - 250, y - 268) * .085 - p * 1.3)); dr = []
        for x, y, d, rr, far, t0, T in DROPS:
            q = (t - t0) / T
            if 0 < q < 1: h = far * 4 * q * (1 - q) ** 1.15; dr.append((x + math.cos(math.radians(d)) * h, y + math.sin(math.radians(d)) * h, 10 + 20 * q * (1 - q), rr * min(1, 6 * q, 5 * (1 - q))))
        return dict(wob=wob, drops=dr, pad=46)
    if m == 'fabric': w = math.exp(-t / .30) * math.cos(t * 2 * math.pi * 2.6 + .5) + 1.3 * math.exp(-(D - t) / .08); return dict(lag=(-.9 * w, .25 * w, -.2 * w))
    if m == 'stone':
        c = []
        for a_, b, d, e, g, h in CH: an = a_ * math.pi; x0, y0 = 165 * math.cos(an), 150 * math.sin(an); v = 150 + 170 * abs(b); c.append((x0 + math.cos(an) * v * t * .55, y0 + (math.sin(an) * v * .5 + 90 * e) * t - 520 * t * t, 20 + 90 * d * t, 1.4 + 3.6 * abs(g) ** 2, h * 6 + t * 9 * g)) if t > .02 else None
        return dict(chips=c)
    return {}
BOX = dict(chrome=(250, 1330), glass=None, gold=(250, 1330), liquid=(230, 1330), fabric=(250, 1330), stone=None)       # glass and stone have detail everywhere
fr = [int(x) for x in a.list.split(',')] if a.list else range(*map(int, a.frames.split(':')), a.step)
for f in fr:
    path = f'{a.out}/{f:04d}.png'
    if os.path.exists(path): continue
    T0 = time.time(); m, t = at(f); logo, e = S.build(m, t / D, **opts(m, t)); S.r.use_motion_blur = True; S.r.motion_blur_shutter = .55; S.r.motion_blur_position = 'START'; S.sc.frame_set(0); yy = []
    for k in (0, 1):
        M, y = move(m, t + k / FPS); yy.append(y); logo.rotation_mode = 'QUATERNION'; l, q, s = M.decompose(); logo.location, logo.rotation_quaternion, logo.scale = l, q, s; [logo.keyframe_insert(c, frame=k) for c in ('location', 'rotation_quaternion', 'scale')]
    S.r.use_motion_blur = abs(yy[1] - yy[0]) > .35; S.sc.frame_set(0); T1 = time.time(); S.shoot(path, e, a.samples, a.pct, BOX[m]); print('FRAME', f, m, '%.2f' % t, 'build %.1f render %.1f' % (T1 - T0, time.time() - T1), flush=True)
