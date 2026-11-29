# Hausregeln — Motion (Kurven, Übergänge, Kamera, Blur)

Gilt für jede bewegte Grafik, Kamerafahrt und jeden Szenenwechsel. Die erste Regel ist die Sammelregel: alles darunter ist ihr Kleingedrucktes.
Format: Regel → `Prüfen:` am Render → Herkunft (Lesson-IDs).

## 0. Master-Regel
- **Übergänge, Morphs, Kurven und Pacing müssen beim ERSTEN Zeigen clean sein. Vor jeder Vorschau mit Bewegung diese Datei am gerenderten Bild abarbeiten.** Der Kunde soll nicht die Qualitätskontrolle sein.
  Prüfen: Geschwindigkeit pro Frame (Kamera + Hauptobjekt) ausgeben: keine Null-Frames mitten in Bewegung, kein Knick. Dazu ein Kontaktbogen mit jedem 2. Frame über jede Naht. — `L0220`
- **Gibt es schon eine abgenommene Umsetzung derselben Bewegung, wird ihr Code 1:1 portiert (Kurve, Dauer, Zoom, Text-Animation, Blur-Render), nur mit Maßstabsfaktor skaliert. Nicht neu erfinden, Werte nicht schätzen.**
  Prüfen: Kurven, Dauern und Offsets im neuen Code sind identisch mit dem abgenommenen Code (nur `xK` skaliert). — `L0212, L0214`
- **„Clean/smooth“ heißt nicht schneller: Animationsdauern bleiben ruhig, gekürzt werden nur die Pausen zwischen den Beats.**
  Prüfen: Keine Animationsdauer gegenüber der abgenommenen Fassung verkürzt, keine lineare Hauptbewegung. — `L0013`

## 1. „Robotisch“: diese Fehler nie zeigen
- **Kein toter Halt: eine Animation, die früh fertig ist und dann steht, wirkt wie eine Pause. Die Bewegung läuft bis zum nächsten Beat weiter (Kriechen/Drift).**
  Prüfen: Keine Still-Runs > 8 f mitten in einer Szene. Im Nachbau ist nie mehr als ~0,4 s Standbild erlaubt, und der Anfang ist am energischsten. — `L0014`
- **„Nicht smooth“ liegt fast immer an der Kurve, nicht am Zeitpunkt: der Eingang hängt am Fortschritt des Ausgangs. Ein gleicher Startframe reicht nicht.**
  Prüfen: Bei jedem Übergangspaar ist der Eingang an den Progress des Ausgangs gekoppelt. — `L0017`
- **Eine Bewegung ist EINE Formel: Fahrt und Kriechen werden ab Frame 0 addiert (z. B. `Ziel − Sprung·e^(−t/τ) + Kriech·t`). Nie Fahrt, dann Zoom, dann angehängtes Kriechen nacheinander. Bei einer Fahrt über ein Foto bleibt der Zoom während der Fahrt konstant.**
  Prüfen: Die Kamera-Geschwindigkeit pro Frame hat keinen Knick (Velocity-Jumps = 0). — `L0049`
- **Nichts friert ein: auch eine abgehende Ebene läuft weiter (t weiterlaufen lassen), selbst wenn sie gerade ausblendet.**
  Prüfen: Um die Naht gibt es keine Frames mit Null-Delta. — `L0123`
- **Mehrere Elemente kommen 2–4 f versetzt und in unterschiedlicher Tiefe, nie als flacher Gesamt-Fade.** Entrances sind ease-out, Exits ease-in, nichts ist linear.
  Prüfen: Die Onsets der Elemente liegen im Kontaktbogen 2–4 f auseinander. — `L0120, L0220`

