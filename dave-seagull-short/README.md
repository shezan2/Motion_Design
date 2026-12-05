# Dave Got Paid in Seagull: how to make it

The script, cast, sets and shot plan are in [SCRIPT.md](SCRIPT.md). This page covers how to build and render the film on a Mac.

Render on the Mac, not in a cloud session: the skill draws every frame on the graphics card, and cloud machines have none (minutes on a recent Mac, hours in the cloud).

## 1. Install the skill

```bash
git clone https://github.com/mromidev/claude-animated-shorts.git ~/.claude/skills/cartoon-3d-short
```

You also need Node, Python 3 (with `numpy` and `scipy`) and ffmpeg: `brew install node python ffmpeg`, then `pip3 install numpy scipy`.

## 2. Start a local Claude Code session

In the Claude desktop app, start a **Claude Code** session that runs **locally**, in this repository's folder, then paste:

> Use the cartoon-3d-short skill to make the short in `dave-seagull-short/SCRIPT.md`. Create a new Remotion project in `dave-seagull-short/` for it. Follow SCRIPT.md for the story, cast, sets, shot plan and captions (captions ON, one word at a time). Start with the 10-second test described at the end of SCRIPT.md, using a placeholder voice, and show me the frames and the render time before going further.

## 3. Things to know

- **Disk space.** Every Remotion bundle copies the project's `public/` folder into a temp folder and never deletes it. The skill's author filled 60+ GB this way. Point `REMOTION_TMP` (and `TMPDIR`) at a folder you can clear, and delete old `remotion-webpack-bundle-*` folders there between projects.
- **3D props.** The skill loads free CC0 props (trees, lanterns, stalls) from Kenney's kits into `public/<name>/kenney/`. They are not in the skill's repository: download the kits from kenney.nl. Without them the scene still renders, with fewer props.
- **Voice.** The final voice comes from ElevenLabs (spends credits) or any voice you record. Make `words.json` with per-word timings, then hand-fix them. Everything is timed to it.
- **Brand.** Outtakes colors are in `outtakes-launch-video/src/brand.ts` (background `#111113`, cream `#f0ebe4`, accent green `#74f260`). Fonts are in `outtakes-launch-lottie/brand/fonts/` (`ot-wordmark.ttf` for the end-card wordmark, `ot-display.ttf` for the captions).
- **Originality.** The skill ships reference frames from another channel for style study only. Never copy its scripts, characters or shots, and never publish those frames.
