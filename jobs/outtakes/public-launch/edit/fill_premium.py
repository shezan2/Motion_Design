"""Fill the premium checklist of the v9 render (preview/v09/premium.md) after looking at premium_sheet.jpg.
Verdicts in checklist order; a FAIL is named as such with its evidence (the user decides on it).
    python3 edit/fill_premium.py preview/v09/premium.md
"""
import sys

V = [
 "[!] FAIL — deliberate: older headache lines step back by opacity and the ruled-out sport chips and the chip row fade out with no move (a fade with a move read as a jerk in the smoothness check). Every landing is eased: headaches slam in expo-out, UI with the spring, slot lines on one easeInOutCubic roll; idle creeps linear by design",
 "[x] PASS — headache slams 7 f, landings 12-32 f (cards, sheet), slot rolls 12 f (10 f after the map), presses 8 f, pushes 22-28 f; library curves (SETTLE, SET15, MORPH, pchip, easeInOutCubic)",
 "[x] PASS — 4-sub-frame blur from a 120 fps render (about 0.75x travel), sharp on landings; on the single fastest frames of the reel flicks and the pushes the sub-frames show as stacked copies",
 "[x] PASS — headaches on a 14 f beat, cards 4 f, chips 1.6 f, profile body 3 f, free days 2 f, grid tiles by distance",
 "[x] PASS — VO cut: each phrase sits on its beat through the time map ('Whatever you play' on the statement, 'See their price' on S$65, 'Your photos come to you' on the delivered photo); the headaches and the reel carry no voice; SFX cut: hits on each headache, UI beats on the finger's taps",
 "[x] PASS — the headaches drift and zoom while they pile up; reading holds carry a camera creep, breathing slot lines, the request shimmer and the free-day dots; QA's only frozen span is the end card hold",
 "[x] PASS — pushes easeInOutCubic, the camera never overshoots; the tool's camera-overshoot flag (17.8 s) is the booking sheet landing with the UI spring, accepted in the show gate",
 "[x] PASS — no dissolves anywhere; lines roll, pages push, the light comes on under the reel",
 "[x] PASS — the headaches fly up as the light comes on and the first sport rises in, reel push, slot roll, container morph (card -> profile), sheet rise, push up into match day, push left to the delivered photo, zoom-out into the grid, fold into the wordmark",
 "[x] PASS — the push (reel seams, into match day, to the delivered photo) and the slot roll (8x); no white flash (the light comes on over 8 f)",
 "[x] PASS — the headaches on #0f0f11 (luma about 15, above 8), light scenes on #e5e9ec, dark scenes on #0f0f11",
 "[x] PASS — near-black #0f0f11 with a soft glow under the headaches and the green glow rising from below at the end",
 "[x] PASS — n/a for a flat UI film (no 3D or illustrated world)",
 "[!] FAIL — as in v5-v7: measured median largest content block 24 % (target 40 %); the headache lines are about 5.5 % each (a 24 % stack), the reel words 13 %, the end wordmark about 10 %; UI shots 26-66 %",
 "[x] PASS — reel words 13 %, WHATEVER YOU PLAY, 11 % per line; the headaches and slot lines about 5 %: subtitle size or larger; no text below 3 % alone",
 "[x] PASS — 0 % static sample pairs measured; the headaches drift about 18 px/s with a 4.5 % push; later creep about 0.5 %/s; an accent move every 0.5-5 s",
 "[x] PASS — n/a for a flat UI film; depth from shadows, the dimmed profile under the sheet, and the pushes",
 "[x] PASS — the headaches black (0-2.7 s), light (2.7-17.8 s), dimmed grey under the booking sheet (17.8-23.2 s), near-black (23.2-32.6 s); green held back during the headaches",
 "[x] PASS — #e5e9ec / #0f0f11 with radial glows and 5-7 % grain",
 "[x] PASS — the brand green arrives with the answer (PLAY, in WHATEVER YOU PLAY,, the keyword highlights, the Football chip, the free days, Pay, the CTA); the headaches have none: problem black and white, solution green tells the arc",
 "[x] PASS — soft drop shadows from above on every card, chip and sheet",
 "[!] FAIL — as in v5-v7: OT Wordmark for headaches, statements and slot lines plus the site's own UI fonts (OT Display, OT Body, OT Label) in the rebuilt UI; all loaded from files",
 "[x] PASS — no burnt-in captions (the VO cut's captions are a separate .srt); headaches white on black, UI text ink on white",
 "[x] PASS — one beat per frame: the headaches, the sport reel, the statement, search + chips, cards, profile, calendar, booking, match day, photo, grid, wordmark; each slot line names what its frame shows",
 "[x] PASS — frame 0 already shows the problem: NO PHOTOGRAPHER? is slamming in",
 "[x] PASS — CTA (Find a Photographer pill) on screen 2.3 s; end hold 1.07 s (VO cut: 3.9 s while the voice says the CTA)",
 "[x] PASS — house choice: onsets on the event frame, whoosh peaks on the fastest frame (sync check 35 PASS, median +0.17 f; direct check on the bed-free stem: all 64 cues within 2.2 f, median 0.42 f)",
 "[x] PASS — 2.0 cues per second (upbeat: a hit on every headache)",
 "[x] PASS — one beat drop on the OUTTAKES lock, then silence",
 "[x] PASS — the carrier runs through: the headache stack -> the sport reel -> the search bar -> chips -> AJ shotzs' card -> profile -> booking sheet -> the delivered photo; the slot names each step",
 "[x] PASS — real photographers, real photos, the site's copy; the headaches are the user's own; example date, free days and chip list disclosed",
]
path = sys.argv[1]
lines = open(path).read().splitlines()
k = 0
for i, l in enumerate(lines):
    if l.startswith("- [ ] "):
        mark, verdict = V[k].split(" ", 1)
        lines[i] = f"- {mark} {verdict}  ← {l[6:]}"
        k += 1
assert k == len(V), (k, len(V))
open(path, "w").write("\n".join(lines) + "\n")
print("filled", k, "lines;", sum(v.startswith("[!]") for v in V), "FAIL named")
