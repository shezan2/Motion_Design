"""v2: cues_all (v64, 197) -> Vector-Sounds tauschen + fehlende Bewegungen/Auftritte ergaenzen -> cues_v2.json
Bibliotheks-Kopie: Pfade per Umgebung. Laeuft nur mit den Metadaten der lizenzierten Libraries (lib2/_meta.json,
lib3/_meta.json, erzeugt von build_lib3.py / add_lib3.py / split_hits.py aus den eigenen Pack-Dateien).
  CUES_V64=data/cues_all.json EVENTS=data/events.json MOTION=data/motion.npy MOVES=data/moves2.json \
  SFX_LIB2=lib2 SFX_LIB3=lib3 OUT=cues_v2.json python3 build_cues_v2.py
Varianten-Schalter (Nutzer-Wahl = Default): ZOOM=D15L INTRO=T3 MOVE2=M2 CLAUDE_TXT=P4 DIR_TXT=E3 CUTX=X4 NOTES=N2 PAN=Q2
SEG=MIX BAR=B1 LOAD=L1 WAVE=W3 TEXT_BOOST=3"""
import os
_E = os.environ.get
CUES_V64, EVENTS, MOTION, MOVES = _E('CUES_V64', 'data/cues_all.json'), _E('EVENTS', 'data/events.json'), _E('MOTION', 'data/motion.npy'), _E('MOVES', 'data/moves2.json')
LIB2M, LIB3M, OUT = _E('SFX_LIB2', 'lib2') + '/_meta.json', _E('SFX_LIB3', 'lib3') + '/_meta.json', _E('OUT', 'cues_v2.json')
import json, numpy as np
c = json.load(open(CUES_V64)); ev = json.load(open(EVENTS)); g = np.load(MOTION)
# Nutzer 14.11.: Text 'What if' (t < 1.4 s) behaelt die v64-Sounds
# Nutzer 14.11. R4: Text-Einblendungen ueberall wie 'What if' (v64-Ticks/Klicks), Vector nur fuer Rest
KEEP = {'counter', 'error50', 'cam_flash', 'glitch50'}          # Bedeutungs-Sounds (Zaehler, SLOP, Blitz, Glitch) bleiben
MAP = {'tick_metal': 'tick_metal', 'tick50': 'tick50', 'click50': 'click50',
 'click1': 'click1', 'click2': 'click2', 'hover': 'v_hover_simple_hover_01',
 'digital': 'v_bleep_digital_bleep_01', 'iface_open': 'v_popup_digital_popup_01', 'iface_rev': 'v_foley_reversed_tape',
 'text_l3': 'text_l3', 'text_l2': 'text_l2', 'text_all': 'text_all',
 'deepdry': 'deepdry', 'impact_dark': 'impact_dark',
 'whoosh1': 'v_whoosh_light_whoosh_03', 'whoosh2': 'v_whoosh_fast_whoosh', 'whoosh3': 'v_whoosh_paper_fast_whoosh',
 'whoosh4': 'v_whoosh_airy_whoosh_04', 'whoosh5': 'v_whoosh_digital_light_whoosh', 'whoosh6': 'v_whoosh_airy_tonal_whoosh_02',
 'whoosh_int': 'v_whoosh_tonal_whoosh_01', 'gran_whoosh': 'v_whoosh_fast_whoosh_granular', 'gran1': 'v_transition_granular_transition_02',
 'airy_slice': 'v_transition_airy_transition_fast', 'washed': 'v_whoosh_airy_whoosh_01', 'slide_woosh': 'v_whoosh_slide_appear',
 'slice_woosh': 'v_whoosh_paper_fast_whoosh', 'gone_fast': 'v_transition_flangy_whoosh_fast', 'el_premium': 'el_premium'}
out = []
for n, t, anc, db, *o in c:
    o = dict(o[0]) if o else {}
    if n in KEEP or t < 1.4: out.append([n, t, anc, db, o]); continue
    if MAP[n] == n: out.append([n, t, anc, db, o]); continue
    o.pop('ss', None); out.append([MAP[n], t, anc, db, o])
