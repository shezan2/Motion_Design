#!/usr/bin/env python3
"""Fonts: find free candidates, download them from the official source with their licence, and check a project.

  python3 fonts.py find "bold display sans" [--limit 8] [--weight 800] [--italic]
  python3 fonts.py get "Inter" --project "<project>" [--weights 400,800] [--italic] [--subsets latin,latin-ext]
  python3 fonts.py check "<project folder | file.html|.css|.tsx|.json>" [--client]
  python3 fonts.py width <font file> "Sample line" [--size 72]        # expected px width from the font's own metrics

find:  Fontsource catalogue (api.fontsource.org) + Google Fonts popularity; ONLY OFL-1.1 / Apache-2.0 families.
       Roles in the query: display/hook/headline, caption/subtitle, serif/editorial/accent, mono/code, script/hand,
       condensed/caps/sport, plus any words matched against family names. Marks fonts already installed here.
get:   downloads ONLY from cdn.jsdelivr.net/fontsource (the Fontsource distribution of the family's upstream files) into
       <project>/fonts/<id>/ with LICENSE.txt next to the files, writes fonts.json (manifest with sha256 + source URLs)
       and fonts.css (@font-face with unicode-range), checks every file opens, and registers it in edit/assets.json.
check: every font family used in CSS/TSX/JSX/JSON/HTML must resolve to a font FILE that exists and opens (fontTools,
       else a header check); otherwise it silently falls back in the render. Licence per file from the library's
       licenses/rules.json (bundle / user-download / private / review); with --client, personal-use-only fonts are refused
       and owner-only commercial fonts are flagged for a licence confirmation. Exit 1 on any problem.
"""
import argparse, json, os, re, sys, time, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundlib as sl

FS_API = "https://api.fontsource.org/v1/fonts"
GF_META = "https://fonts.google.com/metadata/fonts"
ALLOWED = ("https://cdn.jsdelivr.net/fontsource/", "https://cdn.jsdelivr.net/npm/@fontsource/")
OK_LICENCES = {"OFL-1.1", "Apache-2.0"}
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "director" / "fonts"
GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace",
           "emoji", "math", "inherit", "initial", "unset", "-apple-system", "blinkmacsystemfont", "var", "none"}
