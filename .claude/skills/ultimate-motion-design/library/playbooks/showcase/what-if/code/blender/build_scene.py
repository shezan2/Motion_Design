# BIBLIOTHEK (what-if): Szene der MacBook-Fahrt (Kopie aus Projekt What If/blender, nur MODELS-Pfad per Umgebung).
# BRAUCHT: Blender 5.2 (im Projekt 5.2.3), Nutzer-MacBook-Pro-/Desk-Modelle (MODELS, nicht teilbar), room/room.blend (Nutzer-Living-room-FBX,
# nicht teilbar), Poly-Haven-Dateien (CC0) in hdri/ (venice_sunset/lebombo/kloofendal), tex/ (wood_table_001,
# laminate_floor_02), props/ (desk_lamp_arm_01, cheiridopsis_succulent als glTF 2k), cam.json (aus dump_cam_from_threejs.mjs),
# seq2/s####.png (Bildschirm-Sequenz 6048x3928). Wichtige Umgebungsvariablen: ROOM=1 ANIM=1 SAMPLES MB DOF HDRI SUN VOL.
"""What If – Version B in Blender (Nutzer 25.11.): Nutzer-MacBook-Pro-Modell + Nutzer-Schreibtisch, echtes Licht (Poly-Haven-HDRI, CC0),
Bildschirm = Bildsequenz aus der three.js-Previz (gleicher Inhalt), Kamera = die abgenommene three.js-Fahrt."""
import bpy, math, sys, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.environ.get("MODELS", "<video-editing>/Learnings /3D animations/Modells /")   # Nutzer-Modelle (privat)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HDRI = os.environ.get("HDRI", "venice_sunset" if os.environ.get("ROOM") else "lebombo")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def append(path, names=None):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if names is None or n in names]
    out = []
    for o in dst.objects:
        if o is None: continue
        sc.collection.objects.link(o); out.append(o)
    return out
# ---- MacBook (Nutzer-Modell, 2,986 Einheiten breit -> 35,57 cm)
mac = bpy.data.objects.new("MAC", None); sc.collection.objects.link(mac)
for o in append(MOD + "Macbook Pro/macbookpro.blend"):
    if o.parent is None: o.parent = mac
