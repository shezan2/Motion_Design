# Hausregeln — Werkzeug-Fallen

Fehler, die still falsch rendern statt zu crashen. Viele weitere gemessene Fallen (ffmpeg, Remotion, Transkription) stehen in `../tools.md`; hier stehen nur die, die dort fehlen.
Format: Falle + Fix → `Prüfen:` → Herkunft (Lesson-IDs).

## ffmpeg / Schnitt
- **`-t` gehört VOR `-i`. Caption-Offsets werden auf echte Segmentlängen (ffprobe) und in ganzen Frames gerechnet, sonst driftet es still bis 0,7 s auf 60 s.**
  Prüfen: Caption-Offsets stammen aus ffprobe der Segmente. — `L0035`
- **Ein neu exportiertes Final nie unter demselben Pfad ablegen: das NLE merkt sich die alte Dauer pro Pfad.** Details: `../tools.md`.
  Prüfen: Jede Revision hat einen neuen Dateinamen. — `L0032`

## Browser-Rendering (Remotion/Chrome)
- **Elemente mit `backdrop-filter`/`filter` in einem per CSS `scale()` vergrößerten Container werden in Ausgangsgröße gerastert und dann hochskaliert, das gibt Treppenkanten. Bei Kamera-Zoom > ~1,3× solche Elemente in Bildschirmkoordinaten zeichnen (Position, Größe, Radius und Schatten mit dem Kamerafaktor multiplizieren).**
  Prüfen: Vollauflösungs-Still im Zoom: runde Glaskanten ohne Treppen. — `L0114`
- **SVG-Blur/Filter immer mit `filterUnits="userSpaceOnUse"` und fester Region. Die Prozent-Region (`objectBoundingBox`) löscht exakt waagrechte oder senkrechte Linien still (bbox-Höhe 0), dann verschwinden flache Münder, Lider und Brauen.**
  Prüfen: Gesichts-Crop jeder Figurenreihe: jeder Mund und beide Augen sind sichtbar. — `L0180`
- **Schriften per FontFace aus Datei laden, nie nur über `fontFamily`, sonst greift still ein Fallback.**
  Prüfen: Keine Familie im Build ohne geladene Datei. — `L0036`

## Blender / 3D
- **3ds-Max-Raummodelle, die als OBJ + FBX geliefert werden, immer aus der FBX importieren: die OBJ verliert Multi-Materialien (alles bekommt Slot 0). Geschlossene Räume brauchen eigenes Licht (Area am Fenster + Außen-HDRI durchs Glas). Fehlende Maps ausklinken statt Magenta.**
  Prüfen: Totale: Fenster durchsichtig, keine Magenta-Flächen. — `L0217`
- **macOS-App-Icons per JXA/NSWorkspace exportieren (`osascript -l JavaScript`, `iconForFile`). Ein Swift-Compiler passt oft nicht zum SDK.**
  Prüfen: Die Icons im Render sind identisch mit dem System. — `L0215`

## Shell
- **zsh: Env-Parameter nie als ungequotete Variable an `env` übergeben (`env $E …`). zsh splittet nicht, alles landet in der ersten Variable, und Tests laufen still mit Defaults. Besser `${=E}` oder `VAR=x cmd`.**
  Prüfen: Parameter im Log ausgeben, bevor Testbilder verglichen werden. — `L0222`

## Messen
- **Whisper-Wortzeiten verschmieren an Pausen um bis zu 1 s. Für Takt und Warp werden Wortanfänge akustisch gemessen (Pegel-Onset).**
  Prüfen: Onset-Tabelle aus dem Pegel, nicht aus dem Transkript. — `L0117, L0141`
- **Pausen bei −45 dB gemessen zählen Atem und Ausklang als Sprache. Für hörbare Pausen bei max − 25 dB messen.**
  Prüfen: Siehe `schnitt-pacing.md`. — `L0118`
