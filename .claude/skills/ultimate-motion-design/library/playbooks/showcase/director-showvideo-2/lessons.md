# Lessons: Director Showvideo 2 (15.–16.11.2026)

Quelle: `edit/.director/state.json` (Feedback F01–F67) und `edit/.director/log.jsonl` (Lessons L0069–L0104, gespeichert im director-Lessons-Speicher).
**Allgemein** heißt: gilt für jedes Video. **Projekt** heißt: gilt nur für dieses Video bzw. diese Reihe.
Die Regeln, die schon vorher bestanden (L0047, L0052–L0061 aus dem Director Showcase), sind nur aufgeführt, wenn Nutzer sie hier erneut angemahnt hat.

## Konzept und Bildwahl

| # | Regel | Worte des Nutzers | Prüfen | Gilt |
|---|---|---|---|---|
| L0069 (F01) | Ein neues Video derselben Reihe nutzt Technik und Code der abgenommenen Bausteine weiter, aber nie dieselben Bildwelten, Motive oder denselben Hook wie das Vorgängervideo. Neue Welten vorschlagen | „ich will nicht den selben anfang wie beim alten video. es sollen auch nicht die selben sachen zu sehen sein“ | Hook-Motiv und Szenenwelten gegen die Liste des Vorgängers abgleichen | allgemein (Reihen) |
| L0047 (F03) | Konzept-Gate nicht abkürzen: Idee und Storyboard VOR dem Bauen | „du hast mir kein storyboard gegeben obwohl das die regel ist“ | `project.py status`: Storyboard abgenommen, nicht übersprungen | allgemein |
| L0070 (F04) | Ein Showcase nie aus KI-Standbildern mit Kamerafahrt und UI-Overlays bauen. Pflicht sind echte 3D-Szenen, in denen sich Objekte selbst bewegen, plus kinetische Typo auf den Schlüsselwörtern in jeder Szene | „das ist das schlechteste video was ich gesehen habe es hat nichts motion graphics oder 3D animationen zu tun... außerdem ist nirgends text“ | Kontaktbogen 1 Bild/s: in jeder Szene ein bewegtes 3D-/Motion-Objekt und Schrift im Bild | allgemein (Showcase/Motion) |
| (F05) | 2D und 3D verknüpfen, nicht alles in 3D. Den nachgebauten Game Boy einbauen | „es soll auch nicht alles ausschließlich in 3d sein es soll es verknüpft haben“ | – | Projekt |
| L0071 (F06) | Nie schwarzes Nichts mit einem dünnen Objekt: Das Hauptobjekt füllt 30–50 % des Bildes, Text steht groß und farbig mitten im Bild, jede Szene hat eine eigene Farbe/Welt | „nein es sieht scheiße aus“ | Füllgrad > 0,7, Hauptobjekt 30–50 % (siehe negative `bild-nicht-gefuellt`) | allgemein |
| L0072 (F07) | In einem neuen Video der Reihe nie Frames oder Material des alten Videos zeigen, auch nicht als Filmstreifen oder Thumbnail | „außerdem zeigst du every scene das alte video“ | kein Asset aus dem Vorgängerprojekt im Asset-Manifest | allgemein (Reihen) |
| L0073 (F08) | Keine KI-generierten Personen (auch keine Rückenfigur, Silhouette oder Statisten) und keine Bild-Prompts mit Menschen vorschlagen | „ich will keine ki generierten personen in meinen videos“ | Bildprompts und Assets ohne Person | allgemein (Nutzer) |
| L0074 | Storyboard immer als HTML-Vorschau: pro Szene ein echtes Höhepunkt-Still aus der Engine, Zeitleiste, Antwort-Box für offene Fragen | (Nutzer wollte wissen, wann der Game Boy kommt) | Storyboard-HTML mit Engine-Stills existiert | allgemein |
| L0081 (F26) | Die Bildwahl folgt dem gesprochenen Wort („frame“ → echte Video-Frames als Karten, nicht Code). Schrift wird um die Bildobjekte verteilt | „würde bei frame doch eher ein auschnitt aus einem video passen als der code oder nicht ?“ | Bildobjekt pro Schlüsselwort passt wörtlich | allgemein |
| L0091 (F35) | Fällt eine Szene durch, baut man eine neue Idee aus der BEDEUTUNG des Satzes („let that sink in“ → Zeit bleibt stehen), nicht aus dem Wortbild (Versinken im Wasser). In derselben Welt bleiben und in die Farbe der nächsten Szene auslaufen statt blenden | „okay die szene let that sink in gefällt mir gar nicht“ → „ja das ist besser“ | keine wörtliche Illustration, kein Blend-Übergang | allgemein |
| (F37, F42) | 2024-Schriftzug weg. Die nächste Szene läuft im Game-Boy-Display | „das 2024 an der wand kann weg bleiben“, „die nächste szene soll im gameboy zu sehen sein“ | – | Projekt |
| (F67) | offen: Nutzer will nach dem Gesamtdurchlauf eventuell Szenen tauschen | „ich glaube wir tauschen doch noch szenen aus“ | – | Projekt (offen) |

