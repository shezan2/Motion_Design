#!/usr/bin/env python3
"""Plant die Zeitachse eines Klon-Videos aus klon.json -> <workdir>/timeline.json.

Funktioniert fuer beide Varianten:
  * Spalten-Composite (N Klone nebeneinander, Sprech-Reihenfolge frei)
  * Rollen-Dialog (2+ Rollen, die sich abwechseln)

Regeln, die hier fest eingebaut sind (aus zwei eigenen Projekten):
  - Alles in FRAMES. Ausgabestart jedes Beats wird einmal gerundet, Laengen in Frames.
  - Jede Spur hat eine eigene volle Zeitachse: sie springt nur am Start eines EIGENEN Beats
    oder an einem `jumps`-Eintrag (Zuhoer-Material). Dazwischen laeuft der Rohtake weiter
    (nahtloses Idle = kaum Pose-Spruenge).
  - Vor dem ersten eigenen Beat laeuft die Spur als Anlauf in diesen Beat hinein.
  - Ton kommt immer vom Sprecher; die Pause VOR einem Beat ist dessen Raumton-Vorlauf.
    Der Ton wird aus derselben Quellzeit gezogen wie das Bild der Sprecher-Spur ->
    Lippen sitzen frame-genau.
  - Zuhoer-Pruefung: laeuft eine Spur beim Zuhoeren in einen ANDEREN Sprechbereich derselben
    Person (zweiter Anlauf usw.), bewegen sich Lippen ohne Ton -> KONFLIKT. Abhilfe: `jumps`
    mit `at_beat` = Beat des ANDEREN (dorthin geht der Blick), Quelle am Bild aussuchen.

Aufruf:  python3 plan_timeline.py klon.json
Exit 2, wenn Konflikte gefunden wurden (Zeitachse wird trotzdem geschrieben).
"""
import json
import sys
from pathlib import Path

from klon_lib import band_ids, fps_of, fr, load_config


