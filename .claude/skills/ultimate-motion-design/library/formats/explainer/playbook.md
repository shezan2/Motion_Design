# Erklärvideo (Explainer) – Playbook

Gruppe: explainer · Short Form 9:16 (Reels/TikTok/Shorts) und Longform 16:9 · Stand 2026-10-28
Unterformen: **kinetische Typo**, **Whiteboard/Doodle**, **2D-Infografik**, **3D-Explainer**, **Screen/UI-Walkthrough**, **Karten/Geo**

> Zahlen mit „~“ sind Richtwerte aus Recherche und Prompt-Auswertung, nicht gemessen. Gemessen wird erst beim Frame-Breakdown der Referenzen in `refs.json` (siehe `meta.json → data_gaps`).

## 1. Was ein Erklärvideo ausmacht
Eine Frage, eine Antwort, ein Bildsystem. Das Video beantwortet genau EINE Kernfrage („Warum liegt Südamerika so weit östlich?“), und jede Einblendung ist eine *Handlung*, die den Satz der VO beweist, nicht wiederholt (Grafik ist Bild, nicht Text). Faceless ist der Normalfall; Presenter (wie Johnny Harris) ist eine Variante.

## 2. Struktur

### Hook 0–3 s
- **Kontraintuitive Behauptung + sofortiges Bild**: Karte, die schon im ersten Frame falsch aussieht (RealLifeLore-Shorts „… WAY further east than you think“), Objekt in Gefahr (Kurzgesagt-Short „The Deadliest Thing in Your Kitchen“).
- Erster Frame hat schon Bewegung und das Hauptobjekt. Kein Titel-Intro, kein Logo.
- Neugierlücke formulieren, Antwort erst ab ~40 % der Laufzeit.

### Beat-Raster Short (30–60 s, Richtwert)
| Beat | Zeit | Inhalt | typische Grafik |
|---|---|---|---|
| Hook | 0–3 s | Behauptung/Frage + Objekt | Punch-in auf Objekt, Marker |
| Kontext | 3–10 s | „Die meisten denken …“ | Vergleich, Overlay-Linie |
| Mechanik 1 | 10–22 s | erster Schritt der Erklärung | Diagramm baut sich auf |
| Mechanik 2 | 22–35 s | Twist/Zahl | Zähler, Maßstabsvergleich |
| Payoff | 35–50 s | Antwort, Aha | Rückkehr zum Hook-Bild, jetzt verstanden |
| Out/Loop | 50–60 s | Schlusssatz, der in Frame 0 zurückführt | Match-Cut auf Anfang |

Szenenwechsel bzw. neue visuelle Information alle **~1,5–3 s** in Shorts, **~4–8 s** in Longform.

### Longform (Kurzgesagt/3B1B/Animagraffs, 5–20 min)
Kaltstart-Frage (0–30 s) → Kapitel à 1,5–4 min, jedes mit eigener Leitgrafik → Zwischenfazit → Auflösung → Ausblick/CTA. 3B1B: ein visuelles Objekt (das Netz) bleibt das ganze Video und wird umgebaut. Animagraffs: ein 3D-Modell, Explosionsansicht nach Bauteilen.

### Länge
- Short: 30–60 s (TikTok bis 3 min möglich; Erklär-Shorts der großen Kanäle meist 40–60 s).
- Opus-Prompts (116 „Explainer“): genannte Längen häufen sich bei **15 s, 30 s, 60 s**; Ausreißer 2–7 min (SQLite-Repo-Explainer @deedydas, KI-Geschichte 2 min @linke1427832).
- Longform: 8–20 min (Fireship-Sonderform „in 100 Seconds“: 2–3 min).

## 3. Unterformen

| Unterform | Bildsprache | Referenz | Bau bei uns |
|---|---|---|---|
| Kinetische Typo | Wörter SIND das Bild, Layout ordnet sich pro Satz neu | Optious Brand Video; Opus-Prompts @gdgtify „BUILD THE FLOOR“, @incognitoprince | Remotion/HTML-Canvas, ein `seek(t)` |
| Whiteboard/Doodle | Hand zeichnet live, schwarz auf weiß, Kamerafahrt über Tafel | RSA Animate „Drive“, minutephysics | Canvas-Strich-Reveal (Pfadlänge über Zeit), p5-brush-Skill |
| 2D-Infografik | flache Vektorwelt, ein Farbsystem, Charaktere + Daten | Kurzgesagt, 3Blue1Brown (Manim) | Remotion + SVG; Manim für Mathe |
| 3D-Explainer | ein Objekt, Explosionsansicht, Schnitt, Fluss-Partikel | Animagraffs „How a Car Engine Works“, Jared Owen | three.js/R3F (code lab), Kamerafahrt + Labels |
| Screen/UI-Walkthrough | Code/Screens + Memes im Schnelltakt | Fireship „in 100 Seconds“ | Screenrecording + Remotion-Overlays |
| Karten/Geo | Satellitenkarte, Grenzen zeichnen sich, Zoom von Welt auf Ort | RealLifeLore, Johnny Harris (Making-of: „How I Make My Maps“) | Mapbox/QGIS-Export oder d3-geo in Remotion |