## 3D, Licht, Physik

| # | Regel | Worte des Nutzers | Prüfen | Gilt |
|---|---|---|---|---|
| (F09, F11, F12) | Fremde Oberflächen (Blender, AE) nach Screenshots detailliert nachbauen. Im Blender-Viewport läuft genau die Szene, in der man steht. Realistisch statt Pixelart | „Die ganze Szene soll realistischer aussehen, nicht im Pixelart-Look“, „Blender besser nachbauen, sieht zu simpel aus“ | – | Projekt |
| L0076 (F17) | Realistische 3D-Szenen (echte Modelle, Raum, Licht) in Blender/Eevee rendern, nicht in three.js. three.js nur für stilisierte Looks | „die modelle sehe irgendwie billig aus“ | Engine-Wahl im Brief: realistisch → Blender | allgemein |
| (F17) | Objekte mittig auf ihrer Fläche (MacBook mittig auf dem Mousepad, Monitore ganz auf dem Tisch) | „der Tisch muss mittiger … jetzt gerade fällt der links schon fast runter“ | Bounding-Boxen innerhalb der Stellfläche | allgemein |
| L0077 (F18) | Umfallende Objekte immer mit Rigid-Body-Physik (kinematisch anschubsen, dann frei fallen), nie von Hand keyframen | „außerdem fallen die Bildschirme ganz komisch runter“ | Objekt hat `rigid_body`, kinematisch nur in den ersten 6 Frames | allgemein |
| L0079 (F21) | Keine Softbox-Stative als Studio-Symbol. Studio über Licht erzählen | „diese Studio Lichter gefallen mir gar nicht“ | – | allgemein (Nutzer) |
| (F19) | Licht dunkel und warm (Office-Stimmung), Pull-out aus dem Monitor nach Nutzer-Auswahl | „das licht vom Studio gefällt mir auch nicht“ | – | Projekt |

## Kamera und Übergänge