## 2. Kurven nach Rolle
- **Kamera: langsam → schnell → langsam (easeInOut, Tempo 0 an beiden Enden), nie Feder oder Sprungantwort als Kamerakurve. Nachfedern höchstens 2–3 % NACH dem Auslaufen, die Kamera überschwingt sonst nie.**
  Prüfen: In der Geschwindigkeitskurve sind erster und letzter Frame ~0 und das Maximum liegt in der Mitte. Kein Overshoot im Kamerapfad. — `L0053, L0016, L0120, L0193`
- **Sehr kurze Kamerafahrt (< 0,5 s): easeOutQuint statt easeInOut, weil das Anfahren bei so wenigen Frames stottert. Die Kamera ist ab Frame 0 in Bewegung, der Weg bleibt kurz (~800 px), 12 Unterbilder mit 360°-Verschluss.**
  Prüfen: In der px/Frame-Liste ist jeder Wert ~0,6–0,8 × sein Vorgänger, ohne Sprung. — `L0211`
- **Zoom rein schnell (~9 f easeOut + leichtes Weiterkriechen), Zoom raus langsam und linear über das ganze Segment. Ein Opener darf zweistufig laufen (130 → 110 → 100 %).**
  Prüfen: Zoom-In ≤ 10 f, danach kein Einfrieren. — `L0018`
- **Objekt-/UI-Landung: gedämpfte Feder MIT Startgeschwindigkeit (schießt sofort los, kein Ease-in), ganz leichter Überschwinger 1–3 % (ζ ≈ 0,76–0,8), ein weicher Rückweg, Form-Nachschwingen ≤ 3 %.** Größere Überschwinger (3–8 %) nur, wenn die Referenz sie zeigt.
  Prüfen: Die Kurve überschreitet das Ziel um 1–3 % und es gibt keinen sichtbaren zweiten Rückschwinger. — `L0120, L0122, L0193, L0220` (ersetzt die 3–8 % aus `L0016` und die 5–8 % aus `L0097` als Standard)
- **Neue Flächen oder Farben (Boden, Panel) kommen als Objekt mit Feder ins Bild, nie als harte Kante, die nur von der Kamerafahrt hereingeschoben wird.**
  Prüfen: Die Kantenposition pro Frame zeigt einen Überschwinger. — `L0097`
- **Gegen robotische Bewegung (Squash & Stretch): 6 f vor dem Start ~10 % der Objektgröße gegen die Laufrichtung ausholen (+12 % breit / −12 % flach), in der Fahrt mit dem Tempo strecken (bis +22 % lang / −8 % hoch), die Landung geht kaum übers Ziel.**
  Prüfen: Im Kontaktbogen sind Ausholen und Streckung sichtbar. — `L0120`
- **Eine fremde, gemessene Bewegung wird nicht 1:1 übernommen, wenn das Video schon eine eigene Bewegungssprache hat. Die eigene Fahrt bleibt, nur einzelne Zutaten der Referenz kommen dazu (z. B. Kantenversatz 1–1,5 f).**
  Prüfen: Die neue Bewegung neben den Nachbarszenen ansehen: gleiche Kurvenfamilie? — `L0122`
- **Cursor und Zeiger fliegen auf einer gebogenen Bahn (Bezier) mit Minimum-Jerk-Tempo und bremsen auf dem Ziel ab, nie als gerade Diagonale.**
  Prüfen: Der Cursor-Pfad hat einen Bogen und bremst am Ziel. — `L0015, L0231`

## 3. Übergänge und Nähte
- **Zwischen Grafiken wird nie hart geschnitten: Push-through-Z, Morph eines Elements oder Swipe in Richtung der laufenden Bewegung.**
  Prüfen: Keine Grafik→Grafik-Naht ohne Übergang. — `L0012`
- **Der Geschwindigkeits-Peak liegt AUF der Naht: der Ausgang beschleunigt mit Ease-in in die Naht (2–13 f), das eingehende Objekt übernimmt exakt Tempo und Richtung und landet danach (13–34 f). Es ist eine stetige Kurve ohne Neustart aus dem Stand, auch der Hintergrund behält sein Tempo.**
  Prüfen: 2 f vor und 2 f nach jeder Naht Geschwindigkeit und Richtung messen: Abweichung < 15 %. — `L0107` (Landung als Feder statt Expo-out, siehe §2, `L0193`)
