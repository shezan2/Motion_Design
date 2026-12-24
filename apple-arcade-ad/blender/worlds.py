# Five original little game worlds and the button. Every world is ~10 units wide, centred on the origin, z up.
from toy import *
CORAL, CREAM, INK = '#F7253C', '#FFF4E6', '#1B1530'
def hero(r, loc, par=None, emit=0, rot=(.5, .3, 0)):   # the coral marble: three uneven gold orbit stripes, all off-centre, so its spin reads
    g = empty(par, loc, rot); ball(mat(CORAL, .16, .8 if not emit else 0, 0, emit), r, par=g); gold = mat('#FFC94D', .25, .5 if not emit else 0, 0, emit * .8)
    for z, w in ((.22, .05), (.46, .085), (.72, .04)): torus(gold, r * math.sqrt(1 - z * z) * .985, r * w, (0, 0, r * z), g)
    return g
def button(par=None, press=0.):
    squircle(mat(CREAM, .3, .5), 5.6, 1.1, (0, 0, -.55), par, bev=.28); cyl(mat('#E9DCCB', .35), 1.95, .16, (0, 0, .06), par, bev=.07); cyl(mat(INK, .3, .5), 1.66, .2, (0, 0, .08), par, bev=.05)
    cyl(mat(CORAL, .16, .8), 1.5, .9, (0, 0, .42 - press), par, bev=.2, seg=128); ball(mat(CORAL, .16, .8), 1.32, (0, 0, .84 - press), par, sc=(1, 1, .2), seg=96)
def w_roll(par=None, herop=True):
    y, m, w, b = mat('#FFC22E'), mat('#12B5A6'), mat('#FFFFFF'), mat('#2F6BFF')
    P = [(4.4 * math.cos(a) * (1 - .035 * i), 3.1 * math.sin(a) * (1 - .035 * i), 5.3 - .36 * i) for i in range(15) for a in [2.2 + i * .62]]
    path = spline(P, 14); sweep(y, path, halfpipe(.55, .12), par)
    for i in range(6, len(path), 27):
        p = path[i]; h = p.z - .62 + 1.2
        if p.y < -1.6 and abs(p.x) < 2.2: continue
        cyl(w, .15, h, (p.x, p.y, p.z - .62 - h / 2), par, bev=.02, seg=32); cyl(m, .42, .22, (p.x, p.y, -1.1), par, bev=.08)
    squircle(m, 12, .8, (0, 0, -1.6), par, bev=.25, d=9.5)
    for x, yy, h, c in ((-.9, .2, 2.4, '#2F6BFF'), (.5, .9, 3.6, '#FF7A3D'), (.9, -.7, 1.5, '#8B5CF6')): cyl(mat(c), .62, h, (x, yy, -1.2 + h / 2), par, bev=.14); ball(w, .3, (x, yy, -1.1 + h + .15), par)
    k0 = min(range(40, 120), key=lambda i: (path[i] - Vector((-.2, -2.7, path[i].z))).length)
    for i in (k0 - 22, k0 + 9, k0 + 48): p = path[i]; T, s, u = frames(path, i); g = empty(par, p + Vector((0, 0, .1))); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = T.to_track_quat('Z', 'Y'); torus(b, .95, .1, par=g)
    for i in range(k0 + 14, k0 + 40, 6): ball(mat('#FFF1A8', .2, .6, 0, .4), .13, path[i] + Vector((0, 0, .1)), par, seg=32)
    if herop: hero(.44, path[k0] + Vector((0, 0, -.1)), par)
    return path, k0
def pod(par, col, loc, rot):   # an original hover racer: a teardrop pebble with two side skids and a bubble
    g = empty(par, loc, rot); ball(mat(col, .2, .8), .5, par=g, sc=(1.0, 1.75, .52)); ball(mat('#171331', .06, 1), .33, (0, .18, .2), g, sc=(.85, 1.2, .7))
    for s in (-1, 1): box(mat('#FFFFFF', .25, .5), (.16, 1.0, .16), (s * .62, -.2, -.1), g, bev=.07); box(mat(col, .2, .8), (.5, .2, .06), (s * .4, -.2, -.02), g, bev=.02)
    cyl(mat('#FFFFFF', .3), .2, .1, (0, -.86, 0), g, rot=(math.pi / 2, 0, 0), bev=.03); ball(mat('#8FF3FF', .3, 0, 0, 7), .15, (0, -.9, 0), g, sc=(1, .4, 1)); return g
