"""Einheitliche Zeitkurven der Video-Bibliothek (Python-Spiegel von runtime/curves.ts, gleiche Namen).
Konvention: Kurven nehmen u in [0,1] und geben Fortschritt zurueck (Federn duerfen >1 werden).
Nur Standardbibliothek, damit tools/ ohne numpy laufen."""
import math


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def prog(t, start, dur): return (1.0 if t >= start else 0.0) if dur <= 0 else clamp((t - start) / dur)


# ---- Grundformen ----
def linear(u): return clamp(u)
def easeInQuad(u): return clamp(u) ** 2
def easeInCubic(u): return clamp(u) ** 3
def easeOutQuad(u): return 1 - (1 - clamp(u)) ** 2
def easeOutCubic(u): return 1 - (1 - clamp(u)) ** 3
def easeOutQuart(u): return 1 - (1 - clamp(u)) ** 4
def easeOutQuint(u): return 1 - (1 - clamp(u)) ** 5
def easeOutExpo(u): return 1.0 if u >= 1 else 1 - 2 ** (-10 * clamp(u))
def easeInExpo(u): return 0.0 if u <= 0 else 2 ** (10 * clamp(u) - 10)
def easeInOutQuad(u): u = clamp(u); return 2 * u * u if u < .5 else 1 - (-2 * u + 2) ** 2 / 2
def easeInOutCubic(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
def easeInOutSine(u): return -(math.cos(math.pi * clamp(u)) - 1) / 2
def smoothstep(u): u = clamp(u); return u * u * (3 - 2 * u)
def fall(u): return clamp(u) ** 2


def backOut(s=1.5):
    def f(u): u = clamp(u); return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2
    return f


def bezier(x1, y1, x2, y2):
    """CSS cubic-bezier, Newton wie curves.ts (identische Werte)."""
    cx = 3 * x1; bx = 3 * (x2 - x1) - cx; ax = 1 - cx - bx
    cy = 3 * y1; by = 3 * (y2 - y1) - cy; ay = 1 - cy - by
    def f(x):
        x = clamp(x); t = x
        for _ in range(8):
            d = (3 * ax * t + 2 * bx) * t + cx
            if abs(d) < 1e-6: break
            t = clamp(t - ((((ax * t + bx) * t + cx) * t) - x) / d)
        return ((ay * t + by) * t + cy) * t
    return f


LAND = bezier(0.22, 0.08, 0.0, 1.0)
INOUT = bezier(0.45, 0.0, 0.15, 1.0)
EXIT = bezier(0.55, 0.0, 0.85, 0.4)
WHIP = bezier(0.5, 0.0, 0.08, 1.0)
DIVE = bezier(0.7, 0.0, 0.95, 0.6)
MORPH = bezier(0.4, 0.0, 0.2, 1.0)
SWIPE = bezier(0.75, 0.0, 0.15, 1.0)


def settle(os):
    """Nachfedern aus der Ruhe mit exakt os Ueberschwinger, bei u=1 ausgeschwungen. Nur Objekte, nie Kamera."""
    l = math.log(os); z = -l / math.sqrt(math.pi ** 2 + l * l)
    wn = 5.5 / z; wd = wn * math.sqrt(1 - z * z); c = z / math.sqrt(1 - z * z)
    def f(u):
        if u <= 0: return 0.0
        if u >= 1: return 1.0
        return 1 - math.exp(-z * wn * u) * (math.cos(wd * u) + c * math.sin(wd * u))
    return f


SETTLE = settle(0.08)
SETTLE_SOFT = settle(0.035)


def spring(t, omega=14.0, zeta=0.45):
    """Physikalische Feder 0->1, t in Sekunden."""
    if t <= 0: return 0.0
    if zeta >= 1: return 1 - (1 + omega * t) * math.exp(-omega * t)
    wd = omega * math.sqrt(1 - zeta * zeta)
    return 1 - math.exp(-zeta * omega * t) * (math.cos(wd * t) + (zeta * omega / wd) * math.sin(wd * t))


def springLegacy(u, freq=1.6, damp=5.0):
    """Feder aus Animations-Bibliothek common.spring (u normiert)."""
    return 0.0 if u <= 0 else 1 - math.exp(-damp * u) * math.cos(2 * math.pi * freq * u)


def wobble(t, amp, omega=12.0, zeta=0.4):
    if t <= 0: return 0.0
    wd = omega * math.sqrt(1 - zeta * zeta)
    return amp * math.exp(-zeta * omega * t) * math.sin(wd * t)


def pchip(pts):
    """Monotone kubische Interpolation (Fritsch-Carlson) durch [[t, v], ...]. Fuer ALLE gemessenen Kurven."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; n = len(pts)
    if n == 1: return lambda t: ys[0]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n; m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(t):
        if t <= xs[0]: return ys[0]
        if t >= xs[-1]: return ys[-1]
        i = 0
        while t > xs[i + 1]: i += 1
        s = (t - xs[i]) / h[i]; s2 = s * s; s3 = s2 * s
        return ((2 * s3 - 3 * s2 + 1) * ys[i] + (s3 - 2 * s2 + s) * h[i] * m[i]
                + (-2 * s3 + 3 * s2) * ys[i + 1] + (s3 - s2) * h[i] * m[i + 1])
    return f


NAMED = {k: v for k, v in dict(
    LAND=LAND, INOUT=INOUT, EXIT=EXIT, WHIP=WHIP, DIVE=DIVE, MORPH=MORPH, SWIPE=SWIPE, SETTLE=SETTLE,
    SETTLE_SOFT=SETTLE_SOFT, linear=linear, smoothstep=smoothstep, fall=fall, easeInQuad=easeInQuad,
    easeInCubic=easeInCubic, easeOutQuad=easeOutQuad, easeOutCubic=easeOutCubic, easeOutQuart=easeOutQuart,
    easeOutQuint=easeOutQuint, easeOutExpo=easeOutExpo, easeInExpo=easeInExpo, easeInOutQuad=easeInOutQuad,
    easeInOutCubic=easeInOutCubic, easeInOutSine=easeInOutSine).items()}


def curve_from(spec, dur_s=1.0):
    """Kurve aus einem schema-Objekt {"type": ..., "name"/"params"/"points": ...}."""
    t = spec["type"]; p = spec.get("params") or []
    if t == "named":
        if spec.get("name") not in NAMED: raise ValueError(f"unbekannte Kurve {spec.get('name')}")
        return NAMED[spec["name"]]
    if t == "bezier": return bezier(*p[:4])
    if t == "settle": return settle(p[0] if p else 0.08)
    if t == "spring": return lambda u: spring(u * dur_s, *(p[:2] or [14.0, 0.45]))
    if t == "wobble": return lambda u: wobble(u * dur_s, *(p[:3] or [1.0]))
    if t == "linear": return linear
    if t == "expo-out": return easeOutExpo
    if t == "pchip": return pchip(spec.get("points") or [[0, 0], [1, 1]])
    if t == "hold": return lambda u: 0.0
    raise ValueError(f"unbekannter Kurventyp {t}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Library timing curves (Python mirror of runtime/curves.ts). Import it; run it to list names.")
    ap.add_argument("--sample", metavar="NAME", help="print NAME at u = 0, 0.1 ... 1")
    a = ap.parse_args()
    if a.sample:
        if a.sample not in NAMED:
            raise SystemExit(f"error: unknown curve {a.sample}; known: {', '.join(sorted(NAMED))}")
        print(" ".join(f"{NAMED[a.sample](i / 10):.4f}" for i in range(11)))
    else:
        print("\n".join(sorted(NAMED)))
