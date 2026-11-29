# What If: Sound

Stand: v61 (`preview/v27/WHATIF_B_v61_AtmoA.mp4`). Die Auswahl ist noch offen (F88): vier Swipe-Kandidaten und zwei Atmo-Fassungen.
Alle Zahlen stammen aus `edit/sfx/mix_sfx.py` (0 bis 12,3 s), `eigen/sfx_end.py` (Ende 29,7 bis 40 s) und `eigen/amb.py` (Atmo). Der Code liegt in `code/sound/`.
Den Abschnitt 12,27 bis 29,73 s trägt der Originalton des eingebetteten Showvideos. Dort liegen weder SFX noch ein Atmo-Bett.

## 1. Zwei Pegel-Logiken (beide im Projekt benutzt)

### A) Relativ zur Stimme: `mix_sfx_rms.py` (Anfang, 0 bis 12,3 s)
- Referenz `ref` = RMS der Sprechstellen. Dafür wird eine 100-ms-Hüllkurve (4800 Samples bei 48 kHz) gebildet. Als Sprechstelle zählt jede Stelle über 20 % des Maximums.
- Jeder Cue wird auf den RMS seines Körpers normiert. Der Körper reicht von −50 ms bis +200 ms um den Anker (−2400 bis +9600 Samples). Danach wird der Cue mit `ref·10^(dB/20)` skaliert. Eine Angabe von −20 dB bedeutet also 20 dB unter der Stimme.
- Anker `onset`: das erste Sample über 15 % des Maximums. Anker `peak`: das Maximum der 10-ms-Hüllkurve (480 Samples). Der Anker sitzt auf der Bildzeit.
- 40 ms Ausblende, alle Cues summiert, `alimiter limit=0.89`.

### B) Absolut gegen eine Bibliothek: `sfx_cues.py` (Ende, ab 29,7 s)
- Jeder Sound hat in `_meta.json` die Werte `peak_db`, `peak` und `onset`. `peak_db` ist das Maximum der 10-ms-RMS (480 Samples bei 48 kHz). `onset` ist das erste Fenster über `peak_db − 30`. Gemessen wird mit `code/sound/make_meta.py`, nach derselben Regel wie `build_lib3.py` im Director Showcase.
- Gain = `Ziel − peak_db + Bibliotheks-Offset + OFF`. Ziel ist die RMS-10-ms-Spitze in dBFS.
  - Bibliotheks-Offset: −2,5 dB für lib3 (Vector-Pack) und +2 dB für lib2 (Director Showcase lib2). Die Ziel-dB stammen aus dem Director-Showcase-Mix; die Offsets gleichen die Messdifferenz der beiden Ordner dagegen aus.
  - `OFF = −2,8 dB` gleicht die VO aus: Die What-If-Stimme liegt 2,8 dB unter der Stimme, auf der die Ziel-dB abgenommen wurden.
- Optionen pro Cue: `ss` (Startversatz in der Datei), `cut` (Länge), `fi`/`fo` (Ein- und Ausblende, `fo` Standard 0,06 s), `rate` (Tonhöhe per asetrate, 1,08 bedeutet 8 % höher und kürzer), `lp` (Tiefpass, zweimal angewandt), `pan`.
- Mischung: `adelay`, dann `amix normalize=0`.

## 2. Cues pro Ereignistyp

Format: Zeit (Video-s) · Anker · Ziel-dB · Optionen. Bei Logik A gilt dB relativ zur Stimme, bei Logik B dBFS-Spitze.

