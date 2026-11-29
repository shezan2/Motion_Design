# QA v01: outtakes-launch-clients-9x16-v7.mp4

**0 FAIL · 3 WARN · 19 PASS** — platform `reels`, 1080x1920 @ 30.000 fps, 38.53 s; checked in 81.7 s.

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
| specs | length within reels limit | PASS | 38.53 s | <= 180 s | estimated |  | platform limits change; check the current rule |
| specs | duration vs plan | skip | 38.533 s | no plan given (--plan-duration, beats duration_s or brief) | measured |  |  |
| sound | integrated loudness | PASS | -14.4 LUFS | -14 ±1 LUFS | measured |  |  |
| sound | true peak | PASS | -1.5 dBTP | <= -1.0 dBTP | measured |  |  |
| sound | loudness range | info | 5.9 LU | short-form usually 4-9 LU | measured |  |  |
| sound | dead silence >= 0.6 s (inside) | PASS | none | none unless intended | measured | `musik-bricht-am-ende-ab` |  |
| sound | ending fades out | PASS | last 50 ms -180.0 dBFS (1 s before -37.0) | fade to < -35 dBFS | measured | `musik-bricht-am-ende-ab` |  |
| picture | black at the start | PASS | none | first frame has content | measured |  |  |
| picture | black frames inside | PASS | none | none unless a dip is intended | measured |  |  |
| picture | frozen picture >= 0.5 s | **WARN** | (22.4, 22.9) | none unless a deliberate hold | measured | `stillstand-und-luecken-an-der-naht` |  |
| picture | single-frame flashes/glitches | PASS | none | none | measured |  |  |
| picture | white flashes | info | (5.2, -3.0) | accent flashes stay under ~60 % opacity | measured | `weissblitz-zu-hart` |  |
| edit | hard cuts | info | 5 (7.8/min) |  | measured |  | 5.267, 5.467, 7.133, 21.167, 21.333 |
| motion | smoothness on the render | **WARN** | start-jump x10 @ 0.033, 3.067, 3.6, 5.5, 11.567, 11.933; end-snap x2 @ 3.0, 11.867; velocity-jump x5 @ 3.933, 7.6, 11.833, 26.167, 35.767; camera-overshoot x2 @ 21.333, 32.6 | 0 findings | measured | `geschwindigkeitssprung-an-rampen-naht / stillstand-und-luecken-an-der-naht` |  |
| hook | visual change in the first 1.5 s | PASS | first change at 0.03 s | <= 0.5 s (the first frames decide the scroll) | measured |  |  |
| hook | share of the first 1.5 s with visible change | PASS | 100% | >= 60 % | measured |  |  |
| hook | hook content (words, promise, first image) | info |  |  | needs-human |  |  |
| layout | text/graphics in reels deadzones | **WARN** | 6/60 sampled frames (2.82, 7.31, 12.45, 13.09, 13.74, 34.93 s) | 0 frames | estimated | `grafik-in-plattform-deadzone` | see safezones.jpg |
| captions | caption contrast vs real background | skip | no caption boxes given (--captions) |  | measured |  |  |
| captions | caption words match the script | info |  |  | needs-human |  |  |
| delivery | rights of every third-party asset (footage, music, fonts) | info |  |  | needs-human |  |  |
| delivery | watch once with sound, full length | info |  |  | needs-human |  |  |

Pictures: `sheet.jpg` (timestamps, red = smoothness finding), `profile.png` (speed per frame), `safezones.jpg` (only when something was found).
