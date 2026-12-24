"""Rebuilds the scale's glass face as sharp artwork from the real product photo.
Out: assets/tex/face.png (4096, print layer) and display_*.png (display states, emissive).
Run: python make_textures.py   (needs opencv, pillow, numpy)"""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = R + '/assets/'; T = A + 'tex/'
N = 4096; K = N / 2000          # all coordinates below are measured on the flattened 2000 px face
im = cv2.imread(A + 'site/body-composition-front-transparent.webp', -1)[..., :3]
M = cv2.getPerspectiveTransform(np.float32([[267, 348.5], [1290, 260], [1290, 1508], [267, 1421]]), np.float32([[0, 0], [N, 0], [N, N], [0, N]]))
flat = cv2.warpPerspective(im, M, (N, N), flags=cv2.INTER_CUBIC)
def box(x0, y0, x1, y1): return tuple(int(v * K) for v in (x0, y0, x1, y1))
def crisp(gray, lo, hi): return np.clip((gray.astype(np.float32) - lo) / (hi - lo), 0, 1)   # re-sharpen an upscaled edge
# --- print layer: icons + labels traced from the photo, real logo file on top
g = cv2.GaussianBlur(cv2.cvtColor(flat, cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
mask = np.zeros((N, N), np.float32); x0, y0, x1, y1 = box(760, 940, 1260, 1470); mask[y0:y1, x0:x1] = crisp(g[y0:y1, x0:x1], 110, 170)
face = Image.new('RGB', (N, N), (13, 14, 14)); face.paste((236, 238, 236), (0, 0), Image.fromarray((mask * 255).astype(np.uint8)))
logo = Image.open(A + 'site/logo-intelli8-updated.png').convert('RGBA'); w = int(395 * K); logo = logo.resize((w, int(w * logo.height / logo.width)), 3); face.paste(logo, (int(775 * K), int(1722 * K)), logo)
face.save(T + 'face.png')
# --- display: 7-segment digits measured from the photo, icons traced
D0 = (757, 118, 1246, 897); S = 4; DW, DH = (D0[2] - D0[0]) * S, (D0[3] - D0[1]) * S
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', ' ': ''}
def digit(d, ch, x, y, w, h, t, col):
    c = t * .55; m = y + h / 2; x2, y2 = x + w, y + h; q = t * .5; gp = t * .28
    P = {'a': [(x + t, y), (x2 - t, y), (x2 - t - c * .4, y + t), (x + t + c * .4, y + t)], 'd': [(x + t + c * .4, y2 - t), (x2 - t - c * .4, y2 - t), (x2 - t, y2), (x + t, y2)],
         'g': [(x + t + gp, m), (x + t + c + gp, m - q), (x2 - t - c - gp, m - q), (x2 - t - gp, m), (x2 - t - c - gp, m + q), (x + t + c + gp, m + q)],
         'f': [(x, y + t * .8), (x + t, y + t + c), (x + t, m - c - gp), (x, m - gp)], 'e': [(x, m + gp), (x + t, m + c + gp), (x + t, y2 - t - c), (x, y2 - t * .8)],
         'b': [(x2, y + t * .8), (x2 - t, y + t + c), (x2 - t, m - c - gp), (x2, m - gp)], 'c': [(x2, m + gp), (x2 - t, m + c + gp), (x2 - t, y2 - t - c), (x2, y2 - t * .8)]}
    for s in SEG[ch]: d.polygon([(px * S, py * S) for px, py in P[s]], fill=col)
def number(d, txt, right, y, w, h, t, pitch, col):          # right-aligned, as on the product
    x = right - w; dot = False
    for ch in reversed(txt):
        if ch == '.': r = t * .42; cx = x + w + (pitch - w) / 2; d.ellipse([(cx - r) * S, (y + h - 2 * r) * S, (cx + r) * S, (y + h) * S], fill=col); continue
        digit(d, ch, x, y, w, h, t, col); x -= pitch
icons = cv2.resize(flat[int(D0[1] * K):int(D0[3] * K), int(D0[0] * K):int(D0[2] * K)], (DW, DH), interpolation=cv2.INTER_CUBIC)
def display(name, weight, vals=None, status=True):
    out = Image.new('RGB', (DW, DH), (0, 0, 0)); L = lambda x, y: (x - D0[0], y - D0[1]); d = ImageDraw.Draw(out)
    def keep(x0, y0, x1, y1, lo=95, hi=150):               # copy artwork from the photo, drop the grey glare behind it
        a, b = L(x0, y0); c, e = L(x1, y1); s = np.s_[int(b * S):int(e * S), int(a * S):int(c * S)]; src = icons[s].astype(np.float32); al = crisp(src.max(2), lo, hi)[..., None]; arr = np.array(out); arr[s] = np.maximum(arr[s], (src[..., ::-1] * al).astype(np.uint8)); out.paste(Image.fromarray(arr))
    if status: keep(780, 155, 1235, 205)
    if vals:
        keep(785, 425, 1215, 500)
        for i, y in enumerate((575, 677, 779)): keep(770, y, 845, y + 84); keep(1008, y, 1084, y + 84); keep(972, y, 1000, y + 84); keep(1211, y, 1238, y + 84)
    d = ImageDraw.Draw(out)
    a, b = L(1213, 239); number(d, weight, a, b, 70, 167, 14, 104.5, (255, 255, 255))
    if vals:
        for i, (l, r) in enumerate(vals):
            yy = L(0, 576 + 101.5 * i)[1]; number(d, l, L(964, 0)[0], yy, 28, 82, 5, 41, (255, 255, 255)); number(d, r, L(1204, 0)[0], yy, 28, 82, 5, 41, (255, 255, 255))
    out.save(T + name)
# values are the demo figures shown in intelli8's own app screens (dashboard + full report)
display('display_weight.png', '72.40'); display('display_full.png', '72.40', [('18.2', '22.8'), ('80.2', '5.5'), ('60.1', '7.0')]); display('display_status.png', '    '); print('ok')