# Szenen-Kontext fuer neue Auftritte (Pop-Sound passend zur Welt)
def pop(t):
    if 6 <= t < 11: return 'v_tiles_paper_tiles_01'           # Pinnwand: Zettel
    if 23 <= t < 30: return 'v_popup_marimba_dampened_hit'     # Script/Storyboard
    if 35 <= t < 47: return 'v_tiles_glass_tap_tiles_02'       # Video-Wand / YouTube
    if t >= 47: return 'v_popup_cute_popup_02'                 # Kommentare / Prozent
    return 'v_popup_liquid_popup_02'
add = []
for t, k in ev['local']:
    add.append([pop(t), t, 'onset', -23 if k > 6 else -26, {'cut': 0.5}])
W = ['v_whoosh_light_whoosh_01', 'v_whoosh_airy_whoosh_03', 'v_whoosh_light_whoosh_05', 'v_whoosh_slide_transition_whoosh_01']
ct = lambda: np.array([x[1] for x in out + add])
for i, (a, b, pk) in enumerate(ev['moves']):
    tp = (int(a*30) + int(np.argmax(g[int(a*30):int(b*30)]))) / 30
    near = [x for x in out if x[0].startswith('v_whoosh') or x[0].startswith('v_transition')]
    has = any(a - 0.3 <= x[1] <= b + 0.1 for x in near)
    if not has: add.append([W[i % 4], round(tp, 2), 'peak', -22, {}])          # Bewegung ohne Whoosh
    elif b - a >= 1.0: add.append(['v_foley_rustle_whoosh', round(tp, 2), 'peak', -27, {}])   # lange Fahrt: Textur-Schicht
for a, b, pk in ev['moves']:            # grosse Fahrten: Landung bekommt einen tiefen Aufsetzer
    if pk > 25 and not any(abs(x[1] - b) < 0.2 and x[0] in ('v_popup_drum_flam_low', 'v_foley_disk_mechanism_close') for x in out + add):
        add.append(['v_popup_drum_flam_low', round(b - 0.03, 2), 'onset', -25, {'cut': 0.5}])
# --- Nutzer 14.11. Runde 2 ---
import os
cues = out + add
cues = [x for x in cues if not (x[1] < 1.6 and x[0].startswith('v_'))]          # Anfang 'What if' + '...' exakt wie v64 (keine neuen Layer)
cues = [x for x in cues if not (13.0 < x[1] < 15.0 and x[0] in ('v_text_keyboard_writing_short_01', 'v_popup_liquid_popup_02'))]
cues.append(['text_l3', 13.62, 'onset', -24, {'cut': 1.45, 'fo': 0.15}])        # Tippen 'make me a cool motion video' wie v64
ZOOM = {  # Nutzer: A-D alle nicht gut -> einfacher Whoosh/Swoosh (W1-W5)
 'W1': [['v_whoosh_light_whoosh_03', 3.61, 'peak', -17, {'cut': 1.3, 'fo': 0.4}]],
 'W2': [['v_whoosh_fast_whoosh', 3.61, 'peak', -17, {}]],
 'W3': [['v_whoosh_slide_transition_whoosh_01', 3.61, 'peak', -17, {'cut': 1.3, 'fo': 0.4}]],
 'W4': [['v_whoosh_airy_whoosh_05', 3.61, 'peak', -17, {'cut': 1.2, 'fo': 0.4}]],
 'W5': [['slide_woosh', 3.61, 'peak', -16, {}]],
 # Nutzer: v64-Zoom war besser, aber dumpfer -> D mit Tiefpass (lp in Hz), Pegel +2 dB gegen den Hoehenverlust
 'D3k': [['airy_slice', 3.58, 'peak', -18, {'ss': 1.3, 'cut': 0.8, 'fo': 0.25, 'lp': 3000}], ['whoosh4', 3.6, 'peak', -16, {'cut': 1.8, 'lp': 3000}], ['washed', 3.62, 'onset', -21, {'cut': 1.4, 'lp': 3000}]],
 'D15': [['airy_slice', 3.58, 'peak', -17, {'ss': 1.3, 'cut': 0.8, 'fo': 0.25, 'lp': 1500}], ['whoosh4', 3.6, 'peak', -15, {'cut': 1.8, 'lp': 1500}], ['washed', 3.62, 'onset', -20, {'cut': 1.4, 'lp': 1500}]],
 # Nutzer: D15 gewaehlt, aber lauter (starker Szenenwechsel, nicht subtil) -> +4 dB
 'D15L': [['airy_slice', 3.58, 'peak', -13, {'ss': 1.3, 'cut': 0.8, 'fo': 0.25, 'lp': 1500}], ['whoosh4', 3.6, 'peak', -11, {'cut': 1.8, 'lp': 1500}], ['washed', 3.62, 'onset', -16, {'cut': 1.4, 'lp': 1500}]],
 # Fahrt in den Bildschirm (3.3-3.8 s): Varianten
 'A': [['v_transition_liquid_transition_slow', 3.6, 'peak', -18, {'cut': 1.6, 'fo': 0.4}], ['v_popup_drum_flam_low', 3.77, 'onset', -25, {'cut': 0.5}]],
 'B': [['v_transition_big_transition_whoosh', 3.6, 'peak', -19, {'cut': 1.8, 'fo': 0.5}]],
 'C': [['v_transition_data_transfer_short', 3.6, 'peak', -19, {}], ['v_whoosh_fast_whoosh_granular', 3.6, 'peak', -21, {}]],
 'D': [['airy_slice', 3.58, 'peak', -19, {'ss': 1.3, 'cut': 0.8, 'fo': 0.25}], ['whoosh4', 3.6, 'peak', -18, {'cut': 1.8}], ['washed', 3.62, 'onset', -22, {'cut': 1.4}]]}
