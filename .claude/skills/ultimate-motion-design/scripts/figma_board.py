#!/usr/bin/env python3
"""Figma hand-off for the design board (optional; the HTML board from board.py stays the source of truth).

  python3 figma_board.py spec <style_A.json> [--compare <style_B.json>] --out <figma_spec.json> [--force]
  python3 figma_board.py merge <style.json> <figma_tokens.json> --out <style_figma.json> [--force]

spec   Writes a neutral build spec the agent turns into a Figma file with the Figma MCP tools (see
       reference/figma-board.md): one variable collection per look (colours by role), text styles per font role, and
       per look a 1080x1920 key-scene frame (hook frame + next frame) with a hidden safe-zone layer and an annotation card
       per transition (id, family, duration, curve — Figma cannot play the measured curves, the HTML board does).
       Nothing is sent anywhere by this script.
merge  Reads what the user changed in Figma, written by the agent as figma_tokens.json:
         {"palette": [{"name": "Ink", "hex": "#111317"}], "fonts": [{"role": "display", "family": "...", "weight": 800}],
          "key_scene": {"headline": "...", "sub": "..."},
          "layout": [{"frame": "A · key scene · hook", "name": "headline", "type": "TEXT", "x": 86, "y": 820, "w": 908,
                      "h": 280, "rotation": 0, "opacity": 1, "fill": "#ffffff", "text": "...", "font_size": 96}, ...]}
       ("layout" = every visible layer of every board frame, read from Figma: position/size/rotation/colour/text — so
       elements the user moved, resized, recoloured, added or deleted are built exactly that way)
       and writes a NEW style JSON with those values plus a printed diff. It never touches the original style file and
       never locks anything: show the diff, get the user's yes, then `project.py lock-style`.
Exit: 0 ok · 2 bad input (nothing written).
"""
import argparse, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
ZONES = json.loads((HERE.parent / "reference" / "safezones.json").read_text())


def die(msg):
    print(f"figma_board.py: {msg}", file=sys.stderr); sys.exit(2)


def load(p):
    p = pathlib.Path(p)
    if not p.is_file(): die(f"not found: {p}")
    try: return json.loads(p.read_text())
    except Exception as e: die(f"{p} is not valid JSON: {e}")


def write(path, data, force):
    path = pathlib.Path(path).resolve()
    if path.exists() and not force: die(f"{path} exists; pass --force")
    if not path.parent.is_dir(): die(f"folder does not exist: {path.parent}")
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n"); return path


