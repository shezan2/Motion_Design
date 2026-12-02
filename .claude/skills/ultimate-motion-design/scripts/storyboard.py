#!/usr/bin/env python3
"""Storyboards: two directions to choose from, then one detailed board, as text or HTML, then an animatic.

  python3 storyboard.py concepts <concepts.json> [--html] [--force]       2 directions -> concepts.md (+ concepts.html)
  python3 storyboard.py from-vo <words.json> <storyboard.json> [--max-scene 3.5] [--pause 0.35] [--format 9:16] [--force]
                                                                          skeleton: one scene per phrase, VO + times filled
  python3 storyboard.py check <storyboard.json> [--words words.json]      every scene complete, timing gapless, transition
                                                                          IDs exist in the library, VO lands in its scene
  python3 storyboard.py render <storyboard.json> [--as text|html|both] [--force]
                                                                          -> storyboard.md and/or storyboard.html (next to it)
  python3 storyboard.py animatic <storyboard.json> <out.mp4> [--audio vo.wav] [--width 540] [--force]
                                                                          one still per scene (its "frame" image, else a card),
                                                                          held for the scene's time, VO underneath

Schemas: reference/storyboard.md. Text or HTML is the user's choice (asked once, stored in the brief).
"""
import argparse, html, json, re, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

SCENE_FIELDS = ["id", "start", "end", "picture", "motion"]          # required per scene
SCENE_SHOULD = ["vo", "onscreen_text", "sound"]                     # warn when missing (may be "" on purpose)
ASPECTS = {"9:16": (9, 16), "16:9": (16, 9), "1:1": (1, 1), "4:5": (4, 5), "4:3": (4, 3)}
CARD_FONTS = ["Helvetica", "Arial", "DejaVuSans", "LiberationSans-Regular", "Segoe UI", "Inter"]


# --------------------------------------------------------------------------- helpers
def esc(s):
    return html.escape(str(s if s is not None else ""))


def fmt_t(t):
    t = float(t)
    return f"{int(t // 60)}:{t % 60:05.2f}" if t >= 60 else f"{t:.2f}s"


def motion_text(m):
    if isinstance(m, str):
        return m
    if not isinstance(m, dict):
        return ""
    parts = []
    for k in ("in", "camera", "during", "out"):
        if m.get(k):
            parts.append(f"{k}: {m[k]}")
    for k in ("curve", "dur_f", "overshoot"):
        if m.get(k) not in (None, ""):
            parts.append(f"{k} {m[k]}")
    return " · ".join(parts)


def listify(v):
    if v in (None, ""):
        return []
    return v if isinstance(v, list) else [v]


def elements_text(els):
    out = []
    for e in listify(els):
        if isinstance(e, dict):
            out.append(" — ".join(str(e[k]) for k in ("what", "where", "size", "note") if e.get(k)))
        else:
            out.append(str(e))
    return out


def transition_ids(m):
    txt = json.dumps(m) if not isinstance(m, str) else m
    return re.findall(r"transition:([A-Za-z0-9][\w.-]*)", txt)


def library_ids():
    lib, _ = config.library_dir()
    if not lib or not (lib / "transitions").is_dir():
        return None
    return {p.stem for p in (lib / "transitions").glob("*.json")}


def out_file(base, suffix, force):
    return config.out_path(Path(base).with_suffix(suffix), force=force)


