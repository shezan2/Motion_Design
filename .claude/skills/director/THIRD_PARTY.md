# Third-party notices

Director does not bundle third-party software. It calls tools the user installs separately:

| Tool | Licence | Note |
|---|---|---|
| Remotion | Remotion License | free for individuals and small companies; companies above the free tier need a paid licence (remotion.dev/license) |
| ffmpeg | LGPL/GPL | installed by the user |
| Blender | GPL | optional, installed by the user |
| Python packages (numpy, opencv-python, …) | BSD/MIT/Apache | installed by the user |
| ElevenLabs, Higgsfield, other APIs | provider terms | user's own account and API key |

Bundled test material (if present): Tears of Steel and Big Buck Bunny excerpts — (CC) Blender Foundation, CC BY 3.0.

- Fontsource API / CDN (api.fontsource.org, cdn.jsdelivr.net/fontsource) and Google Fonts metadata are queried by `scripts/fonts.py` at runtime; no font files are bundled. Fetched fonts keep their own licence (OFL-1.1 / Apache-2.0) in LICENSE.txt next to the files.
- Starters pin Remotion 4.0.535 and puppeteer-core 25.13.0 (installed by the user via npm). Remotion's licence applies (see above).

## Companion skills (not bundled)
`companions.json` lists third-party skills that `scripts/companions.py` can install on the user's request. None of their code
ships with director: each is downloaded from its author's repository at a pinned commit, keeps its own LICENSE, and is used
under the author's terms. Director does not claim them as its own work.

| Skill | Author | Licence | Commercial use |
|---|---|---|---|
| gbro-collage-broll | 狗哥笔记 (github.com/pyang5166) | MIT | yes |
| claude-animation-base | John Heibel (github.com/JohnHeibel) | MIT | yes — its sample character Clawd is Anthropic's trademark, not for commercial use |
| lemo-opuscar | LemoLab (github.com/lemomo-ai) | MIT (code), CC BY 4.0 (demo films, credit required) | yes |
| onetake | Patrick (github.com/feitangyuan) | PolyForm Noncommercial 1.0.0 | **no** — commercial licence from the author |
| anatomy | Ryan (github.com/wheresryan22) | MIT | yes |
| vox-director | Alisa Qian (github.com/Alisa0808) | MIT | yes |
| vox-editorial | Jared Cassoutt (github.com/jaredcassoutt), portions Kingsley | MIT | yes |
| vox-explainer | HeyGen HyperFrames community (github.com/heygen-com) | Apache-2.0 | yes |

`templates/companions/claude-animation-base/SKILL.md` is a wrapper written for director (that repo has no SKILL.md).
