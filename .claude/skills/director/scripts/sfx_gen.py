#!/usr/bin/env python3
"""Generate one sound effect with ElevenLabs - with a cost gate. COSTS CREDITS only with --send.

Default is a DRY RUN: prints the exact request (minus the key), whether a key is present, and a credit estimate.
  python3 sfx_gen.py out/whoosh.mp3 --prompt "short airy whoosh, left to right, dry, no music" --duration 0.6
  python3 sfx_gen.py out/tick.mp3 --source "wooden ruler" --action "single tap on a desk" --material wood \
          --space dry --tail short --exclude "music, voice, reverb" --duration 0.5
  python3 sfx_gen.py out/land.mp3 --from-transition <library transition id> --duration 0.5
  ... add --send to actually call the API (exactly ONE request, no retry; announce the credits in the chat first).

After a successful send:
  <out>                          the audio exactly as returned
  <out>.provenance.json          prompt, params, model, time, sha256, request id, licence note, status "unchecked"
  <out stem>.hit.wav (+ .provenance.json)   trimmed to one hit (onset - 4 ms, tail cut at -50 dB, fades), unless --no-trim
  --catalog <sfx_catalog.json>   prints the index command to add it; --project <dir> logs the credits to edit/costs.jsonl
Existing files are never overwritten (there is deliberately no --force: generated audio cost money).
API (checked 2026-10-28, elevenlabs.io/docs/api-reference/text-to-sound-effects/convert):
  POST https://api.elevenlabs.io/v1/sound-generation?output_format=<codec_sr_bitrate>
  body {text, duration_seconds 0.5..30 | null, prompt_influence 0..1 (0.3), loop, model_id}
  docs: 40 credits per second when duration is set; without duration the service picks the length (cost unknown upfront).
"""
import argparse, json, os, sys, urllib.error, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundlib as sl

ENDPOINT = "https://api.elevenlabs.io/v1/sound-generation"
MODELS = ("eleven_text_to_sound_v2", "eleven_text_to_sound_v3")
FORMATS = {"mp3_44100_128": ".mp3", "mp3_44100_192": ".mp3", "mp3_22050_32": ".mp3", "wav_44100": ".wav", "wav_48000": ".wav",
           "pcm_44100": ".pcm", "opus_48000_128": ".opus"}
CREDITS_PER_S = 40
KIND_PROMPTS = {  # sfx.kind in the library transitions -> a prompt skeleton (same move = same sound type)
    "pop": "single soft UI pop, rounded, short, dry", "click": "single crisp UI click, very short, dry",
    "tick": "single small wooden tick, very short, dry", "whoosh": "smooth airy whoosh passing by, medium speed, dry",
    "swoosh": "fast thin swoosh, bright, short", "impact": "soft deep impact, punchy, short tail",
    "boom": "deep cinematic boom hit, long sub tail", "riser": "tension riser building up, ends abruptly",
    "glitch": "short digital glitch stutter", "ting": "single bright bell ting, clean", "land": "soft landing thud, short",
}


def key_present():
    if os.environ.get("ELEVENLABS_API_KEY"): return True
    try:
        from profile import ENV
        return ENV.exists() and any(l.strip().startswith("ELEVENLABS_API_KEY=") and l.split("=", 1)[1].strip()
                                    for l in ENV.read_text().splitlines())
    except Exception:
        return False


def build_prompt(a):
    if a.prompt: return a.prompt.strip()
    if a.from_transition:
        lib = sl.library_root()
        f = lib / "transitions" / f"{a.from_transition}.json" if lib else None
        if not f or not f.exists(): raise sl.UserError(f"transition {a.from_transition!r} not found in the library")
        d = json.loads(f.read_text())
        kinds = [s.get("kind") for s in d.get("sfx", []) if s.get("kind") and s.get("kind") != "unknown"]
        if not kinds: raise sl.UserError(f"transition {a.from_transition} has no sfx.kind - write --prompt yourself")
        base = KIND_PROMPTS.get(kinds[0], f"single {kinds[0]} sound effect, short, dry")
        return base + ", no music, no voice"
    parts = [a.action and a.source and f"{a.action} ({a.source})" or a.action or a.source, a.material and f"{a.material}",
             a.space, a.tail and f"{a.tail} tail"]
    p = ", ".join(x for x in parts if x)
    if a.exclude: p += f". No {a.exclude}"
    return p.strip()


