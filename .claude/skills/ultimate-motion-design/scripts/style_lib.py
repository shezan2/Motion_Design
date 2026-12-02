#!/usr/bin/env python3
"""Style library: keep every analysed reference as a reusable template, and draw ideas from all of them.

  python3 style_lib.py save <ref_dir> --slug <name> [--title "..."] [--tags 3d,product,dark] [--force]
  python3 style_lib.py list [--tag 3d]
  python3 style_lib.py show <slug>
  python3 style_lib.py ideas [<function>] [--q "text"] [--tag 3d] [-n 12]
  python3 style_lib.py note <slug> "<what the rebuild taught>"
  python3 style_lib.py share <slug> [--as <neutral-slug>] [--off]   mark for the sold package (only design.md,
                                  blueprint.json, meta.json ship; --as renames, e.g. to drop a creator's name)

<ref_dir> is the folder ref_analyze.py wrote (edit/ref/). It should also hold what you wrote yourself:
  design.md       the style DNA in words (palette, fonts, layout, camera, sound, what cannot be rebuilt 1:1)
  blueprint.json  the beat plan: what happens, with which technique, and WHY (format: reference/analysis.md)
save copies them plus breakdown.md, analysis.json, timeline.png into <library>/styles/<slug>/ (no footage),
and adds the measured transition drafts to <library>/transitions/ as <slug>-<id>.json (verdict "untested").
A draft whose closest library match is very near is NOT added; it is listed in meta.json as "same_as" instead.

ideas searches the blueprints of every saved style by beat function (hook, reveal, scene-change, ...) or free text:
the brainstorming pool when a user's own script needs a technique for a beat.
"""
import argparse, datetime, json, os, pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
try:
    sys.path.insert(0, str(HERE)); import config as _cfg  # noqa: E402
    LIB = _cfg.library_dir()[0] or (HERE.parent / "library")
except Exception:  # noqa: BLE001
    LIB = pathlib.Path(os.environ.get("DIRECTOR_LIBRARY") or HERE.parent / "library")
LIB = pathlib.Path(LIB)
STYLES = LIB / "styles"
COPY = ["design.md", "blueprint.json", "breakdown.md", "analysis.json", "timeline.png"]   # no frames of the original (shots.jpg stays in the ref folder)
SAME_AS = 0.35   # library_match distance below which a draft counts as an existing transition


def load_json(p, default=None):
    try: return json.loads(pathlib.Path(p).read_text())
    except Exception: return default


