"""One self-contained review page: the brief in one line, two directions, each in its own look (fast track).
    python3 edit/concepts/page.py  -> edit/concepts/directions.html (images embedded)
"""
import base64
import html
import io
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
C = json.loads((HERE.parent / "concepts.json").read_text())

CAPTIONS = {
    "A1": "0.5 s. Sport words filled with real shots swap on the beat (RUGBY, then PADEL sliding in), until 'WHATEVER YOU PLAY,' lands.",
    "A2": "9 s. The search bar has inflated into the photographer's profile: their sports, three of their shots, packages.",
    "A3": "22 s. The booking opens onto match day: their photos, full screen, and the gallery coming in.",
    "B1": "2 s. The club's full-time graphic is ready to post. The photo box is empty.",
    "B2": "6 s. The empty box opens into Outtakes: the photographer's profile, right where the photo should be.",
    "B3": "26 s. Match day done: the box holds the shot, the post goes up, the credit names the photographer.",
}


def img(name):
    im = Image.open(HERE / f"{name}.jpg").resize((540, 960), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=84)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def e(s):
    return html.escape(str(s))


def variant(v, rec):
    frames = "".join(
        f'<figure><img src="{img(v["id"] + str(i))}" alt="{e(v["title"])} frame {i}"><figcaption>{e(CAPTIONS[v["id"] + str(i)])}</figcaption></figure>'
        for i in (1, 2, 3))
    facts = "".join(f"<dt>{lab}</dt><dd>{e(v[k])}</dd>" for k, lab in
                    (("hook", "Hook"), ("carrier", "Carried through"), ("payoff", "Payoff"), ("look", "Look"),
                     ("why", "Why it works"), ("risk", "Risk")))
    moments = "".join(f'<li><span class="t">{e(m["t"])}</span><span>{e(m["what"])}</span></li>' for m in v["moments"])
    badge = '<span class="rec">Recommended</span>' if rec else ""
    return (f'<section class="dir"><header><span class="tag">{e(v["id"])}</span><h2>{e(v["title"])}</h2>{badge}</header>'
            f'<p class="pitch">{e(v["pitch"])}</p><div class="frames">{frames}</div>'
            f'<dl>{facts}</dl><h3>The 30 seconds</h3><ol class="moments">{moments}</ol></section>')


CSS = """
:root{--bg:#0f0f11;--card:#18181b;--ink:#f4f6f7;--muted:#a3a8ad;--line:#2a2a2f;--green:#4bff2c}
:root[data-theme=light]{--bg:#e5e9ec;--card:#ffffff;--ink:#121214;--muted:#5d6268;--line:#d8dde1;--green:#1f9e10}
@media (prefers-color-scheme: light){:root:not([data-theme=dark]){--bg:#e5e9ec;--card:#ffffff;--ink:#121214;--muted:#5d6268;--line:#d8dde1;--green:#1f9e10}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
main{max-width:1240px;margin:0 auto;padding:28px 16px 60px}
h1{font-size:30px;line-height:1.15;margin:0 0 8px}.lede{color:var(--muted);margin:0 0 22px;max-width:820px}
.brief{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 26px}.brief span{border:1px solid var(--line);border-radius:99px;padding:4px 12px;font-size:14px;color:var(--muted)}
.dirs{display:grid;grid-template-columns:1fr 1fr;gap:20px}@media (max-width:900px){.dirs{grid-template-columns:1fr}}
.dir{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px}
.dir header{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.dir h2{margin:0;font-size:24px}
.tag{display:inline-grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--green);color:#0f0f11;font-weight:700}
.rec{font-size:13px;font-weight:600;color:#0f0f11;background:var(--green);border-radius:99px;padding:3px 10px}
.pitch{margin:12px 0 16px}
.frames{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.frames figure{margin:0}
.frames img{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:10px;display:block;border:1px solid var(--line)}
figcaption{font-size:13px;color:var(--muted);margin-top:6px;line-height:1.35}
dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 14px;margin:18px 0 6px;font-size:14.5px}dt{color:var(--muted)}dd{margin:0}
h3{font-size:15px;margin:16px 0 6px}.moments{list-style:none;padding:0;margin:0;font-size:14px}
.moments li{display:grid;grid-template-columns:64px 1fr;gap:10px;padding:6px 0;border-top:1px solid var(--line)}.t{color:var(--green);font-weight:600}
.box{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--green);border-radius:14px;padding:16px 18px;margin:22px 0 0}
.box h3{margin:0 0 6px;font-size:17px}.box p,.box li{margin:4px 0}.box ul{margin:6px 0 0;padding-left:20px}
"""


def main():
    a, b = C["variants"]
    body = f"""<main>
<h1>Outtakes public launch film: pick a direction</h1>
<p class="lede">Two different ideas for the client launch film. Each is shown in its own look with three real frames
(brand fonts, real photos, the site's palette). Pick A, B, or a mix like "B, with A's sport words in the middle".</p>
<div class="brief"><span>30 s · 9:16</span><span>Athletes + teams &amp; clubs</span><span>Real photographers</span>
<span>Posts 30 Nov, 5PM SGT</span><span>No voiceover in this cut</span><span>Ends on one beat drop, then silence</span></div>
<div class="dirs">{variant(a, False)}{variant(b, True)}</div>
<div class="box"><h3>My pick: B, with a short sports whip from A</h3>
<p>B opens on a pain every club admin and athlete knows in one frame, and its payoff is exactly the post they want to make.
It is new: nothing in it repeats the launch film or the teaser. Folding A's sport words into B's "browse by sport" moment
keeps the range of sports visible without a second idea.</p></div>
<div class="box"><h3>What I need from you for either direction</h3><ul>
<li>1 to 3 photographers on Outtakes who are happy to be featured: their name as shown on the site, their profile photo,
their sports, and one package (name, what's included, price).</li>
<li>Their best 6 to 10 shots (or tell me which photos in the set are theirs, so the credit is right).</li>
<li>For B: one strong action or celebration shot from a team game for the payoff.</li></ul>
<p>Until then, "Your photographer" and S$70 hold their place, as in these frames.</p></div>
</main>"""
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>Launch Film Directions</title><style>{CSS}</style></head><body>{body}</body></html>')
    out = HERE / "directions.html"
    out.write_text(page)
    print(out, round(out.stat().st_size / 1e6, 2), "MB")


main()
