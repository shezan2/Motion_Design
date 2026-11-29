#!/usr/bin/env python3
"""Your own SFX library as a searchable, licence-checked catalogue (sfx_catalog.json).

  python3 sfx_catalog.py index "<sfx dir>" [--licence "..." --source "..."] [--update | --force]
  python3 sfx_catalog.py search "soft whoosh" [--class whoosh --max-dur 0.6 --brightness bright --shippable]
  python3 sfx_catalog.py verify [--strict]              # read-only, offline: files exist, hashes match, licence set
  python3 sfx_catalog.py rate <id> <1-5>                # your own rating, kept across re-indexing

Catalogue location: --catalog <file>, else <dir>/sfx_catalog.json for index, else <profile libraries.sfx_dir>/sfx_catalog.json.
Every entry is MEASURED, not guessed: duration, sample rate, peak / true peak / RMS / LUFS, the transient onset offset
from file start (what mix.py subtracts so the hit - not the file start - lands on the event), peak time, tail,
spectral centroid -> brightness, and an acoustic class (click/tick/pop/whoosh/swoosh/impact/riser/glitch/ting/texture)
next to the tags from the file name.
Licence per file comes from (first hit wins): <file>.provenance.json (sfx_gen / sfx_synth) -> _licence.json in the file's
folder or a parent (inside the indexed dir) -> --licence/--source flags -> "unknown". Unknown = not shippable.
"""
import argparse, json, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundlib as sl

SR = 48000
SCHEMA_VERSION = 1
SHIPPABLE_LICENCES = re.compile(r"self-generated|own|cc0|public domain|royalty|paid|licensed|commercial|cc[- ]by(?!-nc)", re.I)


def default_catalog():
    try:
        from profile import load
        d = ((load() or {}).get("libraries") or {}).get("sfx_dir")
    except Exception:
        d = None
    return Path(d) / "sfx_catalog.json" if d else None


def folder_licence(f, root, cache):
    for d in [f.parent, *f.parent.parents]:
        if d in cache: return cache[d]
        lf = d / "_licence.json"
        if lf.exists():
            try: cache[d] = json.loads(lf.read_text())
            except ValueError: raise sl.UserError(f"{lf} is not valid JSON")
            return cache[d]
        if d == root: break
    return None


def entry_for(f, root, a, cache, classify_path):
    y = sl.decode(f, SR)
    feat = sl.hit_features(y, SR)
    info = sl.probe_audio(f) or {}
    cls, conf, why = sl.acoustic_class(feat)
    tags, words = sl.name_tags(f.relative_to(root))
    named = [t for t in tags if t in sl.CLASSES]
    prov_f = f.with_name(f.name + ".provenance.json")
    lic = {"licence": None, "source": None, "shippable": None, "licence_from": None}
    if prov_f.exists():
        try:
            p = json.loads(prov_f.read_text())
            lic = {"licence": p.get("licence"), "source": p.get("source") or p.get("generator"), "shippable": p.get("shippable"),
                   "licence_from": prov_f.name}
        except ValueError: pass
    if not lic["licence"]:
        fl = folder_licence(f, root, cache)
        if fl: lic = {"licence": fl.get("licence"), "source": fl.get("source"), "shippable": fl.get("shippable"),
                      "licence_from": "_licence.json"}
    if not lic["licence"] and a.licence:
        lic = {"licence": a.licence, "source": a.source, "shippable": None, "licence_from": "--licence"}
    if classify_path:
        st, reason = classify_path(str(f))
        if st == "private":
            lic["shippable"] = False; lic["library_rule"] = reason
    if lic["shippable"] is None:
        lic["shippable"] = bool(lic["licence"] and SHIPPABLE_LICENCES.search(lic["licence"]))
    rel = str(f.relative_to(root))
    return {
        "id": re.sub(r"[^a-z0-9]+", "-", Path(rel).with_suffix("").as_posix().lower()).strip("-")[:80],
        "path": rel, "sha256": sl.sha256(f), "bytes": f.stat().st_size,
        "sample_rate": info.get("sample_rate"), "channels": info.get("channels"), "codec": info.get("codec"),
        **feat, "class": named[0] if named else cls, "class_source": "filename" if named else "acoustic",
        "acoustic_class": cls, "acoustic_confidence": conf, "acoustic_reason": why, "tags": sorted(set(tags + [cls])),
        "words": words, **lic, "rating": None,
    }


