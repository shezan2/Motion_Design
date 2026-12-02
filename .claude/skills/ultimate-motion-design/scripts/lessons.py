#!/usr/bin/env python3
"""What the director has learned about this user, across projects.

One file per user, outside the skill: <home>/lessons.json (<home> = $DIRECTOR_HOME, else ~/.config/director).
A lesson is one short rule plus why, where it applies and how to verify it:
  avoid       the user rejected this ("no emojis", "never centre captions")
  preference  the user wants this ("captions max 2 words", "always a mirrored version")
  mistake     something went wrong in a build and how to prevent it ("check rotation before cropping")
  technique   an approach that worked and should be reused

  python3 lessons.py add "<rule>" --type T [--why W] [--check C] [--kind K ...] [--channel C ...] [--project DIR]
  python3 lessons.py recall [--project DIR] [--kind K] [--channel C] [--write] [--limit N] [--json]
  python3 lessons.py checklist --project DIR [--write]      lessons with a check, before a preview is shown
  python3 lessons.py harvest --project DIR                   log entries of this project not yet turned into lessons
  python3 lessons.py list [--all] | show <id> | retire <id> --reason R | edit <id> [--rule R] [--why W] [--check C]
  python3 lessons.py import-house-rules                      move profile house_rules into lessons (once)

The same rule added again is not duplicated: it counts as confirmed (seen +1), and confirmed lessons rank first.
"""
import argparse, datetime, difflib, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

TYPES = ("avoid", "mistake", "preference", "technique")
SIMILAR = 0.82
HARVEST_ACTIONS = {"correction", "feedback", "reject", "retake", "fix", "bug", "user"}


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def path():
    return config.director_home() / "lessons.json"


def load():
    p = path()
    if not p.exists():
        return {"schema": "director.lessons/1", "lessons": []}
    return config.load_json(p, "lessons")


def save(d):
    p = path(); p.parent.mkdir(parents=True, exist_ok=True)
    config.atomic_write(p, json.dumps(d, ensure_ascii=False, indent=1) + "\n")


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s%#.-]", " ", s.lower())).strip()


def project_info(given):
    """(project, kind, channel) from a director project; channel from the brief's 'Channel:' field."""
    if not given:
        return None, None, None
    import project as P
    pr = P.Project.find(given)
    kind = pr.state().get("kind")
    ch = None
    b = pr.root / "edit" / "brief.md"
    if b.exists():
        m = re.search(r"Channel:\s*([^·\n]+)", b.read_text(encoding="utf-8"))
        ch = m.group(1).strip() if m else None
    return pr, kind, ch


def key(s):
    return re.sub(r"[\s_]+", "-", (s or "").strip().lower())       # talking_head == talking-head == "Talking Head"


def applies(l, kind, channel):
    sc = l.get("scope", {})
    ks, cs = [key(k) for k in sc.get("kinds", [])], [key(c) for c in sc.get("channels", [])]
    return (not ks or (kind and key(kind) in ks)) and (not cs or (channel and key(channel) in cs))


def ranked(d, kind=None, channel=None, all_=False):
    ls = [l for l in d["lessons"] if (all_ or l.get("status") == "active") and applies(l, kind, channel)]
    return sorted(ls, key=lambda l: (TYPES.index(l["type"]), -l.get("seen", 1), l.get("updated", "")[::-1]))


# ---- shipped house rules (library/guides/field-notes/hausregeln): a new user's starting taste ----
HOUSE_DIR = ("guides", "field-notes", "hausregeln")
HOUSE_ALWAYS = ("workflow-qualitaet.md", "motion.md", "schnitt-pacing.md", "text-captions.md", "sound.md",
                "design-farbe-layout.md", "werkzeug-fallen.md", "3d.md")
HOUSE_BY_KIND = {"rawcut": ("workflow-qualitaet.md", "schnitt-pacing.md", "werkzeug-fallen.md"),
                 "clips": ("workflow-qualitaet.md", "schnitt-pacing.md", "text-captions.md", "werkzeug-fallen.md")}
FIGURE_KINDS = {"faceless", "explainer", "motion", "stickman", "storytelling"}


