#!/usr/bin/env python3
"""Design board: one self-contained HTML page from a style data object, for the user to approve before building.

  python3 board.py <style.json> <out.html> [--library <dir>] [--force] [--screenshot board.png]
  python3 board.py <style_A.json> <compare.html> --compare <style_B.json>   A/B side by side, same key scene, one clock

The page works offline (fonts embedded as data URLs, no network) and shows:
  concept + format · palette with WCAG contrast matrix and warnings · every font rendered in itself (missing font
  files are marked, never silently replaced) · live loops of the chosen library transitions, played from their
  measured data with the same curve code as the renderers (velocity profile per phase underneath) · timing table ·
  sound cue table · do / don't drawn from the library's negative cases that match the job · platform safe-zone frame.
  One clock drives every animation: play/pause, speed 1 / 0.5 / 0.25, scrub slider, keys space and arrow left/right.

style.json (paths relative to the file):
{
  "title": "...", "concept": "...",
  "format": {"width": 1080, "height": 1920, "fps": 60, "platform": "reels"},
  "palette": [{"name": "Ink", "hex": "#111317", "role": "background|text|accent"}],
  "fonts": [{"role": "display", "family": "Display", "file": "fonts/Display.woff2", "weight": 800, "sample": "..."}],
  "script_line": "a line from the script, used as font sample",
  "key_scene": {"headline": "the hook line", "sub": "optional second line"},   drawn in the style's display font + colours
  "transitions": ["<library transition id>", ...],
  "timing": [{"t_s": 0.0, "beat": "hook", "what": "...", "transition": "<id>"}]   or   "beats": "beats.json",
  "sound": [{"t_s": 1.4, "cue": "swipe", "kind": "whoosh", "gain_db": -17, "offset_s": 0.2, "file": "..."}],
  "negatives": {"categories": ["transition", "smoothness"], "ids": ["..."]}
}
Exit: 0 ok · 2 bad input (nothing written).
"""
import argparse, base64, html, json, os, pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent
DEFAULT_LIB = os.environ.get("DIRECTOR_LIBRARY") or str(SKILL / "library")
JS_DIR = SKILL / "templates" / "html-starter" / "lib"
ZONES = json.loads((SKILL / "reference" / "safezones.json").read_text())

FAMILY_CATEGORIES = {
    "swipe": ["transition", "smoothness"], "push": ["transition", "smoothness"], "whip": ["transition", "camera"],
    "zoom-through": ["transition", "zoom"], "punch-zoom": ["zoom", "camera"], "camera-move": ["camera", "zoom"],
    "morph": ["transition", "curve", "overshoot"], "mask-reveal": ["transition", "curve"], "land": ["overshoot", "curve"],
    "pop-in": ["overshoot", "curve"], "text-reveal": ["typography", "caption"], "exit": ["transition"], "light-burst": ["color"],
}
FONT_MIME = {".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf"}


def die(msg):
    print(f"board.py: {msg}", file=sys.stderr); sys.exit(2)


def rel_lum(hexc):
    h = hexc.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = rel_lum(a), rel_lum(b); hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def valid_hex(h):
    h = str(h).lstrip("#")
    return len(h) in (3, 6) and all(c in "0123456789abcdefABCDEF" for c in h)


def load_style(path):
    try: st = json.loads(path.read_text())
    except Exception as e: die(f"{path} is not valid JSON: {e}")
    if not isinstance(st, dict): die("style.json must be an object")
    for c in st.get("palette", []):
        if not valid_hex(c.get("hex", "")): die(f"palette entry {c} has no valid hex colour")
    return st


def library_transitions(lib, ids):
    out, problems = [], []
    tdir = pathlib.Path(lib) / "transitions"
    for tid in ids:
        p = tdir / f"{tid}.json"
        if not p.exists():
            problems.append(f"transition `{tid}` is not in the library"); out.append({"id": tid, "missing": True}); continue
        j = json.loads(p.read_text())
        if not j.get("shareable", False): problems.append(f"transition `{tid}` is not shareable (private library entry)")
        if j.get("verdict") not in ("approved", "rebuilt"): problems.append(f"transition `{tid}` verdict is {j.get('verdict')} (not approved or rebuilt)")
        keep = {k: j.get(k) for k in ("id", "name", "family", "summary", "duration_s", "phases", "overlap_s", "motion_blur", "sfx", "verdict", "rules", "overshoot")}
        out.append(keep)
    return out, problems


def matching_negatives(lib, st, trans):
    neg = st.get("negatives") or {}
    cats = set(neg.get("categories") or [])
    for t in trans:
        cats |= set(FAMILY_CATEGORIES.get(t.get("family") or "", []))
    cats |= {"safe-zone"}
    ids = set(neg.get("ids") or [])
    out = []
    for p in sorted((pathlib.Path(lib) / "negatives").glob("*/case.json")):
        try: j = json.loads(p.read_text())
        except Exception: continue
        if not j.get("shareable", True): continue
        if j["id"] in ids or j.get("category") in cats:
            crit = "; ".join(f"{m.get('metric')}: bad {m.get('bad')}, good {m.get('good')}" for m in (j.get("measurable") or [])[:2])
            out.append({"id": j["id"], "category": j.get("category"), "dont": j.get("symptom") or j.get("quote") or "", "do": j.get("rule", ""), "measure": crit})
    out.sort(key=lambda x: (x["id"] not in ids, x["category"], x["id"]))
    return out[:14]


