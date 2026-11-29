# Hausregeln: Geschmack eines erfahrenen Editors, als Regeln mit Prüfung

## Was das ist
Ein erfahrener Short-Form- und Motion-Editor hat in rund 240 Korrekturrunden an echten Produktionen gesagt, was ihm nicht gefällt und warum: „sieht robotisch aus“, „der Übergang ist nicht seamless“, „klingt billig“. Jede Korrektur wurde als Lesson gespeichert, mit Regel, Grund und Prüfkriterium. Diese Dateien sind die destillierte, teilbare Fassung davon:

- **~190 Regeln aus 231 Lessons.** Duplikate und Beinahe-Duplikate sind zusammengeführt. Wo sich Lessons widersprechen, gilt die neuere, und die ältere ist als „ersetzt“ markiert.
- **Neutralisiert:** keine Kunden-, Personen-, Kanal- oder Projektnamen, keine privaten Pfade. Regeln, die nur für ein bestimmtes Kundenprojekt galten, fehlen.
- **Jede Regel hat konkrete Werte** (px, s, dB, Frames, Kurve), eine Zeile `Prüfen:` für die Kontrolle am Render und die Lesson-IDs (`L0xxx`) zur Rückverfolgung.

Der Unterschied zu den anderen Field Notes: `../craft.md`, `../sound.md`, `../tools.md` usw. sammeln **gemessenes Wissen** (was in Produktionen gemessen wurde). Die Hausregeln sammeln **Geschmack**, also das, was ein anspruchsvoller Kunde abgelehnt oder abgenommen hat. Beide ergänzen sich. Wo eine Regel nur eine gemessene Notiz wiederholen würde, verweist sie darauf.

## Wie der Skill sie benutzt
1. **Vor dem Bauen** die Datei des Bereichs lesen, der gerade dran ist (Tabelle unten). Bei Bewegung immer `motion.md` §0–3, bei jeder Vorschau `workflow-qualitaet.md` (Zeigen und Abnehmen).
2. **Beim Bauen** die Werte als Startwerte nehmen. Eine gemessene Referenz oder ein ausdrücklicher Wunsch des Nutzers geht immer vor. Die Regeln sind der Standard, wenn nichts anderes gesagt ist, kein Gesetz gegen die Referenz.
3. **Vor jeder Vorschau** die `Prüfen:`-Zeilen der betroffenen Regeln am **gerenderten Bild** abarbeiten (Geschwindigkeit pro Frame, Kontaktbogen über Nähte, Crops neben dem Original, Pegelmessung). Erst zeigen, wenn alles grün ist. Der Nutzer soll nicht die Qualitätskontrolle sein.
4. **Neue Korrektur vom Nutzer:** als Lesson speichern. Gilt sie allgemein, gehört sie hier in die passende Datei, mit ID und Prüfkriterium.

## Index

| Datei | Bereich | Regeln |
|---|---|---|
| [motion.md](motion.md) | Master-Regel, robotische Fehler, Kurven nach Rolle (Kamera/Zoom/UI-Landung), Nähte und Übergänge, Kamera auf Sprache, Motion Blur, Muster (Explosion, Ring, Linse, Pfeile) | 47 |
| [schnitt-pacing.md](schnitt-pacing.md) | Einstieg, Pausen (Talking Head vs. VO unter Animation), Schnitt auf Beat/Drop, Zoom-Punches, Videoende | 10 |
| [text-captions.md](text-captions.md) | Text-Hook, Caption-System, kinetische Wörter und Timing, Text über Swipes und Schnitte, Tippen, Handschrift | 16 |
| [sound.md](sound.md) | SFX ab der ersten Vorschau, echte statt synthetischer Sounds, Whoosh-Pegel, Ticks/Zähler, Betten/Atmo, UI-Look, TTS, Referenz-Musik | 19 |
| [design-farbe-layout.md](design-farbe-layout.md) | 9:16-Layout und Safe Zones, Grafik-Form, Farbe/Vignette/Glas, echte Software-UI und Mauszeiger, Markierungen | 22 |
| [3d.md](3d.md) | Wann 3D, Bild füllen, Raum und Licht, Realismus (Blender, Physik, Screens), Text in 3D, Übergaben zwischen Engines | 13 |
| [figuren-2d.md](figuren-2d.md) | Gezeichnete Figuren: Gelenke/Boden, Arme, Proportionen, Gesicht/Blick, Licht/Ränder, Tiefe und Physik | 24 |
| [workflow-qualitaet.md](workflow-qualitaet.md) | Konzept-Gate, Storyboard/Design zeigen, Nachbau mit Buildern und Prüfern, Abnahme, „nur X ändern“, Aufräumen | 20 |
| [werkzeug-fallen.md](werkzeug-fallen.md) | Stille Fehler: ffmpeg `-t`, NLE-Cache, `backdrop-filter` unter `scale()`, SVG-Filter-Region, FBX vs. OBJ, zsh-Env, Messschwellen | 10 |
| [formate.md](formate.md) | Nur für eine Video-Art: `rawcut`, `talking_head`, `varianten`, `storytelling`, `faceless`, `bekenntnis`, `motion-showcase` | 10 |

## Die zehn wichtigsten Regeln (wenn nur Zeit für eine Seite ist)
1. **Beim ersten Zeigen clean**: vor jeder Vorschau die Geschwindigkeit pro Frame messen und einen Kontaktbogen über jede Naht ansehen. — `motion.md` §0
2. **Kein Stillstand, kein Geschwindigkeitssprung**: eine Bewegung ist eine Formel, Übergaben behalten ~60 % Restgeschwindigkeit, der Tempo-Peak liegt auf der Naht (±15 %). — `motion.md` §1, §3
3. **Kurve nach Rolle**: Kamera easeInOut ohne Feder, Zoom rein ~9 f und raus langsam, UI-Landung als Feder mit 1–3 % Überschwinger, nie linear. — `motion.md` §2
4. **Nie hart zwischen Grafiken schneiden**: Morph, Push-through oder ein Swipe in Richtung der laufenden Bewegung, und die Naht ist pixelgleich (< 5 px). — `motion.md` §3
5. **Motion Blur auf allem**, auch auf Text, ab ~15–20 px/Frame. — `motion.md` §5
6. **Text steht, bevor das Wort fällt** (~0,12 s vorher). Es gibt ein Caption-System, und Text ist nie ein Block oben links. — `text-captions.md`
7. **Sound ab der ersten Vorschau**: echte Library-Sounds, großer Whoosh auf jedem Übergang, keine Riser, keine synthetischen Pops. — `sound.md`
8. **Das Bild zeigt, was gesagt wird**, und wiederholt nicht die Caption. Genannte Software erscheint mit ihrer echten Oberfläche. — `design-farbe-layout.md`
9. **Abgenommenes wiederverwenden, nicht neu erfinden**: Code 1:1 portieren, und bei „nur X ändern“ wirklich nur X ändern, mit Frame-Diff gegen den abgenommenen Stand. — `motion.md` §0, `workflow-qualitaet.md`
10. **Messen statt schätzen beim Nachbau**: jedes Bild ansehen, jedes Element messen, unabhängige Prüfer, Crops in voller Auflösung. Ein Builder-Bericht ist keine Abnahme. — `workflow-qualitaet.md`

## Nicht übernommen
4 Lessons fehlen absichtlich (`L0037, L0038, L0040, L0155`). Das sind die Auslieferungs- und Mockup-Vorgaben eines bestimmten Kunden bzw. Kanals und ein Requisit aus einem einzelnen Video. 5 zurückgezogene Lessons (`status: retired`) wurden ignoriert.