def plan(cfg):
    fps = fps_of(cfg)
    F = float(fps)
    ids = band_ids(cfg)
    gap_default = cfg.get("gap_s", 0.30)
    beats = []
    prev_end_s = None
    for i, b in enumerate(cfg["beats"]):
        if b["band"] not in ids:
            raise SystemExit(f"Beat {i}: unbekannte Spur {b['band']}")
        a, e = map(float, b["src"])
        n = fr(e - a, fps)
        if "out_start" in b:
            t = float(b["out_start"])
        elif b.get("continue_prev"):
            own = [x for x in beats if x["band"] == b["band"]]
            if not own:
                raise SystemExit(f"Beat {i}: continue_prev ohne vorherigen Beat derselben Spur")
            p = own[-1]
            t = p["f"][0] / F + (a - p["src"][0])
        elif i == 0:
            t = cfg.get("head_s", 0.5)
        else:
            t = prev_end_s + beats[-1]["gap_after"]
        f0 = fr(t, fps)
        beats.append(dict(i=i, band=b["band"], src=[a, e], f=[f0, f0 + n],
                          gap_after=float(b.get("gap_after", gap_default)),
                          continue_prev=bool(b.get("continue_prev")), text=b.get("text", "")))
        prev_end_s = (f0 + n) / F
    # Ausgabereihenfolge = zeitlich
    order = sorted(beats, key=lambda x: x["f"][0])
    nframes = max(b["f"][1] for b in beats) + fr(cfg.get("tail_s", 0.6), fps)

    # ---- Spuren ----
    tracks = {}
    for P in ids:
        pts = []  # (frame, src, kind, extra)
        for b in beats:
            if b["band"] == P and not b["continue_prev"]:
                pts.append(dict(f=b["f"][0], src=b["src"][0], kind="talk", beat=b["i"], mode="run"))
        for j in cfg.get("jumps", []):
            if j["band"] != P:
                continue
            if "at_beat" in j:
                f = beats[j["at_beat"]]["f"][0]
            elif "at_frame" in j:
                f = int(j["at_frame"])
            else:
                f = fr(j["at_s"], fps)
            pts.append(dict(f=f, src=float(j["src"]), kind="listen", mode=j.get("mode", "run"),
                            win_end=j.get("win_end"), note=j.get("note", "")))
        pts.sort(key=lambda p: (p["f"], p["kind"] != "talk"))
        # doppelte Frames: talk gewinnt
        uniq = []
        for p in pts:
            if uniq and uniq[-1]["f"] == p["f"]:
                continue
            uniq.append(p)
        pts = uniq
        if not pts:
            raise SystemExit(f"Spur {P} hat weder Beats noch jumps")
        if pts[0]["f"] > 0:
            p0 = pts[0]
            lead_src = p0["src"] - p0["f"] / F
            pts.insert(0, dict(f=0, src=max(0.0, lead_src), kind="lead", mode="run"))
        segs = []
        for k, p in enumerate(pts):
            b_end = pts[k + 1]["f"] if k + 1 < len(pts) else nframes
            if b_end <= p["f"]:
                continue
            s = dict(f=[p["f"], b_end], src=round(p["src"], 5), kind=p["kind"], mode=p["mode"])
            for key in ("beat", "win_end", "note"):
                if p.get(key) not in (None, ""):
                    s[key] = p[key]
            # nahtlos fortlaufende Segmente zusammenlegen
            if segs and segs[-1]["mode"] == "run" and s["mode"] == "run":
                prev = segs[-1]
                cont = prev["src"] + (prev["f"][1] - prev["f"][0]) / F
                if abs(cont - s["src"]) < 0.5 / F:
                    prev["f"][1] = s["f"][1]
                    continue
            segs.append(s)
        tracks[P] = segs

    def srcf(P, f):
        for s in tracks[P]:
            if s["f"][0] <= f < s["f"][1]:
                return s, s["src"] + (f - s["f"][0]) / F
        s = tracks[P][-1]
        return s, s["src"] + (f - s["f"][0]) / F

    problems = []
    # Talk-Segment darf nicht vor Beat-Ende abbrechen
    for b in beats:
        s, x = srcf(b["band"], b["f"][0])
        s2, x2 = srcf(b["band"], b["f"][1] - 1)
        if s is not s2 or abs(x - b["src"][0]) > 0.5 / F or s["mode"] != "run":
            problems.append(f"Beat {b['i']} ({b['band']}): Spur springt waehrend des Beats "
                            f"(Frame {b['f'][0]}-{b['f'][1]}) - jump verschieben")

    # ---- Ton ----
    cuts = [0] + [b["f"][1] for b in order[:-1]] + [nframes]
    for k in range(len(cuts) - 1):
        if cuts[k + 1] < cuts[k]:
            problems.append(f"Beats {order[k]['i']}/{order[k+1]['i']} ueberlappen im Ton - "
                            f"out_start pruefen")
    audio = []
    for k, b in enumerate(order):
        a, e = cuts[k], max(cuts[k], cuts[k + 1])
        P = b["band"]
        inner = sorted({s["f"][0] for s in tracks[P] if a < s["f"][0] < e})
        pts = [a] + inner + [e]
        for x, y in zip(pts, pts[1:]):
            if y <= x:
                continue
            s, src = srcf(P, x)
            if s["mode"] != "run":
                src = s["src"]  # Ping-Pong: Ton vorwaerts (Raumton), Bild pendelt
            audio.append(dict(band=P, f=[x, y], src=round(src, 5), beat=b["i"]))

    # ---- Zuhoer-Pruefung gegen Sprechbereiche ----
    speech = {}
    if cfg.get("speech_file") and Path(cfg["speech_file"]).exists():
        sp = json.loads(Path(cfg["speech_file"]).read_text())
        regions = sp["regions"] if isinstance(sp, dict) else sp
        for bd in cfg["bands"]:
            lo, hi = bd.get("take", [0, 1e9])
            speech[bd["id"]] = [r for r in regions if r[1] > lo and r[0] < hi]
    for bd in cfg["bands"]:
        if bd.get("speech"):
            speech[bd["id"]] = bd["speech"]
    conflicts = []
    takes = {bd["id"]: bd.get("take") for bd in cfg["bands"]}
    for P, segs in tracks.items():
        own = [b for b in beats if b["band"] == P]
        for s in segs:
            a = s["src"]
            b_ = s.get("win_end") if s["mode"] == "pingpong" else a + (s["f"][1] - s["f"][0]) / F
            tk = takes.get(P)
            if tk and (a < tk[0] - 1e-3 or b_ > tk[1] + 1e-3):
                # Quelle laeuft aus dem Take dieser Person heraus -> leerer Platz / falsches Outfit
                conflicts.append(dict(band=P, out_s=round(s["f"][0] / F, 2),
                                      src=[round(a, 2), round(b_, 2)],
                                      seg_kind=s["kind"] + " AUSSERHALB take " + str(tk)))
            if s["mode"] != "run":
                continue
            for r in speech.get(P, []):
                if not (r[1] > a and r[0] < b_):
                    continue
                # gehoert der Bereich zu einem eigenen Beat, der genau hier gespielt wird?
                ok = False
                for ob in own:
                    if r[1] > ob["src"][0] - 0.15 and r[0] < ob["src"][1] + 0.15:
                        f_expected = s["f"][0] + fr(ob["src"][0] - a, F)
                        if abs(f_expected - ob["f"][0]) <= 1:
                            ok = True
                if not ok:
                    out_a = (s["f"][0] + (max(r[0], a) - a) * F) / F
                    conflicts.append(dict(band=P, out_s=round(out_a, 2), src=r,
                                          seg_kind=s["kind"]))
    return dict(fps=f"{fps.numerator}/{fps.denominator}", nframes=nframes, beats=beats,
                tracks=tracks, audio=audio, conflicts=conflicts, problems=problems)


