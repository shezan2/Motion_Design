# Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
# Braucht: ffmpeg, edit/vo_layout.json (Abschnitte: file, start, optional in/out/tail). Schreibt assets/vo/vo_master.wav.
# Pfade: aus dem Projektordner starten oder SHOWREEL_PROJ=/pfad/zum/projekt setzen.
"""VO-Master aus edit/vo_layout.json bauen (adelay + amix, 4 ms Einblende, 140 ms Ausblende am Abschnittsende).
Usage: python3 tools/build_vo.py   (aus dem Projektordner)"""
import os as _os; _os.chdir(_os.environ.get('SHOWREEL_PROJ', '.'))
import json, subprocess
lay = json.load(open('edit/vo_layout.json'))
ins, flt = [], []
for i, s in enumerate(lay['sections']):
    ins += ['-i', s['file']]
    trim = ''
    if 'in' in s:
        a = s['in']; b = s.get('out')
        trim = f"atrim=start={a}" + (f":end={b}" if b else '') + ",asetpts=PTS-STARTPTS,"
    ms = int(round(s['start'] * 1000))
    # ElevenLabs bricht manche Takes mitten im letzten Laut ab (letzte 10 ms noch -20 dB): Ende weich ausblenden statt hart abreissen
    tail = s.get('tail', 0.14)
    flt.append(f"[{i}:a]aresample=48000,{trim}afade=t=in:d=0.004,areverse,afade=t=in:d={tail},areverse,adelay={ms}|{ms}[a{i}]")
n = len(lay['sections'])
flt.append(''.join(f'[a{i}]' for i in range(n)) + f"amix=inputs={n}:normalize=0,apad,atrim=end={lay['total']}[out]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', ';'.join(flt), '-map', '[out]', '-ac', '2', '-c:a', 'pcm_s16le', 'assets/vo/vo_master.wav'], check=True)
print('wrote assets/vo/vo_master.wav', lay['total'])
