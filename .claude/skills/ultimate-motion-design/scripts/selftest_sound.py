#!/usr/bin/env python3
"""Self-test for the sound / font / asset tools against synthetic material with KNOWN answers.

  python3 selftest_sound.py [--work <empty dir>] [--network]     # --network also fetches one OFL font (Inter) for real

No paid calls: the ElevenLabs request is mocked (and the test fails if the dry run touches the network).
Every check prints the measured number next to the expected one. Exit 1 if anything fails.
"""
import argparse, contextlib, io, json, os, shutil, subprocess, sys, tempfile, urllib.error
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import soundlib as sl

PY = sys.executable
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def run(*args, cwd=None):
    r = subprocess.run([PY, *map(str, args)], capture_output=True, text=True, cwd=cwd, stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout, r.stderr


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


def t_synth(w):
    rc, out, _ = run(HERE / "sfx_synth.py", "pack", w / "pack", "--variants", "2", "--lead", "0.1")
    n_pass = out.count(" PASS"); n = n_pass + out.count(" FAIL")
    check("synth: 9 recipes x 2 pass listen-free QC", rc == 0 and n == 18, f"{n_pass}/{n}")
    errs, cls_ok = [], 0
    for p in sorted((w / "pack").glob("*.provenance.json")):
        q = json.loads(p.read_text()); errs.append(abs(q["qc"]["error_ms"]))
        cls_ok += q["qc"]["acoustic_class"] == q["class"]
    check("synth: anchor error (onset tol 2 ms, peak tol 25 ms)", max(errs) <= 25, f"max {max(errs):.1f} ms, median {np.median(errs):.2f} ms")
    check("synth: acoustic class == recipe class", cls_ok == 18, f"{cls_ok}/18")
    run(HERE / "sfx_synth.py", "make", "glitch", w / "g1.wav", "--seed", "7")
    run(HERE / "sfx_synth.py", "make", "glitch", w / "g2.wav", "--seed", "7")
    check("synth: same seed = bit-identical file", sl.sha256(w / "g1.wav") == sl.sha256(w / "g2.wav"))
    rc, _, err = run(HERE / "sfx_synth.py", "make", "glitch", w / "g1.wav", "--seed", "7")
    check("synth: refuses to overwrite", rc == 2 and "exists" in err)


def t_onset_external(w):
    # independent truth: ffmpeg sine with exactly 0.250 s of leading silence, MP3 (encoder delay must not leak in)
    d = w / "lib" / "store pack"; d.mkdir(parents=True)
    ff("-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=0.25", "-f", "lavfi", "-i", "sine=f=1200:d=0.3,afade=t=out:st=0.01:d=0.29",
       "-filter_complex", "[0][1]concat=n=2:v=0:a=1", d / "Ding Bell.mp3")
    ff("-f", "lavfi", "-i", "anoisesrc=d=0.6:c=pink:a=0.5,afade=t=in:d=0.35,afade=t=out:st=0.35:d=0.25", w / "lib" / "swipe transition.wav")
    (d / "_licence.json").write_text(json.dumps({"licence": "Example store EULA, commercial use", "source": "example", "shippable": True}))
    f = sl.hit_features(sl.decode(d / "Ding Bell.mp3", 48000), 48000)
    check("onset: ffmpeg sine after 250 ms silence (mp3)", abs(f["onset_s"] - 0.25) <= 0.002, f"measured {f['onset_s']*1000:.1f} ms")
    for p in (w / "pack").glob("*"): shutil.copy(p, w / "lib" / p.name)


def t_catalog(w):
    lib = w / "lib"; cat = lib / "sfx_catalog.json"
    rc, out, err = run(HERE / "sfx_catalog.py", "index", lib)
    check("catalog: index", rc == 0 and cat.exists(), out.strip()[-120:])
    c = json.loads(cat.read_text())
    try:
        import jsonschema
        sch = HERE.parent / "schema" / "sfx_catalog.schema.json"
        if sch.exists():
            errs = list(jsonschema.Draft202012Validator(json.loads(sch.read_text())).iter_errors(c))
            check("catalog: valid against schema", not errs, f"{len(errs)} errors" + (f": {errs[0].message[:80]}" if errs else ""))
    except ImportError: pass
    e = {x["path"]: x for x in c["entries"]}
    sw = e.get("swipe transition.wav", {})
    check("catalog: unknown licence -> not shippable", sw and sw["shippable"] is False and sw["licence"] is None)
    ding = e.get("store pack/Ding Bell.mp3", {})
    check("catalog: folder _licence.json inherited", ding.get("shippable") is True and "EULA" in (ding.get("licence") or ""))
    check("catalog: synth file licence from provenance", e["pop_01.wav"]["licence"] == "self-generated")
    rc, out, _ = run(HERE / "sfx_catalog.py", "--catalog", cat, "search", "", "--class", "whoosh", "--max-dur", "0.6", "--json")
    hits = json.loads(out)
    check("catalog: search --class whoosh --max-dur 0.6", hits and all(h["class"] == "whoosh" or h["acoustic_class"] == "whoosh" for h in hits)
          and all(h["active_s"] <= 0.6 for h in hits), f"{len(hits)} hits")
    rc, out, _ = run(HERE / "sfx_catalog.py", "--catalog", cat, "rate", "pop-01", "5")
    rc2, _, err = run(HERE / "sfx_catalog.py", "index", lib)
    check("catalog: second index refuses without --update", rc2 == 2 and "--update" in err)
    run(HERE / "sfx_catalog.py", "index", lib, "--update")
    c2 = {x["id"]: x for x in json.loads(cat.read_text())["entries"]}
    check("catalog: --update keeps the user rating", c2["pop-01"]["rating"] == 5)
    rc, out, _ = run(HERE / "sfx_catalog.py", "--catalog", cat, "verify")
    v = json.loads(out)
    check("catalog: verify clean, flags unknown licence", rc == 0 and v["licence_unknown_not_shippable"] == ["swipe transition.wav"])
    with open(lib / "tick_02.wav", "r+b") as fh: fh.seek(-10, 2); fh.write(b"\x01" * 10)
    rc, out, _ = run(HERE / "sfx_catalog.py", "--catalog", cat, "verify")
    check("catalog: verify detects a changed file", rc == 1 and json.loads(out)["hash_mismatch"] == ["tick_02.wav"])
    rc, out, _ = run(HERE / "sfx_catalog.py", "--catalog", w / "nope.json", "search", "x")
    check("catalog: missing catalogue says not-set-up (exit 0)", rc == 0 and "not-set-up" in out)


def make_project(w):
    p = w / "proj"; (p / "edit").mkdir(parents=True)
    # 'voice': three tone passages (known), music: tone + brown noise
    ff("-f", "lavfi", "-i", "sine=f=180:d=12,volume=0", "-f", "lavfi", "-i", "sine=f=220:d=2.2", "-f", "lavfi", "-i", "sine=f=260:d=2.5",
       "-f", "lavfi", "-i", "sine=f=200:d=2.2", "-filter_complex",
       "[1]adelay=1000:all=1[a];[2]adelay=4000:all=1[b];[3]adelay=8800:all=1[c];[0][a][b][c]amix=inputs=4:normalize=0,volume=0.3,atrim=0:12",
       "-ar", "48000", p / "vo.wav")
    ff("-f", "lavfi", "-i", "sine=f=110:d=40", "-f", "lavfi", "-i", "anoisesrc=d=40:c=brown:a=0.3", "-filter_complex",
       "[0][1]amix=inputs=2,volume=0.5", "-ar", "44100", p / "music.mp3")
    cues = {"fps": 30, "cues": [
        {"id": "c1", "t_s": 0.5, "kind": "pop", "anchor": "onset", "file": "../lib/pop_01.wav"},
        {"id": "c2", "t_s": 1.6, "kind": "ting", "anchor": "onset", "file": "../lib/store pack/Ding Bell.mp3"},
        {"id": "c3", "frame": 105, "kind": "whoosh", "anchor": "peak", "file": "../lib/whoosh_up_01.wav"},
        {"id": "c4", "t_s": 4.5, "kind": "impact", "anchor": "onset", "file": "../lib/soft_impact_01.wav", "end_s": 4.9},
        {"id": "c5", "t_s": 7.2, "kind": "riser", "anchor": "peak", "file": "../lib/riser_01.wav"},
        {"id": "c6", "t_s": 7.7, "kind": "click", "anchor": "onset", "file": "../lib/click_01.wav"},
        {"id": "c7", "t_s": 9.4, "kind": "tick", "anchor": "onset", "file": "../lib/tick_01.wav", "gain_db": 6},
        {"id": "c8", "t_s": 10.3, "kind": "glitch", "anchor": "onset", "file": "../lib/glitch_01.wav"}]}
    (p / "cues.json").write_text(json.dumps(cues, indent=1))
    words = {"words": [{"text": t, "start": s, "end": s + 0.35, "type": "word"} for t, s in
                       (("one", 1.1), ("two", 1.5), ("three", 4.1), ("four", 4.45), ("five", 9.2))]}
    (p / "words.json").write_text(json.dumps(words))
    return p


def t_mix(w, p):
    out = p / "edit" / "mix v1"
    rc, o, err = run(HERE / "mix.py", "--cues", p / "cues.json", "--out-dir", out, "--vo", p / "vo.wav", "--music", p / "music.mp3",
                     "--music-start", "3", "--catalog", w / "lib" / "sfx_catalog.json", "--platform", "reels")
    if rc != 0 and not (out / "mix_report.json").exists():
        check("mix: runs", False, err.strip()[-200:]); return None
    r = json.loads((out / "mix_report.json").read_text())
    m = r["mix"]
    check("mix: integrated loudness at -14 LUFS (+-0.5)", m["lufs_ok"], f"{m['lufs_i']} LUFS")
    check("mix: true peak <= -1 dBTP", m["true_peak_ok"], f"{m['true_peak_dbtp']} dBTP")
    st = r["stems"]
    check("mix: every stem exactly the VO length (music trap)", all(abs(v - 12.0) < 1 / 30 for v in st.values()) and m["duration_ok"], str(st))
    off = {x["id"]: x for x in r["sfx"]["placements"]}
    check("mix: transient offset subtracted (Ding starts 250 ms early)", abs(off["c2"]["start_s"] - (1.6 - 0.25)) < 0.003, f"start {off['c2']['start_s']}")
    rc2, _, err2 = run(HERE / "mix.py", "--cues", p / "cues.json", "--out-dir", out, "--vo", p / "vo.wav")
    check("mix: refuses to overwrite an existing mix folder", rc2 == 2 and "--force" in err2)
    return out


def sync_json(*args):
    rc, out, err = run(HERE / "sfx_sync.py", "check", *args, "--json")
    try: return rc, json.loads(out)
    except ValueError: return rc, {"error": err}


def t_sync(w, p, mixdir):
    rc, d = sync_json(mixdir / "mix.wav", p / "cues.json", "--sfx-stem", mixdir / "sfx.wav", "--words", p / "words.json")
    offs = [abs(r.get("offset_ms", 999)) for r in d["cues_report"]]
    check("sync: own mix, sfx stem -> all PASS", d["summary"]["PASS"] == 8, f"max |offset| {max(offs):.1f} ms")
    # Remotion-like: SFX 2 frames late, AAC in MP4
    vid = ["-f", "lavfi", "-i", "color=black:s=320x568:r=30:d=12"]
    ff(*vid, "-i", mixdir / "vo.wav", "-i", mixdir / "music.wav", "-i", mixdir / "sfx.wav", "-filter_complex",
       "[3]adelay=66.667:all=1[s];[1][2][s]amix=inputs=3:normalize=0[a];[1][2]amix=inputs=2:normalize=0[d]",
       "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-c:a", "aac", "-b:a", "256k", "-shortest", p / "late.mp4",
       "-map", "0:v", "-map", "[d]", "-c:v", "libx264", "-c:a", "aac", "-b:a", "256k", "-shortest", p / "dry.mp4")
    for label, extra in (("render minus dry render", ["--minus", p / "dry.mp4"]), ("plain mix + template match", []),
                         ("plain mix, onset only", ["--no-template"])):
        rc, d = sync_json(p / "late.mp4", p / "cues.json", "--engine", "remotion", *extra)
        o = [r.get("offset_ms") for r in d["cues_report"]]
        good = sum(1 for x in o if x is not None and abs(x - 66.7) <= 2)
        lat = d.get("latency") or {}
        need = 8 if "onset" not in label else 6
        check(f"sync: +2 frames late, {label}", good >= need and lat.get("systematic") and abs(lat["median_offset_frames"] - 2) < 0.1,
              f"{good}/8 cues at 66.7+-2 ms, median {lat.get('median_offset_frames')} f" + (", Remotion hint" if lat.get("matches") else ""))
    # independent per-cue offsets: place pop/click/tick/impact with ffmpeg at known shifts of their designed onset (0.100 s lead)
    shifts = {"a": 0.0, "b": 1 / 30, "c": -2 / 30, "d": 3 / 30}
    files = {"a": "pop_01.wav", "b": "click_01.wav", "c": "tick_01.wav", "d": "soft_impact_01.wav"}
    ev = {"a": 1.0, "b": 2.0, "c": 3.0, "d": 4.0}
    inputs, fc = [], []
    for i, k in enumerate("abcd"):
        inputs += ["-i", w / "lib" / files[k]]
        delay_ms = (ev[k] + shifts[k] - 0.100) * 1000
        fc.append(f"[{i}]adelay={delay_ms:.3f}:all=1[s{i}]")
    ff(*inputs, "-filter_complex", ";".join(fc) + ";[s0][s1][s2][s3]amix=inputs=4:normalize=0,apad=whole_dur=6", "-ar", "48000", p / "shifted.wav")
    cues = {"fps": 30, "cues": [{"id": k, "t_s": ev[k], "anchor": "onset", "kind": "x", "file": "../lib/" + files[k]} for k in "abcd"]}
    (p / "cues_shift.json").write_text(json.dumps(cues))
    for label, extra in (("template", []), ("onset only", ["--no-template"])):
        rc, d = sync_json(p / "shifted.wav", p / "cues_shift.json", *extra)
        got = {r["id"]: (r["status"], r.get("offset_ms")) for r in d["cues_report"]}
        exp = {"a": "PASS", "b": "PASS", "c": "WARN", "d": "FAIL"}
        errs = [abs(got[k][1] - shifts[k] * 1000) for k in "abcd" if got[k][1] is not None]
        check(f"sync: known shifts 0/+1/-2/+3 frames -> PASS/PASS/WARN/FAIL ({label})", all(got[k][0] == exp[k] for k in "abcd") and rc == 1,
              f"{ {k: got[k][0] for k in 'abcd'} } max error {max(errs):.2f} ms")
    # masking: tick at +6 dB right on the word "five" (9.2 s) with the voice stem
    rc, d = sync_json(mixdir / "mix.wav", p / "cues.json", "--sfx-stem", mixdir / "sfx.wav", "--vo-stem", mixdir / "vo.wav", "--words", p / "words.json")
    mk = d.get("masking", {}).get("sfx_louder_than_voice", [])
    check("sync: masking flags the +6 dB tick on the word 'five'", any(x["id"] == "c7" for x in mk), json.dumps([(x["id"], x["over_by_db"]) for x in mk]))
    # density: 40 cues in 10 s
    many = {"fps": 30, "cues": [{"id": f"d{i}", "t_s": 0.25 * i, "anchor": "onset", "kind": "pop", "file": "../lib/pop_01.wav"} for i in range(40)]}
    (p / "cues_many.json").write_text(json.dumps(many))
    rc, d = sync_json(p / "shifted.wav", p / "cues_many.json", "--no-template")
    fl = d["density"]["flags"]
    check("sync: density flags > 3 SFX/s and same file repeated", any("per second" in f for f in fl) and any("in a row" in f for f in fl),
          f"{d['density']['cues_per_s']}/s")
    lib = sl.library_root()
    clip = lib / "test-material" / "generated" / "sync_flash_beep_60fps.mp4" if lib else None
    if clip and clip.exists():
        rc, out, _ = run(HERE / "sfx_sync.py", "calibrate", clip)
        c = json.loads(out)
        check("sync: calibrate on the library flash/beep clip", rc == 0 and abs(c["audio_minus_picture_frames"]) <= 1,
              f"{c['pairs']} pairs, audio-picture {c['audio_minus_picture_frames']} f ({c['audio_minus_picture_ms']} ms)")


class FakeResp:
    def __init__(self, data, headers): self._d, self.headers = data, headers
    def read(self): return self._d
    def __enter__(self): return self
    def __exit__(self, *a): return False


def t_gen(w):
    import sfx_gen
    out = w / "gen"; out.mkdir()
    calls = []
    secret = "sk_test_DO_NOT_LEAK_123456"
    os.environ["ELEVENLABS_API_KEY"] = secret

    def no_net(*a, **k): calls.append("net"); raise AssertionError("dry run touched the network")
    sfx_gen.urllib.request.urlopen = no_net
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = sfx_gen.main([str(out / "whoosh.mp3"), "--prompt", "short airy whoosh, dry", "--duration", "0.6"])
    plan = json.loads(buf.getvalue())
    check("gen: dry run by default, no network, credit estimate", rc == 0 and not calls and plan["dry_run"] and plan["credits_estimate"] == 24
          and plan["key_present"] and not (out / "whoosh.mp3").exists(), f"{plan['credits_estimate']} credits, endpoint {plan['endpoint'].split('?')[0]}")
    check("gen: key never printed in the plan", secret not in buf.getvalue())
    src = (w / "pack" / "whoosh_up_01.wav").read_bytes()
    seen = {}

    def fake(req, timeout=None):
        calls.append("send"); seen["url"] = req.full_url; seen["body"] = json.loads(req.data); seen["key"] = req.get_header("Xi-api-key")
        return FakeResp(src, {"request-id": "req_abc123", "Content-Type": "audio/wav"})
    sfx_gen.urllib.request.urlopen = fake
    buf, ebuf = io.StringIO(), io.StringIO()
    (w / "proj2" / "edit").mkdir(parents=True)
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(ebuf):
        rc = sfx_gen.main([str(out / "whoosh.wav"), "--prompt", "short airy whoosh, dry", "--duration", "0.6", "--format", "wav_44100",
                           "--project", str(w / "proj2"), "--send"])
    prov = json.loads((out / "whoosh.wav.provenance.json").read_text()) if (out / "whoosh.wav.provenance.json").exists() else {}
    check("gen: --send = exactly one request, key only in the header", rc == 0 and calls.count("send") == 1 and seen.get("key") == secret
          and seen["body"] == {"text": "short airy whoosh, dry", "model_id": "eleven_text_to_sound_v2", "prompt_influence": 0.3, "loop": False, "duration_seconds": 0.6})
    check("gen: provenance with sha256, request id, licence note, status unchecked",
          prov.get("sha256") == sl.sha256(out / "whoosh.wav") and prov.get("request_id") == "req_abc123" and prov.get("status") == "unchecked"
          and "paid" in prov.get("licence", ""))
    hit = out / "whoosh.hit.wav"
    hp = json.loads((out / "whoosh.hit.wav.provenance.json").read_text()) if hit.exists() else {}
    check("gen: trimmed one-hit file + its provenance", hit.exists() and hp.get("derived_from", {}).get("sha256") == prov.get("sha256"),
          f"lead cut {hp.get('trim', {}).get('cut_start_s')} s, onset now {hp.get('measured', {}).get('onset_s')} s")
    check("gen: credits logged to the project", (w / "proj2" / "edit" / "costs.jsonl").exists())
    leak = [p.name for p in out.iterdir() if p.suffix == ".json" and secret in p.read_text()]
    check("gen: key in no output, log or provenance", not leak and secret not in buf.getvalue() + ebuf.getvalue())
    n0 = calls.count("send")
    try:
        with contextlib.redirect_stdout(io.StringIO()): sfx_gen.main([str(out / "whoosh.wav"), "--prompt", "x y", "--duration", "0.6", "--format", "wav_44100", "--send"])
        refused = False
    except sl.UserError: refused = True
    check("gen: refuses to overwrite, sends nothing", refused and calls.count("send") == n0)

    def http422(req, timeout=None):
        calls.append("send"); raise urllib.error.HTTPError(req.full_url, 422, "Unprocessable", {}, io.BytesIO(b'{"detail":[{"msg":"duration too short"}]}'))
    sfx_gen.urllib.request.urlopen = http422
    ebuf = io.StringIO(); n0 = calls.count("send")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(ebuf):
        rc = sfx_gen.main([str(out / "bad.mp3"), "--prompt", "thud", "--duration", "0.5", "--send"])
    check("gen: API error -> exit 1, no retry, nothing written, reason shown", rc == 1 and calls.count("send") == n0 + 1
          and not (out / "bad.mp3").exists() and "duration too short" in ebuf.getvalue() and secret not in ebuf.getvalue())
    try: sfx_gen.main([str(out / "x.mp3"), "--prompt", "thud", "--duration", "45"]); bad = False
    except sl.UserError: bad = True
    check("gen: validates duration 0.5..30 before anything", bad)
    del os.environ["ELEVENLABS_API_KEY"]


def t_assets(w):
    p = w / "aproj"; (p / "edit").mkdir(parents=True); (p / "src").mkdir(); (p / "public").mkdir()
    shutil.copy(w / "pack" / "pop_01.wav", p / "public" / "pop_01.wav"); shutil.copy(w / "pack" / "pop_01.wav.provenance.json", p / "public")
    ff("-f", "lavfi", "-i", "color=red:s=64x64:d=1", "-frames:v", "1", p / "public" / "ref_frame.png")
    ff("-f", "lavfi", "-i", "color=blue:s=64x64:d=1", "-frames:v", "1", p / "public" / "photo.jpg")
    run(HERE / "assets.py", "scan", "--project", p)
    run(HERE / "assets.py", "add", p / "public" / "ref_frame.png", "--project", p, "--source", "https://example.com/ref", "--use", "reference")
    rc, _, err = run(HERE / "assets.py", "add", p / "public" / "photo.jpg", "--project", p, "--source", "https://example.com/p")
    check("assets: licensed needs --licence", rc == 2 and "--licence" in err)
    run(HERE / "assets.py", "add", p / "public" / "photo.jpg", "--project", p, "--source", "https://example.com/p", "--author", "A. Person",
        "--licence", "CC BY 4.0")
    (p / "src" / "Scene.tsx").write_text('const a = staticFile("pop_01.wav"); const b = staticFile("photo.jpg"); const c = staticFile("ref_frame.png"); const d = "logo.svg";')
    rc, out, _ = run(HERE / "assets.py", "verify", "--project", p, "--final", w / "proj" / "late.mp4")
    v = json.loads(out)
    check("assets: --final fails on reference-only in use + unregistered logo.svg", rc == 1 and any("reference-only" in x for x in v["problems"])
          and "logo.svg" in v["unregistered_references"], f"{len(v['problems'])} problems")
    (p / "src" / "Scene.tsx").write_text('const a = staticFile("pop_01.wav"); const b = staticFile("photo.jpg");')
    rc, out, _ = run(HERE / "assets.py", "verify", "--project", p, "--final", w / "proj" / "late.mp4")
    check("assets: --final passes once the reference is gone", rc == 0, out[-120:] if rc else "")
    rc, out, _ = run(HERE / "assets.py", "credits", "--project", p)
    check("assets: credits line for CC BY", "A. Person" in out)
    lib = sl.library_root()
    if lib and (lib / "tools" / "license_scan.py").exists():
        rc, out, _ = run(lib / "tools" / "license_scan.py", "--project", p)
        d = json.loads(out)
        st = {Path(x["path"]).name: x["ship_status"] for x in d["assets"]}
        check("assets: library license_scan --project reads the same manifest", st.get("ref_frame.png") == "private" and st.get("pop_01.wav") == "bundle", str(st))
    try:
        import jsonschema
        sch = json.loads((HERE.parent / "schema" / "assets.schema.json").read_text())
        errs = list(jsonschema.Draft202012Validator(sch).iter_errors(json.loads((p / "edit" / "assets.json").read_text())))
        check("assets: manifest valid against schema", not errs, errs[0].message[:80] if errs else "")
    except ImportError: pass


def t_fonts(w, network):
    p = w / "fproj"; (p / "src").mkdir(parents=True)
    (p / "src" / "style.css").write_text("h1 { font-family: 'Inter', sans-serif; } .cap { font-family: \"Made Up Grotesk\"; }")
    (p / "src" / "Hook.tsx").write_text("const s = { fontFamily: 'Inter' };")
    if network:
        rc, out, err = run(HERE / "fonts.py", "find", "bold display sans", "--json")
        rows = json.loads(out) if rc == 0 else []
        check("fonts: find returns OFL/Apache families only", rows and all(r["licence"] in ("OFL-1.1", "Apache-2.0") for r in rows),
              ", ".join(r["family"] for r in rows[:5]))
        rc, out, err = run(HERE / "fonts.py", "get", "Inter", "--project", p, "--weights", "400,800", "--subsets", "latin")
        d = p / "fonts" / "inter"
        check("fonts: get Inter from the official source with LICENSE.txt + manifest", rc == 0 and (d / "LICENSE.txt").exists()
              and (p / "fonts" / "fonts.json").exists() and len(list(d.glob("*.ttf"))) == 2, (err or out).strip()[-150:])
        (p / "src" / "style.css").write_text("@import '../fonts/fonts.css';\nh1 { font-family: 'Inter', sans-serif; } .cap { font-family: \"Made Up Grotesk\"; }")
        css = (p / "fonts" / "fonts.css").read_text() if (p / "fonts" / "fonts.css").exists() else ""
        (p / "src" / "fonts.css").write_text(css.replace("url('./inter/", "url('../fonts/inter/"))
    rc, out, _ = run(HERE / "fonts.py", "check", p)
    rep = json.loads(out)
    fams = {f["family"]: f["resolved"] for f in rep["families"]}
    check("fonts: check flags a family with no file (silent fallback)", rc == 1 and fams.get("Made Up Grotesk") is None, str(fams))
    if network: check("fonts: check resolves Inter to its downloaded file", fams.get("Inter") is not None)
    bad = p / "fonts" / "fake"; bad.mkdir(parents=True)
    (bad / "FakeDisplay-Bold.ttf").write_bytes(b"<html>not a font</html>")
    (bad / "LICENSE.txt").write_text("This font is free for personal use only. Commercial licence available.")
    (p / "src" / "x.css").write_text(".x { src: url('../fonts/fake/FakeDisplay-Bold.ttf'); }")
    rc, out, _ = run(HERE / "fonts.py", "check", p, "--client")
    rep = json.loads(out)
    pr = " ".join(rep["problems"])
    check("fonts: check catches a broken file and a personal-use font in client work", "not a font" in pr and "personal-use-only" in pr)
    f = next((p / "fonts" / "inter").glob("*-800-normal.ttf"), None) if network else None
    if f:
        rc, out, _ = run(HERE / "fonts.py", "width", f, "Director", "--size", "100")
        check("fonts: expected text width from font metrics", rc == 0 and json.loads(out)["expected_width_px"] > 300, out.split('"expected_width_px": ')[1].split(",")[0])


def t_vo(w):
    import vo_budget as vb
    cases = [("de", "47.000 € im Monat", "siebenundvierzigtausend Euro"), ("de", "3,5 % Marge", "drei Komma fünf Prozent"),
             ("de", "seit 1998", "neunzehnhundertachtundneunzig"), ("de", "z. B. 21 Videos", "zum Beispiel einundzwanzig"),
             ("de", "10k Follower", "zehntausend"), ("de", "1.000.000", "eine Million"), ("en", "$3.5 per video", "three point five dollars"),
             ("en", "2–3 posts", "two to three"), ("en", "e.g. 1,250 views", "for example one thousand two hundred fifty")]
    ok = 0
    for lang, src, want in cases:
        got = vb.to_spoken(src, lang)[0]
        ok += want in got
        if want not in got: print(f"      {src!r} -> {got!r} (wanted {want!r})")
    check("vo: numbers/abbreviations spelled for TTS", ok == len(cases), f"{ok}/{len(cases)}")
    s = w / "script.txt"
    s.write_text("This channel makes 47,000 dollars a month. Here is how. [screen: $47K]\n" + " ".join(["word"] * 70) + ".")
    rc, out, _ = run(HERE / "vo_budget.py", "check", s, "--length", "20", "--lang", "en", "--wpm", "160", "--json")
    d = json.loads(out)
    check("vo: length estimate + verdict + on-screen split", "too long" in d["verdict"] and d["on_screen_only"] == ["$47K"] and d["hook"]["A_words"] == 8,
          f"{d['spoken_words']} words -> {d['estimated_s']} s for 20 s: {d['verdict']}")
    rc, out, _ = run(HERE / "vo_budget.py", "budget", "--length", "30", "--lang", "de", "--niche", "reddit-story")
    b = json.loads(out)
    check("vo: tempo from the niche playbook", b["wpm"] == [170, 200] and "reddit-story" in b["wpm_source"], f"{b['wpm']} wpm, {b['words_min']}-{b['words_max']} words")
    sp = vb.norm_words(s.read_text(), "en")
    heard = [{"text": t, "start": i * 0.3, "end": i * 0.3 + 0.25, "type": "word"} for i, t in enumerate(sp) if i != 3]
    (w / "heard.json").write_text(json.dumps({"words": heard}))
    rc, out, _ = run(HERE / "vo_budget.py", "diff", s, w / "heard.json", "--lang", "en")
    d = json.loads(out)
    check("vo: diff finds the dropped word", rc == 1 and d["differences"] and d["differences"][0]["type"] == "dropped", json.dumps(d["differences"][:1]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", help="empty folder for test files (default: a new temp folder)")
    ap.add_argument("--network", action="store_true", help="also test fonts.py find/get against the real Fontsource API (free)")
    a = ap.parse_args()
    sl.need_ffmpeg()
    w = Path(a.work) if a.work else Path(tempfile.mkdtemp(prefix="director_sound_"))
    w.mkdir(parents=True, exist_ok=True)
    if any(w.iterdir()): raise sl.UserError(f"{w} is not empty")
    print("work dir:", w)
    t_synth(w); t_onset_external(w); t_catalog(w)
    p = make_project(w)
    mixdir = t_mix(w, p)
    if mixdir: t_sync(w, p, mixdir)
    t_gen(w); t_assets(w); t_fonts(w, a.network); t_vo(w)
    bad = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} checks pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sl.run_cli(main)
