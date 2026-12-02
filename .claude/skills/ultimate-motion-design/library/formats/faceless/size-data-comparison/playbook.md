# Größen- und Datenvergleich (3D-Maßstab, Bar-Chart-Race) – Playbook (ergänzte Nische)

Gruppe: faceless · 16:9 + 9:16 · Stand 2026-10-28 · „~“ = Richtwert

## Warum ergänzt
Eigene große Faceless-Familie zwischen Explainer und Facts: MetaBallStudios (3D-Größenvergleiche 7–15 Mio, Monster aus Ich-Perspektive), Planeten-Vergleiche als Shorts, Bar-Chart-Races (Währungen, Unternehmen, Universitäten). Kein Skript nötig – die Daten sind die Story.

## Struktur
- **Hook 0–3 s**: kleinstes oder vertrautes Objekt (Mensch, Fußball-Erde) im Bild, Frage „Wie groß ist …?“.
- **3D-Vergleich (~5–9 min / Short 30–60 s)**: Objekte aufsteigend nach Größe, Kamera fährt kontinuierlich zurück/hoch, Label + Zahl pro Objekt; pro Objekt ~3–6 s (Short ~1,5–3 s).
- **Bar-Chart-Race (Short 30–60 s / Longform 10–15 min)**: Jahreszähler, Balken überholen sich, Höhepunkt = Führungswechsel.

## Bildquellen + Lizenz
- Selbst modellierte/prozedurale 3D-Objekte; Sketchfab-Modelle nur mit passender Lizenz (CC BY ok mit Attribution, NC nicht kommerziell).
- Fiktive Figuren (Godzilla, Filmgebäude): Urheber-/Markenrecht der Figur.
- Daten: OWID/Weltbank CC BY (Attribution), Quelle im Bild.

## VO
- Meist keine; Musik + Labels. Optional kurze Kommentare.

## Captions
- Label am Objekt (Name + Zahl mit Einheit), Jahreszähler groß in der Ecke.

## Musik/SFX
- Spannungsaufbauende Musik (Orchester/Epic), Whoosh bei großen Sprüngen, Boom beim größten Objekt.

## Grafiken + Transitions
- Eine durchgehende Kamerafahrt (keine Schnitte), Maßstabslinien, Silhouette Mensch als Referenz, Balken mit Flaggen/Logos.

## Retention-Tricks
- „Was kommt als Nächstes?“ – stetige Steigerung, größter Sprung am Ende; Ich-Perspektive.

## Pipeline
Datenliste (Name, Größe, Quelle) → three.js-Szene mit Kamera-Spline auf Log-Skala → Labels → Musik → Render; Bar-Chart-Race: CSV → Remotion/d3, Interpolation zwischen Jahren.

## Vorhanden vs. fehlt
- **Vorhanden**: three.js-Welten (Stein, code lab), 3D-Text als Geometrie, synthetisierte Musik.
- **Fehlt**: Bar-Chart-Race-Komponente, Maßstabs-Kamera-Template, Datenquellen-Konvention.

## Opus-5.5-Bezug
Gut abgedeckt: Zoom-Fahrten über Größenordnungen (@kgonia7 Hügel → beobachtbares Universum, @acoramaa Schreibtisch → Atom, @irinatoxi Smartphone → Atome), Daten-Simulation (@rneayan 8.144 Murmeln = Weltbevölkerung, @hariBuilds_ Point Nemo). Diese Prompts sind die direkteste Brücke der Sammlung in eine Faceless-Nische.
