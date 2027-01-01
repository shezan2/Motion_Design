"""python finish.py FRAMES LABELS SOUND.wav|- OUT.mp4 [height] [step]: adds a soft glow on the light, the words and the sound. step 2 = a rough preview from every second frame."""
import sys, subprocess, math, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from beats import *
fr, lb, wav, out_ = sys.argv[1:5]; H = int(sys.argv[5]) if len(sys.argv) > 5 else 1920; ST = int(sys.argv[6]) if len(sys.argv) > 6 else 1; W = H * 9 // 16; K = H / 1920
L = {n: np.asarray(Image.open(f'{lb}/{n}.png').convert('RGBA').resize((W, round(180 * K)), Image.LANCZOS), 'f4') / 255 for n in ('wait', 'line')}
def over(v, n, y, a):
    if a > 0: x = L[n]; y = round(y * K); q = v[y:y + x.shape[0]]; al = x[..., 3:] * a; q[:] = q * (1 - al) + x[..., :3] * al
def frame(f):
    im = Image.open(f'{fr}/{f:04d}.png').convert('RGB'); v = np.asarray(im.resize((W, H), Image.LANCZOS), 'f4').copy() / 255; t = f / FPS; n = shot(f)
    s = np.asarray(im.resize((W // 4, H // 4), Image.BOX), 'f4') / 255; hot = np.clip(s.max(2, keepdims=True) - .72, 0, 1) / .28 * np.clip((s.max(2, keepdims=True) - s.min(2, keepdims=True)) * 1.6 + .15, 0, 1); b = sum(gaussian_filter(s * hot, (q * K, q * K, 0)) for q in (3, 9, 26)) / 3
    if n != 5: v = 1 - (1 - v) * (1 - np.asarray(Image.fromarray((np.clip(b, 0, 1) * 255).astype('u1')).resize((W, H), Image.BICUBIC), 'f4') / 255 * .42)   # glow only where there is coloured light
    if n == 1: gone = ss((t - 1.44) / .14); over(v, 'wait', 270 - 24 * gone, 1 - gone)
    if n == 6: u = ss((t - 9.72) / .22); over(v, 'wait', 270 + 24 * (1 - u), u)   # back before the loop point, so the first frame is already complete
    if n == 5 and t >= LINE - .01: u = t - LINE; over(v, 'line', 880 + 26 * math.exp(-max(0, u) * 14), cl((u + .034) / .12))
    return v
if __name__ == '__main__':
    snd = [] if wav == '-' else ['-i', wav, '-c:a', 'aac', '-b:a', '256k', '-shortest']; rg = np.random.default_rng(5)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(30 // ST), '-i', '-', *snd, '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out_], stdin=subprocess.PIPE)
    for f in range(0, TOTAL, ST): v = frame(f); ff.stdin.write(np.clip(v * 255 + rg.random(v.shape[:2])[..., None], 0, 255).astype('u1').tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
