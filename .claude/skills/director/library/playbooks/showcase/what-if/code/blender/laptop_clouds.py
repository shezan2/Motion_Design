# BIBLIOTHEK (what-if): MacBook steigt in den Wolken auf, 2 Pässe für uv_screen_insert.py (MODE=beauty | MODE=uv).
# Kopie aus Projekt What If/blender. BRAUCHT: Blender 5.2 (im Projekt 5.2.3), build_scene.py daneben (nur der MacBook-Teil wird ausgeführt).
"""What If B, Block 'I dropped it into Claude Code' (Nutzer 26.11.): Nutzer-MacBook (gleiches Modell/Material wie Szene 1) steigt in den Wolken auf.
Render RGBA (Hintergrund transparent, Wolkenbild kommt im Compositing). MODE=beauty: Bildschirm schwarzes Glas; MODE=uv: alles Holdout, Bildschirm = UV als Emission (EXR)
-> Bildschirm-Inhalt wird pro Bild in Python eingesetzt (Claude Code, gezogene Datei, Chip)."""
import bpy, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "build_scene.py")).read()
src = src[:src.index("# ---- Schreibtisch (Nutzer-Desk-Modell)")]
os.environ.setdefault("SCREEN_EM", "0"); os.environ.pop("ANIM", None); os.environ.pop("SCREEN_SEQ", None)
exec(compile(src, os.path.join(HERE, "build_scene.py"), "exec"), {"__file__": os.path.join(HERE, "build_scene.py"), "__name__": "x"})
sc = bpy.context.scene; mac = bpy.data.objects["MAC"]; MODE = os.environ.get("MODE", "beauty")
FPS = 30; F0 = int(os.environ.get("F0", "222")); sc.render.fps = FPS
# Laptop steigt auf: Hub von unten, leichte Drehung setzt sich (Nutzer-Regel: Objekt-Landung = gedämpfte Feder, kleiner Überschwinger)
T_UP, D_UP = float(os.environ.get("T_UP", "7.42")), 0.62
def spring(u, z=.78, w=11.):
    if u <= 0: return 0.
    wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * u) * (math.cos(wd * u) + z * w / wd * math.sin(wd * u))
mac.rotation_mode = "XYZ"
for f in range(F0, int(os.environ.get("F1", "300")) + 1):
    t = f / FPS; k = spring(t - T_UP)
    mac.location = Vector((0, 0, -0.42 * (1 - k))); mac.rotation_euler = (math.radians(-9 * (1 - k)), 0, math.radians(14 * (1 - k) + 0))
    mac.keyframe_insert("location", frame=f); mac.keyframe_insert("rotation_euler", frame=f)
sc.frame_start, sc.frame_end = F0, int(os.environ.get("F1", "300"))
# Kamera: frontal, leicht von oben (wie a 3D-world creator)
bpy.context.view_layer.update()
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
c = Vector((0, 0.02, 0.105)); cam.location = c + Vector((0, -1.22, 0.24))
cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
# Licht: Sonne tief hinten (Gegenlicht vom Horizont), warmes Key vorne-oben, kühle Himmelsfüllung
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs[0].default_value = (0.62, 0.55, 0.72, 1); bgn.inputs[1].default_value = float(os.environ.get("WORLD", "0.10"))
def area(name, loc, en, col, size):
    l = bpy.data.lights.new(name, "AREA"); l.energy = en; l.color = col; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (c - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
area("Key", (0.95, -0.25, 0.55), float(os.environ.get("KEY", "25")), (1, 0.93, 0.85), 0.3)
area("Rim", (0.0, 0.9, 0.35), float(os.environ.get("RIM", "60")), (1, 0.72, 0.5), 1.0)
area("Fill", (-0.9, -0.2, 0.3), 10, (0.75, 0.75, 1), 0.4)
sc.render.film_transparent = True
sc.render.engine = "CYCLES"; sc.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences; prefs.compute_device_type = "METAL"; prefs.get_devices()
    for d in prefs.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception as e: print("GPU?", e)
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
OUT = os.path.join(HERE, "out_lap" if MODE == "beauty" else "out_lapuv")
if MODE == "uv":
    sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 8; sc.cycles.pixel_filter_type = "BOX"; sc.cycles.filter_width = 1.0
    for m in bpy.data.materials:
        if not m.node_tree: continue
        nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        o_ = nt.nodes.new("ShaderNodeOutputMaterial")
        if m.name == "Material.008":
            uvn = nt.nodes.new("ShaderNodeUVMap"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); cmb = nt.nodes.new("ShaderNodeCombineXYZ"); em = nt.nodes.new("ShaderNodeEmission")
            nt.links.new(uvn.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs[0], cmb.inputs[0]); nt.links.new(sep.outputs[1], cmb.inputs[1])
            cmb.inputs[2].default_value = 1.0; nt.links.new(cmb.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o_.inputs[0])
        elif m.name == "Material.005":                                  # Glasabdeckung vor dem Display: durchsichtig
            h = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(h.outputs[0], o_.inputs[0])
        else:
            h = nt.nodes.new("ShaderNodeHoldout"); nt.links.new(h.outputs[0], o_.inputs[0])
    w.node_tree.nodes.clear() if False else None; bgn.inputs[1].default_value = 0
    sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"
    sc.render.filepath = OUT + "/u_"
else:
    sc.cycles.samples = int(os.environ.get("SAMPLES", "48")); sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = OUT + "/l_"
if os.environ.get("STILL"):
    sc.frame_set(int(os.environ["STILL"])); sc.render.filepath += "%04d" % int(os.environ["STILL"]); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
