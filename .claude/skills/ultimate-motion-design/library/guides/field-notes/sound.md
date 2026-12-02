# Field notes — Sound and mix

Measured on real productions. Knowledge, not rules: a measured reference or the user's wish wins.

## Mix
- [value] Music gain doesn't transfer between beds: two beds measured 5.0 LU apart (−10.6 vs −15.6 LUFS), so the same gain put the second 5 LU too low. Set gain per bed: gain_dB = (voice LUFS − target gap) − bed LUFS (one approved build used a 17 ± 1.5 LU gap), then measure bed vs voice on the render. Choose beds by loudness range: 1–3 LU LRA sits steadily under voice, 10–18 LU (orchestral) swells; start on a detected downbeat.
- [value] SFX gain by function (relative to an untouched voice spine): entrance on a flash ≈ −25 dB, event on a word ≈ −27 dB, texture under running motion ≈ −31 dB; music bed ≈ 17 LU under the voice. Verify in a speech pause: bed around −40 dB vs −70 dB room tone = audible but 18 dB under speech. Normalising the voice (loudnorm I=−16) before adding music cost 6 dB of peak limiting — keep the spine 1:1 and set everything relative.
- [value] A foreign cold open before the voice must be level-matched: measured −30.5 LUFS vs −21.4 voice (9.1 LU) — without static gain the opening is thin and the presenter slams in; re-check true peak afterwards. In storytelling with loud original-audio moments set those segment volumes low from the start (a mix landed at −12.7 LUFS and needed a global trim).
- [value] Music bed level is measured, not copied: target ~16–17 LU below the voice, ~9 LU below in speech pauses (sidechain ~8 dB reduction). Guessed −18/−30 dB gave 22.7–23.7 LU below — practically inaudible. Measure both with `loudnorm=print_format=summary`.
- [technique] High-dynamics tracks (LRA ~18: quiet intro, drop, break, drop): splice the bed into two parts with the seam in a quiet bar (both sides ~−26 dB) so each drop lands on a key cut — one continuous window can leave the punchline on the break.
- [value] Measure level per section and per stem before the limiter — a first synthesized mix had drums 16 dB over the music, which the limiter only hides. Mixed sources (call recording vs lav) differed 4.5 LU: apply a static gain to the quieter spine before the global loudness pass.

## Audio latency
- [method] Measuring SFX latency: compare picture cut and sound onset inside the SAME rendered file (frame difference for picture; difference against a render without SFX for sound) — never against an assumed frame. In a burst of SFX only the first hit is a clean measuring point (later ones measure the previous tail). Ruled out as causes: MP3 encoder delay, file pre-roll (explained 23 of 66 ms).

## Where sounds come from (in this order)
- [method] Commercial SFX pack files often hold several hits with run-up: plot the envelope in 0.05 s steps, cut ONE hit, normalise peak to −3 dBFS, fade 6 ms in / 60 ms out — then re-measure once, the fade can move the peak (one file ended 2.4 dB off the rest).
- [method] Finding which SFX files a user's finished edits use: normalised cross-correlation of each library file's first ~0.6 s against the finished example videos; trim the identified file's lead-in silence (e.g. 0.12 s).

## Sync check on the render (before the user hears it)
- [method] Proving a music bed was removed: integrated loudness says nothing (bed ~15 LU under voice). Measure in the longest speech pause: before −25.6 dB, r = 0.994 vs the track; after −57.4 dB, r = 0.007. Subtracting old − α·new fails when the two versions went through differently set limiters (r = 0.48). Subtracting two variants' tracks from the SAME pipeline isolates the music (−39.4 dB, 15 dB under programme); a smooth residual proves the SFX are identical.
