"""Voiceover cut sound: the take (edit/vo/take1_raw.wav, one clip, never cut) over the sound effects, which duck 7 dB
while the voice speaks. No room tone anywhere. Writes edit/vo/vo_raw.wav (the cut length); loudness is done by export_audio.sh."""
import wave
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent
SR = 48000
def rd(p):
    w = wave.open(str(p)); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels())
fx = rd(H.parent / "sfx" / "sfx_raw_vo.wav"); voice = rd(H / "take1_raw.wav")[:, 0]
n = len(fx); v = np.zeros(n, np.float32); m = min(n, len(voice)); v[:m] = voice[:m]
hop = int(0.02 * SR); env = np.sqrt(np.convolve(v * v, np.ones(hop) / hop, "same"))
speech = (20 * np.log10(env + 1e-9) > 20 * np.log10(env.max()) - 32).astype(np.float32)
k = int(0.12 * SR); duck = np.convolve(speech, np.hanning(k) / np.hanning(k).sum(), "same")     # soft attack and release
gain = 1 - duck * (1 - 10 ** (-7 / 20))
out = fx * gain[:, None] + np.repeat(v[:, None], 2, axis=1) * 1.6
out[int((n / SR - 0.45) * SR):] = 0
out *= 0.89 / max(np.abs(out).max(), 1e-6)
with wave.open(str(H / "vo_raw.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
print(f"voice over effects: {n / SR:.2f} s -> edit/vo/vo_raw.wav")
