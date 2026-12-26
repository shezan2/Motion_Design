"""python render.py OUTDIR [--frames 0:360] [--list 0,90] [--pct 100] [--samples 20] [--step 1] [--fine 1]   (SHAPES=shapes.npz)  One PNG per frame; finished frames are kept."""
import argparse, os, time, bar as B, scene as S
ap = argparse.ArgumentParser(); A = ap.add_argument; A('out'); A('--frames', default='0:360'); A('--list'); A('--pct', type=int, default=100); A('--samples', type=int, default=20); A('--step', type=int, default=1); A('--fine', type=float, default=1.); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
for f in ([int(x) for x in a.list.split(',')] if a.list else range(*map(int, a.frames.split(':')), a.step)):
    p = f'{a.out}/{f:04d}.png'
    if os.path.exists(p): continue
    t = time.time(); e = B.build(f, a.fine); u = time.time(); S.shoot(p, e, a.samples, a.pct, B.box(f)); print('FRAME', f, 'pct %.1f x %.0f' % (B.PCT[f], B.FX[f]), 'build %.1f render %.1f' % (u - t, time.time() - u), flush=True)
