<!-- Video-Bibliothek guide · measured from reference videos; source accounts in brackets are citations -->
<!-- Reference breakdown, measured 2026-10-27 (source video not shipped). -->
# akshit.blend: Clay-Aufbau → finaler Render („Making-of als Reveal")

**Datei:** 1080x1920, 30 fps, 250 Frames (8,34 s).
**Familie:** F16 (siehe `motion-library.md`).
**Replik:** `remotion/src/replicas/Akshit.tsx`.

## Kern
Eine fest stehende, bodennahe Weitwinkel-Einstellung auf eine Zimmerecke. In grauem Clay-Material fallen Möbel und Kram nacheinander von oben in den leeren Raum. Auf einen Beat folgt ein **harter Schnitt in exakt denselben Ausschnitt**, jetzt als fertiger, warm beleuchteter Render. Danach bewegt sich fast nichts mehr außer dem CRT-Bild. Die Pointe ist der Kontrast Rohbau → fertig. Der Aufbau ist der Spannungsbogen.

## Timeline (Frame @30)
| Frames | s | Was |
|---|---|---|
| 0–6 | 0–0,2 | Leerer Clay-Raum: Fenster links, Tür rechts, dunkle Decke (Sterne angedeutet) |
| 6–20 | 0,2–0,67 | Große Möbel fallen: Regal links (f6), Wandregal oben (f12, langsam 14 Frames), TV-Bank (f18) |
| 20–40 | 0,67–1,33 | Mittelteile: Sitzsack (f22), CRT (f26), Konsolen und Boxen (f34–44). Jedes Teil fällt ~8–10 Frames mit Beschleunigung, landet mit einem winzigen Hüpfer |
| 44–58 | 1,47–1,93 | Poster und Wandkram klatschen an die Wand, einzeln mit Drehung ins Lot |
| 58–84 | 1,93–2,8 | **Schwarm:** 20+ Kleinteile gleichzeitig (Controller, Spielhüllen, Dose, Müslischale, Fernbedienung, Lampe, Turnschuhe, Flugzeug), taumelnd, über ~22 Frames verteilt |
| 84–93 | 2,8–3,1 | Kurze Ruhe, alles liegt |
| **94** | **3,13** | **Harter Schnitt auf den Beat** (Audio-Onset 3,17 s) → finaler Render: Texturen, Poster, warmes Sonnenlicht durchs Fenster mit Lichtflecken auf dem Teppich, CRT leuchtet |
| 94–250 | 3,13–8,34 | Fast-Stillstand (Bewegung 1,5–1,7): minimaler Dolly vorwärts, das CRT-Bild wechselt auf die Beats (~0,9 s Abstand, Onsets 4,13 / 5,05 / 5,92 / 6,85 / 7,72) |

**Bewegungsenergie pro 0,5 s:** 7 · 5 · 2 · 9,5 · 10 · 1,3 · 6,7 | Schnitt | 1,6 · 1,5 · 2,1 · 1,7 · 1,5 · 1,5 · 1,7 · 1,7 · 1,6.
Der Bruch von „alles fällt" zu „alles steht" ist das eigentliche Stilmittel.

## Stil
- **Kamera:** 15–16 mm (Fisheye-Weite) knapp über dem Boden (Augenhöhe eines sitzenden Kindes), Blick leicht nach oben in die Ecke. Die Ecke steht mittig, dadurch eine symmetrische Komposition.
- **Clay-Phase:** einheitliches Grau, die Raumhülle etwas dunkler als die Objekte (sonst verschwinden Objekte vor der Wand). Weiches Himmelslicht, Kontaktschatten, keine Farbe.
- **Render-Phase:** warmes Sonnenlicht (#FFD3A0) von links durchs Fenster, kühles Blau in den Schatten (Wände #4A5A92). Teppich creme, Poster bunt, CRT als stärkste Lichtquelle (Emission + Glow). Leichte chromatische Aberration, Korn, Vignette.
- **Füllung:** Im Endbild ist jede Fläche besetzt (Poster-Wand, Regale, Boden voller Kram). Leerer Anfang gegen volles Ende.

## Übergänge
1. **Drop-in-Aufbau:** Fall t² 8–10 Frames, Mini-Hüpfer 5 % der Fallhöhe über 7 Frames, Stauchung 12 % beim Aufprall. Reihenfolge groß → mittel → klein. Versatz 3–6 Frames, am Ende ein Schwarm.
2. **Clay → Render-Schnitt:** gleicher Ausschnitt, gleiche Kamera, nur Material und Licht wechseln. Auf den ersten starken Beat legen.
3. **Danach Ruhe:** Nach dem Reveal bewegt sich nur noch, was „lebt" (Bildschirm, Licht).

## Replikation
`BuildUp.tsx`:
- `ClayCtx`: ein Schalter für alle Materialien.
- `Mat`: nimmt `shell` für die dunklere Raumhülle.
- `Drop`: Fall, Hüpfer, Stauchung, Drehung.
- `usePosterTex`, `useGameTex`.
- Licht-Presets in `Stage`: `clay` und `sun`.
