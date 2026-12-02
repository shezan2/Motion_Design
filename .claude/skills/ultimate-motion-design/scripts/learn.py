#!/usr/bin/env python3
"""The director improves itself: notice what is new, fold it in, keep a history.

  python3 learn.py status                         what is waiting (run at the start of every project)
  python3 learn.py note "<learning>" [--area analysis|rebuild|3d|cut|sound|motion|tool] [--evidence "<file/what showed it>"]
  python3 learn.py inbox                          open notes + changed sources + lessons ready to promote
  python3 learn.py done <note-id ...> --into <file> [--summary "..."]   mark notes as folded in, log it
  python3 learn.py sync [--mark]                  which watched skills/folders changed since the last merge
  python3 learn.py promote [--done <lesson-id> --into <file>]          lessons confirmed >= 2x, worth making general
  python3 learn.py snapshot "<message>"           git commit of the skill folder (and the library, if it is a repo)

Where knowledge goes:
  - lessons.py  = what THIS user wants (taste, corrections). Unchanged.
  - learn.py    = how to make videos better (craft, analysis, tools). Notes land in <home>/learn_inbox.jsonl.
  Folding in: skill owner (profile "skill_owner": true and the skill folder is a git repo) → the skill's own reference/
  library files, then `snapshot`. Everyone else → <home>/learned.md, which the director reads at the start of a project.
Watched sources: profile "learn_sources": ["<dir>", ...] (e.g. other skills of the user). <home> = ~/.config/director.
"""
import argparse, datetime, hashlib, json, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import config  # noqa: E402

HOME = pathlib.Path(config.director_home())
INBOX = HOME / "learn_inbox.jsonl"
STATE = HOME / "learn_state.json"
LEARNED = HOME / "learned.md"
TEXT_EXT = {".md", ".json", ".py", ".ts", ".js", ".txt", ".yaml", ".yml"}


def now(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
def load_state():
    try: return json.loads(STATE.read_text())
    except Exception: return {"hashes": {}, "promoted": [], "log": []}
def save_state(s): HOME.mkdir(parents=True, exist_ok=True); STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False))
def profile(): return config.load_profile() or {}


def notes(open_only=True):
    out = []
    if INBOX.exists():
        for line in INBOX.read_text().splitlines():
            try: n = json.loads(line)
            except Exception: continue
            if not open_only or not n.get("done"): out.append(n)
    return out


def write_notes(all_notes):
    INBOX.write_text("".join(json.dumps(n, ensure_ascii=False) + "\n" for n in all_notes))


def owner():
    return bool(profile().get("skill_owner")) and (SKILL / ".git").exists() and os.access(SKILL, os.W_OK)


# ---------------------------------------------------------------- sources
def scan(src):
    p = pathlib.Path(src).expanduser(); out = {}
    if not p.exists(): return out
    files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file() and f.suffix in TEXT_EXT
                                      and "node_modules" not in f.parts and ".git" not in f.parts]
    for f in files:
        try: out[str(f)] = hashlib.sha1(f.read_bytes()).hexdigest()
        except Exception: pass
    return out


def changed_sources(mark=False):
    st = load_state(); old = st.get("hashes", {}); changed = []
    for src in profile().get("learn_sources", []):
        for f, h in scan(src).items():
            if old.get(f) != h:
                changed.append(f)
                if mark: old[f] = h
    if mark: st["hashes"] = old; save_state(st)
    return changed


# ---------------------------------------------------------------- lessons ready to promote
def promotable():
    try: L = json.loads((HOME / "lessons.json").read_text())
    except Exception: return []
    items = L.get("lessons", L) if isinstance(L, dict) else L
    done = set(load_state().get("promoted", []))
    return [l for l in items if isinstance(l, dict) and l.get("type") in ("technique", "mistake")
            and l.get("seen", 1) >= 2 and l.get("status", "active") == "active" and l.get("id") not in done]


