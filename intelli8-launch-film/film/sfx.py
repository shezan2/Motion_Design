"""Sound effects only (no music, no voice), synthesised here and placed on the film's own beats: python sfx.py <out.wav>"""
import numpy as np, sys, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; L = 36.0; N = int(L * SR); rng = np.random.default_rng(8); dry = np.zeros((N + SR * 3, 2)); placed = []
def bp(x, lo, hi): return sosfilt(butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x)
def put(x, at, db, pan=(0, 0), name=''):
    n = len(x); p = np.linspace(pan[0], pan[1], n); g = 10 ** (db / 20); s = int(at * SR); a = max(0, -s); s = max(0, s); x = x[a:]; p = p[a:]
    dry[s:s + len(x), 0] += x * g * np.sqrt((1 - p) / 2) * 1.41; dry[s:s + len(x), 1] += x * g * np.sqrt((1 + p) / 2) * 1.41
def whoosh(t0, t1, peak, lo, hi, db, pan=(0, 0), name=''):
    """Air that follows a move from t0 to t1, brightest and loudest at `peak`."""
    n = int((t1 - t0) * SR); u = np.arange(n) / n; k = (peak - t0) / (t1 - t0); w = np.where(u < k, u / k, (1 - u) / (1 - k)); w = w * w * (3 - 2 * w)
    x = rng.standard_normal(n); bands = np.geomspace(lo, hi, 7); out = np.zeros(n); c = np.log(lo) + (np.log(hi) - np.log(lo)) * w
    for b in bands: out += bp(x, b * .75, min(b * 1.35, 20000)) * np.exp(-((np.log(b) - c) / .42) ** 2) * (lo / b) ** .25
    out *= w ** 1.6; out /= np.sqrt(np.convolve(out ** 2, np.ones(2400) / 2400, 'same').max()) + 1e-9; put(out * .35, t0, db, pan); placed.append((peak, 'air', name))
def thump(t, f, db, d=.16, name=''):
    n = int(.8 * SR); q = np.arange(n) / SR; f_ = f * (1 + 1.3 * np.exp(-q / .018)); x = np.sin(2 * np.pi * np.cumsum(f_) / SR) * np.minimum(q / .003, 1) * np.exp(-q / d); x += .30 * np.sin(4 * np.pi * np.cumsum(f_) / SR) * np.exp(-q / (d * .5)) * np.minimum(q / .003, 1) + .16 * np.sin(8 * np.pi * np.cumsum(f_) / SR) * np.exp(-q / (d * .25)) * np.minimum(q / .003, 1); x += .14 * bp(rng.standard_normal(n), 300, 1400) * np.exp(-q / .02); put(x * .62, t, db - 1.5); placed.append((t, 'hit', name))
def touch(t, f, db, pan=0, name=''):
    n = int(.25 * SR); q = np.arange(n) / SR; x = .55 * np.sin(2 * np.pi * f * q) * np.exp(-q / .022) + .35 * np.sin(2 * np.pi * f * 2.76 * q) * np.exp(-q / .009) + .5 * bp(rng.standard_normal(n), 1800, 6500) * np.exp(-q / .004); put(x * np.minimum(q / .0008, 1) * .6, t, db + 6, (pan, pan)); placed.append((t, 'touch', name))
