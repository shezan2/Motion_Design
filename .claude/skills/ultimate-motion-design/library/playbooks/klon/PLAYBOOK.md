# Playbook: Klon-Videos

Eine Person ist mehrfach gleichzeitig im Bild: drei Klone nebeneinander, die nacheinander sprechen,
oder zwei Rollen im Dialog. Alles kommt aus EINEM Stativ-Take, in dem die Person nacheinander auf
verschiedenen Plätzen sitzt (jeweils mit eigenem Outfit oder eigener Verkleidung).

Vorbilder: zwei eigene Projekte (3 Klone, 35,6 s; 2 Rollen, 25,2 s).
Code: `code/` (Python 3 + ffmpeg, numpy/PIL/scipy, optional rembg). Beispiel-Config: `klon.example.json`.

---

## 1. Intake-Fragen an den Kunden

1. **Format:** mehrere Klone nebeneinander, die reihum sprechen (Runden, Eskalation, Level 1 bis 3)?
   Oder ein Dialog zwischen zwei Rollen? Wie viele Klone?
2. **Sprechreihenfolge:** wer fängt an, wer hat die Pointe oder den CTA? (Klon: rechts → mitte → links,
   der Profi links spricht zuletzt.)
3. **Lieferumfang:** nur Schnitt (Rawcut) oder mit Grafik (Hook, Labels/Badges, Captions,
   Kommentar-CTA)? „Im Stil von X schneiden“ heißt **nur Schnitt**. Grafik gibt es nur, wenn der Kunde sie ausdrücklich bestellt.
4. **Blickkontakt:** sollen die Klone sich ansehen? Dann muss beim Dreh pro Platz in BEIDE
   Richtungen geschaut werden (siehe 2.). Nachträglich lässt sich das nicht reparieren.
5. **Framing:** Originalgröße oder Zoom? Gibt es eine Referenz (z. B. eigener CapCut-Versuch), deren
   Ausschnitt übernommen werden soll? Dann wird der Ausschnitt an der Referenz gemessen und nicht geschätzt.
6. **Ton:** Stimme 1:1 oder normalisiert (−14 LUFS)? Musik/SFX ja oder nein?
7. **Rollen-Zuordnung bei Werten:** wenn Labels Zahlen tragen (Level, €), muss die Zahl dem Ton
   folgen. Diktierte Werte gegen das Gesagte prüfen und bei Widerspruch nachfragen.
8. Gibt es einen Rohtake mit Leerbild (niemand im Bild)? Den braucht man als Clean Plate.

---

## 2. Aufnahme-Anforderungen (Drehliste für den Kunden)

| Punkt | Warum |
|---|---|
| **Stativ, über den ganzen Take nicht anfassen**, kein Bildstabilisator / keine Auto-Reframe-Funktion | Spalten-Composite setzt pixelgenau dasselbe Bild voraus. Der Klon-Take stand 672 s pixelgenau still. |
| **Belichtung, Weißabgleich und Fokus fest** (AE/AF-Lock) | sonst Helligkeitssprung an der Naht. Im Vorbild-Take lagen rund 4 % zwischen den Hälften. |
| Licht möglichst konstant (Fenster, Tageszeit), Take nicht über Stunden strecken | Fensterlicht driftet über 11 min. Background-Diff wird dadurch unbrauchbar, und die Naht verändert sich. |
| **Sitzplätze horizontal getrennt**, zwischen zwei Plätzen ein freier Streifen (Couch-Zwischenraum, ca. 50 bis 70 px im 1080er Raster) | dort liegt die Naht. Knie, Füße, Hände und Laptop dürfen die Naht nicht queren. |
| Pro Platz ein klar unterscheidbares Outfit (Cap, Brille, Hose) | das Publikum muss die Klone auseinanderhalten können, und man selbst erkennt den Take im Material. |
| **Blickrichtung pro Platz in BEIDE Richtungen** filmen (zum linken und zum rechten Nachbarn) plus in die Kamera | Im Klon-Take schaute er nie nach rechts. Der linke Klon konnte deshalb niemanden ansehen. |
| Beim Zuhören 10 bis 20 s still sitzen, zum Partner schauen, **kein Handy, keine Handschuhe ausziehen, kein Runterbeugen** | Zuhör-Material ist die Hälfte des Bildes. Unruhiges Zuhör-Material ist der häufigste Grund für Umbauten. |
| Nicht vom Bildschirm ablesen (oder Bildschirm hinter die Kamera) | erste Anläufe am Schreibtisch sind fast immer abgelesen und damit unbrauchbar |
| 5 s **Leerbild** am Anfang oder Ende (niemand im Bild) | Clean Plate für Matting und Diagnose |
| Ton: ein Mikro an fester Position. Bei Ansteckmikro die Position pro Platz gleich halten | Raumton muss zwischen den Plätzen gleich klingen, sonst hört man die Schnitte |
| Hochkant 4K, wenn ein Zoom geplant ist | Zoom-Reserve. 120 % war beim Klon fast das Maximum. |