def plan(a):
    prompt = build_prompt(a)
    if not prompt: raise sl.UserError("no prompt: give --prompt, --from-transition, or --source/--action")
    if len(prompt) > 450: raise sl.UserError(f"prompt is {len(prompt)} chars; keep it short and concrete (< 450)")
    if a.duration is not None and not 0.5 <= a.duration <= 30: raise sl.UserError("--duration must be 0.5..30 s")
    if not 0 <= a.prompt_influence <= 1: raise sl.UserError("--prompt-influence must be 0..1")
    out = Path(a.out)
    if out.suffix.lower() != FORMATS[a.format]:
        raise sl.UserError(f"--format {a.format} writes {FORMATS[a.format]}, but the output is {out.suffix or 'without extension'}")
    prov = out.with_name(out.name + ".provenance.json")
    hit = out.with_name(out.stem + ".hit.wav")
    for p in [out, prov] + ([] if a.no_trim else [hit, hit.with_name(hit.name + ".provenance.json")]):
        if p.exists(): raise sl.UserError(f"{p} exists - generated audio is never overwritten; pick a new name")
    if not out.parent.exists(): raise sl.UserError(f"output folder {out.parent} does not exist")
    if not os.access(out.parent, os.W_OK): raise sl.UserError(f"cannot write to {out.parent}")
    body = {"text": prompt, "model_id": a.model, "prompt_influence": a.prompt_influence, "loop": bool(a.loop)}
    if a.duration is not None: body["duration_seconds"] = a.duration
    est = round(a.duration * CREDITS_PER_S) if a.duration is not None else None
    return {"endpoint": f"{ENDPOINT}?output_format={a.format}", "method": "POST", "body": body,
            "credits_estimate": est, "credits_note": ("40 credits/s (ElevenLabs docs)" if est is not None else
                                                      "duration not set: the service chooses the length, cost unknown upfront - set --duration"),
            "key_present": key_present(), "requests": 1, "output": str(out), "provenance": str(prov),
            "hit": None if a.no_trim else str(hit)}