| # | Regel | Worte des Nutzers | Prüfen | Gilt |
|---|---|---|---|---|
| L0078 (F20) | Übergang über einen Bildschirm: Die nächste Szene läuft VORHER schon im Bildschirm, dann Dive hinein und Überblendung auf dieselben Inhalte | „die nächste szene läuft im Bildschirm also im Macbook“ | Bildschirminhalt im letzten Frame = erster Frame der Folgeszene | allgemein |
| L0080 (F23) | Engine-Wechsel (Blender → HTML): Kamera relativ zum Bildschirm exportieren, die Folgeszene startet exakt in dieser Pose und blendet in den letzten ~0,3 s WÄHREND der Bewegung über. Nie hart auf einen neu gerahmten Frame schneiden | „die transition ist nicht seamless man sieht den cut ganz klar“ | Overlay letzter Frame A / erster Frame B deckungsgleich | allgemein |
| L0085 (F30) | An einer Engine-Naht darf die Kamera nie auf 0 bremsen. Die Blender-Kurve endet mit Restgeschwindigkeit, die Folgeszene übernimmt Position + Geschwindigkeit (Finite Differenz) und bremst selbst per Hermite. Die Überblendung kommt erst, wenn beide Bilder deckungsgleich sind (4 f) | „die erste transition im pc ist auch nicht seamless man sieht den cut immernoch weil die bewegung stillsteht“ | Kamera-Tempo pro Frame über die Naht ohne Knick und nie 0 (`preview.py`-Velocity-Check) | allgemein |
| L0086 (F30) | Ein Szenenübergang führt die laufende Bewegung weiter: Fährt die Kamera seitwärts, kommt der Swipe in dieselbe Richtung (ease-in, endet in voller Fahrt, Schrift wischt mit, Motion Blur) statt Aufreißen/Effekt | „die transition zur nächsten szene gefällt mir nicht“ | Richtung Übergang = Richtung der laufenden Fahrt | allgemein |
| L0082 (F27) | Kamerawechsel auf einen Kernsatz: Flug um die Szene (log-Distanz-Blend, seitlich drehend, Bogen) mit Unterbild-Blur. Das Zielobjekt bleibt nach der Landung im Bild | „bei line of code die kamera um diese szene fliegt wie beim letzen dircetor showcase“ | – | allgemein |
| L0083 (F28) | Bildobjekte zu einem Wort sind weg, BEVOR der nächste Satz beginnt. Der Flug landet flach (Pitch ~0,05), die Zielzeile steht unter dem Titel im Bild | „die frames müssen schon eher weg außerdem ist die kamera zu weit oben“ | Objekt-Alpha = 0 spätestens 0,4 s vor Satzbeginn | allgemein |
| L0084 (F29) | Eine Kamerafahrt auf einen Satz startet auf dessen ERSTEM Wort (oder kurz davor) und landet auf dem Schlüsselwort | „die kamerafahrt auf ‚linie of code‘ … started zu spät“ | Fahrtbeginn ≤ erstes Wort des Satzes | allgemein |
| L0087 (F31) | Nach einem Zoom/Dive fährt die Kamera auf derselben Achse weiter, ohne Schwenk, um Platz für Text zu schaffen. Der Text richtet sich nach dem Framing | „warum wird eigentlich nach oben links gefilmt das passt gar nicht mit der zoom ins motion“ | Zielpunkt nach dem Dive = Zielpunkt des Dives, keine Seiten- oder Höhenbewegung | allgemein |
| L0088 (F32) | Vor einem Swipe läuft die Kamera schon in Swipe-Richtung an (ease-in, danach linear), der Swipe setzt darauf auf. Nie aus einer ruhigen Pose swipen | „die kamera bei line of code könnte noch etwas mehr nach rechts gehen damit die transition danach noch besser wird“ | Seitwärts-Tempo im Frame vor dem Swipe > 0 | allgemein |
| L0089 (F33) | Bei Fahrten über eine gebaute Fläche nie über deren Rand ins Leere fahren. Die Fläche vorher verlängern und jeden Frame auf dunkle Ränder prüfen | „danach sieht man einen dunklen rand das darf nicht sein erweitere das fenster bitte“ | dunkle Randpixel pro Frame = 0 | allgemein |
| L0090 (F34) | Bewegungsunschärfe bei Fahrten gilt für ALLES im Bild, auch für 2D-Schrift (zu denselben Unterbild-Zeiten zeichnen und mitteln) | „bei der transition muss aber motion blur auch auf den Text“ | Schrift-Kanten im schnellen Frame genauso verwischt wie das Bild | allgemein |
| L0093 (F36) | Übergang in einen gerenderten Hintergrund: Bild aus der End-Pose auf die Wand projizieren (unbeleuchtet, NoColorSpace), Boden ausblenden statt Kamera zurückdrehen, Schwenk in derselben Richtung auslaufen lassen | „die farbe muss genauso also wirklich genau die selbe farbe wie beim gameboy“ | Median-Abweichung Wand ↔ Render im letzten Frame messen (Final 1,7/255) | allgemein |
| L0094, L0095 (F39) | „weiter drehen“ = reine Kameradrehung in Richtung der laufenden Bewegung (Winkeltempo übernehmen), nicht seitlich fahren. Wechsel in einen fremden Render als Durchbruch durch die projizierte Wand | „ich will das die kamera sich jetzt weiter nach rechts dreht … das der gameboy dann durch diese wand durchfliegt“ | Winkeltempo stetig an der Naht | allgemein |
| L0092 (F38) | Text, der in einer schnellen Ankunft erscheint, nie an die Welt hängen: eigener weicher Einstieg (0,75 s easeOutCubic, Deckkraft + Blur ~0,45 s), Welt-Anker erst bei beruhigter Kamera | „wie schnell written out rein kommt das ist viel zu schnell und sieht nicht smooth aus“ | Text gleitet eigenständig ein (Final: 240 px über 0,75 s), statt mit der Welt mitzufahren (vorher 32 Welt-Einheiten in ~0,3 s) | allgemein |
| L0097 (F41) | Eine neue Fläche/Farbe (Boden, Panel) kommt als Objekt mit Feder herein (5–8 % Überschwinger), nie als harte Kante, die nur die Kamerafahrt ins Bild schiebt | „wenn dein 2 hälfte unten in einer anderen farbe kommt der cut oder übergang sehr hart wirkt weil nichts nachfedert“ | Fläche hat eigene Federkurve mit Überschwinger | allgemein |
| L0098 (F43) | Neigen/Schwenken über ~15 px/Frame bekommt Unterbild-Blur (Bild UND Text). Neigen über ≥ 1,2 s strecken statt 0,75 s | „bei written out sieht es immernoch ruckelig aus wegen der kamerabewegung nacht unten“ | Tilt-Dauer ≥ 1,2 s, Blur aktiv bei > 15 px/Frame | allgemein |
| L0099 (F44) | Flug in einen 3D-Bildschirm: erst im Bogen frontal davor, dann GERADE hinein und dabei abbremsen (Endtempo ~0,5 log-Zoom/s, in 2D weiterkriechen). Blick früh auf die Screen-Mitte, Screen-Farbe über ~0,35 s ins 2D überblenden | „der zoom in den pc wieder nicht clean“ | Endtempo ≤ 0,5 log/s, kein Farbsprung an der Naht | allgemein |

