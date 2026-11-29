<!-- Video-Bibliothek guide · measured from reference videos; source accounts in brackets are citations -->
<!-- Loaded for: Laden bei: 3D-Produkt, Device-UI in 3D, Objekt-Hero, Clay/Build-up, Pixel-Iris, Burn-Transition. -->
# 3D-Produkt-Motion: Wissen + Code-Bibliothek (code lab)

Destilliert aus Frame-für-Frame-Analysen. Pro Referenz liegt ein Breakdown in `breakdowns/`: aesaket, stunn3d, akshit, alle drei als laufende Repliken nachgebaut. Hier stehen die übertragbaren Regeln und wie man den Code benutzt. Neue Referenzen kommen als `breakdowns/<name>.md` dazu. Die Technik wandert in `remotion/src/lib/`, die Kurzregel in diese Datei.

## A. Übertragbare Gesetze (aus allen drei Refs)
1. **Ein Darsteller, eine Bühne.** Ein Produkt bzw. Raum trägt das ganze Video. Neue Information kommt ÜBER dieses Objekt (sein Screen, sein Zubehör, seine Einrichtung), nie als neue Szene.
2. **Bewegung hat immer einen Träger:**
   - Entweder bewegt sich die Kamera und das Objekt ruht (aesaket),
   - oder das Objekt bewegt sich und die Kamera ruht (stunn3d),
   - oder Objekte kommen in einen festen Rahmen (akshit).
   Nie beides gleichzeitig mit voller Kraft.
3. **Ankunft ist ein Ereignis:** Einflug aus der Tiefe (easeOutQuint, 16–24 Frames) mit Taumeln, das abbremst, und Nachschwingen (`wobble`). Belohnt wird die Ankunft mit Licht-Burst, Satelliten-Pop oder Sound-Hit.
4. **Unschärfe ist Regie:**
   - Flache Schärfe zeigt, worauf man schaut (Makro: Schärfe auf EINEM Element).
   - Bewegungsunschärfe verkauft Geschwindigkeit, und zwar immer in Bewegungsrichtung.
   - Zoom-Blur verkauft Tiefe (Dive, Einflug).
   - Ohne diese drei sieht dieselbe Animation nach Software-Demo aus.
