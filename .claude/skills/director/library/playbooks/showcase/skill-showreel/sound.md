# Sound: Skill Showreel

Stand Final v14 = **Sound v6** (`plan/sfx.json`, Kopie `code/plan/sfx_final_v6.json`): das v4-Gerüst (103 Cues, Timing
und Whooshes) mit Pops/Klicks/Pings/Chimes aus Nutzer-CapCut-Pack. Keine Audiodatei liegt in der Bibliothek; die
ElevenLabs-Sounds lassen sich mit den Prompts unten neu erzeugen.

## 1. Sprache: welcher Sound für welches Ereignis

`db` = Wert im Cue. Der Mixer (`sfx.py`) legt auf jeden Cue zusätzlich `MASTER_DB = +7 dB`. Basis: ElevenLabs- und
Pack-Sounds auf −1 dBFS Spitze normalisiert, die Tastatur-Aufnahme auf −20 LUFS.

| Ereignis | Sound (Datei) | db | Anker | Beispiele |
|---|---|---|---|---|
| Swipe / großes Objekt fährt seitlich durch | `el/n_whoosh_swipe.wav` | −17 (Swipe), −23 (Kacheln, Fassung v2, len 0,5 s), −15 (abgewürgt, len 0,15 s) | Spitze | „Swipe Terminal → Karte“, „Karte fliegt durch“, „P4 Monitor fährt hoch“ |
| Kamerafahrt / etwas wächst / saugt / öffnet | `el/n_whoosh_push.wav` | −20, −18 | Spitze | „Finder wächst um die ZIP“, „P3 Punkt wird Bildschirm“, „P4 Reel fällt in den Ordner“ |
| weiche Bewegung (Cursor, Einflug, Einschweben) | `el/n_whoosh_soft.wav` | −21 … −19 | Spitze | „Cursor fliegt ein“, „Terminal fährt ein“, „Input schwebt ein“ |
| Whip / schnelles Hochfliegen / Stauchen | `el/n_whoosh_whip.wav` | −20, −16 (Whip auf die Figur) | Spitze | „Wrong. fliegt hoch“, „Crew staucht zusammen“, „P3 Whip auf Nutzer“ |
| Landung / Objekt setzt sich | `el/n_thud.wav` | −22 … −18 | Einsatz | „Ordner fällt ins Terminal“, „Skill-Chip landet“, „Wrong.“, „P4 Sucher steht“ |
| Fehler / Verneinung | `el/n_error.wav` | −16, −21 | Einsatz | „rotes X“, „Durchgestrichen“, „P4 Whoosh gelöscht“ |
| Papier | `el/n_paper_slide.wav` | −17 | Spitze | „P4 Drehbuch steigt“, „P4 Seite rutscht“ |
| Farbflut / Endkarte steigt | `el/n_swell.wav` | −16, −19 | Spitze | „P4 Gefühl flutet“, „P4 Endkarte steigt“ |
| Klick / Doppelklick / Punch / Enter | `pack/click_a/b/c.wav` (rotieren) | −25 … −19 | Einsatz | „Klick Download“, „Doppelklick 1/2“, „Punch using“ |
| Objekt erscheint / poppt | `pack/pop_a/b/c.wav`, `pack/blip_up.wav`, `pack/bloop.wav` (rotieren) | −28 … −20 | Einsatz | „Button wird ZIP“, „Output-Chip“, „P3 Kachel landet“, „Tag prompt“ |
| feste Charaktere | `pack/chime_a` („Your crew is ready“ −22), `pack/chime_b` („Endkarte steht“ −21), `pack/ping_a` (Glühbirne −20, Zauber-Prompts −24), `pack/ping_b` (REC an −23, Note 3 erledigt −24), `pack/bloop` (Fragezeichen −20, Claude landet −21), `pack/rise` (Prompt hebt sich −22) | | Einsatz | |
| Tippen | `lib/keyboard_typing.wav`, EIN Ausschnitt pro Tipp-Strecke | −15 | Einsatz | Terminal, Pill, Crew, Drehbuch (6 Strecken, Länge = Strecke + 6/60 s) |

Zählung im Final: 103 Cues in 51,6 s (≈2/s). 8 ElevenLabs-Dateien (51 Cues), 13 Pack-Dateien (46 Cues), 1 Tastatur (6 Cues).

## 2. Misch-Logik (`code/tools/sfx.py`, `sound_v4.py`, `sound_v6.py`, `music.py`, `build_vo.py`)

