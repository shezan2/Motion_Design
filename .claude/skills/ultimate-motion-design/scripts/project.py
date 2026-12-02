#!/usr/bin/env python3
"""Project memory: state, approvals, locked style and an append-only log per project.

  python3 project.py init <project_dir> [--name NAME] [--kind storytelling]
  python3 project.py status   [--project DIR] [--json]
  python3 project.py resume   [--project DIR]                       re-entry text for a new chat / another agent
  python3 project.py approve  <gate> [--file PATH] --note "..." [--by NAME]
  python3 project.py skip     <gate> --note "why this gate does not apply"
  python3 project.py log      "<message>" [--action A] [--reason R] [--files F ...] [--result R]
  python3 project.py lock-style key=value [key=value ...] | --json '{"k": "v"}' | --file style.json  [--approve] [--unlock --reason R]
  python3 project.py next     "<next step>"
  python3 project.py todo     add "<item>" | done <n> | list
  python3 project.py new-preview [--label LABEL]                     creates preview/vNN (never reuses a number)
  python3 project.py cleanup  [--yes]                                moves cache/ + superseded previews to the OS trash,
                                                                     only after the final gate is approved and unchanged
Gates (in order): brief, concept, script, design, storyboard, animatic, rough, preview, final.
Files: <project>/edit/.director/{state.json, style.lock.json, log.jsonl}. Layout: reference/naming.md.
--project defaults to the nearest folder above the current directory that contains edit/.director.
"""
import argparse, datetime, getpass, hashlib, json, os, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

GATES = ["brief", "concept", "script", "design", "storyboard", "animatic", "rough", "preview", "final"]
GATE_HELP = {"brief": "edit/brief.md", "concept": "edit/concepts.json (two worked-out directions + \"chosen\")",
             "script": "edit/script.md (or script.txt)", "design": "edit/.director/style.lock.json",
             "storyboard": "edit/storyboard.json (detailed board, passes storyboard.py check)",
             "animatic": "edit/animatic.mp4 or newest preview/vNN/animatic*.mp4",
             "rough": "newest *_rawcut*.mp4 in final/ or preview/", "preview": "newest preview/vNN/", "final": "newest *_final*.mp4 in final/"}
LAYOUT = ["edit", "edit/.director", "edit/ref", "cache", "preview", "final", "logs"]
GITIGNORE = "# director project\n.env\n*.env\ncache/\nlogs/*.log\n.DS_Store\n__pycache__/\n"
REF_KINDS = ("transition", "curve", "negative", "format")


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def sha256_path(p):
    p = Path(p)
    h = hashlib.sha256()
    if p.is_dir():
        for f in sorted(x for x in p.rglob("*") if x.is_file() and not x.name.startswith(".")):
            h.update(str(f.relative_to(p)).encode()); h.update(sha256_path(f).encode())
        return h.hexdigest()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------------------- project location
