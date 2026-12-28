"""python go.py recap|bar|dots: render every frame on the GPU, then make the finished mp4 in out/. Run it again to carry on where it stopped. (QUICK=1: tiny frames, for testing)"""
import os, subprocess as sp, sys, time, glob, re
H = os.path.dirname(os.path.abspath(__file__)); A = H + '/assets'; PY = os.environ.get('OZEN_PY', '/content/v/bin/python'); F = A + '/geist-bold.ttf'; Q = os.environ.get('QUICK')
JOB = dict(recap=(720, 'ozen-recap-2026', 'anim.py', [A + '/recap', F], {}, 'ozen-recap-2026.mp4', 16), bar=(360, 'ozen-loading-bar', 'render.py', [], dict(LOOK='spectra', BG='black', YEAR='1', INK='white'), 'ozen-loading-bar-2027.mp4', 20), dots=(360, 'ozen-typing-dots', 'anim.py', [F], {}, 'ozen-typing-dots.mp4', 16))
name = sys.argv[1]; n, d, script, args, env, mp4, smp = JOB[name]; fr = f'{H}/frames/{name}'; os.makedirs(fr, exist_ok=True); os.makedirs(H + '/out', exist_ok=True); W = int(os.environ.get('WORKERS', 2))
E = dict(os.environ, SHAPES=A + '/shapes.npz', PYTHONWARNINGS='ignore', **env); Q or E.update(GPU='1'); done = lambda: len(glob.glob(fr + '/[0-9][0-9][0-9][0-9].png')); log = [f'{fr}/log{w}.txt' for w in range(W)]
def start(w): return sp.Popen([PY, script, fr, *args, '--samples', '1' if Q else str(smp), '--pct', '10' if Q else '100', '--frames', f'{w}:{n}', '--step', str(W)], cwd=f'{H}/{d}', env=E, stdout=open(log[w], 'a'), stderr=sp.STDOUT)
have = done(); t0 = time.time(); ps = [start(w) for w in range(W)]; tries = 0; print(f'{name}: {have} of {n} frames already done. The first frame takes a few minutes while the GPU warms up.', flush=True); last = -1; t1 = None
while True:
    time.sleep(1 if Q else 10); k = done()
    if k != last:
        if t1 is None and k > have: t1, k1 = time.time(), k
        eta = f', about {(n - k) * (time.time() - t1) / (k - k1) / 60:.0f} min left' if t1 and k > k1 else ''; print(f'\r{name}: {k} of {n} frames{eta}      ', end='', flush=True); last = k
    if k >= n and all(p.poll() is not None for p in ps): break
    dead = [w for w, p in enumerate(ps) if p.poll() not in (None, 0)]
    if dead:
        txt = open(log[dead[0]], errors='replace').read(); print('\n' + txt[-1500:])
        if 'NO GPU' in txt or tries >= 3: [p.kill() for p in ps if p.poll() is None]; sys.exit('\nStopped. Copy the lines above and send them to Claude.')
        tries += 1; print('Restarting that part...'); ps[dead[0]] = start(dead[0])
    elif all(p.poll() is not None for p in ps) and k < n: sys.exit('\nSome frames are missing. Run this cell again.')
print(f'\nAll frames done in {(time.time() - t0) / 60:.0f} min. Adding captions and sound...', flush=True)
out = f'{H}/out/{mp4}'; r = sp.run([PY, 'finish.py', fr, f'{A}/{name}lb', f'{A}/{name}.wav', out], cwd=f'{H}/{d}', env=E); assert r.returncode == 0 and os.path.getsize(out) > 1e5, 'finishing failed'; print('Finished:', out)
