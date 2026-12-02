# Hausregeln — Workflow und Qualität

Wie gearbeitet, gezeigt und abgenommen wird. Diese Regeln verhindern die teuersten Runden: Neustarts, Wiederholungsfehler, „du hast es nicht selbst gesehen“.
Format: Regel → `Prüfen:` → Herkunft (Lesson-IDs).

## Bevor gebaut wird
- **Brand, Sprache und Stil kommen aus der aktuellen Anfrage. Nie annehmen, dass es der letzte Kunde oder Deutsch ist.**
  Prüfen: Brand und Sprache stehen im Brief und stammen aus dieser Anfrage. — `L0034`
- **Vor dem ersten Grafik-Entwurf einen Kontaktbogen aus fertigen Renders oder der Referenz ansehen, nie aus Code raten.**
  Prüfen: Kontaktbögen von Referenz und eigenem Entwurf liegen vor. — `L0022`
- **Das Konzept-Gate nie abkürzen: vor dem Bauen eine ausgearbeitete Idee (Bildmetapher, roter Faden, Hook, Payoff) in zwei Richtungen + Storyboard mit dem Kunden. Eine Feature-Aufzählung ist keine Idee.**
  Prüfen: Konzept und Storyboard sind abgenommen, nicht nur gegen den Brief abgehakt. — `L0047`
- **Das Storyboard kommt immer als HTML-Vorschau: pro Szene ein echtes Höhepunkt-Still aus der Engine (echte Fonts), oben eine Zeitleiste, pro Szene eine Karte mit Zeit/VO/Bild/Text/Übergang. Offene Fragen stehen in einer Antwort-Box mit Vorher → Nachher-Stills und Alternativen.**
  Prüfen: `storyboard.html` existiert, jede Szene hat ein gerendertes Still, und die Seite ist im Browser geöffnet. — `L0074`
- **Design-Auswahl nie als abstrakte Tafel (Farbfelder, Platzhalter-Kästchen) zeigen: pro Look 2–3 echte gerenderte Szenen DIESES Videos groß nebeneinander, jede mit 1–2 Sätzen dazu, was man sieht und wie es sich bewegt. Übergänge nur als echte Render-Clips im Look oder gar nicht.**
  Prüfen: Die Design-Seite enthält nur Renders aus dem Projekt + Erklärtext pro Bild. — `L0048`
- **Showcase oder Testvideo nie von Null in generischem Code bauen: abgenommene, gemessene Bausteine wiederverwenden. Glas gehört über detailreichen Inhalt, jede Szene ist eine eigene Welt, es gibt keinen Platzhalter-Inhalt. Grüne QA heißt nicht, dass das Bild gut ist.**
  Prüfen: Kontaktbogen Render vs. Referenz nebeneinander. — `L0046`
- **Neues Video derselben Reihe: Technik und Code der abgenommenen Bausteine wiederverwenden, aber NIE dieselben Bildwelten, Motive, denselben Hook oder Material des Vorgängers (auch nicht als Filmstreifen oder Thumbnail).**
  Prüfen: Storyboard und Kontaktbogen enthalten keine Szene, kein Motiv und kein Bild aus dem Vorgänger-Final. — `L0069, L0072`

## Nachbau einer Referenz
- **Beim 1:1-Nachbau wird nichts geschätzt: jedes Element wird pro Frame gemessen (Position, Größe, Drehung, Farbe, Blur, Timing, auch die Bewegung, nicht nur Form). Gearbeitet wird mit Buildern pro Szene und unabhängigen Prüfern (Position / Farbe / Übergang + ein Onset-Prüfer mit NIEDRIGER Schwelle, der blasse Elemente und Buchstabenhöhe/-schräge pro Frame misst). Gezeigt wird erst nach der Messtabelle.**
  Prüfen: Messtabelle Original vs. Nachbau pro Element; Onset-Delta ≤ 1 f. — `L0042, L0062, L0150`
- **Vor jedem Nachbau JEDES Bild der Referenz ansehen (Kontaktbogen bei voller Bildrate), nicht nur 1 Bild/s. Qualität nur an Frames in ≥ halber Auflösung nebeneinander beurteilen, denn Thumbnails verstecken die Lücke.**
  Prüfen: Kontaktbögen aller Bilder des Abschnitts liegen vor dem Bau im Projekt. — `L0146`
