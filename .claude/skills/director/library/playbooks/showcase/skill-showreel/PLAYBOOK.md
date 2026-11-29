# Playbook: Skill Showreel („Stop prompting, start directing“)

Ein 51,6 s langes Motion-Reel, das einen Claude-Skill verkauft, indem es selbst das Beispiel ist. Es enthält keinen
einzigen harten Bildwechsel: ein Objekt verwandelt sich ins nächste (Button → ZIP → Ordner → Terminal → Karte → Satz →
Pille → Punkt → Monitor → 3D-Raum → Send-Button → REC-Sucher → Timeline → Fassungsstapel → Ordner → Endkarte).
Gebaut in Remotion (2D, CSS-3D) plus three.js für einen Voxel-Raum, VO von ElevenLabs, Ton frame-genau aus einer Cue-Liste.

Quelle: `<projekte>/Skill Showreel` (README.md mit 21 Feedback-Runden, 26.–27.10.2026).
Code: `code/` (nur eigener Code, keine Medien). Ton: `sound.md`. Korrekturen als Regeln: `lessons.md`.

---

## 1. Steckbrief

| | |
|---|---|
| Länge | 51,6 s (Container 51,648 s) |
| Format | **1920×1080 (16:9), 60 fps**. Achtung: README-Titel und `package.json` sagen noch „9:16 / 1080×1920 / 56 s“, das ist der Stand vor Runde 2. |
| Stil | ref-keynote-ui-Keynote (heller Verlauf `#D8D6D7 → #F3F2EE`, Grau-Tinte `#3A3940`, eine Akzentfarbe pro Szene, Inter) + in Part 3 a 3D-world creator-Kombi (warmer Voxel-Raum in 3D, Typo scharf in 2D darüber) |
| Konzept | „Du hast den Skill wie einen Prompt benutzt. Er ist eine Crew. Du bist der Regisseur.“ Das Reel zeigt am Ende seine eigene Timeline, seine eigenen 16 Feedback-Runden und „0 magic prompts“. |
| Träger (Carrier) | immer EIN Objekt in der Bildmitte, das sich verwandelt; der Blickpunkt bleibt mittig (Kamera führt, Cursor sitzt fast still) |
| Bogen | Problem (Download → Prompt → Slop → „Wrong.“) · Umdeutung (Prompt → Crew) · Beweis (gleicher Skill, anderer Input) · Grenze (was der Skill nicht weiß: Idee, Geschmack) · Anleitung (Brief, Notes, Fassungen) · Auflösung (dieses Reel = 16 Runden Notes, 0 Zauber-Prompts) · CTA |
| Zeitbasis | Szenen rechnen in `g` = 60stel Sekunden (globale Frame-Nummer, keine Sequence-Offsets); alle Einsätze hängen an Wortzeiten (`wg("same", 1)`) |
| VO | ElevenLabs v3, Bibliotheksstimme „Marcus Louis“ (`6lbtrJXRylVZ6EqIQQPT`), 9 Abschnitte, Pausen zwischen Abschnitten 0,45 s |
| Mix | Final −16,6 LUFS, Spitze −2,7 dBFS (README Runde 21) |

**VO-Text** (aus `plan/beats.json`): „You downloaded the skill, typed ‚make me a cool video‘, got slop and blamed the skill.
Wrong. The skill was never the problem. You were using it like a prompt. It's not a prompt. It's a crew. Everything in this
reel: same skill, same Claude, different input. The skill knows timing, easing, transitions, sound design. What it doesn't
know? Your idea. Your taste. That's your job. So stop prompting. Start directing. Give it a script, a reference, a feeling.
Then give notes. Cut faster here. Kill that whoosh. Hold the logo one beat longer. Version one is never the video. This reel?
Five rounds of notes, zero magic prompts. You already have the skill. Now you know how to use it.“

## 2. Abgenommene Fassung

- **Final:** `<projekte>/Skill Showreel/out/SkillReel_v14_final.mp4`
  (H.264 1920×1080 60 fps + AAC, 51,648 s). Bild v11 (Voxel-Part-3), Musik A (Dark Red, durchgehender Abschnitt),
  Sound v6 (v4-Gerüst + Nutzer-CapCut-Pack). Auf Nutzer-Ansage gerendert (Runde 21).
