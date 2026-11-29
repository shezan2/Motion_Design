# BIBLIOTHEK (what-if): Schritt 2 + 4 des Ausschnitt-Renders. Kopie aus Projekt What If/blender, nur Pfad per BLEND_DIR.
# BRAUCHT: Blender 5.2 (im Projekt 5.2.3) (Cycles), build_scene.py im selben Ordner (baut Szene/Kamera/Licht identisch zum Vollrender).
# Aufruf: MODE=mask FR=36-102 blender -b -P render_patch.py   |   MODE=patch FR=36-66 SAMPLES=64 blender -b -P render_patch.py
"""Ausschnitt-Render für Bildschirm-Änderungen (Männchen/Cursor) – Szene, Kamera, Licht exakt wie build_scene.py.
MODE=mask: 25 %, 1 Sample -> out_mask/m_####.png (grüne Maske zeigt, wo sich etwas ändert)
MODE=patch: volle Qualität (SAMPLES wie Original), nur Render-Border je Bild aus borders.json -> out_patch/p_####.png"""
import os, json, bpy
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
HERE = os.environ.get("BLEND_DIR", HERE)   # Ordner mit build_scene.py, borders.json
g = {"__file__": os.path.join(HERE, "build_scene.py"), "__name__": "__main__"}
exec(compile(open(g["__file__"]).read(), g["__file__"], "exec"), g)
sc = bpy.context.scene; mode = os.environ["MODE"]; f0, f1 = map(int, os.environ["FR"].split("-"))
if mode == "mask":
    sc.render.resolution_percentage = 25; sc.cycles.samples = 1; sc.cycles.use_denoising = False
    od = os.path.join(HERE, "out_mask"); pre = "m_"
else:
    B = json.load(open(os.path.join(HERE, "borders.json"))); od = os.path.join(HERE, "out_patch"); pre = "p_"
os.makedirs(od, exist_ok=True); sc.render.image_settings.file_format = "PNG"
for f in range(f0, f1 + 1):
    if mode == "patch":
        b = B.get(str(f))
        if not b: continue
        sc.render.use_border = True; sc.render.use_crop_to_border = False
        sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = b
    sc.frame_set(f); sc.render.filepath = os.path.join(od, f"{pre}{f:04d}.png"); bpy.ops.render.render(write_still=True)
print("PATCH DONE", mode, f0, f1)