cues = [x for x in cues if not (3.3 <= x[1] <= 3.8 and x[0] not in ('v_click_stylized_click', 'tick50'))] + ZOOM[os.environ.get('ZOOM', 'D15L')]
# Nutzer R5: Text-Einblendungen klingen nur mit v64 'deepdry'/'impact_dark' richtig; neue Vector-Layer dort raus, Text-Gruppe lauter
T = ('tick_metal', 'tick50', 'click50', 'click1', 'click2', 'text_l3', 'text_l2', 'text_all', 'deepdry', 'impact_dark')
ts = sorted(x[1] for x in c if x[0] in T); win = []
for t in ts:
    if win and t - win[-1][1] < 0.6: win[-1][1] = t
    else: win.append([t, t])
newnames = set(x[0] for x in add)
cues = [x for x in cues if not (x in add and any(a - 0.3 <= x[1] <= b + 0.3 for a, b in win))]
TEXT_BOOST = float(os.environ.get('TEXT_BOOST', 3))
cues = [[n, t, a, d + (TEXT_BOOST if n in T else 0), o] for n, t, a, d, o in cues]
# Nutzer R6 (15.11.): JEDE Kamerabewegung braucht einen Whoosh -- auch im Intro und in Text-Fenstern
mv = json.load(open(MOVES))
isW = lambda n: any(k in n for k in ('whoosh', 'woosh', 'transition', 'gran', 'slice', 'washed', 'gone_fast', 'el_premium', 'airy', 'swoosh'))
for a, b, tp, pk in mv:
    if any(isW(x[0]) and a - 0.25 <= x[1] <= b + 0.1 for x in cues): continue
    if a < 1:   # Intro-Kippen: Varianten I1-I5 (Nutzer: lauter, 5 Beispiele)
        DV = {  # Nutzer: alle I1-I5 zu hell -> tiefer (lp = Tiefpass Hz, rate < 1 = tiefer gepitcht)
         'T1': ['whoosh4', {'cut': 1.4, 'lp': 1500}],
         'T2': ['v_es_hollow_low', {'rate': 0.75, 'lp': 2500, 'cut': 1.4}],
         'T3': ['v_es_bass_rolling', {'cut': 1.4}],
         'T4': ['v_es_bassy_fire', {'cut': 1.4}],
         'T5': ['v_whoosh_airy_whoosh_05', {'rate': 0.65, 'lp': 2000, 'cut': 1.4}]}
        iv = os.environ.get('INTRO', 'T3')
        if iv in DV:
            nm, o = DV[iv]; mm = json.load(open(LIB3M)).get(nm) or json.load(open(LIB2M))[nm]
            o = dict(o, ss=max(0, round(mm['peak'] - 0.5, 2)), fo=0.45); cues.append([nm, tp, 'peak', -10, o]); continue
        IV = {'I1': 'v_whoosh_airy_whoosh_05', 'I2': 'v_es_organic_muffled', 'I3': 'v_es_hollow_low', 'I4': 'v_cinematic_whoosh', 'I5': 'v_el_whoosh_push'}
        nm = IV[os.environ.get('INTRO', 'I1')]; pk3 = json.load(open(LIB3M))[nm]['peak']
        cues.append([nm, tp, 'peak', -11, {'ss': max(0, round(pk3 - 0.45, 2)), 'cut': 1.2, 'fo': 0.4}])   # Sammel-Dateien: ab kurz vor dem Peak schneiden   # Intro: Bild kippt runter auf 'What if'
    elif b - a > 1.5: cues.append(['v_whoosh_slide_transition_whoosh_01', tp, 'peak', -22, {'cut': 1.3, 'fo': 0.4}])
    elif pk > 8: cues.append(['v_whoosh_paper_fast_whoosh', tp, 'peak', -19, {}])
    else: cues.append(['v_whoosh_fast_whoosh', tp, 'peak', -21, {}])
