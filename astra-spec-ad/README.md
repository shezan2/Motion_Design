# GPT-6.3 Astra spec ad

36 s, 1920x1080, 24 fps, sound effects only (no music). Unofficial spec work, not affiliated with OpenAI.

**Watch:** [`gpt-6.3-astra-spec-ad.mp4`](gpt-6.3-astra-spec-ad.mp4). Storyboard: `storyboard.png`.

| Time | Shot |
| --- | --- |
| 0-4 s | A blue star lights the rim of a dark sphere |
| 4-9 s | "Tell it." The rim breaks into voice bars |
| 9-14.5 s | "Show it." The bars become a lens, the iris opens on a vase |
| 14.5-18.6 s | The voice memo and clip land in a prompt box |
| 18.6-25 s | "Leave it." Blocks build a wall overnight |
| 25-31 s | "Wake up to it." The wall becomes a finished shop page |
| 31-36 s | Name card |

## Rebuild

1. `film.py` renders the 3D scenes in Blender (Python module `bpy`, Cycles). `render_all.sh 1` renders both takes into `plates/A` and `plates/B`; it expects the Python environment at `../bl` and can be stopped and resumed. On 4 CPU cores it takes about 4 hours.
2. `node shoot.cjs all frames 4` puts type and interface (`film.html`) over the 3D frames and writes 864 PNGs.
3. `python check_film.py frames` looks for jumps and frozen frames.
4. `cues.py` lists the sound cues; `sfx.wav` is the finished mix (made with the saas-animation skill's `mix.py`).
5. `ffmpeg -framerate 24 -i frames/%04d.png -i sfx.wav -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart out.mp4`

The 3D frames are not stored here. Sounds and the voice memo were generated with ElevenLabs.