PAGE_CSS = """
:root{--bg:#f6f5f2;--card:#fff;--ink:#16161a;--mute:#6b6b74;--line:#e2e0da;--acc:#e8361e;--chip:#f0eee8}
@media (prefers-color-scheme:dark){:root{--bg:#121214;--card:#1c1c20;--ink:#ececf0;--mute:#9a9aa6;--line:#2c2c33;--acc:#ff5a3c;--chip:#26262c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Inter","Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:32px 16px 64px}h1{font-size:28px;margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--mute);margin:0 0 24px}.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 24px}
.chip{background:var(--chip);border:1px solid var(--line);border-radius:999px;padding:2px 10px;font-size:13px}
.sw{display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;margin-right:4px;border:1px solid var(--line)}
.bar{display:flex;height:10px;border-radius:6px;overflow:hidden;margin:0 0 28px;border:1px solid var(--line)}
.bar span{display:block;height:100%;border-right:1px solid var(--bg)}
.scene{display:grid;grid-template-columns:minmax(150px,220px) 1fr;gap:20px;background:var(--card);border:1px solid var(--line);
border-radius:14px;padding:16px;margin:0 0 14px}.frame{border-radius:10px;overflow:hidden;background:var(--chip);border:1px solid var(--line);
display:flex;align-items:center;justify-content:center;text-align:center;color:var(--mute);font-size:12px;padding:8px}
.frame img{width:100%;height:100%;object-fit:cover;display:block}.frame.has{padding:0}
.hd{display:flex;gap:10px;align-items:baseline;margin:0 0 8px}.id{font-weight:700;color:var(--acc)}.tm{color:var(--mute);font-variant-numeric:tabular-nums}
.vo{font-size:17px;font-weight:600;margin:0 0 10px}dl{display:grid;grid-template-columns:110px 1fr;gap:4px 12px;margin:0}
dt{color:var(--mute);font-size:13px}dd{margin:0}ul{margin:0;padding-left:18px}
.lists{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:0 0 24px}.box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px}
.box h3{margin:0 0 6px;font-size:14px}.variants{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.var{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}.var h2{margin:0 0 4px;font-size:20px}
.tag{font-weight:700;color:var(--acc);margin-right:6px}.mom{border-top:1px solid var(--line);padding:8px 0}.mom b{font-variant-numeric:tabular-nums}
@media (max-width:760px){.scene{grid-template-columns:1fr}.lists,.variants{grid-template-columns:1fr}.frame{max-width:240px}}
"""


def page(title, body):
    return (f"<!doctype html><html lang=\"de\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,"
            f"initial-scale=1\"><title>{esc(title)}</title><style>{PAGE_CSS}</style></head><body><main>{body}</main></body></html>\n")


# --------------------------------------------------------------------------- concepts (2 directions)
def load_concepts(path):
    d = config.load_json(path, "concepts")
    v = d.get("variants")
    if not isinstance(v, list) or len(v) < 2:
        raise DirectorError(f"{path}: needs \"variants\" with at least 2 directions (A and B)")
    probs = concept_problems(d)
    if probs:
        raise DirectorError(f"{path}: not a worked-out idea yet:\n  " + "\n  ".join(probs))
    return d


IDEA_FIELDS = {  # a direction is an idea, not a feature list (lesson: a list of features gave a templated video)
    "pitch": "2-3 sentences: what the viewer experiences and why it lands",
    "carrier": "the one object / visual metaphor that runs through the whole video and changes (e.g. 'a glass lens that every world is seen through')",
    "arc": "problem -> turn -> resolution in one line each",
    "hook": "what is already in frame 0 and why it stops the scroll",
    "payoff": "the moment everything leads to, and how the carrier lands there",
}


def concept_problems(d):
    out = []
    for i, x in enumerate(d.get("variants") or []):
        vid = x.get("id") or f"#{i + 1}"
        for k in ("id", "title", "moments"):
            if not x.get(k):
                out.append(f"{vid}: missing '{k}'")
        for k, why in IDEA_FIELDS.items():
            if not str(x.get(k) or "").strip():
                out.append(f"{vid}: missing '{k}' — {why}")
            elif k != "pitch" and len(str(x[k]).split()) < 4:
                out.append(f"{vid}: '{k}' is too thin ('{x[k]}') — say what is seen")
        ms = x.get("moments") or []
        if ms and len(ms) < 3:
            out.append(f"{vid}: only {len(ms)} moments — 4-6 covering the whole length")
        worlds = [str(m.get("world") or "").strip().lower() for m in ms]
        if ms and not all(worlds):
            out.append(f"{vid}: every moment needs a 'world' (what fills the frame behind it: place, material, colour)")
        elif len(ms) >= 3 and len(set(worlds)) < 2:
            out.append(f"{vid}: all moments share one world — the picture never changes")
    if len(d.get("variants") or []) >= 2:
        a, b = d["variants"][0], d["variants"][1]
        if str(a.get("carrier", "")).strip().lower() == str(b.get("carrier", "")).strip().lower() and a.get("carrier"):
            out.append("A and B use the same carrier — two directions need two different ideas")
    return out


