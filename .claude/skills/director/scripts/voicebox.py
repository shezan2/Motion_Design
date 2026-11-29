#!/usr/bin/env python3
"""Voiceover with Voicebox — free, local, open source (voicebox.sh, Qwen3-TTS & more). The no-ElevenLabs path.

  python3 voicebox.py status                                   server up? GPU? which models are downloaded?
  python3 voicebox.py voices [--presets ENGINE]                your voice profiles (or an engine's preset voices)
  python3 voicebox.py tts <script.txt> <out.wav|mp3> --voice NAME_OR_ID [--language de] [--engine qwen]
                      [--model-size 1.7B] [--instruct "calm, warm"] [--seed 7] [--project DIR]
  python3 voicebox.py clone <name> <sample.wav> --text "exact words spoken in the sample" [--language de]
  python3 voicebox.py design <name> --prompt "warm male narrator, 40s, calm, slight rasp" [--language de]
  python3 voicebox.py transcribe <audio> [--language de]       plain text only (no word times — use transcribe.py --provider local)

Voicebox runs on the user's machine (app from voicebox.sh, local API, default http://127.0.0.1:17493, override with
VOICEBOX_URL). Nothing leaves the machine and nothing costs credits, so there is no --send: but the SCRIPT must still be
approved first (approve script). The first generation with an engine downloads its model (several GB) — say so before.
Cloning a voice needs the speaker's consent; never clone a real person's voice without it.
An existing <out> is never overwritten. Output goes through ffmpeg when the extension is not .wav.
"""
import argparse, json, mimetypes, os, subprocess, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

URL = os.environ.get("VOICEBOX_URL", "http://127.0.0.1:17493").rstrip("/")
LANGS = "zh en ja ko de fr ru pt es it he ar da el fi hi ms nl no pl sv sw tr".split()


def _req(method, path, body=None, files=None, timeout=60, raw=False):
    data, hdr = None, {}
    if files is not None:                                    # multipart/form-data
        b = uuid.uuid4().hex; parts = []
        for k, v in (body or {}).items():
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, p in files.items():
            ct = mimetypes.guess_type(p)[0] or "application/octet-stream"
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{Path(p).name}"\r\nContent-Type: {ct}\r\n\r\n'.encode()
                         + Path(p).read_bytes() + b"\r\n")
        data = b"".join(parts) + f"--{b}--\r\n".encode(); hdr["Content-Type"] = f"multipart/form-data; boundary={b}"
    elif body is not None:
        data = json.dumps(body).encode(); hdr["Content-Type"] = "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(URL + path, data=data, headers=hdr, method=method), timeout=timeout) as r:
            out = r.read()
    except urllib.error.HTTPError as e:
        raise DirectorError(f"Voicebox {method} {path}: HTTP {e.code} {e.read()[:300].decode(errors='replace')}")
    except (urllib.error.URLError, OSError) as e:
        raise DirectorError(f"Voicebox not reachable at {URL} ({e}). Start the Voicebox app (voicebox.sh) or set VOICEBOX_URL.")
    return out if raw else json.loads(out or b"null")


def _profile(v):
    ps = _req("GET", "/profiles")
    hit = [p for p in ps if v in (p["id"], p["name"])] or [p for p in ps if p["name"].lower() == v.lower()]
    if not hit:
        raise DirectorError(f"no Voicebox voice '{v}'. Have: {', '.join(p['name'] for p in ps) or 'none'} "
                            "(make one: voicebox.py clone | design)")
    return hit[0]


def cmd_status(a):
    h = _req("GET", "/health"); m = _req("GET", "/models/status").get("models", [])
    print(json.dumps({"url": URL, "health": h.get("status"), "gpu": h.get("gpu_type"),
                      "models_downloaded": [x["model_name"] for x in m if x.get("downloaded")],
                      "models_available": [x["model_name"] for x in m], "voices": len(_req("GET", "/profiles"))}, indent=1))


def cmd_voices(a):
    if a.presets:
        print(json.dumps(_req("GET", f"/profiles/presets/{a.presets}"), indent=1, ensure_ascii=False)); return
    for p in _req("GET", "/profiles"):
        print(f"{p['name']:28s} {p['voice_type'] or '':9s} {p['language']}  engine={p.get('default_engine') or '-'}  id={p['id']}")


