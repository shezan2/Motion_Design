# Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
# Historische Kette (v3 -> v4 -> v6). Liest plan/sfx_v4_p4.json (nicht enthalten). Nur als Vorlage fuer whoosh_for() (Whoosh nach Bewegungsart) gedacht.
# Pfade: aus dem Projektordner starten oder SHOWREEL_PROJ=/pfad/zum/projekt setzen.
"""Sound-Design v3 (27.10., Runde 16): neue ElevenLabs-Palette aufs ganze Reel.
- Whooshes nach Bewegungsart (Swipe / Whip / weich / Kamera), Pops/Klicks/Ticks rotieren durch Varianten
- ein Tastenanschlag pro getipptem Zeichen (Terminal, Pill, Crew, Part 3, Drehbuch)
- neue Cues fuer Part 3 v2 (3D-Raster)
Liest plan/sfx_v4_p4.json (Stand vor Runde 16), schreibt plan/sfx.json. Danach: python3 tools/sfx.py"""
import os as _os; _os.chdir(_os.environ.get('SHOWREEL_PROJ', '.'))
import json, zlib

beats = json.load(open('plan/beats.json'))['words']
def wa(w, after=0.0):
    return next(x['g'] for x in beats if x['w'] == w and x['g'] >= after)
def wg(w, nth=1):
    return [x['g'] for x in beats if x['w'] == w][nth - 1]

src = json.load(open('plan/sfx_v4_p4.json'))['cues']
import re
# P3 v1 raus; Fassungs-Karten und Runden-Notes werden unten fuer ROUNDS_N neu gesetzt
cues = [c for c in src if not c['n'].startswith('P3 ') and not c['n'].startswith('P4 Fassung v')
        and not (re.fullmatch(r'P4 Note \d+', c['n']) and 'tick' in c['f'])]

E = 'el/'
POPS = [E + 'n_pop_soft.wav', E + 'n_pop_bright.wav', E + 'n_pop.wav']
CLICKS = [E + 'n_click_snap.wav', E + 'n_click_soft.wav', E + 'n_click.wav']
TICKS = [E + f'b_{i:02d}.wav' for i in range(6)] + [E + 'n_tick.wav']
ctr = {'pop': 0, 'click': 0, 'tick': 0}
def rot(kind, lst):
    f = lst[ctr[kind] % len(lst)]; ctr[kind] += 1; return f

def whoosh_for(n):
    s = n.lower()
    if 'swipe' in s or 'fliegt durch' in s or 'rutscht' in s or 'monitor faehrt' in s or 'fassung' in s:
        return E + 'n_whoosh_swipe.wav', -15
    if 'kamera' in s or 'push' in s or 'waechst' in s or 'saugt' in s or 'oeffnet' in s or 'zaehler' in s or 'faellt in' in s or 'wird karte' in s:
        return E + 'n_whoosh_push.wav', -18
    if 'whip' in s or 'hoch' in s or 'staucht' in s:
        return E + 'n_whoosh_whip.wav', -18
    return E + 'n_whoosh_soft.wav', -19

out = []
for c in cues:
    c = dict(c); f = c['f']; n = c['n']
    if n.startswith('P4 Zauber-Prompt'):
        continue  # ersetzt durch einen Sparkle
    if 'n_swoosh' in f or 'n_swipe' in f:
        c['f'], c['db'] = whoosh_for(n); c['align'] = 'peak'
        if 'abgewuergt' in n:
            c['f'], c['db'], c['len'] = E + 'n_whoosh_swipe.wav', -13, 0.15
            c.pop('align', None)
    elif 'n_pop' in f:
        c['f'] = rot('pop', POPS); c['db'] = c['db'] + 1
    elif 'n_click' in f:
        c['f'] = rot('click', CLICKS)
    elif 'n_tick' in f:
        c['f'] = rot('tick', TICKS); c['db'] = c['db'] + 2
    elif 'n_rise' in f:
        c['f'] = E + 'n_swell.wav'; c['db'] = c['db'] + 3; c['align'] = 'peak'
    elif 'n_type' in f:
        continue  # ersetzt durch Einzelanschlaege
    if n == 'P4 REC an':
        c['f'], c['db'] = E + 'n_rec_beep.wav', -20
    if n in ('P4 Drehbuch steigt', 'P4 Seite rutscht'):
        c['f'], c['db'] = E + 'n_paper_slide.wav', -17
    out.append(c)

def add(n, g, f, db, peak=False, **kw):
    d = {'n': n, 'real': round(g, 1), 'f': f, 'db': db}
    if peak: d['align'] = 'peak'
    d.update(kw); out.append(d)

# ---------- Part 4: Fassungen v2…vN und Runden-Notes (ROUNDS_N wie in Part4.tsx) ----------
ROUNDS_N = 16
VERSION = wa('Version', 1690); ONE_AT = wa('one', VERSION) - 6; VIDEO = wa('video', VERSION); ROUNDS = wa('rounds', 1690)
for k in range(2, ROUNDS_N + 1):
    t = ONE_AT + (VIDEO + 2 - ONE_AT) * ((k - 2) / (ROUNDS_N - 2)) ** 0.62
    if k < 5: add(f'P4 Fassung v{k}', t + 4, E + 'n_whoosh_swipe.wav', -19 - k, True)
    else: add(f'P4 Fassung v{k}', t + 2, TICKS[k % 6], -23)
