# Playbook: Showcase-Promo „Director Showcase"

Ein 59,5-s-Promo (16:9, 1920×1080, 30 fps) für Nutzer-Skill **director**. Botschaft: Claude als Regisseur statt Editor. Es gibt keinen Magic Prompt, sondern eine Skill-Datei voller Regie-Wissen; 75 % macht der Skill, 25 % sind deine Idee und dein Geschmack. CTA: „comment director". Englische VO (ElevenLabs-Voice-Clone), kein Musikbett.

- **Konzept/Carrier:** Direction A „Die Filmklappe": ein warmes 3D-Regiestudio, die Klappe läuft als roter Faden durch (Klappe → Cartridge → SKILL.md-Datei → Karte → Kommentar mit der Datei). Jede Szene ist eine eigene Welt. Die Übergänge sind **eine durchgehende Kamerabewegung** durch Objekte hindurch (Monitor, Megafon, Bildschirm, Display, Karte), keine Schnitte.
- **Bogen:** Hook „What if Claude could make this?" → These „Not as an editor, as a director" → Problem „What's the prompt? Wrong question" → Editor-Workflow (tippen, hoffen, Slop) → Lösung (Klappe → Skill-Datei → Crew in einer Datei) → Beweis (Hunderte Stunden Video, „same AI, different director", „this video was made with that exact skill") → 75/25 → CTA mit Verknappung (100 frei, dann bezahlt).
- **Look (style.lock):** bg `#27120e`, Holz `#533320`, Text `#f3d9c9`, Akzent rot `#ff3b4e`, teal `#3fe0c5`; Papierwelt cream `#efe6d6`, coral `#e4474f`, teal `#3fd3c0`; Schrift Helvetica Now Display Bold, gemischte Schreibung (Anton-Caps und Gilroy wurden verworfen); Mono DepartureMono. Warmes Low-Key-Studio, Spot + Bokeh.
- **Abgenommen:** **v64 am 09.11.2026**, `<Projekt>/final/Director_Showcase_v64_SFX.mp4` (−14,0 LUFS, −1,4 dBFS). Danach kam das v2-Sounddesign (v65–v83, 14./15.11.), jede Stelle von Nutzer als Variante gewählt. Der letzte Stand ist `final/Director_Showcase_v83_SFX_Mix.mp4`. Eine Gesamtabnahme von v83 ist nicht dokumentiert. Das Bild ist in beiden identisch. Roh-Exporte zum Selbst-Vertonen liegen in `<Projekt>/raw/` (ohne Ton, nur VO, VO.wav).

Dazu: [sound.md](sound.md) (Sound-Sprache, Pegel, Dateiliste), [lessons.md](lessons.md) (47 Korrekturen), [meta.json](meta.json). Transitions: `transitions/director-showcase-*.json` (12), Negative: `negatives/director-showcase-*` (20).

---

## 1. Szenen

Zeiten = Bild-Zeiten im fertigen Video. Wort-Beats stehen in `code/html/beats.json`. „TR" = Transition-JSON in `transitions/`.

