# Sleep-History / „Langweilige Geschichte zum Einschlafen“ (Longform) – Playbook (ergänzte Nische)

Gruppe: faceless · 16:9 Longform 1–8 h · Stand 2026-10-28 · „~“ = Richtwert

## Warum ergänzt
Die Recherche zeigt eine große Faceless-Longform-Nische mit Hunderttausenden bis Millionen Views pro Video: „Boring History For Sleep“ (Sleepless Historian, 0,6–0,9 Mio bei 2+ h), Mythologie zum Einschlafen (Dreamoria, 6,4 Mio bei 2:49 h), „Human Voiced, No Ads“ als Abgrenzung gegen TTS-Massenware (ASMR Historian).

## Struktur
- **Hook**: Titel + Thumbnail tragen alles; im Video sanfter Einstieg („Mach es dir bequem…“) statt Spannung. 0–60 s: Begrüßung, Themenliste („…und mehr“).
- **Raster**: Themenblöcke à ~10–25 min, ein Bild alle **~8–20 s** (Schätzung), sehr langsame Kamerabewegung, keine Schnitte auf Beat.
- **Länge**: 1,5–8 h.

## Bildquellen + Lizenz
- Gemeinfreie Gemälde (Wikimedia Commons – Foto-Lizenz prüfen; in DE Lichtbildschutz bei Fotos von Gemälden diskutiert), KI-Bilder in Gemäldestil (Label), Kerzen/Feuer-Loops.

## VO
- Sehr ruhig, warm, leise, ~110–130 wpm, lange Pausen erlaubt. TTS: ElevenLabs mit hoher Stability; Kosten bei mehreren Stunden hoch (Credits!).

## Captions
- Keine.

## Musik/SFX
- Leise Ambient-Pads, Regen/Kamin, keine Hits, keine lauten Peaks (Lautheit eher −20 bis −24 LUFS, damit nichts weckt).

## Grafiken + Transitions
- Langsames Ken-Burns, lange Crossfades (1–3 s), Kapitel nur als kleine Einblendung.

## Retention-Tricks
- Gegenteil von Shorts: Monotonie ist Funktion (Watchtime durch Einschlafen). Keine Mid-Roll-Lautstärkesprünge.

## Pipeline
Recherche → Skript in Kapiteln (10.000–40.000 Wörter) → TTS in Chunks (pro Kapitel), Übergänge prüfen → Bildliste (1 Bild pro ~15 s) → ffmpeg-Slideshow mit zoompan + xfade → Ambience-Mix → Render (lange Renderzeiten einplanen).

## Vorhanden vs. fehlt
- **Vorhanden**: TTS-Kette, zoompan-Wissen, loudnorm-Falle bekannt (Ende abgeschnitten → 5 s mehr lesen).
- **Fehlt**: Chunked-Longform-TTS, Slideshow-Generator für Stunden-Länge, Kostenrechnung Credits.
- Risiko: YouTube „inauthentic content“ bei KI-VO + KI-Bildern in Masse.
