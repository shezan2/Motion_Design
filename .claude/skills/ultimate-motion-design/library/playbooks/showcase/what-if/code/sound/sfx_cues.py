# BIBLIOTHEK (what-if): SFX-Cue-Builder mit Pegel-Logik. Kopie von Projekt What If/eigen/sfx_end.py (v61), nur Pfade per
# Umgebung + optional eigene Cue-Liste (CUES_JSON). Die Cue-Liste unten ist das echte Ende des Videos (Zeiten = Video-s).
# BRAUCHT: ffmpeg; zwei Sound-Ordner mit <name>.wav (48 kHz Stereo) + _meta.json {name: {dur, onset, peak, peak_db}}
#   (peak_db = Maximum der 10-ms-RMS in dB, onset = erstes 10-ms-Fenster > peak_db - 30 dB) -> make_meta.py.
#   SFX_LIB2 = Ordner mit Offset +2 dB (im Projekt: Director-Showcase lib2), SFX_LIB3 = Ordner mit Offset -2,5 dB (Vector-Pack).
# Die Klangdateien selbst sind gekaufte/Abo-Packs (privat) und liegen NICHT in der Bibliothek, siehe ../../sound.md.
"""What If B – Sounddesign Ende (ab 28,6 s), Nutzer 27.11.: „schau sie dir in den vergangenen Showcase-Videos vom Director an".
Klangsprache 1:1 aus Director Showcase v83 (edit_v2/cues_v2.json + README): Text = tick_metal/tick50/click1 (lib2),
Buchstaben = Cutter-Klicks knf_*, Zettel = v_whoosh_slide_appear (-12, cut .6, rate/pan variiert), Schwenk = ES Hollow Low
tief/dumpf, Fahrt in den PC = Slide Transition Whoosh lp2.5k, Stempel = impact_dark + drum_flam_low, Tastatur = Einzelklicks.
Pegel-Logik wie mix3 (Ziel = RMS-10ms-Spitze, lib3 -2,5 dB, lib2 +2 dB) + OFF = Pegel-Ausgleich unsere VO vs Showcase-VO (-2,8 dB).
Zeiten = Video-Sekunden v57 (Wörter aus words.json + VOSHIFT 15.78 / PXGAP .1; Bild aus px.js T + scene3_end TM).
usage: sfx_end.py out.wav [dur]"""
import json, subprocess, sys, os
DS = "<projekte>/Director Showcase"
L2 = os.environ.get("SFX_LIB2", f"{DS}/edit/sfx/lib2"); L3 = os.environ.get("SFX_LIB3", f"{DS}/edit_v2/lib3")
m2, m3 = json.load(open(f"{L2}/_meta.json")), json.load(open(f"{L3}/_meta.json"))
OFF = float(os.environ.get("SFX_OFF", "-2.8"))      # Pegel-Ausgleich: unsere VO gegen die VO, auf der die Ziel-dB abgenommen wurden
TW = 29.73
# F88 (Nutzer 27.11.): Swipe MacBook -> „Not an editor" zur Auswahl (SWIPE=1..4), Peak auf dem Whip-Schnitt 3,44
SWIPES = {"1": ("v_transition_flangy_whoosh_fast", -15, {}),
          "2": ("v_whoosh_airy_granular_transition", -15, dict(cut=1.0, fo=.4)),
          "3": ("whoosh4", -12, dict(cut=1.4, lp=1500, ss=.46, fo=.45)),
          "4": ("v_whoosh_slide_transition_whoosh_01", -14, dict(lp=2500))}
