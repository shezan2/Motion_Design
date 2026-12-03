# QA v01: outtakes-telegram-bot-9x16-v1-vo.mp4

**0 FAIL · 4 WARN · 20 PASS** — platform `reels`, 1080x1920 @ 30.000 fps, 23.87 s; checked in 48.3 s.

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
| specs | A/V length delta | PASS | 0.001 s | <= 0.05 s | measured |  |  |
| specs | length within reels limit | PASS | 23.87 s | <= 180 s | estimated |  | platform limits change; check the current rule |
| specs | duration vs plan | PASS | 23.867 s (-0.000) | 23.867 s from --plan-duration | measured |  |  |
| sound | integrated loudness | PASS | -14.4 LUFS | -14 ±1 LUFS | measured |  |  |
| sound | true peak | PASS | -2.4 dBTP | <= -1.0 dBTP | measured |  |  |
| sound | loudness range | info | 2.4 LU | short-form usually 4-9 LU | measured |  |  |
| sound | dead silence >= 0.6 s (inside) | PASS | none | none unless intended | measured | `musik-bricht-am-ende-ab` |  |
| sound | ending fades out | PASS | last 50 ms -180.0 dBFS (1 s before -22.4) | fade to < -35 dBFS | measured | `musik-bricht-am-ende-ab` |  |
| picture | black at the start | PASS | none | first frame has content | measured |  |  |
| picture | black frames inside | PASS | none | none unless a dip is intended | measured |  |  |
| picture | frozen picture >= 0.5 s | **WARN** | (6.93, 7.43), (7.77, 8.3), (10.5, 11.03), (22.87, 23.4) | none unless a deliberate hold | measured | `stillstand-und-luecken-an-der-naht` |  |
| picture | single-frame flashes/glitches | PASS | none | none | measured |  |  |
| picture | white flashes | info | (20.9, -0.0) | accent flashes stay under ~60 % opacity | measured | `weissblitz-zu-hart` |  |
| edit | hard cuts | info | 7 (17.6/min) |  | measured |  | 6.9, 9.033, 9.2, 10.267, 10.467, 11.033, 20.933 |
| motion | smoothness on the render | **WARN** | velocity-jump x4 @ 7.667, 11.9, 15.233, 16.2; start-jump x3 @ 9.067, 10.5, 21.0 | 0 findings | measured | `geschwindigkeitssprung-an-rampen-naht / stillstand-und-luecken-an-der-naht` |  |
| hook | visual change in the first 1.5 s | PASS | first change at 0.03 s | <= 0.5 s (the first frames decide the scroll) | measured |  |  |
| hook | share of the first 1.5 s with visible change | PASS | 100% | >= 60 % | measured |  |  |
| hook | hook content (words, promise, first image) | info |  |  | needs-human |  |  |
| edit | beats with a visual event within 3 frames | **WARN** | 9/13 | every beat lands on something | measured |  | step1@3.133s -8f; step2@7.333s +4f; step3@11.633s +4f; check@15.867s -5f |
| layout | text/graphics in reels deadzones | **WARN** | 4/48 sampled frames (7.25, 7.75, 8.25, 8.75 s) | 0 frames | estimated | `grafik-in-plattform-deadzone` | see safezones.jpg |
| captions | caption contrast vs real background | skip | no caption boxes given (--captions) |  | measured |  |  |
| captions | caption words match the script | info |  |  | needs-human |  |  |
| delivery | rights of every third-party asset (footage, music, fonts) | info |  |  | needs-human |  |  |
| delivery | watch once with sound, full length | info |  |  | needs-human |  |  |

Pictures: `sheet.jpg` (timestamps, red = smoothness finding), `profile.png` (speed per frame), `safezones.jpg` (only when something was found).
