"""python finish.py FRAMES LABELS SOUND.wav|- OUT.mp4 [height] [step]: adds the captions and the sound. step 2 = a rough preview made from every second frame."""
import sys, os, math, subprocess, numpy as np
from PIL import Image
from beats import *
fr, lb, wav, out_ = sys.argv[1:5]; H = int(sys.argv[5]) if len(sys.argv) > 5 else 1920; ST = int(sys.argv[6]) if len(sys.argv) > 6 else 1; W = H * 9 // 16; K = H / 1920
L = {n[:-4]: np.asarray(Image.open(f'{lb}/{n}').convert('RGBA').resize((W, round(240 * K)), Image.LANCZOS), 'f4') / 255 for n in os.listdir(lb) if n.endswith('.png')}
IN = {1: (-9, -9), 2: (SPLASH, SPLASH + .30), 3: (5.93, TURN), 4: (KICK, KICK + .25), 5: (SNAP[0], MORE[0]), 6: (WAKE, OPEN), 7: (HIT, 0), 8: (22.36, 0)}; OUT = {1: GO + .02, 8: 23.60}   # when each title and second line arrive, and the two that leave before the cut
def over(v, n, y, a):
    if a > 0: x = L[n]; y = round(y * K); q = v[y:y + x.shape[0]]; al = x[..., 3:] * a; q[:] = q * (1 - al) + x[..., :3] * al
def frame(f):
    v = np.asarray(Image.open(f'{fr}/{f:04d}.png').convert('RGB').resize((W, H), Image.LANCZOS), 'f4').copy() / 255; t = f / FPS; n = shot(f); gone = ss((t - OUT[n]) / .16) if n in OUT else 0
    for k, y in (('t', 280), ('s', 402)):
        if f'{n}{k}' in L: u = t - IN[n][k == 's']; over(v, f'{n}{k}', y + 34 * math.exp(-max(0, u) * 14) - 24 * gone, cl((u + .034) / .12) * (1 - gone))
    return v
if __name__ == '__main__':
    snd = [] if wav == '-' else ['-i', wav, '-c:a', 'aac', '-b:a', '256k', '-shortest']; rg = np.random.default_rng(5)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(30 // ST), '-i', '-', *snd, '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out_], stdin=subprocess.PIPE)
    for f in range(0, TOTAL, ST): v = frame(f); ff.stdin.write(np.clip(v * 255 + rg.random(v.shape[:2])[..., None], 0, 255).astype('u1').tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