- **Eine Fahrt, die in die nächste Szene oder Engine übergibt, endet nie auf Tempo 0: am Übergabepunkt bleiben ~60 % Restgeschwindigkeit (Hermite mit Endsteigung). Die Folgeszene übernimmt Position + Tempo (finite Differenz der exportierten Pose) und bremst selbst aus. Danach exponentiell weiterkriechen (τ ~10 f).**
  Prüfen: Die Log-Zoomrate im letzten Frame vor der Naht ≈ erster Frame danach. Die tblend-Differenz über die Naht hat keinen Frame ~0 und keinen Sprung. — `L0051, L0085, L0123`
- **Die Naht ist pixelgleich: letzter Frame alt = erster Frame neu (Inhalt deckungsgleich), nie ein harter Schnitt auf einen neu gerahmten Frame. Wechselt die Engine, startet die Folgeszene exakt in der exportierten Kamerapose und blendet in den letzten ~0,3 s WÄHREND der Bewegung über (oder kurz mit 4 f, sobald beide Bilder deckungsgleich sind).**
  Prüfen: Letzter und erster Frame übereinandergelegt: Versatz < 5 px, Luminanzkurve ohne Sprung. — `L0078, L0080, L0085`
- **Der Szenenübergang führt die laufende Kamerabewegung fort: fährt die Kamera seitwärts, kommt ein Swipe in dieselbe Richtung. Kein Aufreißen und kein Effekt-Übergang.** Vor einem Swipe läuft die Kamera schon in Swipe-Richtung an, nie aus ruhiger Pose swipen.
  Prüfen: Die Richtung des Übergangs ist gleich der Richtung der Fahrt davor. Die Kamera-x-Geschwindigkeit steigt monoton bis zum Schnitt, ohne dunkle Lücke. — `L0086, L0088`
- **Swipe im Premium-UI-Stil ist KEIN Vollbild-Wisch: die alte Szene driftet exponentiell beschleunigend (×1,22/f, gesamt nur ~200 px bei 1920 Breite). Harter Schnitt bei Spitzentempo ~45 px/f mit Blur, die neue Szene startet mit ~55 px/f in gleicher Richtung und bremst exponentiell aus (×0,83/f, ~17 f, ~300 px). Die Ränder werden durch Überbreite oder leichte Skalierung abgedeckt.**
  Prüfen: phaseCorrelate pro Frame: Tempo steigt bis zum Schnitt, bleibt gleich und fällt dann. Keine schwarzen Ränder. — `L0125`
- **Bei Swipe- und Wegschieß-Übergängen bleibt das abgehende Objekt voll deckend, solange es beschleunigt. Erst die letzten ~5 Frames vor der Naht ausblenden.**
  Prüfen: Die Naht-Frames neben der Referenz: Deckkraft gleich bis kurz vor dem Schnitt. — `L0111`
- **Dreh-Transitions brauchen ein konkretes Objekt (Fenster, Pille, Wort), das sich selbst dreht und exakt an seiner Ruheposition in der neuen Szene landet. Nie die ganze Szene drehen. Danach läuft die Drehung abklingend weiter (z. B. +16° Y / +4° X, τ ~34 f) statt auf dem Endwinkel zu stehen.**
  Prüfen: Die Drehung endet als Element der neuen Szene, und der Winkel ändert sich danach weiter. — `L0108, L0128`
- **„Weiter drehen“ heißt eine reine Kameradrehung in Richtung der laufenden Bewegung (Winkeltempo per Hermite übernehmen), keine seitliche Fahrt. Das Ziel ist eine neue frontale Fläche.**
  Prüfen: tblend-YAVG an der Naht ohne Einbruch, die Blickrichtung dreht monoton. — `L0095`
