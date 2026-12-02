"""Sound for the Founders Genie overview film.

Writes edit/cues.json, mix/bed.wav (synthesised, licence-free music bed), mix/sfx.wav (CC0 effects placed on
the picture's frames) and mix/mix.wav. Loudness is set afterwards with ffmpeg loudnorm (see tools/export.sh).

usage: python3 tools/sound.py <sfx kit folder>
"""
import json, os, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve

SR, FPS, FRAMES = 48000, 30, 1380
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
# Timing table: keep identical to `T` in html/index.html.
T = dict(kw=[118, 168, 204, 247], conv=286, bars=312, arc=326, bloom=342, lock=354, wm=368, tag=384, b4=480, b5=600,
         open0=664, period=72, conv2=1104, pay=1120, payOut=1212, arc2=1218, drop=1222, wm2=1236, line2=1250, cta=1260)
BIG_HIT = T['bloom'] + 3
LOGO_HIT = T['drop'] + 5
# frame, sound, gain dB, note
CUES = [
    (8, 'pop2', -22, 'question chip'), (26, 'pop', -22, 'question chip'), (44, 'pop2', -22, 'question chip'), (62, 'pop', -23, 'question chip'),
    (40, 'soft_hit', -15, '"questions." lands'),
] + [(f, 'tick', -15, f'keyword {i + 1}') for i, f in enumerate(T['kw'])] + [
    (T['bars'] + 2, 'riser', -13, 'questions converge (riser ends as the bars arrive)'),
    (T['bars'] - 2, 'whoosh', -13, 'lime bars whip in'), (T['arc'], 'swoosh', -17, 'arc draws'),
    (BIG_HIT, 'big_hit', -7, 'bloom: night turns to day'), (T['wm'], 'pop', -19, 'wordmark'),
    (T['b4'], 'whoosh', -16, 'lockup leaves'), (T['b4'] + 10, 'swoosh', -17, 'expert tile arrives'), (T['b4'] + 32, 'tick2', -19, 'line joins them'),
    (T['b4'] + 42, 'pop', -14, '1:1'), (T['b4'] + 58, 'tick2', -21, 'chip'), (T['b4'] + 64, 'tick2', -21, 'chip'),
    (T['b5'], 'whoosh', -14, 'line inflates into the list'), (T['b5'] + 20, 'tick', -23, 'pill'), (T['b5'] + 26, 'tick', -24, 'pill'), (T['b5'] + 32, 'tick', -24, 'pill'),
] + [c for i in range(6) for c in ((T['open0'] + T['period'] * i, 'swoosh', -17, f'area {i + 1} opens'),
                                    (T['open0'] + T['period'] * i + 9, 'tick2', -22, f'area {i + 1} first chip'))] + [
    (T['conv2'], 'whoosh', -14, 'list collapses into the bars'), (T['pay'], 'tick', -18, 'payoff line'), (T['pay'] + 40, 'swipe', -19, 'highlighter'),
    (T['payOut'], 'whoosh', -16, 'payoff leaves'), (T['arc2'], 'swoosh', -17, 'arc draws'),
    (LOGO_HIT, 'soft_hit', -7, 'block lands: logo complete'), (LOGO_HIT, 'shimmer', -21, 'logo tail'), (T['cta'], 'click', -14, 'CTA'),
    (1344, 'shimmer', -20, 'tail under the last word, rings to the end'),
]

# Voiceover: (start s in the take, end s in the take, start s in the film, line). Take: edit/vo/hope-take1.mp3
VO = [
    (0.06, 1.24, 0.10, 'Building a startup?'),
    (1.59, 3.21, 1.35, 'So many questions.'),
    (3.59, 5.40, 3.75, "Whether you're validating an idea,"),
    (5.65, 6.80, 5.62, 'finding customers,'),
    (6.97, 8.31, 6.83, 'building the MVP,'),
    (8.33, 9.46, 8.27, 'or raising capital.'),
    (9.96, 10.91, 12.30, 'Founders Genie.'),
    (11.31, 13.95, 13.35, 'Practical, one-on-one startup advisory.'),
    (14.33, 17.19, 16.55, 'We connect founders with experienced professionals.'),
    (17.54, 18.41, 19.55, 'Hands-on help,'),
    (18.57, 19.97, 20.55, 'across six areas.'),
    (20.30, 21.44, 22.43, 'Strategy and growth.'),
    (21.82, 23.43, 24.83, 'Fundraising and finance.'),
    (23.69, 24.97, 27.23, 'Product and technology.'),
    (25.32, 26.68, 29.63, 'Marketing and branding.'),
    (27.01, 28.47, 32.03, 'People and operations.'),
    (28.75, 30.37, 34.43, 'And business development.'),
    (30.74, 31.98, 37.38, 'Practical advice.'),
    (32.24, 33.57, 38.70, 'Actionable outcomes.'),
    (33.82, 36.01, 41.70, 'For founders, at every stage.'),
    (36.35, 37.73, 44.05, 'Message us on LinkedIn.'),
]