- **Zweite Auslieferung auf Wunsch (Runde 20):** `export_ohne_sfx/SkillReel_ohne_SFX.mp4` (Bild + VO + Musik) und die Stems
  `VO.wav`, `Musik_Dark_Red_geduckt.wav`, `SFX_v4_optional.wav`, `SFX_v6_pack_optional.wav`.
- **Offen:** die VO sagt „Five rounds“, das Bild zählt 16 (`ROUNDS_N = 16` in `Part4.tsx`). `assets/vo/s6b_TEMP.mp3`
  muss mit der echten Zahl neu erzeugt werden. Eine ausdrückliche Abnahme nach dem Final-Render steht nicht im README.
- Vorschau-Stände: `cache/preview/preview_v2 … v14_pack.mp4`.

## 3. Szenen-Tabelle

Zeiten = Sekunden im Final. Im Hook läuft zwischen 1,27 und ~2,9 s der Zeit-Warp (siehe `skill-showreel-hook-time-warp`).
„Transition“ = Datei in `transitions/` (alle `approved`).

| Zeit (s) | Was man sieht | Technik | Engine | Warum | Transition |
|---|---|---|---|---|---|
| 0,00–0,87 | Whop-Produktseite (nachgebaut, Kamera ×1,7), Start direkt auf „Skill File“ (Klick 0,2 s), Kamera fährt zur ZIP-Zeile, Hover-↓ erscheint, Klick | Kamera führt, Cursor bleibt mittig; Kamera-Kriechen 0,0015/60stel | Remotion | Blick muss nicht wandern; kein Banner/Startseiten-Schwenk (Runde 4) | camera-creep-base-layer, cursor-arc-glide, click-press-squash |
| 0,83–1,27 | ↓-Button wird in EINER Form zur ZIP-Datei, Seite blendet weg, Finder wächst ab dem 2. Frame um die ZIP | `DlToZip` Morph 26/60 s MORPH + Lage SETTLE_SOFT | Remotion (SVG) | ZIP darf nie allein stehen; Morph bleibt auf Button-Höhe | morph-button-to-file-icon |
| 1,27–2,9 | Finder (hell, ×2,4), Dateiname blau markiert, Doppelklick, ZIP → Ordner federt, Finder tritt zurück, Terminal fährt von unten ein, Geister-Ordner fliegt im Bogen in die Eingabezeile | Carrier = gezogenes Objekt; Zeit-Warp beschleunigt bis ×1,675 | Remotion | Software-Ablauf ohne Schnitt | skill-showreel-drag-folder-into-terminal, skill-showreel-hook-time-warp |
| 2,26–4,07 | Claude-Code-Terminal (nachgebaut, 1360×720): `@a third-party skill`, „make me a cool video“ wird getippt (2,4/60 s pro Zeichen, Zeichen fällt ein, 2 Frames Akzentfarbe), Enter, „Rendering video…“, Output-Chip poppt | `Typed`, backOut-Pop | Remotion | „typed make me a cool video“ wörtlich zeigen | typed-char-drop-accent, tag-pop-backout |
| 4,07–5,2 | Swipe: Terminal und Slop-Karte hängen aneinander, schieben gemeinsam nach links, Karte federt einmal nach; Slop = absichtlich billig (Comic Sans „COOL VIDEO!!!“, Emojis) | `SWIPE` 24/60 s, Richtungsunschärfe aus der Geschwindigkeit (×0,12, max 48 px) | Remotion | „got slop“; Swipe statt Morph (Runde 13) | swipe-card-hang-settle |
| 5,2–6,5 | Karte tritt zurück, Skill-Chip fällt von oben (SETTLE), wird rot mit ✕-Badge | Drop + Farbwechsel | Remotion | „blamed the skill“ | drop-settle-directional-blur |
| 6,47–7,2 | Karte fährt durch die Kamera (×2,4, Blur 22) → „Wrong.“ (230 px) federt ein, fliegt hoch, der Chip wandert an die Stelle von „skill“ im nächsten Satz | Push-through-Z | Remotion | harter Widerspruch ohne Schnitt | push-through-z-card-to-word, word-exit-rise-blur |
| 7,23–8,77 | „The skill was never the problem.“ (130 px, Wort-Rise), „skill“ als blaue Pille; Punch auf „never“ (+5 %) und „problem“ (+4 %) | `Rise`, Punch + Kriechen | Remotion | Satz steht nie still | word-rise-blur, punch-on-word-creep |
| 8,77–11,2 | Swipe auf eine helle Pill-Eingabe, der Prompt wird einmal getippt; Punch auf „using“/„prompt“, Bernstein-Ring, Pille hebt sich, Tag „prompt“ | Swipe-Paar, SETTLE-Lift, backOut-Tag | Remotion | kein zweites Terminal mit fertigem Text (Runde 10) | swipe-pair-directional-blur, tag-pop-backout |
| 11,23–11,6 | „not“: roter Strich, Text rot, Pille schüttelt, Text weg | Strike + wobble | Remotion | Verneinung sichtbar | skill-showreel-strike-shake-fade |
| 11,6–12,17 | Pille kollabiert zum Punkt (1240 → 76 px) | INOUT 34/60 s | Remotion | Übergabe an die Crew | pill-collapse-to-dot |
| 12,17–13,39 | Crew-Chips (Director, Editor, Motion, Sound design, Color) öffnen sich per Iris mit Spinner, „Your crew is ready.“ tippt | Clip-Path-Iris, gestaffelt | Remotion | „It's a crew“ | chip-iris-reveal-stagger |
| 13,39–14,71 | Crew-Liste staucht sich zu einer Linie, aus der auf „same“ der Skill-Ordner aufgeht | Squash → Rise (SETTLE) | Remotion | ein Objekt, kein Bildwechsel | squash-to-line-container-rise |
| 14,71–17,62 | Name „a third-party skill“ auf „skill“, Claude (Voxel-Maskottchen, 2D-SVG) hüpft auf „Claude“ daneben, drei Inputs (Skript, Referenz-Clip, Notizzettel) fallen in den Ordner, der Ordner federt bei jedem Fang, Pill „+ a script“ … | Fallen IN 10 SETTLE / HOLD 4 / DROP 8 DIVE, Fang-Wobble 5 % | Remotion | „same skill, same Claude, different input“; 3D hier auf Nutzer-Wunsch wieder raus (Runde 13) | drop-into-container-catch, hop-land-squash |
| 17,62–18,6 | alles saugt sich in einen blauen Punkt, der Punkt wird der Monitor, die Kamera zieht aus dem Bildschirm in einen warmen Voxel-Raum (Pixel-Figur hinter dem Tisch, Claude auf dem Tisch, Lampe, Regale mit 5 px Tiefenunschärfe) | DIVE-Kollaps, Kamera K0 (Zoom 5,1) → K1 (1,1) in 70/60 s LAND | three.js über @remotion/three | neue Welt für den neuen Abschnitt (Part 3 v1 „langweilig“, v2 „sieht scheiße aus“) | collapse-dot-becomes-screen |
| 18,5–23,0 | timing / easing / transitions / sound design: je eine Icon-Kachel fliegt im Bogen aus dem Monitor, Kamera whipt auf jede Landestelle, Claude hüpft; 2D-Hero „the skill / knows.“ | 3D-Kacheln + WHIP-Kamera, 2D-Typo | three.js + Remotion | eine Einstellung pro Wort | skill-showreel-icon-card-arc-from-monitor, skill-showreel-hero-line-land |
| 23,0–26,9 | „What“: Kacheln fliegen zurück, Whip mit 9 px Bewegungsunschärfe auf die Figur, Voxel-„?“, Kopf schief; „idea“: „?“ wird Glühbirne mit Punktlicht; „taste“: vier Farbfelder klappen auf dem Tisch hoch | SETTLE-Pops, Punktlicht 0 → 14, Kopf-Neigung am Hals | three.js | Idee und Geschmack als Handlung der Figur | camera-whip-3d-motion-blur, skill-showreel-question-to-bulb |
| 26,9–28,22 | „That's your job“: Kamera zieht auf, Claude dreht sich zur Figur, beide hüpfen; Hero „your job.“ | Kamera K5 INOUT, hop/squash | three.js | Rollen: Skill = Crew, du = Regie | hop-land-squash |
| 28,22–29,77 | Part 3 saugt sich in den Send-Button; vier Zauber-Prompts („make it viral“, „cinematic, 4k“ …) schweben drumherum; „stop“: Pfeil wird ■; „prompting“: die Prompts fallen | DIVE-Sog, Schwerkraft-Fall | Remotion | „So stop prompting“ | suck-into-button, skill-showreel-magic-prompts-fall |
| 29,77–33,65 | „Start“: ■ wird roter REC-Punkt, auf „directing“ wächst daraus ein Regie-Sucher (REC, Timecode, „TAKE 1 · DIRECTED BY YOU“); darin tippt eine Drehbuchseite, ein Referenz-Clip kommt als Bild-im-Bild, „feeling“ flutet das ganze Bild warm | SETTLE_SOFT-Wachsen aus dem Punkt, radiale Flut | Remotion | Brief = Skript + Referenz + Gefühl | rec-dot-grows-viewfinder, color-flood-radial |
| 33,65–39,18 | „Then give notes“: Flut wäscht zurück, Monitor fährt hoch, darunter die Timeline DIESES Reels; jede Note kommt als Kommentar mit Avatar und wird sofort ausgeführt (Trim + Ripple, Whoosh-Clip gelöscht und hörbar abgewürgt, Logo +1 Beat), dann Haken | Edit-Modell mit Playhead-Whips | Remotion | Notes statt Prompts, sichtbar umgesetzt | skill-showreel-note-executed-on-timeline |
| 39,18–41,57 | Monitor wird Karte v1 (Slop), v2…v16 schwingen gedreht ein und stapeln sich in der Tiefe, immer schneller, jede Fassung sauberer | Potenz-Staffel (^0,62), CSS-3D | Remotion | „Version one is never the video“ | skill-showreel-version-stack-accelerating |
| 41,57–45,2 | „This reel?“: oberste Karte wächst und scrubbt durch das echte Reel (Hook/Part 2/Part 3 live gerendert), ringsum die 16 echten Notes aus diesem Projekt; Notes fliegen in den Zähler „16 rounds of notes“, Ziffer rollt auf „0 magic prompts“ | Live-Reel als Komponente, Zähler | Remotion | Beweis mit den echten Zahlen | skill-showreel-notes-into-counter-roll-zero |
| 45,2–47,85 | Reel fällt in den Skill-Ordner (CSS-3D, dreht langsam), „skill“ wird markiert, Tag „you“, Cursor fliegt auf „know“ ein, Doppelklick auf „use“ | SETTLE, Klick-Squash | Remotion | „You already have the skill“ | drop-into-container-catch, click-press-squash |
| 47,85–51,6 | Endkarte: Pixel-Avatar, „video-creator“, Discord-Pill | Rise + Scale-Settle, Push 0,0011/60stel | Remotion | CTA | endcard-rise-scale-settle |

