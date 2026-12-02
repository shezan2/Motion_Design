# Founders Genie / overview film / v2

**Idea:** the navy block of their own logo is the founder's startup, alone in the dark under a cloud of questions. The questions converge into it, the lime bars and arc wrap it, and the logo's light turns night into day. The logo's two bars then open into the six areas of help and close back into the logo. Every carrier is a piece of their mark, so a competitor's logo would not fit.

**Beats (40.7 s, 30 fps, 9:16):**
1. 0.0-3.6 s: "Building a startup? So many *questions.*" The founder's overload.
2. 3.6-8.6 s: "Whether you're validating an idea / finding customers / building the MVP / raising capital." Every stage has its questions; the matching chips light up.
3. 8.6-13.5 s: questions converge, logo assembles, bloom to light, "Founders Genie / Practical, 1:1 startup advisory." Who they are.
4. 13.5-17.6 s: "We connect founders with *experienced* professionals." Founder tile + expert tile, 1:1, practical guidance, hands-on support. The model.
5. 17.6-34.3 s: the six areas open one by one (2.4 s each) with their real sub-services. What they do.
6. 34.3-37.5 s: "Practical advice. *Actionable outcomes.*" The promise.
7. 37.5-40.7 s: the logo resolves from the bars, "For founders at every stage.", "Message us on LinkedIn".

**Real:** all copy about the company, the six areas and their sub-services, the tagline, "founders at every stage", colours sampled from the logo. Source: the LinkedIn About page screenshots.
**Illustrative:** the founder questions in the hook (written from their service list), the founder/expert tiles. **Rebuilt:** the logo mark (vector trace of a ~140 px screenshot crop) and the wordmark (set in Poppins SemiBold). Swap both for the original files before this goes public.
**Assumed:** the CTA "Message us on LinkedIn" (no website was given or reachable).

**Music:** synthesised in `tools/sound.py` (pad, pluck arpeggio, soft pulse, 100 BPM), original and licence-free. A placeholder for a licensed track if the client wants one. **SFX:** CC0 (Kenney / Freesound CC0 via the skill's bundled kit), cue list in `edit/cues.json`. **Voice:** none.

**look.py (v2):** length 40.73 s, G0 PASS, G2 PASS, end hold alive (camera push, 0.13 s unchanged), G3 "final shot 74 %" is an artefact of the one-take film (1 detected cut), -13.8 LUFS, -1.8 dBTP, sound covers 100 %, the one cut lands on its hit. Motion mean 1.7/255 (calm, light grounds; below the human band, as on Outtakes).
**preview.py + project.py show:** 21 smoothness findings, each checked on per-frame difference and accepted with a reason (fast landings by design, objects absorbed at speed); 2 real faults found and fixed (4-frame dead gap before the bars, block dropping through the bars).

**Still to improve:** the original logo/wordmark files; a licensed music track if wanted; 16:9 and 4:5 re-compositions; a voiceover version (script not written yet).

---

# v3-vo: Hope voiceover, no music (46.0 s)

- **Take:** ElevenLabs "Hope - Smooth talker" (eleven v4), `edit/vo/hope-take1.mp3`, 21 phrases. Lines identified offline with PocketSphinx (Whisper models were not downloadable here), each level-matched (the take came in at -33.6 LUFS).
- **Picture retimed to the voice** (the `T` table in `html/index.html`): keyword swaps sit on their phrases (3.9 / 5.6 / 6.8 / 8.2 s), the logo lockup holds through "Founders Genie. Practical, one-on-one startup advisory.", each area card opens 0.3 s before its name is heard, the CTA lands before "Message us on LinkedIn". The film grows from 40.7 s to 46.0 s.
- **Mix:** voice + CC0 SFX only, no music. SFX ducked 17 dB under speech (clamped 150 ms before each word); the voice sits at least 11.2 dB above the effects on every line. A soft shimmer rings from the last word to the end. -14.3 LUFS, -1.8 dBTP, sound covers 100 %.
- **Captions:** `final/founders-genie-overview-9x16.srt` (17 cues). Not burned in: the film's own type already carries the same words.
- **Checks:** look.py G0/G2 PASS, no audio flags; the one cut lands on its hit; SFX sync: every measurable cue within ±1.5 f; show gate passed with 30 findings accepted (the same moves checked frame by frame on v2, retimed).