def cmd_index(a):
    root = Path(a.dir).resolve()
    if not root.is_dir(): raise sl.UserError(f"{a.dir} is not a folder")
    out = Path(a.catalog) if a.catalog else root / "sfx_catalog.json"
    old = {}
    if out.exists():
        if not (a.update or a.force): raise sl.UserError(f"{out} exists - use --update (keeps ratings) or --force")
        try: old = {e["path"]: e for e in json.loads(out.read_text()).get("entries", [])}
        except (ValueError, KeyError): raise sl.UserError(f"{out} is not a catalogue; refusing to replace it")
    if not os.access(out.parent, os.W_OK): raise sl.UserError(f"cannot write to {out.parent}")
    sl.need_ffmpeg()
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in sl.AUDIO_EXT and not p.name.startswith("."))
    if not files: raise sl.UserError(f"no audio files under {root}")
    classify_path = sl.license_classifier()
    cache, entries, errors, ids = {}, [], [], set()
    for i, f in enumerate(files, 1):
        rel = str(f.relative_to(root))
        prev = old.get(rel)
        try:
            if prev and a.update and prev.get("sha256") == sl.sha256(f):
                e = prev
            else:
                e = entry_for(f, root, a, cache, classify_path)
                if prev and prev.get("rating") is not None: e["rating"] = prev["rating"]
        except sl.UserError as ex:
            errors.append({"path": rel, "error": str(ex)}); continue
        base, k = e["id"], 2
        while e["id"] in ids: e["id"] = f"{base}-{k}"; k += 1
        ids.add(e["id"]); entries.append(e)
        if i % 50 == 0: print(f"  {i}/{len(files)}", file=sys.stderr)
    cat = {"schema": "sfx_catalog", "version": SCHEMA_VERSION, "root": os.path.relpath(root, out.parent.resolve()), "created": sl.now_iso(),
           "generator": "director/sfx_catalog.py", "entries": entries, "errors": errors}
    sl.write_json(out, cat, force=True)
    by = {}
    for e in entries: by[e["class"]] = by.get(e["class"], 0) + 1
    unk = sum(1 for e in entries if not e["shippable"])
    print(f"{len(entries)} sounds -> {out}  classes {by}  not shippable {unk}  unreadable {len(errors)}")
    return 0


def load_catalog(a):
    p = Path(a.catalog) if a.catalog else default_catalog()
    if not p or not p.exists():
        print(json.dumps({"status": "not-set-up", "hint": "run: sfx_catalog.py index <sfx dir> (or set libraries.sfx_dir in the profile)",
                          "catalog": str(p) if p else None}))
        return None, None
    try: return p, json.loads(p.read_text())
    except ValueError: raise sl.UserError(f"{p} is not valid JSON")


def score(e, q):
    hay = set(e.get("tags", [])) | set(e.get("words", [])) | {e.get("class"), e.get("brightness")}
    s = 0.0
    for w in q:
        if w in hay: s += 2
        elif any(h and h.startswith(w) for h in hay): s += 1
        elif w in ("soft", "subtle", "quiet") and (e.get("lufs_m_max") or 0) < -20: s += 0.5
        elif w in ("short", "quick", "tight") and e.get("active_s", 9) < 0.25: s += 0.5
        elif w in ("long",) and e.get("active_s", 0) > 1.0: s += 0.5
        elif w in ("dark", "deep", "low") and e.get("brightness") == "dark": s += 1
        elif w in ("bright", "high", "airy") and e.get("brightness") == "bright": s += 1
    return s + (e.get("rating") or 0) * 0.2