- **Nach einem Zoom oder Dive fährt die Kamera auf derselben Achse weiter (gleicher Zielpunkt), kein Schwenk, um Platz für Text zu schaffen. Der Text richtet sich nach dem Framing, nicht umgekehrt.**
  Prüfen: Nach der Naht bleibt der Zielpunkt im Bild fix, nur die Skalierung ändert sich. — `L0087`
- **Eine Kamerafahrt über eine gebaute Fläche fährt nie über deren Rand ins Leere. Die Fläche wird vorher verlängert (gleicher Hintergrund, Elemente laufen weiter).**
  Prüfen: Kontaktbogen der Fahrt mit 12 f/s: keine Kante und kein Leerraum. — `L0089`
- **Karte oder Bild als Übergang ins Vollbild: das BILD wächst über den Rand, der Inhalt darauf (Datei/Blatt) bleibt gleich groß, scharf und lesbar und gleitet zur Mitte. Text daneben wird von der wachsenden Karte zugedeckt statt weggeblendet. Skalierung > 2× braucht ≥ 0,6 s (18+ Frames bei 30 fps, easeInOut im Log-Maßstab) und startet erst, wenn das Wort davor gelandet ist.**
  Prüfen: Die Blattbreite ist am Anfang und Ende gleich (±5 %). Das Frame-Diff-Profil ist glockenförmig über ≥ 18 Frames. — `L0228, L0230`
- **Hell → dunkel nie hart schneiden, wenn die Referenz implodiert: das helle Bild zieht sich in ~4–5 Frames (ease-in) in einen Punkt am Schlüsselwort zusammen, als Sog/Strudel (innen stärker), und Formen biegen sich in den Punkt. Danach kommt das neue Motiv.**
  Prüfen: Die Hellbreite fällt pro Frame monoton über 4–5 Frames bis < 100 px. Kein Frame springt von hell auf dunkel. — `L0195, L0196`
- **Übergang aus einem Icon/Dock in die nächste Szene: die Kamera fährt (ease-in, ohne Federn) in das geklickte Icon, und die neue Welt bricht aus dem Icon auf. Kein harter Schnitt auf Weiß.**
  Prüfen: In den 10 Frames um den Wechsel gibt es kein hartes Weiß. — `L0137`
- **Vor einem Swipe aus einer 3D-Fahrt die letzten 4 Frames auf Störendes am Bildrand prüfen (Lichtfleck, Raumkante). Die Lösung kommt zuerst im Schnitt: die nächste Szene 1–3 Frames früher einsetzen, statt neu zu rendern.**
  Prüfen: Die Maske weißer Pixel (min RGB ≥ 245) außerhalb des Hauptobjekts ist 0. — `L0226`
- **Wenn eine Szene komplett durchfällt: eine neue Idee aus der BEDEUTUNG des Satzes bauen, nicht aus dem wörtlichen Bild. Die Szene läuft in derselben Welt weiter und mündet in die Farbe/Fläche der nächsten Szene statt in eine Blende.**
  Prüfen: Das Szenenende ist das Anfangsbild der nächsten Szene. — `L0091`

## 4. Kamera auf Sprache
- **Eine Kamerafahrt auf einen Satz startet auf dessen ERSTEM Wort (oder kurz davor) und landet auf dem Schlüsselwort. Objekte des vorigen Satzes sind ~0,3–0,4 s vor dem neuen Satz weg, nicht darüber.**
  Prüfen: Bewegungsbeginn ≤ erstes Wort, Landung = Schlüsselwort ±3 f. Beim ersten Wort des neuen Satzes sind keine alten Objekte mehr zu sehen. — `L0083, L0084`
