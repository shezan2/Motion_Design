"""Trace the supplied logo PNGs to bezier outlines (JSON for Blender, SVG for the browser)."""
import json, os, numpy as np, cv2, potrace
from PIL import Image
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand')
def trace(src, out, blur=0.9, k=6, pad=40):
    a = Image.open(f'{B}/{src}').convert('RGBA').getchannel('A'); W0, H0 = a.size
    b = np.pad(np.array(a.resize((W0 * k, H0 * k), Image.LANCZOS)), pad); b = cv2.GaussianBlur(b, (0, 0), k * blur) > 127
    paths = potrace.Bitmap(Image.fromarray(np.where(b, 0, 255).astype(np.uint8))).trace(turdsize=200, alphamax=1.15, opttolerance=1.2)
    f = lambda p: [round((p.x - pad) / k, 3), round((p.y - pad) / k, 3)]; res = []; d = ''
    for c in paths:
        segs = []; p0 = f(c.start_point); d += f'M{p0[0]} {p0[1]}'
        for g in c.segments:
            e = f(g.end_point)
            if g.is_corner: q = f(g.c); segs += [['L', q], ['L', e]]; d += f'L{q[0]} {q[1]}L{e[0]} {e[1]}'
            else: q, r = f(g.c1), f(g.c2); segs.append(['C', q, r, e]); d += f'C{q[0]} {q[1]} {r[0]} {r[1]} {e[0]} {e[1]}'
        d += 'Z'; res.append({'start': p0, 'segs': segs})
    json.dump({'w': W0, 'h': H0, 'paths': res}, open(f'{B}/{out}.json', 'w'))
    open(f'{B}/{out}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W0} {H0}"><path fill="currentColor" fill-rule="evenodd" d="{d}"/></svg>')
    print(out, len(paths), 'paths', sum(len(p['segs']) for p in res), 'segments')
trace('ozen-mark.png', 'mark'); trace('ozen-title-logo.png', 'wordmark', 1.5)
