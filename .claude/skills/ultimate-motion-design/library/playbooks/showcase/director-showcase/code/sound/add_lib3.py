"""python3 add_lib3.py name /pfad/zur/datei  -> lib3/name.wav + _meta.json (beliebige Sounds aus 'Sound effekte')"""
import sys, json, subprocess, numpy as np
import os; LIB3 = os.environ.get('SFX_LIB3', 'lib3')   # Bibliotheks-Kopie: Zielordner per Umgebung
n, f = sys.argv[1], sys.argv[2]; out = f'{LIB3}/{n}.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out], check=True)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-f', 'f32le', '-ac', '1', '-'], capture_output=True).stdout, np.float32)
w = 480; k = max(1, len(x)//w); db = 20*np.log10(np.sqrt((x[:k*w].reshape(k, w)**2).mean(1) + 1e-12)); p = int(db.argmax()); on = int(np.argmax(db > db[p]-30))
m = json.load(open(LIB3 + '/_meta.json')); m[n] = dict(dur=round(len(x)/48000, 3), onset=round(on*0.01, 3), peak=round(p*0.01, 3), peak_db=round(float(db[p]), 1))
json.dump(m, open(LIB3 + '/_meta.json', 'w'), indent=0); q = json.load(open(LIB3 + '/_quellen.json')); q[n] = f; json.dump(q, open(LIB3 + '/_quellen.json', 'w'), indent=0, ensure_ascii=False); print(n, m[n])
