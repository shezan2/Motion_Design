# Reddit-Story (mit Gameplay-Hintergrund) – Playbook

Gruppe: faceless · 9:16 · TikTok/Shorts/Reels · Stand 2026-10-28 · Werte mit „~“ = Richtwert, beim Frame-Breakdown messen

## Format in einem Satz
Ein Reddit-Post (AITA, r/relationships, r/nosleep, „Pro Revenge“) wird von einer TTS-Stimme vorgelesen, oben steht kurz die Post-Karte, darunter läuft vollflächig ablenkendes Gameplay (Minecraft-Parkour, Subway Surfers, GTA-Ramps), Wort-Captions in der Mitte.

## Struktur
- **Hook 0–3 s**: Post-Titel als erster gesprochener Satz, Karte im Bild (Subreddit-Icon, Titel, Upvotes). Titel enthält Konflikt + Schuldfrage („AITA, weil ich die Flitterwochen meiner Schwester verschenkt habe?“). DE-Kanäle schreiben den ersten Story-Satz mit „…“ als Videotitel.
- **Beat-Raster Short (~45–90 s)**:
  | Beat | Zeit | Inhalt |
  |---|---|---|
  | Titel/Hook | 0–3 s | Post-Karte + Titel gesprochen |
  | Setup | 3–15 s | Wer, Beziehung, Ausgangslage |
  | Eskalation | 15–45 s | 2–3 Steigerungen, je ein „und dann…“ |
  | Wendepunkt | 45–60 s | Tat des Erzählers |
  | Frage/Cliffhanger | letzte 3–5 s | „Bin ich das A…?“ oder „Teil 2 im Profil“ |
- Längen: Shorts 24–60 s (größter Fund: 24 s, 4,9 Mio), TikTok 1–3 min (Part 1/2/3-Splits), Longform-Kompilationen 15–60 min zum Nebenbei-Hören.
- Horror-Variante (r/nosleep, „Mr. Nightmare“-Typ): gleiche Maschine, dunkleres Gameplay, langsamere Stimme.

## Bildquellen + Lizenz
- **Gameplay**: selbst aufnehmen (Minecraft erlaubt Videos mit eigenem Gameplay laut Usage Guidelines; Monetarisierung erlaubt). „No-Copyright“-Uploads fremder Kanäle haben ungeklärte Lizenz. Subway Surfers: keine ausdrückliche Freigabe des Publishers gefunden → selbst aufnehmen und Risiko kennen.
- **Post-Karte**: selbst gebaut (Mockup), Nutzername und Avatar anonymisieren.
- **Text**: Reddit-Posts gehören den Verfassern; die Reddit-AGB geben Reddit, nicht Dritten, eine Lizenz. Sicher: umschreiben/nacherzählen, Erlaubnis einholen, oder eigene Stories.

## VO
- Klassisch die TikTok-TTS-Stimme; besser: ElevenLabs, eher jung und umgangssprachlich. Tempo **~170–200 wpm** (schneller als Doku). TTS-Speed 1,1–1,25 laut Tool-Guides; über ~1,3 kippt die Qualität.
- Pausen fast komplett raus (`tighten.py`, Zielpause eher 0,15–0,25 s statt 0,32 s).

## Captions
- Ein bis drei Wörter, groß, mittig (y ≈ 45–55 %), weiß mit dicker Kontur, Wort-Pop. Unser Storytelling-Stil (Montserrat Black, ein Wort, Pop) passt direkt.
- Aktives Wort ggf. farbig (gelb/grün), damit es auch ohne Ton läuft.

## Musik/SFX
- Kein bis sehr leises Bett; Gameplay-Ton aus. Gelegentlich Vine Boom/Bruh auf Pointen.

## Grafiken + Transitions
- Post-Karte (0–3 s, dann weg oder klein oben), Kommentar-Einblendung am Ende („Top-Kommentar: NTA“), Abstimmung NTA/YTA.
- Keine Transitions im Bild; Gameplay läuft durch. Bei Part-Splits Endkarte „Teil 2“.

## Retention-Tricks
- Gameplay als visueller „Beschäftigungs“-Kanal, Story als Audio-Kanal.
- Eskalationssätze mit Zahlen/Zitaten, Kliffhänger-Splits, Kommentarfrage am Ende → Kommentare.
- Loop: Letzter Satz führt grammatisch in den Titel zurück.

## Pipeline
1. Story-Quelle (eigene/umgeschriebene) → Skript 120–250 Wörter.
2. TTS (ElevenLabs, `scripts/tts.py` mit anderer Stimme) → `tighten.py` → Wortzeiten.
3. Gameplay-Clip aus eigenem Fundus, zufälliger Startpunkt, auf VO-Länge.
4. Post-Karte als Remotion-Komponente (oder PNG) 0–3 s.
5. Captions (`CapCut/edit/styles/storytelling/captions.py` → PNG-Overlay, oder Remotion).
6. ffmpeg-Mux, −14 LUFS.

## Vorhanden vs. fehlt
- **Vorhanden**: TTS + Tightening, Scribe, Storytelling-Captions, ffmpeg-Overlay-Weg, Kommentar-Mockup (TOF Twist), TikTok-Profil-Mockup, 10VS1-Clip-Fabrik als Massenproduktions-Vorbild.
- **Fehlt**: Reddit-Post-Karten-Komponente, eigener Gameplay-Fundus, schnelle DE-Story-Stimme, Batch-Skript Story→Video.

## Opus-5.5-Bezug
Keine Reddit-Story-Prompts in der Sammlung (3 Treffer für „reddit“ betreffen Recherche, nicht das Format). Übertragbar: deterministisches Rendering (`seek(t)`), Captions als eigene Ebene (@qianqiongge).
