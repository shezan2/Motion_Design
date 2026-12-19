# Ozen Flow launch film: beat plan

**Frame.** 16:9, 24 s, master rendered at 120 fps (posted at 60 fps). v2 is faster and more kinetic than the first draft: the middle runs about 1.55x faster, the camera punches in on every main hit, and a tile-wall burst cut on quarter-beats leads into the logo. Goal: reach and authority for the Ozen Flow launch. Audience: founders and marketing leads at tech startups and small tech or finance companies who know their launch posts get scrolled past (problem-aware). Brand: Ozen.

**Send test.** A founder sends it to whoever runs their launch with "we need this for ours". The end card asks for exactly that send.

**Structure.** Payoff-first video spine: Stop, Stay, Build, Turn, Peak, End, with the last 0.25 s looping back to the first frame. Pure brand motion: no client work.

**References.** Apple "Don't Blink" (type cut to rhythm, one hit per change). Apple keynote film language (dark stage, information released in stages, deceleration-heavy easing, focus-pull reveals). Tech-launch work by Ordinary Folk and Oddfellows (one object morphs into the next idea instead of hard cuts).

**Motion system.** Every arrival uses an expo-out or SwiftUI-style spring (response and damping set per element). Morphs use one ease-in-out. Exits accelerate. Nothing moves linearly except the video scrubber. Grain updates 30 times a second so it reads as film texture, not fizz.

## Beats (film seconds)

| # | Time | Beat | Visual | On-screen text | Sound (ElevenLabs one-shots) |
|---|---|---|---|---|---|
| 1 | 0.0–1.0 | **Stop** | Grey "image goes here" posts motion-blurred mid-scroll beside the headline | Static / gets / scrolled. | Scroll whoosh from frame 0 |
| 2 | 1.0–2.4 | **Stay** | The scroll lands on one post; it blooms into the Ozen arc and fills the frame | Motion / gets / watched. | Kick + thud on the land, glassy bloom, a tick per word swap |
| 3 | 2.4–3.7 | **Build** | Three glass nodes pop, links draw, a glowing packet runs the flow | Explain it. | Groove starts (kick, snare, hats); pop per node, zip, chime |
| 4 | 3.7–5.0 | **Build** | Nodes collapse into a dashboard; bars spring up; the line chart draws | Show it. | Swish, ticks on the bars, zip on the line |
| 5 | 5.0–6.9 | **Build** | Dashboard morphs into "Launch ↗"; cursor presses; rings ripple; flips to "Live" | Launch it. | Swish, button click, sonar pulse, chime |
| 6 | 6.9–8.5 | **Turn** | Button opens into a square: a mark draws, "Your brand" wipes in | Brand assets | Kick accent, tick, swish on the spin |
| 7 | 8.5–10.1 | **Turn** | Square becomes a phone; posts scroll; heart fills; paper plane flies out | Social posts | Kick accent, scroll whoosh, heart pop, paper-plane whoosh |
| 8 | 10.1–11.8 | **Turn** | Phone widens to 16:9; app window tilts flat; scrubber plays | Product videos | Kick accent, play click, ticks |
| 9 | 11.8–12.9 | **Turn** | Three ad sizes (1:1, 4:5, 9:16) pop in | Ad creatives | Three pops |
| 10 | 12.9–14.6 | **Burst** | The ads multiply into a wall of 45 frames that re-cut on every quarter-beat while the camera pulls back and rolls, then the wall implodes to a point | — | Kick on every quarter-beat, hats, snares, a riser, then a reverse suck that ends on the cut |
| 11 | 14.6–17.7 | **Peak** | The point flares into the Ö's star; the arc rises; the Ö focus-pulls in; umlauts drop; ZEN slides out; the wordmark turns chrome | (logo) | Deep impact with sparkle tail, two metal ticks, chrome glint |
| 12 | 17.7–20.2 | **Peak** | "Flow" in heat-gradient type; tagline | Flow / Motion design that captures attention. | Sub hit on "Flow" |
| 13 | 20.2–23.75 | **End** | Lockup lifts; send cue; URL pill | Send this to whoever runs your launch. / ozendigital.co | Kick + sub on the send line, pop on the URL |
| 14 | 23.75–24.0 | **Loop** | Hard cut to the grey feed flying past, exactly where frame 0 picks up | Static gets scrolled. | The scroll whoosh restarts |

Text pace: lines stay at or under 17 characters a second and 42 a line. "Motion gets watched." builds over 1.0 s, word by word, and holds whole for about 0.6 s; every other card holds 1.2 s or more.

## Sound

- **Beats-only cut (made):** no music. Kick, snare and hat one-shots from ElevenLabs make the groove; 20 ElevenLabs sound effects sit on exact frames, one per visual change. `scripts/mix.py` places them through the same warp table as the picture, then masters to -14 LUFS with a soft limiter at -1.5 dBFS.
- **VO cut (not made yet):** the same bed, ducked under one consistent ElevenLabs voice. Because the voice is AI-made and sounds real, that cut needs Instagram's AI label (and an honest disclosure on LinkedIn).

## Packaging

**Where it goes.** 16:9 suits LinkedIn (the main home for this audience), YouTube, X and the Ozen Flow page. On Instagram it would post as a letterboxed feed video, not a Reel, so make a 9:16 cut before using it there.

**LinkedIn caption (draft):**

> Static launch posts get scrolled past. Motion gets watched.
>
> Today we're launching Ozen Flow, the motion design studio from Ozen Digital: brand assets, social posts, product videos and ad creatives that move.
>
> Know someone with a launch coming up? Send this to them.
>
> ozendigital.co/services/ozen-flow
>
> #MotionDesign #ProductLaunch #Ozen

**AI label.** Beats-only cut: no label (the animation is stylised, not realistic). VO cut: label it.

**Test.** Run both cuts. Beats-only against VO on the same idea is exactly the trade-off the guidelines say to test. The metric: 3-second hold (skip rate) and average watch time.

## Claims check

The film never cites statistics, never names clients and never shows client work. Every UI shown (dashboard, ads, app window) is illustrative and labelled "Your …".
