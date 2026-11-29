#!/usr/bin/env python3
"""Procedural UI sound effects - the fallback when there is no SFX library and no credits.

Every sound is computed from a recipe + seed, so the same call always gives the same file (bit-identical).
Each file gets <file>.provenance.json (licence: self-generated, free to ship) and a listen-free QC:
peak, length and the measured onset/peak are compared against where the recipe put them.

  python3 sfx_synth.py list
  python3 sfx_synth.py make pop out/pop.wav [--seed 3] [--freq 700] [--length 0.15] [--lead 0.05] [--peak-db -3]
  python3 sfx_synth.py pack out/ui_pack/ [--variants 3] [--seed 1]    # every recipe x variants
Recipes: click, tick, pop, whoosh_up, whoosh_down, swoosh, soft_impact, riser, glitch
"""
import argparse, json, sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, stft, istft

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundlib as sl

SR = 48000


def _t(n): return np.arange(n) / SR


def _bp(x, lo, hi, order=2):
    sos = butter(order, [max(20, lo), min(SR / 2 - 100, hi)], btype="band", fs=SR, output="sos"); return sosfilt(sos, x)


def _lp(x, hz, order=2):
    sos = butter(order, min(SR / 2 - 100, hz), btype="low", fs=SR, output="sos"); return sosfilt(sos, x)


def _swept_noise(rng, n, f_from, f_to, width_oct=0.9):
    """White noise shaped by a moving gaussian band (centre glides log-wise f_from -> f_to)."""
    x = rng.standard_normal(n + 2048)
    f, tt, Z = stft(x, fs=SR, nperseg=1024, noverlap=768)
    prog = np.clip(tt / (n / SR), 0, 1)
    cen = np.exp(np.log(f_from) + (np.log(f_to) - np.log(f_from)) * prog)
    lf = np.log2(np.maximum(f, 1.0))[:, None]
    mask = np.exp(-0.5 * ((lf - np.log2(cen)[None, :]) / (width_oct / 2)) ** 2)
    _, y = istft(Z * mask, fs=SR, nperseg=1024, noverlap=768)
    return y[:n]


# each recipe returns (signal, designed anchor time in s from the start of the sound, anchor kind)
def click(rng, p):
    n = int(p.get("length", 0.06) * SR); t = _t(n); f = p.get("freq", 3200)
    noise = _bp(rng.standard_normal(n), f * 0.6, f * 2.2) * np.exp(-t / 0.0015)
    tone = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) * 0.5
    return noise + tone, 0.0, "onset"


def tick(rng, p):
    n = int(p.get("length", 0.05) * SR); t = _t(n); f = p.get("freq", 4600)
    tone = np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t / 0.009)
    return tone + 0.15 * rng.standard_normal(n) * np.exp(-t / 0.0008), 0.0, "onset"


def pop(rng, p):
    n = int(p.get("length", 0.15) * SR); t = _t(n); f0 = p.get("freq", 620)
    fr = f0 * (1 + 0.9 * np.exp(-t / 0.012))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    env = (1 - np.exp(-t / 0.0008)) * np.exp(-t / 0.035)
    return np.sin(ph) * env + 0.08 * _bp(rng.standard_normal(n), 1500, 6000) * np.exp(-t / 0.002), 0.0, "onset"


def _whoosh(rng, p, f_from, f_to, peak_pos, default_len):
    L = p.get("length", default_len); n = int(L * SR); t = _t(n) / L
    y = _swept_noise(rng, n, f_from, f_to, p.get("width_oct", 1.0))
    a = np.where(t < peak_pos, (t / peak_pos) ** 2.2, ((1 - t) / (1 - peak_pos)) ** 1.6)
    return y * a, peak_pos * L, "peak"


def whoosh_up(rng, p): return _whoosh(rng, p, p.get("f_from", 350), p.get("f_to", 3200), p.get("peak_pos", 0.62), 0.45)
def whoosh_down(rng, p): return _whoosh(rng, p, p.get("f_from", 3200), p.get("f_to", 350), p.get("peak_pos", 0.38), 0.45)
def swoosh(rng, p): return _whoosh(rng, p, p.get("f_from", 1200), p.get("f_to", 6500), p.get("peak_pos", 0.5), 0.24)


