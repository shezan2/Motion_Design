import sys, glob, os
from PIL import Image, ImageDraw
d, o, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); fs = sorted(glob.glob(d + '/*.png')); W, H = 640, 360; im = Image.new('RGB', (W * n, H * -(-len(fs) // n)))
for i, f in enumerate(fs): t = Image.open(f).convert('RGB').resize((W, H)); ImageDraw.Draw(t).text((8, 8), os.path.basename(f)[:-4], fill='red'); im.paste(t, (i % n * W, i // n * H))
im.save(o)