thump(.08, 62, -13, name='display on'); touch(.08, 520, -20, name='display on')
whoosh(1.0, 3.1, 2.1, 300, 2400, -25, (-.5, .5), 'light streak')
whoosh(3.2, 5.0, 4.1, 180, 1700, -17, name='number lifts'); whoosh(3.8, 7.2, 5.1, 260, 3000, -19, (-.3, .4), 'ribbon opens')
whoosh(7.9, 10.4, 9.25, 160, 4200, -11, (.3, -.6), 'ribbon sweeps'); thump(10.06, 74, -13, name='number lands')
whoosh(10.5, 13.05, 12.1, 420, 2300, -21, (-.4, .15), 'ribbon drains'); thump(12.98, 92, -18, .1, 'logo 8 fills')
whoosh(12.9, 15.0, 13.9, 220, 1500, -19, name='bar rises')
for i, (t, f) in enumerate(zip([14.3, 14.56, 14.82, 15.08, 15.34, 15.60, 16.45, 16.75], [410, 436, 398, 452, 470, 448, 505, 540])): touch(t, f, -14 + [0, -1.5, -.5, -2, 0, -1, .5, 1.5][i], [-.4, .4, -.4, .4, -.15, .15, -.3, .3][i], f'contact {i + 1}')
whoosh(15.65, 17.1, 16.35, 300, 2100, -19, name='bar rolls'); whoosh(17.3, 19.9, 18.9, 150, 2600, -15, name='figure climbs'); thump(19.65, 66, -15, .2, 'figure whole')
whoosh(19.5, 21.6, 20.6, 120, 700, -20, name='levels fill')
whoosh(22.45, 23.8, 23.12, 200, 5000, -11, name='light floods'); thump(23.8, 84, -15, .12, 'figure lands in the app')
whoosh(25.75, 26.8, 26.25, 500, 4200, -16, (.6, -.2), 'screen moves on'); whoosh(26.3, 28.8, 27.4, 150, 900, -21, name='push in')
E5 = lambda u: u * u * u * (u * (6 * u - 15) + 10); xs = [105.9, 211.3, 316.3, 421.6, 526.9, 631.9, 743.1]
for i, x in enumerate(xs):   # each reading ticks as the drawn line reaches it (same easing as the page)
    v = i / 6; u = np.linspace(0, 1, 5001); t = 26.75 + 2.45 * u[np.searchsorted(E5(u), min(v, .9999))]; t = max(t, 26.95) if i < 6 else 29.05; touch(t, [560, 545, 520, 505, 480, 470, 440][i], -17 + [1, 2.5, 2, 1, .5, 1, 2][i], -.5 + i / 6, f'reading {i + 1}')
whoosh(30.2, 33.0, 31.75, 200, 3600, -13, (-.4, .35), 'line curls into the 8'); thump(32.9, 70, -11, .2, 'the 8 closes')
thump(33.52, 58, -13, .11, 'heart lands'); thump(33.76, 50, -17, .12, 'heart, second beat')
q = np.arange(int(1.3 * SR)) / SR; ir = np.stack([bp(rng.standard_normal(len(q)), 250, 5000) * np.exp(-q / .26) * np.minimum(q / .012, 1) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(dry[:, c], ir[:, c])[:len(dry)] for c in range(2)], 1)
mix = (dry + wet * .22)[:N]; air = np.stack([bp(rng.standard_normal(N), 200, 3000) for _ in range(2)], 1); mix += air / air.std() * 10 ** (-58 / 20)
mix *= np.clip((L - np.arange(N) / SR) / 1.2, 0, 1)[:, None] ** 1.5; pk = np.abs(mix).max(); mix *= 10 ** (-3.2 / 20) / pk
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes((mix * (2 ** 23 - 1)).astype('<i4').reshape(-1, 1).view('u1').reshape(-1, 4)[:, :3].tobytes()); w.close()
# sync check on the finished file: where does the level actually jump (hits) or peak (air) against the beat it was meant for?
m = mix.mean(1); worst = 0; band = dict(hit=bp(m, 45, 260), touch=bp(m, 1500, 9000))
for t, kind, name in sorted(placed):
    if kind == 'air': a, b = int((t - .7) * SR), int((t + .7) * SR); e = np.convolve(np.abs(m[max(0, a):b]), np.ones(9600) / 9600, 'same'); err = (max(0, a) + e.argmax()) / SR - t
    else:   # look only in the band where this sound lives, and find its steepest rise
        lo, hi = (45, 260) if kind == 'hit' else (1500, 9000); w_ = 480 if kind == 'hit' else 96; z = band[kind]; e = np.sqrt(np.convolve(z ** 2, np.ones(w_) / w_, 'same')); a = int(max(0, t - .15) * SR); b = int((t + .15) * SR); k = 2 * w_
        rise = e[a + k:b + k] - e[a:b]; err = (a + rise.argmax() + k // 2) / SR - t; worst = max(worst, abs(err))
    print(f'{t:6.2f}s {kind:5s} {err * 1000:+6.0f} ms  {name}')
print(f'hits and touches: worst offset {worst * 1000:.0f} ms (one frame = 40 ms)')
