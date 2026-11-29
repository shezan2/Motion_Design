# Pitfalls that fail silently

| Symptom | Cause | Fix |
|---|---|---|
| Zoom lands in the top-left corner | `scale=…:eval=frame` + `crop` can't follow a changing input size | `zoompan` with `d=1`, time variable `it`, x/y in unzoomed input coords (`cx - iw/zoom/2`), clamp to `[0, iw-iw/zoom]`; upscale 2× first against jitter |
| Mix louder instead of limited | `alimiter` default `level=1` adds make-up gain | `alimiter=limit=0.8:level=0` |
| TTS voice too quiet, mix ≈ −22 LUFS | ElevenLabs files arrive around −27 LUFS | lift voice to −14.5 LUFS before mixing (`tighten.py`) |
| Long pause still in the output | Scribe doesn't reliably mark long pauses as `spacing`, sometimes merges attempts | compute gaps from word boundaries; check with `silencedetect` |
| Portrait video squashed on sheets | `rotation=-90` metadata | read rotation, scale with the true aspect |
| Lip sync drifts over a concat | `-ss/-t` rounds video up to whole frames, audio is exact | frame-exact durations (n/fps), `-frames:v n`, pad audio to the same length, PCM in intermediates |
| `-frames:v` cuts the audio short | it stops the whole output | cut audio separately, then mux |
| Job list in `while read` gets eaten | ffmpeg reads stdin | `ffmpeg -nostdin …` or read the list from another fd |
| No text burned in | this ffmpeg lacks drawtext/libass (`profile.py check`) | render captions/text as PNG sequences and overlay (`captions.py`) |
| Overlay is a solid black box | alpha lost somewhere in the chain — but note: ffprobe ALWAYS reports `yuv420p` for VP9-with-alpha (alpha travels as side data, tag `alpha_mode=1`), so that is not proof | decode with `-c:v libvpx-vp9` and check the alpha of a frame; PNG sequences or ProRes 4444 are the safe carriers |
| Arrow points into nothing at the end | camera pans, mark outlives the motif | shorter marks; check end frame of every mark window; track |
| Tracker jumps to the wrong object | fast motion / hand-overs | hand keyframes (`keys`) every 0.125 s |
| Remotion SFX ~2 frames late | `<Audio>` inside `<Sequence>` latency | mix to one WAV and mux with ffmpeg, or `latency_frames` in cues.json; `sfx_sync.py` reports it |
| Remotion font silently falls back, or render dies with a font delayRender timeout | font not loaded; custom delayRender loaders can time out under concurrent rendering / restarted worker tabs | plain `@font-face` with `font-display: block` or fonts embedded as base64 in the bundle; check a still |
| Caption ends too early | old duration passed to the caption renderer | always pass the exact rawcut duration from `ffprobe` |
| Ducked music ends ~50 ms early | `sidechaincompress` drops the last audio frame | pad + trim the ducked stem to the exact length (mix.py does) |
| Slow Remotion moves stutter | `top`/`left` snap to whole pixels | move with `transform` (sub-pixel) |
| OpenCV 5 `phaseCorrelate` with a window | overwrites its input arrays | pass copies |

## Silent ffmpeg / render traps (from earlier builds)
- `-t` belongs before `-i` when it limits an input; after it, it limits the output.
- Overlays: `setpts=PTS-STARTPTS` on BOTH inputs, otherwise a 1–2 frame flash at the start.
- Check the real exit code — piping through `tail` hides failures.
- 2-fps contact sheets miss 1-frame flashes: check per-frame difference across every cut.
- Parallel chunk renders: stagger the starts (port collisions), join with `concat -c copy`, re-render only changed ranges.
- 3D text via TTFLoader comes out ×0.72 in size; its origin is the baseline left.
