# Playbook: Director Showvideo 2 (Showcase „Alles in diesem Video ist Code“)

Ein Showcase-Video, das zeigt, dass Motion Design und 3D komplett aus Code (Claude) entstehen. Es gibt kein Studio, kein
Blender-Handwerk und kein After Effects. Jede Szene ist eine eigene Welt, und eine durchgehende Kamera verbindet alle Szenen:
Jeder Szenenwechsel ist eine Fahrt **in** etwas hinein (Bildschirm, Display, Monitor, Handy-Player) oder **durch** etwas hindurch (Zeile, Wand).

| | |
|---|---|
| Format | 16:9, 1920×1080, 30 fps, **49,4 s** |
| Stimme | fertige VO von Nutzer (ElevenLabs IVC, 49,1 s, −19,6 LUFS roh), Wortzeiten per ElevenLabs Scribe (`words.json`) |
| Engines | Blender 4.x/Eevee Next (Hook), three.js im HTML-Canvas (Szenen 2–4, Büro), Canvas 2D (LCD, Terminal, Rot, Player, CTA), Blender/Cycles (Game-Boy-Render aus code lab) |
| Render | `render.mjs` aus `director/templates/html-starter` mit 120 fps, dann `ffmpeg tmix=frames=4` auf 30 fps. Dazu Unterbild-Blur in der Seite (`code/render/subframe_blur.js`) |
| Ton | VO +5,3 dB, 337 SFX-Cues, leise Atmo, **kein Musikbett**. Final gemessen: **−14,2 LUFS, True Peak −1,4 dBFS, LRA 3,9 LU** |
| Abgenommen | `Projekte/Director Showvideo 2/final/Director_Showvideo_2_SFX_v02.mp4` (16.11.2026, 16:25). Szenen 1–12 hat Nutzer einzeln abgenommen, Bild und Ton. Szene 13 (CTA) hat keine eigene Abnahme. Beim Ansehen des ganzen Videos sagte Nutzer: „ich glaube wir tauschen doch noch szenen aus“ (F67, offen) |

## Konzept und Bogen

- **Träger (Carrier):** Die Kamera fährt ununterbrochen. Jede Szene enthält schon die nächste, zum Beispiel als Bildschirminhalt.
  Laut Brief war der Träger ursprünglich ein blinkender Cursor (Loop). In der Fassung v01 lief das über KI-Standbilder, und Nutzer hat sie abgelehnt.
  Geblieben sind der orange Akzent `#D97757` und der Cursor in Szene 8 (LCD) und Szene 13 (Klick).
