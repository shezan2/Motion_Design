# Ozen Flow launch film: final build

Two looks (chrome logo, plain logo), each in 1920×1080 and 1080×1920. 41 s, 30 fps, voice and sound effects, no music.

1. `render.js` draws the storyboard timeline (`../storyboard/film.js`) at final quality: many passes per frame, averaged in linear light, for true motion blur, lens blur on the close-ups and fresh grain. `node render.js --look metal|flat --size 1920x1080 --out x.mp4 --from 0 --to 1230`, or `--still 168,381` for single frames.
2. `queue.sh OUT 1920x1080 wide` and `queue.sh OUT 1080x1920 tall` render both looks in resumable sections and join them.
3. `voice.py` cuts `audio/voice_raw.mp3` (ElevenLabs, voice "Carol") into lines and places them. `sfx.py` synthesises every effect and mixes the voice in.

4. The metal is ray-traced in Blender Cycles (`metal/`): `mesh.py` turns the logo into polished solids, `calls.js` lists where the film puts each piece, `trace.py` shoots them in a physical light studio, and `render.js --metal DIR --calls FILE` builds them into the film. `metal/run.sh WORKDIR PYTHON` does all of it and can be stopped and resumed. The Python needs bpy, numpy, scipy, scikit-image and pillow.
5. `finish.sh` adds the sound and makes a lighter copy for sharing.

`logo3d.py` is an early Blender test and is not used in the film.

The voice is AI-made, so an Instagram post needs Instagram's AI label.