_sw = SWIPES.get(os.environ.get("SWIPE", "1"))
C = [
    # F86 (Nutzer 27.11.): drei Punkte bei „What if…" = 1:1 Director Showcase (cues_v2: click1 -24/-23/-22, cut .2, rate 1/1.08/1.16),
    # Zeit = Erscheinen der Punkte (opening.py: B_IF + .3 + k·.14)
    ("click1", 0.667, "onset", -24, dict(cut=.2)),
    ("click1", 0.807, "onset", -23, dict(cut=.2, rate=1.08)),
    ("click1", 0.947, "onset", -22, dict(cut=.2, rate=1.16)),
    (_sw[0], 3.44, "peak", _sw[1], _sw[2]),
    # F89 (Nutzer 27.11.): „a team," kommt mit dem Text-Klick wie im Director Showcase (tick50 -17, cut .12), sichtbar ab 4,72
    ("tick50", 4.71, "onset", -17, dict(cut=.12)),
    # F90 (Nutzer 27.11.): Mausklick, wenn der Zeiger das Blatt packt (press() ab TA+.01 = 7,25)
    ("v_click_click_selection_pointer_01", 7.25, "onset", -17, {}),
    # F91 (Nutzer 27.11.): „gave it one prompt" anderes Tippen = Showcase Keyboard Writing 02 (8,60–9,75), Enter = eigener Button-Sound
    ("v_text_keyboard_writing_02", 8.60, "onset", -14, dict(cut=1.2, fo=.15)),
    ("v_click_button_switch_02", 10.59, "onset", -15, {}),
    # Fahrt aus dem weißen Blitz auf den Laptop zu
    ("v_whoosh_slide_transition_whoosh_01", TW + .06, "peak", -14, dict(lp=2500)),
    # Every / frame / you just / watched (Buchstaben)
    ("tick_metal", 29.72, "onset", -23, dict(cut=.2)),
    ("tick_metal", 30.06, "onset", -23, dict(cut=.2, rate=1.06)),
    ("tick50", 30.42, "onset", -24, dict(cut=.2)),
] + [(f"knf_{i+1}", 30.80 + i * .067, "onset", -24, dict(cut=.12)) for i in range(7)] + [
    # Rauszoomen in die Pixel-Welt + Schwenk durch den Raum
    ("v_whoosh_airy_whoosh_04", 31.40, "peak", -16, dict(ss=0, cut=1.0, fo=.45, lp=3000)),
    ("v_es_hollow_low", 32.05, "peak", -20, dict(ss=5.97, cut=1.9, fi=.5, fo=.6, rate=.85, lp=3000)),
    # Skill-Datei kommt aus dem Bildschirm (+ Funken), Wörter drumherum
    ("v_foley_paper_flap_01", 31.50, "onset", -20, dict(cut=.5)),
    ("v_popup_particles_popup_01", 31.52, "onset", -25, dict(cut=.6)),
    ("tick_metal", 31.58, "onset", -23, dict(cut=.2)),
    ("tick_metal", 31.78, "onset", -23, dict(cut=.2, rate=1.06)),
    ("tick_metal", 32.00, "onset", -23, dict(cut=.2, rate=1.12)),
    ("deepdry", 32.32, "onset", -20, dict(cut=.45, fo=.2)),
    # Kamera hoch zur Pinnwand, Datei fliegt mit
    ("v_whoosh_paper_fast_whoosh", 33.18, "peak", -19, {}),
    # Zettel „And right now" / „you're thinking" + Pins + roter Faden
    ("v_whoosh_slide_appear", 33.30, "peak", -12, dict(cut=.6, fo=.25, pan=-.3)),
    ("click1", 33.53, "onset", -22, dict(cut=.15)),
    ("v_whoosh_slide_appear", 33.94, "peak", -12, dict(cut=.6, fo=.25, rate=1.06, pan=.25)),
    ("click1", 34.17, "onset", -22, dict(cut=.15, rate=1.08)),
    ("v_whoosh_light_whoosh_03", 34.26, "peak", -25, dict(cut=.5)),
    # Fahrt zum Stempel, „NO WAY." knallt drauf, Marker-Kreis
    ("v_whoosh_fast_whoosh_granular", 34.78, "peak", -24, dict(cut=1.0, fo=.35)),
    ("impact_dark", 34.93, "onset", -12, dict(cut=2.4, fo=.6)),
    ("v_popup_drum_flam_low", 34.93, "onset", -22, dict(cut=.5)),
    ("v_text_pen_writing_single_stroke_01", 35.27, "onset", -18, dict(cut=.55, fo=.15)),
    # Flug durch den Stempel ins Weiß, Handy fliegt rein
    ("v_el_whoosh_push", 36.04, "peak", -14, {}),
    ("v_whoosh_airy_tonal_whoosh_02", 36.16, "peak", -18, dict(rate=.85)),
    ("tick50", 35.98, "onset", -25, dict(cut=.2)),                       # Pill „Want it?"
    # Tap aufs Kommentarfeld (+ Zoom), Tippen „director", Senden, Kommentar erscheint
    ("v_whoosh_fast_whoosh", 36.44, "peak", -24, dict(rate=1.2)),
    ("v_click_click_01", 36.40, "onset", -18, {}),
] + [(f"v_click_keyboard_click_0{1 + i % 3}", 36.83 + i / 14, "onset", -21 - (i % 2), dict(cut=.12, rate=1 + .03 * (i % 4))) for i in range(8)] + [
    ("es_msg_confirm", 37.76, "onset", -16, {}),
    ("v_whoosh_light_whoosh_02", 37.95, "peak", -26, dict(cut=.6)),
    ("v_popup_digital_popup_01", 38.36, "onset", -20, dict(cut=.4)),
    ("tick50", 38.02, "onset", -24, dict(cut=.2, rate=1.06)),            # Pill „I'll send it to your DM."
]

