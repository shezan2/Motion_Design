# Outtakes: "Book a photographer" film

A 31-second motion-design ad for **[Outtakes](https://outtakes.sg)**, aimed at the people who book sports photographers: amateur and social league teams, school and club sports groups, and individual athletes. It sells one idea: your best game deserves better than a blurry phone shot, and a pro costs less than you think (team shoots from S$35).

- **Main format:** 16:9, 1920x1080. A 9:16 Reel version shares the timeline and has its own layout.
- **Frame rate:** 120 fps masters, plus 60 fps copies for social. Instagram, TikTok and YouTube play 60 fps at most.
- **Sound:** no music. A beat made from ElevenLabs one-shots (kick, clap, hat), plus ElevenLabs sound effects on every visual change.
- **Two cuts:** `vo` has an ElevenLabs voiceover (voice "Alyssa", Singaporean English); `sfx` is sound effects only.
- **Built with:** [Remotion](https://www.remotion.dev/) (video as React code), in the same brand as the earlier launch films (Outtakes Dark).

The beat table, audience, claims check and caption are in [`BRIEF.md`](BRIEF.md).

## The film

| Time | Beat | What you see | Voice (vo cut) |
|---|---|---|---|
| 0–3.5 s | Stop | Opening frame: a soft, badly framed phone photo in a camera roll. "YOUR BEST GAME." then "SHOT LIKE THIS?" as you swipe through more bad snaps | "Your best game this season… shot like this?" |
| 3.5–6.4 s | Flip | A camera shutter fires and the same moment snaps to the sharp pro photo, full screen, then a burst of three more | "Or… like this." |
| 6.4–11.9 s | Price | The photo zooms out into a wall of the collective's work. "PROS COST A FORTUNE?" gets struck through; an odometer spins and lands on **S$35**. "For teams, clubs & athletes" | "Think a pro costs a fortune? Team shoots start from thirty-five dollars." |
| 11.9–19.6 s | How | A phone rises in. Search "football", pick a photographer, choose the S$35 team shoot and a date, request it; "Aaron accepted your booking"; pay with PayNow. SEARCH. / BOOK. / PAY. | "Search by sport. Book a package and a date. Pay once they accept." |
| 19.6–25.9 s | Peak | The photos land in the team group chat ("Thunder FC"), reactions pop, then the camera flies through the album into a full wall of photos. "YOUR TEAM, SHOT PROPERLY." | "Your whole team… shot properly." |
| 25.9–31 s | End | A shutter closes, OUTTAKES slams in, "Book a photographer at outtakes.sg", "Sign-ups are free.", "Send this to your captain →". The last frame cuts straight back to the first, so it loops | "Book a photographer at outtakes dot S G. Sign-ups are free." |

## Motion

- **Springs:** critically damped (no bounce, like iOS), solved analytically in `src/motion.ts`, so motion is identical at any frame rate.
- **Onsets, not drift:** every element starts on a beat and lands. Type rises out of a mask and deblurs.
- **One move per idea:** the full-bleed photo zooms out into the wall because wall tiles share the frame's aspect ratio, so the zoom-out is seamless. The phone flies into the album to reach the peak.
- **The shutter is the cut:** a camera-shutter wipe, the signature carried over from the launch films.

## Sound

- **Sources:** every sound is an ElevenLabs generation, in `sfx-src/` (sound effects v3 and the v4 voiceover take).
- **Mix:** `scripts/mix.py` places each sound on the same timeline seconds the picture uses (`src/timeline.json`). The odometer ticks are computed from the same easing as the digits.
- **Voiceover placement:** the take came back with word timings, so each line is cut from the take and placed on its beat.
- **The beat:** 120 BPM, kick, clap and hats. It holds out through the cold open and the price reveal, drops out for one bar before the wall, then doubles into the peak.
- **VO cut:** the beat ducks up to 9 dB and the effects up to 4 dB under the voice.
- **Loudness:** both cuts are normalised to -14 LUFS, -1 dBTP.

## What is real and what is illustrative

- **Real:**
  - The 16 photos (supplied by Outtakes).
  - The brand.
  - "Team shoots from S$35" (supplied by Outtakes, December 2026).
  - PayNow and the "pay once they accept" flow, from the live site.
  - The URL, and "Sign-ups are free".
- **Illustrative:**
  - The camera roll.
  - The photographer names (Aaron T., Nur H., Marcus L.) and their other package prices.
  - The January 2027 dates.
  - The Thunder FC group chat.
- **Not paired:** no real photographer's name is attached to any photo.
- **AI label:** the `vo` cut needs Instagram's AI label (AI voice). The `sfx` cut does not.

## Commands

```bash
npm install
npx remotion studio                       # preview and scrub
node scripts/stills.mjs 0,4.6,10.6        # review stills at given seconds (both formats)
python3 scripts/mix.py                    # rebuild both mixes
bash scripts/export.sh                    # render 120 fps picture, mux both mixes, make 60 fps copies
```

Exports go to `out/final/`:

- `outtakes-book-16x9-{vo,sfx}-{120,60}fps.mp4`
- `outtakes-book-9x16-{vo,sfx}-{120,60}fps.mp4`

On a machine without Remotion's own Chrome, set `REMOTION_CHROME` to a headless Chrome binary.

To change a timing, edit `src/timeline.json`. All values are in seconds, and picture and sound both follow it.