---

## 3. Entscheidungsbaum: welche Variante?

```
Kamera über den Take bewegt? (check_tripod.py)
├─ ja  → neu drehen. Ausrichten pro Take ist hier NICHT abgedeckt (Lücke).
└─ nein
   └─ Überschneiden sich die Personen-Bereiche horizontal (inkl. Gesten, Füße, Gegenstände)?
      ├─ nein → Spalten-Composite ohne Matting (Kissen-Dellen und Schatten bleiben echt, keine Halos)
      │   ├─ mehrere Klone sprechen reihum         → Variante A: Spalten (N Spuren)
      │   └─ zwei Rollen reden miteinander         → Variante B: Rollen-Dialog (gleiche Engine,
      │                                               Spurwechsel exakt am Sprechbeginn des ANDEREN,
      │                                               Einwürfe per out_start / continue_prev)
      ├─ nur kurz (Arm über der Naht, ein Segment)  → Naht verschieben / feather breiter;
      │                                               sonst Variante C nur mit region für diese Stelle
      └─ dauerhaft (sitzt vor/hinter dem anderen)  → Variante C: Matting
          ├─ Clean Plate vorhanden, Licht stabil   → method "plate" (schnell, ohne Modell)
          └─ sonst                                  → method "rembg" (u2net_human_seg, langsam)
Danach:
  sichtbare Naht im fertigen Bild?      → fix_seam.py (zeilenweiser Sprungausgleich)
  Blickkontakt gefordert, aber nicht gedreht? → Teilfix: Zuhören = Kamera-Blick (Ping-Pong
                                          aus kurzen Kamera-Fenstern). Ganzes Bild oder einzelne
                                          Bänder zu spiegeln hilft nicht (siehe Fallen).
```

A und B laufen über dieselben Werkzeuge. Der Unterschied liegt nur in `klon.json`: der Reihenfolge
der Beats, den `jumps` und den Einwürfen.

---

## 4. Ablauf Schritt für Schritt

```zsh
K="<library>/playbooks/klon/code"
P=/pfad/zum/projekt   # dort liegen klon.json und material/
```

### 4.1 Material sichten (VOR jedem Plan)
```zsh
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate:stream_side_data=rotation -of default=nw=1 $P/material/rohtake.mov
```
- `rotation=-90` bedeutet: 3840x2160 kodiert ergibt 2160x3840 hochkant. `klon_lib.probe()` rechnet das um.
  Crop und Nähte immer in **angezeigten** Pixeln angeben.
- Übersichts-Kontaktbogen über den ganzen Take, seitenverhältnistreu (nie fester `scale=W:H`):
  `python3 $K/contact_sheet.py free $P/material/rohtake.mov $P/build/uebersicht.jpg --range 0 672 --every 5 --tile 120`
