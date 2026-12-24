"""The whole film's timing in one place. Picture (blender/animate.py), backdrops and type (tools/comp.py) and sound (tools/mix.py) all read this file."""
import math, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tracks import mono, sm
FPS, END = 24, 35.0; N = int(END * FPS); PI = math.pi; TAU = 2 * PI; WX, WY = 9.2308, 5.1923     # visible size of the stage at z = 0
def out(a, b, k=3): return lambda t: 0. if t <= a else 1. if t >= b else 1 - (1 - (t - a) / (b - a)) ** k   # fast then slow
def ins(a, b, k=2.5): return lambda t: 0. if t <= a else 1. if t >= b else ((t - a) / (b - a)) ** k          # slow then fast
def smo(a, b): return lambda t: sm((t - a) / (b - a))
mix = lambda a, b, k: a + (b - a) * k
# ---- beats
EV = dict(wall=0.0, push=2.55, black=3.35, glint=3.75, spin=5.6, flood=6.45, ribbon=7.0, pour=10.9, phone=11.45, lift1=12.55, lift2=13.05, lift3=13.55, lift4=14.05, tap=14.75, shut=15.75, turn=16.3, press1=17.55, press2=17.85,
          passby=20.0, iris=20.15, screens=20.6, grow=24.25, full=25.05, sweep=28.45, lock=29.5, dash1=29.9, dash2=30.2, settle=30.75, zen=31.0, flow=31.62, tag=32.4, url=33.0, band=33.0)
# ---- voice: (start in the take, end in the take, start in the film)
VOICE = [(.05, 2.75, .15), (3.40, 5.0, 3.75), (5.74, 8.45, 7.5), (8.80, 11.55, 11.95), (12.07, 14.6, 16.85), (15.03, 17.1, 20.95), (17.74, 19.85, 25.45), (20.60, 21.70, 31.10), (21.92, 23.76, 32.30)]
# ---- on-screen lines: id, start, exit (None = holds to the end)
TEXT = [('move', 3.80, 6.10), ('mg', 7.45, 10.70), ('pv', 11.95, 15.75), ('lt', 16.95, 19.85), ('ads', 20.95, 24.10), ('q', 25.45, 28.25), ('flow', 31.62, None), ('tag', 32.40, None), ('url', 33.05, None)]
# ---- the star
STAR0 = 1.55; star_x = mono([(0, 0), (6.7, 0), (8.2, 1.15), (10.6, .95), (11.45, 0), (35, 0)])
def star_y(t):
    a = mono([(0, .62), (6.3, .62), (7.1, .10), (7.9, -.55), (10.9, -.55), (11.45, -.42), (16.3, -.42), (17.2, -.58), (20.55, -.58), (20.6, -.30), (24.25, -.30), (25.05, .86), (28.45, .88), (35, .88)])(t)
    return a + .62 * math.sin(TAU * (t - 7.9) / 2.3) * smo(7.5, 8.4)(t) * (1 - smo(10.5, 11.4)(t))
def star_z(t): return 21 * ins(EV['passby'], 20.55, 2.6)(t) if t < 20.58 else mono([(20.58, .62), (24.25, .62), (25.05, .3), (35, .3)])(t)
def star_s(t):
    if t < 11.45: return mono([(0, STAR0), (5.6, STAR0), (6.6, 1.62), (8.0, .95), (10.9, .92), (11.45, .80)])(t)
    if t < 16.3: return 0.
    if t < 20.58: return mono([(16.3, .72), (17.1, .88), (20.58, .88)])(t)
    return mono([(20.58, 0), (20.75, .0), (21.35, .49), (24.25, .49), (25.05, .78), (35, .78)])(t)