## Typo

| # | Regel | Worte des Nutzers | Prüfen | Gilt |
|---|---|---|---|---|
| L0075 (F13–F16) | Text nie als Block oben links: Wörter verteilt um das Motiv, pro Schlagwort ein anderer Einstieg aus der Bibliothek, Federn mit Überschwinger. Objekte federn nach, die Kamera nie. Nie lange stillstehen | „Schrift wie im ersten Showcase-Video, nicht stumpf oben links“, „sieht nicht clean aus, sehr robotisch, kein Nachfedern“, „darf nicht zu lange still stehen“, „wir haben doch haufenweise Beispiele nachgebaut, wo Text reinkommt“ | Einstiege pro Szene verschieden, Textpositionen streuen | allgemein |
| L0096 (F40) | Text muss lesbar stehen, wenn das Wort gesprochen wird: Einblendung 0,12 s VOR `words.json`-start, zentral im Text-Helper | „die wörter nie wirklich punktgenau aufs voiceover passen“ | Text voll deckend ≤ Wortbeginn | allgemein |
| L0104 (F61) | Einleitende Satzteile nie als zwei gleich große kleine Zeilen stapeln: Größenkontrast (Subjekt riesig in Anton, Buchstaben fallen ein, Rest klein in EINER Zeile, Schlüsselwort farbig) | „der Text Most People still use Ai to write Emails gefällt mir nicht die anordnung ist langweilig“ → „die 1“ | deutlicher Größenkontrast (Final 230 px Anton : 58 px, vorher 86 px : 86 px) | allgemein |

## Sound

| # | Regel | Worte des Nutzers | Prüfen | Gilt |
|---|---|---|---|---|
| (F46) | Sound-Dichte Szene für Szene nachziehen, jeweils mit Vorschau | „es sind zu wenig Soundeffekte drin lass uns mit der ersten szene anfangen“ | Cues pro Szene, Vorschau mit Ton | allgemein |
| L0101 (F47–F49) | Fallende Objekte bekommen genau EINEN Aufprall-Sound, gesetzt, wenn das Objekt aus dem Bild fällt/landet (aus der Fallkurve berechnet, nicht später). Davor ein Fall-Whoosh | „wenn die bildschirme umfallen muss ein soundeffekt kommen“, „jetzt kommen 2 metallsounds das ist zu viel“, „der soundeffekt wenn der bildschirm fällt ist zu spät“ | Aufprall-Cues pro Fall = 1, Versatz zum Land-Frame ≤ 1 Frame | allgemein |
| L0100 (F50, F52) | Jeder Übergang zwischen Bildschirmen/Szenen bekommt einen GROSSEN Whoosh (whoosh6/whoosh4, Peak ca. −13 bis −14 dB) plus körnige Luft, Peak auf den schnellsten Moment | „nur ein atmossphere sound und ein swoosh oder woosh beim zoom out … und beim zoom in“, „auch wieder ein woosh oder swoosh bei der transition“ | jeder Übergang hat ≥ 1 Whoosh-Cue mit `peak`-Anker auf Tempo-Maximum | allgemein |
| L0102 (F51) | Unter jeder Szene leise Atmosphäre (Raumton ~−34, Drone ~−32), szenenübergreifend, eher zu leise als zu laut | „die atmossphere etwas leiser“ | Atmo-Spur durchgehend, ≤ −32 dB | allgemein |
| L0103 (F56–F58) | Physische Ereignisse (Wand bricht, Glas, Aufprall) brauchen REALISTISCHE Foley-Sounds, keine UI-/Designer-Layer-Stapel. Fehlt der Sound → ElevenLabs (3 Varianten à 2 s) nach Kosten-OK. Bewegungen (Fliegen/Drehen) = Woosh/Swoosh, kein Spin-/Gimmick-Sound | „alle 3 nicht gut der wand break sound muss realitisch sein und die bewegung vom gameboy muss eher ein swipe oder shwoosh oder woosh sein“, „2 aber etwas leiser“ | Bruch-Cue = Foley/Generierung, keine `gb_spin*`/UI-Sounds auf Objektbewegung | allgemein |