def concepts_md(d):
    L = [f"# {d.get('title', 'Storyboard')}: 2 Richtungen", ""]
    if d.get("topic"):
        L += [f"Thema: {d['topic']}", ""]
    for v in d["variants"]:
        L += [f"## {v['id']}: {v['title']}", "", v["pitch"], ""]
        for k, lab in (("hook", "Hook"), ("look", "Look"), ("why", "Warum es funktioniert"), ("risk", "Risiko")):
            if v.get(k):
                L.append(f"**{lab}:** {v[k]}  ")
        for k, lab in (("carrier", "Leitobjekt"), ("arc", "Bogen"), ("payoff", "Payoff")):
            if v.get(k):
                L.append(f"**{lab}:** {v[k]}  ")
        L += ["", "| Zeit | Welt | Moment |", "|---|---|---|"]
        for m in v["moments"]:
            L.append(f"| {m.get('t', '')} | {str(m.get('world', '')).replace('|', '/')} | {str(m.get('what', '')).replace('|', '/')} |")
        L.append("")
    L.append("Wähle A, B oder mische (z. B. „A, aber mit dem Ende von B“).")
    return "\n".join(L) + "\n"


def concepts_html(d):
    cards = []
    for v in d["variants"]:
        meta = "".join(f"<p><b>{lab}:</b> {esc(v[k])}</p>" for k, lab in
                       (("carrier", "Leitobjekt"), ("arc", "Bogen"), ("hook", "Hook"), ("payoff", "Payoff"), ("look", "Look"),
                        ("why", "Warum es funktioniert"), ("risk", "Risiko")) if v.get(k))
        moms = "".join(f"<div class=\"mom\"><b>{esc(m.get('t', ''))}</b> · <i>{esc(m.get('world', ''))}</i> · {esc(m.get('what', ''))}</div>" for m in v["moments"])
        cards.append(f"<section class=\"var\"><h2><span class=\"tag\">{esc(v['id'])}</span>{esc(v['title'])}</h2>"
                     f"<p>{esc(v['pitch'])}</p>{meta}{moms}</section>")
    body = (f"<h1>{esc(d.get('title', 'Storyboard'))}</h1><p class=\"sub\">2 Richtungen · {esc(d.get('topic', ''))}</p>"
            f"<div class=\"variants\">{''.join(cards)}</div><p class=\"sub\" style=\"margin-top:20px\">Wähle A, B oder mische.</p>")
    return page(d.get("title", "Storyboard"), body)


def cmd_concepts(a):
    d = load_concepts(a.concepts)
    p = out_file(a.concepts, ".md", a.force)
    config.atomic_write(p, concepts_md(d)); print(f"wrote {p}")
    if a.html:
        h = out_file(a.concepts, ".html", a.force)
        config.atomic_write(h, concepts_html(d)); print(f"wrote {h}")


# --------------------------------------------------------------------------- skeleton from an existing voiceover
def load_words(path):
    d = config.load_json(path, "word timings")
    raw = d.get("words") if isinstance(d, dict) else d
    w = [x for x in (raw or []) if isinstance(x, dict) and x.get("type", "word") == "word" and "start" in x and "end" in x]
    if not w:
        raise DirectorError(f"{path}: expected {{\"words\": [...]}} with start/end per word")
    return [{"text": str(x.get("text", "")).strip(), "start": float(x["start"]), "end": float(x["end"])} for x in w]


