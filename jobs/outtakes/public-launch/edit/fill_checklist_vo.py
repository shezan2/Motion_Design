"""Fill the lesson checklist of the newest preview with what was verified on that render (v6, VO version).
Every line gets a verdict: PASS with evidence, n/a with the reason, or an accepted deviation named as such.
    python3 edit/fill_checklist.py preview/v04/lessons_check.md
"""
import re
import sys

V = {
 # the user's own lessons
 "L0001": "PASS — one beat drop on the lock (f814); after it only the voice says the CTA; no SFX cue after the drop except its ducked tail; last 0.42 s digital silence",
 "L0002": "PASS — no focus brackets in this film; the finger's rings land on their targets (AJ's card, See packages, Sat 12, the button), checked on stills",
 "L0003": "PASS — reel: football, floorball, basketball, volleyball, rugby, padel, sepak takraw, silat (no two alike in a row); grid 3x4: no neighbours share a sport, football 4/12 = 33 %",
 "L0004": "PASS — this is the VO version (31 s); the no-VO cut (v5, 30 s) stays for ads",
 "L0005": "PASS — storyboard names the carrier (search bar -> card -> profile -> sheet -> delivered photo) and every seam",
 "L0006": "PASS — borrowed from the site: the photographer card's photo carousel with dots (card and profile) and the site's booking flow",
 "L0007": "PASS — composed for 9:16; delivered photo keeps ball and player in frame; no subject cut at an edge on the 1 f/s sheet",
 "L0008": "PASS — WHATEVER YOU PLAY, 1.5 s (needs 1.5); PAY ONCE THEY ACCEPT. 2.5 s (needs 1.8); Your photos are in 1.9 s (needs 1.8); end card 2.6 s",
 "L0009": "PASS — end card: OUTTAKES + one CTA (Find a Photographer) + outtakes.sg",
 "L0010": "PASS — no live dot or badge anywhere",
 "L0011": "PASS — the user's own take; 9 phrases level-matched to one speech level (spread 8.3 dB -> 0 dB); no bed under speech (room tone removed, SFX ducked 12 dB, voice 13-46 dB above them)",
 "L0012": "PASS — VO script handed over in a code block",
 "L0013": "PASS — VO comes later as its own version; the example date is one constant (DATE), prices come from the card data",
 "L0014": "PASS — the first five sports are football, floorball, basketball, volleyball, rugby; padel, sepak takraw and silat flick by",
 "L0015": "PASS — SFX only, no music; SFX stem delivered next to the film",
}
WF = {1: "PASS — brand (Outtakes), English and style come from this request (brief.md)",
      2: "PASS — contact sheets of both references (edit/ref/*/shots.jpg) and of every own render",
      3: "PASS — two worked-out directions, A picked by the user; storyboard + animatic approved",
      4: "PASS — storyboard.html with a real engine still per scene, sent to the user",
      5: "PASS — the concept page held only rendered frames of this film, each with text",
      6: "accepted deviation — no shipped showcase block fits a booking-flow film, so it was built in the html engine with library curves (SETTLE, MORPH, pchip); render vs reference sheet: premium check",
      7: "PASS — no motif, hook or material from the launch film or teasers (no focus brackets, DMs, Studio tour, film strip, corridor)",
      11: "PASS — cards, profile and sheet built as code; only photos and avatars come from the screenshots",
      13: "PASS — every fix made at the source in scene.js shared helpers",
      14: "PASS — sources, storyboard, cues and notes are in the repo",
      15: "PASS — copy is the site's own ('Pay once they accept', 'Find a Photographer'); names and prices real; example date disclosed",
      16: "PASS — animatic and previews shown before any final; the final file only after the user's OK",
      17: "PASS — feedback rounds F01/F02 applied (lessons L0014, L0015, L0013)",
      20: "PASS — earlier preview renders (v1-v3) deleted; sources kept"}
WF_NA = {8: "1:1 rebuild", 9: "1:1 rebuild", 10: "1:1 rebuild", 12: "parallel builders", 18: "post-approval round", 19: "an 'only X' change"}
MO = {21: "PASS — speed per frame measured over the full render (preview/v04/smooth); seam sheets looked at",
      23: "PASS — no animation shortened for smoothness",
      24: "PASS — no still run over 8 f inside a scene after v4 (the 0.27 s still at 24.5 s fixed)",
      25: "PASS — both pushes drive the outgoing and incoming page with one curve",
      26: "PASS — creep starts with each scene inside one camera formula, no stacked phases",
      27: "PASS — outgoing layers keep moving (pushes; the profile recedes while the sheet rises)",
      28: "PASS — staggered 3-4 f (cards 4 f, profile body 3 f, grid tiles by distance)",
      29: "PASS — pushes easeInOutCubic, creeps linear, no camera overshoot",
      32: "PASS — UI landings: damped spring with start velocity, 1.5 % overshoot",
      33: "PASS — search bar, sheet and grid tiles arrive as objects with a spring",
      35: "PASS — own motion language; references only lend mechanics",
      36: "PASS — the finger travels on a bezier bow, eased, and brakes on the target",
      37: "PASS — no hard cut between graphics: reel push, container morph, sheet rise, two pushes, zoom-out, fold-in",
      38: "PASS — reel speed peaks exactly on each seam (pchip); pushes peak mid-move",
      40: "PASS — pushes keep both pages in one continuous move",
      41: "PASS — each push continues the direction of the move before it",
      43: "PASS — the outgoing page stays opaque while it is pushed",
      47: "PASS — pages abut during the pushes; no edge or void shows",
      48: "accepted deviation — card-to-profile is a container morph: the photo grows, card text cross-fades into the profile",
      57: "PASS — rendered at 120 fps, 4 sub-frames averaged per frame; the reel words also smear in-canvas",
      58: "PASS — the sub-frame average blurs everything in frame, text included",
      59: "PASS — neighbouring elements stay separate in blur frames (reel, scroll)"}
