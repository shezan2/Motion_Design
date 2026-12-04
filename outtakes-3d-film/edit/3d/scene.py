"""Outtakes 3D brand film: "Stories told through frames". Blender (bpy 5.x) scene, built procedurally.

One continuous camera take through a night stadium (B1-B5), a hard match cut on a circle (the closing aperture
becomes the green badge), then the badge lands over the centre circle (B6).

Every motion is a pure function of the frame, baked as one LINEAR key per frame (plus a key at 749.5 so the
motion-blur shutter never smears across the cut). Timing comes from ../timeline.json.

Run (Blender as a Python module):
  python scene.py --format portrait|landscape --out DIR [--frames A-B | --still F[,F..]] [--scale 1.0]
                  [--samples 20] [--save-blend]
"""
import argparse
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Euler, Vector
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "..", "timeline.json")))
TEX = os.path.join(HERE, "tex")
BADGE_TEX = os.path.join(HERE, "..", "brand", "logo", "badge_2048.png")
CUT = TL["cut"]
NF = TL["frames"]

# --------------------------------------------------------------------------------------------- args
ap = argparse.ArgumentParser()
ap.add_argument("--format", default="portrait", choices=["portrait", "landscape"])
ap.add_argument("--out", required=True)
ap.add_argument("--frames", default=None)
ap.add_argument("--still", default=None)
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--samples", type=int, default=20)
ap.add_argument("--save-blend", action="store_true")
ap.add_argument("--no-render", action="store_true")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
A = ap.parse_args(argv)
PORTRAIT = A.format == "portrait"

# --------------------------------------------------------------------------------------------- eases
def bez(p1x, p1y, p2x, p2y):
    def f(u):
        u = min(max(u, 0.0), 1.0)
        lo, hi = 0.0, 1.0
        for _ in range(40):  # solve x(s)=u
            s = (lo + hi) / 2
            x = 3 * (1 - s) ** 2 * s * p1x + 3 * (1 - s) * s ** 2 * p2x + s ** 3
            lo, hi = (s, hi) if x < u else (lo, s)
        s = (lo + hi) / 2
        return 3 * (1 - s) ** 2 * s * p1y + 3 * (1 - s) * s ** 2 * p2y + s ** 3
    return f

E = {  # craft.md eases
    "glide": bez(0.40, 0.67, 0.76, 1.00), "softInOut": bez(0.35, 0.06, 0.65, 0.94),
    "softLand": bez(0.28, 1.00, 0.72, 0.93), "snapSettle": bez(0.14, 1.00, 0.24, 0.95),
    "whip": bez(0.28, 0.67, 0.50, 1.00), "accelExit": bez(0.40, 0.00, 0.67, 0.16),
    "popOver": bez(0.29, 0.12, 0.29, 1.41), "gentleIn": bez(0.58, 0.00, 0.96, 0.95),
    "linear": lambda u: min(max(u, 0.0), 1.0),
}


def prog(f, a, b, ease="linear"):
    if b <= a:
        return 1.0 if f >= a else 0.0
    return E[ease]((f - a) / (b - a))


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return Vector(a).lerp(Vector(b), t)


# --------------------------------------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
SC.render.fps = TL["fps"]
SC.frame_start, SC.frame_end = 0, NF - 1
W, H = (1080, 1920) if PORTRAIT else (1920, 1080)
SC.render.resolution_x, SC.render.resolution_y = W, H
SC.render.resolution_percentage = int(round(A.scale * 100))
SC.render.engine = "CYCLES"
cy = SC.cycles
cy.device = "CPU"
cy.samples = A.samples
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.03
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
try:
    cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
except Exception:
    pass
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 6, 2, 2
cy.transmission_bounces, cy.volume_bounces, cy.transparent_max_bounces = 2, 0, 12
cy.volume_step_rate = 4.0
cy.caustics_reflective = cy.caustics_refractive = False
cy.sample_clamp_indirect = 4.0
cy.seed = 7
SC.render.use_persistent_data = True
SC.render.use_motion_blur = True
SC.render.motion_blur_shutter = 0.5
try:
    SC.render.motion_blur_position = "START"
except Exception:
    pass
SC.view_settings.view_transform = "Standard"
SC.view_settings.look = "None"
SC.view_settings.exposure = 0.0
SC.render.image_settings.file_format = "PNG"
SC.render.image_settings.color_depth = "16"
SC.render.image_settings.compression = 15
SC.render.use_overwrite = False
SC.render.use_placeholder = True
SC.render.film_transparent = False