def embed_fonts(st, base, prefix="board"):
    faces, rows = [], []
    for f in st.get("fonts", []):
        fam = f.get("family") or "unnamed"
        file = f.get("file")
        status, css_family = "system", fam
        if file:
            p = (base / file).resolve()
            if p.is_file() and p.suffix.lower() in FONT_MIME:
                data = base64.b64encode(p.read_bytes()).decode()
                faces.append(f"@font-face{{font-family:'{prefix}-{len(faces)}';src:url(data:{FONT_MIME[p.suffix.lower()]};base64,{data});"
                             f"font-weight:{f.get('weight', 'normal')};font-style:{f.get('style', 'normal')};}}")
                css_family = f"{prefix}-{len(faces) - 1}"; status = "embedded"
            else:
                status = "missing"
        rows.append({**f, "status": status, "css_family": css_family})
    return "\n".join(faces), rows


def read_timing(st, base):
    if st.get("timing"): return st["timing"]
    if st.get("beats"):
        p = (base / st["beats"]).resolve()
        if not p.exists(): return [{"t_s": "", "beat": f"beats file missing: {st['beats']}", "what": "", "transition": ""}]
        j = json.loads(p.read_text())
        lst = j if isinstance(j, list) else j.get("beats", [])
        fps = (None if isinstance(j, list) else j.get("fps")) or 60
        return [{"t_s": b.get("t_s", (b.get("frame") or 0) / fps), "beat": b.get("id", ""), "what": b.get("what", ""), "transition": b.get("transition", "")} for b in lst]
    return []


def esc(x): return html.escape(str(x if x is not None else ""))


def zone_for(fmt):
    """Safe zones of the platform; unknown platform → none for landscape, reels for portrait."""
    fmt = fmt or {}; P = ZONES["platforms"]
    if fmt.get("platform") in P: return P[fmt["platform"]]
    return P["none"] if int(fmt.get("width", 1080)) > int(fmt.get("height", 1920)) else P["reels"]


def key_config(st, fonts, colors, zone, cid, spec):
    """Animation entry for a key scene canvas: the style's first transition between its hook frame (A) and next frame (B)."""
    ks = st.get("key_scene") or {}
    head = ks.get("headline") or st.get("script_line") or st.get("title") or "Key scene"
    disp = next((f for f in fonts if f.get("role") == "display"), fonts[0] if fonts else None)
    font = {"css": disp["css_family"], "weight": disp.get("weight", 800), "style": disp.get("style", "normal")} if disp else None
    fmt = st.get("format") or {}
    return {"id": cid, "spec": spec, "col": colors, "font": font, "headline": head, "sub": ks.get("sub") or "",
            "fw": int(fmt.get("width", 1080)), "fh": int(fmt.get("height", 1920)),
            "zone": {k: zone.get(k, 0) for k in ("top", "bottom", "left", "right")}, "zonesOn": False,
            # layout read back from Figma (figma_board.py merge): drawn at its exact frame coordinates instead of the sketch
            "layA": [e for e in st.get("layout") or [] if str(e.get("frame", "")).endswith("hook")],
            "layB": [e for e in st.get("layout") or [] if str(e.get("frame", "")).endswith("next")]}


def dims(st, short_side):
    """Canvas size in the video's aspect ratio with the given short side."""
    fmt = st.get("format") or {}; fw, fh = int(fmt.get("width", 1080)), int(fmt.get("height", 1920))
    return (short_side, round(short_side * fh / fw)) if fh >= fw else (round(short_side * fw / fh), short_side)


def still_imgs(st, base):
    """Rendered stills of the key scene from the real engine (key_scene.stills: [paths]) — the canvas only sketches it."""
    out = []
    for f in (st.get("key_scene") or {}).get("stills") or []:
        p = (base / f).resolve()
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else f"image/{p.suffix.lower()[1:]}"
            out.append(f"<img src='data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}' style='width:100%;border-radius:10px;margin-top:10px;display:block'>")
        else:
            out.append(f"<p class='bad'>still missing: {esc(f)}</p>")
    return "".join(out)


