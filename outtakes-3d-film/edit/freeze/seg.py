"""Cut subjects out of a photo with MediaPipe MagicTouch (point prompts) + closed-form matting refinement.

  python seg.py PHOTO OUT.png '[[x, y], ...]'      (points normalised 0..1; the union of the masks they pick is kept)
Model: models/magic_touch.tflite from
  https://storage.googleapis.com/mediapipe-models/interactive_segmenter/magic_touch/float32/latest/magic_touch.tflite
"""
import os, sys, json, numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.components.containers import keypoint as kp
from pymatting import estimate_alpha_cf, estimate_foreground_ml

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "magic_touch.tflite")
seg = vision.InteractiveSegmenterLegacy.create_from_options(vision.InteractiveSegmenterLegacyOptions(
    base_options=mpt.BaseOptions(model_asset_path=M), output_confidence_masks=True))
RoI = vision.InteractiveSegmenterLegacyRegionOfInterest

def coarse(rgb, pts):
    im = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
    acc = np.zeros(rgb.shape[:2], np.float32)
    for x, y in pts:
        r = seg.segment(im, RoI(format=RoI.Format.KEYPOINT, keypoint=kp.NormalizedKeypoint(x, y)))
        c = r.confidence_masks[0].numpy_view().astype(np.float32)
        if c.ndim == 3: c = c[..., 0]
        acc = np.maximum(acc, c)
    return acc

def refine(rgb, conf, work_h=1400, band=0.012):
    H, W = conf.shape
    s = work_h / H
    small = cv2.resize(rgb, (int(W * s), work_h), interpolation=cv2.INTER_AREA).astype(np.float64) / 255
    c = cv2.resize(conf, (int(W * s), work_h), interpolation=cv2.INTER_LINEAR)
    m = (c > 0.5).astype(np.uint8)
    # keep connected components that contain a prompt point is handled by caller; here just clean specks
    k = max(3, int(band * work_h)) | 1
    fg = cv2.erode(m, np.ones((k, k), np.uint8)); bgm = cv2.dilate(m, np.ones((k, k), np.uint8))
    tri = np.full(m.shape, 0.5); tri[fg > 0] = 1; tri[bgm == 0] = 0
    a = estimate_alpha_cf(small, tri)
    a = np.clip(a, 0, 1)
    A = cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return np.clip(A, 0, 1), m

if __name__ == "__main__":
    src, out, pts = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
    bgr = cv2.imread(src); rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    conf = coarse(rgb, pts)
    # keep only components touching a prompt point
    m = (conf > 0.5).astype(np.uint8)
    n, lab = cv2.connectedComponents(m)
    keep = np.zeros_like(m)
    for x, y in pts:
        l = lab[min(int(y * m.shape[0]), m.shape[0]-1), min(int(x * m.shape[1]), m.shape[1]-1)]
        if l: keep[lab == l] = 1
    conf = conf * keep
    A, _ = refine(rgb, conf)
    F = rgb.copy()
    rgba = np.dstack([F, (A * 255).astype(np.uint8)])
    cv2.imwrite(out, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    print(out, A.mean())
