import sys, os, time, numpy as np; import scene as S
LIQ = dict(wob=lambda x, y, z: (3 * np.sin(y * .07), 3 * np.sin(x * .08 + 1), 3.2 * np.sin(np.hypot(x - 250, y - 268) * .16)), drops=[(150, 130, 20, 9), (128, 112, 30, 5), (396, 400, 18, 12), (420, 430, 26, 6), (440, 240, 24, 7), (60, 300, 22, 8), (300, 448, 14, 7), (330, 150, 26, 6)], zmax=52)
out, pct, smp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for m in sys.argv[4:]:
    t = time.time(); logo, e = S.build(m, .5, **(LIQ if m == 'liquid' else {})); logo.matrix_world = S.pose(-20, 7); S.shoot(f'{out}/{m}.png', e, smp, pct); print(m, '%.1fs' % (time.time() - t), flush=True)