class Project:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.meta = self.root / "edit" / ".director"
        self.state_f, self.style_f, self.log_f = self.meta / "state.json", self.meta / "style.lock.json", self.meta / "log.jsonl"

    @classmethod
    def find(cls, given=None):
        if given:
            p = Path(given).expanduser().resolve()
            if not p.is_dir():
                raise DirectorError(f"project folder not found: {given}")
            for c in [p] + list(p.parents):
                if (c / "edit" / ".director" / "state.json").is_file():
                    return cls(c)
            raise DirectorError(f"no director project at {given} (run: project.py init \"{given}\")")
        for c in [Path.cwd()] + list(Path.cwd().parents):
            if (c / "edit" / ".director" / "state.json").is_file():
                return cls(c)
        raise DirectorError("no director project here: pass --project DIR or run project.py init DIR")

    # -- io
    def state(self):
        s = config.load_json(self.state_f, "project state")
        for g in GATES:                                   # projects from before a gate existed get it as pending
            s.setdefault("gates", {}).setdefault(g, {"status": "pending", "history": []})
        return s

    def save_state(self, s):
        s["updated"] = now(); config.atomic_write(self.state_f, json.dumps(s, ensure_ascii=False, indent=1) + "\n")

    def style(self):
        if not self.style_f.exists():
            return {"schema": "director.style-lock/1", "values": {}}
        return config.load_json(self.style_f, "style lock")

    def save_style(self, s):
        config.atomic_write(self.style_f, json.dumps(s, ensure_ascii=False, indent=1) + "\n")

    def log(self, action, msg="", **kw):
        entry = {"ts": now(), "action": action, "msg": msg}
        entry.update({k: v for k, v in kw.items() if v not in (None, [], "")})
        with open(self.log_f, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def entries(self):
        if not self.log_f.exists():
            return []
        out = []
        for i, line in enumerate(self.log_f.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    out.append({"ts": "?", "action": "corrupt-line", "msg": f"log line {i} is not JSON"})
        return out

    def rel(self, p):
        try:
            return str(Path(p).resolve().relative_to(self.root))
        except ValueError:
            return str(p)

    # -- defaults for gates
    def previews(self):
        d = self.root / "preview"
        return sorted([p for p in d.iterdir() if p.is_dir() and re.fullmatch(r"v\d{2,}(-[\w.-]+)?", p.name)],
                      key=lambda p: int(re.match(r"v(\d+)", p.name).group(1))) if d.is_dir() else []

    def default_file(self, gate):
        r = self.root
        if gate == "brief":
            c = [r / "edit" / "brief.md"]
        elif gate == "concept":
            c = [r / "edit" / "concepts.json"]
        elif gate == "script":
            c = [r / "edit" / "script.md", r / "edit" / "script.txt"]
        elif gate == "storyboard":
            c = [r / "edit" / "storyboard.json"]
        elif gate == "animatic":
            c = [r / "edit" / "animatic.mp4"] + sorted((r / "preview").glob("v*/animatic*.mp4"), key=lambda p: p.stat().st_mtime)[::-1]
        elif gate == "design":
            c = [self.style_f]
        elif gate == "rough":
            c = sorted(list((r / "final").glob("*_rawcut*.mp4")) + list((r / "preview").glob("v*/*rawcut*.mp4")), key=lambda p: p.stat().st_mtime)[::-1]
        elif gate == "preview":
            c = self.previews()[::-1]
        else:
            c = sorted((r / "final").glob("*_final*.mp4"), key=lambda p: p.stat().st_mtime)[::-1]
        return next((x for x in c if x.exists()), None)


def library_refs_invalid(value):
    """Return list of 'kind:id' references in value that do not exist in the library (None if no library)."""
    lib, _ = config.library_dir()
    refs = re.findall(r"\b(" + "|".join(REF_KINDS) + r"):([A-Za-z0-9_.\-]+)", json.dumps(value))
    if not refs:
        return []
    if not lib:
        return None
    curves = set()
    for f in (lib / "runtime" / "curves.py", lib / "runtime" / "curves.ts"):
        if f.exists():
            curves |= set(re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\b", f.read_text(errors="ignore")))
    bad = []
    for kind, rid in refs:
        ok = {"transition": (lib / "transitions" / f"{rid}.json").exists(), "negative": (lib / "negatives" / rid / "case.json").exists(),
              "format": any(lib.glob(f"formats/**/{rid}")), "curve": rid in curves}[kind]
        if not ok:
            bad.append(f"{kind}:{rid}")
    return bad


# --------------------------------------------------------------------------- commands
def cmd_init(a):
    root = Path(a.dir).expanduser()
    if root.exists() and not root.is_dir():
        raise DirectorError(f"not a folder: {root}")
    if (root / "edit" / ".director" / "state.json").exists() and not a.force:
        raise DirectorError(f"already a director project: {root} (status: project.py status --project \"{root}\")")
    if not root.parent.exists():
        raise DirectorError(f"parent folder does not exist: {root.parent}")
    created = []
    for d in LAYOUT:
        p = root / d
        if not p.exists():
            p.mkdir(parents=True); created.append(d + "/")
    gi = root / ".gitignore"
    if not gi.exists():
        gi.write_text(GITIGNORE); created.append(".gitignore")
    pr = Project(root)
    if not pr.state_f.exists():
        pr.save_state({"schema": "director.project/1", "name": a.name or root.resolve().name, "kind": a.kind, "created": now(),
                       "gates": {g: {"status": "pending", "history": []} for g in GATES}, "todo": [], "next": None})
        created.append("edit/.director/state.json")
    if not pr.style_f.exists():
        pr.save_style({"schema": "director.style-lock/1", "values": {}}); created.append("edit/.director/style.lock.json")
    pr.log("init", f"project initialised ({a.kind or 'kind not set'})", files=created)
    print(f"project ready: {root.resolve()}")
    for c in created:
        print("  created", c)
    # what this user taught earlier projects, written before the first question is asked
    import subprocess
    r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "lessons.py"), "recall", "--project", str(root.resolve()),
                        "--write"] + (["--kind", a.kind] if a.kind else []), capture_output=True, text=True)
    if r.returncode == 0 and (root / "edit" / "lessons.md").exists():
        print("  wrote edit/lessons.md — read it now and apply it; do not ask what it already answers")


def gate_check(pr, g, info):
    """Verify an approved gate against its recorded hash."""
    if info.get("status") != "approved":
        return info.get("status"), ""
    f = pr.root / info["file"] if info.get("file") else None
    if not f or not f.exists():
        return "STALE", f"approved file missing: {info.get('file')}"
    if sha256_path(f) != info.get("sha256"):
        return "STALE", f"{info['file']} changed after approval ({info.get('at')}) — re-approve or revert"
    return "approved", ""


