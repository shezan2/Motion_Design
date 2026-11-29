<!-- Video-Bibliothek guide · measured from reference videos; source accounts in brackets are citations -->
<!-- Reference breakdown, measured 2026-10-27 (source video not shipped). -->
# aesaket — „Die Kamera lebt auf dem Screen" (iPhone-UI in 3D)

**Datei:** 1080x1920, 30 fps, 321 Frames (10,7 s), Audio vorhanden.
**Familie:** F14 (siehe `motion-library.md`).
**Replik als Code:** `remotion/src/replicas/Aesaket.tsx`, Kopie in `templates/motion-lab/`.

## Kern in einem Satz
Ein einziges iPhone ist der Darsteller. Die Kamera fliegt wie eine Makro-Drohne über das Display von UI-Element zu UI-Element: Taste, Anruf, Chatblase, Video. Jede Station hat eine schräge Dutch-Angle-Ansicht mit flacher Schärfe. Zwischen den Stationen liegen Whips mit Bewegungsunschärfe. Das Video im Chat ist zugleich die „echte" Footage. Rein und raus geht es durch das Display, und das Ende loopt auf den Anfang der Footage.

## Gemessene Timeline (Frame @30 → Sekunde)
| Frames | s | Was passiert | Technik |
|---|---|---|---|
| 0–22 | 0–0,73 | Handy kommt winzig aus der Tiefe, dreht sich ~2 volle Umdrehungen um Y und landet frontal bei ~45 % Bildhöhe | Einflug easeOutQuint, Rotation bremst auf 0, Nachschwingen ~0,25 rad |
| 22–28 | 0,73–0,93 | Dive in 6 Frames vom Ganzkörper auf die Taste „8" | Dolly ×6, Roll −26°, Pitch −38°, Tele 70 mm |
| 28–58 | 0,93–1,93 | Tasten 8 → 0 → 1. Jede Taste blitzt hellgrau (1 Frame an, ~7 aus), dazwischen ein Whip von 4 Frames | Kamera-Whip mit Richtungs-Blur, Station 6–8 Frames mit Mikro-Drift |
| 58–70 | 1,93–2,33 | Pull auf das ganze Tastenfeld, Anruftaste wird gedrückt (grün → hell türkis) | easeOut-Pull, Taste färbt sich über 3 Frames |
| 70–84 | 2,33–2,8 | Das Handy flippt einmal um Y (Schmiere aus Gehäusefarbe), Rückkehr frontal mit dem Anruf-Screen | 10 Frames easeInOut, Rest-Wobble |
| 84–91 | 2,8–3,03 | Nahaufnahme oben am Anruf-Screen (Name/Timer scharf, Rest unscharf) | Push 1,05 → 0,85 |
| 91–96 | 3,03–3,2 | **Burn-Holes:** harter Schnitt auf Schwarz, 2 runde Brandlöcher mit orange glühendem, ausgefranstem Rand zeigen das ALTE Bild. 1 Frame leer, dann 1 Loch mit dem NEUEN Bild | 6 Frames gesamt, Audio-Hit bei 3,29 s |
| 97–120 | 3,23–4,0 | Footage (Bahnsteig, Vorwärtsfahrt) im Vollbild, startet leicht unscharf | Weichzeichnung 6 → 0 px über 6 Frames |
| 120–140 | 4,0–4,67 | Rauszoom: Die Footage war das Video in einem WhatsApp-Chat. Die Kamera zieht zurück und dreht dabei in die Schräge | Video füllt bei f120 exakt das Bild (Abstand aus FOV berechnet) |
| 140–190 | 4,67–6,33 | Kamera kriecht sehr flach über den Chat (Pitch −50°, Roll −20 bis −28°). „INSANE" tippt sich, Blasen „tysm Brother!!!!" (f160) und „Appreciate it....." (f176) schieben von unten ein | Bubble-Spring ω14 ζ0,5, Mikro-Whip bei f166–170 |
| 188–196 | 6,27–6,53 | Das Handy fliegt rechts raus (Rotation + Translation, türkise Schmiere) | easeIn 8 Frames, Richtungs-Blur |
| 196–236 | 6,53–7,87 | Neues Handy (Chat „Random friend") fliegt taumelnd aus der Tiefe ein, wie in Akt 1 | Wiederholung der Eröffnungsfigur = Reim |
| 236–246 | 7,87–8,2 | Dive mit Radial-Zoom-Blur auf die Blase oben, Text „FOLLOW AND DM ME IPHONE" tippt sich während des Dives | Zoom-Blur 0,15–0,2 |
| 246–282 | 8,2–9,4 | Kriechen über der CTA-Blase, flach, mit Roll | Drift, nie Stillstand |
| 282–306 | 9,4–10,2 | Schwenk hinunter zum Video mit Play-Button, frontal ausrichten, Push durch das Video | Push in 6 Frames easeIn |
| 306–321 | 10,2–10,7 | Footage im Vollbild = Anfang von Akt 2 → Loop | Loop-Ende |

**Bewegungsenergie** (mittlere Frame-Differenz pro 0,5 s): 2,5 · 10,8 · 15,8 · 13,8 · 20,9 · 10,3 · 20,7 · 13 · 12 · 12 · 13 · 17 · 16,5 · 9,3 · **2,3** · 10,7 · 8 · 14 · 11 · 7 · 12. Nur ein einziges halbes Sekundenfenster ist ruhig: das kleine Handy in der Ferne bei 7 s. Ein Hard Cut zählt nur beim Burn (f91/f97).
**Audio-Onsets (s):** 0,41 / 0,53 (Einflug-Swoosh), 2,29 / 2,74 (Anruf / Flip), 3,29 / 3,59 (Burn / Footage), 5,31 / 5,86 (Blasen-Pops), 7,16 / 7,38 (Whip raus / Einflug).

## Stil
- **Hintergrund:** Flieder-Radialverlauf, Mitte #EBC2F2, Rand #9C78AE. Kein Boden und keine Schatten: Das Produkt schwebt im Farbraum, der Verlauf bleibt auch bei Dives sichtbar.
- **Gehäuse:** dunkles Petrol (#1E3A3B), metallisch, glänzend. Der Gehäuse-Rand ist das einzige Licht-Element (Kantenreflexe).
- **Licht:** weiches Studio-Key oben links und ein Rim. Kein harter Glanz auf dem Display, das Display leuchtet selbst (emissiv). Ein weißer Glanzfleck auf dem Screen zerstört den Look.
- **Optik:** 50 mm für das Ganzkörper-Bild, 60–70 mm für Makro. Sehr flache Schärfe im Makro: Die Schärfeebene liegt auf EINER Taste oder Zeile, Vorder- und Hintergrund zerfließen. Leichtes Korn und leichte Vignette.
- **Komposition:** In Makro-Einstellungen ist das Display IMMER schräg (Dutch 20–30° Roll, 35–55° Pitch). Frontal ist das Display nur im Ganzkörper-Bild und genau dann, wenn die Kamera durch ein Video „durchgeht".

## Übergänge und Morphs
1. **Dive auf UI-Element** (6 Frames, Dolly-Faktor ~6): Wechsel Ganzkörper → Makro ohne Schnitt.
2. **Kamera-Whip zwischen Stationen** (4 Frames): Richtungs-Blur entlang der Bewegung, Stationen liegen 6–12 Frames auseinander.
3. **Produkt-Flip** (10 Frames, 360° um Y): Inhaltswechsel (Tastenfeld → Anruf) passiert, während die Rückseite zu sehen ist.
4. **Burn-Holes** (6 Frames): Der einzige Bruch. Er markiert den Wechsel von UI zu „echter Welt".
5. **Screen-Portal rein/raus:** Ein Video im Screen wird zum Vollbild und umgekehrt. Bedingung: Video-Rechteck und Bildausschnitt sind im Übergangsframe deckungsgleich.
6. **Whip raus + Einflug aus der Tiefe:** Szenenwechsel durch Austausch des Produkts. Der neue Inhalt kommt mit derselben Figur wie am Anfang.
7. **Tippen während der Kamerafahrt:** Text erscheint, während die Kamera noch fliegt. Es wird nie auf fertigen Text gewartet.

## Warum es teuer wirkt
- Die Kamera hat **immer** eine Absicht: Jede Station zeigt genau ein Element, und die Schärfe sitzt darauf.
- Die Schärfe trennt und führt den Blick. Ohne flache Schärfe wirkt dieselbe Fahrt billig.
- Die Bewegungsunschärfe ist ECHT (in Bewegungsrichtung), nicht als gleichmäßiger Weichzeichner.
- Die Struktur reimt sich: Einflug am Anfang = Einflug in Akt 3, und das Ende loopt.

## Replikation
`Phone3D` (Canvas-Screen pro Frame), `screens.ts` (Tastenfeld, Anruf, Chat, Platzhalter-Footage), `screenCam()` (Kamera relativ zum Display: u, v, Abstand, Gier, Nick, Roll, mm), `PostFX` (DOF aus Tiefe, Zoom-Blur, Richtungs-Blur), `DirBlur` (Whips), `BurnHoles`. Echte Footage statt `drawPlatform`: ein `<OffthreadVideo>` in Canvas zeichnen oder als `VideoTexture` auf das Video-Rechteck legen.
