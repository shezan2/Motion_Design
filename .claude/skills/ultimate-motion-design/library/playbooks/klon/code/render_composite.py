#!/usr/bin/env python3
"""Rendert ein Klon-Video aus klon.json + <workdir>/timeline.json (von plan_timeline.py).

Schritte (jeder einzeln mit --only aufrufbar):
  masks  : je Naht eine Graustufen-Maske (Smoothstep-Rampe). Maske k ist RECHTS ihrer Naht
           durchgehend weiss -> in Naht k mischen nur Spur k-1 und k, nie eine dritte.
  bands  : jede Spur als eigenes Video, frame-exakt (`-frames:v N` pro Segment, kein `-t`),
           direkt aus dem Original (crop -> scale), nie aus einem Proxy hochskaliert.
  comp   : Spalten-Composite mit maskedmerge in gbrp. Auf ALLEN Eingaengen gemeinsame Zeitbasis +
           setpts=N (Fix PTS-STARTPTS reicht nicht immer, siehe composite()).
  audio  : Ton-Stuecke sample-genau (atrim end_sample + apad), 6-ms-Fades, optional loudnorm
           mit Nachtrimmen auf exakte Laenge (loudnorm kuerzt sonst still das Ende).
  mux    : Composite (+ Skalierung auf output_size) + Ton -> output.

Aufruf:  python3 render_composite.py klon.json [--only masks,bands,comp,audio,mux]
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from klon_lib import count_frames, enc_args, fps_of, load_config, run, work_vf

SR = 48000


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def make_masks(cfg, wd):
    W, H = cfg["work_size"]
    xs = np.arange(W, dtype=np.float32) + 0.5
    paths = []
    last = -1
    for k, s in enumerate(cfg["seams"], start=1):
        x, fe = float(s["x"]), float(s.get("feather", 22))
        if x <= last:
            raise SystemExit("seams muessen von links nach rechts sortiert sein")
        last = x
        ramp = smoothstep((xs - (x - fe)) / (2 * fe)) if fe > 0 else (xs >= x).astype(np.float32)
        img = np.repeat((ramp * 255 + 0.5).astype(np.uint8)[None, :], H, axis=0)
        p = wd / f"mask{k}.png"
        Image.fromarray(img).save(p)
        paths.append(p)
    return paths


def build_bands(cfg, T, wd):
    src = cfg["source"]
    vf = work_vf(cfg)
    enc = enc_args(cfg)
    F = eval(T["fps"])
    out = {}
    for P, segs in T["tracks"].items():
        d = wd / "bands" / P
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        lst = []
        for i, s in enumerate(segs):
            n = s["f"][1] - s["f"][0]
            p = d / f"{i:02d}.mp4"
            if s["mode"] == "pingpong":
                pingpong(src, s, n, vf, enc, d / f"pp{i:02d}", p, F)
            else:
                run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['src']:.5f}", "-i", src,
                     "-frames:v", n, "-vf", vf] + enc + [p])
            got = count_frames(p)
            if got != n:
                raise SystemExit(f"Spur {P} Segment {i}: {got} statt {n} Frames "
                                 f"(Quelle zu kurz? src={s['src']})")
            lst.append(f"file '{p.name}'")
        (d / "list.txt").write_text("\n".join(lst) + "\n")
        o = wd / "bands" / f"{P}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d / "list.txt",
             "-c", "copy", o])
        nf = count_frames(o)
        print(f"Spur {P}: {nf} Frames (soll {T['nframes']})")
        if nf != T["nframes"]:
            raise SystemExit("Frame-Zahl stimmt nicht")
        out[P] = o
    return out


def pingpong(src, s, n, vf, enc, tmp, p, F):
    """Kurzes Kamera-/Zuhoer-Fenster vor-zurueck loopen, ohne doppelte Umkehr-Frames."""
    tmp.mkdir(exist_ok=True)
    nw = int(round((float(s["win_end"]) - s["src"]) * F))
    if nw < 3:
        raise SystemExit("Ping-Pong-Fenster zu kurz")
    fwd = tmp / "fwd.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['src']:.5f}", "-i", src, "-frames:v", nw,
         "-vf", vf] + enc + [fwd])
    per = tmp / "per.mp4"
    # f0..f(nw-1) + f(nw-2)..f1  -> Periode 2*nw-2, Uebergang zur naechsten Periode nahtlos
    run(["ffmpeg", "-v", "error", "-y", "-i", fwd, "-filter_complex",
         f"[0:v]split[a][b];[b]reverse,trim=start_frame=1:end_frame={nw-1},setpts=PTS-STARTPTS[r];"
         f"[a][r]concat=n=2:v=1[o]", "-map", "[o]"] + enc + [per])
    nper = count_frames(per)
    reps = -(-n // nper)
    (tmp / "l.txt").write_text("file 'per.mp4'\n" * reps)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "l.txt",
         "-frames:v", n] + enc + [p])


def composite(cfg, T, wd, bands, masks):
    ids = [b["id"] for b in cfg["bands"]]
    if len(masks) != len(ids) - 1:
        raise SystemExit("Anzahl seams muss Anzahl bands - 1 sein")
    fps = fps_of(cfg)
    rate = f"{fps.numerator}/{fps.denominator}"
    inp = []
    for P in ids:
        inp += ["-i", bands[P]]
    for k, m in enumerate(masks, start=1):
        # Maske als echtes Video mit exakt nframes Frames (FFV1, verlustfrei) statt `-loop 1`-
        # Standbild direkt im Composite (das laeuft ohne -framerate mit 25 fps).
        mv = wd / f"mask{k}.mkv"
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", rate, "-i", m,
             "-frames:v", T["nframes"], "-vf", "format=gray", "-c:v", "ffv1", mv])
        inp += ["-i", mv]
    fc = []
    N = len(ids)
    # ALLE Eingaenge auf dieselbe Zeitbasis + Zeitstempel = Frame-Nummer. Sonst synchronisiert
    # maskedmerge (framesync) ueber leicht verschiedene Zeitstempel (mp4 1/30000 vs. mkv 1/1000,
    # Eingang mit -ss startet bei PTS>0) und dupliziert Frames -> Bild 1-3 Frames gegen den Ton,
    # bzw. die Basis steht 1-2 Frames allein da ("Klon flackert auf").
    ts = f"settb={fps.denominator}/{fps.numerator},setpts=N"
    for k in range(N):
        fc.append(f"[{k}:v]{ts},format=gbrp[b{k}]")
    for k in range(1, N):
        fc.append(f"[{N + k - 1}:v]{ts},format=gbrp[m{k}]")
    cur = "b0"
    for k in range(1, N):
        fc.append(f"[{cur}][b{k}][m{k}]maskedmerge[c{k}]")
        cur = f"c{k}"
    fc.append(f"[{cur}]format=yuv420p[v]")
    o = wd / "composite.mp4"
    run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(fc), "-map", "[v]",
         "-frames:v", T["nframes"]] + enc_args(cfg) + [o])
    print("composite:", count_frames(o), "Frames")
    return o


def build_audio(cfg, T, wd):
    src = cfg.get("audio_source") or cfg["source"]
    off = float(cfg.get("audio_offset_s", 0.0))
    F = eval(T["fps"])
    ac = cfg.get("audio", {})
    fade = float(ac.get("fade_ms", 6)) / 1000
    d = wd / "aud"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir()
    lst = []
    total = 0
    for j, a in enumerate(T["audio"]):
        fa, fb = a["f"]
        ns = round(fb / F * SR) - round(fa / F * SR)
        total += ns
        p = d / f"a{j:03d}.wav"
        fo = max(0.0, ns / SR - fade)
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, a['src'] + off):.5f}", "-i", src,
             "-vn", "-af",
             f"aresample={SR},atrim=end_sample={ns},apad=whole_len={ns},"
             f"afade=t=in:d={fade},afade=t=out:st={fo:.5f}:d={fade}",
             "-ar", SR, "-ac", "2", "-c:a", "pcm_s16le", p])
        lst.append(f"file '{p.name}'")
    (d / "list.txt").write_text("\n".join(lst) + "\n")
    raw = wd / "audio_raw.wav"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d / "list.txt",
         "-c", "copy", raw])
    out = wd / "audio.wav"
    if ac.get("loudnorm"):
        # loudnorm kuerzt das Ende -> 5 s Stille anhaengen, danach exakt zuschneiden
        run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
             f"apad=pad_dur=5,loudnorm={ac['loudnorm']},aresample={SR},"
             f"atrim=end_sample={total},asetpts=N/SR/TB",
             "-ar", SR, "-ac", "2", "-c:a", "pcm_s16le", out])
    else:
        shutil.copy(raw, out)
    want = T["nframes"] / F
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
            capture_output=True, text=True)
    got = float(r.stdout.strip())
    print(f"audio: {got:.4f} s (Bild {want:.4f} s, Diff {abs(got-want)*1000:.1f} ms)")
    if abs(got - want) > 1.5 / F:
        raise SystemExit("Ton und Bild unterschiedlich lang")
    return out


def mux(cfg, T, wd):
    comp = wd / "composite.mp4"
    aud = wd / "audio.wav"
    W, H = cfg["work_size"]
    oW, oH = cfg.get("output_size", cfg["work_size"])
    vcodec = ["-c:v", "copy"]
    vf = []
    if (oW, oH) != (W, H):
        vf = ["-vf", f"scale={oW}:{oH}:flags=lanczos,setsar=1"]
        vcodec = enc_args(cfg)[1:]  # ohne -an
    run(["ffmpeg", "-v", "error", "-y", "-i", comp, "-i", aud, "-map", "0:v", "-map", "1:a"]
        + vf + vcodec + ["-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", cfg["output"]])
    print("->", cfg["output"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--only", default="masks,bands,comp,audio,mux")
    a = ap.parse_args()
    cfg = load_config(a.config)
    wd = Path(cfg["workdir"])
    T = json.loads((wd / "timeline.json").read_text())
    if T["problems"]:
        print("timeline.json hat PROBLEME - erst plan_timeline.py sauber bekommen:", T["problems"])
        sys.exit(1)
    steps = a.only.split(",")
    masks = make_masks(cfg, wd) if "masks" in steps or "comp" in steps else None
    bands = build_bands(cfg, T, wd) if "bands" in steps else \
        {b["id"]: wd / "bands" / f"{b['id']}.mp4" for b in cfg["bands"]}
    if "comp" in steps:
        composite(cfg, T, wd, bands, masks)
    if "audio" in steps:
        build_audio(cfg, T, wd)
    if "mux" in steps:
        mux(cfg, T, wd)


if __name__ == "__main__":
    main()
