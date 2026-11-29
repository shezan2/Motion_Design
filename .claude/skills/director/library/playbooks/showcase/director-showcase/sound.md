# Sound-Sprache: Director Showcase

Zwei abgenommene Stände, beide auf derselben VO (ElevenLabs-Voice-Clone, englisch, 51,2 s, mit 0,6 s Zusatzpause nach „What if"):

| Stand | Datei (Nutzer-Projekt, nicht in der Bibliothek) | Cues | Mixer | Messung |
|---|---|---|---|---|
| **v64** (abgenommen 09.11.2026) | `final/Director_Showcase_v64_SFX.mp4` | 197 (`data/cues_all.json`, aus `cues_s1..s8.json`) | `code/sound/mix2.py` | −14,0 LUFS, −1,4 dBFS |
| **v83** (v2-Sounddesign, letzter Stand 15.11.2026) | `final/Director_Showcase_v83_SFX_Mix.mp4` | 230 (`data/cues_v2.json`, erzeugt von `build_cues_v2.py`) | `code/sound/mix3.py` + Betten `data/amb_v2.json` | v65: −13,8 LUFS, −1,4 dBFS (v83 selbst nicht dokumentiert) |

Es gibt **kein Musikbett**, nur VO, SFX und ab v2 Ambience-Betten (L0056).

---

## 1. Das Cue-Format (gilt für beide Mixer)

```
[name, t, anchor, target_db, {ss, cut, fi, fo, rate, pan, lp}]
```
- `t` ist das **Bild-Ereignis** in Sekunden (Wort-Einblendung, Landung, Spitzentempo einer Fahrt).
- `anchor`: `'onset'` (Anschlag der Datei liegt auf t), `'peak'` (lautester 10-ms-Block liegt auf t) oder eine Sekundenzahl in der Datei.
- `target_db`: **Pegel, den der RMS-10-ms-Peak der Datei im Mix erreicht.** Der Mixer rechnet `gain = target − peak_db(Datei)`. Damit sind die Werte unabhängig davon, wie laut die Quelldatei gemastert ist.
- `ss` = Start in der Datei. Default bei `onset`: `onset − 0,02 s`, damit `cut` den Anschlag behält. `cut` = Länge, `fi/fo` = Fades (fo-Default 0,06 s, nur bei gesetztem `cut`). `rate` = Pitch-Faktor (asetrate), `pan` −1..1, `lp` = Tiefpass in Hz (nur mix3, zweimal 12 dB/Okt).
- Metadaten pro Datei (`_meta.json`): `dur, onset, peak, peak_db`. Messung: Mono, 10-ms-RMS-Blöcke, Peak = lautester Block, Onset = erster Block über Peak −30 dB (`build_lib3.py`, `add_lib3.py`).

## 2. Mix-Logik

| Stufe | v64 (`mix2.py`) | v83 (`mix3.py`) |
|---|---|---|
| VO | +5,3 dB | +7,5 dB (Nutzer: „lauter") |
| lib2-Sounds (v64-Bibliothek) | 0 | **+2 dB** (gleicht Master −2 aus, Text-Ticks stehen wie in v64 zur Stimme) |
| lib3-Sounds (Vector & neue) | – | **SFX_TRIM −2,5 dB** (Vector trägt lauter) |
| Text-Gruppe (Ticks/Klicks/deepdry/impact_dark) | – | **TEXT_BOOST +3 dB** (in `build_cues_v2.py`) |
| Betten | – | `db` = roher Gain auf die Datei (nicht Ziel-Pegel), Fades `fi/fo`, optional `lp` |
| Summe | `amix normalize=0` → `alimiter limit=0.84` | `amix normalize=0` → **Master −2 dB** → `alimiter limit=0.84` |
| Ziel | ~−14 LUFS integriert, Peak ≤ −1,4 dBFS | gleich |

Pegel-Stufen in den Cues (Ziel-dB, Tendenz aus beiden Cue-Listen):
- Text-Ticks pro Wort: −22 (v64) / −17 … −15 (v83 Hook), Buchstaben-Ticks 2 dB lauter als die Wort-Ticks
- Klicks in Wort-Reihen: −27 … −22, mit steigendem Pitch 1,00 / 1,08 / 1,16
- Whoosh auf normaler Kamerabewegung: −22 … −16
- große Fahrt / Szenenwechsel: −13 … −10 (v83 Intro und Monitor-Fahrt −10, Zoom-through D15L −13/−11/−16)
- Impact auf großen Landungen: −15 … −12 (Megafon-Landung `impact_dark` −15 bzw. −12 mit Boost)
- Auftritts-Pops ohne Text (v2 neu): −26 / −23
- Klangteppich: −26 (lush tonal 33,3–35,4 s)

## 3. Welcher Sound für welches Ereignis

| Ereignis | Sound (v83, Nutzer-Wahl) | Werte | Regel |
|---|---|---|---|
| **Wort erscheint** | ein Tick-Transient pro Wort: `tick50` (Hook), `tick_top` (Director-Szene), `tick_metal` (Rest, cut 0,04, fo 0,015) | Wort-Tick −17, cut 0,12 | gleicher Tick pro Textblock, erst beim nächsten Block wechseln (L0054) |
| **Wort wird buchstabenweise geschrieben** („this", „director") | ein Klick pro Buchstabe: `tick50` (‚this' 2,70/2,77/2,88/2,95 s), Cutter-Klicks `knf_1..7` (‚director' 5,80–6,27 s im Abstand 0,06–0,07 s) | −15 … −14, cut 0,10–0,12 | Rassel-Dateien nur bei echtem Tippen |
| **Tippen in ein Feld** | `v_text_keyboard_writing_02` | −14, cut = Tippdauer (z. B. 19,72 s, ss 0,3, cut 0,62, fo 0,12) | endet mit dem Tippen |
| **Zeichen-Reihe getippt (Titel)** | `text_l3` kurz pro Wort | −22, cut 0,14, fo 0,05 | |
| **Kamera kippt im Intro** | `v_es_bass_rolling` (ES Bass Rolling, Variante T3) | −10, Peak-Anker, ss = peak − 0,5, cut 1,4, fo 0,45 | dumpf, tief |
| **Fahrt zum Monitor** | `whoosh4` mit lp 1500 Hz (M2) | −10, cut 1,4 | nie zweimal derselbe Sound hintereinander |
| **Zoom-through in den Monitor** | Schicht D15L: `airy_slice` (ss 1,3, cut 0,8, fo 0,25) + `whoosh4` (cut 1,8) + `washed` (onset, cut 1,4), alle lp 1500 Hz | −13 / −11 / −16 bei 3,58 / 3,60 / 3,62 s (Naht 3,64 s) | Nutzer: „stark, nicht subtil" → +4 dB gegenüber D15 |
| **jede andere Kamerabewegung** (`moves2.json`: Bewegungsenergie > 2,0, ≥ 6 Frames) | lang (> 1,5 s): `v_whoosh_slide_transition_whoosh_01` −22 (cut 1,3, fo 0,4); schnell (Peak > 8): `v_whoosh_paper_fast_whoosh` −19; sonst `v_whoosh_fast_whoosh` −21 | Anker = Spitzentempo der Bewegung | „JEDE Kamerabewegung braucht einen Whoosh" (Nutzer 15.11.) |
| **lange Fahrt (≥ 1 s)** | zusätzlich `v_foley_rustle_whoosh` als Textur | −27 | |
| **große Landung (Bewegungs-Peak > 25)** | `v_popup_drum_flam_low` 0,03 s vor Bewegungsende | −25, cut 0,5 | |
| **Zoom-out** | dreischichtig: langer Whoosh + körnige Luft + leiser Schlag beim Stehen; Tafel → Büro: `v_cinematic_whoosh` lp 3000 (−13, back 0,8, cut 1,6) | | Zoom-outs nie ohne Sound (L0059) |
| **Fahrt in den PC** | `v_whoosh_slide_transition_whoosh_01` lp 2500 | −14, cut 1,0 | |
| **langsamer Schwenk über die Pinnwand** (7,0–8,7 s) | `v_es_hollow_low` rate 0,85, lp 3000 (Q2), Peak 7,85 s | −20, ss = peak − 0,9, cut 1,9, fi 0,5, fo 0,6 | eigener langer Whoosh |
| **wiederholte Objekte** (6 Zettel) | ein Papier-Sound `v_whoosh_slide_appear` (N2) | −12, cut 0,6, fo 0,25, rate 1,0/1,06/0,95/1,1/0,98/1,04, pan −0,3/0,25/−0,15/0,35/−0,35/0,1 | v64-Regel: nur jedes 2. vertonen, ≥ 3 Dateien, Pitch 0,85–1,3, Pan wechselnd (L0057); v2: ein Sound, aber Pitch/Pan variiert |
| **Auftritt ohne Text** (v2) | Pop passend zur Welt: Zettel `v_tiles_paper_tiles_01` (6–11 s), Script/Storyboard `v_popup_marimba_dampened_hit` (23–30 s), Videowand/YouTube `v_tiles_glass_tap_tiles_02` (35–47 s), Kommentare `v_popup_cute_popup_02` (≥ 47 s), sonst `v_popup_liquid_popup_02` | −23 (große Bewegung) / −26, cut 0,5 | nicht in Text-Fenstern (± 0,3 s) |
| **UI-Element erscheint** (Suchleiste) | `v_whoosh_airy_whoosh_04` lp 3000 (−15) + `v_popup_digital_popup_01` (−19) | B1 | |
| **„Thinking…"** | `ld_ui_loading` | −18, cut 1,3, fi 0,05, fo 0,3 | Lade-Sound statt Bleep |
| **Audio-Spur / Waveform** | `v_text_low_wobbly_text` (W3) | −20, cut 0,8, fo 0,3 | |
| **Zähler** | `counter`, ein Tick pro Zahlwechsel aus der Easing-Kurve | ≥ 45 ms Abstand, Pitch/Pegel steigend, letzter Tick exakt auf der Endzahl (L0058) | |
| **Bedeutungs-Sounds** | SLOP = `error50`, Blitz = `cam_flash`, Glitch = `glitch50`; Klappe → Cartridge = `el_premium` (ElevenLabs) | bleiben bei jedem Library-Wechsel | |
| **Schrei durchs Megafon** | `el_megaphone_cut` („Cut!", ElevenLabs), X4 bei 6,63 s | −21, cut 1,2, fo 0,6 | leise, unter der VO |
| **dunkler Impact** | `impact_dark` | max ~3× pro Minute, nur auf den größten Beats; sonst washed/thud/error variieren (L0061) | |

**Tabu:** Riser und alles mit Aufbau > 0,25 s (Reverse-Swoosh, Suckback, Glitch-Crescendo, steigender UI-Ton); hohe Töne > 4 kHz nach Übergängen max 0,15 s (L0055). Peak-Anker mit `cut` < Peak spielt nur den Anlauf und ist damit ein versteckter Riser.

## 4. Ambience-Betten (v2, `data/amb_v2.json`)

| Bett | Datei | t0–t1 (s) | db (Gain) | fi / fo | Zweck |
|---|---|---|---|---|---|
| Feld | `field04` | 0–4,3 | +3 | 0,15 / 0,9 | Intro im Freien |
| Meer | `waves` | 1,3–4,3 | +8 | 0,6 / 0,9 | Schreibtisch am Meer (Variante B von Nutzer gewählt) |
| Lampen-Brummen | `el_lamp_hum` | 3,55–6,95 | −6 | 0,25 / 0,4 | Regie-Studio |
| Set-Atmo | `el_set_ambience` | 3,55–6,95 | +26 | 0,3 / 0,4 | Studio, Crew-Murmeln (Datei sehr leise) |
| Schweben | `el_icon_hover` | 3,6–6,95 | −5 | 0,35 / 0,4 | Voxel-Regisseur schwebt |
| PC-Raum Lampe | `el_lamp_hum` | 10,9–13,5 | −9 | 0,6 / 0,4 | Büro (tag pcroom) |
| PC-Raum Nacht | `night_field` | 10,9–13,5 | −2 | 0,6 / 0,4 | Büro |

Gemessene Faustregel aus der Referenz (a 3D-world creator): Ticks 3–5 kHz Zentroid, < 100 ms, ~14–19 dB unter der VO; Whooshes 200–500 ms fast auf VO-Pegel; eine luftige Schicht 10–20 dB unter der VO, damit Lücken nie ganz still sind. Dichte ~1,65 Transienten/s (v39 mit ~1,1/s wurde abgelehnt).

## 5. Alle verwendeten Sound-Dateien (Namen, Pack, Lizenz)

Nur Namen. Die Dateien liegen in Nutzer-Sammlung `Sound effekte/` und werden **nicht** weitergegeben. Die Library-Regel `licenses/rules.json` stuft `/Sound effekte/` als *private* ein. „v64/v83" = in welchem Stand benutzt, Zahl = Anzahl Cues in v83 (`cues_v2.json`).

| Cue-Name | Originaldatei | Pack / Quelle | Lizenz-Status | v83 |
|---|---|---|---|---|
| tick_metal | ES_Mechanical, Click, Small, Ticking, Close, Metallic 01 | Epidemic Sound | Abo-Lizenz, keine Weitergabe | 55 |
| tick50 | Tick.wav | „50 SFX pack☠️" | Herkunft/Lizenz unklar → privat | 24 |
| deepdry | (lib2, Quelle „ask ai [sfx] / new sfx") | ask-ai-Pack | unklar → privat | 9 |
| click1, click2 | (lib2) | ask-ai-Pack | unklar → privat | 7 / 7 |
| click50 | Click 02.wav | 50 SFX pack | unklar → privat | 7 |
| text_l3, text_l2, text_all | (lib2) | ask-ai-Pack | unklar → privat | 7 / 1 / 1 |
| impact_dark | (lib2) | ask-ai-Pack | unklar → privat | 4 |
| whoosh4, washed | (lib2) | ask-ai-Pack | unklar → privat | 2 / 1 |
| airy_slice | Airy slice.wav | 50 SFX pack | unklar → privat | 1 |
| counter | Game Counter or Digital Data Readout Sound Pack (1).mp3 | Einzeldatei in Sound effekte/ | unklar → privat | 3 |
| error50 | Error.wav | 50 SFX pack | unklar → privat | 1 |
| cam_flash | Camera Flash.wav | 50 SFX pack | unklar → privat | 1 |
| glitch50 | virtual_vibes-glitch-sound-effect-hd-379466.mp3 | 50 SFX pack (Dateiname deutet auf Pixabay) | prüfen → privat | 1 |
| el_premium | el_premium.mp3, Prompt in `data/elevenlabs_prompts_v64.json` | ElevenLabs generiert | Paid-Plan-Output, Status „unchecked" | 1 |
| el_megaphone_cut, el_lamp_hum, el_set_ambience, el_icon_hover | *.mp3, Prompts in `data/elevenlabs_prompts_v2.json` | ElevenLabs generiert (eleven_text_to_sound_v2) | Paid-Plan-Output, „unchecked" | 1 + Betten |
| v_* (alle mit `v_`-Präfix außer v_es_*/v_cinematic_*) | UI…_Ocular_Vector.wav, z. B. v_whoosh_paper_fast_whoosh = „UIMvmt_WHOOSH-Paper Fast Whoosh" (9), v_whoosh_slide_appear = „Slide Appear" (8), v_whoosh_fast_whoosh = „Fast Whoosh" (7), v_tiles_glass_tap_tiles_02 (6), v_whoosh_airy_tonal_whoosh_02 (5), v_whoosh_fast_whoosh_granular (5), v_popup_drum_flam_low (4), v_popup_digital_popup_01, v_whoosh_light_whoosh_03, v_hover_simple_hover_01, v_whoosh_airy_whoosh_04, v_popup_marimba_dampened_hit (je 3), v_transition_granular_transition_02, v_bleep_digital_bleep_01, v_whoosh_slide_transition_whoosh_01, v_text_keyboard_writing_02, v_whoosh_tonal_whoosh_01, v_whoosh_digital_light_whoosh (je 2), v_transition_airy_transition_fast, v_transition_flangy_whoosh_fast, v_popup_liquid_popup_02, v_text_low_wobbly_text, v_transition_lush_tonal_transition_02, v_foley_rustle_whoosh, v_whoosh_airy_whoosh_01 (je 1) | **Ocular Sounds „Vector"** (Vector – Designed, 1136 wav) | gekauft, keine Weitergabe | 78 |
| v_es_bass_rolling | ES_Futuristic, Whoosh, Bass Rolling 02 | Epidemic Sound | Abo-Lizenz | 1 |
| v_es_hollow_low | ES_Swooshes, Whoosh, Classic, Hollow, Low, Long | Epidemic Sound | Abo-Lizenz | 1 |
| knf_1 … knf_7 | Einzelklicks aus ES_Mechanical, Click, Utility Knife, Blade Clicks, Plastic, Metal 02 (`split_hits.py`) | Epidemic Sound | Abo-Lizenz | 8 |
| tick_top | Sound effekte/tick.wav | unbekannt | unklar → privat | 6 |
| v_cinematic_whoosh | new sfx/whosh/cinematic whoosh.mp3 | unbekannt | unklar → privat | 1 |
| ld_ui_loading | UI Data Loading Sound Effect.mp3 | unbekannt (Einzeldatei) | unklar → privat | 1 |
| field04 (Bett) | AMBGras_FIELD-Day Ambience Field Loop 04_Ocular_The Provence | **Ocular Sounds „The Provence"** | gekauft, keine Weitergabe | Bett |
| night_field (Bett) | vermutlich AMBGras_FIELD-Night Ambience Field Loop 01_Ocular_The Provence (README: „Night Field"; nicht verifiziert) | Ocular The Provence | gekauft | Bett |
| waves (Bett) | ES_Waves, Sea, Beach, Punta Allen, Sian Ka An Biosphere Reserve, Mexico | Epidemic Sound | Abo-Lizenz | Bett |

Nur in v64 (in v2 durch Vector ersetzt): whoosh1/2/3/5/6, whoosh_int, gran_whoosh, gran1, hover, digital, iface_open, iface_rev (ask-ai-Pack), slide_woosh, slice_woosh, gone_fast (50 SFX pack).

## 6. Freier Ersatz pro Kategorie (ohne Nutzer-Packs)

`<director>/scripts/sfx_synth.py` (kostenlos, eigene Lizenz, deterministisch), `sfx_gen.py` (ElevenLabs, kostet Credits, nur mit `--send`). **Achtung L0052:** Nutzer lehnte synthetische SFX in diesem Projekt ab („passt finde ich null"). Der Synth ist nur Platzhalter zum Timing-Bauen. Für die Abgabe braucht es echte Sounds aus einer Library, die der Nutzer selbst lizenziert hat, oder ElevenLabs.

| Kategorie | Synth-Platzhalter | Generiert (ElevenLabs-Prompt-Idee) |
|---|---|---|
| Wort-Tick | `sfx_synth.py make tick` | „single dry metallic tick, very short, no reverb" |
| Buchstaben-Klick | `make click` | „utility knife blade click, single, dry" |
| Pop / Auftritt | `make pop` | „soft wooden/paper pop, single, dry" |
| Whoosh normal | `make whoosh_up` / `whoosh_down` | „short airy whoosh, dry, no music" (0,5 s) |
| Swipe / Whip | `make swoosh` | „fast whip pan swish, dry" |
| tiefer Whoosh (große Fahrt) | `whoosh_down` + `lp` im Mixer 1500 Hz | „deep low rolling bass whoosh, cinematic, no riser" |
| Landung / Impact | `make soft_impact` | „dull deep thud, short tail" |
| Riser | `riser` existiert, **hier verboten** | – |
| Glitch | `make glitch` | – |
| Ambience | – (kein Synth-Rezept) | Prompts aus `data/elevenlabs_prompts_v2.json` (Lampen-Brummen, Set-Atmo, Schweben) |
| Megafon-„Cut!" | – | Prompt in `data/elevenlabs_prompts_v2.json` |

Synth-Dateien in den Mixer bringen: `SFX_LIB3=lib3 python3 code/sound/add_lib3.py <name> <datei.wav>` (legt `_meta.json`/`_quellen.json` an; beide Dateien müssen vorher als `{}` existieren).
