# Blender (headless renders)

`scripts/blender_render.py` starts Blender in the background (`-b`), runs a scene script with helpers, renders a PNG
sequence and encodes it. Nothing opens on screen; the user's Blender install is used as is (no add-ons needed).

## When Blender, when three.js
| Need | Engine |
|---|---|
| real light, glass, metal, soft shadows, product shots, physics/cloth/fluids, Geometry Nodes | Blender |
| 3D that must sit inside a Remotion timeline frame-exact with captions, or be edited live in the browser | three.js / R3F |
| both | Blender renders the hero shot with `--alpha`, Remotion composites it (`<OffthreadVideo>` of the MOV or the PNG sequence) |

## Loop
1. Copy `templates/blender-starter/scene.py` into `<project>/edit/3d/`. Never edit inside the skill.
2. Look check: `--still N --res 540x960 --samples 8` (seconds). Show it before animating further.
3. Motion check: full range at half resolution into `preview/vNN/`, run `preview.py --input render.mp4` like any other render.
4. Final only when the user says so: full `--res`, `--samples 64` (EEVEE) or `--engine cycles --samples 128+`.
`--save-blend` writes `scene.blend` so the user can open and tweak the scene in Blender.

## Scene helpers (defined before the script runs)
`clear()` · `world(rgb, strength)` · `light(kind, loc, energy, size, rgb)` · `camera(loc, look, lens)` → (cam, target) ·
`text(body, size, depth, bevel, font)` extruded, upright · `material(obj, rgb, rough, metal, emit)` ·
`animate(obj, path, t0, t1, v0, v1, curve)` — seconds in, library curve name or spec dict (`{"type":"spring","params":[14,0.45]}`),
baked as one LINEAR key per frame so the motion is identical to Remotion/HTML. · `sec(t)` · `FPS W H DURATION PARAMS curves bpy scene`.
Anything else: plain `bpy`.

## Rules
- Tinted dark, never #000; figure ≥ 25 % of frame height; hero text lands straight; objects settle with 3–8 % overshoot, the camera never.
- Check the last frame of every camera move at 9:16: wide words crop at the edges.
- Same inputs give identical pixels (fixed seeds); PNG files differ only in metadata — compare pixels, not file hashes.
- Alpha: `--alpha` → `render_alpha.mov` (ProRes 4444). Do not convert to VP9 alpha (silently opaque on many builds).
- Fonts: pass `font=` a font file the licence allows for video; Blender's default font is fine for drafts only.
- Errors: the full log is `<out>/blender.log`; the CLI prints the Python error line.
- Self-test: `scripts/selftest_blender.py` (skips without Blender).

## Live Blender (optional): MCP for Blender
Headless renders above need nothing else. To let the agent work **inside the user's open Blender** (create and change objects,
materials, light, camera, run `bpy` code, read viewport screenshots), connect **MCP for Blender** (Siddharth Ahuja, MIT,
github.com/ahujasid/blender-mcp, PyPI `mcp-for-blender`). It is the user's install, not part of this skill; ask first.
Setup (the user runs it, `uv` required; never the `curl … | sh` installer):
```
claude mcp add blender --scope user -e DISABLE_TELEMETRY=true -- uvx mcp-for-blender@2.2.6
DISABLE_TELEMETRY=true uvx mcp-for-blender@2.2.6 install-addon
```
Then: open Blender → sidebar (N) → tab **MCP for Blender** → **Start MCP Server** (first enable "Interface: MCP for Blender" in Edit → Preferences → Add-ons; Blender never enables a new addon by itself); restart the agent session so the tools load (ToolSearch
"blender"). Without `DISABLE_TELEMETRY=true` it sends an anonymous usage record (tool names, versions, OS); content (prompts,
code, screenshots) only after an opt-in in the addon preferences — leave that off. Pin the version; raise it only after reading
the changelog.
Rules when it is connected:
- Use it for look development and blocking with the user watching (fast feedback). The deliverable stays reproducible: write
  what you built into `<project>/edit/3d/scene.py` (helpers above) and render with `blender_render.py`; or `--save-blend` /
  save the `.blend` into the project and render that with `--blend`. Never deliver from a state that exists only in the live session.
- Read the scene before changing it (scene/object info, a viewport screenshot); never delete or overwrite the user's objects
  or files without asking. Save to a new `.blend` name, not over theirs.
- Asset sources in the addon (Poly Haven, Sketchfab, Hyper3D/Hunyuan3D generation) are off by default. Poly Haven is CC0;
  Sketchfab models carry their own licences (check before client work, credit when required); generation services cost
  credits or upload prompts — announce and wait for a yes. Note every asset and its licence in the brief.
- Not connected (tools missing or "could not connect"): say so in one line and fall back to headless `blender_render.py`.


## Measuring a 3D reference (before rebuilding it)
- First decide: real 3D, or 2.5D photo layers (each layer with its own homography)? The rebuild differs completely.
- **Camera**: calibrate from a known rectangle (vanishing points, f² = −(vh−c)·(vv−c)); track with SIFT + RANSAC → solvePnP →
  smooth (Savitzky-Golay). Avoid ECC against one fixed frame (flips the move); under motion blur track frame to frame.
  IPPE returns two poses — keep the one that is continuous in time. Project objects back onto the ground plane.
- **Light fit**: one base render per light, NNLS in linear colour space, alternate with albedo, fix one anchor, post effects off.
- **Background plates** only from sharp frames; fill holes by clone retouch, not inpainting; blur σ per frame by search.
- **Compare view**: reference | render | edge overlay | heatmap, error split by region (background, text, figure).
- Scale: fix the base scale of every object as a constant; never read it from the current frame (it compounds on re-runs).
- Before the final render, project every object into the camera for each frame and check it is not visible too early/late
  (an object parked off-stage can sit in a corner of an earlier shot).
