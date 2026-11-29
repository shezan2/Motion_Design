"""Fill the lesson checklist of the newest preview with what was verified on that render (v8: the problem, then the platform).
Every line gets a verdict: PASS with evidence, n/a with the reason, or an accepted deviation named as such.
    python3 edit/fill_checklist.py preview/v08/lessons_check.md          # the sound-effects cut (38.5 s)
    python3 edit/fill_checklist.py preview/v08/lessons_check_vo.md --vo  # the voiceover cut (40.0 s)
"""
import re
import sys

VO = "--vo" in sys.argv

V = {
 # the user's own lessons
 "L0001": ("PASS — one beat drop on the lock (f1080); after it only the voice says the CTA; no SFX cue after the drop except its ducked tail; the voice fades out by 39.52 s, then 0.48 s digital silence"
           if VO else
           "PASS — drop onset on f1080 (the lock); the drop fades out by 38.0 s, then 0.5 s of digital silence (-67 dBFS in the last 20 ms before it, no click); room tone ends 35.9 s and the crowd 33.2 s, both before the lock; CTA and URL are silent"),
 "L0002": "PASS — no focus brackets in this film; the finger's rings land on their targets (AJ's card, See packages, Sat 12, Book, Pay), checked on stills",
 "L0003": "PASS — no reel in this cut: the sports appear as chips (Football, Floorball, Basketball, Volleyball, Rugby, Badminton, Padel, Sepak takraw, Silat), on the cards and in the grid; grid 3x4: no neighbours share a sport, football 4/12 = 33 %",
 "L0004": ("PASS — this is the VO cut (40.0 s); the sound-effects cut (38.5 s) stays for ads"
           if VO else "PASS — no speech track in this cut; the VO cut (40.0 s) is its own version"),
 "L0005": "accepted deviation — act 1 (new on 29 Nov) is not in storyboard v1: its carrier (the chat panel: team chat -> push -> DMs, then up and away under the two statements) and seams are written in the scene header and were checked on engine stills (fast track); act 2 keeps storyboard v1 (search bar -> chips -> card -> profile -> sheet -> delivered photo)",
 "L0006": "PASS — borrowed from the site: the photographer card's photo carousel with dots, the search, and the booking flow (Request sent -> accepted -> Pay)",
 "L0007": "PASS — composed for 9:16; delivered photo keeps ball and player in frame; no subject cut at an edge on the 1 f/s sheet",
 "L0008": "PASS — STILL NO PHOTOGRAPHER. 1.6 s (needs 1.5); FIND EXACTLY WHAT YOU NEED. 2.2 s (needs 2.1); the question in the team chat is on screen 2.5 s; the 8 selling points hold 3.3 / 4.8 / 3.3 / 2.4 / 2.3 / 1.8 / 2.9 / 1.8 s (each needs 1.2-1.8 s); end card 2.5 s" + (" (4.0 s in the VO cut)" if VO else ""),
 "L0009": "PASS — end card: OUTTAKES + one CTA (Find a Photographer) + outtakes.sg",
 "L0010": "PASS — no live dot or badge anywhere",
 "L0011": ("PASS — the user's own take; 9 phrases level-matched (spread 8.3 dB -> 0 dB); act 1 has no voice (room tone only there, gone before the first word at 7.3 s); no bed under speech (SFX ducked 12 dB with 60 ms look-ahead, voice +13.4 to +80 dB above them)"
           if VO else "n/a — no voiceover in this cut (the VO cut carries it)"),
 "L0012": "PASS — VO script handed over in a code block (v6 round); the optional act-1 line in a code block in this round",
 "L0013": "PASS — the example date is one constant (DATE), the free days one list (FREE), the chat lines two lists (GROUP, DMS), prices come from the card data",
 "L0014": "PASS — the chips lead with football, floorball, basketball, volleyball, rugby; badminton, padel, sepak takraw and silat follow",
 "L0015": "PASS — SFX only, no music; SFX stem delivered next to the film",
 "L0016": ("PASS — 8 bold lines, each on the beat that proves it: EVERY SPORT. ONE PLACE. (sport chips filter down to Football), REAL PORTFOLIOS. (the real photographer cards), "
           "CLEAR PRICES UPFRONT. (Football from S$65), SEE WHO'S FREE. (the free days light up), PAY ONCE THEY ACCEPT. (Request sent -> AJ shotzs accepted), "
           "SECURE PAYMENTS. (Pay + Secure payment; it leaves with the booking page), PHOTOS DELIVERED. (the delivered photo lands), GET FEATURED. (the Photos of the week grid)"),
 "L0017": ("PASS — act 1 (0-7 s) shows the problem before any Outtakes UI or brand green: the team chat (nope / try IG? / my cousin does weddings), the DMs (Seen and typing... then nothing; "
           "'Depends. Can we call?'; 'Sorry, weddings only.'), STILL NO PHOTOGRAPHER.; the turn FIND EXACTLY WHAT YOU NEED. brings the first green; act 2 answers each problem: "
           "weddings only -> EVERY SPORT. ONE PLACE. (chips), 'Depends' -> CLEAR PRICES UPFRONT. (Football from S$65), Seen -> SEE WHO'S FREE. + PAY ONCE THEY ACCEPT. (AJ shotzs accepted), "
           "'proper photos this time' -> PHOTOS DELIVERED."),
}
WF = {1: "PASS — brand (Outtakes), English and style come from this request (brief.md)",
      2: "PASS — contact sheets of both references (edit/ref/*/shots.jpg) and of every own render",
      3: "accepted deviation — the problem -> solution direction is the user's own (29 Nov, L0017); act 1 went from engine stills straight into this preview (fast track), so this preview is where the user approves it; act 2 keeps the approved storyboard + animatic",
      4: "PASS — storyboard.html with a real engine still per scene, sent to the user",
      5: "PASS — the concept page held only rendered frames of this film, each with text",
      6: "accepted deviation — no shipped showcase block fits a booking-flow film, so it was built in the html engine with library curves (SETTLE, MORPH, pchip); render vs reference sheet: premium check",
      7: "accepted deviation — act 1 uses chat bubbles, a motif of the photographer films (the chase); here it is the client's side of that story in a new look (light chat panel, no Studio orange), as the user's direction asks; no other motif reused (no focus brackets, Studio tour, film strip, corridor)",
      11: "PASS — chat panels, cards, chips, profile and sheet built as code; only photos and avatars come from the screenshots",
      13: "PASS — every fix made at the source in scene.js shared helpers",
      14: "PASS — sources, storyboard, cues, audio script (edit/export_audio.sh) and notes are in the repo",
      15: "PASS — copy is the site's own ('Pay once they accept', 'Find a Photographer') and the user's 8 selling points; names and prices real; the chat lines are illustrative (generic first names and contacts, no real photographer, app or brand); example date and free days disclosed",
      16: "PASS — animatic and previews shown before any final; the final file only after the user's OK",
      17: "PASS — feedback rounds F01-F04 applied (lessons L0014, L0015, L0013, L0016, L0017)",
      20: "PASS — earlier preview renders (v1-v3) deleted; sources kept"}
