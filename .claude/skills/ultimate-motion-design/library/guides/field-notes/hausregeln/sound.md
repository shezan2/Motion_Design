# Hausregeln — Sound Design, Musik, VO

Was gut klingt und was billig klingt. Gemessene Mix-Pegel (LUFS-Abstände, Bett unter Stimme) stehen in `../sound.md`; hier steht der Geschmack.
Format: Regel → `Prüfen:` am Render → Herkunft (Lesson-IDs).

## Grundsatz
- **Keine Vorschau ohne Sound Design: SFX werden ab der ersten Vorschau mitgebaut, nicht erst am Ende. Jede Kamerafahrt, jeder Text-Auftritt und jeder Übergang bekommt einen Cue. Pegel relativ zur Stimme, Limiter −1 dBTP.**
  Prüfen: Die Vorschau hat eine SFX-Spur, und `cues.txt` listet jedes Bild-Ereignis. — `L0029, L0213`
- **Keine selbst synthetisierten SFX (Pop auf jedem Wort, Synth-Ticks, Power-On, Impacts aus einem Generator), das wirkt billig. Wenige echte, zum Look passende Sounds aus einer Library oder per KI generiert, vorher als Auswahl vorspielen. Im Zweifel nur VO + Musik.**
  Prüfen: Kein synthetisiertes `.wav` im Mix ohne Freigabe. — `L0052` (ersetzt die „prozedurale SFX-Schicht“ aus `L0029`)
- **Physische Ereignisse (Wand bricht, Glas splittert, Aufprall) brauchen realistische Foley-Sounds, keine gestapelten UI-/Designer-Layer. Fehlt so ein Sound, wird er nach Kosten-OK generiert (3 Varianten à 2 s). Objektbewegungen (Fliegen/Drehen) bekommen Woosh/Swoosh, keinen Gimmick-Sound.**
  Prüfen: Jeder Bruch- oder Aufprall-Cue ist eine echte Aufnahme oder Generierung; Bewegungen nur `whoosh*`. — `L0103`
- **„Subtil“ heißt: Pegel relativ zum Bett AN DER STELLE (−7 bis −14 dB), nicht zum Gesamt-RMS (sonst landet man bei −20 dB = unhörbar). Spitzen fängt ein Limiter, nicht Herunterskalieren. Vor der Endfassung prüfen, ob die SFX drin sind.**
  Prüfen: SFX-Stamm vs. Bett pro Cue zwischen −6 und −15 dB; die Mix-LUFS sind nicht leiser als ohne SFX. — `L0208`

## Übergänge und Bewegung
- **Jeder Übergang zwischen Bildschirmen oder Szenen (Zoom-in, Zoom-out, Swipe) bekommt einen GROSSEN Whoosh (Peak ~−13 bis −14 dB) plus körnige Luftschicht. Der Peak liegt auf dem schnellsten Moment der Fahrt. Zoom-outs nie ohne Sound: langer Whoosh + Luft + leiser Schlag beim Stehen.**
  Prüfen: Jede Kamera-Transition im Cue-Sheet hat einen Whoosh ≥ −15 dB am Geschwindigkeitsmaximum. — `L0059, L0100`
- **Fallende Objekte bekommen genau EINEN Aufprall-Sound, gesetzt, wenn das Objekt landet oder aus dem Bild fällt (aus der Fallkurve berechnet). Davor ein Fall-Whoosh.**
  Prüfen: Der Aufprall-Cue liegt auf Landung/Bildrand ±1 Frame, und es gibt nur einen. — `L0101`
- **Keine Riser und keine Sounds mit Aufbau > 0,25 s (Reverse-Swoosh, Suckback, Glitch-Crescendo, steigender UI-Ton). Hohe Töne > 4 kHz nach Übergängen höchstens 0,15 s.**
  Prüfen: Peak − Slice-Start ≤ 0,25 s; Spektral-Zentroid nicht steigend. — `L0055`
- **Dunkler Impact höchstens ~3× pro Minute, nur auf den größten Beats. Sonst variieren.**
  Prüfen: Zählung der dunklen Impacts im Cue-Sheet ≤ 3/min. — `L0061`

## Text, Zähler, Wiederholungen
- **Wort-Einblendung = EIN Tick-Transient. Gleicher Tick pro Textblock, beim nächsten Block wechseln. Pro Absatz denken, nicht pro Wort, sonst klingt es nach Dauerticken.**
  Prüfen: Transienten im platzierten Slice zählen (= 1); die Tick-Datei ist innerhalb eines Blocks gleich. — `L0054`