def w_race(par=None, wide=True):
    random.seed(4); path = spline([(0, -9, 0), (.2, -4, 0), (-.6, 0, .15), (1.4, 5, .8), (5.0, 9.5, 1.4), (3.0, 16, 1.1), (-3.5, 22, .5), (-1, 30, .2)] if wide else [(-2.6, -5, 0), (-2.2, -2, 0), (.6, 0, .5), (2.4, 2, .5), (2.2, 5, 0)], 24)
    sweep(mat('#3A2C73', .4), path, [(-1.75, -.1), (1.75, -.1), (1.75, -.35), (-1.75, -.35)], par)
    for s in (-1, 1): sweep(mat('#FFB13D', .3), path, [(s * 1.75 + a, b) for a, b in ((-.14, -.36), (.14, -.36), (.14, .08), (.07, .14), (-.07, .14), (-.14, .08))], par)
    for i in range(6, len(path) - 6, 8): T, s, u = frames(path, i); o = box(mat('#FF8FB1', .3), (.14, .8, .03), path[i] + u * -.09, par, bev=.01); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = T.to_track_quat('Y', 'Z')
    cols = ['#FF7B54', '#F25C78', '#C84B8E']
    for k in range(46 if wide else 7):
        yy = random.uniform(-3, 34) if wide else random.uniform(-4, 4); sx = random.choice((-1, 1)); near = min(path, key=lambda p: abs(p.y - yy)); x = near.x + sx * (random.uniform(3.4, 13) if wide else random.uniform(2.6, 3.6)); h = random.uniform(.8, 3.4) * (1 if wide else .7); r = random.uniform(.7, 1.7) * (1 if wide else .6); z = -.9
        if min((Vector((x, yy)) - p.xy).length for p in path) < r + 2.1: continue
        for j in range(3): hh = h * (.5, .3, .2)[j]; cyl(mat(cols[(k + j) % 3], .55, .1), r * (1 - .17 * j), hh, (x, yy, z + hh / 2), par, bev=.1); z += hh
    if wide: box(mat('#7A3E8E', .6, .1), (80, 80, .3), (0, 25, -1.05), par, bev=0)
    else: squircle(mat('#7A3E8E', .5), 12, .8, (0, 0, -1.3), par, bev=.25, d=10)
    return path
def pim(par, loc, rot=0, s=1):   # Pim, an original character: a seed-shaped wanderer in a leaf cape with one lantern
    g = empty(par, loc, (0, 0, rot), s); ball(mat('#F4E9D8', .5), .5, (0, 0, .62), g, sc=(1, .92, 1.15)); cyl(mat('#1FA37A', .5), .74, .8, (0, .03, .52), g, r2=.36, bev=.07); ball(mat('#F4E9D8', .5), .44, (0, 0, 1.24), g, sc=(1.12, .98, .92))
    for x in (-.16, .16): ball(mat(INK, .1, 1), .062, (x, -.41, 1.24), g, sc=(1, .6, 1.35), seg=32)
    ball(mat('#FF9DAE', .6), .06, (-.29, -.36, 1.12), g, sc=(1.2, .4, .7), seg=24); ball(mat('#FF9DAE', .6), .06, (.29, -.36, 1.12), g, sc=(1.2, .4, .7), seg=24)
    for a, k in ((-1.0, .8), (-.15, 1), (.8, .85)): ball(mat('#35C48F', .45), .3 * k, (a * .3, .02, 1.72 - abs(a) * .06), g, sc=(.42, .16, 1), rot=(0, a, 0))
    for x in (-.2, .2): ball(mat('#5B3A2E', .5), .15, (x, -.08, .08), g, sc=(1, 1.4, .7), seg=32)
    cyl(mat('#5B3A2E', .5), .035, 1.0, (.62, -.28, .95), g, rot=(.15, .45, 0), bev=.01, seg=20); return g