def hexc(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


# ------------------------------------------------------------------ fog node group (aerial haze by distance)
def make_fog_group():
    g = bpy.data.node_groups.new("Fog", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n, l = g.nodes, g.links
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    cam = n.new("ShaderNodeCameraData")
    m1 = n.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = -1 / 95.0
    m2 = n.new("ShaderNodeMath"); m2.operation = "EXPONENT"
    m3 = n.new("ShaderNodeMath"); m3.operation = "SUBTRACT"; m3.inputs[0].default_value = 0.92
    m4 = n.new("ShaderNodeMath"); m4.operation = "MAXIMUM"; m4.inputs[1].default_value = 0.0
    em = n.new("ShaderNodeEmission"); em.name = "FogEmit"
    em.inputs["Color"].default_value = hexc("#6f86a3")
    em.inputs["Strength"].default_value = 0.0
    mix = n.new("ShaderNodeMixShader")
    l.new(cam.outputs["View Distance"], m1.inputs[0]); l.new(m1.outputs[0], m2.inputs[0])
    l.new(m2.outputs[0], m3.inputs[1]); l.new(m3.outputs[0], m4.inputs[0]); l.new(m4.outputs[0], mix.inputs[0])
    l.new(gi.outputs[0], mix.inputs[1]); l.new(em.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], go.inputs[0])
    return g


FOG = make_fog_group()


def fogged(mat, shader_out):
    nt = mat.node_tree
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
    gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = FOG
    nt.links.new(shader_out, gn.inputs[0]); nt.links.new(gn.outputs[0], out.inputs["Surface"])


def new_mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m


def principled(name, base, rough=0.5, metal=0.0, emit=None, emit_str=0.0, coat=0.0, fog=True, spec=0.5):
    m = new_mat(name)
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hexc(base) if isinstance(base, str) else base
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Specular IOR Level"].default_value = spec
    if emit:
        p.inputs["Emission Color"].default_value = hexc(emit)
        p.inputs["Emission Strength"].default_value = emit_str
    if fog:
        fogged(m, p.outputs[0])
    return m


def link_obj(ob):
    SC.collection.objects.link(ob)
    return ob


def mesh_obj(name, verts, faces, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = link_obj(bpy.data.objects.new(name, me))
    if mat:
        ob.data.materials.append(mat)
    return ob


def box_verts(x0, x1, y0, y1, z0, z1, base=0):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    b = base
    f = [(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5),
         (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]
    return v, f


def boxes_obj(name, boxes, mat):
    V, F = [], []
    for bx in boxes:
        v, f = box_verts(*bx, base=len(V))
        V += v; F += f
    return mesh_obj(name, V, F, mat)


def smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


# ------------------------------------------------------------------------------------------- world
world = bpy.data.worlds.new("Night")
SC.world = world
try:
    world.use_nodes = True
except Exception:
    pass
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn.get("Background")
tc = wn.new("ShaderNodeTexCoord"); sep = wn.new("ShaderNodeSeparateXYZ")
ramp = wn.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = hexc("#131c26")
ramp.color_ramp.elements[1].position = 0.35; ramp.color_ramp.elements[1].color = hexc("#06090d")
wl.new(tc.outputs["Window"], sep.inputs[0]) if False else wl.new(tc.outputs["Generated"], sep.inputs[0])
wl.new(sep.outputs["Z"], ramp.inputs[0]); wl.new(ramp.outputs[0], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0
world.light_settings.distance = 0 if hasattr(world, "light_settings") else 0

# ------------------------------------------------------------------------------------------- pitch
grass = new_mat("Grass")
nt = grass.node_tree
p = nt.nodes.get("Principled BSDF")
tco = nt.nodes.new("ShaderNodeTexCoord"); sxyz = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tco.outputs["Object"], sxyz.inputs[0])
sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "MULTIPLY"; sn.inputs[1].default_value = math.pi / 5.5
s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = "SINE"
s3 = nt.nodes.new("ShaderNodeMapRange"); s3.inputs["From Min"].default_value = -0.15; s3.inputs["From Max"].default_value = 0.15
nt.links.new(sxyz.outputs["Y"], sn.inputs[0]); nt.links.new(sn.outputs[0], s2.inputs[0]); nt.links.new(s2.outputs[0], s3.inputs["Value"])
noi = nt.nodes.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 0.35; noi.inputs["Detail"].default_value = 6
mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
mixc.inputs["A"].default_value = hexc("#09200e"); mixc.inputs["B"].default_value = hexc("#15401d")
nt.links.new(s3.outputs[0], mixc.inputs["Factor"])
mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"; mix2.blend_type = "MULTIPLY"
mix2.inputs["Factor"].default_value = 0.45
nt.links.new(mixc.outputs["Result"], mix2.inputs["A"]); nt.links.new(noi.outputs["Color"], mix2.inputs["B"])
nt.links.new(mix2.outputs["Result"], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.62
bmp = nt.nodes.new("ShaderNodeBump"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900
bmp.inputs["Strength"].default_value = 0.25
nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
fogged(grass, p.outputs[0])
PITCH_HOLE = 4.2  # = lens outer radius
_pitch_later = grass

LINE = principled("Lines", "#d9dcd6", rough=0.8)
CIRCLE = principled("CentreCircle", "#d9dcd6", rough=0.8, emit="#94ff83", emit_str=0.0)
lw, lz = 0.12, 0.004
rects = []
HL, HW = 52.5, 34.0
for x0, x1, y0, y1 in [(-HW - lw, -HW, -HL, HL), (HW, HW + lw, -HL, HL), (-HW, HW, -HL - lw, -HL), (-HW, HW, HL, HL + lw),
                       (-HW, -PITCH_HOLE - 0.05, -lw / 2, lw / 2), (PITCH_HOLE + 0.05, HW, -lw / 2, lw / 2)]:
    rects.append((x0, x1, y0, y1, 0, lz))
for s in (-1, 1):  # penalty + goal areas
    yL = s * HL
    for half_w, depth in ((20.16, 16.5), (9.16, 5.5)):
        yi = yL - s * depth
        rects += [(-half_w, half_w, min(yi, yi + s * lw), max(yi, yi + s * lw), 0, lz),
                  (-half_w - lw, -half_w, min(yL, yi), max(yL, yi), 0, lz), (half_w, half_w + lw, min(yL, yi), max(yL, yi), 0, lz)]
boxes_obj("PitchLines", rects, LINE)


def ring_mesh(name, r0, r1, z, seg=160, mat=None):
    V, F = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        V += [(r0 * math.cos(a), r0 * math.sin(a), z), (r1 * math.cos(a), r1 * math.sin(a), z)]
    for i in range(seg):
        j = (i + 1) % seg
        F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    return mesh_obj(name, V, F, mat)


CIRCLE_OB = ring_mesh("CentreCircle", 9.15 - lw / 2, 9.15 + lw / 2, lz, mat=CIRCLE)
ring_mesh("Pitch", PITCH_HOLE, 240, 0, 192, grass)
LID = [ring_mesh("PitchLid", 0, PITCH_HOLE + 0.002, 0.0005, 128, grass), ring_mesh("CentreSpot", 0, 0.16, lz, 32, LINE),
       boxes_obj("HalfwayMid", [(-PITCH_HOLE - 0.06, PITCH_HOLE + 0.06, -lw / 2, lw / 2, 0, lz)], LINE)]

# goals
POST = principled("Posts", "#e8e8e4", rough=0.35)
for s in (-1, 1):
    y = s * HL
    bx = [(-3.66 - 0.12, -3.66, y - 0.06, y + 0.06, 0, 2.44), (3.66, 3.66 + 0.12, y - 0.06, y + 0.06, 0, 2.44),
          (-3.78, 3.78, y - 0.06, y + 0.06, 2.44, 2.56)]
    boxes_obj(f"Goal{s}", bx, POST)
    # a dark net box behind the goal
NET = principled("Net", "#20242a", rough=0.9)

# ------------------------------------------------------------------------------------------- stands
SEAT = new_mat("Seats")
nt = SEAT.node_tree
p = nt.nodes.get("Principled BSDF")
vor = nt.nodes.new("ShaderNodeTexNoise"); vor.inputs["Scale"].default_value = 3.0; vor.inputs["Detail"].default_value = 2
rmp = nt.nodes.new("ShaderNodeValToRGB")
rmp.color_ramp.elements[0].color = hexc("#16191e"); rmp.color_ramp.elements[1].color = hexc("#2b3038")
nt.links.new(vor.outputs["Fac"], rmp.inputs[0]); nt.links.new(rmp.outputs[0], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.7
fogged(SEAT, p.outputs[0])
for s in (-1, 1):  # side stands along y
    bx = [(s * (41 + k * 1.1) if s > 0 else -(41 + (k + 1) * 1.1), s * (41 + (k + 1) * 1.1) if s > 0 else -(41 + k * 1.1),
           -56, 56, 0, 1.2 + k * 0.62) for k in range(18)]
    boxes_obj(f"StandSide{s}", bx, SEAT)
    bx = [(-40, 40, s * (59 + k * 1.1) if s > 0 else -(59 + (k + 1) * 1.1),
           s * (59 + (k + 1) * 1.1) if s > 0 else -(59 + k * 1.1), 0, 1.2 + k * 0.62) for k in range(16)]
    boxes_obj(f"StandEnd{s}", bx, SEAT)
ROOF = principled("Roof", "#1a1d22", rough=0.6, metal=0.3)
for s in (-1, 1):
    boxes_obj(f"Roof{s}", [(s * 43 if s > 0 else -62, s * 62 if s > 0 else -43, -58, 58, 15.5, 16.2)], ROOF)
    # a row of soft under-roof lights
ROOFL = principled("RoofLights", "#ffffff", emit="#cfe0ff", emit_str=0.0, fog=False)
for s in (-1, 1):
    bx = [(s * 44 if s > 0 else -44.6, s * 44.6 if s > 0 else -44, y - 0.8, y + 0.8, 15.3, 15.5) for y in range(-54, 55, 6)]
    boxes_obj(f"RoofLights{s}", bx, ROOFL)

# distant city (HDB blocks) with lit windows
CITY = new_mat("City")
nt = CITY.node_tree
p = nt.nodes.get("Principled BSDF")
br = nt.nodes.new("ShaderNodeTexBrick")
br.inputs["Scale"].default_value = 1.0
br.inputs["Color1"].default_value = hexc("#ffd9a0"); br.inputs["Color2"].default_value = hexc("#9ec4ff")
br.inputs["Mortar"].default_value = (0.0, 0.0, 0.0, 1)
br.inputs["Mortar Size"].default_value = 0.45; br.inputs["Brick Width"].default_value = 1.6; br.inputs["Row Height"].default_value = 3.0
tco = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.5, 0.5, 0.5)
nt.links.new(tco.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], br.inputs["Vector"])
rn = nt.nodes.new("ShaderNodeTexWhiteNoise"); nt.links.new(mp.outputs[0], rn.inputs["Vector"])
gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.72
nt.links.new(rn.outputs["Value"], gt.inputs[0])
mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs["Factor"].default_value = 1
nt.links.new(br.outputs["Color"], mm.inputs["A"]); nt.links.new(gt.outputs[0], mm.inputs["B"])
nt.links.new(mm.outputs["Result"], p.inputs["Emission Color"])
p.inputs["Emission Strength"].default_value = 0.35
p.inputs["Base Color"].default_value = hexc("#0b0e12")
fogged(CITY, p.outputs[0])
rng = np.random.default_rng(11)
cityb = []
for i in range(70):
    a = rng.uniform(0, 2 * math.pi); d = rng.uniform(170, 330)
    x, y = d * math.cos(a), d * math.sin(a)
    w, dpt, h = rng.uniform(14, 30), rng.uniform(10, 16), rng.uniform(22, 75)
    cityb.append((x - w / 2, x + w / 2, y - dpt / 2, y + dpt / 2, 0, h))
boxes_obj("City", cityb, CITY)

# ------------------------------------------------------------------------------------------- floodlights
HAZE_DENSITY = float(os.environ.get("OT_HAZE", "0.0013"))
USE_BEAMS = os.environ.get("OT_BEAMS", "0") == "1"
TOWERS = [(-46, 64), (46, 64), (-46, -64), (46, -64)]  # far-left, far-right, near-left, near-right (lighting order)
TOWER_H = 40.0
STEEL = principled("Steel", "#2a2e33", rough=0.45, metal=0.8)
FLOOD = []  # (lamp_mat, light, beam_mat)


def look_rot(src, dst):
    d = Vector(dst) - Vector(src)
    return d.to_track_quat("-Z", "Y").to_euler()


for k, (tx, ty) in enumerate(TOWERS):
    # pole
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.7, depth=TOWER_H, location=(tx, ty, TOWER_H / 2))
    pole = bpy.context.object; pole.data.materials.append(STEEL)
    head = Vector((tx, ty, TOWER_H + 2.5))
    aim = Vector((tx * 0.12, ty * 0.1, 0))
    rot = look_rot(head, aim)
    # lamp head: a grid of square lamps on a frame, facing the pitch
    lamp_mat = new_mat(f"Lamp{k}")
    lp = lamp_mat.node_tree.nodes.get("Principled BSDF")
    lp.inputs["Base Color"].default_value = hexc("#cfd8e3")
    lp.inputs["Emission Color"].default_value = hexc("#eaf2ff")
    lp.inputs["Emission Strength"].default_value = 0.0
    V, F = [], []
    cols, rows, sz, gap = 7, 4, 0.9, 0.22
    for r in range(rows):
        for c in range(cols):
            x0 = (c - (cols - 1) / 2) * (sz + gap) - sz / 2
            z0 = (r - (rows - 1) / 2) * (sz + gap) - sz / 2
            b = len(V)
            V += [(x0, 0, z0), (x0 + sz, 0, z0), (x0 + sz, 0, z0 + sz), (x0, 0, z0 + sz)]
            F.append((b, b + 1, b + 2, b + 3))
    lamps = mesh_obj(f"Lamps{k}", V, F, lamp_mat)
    frame_v, frame_f = box_verts(-4.6, 4.6, 0.05, 0.6, -2.6, 2.6)
    frm = mesh_obj(f"LampFrame{k}", frame_v, frame_f, STEEL)
    for ob in (lamps, frm):
        ob.location = head
        q = (aim - head).to_track_quat("-Y", "Z")
        ob.rotation_euler = q.to_euler()
    # the light itself
    ld = bpy.data.lights.new(f"Flood{k}", "SPOT")
    ld.spot_size = math.radians(62); ld.spot_blend = 0.6; ld.shadow_soft_size = 3.0
    ld.color = hexc("#e4ecff")[:3]; ld.energy = 0.0
    lo = link_obj(bpy.data.objects.new(f"Flood{k}", ld)); lo.location = head + (aim - head).normalized() * 1.0
    lo.rotation_euler = rot
    # beam: an open cone of additive light (camera rays only)
    beam_mat = new_mat(f"Beam{k}")
    bn = beam_mat.node_tree.nodes; bl = beam_mat.node_tree.links
    for x in list(bn):
        if x.type != "OUTPUT_MATERIAL":
            bn.remove(x)
    outn = next(x for x in bn if x.type == "OUTPUT_MATERIAL")
    lw_ = bn.new("ShaderNodeLayerWeight"); lw_.inputs["Blend"].default_value = 0.5
    inv = bn.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    bl.new(lw_.outputs["Facing"], inv.inputs[1])
    pw = bn.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    bl.new(inv.outputs[0], pw.inputs[0])
    gco = bn.new("ShaderNodeTexCoord"); gsep = bn.new("ShaderNodeSeparateXYZ")
    bl.new(gco.outputs["Generated"], gsep.inputs[0])
    gpw = bn.new("ShaderNodeMath"); gpw.operation = "POWER"; gpw.inputs[1].default_value = 1.6
    bl.new(gsep.outputs["Z"], gpw.inputs[0])
    mul = bn.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    bl.new(pw.outputs[0], mul.inputs[0]); bl.new(gpw.outputs[0], mul.inputs[1])
    mul2 = bn.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.name = "BeamStrength"; mul2.inputs[1].default_value = 0.0
    bl.new(mul.outputs[0], mul2.inputs[0])
    em = bn.new("ShaderNodeEmission"); em.inputs["Color"].default_value = hexc("#c9d8ee")
    bl.new(mul2.outputs[0], em.inputs["Strength"])
    tr = bn.new("ShaderNodeBsdfTransparent")
    add = bn.new("ShaderNodeAddShader")
    bl.new(tr.outputs[0], add.inputs[0]); bl.new(em.outputs[0], add.inputs[1]); bl.new(add.outputs[0], outn.inputs["Surface"])
    L = (aim - head).length
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.0, radius2=L * math.tan(math.radians(17)), depth=L, end_fill_type="NOTHING")
    cone = bpy.context.object
    # cone tip at local +Z/2; we want tip at head and Generated Z = 1 at the head (bright near the lamp)
    cone.data.materials.append(beam_mat)
    q = (head - aim).to_track_quat("Z", "Y")
    cone.rotation_euler = q.to_euler()
    cone.location = (head + aim) / 2
    smooth(cone)
    for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(cone, attr, False)
    if not USE_BEAMS:
        cone.hide_render = True
    FLOOD.append((lamp_mat, ld, beam_mat))

HAZE_MAT = new_mat("Haze")
hn, hl = HAZE_MAT.node_tree.nodes, HAZE_MAT.node_tree.links
for x in list(hn):
    if x.type != "OUTPUT_MATERIAL":
        hn.remove(x)
ho = next(x for x in hn if x.type == "OUTPUT_MATERIAL")
pv = hn.new("ShaderNodeVolumePrincipled"); pv.name = "HazeVol"
pv.inputs["Color"].default_value = hexc("#b8c8dc"); pv.inputs["Density"].default_value = HAZE_DENSITY
pv.inputs["Anisotropy"].default_value = 0.55
hl.new(pv.outputs[0], ho.inputs["Volume"])
HAZE = boxes_obj("Haze", [(-95, 95, -110, 110, 0.02, 60)], HAZE_MAT)
for attr in ("visible_shadow",):
    setattr(HAZE, attr, False)
if not USE_BEAMS:
    for k in range(4):
        pass

# a soft warm counter light from behind the near stand (one warm accent in the cool night)
wl_d = bpy.data.lights.new("WarmRim", "AREA"); wl_d.size = 30; wl_d.color = hexc("#ffb36b")[:3]; wl_d.energy = 0
wlo = link_obj(bpy.data.objects.new("WarmRim", wl_d)); wlo.location = (-60, -20, 18); wlo.rotation_euler = look_rot((-60, -20, 18), (0, 0, 2))

# camera flash light (pulses on the shutter clicks)
fl_d = bpy.data.lights.new("Flash", "POINT"); fl_d.energy = 0; fl_d.shadow_soft_size = 0.4; fl_d.color = (1, 0.98, 0.95)
FLASH = link_obj(bpy.data.objects.new("Flash", fl_d))

# ------------------------------------------------------------------------------------------- prints
def print_material(name, img_path):
    m = new_mat(name)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(img_path, check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.22
    p.inputs["Roughness"].default_value = 0.32
    p.inputs["Coat Weight"].default_value = 0.6
    p.inputs["Coat Roughness"].default_value = 0.08
    fogged(m, p.outputs[0])
    return m, p


PAPER_BACK = principled("PaperBack", "#55585d", rough=0.6)


def make_print(name, img, width):
    from PIL import Image as _I  # size only
    w, h = _I.open(img).size
    hh = width * h / w
    m, p = print_material(name, img)
    V = [(-width / 2, 0, -hh / 2), (width / 2, 0, -hh / 2), (width / 2, 0, hh / 2), (-width / 2, 0, hh / 2),
         (-width / 2, 0.008, -hh / 2), (width / 2, 0.008, -hh / 2), (width / 2, 0.008, hh / 2), (-width / 2, 0.008, hh / 2)]
    F = [(0, 1, 2, 3), (5, 4, 7, 6)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            x, _, z = V[vi]
            uv.data[li].uv = (x / width + 0.5, z / hh + 0.5)
    me.materials.append(m); me.materials.append(PAPER_BACK)
    me.polygons[1].material_index = 1
    ob = link_obj(bpy.data.objects.new(name, me))
    return ob, p, hh


B2_PHOTOS = ["tackle-night", "celebrate-run", "basketball", "stretch-ball", "sepak-takraw", "motion-blur"]
RING_EXTRA = ["floodlight-profile", "portrait-flare", "smile-orange", "point-orange", "team-talk", "number-10"]

# ------------------------------------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("Cam")
CAM = link_obj(bpy.data.objects.new("Cam", cam_d))
SC.camera = CAM
cam_d.sensor_width = cam_d.sensor_height = 36.0
cam_d.sensor_fit = "HORIZONTAL" if PORTRAIT else "VERTICAL"
cam_d.clip_start, cam_d.clip_end = 0.05, 1200
cam_d.dof.use_dof = True


def aim_angles(pos, tgt):
    d = Vector(tgt) - Vector(pos)
    yaw = math.atan2(-d.x, d.y)
    pitch = math.atan2(d.z, math.hypot(d.x, d.y))
    return yaw, pitch


# keys: frame, pos, (target | (yaw_deg, pitch_deg)), lens, focus distance (None = to target), fstop
def orbit(f0, f1, r, a0, a1, z0, z1, tgt, lens, n=6):
    ks = []
    for i in range(n + 1):
        u = i / n
        a = math.radians(lerp(a0, a1, u))
        ks.append((lerp(f0, f1, u), (r * math.cos(a), r * math.sin(a), lerp(z0, z1, u)), tgt, lens, None, 3.2))
    return ks


KA = [
    (0, (2.9, -61.0, 1.45), (0.0, -20, 2.4), 25, 30, 4.0),
    (60, (2.2, -54.0, 1.75), (0.0, -10, 2.9), 26, 30, 4.0),
    (120, (2.6, -44.0, 2.3), (0.0, 0, 3.2), 28, None, 3.2),
    (195, (1.3, -30.0, 2.9), (0.0, 6, 3.2), 28, None, 2.8),
    (244, (0.4, -19.0, 3.3), (0.0, 6, 3.0), 28, None, 2.8),
    (270, (0.0, -16.0, 4.0), (0.0, 0, 3.0), 29, 9.5, 2.8),
]
KA += orbit(300, 444, 15.2, -90, -128, 5.2, 7.0, (0, 0, 2.9), 30)
KA += [
    (482, (-1.7, -10.4, 1.35), (0.3, 0, 5.9), 29, 4.6, 2.4),
    (560, (-0.9, -10.0, 1.4), (0.3, 0, 5.9), 30, 4.3, 2.4),
    (630, (0.1, -9.6, 1.5), (0.2, 0, 6.0), 31, 4.1, 2.4),
    (668, (0.0, -15.5, 12.5), (0.0, 0, 1.6), 28, None, 4.0),
    (700, (0.0, -5.2, 10.0), (0.0, -68.0), 28, None, 4.0),
    (724, (0.0, -0.7, 5.2), (0.0, -87.0), 28, None, 3.2),
    (742, (0.0, 0.0, 0.62), (0.0, -90.0), 28, 1.62, 3.2),
    (749, (0.0, 0.0, 0.50), (0.0, -90.0), 28, 1.50, 3.2),
]

if not PORTRAIT:  # landscape: same take, a touch wider on the prints and B4 framing
    KA = [(f, p, t, l * (0.94 if 120 <= f <= 630 else 1.0), fd, fs) for (f, p, t, l, fd, fs) in KA]


def build_cam_channels(keys):
    fr, ch = [], {k: [] for k in ("x", "y", "z", "yaw", "pitch", "lens", "fd", "fs")}
    prev_yaw = None
    for (f, pos, t, lens, fd, fs) in keys:
        if len(t) == 3:
            yaw, pitch = aim_angles(pos, t)
            if fd is None:
                fd = (Vector(t) - Vector(pos)).length
        else:
            yaw, pitch = math.radians(t[0]), math.radians(t[1])
        if prev_yaw is not None:
            while yaw - prev_yaw > math.pi: yaw -= 2 * math.pi
            while yaw - prev_yaw < -math.pi: yaw += 2 * math.pi
        prev_yaw = yaw
        fr.append(f)
        for k, v in zip(("x", "y", "z", "yaw", "pitch", "lens", "fd", "fs"), (*pos, yaw, pitch, lens, fd if fd else 10, fs)):
            ch[k].append(v)
    return {k: PchipInterpolator(fr, v) for k, v in ch.items()}


CA = build_cam_channels(KA)
B6_D_END = 8.45 if PORTRAIT else 11.6
B6_D_START = 13.6  # badge 5.2 m wide fills ~39% of the short side at the cut, the same as the closed aperture
BADGE_C = Vector((0.0, 0.0, 5.4))


def cam_state(f):
    """position, euler, lens, focus distance, fstop"""
    if f < CUT:
        c = {k: float(v(min(f, 749))) for k, v in CA.items()}
        roll = math.radians(-38) * prog(f, 700, 749, "softInOut")  # spin around the view axis during the dive
        yaw = c["yaw"] + roll
        e = Euler((math.pi / 2 + c["pitch"], 0, yaw))
        return Vector((c["x"], c["y"], c["z"])), e, c["lens"], c["fd"], c["fs"]
    u = prog(f, CUT, CUT + 36, "snapSettle")
    d = lerp(B6_D_START, B6_D_END, u) - 0.5 * prog(f, CUT + 36, NF, "linear")
    pos = BADGE_C + Vector((0, -d, -0.9 - 0.25 * u))
    tgt = BADGE_C + Vector((0, 0, -1.15 * u - 0.05))
    if not PORTRAIT:
        tgt = BADGE_C + Vector((0, 0, -1.9 * u - 0.05))
    yaw, pitch = aim_angles(pos, tgt)
    return pos, Euler((math.pi / 2 + pitch, 0, yaw)), 35.0, (BADGE_C - pos).length, 2.0


# ------------------------------------------------------------------------------------------- lens
LENS = bpy.data.objects.new("LensRig", None)
link_obj(LENS)
BLACK = principled("LensBlack", "#0b0c0e", rough=0.42, metal=0.2, coat=0.4)
KNURL = new_mat("Knurl")
nt = KNURL.node_tree; p = nt.nodes.get("Principled BSDF")
p.inputs["Base Color"].default_value = hexc("#121316"); p.inputs["Roughness"].default_value = 0.55
wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS" if False else "BANDS"; wv.bands_direction = "X"
wv.inputs["Scale"].default_value = 60.0
tco = nt.nodes.new("ShaderNodeTexCoord"); sxyz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tco.outputs["Object"], sxyz.inputs[0])
at = nt.nodes.new("ShaderNodeMath"); at.operation = "ARCTAN2"
nt.links.new(sxyz.outputs["Y"], at.inputs[0]); nt.links.new(sxyz.outputs["X"], at.inputs[1])
cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(at.outputs[0], cmb.inputs["X"]); nt.links.new(cmb.outputs[0], wv.inputs["Vector"])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6
nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
fogged(KNURL, p.outputs[0])
GREENRING = principled("GreenRing", "#94ff83", rough=0.3, emit="#94ff83", emit_str=0.6)
WHITEPRINT = principled("WhiteMark", "#e6e6e6", rough=0.5)
BORE = principled("Bore", "#050506", rough=0.75)
LR, BR = 4.2, 3.6  # outer radius, bore radius


def tube(name, r_out, r_in, z0, z1, mat, seg=128, outer=True, inner=True, caps=True):
    V, F = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, s = math.cos(a), math.sin(a)
        V += [(r_out * c, r_out * s, z0), (r_out * c, r_out * s, z1), (r_in * c, r_in * s, z0), (r_in * c, r_in * s, z1)]
    for i in range(seg):
        j = (i + 1) % seg
        a, b = 4 * i, 4 * j
        if outer: F.append((a, b, b + 1, a + 1))
        if inner: F.append((a + 2, a + 3, b + 3, b + 2))
        if caps:
            F.append((a + 1, b + 1, b + 3, a + 3))
            F.append((a, a + 2, b + 2, b))
    ob = mesh_obj(name, V, F, mat)
    smooth(ob)
    ob.parent = LENS
    return ob


tube("Barrel", LR, BR, -16, -0.5, BLACK)
tube("FocusRing", LR + 0.14, BR, -3.1, -1.3, KNURL)
tube("GreenRingAcc", LR + 0.03, BR, -0.62, -0.5, GREENRING)
tube("Bezel", LR, BR - 0.05, -0.5, 0.0, BLACK)
tube("BoreWall", BR, BR - 0.02, -9, -0.5, BORE, outer=False, caps=False)
tube("ApertureMarks", LR + 0.005, BR, -1.15, -1.05, WHITEPRINT)
# front glass element: shallow dome, coated glass look (reflections at grazing angles, clear when facing)
GLASS = new_mat("Glass")
gn_, gl_ = GLASS.node_tree.nodes, GLASS.node_tree.links
for x in list(gn_):
    if x.type != "OUTPUT_MATERIAL":
        gn_.remove(x)
go_ = next(x for x in gn_ if x.type == "OUTPUT_MATERIAL")
fr_ = gn_.new("ShaderNodeLayerWeight"); fr_.inputs["Blend"].default_value = 0.25
gls = gn_.new("ShaderNodeBsdfGlossy"); gls.inputs["Roughness"].default_value = 0.02; gls.inputs["Color"].default_value = hexc("#b9a8ff")
trn = gn_.new("ShaderNodeBsdfTransparent")
mx_ = gn_.new("ShaderNodeMixShader")
gl_.new(fr_.outputs["Fresnel"], mx_.inputs[0]); gl_.new(trn.outputs[0], mx_.inputs[1]); gl_.new(gls.outputs[0], mx_.inputs[2])
gl_.new(mx_.outputs[0], go_.inputs["Surface"])
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1.0)
dome = bpy.context.object
R_s = (BR ** 2 + 0.45 ** 2) / (2 * 0.45)
for v in dome.data.vertices:
    v.co *= R_s
dome.data.vertices.foreach_set("select", [False] * len(dome.data.vertices))
import bmesh
bm = bmesh.new(); bm.from_mesh(dome.data)
for v in [v for v in bm.verts if v.co.z < R_s - 0.45 - 1e-4]:
    bm.verts.remove(v)
bm.to_mesh(dome.data); bm.free()
dome.location = (0, 0, -(R_s - 0.45) - 0.35)
dome.parent = LENS; dome.data.materials.append(GLASS); smooth(dome)
dome.name = "FrontGlass"
for attr in ("visible_shadow",):
    setattr(dome, attr, False)

# iris: 9 flat blades, each a plate whose inner edge is one side of the opening polygon
IRIS_Z = -4.2
NBL = 9
IRIS_MAT = new_mat("Blade")
nt = IRIS_MAT.node_tree; p = nt.nodes.get("Principled BSDF")
p.inputs["Base Color"].default_value = hexc("#1a1b1f"); p.inputs["Metallic"].default_value = float(os.environ.get("OT_BMET", 0.75))
p.inputs["Roughness"].default_value = float(os.environ.get("OT_BROUGH", 0.3))
try:
    p.inputs["Anisotropic"].default_value = 0.6
except Exception:
    pass
bt = nt.nodes.new("ShaderNodeTexCoord"); bs = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(bt.outputs["Object"], bs.inputs[0])
edge = nt.nodes.new("ShaderNodeMath"); edge.operation = "LESS_THAN"; edge.inputs[1].default_value = 0.022
nt.links.new(bs.outputs["X"], edge.inputs[0])
em_e = nt.nodes.new("ShaderNodeMath"); em_e.operation = "MULTIPLY"; em_e.inputs[1].default_value = float(os.environ.get("OT_BEDGE", 0.25))
nt.links.new(edge.outputs[0], em_e.inputs[0])
p.inputs["Emission Color"].default_value = hexc("#dfe6f0")
nt.links.new(em_e.outputs[0], p.inputs["Emission Strength"])
grd = nt.nodes.new("ShaderNodeMapRange"); grd.inputs["From Min"].default_value = 0.0; grd.inputs["From Max"].default_value = 3.0
grd.inputs["To Min"].default_value = float(os.environ.get("OT_BHI", 0.12)); grd.inputs["To Max"].default_value = float(os.environ.get("OT_BLO", 0.035))
nt.links.new(bs.outputs["X"], grd.inputs["Value"])
cr = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(grd.outputs[0], cr.inputs[0]); nt.links.new(grd.outputs[0], cr.inputs[1]); nt.links.new(grd.outputs[0], cr.inputs[2])
nt.links.new(cr.outputs[0], p.inputs["Base Color"])
BLADES = []
for k in range(NBL):
    V = [(0, -3.4, 0), (5.2, -3.4, 0), (5.2, 3.4, 0), (0, 3.4, 0)]
    ob = mesh_obj(f"Blade{k}", V, [(0, 1, 2, 3)], IRIS_MAT)
    sol = ob.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.03
    ob.parent = LENS
    BLADES.append(ob)
GLOW = principled("IrisGlow", "#94ff83", emit="#94ff83", emit_str=0.7, fog=False)
glow_disc = ring_mesh("IrisGlow", 0, 1.4, IRIS_Z - 0.9, 64, GLOW); glow_disc.parent = LENS
IRL = principled("IrisRingLight", "#ffffff", emit="#e8eeff", emit_str=3.0, fog=False)
irl = ring_mesh("IrisRingLight", BR - 0.18, BR - 0.02, -0.7, 128, IRL); irl.parent = LENS
il_d = bpy.data.lights.new("IrisKey", "POINT"); il_d.energy = 0; il_d.shadow_soft_size = 1.5; il_d.color = (0.9, 0.95, 1.0)
IRISKEY = link_obj(bpy.data.objects.new("IrisKey", il_d)); IRISKEY.parent = LENS; IRISKEY.location = (2.6, 1.9, -2.4)
IRISKEY.visible_glossy = False

# ------------------------------------------------------------------------------------------- badge
BADGE_MAT = new_mat("Badge")
nt = BADGE_MAT.node_tree
for x in list(nt.nodes):
    if x.type != "OUTPUT_MATERIAL":
        nt.nodes.remove(x)
bo = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
tco = nt.nodes.new("ShaderNodeTexCoord")
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 5.2, 1 / 5.2, 1); mp.inputs["Location"].default_value = (0.5, 0.5, 0)
nt.links.new(tco.outputs["Object"], mp.inputs[0])
btex = nt.nodes.new("ShaderNodeTexImage"); btex.image = bpy.data.images.load(BADGE_TEX); btex.extension = "EXTEND"; btex.interpolation = "Cubic"
nt.links.new(mp.outputs[0], btex.inputs["Vector"])
nsep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tco.outputs["Normal"], nsep.inputs[0])
face = nt.nodes.new("ShaderNodeMath"); face.operation = "GREATER_THAN"; face.inputs[1].default_value = 0.9
nt.links.new(nsep.outputs["Z"], face.inputs[0])
col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"
col.inputs["A"].default_value = hexc("#7fcf6a")
nt.links.new(face.outputs[0], col.inputs["Factor"]); nt.links.new(btex.outputs["Color"], col.inputs["B"])
bpr = nt.nodes.new("ShaderNodeBsdfPrincipled")
dimc = nt.nodes.new("ShaderNodeMix"); dimc.data_type = "RGBA"; dimc.blend_type = "MULTIPLY"; dimc.inputs["Factor"].default_value = 1.0
dimc.inputs["B"].default_value = (0.12, 0.12, 0.12, 1)
nt.links.new(col.outputs["Result"], dimc.inputs["A"]); nt.links.new(dimc.outputs["Result"], bpr.inputs["Base Color"])
bpr.inputs["Roughness"].default_value = 0.3; bpr.inputs["Coat Weight"].default_value = 0.5; bpr.inputs["Coat Roughness"].default_value = 0.05
bem = nt.nodes.new("ShaderNodeEmission"); bem.name = "BadgeEmit"
nt.links.new(col.outputs["Result"], bem.inputs["Color"]); bem.inputs["Strength"].default_value = 0.9
bad = nt.nodes.new("ShaderNodeAddShader")
nt.links.new(bpr.outputs[0], bad.inputs[0]); nt.links.new(bem.outputs[0], bad.inputs[1]); nt.links.new(bad.outputs[0], bo.inputs["Surface"])
bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=2.6, depth=0.3)
BADGE = bpy.context.object; BADGE.name = "Badge"; BADGE.data.materials.append(BADGE_MAT)
bev = BADGE.modifiers.new("bevel", "BEVEL"); bev.width = 0.05; bev.segments = 4
try:
    bev.harden_normals = True
