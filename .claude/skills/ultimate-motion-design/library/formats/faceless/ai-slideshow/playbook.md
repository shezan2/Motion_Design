# KI-Slideshow (Bild-Sequenz / TikTok-Karussell) – Playbook

Gruppe: faceless · 9:16-Video oder TikTok-Fotomodus (Karussell) · Stand 2026-10-28 · „~“ = Richtwert

## Format
Eine Serie KI-generierter Bilder zu einem Konzept, meist ohne VO, nur Musik + kurzer Text: „Länder als Menschen“ (6,3 Mio), „Länder als Könige“, „Flaggen als Orte“, „Sternzeichen als …“. Zweite Form: TikTok-Fotomodus-Karussell (Wischen durch Bilder, Text auf Bild 1 als Hook), häufig automatisiert (n8n + Nanobanana laut Tutorials) und für TikTok-Shop-Affiliate genutzt.

## Struktur
- **Hook**: Bild 1 = Titelbild mit Text („Länder als Menschen, Teil 1“); im Video 0–1 s.
- **Video-Raster (~15–40 s)**: ein Bild pro Beat der Musik, **~1–2 s pro Bild**, 10–25 Bilder, Ländername/Label klein unten; bestes Bild zuletzt oder „Dein Land?“.
- **Karussell**: 5–10 Bilder (TikTok erlaubt bis 35), Text-Hook auf Bild 1, CTA auf letztem.

## Bildquellen + Lizenz
- Bildgeneratoren (Midjourney, Nanobanana, Flux, Higgsfield): AGB je Plan, kommerzielle Nutzung; reine KI-Ausgabe kaum schützbar.
- KI-Label bei realistischen Bildern.
- Inhaltlich: Länder-/Volks-Stereotype → Hassrede-/Diskriminierungsrichtlinien.

## VO
- Meist keine. Optional kurze Erzählstimme bei Story-Slideshows.

## Captions
- Label pro Bild (Land/Name) in fester Position unten (über der Safe Zone ~370 px), Titel oben.

## Musik/SFX
- Trending-Sound (TikTok-Bibliothek; bei Business-Accounts nur Commercial Music Library), Bildwechsel auf Beat.

## Grafiken + Transitions
- Harter Schnitt auf Beat, leichter Zoom pro Bild (Ken Burns 1,00→1,05), Flash-Weiß beim Wechsel, Swipe-Animation wie Karussell.

## Retention-Tricks
- Zuschauer sucht „sein“ Element (Land, Sternzeichen) → Bleiben bis Ende, Kommentare; Teil-Serien.

## Pipeline
Konzept + Liste → Prompt-Template pro Element (Konsistenz: gleiches Stil-Suffix, Seed) → Batch-Generierung → Auswahl → Remotion/ffmpeg-Slideshow auf Beat-Raster (Beats per Onset-Detektion) → Export als Video UND Einzelbilder 1080×1920 für Fotomodus.

## Vorhanden vs. fehlt
- **Vorhanden**: Swipe-Karussell-Chassis (Remotion, Seiten als Strip, Icons auf den Nähten), Beat-Raster-Wissen, ffmpeg.
- **Fehlt**: getestete Bildgenerierung, Fotomodus-Export, TikTok-Referenzen (oEmbed-Verifikation per TikTok gedrosselt → nur YouTube-Refs).

## Opus-5.5-Bezug
Nur 3 von 116 Explainer-Prompts nutzen KI-Bilder (@retropunkai, @miguel07code, @imthatcarlos); @so_ainsight kombiniert gpt-image + Gemini-TTS in Papier-Collage. Die Sammlung ist bewusst „alles aus Code“ – für Slideshows also kaum Daten.