- **Kameraflug um eine Szene auf einen Kernsatz: Log-Distanz-Blend, die Richtung dreht seitlich in einem Bogen, die Landung ist eher flach (Pitch ~0,05, kaum von oben), und das Zielobjekt bleibt nach der Landung ganz im Bild.**
  Prüfen: Kontaktbogen der Landung: Objekt komplett im Bild, der Titel überdeckt es nicht. — `L0082, L0083`
- **Kamera, die getipptem Text folgt: der Fokus liegt von Anfang an fest auf der Textzeile (kein Zielwechsel), der Zoom ist EINE kritisch gedämpfte Kurve (τ ~0,14 s) nah ran (Text ~60 px hoch). Mitfahren mit 0,85 × Cursor-Tempo und 0,35 s Rampe, Blur beim Mitfahren nur ~1/8 Frame.**
  Prüfen: Im Ausschnitt mitten im Tippen ist der Text scharf lesbar. Das Zoom-Tempo hat keinen zweiten Buckel. — `L0232`
- **Einstieg „Kamera fährt runter + Titel“: die Fahrt ist kurz (~0,6 s, langsam-schnell-langsam, Blur) und kommt zum Stillstand. Erst dann erscheint der Titel an fester Stelle, und Leben kommt nur über leichte Drift im Hintergrund.**
  Prüfen: Ab der Titel-Einblendung ist die Kamera-Geschwindigkeit 0 px/Frame und die Text-y-Position konstant. — `L0210`

## 5. Motion Blur
- **Jede schnelle Fahrt (> ~15–20 px/Frame) bekommt echten Motion Blur: Unterframes rendern und in Float mitteln (z. B. 240 fps + `tmix` → 30 fps). Canvas-Akkumulation in 8 Bit bandet. Langsames Neigen wird über ≥ 1,2 s gestreckt statt 0,75 s.**
  Prüfen: Frames mit > 20 px/Frame zeigen Verwischung, tblend-YAVG ohne Sprünge. — `L0053, L0098`
- **Der Blur gilt für ALLES im Bild, auch 2D-Schrift-Overlays: die Schrift wird zu denselben Unterbild-Zeiten gezeichnet und gemittelt und bewegt sich mit der Kamera.**
  Prüfen: Im Übergangs-Frame ist die Schrift genauso verwischt wie das Bild. — `L0090, L0098`
- **Der Bewegungsblur benachbarter Elemente darf nicht ineinanderlaufen. Lieber die Schmierlänge pro Element begrenzen, als die Stärke global zu senken.**
  Prüfen: Die Lücke zwischen den Elementen bleibt in Blur-Frames sichtbar. — `L0043`

## 6. Muster für bestimmte Bewegungen
- **Glas-Indikator/Linse, die mehrere Ziele ansteuert: EINE durchgehende Fahrt (PCHIP durch die Ankunftspunkte), Ruhe nur am Anfang und Ende. Dehnung ≤ 12 %, Vergrößerung im Glas ≤ 1,12. Im UI-Premium-Stil fahren Vorder- und Hinterkante getrennt (Vorderkante 10→90 % in ~4 f, Hinterkante ~2,5 f später, Breite max. ~1,4×, Höhe konstant).**
  Prüfen: Die Geschwindigkeitskurve hat keine Nullstellen zwischen den Zielen. Die Vorderkante führt um 2–3 f. — `L0115, L0121`
- **Objekte aus einer Explosion oder einem Flash tauchen nie einfach auf: sie starten im Explosionspunkt und fliegen in EINER Bewegung (Bogen, kein zweiphasiger Weg) mit Blur auf ihre Plätze. Die Flugbahn ist schon im Flash-Bild sichtbar. Die Position überschwingt nicht (Feder ζ ≈ 0,98 + minimales Weitertreiben). Die Drehung startet verdreht (~90–180°), dreht ein und dann langsam weiter (~10°/s), nur sie darf ~5–8 % überdrehen. Begleiteffekte (Vignette) starten auf dem Explosions-Frame.**
  Prüfen: Die Geschwindigkeit fällt monoton, die Rotation im letzten Frame ist > 0°/Frame. Jedes neue Objekt liegt auf der Linie Explosionspunkt → Ziel, und die Vignette-Alpha ist ab dem Explosions-Frame > 0. — `L0149, L0151, L0190, L0191, L0193`
