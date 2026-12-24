# On-screen lines, drawn over the render. Each word fades up from blurred to sharp with a small rise, and leaves the same way.
# python titles.py <in.png> <out.png|jpg> <t>
import sys, os; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); D, X = 'Newsreader-Display.ttf', 'Newsreader-Text.ttf'; INK, CREAM, CLAY, MID = (31, 30, 27), (250, 249, 245), (201, 97, 63), (120, 114, 101)
#         in    out   line                              y     size  colour
LINES = [(0.25, 2.6,  'It starts with a sentence.',     .13,  .066, INK,   D),
         (8.2,  11.2, 'It thinks in three dimensions.', .115, .066, INK,   D),
         (13.0, 16.4, 'Reads the dense stuff.',         .115, .066, CREAM, D),
         (17.0, 20.6, 'Checks its own work.',           .115, .066, CREAM, D),
         (21.6, 23.6, 'And keeps going.',               .115, .066, INK,   D),
         (32.6, 99,   'Opus 5.6',                       .675, .066, CLAY,  D),
         (33.2, 99,   'Try it at claude.ai',            .775, .042, INK,   X),
         (33.6, 99,   'Spec ad. Not affiliated with Anthropic.', .93, .026, MID, X)]
def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def draw(im, t):
    W, HH = im.size; im = im.convert('RGB')
    for a, b, s, y, size, col, font in LINES:
        if not a <= t <= b + 1: continue
        f = ImageFont.truetype(os.path.join(H, 'fonts', font), round(size * HH)); track = -0.018 * size * HH if size > .04 else 0; words = s.split(' '); sp = f.getlength(' ') + track
        wid = [sum(f.getlength(c) + track for c in w) for w in words]; x = (W - sum(wid) - sp * (len(words) - 1)) / 2; asc, desc = f.getmetrics()
        for i, w in enumerate(words):
            p = ease((t - a - .08 * i) / .55) * (1 - ease((t - b - .05 * i) / .45))
            if p > 0.003:
                m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); cx = x
                for c in w: d.text((cx, y * HH - asc * .62 + (1 - ease((t - a - .08 * i) / .55)) * .018 * HH), c, font=f, fill=255); cx += f.getlength(c) + track
                if p < .995: m = m.filter(ImageFilter.GaussianBlur((1 - p) * .012 * HH)).point(lambda v: int(v * p))
                im.paste(Image.new('RGB', im.size, col), (0, 0), m)
            x += wid[i] + sp
    return im
if __name__ == '__main__': draw(Image.open(sys.argv[1]), float(sys.argv[3])).save(sys.argv[2], quality=93)
