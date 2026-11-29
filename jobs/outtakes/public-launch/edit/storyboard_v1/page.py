"""Storyboard page (house standard): timeline bar, an answer box first, one real engine still per scene.
    python3 edit/storyboard_v1/page.py  -> edit/storyboard_v1/storyboard.html (stills embedded, one file)
"""
import base64
import html
import io
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
B = json.loads((HERE / "storyboard.json").read_text())
COLS = ["#c9d2d8", "#e5e9ec", "#ffffff", "#f4f6f7", "#eaedf0", "#2a2a2f", "#3a3f3a", "#0f0f11"]
TITLES = ["The reel of sports", "Whatever you play,", "Search: real photographers", "Sukishotz's profile",
          "Book, pay once they accept", "Match day, photos in", "Everyone's sports", "OUTTAKES"]


def img(p):
    im = Image.open(HERE / p).convert("RGB")
    b = io.BytesIO()
    im.save(b, "JPEG", quality=84)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def e(s):
    return html.escape(str(s))


def main():
    total = B["duration_s"]
    bar = "".join(f'<a href="#{s["id"]}" style="flex:{s["end"] - s["start"]};background:{COLS[i]}" title="{e(TITLES[i])}">'
                  f'<span>{i + 1}</span></a>' for i, s in enumerate(B["scenes"]))
    cards = []
    for i, s in enumerate(B["scenes"]):
        rows = "".join(f"<dt>{lab}</dt><dd>{e(s.get(k, ''))}</dd>" for k, lab in
                       (("picture", "What you see"), ("motion", "How it moves"), ("onscreen_text", "On screen"),
                        ("sound", "Sound"), ("transition", "Into the next")) if s.get(k))
        cards.append(f'<section class="sc" id="{s["id"]}"><img src="{img(s["frame"])}" alt="scene {i + 1} still">'
                     f'<div class="body"><div class="hd"><span class="n">{i + 1}</span><h2>{e(TITLES[i])}</h2>'
                     f'<span class="t">{s["start"]:.1f}-{s["end"]:.1f} s</span></div><dl>{rows}</dl></div></section>')
    body = f"""<main>
<h1>Outtakes launch film: storyboard + animatic</h1>
<p class="lede">Direction A, "Whatever you play". 30 s, 9:16. Every still below is a real frame from the film's engine
(brand fonts, the photographers' real photos). The animatic is sent with this page: it is the actual motion at half
size, without sound yet.</p>
<div class="bar">{bar}</div><div class="ticks"><span>0 s</span><span>{total / 2:.0f} s</span><span>{total:.0f} s</span></div>
<div class="box"><h3>Three things to confirm before I build the final</h3><ol>
<li><b>Sound.</b> My pick: designed sound only. A few real sounds generated on ElevenLabs (whooshes, taps, a shutter
shimmer), with the price shown before anything is generated, and one beat drop on the OUTTAKES lock, then silence.
Alternative: you send a music track and I keep the effects light under it.</li>
<li><b>The case we follow is Sukishotz.</b> Their football celebration is the "Your photos are in" shot.
AJ shotzs and Shutterfiq appear in the search results; char's floorball and volleyball shots fill the reel and the grid.</li>
<li><b>Illustrative details:</b> the search bar, the date (Sat 12 Dec), "Sukishotz accepted" and "Football · from S$90"
are examples of the real flow; names, sports, prices and photos on the cards are real.</li></ol></div>
{''.join(cards)}
</main>"""
    css = """
:root{--bg:#0f0f11;--card:#18181b;--ink:#f4f6f7;--muted:#a3a8ad;--line:#2a2a2f;--green:#4bff2c}
@media (prefers-color-scheme: light){:root:not([data-theme=dark]){--bg:#e5e9ec;--card:#fff;--ink:#121214;--muted:#5d6268;--line:#d8dde1;--green:#1f9e10}}
:root[data-theme=light]{--bg:#e5e9ec;--card:#fff;--ink:#121214;--muted:#5d6268;--line:#d8dde1;--green:#1f9e10}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
main{max-width:1100px;margin:0 auto;padding:26px 16px 60px}h1{font-size:28px;line-height:1.15;margin:0 0 8px}
.lede{color:var(--muted);margin:0 0 18px}
.bar{display:flex;height:34px;border-radius:10px;overflow:hidden;border:1px solid var(--line)}
.bar a{display:grid;place-items:center;color:#121214;text-decoration:none;font-weight:700;font-size:13px;border-right:1px solid rgba(0,0,0,.15)}
.bar a:nth-child(n+6){color:#f4f6f7}.ticks{display:flex;justify-content:space-between;color:var(--muted);font-size:12px;margin:4px 0 20px}
.box{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--green);border-radius:14px;padding:14px 18px;margin:0 0 22px}
.box h3{margin:0 0 6px;font-size:17px}.box ol{margin:6px 0 0;padding-left:20px}.box li{margin:6px 0}
.sc{display:grid;grid-template-columns:240px 1fr;gap:18px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;margin:0 0 14px}
@media (max-width:640px){.sc{grid-template-columns:1fr}.sc img{max-width:260px;margin:0 auto}}
.sc img{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:10px;display:block;border:1px solid var(--line)}
.hd{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.hd h2{margin:0;font-size:20px}
.n{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--green);color:#0f0f11;font-weight:700}
.t{color:var(--muted);font-size:14px}dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 14px;margin:12px 0 0;font-size:14.5px}
dt{color:var(--muted)}dd{margin:0}@media (max-width:640px){dl{grid-template-columns:1fr}dt{margin-top:6px}}
"""
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>Launch Film Storyboard</title><style>{css}</style></head><body>{body}</body></html>')
    (HERE / "storyboard.html").write_text(page)
    print(HERE / "storyboard.html", round((HERE / "storyboard.html").stat().st_size / 1e6, 2), "MB")


main()