def vo_track(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    take = np.frombuffer(raw, np.float32).astype(np.float64)
    buf = np.zeros(N); speech = np.zeros(N, bool); ref = None
    for a, b, at, _ in VO:
        x = take[int(a * SR):int(b * SR)].copy()
        rms = np.sqrt(np.mean(x[np.abs(x) > db(-45) * np.abs(x).max()] ** 2))      # speech loudness of the line
        ref = ref or rms
        x *= ref / rms                                                               # level-match every line
        f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        s = int(round(at * SR)); e = min(N, s + len(x))
        assert not speech[s:e].any(), f'VO overlap at {at}'
        buf[s:e] += x[:e - s]; speech[s:e] = True
    return buf / np.abs(buf).max() * db(-3), speech


def duck(speech, depth_db=-17, pre=.15, post=.25, smooth=.03):
    """gain curve: -depth while the voice speaks, clamped `pre` s before each word and held `post` s after"""
    from scipy.ndimage import maximum_filter1d
    from scipy.signal import filtfilt
    on = speech.astype(float)
    on = maximum_filter1d(on, int((pre + post) * SR) + 1, origin=int((post - pre) / 2 * SR))
    g = np.where(on > 0, db(depth_db), 1.0)
    k = np.exp(-1 / (smooth * SR))
    return filtfilt([1 - k], [1, -k], g)


def srt(path):
    def ts(t): ms = int(round(t * 1000)); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
    groups = [[0, 1], [2], [3], [4], [5], [6, 7], [8], [9, 10], [11], [12], [13], [14], [15], [16], [17, 18], [19], [20]]
    with open(path, 'w') as fh:
        for n, g in enumerate(groups, 1):
            a = VO[g[0]][2]; b = VO[g[-1]][2] + VO[g[-1]][1] - VO[g[-1]][0] + .25
            if n < len(groups): b = min(b, VO[groups[n][0]][2] - .04)
            fh.write(f"{n}\n{ts(a)} --> {ts(b)}\n{' '.join(VO[i][3] for i in g)}\n\n")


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
    for hit in (BIG_HIT, LOGO_HIT):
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
    # usage: python3 tools/sound.py <sfx kit> [--vo take.mp3]   (with --vo: voice + SFX, no music)
    sfx = sfx_track()
    floor = np.random.default_rng(3).standard_normal(N) * db(-66)       # room-tone floor: no digital silence
    if '--vo' in sys.argv:
        vo, speech = vo_track(sys.argv[sys.argv.index('--vo') + 1])
        mix = vo + sfx * .9 * duck(speech) + floor
        write(os.path.join(ROOT, 'mix', 'vo.wav'), vo + floor)
        write(os.path.join(ROOT, 'mix', 'sfx_vo.wav'), sfx * .9 * duck(speech) + floor)
        write(os.path.join(ROOT, 'mix', 'mix_vo.wav'), mix / np.abs(mix).max() * .9)
        srt(os.path.join(ROOT, 'final', 'founders-genie-overview-9x16.srt'))
        print('wrote mix/vo.wav, mix/mix_vo.wav, final/founders-genie-overview-9x16.srt')
    else:
        bed = bed_track()
        write(os.path.join(ROOT, 'mix', 'sfx.wav'), sfx * .9 + floor)
        write(os.path.join(ROOT, 'mix', 'mix.wav'), (bed * db(-11) + sfx * .9 + floor) * .9)
    with open(os.path.join(ROOT, 'edit', 'cues.json'), 'w') as fh:
        json.dump({'fps': FPS, 'cues': [{'frame': f, 'at_s': round(f / FPS, 3), 'sound': k, 'file': SFX[k], 'gain_db': g, 'event': n}
                                        for f, k, g, n in sorted(CUES)],
                   'vo': [{'film_s': at, 'take_s': [a, b], 'line': t} for a, b, at, t in VO]}, fh, indent=1)