- Aufschreiben, welcher Platz/Outfit in welchem Quellbereich sitzt → `bands[].take`.

### 4.2 Stativ prüfen
```zsh
python3 $K/check_tripod.py $P/material/rohtake.mov --step 20 --region 0 0 2160 600
```
Region = Bereich, in dem NIEMAND sitzt (Wand/Decke). `max Verschiebung < 0.5 px` → ok (Exit 0), sonst Exit 3.

### 4.3 Belegung und Nähte messen
- Pro Platz die x-Ausdehnung der Person bestimmen, auch Knie, Füße und Gegenstände. Grundlage sind
  Kontaktbögen der Bandbereiche, ein Background-Diff über lange Takes taugt dafür nicht.
- Naht in die Mitte der freien Zone legen. Feather 18 bis 22 px im 1800er oder 1080er Raster,
  im Dialog mit breiter Couch-Lücke bis 55 px.
- Gegenstände im Band des anderen verschwinden. Das kann gewollt sein: der Laptop fiel im Vorbild-Take in
  die Spur des Verkleideten und war im Ergebnis weg.

### 4.4 Framing und Zoom-Budget (falls Zoom)
- Belegte Breite messen. Beim Klon belegten die drei nur x 115–940 von 1080, also blieben bei 120 % ca. 40 px pro Seite.
  Den Ausschnitt **auf die Personen** zentrieren, nicht auf die Bildmitte.
- Gibt es eine Referenz, Scale und Offset per Brute-Force messen (mean-abs-diff auf 216x384
  Graustufen). Beim Klon kam derselbe Zoom heraus wie geschätzt, aber **unten** beschnitten statt oben.
  Davon hängt ab, ob oben Platz für Hook und Labels bleibt.
- `crop` und `work_size` direkt aus dem Original ziehen, nie einen 1080er Proxy hochskalieren.
  Wenn ein Zoom-out-Hook kommt, ist `work_size` die Crop-Größe (z. B. 1800x3200). Die Nähte geben
  dann Pixel in diesem Raster an.

### 4.5 Beats wählen
- Transkript (Scribe) plus Hüllkurve:
  `python3 $K/envelope.py $P/material/rohtake.mov $P/build/speech.json` (Schwelle = Rauschboden + 15 dB, `--threshold` überschreibt sie)
- Pro Beat den besten Anlauf am **Ton** schneiden, nicht am Transkript. Scribe verschluckt Pausen
  und verschmilzt Anläufe. Bei Wiederholungen erzeugt es Duplikat-Blöcke mit Null-Längen-Wörtern.
- **Blick pro Kandidat prüfen** (Gesichtsausschnitt alle 0,35 s, ein Blatt pro Beat):
  `python3 $K/contact_sheet.py free SRC out.jpg --range A B --crop x y w h`
  Raus fliegt nur, was ABGELESEN ist oder durchgehend im Profil läuft. Ein kurzer Blick zur Seite bleibt drin.
  Die Kopfrichtung allein beweist nichts, die Augenhöhe zählt (Augenausschnitt ca. 220x150).
- Antwortpause `gap_s` 0,22 bis 0,30 s, vor einer Pointe oder dem CTA 0,40 s.

### 4.6 `klon.json` schreiben
Vorlage `klon.example.json`. Felder siehe Abschnitt 7.

### 4.7 Planen und Konflikte lösen
```zsh
python3 $K/plan_timeline.py $P/klon.json      # Exit 2 = KONFLIKT/PROBLEM
```
- **KONFLIKT** heißt: eine Spur läuft beim Zuhören in einen anderen Sprechbereich derselben Person
  (Lippen bewegen sich ohne Ton) oder aus ihrem `take` hinaus (leerer Platz).
- Lösung: `jumps`-Eintrag mit `at_beat` = **Beat des ANDEREN**. Genau dann wird umgeschnitten,
  dorthin geht der Blick des Zuschauers. Nicht am Satzende umschneiden.
