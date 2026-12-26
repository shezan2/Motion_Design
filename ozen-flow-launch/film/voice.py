"""Cuts voice_raw.mp3 into lines at the silences and places each line on the film's timeline -> voice.wav (48 kHz mono)."""
import numpy as np, os, subprocess
from scipy.io import wavfile
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); SR = 48000
raw = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/voice_raw.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').astype('f8')
# (cut start, cut end, place at)
CUT = [(0, 1.56, .12), (2.18, 4.10, 4.05), (5.03, 6.89, 7.95), (7.71, 9.78, 14.2), (10.63, 12.36, 16.95), (13.17, 15.88, 19.95),
       (16.82, 17.95, 24.12), (18.54, 19.64, 25.34), (20.15, 20.78, 26.62), (21.33, 22.82, 27.72),
       (23.48, 24.25, 29.62), (24.84, 25.50, 30.9), (25.98, 26.86, 31.9), (27.55, 29.48, 33.35), (30.31, 31.21, 36.95), (31.70, 33.56, 38.0)]
if __name__ == '__main__':
    out = np.zeros(int(41 * SR))
    for a, b, at in CUT:
        c = raw[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); c[:f] *= np.linspace(0, 1, f); c[-f * 3:] *= np.linspace(1, 0, f * 3); i = int(at * SR); assert i + len(c) < len(out); out[i:i + len(c)] += c
        print(f'{at:6.2f} to {at + b - a:6.2f}  peak {abs(c).max():.2f}  rms {np.sqrt((c ** 2).mean()):.3f}')
    wavfile.write(f'{H}/voice.wav', SR, out.astype('f4'))
