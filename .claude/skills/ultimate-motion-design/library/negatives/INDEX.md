# Negativ-Beispiele – Index

62 Fälle · 62 mit messbarem Kriterium · 16 mit kopiertem Code-Stand (12 mit Vorher UND Nachher) · 60 teilbar.

Prüfen: `python3 -W ignore tools/check.py negatives/*/case.json`

## Die 5 häufigsten Fehlerursachen

1. **Die Naht ist nicht stetig** – Bewegungen als zwei Rampen, Ausgang/Eingang mit verschiedenen Kurven, toter Halt nach front-geladenen Kurven, harter Bildwechsel ohne Trägerobjekt. Erkennbar an `velocity_jump_at_seam`, `still_frames`, `progress_mismatch_at_seam`, `element_exit_frames`. (≈14 Fälle: smoothness, curve, transition, overshoot)
2. **Kein einzelner Blickpunkt** – Bild leer (Objekt <10 % Fläche) oder überladen (Raster, zwei Zonen, mehrere gleichzeitige Animationen). Erkennbar an `graphic_fill_ratio`, `subject_area_pct`, `focus_zones_per_beat`. (≈7 Fälle: fill-the-frame, layout, graphic-choice)
3. **Grafik aus der Vorlage statt aus dem Beat** – gleiche Listenkarte in jedem Video, Text doppelt zur Caption, Clipart, Endzustand statt Handlung. Erkennbar an `distinct_graphic_forms_per_video`, `graphic_caption_word_overlap`, `raster_clipart_count`. (≈9 Fälle: graphic-choice)
4. **Werte übernommen statt gemessen** – fps-Dauern, Zoom-Ursprung aus Vorgängerprojekt, Fonts ohne Laden, Referenzstil aus Code geraten. Erkennbar an `duration_ratio_vs_reference`, `eye_line_drift_px`, `rendered_text_width_vs_expected`. (≈6 Fälle: timing, zoom, typography, other)
5. **Ton nicht am Ergebnis geprüft** – SFX zu dicht/monoton, Musik bricht ab, VO-Abschnitte enden im Laut, Vorschau ohne Ton. Erkennbar an `sfx_per_second`, `music_output_duration - requested_s`, `vo_segment_last_10ms_level_db`. (6 Fälle: sound, music, voice)

## Fälle pro Kategorie

graphic-choice 9 · transition 7 · layout 5 · other 4 · typography 4 · zoom 4 · camera 3 · curve 3 · sound 3 · 3d 2 · gaze 2 · caption 2 · timing 2 · smoothness 2 · cut 2 · fill-the-frame 1 · pacing 1 · brand 1 · safe-zone 1 · overshoot 1 · music 1 · voice 1 · color 1

### graphic-choice

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [clipart-und-3d-emoji-wirken-billig](clipart-und-3d-emoji-wirken-billig/case.json) | graphic-choice | Kein Clipart in Reels: Grafik ist gezeichnet, geometrisch und knapp | ja |
| [grafik-wiederholt-die-caption](grafik-wiederholt-die-caption/case.json) | graphic-choice | Captions tragen die Worte, Grafik das Bild und die Menge | ja |
| [grafiken-sehen-in-jedem-video-gleich-aus](grafiken-sehen-in-jedem-video-gleich-aus/case.json) | graphic-choice | Die Grafikform folgt dem, was der Satz behauptet, nicht einer Vorlage | ja |
| [hochskalierter-screenshot-statt-vektor](hochskalierter-screenshot-statt-vektor/case.json) | graphic-choice | Alles, was gezoomt oder gemorpht wird, als Vektor nachbauen; Screenshots nur unverzoomt und als Beleg | ja · Code |
| [markierungskreis-mit-weissem-rand](markierungskreis-mit-weissem-rand/case.json) | graphic-choice | Markierungskreise einfarbig mit Schatten, ohne Kontrastkontur | ja |
| [pfeile-statisch-und-gleicher-winkel](pfeile-statisch-und-gleicher-winkel/case.json) | graphic-choice | Markierungen folgen dem Ziel, variieren im Winkel und bleiben kurz; Pfeil, Kreis und Aufleuchten mischen | ja |
| [raster-aus-vielen-kacheln](raster-aus-vielen-kacheln/case.json) | graphic-choice | Raster/Kachelteppiche sind kein Motiv | ja · Code |
| [schlussbild-widerspricht-aussage](schlussbild-widerspricht-aussage/case.json) | graphic-choice | Das Schlussbild darf der letzten Aussage nicht widersprechen; Schlussbilder über die ganze Länge prüfen, nicht an einem Frame | ja |
| [zahl-ohne-handlung-langweilig](zahl-ohne-handlung-langweilig/case.json) | graphic-choice | Werte und Zustände als Vorgang zeigen, den man mitverfolgen kann; Rückgriffe auf frühere Motive verbinden die Handlungen | ja · Code |

