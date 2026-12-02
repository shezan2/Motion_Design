"""Vector Designed -> lib3/*.wav (48k stereo) + _meta.json (dur, onset, peak, peak_db wie lib2: RMS 10 ms)"""
import glob, os, re, json, subprocess, numpy as np
D = os.environ['VECTOR_DIR']   # Ordner 'Vector - Designed' des lizenzierten Ocular-Vector-Packs (nicht in der Bibliothek)
os.makedirs('lib3', exist_ok=True); meta = {}; names = {}
for f in sorted(glob.glob(f'{D}/**/*.wav', recursive=True)):
    b = os.path.basename(f); cat = b.split('-')[0].split('_')[1].lower()
    t = re.sub(r'_Ocular_Vector\.wav$', '', b.split('-', 1)[1]); n = 'v_' + cat + '_' + re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')
    out = f'lib3/{n}.wav'
    if not os.path.exists(out): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out], check=True)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-f', 'f32le', '-ac', '1', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); w = 480; nfr = max(1, len(x)//w)
    r = np.sqrt((x[:nfr*w].reshape(nfr, w)**2).mean(1) + 1e-12); db = 20*np.log10(r)
    p = int(db.argmax()); on = int(np.argmax(db > db[p]-30))
    meta[n] = dict(dur=round(len(x)/48000, 3), onset=round(on*0.01, 3), peak=round(p*0.01, 3), peak_db=round(float(db[p]), 1)); names[n] = os.path.relpath(f, D)
json.dump(meta, open('lib3/_meta.json', 'w'), indent=0); json.dump(names, open('lib3/_quellen.json', 'w'), indent=0, ensure_ascii=False)
print(len(meta))
