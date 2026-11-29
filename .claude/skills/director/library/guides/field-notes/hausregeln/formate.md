# Hausregeln — nur für bestimmte Formate

Regeln, die nur für eine Video-Art gelten. Das Label in eckigen Klammern ist die Art (`kind`). Gemessenes Format-Wissen steht in `../formats.md`.
Format: Regel → `Prüfen:` → Herkunft (Lesson-IDs).

## [rawcut] Nur Schnitt
- **Rawcut heißt nur Schnitt: keine Grafik, keine Captions, kein Hook ohne Auftrag. Auch „im Stil von X schneiden“ meint oft nur die Schnitttechnik.**
  Prüfen: Der Export enthält keine Overlays. — `L0002`

## [talking_head] Personal-Brand-Reels
- **Raus kommt nur Material, in dem der Sprecher vom Bildschirm abliest. Kurzes Wegschauen ist ok, dafür werden nie Worte geopfert.**
  Prüfen: Kontaktbogen pro Beat auf Ablese-Blick (Gesicht ≥ 180 px im Prüfbild, siehe `../craft.md`). — `L0021`
- Pausen und Zoom-Punches: siehe `schnitt-pacing.md` (`L0019, L0020`).

## [varianten] Mehrere Fassungen desselben Videos
- **Eine gespiegelte Fassung bekommt eine andere Musik, einen anderen Caption-Stil und einen anderen Text-Hook: gleicher Schnitt, anderer Look.**
  Prüfen: Musik, Caption-Stil und Hook unterscheiden sich von der Hauptfassung. — `L0004`

## [storytelling] Found Footage + Erzähler, Pfeile und Kreise
- **Ab Frame 0 zeigt eine Markierung (Pfeil/Kreis + Ting) auf das, was der erste Satz benennt (Person oder Objekt), nicht auf ein Nebenobjekt.**
  Prüfen: Das Subjekt des Hook-Satzes ist das Ziel der Frame-0-Markierung. — `L0237, L0239`
- **Danach kommt etwa 1 Markierung pro 4–5 s (20 s = 4–5), auf das Wort, das das Ziel benennt, mit mindestens ~1 s Abstand. Die Größe wird aus der Zielbox gemessen (Pfeillänge = clamp(130 + 0,45·√(b·h), 150, 340) px), die Richtung kommt von der freien Seite, nie durchs Caption-Band. Ting auf jede Markierung, ein schwerer Boom nur auf Drama/Punch-Zoom.**
  Prüfen: Frame 0 hat eine Markierung, Anzahl ≥ Dauer/5, ein Kontrollbild pro Markierung. — `L0239`
- Pfeil-Bewegung, -Form und -Farbe: `motion.md` §6 (`L0236`), `design-farbe-layout.md` (Markierungen).
- Keine erfundenen Behauptungen aus fremden Referenzen: `workflow-qualitaet.md` (`L0240`).

## [faceless] Erklärfiguren / Was-wäre-wenn
- **Rückblenden (Erinnerung) bekommen eine starke Vignette (Ränder dunkel, Mitte frei) + unscharfe Ränder (Blur ~7 px per Radialmaske). Gegenwart und Folgeszenen bleiben ohne Zusatz-Vignette.**
  Prüfen: Randhelligkeit in 80-px-Feldern Original vs. Nachbau ±20. — `L0156`
- Figuren: `figuren-2d.md`.

## [bekenntnis] Geständnis- oder Mythos-Reels
- **Auf der letzten Zeile (dem Eingeständnis) nie ein Bild, das zeigt, dass es dem Sprecher gut geht (Lobby, Skyline, Uhr, Auto), sonst dreht Luxus unter dem Eingeständnis die Aussage um. Dunkel, nah, kein Kontext.**
  Prüfen: Den Schlussframe zuerst prüfen. — `L0039`

## [motion-showcase] Showreel / Motion-Design-Demo
- **Ein Showcase entsteht NIE aus KI-Standbildern mit Kamerafahrt + UI-Overlays, das ist kein Motion Design. Pflicht sind echte 3D-Szenen (Objekte bewegen sich selbst) + kinetische Typo auf den Schlüsselwörtern in jeder Szene. KI-Bilder höchstens als Textur oder Hintergrund in einer 3D-Szene.**
  Prüfen: Kontaktbogen 1 f/s: in jedem Bild bewegt sich ein gebautes Objekt oder animierte Schrift, mindestens 1 Text-Einblendung pro Satz, kein Bild ist nur ein Foto mit Zoom. — `L0070`
- **Im Showcase das Bild füllen: das Hauptobjekt füllt 30–50 %, der Text steht groß und farbig mitten im Bild, und jede Szene hat eigene Farbe und Welt.**
  Prüfen: Kein Bild > 50 % schwarz. — `L0071` (siehe auch `3d.md`)
- **Keine KI-generierten Personen in Showcases (auch nicht als Rückenfigur, Silhouette oder Hintergrund) und keine Bild-Prompts mit Menschen vorschlagen. Gezeigt wird Motion Design + 3D aus Code.**
  Prüfen: Jedes KI-Bild und jeden Prompt auf Menschen prüfen, bevor es ins Video geht. — `L0073`
