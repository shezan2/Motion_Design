# Sound-Sprache: Director Showvideo 2

Abgenommene Fassung: `final/Director_Showvideo_2_SFX_v02.mp4`. Die Cue-Tabelle steht in `code/sound/cues_full.py` und erzeugt
`cues_all.json` (337 Cues, mit dem Projektstand bytegleich nachgeprüft), gemischt mit `code/sound/mix2.py`.
Gemessen am Final: **−14,2 LUFS integriert, True Peak −1,4 dBFS, LRA 3,9 LU.** Ein Musikbett gibt es nicht (L0056, Nutzer: „ich finde ohne Bett am besten“).
Das Sound-Design ist Szene für Szene mit Nutzer entstanden (F46–F58). Die Regeln kommen aus dem Director Showcase (L0052–L0061) und wurden hier erweitert (L0100–L0103).

## 1. Cue-Format und Mischlogik (mix2.py)

`[name, t, anchor, ziel_db, {ss, cut, fi, fo, rate, pan}]`

| Feld | Bedeutung (aus dem Code) |
|---|---|
| `anchor` | `'onset'`: der Einsatz des Sounds liegt auf t. `'peak'`: der lauteste Moment (RMS 10 ms) liegt auf t. Eine Zahl bedeutet „diese Sekunde im File“ |
| `ziel_db` | Pegel, den der RMS-10-ms-Peak des Sounds im Mix hat. Gain = `ziel_db − peak_db` (peak_db aus `_meta.json`, siehe `measure_meta.py`) |
| `ss` | Startpunkt im File. Bei `onset` ist der Default `onset − 0,02 s`, damit `cut` den Treffer behält |
| `cut` / `fo` | Länge in s und Fade-out (Default 0,06 s, wenn `cut` gesetzt ist) |
| `fi` | Fade-in in s (bei Slice/Slide-Swooshes 0,12, bei der Atmo 0,05–0,3) |
| `rate` | Tonhöhe/Tempo über `asetrate`. Der Anker wird durch `rate` geteilt, damit er trotzdem auf t sitzt |
| `pan` | −1…1 als lineares Stereo-Gewicht |
| Stimme | `volume=+5,3 dB` (6. Argument, Default 5.3), VO als `vo_pad.wav` auf Videolänge |
| Summe | `amix normalize=0` (keine automatische Absenkung), danach `alimiter limit=0.84` (≈ −1,5 dBFS), AAC 256 kbit/s, Bild per `-c:v copy` |
| Tiefpass | **wird im Final nicht benutzt** (mix2.py kennt kein `lp`). Nur die verworfene v01 (`build_cues.py` + `mix.py`) nutzte `lp=3000/1500` |

Pegel-Hierarchie im Final (Ziel-dB des RMS-Peaks, VO dabei +5,3 dB):

| Schicht | Ziel-dB |
|---|---|
| Physischer Aufprall / Wandbruch (realistisch, einmal) | −12 / −14 |
| Großer Übergangs-Whoosh (Zoom-in, Zoom-out, Swipe) | −13 bis −15 (`whoosh6`), `whoosh4` −14 bis −19 |
| Dunkler Impact (max. 3 im Video) | −12 bis −14 |
| Schlüsselwort-Klick `key()` | `click1` −16 bis −19, dazu `whoosh3` 6 dB leiser |
| Kleine Bewegungs-Whooshes, Pops beim Landen | −17 bis −25 |
| Wort-Ticks `block()` | −21 bis −26 |
| Tipp-/Textschichten | −26 bis −30 |
| Atmo: Raumton / Drone | −33/−34 bzw. −32 bis −35 |

## 2. Welcher Sound bei welchem Ereignis