- Zuhör-Quelle **am Bild aussuchen**, nicht nur „numerisch still“. Handy, Handschuhe, Runterbeugen
  oder Blick weg fallen raus. Mehrere kurze Fenster mit Blick zum Partner sind besser als ein langes unruhiges.
- Wenige Segmente sind das Ziel: Idle läuft nach dem eigenen Beat einfach im Rohtake weiter
  (4 bis 6 statt 9 Segmente, kaum Posensprünge).
- Kurze saubere Fenster lassen sich als `"mode": "pingpong"` mit `win_end` beliebig strecken (vorwärts/rückwärts
  ohne doppelten Umkehr-Frame).
- Dialog-Extras: `continue_prev: true`, wenn dieselbe Rolle im Rohtake durchgehend zwei Sätze sagt
  (dann kein Schnitt in ihrer Spur), `out_start`, um einen Einwurf mittig in diese Pause zu setzen.

### 4.8 Rendern
```zsh
python3 $K/render_composite.py $P/klon.json             # masks,bands,comp,audio,mux
python3 $K/render_composite.py $P/klon.json --only comp,mux   # nach Naht-Änderung
```
Ergebnis: `build/bands/<id>.mp4` (jede Spur frame-exakt), `build/composite.mp4` (ohne Ton,
work_size), `build/audio.wav`, `output` (output_size, AAC 256k). Das Skript bricht ab, wenn Frame-Zahl
oder Tonlänge nicht stimmen.

### 4.9 Prüfen (Pflicht, siehe 5.)
```zsh
python3 $K/check_flash.py $P/klon.json                  # Exit 4 = Flash-Verdacht
python3 $K/contact_sheet.py segments $P/klon.json       # ein Blatt pro Spur-Segment
python3 $K/contact_sheet.py jumps $P/klon.json          # 3 Frames vor/nach jedem Spur-Schnitt
```
Danach das fertige Video neu transkribieren. Der Dialog muss vollständig und in der richtigen Reihenfolge da sein.

### 4.10 Optional
- **Naht sichtbar:** `python3 $K/fix_seam.py IN.mp4 OUT.mp4 --seam 541 --radius 70` (mehrfach `--seam`).
  Funktioniert auch auf einem fremden fertigen Schnitt (der Kunde schneidet selbst und will nur die Kante weg).
  `--fix-col0` repariert eine dunkle 1-px-Spalte am linken Rand eines Exports.
- **Zoom-out-Hook:** `zoom_hook` in klon.json, dann `python3 $K/zoom_hook.py $P/klon.json` → `<output>_hook.mp4`.
  Klon-Werte: 27 Frames, z0 1,18, Zentrum = Bildmitte, reine Skalierung. Bei kleiner Amplitude
  die Bewegung länger laufen lassen, sonst ruckt es.
- **Matting (Variante C):** `matte` + `clean_plate` in klon.json, nach `render_composite.py`:
  `python3 $K/matte_overlay.py $P/klon.json && python3 $K/render_composite.py $P/klon.json --only mux`

### 4.11 Grafik (nur auf Bestellung) und Abnahme
- Remotion lädt `composite.mp4` (ohne Text) als `OffthreadVideo muted`, dazu `<Audio>` mit dem Ton.
  Captions, Hook, Badges und CTA sind Components (siehe Caption- und CTA-Playbooks). Fonts per `FontFace` laden.
- Badges auf **gemessene** Kopfmitten setzen (Dunkelpixel-Analyse im Kopfband). Die Schätzung lag beim Klon
  100 px daneben. Badges gestaffelt in Sprechreihenfolge einblenden, erst nach einem Zoom-out.
- Captions dorthin, wo weiße Schrift trägt (Klon: y 1180 bis 1440). Hände und Gesichter nicht verdecken, die IG-Deadzone ab ca. 1550 freihalten.
- Vor dem finalen Render die Vorschau in Remotion Studio abnehmen lassen. Nur rendern, wenn der Kunde es verlangt.