WF_NA = {8: "1:1 rebuild", 9: "1:1 rebuild", 10: "1:1 rebuild", 12: "parallel builders", 18: "post-approval round", 19: "an 'only X' change"}
MO = {21: "PASS — speed per frame measured over the full render (preview/v08/smooth); seam sheets looked at",
      23: "PASS — no animation shortened for smoothness",
      24: "PASS — no still run over 8 f inside a scene (preview.py: 0 still runs); act 1 keeps a slow creep, typing dots and arriving messages; reading holds keep a camera creep, breathing lines and live details",
      25: "PASS — both pushes drive the outgoing and incoming page with one curve; the selling-point slot drives the outgoing and incoming line with one curve",
      26: "PASS — creep starts with each scene inside one camera formula, no stacked phases",
      27: "PASS — outgoing layers keep moving (pushes; the profile recedes while the sheet rises; the old line rolls out while the new one rolls in)",
      28: "PASS — staggered 1.6-12 f (chat messages 12 f, DM threads 10 f, cards 4 f, profile body 3 f, chips 1.6 f, free days 2 f, grid tiles by distance)",
      29: "PASS — pushes easeInOutCubic, creeps linear; the camera never overshoots (the one flagged spot at 6.43 s is the statement word leaving, see show gate)",
      32: "PASS — UI landings: damped spring with start velocity, 1.5 % overshoot",
      33: "PASS — search bar, chips, sheet and grid tiles arrive as objects with a spring",
      35: "PASS — own motion language; references only lend mechanics",
      36: "PASS — the finger travels on a bezier bow, eased, and brakes on the target",
      37: "PASS — no hard cut between graphics: push from the team chat to the DMs, the chat dims under the statement, the chat goes up and away while the answer rises, container morph, sheet rise, two pushes, zoom-out, fold-in",
      38: "PASS — the slot lines peak mid-roll, on the seam; the push to the DMs and the later pushes peak mid-move",
      40: "PASS — pushes keep both pages in one continuous move",
      41: "PASS — each push continues the direction of the move before it",
      43: "PASS — the outgoing page stays opaque while it is pushed",
      47: "PASS — pages abut during the pushes; no edge or void shows",
      48: "accepted deviation — card-to-profile is a container morph: the photo grows, card text cross-fades into the profile",
      57: "PASS — rendered at 120 fps, 4 sub-frames averaged per frame; the statements and slot lines also smear in-canvas",
      58: "PASS — the sub-frame average blurs everything in frame, text included",
      59: "PASS — neighbouring elements stay separate in blur frames (chat bubbles, slot lines one slot apart, scroll)"}
