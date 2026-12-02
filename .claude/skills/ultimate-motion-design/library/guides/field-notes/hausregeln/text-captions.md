# Hausregeln — Text, Hook, Captions, Handschrift

Typografie im Bild: Text-Hook, Caption-System, kinetische Wörter, Tippen, Handschrift. Gemessene Caption-Timings stehen in `../craft.md` (Captions).
Format: Regel → `Prüfen:` am Render → Herkunft (Lesson-IDs).

## Hook
- **Der Text-Hook greift den gesprochenen Wortlaut auf (ein markiertes Kernwort). 2–4 Varianten vorschlagen und wählen lassen. Hook und VO wirken als Einheit stärker.**
  Prüfen: Der Hook-Text enthält Wörter aus dem ersten VO-Satz. — `L0006`
- **Nicht jeder Hook nach demselben Typo-Muster bauen (z. B. „oben kursive Serif, unten fett“): ein wiederholtes Muster lässt alle Videos in den ersten 50 ms gleich aussehen. Eine Serifenschrift steht dort, wo sie etwas bedeutet.**
  Prüfen: Die Typo-Figur des Hooks unterscheidet sich von der der letzten Builds. — `L0007`
- **Einleitende Satzteile nie als zwei gleich große kleine Zeilen oben links stapeln, sondern Größenkontrast bauen: das Subjekt riesig (Display-Schrift, Buchstaben fallen ein), der Rest klein in EINER Zeile darunter, das Schlüsselwort farbig.**
  Prüfen: Haupt- und Nebenzeile haben mindestens 3:1 Größenunterschied. — `L0104`

## Caption-System
- **Ein Caption-System fürs ganze Video, auch im Hook: 1 Zeile, max. 3 Wörter, feste Stelle unter dem Kopf (Brust), nie darüber, keine schiefen Einzelwörter.**
  Prüfen: Captions überall auf gleicher y-Position, ≤ 3 Wörter, keine schiefen Endzustände. — `L0008`
- **Eine Schriftfamilie fürs ganze Video (+ höchstens ein bewusster Akzent). Die Markenschrift wird als Datei per FontFace geladen, nie nur über `fontFamily`, sonst greift still ein Fallback und der Kunde sieht es sofort.**
  Prüfen: Keine Schriftfamilie im Build ohne geladene Datei; max. 1 Familie + Akzent. — `L0010, L0036`

## Kinetische Wörter
- **Text steht lesbar da, wenn das Wort gesprochen wird: die Einblendung (Blur/Opacity/Feder) wird ~0,12 s VOR dem Wortanfang ausgelöst, zentral im Text-Helper statt pro Wort.**
  Prüfen: Im Frame beim Wort-Onset ist das Wort schon scharf und deckend. — `L0096`
- **Text nie als Block oben links: Wörter verteilen sich um das Motiv, das Keyword steht groß an der Ecke des Hauptobjekts. Jedes Schlagwort bekommt einen anderen Einstieg (Blur-Rise, Letter-Rise mit Überschwinger, Defocus-Land, Diagonal-Slide, Durchstreichen) und landet mit Feder statt linear.**
  Prüfen: Kein Lead-Text dauerhaft oben links; mind. 3 verschiedene Einstiege pro Szene; die Landungen zeigen Überschwinger. — `L0075, L0081`
- **Wörter um ein Objekt (Monitor, Produkt) nie achsparallel daneben parken: jedes Wort ist leicht schräg (3–8°, jedes mit anderem Winkel und Vorzeichen) und überlappt teilweise das Objekt.**
  Prüfen: Im Standbild steht kein Wort auf 0°, und mindestens die Hälfte überlappt die Objektkante. — `L0050` (Ausnahme: rote Marker-Boxen bleiben gerade, siehe `design-farbe-layout.md`)
- **Text, der in einer schnellen Kamera- oder Swipe-Ankunft erscheint, hängt nicht an der Welt: er bekommt einen eigenen weichen Einstieg (Gleiten 0,75 s easeOutCubic, Deckkraft + Unschärfe ~0,45 s). Der Welt-Anker greift erst, wenn die Kamera ruhig ist.**
  Prüfen: Jedes 2. Frame: das Wort braucht ≥ 10 Frames bis voll sichtbar, Sprung pro Frame < 60 px. — `L0092`
- **Nach einem Swipe kommt der erste Text in Swipe-Richtung herein (horizontal, kritisch gedämpft, τ ~0,075 s, KEIN Überschwinger, sonst laufen die Wörter ineinander), das Folgewort 2 f versetzt. Die alte Zeile geht auf der ANDEREN Achse raus und ist weg, bevor das neue Wort ihre Position erreicht.**
  Prüfen: Bild für Bild über die Naht: kein Bild, in dem sich altes und neues Wort berühren; der Wortabstand ist nie kleiner als in Ruhe. — `L0223, L0225`
- **Text über einen Schnitt weiterführen: ein hervorgehobenes Wort bleibt an exakt derselben Bildposition in derselben Schrift stehen, nur die neuen Wörter kommen dahinter.**
  Prüfen: Letztes Bild vor dem Schnitt über das erste danach legen: gleiche Position (±2 px), Schrift, Größe und Farbe. — `L0189`
- **Aufzählung „Nicht X, nicht Y, nur Z“ bleibt reine Typo mit Durchstreichen in Akzentfarbe. Keine UI-Karten darunter, außer nach einem A/B-Vergleich.**
  Prüfen: Bei Negations-Aufzählungen stehen nur Text und Strich im Bild. — `L0229`

## Tippen
- **Bei einer Tipp-Animation belegen nur schon getippte Zeichen Platz (noch nicht getippte gar nicht rendern statt `opacity: 0`). Der Cursor ist beim Tippen durchgehend sichtbar und blinkt nur in Pausen.**
  Prüfen: Im Standbild mitten im Tippen steht der Cursor direkt hinter dem letzten sichtbaren Zeichen. — `L0113`

## Handschrift
- **Handschrift nie aus einer Schreibschrift-Font setzen: sie wird als Stiftpfad gezeichnet (geglättet, leichtes Zittern, Schräglage, Abstrich dicker) und als Schreib-Animation aufgebaut.**
  Prüfen: Keine Script-Font im Build; die Schrift wächst sichtbar Strich für Strich. — `L0148`
- **Immer nur EIN Stift gleichzeitig: Wörter werden nacheinander getaktet, jeder Buchstabe ist fertig, bevor der nächste beginnt. An Kreuzungen werden Äste, die nicht nach rechts weiterführen (Schleifen, a-Bauch, Abstriche), sofort geschrieben. In Kurven wird es langsamer, beim Absetzen gibt es eine Pause, und die Stiftspitze ist scharf.**
  Prüfen: Kontaktbogen mit 15 Schritten: pro Bild höchstens eine wachsende Stiftspitze, nichts wird am Wortende nachgereicht. — `L0187, L0188`
- **Krakel in einer Referenz sind meist echte geschriebene Wörter: jedes Bild ansehen und mitlesen. Im Nachbau Text-Unschärfe und Deckkraft pro Bild messen, Ebenen-Reihenfolge (Text über/unter Objekt, Stift über Buchstaben) und Typografie exakt übernehmen (’ statt ').**
  Prüfen: Crop Original über Nachbau beim Einblend-Bild und bei jedem Element, das den Text kreuzt. — `L0146, L0147`