# Nutzer 15.11.: Fahrt 'What if' -> Bildschirm (1.45-2.05 s, Peak 1.75): Varianten M1-M5, ersetzt die beiden Granular-Whooshes
def deep(nm, t, db, o):
    mm = json.load(open(LIB3M)).get(nm) or json.load(open(LIB2M))[nm]
    return [nm, t, 'peak', db, dict(o, ss=max(0, round(mm['peak'] - 0.5, 2)), fo=0.45)]
MV = {'M1': [deep('v_es_bass_rolling', 1.75, -10, {'cut': 1.4})],
      'M2': [deep('whoosh4', 1.75, -10, {'cut': 1.4, 'lp': 1500})],
      'M3': [deep('v_es_hollow_low', 1.75, -10, {'rate': 0.75, 'lp': 2500, 'cut': 1.4})],
      'M4': [deep('v_wind_impact_whoosh', 1.75, -10, {'cut': 1.6})],
      'M5': [deep('v_es_bassy_fire', 1.75, -10, {'cut': 1.4})]}
mvv = os.environ.get('MOVE2', 'M2')
if mvv in MV:
    cues = [x for x in cues if not (1.6 <= x[1] <= 1.8 and x[0] in ('v_transition_granular_transition_02', 'v_whoosh_fast_whoosh_granular'))] + MV[mvv]
# Nutzer 15.11.: Text 'Claude could make this' (Woerter 2.0/2.4/2.6/2.76, 'this' rot) -- Varianten C1-C5 statt tick_metal + deepdry
WT = [2.0, 2.4, 2.6, 2.76]
def w(n, t, db, **o): return [n, t, 'onset', db, o]
CV = {'C1': [w(f'v_tiles_percussive_tonal_tiles_0{i+1}', t, -17, cut=0.4) for i, t in enumerate(WT[:3])] + [w('v_tiles_percussive_tonal_tiles_04', 2.76, -14, cut=0.5), w('v_popup_drum_flam_low', 2.78, -14, cut=0.6)],
      'C2': [w(f'v_popup_liquid_popup_0{i+1}', t, -17, cut=0.4) for i, t in enumerate(WT[:3])] + [w('v_popup_organic_popup', 2.76, -14, cut=0.4), w('deepdry', 2.78, -17, cut=1.2)],
      'C3': [w(f'v_click_keyboard_click_0{i+1}', t, -15, cut=0.3) for i, t in enumerate(WT[:3])] + [w('v_foley_wood_blocks_01', 2.76, -13, cut=0.6)],
      'C4': [w('z_pop_notification', t, -17, cut=0.4, rate=r) for t, r in zip(WT[:3], (1.0, 1.12, 1.26))] + [w('z_pop_notification', 2.76, -14, cut=0.4, rate=1.4), w('s_dark_gravel_hit', 2.78, -15, cut=0.8)],
      'C5': [w('v_popup_marimba_dampened_hit', t, -17, cut=0.5, rate=r) for t, r in zip(WT[:3], (1.0, 1.12, 1.26))] + [w('v_popup_drum_double_hit_high', 2.76, -14, cut=0.6)]}