def house_rules(kind=None):
    """Rules + checks from the shipped house rules, filtered to the video kind. Skipped for the skill owner
    (profile skill_owner: true), whose own lessons.json already holds the originals."""
    if (config.load_profile() or {}).get("skill_owner"):
        return []
    try:
        lib, _ = config.library_dir()
    except Exception:
        return []
    d = Path(lib).joinpath(*HOUSE_DIR)
    if not d.is_dir():
        return []
    k = key(kind) if kind else None
    # every rule applies to every element (pacing/design/motion are everywhere: text entries, transitions, morphs);
    # never narrow the files by kind — only formate.md keeps its per-kind sections (niche content)
    files = list(HOUSE_ALWAYS) + ["figuren-2d.md", "formate.md"]
    out = []
    for fn in files:
        f = d / fn
        if not f.exists():
            continue
        section, sec_kind, cur = "", None, None
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"##\s+(?:\[([^\]]+)\]\s*)?(.*)", line)
            if m:
                sec_kind, section = (key(m.group(1)) if m.group(1) else None), m.group(2).strip()
                continue
            if fn == "formate.md" and (not k or sec_kind != k):
                continue
            m = re.match(r"-\s+\*\*(.+?)\*\*(.*)", line)
            if m:
                cur = {"id": f"H-{fn[:-3]}-{len(out) + 1}", "file": fn, "section": section,
                       "rule": (m.group(1) + m.group(2)).strip(), "check": None}
                out.append(cur); continue
            m = re.match(r"\s+Prüfen:\s*(.*?)\s*(?:—\s*`?L\d.*)?$", line)
            if m and cur is not None and cur["check"] is None:
                cur["check"] = m.group(1).strip()
            elif not line.startswith(" "):
                cur = None
    return out


def fmt(l):
    sc = l.get("scope", {})
    where = ", ".join(sc.get("kinds", []) + sc.get("channels", [])) or "all"
    s = f"[{l['id']}] {l['type']}: {l['rule']}"
    if l.get("why"): s += f" — why: {l['why']}"
    if l.get("check"): s += f" — check: {l['check']}"
    return s + f"  (seen {l.get('seen', 1)}×, applies: {where})"


def add(rule, type_, why=None, check=None, kinds=(), channels=(), project=None):
    rule = rule.strip()
    if not rule:
        raise DirectorError("empty rule")
    if type_ not in TYPES:
        raise DirectorError(f"type must be one of {', '.join(TYPES)}")
    d = load(); src = {"date": now()[:10]}
    if project:
        src["project"] = project
    for l in d["lessons"]:
        if l["type"] == type_ and l.get("status") == "active" and difflib.SequenceMatcher(None, norm(l["rule"]), norm(rule)).ratio() >= SIMILAR:
            l["seen"] = l.get("seen", 1) + 1; l["updated"] = now(); l.setdefault("sources", []).append(src)
            for k, v in (("kinds", kinds), ("channels", channels)):        # a rule seen in a new context: widen only if it was scoped
                cur = l.setdefault("scope", {}).setdefault(k, [])
                if cur and v:
                    cur.extend(x for x in v if x not in cur)
            if why and not l.get("why"): l["why"] = why
            if check and not l.get("check"): l["check"] = check
            save(d)
            return l, False
    n = max([int(l["id"][1:]) for l in d["lessons"] if re.fullmatch(r"L\d+", l["id"])] + [0]) + 1
    l = {"id": f"L{n:04d}", "type": type_, "rule": rule, "why": why or "", "check": check or "",
         "scope": {"kinds": list(kinds), "channels": list(channels)}, "sources": [src], "seen": 1,
         "status": "active", "created": now(), "updated": now()}
    d["lessons"].append(l); save(d)
    return l, True


def get(d, lid):
    for l in d["lessons"]:
        if l["id"] == lid:
            return l
    raise DirectorError(f"no lesson {lid} (lessons.py list --all)")


# --------------------------------------------------------------------------- commands
def cmd_add(a):
    pr, kind, ch = project_info(a.project)
    l, new = add(a.rule, a.type, a.why, a.check, a.kind or [], a.channel or [], pr.root.name if pr else None)
    if pr:
        pr.log("lesson", f"{'learned' if new else 'confirmed'} {l['id']}: {l['rule']}", lesson=l["id"])
    print(("new " if new else "confirmed (already known) ") + fmt(l))