S = 0.3557 / 2.986; mac.scale = (S, S, S)
# Materialien realistischer: Alu Silber, gebürstet
alu = bpy.data.materials["Material.003"]; b = next(n for n in alu.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (0.040, 0.042, 0.046, 1); b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = 0.34   # Nutzer: dunkel (Space Black), nicht silber
try: b.inputs["Anisotropic"].default_value = 0.4
except KeyError: pass
# Tastatur (Nutzer: nicht erkenntlich): Beschriftung leuchtete mit Stärke 13 als Klecks -> bedruckt hellgrau, Tasten satinschwarz
def _bsdf(mname, col, rough, em=0.0):
    m = bpy.data.materials.get(mname)
    if not m: return
    for n in list(m.node_tree.nodes): m.node_tree.nodes.remove(n)
    o_ = m.node_tree.nodes.new("ShaderNodeOutputMaterial"); b_ = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    b_.inputs["Base Color"].default_value = (*col, 1); b_.inputs["Roughness"].default_value = rough
    if em: b_.inputs["Emission Color"].default_value = (1, 0.93, 0.85, 1); b_.inputs["Emission Strength"].default_value = em
    m.node_tree.links.new(b_.outputs[0], o_.inputs[0])
_bsdf("Material.002", (0.32, 0.32, 0.33), 0.5, float(os.environ.get("KEY_EM", "0.25")))
_bsdf("Material.004", (0.018, 0.018, 0.02), 0.55)
# Bildschirm: Emission mit Bild (Standbild oder Sequenz)
scr = bpy.data.materials["Material.008"]; nt = scr.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tx = nt.nodes.new("ShaderNodeTexImage")
glass = nt.nodes.new("ShaderNodeBsdfPrincipled"); mix = nt.nodes.new("ShaderNodeAddShader")
glass.inputs["Base Color"].default_value = (0, 0, 0, 1); glass.inputs["Roughness"].default_value = 0.30
try: glass.inputs["Specular IOR Level"].default_value = float(os.environ.get("SCR_SPEC", "0.008"))   # Nutzer: Spiegelung war zu stark   # entspiegeltes Display: Spiegelung nur angedeutet
except KeyError: pass
seq = os.environ.get("SCREEN_SEQ", os.path.join(HERE, "seq2/s0001.png") if os.environ.get("ANIM") else "")
if seq:
    img = bpy.data.images.load(seq); img.source = "SEQUENCE"; tx.image = img
    tx.image_user.frame_duration = int(os.environ.get("SEQ_LEN", "135")); tx.image_user.frame_start = 1; tx.image_user.use_auto_refresh = True
else:
    tx.image = bpy.data.images.load(os.path.join(HERE, os.environ.get("STILL_TEX", "tex/screen_still.png")))
tx.interpolation = "Cubic"; tx.extension = "CLIP"
ASP = 1.0   # Nutzer 26.11.: Bild füllt das ganze Display (vorher 4 % schmaler -> schwarze Ränder)          # Display-Fläche im Modell ist 4 % breiter als 3024x1964 -> Bild nicht strecken
uvn = nt.nodes.new("ShaderNodeUVMap"); mpu = nt.nodes.new("ShaderNodeMapping"); mpu.inputs["Scale"].default_value = (ASP, 1, 1); mpu.inputs["Location"].default_value = (0.5 - 0.5 * ASP, 0, 0)
nt.links.new(uvn.outputs[0], mpu.inputs[0]); nt.links.new(mpu.outputs[0], tx.inputs[0])
em.inputs["Strength"].default_value = float(os.environ.get("SCREEN_EM", "1.0"))
nt.links.new(tx.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], mix.inputs[0]); nt.links.new(glass.outputs[0], mix.inputs[1]); nt.links.new(mix.outputs[0], out.inputs[0])
# ---- Schreibtisch (Nutzer-Desk-Modell) mit Holzplatte
desk = append(MOD + "Desk /Desk0.5.blend", ["Desk", "Plane.001"])
def mat_wood():
    m = bpy.data.materials.new("Holz"); m.use_nodes = True; t = m.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    tc = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.2, 1.2, 1.2)
    t.links.new(tc.outputs["Object"], mp.inputs[0])
    for f, inp, cs in (("wood_Diffuse.jpg", "Base Color", "sRGB"), ("wood_Rough.jpg", "Roughness", "Non-Color")):
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(HERE, "tex", f)); i.image.colorspace_settings.name = cs
        t.links.new(mp.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], p.inputs[inp])
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(HERE, "tex/wood_nor_gl.jpg")); i.image.colorspace_settings.name = "Non-Color"
    nm = t.nodes.new("ShaderNodeNormalMap"); t.links.new(mp.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], nm.inputs["Color"]); t.links.new(nm.outputs[0], p.inputs["Normal"])
    return m
