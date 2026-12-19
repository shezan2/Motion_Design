# Ozen Flow launch film: beat plan

**Frame.** 16:9, 24.2 s, master rendered at 120 fps (posted at 60 fps). Two cuts share one picture: beats + SFX, and the same bed under an ElevenLabs voiceover. v3 keeps the v2 pace (the middle runs about 1.55x faster than the layout clock, the camera punches in on every main hit, a tile-wall burst leads into the logo) and makes every hand-off continuous: the ads become the burst's centre tiles, the service list leaves before the burst, and the end card scrolls away into the opening feed so the loop is one flick. Goal: reach and authority for the Ozen Flow launch. Audience: founders and marketing leads at tech startups and small tech or finance companies who know their launch posts get scrolled past (problem-aware). Brand: Ozen.

**Send test.** A founder sends it to whoever runs their launch with "we need this for ours". The end card asks for exactly that send.

**Structure.** Payoff-first video spine: Stop, Stay, Build, Turn, Peak, End, with the last 0.25 s looping back to the first frame. Pure brand motion: no client work.

**References.** Apple "Don't Blink" (type cut to rhythm, one hit per change). Apple keynote film language (dark stage, information released in stages, deceleration-heavy easing, focus-pull reveals). Tech-launch work by Ordinary Folk and Oddfellows (one object morphs into the next idea instead of hard cuts).

**Motion system.** Every arrival uses an expo-out or SwiftUI-style spring (response and damping set per element). Morphs use one ease-in-out. Exits accelerate. Nothing moves linearly except the video scrubber. Grain updates 30 times a second so it reads as film texture, not fizz.

## Beats (film seconds)

| # | Time | Beat | Visual | On-screen text | Voiceover (VO cut) | Sound |
|---|---|---|---|---|---|---|
| 1 | 0.0–1.1 | **Stop** | Grey "image goes here" posts motion-blurred mid-scroll beside the headline | Static / gets / scrolled. | "Static gets scrolled." | Scroll whoosh from frame 0 (the loop flick, wrapped), soft ticks as the last posts pass |
| 2 | 1.1–2.6 | **Stay** | The scroll lands on one post; it blooms into the Ozen arc and fills the frame | Motion / gets / watched. | "Motion gets watched." | Kick on the land, warm bloom, one air swish on the word swap, a whoosh on the grow |
| 3 | 2.6–3.9 | **Build** | Three glass nodes pop, links draw, a glowing packet runs the flow | Explain it. | "Explain it." | Groove starts (kick, clap, hats); a rising marimba triad, one note per node; a glass tap when the packet lands |
| 4 | 3.9–5.2 | **Build** | Nodes collapse into a dashboard; bars spring up; the line chart draws | Show it. | "Show it." | Reverse air into the collapse, tuned taps on the bars, a swish on the line, a high pluck on its end dot |
| 5 | 5.2–7.1 | **Build** | Dashboard morphs into "Launch ↗"; cursor presses; rings ripple; flips to "Live" | Launch it. | "Launch it." | Whoosh on the morph, a soft tactile press with a sub, a pluck on "Live" |
| 6 | 7.1–8.7 | **Turn** | The button opens into a square: a mark draws, "Your brand" wipes in | Brand assets | "Brand assets." | Kick + sub accent, a tap as the square lands, swish on the spin |
| 7 | 8.7–10.3 | **Turn** | Square becomes a phone; posts scroll; heart fills; paper plane flies out | Social posts | "Social posts." | Kick + sub accent, whoosh on the morph, a pluck on the like, an air swish on the send |
| 8 | 10.3–12.0 | **Turn** | Phone widens to 16:9; app window tilts flat; scrubber plays | Product videos | "Product videos." | Kick + sub accent, whoosh on the morph, a press on play, tuned taps on the cards |
| 9 | 12.0–13.1 | **Turn** | Three ad sizes (1:1, 4:5, 9:16) pop in; the list slides away | Ad creatives | "Ad creatives." | The marimba triad again, one note per ad size |
| 10 | 13.1–14.8 | **Burst** | The three ads ease into tile shape as a wall of 45 frames grows around them, re-cutting on every quarter-beat while the camera pulls back and rolls; the wall implodes to a point | — | — | Kick on every quarter-beat, hats, claps, an airy riser that peaks on the implode, reverse air that ends on the cut |
| 11 | 14.8–17.9 | **Peak** | The point flares into the Ö's star; the arc rises; the Ö focus-pulls in; umlauts drop; ZEN slides out; the wordmark turns chrome | (logo) | "Introducing Ozen Flow." (lands on "Flow") | Deep warm impact, a bloom under the build, two soft chrome taps, reverse air into a chrome glint |
| 12 | 17.9–20.4 | **Peak** | "Flow" in heat-gradient type; tagline | Flow / Motion design that captures attention. | "Motion design that captures attention." | Sub swell on "Flow"; a lighter 120 BPM groove starts |
| 13 | 20.4–23.95 | **End** | Lockup lifts; send cue; URL pill | Send this to whoever runs your launch. / ozendigital.co | "Send this to whoever runs your launch." | Kick on the send line, pluck on the URL, groove under it, a riser breathing in |
| 14 | 23.95–24.2 | **Loop** | The end card rounds its corners like a post and is flicked up and away (accelerating, with motion blur), revealing the feed exactly where frame 0 picks up | Static gets scrolled. | — | The flick whoosh, which carries across the seam into frame 1 |

