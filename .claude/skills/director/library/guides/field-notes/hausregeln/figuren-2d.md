# Hausregeln — 2D-Figuren (Stickman, Cartoon, Erklärfiguren)

Für gezeichnete Figuren in Erklär- und Story-Videos, ob nachgebaut oder eigen. Die ausführliche Stilbibel mit Prüfablauf steht in `../../../styles/stickman-explainer/regeln.md`; hier stehen die allgemeinen Regeln, die für jede Figur gelten. Rund 70 % der Korrekturen an Figuren waren Wiederholungsfehler, deshalb wird vor jedem Zeigen diese Liste abgehakt.
Format: Regel → `Prüfen:` am Render → Herkunft (Lesson-IDs).

## Gelenke und Boden
- **Gelenke funktionieren und Füße berühren den Boden. Gehen/Rennen ist ein echter Zyklus: der Oberschenkel schwingt aus der Hüfte, das Knie knickt deutlich nach vorn (Rennen 20–65°, Gehen 10–30°), Hüfte und Oberkörper pendeln mit, die Zykluslänge wird am Original gezählt. Die Körperhöhe wird pro Frame aus der Beingeometrie (inkl. Vorlehnen) berechnet, so dass der tiefere Schuh exakt auf der Bodenlinie steht. Kein festes y, kein künstliches Hüpfen.**
  Prüfen: Bein-Crop alle 2 f: die Schuhunterkante liegt auf der Bodenlinie, das Knie ist klar geknickt. — `L0167, L0168`
- **Läuft die Figur im Original im PROFIL (Gesicht zur Laufrichtung, schmaler Körper, ein schwingender Arm, große Schritte), wird eine Profilansicht gebaut, nie frontal mit wackelnden Beinen.**
  Prüfen: Crop alle 4 f: Blickrichtung und Schrittweite wie im Original. — `L0164`

## Arme
- **Arme nie nur über ein IK-Handziel mit Standardlängen setzen. Pro Geste die Peak-Frames im Original als Gitter-Crop öffnen und je Arm DREI Punkte ablesen (Schulter, Ellbogen, Hand). Dazu notieren, ob der Arm überhaupt sichtbar ist und was die Hand hält. Ober- und Unterarm bekommen gemessene Längen, die Ellbogenseite wird explizit gesetzt. Zuerst die Figur selbst vermessen, denn eine falsche Position macht jede Armmessung falsch.**
  Prüfen: Armcheck je Figur über Anfang, Mitte und Ende jeder Geste: Ellbogen ±25 px, Hand ±20 px, keine Flügel-Ellbogen. — `L0157, L0161, L0163, L0165, L0171`
- **Ellbogen nie nach innen: der Ellbogen liegt außen (weg von der Körpermitte), nie quer über dem Torso. Zeigt das Original keinen Arm (Hände vor dem Bauch, Becher vor der Brust), wird der Arm hinter den Torso gelegt und nur die Hand gezeichnet, oder gar nicht. Ein hängender Arm, dessen Hand gehalten wird, ist unsichtbar, nur die Hand ragt an der Torso-Ecke heraus. Pose-Sprünge im Original werden als harte Wechsel übernommen.**
  Prüfen: Pro Arm Schulter → Ellbogen → Hand als Linie verfolgen: zeigt der Knick zur Körpermitte, ist es falsch. — `L0162, L0163, L0172`
- **Kein dunkler Innenkanten-Strich auf den Ärmeln, wenn das Original flache Ärmel hat, sonst sehen abgewinkelte Arme verdreht aus. Immer auch in Normalgröße gegen das Original ansehen, nicht nur Punkte im Gitter.**
  Prüfen: Vergleichsframe in Originalgröße: Ärmel einfarbig, der Oberarm setzt auf Schulterhöhe an. — `L0173`
- **Die Dicke der Gliedmaßen wird pro Figur am Original gemessen (Breite des hellen Kerns an 2–3 Höhen), nie vom Rig-Standard übernommen.**
  Prüfen: Row-Scan der Gliedmaßenbreite Original vs. Nachbau. — `L0204, L0156`

## Proportionen und Form
- **Die Proportionen werden pro Einstellung am Original GEMESSEN (Gitter): Kopf-Oberkante, Schulter, Unterkante Oberteil, Fußlinie, Arm Schulter → Hand, Breite. Nie aus einer anderen Einstellung übernehmen.**
  Prüfen: Gitter-Frame: alle 6 Maße ±5 % zum Original. — `L0169`
- **Köpfe sitzen auf dem Körper (Kragen hinter dem Kinn) und schweben nie. Füße zeigen in Blickrichtung.**
  Prüfen: Hals- und Fuß-Crop über eine Bildfolge. — `L0183`
- **Haare sind keine Mütze: kein Schirm, keine symmetrische Kuppel, die Ränder treffen die Kopfkontur. Mützen werden am Original abgepaust, und ein Schirm verdeckt keine Lider oder Brauen. Details werden aus 2–3 Grundformen konstruiert wie vom Original-Zeichner, nicht als Pixelkontur nachgefahren.**
  Prüfen: Kopf-Crop: Frisur-Kontur gegen Original. — `L0182`
