"""python finish.py FRAMES LABELS SOUND.wav|- OUT.mp4 [height]: adds the number, captions and sound. With OUT.png and a list of frames as [height], writes a contact sheet instead. YEAR=1 makes the 2026 edition (months under the number, 2027 at the end)."""
import sys, os, math, subprocess, numpy as np
from PIL import Image
os.environ.setdefault('SHAPES', ''); fr, lb, wav, out = sys.argv[1:5]; sheet = out.endswith('.png'); H = 1920 if len(sys.argv) < 6 or sheet else int(sys.argv[5]); ids = [int(x) for x in sys.argv[5].split(',')] if sheet else range(360); H = 960 if sheet else H; W = H * 9 // 16; K = H / 1920
S2, S3, S4, S5, S6 = 66, 111, 150, 225, 318; INK = {'white': (1., 1., 1.), 'dark': (.067, .075, .11)}.get(os.environ.get('INK')); NUM = np.load(os.path.join(lb, 'num.npy')); C = {}
def lab(n, s=1.):
    k = (n, round(s, 3))
    if k not in C: im = Image.open(f'{lb}/{n}.png').convert('RGBA').resize((round(W * s), round(300 * K * s)), Image.LANCZOS); C[k] = np.asarray(im, 'f4').copy() / 255; INK and C[k].__setitem__((..., slice(0, 3)), INK)
    return C[k]
def over(v, n, cy, a=1., s=1., dx=0.):                                   # centred on cy (full-size pixels)
    if a <= 0: return
    x = lab(n, s); h, w = x.shape[:2]; y0, x0 = round(cy * K - h / 2), round((540 + dx) * K - w / 2); a0, b0 = max(0, -y0), max(0, -x0); q = v[y0 + a0:y0 + h, max(0, x0):x0 + w]; x = x[a0:a0 + q.shape[0], b0:b0 + q.shape[1]]; al = x[..., 3:] * a; q[:] = q * (1 - al) + x[..., :3] * al
r = lambda f, a, n=4.: float(np.clip((f - a) / n, 0, 1)); NY = 1092; YR = bool(os.environ.get('YEAR')); HOOK, END = ('hook26', 'hello') if YR else ('hook', 'worth')
def month(p): d = p / 100 * 365; return next(i for i, e in enumerate((31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 366)) if d < e)
def frame(f):
    v = np.asarray(Image.open(f'{fr}/{f:04d}.png').convert('RGB').resize((W, H), Image.LANCZOS), 'f4').copy() / 255; n = int(NUM[f])
    hk = 1 - r(f, 58, 5) if f < S2 else r(f, 338, 8); over(v, HOOK, 372 + 26 * (1 - hk) * (1 if f > S6 else -1), hk)
    if f < S5:
        nud = 0.
        for a in (174, 197): nud += 13 * math.sin(math.pi * r(f, a, 6)) * (1 if a == 174 else 1.5)                   # the number strains with the metal
        over(v, 'n99' if f >= S4 else 'n99d' if n == 99 else f'n{n}', NY - nud, s=1 + .10 * math.exp(-(f - S4) / 3) if f >= S4 else 1.)
    elif f < S6: over(v, 'n100', NY, 1 - r(f, 243, 5), 1 + .22 * math.exp(-(f - S5) / 3.)); over(v, END, 1200 + 30 * math.exp(-max(0, f - 256) / 2.5), r(f, 256, 4) * (1 - r(f, 311, 5)))
    else: over(v, f'n{n}' if n != 99 else 'n99d', NY, r(f, 323, 4))
    if YR and f < 178 + 4: over(v, 'm11l' if f >= S4 else f'm{month(n)}', 1232, 1 - r(f, 174, 4))
    if YR and f >= 323: over(v, f'm{month(n)}', 1232, r(f, 323, 4))
    over(v, 'any', 1232 + 16 * math.exp(-max(0, f - 178) / 3), r(f, 178, 6) * (1 - r(f, 220, 4)) if f < S5 else 0); return v
if sheet:
    w = 300; n = 6; I = Image.new('RGB', (w * n, 533 * -(-len(ids) // n)))
    for k, i in enumerate(ids): I.paste(Image.fromarray((np.clip(frame(i), 0, 1) * 255).astype('u1')).resize((w, 533), Image.LANCZOS), (k % n * w, k // n * 533))
    I.save(out); sys.exit()
snd = [] if wav == '-' else ['-i', wav, '-c:a', 'aac', '-b:a', '256k', '-shortest']; rg = np.random.default_rng(5)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', *snd, '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for f in ids: v = frame(f); ff.stdin.write(np.clip(v * 255 + rg.random(v.shape[:2])[..., None], 0, 255).astype('u1').tobytes())
ff.stdin.close(); sys.exit(ff.wait())