| Ereignis | Sound und Werte (aus cues_full.py) | Regel / Worte des Nutzers |
|---|---|---|
| **Wort im Text erscheint** | `block(words, fam)`: EIN Tick pro Wort, 0,1 s vor dem Wort, `onset`, −21…−26 dB. Rate rotiert 0,95/1,08/1,0/1,15/0,9, Pan ±0,25 im Wechsel. Gleiche Tick-Familie pro Textblock, der nächste Block wechselt: A `tick_metal` (cut 0,04, fo 0,015), B `tick50`, C `click50`, D `click2` (cut 0,08, fo 0,03) | L0054 (Showcase): echte Einzeltransienten, keine Synth-Ticks |
| **Großes Schlüsselwort** (Anton) | `key(t)`: `click1` bei t−0,1, onset, −16…−19 dB, cut 0,12, fo 0,04, plus `whoosh3` bei t−0,06, **peak**, 6 dB leiser, rate 1,2, cut 0,35, fo 0,12 | Luftzug beginnt am Peak, ohne Anlauf (L0055) |
| **Durchstreichen** | `slice_woosh` peak −21/−22, fi 0,12, oder `slide_woosh` peak −22, dazu ein Tick/Klick −21 | |
| **Übergang zwischen Bildschirmen/Szenen** (Zoom-in, Zoom-out, Swipe) | `whoosh6` peak −13…−15 auf den **schnellsten Moment** der Fahrt (Mitte der eio-Kurve, beim beschleunigten Swipe das Ende) + `gran_whoosh` peak −19…−21, cut 0,6–0,8, fo 0,25–0,3 (körnige Luft) | L0100. Nutzer: „nur ein atmosphere sound und ein swoosh oder woosh beim zoom out … und beim zoom in“ (F50), „auch wieder ein woosh bei der transition“ (F52) |
| **Zoom-out / Kamera zieht zurück** | langer `whoosh4` peak −14, cut 1,6, fo 0,5 + `gran1` −24 cut 1,0 + `deepdry` −21 cut 0,6 beim Stehen | L0059 (Showcase): Zoom-outs nie stumm |
| **Kamerafahrt/Orbit** | `whoosh4` peak −17…−19, cut 1,2–1,4, fo 0,4, Peak auf der Fahrtmitte | |
| **Objekt fällt / kippt um** | Anstoß `deepdry` −21 (rate 1,15–1,25, cut 0,35), Kante `whoosh2`/`whoosh5` peak −19 (rate 0,8–0,85), **genau EIN Aufprall** `met_fast5` / `met_fast1` −12 (cut 1,1–1,2, fo 0,5) + `gravel_hit` −21/−22 auf dem Frame, in dem das Objekt aus dem Bild fällt (aus der Fallkurve berechnet) | L0101. Nutzer: „wenn die bildschirme umfallen muss ein soundeffekt kommen“ (F47), „jetzt kommen 2 metallsounds das ist zu viel“ (F48), „zu spät“ (F49) |
| **Wand bricht / Glas / physischer Bruch** | realistischer Foley-Sound, hier ElevenLabs-generiert: `wall_gen2` onset −14, cut 2,0, fo 0,5, auf den Bruch-Frame (18,05 s). Die Scherben fliegen mit `whoosh_int` (ss 1,6, cut 0,9) | L0103. Nutzer: „der wand break sound muss realistisch sein“ (F57), „2 aber etwas leiser“ (F58, −14) |
| **Objekt fliegt / dreht** | Woosh/Swoosh statt Spin- oder Gimmick-Sound: `whoosh6` −14 + `gran_whoosh` −21 | L0103. Nutzer: „die bewegung vom gameboy muss eher ein swipe oder shwoosh oder woosh sein“ |
| **Viele Objekte landen nacheinander** (Karten, Würfel) | jede Landung einen Pop mit eigenem Klang: 4–5 Dateien rotieren (click2/tick50/click50/tick_metal), Rate 0,9–1,35, Pan −0,4…0,4. Luftzug `whoosh3` −25 nur bei jeder zweiten | |
| **Boden/Fläche federt herein** | `deepdry` −18…−20 cut 0,6 + `whoosh3` −22…−24 rate 0,8–0,85, beim Setzen `click2` −26 | |
| **Bildschirm geht an / aus** | an: `gb_coin` −24, `iface_open` −20…−24 (cut 0,35–0,5). aus: `digital` −19 (cut 0,18) + `deepdry`/`washed` | |
| **Echtes Tippen** | `kbd_typing` −29 (ss 2,0, cut 1,5), Code-Zeile tippt `text_l1` −29 cut 0,26 | Brief: Keyboard nur bei echtem Tippen |
| **Zähler / Rückspulen / Feed scrollt** | ein Tick pro Bildwechsel, min. 0,045 s Abstand (Rückspulen 43,4–44,5 s aus derselben eioCubic-Kurve wie das Bild berechnet), Pegel steigt +0,15 dB und Rate +1,2 % je Tick | Showcase-Regel (Kopf von cues_full.py: „Zähler/Zurückspulen = Tick pro Bildwechsel“) |
| **Dunkler Impact** | `impact_dark` peak −12…−14, cut 1,6–1,8, fo 0,7–0,8. Nur auf den 3 größten Beats (MOTION., roter Durchbruch, BUILD ONE.) | L0061: max. ~3/min. Im Video 3 in 49,4 s, rechnerisch 3,6/min, so abgenommen |
| **Atmosphäre** | `room_amb` −33/−34 (ss 12/40) unter Studio und Büro, `drone_ant` −32…−35 läuft szenenübergreifend in Stücken (ss steigt mit der Zeit, fi 0,15–0,3, fo 0,3–1,0) | L0102. Nutzer: „die atmossphere etwas leiser“ (F51) |
| **Verboten** | Riser, Reverse-Swoosh, Suckback, Sounds mit Aufbau > 0,25 s, hohe Töne > 4 kHz nach Übergängen länger als 0,15 s, selbst synthetisierte Pops auf jedem Wort | L0052, L0055 |

