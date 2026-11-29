<!-- Video-Bibliothek guide · measured from reference videos; source accounts in brackets are citations -->
<!-- Reference breakdown, measured 2026-10-27 (source video not shipped). -->
# stunn3d: Spielzeug-Pop-Produkt-Hero (Game Boy + Cartridge)

**Datei:** 1916x1078, 25 fps, 250 Frames (10,0 s).
**Familie:** F15 (siehe `motion-library.md`).
**Replik:** `remotion/src/replicas/Stunn3d.tsx`.

## Kern
Ein Pixel-Iris öffnet ein helles Studio. Das Produkt schießt aus dem Fluchtpunkt ins Bild und landet mit Lichtstrahlen. Bonbonfarbene Spielzeugformen poppen wie Satelliten drumherum. Ein zweites Objekt (Cartridge) fliegt ein und präsentiert sich. Ein Achsensprung in die Untersicht zeigt das Einstecken, ein Gegenschnitt den Boot-Screen. Dann fährt die Kamera in den Screen, und der Pixel-Iris schließt das Video. Iris auf, Iris zu: Die Klammer ist dieselbe Form.

## Timeline (Frame @25)
| Frames | s | Was | Technik |
|---|---|---|---|
| 0–22 | 0–0,88 | **Pixel-Iris öffnet sich** aus Schwarz | Zellraster ~24×14, Radius fast linear (t^1,15), innerer Zellring weiß überstrahlt, äußerer Ring grau ausfransend, feine helle Fugen, Zellen flackern einzeln |
| 22–36 | 0,88–1,44 | Leeres Studio (Hohlkehle hellgrau #F4F3F6 → #C9C6CC), fast Stillstand | Ruhe vor dem Einflug (Bewegung 0,8) |
| 36–52 | 1,44–2,08 | Produkt kommt aus dem Fluchtpunkt, taumelt (~1,5 Umdrehungen), dazu kreisrunder Zoom-Blur-Tunnel | easeOutQuint, z −60 → 0, Radial-Blur 0,22 → 0 |
| 50–56 | 2–2,24 | Ankunft: weiße Lichtstrahlen hinter dem Produkt, Satelliten poppen (Blume pink #E0469E, Stachelstern blau #2747C9, Vierpass senf #D9A033, Mutter koralle #F0544A) | Strahlen-Opazität 0 → 0,95 in 4 Frames, Satelliten-Feder ω15 ζ0,42, 2 Frames versetzt, kommen von 25 % weiter außen |
| 56–92 | 2,24–3,68 | Hero-Pose: Produkt ~−28° gedreht, −14° Roll. Satelliten drehen sich um die eigene Achse, das Produkt schwebt minimal | Nachfedern der Rotation (26°, ω10, ζ0,38) |
| 92–100 | 3,68–4 | Satelliten schrumpfen weg (easeIn, 2 Frames versetzt) | Abgang schneller als Auftritt |
| 96–118 | 3,84–4,72 | Cartridge fliegt von links unten groß vor das Produkt, flippt zur Kamera (−150° → −8°), hält, kippt leicht | Flip-Feder ω9 ζ0,5, Richtungs-Blur beim Einflug |
| 118–123 | 4,72–4,92 | Cartridge-Whip nach rechts raus | easeIn 5 Frames, starker Richtungs-Blur |
| 129 | 5,16 | **Schnitt** (Audio-Hit 5,34 s) in Untersicht/Rückansicht, dunklerer Hintergrund, 18–22 mm Weitwinkel | Achsensprung als Akzent |
| 129–149 | 5,16–5,96 | Cartridge schießt von links ein, richtet sich über dem Schacht aus und gleitet hinein | easeOut rein, easeIn ins Einrasten |
| 149 | 5,96 | **Schnitt** zurück nach vorne (Audio-Hit 5,96 s), Cartridge-Ende rutscht oben in den Schacht | Match auf der Aktion „Einstecken" |
| 158–196 | 6,3–7,8 | Boot: weißer Screen → dunkel → Spiel-Titel „FLORA" leuchtet auf | Screen = emissive Canvas-Textur |
| 196–218 | 7,8–8,7 | Dolly in den Screen, Hintergrund wird unscharf | easeInOut, Fokus wandert mit |
| 218–249 | 8,7–10 | **Pixel-Iris schließt** auf dem Screen-Inhalt und dimmt auf Schwarz | Radius easeIn → 0, Dimmen ab +8 Frames |

**Bewegungsenergie pro 0,5 s:** 10 · 13 · 0,8 · 4,5 · 15 · 6 · 6 · 11 · 5 · 13 · 20 · 15 · 1,6 · 0,9 · 1,8 · 3,3 · 8 · 29 · 9. Die ruhigen Fenster sind Absicht: leeres Studio (1 s), Boot-Screen (6–7,5 s).

## Stil
- **Studio:** helle Hohlkehle mit weichem Verlauf und Kontaktschatten, kein sichtbarer Horizont.
- **Material:** Produkt transluzent milchig (Transmission), Spielzeuge glänzend wie Bonbons (Clearcoat 1, Roughness 0,28). Starker Farbkontrast: neutral grau gegen gesättigte Primärfarben.
- **Kamera:** vorne 50 mm, fast statisch (das Produkt bewegt sich, nicht die Kamera). Untersicht als einziger Perspektivwechsel.
- **Post:** leichter Glow auf Highlights, Vignette 0,35, Korn.

## Übergänge und Morphs
1. **Pixel-Iris** (Öffnen 22 Frames, Schließen 26 Frames) als Klammer für das ganze Video.
2. **Fluchtpunkt-Einflug + Zoom-Tunnel**
3. **Licht-Burst bei der Ankunft:** Belohnung für den Moment des Landens.
4. **Satelliten-Pop:** füllt das Bild, wenn der Hero steht, und verschwindet, bevor das nächste Objekt kommt.
5. **Flip-to-face:** ein Objekt dreht sich zur Kamera, um sich vorzustellen.
6. **Achsensprung-Doppel (Schnitt, Aktion, Schnitt):** Die Aktion „Einstecken" wird aus zwei Winkeln erzählt. Beide Schnitte liegen auf Audio-Hits.

## Replikation
`PixelIris`, `LightBurst`, `DirBlur` (2D), `Toys.tsx` (Flower, Spiky, Blob, Nut, Handheld, Cartridge, alle prozedural), `PostFX` (Zoom-Blur, DOF, Glow), Kurven `springF` und `wobble`.