def key_canvas(cfg, cid, long_side=576, style=""):
    """Canvas in the video's own aspect ratio (9:16, 16:9, 1:1 …)."""
    fw, fh = cfg["fw"], cfg["fh"]
    w, h = (round(long_side * fw / fh), long_side) if fh >= fw else (long_side * 4 // 3, round(long_side * 4 // 3 * fh / fw))
    return f"<canvas id='{cid}' width='{w}' height='{h}' style='width:100%;max-width:{w}px;{style}'></canvas>"


def style_colors(pal):
    bgs = [c for c in pal if c.get("role") == "background"] or pal[:1]
    fgs = [c for c in pal if c.get("role") in ("text", "accent")] or pal[1:]
    c = {"a": bgs[0]["hex"] if bgs else "#111317", "b": (bgs[1]["hex"] if len(bgs) > 1 else (fgs[-1]["hex"] if fgs else "#f4f1ea")),
         "accent": next((c["hex"] for c in pal if c.get("role") == "accent"), "#ff4d2e")}
    texts = [x["hex"] for x in pal if x.get("role") == "text"] or [x["hex"] for x in fgs] or ["#ffffff", "#111317"]
    c["ink"] = max(texts, key=lambda h: ratio(h, c["a"]))     # best readable text colour on each background
    c["inkB"] = max(texts + ["#ffffff", "#111317"], key=lambda h: ratio(h, c["b"]))
    return c


def build(st, base, lib):
    trans, problems = library_transitions(lib, st.get("transitions", []))
    negs = matching_negatives(lib, st, [t for t in trans if not t.get("missing")])
    face_css, fonts = embed_fonts(st, base)
    pal = st.get("palette", [])
    bgs = [c for c in pal if c.get("role") == "background"] or pal[:1]
    fgs = [c for c in pal if c.get("role") in ("text", "accent")] or pal[1:]
    # contrast matrix + warnings
    warn = list(problems)
    mat = ["<table class='mat'><tr><th></th>" + "".join(f"<th><span class='chip' style='background:{esc(b['hex'])}'></span>{esc(b.get('name'))}</th>" for b in bgs) + "</tr>"]
    for f in fgs:
        cells = []
        for b in bgs:
            r = ratio(f["hex"], b["hex"])
            lvl = "AAA" if r >= 7 else "AA" if r >= 4.5 else "AA large" if r >= 3 else "fail"
            if lvl == "fail" and f.get("role") == "text": warn.append(f"text colour {f.get('name')} on {b.get('name')}: {r:.2f}:1 is below 3:1")
            elif lvl == "AA large" and f.get("role") == "text": warn.append(f"text colour {f.get('name')} on {b.get('name')}: {r:.2f}:1 only for large bold text")
            cells.append(f"<td class='lv-{lvl.replace(' ', '-')}' style='background:{esc(b['hex'])};color:{esc(f['hex'])}'>Aa <b>{r:.2f}</b><small>{lvl}</small></td>")
        mat.append(f"<tr><th>{esc(f.get('name'))} <small>{esc(f.get('role'))}</small></th>{''.join(cells)}</tr>")
    mat.append("</table>")
    for f in fonts:
        if f["status"] == "missing": warn.append(f"font file missing for {f.get('family')} ({f.get('file')}) — the board shows a fallback, the render would too")
    fmt = st.get("format", {})
    plat = fmt.get("platform", "reels"); z = zone_for(fmt)
    sample = st.get("script_line") or "The quick brown fox jumps over the lazy dog"
    js_curves = (JS_DIR / "curves.js").read_text(); js_trans = (JS_DIR / "transition.js").read_text()
    colors = style_colors(pal)
    first = next((t for t in trans if not t.get("missing")), None)
    anims = [key_config(st, fonts, colors, z, "key0", first)] if first else []
    anims += [{"id": f"tx{i}", "spark": f"sp{i}", "spec": t, "col": colors} for i, t in enumerate(trans) if not t.get("missing")]
    timing = read_timing(st, base)
    E = []
    E.append(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(st.get('title') or 'Design board')}</title><style>{face_css}
:root{{--bg:#f6f5f2;--card:#fff;--ink:#16171a;--mut:#6b6f76;--line:#e3e1dc;--bad:#c62828;--warn:#b26a00;--ok:#2e7d32}}
@media (prefers-color-scheme:dark){{:root{{--bg:#121315;--card:#1b1c1f;--ink:#ececec;--mut:#9aa0a6;--line:#2c2e33}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:28px 16px 80px}}h1{{font-size:30px;margin:0 0 6px}}h2{{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--mut);margin:36px 0 12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}}.grid{{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}}
.chips span{{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:2px 10px;margin:0 6px 6px 0;font-size:13px}}
.sw{{height:88px;border-radius:10px;border:1px solid var(--line)}}.chip{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px;border:1px solid #8884}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}}
.mat td{{font-size:20px;border:2px solid var(--card)}}.mat td small{{display:block;font-size:11px;opacity:.85}}.mat td.lv-fail{{outline:3px solid var(--bad);outline-offset:-3px}}
.warn li{{color:var(--warn)}}.bad{{color:var(--bad);font-weight:600}}.ok{{color:var(--ok)}}.mut{{color:var(--mut)}}
.font-row{{padding:14px 0;border-bottom:1px solid var(--line)}}.font-row .s{{font-size:44px;line-height:1.1;overflow-wrap:anywhere}}.font-row.missing .s{{outline:2px dashed var(--bad);outline-offset:4px}}
canvas{{width:100%;height:auto;border-radius:10px;display:block;background:#000}}.spark{{background:transparent;border-radius:0;margin-top:8px}}
.badge{{font-size:11px;border-radius:6px;padding:1px 6px;border:1px solid currentColor}}.dd{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.dd div{{padding:10px 12px;border-radius:10px}}.dont{{background:#c6282814}}.do{{background:#2e7d3214}}code{{font-size:12.5px}}
.frame{{position:relative;width:216px;aspect-ratio:9/16;border-radius:12px;overflow:hidden;background:{esc(colors['a'])}}}.frame i{{position:absolute;background:#ff005044}}
@media (max-width:640px){{.dd{{grid-template-columns:1fr}}.font-row .s{{font-size:32px}}}}
{CONTROLS_CSS}
</style></head><body><main>""")
    E.append(f"<h1>{esc(st.get('title') or 'Design board')}</h1><p>{esc(st.get('concept') or '')}</p>")
    E.append("<div class='chips'>" + "".join(f"<span>{esc(k)}: {esc(v)}</span>" for k, v in fmt.items()) + "</div>")
    E.append(CONTROLS)
    if warn: E.append("<h2>Warnings</h2><div class='card'><ul class='warn'>" + "".join(f"<li>{esc(w)}</li>" for w in warn) + "</ul></div>")
    if first:
        E.append(f"<h2>Key scene · {esc(first.get('name') or first['id'])}</h2><div class='card' style='display:flex;gap:18px;flex-wrap:wrap;align-items:flex-start'>"
                 f"<div style='flex:1;min-width:260px;max-width:640px'>{key_canvas(anims[0], 'key0', 480)}{still_imgs(st, base)}</div><p class='mut' style='max-width:520px'>The hook line in the display font and "
                 f"palette, leaving through the first chosen transition into the next frame. Tick <b>safe zones</b> to check the text stays clear.</p></div>")
    E.append("<h2>Palette</h2><div class='grid'>" + "".join(
        f"<div class='card'><div class='sw' style='background:{esc(c['hex'])}'></div><b>{esc(c.get('name'))}</b> <code>{esc(c['hex'])}</code><br><span class='mut'>{esc(c.get('role'))}</span></div>" for c in pal) + "</div>")
    E.append("<h2>Contrast (WCAG 2.x, text/accent on background)</h2><div class='card' style='overflow-x:auto'>" + "".join(mat) +
             "<p class='mut'>4.5:1 normal text (AA), 3:1 large bold text, 7:1 AAA. Captions on footage: check again on the real frames with qa.py --captions.</p></div>")
    E.append("<h2>Fonts</h2><div class='card'>")
    for f in fonts:
        stt = {"embedded": "<span class='ok'>file embedded</span>", "missing": f"<span class='bad'>FILE MISSING: {esc(f.get('file'))} — shown in fallback</span>",
               "system": "<span class='mut'>system font, no file</span>"}[f["status"]]
        E.append(f"<div class='font-row {'missing' if f['status'] == 'missing' else ''}'><div class='mut'>{esc(f.get('role'))} · {esc(f.get('family'))} {esc(f.get('weight', ''))} · {stt}</div>"
                 f"<div class='s' style=\"font-family:'{esc(f['css_family'])}',system-ui;font-weight:{esc(f.get('weight', 'normal'))};font-style:{esc(f.get('style', 'normal'))}\">{esc(f.get('sample') or sample)}</div></div>")
    if not fonts: E.append("<p class='mut'>No fonts listed.</p>")
    E.append("</div>")
    E.append("<h2>Transitions (live, from the library data)</h2><div class='grid'>")
    for i, t in enumerate(trans):
        if t.get("missing"):
            E.append(f"<div class='card'><b class='bad'>{esc(t['id'])}</b><p>not in the library</p></div>"); continue
        roles = sorted({p["role"] for p in t["phases"]})
        partial = [r for r in roles if r not in ("out", "in", "camera")]
        curves = ", ".join(sorted({(p['curve'].get('name') or p['curve']['type']) for p in t['phases']}))
        sfx = ", ".join(f"{s.get('kind')} {s.get('offset_s', 0):+.2f}s" for s in (t.get("sfx") or [])) or "none"
        E.append(f"""<div class='card'><canvas id='tx{i}' width='{dims(st, 270)[0]}' height='{dims(st, 270)[1]}'></canvas><canvas class='spark' id='sp{i}' width='{dims(st, 270)[0]}' height='60'></canvas>
<b>{esc(t.get('name') or t['id'])}</b> <span class='badge'>{esc(t.get('verdict'))}</span><br><code>{esc(t['id'])}</code>
<p class='mut' style='margin:6px 0'>{esc(t.get('family'))} · {t.get('duration_s')} s · overlap {t.get('overlap_s')} s · {esc(curves)} · blur {esc((t.get('motion_blur') or {}).get('type', 'none'))} · SFX {esc(sfx)}</p>
<p style='margin:0'>{esc(t.get('summary') or '')}</p>{('<p class="mut">demo shows only out/in/camera phases; also has ' + esc(', '.join(partial)) + '</p>') if partial else ''}</div>""")
    E.append("</div>")
    if timing:
        E.append("<h2>Timing</h2><div class='card' style='overflow-x:auto'><table><tr><th>t (s)</th><th>beat</th><th>what</th><th>transition</th></tr>" +
                 "".join(f"<tr><td>{esc(r.get('t_s'))}</td><td>{esc(r.get('beat'))}</td><td>{esc(r.get('what'))}</td><td><code>{esc(r.get('transition'))}</code></td></tr>" for r in timing) + "</table></div>")
    snd = st.get("sound") or []
    tx_sfx = [(t["id"], s) for t in trans if not t.get("missing") for s in (t.get("sfx") or [])]
    if snd or tx_sfx:
        E.append("<h2>Sound cues</h2><div class='card' style='overflow-x:auto'><table><tr><th>t (s)</th><th>cue</th><th>kind</th><th>gain</th><th>offset to picture</th><th>file / source</th></tr>")
        E += [f"<tr><td>{esc(s.get('t_s'))}</td><td>{esc(s.get('cue'))}</td><td>{esc(s.get('kind'))}</td><td>{esc(s.get('gain_db', ''))} dB</td><td>{esc(s.get('offset_s', ''))} s</td><td>{esc(s.get('file', ''))}</td></tr>" for s in snd]
        E += [f"<tr class='mut'><td>–</td><td>library: {esc(tid)}</td><td>{esc(s.get('kind'))}</td><td>{esc(s.get('gain_db', ''))} dB</td><td>{esc(s.get('offset_s', ''))} s ({esc(s.get('anchor', 'start'))})</td><td>measured default</td></tr>" for tid, s in tx_sfx]
        E.append("</table><p class='mut'>Negative offset = sound before the picture event. At most ~2 effects per second; one sound per event.</p></div>")
    k = 216 / 1080
    E.append(f"<h2>Safe zones · {esc(plat)} ({esc(z.get('status'))})</h2><div class='card' style='display:flex;gap:18px;flex-wrap:wrap;align-items:flex-start'><div class='frame'>"
             f"<i style='left:0;top:0;width:100%;height:{z['top'] * k:.0f}px'></i><i style='left:0;bottom:0;width:100%;height:{z['bottom'] * k:.0f}px'></i>"
             f"<i style='left:0;top:0;width:{z['left'] * k:.0f}px;height:100%'></i><i style='right:0;top:0;width:{z['right'] * k:.0f}px;height:100%'></i>"
             f"<div style=\"position:absolute;left:{z['left'] * k:.0f}px;right:{z['right'] * k:.0f}px;top:52%;text-align:center;color:{esc(colors['ink'])};font:800 15px '{esc(fonts[0]['css_family'] if fonts else 'system-ui')}',system-ui\">{esc(' '.join(sample.split()[:3]))}</div></div>"
             f"<p class='mut' style='max-width:520px'>Readable text and graphics stay outside the pink areas (top {z['top']} px, bottom {z['bottom']} px, right {z['right']} px at 1080x1920). Footage may run underneath.</p></div>")
    if negs:
        E.append("<h2>Do / don't (from rejected versions in the library)</h2>")
        for n_ in negs:
            E.append(f"<div class='card' style='margin-bottom:10px'><div class='mut'><code>{esc(n_['id'])}</code> · {esc(n_['category'])}</div><div class='dd'>"
                     f"<div class='dont'><b>Don't</b><br>{esc(n_['dont'])}</div><div class='do'><b>Do</b><br>{esc(n_['do'])}</div></div>"
                     + (f"<div class='mut' style='margin-top:6px;font-size:13px'>measured by: {esc(n_['measure'])}</div>" if n_['measure'] else "") + "</div>")
    E.append(f"<p class='mut' style='margin-top:40px'>Generated by director board.py from {esc(base.name)} · works offline · approve, or say what to change.</p></main>")
    E.append("<script>" + js_curves + "\n" + js_trans + "\n</script>")
    E.append("<script>\nconst ANIMS=" + json.dumps(anims) + ";\n" + BOARD_JS + "</script></body></html>")
    return "\n".join(E), warn, trans, negs, fonts


def build_compare(sides, lib):
    """A/B page: both looks on one clock, same key scene, rows side by side. sides = [(label, style, base), ...]."""
    cols, all_warn, anims, faces = [], [], [], []
    for n, (lab, st, base) in enumerate(sides):
        trans, problems = library_transitions(lib, st.get("transitions", []))
        face_css, fonts = embed_fonts(st, base, prefix=f"board{lab}")
        faces.append(face_css)
        pal = st.get("palette", []); colors = style_colors(pal)
        z = zone_for(st.get("format"))
        first = next((t for t in trans if not t.get("missing")), None)
        if first: anims.append(key_config(st, fonts, colors, z, f"key{lab}", first))
        for i, t in enumerate(trans):
            if not t.get("missing"): anims.append({"id": f"tx{lab}{i}", "spec": t, "col": colors})
        warn = list(problems)
        bgs = [c for c in pal if c.get("role") == "background"] or pal[:1]
        texts = [c for c in pal if c.get("role") == "text"]
        # per background the best text colour must stay readable (the pair a designer would actually use)
        worst = min((max(ratio(f["hex"], b["hex"]) for f in texts) for b in bgs), default=None) if texts else None
        if worst is not None and worst < 3: warn.append(f"a background has no text colour above 3:1 (best {worst:.2f}:1)")
        for f in fonts:
            if f["status"] == "missing": warn.append(f"font file missing for {f.get('family')} ({f.get('file')})")
        all_warn += [f"{lab}: {w}" for w in warn]
        cols.append({"lab": lab, "base": base, "dims": dims(st, 150), "st": st, "trans": trans, "fonts": fonts, "pal": pal, "worst": worst, "first": first, "warn": warn})
    E = [f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Design A/B · {esc(sides[0][1].get('title') or '')}</title><style>{''.join(faces)}
:root{{--bg:#f6f5f2;--card:#fff;--ink:#16171a;--mut:#6b6f76;--line:#e3e1dc;--bad:#c62828;--warn:#b26a00;--ok:#2e7d32}}
@media (prefers-color-scheme:dark){{:root{{--bg:#121315;--card:#1b1c1f;--ink:#ececec;--mut:#9aa0a6;--line:#2c2e33}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:20px 16px 80px}}h1{{font-size:28px;margin:0 0 4px}}h2{{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--mut);margin:30px 0 10px}}
.ab{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}}
.lab{{font-weight:800;font-size:22px}}canvas{{display:block;border-radius:10px;background:#000}}.mut{{color:var(--mut)}}.warn li{{color:var(--warn)}}.bad{{color:var(--bad)}}
.sw{{display:inline-block;width:46px;height:46px;border-radius:9px;border:1px solid var(--line);margin:0 6px 6px 0;vertical-align:top}}
.fs{{font-size:34px;line-height:1.1;overflow-wrap:anywhere}}.mini{{display:flex;gap:10px;flex-wrap:wrap}}.mini div{{width:150px;font-size:12px}}code{{font-size:12px}}
@media (max-width:700px){{.ab{{grid-template-columns:1fr}}}}
{CONTROLS_CSS}
</style></head><body><main><h1>Design A / B</h1><p class='mut'>Same key scene, same clock. Pick one, mix them ("A's palette with B's font"), or say what to change.</p>"""]
    E.append(CONTROLS)
    if all_warn: E.append("<h2>Warnings</h2><div class='card'><ul class='warn'>" + "".join(f"<li>{esc(w)}</li>" for w in all_warn) + "</ul></div>")
    def row(title, fn):
        E.append(f"<h2>{esc(title)}</h2><div class='ab'>" + "".join(f"<div class='card'><div class='lab'>{esc(c['lab'])}</div>{fn(c)}</div>" for c in cols) + "</div>")
    kc = {a_["id"]: a_ for a_ in anims}
    row("Key scene", lambda c: (key_canvas(kc[f"key{c['lab']}"], f"key{c['lab']}", 576) + still_imgs(c["st"], c["base"]) +
                                f"<p class='mut'>{esc(c['st'].get('title') or '')} — {esc(c['st'].get('concept') or '')}</p>") if c["first"] else "<p class='bad'>no usable transition</p>")
    row("Palette", lambda c: "".join(f"<span class='sw' title='{esc(p.get('name'))} {esc(p['hex'])}' style='background:{esc(p['hex'])}'></span>" for p in c["pal"]) +
        "<div class='mut'>" + " · ".join(f"{esc(p.get('name'))} <code>{esc(p['hex'])}</code>" for p in c["pal"]) + "</div>" +
        (f"<div class='mut'>readable text contrast ≥ {c['worst']:.2f}:1</div>" if c["worst"] is not None else ""))
    row("Fonts", lambda c: "".join(f"<div class='mut'>{esc(f.get('role'))} · {esc(f.get('family'))} {esc(f.get('weight', ''))}{' · <b class=bad>FILE MISSING</b>' if f['status'] == 'missing' else ''}</div>"
                                   f"<div class='fs' style=\"font-family:'{esc(f['css_family'])}',system-ui;font-weight:{esc(f.get('weight', 'normal'))};font-style:{esc(f.get('style', 'normal'))}\">{esc(f.get('sample') or c['st'].get('script_line') or 'Aa Bb 123')}</div>" for f in c["fonts"]) or "<p class='mut'>no fonts</p>")
    row("Transitions", lambda c: "<div class='mini'>" + "".join(
        (f"<div style='width:{c['dims'][0]}px'><canvas id='tx{c['lab']}{i}' width='{c['dims'][0]}' height='{c['dims'][1]}'></canvas><b>{esc(t.get('name') or t['id'])}</b><br><span class='mut'>{esc(t.get('family'))} · {t.get('duration_s')} s · {esc(t.get('verdict'))}</span></div>"
         if not t.get("missing") else f"<div class='bad'>{esc(t['id'])}: not in the library</div>") for i, t in enumerate(c["trans"])) + "</div>")
    E.append("<p class='mut' style='margin-top:40px'>Generated by director board.py --compare · works offline.</p></main>")
    E.append("<script>" + (JS_DIR / "curves.js").read_text() + "\n" + (JS_DIR / "transition.js").read_text() + "\n</script>")
    E.append("<script>\nconst ANIMS=" + json.dumps(anims) + ";\n" + BOARD_JS + "</script></body></html>")
    return "\n".join(E), all_warn


BOARD_JS = r"""
// One clock drives every animation (play/pause, speed, scrub). Library transitions are played from their data with the
// same code the renderers use; key scenes are drawn in the style's own font and colours.
(function(){
  const CLK={playing:true,speed:1,t:0,last:performance.now()};
  const hm=/(?:^|[#&])t=([0-9.]+)/.exec(location.hash);if(hm){CLK.t=+hm[1];CLK.playing=false;}   // board.html#t=0.8 = paused at 0.8 s (stills, screenshots)
  const hold=0.6;
  function wrap(ctx,text,maxW){const words=String(text||'').split(/\s+/).filter(Boolean),lines=[];let cur='';
    for(const w of words){const tryL=cur?cur+' '+w:w;if(ctx.measureText(tryL).width>maxW&&cur){lines.push(cur);cur=w;}else cur=tryL;}
    if(cur)lines.push(cur);return lines;}
  function plain(ctx,W,H,bg,fg,label){ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);ctx.fillStyle=fg;ctx.globalAlpha=0.9;
    ctx.fillRect(W*0.18,H*0.40,W*0.64,H*0.16);ctx.globalAlpha=1;ctx.fillStyle=bg;ctx.font='800 '+Math.round(W*0.09)+'px system-ui';
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(label,W/2,H*0.48);}
  function lay(ctx,W,H,a,els,bg){const k=W/(a.fw||1080),f=a.font||{};const fam="'"+(f.css||'system-ui')+"',system-ui";
    ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);
    for(const e of els){ctx.save();ctx.globalAlpha=e.opacity==null?1:e.opacity;const x=(e.x||0)*k,y=(e.y||0)*k,w=(e.w||0)*k,h=(e.h||0)*k;
      ctx.translate(x+w/2,y+h/2);ctx.rotate((e.rotation||0)*Math.PI/180);ctx.translate(-w/2,-h/2);
      if(e.type==='TEXT'){const sz=(e.font_size||48)*k;ctx.font=(f.style||'normal')+' '+(f.weight||800)+' '+sz+'px '+(e.font_family?"'"+e.font_family+"',":'')+fam;
        ctx.fillStyle=e.fill||a.col.ink;ctx.textBaseline='top';ctx.textAlign='left';wrap(ctx,e.text||'',Math.max(w,1)).forEach((l,i)=>ctx.fillText(l,0,i*sz*1.08));}
      else if(e.image){ctx.strokeStyle=a.col.accent;ctx.setLineDash([6,4]);ctx.strokeRect(0,0,w,h);ctx.setLineDash([]);ctx.fillStyle=a.col.accent;
        ctx.font='600 '+Math.max(10,12*k*2)+'px system-ui';ctx.fillText(e.name,6,16);}
      else if(e.name!=='background'){ctx.fillStyle=e.fill||a.col.accent;ctx.fillRect(0,0,w,h);}
      ctx.restore();}}
  function key(ctx,W,H,a,which){const els=which==='A'?a.layA:a.layB;
    if(els&&els.length){const bgE=els.find(e=>e.name==='background');return lay(ctx,W,H,a,els,(bgE&&bgE.fill)||(which==='A'?a.col.a:a.col.b));}
    const c=a.col,f=a.font||{};const fam="'"+(f.css||'system-ui')+"',system-ui";
    const bg=which==='A'?c.a:c.b,ink=which==='A'?c.ink:(c.inkB||c.ink);ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);
    const z=a.zone||{top:0,bottom:0,left:0,right:0},k=W/(a.fw||1080),L=z.left*k+W*0.06,R=W-z.right*k-W*0.06,maxW=R-L;
    let size=Math.round(Math.min(W,H*0.5625)*0.12*(W>H?1.25:1));const fnt=sz=>(f.style||'normal')+' '+(f.weight||800)+' '+sz+'px '+fam;ctx.font=fnt(size);
    let lines=wrap(ctx,which==='A'?a.headline:(a.sub||a.headline),maxW);
    while(lines.length>3&&size>12){size-=2;ctx.font=fnt(size);lines=wrap(ctx,which==='A'?a.headline:(a.sub||a.headline),maxW);}
    ctx.textAlign='left';ctx.textBaseline='alphabetic';ctx.fillStyle=ink;const y0=H*0.5-(lines.length-1)*size*0.55;
    lines.forEach((l,i)=>ctx.fillText(l,L,y0+i*size*1.08));
    ctx.fillStyle=c.accent;ctx.fillRect(L,y0+(lines.length-1)*size*1.08+size*0.32,Math.min(maxW,W*0.28),Math.max(3,size*0.12));
    if(a.zonesOn){ctx.fillStyle='rgba(255,0,80,.22)';ctx.fillRect(0,0,W,z.top*k);ctx.fillRect(0,H-z.bottom*k,W,z.bottom*k);ctx.fillRect(W-z.right*k,0,z.right*k,H);}}
  function spark(cv,spec){const c=cv.getContext('2d'),W=cv.width,H=cv.height;c.clearRect(0,0,W,H);
    const t0=Math.min(0,...spec.phases.map(p=>p.start_s)),t1=Math.max(spec.duration_s,...spec.phases.map(p=>p.start_s+p.dur_s));
    const n=120,cols=['#ff4d2e','#2b8cff','#20b26b','#b44cff'];let k=0;
    for(const ph of spec.phases){for(const prop of Object.keys(ph.props||{})){if(prop==='opacity')continue;
      const v=[];for(let i=0;i<=n;i++){const t=t0+(t1-t0)*i/n;v.push(Transition.phaseValue(ph,prop,t));}
      const d=v.slice(1).map((x,i)=>Math.abs(x-v[i]));const pk=Math.max(...d)||1;c.strokeStyle=cols[k++%4];c.lineWidth=2;c.beginPath();
      d.forEach((x,i)=>{const X=i/(n-1)*W,Y=H-4-x/pk*(H-10);i?c.lineTo(X,Y):c.moveTo(X,Y);});c.stroke();}}
    c.fillStyle='#888';c.font='10px system-ui';c.fillText('speed per phase/prop (normalised)',4,10);}
  const live=[];
  ANIMS.forEach(a=>{const cv=document.getElementById(a.id);if(!cv||!a.spec)return;
    const sp=a.spark&&document.getElementById(a.spark);if(sp)spark(sp,a.spec);
    live.push({a,cv,ctx:cv.getContext('2d'),cache:{},loop:a.spec.duration_s+2*hold});});
  const maxLoop=Math.max(1,...live.map(l=>l.loop));
  const tl=document.getElementById('clk-t'),sl=document.getElementById('clk-scrub'),pb=document.getElementById('clk-play');
  function draw(){for(const l of live){const t=(CLK.t%l.loop)-hold,W=l.cv.width,H=l.cv.height;l.ctx.setTransform(1,0,0,1,0,0);l.ctx.clearRect(0,0,W,H);
      const dA=l.a.headline?c=>key(c,W,H,l.a,'A'):c=>plain(c,W,H,l.a.col.a,l.a.col.ink,'A');
      const dB=l.a.headline?c=>key(c,W,H,l.a,'B'):c=>plain(c,W,H,l.a.col.b,l.a.col.accent,'B');
      Transition.drawCanvas(l.ctx,l.a.spec,t,dA,dB,{fps:60,width:W,height:H,cache:l.cache});}
    if(tl)tl.textContent=(CLK.t%maxLoop).toFixed(2)+' s';if(sl&&!sl.matches(':active'))sl.value=String((CLK.t%maxLoop)/maxLoop);}
  function tick(now){const dt=Math.min(0.1,(now-CLK.last)/1000);CLK.last=now;if(CLK.playing)CLK.t+=dt*CLK.speed;draw();requestAnimationFrame(tick);}
  function setPlay(p){CLK.playing=p;if(pb)pb.textContent=p?'Pause':'Play';}
  setPlay(CLK.playing);
  if(pb)pb.onclick=()=>setPlay(!CLK.playing);
  document.querySelectorAll('[data-speed]').forEach(b=>b.onclick=()=>{CLK.speed=+b.dataset.speed;
    document.querySelectorAll('[data-speed]').forEach(x=>x.classList.toggle('on',x===b));});
  if(sl)sl.oninput=()=>{setPlay(false);CLK.t=+sl.value*maxLoop;};
  const zt=document.getElementById('clk-zones');if(zt)zt.onchange=()=>ANIMS.forEach(a=>a.zonesOn=zt.checked);
  document.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT'&&e.target.type!=='range')return;
    if(e.code==='Space'){e.preventDefault();setPlay(!CLK.playing);}
    if(e.code==='ArrowRight'||e.code==='ArrowLeft'){setPlay(false);CLK.t=Math.max(0,CLK.t+(e.code==='ArrowRight'?1:-1)/60);}});
  (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(()=>requestAnimationFrame(t=>{CLK.last=t;tick(t);}));
})();
"""

CONTROLS = ("<div class='clk'><button id='clk-play'>Pause</button><button data-speed='1' class='on'>1×</button><button data-speed='0.5'>0.5×</button>"
            "<button data-speed='0.25'>0.25×</button><input id='clk-scrub' type='range' min='0' max='1' step='0.001' value='0'>"
            "<span id='clk-t' class='mut'>0.00 s</span><label class='mut'><input id='clk-zones' type='checkbox'> safe zones</label>"
            "<span class='mut'>space = play/pause · ←/→ = one frame</span></div>")
CONTROLS_CSS = (".clk{position:sticky;top:0;z-index:5;display:flex;gap:8px;align-items:center;flex-wrap:wrap;background:var(--bg);padding:10px 0;border-bottom:1px solid var(--line)}"
                ".clk button{font:inherit;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:4px 10px;cursor:pointer}"
                ".clk button.on{border-color:var(--ink)}.clk input[type=range]{flex:1;min-width:160px}")



def find_chrome():
    for p in [os.environ.get("CHROME_PATH"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge", shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chromium-browser") or ""]:
        if p and os.path.isfile(p): return p
    return None


def main():
    ap = argparse.ArgumentParser(description="Self-contained HTML design board from a style JSON (see module doc).",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("style"); ap.add_argument("out")
    ap.add_argument("--library", default=DEFAULT_LIB)
    ap.add_argument("--force", action="store_true", help="overwrite an existing out file")
    ap.add_argument("--screenshot", help="also save a PNG screenshot (needs a local Chrome/Chromium/Edge)")
    ap.add_argument("--compare", metavar="STYLE_B", help="second style JSON: build one A/B page instead of a single board")
    a = ap.parse_args()
    sp, op = pathlib.Path(a.style).resolve(), pathlib.Path(a.out).resolve()
    if not sp.is_file(): die(f"style file not found: {sp}")
    if op.exists() and not a.force: die(f"{op} exists; pass --force to overwrite")
    if not op.parent.is_dir(): die(f"output folder does not exist: {op.parent}")
    if not (pathlib.Path(a.library) / "transitions").is_dir(): die(f"library not found at {a.library} (set --library or $DIRECTOR_LIBRARY)")
    if a.screenshot and pathlib.Path(a.screenshot).exists() and not a.force: die(f"{a.screenshot} exists; pass --force")
    st = load_style(sp)
    if a.compare:
        bp = pathlib.Path(a.compare).resolve()
        if not bp.is_file(): die(f"style file not found: {bp}")
        page, warn = build_compare([("A", st, sp.parent), ("B", load_style(bp), bp.parent)], a.library)
        tmp = op.with_name(f".{op.name}.partial"); tmp.write_text(page); tmp.replace(op)
        print(f"compare board -> {op}  ({len(page) // 1024} KB)")
    else:
        page, warn, trans, negs, fonts = build(st, sp.parent, a.library)
        tmp = op.with_name(f".{op.name}.partial"); tmp.write_text(page); tmp.replace(op)
        print(f"board -> {op}  ({len(page) // 1024} KB, {len(trans)} transitions, {len(negs)} do/don't, {sum(f['status'] == 'embedded' for f in fonts)} fonts embedded)")
    for w in warn: print(f"  WARN {w}")
    if a.screenshot:
        ch = find_chrome()
        if not ch: print("  screenshot skipped: no Chrome/Chromium/Edge found (set CHROME_PATH)")
        else:
            r = subprocess.run([ch, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={pathlib.Path(a.screenshot).resolve()}",
                                "--window-size=1240,3400", "--virtual-time-budget=1500", op.as_uri()], capture_output=True, text=True, timeout=120)
            print(f"  screenshot -> {a.screenshot}" if pathlib.Path(a.screenshot).exists() else f"  screenshot failed: {r.stderr.strip()[-200:]}")


if __name__ == "__main__":
    main()
