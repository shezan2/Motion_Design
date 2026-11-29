#!/usr/bin/env python3
"""Voiceover with ElevenLabs. COSTS CREDITS — only after the user approved the script AND the cost.

  python3 tts.py <script.txt> <out.mp3> [voice_name_or_id] [--model eleven_multilingual_v2] [--project DIR]   dry run
  python3 tts.py <script.txt> <out.mp3> [voice] --send                                                       real call

Without --send nothing is sent: the script prints what WOULD be sent (characters, voice, model, estimated credits,
key present yes/no). With --send exactly one request is made; no retry. An existing <out> is never overwritten.
Voice + settings come from the profile ("voices"; the one with "default": true), else ElevenLabs defaults.
The key travels only in the request header (from the environment or the profile's .env), never in argv or logs.
With a project (--project or cwd inside one) the estimated credits are appended to its log (project.py status sums them).
"""
import argparse, json, sys, urllib.error, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

# credits per character (ElevenLabs public pricing model, late 2025): flash/turbo models are billed at half rate.
# This is an ESTIMATE shown before the call; the user's plan is the authority.
RATE = {"eleven_flash_v2_5": 0.5, "eleven_flash_v2": 0.5, "eleven_turbo_v2_5": 0.5, "eleven_turbo_v2": 0.5}
MAX_CHARS = 40000


def _cli():
    ap = argparse.ArgumentParser(description="ElevenLabs text-to-speech (dry run unless --send).")
    ap.add_argument("script"); ap.add_argument("out"); ap.add_argument("voice", nargs="?", default=None)
    ap.add_argument("--model", default=None, help="override the model id")
    ap.add_argument("--send", action="store_true", help="really call the API (costs credits)")
    ap.add_argument("--project", default=None, help="project folder for the cost log")
    a = ap.parse_args()
    txt = config.require_file(a.script, "script").read_text(encoding="utf-8").strip()
    if not txt:
        raise DirectorError(f"{a.script} is empty")
    if len(txt) > MAX_CHARS:
        raise DirectorError(f"{len(txt)} characters is more than one request should carry ({MAX_CHARS}): split the script")
    out = Path(a.out)
    if out.exists():
        raise DirectorError(f"output exists: {out} (pick a new name, e.g. vo_v02.mp3 — voiceovers are never overwritten)")
    if not out.parent.exists():
        raise DirectorError(f"output folder does not exist: {out.parent}")
    voices = (config.load_profile() or {}).get("voices", []) or []
    v = next((x for x in voices if a.voice in (x.get("id"), x.get("name"))), None) if a.voice else next((x for x in voices if x.get("default")), None)
    vid = v["id"] if v else a.voice
    if not vid:
        raise DirectorError("no voice: pass a voice id/name or mark one voice as default in the profile")
    st = (v or {}).get("settings", {})
    model = a.model or st.get("model_id", "eleven_multilingual_v2")
    credits = round(len(txt) * RATE.get(model, 1.0))
    key_src = config.secret_source("ELEVENLABS_API_KEY")
    plan = {"would_send": not a.send, "characters": len(txt), "voice": (v or {}).get("name", vid), "voice_id": vid, "model": model,
            "credits_estimate": credits, "key_present": bool(key_src), "out": str(out)}
    if not a.send:
        print(json.dumps(plan, indent=1))
        print("dry run: nothing sent. Tell the user the estimate, wait for a yes, then re-run with --send.", file=sys.stderr)
        return
    key = config.secret("ELEVENLABS_API_KEY")
    body = {"text": txt, "model_id": model,
            "voice_settings": {k: st[k] for k in ("stability", "similarity_boost", "style", "use_speaker_boost", "speed") if k in st}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_192", method="POST",
                                 data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        detail = e.read()[:300].decode("utf-8", "replace").replace(key, "***")
        raise DirectorError(f"ElevenLabs HTTP {e.code}: {detail}")
    except urllib.error.URLError as e:
        raise DirectorError(f"network error: {e.reason}")
    if len(data) < 1000:
        raise DirectorError(f"response too small ({len(data)} bytes): not audio")
    tmp = out.with_name("." + out.name + ".part"); tmp.write_bytes(data); tmp.replace(out)
    import project
    project.log_cost(a.project, "elevenlabs-tts", credits, f"tts {len(txt)} chars, voice {plan['voice']}, model {model}", files=[str(out)])
    print("wrote", out, "voice", plan["voice"], f"(~{credits} credits)")


if __name__ == "__main__":
    config.main_guard(_cli)