### transition

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [alle-elemente-gehen-gemeinsam-raus](alle-elemente-gehen-gemeinsam-raus/case.json) | transition | Elemente eines Bildes verlassen es gestaffelt mit unterschiedlicher Tiefe; ein gemeinsamer Fade aller Ebenen wirkt flach | ja |
| [blur-bei-swipe-matschig](blur-bei-swipe-matschig/case.json) | transition | Blur gehört zu Zoom-Übergängen; bei Swipes höchstens leichte Richtungsunschärfe proportional zur Geschwindigkeit | ja |
| [harter-bildwechsel-ohne-traeger](harter-bildwechsel-ohne-traeger/case.json) | transition | Grafik-zu-Grafik nie hart schneiden: ein Objekt trägt die Naht (Morph, Push-through-Z, Swipe, Durchbruch), und der Blickpunkt bleibt an derselben Stelle | ja · Code |
| [opener-zwischenhalt-statt-direkt](opener-zwischenhalt-statt-direkt/case.json) | transition | Große Layout-Morphs ohne Zwischenhalt und mit einer Feder, deren Dauer zum Weg passt; lange Wege brauchen langsamere Federn | ja |
| [pixel-mosaik-statt-wischschwenk](pixel-mosaik-statt-wischschwenk/case.json) | transition | Übergänge müssen als Bewegung gelesen werden (Smear, Whip, Durchflug), nicht als Bildstörung | ja |
| [uebergabe-haengt-nicht-an-der-kurve](uebergabe-haengt-nicht-an-der-kurve/case.json) | transition | Was als eine Bewegung gelesen werden soll, hängt an einer gemeinsamen Fortschrittsvariable, nicht an zwei Kurven mit gleichem Startframe | ja |
| [verdecktes-objekt-zoomt-unsichtbar](verdecktes-objekt-zoomt-unsichtbar/case.json) | transition | Bewegung zählt nur, solange das Objekt sichtbar ist: Skalierung und Einblendung müssen zusammenfallen | ja |

### layout

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [ausgang-zwingt-grafik-in-streifen](ausgang-zwingt-grafik-in-streifen/case.json) | layout | Übersicht und Detail nicht gleichzeitig: die Liste führt ein, das Detail bekommt die volle Breite | ja |
| [caption-position-zu-tief](caption-position-zu-tief/case.json) | layout | Augen des Sprechers knapp über der Mitte, Captions knapp darunter; Lesbares dort, wo der Blick ohnehin ist | ja |
| [feed-recording-als-band-crop](feed-recording-als-band-crop/case.json) | layout | Bewegte Handy-Aufnahmen immer vollständig im Originalformat; nur statische Formulare dürfen auf den relevanten Streifen beschnitten werden | ja |
| [zu-viel-gleichzeitig-im-bild](zu-viel-gleichzeitig-im-bild/case.json) | layout | Eine Idee pro Moment: nur ein Objekt animiert zur Zeit, die Kamera führt den Blick statt ihn wandern zu lassen | ja · Code |
| [zwei-blickzonen-gleichzeitig](zwei-blickzonen-gleichzeitig/case.json) | layout | Pro Beat ein Blickpunkt | ja · Code |

### other

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [feedback-nicht-in-naechsten-teil-uebernommen](feedback-nicht-in-naechsten-teil-uebernommen/case.json) | other | Jedes Feedback ist eine Regel fürs ganze Video (und folgende Videos), nicht ein lokaler Fix | ja |
| [referenzstil-nicht-angesehen](referenzstil-nicht-angesehen/case.json) | other | Stil wird am Bild abgelesen, nicht aus Code oder Beschreibung geraten: erst Referenz-Kontaktbogen, dann Entwurf, dann Seitenvergleich | ja |
| [render-ohne-freigabe](render-ohne-freigabe/case.json) | other | Finale Renders nur auf ausdrückliche Freigabe; iterieren in der Live-Vorschau | ja |
| [text-hook-generisch-statt-vo](text-hook-generisch-statt-vo/case.json) | other | Der Text-Hook greift den gesprochenen Wortlaut auf; Bild-Hook und Ton-Hook sind eine Einheit | ja |