except Exception:
    pass
for poly in BADGE.data.polygons:
    poly.use_smooth = len(poly.vertices) == 4
gl_d = bpy.data.lights.new("BadgeGlow", "POINT"); gl_d.color = hexc("#94ff83")[:3]; gl_d.energy = 0; gl_d.shadow_soft_size = 2.0
BGLOW = link_obj(bpy.data.objects.new("BadgeGlow", gl_d)); BGLOW.location = (0, -1.2, 1.6)
key_d = bpy.data.lights.new("BadgeKey", "AREA"); key_d.size = 6; key_d.energy = 0; key_d.color = hexc("#e8efff")[:3]
BKEY = link_obj(bpy.data.objects.new("BadgeKey", key_d)); BKEY.location = (-7, -9, 10); BKEY.rotation_euler = look_rot((-7, -9, 10), BADGE_C)

# ------------------------------------------------------------------------------------------- animation
FRAMES = list(range(NF))
BAKE_FRAMES = FRAMES + [CUT - 0.5]


def fr_eval(f):
    """the frame whose pose a (sub)frame shows: 749.5 holds 749's pose so blur never crosses the cut"""
    return CUT - 1 if (CUT - 1) < f < CUT else f


def bake_obj(ob, fn, frames=None, props=("location", "rotation_euler", "scale")):
    for f in (frames or BAKE_FRAMES):
        st = fn(fr_eval(f))
        for pname, val in zip(("location", "rotation_euler", "scale"), st):
            if pname in props and val is not None:
                setattr(ob, pname, val)
                ob.keyframe_insert(pname, frame=f)