| Zeit (s) | Was man sieht | Technik | Engine | Warum |
|---|---|---|---|---|
| 0,00–1,28 | Start unscharf und reingezoomt im Wolkenhimmel über einem Schreibtisch am Meer. Kamera kippt runter, bis der Horizont tief sitzt. „What If..." steigt mittig im Himmel auf, die 3 Punkte nacheinander | Plate-Foto + generierter Himmel (`make_sky.py`), Kamera = 2D-Transform über der Plate, Tilt `settle(0,035)` 1,28 s, Defokus 12→0 px in 0,7 s. Einblendung word-rise-stagger-deblur (1,4 em, SETTLE 8 %, Blur 8·e^(−u/0,06)) | Canvas 2D (`scene.js`) | Einstieg wie a 3D-world creator („What If" aus dem Himmel). Das Bild ist sofort voll und bewegt sich |
| 1,28–3,22 | Kurzer Halt, dann Kranfahrt zum Monitor. Auf dem Screen läuft schon die nächste Szene (Power-on-Flash). „Claude / could / make / this" landen schräg um den Monitor, teils darüber; „this" rot, Buchstabe für Buchstabe | Kran camInOut(0,025) 1,05 s, Push ab Sichtbarkeit exp(0,10u+0,05u²), Wörter in Plate-Koordinaten (−6/+4/+3/−8°) | Canvas 2D | Nutzer F03/F05/F08/F13. Der Text ist Teil des Sets. TR `director-showcase-sky-tilt-crane`, `director-showcase-words-around-object` |
| 3,22–3,64 | Zoom-through in den Monitor, die Wörter fliegen mit Blur an der Linse vorbei | Log-Zoom kubisch rein 0,42 s, Spitze am Rahmen, 70-ms-Fang auf 1,10× | Canvas 2D + Motion Blur (render_mb / tmix) | L0051, F15. TR `director-showcase-monitor-zoom-through` |
| 3,64–6,90 | Voxel-Regisseur mit Megafon im Studio. „Not as an / editor," links (Kamera filmt drauf), Schwenk nach rechts zu „as a director" (rot, buchstabenweise). Beim Brüllen geht es durchs Megafon in die nächste Welt | KI-Clip als Frame-Folge (141 Frames ab 2,1 s), 2D-Kamera: Kriechen +4 %, Schwenk camInOut 0,8 s, riseWord pro Wort (1,1 em, SETTLE, Blur 7·e^(−u/0,06)). Megafon-Zoom 6,55–6,90 s auf die gemessene Trichteröffnung | Higgsfield Kling 3.0 + Canvas 2D | F18/F19/F20. TR `director-showcase-megaphone-zoom-through` |
| 6,90–ca. 10,6 | Kork-Pinnwand (Verschwörungs-Board): Zettel mit Kommentaren („what's the prompt?") klatschen nacheinander drauf, Nadeln, roter Faden zum „?". Marker-Kreis um „@lena.edits". Stempel „Wrong question", alles ruckt | three.js: Zettel easeInCubic 0,2 s + Flattern e^(−u/0,07)·sin(60u), Kamera fährt rechts→links über die Zettel (easeInOutSine), Reveal zum „?" easeInOutCubic 0,62 s, Kick e^(−u/0,08)·cos(55u) | three.js r170 (`vox3d.js`) | Problem als physische Welt statt Text. Kamera immer in Bewegung |
| ca. 10,6–12,59 | Pull-back ins Voxel-Büro: Pinnwand an der Wand, Voxel-Figur (von hinten) am PC. „There is NO MAGIC prompt" als extrudierter 3D-Text links | Kamera easeInOutSine, 3D-Text (TextGeometry, Inter/Anton/DepartureMono), NO knallt rot rein, MAGIC fällt buchstabenweise | three.js (`room.js`, `text3d.js`) | Zoom-out = Reveal: die Pinnwand ist Teil eines Raums |
| 12,59–13,42 | Dive gerade auf das Eingabefeld im Bildschirm | s³ im Log-Abstand, seitlicher Versatz (1−s)², unsichtbare Übergabe an 2D | three.js → Canvas 2D | TR `director-showcase-3d-dive-into-screen` |
| 13,42–15,20 | Desktop-App: „make me a cool motion video" wird getippt, die Kamera fährt mit. Swipe nach rechts in das Ergebnis | Follow linear (0,85 × Cursor-Tempo), Swipe kubisch 680 px / 0,24 s, Eingang zwei-exponentiell 820 px, Smear | Canvas 2D | Nutzer 08.11. (6). TR `director-showcase-typed-follow-swipe` |
| 15,20–16,85 | „…and you get slop": generisches Slop-Video vollformatig, SLOP-Fehler | Slop-Clip im Code gemalt (`paintSlop`), Zoom 1,04→1,10 | Canvas 2D | Kontrast „Editor-Ergebnis" |
| 16,85–24,20 | Morph-Kette auf dem Desktop: Slop schrumpft in den Programm-Monitor einer Schnitt-App, Timeline baut sich auf, Rasierklinge schneidet auf „editor". Das Fenster morpht ins Claude-Eingabefeld (Liquid Glass), „make it look good" wird getippt, Enter, Spinner. Das Feld faltet sich zur Filmklappe, die Klappe öffnet langsam, SNAP auf „A" → Blitz, Kamera-Kick, Farbwechsel ins warme Studio, Kreide „A DIRECTOR." | Ein Objekt morpht durchgehend; Klappe öffnet ocub 0,55 s, schließt easeInCubic 0,06 s, settle(0,05, 50) | Canvas 2D (`scene3.js`) | „Ein Objekt wird zum nächsten" (Memory showcase). Die Pointe sitzt auf dem Snap |
| 24,20–26,10 | Auf „So" dreht sich die Klappe hochkant und IST die 3D-Cartridge (SKILL.md / director). Sie fällt ins Gerät, während die Kamera von hinten nach vorn orbitet. Klick: das Gerät federt, LED an, Screen bootet | 2D-Flip th=π/2·u² 0,16 s → 3D phi=π/2·e^(−u/0,08). Fall easeInCubic 0,76 s, Squash 8 % (Volumen bleibt) | Canvas 2D → three.js (`scene4.js`, `gameboy.js`, Modell aus Blender) | F06 (Skill-Datei statt Spiel). TR `director-showcase-flip-morph-2d-3d`, `director-showcase-click-squash` |
| 26,10–33,0 | Dive durchs LCD in die Papierwelt. Pro Wort morpht eine Karte: Script → Storyboard → Graph-Editor → Caption → Waveform. Zoom-out: fünf Crew-Karten in einer Reihe, sie fliegen in eine SKILL.md-Datei, Punch auf „file" | Dive s³, 2D-Übergabe mit gleicher Log-Geschwindigkeit; Stationen ecub 0,4 s im Log-Zoom; Zoom-out sine 0,9 s, Push 1,12×, +3 % | three.js → Canvas 2D (`scene4.js`) | „A whole crew in one file" sichtbar. TR `director-showcase-orbit-dive-lcd` |
| 33,0–41,0 | Zoom-out aus der Datei: eine Wand aus Video-Kacheln leuchtet von der Mitte nach außen auf, Licht strömt in die Datei, Stundenzähler. Drei Punches/Whips auf einzelne Kacheln (Wipe, Spring-Pop, Filmstreifen mit Sucher). Pull-back: das war der rechte Monitor einer Video-Village. Zwei Regiestühle CLAUDE, links EDITOR + Slop, rechts DIRECTOR + unser Look, der rechte federt und bekommt das Licht | Punch ocub 0,3 s + Kriechen; Whips easeInOut, Spitze in der Mitte; Kacheln = Frames aus den Referenzvideos | Canvas 2D (`scene5.js`) | Beweis-Beat „trained on hundreds of hours", „same AI, different director" |
| 41,0–44,32 | Pull-back aus dem Player: der Monitor im Büro zeigt DIESES Video auf einer Video-Seite. Sturz von oben auf die Titelzeile, die getippt wird („made with that exact SKILL."), Bogenfahrt, Whip nach rechts | Pull-back 1,35 s, Sturz 0,55 s mit Perspektiv-Dip, yaw −0,62→0,32, Whip 1400 px · pw³ / 0,28 s | three.js + Canvas-Textur (`vox3d.js`, `scene6.js`) | Nachbau ref-seamless1 14–17 s (Nutzer 09.11.). TR `director-showcase-pullback-swoop-title` |
| 44,12–49,84 | Dive in die SKILL.md-Karte: Balken füllt sich auf 75 % (coral, SKILL) mit rollender Zahl. „the other 25 %" leuchtet teal (YOU), die Kamera schiebt auf das Viertel, „YOUR IDEA / + YOUR TASTE" knallen rein | F7-Rampe a 0,06 / Bremse b 0,14, Zoom 0,8→25, Feder 3,5 % | Canvas 2D (`scene7.js`) | Kernaussage als Grafik-Handlung. TR `director-showcase-card-dive-ramp-brake` |
| 49,84–59,5 | Vertikaler Whip nach unten zum Kommentar-Thread: „director" wird getippt, gesendet, der Director-Account antwortet mit SKILL.md, „Delivered". Dann eine Kommentarflut (beschleunigend), Zähler 100→0, Badge flippt auf PAID ONLY | Whip 1180 px F(0,09/0,11) + 2,5 % Feder, Smear | Canvas 2D (`scene8.js`) | CTA mit Verknappung. TR `director-showcase-vertical-whip-down` |

Ton pro Szene: siehe [sound.md](sound.md) §3. Alle Ereignis-Zeiten der Pinnwand exportiert `window.__sfx()` (vox3d.js), damit Cues am Bild liegen.

---

## 2. Code (`code/`)

| Datei | Job | Braucht |
|---|---|---|
| `html/render.mjs`, `lib/curves.js`, `lib/runtime.js`, `lib/transition.js`, `package.json` | deterministischer Renderer: jeder Frame = f(t), Headless Chrome → ffmpeg. `runtime.js` hat zusätzlich `window.T_OFFSET` für Motion-Blur-Pässe | Node, `npm install` (puppeteer-core 25.13.0), Chrome |
| `html/render_mb.sh` | echter Motion Blur: P Pässe à 240 fps, je 1/(240P) s versetzt, verschränkt, `tmix=4P` (180°-Shutter, 1/60 s), jedes 8P-te Bild → 30 fps. Schnelle Fahrten brauchen P=4 | ffmpeg |
| `html/index_3d.html`, `project.json`, `beats.json`, `safezones.json` | Einstieg, Größe/fps/Fonts, Wort-Beats (VO-Wortanfänge, am Ton gemessen) | Fontdateien in `html/fonts/` (nicht mitgeliefert) |
| `html/scene.js` | Hook + Director-Szene (2D): `camBase`, `camInOut`, `thruL` (Zoom-through), `word`/`letters`/`riseWord`, `whatIf` A/B/C, Megafon-Zoom `drawStudio`, Grain/Vignette | `assets/plate.jpg` (Plate mit Himmel), `assets/studio/0001…0141.jpg` |
| `html/vox3d.js` | three.js-Hauptszene: Pinnwand, Büro-Kamera, 3D-Dive, 2D-Übergabe (`drawScreen2D`), Swipe + Smear, Szene-6-Pull-back/Sturz, verdrahtet scene3–8 | `lib/three.module.js` r170 + Addons, `assets/cork/*` |
| `html/room.js` | Voxel-Büro komplett im Code (Wand, Tisch, Monitor, Figur) + Bildschirm-UI als Canvas-Textur | Marken-UI ersetzen (siehe meta.json) |
| `html/text3d.js` | extrudierter 3D-Text („NO MAGIC prompt") | TTF-Fonts |
| `html/scene3.js` … `scene8.js` | Morph-Kette, Flip/Gameboy/Crew, Kachel-Wand/Stühle, Video-Seite, 75/25, CTA | scene4: `models/gameboy.glb` + Texturen; scene5: `assets/refs/rNN.jpg` |
| `html/gameboy.js` | lädt das glTF, baut alle Materialien neu (Transmission überlebt glTF nicht), Display = live CanvasTexture | eigenes Modell |
| `sound/mix2.py` | v64-Mixer (VO +5,3 dB, Limiter 0,84) | `SFX_LIB2`, `VO` |
| `sound/mix3.py` | v83-Mixer (+lib3, Betten, lp, Master −2 dB) | `SFX_LIB2`, `SFX_LIB3`, `AMB_DIR`, `AMB_JSON`, `VO` |
| `sound/build_lib3.py`, `add_lib3.py`, `split_hits.py` | Sound-Ordner → 48k-Stereo-WAV + `_meta.json` (dur/onset/peak/peak_db, RMS 10 ms); Einzelhits aus Sammeldateien schneiden | eigene lizenzierte Sounds, `VECTOR_DIR` |
| `sound/build_cues_v2.py` | Cue-Builder v2 mit allen Varianten-Schaltern (Nutzer-Wahl = Default) | Metadaten der Libraries, `data/*` |
| `sound/data/` | `cues_all.json` (v64, 197), `cues_s1..s8.json`, `cues_v2.json` (v83, 230), `amb_v2.json`, `events.json`/`moves2.json`/`motion.npy` (Bewegungs-Ereignisse aus dem Render), ElevenLabs-Prompts | – |
| `render/full_render_sfx.sh` | Gesamtrender 120 fps → tmix 4 → 30 fps, Mix, Mux, Loudness-Ausgabe | `HTML`, `SOUND`, `CUES`, `OUT`, `MIXER` |
| `plates/make_sky.py` | fBm-Wolkenhimmel über eine Plate (golden hour, von unten warm angeleuchtet, weich eingeblendet), EXT = 1100 px | `python3 make_sky.py plate.jpg out.jpg` |
| `3d/skill_label.py` | Cartridge-Label = SKILL.md-Datei als Textur | `TEX_DIR` mit der UV-Basistextur des eigenen Modells, `FONT_MONO`, `FONT_DISPLAY` |

Nicht mitkopiert: Plate, Kling-Clip, Referenz-Kacheln, Modell/Texturen, Fonts, alle Sounds, Renders. `moves2.json`/`motion.npy` stammen aus einer Bewegungsanalyse des Renders; das Skript dazu ist im Projekt nicht gespeichert. Laut README: Bewegungsenergie-Schwelle 2,0, ≥ 6 Frames, Format `[start, end, t_peak, peak]`.

---

## 3. So baust du das nach

```zsh
PB="<library>/playbooks/showcase/director-showcase/code"
P=/pfad/zum/neuen/projekt
```

1. **Brief + Konzept festnageln (vor jedem Bild).** VO zuerst: Text sprechen/generieren, mit Scribe Wortzeiten holen und die Beats **am Ton** nachmessen (Log 07.11.: „Beats am Ton gemessen: Claude 1,90 (Transkript sagte 0,74)“, Stand nach dem Einfügen der Pause). Pausen, die die Bewegung braucht, in die VO schneiden (hier +0,6 s nach „What if"). Ein Carrier-Objekt wählen, das alle Szenen verbindet (hier: Klappe → Cartridge → Datei → Karte → Kommentar).
2. **Design zeigen, nicht beschreiben (L0048).** Pro Look 2–3 echte Renders von Schlüsselszenen. Schriften als Vergleichsbild im Kontext zeigen (hier A Gilroy / B Helvetica Now / C Inter+Marker, gewählt B). Werte in `edit/.director/style.lock.json` sperren.
3. **Renderer aufsetzen.**
   ```zsh
   mkdir -p $P/html && cp -R $PB/html/* $P/html/ && cd $P/html && npm install
   # three.js r170 nach lib/three.module.js, Addons nach lib/addons/ (siehe meta.json needs)
   # Fonts nach fonts/ (project.json), beats.json durch die eigenen Beats ersetzen
   node render.mjs --page index_3d.html --out out/check.mp4 --to 1 --scale 0.25 --verify-seek --force   # Determinismus
   ```
4. **Hook bauen** (`scene.js` als Vorlage): eigene Plate, Himmel dazu mit `python3 $PB/plates/make_sky.py plate.jpg assets/plate.jpg`. Display-Rechteck `D` auf der Plate messen, Wörter in Plate-Koordinaten setzen, jedes schräg und über dem Objekt. Kamera nach TR `director-showcase-sky-tilt-crane`, Übergang nach TR `director-showcase-monitor-zoom-through`: `solveThru(beat − 0,12)` legt die Naht kurz vor das nächste Wort.
5. **Jede Szenengrenze = Fahrt durch ein Objekt.** Für jede Grenze ein TR wählen (Monitor, Megafon, 3D-Dive, Swipe, Flip, LCD-Dive, Sturz, Karten-Dive, vertikaler Whip). Die Regel bei allen: Ausgang endet mit Tempo, Eingang übernimmt die (Log-)Geschwindigkeit und bremst erst danach. Bei 3D → 2D zeichnet dieselbe Funktion die Textur im 3D und das 2D-Vollbild.
6. **Kurz-Vorschau mit Motion Blur, bereichsweise.**
   ```zsh
   ./render_mb.sh out/preview_hook.mp4 0 6.9 index_3d.html 4     # 240 fps x 4 Pässe -> 30 fps
   python3 -W ignore "<library>/tools/check.py" "<library>/transitions/<id>.json" -v   # Kurvenprofil
   ```
   Kontaktbogen neben die Referenz legen (Memory `feedback_showcase_aus_abgenommenen_bausteinen`). Erst zeigen, wenn Kurven und Übergänge sauber sind (`feedback_motion_master_regeln`).
7. **Sound-Palette vor dem Vertonen.** Pro Kategorie (Wort-Tick, Buchstaben-Klick, Whoosh normal, tiefer Whoosh, Impact, Pop, Ambience) Kandidaten neben einen Referenz-Ausschnitt legen und den Kunden wählen lassen. Danach die eigene Library indizieren:
   ```zsh
   cd $P/sound && mkdir -p lib3 && echo '{}' > lib3/_meta.json && echo '{}' > lib3/_quellen.json
   VECTOR_DIR="/pfad/Vector - Designed" python3 $PB/sound/build_lib3.py          # ganzes Pack
   SFX_LIB3=lib3 python3 $PB/sound/add_lib3.py tick_top /pfad/tick.wav          # Einzeldatei
   SFX_LIB3=lib3 python3 $PB/sound/split_hits.py knf "/pfad/Knife Clicks.mp3" 7 # Einzelhits aus Sammeldatei
   ```
8. **Cues schreiben** (Format siehe sound.md §1): pro Wort ein Tick (gleicher Tick pro Block), pro Bewegung ein Whoosh am Spitzentempo, pro Landung ein Impact, große Fahrten tief/dumpf mit lp 1500–2500 Hz. Bewegungs-Zeiten aus dem Code (`window.__sfx`) oder aus `moves2.json` nehmen. Abgelehnte Stellen als Varianten-Schalter wie in `build_cues_v2.py` bauen (`ZOOM=…`, `INTRO=…`) und als EINEN Vergleichsclip vorspielen (L0060).
9. **Mixen** (Ausschnitt oder ganz):
   ```zsh
   SFX_LIB2=lib2 SFX_LIB3=lib3 AMB_DIR=amb AMB_JSON=$PB/sound/data/amb_v2.json VO=vo.mp3 \
     python3 $PB/sound/mix3.py cues.json ../html/out/_FULL_30.mp4 out/mix_0-8.mp4 0 8
   ```
   Für die Abnahme zusätzlich eine Fassung ohne VO liefern (Nutzer hört SFX ab v71 ohne Stimme ab): VO-Datei durch Stille ersetzen oder `vo_gain` sehr klein setzen.
10. **Final** (nur auf ausdrücklichen Wunsch rendern):
    ```zsh
    HTML=$P/html SOUND=$PB/sound CUES=$P/sound/cues.json OUT=$P/final/video.mp4 MIXER=mix3.py \
    SFX_LIB2=… SFX_LIB3=… AMB_DIR=… AMB_JSON=… VO=… bash $PB/render/full_render_sfx.sh
    ```
    Ziel: ~−14 LUFS, Peak ≤ −1,4 dBFS. Die Messung gibt das Skript am Ende aus.

### Prüfschritte
- [ ] Beats am Ton gemessen, nicht nur aus dem Transkript
- [ ] jede Szenengrenze: Geschwindigkeit an der Naht > 0, keine Standbilder (`check.py -v` auf dem TR, Frames ansehen)
- [ ] Kamera nie mit Feder-Sprungantwort; Feder max 2–3 % nach dem Auslaufen
- [ ] schnelle Fahrten mit echtem Motion Blur (Einzelframe ansehen: Blur statt Kopien)
- [ ] Text-Mitte im Render gemessen; Wörter am Objekt schräg + überlappend
- [ ] jedes Wort, jede Bewegung, jede Landung hat einen Sound; keine Riser; kein Sound ohne Ereignis
- [ ] Loudness −14 LUFS ± 0,5, Peak ≤ −1,4 dBFS
- [ ] Marken-UI (Claude-App, Video-Seite), Fremdmodell und Referenz-Kacheln vor jeder Weitergabe ersetzt
