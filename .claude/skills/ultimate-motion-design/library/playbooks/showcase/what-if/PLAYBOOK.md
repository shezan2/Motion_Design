# What If: Showcase-Video (Version B)

**Status: in Abnahme.** Version B v30 hat Nutzer am 26.11. abgenommen („ja das passt“). Das betrifft Opening, Swipe und Typo bis zur Wolkenkarte. Alles danach ist umgesetzt, aber noch nicht einzeln abgenommen. Offen ist F88: „mir fehlt etwas atmosspehre … der swipe zu not an editor passt nicht so gut“. Zur Wahl stehen vier Swipe-Sounds und Atmo A oder B.
Aktuelle Vorschau im Projekt: `preview/v27/WHATIF_B_v61_AtmoA.mp4`, 40,03 s, 1920x1080, 30 fps.

## Konzept und Träger
Ein 40-Sekunden-Showcase für einen Claude-Skill. Die These lautet: „Jedes Bild, das du gerade gesehen hast, kam aus einer Datei.“ Das Video zeigt das, statt es zu behaupten:
1. Der Titel „What if…“ steht zuerst als Bild für sich und entpuppt sich dann als Inhalt eines MacBook-Bildschirms.
2. Die Kamera reißt per Swipe in reine Typo: „Not an editor, not a team, just this. A skill file.“
3. Die Datei wird in Claude Code gezogen und ein Prompt getippt. Nach Enter läuft das Showvideo (Nutzer-Motion-Showvideo) im Vollbild.
4. Danach fliegt die Kamera aus dem Weiß zurück auf den Laptop und weiter hinaus in eine Pixel-Welt. Dort fliegt die Datei aus dem Bildschirm, und um sie herum stehen die Wörter „came from that one file“.
5. Auf der Pinnwand antwortet der Zuschauer-Einwand („No way“), dann kommt der CTA auf einem Handy.

**Träger** sind der Bildschirm (Bild im Bild, rein und wieder raus) und die Datei. Beide bleiben vom ersten bis zum letzten Beat dieselben Objekte.

## Bogen
Neugier (Frage) → Enthüllung (es ist ein Bildschirm) → Verneinung (kein Editor, kein Team) → Beweis (Datei rein, Prompt, Ergebnis) → Rückblick (alles kam aus der Datei) → Einwand („No way“) → CTA.

## Szenen

Zeiten in Video-Sekunden (v61). Engine: **py** = Python/numpy/Pillow pro Bild, **3js** = three.js-Seite, deterministisch per Puppeteer gerendert, **bl** = Blender Cycles, **ff** = ffmpeg.

