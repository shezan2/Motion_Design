# Formate – Index (Erklärvideos + Faceless-Nischen)

Stand 2026-10-28. Pro Nische: `playbook.md` (Struktur, Quellen, VO, Captions, Sound, Pipeline), `refs.json` (YouTube-Referenzen, alle per oEmbed geprüft), `meta.json` (Datenlücken, Lizenzrisiken).
Zusätzlich `explainer/opus-prompts.json`: 143 ausgewertete Prompts aus `refs/opus-5-5-videos` (116 Explainer + 27 faceless-nahe), mit Unterform, Tools, Format und genannter Länge.

Aufwand: **S** = Template + Daten, Batch möglich · **M** = eigene Grafik pro Video · **L** = 3D/KI-Video/Recherche pro Video.

| Nische | Aufwand | vorhandene Bausteine | größte Datenlücke | nächste Referenz zum Zerlegen |
|---|---|---|---|---|
| [explainer](explainer/) | M–L | TTS + Tightening, Captions, Remotion-Mockups, three.js (Stein/code lab), synth. Musik, Transitions-Schema | vertikaler Erklär-Short nie gemessen; kein Karten-/Chart-/Whiteboard-Baustein | Kurzgesagt-Short „The Deadliest Thing in Your Kitchen“ https://www.youtube.com/shorts/2cK8l5Yg5w8 |
| [stickman-explainer](faceless/stickman-explainer/) | M–L | templates/stickman-starter (rig, light, captions), style bible + rules from 11 measured references | 3D-world top tier has no template | own reference → `styles/stickman-explainer/tools/` |
| [reddit-story](faceless/reddit-story/) | S | TTS, Storytelling-Captions, Kommentar-Mockup, Clip-Fabrik | Reddit-Post-Karte + eigener Gameplay-Fundus fehlen; Lizenz des Textes | „You are an absolute monster…“ (4,9 Mio, 24 s) https://www.youtube.com/shorts/Jjt1fVYBkmQ |
| [top-10-ranking](faceless/top-10-ranking/) | S–M | TOF-Ranking-Tier-List, Blur-Teaser-Liste | vertikales 5→1-Listen-Overlay mit Clip-Zone; Fremdclip-Problem | „Ranking Top Facts You Never Knew“ (2,1 Mio) https://www.youtube.com/shorts/olOp1mnaRNA |
| [quiz-trivia](faceless/quiz-trivia/) | S | Remotion, Clip-Fabrik, Blur-Reveal | keine Quiz-Komponente (Timer/Optionen/Auflösung); 0 Opus-Prompts | „guess the emoji“ (23 Mio) https://www.youtube.com/shorts/qzw8GjQzJ0E |
| [ki-history-doku](faceless/ki-history-doku/) | M–L | storytelling-VO (a narrator voice), Captions, zoompan, rembg-Cutout | Bildgenerierung ungetestet; kein Ken-Burns/Parallax-Baustein; Faktencheck | The AI Historian „3 Crazy Ancient Laws“ (10 Mio) https://www.youtube.com/shorts/C3n8To36zeQ |
| [finance-faceless](faceless/finance-faceless/) | M | Remotion-Stile, DE-Finance-Stilnotiz, Zähler aus einem eigenen Projekt | kein Chart-Kit, kein Datenanschluss | Monkey Economics (7,6 Mio) https://www.youtube.com/shorts/rWbZwFnI7dQ |
| [split-screen](faceless/split-screen/) | S | ffmpeg vstack, Captions, Klon-Composite | lizenzsicherer unterer Clip; Wirksamkeit 2026 unklar | „family guy subway surfers“ https://www.youtube.com/watch?v=msl2261rOew |
| [facts-did-you-know](faceless/facts-did-you-know/) | L | storytelling-Pfeile/Kreise, three.js-Welten, Captions | Figuren-Animation im Zack-D-Stil | Zack D. Films „How This Briefcase Stops Thieves“ (38 Mio) https://www.youtube.com/shorts/TL2PiSp4uj8 |
| [motivation-quotes](faceless/motivation-quotes/) | S–M | Hook-Fonts, Editorial-Regeln, Paletten, TTS | Zitat-Typo-Template, lizenzierte Epik-Musik | „5 Stoic Phrases…“ (2 Mio) https://www.youtube.com/shorts/EEwnQfftg00 |
| [true-crime-mystery](faceless/true-crime-mystery/) | L | Face-Tracking-Pixelate, Design-Pack-UI, TTS | Dossier/Timeline/Karte; DE-Recht-Checkliste | Zack D. Films „The Hinterkaifeck Murders“ (9,1 Mio) https://www.youtube.com/shorts/SUGniooLuwQ |
| [would-you-rather](faceless/would-you-rather/) | S | Remotion, Swipe-Chassis, Clip-Fabrik | WYR-Komponente; echte Prozentdaten | „The most DIFFICULT would you rather…“ (6,9 Mio) https://www.youtube.com/shorts/DOu6J7yPmnI |
| [ai-slideshow](faceless/ai-slideshow/) | S | Swipe-Karussell-Chassis, Beat-Raster | Bildgenerierung + Fotomodus-Export; keine TikTok-Refs geprüft | „Countries of the world as humans“ (6,3 Mio) https://www.youtube.com/shorts/NZKxdrspqwk |
| [sleep-history-longform](faceless/sleep-history-longform/) *(ergänzt)* | M | TTS-Kette, zoompan, loudnorm-Wissen | Chunked-Longform-TTS + Stunden-Slideshow; Credit-Kosten | Sleepless Historian https://www.youtube.com/watch?v=85KpGaIL5yI (nur erste 10 min + Stichproben) |
| [ai-animal-story](faceless/ai-animal-story/) *(ergänzt)* | M–L | Storytelling-Schnitt, Captions | KI-Video + Charakter-Konsistenz ungetestet | KI-Katzen-Short (246 Mio) https://www.youtube.com/shorts/GYZJsM7sOKU |
| [size-data-comparison](faceless/size-data-comparison/) *(ergänzt)* | M | three.js, 3D-Text, synth. Musik; viele Opus-Zoom-Prompts | Bar-Chart-Race + Maßstabs-Kamera fehlen | MetaBallStudios Lite „Planets if the Earth were…“ https://www.youtube.com/shorts/inVf4mmeYU0 |

## Reihenfolge fürs Frame-für-Frame-Zerlegen
1. **Kurzgesagt-Short** (explainer) – liefert Pacing/Caption/Grafik-Werte für das Erklär-Format, das wir am häufigsten bauen werden.
2. **Reddit-Story 4,9 Mio** – günstigstes Batch-Format; misst wpm, Caption-Position, Karten-Dauer.
3. **The AI Historian** – Bildwechsel-Takt bei KI-Bildern, Ken-Burns-Werte.
4. **Zack D. Films Briefcase** – Hook-Struktur und Kamera der größten Facts-Marke.
5. **guess the emoji** – Timer/Auflösungs-Takt für Quiz und Would-you-rather zugleich.

## Prüfmethode der Referenzen
Kandidaten aus YouTube-Suchseiten (nur Metadaten), dann jede URL über `https://www.youtube.com/oembed?url=…` geprüft (Titel und Kanal aus der Antwort übernommen). Views und Längen stammen aus den Suchtreffern vom 2026-10-28. Struktur-Notizen sind Annahmen aus Titel/Treffer und werden beim Breakdown ersetzt. Nichts heruntergeladen.