## 3. Alle Sound-Dateien im Final (nur Namen – Packs sind lizenziert, NICHT weitergeben)

Die Herkunft steht für einen Teil der Dateien in `Projekte/Director Showcase/edit/SOUND_DESIGN.md` („dok.“). Den Rest habe ich hier über Dateiname und Dauer
(±0,03 s) gegen `~/Desktop/Work/Video-Editing/Sound effekte/` zugeordnet. Diese Einträge sind als **geschätzt** markiert.

| lib2-Name | Cues | Pack / Quelle | Herkunft | Lizenzstatus | Freier Ersatz (Kategorie) |
|---|---|---|---|---|---|
| tick_metal | 45 | Epidemic Sound: „ES_Mechanical, Click, Small, Ticking, Close, Metallic 01“ | dok. | Epidemic-Abo, Weitergabe verboten | `sfx_synth.py tick` |
| whoosh3 | 41 | „ask ai [sfx]“ / whoosh 3 | dok. (Pack) + Dauer | Pack, Weitergabe verboten | `sfx_synth.py swoosh` |
| tick50 | 35 | 50 SFX pack ☠️ / Tick.wav | dok. | Pack, Lizenz unklar → privat | `sfx_synth.py tick` |
| click1 | 32 | „ask ai [sfx]“ (click [short]) | dok. (Pack), Datei geschätzt | Pack, privat | `sfx_synth.py click` |
| click50 | 25 | 50 SFX pack ☠️ / Click 02.wav | dok. | privat | `sfx_synth.py click` |
| click2 | 24 | „ask ai [sfx]“ | dok. (Pack) | privat | `sfx_synth.py click` |
| deepdry | 15 | Epidemic Sound: „ES_Short, Deep, Dry“ | geschätzt (Name + Dauer 3,192 s) | Epidemic, privat | `sfx_synth.py soft_impact` |
| whoosh6 | 12 | „ask ai [sfx]“ / whoosh 6 | dok. (Pack) + Dauer | privat | `sfx_synth.py whoosh_down` (oder ElevenLabs `sfx_gen.py`) |
| drone_ant | 11 | „new sfx“ / drone anticipation.mp3 | geschätzt (Dauer 60,15 s) | Herkunft unklar, privat | eigene Drone (z. B. ElevenLabs `sfx_gen.py`, loop) |
| text_l1 | 9 | „ask ai [sfx]“ / text [layer1, long] | geschätzt | privat | `sfx_synth.py tick` in Folge |
| whoosh2 | 8 | „ask ai [sfx]“ / whoosh 2 | dok. (Pack) + Dauer | privat | `sfx_synth.py whoosh_up` |
| gran_whoosh | 8 | „ask ai [sfx]“ / granular whoosh | dok. (Pack) + Dauer | privat | `sfx_synth.py swoosh` (+Rauschen) |
| slice_woosh | 6 | 50 SFX pack ☠️ / Slice Woosh.wav | dok. | privat | `sfx_synth.py swoosh` |
| whoosh4 | 5 | „ask ai [sfx]“ / whoosh 4 | dok. (Pack) + Dauer | privat | `sfx_synth.py whoosh_down` |
| digital | 5 | „ask ai [sfx]“ / digital | dok. (Pack) + Dauer | privat | `sfx_synth.py glitch` |
| iface_open | 5 | „ask ai [sfx]“ / interface open [small] | dok. (Pack) + Dauer | privat | `sfx_synth.py pop` |
| gran1 | 4 | „ask ai [sfx]“ / granular 1 | dok. (Pack) + Dauer | privat | `sfx_synth.py swoosh` |
| slide_woosh | 4 | 50 SFX pack ☠️ / Slide Woosh.wav | dok. | privat | `sfx_synth.py swoosh` |
| washed | 4 | Epidemic Sound: „ES_Short, Washed Mids, Low End, Dry“ | geschätzt (Name + Dauer) | Epidemic, privat | `sfx_synth.py soft_impact` |
| tick_root | 4 | Sound effekte / tick.wav (Wurzelordner) | geschätzt (Dauer 0,09 s) | Herkunft unklar, privat | `sfx_synth.py tick` |
| whoosh5 | 3 | „ask ai [sfx]“ / whoosh 5 | dok. (Pack) + Dauer | privat | `sfx_synth.py whoosh_up` |
| impact_dark | 3 | Epidemic Sound: „ES_Impact, Dark, Cinematic, Hard Hit 01/02“ | geschätzt (Name + Dauer 5,003 s) | Epidemic, privat | `sfx_synth.py soft_impact` (tiefer) |
| paper_slide | 3 | Generiert (ElevenLabs, Skill Showreel) / paper_slide.mp3 | geschätzt (Name + Dauer) | eigene ElevenLabs-Generierung (bezahlter Plan) | neu generieren (`sfx_gen.py`) |
| room_amb | 2 | „new sfx“ / room ambience.mp3 | geschätzt (Dauer 180 s) | Herkunft unklar, privat | eigene Raumaufnahme / ElevenLabs |
| punch50 | 2 | 50 SFX pack ☠️ / Punch.wav | geschätzt (Namensmuster „…50“) | privat | `sfx_synth.py soft_impact` |
| gravel_hit | 2 | unklar | – | privat | ElevenLabs „gravel debris hit“ |
| whoosh1 | 2 | „ask ai [sfx]“ / whoosh 1 | dok. (Pack) + Dauer | privat | `sfx_synth.py whoosh_up` |
| text_l2 | 2 | „ask ai [sfx]“ / text [layer2, long] | dok. (Pack) + Dauer | privat | `sfx_synth.py tick` |
| glitch50 | 2 | 50 SFX pack ☠️ / virtual_vibes-glitch-sound-effect-hd-379466.mp3 | dok. | privat | `sfx_synth.py glitch` |
| error50 | 2 | 50 SFX pack ☠️ / Error.wav | dok. | privat | `sfx_synth.py pop` (tief) |
| met_fast5, met_fast1 | 1+1 | Vector (Ocular) – Construction Kits / Metallic, „Metal Resonance Impact Fast 0x“ | geschätzt (Namen + `_licence_vector.json` in lib2) | Vector-Pack, „siehe Pack“, privat | ElevenLabs „monitor falls on floor, metal impact“ |
| met_damp5 | 1 | Vector – Metallic, „Metal Resonance Dampened 0x“ | geschätzt | privat | `sfx_synth.py click` (tief) |
| text_l3 | 1 | „ask ai [sfx]“ / text [layer3, long] | dok. (Pack) | privat | – |
| click_spin | 1 | Epidemic Sound: „ES_Mechanical, Click, Designed, Click Spin, Loop“ | geschätzt (Name + Dauer 4,0 s) | Epidemic, privat | `sfx_synth.py tick` in Folge |
| wall_gen2 | 1 | **ElevenLabs, in diesem Projekt generiert** (`edit/sfx/gen/wall_break_2.wav`, eleven_text_to_sound_v2, 2,0 s, prompt_influence 0,3, Prompt „realistic brick wall smashed through, one heavy crashing impact, bricks crumbling, rubble and dust debris falling, cinematic but realistic, no music, no voice“), 48-kHz-Kopie in lib2 | Provenance-Datei | eigene Generierung mit bezahltem Plan, Status „unchecked“ | mit demselben Prompt neu generieren (3 Varianten à 2 s, ~80 Credits je Variante laut costs.jsonl) |
| whoosh_int | 1 | „new sfx“ / whooosh intense.mp3 | geschätzt (Dauer 12,1 s) | privat | `sfx_synth.py whoosh_down` |
| gb_coin | 1 | unklar (8-Bit-Ton) | – | privat | Zapsplat 8-bit (eigene Lizenz) oder `sfx_synth.py pop` |
| gb_menu | 1 | Sound effekte / Game Menu Select Sound Effect.mp3 | geschätzt (Dauer 1,73 s) | Herkunft unklar, privat | `sfx_synth.py pop` |
| kbd_typing | 1 | Sound effekte / keyboard-typing-5997.mp3 | geschätzt (Dauer 15,6 s) | Herkunft unklar (Namensmuster wie Pixabay), privat | eigene Tastatur-Aufnahme |
| clock_tick | 1 | unklar (50 SFX pack ☠️ / clock ticking.wav?) | nicht belegt | privat | `sfx_synth.py tick` im Sekundentakt |
| iface_rev | 1 | „ask ai [sfx]“ / interface [reverb] | geschätzt | privat | `sfx_synth.py pop` |