def mat_simple(name, col, rough, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal; return m
wood = mat_wood(); pad = mat_simple("Filz", (0.035, 0.035, 0.04), 0.9)
for o in desk:
    o.data.materials.clear(); o.data.materials.append(pad if o.name.startswith("Plane") else wood)
# Schreibtisch auf den Boden, MacBook mittig auf die Platte
bpy.context.view_layer.update()
def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
dmn, dmx = bbox(desk[:1])
for o in desk: o.location.z -= dmn.z
bpy.context.view_layer.update(); dmn, dmx = bbox(desk[:1])
macs = [o for o in sc.objects if o.parent == mac and o.type == "MESH"]
mmn, mmx = bbox(macs)
mac.location = Vector(((dmn.x + dmx.x) / 2 - (mmn.x + mmx.x) / 2, (dmn.y + dmx.y) / 2 - (mmn.y + mmx.y) / 2 - 0.05, dmx.z - mmn.z + 0.0005))
# Boden
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, dmx.z - 0.74)); fl = bpy.context.object; fl.name = "Boden"; fl.data.materials.append(mat_simple("Boden", (0.32, 0.28, 0.24), 0.6))
if os.environ.get("ROOM"):                                              # des Nutzers "Living room" (Teal Bedroom) um den Schreibtisch
    bpy.data.objects.remove(fl, do_unlink=True)
    with bpy.data.libraries.load(os.path.join(HERE, "room/room.blend")) as (src, dst): dst.objects = list(src.objects)
    rc = bpy.data.collections.new("Room"); sc.collection.children.link(rc)
    # Nutzer 26.11.: Zimmer soll sichtbar sein -> Raum gedreht: hinter dem Laptop Bett, Teal-Wand, Nachttischlampen (statt Fenster/Vorhang)
    WX, WY = float(os.environ.get("ROOM_X", "-1.0")), float(os.environ.get("ROOM_Y", "2.8"))   # Raumpunkt hinter der Tischkante (vor dem Bettende)
    RR = Matrix.Rotation(math.radians(float(os.environ.get("ROOM_ROT", "0"))), 4, "Z")
    tgt0 = Vector(((dmn.x + dmx.x) / 2, dmx.y, dmx.z - 0.74 - 0.10)); off = tgt0 - RR @ Vector((WX, WY, 0))
    RM = Matrix.Translation(off) @ RR
    TR = lambda v: RM @ Vector(v)
    for o in dst.objects: rc.objects.link(o)
    bpy.context.view_layer.update()                                       # matrix_world erst nach dem Verlinken gültig
    for o in list(rc.objects):
        c = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8
        out = c.x < -3.1 or c.x > 2.1 or c.y < -4.1 or c.y > 4.3 or c.z > 3.5
        if o.name == "Plane001": out = True                                  # Fotowand vorm Fenster -> echter Himmel (HDRI) statt Foto
        stuhl = os.environ.get("ROOM_ROT", "0") == "0" and -1.8 < c.x < 0.2 and 2.9 < c.y < 3.6 and c.z < 1.0   # Nutzer 26.11.: Tisch am Fenster (Sitzgruppe weicht)
        if out or stuhl: rc.objects.unlink(o); continue
        o.matrix_world = RM @ o.matrix_world
    # Tageslicht durchs Fenster: Glas wirklich durchsichtig, Vorhang lichtdurchlässig, Fläche als Fenster-Licht + warmes Deckenlicht
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if p is None: continue
        if "glass" in m.name.lower():
            for n in list(m.node_tree.nodes): m.node_tree.nodes.remove(n)      # Fensterglas durchlässig auch für Sonnen-Schatten
            o_ = m.node_tree.nodes.new("ShaderNodeOutputMaterial"); tr = m.node_tree.nodes.new("ShaderNodeBsdfTransparent"); m.node_tree.links.new(tr.outputs[0], o_.inputs[0])
        if m.name == "white fabric":
            p.inputs["Transmission Weight"].default_value = 0.6; p.inputs["Roughness"].default_value = 0.8
    fm = bpy.data.materials.new("Laminat"); fm.use_nodes = True; ft = fm.node_tree; fp = next(n for n in ft.nodes if n.type == "BSDF_PRINCIPLED")
    ftc = ft.nodes.new("ShaderNodeTexCoord"); fmp = ft.nodes.new("ShaderNodeMapping"); fmp.inputs["Scale"].default_value = (0.5, 0.5, 0.5); ft.links.new(ftc.outputs["Object"], fmp.inputs[0])
    for f, inp, cs in (("floor_Diffuse.jpg", "Base Color", "sRGB"), ("floor_Rough.jpg", "Roughness", "Non-Color")):
        i = ft.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(HERE, "tex", f)); i.image.colorspace_settings.name = cs; i.projection = "BOX"
        ft.links.new(fmp.outputs[0], i.inputs[0]); ft.links.new(i.outputs[0], fp.inputs[inp])
    i = ft.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(HERE, "tex/floor_nor_gl.jpg")); i.image.colorspace_settings.name = "Non-Color"; i.projection = "BOX"
    fn = ft.nodes.new("ShaderNodeNormalMap"); ft.links.new(fmp.outputs[0], i.inputs[0]); ft.links.new(i.outputs[0], fn.inputs["Color"]); ft.links.new(fn.outputs[0], fp.inputs["Normal"])
    for o in rc.objects:
        if o.type == "MESH":
            for sl in o.material_slots:
                if sl.material and sl.material.name.startswith("Grey Floor"): sl.material = fm
    def area(name, loc, rot, sx, sy, W, col):
        l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; l.energy = W; l.color = col
        o = bpy.data.objects.new(name, l); o.visible_camera = False; rc.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
    # Abendlicht: tiefe warme Sonne durchs Fenster (links), Nachttischlampen an, schwaches Himmelslicht am Fenster
    fw = area("Fenster", TR((-0.57, 3.95, 1.49)), (0, 0, 0), 3.0, 2.0, float(os.environ.get("WIN_W", "8")), (1.0, 0.80, 0.62))
    fw.rotation_euler = (RR.to_3x3() @ Vector((0, -1, 0))).to_track_quat("-Z", "Y").to_euler()
    sun = bpy.data.lights.new("Sonne", "SUN"); sun.energy = float(os.environ.get("SUN", "22")); sun.color = (1.0, 0.58, 0.30); sun.angle = math.radians(0.8)
    so = bpy.data.objects.new("Sonne", sun); rc.objects.link(so)
    sd = (RR.to_3x3() @ Vector((float(os.environ.get("SUN_X", "-0.18")), -1.0, -float(os.environ.get("SUN_Z", "0.20"))))).normalized()
    so.rotation_euler = sd.to_track_quat("-Z", "Y").to_euler()
    for bp in ((1.70, -0.22, 0.88), (1.70, 2.26, 0.88)):                     # Leuchtmittel der Wandlampen am Bett
        pl_ = bpy.data.lights.new("Bettlampe", "POINT"); pl_.energy = float(os.environ.get("BED_W", "18")); pl_.color = (1.0, 0.63, 0.32); pl_.shadow_soft_size = 0.04
        po = bpy.data.objects.new("Bettlampe", pl_); rc.objects.link(po); po.location = TR(bp)
    for mn_ in ("yellow",):
        m_ = bpy.data.materials.get(mn_)
        if m_ and m_.use_nodes:
            p_ = next((n for n in m_.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if p_: p_.inputs["Emission Color"].default_value = (1, 0.7, 0.4, 1); p_.inputs["Emission Strength"].default_value = 30
    print("ROOM off", list(off), len(rc.objects))
# ---- Nutzer 26.11.: Schreibtisch nicht leer -> Lampe, Pflanze, Tasse, iPhone (Poly Haven CC0 + Nutzer-iPhone-18-Modell)
if os.environ.get("PROPS", "1") == "1":
    PR = os.path.join(HERE, "props")
    def gl(name, x, y, rotz=0, target_h=None, keep_one=False):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(PR, name, name + "_2k.gltf"))
        new = [o for o in bpy.data.objects if o not in before]
        if keep_one:                                                     # Set mit mehreren Pflanzen -> nur eine
            ms0 = [o for o in new if o.type == "MESH"]; k0 = ms0[int(os.environ.get("PLANT_I", "0")) % len(ms0)]
            for o in ms0:
                if o is not k0: bpy.data.objects.remove(o, do_unlink=True)
            new = [o for o in bpy.data.objects if o not in before]
            for o in new: print("KEEP", o.name, o.type)
        root = bpy.data.objects.new(name, None); sc.collection.objects.link(root)
        for o in new:
            if o.parent is None: o.parent = root
        bpy.context.view_layer.update(); ms_ = [o for o in new if o.type == "MESH"]; a_, b_ = bbox(ms_)
        if target_h: k = target_h / (b_.z - a_.z); root.scale = (k, k, k); bpy.context.view_layer.update(); a_, b_ = bbox(ms_)
        root.location = Vector((x - (a_.x + b_.x) / 2, y - (a_.y + b_.y) / 2, dmx.z - a_.z)); bpy.context.view_layer.update()
        if rotz:
            piv = Vector((x, y, dmx.z)); R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(rotz), 4, "Z") @ Matrix.Translation(-piv)
            root.matrix_world = R @ root.matrix_world; bpy.context.view_layer.update()
        return root, ms_
    bpy.context.view_layer.update(); _a, _b = bbox(macs); mx0, mx1, my0, my1 = _a.x, _b.x, _a.y, _b.y
    lamp, lms = gl("desk_lamp_arm_01", mx0 - 0.24, my1 - 0.02, float(os.environ.get("LAMP_ROT", "150")), target_h=float(os.environ.get("LAMP_H", "0.48")))
    pts = [o.matrix_world @ v.co for o in lms for v in o.data.vertices]; zt = max(p.z for p in pts)
    head = sum((p for p in pts if p.z > zt - 0.07), Vector()) / max(1, len([p for p in pts if p.z > zt - 0.07]))
    ll = bpy.data.lights.new("Lampe", "SPOT"); ll.energy = float(os.environ.get("LAMP_W", "25")); ll.color = (1.0, 0.72, 0.45); ll.spot_size = math.radians(95); ll.spot_blend = 0.6; ll.shadow_soft_size = 0.02
    lo = bpy.data.objects.new("Lampe", ll); sc.collection.objects.link(lo); lo.location = head - Vector((0, 0, 0.04))
    lo.rotation_euler = (Vector(((mx0 + mx1) / 2 - 0.05, my0 + 0.05, dmx.z)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    gl("cheiridopsis_succulent", mx1 + 0.17, my1 - 0.04, 20, target_h=0.15, keep_one=True)
    # Tasse (gebaut): Keramik mattweiß-warm
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.041, depth=0.095, location=(mx0 - 0.14, my0 + 0.06, dmx.z + 0.0475)); mug = bpy.context.object; mug.name = "Tasse"
    so_ = mug.modifiers.new("s", "SOLIDIFY"); so_.thickness = 0.004; bv = mug.modifiers.new("b", "BEVEL"); bv.width = 0.002; bv.segments = 3
    bm_ = mug.data
    import bmesh
    bmx = bmesh.new(); bmx.from_mesh(bm_); top = [f for f in bmx.faces if f.normal.z > 0.9]; bmesh.ops.delete(bmx, geom=top, context="FACES"); bmx.to_mesh(bm_); bmx.free()
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0055, location=(mx0 - 0.14 - 0.045, my0 + 0.06, dmx.z + 0.05), rotation=(math.radians(90), 0, 0)); hdl = bpy.context.object; bpy.ops.object.shade_smooth()
    cer = mat_simple("Keramik", (0.80, 0.74, 0.66), 0.22)
    for o in (mug, hdl): o.data.materials.append(cer)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.037, depth=0.001, location=(mx0 - 0.14, my0 + 0.06, dmx.z + 0.078)); cof = bpy.context.object; cof.data.materials.append(mat_simple("Kaffee", (0.05, 0.022, 0.01), 0.08))
    # iPhone (Nutzer-Modell): FBX ist eine Octane-Szene mit Kulisse in gemischten Maßstäben -> vorerst aus (PHONE=1 zum Testen)
    try:
        if os.environ.get("PHONE") != "1": raise RuntimeError("aus")
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=MOD + "Iphone 18/iPhone+18+Pro+Max.fbx")
        new = [o for o in bpy.data.objects if o not in before]
        for o in [o for o in new if o.type in ("CAMERA", "LIGHT")]: bpy.data.objects.remove(o, do_unlink=True)
        new = [o for o in bpy.data.objects if o not in before]
        roots = [o for o in new if o.parent is None]; pms = [o for o in new if o.type == "MESH"]
        def X(M):
            for o in roots: o.matrix_world = M @ o.matrix_world
            bpy.context.view_layer.update(); return bbox(pms)
        a_, b_ = bbox(pms); d_ = b_ - a_; k = 0.163 / max(d_); a_, b_ = X(Matrix.Scale(k, 4)); d_ = b_ - a_
        thin = min(range(3), key=lambda i: d_[i])
        if thin == 1: a_, b_ = X(Matrix.Rotation(math.radians(-90), 4, "X"))
        elif thin == 0: a_, b_ = X(Matrix.Rotation(math.radians(90), 4, "Y"))
        if (b_ - a_).x > (b_ - a_).y: a_, b_ = X(Matrix.Rotation(math.radians(90), 4, "Z"))
        a_, b_ = X(Matrix.Rotation(math.radians(float(os.environ.get("PH_ROT", "-12"))), 4, "Z"))
        a_, b_ = X(Matrix.Translation(Vector((mx1 + 0.13 - (a_.x + b_.x) / 2, my0 + 0.03 - (a_.y + b_.y) / 2, dmx.z - a_.z))))
        print("IPHONE", [round(v, 3) for v in (b_ - a_)])
    except Exception as e: print("IPHONE?", e)