def soft_impact(rng, p):
    n = int(p.get("length", 0.6) * SR); t = _t(n); f0 = p.get("freq", 58)
    fr = f0 * (1 + 1.4 * np.exp(-t / 0.03))
    body = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (1 - np.exp(-t / 0.0015)) * np.exp(-t / 0.16)
    thump = _lp(rng.standard_normal(n), 900) * np.exp(-t / 0.025) * 1.2
    return body + thump, 0.0, "onset"


def riser(rng, p):
    L = p.get("length", 1.5); n = int(L * SR); t = _t(n)
    f = p.get("f_from", 180) * (p.get("f_to", 1800) / p.get("f_from", 180)) ** (t / L)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 6))
    noise = _swept_noise(rng, n, 400, 6000, 1.6)
    a = (t / L) ** 2.5
    y = (0.5 * saw / 2 + noise) * a
    fo = int(0.008 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    return y, L - 0.008, "peak"


def glitch(rng, p):
    L = p.get("length", 0.32); n = int(L * SR); y = np.zeros(n)
    k = int(rng.integers(5, 9)); pos = 0
    first = None
    for _ in range(k):
        seg = int(rng.uniform(0.012, 0.04) * SR)
        if pos + seg >= n: break
        f = rng.uniform(300, 2400); tt = _t(seg)
        sq = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + 0.5 * rng.standard_normal(seg)
        y[pos:pos + seg] = sq * rng.uniform(0.5, 1.0)
        first = pos if first is None else first
        pos += seg + int(rng.uniform(0.004, 0.03) * SR)
    return _bp(y, 200, 9000), (first or 0) / SR, "onset"


RECIPES = {"click": click, "tick": tick, "pop": pop, "whoosh_up": whoosh_up, "whoosh_down": whoosh_down,
           "swoosh": swoosh, "soft_impact": soft_impact, "riser": riser, "glitch": glitch}
CLASS_OF = {"whoosh_up": "whoosh", "whoosh_down": "whoosh", "soft_impact": "impact"}
TOL = {"onset": 0.002, "peak": 0.025}


def render(recipe, seed, params, lead=0.0, peak_db=-3.0):
    rng = np.random.default_rng(seed)
    y, anchor, kind = RECIPES[recipe](rng, params)
    y = np.asarray(y, np.float64)
    fi = int(0.0005 * SR)
    if kind == "onset" and fi: y[:fi] *= np.linspace(0, 1, fi)
    y = y / (np.abs(y).max() + 1e-12) * 10 ** (peak_db / 20)
    if lead > 0: y = np.concatenate([np.zeros(int(round(lead * SR))), y])
    return y, round(lead + anchor, 4), kind


def qc(path, designed_t, kind, peak_db):
    y = sl.decode(path, SR)
    f = sl.hit_features(y, SR)
    meas = f["onset_s"] if kind == "onset" else f["peak_s"]
    err = meas - designed_t
    ok_t = abs(err) <= TOL[kind]
    ok_p = abs(f["peak_dbfs"] - peak_db) <= 0.3
    return {"designed_anchor": kind, "designed_t_s": designed_t, "measured_t_s": meas, "error_ms": round(err * 1000, 2),
            "peak_dbfs": f["peak_dbfs"], "true_peak_dbtp": f["true_peak_dbtp"], "length_s": f["duration_s"],
            "onset_s": f["onset_s"], "peak_s": f["peak_s"], "acoustic_class": sl.acoustic_class(f)[0],
            "pass": bool(ok_t and ok_p)}


def make_one(recipe, out, seed, params, lead, peak_db, force):
    if recipe not in RECIPES: raise sl.UserError(f"unknown recipe {recipe!r}; choose from {', '.join(RECIPES)}")
    if out.suffix.lower() != ".wav": raise sl.UserError("output must be a .wav file")
    prov = out.with_name(out.name + ".provenance.json")
    sl.refuse_existing(out, force); sl.refuse_existing(prov, force)
    y, anchor, kind = render(recipe, seed, params, lead, peak_db)
    sl.write_wav(out, y, SR, 24)
    q = qc(out, anchor, kind, peak_db)
    meta = {"file": out.name, "sha256": sl.sha256(out), "created": sl.now_iso(), "generator": "director/sfx_synth.py",
            "recipe": recipe, "class": CLASS_OF.get(recipe, recipe), "seed": seed, "params": params, "lead_s": lead,
            "peak_db_target": peak_db, "sample_rate": SR, "licence": "self-generated",
            "licence_note": "Procedurally generated by the director skill; no third-party samples. Free to use and ship.",
            "shippable": True, "source": "procedural", "qc": q}
    sl.write_json(prov, meta, force=True)
    return meta


def parse_params(a):
    p = {}
    for k in ("length", "freq", "f_from", "f_to", "peak_pos", "width_oct"):
        v = getattr(a, k, None)
        if v is not None: p[k] = v
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list recipes")
    m = sub.add_parser("make", help="one sound"); m.add_argument("recipe"); m.add_argument("out")
    pk = sub.add_parser("pack", help="every recipe x variants into a folder"); pk.add_argument("outdir")
    pk.add_argument("--variants", type=int, default=2)
    for s in (m, pk):
        s.add_argument("--seed", type=int, default=1); s.add_argument("--lead", type=float, default=0.0, help="leading silence s")
        s.add_argument("--peak-db", type=float, default=-3.0); s.add_argument("--force", action="store_true")
    for k in ("length", "freq", "f_from", "f_to", "peak_pos", "width_oct"):
        m.add_argument("--" + k.replace("_", "-"), dest=k, type=float)
    a = ap.parse_args()
    if a.cmd == "list":
        for r in RECIPES: print(f"{r:12s} anchor={RECIPES[r](np.random.default_rng(0), {})[2]}")
        return 0
    if not -40 <= a.peak_db <= 0: raise sl.UserError("--peak-db must be between -40 and 0")
    if a.lead < 0 or a.lead > 5: raise sl.UserError("--lead must be 0..5 s")
    sl.need_ffmpeg()
    if a.cmd == "make":
        p = parse_params(a)
        if "length" in p and not 0.02 <= p["length"] <= 10: raise sl.UserError("--length must be 0.02..10 s")
        meta = make_one(a.recipe, Path(a.out), a.seed, p, a.lead, a.peak_db, a.force)
        print(json.dumps({"file": a.out, "qc": meta["qc"]}, indent=1))
        return 0 if meta["qc"]["pass"] else 1
    out = Path(a.outdir)
    if not out.exists(): out.mkdir(parents=True)
    if not 1 <= a.variants <= 20: raise sl.UserError("--variants must be 1..20")
    rows, bad = [], 0
    for r in RECIPES:
        for v in range(a.variants):
            seed = a.seed + v
            # variants differ in seed and a small, deterministic pitch/length shift
            shift = 1 + 0.08 * (v - (a.variants - 1) / 2)
            base = {"click": {"freq": 3200}, "tick": {"freq": 4600}, "pop": {"freq": 620}, "soft_impact": {"freq": 58}}.get(r, {})
            p = {k: round(val * shift, 2) for k, val in base.items()}
            meta = make_one(r, out / f"{r}_{v + 1:02d}.wav", seed, p, a.lead, a.peak_db, a.force)
            bad += not meta["qc"]["pass"]
            q = meta["qc"]; rows.append(f"{r}_{v+1:02d}  {q['designed_anchor']:5s} err {q['error_ms']:+6.2f} ms  peak {q['peak_dbfs']:6.2f} dBFS  "
                                       f"len {q['length_s']:.3f}s  class {q['acoustic_class']:8s} {'PASS' if q['pass'] else 'FAIL'}")
    print("\n".join(rows)); print(f"{len(rows) - bad}/{len(rows)} pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sl.run_cli(main)
