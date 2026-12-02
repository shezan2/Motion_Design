#!/usr/bin/env python3
"""Validiert die Bibliothek und prueft Transitions auf Glaette.

  python3 tools/check.py                 # alles validieren + Smooth-Check
  python3 tools/check.py transitions/x.json -v   # eine Datei, mit Geschwindigkeitsprofil

Smooth-Check pro Transition (bei 60 fps abgetastet):
  - gap:        Luecke zwischen Ausgang und Eingang (overlap_s < 0 oder Phasen ohne Bewegung dazwischen)
  - still:      Frames innerhalb der Transition, in denen sich nichts bewegt (Stillstand an der Naht)
  - jump:       Geschwindigkeitssprung zwischen zwei Frames > JUMP_RATIO der Spitzengeschwindigkeit
  - cam-os:     Kamera-Phase schwingt ueber (Regel: Kamera nie)
  - end-snap:   Kurve erreicht das Ziel nicht selbst und springt im letzten Frame
"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "runtime"))
from curves import curve_from  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
FPS = 60
JUMP_RATIO = 0.6

try:
    import jsonschema
except ImportError:
    jsonschema = None


def load_schema(name):
    return json.loads((ROOT / "schema" / name).read_text())


def phase_value(ph, prop, t):
    a, b = ph["props"][prop]
    u = (t - ph["start_s"]) / ph["dur_s"] if ph["dur_s"] > 0 else 1.0
    if u <= 0: return a
    if u >= 1: return b
    return a + (b - a) * curve_from(ph["curve"], ph["dur_s"])(u)


def smooth_check(tr, verbose=False):
    issues = []
    phases = [p for p in tr["phases"] if p.get("props")]
    if tr.get("overlap_s", 0) < 0:
        issues.append(f"gap: overlap_s={tr['overlap_s']} (Luecke an der Naht)")
    # Zeitfenster: Phasen duerfen vor 0 starten (Vorlauf) oder nach duration_s enden
    t0 = min([0.0] + [p["start_s"] for p in tr["phases"]])
    t_end = max([tr["duration_s"]] + [p["start_s"] + p["dur_s"] for p in tr["phases"]])
    n = max(2, round((t_end - t0) * FPS))
    for ph in tr["phases"]:
        if ph["role"] == "camera" and ph["curve"]["type"] in ("settle", "spring", "wobble"):
            issues.append(f"cam-os: Kamera-Phase mit Federkurve {ph['curve']}")
    # Geschwindigkeit pro Phase und Eigenschaft, normiert auf deren Spitze
    for ph in phases:
        for prop in ph["props"]:
            if prop == "opacity":
                continue
            vals = [phase_value(ph, prop, t0 + i / FPS) for i in range(n + 1)]
            v = [abs(vals[i + 1] - vals[i]) for i in range(n)]
            peak = max(v) or 1e-9
            s0, s1 = round((ph["start_s"] - t0) * FPS), round((ph["start_s"] + ph["dur_s"] - t0) * FPS)
            jumps = [i for i in range(max(1, s0 + 1), min(n, s1)) if abs(v[i] - v[i - 1]) > JUMP_RATIO * peak]
            if jumps:
                issues.append(f"jump: {ph['target']}.{prop} Frames {jumps[:5]}")
            # End-Snap: Kurve erreicht das Ziel nicht von selbst und springt im letzten Frame
            if s1 - 2 >= s0 and v[s1 - 1] > 0.1 * peak and v[s1 - 1] > 2 * v[s1 - 2]:
                issues.append(f"end-snap: {ph['target']}.{prop} springt im letzten Frame ({v[s1 - 1] / peak:.2f} der Spitze)")
            if verbose:
                bar = " ".join(f"{x / peak:.2f}" for x in v[s0:s1])
                print(f"   {ph['role']:7} {ph.get('target', ''):10} {prop:8} v/peak: {bar}")
    # Stillstand: Frames in der Transition, in denen KEINE Phase sich bewegt
    def moving(i):
        t = t0 + i / FPS
        for ph in phases:
            if ph["start_s"] <= t < ph["start_s"] + ph["dur_s"]:
                return True
        return False
    still = [i for i in range(n) if not moving(i)]
    if still and len(phases) > 1:
        issues.append(f"still: {len(still)} Frames ohne Bewegung (ab Frame {still[0]})")
    return issues


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    verbose = "-v" in sys.argv
    files = [pathlib.Path(a) for a in args] or sorted((ROOT / "transitions").glob("*.json")) + sorted((ROOT / "negatives").glob("*/case.json"))
    schemas = {"transitions": load_schema("transition.schema.json"), "negatives": load_schema("negative.schema.json")}
    ids, bad, warn = set(), 0, 0
    for f in files:
        f = f.resolve()
        kind = "negatives" if f.name == "case.json" else "transitions"
        try:
            d = json.loads(f.read_text())
        except Exception as e:
            print(f"FEHLER {f.relative_to(ROOT)}: kein JSON ({e})"); bad += 1; continue
        if jsonschema:
            errs = sorted(jsonschema.Draft202012Validator(schemas[kind]).iter_errors(d), key=lambda e: e.path)
            for e in errs[:3]:
                print(f"FEHLER {f.relative_to(ROOT)}: {'/'.join(map(str, e.path))}: {e.message[:160]}")
            bad += bool(errs)
            if errs: continue
        if d["id"] in ids:
            print(f"FEHLER {f.relative_to(ROOT)}: doppelte id {d['id']}"); bad += 1
        ids.add(d["id"])
        if kind == "transitions":
            if verbose: print(f"{d['id']}:")
            iss = smooth_check(d, verbose)
            for i in iss:
                print(f"WARNUNG {d['id']}: {i}")
            warn += bool(iss) and d.get("verdict") == "approved"
    print(f"\n{len(files)} Dateien, {bad} fehlerhaft, {warn} abgenommene Transitions mit Smooth-Warnung")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