## 4. Bildquellen + Lizenzlage
- **Selbst gebaute Grafik (Standard)**: SVG/Canvas/three.js aus Code. Keine Rechte Dritter, außer Schriften (Lizenz prüfen) und Icons (z. B. Lucide/Material = MIT/Apache).
- **Karten**: OpenStreetMap (ODbL, Attribution Pflicht), Natural Earth (Public Domain), NASA Blue Marble (gemeinfrei), Google Earth Studio (Attribution im Bild Pflicht, kommerzielle Nutzung eingeschränkt).
- **Daten**: Our World in Data (CC BY 4.0), Weltbank (CC BY 4.0), Destatis (Datenlizenz DE 2.0). Quelle im Bild oder in der Beschreibung.
- **Stock**: Pexels/Pixabay (freie Lizenz, keine Weitergabe als Stock), Storyblocks/Envato (Abo, Lizenz pro Projekt).
- **KI-Bilder**: nur als Textur/Hintergrund; bei realistisch wirkenden Szenen KI-Label auf YouTube/TikTok setzen.
- **Fremde Explainer-Ausschnitte**: nein. Nur als Referenz zerlegen.

## 5. Voiceover
- Stimme: ruhig-erzählend, neugierig, „Kurzgesagt-Ton“. DE: ElevenLabs „a narrator voice“ (storytelling-Einstellungen, speed 1.14) passt für Doku-Ton; für Erklär-Shorts eher eine hellere, schnellere Stimme testen.
- Tempo Richtwert: Short **~150–170 wpm** (DE), Longform **~130–150 wpm**. Mit `tighten.py` Pausen > 0,37 s auf 0,32 s, Lautheit −14,5 LUFS.
- Skript-Regel aus den Opus-Prompts (@Cryptoxorz): Neugier-Hook, kontraintuitiver Punkt, Alltagsanalogie, Fakten mit Primärquelle. Und (@stokebuilder): Text im Bild wortgetreu zur VO, nie Zahlen erfinden.

## 6. Captions
- Shorts: Ein-Zeilen-Captions ≤ 3 Wörter unter der Grafikzone, nicht drüber. Wenn die Grafik selbst Text trägt (Typo-Explainer), Captions weglassen oder minimal halten, sonst doppelt.
- Longform: keine eingebrannten Captions; Untertitel als SRT hochladen.
- Burn-in über PNG-Overlays (ffmpeg hier ohne libass/drawtext) oder direkt in Remotion.

## 7. Musik + SFX
- Leises Bett (−24 bis −28 LUFS unter VO), Ambient/Lo-fi-Pads; Kurzgesagt nutzt eigene Scores (Epic Mountain).
- SFX pro Grafik-Ereignis: Pop beim Erscheinen, Whoosh bei Kamerafahrt, Tick beim Zähler. In den Opus-Prompts sehr häufig: **Musik und SFX im Code synthetisieren** (Web Audio / Python), Schnitte auf Beat-Raster (120 BPM), FFT auf eigenem Mix.
- Lizenz: YouTube Audio Library, Epidemic Sound, Artlist; selbst synthetisiert ist frei.

## 8. Typische Grafiken + Transitions
- Grafiken: Maßstabsvergleich, Zähler mit Einheit, Zeitachse, Explosionsansicht, Fluss-Partikel (Luft, Geld, Daten), Vorher/Nachher, „Du bist hier“-Marker, Querschnitt.
- Transitions: Kamerafahrt durch das Objekt (Zoom-through, „Schreibtisch → Atom“-Prompts @acoramaa, @irinatoxi), Match-Cut über gleiche Form, Push mit Carrier-Element, Morph eines Elements in das nächste („one shape, never cut“ @verbove/@twoclipping). Harte Schnitte nur auf Beat.

## 9. Retention-Tricks
- Ein Objekt durch das ganze Video (Carrier), damit kein Szenenwechsel „neu anfängt“.
- Zahlen greifbar machen („1 Murmel = 1 Mio. Menschen“, @rneayan).
- Running Gag/Figur (Photon mit Persönlichkeit, @AstroTheWizard).
- Stilwechsel pro Kapitel nur, wenn er die Pointe ist (@emollick „Rekursion“, @nakazakifam).
- Ende = Anfang (Loop), damit Shorts zweimal laufen.

