# Lessons: Director Showcase

Quellen: `edit/.director/state.json` + `log.jsonl` (F01–F20, L0048–L0061), Code-Kommentare „Nutzer 07.11./08.11./09.11." in `html/*.js`, `edit_v2/README.md` und `build_cues_v2.py` („Nutzer 14.11./15.11."), Memory `project_director_showcase`, `feedback_sfx_jedes_wort_jede_bewegung`, `feedback_kamerafahrt_swoop_ref-seamless`.
**A** = allgemein (gilt für jedes Video), **P** = nur dieses Projekt (Gestaltungsentscheidung).
Zu den messbaren Fällen gibt es Negative unter `negatives/director-showcase-*`.

## Bild und Bewegung

| # | Regel | Worte des Nutzers | So prüfst du | |
|---|---|---|---|---|
| 1 | Design-Auswahl nie als abstrakte Tafel. Pro Look 2–3 echte gerenderte Szenen dieses Videos zeigen, jede mit 1–2 Sätzen dazu. (L0048) | „die html datei sagt mir nichts … mies schlechten übergänge … grotten schlecht" (F01) | Ist jede gezeigte Kachel ein Render aus dem Projekt und kein Platzhalter? | A |
| 2 | Eine Kamerafahrt ist EINE Kurve, das Kriechen läuft ab Frame 0 mit. Nie Fahrt, Zoom und Kriechen nacheinander. Über einem Foto bleibt der Zoom während der Fahrt konstant. (L0049) | „der zoom nach unten ist auch nicht clean" (F04) | Geschwindigkeitsprofil pro Frame (`check.py -v`) ohne Knick | A |
| 3 | Ein Zoom-through endet MIT Tempo. Die nächste Szene übernimmt die Geschwindigkeit und bremst erst danach. (L0051) | „der zoom bleibt einfach stehen … soll weiter gehen" (F06) | Geschwindigkeit an der Naht > 0, keine Standbilder | A |
| 4 | Wörter um ein Objekt stehen schräg (3–8°, jedes Wort anders) und liegen teilweise ÜBER dem Objekt. (L0050) | „nicht zum rechten winkel … teilweise über dem monitor" (F08) | Winkel ≠ 0, Überlappung mit dem Objekt > 0 px | A |
| 5 | Landungen federn nach: Objekte und Text 3–8 %, die Kamera höchstens 2–3 % und erst nach dem Auslaufen. | „kein nachfedern … diese starre bewegung" (F12) | Overshoot pro Landung messen | A |
| 6 | Kamera: langsam anfangen, schnell werden, langsam auslaufen. Keine Feder-Sprungantwort als Kamerakurve. Schnelle Fahrten bekommen echten Motion Blur (Unterframes in Float mitteln, 120/240 fps + tmix). (L0053) | „benutzt du motion blur ? … langsam anfangen dann schnell werden und dann wieder langsam ?" (F16) | Frames bis zur Spitzengeschwindigkeit ≥ 2–3; Einzelframe einer schnellen Fahrt zeigt Blur und keine gestapelten Kopien | A |
| 7 | Der Höhepunkt eines Zoom-throughs dauert ~0,4 s, so schnell, dass man den Übergang kaum merkt. | „der höhe punkt muss viel schneller passieren" (F15); 08.11.: „so schnell, dass man den Übergang kaum merkt" | Dauer Ease-in-Rampe ≤ 0,45 s | A |
| 8 | Wenn das Ziel im Bild auftaucht, beginnt schon der Push hinein. Zwischen Fahrt und Zoom gibt es kein Plateau. | „die bewegung runter … zu langsam … direkt wenn man den bildschirm sieht schon anfangen langsam … rein zu zoomen" (F13) | keine Frames mit Geschwindigkeit ~0 zwischen Fahrt und Zoom | A |
| 9 | „Mittig" heißt im Render gemessen mittig, mit der optischen Mitte über die Cap-Höhe. | „das What If soll mittiger stehen" (F17) | y der Textmitte = 540 ± 2 px (gemessen 542) | A |
| 10 | Text kommt Wort für Wort auf die VO, und die Kamera steht bei Text nie still (Drift/Follow). | „Not as an Editor steht sofort ganz da … die Kamera soll mitgehen" (F18) | jede Wort-Einblendung liegt auf einem VO-Beat; Kamera-Geschwindigkeit > 0 | A |
| 11 | Vor einem Zoom-through gibt es kein Standbild: das Kriechen beschleunigt direkt in den Zoom. | Kommentar „Nutzer 08.11. (5): no still frame before the megaphone" | Standbild-Frames vor der Naht = 0 | A |
| 12 | Die Kamera fährt mit getipptem Text mit und hält am letzten Zeichen nicht an. Der Swipe setzt auf dieses Tempo drauf. | „Nutzer 08.11. (6): the camera travels WITH the typed text" | kein Geschwindigkeitseinbruch zwischen Tippen und Swipe | A |
| 13 | Die Übergabe 3D → 2D muss unsichtbar sein: senkrecht vor dem Screen, Rotation ausgeschwungen, gleiche Log-Zoom-Geschwindigkeit. | „Nutzer 08.11. (4): the hand-over from the 3D dive must be invisible" | Frames um die Übergabe nebeneinander legen: kein Sprung in Position, Winkel oder Tempo | A |
| 14 | Ein Dive ist EINE Kamerabewegung: Rampe und Bremse stecken in einer Formel. | „Nutzer 09.11.: the dive is ONE camera move" | eine Kurve, kein Knick im Profil | A |
| 15 | Text gehört in die Welt (Titelzeile, Chat, Seite) und nicht als Overlay daneben. Die Kamera erzählt einen Weg: Reveal → Sturz → flach landen → Follow. | Lob der ref-seamless1-Kamerafahrt 14–17 s: „sowas will ich bei meinem Video auch öfter" (09.11.); statische Kamera mit Text daneben gefiel nicht | Kamera bewegt sich im Beat; der Text ist Teil der Szene | A |
| 16 | Das Bild füllen: nah am Composer tippen, dann langsam aufziehen. | „Nutzer: fill the frame" (scene8.js) | Hauptobjekt ≥ ~30–40 % der Bildbreite | A |
| 17 | Ein Morph heißt: EIN Objekt wird zum nächsten (Klappe → Cartridge an der Kante, Editor → Eingabefeld → Klappe). Kein Aus- und Einblenden. | „Nutzer 08.11. (7): on 'So' the slate turns … edge-on it becomes the 3D cartridge" | ein Objekt durchgehend sichtbar, gleicher Ort und gleiche Größe | A |
| 18 | Beim Einrasten federt das Gerät (Squash von unten 8 %, Volumen bleibt erhalten). | „Nutzer 08.11. (8): the Gameboy SPRINGS when the cartridge clicks in" | Squash-Amplitude 8 %, abgeklungen nach ~0,5 s | A |
| 19 | Showcase-Videos nie generisch neu bauen. Abgenommene Bausteine nehmen und den Render neben die Referenz legen. | Testvideo v02 (05.11.): „komplett scheiße … nichts angewandt" (Memory) | Kontaktbogen Render vs. Referenz | A |
| 20 | Kein Pixel-Block-Wipe. | „Pixel-Block-Wipe: Nein" (F02) | – | P |
| 21 | Hook: Kamera fährt von oben runter, „What If…" steht mittig im Himmel. Danach steht „Claude" links am Monitor, „could" rechts, „make" links unten, „this" rechts unten. Auf dem Screen läuft schon die nächste Szene, dann Zoom in den Screen. | F03, F05, F09 | – | P |
| 22 | Am Anfang mehr Himmel. Anton in Großbuchstaben passt nicht; Schrift B = Helvetica Now Display Bold, gemischte Schreibung. | „der zoom ist zu nah … mehr der himmel … dieses bold in groß geschreiben passt nicht" (F04), F07 | – | P |
| 23 | Länger auf „What If…" stehen bleiben, die Kamera fährt erst kurz vor dem nächsten Satz los. Die VO-Pause nach „What If" wird um 0,6 s verlängert. | F09, F10 | – | P (Prinzip „Halt auf dem Titel, dann fahren" ist A) |
| 24 | „What If" kommt sauberer rein (Bibliotheks-Einblendung word-rise-stagger-deblur), von unten, die 3 Punkte nacheinander, der Schatten subtiler. | F11 | – | P |
| 25 | Die Gameboy-Szene zeigt statt eines Spiels die Skill-Datei. Sie wird eingesteckt, dann Zoom durchs Display. | F06 | – | P |
| 26 | Den Director-Clip neu machen (Voxel-Regisseur mit Megafon, Higgsfield). „Not as an editor" steht links und die Kamera filmt drauf, „as a director" rechts, beim Brüllen Transition durchs Megafon. | F19, F20 | – | P |
| 27 | Kein Teal-„00"-Glitch-Frame: das rote NO knallt direkt rein. | „Nutzer 08.11. (6)" (vox3d.js) | – | P |

## Ton

| # | Regel | Worte des Nutzers | So prüfst du | |
|---|---|---|---|---|
| 28 | Keine selbst synthetisierten SFX. Wenige echte Sounds, die zum Look passen, und vorher als Auswahl vorspielen. (L0052) | „was mir gar nicht gefällt sind die sfx passt finde ich null" (F14) | Quelle jedes Cues ist eine Library- oder ElevenLabs-Datei | A |
| 29 | Dicht vertonen: jedes Wort, jede Bewegung, jede Landung. Nicht überall derselbe Pop. | „jedes Wort jede Bewegung alles braucht einen Soundeffekt und du bist irgendwie nur auf diesen Pops hängen geblieben" (v39, 09.11.) | Transienten/s ≈ Referenz (a 3D-world creator ~1,65/s; v39 hatte ~1,1/s) | A |
| 30 | Eine Wort-Einblendung ist EIN Tick-Transient. Gleicher Tick pro Textblock, beim nächsten Block wechseln. (L0054) | Rassel-Burst auf ganzen Wörtern: „wie ein Dinosaurier" | Transienten in der Datei zählen (Burst = ~15 in 300 ms) | A |
| 31 | Keine Riser und kein Aufbau > 0,25 s. Hohe Töne > 4 kHz nach Übergängen max 0,15 s. (L0055) | Reverse-Riser „passte nicht" (Memory) | Anlauf vor dem Peak messen; Peak-Anker mit cut < Peak = versteckter Riser | A |
| 32 | Kein Musikbett unter VO und dichten SFX, außer es wird verlangt. (L0056) | (Abnahme v64 ohne Bett) | – | A |
| 33 | Wiederholte Objekte: nur jedes 2. vertonen, ≥ 3 Dateien, Pitch 0,85–1,3, Pan wechselnd. (L0057) In v2 hat Nutzer für die Zettel EINEN Papier-Sound mit Pitch/Pan-Variation gewählt (N2). | 15.11.: „Pinnwand = alles Zettel → EIN Papier-Sound" | Pitch/Pan-Liste im Cue | A (v2-Wahl P) |
| 34 | Zähler: ein Tick pro Zahlwechsel aus der Easing-Kurve, ≥ 45 ms Abstand, Pitch und Pegel steigend, letzter Tick exakt auf der Endzahl. (L0058) | – | Tick-Zeiten = Zahlwechsel-Zeiten | A |
| 35 | Zoom-outs nie ohne Sound: langer Whoosh + körnige Luft + leiser Schlag beim Stehen. (L0059) | – | jeder Zoom-out hat ≥ 1 Cue | A |
| 36 | Wird eine SFX-Stelle abgelehnt: 3–4 Varianten als EIN Vergleichsclip. Nach 2 Runden fragen, was der Sound ausdrücken soll. Vorher alle Cues ± 0,5 s auflisten und gemeinsame Cues mitvariieren. (L0060) | (Arbeitsweise v39 → v64 und v65 → v83) | – | A |
| 37 | Dunkler Impact max ~3× pro Minute, nur auf den größten Beats. (L0061) | – | `impact_dark`-Zählung pro Minute | A |
| 38 | Bei großen Kamerafahrten tief und dumpf vertonen (Tiefpass 1,5–2,5 kHz), nicht mit hellen UI-Whooshes. | „alle I1-I5 zu hell"; „v64-Zoom war besser, aber dumpfer"; „D15 gewählt, aber lauter (starker Szenenwechsel, nicht subtil)" | Spektrum/Zentroid; Pegel −10 … −13 dB | A |
| 39 | Nie zweimal derselbe Sound hintereinander. | v74: „nie zweimal derselbe Sound hintereinander" | aufeinanderfolgende Cues gleicher Art = andere Datei | A |
| 40 | JEDE Kamerabewegung bekommt einen Whoosh, auch im Intro und in Text-Fenstern. | Nutzer R6 15.11. | `moves2.json` (Energie > 2,0, ≥ 6 f) gegen die Cues abgleichen | A |
| 41 | Ein Sound braucht ein sichtbares Ereignis und endet mit ihm (Keyboard nur solange getippt wird; kein Papier-Sound im Zoom-out ohne Zettel). | „zu lang"; „10.67/10.87 ist der Zoom-out, da kommen keine Zettel mehr" | Cue-Fenster ⊂ Ereignis-Fenster | A |
| 42 | Ausklänge nicht abschneiden, Lücken leise füllen (Klangteppich ~−26). | „Sounds klangen abgehackt" (15.11.) | fo ≥ 0,4 s auf Whooshes/Impacts | A |
| 43 | Abgenommene Text-Sounds bleiben beim Library-Wechsel stehen. Ein neues Pack nur für Bewegungen und Auftritte. | 14.11.: Text-Einblendungen „wie bei 'What if'"; R5 „klingen nur mit v64 'deepdry'/'impact_dark' richtig" | Text-Cues = v64-Namen | A |
| 44 | Nutzer hört ab v71 OHNE VO ab (`*_NUR_SFX_ohne_VO.mp4`). Zum Abnehmen der SFX immer eine Fassung ohne Stimme mitliefern. | edit_v2/README v71 | – | A |
| 45 | VO lauter (v2: +7,5 dB statt +5,3). | „Nutzer: lauter" | VO-Pegel vs. SFX | P |
| 46 | Megafon: leises „Cut!" (ElevenLabs), wenn das Megafon zur Kamera hochgeht (6,63 s). | 15.11. X4 | – | P |
| 47 | „Thinking…" bekommt einen Lade-Sound (UI Data Loading); die Waveform-Spur bekommt Low Wobbly Text. | 15.11. L1, W3 | – | P |
