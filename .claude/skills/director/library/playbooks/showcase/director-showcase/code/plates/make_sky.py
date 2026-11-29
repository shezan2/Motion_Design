# Wolkenhimmel ueber desk_close.jpg (golden hour): fBm-Wolken, von unten warm angeleuchtet, weich in die Plate geblendet.
# Bibliotheks-Kopie: python3 make_sky.py <plate.jpg> <out.jpg>   (Plate = Foto mit Horizont oben; EXT px Himmel werden darueber erzeugt)
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import zoom, gaussian_filter
rng = np.random.default_rng(7)
plate = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float) / 255
PH, PW = plate.shape[:2]; EXT = 1100; H = PH + EXT
def fbm(h, w, oct=7, base=6, aniso=2.6):
    out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oct):
        gy, gx = max(2, int(base * 2**o / aniso)), max(2, int(base * 2**o))
        n = rng.standard_normal((gy + 3, gx + 3))
        n = zoom(n, (h / gy, w / gx), order=3)[:h, :w]
        out += amp * n; tot += amp; amp *= 0.52
    return out / tot
SH = EXT + 420                                    # sky layer reaches 420 px into the plate (feather zone)
y = np.linspace(0, 1, SH)[:, None]; yv = y
# sky gradient: soft blue-grey at top -> warm peach haze at the horizon (matches plate top ~ (250,232,210))
top = np.array([0.07, 0.25, 0.62]); mid = np.array([0.30, 0.62, 0.86]); hor = np.array([0.97, 0.89, 0.80])   # deep blue zenith like the a 3D-world creator ref
g = np.where(y < 0.62, top + (mid - top) * (y / 0.62) ** 0.9, mid + (hor - mid) * np.clip((y - 0.62) / 0.38, 0, 1) ** 1.4)
sky = np.broadcast_to(g[:, None, :], (SH, PW, 3)).copy()
d = gaussian_filter(fbm(SH, PW, oct=5, base=5, aniso=2.2), 7)
d2 = gaussian_filter(fbm(SH, PW, oct=3, base=2, aniso=1.4), 8)
raw = d * 1.0 + d2 * 0.9
def smooth(e0, e1, x):
    u = np.clip((x - e0) / (e1 - e0), 0, 1); return u * u * (3 - 2 * u)
q = np.percentile(raw, [35, 70, 92]); dens = smooth(q[0], q[1], raw)
dens *= smooth(0.32, 0.58, yv) * smooth(1.0, 0.82, yv)      # clear blue above, cloud band over the horizon (ref)
dens = gaussian_filter(dens, 4)
core = smooth(q[1], q[2], raw)                              # thick cores a bit darker / greyer (volume)
cloud_lit = np.array([1.0, 0.93, 0.86]); cloud_core = np.array([0.80, 0.72, 0.74])
warm = np.array([1.0, 0.82, 0.62])
col = cloud_lit[None, None] * (1 - core[..., None] * 0.45) + cloud_core[None, None] * core[..., None] * 0.45
col = col * (1 - 0.35 * yv[..., None]) + warm[None, None] * 0.35 * yv[..., None]   # lower clouds take the sunset
sky = sky * (1 - dens[..., None] * 0.9) + col * dens[..., None] * 0.9
# subtle sun glow near the horizon, right of centre (plate light comes from there)
yy, xx = np.mgrid[0:SH, 0:PW]
glow = np.exp(-(((xx - PW * 0.62) / (PW * 0.35)) ** 2 + ((yy - SH) / (SH * 0.45)) ** 2))
sky = np.clip(sky + glow[..., None] * np.array([0.10, 0.06, 0.02]), 0, 1)
out = np.zeros((H, PW, 3)); out[EXT:] = plate
m = np.ones((H, 1)); f = np.linspace(0, 1, 420) ** 1.6                # 1 = sky, 0 = plate
m[EXT:EXT + 420, 0] = 1 - f; m[EXT + 420:] = 0
skyfull = np.zeros((H, PW, 3)); skyfull[:SH] = sky
res = skyfull * m[..., None] + out * (1 - m[..., None])
img = Image.fromarray((res * 255).astype(np.uint8))
img.save(sys.argv[2], quality=93)
print(img.size)