def cmd_from_vo(a):
    words = load_words(a.words)
    scenes, cur = [], []
    def flush():
        if cur:
            scenes.append(cur.copy()); cur.clear()
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["start"] - w["end"]) if nxt else 0
        sentence_end = bool(re.search(r"[.!?…]$", w["text"]))
        too_long = (w["end"] - cur[0]["start"]) >= a.max_scene
        comma = bool(re.search(r"[,;:–—]$", w["text"])) and (w["end"] - cur[0]["start"]) >= a.max_scene * 0.5
        if nxt is None or sentence_end or gap >= a.pause or too_long or comma:
            flush()
    out = []
    for k, ws in enumerate(scenes):
        start = 0.0 if k == 0 else round(out[-1]["end"], 3)
        end = round(scenes[k + 1][0]["start"], 3) if k + 1 < len(scenes) else round(ws[-1]["end"] + 0.4, 3)
        out.append({"id": f"S{k + 1:02d}", "start": start, "end": end, "vo": " ".join(w["text"] for w in ws),
                    "vo_words": [round(ws[0]["start"], 3), round(ws[-1]["end"], 3)],
                    "picture": "", "elements": [], "motion": {"in": "", "curve": "", "dur_f": None, "out": ""},
                    "onscreen_text": "", "sound": [], "notes": "", "frame": ""})
    sb = {"schema": "director.storyboard/1", "title": Path(a.storyboard).parent.parent.name or "Storyboard",
          "format": a.format, "fps": 30, "duration_s": out[-1]["end"],
          "voice": {"source": "existing", "words": str(Path(a.words))}, "design": {}, "must": [], "never": [], "scenes": out}
    p = config.out_path(a.storyboard, force=a.force)
    config.atomic_write(p, json.dumps(sb, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {p}: {len(out)} scenes over {out[-1]['end']:.2f}s, one per phrase. Fill picture/motion/onscreen_text/sound.")


# --------------------------------------------------------------------------- check
def load_board(path):
    d = config.load_json(path, "storyboard")
    if not isinstance(d.get("scenes"), list) or not d["scenes"]:
        raise DirectorError(f"{path}: needs \"scenes\" with at least one scene")
    return d


def check_board(d, words=None):
    errs, warns = [], []
    ids = library_ids()
    prev_end = None
    seen = set()
    for i, s in enumerate(d["scenes"]):
        sid = s.get("id") or f"#{i + 1}"
        if sid in seen:
            errs.append(f"{sid}: duplicate id")
        seen.add(sid)
        for k in SCENE_FIELDS:
            if s.get(k) in (None, "", {}, []) or (k == "motion" and isinstance(s.get(k), dict) and not any(s[k].values())):
                errs.append(f"{sid}: '{k}' is empty — a detailed board says exactly what is seen and how it moves")
        for k in SCENE_SHOULD:
            if k not in s:
                warns.append(f"{sid}: no '{k}' field (use \"\" or [] if there is none on purpose)")
        try:
            st, en = float(s["start"]), float(s["end"])
        except (KeyError, TypeError, ValueError):
            continue
        if en <= st:
            errs.append(f"{sid}: end {en} <= start {st}")
        if prev_end is not None and abs(st - prev_end) > 0.01:
            errs.append(f"{sid}: starts at {st:.2f}s but the previous scene ends at {prev_end:.2f}s ({'gap' if st > prev_end else 'overlap'})")
        prev_end = en
        if isinstance(s.get("picture"), str) and 0 < len(s["picture"]) < 25:
            warns.append(f"{sid}: picture is very short ('{s['picture']}') — name elements, position, size, colour")
        for t in transition_ids(s.get("motion", "")):
            if ids is not None and t not in ids:
                errs.append(f"{sid}: transition:{t} is not in the library (look it up or measure and add it)")
        if words:
            inside = [w for w in words if w["start"] >= st - 0.05 and w["end"] <= en + 0.05]
            said = " ".join(w["text"] for w in inside)
            vo = str(s.get("vo", ""))
            if vo and not inside:
                errs.append(f"{sid}: no spoken word falls inside {st:.2f}-{en:.2f}s but vo is '{vo[:40]}'")
            elif vo and norm(said) != norm(vo):
                warns.append(f"{sid}: vo '{vo[:40]}' ≠ words in its window '{said[:40]}'")
    if d.get("duration_s") and prev_end is not None and abs(float(d["duration_s"]) - prev_end) > 0.05:
        warns.append(f"last scene ends at {prev_end:.2f}s, duration_s is {d['duration_s']}")
    text = json.dumps(d["scenes"], ensure_ascii=False).lower()
    for m in listify(d.get("must")):
        key = str(m).split("(")[0].strip().lower()
        if key and key[:18] not in text:
            warns.append(f"must-have not found in any scene: '{m}'")
    if ids is None:
        warns.append("no library found: transition IDs not checked")
    return errs, warns


def norm(t):
    return re.sub(r"[^\w]+", "", str(t).lower())


def cmd_check(a):
    d = load_board(a.storyboard)
    words = load_words(a.words) if a.words else None
    errs, warns = check_board(d, words)
    for e in errs:
        print("FAIL", e)
    for w in warns:
        print("WARN", w)
    print(f"{len(d['scenes'])} scenes, {len(errs)} FAIL, {len(warns)} WARN")
    if errs:
        sys.exit(1)


# --------------------------------------------------------------------------- render text / html
def board_md(d):
    L = [f"# {d.get('title', 'Storyboard')}", ""]
    meta = [f"Format {d.get('format', '')}", f"{d.get('duration_s', '')} s"]
    if d.get("direction"):
        meta.append(f"Richtung {d['direction']}")
    v = d.get("voice") or {}
    if v:
        meta.append(f"Stimme: {v.get('source', '')} {v.get('name', '')}".strip())
    L += [" · ".join(meta), ""]
    des = d.get("design") or {}
    if des:
        if des.get("palette"):
            L.append("**Farben:** " + ", ".join(listify(des["palette"])) + "  ")
        if des.get("fonts"):
            L.append("**Schriften:** " + ", ".join(listify(des["fonts"])) + "  ")
        if des.get("look"):
            L.append(f"**Look:** {des['look']}  ")
        L.append("")
    if d.get("must") or d.get("never"):
        L += ["**Muss rein:** " + "; ".join(map(str, listify(d.get("must")))) + "  ",
              "**Darf nicht rein:** " + "; ".join(map(str, listify(d.get("never")))), ""]
    for s in d["scenes"]:
        L += [f"## {s.get('id')} · {fmt_t(s.get('start', 0))}–{fmt_t(s.get('end', 0))}", ""]
        if s.get("vo"):
            L += [f"> {s['vo']}", ""]
        L.append(f"- **Bild:** {s.get('picture', '')}")
        for e in elements_text(s.get("elements")):
            L.append(f"  - {e}")
        L.append(f"- **Bewegung:** {motion_text(s.get('motion'))}")
        if s.get("onscreen_text"):
            L.append(f"- **Text im Bild:** {s['onscreen_text']}")
        if listify(s.get("sound")):
            L.append("- **Sound:** " + "; ".join(map(str, listify(s["sound"]))))
        if s.get("notes"):
            L.append(f"- **Notiz:** {s['notes']}")
        if s.get("frame"):
            L.append(f"- **Frame:** `{s['frame']}`")
        L.append("")
    return "\n".join(L) + "\n"


def board_html(d, base):
    w, h = ASPECTS.get(str(d.get("format", "9:16")), (9, 16))
    total = float(d.get("duration_s") or d["scenes"][-1].get("end", 1) or 1)
    pal = listify((d.get("design") or {}).get("palette")) or ["#e8361e", "#16161a", "#9a9aa6"]
    bar = "".join(f"<span title=\"{esc(s.get('id'))}\" style=\"width:{100 * (float(s.get('end', 0)) - float(s.get('start', 0))) / total:.3f}%;"
                  f"background:{'var(--acc)' if i % 2 == 0 else 'var(--mute)'}\"></span>" for i, s in enumerate(d["scenes"]))
    des = d.get("design") or {}
    chips = [f"<span class=\"chip\">{esc(d.get('format', ''))}</span>", f"<span class=\"chip\">{esc(d.get('duration_s', ''))} s</span>"]
    if d.get("direction"):
        chips.append(f"<span class=\"chip\">Richtung {esc(d['direction'])}</span>")
    v = d.get("voice") or {}
    if v:
        chips.append(f"<span class=\"chip\">Stimme: {esc(v.get('source', ''))} {esc(v.get('name', ''))}</span>")
    chips += [f"<span class=\"chip\"><span class=\"sw\" style=\"background:{esc(c)}\"></span>{esc(c)}</span>" for c in listify(des.get("palette"))]
    chips += [f"<span class=\"chip\">{esc(f)}</span>" for f in listify(des.get("fonts"))]
    lists = ""
    if d.get("must") or d.get("never"):
        li = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in listify(xs)) or "<li>—</li>"
        lists = (f"<div class=\"lists\"><div class=\"box\"><h3>Muss rein</h3><ul>{li(d.get('must'))}</ul></div>"
                 f"<div class=\"box\"><h3>Darf nicht rein</h3><ul>{li(d.get('never'))}</ul></div></div>")
    cards = []
    for s in d["scenes"]:
        fr = s.get("frame")
        if fr:
            frame = f"<div class=\"frame has\" style=\"aspect-ratio:{w}/{h}\"><img src=\"{esc(fr)}\" alt=\"{esc(s.get('id'))}\"></div>"
        else:
            frame = f"<div class=\"frame\" style=\"aspect-ratio:{w}/{h}\">{esc(s.get('picture', ''))[:160]}</div>"
        rows = [("Bild", esc(s.get("picture", "")) + ("<ul>" + "".join(f"<li>{esc(e)}</li>" for e in elements_text(s.get("elements"))) + "</ul>"
                                                      if s.get("elements") else "")),
                ("Bewegung", esc(motion_text(s.get("motion"))))]
        if s.get("onscreen_text"):
            rows.append(("Text im Bild", esc(s["onscreen_text"])))
        if listify(s.get("sound")):
            rows.append(("Sound", "; ".join(esc(x) for x in listify(s["sound"]))))
        if s.get("notes"):
            rows.append(("Notiz", esc(s["notes"])))
        dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)
        vo = f"<p class=\"vo\">„{esc(s['vo'])}“</p>" if s.get("vo") else ""
        cards.append(f"<section class=\"scene\">{frame}<div><div class=\"hd\"><span class=\"id\">{esc(s.get('id'))}</span>"
                     f"<span class=\"tm\">{fmt_t(s.get('start', 0))} – {fmt_t(s.get('end', 0))}</span></div>{vo}<dl>{dl}</dl></div></section>")
    body = (f"<h1>{esc(d.get('title', 'Storyboard'))}</h1><p class=\"sub\">{esc(des.get('look', ''))}</p>"
            f"<div class=\"chips\">{''.join(chips)}</div><div class=\"bar\">{bar}</div>{lists}{''.join(cards)}")
    return page(d.get("title", "Storyboard"), body)


