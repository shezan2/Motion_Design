# BIBLIOTHEK (what-if): zweite Pegel-Logik des Projekts (Anfang 0-12,3 s): Pegel RELATIV ZUR STIMME.
# Kopie von Projekt What If/edit/sfx/mix_sfx.py, nur Pfade per Umgebung (SFX_ROOT, SFX_LIB3, VO_WAV).
# Referenz = RMS der Sprechstellen (100-ms-Hüllkurve > 20 % des Maximums), jeder Cue wird auf RMS seines Körpers
# (-50 ms .. +200 ms um Anschlag/Spitze) normiert und dann um dB relativ gesetzt; 40 ms Ausblende; Limiter 0,89.
# Aufruf: python3 mix_sfx_rms.py B   (A = Version A).  BRAUCHT: ffmpeg, numpy. Die sceneB-Importzeile ist ein toter
# Rest aus dem Projekt (Modul wird geladen, aber nicht benutzt) und kann entfallen.
"""What If – SFX von Anfang an (Nutzer 25.11.). Klänge aus Nutzer-Bibliothek, Zeitpunkte = Bild-Ereignisse aus opening.py/scene2.py.
align 'onset' = Anschlag aufs Ereignis, 'peak' = lautester Punkt aufs Ereignis (Whooshes/Riser laufen IN den Moment).
Pegel relativ zur Sprach-Lautheit (VO-RMS in Sprechstellen) + dB je Cue; danach Limiter beim Export."""
import subprocess, numpy as np
from pathlib import Path
import os
L = Path(os.environ.get("SFX_ROOT", "<sound-library>"))
G = L / "Generiert (ElevenLabs, Skill Showreel)"; A = L / "ask ai [sfx]"; D1 = Path(os.environ.get("SFX_LIB_LOCAL", str(Path(__file__).parent / "lib"))); L3 = Path(os.environ.get("SFX_LIB3", "<projekte>/Director Showcase/edit_v2/lib3"))   # Klänge aus Director-Video 1
SR = 48000
ROOT = Path(__file__).resolve().parents[2]
VO = Path(os.environ.get("VO_WAV", str(ROOT / "edit/vo/voiceover_pause2.wav")))   # Nutzer 26.11.: Pause nach „skill file." 1,16 -> 0,50 s (7,30-7,96 s raus)
CUES = [  # (Zeit s, Datei, align, dB relativ zur Stimme, Notiz)
    (0.18, G / "whoosh_soft.mp3", "peak", -17, "Kamera fährt runter (schnellste Stelle)"),
    (0.07, A / "text [layer4, short].mp3", "onset", -22, "What"),
    (0.27, A / "text [layer4, short].mp3", "onset", -23, "if"),
    (0.00, A / "rise [reverb].mp3", "onset", -17, "Licht-Sound direkt an den Anfang (Nutzer)"),
    (1.36, G / "sparkle.mp3", "onset", -22, "Claude-Symbol dreht sich rein"),
    (1.52, G / "swipe.mp3", "onset", -22, "Claude kommt aus dem Logo"),
    (1.92, G / "whoosh_push.mp3", "peak", -16, "Zoom: Claude fliegt auf die Kamera zu"),
    (2.33, G / "pop_soft.mp3", "onset", -18, "videos"),
    (3.32, A / "whoosh 3.mp3", "peak", -19, "Block nach oben raus / Not kommt"),
    (3.63, G / "click_soft.mp3", "onset", -21, "an editor"),
    (4.27, L3 / "v_whoosh_digital_light_whoosh.wav", "peak", -22, "Durchstreichen 1 (F85: Papier raus, Strich-Whoosh)", dict(cut=.6)),
    (5.04, L3 / "v_whoosh_fast_whoosh.wav", "peak", -22, "Durchstreichen 2 (F85)", dict(cut=.6)),
    (5.30, G / "whoosh_soft.mp3", "peak", -21, "just this kommt"),
    (5.59, G / "pop_bright.mp3", "onset", -17, "this."),
]
import sys
VERSION = sys.argv[1] if len(sys.argv) > 1 else "A"
if VERSION == "B":                                                       # Version B: MacBook / Mission Control / Tippen (1,0–3,46 s)
    CUES = [c for c in CUES if not (1.0 <= c[0] < 3.46) or "Durchstreichen" in c[4]]
    CUES += [(1.18, G / "whoosh_soft.mp3", "peak", -19, "Zoom-out aufs MacBook"),
             (1.30, G / "swipe.mp3", "peak", -22, "Mission Control: Video schrumpft in die Leiste"),
             (1.50, G / "click_soft.mp3", "onset", -18, "Klick: Claude-Fenster nach vorne"),
             (1.90, G / "whoosh_soft.mp3", "peak", -25, "Fahrt aufs Eingabefeld"),
             ] # F88: Swipe 3.44 jetzt in eigen/sfx_end.py (SWIPE)
    sys.path.insert(0, str(ROOT / "eigen")); import importlib.util
    spec = importlib.util.spec_from_file_location("tb", ROOT / "eigen/sceneB.py")
    TYPED, CH_DT = [("could", 2.02), (" make", 2.18), (" videos", 2.38), (" like", 2.74), (" mine?", 2.96)], .045
    for w, t0 in TYPED:
        for i, ch in enumerate(w):
            if ch == " ": continue
            CUES.append((t0 + i * CH_DT, L / "keyboard press.mp3", "onset", -24 + (i % 3), f"Taste {ch}", dict(cut=.12, rate=1 + .04 * (i % 4))))
    # F84 (Nutzer 27.11.): Lücke 5,6–12,3 s – Zeiten = scene2.T (Video-Sekunden, Pausen schon abgezogen)
    CUES += [(6.17, A / "text [layer4, short].mp3", "onset", -23, "A"),
             (6.34, D1 / "tick50.wav", "onset", -24, "skill + Auswahl", dict(cut=.2)),
             (6.70, G / "pop_soft.mp3", "onset", -18, "file."),
             (7.00, A / "whoosh 2.mp3", "peak", -20, "Karte -> Vollbild, Laptop steigt aus den Wolken"),
             (7.18, A / "interface open [small].mp3", "onset", -25, "Pille I dropped it"),
             (7.44, G / "paper_slide.mp3", "onset", -21, "Blatt wird gezogen"),
             (7.64, A / "hover.mp3", "onset", -25, "Pille into Claude Code"),
             (7.94, G / "thud.mp3", "onset", -22, "Blatt landet im Eingabefeld"),
             (8.42, G / "whoosh_push.mp3", "peak", -18, "Zoom in Claude"),
             (10.72, G / "swoosh.mp3", "peak", -25, "Prompt fliegt hoch"),
             (10.82, G / "blips.mp3", "onset", -24, "Nachricht erscheint", dict(cut=.4)),
             (12.22, G / "whoosh_swipe.mp3", "peak", -18, "Swipe ins Showvideo")]
    # F91: Prompt-Tippen + Enter jetzt in eigen/sfx_end.py (Showcase Keyboard Writing 02 / Button)
