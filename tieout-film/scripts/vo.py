"""Guide voiceover: one wav per line of src/vo.json, spoken by Kokoro (open-source, runs locally).
Usage: python scripts/vo.py <dir with kokoro.onnx and voices.bin> [voice] [speed]"""
import json, sys, pathlib, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
d = pathlib.Path(sys.argv[1]); voice = sys.argv[2] if len(sys.argv) > 2 else "am_michael"
speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.05
root = pathlib.Path(__file__).parent.parent
out = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else root / "public/vo"
k = Kokoro(str(d / "kokoro.onnx"), str(d / "voices.bin"))
for l in json.loads((root / "src/vo.json").read_text()):
    a, sr = k.create(l["say"], voice=voice, speed=speed, lang="en-us")
    i = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, i[0] - 400): i[-1] + 2400]
    a = a / np.abs(a).max() * 0.9
    sf.write(out / f"{l['id']}.wav", a, sr); print(l["id"], round(len(a) / sr, 2), l["say"])
