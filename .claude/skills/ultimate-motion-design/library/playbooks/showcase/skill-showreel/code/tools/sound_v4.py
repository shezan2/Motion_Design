# Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
# Ausduenn-Regeln (Mindestabstand Pops 40 / Whooshes 24 Frames @60, Tippen = eine Aufnahme pro Strecke). Liest plan/sfx_v3_out.json. CUT/WA/WL = hookTime.ts.
# Pfade: aus dem Projektordner starten oder SHOWREEL_PROJ=/pfad/zum/projekt setzen.
"""Sound v4 (27.10., Runde 18): "Soundeffekte klingen nach Slop, keine Musik".
v3 hatte 302 Sounds in 51 s (6 pro Sekunde): 119 Einzelanschlaege, 49 Blips, 43 Pops, dazu zufaellige Tonhoehe.
Regel jetzt: die Musik traegt, ein Effekt nur bei einem echten Ereignis.
- Tippen: eine echte Tastatur-Aufnahme pro Tipp-Strecke statt synthetischer Einzelanschlaege
- Blips/Ticks raus, Pops und Whooshes ausgeduennt (Mindestabstand), alles etwas leiser
- keine Tonhoehen-Streuung mehr
Liest plan/sfx_v3_out.json (python3 tools/sound_v3.py), schreibt plan/sfx_v4_out.json. Danach: python3 tools/sound_v5.py && python3 tools/sfx.py"""
import os as _os; _os.chdir(_os.environ.get('SHOWREEL_PROJ', '.'))
import json, re, zlib
CUT, WA, WL = 54, 76, 120  # = Reel.tsx hookTime
def hook_time(g):
    x = min(1, max(0, (g - WA) / WL)); return g + CUT * x * x * (3 - 2 * x)
def real_from_hook(h):
    lo, hi = 0.0, h
    for _ in range(60):
        m = (lo + hi) / 2
        (lo, hi) = (m, hi) if hook_time(m) < h else (lo, m)
    return lo
beats = json.load(open('plan/beats.json'))['words']
def g_of(c):
    if 'hook' in c: return real_from_hook(c['hook'])
    if 'gp' in c: return real_from_hook(c['gp'] + 84)
    if 'word' in c: return [b['g'] for b in beats if b['w'] == c['word']][c.get('nth', 1) - 1] + c.get('off', 0)
    return c['real']

src = json.load(open('plan/sfx_v3_out.json'))['cues']
for c in src: c['_g'] = g_of(c)
src.sort(key=lambda c: c['_g'])

out, typing = [], {}
last = {'pop': (-999, None), 'whoosh': (-999, None)}
for c in src:
    f, n, g = c['f'], c['n'], c['_g']
    if n.startswith('K '):
        typing.setdefault(re.sub(r' \d+$', '', n), []).append(g); continue
    if '/b_' in f or 'n_tick' in f or 'n_blips' in f: continue
    kind = 'whoosh' if 'whoosh' in f else 'pop' if ('pop' in f or ('click' in f and not re.search(r'Klick|klick|Send|Cursor|Enter|Button', n))) else None
    if kind:
        gap = 24 if kind == 'whoosh' else 40
        if g - last[kind][0] < gap:
            # zwei zu dicht: der lautere (wichtigere) bleibt
            prev = last[kind][1]
            if prev is None or c['db'] <= prev['db'] + (3 if kind == 'pop' else 2): continue
            out.remove(prev)
        c['db'] -= 3 if kind == 'pop' else 2
        last[kind] = (g, c)
    c['pitch'] = 0
    out.append(c)
for name, gs in typing.items():
    a, b = min(gs), max(gs) + 6
    out.append({'n': f'Tippen {name[2:]}', 'real': round(a, 1), 'f': 'lib/keyboard_typing.wav', 'db': -15, 'in': (zlib.crc32(name.encode()) % 7) * 1.3, 'len': round((b - a) / 60, 2), 'pitch': 0})
for c in out: c.pop('_g', None)
json.dump({'cues': out}, open('plan/sfx_v4_out.json', 'w'), indent=1, ensure_ascii=False)
print(len(src), '→', len(out), 'Cues;', len(typing), 'Tipp-Strecken')