- **Ring/Karussell als 3D-Donut bauen (Objekte fest auf einem Kreis, die Kamera-Elevation animiert z. B. 38° → 9°, vorne größer), nicht als feste 2D-Ellipse.** Der Ring startet groß und schnell (z. B. 240° in ~0,5 s, ausrollend, ohne Überschwingen). Danach läuft eine langsame Grunddrehung (~10°/s) durch, und jeder Beat ist ein sichtbarer Puls (~40°, Anstieg 0,02 s, Abklingen 0,075 s; Spitze ≥ 3× Grundtempo). Nie Schritt-und-Stopp, kein alter Satztext über dem Ring.
  Prüfen: Das Ellipsenverhältnis des Rings geht von ~0,6 auf ~0,15. Der Winkel pro Frame ist nie < ~2°, und die Spitzen auf den Beat-Frames sind ≥ 3× das Minimum. — `L0197, L0199, L0203, L0207` (ersetzt `L0203`s 40°/s + 30°-Puls, Faktor zu klein)
- **Element aus dem Ring ins Vollbild: das Ziel-Element steht eine Position vor „vorne“ (in Drehrichtung). In den letzten ~5–10 Frames reitet es auf dem weiterdrehenden Ring nach vorne und wächst dabei exponentiell (ease-in) ins Vollbild. Ecken und Seitenverhältnis morphen und landen pixelgleich auf dem ersten Szenenbild. Kein Ablösen gegen die Drehrichtung, kein Blitzbild.**
  Prüfen: Der Element-Winkel geht von ~45° vor vorne auf 90°. Das letzte Flugbild weicht < 5 % vom ersten Szenenbild ab, und die Kachelgröße steigt monoton (kein Sprung > 1,6×). — `L0200, L0201, L0202, L0203`
- **Szenenwechsel durch eine Wand in einen fremden Render: auf die Wand wird der Hintergrund des Renders projiziert, Scherben brechen radial auf (sie tragen ihr Wandstück), und der Einschlag liegt dort, wo das Objekt im Render auftaucht.**
  Prüfen: Die Scherben sind nach ≤ 0,45 s aus dem Bild, und das Objekt im Loch wird nie von einer stehenden Wand abgeschnitten. — `L0094`
- **Gemessene Posen (PnP, Tracks) aus Referenzen werden vor dem Wiederverwenden geglättet (Gauß σ ~4 f), sonst wackelt das Objekt nach der Landung.**
  Prüfen: Die 2. Ableitung der Objektposition nach der Landung ist < 0,5 px/f², ohne Vorzeichen-Zickzack. — `L0138`
- **Pfeil- und Kreisbewegungen laufen als eine durchgehende Ease-Kurve ohne Halt in der Mitte. Keyframes werden per Spline verfolgt, nicht stückweise linear, und die Positionen sind subpixel.**
  Prüfen: Einen Pfeil in Echtzeit ansehen, nicht nur im Kontaktbogen. Keine Geschwindigkeitssprünge. — `L0236`
- **Zoom-through in die nächste Szene endet MIT Tempo (ease-in), und die nächste Szene übernimmt genau dieses Tempo.** Flug in einen 3D-Bildschirm: erst im Bogen frontal davor, dann gerade hinein und dabei abbremsen (Endtempo ~0,5 Log-Zoom/s, in 2D weiterkriechen). Die Screen-Farbe blendet über ~0,35 s in die 2D-Farbe.
  Prüfen: Im Sheet (jedes 2. Frame) kippt der Screen nicht spät und es gibt keinen Helligkeitssprung. — `L0051, L0099`
