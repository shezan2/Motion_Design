"""Ozen Flow storyboard shots. python shots.py <out> <width> <samples> <shot> [<shot> ...]"""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from ozkit import *
OUT, W, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); H = W * 9 // 16; YP = (math.pi / 2, 0, 0); tx = lambda n: f'{TEX}/{n}.png'
def s1():   # wall of frozen grey posts
    fresh(W, H, SPP, env='dim', env_strength=.35, rot=YP); edge = mat('edge', hx('#b9b9b5'), .6); M = [texmat(f'p{i}', tx(f'post{i}'), .7) for i in range(5)]; hero = texmat('hero', tx('hero'), .7); root = empty(); root.rotation_euler = (-.10, -.20, .06)
    for c in range(-4, 5):
        for r in range(-2, 3):
            h = c == 0 and r == 0; card(2.0, 2.5, .13, .07, hero if h else M[(c * 3 + r * 2) % 5], edge, root, (c * 2.3, r * 2.8 + (.7 if c % 2 else 0), .55 if h else 0))
    star(.42, .22, mat('stone', hx('#a3a39f'), .7), root).location = (0, .56, .62); key((-5, 7, 8), (4, 4), 1150); camera((-.12, 0, 13), (-.12, -.02, 0), lens=72, fstop=.5, focus=12.4)
def s2():   # the star wakes up as chrome and pushes off its card
    fresh(W, H, SPP, rot=(0, 0, 0)); root = empty(); root.rotation_euler = (.12, .5, -.05); star(1.0, m=chrome(), parent=root); key((-4, 5, 6), power=300); camera((0, -.35, 12), (0, -.35, 0), lens=85)
def s3():   # motion graphics: the star draws a satin ribbon of brand colour
    fresh(W, H, SPP, env_strength=.8, rot=YP); A = (1.15, 1.5, 3.0, 2.2)
    P = lambda t: (-6.6 + 7.3 * t - 5 * max(0, .30 - t) + .9 * math.sin(2 * math.pi * t * 1.6 + .4) * (1 - t), A[0] * math.sin(2 * math.pi * (t * A[1] + .30)) * (1 - .25 * t) + .1 * t, 1.3 * math.cos(2 * math.pi * t * 1.1) * (1 - t))
    ribbon(P, lambda t: .10 + A[3] * (1 - t) ** .55, lambda t: 1.25 + A[2] * t, heatmat()); st = star(.92, m=chrome()); e = P(1.0); st.location = (e[0] + .3, e[1], e[2] + .4); st.rotation_euler = (.15, .5, -.35); key((-5, 7, 7), (4, 4), 750); camera((0, .55, 15), (0, .55, 0), lens=62, fstop=.9, focus=14.6)
def s4():   # product video: an app opens up into floating layers
    fresh(W, H, SPP, env_strength=.40, rot=YP); root = empty(); root.rotation_euler = (-.22, -.50, .10); metal = mat('metal', (.35, .35, .37), .25, 1.); wh = mat('wh', hx('#cfccc4'), .4); card(3.2, 5.6, .42, .20, texmat('scr', tx('screen'), .3), metal, root, (0, 0, 0))
    for n, w, h, x, y, z in (('chart', 2.75, 1.65, 0, .85, .75), ('curve', 1.30, 1.04, -.74, -.65, 1.45), ('toggle', 1.30, 1.04, .74, -.65, 1.10), ('button', 2.75, .66, 0, -1.75, 1.8)): card(w, h, .2, .06, texmat(n, tx(n), .5), wh, root, (x, y, z))
    key((-5, 8, 9), (4, 4), 620); camera((-.25, .55, 27), (-.25, .55, .5), lens=78)
def s5():   # brand assets: the star presses chrome type out of flat type
    fresh(W, H, SPP, env_strength=.75, rot=(1.2, .3, 0)); g = empty(); f = bpy.data.fonts.load(f'{BR}/Geist-Medium.ttf'); ch = chrome()
    def ty(s, x, sz, m, rot, z=0, ex=.16, bev=.045): c = bpy.data.curves.new(s, 'FONT'); c.body = s; c.font = f; c.size = sz; c.extrude = ex; c.bevel_depth = bev; c.bevel_resolution = 6; c.resolution_u = 24; c.align_x = 'CENTER'; o = link(bpy.data.objects.new(s, c), g); o.location = (x, -1.05, z); o.rotation_euler = rot; c.materials.append(m); return o
    ty('A', -2.45, 3.0, mat('flat', hx('#2748C0'), .4), (.0, .42, 0)); ty('a', 2.45, 3.0, mat('ink', hx('#141414'), .3, coat=.5), (0, -.42, 0)); s = star(.86, m=ch, parent=g); s.location = (0, -.05, .8); s.rotation_euler = (.15, -.35, .1); key((-5, 7, 8), (3, 3), 700); camera((0, .55, 18), (0, .55, 0), lens=72)
def s6():   # every feed: one film, three crops
    fresh(W, H, SPP, env_strength=.35, rot=(1.2, .3, 0)); edge = mat('edge', (.02, .02, .022), .35); ch = mat('chrome', (1, 1, 1), .045, 1.)
    for n, w, h, x, y, z, ry, s in (('ad169', 4.2, 2.36, -3.3, 0, -.5, .26, .46), ('ad916', 2.3, 4.09, 0, 0, .5, 0, .60), ('ad11', 2.9, 2.9, 2.85, 0, -.3, -.26, .46)): g = card(w, h, .18, .1, texmat(n, tx(n), .6, emit=.62), edge, None, (x, y, z), (0, ry, 0)); g.children[0].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .15; a = star(s, m=ch, parent=g); a.location = (0, 0, .42); a.rotation_euler = (.1, ry * 1.2 + .3, .0)
    key((-4, 7, 8), (4, 4), 260); camera((-.15, .42, 24.5), (-.15, .42, 0), lens=78)
def s7():   # calm: the star alone, small, over the full gradient
    fresh(W, H, SPP, rot=(0, 0, 0)); root = empty(); root.rotation_euler = (.1, -.35, .1); star(.55, m=chrome(), parent=root); key((-4, 5, 6), power=300); camera((0, -.62, 14), (0, -.62, 0), lens=78)
def s8():   # arcs sweep in and lock around the star, dashes land: the real mark
    fresh(W, H, SPP, rot=(1.2, .3, 0)); root = empty(); root.rotation_euler = (.06, -.22, 0); c = chrome(); pillow('mark', .84, c, root); key((-4, 5, 6), power=200); camera((0, 0, 17), lens=85)
def s9():   # end card
    fresh(W, H, SPP, rot=(1.2, .3, 0)); pillow('wordmark', .34, chrome()).location = (-.98, 0, 0); key((-4, 5, 6), power=200); camera((0, -.42, 17), (0, -.42, 0), lens=85)
for n in sys.argv[4:]:
    globals()['s' + n](); t = time.time(); shoot(f'{OUT}/{n}.png'); print('TIME', n, round(time.time() - t, 1), flush=True)