def cmd_recall(a):
    pr, kind, ch = project_info(a.project)
    kind, ch = a.kind or kind, a.channel or ch
    d = load(); ls = ranked(d, kind, ch)
    if not a.limit or a.limit <= 0:
        a.limit = len(ls)
    house = [r for r in ((config.load_profile() or {}).get("house_rules") or []) if isinstance(r, str)]
    if a.json:
        print(json.dumps({"kind": kind, "channel": ch, "house_rules": house, "lessons": ls[:a.limit], "more": max(0, len(ls) - a.limit),
                          "shipped_house_rules": house_rules(kind)},
                         ensure_ascii=False, indent=1)); return
    lines = [f"# What I know about this user ({kind or 'any kind'}, {ch or 'any channel'})", ""]
    hr = house_rules(kind)
    if not ls and not house and not hr:
        lines.append("Nothing learned yet: this is the first project, or nothing was recorded. Learn as you go (lessons.py add).")
    for t in TYPES:
        sel = [l for l in ls[:a.limit] if l["type"] == t]
        if sel:
            lines += [f"## {t}"] + [f"- {fmt(l)}" for l in sel] + [""]
    if house:
        lines += ["## house rules (profile)"] + [f"- {r}" for r in house] + [""]
    if hr:
        lines += ["## Shipped house rules: the default taste. Apply them unless the user or a measured reference says otherwise;",
                  "## the user's own lessons above win on conflict. Source: <library>/guides/field-notes/hausregeln/", ""]
        last = None
        for r in hr:
            if (r["file"], r["section"]) != last:
                last = (r["file"], r["section"]); lines.append(f"### {r['file'][:-3]} · {r['section']}")
            lines.append(f"- [{r['id']}] {r['rule']}" + (f" — check: {r['check']}" if r["check"] else ""))
        lines.append("")
    if len(ls) > a.limit:
        lines.append(f"(+{len(ls) - a.limit} lower-ranked lessons: lessons.py list)")
    text = "\n".join(lines).rstrip() + "\n"
    print(text, end="")
    if a.write:
        if not pr:
            raise DirectorError("--write needs --project")
        out = pr.root / "edit" / "lessons.md"
        config.atomic_write(out, text)
        pr.log("lessons-recalled", f"{len(ls[:a.limit])} lessons + {len(house)} profile rules + {len(hr)} shipped house rules -> edit/lessons.md",
               lessons=[l["id"] for l in ls[:a.limit]])
        print(f"written: {out}")


def cmd_checklist(a):
    pr, kind, ch = project_info(a.project)
    if not pr:
        raise DirectorError("--project is required")
    ls = [l for l in ranked(load(), kind, ch) if l.get("check") or l["type"] in ("avoid", "mistake")]
    lines = [f"# Lesson check — {pr.root.name}", "Verify each on the render (look/measure), tick it or fix it before the user sees it.", ""]
    lines += [f"- [ ] [{l['id']}] {l['check'] or l['rule']}" + ("" if l.get("check") else f" ({l['type']})") for l in ls]
    hr = [r for r in house_rules(kind) if r["check"]]
    if hr:
        lines += ["", "## Shipped house rules (default taste; skip a line only with a reason: user wish or measured reference)"]
        lines += [f"- [ ] [{r['id']}] {r['check']}  ← {r['rule'][:90]}" for r in hr]
    if not ls and not hr:
        lines.append("(no lessons to check yet)")
    text = "\n".join(lines) + "\n"
    print(text, end="")
    if a.write:
        prev = pr.previews()
        d = prev[-1] if prev else pr.root / "edit"
        out = config.out_path(d / "lessons_check.md", version=True)
        config.atomic_write(out, text)
        pr.log("lessons-checked", f"{len(ls)} lessons + {len(hr)} house rules listed for {pr.rel(d)}", lessons=[l["id"] for l in ls] + [r["id"] for r in hr], files=[pr.rel(out)])
        print(f"written: {out}")


