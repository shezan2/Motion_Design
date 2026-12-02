# [Bibliothek] Kopie aus Director Showvideo 2 (unverändert). vp = Workbench-'Solid'-Render für den nachgebauten Blender-Viewport.
# blender -b hook.blend --python render.py -- vp | stills 1,60,110,150 | anim [start end]
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; sc = bpy.context.scene; HERE = os.path.dirname(bpy.data.filepath)
def bake():
    with bpy.context.temp_override(scene=sc):
        bpy.ops.ptcache.free_bake_all(); bpy.ops.ptcache.bake_all(bake=True)
if mode == 'vp':
    # Workbench = Solid-Ansicht wie im echten Blender-Viewport, aus der kreisenden Viewport-Kamera
    sc.camera = bpy.data.objects['VPCam']; sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.8, 0.8, 0.8); sh.show_cavity = True; sh.cavity_type = 'BOTH'
    sh.show_object_outline = True; sh.show_shadows = False; sh.background_type = 'VIEWPORT' if hasattr(sh, 'background_type') else None
    sc.render.resolution_x = 1270; sc.render.resolution_y = 714; sc.render.use_motion_blur = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    for o in bpy.data.objects:
        if o.name.startswith(('WallSide',)): o.hide_render = True
    sc.world.use_nodes = False; sc.world.color = (0.235, 0.235, 0.235)
    sc.render.filepath = os.path.join(HERE, 'ui', 'vp', 'f_######'); bake(); bpy.ops.render.render(animation=True)
elif mode == 'stills':
    bake(); out = os.path.join(HERE, 'stills'); os.makedirs(out, exist_ok=True)
    for f in [int(x) for x in a[1].split(',')]:
        sc.frame_set(f); sc.render.filepath = os.path.join(out, 's_%03d.png' % f); bpy.ops.render.render(write_still=True)
elif mode == 'anim':
    bake()
    if len(a) > 2: sc.frame_start, sc.frame_end = int(a[1]), int(a[2])
    bpy.ops.render.render(animation=True)
