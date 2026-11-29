# Director — one skill for every short-form video

Tell Claude what you want ("make the same as this video", "cut this into a storytelling reel", "faceless video about X").
The director asks a few clickable questions, breaks down your reference, lets you pick style / colour / font, and builds the
video: script, voiceover (ElevenLabs), cut, zooms, arrows/circles/glows, captions, music, SFX — plus AI footage (Higgsfield)
and hand-off to Descript.

## Install
Copy this folder to `~/.claude/skills/director/`. Start Claude Code and say "director" or just ask for a video.
On first use it runs a short setup and saves **your** settings to `~/.config/director/profile.json`
(nothing personal is stored inside the skill folder, so you can share it again).

## Requirements
- ffmpeg (drawtext/libass not needed), Python 3 with Pillow + numpy; opencv-python for tracked arrows (optional).
- ElevenLabs account for voiceover/transcription: put `ELEVENLABS_API_KEY=...` in `~/.config/director/.env` (chmod 600).
- Optional: Node.js for Remotion/HyperFrames motion graphics; claude.ai connectors for Higgsfield and Descript.
- Fonts: the storytelling captions use Montserrat Black (free, Google Fonts); any installed font works via `--font`.

## What's inside
- `SKILL.md` — the director's workflow (onboarding → intake → playbook → checks → delivery)
- `reference/` — intake questions, playbooks per video type, craft rules, style menu, integrations, pitfalls
- `scripts/` — `build_story.py` (JSON-plan footage builder with zooms + marks), `captions.py`, `tts.py`, `transcribe.py`,
  `tighten.py`, `sheet.py` / `grid.py` / `checkmarks.py` (contact sheets), `profile.py`

Bring your own music, sound effects and footage — none are included.
