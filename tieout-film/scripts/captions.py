"""Writes out/tieout-film.srt from src/vo.json and src/film.json (upload it with the YouTube video)."""
import json, pathlib, re
from wave import open as wav
R = pathlib.Path(__file__).parent.parent
film = json.loads((R / "src/film.json").read_text()); ts = lambda s: f"{int(s//3600):02}:{int(s//60)%60:02}:{int(s)%60:02},{int(s%1*1000):03}"
FIX = {film["say"]: film["name"], "sixty-five hundred": "$6,500", "thirty-two fifty": "$3,250", "a hundred and fifty thousand dollars...": "$150,000", "A.I.": "AI", "four hundred and thirty-seven billion dollars": "$437 billion", "twenty-five days": "25 days", "waits fifty-seven": "waits 57", "the people who wire, pipe,": "the people who wire, pipe"}
VO = {k: b["at"] + v for b in film["blocks"].values() for k, v in b["vo"].items()}
out = []
for l in json.loads((R / "src/vo.json").read_text()):
    with wav(str(R / f"public/vo/{l['id']}.wav")) as w: d = w.getnframes() / w.getframerate()
    t, s = VO[l["id"]], l["say"]
    for a, b in FIX.items(): s = s.replace(a, b)
    parts = re.split(r"(?<=[.?!]) (?=[A-Z])", s); n = sum(map(len, parts))
    for q in parts: dd = d * len(q) / n; out.append((t, t + dd, q)); t += dd
(R / "out").mkdir(exist_ok=True)
(R / "out/tieout-film.srt").write_text("\n".join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{q}\n" for i, (a, b, q) in enumerate(out)))