# ---- Licht: HDRI (Poly Haven, CC0)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; t = w.node_tree
bg = next(n for n in t.nodes if n.type == "BACKGROUND"); env = t.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(HERE, f"hdri/{HDRI}.hdr"))
mp = t.nodes.new("ShaderNodeMapping"); tc = t.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value[2] = math.radians(float(os.environ.get("HDRI_ROT", "0")))
t.links.new(tc.outputs["Generated"], mp.inputs[0]); t.links.new(mp.outputs[0], env.inputs[0]); t.links.new(env.outputs[0], bg.inputs[0])
bg.inputs["Strength"].default_value = float(os.environ.get("HDRI_STR", "0.5" if os.environ.get("ROOM") else "1.0"))
if os.environ.get("ROOM") and "HDRI_ROT" not in os.environ:               # Sonne im Himmelsbild genau dorthin drehen, wo die Sonnen-Lampe steht (hinter dem Fenster)
    import numpy as np
    im = env.image; W_, H_ = im.size; px = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(H_, W_, 4)[..., :3].sum(2)
    r_, c_ = np.unravel_index(np.argmax(px), px.shape); u_, v_ = (c_ + 0.5) / W_, (r_ + 0.5) / H_
    az_img = -(u_ - 0.5) * 2 * math.pi; el_img = (v_ - 0.5) * math.pi
    dsun = -sd; az_w = math.atan2(dsun.y, dsun.x)
    mp.inputs["Rotation"].default_value[2] = az_img - az_w
    print("HDRI-SONNE el", round(math.degrees(el_img), 1), "lampe el", round(math.degrees(math.asin(dsun.z)), 1))
