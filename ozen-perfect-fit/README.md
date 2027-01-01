# The perfect fit
A 10-second vertical loop for Ozen Flow: the chrome logo sinks into a block cut to its exact shape and seals the light in.
- `fit.py OUTDIR FONT.ttf METAL.npz`: storyboard stills (`SHAPES=shapes.npz` from `../ozen-six-materials/shapes.py`, `METAL.npz` from `../ozen-flow-launch/film/metal/mesh.py`, font = Geist Medium). Needs shapely.
- `storyboard/`: `captions.js STILLS OUT` adds the words; `index.html` is the page.
- `beats.py` holds every timing. `anim.py OUT FONT METAL` renders the 300 frames (resumes where it left off; `GPU=1` uses an NVIDIA card), `sound.py OUT.wav` makes the effects, `labels.js DIR` the words, `finish.py FRAMES DIR SOUND.wav OUT.mp4` puts them together.
