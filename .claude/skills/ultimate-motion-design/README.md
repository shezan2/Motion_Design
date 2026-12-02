# Ultimate Motion Design

One Claude skill for every motion design job: brand ads, SaaS and app explainers, launch films, kinetic-type reels, logo
stings, social shorts, talking heads with captions, faceless and storytelling videos, 3D shots, FX, GIF loops and
website/UI animation. It plans, scripts, storyboards, animates, edits, sound-designs, checks the real render and delivers.

It merges three things:
1. **Director**: the production system (project memory, approval gates, a measured library of 232 transitions and 130+
   rejected-version cases, reference analysis, render QA, sound and voice tooling, Remotion/HTML/Blender starters).
2. **Ozen Digital's house playbook**: plans and client workflow, Shezan's taste, the house look, direction, ~40 named moves,
   craft numbers, the seam law, delivery specs, review gates and the `look.py` / `ref_breakdown.py` tools.
3. **The top 20 GitHub motion-design skills plus an FX pack** (bundled in `vendor/`), distilled into engine guides
   (`reference/engines/`) and an FX library (`reference/fx/`): HyperFrames, Remotion, GSAP, Lottie, three.js, Manim, After
   Effects, web/UI motion, logo animation, shaders and particles, a 457-item FX index, ready-made looks, 318 CC0 sound effects.

## Install
**Claude Code (recommended: renders run on your machine).** Copy the folder to `~/.claude/skills/ultimate-motion-design/`.
Remove or disable the separate `director` and `ozen-motion-design` skills so they don't trigger alongside it (install it
once, as a folder or a plugin, never both). Your Director memory in `~/.config/director/` (profile, lessons, brands, voices)
carries over unchanged.

**Claude app / claude.ai.** Upload `ultimate-motion-design.skill` under Settings → Capabilities → Skills. Planning, scripts,
storyboards, prompts and short ffmpeg jobs work there; long renders, local fonts and big footage need Claude Code. The
bundle is kept under the documented 30 MB (uncompressed) skill upload limit: heavy media, the HyperFrames registry code and
regenerable test clips are left out and fetched or rebuilt on demand.

## Requirements
- ffmpeg, Python 3.9+ with Pillow, numpy, scipy and opencv-python (`pip install pillow numpy scipy opencv-python`):
  the sound tools need scipy; reference analysis, `preview.py`, `qa.py` and the `project.py show` gate need OpenCV;
  `fonts.py width` (type fitting) needs `fonttools`.
- Node.js 20+ and Chrome/Chromium for HTML, HyperFrames and Remotion renders (`npm install` inside a copied starter).
- Optional: Blender (3D), Manim, an After Effects MCP server, ElevenLabs / Higgsfield / Descript accounts.
- First run checks your machine and reports READY / LIMITED / BLOCKED per video type; nothing is installed without asking.

## Use it
Type `/ultimate-motion-design` or just ask:
- "Make this video" + the filled `BRIEF.md` answers and the logo (Studio mode, effort set by the plan).
- "Same as this reel, but for our booking app" + the reel (Reference mode: measured, shown, rebuilt, compared).
- "The transition at 0:12 is too slow, make it snappier" (Fast mode).
- "A 6-second logo sting with a light-leak reveal", "a glitch title card", "a particle swarm that resolves into 10,000".
- "Add scroll animations to our pricing page like Linear's" (Web/UI mode).
Give it a reference you love, your real material and honest feedback in words, with timestamps. Every correction becomes a
rule it checks on the next video.

## What's inside
```
SKILL.md              the workflow and router (start here)
BRIEF.md              client intake + revision forms
reference/            Director guides (intake, storyboard, formats, craft, intensity, sound, voice, assets, hosts...)
reference/ozen/       Ozen house playbook
reference/engines/    engine guides (README.md = which engine when)
reference/fx/         FX catalogue, HyperFrames FX index, shader and particle recipes, style libraries
library/              Director's measured transitions, negatives, formats, playbooks, guides, styles, curves
scripts/              Director tools + look.py + ref_breakdown.py (each has --help)
templates/            Remotion, HTML, stickman and Blender starters
vendor/               27 GitHub skills as published, minus heavy media (INDEX.md; changes in each SOURCE.md)
NOTICE.md             provenance and licences; LICENSE.md = Director's licence
```

## Licence: keep it private
Director is licensed to one person (see `NOTICE.md` and `LICENSE.md`): use it for unlimited personal and client work and
sell the videos, but do not share, publish or hand this skill to anyone else, colleagues included. Vendored skills keep
their own licences (`vendor/<name>/SOURCE.md`).
