import sys, glob
from PIL import Image, ImageDraw
d = sys.argv[1]; cols = int(sys.argv[2]) if len(sys.argv) > 2 else 10
fs = sorted(glob.glob(d + '/f*.png')); ims = [Image.open(f).convert('RGB') for f in fs]; w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * w, rows * (h + 22)), 'white'); dr = ImageDraw.Draw(sheet)
for i, (f, im) in enumerate(zip(fs, ims)):
    x = (i % cols) * w; y = (i // cols) * (h + 22); sheet.paste(im, (x, y + 22)); dr.text((x + 4, y + 4), f.split('/')[-1], fill='black')
sheet.save(d + '/sheet.jpg', quality=85); print(sheet.size)
