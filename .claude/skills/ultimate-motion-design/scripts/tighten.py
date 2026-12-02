#!/usr/bin/env python3
"""Shorten voiceover pauses and normalise loudness.

  python3 tighten.py <vo_audio> <scribe.json> <out_dir> [--max-gap 0.37] [--gap 0.32] [--lufs -14.5] [--force]

Writes <out_dir>/vo_tight.wav and <out_dir>/vo_words.json (word times in the tightened audio, type=word).
Pauses come from real word boundaries (Scribe does not reliably mark long pauses as spacing).
Skip tightening for vlog-style speech where natural pauses matter: --max-gap 99.
"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402


def _cli():
    ap = argparse.ArgumentParser(description="Shorten VO pauses at word boundaries and normalise loudness.")
    ap.add_argument("vo"); ap.add_argument("tr"); ap.add_argument("out")
    ap.add_argument("--max-gap", type=float, default=0.37); ap.add_argument("--gap", type=float, default=0.32)
    ap.add_argument("--lufs", type=float, default=-14.5); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    config.require_file(a.vo, "voiceover")
    if a.gap < 0 or a.max_gap < a.gap or not -40 <= a.lufs <= -5:
        raise DirectorError("need 0 <= --gap <= --max-gap and -40 <= --lufs <= -5")
    d = config.load_json(a.tr, "transcript")
    w = [x for x in (d.get("words") if isinstance(d, dict) else d) or [] if isinstance(x, dict) and x.get("type", "word") == "word"]
    if not w:
        raise DirectorError(f"{a.tr}: no words of type 'word'")
    j = config.ffprobe_json(a.vo)
    if not any(s.get("codec_type") == "audio" for s in j.get("streams", [])):
        raise DirectorError(f"no audio stream in {a.vo}")
    out = Path(a.out)
    if not out.exists():
        if not out.parent.exists():
            raise DirectorError(f"parent folder does not exist: {out.parent}")
        out.mkdir()
    tight_p, words_p = out / "vo_tight.wav", out / "vo_words.json"
    for p in (tight_p, words_p):
        config.out_path(p, force=a.force)

    half = a.gap / 2; keep = []; s = 0.0
    for p, q in zip(w, w[1:]):
        if q["start"] - p["end"] > a.max_gap:
            keep.append((s, p["end"] + half)); s = q["start"] - half
    keep.append((s, w[-1]["end"] + 0.35))

    def remap(t):
        o = 0.0
        for x, y in keep:
            if t <= y:
                return o + max(0, t - x)
            o += y - x
        return o
    words = [{"text": x["text"], "start": round(remap(x["start"]), 3), "end": round(remap(x["end"]), 3), "type": "word"} for x in w]
    with tempfile.TemporaryDirectory(prefix="director_tighten_") as td:
        raw = os.path.join(td, "vo_raw.wav")
        # atrim/concat in a filter script: one aselect expression breaks past ~100 pauses (expression too long)
        fs = os.path.join(td, "cut.txt")
        parts = "".join(f"[0:a]atrim={x:.3f}:{y:.3f},asetpts=PTS-STARTPTS[s{i}];" for i, (x, y) in enumerate(keep))
        with open(fs, "w") as f:
            f.write(parts + "".join(f"[s{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[out]")
        r = subprocess.run(config.ffmpeg_cmd("-y", "-i", a.vo, "-filter_complex_script", fs, "-map", "[out]", "-ar", "48000", "-ac", "2", raw),
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise DirectorError("ffmpeg failed cutting pauses: " + r.stderr.strip()[-200:])
        m = subprocess.run([config.need_tool("ffmpeg"), "-nostdin", "-i", raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        try:
            lufs = float(m.split("Summary:")[1].split("I:")[1].split("LUFS")[0])
        except (IndexError, ValueError):
            raise DirectorError("could not measure loudness (ebur128): is the audio silent?")
        if lufs < -70:
            raise DirectorError("audio is silent (integrated loudness below -70 LUFS)")
        r = subprocess.run(config.ffmpeg_cmd("-y", "-i", raw, "-af", f"volume={a.lufs - lufs:.2f}dB", str(tight_p)), capture_output=True, text=True)
        if r.returncode != 0:
            raise DirectorError("ffmpeg failed writing vo_tight.wav: " + r.stderr.strip()[-200:])
    config.atomic_write(words_p, json.dumps({"words": words}, ensure_ascii=False, indent=1))
    print(f"duration {sum(y - x for x, y in keep):.2f}s, gain {a.lufs - lufs:+.1f} dB -> {tight_p}")
    for x in words:
        print(f"{x['start']:6.2f} {x['text']}")


if __name__ == "__main__":
    config.main_guard(_cli)