def cmd_save(a):
    src = pathlib.Path(a.ref_dir)
    if not (src / "analysis.json").exists(): sys.exit(f"error: {src} holds no analysis.json (run ref_analyze.py first)")
    dst = STYLES / a.slug
    if dst.exists() and not a.force: sys.exit(f"error: style '{a.slug}' exists — use --force to update it")
    dst.mkdir(parents=True, exist_ok=True)
    missing = []
    for n in COPY:
        if (src / n).exists(): shutil.copy2(src / n, dst / n)
        elif n in ("design.md", "blueprint.json"): missing.append(n)
    an = load_json(src / "analysis.json", {})
    added, same = [], []
    tdir = LIB / "transitions"; tdir.mkdir(exist_ok=True)
    for t in an.get("transitions", []):
        d = load_json(src / t.get("draft", ""), None)
        if not d: continue
        m = (t.get("library_match") or [{}])[0]
        if m.get("distance") is not None and m["distance"] < SAME_AS:
            same.append({"draft": d["id"], "t": t["t"], "same_as": m["id"], "distance": m["distance"]}); continue
        d["id"] = f"{a.slug}-{d['id']}"
        prev = load_json(tdir / f"{d['id']}.json", None)
        if prev and prev.get("verdict") != "untested":   # never undo a rebuild's verdict on --force
            added.append(d["id"]); continue
        d["verdict"] = "untested"; d["shareable"] = False
        d.setdefault("source", {})
        if isinstance(d["source"], dict): d["source"]["style"] = a.slug
        (tdir / f"{d['id']}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False))
        added.append(d["id"])
    old = load_json(dst / "meta.json", {}) or {}
    meta = {"slug": a.slug, "title": a.title or old.get("title") or a.slug,
            "tags": sorted(set((a.tags.split(",") if a.tags else []) + old.get("tags", []))),
            "source": an.get("source"), "meta": an.get("meta"), "stats": an.get("stats"),
            "saved": datetime.date.today().isoformat(), "transitions_added": added, "transitions_same_as": same,
            "rebuild_notes": old.get("rebuild_notes", []), "shareable": old.get("shareable", False)}
    (dst / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    print(f"saved -> {dst}")
    print(f"  transitions: {len(added)} new, {len(same)} already in the library ({', '.join(s['same_as'] for s in same) or '-'})")
    if missing: print(f"  WARN: missing {', '.join(missing)} — write them (reference/analysis.md) and save again with --force")


def styles(tag=None):
    out = []
    for d in sorted(STYLES.glob("*/meta.json")):
        m = load_json(d, {})
        if tag and tag not in m.get("tags", []): continue
        m["_dir"] = d.parent; out.append(m)
    return out


def cmd_list(a):
    ss = styles(a.tag)
    if not ss: print("no styles saved yet" + (f" with tag {a.tag}" if a.tag else "")); return
    for m in ss:
        bp = load_json(m["_dir"] / "blueprint.json", {}) or {}
        print(f"{m['slug']:28s} {', '.join(m.get('tags', [])):28s} {len(bp.get('beats', [])):2d} beats  {bp.get('summary', m.get('title', ''))[:70]}")


def cmd_show(a):
    d = STYLES / a.slug
    if not d.exists(): sys.exit(f"error: no style '{a.slug}'")
    m = load_json(d / "meta.json", {}); bp = load_json(d / "blueprint.json", {}) or {}
    print(f"# {m.get('title')}  [{', '.join(m.get('tags', []))}]\n{d}\n")
    if bp.get("summary"): print(bp["summary"])
    if bp.get("why_it_works"): print(f"\nWhy it works: {bp['why_it_works']}")
    for b in bp.get("beats", []):
        print(f"\n{b.get('t0', '?')}–{b.get('t1', '?')} s  [{b.get('function', '?')}]  {b.get('what', '')}")
        if b.get("technique"): print(f"   how: {b['technique']}" + (f"  (transition {b['transition']})" if b.get("transition") else ""))
        if b.get("why"): print(f"   why: {b['why']}")
    for n in m.get("rebuild_notes", []): print(f"\nrebuild note {n['date']}: {n['text']}")
    print(f"\nfiles: {', '.join(sorted(p.name for p in d.iterdir()))}")


def cmd_ideas(a):
    q = (a.q or "").lower(); fn = (a.function or "").lower(); hits = []
    for m in styles(a.tag):
        bp = load_json(m["_dir"] / "blueprint.json", {}) or {}
        for b in bp.get("beats", []):
            text = " ".join(str(b.get(k, "")) for k in ("function", "what", "technique", "why")).lower()
            if fn and fn not in str(b.get("function", "")).lower(): continue
            if q and not all(w in text for w in q.split()): continue
            hits.append((m["slug"], b))
    if not hits: print("no matching beats" + ("" if styles() else " (library has no saved styles yet)")); return
    for slug, b in hits[:a.n]:
        print(f"- [{b.get('function', '?')}] {b.get('technique') or b.get('what')}  — {slug} {b.get('t0', '?')}s")
        if b.get("why"): print(f"    why: {b['why']}")
    if len(hits) > a.n: print(f"... {len(hits) - a.n} more (-n)")


def cmd_note(a):
    d = STYLES / a.slug
    if not d.exists(): sys.exit(f"error: no style '{a.slug}'")
    m = load_json(d / "meta.json", {})
    m.setdefault("rebuild_notes", []).append({"date": datetime.date.today().isoformat(), "text": a.text})
    (d / "meta.json").write_text(json.dumps(m, indent=2, ensure_ascii=False)); print(f"noted in {a.slug}")


def cmd_share(a):
    d = STYLES / a.slug
    if not d.exists(): sys.exit(f"error: no style '{a.slug}'")
    if a.as_ and a.as_ != a.slug:
        nd = STYLES / a.as_
        if nd.exists(): sys.exit(f"error: style '{a.as_}' exists")
        d.rename(nd); d = nd
    m = load_json(d / "meta.json", {})
    m["shareable"] = not a.off; m["slug"] = d.name
    if not a.off:   # the source video path/name and draft ids (named after the source) never ship
        for k in ("source", "transitions_added", "transitions_same_as"): m.pop(k, None)
    (d / "meta.json").write_text(json.dumps(m, indent=2, ensure_ascii=False))
    for need in ("design.md", "blueprint.json"):
        if not (d / need).exists(): print(f"WARN: {need} missing — nothing to ship without it")
    print(f"{d.name}: shareable={m['shareable']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("save"); s.add_argument("ref_dir"); s.add_argument("--slug", required=True)
    s.add_argument("--title"); s.add_argument("--tags"); s.add_argument("--force", action="store_true")
    s = sp.add_parser("list"); s.add_argument("--tag")
    s = sp.add_parser("show"); s.add_argument("slug")
    s = sp.add_parser("ideas"); s.add_argument("function", nargs="?"); s.add_argument("--q"); s.add_argument("--tag"); s.add_argument("-n", type=int, default=12)
    s = sp.add_parser("note"); s.add_argument("slug"); s.add_argument("text")
    s = sp.add_parser("share"); s.add_argument("slug"); s.add_argument("--as", dest="as_"); s.add_argument("--off", action="store_true")
    a = ap.parse_args()
    {"save": cmd_save, "list": cmd_list, "show": cmd_show, "ideas": cmd_ideas, "note": cmd_note, "share": cmd_share}[a.cmd](a)


if __name__ == "__main__":
    main()
