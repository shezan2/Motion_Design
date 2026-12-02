#!/usr/bin/env python3
"""Self-test for the render-level tools (render_check / preview.py / qa.py) and the JS curve port.

  python3 selftest_render.py <work_dir>

1. Curve parity: templates/html-starter/lib/curves.js must give the same values as curves.py (node required).
2. Builds a 1080x1920 60 fps clip with KNOWN defects and checks that they are found on the pixels:
     0.0-0.5 s  pan at a constant 4 px/f           (starts at frame 0: the hook check must see change at once)
     0.5 s      speed jumps to 20 px/f             -> velocity-jump
     0.8 s      stops dead from 20 px/f            -> end-snap
     0.8-1.4 s  nothing moves                      -> still (0.6 s)
     1.5-1.9 s  SWIPE pan -600 px                  -> --expect against a SWIPE transition: PASS
     2.4 s      hard cut;  2.5-3.2 s zoom 1.0->1.3 with SETTLE (8 % overshoot on the whole frame) -> camera-overshoot
     3.4 s      hard cut;  3.5-4.1 s LAND pan -400 px (clean: no finding after 3.4 s)
   plus a clean twin (no jump/snap/still/overshoot) to test the reference comparison gap list.
"""
import json, pathlib, shutil, subprocess, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from curves import LAND, SETTLE, SWIPE, NAMED, settle, bezier, pchip  # noqa: E402
from selftest_ref import texture, view, prog  # noqa: E402

W, H, FPS, DUR = 1080, 1920, 60, 4.5


def parity():
    js = HERE.parent / "templates" / "html-starter" / "lib" / "curves.js"
    if not shutil.which("node"): return None, "node not found"
    us = [i / 50 for i in range(51)]
    code = ("const fs=require('fs'),vm=require('vm');const ctx={};vm.createContext(ctx);vm.runInContext(fs.readFileSync(%s,'utf8'),ctx);const C=ctx.Curves;const us=%s;const o={};for(const k of Object.keys(C.NAMED))o[k]=us.map(C.NAMED[k]);"
            "o.settle12=us.map(C.settle(0.12));o.bez=us.map(C.bezier(.3,.1,.2,1));o.pchip=us.map(C.pchip([[0,0],[.3,.6],[1,1]]));"
            "console.log(JSON.stringify(o))") % (json.dumps(str(js)), json.dumps(us))
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        f = pathlib.Path(td) / "parity.cjs"; f.write_text(code)
        r = subprocess.run(["node", str(f)], capture_output=True, text=True)
    if r.returncode: return False, r.stderr[-300:]
    o = json.loads(r.stdout)
    ref = {k: [f(u) for u in us] for k, f in NAMED.items()}
    ref["settle12"] = [settle(0.12)(u) for u in us]; ref["bez"] = [bezier(.3, .1, .2, 1)(u) for u in us]
    ref["pchip"] = [pchip([[0, 0], [.3, .6], [1, 1]])(u) for u in us]
    err = max(abs(a - b) for k in ref for a, b in zip(ref[k], o[k]))
    return err < 1e-9, f"{len(ref)} curves x {len(us)} samples, max |js - py| = {err:.2e}"


def build(path, clean=False):
    tA, tB, tC = texture(11), texture(12), texture(13)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
    x, base = 1300.0, None
    for i in range(int(DUR * FPS)):
        t = i / FPS
        if t < 2.4:
            if clean:
                x = 1300 + 160 * prog(t, 0.0, 1.2, LAND) + 600 * prog(t, 1.5, 0.4, SWIPE)
            else:
                if t < 0.5: x += 4 / 1.0 if i else 0
                elif t < 0.8: x += 20
                # 0.8-1.5 dead still
                if t >= 1.5:
                    base = x if base is None else base
                    x = base + 600 * prog(t, 1.5, 0.4, SWIPE)
            fr = view(tA, x, 1300, 1.0)
        elif t < 3.4:
            z = 1.0 + 0.3 * prog(t, 2.5, 0.7, (lambda u: u * u * (3 - 2 * u)) if clean else SETTLE)
            fr = view(tB, 1300, 1300, z)
        else:
            fr = view(tC, 1300 + 400 * prog(t, 3.5, 0.6, LAND), 1300, 1.0)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()