def collect_status(pr):
    s = pr.state(); st = pr.style(); ent = pr.entries()
    gates = []
    for g in GATES:
        info = s["gates"].get(g, {"status": "pending"})
        state, warn = gate_check(pr, g, info)
        gates.append({"gate": g, "status": state, "by": info.get("by"), "at": info.get("at"), "file": info.get("file"),
                      "note": info.get("note"), "warning": warn})
    pending = [x for x in gates if x["status"] in ("pending", "STALE")]
    vals = st.get("values", {})
    bad_refs = {}
    for k, v in vals.items():
        b = library_refs_invalid(v.get("value"))
        if b:
            bad_refs[k] = b
    costs = [e for e in ent if e.get("action") == "cost"]
    total = {}
    for e in costs:
        total[e.get("service", "?")] = round(total.get(e.get("service", "?"), 0) + float(e.get("credits_est") or 0), 2)
    nxt = s.get("next")
    if not nxt and pending:
        g = pending[0]
        df = pr.default_file(g["gate"])
        nxt = (f"re-approve {g['gate']}: {g['warning']}" if g["status"] == "STALE" else
               f"get '{g['gate']}' approved ({pr.rel(df) if df else 'expected: ' + GATE_HELP[g['gate']]})")
    prev = pr.previews()
    return {"project": str(pr.root), "name": s.get("name"), "kind": s.get("kind"),
            "phase": pending[0]["gate"] if pending else "delivered", "gates": gates,
            "warnings": [x["warning"] for x in gates if x["warning"]] + [f"style '{k}' references unknown {', '.join(b)}" for k, b in bad_refs.items()],
            "style": {"approved": sum(1 for v in vals.values() if v.get("status") == "approved"),
                      "draft": sum(1 for v in vals.values() if v.get("status") != "approved"), "values": vals},
            "todo": [t for t in s.get("todo", []) if not t.get("done")], "next": nxt,
            "latest_preview": pr.rel(prev[-1]) if prev else None, "costs_est": total, "log_entries": len(ent), "last_log": ent[-5:]}


def cmd_status(a):
    pr = Project.find(a.project); r = collect_status(pr)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1)); return
    print(f"{r['name']}  ({r['kind'] or 'kind not set'})  phase: {r['phase']}")
    for g in r["gates"]:
        extra = f"{g['by']} {g['at']} {g['file'] or ''}".strip() if g["status"] in ("approved", "STALE") else (g.get("note") or "")
        print(f"  {g['gate']:10} {g['status']:9} {extra}")
    for w in r["warnings"]:
        print("  WARNING", w)
    print(f"style lock: {r['style']['approved']} approved, {r['style']['draft']} draft")
    if r["todo"]:
        print("open:"); [print(f"  [{t['n']}] {t['text']}") for t in r["todo"]]
    of = open_feedback(pr.state())
    if of:
        print(f"user corrections not yet learned ({len(of)}):"); [print(f"  {f['id']}: {f['said'][:80]}") for f in of]
    if r["costs_est"]:
        print("estimated credits so far:", ", ".join(f"{k} {v}" for k, v in r["costs_est"].items()))
    print("latest preview:", r["latest_preview"] or "none")
    print("next step:", r["next"] or "nothing pending")


def cmd_resume(a):
    pr = Project.find(a.project); r = collect_status(pr)
    print(f"# Resume: {r['name']}\n")
    print("Read in this order before doing anything:")
    order = ["edit/.director/state.json (this summary)", "edit/brief.md — the order; it counts as the user's instruction",
             "edit/.director/style.lock.json — locked values: use them exactly, never change an approved value without asking",
             "edit/.director/log.jsonl — last entries below; full history if a decision is unclear"]
    for f in ("edit/script.md", "edit/script.txt", "edit/beats.json", "edit/plan.json"):
        if (pr.root / f).exists():
            order.append(f + " — " + {"edit/beats.json": "the one timing source (picture, captions, SFX)", "edit/plan.json": "build plan"}.get(f, "approved script"))
    if r["latest_preview"]:
        order.append(f"{r['latest_preview']}/ — the last thing the user saw (look at it, do not trust the code)")
    for i, o in enumerate(order, 1):
        print(f"{i}. {o}")
    print(f"\nPhase: {r['phase']}  ·  next step: {r['next'] or 'nothing pending'}")
    print("Gates: " + ", ".join(f"{g['gate']}={g['status']}" for g in r["gates"]))
    for w in r["warnings"]:
        print("WARNING:", w)
    vals = r["style"]["values"]
    if vals:
        print("\nLocked style (approved = binding):")
        for k, v in sorted(vals.items()):
            print(f"  {k} = {json.dumps(v.get('value'), ensure_ascii=False)}  [{v.get('status')}]")
    if r["todo"]:
        print("\nOpen items:"); [print(f"  [{t['n']}] {t['text']}") for t in r["todo"]]
    print("\nLast log entries:")
    for e in pr.entries()[-8:]:
        print(f"  {e.get('ts')}  {e.get('action')}: {e.get('msg', '')}" + (f" (why: {e['reason']})" if e.get("reason") else ""))
    lm = pr.root / "edit" / "lessons.md"
    print("\nLessons (what this user taught earlier projects): " + ("read edit/lessons.md" if lm.exists()
          else "run lessons.py recall --project <dir> --write and read it before deciding anything"))
    print("\nRules: log every decision (project.py log), approve gates only on the user's explicit yes, new renders go to a new preview/vNN.")


