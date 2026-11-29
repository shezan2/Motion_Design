"""Fill the premium checklist of the v7 render (preview/v07/premium.md) after looking at premium_sheet.jpg.
Verdicts in checklist order; a FAIL is named as such with its evidence (the user decides on it).
    python3 edit/fill_premium.py preview/v07/premium.md
"""
import sys

V = [
 "[!] FAIL — deliberate: two exits are plain fades (the ruled-out sport chips and the chip row as the results come up; a fade with a move read as a jerk in the smoothness check). Every landing is eased: UI spring with start velocity (1.5 %), slot lines on one easeInOutCubic roll; idle creeps linear by design",
 "[x] PASS — landings 26-32 f (cards, sheet), slot rolls 12 f, presses 8 f, pushes 26-28 f; library curves (SETTLE, SET15, MORPH, pchip, easeInOutCubic)",
 "[x] PASS — 4-sub-frame blur from a 120 fps render (about 0.75x travel), sharp on landings; on the single fastest frame of the push into match day the sub-frames show as stacked copies",
 "[x] PASS — cards 4 f, chips 1.6 f, profile body 3 f, free days 2 f, grid tiles by distance",
 "[x] PASS — VO cut: each phrase sits on its picture beat (See their price on S$65, Pick your date on the calendar, Your photos come to you on the delivered photo); SFX cut: UI beats land on the finger's taps",
 "[x] PASS — reading holds carry a camera creep (about 0.5 %/s), breathing slot lines, photo drift, the request shimmer and the free-day dots; QA frozen spans only on the calendar hold (0.5 s while the finger travels) and the end card",
 "[x] PASS — pushes easeInOutCubic, the camera never overshoots; the tool's camera-overshoot flags (18.2 s, 29.4-29.6 s) are the booking sheet and the grid tiles landing with the UI spring, accepted in the show gate",
 "[x] PASS — no dissolves anywhere; lines roll, pages push",
 "[x] PASS — reel push, slot roll, container morph (card -> profile), sheet rise, push up into match day, push left to the delivered photo, zoom-out into the grid, fold into the wordmark",
 "[x] PASS — the push (reel seams, push into match day, push left) and the slot roll (8x); no white flash",
 "[x] PASS — light scenes on #e5e9ec; dark scenes on #0f0f11 (luma about 15, above 8)",
 "[x] PASS — near-black #0f0f11 with the green glow rising from below",
 "[x] PASS — n/a for a flat UI film (no 3D or illustrated world)",
 "[!] FAIL — as in v5: the reel words are about 13 % tall (they fill the width), the slot lines about 5 %, the end wordmark about 10 %; UI shots are 26-66 % (cards, profile, sheet, delivered photo as the close-up); measured median largest block 24 %",
 "[x] PASS — reel words 13 %, WHATEVER YOU PLAY, 11 % per line; the selling-point lines about 5 % (subtitle size) over UI that is the subject",
 "[x] PASS — 1 % static sample pairs measured; creep about 0.5 %/s; an accent move every 2-5 s",
 "[x] PASS — n/a for a flat UI film; depth from shadows, the dimmed profile under the sheet and the pushes",
 "[x] PASS — light grey 0-17.8 s, dimmed grey under the booking sheet 17.8-24.7 s, near-black 24.7-35.4 s; one accent (green) throughout",
 "[x] PASS — #e5e9ec / #0f0f11 with radial glows and 5-7 % grain",
 "[x] PASS — the brand green on the keyword highlights, the Football chip, the free days, Pay and the CTA",
 "[x] PASS — soft drop shadows from above on every card, chip and sheet",
 "[!] FAIL — as in v5: OT Wordmark for statements and the slot lines plus the site's own UI fonts (OT Display, OT Body, OT Label) inside the rebuilt UI; all loaded from files",
 "[x] PASS — no burnt-in captions (the VO cut's captions are a separate .srt); slot lines are ink on green or white/green on dark",
 "[x] PASS — one beat per frame: word, search + chips, cards, profile, calendar, booking, match day, photo, grid, wordmark; each slot line names what its frame shows",
 "[x] PASS — FOOTBALL, filled with a real match photo, is already moving on frame 0",
 "[x] PASS — CTA (Find a Photographer pill) on screen 2.3 s; end hold 1.07 s (VO cut: 3.7 s while the voice says the CTA)",
 "[x] PASS — house choice: onsets on the event frame, whoosh peaks on the fastest frame (sync check 34 PASS, median +0.23 f; whoosh peaks measured directly: 15 of 21 within 0.2 f, all within 2.2 f)",
 "[x] PASS — 1.7 cues per second",
 "[x] PASS — one beat drop on the OUTTAKES lock, then silence",
 "[x] PASS — the carrier runs through: search bar -> chips -> AJ shotzs' card -> profile -> booking sheet -> the delivered photo; the slot names each step",
 "[x] PASS — real photographers, real photos, the site's copy; example date, free days and chip list disclosed",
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
