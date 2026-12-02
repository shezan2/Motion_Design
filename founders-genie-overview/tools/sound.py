"""Sound for the Founders Genie overview film.

Writes edit/cues.json, mix/bed.wav (synthesised, licence-free music bed), mix/sfx.wav (CC0 effects placed on
the picture's frames) and mix/mix.wav. Loudness is set afterwards with ffmpeg loudnorm (see tools/export.sh).

usage: python3 tools/sound.py <sfx kit folder>
"""
import json, os, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve

SR, FPS, FRAMES = 48000, 30, 1222
N = int(round(FRAMES / FPS * SR))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = sys.argv[1]
os.makedirs(os.path.join(ROOT, 'mix'), exist_ok=True)
fs = lambda f: int(round(f / FPS * SR))


def db(x): return 10 ** (x / 20)


def load(rel):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(KIT, rel), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    x /= max(1e-9, np.abs(x).max())
    on = int(np.argmax(np.abs(x) > db(-30)))           # transient on the event frame
    x = x[max(0, on - int(.002 * SR)):]
    ramp = int(.003 * SR); x[:ramp] *= np.linspace(0, 1, ramp)
    return x


SFX = {
    'pop': 'pop/fs-824189-pop-in-sfx.ogg', 'pop2': 'pop/kenney-interface-drop-002.ogg',
    'tick': 'tick/fs384187.ogg', 'tick2': 'tick/fs528561.ogg', 'click': 'click/kenney-interface-select-001.ogg',
    'whoosh': 'whoosh/fs-683101-quick-woosh.ogg', 'swoosh': 'transition/fs-786514-swoosh-v2.ogg', 'swipe': 'transition/fs-702773-swipe-wav.ogg',
    'soft_hit': 'impact/kenney-impact-impactsoft-heavy-000.ogg', 'big_hit': 'impact/fs-177242-cinematic-impact.ogg',
    'riser': 'riser/fs-685256-riser-sound-effect-short-wav.ogg', 'shimmer': 'ding/fs-349504-triangle-open-04.ogg',
}
# frame, sound, gain dB, note.  Frames match the T table in html/index.html.
CUES = [
    (8, 'pop2', -22, 'question chip'), (26, 'pop', -22, 'question chip'), (44, 'pop2', -22, 'question chip'), (62, 'pop', -23, 'question chip'),
    (40, 'soft_hit', -15, '"questions." lands'),
    (118, 'tick', -15, 'keyword: validating an idea'), (150, 'tick', -15, 'keyword: finding customers'),
    (183, 'tick', -15, 'keyword: building the MVP'), (216, 'tick', -14, 'keyword: raising capital'),
    (286, 'riser', -13, 'questions converge (riser ends on the bars)'),
    (282, 'whoosh', -13, 'lime bars whip in'), (298, 'swoosh', -17, 'arc draws'),
    (317, 'big_hit', -7, 'bloom: night turns to day'), (340, 'pop', -19, 'wordmark'),
    (404, 'whoosh', -16, 'lockup leaves'), (414, 'swoosh', -17, 'expert tile arrives'), (436, 'tick2', -19, 'line joins them'),
    (446, 'pop', -14, '1:1'), (462, 'tick2', -21, 'chip'), (468, 'tick2', -21, 'chip'),
    (528, 'whoosh', -14, 'line inflates into the list'), (548, 'tick', -23, 'pill'), (554, 'tick', -24, 'pill'), (560, 'tick', -24, 'pill'),
] + [c for i in range(6) for c in ((590 + 72 * i, 'swoosh', -17, f'area {i + 1} opens'), (590 + 72 * i + 9, 'tick2', -22, f'area {i + 1} first chip'))] + [
    (1030, 'whoosh', -14, 'list collapses into the bars'), (1046, 'tick', -18, 'payoff line'), (1070, 'swipe', -19, 'highlighter'),
    (1120, 'whoosh', -16, 'payoff leaves'), (1126, 'swoosh', -17, 'arc draws'),
    (1135, 'soft_hit', -7, 'block lands: logo complete'), (1135, 'shimmer', -21, 'logo tail'), (1168, 'click', -14, 'CTA'),
]


def place(buf, x, frame, gain, align='start'):
    s = fs(frame)
    if align == 'end': s -= len(x)
    s = max(0, s); e = min(len(buf), s + len(x)); buf[s:e] += x[:e - s] * db(gain)


def sfx_track():
    lib = {k: load(v) for k, v in SFX.items()}
    lib['riser'] = lib['riser'][: int(np.argmax(np.abs(lib['riser']))) + int(.02 * SR)]   # cut at its peak
    buf = np.zeros(N)
    for f, k, g, _ in CUES:
        place(buf, lib[k], f, g, 'end' if k == 'riser' else 'start')
    return buf


# ------------------------------------------------------------------ music bed (100 BPM, 18 frames a beat)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