def cmd_approve(a, skip=False):
    pr = Project.find(a.project); s = pr.state(); g = a.gate
    if g not in GATES:
        raise DirectorError(f"unknown gate '{g}': use one of {', '.join(GATES)}")
    if not a.note:
        raise DirectorError("--note is required (what exactly was approved / why skipped)")
    entry = {"at": now(), "note": a.note}
    if skip:
        if g in HARD_GATES and not getattr(a, "user_asked", False):
            raise DirectorError(f"'{g}' cannot be skipped on your own: it is what keeps a video from looking templated. "
                                f"Only when the user explicitly said so: skip {g} --user-asked --note \"<their words>\"")
        entry["status"] = "skipped"
    else:
        f = Path(a.file).expanduser() if a.file else pr.default_file(g)
        if not f or not f.exists():
            raise DirectorError(f"nothing to approve for '{g}': expected {GATE_HELP[g]} (or pass --file)")
        f = f.resolve()
        if pr.root not in f.parents:
            raise DirectorError(f"approved file must be inside the project: {f}")
        gate_content_check(pr, g, f)
        if g in ("preview", "final"):
            require_feedback_closed(pr, f"approve {g}")
            es = pr.entries()
            last_prev = max([i for i, e in enumerate(es) if e.get("action") == "new-preview"] + [-1])
            if last_prev >= 0 and not any(e.get("action") == "lessons-checked" for e in es[last_prev + 1:]):
                raise DirectorError(f"approve {g} refused: the newest preview was not checked against the user's lessons: "
                                    "lessons.py checklist --project <dir> --write, verify every line on the render")
        if g == "design":
            st = pr.style()
            if not st["values"]:
                raise DirectorError("style lock is empty: set values with lock-style before approving the design")
            for k, v in st["values"].items():
                if v.get("status") != "approved":
                    v["status"], v["approved"] = "approved", entry["at"]
            pr.save_style(st)
        entry.update({"status": "approved", "by": a.by or os.environ.get("DIRECTOR_USER") or getpass.getuser(),
                      "file": pr.rel(f), "sha256": sha256_path(f)})
    earlier = [x for x in GATES[:GATES.index(g)] if s["gates"][x]["status"] == "pending"]
    hist = s["gates"][g].get("history", []) + [entry]
    s["gates"][g] = dict(entry, history=hist)
    if s.get("next") and not skip:
        s["next"] = None
    pr.save_state(s)
    pr.log("skip" if skip else "approve", f"{g}: {a.note}", gate=g, files=[entry.get("file")] if entry.get("file") else None, sha256=entry.get("sha256"))
    print(f"{g} {'skipped' if skip else 'approved'}" + (f": {entry['file']} sha256 {entry['sha256'][:12]}" if not skip else ""))
    if earlier:
        print(f"note: earlier gates still pending: {', '.join(earlier)}")
    lessons_note(pr, g, skip)


HARD_GATES = ("concept", "storyboard", "preview")


def gate_content_check(pr, g, f):
    """A gate is approved on the thing itself, never on a stand-in file (a brief is not a concept)."""
    import storyboard as sb
    if g == "concept":
        j = f if f.suffix == ".json" else f.with_suffix(".json")
        if not j.exists() or j.name == "brief.json":
            raise DirectorError(f"concept is approved on edit/concepts.json (two worked-out directions), not on {f.name}")
        d = sb.load_concepts(j)                       # raises with the list of what is missing
        if not str(d.get("chosen") or "").strip():
            raise DirectorError(f"{j.name}: set \"chosen\" to the user's choice (\"A\", \"B\" or the mix in words) before approving")
    elif g == "storyboard":
        if f.suffix != ".json":
            raise DirectorError(f"storyboard is approved on edit/storyboard.json, not on {f.name}")
        errs, _ = sb.check_board(sb.load_board(f))
        if errs:
            raise DirectorError("storyboard.py check fails:\n  " + "\n  ".join(errs[:12]))
    elif g == "preview":
        d = f if f.is_dir() else f.parent
        pm = d / "premium.md"
        if not pm.exists():
            raise DirectorError(f"no premium check in {pr.rel(d)}: premium.py <render> --reference <ref> --out {pr.rel(d)}, "
                                "look at premium_sheet.jpg, fill every box")
        open_, bad = [], []
        for ln in pm.read_text().splitlines():
            t = ln.strip()
            if t.startswith("- [ ]"):
                open_.append(t[5:].strip()[:70])
            elif (t.startswith("- [!]") or t.startswith("- **FAIL**")) and "accepted by user" not in t:
                bad.append(t[:90])
        if open_ or bad:
            raise DirectorError(f"{pr.rel(pm)}: {len(open_)} open box(es), {len(bad)} FAIL without the user's acceptance\n  "
                                + "\n  ".join((["open: " + x for x in open_[:6]] + ["fail: " + x for x in bad[:6]])))


