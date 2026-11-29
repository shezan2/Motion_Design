#!/usr/bin/env python3
"""Voice-over script helper: length budget, TTS spelling, hook A/B slots, and the script-vs-transcript diff.

  python3 vo_budget.py budget --length 30 [--lang de] [--niche reddit-story | --wpm 170] [--speed 1.1]
  python3 vo_budget.py check script.txt --length 30 [--lang de] [--niche explainer] [--write spoken.txt]
  python3 vo_budget.py diff script.txt words.json [--lang de]       # after TTS: dropped / swapped / added words

Tempo: --wpm, else the niche playbook (<library>/formats/**/<niche>/playbook.md, "~150–170 wpm"; the Short value when the
playbook gives Short and Longform), else 150 (de) / 160 (en). --speed scales it (TTS speed 1.1 = 10 % faster).
check: counts the SPOKEN words (numbers and abbreviations expanded the way TTS should say them), estimates the length as a
range from the tempo range, flags everything a TTS engine tends to mispronounce, writes a copy-ready spoken version with
--write, and lays out the hook slots (hook A = your first sentence; hook B = same promise, different form, same word budget).
Lines like `[screen: 47.000 €]` are on-screen text: removed from the spoken text and listed separately.
"""
import argparse, difflib, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundlib as sl

DEFAULT_WPM = {"de": 150, "en": 160}
SENT_PAUSE_S = 0.25  # the TTS pause per sentence end, on top of the words

# ---------------------------------------------------------------- numbers -> words
DE_U = "null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn".split()
DE_T = ["", "", "zwanzig", "dreißig", "vierzig", "fünfzig", "sechzig", "siebzig", "achtzig", "neunzig"]
EN_U = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
EN_T = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def de_words(n):
    if n < 20: return DE_U[n]
    if n < 100:
        t, u = divmod(n, 10)
        return DE_T[t] if u == 0 else ("ein" if u == 1 else DE_U[u]) + "und" + DE_T[t]
    if n < 1000:
        h, r = divmod(n, 100)
        return ("ein" if h == 1 else DE_U[h]) + "hundert" + (de_words(r) if r else "")
    if n < 1_000_000:
        k, r = divmod(n, 1000)
        return ("ein" if k == 1 else de_words(k)) + "tausend" + (de_words(r) if r else "")
    for big, one, many in ((10 ** 9, "eine Milliarde", "Milliarden"), (10 ** 6, "eine Million", "Millionen")):
        if n >= big:
            q, r = divmod(n, big)
            head = one if q == 1 else f"{de_words(q)} {many}"
            return head + (" " + de_words(r) if r else "")
    return str(n)


def en_words(n):
    if n < 20: return EN_U[n]
    if n < 100:
        t, u = divmod(n, 10); return EN_T[t] + ("-" + EN_U[u] if u else "")
    if n < 1000:
        h, r = divmod(n, 100); return EN_U[h] + " hundred" + (" " + en_words(r) if r else "")
    for big, nm in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= big:
            q, r = divmod(n, big); return en_words(q) + " " + nm + (" " + en_words(r) if r else "")
    return str(n)


def year_words(n, lang):
    hi, lo = divmod(n, 100)
    if lang == "de": return de_words(hi) + "hundert" + (de_words(lo) if lo else "")
    return en_words(hi) + (" hundred" if lo == 0 else " " + ("oh " + en_words(lo) if lo < 10 else en_words(lo)))


def num_words(n, lang): return de_words(n) if lang == "de" else en_words(n)


