"""Outtakes "Freeze." (15 s, 9:16). Three real photos from outtakes.sg, frozen on a shutter click and turned into 3D.

Each photo is split into layers (prepped by prep_layers.py): the background print, the player, the ball. The layers sit at
different depths but are scaled so the home camera sees exactly the original photo; when the camera orbits, the depth shows.
Helpers (materials, type, lights, baking) come from ../3d/film.py.

  python freeze.py -- --out DIR [--frames A-B] [--shots A,B] [--scale 0.5] [--samples 16]
  python freeze.py -- --out DIR --still 20,90,200,330,420 --scale 0.33 --samples 6
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "3d"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

import film as F  # noqa: E402  (parses the same command line: --out --frames --shots --still --scale --samples --gpu)
from film import (bake, disc_light, empty, in_cubic, io_cubic, io_sine, lerp, link, make_cam, mat_principled,  # noqa: E402
                  nodes_of, out_cubic, out_expo, ramp, slam, stack, vis, vis_wh, PAPER)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
LAYERS = os.path.join(HERE, "layers")
SPEC = json.load(open(os.path.join(HERE, "layers.json")))
A = F.A
D0 = 10.0      # home camera distance to the background print
LENS = 35.0
DEPTH = {      # how far in front of the print each layer floats (world units; the print is 10 from the home camera)
    "sepak": {"player": 2.5, "ball": 3.9},
    "rugby": {"player": 2.7},
    "football": {"player": 2.3, "ball": 4.3},
}


def ease_seg(t, keys):
    """Piecewise value: keys = [(t, value, ease_fn_into_this_key), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0, _), (t1, v1, fn) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, fn((t - t0) / max(t1 - t0, 1e-6)))
    return keys[-1][1]


def lin(u):
    return min(max(u, 0.0), 1.0)


# ------------------------------------------------------------------------------------------------ materials
def attr(nt, name):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "OBJECT"
    a.attribute_name = name
    return a.outputs["Fac"]