**Freier Ersatz:** `director/scripts/sfx_synth.py` erzeugt eigene Sounds (Rezepte click, tick, pop, whoosh_up, whoosh_down, swoosh, soft_impact,
riser, glitch). Achtung: Nutzer fand Synth-SFX billig (L0052). Sie taugen als Platzhalter oder Fallback für Käufer, für Nutzer-Videos nur nach Freigabe.
Physische Ereignisse (Aufprall, Bruch) besser mit `director/scripts/sfx_gen.py` (ElevenLabs, Kosten-OK vorher) generieren. Riser nie.

## 4. Nachbau-Reihenfolge

1. Sound-Ordner mit `<name>.wav` (48 kHz) anlegen und `python3 code/sound/measure_meta.py <ordner>` ausführen. Das erzeugt `_meta.json`.
2. Cue-Tabelle Szene für Szene schreiben (Muster `cues_full.py`, Helfer `block` / `key` / `swoosh`). Zeiten kommen aus denselben Konstanten wie das Bild
   (Wortzeiten, Fall-/Bruch-/Fahrt-Zeitpunkte), nie nach Gehör geschätzt.
3. Mischen: `SFX_LIB=<ordner> VO=<vo_pad.wav> python3 mix2.py cues.json <video> <out> <von> <bis> 5.3`. Mit `<von>/<bis>` lässt sich ein Ausschnitt pro Szene vorspielen.
4. Prüfen: Zahl der `impact_dark` ausgeben (macht `cues_full.py` selbst), genau ein Aufprall pro Fall, kein Sound mit Aufbau > 0,25 s, Lautheit ca. −14 LUFS.