def bake_value(owner, path, fn, frames=None):
    for f in (frames or BAKE_FRAMES):
        v = fn(fr_eval(f))
        owner.path_resolve(path) if False else None
        setattr_path(owner, path, v)
        owner.keyframe_insert(path, frame=f)


def setattr_path(owner, path, v):
    if path.startswith("inputs["):
        raise ValueError
    setattr(owner, path, v)


def bake_socket(sock, fn, frames=None):
    for f in (frames or BAKE_FRAMES):
        sock.default_value = fn(fr_eval(f))
        sock.keyframe_insert("default_value", frame=f)


def vis(ob, f_on, f_off=None):
    """hide_render keys (constant)."""
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=-1)
    if f_on is not None:
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=f_on)
    if f_off is not None:
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=f_off)
    ob.hide_viewport = False


# camera
def cam_fn(f):
    pos, e, lens, fd, fs = cam_state(f)
    return pos, e, None


bake_obj(CAM, cam_fn, props=("location", "rotation_euler"))
for f in BAKE_FRAMES:
    _, _, lens, fd, fs = cam_state(fr_eval(f))
    cam_d.lens = lens; cam_d.keyframe_insert("lens", frame=f)
    cam_d.dof.focus_distance = fd; cam_d.dof.keyframe_insert("focus_distance", frame=f)
    cam_d.dof.aperture_fstop = fs; cam_d.dof.keyframe_insert("aperture_fstop", frame=f)


