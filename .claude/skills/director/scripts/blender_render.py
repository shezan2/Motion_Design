#!/usr/bin/env python3
"""Render a Blender scene headless into a PNG sequence + MP4 (or alpha MOV for overlays in Remotion/ffmpeg).

  python3 blender_render.py <scene.py> <out_dir> [--duration 2.0 | --frames 1-60] [--fps 30] [--res 1080x1920]
                            [--engine eevee|cycles|workbench] [--samples 32] [--alpha] [--motion-blur]
                            [--still N] [--blend base.blend] [--params '{"word":"GELD"}'] [--save-blend] [--force]
  python3 blender_render.py --probe          # Blender path + version, nothing rendered

The scene script is plain Python run inside Blender with helpers already defined:
  clear() camera(loc, look, lens) world(rgb) light(...) text(body, size, depth) material(obj, rgb, ...)
  animate(obj, "location", t0, t1, v0, v1, curve="easeOutCubic"|{"type":"spring",...})   # library curves, baked per frame
  sec(t) FPS W H DURATION PARAMS curves bpy scene
Starter: <skill>/templates/blender-starter/scene.py. Output: <out_dir>/frames/, <out_dir>/render.mp4|render_alpha.mov,
<out_dir>/render.json (settings, Blender version, seconds). Same inputs -> same frames (fixed seeds).
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config  # noqa: E402


def die(msg, code=2):
    print("error: " + msg, file=sys.stderr); sys.exit(code)


def blender_path():
    return config.tool("blender")


def probe(bl):
    try:
        r = subprocess.run([bl, "-b", "--factory-startup", "--version"], capture_output=True, text=True, timeout=120,
                           stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, str(e)
    m = re.search(r"Blender (\d+)\.(\d+)(?:\.(\d+))?", r.stdout)
    return (tuple(int(x or 0) for x in m.groups()) if m else None), r.stdout.strip().splitlines()[0] if r.stdout.strip() else r.stderr[-200:]


def parse_frames(s):
    m = re.fullmatch(r"(\d+)-(\d+)", s or "")
    if not m or int(m.group(2)) < int(m.group(1)): die(f"--frames must look like 1-60, got {s!r}")
    return int(m.group(1)), int(m.group(2))


def parse_res(s):
    m = re.fullmatch(r"(\d+)x(\d+)", s or "")
    if not m: die(f"--res must look like 1080x1920, got {s!r}")
    return int(m.group(1)), int(m.group(2))


def encode(frames_dir, out, fps, alpha, first):
    ff = config.tool("ffmpeg")
    if not ff: die("ffmpeg not found; PNG frames are in " + str(frames_dir), 1)
    src = ["-framerate", str(fps), "-start_number", str(first), "-i", str(frames_dir / "f_%04d.png")]
    if alpha:   # ProRes 4444 keeps alpha reliably (VP9 alpha silently turns opaque on many builds)
        cmd = [ff, "-nostdin", "-v", "error", "-y", *src, "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", str(out)]
    else:
        cmd = [ff, "-nostdin", "-v", "error", "-y", *src, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14",
               "-preset", "medium", "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: die("ffmpeg failed: " + r.stderr[-400:], 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 epilog="See the module docstring (--help shows it) for the scene helper API.")
    ap.add_argument("scene", nargs="?", help="scene script (Python run inside Blender)")
    ap.add_argument("out", nargs="?", help="output folder")
    ap.add_argument("--probe", action="store_true", help="print Blender path and version, render nothing")
    ap.add_argument("--duration", type=float, default=None, help="seconds (default 2.0, ignored with --frames)")
    ap.add_argument("--frames", default=None, help="frame range, e.g. 1-60")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--res", default="1080x1920")
    ap.add_argument("--engine", choices=["eevee", "cycles", "workbench"], default="eevee")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--alpha", action="store_true", help="transparent background -> render_alpha.mov (ProRes 4444)")
    ap.add_argument("--motion-blur", action="store_true")
    ap.add_argument("--still", type=int, default=None, help="render only this frame (look check) -> frames/still_NNNN.png")
    ap.add_argument("--blend", default=None, help="open this .blend first instead of the factory scene")
    ap.add_argument("--params", default=None, help="JSON object passed to the scene as PARAMS")
    ap.add_argument("--save-blend", action="store_true", help="also save <out>/scene.blend for opening in Blender")
    ap.add_argument("--force", action="store_true", help="overwrite an existing render in <out>")
    ap.add_argument("--timeout", type=int, default=3600)
    a = ap.parse_args()

    bl = blender_path()
    if a.probe:
        if not bl: die("Blender not found (PATH, $DIRECTOR_BLENDER, profile 'tools' or the default install path)", 1)
        v, line = probe(bl)
        print(json.dumps({"blender": bl, "version": ".".join(map(str, v)) if v else None, "line": line}))
        return
    if not a.scene or not a.out: ap.error("scene and out are required (or --probe)")
    scene = Path(a.scene).expanduser().resolve()
    if not scene.is_file(): die(f"scene script not found: {scene}")
    if a.blend and not Path(a.blend).expanduser().is_file(): die(f"--blend not found: {a.blend}")
    try:
        params = json.loads(a.params) if a.params else {}
        if not isinstance(params, dict): raise ValueError
    except ValueError:
        die("--params must be a JSON object")
    if not bl: die("Blender not found (PATH, $DIRECTOR_BLENDER, profile 'tools' or the default install path); run doctor.py", 1)
    res = parse_res(a.res)
    frames = parse_frames(a.frames) if a.frames else (1, max(1, round((a.duration or 2.0) * a.fps)))
    out = Path(a.out).expanduser().resolve(); fdir = out / "frames"
    if fdir.exists() and any(fdir.iterdir()):
        if not a.force: die(f"{fdir} is not empty; pass --force or use a new folder (preview/vNN)")
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True, exist_ok=True)

    job = dict(scene=str(scene), frames_dir=str(fdir), fps=a.fps, res=res, frames=frames, engine=a.engine,
               samples=a.samples, alpha=a.alpha, motion_blur=a.motion_blur, still=a.still, params=params,
               save_blend=str(out / "scene.blend") if a.save_blend else None)
    cmd = [bl, "-b"] + ([str(Path(a.blend).expanduser())] if a.blend else ["--factory-startup"]) + \
          ["--python-exit-code", "1", "--python", str(HERE / "_blender_inside.py"), "--", json.dumps(job)]
    t0 = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        die(f"Blender did not finish within {a.timeout} s", 1)
    (out / "blender.log").write_text(r.stdout + "\n--- stderr ---\n" + r.stderr, encoding="utf-8")
    ok = re.search(r"DIRECTOR_BLENDER_OK (\S+) (\S+)", r.stdout)
    if r.returncode or not ok:
        err = [l for l in (r.stdout + r.stderr).splitlines() if ("Error" in l or "error" in l) and "Traceback" not in l]
        die("Blender failed (" + str(out / "blender.log") + "): " + " | ".join(err[-4:])[-600:], 1)
    secs = round(time.time() - t0, 1)
    info = dict(scene=str(scene), engine=ok.group(1), blender=ok.group(2), fps=a.fps, res=list(res), frames=list(frames),
                samples=a.samples, alpha=a.alpha, params=params, seconds=secs)
    if a.still is not None:
        info["still"] = str(fdir / f"still_{a.still:04d}.png")
    else:
        n = len(list(fdir.glob("f_*.png")))
        if n != frames[1] - frames[0] + 1: die(f"expected {frames[1] - frames[0] + 1} frames, got {n}", 1)
        video = out / ("render_alpha.mov" if a.alpha else "render.mp4")
        encode(fdir, video, a.fps, a.alpha, frames[0]); info["video"] = str(video); info["frame_count"] = n
    (out / "render.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(json.dumps(info))


if __name__ == "__main__":
    main()
