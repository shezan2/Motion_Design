# What If: Lektionen aus Nutzer-Feedback F01 bis F91

Quelle: `edit/.director/state.json` im Projekt (Feedback-Log) und der Lektionsspeicher des director-Skills. Worte des Nutzers sind wörtlich übernommen, auf 300 Zeichen gekürzt.
Markierung: **ALLGEMEIN** = gilt für jedes Video (steht als Lektion L#### im Skill); **PROJEKT** = Entscheidung nur für dieses Video; **ZURÜCKGEZOGEN** = Lektion wurde später ersetzt; **OFFEN** = noch nicht entschieden.

## Die allgemeinen Regeln auf einen Blick

| Lektion | Regel (kurz) | Ausgelöst von |
|---|---|---|
| L0209 (zurückgezogen) | Titel-Text bei einer Kamera-Kippfahrt ist IN DER WELT verankert (z. B. 'What if…' knapp über dem Bergkamm) | F01, F02 |
| L0210 | Einstieg 'Kamera fährt runter + Titel' | F03 |
| L0211 | Kurze Kamerafahrt zum Einstieg (unter 0,5 s) nicht mit easeInOut bauen | F09 |
| L0212 | Gibt es schon eine von Nutzer abgenommene Umsetzung derselben Bewegung (z. B. 'What if'-Einstieg aus Director-Vid | F10, F11 |
| L0213 | Soundeffekte von der ersten Vorschau an mitbauen (nicht erst am Ende) | F19 |
| L0214 | Wenn Nutzer eine Kamerafahrt 'wie bei Video X' will | F24 |
| L0215 | macOS-Oberflaechen (Dock, App-Icons) nie nachzeichnen | F28 |
| L0216 | Nutzer-3D-Modelle liegen in 'Learnings /3D animations/Modells /' (MacBook Pro .blend, Desk .blend, iPhone 18, Ga | F31 |
| L0217 | 3ds-Max-Raummodelle (OBJ+FBX geliefert) immer aus der FBX importieren | F32 |
| L0218 | 3D-Bildschirm muss echt aussehen | F35 |
| L0219 | 3D-Raumszene | F34 |
| L0220 | MASTER-REGEL Motion | F36 |
| L0221 | Schreibtisch-Szene im Raum | F37, F38 |
| L0223 | Nach einer Swipe-Transition kommt der erste Text der neuen Szene in Swipe-Richtung rein (von rechts bei Swipe  | F40 |
| L0224 | Wenn Nutzer sagt 'nur X ändern' | F41 |
| L0225 | Quer-Auftritt nach einem Swipe | F43 |
| L0226 | Vor einem Swipe aus einer 3D-/Kamerafahrt die letzten Bilder auf Unerwünschtes am Bildrand prüfen (Sonnenfleck | F42, F45 |
| L0227 | Bildschirm-Inhalt in einer fertigen Blender-Fahrt ändern, ohne die Szene anzufassen | F46 |
| L0228 | Karte/Bild als Übergang ins Vollbild (a 3D-world creator-Stil) | F47 |
| L0229 | Aufzählung 'Not X, not Y, just Z' als reine Typo mit orangenem Durchstreichen lassen, keine UI-Karten (Timelin | F52 |
| L0230 | Karten-/Bild-Zoom bis Vollbild (Skalierung >2x) nie unter ~0.6 s (18+ Bilder bei 30 fps) | F54 |
| L0231 | UI-Aktionen, die im VO genannt werden (klickt, drückt Enter, zieht), sichtbar mit echtem Mauszeiger zeigen | F56, F58 |
| L0232 | Kamera, die getipptem Text folgt (Director-Video-1-Look) | F59 |
| L0233 | Klick-Moment in UI-Szenen | F60 |
| L0234 | Text in einer 3D-Welt | F72 |
| L0235 | Hintergrund-Ringe/Flächen hinter UI-Mockups (Handy) neutral weiß/hellgrau, nie in Akzentfarbe (orange) — Akzen | F80 |

Dazu gilt die schon vorher bestehende Regel **L0118** (Pausen hörbar bei -25 dB messen, im Satz ≤ 0,15 s), die bei F48/F49/F79/F82 nicht angewendet war.

## Alle Einträge

### F01 · preview/v01 · ZURÜCKGEZOGEN
- Nutzer: „okay bei uns die wolken bitte etwas weiter oben machen. dann das what if steht an einer stelle und nur die kamera kommt von oben runter“
- Regel L0209: Titel-Text bei einer Kamera-Kippfahrt ist IN DER WELT verankert (z. B. 'What if…' knapp über dem Bergkamm): die Kamera fährt von oben herunter und findet ihn – er kommt von unten ins Bild und landet mit der Fahrt (Tiefe ~0,33 der Himmelsgeschwindigkeit, damit er schon auf dem Wort sichtbar wird). NICHT am Bildschirm festkleben
- Prüfen: Text-y sinkt mit der Fahrt von >1080 auf die Endlage, steht danach mit der Welt

### F02 · preview/v02 · ZURÜCKGEZOGEN
- Nutzer: „du hast es falsch verstanden mit dem What if das es festehenden ist ich meine ich das wie auf dem Bild stell dir vor der grüne rahmen ist das was man sieht und die kamera fährt runter“
- Regel L0209: Titel-Text bei einer Kamera-Kippfahrt ist IN DER WELT verankert (z. B. 'What if…' knapp über dem Bergkamm): die Kamera fährt von oben herunter und findet ihn – er kommt von unten ins Bild und landet mit der Fahrt (Tiefe ~0,33 der Himmelsgeschwindigkeit, damit er schon auf dem Wort sichtbar wird). NICHT am Bildschirm festkleben
- Prüfen: Text-y sinkt mit der Fahrt von >1080 auf die Endlage, steht danach mit der Welt

### F03 · preview/v03 · ALLGEMEIN
- Nutzer: „es steht immernoch nicht an einer position es bewegt sich immernoch mit schau doch mal beim ersten director video“
- Regel L0210: Einstieg 'Kamera fährt runter + Titel': die Fahrt ist KURZ (~0,6 s, langsam-schnell-langsam, Motion-Blur) und kommt zum STILLSTAND; erst dann erscheint der Titel an einer festen Stelle und Bild + Text stehen (Leben nur über leichte Wolken-Drift), bis der nächste Übergang kommt – wie Director-Video 1 (Director Showcase v83, 0–3 s). Kein Mitwandern, keine weiterlaufende Fahrt unter dem Text
- Prüfen: Kamera-Geschwindigkeit ab Titel-Einblendung = 0 px/Bild; Text-y konstant

### F04 · preview/v04 · PROJEKT
- Nutzer: „was ist denn dein problem mit dem Text ? (vorher: das what if muss weiter nach oben / steht wieder nicht an einer stelle)“
- Entscheidung: Umsetzungsfehler (Text blendete während der Fahrt ein), Regel steht schon in der Lektion zu F03
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F05 · preview/v05 · PROJEKT
- Nutzer: „jetzt kommt das what if viel zu spät“
- Entscheidung: Timing dieses Openings: Text auf dem Wort, Ton um VO_OFF verschoben
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F06 · preview/v05 · PROJEKT
- Nutzer: „also das runterzoomen dauert zu lange“
- Entscheidung: Fahrtdauer dieses Openings 0,28 s
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F07 · preview/v06 · PROJEKT
- Nutzer: „das what if steht zu weit oben es soll mittig stehen“
- Entscheidung: Textposition dieses Openings: Bildmitte
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F08 · preview/v07 · PROJEKT
- Nutzer: „das what if kommt nicht smooth rein“
- Entscheidung: Einblendung dieses Titels 0,32 s easeOut + Unschärfe
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F09 · preview/v08 · ALLGEMEIN
- Nutzer: „der zoom nach unten ist auch nicht smooth“
- Regel L0211: Kurze Kamerafahrt zum Einstieg (unter 0,5 s) nicht mit easeInOut bauen: bei so wenigen Bildern stottert das Anfahren. Stattdessen easeOutQuint (Kamera ist ab Bild 0 schon in Bewegung, rollt lang aus), Weg kurz halten (~800 px), 12 Unterbilder mit 360°-Verschluss. Geschwindigkeit pro Bild soll gleichmäßig abnehmen (Faktor ~0,7 je Bild)
- Prüfen: px/Bild-Liste ohne Sprünge, jeder Wert ~0,6–0,8 × Vorgänger

### F10 · preview/v09 · ALLGEMEIN
- Nutzer: „es ist nicht smooth ich checke es nicht wieso verkackst du denn so oft in letzer zeit wir haben doch schon pacing kurven als regeln gespeichert oder nicht ?“
- Regel L0212: Gibt es schon eine von Nutzer abgenommene Umsetzung derselben Bewegung (z. B. 'What if'-Einstieg aus Director-Video 1, Director Showcase/html/scene.js camBase + whatIf Variante A), wird deren CODE 1:1 portiert (Kurve, Dauer, Zoom, Text-Animation) statt neu zu erfinden. Werte aus dem Code lesen, nicht schätzen
- Prüfen: Kurve/Dauer im neuen Code = Werte im abgenommenen Code; px/Bild-Liste steigt weich an und fällt weich ab

### F11 · preview/v09 · ALLGEMEIN
- Nutzer: „und für das what if auch das erst what und dann if reinkommt schau doch mal beim 1 director video rein“
- Regel L0212: Gibt es schon eine von Nutzer abgenommene Umsetzung derselben Bewegung (z. B. 'What if'-Einstieg aus Director-Video 1, Director Showcase/html/scene.js camBase + whatIf Variante A), wird deren CODE 1:1 portiert (Kurve, Dauer, Zoom, Text-Animation) statt neu zu erfinden. Werte aus dem Code lesen, nicht schätzen
- Prüfen: Kurve/Dauer im neuen Code = Werte im abgenommenen Code; px/Bild-Liste steigt weich an und fällt weich ab

### F12 · preview/v11 · PROJEKT
- Nutzer: „lass uns das ganze einfach mal mit einem anderen bild machen (Dünen oder Wolken) wie wärs mit einem von den beiden ?“
- Entscheidung: Bildwahl für dieses Video (Dünen)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F13 · preview/v12 · PROJEKT
- Nutzer: „okay das sieht finde ich besser aus, kannst du es mal mit weißer“
- Entscheidung: Textfarbe dieses Openings: weiß mit weichem lila Schatten
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F14 · preview/v13 · PROJEKT
- Nutzer: „ich will jetzt das bei Claude auch das logo neben Claud ist bzw die Schrift aus dem Logo kommt“
- Entscheidung: Claude-Lockup in dieser Szene
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F15 · preview/v14 · PROJEKT
- Nutzer: „okay nach dem claude will ich eine kurze pause also claude... could make videos like mine" und das claude mit dem logo soll mit einer zoom transition verschwinden“
- Entscheidung: Pause + Zoom-Übergang in dieser Szene
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F16 · preview/v15 · PROJEKT
- Nutzer: „okay die pause ist zu lang“
- Entscheidung: Pausenlänge dieser Stelle 0,22 s
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F17 · preview/v16 · PROJEKT
- Nutzer: „die pause ist immernoch zu lange / das claude muss einfach schneller verschwinden“
- Entscheidung: Pause 0,10 s + Zoom-Ausgang 0,20 s in dieser Szene
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F18 · preview/v16 · PROJEKT
- Nutzer: „und beim wort claude muss auch schon das Claude logo sein also direkt wenn es anfängt muss es eingeblendet werden“
- Entscheidung: Logo-Timing dieser Szene: Symbol ab 1,34 s im Weiß, Schrift auf dem Wort
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F19 · preview/v16 · ALLGEMEIN
- Nutzer: „und lass uns direkt von anfang an schon die video mit soundeffekten machen“
- Regel L0213: Soundeffekte von der ersten Vorschau an mitbauen (nicht erst am Ende): jede Kamerafahrt, jeder Text-Auftritt, jeder Übergang bekommt seinen Cue aus Nutzer-Bibliothek (Sound effekte/Generiert + ask ai), Pegel relativ zur Stimme, Limiter -1 dBTP
- Prüfen: Vorschau hat Tonspur mit SFX; cues.txt listet jedes Bild-Ereignis

### F20 · preview/v17 · PROJEKT
- Nutzer: „der punkte sound bei director 1 war gut“
- Entscheidung: Punkt-Sound dieses Videos = Director-1 click1
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F21 · preview/v17 · PROJEKT
- Nutzer: „das geräusch wenn das helle licht kommt bitte direkt an den anfang“
- Entscheidung: Riser an den Videoanfang
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F22 · preview/v18 · PROJEKT
- Nutzer: „und lass uns 2 versionen bauen das hier ist version A okay. jetzt machen wir version B: Anfang What If bleibt, dann Zoom out, What If war in einem Macbook Bildschirm, Wechsel von What If zu Claude (wie Bildschirmaufnahme 17.26.14), in das Claude-Fenster wird getippt: could make videos like mine, wie …“
- Entscheidung: Version B dieses Videos (MacBook + Mission Control + Tippen)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F23 · preview/v19 · PROJEKT
- Nutzer: „ja lass es uns erstmal in three.js oder remotion machen einfach nur um die kamerafahrt festzulege außerdem soll beim macbook natürlich auch die leisten unten sein mit den programmen und oben die leiste mit dem Datum usw muss auch noch besser sein“
- Entscheidung: Version B: Kamerafahrt erst als three.js-Previz, Dock + Menüleiste ergänzt
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F24 · preview/v20 · ALLGEMEIN
- Nutzer: „okay ich finde 3D doch gut aber die kamerafahrt soll genauso sein wie bei dem director 1 video mit "and the video youre watching right now"“
- Regel L0214: Wenn Nutzer eine Kamerafahrt 'wie bei Video X' will: den Kamera-Code der Szene aus dem Projekt holen (z.B. Director Showcase vox3d.js Szene 6 + scene6.js pageCam) und mit Massstabsfaktor 1:1 uebertragen, inkl. Motion-Blur-Render (render_mb.sh)
- Prüfen: Kurven/Dauern/Offsets im Code identisch, nur xK skaliert

### F25 · preview/v20 · PROJEKT
- Nutzer: „okay der zoom out soll einfach nur nach hinten gehen“
- Entscheidung: Version B: Zoom-out gerade nach hinten statt Bogen nach links oben
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F26 · preview/v20 · PROJEKT
- Nutzer: „und die kamerafahrt beim ranzoomen machen wir auch anders lass sie mit dem text gehen und dabei schwenken jetzt gerade sieht es aus als wäre sie an einen punkt fixiert und dreht sich darum außerdem lass die kamera nicht so weit hoch gehen und nicht zu weit vom laptop weg“
- Entscheidung: Version B: Ranzoom folgt dem Text mit leichtem Schwenk, Delle flacher, Zoom-out 30K statt 42K
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F27 · preview/v20 · PROJEKT
- Nutzer: „warum verändert sich das video“
- Entscheidung: Platzhalter-Überblendung durch echtes Mission Control ersetzt
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F28 · preview/v20 · ALLGEMEIN
- Nutzer: „und die leiste unten beim mac muss besser aussehen also die programmleiste ich will das es 1zu1 aussieht“
- Regel L0215: macOS-Oberflaechen (Dock, App-Icons) nie nachzeichnen: echte Icons per JXA/NSWorkspace iconForFile exportieren (osascript -l JavaScript, lockFocus + initWithFocusedViewRect; swift-Compiler passt nicht zum SDK), Masse aus Nutzer-Screenshot in gleicher Aufloesung uebernehmen, Kalender-Datum uebermalen, private Fenster-Miniaturen weglassen
- Prüfen: Dock neben Screenshot-Ausschnitt: gleiche Icons/Abstaende/Badges/Punkte

### F29 · preview/v20 · PROJEKT
- Nutzer: „okay das passt statt ein zoom in will ich aber eine swipe transition nach rechts also mit der bewegung der kamera“
- Entscheidung: Version B: Ausgang = Director-1-Whip nach rechts statt Zoom durchs Eingabefeld
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F30 · preview/v20 · PROJEKT
- Nutzer: „okay die soundeffekte passen noch nicht aber ich finde die szene gut bauen wir es jetzt in Blender ?“
- Entscheidung: Version B wird in Blender gebaut; Sound geht Nutzer separat durch (offen)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F31 · preview/v20 · ALLGEMEIN
- Nutzer: „ich will das die umgebung so real wie möglich aussieht du hast ja models von mir“
- Regel L0216: Nutzer-3D-Modelle liegen in 'Learnings /3D animations/Modells /' (MacBook Pro .blend, Desk .blend, iPhone 18, Gameboy, Apple-Setup .fbx; Office/Office 2 nur .max). Fuer reale Umgebungen zuerst dort schauen, Licht per Poly-Haven-HDRI (CC0). Display-Achsen: Normale ZUERST zum Betrachter drehen, dann ex/ey bilden (sonst Kamera gespiegelt) - mit Markerkugeln auf einem Testgitter pruefen
- Prüfen: Markerkugeln liegen auf den Gitterpunkten; Startbild = Version-A-Bild

### F32 · preview/v20 · ALLGEMEIN
- Nutzer: „hier ist noch ein anderes zimmer (Living room)“
- Regel L0217: 3ds-Max-Raummodelle (OBJ+FBX geliefert) immer aus der FBX importieren: die OBJ verliert Multi-Materialien (alles bekommt Slot 0, Fenster wird grau). Geschlossene Räume brauchen eigenes Licht (Area am Fenster + Außen-HDRI durchs Glas), Fotowand vorm Fenster durch HDRI ersetzen, fehlende Maps ausklinken statt Magenta
- Prüfen: Totale aus dem Raum: Fenster durchsichtig mit Außenblick, keine Magenta-Flächen

### F33 · preview/v21 · PROJEKT
- Nutzer: „ich bin ehrlich gefällt mir jetzt noch nicht so wirklih“
- Entscheidung: allgemeines Missfallen, konkret in F34 aufgelöst
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F34 · preview/v21 · ALLGEMEIN
- Nutzer: „Zimmer kaum sichtbar, Licht zu flach/grau, Schreibtisch/Setup leer, die reflektion im bildschirm war zu stark das macbook soll dunkel sein nicht silber, die tastatur ist nicht erkenntlich und der Bildschirm sieht nicht echt aus also das Bild hat zu schlechte qualität — Zimmer behalten, besser inszen …“
- Regel L0219: 3D-Raumszene: der Raum muss im Bild erkennbar sein (Kamera auf die schönste Raumseite mit Möbeln + an Lampen statt auf Fenster/Vorhang), warmes Abendlicht mit Kontrast (tiefe Sonne + praktische Lampen) statt grauem Tageslicht, Schreibtisch mit Requisiten (Lampe, Tasse, Pflanze), Gerät in der gewünschten Farbe (Nutzer: MacBook Space Black), Tastatur lesbar
- Prüfen: Weitester Frame: Möbel/Raum hinter dem Gerät erkennbar, Licht warm mit Schatten, mind. 3 Requisiten

### F35 · preview/v21 · ALLGEMEIN
- Nutzer: „achso dann noch was das bild füllt nicht den kompletten bildschirm aus unten ist ein dicker grauer rand und links und rechts ein schwarzer dicker rand das ist zu groß“
- Regel L0218: 3D-Bildschirm muss echt aussehen: Screen-Textur in 2x Auflösung (so dass im engsten Ausschnitt >= 1 Texel pro Bildpixel), Bild füllt das ganze Display ohne Letterbox (Modell-Kinn/Ränder prüfen und ggf. Displayfläche erweitern), Deckglas-Spiegelung kaum sichtbar (Spec <= 0.01), Blende mit Abstand mitziehen damit Text in Nahaufnahmen scharf ist
- Prüfen: Frontal-Render (FRONT=1) ansehen: Bild bis an den schmalen Rand; Nahaufnahme-Frame: Text gestochen scharf

### F36 · preview/v21 · ALLGEMEIN
- Nutzer: „was ich auch will ist das wir transitions morphs insgsamt bewegungs kurven also das pacing muss stimmen es MUSS clean sein ohne das ich jedesmal nachfragen muss oder es verbessern muss. es soll direkt stimmen du weißt doch wo ich sage es sieht robotisch aus und was gut aussieht. ich gebe dir die tag …“
- Regel L0220: MASTER-REGEL Motion: Übergänge, Morphs, Bewegungskurven und Pacing müssen beim ERSTEN Zeigen clean sein. Vor jeder Vorschau die Checkliste in memory/(interne Notiz) am gerenderten Bild abarbeiten: kein Stillstand/Einfrieren, kein Geschwindigkeitssprung an Nähten (eine Kurve statt Rampen), Übergaben mit Restgeschwindigkeit, Kamera easeInOut ohne Feder, UI-Landungen gedämpfte Feder 1-3 % Überschwinger, Elemente 2-4 f versetzt mit Tiefe, Motion Blur bei >20 px/Frame, abgenommenen Code 1:1 portieren statt neu erfinden
- Prüfen: Geschwindigkeit pro Frame ausgegeben (keine Null-Frames in Bewegung, kein Knick) + Kontaktbogen jede 2. Frame über jede Naht angesehen, bevor Nutzer die Vorschau bekommt

### F37 · preview/v22 · ALLGEMEIN
- Nutzer: „okay vorher am fenster sah deutlich besser aus jetzt sieht es aus als ob der Tisch mitten im Zimmer schwebt.“
- Regel L0221: Schreibtisch-Szene im Raum: Tisch steht AM FENSTER (nie frei mitten im Zimmer). Stimmung = warmes Abendlicht: Sonnenuntergangs-HDRI (z. B. venice_sunset) mit Sonne im Fensterausschnitt, Sonnen-Lampe auf dieselbe Richtung gedreht (~10° hoch, leicht seitlich, Lichtflecken auf dem Tisch), Dunst-Volumen NUR zwischen Fenster und Geräte-Rückseite (Strahlen sichtbar, Bildschirm bleibt klar), Raum-Grundlicht niedrig damit die Strahlen kontrastieren
- Prüfen: Totale: Tisch an der Fensterwand; Weitwinkel-Frame: Sonne/Glanz im Fenster, Lichtflecken auf dem Tisch, Bildschirm ohne Schleier

### F38 · preview/v22 · ALLGEMEIN
- Nutzer: „ich will vorher am fenster allerdings im warmen abendlicht das die sonnenstrahlen durch fenster strahlen“
- Regel L0221: Schreibtisch-Szene im Raum: Tisch steht AM FENSTER (nie frei mitten im Zimmer). Stimmung = warmes Abendlicht: Sonnenuntergangs-HDRI (z. B. venice_sunset) mit Sonne im Fensterausschnitt, Sonnen-Lampe auf dieselbe Richtung gedreht (~10° hoch, leicht seitlich, Lichtflecken auf dem Tisch), Dunst-Volumen NUR zwischen Fenster und Geräte-Rückseite (Strahlen sichtbar, Bildschirm bleibt klar), Raum-Grundlicht niedrig damit die Strahlen kontrastieren
- Prüfen: Totale: Tisch an der Fensterwand; Weitwinkel-Frame: Sonne/Glanz im Fenster, Lichtflecken auf dem Tisch, Bildschirm ohne Schleier

### F39 · preview/v23 · PROJEKT
- Nutzer: „ja nur die szene mit not an editor passt nicht also die transition ist an sich ganz okay aber die szene mit dem not an editor finde ich nicht gut hast du da andere ideen ?“
- Entscheidung: Nur diese Szene; konkret in F40 aufgelöst (Auftritt von rechts)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F40 · preview/v23 · ALLGEMEIN
- Nutzer: „es soll schon eine swipe transition sein also raus aus der szene mit dem macbook in die nächste szene vielleicht liegt es auch eher daran wie das not an editor reinkommt anstatt von unten reinzu kommen kann es auch von rechts rein rutschen“
- Regel L0223: Nach einer Swipe-Transition kommt der erste Text der neuen Szene in Swipe-Richtung rein (von rechts bei Swipe nach rechts), nicht von unten: horizontale Feder kritisch gedämpft (dx=d·e^-k·(1+k), tau ~0,075 s, KEIN Überschwinger, sonst laufen Wörter ineinander), Folgewort 2 f versetzt
- Prüfen: Bild-für-Bild über die Naht: Text bewegt sich in Swipe-Richtung, Wortabstand nie kleiner als im Ruhezustand

### F41 · preview/v24 · ALLGEMEIN
- Nutzer: „das sieht richtig kacke aus die transition vorher war smooth du hättest einfach nur ändern müssen das die worte nicht von unten reinkommen sondern von rechts...“
- Regel L0224: Wenn Nutzer sagt 'nur X ändern': NUR X ändern. Kurve, Dauer, Blur und Unterlage der abgenommenen Transition bleiben exakt. Vorher die abgenommenen Frames sichern, nach dem Umbau Frame für Frame gegen sie vergleichen (außerhalb von X < 2/255 Abweichung, Tempo-Profil gleich), erst dann zeigen
- Prüfen: Tempo pro Frame neu vs. abgenommen nebeneinander; Diff ausserhalb der geänderten Elemente < 2/255

### F42 · preview/v25 · ALLGEMEIN
- Nutzer: „okay sieht an sich ganz smooth aus man sieht nur für eine kurze zeit die sonne hinter dem Pc weshal es kurz wie ein blitz aussieht“
- Regel L0226: Vor einem Swipe aus einer 3D-/Kamerafahrt die letzten Bilder auf Unerwünschtes am Bildrand prüfen (Sonnenfleck, Lichtquelle, Raumkante kommt durch die Fahrt ins Bild). Lösung zuerst im Schnitt: die nächste Szene 1–3 Bilder früher einsetzen statt Szene/Licht ändern oder neu rendern
- Prüfen: Die letzten 4 Bilder vor jeder Naht einzeln ansehen; Maske weißer Pixel (min RGB>=245) außerhalb des Hauptobjekts = 0

### F43 · preview/v25 · ALLGEMEIN
- Nutzer: „das just this soll dann außerdem von rechts kommen und dazu ein Bild wie bei a 3D-world creator mit dem Wolken Bild von uns und einer skill file“
- Regel L0225: Quer-Auftritt nach einem Swipe: die alte Zeile geht auf der ANDEREN Achse raus (z. B. nach oben), die neue kommt in Swipe-Richtung (von rechts) – nie beide auf derselben Achse, sonst laufen die Wörter ineinander. Die Ausfahrt muss fertig sein, bevor das neue Wort die alte Position erreicht; vorher abhängige Akzente (Durchstreichen) entsprechend früher beenden
- Prüfen: Kontaktbogen über den Wechsel: kein Bild, in dem altes und neues Wort sich berühren

### F44 · preview/v25 · PROJEKT
- Nutzer: „jetzt noch 2 sachen sag mir ob es möglich ist oder nicht <Datei> 2026-11-26 um 10.21.25.mov schau hier bei dem video das kleine claude männchen holt ein laptop raus und fängt an zu tippen und der cursor effekt in der suchleiste das hätte ich gerne beides bei uns eingebaut in die szene geht das ohne  …“
- Entscheidung: Machbarkeitsfrage, beantwortet; Umsetzung in F46
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F45 · preview/v25 · ALLGEMEIN
- Nutzer: „nein verdammt bei blender bleibt alles gleich was ich meine ist das ist ja eine kamerafahrt nach rechts und du zeigst ja was neben dem macbook ist bei der transition und gehst dann ins nächste bild ich meine wenn das nächste bild also das mit not an editor früher kommt dann sieht man den fleck nicht“
- Regel L0226: Vor einem Swipe aus einer 3D-/Kamerafahrt die letzten Bilder auf Unerwünschtes am Bildrand prüfen (Sonnenfleck, Lichtquelle, Raumkante kommt durch die Fahrt ins Bild). Lösung zuerst im Schnitt: die nächste Szene 1–3 Bilder früher einsetzen statt Szene/Licht ändern oder neu rendern
- Prüfen: Die letzten 4 Bilder vor jeder Naht einzeln ansehen; Maske weißer Pixel (min RGB>=245) außerhalb des Hauptobjekts = 0

### F46 · preview/v25 · ALLGEMEIN
- Nutzer: „zum männchen das kann nur kurz gezeigt werden das ist egal es soll einfach als kleines extra passieren“
- Regel L0227: Bildschirm-Inhalt in einer fertigen Blender-Fahrt ändern, ohne die Szene anzufassen: Textur der Sequenz patchen (seq2_mod), Masken-Textur (grün) 25 %/1 Sample rendern -> Ausschnitt je Bild (Tracking gegen Firefly-Rauschen), dann nur diese Render-Border in voller Qualität rendern und einsetzen. Kosten ~ein Bruchteil des Vollrenders, Licht/Unschärfe/Bewegungsunschärfe exakt
- Prüfen: Unveränderte Pixel im Ausschnitt weichen < 2/255 vom Original ab

### F47 · preview/v27 · ALLGEMEIN
- Nutzer: „schai mal bei a 3D-world creator er lässt das bild größer werden und zeigt die skillfile“
- Regel L0228: Karte/Bild als Übergang ins Vollbild (a 3D-world creator-Stil): das BILD wächst bis über den Bildrand, der Inhalt darauf (Datei/Blatt) bleibt gleich groß, scharf und lesbar und gleitet zur Mitte; Text links wird von der wachsenden Karte zugedeckt statt weggeblendet. Nicht das Ganze zoomen und den Inhalt auflösen.
- Prüfen: Blattbreite in px am Anfang und Ende des Wachsens gleich (±5 %), Blatt in jedem Frame sichtbar

### F48 · preview/v27 · PROJEKT
- Nutzer: „okay das passt ich will das man auf dem laptop claude code sieht also wie in der ersten szene und die Datei dann reingezogen wird. außerdem ist die pause nach skill file viel zu lang“
- Entscheidung: Pause: bestehende Regel L0118 (Satzende kurz) war nicht angewendet, jetzt 0,50 s; Laptop/Claude Code + Reinziehen = Inhalt dieses Videos
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F49 · preview/v27 · PROJEKT
- Nutzer: „die pause after skill file ist immernoch zu lang“
- Entscheidung: Pausenlänge dieser Stelle; allgemeine Regel (Satzende kurz) existiert schon
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F50 · preview/v27 · PROJEKT
- Nutzer: „dann will ich das der zoom wieder in claude reinkommt und ein prompt getippt wird: "Make a Motion Design Video where u show smooth transitions and seemless morphs" das tippen soll wie beim 1 director video sein und zwar wie die szene : make me a cool motion video“
- Entscheidung: Prompt-Text und Zoom-Ziel dieser Stelle; Tipp-Technik aus Director-Video 1 übernommen
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F51 · preview/v27 · PROJEKT
- Nutzer: „okay was mich bis jetzt nur stört ist die szene mit not an editor und not a team ich finde da könnte wir was besseres machen -> ja mach mal das 1“
- Entscheidung: Variante gebaut, im A/B-Vergleich abgelehnt (siehe F52/L0229)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F52 · preview/v27 · ALLGEMEIN
- Nutzer: „okay die bisherige version ist besser“
- Regel L0229: Aufzählung 'Not X, not Y, just Z' als reine Typo mit orangenem Durchstreichen lassen, keine UI-Karten (Timeline, Team-Avatare) darunter
- Prüfen: Bei Negations-Aufzählungen nur Text + Strich, Props nur nach Rückfrage im A/B-Vergleich

### F53 · preview/v27 · PROJEKT
- Nutzer: „okay lass uns den prompt kürzer machen einfach nur: make me a seemless Motion video“
- Entscheidung: Prompt-Text nur für dieses Video
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F54 · preview/v27 · ALLGEMEIN
- Nutzer: „dann wenn das bild mit den wolken größer wird das sieht nicht smooth aus“
- Regel L0230: Karten-/Bild-Zoom bis Vollbild (Skalierung >2x) nie unter ~0.6 s (18+ Bilder bei 30 fps): easeInOut im Log-Maßstab über 0,64 s statt 0,46 s; und erst starten, wenn das gesprochene Wort davor ganz gelandet ist
- Prüfen: Frame-Diff-Profil: glockenförmig über >=18 Bilder, kein Sprung von ~0 auf Spitze in <6 Bildern

### F55 · preview/v27 · PROJEKT
- Nutzer: „vorher war das mitgehen der kamera besser“
- Entscheidung: Kamera-Mitgehen zurück auf vorherigen Wert
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F56 · preview/v27 · ALLGEMEIN
- Nutzer: „außerdem hat muss man den klick auf den enter button auch sehen wenn er sagt "and pressed enter"“
- Regel L0231: UI-Aktionen, die im VO genannt werden (klickt, drückt Enter, zieht), sichtbar mit echtem Mauszeiger zeigen: Zeiger kommt vom Bildrand im leichten Bogen mit Minimum-Jerk-Tempo (~0,45 s), Klick = Zeiger -14 % + Taste/Objekt reagiert (Objekt beim Packen kurz +8 %, setzt sich auf +5 %), Klick genau auf das gesprochene Wort
- Prüfen: Kontaktbogen: Zeiger sichtbar vor jeder Aktion, Klickbild liegt auf dem Wortanfang ±2 Bilder

### F57 · preview/v27 · PROJEKT
- Nutzer: „lass uns den prompt etwas länger machen lass uns "make me a cinematic motion video with seemless transitions" nehmen“
- Entscheidung: Prompt-Text nur für dieses Video
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F58 · preview/v27 · ALLGEMEIN
- Nutzer: „außerdem will ich das der mauszeiger von rechts reinkommt also es soll eine cleaner mauszeiger bewegung sein wie in echt, dann soll auch sehen wie wenn er die file anklickt sie kurz größer wird so als ob er sie packt und ranzieht und sie dann in den Mac rein zieht“
- Regel L0231: UI-Aktionen, die im VO genannt werden (klickt, drückt Enter, zieht), sichtbar mit echtem Mauszeiger zeigen: Zeiger kommt vom Bildrand im leichten Bogen mit Minimum-Jerk-Tempo (~0,45 s), Klick = Zeiger -14 % + Taste/Objekt reagiert (Objekt beim Packen kurz +8 %, setzt sich auf +5 %), Klick genau auf das gesprochene Wort
- Prüfen: Kontaktbogen: Zeiger sichtbar vor jeder Aktion, Klickbild liegt auf dem Wortanfang ±2 Bilder

### F59 · preview/v27 · ALLGEMEIN
- Nutzer: „es sieht nicht so clean aus wie bei dem 1 director video warum nicht ? muss der prompt länger sein das die bewegung schneller passiet ? außerdem wippt die kamera gefühlt also es zoomt nicht direkt auf die eingaben sondern gefühlt erst auf die skillfile“
- Regel L0232: Kamera, die getipptem Text folgt (Director-Video-1-Look): Fokus von Anfang an fest auf der Textzeile (kein Zielwechsel/Absenken = wippt), Zoom als EINE kritisch gedämpfte Kurve (tau ~0,14 s), nah ran (Text ~60 px hoch), Mitfahren 0,85 x Cursor-Tempo mit 0,35-s-Rampe, Bewegungsunschärfe beim Mitfahren nur ~1/8 Bild (sonst Text unlesbar)
- Prüfen: Vollbild-Ausschnitt mitten im Tippen: Text scharf lesbar; Tempo-Profil Zoom ohne zweiten Buckel

### F60 · preview/v27 · ALLGEMEIN
- Nutzer: „gefällt mir immernoch nicht es ist nicht schnell genug es muss schneller aufs enter kommen und dann bevor enter gedrückt wird ist eine kurze pause und wenn enter geklickt wird muss es wirklich sichtbar werden“
- Regel L0233: Klick-Moment in UI-Szenen: schnell zum Ziel (~0,4 s), dann kurze Hover-Pause (~0,3 s, Taste hellt auf, Bild kriecht), Klick deutlich: Taste drückt -18 % ein + Akzentfarbe-Blitz + Ring nach außen + Kamera-Punch ~4 %, danach echte Folge der Aktion zeigen (Feld leert sich, Nachricht erscheint) statt leerem Stand
- Prüfen: Kontaktbogen: Hover-Pause sichtbar, Klickbild mit Farbblitz, kein Frame-Diff < 1 nach dem Klick

### F61 · preview/v27 · PROJEKT
- Nutzer: „das nachdem watch muss kurz eine pause sein“
- Entscheidung: Pause nach Watch nur für diesen Schnitt
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F62 · preview/v27 · PROJEKT
- Nutzer: „und mach auch direkt mit dem ende vom video weiter ich will jetzt das wir zurück aus dem Bildschirm rauszoomen“
- Entscheidung: Szenen-Inhalt dieses Videos (Rauszoomen aus dem Bildschirm)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F63 · preview/v27 · PROJEKT
- Nutzer: „der zoom out zum laptop muss schneller sein“
- Entscheidung: Tempo dieses Zoom-outs
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F64 · preview/v27 · PROJEKT
- Nutzer: „und es muss text kommen bau die szene jetzt bis zum ende“
- Entscheidung: Text-Inhalt dieses Video-Endes
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F65 · preview/v27 · PROJEKT
- Nutzer: „ich habe überlegt ob das wir die szene mit dem Follow raus machen das wirkt wie ein call to action“
- Entscheidung: Schnittpunkt im Showvideo (vor der Follow-Szene, bei 17,3 s)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F66 · preview/v27 · PROJEKT
- Nutzer: „okay das every frame you just watched will ich anders angeordnet so wie bei dem direcor showvideo part 1 und zwar am anfang die szene mit Claude could make this“
- Entscheidung: Layout dieser Zeile
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F67 · preview/v27 · PROJEKT
- Nutzer: „dann das mit came from one file würde ich gerne das wir nochmal rauszoomen und zwar in eine Pixelart welt wo man auch ein Bildschirm sieht wo das video hier gerade abgespielt wird und dann kommt aus dem Bildschirm die File aber im Pixelart style. und es soll 3D sein mit came from one file so wie in  …“
- Entscheidung: Szenenidee dieses Videos (Pixel-Welt bei came from one file)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F68 · preview/v27 · PROJEKT
- Nutzer: „außerdem will ich am ende eine animation von einem Handy <Datei> 01-49-56_1.MP4 wie wenn jemand ein instagram kommentar schreibt baue es aber nach“
- Entscheidung: IG-Kommentar-Handy als CTA dieses Videos
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F69 · preview/v27 · PROJEKT
- Nutzer: „okay ich würde es anders machen beim just claude kommt ja der übergang zu dem handy eigentlich ich will ein übergang zu der nächsten szene mit everyframe you just watched und ich stelle mir es so vor das es eine zoom transition ist und stell dir vor du bist in dieser wolken welt im hintergrund und g …“
- Entscheidung: Übergang dieses Videos (Showvideo-Weiß → Flug auf den Laptop)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F70 · preview/v27 · PROJEKT
- Nutzer: „okay es muss am rand motion blur kommen weil jetzt sieht es aus als ob der bildschirm auf und zu kommt und nicht wir auf den bildschirm“
- Entscheidung: Flug-Übergang dieses Videos
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F71 · preview/v27 · PROJEKT
- Nutzer: „außerdem hört man noch ganz kurz das wort follow bzw den anfang“
- Entscheidung: Schnittpunkt Showvideo-Ton
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F72 · preview/v27 · ALLGEMEIN
- Nutzer: „okay der zoom out soll noch weiter gehen und die schrift came from that one file soll nicht 3D sein sie soll nur in einer 3D welt sein und nicht unbedingt im rechten winkel zur kamera sein schau bei a 3D-world creator bei seinen voxel 3d szenen ist viel bewegung das will ich auch“
- Regel L0234: Text in einer 3D-Welt: flache Schrift-Ebenen, schräg im Raum verankert (Wand, Tischkante), nicht extrudiert und nicht rechtwinklig zur Kamera; Kamera schwenkt in der Szene ständig (a 3D-world creator-Voxel-Stil)
- Prüfen: Wortflächen haben sichtbare Perspektive (Yaw/Pitch ≠ 0) und die Kamera bewegt sich während des Holds >0,5 Diff/Frame

### F73 · preview/v27 · PROJEKT
- Nutzer: „jetzt came from that one file ich will das die wörte um die skillfile herum geschrieben sind die kamerafahr ist schon besser“
- Entscheidung: Anordnung der Wörter um die Skill-Datei
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F74 · preview/v27 · PROJEKT
- Nutzer: „danach bei dem and right now youre thinking no way will ich auf der pinwand was stehen haben“
- Entscheidung: Pinnwand-Beat dieses Videos
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F75 · preview/v27 · PROJEKT
- Nutzer: „es soll näher auf die Pinnwand gezoomt werden ich will nicht mehr in den bildschirm rein ich will auf der leinwand bzw auf der pinwand eine art vox style animation“
- Entscheidung: Pinnwand-Kamera dieses Videos
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F76 · preview/v27 · PROJEKT
- Nutzer: „dann die nächste szene zum handy will ich dass das handy auch so in der art reingeflogen kommt wie beim smooth animations video am ende“
- Entscheidung: Handy-Einflug aus Showvideo-Posen portiert
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F77 · preview/v27 · PROJEKT
- Nutzer: „die zettel sind viel zu groß finde ich sie müssen kleiner sein und es muss näher am pinboard sein“
- Entscheidung: Timing/Framing dieses Endes
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F78 · preview/v27 · PROJEKT
- Nutzer: „da muss eine zoom transition kommen bei dem No way sonst passt die handyszene nicht“
- Entscheidung: Timing/Framing dieses Endes
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F79 · preview/v27 · PROJEKT
- Nutzer: „und die pause nach just Claude bevor es zu every frame you just watched kommt ist zu lange und der flug zum pc auch“
- Entscheidung: Timing/Framing dieses Endes
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F80 · preview/v27 · ALLGEMEIN
- Nutzer: „diese orangen kreise beim handy passen halt gar nicht und machen es voll kaputt ich will das es auf weißem hintergrund ist“
- Regel L0235: Hintergrund-Ringe/Flächen hinter UI-Mockups (Handy) neutral weiß/hellgrau, nie in Akzentfarbe (orange) — Akzentfarbe nur für Text/Marker
- Prüfen: Bildmittel hinter dem Handy: Sättigung < 0,1

### F81 · preview/v27 · PROJEKT
- Nutzer: „okay die transition ist nicht smooth es taucht einfach random ein weißer punkt auf in den wir rein gehen das passt null man muss durchs bild fliegen und dann kommt das handy“
- Entscheidung: Übergang Pinnwand→Handy dieses Videos
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F82 · preview/v27 · PROJEKT
- Nutzer: „die pause zwischen one file und right now ist auch zu lang“
- Entscheidung: Pause dieses Videos
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F83 · preview/v27 · PROJEKT
- Nutzer: „danach fange wir mit den soundeffketen an schau sie dir in den vergangen showcase videos vom director an“
- Entscheidung: SFX Ende nach Director-Showcase-Klangsprache (eigen/sfx_end.py)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F84 · preview/v27 · PROJEKT
- Nutzer: „okay lass uns mit den soundeffekten starten“
- Entscheidung: SFX-Lücke 5,6–12,3 s dieses Videos gefüllt (Cues in edit/sfx/mix_sfx.py B)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F85 · preview/v27 · PROJEKT
- Nutzer: „das not an editor not a team das papergeräusch passt gar nicht“
- Entscheidung: Papier-Sound beim Durchstreichen durch kurze Strich-Whooshes ersetzt
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F86 · preview/v27 · PROJEKT
- Nutzer: „die 3 punkte am anfang will ich den selben soundeffekt wie bei director showcase 1“
- Entscheidung: Punkte-Klicks 1:1 aus Director Showcase (click1 -24/-23/-22, rate 1/1.08/1.16) auf Punkt-Erscheinen gelegt
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F87 · preview/v27 · PROJEKT
- Nutzer: „es sind nicht die selben klicks“
- Entscheidung: Nutzer: doch dieselben Klicks, nichts zu ändern
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F88 · preview/v27 · OFFEN
- Nutzer: „mir fehlt etwas atmosspehre in dem video und der swipe zu not an editor passt nicht so gut hast du andere zur auswahl ?“
- Entscheidung: noch offen. Zur Auswahl liegen im Projekt preview/v27/swipe_auswahl/Swipe_1..4.mp4 und die Atmo-Fassungen A/B (siehe sound.md).

### F89 · preview/v27 · PROJEKT
- Nutzer: „dann das not a team soll mit dem click soundeffekt reinkommen wie bei director 1 der text“
- Entscheidung: a team: tick50-Textklick wie Showcase statt Swoosh
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F90 · preview/v27 · PROJEKT
- Nutzer: „dann wenn der mauszeiger die datei nimmt muss auch ein mouseclick kommen“
- Entscheidung: Mausklick beim Packen des Blatts (7,25)
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

### F91 · preview/v27 · PROJEKT
- Nutzer: „dann gave it one prompt bitte ein anderes tipp symbol und bei enter muss auch ein anderer sound rein“
- Entscheidung: Prompt-Tippen = Showcase Keyboard Writing 02, Enter = Button-Sound
- Prüfen: neben der vorherigen Vorschau ansehen; gilt nur für dieses Video.

## Hinweise zu Abweichungen zwischen Regel und abgenommenem Code

- **L0223** beschreibt den Text-Auftritt nach dem Swipe als kritisch gedämpfte Feder (tau 0,075 s, kein Überschwinger). Im abgenommenen Stand v30 (26.11.) ist `slide()` zwar definiert, wird aber nicht aufgerufen. „Not“ nutzt den Versatz aus `rise()` als x-Wert (SETTLE = 8 % Überschwinger über 0,55 s). „an editor,“ läuft über `S2·0,95·(1 − SOFT(u/0,34))`. Abgenommen ist also die Fassung mit Überschwinger. Wer die Regel wörtlich nimmt, baut eine ungetestete Variante.
- **L0234** (flache, schräge Schrift in der 3D-Welt) widerspricht dem älteren Bibliotheks-Negative `negatives/2d-text-in-3d-welt` (extrudierter 3D-Text). Für What If gilt Nutzer-Wort aus F72: „soll nicht 3D sein, sie soll nur in einer 3D welt sein“. Siehe `negatives/what-if-text-extrudiert-frontal`.