# floodlights: each bank slams on with a short flicker, then holds
def flood_level(f, k):
    t0 = TL["floodlights_on"][k]
    if f < t0:
        return 0.0
    seq = {0: 1.25, 1: 0.25, 2: 1.15, 3: 0.7, 4: 1.08}
    d = f - t0
    if d in seq:
        return seq[d]
    return 1.0 + 0.04 * prog(f, t0 + 4, t0 + 14, "softInOut") * 0


def lights_master(f):
    return sum(flood_level(f, k) for k in range(4)) / 4.0


for k, (lamp_mat, ld, beam_mat) in enumerate(FLOOD):
    lp = lamp_mat.node_tree.nodes.get("Principled BSDF")
    bake_socket(lp.inputs["Emission Strength"], lambda f, k=k: 0.05 + 60.0 * flood_level(f, k), FRAMES)
    for f in FRAMES:
        ld.energy = 7.0e4 * flood_level(f, k); ld.keyframe_insert("energy", frame=f)
    bake_socket(beam_mat.node_tree.nodes["BeamStrength"].inputs[1], lambda f, k=k: 0.022 * flood_level(f, k), FRAMES)

bake_socket(FOG.nodes["FogEmit"].inputs["Strength"], lambda f: 0.002 + 0.012 * lights_master(f), FRAMES)
roofp = ROOFL.node_tree.nodes.get("Principled BSDF")
bake_socket(roofp.inputs["Emission Strength"], lambda f: 2.5 * lights_master(f), FRAMES)
for f in FRAMES:
    wl_d.energy = 2500 * lights_master(f); wl_d.keyframe_insert("energy", frame=f)