- **Zeit:** jeder Cue hängt an demselben Takt wie das Bild: `hook` (Hook-Frame, über die Umkehrung von `hookTime` in echte
  Zeit), `gp` (= hook − 84), `word` + `off` (Wortzeit aus `plan/beats.json`, n-tes Vorkommen, Groß/klein zählt) oder `real`.
- **Anker:** Standard = Einsatz (erste Stelle über −36 dB unter dem Spitzenwert wird auf das Ereignis gelegt).
  `align: "peak"` = Spitze der 10-ms-Hüllkurve (480 Samples @ 48 kHz) liegt auf dem Ereignis; für alle Whooshes, Papier, Swell.
- **Pro Cue:** optional `in` (Startversatz in der Datei) und `len`; 1 ms Einblende (48 Samples), 30 ms Ausblende; Tonhöhe seit v4 aus (`pitch: 0`).
- **Ausdünnen (v4):** Pops mindestens 40 Frames @60 auseinander, Whooshes 24 Frames; liegen zwei zu dicht, bleibt der lautere
  (der neue ersetzt den alten nur, wenn er >3 dB bzw. >2 dB lauter ist). Pops −3 dB, Whooshes −2 dB gegenüber v3.
  Blips und Ticks komplett raus. Schnelle Folgen (Fassungsstapel v2…v16) nur am Anfang und Ende vertonen.
- **Pack-Mapping (v6):** Pops rotieren durch 5 Pack-Varianten und −3 dB (Sinus-Blips stechen mehr), Klicks durch 3 und −2 dB.
- **Bus:** Summe → `alimiter limit=0.9 attack=1 release=40` statt Gesamt-Normalisierung. SFX-Spur −28,3 LUFS (v4: −28,8).
- **VO:** Abschnitte per `adelay` + `amix normalize=0`, 4 ms Einblende, 140 ms Ausblende am Abschnittsende (ElevenLabs reißt
  manche Takes im letzten Laut ab); bei s7 die letzten 60 ms mit Knackser abgeschnitten. Stimme nicht normalisiert.
