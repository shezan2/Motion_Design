# Storyboard style frames: python styleframes.py <out> <width> <samples> [shot numbers]
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worlds import *
out, W, SP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); only = [int(x) for x in sys.argv[4:]] or range(1, 8); H = W * 9 // 16
def f1():
    reset(W, H, SP, '#FFE3D3', '#FFB9A8', .75, '#FFF3EC'); button(); light((-5, -4, 8), size=4, power=900); light((6, 3, 4), size=5, power=200, col='#FFB0C8'); box(mat('#FFC9B8', .6, 0), (200, 200, .1), (0, 0, -1.16), bev=0); cam((0, -11.4, 7.6), (0, .3, .75), 60, 2.8, (0, -1, .6))
def f2():
    reset(W, H, SP, '#8DE8DC', '#C9F7E9', .75, '#EFFFFB'); p, k0 = w_roll(); light((-7, -7, 12), size=6, power=2600); light((8, 0, 5), size=6, power=350, col='#FFE1A8'); cam((.6, -17.5, 8.2), (.1, 0, 2.55), 46, 4, p[k0])
def f3():
    reset(W, H, SP, '#4B2A8C', '#FF9A6B', .55, '#E9B8FF', fog=('#FF8E77', 14, 48, .8)); p = w_race()
    def at(i, dx, z=.25): T, s, u = frames(p, i); return p[i] + s * dx + Vector((0, 0, z)), math.atan2(-T.x, T.y)
    for c, i, dx in (('#19D3C5', 50, -.75), ('#FFD23F', 64, .7), ('#FFFFFF', 82, -.3)): l, a = at(i, dx); pod(None, c, l, (.03, .08 * dx, a))
    hero(5.4, (-.2, 44, 2.6), emit=.75, rot=(1.0, .45, 0)); light((-8, 6, 12), (0, 6, 0), 5, 2600, '#FFC59A'); light((5, -8, 6), (0, 0, 0), 5, 500, '#C9A8FF'); cam((.3, -8.6, 3.3), (0, 4, 2.55), 34, 5, (-.7, 0, .3))
def f4():
    reset(W, H, SP, '#1E4C86', '#4C9CB8', .26, '#6FA6FF', fog=('#3B86AE', 7, 34, .9)); w_wander(); light((-7, 9, 12), (0, 2, 0), 6, 900, '#A9D4FF'); light((-3, -8, 4), (0, 0, 1), 3, 90, '#BFD8FF'); cam((.9, -7.6, 1.75), (.25, 0, 1.6), 46, 2.4, (.4, -.4, 1))
def f5():
    reset(W, H, SP, '#FFC4DD', '#FFE6EF', .75, '#FFF6FA'); w_build(); light((-7, -5, 11), size=5, power=2000); light((7, 3, 5), size=6, power=250, col='#FFD0E8'); cam((8.2, -11.6, 9.6), (.1, 0, 1.0), 48, 5, (0, -1, .8))
def f6():
    reset(W, H, SP, '#2B1C5E', '#6A3BC0', .6, '#E6DBFF'); s = .36
    for i, fn in enumerate((w_roll, lambda g: w_race(g, False), lambda g: w_wander(g, False), lambda g: w_build(g, False))):
        a = math.radians((212, 328, 32, 148)[i]); fn(empty(None, (4.7 * math.cos(a), 5.2 * math.sin(a), (0, 0, .3, .3)[i]), (0, 0, (.25, -.25, -.3, .3)[i]), s))
    button(empty(None, (0, -.3, .1), s=.5)); light((-7, -7, 11), size=6, power=2300); light((8, 4, 6), size=6, power=600, col='#FF9EC4'); cam((0, -19, 15.5), (0, 1.15, .7), 47, 8, (0, -1.5, .3))
def f7():
    reset(W, H, SP, '#FFE3D3', '#FFB9A8', .75, '#FFF3EC'); button(); light((-5, -4, 8), size=4, power=900); light((6, 3, 4), size=5, power=200, col='#FFB0C8'); box(mat('#FFC9B8', .6, 0), (200, 200, .1), (0, 0, -1.16), bev=0); cam((0, -7, 25), (0, -2.6, 0), 50)
for i in only:
    globals()[f'f{i}'](); sc = bpy.context.scene; sc.render.filepath = f'{out}/{i}.png'; t = time.time(); sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4)); bpy.ops.render.render(write_still=True); print('SHOT', i, round(time.time() - t, 1), 's', flush=True)