# Runde 2: nur Clicks / echte Text-Sounds, kein Keyboard/Typewriter
CV.update({
 'K1': [w('click1', t, -22, cut=0.2, rate=r) for t, r in zip(WT[:3], (1.0, 1.08, 1.16))] + [w('click1', 2.76, -19, cut=0.2, rate=1.24), w('deepdry', 2.78, -17, cut=1.2)],
 'K2': [w(f'v_click_tonal_click_0{i+2}', t, -17, cut=0.4) for i, t in enumerate(WT[:3])] + [w('v_click_tonal_click_07', 2.76, -14, cut=0.5)],
 'K3': [w('a_text_short', t, -17, cut=0.35) for t in WT[:3]] + [w('a_text_all', 2.76, -14, cut=0.9)],
 'K4': [w(f'es_select_0{i+1}', t, -17, cut=0.3) for i, t in enumerate(WT[:3])] + [w('es_msg_confirm', 2.76, -14, cut=0.6)],
 'K5': [w('click50', t, -16, cut=0.3) for t in WT[:3]] + [w('v_click_digital_click_03', 2.76, -14, cut=0.4)]})
# Runde 3 (Nutzer-Quellen): Woerter 2.0/2.4/2.55, rotes 'this' wird geschrieben -> ein Klick pro Buchstabe 2.70/2.77/2.88/2.95
WW = [2.0, 2.4, 2.55]; TL = [2.70, 2.77, 2.88, 2.95]
def seq(names, db, cut=0.12):
    return [w(names[i % len(names)], t, db, cut=cut) for i, t in enumerate(WW)] + [w(names[(i+3) % len(names)], t, db + 2, cut=cut) for i, t in enumerate(TL)]
CV.update({
 'P1': seq(['mc1_1', 'mc1_2', 'mc1_3'], -15),                     # ES Metal Click Close Var. 01
 'P2': seq([f'mt2_{i}' for i in range(1, 8)], -15),               # ES Small Ticking Metallic 02
 'P3': seq([f'ph_{i}' for i in range(1, 8)], -15, cut=0.09),      # ES Cellphone Typing, Einzelklicks
 'P4': seq(['tick50'], -17),                                      # 50 SFX pack Tick.wav
 'P5': seq(['tick_top'], -15)})                                   # Sound effekte/tick.wav
# Runde 4: P4 + P5 am besten, P4-'this' (4 Buchstaben-Ticks) nicht ganz -> 3 neue Mischungen
wd = lambda n, db: [w(n, t, db, cut=0.12) for t in WW]
CV.update({
 'Q3': wd('tick50', -17) + [w('tick50', 2.70, -14, cut=0.12)],                                        # 'this' = EIN lauterer Tick
 'Q4': wd('tick50', -17) + [w('tick_top', t, -13, cut=0.12) for t in TL],                             # Woerter Tick.wav, 'this' tick.wav pro Buchstabe
 'Q5': wd('tick_top', -15) + [w('tick_top', 2.70, -12, cut=0.12), w('tick50', 2.70, -16, cut=0.12)]})  # Woerter tick.wav, 'this' = beide Ticks uebereinander
# Runde 5: 3 wirklich neue Klick-Quellen (gleicher Aufbau wie P4/P5)
m3 = json.load(open(LIB3M)); hits = lambda p: sorted(k for k in m3 if k.startswith(p + '_'))
CV.update({'R3': seq(hits('clk'), -15),    # ES Clocks Tick Classic Soft
           'R4': seq(hits('knf'), -15),    # ES Utility Knife Blade Clicks
           'R5': seq(hits('zpc'), -15)})   # Zapsplat Percussive UI clicks 2
# Runde 6: R4 (Cutter) gut, R3 unhoerbar -> 2 neue Quellen
m3 = json.load(open(LIB3M))
CV.update({'S4': seq(hits('mc2'), -15),    # ES Metal Click Close Var. 02
           'S5': seq(hits('tmc'), -9)})   # ES Tick Medium Clocks 02