def saw(freq, t, n=14, detune=(0, -7, 7)):
    out = np.zeros_like(t)
    for c in detune:
        f0 = freq * 2 ** (c / 1200)
        for h in range(1, n + 1):
            if f0 * h > 9000: break
            out += np.sin(2 * np.pi * f0 * h * t + h * 0.7 + c) / h
    return out / len(detune)


def onepole(x, cutoff):
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x)


CHORDS = [  # (start frame, notes, brightness)
    (0, [47, 54, 57, 62, 66], 700), (144, [43, 50, 55, 59, 66], 760), (288, [45, 52, 57, 61, 64], 820),
    (314, [50, 57, 62, 66, 69, 76], 2000), (458, [47, 54, 59, 62, 66, 74], 2000), (602, [43, 50, 55, 59, 62, 71], 2100),
    (746, [45, 52, 57, 61, 64, 73], 2100), (890, [50, 57, 62, 66, 69, 78], 2200), (1034, [43, 50, 55, 59, 66, 74], 2000),
    (1137, [38, 50, 57, 62, 66, 69, 74], 2300),
]


def bed_track():
    pad = np.zeros(N)
    for i, (f0, notes, cut) in enumerate(CHORDS):
        f1 = CHORDS[i + 1][0] if i + 1 < len(CHORDS) else FRAMES
        a, b = fs(f0), min(N, fs(f1) + int(1.2 * SR))
        t = np.arange(b - a) / SR
        v = sum(saw(mtof(m), t) for m in notes) / len(notes)
        v = onepole(v, cut)
        att = 0.25 if f0 in (314, 1137) else 0.9
        env = np.minimum(1, t / att)
        rel_start = (fs(f1) - a) / SR
        env *= np.clip(1 - (t - rel_start) / 1.2, 0, 1)
        pad[a:b] += v * env
    # plucked arpeggio from the bloom to the logo, 8th notes (9 frames)
    pl = np.zeros(N)
    pattern = [0, 2, 4, 2, 5, 4, 2, 4]
    k = 0
    for f in range(330, 1128, 9):
        if 1120 <= f < 1137: continue
        notes = [c for c in CHORDS if c[0] <= f][-1][1]
        m = sorted(notes)[-5:][pattern[k % 8] % 5] + 12
        k += 1
        L = int(.55 * SR); t = np.arange(L) / SR
        x = (np.sin(2 * np.pi * mtof(m) * t) + .3 * np.sin(4 * np.pi * mtof(m) * t)) * np.exp(-t / .22)
        x[:96] *= np.linspace(0, 1, 96)
        place(pl, x, f, -4 if (k % 4 == 1) else -8)
    # soft pulse on the beat while the proof runs
    pu = np.zeros(N)
    for f in range(458, 1120, 18):
        L = int(.25 * SR); t = np.arange(L) / SR
        fr = 48 + 50 * np.exp(-t / .03)
        x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .09)
        place(pu, x, f, -2)
    # room: a short synthetic reverb
    rng = np.random.default_rng(7)
    ir = rng.standard_normal(int(2.2 * SR)) * np.exp(-np.arange(int(2.2 * SR)) / SR / .55)
    ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(pad * .6 + pl, ir)[:N]
    bed = pad * .55 + pl * .35 + wet * .45 + pu * .30
    # dynamics: quiet hook, a dip before each big hit, fade on the last second
    g = np.ones(N)
    tt = np.arange(N) / SR
    g *= np.interp(tt, [0, 2, 9.6, 10.47], [.55, .7, .9, 1.0])
    for hit in (317, 1136):
        a, b = fs(hit) - int(.28 * SR), fs(hit)
        g[a:b] *= np.linspace(1, .25, b - a); g[b:b + int(.08 * SR)] *= np.linspace(.25, 1, int(.08 * SR))
    g *= np.clip((N - np.arange(N)) / (1.1 * SR), 0, 1) ** .7
    bed *= g
    lp = onepole(bed, 15500)
    return lp / np.abs(lp).max()


def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        s = (x * 32767).astype(np.int16); w.writeframes(np.column_stack([s, s]).tobytes())


if __name__ == '__main__':
    sfx = sfx_track(); bed = bed_track()
    floor = np.random.default_rng(3).standard_normal(N) * db(-66)       # room-tone floor: no digital silence
    write(os.path.join(ROOT, 'mix', 'sfx.wav'), sfx * .9 + floor)
    write(os.path.join(ROOT, 'mix', 'bed.wav'), bed * db(-6))
    write(os.path.join(ROOT, 'mix', 'mix.wav'), (bed * db(-11) + sfx * .9 + floor) * .9)
    with open(os.path.join(ROOT, 'edit', 'cues.json'), 'w') as fh:
        json.dump({'fps': FPS, 'cues': [{'frame': f, 'at_s': round(f / FPS, 3), 'sound': k, 'file': SFX[k], 'gain_db': g, 'event': n}
                                        for f, k, g, n in sorted(CUES)]}, fh, indent=1)
    print('wrote mix/sfx.wav, mix/bed.wav, mix/mix.wav, edit/cues.json')
