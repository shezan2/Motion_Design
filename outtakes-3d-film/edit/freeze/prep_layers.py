"""Builds layers/ from photos/: a cut-out PNG per subject (seg.py), a background plate with the subjects filled in,
and a soft silhouette mask (the flash shadow).

  python prep_layers.py        (needs mediapipe, pymatting, opencv; magic_touch.tflite path in seg.py)
"""
import json, os, subprocess, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, "layers.json")))
OUT = os.path.join(HERE, "layers")


def push_pull_fill(img, hole):
    """Fill hole pixels from their surroundings: a mask-weighted image pyramid, coarse levels filling the fine ones."""
    w = (1 - hole).astype(np.float32)
    levels = []
    x, m = img * w[..., None], w
    while min(m.shape) > 8:
        levels.append((x, m))
        x = cv2.pyrDown(x); m = cv2.pyrDown(m)
    est = x / np.maximum(m, 1e-4)[..., None]
    for x, m in reversed(levels):
        est = cv2.resize(est, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR)
        own = x / np.maximum(m, 1e-4)[..., None]
        k = np.clip(m * 4, 0, 1)[..., None]
        est = own * k + est * (1 - k)
    return est


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, sp in SPEC.items():
        if name.startswith("_"):
            continue
        src = os.path.join(HERE, "photos", sp["photo"])
        for lay, pts in sp["layers"].items():
            dst = os.path.join(OUT, f"{name}_{lay}.png")
            if not os.path.exists(dst):
                subprocess.run([sys.executable, os.path.join(HERE, "seg.py"), src, dst, json.dumps(pts)], check=True)
        bgr = cv2.imread(src).astype(np.float32) / 255
        H, W = bgr.shape[:2]
        hole = np.zeros((H, W), np.float32)
        for lay in sp["layers"]:
            a = cv2.imread(os.path.join(OUT, f"{name}_{lay}.png"), cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255
            hole = np.maximum(hole, (a > 0.04).astype(np.float32))
        k = int(H * 0.012) | 1
        hole = cv2.dilate(hole, np.ones((k, k), np.uint8))
        s = 0.5
        small = cv2.resize(bgr, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA)
        hs = cv2.resize(hole, small.shape[1::-1], interpolation=cv2.INTER_NEAREST)
        fill = push_pull_fill(small, hs)
        fill = cv2.GaussianBlur(fill, (0, 0), 3)
        fill = cv2.resize(fill, (W, H), interpolation=cv2.INTER_CUBIC)
        rng = np.random.default_rng(7)
        fill += rng.normal(0, 0.012, fill.shape).astype(np.float32)   # a little grain so the filled area matches the photo
        feather = cv2.GaussianBlur(hole, (0, 0), H * 0.004)[..., None]
        clean = bgr * (1 - feather) + fill * feather
        cv2.imwrite(os.path.join(OUT, f"{name}_bg.png"), np.clip(clean * 255, 0, 255).astype(np.uint8))
        # soft silhouette of the subjects: the background darkens here, like the shadow a camera flash throws
        cv2.imwrite(os.path.join(OUT, f"{name}_hole.png"), (cv2.GaussianBlur(hole, (0, 0), H * 0.01) * 255).astype(np.uint8))
        print(name, "bg done", flush=True)


if __name__ == "__main__":
    main()
