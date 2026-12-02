#!/usr/bin/env python3
"""Asset manifest per project: where every image / video / audio / font came from and whether it may ship.

  python3 assets.py add <file> --project <dir> --source <url|own> --author "<name>" --licence "<licence>" --use final|reference
  python3 assets.py scan --project <dir>          # adds every *.provenance.json (sfx_gen, sfx_synth, ...) as "generated"
  python3 assets.py list --project <dir> [--status reference-only]
  python3 assets.py verify --project <dir> [--final <render.mp4>]
  python3 assets.py credits --project <dir>       # attribution lines for licences that require them

Manifest: <project>/edit/assets.json (schema: <library>/schema/assets.schema.json). Status:
  licensed        third-party with a licence that allows this use (licence + source required)
  reference-only  for study / layout only - NEVER in a final render
  generated       made by a service or script (provenance file next to it)
  own             shot / made by the user
verify: files exist and hashes match; licensed entries have licence + source; it scans the project's code and data
(.tsx/.ts/.js/.json/.py/.html/.css/.md, plan/cue files) for references to each asset and lists media referenced in code that
are NOT in the manifest. With --final (= this render is going out): a referenced reference-only asset, an unregistered
referenced asset or a licensed asset without licence FAILS (exit 1). Fonts additionally get the library's licence class
(licenses/rules.json via tools/license_scan.py) so project and library use one rule set.
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundlib as sl

STATUSES = ("licensed", "reference-only", "generated", "own")
KIND = {**{e: "image" for e in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".psd", ".ai", ".heic")},
        **{e: "video" for e in (".mp4", ".mov", ".webm", ".mkv", ".m4v")},
        **{e: "audio" for e in (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".aif", ".aiff")},
        **{e: "font" for e in (".ttf", ".otf", ".woff", ".woff2")}}
CODE_EXT = (".tsx", ".ts", ".js", ".jsx", ".json", ".py", ".html", ".css", ".md", ".txt", ".yaml", ".yml")
ATTRIBUTION = re.compile(r"cc[- ]?by|attribution|namensnennung", re.I)
SKIP_DIRS = {"node_modules", ".git", "out", "renders", "cache", ".cache", "__pycache__", "build", "dist",
             "preview", "logs"}  # preview/ and logs/: review renders and check reports the skill's own tools write


def manifest_path(project):
    p = Path(project)
    if not p.is_dir(): raise sl.UserError(f"project folder {p} not found")
    return p / "edit" / "assets.json"


def load(project):
    mp = manifest_path(project)
    if not mp.exists(): return mp, {"schema": "assets", "version": 1, "assets": []}
    try: return mp, json.loads(mp.read_text())
    except ValueError: raise sl.UserError(f"{mp} is not valid JSON - fix it by hand, refusing to replace it")


def save(mp, man):
    mp.parent.mkdir(parents=True, exist_ok=True)
    sl.write_json(mp, man, force=True)


def rel(project, f):
    f, p = Path(f).resolve(), Path(project).resolve()
    try: return str(f.relative_to(p))
    except ValueError: return str(f)


def register(project, file, source, author=None, licence=None, use="final", status=None, licence_file=None, notes=None,
             force=False, quiet=False):
    f = Path(file)
    if not f.is_file(): raise sl.UserError(f"{f} not found")
    if use not in ("final", "reference"): raise sl.UserError("--use must be final or reference")
    prov = f.with_name(f.name + ".provenance.json")
    if status is None:
        status = "reference-only" if use == "reference" else ("own" if (source or "").lower() == "own" else
                                                              ("generated" if prov.exists() else "licensed"))
    if status not in STATUSES: raise sl.UserError(f"status must be one of {', '.join(STATUSES)}")
    if use == "reference" and status != "reference-only": raise sl.UserError("--use reference means status reference-only")
    if status == "licensed" and not (licence and source):
        raise sl.UserError("licensed assets need --licence and --source (URL of the page you got it from)")
    if not source: raise sl.UserError("--source is required (URL, 'own', or the generator)")
    pmeta = {}
    if prov.exists():
        try: pmeta = json.loads(prov.read_text())
        except ValueError: pmeta = {}
    mp, man = load(project)
    key = rel(project, f)
    old = [x for x in man["assets"] if x["path"] == key]
    if old and not force:
        raise sl.UserError(f"{key} is already in the manifest (status {old[0]['status']}) - pass --force to update it")
    kind = KIND.get(f.suffix.lower(), "other")
    e = {"path": key, "kind": kind, "sha256": sl.sha256(f), "bytes": f.stat().st_size, "status": status, "use": use,
         "source": source, "author": author, "licence": licence or pmeta.get("licence"), "licence_file": licence_file,
         "provenance_file": rel(project, prov) if prov.exists() else None, "notes": notes, "added": sl.now_iso()}
    if kind == "font":
        cls = sl.license_classifier()
        if cls: e["library_licence_class"], e["library_licence_reason"] = cls(str(f))
    man["assets"] = [x for x in man["assets"] if x["path"] != key] + [e]
    save(mp, man)
    if not quiet: print(f"{'updated' if old else 'added'} {key} [{status}] -> {mp}")
    return e


def cmd_add(a):
    register(a.project, a.file, a.source, a.author, a.licence, a.use, a.status, a.licence_file, a.notes, a.force)
    return 0


def cmd_scan(a):
    root = Path(a.project)
    mp, man = load(a.project)
    known = {x["path"] for x in man["assets"]}
    n = 0
    for prov in root.rglob("*.provenance.json"):
        f = prov.with_name(prov.name[: -len(".provenance.json")])
        if not f.is_file() or rel(a.project, f) in known or any(d in SKIP_DIRS for d in f.parts): continue
        try: pm = json.loads(prov.read_text())
        except ValueError: continue
        register(a.project, f, pm.get("source") or pm.get("generator") or "generated", pm.get("generator"), pm.get("licence"),
                 "final", "generated", notes=pm.get("licence_note"), quiet=True)
        n += 1
    print(f"{n} generated assets added from provenance files")
    return 0


def cmd_list(a):
    _, man = load(a.project)
    rows = [x for x in man["assets"] if not a.status or x["status"] == a.status]
    for x in rows: print(f"{x['status']:15s} {x['kind']:6s} {x['path']}  <- {x.get('source')}  [{x.get('licence') or '-'}]")
    print(f"{len(rows)} assets")
    return 0


def project_references(root):
    """{asset file name (lower): set(code files)} for every media file name mentioned in the project's code/data."""
    rx = re.compile(r"""[\"'`/(\\]([^\"'`/()\\\n]+\.(?:png|jpe?g|webp|gif|svg|mp4|mov|webm|m4v|wav|mp3|m4a|aac|flac|ogg|ttf|otf|woff2?))[\"'`)]""", re.I)
    refs = {}
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in CODE_EXT or any(d in SKIP_DIRS for d in p.relative_to(root).parts): continue
        if p.name in ("assets.json", "sfx_catalog.json", "package-lock.json") or p.name.endswith(".provenance.json") or p.stat().st_size > 3_000_000: continue
        for m in rx.findall(p.read_text(errors="ignore")):
            refs.setdefault(Path(m).name.lower(), set()).add(str(p.relative_to(root)))
    return refs


