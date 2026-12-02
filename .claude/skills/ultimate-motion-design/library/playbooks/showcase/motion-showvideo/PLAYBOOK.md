# Motion Showvideo – Playbook

**Was es ist:** ein 20-Sekunden-Showcase (16:9, 1920x1080, 30 fps) im Apple-Liquid-Glass-Look (nach ref-seamless-11 / ref-seamless-1, Ende nach motionbyemile). Es verkauft "smoothe Animationen aus Claude". Eine englische VO trägt das Video, dazu Sound-Design, **keine Musik**.

- **Länge:** Final 20,07 s (Composition `MotionShowvideo` 700 f, das Final nutzt die ersten 602 f). VO `vo_v7.wav` 20,054 s.
- **Konzept / Träger:** Ein Glasobjekt geht durch alle Szenen und wechselt dabei seine Form: Notification → Spotlight → Player → Karte mit Regler → Regler-Knopf → Pill → Linse einer Tab-Bar → Iris → Kalender → Kameraleiste → Suchleiste → Claude-Composer. Danach folgen ein Swipe ins echte macOS-Dock und eine Fahrt ins Claude-Icon, aus dem das Handy mit dem Follow-CTA kommt. Fast jeder Szenenwechsel ist ein Morph oder eine Fahrt mit Träger. Harte Schnitte gibt es nur beim Swipe (bei Spitzentempo).
- **Bogen:** Versprechen ("silky smooth animations") → zwei Beispiele (laut / subtil) → was man lernt (3D-Kamera, Transitions, Kinetic Type) → woher (Claude, in Sekunden) → Abgrenzung (kein After Effects, keine Keyframes) → CTA Follow.
- **VO-Text:** "So, you want to make silky smooth animations, just like this, or maybe something a little more subtle? I'm going to show you how to get 3D camera moves, smooth transitions and kinetic type out of Claude in seconds. No After Effects, no keyframes. Just Claude. Follow …"

## Abgenommene Fassung

- **v31**, abgenommen am 17.11.2026 um 11:36 (Nutzer: "ja das passt so"). Der Stand im Log: "S08 Claude-Composer echt, Dock bd11-Bewegung + echter Look, Follow-Ende nach motionbyemile (gedaempft)".
- **Datei:** `Projekte/Motion Showvideo/final/Motion_Showvideo_final.mp4` (1920x1080, 30 fps, 20,07 s, −14,6 LUFS, Peak −1,5 dBFS). Wird nicht mitkopiert.
- **QA** (`final/qa/v01/report.md`): 0 FAIL, 4 WARN.
  - Pixelformat ist yuvj420p und faststart fehlt. Das widerspricht dem Log-Eintrag "yuv420p faststart". Vor einer Weitergabe neu muxen.
  - Weißblitz-Warnungen bei 8,667 / 9,733 / 17,467 s. Das sind Iris, Kalender und der Aufbruch zum weißen Handy, also gewollt.
  - Smooth-Warnungen (Sprünge, Kamera-Überschwinger) bei 8,567 / 11,1 / 12,933 / 17,667 / 17,867 s. Das sind die Swipe-Schnitte und die Pop-ins, also gewollte Spitzentempi.
  - 13 harte Schnitte. Hook bestanden.

## Szenen

Zeiten im Video in Sekunden, aus den Szenen-Startframes über den Warp umgerechnet (S02 Design 94,2, S03 118, S04 208, S05 261,8, S06 302,5, S07 345,7, S08 381,95, S09 440,35, Dive P0−9 = 527,2). Design-Frames werden über `warp_v4.json` auf Video-Frames abgebildet (siehe unten).

