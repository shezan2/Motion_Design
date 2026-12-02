#!/usr/bin/env python3
"""Self-test for ref_analyze.py against a synthetic reference with KNOWN motion (ground truth).

  python3 selftest_ref.py <work_dir>

Builds a 1080x1920 60 fps clip:
  shot A 0.0-1.5 s   pan x -400 px @1080 over 0.6 s from 0.3 s, curve LAND
  cut    1.5 s       hard cut to a different texture, beep exactly on the cut
  shot B 1.5-3.0 s   zoom 1.0 -> 1.3 over 0.7 s from 1.8 s, curve SETTLE (8 % overshoot)
  flash  3.0 s       2 white frames, then shot C, beep 40 ms BEFORE the flash
  shot C 3.0-4.5 s   whip pan x +900 px over 0.25 s from 3.6 s, curve WHIP, directional motion blur
and checks that the analysis recovers cuts, durations, curve family, overshoot and SFX offsets.
"""
import json, math, pathlib, subprocess, sys
import numpy as np
import cv2

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from curves import LAND, SETTLE, WHIP  # noqa: E402

W, H, FPS, DUR = 1080, 1920, 60, 4.5


def texture(seed, size=2600):
    rng = np.random.default_rng(seed)
    base = cv2.resize(rng.integers(0, 255, (size // 40, size // 40, 3), dtype=np.uint8), (size, size), interpolation=cv2.INTER_CUBIC)
    noise = rng.integers(0, 60, (size, size, 1), dtype=np.uint8)
    img = cv2.add(base, np.repeat(noise, 3, axis=2))
    for _ in range(400):  # corners for the tracker
        x, y, r = rng.integers(0, size, 2).tolist() + [int(rng.integers(8, 40))]
        cv2.rectangle(img, (x, y), (x + r, y + r), tuple(int(c) for c in rng.integers(0, 255, 3)), -1)
    return img


def view(tex, cx, cy, zoom):
    s = tex.shape[0]
    M = np.float32([[zoom, 0, W / 2 - zoom * cx], [0, zoom, H / 2 - zoom * cy]])
    return cv2.warpAffine(tex, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def prog(t, a, d, c):
    u = (t - a) / d
    return 0.0 if u <= 0 else 1.0 if u >= 1 else c(u)


def build(work):
    tA, tB, tC = texture(1), texture(2), texture(3)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(work / "video.mp4")], stdin=subprocess.PIPE)
    prev_x = None
    for i in range(int(DUR * FPS)):
        t = i / FPS
        if t < 1.5:
            x = 1300 + 400 * prog(t, 0.3, 0.6, LAND)          # camera moves right -> content moves left
            fr = view(tA, x, 1300, 1.0)
        elif t < 3.0:
            z = 1.0 + 0.3 * prog(t, 1.8, 0.7, SETTLE)
            fr = view(tB, 1300, 1300, z)
        else:
            if i < int(3.0 * FPS) + 2:
                fr = np.full((H, W, 3), 255, np.uint8)
            else:
                x = 900 - 900 * prog(t, 3.6, 0.25, WHIP)
                fr = view(tC, x + 400, 1300, 1.0)
                if prev_x is not None and abs(x - prev_x) > 4:   # directional blur proportional to velocity
                    k = int(min(120, abs(x - prev_x)))
                    ker = np.zeros((1, k), np.float32); ker[0, :] = 1.0 / k
                    fr = cv2.filter2D(fr, -1, ker)
                prev_x = x
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    # audio: beeps on the cut (1.5) and 40 ms before the flash (2.96), 30 ms long
    sr = 48000
    y = np.zeros(int(DUR * sr), np.float32)
    for t0 in (1.5, 2.96):
        n0 = int(t0 * sr); n = int(0.03 * sr)
        y[n0:n0 + n] = 0.5 * np.sin(2 * np.pi * 1200 * np.arange(n) / sr)
    (work / "beeps.f32").write_bytes(y.tobytes())
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(work / "video.mp4"), "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", str(work / "beeps.f32"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(work / "ref.mp4")], check=True)


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Ground-truth self-test for ref_analyze.py (synthetic clip, no network).")
    ap.add_argument("work", nargs="?", default="selftest_ref", help="work folder (created; must be empty or not exist)")
    a = ap.parse_args()
    work = pathlib.Path(a.work)
    if work.exists() and any(work.iterdir()):
        sys.exit(f"error: work folder {work} is not empty (pick a new one)")
    work.mkdir(parents=True, exist_ok=True)
    build(work)
    subprocess.run([sys.executable, str(HERE / "ref_analyze.py"), str(work / "ref.mp4"), str(work / "out"), "--slug", "groundtruth"], check=True)
    r = json.loads((work / "out" / "analysis.json").read_text())
    ok = True
    def check(name, cond, got):
        nonlocal ok
        print(f"{'PASS' if cond else 'FAIL'}  {name}: {got}"); ok &= bool(cond)
    cuts = r["cuts_s"]
    check("hard cut at 1.50 s", any(abs(c - 1.5) <= 1 / FPS for c in cuts), cuts)
    check("cut/flash at 3.00 s", any(abs(c - 3.0) <= 2 / FPS for c in cuts + r["flashes_s"]), cuts + r["flashes_s"])
    segs = r["motion_segments"]
    pan = [s for s in segs if s["channel"] == "x" and s["start_s"] < 1.5]
    check("pan A found, amount ~ -400 px", pan and abs(abs(pan[0]["amount"]) - 400) < 40, pan and pan[0]["amount"])
    check("pan A duration ~0.6 s (+tail)", pan and 0.5 <= pan[0]["dur_s"] <= 1.0, pan and pan[0]["dur_s"])
    check("pan A best fit is a decelerating curve (LAND/expo/quint/bezier)", pan and pan[0]["fits"][0]["rmse"] < 0.05, pan and pan[0]["fits"][0])
    au = pan and pan[0].get("authored")
    check("pan A authored = LAND, start 0.30 s, dur 0.60 s", au and au["curve"] == "LAND" and abs(au["start_s"] - 0.3) <= 0.009 and abs(au["dur_s"] - 0.6) <= 0.04, au)
    zoom = [s for s in segs if s["channel"] == "scale" and 1.5 < s["start_s"] < 3.0]
    check("zoom B amount ~1.3x", zoom and abs(zoom[0]["amount"] - 1.3) < 0.05, zoom and zoom[0]["amount"])
    check("zoom B overshoot ~8 %", zoom and 4 <= zoom[0]["overshoot_pct"] <= 12, zoom and zoom[0]["overshoot_pct"])
    whip = [s for s in segs if s["channel"] == "x" and s["start_s"] > 3.0]
    check("whip C found, amount ~ +900 px", whip and abs(abs(whip[0]["amount"]) - 900) < 150, whip and whip[0]["amount"])
    auw = whip and whip[0].get("authored")
    check("whip C authored = WHIP, start 3.60 s, dur 0.25 s", auw and auw["curve"] == "WHIP" and abs(auw["start_s"] - 3.6) <= 0.009 and abs(auw["dur_s"] - 0.25) <= 0.03, auw)
    auz = zoom and zoom[0].get("authored")
    check("zoom B authored = settle ~8 %, start 1.80 s, dur 0.70 s", auz and auz["curve"].startswith(("settle", "SETTLE")) and abs(auz["start_s"] - 1.8) <= 0.017 and abs(auz["dur_s"] - 0.7) <= 0.06, auz)
    tr = r["transitions"]
    cut_tr = [t for t in tr if abs(t["t"] - 1.5) < 0.05]
    check("SFX offset on cut ~0 s", cut_tr and cut_tr[0]["sfx_offset_s"] is not None and abs(cut_tr[0]["sfx_offset_s"]) <= 0.02, cut_tr and cut_tr[0]["sfx_offset_s"])
    fl_tr = [t for t in tr if abs(t["t"] - 3.0) < 0.05]
    check("SFX offset on flash ~ -0.04 s", fl_tr and fl_tr[0]["sfx_offset_s"] is not None and abs(fl_tr[0]["sfx_offset_s"] + 0.04) <= 0.02, fl_tr and fl_tr[0]["sfx_offset_s"])
    check("flash classified as light-burst", fl_tr and fl_tr[0]["family_guess"] == "light-burst", fl_tr and fl_tr[0]["family_guess"])
    print("\nALL PASS" if ok else "\nSOME CHECKS FAILED"); sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