---

## 5. Prüfschritte (Checkliste)

- [ ] Rotation geprüft, Crop und Nähte in angezeigten Pixeln
- [ ] Stativ: `check_tripod.py` Exit 0
- [ ] Jeder Beat: Blick-Kontaktbogen (nicht abgelesen), Schnittpunkt am Ton
- [ ] `plan_timeline.py` Exit 0 (keine Zuhör-Konflikte, keine Spur außerhalb ihres Takes)
- [ ] Zuhör-Segmente **angesehen** (`contact_sheet.py segments`): kein Handy, keine Lippenbewegung,
      Blick Richtung Sprecher oder Kamera
- [ ] Spur-Schnitte (`contact_sheet.py jumps`): keine Posensprünge, Uhr/Hand wechselt nicht die Seite
- [ ] `check_flash.py` Exit 0. Kontaktbögen mit 2 bis 3 fps zeigen keine 1-2-Frame-Flashes, deshalb ist dieser Check Pflicht.
- [ ] Naht im Vollbild unsichtbar, auch auf der Couch und nicht nur auf der Wand. `Std über Zeit` klein (Klon ca. 3/255)
- [ ] Frame-Zahl = Zeitachse, Tonlänge = Bildlänge (das Skript bricht sonst ab)
- [ ] Lippen sitzen: an 2 bis 3 Beats frameweise ansehen
- [ ] Ton-Peak unter 1,0, keine Klicks an Segmentgrenzen (6-ms-Fades)
- [ ] Neu-Transkript: Dialog vollständig, Reihenfolge stimmt
- [ ] Blickrichtung im Gespräch plausibel (wer schaut wen an, wenn wer spricht)

---

## 6. Fallen (Ursache → Lösung)