if os.environ.get("ROOM") and float(os.environ.get("VOL", "0.04")) > 0:     # Nutzer: Sonnenstrahlen durchs Fenster sichtbar -> leichter Dunst im Zimmer
    a_, b_ = bbox([o for o in rc.objects if o.type == "MESH" and o.name.startswith("Box00")])
    _mb = bbox(macs); a_ = Vector((a_.x, _mb[1].y + 0.04, a_.z)); b_ = Vector((b_.x, b_.y, b_.z))   # Dunst nur zwischen Laptop-Rückseite und Fenster: Strahlen sichtbar, Bildschirm klar
    bpy.ops.mesh.primitive_cube_add(location=(a_ + b_) / 2); vb = bpy.context.object; vb.name = "Dunst"
    vb.scale = ((b_ - a_) / 2) * 0.98; vm = bpy.data.materials.new("Dunst"); vm.use_nodes = True; vt = vm.node_tree
    for n in list(vt.nodes): vt.nodes.remove(n)
    vo = vt.nodes.new("ShaderNodeOutputMaterial"); pv = vt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = float(os.environ.get("VOL", "0.04")); pv.inputs["Anisotropy"].default_value = float(os.environ.get("ANISO", "0.7")); pv.inputs["Color"].default_value = (1, 0.95, 0.9, 1)
    vt.links.new(pv.outputs[0], vo.inputs["Volume"]); vb.data.materials.append(vm)
    vb.visible_shadow = False
