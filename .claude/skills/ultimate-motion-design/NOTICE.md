# NOTICE: what is inside and under which terms

**Short version.** This is a private, merged skill for one person. It contains **Director**, which is licensed to a single
user (Timeline LLC, licence `SHOP-2026-01`, full text in `LICENSE.md`). That licence lets the buyer use Director for unlimited
personal and client projects, sell the videos made with it, and keep private modified versions for their own use (§2.1-2.4,
§2.6). It does **not** allow sharing, uploading, publishing, reselling or rebranding Director or any modified or bundled
version (§3.1-3.2), and every further person needs their own licence (§1). So: keep this skill private to the licensee; do
not publish it, put it in a shared workspace or team skill library, or give it to colleagues. The videos you make are yours.

## Parts
| Part | Where | Owner | Terms |
|---|---|---|---|
| Director | `scripts/` (all but `look.py`, `ref_breakdown.py`), `library/`, `templates/`, `schema/`, `reference/*.md` and `reference/*.json` at the top level, `companions.json`, `LICENSE.md`, `THIRD_PARTY.md`, the workflow sections of `SKILL.md` | Timeline LLC (Tim Lehmann) | Director Software Licence (Single User), `LICENSE.md`; third-party tools it calls: `THIRD_PARTY.md` |
| Ozen house playbook | `reference/ozen/`, `BRIEF.md`, `scripts/ref_breakdown.py`, the studio and look sections of `SKILL.md` | Ozen Digital | own work |
| look.py | `scripts/look.py` | Tejas Makwana (motionmaxxing) | Apache-2.0, `scripts/LICENSE-look.txt`; unchanged |
| Engine and FX guides | `reference/engines/`, `reference/fx/` | written for this bundle | own work summarising the vendor skills in our own words, with short snippets and pointers under the vendors' licences |
| HyperFrames registry index | `reference/fx/hyperframes-registry.md` | metadata from heygen-com/hyperframes | Apache-2.0; the registry code itself is not included |
| Vendored skills | `vendor/<name>/` | their authors | each folder's own `LICENSE*` and `SOURCE.md` (repository, commit, what was copied, what changed) |
| Bundled sound effects (318) | `vendor/barty-motion-graphics/sound-effects/sfx/`, `vendor/brag/brag/assets/sfx/` | Kenney and Freesound authors | CC0 1.0 (`sound-effects/LICENSES.md`, `assets/sfx/sfx-analysis.md`); `_licence.json` tags added for `sfx_catalog.py` |

## Vendored GitHub skills
The top 20 motion-design skill repositories by stars (fetched 2026-12-01; only real agent skills about motion design or FX
with a licence that allows use), plus an FX pack of 7 dedicated effect skills:

