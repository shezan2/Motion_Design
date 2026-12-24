# intelli8 Body Composition Scale: "One number, two stories"

A 36 s product film (16:9, sound effects only, no music). **Status: finished.**

- `out/intelli8-ad.mp4`: the film, 1920×1080, 25 fps.
- `out/intelli8-ad-spec.mp4`: the same film; its end card adds "Spec ad. Not affiliated with intelli8." Use this one without the brand's permission.
- `out/intelli8-sfx.wav`: the sound effects alone.

## Files


- `storyboard/storyboard-v2.jpg`: the approved board. Source: `storyboard.html` and `frames.html`.
- `blender/model.py`: the scale, ribbon and body figure, built to the measurements of the product photos on intelli8.ai. The two long contacts under the hand bar follow a photo of the real unit.
- `blender/make_textures.py`: rebuilds the glass face and display as sharp artwork.
- `blender/storyboard_stills.py`: renders frames 1–5. `check_model.py` renders the model at the two product-photo angles.
- `assets/site/`: product photos, app screens and logos from intelli8.ai. `assets/fonts/`: Manrope (OFL).

- `blender/film.py`: shots 1–5 (0–23 s), rendered at 1600×900. `blender/sprite.py`: the figure on transparency for the phone handover.
- `film/film.html`: captions, phone, chart, logo and end card. `render.cjs` captures it, `sfx.py` makes the sound, `assemble.py` builds the MP4.

On-screen numbers are the demo figures shown in intelli8's own app screens.

```
pip install bpy pillow numpy opencv-python-headless     # Python 3.13
python blender/make_textures.py
python blender/storyboard_stills.py storyboard/frames 1,2,3,4,5 1280 24

# Film (about 22 s per 3D frame with two running on 4 CPU cores; finished frames are skipped)
(cd blender && python film.py /abs/final 1600 14 0:575:1)
node film/render.cjs /abs/ui 0 569 1 1 "dir=/abs/final"
node film/render.cjs /abs/ui 569 581 1 32 "dir=/abs/final"    # fast light-circle transition
node film/render.cjs /abs/ui 581 647 1 6 "dir=/abs/final"
node film/render.cjs /abs/ui 647 667 1 16 "dir=/abs/final"    # fast screen push
node film/render.cjs /abs/ui 667 900 1 6 "dir=/abs/final"
node film/render.cjs /abs/ui_spec 855 900 1 6 "dir=/abs/final&spec=1"
python film/sfx.py /abs/sfx.wav
python film/assemble.py /abs/ui /abs/sfx.wav out/intelli8-ad.mp4
python film/assemble.py /abs/ui /abs/sfx.wav out/intelli8-ad-spec.mp4 /abs/ui_spec
```
`blender/kit.py` and `tracks.py` come from the saas-animation skill.