# ---- Render
sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SAMPLES", "96")); sc.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences; prefs.compute_device_type = "METAL"; prefs.get_devices()
    for d in prefs.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception as e: print("GPU?", e)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = "Standard"   # Bildschirm = exakt die Pixel aus Version A (Emission 1,0)
# Anhaltspunkte für die Kamera: Display-Mitte/Achsen in Welt
bpy.context.view_layer.update()
lid = bpy.data.objects["Cube.016"]; bpy.context.view_layer.update()
print("MAC", list(mac.location), "DESKTOP_Z", dmx.z)
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens_unit = "FOV"; cam.data.angle_y = math.radians(30); cam.data.sensor_fit = "VERTICAL"
mmn, mmx = bbox(macs); c = (mmn + mmx) / 2
cam.location = c + Vector((-0.25, -0.62, 0.30)); cam.rotation_euler = (c + Vector((0, 0.05, 0.08)) - cam.location).to_track_quat("-Z", "Y").to_euler()
C_o = None
# ---- Nutzer 26.11.: grauer Rand unten zu dick -> Displayfläche nach unten über das graue Kinn ziehen, Kinn schwarz
_me = lid.data; _mi = [i for i, sl in enumerate(lid.material_slots) if sl.material and sl.material.name == "Material.008"][0]
_vi = {v for pl in _me.polygons if pl.material_index == _mi for v in pl.vertices}
_ys = {i: _me.vertices[i].co.copy() for i in _vi}; _orig = dict(_ys)
_M = lid.matrix_world; _Mi = _M.inverted()
_w = {i: _M @ c for i, c in _ys.items()}; _zmin = min(v.z for v in _w.values()); _zmax = max(v.z for v in _w.values())
_up = (_w[max(_w, key=lambda i: _w[i].z)] - _w[min(_w, key=lambda i: _w[i].z)]).normalized()
CHIN = float(os.environ.get("CHIN", "0.0145"))
for i, v in _w.items():
    if v.z < _zmin + (_zmax - _zmin) * 0.05: _me.vertices[i].co = _Mi @ (v - _up * CHIN)
