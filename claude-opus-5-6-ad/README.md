# One sentence. (Claude Opus 5.6 spec ad)

A 36 second, 16:9 clay-model film built in Blender from code. No music, no voiceover, no AI image or video model. The sound effects are generated with ElevenLabs.
**Status: storyboard approved, 720p preview ready (`video/opus-5-6-ad-720p.mp4`). 1080p final waits for notes.**

Spec ad. Not affiliated with Anthropic. "Claude" and the Claude mark belong to Anthropic. Don't publish it as official or run it as paid advertising without permission.

| File | What it is |
| --- | --- |
| `storyboard.png` | The numbered board to approve or give notes on (`storyboard.html` is the source) |
| `scene.py` | The whole film as one Blender scene. All beat times are in one block at the top |
| `titles.py` | On-screen lines, timing and type |
| `chart.py` | Draws the report page in shot 4. The figures are abstract marks, not real data |
| `sounds/` | ElevenLabs sound effects: clay, wood, stone, paper, sea |
| `cues.py`, `mix.py`, `sound.sh` | Places the sounds from the beat times in `scene.py` and mixes them |
| `finish.py` | Titles, encode and sound over the rendered poses |
| `kit.py`, `tracks.py`, `mix.py` | Helpers from the saas-animation skill |
| `assets/`, `fonts/` | Claude mark and wordmark (vector, from `@lobehub/icons-static-svg`), Newsreader (OFL) |

Check frames: `pip install bpy svgelements pillow numpy`, then `python scene.py -- render/test 1280 20 3.6 14.6 29.8`.

The clay is posed 12 times a second, like stop motion. Render the poses with `scene.py` at t = 0, 1/12, 2/12 ... 33.667 (write the times with at least 6 decimals), then `./sound.sh sound.wav` and `python finish.py <poses folder> sound.wav out`.

## Where the claims come from

The lines paraphrase [Anthropic's Opus 5.6 announcement](https://www.anthropic.com/news/claude-opus-5-6): better vision and spatial awareness, better at reading dense charts and documents, more checking of its own work, and long runs from a single prompt. No benchmark numbers are used.
