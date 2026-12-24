"""Storyboard frames 1-5. python storyboard_stills.py <out dir> <which,...> [width] [samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, kit, math, model as M
from mathutils import Vector, Quaternion
out = sys.argv[1]; which = sys.argv[2].split(','); W = int(sys.argv[3]) if len(sys.argv) > 3 else 1280; SP = int(sys.argv[4]) if len(sys.argv) > 4 else 40
def begin(lens, eye, tgt, fstop=None, roll=0, world=.004):
    kit.fresh(); sc = kit.setup(W, SP, 25, world); sc.render.film_transparent = False; sc.render.use_motion_blur = False; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (world * .7, world * 1.1, world, 1)
    c = kit.camera(); c.data.lens = lens; kit.look_at(c, eye, tgt, roll)
    if fstop: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.dof.focus_distance = (Vector(tgt) - Vector(eye)).length
    return sc, c
def light(loc, size, power, target=(0, 0, 0), col=(1, 1, 1), hide=False): l = kit.key_light(loc, size, power, target); l.data.color = col; l.visible_glossy = not hide; return l   # hide = lights the room but never shows in the glass
def save(n): bpy.context.scene.render.filepath = f'{out}/b{n}.png'; bpy.ops.render.render(write_still=True); print('FRAME', n, flush=True)
def on_pads(s, k, idx=range(8), col=(.45, .95, 1.0)):
    for i in idx: M.emit(s['mats'][i], col, k)
def ambience():                                          # one soft key from behind, brand green everywhere else
    M.stage((.012, .030, .025), .6); light((0, 5, 6), (9, 5), 330, (0, 2.2, 0), (.35, .85, .68), True); light((-3.2, 4.2, 3.4), (3.2, .9), 150, (0, .1, 0)); light((4.5, -2.5, 2.8), (1.2, 3.5), 45, col=(.7, 1, .93))
if '1' in which:      # macro along the glass: only the number
    dx, dy = M.F(1008, 322); begin(85, (dx - .22, dy - 1.30, .66), (dx, dy - .055, 0), 1.3)
    s = M.scale('display_weight.png', 2.2); light((-.4, 5.2, 3.1), (5.5, .5), 15, (0, .8, 0), (.75, 1, .92)); light((0, 3, 3), (6, 3), 60, (0, 1, 0), (.35, .85, .68), True); save(1)
if '2' in which:      # the number stays, two colours weave behind it
    begin(60, (0, -.35, 4.2), (0, 0, 0), 2.6, world=.02)
    P = [(-3.4, -.30, -.6), (-2.3, .30, -.25), (-1.35, .42, -.1), (-.45, .10, -.35), (.45, -.32, -.15), (1.35, -.12, -.3), (2.3, .36, -.1), (3.4, .1, -.5)]
    M.ribbon(M.smooth_path(P, 700, False), .50, 1.35, False, mats=M.ribbon_mats(.10), thick=.5, phase=.5); light((-3, 3, 4), (3, 3), 300); light((4, -2, 2), (2, 2), 60, col=(.6, .95, 1)); save(2)
if '3' in which:      # hero: the ribbon sweeps round the scale and tapers into the printed 8
    begin(58, (-1.35, -4.55, 3.0), (.02, .16, .10), 5, world=.0); s = M.scale('display_weight.png', 2.2); ambience(); lx, ly = M.F(1113, 1735)
    tail = [(-4.6, 1.2, 1.5), (-2.9, 1.9, 1.25), (-1.2, 1.95, .92), (.55, 1.95, .66), (1.62, 1.25, .48), (1.72, .15, .34), (1.18, -.62, .22), (.55, -.82, .11), (lx + .06, ly + .02, .03)]
    M.ribbon(M.smooth_path(tail, 700, False), .24, 2.35, False, taper=lambda u: 1 - .86 * u ** 1.3, mats=M.ribbon_mats(.20)); save(3)
if '4' in which:      # bar lifted and rolled to show the long finger contacts, eight contacts lit
    begin(50, (-1.55, -5.2, 3.0), (0, .22, .42), 5, world=0); s = M.scale('display_weight.png', 2.0); ambience(); s['bar'].location = (0, .80, 1.10); s['bar'].rotation_quaternion = Quaternion((1, 0, 0), math.radians(-172)); M.cord((0, .99, -.05), (0, .82, 1.02)); on_pads(s, .20, col=(0, .62, .78)); save(4)
if '5' in which:      # current climbs from the contacts, five segments fill. Seen from behind the body, so its left is our left, as in the app
    begin(46, (-.95, -6.3, 1.95), (0, .1, .84), 5, world=0); s = M.scale('display_weight.png', 1.6); ambience(); s['bar'].location = (0, .40, .87); s['bar'].rotation_quaternion = Quaternion((1, 0, 0), .75); on_pads(s, .26, col=(0, .62, .78)); M.cord((0, .99, -.05), (0, .42, .79)); light((0, -2.5, 3.2), (3, .5), 40, (0, .4, .87))
    f = M.figure(glow=.75, height=2.05); f['root'].location = (0, -.05, .03); save(5)
if 'bar' in which:    # check shot against the customer's photo of the underside
    begin(70, (0, -1.0, -3.2), (0, 1.0, -.06), world=.35); M.scale('display_weight.png', 1.0); light((2, 3, -4), (4, 4), 200, (0, 1, 0)); save('ar_check')