| Ereignis | Sound (Datei-Stamm) | Werte | Logik |
|---|---|---|---|
| Lichtkugel/Riser am Videoanfang (F21) | `rise [reverb]` | 0,00 · onset · −17 | A |
| Titelwort erscheint („What“, „if“) | `text [layer4, short]` | 0,07 · −22 / 0,27 · −23 | A |
| erste Kamerafahrt | `whoosh_soft` | 0,18 · peak · −17 | A |
| drei Punkte „…“ (F20/F86, 1:1 Director Showcase) | `click1` | 0,667 / 0,807 / 0,947 · onset · −24/−23/−22 · cut 0,2 · rate 1/1,08/1,16 | B |
| Version B: Zoom-out aufs MacBook | `whoosh_soft`, `swipe`, `click_soft`, `whoosh_soft` | 1,18 −19 · 1,30 −22 · 1,50 −18 · 1,90 −25 | A |
| Tippen „could make videos like mine?“ | `keyboard press` pro Zeichen | −24 + (i % 3) dB · cut 0,12 · rate 1 + 0,04·(i % 4) | A |
| Swipe nach rechts (Naht 3,40 s, Peak auf 3,44) | **offen, F88:** Swipe 1 `v_transition_flangy_whoosh_fast` −15 · Swipe 2 `v_whoosh_airy_granular_transition` −15 cut 1,0 fo 0,4 · Swipe 3 `whoosh4` −12 cut 1,4 lp 1500 ss 0,46 fo 0,45 · Swipe 4 `v_whoosh_slide_transition_whoosh_01` −14 lp 2500 | B |
| „Not“ landet | `click_soft` | 3,63 · −21 | A |
| Durchstreichen (F85: kein Papier) | `v_whoosh_digital_light_whoosh` | 4,27 · peak · −22 · cut 0,6 | A |
| „a team“ (F89: Textklick wie Showcase) | `tick50` | 4,71 · −17 · cut 0,12 | B |
| zweites Durchstreichen | `v_whoosh_fast_whoosh` | 5,04 · peak · −22 · cut 0,6 | A |
| „just this.“ von rechts | `whoosh_soft`, `pop_bright` | 5,30 peak −21 · 5,59 −17 | A |
| SKILL.md-Rahmen, Karte | `text`, `tick50`, `pop_soft` | 6,17 −23 · 6,34 −24 cut 0,2 · 6,70 −18 | A |
| Karte wächst ins Vollbild | `whoosh 2` | 7,00 · peak · −20 | A |
| Mausklick beim Packen (F90) | `v_click_click_selection_pointer_01` | 7,25 · −17 | B |
| Ziehen, Hover, Ablegen | `interface open [small]`, `paper_slide`, `hover`, `thud` | 7,18 −25 · 7,44 −21 · 7,64 −25 · 7,94 −22 | A |
| Zoom in Claude Code | `whoosh_push` | 8,42 · peak · −18 | A |
| Prompt tippen (F91) | `v_text_keyboard_writing_02` | 8,60 · −14 · cut 1,2 · fo 0,15 | B |
| Enter-Klick (F91) | `v_click_button_switch_02` | 10,59 · −15 | B |
| nach Enter | `swoosh`, `blips` | 10,72 peak −25 · 10,82 −24 cut 0,4 | A |
| Swipe ins Showvideo | `whoosh_swipe` | 12,22 · peak · −18 | A |
| Flug aus dem Weiß zum Laptop | `v_whoosh_slide_transition_whoosh_01` | 29,79 (TW + 0,06) · peak · −14 · lp 2500 | B |
| Wörter „Every frame you just watched“ | `tick_metal` 29,72 / 30,06 (rate 1,06) −23 cut 0,2 · `tick50` 30,42 −24 · `knf_1..7` ab 30,80 im Abstand 0,067 s −24 cut 0,12 | | B |
| Zoom-out in die Pixel-Welt | `v_whoosh_airy_whoosh_04` 31,40 peak −16 cut 1 fo 0,45 lp 3000 · `v_es_hollow_low` 32,05 peak −20 ss 5,97 cut 1,9 fi 0,5 fo 0,6 rate 0,85 lp 3000 | | B |
| Datei fliegt aus dem Bildschirm | `v_foley_paper_flap_01` 31,50 −20 cut 0,5 · `v_popup_particles_popup_01` 31,52 −25 cut 0,6 | | B |
| Wörter um die Datei (came / from / that) | `tick_metal` 31,58 / 31,78 / 32,00 · rate 1 / 1,06 / 1,12 | | B |
| „one file.“ (orange) | `deepdry` | 32,32 · −20 · cut 0,45 · fo 0,2 | B |
| Kamera zur Pinnwand | `v_whoosh_paper_fast_whoosh` | 33,18 · peak · −19 | B |
| Zettel fliegen an | `v_whoosh_slide_appear` 33,30 −12 cut 0,6 fo 0,25 pan −0,3 · 33,94 rate 1,06 pan 0,25 | | B |
| Nadel sitzt | `click1` | 33,53 / 34,17 · −22 · cut 0,15 | B |
| Kamera-Zwischenschritte | `v_whoosh_light_whoosh_03` 34,26 −25 cut 0,5 · `v_whoosh_fast_whoosh_granular` 34,78 −24 cut 1 fo 0,35 | | B |
| Stempel „NO WAY.“ | `impact_dark` 34,93 −12 cut 2,4 fo 0,6 · `v_popup_drum_flam_low` 34,93 −22 cut 0,5 | | B |
| Markerkreis um „way“ | `v_text_pen_writing_single_stroke_01` | 35,27 · −18 · cut 0,55 · fo 0,15 | B |
| Zoom durch den Stempel ins Weiß | `v_el_whoosh_push` 36,04 peak −14 · `v_whoosh_airy_tonal_whoosh_02` 36,16 −18 rate 0,85 · `tick50` 35,98 −25 | | B |
| Handy fliegt rein, Tipp | `v_whoosh_fast_whoosh` 36,44 −24 rate 1,2 · `v_click_click_01` 36,40 −18 | | B |
| „director“ tippen | `v_click_keyboard_click_01..03`, 8× ab 36,83 im Abstand 1/14 s · −21/−22 · cut 0,12 · rate 1 + 0,03·(i % 4) | | B |
| Senden, Bestätigung | `es_msg_confirm` 37,76 −16 · `v_whoosh_light_whoosh_02` 37,95 −26 cut 0,6 · `tick50` 38,02 −24 rate 1,06 · `v_popup_digital_popup_01` 38,36 −20 cut 0,4 | | B |

