"""Director Showcase — cartridge label = the SKILL.md file (look A), replaces the FLORA label of the stunn3d copy.
python3 skill_label.py  ->  tex/skill_art.png (1380x1270, as seen on the cartridge)
                            tex/cart_base_skill.png (cartridge UV texture, label pasted like flora_label.py)
Same paste rectangle + rotation as code lab/blender/v3/flora_label.py, so the UV mapping stays valid."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.environ.get('TEX_DIR', os.path.join(HERE, 'tex'))   # Bibliotheks-Kopie: Pfade per Umgebung
MONO = os.environ.get('FONT_MONO', 'DepartureMono-Regular.otf'); GIL = os.environ.get('FONT_DISPLAY', 'Gilroy-ExtraBold.otf')
W, H = 1380, 1270
PAPER, INK, RED, TEAL, MUTED = (244, 236, 223), (22, 20, 15), (255, 59, 78), (63, 224, 197), (109, 101, 90)
random.seed(3)


def art():
    im = Image.new('RGB', (W, H), PAPER)
    px = im.load()
    for _ in range(60000):                                   # paper grain
        x, y = random.randrange(W), random.randrange(H); d = random.randint(-10, 4)
        r, g, b = px[x, y]; px[x, y] = (r + d, g + d, b + d)
    d = ImageDraw.Draw(im)
    C = 230                                                  # folded corner top right
    d.polygon([(W - C, 0), (W, 0), (W, C)], fill=(58, 29, 20))
    d.polygon([(W - C, 0), (W - C, C), (W, C)], fill=(216, 203, 182))
    d.line([(W - C, 0), (W - C, C), (W, C)], fill=(190, 176, 155), width=4)
    mono = lambda s: ImageFont.truetype(MONO, s)
    gil = ImageFont.truetype(GIL, 250)
    d.text((90, 90), 'SKILL.md', font=mono(118), fill=INK)
    d.rectangle((90, 245, 760, 256), fill=RED)
    d.text((84, 300), 'director', font=gil, fill=INK)
    d.text((92, 600), 'name: director', font=mono(62), fill=MUTED)
    d.text((92, 680), 'role: script · board · cut', font=mono(62), fill=MUTED)
    # markdown body lines: grey bars, two red (rules), one teal (sound)
    widths = [980, 760, 1090, 640, 900, 820]
    for k, w in enumerate(widths):
        col = RED if k in (1, 4) else (TEAL if k == 3 else (176, 166, 150))
        d.rounded_rectangle((92, 800 + k * 66, 92 + w, 800 + k * 66 + 26), 13, fill=col)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    return im


if __name__ == '__main__':
    a = art(); a.save(os.path.join(TEX, 'skill_art.png'))
    base = Image.open(os.path.join(TEX, 'tex set', 'catri', 'catridge_1_Base_color.png')).convert('RGBA')
    x0, y0, x1, y1 = 1816, 2695, 3085, 4077
    lab = a.resize((y1 - y0, x1 - x0), Image.LANCZOS).rotate(90, expand=True)
    m = Image.new('L', lab.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, lab.size[0] - 1, lab.size[1] - 1), 40, fill=255)
    base.paste(lab, (x0, y0), m)
    base.save(os.path.join(TEX, 'cart_base_skill.png'))
    print('ok', a.size)
