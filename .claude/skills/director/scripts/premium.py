#!/usr/bin/env python3
"""Premium check: does the render look made, not templated? Measured on the pixels, side by side with a reference.

  python3 premium.py <render.mp4> [--reference <ref.mp4>] [--out <preview/vNN>] [--fps 4] [--force]
  python3 premium.py <render.mp4> --metrics-only            print the JSON metrics, write nothing

Writes <out>/premium.md (+ premium.json, premium_sheet.jpg = render | reference, 1 frame per second) with
  A. measured, for orientation only: frame 0, detail coverage, largest content block, still share, world changes,
     longest stretch in one world — placed in a corpus of 52 references (reference/premium-calibration.json) and next
     to the reference. Calibration showed these numbers do NOT tell premium from templated (a stock template scores
     above the median), so they never pass or fail anything; an outlier is a prompt to look.
  B. the manual premium checklist from <library>/guides/premium-checks.md as open boxes.
The agent fills every box with [x] PASS or [!] FAIL + evidence (looking at premium_sheet.jpg). `project.py approve preview`
refuses while premium.md is missing, a box is still open, or a FAIL is not marked "accepted by user".
Exit: 0 written · 2 bad input.
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

HERE = Path(__file__).resolve().parent
CAL_F = HERE.parent / "reference" / "premium-calibration.json"
W = 480          # analysis width
TILE = 16        # px tiles at analysis width
DETAIL_STD = 6.0  # luma std inside a tile that counts as "content" (8-bit)


def need_np():
    try:
        import numpy as np  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError:
        raise DirectorError("premium.py needs numpy and Pillow: python3 -m pip install --user numpy pillow")


def frames(video, fps, tmp):
    out = Path(tmp) / "f_%05d.png"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"fps={fps},scale={W}:-2", str(out)],
                       capture_output=True, text=True)
    if r.returncode:
        raise DirectorError(f"ffmpeg could not read {video}: {r.stderr.strip()[:300]}")
    fs = sorted(Path(tmp).glob("f_*.png"))
    if not fs:
        raise DirectorError(f"no frames from {video}")
    # exact frame 0 (fps filter may start mid-interval)
    f0 = Path(tmp) / "first.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"scale={W}:-2", "-frames:v", "1", str(f0)], check=True)
    return f0, fs


def largest_block(mask):
    """largest 4-connected group of content tiles -> (height share, area share)"""
    h, w = mask.shape
    seen = [[False] * w for _ in range(h)]
    best = (0, 0.0, 0.0)
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y][x]:
                continue
            st, seen[y][x], n, y0, y1, x0, x1 = [(y, x)], True, 0, y, y, x, x
            while st:
                cy, cx = st.pop(); n += 1
                y0, y1, x0, x1 = min(y0, cy), max(y1, cy), min(x0, cx), max(x1, cx)
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny][nx]:
                        seen[ny][nx] = True; st.append((ny, nx))
            if n > best[0]:
                best = (n, (y1 - y0 + 1) / h, ((y1 - y0 + 1) * (x1 - x0 + 1)) / (h * w))
    return best[1], best[2]


def frame_stats(path):
    import numpy as np
    from PIL import Image
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    g = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    h, w = g.shape
    th, tw = h // TILE, w // TILE
    t = g[:th * TILE, :tw * TILE].reshape(th, TILE, tw, TILE).std(axis=(1, 3))
    mask = t > DETAIL_STD
    hero_h, hero_a = largest_block(mask)
    small = np.asarray(Image.fromarray(rgb.astype("uint8")).resize((8, 8), Image.BILINEAR), dtype=np.float32)
    return {"cov": float(mask.mean()), "hero_h": hero_h, "hero_a": hero_a, "luma": float(g.mean()),
            "dark": float((g < 8).mean()), "layout": small, "gray": g[::4, ::4]}


def measure(video, fps):
    import numpy as np
    need_np()
    with tempfile.TemporaryDirectory() as tmp:
        f0, fs = frames(video, fps, tmp)
        first = frame_stats(f0)
        st = [frame_stats(f) for f in fs]
        sheet = [str(fs[i]) for i in range(0, len(fs), fps)]
        thumbs = [np.asarray(__import__("PIL.Image", fromlist=["Image"]).open(p).convert("RGB")) for p in sheet]
    dur = len(st) / fps
    still = [float(np.abs(a["gray"] - b["gray"]).mean()) < 0.6 for a, b in zip(st, st[1:])]
    # world change: colour layout distance between samples 1 s apart
    lay = [s["layout"] for s in st]
    dist = [float(np.sqrt(((lay[i] - lay[i - fps]) ** 2).mean())) for i in range(fps, len(lay))]
    wc_thr = load_cal()["world_change_layout_dist"]
    changes, longest, run = 0, 0.0, 0.0
    for d in dist:
        if d > wc_thr:
            changes += 1; run = 0.0
        else:
            run += 1 / fps; longest = max(longest, run)
    med = lambda xs: float(np.median(xs)) if xs else 0.0
    m = {"video": str(video), "duration_s": round(dur, 2), "samples": len(st),
         "frame0_cov": round(first["cov"], 3),
         "cov_median": round(med([s["cov"] for s in st]), 3),
         "cov_p10": round(float(np.percentile([s["cov"] for s in st], 10)), 3),
         "hero_h_median": round(med([s["hero_h"] for s in st]), 3),
         "hero_a_median": round(med([s["hero_a"] for s in st]), 3),
         "still_share": round(sum(still) / max(1, len(still)), 3),
         "world_changes_per_10s": round(changes / max(dur, 0.1) * 10, 2),
         "longest_same_world_s": round(longest + 1, 2),
         "dark_frames_share": round(sum(s["dark"] > 0.6 for s in st) / len(st), 3)}
    return m, thumbs


def load_cal():
    if not CAL_F.exists():
        raise DirectorError(f"missing {CAL_F}")
    return json.loads(CAL_F.read_text())


LABELS = [("frame0_cov", "content in frame 0", "{:.0%}", None),
          ("cov_median", "detail coverage, median (share of the frame with content)", "{:.0%}", "low"),
          ("cov_p10", "detail coverage, emptiest 10 % of the video", "{:.0%}", "low"),
          ("hero_h_median", "largest content block, height share (median)", "{:.0%}", "low"),
          ("still_share", "still sample pairs", "{:.0%}", "high"),
          ("world_changes_per_10s", "world changes per 10 s", "{:.1f}", "low"),
          ("longest_same_world_s", "longest stretch in one world (s)", "{:.1f}", "high")]


def position(v, d):
    for q in ("p10", "p25", "p50", "p75", "p90"):
        if v < d[q]:
            return q
    return ">p90"


def verdicts(m, ref=None):
    """INFO/WARN only. Calibration finding: these statistics do not separate premium from templated (premium-calibration.json),
    so they place the render in the corpus and next to the reference; the verdict is the sheet + checklist."""
    cal = load_cal()["corpus"]
    out = []
    for key, label, fmt, bad_side in LABELS:
        v, d = m[key], cal[key]
        pos = position(v, d)
        txt = f"{label}: {fmt.format(v)} · corpus median {fmt.format(d['p50'])}, you are below {pos}" if pos != ">p90" else \
              f"{label}: {fmt.format(v)} · corpus median {fmt.format(d['p50'])}, above p90"
        if ref is not None:
            txt += f" · reference {fmt.format(ref[key])}"
        outlier = (bad_side == "low" and v < d["p10"]) or (bad_side == "high" and v > d["p90"])
        out.append(("WARN" if outlier else "INFO", txt + (" — outlier: look for the reason on the sheet" if outlier else "")))
    return out


def checklist():
    lib = config.library_dir()[0] or HERE.parent / "library"
    p = Path(lib) / "guides" / "premium-checks.md"
    if not p.exists():
        p = HERE.parent / "library" / "guides" / "premium-checks.md"
    items, sec = [], None
    for line in p.read_text().splitlines():
        if line.startswith("## "):
            sec = line[3:].strip(); items.append(f"\n### {sec}")
        elif line.strip().startswith("- [ ]"):
            items.append(line.strip())
    return "\n".join(items)


def sheet(a, b, path):
    import numpy as np
    from PIL import Image
    rows = []
    n = max(len(a), len(b) if b else 0)
    blank = lambda t: np.full_like(t, 255)
    for i in range(n):
        x = a[i] if i < len(a) else blank(a[0])
        if b:
            y = b[i] if i < len(b) else blank(b[0])
            y = np.asarray(Image.fromarray(y).resize((x.shape[1], int(y.shape[0] * x.shape[1] / y.shape[1]))))
            hh = max(x.shape[0], y.shape[0])
            pad = lambda t: np.pad(t, ((0, hh - t.shape[0]), (0, 0), (0, 0)), constant_values=255)
            x = np.concatenate([pad(x), np.full((hh, 8, 3), 255, np.uint8), pad(y)], axis=1)
        rows.append(np.pad(x, ((0, 6), (0, 0), (0, 0)), constant_values=255))
    cols = 3 if b else 5
    while len(rows) % cols:
        rows.append(np.full_like(rows[0], 255))
    grid = [np.concatenate(rows[i:i + cols], axis=1) for i in range(0, len(rows), cols)]
    Image.fromarray(np.concatenate(grid, axis=0)).save(path, quality=82)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("render"); ap.add_argument("--reference"); ap.add_argument("--out"); ap.add_argument("--fps", type=int, default=4)
    ap.add_argument("--force", action="store_true"); ap.add_argument("--metrics-only", action="store_true")
    a = ap.parse_args()
    try:
        r = Path(a.render).expanduser()
        if not r.is_file():
            raise DirectorError(f"not found: {r}")
        m, ta = measure(r, a.fps)
        if a.metrics_only:
            print(json.dumps(m, indent=2)); return
        ref, tb = (measure(Path(a.reference).expanduser(), a.fps) if a.reference else (None, None))
        out = Path(a.out).expanduser() if a.out else r.parent
        md = out / "premium.md"
        if md.exists() and not a.force:
            raise DirectorError(f"{md} exists; pass --force (it would drop the filled checklist)")
        v = verdicts(m, ref)
        sheet(ta, tb, out / "premium_sheet.jpg")
        (out / "premium.json").write_text(json.dumps({"render": m, "reference": ref, "verdicts": v}, indent=2) + "\n")
        L = [f"# Premium check — {r.name}", "",
             f"Sheet: `premium_sheet.jpg` (1 frame/s, {'render | reference' if ref else 'render only — pass --reference for a side-by-side'}).",
             "Look at the sheet before ticking anything. Fill every box: `[x] PASS — evidence` or `[!] FAIL — evidence`; "
             "a FAIL the user accepts gets `(accepted by user: \"<quote>\")`.", "", "## A. Measured", ""]
        L += ["Orientation only — these numbers do not decide premium (see premium-calibration.json \"finding\").", ""]
        L += [f"- {lvl}: {txt}" for lvl, txt in v]
        L += ["", "## B. Checklist (from premium-checks.md)", checklist(), "",
              "## C. Idea", "- [ ] The carrier / through-line of the approved concept is visible in the render",
              "- [ ] No placeholder content (letters, grey bars, lorem, empty cards)", ""]
        md.write_text("\n".join(L) + "\n")
        print(f"wrote {md}  — now look at premium_sheet.jpg and fill every box")
        for lvl, t in v:
            print(f"  {lvl:4} {t}")
    except DirectorError as e:
        print(f"premium.py: {e}", file=sys.stderr); sys.exit(2)


if __name__ == "__main__":
    main()
