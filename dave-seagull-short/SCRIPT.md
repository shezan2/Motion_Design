# Dave Got Paid in Seagull

A ~60 s vertical (9:16) comedy short for **Outtakes**: dumb, escalating, unpredictable, with the Outtakes pitch as one short beat in the middle.

- **Built with:** the `cartoon-3d-short` skill from [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) (three.js inside Remotion). See [README.md](README.md) for how to run it.
- **Look:** flat 2D cartoon characters (bean heads, stick limbs, ink outlines) in a colourful 3D world, gliding cameras, lens blur on close-ups.
- **Voice:** one narrator, dry and deadpan, one steady tone. Never "sells". The comedy comes from saying absurd things completely seriously.
- **Captions:** ON, one word at a time, bold, centred low in the frame (this overrides the skill's default of no captions).
- **Sound:** synthesized SFX plus a light, bouncy score ducked under the voice (skill default mix: music +3 dB, SFX -6 dB, voice unchanged).
- **Story and characters are our own.** Use the skill's references for the look only.

## Script (about 210 words, about 57 s of speech at 3.7 words/s, plus pauses and the end card)

| # | Beat | Voice-over |
|---|---|---|
| 1 | Hook | Dave took the greatest sports photo of all time. He got paid with a seagull. |
| 2 | Setup | Sunday league football. A penalty. Dave pressed the shutter at the perfect moment: the kick, the ball, the goalkeeper mid-sneeze, and a seagull flying straight through the net. One frame. |
| 3 | Escalation 1 | He posted it. Three likes. His mum. His mum's second account. And a bot selling sunglasses. |
| 4 | Escalation 2 | So he messaged the team. Seventy dollars for the photo. The captain replied: "Seen." |
| 5 | Escalation 3 | Four days later: "Can you do it for exposure?" Then: "Can you do it for half a garlic bread?" |
| 6 | Escalation 4 | Then the captain paid him. With the seagull. |
| 7 | Snap | The seagull ate Dave's lens cap. Then his memory card. Then the photo. |
| 8 | Deadpan double | Luckily, Dave had a backup. Unluckily, the seagull had eaten that too. |
| 9 | Explanation | Here's the problem. Dave's work lived in his DMs. That's like opening a bakery inside your wardrobe. Great bread. Nobody knows it's there. |
| 10 | Outtakes | Outtakes is the shop window. Clients search for you, book your package, and pay securely. No "seen". No garlic bread. No birds. |
| 11 | Twist | Dave signed up. So did the seagull. The seagull's first upload won Shot of the Week. It's now fully booked until March. Dave is its assistant. |
| 12 | Callback | He sent the seagull an invoice. *(1 s pause)* "Seen." |
| 13 | End card | *(no voice)* Outtakes. Get found, booked and paid. |

Only claim what Outtakes actually does: clients find photographers through search, book a package, pay securely, and Shot of the Week gives free exposure. $70 is the sample job price used in the earlier launch films.

## Cast

| Character | Look | Notes |
|---|---|---|
| **Dave** | Sports photographer. Bean head, messy hair, lanyard, a camera with a huge lens, one bucket hat. | Hopeful, then crushed, always polite. Face library: proud, hopeful, blank, crushed, sweating. |
| **The seagull** | A plain white-grey seagull, slightly too big, with a completely calm, unblinking stare. | Never shows emotion. That's the joke. In the twist it wears a tiny lanyard and carries a camera strap in its beak. |
| **The captain** | Sunday league footballer, captain's armband, always on his phone. | Only ever seen looking at his phone. |
| **The goalkeeper** | Gloves, mid-sneeze in the photo. | Appears in the frozen photo and the setup only. |
| **Dave's mum** | Small, beaming, holding a phone with two accounts. | One shot, beat 3. |

## Sets

1. **Sunday league pitch:** muddy grass, a sagging goal net, a small wooden stand, a burger van, overcast-but-bright day light. Seagulls on the crossbar.
2. **Dave's bedroom desk:** laptop, piles of memory cards, a sad plant, night with a desk lamp (golden light preset).
3. **The wardrobe bakery:** a wardrobe with its doors open, a tiny bakery inside with bread on shelves (one shot, beat 9).
4. **Outtakes screen:** a phone or laptop showing a simple, clean profile page with a "Book" button (draw it, don't use real screenshots). Keep the UI generic and readable.

## Shot plan

Times are approximate; lock them to the real voice's `words.json`. Every visual reaction lands 0-3 frames before its word (skill rule). Every hold creeps in.

| # | Time | Shot | What happens | SFX |
|---|---|---|---|---|
| 1a | 0.0-2.6 | Low hero angle, Dave on the touchline, camera raised. | "greatest sports photo" lands on a freeze + white flash. | Shutter click, choir sting |
| 1b | 2.6-4.6 | Hard cut: CU Dave holding a seagull like a trophy, deadpan. | Seagull stares into the lens. | Single squawk on "seagull" |
| 2a | 4.6-7.0 | Wide aerial of the pitch, glide down. | Players line up for the penalty. | Whistle, crowd murmur |
| 2b | 7.0-10.5 | Slow-motion side angle. | Kick, ball, keeper sneezing, seagull flying through the net. Each lands on its word. | Kick thud, "ACHOO", wing flaps |
| 2c | 10.5-12.0 | The photo itself, framed, punch in. | "One frame." | Shutter + sparkle |
| 3a | 12.0-14.0 | Over-the-shoulder on Dave's phone: like counter ticks 0→1→2→3, stops. | Dave's face falls. | Tiny like pops, then silence |
| 3b | 14.0-16.5 | Three quick cuts: Mum beaming; Mum with a second phone; a robot in sunglasses. | One cut per word. | Pop, pop, "cha-ching" robot blip |
| 4 | 16.5-20.5 | Split: Dave typing at the desk (night) / the captain on the sofa, phone. | "Seen." appears under Dave's message. | Typing, message whoosh, a dull "seen" ding |
| 5 | 20.5-26.0 | Desk, calendar pages flip 4 days. Phone pings twice. | "Exposure" makes Dave twitch. "Half a garlic bread" makes him close the laptop slowly. | Calendar flaps, two pings |
| 6 | 26.0-28.5 | Doorstep. The captain hands Dave the seagull, walks off. | Dave and the seagull look at each other. | Door knock, flap, door close |
| 7 | 28.5-33.0 | CU the seagull on the desk. | It swallows the lens cap, the memory card, then the printed photo, one per beat. Kick-shake on each gulp. | Gulp, gulp, GULP |
| 8 | 33.0-37.0 | Dave pulls a backup drive from a drawer, relieved. Smash cut: the drawer is empty except a feather. | Deadpan hold on the feather. | Hopeful chime, then record scratch |
| 9 | 37.0-43.0 | Push into a wardrobe: a tiny bakery inside, a baker waving at nobody. | "Nobody knows it's there": the wardrobe door swings shut. | Shop bell, door creak, thud |
| 10 | 43.0-49.0 | Shop-window reveal: an Outtakes profile on a big screen, clients walking up, tapping "Book", "Paid" ticks. | "No birds": a seagull bonks off the window. | Bright UI ticks, payment chime, bird bonk |
| 11 | 49.0-56.0 | Montage: the seagull with a camera; "Shot of the Week" trophy; a calendar full to March; Dave carrying the seagull's bags. | Each item lands on its phrase. | Fanfare, stamp, luggage thud |
| 12 | 56.0-59.5 | CU Dave hands the seagull an invoice. Hold. The seagull looks at it, then at camera. | On "Seen.", the seagull blinks once. | Paper rustle, silence, one "seen" ding |
| 13 | 59.5-62.0 | End card: the Outtakes logo and "Get found, booked and paid." | Fade in on the brand background. | Soft logo hit |

## Test first

Before generating any voice or building the full film, render a **10 s test of shots 1a-1b and 2a**. It checks:

- that the look (ink, colour, lens blur, characters) works,
- how long rendering takes on the machine,
- what Dave and the seagull look like.

Use a placeholder voice (free system TTS) for the test. Only generate the real ElevenLabs voice once the look is approved, because it spends credits.