def build(out, dur):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]
    fl, lab = [], ["[0:a]"]
    for k, (name, t, anc, target, o) in enumerate(C):
        lib3 = name in m3; m = (m3 if lib3 else m2)[name]; rate = o.get("rate", 1.)
        ss = o.get("ss", max(0., m["onset"] - .02) if anc == "onset" else 0.)
        a = ((m["onset"] if anc == "onset" else m["peak"]) - ss) / rate
        st = t - a
        f = f"atrim=start={ss}" + (f":duration={o['cut']}" if o.get("cut") else "") + ",asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,"
        if rate != 1.: f += f"asetrate={int(48000 * rate)},aresample=48000,"
        if o.get("lp"): f += f"lowpass=f={o['lp']}:p=2,lowpass=f={o['lp']},"
        if o.get("fi"): f += f"afade=t=in:d={o['fi']},"
        if o.get("cut"): fo = o.get("fo", .06); f += f"afade=t=out:st={max(0, o['cut'] / rate - fo)}:d={fo},"
        if st < 0: f += f"atrim=start={-st},asetpts=PTS-STARTPTS,"
        if o.get("pan"): p = o["pan"]; f += f"pan=stereo|c0={1 - max(0, p):.2f}*c0|c1={1 + min(0, p):.2f}*c1,"
        g = target - m["peak_db"] + (-2.5 if lib3 else 2.) + OFF; d = max(0, int(round(st * 1000)))
        args += ["-i", f"{L3 if lib3 else L2}/{name}.wav"]
        fl.append(f"[{k + 1}:a]{f}volume={g:.1f}dB,adelay={d}|{d}[s{k}]"); lab.append(f"[s{k}]")
    fl.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,atrim=0:{dur}[a]")
    args += ["-filter_complex", ";".join(fl), "-map", "[a]", "-ar", "48000", out]
    subprocess.run(args, check=True); print("cues", len(C), "->", out)

if __name__ == "__main__":
    if os.environ.get("CUES_JSON"):                                     # eigene Cue-Liste: [[name, t, "onset"|"peak", ziel_db, {opts}], ...]
        C[:] = [tuple(c) for c in json.load(open(os.environ["CUES_JSON"]))]
    build(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 40.0)
