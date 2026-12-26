"""python finish.py FRAMES LABELS SOUND.wav OUT.mp4 [height]: adds captions and sound."""
import sys, os, subprocess, numpy as np
from PIL import Image
fr, lb, wav, out = sys.argv[1:5]; H = int(sys.argv[5]) if len(sys.argv) > 5 else 1920; W = H * 9 // 16; k = H / 1920; M = ['chrome', 'glass', 'gold', 'liquid', 'fabric', 'stone']; TX = {m: np.asarray(Image.open(f'{lb}/{m}.png').convert('RGBA').resize((W, round(260 * k)), Image.LANCZOS), 'f4') / 255 for m in M}
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE); rg = np.random.default_rng(5)
for f in range(270):
    im = Image.open(f'{fr}/{f:04d}.png').convert('RGB'); im = im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS); v = np.asarray(im, 'f4') / 255; g = (f - 38) % 270; m = M[(g // 45 + 1) % 6]; t = (g % 45) / 30
    a = min(1, max(0, (t - .07) / .12)) * min(1, max(0, (1.43 - t) / .08)); dy = 34 * np.exp(-max(0, t - .07) / .075); y = round((1178 + dy) * k)
    if a > 0: x = TX[m]; h = x.shape[0]; al = x[..., 3:] * a; v = v.copy(); v[y:y + h] = v[y:y + h] * (1 - al) + x[..., :3] * al
    ff.stdin.write(np.clip(v * 255 + rg.random(v.shape[:2])[..., None] - .0, 0, 255).astype('u1').tobytes())      # a hair of dither keeps the smooth walls free of banding
ff.stdin.close(); sys.exit(ff.wait())
