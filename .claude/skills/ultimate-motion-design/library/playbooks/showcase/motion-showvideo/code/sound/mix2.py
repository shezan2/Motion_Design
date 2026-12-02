"""SFX mix v2 (09.11.): cues from a JSON file. Each cue: [name, t, anchor, target_db, {opts}]
anchor: 'onset' | 'peak' | seconds inside the file. target = level of the file's RMS(10 ms) peak in the mix.
opts: ss (start in file), cut (length), fi/fo (fade in/out s), rate (pitch factor), pan (-1..1)
usage: mix2.py cues.json video out from to [vo_gain]

Pfade (Bibliotheks-Fassung, konfigurierbar):
  SFX_DIR  Ordner mit <name>.wav (48 kHz Stereo) + _meta.json (measure_meta.py)   Standard: ./sfx neben diesem Skript
  VO       Sprachspur (wav/mp3), liegt ab Sekunde 0 auf der Video-Zeitachse        Pflicht
Original: Projekte/Motion Showvideo/edit/mix2.py (SFX-Ordner edit/sfx/lib2). Nur die Pfadzeilen sind geaendert."""
import json, subprocess, sys, os
E = os.path.dirname(os.path.abspath(__file__))
SFX = os.environ.get('SFX_DIR', os.path.join(E, 'sfx'))
meta = json.load(open(os.path.join(SFX, '_meta.json')))
cf, video, out, A, Bt = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
vog = float(sys.argv[6]) if len(sys.argv) > 6 else 5.3
cues = json.load(open(cf)); dur = Bt - A
args = ['ffmpeg', '-v', 'error', '-y', '-ss', str(A), '-t', str(dur), '-i', video, '-ss', str(A), '-t', str(dur), '-i', os.environ['VO']]
fl = [f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={vog}dB[vo]']; lab = ['[vo]']; k = 0
for c in cues:
    name, t, anc, target = c[:4]; o = c[4] if len(c) > 4 else {}
    m = meta[name]; rate = o.get('rate', 1.0)
    ss = o.get('ss', max(0.0, m['onset'] - 0.02) if anc == 'onset' else 0.0)   # trim the file's lead-in so 'cut' keeps the hit
    a = (m['onset'] if anc == 'onset' else m['peak'] if anc == 'peak' else float(anc)) - ss
    a /= rate
    start = (t - A) - a
    if start + (o.get('cut') or m['dur']) < 0 or t - a > Bt: continue
    f = f'atrim=start={ss:.4f}' + (f':duration={o["cut"]}' if o.get('cut') else '') + ',asetpts=PTS-STARTPTS,'
    if rate != 1.0: f += f'asetrate={int(48000*rate)},aresample=48000,'
    if o.get('fi'): f += f'afade=t=in:d={o["fi"]},'
    if o.get('cut'): fo = o.get('fo', 0.06); f += f'afade=t=out:st={max(0,o["cut"]/rate-fo)}:d={fo},'
    if start < 0: f += f'atrim=start={-start:.4f},asetpts=PTS-STARTPTS,'
    if o.get('pan'): p = o['pan']; f += f'pan=stereo|c0={1-max(0,p):.2f}*c0|c1={1+min(0,p):.2f}*c1,'
    g = target - m['peak_db']; d = max(0, int(round(start * 1000)))
    args += ['-i', os.path.join(SFX, f'{name}.wav')]
    fl.append(f'[{k+2}:a]{f}volume={g:.1f}dB,adelay={d}|{d}[s{k}]'); lab.append(f'[s{k}]'); k += 1
fl.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,alimiter=limit=0.84:level=disabled,atrim=0:{dur}[a]")
args += ['-filter_complex', ';'.join(fl), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', str(dur), out]
subprocess.run(args, check=True); print('cues', k, '->', out)