- **Veränderungen an Figuren (Haare schneiden, Kleidung reißen) werden als Abwandlung gezeigt, nie als fehlendes Körperteil: geschnittene Haare = kürzere Haarschicht, der Kopfumriss bleibt glatt.**
  Prüfen: In der Großaufnahme ist der Kopfumriss glatt und die Haarschicht sichtbar. — `L0160`

## Gesicht und Blick
- **Gesichter leben: jede Figur hat zwei Augen und Brauen (auch Statisten, sofern das Original welche zeigt), ein Blickziel, Blinzeln und Mimikwechsel im Timing des Originals.**
  Prüfen: Mimik-Timeline des Originals als Liste notieren und gegen die Nachbau-Crops abhaken. — `L0181`
- **Reaktions-Beats werden Frame für Frame abgelesen (Blick + Mund alle 5 f), bevor die Mimik gebaut wird: nach einer Enthüllung kommt oft ein ZWEITER Blick. Gesten mit beiden Armen werden im Peak-Frame mit Hand- und Ellbogenposition nachgebaut.**
  Prüfen: Crop-Strip Original alle 5 f vs. Nachbau für jede Reaktion. — `L0159`
- **Hält eine Figur ein Requisit, folgen die Pupillen ihm (Blick pro Frame aus der Objektposition berechnen), und der Kopf neigt sich leicht dazu. Geradeaus nur bei Schreck oder Ansprache.**
  Prüfen: Im Standbild zeigen die Pupillen auf das Objekt. — `L0153`
- **Vor der ersten Vorschau Gesichter und Requisiten in Originalauflösung neben den Nachbau croppen: Augengröße, Lidkante, Pupillenglanz, Brauendicke, Mundform, Halsbreite, Schattierung, Kleinteile.**
  Prüfen: Ein Detail-Vergleich je Gesichtstyp und Requisit liegt vor der Vorschau. — `L0152`

## Licht und Ränder
- **Das Licht wird pro Szene neu gemessen und auf JEDE Figur angewendet: eine Körperseite beleuchtet (helle Kante + weicher Schimmer), die Gegenseite dunkel. Bei Seitenlicht kommt ein heller Strich neben jedes Bein auf der Lichtseite. Nie rundum gleich hell.**
  Prüfen: Crop je Figur neben dem Original: Lichtseite, Kantenfarbe und -breite gemessen. — `L0177`
- **Keine weiße Umrandung (Sticker-Rand/Halo) um Figuren oder Requisiten, die das Original nicht hat. Arme und Beine nie umranden. Gegenlicht im Original ist ein weicher Lichtschacht HINTER der Figur, kein Umriss. Ist unklar, ob ein Rand echt ist, wird gefragt.**
  Prüfen: Kanten-Crop: Rand in px und RGB gegen das Original. — `L0178, L0205`
- **Overlays (Glow, Körnung, Dunst) nie weiß oder additiv über dunkle Figuren legen. Die Körperfarbe wird nach dem Render am Pixel gemessen (Ziel ±5 RGB), Körnung als neutrales Grau-Rauschen im Overlay-Modus.**
  Prüfen: Pixelprobe Kopf Nachbau vs. Original ≤ 5 RGB. — `L0154`
- **Lichtkegel beginnen exakt an der Lampenöffnung, zeigen entlang der Lampenachse und bewegen sich mit der Hand mit.**
  Prüfen: In jedem Frame ist die Kegelspitze = Linsenmitte. — `L0179`

## Raum, Tiefe, Physik
- **Physik stimmt auch außerhalb des Bildes: Kabel sind durchgehend verbunden, Dinge bewegen sich erst bei Berührung, Objekte stehen AUF Flächen statt dahinter, eine sitzende Figur sitzt sichtbar auf etwas, ein Requisit in der Hand liegt auf der Griffachse.**
  Prüfen: Jede Berührung im Crop prüfen: der Kontaktpunkt ist sichtbar, nichts schwebt. — `L0174`
- **Bei Überlappung entscheidet die Fußpunkt-y, was vorne steht. Verdeckte Statisten werden weggelassen statt halb hinter Figuren gesteckt.**
  Prüfen: Jede Überschneidung einmal mit der Fußpunkt-y durchdenken. — `L0175`
- **Steht eine Figur HINTER Möbeln, ist die Reihenfolge Figur → Möbel → nur die Hände per Clip-Maske obendrauf. Der Torso ragt nie über die Möbelkante.**
  Prüfen: Unter der Platte sind kein Oberteil und keine Beine sichtbar, die Hände liegen auf der Platte. — `L0166`
- **Feste Objekte (Theke, Möbel, Monitor) hängen an der Weltkamera ihres Raums, nie an der Kamera eines Requisits oder an einer Extra-Parallaxe. Parallaxe gibt es nur dort, wo das Original sie zeigt.**
  Prüfen: Objektkante über eine Bildfolge gegen den Boden verfolgen: kein Eigenleben. — `L0176`
- **Wandobjekte (Uhr, Bilder, Lampen) überlappen nie Tür- oder Tafelrahmen: ≥ 10 px Abstand zur Rahmenkante.**
  Prüfen: Bounding-Box Objekt vs. Rahmen im Still. — `L0158`
- **Böden und Oberflächen sind nie zu sauber: Textur, Schmutz, Kontaktschatten unter Objekten und Füßen.**
  Prüfen: Boden-Crop neben dem Original. — `L0184`
