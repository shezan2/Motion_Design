# Manim: maths and technical explainers

Use Manim when a beat must be exactly right and grow out of the previous one: a derivation, a graph, vectors and matrices,
an algorithm stepping, a network, a probability, shapes that morph into each other (the 3Blue1Brown grammar). Render it as
a shot or a transparent layer; the film's main engine carries brand type, UI, logo, captions and sound.
Not for kinetic-type reels, product UI, logos or photoreal 3D, and never as a slideshow of equations.
Short paths: `ozen/` = `reference/ozen/`, `hausregeln/` = `library/guides/field-notes/hausregeln/` (L-numbers are lesson
ids), field notes = `library/guides/field-notes/`, vendor rules = `vendor/manim/manimce-best-practices/rules/`,
`manim-video/` = `vendor/video-use/skills/manim-video/`.

## Contents
1. ManimCE or ManimGL · 2. Plan: composer → beat sheet · 3. Craft that reads premium · 4. Timing from `beats.json` ·
5. Resolution, fps, formats · 6. Joining Manim to the film · 7. Check · 8. Gotchas · 9. Go deeper

## 1. ManimCE or ManimGL
| | **ManimCE (default)** | ManimGL (3b1b's own) |
|---|---|---|
| Import / CLI | `from manim import *` / `manim` | `from manimlib import *` / `manimgl` |
| Renderer | Cairo by default, `--renderer opengl` optional | OpenGL only: needs a GL context (awkward on headless machines) |
| Alpha | `-t` or `transparent = True` | `--transparent` |
| Size, fps | `-r W,H`, `--fps`, `manim.cfg` or `config.*` in the file | `--resolution`, `--frame_rate`, `custom_config.yml` |
| Strength | documented, scriptable, `-s` stills, CI-friendly | interactive `-se <line>` + `checkpoint_paste()` for long maths pieces |
| Vendor material | MIT (`vendor/manim/manimce-best-practices/`) | examples CC BY-NC-SA 4.0, adapted from 3b1b/videos (`LICENSE.txt`) |
- Pick CE. Take GL only when the user brings ManimGL code or asks for its interactive workflow. Read the GL examples for
  technique; never paste them into client work (NonCommercial, ShareAlike).
- Never mix the two: `Create` vs `ShowCreation`, `MathTex(r"")` vs `Tex(R"")`, `self.camera.frame` (MovingCameraScene) vs
  `self.frame`, `add_fixed_in_frame_mobjects(m)` vs `m.fix_in_frame()`. Old tutorials mix them; trust the vendor rules.
- Installs need the user's yes (run `doctor.py` first): `pip install manim` (`manim checkhealth` after), LaTeX for
  `MathTex`/`Tex` (texlive-full or MacTeX, several GB), ffmpeg. video-use's notes were tested on ManimCE v0.20.1.
- No `manim-voiceover`: it generates speech per `voiceover()` block inside the render (ElevenLabs, Azure, gTTS...), so the
  voice becomes one take per line and paid calls skip the dry run (§3 table).

## 2. Plan: composer → beat sheet
manim-composer runs before any code: research the topic, find the aha moment and the misconception, ask audience and depth,
write `scenes.md`. In this skill its parts land in the usual places:
| composer `scenes.md` | here |
|---|---|
| Overview: hook, audience, key insight | `edit/brief.md` + PAGE and the one true thing (`reference/ozen/direction.md` §1) |
| Scene list with purpose, visuals, narration | beat sheet / `edit/storyboard.json`; gates script → storyboard → animatic |
| Transitions & flow | handoff table, one row per seam (`ozen/direction.md` §6) |
| Colour palette | brand sheet → `project.py lock-style` |
- Narrative patterns (`vendor/manim/manim-composer/references/narrative-patterns.md`): mystery → investigation → resolution;
  build-up → payoff; two perspectives → unity; wrong → less wrong → right; specific → general; history. One hook pattern
  plus one body pattern is enough.
- The composer's pacing tables assume 5–30 min YouTube videos. A 15–90 s client film uses the Ozen skeleton
  (`ozen/direction.md` §4.1) and the importance budget: the aha beat is the one importance-3 beat with the longest hold.
- Animate a sequence, a transformation, a construction or a comparison; a single labelled figure stays static
  (`manim-video/references/animation-design-thinking.md`). Write the narration first and mark one visual
  beat per clause; each beat is one `self.play` or one small group.
- One Scene class per beat range, each renderable alone, named by beat id (`Beat04_Gradient`): a retime re-renders only
  what changed. Research papers: `manim-video/references/paper-explainer.md`.

## 3. Craft that reads premium
- **Geometry before algebra; transform, don't replace.** Show the shape, then the formula; build an equation term by term;
  `TransformMatchingTex` / `ReplacementTransform` between steps (`substrings_to_isolate` keeps matching parts aligned);
  one new idea per scene; the same concept keeps the same screen region.
- **Colour = meaning, for the whole film.** One colour per concept (input, output, the term under discussion) as hex
  constants at the top of the file, taken from the brand sheet; the accent keeps one meaning (`reference/ozen/craft.md` §8).
  The 3b1b palette (`#1C1C1C`, `#58C4DD`, `#83C167`, `#FFFF00`) only when the brief asks for that look; never the vendor's
  "neon tech" cyan/magenta set.
- **Spotlight.** Active element at full brightness, context ~0.4 opacity, axes and grids ~0.15; a label inherits its
  element's state and stays readable (herk video-storytelling: no label below luma ~90). At most ~6 active elements, one hero.
- **Fill the frame with the subject** (scale it, push the camera with `MovingCameraScene`), not with titles or decoration.
  Edge `buff ≥ 0.5`; cap text width at `config.frame_width - 1`.
- **Type.** Maths via `MathTex` (LaTeX). Pango `Text` kerns proportional fonts badly (`manim-video/references/visual-design.md`; fine
  only for 1–3 words at `font_size ≥ 48`): monospace for labels, or set brand type in the compositing engine over a
  transparent Manim layer. `Text(font=...)` renders in a fallback face when the family is not installed:
  check `fc-list : family` and a still. Judge size as rendered cap height in px against `ozen/craft.md` §7 (34 px floor at
  1080×1920), not by `font_size`.
- **3D.** `ThreeDScene`, `set_camera_orientation(phi, theta)`, `move_camera`; screen-space labels via
  `add_fixed_in_frame_mobjects`. Camera moves ease in and out and never overshoot (`hausregeln/motion.md` §2).

House rules over vendor defaults (vendor correctness rules still apply):
| Vendor default | House rule | Source |
|---|---|---|
| `run_time` 1.5–2.5 s and `wait` 1–3 s after every reveal | social cuts: moves ~10 f median, holds = reading time (0.2–0.25 s/word, payoff 0.6–1.2 s); "clean" means shorter pauses, not faster moves; a morphing formula still gets time to be read | `ozen/craft.md` §2, §6; `hausregeln/motion.md` §0 |
| `smooth` on every animation | one curve per role: landings decelerate, exits accelerate into the cut; house curves as `rate_func` (§4) | `ozen/craft.md` §3; Never ship 7 |
| scene exit = `FadeOut(Group(*self.mobjects))` + `wait`; "never hard-cut" | no fades between scenes, no dead frames: hand a carried object to the next scene (a term becomes the next axis label, a dot the next origin) | Never ship 3, 4; `ozen/transitions.md` §1 |
| title strip on top, citation at the bottom, low-opacity decoration "to fill the frame" | page chrome: delete it | Never ship 1 |
| a different dominant colour per scene | one accent, one meaning, whole film | `ozen/craft.md` §8 |
| `ease_out_bounce`, elastic rates | no bounce or elastic; overshoot at most 1 move in 8, never the camera | `ozen/craft.md` §5 |
| `add_subcaption()` as subtitles | captions are rendered last by the film's caption system | `reference/craft.md` §5 |
| manim-voiceover | approved script → `tts.py` dry run → yes → `--send`; the VO stays one continuous take | `hausregeln/sound.md` (L0142) |

## 4. Timing from `beats.json`
Build the voice spine first (`transcribe.py` → `tighten.py` → `beats.py build ... --fps <render fps>`), then let the beat
file drive the scene. A reveal that shows a state stands readable ~0.12 s before its word (`hausregeln/text-captions.md`
L0096); a process (a bar travelling, a line drawing) starts on the word (field notes `craft.md`, "Graphics").
Manim renders whole frames per `play`/`wait`, so durations that are not multiples of 1/fps round and the error accumulates:
snap every duration to n/fps and keep a running clock.
```python
import json, sys
from manim import *
sys.path.insert(0, "<library>/runtime")            # house curves: LAND, EXIT, INOUT, MORPH, SETTLE ...
import curves as C
DOC = json.load(open("edit/beats.json")); FPS = DOC["fps"]; B = {b["id"]: b for b in DOC["beats"]}
config.frame_rate = FPS
q = lambda s: round(s * FPS) / FPS                  # whole frames only

class Beat03_Square(Scene):                         # place the clip at B[START] - LEAD in the film
    START, LEAD = "square", 0.12
    def construct(self):
        self.clock = B[self.START]["start_s"] - self.LEAD
        def at(bid):                                # wait until the reveal must stand
            gap = q(B[bid]["start_s"] - self.LEAD - self.clock)
            if gap >= 1 / FPS: self.wait(gap); self.clock += gap
        def play(*anims, rt, curve=C.LAND):
            rt = q(rt); self.play(*anims, run_time=rt, rate_func=curve); self.clock += rt
        eq = MathTex(r"f(x)", "=", r"x^2").set_color_by_tex("x^2", "#FF5A1F")
        at("square"); play(Write(eq), rt=0.6)
        at("grows"); play(eq.animate.scale(1.4).shift(UP), rt=0.4, curve=C.INOUT)
```
After the render: frame count = the beat range in frames; spot-check beats with
`preview.py --engine video --input <clip.mp4> --from A --to B --beats edit/beats.json`.

## 5. Resolution, fps, formats
| Use | Pixels | fps | How |
|---|---|---|---|
| Timing draft | 854×480 | 15 | `-ql` (kerning unreliable: layout and timing only) |
| Text check | 1280×720 or delivery size | film fps | `-qm`; stills with `-s` (last frame PNG) |
| 16:9 final | 1920×1080 | film fps (Ozen: 30) | `-qh` defaults to 60 fps: add `--fps 30` |
| 9:16 master | 1080×1920 | 30 | pixel and logical frame size in config (below) |
| 1:1 / 4:5 | 1080×1080 / 1080×1350 | 30 | same pattern |
```python
from manim import *                                 # top of the file, before any Scene runs
W, H, FPS = 1080, 1920, 30
config.pixel_width, config.pixel_height = W, H
config.frame_rate = FPS
config.frame_width = 8.0                            # short side = 8 units: 135 px per unit, as in 1080p 16:9
config.frame_height = 8.0 * H / W                   # 14.22 units tall
config.background_color = "#0E0F12"                 # the brand's ground, tinted, never #000
```
- `-r W,H` on its own changes the pixel size; keep `frame_width / frame_height` in the same ratio or `to_edge()` and
  `config.frame_*` layouts disagree with what the camera shows. Check a `-s` still in every format.
- Units ↔ px: 1 unit = `pixel_height / frame_height` px (135 above). The Ozen Instagram box (x 80–940, y 260–1500,
  `ozen/formats.md` §2) is 0.6 units in from the left, 1.04 from the right, 1.93 from the top, 3.1 from the bottom; QA reads
  `reference/safezones.json`.
- Re-compose per format, never crop: one `layout(aspect)` helper; LEFT_RIGHT in 16:9 becomes TOP_BOTTOM in 9:16, equation
  above the figure (`ozen/formats.md` §3, `manim-video/references/visual-design.md` layouts).
- Motion blur: Manim draws none. A fast camera move (> ~15–20 px per frame, `hausregeln/motion.md` §5) is rendered at 4×
  fps and averaged down (`tmix=frames=4`, every 4th frame, as in `library/playbooks/showcase/director-showvideo-2/PLAYBOOK.md`;
  that command is marked as reconstructed: check a still at the seam).
- Keep intermediates lossless (PNG frames or ProRes) and encode once with the delivery settings (`ozen/formats.md` §4).

## 6. Joining Manim to the film
Three ways: (a) a full-frame shot cut in on a carried-object seam; (b) a transparent layer over footage, Lottie, HyperFrames
or Remotion; (c) the hero shot of a film built in another engine, joined with ffmpeg (`reference/ozen/pipeline.md` §1).
- **Alpha:** `-t` with `--format png` writes an RGBA PNG sequence (vendor `rules/cli.md`); PNG frames or ProRes 4444 are
  the safe carriers. VP9-alpha WebM: ffprobe always says `yuv420p`, proof is `alpha_mode=1` or decoding with `libvpx-vp9`,
  and some builds go silently opaque (`reference/pitfalls.md`, `reference/blender.md`). Remotion: PNG frames or VP9 with
  `<OffthreadVideo transparent>`; Chrome cannot play ProRes in Studio (field notes `tools.md`). Check alpha on one decoded frame.
- **Overlay** (captions still come last; `T` = the clip's start in the film):
```bash
ffmpeg -nostdin -i edit/rawcut.mp4 -framerate 30 -pattern_type glob -i '<manim png dir>/*.png' \
  -filter_complex "[1:v]setpts=PTS-STARTPTS+T/TB[m];[0:v][m]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 16 -c:a copy edit/with_manim.mp4
```
- **Carried-object seam:**
  1. Fill the handoff row first: object, position (px), scale, colour, blur and velocity on A's last frame and on B's first.
  2. The move into the seam never ends at speed 0: ~60 % of the speed carries through the cut, B takes over position and
     speed and lands itself (`hausregeln/motion.md` §3; negative `director-showvideo-2-engine-naht-stillstand`).
  3. Export the pose from Manim (`x_px = W/2 + x·ppu`, `y_px = H/2 − y·ppu`, ppu = px per unit, camera at rest on the
     origin; a moved camera: measure from its frame centre and width) and start the other engine exactly there; use the
     same hex strings in both engines.
  4. Prove it: A's last frame over B's first, offset < 5 px and no luma jump; speed 2 f before and after within 15 %; then
     `preview.py --engine video --input <joined> --from <seam−0.5> --to <seam+0.5>`.
- **Join:** same size, fps and pix_fmt; one timebase (`settb=1/<fps>,setpts=N`); picture segments video-only and the sound
  as one spine (concatenated AAC pieces add priming, field notes `tools.md`); `concat -c copy` only for identical encodes.

## 7. Check
- Style frame first: the hero beat as a `-s` still at delivery size, judged at phone size before animating.
- After every change a range preview (`preview.py --engine video --input <render> --from A --to B`); before anyone sees a
  render, `preview.py` over the whole render and `project.py show <render>`; then `look.py`, `qa.py`, captions, sound.
- Facts: every formula, sign, exponent, number and axis label read twice (anything untrue is Never ship 5); bars start at
  0 or say so; only real numbers in client films.
- `fonts.py check` covers the compositing engine, not Manim: check Manim text on stills.

## 8. Gotchas
- LaTeX needs raw strings (`MathTex(r"\frac{1}{2}")`); a missing package goes into `TexTemplate().add_to_preamble(...)`.
- v0.20+: `Text` is not a `VMobject` → `Group` for mixed content (also for `FadeOut(Group(*self.mobjects))`);
  `Group.save_state()` is not implemented → save and restore single VMobjects.
- `Transform(A, B)` leaves A on screen and B unadded → `ReplacementTransform` when the code continues with B.
- Two `.animate` calls on one mobject in one `play` → chain them (`c.animate.shift(RIGHT).set_color(RED)`).
- Updaters fight animations → `suspend_updating()` / `resume_updating()`; `always_redraw` rebuilds every frame (slow).
- `letter_spacing` is not a `Text` argument → `MarkupText('<span letter_spacing="6000">…</span>')` (1/1024 pt).
- Only animate mobjects already added; stale output after edits → `--disable_caching`.
- ffmpeg concat of scene clips fails on mismatched size, fps or codec: render every scene with the same settings.
- `-ql` hides kerning faults; `-qh` is 60 fps (a 60 fps clip in a 30 fps film drops frames): render at the film's fps.
- Seed `random` and `numpy` at the top of the file: two renders of the same frame must be identical.
- `self.camera.background_color` per scene vs `config.background_color`: set it once.

## 9. Go deeper
| Topic | File |
|---|---|
| ManimCE API: scenes, mobjects, animations, groups | `vendor/manim/manimce-best-practices/GUIDE.md`, `rules/*.md` |
| CLI, quality presets, alpha, formats, config | `vendor/manim/manimce-best-practices/rules/cli.md`, `rules/config.md` |
| Rate functions, run_time | `vendor/manim/manimce-best-practices/rules/timing.md`, `library/runtime/curves.py` |
| Camera, zoom, 3D | `vendor/manim/manimce-best-practices/rules/camera.md`, `rules/3d.md`, `vendor/video-use/skills/manim-video/references/camera-and-3d.md` |
| Equations, TransformMatchingTex | `vendor/manim/manimce-best-practices/rules/latex.md`, `rules/transform-animations.md`, `vendor/video-use/skills/manim-video/references/equations.md` |
| Graphs, data, algorithms | `vendor/video-use/skills/manim-video/references/graphs-and-data.md`, `vendor/manim/manimce-best-practices/rules/graphing.md` |
| Updaters, ValueTracker | `vendor/manim/manimce-best-practices/rules/updaters.md`, `vendor/video-use/skills/manim-video/references/updaters-and-trackers.md` |
| Planning, narrative patterns, scenes.md | `vendor/manim/manim-composer/GUIDE.md`, `references/narrative-patterns.md`, `references/visual-techniques.md`, `templates/scenes-template.md` |
| Design principles, fonts, layouts | `vendor/video-use/skills/manim-video/references/visual-design.md`, `references/production-quality.md` |
| Rendering, stitching, GIF export | `vendor/video-use/skills/manim-video/references/rendering.md` |
| Errors | `vendor/video-use/skills/manim-video/references/troubleshooting.md` |
| ManimGL interactive workflow | not bundled: its best-practices folder is CC BY-NC-SA 4.0 (code adapted from 3Blue1Brown's videos), so not for client work; see github.com/adithya-s-k/manim_skill |
| The 3b1b grammar inside an HTML film (no Manim install; Chinese) | `vendor/huashu-art-motion/references/动画语法/t1_3b1b.md` |
| Beat file, readers | `reference/beats.md` |
| Seams and engine handoffs | `reference/ozen/transitions.md`, `reference/ozen/direction.md` §6, `library/guides/field-notes/hausregeln/motion.md` §3, `library/guides/field-notes/hausregeln/3d.md` |
| Timing numbers, type sizes, formats, export | `reference/ozen/craft.md`, `reference/ozen/formats.md`, `reference/safezones.json` |
| Alpha carriers, silent ffmpeg traps | `reference/pitfalls.md`, `reference/blender.md`, `library/guides/field-notes/tools.md` |
| The engine that carries brand type, UI and the Manim layer | `reference/engines/README.md`, `reference/engines/lottie.md`, `reference/engines/hyperframes.md`, `reference/engines/remotion.md` |