| Symptom | Ursache | Lösung |
|---|---|---|
| Ton läuft nach einigen Segmenten aus dem Bild | `-t <dauer>` pro Segment rundet auf ganze Frames auf, nach 25 Segmenten ca. 5 Frames Drift | Zeitachse komplett in **Frames**, `-frames:v N` pro Segment. Der Ton wird sample-genau mit `atrim=end_sample` + `apad` geschnitten. |
| Spur wechselt einen Frame zu spät | Band-Grenzen in Sekunden statt Frames verglichen | immer `fr(t)` vergleichen (`klon_lib.fr`) |
| „Klon flackert auf“: 1–2 Frames leere Couch an Schnitten | Eingang mit `-ss` startet bei PTS > 0, `overlay`/`maskedmerge` gibt so lange nur die Basis aus | `setpts=PTS-STARTPTS` reicht nicht immer, siehe nächste Zeile |
| Bild 1–3 Frames gegen den Ton, Mund öffnet zu spät (im Selbsttest gemessen) | `maskedmerge` synchronisiert über Zeitstempel. Eine Maske als `-loop 1`-PNG läuft mit 25 fps, eine FFV1-Maske in MKV hat Zeitbasis 1/1000 → framesync dupliziert Frames | **alle** Eingänge `settb=1001/30000,setpts=N` (gemeinsame Zeitbasis, PTS = Frame-Nummer). Ist in `render_composite.py` und `matte_overlay.py` eingebaut |
| Lippen bewegen sich beim Zuhören ohne Ton | Spur läuft nach dem eigenen Beat in den nächsten Anlauf derselben Person | `plan_timeline.py` meldet KONFLIKT. `jumps` am Sprechbeginn des ANDEREN setzen |
| „stilles“ Zuhör-Material ist trotzdem unbrauchbar (Handy, Handschuhe, Runterbeugen) | Hüllkurve und Bewegungsmaß sehen das nicht | Zuhör-Fenster am Bild wählen (Streifen/Kontaktbogen), mehrere kurze Fenster zusammensetzen |
| Linker Klon kann niemanden ansehen | Beim Dreh nie zur anderen Seite geschaut | Beim Dreh beide Richtungen filmen. Nachträglich nur Teilfix (Zuhören = Kamera, Ping-Pong). Ganzes Bild spiegeln dreht das Problem nur um. Ein einzelnes Band spiegeln kippt den Hintergrund. Nur die Person zu spiegeln lässt Schatten wandern, und Hand und Uhr wechseln die Seite |
| Kopf zeigt zum Partner, Augen schauen auf den Laptop | Kopfrichtung ≠ Blick | Augenausschnitt prüfen |
| Naht sichtbar trotz Feather | Belichtung oder Farbe unterschiedlich, Polster unterschiedlich eingedrückt | `fix_seam.py` (zeilenweise). Ein reiner Gain-Abgleich half nur auf der Wand, nicht auf der Couch |
| In Naht 2 schimmert ein dritter Klon durch | Maske k war rechts ihrer Naht nicht durchgehend 1 | die Masken in `render_composite.py` sind rechts der Naht immer 255, die Nähte müssen sortiert sein |
| Personen-Vermessung per Background-Diff liefert Unsinn | Licht driftet und Gegenstände werden verschoben (11-min-Take) | Bandgrenzen am gerenderten Composite visuell prüfen |
| Captions mit Doppel-Wörtern oder Blitzwörtern | Scribe-Duplikat-Blöcke mit Null-Längen-Wörtern | Wörter < 50 ms und direkte Text-Dubletten filtern |
| Kontaktbogen zeigt eine weite Totale, das Material ist aber hochkant | ffprobe meldet die kodierten Maße, und fester `scale=W:H` quetscht das Bild | `probe()` nutzen, Bögen seitenverhältnistreu bauen |
| Batch-Schleife baut doppelt oder überspringt | ffmpeg frisst stdin in `while read` | alle Aufrufe mit `stdin=DEVNULL` (eingebaut), in Shell-Schleifen `< /dev/null` |
| Ende des Tons fehlt nach Normalisierung | `loudnorm` kürzt das Ende still | 5 s Polster und danach exakt trimmen (eingebaut) |
| Zoom-out unscharf | Startcrop aus 1080er Proxy hochskaliert (2,2x) | Composite in Crop-Auflösung halten (1800x3200 → 1,3x bzw. Downscale) |
| Hook-Text liegt im Startframe auf dem Gesicht | Zoom-Zentrum = Kopfmitte | Zentrum tiefer legen oder aus der Bildmitte zoomen |
| Knie beim Zoom angeschnitten | Ausschnitt auf die Bildmitte statt auf die Personen zentriert | Belegung messen, Ausschnitt auf die Personen legen |
| PIL: „invalid pixel size“ bei Emoji | Apple Color Emoji öffnet nur bei 160/96/48 px | mit 160 rendern, danach skalieren |
| Pfeil als Tofu-Kästchen | ITC Garamond hat kein `→` | Pfeil zeichnen (Linie + 2 Schenkel / SVG) |
| Nachbau eines Kunden-Schnitts weicht ab | Kunde hat Speed-Änderungen drin, Frame-Matching fittet nicht linear (bis 0,5 s) | nicht nachbauen. Seinen Export nur nachbessern (`fix_seam.py`) |

---

## 7. `klon.json` – Felder

