# Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
# Braucht: ffmpeg, numpy, plan/sfx.json, plan/beats.json, Sounds unter assets/sfx/ (NICHT in der Bibliothek, siehe sound.md). CUT/WA/WL muessen = remotion/src/hookTime.ts sein.
# Pfade: aus dem Projektordner starten oder SHOWREEL_PROJ=/pfad/zum/projekt setzen.
"""plan/sfx.json → assets/sfx_track.wav (+ remotion/public/sfx_track.wav). Zeiten aus demselben Takt wie das Bild:
hook-g → echte Zeit ueber dieselbe Verzerrung wie Reel.tsx (hookTime), Wort-Cues aus plan/beats.json.
Usage: python3 tools/sfx.py"""
import os as _os; _os.chdir(_os.environ.get('SHOWREEL_PROJ', '.'))
import json, subprocess, zlib, numpy as np
SR = 48000
MASTER_DB = 7  # neue ElevenLabs-Sounds sind auf -1 dBFS normalisiert (alte lokale Samples brauchten +13)
CUT, WA, WL = 54, 76, 120  # = Reel.tsx hookTime
def hook_time(g):
    x = min(1, max(0, (g - WA) / WL)); return g + CUT * x * x * (3 - 2 * x)
def real_from_hook(h):
    lo, hi = 0.0, h
    for _ in range(60):
        m = (lo + hi) / 2
        (lo, hi) = (m, hi) if hook_time(m) < h else (lo, m)
    return lo
beats = json.load(open('plan/beats.json'))
def word_g(w, nth=1):
    hits = [b for b in beats['words'] if b['w'] == w]  # Gross-/Kleinschreibung zaehlt
    return hits[nth - 1]['g']
def load(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'assets/sfx/{f}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()
total = beats['total']
mix = np.zeros(int(total * SR) + SR, np.float32)
rows = []
for c in json.load(open('plan/sfx.json'))['cues']:
    if 'hook' in c: g = real_from_hook(c['hook'])
    elif 'gp' in c: g = real_from_hook(c['gp'] + 84)
    elif 'word' in c: g = word_g(c['word'], c.get('nth', 1)) + c.get('off', 0)
    else: g = c['real']
    t = g / 60
    x = load(c['f'])
    if c.get('in'): x = x[int(c['in'] * SR):]
    # Einsatz = erste Stelle ueber -36 dB vom Spitzenwert
    thr = np.abs(x).max() * 10 ** (-36 / 20)
    on = int(np.argmax(np.abs(x) > thr))
    x = x[on:]
    if c.get('len'): x = x[:int(c['len'] * SR)]
    # Tonhoehe: explizit ('pitch' in Halbtoenen) oder leise Streuung fuer UI-Kontakte, damit nichts zweimal gleich klingt
    pitch = c.get('pitch')
    if pitch is None and any(k in c['f'] for k in ('pop', 'click', 'tick', '/b_')):
        pitch = (zlib.crc32(c['n'].encode()) % 9 - 4) * 0.3
    if pitch:
        r = 2 ** (pitch / 12); x = np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x).astype(np.float32)
    n = len(x); fo = min(n, int(0.03 * SR)); x[n - fo:] *= np.linspace(1, 0, fo)
    x[:min(n, 48)] *= np.linspace(0, 1, min(n, 48))
    lead = 0
    if c.get('align') == 'peak':
        env = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); lead = int(np.argmax(env))
    st = int(t * SR) - lead
    x = x * 10 ** ((c['db'] + MASTER_DB) / 20)
    if st < 0: x = x[-st:]; st = 0
    mix[st:st + len(x)] += x[:len(mix) - st]
    rows.append(f"{t:6.2f}s  {c['n']}  ({c['f']}, {c['db']} dB{', Spitze' if lead else ''})")
mix = mix[:int(total * SR)]
peak = np.abs(mix).max()
# einzelne Ueberlagerungen per Limiter abfangen statt die ganze Spur leiser zu ziehen
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'alimiter=limit=0.9:attack=1:release=40:level=0',
                '-ac', '2', '-c:a', 'pcm_s16le', 'assets/sfx_track.wav'], input=mix.astype('<f4').tobytes(), check=True)
subprocess.run(['ln', '-f', 'assets/sfx_track.wav', 'remotion/public/sfx_track.wav'], check=True)
print('\n'.join(rows)); print('peak vor Limit', round(float(peak), 3))
