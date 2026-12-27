"""python finish.py FRAMES LABELS SOUND.wav|- OUT.mp4 [height]: adds the captions and the sound."""
import sys, os, math, subprocess, numpy as np
from PIL import Image
fr, lb, wav, out = sys.argv[1:5]; H = int(sys.argv[5]) if len(sys.argv) > 5 else 1920; W = H * 9 // 16; K = H / 1920; ss = lambda f, a, n: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., (f - a) / n))); back = lambda f, a: 1 - math.exp(-max(0, f - a) / 2.4)
L = {n: np.asarray(Image.open(f'{lb}/{n}.png').convert('RGBA').resize((W, round(300 * K)), Image.LANCZOS), 'f4') / 255 for n in ('hook', 'wait', 'comes')}
def over(v, n, cy, a):
    if a > 0: x = L[n]; y = round(cy * K - x.shape[0] / 2); q = v[y:y + x.shape[0]]; al = x[..., 3:] * a; q[:] = q * (1 - al) + x[..., :3] * al
def frame(f):
    v = np.asarray(Image.open(f'{fr}/{f:04d}.png').convert('RGB').resize((W, H), Image.LANCZOS), 'f4').copy() / 255
    if f < 90: a = 1 - ss(f, 50, 5); over(v, 'hook', 388 - 26 * (1 - a), a)
    if 132 <= f < 180: over(v, 'wait', 388 + 30 * (1 - back(f, 138)), ss(f, 138, 4))
    if 234 <= f < 264: over(v, 'comes', 388, ss(f, 235, 3))
    if f >= 324: over(v, 'hook', 388 + 34 * (1 - back(f, 343)), ss(f, 343, 6))
    return v
snd = [] if wav == '-' else ['-i', wav, '-c:a', 'aac', '-b:a', '256k', '-shortest']; rg = np.random.default_rng(5)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', *snd, '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for f in range(360): v = frame(f); ff.stdin.write(np.clip(v * 255 + rg.random(v.shape[:2])[..., None], 0, 255).astype('u1').tobytes())
ff.stdin.close(); sys.exit(ff.wait())
