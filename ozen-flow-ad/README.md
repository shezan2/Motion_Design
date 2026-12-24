# Ozen Flow ad

A 35-second ad for **Ozen Flow**, Ozen Digital's motion design studio. Rendered in Blender (Cycles), with type set in the brand font.

**Status: storyboard, waiting for approval.** No animation has been rendered yet.

Open [`storyboard/index.html`](storyboard/index.html) for the nine shots.

## The idea

The chrome star inside the Ö travels through the whole film. It starts as a dead grey shape on a post nobody stops for, wakes up, makes everything Ozen Flow makes, and ends as the logo.

## Where things come from

- Logo: `brand/ozen-mark.png` and `brand/ozen-title-logo.png` from ozendigital.co, traced to outlines by `tools/trace_logo.py`.
- Font: Geist, the website's font. Colours: the brand board's gradient, plus cobalt `#2748C0`, cream `#EFEEEA` and ink `#141414`.
- Services and the line "Bring your brand to life": the Ozen Flow page on ozendigital.co.
- The app interface in shot 4 is abstract and invented. It shows no numbers or client names.

## Rebuild the storyboard frames

Needs Python 3.13 with `bpy numpy scipy opencv-python-headless pillow potracer`, and Node with Playwright.

```bash
python tools/trace_logo.py && python tools/pillow_logo.py    # logo outlines and meshes
node tools/textures.mjs                                      # post and app textures
python tools/ad_textures.py                                  # gradient screens for shot 6
python blender/shots.py storyboard/raw 1600 32 1 2 3 4 5 6 7 8 9
python tools/backplates.py storyboard/raw storyboard/raw && node tools/frames.mjs
```
