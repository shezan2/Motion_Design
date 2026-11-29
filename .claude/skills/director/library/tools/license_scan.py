#!/usr/bin/env python3
"""Lizenz-Status pro Asset.

  python3 tools/license_scan.py            # schreibt licenses/assets.json + licenses/REPORT.md
  python3 tools/license_scan.py --project <dir>   # prueft <dir>/edit/assets.json (director assets.py) mit denselben Regeln, schreibt nichts

Erfasst:
  1. alle Dateien in der Bibliothek (ohne refs/opus-5-5-videos/prompts einzeln: ein Sammeleintrag)
  2. alle Dateien, auf die transitions/*.json, negatives/*/case.json und playbooks/*/meta.json zeigen
  3. Assets (Fonts, Bilder, Audio, Video), die in diesem Code per Dateiname referenziert werden
Status: bundle | user-download | private | review  (Regeln in licenses/rules.json)
Ein Eintrag 'shareable' in den Daten wird gegen den Status des Codes geprueft (shareable=true auf privatem Code = Konflikt).
"""
import json, re, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = json.loads((ROOT / "licenses" / "rules.json").read_text())
ASSET_RE = re.compile(r"""["'`/]([^"'`/\s]+\.(?:png|jpe?g|webp|gif|svg|mp4|mov|webm|mp3|wav|m4a|aac|ttf|otf|woff2?|onnx))["'`]""", re.I)


def classify(path: str):
    p = path.lower()
    name = pathlib.Path(path).name.lower().replace("-", "").replace("_", "")
    ext = pathlib.Path(path).suffix.lower()
    if ext in (".ttf", ".otf", ".woff", ".woff2"):
        # laengster Treffer gewinnt (EB Garamond = OFL schlaegt ITC Garamond = kommerziell)
        hits = [(len(k), st) for st in ("private", "user-download", "bundle") for k in RULES["fonts"][st] if k.replace(" ", "").replace("-", "") in name]
        if hits:
            status = max(hits)[1]
            return status, {"private": RULES["reasons"]["font-private"], "user-download": RULES["reasons"]["font-user-download"], "bundle": "Open Font License o. ae. (pruefen)"}[status]
        return "review", "Schrift unbekannter Lizenz"
    # spezifischste (laengste) passende Pfadregel gewinnt, z. B. Nachbauten im Kundenordner
    hits = [(len(k), status, k) for status in ("private", "bundle") for k in RULES["paths"][status] if k.lower() in p]
    if hits:
        _, status, k = max(hits)
        return status, RULES["reasons"].get(k, "Pfadregel " + k)
    if ext in RULES["media_ext"]:
        return "review", RULES["reasons"]["media-unknown"]
    if "/Video-Bibliothek/" in path:
        return "bundle", "eigener Code/Daten der Bibliothek"
    return "review", "Code ausserhalb der Bibliothek: Herkunft pruefen"


def refs_from_data():
    out = {}  # path -> [data-id]
    def add(p, did):
        if not p: return
        pp = pathlib.Path(p)
        if not pp.is_absolute(): pp = ROOT / p
        out.setdefault(str(pp), set()).add(did)
    for f in (ROOT / "transitions").glob("*.json"):
        d = json.loads(f.read_text())
        for im in d.get("implementation", []): add(im.get("path"), "transition:" + d["id"])
    for f in (ROOT / "negatives").glob("*/case.json"):
        d = json.loads(f.read_text())
        for k in ("before", "after"):
            p = (d.get(k) or {}).get("path")
            if p: add(str(f.parent / p) if not p.startswith("/") else p, "negative:" + d["id"])
    for f in (ROOT / "playbooks").glob("*/meta.json"):
        d = json.loads(f.read_text())
        for p in d.get("sources", []): add(p, "playbook:" + d.get("id", f.parent.name))
    return out


