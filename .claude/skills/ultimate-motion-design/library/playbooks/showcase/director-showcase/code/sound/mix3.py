"""SFX mix v3 (14.11., v2-Sounddesign: + Ambient-Betten aus amb_v2.json): cues from a JSON file. Each cue: [name, t, anchor, target_db, {opts}]
anchor: 'onset' | 'peak' | seconds inside the file. target = level of the file's RMS(10 ms) peak in the mix.
opts: ss (start in file), cut (length), fi/fo (fade in/out s), rate (pitch factor), pan (-1..1)
usage: SFX_LIB2=.. SFX_LIB3=.. AMB_DIR=.. AMB_JSON=.. VO=vo.mp3 python3 mix3.py cues.json video out from to [vo_gain=7.5]"""
import json, subprocess, sys, os
# Pfade per Umgebung (Bibliotheks-Kopie; Original lag in <projekt>/edit_v2 mit ../edit daneben)
LIB2 = os.environ.get('SFX_LIB2', 'lib2'); LIB3 = os.environ.get('SFX_LIB3', 'lib3')
AMB_DIR = os.environ.get('AMB_DIR', 'amb'); AMB_JSON = os.environ.get('AMB_JSON', 'amb_v2.json'); VO = os.environ.get('VO', 'vo.mp3')
meta = json.load(open(f'{LIB2}/_meta.json')) if os.path.exists(f'{LIB2}/_meta.json') else {}
# lib2 (v64-Sounds) +2 dB = hebt den Master -2 dB auf -> Text-Ticks stehen wie in v64 zur Stimme
SFX_TRIM = float(os.environ.get('SFX_TRIM', -2.5))   # v2: Vector-Sounds tragen lauter als lib2
meta3 = json.load(open(f'{LIB3}/_meta.json')) if os.path.exists(f'{LIB3}/_meta.json') else {}
cf, video, out, A, Bt = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
vog = float(sys.argv[6]) if len(sys.argv) > 6 else 7.5
cues = json.load(open(cf)); dur = Bt - A
args = ['ffmpeg', '-v', 'error', '-y', '-ss', str(A), '-t', str(dur), '-i', video, '-ss', str(A), '-t', str(dur), '-i', VO]
fl = [f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={vog}dB[vo]']; lab = ['[vo]']; k = 0
for c in cues:
    name, t, anc, target = c[:4]; o = c[4] if len(c) > 4 else {}
    lib = 'lib3' if name in meta3 else 'lib2'; m = (meta3 if lib == 'lib3' else meta)[name]; rate = o.get('rate', 1.0)
    ss = o.get('ss', max(0.0, m['onset'] - 0.02) if anc == 'onset' else 0.0)   # trim the file's lead-in so 'cut' keeps the hit
    a = (m['onset'] if anc == 'onset' else m['peak'] if anc == 'peak' else float(anc)) - ss
    a /= rate
    start = (t - A) - a
    if start + (o.get('cut') or m['dur']) < 0 or t - a > Bt: continue
    f = f'atrim=start={ss}' + (f':duration={o["cut"]}' if o.get('cut') else '') + ',asetpts=PTS-STARTPTS,'
    if rate != 1.0: f += f'asetrate={int(48000*rate)},aresample=48000,'
    if o.get('lp'): f += f'lowpass=f={o["lp"]}:p=2,lowpass=f={o["lp"]},'   # dumpfer (12 dB/Okt x2)
    if o.get('fi'): f += f'afade=t=in:d={o["fi"]},'
    if o.get('cut'): fo = o.get('fo', 0.06); f += f'afade=t=out:st={max(0,o["cut"]/rate-fo)}:d={fo},'
    if start < 0: f += f'atrim=start={-start},asetpts=PTS-STARTPTS,'
    if o.get('pan'): p = o['pan']; f += f'pan=stereo|c0={1-max(0,p):.2f}*c0|c1={1+min(0,p):.2f}*c1,'
    g = target - m['peak_db'] + (SFX_TRIM if lib == 'lib3' else 2.0); d = max(0, int(round(start * 1000)))
    args += ['-i', (f'{LIB3}/{name}.wav' if lib == 'lib3' else f'{LIB2}/{name}.wav')]
    fl.append(f'[{k+2}:a]{f}volume={g:.1f}dB,adelay={d}|{d}[s{k}]'); lab.append(f'[s{k}]'); k += 1
beds = json.load(open(AMB_JSON)) if os.path.exists(AMB_JSON) else []
for b in beds:   # {file, t0, t1, db, fi, fo, lp}
    L = b['t1'] - b['t0']; st = b['t0'] - A
    if st + L < 0 or st > dur: continue
    f = f"atrim=0:{L},asetpts=PTS-STARTPTS,afade=t=in:d={b.get('fi',0.5)},afade=t=out:st={L-b.get('fo',0.5)}:d={b.get('fo',0.5)},"
    if b.get('lp'): f += f"lowpass=f={b['lp']},"
    if st < 0: f += f'atrim=start={-st},asetpts=PTS-STARTPTS,'
    d = max(0, int(round(st*1000))); args += ['-i', f"{AMB_DIR}/{b['file']}.wav"]
    fl.append(f"[{k+2}:a]{f}volume={b['db']}dB,adelay={d}|{d}[s{k}]"); lab.append(f'[s{k}]'); k += 1
fl.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,volume=-2dB,alimiter=limit=0.84:level=disabled,atrim=0:{dur}[a]")
args += ['-filter_complex', ';'.join(fl), '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', str(dur), out]
subprocess.run(args, check=True); print('cues', k, '->', out)