def w_wander(par=None, wide=True):
    random.seed(11); n = 60 if wide else 13
    if wide: box(mat('#123A5C', .7, 0), (70, 70, .4), (0, 20, -.2), par, bev=0)
    else: squircle(mat('#123A5C', .6), 11, .8, (0, 0, -.4), par, bev=.25, d=10)
    for k in range(n):
        x, yy = (random.uniform(-14, 14), random.uniform(-2.5, 26)) if wide else (random.uniform(-4.2, 4.2), random.uniform(-3.4, 3.8))
        if abs(x + .3 * math.sin(yy)) < 1.9 + (yy > 5) * .1 or (yy < 1 and abs(x) < 3.4): continue
        h = random.uniform(3.2, 8) * (1 if wide else .55); cyl(mat('#1D2F5E', .7, 0), .3 * (1 if wide else .6), h, (x, yy, h / 2), par, r2=.12, bev=.02, seg=24)
        for j in range(3): c = random.choice(('#1E7F7A', '#17607A', '#2A9B86')); ball(mat(c, .75, 0), random.uniform(.8, 1.35) * (1 if wide else .55), (x + random.uniform(-.6, .6), yy + random.uniform(-.5, .5), h + (j - 1) * .7), par, sc=(1, 1, .72), seg=32)
    for k in range(30 if wide else 8):
        s = random.choice((-1, 1)); x = s * random.uniform(1.6, 4.2); yy = random.uniform(-2, 9 if wide else 3); h = random.uniform(.25, .75); c = random.choice(('#FF6FA8', '#8B7BFF', '#46D6E8'))
        cyl(mat('#E8F3FF', .5), .07, h, (x, yy, h / 2), par, bev=.01, seg=16); ball(mat(c, .4, .2, 0, 1.1), .26, (x, yy, h), par, sc=(1, 1, .55), seg=32)
    for k in range(34 if wide else 8): ball(mat('#FFE9A0', .5, 0, 0, 9), .03, (random.uniform(-5, 5), random.uniform(-2, 8 if wide else 3), random.uniform(.5, 4)), par, seg=12)
    pim(par, (0, 0, 0), .35); lp = (1.02, -.52, .98); hero(.24, lp, par, emit=1.6); point((1.02, -.72, 1.0), 95 if wide else 60, '#FF8A5C', .25, par)
def house(par, loc, c, r=0):
    g = empty(par, loc, (0, 0, r)); box(mat('#FFF7EC', .5), (.62, .56, .55), (0, 0, .27), g, bev=.04); cyl(mat(c, .4), .6, .42, (0, 0, .75), g, rot=(0, 0, math.pi / 4), r2=.04, bev=.03, seg=4); box(mat('#6B4BD8', .4), (.16, .04, .28), (0, -.29, .15), g, bev=.02)
def tree(par, loc, s=1): cyl(mat('#8A5A44', .6), .07 * s, .4 * s, (loc[0], loc[1], loc[2] + .2 * s), par, bev=.01, seg=16); ball(mat('#28B463', .55), .3 * s, (loc[0], loc[1], loc[2] + .6 * s), par, sc=(1, 1, 1.15), seg=32)
def w_build(par=None, fly=True):
    random.seed(3); T = 1.5; grid = ['GWGHG', 'HWWGG', 'GGOWW', 'GHGGW', 'GGHGG']; lift = {(0, 4): 1.6, (1, 4): .8, (4, 0): 1.1, (3, 3): .35} if fly else {}
    squircle(mat('#FFFFFF', .3, .5), 8.7, .5, (0, 0, -.45), par, bev=.2, e=7)
    for r, row in enumerate(grid):
        for c, k in enumerate(row):
            z = lift.get((r, c), 0); g = empty(par, ((c - 2) * T, (2 - r) * T, z), (z * .33, -z * .25, z * .2)); col = {'G': ('#7BDB6A', '#64CC62')[(r + c) % 2], 'H': '#FFD15C', 'W': '#35B7F1', 'O': '#FFF4E6'}[k]
            squircle(mat(col, .4 if k != 'W' else .1, .3 if k != 'W' else 1), 1.42, .36 if k != 'W' else .26, (0, 0, 0 if k != 'W' else -.05), g, e=8, bev=.08)
            if k == 'H': house(g, (0, 0, .18), random.choice(('#FF5D73', '#FF8A3D', '#8B5CF6')), random.uniform(-.3, .3))
            if k == 'G' and random.random() < .75:
                for _ in range(random.choice((1, 2, 3))): tree(g, (random.uniform(-.42, .42), random.uniform(-.42, .42), .16), random.uniform(.7, 1.15))
            if k == 'O': torus(mat(INK, .3), .5, .07, (0, 0, .18), g)
            if k == 'W' and (r, c) == (1, 1): box(mat('#FFFFFF', .4), (.28, .62, .14), (0, 0, .13), g, rot=(0, 0, .5), bev=.06); cyl(mat(CORAL, .4), .24, .5, (0, 0, .5), g, r2=.02, bev=.01, seg=4)
    hero(.46, (0, 0, 1.75 if fly else .5), par)