### typography

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [hook-figur-immer-gleich](hook-figur-immer-gleich/case.json) | typography | Der Hook muss sich von den vorigen unterscheiden; Akzentschriften nur dort, wo sie eine Bedeutung tragen | ja |
| [markenschrift-faellt-still-zurueck](markenschrift-faellt-still-zurueck/case.json) | typography | Jede Markenschrift explizit laden und am gerenderten Bild verifizieren; nie auf den Namen in fontFamily vertrauen | ja |
| [roter-marker-schief](roter-marker-schief/case.json) | typography | Markierungen sind immer gerade; Bewegung darf hineinwischen, der Endzustand ist nie schief | ja |
| [textschatten-ohne-grund](textschatten-ohne-grund/case.json) | typography | Text-Schatten nur, wenn der Hintergrund ihn für die Lesbarkeit braucht oder eine reale Fläche da ist; sonst weglassen | ja |

### zoom

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [zoom-anker-nicht-auf-augenlinie](zoom-anker-nicht-auf-augenlinie/case.json) | zoom | Der Zoom-Ursprung ist eine Ortsangabe (Augenlinie der konkreten Kadrierung), kein Stilparameter; nie aus einem anderen Projekt übernehmen | ja |
| [zoom-auf-falschen-moment](zoom-auf-falschen-moment/case.json) | zoom | Betonungs-Zooms sitzen auf dem gesprochenen Schlüsselwort, nicht auf dem schönsten Bildmoment | ja |
| [zoom-out-mit-ease-parkt](zoom-out-mit-ease-parkt/case.json) | zoom | Push schnell (Betonung), Pull langsam und linear über das ganze Segment (Entlastung); nach jedem Punch weiterkriechen | ja |
| [zoom-punch-regeln-verletzt](zoom-punch-regeln-verletzt/case.json) | zoom | Zoom als Schnitt: oft reinspringen, nie rausfahren; jeder Sprung auf einem Wortanfang, Haltedauer >=0,30 s, Rücksprung exakt auf einer Naht oder deutlich daneben | ja |

### camera

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [3d-kamera-dreht-auf-mehreren-achsen](3d-kamera-dreht-auf-mehreren-achsen/case.json) | camera | Eine Kamerafahrt mit einer Absicht bewegt eine Achse; Mehrachsen-Drehungen nur, wenn sie gewollt sind | ja |
| [kamera-faehrt-mit-ease-in-an](kamera-faehrt-mit-ease-in-an/case.json) | camera | Kamerabewegungen beginnen sofort (ease-out oder überdämpfte Feder), nie mit ausgeprägtem ease-in | ja |
| [kamera-zu-nah-alles-zu-gross](kamera-zu-nah-alles-zu-gross/case.json) | camera | Nah ist nicht automatisch 'gefüllt': das Hauptobjekt soll groß sein, aber sein Rahmen/Kontext bleibt sichtbar | ja · Code |

### curve

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [bewegung-startet-mit-vollgas](bewegung-startet-mit-vollgas/case.json) | curve | Eingangskurven dürfen früh ihre Spitze erreichen, aber nicht im ersten Frame: Geschwindigkeit muss über mindestens zwei Frames aufbauen | ja · Code |
| [cursor-fahrt-schnurgerade](cursor-fahrt-schnurgerade/case.json) | curve | Cursor fährt immer auf einem leichten Bogen und bremst auf das Ziel ab | ja · Code |
| [linear-statt-feder](linear-statt-feder/case.json) | curve | UI- und Grafikbewegungen nie linear | ja |

### sound

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [sfx-monoton-falsche-klassen](sfx-monoton-falsche-klassen/case.json) | sound | Ton folgt der Bewegungsart (Whoosh für Fahrt, Klick für UI, Thud für Landung), mit Varianten statt Wiederholung derselben Datei | ja |
| [sfx-zu-dicht-slop](sfx-zu-dicht-slop/case.json) | sound | Nicht jede Bewegung braucht einen Ton | ja · Code |
| [vorschau-ohne-sound-design](vorschau-ohne-sound-design/case.json) | sound | Jede Bewegungsvorschau hat Ton: mindestens eine einfache SFX-Schicht auf den Bild-Cues | ja |

### 3d

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [2d-text-in-3d-welt](2d-text-in-3d-welt/case.json) | 3d | In einer durchgehenden 3D-Welt steht der Text als Geometrie im Raum; 2D-Typo nur bei bewusster 2D/3D-Kombination mit klar getrennter Ebene | ja |
| [3d-ungefragt-oder-trotz-freiheit-weggelassen](3d-ungefragt-oder-trotz-freiheit-weggelassen/case.json) | 3d | Ablehnungen gelten für die Stelle, nicht für das Werkzeug | ja · Code |

