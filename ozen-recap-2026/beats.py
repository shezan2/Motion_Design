"""When everything happens, in seconds. Picture, captions and sound all read this."""
import math
FPS, END, TOTAL = 30, 24., 720
CUT = [0., 2.4, 5.8, 9.0, 11.8, 14.2, 17.8, 20.6]
cl = lambda x: min(1., max(0., x)); ss = lambda x: cl(x) ** 2 * (3 - 2 * cl(x)); out = lambda x: 1 - (1 - cl(x)) ** 3
def sp(u, w, d): return 0. if u <= 0 else 1 - math.exp(-d * u) * (math.cos(w * u) + d / w * math.sin(w * u))
shot = lambda f: sum(f >= round(c * FPS) for c in CUT)
SPIN, GO = [.10, .52, .92, 1.30], 1.93                                    # each object turns in time with its sound; then we fly through the lifebuoy
SPLASH, RISE, NUDGE = 2.63, 3.10, 4.55
TURN, DOOR = 6.22, 6.34; SCR = lambda t: ss((t - 7.72) / .5)
KICK, FLIP = 9.30, 10.62
SNAP, MORE = [11.83, 12.23, 12.63], [13.07, 13.17, 13.27, 13.37, 13.47]
WAKE, OPEN, FILM = 14.42, 14.95, 93
HIT = 18.4
PRINT = [20.85 + .125 * i for i in range(11)]; ICON, RIP, RUSH = 22.42, 23.22, 23.42
