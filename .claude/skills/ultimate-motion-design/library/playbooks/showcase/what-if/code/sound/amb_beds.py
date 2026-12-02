# BIBLIOTHEK (what-if): Atmo-Betten (F88). Kopie von Projekt What If/eigen/amb.py, nur AMB_DIR/AMB_K per Umgebung.
# BRAUCHT: ffmpeg, Loop-fähige Atmo-WAVs in AMB_DIR (Namen siehe ../../sound.md, privat). Fassung A/B noch nicht entschieden.
"""What If B – Atmo-Betten (F88, Nutzer 27.11.: „mir fehlt etwas Atmosphäre"). Dateien + Pegel-Logik aus Director Showcase (edit_v2/amb, mix3):
db = Showcase-db − 2 (Master) − 2,8 (unsere VO leiser) = −4,8. Showvideo (12,27–29,73) hat eigenen Ton -> dort kein Bett.
A = pro Welt ein Bett (wie Showcase v77/v79), B = ein durchgehendes Luft-Bett (field04 + waves wie Showcase-Intro amb_B).
usage: amb.py A|B out.wav [dur]"""
import subprocess, sys
import os
AMB = os.environ.get("AMB_DIR", "<projekte>/Director Showcase/edit_v2/amb")
K = float(os.environ.get("AMB_K", "-4.8"))
BEDS = {
 "A": [  # (file, t0, t1, showcase-db, fi, fo, lp)
    ("field04", 0.0, 1.45, 3, .15, .4, None),          # Wüste/Himmel
    ("waves", 0.2, 3.5, 8, .6, .3, None),               # Meer hinter dem Fenster
    ("el_lamp_hum", 1.2, 3.5, -6, .3, .25, None),       # Zimmer mit MacBook
    ("field04", 3.3, 5.75, -2, .3, .4, 3000),           # Pastell-Text: leise Luft
    ("waves", 5.5, 8.45, 6, .4, .4, 3000),              # Wolken: Höhenluft
    ("el_set_ambience", 8.2, 12.3, 15, .35, .2, None),  # Claude-Fenster: Raumton
    ("el_lamp_hum", 8.2, 12.3, -9, .35, .2, None),
    ("waves", 29.73, 31.6, 6, .1, .4, 3000),            # Flug durch die Wolken zum Laptop
    ("el_set_ambience", 31.3, 36.2, 15, .4, .4, None),  # Pixel-Welt / Pinnwand
    ("el_lamp_hum", 31.3, 36.2, -8, .4, .4, None),
    ("night_field", 35.9, 40.0, 0, .4, .8, 3000),       # Handy auf Weiß
 ],
 "B": [
    ("field04", 0.0, 12.3, 1, .15, .25, None),
    ("waves", 0.3, 12.3, 5, .8, .25, 3000),
    ("field04", 29.73, 40.0, 1, .15, .8, None),
    ("waves", 29.73, 40.0, 5, .3, .8, 3000),
 ]}
def build(v, out, dur):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]; fl, lab = [], ["[0:a]"]
    for k, (f, t0, t1, db, fi, fo, lp) in enumerate(BEDS[v]):
        L = t1 - t0; args += ["-stream_loop", "-1", "-i", f"{AMB}/{f}.wav"]
        c = f"atrim=0:{L},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,afade=t=in:d={fi},afade=t=out:st={L - fo}:d={fo},"
        if lp: c += f"lowpass=f={lp},"
        d = int(round(t0 * 1000)); fl.append(f"[{k + 1}:a]{c}volume={db + K:.1f}dB,adelay={d}|{d}[b{k}]"); lab.append(f"[b{k}]")
    fl.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,atrim=0:{dur}[a]")
    subprocess.run(args + ["-filter_complex", ";".join(fl), "-map", "[a]", "-ar", "48000", out], check=True); print("amb", v, len(BEDS[v]), "->", out)
if __name__ == "__main__": build(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 40.0)