| Feld | Bedeutung |
|---|---|
| `source` | Rohtake (relativ zur JSON) |
| `fps` | `null` = aus der Quelle. Als String `"30000/1001"` möglich |
| `crop` | `[w,h,x,y]` in angezeigten Quellpixeln oder `null` |
| `work_size` | Composite-Raster `[W,H]`. Nähte, head_box und zoom_hook-Zentrum beziehen sich darauf |
| `output_size` | Auslieferung (Downscale beim Mux) |
| `bands[]` | von links nach rechts: `id`, `take [a,b]`, optional `head_box [x,y,w,h]`, `speech [[a,b],…]` |
| `seams[]` | `x`, `feather`. Anzahl = Anzahl bands − 1 |
| `head_s`, `tail_s`, `gap_s` | Vorlauf, Nachlauf, Standard-Antwortpause |
| `beats[]` | `band`, `src [a,b]`, `gap_after`, `text`. Optional `out_start`, `continue_prev` |
| `jumps[]` | `band`, `at_beat` / `at_s` / `at_frame`, `src`, optional `mode: pingpong` + `win_end`, `note` |
| `speech_file` | Ausgabe von `envelope.py` (Sprechbereiche, wird pro Band auf `take` gefiltert) |
| `audio` | `fade_ms`, `loudnorm` (z. B. `"I=-14:TP=-1.5:LRA=11"`) oder weglassen. Für externen Ton `audio_source` + `audio_offset_s` (Top-Level) |
| `zoom_hook` | `frames`, `z0`, `center` |
| `matte`, `clean_plate` | Variante C |

Die Pipeline schreibt `build/timeline.json` mit fps, nframes, beats (Frames), tracks (Segmente pro
Spur: `f [a,b]`, `src`, `kind lead/talk/listen`, `mode run/pingpong`), audio (Stücke vom Sprecher,
Pause = Raumton-Vorlauf des folgenden Beats), conflicts und problems.

---

## 8. Selbsttest (ohne Kundenmaterial)

```zsh
python3 "<library>/playbooks/klon/code/selftest.py" \
  <scratch>/klon_test
#  --skip-rembg   überspringt den rembg-Lauftest
```
`make_test_material.py` erzeugt einen synthetischen Stativ-Take (540x960 @ 29,97, 62 s): Die „Person“
sitzt nacheinander an drei Plätzen. In den Sprechfenstern flackert der Mund, und es läuft ein Sinus
mit eigener Frequenz pro Platz. Dazu kommen Lichtdrift und ein Leerbild. Der Test prüft Rotation, Stativ, Hüllkurve,
Konflikt-Erkennung (mit und ohne jumps), Spalten-Composite mit 3 Spuren und Ping-Pong, den Rollen-Dialog mit 2 Spuren und
continue_prev, die **frame-genaue Lippen/Ton-Synchronität und die richtige Spur pro Beat**, reine Spalten,
den Flash-Check samt eingebautem 2-Frame-Flash als Gegenprobe, Kontaktbögen, Seam-Fix, Zoom-Hook,
Matte per Clean Plate und rembg auf Lauffähigkeit. Laufzeit ca. 3 min. Stand 2026-10-28: alle Checks grün.

---

## 9. Offene Lücken

- **Matting ist nur technisch getestet.** `plate` lief auf synthetischem Material, `rembg` nur
  3 Frames ohne Menschen im Bild. Echte Überlappung mit Haaren, Schatten und Halos ist ungetestet.
  Schwelle, dilate und feather müssen am ersten echten Projekt eingestellt werden.
- Wackelt die Kamera, fehlt eine Ausrichtung pro Take (Stabilisierung oder Align).
- Überlappt nur ein Teil eines Segments, ist eine animierte Naht oder Maske nur über `region` grob möglich.
  Es gibt keine Keyframes.
- Kopfmitten für Badges werden nicht automatisch gemessen (Dunkelpixel-Analyse). Die Remotion-Grafik
  für Hook, Badges und Kommentar-CTA aus dem Klon-Projekt ist kundenspezifisch und hier nicht als Werkzeug übernommen.
- Die Referenz-Framing-Suche (Brute-Force Scale/Offset) ist nur beschrieben, nicht als Skript vorhanden.
- `check_flash.py` ist auf synthetischem Material kalibriert (`--min-jump 2.0`). Auf echtem Material
  sollte man die ersten Läufe gegen die Kontaktbögen halten.
