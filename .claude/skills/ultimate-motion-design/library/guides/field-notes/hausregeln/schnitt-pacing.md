# Hausregeln — Schnitt und Pacing

Schnitt, Pausen, Zoom-Punches, Takt und Videoende. Gemessene Detailwerte zu Spine, Blick und Pausen stehen in `../craft.md`; hier steht der Geschmack.
Format: Regel → `Prüfen:` am Render → Herkunft (Lesson-IDs).

## Einstieg
- **Die ersten 3–5 s entscheiden: ab Frame 1 bewegt sich etwas Starkes (saubere Motion Graphics), nicht nur ein Text-Hook.** Stillstand am Anfang kostet Zuschauer.
  Prüfen: Kontaktbogen der ersten 5 s: bewegt sich ab Frame 1 etwas Starkes? — `L0005`

## Pausen
- **Talking Head: natürliche Sprechpausen bleiben drin. Nur Versprecher, Fehlstarts und lange Dead-Air kommen raus. Zu straff wirkt gehetzt.**
  Prüfen: Keine Satz-zu-Satz-Pause unter ~0,15 s weggeschnitten. — `L0020`
- **VO unter Animation: Pausen HÖRBAR messen (Pegel > max − 25 dB = Sprache; bei −45 dB zählt Ausklang/Atem als Sprache). Innerhalb eines Satzes, den eine laufende Animation trägt, sind es ~0,12 s, an Satzenden ~0,28 s. Gekürzt wird nur in echten Stillen und nur in deren Mitte, mit 25 ms Gleichleistungsblende. Keine zwei Takes zusammenstückeln.**
  Prüfen: Lücken zwischen Phrasen bei −25 dB gemessen: im Satz ≤ 0,15 s, am Satzende 0,25–0,3 s, und die Naht ist unhörbar. — `L0118, L0117` (`L0118` ersetzt die −45-dB-Schwelle aus `L0117`)
- **Nach dem Pausenkürzen das Bild per Zeit-Warp an die neuen Satzanfänge binden: PCHIP durch die akustisch gemessenen Phrasen-Einsätze, nicht durch Whisper-Wortzeiten, sonst ruckelt das Tempo.**
  Prüfen: Das Warp-Tempo je Abschnitt liegt bei 0,9–1,15. — `L0117`
- **VO nach Referenz: zuerst die Hook-Länge, die Pausen IM Hook und die Lücke Hook → nächster Satz mit dem eigenen Take vergleichen. Eine zu lange Innenpause im Hook macht alles danach zu spät. In der Stille kürzen, keine Wörter schieben.**
  Prüfen: Tabelle Hook-Dauer / Innenpausen / Lücke, Referenz vs. Take. — `L0144`

## Takt und Musik
- **Montage zur Musik nicht stur auf ein Viertelraster schneiden: die hörbaren Akzente messen (Hi-Hat/Snare/Crash) und darauf schneiden. Das Schnittbild ist `floor(Beat × fps)`, nie ein Frame danach. Zum Aufbau hin dürfen sich die Schnitte verdichten.**
  Prüfen: Liste Schnitt-Frame vs. gemessenem Akzent; Onsets im Hoch- und Tiefband getrennt ausdrucken. — `L0194`
- **Soll ein Übergang „wie in der Referenz auf dem Beat“ sitzen: den DROP im Tiefband (< 150 Hz, Energiesprung) messen und gegen die Referenz kreuzkorrelieren, nicht die Hi-Hats. Ist die Musik deckungsgleich, werden die Bildnummern der Referenz 1:1 übernommen.**
  Prüfen: Tiefband-Onset beider Tonspuren + Lag ausgeben; das Schlüsselbild des Übergangs ist das Referenzbild ±0. — `L0198`
- **Wort-Timing nie schätzen: bei gleichem Song das Beat-Raster messen (Kick-Zeiten per Regression) und die betonten Wörter auf dieselben Schläge wie in der Referenz legen. Verschoben wird nur in Sprechpausen, nie im Wort.**
  Prüfen: Tabelle Wort → Referenz-Schlag → eigener Onset, Abweichung < 0,1 s. — `L0143, L0141`

## Zoom als Schnitt
- **Talking Head: oft kurze Zoom-Punches rein. Raus wird hart auf 1,00 geschnitten, nie rausgefahren. Mehrere Punches hintereinander als Treppe sind ok.**
  Prüfen: Kein Zoom-Out als Fahrt im Talking-Head-Teil. — `L0019` (Kurvenwerte für Zoom-Fahrten: `motion.md` §2, `L0018`)

## Ende
- **Das Video endet direkt nach dem letzten Wort, die Zuschauer swipen, sobald die Story vorbei ist. Liefert der Kunde ein festes Frame-Raster (z. B. Ende auf `X + 28/60 s` bei 60 fps, so wie ein NLE `ss:28` anzeigt), wird es exakt getroffen.** Mindestausklang: siehe `../craft.md` (Pauses).
  Prüfen: `ffprobe nb_frames` = Soll-Frames. — `L0031`