## 3. Atmo-Betten (`amb_beds.py`, F88, Wahl offen)

Eintrag = (Datei, von, bis, dB, Ein-, Ausblende, Tiefpass). Die Datei läuft per `-stream_loop`. Die Konstante `K = −4,8 dB` setzt sich zusammen aus Showcase-dB − 2 dB Master − 2,8 dB VO-Ausgleich.

- **Fassung A** (Szenen wechseln die Atmo):
  - field04 0–1,45 s, +3 dB
  - waves 0,2–3,5 s, +8 dB
  - el_lamp_hum 1,2–3,5 s, −6 dB
  - field04 3,3–5,75 s, −2 dB, lp 3000
  - waves 5,5–8,45 s, +6 dB, lp 3000
  - el_set_ambience 8,2–12,3 s, +15 dB, dazu el_lamp_hum −9 dB
  - waves 29,73–31,6 s, +6 dB, lp 3000
  - el_set_ambience 31,3–36,2 s, +15 dB, dazu el_lamp_hum −8 dB
  - night_field 35,9–40 s, 0 dB, lp 3000
- **Fassung B** (ein durchgehendes Bett): field04 +1 dB und waves +5 dB mit lp 3000, jeweils 0–12,3 s und 29,73–40 s.

## 4. Herkunft und Lizenz (nur Namen, keine Datei liegt in der Bibliothek)

Alle Dateien liegen bei Nutzer unter `Sound effekte/` oder in den Director-Showcase-Ordnern. Nach `licenses/rules.json` ist das alles **privat, nicht weitergeben**.

