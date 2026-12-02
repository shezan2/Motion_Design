# Quiz / Trivia – Playbook

Gruppe: faceless · 9:16-Shorts + 16:9-Longform · Stand 2026-10-28 · „~“ = Richtwert

## Format
Zuschauer spielt mit: Frage → Bedenkzeit mit Timer → Auflösung. Unterformen: Emoji-Rätsel (23 Mio), Bild-Rätsel (verpixelt/Ausschnitt: Promis, Logos, Spiele), Farbe/Optische Täuschung, Allgemeinwissen mit Optionen A–D, Audio-Quiz (Stimme/Song erraten), „Nur 1 % schaffen das“.

## Struktur
- **Hook 0–3 s**: Herausforderung an den Zuschauer („Nur Gamer erkennen alle 5“), erste Frage sofort sichtbar. Kein Intro.
- **Beat-Raster Short (~20–45 s)**: pro Frage ~3 s Frage + ~3–5 s Timer + ~1–2 s Auflösung = **~7–10 s**; 3–5 Fragen; schwierigste zuletzt. Ende: „Wie viele hattest du? Kommentar.“
- **Longform (10–25 min)**: 30–100 Fragen, Blöcke nach Schwierigkeit, Punkteskala am Ende („0–10: Anfänger …“).
- Loop-Trick: letzte Frage ohne Auflösung → Auflösung in Frame 0 bzw. nächstem Video.

## Bildquellen + Lizenz
- Emoji: Twemoji (CC BY 4.0) / Noto Emoji (Apache/OFL) statt Apple-Emoji (proprietär).
- Fragen-Bilder: KI-Bilder, Stock, eigene Grafik. Promi-Fotos: Recht am eigenen Bild + Foto-Urheberrecht. Logos: Markenrecht meist unkritisch bei Quiz-Nennung, aber nicht unproblematisch.
- Audio-Ausschnitte aus Filmen/Songs: Content ID.

## VO
- Häufig ohne VO (Text + Tick-Sound). Mit VO: ~160–180 wpm, liest Frage und Lösung. Quiz-Moderatoren-Ton.

## Captions
- Frage als große Karte (oberes Drittel), Optionen als 2×2-Raster oder Liste, Timer-Ring/Balken, Auflösung = richtige Option grün, falsche ausgegraut.

## Musik/SFX
- Tick-Tack-Timer, „Ding“ richtig, „Buzz“ falsch, leises Spannungsbett. Countdown 3-2-1 mit Ton.

## Grafiken + Transitions
- Fragekarte, Optionskarten (Pop mit Stagger 60–100 ms), Timer-Ring, Verpixelung/Unschärfe, die bei Auflösung aufgeht, Punktezähler.
- Transitions: Karte schiebt raus/neue rein (Push), Auflösung als Flash/Scale-Pop.

## Retention-Tricks
- Interaktion (Pausieren, Mitraten), Steigerung der Schwierigkeit, Selbstvergleich („Nur 1 %“), Kommentar mit Punktzahl.

## Pipeline
Fragen-JSON (Frage, Optionen, Lösung, Quelle, Bild) → Remotion-Komposition pro Frage aus Daten → TTS optional → SFX auf Timer-Events → Batch-Render (10VS1-Clip-Fabrik als Vorbild für Massenexport).

## Vorhanden vs. fehlt
- **Vorhanden**: Remotion-Grundgerüst, Captions, Blur-Teaser-Reveal, Clip-Fabrik-Muster, TTS.
- **Fehlt**: Quiz-Komponente (Frage/Optionen/Timer/Auflösung) als datengetriebenes Template, Fragen-Generator mit Fakten-Check, Emoji-Asset-Set mit freier Lizenz.

## Opus-5.5-Bezug
0 Quiz-Prompts in der Sammlung. Übertragbar: datengetriebene Szenen, Timer als reine Funktion von t, SFX auf exakte Events.
