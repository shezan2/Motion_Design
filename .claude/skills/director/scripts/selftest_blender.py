#!/usr/bin/env python3
"""Self-test for blender_render.py: tiny real renders, no network. Skips (exit 0) when Blender is not installed.

  python3 selftest_blender.py [--work DIR]
Checks: frame count, motion happens, same input -> identical frames, --still, --alpha keeps an alpha channel,
--params reach the scene, a broken scene fails with a readable error instead of a hang.
"""
import argparse, hashlib, json, pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config  # noqa: E402

SCENE = '''clear(); world((0.05, 0.04, 0.06))
o = text(PARAMS.get("word", "AB"), size=1.2, depth=0.2); material(o, (1, 0.4, 0.1)); o.rotation_euler = (math.radians(90), 0, 0)
light("AREA", (3, -5, 6), energy=900); camera((0, -7, 0), (0, 0, 0), 40)
animate(o, "location", 0, DURATION, (-3, 0, 0), (3, 0, 0), curve="easeInOutCubic")
'''


def md5s(d):
    """hash of the decoded pixels (PNG metadata differs between runs)."""
    import cv2
    return [hashlib.md5(cv2.imread(str(p), cv2.IMREAD_UNCHANGED).tobytes()).hexdigest() for p in sorted(d.glob("f_*.png"))]


def main():
    ap = argparse.ArgumentParser(description="Self-test for blender_render.py (skips without Blender)")
    ap.add_argument("--work", default=None); a = ap.parse_args()
    if not config.tool("blender"):
        print("SKIP: Blender not installed"); return
    d = pathlib.Path(a.work) if a.work else pathlib.Path(tempfile.mkdtemp(prefix="bl_selftest_")); d.mkdir(parents=True, exist_ok=True)
    (d / "s.py").write_text(SCENE); (d / "bad.py").write_text("this is not python(\n")
    def run(out, *extra):
        return subprocess.run([sys.executable, str(HERE / "blender_render.py"), str(d / "s.py"), str(d / out), "--res", "160x284",
                               "--frames", "1-8", "--samples", "4", "--force", *extra], capture_output=True, text=True, timeout=600)
    checks = []
    def check(n, ok, info=""): checks.append(ok); print(("PASS " if ok else "FAIL ") + n + (f"  [{info}]" if info and not ok else ""))
    r1 = run("a"); check("render ok", r1.returncode == 0, r1.stderr[-300:])
    if r1.returncode == 0:
        info = json.loads(r1.stdout.strip().splitlines()[-1]); h1 = md5s(d / "a" / "frames")
        check("8 frames + mp4", info.get("frame_count") == 8 and pathlib.Path(info["video"]).stat().st_size > 1000)
        check("object moves", len(set(h1)) > 1)
        r2 = run("b"); check("same input -> identical frames", r2.returncode == 0 and md5s(d / "b" / "frames") == h1)
        r3 = run("c", "--params", '{"word":"XY"}'); check("--params reach the scene", r3.returncode == 0 and md5s(d / "c" / "frames") != h1)
        r4 = run("d", "--still", "4"); check("--still", r4.returncode == 0 and (d / "d" / "frames" / "still_0004.png").exists(), r4.stderr[-200:])
        r5 = run("e", "--alpha")
        pf = subprocess.run([config.tool("ffprobe") or "ffprobe", "-v", "error", "-show_entries", "stream=pix_fmt", "-of", "csv=p=0",
                             str(d / "e" / "render_alpha.mov")], capture_output=True, text=True).stdout.strip() if r5.returncode == 0 else ""
        check("--alpha keeps alpha", pf.startswith("yuva"), pf or r5.stderr[-200:])
    rb = subprocess.run([sys.executable, str(HERE / "blender_render.py"), str(d / "bad.py"), str(d / "f"), "--frames", "1-2", "--force"],
                        capture_output=True, text=True, timeout=300)
    check("broken scene -> readable error", rb.returncode != 0 and "Traceback" not in rb.stderr and "blender.log" in rb.stderr, rb.stderr[-200:])
    print(f"{sum(checks)}/{len(checks)} {'PASS' if all(checks) else 'FAIL'}")
    if not a.work: shutil.rmtree(d, ignore_errors=True)
    sys.exit(0 if all(checks) else 1)


if __name__ == "__main__":
    main()
