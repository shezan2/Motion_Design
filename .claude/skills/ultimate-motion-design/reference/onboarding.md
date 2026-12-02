# Onboarding — first run

Goal: in under two minutes the director knows who it works for, where their material lives and which services are connected.
Use `AskUserQuestion`; everything not asked gets a sensible default that the user can change later ("change my setup").

The director is for everyone — a solo creator, an agency, a company, a teacher, someone making one birthday video. So the
first run asks almost nothing and never assumes social media, a channel or a niche.

## Round A — two questions (one AskUserQuestion call)
1. **Language** — the language the user wrote in (Recommended) + English + "Other". It is only the fallback: every
   reply follows the language of the user's current message.
2. **How should I work?** — Show you the key steps (idea, design, preview) (Recommended) · Only show the finished video ·
   Ask me a lot.
Then straight to "What are we making?" (`intake.md` Step 1). No question about what they usually make, platforms, channels
or brands: those come from the projects themselves.

## Round B — learned on first use, not asked up front
Ask for a thing only the first time a project needs it, in one plain sentence, and store it in the profile:
- a project folder (first project; default `~/Videos/director`),
- music / sound-effect / font folders (first time a video needs music, SFX or a brand font; else use the free built-ins),
- a recurring brand or client (only when the user names one: colours, fonts, logo, caption style → `brands` in the profile;
  a later "for <brand>" loads it).
Verify every folder exists (`ls`); list what was found (e.g. "12 music files, 340 SFX") instead of trusting the answer.

## Round C — services, only when a project needs one
Run `python3 "<skill>/scripts/profile.py" check` and report the result in plain words. Then, only for what the user wants:
- **ElevenLabs** (voice, transcription, SFX): ask them to put the key in `~/.config/director/.env` as `ELEVENLABS_API_KEY=...`
  themselves (or `export` it). Never ask them to paste the key into chat; if they do, write it to the file with `chmod 600`
  and don't repeat it. Test with `GET /v1/voices` (free) and list their voices; ask which is the default narrator and the
  voice settings they like (or keep ElevenLabs defaults).
- **Higgsfield** / **Descript**: these are claude.ai connectors. If tools named `*Higgsfield*` / `*Descript*` exist, call their
  `authenticate` (if only that is visible) and give the user the login link; otherwise tell them to add the connector in
  claude.ai settings. Mark the state in the profile.
- **Figma** (optional, offered once): "I can build designs in Figma that you edit by hand; I read your changes back and build
  them." Yes → connect (Figma connector/plugin, `authenticate` if listed) and store it as a `preference` lesson.
- **Companion skills** (optional): run `scripts/companions.py list`, show the user the list with author and licence, ask
  which looks they want (multiSelect). Install only those, each after a dry run; noncommercial ones only with an explicit
  "noncommercial only" warning and their yes. They can add more later ("install the collage skill").
- **Engines**: ffmpeg is required. Missing drawtext/libass is fine (captions are rendered as PNG overlays). OpenCV enables
  tracked marks (`pip install opencv-python` — ask first). Node enables Remotion/HyperFrames.

## Profile — `~/.config/director/profile.json`
```json
{
  "language": "en",
  "work_mode": "checkpoints",
  "project_root": "/path/to/videos",
  "brands": [
    {"name": "Acme", "folder": "/path/to/videos/Acme", "captions": "bold white", "colors": "#0B0E17 + #FF7A2F",
     "fonts": "Inter Display Bold", "logo": "/path/to/acme_logo.svg", "music": [], "brand_skill": null, "notes": ""}
  ],
  "libraries": {"music_dirs": ["/path/to/music"], "sfx_dir": "/path/to/sfx", "fonts_dir": null, "arrows_dir": null,
                "sfx": {"mark": "/path/to/sfx/ting.wav", "mark_trim": 0.0, "drama": "/path/to/sfx/boom.wav"}},
  "voices": [{"name": "Narrator", "id": "voice_id", "default": true,
              "settings": {"model_id": "eleven_multilingual_v2", "stability": 0.5, "similarity_boost": 0.75,
                           "style": 0.0, "use_speaker_boost": true, "speed": 1.0}}],
  "integrations": {"elevenlabs": true, "higgsfield": "not_connected", "descript": "connected"},
  "engines": {"ffmpeg": true, "drawtext": false, "opencv": true, "remotion": false, "hyperframes": false},
  "house_rules": []
}
```
`house_rules` stays empty: lasting feedback goes into `scripts/lessons.py add` (typed, with why, scope and a check; see SKILL.md
§0, "The user's lessons") and you tell the user you saved it. Old profiles with house rules: `lessons.py import-house-rules` once.

Finish onboarding in one line ("Set up: German, I show you idea, design and preview.") and go straight to
"What are we making?". Old profiles with `channels` keep working: they are read as `brands`.

## Trying the director as a new user
The profile and lessons live in `$DIRECTOR_HOME` (default `~/.config/director`). To see exactly what a buyer sees, start a
session with an empty home, e.g. `DIRECTOR_HOME=/tmp/director-fresh claude`, then `/ultimate-motion-design`. Your own profile and lessons
stay untouched.