def post(url, body, key, timeout):
    req = urllib.request.Request(url, method="POST", data=json.dumps(body).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        hdr = {k.lower(): v for k, v in r.headers.items()}
        return r.read(), hdr


def write_exclusive(path, data):
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    with os.fdopen(fd, "wb") as f: f.write(data)


def send(a, pl):
    from profile import api_key
    if not pl["key_present"]: raise sl.UserError("ELEVENLABS_API_KEY not set (env or ~/.config/director/.env) - nothing sent")
    key = api_key()
    try:
        data, hdr = post(pl["endpoint"], pl["body"], key, a.timeout)
    except urllib.error.HTTPError as e:
        try: detail = json.loads(e.read().decode(errors="ignore")).get("detail")
        except Exception: detail = None
        msg = detail.get("message") if isinstance(detail, dict) else (detail[0].get("msg") if isinstance(detail, list) and detail else detail)
        print(f"error: ElevenLabs answered HTTP {e.code}: {msg or e.reason}. Not retried; nothing written.", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        print(f"error: request failed ({type(e).__name__}: {getattr(e, 'reason', e)}). Not retried; nothing written. "
              "Credits may still have been charged if the server finished.", file=sys.stderr)
        return 1
    if len(data) < 100: print(f"error: response too small ({len(data)} bytes); nothing written", file=sys.stderr); return 1
    out = Path(pl["output"])
    write_exclusive(out, data)
    req_id = hdr.get("request-id") or hdr.get("x-request-id") or hdr.get("history-item-id")
    meta = {"file": out.name, "sha256": sl.sha256(out), "bytes": len(data), "created": sl.now_iso(),
            "generator": "ElevenLabs sound-generation via director/sfx_gen.py", "endpoint": ENDPOINT,
            "model": pl["body"]["model_id"], "prompt": pl["body"]["text"], "duration_s_requested": pl["body"].get("duration_seconds"),
            "prompt_influence": pl["body"]["prompt_influence"], "loop": pl["body"]["loop"], "output_format": a.format,
            "request_id": req_id, "character_cost": hdr.get("character-cost"), "credits_estimate": pl["credits_estimate"],
            "source": "elevenlabs", "licence": "ElevenLabs generated output (paid plan)",
            "licence_note": "Commercial use of ElevenLabs output requires a paid ElevenLabs plan at generation time; "
                            "check the current ElevenLabs terms. Generated sounds can resemble existing audio - review before shipping.",
            "shippable": None, "status": "unchecked"}
    write_exclusive(Path(pl["provenance"]), (json.dumps(meta, ensure_ascii=False, indent=1) + "\n").encode())
    res = {"wrote": str(out), "sha256": meta["sha256"], "request_id": req_id}
    if not a.no_trim:
        try:
            y = sl.decode(out, 48000)
            z, info = sl.trim_one_hit(y, 48000)
            hit = Path(pl["hit"])
            sl.write_wav(hit, z, 48000)
            f = sl.hit_features(sl.decode(hit, 48000), 48000)
            hm = {**meta, "file": hit.name, "sha256": sl.sha256(hit), "derived_from": {"file": out.name, "sha256": meta["sha256"]},
                  "trim": info, "measured": {k: f.get(k) for k in ("duration_s", "onset_s", "peak_s", "peak_dbfs", "brightness")},
                  "acoustic_class": sl.acoustic_class(f)[0]}
            write_exclusive(hit.with_name(hit.name + ".provenance.json"), (json.dumps(hm, ensure_ascii=False, indent=1) + "\n").encode())
            res["hit"] = str(hit); res["hit_measured"] = hm["measured"]
        except sl.UserError as e:
            res["trim_error"] = str(e)
    if a.project:
        log = Path(a.project) / "edit" / "costs.jsonl"
        if log.parent.exists():
            with open(log, "a") as fh:
                fh.write(json.dumps({"time": meta["created"], "service": "elevenlabs", "action": "sound-generation",
                                     "credits_estimate": pl["credits_estimate"], "file": str(out), "request_id": req_id}) + "\n")
            res["cost_logged"] = str(log)
    if a.catalog:
        res["next"] = f'python3 sfx_catalog.py --catalog "{a.catalog}" index "{Path(a.catalog).parent}" --update'
    print(json.dumps(res, indent=1))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", help="output audio file (extension must match --format)")
    ap.add_argument("--prompt"); ap.add_argument("--from-transition", help="library transition id; prompt from its sfx.kind")
    for k in ("source", "action", "material", "space", "tail", "exclude"): ap.add_argument("--" + k)
    ap.add_argument("--duration", type=float, help="0.5..30 s (sets a firm credit estimate)")
    ap.add_argument("--prompt-influence", type=float, default=0.3)
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--model", choices=MODELS, default=MODELS[0])
    ap.add_argument("--format", choices=sorted(FORMATS), default="mp3_44100_128")
    ap.add_argument("--no-trim", action="store_true"); ap.add_argument("--catalog"); ap.add_argument("--project")
    ap.add_argument("--timeout", type=float, default=120)
    ap.add_argument("--send", action="store_true", help="actually call the API (costs credits)")
    a = ap.parse_args(argv)
    pl = plan(a)
    if not a.send:
        print(json.dumps({"dry_run": True, **pl, "to_send": "re-run with --send after the user approved the credits"}, ensure_ascii=False, indent=1))
        return 0
    sl.need_ffmpeg() if not a.no_trim else None
    return send(a, pl)


if __name__ == "__main__":
    sl.run_cli(main)