- **Der Builder-Bericht ist keine Abnahme: der Lead schaut vor jeder Vorlage selbst Crops neben dem Original an (bemängelte Bereiche + Hintergrund/Requisiten an 3–4 Frames). Er achtet auf Ebenenreihenfolge, durchgehende Linien, Bodenkontakt und Halos.**
  Prüfen: Crops Original | Nachbau liegen vor jeder Vorlage. — `L0066`
- **Nachbau für einen eigenen Generator: Text, UI, Karten und Pills werden als gebaute Elemente angelegt (Font, div/SVG, Shader), nicht aus dem Original ausgeschnitten. Nur Fotos, App-Icons und Logos bleiben Bild.**
  Prüfen: In der Asset-Liste sind keine Text- oder UI-PNGs aus Originalframes referenziert. — `L0064`
- **Großer Nachbau mit parallelen Buildern: die Dateien VOR dem Start aufteilen (eine Datei pro Builder, gemeinsame Figuren-/Kit-Dateien read-only), eine Brief-Datei mit Pflicht-Prüfliste, ein eigener Bundle-Ordner, Concurrency 2, Clips ≤ 30 f, Platz auf der Platte im Blick. Builder melden Konflikte mit Kundenregeln, statt sie zu entscheiden. Zum Polieren eignen sich 4 Read-only-Prüfer (je ~430 Frames, jedes 3. Frame), dann ein Builder pro Szenenblock.**
  Prüfen: Vor dem Start hat jede Datei genau einen Besitzer. — `L0185, L0206`
- **Ein Fehler im geteilten Bauteil wird an der Quelle gefixt, nie nur im Wrapper einer Szene, und dann in allen Szenen geprüft, die das Bauteil nutzen.**
  Prüfen: Nach jedem Fix: liegt die Ursache im geteilten Rig/Kit? — `L0067`
- **Beim Stoppen eines Nachbaus den Stand so sichern, dass „weitermachen“ ohne Nachfragen läuft: Code-Snapshot, Messnotizen, Prüferberichte und `RESUME.md` an einem dauerhaften Ort, nicht im Scratch-Ordner.**
  Prüfen: `RESUME.md` existiert außerhalb des Scratch-Ordners. — `L0045`
- **Erfundene Behauptungen aus fremden Referenzen kommen nicht ins eigene Skript. Beim Skriptvorschlag wird gesagt, was weggelassen wurde.**
  Prüfen: Jede Aussage im Skript ist im Bild sichtbar oder allgemein belegbar. — `L0240`

## Zeigen und Abnehmen
- **Vor dem Rendern eine Vorschau zeigen (Studio, Stills, Range-Preview) und auf Freigabe warten. Finale Renders nur auf Ansage. Danach Exit-Code und Datei-mtime prüfen.**
  Prüfen: Final-Render erst nach ausdrücklichem „rendern“. — `L0003, L0030`
- **Feedback zu einem Part gilt als Stilregel fürs ganze Video: vor jedem neuen Part alle bisherigen Feedback-Runden als Ja/Nein abhaken.**
  Prüfen: Die Checkliste aller Feedback-Punkte des Projekts ist abgehakt. — `L0025`
- **Nach der Abnahme („sehr gut, nur ein paar Kleinigkeiten“) werden nur die genannten Punkte gefixt, keine neuen Prüfer- oder Builder-Runden.**
  Prüfen: Nach der Abnahme gibt es nur Änderungen zu genannten Punkten. — `L0063`
- **„Nur X ändern“ heißt NUR X ändern: Kurve, Dauer, Blur und Unterlage der abgenommenen Transition bleiben exakt. Vorher die abgenommenen Frames sichern und nach dem Umbau Frame für Frame dagegen vergleichen.**
  Prüfen: Tempo pro Frame neu vs. abgenommen; Diff außerhalb der geänderten Elemente < 2/255. — `L0224`
- **Vorschau-Renders aufräumen: verbessert eine neue Version die letzte, wird die vorherige Render-Datei gelöscht. Quellen (Code, Projektdateien, 3D-Einzelbilder, Assets, Ton) und Finals werden nie angefasst.**
  Prüfen: Pro Abschnitt liegt nur die neueste Vorschau-mp4, die Quellen sind vollständig. — `L0170`
