"""Average the motion-blur samples, add fine grain so dark gradients don't band, and encode: python assemble.py <frames dir> <wav> <out.mp4> [folder of replacement frames for the end card]"""
import sys, os, glob, subprocess, numpy as np
from PIL import Image
src, wav, out = sys.argv[1:4]; alt = sys.argv[4] if len(sys.argv) > 4 else None; rng = np.random.default_rng(3); G = [rng.normal(0, .9, (1080, 1920, 1)).astype(np.float32) for _ in range(12)]
def frame(n):
    for d in ([alt] if alt else []) + [src]:
        s = sorted(glob.glob(f'{d}/{n:04d}_*.jpg'))
        if s: return np.mean([np.asarray(Image.open(f).convert('RGB'), np.float32) for f in s], 0)
        if os.path.exists(f'{d}/{n:04d}.png'): return np.asarray(Image.open(f'{d}/{n:04d}.png').convert('RGB'), np.float32)
    sys.exit(f'frame {n} is missing')
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '25', '-i', '-', '-i', wav, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', '36', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for n in range(900): ff.stdin.write(np.clip(frame(n) + G[n % 12] * (n < 595) + .5, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); sys.exit(ff.wait())