def lessons_note(pr, g, skip):
    """Cross-project memory: before preview/final the render is checked against the user's lessons; after final, harvest."""
    if skip or g not in ("preview", "final"):
        return
    es = pr.entries()
    last_prev = max([i for i, e in enumerate(es) if e.get("action") == "new-preview"] + [-1])
    if not any(e.get("action") == "lessons-checked" for e in es[last_prev + 1:]):
        print("note: no lesson check since the newest preview: lessons.py checklist --project <dir> --write")
    if g == "final":
        print("next: lessons.py harvest --project <dir> -> record what should hold for future projects, tell the user what you learned")


def parse_kv(items):
    out = {}
    for it in items:
        if "=" not in it:
            raise DirectorError(f"expected key=value, got '{it}'")
        k, v = it.split("=", 1)
        k = k.strip()
        if not re.fullmatch(r"[A-Za-z][\w.\-]*", k):
            raise DirectorError(f"bad key '{k}': letters, digits, . _ - only")
        try:
            out[k] = json.loads(v)
        except json.JSONDecodeError:
            out[k] = v
    return out


def cmd_lock_style(a):
    pr = Project.find(a.project)
    new = {}
    if a.json:
        try:
            new.update(json.loads(a.json))
        except json.JSONDecodeError as e:
            raise DirectorError(f"--json is not valid JSON: {e.msg}")
    if a.file:
        new.update(config.load_json(a.file, "style file"))
    new.update(parse_kv(a.pairs))
    if not new:
        raise DirectorError("nothing to lock: pass key=value pairs, --json or --file")
    if not all(isinstance(k, str) for k in new):
        raise DirectorError("style keys must be strings")
    st = pr.style(); vals = st["values"]
    blocked = [k for k, v in new.items() if k in vals and vals[k].get("status") == "approved" and vals[k].get("value") != v]
    if blocked and not a.unlock:
        raise DirectorError(f"locked (approved) values: {', '.join(blocked)} — changing them needs --unlock --reason and the user's yes")
    if blocked and not a.reason:
        raise DirectorError("--unlock needs --reason (logged)")
    bad = {k: library_refs_invalid(v) for k, v in new.items()}
    bad = {k: b for k, b in bad.items() if b}
    if bad and not a.allow_unknown:
        raise DirectorError("unknown library references: " + "; ".join(f"{k}: {', '.join(b)}" for k, b in bad.items())
                            + " (check the id, or --allow-unknown)")
    changes = []
    for k, v in new.items():
        old = vals.get(k)
        status = "approved" if a.approve else ("draft" if k in blocked or not old else old.get("status", "draft"))
        if old and old.get("value") == v and old.get("status") == status:
            continue
        vals[k] = {"value": v, "status": status, "set": now(), **({"approved": now()} if status == "approved" else {})}
        changes.append({"key": k, "old": old.get("value") if old else None, "new": v, "status": status})
    pr.save_style(st)
    pr.log("unlock-style" if blocked else "lock-style", f"{len(changes)} value(s)", reason=a.reason, changes=changes)
    for c in changes:
        print(f"  {c['key']} = {json.dumps(c['new'], ensure_ascii=False)} [{c['status']}]" + (f" (was {json.dumps(c['old'], ensure_ascii=False)})" if c["old"] is not None else ""))
    if not changes:
        print("no change")
    if blocked:
        print("unlocked + reset to draft:", ", ".join(blocked), "— re-approve the design gate after the user confirms")
        s = pr.state()
        if s["gates"]["design"]["status"] == "approved":
            s["gates"]["design"]["status"] = "pending"; pr.save_state(s)


def cmd_log(a):
    pr = Project.find(a.project)
    if not a.message.strip():
        raise DirectorError("empty log message")
    e = pr.log(a.action or "note", a.message, reason=a.reason, files=a.files, result=a.result)
    print("logged", e["ts"])


def cmd_next(a):
    pr = Project.find(a.project); s = pr.state(); s["next"] = a.text.strip() or None; pr.save_state(s)
    pr.log("next", a.text); print("next step:", s["next"])


def cmd_todo(a):
    pr = Project.find(a.project); s = pr.state(); todo = s.setdefault("todo", [])
    if a.op == "add":
        if not a.arg:
            raise DirectorError("todo add needs a text")
        n = max([t["n"] for t in todo] or [0]) + 1
        todo.append({"n": n, "text": " ".join(a.arg), "added": now(), "done": False}); pr.save_state(s); pr.log("todo", " ".join(a.arg))
        print(f"[{n}] added")
    elif a.op == "done":
        if not a.arg or not a.arg[0].isdigit():
            raise DirectorError("todo done needs the item number")
        t = next((t for t in todo if t["n"] == int(a.arg[0])), None)
        if not t:
            raise DirectorError(f"no open item {a.arg[0]}")
        t["done"] = now(); pr.save_state(s); pr.log("todo-done", t["text"]); print(f"[{t['n']}] done")
    else:
        for t in todo:
            print(f"[{t['n']}] {'x' if t['done'] else ' '} {t['text']}")


