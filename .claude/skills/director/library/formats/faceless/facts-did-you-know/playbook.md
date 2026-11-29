# Facts / „Wusstest du?“ – Playbook

Gruppe: faceless · 9:16 · Stand 2026-10-28 · „~“ = Richtwert

## Format
Ein überraschender Fakt pro Short. Maßstab: **Zack D. Films** (3D-animierte Fakt-Shorts, 5–38 Mio pro Video, laut Tutorials ~20–45 s). Daneben: Listen-Fakten („Useless Facts“), Korrektur-Fakten („So sahen Dinosaurier WIRKLICH aus“, 16 Mio), Pop-Culture-Fakten („Coraline ist eine wahre Geschichte?“).

## Struktur
- **Hook 0–3 s**: Frage im Titel-Stil („Warum stecken Wissenschaftler Schweine in Taucheranzüge?“) + Bild, das die Frage zeigt. Zack-D-Muster: Titel = Frage mit Emoji, Video beantwortet sie.
- **Beat-Raster (~20–45 s)**: Hook (0–3) → Situation (3–12) → Mechanismus/„weil…“ (12–30) → Pointe/Twist (30–40) → Abschluss mit Gag (letzte 2–3 s).
- Listen-Variante: 3–5 Fakten à ~8–10 s.

## Bildquellen + Lizenz
- Zack-D-Stil: eigene 3D-Animation (Blender-Figuren, einfache Szenen). Imitation des Stils ist ok, Figuren/Assets nicht.
- KI-Bilder/-Video als günstige Alternative (Label!), Stock, eigene Grafik. Pop-Culture-Material (Filmszenen) = Rechte.

## VO
- Schnell, freundlich, leicht ironisch; ~170–190 wpm. Zack D. spricht selbst; TTS als Ersatz (ElevenLabs, junge Stimme).

## Captions
- 1–3 Wörter mittig/unter dem Bildzentrum, Wort-Pop; Schlüsselwort farbig.

## Musik/SFX
- Leichtes, verspieltes Bett; Cartoon-SFX (Pop, Boing, Whoosh) auf jede Aktion.

## Grafiken + Transitions
- 3D-Szene mit 1–2 Figuren, Querschnitt/Röntgenblick, Pfeile/Marker auf das Detail (rot, gerade), Zoom auf Detail.
- Transitions: Kamerafahrt in der 3D-Welt statt Schnitte.

## Retention-Tricks
- Frage im Titel + erste Szene, Antwort erst am Ende; absurde Situation; kurze Laufzeit → Loop-Rate.

## Pipeline
Fakt + Quelle → Skript 60–110 Wörter → TTS → 3D-Szene (three.js/R3F im code lab oder Blender) oder KI-Video → Marker/Pfeile (storytelling-Pfeile) → Captions → SFX.

## Vorhanden vs. fehlt
- **Vorhanden**: storytelling-Pfeile/Kreise + getrackte Marker, Storytelling-Captions, Stein (three.js-Welt mit Figur, 3D-Text), code lab (Refs → Code).
- **Fehlt**: Figuren-Rig/Animations-Workflow für Zack-D-Look, Fakten-DB mit Quellen.

## Opus-5.5-Bezug
3D-Explainer-Prompts zeigen „ein Objekt aufschneiden/zerlegen“ (Herz, Turbofan, Objektiv, Raketentriebwerk von @aichrislee, @0xspikez, @konstantinsaifo) – direkt übertragbar auf „Wie funktioniert dieser Koffer?“-Fakten. Zack-D-Figuren-Animation selbst ist in der Sammlung nicht vertreten.
