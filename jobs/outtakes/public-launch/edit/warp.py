"""The v9 time map, shared by the sound (edit/sfx/mix.py) and the voiceover (edit/vo/vo_mix.py).
scene.js carries the same numbers (REEL_IN, SEG). Film frame <-> v6 frame, piecewise linear:
the headaches run on film frames 0-74, then the v6 film plays from its frame -10: the reel x1.3, the WHATEVER YOU PLAY,
hold x1.0 (reading time), the solution x1.2, the end card x1.0 (user, 29 Nov: slightly faster, more upbeat).
"""
REEL_IN = 74
SEG = [(-10, 141, 1.3), (141, 186, 1.0), (186, 980, 1.2), (980, 1400, 1.0)]   # (v6 from, v6 to, speed)
PTS = [(float(REEL_IN), -10.0)]
for a, b, sp in SEG:
    PTS.append((PTS[-1][0] + (b - a) / sp, float(b)))


def nf(old):
    """v6 frame -> film frame"""
    for (n0, o0), (n1, o1) in zip(PTS, PTS[1:]):
        if old <= o1:
            return n0 + (old - o0) * (n1 - n0) / (o1 - o0)
    (n0, o0), (n1, o1) = PTS[-2], PTS[-1]
    return n0 + (old - o0) * (n1 - n0) / (o1 - o0)


def ns(old_s):
    """v6 seconds -> film seconds"""
    return nf(old_s * 30) / 30
