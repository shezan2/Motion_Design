#!/usr/bin/env python3
"""Range preview for any engine + smooth check on the rendered pixels.

  python3 preview.py --engine remotion --project <remotion dir> --from 1.0 --to 3.0 [--composition Main]
  python3 preview.py --engine html     --project <html-starter dir> --from 1.0 --to 3.0 [--audio mix.wav]
  python3 preview.py --engine video    --input <render.mp4> --from 1.0 --to 3.0
  common: [--scale 0.5] [--seams 1.4,2.2] [--beats beats.json] [--expect 1.4=<transition-id>] [--out <dir>] [--strict]

Renders ONLY the range, small, into <out>/vNN/ (a new folder per round; nothing is ever overwritten):
  preview.mp4      the range (with audio when the engine/inputs have it)
  sheet.jpg        contact sheet, timestamp on every tile, red frame = a finding in that tile's time span
  seam_NN.jpg      EVERY frame around each seam (±0.2 s), speed bar under each frame
  profile.png      measured speed + visible change per frame, seams and findings marked
  report.md/.json  findings (still runs, velocity jumps, start/end snaps, camera overshoot) and, with --expect,
                   the measured motion vs the library transition's authored curve
Seams default to: --seams, beats inside the range (--beats or <project>/beats.json), --expect times; else detected
cuts and move starts. Exit: 0 ok · 1 findings with --strict · 2 bad input · 3 render failed (no half folder is left).
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_check as RC  # noqa: E402

DEFAULT_LIB = os.environ.get("DIRECTOR_LIBRARY") or str(HERE.parent / "library")


def parse():
    ap = argparse.ArgumentParser(description="Range preview + render-level smooth check (see module doc).",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("--engine", required=True, choices=["remotion", "html", "video"])
    ap.add_argument("--project", help="project folder (remotion / html)")
    ap.add_argument("--input", help="rendered video (engine video)")
    ap.add_argument("--from", dest="t0", type=float, required=True, help="start, seconds")
    ap.add_argument("--to", dest="t1", type=float, required=True, help="end, seconds (exclusive)")
    ap.add_argument("--scale", type=float, default=0.5, help="output size factor (default 0.5)")
    ap.add_argument("--fps", type=float, help="html engine: override fps")
    ap.add_argument("--composition", default="Main", help="remotion composition id (default Main)")
    ap.add_argument("--entry", default="src/index.ts", help="remotion entry file (default src/index.ts)")
    ap.add_argument("--audio", help="html engine: audio file to mux (same timeline)")
    ap.add_argument("--seams", help="comma-separated seam times in seconds")
    ap.add_argument("--beats", help="beats file; beats inside the range become seams")
    ap.add_argument("--expect", action="append", default=[], help="T=<transition-id>: compare the motion from T with that library transition (repeatable)")
    ap.add_argument("--library", default=DEFAULT_LIB, help="library folder (default $DIRECTOR_LIBRARY or <skill>/library)")
    ap.add_argument("--out", help="preview root (default <project>/preview or <input dir>/preview)")
    ap.add_argument("--tiles", type=int, default=24, help="tiles in the contact sheet (default 24)")
    ap.add_argument("--strict", action="store_true", help="exit 1 when there are smoothness findings")
    a = ap.parse_args()
    # ---- validate before any side effect
    if a.t1 <= a.t0 or a.t0 < 0: ap.error("--to must be greater than --from, both >= 0")
    if not 0 < a.scale <= 2: ap.error("--scale must be in (0, 2]")
    if a.engine in ("remotion", "html"):
        if not a.project: ap.error(f"--project is required for engine {a.engine}")
        a.project = pathlib.Path(a.project).resolve()
        if not a.project.is_dir(): ap.error(f"project folder not found: {a.project}")
        if a.engine == "remotion" and not (a.project / a.entry).exists(): ap.error(f"remotion entry not found: {a.project / a.entry}")
        if a.engine == "remotion" and not (a.project / "node_modules" / "@remotion" / "cli").exists():
            ap.error(f"remotion is not installed in {a.project} (run npm install there)")
        if a.engine == "html" and not (a.project / "render.mjs").exists(): ap.error(f"{a.project} has no render.mjs (copy templates/html-starter)")
    else:
        if not a.input: ap.error("--input is required for engine video")
        a.input = pathlib.Path(a.input).resolve()
        if not a.input.is_file(): ap.error(f"input not found: {a.input}")
    if a.audio and not pathlib.Path(a.audio).is_file(): ap.error(f"audio not found: {a.audio}")
    a.expect_parsed = []
    for e in a.expect:
        if "=" not in e: ap.error(f"--expect needs T=<transition-id>, got {e!r}")
        t, tid = e.split("=", 1)
        try: t = float(t)
        except ValueError: ap.error(f"--expect time is not a number: {t!r}")
        try: a.expect_parsed.append((t, RC.load_transition(a.library, tid)))
        except RC.Fail as ex: ap.error(str(ex))
    a.seam_list = []
    if a.seams:
        try: a.seam_list = [float(x) for x in a.seams.split(",") if x.strip()]
        except ValueError: ap.error("--seams must be comma-separated numbers")
    beats_file = pathlib.Path(a.beats) if a.beats else (a.project / "beats.json" if a.project and (a.project / "beats.json").exists() else None)
    if a.beats and not beats_file.exists(): ap.error(f"beats file not found: {beats_file}")
    a.beats_file = beats_file
    for tool in ("ffmpeg", "ffprobe") + (("node", "npx") if a.engine != "video" else ()):
        if not shutil.which(tool): ap.error(f"{tool} not found on PATH")
    root = pathlib.Path(a.out).resolve() if a.out else ((a.project if a.project else a.input.parent) / "preview")
    a.root = root
    return a


def read_beats(path):
    j = json.loads(pathlib.Path(path).read_text())
    lst = j if isinstance(j, list) else j.get("beats", [])
    fps = (None if isinstance(j, list) else j.get("fps")) or 60
    out = []
    for b in lst:
        t = b.get("t_s") if b.get("t_s") is not None else b.get("start_s")  # start_s: Director's edit/beats.json
        if t is None:
            f = b.get("frame") if b.get("frame") is not None else b.get("start_f")
            t = f / fps if f is not None else None
        if t is not None: out.append((str(b.get("id", "")), float(t)))
    return out


def remotion_comp_info(a):
    r = subprocess.run(["npx", "remotion", "compositions", a.entry], cwd=a.project, capture_output=True, text=True)
    for line in r.stdout.splitlines():
        m = re.match(rf"\s*{re.escape(a.composition)}\s+([\d.]+)\s+(\d+)x(\d+)\s+(\d+)", line)
        if m: return {"fps": float(m.group(1)), "w": int(m.group(2)), "h": int(m.group(3)), "frames": int(m.group(4))}
    raise RC.Fail(f"composition '{a.composition}' not found; `remotion compositions` said: {(r.stdout + r.stderr).strip()[-400:]}")


def render_range(a, out_mp4):
    """Render [t0, t1) of the engine into out_mp4. Returns (fps, log)."""
    if a.engine == "remotion":
        info = remotion_comp_info(a)
        fps = info["fps"]
        f0, f1 = int(round(a.t0 * fps)), int(round(a.t1 * fps)) - 1
        if f0 >= info["frames"]: raise RC.Fail(f"--from {a.t0}s is past the composition end ({info['frames'] / fps:.2f}s)")
        f1 = min(f1, info["frames"] - 1)
        cmd = ["npx", "remotion", "render", a.entry, a.composition, str(out_mp4), f"--frames={f0}-{f1}", f"--scale={a.scale}", "--log=error"]
        r = subprocess.run(cmd, cwd=a.project, capture_output=True, text=True)
        if r.returncode != 0 or not out_mp4.exists(): raise RenderError("remotion render failed: " + (r.stderr or r.stdout).strip()[-800:])
        return fps, r.stdout[-400:]
    if a.engine == "html":
        cmd = ["node", "render.mjs", "--out", str(out_mp4), "--from", str(a.t0), "--to", str(a.t1), "--scale", str(a.scale)]
        if a.fps: cmd += ["--fps", str(a.fps)]
        if a.audio: cmd += ["--audio", str(pathlib.Path(a.audio).resolve())]
        r = subprocess.run(cmd, cwd=a.project, capture_output=True, text=True)
        if r.returncode != 0 or not out_mp4.exists(): raise RenderError("html render failed: " + (r.stderr or r.stdout).strip()[-800:])
        fps = RC.RA.probe(str(out_mp4))["fps"]
        return fps, r.stdout[-400:]
    meta = RC.RA.probe(str(a.input))
    if a.t0 >= meta["duration_s"]: raise RC.Fail(f"--from {a.t0}s is past the end of the input ({meta['duration_s']:.2f}s)")
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{a.t0:.4f}", "-i", str(a.input), "-t", f"{a.t1 - a.t0:.4f}",
           "-vf", f"scale=trunc(iw*{a.scale}/2)*2:-2", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", str(out_mp4)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0: raise RenderError("ffmpeg cut failed: " + r.stderr.strip()[-600:])
    return meta["fps"], ""


class RenderError(Exception):
    pass


def main():
    a = parse()
    t_wall = time.time()
    final, stage = RC.next_version_dir(a.root)
    try:
        mp4 = stage / "preview.mp4"
        fps, log = render_range(a, mp4)
        t_render = time.time() - t_wall
        probe = RC.ffprobe_json(mp4)
        has_audio = any(s["codec_type"] == "audio" for s in probe["streams"])
        m = RC.measure(str(mp4))
        n = len(m["rows"]); fps = m["fps"]
        # seams
        seams = list(a.seam_list)
        beat_names = {}
        if a.beats_file:
            for bid, t in read_beats(a.beats_file):
                if a.t0 <= t < a.t1: seams.append(t); beat_names[round(t, 3)] = bid
        seams += [t for t, _ in a.expect_parsed]
        auto = False
        if not seams:
            auto = True
            seams = [c / fps + a.t0 for c in m["cuts"]]
            cam = [r["cam"] for r in m["rows"]]
            for i in range(1, n):
                if cam[i] > 0.35 >= cam[i - 1]: seams.append(i / fps + a.t0)
        seams = sorted({round(s, 3) for s in seams if a.t0 <= s < a.t1})
        findings = RC.smooth_findings(m, t_offset=a.t0, seams=seams)
        comps = [RC.compare_to_transition(m, t, spec, t_offset=a.t0) for t, spec in a.expect_parsed]
        # pictures
        tw = 180 if RC.RA.probe(str(mp4))["height"] > RC.RA.probe(str(mp4))["width"] else 240
        ims = RC.thumbs(str(mp4), tw)[:n]
        flag_frames = {f["frame"] for f in findings if f["severity"] != "INFO"}
        for f in findings:
            if f["kind"] == "still": flag_frames |= set(range(f["frame"], f["frame"] + f.get("frames", 1)))
        k = max(1, a.tiles)
        idx = sorted({min(n - 1, int(round(i * (n - 1) / max(1, k - 1)))) for i in range(k)})
        step = max(1, (n - 1) // max(1, k - 1))
        flags = [any(j in flag_frames for j in range(i - step // 2, i + step // 2 + 1)) for i in idx]
        RC.tile_sheet([ims[i] for i in idx], [f"{i / fps + a.t0:.3f}s" for i in idx], 6, stage / "sheet.jpg", flags=flags,
                      title=f"{a.engine} {a.t0:.2f}-{a.t1:.2f}s · {n} frames @ {fps:g} fps · tiles every ~{step} f · red = finding")
        cam = [r["speed"] for r in m["rows"]]; peak = max(cam) or 1
        seam_files = []
        for si, s in enumerate(seams, 1):
            c = int(round((s - a.t0) * fps)); lo, hi = max(0, c - int(0.2 * fps)), min(n, c + int(0.2 * fps) + 1)
            fr = list(range(lo, hi))
            if not fr: continue
            name = f"seam_{si:02d}.jpg"
            label = beat_names.get(round(s, 3), "")
            RC.tile_sheet([ims[i] for i in fr], [f"{i / fps + a.t0:.3f}" + ("*" if i == c else "") for i in fr], 8, stage / name,
                          flags=[i in flag_frames for i in fr], bars=[cam[i] / peak for i in fr],
                          title=f"seam {si} @ {s:.3f}s {label} · every frame · bar = speed (peak {peak:.1f} px/f) · * = seam frame")
            seam_files.append((s, label, name))
        RC.profile_png(cam, [r["diff"] for r in m["rows"]], fps, a.t0, seams, findings, stage / "profile.png", cuts=m["cuts"])
        # report
        warn_audio = not has_audio
        res = {"engine": a.engine, "range_s": [a.t0, a.t1], "scale": a.scale, "fps": fps, "frames": n, "render_s": round(t_render, 1),
               "total_s": None, "has_audio": has_audio, "seams": seams, "seams_auto": auto, "cuts_s": [round(c / fps + a.t0, 3) for c in m["cuts"]],
               "findings": findings, "transition_checks": [{k2: v for k2, v in c.items() if not k2.startswith("progress") and k2 != "t"} for c in comps],
               "motion_segments": [{k2: s[k2] for k2 in ("channel", "start_s", "dur_s", "amount", "overshoot_pct")} | {"start_s": round(s["start_s"] + a.t0, 3), "authored": s.get("authored")} for s in m["segments"]]}
        if a.engine == "video":                                   # project.py show matches the report to exactly this render
            stt = pathlib.Path(a.input).stat()
            res.update({"input": str(a.input), "input_mtime": stt.st_mtime, "input_size": stt.st_size})
        res["total_s"] = round(time.time() - t_wall, 1)
        (stage / "report.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        write_report(stage, final, a, res, seam_files)
        RC.commit_dir(stage, final)
    except RenderError as e:
        shutil.rmtree(stage, ignore_errors=True)
        print(f"preview.py: {e}", file=sys.stderr); sys.exit(3)
    except RC.Fail as e:
        shutil.rmtree(stage, ignore_errors=True)
        print(f"preview.py: {e}", file=sys.stderr); sys.exit(2)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    nf = sum(f["severity"] != "INFO" for f in findings)
    print(f"preview -> {final}  ({n} frames, render {res['render_s']} s, total {res['total_s']} s)")
    print(f"  {nf} smoothness warning(s), {len(findings) - nf} info" + (f": " + ", ".join(f"{f['kind']}@{f['t']}s" for f in findings[:8]) if findings else ""))
    for c in res["transition_checks"]:
        print(f"  transition {c['id']}: {c['verdict']}" + (f" (rmse {c['rmse']}, 10-90% {c['t10_90_measured_s']}s vs {c['t10_90_expected_s']}s)" if "rmse" in c else f" ({c.get('note')})"))
    if warn_audio: print("  WARNING: preview has NO audio — judge motion with sound (add --audio or an audio track)")
    sys.exit(1 if (a.strict and nf) else 0)


def write_report(stage, final, a, r, seam_files):
    L = [f"# Preview {final.name}: {a.engine} {a.t0:.2f}–{a.t1:.2f} s", "",
         f"- {r['frames']} frames @ {r['fps']:g} fps, scale {a.scale}; render {r['render_s']} s, total {r['total_s']} s",
         f"- Audio: {'yes' if r['has_audio'] else '**NO — motion previews without sound mislead; add the mix (negative: vorschau-ohne-sound-design)**'}",
         f"- Seams checked: {', '.join(f'{s:.3f}' for s in r['seams']) or 'none'}" + (" (auto: cuts + move starts)" if r["seams_auto"] else ""),
         f"- Cuts detected: {', '.join(map(str, r['cuts_s'])) or 'none'}", "",
         "Files: `sheet.jpg` (overview), " + ", ".join(f"`{n}` (seam {s:.3f}s {l})" for s, l, n in seam_files) + ", `profile.png`, `preview.mp4`.", "",
         "## Smooth check on the rendered pixels", ""]
    if r["findings"]:
        L += ["| t (s) | kind | value | at seam | library negative | note |", "|---|---|---|---|---|---|"]
        for f in r["findings"]:
            L.append(f"| {f['t']} | {f['kind']} | {f['value']} | {'yes' if f['at_seam'] else ''} | `{f['negative']}` | {f['note']} |")
    else:
        L.append("No dead-still runs, velocity jumps, start/end snaps or camera overshoot measured in this range.")
    if r["transition_checks"]:
        L += ["", "## Measured motion vs library transition", "", "| id | prop | curve | rmse | max dev | 10–90 % measured / expected (s) | verdict |", "|---|---|---|---|---|---|---|"]
        for c in r["transition_checks"]:
            if "rmse" in c:
                cv = c["curve"].get("name") or c["curve"].get("type")
                L.append(f"| `{c['id']}` | {c['prop']} | {cv} | {c['rmse']} | {c['max_dev']} | {c['t10_90_measured_s']} / {c['t10_90_expected_s']} | {c['verdict']} |")
            else:
                L.append(f"| `{c['id']}` | – | – | – | – | {c.get('note')} | {c['verdict']} |")
    L += ["", "## Measured vs needs eyes", "",
          "- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.",
          "- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; "
          "taste, readability and whether a still is an intended pause need a human look at the seam strips.",
          "- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; "
          "end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %."]
    (stage / "report.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