5. **Bruch nur einmal:** Jede Ref hat genau eine Stelle, an der hart geschnitten wird: Burn-Holes, Achsensprung-Doppel, Clay→Render. Diese Stelle markiert den Akt-Wechsel und liegt auf einem Audio-Hit.
6. **Klammer/Reim:** Anfang und Ende benutzen dieselbe Form (Iris auf/zu, Einflug am Anfang = Einflug in Akt 3, Loop auf die Footage).
7. **Atemfenster:** maximal 1–2 ruhige Fenster pro Video (leeres Studio vor dem Einflug, Fast-Stillstand nach dem Reveal). Sie sind Absicht und laden die nächste Bewegung auf.
8. **Text entsteht in der Bewegung:** Tippen beginnt, während die Kamera noch fliegt (aesaket f236). Es wird nie auf fertigen Text gewartet.
9. **Kein Glanzfleck auf Screens:** Displays sind selbstleuchtend (MeshBasic, `toneMapped={false}`). Ein Spekularfleck auf UI zerstört den Look (selbst gemessen in der Replik).
10. **Clay braucht Tonwert-Trennung:** Raumhülle dunkler als die Objekte (#8E8E92 gegen #E2E2E2). Sonst verschwinden frontal beleuchtete Objekte vor der gleich grauen Wand (selbst gemessen).

## B. Gemessene Werte (Schnellzugriff)
| Technik | Wert |
|---|---|
| Einflug aus der Tiefe | z −28…−60 → 0, 16–24 f easeOutQuint, 1,5–2 Umdrehungen, Nachschwingen 0,2–0,45 rad ω10–11 ζ0,38–0,4 |
| Dive Ganzkörper → Makro | 6 f, Dolly ×6, Roll −20…−30°, 50 → 70 mm |
| Kamera-Whip zwischen UI-Stationen | 4 f easeInOut, Station 6–12 f |
| Produkt-Flip | 360° um Y in 10 f easeInOut, Inhalt wechselt bei 60 % |
| Satelliten-Pop | Feder ω15 ζ0,42, 2 f Versatz, Start 25 % weiter außen, Abgang easeIn 8 f |
| Flip-to-face (Zubehör stellt sich vor) | −150° → −8° Feder ω9 ζ0,5 |
| Licht-Burst | 13 Strahlen, 0 → 0,95 in 4 f, Rest 0,4, dreht 0,3°/f, screen-blend |
| Pixel-Iris | Raster 24×14 (16:9), auf: t^1,15 über 22–24 f, zu: easeIn 26 f + Dimmen ab +8 f, Ring 1,6 Zellen |
| Burn-Holes | 6 f: 3 f alte Szene in 2 Löchern, 1 f leer, 2 f neue Szene in 1 Loch, Rand orange #FF9A2E glühend |
| Drop-in | Fall t² 8–10 f, Hüpfer 5 % / 7 f, Stauchung 12 %, Versatz 3–6 f, Schwarm 20+ Teile über 22 f |
| Clay → Render | harter Schnitt auf Beat, identischer Ausschnitt, danach Bewegung < 2 (Energie-Skala) |
| Brennweiten | 15–18 mm Raum/Untersicht, 50 mm Hero, 60–70 mm Makro |

## C. Code-Bibliothek: `your Remotion project`
Remotion 4.0.290 + R3F 9 + drei 10 + three 0.171. **Kein npm im Projekt:** `node_modules` ist ein echter Ordner mit einem Symlink pro Paket und eigenem `.cache` (siehe Memory `reference_remotion_projektkopie_fallen`). Rendern immer mit `--gl=angle`. Standbilder: `node tools/stills.mjs <Comp> 10,40,80 0.4`. Kopie des Codes: `<skill>/templates/motion-lab/`.

| Datei | Was | Benutzen für |
|---|---|---|
| `lib/curves.ts` | `spring`, `springF`, `wobble` (Nachschwingen ab 0), `dropLand`, `track` (Keyframe-Spur), `vel`, `noise1`, Easings | jede Zeitkurve, deterministisch |
| `lib/Stage.tsx` | `Stage` (ThreeCanvas + Kamera in **mm** + Licht-Presets `studio`/`sun`/`clay` + PostFX), `useGradientBg` | jede 3D-Szene |
| `lib/PostFX.tsx` | ein Post-Pass: DOF aus Depth-Buffer (`focus`, `aperture`), Zoom-Blur, Richtungs-Blur, Glow, CA, Vignette, Korn | der „gerenderte" Look |
| `lib/Transitions2D.tsx` | `PixelIris`, `BurnHoles`, `LightBurst`, `DirBlur` (anisotroper SVG-Blur, auch über WebGL) | Übergänge und Akzente |
| `lib/Phone3D.tsx` + `lib/screens.ts` | iPhone mit pro Frame gezeichnetem Screen. Screens: Tastenfeld, Anruf, WhatsApp-Chat (Blasen mit Feder, Tippen, Video-Nachricht, Play), Platzhalter-Footage | Device-UI-Stories |
| `lib/Toys.tsx` | prozedurale Bonbon-Formen (Flower, Spiky, Blob, Nut), `Handheld`, `Cartridge` | Satelliten, Objekt-Heroes |
| `lib/BuildUp.tsx` | `ClayCtx` + `Mat` (Clay-Schalter, `shell`), `Drop`, Poster- und CRT-Texturen | Aufbau-Reveals |
| `replicas/*.tsx` | drei vollständige Repliken mit gemessenem Timing | Vorlage zum Umbauen auf eigene Inhalte |

### Rezept: eigenes Device-UI-Reel (F14)
1. Screens als Funktionen `(ctx, w, h) => void` schreiben, Zustand nur aus `frame`.
2. Kamera-Stationen als `KEYS: [frame, {u, v, d, yaw, pitch, roll, mm}, kurve]`.
   - Makro-Abstand bei 70 mm ≈ 0,8–0,95 Einheiten. Bei 0,5 füllt eine Taste das Bild, das war zu nah.
   - Frontal-Ausschnitt, der ein Video im Screen bildfüllend macht: `d = videoHöhe / (2·tan(fov/2))`.
3. Blur aus der Kamera-Geschwindigkeit ableiten (`camAt(f±0.5)`): Rotation → `DirBlur`, Dolly → `zoom`.
4. `PostFX.focus` = Abstand Kamera → Objekt (beim Einflug mitführen, sonst ist das ferne Objekt unscharf).

### Rezept: Objekt-Hero mit Satelliten (F15)
Hero mit `heroAt(f)` bewegen (Einflug + `wobble`). Satelliten über `springF` skalieren, Rotation um die eigene Achse ∝ Frame. `LightBurst` beim Ankommen. Zubehör per `track` und Flip-Feder.

### Rezept: Build-up-Reveal (F16)
Raum mit `Mat shell`. Möbel als `<Drop at=… pos=… dur=…>`, `ClayCtx` bis zum Schnitt-Frame auf `true`. Licht-Preset `clay` → `sun`. Schnitt-Frame = erster Beat-Onset der Musik.

## D. Grenzen der Repliken (ehrlich)
- Footage, Spielszenen und Poster sind prozedurale Platzhalter. Für echte Projekte `OffthreadVideo` bzw. Bilder als Texturen einsetzen.
- Kein Path-Tracing: Transluzenz, weiche GI und Fenster-Lichtflecken sind angenähert. Für akshit-Lichtqualität braucht es Blender/Cycles oder gebackene Lightmaps.
- Die Pixel-Iris rastert den Inhalt selbst nicht (nur Maske, Ring und Fugen). Für echtes Mosaik den Inhalt zusätzlich niedrig aufgelöst rendern.
- Modelle sind aus Primitiven gebaut. Für Hero-Qualität GLB-Modelle über drei `useGLTF` laden (Assets im Projekt `public/`).