world_bg = SC.world.node_tree.nodes.get("Background")
bake_socket(world_bg.inputs["Strength"], lambda f: 0.35 + 0.25 * lights_master(f), FRAMES)

# camera flash on every print click
CLICKS = TL["print_clicks"] + [TL["small_click"]]


def flash_level(f):
    v = 0.0
    for c in CLICKS:
        if c <= f < c + 8:
            v = max(v, math.exp(-(f - c) / 1.6))
    return v


for f in BAKE_FRAMES:
    pos, e, *_ = cam_state(fr_eval(f))
    fwd = e.to_matrix() @ Vector((0, 0, -1))
    FLASH.location = pos + fwd * 0.3 + Vector((-1.6, 0, 1.9)); FLASH.keyframe_insert("location", frame=f)
for f in FRAMES:
    fl_d.energy = 1300 * flash_level(f); fl_d.keyframe_insert("energy", frame=f)

# --- prints
RING_R, RING_Z = 7.6, 3.3
ring_slots = 12


def ring_angle(j, f):
    return math.radians(-90 + j * 30 + 6) + math.radians(-0.11) * (f - 300)


def ring_pose(j, f):
    a = ring_angle(j, f)
    z = RING_Z + 0.35 * math.sin(j * 1.7)
    pos = Vector((RING_R * math.cos(a), RING_R * math.sin(a), z))
    return pos, Euler((math.radians(2.0 * math.sin(j)), 0, a + math.pi / 2))