cv = os.environ.get('CLAUDE_TXT', 'P4')   # Nutzer 15.11.: P4 = 50-SFX Tick.wav pro Wort + pro Buchstabe 'this'
if cv in CV:
    cues = [x for x in cues if not ((x[0] == 'tick_metal' and 1.95 <= x[1] <= 2.8) or (x[0] == 'deepdry' and abs(x[1] - 2.78) < 0.05))] + CV[cv]
# Nutzer 15.11.: Director-Szene 'Not as an editor / as a director' -- 3 neue Text-Sounds (E1-E3); 'director' wird getippt -> Klick pro Buchstabe
DW = [3.8, 4.0, 4.2, 4.4, 5.5, 5.65]; DL = [5.8, 5.87, 5.93, 6.0, 6.07, 6.13, 6.2, 6.27]
m3 = json.load(open(LIB3M)); hits = lambda p: sorted(k for k in m3 if k.startswith(p + '_'))
def dseq(wn, wdb, ln, ldb):
    return [[wn[i % len(wn)], t, 'onset', wdb, {'cut': 0.12}] for i, t in enumerate(DW)] + [[ln[i % len(ln)], t, 'onset', ldb, {'cut': 0.1}] for i, t in enumerate(DL)]
EV = {'E1': dseq(hits('knf'), -15, ['tick50'], -16),            # Cutter-Klicks fuer Woerter, Tick.wav pro Buchstabe 'director'
      'E2': dseq(hits('mc1'), -15, hits('mc1'), -14),           # ES Metal Click Close 01 durchgehend
      'E3': dseq(['tick_top'], -15, hits('knf'), -14)}          # tick.wav fuer Woerter, Cutter-Klicks pro Buchstabe
ev_ = os.environ.get('DIR_TXT', 'E3')   # Nutzer 15.11.: E3
if ev_ in EV:
    cues = [x for x in cues if not (x[0] in ('tick50', 'tick_metal') and 3.75 <= x[1] <= 6.35)] + EV[ev_]
# Nutzer 15.11.: leises 'Cut!' durchs Megafon in der Director-Szene (ElevenLabs gen/el_megaphone_cut.mp3) -- Varianten X1-X3
XV = {'X1': [['el_megaphone_cut', 6.3, 'peak', -22, {'cut': 1.2, 'fo': 0.6}]],     # wenn 'director' steht und das Megafon hochgeht
      'X2': [['el_megaphone_cut', 4.85, 'peak', -22, {'cut': 1.2, 'fo': 0.6}]],    # in der Pause zwischen 'editor' und 'as a'
      'X3': [],
      'X4': [['el_megaphone_cut', 6.63, 'peak', -21, {'cut': 1.2, 'fo': 0.6}]]}   # Nutzer: Megafon geht ab 6,53 s hoch Richtung Kamera, Fahrt ins Megafon 6,67 s
# Nutzer 15.11.: Pinnwand = alles Zettel -> EIN Papier-Sound fuer jeden Zettel (darf sich wiederholen), leichte Pitch-/Pan-Variation
NOTE_T = [7.053, 7.321, 7.59, 7.859, 8.127, 8.396]   # Nutzer: 10.67/10.87 ist der Zoom-out, da kommen keine Zettel mehr -> kein Papier-Sound
NV = {'N1': ('v_whoosh_paper_fast_whoosh', 'peak', -12), 'N2': ('v_whoosh_slide_appear', 'peak', -12), 'N3': ('v_tiles_paper_tiles_01', 'onset', -12)}   # +6 dB: vorher kaum hoerbar (Unterschied N1-N3 nur 1-3 dB)
nv = os.environ.get('NOTES', 'N2')   # Nutzer 15.11.: N2 Slide Appear
if nv in NV:
    nm, an, db = NV[nv]
    cues = [x for x in cues if not (7.0 <= x[1] <= 8.45 and x[0] in ('tick_metal', 'click50', 'tick50', 'click2', 'v_whoosh_paper_fast_whoosh')) and not (x[0] == 'v_tiles_paper_tiles_01' and 10.5 < x[1] < 11)]
    cues += [[nm, t, an, db, {'cut': 0.6, 'fo': 0.25, 'rate': (1.0, 1.06, 0.95, 1.1, 0.98, 1.04, 1.0, 1.08)[i], 'pan': (-0.3, 0.25, -0.15, 0.35, -0.35, 0.1, -0.2, 0.2)[i]}] for i, t in enumerate(NOTE_T)]