| Datei-Stamm | Pack / Quelle | Lizenzstatus |
|---|---|---|
| `v_*` (whoosh, click, popup, text, foley, transition) | Vector (Ocular) Designed, kopiert nach Director Showcase `edit_v2/lib3` | gekauftes Pack, privat |
| `v_es_hollow_low`, `es_msg_confirm` | Epidemic Sound | Abo-Lizenz, privat |
| `tick_metal` | „ES_Mechanical, Click, Small, Ticking, Close, Metallic 01“, Epidemic Sound | Abo-Lizenz, privat |
| `knf_1..7` | „ES Utility Knife Blade Clicks“ (Epidemic), Einzelklicks per `split_hits.py` | Abo-Lizenz, privat |
| `v_el_whoosh_push`, `el_lamp_hum`, `el_set_ambience` | ElevenLabs Sound-Effects, generiert („Generiert (ElevenLabs, Skill Showreel)“) | generiert mit Nutzer-Konto, privat |
| `whoosh_soft`, `swipe`, `whoosh_push`, `pop_soft`, `pop_bright`, `sparkle`, `click_soft`, `swoosh`, `blips`, `hover`, `thud`, `paper_slide`, `whoosh_swipe`, `whoosh 2/3` | „Generiert (ElevenLabs, Skill Showreel)“ bzw. „ask ai [sfx]“ (Zuordnung je Datei steht in `mix_sfx.py`, Präfix G/A) | privat |
| `click1`, `deepdry`, `impact_dark`, `whoosh4` | „ask ai [sfx] / new sfx“ | Kurs-/Fremdpack, privat |
| `tick50` | „50 SFX pack☠️/Tick.wav“ | Fremdpack, privat |
| `keyboard press`, `rise [reverb]`, `text [layer4, short]`, `interface open [small]` | „Sound effekte/“ (Einzeldateien, Herkunft nicht dokumentiert) | unklar, privat |
| `field04`, `night_field` (vermutlich) | The Provence (Provence Field Loop 04) | gekauft, privat |
| `waves` | ES Waves (Epidemic) | Abo-Lizenz, privat |

### Freie Alternativen pro Kategorie (UNGEPRÜFT, Lizenz vor Nutzung selbst lesen)
- **UI-Klicks, Tippen, Popups:** Kenney „UI Audio“ und „Interface Sounds“ (CC0).
- **Whooshes, Swipes:** freesound.org mit Lizenzfilter „Creative Commons 0“; Sonniss GDC Game Audio Bundle (lizenzfrei nutzbar, Weitergabe der Dateien verboten).
- **Atmo (Feld, Wellen, Raumton):** freesound.org mit CC0-Filter, oder selbst aufnehmen.
- **Nicht synthetisieren:** Synth-SFX klangen für Nutzer billig (L0052).
- Nach dem Tausch `make_meta.py` über den neuen Ordner laufen lassen und Ziel-dB sowie Offsets am Ohr neu abgleichen. Die Ziel-dB oben gelten nur für die Original-Packs.

## 5. Nutzer-Sound-Regeln aus diesem Projekt
- SFX von der ersten Vorschau an mitbauen (F19 / L0213).
- Gleiche Stelle wie in einem abgenommenen Video bedeutet derselbe Sound mit denselben Werten (F20/F86: `click1` −24/−23/−22, rate 1/1,08/1,16).
- Riser gehört an den Videoanfang (F21). Riser mit mehr als 0,25 s Aufbau sind generell verboten (L0055).
- Durchstreichen klingt nach kurzem, digitalem Whoosh, nicht nach Papier (F85).
- Ein Text-Auftritt bekommt einen Textklick (`tick50`), keinen Swoosh (F89).
- Jede sichtbare Mausaktion bekommt einen Mausklick (F90). Tippen und Enter klingen unterschiedlich (F91).
- Nie zweimal hintereinander derselbe Sound (Director Showcase README v74); deshalb `rate` 1/1,06/1,12 bei Wiederholungen.
- `impact_dark` höchstens 3× pro Minute (L0061). Hier steht er einmal, auf „NO WAY.“.
- Atmosphäre: Nutzer fehlt ein Atmo-Bett (F88). Die Fassungen A und B liegen zur Wahl.
