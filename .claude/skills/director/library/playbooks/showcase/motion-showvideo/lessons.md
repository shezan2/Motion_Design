# Motion Showvideo – Lessons

Jede Korrektur von Nutzer aus `edit/.director/state.json` (F01–F54) und `log.jsonl` (L0105–L0139). Zu jeder gibt es Worte des Nutzers, die daraus abgeleitete Regel und wie man sie prüft.

- **allgemein** = gilt für jedes Video dieser Art.
- **nur Projekt** = Entscheidung nur für dieses Video.

## Allgemeine Regeln

| Lesson | Nutzer (wörtlich) | Regel | Prüfen | Geltung |
|---|---|---|---|---|
| L0105 (F01) | "stopp ich will das im Apple Design haben also wirklich wie ref-seamless" | Apple-Design heißt: Liquid-Glass-UIs von iOS/macOS 26 (Notification, Maps, Tab-Bar, Dock, Lock Screen, iMessage), keine Nicht-Apple-Szenen (Neon, Social-Posts, Discord). | Jede Szene einem echten Apple-UI-Element zuordnen können | allgemein (Stil Apple) |
| L0106 (F03/F04) | "die soundeffekte finde ich gar nicht passend / ich will mehr swoosh oder whoosh sound oder swipes wenn die morphs passieren und wenn transitions kommen" | Swoosh/Whoosh auf jedem Morph und jeder Transition (auf dem schnellsten Moment), leise Ticks beim Tippen; kein Drone, kein Raumton, keine tiefen Impacts. | Cue-Liste: jeder Morph/Schnitt hat einen Whoosh innerhalb ±2 f der Spitzengeschwindigkeit; 0 Drones | allgemein (UI-Stil) |
| L0107 (F06/F08) | "damit eine Transition smooth wirkt muss das objekt danach die selbe geschwindigkeit beim reinkommen haben und in der selben bewegung sein wie das vorherige objekt" / "wenn du es in den motion graphics die wir nachgemacht haben anders gelernt hast dann wende die regelung an." | Tempo und Richtung an der Naht übernehmen, auch im Hintergrund. Gelernte Regeln aus Nachbauten gelten. | Geschwindigkeit letzter/erster Frame an der Naht: Verhältnis 0,9–1,1, gleiche Richtung | allgemein |
| L0108 (F07) | "wir brauchen ausserdem fuer die dreh transition ein objekt was sich dann auch dreht und an der richtigen position landet" | Dreh-Transitions drehen ein konkretes Objekt, das an seiner Zielposition landet; nie die Szene drehen. | Gibt es ein Objekt, das vor und nach der Naht dasselbe ist? Landepunkt < 5 px vom Ziel | allgemein |
| L0109 / L0110 → ersetzt durch L0112 (F11/F12/F17) | "okay das liquid glas sieht nicht so gut aus mach es wieder so wie es am anfang war aber die hoehe bleibt gleich" | Durchsichtiges Glas (2–20 % Weiß) und Lupen-Brechung wurden gebaut und wieder verworfen. Glas-Karten auf dunklem Wallpaper sind Milchglas: blur 30, 66–78 % Weiß, dunkle Schrift. | Glasfüllung ≥ 60 % Weiß, Schrift dunkel, Text am Render lesbar | allgemein (Glas auf dunklem Bild) |
| L0111 (F14) | "ist der swipe zu just like this wirklich die geschwindigkeit wie beim orginal von ref-seamless ?" | Abgehendes Objekt voll deckend, solange es beschleunigt; nur die letzten ~5 f ausblenden. | Deckkraft = 1 bis 5 f vor der Naht | allgemein |
| L0113 (F18) | "der cursor also der blaue strich nicht mit dem text geht" | Nur getippte Zeichen belegen Platz; Cursor beim Tippen immer sichtbar, blinkt nur in Pausen. | Cursor-x ≤ 4 px hinter dem letzten Zeichen in jedem Tipp-Frame | allgemein |
| L0114 (F19) | "der regler ist unscharf also man sieht die pixel" | Ab Zoom > ~1,3 Elemente mit backdrop-filter/filter in Bildschirmkoordinaten zeichnen, nicht im skalierten Container. | Kanten am Zoom-Frame auf 200 % ansehen: keine Treppen | allgemein (Remotion/Chrome) |
| L0115 (F20/F23) | "bewegt sich nicht smooth / bei uns springt sie von show you how to get eher hin und her" | Ein Indikator über mehrere Ziele = EINE Fahrt, Ruhe nur am Anfang/Ende; Dehnung ≤ 12 %, Glas-Vergrößerung ≤ 1,12. | 0 Geschwindigkeits-Nullstellen zwischen erstem und letztem Ziel | allgemein |
| L0116 (F21) | "ich habe überlegt ob wir nicht einfach pausen beim voiceover einbauen das es passt und die bewegegung nicht zu schnell ist" | Ist die Bewegung zu schnell für die Wörter, die VO strecken statt die Animation zu hetzen. Später durch L0117/L0118 eingegrenzt: Pausen nicht zu lang machen. | — | allgemein, eingeschränkt |
| L0117 / L0118 (F24–F26) | "nein passt nicht du musst die pausen natuerlich cutten" / "after im going to the pause is way to long" / "die pausen sind immernoch zu lang" | VO-Pausen hörbar messen (> max−25 dB = Sprache). Im Satz ~0,12 s, am Satzende ~0,28 s, nur in Stillen schneiden, 25-ms-Blenden. Im Zweifel neu aufnehmen. | Pausen im Satz ≤ 0,12 s, am Satzende ≤ 0,3 s (gemessen, nicht nach Transkript) | allgemein |
| L0119 (F28) | "wenn der regler auf to get landet soll er wenigstens nachfedern oder sich bei der bewegung stretchen ... wir brauchen sowas als regel damit bewegung nicht so robotisch aussieht" | Bewegte Objekte holen aus, strecken sich mit der Geschwindigkeit und federn bei der Landung leicht nach. Die Kamera nie. | Landung: Überschwinger 1–3 %; Streckung bei Spitzentempo > 0 | allgemein |
| L0120 (F29) | "der bounce ist jetzt zu hart also zu stark es soll ganz subtil sein" | Interface-Landungen federn 1–1,5 % (zeta ~0,8) ohne sichtbaren Rückschwinger; Form-Nachschwingen ≤ 3 %. | Überschwinger messen ≤ 1,5 % (Linse ≤ 2,5 %) | allgemein |
| L0121 (F30) | "das objekt bei how to get finde ich immernoch nicht smooth" | Zwei Kanten mit Versatz (Hinterkante folgt 1–2,5 f später) statt starrer Breite. | Kantenversatz vorhanden, Breite wächst aus der Bewegung | allgemein |
| L0122 (F31) | "ja smooth schon aber es passt nicht zu unserer bewegung mache es wieder wie vorher aber implementiere sachen daraus und feder es am ende einfach ein bisschen" | Fremde gemessene Bewegung nicht 1:1 übernehmen, wenn das Video schon eine eigene Sprache hat; nur Zutaten einbauen. | Gleiche Federparameter-Familie wie die schon abgenommenen Szenen | allgemein |
| L0123 (F32/F33) | "der zoom auf den regler ... sieht sehr robotisch aus die bewegung stoppt einfach" | Kamerafahrt in eine Übergabe endet mit ~60 % Restgeschwindigkeit und kriecht weiter; abgehende Ebene nie einfrieren. | Kamera-Geschwindigkeit am Übergabeframe > 0, 0 Standbilder an der Naht | allgemein |
| L0124 (F34) | "wenn über 3D camera moves gesprochen wird ich am liebsten auch 3D camera moves zeigen würden" | Benennt die Stimme eine Technik, zeigt das Bild die Sache selbst. Bei Unsicherheit A/B bauen. Hier wurde A (Kalender) gewählt, B (3D-Bühne) geparkt. | Gibt es zur genannten Technik eine Fassung, die sie selbst zeigt? | allgemein |
| L0125 (F35) | "die swipe transition ist nicht smooth" (Verweis ref-seamless-11 s 9–12) | Swipe nach ref-seamless: alte Szene ~200 px exponentiell beschleunigend, harter Schnitt bei Spitzentempo, neue bremst exponentiell. | Weg vor dem Schnitt ≈ 10 % der Bildbreite; Tempo am Schnitt ≈ gleich | allgemein |
| L0126 (F40) | "sieht scheisse aus passt gar nicht mach lieber das Claude fenster wo man sachen eintippen kann" | Nennt die VO ein Werkzeug, zeigt das Bild dessen echte Oberfläche, keine Metapher. | Werkzeug in der VO = Werkzeug-UI im Bild | allgemein |
| L0127 (F41) | "bitte das dark theme bei claude und du hast in dem einen showcase video doch schon genau sowas gezeigt" | Claude-UI immer dunkel; vor jedem UI-Bau die abgenommenen Showcases nach dem Baustein durchsuchen. | Fenster #1a1a19 / #262624, Composer #2f2f2e | allgemein (Claude-UI) |
| L0128 (F45) | "bei 'or maybe a little bit more subtle' steht der ganze block lange still ... die drehung aus der dreh-transition langsam weiterfuehren" | Nach einer Dreh-Transition langsam in dieselbe Richtung weiterdrehen, nie stillstehen. | 0 Frames ohne Bewegung zwischen Landung und nächster Aktion | allgemein |
| L0129 / L0134 / L0135 (F43/F49/F50) | "ich will das es real aussieht also nicht billig nachmachen" / "das wichtige bei hochwertigem Motion Design mit Ui features ist es die Ui so echt wie moeglich aussehen zu lassen" | Echte Icons, echtes Material, echtes Verhalten, Layout nach Screenshot. | Icons aus /Applications, Maße gegen Screenshot gemessen | allgemein |
| L0130 (F44) | "Profil 1zu1 nachbauen (nicht Screenshot reinnehmen), Follow-Button, Profilbild und Buttons kommen 3D aus dem Handy raus" | App-Screen als Code nachbauen (Maße/Farben vom Screenshot), nur Fotos ausschneiden; Handy als 3D-Körper auf gemessenen Posen. | Kein Screenshot-Bild im Screen, nur Code-UI | allgemein |
| L0131 (F46) | "ist schon in die richtige richtung aber schau hier von 11 bis 16 sekunden (ref-seamless-11)" | Dock-Szenen mit der gemessenen bd11-Dock-Bewegung (tracks_D). | Messages-x folgt der Tabelle 1293 → 218 in 22 f | allgemein (Dock) |
| L0132 (F47) | "die follow animation am ende bitte näher an dem edit von motionbyemile" | Handy-CTA nach motionbyemile S5: Ringe decken das Bild und ziehen sich ums Handy, PnP-Bahn, Milchglas-Screen, dann Diagonal-Wisch, Pop-ins 2 f versetzt, auf die Marke umfärben. | Ring-Durchmesser folgt EM_D; Pop-in-Stagger 2 f | allgemein (Handy-CTA) |
| L0133 (F48) | "das follow am ende ist schon gut aber es ist ein bisschen zu nah am bildschirm" | Handy-CTA nicht zu nah: ganzes oberes Handy mit Profilkopf im Bild; Handy bleibt stehen, solange die VO läuft. | Profilkopf vollständig im Bild (keine Kante angeschnitten) | allgemein |
| L0136 (F51) | "bei claude links das kannst du weglassen mir ging es um die suchleiste an sich das die 1zu1 ist ... es ging mir nur ums aussehen" | "Echt" heißt: das Element selbst 1:1, nicht das ganze Programm. Abgenommene Größe, Aufteilung und Übergang bleiben. | Diff gegen den abgenommenen Stand: nur Look geändert | allgemein |
| L0137 (F52) | "das dock sieht gut aus aber die transititon zum handy danach finde ich nicht gut" | Aus einem Icon heraus: ease-in in das Element fahren, die neue Welt bricht daraus auf; neuen Hintergrund erst zeigen, wenn er gedeckt ist. | Kein Luminanzsprung auf Weiß in 1 f am Szenenwechsel | allgemein |
| L0138 (F53) | "okay sieht besser aus aber warum schuettelt das handy sich nochmal ?" | Gemessene Posen vor dem Wiederverwenden glätten (Gauss sigma ~4 f). | 2. Ableitung der Position < 0,5 px/f² nach der Landung | allgemein |
| L0139 (F54) | "und das handy soll sich nicht zu weit drehen + die elemente sollen auch nicht zu weit rausstehen" | 3D dezent: Drehung ~45 % der Referenz, Elemente ~55 px (bei 470 px Handy) aus dem Screen. | ry-Faktor ≤ 0,5; Lift ≤ 12 % der Handybreite | allgemein |