| Zeit | Was man sieht | Technik | Engine | Warum |
|---|---|---|---|---|
| 0,00–1,0 | „What if…“ auf Pastell-Dünen; Wörter steigen einzeln, drei Punkte klicken | `rise()` 1,4 em, SETTLE 8 %, Deblur; Punkte im Abstand 0,14 s | py | erst „What“, dann „if“ (F11); Titel steht fest (L0210) |
| 0,47–3,40 | Zoom-out: der Titel war ein MacBook-Display im Raum am Fenster, Abendlicht; „could make videos like mine?“ wird getippt | three.js-Previz legt die Kamera fest → `cam.json` → Blender; Distanz log auf 30x, easeInOutCubic 1,35 s; Kamera geht mit dem Cursor | 3js → bl | gerade nach hinten (F25), Raum real (L0216–L0221) |
| 3,18–3,40 | Kamera reißt nach rechts | ease-in kubisch, Schnitt 2 Bilder vor dem Sonnenfleck | bl | Swipe statt Zoom (F29); Randbilder geprüft (L0226) |
| 3,40–5,1 | „Not an editor, / not a team,“ kommen von rechts, oranges Durchstreichen | Swipe-Eingang mit zwei Exponentialtermen, `rise()` als x, Strich 0,22 s | py | Text aus Swipe-Richtung (L0223); nur Typo (L0229) |
| 5,14–6,7 | Zeile geht nach oben raus, „just this.“ und daneben eine Wolkenkarte mit Blatt „SKILL.md“ von rechts, dann „A skill file.“ | Karte 848 px · e^(−u/0,10), Blatt-Gier 65°→10° | py | andere Achse raus (L0225), a 3D-world creator-Karte (F43) |
| 6,70–7,34 | Karte wächst ins Vollbild, Blatt bleibt gleich groß und gleitet zur Mitte | Log-Skala, easeInOutCubic 0,64 s | py | L0228, L0230 |
| 7,10–8,3 | MacBook steigt in den Wolken auf, Claude Code auf dem Display; Zeiger kommt von rechts, packt die Datei, zieht sie rein | Blender-Beauty- plus UV-Pass, Bildschirm pro Bild in Python eingesetzt; Zeiger Minimum-Jerk | bl + py | Datei sichtbar reinziehen (F48, F58, L0231) |
| 8,3–11,6 | Zoom aufs Eingabefeld, Prompt „make me a cinematic motion video with seemless transitions“ wird getippt, Zeiger fliegt zu Enter, Hover, Klick | Tipp-Kamera kritisch gedämpft tau 0,14, Mitfahren 0,85x; Enter: −18 %, Blitz, Ringe, Punch 4,5 % | py | L0232, L0233 |
| 11,56–12,27 | „Watch.“, kurze Pause, Swipe ins Showvideo | px += 680·ps³ | py | F61 |
| 12,27–29,73 | Nutzer-Motion-Showvideo im Vollbild mit eigenem Ton, endet vor der Follow-Szene | Ausschnitt per ffmpeg-Pipe | ff | F65, F71 |
| 29,73–31,3 | Aus dem Weiß fliegt die Kamera auf den Laptop, „Every frame you just watched“ steht schräg am Bildschirmrand, Buchstaben alle 0,067 s | log-Flug tau 0,21, Radial-Blur am Rand, Parallaxe 0,2 | py | F69, F70, F79 |
| 31,3–33,0 | Zoom-out in eine Voxel-Welt; die Datei fliegt aus dem Monitor, „came / from / that / one file.“ stehen flach und schräg um sie herum | Wort-Ebenen mit Feder (0,76, 16); Kamera-Pull-back im Log-Raum | 3js | L0234, F73 |
| 33,0–36,0 | Kamera zur Pinnwand: Zettel „And right now“ / „you're thinking“, Stempel „NO WAY.“, Markerkreis | Federn (0,72, 17) und (0,62, 22); Kamera-Kick e^(−u/0,08)·cos(55u) | 3js | Vox-Pinnwand (F74, F75, F77) |
| 35,56–36,06 | Zoom durch den Stempel ins Weiß | ln(40)·p³ über 0,50 s, Weiß ab x8 | py | F78, F81 |
| 36,06–40,03 | Handy fliegt aus gemessenen Posen rein, Instagram-Kommentar „director“ wird getippt und gesendet | Posen aus `phone3d_poses.json`, Zug auf die Leseposition, Zoom +80 % | py | F68, F76, L0235 |

## So baust du das nach

Voraussetzungen: Python 3 mit numpy, scipy, Pillow und opencv-python. Auf Nutzer-Rechner liefen OpenCV 5.0.0, SciPy 1.13.1, Pillow 11.3.0 und numpy 2.0.2. Dazu kommen node 25 mit puppeteer-core und Chrome, ffmpeg sowie Blender 5.2 (im Projekt 5.2.3).
Was jede Datei braucht, steht in ihrem Kopf (`BIBLIOTHEK (what-if): … BRAUCHT: …`).

```zsh
K="<library>/playbooks/showcase/what-if/code"
```

