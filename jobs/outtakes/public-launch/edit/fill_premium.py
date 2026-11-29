"""Fill the premium checklist of the v8 render (preview/v08/premium.md) after looking at premium_sheet.jpg.
Verdicts in checklist order; a FAIL is named as such with its evidence (the user decides on it).
    python3 edit/fill_premium.py preview/v08/premium.md
"""
import sys

V = [
 "[!] FAIL — deliberate: three small exits/entrances are plain fades (the ruled-out sport chips, the chip row as the results come up, the chat's typing dots); a fade with a move read as a jerk in the smoothness check. Every landing is eased: chat messages and DM threads with the UI spring, statements scale in, slot lines on one easeInOutCubic roll; idle creeps linear by design",
 "[x] PASS — landings 12-32 f (messages, cards, sheet), slot rolls 12 f, presses 8 f, pushes 22-28 f; library curves (SETTLE, SET15, MORPH, easeInOutCubic)",
 "[x] PASS — 4-sub-frame blur from a 120 fps render (about 0.75x travel), sharp on landings; on the fastest frames of the pushes (to the DMs, into match day) the sub-frames show as stacked copies",
 "[x] PASS — chat messages 12 f, DM threads 10 f, cards 4 f, chips 1.6 f, profile body 3 f, free days 2 f, grid tiles by distance",
 "[x] PASS — VO cut: 'Whatever you play, find a photographer for it' on the turn, 'See their price' on S$65, 'Pick your date' on the calendar, 'Your photos come to you' on the delivered photo; act 1 carries no voice; SFX cut: UI beats land on the finger's taps and the chat's messages",
 "[x] PASS — act 1 floats up slowly (about 10 px/s) with a 4 % creep, the statements keep growing while they hold, reading holds later carry a camera creep, breathing slot lines, the request shimmer and the free-day dots; QA's only frozen span is the 0.5 s calendar hold",
 "[x] PASS — pushes easeInOutCubic, the camera never overshoots; the tool's camera-overshoot flags (21.3 s, 32.6-32.7 s) are the booking sheet and the grid tiles landing with the UI spring, accepted in the show gate",
 "[x] PASS — no dissolves anywhere; lines roll, pages push",
 "[x] PASS — push from the team chat to the DMs, the chat dims under the statement, the chat flies up as the answer rises, slot roll, container morph (card -> profile), sheet rise, push up into match day, push left to the delivered photo, zoom-out into the grid, fold into the wordmark",
 "[x] PASS — the push (team chat -> DMs, into match day, to the delivered photo) and the slot roll (8x); no white flash",
 "[x] PASS — light scenes on #e5e9ec; dark scenes on #0f0f11 (luma about 15, above 8); the problem statement over a dimmed chat",
 "[x] PASS — near-black #0f0f11 with the green glow rising from below",
 "[x] PASS — n/a for a flat UI film (no 3D or illustrated world)",
 "[!] FAIL — measured median largest content block 24 % (target 40 %): the chat panels (62 %), cards, profile and sheet are large, but the end wordmark is about 10 % and the slot lines about 5 %",
 "[x] PASS — the two statements about 6 % of the frame per line (12 % as a block, at the safe width), the slot lines about 5 %: subtitle size or larger; no text below 3 % alone",
 "[x] PASS — 1 % static sample pairs measured; act 1 floats about 10 px/s with a 4 % creep, later creep about 0.5 %/s; an accent move every 2-5 s",
 "[x] PASS — n/a for a flat UI film; depth from shadows, the dimmed chat under the statement, the dimmed profile under the sheet, and the pushes",
 "[x] PASS — act 1 light grey, darkened under the problem statement (5.3-7 s); the turn and act 2 light with the green glow (7-20.9 s); dimmed grey under the booking sheet (20.9-27.8 s); near-black (27.8-38.5 s); one accent (green), held back in act 1 by design",
 "[x] PASS — #e5e9ec / #0f0f11 with radial glows and 5-7 % grain",
 "[x] PASS — the brand green arrives only with the solution (the turn's EXACTLY, keyword highlights, the Football chip, the free days, Pay, the CTA); act 1 has none: problem grey, solution green tells the arc",
 "[x] PASS — soft drop shadows from above on every chat panel, card, chip and sheet",
 "[!] FAIL — as in v5-v7: OT Wordmark for statements and slot lines plus the site's own UI fonts (OT Display, OT Body, OT Label) in the rebuilt UI and chats; all loaded from files",
 "[x] PASS — no burnt-in captions (the VO cut's captions are a separate .srt); chat text is ink on white/grey, statements white on dark or ink on light",
 "[x] PASS — one beat per frame: team chat, DMs, the problem, the answer, search + chips, cards, profile, calendar, booking, match day, photo, grid, wordmark; each slot line names what its frame shows",
 "[x] PASS — frame 0 already shows the problem: the team chat asking 'anyone know a sports photographer for sat??', springing up into place",
 "[x] PASS — CTA (Find a Photographer pill) on screen 2.3 s; end hold 1.07 s (VO cut: 4.0 s while the voice says the CTA)",
 "[x] PASS — house choice: onsets on the event frame, whoosh peaks on the fastest frame (sync check 38 PASS, median +0.14 f; direct check on the bed-free stem: all 62 cues within 2.2 f, median 0.27 f)",
 "[x] PASS — 1.7 cues per second",
 "[x] PASS — one beat drop on the OUTTAKES lock, then silence",
 "[x] PASS — the carrier runs through: act 1 the chat panel (team chat -> DMs -> up and away under the two statements), act 2 search bar -> chips -> AJ shotzs' card -> profile -> booking sheet -> the delivered photo; the slot names each step",
 "[x] PASS — real photographers, real photos, the site's copy; the chat lines are illustrative (generic names); example date, free days and chip list disclosed",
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
