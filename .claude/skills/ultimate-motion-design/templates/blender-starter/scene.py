# Blender starter scene for director. Run:
#   python3 "<skill>/scripts/blender_render.py" scene.py <project>/edit/preview/v01 --duration 2.5 --params '{"word":"GELD"}'
# Copy this file into the project; never edit it inside the skill folder.
# Rules baked in: tinted dark instead of #000, hero word fills the frame, text lands straight,
# object springs past and settles (3-8 %), camera never overshoots.
clear()
world((0.035, 0.03, 0.05), 1.0)

word = PARAMS.get("word", "GELD")
accent = tuple(PARAMS.get("rgb", (1.0, 0.42, 0.12)))

t = text(word, size=1.6, depth=0.25, bevel=0.02)
material(t, accent, rough=0.35, metal=0.1)
t.rotation_euler = (math.radians(90), 0, 0)          # face the camera, upright

floor = bpy.data.objects.new("floor", bpy.data.meshes.new("floor"))
import bmesh
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30); bm.to_mesh(floor.data); bm.free()
scene.collection.objects.link(floor); floor.location = (0, 0, -1.2)
material(floor, (0.05, 0.045, 0.07), rough=0.8)

light("AREA", (3, -5, 6), energy=900, size=5)
light("AREA", (-4, -2, 2), energy=250, size=3, rgb=(0.6, 0.7, 1.0))
cam, look = camera((0, -9, 0.4), (0, 0, 0), lens=40)

# object: drops in and settles with a spring (library curve), lands straight
animate(t, "location", 0.0, 0.7, (0, 0, 4.0), (0, 0, 0), curve={"type": "spring", "params": [14.0, 0.45]})
animate(t, "scale", 0.0, 0.7, (0.6, 0.6, 0.6), (1, 1, 1), curve="easeOutCubic")
# camera: slow push in over the rest, no overshoot (zoom in fast, out slow; never springy)
animate(cam, "location", 0.0, DURATION, (0, -9, 0.4), (0, -8.0, 0.25), curve="easeInOutSine")
