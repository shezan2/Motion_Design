# Split-Screen (Inhalt oben, Gameplay/Satisfying unten) – Playbook

Gruppe: faceless · 9:16 · Stand 2026-10-28 · „~“ = Richtwert

## Format
Oberes Bild = Inhalt (Podcast-Clip, Cartoon-Szene, Story, Erklärung), unteres Bild = Aufmerksamkeitshalter (Minecraft-Parkour, Subway Surfers, Seifenschneiden, Kinetic Sand, Hydraulikpresse). Endstufe als Meme: 4+ Kacheln („Content in 2030 be like“), Longform-„Stim Stations“ mit 1–2 h Mosaik.

## Struktur
- **Hook 0–3 s**: stärkster Satz des oberen Clips zuerst; unten startet Bewegung im ersten Frame.
- **Layout**: klassisch 50/50 (je 1080×960) oder 60/40 zugunsten Inhalt; Captions auf der Naht (y ≈ 900–1000), damit beide Hälften lesbar bleiben.
- **Länge**: 30–90 s; Podcast-Clips 45–60 s mit einer Pointe.

## Bildquellen + Lizenz (Kern des Problems)
- Oberer Clip: meist fremd (Family Guy, Podcasts, Filme) → Content ID/Strikes; „reused content“-Richtlinie von YouTube verhindert Monetarisierung bei reinem Zusammenfügen fremder Clips.
- Unterer Clip: aus „No Copyright“-Uploads – Lizenzkette unklar. Sicher: selbst aufgenommenes Gameplay/Satisfying, Stock (Pexels „satisfying“), selbst gerenderte Simulationen.
- **Legaler Einsatz für uns**: eigene Inhalte oben (eigene Clips, eigene Erklärung, Kunden-Podcast mit Erlaubnis) + eigener/generierter Satisfying-Loop unten.

## VO
- Originalton des oberen Clips; bei Story-Variante TTS wie Reddit-Story.

## Captions
- 1–3 Wörter an der Naht, Kontur dick; aktives Wort farbig.

## Musik/SFX
- Kaum; Ton des unteren Clips aus.

## Grafiken + Transitions
- Kaum Grafiken. Optional dünner Trennbalken, Fortschrittsbalken.

## Retention-Tricks
- Zwei Reizkanäle; „Satisfying“-Moment unten auf Pointe oben legen (Presse drückt beim Punchline-Wort).

## Pipeline
ffmpeg `vstack` aus zwei 1080×960-Crops (beide auf gleiche fps), Captions als PNG-Overlay auf der Naht, Loudnorm auf Hauptton.

## Code-generierter Satisfying-Fundus (Idee)
Die Opus-Sammlung zeigt Physik-/Partikel-Simulationen als Code (@cyrilxbt Sand/Wasser/Lava 108.000 Partikel, @rneayan Murmeln mit synchronen Klicks, @nybobs 110.000 Rigid Bodies). Daraus lässt sich ein **lizenzfreier unterer Clip** rendern – eigener Fundus statt „No Copyright“-Uploads.

## Vorhanden vs. fehlt
- **Vorhanden**: ffmpeg-Wissen, Captions, Klon-Composite-Erfahrung (Spalten-Layouts).
- **Fehlt**: Split-Template mit Safe Zones, eigener Satisfying-/Gameplay-Fundus, Messung, ob das Format 2026 noch Reichweite bringt.
