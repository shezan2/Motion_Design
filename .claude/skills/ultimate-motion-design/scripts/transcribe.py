#!/usr/bin/env python3
"""Word-level transcription with ElevenLabs Scribe. COSTS CREDITS (billed per audio minute).

  python3 transcribe.py <audio_or_video> <out.json> [language_code] [--project DIR]          dry run: duration + plan
  python3 transcribe.py <audio_or_video> <out.json> [language_code] --send                   real upload
  python3 transcribe.py <audio_or_video> <out.json> [language_code] --provider local         free, on this machine (faster-whisper)

Key: $ELEVENLABS_API_KEY or the profile's .env. It is handed to curl through its config on stdin (-K -), never as an
argument (arguments are visible in the process list) and never logged. Output keeps Scribe's {"text", "words": [...]}.
An existing <out.json> is never overwritten.
"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402


def _cli():
    ap = argparse.ArgumentParser(description="ElevenLabs Scribe word timings (dry run unless --send).")
    ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("lang", nargs="?", default=None)
    ap.add_argument("--send", action="store_true", help="really upload (costs credits)")
    ap.add_argument("--project", default=None, help="project folder for the cost log")
    ap.add_argument("--model", default=None, help="scribe_v1 (elevenlabs) or a whisper size: tiny|base|small|medium|large-v3 (local)")
    ap.add_argument("--provider", choices=["elevenlabs", "local"], default="elevenlabs",
                    help="local = faster-whisper on this machine: free, no key, no upload (pip install faster-whisper)")
    a = ap.parse_args()
    j = config.ffprobe_json(a.src)
    if not any(s.get("codec_type") == "audio" for s in j.get("streams", [])):
        raise DirectorError(f"no audio stream in {a.src}")
    dur = float(j.get("format", {}).get("duration") or 0)
    out = Path(a.out)
    if out.exists():
        raise DirectorError(f"output exists: {out} (pick a new name — transcripts are never overwritten)")
    if not out.parent.exists():
        raise DirectorError(f"output folder does not exist: {out.parent}")
    if a.lang and not (2 <= len(a.lang) <= 3 and a.lang.isalpha()):
        raise DirectorError(f"language code must be ISO 639-1/3 (e.g. en, de), got '{a.lang}'")
    if a.provider == "local":
        return _local(a, out, dur)
    a.model = a.model or "scribe_v1"
    plan = {"would_send": not a.send, "audio_minutes": round(dur / 60, 2), "model": a.model, "language": a.lang or "auto",
            "key_present": bool(config.secret_source("ELEVENLABS_API_KEY")), "out": str(out)}
    if not a.send:
        print(json.dumps(plan, indent=1))
        print("dry run: nothing uploaded. Tell the user the audio length (billed per minute), wait for a yes, then --send.", file=sys.stderr)
        return
    key = config.secret("ELEVENLABS_API_KEY")
    curl = config.need_tool("curl")
    with tempfile.TemporaryDirectory(prefix="director_scribe_") as td:
        mp3 = os.path.join(td, "a.mp3")   # audio only, keeps uploads small
        r = subprocess.run(config.ffmpeg_cmd("-y", "-i", a.src, "-vn", "-ac", "1", "-ar", "44100", "-b:a", "128k", mp3), capture_output=True, text=True)
        if r.returncode != 0:
            raise DirectorError("ffmpeg could not extract audio: " + r.stderr.strip()[-200:])
        cmd = [curl, "-sS", "-w", "\n__HTTP__%{http_code}", "-K", "-", "-X", "POST", "https://api.elevenlabs.io/v1/speech-to-text",
               "-F", f"model_id={a.model}", "-F", "timestamps_granularity=word", "-F", "tag_audio_events=false", "-F", f"file=@{mp3}"]
        if a.lang:
            cmd += ["-F", f"language_code={a.lang}"]
        r = subprocess.run(cmd, input=f'header = "xi-api-key: {key}"\n', capture_output=True, text=True)
    body, _, code = (r.stdout or "").replace(key, "***").rpartition("\n__HTTP__")
    if r.returncode != 0 or not code.startswith("2"):
        raise DirectorError(f"Scribe request failed (curl exit {r.returncode}, HTTP {code or '?'}): {(body or r.stderr.replace(key, '***'))[:300]}")
    try:
        d = json.loads(body)
    except json.JSONDecodeError:
        raise DirectorError(f"Scribe answered with non-JSON: {body[:200]}")
    if "words" not in d:
        raise DirectorError(f"Scribe error: {body[:300]}")
    config.atomic_write(out, json.dumps(d, ensure_ascii=False, indent=1))
    import project
    project.log_cost(a.project, "elevenlabs-scribe", None, f"transcribe {plan['audio_minutes']} min", files=[str(out)], units=f"{plan['audio_minutes']} audio min")
    w = [x for x in d["words"] if x.get("type") == "word"]
    print(f"{len(w)} words, {w[-1]['end']:.2f}s -> {out}" if w else f"no words recognised -> {out}")


def _local(a, out, dur):
    """Free word timings without ElevenLabs (e.g. for a Voicebox voiceover). Same JSON shape as Scribe: words[] with
    text/start/end/type, so tighten.py, beats.py and captions read it unchanged."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise DirectorError("local transcription needs faster-whisper: pip install faster-whisper (first run downloads the model)")
    size = a.model or "small"
    m = WhisperModel(size, device="auto", compute_type="int8")
    segs, info = m.transcribe(a.src, language=a.lang, word_timestamps=True, vad_filter=False)
    words, text = [], []
    for sg in segs:
        for w in sg.words or []:
            t = w.word.strip()
            if not t:
                continue
            if words:
                words.append({"text": " ", "start": words[-1]["end"], "end": round(w.start, 3), "type": "spacing"})
            words.append({"text": t, "start": round(w.start, 3), "end": round(w.end, 3), "type": "word", "logprob": round(w.probability, 3)})
            text.append(t)
    d = {"language_code": info.language, "text": " ".join(text), "words": words, "provider": f"faster-whisper {size}"}
    config.atomic_write(out, json.dumps(d, ensure_ascii=False, indent=1))
    w = [x for x in words if x["type"] == "word"]
    print(f"{len(w)} words, {w[-1]['end']:.2f}s, faster-whisper {size} (free, local) -> {out}" if w else f"no words recognised -> {out}")
    print("check the word list against the script (vo_budget.py diff): whisper can merge or drop short words", file=sys.stderr)


if __name__ == "__main__":
    config.main_guard(_cli)
