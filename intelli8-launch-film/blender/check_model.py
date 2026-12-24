"""Model check: same two angles as the product photos."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, kit, model as M, time
from mathutils import Vector, Quaternion
out = sys.argv[1]
def go(name, eye, tgt, lens, up, roll=0):
    kit.fresh(); sc = kit.setup(900, 24, 25, world=.35); sc.render.resolution_y = 900; s = M.scale()
    if up: s['bar'].location = (0.05, 1.0, .95); s['bar'].rotation_quaternion = Quaternion((1, 0, 0), .5); M.cord((0, .98, -.05), (.05, 1.0, .87))
    k = kit.key_light((-3, 2.5, 5), (5, 5), 500); cam = kit.camera(); cam.data.lens = lens; kit.look_at(cam, eye, tgt, roll); sc.render.use_motion_blur = False; sc.render.filepath = out + name; t = time.time(); bpy.ops.render.render(write_still=True); print(name, round(time.time() - t, 1), 's')
go('/chk_front.png', (-1.9, -.1, 5.6), (0, .05, 0), 78, False); go('/chk_angle.png', (-1.75, -3.6, 4.0), (0.02, .28, .2), 62, True, 0.0)