## 4. So baust du das nach

Voraussetzungen: Node ≥ 18, Python 3 mit numpy und Pillow, ffmpeg. Versionen des Originals: Remotion 4.0.290,
React 19.0.0, three 0.171.0, @remotion/three 4.0.290, @react-three/fiber 9.1.2, @react-three/drei 10.0.6
(`code/remotion/three-deps.package.json`). Fiber 9 / drei 10 sind nötig, weil Remotion React 19 erzwingt.

```zsh
C="<bibliothek>/playbooks/showcase/skill-showreel/code"
P=/pfad/zum/neuen/projekt        # alle Python-Tools: aus $P starten oder SHOWREEL_PROJ=$P setzen
mkdir -p $P/{edit/transcripts,plan,assets/{vo,sfx,music},tools,out}
cp $C/tools/*.py $P/tools/
```

1. **Remotion-Projekt anlegen** (frisches Projekt mit eigenem `node_modules`). `code/remotion/src` nach `$P/remotion/src`,
   `tsconfig.json`, `remotion.config.ts`, `tools/*.mjs` dazu. Pakete aus `three-deps.package.json` installieren.
   *Nie* `npm install` in einem Ordner, dessen `node_modules` aus Symlinks besteht (das Original zerstörte so ein fremdes Projekt).