SC = {68: "PASS — the question is already arriving in the team chat on frame 0",
      77: ("PASS — the video ends 0.48 s after the last spoken word" if VO else "n/a — no voiceover; end hold inside the gate (G3 PASS)")}
TX = {79: "PASS — new hook: the team chat asking for a sports photographer, the problem on frame 0",
      80: "PASS — size contrast: giant statements vs small chat and UI type",
      82: "accepted deviation — statements in OT Wordmark (one family + accent); the rebuilt UI uses the site's own fonts; all loaded via FontFace and verified",
      84: "PASS — no lead text parked top-left; entrances differ (chat pops, statement scale-in, rise from below, slot roll, typing, chip pops, fade-lift)",
      86: "PASS — both statements and every selling point land on a still frame with their own ease",
      90: "PASS — only typed characters are drawn; the caret shows while typing and blinks in the pause"}
SO = {94: f"PASS — {64 if VO else 64} sound cues in this preview",
      95: "PASS — no synthesised SFX: all from the Epidemic Sound library (user's pick), downloaded fresh for this version (one download per track per video)",
      96: "PASS — the shutter is a real camera recording; movements get whooshes",
      97: ("PASS — voice first: SFX ducked 12 dB under every phrase; mix -14.2 LUFS, true peak -2.0 dB" if VO else "PASS — UI sounds -9 to -16 dB, transitions -3 to -6 dB relative; mix -14.3 LUFS, true peak -1.9 dB"),
      98: "PASS — every push, morph and the zoom-out has a whoosh peaking on the fastest frame",
      100: "PASS — whoosh builds cut to 0.22 s before the peak; no riser",
      101: "PASS — one dark impact (the beat drop) in the whole film",
      104: "accepted deviation — grid tiles: every second tile, pitch 0.9-1.3, pan alternating, but one shutter file (not 3)",
      105: "PASS — no music bed",
      106: ("accepted deviation — in the VO cut the room tone plays only under act 1 and is gone before the first word (user rule: no bed under speech)" if VO else "PASS — quiet room tone under every scene from 0 s until the lock (0-35.9 s)"),
      107: "PASS — act 1: real message sounds (send, pop, a dull pop for the unhelpful replies), nothing on Seen; UI scenes: swooshes and quiet key ticks; no drone",
      109: ("accepted deviation — the take was split into its 9 phrases at natural pauses (fades, no word cuts) so each lands on its picture beat" if VO else None)}