def cmd_harvest(a):
    pr, kind, ch = project_info(a.project)
    if not pr:
        raise DirectorError("--project is required")
    es = pr.entries()
    done = {e.get("ts") for e in es if e.get("action") == "lesson"}
    cand = [e for e in es if e.get("action") in HARVEST_ACTIONS or (e.get("reason") and e.get("action") in ("note", None))]
    for g, info in pr.state().get("gates", {}).items():
        for h in info.get("history", []):
            if h.get("note") and any(w in h["note"].lower() for w in ("but", "aber", "instead", "statt", "no ", "nicht", "change", "ändern")):
                cand.append({"ts": h.get("at"), "action": f"gate:{g}", "msg": h["note"]})
    print(f"# Harvest — {pr.root.name} ({kind or 'kind?'}, {ch or 'channel?'})")
    print("Turn the ones that should hold for future projects into lessons (lessons.py add ... --project). Skip one-offs.\n")
    if not cand:
        print("(no corrections logged; ask the user what to remember from this project)")
    for e in cand:
        print(f"- {e.get('ts', '?')}  {e.get('action')}: {e.get('msg', '')}" + (f" (why: {e['reason']})" if e.get("reason") else ""))
    print(f"\nLessons recorded in this project so far: {len(done)}")


def cmd_list(a):
    ls = ranked(load(), all_=a.all)
    print("\n".join(fmt(l) + ("" if l.get("status") == "active" else f"  [RETIRED: {l.get('retired_reason', '')}]") for l in ls)
          or "no lessons yet")


def cmd_show(a):
    print(json.dumps(get(load(), a.id), ensure_ascii=False, indent=1))


def cmd_retire(a):
    d = load(); l = get(d, a.id)
    l.update(status="retired", retired_reason=a.reason, updated=now()); save(d)
    print("retired", fmt(l))


def cmd_edit(a):
    d = load(); l = get(d, a.id)
    for k in ("rule", "why", "check"):
        if getattr(a, k) is not None:
            l[k] = getattr(a, k)
    l["updated"] = now(); save(d)
    print(fmt(l))


def cmd_import(a):
    prof = config.load_profile()
    if not prof:
        raise DirectorError("no profile yet (onboarding first)")
    rules = [r for r in prof.get("house_rules") or [] if isinstance(r, str) and r.strip()]
    for r in rules:
        l, new = add(r, "avoid" if re.match(r"(?i)\s*(never|no |don'?t|nie|kein|nicht)", r) else "preference", why="house rule from the profile")
        print(("new " if new else "known ") + fmt(l))
    if rules:
        prof["house_rules"] = []
        config.atomic_write(config.profile_path(), json.dumps(prof, ensure_ascii=False, indent=1) + "\n")
        print(f"moved {len(rules)} house rules into {path()}")
    else:
        print("no house rules to import")


def _cli():
    ap = argparse.ArgumentParser(description="What the director learned about this user, across projects.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add"); p.add_argument("rule"); p.add_argument("--type", required=True, choices=TYPES)
    p.add_argument("--why"); p.add_argument("--check", help="how to verify it on a render (measurable if possible)")
    p.add_argument("--kind", action="append", help="limit to a video kind (repeatable); default: all kinds")
    p.add_argument("--channel", action="append", help="limit to a channel/client (repeatable); default: all")
    p.add_argument("--project")
    p = sub.add_parser("recall"); p.add_argument("--project"); p.add_argument("--kind"); p.add_argument("--channel")
    p.add_argument("--write", action="store_true", help="write edit/lessons.md and log it"); p.add_argument("--limit", type=int, default=0, help="0 = all (default): every rule applies to every element")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("checklist"); p.add_argument("--project", required=True); p.add_argument("--write", action="store_true")
    p = sub.add_parser("harvest"); p.add_argument("--project", required=True)
    p = sub.add_parser("list"); p.add_argument("--all", action="store_true")
    p = sub.add_parser("show"); p.add_argument("id")
    p = sub.add_parser("retire"); p.add_argument("id"); p.add_argument("--reason", required=True)
    p = sub.add_parser("edit"); p.add_argument("id"); p.add_argument("--rule"); p.add_argument("--why"); p.add_argument("--check")
    sub.add_parser("import-house-rules")
    a = ap.parse_args()
    {"add": cmd_add, "recall": cmd_recall, "checklist": cmd_checklist, "harvest": cmd_harvest, "list": cmd_list, "show": cmd_show,
     "retire": cmd_retire, "edit": cmd_edit, "import-house-rules": cmd_import}[a.cmd](a)


if __name__ == "__main__":
    config.main_guard(_cli)