def load(p, mono=False):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy(); assert len(a), p; return a
vo = load(VO)
env = np.sqrt(np.convolve((vo ** 2).mean(1), np.ones(4800) / 4800, "same"))
speech = env[env > env.max() * .2]; ref = float(np.sqrt((speech ** 2).mean()))
sfx = np.zeros((len(vo) + SR, 2), np.float32); log = []
for c in CUES:
    t, p, al, db, note = c[:5]; o = c[5] if len(c) > 5 else {}
    a = load(p)
    if o.get("rate", 1) != 1:                                           # schneller abspielen = höher (wie Director-Video 1)
        n = int(len(a) / o["rate"]); a = np.stack([np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a[:, k]) for k in range(2)], 1).astype(np.float32)
    if "cut" in o: a = a[:int(o["cut"] * SR)]
    m = np.abs(a).max(1)
    e = np.convolve(m, np.ones(480) / 480, "same")
    off = int(np.argmax(m > m.max() * .15)) if al == "onset" else int(np.argmax(e))
    body = a[max(0, off - 2400):off + 9600]
    a = a / (np.sqrt((body ** 2).mean()) + 1e-9) * ref * 10 ** (db / 20)
    f = min(len(a), int(.04 * SR)); a[-f:] *= np.linspace(1, 0, f)[:, None]
    s = int(round(t * SR)) - off; a0 = max(0, -s); s = max(0, s); en = min(len(sfx), s + len(a) - a0)
    sfx[s:en] += a[a0:a0 + en - s]
    log.append(f"{t:6.2f}  {p.name[:34]:34s} {al:5s} {db:+d} dB  {note}")
out = sfx.copy(); out[:len(vo)] += vo
d = Path(os.environ.get("OUT_DIR", ".")); d.mkdir(parents=True, exist_ok=True)
def save(x, fn):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "alimiter=limit=0.89:level=false", "-c:a", "pcm_s16le", str(d / fn)], input=x.astype(np.float32).tobytes(), check=True)
save(out, f"mix_mit_sfx{'_B' if VERSION == 'B' else ''}.wav"); save(sfx, f"sfx_stem{'_B' if VERSION == 'B' else ''}.wav")
(d / f"cues{'_B' if VERSION == 'B' else ''}.txt").write_text("\n".join(log) + "\n"); print("\n".join(log)); print("peak vor Limiter", round(float(np.abs(out).max()), 3))
