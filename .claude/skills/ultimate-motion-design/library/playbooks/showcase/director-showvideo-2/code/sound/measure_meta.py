#!/usr/bin/env python3
"""[Bibliothek] Erzeugt _meta.json fuer mix2.py: pro <name>.wav {dur, onset, peak, peak_db}.

mix2.py setzt jeden Sound so, dass sein onset (Einsatz) oder peak (lautester Moment) genau auf der Cue-Zeit liegt,
und rechnet den Pegel als Ziel-dB des peak_db. Die Original-_meta.json aus Director Showvideo 2 lag fertig vor
(Herkunft des Messskripts nicht im Projekt). Nachgemessen an 8 Dateien:
  peak / peak_db = Maximum des gleitenden RMS ueber 10 ms (480 Samples @ 48 kHz) -> stimmt exakt mit dem Original.
  onset          = erstes 10-ms-Fenster innerhalb ONSET_DB unter dem Peak -> GESCHAETZT (Original lag zwischen -20 und -30 dB).
Wenn director/scripts/soundlib.py vorhanden ist (DIRECTOR_SCRIPTS=...), wird dessen hit_features()-Onset benutzt.

  python3 measure_meta.py <ordner-mit-wavs> [--onset-db 24]
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000


def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, stdin=subprocess.DEVNULL, check=True)
    return np.frombuffer(r.stdout, np.float32)


def measure(y, onset_db=24.0):
    w = SR // 100
    e = np.convolve(y.astype(np.float64) ** 2, np.ones(w) / w, 'same')
    db = 10 * np.log10(e + 1e-12)
    j = int(db.argmax())
    k = len(y) // w
    blk = 20 * np.log10(np.sqrt((y[:k * w].reshape(k, w) ** 2).mean(1) + 1e-12))
    on = int(np.argmax(blk > db[j] - onset_db)) * w
    return {'dur': len(y) / SR, 'onset': round(on / SR, 4), 'peak': round(j / SR, 4), 'peak_db': round(float(db[j]), 2)}


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a:
        print(__doc__); sys.exit(1)
    d = a[0]; odb = float(sys.argv[sys.argv.index('--onset-db') + 1]) if '--onset-db' in sys.argv else 24.0
    hf = None
    if os.environ.get('DIRECTOR_SCRIPTS'):
        sys.path.insert(0, os.environ['DIRECTOR_SCRIPTS'])
        try:
            from soundlib import hit_features as hf  # noqa
        except Exception as e:  # pragma: no cover
            print('soundlib nicht nutzbar:', e)
    out = {}
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith('.wav'):
            continue
        y = load(os.path.join(d, f)); m = measure(y, odb)
        if hf:
            try:
                m['onset'] = round(float(hf(y.astype(np.float64), SR)['onset_s']), 4)
            except Exception:
                pass
        out[f[:-4]] = m
    json.dump(out, open(os.path.join(d, '_meta.json'), 'w'), indent=1)
    print(len(out), 'Sounds ->', os.path.join(d, '_meta.json'))


if __name__ == '__main__':
    main()