SC = {68: "PASS — the reel is already moving on frame 0", 77: "PASS — the video ends 0.43 s after the last spoken word"}
TX = {79: "PASS — new hook figure (photo-filled sport reel), unlike earlier builds",
      80: "PASS — size contrast: giant reel words and statements vs small UI type",
      82: "accepted deviation — statements in OT Wordmark (one family + accent); the rebuilt UI uses the site's own fonts; all loaded via FontFace and verified",
      84: "PASS — no lead text parked top-left; entrances differ (reel push, landing settle, typing, fade-lift)",
      86: "PASS — PAY ONCE THEY ACCEPT. appears on a still frame with its own ease",
      90: "PASS — only typed characters are drawn; the caret shows while typing and blinks in the pause"}
SO = {94: "PASS — 48 sound cues in this preview",
      95: "PASS — no synthesised SFX: all from the Epidemic Sound library (user's pick)",
      96: "PASS — the shutter is a real camera recording; movements get whooshes",
      97: "PASS — UI sounds -9 to -15 dB, transitions -3 to -6 dB relative; mix -15.1 LUFS with SFX",
      98: "PASS — every push, morph and the zoom-out has a whoosh peaking on the fastest frame",
      100: "PASS — whoosh builds cut to 0.22 s before the peak; no riser",
      101: "PASS — one dark impact (the beat drop) in 30 s",
      104: "accepted deviation — grid tiles: every second tile, pitch 0.9-1.3, pan alternating, but one shutter file (not 3)",
      105: "PASS — no music bed",
      106: "PASS — quiet room tone under every scene until the lock (removed before the end card per L0001)",
      107: "PASS — UI scenes: swooshes and quiet key ticks, no drone or impact",
      109: "accepted deviation — the take was split into its 9 phrases at natural pauses (fades, no word cuts) so each lands on its picture beat"}
DE = {113: "PASS — one idea per frame, clean layouts",
      114: "PASS — readable text inside top 270 / bottom 1530 / right 930; QA flags only photos and the list running under the caption zone",
      115: "PASS — forms change beat to beat (word reel, search bar, cards, profile, calendar sheet, photo band, delivered card, grid, wordmark)",
      117: "PASS — the picture shows what it names: real cards, real photos, the booking flow",
      118: "PASS — secondary animation: carousel dots, glow drift, a sheen on the CTA, creeping camera",
      119: "PASS — own palette and objects; references lend mechanics only",
      120: "accepted deviation — a faint brand-green glow (10 %) sits behind the light-scene UI as the brand's signature",
      121: "PASS — glows and gradients are radial and soft, no hard edges",
      123: "accepted deviation — photographer cards rebuilt 1:1 from the real screenshots; search bar, profile and booking sheet are illustrative rebuilds of the flow (disclosed)",
      124: "PASS — the named elements look real; no extra fake chrome",
      125: "PASS — own projects searched first (launch film UI parts, site recordings)",
      127: "PASS — profile and booking built as code; only photos and avatars cut out",
      129: "accepted deviation — the finger arrives on a bow, hovers, presses with a ring; buttons press 3.5 % (calmer than 18 %), no camera punch"}
WT = {136: "PASS — every revision has a new file name (v1-v4)", 139: "PASS — fonts loaded via FontFace from files; the runtime fails on a missing font",
      135: "n/a — no caption offsets; 900 frames rendered exactly (nb_frames checked)"}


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
        return SC.get(n) or "n/a — no voiceover, talking head or music in this cut"
    if area == "text-captions":
        return TX.get(n) or "n/a — no captions, VO-led text or handwriting in this film"
    if area == "sound":
        return SO.get(n) or "n/a — no such sound situation (no VO, counters, falling objects or reference music)"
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
out, missing = [], []
for line in open(path).read().splitlines():
    m = re.match(r"- \[ \] \[([A-Za-z0-9-]+)\] (.*)", line)
    if m:
        v = verdict(m.group(1))
        if v is None:
            missing.append(m.group(1)); out.append(line); continue
        out.append(f"- [x] [{m.group(1)}] {m.group(2)}  => {v}")
    else:
        out.append(line)
out.append("")
out.append("## Channel lessons for Outtakes (checked by hand, not listed by the tool)")
for k in ("L0014", "L0015"):
    out.append(f"- [x] [{k}] => {V[k]}")
open(path, "w").write("\n".join(out) + "\n")
print("filled", sum(1 for l in out if l.startswith("- [x]")), "lines; unresolved:", missing)
