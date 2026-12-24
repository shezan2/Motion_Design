"""Gradient screens for shot 6, one per ad crop."""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from grad import *; from PIL import Image
for n, w, h, k in (('ad916', 900, 1600, dict(base=.52, slope=-.35, amp=.06)), ('ad11', 1100, 1100, dict(base=.45, slope=.3, amp=.08, phase=.3)), ('ad169', 1600, 900, dict(base=.42, slope=-.5, amp=.07, phase=.1))): Image.fromarray((heat(w, h, **k) * 255).astype('uint8')).save(f'{H}/../blender/tex/{n}.png')