def open_feedback(s):
    return [f for f in s.get("feedback", []) if f.get("status") == "open"]


def cmd_feedback(a):
    """Every user correction is recorded verbatim the moment it is said; it stays open until it became a lesson
    (holds for future videos) or is marked one-off (only this video). new-preview / approve preview|final refuse while one is open."""
    pr = Project.find(a.project); s = pr.state()
    fb = s.setdefault("feedback", [])
    if a.op == "add":
        if not a.text:
            raise DirectorError('feedback add "<the user\'s words, verbatim>" [--on preview/v03]')
        fid = f"F{len(fb) + 1:02d}"
        fb.append({"id": fid, "at": now(), "said": a.text, "on": a.on or (pr.rel(pr.previews()[-1]) if pr.previews() else None), "status": "open"})
        pr.save_state(s); pr.log("feedback", a.text, feedback=fid)
        print(f"{fid} recorded. Next: fix it, then turn it into knowledge:\n"
              f"  holds beyond this video -> lessons.py add \"<rule>\" --type avoid|preference|mistake --why \"<their words>\" --check \"<how to verify>\" --project <dir>\n"
              f"                             then project.py feedback done {fid} --lesson L00xx\n"
              f"  only this video         -> project.py feedback done {fid} --one-off \"<why it does not generalise>\"")
    elif a.op == "done":
        f = next((x for x in fb if x["id"] == a.text), None)
        if not f:
            raise DirectorError(f"no feedback {a.text}: project.py feedback list")
        if not (a.lesson or a.one_off):
            raise DirectorError("say where it went: --lesson L00xx (lessons.py add first) or --one-off \"<reason>\"")
        if a.lesson:
            import lessons as ls
            known = {l["id"] for l in ls.load().get("lessons", [])}
            miss = [x for x in a.lesson if x not in known]
            if miss:
                raise DirectorError(f"unknown lesson(s) {', '.join(miss)}: add them with lessons.py add first")
        f.update({"status": "done", "lessons": a.lesson or [], "one_off": a.one_off, "done_at": now()})
        pr.save_state(s); pr.log("feedback-done", f"{f['id']}: " + (", ".join(a.lesson) if a.lesson else f"one-off: {a.one_off}"))
        print(f"{f['id']} closed -> " + (", ".join(a.lesson) if a.lesson else "one-off"))
    else:
        for f in fb:
            print(f"{f['id']} [{f['status']}] {f['said'][:90]}" + (f"  -> {', '.join(f.get('lessons') or []) or 'one-off'}" if f["status"] == "done" else ""))
        if not fb:
            print("no feedback recorded")


def require_feedback_closed(pr, what):
    op = open_feedback(pr.state())
    if op:
        raise DirectorError(f"{what} refused: {len(op)} correction(s) of the user not yet learned:\n  "
                            + "\n  ".join(f"{f['id']}: {f['said'][:80]}" for f in op)
                            + "\n  -> lessons.py add ... then project.py feedback done <id> --lesson L00xx (or --one-off \"<reason>\")")


def cmd_new_preview(a):
    pr = Project.find(a.project)
    require_feedback_closed(pr, "new preview")
    prev = pr.previews()
    n = (int(re.match(r"v(\d+)", prev[-1].name).group(1)) + 1) if prev else 1
    if a.label and not re.fullmatch(r"[\w.\-]+", a.label):
        raise DirectorError("label: letters, digits, . _ - only")
    d = pr.root / "preview" / (f"v{n:02d}" + (f"-{a.label}" if a.label else ""))
    d.mkdir(parents=True)
    pr.log("new-preview", pr.rel(d))
    print(d)


