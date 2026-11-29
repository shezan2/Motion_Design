#!/usr/bin/env python3
"""User profile + environment check for the director skill.

The profile lives OUTSIDE the skill so the skill can be shared: <home>/profile.json, secrets in <home>/.env
(<home> = $DIRECTOR_HOME, else ~/.config/director; see config.py for the full order).

  python3 profile.py check [--project DIR]   profile status + doctor.py verdicts as JSON (read-only)
  python3 profile.py path                    print the profile path

`check` is a thin wrapper around doctor.py: the legacy keys (profile, ffmpeg, ffmpeg_drawtext, ...) stay for
compatibility, the full inventory is under "doctor". Run doctor.py directly for the readable table.
Import: from profile import load, api_key
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

PROFILE, ENV = config.profile_path(), config.env_path()


def load():
    return config.load_profile()


def api_key(name="ELEVENLABS_API_KEY"):
    try:
        return config.secret(name)
    except config.DirectorError as e:
        config.die(e)


def check(project=None):
    import doctor
    rep = doctor.inventory(project=project, smoke=False)
    t = {c["name"]: c for c in rep["checks"]}
    ok = lambda n: bool(t.get(n, {}).get("ok"))
    return {
        "profile": rep["profile"],
        "ffmpeg": ok("ffmpeg"), "ffmpeg_drawtext": ok("ffmpeg filter drawtext"), "ffmpeg_libass": ok("ffmpeg filter subtitles (libass)"),
        "python_pillow": ok("python Pillow"), "python_numpy": ok("python numpy"), "python_opencv": ok("python opencv"),
        "node": ok("node"), "curl": ok("curl"), "elevenlabs_key": ok("key ELEVENLABS_API_KEY"),
        "doctor": {"verdicts": rep["verdicts"], "missing": [c["name"] for c in rep["checks"] if not c["ok"]]},
    }


def _cli():
    ap = argparse.ArgumentParser(description="Director profile status and environment check (read-only).")
    ap.add_argument("cmd", nargs="?", default="check", choices=["check", "path"])
    ap.add_argument("--project", default=None, help="project folder (to look for Remotion etc.)")
    a = ap.parse_args()
    if a.cmd == "path":
        print(PROFILE)
    else:
        print(json.dumps(check(a.project), indent=1))


if __name__ == "__main__":
    config.main_guard(_cli)
