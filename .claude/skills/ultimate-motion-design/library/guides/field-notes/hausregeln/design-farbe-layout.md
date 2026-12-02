# Hausregeln — Design, Farbe, Layout, UI, Markierungen

Was ins Bild kommt und wie es aussieht: Layout 9:16, Grafik-Formen, echte Software-UI, Glas, Farbe, Markierungen.
Format: Regel → `Prüfen:` am Render → Herkunft (Lesson-IDs).

## Layout 9:16
- **Augen ~45 % von oben, Captions knapp unter der Mitte, viel Leerraum, eine Idee pro Bild. Clutter wirkt billig.**
  Prüfen: Die Augenlinie liegt bei ~0,45 H. — `L0010`
- **Instagram-Safe-Zones (1080×1920): lesbare Grafik und Text oben ≥ 270 px, unten ≤ 1530 px, rechts ≤ 930 px.**
  Prüfen: Die Bounding-Boxes aller Texte gegen top 270 / bottom 1530 / right 930 messen. — `L0011`

## Grafik-Form
- **Die Grafik-Form folgt dem, was der Beat behauptet (Zähler, Kommentarblatt, Umwandlung …), nicht jedes Mal dieselbe Listenkarte.**
  Prüfen: Keine zwei aufeinanderfolgenden Einblendungen mit derselben Form. — `L0023`
- **Einblendungen wiederholen nicht, was die Caption sagt: die Caption trägt die Worte, die Grafik das Bild und die Menge (Icons statt grauer Textkarten). Ausnahme: wichtige Zahlen.**
  Prüfen: Keine Einblendung, deren Text gleich dem Caption-Text ist. — `L0024`
- **Benennt die Stimme eine Sache oder Technik („3D-Kamerafahrten“), zeigt das Bild genau diese Sache selbst (echte 3D-Bühne mit Orbit/Dolly), nicht nur eine UI-Metapher dafür. Bei Unsicherheit A/B.**
  Prüfen: Pro Beat: zeigt das Bild, was gesagt wird? — `L0124`
- **Sekundäranimation ist Pflicht: Glanz auf Requisiten, Glas sieht nach Glas aus, Licht fällt konsistent auf alles, kleine Lebenszeichen, Effekte mit plausiblem Auftritt (Tropfen kommt unter dem Haar hervor statt zu poppen). Die Grundform können alle, die Details machen den Unterschied.** „Mehr Details“ heißt, die vorhandenen Objekte reicher auszuarbeiten, nicht mehr Objekte hinzuzufügen.
  Prüfen: Vor der Abgabe die Detail-Checkliste durchgehen: Material-Look, Licht auf ALLEN Flächen im Lichtweg, ein Glanzmoment je Requisit, Nebenfiguren leben. — `L0065`
- **Mechanik einer Referenz (Timing, Explosion, Flug) darf bleiben, aber mit eigener Farbwelt und eigenen Objekten. Nie Referenz-Farben + Referenz-Objekte zusammen übernehmen.**
  Prüfen: Paletten nebeneinander: keine Hauptfarbe gleich; die Objekte passen zum Thema des eigenen Videos. — `L0186`

## Farbe und Flächen
- **Hintergrund-Ringe und -Flächen hinter UI-Mockups (Handy) sind neutral weiß/hellgrau, nie in Akzentfarbe. Die Akzentfarbe gehört Text und Markern.**
  Prüfen: Bildmittel hinter dem Mockup hat Sättigung < 0,1. — `L0235`
- **Vignetten und Abdunklungen nie mit harter Kante: Smoothstep-Verlauf über ≥ halbe Bildbreite plus großflächiges Weichzeichnen (σ ≈ 70 px bei 1440 px Breite).**
  Prüfen: Kontaktbogen: keine sichtbare Kante oder Form im Dunkelverlauf. — `L0192`