# Nutzer 15.11.: langsamer Kameraschwenk ueber die Pinnwand (7.0-8.7 s) braucht eigenen langen Whoosh -- Varianten Q1-Q3
mm3 = json.load(open(LIB3M))
def slow(nm, db, **o):
    pk = mm3[nm]['peak']; return [nm, 7.85, 'peak', db, dict({'ss': max(0, round(pk - 0.9, 2)), 'cut': 1.9, 'fi': 0.5, 'fo': 0.6}, **o)]
QV = {'Q1': [slow('v_whoosh_slide_transition_whoosh_02', -20)],
      'Q2': [slow('v_es_hollow_low', -20, rate=0.85, lp=3000)],
      'Q3': [slow('v_transition_airy_whoosh_long_tail', -20)]}
qv = os.environ.get('PAN', 'Q2')   # Nutzer 15.11.: Q2 Hollow Low
if qv in QV: cues += QV[qv]
# Nutzer 15.11.: 'Umkreisen'-Sound aus N3 war besser -> einziger Unterschied N2/N3 rund um den Kreis ist der Zettel bei 8.396 s: dort Paper Tiles wie in N3
if nv == 'N2' and os.environ.get('N2FIX'):
    cues = [x for x in cues if not (x[0] == 'v_whoosh_slide_appear' and abs(x[1] - 8.396) < 0.01)] + [['v_tiles_paper_tiles_01', 8.396, 'onset', -18, {'rate': 1.04, 'pan': 0.1}]]
# Nutzer 15.11.: Zoom-out zum PC (10.67-12.53) + Raum-Atmo + Fahrt in den PC (12.8-13.67) + 'make me a cool motion video' = KEYBOARD (13.5-14.95)
cues = [x for x in cues if not ((x[0] == 'v_foley_rustle_whoosh' and abs(x[1] - 11.1) < 0.05) or (x[0] == 'v_whoosh_digital_light_whoosh' and abs(x[1] - 13.27) < 0.05) or (x[0] == 'text_l3' and abs(x[1] - 13.62) < 0.05))]
def pk(nm, t, db, back=0.5, **o):
    p = mm3[nm]['peak'] if nm in mm3 else json.load(open(LIB2M))[nm]['peak']
    return [nm, t, 'peak', db, dict({'ss': max(0, round(p - back, 2)), 'fo': 0.45}, **o)]
SV = {'S1': [pk('v_cinematic_whoosh', 11.1, -13, back=0.8, cut=1.6, lp=3000), pk('v_whoosh_slide_transition_whoosh_01', 13.3, -14, cut=1.0, lp=2500),
             ['es_macbook_typing', 13.5, 0.11, -2, {'ss': 0.11, 'cut': 1.45, 'fo': 0.15}]],
      'S2': [pk('v_wind_impact_whoosh', 11.1, -13, back=0.8, cut=1.6), pk('v_es_organic_muffled', 13.3, -13, cut=1.0),
             ['v_text_keyboard_writing_02', 13.5, 'onset', -14, {'cut': 1.45, 'fo': 0.15}]],
      'S3': [pk('v_transition_tonal_granular_downer', 11.1, -14, back=0.6, cut=1.6), pk('v_el_whoosh_push', 13.3, -12, cut=1.0, lp=3000),
             ['v_text_keyboard_writing_04', 13.5, 'onset', -14, {'cut': 1.45, 'fo': 0.15}]]}