def face_cam_yaw(pos, campos):
    v = campos - pos
    return math.atan2(v.x, -v.y)


# B2 prints: born on the clicks, ahead of the camera, alternating sides
B2_SLOTS = [11, 0, 10, 1, 9, 2]  # near arc, on the side they come from: they overtake the camera and settle ahead of it
b2_objs = []
for i, name in enumerate(B2_PHOTOS):
    c = TL["print_clicks"][i]
    cpos, *_ = cam_state(c)
    side = -1 if i % 2 == 0 else 1
    base = Vector((side * (1.75 + 0.35 * (i % 3)), cpos.y + 7.2, 2.35 + 0.55 * ((i * 5) % 3) / 2))
    yaw0 = face_cam_yaw(base, cpos + Vector((0, -2.5, 0))) + math.radians(side * -9)
    tilt = math.radians((-1) ** i * 5)
    ob, pp, hh = make_print(f"Print_{name}", os.path.join(TEX, name + ".jpg"), 2.9)
    b2_objs.append((ob, pp, c, base, yaw0, tilt))


def b2_pose_fn(i):
    ob, pp, c, base, yaw0, tilt = b2_objs[i]
    j = B2_SLOTS[i]

    def fn(f):
        drift = Vector((0, 0, 0.004 * (f - c))) + Vector((0.002 * (f - c) * (1 if i % 2 else -1), 0, 0))
        pop = 0.9 + 0.1 * prog(f, c, c + 9, "snapSettle")
        p0 = base + drift
        e0 = Euler((tilt, 0, yaw0 + math.radians(0.05 * (f - c))))
        s0 = Vector((pop, pop, pop))
        a, b = TL["swirl"]
        a += i * 3
        if f <= a:
            return p0, e0, s0
        u = prog(f, a, b + i * 2, "glide")
        rp, re = ring_pose(j, f)
        # arc the path a little upward so prints swirl rather than slide
        mid_lift = Vector((0, 0, 0.7 * math.sin(math.pi * u)))
        p = p0.lerp(rp, u) + mid_lift
        e = Euler((lerp(e0.x, re.x, u), 0, lerp(e0.z, unwrap(e0.z, re.z), u)))
        if f >= TL["ring_exit"][0]:
            p, e = ring_exit(j, f)
        return p, e, Vector((1, 1, 1)) * lerp(pop, 1.0, u)
    return fn


def unwrap(a, b):
    while b - a > math.pi: b -= 2 * math.pi
    while b - a < -math.pi: b += 2 * math.pi
    return b


def ring_exit(j, f):
    e0, e1 = TL["ring_exit"]
    rp, re = ring_pose(j, min(f, e0))
    u = prog(f, e0 + (j % 4) * 2, e1 + (j % 4) * 2, "accelExit")
    out = Vector((rp.x, rp.y, 0)).normalized()
    p = rp + out * 22 * u + Vector((0, 0, 34 * u))
    e = Euler((re.x + u * math.radians(70) * (1 if j % 2 else -1), 0, re.z + u * math.radians(40)))
    return p, e


def hh_guess(n):
    return 0


for i, (ob, pp, c, *_r) in enumerate(b2_objs):
    vis(ob, c, TL["ring_exit"][1] + 12)
    bake_obj(ob, b2_pose_fn(i), frames=[f for f in BAKE_FRAMES if c - 1 <= f <= TL["ring_exit"][1] + 13])
    bake_socket(pp.inputs["Emission Strength"],
                lambda f, c=c: 0.24 + 3.2 * math.exp(-max(f - c, 0) / 2.2) * (1 if f >= c else 0),
                [f for f in FRAMES if c - 1 <= f <= c + 20])