- **Musik:** `loudnorm I=-24 TP=-3 LRA=11`, 5 s mehr lesen und danach auf Reel-Länge kürzen (loudnorm kappt sonst ~2,8 s),
  0,25 s Ein- und 1,8 s Ausblende; Sidechain mit der VO als Key (Tiefpass 3 kHz, ×2): threshold 0,04, ratio 2,2,
  attack 180 ms, release 1200 ms, knee 6. Ergebnis: Median ~16 dB unter der VO. Songabschnitt durchgehend, ein Takt
  (4 × 0,6977 s) auf den Eintritt in den Voxel-Raum (`skill` #5 + 2/60 s).
- **Final:** −16,6 LUFS, Spitze −2,7 dBFS.
- Ältere Relationen aus den Runden (Orientierung): Klicks ~17 dB und Swipes ~10 dB unter der Stimme (Runde 13),
  Whooshes ~4–5 dB unter der Stimme (Runde 16).

## 3. Alle Dateien im Final mit Herkunft und Lizenz

| Datei (Projekt `assets/sfx/…`) | Cues | Herkunft | Lizenz-Status | in Bibliothek |
|---|---|---|---|---|
| `el/n_whoosh_swipe.wav` | 10 | ElevenLabs `whoosh_swipe.mp3`, aufbereitet (Einsatz getrimmt, −1 dBFS) | eigene Generierung; Rechte nach ElevenLabs-Plan prüfen | nein, Prompt unten |
| `el/n_whoosh_push.wav` | 10 | ElevenLabs `whoosh_push.mp3` | wie oben | nein, Prompt unten |
| `el/n_whoosh_soft.wav` | 12 | ElevenLabs `whoosh_soft.mp3` | wie oben | nein, Prompt unten |
| `el/n_whoosh_whip.wav` | 3 | ElevenLabs `whoosh_whip.mp3` | wie oben | nein, Prompt unten |
| `el/n_thud.wav` | 9 | ElevenLabs `thud.mp3` | wie oben | nein, Prompt unten |
| `el/n_error.wav` | 3 | ElevenLabs `error.mp3` | wie oben | nein, Prompt unten |
| `el/n_paper_slide.wav` | 2 | ElevenLabs `paper_slide.mp3` | wie oben | nein, Prompt unten |
| `el/n_swell.wav` | 2 | ElevenLabs `swell.mp3` | wie oben | nein, Prompt unten |
| `pack/pop_a.wav`, `pop_b.wav`, `pop_c.wav` | 5 / 5 / 4 | des Nutzers `~/Movies/CapCut/SFX Pack.WAV`, Segment s063 (drei Treffer) | Herkunft des Packs unbekannt → **privat, nicht weitergeben** | nein |
| `pack/blip_up.wav` | 5 | SFX Pack, s029 | privat | nein |
| `pack/bloop.wav` | 7 | SFX Pack, s118 | privat | nein |
| `pack/ping_a.wav`, `ping_b.wav` | 2 / 2 | SFX Pack, s033 / s085 | privat | nein |
| `pack/click_a/b/c.wav` | 5 / 4 / 4 | SFX Pack, s101 / s078 / s075 | privat | nein |
| `pack/chime_a.wav`, `chime_b.wav` | 1 / 1 | SFX Pack, s047 / s110 | privat | nein |
| `pack/rise.wav` | 1 | SFX Pack, s059 | privat | nein |
| `lib/keyboard_typing.wav` | 6 | `client-project/common sound effects/keyboard-typing-5997.mp3` (Hochpass 180 Hz, −20 LUFS, mono 48 kHz) | Herkunft nicht dokumentiert (Dateiname sieht nach Pixabay aus, unbestätigt) → **privat** | nein |
| Musik `assets/music/dark_red_instrumental.mp3` | Bett | Steve Lacy – Dark Red (Instrumental), aus Nutzer-Ordner | **kommerziell, keine Lizenz**; fürs Posten Plattform-Bibliothek oder anderen Track | nein |
| Musik B `thank_you_instrumental.mp3` (A/B, nicht im Final) | – | Tyler, The Creator – THANK YOU (Instrumental) | kommerziell, keine Lizenz | nein |
| VO `assets/vo/*.mp3` | – | ElevenLabs v3, Stimme Marcus Louis | eigene Generierung; Rechte nach ElevenLabs-Plan prüfen | nein |

Verworfene Stände (Dateien im Projekt, nicht im Final): v3 ElevenLabs-Einzelanschläge `el/k_laptop_00–25`, `el/k_mech_00–23`,
Blips `el/b_00–05`; v5 Nutzer-Auswahl `user/*.wav` (Fast Swoosh 1–4, Swoosh04, Short whoose, Deep Whoosh, Standard Whip, Ui02,
Menu Select, switch, keyboard press, pop, Suction Pop, Drop 1, Lens flare, star, Camera Shutter, success, Ding, Game Counter, fill,
Fingerschnippen, Loading) – Herkunft „Desktop/Video-Editing/Sound effekte“, privat.

## 4. ElevenLabs-Sounds neu erzeugen

Modell `eleven_text_to_sound_v2`, Ausgabe `mp3_44100_128`, ein Request pro Sound (Kosten laut Metadaten z. B. 6 Zeichen-Credits
für `whoosh_swipe`). Dauer und `prompt_influence` aus den `*.mp3.json` des Projekts. Generiert am 27.10.2026.
Danach aufbereiten wie im Original: Einsatz trimmen, Hochpass (bei `swoosh` 350 Hz, weil das Original nur Rumpeln war),
auf −1 dBFS normalisieren, als `n_<name>.wav` ablegen. `click.mp3` kam mit −41 dB fast stumm an: Pegel jeder Datei prüfen.

| Datei | Dauer s | Influence | Prompt | im Final |
|---|---|---|---|---|
| whoosh_swipe | 0,6 | 0,45 | Fast clean whoosh of a large object sliding sideways past the camera, crisp airy swish with a clear rise and quick fall, modern UI motion design transition, isolated, no music, no boom | ja |
| whoosh_push | 1,2 | 0,45 | Slow smooth camera push whoosh, warm filtered air swell that rises and fades out, subtle cinematic motion graphics, isolated, no music, no impact | ja |
| whoosh_soft | 0,8 | 0,45 | Soft gentle whoosh, smooth breathy air movement, light and elegant, premium app animation, isolated, no music | ja |
| whoosh_whip | 0,5 | 0,45 | Very fast whip pan swish, sharp short air cut, bright and crisp, motion graphics whip transition, isolated, no music | ja |
| thud | 0,5 | 0,3 | Soft muted landing thump, small object settling onto a soft surface, warm low-mid, dry, very short, isolated, no ambience, no music | ja |
| error | 0,5 | 0,3 | Short soft UI error sound, muted low two-tap buzz-like thud, clean, not harsh, isolated, no music | ja |
| paper_slide | 0,6 | 0,45 | Single sheet of paper sliding quickly across a desk, short crisp paper swish, dry, isolated, no music | ja |
| swell | 1,4 | 0,45 | Short soft airy swell rising into a gentle warm bloom, cinematic motion graphics color flood, smooth, isolated, no music | ja |
| blips | 1,5 | 0,45 | Soft tiny digital data blips popping in quick random succession, clean minimal UI sounds, high and delicate, isolated, no music | nein |
| chime | 1,0 | 0,3 | Gentle soft two-note UI confirmation chime, warm glassy marimba-like, short, clean, premium, isolated, no reverb wash, no music bed | nein |
| click | 0,5 | 0,3 | One soft dry rounded interface click, modern macOS trackpad tap, isolated, minimal high frequencies, no ambience, no music, no speech | nein |
| click_snap | 0,5 | 0,45 | Crisp snappy UI button click, short plastic tick with body, isolated, no music | nein |
| click_soft | 0,5 | 0,45 | Soft quiet trackpad click, short dry tactile tap, isolated, no music | nein |
| keys_laptop | 3,0 | 0,45 | Close-up fast typing on a modern laptop keyboard, crisp soft individual key clicks with clear separation between keystrokes, dry studio recording, isolated, no music | nein (v3: in Einzelanschläge zerlegt, als „Slop“ verworfen) |
| keys_mech | 3,0 | 0,45 | Typing on a quiet premium mechanical keyboard, distinct soft thocky keystrokes evenly spaced, dry close mic, isolated, no music | nein (wie oben) |
| pop | 0,5 | 0,3 | One soft clean UI bubble pop, rounded and warm, short, premium app notification feel, isolated, no ringing tail, no ambience, no music | nein (v4; v6 Pack) |
| pop_bright | 0,5 | 0,45 | Bright small pop with a tiny pitch rise, playful clean app notification pop, short, isolated, no music | nein (v4; v6 Pack) |
| pop_soft | 0,5 | 0,45 | Soft round bubble pop, satisfying UI element appearing, warm and short, isolated, no music | nein (v4; v6 Pack) |
| rec_beep | 0,5 | 0,45 | Camera record start beep, short clean electronic double beep, modern camcorder, isolated, no music | nein |
| rise | 1,2 | 0,3 | Short soft airy riser swell, gentle upward filtered noise, clean, ends abruptly, premium motion graphics, isolated, no music, no boom | nein |
| sparkle | 1,0 | 0,45 | Short magical sparkle shimmer, light glittery chime twinkle, subtle and clean, isolated, no music | nein |
| swipe | 0,6 | 0,3 | Quick soft swipe sound, smooth fast air slide left to right, clean, gentle, modern UI transition, isolated, no music | nein |
| swoosh | 0,8 | 0,3 | Short airy soft whoosh, smooth filtered air movement past the listener, clean and subtle, premium motion graphics transition, no low boom, isolated, no music | nein |
| tick | 0,5 | 0,3 | One tiny delicate interface tick, very short soft wooden-plastic tap, quiet and dry, isolated, no ambience, no music | nein |
| type | 2,0 | 0,3 | Soft quiet modern laptop keyboard typing, light keystrokes, a few keys, clean and close, isolated, no ambience | nein |

(Quelle: `Sound effekte/Generiert (ElevenLabs, Skill Showreel)/PROMPTS.md`; die Dauern dort sind leer, die Werte stammen aus
`assets/sfx/el/*.mp3.json`.)

## 5. Freier Ersatz pro Kategorie (für Nutzer ohne Nutzer-Dateien)

Vorschläge, Lizenz jeder Datei vor Nutzung selbst prüfen:

| Kategorie | Ersatz |
|---|---|
| Whooshes (swipe/push/soft/whip), Thud, Error, Papier, Swell | mit den Prompts oben bei ElevenLabs neu erzeugen; sonst CC0-Treffer auf freesound.org (Filter „Creative Commons 0“) |
| Klicks, Pops, Blips, Pings, Chimes | Kenney „Interface Sounds“ / „UI Audio“ (CC0) oder die ElevenLabs-Prompts `click_*`, `pop*`, `chime`, `rec_beep` |
| Tippen | EINE echte Tastatur-Aufnahme (CC0 auf freesound.org) pro Tipp-Strecke, keine Einzelanschläge |
| Musik | Plattform-Musikbibliothek (Instagram/TikTok) beim Posten oder ein lizenzfreier Track; Taktlänge und Offset in `music.py` neu setzen |
| VO | ElevenLabs v3 (`tools/tts.py`) mit eigener oder Bibliotheksstimme |
