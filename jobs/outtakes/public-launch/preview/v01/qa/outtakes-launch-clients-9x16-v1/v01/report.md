# QA v01: outtakes-launch-clients-9x16-v1.mp4

**0 FAIL · 4 WARN · 19 PASS** — platform `reels`, 1080x1920 @ 30.000 fps, 30.00 s; checked in 70.5 s.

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
| specs | length within reels limit | PASS | 30.00 s | <= 180 s | estimated |  | platform limits change; check the current rule |
| specs | duration vs plan | skip | 30.000 s | no plan given (--plan-duration, beats duration_s or brief) | measured |  |  |
| sound | integrated loudness | **WARN** | -15.2 LUFS | -14 ±1 LUFS | measured |  |  |
| sound | true peak | PASS | -1.8 dBTP | <= -1.0 dBTP | measured |  |  |
| sound | loudness range | info | 6.3 LU | short-form usually 4-9 LU | measured |  |  |
| sound | dead silence >= 0.6 s (inside) | PASS | none | none unless intended | measured | `musik-bricht-am-ende-ab` |  |
| sound | ending fades out | PASS | last 50 ms -180.0 dBFS (1 s before -25.3) | fade to < -35 dBFS | measured | `musik-bricht-am-ende-ab` |  |
| picture | black at the start | PASS | none | first frame has content | measured |  |  |
| picture | black frames inside | PASS | none | none unless a dip is intended | measured |  |  |
| picture | frozen picture >= 0.5 s | **WARN** | (7.1, 8.3), (28.2, 29.0), (29.0, 29.8) | none unless a deliberate hold | measured | `stillstand-und-luecken-an-der-naht` |  |
| picture | single-frame flashes/glitches | PASS | none | none | measured |  |  |
| picture | white flashes | PASS | none | accent flashes stay under ~60 % opacity | measured | `weissblitz-zu-hart` |  |
| edit | hard cuts | info | 2 (4.0/min) |  | measured |  | 15.367, 15.567 |
| motion | smoothness on the render | **WARN** | still x1 @ 7.567; velocity-jump x3 @ 8.433, 8.7, 26.833; end-snap x2 @ 8.733, 20.2; start-jump x5 @ 8.8, 15.6, 17.733, 19.967, 27.133; camera-overshoot x3 @ 15.567, 24.6, 24.633 | 0 findings | measured | `geschwindigkeitssprung-an-rampen-naht / stillstand-und-luecken-an-der-naht` |  |
| hook | visual change in the first 1.5 s | PASS | first change at 0.03 s | <= 0.5 s (the first frames decide the scroll) | measured |  |  |
| hook | share of the first 1.5 s with visible change | PASS | 100% | >= 60 % | measured |  |  |
| hook | hook content (words, promise, first image) | info |  |  | needs-human |  |  |
| layout | text/graphics in reels deadzones | **WARN** | 21/60 sampled frames (9.25, 9.75, 10.75, 11.75, 12.75, 13.25, 13.75, 14.25 s) | 0 frames | estimated | `grafik-in-plattform-deadzone` | see safezones.jpg |
| captions | caption contrast vs real background | skip | no caption boxes given (--captions) |  | measured |  |  |
| captions | caption words match the script | info |  |  | needs-human |  |  |
| delivery | rights of every third-party asset (footage, music, fonts) | info |  |  | needs-human |  |  |
| delivery | watch once with sound, full length | info |  |  | needs-human |  |  |

Pictures: `sheet.jpg` (timestamps, red = smoothness finding), `profile.png` (speed per frame), `safezones.jpg` (only when something was found).