star_ry = mono([(0, 0), (3.9, 0), (5.2, .42), (6.1, 1.35), (7.0, 4.2), (8.0, 5.85), (9.0, 6.4), (10.6, 6.95), (11.45, 2.5 * PI), (16.3, 3.5 * PI), (17.2, 4 * PI - .55), (19.9, 4 * PI + .4), (20.55, 5 * PI), (20.8, 5.5 * PI), (21.5, 6 * PI - .75), (24.2, 6 * PI + .45), (25.15, 8 * PI - .9), (28.4, 8 * PI - .25), (29.4, 8 * PI), (35, 8 * PI)])
def star_rx(t): return .14 * smo(3.9, 5.2)(t) * (1 - smo(28.4, 29.4)(t))
def star_rz(t): v = (star_y(t + .03) - star_y(t - .03)) / .06; return -.05 * smo(3.9, 5)(t) * (1 - smo(28.4, 29.4)(t)) + .30 * math.atan(v) * smo(7.4, 8.2)(t) * (1 - smo(10.4, 11.2)(t))
# ---- ribbon, phone, letters, screens, mark
RV = 2.75
wall_k = mono([(0, 1.42), (1.6, 1.46), (2.45, 1.62), (3.05, 2.9), (3.9, STAR0 / .38)]); wall_a = lambda t: 1 - smo(2.3, 3.85)(t); wall_scroll = lambda t: -7.2 * (1 - out(-.45, 1.45, 3.2)(t)) - .16 * (1 - sm(t / 3.4)); wall_dark = mono([(0, 0), (2.6, 0), (3.35, 1), (35, 1)])
phone_ry = mono([(11.45, -PI / 2), (12.4, -.62), (15.6, -.22), (16.3, PI / 2)]); phone_s = mono([(11.45, .34), (12.3, .68), (15.7, .70), (16.3, .40)]); lift = [lambda t, a=EV[f'lift{i}'], i=i: out(a, a + .75, 3.4)(t) * (1 - sm((t - EV['shut'] - .05 * (4 - i)) / .32)) for i in (1, 2, 3, 4)]
bars = lambda t, i: .12 + .88 * out(12.75 + .06 * i, 13.6 + .06 * i, 3.5)(t); knob = out(EV['tap'], EV['tap'] + .35, 3)
let_x = mono([(16.3, 0), (17.15, 1), (20.0, 1.0), (20.55, 1.12)]); let_s = mono([(16.3, .72), (17.15, 1), (35, 1)]); let_ry = [mono([(16.3, -PI / 2), (17.15, -.02), (17.6, .02), (18.4, .36), (19.9, .46), (20.5, PI / 2)]), mono([(16.3, -PI / 2), (17.15, -.62), (17.9, -.52), (18.6, -.40), (19.9, -.30), (20.5, PI / 2)])]; let_d = [lambda t, a=EV[f'press{i}']: .02 + .98 * out(a - .06, a + .42, 3.2)(t) for i in (1, 2)]
scr_ry = [mono([(20.45 + d, -PI / 2), (21.3 + d, r - .10), (24.2, r + .02), (25.1, r + .02)]) for d, r in ((.06, .24), (0, 0.04), (.12, -.24))]; grow = ins(EV['grow'], EV['full'], 2.2); win = smo(24.45, 24.98)
MK = 1.02; mark_s = mono([(28.45, MK), (30.55, MK), (31.25, .436 * .7815), (35, .436 * .7815)]); mark_x = mono([(30.55, 0), (31.25, -1.256 - .436 * 3.6555), (35, -1.256 - .436 * 3.6555)]); mark_y = mono([(28.45, -.06), (30.55, -.06), (31.25, .54), (35, .54)]); mark_ry = mono([(28.45, -.30), (30.6, -.10), (31.6, 0), (35, 0)])
arc = [out(28.45, 29.52, 2.6), out(28.53, 29.56, 2.6)]; dash = [ins(EV['dash1'] - .30, EV['dash1'], 1.6), ins(EV['dash2'] - .30, EV['dash2'], 1.6)]; zen = out(30.95, 31.95, 3.4)
# ---- light and lens
key_p = mono([(0, 2100), (2.6, 2100), (3.5, 420), (6.6, 520), (7.4, 1000), (10.9, 900), (11.8, 420), (15.9, 420), (16.8, 850), (20.0, 850), (20.6, 300), (24.3, 300), (25.2, 480), (35, 480)])
env_s = mono([(0, .17), (2.8, .17), (3.8, .95), (6.6, 1.0), (7.4, .8), (10.9, .8), (11.8, .42), (15.9, .42), (16.8, .75), (20.0, .75), (20.6, .8), (24.3, .85), (25.2, 1.0), (35, 1.0)])
env_rx = mono([(0, PI / 2), (3.0, PI / 2), (3.9, .0), (6.2, .0), (7.2, 1.45), (35, 1.2)]); env_rz = lambda t: .9 * smo(EV['band'], 34.3)(t); fstop = lambda t: math.exp(mono([(0, math.log(.6)), (2.6, math.log(.6)), (3.4, 3.5), (6.8, 3.5), (7.5, math.log(1.1)), (10.6, math.log(1.1)), (11.4, 4), (35, 4)])(t))
# ---- backdrop: heat gradient parameters over time, as (base, slope, amp, phase, freq, spread)
_h = [mono([(t, v[i]) for t, v in [(10.9, (1.75, -.40, .10, -.10, 1, .62)), (11.9, (.42, -.40, .06, .06, 1, .62)), (15.9, (.40, -.40, .06, .16, 1, .62)), (16.9, (1.8, -.40, .10, .30, 1, .62)), (24.0, (.18, -.22, .06, .10, 1, .9)), (25.05, (.18, -.22, .06, .12, 1, .9)), (28.4, (.20, -.24, .06, .30, 1, .86)), (29.6, (.42, -.42, .05, .40, 1, .62)), (30.6, (.42, -.42, .05, .46, 1, .62)), (31.6, (.20, .22, .09, .80, 1, .62)), (35, (.20, .22, .09, .98, 1, .62))]]) for i in range(6)]
heat_at = lambda t: [f(t) for f in _h]
SCR = {'ad169': (.44, -.34, .07, 1., .62), 'ad916': (.40, -.10, .08, 1., .50), 'ad11': (.42, .16, .07, 1., .62)}     # base, slope, amp, freq, spread on each ad screen
def scr_z(t): g = grow(t); return .40 * (1 - g) - 1.1 * g + .04 * (1 + 5.6 * g)      # front of the middle screen: it backs away as it grows
def clear(have, need, w=.02): return need + w * math.log1p(math.exp((have - need) / w)) if (have - need) / w < 30 else have
def star_front(t): return clear(star_z(t), scr_z(t) + 1.12 * star_s(t) * abs(math.sin(star_ry(t))) + .06) if 20.58 <= t < 25.1 else star_z(t)      # a turning star never sinks into the screen behind it
def side_front(t): return clear(.42, .05 + .57 * abs(math.sin(star_ry(t))) + .06)
def scr_phase(t): return .05 + .16 * (t - 20.5)