- **Zähler: ein Tick pro Zahlwechsel aus der Easing-Kurve, ≥ 45 ms Abstand, Pitch und Pegel steigend, der letzte Tick exakt auf der Endzahl.**
  Prüfen: Der letzte Tick-Zeitpunkt = Ende der Zahl-Animation. — `L0058`
- **Wiederholte Objekte (Zettel, Karten, Kommentare): nur jedes 2. vertonen, ≥ 3 Dateien, Pitch 0,85–1,3, Pan wechselnd.**
  Prüfen: Keine Datei 3× in Folge, Pitch-Spanne ≥ 0,3. — `L0057`

## Betten und Atmosphäre
- **Kein Musikbett unter VO + dichten SFX, außer es wird verlangt.**
  Prüfen: Der Mix hat keine Bett-Spur, wenn keine bestellt wurde. — `L0056`
- **Unter jeder Szene liegt leise Atmosphäre (Raumton ~−34 dB + Drone ~−32 dB), die szenenübergreifend weiterläuft. Eher zu leise als zu laut.**
  Prüfen: Das Atmo-Bed ist hörbar, aber unter allen Ticks; Peak ≤ −32 dB. — `L0102`
- **UI-/Apple-Look klingt anders: kein Drone, keine tiefen Schläge, keine Kino-Whooshes. Jeder Morph und jede Transition bekommt einen Swoosh/Swipe auf dem schnellsten Moment (Morph ~−16 dB + Luft −21, Transition ~−14 + −18, Liste/Sheet ~−18, Zoom-out ~−22). Getippter Text = leise Tastatur-Ticks (~−31 dB) pro Buchstabe, sonst keine kleinen Glas- oder Tick-Töne.**
  Prüfen: Jede Naht und jeder Morph hat einen Swoosh im Peak; keine Drone- oder Impact-Cues in UI-Szenen. — `L0106` (geht im UI-Look vor `L0102`)

## Abstimmen
- **Wird eine SFX-Stelle abgelehnt: 3–4 Varianten als EIN Vergleichsclip, der sich nur an dieser Stelle unterscheidet. Vorher alle Cues ±0,5 s auflisten und gemeinsame Cues mitvariieren. Nach 2 Runden fragen, was der Sound ausdrücken soll.**
  Prüfen: Der Variantenclip enthält keine gemeinsamen Cues im Fenster. — `L0060`

## VO und Referenz-Musik
- **TTS-VO nie in Wort- oder Satzstücke zerschneiden. Pausen und Tempo werden im Text gesteuert (`<break time="0.8s" />`, Satzzeichen, Speed), und der Take liegt am Stück als EIN Clip.**
  Prüfen: Die VO-Spur ist genau ein durchgehender Take (kein `atrim`/`adelay` pro Wort). — `L0142`
- **Bei jeder Referenz zuerst die Tonspur transkribieren, bevor man „keine Stimme“ sagt. Auch Bildtext kann VO sein.**
  Prüfen: `transcript.txt` liegt vor der Stilbeschreibung. — `L0140`
- **„Wie Referenz X“ mit Musik: per Kreuzkorrelation prüfen, ob es derselbe Song ist und ab welcher Stelle (Tiefband 40–250 Hz, r > 0,5). Die Musikbearbeitung bandweise messen (Filter-Intro, Löcher, Bass-Boost). Die VO kommt auf die AKUSTISCH gemessenen Wortanfänge, nicht auf Whisper-Zeiten (die verschmieren an Pausen bis zu 1 s).**
  Prüfen: Eigene VO-Onsets je Stück liegen innerhalb ±0,1 s der Referenz. — `L0141`
- **Musik einer Referenz ohne deren SFX nachbauen: den Stem am Original ausrichten, Pegel pro Band und 0,1 s messen und als Zeit-Frequenz-Gain-Maske anwenden. Kurze Ausreißer in einzelnen Bändern (Sub-Booms, Whooshes) sind SFX und bleiben draußen. Gibt es die Musik mit UND ohne SFX, liefert die Differenz die exakten SFX-Zeitpunkte.**
  Prüfen: Außerhalb der SFX-Stellen < 3 dB Abweichung pro Band. — `L0145, L0208`
