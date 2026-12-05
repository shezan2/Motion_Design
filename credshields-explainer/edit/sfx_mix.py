#!/usr/bin/env python3
"""Place SFX on the film's event times and master the stem.

    python3 edit/sfx_mix.py edit/cues.json out.wav

cues.json: {"fps": 30, "cues": [{"id", "t_s", "file", "anchor": "onset"|"peak", "gain_db", "dur_s"?, "fade_s"?}]}
- onset: the first sample above -40 dBFS lands on t_s; peak: the loudest 20 ms window lands on t_s.
- Mastered to -14 LUFS integrated, true peak -1.5 dBTP (ffmpeg loudnorm, two passes).
"""
import json, subprocess, sys, os
import numpy as np

SR = 48000


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def main(cue_file, out):
    base = os.path.dirname(os.path.abspath(cue_file))
    spec = json.load(open(cue_file))
    dur = spec.get('duration_s', 30.0)
    mix = np.zeros((int(dur * SR) + SR, 2), dtype=np.float64)
    report = []
    for c in spec['cues']:
        a = decode(os.path.join(base, c['file']))
        if c.get('dur_s'):
            n = int(c['dur_s'] * SR); a = a[:n].copy()
            f = int(c.get('fade_s', 0.08) * SR)
            if 0 < f < len(a): a[-f:] *= np.linspace(1, 0, f)[:, None]
        if c.get('loop_to_s'):
            n = int(c['loop_to_s'] * SR); reps = n // len(a) + 1; a = np.tile(a, (reps, 1))[:n].copy()
            f = int(1.0 * SR); a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]
        mono = np.abs(a).max(axis=1)
        if c.get('anchor', 'onset') == 'peak':
            w = int(0.02 * SR); env = np.convolve(mono, np.ones(w) / w, mode='same'); k = int(env.argmax())
        else:
            thr = 10 ** (-40 / 20) * max(1e-9, mono.max() / max(1e-9, mono.max()))
            above = np.nonzero(mono > thr)[0]; k = int(above[0]) if len(above) else 0
        start = int(round(c['t_s'] * SR)) - k
        if start < 0: a = a[-start:]; start = 0
        g = 10 ** (c.get('gain_db', 0) / 20)
        end = min(len(mix), start + len(a)); mix[start:end] += a[:end - start] * g
        report.append(f"{c.get('id',''):<14} t={c['t_s']:6.2f}s  frame {round(c['t_s'] * spec.get('fps', 30)):4d}  {c['file']}")
    mix = mix[:int(dur * SR)]
    tmp = out + '.pre.wav'
    pcm = np.clip(mix, -1, 1).astype(np.float32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', tmp], input=pcm.tobytes(), check=True)
    # two-pass loudnorm to -14 LUFS / -1.5 dBTP
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample={SR}")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR), out], check=True)
    os.remove(tmp)
    print('\n'.join(report)); print(f'wrote {out}  (input {m["input_i"]} LUFS, {m["input_tp"]} dBTP)')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
