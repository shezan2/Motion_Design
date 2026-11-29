"""python3 split_hits.py prefix datei N  -> die N lautesten Einzel-Hits (Onset-Erkennung) als lib3/prefix_k.wav (je 0.25 s)"""
import sys, json, subprocess, numpy as np
import os; LIB3 = os.environ.get('SFX_LIB3', 'lib3')   # Bibliotheks-Kopie: Zielordner per Umgebung
pre, f, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
w = 240; k = len(x)//w; db = 20*np.log10(np.sqrt((x[:k*w].reshape(k, w)**2).mean(1)) + 1e-9)
hits = []
for i in range(4, k-1):
    if db[i] - db[i-4:i].min() > 18 and db[i] > db.max() - 30 and (not hits or i - hits[-1] > 30): hits.append(i)
hits = sorted(hits, key=lambda i: -db[i:i+10].max())[:N]; hits.sort()
m = json.load(open(LIB3 + '/_meta.json'))
for j, i in enumerate(hits):
    t0 = max(0, i*w/48000 - 0.01); n = f'{pre}_{j+1}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', '0.25', '-i', f, '-ar', '48000', '-ac', '2', '-af', 'afade=t=out:st=0.17:d=0.08', f'{LIB3}/{n}.wav'], check=True)
    seg = x[int(t0*48000):int((t0+0.25)*48000)]; r = 20*np.log10(np.sqrt((seg[:len(seg)//480*480].reshape(-1, 480)**2).mean(1)) + 1e-9); p = int(r.argmax())
    m[n] = dict(dur=0.25, onset=0.01, peak=round(p*0.01, 3), peak_db=round(float(r[p]), 1)); print(n, round(i*w/48000, 3), m[n])
json.dump(m, open(LIB3 + '/_meta.json', 'w'), indent=0)
