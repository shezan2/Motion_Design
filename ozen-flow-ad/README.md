# Ozen Flow ad

A 35-second ad for **Ozen Flow**, Ozen Digital's motion design studio. Rendered in Blender (Cycles), with type set in the brand font.

**The film: [`film/ozen-flow-ad-16x9.mp4`](film/ozen-flow-ad-16x9.mp4)** (1920 x 1080, 24 fps, 35 s). The nine-shot storyboard it was built from is in [`storyboard/index.html`](storyboard/index.html).

## The idea

The chrome star inside the Ö travels through the whole film. It starts as a dead grey shape on a post nobody stops for, wakes up, makes everything Ozen Flow makes, and ends as the logo.

## Where things come from

- Logo: `brand/ozen-mark.png` and `brand/ozen-title-logo.png` from ozendigital.co, traced to outlines by `tools/trace_logo.py`.
- Font: Geist, the website's font. Colours: the brand board's gradient, plus cobalt `#2748C0`, cream `#EFEEEA` and ink `#141414`.
- Services and the line "Bring your brand to life": the Ozen Flow page on ozendigital.co.
- The app interface in shot 4 is abstract and invented. It shows no numbers or client names.

## Sound

There is no music. The voice and every sound effect were generated with ElevenLabs.

- Voice: Laurel (Warm, Kind & Confident), `audio/voice/take_a.mp3`.
- Effects: `audio/sfx/`. `tools/mix.py` places them on the same beats that drive the picture.
- The voice is AI-made, so posts on Instagram need its AI label.

## Rebuild the film

Every beat, voice cue and on-screen line is in `tools/film.py`. Change it there and both picture and sound follow.

```bash
python blender/animate.py render/raw 1920 12 0 840           # about 2 hours on 4 cores as two runs side by side (OZ_THREADS=2); skips finished frames
python tools/comp.py cues x render/cues.json 1920 && node tools/type.mjs render/cues.json render/type
python tools/comp.py render/raw render/type render/picture.mp4 1920
python tools/mix.py render/audio
ffmpeg -i render/picture.mp4 -i render/audio/mix.wav -map 0:v -map 1:a -c:v libx264 -tune film -b:v 15M -maxrate 24M -bufsize 30M -c:a aac -b:a 320k -movflags +faststart film/ozen-flow-ad-16x9.mp4
```

## Rebuild the storyboard frames

Needs Python 3.13 with `bpy numpy scipy opencv-python-headless pillow potracer`, and Node with Playwright.

```bash
python tools/trace_logo.py && python tools/pillow_logo.py    # logo outlines and meshes
node tools/textures.mjs                                      # post and app textures
python tools/ad_textures.py                                  # gradient screens for shot 6
python blender/shots.py storyboard/raw 1600 32 1 2 3 4 5 6 7 8 9
python tools/backplates.py storyboard/raw storyboard/raw && node tools/frames.mjs
```
