#!/usr/bin/env python3
"""Self-test: every director script against synthetic material with known answers. No network, no paid calls.

  python3 selftest.py [--work DIR] [--full] [--keep] [--json]

Builds its own material in a temp folder (or --work, which must be empty): a 720x1280 and a 640x360 test video,
a voiceover with tone bursts at known times (= words), an SFX blip, a fake profile + .env with a DUMMY key.
Checks per script: --help works, bad input -> one-line error + non-zero exit (no traceback), the real job gives the
expected numbers (sizes, durations, gaps, frame counts, hash warnings), outputs are never overwritten.
--full also runs selftest_ref.py and selftest_compare.py (ref_analyze / ref_compare ground truth, ~2 min, needs opencv + scipy).
Exit 0 = all passed; 1 = at least one failure; the summary lists each check.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
PY = sys.executable
DUMMY_KEY = "sk_selftest_0123456789abcdef0123456789abcdef"

SCRIPTS = ["config.py", "doctor.py", "profile.py", "project.py", "beats.py", "sheet.py", "grid.py", "checkmarks.py", "captions.py",
           "tighten.py", "build_story.py", "tts.py", "transcribe.py", "curves.py", "ref_analyze.py", "selftest_ref.py", "ref_compare.py", "selftest_compare.py", "blender_render.py", "release.py", "storyboard.py", "lessons.py", "board.py", "figma_board.py", "premium.py"]


class T:
    def __init__(self, work, env):
        self.work, self.env, self.results = work, env, []

    def run(self, script, *args, ok=True, timeout=300, stdin=None):
        cmd = [PY, str(HERE / script), *map(str, args)]
        try:
            return subprocess.run(cmd, capture_output=True, text=True, env=self.env, cwd=str(self.work), timeout=timeout,
                                  stdin=subprocess.DEVNULL if stdin is None else None, input=stdin)
        except subprocess.TimeoutExpired:
            return subprocess.CompletedProcess(cmd, 124, "", f"timeout after {timeout} s")

    def check(self, name, cond, detail=""):
        self.results.append({"name": name, "ok": bool(cond), "detail": str(detail)[:300]})
        print(f"{'PASS' if cond else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not cond else ""), flush=True)
        return bool(cond)

    def clean_error(self, name, r):
        """Non-zero exit, no traceback, error text present."""
        one = r.returncode != 0 and "Traceback" not in r.stderr and r.stderr.strip() != ""
        return self.check(name, one, f"exit {r.returncode}, stderr: {r.stderr.strip()[-200:]}")


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


def probe_dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def make_material(w):
    m = w / "material"; m.mkdir()
    ff("-f", "lavfi", "-i", "testsrc2=s=720x1280:r=30:d=4", "-f", "lavfi", "-i", "sine=f=330:d=4", "-c:v", "libx264", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-shortest", m / "clip 720x1280.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", m / "wide.mp4")
    # voiceover: tone bursts = words. Gaps: 0.2 s (kept), 1.0 s and 0.8 s (tightened to 0.32)
    bursts = [(0.10, 0.40), (0.60, 0.90), (1.90, 2.20), (2.40, 2.70), (3.50, 3.80)]
    expr = "+".join(f"between(t,{a},{b})" for a, b in bursts)
    ff("-f", "lavfi", "-i", "sine=f=220:d=4.2:sample_rate=48000", "-af", f"volume='if({expr},0.5,0)':eval=frame", "-ar", "48000", m / "vo.wav")
    words = [{"text": t, "start": a, "end": b, "type": "word"} for t, (a, b) in zip(["One", "two.", "Three", "four", "five."], bursts)]
    words.insert(1, {"text": " ", "start": 0.4, "end": 0.6, "type": "spacing"})
    (m / "words.json").write_text(json.dumps({"words": words}))
    ff("-f", "lavfi", "-i", "sine=f=1500:d=0.12", m / "blip.wav")
    return m


def main():
    missing = [m for m in ("numpy", "PIL") if __import__("importlib.util").util.find_spec(m) is None]
    if missing:
        names = {"PIL": "Pillow"}
        sys.exit("selftest needs: " + ", ".join(names.get(m, m) for m in missing)
                 + "  ->  python3 -m pip install --user " + " ".join(names.get(m, m) for m in missing)
                 + "   (scripts/doctor.py lists everything else)")
    ap = argparse.ArgumentParser(description="Run every director script against synthetic material (no network, no paid calls).")
    ap.add_argument("--work", help="empty work folder (default: new temp folder)")
    ap.add_argument("--full", action="store_true", help="also run selftest_ref.py (slow, needs opencv + scipy)")
    ap.add_argument("--keep", action="store_true", help="keep the temp folder")
    ap.add_argument("--json", action="store_true", help="print a JSON summary at the end")
    a = ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("error: ffmpeg/ffprobe not found — the selftest needs them (run doctor.py)", file=sys.stderr); sys.exit(2)
    if a.work:
        work = Path(a.work)
        if work.exists() and any(work.iterdir()):
            print(f"error: --work {work} is not empty", file=sys.stderr); sys.exit(2)
        work.mkdir(parents=True, exist_ok=True)
    else:
        work = Path(tempfile.mkdtemp(prefix="director selftest "))   # space in the path on purpose
    home = work / "home"; home.mkdir()
    (home / "profile.json").write_text(json.dumps({"language": "en", "voices": [{"name": "Narrator", "id": "voice123", "default": True,
                                                                                 "settings": {"model_id": "eleven_multilingual_v2"}}]}))
    canary = work / "pwned"
    (home / ".env").write_text(f"# test\nELEVENLABS_API_KEY={DUMMY_KEY}\nEVIL=$(touch '{canary}')\n")
    os.chmod(home / ".env", 0o600)
    env = dict(os.environ, DIRECTOR_HOME=str(home), PYTHONDONTWRITEBYTECODE="1")
    env.pop("ELEVENLABS_API_KEY", None)
    t = T(work, env); t0 = time.time()
    m = make_material(work)
    clip, wide, vo, words, blip = m / "clip 720x1280.mp4", m / "wide.mp4", m / "vo.wav", m / "words.json", m / "blip.wav"

    # ---- static: compile all scripts (Python 3.9 syntax), --help everywhere
    for s in SCRIPTS:
        p = HERE / s
        if not p.exists():
            if s != "release.py":          # seller tool, not part of a buyer package
                t.check(f"{s} exists", False, "missing")
            continue
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec"); comp = True
        except SyntaxError as e:
            comp = False; t.check(f"{s} compiles", False, e)
        if comp:
            r = t.run(s, "--help", timeout=60)
            t.check(f"{s} --help", r.returncode == 0 and "usage" in r.stdout.lower(), r.stderr[-200:])

    # ---- every other script in scripts/: compiles, --help, bad input never crashes with a traceback
    others = sorted(p.name for p in HERE.glob("*.py") if p.name not in SCRIPTS + ["selftest.py"] and not p.name.startswith("_"))
    for s in others:
        p = HERE / s
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as e:
            t.check(f"{s} compiles", False, e); continue
        if "__main__" not in p.read_text(encoding="utf-8"):
            continue                                   # pure module
        r = t.run(s, "--help", timeout=20)
        if not t.check(f"{s} --help", r.returncode == 0 and "usage" in r.stdout.lower(), r.stderr[-200:]):
            continue                                   # no CLI contract: do not feed it bad input or run it as a sibling test
        if s.startswith("selftest"):
            continue
        r = t.run(s, work / "no such input.mp4", work / "no such output", timeout=60)
        t.check(f"{s}: bad input -> no traceback", "Traceback" not in r.stderr, r.stderr[-200:])
    helped = {x["name"][:-len(" --help")] for x in t.results if x["name"].endswith(" --help") and x["ok"]}
    for s in [x for x in others if x.startswith("selftest") and x not in ("selftest_ref.py", "selftest_compare.py") and x in helped]:
        sub = work / ("sub_" + s[:-3]); sub.mkdir()
        r = t.run(s, "--work", sub, timeout=900)
        tail = (r.stdout.strip().splitlines() or [""])[-1]
        t.check(f"{s} (sibling self-test)", r.returncode == 0, (tail + " " + r.stderr[-200:]).strip())

    # ---- companions: manifest valid, dry run fetches nothing, noncommercial needs explicit acceptance
    t.env["DIRECTOR_SKILLS_DIR"] = str(work / "skills")
    r = t.run("companions.py", "list", "--json")
    try:
        rows = json.loads(r.stdout)
    except ValueError:
        rows = []
    t.check("companions list: every entry has licence + commercial flag", r.returncode == 0 and rows and
            all(x["licence"] and isinstance(x["commercial"], bool) for x in rows), r.stderr[-200:])
    names = [x["name"] for x in rows if x["commercial"]]
    r = t.run("companions.py", "install", *names[:2])
    t.check("companions install without --yes: dry run, nothing written", r.returncode == 0 and "dry run" in r.stdout
            and not (work / "skills").exists(), r.stderr[-200:])
    nc = [x["name"] for x in rows if not x["commercial"]]
    if nc:
        t.clean_error("companions: noncommercial refused without --accept-noncommercial", t.run("companions.py", "install", nc[0], "--yes"))
    t.env.pop("DIRECTOR_SKILLS_DIR", None)

    # ---- storyboard: two directions, skeleton from the voice-over, check, text + html, animatic on the VO
    sb = work / "sb"; sb.mkdir()
    idea = lambda vid, car: {"id": vid, "title": vid, "pitch": "p", "carrier": car, "arc": "chaos of clips, the lens focuses, one film",
                             "hook": "frame 0 shows the lens over a storm", "payoff": "the lens becomes the play button",
                             "moments": [{"t": "0-2 s", "world": "storm", "what": "x"}, {"t": "2-4 s", "world": "map", "what": "y"},
                                         {"t": "4-6 s", "world": "desk", "what": "z"}]}
    (sb / "concepts.json").write_text(json.dumps({"title": "T", "variants": [idea("A", "a glass lens over every world"),
                                                                             idea("B", "a paper strip folding into scenes")]}))
    (sb / "thin.json").write_text(json.dumps({"title": "T", "variants": [
        {"id": "A", "title": "a", "pitch": "p", "moments": [{"t": "0-2 s", "what": "field"}] * 3},
        {"id": "B", "title": "b", "pitch": "p", "moments": [{"t": "0-2 s", "what": "cards"}] * 3}]}))
    t.clean_error("storyboard concepts: feature list without carrier/arc/hook/payoff/world refused", t.run("storyboard.py", "concepts", sb / "thin.json"))
    r = t.run("storyboard.py", "concepts", sb / "concepts.json", "--html")
    t.check("storyboard concepts: md + html for two directions", r.returncode == 0 and (sb / "concepts.md").exists()
            and (sb / "concepts.html").exists() and "## B" in (sb / "concepts.md").read_text(), r.stderr[-200:])
    (sb / "one.json").write_text(json.dumps({"variants": [{"id": "A", "title": "a", "pitch": "p", "moments": [{}]}]}))
    t.clean_error("storyboard concepts: one direction refused", t.run("storyboard.py", "concepts", sb / "one.json"))
    r = t.run("storyboard.py", "from-vo", m / "words.json", sb / "storyboard.json")
    d = json.loads((sb / "storyboard.json").read_text()) if r.returncode == 0 else {"scenes": []}
    sc = d["scenes"]
    t.check("storyboard from-vo: split at sentence ends + long pauses, gapless, VO filled",
            [x["vo"] for x in sc] == ["One two.", "Three four", "five."] and sc[0]["start"] == 0
            and all(sc[k]["start"] == sc[k - 1]["end"] for k in range(1, len(sc))), f"{r.stderr[-150:]} {[x.get('vo') for x in sc]}")
    r = t.run("storyboard.py", "check", sb / "storyboard.json")
    t.check("storyboard check: empty skeleton fails (picture/motion missing)", r.returncode == 1 and "'picture' is empty" in r.stdout, r.stdout[-200:])
    for x in sc:
        x.update(picture="white card centre, 70 % width, black text", motion={"in": "transition:does-not-exist", "dur_f": 9},
                 onscreen_text="", sound=[])
    (sb / "storyboard.json").write_text(json.dumps(d))
    r = t.run("storyboard.py", "check", sb / "storyboard.json", "--words", m / "words.json")
    t.check("storyboard check: unknown transition ID fails", r.returncode == 1 and "does-not-exist" in r.stdout, r.stdout[-200:])
    for x in sc:
        x["motion"] = {"in": "cut", "camera": "push-in 1.00-1.04"}
    (sb / "storyboard.json").write_text(json.dumps(d))
    r = t.run("storyboard.py", "check", sb / "storyboard.json", "--words", m / "words.json")
    t.check("storyboard check: complete board passes, VO inside its scenes", r.returncode == 0 and "0 FAIL" in r.stdout, r.stdout[-200:])
    r = t.run("storyboard.py", "render", sb / "storyboard.json", "--as", "both")
    t.check("storyboard render: text + html", r.returncode == 0 and (sb / "storyboard.md").exists()
            and "<section class=\"scene\">" in (sb / "storyboard.html").read_text(), r.stderr[-200:])
    r = t.run("storyboard.py", "animatic", sb / "storyboard.json", sb / "animatic.mp4", "--audio", m / "vo.wav", "--width", "270")
    t.check("storyboard animatic: length = board, with audio", r.returncode == 0 and abs(probe_dur(sb / "animatic.mp4") - sc[-1]["end"]) < 0.1,
            f"{r.stderr[-200:]}")
    r = t.run("premium.py", sb / "animatic.mp4", "--out", sb)
    pm = sb / "premium.md"
    t.check("premium: sheet + checklist with open boxes, numbers only INFO/WARN", r.returncode == 0 and pm.exists()
            and (sb / "premium_sheet.jpg").exists() and "- [ ]" in pm.read_text() and "- FAIL" not in pm.read_text(),
            r.stderr[-200:])
    t.clean_error("premium: never overwrites a filled checklist", t.run("premium.py", sb / "animatic.mp4", "--out", sb))
    t.clean_error("storyboard animatic: never overwrites", t.run("storyboard.py", "animatic", sb / "storyboard.json", sb / "animatic.mp4"))

    # ---- design board: A/B page on one clock + Figma spec/merge (no network)
    bd = work / "bd"; bd.mkdir()
    sa = json.loads((SKILL / "templates" / "style.example.json").read_text()); sa.pop("beats", None); sa["key_scene"] = {"headline": "Hook line", "sub": "Next"}
    sb2 = dict(sa, title="B", palette=[{"name": "Paper", "hex": "#f5f5f7", "role": "background"}, {"name": "Ink", "hex": "#16171a", "role": "text"}, {"name": "Blue", "hex": "#2b6cff", "role": "accent"}])
    (bd / "A.json").write_text(json.dumps(sa)); (bd / "B.json").write_text(json.dumps(sb2))
    r = t.run("board.py", bd / "A.json", bd / "ab.html", "--compare", bd / "B.json")
    pg = (bd / "ab.html").read_text() if (bd / "ab.html").exists() else ""
    t.check("board --compare: one page, both key scenes, shared clock", r.returncode == 0 and "id='keyA'" in pg and "id='keyB'" in pg and "clk-scrub" in pg, r.stderr[-200:])
    t.clean_error("board --compare: never overwrites", t.run("board.py", bd / "A.json", bd / "ab.html", "--compare", bd / "B.json"))
    r = t.run("figma_board.py", "spec", bd / "A.json", "--compare", bd / "B.json", "--out", bd / "fs.json")
    fs = json.loads((bd / "fs.json").read_text()) if (bd / "fs.json").exists() else {}
    t.check("figma spec: two looks with variables, text styles, frames", r.returncode == 0 and len(fs.get("looks", [])) == 2
            and fs["looks"][0]["variables"]["colors"] and len(fs["looks"][1]["frames"]) == 2, r.stderr[-200:])
    (bd / "tok.json").write_text(json.dumps({"palette": [{"name": "Signal", "hex": "#00aa55"}], "key_scene": {"headline": "New hook"}}))
    r = t.run("figma_board.py", "merge", bd / "A.json", bd / "tok.json", "--out", bd / "A2.json")
    a2 = json.loads((bd / "A2.json").read_text()) if (bd / "A2.json").exists() else {}
    t.check("figma merge: new file with the edits, original untouched", r.returncode == 0 and "#00aa55" in json.dumps(a2)
            and a2.get("key_scene", {}).get("headline") == "New hook" and "#ff4d2e" in (bd / "A.json").read_text(), r.stdout[-200:] + r.stderr[-200:])
    fr = "A · key scene · hook"
    (bd / "tok2.json").write_text(json.dumps({"layout": [{"frame": fr, "name": "headline", "type": "TEXT", "x": 86, "y": 820, "w": 900, "h": 200, "text": "Hi", "font_size": 96},
                                                         {"frame": fr, "name": "logo", "type": "RECTANGLE", "x": 400, "y": 300, "w": 200, "h": 200}]}))
    t.run("figma_board.py", "merge", bd / "A2.json", bd / "tok2.json", "--out", bd / "A3.json")
    (bd / "tok3.json").write_text(json.dumps({"layout": [{"frame": fr, "name": "headline", "type": "TEXT", "x": 86, "y": 1020, "w": 900, "h": 200, "text": "Hi", "font_size": 120},
                                                         {"frame": fr, "name": "cta", "type": "TEXT", "x": 100, "y": 1500, "w": 500, "h": 90, "text": "Go"}]}))
    r = t.run("figma_board.py", "merge", bd / "A3.json", bd / "tok3.json", "--out", bd / "A4.json")
    a4 = json.loads((bd / "A4.json").read_text()) if (bd / "A4.json").exists() else {}
    t.check("figma merge: layout moved / added / deleted layers read back", r.returncode == 0 and "y 820->1020" in r.stdout
            and "+ " + fr + " / cta" in r.stdout and "- " + fr + " / logo" in r.stdout and [e["name"] for e in a4.get("layout", [])] == ["headline", "cta"], r.stdout[-300:])
    r = t.run("board.py", bd / "A4.json", bd / "lay.html")
    t.check("board draws the Figma layout", r.returncode == 0 and '"layA": [{' in (bd / "lay.html").read_text().replace("'", '"'), r.stderr[-200:])

    # ---- lessons: per-user memory across projects (recall filtered by kind/channel, dedupe, check before preview, harvest)
    lp = work / "lp"; t.run("project.py", "init", lp, "--kind", "faceless")
    (lp / "edit" / "brief.md").write_text("Type: faceless · Channel: @demo · Deliver: final\n")
    r = t.run("lessons.py", "add", "Never centre captions", "--type", "avoid", "--check", "caption y != 50 %", "--project", lp)
    r2 = t.run("lessons.py", "add", "never centre the captions!", "--type", "avoid")
    t.check("lessons add: stored outside the skill, same rule again = confirmed, not duplicated",
            r.returncode == 0 and "confirmed" in r2.stdout and "seen 2" in r2.stdout and (home / "lessons.json").exists()
            and len(json.loads((home / "lessons.json").read_text())["lessons"]) == 1, r.stderr[-150:] + r2.stdout[-150:])
    t.run("lessons.py", "add", "Light Reddit card", "--type", "preference", "--channel", "@other")
    t.run("lessons.py", "add", "Check rotation before cropping", "--type", "mistake", "--kind", "faceless")
    r = t.run("lessons.py", "recall", "--project", lp, "--write")
    txt = (lp / "edit" / "lessons.md").read_text() if (lp / "edit" / "lessons.md").exists() else ""
    t.check("lessons recall: filtered to the project's kind + channel, written + logged",
            r.returncode == 0 and "Never centre captions" in txt and "rotation" in txt and "Reddit" not in txt
            and "lessons-recalled" in (lp / "edit" / ".director" / "log.jsonl").read_text(), r.stderr[-150:] + txt[-150:])
    t.run("project.py", "new-preview", "--project", lp)
    r = t.run("lessons.py", "checklist", "--project", lp, "--write")
    t.check("lessons checklist: written into the newest preview", r.returncode == 0 and (lp / "preview" / "v01" / "lessons_check.md").exists()
            and "caption y != 50 %" in (lp / "preview" / "v01" / "lessons_check.md").read_text(), r.stderr[-150:])
    t.run("project.py", "log", "user wants bigger arrows", "--action", "correction", "--project", lp)
    r = t.run("lessons.py", "harvest", "--project", lp)
    t.check("lessons harvest: lists the project's corrections", r.returncode == 0 and "bigger arrows" in r.stdout, r.stdout[-200:])
    t.clean_error("lessons: unknown id -> clean error", t.run("lessons.py", "retire", "L9999", "--reason", "x"))

    # ---- config / dotenv safety
    sys.path.insert(0, str(HERE)); os.environ["DIRECTOR_HOME"] = str(home)
    import config
    parsed = config.parse_env(home / ".env")
    t.check("config: .env parsed as data (no command substitution)", parsed.get("EVIL", "").startswith("$(touch") and not canary.exists())
    r = t.run("config.py", "show", "--json")
    t.check("config show: valid JSON, no secret value", r.returncode == 0 and DUMMY_KEY not in r.stdout and json.loads(r.stdout)["secrets"]["ELEVENLABS_API_KEY"] == ".env")
    t.check("config: versioned() picks _v02", config.versioned(clip).name == "clip 720x1280_v02.mp4")

    # ---- doctor / profile
    r = t.run("doctor.py", "--json", "--no-smoke", timeout=120)
    try:
        d = json.loads(r.stdout); okd = r.returncode == 0 and len(d["verdicts"]) == 7 and DUMMY_KEY not in r.stdout
    except json.JSONDecodeError:
        okd, d = False, {}
    t.check("doctor --json: 7 verdicts, exit 0, key never printed", okd, r.stderr[-200:])
    t.clean_error("doctor: missing project folder -> clean error", t.run("doctor.py", "--project", work / "nope"))
    r = t.run("profile.py", "check")
    t.check("profile check: legacy keys + doctor verdicts", r.returncode == 0 and '"doctor"' in r.stdout and '"ffmpeg": true' in r.stdout, r.stderr[-200:])

    # ---- project memory
    pj = work / "proj one"
    r = t.run("project.py", "init", pj, "--kind", "storytelling")
    t.check("project init: layout", r.returncode == 0 and all((pj / d).is_dir() for d in ("edit/.director", "cache", "preview", "final", "logs")) and (pj / ".gitignore").exists(), r.stderr)
    t.clean_error("project init twice -> refused", t.run("project.py", "init", pj))
    (pj / "edit" / "brief.md").write_text("# brief\n")
    r = t.run("project.py", "approve", "brief", "--project", pj, "--note", "ok", "--by", "tester")
    t.check("project approve brief", r.returncode == 0, r.stderr)
    t.clean_error("project approve without --note -> error", t.run("project.py", "approve", "script", "--project", pj))
    t.clean_error("project approve concept on brief.md refused", t.run("project.py", "approve", "concept", "--project", pj, "--file",
                                                                       Path(pj) / "edit" / "brief.md", "--note", "x"))
    t.clean_error("project skip concept without --user-asked refused", t.run("project.py", "skip", "concept", "--project", pj, "--note", "x"))
    r = t.run("project.py", "feedback", "add", "captions too small", "--project", pj)
    t.check("project feedback add: recorded verbatim, open", r.returncode == 0 and "F01" in r.stdout, r.stderr[-200:])
    t.clean_error("project new-preview refused while a correction is open", t.run("project.py", "new-preview", "--project", pj))
    t.clean_error("project feedback done needs --lesson or --one-off", t.run("project.py", "feedback", "done", "F01", "--project", pj))
    t.clean_error("project feedback done: unknown lesson refused", t.run("project.py", "feedback", "done", "F01", "--lesson", "L9999", "--project", pj))
    r = t.run("project.py", "feedback", "done", "F01", "--one-off", "only this video", "--project", pj)
    t.check("project feedback done --one-off closes it", r.returncode == 0 and "closed" in r.stdout, r.stderr[-200:])
    t.clean_error("project approve preview without premium.md refused", t.run("project.py", "approve", "preview", "--project", pj, "--note", "x"))
    lib = config.library_dir()[0]
    style = ["accent=#E8361E", "caption.font=Montserrat Black"] + (["curve.entry=curve:LAND"] if lib else [])
    r = t.run("project.py", "lock-style", *style, "--project", pj, "--approve")
    t.check("project lock-style --approve", r.returncode == 0, r.stderr)
    t.clean_error("project: changing a locked value without --unlock -> refused", t.run("project.py", "lock-style", "accent=#000000", "--project", pj))
    if lib:
        t.clean_error("project: unknown library ref -> refused", t.run("project.py", "lock-style", "curve.x=curve:NOPE_CURVE", "--project", pj))
    r = t.run("project.py", "lock-style", "accent=#000000", "--project", pj, "--unlock", "--reason", "user asked")
    t.check("project: --unlock --reason changes + logs", r.returncode == 0 and "unlock-style" in (pj / "edit/.director/log.jsonl").read_text(), r.stderr)
    (pj / "edit" / "brief.md").write_text("# brief edited after approval\n")
    r = t.run("project.py", "status", "--project", pj, "--json")
    st = json.loads(r.stdout) if r.returncode == 0 else {}
    t.check("project status: edited brief flagged STALE (hash check)", any(g["gate"] == "brief" and g["status"] == "STALE" for g in st.get("gates", [])), r.stderr)
    r1 = t.run("project.py", "new-preview", "--project", pj); r2 = t.run("project.py", "new-preview", "--project", pj)
    t.check("project new-preview: v01 then v02", r1.stdout.strip().endswith("v01") and r2.stdout.strip().endswith("v02"), r1.stdout + r2.stdout)
    r = t.run("project.py", "resume", "--project", pj)
    t.check("project resume: reading order + warnings", r.returncode == 0 and "Read in this order" in r.stdout and "WARNING" in r.stdout, r.stderr)
    t.clean_error("project cleanup before final approval -> refused", t.run("project.py", "cleanup", "--project", pj))

    # ---- beats
    cues = work / "cues.json"
    cues.write_text(json.dumps([{"id": "hook", "phrase": "one two", "events": [{"type": "sfx", "file": "material/blip.wav", "onset_s": 0.0, "offset_s": 0.0}]},
                                {"id": "middle", "phrase": "three", "transition_id": "ui-page-swap-spring-fade"},
                                {"id": "end", "word": 4, "events": [{"type": "mark", "data": {"kind": "circle"}}]}]))
    bd = pj / "edit"
    r = t.run("beats.py", "build", "--words", words, "--cues", cues, "--out-dir", bd, "--fps", 30, "--audio", vo)
    bj = json.loads((bd / "beats.json").read_text()) if (bd / "beats.json").exists() else {}
    t.check("beats build: 3 beats, frames at 30 fps", r.returncode == 0 and [b["start_f"] for b in bj.get("beats", [])] == [3, 57, 105], r.stderr + str([b.get("start_f") for b in bj.get("beats", [])]))
    t.clean_error("beats build again -> refuses to overwrite", t.run("beats.py", "build", "--words", words, "--cues", cues, "--out-dir", bd, "--audio", vo))
    t.check("beats validate", t.run("beats.py", "validate", bd / "beats.json").returncode == 0)
    bad = work / "bad_cues.json"; bad.write_text(json.dumps([{"id": "a", "at_s": 3.0}, {"id": "b", "at_s": 1.0}]))
    t.clean_error("beats: non-monotonic cues -> error, nothing written", t.run("beats.py", "build", "--words", words, "--cues", bad, "--out-dir", work, "--audio", vo))
    t.check("beats: nothing written on error", not (work / "beats.json").exists())
    (work / "c2.txt").write_text("x: no such words\n")
    t.clean_error("beats: phrase not found -> error", t.run("beats.py", "build", "--words", words, "--cues", work / "c2.txt", "--out-dir", work))
    (work / "exp").mkdir()
    r = t.run("beats.py", "export", bd / "beats.json", "--out-dir", work / "exp", "--fps", 60)
    t.check("beats export ts/js at 60 fps", r.returncode == 0 and "export const FPS = 60;" in (work / "exp/beats.ts").read_text(), r.stderr)
    if shutil.which("node"):
        r = subprocess.run(["node", "-e", f"const B=require({json.dumps(str(work / 'exp/beats.js'))}); if (B.beat('middle').start_f !== 114) process.exit(3)"],
                           capture_output=True, text=True)
        t.check("beats.js loads in node, frame numbers right", r.returncode == 0, r.stderr[-200:])

    # ---- sheet / grid / checkmarks
    out = work / "sheet.png"
    r = t.run("sheet.py", clip, 0, 3, 1, out, 90)
    from PIL import Image
    t.check("sheet: real aspect (90x160 tiles)", r.returncode == 0 and out.exists() and Image.open(out).size == (360, 160), r.stderr + (str(Image.open(out).size) if out.exists() else ""))
    t.clean_error("sheet: refuses to overwrite", t.run("sheet.py", clip, 0, 3, 1, out, 90))
    t.clean_error("sheet: missing video -> clean error", t.run("sheet.py", work / "nope.mp4", 0, 1, 1, work / "x.png"))
    r = t.run("grid.py", wide, work / "grid.png", "0.5,1.5", "--scale", 0.5)
    t.check("grid: 640x360 source -> 2 tiles of 320x180", r.returncode == 0 and Image.open(work / "grid.png").size == (640, 180), r.stderr)
    t.clean_error("grid: time after end -> clean error", t.run("grid.py", wide, work / "grid2.png", "9"))
    r = t.run("checkmarks.py", clip, work / "marks.png", "0.5:1", "2:1")
    t.check("checkmarks: 2 windows x 4 frames", r.returncode == 0 and Image.open(work / "marks.png").size == (1080, 960), r.stderr)
    t.clean_error("checkmarks: bad window -> clean error", t.run("checkmarks.py", clip, work / "m2.png", "abc"))

    # ---- captions (from beats.json = same timing source)
    cap = work / "caps"
    r = t.run("captions.py", bd / "beats.json", cap, 4.0, "--fps", 10, "--w", 360, "--h", 640, "--y", 400, "--size", 40)
    nf = len(list((cap / "frames").glob("*.png"))) if (cap / "frames").exists() else 0
    t.check("captions: 40 frames, 5 cues from beats.json", r.returncode == 0 and nf == 40 and len(json.loads((cap / "cues.json").read_text())) == 5, r.stderr + f" frames={nf}")
    t.clean_error("captions: existing frames -> refused", t.run("captions.py", words, cap, 4.0, "--fps", 10, "--w", 360, "--h", 640, "--y", 400))
    r = t.run("captions.py", words, work / "caps2", 4.0, "--font", "/no/such/font.ttf", "--fps", 10, "--w", 360, "--h", 640, "--y", 400)
    t.check("captions: missing font -> error lists searched folders", r.returncode != 0 and "Searched:" in r.stderr and "Traceback" not in r.stderr, r.stderr[-200:])

    # ---- tighten
    td = work / "tight"
    r = t.run("tighten.py", vo, words, td)
    tw = json.loads((td / "vo_words.json").read_text())["words"] if (td / "vo_words.json").exists() else []
    # gaps 1.0 s and 0.8 s become 0.32 s; 0.2 s gaps kept -> words at 0.10, 0.60, 1.22, 1.72, 2.34
    exp = [0.10, 0.60, 1.22, 1.72, 2.34]
    t.check("tighten: known gaps shortened to 0.32 s", r.returncode == 0 and len(tw) == 5 and all(abs(x["start"] - e) < 0.011 for x, e in zip(tw, exp)),
            r.stderr + str([x["start"] for x in tw]))
    t.check("tighten: output length", (td / "vo_tight.wav").exists() and abs(probe_dur(td / "vo_tight.wav") - 2.99) < 0.05, probe_dur(td / "vo_tight.wav") if (td / "vo_tight.wav").exists() else "missing")
    t.clean_error("tighten: refuses to overwrite", t.run("tighten.py", vo, words, td))

    # ---- build_story (plan with beats + marks), versioning
    plan = pj / "edit" / "plan.json"
    plan.write_text(json.dumps({"fps": 30, "size": [360, 640], "out": "../final/Test_rawcut.mp4", "vo": str(vo), "beats": "beats.json",
                                "segments": [{"out": [0.0, 2.0], "src": str(clip), "start": 0.0},
                                             {"out": [2.0, 4.0], "src": str(clip), "start": 1.0, "speed": 1.0}],
                                "marks": [{"type": "circle", "beat": "middle", "dur": 0.5, "target": [180, 320], "radius": 60, "track": False},
                                          {"type": "arrow", "t": 3.0, "dur": 0.4, "keys": [[0, 100, 200], [0.3, 150, 260]], "angle": 60, "length": 90}],
                                "sfx": [{"t": 2.5, "file": str(blip), "gain": 0.4}]}))
    r = t.run("build_story.py", plan, "--check")
    t.check("build_story --check (beats resolved, files exist)", r.returncode == 0 and "2 marks" in r.stdout and "2 sfx" in r.stdout, r.stdout + r.stderr)
    r = t.run("build_story.py", plan, timeout=600)
    o1 = pj / "final" / "Test_rawcut.mp4"
    t.check("build_story render: 4.0 s output", r.returncode == 0 and o1.exists() and abs(probe_dur(o1) - 4.0) < 0.1, r.stderr[-300:])
    r = t.run("build_story.py", plan, timeout=600)
    t.check("build_story: second run -> _v02, first untouched", r.returncode == 0 and (pj / "final" / "Test_rawcut_v02.mp4").exists(), r.stderr[-300:])
    badplan = work / "badplan.json"; badplan.write_text(json.dumps({"vo": "missing.wav", "segments": [{"out": [0, 1], "src": "nope.mp4"}]}))
    r = t.run("build_story.py", badplan)
    t.clean_error("build_story: bad plan -> one-line error", r)
    t.check("build_story: no temp folder left in the plan folder", not any(p.name.startswith(("_tmp", "director_build")) for p in work.iterdir()))

    # ---- paid scripts: dry run only, key never shown
    (work / "script.txt").write_text("Hello world, this is a test.")
    r = t.run("tts.py", work / "script.txt", work / "vo_out.mp3")
    try:
        plan_j = json.loads(r.stdout)
    except json.JSONDecodeError:
        plan_j = {}
    t.check("tts: dry run by default (estimate, no file, no key)", r.returncode == 0 and plan_j.get("characters") == 28 and plan_j.get("credits_estimate") == 28
            and not (work / "vo_out.mp3").exists() and DUMMY_KEY not in r.stdout + r.stderr, r.stdout + r.stderr)
    t.clean_error("tts: refuses to overwrite", t.run("tts.py", work / "script.txt", blip))
    r = t.run("transcribe.py", vo, work / "tr.json")
    t.check("transcribe: dry run by default (minutes, no upload)", r.returncode == 0 and '"audio_minutes"' in r.stdout and not (work / "tr.json").exists()
            and DUMMY_KEY not in r.stdout + r.stderr, r.stdout + r.stderr)
    t.clean_error("transcribe: missing input -> clean error", t.run("transcribe.py", work / "nope.wav", work / "tr.json"))

    # ---- curves
    r = t.run("curves.py", "--sample", "linear")
    t.check("curves: linear sample", r.stdout.split()[5:6] == ["0.5000"], r.stdout)

    # ---- ref_analyze ground truth (slow)
    if a.full:
        r = t.run("selftest_ref.py", work / "ref", timeout=900)
        t.check("selftest_ref (ref_analyze ground truth)", r.returncode == 0 and "ALL PASS" in r.stdout, (r.stdout + r.stderr)[-400:])
        r = t.run("selftest_compare.py", timeout=900)
        t.check("selftest_compare (ref_compare ground truth)", r.returncode == 0 and "PASS" in r.stdout.splitlines()[-1] if r.stdout else False, (r.stdout + r.stderr)[-400:])
    else:
        t.clean_error("ref_analyze: missing video -> clean error", t.run("ref_analyze.py", work / "nope.mp4", work / "ra"))

    # ---- summary
    n_ok = sum(x["ok"] for x in t.results); n = len(t.results)
    print(f"\n{n_ok}/{n} passed in {time.time() - t0:.0f} s" + ("" if n_ok == n else " — FAILURES above"))
    if a.json:
        print(json.dumps({"passed": n_ok, "total": n, "results": t.results, "work": str(work), "full": a.full}))
    if not a.keep and not a.work:
        shutil.rmtree(work, ignore_errors=True)
    sys.exit(0 if n_ok == n else 1)


if __name__ == "__main__":
    main()
