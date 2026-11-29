# Finance faceless (Zahlen, Charts, Geld-Visuals) – Playbook

Gruppe: faceless · 9:16 + 16:9 · Stand 2026-10-28 · „~“ = Richtwert

## Format
Geld, Wirtschaft, Investieren ohne Gesicht. Höchste CPMs aller Faceless-Nischen (Tool-Blogs nennen ~15–45 $ CPM, unbelegt). Unterformen:
- **Buch-Zusammenfassung mit Strichfiguren** (The Swedish Investor, 5,8 Mio „Psychology of Money“)
- **Makro-Explainer** mit Charts/Stock/Karten (Economics Explained, Casual Finance)
- **Tier-Gleichnis** (Monkey Economics, 7,6 Mio Short)
- **1-Minuten-Konzept** (One Minute Economics)
- **Rechen-Short** („Ab wann bin ich reich?“, „Was passiert mit 100 € im Monat?“)

## Struktur
- **Hook 0–3 s**: konkrete Zahl im Bild („1.000 € → 47.000 €“), Frage mit Geldbezug, oder Fehler („Darum bleibst du arm“).
- **Beat-Raster Short (~40–60 s)**: Hook (0–3) → Annahme/Rechnung (3–20) mit Zähler → Twist (20–40, Zinseszins-Kurve knickt ab, Inflation frisst) → Takeaway (40–55) → Loop/CTA.
- **Longform (10–20 min)**: Kapitel = Lektionen/Thesen; alle ~5–10 s neue Grafik.

## Bildquellen + Lizenz
- Selbst gebaute Charts (Standard, keine Rechte Dritter) aus offenen Daten (Destatis, EZB, FRED, Weltbank CC BY).
- Kurs-Screenshots von TradingView/Bloomberg: Lizenzbedingungen der Anbieter, besser selbst plotten.
- Stock-Footage (Büro, Geldscheine): Pexels/Storyblocks.
- Buchcover: kurz zeigen meist geduldet, nicht als Thumbnail-Hauptmotiv.

## VO
- Ruhig-sachlich (Swedish Investor) oder schnell-zugespitzt (Shorts). ~150–175 wpm. Zahlen immer ausschreiben lassen und TTS-Aussprache prüfen (z. B. „47.000 €“, „3,5 %“).

## Captions
- Zahlen GROSS als Grafik (nicht als Caption), Captions klein darunter. Grün/Rot nur für Gewinn/Verlust.

## Musik/SFX
- Lo-fi/Corporate-Bett leise; Kassen-„Ka-Ching“, Zähler-Tick, Münzregen-SFX sparsam.

## Grafiken + Transitions
- Zinseszins-Kurve, die sich zeichnet, Balkenvergleich, Geldstapel/Münzturm (Maßstab), Zähler mit Einheit, Kreisdiagramm „wohin geht dein Gehalt“, Kerzen-Chart.
- Transitions: Zoom in den Datenpunkt (Zoom-through), Chart-Linie wird zur nächsten Szene (Carrier).

## Retention-Tricks
- Persönliche Rechnung („mit deinem Gehalt“), Zahl, die zunächst falsch aussieht, Vergleich zweier Personen (A spart, B investiert).

## Rechtliches
- Keine individuelle Anlageberatung; Disclaimer „keine Anlageberatung“, Werbung/Affiliate kennzeichnen. Zahlen datiert und mit Quelle.

## Pipeline
Datenrecherche → Rechnung im Skript (nachprüfbar, Python) → TTS → Remotion-Charts aus JSON → SFX auf Zähler-Ereignisse → Render.

## Vorhanden vs. fehlt
- **Vorhanden**: Remotion-Basis, dark-stage/Editorial-Stile, German-Finance-Creator-Stilnotiz (grüne Highlights, Chat-Bubbles, DE-Karte), Zähler-Grafiken aus Woche-6-Builds (Backend-Screenshots).
- **Fehlt**: generisches Chart-Kit (Linie, Balken, Kerzen, Zinseszins, Zähler), Daten-Fetch, Strichfiguren-Illustrationssystem (Swedish-Investor-Stil).

## Opus-5.5-Bezug
Datengetriebene Prompts: @bradmillscan (Geldgeschichte aus Bitcoin-Blockdaten), @cboyack (Fed, 15 s, Remotion), @rneayan (Bevölkerung als Murmeln), @felipemoller (Alltagsausgaben simulieren, 9:16, Playwright + ffmpeg). Technik: echte Daten → Simulation, nicht gezeichnete Zahlen.