### 1. Opening „What if…“ (py)
```zsh
WHATIF_BG=mein_bild.jpg WHATIF_HOR=1266 WHATIF_BG_W=1792 WHATIF_FONT=MeineBold.ttf WHATIF_OUT=out/op \
  python3 "$K/py/opening_tilt.py"
```
Das Bild muss hochkant genug sein, damit die Kamera vom Himmel bis zum Horizont kippen kann: Der Horizont endet bei 62 % der Bildhöhe über dem unteren Rand. Danach entscheidest du: Weiter mit der Lichtkugel ins Weiß (Version A) oder mit dem Zoom-out aus dem Display (Version B, Schritt 2).

### 2. Zoom-out aufs Gerät: erst Previz, dann Blender
1. Baue eine three.js-Seite, die `window.__cam(t)` (Position, Ziel, FOV) und `window.__screen2(t)` (Displayinhalt) liefert. Darauf wird die Kamerafahrt abgenommen, das geht schnell und kostet nichts.
2. `node "$K/blender/dump_cam_from_threejs.mjs"` schreibt `cam.json` (30 fps × 10 Unterschritte) und die Bildschirm-Sequenz `seq2/`.
3. `ROOM=1 ANIM=1 SAMPLES=64 blender -b -P "$K/blender/build_scene.py"` rendert die Fahrt. Gebraucht werden das MacBook-Modell, der Raum, HDRI, Requisiten und Motion Blur mit shutter 0,5. Modelle und Raum sind privat und nicht dabei; nimm eigene oder CC0-Modelle und setze `MODELS`.

### 3. Bildschirminhalt nachträglich ändern, ohne neu zu rendern (Teilpatch, L0227)
Wenn nach dem Vollrender etwas auf dem Display dazukommen soll, etwa ein Cursor oder ein Maskottchen:
1. **Textur patchen.** `patch_screen.py` schreibt `seq2 → seq2_mod` und eine grüne Maske `seq2_mask` überall dort, wo sich etwas ändert. Der Inhalt in der Datei ist ein Projektbeispiel; das Muster ist der Baustein.
2. **Maske rendern.** Bei 25 % und 1 Sample geht das schnell:
   `MODE=mask FR=36-102 SCREEN_SEQ="$PWD/seq2_mask/s0001.png" blender -b -P "$K/blender/render_patch.py"`
3. **Ausschnitte bestimmen.** `python3 "$K/blender/mask_to_borders.py" out_mask borders.json 36 102`. Das Skript verfolgt die Komponenten über die Bilder und ignoriert dabei Firefly-Pixel. Pro Bild schreibt es die Render-Border mit 6 px Rand.
4. **Nur die Ausschnitte voll rendern.**
   `ROOM=1 ANIM=1 SAMPLES=64 MODE=patch FR=36-66 SCREEN_SEQ=…/seq2_mod/s0001.png blender -b -P "$K/blender/render_patch.py"`
5. **Einsetzen.** `FR=15-104 python3 "$K/blender/paste_patch.py"`. Prüfe danach die Ausgabe: Die Median-Abweichung unveränderter Pixel muss unter 2/255 liegen.

### 4. Swipe nach rechts (py)
- Im Ausgang reißt die Kamera der Previz in 0,28 s mit `pw³` seitlich weg (siehe `transitions/what-if-swipe-rechts-3d-zu-text.json`).
- Vor dem Schnitt die letzten 4 Bilder einzeln ansehen. Der Schnitt liegt 1–3 Bilder vor jedem Lichtfleck.
- Den Eingang baut dieses Skript:
  `WHIP_IN=out/typo WHIP_OUT=out/swipe WHIP_CUT=102 python3 "$K/py/swipe_entry.py"`

