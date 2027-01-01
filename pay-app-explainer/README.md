# Pay app explainer

A 3:52 vertical film (1080x1920, 30 fps) that explains the construction subcontractor brief to someone who knows neither construction nor AI, plus a page with the film and a glossary of every term.

- `final/pay-app-explainer.mp4`: the film. Captions are part of the picture; sound is effects only.
- `page/index.html`: film and glossary page (expects the mp4 and `cover.jpg` beside it).
- `html/script.js`: every caption and definition. Timing follows reading length.
- `html/ch/ch1.js` to `ch6.js`: one picture file per chapter. `html/kit.js` holds the shared form, colours and motion curves.

Build: `PY=python3 tools/build.sh [voice.wav]` (needs Node with Playwright, ffmpeg, and Python with numpy, scipy, pyloudnorm).
To add a voiceover, give phrases in `script.js` a `dur` that matches the recording; the pictures and sounds follow.
