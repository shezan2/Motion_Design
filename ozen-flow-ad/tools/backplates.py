"""Composite each Blender render over its brand backdrop. python backplates.py <raw dir> <out dir>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from grad import *; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
BG = {1: lambda w, h: solid(w, h, '#2b2b2a'), 2: lambda w, h: solid(w, h, '#0c0c0d'), 3: lambda w, h: solid(w, h, '#EFEEEA'), 4: lambda w, h: heat(w, h, .40, -.40, .06, .1), 5: lambda w, h: solid(w, h, '#EFEEEA'), 6: lambda w, h: solid(w, h, '#0c0c0d'), 7: lambda w, h: heat(w, h, .18, -.22, .06, .2, spread=.9), 8: lambda w, h: heat(w, h, .42, -.45, .05, .1), 9: lambda w, h: heat(w, h, .20, .28, .10, 0)}
def comp(n):
    p = f'{sys.argv[1]}/{n}.png'
    if not os.path.exists(p): return
    f = np.array(Image.open(p).convert('RGBA')) / 255.; h, w = f.shape[:2]; a = f[..., 3:]; Image.fromarray((np.clip(f[..., :3] * a + BG[n](w, h) * (1 - a), 0, 1) * 255).astype('uint8')).save(f'{sys.argv[2]}/{n}.jpg', quality=93)
with ThreadPoolExecutor(3) as x: list(x.map(comp, BG))