## Nur dieses Projekt (keine Regel)

| Feedback | Nutzer (wörtlich) | Entscheidung |
|---|---|---|
| F02 | "bei szene s10 würde claude besser passen" | S10 zeigt Claude |
| F05 | "mach das bitte am anfang in den Hintergrund (macos-tahoe-26 Wallpaper)" | Tahoe-Wallpaper in S01 |
| F09/F10 | "nein das passt gar nicht (A2: 360°-Drehung in der Bildebene)" | Zwischenschritt; Variante A bleibt |
| F13 | "die höhe sollte niedriger sein" | Karte 1360x600 |
| F15 | "ganz am anfang will ich das apple nachrichten icon" | Messages-Icon in der Notification |
| F16 | "silky smooth animations am anfang auch zu groß" | Spotlight 1120x116 |
| F22 | "schau beim liquid glass video dir die szene von 8 sekunden bis 12 sekunden an" | Referenz-Variante R gebaut und verworfen ("vorher besser") |
| F27 | "finde alle nicht gut vielleich muss ich das voiceover neu machen" | VO neu aufgenommen (Showcase 3 → vo_v7) |
| F36–F38 | "mach bei version A weiter mit der nächsten szene" | S05 = Kalender (A); 3D-Bühne B geparkt |
| F39 | "ja passt (S07 kinetic type)" | Abnahme S07 |
| F42 | "ja passt (S08 Claude dark)" | Abnahme S08 |
| v31 | "ja das passt so" | Abnahme des ganzen Videos |

## Die 5 wichtigsten

1. Naht = eine Kurve: Tempo und Richtung über den Schnitt übernehmen (L0107, L0125).
2. Nie Stillstand und nie Geschwindigkeit 0 an einer Übergabe: Restgeschwindigkeit, Kriechen, Nachdrehen (L0123, L0128).
3. Landungen leicht federn (1–1,5 %), mit Ausholen und Strecken; die Kamera federt nie (L0119, L0120).
4. Echte UI statt Metapher: das genannte Werkzeug, echte Icons, aber nur das Element 1:1 (L0126, L0129, L0136).
5. Gemessene Referenzbewegung nur als Zutat, glätten und dämpfen (L0122, L0138, L0139).
