"""Voice and sound effects, all generated in ElevenLabs. No music. Places every cue from tools/film.py. python mix.py <out dir>"""
import sys, os, json, subprocess, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import film as K; from scipy.signal import butter, sosfilt
from scipy.ndimage import gaussian_filter1d
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); SR = 48000; A = os.path.join(H, '..', 'audio')
c = lambda f, ev, db, **k: dict(file=f + '.mp3', event=ev, db=db, **k)
SG = 4.5          # effects against voice, dB
CUES = [dict(type='bed', file='air.mp3', at=0, to=K.END, db=-33, fade_in=.4, fade_out=1.6, env=[[0, 0], [24.9, 0], [25.6, 5], [28, 5], [29, 0]]),
  c('cards', 'wall', -13, align='start', dur=2.2), c('whoosh', 'push', -13, offset=.65, lp=4000), c('shimmer', 'glint', -19, align='start', offset=.05), c('riser', 'flood', -21, align='end'), c('blade', 'spin', -20, offset=.35), c('blade', 'flood', -16, offset=.12, pitch=1.12), c('boom', 'flood', -12, offset=.10),
  c('silk', 'ribbon', -14, align='start'), c('silk', 'pour', -17, align='start', offset=-.5, pitch=.88, dur=2.0), c('whoosh', 'pour', -18, offset=.45, pitch=.85), c('blade', 'phone', -19, offset=.05, pitch=.95),
  *[c('pop', f'lift{i}', -9, offset=.08, pitch=p, pan=q) for i, p, q in ((1, 1., 0), (2, 1.08, -.25), (3, .94, .25), (4, 1.14, 0))], c('click', 'tap', -9, offset=.12, pitch=.9), c('snap', 'shut', -7, offset=.30), c('whoosh', 'turn', -18, offset=.15, pitch=1.2),
  c('thud', 'press1', -9, offset=.04, pan=-.3), c('thud', 'press2', -10, offset=.04, pitch=.92, pan=.3), c('whoosh', 'passby', -11, offset=.45), c('boom', 'passby', -15, offset=.48, pitch=.9),
  *[c('screen', 'screens', -12, offset=.12 + .12 * i, pitch=p, pan=q) for i, (p, q) in enumerate(((1, 0), (1.1, -.4), (.93, .4)))], c('whoosh', 'full', -12, offset=-.12, pitch=.8), c('blade', 'full', -20, offset=-.3, pitch=.9), c('boom', 'full', -17, offset=.02),
  c('riser', 'lock', -19, align='end'), c('whoosh', 'sweep', -15, offset=.45), c('rings', 'lock', -8), c('hit', 'lock', -9, offset=.03), c('click', 'dash1', -8, pan=-.15), c('click', 'dash2', -8, pitch=.92, pan=.15),
  c('whoosh', 'settle', -18, offset=.22, pitch=1.25), c('blade', 'zen', -18, offset=.18, pitch=.8), c('boom', 'flow', -15, offset=.05), c('shimmer', 'band', -26, align='start', offset=.2)]
json.dump(CUES, open(f'{OUT}/cues.json', 'w'), indent=1); json.dump([dict(name=k, t=v) for k, v in K.EV.items()] + [dict(name='end', t=K.END)], open(f'{OUT}/events.json', 'w'))
subprocess.run([sys.executable, f'{H}/cue_mixer.py', f'{OUT}/cues.json', f'{OUT}/sfx.wav', '--lib', f'{A}/sfx', '--events', f'{OUT}/events.json', '--len', str(K.END)], check=True)
def load(p, ch): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(float)
v = load(f'{A}/voice/take_a.mp3', 1)[:, 0]; v = sosfilt(butter(2, 85 / (SR / 2), 'high', output='sos'), v); n = int(K.END * SR); V = np.zeros(n); act = lambda x: 20 * np.log10(np.sqrt(np.mean(np.sort(x ** 2)[len(x) // 2:])) + 1e-9); segs = [(v[int(a * SR):int(b * SR)].copy(), t) for a, b, t in K.VOICE]; L = [act(x) for x, _ in segs]; ref = np.median(L)
for (x, t), l in zip(segs, L):
    f = int(.03 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); x *= 10 ** ((ref - l) * .8 / 20); i = int(t * SR); m = min(len(x), n - i); V[i:i + m] += x[:m]; print(f'voice {t:5.2f}s  {l:6.1f} dB, evened by {(ref - l) * .8:+.1f} dB')
s = load(f'{OUT}/sfx.wav', 2)[:n]; e = gaussian_filter1d(np.sqrt(np.convolve(V ** 2, np.ones(2400) / 2400, 'same'))[::48], 60); k = np.interp(np.arange(n), np.arange(len(e)) * 48, np.clip(e / (10 ** (-34 / 20)), 0, 1)); s *= 10 ** (-6.5 * k / 20)[:, None]
V *= 10 ** ((-18 - act(V[V != 0])) / 20); mix = np.stack([V, V], 1) + s * 10 ** (SG / 20)
def wav(p, x, af): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-ar', str(SR), '-c:a', 'pcm_s24le', p], input=x.astype(np.float32).tobytes(), check=True)
def lufs(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[1]; g = lambda k: float(o.split(k)[1].split()[0]); return g('I:'), g('Peak:'), g('LRA:')
wav(f'{OUT}/pre.wav', mix, 'anull'); i0 = lufs(f'{OUT}/pre.wav')[0]; g = -15 - i0
for _ in range(3): wav(f'{OUT}/mix.wav', mix * 10 ** (g / 20), 'aresample=192000,alimiter=limit=0.76:attack=4:release=90:level=disabled,aresample=48000'); g += (-15 - lufs(f'{OUT}/mix.wav')[0]) * .9
st = np.stack([V, V], 1); wav(f'{OUT}/voice.wav', st * 10 ** (g / 20), 'anull'); wav(f'{OUT}/sfx_ducked.wav', s * 10 ** ((g + SG) / 20), 'anull')
for p in ('mix', 'voice', 'sfx_ducked'): print(p, 'LUFS %.1f  true peak %.1f dB  range %.1f' % lufs(f'{OUT}/{p}.wav'))
