# Voiceover prompt: How to book on Outtakes, in 4 steps (optional VO version)

Timed to the final picture (19.8 s). The sound-effects version stays as it is for ads (L0004); the VO version is its own
cut. Voice (L0011): a warm feminine voice or a deep male voice, neutral accent (not Singaporean), one clean take, no
background noise; test one line before the full take. The words echo the on-screen text (the hook line is the title).

## Lines and where they start

| Starts at | Picture | Line |
|---|---|---|
| 0.1 s | the title builds | Book a sports photographer in four steps. |
| 2.8 s | step 1: home page, then the list | One, find your photographer by sport and price. |
| 6.1 s | step 2: profile and free dates | Two, check their profile: their photos and free dates. |
| 9.8 s | step 3: order sheet, date, venue | Three, pick a package and a date, then add the venue. |
| 13.9 s | step 4: checkout, terms, Pay | Four, pay securely. It's held until you get your photos. |
| 17.7 s | the OUTTAKES end card | Book yours at outtakes dot S G. |

About 52 words in 19.5 s (2.7 words a second): upbeat, not rushed. The VO cut runs about 0.6 s longer at the end so the
last line finishes before the final silence; the beat drop sits under it, ducked.

## Paste-ready (ElevenLabs, Multilingual v2, one take)

```
Book a sports photographer in four steps. <break time="0.5s" />
One, find your photographer by sport and price. <break time="0.6s" />
Two, check their profile: their photos and free dates. <break time="0.6s" />
Three, pick a package and a date, then add the venue. <break time="0.5s" />
Four, pay securely. It's held until you get your photos. <break time="0.4s" />
Book yours at outtakes dot S G.
```

Settings: stability about 50 %, similarity about 75 %, style about 15 %, speaker boost on, speed 1.05; high-quality
output (44.1 or 48 kHz). With Eleven v3 the break tags are not used: put the pauses in as "..." or a line break.
Say "outtakes" as "out-takes" and "S G" as the letters.

## Voice design prompt (only if you want a new voice)

Feminine:
```
A warm, friendly woman in her late twenties with a neutral international English accent. Upbeat and clear, smiling
while she talks, like a friend showing you how an app works. Medium-fast pace, crisp consonants, no vocal fry, no
breathiness. Clean studio recording, no background noise.
```

Masculine:
```
A deep, relaxed man in his early thirties with a neutral international English accent. Warm and confident, calm
energy, clear diction, medium-fast pace. Clean studio recording, no background noise.
```

## Fitting the take (when it arrives)

One continuous take, never cut into words (pauses are set in the text and re-generated if a line lands late). Line
starts are measured acoustically and compared with the table; no room tone under the voice (L0011); the effects duck
under speech; loudness -14 LUFS, -1.5 dBTP; captions from the take.
