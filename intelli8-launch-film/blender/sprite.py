"""The figure alone on transparency at the last Blender frame, plus where it sits on screen: python sprite.py <out.png> <width> <samples>"""
import sys, json, film as F
from bpy_extras.object_utils import world_to_camera_view as wv
from mathutils import Vector
import bpy
t = 574 / 25; F.moving(t); F.static(t); sc = F.sc; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_motion_blur = False
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVE') and o.parent != F.fig['root']: o.hide_render = True
bpy.context.view_layer.update(); g = F.fig['root'].location
P = {k: [(lambda v: [v.x, 1 - v.y])(wv(sc, F.cam, Vector((x, g.y, g.z + z))))][0] for k, (x, z) in dict(feet=(0, 0), top=(0, 2.05), left=(-.5, 1.4), right=(.5, 1.4)).items()}; json.dump(P, open(sys.argv[1].replace('.png', '.json'), 'w')); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True); print(P)