def cmd_render(a):
    d = load_board(a.storyboard)
    errs, warns = check_board(d)
    if errs:
        print(f"note: {len(errs)} FAIL in check (rendering anyway as a draft) — run 'check' before approving")
    if a.as_ in ("text", "both"):
        p = out_file(a.storyboard, ".md", a.force); config.atomic_write(p, board_md(d)); print(f"wrote {p}")
    if a.as_ in ("html", "both"):
        p = out_file(a.storyboard, ".html", a.force); config.atomic_write(p, board_html(d, Path(a.storyboard).parent)); print(f"wrote {p}")


# --------------------------------------------------------------------------- animatic
def card(s, size, palette):
    from PIL import Image, ImageDraw
    W, H = size
    bg = palette[1] if len(palette) > 1 else "#16161a"
    acc = palette[0] if palette else "#e8361e"
    im = Image.new("RGB", (W, H), bg); dr = ImageDraw.Draw(im)
    big, _ = config.load_font(CARD_FONTS, max(18, W // 14)); mid, _ = config.load_font(CARD_FONTS, max(14, W // 24))
    small, _ = config.load_font(CARD_FONTS, max(11, W // 34))
    def wrap(text, font, width):
        out, line = [], ""
        for word in str(text).split():
            t = (line + " " + word).strip()
            if dr.textlength(t, font=font) <= width:
                line = t
            else:
                out.append(line); line = word
        return out + ([line] if line else [])
    pad = W // 12; y = pad
    dr.text((pad, y), f"{s.get('id', '')}  {fmt_t(s.get('start', 0))}", font=small, fill=acc); y += int(W / 20)
    if s.get("onscreen_text"):
        for ln in wrap(s["onscreen_text"], big, W - 2 * pad)[:4]:
            dr.text((pad, y), ln, font=big, fill="#ffffff"); y += int(big.size * 1.15) if hasattr(big, "size") else 30
        y += W // 30
    for ln in wrap(s.get("picture", ""), mid, W - 2 * pad)[:9]:
        dr.text((pad, y), ln, font=mid, fill="#c9c9d1"); y += int(mid.size * 1.3) if hasattr(mid, "size") else 22
    mt = motion_text(s.get("motion"))
    if mt:
        yb = H - pad - 3 * (int(small.size * 1.3) if hasattr(small, "size") else 16)
        for ln in wrap(mt, small, W - 2 * pad)[:3]:
            dr.text((pad, yb), ln, font=small, fill=acc); yb += int(small.size * 1.3) if hasattr(small, "size") else 16
    return im


def cmd_animatic(a):
    d = load_board(a.storyboard)
    base = Path(a.storyboard).resolve().parent
    w, h = ASPECTS.get(str(d.get("format", "9:16")), (9, 16))
    W = a.width - a.width % 2; H = int(round(W * h / w)); H -= H % 2
    pal = listify((d.get("design") or {}).get("palette")) or ["#e8361e", "#16161a"]
    out = config.out_path(a.out, force=a.force)
    from PIL import Image
    with tempfile.TemporaryDirectory(prefix="director-animatic-") as tmp:
        lst = []
        for i, s in enumerate(d["scenes"]):
            dur = float(s["end"]) - float(s["start"])
            if dur <= 0:
                raise DirectorError(f"{s.get('id')}: scene has no duration")
            fr = s.get("frame")
            src = (base / fr) if fr else None
            if src and src.is_file():
                im = Image.open(src).convert("RGB")
                im = im.resize((W, int(im.height * W / im.width))) if im.width else im
                canvas = Image.new("RGB", (W, H), "#000000"); canvas.paste(im, (0, (H - im.height) // 2)); im = canvas
            else:
                im = card(s, (W, H), pal)
            p = Path(tmp) / f"{i:03d}.png"; im.save(p)
            lst.append(f"file '{p}'\nduration {dur:.4f}")
        last = Path(tmp) / f"{len(d['scenes']) - 1:03d}.png"
        lst.append(f"file '{last}'")
        (Path(tmp) / "list.txt").write_text("\n".join(lst) + "\n")
        args = ["-y", "-f", "concat", "-safe", "0", "-i", str(Path(tmp) / "list.txt")]
        if a.audio:
            args += ["-i", str(config.require_file(a.audio, "audio"))]
        args += ["-vf", f"fps={int(d.get('fps') or 30)},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
        if a.audio:
            args += ["-c:a", "aac", "-b:a", "160k", "-shortest"]
        args += ["-t", f"{float(d['scenes'][-1]['end']):.3f}", str(out)]
        r = subprocess.run(config.ffmpeg_cmd(*args), capture_output=True, text=True)
        if r.returncode != 0:
            raise DirectorError("ffmpeg failed: " + r.stderr.strip()[-400:])
    print(f"wrote {out}: {len(d['scenes'])} scenes, {d['scenes'][-1]['end']}s" + (" with VO" if a.audio else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("concepts"); p.add_argument("concepts"); p.add_argument("--html", action="store_true"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("from-vo"); p.add_argument("words"); p.add_argument("storyboard")
    p.add_argument("--max-scene", type=float, default=3.5); p.add_argument("--pause", type=float, default=0.35)
    p.add_argument("--format", default="9:16", choices=sorted(ASPECTS)); p.add_argument("--force", action="store_true")
    p = sub.add_parser("check"); p.add_argument("storyboard"); p.add_argument("--words")
    p = sub.add_parser("render"); p.add_argument("storyboard"); p.add_argument("--as", dest="as_", default="both", choices=["text", "html", "both"])
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("animatic"); p.add_argument("storyboard"); p.add_argument("out"); p.add_argument("--audio")
    p.add_argument("--width", type=int, default=540); p.add_argument("--force", action="store_true")
    a = ap.parse_args()
    {"concepts": cmd_concepts, "from-vo": cmd_from_vo, "check": cmd_check, "render": cmd_render, "animatic": cmd_animatic}[a.cmd](a)


if __name__ == "__main__":
    config.main_guard(main)
