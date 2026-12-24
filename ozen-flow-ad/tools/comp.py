"""Backdrops, star wipes, type and grain over the Blender frames.
python comp.py <raw dir> <type dir> <out dir> <width> [frame ...]      stills (jpg)
python comp.py <raw dir> <type dir> <out.mp4> <width>                  the whole film"""
import sys, os, json, subprocess, functools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import film as K; from grad import *; import cv2
from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1)
RAW, TY, OUT, W = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); H = W * 9 // 16; MAP = json.load(open(f'{TY}/map.json')) if os.path.exists(f'{TY}/map.json') else {}
X = (np.arange(W, dtype='f4') + .5) / W; Y = ((np.arange(H, dtype='f4') + .5) / H)[:, None]; P = np.array([s[0] for s in STOPS]); C = np.array([hexc(s[1]) for s in STOPS]); LUT = np.stack([np.interp(np.linspace(0, 1, 4096), P, C[:, i]) for i in range(3)], -1).astype('f4')
CREAM, INK, WALL = (hexc(c).astype('f4') for c in ('#EFEEEA', '#0c0c0d', '#2b2b2a'))
def heatf(v): b, s, a, p, f, sp = v; c = b + s * (X - .5) + a * np.sin(2 * np.pi * (f * X + p)); d = np.clip((Y - c) / sp + .5, 0, 1); return LUT[(d * 4095).astype('i4')]
def iris(t, a, b):       # a wipe in the shape of the brand star, opening from wherever the star is
    k = K.ins(a, b, 1.9)(t)
    if k <= 0: return None
    cx, cy = K.star_x(t) / K.WX, .5 - K.star_y(t) / K.WY; x = (X - .5 - cx) * 16 / 9; y = Y - cy; r = .12 + 3.6 * k; u = np.abs(x * .94 + y * .34); v = np.abs(y * .94 - x * .34); p = .5 + .5 * k; d = (u ** p + v ** p) ** (1 / p); m = np.clip((r * min(1, k * 14) - d) / (.02 + .10 * k) + .5, 0, 1); return m[..., None]
def back(t):
    if t < 6.45: k = K.smo(2.5, 3.35)(t); return np.broadcast_to(WALL * (1 - k) + INK * k, (H, W, 3)).copy()
    if t < 7.15: m = iris(t, K.EV['flood'], 7.05); return INK * (1 - m) + CREAM * m if m is not None else np.broadcast_to(INK, (H, W, 3)).copy()
    if t < 10.9: return np.broadcast_to(CREAM, (H, W, 3)).copy()
    if t < 16.9: k = K.smo(10.9, 11.4)(t) * (1 - K.smo(16.4, 16.9)(t)); return CREAM * (1 - k) + heatf(K.heat_at(t)) * k
    if t < 20.8: m = iris(t, K.EV['iris'], 20.62); b = np.broadcast_to(CREAM, (H, W, 3)).copy(); return b if m is None else b * (1 - m) + INK * m
    if t < 25.05: return np.broadcast_to(INK, (H, W, 3)).copy()
    return heatf(K.heat_at(t))
GR = []
for s in range(10): n = np.random.default_rng(s).normal(0, 1, (1080, 1920)).astype('f4'); n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1)) / 1.7; GR.append((n if W == 1920 else n[:H, :W])[..., None])
def frame(f):
    t = f / K.FPS; im = back(t); r = cv2.imread(f'{RAW}/{f:04d}.png', cv2.IMREAD_UNCHANGED)
    if r is not None:
        r = r.astype('f4') / 255; a = r[..., 3:]; c = r[..., 2::-1] * a
        if r.shape[1] != W: c = cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        if 24.4 < t < 25.1: k = .6 * INK * K.smo(24.45, 24.98)(t); c = c + a * k * (1 - c)      # the ad's black becomes the stage's black
        im = np.clip(c + im * (1 - np.clip(a, 0, 1)), 0, 1)
    k = MAP.get(str(f))
    if k is not None:
        q = cv2.imread(f'{TY}/{k:04d}.png', cv2.IMREAD_UNCHANGED).astype('f4') / 255
        c = q[..., 2::-1] * q[..., 3:]; a = q[..., 3:]
        if W != 1920: c = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)[..., None]
        im = c + im * (1 - a)
    lum = im.mean(-1, keepdims=True); im = im + GR[f * 7 % 10] * (.010 + .012 * np.clip(1 - np.abs(lum - .45) * 2, 0, 1)); return (np.clip(im, 0, 1) * 255 + .5).astype('u1')
def cues():
    o = {}
    for f in range(K.N):
        t = f / K.FPS; s = [[i, round(t - a, 4), None if b is None else round(b - t, 4)] for i, a, b in K.TEXT if t >= a and (b is None or t < b + .5)]
        if s: o[f] = s
    return o
if __name__ == '__main__':
    if RAW == 'cues': json.dump(cues(), open(OUT, 'w')); sys.exit()
    if OUT.endswith('.mp4'):
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(K.FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        with ThreadPoolExecutor(3) as x:
            for i in range(0, K.N, 24):
                for im in x.map(frame, range(i, min(K.N, i + 24))): p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait(); print('film', p.returncode)
    else:
        os.makedirs(OUT, exist_ok=True); fr = [int(x) for x in sys.argv[5:]] or list(range(K.N))
        with ThreadPoolExecutor(3) as x: list(x.map(lambda f: cv2.imwrite(f'{OUT}/{f:04d}.jpg', frame(f)[..., ::-1], [1, 92]), fr))
