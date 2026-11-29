#!/usr/bin/env python3
"""Erzeugt _meta.json fuer einen SFX-Ordner im Format, das mix2.py erwartet:
   {name: {dur, onset, peak, peak_db}}   (Sekunden / dB)

Messverfahren (an den Original-Metadaten des Motion Showvideo nachgeprueft, 7 Dateien):
  - Energie = gleitendes 10-ms-Fenster, Summe der Kanalleistungen (L^2 + R^2), Zeit = Fenstermitte
  - peak    = Zeitpunkt des Energie-Maximums          -> stimmt mit dem Original auf +-0,006 s
  - peak_db = 10*log10(Energie am Maximum)            -> stimmt mit dem Original auf +-0,2 dB (glass_t1: 1,5 dB Abweichung)
  - onset   = erstes Fenster ueber (Maximum - 30 dB)  -> NAEHERUNG: Original liegt 0 bis +0,04 s spaeter
              (whoosh2 0,289 statt 0,298, whoosh3 0,123 statt 0,137, snapshot_woosh 0,386 statt 0,424).
              Das Original-Messskript liegt nicht im Projekt; Schwelle -30 dB ist eigene Annahme.
Nur WAV (16 bit PCM). Andere Formate vorher mit ffmpeg nach 48 kHz Stereo WAV wandeln:
   ffmpeg -i in.mp3 -ar 48000 -ac 2 -c:a pcm_s16le out.wav

usage: measure_meta.py <sfx-ordner>     (schreibt <sfx-ordner>/_meta.json)
"""
import json, os, sys, wave
import numpy as np


def measure(path, win_s=0.01, onset_db=30.0):
    w = wave.open(path)
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float).reshape(-1, ch) / 32768.0
    win = max(1, int(sr * win_s))
    c = np.cumsum(np.r_[np.zeros((1, ch)), x ** 2], 0)
    e = ((c[win:] - c[:-win]) / win).sum(1)          # Summe der Kanalleistungen
    i = int(e.argmax())
    on = int(np.argmax(e >= e[i] * 10 ** (-onset_db / 10)))
    half = win / 2 / sr
    return {"dur": n / sr, "onset": on / sr + half, "peak": i / sr + half, "peak_db": float(10 * np.log10(max(e[i], 1e-12)))}


if __name__ == "__main__":
    d = sys.argv[1]
    meta = {os.path.splitext(f)[0]: measure(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.lower().endswith(".wav")}
    json.dump(meta, open(os.path.join(d, "_meta.json"), "w"), indent=1)
    print(len(meta), "Dateien ->", os.path.join(d, "_meta.json"))