| Zeit (s) | Szene | VO | Was man sieht | Technik | Engine | Warum |
|---|---|---|---|---|---|---|
| 0,0–3,3 | S01 | "So, you want to make silky smooth animations" | Glas-Blob wird zur Notification (gemessene NP-Tabelle) und morpht zur Spotlight-Leiste, Text tippt mit Cursor | Morph `spring(f,36,11,0.62)`, Notification 1486x263,5 → Spotlight 1120x116 bei (960,380) | Remotion | Träger ab Frame 0, Apple-UI sofort erkennbar |
| 3,3–4,4 | S02 | "just like this" | Spotlight fällt nach unten weg, darunter liegt der bd1-Player (Homographie-Track), Buchstaben klappen hoch | DROP_DY-Tabelle 0→860 px, deckend bis 5 f vor Schluss | Remotion | "laut"-Beispiel mit gemessener Referenzbewegung |
| 4,1–6,5 | S03 | "or maybe something a little more subtle" | Player dreht 180° und wird zur Milchglas-Karte 1360x600, driftet nach, Regler-Knopf fährt mit Ausholen und Feder, Kamera fährt auf den Knopf | seamCurve (SA 118, Naht 126, tau 7), Drift tau 34, Knopf spring(6,5/0,8), Push 190→208 mit 60 % Restgeschwindigkeit | Remotion | "subtil"-Beispiel; ein Objekt dreht sich und landet |
| 6,5–8,3 | S04 | "I'm going to show you how to get" | Knopf wird Pill "I'm going to", dann Linse einer Tab-Bar, die in EINER Fahrt über die Wörter gleitet | lensAnt 12 px, spring(8/0,76) 540→1380, Hinterkante 1,2 f später | Remotion | eine Fahrt statt Sprung-Stopp |
| 8,3–9,6 | S05 | "3D camera moves" | Linse wird Kreis, Iris öffnet die Kalenderseite, roter Punkt wird "3D" | Iris 118→1500 eInOut 12 f, Kamera x 1380→960, Zoom 1,85→1,38, Rollen −6°→0 | Remotion | Version A abgenommen, 3D-Bühne (B) geparkt |
| 9,6–11,1 | S06 | "smooth transitions" | Kamera-Modus-Leiste, Auswahl gleitet | sel6 spring(9/0,76) | Remotion | |
| 11,1–12,2 | S07 | "and kinetic type" | Swipe, Suchleiste tippt "kinetic type", Buchstaben springen groß heraus | outX/inX-Swipe, Feder 13/0,7, 52→190 px, Stagger 1,3 f | Remotion | |
| 12,2–14,2 | S08 | "out of Claude in seconds" | Suchleiste wird zum dunklen Claude-Composer, Prompt tippt, Senden, Antwort mit Video-Karte | eInOut-Morph 14 f, Composer 1180x184 #2f2f2e | Remotion | echtes Werkzeug statt Metapher |
| 14,2–17,1 | S09/S10 | "No After Effects, no keyframes. Just Claude." | Swipe ins echte macOS-Dock, AE-Icon wird herausgezogen, "Remove", Poof, Lücke schließt sich, Klick auf Claude | tracks_D (bd11), Gauss-Vergrößerung sigma 410, Drag eInOut 12 f, Feder 10/0,82 | Remotion | echtes Systemverhalten |
| 17,1–20,1 | S11 | "Follow …" | Kamera taucht ins Claude-Icon, Ringe brechen auf, 3D-Handy fliegt ein, Instagram-Profil 1:1 mit Pop-ins, Tap auf Follow → Following | Dive 1+1,8p³, Ringe EM_D, PnP-Posen geglättet, ry ×0,45, Lift 55 px | Remotion + three.js | CTA ohne harten Schnitt |

Die einzelnen Bausteine stehen gemessen in `transitions/motion-showvideo-*.json` (15 Dateien). Die verworfenen Stände stehen in `negatives/motion-showvideo-*/case.json` (23 Fälle).

## Zeit-Warp

Die Animation wurde in "Design-Frames" auf eine ältere VO gebaut und danach an `vo_v7` gebunden:
`warp_v4.json` = Stützpunkte [[0,0],[99,75,94,2],[130,2,125,4],[200,55,213,5]] (Video-Frame → Design-Frame, PCHIP). Ab Design 213,5 gilt Video = Design − 12,95. `makeWarp()` in `code/motion/msv-motion.ts` baut die Funktion nach. Alle Frame-Angaben in den Transitions sind Design-Frames.

## Code (`code/`)

```
code/
  remotion/src/projects/motion-showvideo/index.tsx   Komposition (2180 Zeilen, wörtliche Kopie)
  remotion/src/projects/motion-showvideo/mapA.tsx    verworfene Karten-Variante, wird importiert (nötig zum Kompilieren)
  remotion/src/projects/motion-showvideo/warp_v4.json
  remotion/src/replicas/ref-seamless-11/kit.tsx, wtracks.json, tracks_D.json
  remotion/src/replicas/ref-seamless-1/tracks_AB.json
  remotion/src/replicas/motionbyemile/phone3d.tsx, phone3d.json, kit.tsx
  remotion/src/replicas/motionbyemile/index.ts       Shim: nur LINE_A, LINE_W, LW_LEN, fracAtX (wörtlich aus dem Original)
  remotion/public/motionbyemile/assets.json          Stub {} (Original enthält Referenz-Ausschnitte, privat)
  remotion/Root.example.tsx                          Registrierung der Composition
  motion/msv-motion.ts                               reine Bewegungsfunktionen ohne Assets (mit Zeilenverweisen)
  sound/mix2.py                                      Mixer (ffmpeg), Pfade per Env
  sound/cues_final.json                              Cue-Liste des Finals (= cues_v16A.json)
  sound/measure_meta.py                              schreibt _meta.json (dur/onset/peak/peak_db) für eigene SFX
```