### gaze

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [abgelesener-take-im-schnitt](abgelesener-take-im-schnitt/case.json) | gaze | Blickrichtung ist ein eigener Prüfschritt vor dem Schnitt; abgelesene Takes raus | ja |
| [beat-zerschnitten-wegen-kurzem-blick](beat-zerschnitten-wegen-kurzem-blick/case.json) | gaze | Die Grenze ist die ART des Wegschauens (Ablesen vs | ja |

### caption

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [caption-chunk-zerreisst-satzteil](caption-chunk-zerreisst-satzteil/case.json) | caption | Caption-Chunks brechen an jeder Satzzeichen-Grenze; bei 'abgeschnitten'-Meldungen zuerst die Chunk-Liste lesen | ja |
| [hook-captions-schief-viel-zwei-systeme](hook-captions-schief-viel-zwei-systeme/case.json) | caption | Ein Caption-System für das ganze Video inkl | ja |

### timing

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [fps-dauern-falsch-umgerechnet](fps-dauern-falsch-umgerechnet/case.json) | timing | Gemessene Referenz-Timings immer in Sekunden speichern und beim Übertragen auf die Ziel-fps umrechnen; nie Frame-Zahlen zwischen Kompositionen mit verschiedener Bildrate kopieren | ja · Code |
| [vo-pausen-zu-lang-bild-in-der-pause](vo-pausen-zu-lang-bild-in-der-pause/case.json) | timing | Bild hängt am gesprochenen Wort | ja |

### smoothness

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [geschwindigkeitssprung-an-rampen-naht](geschwindigkeitssprung-an-rampen-naht/case.json) | smoothness | Eine sichtbar zusammenhängende Bewegung ist eine Kurve | ja |
| [stillstand-und-luecken-an-der-naht](stillstand-und-luecken-an-der-naht/case.json) | smoothness | Kein toter Halt: Jede Bewegung endet genau dort, wo die nächste anfängt, oder überlappt sie | ja · Code |

### cut

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [grafik-ungefragt-bei-schnittauftrag](grafik-ungefragt-bei-schnittauftrag/case.json) | cut | Schnitt und Grafik sind getrennte Aufträge; bei 'Rawcut' keine Grafikebenen und keine Rückfragen dazu | ja |
| [natuerliche-pausen-rausgeschnitten](natuerliche-pausen-rausgeschnitten/case.json) | cut | Nur Versprecher und lange Dead-Air-Blöcke schneiden; Pausen vor Pointen und zwischen Gedanken bleiben | ja |

### fill-the-frame

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [bild-nicht-gefuellt](bild-nicht-gefuellt/case.json) | fill-the-frame | Jedes Bild ist gefüllt: Hauptobjekt 30-50 % der Fläche, Hintergrund mit Raum/Farbe/Textur | ja |

### pacing

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [clean-heisst-nicht-schneller](clean-heisst-nicht-schneller/case.json) | pacing | Bei 'zu langsam' zuerst die Pausen kürzen, nie die Bewegungen | ja |

### brand

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [gespiegelte-fassung-gleicher-look](gespiegelte-fassung-gleicher-look/case.json) | brand | Eine Re-Upload-Fassung bekommt eigene Oberfläche (Bett, Caption-Stil, Hook) bei identischem Schnitt; am Ergebnis nachmessen | ja |

### safe-zone

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [grafik-in-plattform-deadzone](grafik-in-plattform-deadzone/case.json) | safe-zone | Lesbare Elemente in 9:16 bleiben in top>=270, bottom<=1530, right<=930; Video darf darunter laufen | ja |

### overshoot

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [landung-ohne-nachfedern](landung-ohne-nachfedern/case.json) | overshoot | Objekte federn nach Morph/Landung einmal 3-8 % über und setzen sich; die Kamera und Formparameter (Radius, Farbe) schwingen nie über | ja · Code |

### music

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [musik-bricht-am-ende-ab](musik-bricht-am-ende-ab/case.json) | music | Musikbett am Ergebnis prüfen: Länge exakt, keine Stillen, Ausblende vorhanden | ja · Code |

### voice

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [vo-abschnitt-endet-mitten-im-laut](vo-abschnitt-endet-mitten-im-laut/case.json) | voice | Jeder VO-Abschnitt endet in Stille oder mit kurzer Ausblende; generierte Takes vor dem Zusammensetzen auf harte Enden scannen | ja · Code |

### color

| id | Kategorie | Regel | messbar? |
|---|---|---|---|
| [weissblitz-zu-hart](weissblitz-zu-hart/case.json) | color | Akzent-Blitze zurückhaltend (Spitze unter ~0,5 Deckkraft, wenige Frames); voller Weißblitz nur an Satzenden | ja |