def cmd_search(a):
    p, cat = load_catalog(a)
    if cat is None: return 0
    q = [w for w in re.split(r"[^a-z0-9]+", a.query.lower()) if w]
    res = []
    for e in cat["entries"]:
        if a.cls and e.get("class") != a.cls and e.get("acoustic_class") != a.cls: continue
        if a.max_dur is not None and e.get("active_s", 0) > a.max_dur: continue
        if a.min_dur is not None and e.get("active_s", 0) < a.min_dur: continue
        if a.brightness and e.get("brightness") != a.brightness: continue
        if a.shippable and not e.get("shippable"): continue
        sc = score(e, q) if q else 1
        if sc > 0: res.append((sc, e))
    res.sort(key=lambda x: (-x[0], x[1]["path"]))
    res = res[: a.limit]
    if a.json:
        print(json.dumps([dict(e, score=round(s, 2)) for s, e in res], ensure_ascii=False, indent=1)); return 0
    if not res: print("no match"); return 0
    for s, e in res:
        print(f"{s:4.1f}  {e['id'][:40]:40s} {e['class']:7s} {e['active_s']:5.2f}s onset {e['onset_s']*1000:6.1f}ms "
              f"peak {e['peak_s']*1000:6.1f}ms {e['brightness']:6s} {'ship' if e['shippable'] else 'NO-SHIP'}  {e['path']}")
    return 0


def cmd_verify(a):
    p, cat = load_catalog(a)
    if cat is None: return 0
    root = (p.parent / cat.get("root", ".")).resolve()
    missing, changed, nolic, private = [], [], [], []
    for e in cat["entries"]:
        f = root / e["path"]
        if not f.exists(): missing.append(e["path"]); continue
        if f.stat().st_size != e.get("bytes") or sl.sha256(f) != e["sha256"]: changed.append(e["path"])
        if not e.get("licence") or e.get("licence") == "unknown": nolic.append(e["path"])
        elif not e.get("shippable"): private.append(e["path"])
    rep = {"catalog": str(p), "entries": len(cat["entries"]), "missing": missing, "hash_mismatch": changed,
           "licence_unknown_not_shippable": nolic, "licensed_but_not_shippable": private,
           "ok": not missing and not changed and (not nolic or not a.strict)}
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0 if rep["ok"] else 1


def cmd_rate(a):
    p, cat = load_catalog(a)
    if cat is None: return 1
    if not 1 <= a.stars <= 5: raise sl.UserError("rating must be 1..5")
    hit = [e for e in cat["entries"] if e["id"] == a.id]
    if not hit: raise sl.UserError(f"no entry with id {a.id}")
    hit[0]["rating"] = a.stars
    sl.write_json(p, cat, force=True); print(f"{a.id} rated {a.stars}"); return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--catalog", help="catalogue file (default: see above)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("index"); i.add_argument("dir"); i.add_argument("--licence"); i.add_argument("--source")
    i.add_argument("--update", action="store_true"); i.add_argument("--force", action="store_true")
    s = sub.add_parser("search"); s.add_argument("query", nargs="?", default="")
    s.add_argument("--class", dest="cls", choices=sl.CLASSES); s.add_argument("--max-dur", type=float); s.add_argument("--min-dur", type=float)
    s.add_argument("--brightness", choices=("dark", "mid", "bright")); s.add_argument("--shippable", action="store_true")
    s.add_argument("--limit", type=int, default=10); s.add_argument("--json", action="store_true")
    v = sub.add_parser("verify"); v.add_argument("--strict", action="store_true", help="unknown licence fails too")
    r = sub.add_parser("rate"); r.add_argument("id"); r.add_argument("stars", type=int)
    for sp in (i, s, v, r): sp.add_argument("--catalog", default=argparse.SUPPRESS)
    a = ap.parse_args()
    return {"index": cmd_index, "search": cmd_search, "verify": cmd_verify, "rate": cmd_rate}[a.cmd](a)


if __name__ == "__main__":
    sl.run_cli(main)