**Versionen:** Remotion 4.0.290, React 19.0.0, three 0.171.0, TypeScript 5.5.4. Typecheck mit `resolveJsonModule`: nur TS7016 für `three` und `three/examples/jsm/environments/RoomEnvironment.js`. Abhilfe: `@types/three` installieren oder `declare module`.

## So baust du das nach

1. **Remotion-Projekt anlegen** (4.0.290, React 19, `npm i three@0.171.0 @types/three`). Den Ordner `code/remotion/src` nach `src/` kopieren, die Ordnerstruktur nicht ändern, damit die relativen Imports stimmen. `public/motionbyemile/assets.json` mitkopieren. In `tsconfig` `resolveJsonModule: true` setzen.
2. **Root registrieren** wie in `code/remotion/Root.example.tsx` (`MSV.frames`, `MSV.fps`, 1920x1080).
3. **Private Assets ersetzen.** `index.tsx` lädt per `staticFile`:
   - `ref-seamless-1/AB/SFNS.ttf`: Apple SF Pro. Nicht weitergeben, ersetzen durch Inter / SF auf eigenem Mac.
   - `motion-showvideo/bg_tahoe.jpg`: macOS-Wallpaper.
   - `motion-showvideo/dock/<App>.png` und `dock/AE.png`: App-Icons aus /Applications (Marken).
   - `motion-showvideo/ig/avatar.png`, `thumb.png`: Profilbild und Thumbnail.
   - Im Code stehen auch die Begrüßung "Good morning, Nutzer" und das nachgebaute Instagram-Profil. Beides auf die eigene Marke ändern.
4. **Studio öffnen und ansehen**, bevor gerendert wird (`npx remotion studio`). Erst nach Freigabe rendern: `npx remotion render MotionShowvideo out.mp4 --frames=0-601`.
5. **Neue Szene oder Varianten aus Bausteinen bauen:** die Kurven aus `code/motion/msv-motion.ts` nehmen (seamCurve, pushResidual, swipeOutX/InX, lensEdges, knobFx, dockWidths, iconDiveZoom, smoothPoses …) und die Parameter aus den Transition-JSONs übernehmen. Für Motion-Blur `shutterTs` mit Shutter 0,4 f und 4–24 Unter-Frames verwenden; das sind gestapelte Kopien mit Deckkraft 1/(i+1).
6. **VO schneiden:** Pausen im Satz auf ~0,12 s und am Satzende auf ~0,28 s kürzen, nur in echten Stillen schneiden. Die Schnittliste des Finals (Sekunden im Rohtake 21,63 s) lautet [[3,175,3,32],[4,335,4,565],[6,91,7,31],[12,925,13,16],[15,07,15,185],[17,635,17,81],[18,69,18,99]]. Danach mit `makeWarp` die Design-Frames an die neuen Satzanfänge binden.
7. **Sound:**
   - Eigene SFX in einen Ordner legen und `python3 code/sound/measure_meta.py <sfx-ordner>` ausführen.
   - Dann `SFX_DIR=<sfx-ordner> VO=<vo.wav> python3 code/sound/mix2.py cues.json video.mp4 out.mp4 0 20.07` ausführen.
   - Regeln und Pegel stehen in `sound.md`.
8. **Prüfen am Render:** `tools/check.py` bzw. die QA des Directors (Smooth, Sync, Loudness). Ziel −14 LUFS, Peak ≤ −1 dBFS. Danach yuv420p + faststart muxen.

## Was man nicht mitnehmen kann

- Die Sound-Dateien (Packs "ask ai [sfx]", "50 SFX pack", Vector, Epidemic) sind privat oder ihre Lizenz ist unklar.
- Die SF-Pro-Schrift, das Wallpaper, die App-Icons und die Instagram-Bilder.
- Die Referenz-Ausschnitte von motionbyemile.
- Die Bewegungsdaten (`tracks_AB.json`, `tracks_D.json`, `wtracks.json`, `phone3d.json`) sind eigene Messungen an fremden Videos. Es sind reine Zahlen ohne Bildinhalt, die Quelle wird genannt.
