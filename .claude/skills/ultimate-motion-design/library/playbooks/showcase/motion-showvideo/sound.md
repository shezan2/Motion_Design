# Motion Showvideo – Sound

Englische VO plus leichte UI- und Luft-Sounds. **Keine Musik, kein Raumton, kein Drone, keine Impacts.** Das Final hat 112 Cues (`code/sound/cues_final.json` = Projekt `edit/cues_v16A.json`).

## Mischlogik (`code/sound/mix2.py`)

- **Cue-Format:** `[name, t, anker, ziel_db, {ss, cut, fi, fo, rate, pan}]`
  - `t` ist die Video-Zeit in Sekunden.
  - `anker` ist `'onset'`, `'peak'` oder eine Zahl in Sekunden innerhalb der Datei. Dieser Punkt der Datei landet auf `t`.
  - `ziel_db` ist der Pegel des lautesten 10-ms-RMS-Fensters der Datei im Mix (aus `_meta.json`: `peak_db`). Die Verstärkung ist also `ziel_db − peak_db`. Pegel werden über das Ziel geführt, nicht über eine Gain-Angabe.
  - `rate` ändert Tonhöhe und Tempo, `cut` kürzt die Datei (s), `fi`/`fo` sind Ein- und Ausblendungen (s).
- **VO** mit +5,3 dB (Standard, 6. Argument).
- `amix normalize=0`, dann `alimiter limit 0,84`. **Kein Lowpass** im Mixer.
- **Final:** −14,6 LUFS, Peak −1,5 dBFS.
- `_meta.json` je SFX-Ordner (dur, onset, peak, peak_db) erzeugt `code/sound/measure_meta.py` neu.
  - Gegen das Original geprüft: Peak ±0,006 s, peak_db ±0,2 dB (glass_t1: 1,5 dB).
  - `onset` nutzt eine −30-dB-Schwelle. Das ist eine eigene Annahme; das Original liegt 0–0,04 s später.

## Sound pro Ereignis (Regel L0106 + Cue-Liste)

| Ereignis | Sound | Anker | Pegel im Final | Beispiel (Video-s) |
|---|---|---|---|---|
| Objekt taucht auf / Tap / Senden | glass_t1, glass_t2 | onset | −18 … −24 | Linse 7,268; Senden 13,04; Tooltip "Remove" 15,655 |
| Getippter Buchstabe | tick50, rate 0,95/1,0/1,06 im Wechsel | onset | −27 … −32,5 (S01 −31 … −32,5) | "kinetic type" ab 11,355 |
| Sprung / Pop-in pro Element | tick50, 0,043–0,067 s Abstand | onset | −22 … −27 | Buchstaben-Lift 11,688; Pop-ins ab 17,625 (3× −24, 3× −27) |
| Element erscheint (Aufbau) | swoosh_rev | peak | −19 | 2× |
| Morph | whoosh3 + airy_slice | peak | −16 … −23 / −20 … −24 | Notification→Spotlight 1,434 / 1,53 |
| Transition / Swipe-Schnitt | whoosh2 (+ whoosh5 rate 0,92 bei großen) | peak (Spitzentempo) | −14 … −26 / −18 | S03-Naht 4,358 / 4,394; Swipe 11,092 und 14,247 |
| Liste, Leiste, Gleiten | slide_woosh | peak/onset | −18 … −24 | Linse 7,502; Dive 17,442 |
| Zoom-out | snapshot_woosh, cut 1,4 s, fo 0,5 s | peak | −22 | 1× |
| Release / Poof | airy_slice | onset | −20 | 16,068 |
| Greifen | tick50 | onset | −22 | 15,468 |
| Fahrt ins Icon | whoosh3 | peak | −19 | 17,308 |

Häufigkeit im Final: tick50 72, glass_t1 7, slide_woosh 7, whoosh2 7, whoosh3 5, glass_t2 5, airy_slice 4, swoosh_rev 2, whoosh5 2, snapshot_woosh 1.

**Anker-Regel:** Whooshes mit `peak` auf den schnellsten Frame der Bewegung bzw. den Schnitt legen. Klicks und Glas-Taps mit `onset` auf den Kontaktframe.

**Widerspruch zum Merken:** swoosh_rev baut sich von 0,252 s (Onset) bis 0,713 s (Peak) auf, also 0,46 s. Die allgemeine Regel L0055 sagt "kein Aufbau länger als 0,25 s". Im Final wurde es so abgenommen; bei Wiederverwendung prüfen.

## Abgelehnt: v01

Cue-Datei `cues_s01_s02.json` mit 16 Cues: room_amb −34, drone_ant −33, deepdry −26, iface_open, click50, text_l2, gran_whoosh, whoosh6. Nutzer sagte dazu: "die soundeffekte finde ich gar nicht passend / ich will mehr swoosh oder whoosh sound oder swipes wenn die morphs passieren". Danach wurde Variante C2 gewählt (`cues_s0102_C2.json`). Siehe `negatives/motion-showvideo-sfx-drone-und-impacts`.

## Dateien und Lizenz

Keine der Dateien ist mitkopiert. Die Zuordnung zum Pack wurde über die Dateidauer bestimmt.

| Name im Cue | Datei | Pack | Lizenz |
|---|---|---|---|
| whoosh2 / whoosh3 / whoosh5 | `whoosh 2.mp3`, `whoosh 3.mp3`, `whoosh 5.mp3` | "ask ai [sfx]" | unklar, privat |
| tick50 | `Tick.wav` | "50 SFX pack☠️" | unklar, privat |
| airy_slice | `Airy slice.wav` | "50 SFX pack☠️" | unklar, privat |
| slide_woosh | `Slide Woosh.wav` | "50 SFX pack☠️" | unklar, privat |
| snapshot_woosh | `Snapshot woosh.wav` | "50 SFX pack☠️" | unklar, privat |
| glass_t1 / glass_t2 | `UIMisc_TILES-Glass Tap Tiles 01/02_Ocular_Vector.wav` | Vector – Construction Kits (Nutzer-Library) | "siehe Pack", nicht geklärt |
| swoosh_rev | `ES_Swoosh, Reverse, Bassy Fire - Epidemic Sound.mp3` | Epidemic Sound ("new sfx") | an ein Epidemic-Abo gebunden, nicht weitergebbar |

Alles unter `/Sound effekte/` gilt nach `licenses/rules.json` als privat.

## Freier Ersatz pro Kategorie

Vorschläge, nicht im Projekt getestet:

- **Whoosh / Swoosh / Swipe:** CC0-Whooshes von freesound.org (Filter "Creative Commons 0") oder Sonniss GDC Bundle (lizenzfrei). Alternativ rosa Rauschen mit Bandpass-Sweep (300 → 4000 Hz, 0,2–0,35 s, Hüllkurve mit Peak bei 60 %) selbst synthetisieren.
- **Tick (Tippen/Pop):** Kenney "Interface Sounds" / "UI Audio" (CC0), oder ein 5-ms-Rauschimpuls mit Hochpass 2 kHz.
- **Glas-Tap:** Kenney "Impact Sounds" (CC0, glass_*), oder ein Sinus 2,5–4 kHz mit 40 ms Abklingen plus leichte Obertöne.
- **Reverse Swoosh (Aufbau):** einen der Whooshes umkehren, Aufbau auf ≤ 0,25 s kürzen (L0055).
- **Airy Slice / Snapshot:** gefilterter Whoosh mit Hochpass 1,5 kHz bzw. Kamera-Shutter aus Kenney/freesound CC0.

Nach dem Tausch `measure_meta.py` ausführen, damit die Zielpegel wieder stimmen.
