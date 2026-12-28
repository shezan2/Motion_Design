# The loading bar

A 12 second vertical loop: "If we made loading bars." Liquid chrome fills a glass tube, gets stuck at 99%, then the glass shatters, the metal becomes the Ö, and everything rewinds. Sound effects only.

- `bar.py`: the motion (number, spring-driven liquid front, cameras), the liquid as a field, the glass tube and its broken pieces, light. Borrows lights, tone and the logo form from `../ozen-six-materials/scene.py`.
- `render.py`: one PNG per frame, resumable. `labels.js`: numbers and captions. `sound.py`: effects, timed from the same motion. `finish.py`: puts it together.
- `run.sh WORKDIR PYTHON SHAPES.npz` does all of it. `SHAPES.npz` comes from `../ozen-six-materials/shapes.py`.

**2026 edition:** `YEAR=1 python finish.py FRAMES LABELS SOUND.wav out/ozen-loading-bar-2026.mp4` puts the months under the number and "Hello, 2027." at the end. Same frames, no re-render.

**Spectra edition:** `LOOK=spectra BG=black` (or `white`) for `render.py`, into a new folder: the liquid and the logo get a heat-map skin whose colour follows the way each surface faces, on a plain set. Finish with `YEAR=1 INK=white` (`INK=dark` on white).
