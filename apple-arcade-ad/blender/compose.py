# Joins the shots (matched marble, 6-frame blend), sets the words, writes the video. python compose.py <frames dir> <out.mp4> [stills: t,t,... <sheet.jpg>]
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS, OV, CUT = 24, 3, [84, 216, 348, 480, 612]; HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../storyboard/fonts/InterDisplay-'
src, dst = sys.argv[1:3]; W, H = Image.open(f'{src}/s1_0000.png').size
INK = (29, 29, 31)   # text, colour, size and centre (fractions of the height), in, out, weight
T = [('Press.', INK, .136, .15, 1.0, 2.05, 1), ('Roll.', (7, 64, 60), .136, .15, 4.6, 6.75, 1), ('Race.', (255,) * 3, .136, .15, 10.5, 13.3, 1), ('Wander.', (255,) * 3, .136, .15, 15.5, 18.0, 1), ('Build.', (92, 21, 55), .136, .13, 21.2, 23.9, 1),
     ('Hundreds of games. No ads.', (255,) * 3, .088, .09, 26.7, 29.3, 1), ('No in-app purchases.', (255,) * 3, .088, .185, 27.3, 29.35, 1), ('Apple Arcade', INK, .15, .66, 31.0, 99, 1), ('Press play.', INK, .068, .785, 31.55, 99, 0), ('Spec ad. Not affiliated with Apple.', (110, 62, 64), .032, .915, 31.9, 99, 0)]
F = {}
def ease(k): k = max(0, min(1, k)); return 1 - (1 - k) ** 3
def words(im, t):
    for s, col, size, y, a, b, wt in T:
        if not a - .05 < t < b + .6: continue
        px = max(8, round(size * H)); f = F.setdefault((px, wt), ImageFont.truetype(FD + ('SemiBold' if wt else 'Regular') + '.otf', px)); tr = -.03 * px * wt; ch = []; x = 0
        for c in s: ch.append((c, x)); x += f.getlength(c) + tr
        x0 = W / 2 - (x - tr) / 2; n = 0; ws = {}
        for c, cx in ch: n += c == ' '; ws.setdefault(n, []).append((c, cx))
        for n, cs in ws.items():
            k = ease((t - a - n * .08) / .5); o = ease((t - b - n * .04) / .35) if t > b else 0; al = k * (1 - o); bl = ((1 - k) * .16 + o * .12) * px; dy = (.22 * (1 - k) - .12 * o) * px
            if al <= .004: continue
            m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
            for c, cx in cs: d.text((x0 + cx, y * H + dy), c, font=f, fill=255, anchor='lm')
            if bl > .3: m = m.filter(ImageFilter.GaussianBlur(bl))
            im.paste(Image.new('RGB', (W, H), col), (0, 0), m.point(lambda v: int(v * al)))
    return im
def img(n, f): return np.asarray(Image.open(f'{src}/s{n}_{f:04d}.png').convert('RGB'), np.float32)
def frame(f):
    n = 1 + sum(f >= c for c in CUT)
    for i, c in enumerate(CUT):
        if c - OV <= f < c + OV: k = (f - c + OV + 1) / (2 * OV + 1); a = img(i + 1, f) * (1 - k) + img(i + 2, f) * k; break
    else: a = img(n, f)
    return words(Image.fromarray(a.clip(0, 255).astype(np.uint8)), f / FPS)
if len(sys.argv) > 3:
    ts = [float(x) for x in sys.argv[3].split(',')]; c = 5; w = 384; h = w * H // W; sh = Image.new('RGB', (c * (w + 4), -(-len(ts) // c) * (h + 4)))
    for i, t in enumerate(ts): im = frame(round(t * FPS)).resize((w, h), 1); ImageDraw.Draw(im).text((4, 2), f'{t:.2f}', fill=(255, 0, 90)); sh.paste(im, ((i % c) * (w + 4), i // c * (h + 4)))
    sh.save(sys.argv[4], quality=90)
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    for f in range(34 * FPS): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); print('ffmpeg', p.wait(), dst)