### 5. Typo-, Karten- und UI-Szenen (py)
- `py/whatif_motion.py` enthält `rise`, `Layer`, `strike`, `mouse_path`, `press`, `grab`, `enter_click_state`, `glass_pill` und `subframes` (6 Unterbilder, 180°, Korn 2,2).
- `py/card_grow.py`: Karte von rechts, Blatt dreht auf, Karte wächst, Blatt bleibt.
- `py/uv_screen_insert.py`: Laptop-Beauty- plus UV-EXR-Pass (aus `blender/laptop_clouds.py`, MODE=beauty bzw. uv). Damit lässt sich der Bildschirm pro Bild neu zeichnen, und für scharfe Nahaufnahmen gibt es die Homographie.
- Jedes Wort startet 0,06 s vor dem gesprochenen Wort (Wortzeiten aus dem Transkript).

### 6. Flüge (py)
`py/flights.py` bietet drei Funktionen:
- `fly_to_object`: aus dem Weiß auf ein Objekt fliegen.
- `zoom_through`: durch eine Bildstelle ins Weiß.
- `phone_fly_in`: Handy aus den Posen in `phone3d_poses.json`. Ein anderes Posenfile lässt sich per `PHONE_POSES` angeben.

### 7. Pixel-Welt mit Pinnwand (3js) und echte Bewegungsunschärfe
1. In `code/px_world/` kopierst du three.js r170 nach `lib/` (siehe Kopf von `px.js`), dazu eine eigene Bold-Schrift (`project.json`), eine Kork-Textur und die Bilder für den Monitor (`frames/e####.jpg`).
2. `npm i` installiert puppeteer-core.
3. Rendern mit 120 fps, dann 4 Unterbilder mitteln, das ergibt 30 fps mit 360°-Verschluss:
   `"$K/render/capture_120_tmix.sh" "$K/px_world" 31.9 37.1 out/pxo`
   Darin läuft: `node render.mjs --fps 120 --frames-dir …` und danach `ffmpeg -framerate 120 … -vf "tmix=frames=4,select='not(mod(n+1\,4))'" -vsync 0`.
4. Für sehr schnelle Fahrten nimmst du `render/render_mb_240xP.sh` (P Pässe à 240 fps, verschachtelt, 180°).

### 8. Ton
Siehe `sound.md`.
- `code/sound/make_meta.py <ordner>` misst die Pegel der Bibliothek.
- `sfx_cues.py out.wav 40` setzt die Cues (eigene Liste per `CUES_JSON`).
- `mix_sfx_rms.py B` mischt relativ zur Stimme.
- `amb_beds.py` legt das Atmo-Bett.

### 9. Zusammensetzen
- Bildfolgen mit ffmpeg aneinanderhängen: Previz-Bilder, Blender-Bilder, Swipe-Bilder und so weiter, jeweils mit Bildnummer gleich Videobild.
- Kodieren mit `-crf 16`, Ton aus dem Mix dazu.
- Vor jeder Vorschau die Master-Checkliste (L0220) am Render prüfen: Tempo pro Bild, Kontaktbogen über jede Naht und die Randbilder vor jedem Swipe.

## Was nicht dabei ist (und warum)
- Claude-Logo, Claude-Fenster und Claude-Code-UI: Marke von Anthropic. Instagram-UI: Marke von Meta. macOS-Dock-Icons: Apple.
- Helvetica Now Display: kommerzielle Schrift.
- MacBook-, Desk- und Raum-Modelle: Nutzer-private Modelle. Requisiten und HDRI von Poly Haven sind CC0, aber nicht mitkopiert.
- Das Showvideo und alle Sounds sind privat (siehe `sound.md`). Die Kork-Textur hat eine unklare Herkunft.
- Nicht kopiert, weil an Marken oder Projekt gebunden: `eigen/sceneB.py` (Claude-Fenster-Nachbau), `eigen/scene2.py` und `eigen/scene3_end.py` als ganze Szenen. Die Mathe daraus steckt in `whatif_motion.py`, `card_grow.py`, `flights.py` und `uv_screen_insert.py`, die Projektdateien bleiben die Referenz. Ebenfalls nicht kopiert: `eigen/phone_ig.py` (Instagram-Nachbau).
