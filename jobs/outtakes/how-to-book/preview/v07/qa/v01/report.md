# QA v01: outtakes-how-to-book-9x16-v2-vo.mp4

**0 FAIL · 3 WARN · 20 PASS** — platform `reels`, 1080x1920 @ 30.000 fps, 22.17 s; checked in 63.2 s.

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
| specs | length within reels limit | PASS | 22.17 s | <= 180 s | estimated |  | platform limits change; check the current rule |
| specs | duration vs plan | PASS | 22.167 s (-0.000) | 22.167 s from --plan-duration | measured |  |  |
| sound | integrated loudness | PASS | -14.3 LUFS | -14 ±1 LUFS | measured |  |  |
| sound | true peak | PASS | -2.5 dBTP | <= -1.0 dBTP | measured |  |  |
| sound | loudness range | info | 2.5 LU | short-form usually 4-9 LU | measured |  |  |
| sound | dead silence >= 0.6 s (inside) | PASS | none | none unless intended | measured | `musik-bricht-am-ende-ab` |  |
| sound | ending fades out | PASS | last 50 ms -180.0 dBFS (1 s before -21.1) | fade to < -35 dBFS | measured | `musik-bricht-am-ende-ab` |  |
| picture | black at the start | PASS | none | first frame has content | measured |  |  |
| picture | black frames inside | PASS | none | none unless a dip is intended | measured |  |  |
| picture | frozen picture >= 0.5 s | **WARN** | (21.37, 21.87) | none unless a deliberate hold | measured | `stillstand-und-luecken-an-der-naht` |  |
| picture | single-frame flashes/glitches | PASS | none | none | measured |  |  |
| picture | white flashes | info | (19.033, 0.0) | accent flashes stay under ~60 % opacity | measured | `weissblitz-zu-hart` |  |
| edit | hard cuts | info | 4 (10.8/min) |  | measured |  | 4.1, 6.767, 14.767, 19.067 |
| motion | smoothness on the render | **WARN** | velocity-jump x4 @ 7.933, 9.8, 11.2, 11.233; end-snap x4 @ 13.133, 16.0, 19.533, 19.733; start-jump x3 @ 16.133, 19.133, 19.567; still x1 @ 21.9 | 0 findings | measured | `geschwindigkeitssprung-an-rampen-naht / stillstand-und-luecken-an-der-naht` |  |
| hook | visual change in the first 1.5 s | PASS | first change at 0.03 s | <= 0.5 s (the first frames decide the scroll) | measured |  |  |
| hook | share of the first 1.5 s with visible change | PASS | 100% | >= 60 % | measured |  |  |
| hook | hook content (words, promise, first image) | info |  |  | needs-human |  |  |
| layout | text/graphics in reels deadzones | **WARN** | 5/44 sampled frames (4.75, 5.25, 5.75, 6.25, 7.25 s) | 0 frames | estimated | `grafik-in-plattform-deadzone` | see safezones.jpg |
| captions | caption contrast vs real background | skip | no caption boxes given (--captions) |  | measured |  |  |
| captions | caption words match the script | info |  |  | needs-human |  |  |
| delivery | rights of every third-party asset (footage, music, fonts) | info |  |  | needs-human |  |  |
| delivery | watch once with sound, full length | info |  |  | needs-human |  |  |

Pictures: `sheet.jpg` (timestamps, red = smoothness finding), `profile.png` (speed per frame), `safezones.jpg` (only when something was found).