ABBR = {
    "de": {"z. B.": "zum Beispiel", "z.B.": "zum Beispiel", "ca.": "circa", "usw.": "und so weiter", "d. h.": "das heißt",
           "d.h.": "das heißt", "bzw.": "beziehungsweise", "Mio.": "Millionen", "Mrd.": "Milliarden", "Nr.": "Nummer",
           "Std.": "Stunden", "Min.": "Minuten", "inkl.": "inklusive", "evtl.": "eventuell", "ggf.": "gegebenenfalls", "vs.": "gegen",
           "Dr.": "Doktor", "etc.": "et cetera"},
    "en": {"e.g.": "for example", "i.e.": "that is", "vs.": "versus", "etc.": "et cetera", "approx.": "approximately",
           "Dr.": "Doctor", "Mr.": "Mister", "Mrs.": "Missus", "No.": "number", "min.": "minutes", "hrs": "hours"},
}
CURRENCY = {"€": ("Euro", "euros"), "$": ("Dollar", "dollars"), "£": ("Pfund", "pounds")}
SCALE = {"k": 1000, "K": 1000, "Mio": 10 ** 6, "Mrd": 10 ** 9, "M": 10 ** 6, "Mio.": 10 ** 6, "Mrd.": 10 ** 9}


def parse_number(tok, lang):
    """'47.000' / '47,000' / '3,5' / '3.5' -> (int part, decimal digits str or None) or None."""
    th, dec = (".", ",") if lang == "de" else (",", ".")
    if re.fullmatch(r"\d{1,3}(\%s\d{3})+" % th, tok): return int(tok.replace(th, "")), None
    m = re.fullmatch(r"(\d+)(?:\%s(\d+))?" % dec, tok)
    if m: return int(m.group(1)), m.group(2)
    return None


def say_number(tok, lang):
    p = parse_number(tok, lang)
    if not p: return None
    n, d = p
    if d is None and 1100 <= n <= 1999 and len(tok) == 4: return year_words(n, lang)
    s = num_words(n, lang)
    if d: s += (" Komma " if lang == "de" else " point ") + " ".join(num_words(int(c), lang) for c in d)
    return s


NUM_RX = re.compile(r"(?P<cur1>[€$£])?\s?(?P<num>\d[\d.,]*\d|\d)\s?(?P<scale>Mio\.?|Mrd\.?|k\b|K\b|M\b)?\s?(?P<pct>%|Prozent|percent)?\s?(?P<cur2>[€$£])?")


def to_spoken(text, lang):
    """(spoken text, [notes]) - every change is listed so a human can approve it."""
    notes = []
    out = text
    for k, v in sorted(ABBR[lang].items(), key=lambda kv: -len(kv[0])):
        if k in out: notes.append({"from": k, "to": v, "why": "abbreviation"}); out = out.replace(k, v)
    out = re.sub(r"(\d)\s?[–-]\s?(\d)", lambda m: m.group(1) + (" bis " if lang == "de" else " to ") + m.group(2), out)

    def rep(m):
        raw = m.group(0)
        num = m.group("num").rstrip(".,")
        tail = m.group("num")[len(num):]
        cur = m.group("cur1") or m.group("cur2")
        p = parse_number(num, lang)
        if not p: return raw
        n, d = p
        scale = m.group("scale")
        if scale:
            mult = SCALE[scale] if scale in SCALE else SCALE[scale.rstrip(".")]
            value = int(round((n + (float("0." + d) if d else 0.0)) * mult))
            s = num_words(value, lang)
        else:
            s = say_number(num, lang)
        if m.group("pct"): s += " Prozent" if lang == "de" else " percent"
        if cur: s += " " + CURRENCY[cur][0 if lang == "de" else 1]
        if s.strip() != raw.strip():
            notes.append({"from": raw.strip(), "to": s, "why": "number" + (" + currency" if cur else "") + (" + percent" if m.group("pct") else "")})
        lead = " " if raw.startswith(" ") else ""
        return lead + s + tail + (" " if raw.endswith(" ") else "")
    out = NUM_RX.sub(rep, out)
    for ac in sorted(set(re.findall(r"\b[A-ZÄÖÜ]{2,5}\b", out))):
        notes.append({"from": ac, "to": f"{ac} (spell: {'-'.join(ac)} or say as a word?)", "why": "acronym - TTS may read it either way"})
    for u in re.findall(r"\b\S+\.(?:com|de|io|ai|net|org)\S*", out):
        notes.append({"from": u, "to": "say it as people would say it (e.g. 'director dot io')", "why": "URL"})
    for m in re.findall(r"\b\d+\.\s", text):
        notes.append({"from": m.strip(), "to": "ordinal? write it out (e.g. 'Platz eins' / 'number one')", "why": "ambiguous number with dot"})
    out = re.sub(r"[ \t]+", " ", out)
    return re.sub(r" +([.,!?;:])", r"\1", out), notes