## 10. Was die 703 Opus-5.5-Prompts zeigen (Quelle: `refs/opus-5-5-videos`, MIT; Prompts gehören den X-Autoren)
Auswertung als Daten: `opus-prompts.json` (143 Einträge: 116 Kategorie „Explainer“ + 27 faceless-nahe aus anderen Kategorien).
- **Rendering** (Tags der 116 Explainer): Canvas 41, SVG 35, Three.js 19, GSAP 15, Shader 14, Audio 10, KI-Bild nur 3. Im Prompttext genannt: Remotion 16, HyperFrames 5, Manim 2.
- **Format**: Fast alles 16:9 oder ohne Angabe; nur 3 Explainer nennen 9:16. → Vertikale Erklär-Shorts sind in der Sammlung kaum vertreten.
- **41 von 116** sind nur Post-Text ohne echten Prompt (`prompt_partial`).
- Wiederkehrende Techniken:
  1. **Jeder Frame ist eine reine Funktion der Zeit** (`seek(t)`/`draw(t)`, keine CSS-Transitions, keine Timer, keine Zufallszahlen ohne Seed), gerendert mit Playwright + ffmpeg (@yankis0x, @parkerrex, @_koushikde_, @qianqiongge).
  2. **Zuerst Storyboard/Beat-Raster, dann Rendern**: STORYBOARD.md mit Zeit/Bild/Text/Transition pro Szene (@HenrygSing), Drahtgitter-Fassung pro Beat vor dem Design (@ArchiveExplorer), Standbild pro Beat prüfen (@yankis0x).
  3. **Score zuerst, Schnitt auf Beat**: Musik als Daten (BPM-Raster), alle Cuts auf Taktschläge (@dotey, @linke1427832, @iniyanai).
  4. **Simulation statt Zeichnung**: echter Random Walk, echte Bevölkerungsdaten, physikalische Kollisionen mit synchronisierten SFX (@AstroTheWizard, @rneayan, @cagrimbakirci).
  5. **HUD/Leitsystem**: feste Ecken für Kapitelnummer, Zeitachse, Jahreszähler (@dotey „Chinesische Zivilisation“).
  6. **Agentischer Ablauf**: Recherche mit Primärquellen → Skript → TTS → Render → eigene Stills prüfen → korrigieren (@Cryptoxorz, @tetsu_tetsu333, @michaelraspuzzi).
- Typische Stilwörter: „3b1b-style“, „Kurzgesagt × Pixar“, „storybook / colored pencil“, „hand-drawn whiteboard“, „paper collage“, „Apple keynote“, „Dribbble-level UI motion“.

## 11. Produktionspipeline (bei uns)
1. Thema → eine Kernfrage + 3 Belege mit Quelle (WebSearch, Primärquellen).
2. Skript 120–160 Wörter (Short) mit Beat-Markern; Freigabe.
3. VO: `scripts/tts.py` (ElevenLabs), `tighten.py` → `vo_words.json`.
4. Storyboard als Daten (Beat-Tabelle: Zeit, Bild, Grafiktyp, Transition) → ein Standbild pro Beat.
5. Build: Remotion (2D, Captions, Mockups) oder three.js (3D, code lab), alles frame-deterministisch.
6. Sound: SFX auf Grafik-Ereignisse, Musikbett, Mix −14 LUFS.
7. Kontaktbogen aus dem FERTIGEN Render (`sheet.py`), Safe Zones prüfen, Preview in Remotion Studio vor finalem Render.

## 12. Vorhanden vs. fehlt
**Vorhanden**: ElevenLabs-TTS + Pausen-Tightening (the storytelling pipeline), Scribe-Transkription (video-use), Caption-Systeme (Storytelling, V4/V5, Hook-Captions), Remotion-Komponenten (Tier-List, TikTok-Profil, Kommentar-Mockup, Swipe-Karussell), three.js-Welten (Stein, code lab), synthetisierte Musik (Showreel `tools/sound.py`), Transitions-Schema + Smooth-Check (`tools/check.py`), Kontaktbogen-Werkzeuge.
**Fehlt**: Karten-Baustein (Geo-Daten → animierte Grenze/Zoom), Whiteboard-Strich-Reveal-Komponente, Daten-Chart-Kit (Zähler, Balken, Maßstab) als wiederverwendbare Remotion-Komponenten, Manim-Setup, ein gemessener Frame-Breakdown eines vertikalen Erklär-Shorts, Pacing-Werte (Schnitte/min, wpm) aus echten Referenzen.

## Weitere geprüfte Links (nicht in refs.json)
- Kurzgesagt „How The Stock Exchange Works“ – https://www.youtube.com/watch?v=F3QpgXBtDeo
- Johnny Harris „How I Make My Maps“ (Making-of Karten-Workflow) – https://www.youtube.com/watch?v=GsojLuJpe_0
- minutephysics „This is Not a Rainbow“ – https://www.youtube.com/watch?v=9udYi7exojk
