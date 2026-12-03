# QA v01: outtakes-telegram-bot-9x16-v1.mp4

**0 FAIL · 5 WARN · 19 PASS** — platform `reels`, 1080x1920 @ 30.000 fps, 16.93 s; checked in 37.9 s.

A FAIL blocks "done" until the user accepts it. *measured* = number from the file, *estimated* = heuristic (confirm on the picture), *needs-human* = cannot be measured.

| group | item | status | value | target | basis | library negative | note |
|---|---|---|---|---|---|---|---|
| specs | video codec | PASS | h264 | h264 (or hevc) | measured |  |  |
| specs | pixel format | PASS | yuv420p | yuv420p (8-bit 4:2:0 plays everywhere) | measured |  |  |
| specs | resolution (displayed) | PASS | 1080x1920 | 1080x1920 (9:16) | measured |  |  |
| specs | rotation metadata | PASS | 0 | 0 (players/platforms disagree on rotated files) | measured |  |  |
| specs | frame rate | PASS | 30.000 | constant 24/25/30/50/60 | measured |  |  |
| specs | faststart (moov before mdat) | PASS | True | true | measured |  |  |
| specs | audio stream | PASS | aac 48000 Hz 2 ch |  | measured |  |  |
| specs | audio sample rate | PASS | 48000 | 48000 or 44100 | measured |  |  |
| specs | A/V length delta | PASS | 0.000 s | <= 0.05 s | measured |  |  |
| specs | length within reels limit | PASS | 16.93 s | <= 180 s | estimated |  | platform limits change; check the current rule |
| specs | duration vs plan | PASS | 16.933 s (+0.000) | 16.933 s from --plan-duration | measured |  |  |
| sound | integrated loudness | PASS | -14.5 LUFS | -14 ±1 LUFS | measured |  |  |
| sound | true peak | PASS | -2.4 dBTP | <= -1.0 dBTP | measured |  |  |
| sound | loudness range | info | 10.1 LU | short-form usually 4-9 LU | measured |  |  |
| sound | dead silence >= 0.6 s (inside) | **WARN** | (0.63, 2.68), (4.35, 5.47), (13.29, 14.58) | none unless intended | measured | `musik-bricht-am-ende-ab` |  |
| sound | ending fades out | PASS | last 50 ms -180.0 dBFS (1 s before -23.1) | fade to < -35 dBFS | measured | `musik-bricht-am-ende-ab` |  |
| picture | black at the start | PASS | none | first frame has content | measured |  |  |
| picture | black frames inside | PASS | none | none unless a dip is intended | measured |  |  |
| picture | frozen picture >= 0.5 s | **WARN** | (8.37, 8.9) | none unless a deliberate hold | measured | `stillstand-und-luecken-an-der-naht` |  |
| picture | single-frame flashes/glitches | PASS | none | none | measured |  |  |
| picture | white flashes | info | (14.7, -0.0) | accent flashes stay under ~60 % opacity | measured | `weissblitz-zu-hart` |  |
| edit | hard cuts | info | 7 (24.8/min) |  | measured |  | 5.567, 6.633, 6.8, 8.133, 8.333, 8.967, 14.733 |
| motion | smoothness on the render | **WARN** | velocity-jump x5 @ 5.833, 10.233, 10.967, 11.9, 11.967; start-jump x3 @ 6.667, 8.367, 14.8 | 0 findings | measured | `geschwindigkeitssprung-an-rampen-naht / stillstand-und-luecken-an-der-naht` |  |
| hook | visual change in the first 1.5 s | PASS | first change at 0.03 s | <= 0.5 s (the first frames decide the scroll) | measured |  |  |
| hook | share of the first 1.5 s with visible change | PASS | 100% | >= 60 % | measured |  |  |
| hook | hook content (words, promise, first image) | info |  |  | needs-human |  |  |
| edit | beats with a visual event within 3 frames | **WARN** | 11/13 | every beat lands on something | measured |  | step1@2.867s -8f; check@11.733s -9f |
| layout | text/graphics in reels deadzones | **WARN** | 2/34 sampled frames (5.75, 6.25 s) | 0 frames | estimated | `grafik-in-plattform-deadzone` | see safezones.jpg |
| captions | caption contrast vs real background | skip | no caption boxes given (--captions) |  | measured |  |  |
| captions | caption words match the script | info |  |  | needs-human |  |  |
| delivery | rights of every third-party asset (footage, music, fonts) | info |  |  | needs-human |  |  |
| delivery | watch once with sound, full length | info |  |  | needs-human |  |  |

Pictures: `sheet.jpg` (timestamps, red = smoothness finding), `profile.png` (speed per frame), `safezones.jpg` (only when something was found).