for i in range(ROUNDS_N):
    t = ROUNDS - 18 + 44 * (i / (ROUNDS_N - 1)) ** 0.7
    add(f'P4 Runden-Note {i+1}', t + 3, POPS[i % 2] if i % 3 == 0 else TICKS[i % 6], -24)

# ---------- Part 4: Sparkle fuer die Zauber-Prompts ----------
SO = wa('So', 1690)
add('P4 Zauber-Prompts glitzern', SO + 8, E + 'n_sparkle.wav', -22)

# ---------- Part 3 v3 (Voxel-Raum, a 3D-world creator-Stil) ----------
NEXT, SKILL = wg('The', 2), wg('skill', 5)
TIMING, EASING, TRANS, SOUND = wg('timing'), wg('easing'), wg('transitions'), wg('sound')
WHAT, DOESNT, IDEA, TASTE = wg('What'), wg("doesn't"), wg('idea'), wg('taste')
THATS, JOB = wg("That's"), wg('job')
add('P3 Montage kollabiert', NEXT + 6, E + 'n_whoosh_push.wav', -18, True)
add('P3 Punkt landet', SKILL - 10, POPS[0], -17)
add('P3 Punkt wird Bildschirm', SKILL - 2, E + 'n_whoosh_push.wav', -16, True)
add('P3 Kamera zieht aus dem Bildschirm', SKILL + 22, E + 'n_whoosh_soft.wav', -17, True)
for i, at in enumerate([TIMING, EASING, TRANS, SOUND]):
    add(f'P3 Claude huepft {i+1}', at - 6, CLICKS[i % 2], -20)
    add(f'P3 Kachel fliegt {i+1}', at + 2, E + 'n_whoosh_swipe.wav', -21, True, len=0.5)
    add(f'P3 Kachel landet {i+1}', at + 14, POPS[(i + 1) % 3], -18)
add('P3 Kacheln zurueck in den Monitor', WHAT - 6, E + 'n_whoosh_push.wav', -19, True)
add('P3 Whip auf Nutzer', WHAT + 2, E + 'n_whoosh_whip.wav', -14, True)
add('P3 Fragezeichen', DOESNT + 4, POPS[1], -16)
add('P3 Gluehbirne', IDEA, E + 'n_sparkle.wav', -17)
add('P3 Gluehbirne Pop', IDEA + 6, POPS[0], -16)
for i in range(4):
    add(f'P3 Farbfeld {i+1}', TASTE + 4 + i * 4, TICKS[i % 6], -19)
add('P3 Kamera zieht auf', THATS + 6, E + 'n_whoosh_soft.wav', -18, True)
add('P3 Claude dreht sich', THATS + 8, CLICKS[1], -20)
add('P3 beide huepfen', JOB + 2, POPS[2], -16)

# ---------- Tastenanschlaege ----------
KM = [E + f'k_mech_{i:02d}.wav' for i in range(24)]
KL = [E + f'k_laptop_{i:02d}.wav' for i in range(26)]
def type_times(text, start, fpc):
    t, at = start, []
    for ch in text:
        at.append((t, ch)); t += fpc + 1.5 if ch == ' ' else fpc
    return at
def keys(prefix, times, bank, db, every=1, key='real'):
    for i, (t, ch) in enumerate(times):
        if i % every: continue
        h = zlib.crc32(f'{prefix}{i}'.encode())
        d = {'n': f'K {prefix} {i}', key: round(t, 2), 'f': bank[h % len(bank)], 'db': db - (3 if ch == ' ' else 0) + ((h >> 8) % 5 - 2) * 0.6,
             'pitch': ((h >> 4) % 9 - 4) * 0.35}
        out.append(d)
PROMPT = 'make me a cool video'
# Terminal (Hook-Zeit): tippen, loeschen, hektisch neu tippen
keys('Terminal', type_times(PROMPT, 205, 2.4), KM, -21, key='hook')
keys('Terminal loeschen', [(530 + i * 2.5, 'x') for i in range(4)], KM, -23, key='hook')
keys('Terminal neu', [(542 + 32 * i / len(PROMPT), ch) for i, ch in enumerate(PROMPT)], KM, -21, key='hook')
# Pill (gp-Zeit = Hook − 84)
keys('Pill', [(522 + 48 * i / len(PROMPT), ch) for i, ch in enumerate(PROMPT)], KL, -21, key='gp')
keys('Crew', type_times('Your crew is ready.', 754, 1.7), KL, -24, every=2, key='gp')
# Part 3 v3: nichts wird getippt
# Part 4: Drehbuch (0.9 Zeichen pro Frame ab SCRIPT − 2)
SCRIPT = wa('script', 1690)
lines = ['INT. STUDIO — NIGHT', '', 'A folder opens.', 'Claude looks up.', 'Everything moves', 'like it means it.', '', 'CUT TO:']
seq, n = [], 0
for line in lines:
    for ch in line:
        seq.append((SCRIPT - 2 + n / 0.9, ch)); n += 1
    n += 3
seq = [s for s in seq if s[0] < wa('Then', 1690) - 4]
keys('Drehbuch', seq, KM, -25, every=2)

json.dump({'cues': out}, open('plan/sfx_v3_out.json', 'w'), indent=1, ensure_ascii=False)
print(len(out), 'Cues')
