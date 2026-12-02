# Would You Rather / „Was würdest du lieber?“ – Playbook

Gruppe: faceless · 9:16 + Longform · Stand 2026-10-28 · „~“ = Richtwert

## Format
Zwei Optionen, Bildschirm geteilt (oben/unten, meist rot vs. blau), Bedenkzeit, Auflösung mit Prozentbalken („73 % wählten…“). Shorts bis 6,9 Mio; Longform-Serien (BrainBerry Quiz 2,1 Mio, 9 min) mit vielen Fragen. Laut Tool-Guides häufig vollautomatisch per Template produziert.

## Struktur
- **Hook 0–3 s**: „Die schwierigste Wahl aller Zeiten“ + erste Frage sofort.
- **Beat-Raster Short (~20–40 s)**: pro Frage ~2 s Lesen + ~3–4 s Timer + ~1 s Prozent-Auflösung ≈ **6–7 s**; 3–6 Fragen; letzte am härtesten. Häufig ohne VO.
- Longform: 40–100 Fragen, Themenpakete (Geld, Essen, Superkräfte).

## Bildquellen + Lizenz
- KI-Bild oder Stock pro Option, Emoji (Twemoji CC BY). Promi-/Markenbilder vermeiden.
- Prozente: entweder echte Abstimmung (eigene Community-Umfrage) oder klar als Schätzung kennzeichnen – erfundene „Umfragen“ sind irreführend.

## VO
- Optional; wenn, dann schnell (~170–190 wpm), liest beide Optionen.

## Captions
- Option als großer Text in der jeweiligen Hälfte, „ODER“ als Trennelement in der Mitte.

## Musik/SFX
- Tick-Timer, „Ding“ bei Auflösung, leichter Spannungsloop.

## Grafiken + Transitions
- Zwei Hälften mit Farbfläche + Bild, Timer-Balken, Prozentbalken, die von 0 auf X wachsen; Gewinnerhälfte wächst, Verliererhälfte schrumpft.
- Transitions: beide Hälften schieben gegenläufig raus (Push), neue Frage rein.

## Retention-Tricks
- Unmögliche Dilemmata, Kommentarpflicht („Schreib A oder B“), Prozent-Überraschung (Mehrheit wählt Unerwartetes).

## Pipeline
Fragen-JSON (A, B, Bild-Prompts, Prozent, Quelle der Prozent) → Remotion-Template → SFX auf Timer → Batch-Render.

## Vorhanden vs. fehlt
- **Vorhanden**: Remotion, Captions, Clip-Fabrik-Muster, Swipe-Karussell (Seiten-Strip) als ähnliche Mechanik.
- **Fehlt**: WYR-Komponente (Hälften, Timer, Prozentbalken), echte Abstimmungsdaten.

## Opus-5.5-Bezug
0 Prompts. Übertragbar: Timer und Prozentbalken als geschlossene Feder-Formeln in `seek(t)` (@yankis0x).