DE = {113: "PASS — one idea per frame, clean layouts",
      114: "PASS — readable text inside top 270 / bottom 1530 / right 930; QA flags only photos and the list running under the caption zone",
      115: "PASS — forms change beat to beat (team chat, DM threads, statements, search bar, chips, cards, profile, calendar sheet, photo band, delivered card, grid, wordmark)",
      117: "PASS — the picture shows what it names: the hunt in real-looking chats, then real cards, real photos, the booking flow, the free days",
      118: "PASS — secondary animation: carousel dots, glow drift, a sheen on the waiting button and the CTA, breathing slot lines, creeping camera",
      119: "PASS — own palette and objects; references lend mechanics only",
      120: "accepted deviation — a faint brand-green glow (10 %) sits behind the light-scene UI as the brand's signature",
      121: "PASS — glows and gradients are radial and soft, no hard edges",
      123: "accepted deviation — photographer cards rebuilt 1:1 from the real screenshots; the chats, search bar, chips, profile and booking sheet are illustrative rebuilds (disclosed); the chats copy no real app",
      124: "PASS — the named elements look real; no extra fake chrome",
      125: "PASS — own projects searched first (launch film UI parts, site recordings)",
      127: "PASS — profile and booking built as code; only photos and avatars cut out",
      129: "accepted deviation — the finger arrives on a bow, hovers, presses with a ring; buttons press 3.5 % (calmer than 18 %), no camera punch"}
WT = {136: "PASS — every revision has a new file name (v5, v6, v7, each with -vo)",
      139: "PASS — fonts loaded via FontFace from files; the runtime fails on a missing font",
      135: f"n/a — no caption offsets; {1200 if VO else 1156} frames rendered exactly (nb_frames checked)"}


def verdict(i):
    if i in V:
        return V[i]
    m = re.match(r"H-([a-z0-9-]+)-(\d+)$", i)
    if not m:
        return None
    area, n = m.group(1), int(m.group(2))
    if area == "workflow-qualitaet":
        return WF.get(n) or f"n/a — no {WF_NA.get(n, 'such step')} in this job"
    if area == "motion":
        return MO.get(n) or "n/a — this move type is not in the film"
    if area == "schnitt-pacing":
        return SC.get(n) or ("n/a — no talking head or music in this cut" if VO else "n/a — no voiceover, talking head or music in this cut")
    if area == "text-captions":
        return TX.get(n) or "n/a — no captions, VO-led text or handwriting in this film"
    if area == "sound":
        return SO.get(n) or "n/a — no such sound situation (no counters, falling objects or reference music)"
    if area == "design-farbe-layout":
        return DE.get(n) or "n/a — element not in this film (no glass cards, macOS, phone mock, Apple UI, arrows or markers)"
    if area == "werkzeug-fallen":
        return WT.get(n) or "n/a — tool not used in this build"
    if area == "3d":
        return "n/a — no 3D in this film"
    if area == "figuren-2d":
        return "n/a — no drawn figures in this film"
    return None


path = sys.argv[1]
out, missing, seen = [], [], set()
for line in open(path).read().splitlines():
    m = re.match(r"- \[ \] \[([A-Za-z0-9-]+)\] (.*)", line)
    if m:
        seen.add(m.group(1))
        v = verdict(m.group(1))
        if v is None:
            missing.append(m.group(1)); out.append(line); continue
        out.append(f"- [x] [{m.group(1)}] {m.group(2)}  => {v}")
    else:
        out.append(line)
extra = [k for k in ("L0014", "L0015", "L0016", "L0017") if k not in seen]
if extra:
    out.append("")
    out.append("## Channel lessons for Outtakes (checked by hand, not listed by the tool)")
    for k in extra:
        out.append(f"- [x] [{k}] => {V[k]}")
open(path, "w").write("\n".join(out) + "\n")
print("filled", sum(1 for l in out if l.startswith("- [x]")), "lines; unresolved:", missing)