# ---------------------------------------------------------------- tempo
def niche_wpm(niche):
    lib = sl.library_root()
    if not lib: return None, "library not found"
    cands = [p for p in (lib / "formats").rglob("playbook.md") if p.parent.name == niche]
    if not cands: return None, f"no playbook for niche {niche!r}"
    txt = cands[0].read_text()
    m = re.search(r"Short\s*\**~?(\d{2,3})\s*[–-]\s*(\d{2,3})\s*wpm", txt) or re.search(r"~?(\d{2,3})\s*[–-]\s*(\d{2,3})\s*wpm", txt)
    if not m: return None, f"{cands[0].relative_to(lib)} names no wpm"
    return (int(m.group(1)), int(m.group(2))), str(cands[0].relative_to(lib))


def tempo(a):
    if a.wpm: lo = hi = a.wpm; src = "--wpm"
    else:
        rng, src = niche_wpm(a.niche) if a.niche else (None, "default")
        if rng: lo, hi = rng
        else: lo = hi = DEFAULT_WPM[a.lang]; src = f"default {a.lang} ({src})" if a.niche else f"default {a.lang}"
    return lo * a.speed, hi * a.speed, src


def sentences(t): return [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", t) if s.strip()]


def word_count(t): return len(re.findall(r"[\wÄÖÜäöüß'’-]+", t))


def budget(length, lo, hi, n_sent):
    pause = n_sent * SENT_PAUSE_S
    usable = max(0.0, length - pause)
    return {"words_min": int(usable / 60 * lo), "words_max": int(usable / 60 * hi), "words_target": int(usable / 60 * (lo + hi) / 2),
            "pause_budget_s": round(pause, 2)}


def cmd_budget(a):
    lo, hi, src = tempo(a)
    if a.length <= 0: raise sl.UserError("--length must be > 0")
    n_sent = max(1, round(a.length / 4))
    b = budget(a.length, lo, hi, n_sent)
    avg = 6.3 if a.lang == "de" else 5.1
    rep = {"length_s": a.length, "lang": a.lang, "wpm": [round(lo), round(hi)], "wpm_source": src, **b,
           "chars_target": int(b["words_target"] * (avg + 1)), "assumed_sentences": n_sent,
           "hook": {"seconds": 3, "words_max": int(3 / 60 * hi)},
           "slots": [{"slot": "hook A", "0-3 s": f"<= {int(3 / 60 * hi)} words: the promise / conflict"},
                     {"slot": "hook B", "0-3 s": "same promise, different form (question vs. statement, number vs. image)"},
                     {"slot": "body", "s": f"3-{a.length - 3:g}"}, {"slot": "ending / CTA", "s": f"last 3: one line"}]}
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0


def split_screen(text):
    screen = re.findall(r"\[screen:\s*([^\]]+)\]", text, re.I)
    return re.sub(r"\[screen:[^\]]*\]", "", text, flags=re.I), [s.strip() for s in screen]


def cmd_check(a):
    p = Path(a.script)
    if not p.exists(): raise sl.UserError(f"{p} not found")
    if a.write: sl.refuse_existing(a.write, a.force)
    raw = p.read_text()
    text, screen = split_screen(raw)
    spoken, notes = to_spoken(text, a.lang)
    lo, hi, src = tempo(a)
    sents = sentences(spoken)
    n = word_count(spoken)
    pause = len(sents) * SENT_PAUSE_S
    est = (n / hi * 60 + pause, n / lo * 60 + pause)
    rep = {"script": str(p), "lang": a.lang, "wpm": [round(lo), round(hi)], "wpm_source": src, "spoken_words": n,
           "written_words": word_count(text), "sentences": len(sents), "estimated_s": [round(est[0], 1), round(est[1], 1)]}
    if a.length:
        b = budget(a.length, lo, hi, len(sents))
        rep["target_s"] = a.length; rep["budget"] = b
        rep["verdict"] = ("too long: cut ~%d words" % (n - b["words_max"]) if n > b["words_max"] else
                          "too short: room for ~%d words" % (b["words_min"] - n) if n < b["words_min"] else "fits")
    hook = sents[0] if sents else ""
    hw = word_count(hook)
    rep["hook"] = {"A": hook, "A_words": hw, "A_seconds": round(hw / ((lo + hi) / 2) * 60, 1),
                   "B": "<write: same promise, other form; keep it within %d words>" % max(hw, int(3 / 60 * hi)),
                   "too_long": hw / ((lo + hi) / 2) * 60 > 3.5}
    rep["long_sentences"] = [s for s in sents if word_count(s) > 22]
    rep["tts_changes"] = notes
    rep["on_screen_only"] = screen
    if a.write:
        Path(a.write).write_text(spoken.strip() + "\n"); rep["spoken_file"] = a.write
    if a.json: print(json.dumps(rep, ensure_ascii=False, indent=1)); return 0
    print(f"{n} spoken words ({rep['written_words']} written), {len(sents)} sentences, tempo {rep['wpm']} wpm [{src}]")
    print(f"estimated {rep['estimated_s'][0]}-{rep['estimated_s'][1]} s" + (f" for a {a.length:g} s target: {rep['verdict']}" if a.length else ""))
    print(f"hook A ({hw} words, ~{rep['hook']['A_seconds']} s{' - too long for 3 s' if rep['hook']['too_long'] else ''}): {hook}")
    print(f"hook B: {rep['hook']['B']}")
    for s in rep["long_sentences"]: print(f"  long sentence ({word_count(s)} words): {s[:80]}...")
    for nt in notes: print(f"  TTS: {nt['from']!r} -> {nt['to']!r} ({nt['why']})")
    if screen: print("on screen only:", "; ".join(screen))
    if a.write: print("spoken version ->", a.write)
    return 0


def norm_words(t, lang):
    t, _ = to_spoken(split_screen(t)[0], lang)
    return [w.lower().strip("'’-") for w in re.findall(r"[\wÄÖÜäöüß'’-]+", t)]


def cmd_diff(a):
    for f in (a.script, a.words):
        if not Path(f).exists(): raise sl.UserError(f"{f} not found")
    want = norm_words(Path(a.script).read_text(), a.lang)
    try: d = json.loads(Path(a.words).read_text())
    except ValueError: raise sl.UserError(f"{a.words} is not JSON")
    ws = [w for w in (d.get("words", []) if isinstance(d, dict) else d) if w.get("type", "word") == "word"]
    got = [re.sub(r"[^\wÄÖÜäöüß'’-]", "", w["text"]).lower() for w in ws]
    sm = difflib.SequenceMatcher(a=want, b=got, autojunk=False)
    ops = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal": continue
        t = ws[j1]["start"] if j1 < len(ws) else (ws[-1]["end"] if ws else None)
        ops.append({"type": {"replace": "swapped", "delete": "dropped", "insert": "added"}[tag], "script": " ".join(want[i1:i2]),
                    "heard": " ".join(got[j1:j2]), "at_s": t})
    rep = {"script_words": len(want), "heard_words": len(got), "match": round(sm.ratio(), 3), "differences": ops}
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0 if not ops else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("budget"); c = sub.add_parser("check"); d = sub.add_parser("diff")
    c.add_argument("script"); d.add_argument("script"); d.add_argument("words")
    b.add_argument("--length", type=float, required=True); c.add_argument("--length", type=float)
    for s in (b, c):
        s.add_argument("--niche"); s.add_argument("--wpm", type=float); s.add_argument("--speed", type=float, default=1.0)
    for s in (b, c, d): s.add_argument("--lang", choices=("de", "en"), default="en")
    c.add_argument("--write"); c.add_argument("--force", action="store_true"); c.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not 0.5 <= getattr(a, "speed", 1.0) <= 2: raise sl.UserError("--speed must be 0.5..2")
    return {"budget": cmd_budget, "check": cmd_check, "diff": cmd_diff}[a.cmd](a)


if __name__ == "__main__":
    sl.run_cli(main)