def main():
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        print("usage: selftest_render.py [work_dir]\n  JS/Python curve parity + synthetic clip with known defects that preview.py and qa.py must find (~60 s).")
        sys.exit(0)
    work = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "selftest_render").resolve()
    if work.exists() and any(work.iterdir()):
        print(f"selftest_render.py: {work} is not empty; give a new folder", file=sys.stderr); sys.exit(2)
    work.mkdir(parents=True, exist_ok=True)
    ok = True
    def check(name, cond, got):
        nonlocal ok
        print(f"{'PASS' if cond else 'FAIL'}  {name}: {got}"); ok &= bool(cond)
    par, msg = parity()
    if par is None: print(f"SKIP  JS curve parity: {msg}")
    else: check("JS curve port == Python curves", par, msg)
    bad, good = work / "defects.mp4", work / "clean.mp4"
    build(bad); build(good, clean=True)
    # temp library with a SWIPE transition of the same geometry
    lib = work / "lib"; (lib / "transitions").mkdir(parents=True)
    (lib / "transitions" / "test-swipe.json").write_text(json.dumps({"id": "test-swipe", "family": "swipe", "duration_s": 0.4,
        "phases": [{"role": "camera", "target": "camera", "start_s": 0, "dur_s": 0.4, "curve": {"type": "named", "name": "SWIPE"}, "props": {"x": [0, -600]}}]}))
    r = subprocess.run([sys.executable, "-W", "ignore", str(HERE / "preview.py"), "--engine", "video", "--input", str(bad), "--from", "0", "--to", "4.5",
                        "--scale", "0.5", "--expect", "1.5=test-swipe", "--library", str(lib), "--seams", "0.5,0.8,2.4,3.4"], capture_output=True, text=True)
    check("preview.py runs", r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:])
    rep = json.loads((work / "preview" / "v01" / "report.json").read_text())
    F = rep["findings"]
    near = lambda kind, t, tol=0.1: [f for f in F if f["kind"] == kind and abs(f["t"] - t) <= tol]
    check("velocity jump found at 0.5 s", near("velocity-jump", 0.5), [(f["kind"], f["t"]) for f in F if f["t"] < 1.5])
    check("end-snap found at 0.8 s", near("end-snap", 0.8), [(f["kind"], f["t"]) for f in F if f["t"] < 1.5])
    st = near("still", 0.8, 0.05)
    check("dead still 0.8-1.5 s found (~0.7 s)", st and abs(st[0]["value"] - 0.7) <= 0.05, st and st[0]["value"])
    check("whole-frame zoom overshoot found at ~2.5 s", [f for f in F if f["kind"] == "camera-overshoot" and 2.4 <= f["t"] <= 2.7], [(f["kind"], f["t"]) for f in F if 2.3 < f["t"] < 3.4])
    check("hard cuts at 2.4 and 3.4 s", all(any(abs(c - x) <= 1 / FPS for c in rep["cuts_s"]) for x in (2.4, 3.4)) and len(rep["cuts_s"]) == 2, rep["cuts_s"])
    mv = [f for f in F if f["t"] > 3.45 and f["kind"] in ("velocity-jump", "start-jump", "end-snap", "camera-overshoot")]
    check("clean LAND pan after 3.4 s: no jump/snap/overshoot", not mv, [(f["kind"], f["t"]) for f in F if f["t"] > 3.45])
    check("holds after moves are reported as still (1.92, 3.22, 4.1 s)", all(near("still", t, 0.05) for t in (1.917, 3.217, 4.1)), [f["t"] for f in F if f["kind"] == "still"])
    tc = rep["transition_checks"][0]
    check("SWIPE matches library curve on the pixels", tc["verdict"] == "PASS", {k: tc.get(k) for k in ("rmse", "t10_90_measured_s", "t10_90_expected_s")})
    # QA on the defect clip, then reference comparison clean-vs-defects
    r = subprocess.run([sys.executable, "-W", "ignore", str(HERE / "qa.py"), str(bad), "--plan-duration", "4.5"], capture_output=True, text=True)
    qa = json.loads(next((work / "qa" / "defects").glob("v*/report.json")).read_text())
    it = {i["item"]: i for i in qa["items"]}
    check("qa: smoothness WARN on the defect clip", it["smoothness on the render"]["status"] == "WARN", it["smoothness on the render"]["value"])
    check("qa: hook sees change at 0 s", it["visual change in the first 1.5 s"]["status"] == "PASS", it["visual change in the first 1.5 s"]["value"])
    check("qa: no audio is a WARN", it["audio stream"]["status"] == "WARN", it["audio stream"]["value"])
    check("qa: duration vs plan PASS", it["duration vs plan"]["status"] == "PASS", it["duration vs plan"]["value"])
    check("qa: exit code 0 without FAIL", r.returncode == 0, r.returncode)
    subprocess.run([sys.executable, "-W", "ignore", str(HERE / "ref_analyze.py"), str(bad), str(work / "ref_defects"), "--slug", "defects"], capture_output=True, text=True, check=True)
    r = subprocess.run([sys.executable, "-W", "ignore", str(HERE / "qa.py"), str(good), "--reference", str(work / "ref_defects" / "analysis.json")], capture_output=True, text=True)
    qa2 = json.loads(next((work / "qa" / "clean").glob("v*/report.json")).read_text())
    it2 = {i["item"]: i for i in qa2["items"]}
    check("reference: cut times match", it2.get("cuts on the reference times (±0.1 s)", {}).get("status") == "PASS", it2.get("cuts on the reference times (±0.1 s)", {}).get("value"))
    check("reference: gap list names the differing moves", any("move @" in g for g in qa2["gaps"]), qa2["gaps"][:4])
    print("\nALL PASS" if ok else "\nSOME CHECKS FAILED"); sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