Text pace: lines stay at or under 17 characters a second and 42 a line. The opening lines were given 0.2 s more in v3: "Motion gets watched." reads for about 1.1 s from its first word, every other card 1.2 s or more.

## Sound

- **Palette (v3, redone for smoothness).** 15 new ElevenLabs sound effects, three takes each (45 takes). Each take was checked by spectrogram and envelope, and the cleanest kept: soft round kick, silky closed hat, tight soft clap, warm air whooshes, a marimba pluck (tuned per cue into small rising triads), a muted glass tap, a soft tactile press, a warm bloom, a deep clean impact, airy riser and reverse, a chrome glint, small chrome taps and a smooth sub. The v1 sounds people found awkward (zip, chime, paper plane, pop, thud, sonar pulse, metal clank) are gone.
- **Mix.** `scripts/mix.py` trims each sound to its onset, high- and low-passes it to take out rumble and fizz, cuts its tail at the noise floor, and places it frame-exact through the same warp table as the picture. Whooshes land their loudest moment on the peak of the motion they follow, risers peak on the cut, reverse swells end on it. One sound per visual change, no stacking. A shared short room (a 1.3 s synthesised reverb, low end kept dry) glues everything into one space. The mix is circular: the loop flick and every reverb tail wrap across the seam, so the loop has no audible edit. Master: -14 LUFS, soft limiter, peak -1.6 dBFS.
- **VO cut.** ElevenLabs voice "Douglas – Smooth, Refined & Trusted" (eleven_v4), one line per beat, each starting as its words appear on screen. The two opening lines are sped up 18% with pitch kept (ffmpeg atempo) so they fit the hook. The bed is ducked 7 dB under the voice with a 60 ms look-ahead; the voice gets a gentle leveller and a touch of the same room. Because the voice is AI-made and sounds real, this cut needs Instagram's AI label (and an honest disclosure on LinkedIn).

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

**AI label.** Beats-only cut: no label (the animation is stylised, not realistic). VO cut: turn on the AI label, because the voiceover is an ElevenLabs AI voice that sounds like a real speaker.

**Test.** Run both cuts. Beats-only against VO on the same idea is exactly the trade-off the guidelines say to test. The metric: 3-second hold (skip rate) and average watch time.

## Claims check

The film never cites statistics, never names clients and never shows client work. Every UI shown (dashboard, ads, app window) is illustrative and labelled "Your …".
