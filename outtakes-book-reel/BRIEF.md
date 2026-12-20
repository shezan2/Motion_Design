# Outtakes "Book a photographer" film: brief and beat table

Approved and built, December 2026. The 16:9 cut is the master; the 9:16 Reel shares its timeline. Exact timings live in `src/timeline.json`; this table is the plan they came from.

## Frame
- **Platform and format:** 16:9 1920x1080 (main), plus a 9:16 1080x1920 Reel laid out for the tall frame (not cropped).
- **Frame rate:** 120 fps master. 60 fps exports for social (Instagram, TikTok and YouTube play 60 at most).
- **Length:** about 31 s.
- **Goal:** conversion (bookings) with reach. One CTA: "Book a photographer at outtakes.sg. Sign-ups are free."
- **Audience:** amateur and social league teams, school and club sports groups, individual athletes. All are problem-aware: they play, and they never have good photos of it. Teams lead; individual athletes appear in the search results.
- **Brand:** Outtakes Dark (#111113, green #74F260, cream #F0EBE4, condensed italic wordmark, Archivo).
- **Send test:** a player forwards it to their team group chat or captain: "we should get one for the final." So the send cue names the captain.
- **Two cuts:** (A) ElevenLabs voiceover plus SFX, which carries Instagram's AI label. (B) SFX only, where on-screen text carries the story; no label needed.
- **Sound:** no music. A beat at 120 BPM made from ElevenLabs one-shots (kick, clap, hat), plus effects (shutters, focus pulls, UI taps, digit ticks, chat pops, a sub hit on the logo), all generated with ElevenLabs. One sound per visual change.

## Motion language (references)
- **Apple fluid UI:** critically damped springs (no bounce) on UI, continuous velocity from one move into the next, objects that grow toward the viewer as onsets, never drift. Source: WWDC23 "Animate with springs".
- **"Don't Blink" type rhythm:** each word lands on a beat and moves the way it means.
- **Airbnb "flip" spots:** the same scene flips from the bad version to the good one in one cut.
- **ClassPass app-demo ads:** the product UI is the hero, floating on a plain field.
- **Earlier Outtakes films:** the shutter as the beat. A signature asset kept on purpose.

## Beat table (30 s spine scaled to 31 s)

| # | Beat | Time | Visual (first frame as a still) | VO (cut A) | On-screen text (chars, min s) | Sound |
|---|---|---|---|---|---|---|
| 1 | Stop | 0.0-1.0 | **Still:** a phone camera roll photo of a match from the stands. Pinch-zoomed, soft, grainy, a finger smudge, phone UI around it. | "Your best game this season..." | YOUR BEST GAME. (15, 0.9 s) | Phone fake-shutter click on frame 0 |
| 2 | Stay | 1.0-3.0 | The grid of bad phone shots scrolls past: backs of heads, a blurred ball, a thumb over the lens | "...shot like this?" | SHOT LIKE THIS. (15, 0.9 s) | Soft thumb-swipe tick per photo |
| 3 | Flip | 3.0-6.0 | A pro DSLR shutter fires. The soft photo snaps into the crisp pro version of the moment (same framing), then two more pro frames burst in | "Or like this." | OR LIKE THIS. (13, 0.8 s) | DSLR burst (3 clicks) and a focus "whoomp" |
| 4 | Build: price myth | 6.0-10.5 | "PROS COST A FORTUNE?" in big type. A strike-through swipes across, and a price counter rolls down Apple-style, digit by digit, to S$35 | "Think a pro costs a fortune? Team shoots start from thirty-five dollars." | PROS COST A FORTUNE? (20, 1.2 s) / TEAM SHOOTS FROM S$35 (21, 1.3 s) | Swipe on the strike; ticks on the digit roll; a clean hit on "35" |
| 5 | Turn: how (1) | 10.5-14.0 | A floating phone (generic, no Apple marks) with the Outtakes mobile site. "football" is typed and photographer cards spring up the screen (team, league and solo-athlete shoots) | "Search by sport..." | SEARCH. (7, 1 s) | Key taps, then one soft pop per card |
| 6 | Turn: how (2) | 14.0-17.5 | A card opens: the packages list, "Team shoot from S$35" is tapped, a date is tapped on the availability calendar | "...book a package and a date..." | BOOK. (5, 1 s) | Two UI taps and a confirm tick |
| 7 | Turn: how (3) | 17.5-21.0 | A notification springs down: "Accepted". The pay sheet rises, PayNow is selected, Paid ✓ | "...and pay once they accept." | PAY. (4, 1 s) | Notification ping, payment chime |
| 8 | Peak | 21.0-26.0 | The photos land in a team group chat ("Thunder FC") as a cascading gallery of pro shots, and 🔥 reactions pop. The camera pulls back as the grid fills the frame | "Your whole team. Shot properly." | YOUR TEAM, SHOT PROPERLY. (25, 1.5 s) | Chat pops with rising pitch, then a hard shutter on the last photo |
| 9 | End | 26.0-31.0 | The OUTTAKES wordmark crashes in (not a fade). "Book a photographer / outtakes.sg / Sign-ups are free", then the send cue. Hard cut back to beat 1's phone still, so it loops | "Book a photographer at outtakes dot S G. Sign-ups are free." | BOOK A PHOTOGRAPHER (19) / OUTTAKES.SG (11) / SIGN-UPS ARE FREE (17) / SEND THIS TO YOUR CAPTAIN (25): 72 chars over 5 s | Sub hit on the wordmark, three UI ticks, then silence before the loop click |

Every text card stays at or under 17 characters a second and 42 per line, inside the 1080x1920 safe zone (top 270 px, bottom 670 px and 65 px sides clear, right button rail avoided).

## Packaging
- **Caption:** "Your best game deserves better than a blurry phone shot. Book a sports photographer in Singapore from S$35 at outtakes.sg. Sign-ups are free. Send this to your captain before the final."
- **Hashtags:** #sportsphotographysg #singaporesports #sgfootball
- **AI label:** ON for cut A (AI voice). OFF for cut B. Photos are real work from the Outtakes collective, and the motion is clearly graphic.
- **Trial Reel:** post cut B as a Trial Reel against cut A to test voice versus no voice. Metric: skip rate and sends per reach.

## Claims check
- "Team shoots from S$35": supplied by Outtakes, December 2026.
- PayNow and "pay once they accept": from the live site's payment methods and its booking steps.
- Photographer cards: real profiles only if their data can be pulled from the site with the real price. Otherwise illustrative, with no real names attached to photos.