SV['MIX'] = SV['S1'][:2] + SV['S2'][2:]   # Nutzer 15.11.: Zoom-out + Zoom-in aus 1, Keyboard aus 2
cues += SV[os.environ.get('SEG', 'MIX')]
# Nutzer 15.11.: Uebergang Editor -> Suchleiste (Editor verschwimmt 18.5-19.0, Leiste da 19.33) -- Varianten B1-B3
#   + 'make it look good' (19.5-20.4) gleiche Tastatur wie 'make me a cool motion video'
cues = [x for x in cues if not ((x[0] == 'v_whoosh_paper_fast_whoosh' and abs(x[1] - 18.95) < 0.05) or (x[0] == 'v_foley_reversed_tape' and abs(x[1] - 19.25) < 0.05) or (x[0] == 'text_l3' and abs(x[1] - 19.68) < 0.05))]
cues.append(['v_text_keyboard_writing_02', 19.72, 'onset', -14, {'ss': 0.3, 'cut': 0.62, 'fo': 0.12}])   # Nutzer: zu lang -> nur solange getippt wird (19,75-20,3)
BV = {'B1': [pk('v_whoosh_airy_whoosh_04', 19.0, -15, cut=1.0, lp=3000), ['v_popup_digital_popup_01', 19.33, 'onset', -19, {'cut': 0.4}]],
      'B2': [pk('v_es_organic_muffled', 19.0, -13, cut=1.0), ['v_foley_slide', 19.3, 'onset', -17, {}]],
      'B3': [['v_foley_reversed_tape', 19.3, 'peak', -15, {'cut': 1.4, 'fo': 0.2}], ['v_click_tonal_click_02', 19.33, 'onset', -18, {'cut': 0.4}]]}
cues += BV[os.environ.get('BAR', 'B1')]
# Nutzer 15.11.: 'Thinking...' (21.0-22.3) = Lade-Sound statt Bleep/Whoosh -- Varianten L1-L3
cues = [x for x in cues if not ((x[0] == 'v_bleep_digital_bleep_01' and abs(x[1] - 21.02) < 0.05) or (x[0] == 'v_whoosh_fast_whoosh' and abs(x[1] - 21.33) < 0.05))]
LV = {'L1': 'ld_ui_loading', 'L2': 'ld_askai_data', 'L3': 'ld_vec_data03'}
lnm = LV[os.environ.get('LOAD', 'L1')]   # Nutzer: L1 UI Data Loading
cues.append([lnm, 21.0, 'onset', -18, {'cut': 1.3, 'fi': 0.05, 'fo': 0.3}])
# Nutzer 15.11.: Szene 30.4-37.4 -- (a) Sound-Spur (Waveform 30.65-31.3) braucht passenden Sound (W1-W3), (b) Sounds klangen abgehackt -> laengere Auslaeufe, (c) Luecken fuellen
WVV = {'W1': ['wave_vo_rev', 30.65, 'onset', -18, {'cut': 0.9}],                                     # rueckwaerts abgespielte Stimme, gefiltert = 'Audio-Spur'
       'W2': ['v_transition_tonal_synth_swell', 30.65, 'onset', -20, {'ss': 0.2, 'cut': 0.9, 'fi': 0.08, 'fo': 0.35}],
       'W3': ['v_text_low_wobbly_text', 30.65, 'onset', -20, {'cut': 0.8, 'fo': 0.3}]}
cues.append(WVV[os.environ.get('WAVE', 'W3')])   # Nutzer 15.11.: W3 Low Wobbly Text
LONG = {('deepdry', 32.3): {'cut': 1.6, 'fo': 0.8}, ('v_whoosh_fast_whoosh_granular', 32.02): {'cut': 1.1, 'fo': 0.4},
        ('v_transition_granular_transition_02', 33.05): {'cut': 1.6, 'fo': 0.6}, ('counter', 33.5): {'cut': 1.7, 'fo': 0.4},
        ('deepdry', 36.88): {'cut': 0.9, 'fo': 0.45}, ('v_bleep_digital_bleep_01', 30.52): {'cut': 0.23}}
for x in cues:
    for (n, t), o in LONG.items():
        if x[0] == n and abs(x[1] - t) < 0.02: x[4] = dict(x[4], **o)
cues.append(['v_transition_lush_tonal_transition_02', 33.3, 'onset', -26, {'ss': 0.1, 'cut': 2.1, 'fi': 0.4, 'fo': 0.7}])   # Klangteppich unter der Video-Wand (33.3-35.4)
cues = sorted(cues + XV[os.environ.get('CUTX', 'X4')], key=lambda x: x[1])
json.dump(cues, open(OUT, 'w'), indent=0)
print(len(c), '->', len(cues))