def main():
    cfg = load_config(sys.argv[1])
    T = plan(cfg)
    out = Path(cfg["workdir"]) / "timeline.json"
    out.write_text(json.dumps(T, indent=1))
    F = eval(T["fps"])
    print(f"fps {T['fps']}  Laenge {T['nframes']} Frames = {T['nframes']/F:.2f} s")
    for b in sorted(T["beats"], key=lambda x: x["f"][0]):
        print(f"  Beat {b['i']:2d} {b['band']:>3} out {b['f'][0]/F:6.2f}-{b['f'][1]/F:6.2f}"
              f"  src {b['src'][0]:8.2f}  {b['text'][:50]}")
    for P, segs in T["tracks"].items():
        print(f"Spur {P}: {len(segs)} Segmente")
        for s in segs:
            print(f"    f {s['f'][0]:5d}-{s['f'][1]:5d}  {s['kind']:6} {s['mode']:8} src {s['src']:8.3f}")
    for p in T["problems"]:
        print("PROBLEM:", p)
    for c in T["conflicts"]:
        print(f"KONFLIKT: Spur {c['band']} zeigt bei out {c['out_s']} s fremden Sprechbereich "
              f"{c['src']} ({c['seg_kind']}) -> jumps-Eintrag setzen")
    if not (cfg.get("speech_file") and Path(cfg["speech_file"]).exists()) and \
            not any(b.get("speech") for b in cfg["bands"]):
        print("WARNUNG: keine Sprechbereiche (speech_file/bands[].speech) -> Zuhoer-Pruefung "
              "nur gegen take-Grenzen. envelope.py laufen lassen.")
    if not T["conflicts"] and not T["problems"]:
        print("ok: keine Konflikte")
    print("->", out)
    sys.exit(2 if (T["conflicts"] or T["problems"]) else 0)


if __name__ == "__main__":
    main()
