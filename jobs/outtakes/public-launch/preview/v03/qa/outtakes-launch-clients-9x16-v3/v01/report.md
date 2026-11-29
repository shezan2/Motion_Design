# QA v01: outtakes-launch-clients-9x16-v3.mp4

**0 FAIL · 4 WARN · 19 PASS** — platform `reels`, 1080x1920 @ 30.000 fps, 30.00 s; checked in 70.0 s.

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
| sound | integrated loudness | **WARN** | -15.1 LUFS | -14 ±1 LUFS | measured |  |  |
| sound | true peak | PASS | -1.8 dBTP | <= -1.0 dBTP | measured |  |  |
| sound | loudness range | info | 5.5 LU | short-form usually 4-9 LU | measured |  |  |
| sound | dead silence >= 0.6 s (inside) | PASS | none | none unless intended | measured | `musik-bricht-am-ende-ab` |  |
| sound | ending fades out | PASS | last 50 ms -180.0 dBFS (1 s before -23.1) | fade to < -35 dBFS | measured | `musik-bricht-am-ende-ab` |  |
| picture | black at the start | PASS | none | first frame has content | measured |  |  |
| picture | black frames inside | PASS | none | none unless a dip is intended | measured |  |  |
| picture | frozen picture >= 0.5 s | **WARN** | (7.4, 7.9) | none unless a deliberate hold | measured | `stillstand-und-luecken-an-der-naht` |  |
| picture | single-frame flashes/glitches | PASS | none | none | measured |  |  |
| picture | white flashes | PASS | none | accent flashes stay under ~60 % opacity | measured | `weissblitz-zu-hart` |  |
| edit | hard cuts | info | 2 (4.0/min) |  | measured |  | 15.367, 15.5 |
| motion | smoothness on the render | **WARN** | start-jump x4 @ 7.133, 8.8, 15.533, 27.133; velocity-jump x5 @ 8.433, 8.7, 13.9, 13.933, 26.9; end-snap x1 @ 13.967; still x1 @ 24.5; camera-overshoot x2 @ 24.833, 24.833 | 0 findings | measured | `geschwindigkeitssprung-an-rampen-naht / stillstand-und-luecken-an-der-naht` |  |
| hook | visual change in the first 1.5 s | PASS | first change at 0.03 s | <= 0.5 s (the first frames decide the scroll) | measured |  |  |
| hook | share of the first 1.5 s with visible change | PASS | 100% | >= 60 % | measured |  |  |
| hook | hook content (words, promise, first image) | info |  |  | needs-human |  |  |
| layout | text/graphics in reels deadzones | **WARN** | 5/60 sampled frames (9.25, 9.75, 10.75, 11.75, 20.75 s) | 0 frames | estimated | `grafik-in-plattform-deadzone` | see safezones.jpg |
| captions | caption contrast vs real background | skip | no caption boxes given (--captions) |  | measured |  |  |
| captions | caption words match the script | info |  |  | needs-human |  |  |
| delivery | rights of every third-party asset (footage, music, fonts) | info |  |  | needs-human |  |  |
| delivery | watch once with sound, full length | info |  |  | needs-human |  |  |

Pictures: `sheet.jpg` (timestamps, red = smoothness finding), `profile.png` (speed per frame), `safezones.jpg` (only when something was found).
