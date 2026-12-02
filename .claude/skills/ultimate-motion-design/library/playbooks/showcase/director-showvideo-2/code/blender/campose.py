# [Bibliothek] Kopie aus Director Showvideo 2. Aufruf: HOOKCAM_OUT=html/hookcam.json blender -b hook.blend --python campose.py
# Exportiert die Kamera RELATIV zum Bildschirm-Objekt 'LaptopScreen' (Einheit = Bildschirmbreite) pro Frame -> Folge-Engine startet deckungsgleich.
# Kamera der Hook relativ zum MacBook-Bildschirm exportieren (für den nahtlosen Übergang in Szene 2)
import bpy, json, os
from mathutils import Vector
sc = bpy.context.scene; scr = bpy.data.objects['LaptopScreen']; cam = bpy.data.objects['Camera']
out = []
F0, F1 = [int(x) for x in os.environ.get('HOOKCAM_FRAMES', '130-174').split('-')]
for f in range(F0, F1 + 1):
    sc.frame_set(f); M = scr.matrix_world; C = M.translation.copy()
    ux = (M.to_3x3() @ Vector((1, 0, 0))).normalized(); vy = (M.to_3x3() @ Vector((0, 0, 1))).normalized(); n = -(M.to_3x3() @ Vector((0, 1, 0))).normalized()
    W = scr.dimensions.x
    cm = cam.matrix_world; p = cm.translation - C
    fwd = (cm.to_3x3() @ Vector((0, 0, -1))).normalized(); up = (cm.to_3x3() @ Vector((0, 1, 0))).normalized()
    loc = lambda v: [v.dot(ux), v.dot(vy), v.dot(n)]
    out.append({'f': f, 't': (f - 1) / 30, 'p': [x / W for x in loc(p)], 'fwd': loc(fwd), 'up': loc(up), 'lens': cam.data.lens})
OUT = os.environ.get('HOOKCAM_OUT', os.path.join(os.path.dirname(bpy.data.filepath), 'hookcam.json'))
json.dump(out, open(OUT, 'w'))
print('CAMPOSE', out[-1])