2. **public/ füllen** (nicht in der Bibliothek): `fonts/Inter-{Regular,Medium,SemiBold,Bold}.ttf` (OFL), `grain.png`
   (eigenes Rauschbild), eigener Avatar statt `tim_pixel.png`, eigenes Terminal-Logo statt `ui/cc_mascot.png`.
   Für Part 3: `python3 tools/tim_voxels.py` mit dem eigenen Sprite erzeugt `src/scenes/timVoxels.ts`
   (Zellraster `c`/`o` im Skript für das neue Sprite neu messen).
3. **Skript → VO:** pro Abschnitt `python3 tools/tts.py text.txt assets/vo/sX.mp3 <voice_id>` (kostet Credits).
   Abschnitte in `edit/vo_layout.json` (Vorlage `code/edit/vo_layout.example.json`). Wortzeiten transkribieren
   (Scribe) nach `edit/transcripts/vo_master.json`.
4. **Ein Takt für Bild und Ton:** `python3 tools/cues.py` kürzt jede Abschnittspause auf `GAP` (0,45 s) und schreibt
   `plan/beats.json` + `remotion/src/cues.ts`; die projektspezifischen Zeilen (−0,9-s-Umrechnung, `k <= 2`) vorher anpassen.
   Danach `python3 tools/build_vo.py` (140 ms Ausblende je Abschnitt gegen abgerissene ElevenLabs-Enden).