def cmd_tts(a):
    txt = config.require_file(a.script, "script").read_text(encoding="utf-8").strip()
    if not txt:
        raise DirectorError(f"{a.script} is empty")
    out = Path(a.out)
    if out.exists():
        raise DirectorError(f"output exists: {out} (pick a new name, e.g. vo_v02.wav — voiceovers are never overwritten)")
    p = _profile(a.voice)
    lang = a.language or p.get("language") or "en"
    if lang not in LANGS:
        raise DirectorError(f"Voicebox language must be one of {' '.join(LANGS)}")
    body = {"profile_id": p["id"], "text": txt, "language": lang}
    for k, v in (("engine", a.engine or p.get("default_engine")), ("model_size", a.model_size), ("instruct", a.instruct), ("seed", a.seed)):
        if v is not None:
            body[k] = v
    t0 = time.time(); g = _req("POST", "/generate", body, timeout=1800)
    while g.get("status") not in ("completed", "failed", "error", "cancelled"):
        if time.time() - t0 > a.timeout:
            raise DirectorError(f"Voicebox still generating after {a.timeout}s (id {g['id']}); first run may be downloading a model")
        time.sleep(2); g.update(_req("GET", f"/generate/{g['id']}/status") or {})
    if g.get("status") != "completed":
        raise DirectorError(f"Voicebox generation {g.get('status')}: {g.get('error')}")
    audio = _req("GET", f"/audio/{g['id']}", raw=True, timeout=300)
    tmp = out.with_suffix(".voicebox.wav") if out.suffix.lower() != ".wav" else out
    tmp.write_bytes(audio)
    if tmp != out:
        r = subprocess.run(config.ffmpeg_cmd("-y", "-i", str(tmp), str(out)), capture_output=True, text=True); tmp.unlink()
        if r.returncode != 0:
            raise DirectorError("ffmpeg conversion failed: " + r.stderr[-200:])
    import project
    project.log_cost(a.project, "voicebox-local", None, f"tts {len(txt)} chars, voice {p['name']} (free, local)", files=[str(out)], units=f"{len(txt)} chars")
    print(f"{len(txt)} chars, voice {p['name']}, {lang}, {time.time() - t0:.0f}s -> {out}  (next: transcribe.py --provider local for word times)")


def cmd_clone(a):
    config.require_file(a.sample, "voice sample")
    p = _req("POST", "/profiles", {"name": a.name, "language": a.language, "voice_type": "cloned"})
    _req("POST", f"/profiles/{p['id']}/samples", {"reference_text": a.text}, files={"file": a.sample}, timeout=300)
    print(f"cloned voice '{a.name}' id={p['id']} (only with the speaker's consent)")


def cmd_design(a):
    p = _req("POST", "/profiles", {"name": a.name, "language": a.language, "voice_type": "designed", "design_prompt": a.prompt})
    print(f"designed voice '{a.name}' id={p['id']} — generate a short test line before the full script")


def cmd_transcribe(a):
    r = _req("POST", "/transcribe", {"language": a.language} if a.language else {}, files={"file": str(config.require_file(a.audio, "audio"))}, timeout=1800)
    print(json.dumps(r, indent=1, ensure_ascii=False))


def _cli():
    ap = argparse.ArgumentParser(description="Voicebox: free local voiceover (no ElevenLabs needed).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    s = sub.add_parser("voices"); s.add_argument("--presets", default=None, help="engine, e.g. kokoro, qwen_custom_voice")
    s = sub.add_parser("tts"); s.add_argument("script"); s.add_argument("out"); s.add_argument("--voice", required=True)
    s.add_argument("--language"); s.add_argument("--engine"); s.add_argument("--model-size", dest="model_size")
    s.add_argument("--instruct", help="delivery hint, e.g. 'calm, warm, slightly faster'"); s.add_argument("--seed", type=int)
    s.add_argument("--timeout", type=int, default=1800); s.add_argument("--project")
    s = sub.add_parser("clone"); s.add_argument("name"); s.add_argument("sample"); s.add_argument("--text", required=True); s.add_argument("--language", default="en")
    s = sub.add_parser("design"); s.add_argument("name"); s.add_argument("--prompt", required=True); s.add_argument("--language", default="en")
    s = sub.add_parser("transcribe"); s.add_argument("audio"); s.add_argument("--language")
    a = ap.parse_args()
    {"status": cmd_status, "voices": cmd_voices, "tts": cmd_tts, "clone": cmd_clone, "design": cmd_design, "transcribe": cmd_transcribe}[a.cmd](a)


if __name__ == "__main__":
    config.main_guard(_cli)
