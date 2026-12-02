# Source: herk-edit-kit

- Repository: https://github.com/nateherkai/herk-edit-kit
- Commit: `10511e5af86fc47756ea89803b397422e2d89284` (fetched 2026-12-01)
- GitHub stars at fetch: 3,295
- Licence: MIT (licence files copied into this folder)
- Rank in this bundle: #13 of the top 20
- What it is: talking-head editing pipeline (cut silences/mistakes, short-form edit, storytelling) + HyperFrames motion showreel and style library

## Changes made when bundling
- Only the skill folders listed below were copied; heavy media (video, images, fonts, music) and tests were left out.
- Every `SKILL.md` was renamed to `GUIDE.md` (and references to it in .md files updated) because an uploadable skill may contain only one SKILL.md. Read GUIDE.md exactly as you would the original SKILL.md.
- Entry files: skills/cut-mistakes/GUIDE.md, skills/cut-silences/GUIDE.md, skills/edit-video/GUIDE.md, skills/gsap/GUIDE.md, skills/hyperframes/GUIDE.md, skills/hyperframes-cli/GUIDE.md, skills/hyperframes-registry/GUIDE.md, skills/hyperframes-video-beats/GUIDE.md, skills/make-a-video/GUIDE.md, skills/motion-showreel/GUIDE.md, skills/short-form-edit/GUIDE.md, skills/short-form-video/GUIDE.md, skills/style-library/GUIDE.md, skills/video-storytelling/GUIDE.md, skills/website-to-hyperframes/GUIDE.md
- Copied paths: .claude/skills, style-library
- Partial on purpose: the style library has only `DESIGN.md` and `style.json` per style (its HTML cards, `tokens.css` and `registry.json` are not bundled), and the repository-level transcriber and edit-review tools are not bundled: use Director's `transcribe.py` and the checks in SKILL.md §5.
