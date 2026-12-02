# Hosts and operating systems — what works where

Run `python3 "<skill>/scripts/doctor.py"` first on any new machine: it prints a READY / LIMITED / BLOCKED verdict per video type.

## Hosts
| | Claude Code (local terminal / IDE) | Claude app / claude.ai (remote sandbox) | Other coding agents (Cursor, Codex, Gemini CLI …) |
|---|---|---|---|
| Files | the user's real folders | only files uploaded into the chat; outputs must be downloaded | the user's real folders |
| ffmpeg / Python scripts | yes | usually yes (sandbox tools), but limited CPU time and no persistent disk | yes |
| Remotion / HyperFrames / 3D renders | yes (Node + browser) | plan + code only; render locally | yes if Node is installed |
| Connectors (Higgsfield, Descript) | if the user added them | yes, configured in claude.ai settings | usually not; use their APIs/CLIs if offered |
| Local MCP servers | yes | no — use connectors | depends on the agent |
| Profile `~/.config/director/` | persistent | lost between sessions: put profile values in the brief | persistent |
| Clickable questions | `AskUserQuestion` | plain numbered options | plain numbered options |

Rules per host:
- **Remote sandbox:** say up front that long renders, large footage and local fonts are not available; deliver a plan, the
  code (Remotion project, `plan.json`, `beats.json`) and short ffmpeg results; the user renders locally.
- **Other agents:** `SKILL.md` and `reference/` are plain Markdown; scripts are plain Python 3.9+. Point the agent at
  `SKILL.md` as its instruction file; the gates and the project memory (`project.py`) work the same.
- Install the skill either as a folder (`~/.claude/skills/ultimate-motion-design/`) **or** as a plugin — never both (two copies load
  twice and drift apart).

## Paths and configuration (all OS)
`scripts/config.py` is the single resolver; `python3 config.py show` prints what it found.
- Library: `$DIRECTOR_LIBRARY` → profile `"library"` → `<skill>/library`.
- Settings folder: `$DIRECTOR_HOME` → `$XDG_CONFIG_HOME/director` → `%APPDATA%\director` (Windows) → `~/.config/director`.
- Tools: profile `"tools": {"ffmpeg": "/path"}` → `$DIRECTOR_FFMPEG` (any tool: `DIRECTOR_<NAME>`) → `PATH` → common install folders.
- Fonts: profile `libraries.fonts_dir(s)` → `$DIRECTOR_FONTS` (list separated by `:` / `;` on Windows) → OS font folders → `<skill>/assets/fonts`.
- Secrets: environment → `<settings>/.env` (parsed as `KEY=VALUE` data; never sourced or executed; keep it `chmod 600`).

## macOS
Tested platform. ffmpeg via Homebrew; system Python 3.9 works. Fonts in `~/Library/Fonts`, `/Library/Fonts`, `/System/Library/Fonts`.

## Linux
Expected to work (all scripts are POSIX-clean and use the resolver above), not yet tested in a container — the release report
lists this as not checked. Install `ffmpeg`, `python3-pil`, `python3-numpy` (+ `python3-opencv`, `python3-scipy` for tracking
and reference analysis). Fonts: `~/.local/share/fonts`, `/usr/share/fonts`; `fc-cache -f` after adding fonts.
Trash for `project.py cleanup`: freedesktop `~/.local/share/Trash`.

## Windows
Untested; written to be portable:
- Use `py -3` or `python` instead of `python3`; quote every path (`"D:\Videos\My Project"`).
- ffmpeg: put `ffmpeg.exe`/`ffprobe.exe` on `PATH` or set `DIRECTOR_FFMPEG` / `DIRECTOR_FFPROBE`.
- Fonts are searched in `%WINDIR%\Fonts` and `%LOCALAPPDATA%\Microsoft\Windows\Fonts`.
- `.env` permission check is skipped (no POSIX modes) — keep the file in your user profile folder.
- `project.py cleanup` refuses (no portable trash API): delete the listed folders by hand after the final approval.
- ffmpeg filter expressions with `'` quoting are passed as single arguments (no shell), so they work unchanged.
- WSL2 behaves like Linux and is the recommended way to run Remotion/3D renders on Windows.