def cmd_show(a):
    """The gate before ANY render is shown to the user (opened, linked, or called ready). Rules alone did not stop
    unsmooth previews, so this is measured, not remembered: the render must have preview.py reports that cover its
    whole length, every smoothness finding must be fixed (re-render, re-check) or accepted with a reason the user can
    read, open corrections must be learned, and the newest preview must have been checked against the lessons."""
    pr = Project.find(a.project)
    r = Path(a.render).resolve()
    if not r.is_file():
        raise DirectorError(f"render not found: {r}")
    require_feedback_closed(pr, "show")
    j = config.ffprobe_json(str(r)); dur = float(j.get("format", {}).get("duration") or 0)
    stt = r.stat(); reps = []
    for base in {pr.root / "preview", r.parent / "preview"}:
        if base.is_dir():
            for f in base.rglob("report.json"):
                try:
                    d = json.loads(f.read_text())
                except (OSError, ValueError):
                    continue
                if d.get("input") == str(r) and d.get("input_size") == stt.st_size and abs(d.get("input_mtime", 0) - stt.st_mtime) < 1e-3:
                    reps.append(d)
    cmd = f'preview.py --engine video --input "{r}" --from 0 --to {dur:.2f} --out "{pr.root / "preview"}"'
    if not reps:
        raise DirectorError(f"show refused: no smoothness measurement of THIS render (re-rendered files need a new one).\n  -> {cmd}\n"
                            "  then look at sheet.jpg + every seam_NN.jpg, fix what is wrong, and run show again")
    iv = sorted(tuple(d["range_s"]) for d in reps); cov, end = 0., 0.
    for s0, s1 in iv:
        if s1 > end:
            cov += s1 - max(s0, end); end = s1
    if cov < dur - 0.1:
        raise DirectorError(f"show refused: measured {cov:.1f} of {dur:.1f} s. The whole video is checked, not only the changed part.\n  -> {cmd}")
    acc = {}
    for x in a.accept or []:
        t, _, why = x.partition("=")
        try:
            acc[float(t)] = why.strip()
        except ValueError:
            raise DirectorError(f"--accept needs 't=reason', got {x!r}")
        if len(why.strip()) < 8:
            raise DirectorError(f"--accept {x!r}: give a real reason the user can read (why this jump/still is intended)")
    rng = []
    for x in a.accept_range or []:
        span, _, why = x.partition("=")
        try:
            r0, r1 = (float(v) for v in span.split("-"))
        except ValueError:
            raise DirectorError(f"--accept-range needs 'from-to=reason', got {x!r}")
        if len(why.strip()) < 8:
            raise DirectorError(f"--accept-range {x!r}: give a real reason (e.g. 'external clip, approved separately')")
        rng.append((r0, r1, why.strip())); acc[f"{r0}-{r1}"] = why.strip()
    fnd = [f for d in reps for f in d.get("findings", []) if f.get("severity") != "INFO"]
    open_ = [f for f in fnd if not any(isinstance(t, float) and abs(f["t"] - t) <= 0.1 for t in acc)
             and not any(r0 <= f["t"] <= r1 for r0, r1, _ in rng)]
    if open_:
        raise DirectorError("show refused: smoothness findings on the render (fix -> re-render -> re-measure, or accept with a reason):\n  "
                            + "\n  ".join(f"{f['kind']} @ {f['t']}s {f.get('note', '')}"[:140] for f in open_[:20])
                            + f"\n  accept only what is intended: --accept \"{open_[0]['t']}=<why>\"")
    es = pr.entries()
    last_prev = max([i for i, e in enumerate(es) if e.get("action") == "new-preview"] + [-1])
    if last_prev >= 0 and not any(e.get("action") == "lessons-checked" for e in es[last_prev + 1:]):
        raise DirectorError("show refused: the newest preview was not checked against the user's lessons and the house rules:\n"
                            "  lessons.py checklist --project <dir> --write, verify every line on the render")
    pr.log("shown", pr.rel(r) if pr.root in r.parents else str(r),
           result=f"{len(fnd)} findings, {len(acc)} accepted: " + "; ".join(f"{t}s {w}" for t, w in acc.items()))
    print(f"ok to show: {r.name} — {dur:.1f} s measured, {len(fnd)} finding(s), {len(acc)} accepted with reason"
          + ("" if not acc else "\n  tell the user these intended spots: " + "; ".join(f"{t}s {w}" for t, w in acc.items())))


def trash_dir():
    if config.SYSTEM == "Darwin":
        return Path.home() / ".Trash"
    if config.SYSTEM == "Linux":
        return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "Trash"
    return None


def move_to_trash(p):
    t = trash_dir()
    if t is None:
        raise DirectorError("no trash folder known on this OS: delete by hand after checking")
    if config.SYSTEM == "Linux":
        (t / "files").mkdir(parents=True, exist_ok=True); (t / "info").mkdir(parents=True, exist_ok=True)
        dest = t / "files" / p.name
    else:
        dest = t / p.name
    k = 1
    while dest.exists():
        k += 1; dest = dest.with_name(f"{p.name} {k}")
    shutil.move(str(p), str(dest))
    if config.SYSTEM == "Linux":
        (t / "info" / (dest.name + ".trashinfo")).write_text(
            f"[Trash Info]\nPath={p}\nDeletionDate={datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S')}\n")
    return dest


