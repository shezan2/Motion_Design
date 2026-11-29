#!/usr/bin/env python3
"""Selbsttest aller Klon-Werkzeuge mit synthetischem Material (kein Kundenmaterial).

  python3 selftest.py <leerer-testordner> [--skip-rembg]

Prueft: Rotations-Probe, Stativ-Check, Huellkurve, Konflikt-Erkennung beim Zuhoeren (erst mit
Konflikt, dann mit jumps geloest), Spalten-Composite 3 Spuren + Rollen-Dialog 2 Spuren, Ping-Pong-
Idle, frame-genaue Lippen/Ton-Synchronitaet je Beat, richtige Spur pro Beat (Sinus-Frequenz),
Naht exakt (links der Rampe = Spur 0 bitgleich-nah), Flash-Check, Seam-Fix, Zoom-Hook, Matte
(Clean Plate) und optional rembg (nur Lauffaehigkeit).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PY = sys.executable
FAILS = []


def sh(*args, ok=(0,)):
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    if r.returncode not in ok:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit(f"FEHLER ({r.returncode}): {' '.join(map(str, args))}")
    return r


def check(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def frames_rgb(path, W, H):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt",
                          "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def audio_mono(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar",
                          str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def verify_sync(cfg_path, truth, out_path):
    cfg = json.loads(Path(cfg_path).read_text())
    wd = Path(cfg_path).parent / cfg["workdir"]
    T = json.loads((wd / "timeline.json").read_text())
    F = eval(T["fps"])
    W, H = cfg["work_size"]
    oW, oH = cfg.get("output_size", [W, H])
    sx, sy = oW / W, oH / H
    v = frames_rgb(out_path, oW, oH)
    check(len(v) == T["nframes"], f"Frames {len(v)} == Zeitachse {T['nframes']}")
    au = audio_mono(out_path)
    check(abs(len(au) / 16000 - T["nframes"] / F) < 1.5 / F,
          f"Ton {len(au)/16000:.3f}s ~ Bild {T['nframes']/F:.3f}s")
    place = {b["id"]: truth["places"][b["place"]] for b in cfg["bands"]}
    freq = {b["id"]: truth["freq"][b["place"]] for b in cfg["bands"]}

    def mouth(P):
        cx = place[P]
        y0, y1 = int(381 * sy), int(391 * sy)
        x0, x1 = int((cx - 10) * sx), int((cx + 10) * sx)
        return v[:, y0:y1, x0:x1, 0].mean((1, 2))

    M = {P: mouth(P) for P in place}
    for b in T["beats"]:
        f0, f1 = b["f"]
        P = b["band"]
        seg = M[P][f0:f1]
        talking = seg.std() > 30
        others_quiet = all(M[Q][f0:f1].std() < 15 for Q in M if Q != P)
        on = int(np.argmax(M[P][max(0, f0 - 5):f1] > 160)) + max(0, f0 - 5)
        a0, a1 = int((f0 + (f1 - f0) * 0.1) / F * 16000), int((f0 + (f1 - f0) * 0.9) / F * 16000)
        spec = np.abs(np.fft.rfft(au[a0:a1] * np.hanning(a1 - a0)))
        fdom = np.fft.rfftfreq(a1 - a0, 1 / 16000)[np.argmax(spec)]
        w0 = max(0, f0 - 5)  # 5 Frames < Antwortpause -> Ton des Vorgaengers nicht im Fenster
        env = np.abs(au[int(w0 / F * 16000):int((f0 + 10) / F * 16000)])
        k = np.argmax(np.convolve(env, np.ones(80) / 80, "same") > 0.1)
        a_on = (w0 / F) + k / 16000
        check(talking and others_quiet and abs(on - f0) <= 1 and abs(fdom - freq[P]) < 20
              and abs(a_on - f0 / F) < 1.5 / F,
              f"Beat {b['i']} {P}: Mund spricht={talking}, andere still={others_quiet}, "
              f"Lippen-Onset {on - f0:+d} Fr, Ton-Onset {(a_on - f0/F)*1000:+.0f} ms, "
              f"{fdom:.0f} Hz (soll {freq[P]:.0f})")


def main():
    root = Path(sys.argv[1]).resolve()
    skip_rembg = "--skip-rembg" in sys.argv
    root.mkdir(parents=True, exist_ok=True)
    mat = root / "material"
    print("== Material")
    if not (mat / "take.mp4").exists():
        sh(PY, HERE / "make_test_material.py", mat)
    truth = json.loads((mat / "truth.json").read_text())

    print("== Rotation (ffprobe meldet kodierte Masse)")
    rot = mat / "rot.mp4"
    sh("ffmpeg", "-v", "error", "-y", "-t", "1", "-i", mat / "take.mp4", "-vf", "transpose=1",
       "-c:v", "libx264", "-preset", "ultrafast", "-an", mat / "rot_tmp.mp4")
    sh("ffmpeg", "-v", "error", "-y", "-display_rotation:v:0", "90", "-i", mat / "rot_tmp.mp4",
       "-c", "copy", rot)
    sys.path.insert(0, str(HERE))
    from klon_lib import probe
    p = probe(str(rot))
    check((p["w"], p["h"]) == (540, 960) and abs(p["rotation"]) == 90,
          f"probe dreht zurueck: {p['w']}x{p['h']} rot {p['rotation']}")

    print("== Stativ-Check")
    r = sh(PY, HERE / "check_tripod.py", mat / "take.mp4", "--step", "15", "--region", "0", "0",
           "540", "250", ok=(0, 3))
    check(r.returncode == 0, "Stativ ok erkannt")

    print("== Huellkurve")
    sh(PY, HERE / "envelope.py", mat / "take.mp4", root / "speech.json")
    regs = json.loads((root / "speech.json").read_text())["regions"]
    n_true = sum(len(v) for v in truth["speech"].values())
    check(len(regs) == n_true, f"{len(regs)} Sprechbereiche gefunden (soll {n_true})")

    # ---------- Spalten-Composite ----------
    print("== Spalten-Composite (3 Klone, Reihenfolge R -> M -> L)")
    S = truth["speech"]
    beats = []
    for r_ in range(3):
        for P in ("R", "M", "L"):
            beats.append({"band": P, "src": S[P][r_], "gap_after": 0.22, "text": f"{P} Runde {r_+1}"})
    colcfg = {
        "source": "../material/take.mp4", "workdir": "build", "output": "klon_columns.mp4",
        "work_size": [540, 960], "output_size": [360, 640],
        "bands": [{"id": "L", "place": "L", "take": truth["takes"]["L"], "head_box": [20, 290, 150, 140]},
                  {"id": "M", "place": "M", "take": truth["takes"]["M"], "head_box": [195, 290, 150, 140]},
                  {"id": "R", "place": "R", "take": truth["takes"]["R"], "head_box": [370, 290, 150, 140]}],
        "seams": [{"x": 182, "feather": 20}, {"x": 357, "feather": 20}],
        "head_s": 0.5, "tail_s": 0.7, "speech_file": "../speech.json",
        "beats": beats, "jumps": [],
        "audio": {"fade_ms": 6, "loudnorm": "I=-16:TP=-1.5:LRA=11"},
        "zoom_hook": {"frames": 27, "z0": 1.18, "center": [270, 520]},
        "matte": {"fg_band": "M", "method": "plate", "threshold": 28, "open": 2, "dilate": 2,
                  "feather": 1.5, "keep_largest": 2},
        "clean_plate": "../material/clean_plate.png",
    }
    cd = root / "columns"
    shutil.rmtree(cd, ignore_errors=True)
    cd.mkdir()
    (cd / "klon.json").write_text(json.dumps(colcfg, indent=1))
    r = sh(PY, HERE / "plan_timeline.py", cd / "klon.json", ok=(0, 2))
    check(r.returncode == 2 and "KONFLIKT" in r.stdout,
          "ohne jumps: Zuhoer-Konflikt erkannt (Spur laeuft in eigenen naechsten Anlauf)")
    # Konflikte loesen: stille Fenster der Takes als Zuhoer-Material, Wechsel am Start des ANDEREN
    colcfg["jumps"] = [
        {"band": "R", "at_beat": 2, "src": 41.6, "note": "R hoert L zu (Vorlauf vor dem Take)"},
        {"band": "R", "at_beat": 4, "src": 46.6},
        {"band": "R", "at_beat": 5, "src": 41.6},
        {"band": "R", "at_beat": 7, "src": 52.6},
        {"band": "R", "at_beat": 8, "src": 46.6},
        {"band": "M", "at_beat": 3, "src": 21.2},
        {"band": "M", "at_beat": 5, "src": 21.2},
        {"band": "M", "at_beat": 6, "src": 26.1},
        {"band": "L", "at_s": 0, "src": 0.6, "mode": "pingpong", "win_end": 2.6,
         "note": "Ping-Pong aus kurzem Fenster (Take beginnt erst bei 0,5 s)"},
        {"band": "L", "at_beat": 4, "src": 15.1},
        {"band": "L", "at_beat": 6, "src": 15.2},
        {"band": "L", "at_beat": 7, "src": 5.2},
    ]
    (cd / "klon.json").write_text(json.dumps(colcfg, indent=1))
    r = sh(PY, HERE / "plan_timeline.py", cd / "klon.json", ok=(0, 2))
    if r.returncode:
        print(r.stdout)
    check(r.returncode == 0, "mit jumps: keine Konflikte")
    sh(PY, HERE / "render_composite.py", cd / "klon.json")
    verify_sync(cd / "klon.json", truth, cd / "klon_columns.mp4")
    # Naht: links der Rampe muss das Composite der Spur L entsprechen
    comp = frames_rgb(cd / "build" / "composite.mp4", 540, 960)
    bL = frames_rgb(cd / "build" / "bands" / "L.mp4", 540, 960)
    bR = frames_rgb(cd / "build" / "bands" / "R.mp4", 540, 960)
    dl = np.abs(comp[:, :, 100:155].astype(int) - bL[:, :, 100:155]).mean()
    dr = np.abs(comp[:, :, 390:520].astype(int) - bR[:, :, 390:520]).mean()
    check(dl < 2.5 and dr < 2.5, f"Spalten rein (Abw. L {dl:.2f}, R {dr:.2f} /255, Rest = Re-Encode)")
    r = sh(PY, HERE / "check_flash.py", cd / "klon.json", ok=(0, 4))
    print(r.stdout)
    check(r.returncode == 0, "Flash-Check sauber")
    # Gegenprobe: 2 Frames leere Couch einbauen (der Vorbild-Fehler) -> muss anschlagen
    sh("ffmpeg", "-v", "error", "-y", "-i", cd / "build" / "composite.mp4", "-loop", "1",
       "-framerate", "30000/1001", "-i", mat / "clean_plate.png", "-filter_complex",
       "[0:v][1:v]overlay=0:0:enable='between(n,200,201)':shortest=1,format=yuv420p",
       "-c:v", "libx264", "-crf", "16", cd / "flashed.mp4")
    r = sh(PY, HERE / "check_flash.py", cd / "klon.json", "--video", cd / "flashed.mp4", ok=(0, 4))
    check(r.returncode == 4 and "200" in r.stdout, "eingebauter 2-Frame-Flash wird erkannt")
    sh(PY, HERE / "contact_sheet.py", "segments", cd / "klon.json")
    sh(PY, HERE / "contact_sheet.py", "jumps", cd / "klon.json")
    sheets = list((cd / "build" / "sheets").glob("*.jpg"))
    check(len(sheets) > 10, f"{len(sheets)} Kontaktboegen (Segmente + Schnitte)")
    sh(PY, HERE / "contact_sheet.py", "free", mat / "take.mp4", cd / "free.jpg", "--range", "3", "6",
       "--crop", "220", "300", "100", "120")
    check((cd / "free.jpg").exists(), "freier Kontaktbogen (Kopfausschnitt)")

    print("== Seam-Fix")
    sh(PY, HERE / "fix_seam.py", cd / "build" / "composite.mp4", cd / "seamfix.mp4",
       "--seam", "182", "--seam", "357", "--radius", "40")

    def seam_step(path):
        v = frames_rgb(path, 540, 960)[::10, 100:250].astype(float).mean(3)
        return np.mean([np.abs(v[:, :, x + 2:x + 5].mean(2) - v[:, :, x - 5:x - 2].mean(2)).mean()
                        for x in (182, 357)])
    s0, s1 = seam_step(cd / "build" / "composite.mp4"), seam_step(cd / "seamfix.mp4")
    check(s1 < s0, f"Nahtsprung {s0:.2f} -> {s1:.2f} /255")

    print("== Zoom-Hook")
    r = sh(PY, HERE / "zoom_hook.py", cd / "klon.json")
    check("soll" in r.stdout, r.stdout.strip().splitlines()[-1])

    print("== Matte (Clean Plate)")
    r = sh(PY, HERE / "matte_overlay.py", cd / "klon.json")
    print(r.stdout)
    cov = float(r.stdout.split("Flaeche mittel ")[1].split(" %")[0])
    check(4 < cov < 11, f"Maskenflaeche {cov} % (Person ~7 % des Bildes)")
    after = frames_rgb(cd / "build" / "composite.mp4", 540, 960)
    dd = np.abs(after.astype(int) - comp).mean()
    check(dd < 2.0, f"Matte-Overlay aendert ohne Ueberlappung kaum etwas ({dd:.2f}/255)")
    if not skip_rembg:
        print("== rembg (nur Lauffaehigkeit, synthetisches Bild hat keinen Menschen)")
        mc = dict(colcfg)
        mc["workdir"] = "build_rembg"
        mc["matte"] = dict(colcfg["matte"], method="rembg", dilate=0, feather=0)
        (cd / "klon_rembg.json").write_text(json.dumps(mc, indent=1))
        rb = cd / "build_rembg"
        rb.mkdir(exist_ok=True)
        shutil.copytree(cd / "build" / "bands", rb / "bands", dirs_exist_ok=True)
        shutil.copy(cd / "build" / "composite_columns.mp4", rb / "composite.mp4")
        r = sh(PY, HERE / "matte_overlay.py", cd / "klon_rembg.json", "--max-frames", "3")
        check("composite.mp4 neu: 3" in r.stdout, "rembg-Pfad laeuft (3 Frames)")

    # ---------- Rollen-Dialog ----------
    print("== Rollen-Dialog (2 Rollen, continue_prev, Spurwechsel am Start des ANDEREN)")
    dlg = {
        "source": "../material/take.mp4", "workdir": "build", "output": "klon_dialog.mp4",
        "work_size": [540, 960],
        "bands": [{"id": "A", "place": "L", "take": truth["takes"]["L"]},
                  {"id": "B", "place": "R", "take": truth["takes"]["R"]}],
        "seams": [{"x": 270, "feather": 55}],
        "head_s": 0.3, "gap_s": 0.30, "tail_s": 0.6, "speech_file": "../speech.json",
        "beats": [{"band": "A", "src": S["L"][0]}, {"band": "B", "src": S["R"][0]},
                  {"band": "A", "src": S["L"][1], "continue_prev": True},
                  {"band": "B", "src": S["R"][1]}, {"band": "A", "src": S["L"][2]},
                  {"band": "B", "src": S["R"][2]}],
        "jumps": [{"band": "B", "at_beat": 2, "src": 46.7, "note": "Wechsel wenn A spricht"},
                  {"band": "A", "at_beat": 3, "src": 15.1},
                  {"band": "B", "at_beat": 4, "src": 52.6},
                  {"band": "A", "at_beat": 5, "src": 5.2}],
        "audio": {"fade_ms": 6},
    }
    dd_ = root / "dialog"
    shutil.rmtree(dd_, ignore_errors=True)
    dd_.mkdir()
    (dd_ / "klon.json").write_text(json.dumps(dlg, indent=1))
    r = sh(PY, HERE / "plan_timeline.py", dd_ / "klon.json", ok=(0, 2))
    if r.returncode:
        print(r.stdout)
    check(r.returncode == 0, "Dialog-Plan ohne Konflikte")
    sh(PY, HERE / "render_composite.py", dd_ / "klon.json")
    verify_sync(dd_ / "klon.json", truth, dd_ / "klon_dialog.mp4")
    r = sh(PY, HERE / "check_flash.py", dd_ / "klon.json", ok=(0, 4))
    check(r.returncode == 0, "Dialog Flash-Check sauber")

    print()
    print("ERGEBNIS:", "ALLES OK" if not FAILS else f"{len(FAILS)} FEHLER: {FAILS}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