def cmd_verify(a):
    root = Path(a.project)
    mp, man = load(a.project)
    if a.final and not Path(a.final).exists(): raise sl.UserError(f"render {a.final} not found")
    refs = project_references(root)
    problems, warnings, rows = [], [], []
    names = {}
    for x in man["assets"]:
        f = Path(x["path"]) if Path(x["path"]).is_absolute() else root / x["path"]
        r = {"path": x["path"], "status": x["status"], "exists": f.exists()}
        names[Path(x["path"]).name.lower()] = x
        r["used_in"] = sorted(refs.get(Path(x["path"]).name.lower(), []))
        if not f.exists(): problems.append(f"{x['path']}: file missing")
        elif sl.sha256(f) != x["sha256"]: problems.append(f"{x['path']}: content changed since it was registered (hash mismatch)")
        if x["status"] == "licensed" and not (x.get("licence") and x.get("source")): problems.append(f"{x['path']}: licensed without licence/source")
        if x["status"] == "reference-only" and r["used_in"]:
            (problems if a.final else warnings).append(f"{x['path']}: reference-only but referenced in {', '.join(r['used_in'][:3])}")
        if x["status"] == "generated" and not x.get("provenance_file"): warnings.append(f"{x['path']}: generated without a provenance file")
        if x.get("library_licence_class") == "private": warnings.append(f"{x['path']}: font licensed to one owner only - confirm it covers this use")
        if x.get("library_licence_class") == "user-download": warnings.append(f"{x['path']}: free font, but not redistributable - do not hand the file over")
        rows.append(r)
    unreg = {n: sorted(w) for n, w in refs.items() if n not in names}
    for n, w in sorted(unreg.items()):
        (problems if a.final else warnings).append(f"{n}: referenced in {', '.join(w[:3])} but not in the manifest (no provenance)")
    rep = {"manifest": str(mp), "final": a.final, "assets": rows, "unregistered_references": unreg, "problems": problems,
           "warnings": warnings, "ok": not problems}
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0 if rep["ok"] else 1


def cmd_credits(a):
    _, man = load(a.project)
    lines = [f"- {Path(x['path']).name}: {x.get('author') or 'unknown author'}, {x.get('licence')}, {x.get('source')}"
             for x in man["assets"] if x["status"] == "licensed" and ATTRIBUTION.search(x.get("licence") or "")]
    print("\n".join(lines) if lines else "no attribution required by the registered licences")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("add"); ad.add_argument("file"); ad.add_argument("--source", required=True); ad.add_argument("--author")
    ad.add_argument("--licence"); ad.add_argument("--use", choices=("final", "reference"), default="final"); ad.add_argument("--status", choices=STATUSES)
    ad.add_argument("--licence-file"); ad.add_argument("--notes"); ad.add_argument("--force", action="store_true")
    sc = sub.add_parser("scan"); li = sub.add_parser("list"); li.add_argument("--status", choices=STATUSES)
    ve = sub.add_parser("verify"); ve.add_argument("--final", help="the render that is about to be delivered")
    cr = sub.add_parser("credits")
    for s in (ad, sc, li, ve, cr): s.add_argument("--project", required=True)
    a = ap.parse_args()
    return {"add": cmd_add, "scan": cmd_scan, "list": cmd_list, "verify": cmd_verify, "credits": cmd_credits}[a.cmd](a)


if __name__ == "__main__":
    sl.run_cli(main)
