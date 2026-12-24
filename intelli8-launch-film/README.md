# intelli8 Body Composition Scale: "One number, two stories"

A 36 s product film (16:9, sound effects only, no music). **Status: storyboard v2, waiting for approval. The animation is not rendered yet.**

- `storyboard/storyboard-v2.jpg`: the board to review. Source: `storyboard.html` and `frames.html`.
- `blender/model.py`: the scale, ribbon and body figure, built to the measurements of the product photos on intelli8.ai. The two long contacts under the hand bar follow a photo of the real unit.
- `blender/make_textures.py`: rebuilds the glass face and display as sharp artwork.
- `blender/storyboard_stills.py`: renders frames 1–5. `check_model.py` renders the model at the two product-photo angles.
- `assets/site/`: product photos, app screens and logos from intelli8.ai. `assets/fonts/`: Manrope (OFL).

On-screen numbers are the demo figures shown in intelli8's own app screens.

```
pip install bpy pillow numpy opencv-python-headless     # Python 3.13
python blender/make_textures.py
python blender/storyboard_stills.py storyboard/frames 1,2,3,4,5 1280 24
```
`blender/kit.py` and `tracks.py` come from the saas-animation skill.
