# Integrations — Higgsfield, ElevenLabs, Descript, Blender (live)

The director decides when a service is used; the user doesn't have to name it. **Anything that costs credits or uploads
material: announce it in one sentence and wait for a yes** (unless the user said "go all the way" for exactly that step).
Bring every result back into the project (`<project>/assets/gen/` or `Clips/`) and note the source in the brief.

## Connection state (once per session, when needed)
| Service | How | Check |
|---|---|---|
| ElevenLabs | REST API, key in `$ELEVENLABS_API_KEY` or `~/.config/director/.env` | `curl -s -H "xi-api-key: …" https://api.elevenlabs.io/v1/voices` (free) |
| Higgsfield | claude.ai connector (tools `*Higgsfield*`) | only `authenticate`/`complete_authentication` visible → not logged in: call `authenticate`, give the user the link, then load the real tools (ToolSearch "higgsfield") and read their descriptions before use |
| Descript | claude.ai connector (tools `*Descript*`) | `get_drive_info` |
| Blender (live) | local MCP server `blender` (MCP for Blender, user-installed) + addon connected in Blender | tools `*blender*` present (ToolSearch "blender") → `get_scene_info`; setup and rules: `reference/blender.md` |
Write the state into the profile (`integrations`).

## Higgsfield — AI motion for motion design
**Use for:** footage that doesn't exist and would be too expensive to build — image-to-video from a still/asset, cinematic camera
moves over a subject, stylised B-roll for faceless/storytelling, hero shots for hooks, product shots, transition clips.
**Not for:** text, UI, captions, numbers, logos — those are built (Remotion/HyperFrames/ffmpeg) because they must be exact.
1. Shot list from the brief: per shot duration (beat + 0.5 s), camera move, subject, look (colour world), 9:16.
2. Start image (own asset, generated image or footage frame) — image-to-video keeps look and character more stable than text-only.
3. Show the shot list + cost note → approval → generate **2 variants per shot**, pick via contact sheet.
4. Download into the project, `ffprobe`, conform (`fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920`),
   then use like normal footage (it can go straight into `build_story.py` segments).
5. Check for artefacts (hands, faces, text in frame, flicker) on a 0.1 s sheet around every cut.
Layering: Higgsfield delivers motion; type, captions and marks go on top as their own layer.

## ElevenLabs — voice, transcription, SFX
| Task | Tool |
|---|---|
| Transcription with word times | `scripts/transcribe.py <file> <out.json> [lang]` (Scribe) |
| Voiceover | `scripts/tts.py <script.txt> <out.mp3> [voice]` — default voice + settings from the profile |
| Tighten + loudness | `scripts/tighten.py` |
| Sound effects | `scripts/sfx_gen.py <out> --prompt "…" --duration 0.6` = dry run with credit estimate (40 credits/s); `--send` after the yes: one request, no retry, never overwrites, provenance + trimmed `.hit.wav` |
No ElevenLabs? Voice: **Voicebox** (free, local, `scripts/voicebox.py`, `reference/voiceover.md` §7) · word times:
`transcribe.py --provider local` (faster-whisper) · SFX: `scripts/sfx_synth.py` or the user's sound library.
Approve the script before every TTS run; after it, transcribe and diff against the script (dropped or swapped words).

## Descript — hand-off and text-based editing
**Use for:** the user wants to keep editing in Descript, a teammate fixes things by text, quick filler/pause removal, a review
link, or a timeline export for Premiere/Resolve/Final Cut.
| Task | Tool |
|---|---|
| Find a project | `search_drive` |
| Upload footage/render | `import_media` (local file: `content_type` + `file_size`, then PUT the bytes to `upload_url`) |
| Let Descript edit | `prompt_project_agent` (Descript's agent "Underlord": remove fillers, shorten pauses, captions, stock) — check the result |
| Review link / download | `publish_project` (show the links) |
| Transcript / subtitles | `export_transcript` (txt, md, srt …) |
| Timeline for an NLE | `export_timeline` (FCPXML, Premiere XML, Resolve XML, EDL, AAF) → `wait_for_job` → show the link |
| Built motion MP4 in | `import-claude-motion-from-url` |
Descript is a hand-off, not the source of truth — the local build (plan.json, Remotion project) stays the master.
Upload only after a short announcement ("uploading X to Descript").