FONT_EXT = (".ttf", ".otf", ".woff", ".woff2")
ROLES = {
    "display": ({"sans-serif", "display"}, 800), "hook": ({"sans-serif", "display"}, 800), "headline": ({"sans-serif", "display"}, 800),
    "caption": ({"sans-serif"}, 700), "subtitle": ({"sans-serif"}, 700), "captions": ({"sans-serif"}, 700),
    "serif": ({"serif"}, None), "editorial": ({"serif"}, None), "accent": ({"serif"}, None),
    "mono": ({"monospace"}, None), "code": ({"monospace"}, None), "typewriter": ({"monospace"}, None),
    "script": ({"handwriting"}, None), "hand": ({"handwriting"}, None), "handwriting": ({"handwriting"}, None),
    "sans": ({"sans-serif"}, None),
}
CONDENSED = re.compile(r"condensed|narrow|compressed|bebas|anton|oswald|league gothic|fjalla|barlow condensed|saira (extra)?condensed|big shoulders|teko|khand", re.I)
FONT_DIRS = [Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts"), Path.home() / ".local/share/fonts",
             Path.home() / ".fonts", Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"]


def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "director-fonts/1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return r.read()
    except Exception as e:
        raise sl.UserError(f"download failed ({url.split('?')[0]}): {getattr(e, 'reason', e)}")


def cached_json(name, url, max_age_days=7, strip_xssi=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / name
    if f.exists() and time.time() - f.stat().st_mtime < max_age_days * 86400:
        return json.loads(f.read_text())
    try:
        raw = http_get(url).decode("utf-8")
    except sl.UserError:
        if f.exists(): return json.loads(f.read_text())       # stale cache beats nothing when offline
        raise
    if strip_xssi and raw.startswith(")]}'"): raw = raw[4:]
    data = json.loads(raw); f.write_text(json.dumps(data))
    return data


def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())


def installed_index():
    idx = {}
    for d in FONT_DIRS:
        if not d.is_dir(): continue
        for p in d.rglob("*"):
            if p.suffix.lower() in FONT_EXT + (".ttc",): idx.setdefault(norm(p.stem.split("-")[0]), str(p))
    return idx


def cmd_find(a):
    fs = cached_json("fontsource.json", FS_API)
    try: gf = {x["family"]: x for x in cached_json("gf_metadata.json", GF_META, strip_xssi=True).get("familyMetadataList", [])}
    except sl.UserError: gf = {}
    words = [w for w in re.split(r"[^a-z0-9]+", a.query.lower()) if w]
    cats, wmin = set(), a.weight
    for w in words:
        if w in ROLES:
            c, wm = ROLES[w]; cats |= c; wmin = max(wmin or 0, wm or 0) or None
    want_cond = any(w in ("condensed", "caps", "sport", "narrow", "tall") for w in words)
    want_italic = a.italic or any(w in ("italic", "accent") for w in words)
    if want_cond and not cats: cats = {"sans-serif", "display"}
    name_words = [w for w in words if w not in ROLES and w not in ("condensed", "caps", "sport", "narrow", "tall", "italic", "bold", "font", "fonts")]
    inst = installed_index()
    classify = sl.license_classifier()
    res = []
    for f in fs:
        if f.get("license") not in OK_LICENCES: continue
        if cats and f.get("category") not in cats: continue
        if wmin and max(f.get("weights") or [0]) < wmin: continue
        if want_italic and "italic" not in (f.get("styles") or []): continue
        if want_cond and not CONDENSED.search(f["family"]): continue
        if not set(f.get("subsets") or []) & {"latin"}: continue
        nm = f["family"].lower()
        name_hit = sum(1 for w in name_words if w in nm)
        if name_words and not name_hit and not cats and not want_cond: continue
        pop = gf.get(f["family"], {}).get("popularity", 5000)
        score = name_hit * 1000 - pop
        res.append((score, f, pop))
    res.sort(key=lambda x: -x[0])
    rows = []
    for score, f, pop in res[: a.limit]:
        st = classify(f"{f['id'].replace('-', '')}.ttf")[0] if classify else "unknown"
        rows.append({"family": f["family"], "id": f["id"], "category": f["category"], "weights": f["weights"],
                     "italic": "italic" in f.get("styles", []), "licence": f["license"], "popularity_rank": pop,
                     "variable": f.get("variable"), "library_status": st, "installed": inst.get(norm(f["family"]))})
    if a.json: print(json.dumps(rows, indent=1)); return 0
    if not rows: print("no free (OFL/Apache) family matches - loosen the query"); return 0
    for r in rows:
        print(f"{r['family']:28s} {r['category']:11s} w{min(r['weights'])}-{max(r['weights'])}{' +italic' if r['italic'] else '':8s} "
              f"{r['licence']:10s} rank {r['popularity_rank']:<5} {'installed' if r['installed'] else ''}")
    print(f"get one: python3 fonts.py get \"{rows[0]['family']}\" --project <project> --weights 400,{max(rows[0]['weights'])}")
    return 0


def font_info(path):
    """(ok, family, detail). fontTools if available, else magic-byte header check."""
    p = Path(path)
    if not p.exists(): return False, None, "file missing"
    head = p.read_bytes()[:4]
    if head not in (b"\x00\x01\x00\x00", b"OTTO", b"wOFF", b"wOF2", b"true", b"ttcf"):
        return False, None, f"not a font file (header {head!r})"
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return True, None, "header ok (fontTools not installed: family not verified)"
    import logging
    logging.getLogger("fontTools").setLevel(logging.ERROR)
    try:
        f = TTFont(str(p), lazy=True, fontNumber=0)
        name = f["name"]
        fam = name.getDebugName(16) or name.getDebugName(1)
        sub = name.getDebugName(17) or name.getDebugName(2)
        f["cmap"].getBestCmap()
        return True, fam, f"opens; family '{fam}' style '{sub}'"
    except Exception as e:
        if head == b"wOF2" and "brotli" in str(e).lower():
            return True, None, "woff2 header ok (install 'brotli' for a full check; the .ttf twin is checked fully)"
        return False, None, f"does not open: {type(e).__name__}: {str(e)[:80]}"


def cmd_get(a):
    proj = Path(a.project)
    if not proj.is_dir(): raise sl.UserError(f"project folder {proj} not found")
    fs = cached_json("fontsource.json", FS_API)
    hit = [f for f in fs if norm(f["family"]) == norm(a.family) or f["id"] == a.family.lower()]
    if not hit: raise sl.UserError(f"{a.family!r} is not in the Fontsource catalogue - check the name with: fonts.py find \"{a.family}\"")
    f = hit[0]
    if f.get("license") not in OK_LICENCES:
        raise sl.UserError(f"{f['family']} is {f.get('license')}; only OFL-1.1 / Apache-2.0 are fetched automatically")
    meta = json.loads(http_get(f"{FS_API}/{f['id']}"))
    weights = [int(w) for w in a.weights.split(",")] if a.weights else [w for w in (400, 700, 800) if w in meta["weights"]] or meta["weights"][:1]
    bad = [w for w in weights if w not in meta["weights"]]
    if bad: raise sl.UserError(f"{f['family']} has no weight {bad}; available {meta['weights']}")
    styles = ["normal"] + (["italic"] if a.italic else [])
    if a.italic and "italic" not in meta["styles"]: raise sl.UserError(f"{f['family']} has no italic")
    subsets = [s for s in a.subsets.split(",") if s in meta["subsets"]] or [meta.get("defSubset", "latin")]
    dest = proj / "fonts" / f["id"]
    if dest.exists() and any(dest.iterdir()) and not a.force:
        raise sl.UserError(f"{dest} already has files - pass --force to fetch again")
    jobs = []
    for w in weights:
        for st in styles:
            for sub in subsets:
                try: urls = meta["variants"][str(w)][st][sub]["url"]
                except KeyError: continue
                for ext in ("ttf", "woff2"):
                    u = urls.get(ext)
                    if not u or not u.startswith(ALLOWED): raise sl.UserError(f"refusing non-official URL {u}")
                    jobs.append((w, st, sub, ext, u))
    if not jobs: raise sl.UserError("nothing to download for these weights/styles/subsets")
    lic_url = f"https://cdn.jsdelivr.net/npm/@fontsource/{f['id']}/LICENSE"
    dest.mkdir(parents=True, exist_ok=True)
    lic = http_get(lic_url)
    if len(lic) < 200: raise sl.UserError("licence file looks empty - not saving the font without its licence")
    (dest / "LICENSE.txt").write_bytes(lic)
    files, css = [], []
    for w, st, sub, ext, u in jobs:
        name = f"{f['id']}-{sub}-{w}-{st}.{ext}"
        (dest / name).write_bytes(http_get(u))
        ok, fam, detail = font_info(dest / name)
        if not ok: raise sl.UserError(f"{name}: {detail}")
        files.append({"file": f"fonts/{f['id']}/{name}", "weight": w, "style": st, "subset": sub, "format": ext, "url": u,
                      "sha256": sl.sha256(dest / name), "family_in_file": fam})
        if ext == "woff2":
            ur = (meta.get("unicodeRange") or {}).get(sub)
            css.append("@font-face {\n  font-family: '%s';\n  font-style: %s;\n  font-weight: %d;\n  font-display: block;\n"
                       "  src: url('./%s/%s') format('woff2'), url('./%s/%s') format('truetype');\n%s}\n"
                       % (f["family"], st, w, f["id"], name, f["id"], name.replace(".woff2", ".ttf"), f"  unicode-range: {ur};\n" if ur else ""))
    man_p = proj / "fonts" / "fonts.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {"fonts": []}
    man["fonts"] = [x for x in man["fonts"] if x.get("id") != f["id"]] + [{
        "family": f["family"], "id": f["id"], "licence": f["license"], "licence_file": f"fonts/{f['id']}/LICENSE.txt",
        "licence_url": lic_url, "source": "Fontsource (cdn.jsdelivr.net/fontsource)", "upstream": meta.get("source"),
        "version": meta.get("version"), "fetched": sl.now_iso(), "weights": weights, "styles": styles, "subsets": subsets, "files": files}]
    man_p.write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    css_p = proj / "fonts" / "fonts.css"
    old = css_p.read_text() if css_p.exists() else ""
    old = re.sub(r"/\* %s \*/.*?/\* end %s \*/\n" % (f["id"], f["id"]), "", old, flags=re.S)
    css_p.write_text(old + f"/* {f['id']} */\n" + "".join(css) + f"/* end {f['id']} */\n")
    try:
        import assets
        for x in files:
            if x["format"] == "ttf":
                assets.register(proj, proj / x["file"], source=x["url"], author=f"{f['family']} authors (see LICENSE.txt)",
                                licence=f["license"], use="final", status="licensed", licence_file=f"fonts/{f['id']}/LICENSE.txt", quiet=True, force=True)
    except Exception as e:
        print(f"note: could not register in edit/assets.json ({e})", file=sys.stderr)
    print(json.dumps({"family": f["family"], "licence": f["license"], "files": len(files), "dir": str(dest),
                      "manifest": str(man_p), "css": str(css_p)}, indent=1))
    return 0


FAM_RE = [re.compile(r"font-family\s*:\s*([^;}{\n]+)", re.I), re.compile(r"fontFamily\s*[:=]\s*[{]?\s*([`'\"][^`'\"]+[`'\"](?:\s*,\s*[`'\"]?[^,}\n]+)*)"),
          re.compile(r"\"(?:font|fontFamily|font_family|family)\"\s*:\s*\"([^\"]+)\"")]
FILE_RE = re.compile(r"""["'`(/]([^"'`()\s]+?\.(?:ttf|otf|woff2?))["'`)]""", re.I)
FACE_RE = re.compile(r"@font-face\s*{[^}]*?font-family\s*:\s*['\"]?([^;'\"]+)['\"]?[^}]*?src\s*:([^;]+)", re.I | re.S)
LOAD_RE = re.compile(r"new\s+FontFace\(\s*['\"`]([^'\"`]+)['\"`]\s*,\s*[^)]*?['\"`(]([^'\"`()]+\.(?:ttf|otf|woff2?))", re.I | re.S)
PERSONAL = re.compile(r"personal use only|for personal use|non-?commercial use only|free for personal|demo version", re.I)


def split_families(v):
    out = []
    for part in v.split(","):
        p = part.strip().strip("'\"`{} ").strip()
        if p and not p.startswith(("var(", "$", "{")) and norm(p) not in {norm(g) for g in GENERIC} and len(p) < 60: out.append(p)
    return out


def cmd_check(a):
    target = Path(a.path)
    if not target.exists(): raise sl.UserError(f"{target} not found")
    root = target if target.is_dir() else target.parent
    srcs = [target] if target.is_file() else [p for p in target.rglob("*") if p.suffix.lower() in (".css", ".tsx", ".ts", ".jsx", ".js", ".html", ".json")
                                               and "node_modules" not in p.parts and not p.name.startswith(".") and p.stat().st_size < 3_000_000
                                               and p.name not in ("package-lock.json", "assets.json", "sfx_catalog.json")]
    used, files_ref, faces = {}, {}, {}
    for s in srcs:
        txt = s.read_text(errors="ignore")
        for rx in FAM_RE:
            for m in rx.findall(txt):
                for fam in split_families(m): used.setdefault(fam, set()).add(str(s.relative_to(root)))
        for m in FILE_RE.findall(txt): files_ref.setdefault(m, set()).add(str(s.relative_to(root)))
        for fam, src in FACE_RE.findall(txt):
            for m in FILE_RE.findall(src) or re.findall(r"url\(\s*['\"]?([^'\")]+)", src): faces.setdefault(norm(fam), set()).add((m, s.parent))
        for fam, fpath in LOAD_RE.findall(txt): faces.setdefault(norm(fam), set()).add((fpath, s.parent))
    # all font files present in the project
    present = {}
    for p in (root.rglob("*") if root.is_dir() else []):
        if p.suffix.lower() in FONT_EXT and "node_modules" not in p.parts:
            ok, fam, detail = font_info(p)
            present[str(p)] = (ok, fam, detail)
    classify = sl.license_classifier()
    problems, rows = [], []

    def licence_of(p):
        st, why = classify(str(p)) if classify else ("review", "library rules not found")
        txt = ""
        for lf in [p.parent / n for n in ("LICENSE.txt", "LICENSE", "OFL.txt", "license.txt", "LICENCE.txt")] + list(p.parent.glob("*.txt"))[:5]:
            if lf.exists(): txt += lf.read_text(errors="ignore")[:20000]
        personal = bool(PERSONAL.search(txt + " " + p.name))
        return st, why, bool(txt), personal

    for ref, where in sorted(files_ref.items()):
        cands = [Path(x) for x in present if x.endswith(Path(ref).name)]
        p = cands[0] if cands else (root / ref)
        ok, fam, detail = present.get(str(p)) or font_info(p)
        st, why, has_lic, personal = licence_of(p) if p.exists() else ("review", "", False, False)
        row = {"file": ref, "exists": p.exists(), "opens": ok, "family_in_file": fam, "detail": detail, "licence_status": st,
               "licence_reason": why, "licence_file_next_to_it": has_lic, "personal_use_only": personal, "used_in": sorted(where)}
        if not ok: problems.append(f"{ref}: {detail}")
        if a.client and personal:
            problems.append(f"{ref}: personal-use-only font - not allowed in client work (licence text or file name says so)")
        elif a.client and st == "private":
            row["warning"] = "commercial font licensed to one owner: client use only if YOUR licence covers it - confirm before delivery"
        if st == "bundle" and not has_lic: row["warning"] = "free font without its licence file next to it (add LICENSE.txt)"
        if st == "user-download": row["warning"] = "free to use, but the file may not be redistributed - buyers download it themselves"
        rows.append(row)
    fam_rows = []
    present_fams = {norm(v[1]): k for k, v in present.items() if v[1]}
    for fam, where in sorted(used.items()):
        n = norm(fam)
        via = None
        if n in faces:
            for fp, base in faces[n]:
                cand = (base / fp) if not fp.startswith("/") else (root / fp.lstrip("/"))
                if cand.exists() or any(k.endswith(Path(fp).name) for k in present): via = f"@font-face/FontFace -> {fp}"; break
            if not via: via = None
        if not via and n in present_fams: via = f"file in project: {Path(present_fams[n]).name}"
        if not via and any(n == norm(Path(k).stem.split("-")[0]) for k in present): via = "file in project (by file name)"
        r = {"family": fam, "used_in": sorted(where), "resolved": via}
        if not via:
            r["problem"] = "no font file for this family in the project: the render falls back silently (load it via @font-face/FontFace)"
            problems.append(f"family '{fam}': not loaded from a file")
        fam_rows.append(r)
    rep = {"checked": str(target), "client_work": a.client, "families": fam_rows, "files": rows, "problems": problems, "ok": not problems}
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0 if rep["ok"] else 1


def cmd_width(a):
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        raise sl.UserError("needs fontTools (pip install fonttools)")
    ok, fam, detail = font_info(a.font)
    if not ok: raise sl.UserError(detail)
    f = TTFont(a.font); cmap = f.getBestCmap(); hm = f["hmtx"]; upm = f["head"].unitsPerEm
    missing = [ch for ch in a.text if ord(ch) not in cmap]
    adv = sum(hm[cmap[ord(ch)]][0] for ch in a.text if ord(ch) in cmap)
    print(json.dumps({"font": fam, "text": a.text, "size_px": a.size, "expected_width_px": round(adv / upm * a.size, 1),
                      "missing_glyphs": missing, "note": "compare with the text's measured width in a still of the render; "
                      "> 3 % off = a fallback font or a different weight is being drawn (kerning ignored)"}, ensure_ascii=False, indent=1))
    return 0 if not missing else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find"); f.add_argument("query"); f.add_argument("--limit", type=int, default=8)
    f.add_argument("--weight", type=int); f.add_argument("--italic", action="store_true"); f.add_argument("--json", action="store_true")
    g = sub.add_parser("get"); g.add_argument("family"); g.add_argument("--project", required=True); g.add_argument("--weights")
    g.add_argument("--italic", action="store_true"); g.add_argument("--subsets", default="latin,latin-ext"); g.add_argument("--force", action="store_true")
    c = sub.add_parser("check"); c.add_argument("path"); c.add_argument("--client", action="store_true", help="client work: refuse owner-only / personal-use fonts")
    w = sub.add_parser("width"); w.add_argument("font"); w.add_argument("text"); w.add_argument("--size", type=float, default=72)
    a = ap.parse_args()
    return {"find": cmd_find, "get": cmd_get, "check": cmd_check, "width": cmd_width}[a.cmd](a)


if __name__ == "__main__":
    sl.run_cli(main)
