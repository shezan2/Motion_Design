# Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
# Braucht: edit/vo_layout_v3.json (Abschnitte mit Ist-Zeiten), edit/transcripts/vo_master.json (Scribe-Wortzeiten). ANPASSEN: die Zeilen mit "-0.9" (Umrechnung v2->v3-Raster) und "k <= 2" (Hook-Schnitt bleibt) sind projektspezifisch; GAP/TAIL frei waehlbar.
# Pfade: aus dem Projektordner starten oder SHOWREEL_PROJ=/pfad/zum/projekt setzen.
"""Wortzeiten → Abschnitts-Layout mit festen Pausen → plan/beats.json + remotion/src/cues.ts (EINE Quelle fuer Bild und Sound).
Pausen zwischen VO-Abschnitten = GAP (vom letzten Wortende bis zum ersten Wortanfang). Danach: python3 tools/build_vo.py.
Usage: python3 tools/cues.py"""
import os as _os; _os.chdir(_os.environ.get('SHOWREEL_PROJ', '.'))
import json
GAP = 0.45
TAIL = 3.6  # Endkarte nach dem letzten Wort
lay = json.load(open('edit/vo_layout_v3.json'))  # Stand mit Ist-Zeiten
words = [w for w in json.load(open('edit/transcripts/vo_master.json'))['words'] if w.get('type', 'word') == 'word']
# Transkript liegt im v2-Raster (+0,9 s ab dem zweiten Abschnitt) → auf v3 umrechnen
for i, w in enumerate(words):
    off = 0 if i < 4 else -0.9
    w['s'], w['e'] = w['start'] + off, w['end'] + off
secs = lay['sections']
starts = [s['start'] for s in secs]
def sec_of(t):
    k = 0
    for i, s in enumerate(starts):
        if t >= s - 0.05: k = i
    return k
for w in words: w['sec'] = sec_of(w['s'])
shift = [0.0] * len(secs)
for k in range(1, len(secs)):
    prev = [w for w in words if w['sec'] == k - 1]
    cur = [w for w in words if w['sec'] == k]
    if not prev or not cur:
        shift[k] = shift[k - 1]; continue
    gap = cur[0]['s'] - prev[-1]['e']
    # Schnitt mitten im Hook (k=1) bleibt wie freigegeben
    want = gap if k <= 2 else min(gap, GAP)
    shift[k] = shift[k - 1] + (want - gap)
for k, s in enumerate(secs): s['start'] = round(starts[k] + shift[k], 3)
for w in words: w['s'] += shift[w['sec']]; w['e'] += shift[w['sec']]
lay['total'] = round(words[-1]['e'] + TAIL, 2)
json.dump(lay, open('edit/vo_layout.json', 'w'), indent=1)
beats = [{'i': i, 'w': w['text'].strip(',.?'), 't': round(w['s'], 3), 'end': round(w['e'], 3), 'g': round(w['s'] * 60, 1)} for i, w in enumerate(words)]
json.dump({'total': lay['total'], 'words': beats}, open('plan/beats.json', 'w'), indent=1)
ts = ['// Automatisch aus plan/beats.json (tools/cues.py) – nicht von Hand aendern.',
      '// g = Wortbeginn in 60stel-Sekunden. wg("same", 2) = zweites "same".',
      f"export const TOTAL_S = {lay['total']};",
      'export const WORDS: {w: string; g: number; end: number}[] = ['] + \
     [f"  {{w: {json.dumps(b['w'])}, g: {b['g']}, end: {round(b['end'] * 60, 1)}}}," for b in beats] + ['];',
      'export const wg = (w: string, nth = 1): number => {',
      '  const hits = WORDS.filter((x) => x.w === w); // Gross-/Kleinschreibung zaehlt: "The" ≠ "the"',
      '  if (!hits[nth - 1]) throw new Error(`cue ${w} #${nth} fehlt`);',
      '  return hits[nth - 1].g;',
      '};']
open('remotion/src/cues.ts', 'w').write('\n'.join(ts) + '\n')
print('shifts', [round(x, 2) for x in shift], 'total', lay['total'])
for b in beats: print(f"{b['t']:6.2f} g{b['g']:7.1f} {b['w']}")