| # | Repository | Stars | Licence | Folder |
|---|---|---|---|---|
| 1 | [nexu-io/open-design](https://github.com/nexu-io/open-design) | 110,414 | Apache-2.0 | `vendor/open-design-motion/` |
| 2 | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 93,430 | Apache-2.0 | `vendor/hyperframes/` |
| 3 | [browser-use/video-use](https://github.com/browser-use/video-use) | 31,771 | MIT | `vendor/video-use/` |
| 4 | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | 23,835 | Apache-2.0 | `vendor/video-shotcraft/` |
| 5 | [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) | 23,267 | MIT code; per-file licences in LICENSE + REUSE.toml | `vendor/lemo-opuscar/` |
| 6 | [latent-spaces/brag](https://github.com/latent-spaces/brag) | 23,026 | MIT (SFX: Kenney CC0; music excluded) | `vendor/brag/` |
| 7 | [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | 19,341 | MIT | `vendor/gsap/` |
| 8 | [remotion-dev/skills](https://github.com/remotion-dev/skills) | 8,477 | no licence file (c) Remotion; private use only | `vendor/remotion/` |
| 9 | [alchaincyf/huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion) | 8,018 | MIT | `vendor/huashu-art-motion/` |
| 10 | [diffusionstudio/lottie](https://github.com/diffusionstudio/lottie) | 5,848 | MIT | `vendor/text-to-lottie/` |
| 11 | [CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) | 4,608 | MIT | `vendor/threejs/` |
| 12 | [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | 3,985 | MIT | `vendor/lottiefiles-motion-design/` |
| 13 | [nateherkai/herk-edit-kit](https://github.com/nateherkai/herk-edit-kit) | 3,295 | MIT | `vendor/herk-edit-kit/` |
| 14 | [oil-oil/oil-motion](https://github.com/oil-oil/oil-motion) | 3,109 | MIT | `vendor/oil-motion/` |
| 15 | [nolangz/pixel2motion](https://github.com/nolangz/pixel2motion) | 2,741 | MIT | `vendor/pixel2motion/` |
| 16 | [Tejashmakwana/motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) | 1,934 | Apache-2.0 (see NOTICE) | `vendor/motionmaxxing/` |
| 17 | [kylezantos/design-motion-principles](https://github.com/kylezantos/design-motion-principles) | 1,676 | MIT | `vendor/design-motion-principles/` |
| 18 | [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics) | 1,621 | MIT (SFX CC0, Geist OFL, Lucide ISC) | `vendor/barty-motion-graphics/` |
| 19 | [adithya-s-k/manim_skill](https://github.com/adithya-s-k/manim_skill) | 1,390 | MIT | `vendor/manim/` |
| 20 | [charlie947/motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) | 868 | MIT | `vendor/charlie-motion-graphics/` |
| - | [iart-ai/webgl-animation-skills](https://github.com/iart-ai/webgl-animation-skills) | 74 | MIT | `vendor/fx-webgl/` |
| - | [iart-ai/web-animation-skills](https://github.com/iart-ai/web-animation-skills) | 124 | MIT | `vendor/fx-web-animation/` |
| - | [iart-ai/kinetic-typography-skills](https://github.com/iart-ai/kinetic-typography-skills) | 42 | MIT | `vendor/fx-kinetic-type/` |
| - | [anthropics/skills](https://github.com/anthropics/skills) | 202,841 | Apache-2.0 (LICENSE.txt per skill) | `vendor/fx-generative/` |
| - | [heygen-com/hyperframes-community-skills](https://github.com/heygen-com/hyperframes-community-skills) | 309 | Apache-2.0 | `vendor/hyperframes-community/` |
| - | [kanaworksai-hue/effekseer-vfx-skill](https://github.com/kanaworksai-hue/effekseer-vfx-skill) | 193 | MIT | `vendor/effekseer-vfx/` |
| - | [pedronauck/skills](https://github.com/pedronauck/skills) | 660 | MIT | `vendor/promo-video/` |

Caveats:
- **remotion-dev/skills** has no licence file (all rights reserved by default). It is included only as a private local copy
  for the licensee's own use, the same as installing it with `npx skills add remotion-dev/skills`; do not redistribute it.
  Remotion itself needs a paid company licence above its free tier (`vendor/remotion/remotion-license/`).
- **lemo-opuscar** licenses file by file (`vendor/lemo-opuscar/LICENSE`, `REUSE.toml`): code MIT; its Markdown (including the
  vendored GUIDE.md) CC BY-NC 4.0 with an extra permission to use it for your own and client films, but not to
  redistribute or sell it; demo films CC BY 4.0 with credit. Its setup script downloads the newest style library; check the
  licence of any downloaded asset before it goes into client work.
- **Apache-2.0 folders** (hyperframes, open-design-motion, video-shotcraft, motionmaxxing, hyperframes-community,
  fx-generative): modified only by renaming `SKILL.md` to `GUIDE.md` and updating references to it, as stated in each
  `SOURCE.md` (Apache-2.0 §4(b)); motionmaxxing's `NOTICE` is kept.
- Left out on purpose: heavy media (video, images, fonts, music), tests, **brag's music** (CC BY 4.0, needs a credit line),
  **manim_skill's ManimGL best practices** (CC BY-NC-SA 4.0, noncommercial), open-design's ~40 **AI-video prompt templates**
  (paid generation, some imitating protected styles), hyperframes-community's **duo** (missing plate
  image, meme/parody material),
  the 76 MB HyperFrames registry code, **OpenMontage** (AGPL-3.0), and noncommercial **onetake** (Director companion only).
- Third-party libraries inside `vendor/` (Director's `THIRD_PARTY.md` covers Director only): GSAP core 3.12.5
  (`gsap.min.js` in `vendor/motionmaxxing/runtime/vendor/` and four `vendor/open-design-motion/examples/*/assets/`), under
  GreenSock's own Standard (no-charge) licence, not MIT; three.js (`vendor/huashu-art-motion/scripts/engine/lib/three.min.js`,
  MIT, licence beside it). No GSAP plugins are bundled: SplitText, MorphSVG and the rest are installed per project with
  the user's yes (`reference/engines/gsap.md`).
- Fonts are not bundled (font files were filtered out; their OFL texts remain where they were). Fetched fonts keep their
  own licence (`THIRD_PARTY.md`).

## Changes made when merging
- Director: `SKILL.md` rewritten as the merged router (all Director workflow rules kept); `README.md` replaced; the nested
  companion wrapper renamed `templates/companions/claude-animation-base/SKILL.md.tmpl` and its path in `companions.json`
  updated (an uploadable skill may contain only one `SKILL.md`). Three readers of the beat file now also accept the
  `start_s` / `start_f` keys that `beats.py build` writes (`scripts/preview.py`, `templates/remotion-starter/src/lib/beats.ts`,
  `templates/html-starter/lib/runtime.js`); before, copying `edit/beats.json` into a starter produced NaN beats and blank
  frames without an error. Old-style files read as before. `templates/html-starter/render.mjs` also passes
  `--enable-unsafe-swiftshader` so WebGL scenes don't render black on machines without a GPU, converts frames to YUV with
  the BT.709 matrix and tags the stream (before, players showed brand colours shifted, e.g. #2F6BFF as #266CFF), and
  finds an already installed Playwright through a CommonJS fallback. `scripts/assets.py` skips the `preview/` and
  `logs/` folders the skill's own checks write into (they made `assets.py verify` fail on its own reports). `scripts/beats.py build` no
  longer requires `--words`: a film without voice builds from cues timed by `at_s` plus `--duration` or `--audio` (word-
  timed builds work as before). `reference/intake.md`, `onboarding.md` and `hosts.md` say `/ultimate-motion-design` instead
  of `/director`. New: `reference/house-rule-conflicts.md`. No other Director script or reference file changed. In the library, two self-generated test clips (`library/test-material/generated/motion_pattern_9x16_60fps.mp4`, `pauses_0.8s_2.3s.wav`, 4.1 MB) were replaced by `library/test-material/make_generated.sh`, which recreates them with ffmpeg, and their `manifest.json` entries say so.
  `LICENSE.md` and `THIRD_PARTY.md` are unchanged.
- Ozen: `references/` moved to `reference/ozen/`; the original SKILL.md kept as `reference/ozen/ozen-skill-original.md`
  (marked historical); `STATE.md` mentions mapped to Director's project memory; new verdicts go to the lessons system;
  `scripts/ref_breakdown.py` now exits with a one-line error (no traceback) on a missing or unreadable input, which
  Director's self-test requires of every script.
- New: `reference/engines/`, `reference/fx/`, `vendor/` with `INDEX.md`, `scripts/srt.py` (the `.srt` file Ozen delivers with
  voiced films, from the tightened word times), this NOTICE, `README.md`.
