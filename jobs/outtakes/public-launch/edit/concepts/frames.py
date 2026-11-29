"""Key frames for the two directions (fast track: concept + look on one page).
Real brand fonts, real photos, the site's palette. 1080x1920 portrait (composed for 9:16 first).

    python3 edit/concepts/frames.py   -> edit/concepts/A1..A3.jpg, B1..B3.jpg
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
BRAND = HERE.parents[4] / "outtakes-launch-lottie/brand"
W, H = 1080, 1920
DARK, INK, GREEN, GREEN_ON_LIGHT = (15, 15, 17), (18, 18, 20), (75, 255, 44), (31, 158, 16)
LIGHT, CARD, PANEL, WHITE, MUTED = (229, 233, 236), (244, 246, 247), (216, 221, 225), (255, 255, 255), (120, 124, 130)


def font(name, size):
    return ImageFont.truetype(str(BRAND / "fonts" / f"{name}.ttf"), size)


def photo(name):
    return Image.open(BRAND / "photos" / f"{name}.jpg").convert("RGB")


def cover(im, w, h, fx, fy):
    """Crop im to fill w x h, keeping the focus point (fx, fy in source px) as central as the frame allows."""
    k = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * k + 0.5), int(im.height * k + 0.5)), Image.LANCZOS)
    x0 = int(np.clip(fx * k - w / 2, 0, im.width - w))
    y0 = int(np.clip(fy * k - h / 2, 0, im.height - h))
    return im.crop((x0, y0, x0 + w, y0 + h))


def glow(size, cx, cy, rx, ry, colour, strength):
    yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32)
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * strength
    a = np.zeros((size[1], size[0], 4), np.uint8)
    a[..., :3] = colour
    a[..., 3] = np.clip(g * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def grain(im, amount=6, seed=3):
    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype(np.int16) + rng.normal(0, amount, (im.height, im.width, 1)).astype(np.int16)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def card(base, box, radius, fill, shadow=(0, 24, 60, 0.28), border=None):
    """Rounded card with a soft drop shadow (dx, dy, blur, alpha)."""
    x0, y0, x1, y1 = box
    dx, dy, blur, alpha = shadow
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + dx, y0 + dy, x1 + dx, y1 + dy), radius, fill=(0, 0, 0, int(255 * alpha)))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, radius, fill=fill, outline=border, width=2 if border else 0)
    base.alpha_composite(lay)


def paste_round(base, im, xy, radius):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius, fill=255)
    base.paste(im, xy, m)


def fit(text, name, max_w, start):
    s = start
    while s > 10 and font(name, s).getbbox(text)[2] > max_w:
        s -= 2
    return font(name, s)


def photo_text(base, text, fnt, cx, cy, im, focus, alpha=1.0, blur_y=0):
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).text((cx, cy), text, font=fnt, fill=255, anchor="mm")
    x0, y0, x1, y1 = mask.getbbox()
    ph = cover(im, x1 - x0, y1 - y0, *focus)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    lay.paste(ph, (x0, y0))
    lay.putalpha(mask.point(lambda v: int(v * alpha)))
    if blur_y:
        a = np.asarray(lay).astype(np.float32)
        c = np.cumsum(np.pad(a, ((blur_y, blur_y), (0, 0), (0, 0)), mode="edge"), axis=0)
        a = (c[2 * blur_y:] - c[:-2 * blur_y])[: a.shape[0]] / (2 * blur_y)
        lay = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    base.alpha_composite(lay)


def icon_search(d, cx, cy, r, colour, w=5):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=colour, width=w)
    d.line((cx + r * 0.7, cy + r * 0.7, cx + r * 1.5, cy + r * 1.5), fill=colour, width=w)


def icon_camera(d, cx, cy, s, colour, w=4):
    d.rounded_rectangle((cx - s, cy - s * 0.62, cx + s, cy + s * 0.72), s * 0.22, outline=colour, width=w)
    d.rounded_rectangle((cx - s * 0.36, cy - s * 0.86, cx + s * 0.36, cy - s * 0.56), s * 0.1, fill=colour)
    d.ellipse((cx - s * 0.4, cy - s * 0.32, cx + s * 0.4, cy + s * 0.48), outline=colour, width=w)


def icon_broken_image(d, cx, cy, s, colour, w=7):
    d.rounded_rectangle((cx - s, cy - s * 0.78, cx + s, cy + s * 0.78), s * 0.16, outline=colour, width=w)
    d.line([(cx - s * 0.78, cy + s * 0.52), (cx - s * 0.28, cy - s * 0.06), (cx + s * 0.02, cy + s * 0.24),
            (cx + s * 0.34, cy - s * 0.18), (cx + s * 0.78, cy + s * 0.52)], fill=colour, width=w, joint="curve")
    d.ellipse((cx + s * 0.3, cy - s * 0.58, cx + s * 0.56, cy - s * 0.32), outline=colour, width=w)
    # the tear: a zigzag cut through the frame, the right half dropped a little
    d.line([(cx + s * 0.05, cy - s * 0.86), (cx - s * 0.12, cy - s * 0.3), (cx + s * 0.1, cy + s * 0.1),
            (cx - s * 0.08, cy + s * 0.86)], fill=(28, 28, 32), width=w + 10)


def heart(d, cx, cy, s, colour):
    d.ellipse((cx - s, cy - s * 0.75, cx, cy + s * 0.25), fill=colour)
    d.ellipse((cx, cy - s * 0.75, cx + s, cy + s * 0.25), fill=colour)
    d.polygon([(cx - s * 0.97, cy - s * 0.12), (cx + s * 0.97, cy - s * 0.12), (cx, cy + s * 1.0)], fill=colour)


def chip(d, x, y, text, fnt, fill, ink, pad=(26, 14), outline=None):
    tw = d.textbbox((0, 0), text, font=fnt)[2]
    h = fnt.size + pad[1] * 2
    d.rounded_rectangle((x, y, x + tw + pad[0] * 2, y + h), h / 2, fill=fill, outline=outline, width=3 if outline else 0)
    d.text((x + pad[0], y + h / 2), text, font=fnt, fill=ink, anchor="lm")
    return x + tw + pad[0] * 2


def profile_card(base, box, shots, title="Your photographer"):
    """The site's photographer card, from the client's side: avatar, name, sports, three shots, packages, Book."""
    x0, y0, x1, y1 = box
    card(base, box, 44, WHITE + (255,))
    d = ImageDraw.Draw(base)
    ax, ay, ar = x0 + 56 + 62, y0 + 56 + 62, 62
    d.ellipse((ax - ar, ay - ar, ax + ar, ay + ar), fill=INK)
    icon_camera(d, ax, ay + 4, 30, WHITE)
    d.text((x0 + 210, y0 + 92), title, font=font("ot-display", 50), fill=INK, anchor="lm")
    d.text((x0 + 210, y0 + 146), "Sports photographer · Singapore", font=font("ot-body", 28), fill=MUTED, anchor="lm")
    cx = x0 + 56
    f = font("ot-body-medium", 28)
    cx = chip(d, cx, y0 + 214, "Rugby", f, GREEN, INK) + 14
    cx = chip(d, cx, y0 + 214, "Football", f, None, INK, outline=PANEL) + 14
    chip(d, cx, y0 + 214, "Netball", f, None, INK, outline=PANEL)
    tw = (x1 - x0 - 56 * 2 - 2 * 18) // 3
    th = int(tw * 1.3)
    for i, (name, focus) in enumerate(shots):
        paste_round(base, cover(photo(name), tw, th, *focus), (x0 + 56 + i * (tw + 18), y0 + 310), 26)
    yb = y0 + 310 + th + 50
    d.text((x0 + 56, yb), "Packages from", font=font("ot-body", 28), fill=MUTED, anchor="lt")
    d.text((x0 + 56, yb + 40), "S$70", font=font("ot-display", 76), fill=INK, anchor="lt")
    bw, bh = 300, 96
    d.rounded_rectangle((x1 - 56 - bw, yb + 14, x1 - 56, yb + 14 + bh), bh / 2, fill=GREEN)
    d.text((x1 - 56 - bw / 2, yb + 14 + bh / 2), "See packages", font=font("ot-body-medium", 32), fill=INK, anchor="mm")


def save(im, name):
    grain(im.convert("RGB"), 4).save(HERE / f"{name}.jpg", quality=92)
    print(name)


# ---------------------------------------------------------------- A: Whatever you play (light, product-led)
def a1():
    im = Image.new("RGBA", (W, H), LIGHT + (255,))
    im.alpha_composite(glow((W, H), W / 2, H * 0.98, W * 0.9, 420, (255, 255, 255), 0.55))
    big = fit("RUGBY", "ot-wordmark", 880, 420)       # inside the Instagram safe zone (right edge <= 930)
    photo_text(im, "RUGBY", big, W / 2 - 30, 900, photo("teaser-more-3"), (781, 512))
    photo_text(im, "PADEL", big, W / 2 - 20, 900 + 440, photo("teaser-more-14"), (809, 1231), alpha=0.55, blur_y=46)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 520), "01  /  06", font=font("ot-label", 26), fill=MUTED, anchor="mm")
    save(im, "A1")


def a2():
    im = Image.new("RGBA", (W, H), LIGHT + (255,))
    im.alpha_composite(glow((W, H), W / 2, 1080, 560, 620, GREEN, 0.28))
    d = ImageDraw.Draw(im)
    # the search bar the card inflated from, still docked above it
    card(im, (90, 330, W - 90, 446), 58, WHITE + (255,), shadow=(0, 14, 34, 0.18))
    d = ImageDraw.Draw(im)
    icon_search(d, 156, 382, 17, INK)
    d.text((206, 388), "Rugby photographer", font=font("ot-body-medium", 34), fill=INK, anchor="lm")
    chip(d, 620, 362, "Sat 12 Dec", font("ot-body-medium", 28), LIGHT, INK)
    profile_card(im, (90, 520, W - 90, 1490), [("teaser-more-3", (781, 512)), ("teaser-more-1", (1024, 698)),
                                               ("teaser-more-6", (555, 680))])
    save(im, "A2")


def a3():
    im = Image.new("RGBA", (W, H), DARK + (255,))
    im.paste(cover(photo("teaser-more-1"), W, H, 1024, 698), (0, 0))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = np.zeros((H, W, 4), np.uint8)
    a[..., 3] = (np.clip((np.arange(H) - H * 0.62) / (H * 0.38), 0, 1) ** 1.4 * 200).astype(np.uint8)[:, None]
    im.alpha_composite(Image.fromarray(a, "RGBA"))
    d = ImageDraw.Draw(im)
    chip(d, 90, 300, "Your photos are in · Sat 12 Dec", font("ot-body-medium", 30), (255, 255, 255, 235), INK)
    names = [("teaser-more-3", (781, 512)), ("teaser-more-6", (555, 680)), ("teaser-more-3", (1600, 700))]
    tw, th = 288, 330
    for i, (n, f) in enumerate(names):
        x = 90 + i * (tw + 18)
        card(im, (x, 1250, x + tw, 1250 + th), 22, WHITE + (255,), shadow=(0, 16, 30, 0.45))
        paste_round(im, cover(photo(n), tw - 8, th - 8, *f), (x + 4, 1254), 19)
    save(im, "A3")


# ---------------------------------------------------------------- B: Full time. No photo. (dark matchday graphic)
def matchday(im, home="LIONS RFC", away="HARBOUR RFC", score=("24", "17")):
    im.alpha_composite(glow((W, H), W / 2, H * 1.02, W * 0.95, 520, GREEN, 0.34))
    stripes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    for x in range(-H, W + H, 64):
        sd.polygon([(x, 0), (x + 22, 0), (x + 22 - int(H * 0.21), H), (x - int(H * 0.21), H)], fill=(255, 255, 255, 7))
    im.alpha_composite(stripes)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 300), "FULL TIME  ·  CLUB FINAL", font=font("ot-label", 28), fill=(170, 174, 180), anchor="mm")
    sf = font("ot-wordmark", 230)
    d.text((W / 2 - 30, 452), score[0], font=sf, fill=GREEN, anchor="rm")
    d.text((W / 2, 452), "-", font=sf, fill=(90, 92, 98), anchor="mm")
    d.text((W / 2 + 30, 452), score[1], font=sf, fill=WHITE, anchor="lm")
    tf = font("ot-display", 34)
    d.text((W / 2 - 60, 590), home, font=tf, fill=WHITE, anchor="rm")
    d.text((W / 2 + 60, 590), away, font=tf, fill=(150, 154, 160), anchor="lm")
    return (90, 660, W - 90, 1330)


def b1():
    im = Image.new("RGBA", (W, H), DARK + (255,))
    box = matchday(im)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 36, fill=(28, 28, 32))
    for x in range(box[0] + 18, box[2] - 18, 34):          # dashed edge: an empty slot waiting for a photo
        d.line((x, box[1], x + 16, box[1]), fill=(70, 72, 78), width=4)
        d.line((x, box[3], x + 16, box[3]), fill=(70, 72, 78), width=4)
    for y in range(box[1] + 18, box[3] - 18, 34):
        d.line((box[0], y, box[0], y + 16), fill=(70, 72, 78), width=4)
        d.line((box[2], y, box[2], y + 16), fill=(70, 72, 78), width=4)
    icon_broken_image(d, W / 2, (box[1] + box[3]) / 2 - 20, 120, (92, 94, 102))
    d.text((W / 2, (box[1] + box[3]) / 2 + 150), "photo_final.jpg  ·  no file", font=font("ot-body", 28), fill=(92, 94, 102), anchor="mm")
    sf = fit("NOBODY GOT THE SHOT.", "ot-wordmark", 940, 140)
    d.text((W / 2, 1440), "NOBODY GOT THE SHOT.", font=sf, fill=WHITE, anchor="mm")
    save(im, "B1")


def b2():
    im = Image.new("RGBA", (W, H), DARK + (255,))
    im.alpha_composite(glow((W, H), W / 2, H * 1.02, W * 0.95, 520, GREEN, 0.34))
    d = ImageDraw.Draw(im)
    f1 = fit("BOOK THE PHOTOGRAPHER.", "ot-wordmark", 930, 120)
    d.text((W / 2, 330), "NEXT GAME,", font=f1, fill=WHITE, anchor="mm")
    d.text((W / 2, 330 + f1.size * 0.98), "BOOK THE PHOTOGRAPHER.", font=f1, fill=GREEN, anchor="mm")
    box = (70, 560, W - 70, 1560)
    d.rounded_rectangle(box, 40, fill=LIGHT)          # the empty box, opened: a window onto the site
    im.alpha_composite(glow((W, H), W / 2, 1200, 420, 380, (255, 255, 255), 0.5))
    profile_card(im, (120, 610, W - 120, 1510), [("teaser-more-3", (781, 512)), ("teaser-more-1", (1024, 698)),
                                                 ("teaser-more-6", (555, 680))])
    save(im, "B2")


def b3():
    im = Image.new("RGBA", (W, H), DARK + (255,))
    box = matchday(im)
    ph = cover(photo("teaser-more-3"), box[2] - box[0], box[3] - box[1], 781, 512)
    paste_round(im, ph, box[:2], 36)
    d = ImageDraw.Draw(im)
    # the credit chip on the photo: the real photographer's name goes here
    cx0, cy0 = box[0] + 28, box[3] - 28 - 70
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((cx0, cy0, cx0 + 610, cy0 + 70), 35, fill=(15, 15, 17, 205))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    icon_camera(d, cx0 + 44, cy0 + 37, 15, WHITE, 3)
    d.text((cx0 + 78, cy0 + 36), "Shot by Your Photographer · booked on Outtakes", font=font("ot-body-medium", 24), fill=WHITE, anchor="lm")
    heart(d, 132, 1430, 26, GREEN)
    lf = font("ot-display", 52)
    d.text((176, 1430), "1,284", font=lf, fill=WHITE, anchor="lm")
    d.text((176 + d.textbbox((0, 0), "1,284", font=lf)[2] + 16, 1434), "likes", font=font("ot-body", 30), fill=(150, 154, 160), anchor="lm")
    d.rounded_rectangle((W - 90 - 230, 1392, W - 90, 1470), 39, fill=GREEN)
    d.text((W - 90 - 115, 1431), "Posted", font=font("ot-body-medium", 32), fill=INK, anchor="mm")
    save(im, "B3")


for fn in (a1, a2, a3, b1, b2, b3):
    fn()
