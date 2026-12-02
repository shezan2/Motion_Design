#!/usr/bin/env python3
"""Zoom-out als Visual Hook auf dem fertigen Composite (optional).

Composite in der ARBEITSgroesse halten (z. B. 1800x3200 = Ausschnitt in Originalpixeln), damit der
enge Startcrop noch aus echten Pixeln kommt. Zoom in log(z) interpoliert (gleichmaessige Rate),
ease-out-cubic, Crop an den Raendern geclampt. Zentrum lieber TIEFER als die Kopfmitte, sonst
liegt Hook-Text im Startframe auf dem Gesicht. Nur die Hook-Frames laufen durch PIL, der Rest ist
ein statischer Downscale - beide mit identischen Encoder-Settings, dann concat + Ton.

klon.json:  "zoom_hook": {"frames": 27, "z0": 1.18, "center": [900, 1600]}   (center im work-Raster)
Aufruf:     python3 zoom_hook.py klon.json   -> <output>_hook.mp4
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from klon_lib import count_frames, enc_args, fps_of, load_config, run  # noqa: E402


def main():
    cfg = load_config(sys.argv[1])
    zh = cfg["zoom_hook"]
    wd = Path(cfg["workdir"])
    comp = wd / "composite.mp4"
    CW, CH = cfg["work_size"]
    OW, OH = cfg.get("output_size", cfg["work_size"])
    N = int(zh["frames"])
    z0 = float(zh["z0"])
    cx0, cy0 = zh.get("center", [CW / 2, CH / 2])
    fps = fps_of(cfg)
    enc = enc_args(cfg)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(comp), "-frames:v", str(N),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE,
                           stdin=subprocess.DEVNULL)
    segA = wd / "hook_a.mp4"
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{OW}x{OH}", "-r", f"{fps.numerator}/{fps.denominator}", "-i", "-"]
                         + enc + [str(segA)], stdin=subprocess.PIPE)
    for f in range(N):
        buf = dec.stdout.read(CW * CH * 3)
        im = Image.frombytes("RGB", (CW, CH), buf)
        p = 1 - (1 - f / N) ** 3
        z = math.exp(math.log(z0) * (1 - p))
        w, h = CW / z, CH / z
        cx = cx0 + (CW / 2 - cx0) * p
        cy = cy0 + (CH / 2 - cy0) * p
        x0 = min(max(cx - w / 2, 0), CW - w)
        y0 = min(max(cy - h / 2, 0), CH - h)
        out = im.resize((OW, OH), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
        e.stdin.write(np.asarray(out).tobytes())
    e.stdin.close()
    e.wait()
    dec.stdout.close()
    dec.wait()
    segB = wd / "hook_b.mp4"
    # Frame-genau ab Frame N weiter (select statt -ss, damit keine Rundung)
    run(["ffmpeg", "-v", "error", "-y", "-i", comp, "-vf",
         f"select='gte(n\\,{N})',setpts=PTS-STARTPTS,scale={OW}:{OH}:flags=lanczos,setsar=1"]
        + enc + [segB])
    (wd / "hook_list.txt").write_text(f"file '{segA.name}'\nfile '{segB.name}'\n")
    out = Path(cfg["output"]).with_name(Path(cfg["output"]).stem + "_hook.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", wd / "hook_list.txt",
         "-i", wd / "audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "256k", "-movflags", "+faststart", out])
    T = json.loads((wd / "timeline.json").read_text())
    nf = count_frames(out)
    print(f"-> {out}  {nf} Frames (soll {T['nframes']})")
    if nf != T["nframes"]:
        raise SystemExit("Frame-Zahl stimmt nicht")


if __name__ == "__main__":
    main()
