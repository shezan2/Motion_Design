#!/usr/bin/env python3
"""Ground truth for ref_compare.py: two synthetic clips that differ in known ways.

  python3 selftest_compare.py [--keep DIR]

Clip A (original) and clip B (rebuild), 30 fps, 1080x1920 scaled down, a textured card on a textured
background, camera pans/zooms by moving the whole picture:
  move 1  pan right 1.0-1.6 s      B starts 3 frames late
  move 2  zoom in 2.4-3.0 s        B takes 1.5x as long (same start)
  move 3  pan left 3.8-4.4 s       A springs 10 % past and settles, B lands without overshoot
  move 4  pan down 5.2-5.8 s       identical (must NOT be reported)
  change  hard cut at 6.6 s        B dissolves over 8 frames instead
Also: A against A must report nothing.
"""
import argparse, json, math, pathlib, shutil, subprocess, sys, tempfile
import numpy as np
import cv2

HERE = pathlib.Path(__file__).resolve().parent
FPS, W, H, DUR = 30, 360, 640, 7.6


def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def spring(u, os_=0.10):
    u = min(1, max(0, u))
    if u <= 0: return 0.0
    z = 0.45; wn = 9.0; wd = wn * math.sqrt(1 - z * z); t = u * 1.2
    v = 1 - math.exp(-z * wn * t) * (math.cos(wd * t) + z / math.sqrt(1 - z * z) * math.sin(wd * t))
    return v if u < 1 else 1.0


def texture(seed, w, h):
    r = np.random.default_rng(seed)
    base = cv2.resize(r.integers(0, 255, (h // 16, w // 16, 3), dtype=np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    for _ in range(140):
        c = tuple(int(x) for x in r.integers(0, 255, 3)); p = (int(r.integers(0, w)), int(r.integers(0, h)))
        cv2.circle(base, p, int(r.integers(6, 30)), c, -1)
        cv2.rectangle(base, p, (p[0] + int(r.integers(10, 60)), p[1] + int(r.integers(10, 60))), c[::-1], 2)
    return base


def cam(t, variant):
    """camera x, y (px) and zoom at time t for variant 'A' or 'B'."""
    late = 3 / FPS if variant == "B" else 0.0
    x = 120 * ease((t - 1.0 - late) / 0.6)
    d2 = 0.6 * (1.5 if variant == "B" else 1.0)
    z = 1 + 0.35 * ease((t - 2.4) / d2)
    x -= 140 * (spring((t - 3.8) / 0.6) if variant == "A" else ease((t - 3.8) / 0.6))
    y = 110 * ease((t - 5.2) / 0.6)
    return x, y, z


def render(path, variant):
    big = texture(1, W * 3, H * 3); other = texture(7, W * 3, H * 3)
    vw = cv2.VideoWriter(str(path.with_suffix(".avi")), cv2.VideoWriter_fourcc(*"MJPG"), FPS, (W, H))
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        x, y, z = cam(t, variant)
        def view(img):
            M = np.float32([[z, 0, W / 2 - z * (W * 1.5 + x)], [0, z, H / 2 - z * (H * 1.5 + y)]])
            return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
        f = view(big)
        if variant == "A" and t >= 6.6: f = view(other)
        if variant == "B" and t >= 6.6 - 4 / FPS:
            a = min(1.0, (t - (6.6 - 4 / FPS)) / (8 / FPS)); f = cv2.addWeighted(view(big), 1 - a, view(other), a, 0)
        vw.write(f)
    vw.release()
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(path.with_suffix(".avi")), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(path)], check=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--keep", default=None); a = ap.parse_args()
    d = pathlib.Path(a.keep) if a.keep else pathlib.Path(tempfile.mkdtemp(prefix="cmp_selftest_"))
    d.mkdir(parents=True, exist_ok=True)
    A, B = d / "A.mp4", d / "B.mp4"
    render(A, "A"); render(B, "B")
    def run(o, r, out):
        subprocess.run([sys.executable, str(HERE / "ref_compare.py"), str(o), str(r), str(out), "--force", "--top", "0"], check=True, capture_output=True)
        return json.loads((out / "compare.json").read_text())
    res = run(A, B, d / "AB"); same = run(d / "AB" / "original", d / "AB" / "original", d / "AA")
    W_ = res["windows"]
    def win(t): return next((w for w in W_ if w["start_s"] <= t <= w["end_s"]), None)
    checks = []
    def check(name, ok, info=""): checks.append((name, bool(ok), info)); print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info else ""))
    check("time offset ~0", abs(res["offset_s"]) <= 0.04, res["offset_s"])
    w1 = win(1.3); m1 = (w1 or {}).get("channels", {}).get("x", {})
    check("move 1: 3 frames late", w1 and 2 <= m1.get("t50_f", 0) <= 4, m1.get("t50_f"))
    w2 = win(2.7); m2 = (w2 or {}).get("channels", {}).get("zoom", {})
    check("move 2: 1.5x slower", w2 and 1.3 <= m2.get("dur_ratio", 0) <= 1.7, m2.get("dur_ratio"))
    w3 = win(4.1); m3 = (w3 or {}).get("channels", {}).get("x", {})
    check("move 3: overshoot lost", w3 and m3.get("overshoot_orig_pct", 0) >= 5 and m3.get("overshoot_rebuild_pct", 99) < 2,
          f"{m3.get('overshoot_orig_pct')} vs {m3.get('overshoot_rebuild_pct')}")
    w4 = win(5.5)
    check("move 4: identical, not reported", w4 is not None and not w4["findings"], (w4 or {}).get("findings"))
    w5 = win(6.6)
    check("hard cut vs dissolve reported", w5 and any("hard" in f or "soft" in f or "picture" in f for f in w5["findings"]), (w5 or {}).get("findings"))
    check("A vs A: nothing reported", same["summary"]["off"] == 0, same["summary"])
    ok = all(c[1] for c in checks)
    print(f"{sum(c[1] for c in checks)}/{len(checks)} {'PASS' if ok else 'FAIL'}")
    if not a.keep: shutil.rmtree(d, ignore_errors=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