def math_node(nt, op, a, b):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def mat_layer(path, name, mask=None, cutout=True):
    """Photo layer as emission: colour through a saturation control ('sat'), strength 'bright' x (1 - 'shade' x mask).
    Cut-outs mix with transparency by the PNG's alpha."""
    m = bpy.data.materials.new(name)
    nt, out = nodes_of(m)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = F.img(path)
    tx.interpolation = "Cubic"
    tx.extension = "CLIP" if cutout else "EXTEND"
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    nt.links.new(tx.outputs["Color"], hs.inputs["Color"])
    nt.links.new(attr(nt, "sat"), hs.inputs["Saturation"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(hs.outputs["Color"], em.inputs["Color"])
    strength = attr(nt, "bright")
    if mask:
        mk = nt.nodes.new("ShaderNodeTexImage")
        mk.image = F.img(mask)
        mk.image.colorspace_settings.name = "Non-Color"
        mk.extension = "EXTEND"
        dark = math_node(nt, "MULTIPLY", mk.outputs["Color"], attr(nt, "shade"))
        strength = math_node(nt, "MULTIPLY", strength, math_node(nt, "SUBTRACT", 1.0, dark))
    nt.links.new(strength, em.inputs["Strength"])
    if cutout:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tx.outputs["Alpha"], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def alpha_centre(path):
    im = F.img(path)
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    a = px[3::4].reshape(h, w)          # rows bottom-up
    ys, xs = np.nonzero(a > 0.5)
    return xs.mean() / w, 1 - ys.mean() / h   # normalised, (u right, v down)


# ------------------------------------------------------------------------------------------------ the layered photo
class Freeze:
    def __init__(self, scene):
        self.scene = scene
        bgp = os.path.join(LAYERS, f"{scene}_bg.png")
        iw, ih = F.img(bgp).size
        vw, vh = vis_wh(LENS, D0)
        self.ph = vh * 1.002
        self.pw = self.ph * iw / ih
        # the background: a print with paper edges, so it reads as a photograph floating in the dark
        self.bg = F.card_obj("print", bgp, self.pw, self.ph, 0.06,
                             face_mat=mat_layer(bgp, "bg", mask=os.path.join(LAYERS, f"{scene}_hole.png"), cutout=False),
                             paper=PAPER())
        self.bg.rotation_mode = "XYZ"
        self.bg.rotation_euler = (math.radians(90), 0, 0)
        self.bg.location = (0, 0.03, 0)
        for k, v in (("sat", 1.0), ("bright", 1.0), ("shade", 0.0)):
            self.bg[k] = v
        self.layers = {}
        for lay in SPEC[scene]["layers"]:
            p = os.path.join(LAYERS, f"{scene}_{lay}.png")
            ob = F.plane_obj(lay, self.pw, self.ph, mat_layer(p, lay))
            ob.rotation_mode = "XYZ"
            ob.rotation_euler = (math.radians(90), 0, 0)
            ob["sat"], ob["shade"] = 1.0, 0.0
            self.layers[lay] = (ob, DEPTH[scene][lay])
        u, v = alpha_centre(os.path.join(LAYERS, f"{scene}_player.png"))
        dl = DEPTH[scene]["player"]
        k = (D0 - dl) / D0
        self.pivot = Vector(((u - 0.5) * self.pw * k, -dl, (0.5 - v) * self.ph * k))
        self.home = Vector((0, -D0, 0))
        self.q_home = F.look_q(self.home, (0, 0, 0))

    def bake_layers(self, f0, f1, depth_fn, sub_bright_fn):
        """depth_fn(t) in 0..1 scales every layer's float distance (0 = flat on the print, as in the original photo)."""
        for i, (lay, (ob, dl)) in enumerate(self.layers.items()):
            def fn(t, dl=dl, i=i):
                d = dl * depth_fn(t) + 0.02 * (i + 1)   # never exactly on the print: coplanar faces would let rays skip it
                k = (D0 - d) / D0
                return {"location": (0, -d, 0), "scale": (k, k, k), '["bright"]': sub_bright_fn(t)}
            bake(ob, fn, f0, f1)

    def bake_bg(self, f0, f1, fn):
        bake(self.bg, lambda t: {'["sat"]': fn(t)[0], '["bright"]': fn(t)[1], '["shade"]': fn(t)[2]}, f0, f1)

    def cam_fn(self, yaw_fn, pitch_fn, dist_fn, roll_fn=lambda t: 0.0, tilt_fn=lambda t: 0.0):
        piv, home, qh = self.pivot, self.home, self.q_home

        def fn(t):
            q = Quaternion((0, 0, 1), math.radians(yaw_fn(t))) @ Quaternion((1, 0, 0), math.radians(pitch_fn(t)))
            pos = piv + q @ (home - piv) * dist_fn(t)
            rot = q @ qh @ Quaternion((0, 0, 1), math.radians(roll_fn(t))) @ Quaternion((1, 0, 0), math.radians(tilt_fn(t)))
            return {"location": pos, "rotation_quaternion": rot}
        return fn

    def focus(self, cam, f0, f1, cfn):
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = 2.0

        def fd(t):
            return (Vector(cfn(t)["location"]) - self.pivot).length
        F.bake_val(cam.data.dof, "focus_distance", fd, f0, f1)


def dust(f_on, f_off, centre, seed=3, n=170):
    """Specks of dust frozen in the air around the player, lit by the flash: they sell the depth when the camera moves."""
    import bmesh
    rnd = random.Random(seed)
    me = bpy.data.meshes.new("dust")
    bm = bmesh.new()
    for _ in range(n):
        r = rnd.uniform(0.005, 0.018)
        c = Vector((rnd.uniform(-3.6, 3.6), rnd.uniform(-6.8, 0.2), rnd.uniform(-5.2, 5.2))) + Vector((centre.x, 0, centre.z * 0.5))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=__import__("mathutils").Matrix.Translation(c))
    bm.to_mesh(me)
    bm.free()
    m, s = F.mat_emit("dust", (0.95, 0.97, 1.0), 1.6)
    me.materials.append(m)
    ob = link(bpy.data.objects.new("dust", me))

    def fn(t):
        u = t - f_on
        sc = out_expo(u / 4.0) if u >= 0 else 0.0
        return {"location": (0.0, 0.0, 0.0025 * u), "scale": (sc, sc, sc)}
    bake(ob, fn, f_on - 1, f_off)
    vis(ob, f_on, f_off)
    return ob


def type_lights(cam, D):
    """Key and rim for the camera-locked type, riding with the camera so the letters stay lit however far it travels."""
    for name, loc, size, energy, rgb in (("key", (-2.2, 2.0, -D + 2.6), 3, 260, (1, 0.97, 0.94)),
                                         ("rim", (2.0, 1.6, -D - 2.4), 2.5, 220, (0.8, 0.9, 1.0))):
        ob = disc_light(name, Vector(loc), Vector((0, 0, -D)), size, energy, rgb)
        ob.parent = cam


def freeze_state(t, click, k_sat=0.32, k_bright=0.5, k_shade=0.62):
    """Background after the click: colour drains, it dims, the flash shadow appears (over 5 frames)."""
    e = out_cubic((t - click) / 5.0) if t >= click else 0.0
    return lerp(1.0, k_sat, e), lerp(1.0, k_bright, e), lerp(0.0, k_shade, e)


def sub_pop(t, click):
    """Players catch the flash: a brief overexposure that settles just above normal."""
    if t < click:
        return 1.0
    return 1.04 + 0.5 * math.exp(-(t - click) / 3.0)


# ------------------------------------------------------------------------------------------------ shots
def build_A(sh):
    a, b = sh["in"], sh["out"]
    c = TL["clicks"][0]
    fz = Freeze("sepak")
    cam = make_cam(LENS)
    yaw = lambda t: ease_seg(t, [(0, 0, lin), (c, 0, lin), (118, 30, io_cubic), (132, 33, lin), (150, 100, in_cubic)])
    pitch = lambda t: ease_seg(t, [(0, 0, lin), (c, 0, lin), (100, 9, io_cubic), (150, 12, lin)])
    dist = lambda t: ease_seg(t, [(0, 1.0, lin), (c, 0.968, out_cubic), (72, 1.24, out_cubic), (132, 1.02, io_sine), (150, 0.86, in_cubic)])
    roll = lambda t: ease_seg(t, [(c, 0, lin), (132, -3, io_sine), (150, -9, in_cubic)])
    cfn = fz.cam_fn(yaw, pitch, dist, roll)
    bake(cam, cfn, a - 1, b)
    fz.focus(cam, a - 1, b, cfn)
    fz.bake_layers(a - 1, b, lambda t: 1.0, lambda t: sub_pop(t, c))
    fz.bake_bg(a - 1, b, lambda t: freeze_state(t, c))
    dust(c, b + 1, fz.pivot, seed=3)
    # FREEZE. lands on the click, low in the frame, and drops away before the orbit opens up
    D = 3.0
    vw, vh = vis_wh(LENS, D)
    t_in, t_out = TL["words"]["freeze"]
    lines, s = stack(cam, ["FREEZE."], D, 0.78, -0.6, name="fz")
    type_lights(cam, D)
    for grp, ln in lines:
        slam(grp, ln, t_in, t_out, D, kind="slam", f_end=b, vh=vh)


def build_B(sh):
    a, b = sh["in"], sh["out"]
    c = TL["clicks"][1]
    fz = Freeze("rugby")
    cam = make_cam(LENS)
    yaw = lambda t: ease_seg(t, [(a, -95, lin), (c, -30, out_expo), (268, 22, io_sine), (285, 95, in_cubic)])
    pitch = lambda t: ease_seg(t, [(a, -6, lin), (c, -3, out_cubic), (268, 7, io_sine), (285, 9, lin)])
    dist = lambda t: ease_seg(t, [(a, 0.82, lin), (c, 1.1, out_expo), (268, 0.93, io_sine), (285, 0.84, in_cubic)])
    roll = lambda t: ease_seg(t, [(a, 8, lin), (c, 1, out_expo), (268, -2, io_sine), (285, -8, in_cubic)])
    cfn = fz.cam_fn(yaw, pitch, dist, roll)
    bake(cam, cfn, a - 1, b)
    fz.focus(cam, a - 1, b, cfn)
    fz.bake_layers(a - 1, b, lambda t: 1.0, lambda t: sub_pop(t, c))
    fz.bake_bg(a - 1, b, lambda t: freeze_state(t, c))
    dust(c, b + 1, fz.pivot, seed=11)


def build_C(sh):
    a, b = sh["in"], sh["out"]
    c, c_end = TL["clicks"][2], TL["clicks"][3]
    fz = Freeze("football")
    cam = make_cam(LENS)
    home_at, flat_from = 395, 378
    yaw = lambda t: ease_seg(t, [(a, 92, lin), (c, 26, out_expo), (flat_from, -12, io_sine), (home_at, 0, io_cubic),
                                 (c_end, 0, lin), (b, 5, out_cubic)])
    pitch = lambda t: ease_seg(t, [(a, 10, lin), (c, 8, out_cubic), (flat_from, 4, io_sine), (home_at, 0, io_cubic),
                                   (c_end, 0, lin), (b, -16, out_cubic)])
    dist = lambda t: ease_seg(t, [(a, 0.84, lin), (c, 1.08, out_expo), (flat_from, 0.94, io_sine), (home_at, 1.0, io_cubic),
                                  (c_end, 1.0, lin), (b, 3.8, out_cubic)])
    roll = lambda t: ease_seg(t, [(a, -8, lin), (c, -1, out_expo), (flat_from, 2, io_sine), (home_at, 0, io_cubic),
                                  (c_end, 0, lin), (b, -4, out_cubic)])
    tilt = lambda t: ease_seg(t, [(c_end, 0, lin), (b, 5.5, out_cubic)])   # the print settles into the middle band
    cfn = fz.cam_fn(yaw, pitch, dist, roll, tilt)
    bake(cam, cfn, a - 1, b)
    fz.focus(cam, a - 1, b, cfn)
    # the layers glide back into the print as the camera comes home: the photo is whole again for the last click
    depth = lambda t: 1.0 - io_cubic(ramp(t, flat_from, home_at))

    def bright(t):
        if t >= c_end:
            return lerp(1.0, 0.55, out_cubic((t - c_end) / 10.0)) + 0.6 * math.exp(-(t - c_end) / 3.0)
        return sub_pop(t, c) if t < flat_from else lerp(sub_pop(t, c), 1.0, ramp(t, flat_from, home_at))
    fz.bake_layers(a - 1, b, depth, bright)

    def bgs(t):
        s, br, sh_ = freeze_state(t, c)
        if t >= flat_from:   # thaw: colour back as the layers flatten
            u = io_cubic(ramp(t, flat_from, home_at))
            s, br, sh_ = lerp(s, 1.0, u), lerp(br, 1.0, u), lerp(sh_, 0.0, u)
        if t >= c_end:       # last click: the print falls away and dims under the line
            u = out_cubic((t - c_end) / 10.0)
            br = lerp(1.0, 0.55, u) + 0.6 * math.exp(-(t - c_end) / 3.0)
            s = lerp(1.0, 0.75, u)
        return s, br, sh_
    fz.bake_bg(a - 1, b, bgs)
    dust(c, flat_from + 12, fz.pivot, seed=23)
    D = 3.0
    vw, vh = vis_wh(LENS, D)
    lines, s = stack(cam, ["THE GAME", "HAPPENS ONCE."], D, 0.84, 0.56, name="end")
    type_lights(cam, D)
    for (grp, ln), t_in in zip(lines, (TL["words"]["game"], TL["words"]["once"])):
        slam(grp, ln, t_in, None, D, kind="slam", f_end=b, vh=vh)


BUILDERS = {"A": build_A, "B": build_B, "C": build_C}


def main():
    os.makedirs(A.out, exist_ok=True)
    F.TL["fps"] = TL["fps"]
    want = set(A.shots.split(",")) if A.shots else None
    r0, r1 = map(int, A.frames.split("-")) if A.frames else (0, TL["frames"] - 1)
    stills = sorted(int(x) for x in A.still.split(",")) if A.still else None
    for sh in TL["shots"]:
        if want and sh["id"] not in want:
            continue
        lo, hi = sh["in"], sh["out"] - 1
        fr = [f for f in stills if lo <= f <= hi] if stills is not None else list(range(max(lo, r0), min(hi, r1) + 1))
        fr = [f for f in fr if not os.path.exists(os.path.join(A.out, f"f_{f:04d}.png"))]
        if not fr:
            continue
        sc = F.new_scene()
        BUILDERS[sh["id"]](sh)
        print(f"[shot] {sh['id']} {sh['scene']} frames {fr[0]}-{fr[-1]}", flush=True)
        if stills is not None:
            for f in fr:
                sc.frame_set(f)
                sc.render.filepath = os.path.join(A.out, f"f_{f:04d}.png")
                bpy.ops.render.render(write_still=True)
        else:
            sc.frame_start, sc.frame_end = fr[0], fr[-1]
            sc.render.filepath = os.path.join(A.out, "f_####")
            sc.render.use_overwrite = False
            sc.render.use_placeholder = True
            bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
