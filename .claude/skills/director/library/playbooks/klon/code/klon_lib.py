"""Gemeinsame Helfer fuer die Klon-Werkzeuge.

- Konfiguration aus klon.json laden (Pfade relativ zur JSON-Datei aufloesen)
- ffprobe mit Rotations-Korrektur (ffprobe meldet KODIERTE Masse, nicht die angezeigten)
- Zeit <-> Frame (die ganze Zeitachse wird in Frames gerechnet, nie mit -t pro Segment)
- ffmpeg-Aufrufe immer mit stdin=DEVNULL (ffmpeg frisst sonst stdin von umgebenden Schleifen)
"""
from __future__ import annotations

import json
import subprocess
from fractions import Fraction
from pathlib import Path


def run(cmd, **kw):
    """ffmpeg/ffprobe ausfuehren; stdin immer abgeklemmt."""
    kw.setdefault("check", True)
    kw.setdefault("stdin", subprocess.DEVNULL)
    return subprocess.run([str(c) for c in cmd], **kw)


def load_config(path):
    path = Path(path).resolve()
    cfg = json.loads(path.read_text())
    base = path.parent
    cfg["_dir"] = str(base)

    def res(p):
        return str((base / p).resolve()) if p and not Path(p).is_absolute() else p

    cfg["source"] = res(cfg["source"])
    cfg["workdir"] = res(cfg.get("workdir", "klon_build"))
    cfg["output"] = res(cfg.get("output", "klon_out.mp4"))
    for k in ("clean_plate", "audio_source"):
        if cfg.get(k):
            cfg[k] = res(cfg[k])
    if cfg.get("speech_file"):
        cfg["speech_file"] = res(cfg["speech_file"])
    Path(cfg["workdir"]).mkdir(parents=True, exist_ok=True)
    return cfg


def probe(src):
    """Angezeigte Groesse, fps, Dauer, Rotation."""
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate,nb_frames:stream_side_data=rotation:format=duration",
             "-of", "json", src], capture_output=True, text=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    w, h = int(s["width"]), int(s["height"])
    if abs(rot) % 180 == 90:
        w, h = h, w
    fps = Fraction(s["r_frame_rate"])
    return {"w": w, "h": h, "fps": fps, "rotation": rot,
            "duration": float(j["format"]["duration"])}


def fps_of(cfg):
    if cfg.get("fps"):
        return Fraction(str(cfg["fps"])).limit_denominator(1001)
    return probe(cfg["source"])["fps"]


def fr(t, fps):
    """Sekunden -> Frame (gerundet). Grenzen IMMER in Frames vergleichen."""
    return int(round(float(t) * float(fps)))


def band_ids(cfg):
    return [b["id"] for b in cfg["bands"]]


def work_vf(cfg):
    """Ausschnitt + Arbeitsgroesse (Composite-Raster). crop dann scale, direkt aus dem Original."""
    vf = []
    if cfg.get("crop"):
        w, h, x, y = cfg["crop"]
        vf.append(f"crop={w}:{h}:{x}:{y}")
    W, H = cfg["work_size"]
    vf.append(f"scale={W}:{H}:flags=lanczos,setsar=1")
    return ",".join(vf)


def enc_args(cfg, crf=None):
    fps = fps_of(cfg)
    return ["-an", "-c:v", "libx264", "-preset", cfg.get("preset", "medium"),
            "-crf", str(crf if crf is not None else cfg.get("crf", 16)),
            "-pix_fmt", "yuv420p", "-g", "15", "-r", f"{fps.numerator}/{fps.denominator}",
            "-fps_mode", "cfr"]


def count_frames(path):
    r = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
             "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path],
            capture_output=True, text=True)
    return int(r.stdout.strip().split(",")[0])


def duration(path, stream="a:0"):
    r = run(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries",
             "stream=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())
