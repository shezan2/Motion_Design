"""Runs INSIDE Blender (blender -b --python _blender_inside.py -- <json>). Started by blender_render.py; not a CLI.

Sets render settings, gives the scene script a small helper API, runs it, renders a PNG sequence."""
import json, math, os, sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curves  # noqa: E402  (same curve names as runtime/curves.ts and Remotion)

A = json.loads(sys.argv[sys.argv.index("--") + 1])
sc = bpy.context.scene


def set_engine(name):
    want = {"eevee": ["BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"], "cycles": ["CYCLES"], "workbench": ["BLENDER_WORKBENCH"]}[name]
    if name == "cycles":                                 # -b --factory-startup can leave the Cycles add-on off
        try:
            import addon_utils; addon_utils.enable("cycles", default_set=True)
        except Exception:
            pass
    ok = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    for e in want:
        if e == "CYCLES" and e not in ok:                # enum_items under-reports: try the assignment
            try:
                sc.render.engine = e; return e
            except TypeError:
                pass
        if e in ok:
            sc.render.engine = e; return e
    raise SystemExit(f"error: engine {name} not available in this Blender ({', '.join(ok)})")


def clear():
    """Empty scene (factory startup has cube, camera, light)."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def sec(t):
    """seconds -> frame number (frame 1 = t 0)."""
    return 1 + round(t * A["fps"])


def _curve(c):
    if callable(c): return c
    if isinstance(c, dict): return curves.curve_from(c)
    if c not in curves.NAMED: raise SystemExit(f"error: unknown curve {c}; known: {', '.join(sorted(curves.NAMED))}")
    return curves.NAMED[c]


def animate(obj, path, t0, t1, v0, v1, curve="easeInOutCubic", index=-1):
    """Bake v0 -> v1 between t0 and t1 (seconds) with a library curve: one LINEAR key per frame, so Blender, Remotion and
    the HTML starter play the identical curve (Blender's own Bezier handles would not). Springs may pass 1."""
    f = _curve(curve); a, b = sec(t0), sec(t1); n = max(1, b - a)
    tgt = obj
    seq = isinstance(v0, (list, tuple))
    for k in range(a, b + 1):
        u = f((k - a) / n)
        val = [x + (y - x) * u for x, y in zip(v0, v1)] if seq else v0 + (v1 - v0) * u
        cur = getattr(tgt, path)
        if seq:
            for i, x in enumerate(val): cur[i] = x
        else:
            setattr(tgt, path, val)
        tgt.keyframe_insert(data_path=path, frame=k, index=index)
    ad = tgt.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def _fcurves(action):
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []                                            # Blender 4.4+ layered actions
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out += list(bag.fcurves)
    return out


def text(body, size=1.0, depth=0.12, bevel=0.01, font=None, align="CENTER"):
    """Extruded text that stays straight (rule: 3D text lands flat, never tilted at rest)."""
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = body; cu.size = size; cu.extrude = depth
    cu.bevel_depth = bevel; cu.align_x = align; cu.align_y = "CENTER"
    if font: cu.font = bpy.data.fonts.load(font)
    ob = bpy.data.objects.new("txt", cu); sc.collection.objects.link(ob); return ob


def material(obj, rgb, rough=0.4, metal=0.0, emit=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*rgb, 1); p.inputs["Emission Strength"].default_value = emit
    obj.data.materials.clear(); obj.data.materials.append(m); return m


def camera(loc=(0, -8, 0), look=(0, 0, 0), lens=50):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
    cam.location = loc; cam.data.lens = lens; sc.camera = cam
    tgt = bpy.data.objects.new("look", None); sc.collection.objects.link(tgt); tgt.location = look
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return cam, tgt


def world(rgb=(0.02, 0.02, 0.03), strength=1.0):
    """Tinted dark instead of #000 (rule: fill the frame)."""
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (*rgb, 1); bg.inputs[1].default_value = strength


def light(kind="AREA", loc=(3, -4, 5), energy=800, size=4, rgb=(1, 1, 1)):
    l = bpy.data.lights.new("l", kind); l.energy = energy; l.color = rgb
    if kind == "AREA": l.size = size
    ob = bpy.data.objects.new("l", l); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (math.radians(50), 0, math.radians(35)); return ob


# ---- render settings first, so the scene script can read and override them
eng = set_engine(A["engine"])
W, H = A["res"]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps, sc.render.fps_base = A["fps"], 1.0
sc.frame_start, sc.frame_end = A["frames"]
sc.render.film_transparent = bool(A["alpha"])
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA" if A["alpha"] else "RGB"
if eng == "CYCLES":
    sc.cycles.samples = A["samples"]; sc.cycles.seed = 0; sc.cycles.use_animated_seed = False
    # factory startup renders Cycles on the CPU (~19 s/frame at 1080p 16 spp on an M-Mac); use the GPU when there is one
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                cp.compute_device_type = kind
            except TypeError:
                continue
            cp.get_devices()
            gpus = [d for d in cp.devices if d.type != "CPU"]
            if gpus:
                for d in cp.devices: d.use = d.type != "CPU"
                sc.cycles.device = "GPU"; print(f"cycles device: GPU {kind} ({', '.join(d.name for d in gpus)})")
                break
    except Exception as e:
        print("cycles device: CPU (", e, ")")
    try: sc.cycles.use_denoising = True
    except Exception: pass
elif eng.startswith("BLENDER_EEVEE"):
    try: sc.eevee.taa_render_samples = A["samples"]
    except Exception: pass
sc.render.use_motion_blur = bool(A["motion_blur"])

api = dict(bpy=bpy, scene=sc, FPS=A["fps"], W=W, H=H, DURATION=(A["frames"][1] - A["frames"][0] + 1) / A["fps"],
           PARAMS=A.get("params") or {}, clear=clear, sec=sec, animate=animate, text=text, material=material,
           camera=camera, world=world, light=light, curves=curves, math=math, __name__="__director_scene__")
if A.get("scene"):
    code = open(A["scene"], encoding="utf-8").read()
    exec(compile(code, A["scene"], "exec"), api)

if sc.camera is None:
    raise SystemExit("error: scene has no camera (use camera(...) or set scene.camera)")
os.makedirs(A["frames_dir"], exist_ok=True)
sc.render.filepath = os.path.join(A["frames_dir"], "f_")
if A.get("still") is not None:
    sc.frame_set(A["still"]); sc.render.filepath = os.path.join(A["frames_dir"], f"still_{A['still']:04d}.png")
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
if A.get("save_blend"):
    bpy.ops.wm.save_as_mainfile(filepath=A["save_blend"], copy=True)
print("DIRECTOR_BLENDER_OK", eng, bpy.app.version_string, flush=True)