# ---------------------------------------------------------------- commands
def cmd_status(a):
    n, ch, pr = notes(), changed_sources(), promotable()
    st = load_state(); last = (st.get("log") or [{}])[-1].get("date", "never")
    dirty = ""
    if (SKILL / ".git").exists():
        r = subprocess.run(["git", "-C", str(SKILL), "status", "--porcelain"], capture_output=True, text=True)
        dirty = f", {len(r.stdout.splitlines())} uncommitted skill changes" if r.stdout.strip() else ""
    mode = "owner (fold into the skill files)" if owner() else f"user (fold into {LEARNED})"
    print(f"learn: {len(n)} open notes, {len(ch)} changed source files, {len(pr)} lessons to promote{dirty}; last fold-in {last}; mode {mode}")
    if n or ch or pr: print("→ fold them in during this project (learn.py inbox), keep it short, then snapshot.")


def cmd_note(a):
    HOME.mkdir(parents=True, exist_ok=True)
    allp = notes(open_only=False)
    nid = f"n{len(allp) + 1:03d}"
    allp.append({"id": nid, "date": now(), "text": a.text, "area": a.area, "evidence": a.evidence})
    write_notes(allp); print(f"noted {nid}")


def cmd_inbox(a):
    for n in notes(): print(f"{n['id']}  [{n.get('area') or '-'}] {n['text']}" + (f"   ({n['evidence']})" if n.get("evidence") else ""))
    ch = changed_sources()
    if ch:
        print(f"\nchanged source files ({len(ch)}) — read the diff against what the director already knows:")
        for f in ch[:40]: print(f"  {f}")
    for l in promotable(): print(f"\nlesson {l.get('id')} seen {l.get('seen')}x: {l.get('rule')}")
    if not (notes() or ch or promotable()): print("inbox empty")


def cmd_done(a):
    allp = notes(open_only=False); hit = 0
    for n in allp:
        if n["id"] in a.ids: n["done"] = now(); n["into"] = a.into; hit += 1
    write_notes(allp)
    st = load_state(); st.setdefault("log", []).append({"date": now(), "notes": a.ids, "into": a.into, "summary": a.summary})
    save_state(st); changelog(f"{a.summary or ', '.join(a.ids)} → {a.into}")
    print(f"{hit} notes folded into {a.into}")


def cmd_sync(a):
    ch = changed_sources(mark=a.mark)
    if not profile().get("learn_sources"): print('no learn_sources in the profile (add "learn_sources": ["<dir>", ...])'); return
    print(f"{len(ch)} changed files" + (" (marked as merged)" if a.mark else ""))
    for f in ch[:60]: print(f"  {f}")
    if a.mark and ch: changelog(f"synced {len(ch)} source files")


def cmd_promote(a):
    if a.done:
        st = load_state(); st.setdefault("promoted", []).append(a.done); save_state(st)
        changelog(f"lesson {a.done} promoted → {a.into}"); print("ok"); return
    for l in promotable(): print(f"{l.get('id')}  seen {l.get('seen')}x  [{l.get('type')}] {l.get('rule')}  — why: {l.get('why', '')}")


def changelog(line):
    target = SKILL / "CHANGELOG.md" if owner() else HOME / "learn_changelog.md"
    with open(target, "a") as f: f.write(f"- {datetime.date.today().isoformat()}: {line}\n")


def cmd_snapshot(a):
    for repo in (SKILL, (SKILL / "library").resolve()):
        if not (repo / ".git").exists(): continue
        subprocess.run(["git", "-C", str(repo), "add", "-A"], check=False)
        r = subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", a.message], capture_output=True, text=True)
        print(f"{repo.name}: " + ("committed" if r.returncode == 0 else "nothing to commit"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("status")
    s = sp.add_parser("note"); s.add_argument("text"); s.add_argument("--area"); s.add_argument("--evidence")
    sp.add_parser("inbox")
    s = sp.add_parser("done"); s.add_argument("ids", nargs="+"); s.add_argument("--into", required=True); s.add_argument("--summary")
    s = sp.add_parser("sync"); s.add_argument("--mark", action="store_true")
    s = sp.add_parser("promote"); s.add_argument("--done"); s.add_argument("--into")
    s = sp.add_parser("snapshot"); s.add_argument("message")
    a = ap.parse_args()
    {"status": cmd_status, "note": cmd_note, "inbox": cmd_inbox, "done": cmd_done, "sync": cmd_sync,
     "promote": cmd_promote, "snapshot": cmd_snapshot}[a.cmd](a)


if __name__ == "__main__":
    main()