def main():
    entries = {}
    def put(path, via=None):
        st, why = classify(path)
        e = entries.setdefault(path, {"path": path, "status": st, "reason": why, "exists": pathlib.Path(path).exists(), "used_by": set()})
        if via: e["used_by"] |= via
        return e
    opus = ROOT / "refs" / "opus-5-5-videos"
    for f in ROOT.rglob("*"):
        if not f.is_file() or f.name.startswith(".") or "_in" in f.parts: continue
        if opus in f.parents: continue
        put(str(f))
    if opus.exists():
        e = put(str(opus) + "/", None); e["status"], e["reason"] = "private", RULES["reasons"]["/refs/opus-5-5-videos/"]
    for p, ids in refs_from_data().items():
        e = put(p, ids)
        src = pathlib.Path(p)
        if src.is_file() and src.suffix in RULES["code_ext"] and src.stat().st_size < 2_000_000:
            for m in set(ASSET_RE.findall(src.read_text(errors="ignore"))):
                a = put(f"{p}::{m}", ids); a["asset_of"] = p
                st, why = classify(m if not m.lower().endswith((".ttf", ".otf", ".woff", ".woff2")) else m)
                if st == "review" and e["status"] == "private": st, why = "private", "Asset in privatem Projekt: " + e["reason"]
                a["status"], a["reason"] = st, why
    # Konflikte: Daten behaupten shareable, Code ist privat
    conflicts = []
    for f in list((ROOT / "transitions").glob("*.json")) + list((ROOT / "negatives").glob("*/case.json")):
        d = json.loads(f.read_text())
        if not d.get("shareable"): continue
        did = ("negative:" if f.name == "case.json" else "transition:") + d["id"]
        bad = [e for e in entries.values() if did in e["used_by"] and e["status"] == "private"]
        if bad: conflicts.append((did, [b["path"].split("/")[-1] for b in bad][:3]))
    out = sorted(({**e, "used_by": sorted(e["used_by"])} for e in entries.values()), key=lambda e: (e["status"], e["path"]))
    (ROOT / "licenses" / "assets.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    cnt = {}
    for e in out: cnt[e["status"]] = cnt.get(e["status"], 0) + 1
    lines = ["# Lizenz-Report", "", "Automatisch erzeugt von `tools/license_scan.py`. Nicht von Hand bearbeiten, Regeln in `rules.json`.", "",
             "| Status | Anzahl | Bedeutung |", "|---|---|---|",
             f"| bundle | {cnt.get('bundle', 0)} | darf in die Verkaufsversion |",
             f"| user-download | {cnt.get('user-download', 0)} | Kaeufer laedt selbst (z. B. Fontshare) |",
             f"| private | {cnt.get('private', 0)} | nur private Version |",
             f"| review | {cnt.get('review', 0)} | von Hand pruefen |", "",
             f"## Portieren vor dem Verkauf ({len(conflicts)})", "", "Daten sind teilbar (shareable=true), aber der verlinkte Code liegt in einem privaten Projekt oder braucht ein privates Asset. Vor dem Verkauf: Code nach `Video-Bibliothek/lib/` herausloesen und Asset ersetzen.", ""]
    lines += [f"- `{c[0]}` → {', '.join(c[1])}" for c in conflicts] or ["keine"]
    lines += ["", "## Zu pruefen (review)", ""]
    lines += [f"- `{e['path']}` — {e['reason']}" for e in out if e["status"] == "review"][:200] or ["nichts"]
    (ROOT / "licenses" / "REPORT.md").write_text("\n".join(lines) + "\n")
    print(f"{len(out)} Eintraege: {cnt} · {len(conflicts)} Konflikte -> licenses/REPORT.md")


def project_scan(project):
    """Projekt-Manifest (director/scripts/assets.py) gegen dieselben Regeln pruefen. Exit 1 bei Konflikt."""
    mp = pathlib.Path(project) / "edit" / "assets.json"
    if not mp.exists():
        print(json.dumps({"status": "not-set-up", "manifest": str(mp)})); return 0
    man = json.loads(mp.read_text())
    rows, conflicts = [], []
    for a in man.get("assets", []):
        full = a["path"] if a["path"].startswith("/") else str(pathlib.Path(project).resolve() / a["path"])
        lib_st, why = classify(full)
        ship = {"reference-only": "private", "generated": "bundle", "own": "bundle"}.get(a["status"])
        if a["status"] == "licensed":
            ship = lib_st if a.get("kind") == "font" or lib_st == "private" else ("bundle" if a.get("licence") else "review")
        if lib_st == "private" and a["status"] in ("generated", "own", "licensed") and a.get("kind") != "font":
            conflicts.append(f"{a['path']}: manifest sagt {a['status']}, Bibliotheksregel sagt private ({why})")
        if a["status"] == "reference-only" and a.get("use") == "final":
            conflicts.append(f"{a['path']}: reference-only mit use=final")
        rows.append({"path": a["path"], "manifest_status": a["status"], "library_status": lib_st, "ship_status": ship, "reason": why})
    print(json.dumps({"manifest": str(mp), "assets": rows, "conflicts": conflicts}, ensure_ascii=False, indent=1))
    return 1 if conflicts else 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--project":
        sys.exit(project_scan(sys.argv[2]))
    main()