- **Glas-Karten auf dunklem Wallpaper (eigenes Design): Milchglas (backdrop blur 30, saturate 1,4, Weiß 66–78 %) mit dunkler Schrift (#111) sieht besser aus als klares Glas oder Lupen-Brechung. Im Nachbau dagegen wird das Glas so durchscheinend gemessen, wie es im Original ist (Fit innen = a·bg + b), und abgerundete Rechtecke behalten erkennbare Ecken (Radius ±3 px, nicht pillenrund).**
  Prüfen: Eigenes Design: Karte hell-milchig, Text dunkel. Nachbau: Glas-Fit wie im Original, Eckradius ±3 px. — `L0112, L0044` (`L0112` ist neuer und gilt für eigene Designs)

## Echte Software-UI
- **Nennt die Stimme ein Werkzeug oder Produkt, zeigt das Bild dessen echte Oberfläche (z. B. Chat-Fenster mit Eingabefeld, Prompt tippt, Antwort kommt), keine generische OS-Metapher. So echt wie möglich: Layout px-genau nach Screenshots, echte Labels und Icons, keine Fantasie-UI. Wiedererkennen ist das Ziel. Private Namen (Chats, Fenster) werden durch neutrale ersetzt.**
  Prüfen: Render-Standbild neben Screenshot: gleiche Elemente an gleicher Stelle, gleiche Farben. — `L0126, L0134`
- **„Echt“ heißt: das genannte Element (z. B. die Eingabeleiste) sieht 1:1 aus, aber NICHT das ganze Programm drumherum. Abgenommene Größe, Bildaufteilung und Übergang bleiben, nur der Look wird getauscht.**
  Prüfen: Vergleich mit der vorigen Fassung: Größe und Timing gleich, nur der Look geändert. — `L0136`
- **Vor jedem UI-Bau zuerst die eigenen abgenommenen Projekte nach dem Baustein durchsuchen.** Beispielwerte einer KI-Chat-App im Dark Theme: Fenster #262624, Composer #30302e mit feinem hellem Rand, Platzhalter 45 % Weiß, runder Senden-Knopf in Akzentfarbe; nach dem Senden fliegt der Text hoch und ein Denk-Indikator steht im Feld.
  Prüfen: Die UI entspricht dem abgenommenen Baustein. — `L0127, L0129`
- **macOS-Oberflächen echt: echte App-Icons aus dem System exportieren statt nachzuzeichnen (fehlende 1:1 nachbauen). Das Dock ist dunkles Rauchglas (Grau rgba 40–58, Blur 30) mit dünnem hellem Rand, Radius ~24 % der Bandhöhe, Trennstrich vor dem Papierkorb, rote Badges, Laufpunkte und dunklen Tooltips mit weißer Schrift. Echtes Verhalten: Icon rausziehen → „Entfernen“ → Poof, die Lücke schließt sich, Start-Hüpfer; die Vergrößerung folgt dem Zeiger (Gauß).**
  Prüfen: Standbild neben einem Dock-Screenshot: Bandfarbe, Rand, Trennstrich, Badge und Tooltip stimmen. — `L0129, L0131, L0135, L0215`
- **Handy-/Profil-Szenen: den App-Screen 1:1 als Code nachbauen (Maße vom Screenshot gemessen, nie den Screenshot einfügen; nur Fotos wie das Profilbild ausschneiden). Das Handy ist ein 3D-Körper, und Buttons heben sich dezent aus dem Screen (~55 px bei 470 px Handybreite, mit Schatten). Die Drehung um die Hochachse ist dezent, nach der Landung dreht es kaum nach.**
  Prüfen: Das Profil ist lesbar, die Elemente heben sich knapp ab, das Handy steht am Ende fast frontal, und kein Screenshot ist im Bild. — `L0130, L0139`
- **Handy-CTA (Follow/Profil): Elemente wachsen aus Punkten (2 f versetzt), der Screen geht erst in Milchglas, dann wischt er diagonal. Nicht zu nah framen: das ganze obere Handy mit Profilkopf ist im Bild (Oberkante ≥ 60 px unter dem Bildrand), und das Handy bleibt bis zum Videoende stehen, solange die VO läuft.**
  Prüfen: Im Standbild am Ende ist der Profilname lesbar und nichts angeschnitten. — `L0132, L0133`
- **UI-Aktionen, die die VO nennt (klicken, Enter drücken, ziehen), werden mit echtem Mauszeiger gezeigt. Der Zeiger kommt vom Bildrand im Bogen (~0,4–0,45 s), dann folgt eine kurze Hover-Pause (~0,3 s, die Taste hellt auf). Der Klick ist deutlich: Zeiger −14 %, Taste drückt −18 % ein, Blitz in Akzentfarbe, Ring nach außen, Kamera-Punch ~4 %. Gepackte Objekte werden kurz +8 % größer und setzen sich auf +5 %. Danach zeigt das Bild die echte Folge der Aktion, keinen leeren Stand.**
  Prüfen: Kontaktbogen: Zeiger vor jeder Aktion sichtbar, das Klickbild liegt auf dem Wortanfang ±2 Bilder, nach dem Klick ist das Frame-Diff nie < 1. — `L0231, L0233`
- **Apple-Design heißt Liquid-Glass-Oberflächen von iOS/macOS (Notification, Maps, Sidebar/Tab-Bar, Dock, Lock Screen, Messages), keine Nicht-Apple-Szenen (Neon-Wände, Social-Posts).**
  Prüfen: Jede Szene ist eine erkennbare Apple-UI in Glas. — `L0105`

## Markierungen (Pfeile, Kreise, Boxen)
- **Pfeilwinkel variieren (schräg oder rechtwinklig, nie alle gleich), schnell rein und raus, Pfeile bewegen sich mit dem Ziel mit. Alternativen sind ein roter Kreis ums Objekt oder ein rot/grünes Aufleuchten.**
  Prüfen: Keine zwei aufeinanderfolgenden Pfeile mit gleichem Winkel. — `L0001`
- **Rote Marker-Boxen nie schief (keine Rotation, kein Skew), immer gerade und eckig.**
  Prüfen: Marker-Box rotate/skew = 0. — `L0009`
- **Pfeile und Markierungen nie ins Caption-Band legen.**
  Prüfen: Die Pfeil-Bounding-Box schneidet das Caption-Band nicht. — `L0033`
- **Kreis auf rotem Untergrund gelb statt rot. Kreise bekommen keinen weißen Rand oder Schatten. Bei Pfeilen ist der rote Pfeil mit weißer Umrandung die sauberste Variante, er kommt am häufigsten, und es wird zwischen mehreren Pfeil-Assets abgewechselt.**
  Prüfen: Liste der Pfeil-Assets im Build: ≥ 2 verschiedene. — `L0041, L0238` (`L0238` ersetzt „keine weißen Ränder an Pfeilen“ aus `L0041`)