5. **Szenen bauen:** jede Szene bekommt die globale `g` und holt ihre Einsätze mit `wg(wort, n)`. Bausteine:
   Kurven aus `motion.ts` (`run(g, start, dauer, KURVE)`), `settle(os)` nur für Objekte, Kamera immer ohne Überschwinger
   und mit Grund-Kriechen; Text mit `Rise`/`Typed`; Bewegungsunschärfe mit `DirBlur` aus der Geschwindigkeit.
   Die vier Szenen-Dateien sind Referenz-Implementierungen, keine fertigen Vorlagen (Marken-Inhalte, siehe `meta.json`).
6. **Prüfen vor jeder Vorschau:** `cd remotion && npx remotion studio src/index.ts`; Standbilder
   `node tools/stills.mjs <out> <frames…>` (mit `gl: angle`, sonst kein WebGL); Sprung-Scan `node tools/scan.mjs <out> <von> <bis>`
   und Frame-Differenz; jede Runde aus `lessons.md` als Ja/Nein gegen den Kontaktbogen.
7. **Ton:** Cue-Liste `plan/sfx.json` (Vorlage `code/plan/sfx_final_v6.json`, ein Cue pro echtem Ereignis, Anker Einsatz
   oder Spitze), eigene Sounds unter `assets/sfx/` (siehe `sound.md`), dann `python3 tools/sfx.py`.
   Musik: `python3 tools/music.py a` mit eigener lizenzierter Datei (Pfad, Taktlänge, Offset anpassen).
   Danach Dauer aller Stems per ffprobe gegen die VO prüfen.
8. **Rendern nur auf Ansage:** `npx remotion render src/index.ts SkillReel out/final.mp4 --gl=angle`.

## 5. Was dieses Video gut macht (übertragbar)

- **Ein Objekt trägt jede Naht.** Über alle Szenen der Tabelle kein harter Schnitt. Der Ausgang einer Szene ist das Material der nächsten.
- **Bild am gesprochenen Wort.** Alle Einsätze kommen aus Wortzeiten; Wörter erscheinen 6/60 s vor dem Einsatz.
- **Nie Stillstand.** Grund-Kriechen unter jeder Kamera (2D 0,0007–0,0015 pro 60stel, 3D Gier +0,01°/60stel), Punches multiplikativ obendrauf.
- **Nachfedern nur an Objekten** (`SETTLE` 8 %, `SETTLE_SOFT` 3,5 %), Kamera nie.
- **Das Reel beweist sich selbst:** echte Timeline, echte Notes, echte Rundenzahl.
- **Ton folgt dem Bild-Ereignis,** nicht dem Raster: 103 Cues in 51 s, Mindestabstände pro Klasse, Musik trägt.
