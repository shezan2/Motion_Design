# CredShields explainer (30 s)

A 30-second motion-design explainer for **[CredShields](https://credshields.com)**: who they are and what they do. 9:16 master (1080×1920, 30 fps) plus a re-composed 16:9 cut (1920×1080). Sound effects only, no music, no voiceover.

| File | What |
| --- | --- |
| `final/credshields-explainer-9x16.mp4` | Reels / TikTok / Shorts / X master |
| `final/credshields-explainer-16x9.mp4` | LinkedIn / YouTube / website cut (laid out for the wide frame, not cropped) |
| `final/cover-9x16.jpg`, `final/cover-16x9.jpg` | covers |
| `html/film.html` | the whole film: one deterministic HTML/SVG page, every frame a pure function of time (`?fmt=land` for 16:9) |
| `edit/` | brief, brand sheet, idea, beat sheet (`storyboard.json`), SFX cue table and mixer |

## The film, beat by beat

| Time | Beat | On screen |
| --- | --- | --- |
| 0.0–2.8 | Hook | Deploy chips stream past at full speed. **"You ship faster than ever."** |
| 2.8–5.0 | Threat | Red probes latch onto the pipeline, the light turns red. **"So do attackers."** |
| 5.0–8.4 | Noise | A wall of "maybe" findings (reentrancy? IDOR? SSRF?…). **"Scanners flag what might break."** |
| 8.4–11.0 | Turn | A lime arc sweeps the wall: the noise drops away, three findings stay, marked *exploitable*. **"CredShields proves what's real."** |
| 11.0–16.5 | Product | The CredShields One terminal (copy from their site): recon → attack → validate → report. **"AI agents attack like pentesters."** |
| 16.5–20.6 | Proof | The *3 exploited* line grows into a finding card: CRITICAL, VALIDATED, steps ticked, **"Retest: patch verified"**. **"Proof, not possibility." / "Verified by human experts."** |
| 20.6–24.0 | Scope | The card's tick flies out and becomes the tick of the CredShields mark, which builds around it. **"Audits for smart contracts / dApps & protocols / web & mobile apps / APIs & cloud"** |
| 24.0–27.3 | Numbers | **200+** security audits completed · **$10B+** in value protected |
| 27.3–30.0 | Payoff | The mark settles into the official lockup; **Book a security audit** · credshields.com |

**The idea:** the CredShields mark is a shield of arcs that ends in a check tick. The film runs on that tick: scanners give *maybes*, CredShields gives a tick (validated, verified), and the last tick *is* the logo.

## Facts and sources (please have CredShields confirm before publishing)
All copy comes from CredShields' own pages, captured 5 Dec 2026:
- "AI-led Security Audits & Pentesting", "Proof, not possibility", "Verified by world-class human pentesters", the `cs-one pentest` terminal demo and the "paid membership bypass" example: credshields.com.
- **200+ audits completed** and **$10B+ value protected**: credshields.com homepage stats.
- Colours (#78FF04, #38FF7E, #D8FEE5, #030A06) and logo files: credshields.com/brand-guidelines. The logo is the official SVG, revealed with masks, never redrawn or recoloured.
- `app.acme.io` and the finding are the illustrative demo values CredShields itself uses on its site.

## Type, sound, licences
- Headlines: Bricolage Grotesque (the live site's display face). UI/terminal: IBM Plex Mono (the site's token font). Both SIL OFL 1.1, files in `html/fonts/`. The brand guide lists Open Sans as the document face; swap is one line in `film.html` if preferred.
- SFX: 25 CC0 sounds (Kenney + CC0 Freesound) in `edit/sfx/`, placed by `edit/cues.json`, mastered to −14 LUFS / −1.5 dBTP. A barely audible room tone keeps the SFX-only mix from dropping to digital silence.

## Rebuild
```bash
cd html && npm install                    # fonts (fontsource); Playwright + Chromium + ffmpeg must be present
./par.sh ../out/silent-9x16.mp4 port 4    # render 9:16 in 4 parallel chunks
./par.sh ../out/silent-16x9.mp4 land 4    # render 16:9
python3 ../edit/sfx_mix.py ../edit/cues.json ../out/sfx.wav
node stills.mjs /tmp/stills 0,9.1,19.8,29.5 [--fmt land]   # contact sheet of pinned frames
```
All timings live in the `T` table at the top of `film.html`; a retime is one edit.