# ring extras: fly in from above and outside during the swirl
ring_extra_slots = [6, 4, 7, 5, 8, 3]  # far arc: they float down in view, filling the frame while the near prints overtake the camera
for i, name in enumerate(RING_EXTRA):
    ob, pp, hh = make_print(f"Print_{name}", os.path.join(TEX, name + ".jpg"), 2.9)
    j = ring_extra_slots[i]
    t0 = TL["swirl"][0] + 4 + i * 3

    def fn(f, j=j, t0=t0):
        if f >= TL["ring_exit"][0]:
            p, e = ring_exit(j, f)
            return p, e, Vector((1, 1, 1))
        rp, re = ring_pose(j, f)
        u = prog(f, t0, t0 + 44, "softLand")
        out = Vector((rp.x, rp.y, 0)).normalized()
        p = rp + (out * 11 + Vector((0, 0, 6.5))) * (1 - u)
        e = Euler((re.x + (1 - u) * math.radians(50), 0, re.z - (1 - u) * math.radians(80)))
        return p, e, Vector((1, 1, 1))
    vis(ob, t0, TL["ring_exit"][1] + 12)
    bake_obj(ob, fn, frames=[f for f in BAKE_FRAMES if t0 - 1 <= f <= TL["ring_exit"][1] + 13])

# B4: the grand (a giant print rising like a stadium screen) and the private (a small print, close)
giant, gp, ghh = make_print("Print_giant_team-backs", os.path.join(TEX, "team-backs.jpg"), 26.0)
gp.inputs["Emission Strength"].default_value = 0.34
g0, g1 = TL["giant_rise"]


def giant_fn(f):
    u = prog(f, g0, g1, "softLand")
    z = lerp(-ghh / 2 - 2, 1.4 + ghh / 2, u)
    return Vector((-5.5, 31.0, z)), Euler((0, 0, math.radians(8))), Vector((1, 1, 1))


vis(giant, g0, CUT)
bake_obj(giant, giant_fn, frames=[f for f in BAKE_FRAMES if g0 - 1 <= f <= g1 + 1])

small, sp, shh = make_print("Print_small_kids-duel", os.path.join(TEX, "kids-duel.jpg"), 1.6)
sc_ = TL["small_click"]
SMALL_BASE = Vector((0.55, -6.2, 1.15))


def small_fn(f):
    cpos, *_ = cam_state(sc_)
    yaw = face_cam_yaw(SMALL_BASE, cpos) + math.radians(8)
    pop = 0.9 + 0.1 * prog(f, sc_, sc_ + 9, "snapSettle")
    p = SMALL_BASE + Vector((0.0015 * (f - sc_), 0, 0.002 * (f - sc_)))
    e = Euler((math.radians(-4), 0, yaw))
    u = prog(f, 630, 652, "accelExit")
    p = p + Vector((6 * u, 4 * u, 9 * u))
    e = Euler((e.x - u * 1.2, 0, e.z + u * 0.9))
    return p, e, Vector((pop, pop, pop))


vis(small, sc_, 656)
bake_obj(small, small_fn, frames=[f for f in BAKE_FRAMES if sc_ - 1 <= f <= 657])
bake_socket(sp.inputs["Emission Strength"], lambda f: 0.26 + 3.0 * math.exp(-max(f - sc_, 0) / 2.2) * (1 if f >= sc_ else 0),
            [f for f in FRAMES if sc_ - 1 <= f <= sc_ + 20])

# B5: the lens rises out of the centre spot; the iris closes on the last click
l0, l1 = TL["lens_rise"]
LENS_TOP = 3.2


def lens_fn(f):
    u = prog(f, l0, l1, "popOver")
    return Vector((0, 0, lerp(-17.5, LENS_TOP, u))), Euler((0, 0, math.radians(-25) * (1 - prog(f, l0, l1, "softLand")))), Vector((1, 1, 1))


for ob in [LENS] + list(LENS.children):
    pass
for ch in LENS.children:
    vis(ch, (l1 + 1) if ch in BLADES else (l0 - 1), CUT)  # blades only once the lens has settled: they reach past the barrel and would poke through the pitch during the overshoot
cross = next(f for f in range(l0, l1 + 2) if lens_fn(f)[0].z >= 0.0)
for ob in LID:
    ob.hide_render = False; ob.keyframe_insert("hide_render", frame=-1)
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=cross)
    ob.hide_render = False; ob.keyframe_insert("hide_render", frame=CUT)
bake_obj(LENS, lens_fn, frames=[f for f in BAKE_FRAMES if l0 - 1 <= f <= l1 + 1])
i0, i1 = TL["iris_close"]
A_OPEN, A_END = 3.25, 0.205


def iris_a(f):
    u = prog(f, i0, i1, "snapSettle")
    # ratchet: the closing runs in small detents
    steps = 9
    us = math.floor(u * steps) / steps
    u = lerp(us, u, 0.55)
    return lerp(A_OPEN, A_END, u)


for k, bl_ in enumerate(BLADES):
    def fn(f, k=k):
        a = iris_a(f)
        th = math.radians(55) * (1 - (a - A_END) / (A_OPEN - A_END)) + k * 2 * math.pi / NBL
        p = Vector((a * math.cos(th), a * math.sin(th), IRIS_Z + k * 0.006))
        return p, Euler((0, math.radians(-2.2), th)), Vector((1, 1, 1))
    bake_obj(bl_, fn, frames=[f for f in BAKE_FRAMES if i0 - 1 <= f <= CUT])
for f in FRAMES:
    il_d.energy = 1100 * prog(f, 690, 720, "softInOut") + 2400 * (math.exp(-(f - TL["final_click"]) / 2.0) if f >= TL["final_click"] else 0)
    il_d.keyframe_insert("energy", frame=f)

# B6: badge lands; centre circle glows green
vis(BADGE, CUT, None)
for ob in (BGLOW, BKEY):
    pass


def badge_fn(f):
    u = prog(f, CUT, CUT + 36, "snapSettle")
    roll = math.radians(-8) * (1 - u)
    return BADGE_C, Euler((math.pi / 2, roll, 0)), Vector((1, 1, 1))


bake_obj(BADGE, badge_fn, frames=[f for f in BAKE_FRAMES if f >= CUT - 1])
bake_socket(bem.inputs["Strength"], lambda f: 0.9 + 0.7 * math.exp(-max(f - CUT, 0) / 3.0) * (1 if f >= CUT else 0),
            [f for f in FRAMES if f >= CUT - 1])
c0, c1 = TL["circle_glow"]
circp = CIRCLE.node_tree.nodes.get("Principled BSDF")
bake_socket(circp.inputs["Emission Strength"], lambda f: 3.0 * prog(f, c0, c1, "softInOut") if f >= CUT else 0.0, FRAMES)
for f in FRAMES:
    gl_d.energy = (2500 * prog(f, c0, c1, "softInOut")) if f >= CUT else 0
    gl_d.keyframe_insert("energy", frame=f)
    key_d.energy = 500 if f >= CUT else 0
    key_d.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------------------------------- render
os.makedirs(A.out, exist_ok=True)
if A.save_blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(A.out, f"outtakes_{A.format}.blend"))
if A.no_render:
    sys.exit(0)
if A.still:
    for f in [int(x) for x in A.still.split(",")]:
        SC.frame_set(f)
        SC.render.filepath = os.path.join(A.out, f"still_{A.format}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL", f, flush=True)
else:
    a, b = (0, NF - 1) if not A.frames else map(int, A.frames.split("-"))
    SC.frame_start, SC.frame_end = a, b
    SC.render.filepath = os.path.join(A.out, "f_")
    bpy.ops.render.render(animation=True)
