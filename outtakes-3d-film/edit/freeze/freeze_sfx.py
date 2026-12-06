"""Sound for "Freeze." (15 s): sound effects only, built with the voices of ../sound/sfx_build.py.

Live game ambience until the shutter fires; then time stops: the crowd drops to a muffled hush under a thin frozen shimmer,
a slow pulse keeps time, and each new photo arrives on a whoosh and freezes on a shutter. On the last click the crowd comes
back. Reads timeline.json; writes sound/sfx_mix.wav (48 kHz, 24-bit, exactly 15.000 s, -14 LUFS) + stems.

  python3 freeze_sfx.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sound"))
import sfx_build as S  # noqa: E402

TL = json.loads((HERE / "timeline.json").read_text())
OUT = HERE / "sound"
OUT.mkdir(exist_ok=True)
# point the shared voices and the mixer at this film
S.TL = TL
S.HERE = OUT
S.NS = TL["frames"] * S.SR // S.FPS
S.N = S.NS + S.PAD
S.STEMS = {k: np.zeros((2, S.N)) for k in S.STEMS}
S.PLACED.clear()
place, FR, N = S.place, S.FR, S.N


def build():
    c1, c2, c3, c4 = TL["clicks"]
    # --- the live moment before each freeze: a ball strike leading into the click
    place("drums", S.kick(punch=0.7, length=0.35), 7, 0.5, 0.1, kind="ball")
    # --- clicks: the shutter, an impact under it, the type slams
    for f, big, lvl in [(c1, 1.2, 1.0), (c2, 1.0, 0.7), (c3, 1.0, 0.7), (c4, 1.25, 1.05)]:
        place("shutters", S.shutter(big), f, 0.62, 0.0, kind="click")
        place("hits", S.big_hit(lvl, 1.1 if lvl > 0.9 else 0.7), f, 0.8, 0.0, kind="hit")
    place("hits", S.boom(2.0), c1, 0.55, 0.0, kind="boom")
    place("hits", S.boom(2.4), c4, 0.6, 0.0, kind="boom")
    place("hits", S.word_hit(1.0), TL["words"]["freeze"][0] + 1, 0.42, 0.0, kind="word")
    place("hits", S.word_hit(0.95), TL["words"]["game"], 0.5, 0.0, kind="word")
    place("hits", S.word_hit(0.9), TL["words"]["once"], 0.5, 0.0, kind="word")
    place("hits", S.soft_tick(2300), TL["cta"]["in"], 0.5, -0.1, kind="cta")
    # --- frozen time: a slow pulse on the half-bars, a tick of the clock on the off-beats
    for f in [45, 75, 105, 195, 225, 255, 330, 360]:
        place("drums", S.kick(punch=0.5, length=0.6), f, 0.5, 0.0, kind="pulse")
    for f in list(range(60, 132, 30)) + list(range(180, 268, 30)) + list(range(315, 378, 30)):
        place("hits", S.soft_tick(1900, 0.7), f, 0.18, 0.25, kind="tick")
    for a, b in [(c1, 132), (c2, 268), (c3, 378)]:
        place("hits", S.shimmer((b - a) / S.FPS), a + 2, 0.16, 0.0, lead=0.0, kind="frozen air")
    # --- the whips between photos: one rush out, one rush in, meeting on the cut
    for (a, b), out_ in zip(TL["whips"], (True, False, True, False)):
        d = (b - a) / S.FPS
        if out_:
            place("whooshes", S.whoosh(d, 300, 6500, 0.92), b, 0.5, 0.0, pre=d * 0.92, kind="whip out")
        else:
            place("whooshes", S.whoosh(d, 500, 4200, 0.12), a, 0.4, 0.0, pre=d * 0.12, kind="whip in")
    # --- the thaw: the layers glide home on a riser that lands on the last click
    place("whooshes", S.riser((c4 - 378) / S.FPS), 378, 0.3, 0.0, lead=0.0, kind="thaw")
    # --- ambience: live, then muffled while frozen, back for the end
    n = N
    bed = S.stadium_bed(n)
    roar = S.crowd_roar(n)
    live = S.env_from([(0, 1.0), (c1, 1.0), (c1 + 2, 0.0), (378, 0.0), (c4, 0.6), (c4 + 2, 1.0), (460, 1.0)], n)
    muf_bed = S.lp(bed, 320, 2)
    muf_roar = S.lp(roar, 450, 2)
    bed_mix = bed * live + muf_bed * (1 - live) * 0.9
    roar_env = S.env_from([(0, 0.55), (c1, 0.6), (c1 + 2, 0.18), (378, 0.18), (c4, 0.4), (c4 + 4, 0.95), (430, 0.6),
                           (449, 0.25), (460, 0.0)], n)
    S.STEMS["crowd"] += (roar * live + muf_roar * (1 - live)) * roar_env
    # quiet tail so the loop back to the first frame doesn't jump
    tail = S.env_from([(0, 1.0), (436, 1.0), (450, 0.45), (460, 0.0)], n)
    for k in S.STEMS:
        S.STEMS[k] *= tail
    return bed_mix * tail


if __name__ == "__main__":
    S.build = build
    S.main()