- **Bogen:** Behauptung („Nobody animated this“) → Beweis (Code → 3D → Bullet-Time → Game Boy bricht durch → „videos like this one“)
  → Stille vor dem Twist (Game-Boy-LCD, „nobody talks about“) → Kontrast (Büro: E-Mails, Scrollen, Speichern, Warten ↔ Terminal: still shippen)
  → Pointe (SKILL./BUDGET. durchgestrichen, „seeing what's possible“) → Meta (Player zeigt dieses Video, spult zurück) → CTA (Build one. Follow).
- **Text:** In jeder Szene stehen Schlagwörter direkt im Bild, verteilt um das Hauptobjekt. Ein Textblock oben links kommt nicht vor (L0075, L0081).
  Wörter sind in Helvetica Now Bold, Schlagwörter in Anton. Jedes Schlagwort hat einen anderen Einstieg aus der Bibliothek (`code/typo/typo.js`).
  Alle Einblendungen kommen 0,12 s vor dem gesprochenen Wort (F40).
- **Farbwelt:** dunkles Studio → Claude-Code-Fenster → Orange → Hellgrau (genau das Grau des Game-Boy-Renders) → Game-Boy-Grün →
  Nachtbüro → Petrol → Dunkelrot → Schwarz (Player) → Orange (CTA). Jede Szene hat eine eigene Farbe (L0071).

## Szenen (abgenommene Fassung)

| # | Zeit (s) | VO | Was man sieht | Technik | Engine / Datei | Warum |
|---|---|---|---|---|---|---|
| 1 | 0,00–5,72 | Nobody animated this. No studio, no Blender, no After Effects. | Bild 0: nachgebaute Blender-Oberfläche, deren Viewport genau dieses Studio zeigt. Zoom-out in einen dunklen, warmen Raum mit Tisch, MacBook und 2 Studio Displays. Auf „Blender“ und „After Effects“ kippt jeweils ein Monitor über die Tischkante. Dive in den MacBook-Bildschirm mit Claude Code | Rigid-Body-Kippen (kinematischer Anstoß, danach freier Fall). Kamera: ein Catmull-Rom-Pfad ohne Stillstand, der Dive endet mit Restgeschwindigkeit. HTML-Typo darüber (blurRise/letterRise/defocusLand/slideDiag + strike) | Blender/Eevee Next, AgX Medium High Contrast, Motion Blur 0,45. `code/blender/hook_build.py`, `code/scenes/hookreal.js` (Typo + Frames) | Nutzer: „realistischer, nicht Pixelart“ (F11). Im Blender-Viewport soll genau die Szene laufen (F12). Die nächste Szene läuft schon im MacBook (F20) |
| 2 | 5,72–10,06 | Every frame you're seeing started as a line of code | Kamera im Claude-Code-Fenster. 4 echte Hook-Frames fliegen als Karten aus der Code-Zeile. Bei „started“ zerfallen sie zu Code-Zeichen und fliegen zurück. Kamera-Orbit 7,78–8,84 landet flach auf Zeile 3, die orange leuchtet. Danach Vorlauf nach rechts und Swipe auf die orange Bühne | Engine-Übergabe Blender→three.js per Hermite (Position + Tempo). Orbit mit log-Distanz und Bogen. Swipe auf laufender Fahrt (24 Unterbilder), die Schrift wischt mit | three.js, `code/scenes/scene2.js`, `code/camera/camera_paths.js` (handoff, orbitLand, preMove, swipeEase) | F23/F30: Naht unsichtbar. F27: Flug wie Showcase 1. F31: keine Schwenk-Achse nach dem Dive. F32: vor dem Swipe schon nach rechts fahren |
| 3 | 10,06–12,90 | Written out, then rendered into motion. | Orange Wand. Code schreibt sich darauf, die Zeichen zerfallen zu Würfeln, aus denen ein 3D-`</>` wird. Es hebt ab, MOTION. landet groß. Der Boden federt von unten herein | Ankunft mit Swipe-Tempo, exponentiell gebremst (V0 290, KD 9). Neigung über 1,25 s mit 6 Unterbildern. Text-Einstieg weich (softArrive). Boden als Feder (z 0,45, ω 8) | three.js, `code/scenes/scene3.js` | F38: Text kam zu schnell. F41: Boden war eine harte Kante. F43: Neigen ruckelte |
| 4 | 12,90–14,38 | Let that sink in. | Bullet-Time: Das `</>` platzt auf „Let“, die Zeit bleibt fast stehen, die Kamera umkreist den eingefrorenen Moment. Orange läuft in Hellgrau aus | Zeitverzerrung tw = FZ + (1−e^(−3,5Δ))/3,5 + 0,02Δ. Orbit mit Gierung −0,62 | three.js, scene3.js | F35: Die wörtliche Wasser-Version fiel durch, die neue Idee kommt aus der Bedeutung des Satzes (L0091) |
| 5 | 14,38–17,94 | Two years ago, AI couldn't even keep a story straight. | Kamera dreht im selben Tempo weiter nach rechts auf eine hellgraue Seitenwand. 5 Story-Karten in falscher Reihenfolge, ein roter Faden verheddert sich. STRAIGHT. orange und schief, die Karten verkanten | Reine Kameradrehung (Hermite mit übernommener Winkelgeschwindigkeit). Die Wand ist der projizierte Game-Boy-Hintergrund (Median-Abweichung 1,7/255). Der Boden wird ausgeblendet | three.js, scene3.js (camAt nach T4) | F36/F39: „weiter schwenken, nicht zurückdrehen“, genau dasselbe Grau wie beim Game Boy |
| 6 | 17,94–22,32 | Now it builds 3D scenes, animates type, cuts full edits | Auf „Now“ (Bruch 18,06) bricht der Game Boy durch die Wand: 336 Scherben und die Karten fliegen auf die Kamera zu. Danach läuft der Game-Boy-Render mit 3D SCENES. / TYPE. / EDITS. | Wanddurchbruch, Scherben tragen ihr Wandstück. Den Render setzt jedes Unterbild hinter den Scherben neu zusammen | three.js + Cycles-Render (25→30 fps geblendet). `code/fx/wall_shatter.js` | Storyboard v4: „damals konnte KI keine Geschichte halten, jetzt bricht sie durch“ |
| 7 | 22,32–24,06 | and makes videos like this one. | Fahrt auf den Game-Boy-Bildschirm, der bei „one“ angeht. THIS / ONE. in Orange | ab 22,4 s übernimmt schon die Kamera von Szene 8 (`Scene8.drawGBCam`, log-Zoom p³, sanft bis „one“, dann schnell hinein). Der ältere Pfad ×1,42 in `scene3.js drawGB` greift in der finalen Fassung nicht mehr | Canvas über GB-Frames, scene3.js + scene8.js | Auf „videos like this one“ zeigt das Bild das Gerät selbst |
| 8 | 22,40–26,62 | But here's the part nobody talks about. | Die Kamera fliegt in das per OpenCV vermessene Display und rollt die −11,2° heraus. Drinnen: LCD-Welt (Zellen 8 px, DepartureMono, Grünpalette), Text tippt, NOBODY fällt zellenweise mit Pixelfeder. Am Ende lösen sich 96-px-Blöcke ins schon laufende Büro auf | log-Zoom L = LEND·p³ (TA 22,4 → TE 24,32), danach Bremse mit τ 0,18 s. Pixel-Block-Auflösung 0,32 s | Canvas 2D, `code/scenes/scene8.js`, `code/fx/reveals_2d.js` | F42: „die nächste Szene soll im Gameboy zu sehen sein, da fliegt die Kamera rein“ |
| 9 | 26,30–32,12 | Most people still use AI to write emails. Scrolling. Saving. Waiting. | Voxel-Nachtbüro, Voxel-Figur von hinten am Monitor. MOST PEOPLE riesig, der Rest klein. Punches auf EMAILS/SCROLLING/SAVING, harter Schnitt in die Totale bei WAITING. Ab 31,52 zeigt der Monitor schon Szene 10, dann Bogen-Flug hinein | Einstellungskette mit Punch-and-Creep (0,3 s eo · 0,85 + 0,15 linear). Bogen-Bezier vor den Monitor, dann gerade hinein. Farbüberblendung 0,36 s im projizierten Viereck | three.js, `code/scenes/office3d.js` | F44: „der zoom in den pc wieder nicht clean“. F61: Anordnung langweilig, Variante A gewählt |
| 10 | 32,12–35,64 | While a few people are quietly shipping with it. Every day. | Petrol-Terminal mit „✓ shipped“-Zeilen, QUIETLY / SHIPPING. (mint), Wochenraster, Häkchen setzen sich | 2D übernimmt das Zoomtempo des 3D-Flugs: RATE 0,5 log/s, τ 0,35 s, danach Kriechen 0,02/s | Canvas 2D, `code/scenes/scene10.js` | L0099: in 2D weiterkriechen statt stehen |
| 11 | 35,64–41,84 | The difference isn't skill. It isn't budget. It's seeing what's possible before your feed does | Rot schlägt als Kreis aus dem letzten Häkchen (SUN) durch. SKILL. und BUDGET. werden durchgestrichen. Ein Handy federt herein, sein Feed bleibt leer. Das Handy dreht sich quer und wird zum Player | Kreis-Durchschlag r = 2400·(1−2^(−10u)) in 0,4 s, roter Rand. Handy-Feder spr(0,55, 10), Drehung 0,6 s | Canvas 2D, `code/scenes/scene11.js` | Ersetzt ein Foto mit Person (L0073: keine KI-Personen) |
| 12 | 41,84–44,92 | And you're still watching. So you already saw it. | Der Player zeigt die echte Laufzeit. WATCHING. Mit ◀◀ spult er durch 30 echte Frames dieses Videos bis 0:00 (SAW IT.). Eine orange Fläche springt aus dem Play-Knopf | Rückspulen eioCubic über 43,4–44,5. Fläche r = 26 + spr(0,62, 13)·2300 | Canvas 2D, `code/scenes/scene12.js` | Meta-Pointe, Bilder aus dem eigenen Render |
| 13 | 44,92–49,40 | Don't just save this. Build one. Follow. I'll show you how it's made. | Dunkler Boden federt hoch. Ein Lesezeichen springt auf und wird durchgekreuzt. BUILD ONE., die Follow-Pille springt auf, ein Cursor klickt, „Following ✓“. Die Kamera kriecht 3 %/s | Federn spr(0,5, 9…13), Kriechen ohne Federn | Canvas 2D, `code/scenes/scene13.js` | CTA (ohne eigene Abnahme) |

Den Szenenverteiler mit Filmkorn (7 % overlay) und Vignette (0,45, im Game-Boy-Teil auf 0,16 abgesenkt) enthält `code/scenes/scene_dispatch.js`.

## Was davon wiederverwendbar ist (Bausteine)

| Baustein | Datei | Bibliotheks-Transition |
|---|---|---|
| Engine-Übergabe ohne Stillstand (Blender → three.js) | `camera/camera_paths.js` handoff + blenderDiveK, `blender/campose.py` | `director-showvideo-2-engine-handoff-hermite` |
| Orbit-Landung auf einen Kernsatz | camera_paths.js orbitLand | `director-showvideo-2-orbit-land-on-line` |
| Swipe auf laufender Fahrt + exponentielle Ankunft | camera_paths.js preMove/swipeEase/arriveX, subframe_blur.js smearLayer | `director-showvideo-2-swipe-exp-brake-arrival` |
| Weicher Text-Einstieg in schneller Ankunft | typo/typo.js softArrive | `director-showvideo-2-text-soft-arrive` |
| Boden federt als Objekt herein | fx/reveals_2d.js floorY, scene3.js render() | `director-showvideo-2-floor-spring-up` |
| Bullet-Time-Orbit | camera_paths.js bulletTime | `director-showvideo-2-bullet-time-freeze` |
| Weiterdrehen mit übernommenem Winkeltempo | camera_paths.js continueYaw/coastPos | `director-showvideo-2-yaw-continue-hermite` |
| Projizierte Wand + Durchbruch in einen Render | fx/wall_shatter.js | `director-showvideo-2-wall-breakthrough-shards` |
| Log-Zoom in ein Display mit Roll-Ausgleich | camera_paths.js logZoomInto | `director-showvideo-2-log-zoom-into-display` |
| Pixel-Block-Auflösung | fx/reveals_2d.js pixelDissolve | `director-showvideo-2-pixel-block-dissolve` |
| Bogen-Flug in einen 3D-Monitor + 2D-Weiterkriechen | camera_paths.js arcDive/zoom2DContinue, scenes/office3d.js shot() | `director-showvideo-2-monitor-arc-dive` |
| Kreis-Durchschlag aus einem Element | fx/reveals_2d.js circleBreak | `director-showvideo-2-circle-breakthrough` |
| Fläche springt aus einem Knopf | fx/reveals_2d.js buttonFill | `director-showvideo-2-button-fill-spring` |
| Rigid-Body-Kippen von Objekten | blender/hook_build.py push() | `director-showvideo-2-rigid-body-topple` |
| Typo-Einstiege (blurRise, letterRise, defocusLand, slideDiag, strike) | typo/typo.js | schon in der Bibliothek: `blur-rise-word`, `letter-rise-overshoot`, `headline-anton-defocus-land`, `keyword-slide-diagonal-expo`, `strike-through-draw` |
| Sound-Mixer mit Onset/Peak-Ankern | sound/mix2.py, sound/measure_meta.py, sound/cues_full.py | siehe `sound.md` |

## So baust du das nach

Voraussetzungen: Node 18+, Chrome/Chromium, ffmpeg, Python 3 mit numpy, Blender 4.2+ für einen echten 3D-Hook, `director`-Skill
(liefert `templates/html-starter` mit `render.mjs`, `lib/runtime.js`, `lib/curves.js`, `lib/transition.js`).

1. **Brief und Konzept zuerst** (L0047): Schreib eine Bild-Metapher und einen roten Faden in zwei Richtungen und leg ein Storyboard als HTML an, mit einem echten
   Höhepunkt-Still pro Szene aus der Engine (L0074). Eine Feature-Aufzählung reicht nicht als Idee. Keine KI-Personen (L0073), kein Material aus dem Vorgängervideo (L0072).
2. **VO und Wortzeiten:** Transkribiere die fertige VO wortgenau (`director/scripts/transcribe.py`, Scribe). Alle Szenen lesen ihre Zeiten aus einem
   `W = {wort: start}`-Objekt. Text kommt 0,12 s vorher (`typo.configure({lead: 0.12})`).
3. **Projekt anlegen:** `cp -R <director>/templates/html-starter <projekt>/html`, dann `npm install`. Kopiere `code/scenes/index.html` und
   `scene_dispatch.js` hinein und lege pro Szene eine eigene Datei an, nach dem Muster von `code/scenes/*.js`
   (`window.SceneN = {setup, draw, T0, T1}`, alles reine f(t), keine Uhr, kein Math.random).
4. **Hook in Blender (optional, wenn realistisch gefordert):** Passe `code/blender/hook_build.py` an die eigenen Modelle an
   (`DS2_MODELS=… DS2_ASSETS=… blender -b --python hook_build.py`). Wiederverwendbar sind `push()` (Rigid-Body-Kippen) und der Kamerapfad
   mit `DV1` hinter dem letzten Hook-Frame (Restgeschwindigkeit `SEND 0.05`). Rendern: `blender -b hook.blend --python render.py -- anim`.
   Danach `HOOKCAM_OUT=html/hookcam.json blender -b hook.blend --python campose.py`, damit die Folgeszene deckungsgleich startet.
5. **Übergaben bauen**, nicht schneiden: An jeder Naht bleibt das Tempo stetig. Für jede Übergabe gibt es eine Funktion in `camera_paths.js`.
   Prüfe die Kamera-Geschwindigkeit pro Frame mit `director/scripts/preview.py`: Es darf keinen Knick und keinen Stillstand an der Naht geben.
6. **Bewegungsunschärfe:** In der Seite `subframe_blur.js` verwenden (nb 5–6 bei Fahrten, 24 im Swipe). Die Unschärfe gilt auch für die Schrift.
   Für den Gesamtrender:
   ```bash
   node render.mjs --out out/full_120.mp4 --fps 120
   ffmpeg -i out/full_120.mp4 -vf "tmix=frames=4,select='not(mod(n\,4))',setpts=N/30/TB" -r 30 -c:v libx264 -crf 16 -pix_fmt yuv420p out/full_30.mp4
   ```
   (Der Befehl mit `select` ist eine Rekonstruktion. Der Original-Aufruf steht nicht im Projekt, nur „120 fps → tmix 4 → 30“ in Brief und Log.)
   Für Ausschnitte mit sehr schnellen Fahrten gibt es `code/render/render_mb.sh <out.mp4> <von> <bis> index.html 4`. Es macht P Durchläufe mit 240 fps,
   versetzt sie gegeneinander, mittelt 4P Bilder und behält jedes 8P-te.
7. **Kontaktbogen neben die Referenz** (L0022/L0046), bevor Nutzer etwas sieht. Das Bild muss gefüllt sein, das Hauptobjekt 30–50 % der Fläche einnehmen und jede Szene eine eigene Farbe haben.
8. **Sound** (siehe `sound.md`): `python3 code/sound/measure_meta.py <sfx-ordner>`. Danach die Cue-Tabelle nach dem Muster von `cues_full.py` schreiben
   (`CUES_OUT=cues.json python3 cues_full.py`) und mischen:
   `SFX_LIB=<sfx-ordner> VO=<vo_pad.wav> python3 code/sound/mix2.py cues.json out/full_30.mp4 final/x_v01.mp4 0 49.4 5.3`.
   Arbeite Szene für Szene und zeig Nutzer jeweils eine Vorschau mit Ton (F46).
9. **Abgabe:** Jede neue Version bekommt einen neuen Dateinamen (L0032). Vorher Lautheit messen: Ziel ca. −14 LUFS, True Peak ≤ −1 dBFS.

## Abhängigkeiten, die NICHT in der Bibliothek liegen

- Projekt-Medien: `img/hook/f_0001…0174.jpg` (Blender-Hook-Render), `img/gb/f_0036…0195.jpg` + `bg_0036.jpg` (Game-Boy-Render),
  `img/rew/r_00…29.jpg` (Frames dieses Videos), `models/macbook.glb`, `desk.glb`, `apple_setup.glb` (Nutzer-gekaufte/geladene Modelle), `hookcam.json`.
- Nachbauten fremder Oberflächen: `mac_desktop.js` (Claude-Code-Fenster mit ✻ und „Welcome to Claude Code!“), `blender_ui.js` / `ui_apps.js`
  (Blender-5.2- und After-Effects-2024-Oberfläche nach Screenshots, ohne Logos). Bewusst nicht kopiert, weil sie Marken-UI sind.
- Game-Boy-Animation: aus dem Motion-Lab-Nachbau (`Projekte/Director Showvideo 2/edit/3d/gb/anim.py`, lädt `code lab/blender/v3/*`),
  mit Claude-Inhalt auf dem Modul (`patch_claude.py`). Render: Cycles, 64 Samples, 25 fps.
- Fonts: Helvetica Now Display Bold (kommerziell), Inter, Anton, JetBrains Mono, DepartureMono (alle unter `html/fonts/` im Projekt).