def look_spec(label, st, lib):
    fmt = st.get("format") or {}
    W, H = int(fmt.get("width", 1080)), int(fmt.get("height", 1920))
    z = ZONES["platforms"].get(fmt.get("platform", "reels"), ZONES["platforms"]["reels"])
    ks = st.get("key_scene") or {}
    pal = st.get("palette") or []
    role = lambda r: [c for c in pal if c.get("role") == r]
    bgs = role("background") or pal[:1]
    trans = []
    for tid in st.get("transitions") or []:
        p = pathlib.Path(lib) / "transitions" / f"{tid}.json"
        if p.exists():
            j = json.loads(p.read_text())
            curves = sorted({(ph.get("curve") or {}).get("name") or (ph.get("curve") or {}).get("type", "") for ph in j.get("phases", [])})
            trans.append({"id": tid, "name": j.get("name"), "family": j.get("family"), "duration_s": j.get("duration_s"),
                          "curves": curves, "verdict": j.get("verdict"), "summary": (j.get("summary") or "")[:240]})
        else:
            trans.append({"id": tid, "missing": True})
    disp = next((f for f in st.get("fonts") or [] if f.get("role") == "display"), (st.get("fonts") or [None])[0])
    return {
        "label": label, "title": st.get("title"), "concept": st.get("concept"),
        "variables": {"collection": f"director/{label}", "colors": [{"name": f"{c.get('role', 'color')}/{c.get('name')}", "hex": c["hex"]} for c in pal]},
        "text_styles": [{"name": f"{label}/{f.get('role')}", "family": f.get("family"), "weight": f.get("weight", 400),
                         "style": f.get("style", "normal"), "file": f.get("file"), "note": "install the file in Figma, otherwise Figma substitutes"} for f in st.get("fonts") or []],
        "frames": [
            {"name": f"{label} · key scene · hook", "w": W, "h": H, "fill": bgs[0]["hex"] if bgs else "#111317",
             "layer_names": {"background": "background", "text": "headline"},
             "text": {"value": ks.get("headline") or st.get("script_line") or "", "style": f"{label}/{(disp or {}).get('role', 'display')}",
                      "box": {"x": z["left"] + int(W * 0.06), "w": W - z["left"] - z["right"] - int(W * 0.12), "center_y": H // 2}}},
            {"name": f"{label} · key scene · next", "w": W, "h": H, "fill": (bgs[1] if len(bgs) > 1 else bgs[0])["hex"] if bgs else "#f4f1ea",
             "layer_names": {"background": "background", "text": "sub"},
             "text": {"value": ks.get("sub") or ks.get("headline") or "", "style": f"{label}/{(disp or {}).get('role', 'display')}"}},
        ],
        "safe_zone_layer": {"name": "safe zones (hidden)", "visible": False, "top": z["top"], "bottom": z["bottom"], "left": z["left"], "right": z["right"]},
        "transition_cards": trans,
    }


def cmd_spec(a):
    sides = [("A", load(a.style))] + ([("B", load(a.compare))] if a.compare else [])
    spec = {"schema": "director.figma-board/1", "file_name": f"Design board · {sides[0][1].get('title') or 'project'}",
            "html_board_is_source_of_truth": True, "looks": [look_spec(l, s, a.library) for l, s in sides],
            "layer_naming": "give every layer a short lowercase role name (headline, sub, logo, product, caption, cta, shape-1 ...): read-back matches layers by frame + name",
            "read_back": "after the user edits: write figma_tokens.json (palette name+hex, fonts role+family+weight, key_scene, layout = every visible layer per frame with x/y/w/h/rotation/opacity/fill/text/font_size) and run `figma_board.py merge`"}
    out = write(a.out, spec, a.force)
    print(f"figma spec -> {out}  ({len(spec['looks'])} look(s)); build it with the Figma tools (reference/figma-board.md)")


def cmd_merge(a):
    st, tok = load(a.style), load(a.tokens)
    new, diff = json.loads(json.dumps(st)), []
    by_name = {c.get("name"): c for c in new.get("palette") or []}
    for c in tok.get("palette") or []:
        nm, hx = c.get("name"), c.get("hex")
        if not nm or not hx: continue
        if nm in by_name:
            if by_name[nm]["hex"].lower() != hx.lower(): diff.append(f"palette {nm}: {by_name[nm]['hex']} -> {hx}"); by_name[nm]["hex"] = hx
        else:
            new.setdefault("palette", []).append({"name": nm, "hex": hx, "role": c.get("role", "accent")}); diff.append(f"palette + {nm} {hx}")
    by_role = {f.get("role"): f for f in new.get("fonts") or []}
    for f in tok.get("fonts") or []:
        cur = by_role.get(f.get("role"))
        if not cur: continue
        for k in ("family", "weight", "style"):
            if k in f and f[k] != cur.get(k):
                diff.append(f"font {f['role']} {k}: {cur.get(k)} -> {f[k]}"); cur[k] = f[k]
                if k == "family": cur.pop("file", None); diff.append(f"  font {f['role']}: file cleared — point it to the new font file (fonts.py check)")
    for k, v in (tok.get("key_scene") or {}).items():
        if (new.get("key_scene") or {}).get(k) != v:
            diff.append(f"key_scene {k}: {(new.get('key_scene') or {}).get(k)!r} -> {v!r}"); new.setdefault("key_scene", {})[k] = v
    LKEYS = ("type", "x", "y", "w", "h", "rotation", "opacity", "fill", "text", "font_size", "font_family", "image")
    if tok.get("layout") is not None:
        old = {(e.get("frame"), e.get("name")): e for e in new.get("layout") or []}
        lay = []
        for e in tok.get("layout") or []:
            if not e.get("frame") or not e.get("name"): continue
            el = {"frame": e["frame"], "name": e["name"], **{k: e[k] for k in LKEYS if k in e}}
            o = old.pop((e["frame"], e["name"]), None)
            if o is None:
                diff.append(f"layout + {e['frame']} / {e['name']} ({el.get('type', '?')} at {el.get('x')},{el.get('y')} {el.get('w')}x{el.get('h')})")
            else:
                ch = [f"{k} {o.get(k)!r}->{el.get(k)!r}" for k in LKEYS if k in el and o.get(k) != el.get(k)
                      and not (isinstance(el.get(k), (int, float)) and isinstance(o.get(k), (int, float)) and abs(el[k] - o[k]) < 0.5)]
                if ch: diff.append(f"layout ~ {e['frame']} / {e['name']}: " + ", ".join(ch))
            lay.append(el)
        for (fr, nm) in old: diff.append(f"layout - {fr} / {nm} (deleted in Figma)")
        new["layout"] = lay
        if lay: new["layout_source"] = "figma"
    if not diff: print("no changes from Figma"); return
    out = write(a.out, new, a.force)
    print(f"merged style -> {out}"); [print(f"  {d}") for d in diff]
    print("show this diff to the user; only after a yes: board.py on the new file, then project.py lock-style")
    if new.get("layout"):
        print("layout: build every element at these frame coordinates (1080x1920 px); added layers are new elements to build, deleted ones are dropped")


def main():
    import os
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("spec"); s.add_argument("style"); s.add_argument("--compare"); s.add_argument("--out", required=True); s.add_argument("--force", action="store_true")
    s.add_argument("--library", default=os.environ.get("DIRECTOR_LIBRARY") or str(HERE.parent / "library"))
    m = sub.add_parser("merge"); m.add_argument("style"); m.add_argument("tokens"); m.add_argument("--out", required=True); m.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cmd_spec(a) if a.cmd == "spec" else cmd_merge(a)


if __name__ == "__main__":
    main()