for sl in lid.material_slots:
    if sl.material and sl.material.name in ("Material.005",):
        m5 = sl.material; m5.use_nodes = True
        for n in list(m5.node_tree.nodes): m5.node_tree.nodes.remove(n)
        o5 = m5.node_tree.nodes.new("ShaderNodeOutputMaterial"); b5 = m5.node_tree.nodes.new("ShaderNodeBsdfTransparent")   # Deckglas: zweite Spiegelung weg (Nutzer: zu stark)
        m5.node_tree.links.new(b5.outputs[0], o5.inputs[0])
_me.update(); bpy.context.view_layer.update()
# ---- Display-Rechteck (Material.008) in Welt -> Kamera aus three.js (Display-System, cm) übertragen
import json
def disp_rect():
    me = lid.data; mi = [i for i, sl in enumerate(lid.material_slots) if sl.material and sl.material.name == "Material.008"][0]
    polys = [pl for pl in me.polygons if pl.material_index == mi]
    M = lid.matrix_world; N3 = M.to_3x3()
    nrm = sum((N3 @ pl.normal for pl in polys), Vector()).normalized()
    if nrm.dot(Vector((0, -1, 0))) < 0: nrm = -nrm                        # zum Betrachter (vorne = -y)
    vs = [M @ me.vertices[v].co for pl in polys for v in pl.vertices]
    ex = Vector((1, 0, 0)); ex = (ex - nrm * ex.dot(nrm)).normalized(); ey = nrm.cross(ex).normalized()   # rechts, oben (ex x ey = nrm)
    c0 = sum(vs, Vector()) / len(vs)
    xs = [(v - c0).dot(ex) for v in vs]; ys = [(v - c0).dot(ey) for v in vs]
    return c0 + ex * (max(xs) + min(xs)) / 2 + ey * (max(ys) + min(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys), nrm, ex, ey
_cur = {i: _me.vertices[i].co.copy() for i in _orig}
for i, c in _orig.items(): _me.vertices[i].co = c
_me.update(); bpy.context.view_layer.update(); C_o, _Wo, Hb_o, _n, _e, _f = disp_rect()          # Rechteck vor der Kinn-Erweiterung (Version-A-Video läuft dort unverzerrt)
for i, c in _cur.items(): _me.vertices[i].co = c
_me.update(); bpy.context.view_layer.update()
C, Wb, Hb, nrm, ex, ey = disp_rect()
v0 = (Hb - Hb_o) / Hb; ASP_o = (Wb / Hb_o) / (3024 / 1964) * 0.994   # 0,6 % Überstand: kein dunkler Pixelrand am Bildrand
MC0, MC1 = 1 + 1.16 * 30, 1 + 1.48 * 30                                    # Mission Control: ab hier füllt das Bild das ganze Display
bl = lambda f: 0.0 if f <= MC0 else 1.0 if f >= MC1 else (lambda u: u * u * (3 - 2 * u))((f - MC0) / (MC1 - MC0))
if os.environ.get("ANIM"):
    for f_ in range(1, 136):
        b_ = bl(f_); sx = ASP_o + (1 - ASP_o) * b_; sy = 1 / (1 - v0) + (1 - 1 / (1 - v0)) * b_; ly = -v0 / (1 - v0) * (1 - b_)
        mpu.inputs["Scale"].default_value = (sx, sy, 1); mpu.inputs["Location"].default_value = (0.5 - 0.5 * sx, ly, 0)
        mpu.inputs["Scale"].keyframe_insert("default_value", frame=f_); mpu.inputs["Location"].keyframe_insert("default_value", frame=f_)
print("DISPLAY", list(C), Wb, Hb, list(nrm))
camj = os.path.join(HERE, "cam.json")
if os.path.exists(camj) and os.environ.get("ANIM"):
    J = json.load(open(camj)); fps, sub = J["fps"], J["sub"]; fy = Hb / J["cam"][0]["DH"]; fx = Wb / J["cam"][0]["DW"]   # Bild füllt das Display -> x und y getrennt skaliert                            # gleicher Maßstab in x/y/z (Bild nicht gestreckt)
    fo = Hb_o / J["cam"][0]["DH"]
    def W3(p, f):
        b_ = bl(f); Cb = C_o.lerp(C, b_); fyb = fo + (fy - fo) * b_; fxb = fo + (fx - fo) * b_
        return Cb + ex * (p[0] * fxb) + ey * (p[1] * fyb) + nrm * (p[2] * fyb)
    cam.rotation_mode = "QUATERNION"; prev = None
    for i, k in enumerate(J["cam"]):
        f = 1 + i / sub; P0 = W3(k["pos"], f); T0 = W3(k["tgt"], f)
        q = (T0 - P0).to_track_quat("-Z", "Y")
        if prev is not None and prev.dot(q) < 0: q.negate()
        prev = q; cam.location = P0; cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    sc.frame_start, sc.frame_end = 1, int(os.environ.get("SEQ_LEN", "135")); sc.render.fps = fps
    sc.render.use_motion_blur = os.environ.get("MB", "1") == "1"; sc.render.motion_blur_shutter = 0.5
    try: sc.render.motion_blur_position = "CENTER"
    except Exception: pass
if os.environ.get("MARK"):
    U = 30.2 / 3024
    for px, py in ((500, 500), (2500, 1500)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004, location=C + ex * ((px - 1512) * U * Wb / 30.2) + ey * ((982 - py) * U * Hb / (30.2 * 1964 / 3024)) + nrm * 0.005)
if os.environ.get("FRONT"):
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 0.40; cam.animation_data_clear(); cam.rotation_mode = "XYZ"
    cam.location = C + nrm * 0.5; cam.rotation_euler = (-nrm).to_track_quat("-Z", "Y").to_euler()
if os.environ.get("DOF", "8") != "0":                                  # Tiefenschärfe wie eine echte Kamera: Fokus auf der Display-Mitte
    fe = bpy.data.objects.new("Fokus", None); sc.collection.objects.link(fe); fe.location = C
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = fe; cam.data.dof.aperture_fstop = float(os.environ.get("DOF", "8"))
    if cam.animation_data and os.environ.get("ANIM"):                       # Blende mit dem Abstand: weit = Raum erkennbar (f/8), nah = Text scharf
        N0 = float(os.environ.get("DOF", "8"))
        for f in range(sc.frame_start, sc.frame_end + 1):
            sc.frame_set(f); d = (cam.matrix_world.translation - C).length
            cam.data.dof.aperture_fstop = min(90.0, max(N0, N0 * (0.6 / d) ** 2)); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
if os.environ.get("STILL_FRAME"): sc.frame_set(int(os.environ["STILL_FRAME"]))
if os.environ.get("OVERVIEW"):                                           # Debug: Totale hinter/über der Kamera
    sc.frame_set(45); bpy.context.view_layer.update()
    cam.animation_data_clear(); cam.data.dof.use_dof = False
    v = (C - cam.matrix_world.translation).normalized(); cam.location = C - v * 2.2 + Vector((0, 0, 0.6)); cam.data.angle_y = math.radians(60)
    cam.rotation_euler = (C + Vector((0, 0, 0.3)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.rotation_mode = "XYZ"
if args:
    sc.render.filepath = args[0]; bpy.ops.render.render(write_still=True)
if os.environ.get("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"])
if os.environ.get("RENDER_ANIM"):
    a, b = os.environ["RENDER_ANIM"].split("-"); sc.frame_start, sc.frame_end = int(a), int(b)
    sc.render.filepath = os.path.join(HERE, "out/b_####"); sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)