def cmd_cleanup(a):
    pr = Project.find(a.project); s = pr.state()
    st, warn = gate_check(pr, "final", s["gates"]["final"])
    if st != "approved":
        raise DirectorError("cleanup only after the final gate is approved and unchanged" + (f" ({warn})" if warn else ""))
    keep = set()
    pv = s["gates"]["preview"]
    if pv.get("file"):
        keep.add((pr.root / pv["file"]).resolve())
    prev = pr.previews()
    if prev:
        keep.add(prev[-1].resolve())
    cand = [p for p in prev if p.resolve() not in keep]
    cache = pr.root / "cache"
    if cache.is_dir():
        cand += [p for p in cache.iterdir()]
    if not cand:
        print("nothing to clean"); return
    size = lambda p: sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.is_dir() else p.stat().st_size
    for p in cand:
        print(f"  {'move to trash' if a.yes else 'would move'}: {pr.rel(p)} ({size(p) / 1e6:.1f} MB)")
    if not a.yes:
        print("dry run — re-run with --yes after the user agreed"); return
    moved = [str(move_to_trash(p)) for p in cand]
    pr.log("cleanup", f"{len(moved)} item(s) moved to trash", files=[pr.rel(p) for p in cand])
    print(f"moved {len(moved)} item(s) to {trash_dir()}")


# --------------------------------------------------------------------------- api for other scripts
def log_cost(project, service, credits_est, what, files=None, units=None):
    """Append a cost entry (estimated credits, or units such as audio minutes) to a project's log.
    Silent no-op if no project is found (cost logging must never block the paid call that already happened)."""
    try:
        pr = Project.find(project) if project else Project.find(None)
    except DirectorError:
        return None
    return pr.log("cost", what, service=service, credits_est=credits_est, units=units, files=files)


def _cli():
    ap = argparse.ArgumentParser(description="Director project memory: state, approvals, style lock, log.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog="Gates: " + ", ".join(GATES))
    sub = ap.add_subparsers(dest="cmd", required=True)
    def P(name, **kw):
        p = sub.add_parser(name, **kw); p.add_argument("--project", default=None, help="project folder (default: search upward from cwd)"); return p
    p = sub.add_parser("init", help="create the folder layout and project memory"); p.add_argument("dir")
    p.add_argument("--name"); p.add_argument("--kind", help="storytelling, faceless, talking-head, testimonial, rawcut, clips, motion, 3d")
    p.add_argument("--force", action="store_true", help="re-run on an existing project (adds missing folders, never deletes)")
    p = P("status", help="gates, hash check, style lock, open items, next step"); p.add_argument("--json", action="store_true")
    P("resume", help="re-entry reading order + current state")
    for name in ("approve", "skip"):
        p = P(name, help=f"{name} a gate"); p.add_argument("gate", choices=GATES); p.add_argument("--note", required=False)
        if name == "approve":
            p.add_argument("--file", help="file or folder that was approved (default per gate)"); p.add_argument("--by", help="who approved")
        else:
            p.add_argument("--user-asked", action="store_true", help="required to skip concept/storyboard/preview: the user said so")
    p = P("log", help="append to the project log"); p.add_argument("message"); p.add_argument("--action"); p.add_argument("--reason")
    p.add_argument("--files", nargs="*"); p.add_argument("--result")
    p = P("lock-style", help="set style values (draft unless --approve)"); p.add_argument("pairs", nargs="*"); p.add_argument("--json")
    p.add_argument("--file"); p.add_argument("--approve", action="store_true"); p.add_argument("--unlock", action="store_true")
    p.add_argument("--reason"); p.add_argument("--allow-unknown", action="store_true", help="accept library refs that do not resolve")
    p = P("next", help="set the next step"); p.add_argument("text")
    p = P("todo", help="open items"); p.add_argument("op", choices=["add", "done", "list"]); p.add_argument("arg", nargs="*")
    p = P("new-preview", help="create the next preview/vNN folder"); p.add_argument("--label")
    p = P("feedback", help="record a user correction verbatim; close it as a lesson or one-off")
    p.add_argument("op", choices=["add", "done", "list"]); p.add_argument("text", nargs="?")
    p.add_argument("--on", help="what it was about (default: newest preview)"); p.add_argument("--lesson", nargs="+")
    p.add_argument("--one-off", dest="one_off", help="why it only applies to this video")
    p = P("show", help="gate before ANY render is shown to the user: full smoothness measurement, findings fixed or accepted")
    p.add_argument("render"); p.add_argument("--accept", nargs="*", help="'t=reason' for an intended finding (flash, hard cut on purpose)")
    p.add_argument("--accept-range", dest="accept_range", nargs="*", help="'from-to=reason' for a span approved elsewhere (e.g. an embedded finished clip)")
    p = P("cleanup", help="move cache + superseded previews to trash after final approval"); p.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    {"init": cmd_init, "status": cmd_status, "resume": cmd_resume, "approve": cmd_approve, "skip": lambda x: cmd_approve(x, skip=True),
     "log": cmd_log, "lock-style": cmd_lock_style, "next": cmd_next, "todo": cmd_todo, "new-preview": cmd_new_preview, "feedback": cmd_feedback,
     "show": cmd_show, "cleanup": cmd_cleanup}[a.cmd](a)


if __name__ == "__main__":
    config.main_guard(_cli)
